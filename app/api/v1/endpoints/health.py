"""Health check endpoints for the FastAPI backend."""

from __future__ import annotations

from typing import Any

from fastapi import APIRouter

health_router = APIRouter()


@health_router.get("", response_model=dict[str, Any])
async def health_check() -> dict[str, Any]:
    """Return service health information."""
    return {
        "status": "ok",
        "service": "retail-multi-agent-decision-intelligence-framework",
        "version": "0.1.0",
    }
