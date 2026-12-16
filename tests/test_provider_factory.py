import json

import pytest

from bargaining_platform import provider_factory
from bargaining_platform.model_adapter import GenerationResult, GeminiAdapter, OpenAIAdapter
from bargaining_platform.runner import run_llm_negotiation
from bargaining_platform.scenario import load_scenario
from bargaining_platform.storage import load_run_from_sqlite


def _registry(tmp_path):
    path = tmp_path / "models.json"
    path.write_text(json.dumps({
        "version": "test-v3",
        "default_models": {"seller": "gpt-test", "buyer": "gemini-test"},
        "models": [
            {"alias": "gpt-test", "provider": "openai", "model_id": "gpt-real", "base_url": "https://gpt.test/v1", "enabled": True, "json_schema": True},
            {"alias": "gemini-test", "provider": "gemini", "model_id": "gemini-real", "base_url": "https://gemini.test/v1beta", "enabled": True},
            {"alias": "off", "provider": "deepseek", "model_id": "off-real", "base_url": "https://deepseek.test/v1", "enabled": False},
        ],
    }), encoding="utf-8")
    return path


def test_role_keys_and_models_are_resolved_independently(tmp_path, monkeypatch):
    monkeypatch.setattr(provider_factory, "_WHITELIST_PATH", _registry(tmp_path))
    monkeypatch.delenv("LLM_API_KEY", raising=False)
    models, version = provider_factory.resolve_models("gpt-test", "gemini-test")

    adapters, metadata = provider_factory.create_role_adapters(
        models,
        version,
        role_keys={"seller": "seller-secret", "buyer": "buyer-secret"},
    )

    assert isinstance(adapters["seller"], OpenAIAdapter)
    assert isinstance(adapters["buyer"], GeminiAdapter)
    assert adapters["seller"] is not adapters["buyer"]
    assert adapters["seller"].api_key == "seller-secret"
    assert adapters["buyer"].api_key == "buyer-secret"
    assert adapters["seller"].model == "gpt-real"
    assert adapters["buyer"].model == "gemini-real"
    assert metadata["roles"]["seller"]["public_alias"] == "gpt-test"
    assert metadata["roles"]["buyer"]["provider"] == "gemini"
    assert "secret" not in json.dumps(metadata)


@pytest.mark.parametrize(
    ("alias", "error"),
    [("private-value", "UNKNOWN_MODEL"), ("off", "MODEL_DISABLED")],
)
def test_whitelist_rejects_unknown_and_disabled_aliases(tmp_path, monkeypatch, alias, error):
    monkeypatch.setattr(provider_factory, "_WHITELIST_PATH", _registry(tmp_path))
    with pytest.raises(ValueError, match=f"^{error}$"):
        provider_factory.resolve_models(alias, "gemini-test")


def test_missing_role_key_is_rejected(tmp_path, monkeypatch):
    monkeypatch.setattr(provider_factory, "_WHITELIST_PATH", _registry(tmp_path))
    monkeypatch.delenv("LLM_API_KEY", raising=False)
    models, version = provider_factory.resolve_models("gpt-test", "gemini-test")

    with pytest.raises(ValueError, match="^MISSING_API_KEY$"):
        provider_factory.create_role_adapters(
            models,
            version,
            role_keys={"seller": "seller-secret", "buyer": None},
        )


def test_shared_key_fills_both_roles(tmp_path, monkeypatch):
    monkeypatch.setattr(provider_factory, "_WHITELIST_PATH", _registry(tmp_path))
    models, version = provider_factory.resolve_models("gpt-test", "gemini-test")

    adapters, _ = provider_factory.create_role_adapters(
        models,
        version,
        role_keys={"seller": None, "buyer": None},
        shared_key="shared-secret",
    )

    assert adapters["seller"].api_key == "shared-secret"
    assert adapters["buyer"].api_key == "shared-secret"
    assert adapters["seller"] is not adapters["buyer"]


