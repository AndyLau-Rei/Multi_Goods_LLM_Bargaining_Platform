"""Pre-flight provider health check to block batch runs when APIs are unavailable."""

from __future__ import annotations

import argparse
import json
import re
import sys
import time
from typing import Any, Callable, Iterable

from bargaining_platform.model_adapter import BaseLLMAdapter
from bargaining_platform.provider_factory import create_role_adapters, resolve_models

_PROBE_MESSAGES = [
    {"role": "user", "content": 'Reply with exactly one JSON object: {"ok": true}'}
]
_PROBE_SCHEMA = {
    "type": "object",
    "required": ["ok"],
    "properties": {"ok": {"type": "boolean"}},
    "additionalProperties": False,
}


class HealthCheckError(RuntimeError):
    """Raised when one or more target models fail pre-flight probing."""


def probe_adapter(alias: str, adapter: BaseLLMAdapter) -> dict[str, Any]:
    """Send a minimal JSON probe to one adapter and return its health status."""
    started = time.perf_counter()
    try:
        generated = adapter.generate(_PROBE_MESSAGES, _PROBE_SCHEMA)
        text = generated.text.strip()
        fenced = re.fullmatch(r"```(?:json)?\s*(.*?)\s*```", text, re.IGNORECASE | re.DOTALL)
        if fenced:
            text = fenced.group(1).strip()
        try:
            payload = json.loads(text)
        except json.JSONDecodeError:
            brace = text.find("{")
            if brace == -1:
                raise
            payload, _ = json.JSONDecoder().raw_decode(text[brace:])
        if not isinstance(payload, dict):
            raise ValueError("Probe response must be a JSON object")
        return {
            "alias": alias,
            "ok": True,
            "latency_ms": round((time.perf_counter() - started) * 1000, 2),
            "error": None,
        }
    except Exception as exc:
        return {
            "alias": alias,
            "ok": False,
            "latency_ms": round((time.perf_counter() - started) * 1000, 2),
            "error": str(exc) or type(exc).__name__,
        }


def check_models_health(
    model_aliases: Iterable[str],
    *,
    shared_key: str | None = None,
    role_keys: dict[str, str | None] | None = None,
    adapter_factory: Callable[[str], BaseLLMAdapter] | None = None,
) -> list[dict[str, Any]]:
    """Probe each unique model alias in order without aborting on first failure."""
    unique_aliases = list(dict.fromkeys(model_aliases))
    results: list[dict[str, Any]] = []
    for alias in unique_aliases:
        try:
            if adapter_factory is not None:
                adapter = adapter_factory(alias)
            else:
                models, registry_version = resolve_models(alias, alias)
                adapters, _ = create_role_adapters(
                    models, registry_version, shared_key=shared_key, role_keys=role_keys
                )
                adapter = adapters["seller"]
        except Exception as exc:
            results.append({
                "alias": alias,
                "ok": False,
                "latency_ms": 0.0,
                "error": str(exc) or type(exc).__name__,
            })
            continue
        results.append(probe_adapter(alias, adapter))
    return results


def assert_models_healthy(
    model_aliases: Iterable[str],
    *,
    shared_key: str | None = None,
    role_keys: dict[str, str | None] | None = None,
    adapter_factory: Callable[[str], BaseLLMAdapter] | None = None,
) -> list[dict[str, Any]]:
    """Probe target models and raise HealthCheckError if any fails."""
    results = check_models_health(
        model_aliases,
        shared_key=shared_key,
        role_keys=role_keys,
        adapter_factory=adapter_factory,
    )
    failures = [r for r in results if not r["ok"]]
    if failures:
        summary = "; ".join(f"{r['alias']}: {r['error']}" for r in failures)
        raise HealthCheckError(f"Pre-flight health check failed: {summary}")
    return results


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Pre-flight LLM provider health check")
    parser.add_argument("--models", nargs="+", required=True, help="Model aliases to probe")
    args = parser.parse_args(argv)
    try:
        results = assert_models_healthy(args.models)
    except HealthCheckError as exc:
        print(str(exc), file=sys.stderr)
        return 1
    print(json.dumps(results, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
