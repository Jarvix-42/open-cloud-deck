from typing import Annotated

from fastapi import Depends, Request

from open_cloud_deck.core.audit import AuditLogger
from open_cloud_deck.core.config import Settings
from open_cloud_deck.security.aws_sessions import AwsClientProvider


def get_runtime_settings(request: Request) -> Settings:
    return request.app.state.settings


def get_aws_client_provider(request: Request) -> AwsClientProvider:
    return request.app.state.aws_client_provider


def get_audit_logger(request: Request) -> AuditLogger:
    return request.app.state.audit_logger


RuntimeSettings = Annotated[Settings, Depends(get_runtime_settings)]
AwsProvider = Annotated[AwsClientProvider, Depends(get_aws_client_provider)]
AuditSink = Annotated[AuditLogger, Depends(get_audit_logger)]

