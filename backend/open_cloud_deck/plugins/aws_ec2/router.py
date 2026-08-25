from typing import Annotated

from fastapi import APIRouter, Header, HTTPException, Query, status
from starlette.concurrency import run_in_threadpool

from open_cloud_deck.api.dependencies import AuditSink, AwsProvider, RuntimeSettings
from open_cloud_deck.core.audit import AuditEvent
from open_cloud_deck.core.errors import MutationDisabledError, OpenCloudDeckError
from open_cloud_deck.plugins.aws_ec2.schemas import (
    CpuMetricSeries,
    Ec2ActionRequest,
    Ec2ActionResult,
    Ec2InstanceList,
)
from open_cloud_deck.plugins.aws_ec2.service import Ec2Service

router = APIRouter(prefix="/ec2", tags=["aws-ec2"])


@router.get("/instances", response_model=Ec2InstanceList)
async def list_instances(
    provider: AwsProvider,
    settings: RuntimeSettings,
    region: Annotated[str | None, Query()] = None,
) -> Ec2InstanceList:
    service = Ec2Service(provider, region or settings.aws_region)
    return await run_in_threadpool(service.list_instances)


@router.get("/instances/{instance_id}/metrics/cpu", response_model=CpuMetricSeries)
async def get_cpu_metrics(
    instance_id: str,
    provider: AwsProvider,
    settings: RuntimeSettings,
    region: Annotated[str | None, Query()] = None,
    hours: Annotated[int, Query(ge=1, le=24)] = 3,
) -> CpuMetricSeries:
    service = Ec2Service(provider, region or settings.aws_region)
    return await run_in_threadpool(service.cpu_metrics, instance_id, hours)


@router.post(
    "/instances/{instance_id}/actions",
    response_model=Ec2ActionResult,
    status_code=status.HTTP_202_ACCEPTED,
)
async def perform_instance_action(
    instance_id: str,
    request: Ec2ActionRequest,
    provider: AwsProvider,
    settings: RuntimeSettings,
    audit: AuditSink,
    confirmation: Annotated[str | None, Header(alias="X-OpenCloudDeck-Confirm")] = None,
    region: Annotated[str | None, Query()] = None,
) -> Ec2ActionResult:
    if not settings.aws_allow_mutations:
        raise MutationDisabledError(
            "AWS mutations are disabled. Set OCD_AWS_ALLOW_MUTATIONS=true to opt in."
        )
    if confirmation != instance_id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Confirm this action by sending the exact instance ID in "
            "X-OpenCloudDeck-Confirm.",
        )

    service = Ec2Service(provider, region or settings.aws_region)
    try:
        result = await run_in_threadpool(service.perform_action, instance_id, request.action)
    except OpenCloudDeckError:
        audit.record(
            AuditEvent(
                action=f"ec2.instance.{request.action.value}",
                resource_type="aws.ec2.instance",
                resource_id=instance_id,
                outcome="failed",
            )
        )
        raise

    audit.record(
        AuditEvent(
            action=f"ec2.instance.{request.action.value}",
            resource_type="aws.ec2.instance",
            resource_id=instance_id,
            outcome="accepted",
            details={"operation_id": result.operation_id},
        )
    )
    return result

