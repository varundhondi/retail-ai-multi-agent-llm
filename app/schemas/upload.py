"""Canonical Pydantic response and request models for upload endpoints."""

from __future__ import annotations

from datetime import datetime
from typing import Any

from pydantic import BaseModel, ConfigDict, Field


class UploadMetadata(BaseModel):
    """Structured metadata returned for a completed dataset upload."""

    model_config = ConfigDict(extra="ignore", str_strip_whitespace=True)

    dataset_id: str | None = Field(default=None, description="Unique dataset identifier")
    original_filename: str = Field(..., description="Original uploaded filename")
    saved_filename: str | None = Field(default=None, description="Persisted filename on disk")
    stored_path: str = Field(..., description="Local server storage path for the file")
    size_bytes: int = Field(..., ge=0, description="Size of the saved file in bytes")
    file_extension: str | None = Field(default=None, description="Stored file extension")
    mime_type: str | None = Field(default=None, description="Detected MIME type")
    upload_timestamp: str | datetime | None = Field(default=None, description="UTC upload timestamp")
    checksum_sha256: str | None = Field(default=None, description="SHA-256 checksum of stored file")
    upload_status: str = Field(default="completed", description="Upload status")


class UploadResponse(BaseModel):
    """Canonical upload response payload supporting structured UploadMetadata or dict payload."""

    model_config = ConfigDict(extra="ignore", str_strip_whitespace=True)

    success: bool = Field(default=True, description="Whether the upload completed successfully")
    message: str = Field(default="Upload completed successfully", description="Human-readable status")
    data: UploadMetadata | dict[str, Any] = Field(default_factory=dict, description="Uploaded dataset file metadata")


class ErrorResponse(BaseModel):
    """Structured error response payload for upload failures."""

    model_config = ConfigDict(extra="ignore", str_strip_whitespace=True)

    success: bool = Field(default=False, description="Whether the request succeeded")
    error: str = Field(..., description="Error message")
    details: list[str] | None = Field(default=None, description="Optional validation details")

