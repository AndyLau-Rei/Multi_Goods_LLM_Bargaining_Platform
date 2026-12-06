"""Pre-flight provider health check to block batch runs when APIs are unavailable."""

from __future__ import annotations

import argparse
import json
import re
import sys
import time
from pathlib import Path
from typing import Any, Callable, Iterable, Mapping

from bargaining_platform.model_adapter import BaseLLMAdapter
from bargaining_platform.provider_factory import normalize_generation_params

from .provider_key_resolver import DEFAULT_REQUEST_TIMEOUT, create_provider_role_adapters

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
    env: Mapping[str, str] | None = None,
    timeout: float = DEFAULT_REQUEST_TIMEOUT,
    generation_params: Mapping[str, Any] | None = None,
) -> list[dict[str, Any]]:
    """Probe each unique model alias in order without aborting on first failure."""
    requested_params = normalize_generation_params(generation_params)
    unique_aliases = list(dict.fromkeys(model_aliases))
    results: list[dict[str, Any]] = []
    for alias in unique_aliases:
        try:
            if adapter_factory is not None:
                adapter = adapter_factory(alias)
                effective_params = dict(
                    getattr(adapter, "generation_params", None) or requested_params
                )
            else:
                adapters, model_config = create_provider_role_adapters(
                    alias,
                    alias,
                    shared_key=shared_key,
                    role_keys=role_keys,
                    env=env,
                    timeout=timeout,
                    generation_params=requested_params or None,
                )
                adapter = adapters["seller"]
                effective_params = dict(
                    (model_config.get("roles") or {}).get("seller", {}).get("generation_params")
                    or {}
                )
        except Exception as exc:
            results.append({
                "alias": alias,
                "ok": False,
                "latency_ms": 0.0,
                "error": str(exc) or type(exc).__name__,
                "generation_params": dict(requested_params),
            })
            continue
        results.append({**probe_adapter(alias, adapter), "generation_params": effective_params})
    return results


def assert_models_healthy(
    model_aliases: Iterable[str],
    *,
    shared_key: str | None = None,
    role_keys: dict[str, str | None] | None = None,
    adapter_factory: Callable[[str], BaseLLMAdapter] | None = None,
    env: Mapping[str, str] | None = None,
    timeout: float = DEFAULT_REQUEST_TIMEOUT,
    generation_params: Mapping[str, Any] | None = None,
) -> list[dict[str, Any]]:
    """Probe target models and raise HealthCheckError if any fails."""
    results = check_models_health(
        model_aliases,
        shared_key=shared_key,
        role_keys=role_keys,
        adapter_factory=adapter_factory,
        env=env,
        timeout=timeout,
        generation_params=generation_params,
    )
    failures = [r for r in results if not r["ok"]]
    if failures:
        summary = "; ".join(f"{r['alias']}: {r['error']}" for r in failures)
        raise HealthCheckError(f"Pre-flight health check failed: {summary}")
    return results


def write_health_report(
    results: list[dict[str, Any]],
    out_dir: str | Path,
    *,
    generation_params: Mapping[str, Any] | None = None,
) -> Path:
    """Write JSON and English Markdown pre-flight health reports to out_dir."""
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    requested_params = normalize_generation_params(generation_params)
    enriched_results: list[dict[str, Any]] = []
    for r in results:
        entry = dict(r)
        if entry.get("generation_params") is None and requested_params:
            entry["generation_params"] = dict(requested_params)
        enriched_results.append(entry)
    (out / "stage2_provider_health_results.json").write_text(
        json.dumps(enriched_results, indent=2) + "\n", encoding="utf-8"
    )
    passed = sum(1 for r in enriched_results if r.get("ok"))
    params_summary = (
        f"`{json.dumps(requested_params, sort_keys=True)}`"
        if requested_params
        else "`default (none)`"
    )
    lines = [
        "# Stage 2 Provider Pre-Flight Health Report",
        "",
        f"- **Summary**: `{passed} / {len(enriched_results)}` models passed pre-flight JSON probe",
        f"- **Generation Params**: {params_summary}",
        "",
        "| Alias | Status | Latency (ms) | Effective Generation Params | Error |",
        "|---|---|---|---|---|",
    ]
    for r in enriched_results:
        status = "PASS" if r.get("ok") else "FAIL"
        err = (r.get("error") or "").replace("|", "\\|").replace("\n", " ")
        eff_params = r.get("generation_params")
        eff_str = f"`{json.dumps(eff_params, sort_keys=True)}`" if eff_params else "-"
        lines.append(
            f"| `{r.get('alias')}` | {status} | {r.get('latency_ms', 0.0):.2f} | {eff_str} | {err or '-'} |"
        )
    report_path = out / "stage2_provider_health_report.md"
    report_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return report_path


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Pre-flight LLM provider health check")
    parser.add_argument("--models", nargs="+", required=True, help="Model aliases to probe")
    parser.add_argument("--out", default=None, help="Optional output directory for health report")
    parser.add_argument("--temperature", type=float, default=None, help="Shared sampling temperature (0.0-2.0)")
    parser.add_argument("--max-tokens", type=int, default=None, help="Shared max output tokens (1-32768)")
    thinking = parser.add_mutually_exclusive_group()
    thinking.add_argument(
        "--enable-thinking", dest="enable_thinking", action="store_true", default=None,
        help="Enable thinking mode on supported models.",
    )
    thinking.add_argument(
        "--disable-thinking", dest="enable_thinking", action="store_false",
        default=argparse.SUPPRESS,
        help="Disable thinking mode on supported models.",
    )
    args = parser.parse_args(argv)
    generation_params = normalize_generation_params({
        "temperature": args.temperature,
        "max_tokens": args.max_tokens,
        "enable_thinking": getattr(args, "enable_thinking", None),
    })
    results = check_models_health(
        args.models, generation_params=generation_params or None
    )
    if args.out is not None:
        write_health_report(
            results, args.out, generation_params=generation_params or None
        )
    failures = [r for r in results if not r["ok"]]
    if failures:
        summary = "; ".join(f"{r['alias']}: {r['error']}" for r in failures)
        print(f"Pre-flight health check failed: {summary}", file=sys.stderr)
        return 1
    print(json.dumps(results, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
