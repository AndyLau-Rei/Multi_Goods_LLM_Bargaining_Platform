"""Checkpoint/resume batch runner with pre-flight health checks and full replay audit."""

from __future__ import annotations

import argparse
import json
import sqlite3
import threading
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from contextlib import closing
from itertools import product
from pathlib import Path
from typing import Any, Callable

from bargaining_platform.experiments import condition_id_for
from bargaining_platform.provider_factory import create_role_adapters, resolve_models
from bargaining_platform.storage import ReplayDivergenceError, replay_run

from .baselines import baseline_adapter_builder, is_baseline_model
from .health_check import assert_models_healthy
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
    return condition_id_for(payload, namespace)


def expand_batch_cells(config: dict[str, Any]) -> list[dict[str, Any]]:
    """Expand explicit cells or a Cartesian matrix definition into concrete cell dicts."""
    if "cells" in config:
        cells = config["cells"]
        if not isinstance(cells, list) or not cells:
            raise ValueError("config['cells'] must be a non-empty list")
        return [dict(cell) for cell in cells]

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
        cells.append({
            "zopa": zopa,
            "info_level": info_level,
            "contract_arm": contract_arm,
            "max_rounds": int(max_rounds),
            "seller_model": seller_model,
            "buyer_model": buyer_model,
        })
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
    seller_model: str, buyer_model: str, cell: dict[str, Any]
) -> tuple[dict[str, Any], dict[str, Any]]:
    if is_baseline_model(seller_model) and is_baseline_model(buyer_model):
        return baseline_adapter_builder(seller_model, buyer_model, cell)
    models, registry_version = resolve_models(seller_model, buyer_model)
    return create_role_adapters(models, registry_version)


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
) -> dict[str, Any]:
    """Execute a batch experiment with checkpoint/resume, optional concurrency, and replay audit."""
    config_path = Path(config) if isinstance(config, (str, Path)) else None
    cfg = json.loads(config_path.read_text(encoding="utf-8")) if config_path else dict(config)

    namespace = cfg.get("namespace") or (config_path.stem if config_path else "batch")
    repetitions = int(cfg["repetitions"])
    target_db = Path(db_path or cfg["db_path"])
    cells = expand_batch_cells(cfg)

    existing = _load_existing_status(target_db)
    pending: list[tuple[dict[str, Any], str, int, int]] = []
    skipped_completed = 0
    skipped_errors = 0

    for cell in cells:
        cid = cell_condition_id(cell, namespace)
        for rep_index in range(1, repetitions + 1):
            statuses = existing.get((cid, rep_index), [])
            if any(status != "ERROR" for status in statuses):
                skipped_completed += 1
                continue
            if statuses and not retry_errors:
                skipped_errors += 1
                continue
            pending.append((cell, cid, rep_index, len(statuses)))

    if pending and not skip_health_check and adapter_builder is None:
        aliases: list[str] = []
        for cell, _, _, _ in pending:
            for alias in (cell["seller_model"], cell["buyer_model"]):
                if not is_baseline_model(alias):
                    aliases.append(alias)
        if aliases:
            assert_models_healthy(aliases)

    builder = adapter_builder or _default_adapter_builder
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

    def _run_one(job: tuple[dict[str, Any], str, int, int]) -> str:
        cell, cid, rep_index, retry_index = job
        if rate_limit_delay > 0:
            time.sleep(rate_limit_delay)
        run_id = (
            f"{cid}__rep{rep_index:03d}"
            if retry_index == 0
            else f"{cid}__rep{rep_index:03d}__retry{retry_index}"
        )
        scenario = scenario_cache[(cell["zopa"], cell["contract_arm"], cell["max_rounds"])]
        adapters, model_config = builder(cell["seller_model"], cell["buyer_model"], cell)
        try:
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
                experiment_meta={
                    "zopa": cell["zopa"],
                    "max_rounds": cell["max_rounds"],
                    "rep_index": rep_index,
                    "cell_id": cid,
                    "retry_index": retry_index,
                },
                db_lock=db_lock,
            )
            return engine.state.outcome.status if engine.state.outcome else "UNKNOWN"
        except Exception:
            return "ERROR"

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

    return {
        "db_path": str(target_db),
        "total_jobs": len(cells) * repetitions,
        "executed": len(pending),
        "errors": sum(status == "ERROR" for status in outcomes),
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
    args = parser.parse_args(argv)

    summary = run_batch(
        args.config,
        db_path=args.db_path,
        max_workers=args.max_workers,
        retry_errors=args.retry_errors,
        skip_health_check=args.skip_health_check,
        rate_limit_delay=args.rate_limit_delay,
    )
    print(json.dumps(summary, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
