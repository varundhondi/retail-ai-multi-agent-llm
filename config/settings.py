"""Centralized application settings using pydantic-settings.

This module loads configuration from environment variables and a local .env file,
providing a production-ready singleton for runtime use.
"""

from __future__ import annotations

from pathlib import Path
from typing import Final

from pydantic import Field, field_validator, ValidationInfo
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings loaded from environment variables or a .env file."""

    model_config: Final[SettingsConfigDict] = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        env_prefix="",
        extra="ignore",
        case_sensitive=False,
        validate_default=True,
    )

    app_name: str = Field(default="Retail Multi-Agent Decision Intelligence Framework", description="Application display name")
    app_version: str = Field(default="0.1.0", description="Application semantic version")
    debug: bool = Field(default=False, description="Enable debug mode for local development")
    dataset_storage_path: str = Field(default="datasets/raw", description="Directory for persisted uploaded datasets")
    max_upload_size: int = Field(default=25 * 1024 * 1024, gt=0, description="Maximum upload size in bytes")
    allowed_file_extensions: str = Field(default=".csv,.xlsx", description="Comma-separated list of allowed file extensions")
    log_level: str = Field(default="INFO", description="Application logging level")

    @field_validator("app_name", "app_version", "dataset_storage_path", "log_level")
    @classmethod
    def validate_non_empty_strings(cls, value: str, info: ValidationInfo) -> str:
        """Ensure required string settings are not blank."""
        if not value or not value.strip():
            raise ValueError(f"{info.field_name} cannot be empty")
        return value.strip()

    @field_validator("allowed_file_extensions")
    @classmethod
    def normalize_allowed_extensions(cls, value: str) -> str:
        """Normalize the extension list to a predictable comma-separated form."""
        normalized = ",".join(
            extension.strip().lower()
            for extension in value.split(",")
            if extension.strip()
        )
        if not normalized:
            raise ValueError("allowed_file_extensions cannot be empty")
        return normalized

    @field_validator("log_level")
    @classmethod
    def validate_log_level(cls, value: str) -> str:
        """Validate that log level is a supported Python logging level."""
        allowed_levels = {"CRITICAL", "ERROR", "WARNING", "INFO", "DEBUG", "NOTSET"}
        normalized = value.upper()
        if normalized not in allowed_levels:
            raise ValueError(f"log_level must be one of {sorted(allowed_levels)}")
        return normalized

    @property
    def allowed_extensions(self) -> set[str]:
        """Return allowed file extensions as a normalized set."""
        return {
            extension.strip().lower()
            for extension in self.allowed_file_extensions.split(",")
            if extension.strip()
        }

    @property
    def storage_path(self) -> Path:
        """Return the configured storage path as a Path object."""
        return Path(self.dataset_storage_path)


settings = Settings()
