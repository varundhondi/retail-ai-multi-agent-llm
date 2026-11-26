"""Production-ready upload service for dataset files.

This module is intentionally independent of FastAPI so it can be reused by
multiple entry points or background processes while preserving clean
architecture boundaries.
"""

from __future__ import annotations

import hashlib
import logging
from datetime import datetime, timezone
from pathlib import Path
from typing import Any
from uuid import uuid4

import pandas as pd

from analytics.dataset_validator import DatasetValidator
from app.schemas.upload_models import UploadMetadata
from config.settings import settings
from domain.models.validation_models import DatasetValidationReport

logger = logging.getLogger(__name__)


class UploadService:
    """Persist uploaded dataset files and return structured metadata and validation results."""

    def __init__(self, storage_dir: str | Path | None = None) -> None:
        """Initialize the service with storage configuration.

        Args:
            storage_dir: Directory where uploaded files should be stored.
        """
        self.storage_dir = Path(storage_dir or settings.dataset_storage_path)
        self.storage_dir.mkdir(parents=True, exist_ok=True)
        self.validator = DatasetValidator()

    def process_upload(
        self,
        file_name: str,
        file_bytes: bytes,
        *,
        mime_type: str | None = None,
        validate_dataset: bool = True,
    ) -> dict[str, Any]:
        """Persist a file and validate it when applicable.

        Args:
            file_name: Original uploaded file name.
            file_bytes: Raw file contents as bytes.
            mime_type: Optional detected MIME type.
            validate_dataset: Whether to run dataset validation after persistence.

        Returns:
            A dictionary containing upload metadata and validation report.

        Raises:
            OSError: If the file cannot be written to disk.
        """
        metadata = self._persist_file(file_name=file_name, file_bytes=file_bytes, mime_type=mime_type)

        validation_report: DatasetValidationReport | None = None
        if validate_dataset and self._is_tabular_file(file_name):
            try:
                dataframe = self._load_dataframe(file_name=file_name, file_bytes=file_bytes)
                validation_report = self.validator.validate_dataframe(dataframe, dataset_name=metadata.original_filename)
            except Exception as exc:  # pylint: disable=broad-except
                logger.warning("Dataset validation skipped for %s due to: %s", file_name, exc)
                validation_report = None

        return {
            "metadata": metadata,
            "validation_report": validation_report,
        }

    def _persist_file(self, file_name: str, file_bytes: bytes, *, mime_type: str | None = None) -> UploadMetadata:
        """Persist a file to disk and return structured metadata."""
        unique_name = self._build_unique_filename(file_name)
        destination = self.storage_dir / unique_name

        try:
            destination.write_bytes(file_bytes)
        except OSError as exc:
            logger.exception("Upload failed for file: %s", file_name)
            raise OSError(f"Could not save uploaded file: {file_name}") from exc

        file_size = destination.stat().st_size
        checksum = hashlib.sha256(file_bytes).hexdigest()
        metadata = UploadMetadata(
            dataset_id=str(uuid4()),
            original_filename=file_name,
            saved_filename=unique_name,
            file_path=str(destination),
            file_size_bytes=file_size,
            file_extension=Path(file_name).suffix.lower(),
            mime_type=mime_type or "application/octet-stream",
            upload_timestamp=datetime.now(timezone.utc),
            checksum_sha256=checksum,
            upload_status="completed",
        )

        logger.info("Upload completed", extra={"saved_filename": unique_name, "size_bytes": file_size})
        return metadata

    def _is_tabular_file(self, file_name: str) -> bool:
        """Return True for files that can be validated as tabular datasets."""
        return Path(file_name).suffix.lower() in {".csv", ".xlsx", ".xls"}

    def _load_dataframe(self, file_name: str, file_bytes: bytes) -> pd.DataFrame:
        """Load file bytes into a pandas DataFrame using the appropriate parser."""
        suffix = Path(file_name).suffix.lower()
        if suffix == ".csv":
            return pd.read_csv(pd.io.common.BytesIO(file_bytes))
        if suffix in {".xlsx", ".xls"}:
            return pd.read_excel(pd.io.common.BytesIO(file_bytes))
        raise ValueError(f"Unsupported tabular format: {suffix}")

    def _build_unique_filename(self, file_name: str) -> str:
        """Generate a UUID-based file name while preserving the extension."""
        suffix = Path(file_name).suffix.lower()
        unique_suffix = f"{uuid4().hex}{suffix}"
        return unique_suffix
