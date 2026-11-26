"""FastAPI application factory and global configuration."""

from __future__ import annotations

import logging
from typing import Any

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

from app.api.v1.router import api_v1_router
from app.core.config import Settings, get_settings
from app.core.exceptions import APIException
from app.core.logging import configure_logging
from app.middleware.request_logging import request_logging_middleware


logger = logging.getLogger(__name__)


def create_app(settings: Settings | None = None) -> FastAPI:
    """Create and configure the FastAPI application instance."""
    app_settings = settings or get_settings()
    configure_logging(app_settings.log_level)

    app = FastAPI(
        title=app_settings.app_name,
        version=app_settings.app_version,
        description="Backend boilerplate for the Retail Multi-Agent Decision Intelligence Framework.",
        docs_url="/docs",
        redoc_url="/redoc",
    )

    app.include_router(api_v1_router, prefix=app_settings.api_prefix)
    app.middleware("http")(request_logging_middleware)

    @app.exception_handler(APIException)
    async def api_exception_handler(_: Request, exc: APIException) -> JSONResponse:
        """Handle application-level exceptions with a consistent response format."""
        return JSONResponse(
            status_code=exc.status_code,
            content={"success": False, "error": exc.message},
        )

    @app.exception_handler(RequestValidationError)
    async def validation_exception_handler(_: Request, exc: RequestValidationError) -> JSONResponse:
        """Handle request validation failures."""
        return JSONResponse(
            status_code=422,
            content={
                "success": False,
                "error": "Validation failed",
                "details": exc.errors(),
            },
        )

    @app.exception_handler(Exception)
    async def unhandled_exception_handler(_: Request, exc: Exception) -> JSONResponse:
        """Handle unexpected server errors gracefully."""
        logger.exception("Unhandled exception", exc_info=exc)
        return JSONResponse(
            status_code=500,
            content={"success": False, "error": "Internal server error"},
        )

    @app.get("/", include_in_schema=False)
    async def root() -> dict[str, Any]:
        """Return a simple root endpoint for basic availability checks."""
        return {"message": "Retail Multi-Agent Decision Intelligence Framework API"}

    return app


app = create_app()
