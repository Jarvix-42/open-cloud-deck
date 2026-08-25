import logging
from importlib.metadata import entry_points

from open_cloud_deck.plugins.base import CloudPlugin


def discover_external_plugins(*, enabled: bool) -> tuple[CloudPlugin, ...]:
    """Load explicitly enabled third-party plugins from Python entry points.

    Python plugins execute code inside the API process and are therefore disabled
    by default. A future isolated plugin runtime will remove this trust requirement.
    """

    if not enabled:
        return ()

    discovered: list[CloudPlugin] = []
    logger = logging.getLogger("open_cloud_deck.plugins")
    for entry_point in entry_points(group="open_cloud_deck.plugins"):
        loaded = entry_point.load()
        candidate = loaded() if isinstance(loaded, type) else loaded
        if not isinstance(candidate, CloudPlugin):
            logger.warning(
                "invalid_plugin_ignored",
                extra={"entry_point": entry_point.name},
            )
            continue
        discovered.append(candidate)
    return tuple(discovered)

