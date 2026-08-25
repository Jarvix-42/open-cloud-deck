from datetime import UTC, datetime, timedelta
from typing import Any
from uuid import uuid4

from botocore.exceptions import BotoCoreError, ClientError, NoCredentialsError

from open_cloud_deck.core.errors import AwsAccessError, AwsOperationError
from open_cloud_deck.plugins.aws_ec2.schemas import (
    CpuMetricSeries,
    Ec2Action,
    Ec2ActionResult,
    Ec2Instance,
    Ec2InstanceList,
    MetricPoint,
)
from open_cloud_deck.security.aws_sessions import AwsClientProvider


class Ec2Service:
    def __init__(self, provider: AwsClientProvider, region: str) -> None:
        self._provider = provider
        self._region = region

    def list_instances(self) -> Ec2InstanceList:
        try:
            client = self._provider.client("ec2", region=self._region)
            paginator = client.get_paginator("describe_instances")
            instances: list[Ec2Instance] = []
            for page in paginator.paginate():
                for reservation in page.get("Reservations", []):
                    instances.extend(
                        self._to_instance(instance)
                        for instance in reservation.get("Instances", [])
                    )
            instances.sort(key=lambda item: (item.name.lower(), item.instance_id))
            return Ec2InstanceList(items=instances, count=len(instances), region=self._region)
        except NoCredentialsError as exc:
            raise AwsAccessError("No AWS credentials were found for EC2 discovery.") from exc
        except (BotoCoreError, ClientError) as exc:
            raise self._operation_error(exc, "discover instances") from exc

    def cpu_metrics(self, instance_id: str, hours: int = 3) -> CpuMetricSeries:
        period_seconds = 300
        end_time = datetime.now(UTC)
        start_time = end_time - timedelta(hours=hours)
        try:
            cloudwatch = self._provider.client("cloudwatch", region=self._region)
            response = cloudwatch.get_metric_statistics(
                Namespace="AWS/EC2",
                MetricName="CPUUtilization",
                Dimensions=[{"Name": "InstanceId", "Value": instance_id}],
                StartTime=start_time,
                EndTime=end_time,
                Period=period_seconds,
                Statistics=["Average"],
                Unit="Percent",
            )
            points = [
                MetricPoint(timestamp=item["Timestamp"], value=round(item["Average"], 2))
                for item in response.get("Datapoints", [])
            ]
            points.sort(key=lambda point: point.timestamp)
            return CpuMetricSeries(
                instance_id=instance_id,
                period_seconds=period_seconds,
                points=points,
            )
        except NoCredentialsError as exc:
            raise AwsAccessError("No AWS credentials were found for CloudWatch metrics.") from exc
        except (BotoCoreError, ClientError) as exc:
            raise self._operation_error(exc, "read CPU metrics") from exc

    def perform_action(self, instance_id: str, action: Ec2Action) -> Ec2ActionResult:
        try:
            client = self._provider.client("ec2", region=self._region)
            if action is Ec2Action.START:
                client.start_instances(InstanceIds=[instance_id])
            elif action is Ec2Action.STOP:
                client.stop_instances(InstanceIds=[instance_id])
            else:
                client.reboot_instances(InstanceIds=[instance_id])
            return Ec2ActionResult(
                operation_id=str(uuid4()),
                instance_id=instance_id,
                action=action,
                accepted=True,
                message=f"EC2 {action.value} request accepted by AWS.",
            )
        except NoCredentialsError as exc:
            raise AwsAccessError("No AWS credentials were found for this EC2 action.") from exc
        except (BotoCoreError, ClientError) as exc:
            raise self._operation_error(exc, f"{action.value} instance") from exc

    @staticmethod
    def _to_instance(raw: dict[str, Any]) -> Ec2Instance:
        tags = {tag.get("Key"): tag.get("Value") for tag in raw.get("Tags", [])}
        platform = raw.get("PlatformDetails") or raw.get("Platform") or "Linux/UNIX"
        return Ec2Instance(
            instance_id=raw["InstanceId"],
            name=tags.get("Name") or raw["InstanceId"],
            state=raw.get("State", {}).get("Name", "unknown"),
            instance_type=raw.get("InstanceType", "unknown"),
            availability_zone=raw.get("Placement", {}).get("AvailabilityZone", "unknown"),
            private_ip=raw.get("PrivateIpAddress"),
            public_ip=raw.get("PublicIpAddress"),
            platform=platform,
            launch_time=raw["LaunchTime"],
            monitoring=raw.get("Monitoring", {}).get("State", "disabled"),
        )

    @staticmethod
    def _operation_error(exc: Exception, operation: str) -> AwsOperationError:
        if isinstance(exc, ClientError):
            code = exc.response.get("Error", {}).get("Code", "AwsError")
            return AwsOperationError(f"AWS rejected the request to {operation} ({code}).")
        return AwsOperationError(f"AWS could not {operation}.")

