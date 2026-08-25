from datetime import UTC, datetime
from typing import Any

from fastapi.testclient import TestClient

from open_cloud_deck.core.config import Settings
from open_cloud_deck.main import create_app


class FakePaginator:
    def paginate(self):
        return [
            {
                "Reservations": [
                    {
                        "Instances": [
                            {
                                "InstanceId": "i-0123456789abcdef0",
                                "Tags": [{"Key": "Name", "Value": "payments-api"}],
                                "State": {"Name": "running"},
                                "InstanceType": "t3.small",
                                "Placement": {"AvailabilityZone": "ap-south-1a"},
                                "PrivateIpAddress": "10.0.1.10",
                                "PublicIpAddress": "13.1.2.3",
                                "PlatformDetails": "Linux/UNIX",
                                "LaunchTime": datetime(2026, 8, 1, tzinfo=UTC),
                                "Monitoring": {"State": "enabled"},
                            }
                        ]
                    }
                ]
            }
        ]


class FakeEc2Client:
    def __init__(self) -> None:
        self.actions: list[tuple[str, list[str]]] = []

    def get_paginator(self, operation_name: str) -> FakePaginator:
        assert operation_name == "describe_instances"
        return FakePaginator()

    def start_instances(self, *, InstanceIds: list[str]) -> None:
        self.actions.append(("start", InstanceIds))

    def stop_instances(self, *, InstanceIds: list[str]) -> None:
        self.actions.append(("stop", InstanceIds))

    def reboot_instances(self, *, InstanceIds: list[str]) -> None:
        self.actions.append(("reboot", InstanceIds))


class FakeCloudWatchClient:
    def get_metric_statistics(self, **_: Any) -> dict[str, Any]:
        return {
            "Datapoints": [
                {
                    "Timestamp": datetime(2026, 8, 3, 10, 5, tzinfo=UTC),
                    "Average": 42.424,
                },
                {
                    "Timestamp": datetime(2026, 8, 3, 10, 0, tzinfo=UTC),
                    "Average": 21.111,
                },
            ]
        }


class FakeProvider:
    def __init__(self) -> None:
        self.ec2 = FakeEc2Client()
        self.cloudwatch = FakeCloudWatchClient()

    def client(self, service_name: str, *, region: str | None = None):
        assert region == "ap-south-1"
        return {"ec2": self.ec2, "cloudwatch": self.cloudwatch}[service_name]


def build_client(*, allow_mutations: bool = False) -> tuple[TestClient, FakeProvider]:
    provider = FakeProvider()
    settings = Settings(
        environment="test",
        aws_region="ap-south-1",
        aws_allow_mutations=allow_mutations,
    )
    return TestClient(create_app(settings=settings, aws_client_provider=provider)), provider


def test_health_and_plugin_inventory() -> None:
    client, _ = build_client()

    health = client.get("/health")
    plugins = client.get("/api/v1/plugins")

    assert health.status_code == 200
    assert health.json()["status"] == "healthy"
    assert plugins.status_code == 200
    assert plugins.json()["items"][0]["plugin_id"] == "aws.ec2"


def test_ec2_instance_discovery() -> None:
    client, _ = build_client()

    response = client.get("/api/v1/ec2/instances")

    assert response.status_code == 200
    assert response.json()["count"] == 1
    assert response.json()["items"][0]["name"] == "payments-api"


def test_cpu_metrics_are_sorted_and_rounded() -> None:
    client, _ = build_client()

    response = client.get("/api/v1/ec2/instances/i-0123456789abcdef0/metrics/cpu")

    assert response.status_code == 200
    assert [point["value"] for point in response.json()["points"]] == [21.11, 42.42]


def test_mutations_are_disabled_by_default() -> None:
    client, provider = build_client()

    response = client.post(
        "/api/v1/ec2/instances/i-0123456789abcdef0/actions",
        json={"action": "stop"},
        headers={"X-OpenCloudDeck-Confirm": "i-0123456789abcdef0"},
    )

    assert response.status_code == 403
    assert provider.ec2.actions == []


def test_mutation_requires_exact_confirmation() -> None:
    client, provider = build_client(allow_mutations=True)

    rejected = client.post(
        "/api/v1/ec2/instances/i-0123456789abcdef0/actions",
        json={"action": "reboot"},
        headers={"X-OpenCloudDeck-Confirm": "wrong-instance"},
    )
    accepted = client.post(
        "/api/v1/ec2/instances/i-0123456789abcdef0/actions",
        json={"action": "reboot"},
        headers={"X-OpenCloudDeck-Confirm": "i-0123456789abcdef0"},
    )

    assert rejected.status_code == 400
    assert accepted.status_code == 202
    assert provider.ec2.actions == [("reboot", ["i-0123456789abcdef0"])]

