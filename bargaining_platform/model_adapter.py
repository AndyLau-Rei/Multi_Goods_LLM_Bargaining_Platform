"""Provider-neutral raw LLM generation adapters."""

from __future__ import annotations

import json
import os
import time
from abc import ABC, abstractmethod
from collections import deque
from dataclasses import dataclass
from typing import Any
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen


class AdapterError(RuntimeError):
    """Raised when a provider call cannot produce raw output."""


_MAX_ERROR_DETAIL = 300
_PROVIDER_MESSAGE_KEYS = ("message", "detail", "error_description", "title")


@dataclass(frozen=True)
class GenerationResult:
    """Raw model output and provider-independent generation metadata."""

    text: str
    metadata: dict[str, Any]


class BaseLLMAdapter(ABC):
    """Interface consumed by future agent call flow code."""

    @abstractmethod
    def generate(self, prompt: str | list[dict[str, str]], action_schema: dict) -> GenerationResult:
        """Generate raw text; parsing and validation belong to later tickets."""


class MockLLMAdapter(BaseLLMAdapter):
    """Return queued raw outputs without making a network call."""

    def __init__(self, responses: list[str] | tuple[str, ...], model_version: str = "mock"):
        self._responses = deque(responses)
        self.model_version = model_version

    def generate(self, prompt: str | list[dict[str, str]], action_schema: dict) -> GenerationResult:
        started = time.perf_counter()
        if not self._responses:
            raise AdapterError("Mock response queue is empty")
        text = self._responses.popleft()
        if not isinstance(text, str):
            raise AdapterError("Mock response must be a string")
        return GenerationResult(
            text=text,
            metadata=_metadata(
                self.model_version,
                _prompt_text(prompt),
                text,
                (time.perf_counter() - started) * 1000,
            ),
        )


class OpenAIAdapter(BaseLLMAdapter):
    """Call an OpenAI-compatible chat-completions endpoint using urllib only."""

    def __init__(
        self,
        model: str = "gpt-4o-mini",
        *,
        api_key: str | None = None,
        endpoint: str = "https://api.openai.com/v1/chat/completions",
        provider: str = "openai",
        json_schema: bool = True,
        timeout: float = 30.0,
        max_api_retries: int = 3,
        backoff_seconds: float = 0.5,
    ):
        if max_api_retries < 0:
            raise ValueError("max_api_retries must be non-negative")
        self.model = model
        self.api_key = api_key or os.getenv("LLM_API_KEY")
        self.endpoint = endpoint
        self.provider = provider
        self.json_schema = json_schema
        self.timeout = timeout
        self.max_api_retries = max_api_retries
        self.backoff_seconds = backoff_seconds

    def generate(self, prompt: str | list[dict[str, str]], action_schema: dict) -> GenerationResult:
        if not self.api_key:
            raise AdapterError(
                f"{self.provider} model '{self.model}' has no API key configured; "
                "set LLM_API_KEY or the role-specific key"
            )
        payload = {
            "model": self.model,
            "messages": _messages(prompt),
            "response_format": (
                {
                    "type": "json_schema",
                    "json_schema": {
                        "name": "action",
                        "strict": False,
                        "schema": action_schema,
                    },
                }
                if self.json_schema
                else {"type": "json_object"}
            ),
        }
        started = time.perf_counter()
        for attempt in range(self.max_api_retries + 1):
            try:
                response = self._request_json(payload)
                break
            except Exception as exc:
                if not _retryable(exc) or attempt >= self.max_api_retries:
                    attempts = (
                        f" (attempt {attempt + 1}/{self.max_api_retries + 1})"
                        if self.max_api_retries and attempt
                        else ""
                    )
                    raise AdapterError(
                        f"{self.provider} model '{self.model}' request failed{attempts}: "
                        f"{_error_detail(exc, self.api_key)}"
                    ) from exc
                time.sleep(self.backoff_seconds * (2**attempt))
        text = _response_text(response)
        usage = response.get("usage") or {}
        metadata = _metadata(
            response.get("model", self.model),
            _prompt_text(prompt),
            text,
            (time.perf_counter() - started) * 1000,
            prompt_tokens=usage.get("prompt_tokens"),
            completion_tokens=usage.get("completion_tokens"),
        )
        metadata["api_attempts"] = attempt + 1
        return GenerationResult(text=text, metadata=metadata)

    def _request_json(self, payload: dict) -> dict:
        request = Request(
            self.endpoint,
            data=json.dumps(payload).encode("utf-8"),
            headers={
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json",
            },
            method="POST",
        )
        with urlopen(request, timeout=self.timeout) as response:
            return json.loads(response.read().decode("utf-8"))


