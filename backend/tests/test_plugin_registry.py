import pytest
from fastapi import APIRouter

from open_cloud_deck.plugins.base import CloudPlugin, PluginMetadata, PluginPermissions
from open_cloud_deck.plugins.registry import DuplicatePluginError, PluginRegistry


class ExamplePlugin(CloudPlugin):
    @property
    def metadata(self) -> PluginMetadata:
        return PluginMetadata(
            plugin_id="example.plugin",
            name="Example",
            version="0.1.0",
            description="Test plugin",
            permissions=PluginPermissions(),
            capabilities=(),
        )

    @property
    def router(self) -> APIRouter:
        return APIRouter()


def test_registry_rejects_duplicate_plugin_ids() -> None:
    registry = PluginRegistry([ExamplePlugin()])

    with pytest.raises(DuplicatePluginError, match=r"example\.plugin"):
        registry.register(ExamplePlugin())
