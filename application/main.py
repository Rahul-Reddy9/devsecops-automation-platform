"""FastAPI application factory and ASGI entry point."""

from __future__ import annotations

import logging
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException as StarletteHTTPException

from application.api.routes import router
from application.config import Settings, get_settings
from application.database import create_database_engine
from application.logging_config import configure_logging

logger = logging.getLogger(__name__)


def create_app(settings: Settings | None = None) -> FastAPI:
    """Build an application instance, optionally with explicit test settings."""
    configured = settings or get_settings()
    configure_logging(configured.log_level)
    engine = create_database_engine(configured)

    @asynccontextmanager
    async def lifespan(app: FastAPI) -> AsyncIterator[None]:
        yield
        app.state.database_engine.dispose()

    app = FastAPI(
        title=configured.app_name,
        lifespan=lifespan,
    )
    app.state.settings = configured
    app.state.database_engine = engine
    app.include_router(router)

    @app.exception_handler(StarletteHTTPException)
    async def http_error_handler(
        request: Request, exc: StarletteHTTPException
    ) -> JSONResponse:
        del request
        detail = exc.detail if isinstance(exc.detail, (str, dict, list)) else "Request failed"
        return JSONResponse(status_code=exc.status_code, content={"detail": detail}, headers=exc.headers)

    @app.exception_handler(Exception)
    async def unexpected_error_handler(request: Request, exc: Exception) -> JSONResponse:
        # Exception messages can contain connection strings or other sensitive data.
        logger.error(
            "Unhandled request error for %s (type=%s)",
            request.url.path,
            type(exc).__name__,
        )
        return JSONResponse(
            status_code=500,
            content={"detail": "Internal server error"},
        )

    return app


app = create_app()
