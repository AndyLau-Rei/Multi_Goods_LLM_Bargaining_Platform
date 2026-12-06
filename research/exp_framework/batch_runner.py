"""Checkpoint/resume batch runner with pre-flight health checks and full replay audit."""

from __future__ import annotations

import argparse
import json
import sqlite3
import sys
import threading
import time
from collections.abc import Mapping
from concurrent.futures import ThreadPoolExecutor, as_completed
from contextlib import closing
from itertools import product
from pathlib import Path
from typing import Any, Callable, Sequence

from bargaining_platform.experiments import condition_id_for
from bargaining_platform.provider_factory import normalize_generation_params
from bargaining_platform.storage import ReplayDivergenceError, replay_run

from .baselines import baseline_adapter_builder, is_baseline_model
from .health_check import assert_models_healthy
from .provider_key_resolver import DEFAULT_REQUEST_TIMEOUT, create_provider_role_adapters
from .runner_ext import prepare_cell_scenario, run_experiment_negotiation
from .scenarios import load_research_scenario


def cell_condition_id(cell: dict[str, Any], namespace: str) -> str:
    """Return a deterministic condition_id for one experiment cell."""
    payload = {
        "zopa": cell["zopa"],
        "info_level": cell["info_level"],
        "contract_arm": cell["contract_arm"],
        "max_rounds": cell["max_rounds"],
        "seller_model": cell["seller_model"],
        "buyer_model": cell["buyer_model"],
    }
    for optional_key in ("diagnostic_mode", "seller_prompt", "buyer_prompt"):
        if optional_key in cell and cell[optional_key] is not None:
            payload[optional_key] = cell[optional_key]
    gen_params = normalize_generation_params(cell.get("generation_params"))
    if gen_params:
        payload["generation_params"] = gen_params
    return condition_id_for(payload, namespace)


def _merge_cell_generation_params(
    base_params: Mapping[str, Any],
    override_params: Any,
) -> dict[str, Any]:
    merged = dict(base_params)
    if override_params is not None:
        merged.update(normalize_generation_params(override_params))
    return normalize_generation_params(merged)


def expand_batch_cells(config: dict[str, Any]) -> list[dict[str, Any]]:
    """Expand explicit cells or a Cartesian matrix definition into concrete cell dicts."""
    config_gen_params = normalize_generation_params(config.get("generation_params"))
    if "cells" in config:
        cells = config["cells"]
        if not isinstance(cells, list) or not cells:
            raise ValueError("config['cells'] must be a non-empty list")
        expanded: list[dict[str, Any]] = []
        for raw_cell in cells:
            cell = dict(raw_cell)
            merged = _merge_cell_generation_params(config_gen_params, cell.get("generation_params"))
            if merged:
                cell["generation_params"] = merged
            else:
                cell.pop("generation_params", None)
            expanded.append(cell)
        return expanded

    matrix = config.get("matrix")
    if not isinstance(matrix, dict):
        raise ValueError("Batch config must define either 'cells' or 'matrix'")

    zopas = matrix["zopas"]
    info_levels = matrix["info_levels"]
    contract_arms = matrix["contract_arms"]
    max_rounds_list = matrix["max_rounds"]
    model_pairs = matrix["model_pairs"]
    if not all([zopas, info_levels, contract_arms, max_rounds_list, model_pairs]):
        raise ValueError("All matrix factor lists must be non-empty")

    cells: list[dict[str, Any]] = []
    for zopa, info_level, contract_arm, max_rounds, pair in product(
        zopas, info_levels, contract_arms, max_rounds_list, model_pairs
    ):
        seller_model, buyer_model = pair
        cell: dict[str, Any] = {
            "zopa": zopa,
            "info_level": info_level,
            "contract_arm": contract_arm,
            "max_rounds": int(max_rounds),
            "seller_model": seller_model,
            "buyer_model": buyer_model,
        }
        if config_gen_params:
            cell["generation_params"] = dict(config_gen_params)
        cells.append(cell)
    return cells


