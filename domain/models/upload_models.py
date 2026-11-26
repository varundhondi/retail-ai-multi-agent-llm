"""Production-ready Pydantic models for the dataset upload module.

These models are designed for enterprise API usage with explicit validation,
field descriptions, examples, and stable schema contracts.
"""

from __future__ import annotations

from datetime import datetime
from typing import Literal
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, field_validator


class UploadMetadata(BaseModel):
    """Structured metadata for a successfully persisted upload."""

    model_config = ConfigDict(
        str_strip_whitespace=True,
        validate_assignment=True,
        json_schema_extra={
            "example": {
                "dataset_id": "550e8400-e29b-41d4-a716-446655440000",
                "original_filename": "sales_2026.csv",
                "saved_filename": "d7f9ac1e9d7e.csv",
                "file_path": "datasets/raw/d7f9ac1e9d7e.csv",
                "file_size_bytes": 1048576,
                "file_extension": ".csv",
                "mime_type": "text/csv",
                "upload_timestamp": "2026-08-02T14:30:00Z",
                "checksum_sha256": "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855",
                "upload_status": "completed",
            }
        },
    )

    dataset_id: UUID = Field(
        ...,
        description="Globally unique identifier for the uploaded dataset.",
        examples=["550e8400-e29b-41d4-a716-446655440000"],
    )
    original_filename: str = Field(
        ...,
        min_length=1,
        max_length=255,
        description="Original filename provided by the client.",
        examples=["sales_2026.csv"],
    )
    saved_filename: str = Field(
        ...,
        min_length=1,
        max_length=255,
        description="Server-generated name used to persist the uploaded file.",
        examples=["d7f9ac1e9d7e.csv"],
    )
    file_path: str = Field(
        ...,
        min_length=1,
        description="Absolute or relative path where the file is stored.",
        examples=["datasets/raw/d7f9ac1e9d7e.csv"],
    )
    file_size_bytes: int = Field(
        ...,
        gt=0,
        description="Size of the stored file in bytes.",
        examples=[1048576],
    )
    file_extension: str = Field(
        ...,
        pattern=r"^\.[a-z0-9]+$",
        description="Stored file extension including the leading dot.",
        examples=[".csv"],
    )
    mime_type: str = Field(
        ...,
        pattern=r"^[a-z0-9!#$%&'*+.^_`|~-]+/[a-z0-9!#$%&'*+.^_`|~-]+$",
        description="Detected MIME type for the uploaded file.",
        examples=["text/csv"],
    )
    upload_timestamp: datetime = Field(
        ...,
        description="UTC time when the upload was persisted.",
        examples=["2026-08-02T14:30:00Z"],
    )
    checksum_sha256: str = Field(
        ...,
        pattern=r"^[A-Fa-f0-9]{64}$",
        description="SHA-256 checksum of the stored file.",
        examples=["e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855"],
    )
    upload_status: Literal["completed", "processing", "failed"] = Field(
        default="completed",
        description="Current lifecycle status of the upload operation.",
        examples=["completed"],
    )

    @field_validator("file_extension")
    @classmethod
    def normalize_extension(cls, value: str) -> str:
        """Normalize extensions to lowercase for consistency."""
        return value.lower()


class UploadResponse(BaseModel):
    """Standard success response for upload requests."""

    model_config = ConfigDict(
        str_strip_whitespace=True,
        json_schema_extra={
            "example": {
                "success": True,
                "message": "Upload completed successfully",
                "data": {
                    "dataset_id": "550e8400-e29b-41d4-a716-446655440000",
                    "original_filename": "sales_2026.csv",
                    "saved_filename": "d7f9ac1e9d7e.csv",
                    "file_path": "datasets/raw/d7f9ac1e9d7e.csv",
                    "file_size_bytes": 1048576,
                    "file_extension": ".csv",
                    "mime_type": "text/csv",
                    "upload_timestamp": "2026-08-02T14:30:00Z",
                    "checksum_sha256": "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855",
                    "upload_status": "completed",
                },
            }
        },
    )

    success: bool = Field(default=True, description="Indicates whether the upload request succeeded.", examples=[True])
    message: str = Field(
        default="Upload completed successfully",
        min_length=1,
        description="Human-readable status message for the operation.",
        examples=["Upload completed successfully"],
    )
    data: UploadMetadata = Field(..., description="Structured metadata about the persisted upload.")


class ErrorResponse(BaseModel):
    """Standard error response for failed upload requests."""

    model_config = ConfigDict(
        str_strip_whitespace=True,
        json_schema_extra={
            "example": {
                "success": False,
                "error": "Uploaded file is empty.",
                "error_code": "EMPTY_FILE",
                "details": ["The uploaded payload contained zero bytes."],
            }
        },
    )

    success: bool = Field(default=False, description="Indicates whether the request succeeded.", examples=[False])
    error: str = Field(
        ...,
        min_length=1,
        description="Human-readable error summary.",
        examples=["Uploaded file is empty."],
    )
    error_code: str = Field(
        ...,
        min_length=1,
        description="Stable machine-readable identifier for the error.",
        examples=["EMPTY_FILE"],
    )
    details: list[str] | None = Field(
        default=None,
        description="Optional list of validation or processing details for troubleshooting.",
        examples=[["The uploaded payload contained zero bytes."]],
    )
