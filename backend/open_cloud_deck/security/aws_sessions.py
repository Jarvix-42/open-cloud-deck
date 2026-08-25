from typing import Any, Protocol

import boto3
from botocore.exceptions import BotoCoreError, ClientError, NoCredentialsError, ProfileNotFound

from open_cloud_deck.core.config import Settings
from open_cloud_deck.core.errors import AwsAccessError


class AwsClientProvider(Protocol):
    def client(self, service_name: str, *, region: str | None = None) -> Any: ...


class Boto3AwsClientProvider:
    """Creates AWS clients without storing long-lived credentials.

    The provider uses the standard AWS credential chain for local development.
    When a role ARN is configured, it exchanges those credentials for a short-
    lived STS session and never exposes the resulting keys to the frontend.
    """

    def __init__(self, settings: Settings) -> None:
        self._settings = settings

    def client(self, service_name: str, *, region: str | None = None) -> Any:
        target_region = region or self._settings.aws_region
        try:
            base_session = boto3.Session(
                profile_name=self._settings.aws_profile,
                region_name=target_region,
            )
            if not self._settings.aws_role_arn:
                return base_session.client(service_name, region_name=target_region)

            assume_role: dict[str, Any] = {
                "RoleArn": self._settings.aws_role_arn,
                "RoleSessionName": "open-cloud-deck",
                "DurationSeconds": 3600,
            }
            if self._settings.aws_external_id:
                assume_role["ExternalId"] = self._settings.aws_external_id

            credentials = base_session.client("sts").assume_role(**assume_role)["Credentials"]
            scoped_session = boto3.Session(
                aws_access_key_id=credentials["AccessKeyId"],
                aws_secret_access_key=credentials["SecretAccessKey"],
                aws_session_token=credentials["SessionToken"],
                region_name=target_region,
            )
            return scoped_session.client(service_name, region_name=target_region)
        except (BotoCoreError, ClientError, NoCredentialsError, ProfileNotFound) as exc:
            raise AwsAccessError(
                "AWS authentication is unavailable. Configure the standard credential chain "
                "or an assumable IAM role."
            ) from exc

