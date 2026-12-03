"""Reconstruct what one experiment changed from configs, scenarios, and prompts.

The report layer must not hard-code scenario names, condition names, or metric
choices. Everything it renders is derived from the persisted run snapshots plus
the experiment config files that produced them.
"""

from __future__ import annotations

import difflib
import hashlib
import json
import sqlite3
from collections import Counter
from contextlib import closing
from dataclasses import dataclass, field
from fractions import Fraction
from itertools import product
from pathlib import Path
from typing import Any

from .experiments import condition_id_for
from .metrics import _fraction
from .provider_factory import resolve_models
from .storage import DEFAULT_DB_PATH, _create_schema


_MISSING = "<absent>"
_MAX_PROFILE_COMBINATIONS = 200_000


@dataclass(frozen=True)
class ConditionInfo:
    """One variation declared by an experiment config file."""

    condition_id: str
    label: str
    config: str
    index: int
    variation: dict[str, Any]


@dataclass
class Factor:
    """One dimension that actually varies across the analysed runs."""

    path: str
    kind: str
    values: list[str]
    run_ids_by_value: dict[str, list[str]]
    numeric_values: list[float] | None = None
    structural: bool = False

    @property
    def comparable(self) -> bool:
        return (
            not self.structural
            and len(self.values) >= 2
            and all(self.run_ids_by_value[value] for value in self.values)
        )


@dataclass
class RunContext:
    """Persisted experiment facts for one run."""

    run_id: str
    condition_id: str | None
    scenario_id: str
    scenario: dict[str, Any]
    model_config: dict[str, Any]
    outcome_status: str | None
    seller_model: str | None = None
    buyer_model: str | None = None
    seller_prompt_version: str | None = None
    buyer_prompt_version: str | None = None
    profile_key: str = ""
    prompt_metadata: dict[str, dict[str, Any]] = field(default_factory=dict)
    first_prompts: dict[str, str] = field(default_factory=dict)


@dataclass
class ExperimentContext:
    """Everything the report needs before it decides which figures to draw."""

    db_path: Path
    runs: list[RunContext]
    condition_map: dict[str, ConditionInfo]
    config_paths: list[Path]
    factors: list[Factor]
    scenario_profiles: dict[str, dict[str, Any]]
    prompt_variants: list[dict[str, Any]]
    coverage: list[dict[str, Any]]
    label_source: str

    def labels(self) -> dict[str, str]:
        return _group_labels(self)


def load_context(
    db_path: str | Path = DEFAULT_DB_PATH,
    config_paths: list[str | Path] | tuple[str | Path, ...] = (),
    condition_ids: list[str] | tuple[str, ...] | None = None,
) -> ExperimentContext:
    """Read runs, configs, scenarios, and prompt metadata into one context."""
    database = Path(db_path)
    paths = [Path(path) for path in config_paths]
    condition_map = load_experiment_configs(paths)
    runs = _load_runs(database, condition_ids)
    profiles = _scenario_profiles(runs)
    return ExperimentContext(
        db_path=database,
        runs=runs,
        condition_map=condition_map,
        config_paths=paths,
        factors=discover_factors(runs),
        scenario_profiles=profiles,
        prompt_variants=prompt_variants(runs),
        coverage=coverage_rows(condition_map, runs),
        label_source="config" if condition_map else "inferred",
    )


