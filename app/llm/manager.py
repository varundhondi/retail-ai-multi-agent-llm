"""
Central LLMManager factory and entry point for the LLM Intelligence Layer.
"""

from __future__ import annotations

import logging
from typing import Any

from app.llm.config import LLMConfig, LLMProviderType
from app.llm.exceptions import LLMConfigurationError, LLMProviderError
from app.llm.interfaces.base_provider import ILLMProvider
from app.llm.models import LLMRequest, LLMResponse

logger = logging.getLogger(__name__)


class LLMManager:
    """
    Central manager and single entry point for all LLM operations in the framework.
    
    Responsible for registering provider instances, routing generation requests,
    managing default configurations, and handling provider fallbacks.
    """

    def __init__(self, default_config: LLMConfig | None = None) -> None:
        """Initialize the LLMManager with default configuration and empty provider registry."""
        self._default_config = default_config or LLMConfig()
        self._providers: dict[str, ILLMProvider] = {}

    @property
    def config(self) -> LLMConfig:
        """Return the active default configuration."""
        return self._default_config

    def register_provider(self, provider: ILLMProvider) -> None:
        """
        Register a concrete ILLMProvider instance.

        Args:
            provider: Implemented provider instance adhering to ILLMProvider.
        """
        name = provider.provider_name.lower()
        self._providers[name] = provider
        logger.info(f"Registered LLM provider '{name}' with model '{provider.model_name}'")

    def get_provider(self, provider_name: str | None = None) -> ILLMProvider:
        """
        Retrieve a registered provider instance by name, or return default active provider.

        Args:
            provider_name: Optional provider name key. If None, uses default_config.provider.

        Returns:
            ILLMProvider: Registered provider instance.

        Raises:
            LLMConfigurationError: If requested provider is not registered.
        """
        target_name = (provider_name or str(self._default_config.provider)).lower()
        if target_name not in self._providers:
            raise LLMConfigurationError(
                f"LLM Provider '{target_name}' is not registered. Registered providers: {list(self._providers.keys())}"
            )
        return self._providers[target_name]

    def generate(self, request: LLMRequest, provider_name: str | None = None) -> LLMResponse:
        """
        Route a generation request to the active or specified LLM provider.

        Args:
            request: Standardized request payload.
            provider_name: Optional override provider name.

        Returns:
            LLMResponse: Standardized response payload.
        """
        provider = self.get_provider(provider_name)
        logger.debug(f"Routing generation request to provider '{provider.provider_name}'")
        return provider.generate(request)

    async def generate_async(self, request: LLMRequest, provider_name: str | None = None) -> LLMResponse:
        """
        Route an asynchronous generation request to the active or specified LLM provider.

        Args:
            request: Standardized request payload.
            provider_name: Optional override provider name.

        Returns:
            LLMResponse: Standardized response payload.
        """
        provider = self.get_provider(provider_name)
        logger.debug(f"Routing async generation request to provider '{provider.provider_name}'")
        return await provider.generate_async(request)

    def check_active_provider_health(self) -> bool:
        """Check health status of the currently active default provider."""
        try:
            provider = self.get_provider()
            return provider.check_health()
        except Exception as exc:
            logger.warning(f"Active provider health check failed: {exc}")
            return False
