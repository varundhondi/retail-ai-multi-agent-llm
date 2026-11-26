"""FastAPI router for dataset file uploads."""

from __future__ import annotations

import logging

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile, status

from analytics.upload_service import UploadService
from app.schemas.upload_models import UploadResponse
from app.utils.file_validator import FileValidationError, FileValidator
from config.settings import settings

logger = logging.getLogger(__name__)

router = APIRouter(tags=["upload"])


def get_upload_service() -> UploadService:
    """Create and return an UploadService dependency."""
    return UploadService()


def get_file_validator() -> FileValidator:
    """Create and return a FileValidator dependency."""
    return FileValidator(allowed_extensions=settings.allowed_extensions, max_size_bytes=settings.max_upload_size)


@router.post(
    "/upload",
    summary="Upload a dataset file",
    description="Upload a CSV or Excel file for downstream processing.",
    response_description="Upload result metadata",
    status_code=status.HTTP_201_CREATED,
    response_model=UploadResponse,
)
async def upload_file(
    file: UploadFile = File(...),
    service: UploadService = Depends(get_upload_service),
    validator: FileValidator = Depends(get_file_validator),
) -> UploadResponse:
    """Upload and persist a dataset file.

    The route performs only transport-level work and delegates validation and
    persistence to dedicated components.
    """
    logger.info("Upload request received", extra={"filename": file.filename})

    try:
        file_bytes = await file.read()
        validation_details = validator.validate_upload(file.filename or "", file_bytes, mime_type=file.content_type)
        logger.info("Upload validation passed", extra=validation_details)

        metadata = service.save_upload(file.filename or "", file_bytes, mime_type=file.content_type)
        logger.info("Upload completed successfully", extra={"dataset_id": metadata.dataset_id})
        return UploadResponse(message="Upload completed successfully", data=metadata)
    except FileValidationError as exc:
        logger.warning("Upload validation failed", extra={"error": str(exc), "filename": file.filename})
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)) from exc
    except OSError as exc:
        logger.exception("Upload persistence failed", extra={"filename": file.filename})
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=str(exc)) from exc
    finally:
        await file.close()