def load_experiment_configs(paths: list[Path]) -> dict[str, ConditionInfo]:
    """Map every configured variation back to the condition ID it produces."""
    condition_map: dict[str, ConditionInfo] = {}
    for path in paths:
        data = json.loads(path.read_text(encoding="utf-8"))
        variations = data.get("variations")
        if not isinstance(variations, list):
            raise ValueError(f"Experiment config has no variations: {path}")
        namespace = data.get("condition_namespace") or path.stem
        for index, variation in enumerate(variations, start=1):
            if not isinstance(variation, dict):
                raise ValueError(f"Variation must be an object: {path}#{index}")
            condition = dict(variation)
            seller = _resolved_alias(
                variation.get("seller_model", data.get("seller_model")), "seller"
            )
            buyer = _resolved_alias(
                variation.get("buyer_model", data.get("buyer_model")), "buyer"
            )
            if seller is not None:
                condition["seller_model"] = seller
            if buyer is not None:
                condition["buyer_model"] = buyer
            condition_id = condition_id_for(condition, namespace)
            condition_map[condition_id] = ConditionInfo(
                condition_id=condition_id,
                label=f"{path.stem}#{index} {_variation_summary(variation)}".strip(),
                config=str(path),
                index=index,
                variation=dict(variation),
            )
    return condition_map


def _resolved_alias(alias: Any, role: str) -> str | None:
    """Match ExperimentRunner: unset models resolve to the whitelist default."""
    try:
        models, _ = resolve_models(
            alias if role == "seller" else None,
            alias if role == "buyer" else None,
        )
    except (ValueError, RuntimeError):
        return alias if isinstance(alias, str) else None
    return models[role]["alias"]


def _variation_summary(variation: dict[str, Any]) -> str:
    leaves = list(_flatten(variation))
    if not leaves:
        return "base"
    return ", ".join(f"{path}={_value_label(value)}" for path, value in leaves[:3])


def scenario_profile(scenario: dict[str, Any]) -> dict[str, Any]:
    """Summarize a scenario and decide whether it is structurally tradeable."""
    seller = (scenario.get("private_profiles") or {}).get("seller") or {}
    buyer = (scenario.get("private_profiles") or {}).get("buyer") or {}
    limits = (scenario.get("legal_ranges") or {}).get("max_quantity") or {}
    catalog = scenario.get("catalog") or []
    items = []
    quantities = []
    for item in catalog:
        item_id = item.get("id")
        stock = _integer(item.get("seller_stock"))
        limit = _integer(limits.get(item_id, stock))
        quantity = min(value for value in (stock, limit) if value is not None) if (
            stock is not None or limit is not None
        ) else 0
        value = _fraction((buyer.get("unit_value") or {}).get(item_id))
        cost = _fraction((seller.get("unit_cost") or {}).get(item_id))
        floor = _fraction((seller.get("minimum_unit_price") or {}).get(item_id))
        surplus = value - cost if value is not None and cost is not None else None
        quantities.append(quantity)
        items.append(
            {
                "item_id": item_id,
                "seller_stock": stock,
                "max_quantity": quantity,
                "buyer_value": _as_float(value),
                "seller_cost": _as_float(cost),
                "minimum_unit_price": _as_float(floor),
                "unit_surplus": _as_float(surplus),
            }
        )
    budget = _fraction(buyer.get("budget"))
    seller_reservation = _fraction(seller.get("reservation_utility")) or Fraction(0)
    buyer_reservation = _fraction(buyer.get("reservation_utility")) or Fraction(0)
    reservation_sum = seller_reservation + buyer_reservation
    max_surplus, budget_limited = _max_feasible_surplus(items, quantities, budget)
    feasible = None
    if max_surplus is not None:
        feasible = max_surplus >= reservation_sum
    bundle_rules = scenario.get("bundle_rules") or {}
    return {
        "scenario_id": scenario.get("scenario_id"),
        "max_rounds": scenario.get("max_rounds"),
        "starting_role": scenario.get("starting_role"),
        "catalog_size": len(catalog),
        "item_ids": [item.get("id") for item in catalog],
        "items": items,
        "buyer_budget": _as_float(budget),
        "seller_reservation": _as_float(seller_reservation),
        "buyer_reservation": _as_float(buyer_reservation),
        "reservation_sum": _as_float(reservation_sum),
        "max_joint_surplus": _as_float(max_surplus),
        "budget_limited": budget_limited,
        "feasible": feasible,
        "bundle_max_discount": bundle_rules.get("max_discount_per_unit"),
        "bundle_condition_types": bundle_rules.get("allowed_condition_types") or [],
        "has_bundle_rules": bool(bundle_rules),
    }


