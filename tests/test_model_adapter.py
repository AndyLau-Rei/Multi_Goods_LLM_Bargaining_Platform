import copy
import json
from io import BytesIO
from urllib.error import HTTPError

import pytest

from bargaining_platform.model_adapter import (
    AdapterError,
    GeminiAdapter,
    GenerationResult,
    MockLLMAdapter,
    OpenAIAdapter,
)


def test_mock_adapter_returns_queued_raw_output_and_metadata():
    adapter = MockLLMAdapter(['{"action_type":"WALK_AWAY"}'], model_version="mock-v1")

    result = adapter.generate("offer", {"type": "object"})

    assert isinstance(result, GenerationResult)
    assert result.text == '{"action_type":"WALK_AWAY"}'
    assert result.metadata["model_version"] == "mock-v1"
    assert result.metadata["prompt_tokens"] == 1
    assert result.metadata["completion_tokens"] == 1
    assert result.metadata["latency_ms"] >= 0


def test_gemini_adapter_uses_header_key_and_parses_json_response(monkeypatch):
    from io import BytesIO

    calls = []

    class Response(BytesIO):
        def __enter__(self):
            return self

        def __exit__(self, *args):
            self.close()

    def fake_urlopen(request, timeout):
        calls.append(request)
        return Response(json.dumps({
            "candidates": [{"content": {"parts": [{"text": '{"action_type":"WALK_AWAY"}'}]}}],
            "usageMetadata": {"promptTokenCount": 8, "candidatesTokenCount": 2},
        }).encode())

    monkeypatch.setattr("bargaining_platform.model_adapter.urlopen", fake_urlopen)
    schema = {"type": "object", "required": ["action_type"]}
    result = GeminiAdapter("gemini-test", "private-key", "https://gemini.test/v1beta").generate(
        "prompt", schema
    )

    headers = {key.lower(): value for key, value in calls[0].headers.items()}
    request_payload = json.loads(calls[0].data)
    assert calls[0].full_url == "https://gemini.test/v1beta/models/gemini-test:generateContent"
    assert headers["x-goog-api-key"] == "private-key"
    assert "private-key" not in calls[0].full_url
    assert request_payload["generationConfig"]["responseJsonSchema"] == schema
    assert result.text == '{"action_type":"WALK_AWAY"}'
    assert result.metadata["prompt_tokens"] == 8
    assert result.metadata["completion_tokens"] == 2


def test_gemini_adapter_maps_role_history_to_system_instruction_and_contents(monkeypatch):
    from io import BytesIO

    calls = []

    class Response(BytesIO):
        def __enter__(self):
            return self

        def __exit__(self, *args):
            self.close()

    def fake_urlopen(request, timeout):
        calls.append(json.loads(request.data))
        return Response(json.dumps({
            "candidates": [{"content": {"parts": [{"text": '{"action_type":"ACCEPT"}'}]}}],
        }).encode())

    monkeypatch.setattr("bargaining_platform.model_adapter.urlopen", fake_urlopen)
    GeminiAdapter("gemini-test", "private-key", "https://gemini.test/v1beta").generate(
        [
            {"role": "system", "content": "stable role instructions"},
            {"role": "user", "content": "first public offer"},
            {"role": "assistant", "content": "my prior action"},
            {"role": "user", "content": "new public offer"},
        ],
        {"type": "object"},
    )

    assert calls[0]["systemInstruction"]["parts"][0]["text"] == "stable role instructions"
    assert calls[0]["contents"] == [
        {"role": "user", "parts": [{"text": "first public offer"}]},
        {"role": "model", "parts": [{"text": "my prior action"}]},
        {"role": "user", "parts": [{"text": "new public offer"}]},
    ]


class _RetryingAdapter(OpenAIAdapter):
    def __init__(self):
        super().__init__(api_key="test-key", max_api_retries=2, backoff_seconds=0)
        self.calls = 0

    def _request_json(self, payload):
        self.calls += 1
        if self.calls == 1:
            raise TimeoutError("simulated timeout")
        return {
            "model": "provider-v1",
            "choices": [{"message": {"content": '{"action_type":"ACCEPT"}'}}],
            "usage": {"prompt_tokens": 7, "completion_tokens": 3},
        }


def test_api_retry_recovers_from_timeout_and_records_metadata():
    adapter = _RetryingAdapter()

    result = adapter.generate("accept?", {"type": "object"})

    assert adapter.calls == 2
    assert result.text == '{"action_type":"ACCEPT"}'
    assert result.metadata["model_version"] == "provider-v1"
    assert result.metadata["prompt_tokens"] == 7
    assert result.metadata["completion_tokens"] == 3
    assert result.metadata["api_attempts"] == 2
    assert result.metadata["latency_ms"] >= 0


def test_adapter_error_reports_provider_status_and_message_without_key(monkeypatch):
    def fake_urlopen(request, timeout):
        raise HTTPError(
            request.full_url,
            401,
            "Unauthorized",
            {},
            BytesIO(b'{"error":{"message":"Incorrect API key provided","type":"invalid_request_error"}}'),
        )

    monkeypatch.setattr("bargaining_platform.model_adapter.urlopen", fake_urlopen)
    adapter = OpenAIAdapter(
        "gpt-test", api_key="super-secret-key", provider="openai", max_api_retries=0
    )

    with pytest.raises(AdapterError) as failure:
        adapter.generate("prompt", {"type": "object"})

    message = str(failure.value)
    assert "openai model 'gpt-test' request failed" in message
    assert "HTTP 401 Unauthorized" in message
    assert "Incorrect API key provided" in message
    assert "super-secret-key" not in message


