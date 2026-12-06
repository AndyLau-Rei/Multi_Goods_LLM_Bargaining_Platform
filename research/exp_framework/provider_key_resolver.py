"""Provider-aware API key resolution for multi-vendor Stage 2 experiments."""

from __future__ import annotations

import os
from typing import Any, Mapping

from bargaining_platform.provider_factory import create_role_adapters, resolve_models

DEFAULT_REQUEST_TIMEOUT = 30.0

PROVIDER_ENV_VARS: dict[str, tuple[str, ...]] = {
    "openai": ("OPENAI_API_KEY",),
    "gemini": ("GEMINI_API_KEY", "GOOGLE_API_KEY"),
    "deepseek": ("DEEPSEEK_API_KEY",),
    "qwen": ("QWEN_API_KEY", "DASHSCOPE_API_KEY"),
    "moonshot": ("MOONSHOT_API_KEY", "KIMI_API_KEY"),
    "zhipu": ("ZHIPU_API_KEY", "GLM_API_KEY"),
}

_ROLE_ENV_VARS: dict[str, str] = {
    "seller": "SELLER_LLM_API_KEY",
    "buyer": "BUYER_LLM_API_KEY",
}


def resolve_provider_key(
    provider: str,
    role: str | None = None,
    *,
    env: Mapping[str, str] | None = None,
) -> str | None:
    """Resolve an API key for a provider, preferring provider-specific env vars."""
    environ = os.environ if env is None else env
    for var_name in PROVIDER_ENV_VARS.get(provider, ()):
        val = environ.get(var_name)
        if val:
            return val
    if role in _ROLE_ENV_VARS:
        val = environ.get(_ROLE_ENV_VARS[role])
        if val:
            return val
    val = environ.get("LLM_API_KEY")
    return val or None


def resolve_role_keys(
    models: dict[str, dict[str, Any]],
    *,
    shared_key: str | None = None,
    role_keys: Mapping[str, str | None] | None = None,
    env: Mapping[str, str] | None = None,
) -> dict[str, str | None]:
    """Resolve per-role API keys from explicit overrides, provider env vars, or shared_key."""
    resolved: dict[str, str | None] = {}
    for role in ("seller", "buyer"):
        explicit = role_keys.get(role) if role_keys else None
        if explicit:
            resolved[role] = explicit
            continue
        provider = models[role]["provider"]
        resolved[role] = resolve_provider_key(provider, role=role, env=env) or (shared_key or None)
    return resolved


def create_provider_role_adapters(
    seller_alias: str | None,
    buyer_alias: str | None,
    *,
    shared_key: str | None = None,
    role_keys: Mapping[str, str | None] | None = None,
    env: Mapping[str, str] | None = None,
    timeout: float = DEFAULT_REQUEST_TIMEOUT,
    generation_params: Mapping[str, Any] | None = None,
) -> tuple[dict[str, Any], dict[str, Any]]:
    """Resolve model aliases and build role adapters with provider-specific keys and timeout."""
    if timeout <= 0:
        raise ValueError("timeout must be positive")
    models, registry_version = resolve_models(seller_alias, buyer_alias)
    resolved_keys = resolve_role_keys(
        models, shared_key=shared_key, role_keys=role_keys, env=env
    )
    # Pass shared_key="" so provider_factory does not fall back to host os.getenv("LLM_API_KEY").
    adapters, model_config = create_role_adapters(
        models,
        registry_version,
        shared_key="",
        role_keys=resolved_keys,
        generation_params=generation_params,
    )
    if generation_params and generation_params.get("enable_thinking") is False:
        for role, model in models.items():
            # DeepSeek's deepseek-flash endpoint enables reasoning by default and ignores
            # enable_thinking=false, requiring {"thinking": {"type": "disabled"}} instead.
            if model.get("provider") == "deepseek" and hasattr(adapters[role], "generation_params"):
                adapters[role].generation_params.pop("enable_thinking", None)
                adapters[role].generation_params["thinking"] = {"type": "disabled"}
                role_gp = model_config["roles"][role].setdefault("generation_params", {})
                role_gp.pop("enable_thinking", None)
                role_gp["thinking"] = {"type": "disabled"}
    for adapter in adapters.values():
        if hasattr(adapter, "timeout"):
            adapter.timeout = float(timeout)
    return adapters, model_config
