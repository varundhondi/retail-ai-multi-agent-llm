"""Dataset validation endpoint for the FastAPI backend."""

from __future__ import annotations

from pathlib import Path

from fastapi import APIRouter, File, UploadFile, status

from app.core.exceptions import APIException
from app.schemas.validation import ValidationReport
from app.services.dataset_validation_service import DatasetValidationService
from app.services.upload_service import UploadService
from app.utils.file_storage import resolve_dataset_path

validation_router = APIRouter()
validation_service = DatasetValidationService()
upload_service = UploadService()


@validation_router.post(
    "/",
    response_model=ValidationReport,
    status_code=status.HTTP_200_OK,
    summary="Validate an uploaded dataset",
    description="Validate dataset structure, schema, and basic quality rules.",
)
async def validate_dataset(
    file: UploadFile | None = File(None),
    dataset_id: str | None = None,
    file_path: str | None = None,
) -> ValidationReport:
    """Validate an uploaded dataset file stored in centralized storage."""
    target_id = dataset_id
    target_path = file_path

    if isinstance(file, UploadFile) and file.filename:
        upload_result = await upload_service.process_upload(file)
        data = upload_result.data
        target_id = data.dataset_id if hasattr(data, "dataset_id") else data["dataset_id"]

    resolved_path, _ = resolve_dataset_path(dataset_id=target_id, file_path=target_path)
    return validation_service.validate_dataset(resolved_path)