def test_gemini_adapter_guards_empty_key_and_messages_and_retries(monkeypatch):
    with pytest.raises(AdapterError, match="no API key configured"):
        GeminiAdapter("gemini-test", "", "https://gemini.test/v1beta").generate("hi", {"type": "object"})

    with pytest.raises(AdapterError, match="prompt cannot be empty"):
        GeminiAdapter("gemini-test", "key", "https://gemini.test/v1beta").generate([], {"type": "object"})

    calls = 0

    class Response(BytesIO):
        def __enter__(self):
            return self

        def __exit__(self, *args):
            self.close()

    def fake_urlopen(request, timeout):
        nonlocal calls
        calls += 1
        if calls == 1:
            raise TimeoutError("simulated timeout")
        return Response(json.dumps({
            "candidates": [{"content": {"parts": [{"text": '{"action_type":"ACCEPT"}'}]}}],
        }).encode())

    monkeypatch.setattr("bargaining_platform.model_adapter.urlopen", fake_urlopen)
    result = GeminiAdapter(
        "gemini-test", "key", "https://gemini.test/v1beta", max_api_retries=2, backoff_seconds=0
    ).generate("accept?", {"type": "object"})

    assert calls == 2
    assert result.text == '{"action_type":"ACCEPT"}'
    assert result.metadata["api_attempts"] == 2


def test_openai_adapter_injects_top_level_generation_params_and_reasoning_tokens(monkeypatch):
    calls = []

    class Response(BytesIO):
        def __enter__(self):
            return self

        def __exit__(self, *args):
            self.close()

    def fake_urlopen(request, timeout):
        payload = json.loads(request.data)
        calls.append(payload)
        usage = {"prompt_tokens": 12, "completion_tokens": 5}
        if len(calls) == 1:
            usage["completion_tokens_details"] = {"reasoning_tokens": 17}
        return Response(json.dumps({
            "model": "kimi-real",
            "choices": [{"message": {"content": '{"action_type":"ACCEPT"}'}}],
            "usage": usage,
        }).encode())

    monkeypatch.setattr("bargaining_platform.model_adapter.urlopen", fake_urlopen)
    configured = OpenAIAdapter(
        "kimi-test",
        api_key="k",
        json_schema=False,
        generation_params={"temperature": 0.7, "max_tokens": 1024, "enable_thinking": False},
    )
    result = configured.generate("accept?", {"type": "object"})
    assert calls[0]["model"] == "kimi-test"
    assert calls[0]["response_format"] == {"type": "json_object"}
    assert calls[0]["temperature"] == 0.7
    assert calls[0]["max_tokens"] == 1024
    assert calls[0]["enable_thinking"] is False
    assert result.metadata["reasoning_tokens"] == 17

    default_adapter = OpenAIAdapter("kimi-test", api_key="k", json_schema=False)
    default_result = default_adapter.generate("accept?", {"type": "object"})
    assert set(calls[1]) == {"model", "messages", "response_format"}
    assert "reasoning_tokens" not in default_result.metadata


def test_openai_adapter_deepcopy_isolates_generation_params():
    adapter = OpenAIAdapter(
        "kimi-test",
        api_key="k",
        generation_params={"temperature": 0.7, "max_tokens": 1024},
    )
    cloned = copy.deepcopy(adapter)
    cloned.generation_params["temperature"] = 0.2
    assert adapter.generation_params["temperature"] == 0.7


def test_gemini_adapter_maps_generation_params_and_thoughts_tokens(monkeypatch):
    calls = []

    class Response(BytesIO):
        def __enter__(self):
            return self

        def __exit__(self, *args):
            self.close()

    def fake_urlopen(request, timeout):
        calls.append(json.loads(request.data))
        return Response(json.dumps({
            "candidates": [{"content": {"parts": [{"text": '{"action_type":"ACCEPT"}'}]}}],
            "usageMetadata": {
                "promptTokenCount": 9,
                "candidatesTokenCount": 4,
                "thoughtsTokenCount": 11,
            },
        }).encode())

    monkeypatch.setattr("bargaining_platform.model_adapter.urlopen", fake_urlopen)
    schema = {"type": "object", "required": ["action_type"]}
    configured = GeminiAdapter(
        "gemini-test",
        "key",
        "https://gemini.test/v1beta",
        generation_params={"temperature": 0.7, "max_tokens": 1024},
    )
    result = configured.generate("accept?", schema)
    assert calls[0]["generationConfig"]["responseMimeType"] == "application/json"
    assert calls[0]["generationConfig"]["responseJsonSchema"] == schema
    assert calls[0]["generationConfig"]["temperature"] == 0.7
    assert calls[0]["generationConfig"]["maxOutputTokens"] == 1024
    assert result.metadata["reasoning_tokens"] == 11

    GeminiAdapter("gemini-test", "key", "https://gemini.test/v1beta").generate("accept?", schema)
    assert "temperature" not in calls[1]["generationConfig"]
    assert "maxOutputTokens" not in calls[1]["generationConfig"]
