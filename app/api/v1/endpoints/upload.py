"""Dataset upload endpoints for the FastAPI backend."""

from __future__ import annotations

from typing import Any

from fastapi import APIRouter, File, UploadFile, status

from app.services.upload_service import UploadService
from app.schemas.upload import UploadResponse

upload_router = APIRouter()
service = UploadService()


@upload_router.post(
    "/",
    response_model=UploadResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Upload a dataset file",
    description="Upload a CSV or Excel file and store it safely on disk.",
)
async def upload_dataset(file: UploadFile = File(...)) -> UploadResponse:
    """Upload a dataset file and return structured metadata."""
    return await service.process_upload(file)
