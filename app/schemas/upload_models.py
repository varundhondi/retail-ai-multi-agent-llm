"""Backward-compatibility module re-exporting canonical upload schemas."""

from __future__ import annotations

from app.schemas.upload import ErrorResponse, UploadMetadata, UploadResponse

__all__ = ["UploadMetadata", "UploadResponse", "ErrorResponse"]

