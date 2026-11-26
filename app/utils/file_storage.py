"""Utilities for safe file storage and path handling."""

from __future__ import annotations

import os
from pathlib import Path
from typing import Any

from fastapi import UploadFile, status

from app.core.exceptions import APIException
from app.core.utils import CommonConstants

import hashlib
import json

_DATASET_REGISTRY: dict[str, dict[str, Any]] = {}


def get_uploads_dir() -> Path:
    """Return canonical uploads storage directory."""
    upload_dir = Path("uploads").resolve()
    upload_dir.mkdir(parents=True, exist_ok=True)
    return upload_dir


def compute_file_sha256(file_path: str | os.PathLike[str]) -> str:
    """Compute SHA-256 cryptographic checksum for a dataset file."""
    path = Path(file_path)
    if not path.exists() or not path.is_file():
        return ""
    hasher = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(65536), b""):
            hasher.update(chunk)
    return hasher.hexdigest()


def get_storage_dir() -> Path:
    """Return storage directory for persistent JSON registry metadata."""
    storage_dir = Path(".storage/datasets").resolve()
    storage_dir.mkdir(parents=True, exist_ok=True)
    return storage_dir


def register_dataset(dataset_id: str, metadata: dict[str, Any]) -> None:
    """Register dataset identity and storage metadata in centralized registry & persistent disk storage."""
    _DATASET_REGISTRY[dataset_id] = metadata
    try:
        persist_file = get_storage_dir() / f"{dataset_id}.json"
        persist_file.write_text(json.dumps(metadata, indent=2), encoding="utf-8")
    except Exception:
        pass


def get_registered_dataset(dataset_id: str) -> dict[str, Any] | None:
    """Retrieve registered dataset metadata by dataset_id."""
    if dataset_id in _DATASET_REGISTRY:
        return _DATASET_REGISTRY[dataset_id]
    
    # Attempt loading from persistent disk storage
    persist_file = get_storage_dir() / f"{dataset_id}.json"
    if persist_file.exists():
        try:
            metadata = json.loads(persist_file.read_text(encoding="utf-8"))
            _DATASET_REGISTRY[dataset_id] = metadata
            return metadata
        except Exception:
            pass
    return None


def resolve_dataset_path(
    dataset_id: str | None = None,
    file_path: str | os.PathLike[str] | None = None,
    upload_dir: str | os.PathLike[str] | None = None,
) -> tuple[Path, str]:
    """
    Resolve dataset_id or file_path to a validated absolute Path in centralized storage.

    Returns:
        tuple[Path, str]: (validated_file_path, dataset_id)
    """
    target_dir = Path(upload_dir or get_uploads_dir()).resolve()
    target_dir.mkdir(parents=True, exist_ok=True)

    if dataset_id:
        reg = get_registered_dataset(dataset_id)
        if reg and "stored_path" in reg and Path(reg["stored_path"]).exists():
            return Path(reg["stored_path"]).resolve(), dataset_id

        # Search central uploads directory for matching dataset_id files
        for entry in target_dir.glob(f"{dataset_id}.*"):
            if entry.is_file():
                return entry.resolve(), dataset_id
        for entry in target_dir.glob(f"*{dataset_id}*"):
            if entry.is_file():
                return entry.resolve(), dataset_id

    if file_path:
        path = Path(file_path)
        if path.exists() and path.is_file():
            resolved_id = dataset_id or path.stem
            return path.resolve(), resolved_id

    raise APIException(
        "Dataset file not found. Provide a valid dataset_id or file_path.",
        status_code=status.HTTP_404_NOT_FOUND,
    )


async def save_uploaded_file(file: UploadFile, destination: str | Path) -> Path:
    """Persist an uploaded file to disk with a safe destination path."""
    destination_path = Path(destination)
    destination_path.parent.mkdir(parents=True, exist_ok=True)

    try:
        contents = await file.read()
    except Exception as exc:  # pragma: no cover - defensive handling
        raise APIException("Failed to read uploaded file", status_code=500) from exc

    if len(contents) > CommonConstants.MAX_FILE_SIZE_BYTES:
        raise APIException("File exceeds the maximum allowed size", status_code=413)

    try:
        destination_path.write_bytes(contents)
    except Exception as exc:  # pragma: no cover - defensive handling
        raise APIException("Failed to save uploaded file", status_code=500) from exc

    return destination_path