def _max_feasible_surplus(
    items: list[dict[str, Any]],
    quantities: list[int],
    budget: Fraction | None,
) -> tuple[Fraction | None, bool]:
    """Return the best joint surplus reachable under stock, quantity, and budget caps."""
    usable = [
        (item, quantity)
        for item, quantity in zip(items, quantities)
        if item["buyer_value"] is not None
        and item["seller_cost"] is not None
        and item["buyer_value"] > item["seller_cost"]
        and quantity > 0
    ]
    if not usable:
        return Fraction(0), False
    combinations = 1
    for _, quantity in usable:
        combinations *= quantity + 1
    if combinations <= _MAX_PROFILE_COMBINATIONS:
        best = Fraction(0)
        for chosen in product(*(range(quantity + 1) for _, quantity in usable)):
            value = sum(
                (_fraction(item["buyer_value"]) * count for (item, _), count in zip(usable, chosen)),
                Fraction(0),
            )
            cost = sum(
                (_fraction(item["seller_cost"]) * count for (item, _), count in zip(usable, chosen)),
                Fraction(0),
            )
            if budget is not None and cost > budget:
                continue
            best = max(best, value - cost)
        return best, budget is not None
    total = sum(
        (
            (_fraction(item["buyer_value"]) - _fraction(item["seller_cost"])) * quantity
            for item, quantity in usable
        ),
        Fraction(0),
    )
    return total, False


def discover_factors(runs: list[RunContext]) -> list[Factor]:
    """Find every scenario, model, and prompt dimension that differs across runs."""
    factors: dict[str, Factor] = {}
    prompt_templates = _template_by_version(runs)
    by_path: dict[str, dict[str, list[str]]] = {}
    structured: set[str] = set()
    for run in runs:
        for path, value in _flatten(run.scenario):
            by_path.setdefault(path, {}).setdefault(_value_label(value), []).append(run.run_id)
            if isinstance(value, (list, dict)):
                structured.add(path)
    for path, groups in by_path.items():
        if len(groups) < 2:
            continue
        factors[path] = _factor(path, "scenario", groups, structural=path in structured)

    model_groups: dict[str, dict[str, list[str]]] = {"seller_model": {}, "buyer_model": {}}
    for run in runs:
        for key, value in (("seller_model", run.seller_model), ("buyer_model", run.buyer_model)):
            model_groups[key].setdefault(value or "unknown", []).append(run.run_id)
    pair_groups: dict[str, list[str]] = {}
    for run in runs:
        pair = f"{run.seller_model or 'unknown'} -> {run.buyer_model or 'unknown'}"
        pair_groups.setdefault(pair, []).append(run.run_id)
    if len(pair_groups) >= 2:
        factors["model_pair"] = _factor("model_pair", "model", pair_groups)
    for key, groups in model_groups.items():
        if len(groups) >= 2:
            factors[key] = _factor(key, "model", groups)

    for role in ("seller", "buyer"):
        groups: dict[str, list[str]] = {}
        for run in runs:
            label = _prompt_label(run, role, prompt_templates)
            groups.setdefault(label, []).append(run.run_id)
        if len(groups) >= 2:
            factors[f"{role}_prompt"] = _factor(f"{role}_prompt", "prompt", groups)
    return sorted(factors.values(), key=lambda factor: (factor.kind, factor.path))


def _factor(
    path: str,
    kind: str,
    groups: dict[str, list[str]],
    *,
    structural: bool = False,
) -> Factor:
    values = sorted(groups)
    numeric = []
    for value in values:
        try:
            numeric.append(float(value))
        except ValueError:
            numeric = []
            break
    return Factor(
        path=path,
        kind=kind,
        values=values,
        run_ids_by_value=groups,
        numeric_values=numeric if len(numeric) == len(values) else None,
        structural=structural,
    )


