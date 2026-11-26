"""Centralized application configuration using environment variables."""

from __future__ import annotations

import os
from functools import lru_cache
from typing import Final

from pydantic import Field, ValidationError
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Production-ready application settings loaded from environment variables."""

    model_config: Final[SettingsConfigDict] = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
        case_sensitive=False,
    )

    app_name: str = Field(default="Retail Multi-Agent Decision Intelligence Framework")
    app_version: str = Field(default="0.1.0")
    debug: bool = Field(default=False)
    api_host: str = Field(default="0.0.0.0")
    api_port: int = Field(default=8000)
    api_prefix: str = Field(default="/api/v1")
    llm_api_key: str = Field(default="")
    database_url: str = Field(default="sqlite:///./app.db")
    log_level: str = Field(default="INFO")
    log_format: str = Field(default="%(asctime)s | %(levelname)s | %(name)s | %(message)s")
    cors_origins: str = Field(default="*")

    @property
    def cors_origins_list(self) -> list[str]:
        """Return CORS origins as a list."""
        return [origin.strip() for origin in self.cors_origins.split(",") if origin.strip()]

    @property
    def is_development(self) -> bool:
        """Return whether the application is running in development mode."""
        return self.debug or self.app_name.lower().startswith("dev")


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    """Return a cached settings instance."""
    return Settings()


def reload_settings() -> Settings:
    """Reload settings from the environment and clear the cache."""
    get_settings.cache_clear()
    return get_settings()


def get_env_or_default(key: str, default: str) -> str:
    """Return an environment variable value or a default fallback."""
    return os.getenv(key, default)
