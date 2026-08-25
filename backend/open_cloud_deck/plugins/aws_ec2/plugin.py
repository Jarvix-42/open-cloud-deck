from fastapi import APIRouter

from open_cloud_deck.plugins.aws_ec2.router import router
from open_cloud_deck.plugins.base import CloudPlugin, PluginMetadata, PluginPermissions


class Ec2Plugin(CloudPlugin):
    @property
    def metadata(self) -> PluginMetadata:
        return PluginMetadata(
            plugin_id="aws.ec2",
            name="Amazon EC2",
            version="0.1.0",
            description="Discover, monitor, and safely operate EC2 instances.",
            permissions=PluginPermissions(
                read=(
                    "ec2:DescribeInstances",
                    "cloudwatch:GetMetricStatistics",
                ),
                write=(
                    "ec2:StartInstances",
                    "ec2:StopInstances",
                    "ec2:RebootInstances",
                ),
            ),
            capabilities=(
                "instance.list",
                "instance.metrics.cpu",
                "instance.start",
                "instance.stop",
                "instance.reboot",
            ),
        )

    @property
    def router(self) -> APIRouter:
        return router