def _load_existing_status(db_path: Path) -> dict[tuple[str, int], list[str]]:
    """Map (condition_id, rep_index) -> list of persisted outcome_status values."""
    if not db_path.exists():
        return {}
    status_map: dict[tuple[str, int], list[str]] = {}
    with closing(sqlite3.connect(db_path)) as connection:
        tables = {
            row[0]
            for row in connection.execute(
                "SELECT name FROM sqlite_master WHERE type = 'table'"
            )
        }
        if "runs" not in tables:
            return {}
        rows = connection.execute(
            "SELECT condition_id, outcome_status, model_config_json FROM runs"
        ).fetchall()
    for condition_id, outcome_status, model_config_json in rows:
        if not condition_id or not model_config_json:
            continue
        meta = (json.loads(model_config_json) or {}).get("experiment_meta") or {}
        rep_index = meta.get("rep_index")
        if isinstance(rep_index, int):
            status_map.setdefault((condition_id, rep_index), []).append(
                outcome_status or "ERROR"
            )
    return status_map


def verify_db_replays(db_path: str | Path) -> dict[str, Any]:
    """Run deterministic replay_run on every non-ERROR run in db_path."""
    database = Path(db_path)
    if not database.exists():
        return {"total_valid_runs": 0, "replay_verified_runs": 0, "divergences": []}
    with closing(sqlite3.connect(database)) as connection:
        run_ids = [
            row[0]
            for row in connection.execute(
                "SELECT run_id FROM runs WHERE outcome_status IS NOT NULL AND outcome_status != 'ERROR' ORDER BY run_id"
            ).fetchall()
        ]
    divergences: list[dict[str, str]] = []
    verified = 0
    for run_id in run_ids:
        try:
            replay_run(run_id, database)
            verified += 1
        except Exception as exc:
            divergences.append({"run_id": run_id, "error": str(exc)})
    return {
        "total_valid_runs": len(run_ids),
        "replay_verified_runs": verified,
        "divergences": divergences,
    }


def _default_adapter_builder(
    seller_model: str,
    buyer_model: str,
    cell: dict[str, Any],
    *,
    timeout: float = DEFAULT_REQUEST_TIMEOUT,
) -> tuple[dict[str, Any], dict[str, Any]]:
    if is_baseline_model(seller_model) and is_baseline_model(buyer_model):
        return baseline_adapter_builder(seller_model, buyer_model, cell)
    return create_provider_role_adapters(
        seller_model,
        buyer_model,
        timeout=timeout,
        generation_params=cell.get("generation_params"),
    )