def test_model_config_is_persisted_without_keys(tmp_path, monkeypatch):
    monkeypatch.setattr(provider_factory, "_WHITELIST_PATH", _registry(tmp_path))
    models, version = provider_factory.resolve_models("gpt-test", "gemini-test")
    adapters, metadata = provider_factory.create_role_adapters(
        models,
        version,
        role_keys={"seller": "seller-secret", "buyer": "buyer-secret"},
    )
    proposal = {
        "proposal_id": "model-run",
        "terms": [{"type": "purchase", "item_id": "A", "quantity": 1, "unit_price": 120, "unit": "piece"}],
        "conditions": [],
        "decision_summary": "",
        "effective_prices": {"A": 120},
    }

    def generate(self, prompt, action_schema):
        action = (
            {"action_type": "PROPOSE", "proposal_id": "model-run", "proposal": proposal}
            if self.model == "gpt-real"
            else {"action_type": "ACCEPT", "proposal_id": "model-run"}
        )
        return GenerationResult(json.dumps(action), {
            "model_version": self.model,
            "prompt_tokens": 10,
            "completion_tokens": 4,
            "latency_ms": 1,
        })

    monkeypatch.setattr(OpenAIAdapter, "generate", generate)
    monkeypatch.setattr(GeminiAdapter, "generate", generate)
    scenario = load_scenario("scenarios/shop_bundle.json")
    scenario["private_profiles"]["seller"]["reservation_utility"] = 0
    scenario["private_profiles"]["buyer"]["reservation_utility"] = 0
    database = tmp_path / "runs.db"

    run_llm_negotiation(
        scenario,
        adapters,
        run_id="model-run",
        db_path=database,
        model_config=metadata,
    )

    saved = load_run_from_sqlite("model-run", database)
    assert saved["model_config"]["roles"]["seller"]["model_id"] == "gpt-real"
    assert saved["model_config"]["roles"]["buyer"]["model_id"] == "gemini-real"
    assert saved["model_config"]["roles"]["seller"]["prompt_version"]
    assert saved["events"][0]["metadata"]["provider"] == "openai"
    serialized = json.dumps(saved)
    assert "seller-secret" not in serialized
    assert "buyer-secret" not in serialized


def test_default_models_are_enabled():
    registry = provider_factory.load_model_whitelist()
    enabled = {model["alias"] for model in registry["models"] if model["enabled"] is True}
    assert set(registry["default_models"]) == {"seller", "buyer"}
    assert set(registry["default_models"].values()) <= enabled


def test_available_models_reports_supports_thinking():
    info = provider_factory.available_models()
    registry = provider_factory.load_model_whitelist()
    expected = {
        model["alias"]: bool(model.get("capabilities", {}).get("thinking_param"))
        for model in registry["models"] if model["enabled"]
    }
    assert {item["alias"]: item["supports_thinking"] for item in info["models"]} == expected
    serialized = json.dumps(info).lower()
    assert "base_url" not in serialized
    assert "api_key" not in serialized


def test_normalize_generation_params_validation():
    assert provider_factory.normalize_generation_params(None) == {}
    assert provider_factory.normalize_generation_params(
        {"temperature": 1, "max_tokens": 1024, "enable_thinking": None}
    ) == {"temperature": 1.0, "max_tokens": 1024}

    invalid_cases = [
        "not-a-mapping",
        {"unknown": 1},
        {"temperature": True},
        {"temperature": -0.1},
        {"temperature": 2.1},
        {"temperature": float("nan")},
        {"max_tokens": False},
        {"max_tokens": 0},
        {"max_tokens": 32769},
        {"max_tokens": 10.5},
        {"enable_thinking": "false"},
    ]
    for bad in invalid_cases:
        with pytest.raises(ValueError, match="^INVALID_GENERATION_PARAMS$"):
            provider_factory.normalize_generation_params(bad)


def test_create_role_adapters_resolves_and_persists_generation_params(tmp_path, monkeypatch):
    monkeypatch.setattr(provider_factory, "_WHITELIST_PATH", _registry(tmp_path))
    models, version = provider_factory.resolve_models("gpt-test", "gemini-test")
    models["buyer"]["capabilities"] = {"thinking_param": "enable_thinking"}

    adapters, metadata = provider_factory.create_role_adapters(
        models,
        version,
        role_keys={"seller": "s", "buyer": "b"},
        generation_params={"temperature": 0.7, "max_tokens": 1024, "enable_thinking": False},
    )
    assert metadata["generation_params"] == {
        "temperature": 0.7,
        "max_tokens": 1024,
        "enable_thinking": False,
    }
    assert metadata["roles"]["seller"]["generation_params"] == {"temperature": 0.7, "max_tokens": 1024}
    assert metadata["roles"]["buyer"]["generation_params"] == {
        "temperature": 0.7,
        "max_tokens": 1024,
        "enable_thinking": False,
    }
    assert adapters["seller"].generation_params == {"temperature": 0.7, "max_tokens": 1024}
    assert adapters["buyer"].generation_params == {
        "temperature": 0.7,
        "max_tokens": 1024,
        "enable_thinking": False,
    }

    with pytest.raises(ValueError, match="^UNSUPPORTED_THINKING_MODE$"):
        provider_factory.create_role_adapters(
            models,
            version,
            role_keys={"seller": "s", "buyer": "b"},
            generation_params={"enable_thinking": True},
        )

    _, default_metadata = provider_factory.create_role_adapters(
        models,
        version,
        role_keys={"seller": "s", "buyer": "b"},
        generation_params=None,
    )
    assert "generation_params" not in default_metadata
    assert "generation_params" not in default_metadata["roles"]["seller"]
