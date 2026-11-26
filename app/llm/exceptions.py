"""
Custom exceptions for the LLM Intelligence Layer.
"""

from __future__ import annotations


class LLMException(Exception):
    """Base exception for all errors within the LLM Intelligence Layer."""

    def __init__(self, message: str, provider: str | None = None) -> None:
        super().__init__(message)
        self.message = message
        self.provider = provider

    def __str__(self) -> str:
        if self.provider:
            return f"[{self.provider}] {self.message}"
        return self.message


class LLMConfigurationError(LLMException):
    """Raised when LLM configuration parameters are invalid or missing."""

    pass


class LLMProviderError(LLMException):
    """Raised when an LLM provider encounters an execution or network failure."""

    pass


class LLMTimeoutError(LLMProviderError):
    """Raised when an LLM provider request exceeds the specified timeout threshold."""

    pass


class LLMResponseParsingError(LLMException):
    """Raised when an LLM response fails schema parsing or structural validation."""

    pass


class LLMGroundingValidationError(LLMException):
    """Raised when LLM generated content fails evidence grounding or hallucination checks."""

    pass
