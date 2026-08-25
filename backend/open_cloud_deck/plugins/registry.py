from collections.abc import Iterable

from open_cloud_deck.plugins.base import CloudPlugin, PluginMetadata


class DuplicatePluginError(ValueError):
    pass


class PluginRegistry:
    def __init__(self, plugins: Iterable[CloudPlugin] = ()) -> None:
        self._plugins: dict[str, CloudPlugin] = {}
        for plugin in plugins:
            self.register(plugin)

    def register(self, plugin: CloudPlugin) -> None:
        plugin_id = plugin.metadata.plugin_id
        if plugin_id in self._plugins:
            raise DuplicatePluginError(f"Plugin already registered: {plugin_id}")
        self._plugins[plugin_id] = plugin

    def all(self) -> tuple[CloudPlugin, ...]:
        return tuple(self._plugins.values())

    def metadata(self) -> tuple[PluginMetadata, ...]:
        return tuple(plugin.metadata for plugin in self._plugins.values())

