"""
Configuration models for the LLM Intelligence Layer.
"""

from __future__ import annotations

from enum import Enum
from typing import Final

from pydantic import BaseModel, Field, SecretStr


class LLMProviderType(str, Enum):
    """Enumeration of supported LLM provider backends."""

    OLLAMA = "ollama"
    GEMINI = "gemini"
    OPENAI = "openai"
    AZURE_OPENAI = "azure_openai"


class LLMConfig(BaseModel):
    """Configuration model for LLM provider parameters and execution settings."""

    provider: LLMProviderType = Field(
        default=LLMProviderType.OLLAMA,
        description="Active LLM provider backend type.",
    )
    model: str = Field(
        default="llama3.2:3b",
        description="Target model identifier tag or name.",
    )
    temperature: float = Field(
        default=0.1,
        ge=0.0,
        le=2.0,
        description="Sampling temperature for controlling randomness (0.0 = deterministic).",
    )
    max_tokens: int = Field(
        default=512,
        ge=1,
        le=16384,
        description="Maximum number of tokens to generate in response.",
    )
    context_length: int = Field(
        default=4096,
        ge=512,
        le=128000,
        description="Context window boundary size in tokens.",
    )
    timeout_seconds: float = Field(
        default=30.0,
        ge=1.0,
        le=300.0,
        description="HTTP request timeout limit in seconds.",
    )
    cpu_threads: int = Field(
        default=6,
        ge=1,
        le=64,
        description="Number of CPU worker threads for local model execution.",
    )
    base_url: str = Field(
        default="http://localhost:11434",
        description="Base URL endpoint for local or proxy provider APIs.",
    )
    api_key: SecretStr | None = Field(
        default=None,
        description="Optional API key credential for cloud providers.",
    )

    class Config:
        use_enum_values = True
