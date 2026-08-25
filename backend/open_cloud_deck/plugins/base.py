from abc import ABC, abstractmethod

from fastapi import APIRouter
from pydantic import BaseModel, ConfigDict


class PluginPermissions(BaseModel):
    model_config = ConfigDict(frozen=True)

    read: tuple[str, ...] = ()
    write: tuple[str, ...] = ()


class PluginMetadata(BaseModel):
    model_config = ConfigDict(frozen=True)

    plugin_id: str
    name: str
    version: str
    description: str
    permissions: PluginPermissions
    capabilities: tuple[str, ...]


class CloudPlugin(ABC):
    @property
    @abstractmethod
    def metadata(self) -> PluginMetadata: ...

    @property
    @abstractmethod
    def router(self) -> APIRouter: ...

