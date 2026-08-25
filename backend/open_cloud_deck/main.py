import logging
import time
from collections.abc import Callable
from uuid import uuid4

from fastapi import FastAPI, Request, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from open_cloud_deck import __version__
from open_cloud_deck.api.router import build_api_router
from open_cloud_deck.core.audit import AuditLogger
from open_cloud_deck.core.config import Settings, get_settings
from open_cloud_deck.core.errors import (
    AwsAccessError,
    AwsOperationError,
    MutationDisabledError,
)
from open_cloud_deck.core.logging import configure_logging
from open_cloud_deck.plugins.aws_ec2 import Ec2Plugin
from open_cloud_deck.plugins.discovery import discover_external_plugins
from open_cloud_deck.plugins.registry import PluginRegistry
from open_cloud_deck.security.aws_sessions import AwsClientProvider, Boto3AwsClientProvider


def create_app(
    *,
    settings: Settings | None = None,
    aws_client_provider: AwsClientProvider | None = None,
) -> FastAPI:
    runtime_settings = settings or get_settings()
    configure_logging(runtime_settings.log_level)

    registry = PluginRegistry(
        [
            Ec2Plugin(),
            *discover_external_plugins(enabled=runtime_settings.external_plugins_enabled),
        ]
    )
    app = FastAPI(
        title=runtime_settings.app_name,
        version=__version__,
        docs_url="/docs",
        redoc_url="/redoc",
    )
    app.state.settings = runtime_settings
    app.state.aws_client_provider = aws_client_provider or Boto3AwsClientProvider(runtime_settings)
    app.state.audit_logger = AuditLogger()
    app.state.plugin_registry = registry

    app.add_middleware(
        CORSMiddleware,
        allow_origins=runtime_settings.cors_origins,
        allow_credentials=True,
        allow_methods=["GET", "POST"],
        allow_headers=["Content-Type", "X-OpenCloudDeck-Confirm", "X-Request-ID"],
    )

    @app.middleware("http")
    async def request_logging(request: Request, call_next: Callable):
        request_id = request.headers.get("X-Request-ID") or str(uuid4())
        started = time.perf_counter()
        response = await call_next(request)
        response.headers["X-Request-ID"] = request_id
        logging.getLogger("open_cloud_deck.http").info(
            "request_completed",
            extra={
                "request_id": request_id,
                "method": request.method,
                "path": request.url.path,
                "status_code": response.status_code,
                "duration_ms": round((time.perf_counter() - started) * 1000, 2),
            },
        )
        return response

    @app.exception_handler(AwsAccessError)
    async def aws_access_error(_: Request, exc: AwsAccessError) -> JSONResponse:
        return JSONResponse(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            content={"code": "aws_access_unavailable", "detail": str(exc)},
        )

    @app.exception_handler(AwsOperationError)
    async def aws_operation_error(_: Request, exc: AwsOperationError) -> JSONResponse:
        return JSONResponse(
            status_code=status.HTTP_502_BAD_GATEWAY,
            content={"code": "aws_operation_failed", "detail": str(exc)},
        )

    @app.exception_handler(MutationDisabledError)
    async def mutation_disabled(_: Request, exc: MutationDisabledError) -> JSONResponse:
        return JSONResponse(
            status_code=status.HTTP_403_FORBIDDEN,
            content={"code": "mutations_disabled", "detail": str(exc)},
        )

    @app.get("/health", tags=["platform"])
    def health():
        return {
            "status": "healthy",
            "service": "open-cloud-deck-api",
            "version": __version__,
            "environment": runtime_settings.environment,
        }

    app.include_router(build_api_router(registry), prefix=runtime_settings.api_prefix)
    return app


app = create_app()
