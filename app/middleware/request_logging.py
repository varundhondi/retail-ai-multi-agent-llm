"""HTTP middleware placeholders for request logging and tracing."""

from __future__ import annotations

import logging
from time import perf_counter

from fastapi import Request

logger = logging.getLogger(__name__)


async def request_logging_middleware(request: Request, call_next):
    """Log request metadata and response timing as a middleware placeholder."""
    start_time = perf_counter()
    logger.info("Incoming request: %s %s", request.method, request.url.path)

    response = await call_next(request)

    duration_ms = round((perf_counter() - start_time) * 1000, 2)
    logger.info("Completed request: %s %s in %.2fms", request.method, request.url.path, duration_ms)
    response.headers["X-Request-Duration-Ms"] = str(duration_ms)
    return response
