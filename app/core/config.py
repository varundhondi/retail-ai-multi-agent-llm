"""Backward-compatible configuration wrapper for the FastAPI backend."""

from __future__ import annotations

from app.core.settings import Settings, get_settings, reload_settings

__all__ = ["Settings", "get_settings", "reload_settings"]
