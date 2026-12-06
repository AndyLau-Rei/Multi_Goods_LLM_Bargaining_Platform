"""Resolve public model aliases and build isolated per-role provider clients."""

from __future__ import annotations

import json
import math
import os
from collections.abc import Mapping
from copy import deepcopy
from pathlib import Path
from typing import Any

from .model_adapter import GeminiAdapter, OpenAIAdapter


_WHITELIST_PATH = Path(__file__).with_name("model_whitelist.v1.json")
_ROLE_KEY_ENV = {"seller": "SELLER_LLM_API_KEY", "buyer": "BUYER_LLM_API_KEY"}
_ADAPTER_VERSION = "1"
_GENERATION_PARAM_KEYS = frozenset({"temperature", "max_tokens", "enable_thinking"})
_MIN_TEMPERATURE = 0.0
_MAX_TEMPERATURE = 2.0
_MIN_MAX_TOKENS = 1
_MAX_MAX_TOKENS = 32768


def normalize_generation_params(params: Mapping[str, Any] | None) -> dict[str, Any]:
    """Validate and normalize shared generation hyperparameters."""
    if params is None:
        return {}
    if not isinstance(params, Mapping) or set(params) - _GENERATION_PARAM_KEYS:
        raise ValueError("INVALID_GENERATION_PARAMS")
    normalized: dict[str, Any] = {}
    for key, value in params.items():
        if value is None:
            continue
        if key == "temperature":
            if (
                isinstance(value, bool)
                or not isinstance(value, (int, float))
                or not math.isfinite(value)
                or not (_MIN_TEMPERATURE <= float(value) <= _MAX_TEMPERATURE)
            ):
                raise ValueError("INVALID_GENERATION_PARAMS")
            normalized["temperature"] = float(value)
        elif key == "max_tokens":
            if (
                isinstance(value, bool)
                or not isinstance(value, int)
                or not (_MIN_MAX_TOKENS <= value <= _MAX_MAX_TOKENS)
            ):
                raise ValueError("INVALID_GENERATION_PARAMS")
            normalized["max_tokens"] = int(value)
        elif key == "enable_thinking":
            if not isinstance(value, bool):
                raise ValueError("INVALID_GENERATION_PARAMS")
            normalized["enable_thinking"] = value
    return normalized


def resolve_role_generation_params(
    model: Mapping[str, Any],
    requested: Mapping[str, Any] | None,
) -> dict[str, Any]:
    """Map shared generation params to a model's supported provider payload fields."""
    normalized = normalize_generation_params(requested)
    thinking_param = (model.get("capabilities") or {}).get("thinking_param")
    effective: dict[str, Any] = {}
    if "temperature" in normalized:
        effective["temperature"] = normalized["temperature"]
    if "max_tokens" in normalized:
        effective["max_tokens"] = normalized["max_tokens"]
    if "enable_thinking" in normalized:
        if normalized["enable_thinking"] is True:
            if not thinking_param:
                raise ValueError("UNSUPPORTED_THINKING_MODE")
            effective[thinking_param] = True
        elif thinking_param:
            effective[thinking_param] = False
    return effective


def load_model_whitelist() -> dict[str, Any]:
    return json.loads(_WHITELIST_PATH.read_text(encoding="utf-8"))


def available_models() -> dict[str, Any]:
    whitelist = load_model_whitelist()
    return {
        "version": whitelist["version"],
        "default_models": whitelist["default_models"],
        "models": [
            {
                "alias": model["alias"],
                "provider": model["provider"],
                "supports_thinking": bool((model.get("capabilities") or {}).get("thinking_param")),
            }
            for model in whitelist["models"]
            if model.get("enabled") is True
        ],
    }


def resolve_models(
    seller_alias: str | None = None,
    buyer_alias: str | None = None,
) -> tuple[dict[str, dict], str]:
    whitelist = load_model_whitelist()
    model_by_alias = {model["alias"]: model for model in whitelist["models"]}
    resolved = {}
    for role, requested in (("seller", seller_alias), ("buyer", buyer_alias)):
        alias = whitelist["default_models"][role] if requested is None else requested
        if not isinstance(alias, str):
            raise ValueError("UNKNOWN_MODEL")
        model = model_by_alias.get(alias)
        if model is None:
            raise ValueError("UNKNOWN_MODEL")
        if model.get("enabled") is not True:
            raise ValueError("MODEL_DISABLED")
        resolved[role] = deepcopy(model)
    return resolved, whitelist["version"]


def create_role_adapters(
    models: dict[str, dict],
    registry_version: str = "1",
    *,
    shared_key: str | None = None,
    role_keys: dict[str, str | None] | None = None,
    generation_params: Mapping[str, Any] | None = None,
) -> tuple[dict[str, Any], dict[str, Any]]:
    """Return independent provider clients and secret-free model metadata."""
    requested = normalize_generation_params(generation_params)
    effective_by_role = {
        role: resolve_role_generation_params(model, requested)
        for role, model in models.items()
    }
    if role_keys is None:
        role_keys = {role: os.getenv(env_name) for role, env_name in _ROLE_KEY_ENV.items()}
    shared_key = os.getenv("LLM_API_KEY") if shared_key is None else shared_key
    keys = {role: role_keys.get(role) or shared_key for role in _ROLE_KEY_ENV}
    if not all(keys.values()):
        raise ValueError("MISSING_API_KEY")
    model_config: dict[str, Any] = {"version": registry_version, "roles": {}}
    for role, model in models.items():
        resolved = {
            "public_alias": model["alias"],
            "provider": model["provider"],
            "model_id": model["model_id"],
            "base_url": model.get("base_url"),
            "adapter_version": _ADAPTER_VERSION,
            "provider_version": "v1beta" if model["provider"] == "gemini" else "openai-compatible-v1",
        }
        if requested:
            resolved["generation_params"] = dict(effective_by_role[role])
        model_config["roles"][role] = resolved
    if requested:
        model_config["generation_params"] = dict(requested)
    model_config["execution"] = "provider"

    adapters = {}
    for role, model in models.items():
        base_url = model.get("base_url")
        if model["provider"] == "gemini":
            adapters[role] = GeminiAdapter(model["model_id"], keys[role], base_url)
        else:
            adapters[role] = OpenAIAdapter(
                model["model_id"],
                api_key=keys[role],
                endpoint=f"{base_url.rstrip('/')}/chat/completions",
                provider=model["provider"],
                json_schema=model.get("json_schema", False),
            )
        # shortcut: attached post-init until Step 2 wires generation_params into adapter.__init__ and payload
        adapters[role].generation_params = dict(effective_by_role[role])
    return adapters, model_config
