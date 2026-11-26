"""Reusable file validation utilities for the application.

These helpers are intentionally independent from business logic and can be used
by uploads, processing services, or any other module that works with files.
"""

from __future__ import annotations

import hashlib
import re
from pathlib import Path
from typing import Any


class FileValidationError(ValueError):
    """Raised when a file fails validation."""


class FileNotFoundError(FileValidationError):
    """Raised when a file path does not exist."""


class UnsupportedFileTypeError(FileValidationError):
    """Raised when a file extension is not supported."""


class FileTooLargeError(FileValidationError):
    """Raised when a file exceeds the configured size limit."""


class InvalidFilenameError(FileValidationError):
    """Raised when a filename fails validation."""


class EmptyFileError(FileValidationError):
    """Raised when a file is empty."""


class UnsupportedMimeTypeError(FileValidationError):
    """Raised when MIME type is not supported."""


class FileValidator:
    """Validate uploaded files before persistence."""

    def __init__(self, allowed_extensions: set[str] | None = None, max_size_bytes: int | None = None) -> None:
        """Initialize the validator with supported extensions and size limits.

        Args:
            allowed_extensions: Supported file extensions.
            max_size_bytes: Maximum allowed file size in bytes.
        """
        self.allowed_extensions = allowed_extensions or {".csv", ".xlsx"}
        self.max_size_bytes = max_size_bytes or 25 * 1024 * 1024
        self.supported_mime_types = {"text/csv", "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"}

    def validate_upload(self, filename: str, file_bytes: bytes, mime_type: str | None = None) -> dict[str, Any]:
        """Validate an upload payload and return normalized metadata.

        Args:
            filename: Original upload filename.
            file_bytes: Raw uploaded bytes.
            mime_type: Optional MIME type supplied by the client.

        Returns:
            A dictionary containing validation details.

        Raises:
            FileValidationError: If validation fails.
        """
        self.validate_filename(filename)
        self.validate_empty_file(file_bytes)
        self.validate_extension(filename)
        self.validate_file_size(file_bytes)
        self.validate_mime_type(mime_type)

        return {
            "filename": filename,
            "extension": Path(filename).suffix.lower(),
            "size_bytes": len(file_bytes),
            "checksum_sha256": hashlib.sha256(file_bytes).hexdigest(),
            "mime_type": mime_type or "application/octet-stream",
        }

    def validate_filename(self, filename: str) -> str:
        """Validate that the filename is present and safe to use."""
        if not filename or not filename.strip():
            raise InvalidFilenameError("Filename is required.")
        if Path(filename).name != filename:
            raise InvalidFilenameError("Filename must not include path segments.")
        if not re.match(r"^[A-Za-z0-9._-]+$", Path(filename).stem):
            raise InvalidFilenameError("Filename contains unsupported characters.")
        return filename

    def validate_extension(self, filename: str) -> str:
        """Validate that the filename uses a supported extension."""
        suffix = Path(filename).suffix.lower()
        if not suffix:
            raise UnsupportedFileTypeError("File has no extension.")
        if suffix not in self.allowed_extensions:
            raise UnsupportedFileTypeError(
                f"Unsupported file extension '{suffix}'. Allowed extensions: {sorted(self.allowed_extensions)}"
            )
        return suffix

    def validate_file_size(self, file_bytes: bytes) -> int:
        """Validate that the uploaded bytes fit within the configured size limit."""
        if len(file_bytes) > self.max_size_bytes:
            raise FileTooLargeError(
                f"File exceeds the maximum allowed size of {self.max_size_bytes} bytes."
            )
        return len(file_bytes)

    def validate_empty_file(self, file_bytes: bytes) -> None:
        """Validate that the uploaded file is not empty."""
        if not file_bytes:
            raise EmptyFileError("Uploaded file is empty.")

    def validate_mime_type(self, mime_type: str | None) -> str | None:
        """Validate the MIME type when provided by the client."""
        if mime_type is None:
            return None
        if mime_type.lower() not in self.supported_mime_types:
            raise UnsupportedMimeTypeError(
                f"Unsupported MIME type '{mime_type}'. Supported MIME types: {sorted(self.supported_mime_types)}"
            )
        return mime_type
