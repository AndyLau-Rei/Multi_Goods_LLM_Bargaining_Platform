import pytest

from bargaining_platform import provider_factory


@pytest.fixture
def model_registry(monkeypatch):
    """Keep provider routing tests independent of the installed model list."""
    providers = {
        "gpt-4o-mini": "openai",
        "gemini-2.0-flash": "gemini",
        "deepseek-chat": "deepseek",
        "Qwen3.8-27B": "qwen",
        "kimi-k2.6": "moonshot",
        "glm-test": "zhipu",
    }
    registry = {
        "version": "test",
        "default_models": {"seller": "deepseek-chat", "buyer": "deepseek-chat"},
        "models": [
            {
                "alias": alias,
                "provider": provider,
                "model_id": alias,
                "enabled": True,
                "base_url": f"https://{provider}.test/v1",
                "capabilities": {"thinking_param": "enable_thinking"} if provider in {"qwen", "moonshot"} else {},
            }
            for alias, provider in providers.items()
        ],
    }
    monkeypatch.setattr(provider_factory, "load_model_whitelist", lambda: registry)
    return registry