class GeminiAdapter(BaseLLMAdapter):
    """Minimal Gemini generateContent adapter using the standard library."""

    def __init__(
        self,
        model: str,
        api_key: str | None,
        base_url: str,
        timeout: float = 30.0,
        *,
        max_api_retries: int = 3,
        backoff_seconds: float = 0.5,
    ):
        if max_api_retries < 0:
            raise ValueError("max_api_retries must be non-negative")
        self.model = model
        self.api_key = api_key
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout
        self.max_api_retries = max_api_retries
        self.backoff_seconds = backoff_seconds

    def generate(self, prompt: str | list[dict[str, str]], action_schema: dict) -> GenerationResult:
        if not self.api_key:
            raise AdapterError(
                f"gemini model '{self.model}' has no API key configured; "
                "set LLM_API_KEY or the role-specific key"
            )
        messages = _messages(prompt)
        if not messages:
            raise AdapterError(f"gemini model '{self.model}' prompt cannot be empty")
        endpoint = f"{self.base_url}/models/{self.model}:generateContent"
        payload = {
            "contents": [
                {
                    "role": "model" if message["role"] == "assistant" else "user",
                    "parts": [{"text": message["content"]}],
                }
                for message in messages
                if message["role"] != "system"
            ],
            "generationConfig": {
                "responseMimeType": "application/json",
                "responseJsonSchema": action_schema,
            },
        }
        if messages[0]["role"] == "system":
            payload["systemInstruction"] = {"parts": [{"text": messages[0]["content"]}]}
        started = time.perf_counter()
        request = Request(
            endpoint,
            data=json.dumps(payload).encode("utf-8"),
            headers={
                "x-goog-api-key": self.api_key,
                "Content-Type": "application/json",
            },
            method="POST",
        )
        for attempt in range(self.max_api_retries + 1):
            try:
                with urlopen(request, timeout=self.timeout) as response:
                    result = json.loads(response.read().decode("utf-8"))
                break
            except Exception as exc:
                if not _retryable(exc) or attempt >= self.max_api_retries:
                    attempts = (
                        f" (attempt {attempt + 1}/{self.max_api_retries + 1})"
                        if self.max_api_retries and attempt
                        else ""
                    )
                    raise AdapterError(
                        f"gemini model '{self.model}' request failed{attempts}: "
                        f"{_error_detail(exc, self.api_key)}"
                    ) from exc
                time.sleep(self.backoff_seconds * (2**attempt))
        try:
            text = result["candidates"][0]["content"]["parts"][0]["text"]
        except (KeyError, IndexError, TypeError) as exc:
            raise AdapterError(
                f"gemini model '{self.model}' response has no message content"
            ) from exc
        if not isinstance(text, str):
            raise AdapterError(f"gemini model '{self.model}' message content is not text")
        usage = result.get("usageMetadata") or {}
        metadata = _metadata(
            self.model,
            _prompt_text(prompt),
            text,
            (time.perf_counter() - started) * 1000,
            prompt_tokens=usage.get("promptTokenCount"),
            completion_tokens=usage.get("candidatesTokenCount"),
        )
        metadata["api_attempts"] = attempt + 1
        return GenerationResult(text, metadata)


def _retryable(error: Exception) -> bool:
    if isinstance(error, HTTPError):
        return error.code == 408 or error.code == 429 or error.code >= 500
    return isinstance(error, (URLError, TimeoutError, ConnectionError))


def _error_detail(error: Exception, api_key: str | None = None) -> str:
    """Describe a provider failure without exposing credentials or request data."""
    if isinstance(error, HTTPError):
        status = f"HTTP {error.code}" + (f" {error.reason}" if error.reason else "")
        detail = _http_error_body_message(error)
        text = f"{status}: {detail}" if detail else status
    elif isinstance(error, TimeoutError):
        text = "request timed out"
    elif isinstance(error, URLError):
        text = f"network error: {error.reason}"
    else:
        text = str(error).strip() or type(error).__name__
    return _sanitize(text, api_key)


def _http_error_body_message(error: HTTPError) -> str:
    """Extract the provider's error message from an HTTP error body."""
    try:
        body = error.read(4096).decode("utf-8", "replace")
    except Exception:
        return ""
    try:
        payload = json.loads(body)
    except ValueError:
        payload = None
    message = _find_provider_message(payload) if payload is not None else None
    return message or " ".join(body.split())


def _find_provider_message(payload: Any) -> str | None:
    if isinstance(payload, dict):
        for key in _PROVIDER_MESSAGE_KEYS:
            value = payload.get(key)
            if isinstance(value, str) and value.strip():
                return value.strip()
        for value in payload.values():
            if isinstance(value, (dict, list)):
                found = _find_provider_message(value)
                if found:
                    return found
    elif isinstance(payload, list):
        for value in payload:
            found = _find_provider_message(value)
            if found:
                return found
    return None


def _sanitize(text: str, api_key: str | None) -> str:
    """Collapse whitespace, redact the API key, and cap the message length."""
    text = " ".join(text.split())
    if api_key:
        text = text.replace(api_key, "***")
    return text[:_MAX_ERROR_DETAIL]


def _response_text(response: dict) -> str:
    try:
        text = response["choices"][0]["message"]["content"]
    except (KeyError, IndexError, TypeError) as exc:
        raise AdapterError("LLM API response has no message content") from exc
    if not isinstance(text, str):
        raise AdapterError("LLM API message content is not text")
    return text


def _metadata(
    model_version: str,
    prompt: str,
    text: str,
    latency_ms: float,
    *,
    prompt_tokens: int | None = None,
    completion_tokens: int | None = None,
) -> dict[str, Any]:
    return {
        "model_version": model_version,
        "prompt_tokens": prompt_tokens if prompt_tokens is not None else _estimate_tokens(prompt),
        "completion_tokens": completion_tokens
        if completion_tokens is not None
        else _estimate_tokens(text),
        "latency_ms": max(0.0, latency_ms),
    }


def _messages(prompt: str | list[dict[str, str]]) -> list[dict[str, str]]:
    return [{"role": "user", "content": prompt}] if isinstance(prompt, str) else prompt


def _prompt_text(prompt: str | list[dict[str, str]]) -> str:
    if isinstance(prompt, str):
        return prompt
    return "\n\n".join(f"{message['role']}: {message['content']}" for message in prompt)


def _estimate_tokens(text: str) -> int:
    return len(text.split())
