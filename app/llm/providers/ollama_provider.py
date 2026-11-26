"""
Concrete Ollama LLM Provider implementation.
"""

from __future__ import annotations

import json
import logging
import time
import urllib.error
import urllib.parse
import urllib.request
from typing import Any

from app.llm.config import LLMConfig
from app.llm.exceptions import LLMProviderError, LLMTimeoutError
from app.llm.interfaces.base_provider import ILLMProvider
from app.llm.models import LLMRequest, LLMResponse

logger = logging.getLogger(__name__)


class OllamaProvider(ILLMProvider):
    """
    Concrete provider implementation for local models hosted via Ollama HTTP API.
    
    Default model: llama3.2:3b-instruct-q4_K_M
    """

    DEFAULT_MODEL = "llama3.2:3b"

    def __init__(self, config: LLMConfig) -> None:
        """
        Initialize the Ollama provider with configuration settings.

        Args:
            config: Configuration object containing base_url, model, timeout, threads, etc.
        """
        super().__init__(config)
        self._base_url = config.base_url.rstrip("/")
        self._target_model = config.model or self.DEFAULT_MODEL

    @property
    def provider_name(self) -> str:
        """Return provider identifier name."""
        return "ollama"

    @property
    def model_name(self) -> str:
        """Return configured target model name."""
        return self._target_model

    def generate(self, request: LLMRequest) -> LLMResponse:
        """
        Execute a synchronous text generation request against the local Ollama API.

        Args:
            request: Standardized request payload.

        Returns:
            LLMResponse: Standardized response payload.
            
        Raises:
            LLMTimeoutError: If execution exceeds timeout limit.
            LLMProviderError: If Ollama backend returns an HTTP error or fails.
        """
        url = f"{self._base_url}/api/generate"
        payload = {
            "model": self._target_model,
            "prompt": request.prompt,
            "stream": False,
            "options": {
                "temperature": request.temperature if request.temperature is not None else self.config.temperature,
                "num_predict": request.max_tokens if request.max_tokens is not None else self.config.max_tokens,
                "num_ctx": self.config.context_length,
                "num_thread": self.config.cpu_threads,
            },
        }

        if request.system_prompt:
            payload["system"] = request.system_prompt
        if request.stop_sequences:
            payload["options"]["stop"] = request.stop_sequences

        json_bytes = json.dumps(payload).encode("utf-8")
        headers = {"Content-Type": "application/json"}

        # Retry logic: max 2 retries (3 total attempts)
        max_retries = 2
        last_exception: Exception | None = None

        start_time = time.perf_counter()

        for attempt in range(max_retries + 1):
            try:
                req = urllib.request.Request(url, data=json_bytes, headers=headers, method="POST")
                with urllib.request.urlopen(req, timeout=self.config.timeout_seconds) as resp:
                    raw_data = resp.read()
                    elapsed_ms = (time.perf_counter() - start_time) * 1000.0

                    resp_json = json.loads(raw_data.decode("utf-8")) if raw_data else {}
                    output_text = resp_json.get("response", "")

                    eval_count = resp_json.get("eval_count")
                    prompt_eval_count = resp_json.get("prompt_eval_count")

                    return LLMResponse(
                        text=output_text,
                        provider=self.provider_name,
                        model=self._target_model,
                        prompt_tokens=prompt_eval_count,
                        completion_tokens=eval_count,
                        latency_ms=round(elapsed_ms, 2),
                        raw_response=resp_json,
                        metadata=request.metadata,
                    )
            except urllib.error.HTTPError as exc:
                err_body = exc.read().decode("utf-8") if hasattr(exc, "read") else ""
                raise LLMProviderError(
                    f"Ollama API HTTP {exc.code} error: {exc.reason}. Details: {err_body}",
                    provider=self.provider_name,
                ) from exc
            except TimeoutError as exc:
                last_exception = LLMTimeoutError(
                    f"Ollama request timed out after {self.config.timeout_seconds}s (Attempt {attempt+1}/{max_retries+1})",
                    provider=self.provider_name,
                )
            except urllib.error.URLError as exc:
                last_exception = LLMProviderError(
                    f"Failed to connect to local Ollama API at {self._base_url}: {exc.reason} (Attempt {attempt+1}/{max_retries+1})",
                    provider=self.provider_name,
                )
            except Exception as exc:
                last_exception = LLMProviderError(
                    f"Unexpected error communicating with Ollama: {exc}",
                    provider=self.provider_name,
                )

            if attempt < max_retries:
                time.sleep(0.5 * (2 ** attempt))

        raise last_exception or LLMProviderError("Ollama generation failed after max retries", provider=self.provider_name)

    async def generate_async(self, request: LLMRequest) -> LLMResponse:
        """
        Execute an asynchronous text generation request.
        
        Currently delegates to synchronous execution within the provider boundary.
        """
        return self.generate(request)

    def check_health(self) -> bool:
        """
        Verify if local Ollama backend is reachable via GET /api/version.

        Returns:
            bool: True if Ollama service responds with HTTP 200, False otherwise.
        """
        url = f"{self._base_url}/api/version"
        try:
            req = urllib.request.Request(url, method="GET")
            with urllib.request.urlopen(req, timeout=3.0) as resp:
                return resp.status == 200
        except Exception as exc:
            logger.debug(f"Ollama health check ping failed: {exc}")
            return False

    def get_model_info(self) -> dict[str, Any]:
        """
        Retrieve list of locally installed models via GET /api/tags.

        Returns:
            dict[str, Any]: Dictionary containing available models list and discovery status.
        """
        url = f"{self._base_url}/api/tags"
        try:
            req = urllib.request.Request(url, method="GET")
            with urllib.request.urlopen(req, timeout=5.0) as resp:
                raw_data = resp.read()
                data = json.loads(raw_data.decode("utf-8")) if raw_data else {}
                models = [m.get("name") for m in data.get("models", [])]
                is_installed = any(self._target_model in m for m in models)
                return {
                    "available_models": models,
                    "target_model": self._target_model,
                    "target_model_installed": is_installed,
                    "status": "healthy" if is_installed else "model_missing",
                }
        except Exception as exc:
            return {
                "available_models": [],
                "target_model": self._target_model,
                "target_model_installed": False,
                "status": f"unreachable: {exc}",
            }
