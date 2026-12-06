"""Unit tests for provider_key_resolver.py and health_check.py reporting."""

from __future__ import annotations

import json
import re
from pathlib import Path

import pytest

from bargaining_platform.model_adapter import GeminiAdapter, OpenAIAdapter
from bargaining_platform.provider_factory import load_model_whitelist
from research.exp_framework.health_check import check_models_health, write_health_report
from research.exp_framework.provider_key_resolver import (
    DEFAULT_REQUEST_TIMEOUT,
    create_provider_role_adapters,
    resolve_provider_key,
)


def _alias_for_provider(provider: str) -> str | None:
    for entry in load_model_whitelist()["models"]:
        if entry.get("enabled") is True and entry.get("provider") == provider:
            return entry["alias"]
    return None


def test_provider_key_precedence_over_shared_key():
    env = {
        "LLM_API_KEY": "shared-fallback",
        "DEEPSEEK_API_KEY": "ds-key",
        "OPENAI_API_KEY": "oa-key",
        "DASHSCOPE_API_KEY": "qw-key",
        "GEMINI_API_KEY": "gm-key",
    }
    assert resolve_provider_key("deepseek", env=env) == "ds-key"
    assert resolve_provider_key("qwen", env=env) == "qw-key"
    assert resolve_provider_key("moonshot", role="seller", env={"SELLER_LLM_API_KEY": "role-key", "LLM_API_KEY": "shared"}) == "role-key"
    assert resolve_provider_key("moonshot", env={"LLM_API_KEY": "shared"}) == "shared"

    ds_alias = _alias_for_provider("deepseek")
    oa_alias = _alias_for_provider("openai")
    qw_alias = _alias_for_provider("qwen")
    assert ds_alias and oa_alias and qw_alias

    adapters, _ = create_provider_role_adapters(ds_alias, oa_alias, env=env)
    assert isinstance(adapters["seller"], OpenAIAdapter)
    assert adapters["seller"].api_key == "ds-key"
    assert adapters["buyer"].api_key == "oa-key"
    assert adapters["seller"].timeout == DEFAULT_REQUEST_TIMEOUT
    assert adapters["buyer"].timeout == DEFAULT_REQUEST_TIMEOUT

    custom_adapters, _ = create_provider_role_adapters(ds_alias, oa_alias, env=env, timeout=240.0)
    assert custom_adapters["seller"].timeout == 240.0
    assert custom_adapters["buyer"].timeout == 240.0

    qw_adapters, _ = create_provider_role_adapters(oa_alias, qw_alias, env=env)
    assert qw_adapters["buyer"].api_key == "qw-key"

    gem_alias = _alias_for_provider("gemini")
    if gem_alias is not None:
        gem_adapters, _ = create_provider_role_adapters(gem_alias, qw_alias, env=env)
        assert isinstance(gem_adapters["seller"], GeminiAdapter)
        assert gem_adapters["seller"].api_key == "gm-key"


def test_write_health_report_english_only(tmp_path: Path):
    results = [
        {"alias": "deepseek-chat", "ok": True, "latency_ms": 120.5, "error": None},
        {"alias": "gpt-4o-mini", "ok": False, "latency_ms": 45.0, "error": "HTTP 403 Forbidden"},
    ]
    report_path = write_health_report(results, tmp_path)
    assert report_path.name == "stage2_provider_health_report.md"
    assert (tmp_path / "stage2_provider_health_results.json").is_file()
    md = report_path.read_text(encoding="utf-8")
    assert "# Stage 2 Provider Pre-Flight Health Report" in md
    assert "PASS" in md and "FAIL" in md
    assert not re.search(r"[\u4e00-\u9fff]", md)
    loaded = json.loads((tmp_path / "stage2_provider_health_results.json").read_text(encoding="utf-8"))
    assert len(loaded) == 2


def test_create_provider_role_adapters_forwards_generation_params_and_validates_thinking():
    env = {"LLM_API_KEY": "shared-secret"}
    params = {"temperature": 0.7, "max_tokens": 1024, "enable_thinking": False}
    adapters, model_config = create_provider_role_adapters(
        "Qwen3.8-flash", "deepseek-flash", env=env, generation_params=params
    )
    assert adapters["seller"].generation_params == {
        "temperature": 0.7,
        "max_tokens": 1024,
        "enable_thinking": False,
    }
    assert adapters["buyer"].generation_params == {
        "temperature": 0.7,
        "max_tokens": 1024,
        "thinking": {"type": "disabled"},
    }
    assert model_config["generation_params"] == params
    assert model_config["roles"]["seller"]["generation_params"] == {
        "temperature": 0.7,
        "max_tokens": 1024,
        "enable_thinking": False,
    }
    assert model_config["roles"]["buyer"]["generation_params"] == {
        "temperature": 0.7,
        "max_tokens": 1024,
        "thinking": {"type": "disabled"},
    }

    with pytest.raises(ValueError, match="^UNSUPPORTED_THINKING_MODE$"):
        create_provider_role_adapters(
            "Qwen3.8-flash",
            "deepseek-flash",
            env=env,
            generation_params={"enable_thinking": True},
        )


def test_health_check_forwards_generation_params_and_blocks_unsupported_thinking():
    results = check_models_health(
        ["deepseek-flash"],
        shared_key="shared-secret",
        generation_params={"enable_thinking": True},
    )
    assert len(results) == 1
    assert results[0]["ok"] is False
    assert "UNSUPPORTED_THINKING_MODE" in results[0]["error"]


def test_write_health_report_includes_generation_params(tmp_path: Path, monkeypatch):
    from research.exp_framework import health_check

    params = {"temperature": 0.7, "max_tokens": 1024, "enable_thinking": False}
    monkeypatch.setenv("LLM_API_KEY", "test-secret")
    monkeypatch.setattr(
        health_check,
        "probe_adapter",
        lambda alias, adapter: {"alias": alias, "ok": True, "latency_ms": 12.3, "error": None},
    )

    rc = health_check.main([
        "--models", "Qwen3.8-flash", "deepseek-flash",
        "--temperature", "0.7",
        "--max-tokens", "1024",
        "--disable-thinking",
        "--out", str(tmp_path),
    ])
    assert rc == 0

    md = (tmp_path / "stage2_provider_health_report.md").read_text(encoding="utf-8")
    assert "# Stage 2 Provider Pre-Flight Health Report" in md
    assert "- **Generation Params**: `{\"enable_thinking\": false, \"max_tokens\": 1024, \"temperature\": 0.7}`" in md
    assert "| Alias | Status | Latency (ms) | Effective Generation Params | Error |" in md
    assert not re.search(r"[\u4e00-\u9fff]", md)

    loaded = json.loads((tmp_path / "stage2_provider_health_results.json").read_text(encoding="utf-8"))
    by_alias = {entry["alias"]: entry for entry in loaded}
    assert by_alias["Qwen3.8-flash"]["generation_params"] == {
        "enable_thinking": False,
        "max_tokens": 1024,
        "temperature": 0.7,
    }
    assert by_alias["deepseek-flash"]["generation_params"] == {
        "max_tokens": 1024,
        "temperature": 0.7,
        "thinking": {"type": "disabled"},
    }
