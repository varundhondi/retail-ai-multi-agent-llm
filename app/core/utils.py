"""Reusable utility helpers independent from business logic."""

from __future__ import annotations

import json
import os
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Optional


class CommonConstants:
    """Common constants shared across the application."""

    SUPPORTED_CSV_EXTENSIONS: tuple[str, ...] = (".csv",)
    SUPPORTED_JSON_EXTENSIONS: tuple[str, ...] = (".json",)
    SUPPORTED_TEXT_EXTENSIONS: tuple[str, ...] = (".txt", ".md")
    MAX_FILE_SIZE_BYTES: int = 500 * 1024 * 1024
    DEFAULT_ENCODING: str = "utf-8"


def validate_file_path(file_path: str | os.PathLike[str]) -> Path:
    """Validate that a file path exists and points to a file."""
    path = Path(file_path)
    if not path.exists():
        raise FileNotFoundError(f"File does not exist: {path}")
    if not path.is_file():
        raise ValueError(f"Path is not a file: {path}")
    return path


def validate_csv_file(file_path: str | os.PathLike[str]) -> Path:
    """Validate that the provided file path points to a CSV file."""
    path = validate_file_path(file_path)
    if path.suffix.lower() not in CommonConstants.SUPPORTED_CSV_EXTENSIONS:
        raise ValueError(f"Expected a CSV file, got: {path.suffix}")
    return path


def read_json_file(file_path: str | os.PathLike[str]) -> dict[str, Any]:
    """Read a JSON file and return its contents as a dictionary."""
    path = validate_file_path(file_path)
    with path.open("r", encoding=CommonConstants.DEFAULT_ENCODING) as handle:
        return json.load(handle)


def write_json_file(file_path: str | os.PathLike[str], payload: dict[str, Any]) -> None:
    """Write a dictionary to a JSON file."""
    path = Path(file_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding=CommonConstants.DEFAULT_ENCODING) as handle:
        json.dump(payload, handle, indent=2, ensure_ascii=False)
        handle.write("\n")


def now_utc() -> datetime:
    """Return the current UTC timestamp."""
    return datetime.now(timezone.utc)


def format_timestamp(value: Optional[datetime] = None) -> str:
    """Format a datetime object into a standard ISO string."""
    timestamp = value or now_utc()
    return timestamp.isoformat()
