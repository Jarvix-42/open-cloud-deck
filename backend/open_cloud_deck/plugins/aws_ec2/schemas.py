from datetime import datetime
from enum import StrEnum

from pydantic import BaseModel, Field


class Ec2Instance(BaseModel):
    instance_id: str
    name: str
    state: str
    instance_type: str
    availability_zone: str
    private_ip: str | None = None
    public_ip: str | None = None
    platform: str
    launch_time: datetime
    monitoring: str


class Ec2InstanceList(BaseModel):
    items: list[Ec2Instance]
    count: int
    region: str


class MetricPoint(BaseModel):
    timestamp: datetime
    value: float = Field(description="Metric value as a percentage")


class CpuMetricSeries(BaseModel):
    instance_id: str
    period_seconds: int
    points: list[MetricPoint]


class Ec2Action(StrEnum):
    START = "start"
    STOP = "stop"
    REBOOT = "reboot"


class Ec2ActionRequest(BaseModel):
    action: Ec2Action


class Ec2ActionResult(BaseModel):
    operation_id: str
    instance_id: str
    action: Ec2Action
    accepted: bool
    message: str