def run_batch(
    config: dict[str, Any] | str | Path,
    *,
    db_path: str | Path | None = None,
    adapter_builder: Callable[[str, str, dict[str, Any]], tuple[Any, dict[str, Any] | None]] | None = None,
    max_workers: int = 1,
    retry_errors: bool = False,
    skip_health_check: bool = False,
    verify_replay: bool = True,
    rate_limit_delay: float = 0.0,
    max_reps: int | None = None,
    models: Sequence[str] | None = None,
    max_consecutive_errors: int | None = None,
    show_progress: bool = False,
    timeout: float = DEFAULT_REQUEST_TIMEOUT,
    generation_params: Mapping[str, Any] | None = None,
) -> dict[str, Any]:
    """Execute a batch experiment with checkpoint/resume, optional concurrency, and replay audit."""
    if max_reps is not None and max_reps < 1:
        raise ValueError("max_reps must be >= 1")
    if max_consecutive_errors is not None and max_consecutive_errors < 1:
        raise ValueError("max_consecutive_errors must be >= 1")

    config_path = Path(config) if isinstance(config, (str, Path)) else None
    cfg = json.loads(config_path.read_text(encoding="utf-8")) if config_path else dict(config)

    namespace = cfg.get("namespace") or (config_path.stem if config_path else "batch")
    repetitions = int(cfg["repetitions"])
    effective_reps = min(repetitions, max_reps) if max_reps is not None else repetitions
    target_db = Path(db_path or cfg["db_path"])
    override_gen_params = normalize_generation_params(generation_params)
    cells = expand_batch_cells(cfg)
    if override_gen_params:
        for cell in cells:
            cell["generation_params"] = _merge_cell_generation_params(
                normalize_generation_params(cell.get("generation_params")),
                override_gen_params,
            )

    if models is not None:
        allowed_models = set(models)
        cells = [
            c for c in cells
            if c["seller_model"] in allowed_models and c["buyer_model"] in allowed_models
        ]
        if not cells:
            raise ValueError(f"No cells matched --models filter: {sorted(allowed_models)}")

    existing = _load_existing_status(target_db)
    pending: list[tuple[dict[str, Any], str, int, int]] = []
    skipped_completed = 0
    skipped_errors = 0

    for cell in cells:
        cid = cell_condition_id(cell, namespace)
        for rep_index in range(1, effective_reps + 1):
            statuses = existing.get((cid, rep_index), [])
            if any(status != "ERROR" for status in statuses):
                skipped_completed += 1
                continue
            if statuses and not retry_errors:
                skipped_errors += 1
                continue
            pending.append((cell, cid, rep_index, len(statuses)))

    if pending and not skip_health_check and adapter_builder is None:
        aliases_by_params: dict[str, tuple[dict[str, Any], list[str]]] = {}
        for cell, _, _, _ in pending:
            cell_params = normalize_generation_params(cell.get("generation_params"))
            key = json.dumps(cell_params, sort_keys=True)
            _, bucket = aliases_by_params.setdefault(key, (cell_params, []))
            for alias in (cell["seller_model"], cell["buyer_model"]):
                if not is_baseline_model(alias):
                    bucket.append(alias)
        for group_params, group_aliases in aliases_by_params.values():
            if group_aliases:
                assert_models_healthy(
                    group_aliases,
                    timeout=timeout,
                    generation_params=group_params or None,
                )

    builder = adapter_builder or (
        lambda s, b, c: _default_adapter_builder(s, b, c, timeout=timeout)
    )
    db_lock = threading.Lock()
    scenario_cache: dict[tuple[str, str, int], dict] = {}
    for cell, _, _, _ in pending:
        key = (cell["zopa"], cell["contract_arm"], cell["max_rounds"])
        if key not in scenario_cache:
            base_name = f"{cell['zopa']}_{'single' if cell['contract_arm'] == 'single_only' else 'multi'}"
            scenario_cache[key] = prepare_cell_scenario(
                load_research_scenario(base_name),
                contract_arm=cell["contract_arm"],
                max_rounds=cell["max_rounds"],
            )

    abort_event = threading.Event()
    progress_lock = threading.Lock()
    progress_state = {"done": 0, "agreements": 0, "errors": 0, "streak": 0}
    started_at = time.monotonic()

    def _record_outcome(status: str) -> None:
        with progress_lock:
            progress_state["done"] += 1
            if status == "AGREEMENT":
                progress_state["agreements"] += 1
            if status == "ERROR":
                progress_state["errors"] += 1
                progress_state["streak"] += 1
                if max_consecutive_errors is not None and progress_state["streak"] >= max_consecutive_errors:
                    abort_event.set()
            elif status != "ABORTED":
                progress_state["streak"] = 0
            done = progress_state["done"]
            total = len(pending)
            if show_progress and (done % 10 == 0 or done == total):
                elapsed = max(0.001, time.monotonic() - started_at)
                eta = (elapsed / done) * (total - done)
                print(
                    f"[{done}/{total}] agreements={progress_state['agreements']} "
                    f"errors={progress_state['errors']} elapsed={elapsed:.1f}s eta={eta:.1f}s",
                    file=sys.stderr,
                )

    def _run_one(job: tuple[dict[str, Any], str, int, int]) -> str:
        if abort_event.is_set():
            _record_outcome("ABORTED")
            return "ABORTED"
        cell, cid, rep_index, retry_index = job
        if rate_limit_delay > 0:
            time.sleep(rate_limit_delay)
        if abort_event.is_set():
            _record_outcome("ABORTED")
            return "ABORTED"
        run_id = (
            f"{cid}__rep{rep_index:03d}"
            if retry_index == 0
            else f"{cid}__rep{rep_index:03d}__retry{retry_index}"
        )
        scenario = scenario_cache[(cell["zopa"], cell["contract_arm"], cell["max_rounds"])]
        adapters, model_config = builder(cell["seller_model"], cell["buyer_model"], cell)
        try:
            experiment_meta = {
                "zopa": cell["zopa"],
                "max_rounds": cell["max_rounds"],
                "rep_index": rep_index,
                "cell_id": cid,
                "retry_index": retry_index,
            }
            if cell.get("generation_params"):
                experiment_meta["generation_params"] = dict(cell["generation_params"])
            engine = run_experiment_negotiation(
                scenario,
                adapters,
                info_level=cell["info_level"],
                contract_arm=cell["contract_arm"],
                run_id=run_id,
                db_path=target_db,
                condition_id=cid,
                seller_prompt_path=cell.get("seller_prompt"),
                buyer_prompt_path=cell.get("buyer_prompt"),
                model_config=model_config,
                experiment_meta=experiment_meta,
                db_lock=db_lock,
            )
            status = engine.state.outcome.status if engine.state.outcome else "UNKNOWN"
        except Exception:
            status = "ERROR"
        _record_outcome(status)
        return status

    outcomes: list[str] = []
    if max_workers <= 1:
        for job in pending:
            outcomes.append(_run_one(job))
    else:
        with ThreadPoolExecutor(max_workers=max_workers) as pool:
            futures = [pool.submit(_run_one, job) for job in pending]
            for future in as_completed(futures):
                outcomes.append(future.result())

    replay_audit = verify_db_replays(target_db) if verify_replay else None
    if replay_audit is not None and replay_audit["divergences"]:
        raise ReplayDivergenceError(
            f"Replay divergences detected: {replay_audit['divergences']}"
        )

    aborted_count = sum(status == "ABORTED" for status in outcomes)
    return {
        "db_path": str(target_db),
        "total_jobs": len(cells) * effective_reps,
        "executed": len(pending) - aborted_count,
        "errors": sum(status == "ERROR" for status in outcomes),
        "aborted": aborted_count,
        "circuit_breaker_triggered": abort_event.is_set(),
        "skipped_completed": skipped_completed,
        "skipped_errors": skipped_errors,
        "replay_audit": replay_audit,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Run a resumable bargaining experiment batch")
    parser.add_argument("--config", required=True, help="Path to batch config JSON")
    parser.add_argument("--db-path", default=None, help="Override SQLite DB path")
    parser.add_argument("--max-workers", type=int, default=1, help="Worker thread count")
    parser.add_argument("--retry-errors", action="store_true", help="Retry prior ERROR runs")
    parser.add_argument("--skip-health-check", action="store_true", help="Skip pre-flight probe")
    parser.add_argument("--rate-limit-delay", type=float, default=0.0, help="Per-job delay (s)")
    parser.add_argument("--max-reps", type=int, default=None, help="Cap repetitions per cell (e.g. 10 for Wave 1)")
    parser.add_argument("--models", nargs="+", default=None, help="Filter cells to these model aliases")
    parser.add_argument(
        "--max-consecutive-errors",
        type=int,
        default=None,
        help="Abort remaining jobs after N consecutive ERROR runs",
    )
    parser.add_argument(
        "--timeout",
        type=float,
        default=DEFAULT_REQUEST_TIMEOUT,
        help=f"Per-request HTTP timeout in seconds (default: {DEFAULT_REQUEST_TIMEOUT})",
    )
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
    cli_gen_params = normalize_generation_params({
        "temperature": args.temperature,
        "max_tokens": args.max_tokens,
        "enable_thinking": getattr(args, "enable_thinking", None),
    })

    summary = run_batch(
        args.config,
        db_path=args.db_path,
        max_workers=args.max_workers,
        retry_errors=args.retry_errors,
        skip_health_check=args.skip_health_check,
        rate_limit_delay=args.rate_limit_delay,
        max_reps=args.max_reps,
        models=args.models,
        max_consecutive_errors=args.max_consecutive_errors,
        show_progress=True,
        timeout=args.timeout,
        generation_params=cli_gen_params or None,
    )
    print(json.dumps(summary, indent=2))
    return 1 if summary["circuit_breaker_triggered"] else 0


if __name__ == "__main__":
    raise SystemExit(main())
