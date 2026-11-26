"""Application-specific exception classes."""

from __future__ import annotations


class APIException(Exception):
    """Base exception for API-level application errors."""

    def __init__(self, message: str, status_code: int = 500) -> None:
        self.message = message
        self.status_code = status_code
        super().__init__(message)