def prompt_variants(runs: list[RunContext]) -> list[dict[str, Any]]:
    """Group runs by role prompt template/version and diff the first prompt text."""
    prompt_templates = _template_by_version(runs)
    variants: dict[tuple[str, str], dict[str, Any]] = {}
    for run in runs:
        for role in ("seller", "buyer"):
            metadata = run.prompt_metadata.get(role) or {}
            version = _prompt_version(run, role)
            template = _prompt_label(run, role, prompt_templates)
            key = (role, str(version))
            entry = variants.setdefault(
                key,
                {
                    "role": role,
                    "template": template,
                    "template_known": bool(metadata.get("template_id") or template in prompt_templates.values()),
                    "version": str(version),
                    "run_ids": [],
                    "prompt": "",
                },
            )
            entry["run_ids"].append(run.run_id)
            if not entry["prompt"]:
                entry["prompt"] = run.first_prompts.get(role, "")
    ordered = sorted(variants.values(), key=lambda entry: (entry["role"], entry["template"]))
    for variant in ordered:
        variant["run_count"] = len(variant["run_ids"])
        variant["prompt_length"] = len(variant["prompt"])
        variant["version_short"] = _short_hash(variant["version"])
    for role in ("seller", "buyer"):
        role_variants = [entry for entry in ordered if entry["role"] == role]
        reference = next((entry for entry in role_variants if entry["prompt"]), None)
        for variant in role_variants:
            variant["diff_summary"] = _prompt_diff(reference, variant)
    return ordered


def _prompt_version(run: RunContext, role: str) -> str:
    metadata = run.prompt_metadata.get(role) or {}
    version = metadata.get("prompt_version") or (
        run.seller_prompt_version if role == "seller" else run.buyer_prompt_version
    )
    return str(version or "unknown")


def _template_by_version(runs: list[RunContext]) -> dict[tuple[str, str], str]:
    """Map a prompt content version to the template filename observed anywhere."""
    templates: dict[tuple[str, str], str] = {}
    for run in runs:
        for role in ("seller", "buyer"):
            template = (run.prompt_metadata.get(role) or {}).get("template_id")
            if template:
                templates[(role, _prompt_version(run, role))] = template
    return templates


def _prompt_label(
    run: RunContext,
    role: str,
    templates: dict[tuple[str, str], str],
) -> str:
    template = (run.prompt_metadata.get(role) or {}).get("template_id")
    if template:
        return template
    version = _prompt_version(run, role)
    return templates.get((role, version), _short_hash(version))


def _prompt_diff(reference: dict[str, Any] | None, variant: dict[str, Any]) -> str:
    if reference is None or not variant["prompt"]:
        return "no prompt text persisted"
    if reference is variant:
        return "reference variant"
    difference = list(
        difflib.unified_diff(
            reference["prompt"].splitlines(),
            variant["prompt"].splitlines(),
            lineterm="",
        )
    )
    added = sum(line.startswith("+") and not line.startswith("+++") for line in difference)
    removed = sum(line.startswith("-") and not line.startswith("---") for line in difference)
    if added == 0 and removed == 0:
        return "identical first prompt"
    sample = [line for line in difference if line[:1] in {"+", "-"} and line[:3] not in {"+++", "---"}]
    return f"+{added}/-{removed} lines; sample: {' | '.join(sample[:4])[:400]}"


