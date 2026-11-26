"""Service layer for dataset upload handling."""

from __future__ import annotations

import hashlib
import os
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from fastapi import UploadFile, status

from app.core.exceptions import APIException
from app.core.utils import CommonConstants, validate_file_path
from app.schemas.upload import UploadResponse
from app.utils.file_storage import get_uploads_dir, register_dataset, save_uploaded_file


class UploadService:
    """Handle dataset file upload, validation, and persistence."""

    def __init__(self, storage_root: str | os.PathLike[str] | None = None) -> None:
        self.storage_root = Path(storage_root or get_uploads_dir()).resolve()
        self.storage_root.mkdir(parents=True, exist_ok=True)

    async def process_upload(self, file: UploadFile) -> UploadResponse:
        """Validate and persist an uploaded dataset file."""
        if not file.filename:
            raise APIException("No filename provided", status_code=status.HTTP_400_BAD_REQUEST)

        if not self._is_supported_file(file.filename):
            raise APIException(
                "Unsupported file type. Only CSV and Excel (.xlsx) files are allowed",
                status_code=status.HTTP_400_BAD_REQUEST,
            )

        if file.size is not None and file.size > CommonConstants.MAX_FILE_SIZE_BYTES:
            raise APIException(
                "File exceeds the maximum allowed size",
                status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
            )

        import uuid
        dataset_id = str(uuid.uuid4())
        suffix = Path(file.filename).suffix.lower()
        destination_path = self.storage_root / f"{dataset_id}{suffix}"
        saved_path = await save_uploaded_file(file, destination_path)
        abs_stored_path = str(saved_path.resolve())

        metadata = {
            "dataset_id": dataset_id,
            "original_filename": file.filename,
            "stored_filename": saved_path.name,
            "stored_path": abs_stored_path,
            "size_bytes": saved_path.stat().st_size,
            "file_extension": suffix,
            "uploaded_at": datetime.now(timezone.utc).isoformat(),
            "content_type": file.content_type or "application/octet-stream",
        }

        register_dataset(dataset_id, metadata)

        return UploadResponse(success=True, message="File uploaded successfully", data=metadata)


    def _is_supported_file(self, filename: str) -> bool:
        """Return True when the filename extension is supported."""
        extension = Path(filename).suffix.lower()
        return extension in {".csv", ".xlsx"}

    def _build_destination_path(self, filename: str) -> Path:
        """Generate a unique storage path for an uploaded file."""
        timestamp = datetime.now(timezone.utc).strftime("%Y%m%d%H%M%S")
        digest = hashlib.sha256(filename.encode("utf-8")).hexdigest()[:12]
        suffix = Path(filename).suffix.lower()
        unique_name = f"{timestamp}_{digest}{suffix}"
        return self.storage_root / unique_name
