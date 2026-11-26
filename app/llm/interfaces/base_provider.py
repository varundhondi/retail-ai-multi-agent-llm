"""
Abstract Base Class contract for all LLM provider backends.
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Any

from app.llm.config import LLMConfig
from app.llm.models import LLMRequest, LLMResponse


class ILLMProvider(ABC):
    """
    Provider-agnostic interface that every LLM provider MUST implement.
    
    This contract enforces uniform request execution, structured output handling,
    and health diagnostic checks regardless of the underlying LLM engine.
    """

    def __init__(self, config: LLMConfig) -> None:
        """Initialize the provider instance with configuration settings."""
        self.config = config

    @property
    @abstractmethod
    def provider_name(self) -> str:
        """Return the unique name identifier of the provider implementation."""
        pass

    @property
    @abstractmethod
    def model_name(self) -> str:
        """Return the target model name or tag currently configured."""
        pass

    @abstractmethod
    def generate(self, request: LLMRequest) -> LLMResponse:
        """
        Execute a synchronous text generation request.

        Args:
            request: Standardized request object containing prompt and parameters.

        Returns:
            LLMResponse: Standardized response object containing text and metadata.
            
        Raises:
            LLMProviderError: If the provider backend encounters a failure.
            LLMTimeoutError: If execution exceeds configured timeout.
        """
        pass

    @abstractmethod
    async def generate_async(self, request: LLMRequest) -> LLMResponse:
        """
        Execute an asynchronous text generation request.

        Args:
            request: Standardized request object containing prompt and parameters.

        Returns:
            LLMResponse: Standardized response object containing text and metadata.
            
        Raises:
            LLMProviderError: If the provider backend encounters a failure.
            LLMTimeoutError: If execution exceeds configured timeout.
        """
        pass

    @abstractmethod
    def check_health(self) -> bool:
        """
        Perform a diagnostic check to verify backend provider availability.

        Returns:
            bool: True if the provider service is reachable and functional, False otherwise.
        """
        pass