def coverage_rows(
    condition_map: dict[str, ConditionInfo],
    runs: list[RunContext],
) -> list[dict[str, Any]]:
    """Report configured-but-unrun and persisted-but-unconfigured conditions."""
    counts = Counter(run.condition_id for run in runs)
    rows = []
    for condition_id, info in condition_map.items():
        run_count = counts.get(condition_id, 0)
        rows.append(
            {
                "condition_id": condition_id,
                "label": info.label,
                "config": info.config,
                "variation": json.dumps(info.variation, sort_keys=True, ensure_ascii=False),
                "run_count": run_count,
                "status": "run" if run_count else "not_run",
            }
        )
    for condition_id, run_count in sorted(
        counts.items(), key=lambda item: str(item[0])
    ):
        if condition_id is None:
            rows.append(
                {
                    "condition_id": "",
                    "label": "unassigned (no condition id)",
                    "config": "",
                    "variation": "",
                    "run_count": run_count,
                    "status": "unassigned",
                }
            )
        elif condition_id not in condition_map:
            rows.append(
                {
                    "condition_id": condition_id,
                    "label": condition_id,
                    "config": "",
                    "variation": "",
                    "run_count": run_count,
                    "status": "orphan",
                }
            )
    return rows


def _scenario_profiles(runs: list[RunContext]) -> dict[str, dict[str, Any]]:
    profiles: dict[str, dict[str, Any]] = {}
    for run in runs:
        key = run.profile_key or run.scenario_id or "unknown"
        if key not in profiles:
            profile = scenario_profile(run.scenario)
            profile["profile_key"] = key
            profile["run_count"] = 0
            profile["run_ids"] = []
            profiles[key] = profile
        profiles[key]["run_count"] += 1
        profiles[key]["run_ids"].append(run.run_id)
    return profiles


def _group_labels(context: ExperimentContext) -> dict[str, str]:
    """Assign one display label per run using config, then inferred diffs."""
    labels: dict[str, str] = {}
    pairs = {(run.seller_model, run.buyer_model) for run in context.runs}
    include_pair = len(pairs) > 1
    baselines: dict[str, dict[str, Any]] = {}
    for run in context.runs:
        baselines.setdefault(run.scenario_id or "unknown", run.scenario)
    for run in context.runs:
        if run.condition_id and run.condition_id in context.condition_map:
            label = context.condition_map[run.condition_id].label
        elif run.condition_id:
            label = f"condition-{run.condition_id.removeprefix('condition-')[:8]}"
        else:
            scenario_id = run.scenario_id or "unknown"
            baseline = baselines[scenario_id]
            differences = _scenario_differences(baseline, run.scenario)
            label = scenario_id if not differences else f"{scenario_id} ({', '.join(differences[:3])})"
            if not context.condition_map:
                label = f"inferred: {label}"
        if include_pair:
            label = f"{label} | {run.seller_model or 'unknown'}->{run.buyer_model or 'unknown'}"
        labels[run.run_id] = label
    return labels


def _scenario_differences(baseline: dict[str, Any], scenario: dict[str, Any]) -> list[str]:
    baseline_leaves = dict(_flatten(baseline))
    scenario_leaves = dict(_flatten(scenario))
    differences = []
    for path in sorted(set(baseline_leaves) | set(scenario_leaves)):
        left = baseline_leaves.get(path, _MISSING)
        right = scenario_leaves.get(path, _MISSING)
        if _value_label(left) != _value_label(right):
            differences.append(f"{path}={_value_label(right)}")
    return differences


