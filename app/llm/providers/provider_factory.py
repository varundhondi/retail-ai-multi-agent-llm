"""
Factory for instantiating LLM provider implementations.
"""

from __future__ import annotations

import logging
from typing import Type

from app.llm.config import LLMConfig, LLMProviderType
from app.llm.exceptions import LLMConfigurationError
from app.llm.interfaces.base_provider import ILLMProvider
from app.llm.providers.ollama_provider import OllamaProvider

logger = logging.getLogger(__name__)


class ProviderFactory:
    """
    Factory class responsible for creating ILLMProvider instances.
    
    Ensures LLMManager never instantiates concrete provider classes directly,
    maintaining strict Dependency Inversion and Open/Closed principles.
    """

    _registry: dict[str, Type[ILLMProvider]] = {
        "ollama": OllamaProvider,
    }

    @classmethod
    def register_provider_class(cls, name: str, provider_cls: Type[ILLMProvider]) -> None:
        """
        Register a new provider concrete implementation class in the factory.

        Args:
            name: Provider key identifier (e.g., 'gemini', 'openai').
            provider_cls: Subclass implementing ILLMProvider.
        """
        cls._registry[name.lower()] = provider_cls
        logger.info(f"Registered provider implementation '{name}' in ProviderFactory")

    @classmethod
    def create_provider(cls, config: LLMConfig, verify_health: bool = False) -> ILLMProvider:
        """
        Instantiate and return an ILLMProvider based on configuration.

        Args:
            config: LLMConfig object specifying provider type, model, and parameters.
            verify_health: If True, executes health check during instantiation.

        Returns:
            ILLMProvider: Instantiated concrete provider object.

        Raises:
            LLMConfigurationError: If requested provider type is unknown or unregistered.
        """
        provider_key = str(config.provider).lower()

        if provider_key not in cls._registry:
            raise LLMConfigurationError(
                f"Unsupported LLM provider type '{provider_key}'. Available providers: {list(cls._registry.keys())}"
            )

        provider_cls = cls._registry[provider_key]
        instance = provider_cls(config)

        if verify_health:
            is_healthy = instance.check_health()
            if not is_healthy:
                logger.warning(
                    f"Provider '{instance.provider_name}' created but failed initial health check at '{config.base_url}'"
                )

        return instance
