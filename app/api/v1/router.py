"""API router composition for version 1 of the backend."""

from __future__ import annotations

from fastapi import APIRouter

from app.api.v1.endpoints.health import health_router
from app.api.v1.endpoints.upload import upload_router
from app.api.v1.endpoints.validation import validation_router
from app.api.v1.endpoints.understanding import understanding_router
from app.api.v1.endpoints.eda import eda_router
from app.api.v1.endpoints.visualization import visualization_router
from app.api.v1.endpoints.workflow import workflow_router

api_v1_router = APIRouter()
api_v1_router.include_router(health_router, prefix="/health", tags=["health"])
api_v1_router.include_router(upload_router, prefix="/upload", tags=["upload"])
api_v1_router.include_router(validation_router, prefix="/validate", tags=["validation"])
api_v1_router.include_router(understanding_router, prefix="/understand", tags=["understanding"])
api_v1_router.include_router(eda_router, prefix="/eda", tags=["eda"])
api_v1_router.include_router(visualization_router, prefix="/visualization", tags=["visualization"])
api_v1_router.include_router(workflow_router, prefix="/workflow", tags=["workflow"])