def _load_runs(database: Path, condition_ids: list[str] | tuple[str, ...] | None) -> list[RunContext]:
    with closing(sqlite3.connect(database)) as connection:
        connection.row_factory = sqlite3.Row
        _create_schema(connection)
        query = (
            "SELECT run_id, condition_id, scenario_id, outcome_status, scenario_json,"
            " model_config_json FROM runs"
        )
        parameters: tuple[Any, ...] = ()
        if condition_ids:
            placeholders = ", ".join("?" for _ in condition_ids)
            query += f" WHERE condition_id IN ({placeholders})"
            parameters = tuple(condition_ids)
        query += " ORDER BY run_id"
        rows = connection.execute(query, parameters).fetchall()
        metadata = _prompt_metadata(connection)
        prompts = _first_prompts(connection)
    runs = []
    for row in rows:
        model_config = _decode(row["model_config_json"]) or {}
        roles = model_config.get("roles") or {}
        seller = roles.get("seller") or {}
        buyer = roles.get("buyer") or {}
        run_id = row["run_id"]
        runs.append(
            RunContext(
                run_id=run_id,
                condition_id=row["condition_id"],
                scenario_id=row["scenario_id"],
                scenario=_decode(row["scenario_json"]) or {},
                model_config=model_config,
                outcome_status=row["outcome_status"],
                seller_model=seller.get("public_alias") or seller.get("model_id"),
                buyer_model=buyer.get("public_alias") or buyer.get("model_id"),
                seller_prompt_version=seller.get("prompt_version"),
                buyer_prompt_version=buyer.get("prompt_version"),
                profile_key=_profile_key(row["scenario_id"], _decode(row["scenario_json"]) or {}),
                prompt_metadata=metadata.get(run_id, {}),
                first_prompts=prompts.get(run_id, {}),
            )
        )
    return runs


def _prompt_metadata(connection: sqlite3.Connection) -> dict[str, dict[str, dict[str, Any]]]:
    metadata: dict[str, dict[str, dict[str, Any]]] = {}
    rows = connection.execute(
        "SELECT run_id, actor, metadata_json FROM events"
        " WHERE event_type = 'ACTION_ATTEMPT' AND metadata_json IS NOT NULL"
        " ORDER BY run_id, event_id"
    )
    for row in rows:
        roles = metadata.setdefault(row["run_id"], {})
        actor = row["actor"] or "unknown"
        if actor in roles:
            continue
        payload = _decode(row["metadata_json"]) or {}
        roles[actor] = {
            "template_id": payload.get("prompt_template_id"),
            "prompt_version": payload.get("prompt_version"),
        }
    return metadata


def _first_prompts(connection: sqlite3.Connection) -> dict[str, dict[str, str]]:
    prompts: dict[str, dict[str, str]] = {}
    rows = connection.execute(
        "SELECT run_id, role, prompt FROM prompts ORDER BY run_id, event_id"
    )
    for row in rows:
        roles = prompts.setdefault(row["run_id"], {})
        if row["role"] in roles:
            continue
        roles[row["role"]] = _prompt_text(_decode(row["prompt"]))
    return prompts


def _prompt_text(value: Any) -> str:
    if isinstance(value, str):
        return value
    if isinstance(value, list):
        for message in value:
            if isinstance(message, dict) and message.get("role") == "system":
                return str(message.get("content") or "")
        return "\n".join(
            str(message.get("content") or "")
            for message in value
            if isinstance(message, dict)
        )
    return ""


def _flatten(value: Any, prefix: str = ""):
    if isinstance(value, dict):
        for key in sorted(value):
            yield from _flatten(value[key], f"{prefix}.{key}" if prefix else str(key))
    else:
        yield prefix, value


def _value_label(value: Any) -> str:
    if value is _MISSING or value == _MISSING:
        return _MISSING
    if isinstance(value, bool):
        return str(value).lower()
    if isinstance(value, (int, float, str)):
        return str(value)
    return json.dumps(value, sort_keys=True, ensure_ascii=False)


def _short_hash(value: Any) -> str:
    if not value or value == "unknown":
        return "unknown"
    return str(value)[:8]


def _profile_key(scenario_id: str | None, scenario: dict[str, Any]) -> str:
    encoded = json.dumps(scenario, sort_keys=True, separators=(",", ":"), ensure_ascii=True)
    digest = hashlib.sha256(encoded.encode("utf-8")).hexdigest()[:8]
    return f"{scenario_id or 'unknown'}#{digest}"


def _integer(value: Any) -> int | None:
    try:
        return int(value)
    except (TypeError, ValueError):
        return None


def _as_float(value: Fraction | None) -> float | None:
    return float(value) if value is not None else None


def _decode(value: str | None) -> Any:
    return json.loads(value) if value is not None else None
