"""Run repeated controlled negotiations without calculating aggregate metrics."""

from __future__ import annotations

import hashlib
import json
import uuid
from collections.abc import Mapping
from copy import deepcopy
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from .models import validate_scenario
from .provider_factory import create_role_adapters, normalize_generation_params, resolve_models
from .runner import run_llm_negotiation
from .scenario import load_scenario
from .storage import DEFAULT_DB_PATH


@dataclass(frozen=True)
class ExperimentResult:
    """Identity and terminal status for one persisted repetition."""

    condition_id: str
    run_id: str
    outcome_status: str | None


def condition_id_for(variation: dict[str, Any], namespace: str | None = None) -> str:
    """Return a stable ID for one canonical variation definition."""
    payload = {"variation": variation}
    if namespace is not None:
        payload["namespace"] = namespace
    encoded = json.dumps(payload, sort_keys=True, separators=(",", ":"), ensure_ascii=True)
    return f"condition-{hashlib.sha256(encoded.encode('utf-8')).hexdigest()[:16]}"


def _merge_generation_params(*sources: Mapping[str, Any] | None) -> dict[str, Any]:
    """Validate and merge hyperparameter mappings in precedence order; None clears a key."""
    merged: dict[str, Any] = {}
    for source in sources:
        if source is None:
            continue
        validated = normalize_generation_params(source)
        for key, value in source.items():
            if value is None:
                merged.pop(key, None)
            else:
                merged[key] = validated[key]
    return merged


class ExperimentRunner:
    """Expand configured variations into sequential, persisted negotiation runs."""

    def __init__(
        self,
        config: dict[str, Any] | str | Path,
        *,
        db_path: str | Path = DEFAULT_DB_PATH,
        condition_namespace: str | None = None,
        seller_prompt_path: str | Path | None = None,
        buyer_prompt_path: str | Path | None = None,
        seller_model: str | None = None,
        buyer_model: str | None = None,
        generation_params: Mapping[str, Any] | None = None,
    ):
        self.config_path = Path(config) if isinstance(config, (str, Path)) else None
        if self.config_path is not None:
            self.config = json.loads(self.config_path.read_text(encoding="utf-8"))
        else:
            self.config = deepcopy(config)
        if not isinstance(self.config, dict):
            raise ValueError("Experiment config must be an object")
        repetitions = self.config.get("repetitions")
        if isinstance(repetitions, bool) or not isinstance(repetitions, int) or repetitions <= 0:
            raise ValueError("repetitions must be a positive integer")
        if not isinstance(self.config.get("scenario_path"), str):
            raise ValueError("scenario_path must be a string")
        variations = self.config.get("variations")
        if not isinstance(variations, list) or not variations:
            raise ValueError("variations must be a non-empty list")
        if any(not isinstance(variation, dict) for variation in variations):
            raise ValueError("each variation must be an object")
        self.db_path = Path(db_path)
        self.seller_prompt_path = seller_prompt_path
        self.buyer_prompt_path = buyer_prompt_path
        self.seller_model = seller_model
        self.buyer_model = buyer_model
        if "generation_params" in self.config and self.config["generation_params"] is not None:
            normalize_generation_params(self.config["generation_params"])
        if generation_params is not None:
            normalize_generation_params(generation_params)
            self.generation_params: dict[str, Any] | None = dict(generation_params)
        else:
            self.generation_params = None
        self.condition_namespace = condition_namespace or self.config.get("condition_namespace")
        if self.condition_namespace is None and self.config_path is not None:
            self.condition_namespace = self.config_path.stem

    def run(self) -> list[ExperimentResult]:
        base_scenario = load_scenario(self._scenario_path())
        results: list[ExperimentResult] = []
        for variation in self.config["variations"]:
            seller_model = (
                self.seller_model
                if self.seller_model is not None
                else variation.get("seller_model", self.config.get("seller_model"))
            )
            buyer_model = (
                self.buyer_model
                if self.buyer_model is not None
                else variation.get("buyer_model", self.config.get("buyer_model"))
            )
            models, registry_version = resolve_models(seller_model, buyer_model)
            seller_model = models["seller"]["alias"]
            buyer_model = models["buyer"]["alias"]
            condition = dict(variation)
            if seller_model is not None:
                condition["seller_model"] = seller_model
            if buyer_model is not None:
                condition["buyer_model"] = buyer_model
            prompts = {
                role: {
                    "name": Path(path).name,
                    "sha256": hashlib.sha256(Path(path).read_bytes()).hexdigest(),
                }
                for role, path in (
                    ("seller", self.seller_prompt_path),
                    ("buyer", self.buyer_prompt_path),
                )
                if path is not None
            }
            if prompts:
                condition["prompts"] = prompts
            generation_params = _merge_generation_params(
                self.config.get("generation_params"),
                variation.get("generation_params"),
                self.generation_params,
            )
            condition.pop("generation_params", None)
            if generation_params:
                condition["generation_params"] = generation_params
            condition_id = condition_id_for(condition, self.condition_namespace)
            scenario = deepcopy(base_scenario)
            overrides = {
                key: value for key, value in variation.items()
                if key not in {"seller_model", "buyer_model", "generation_params"}
            }
            _deep_merge(scenario, overrides)
            validate_scenario(scenario)
            for repetition in range(1, self.config["repetitions"] + 1):
                run_id = f"{condition_id}-rep-{repetition}-{uuid.uuid4().hex[:8]}"
                if generation_params:
                    adapters, model_config = create_role_adapters(
                        models, registry_version, generation_params=generation_params
                    )
                else:
                    adapters, model_config = create_role_adapters(models, registry_version)
                engine = run_llm_negotiation(
                    deepcopy(scenario),
                    adapters,
                    run_id=run_id,
                    db_path=self.db_path,
                    condition_id=condition_id,
                    seller_prompt_path=self.seller_prompt_path,
                    buyer_prompt_path=self.buyer_prompt_path,
                    model_config=model_config,
                )
                results.append(
                    ExperimentResult(
                        condition_id,
                        run_id,
                        engine.state.outcome.status if engine.state.outcome else None,
                    )
                )
        return results

    def _scenario_path(self) -> Path:
        path = Path(self.config["scenario_path"])
        if path.is_absolute() or path.exists() or self.config_path is None:
            return path
        return self.config_path.parent / path

