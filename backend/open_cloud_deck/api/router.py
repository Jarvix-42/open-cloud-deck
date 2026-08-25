from fastapi import APIRouter

from open_cloud_deck.plugins.registry import PluginRegistry


def build_api_router(registry: PluginRegistry) -> APIRouter:
    router = APIRouter()

    @router.get("/plugins", tags=["platform"])
    def list_plugins():
        return {"items": registry.metadata(), "count": len(registry.all())}

    for plugin in registry.all():
        router.include_router(plugin.router)
    return router

