# Plugin development

Built-in plugins implement `CloudPlugin` from `open_cloud_deck.plugins.base` and are registered in
the platform registry.

## Minimum contract

```python
from fastapi import APIRouter

from open_cloud_deck.plugins.base import CloudPlugin, PluginMetadata, PluginPermissions


class Route53Plugin(CloudPlugin):
    @property
    def metadata(self) -> PluginMetadata:
        return PluginMetadata(
            plugin_id="aws.route53",
            name="Amazon Route 53",
            version="0.1.0",
            description="Manage hosted zones and DNS records.",
            permissions=PluginPermissions(
                read=("route53:ListHostedZones", "route53:ListResourceRecordSets"),
                write=("route53:ChangeResourceRecordSets",),
            ),
            capabilities=("zone.list", "record.list", "record.change"),
        )

    @property
    def router(self) -> APIRouter:
        return router
```

## External package registration

An independently distributed Python package can advertise a plugin through `pyproject.toml`:

```toml
[project.entry-points."open_cloud_deck.plugins"]
aws_route53 = "clouddeck_route53.plugin:Route53Plugin"
```

External Python plugins execute inside the API process. They are disabled by default and must be
explicitly enabled with `OCD_EXTERNAL_PLUGINS_ENABLED=true`. Install only reviewed packages.

Future releases will introduce an isolated plugin runtime and a schema-driven frontend extension
contract.

