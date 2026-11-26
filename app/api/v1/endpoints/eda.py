"""EDA endpoint for the FastAPI backend."""

from __future__ import annotations

from pathlib import Path

from fastapi import APIRouter, File, UploadFile, status

from app.core.exceptions import APIException
from app.schemas.eda import EDAReport
from app.services.eda_service import EDAService
from app.services.upload_service import UploadService
from app.utils.file_storage import resolve_dataset_path

eda_router = APIRouter()
eda_service = EDAService()
upload_service = UploadService()


@eda_router.post(
    "/",
    response_model=EDAReport,
    status_code=status.HTTP_200_OK,
    summary="Generate exploratory data analysis",
    description="Return structured exploratory data analysis results without generating charts.",
)
async def run_eda(
    file: UploadFile | None = File(None),
    dataset_id: str | None = None,
    file_path: str | None = None,
) -> EDAReport:
    """Generate an EDA report for an uploaded dataset stored in centralized storage."""
    target_id = dataset_id
    target_path = file_path

    if isinstance(file, UploadFile) and file.filename:
        upload_result = await upload_service.process_upload(file)
        data = upload_result.data
        target_id = data.dataset_id if hasattr(data, "dataset_id") else data["dataset_id"]

    resolved_path, _ = resolve_dataset_path(dataset_id=target_id, file_path=target_path)
    return eda_service.analyze_dataset(resolved_path)