def _deep_merge(target: dict, overrides: dict) -> None:
    for key, value in overrides.items():
        if isinstance(value, dict) and isinstance(target.get(key), dict):
            _deep_merge(target[key], value)
        else:
            target[key] = deepcopy(value)


def compare_experiment_configs(
    config_a: str | Path,
    config_b: str | Path,
    *,
    db_path: str | Path | None = DEFAULT_DB_PATH,
) -> str:
    """Run two configs and return a plain-text baseline/treatment comparison."""
    from .metrics import aggregate_run_metrics, collect_run_metrics

    database = db_path or DEFAULT_DB_PATH
    runner_a = ExperimentRunner(
        config_a,
        db_path=database,
        condition_namespace="baseline",
    )
    runner_b = ExperimentRunner(
        config_b,
        db_path=database,
        condition_namespace="treatment",
    )
    if len(runner_a.config["variations"]) != 1 or len(runner_b.config["variations"]) != 1:
        raise ValueError("Comparison only supports configs with a single variation for now.")
    results_a = runner_a.run()
    results_b = runner_b.run()

    def current_metrics(results: list[ExperimentResult]) -> dict[str, Any]:
        run_ids = [result.run_id for result in results]
        return aggregate_run_metrics(collect_run_metrics(database, run_ids=run_ids))

    return format_comparison(current_metrics(results_a), current_metrics(results_b))


def format_comparison(
    metrics_a: dict[str, Any],
    metrics_b: dict[str, Any],
) -> str:
    """Format the requested metrics as a dependency-free comparison table."""
    rows = (
        ("Agreement Rate", "agreement_rate"),
        ("Mean Joint Utility", "average_joint_utility"),
        ("GFT", "gft"),
        ("Bundle Frequency", "bundle_frequency"),
    )
    lines = [
        "Metric                  Condition A (Baseline: No Bundles)  "
        "Condition B (Treatment: Bundles Enabled)",
        "-" * 102,
    ]
    for label, key in rows:
        lines.append(f"{label:<24} {str(metrics_a.get(key)):<34} {str(metrics_b.get(key))}")
    return "\n".join(lines)
