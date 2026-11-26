"""Dataset understanding endpoint for the FastAPI backend."""

from __future__ import annotations

from pathlib import Path

from fastapi import APIRouter, File, UploadFile, status

from app.core.exceptions import APIException
from app.schemas.understanding import DatasetUnderstandingReport
from app.services.dataset_understanding_service import DatasetUnderstandingService
from app.services.upload_service import UploadService
from app.utils.file_storage import resolve_dataset_path

understanding_router = APIRouter()
understanding_service = DatasetUnderstandingService()
upload_service = UploadService()


@understanding_router.post(
    "/",
    response_model=DatasetUnderstandingReport,
    status_code=status.HTTP_200_OK,
    summary="Understand a dataset",
    description="Read a dataset and return structured metadata without using LLMs.",
)
async def understand_dataset(
    file: UploadFile | None = File(None),
    dataset_id: str | None = None,
    file_path: str | None = None,
) -> DatasetUnderstandingReport:
    """Understand a dataset file stored in centralized storage."""
    target_id = dataset_id
    target_path = file_path

    if isinstance(file, UploadFile) and file.filename:
        upload_result = await upload_service.process_upload(file)
        data = upload_result.data
        target_id = data.dataset_id if hasattr(data, "dataset_id") else data["dataset_id"]

    resolved_path, _ = resolve_dataset_path(dataset_id=target_id, file_path=target_path)
    return understanding_service.understand_dataset(resolved_path)

