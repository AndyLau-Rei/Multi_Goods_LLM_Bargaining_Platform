"""Build experiment tables and a Chinese analysis report from persisted runs.

The report renders whatever the current database actually contains: grouping
labels, scenarios, factors, and prompts all come from :mod:`context`. No
scenario name, condition name, or figure list is hard-coded here.
"""

from __future__ import annotations

import csv
import json
import math
import re
from pathlib import Path
from typing import Any

from .context import ExperimentContext, Factor, load_context
from .metrics import aggregate_run_metrics, collect_run_metrics
from .storage import DEFAULT_DB_PATH


FAILURE_CATEGORIES = (
    "parser_error",
    "hard_constraint",
    "bundle_semantic",
    "validation_error",
    "premature_termination",
    "timeout",
)
_MINIMUM_SAMPLE = 10
_MAX_CI_WIDTH = 0.3


def generate_report(
    db_path: str | Path = DEFAULT_DB_PATH,
    out_dir: str | Path = "results/report",
    *,
    config_paths: list[str | Path] | tuple[str | Path, ...] = (),
    condition_ids: list[str] | tuple[str, ...] | None = None,
    group_by: str = "auto",
    render_figures: bool = True,
) -> dict[str, Any]:
    """Write tables, figures, and a Markdown report for one database."""
    if group_by not in {"auto", "condition", "scenario_model"}:
        raise ValueError(f"Unsupported group_by: {group_by}")
    output = Path(out_dir)
    output.mkdir(parents=True, exist_ok=True)
    context = load_context(db_path, config_paths, condition_ids)
    dataset = build_dataset(context, group_by=group_by, condition_ids=condition_ids)
    table_paths = write_tables(dataset, output)
    figure_result: dict[str, Any] = {"produced": [], "skipped": []}
    if render_figures and dataset["runs"]:
        try:
            from .figures import render_figures as draw_figures
        except ImportError as exc:  # pragma: no cover - optional dependency
            figure_result["skipped"].append(
                {"id": "*", "reason": f"matplotlib unavailable: {exc}"}
            )
        else:
            figure_result = draw_figures(dataset, output / "figures")
    elif not dataset["runs"]:
        figure_result["skipped"].append({"id": "*", "reason": "no persisted runs"})
    report_path = render_report(dataset, table_paths, figure_result, output)
    return {
        "report": report_path,
        "tables": table_paths,
        "figures": figure_result["produced"],
        "skipped_figures": figure_result["skipped"],
        "groups": [group["label"] for group in dataset["groups"]],
        "factors": [factor.path for factor in dataset["context"].factors],
    }


def build_dataset(
    context: ExperimentContext,
    *,
    group_by: str = "auto",
    condition_ids: list[str] | tuple[str, ...] | None = None,
) -> dict[str, Any]:
    """Join per-run metrics with their experiment context and group them."""
    metrics_by_run = (
        {
            record["run_id"]: record
            for record in collect_run_metrics(context.db_path, condition_ids=condition_ids)
        }
        if context.runs
        else {}
    )
    labels = context.labels()
    groups: dict[str, dict[str, Any]] = {}
    runs: list[dict[str, Any]] = []
    for run in context.runs:
        metrics = metrics_by_run.get(run.run_id)
        if metrics is None:
            continue
        prompt_metadata = run.prompt_metadata
        record = dict(metrics)
        record.update(
            {
                "label": _group_label(run, labels, group_by),
                "profile_key": run.profile_key,
                "seller_prompt": (prompt_metadata.get("seller") or {}).get("template_id"),
                "buyer_prompt": (prompt_metadata.get("buyer") or {}).get("template_id"),
            }
        )
        runs.append(record)
        group = groups.setdefault(
            record["label"],
            {
                "label": record["label"],
                "runs": [],
                "label_source": (
                    "config"
                    if run.condition_id and run.condition_id in context.condition_map
                    else "condition_id"
                    if run.condition_id
                    else "inferred"
                ),
            },
        )
        group["runs"].append(record)
    ordered = sorted(groups.values(), key=lambda group: group["label"])
    for group in ordered:
        group["metrics"] = aggregate_run_metrics(group["runs"])
    return {
        "db_path": str(context.db_path),
        "group_by": group_by,
        "context": context,
        "runs": sorted(runs, key=lambda run: run["run_id"]),
        "groups": ordered,
    }


def _group_label(run, labels: dict[str, str], group_by: str) -> str:
    if group_by == "condition":
        return run.condition_id or "unassigned"
    if group_by == "scenario_model":
        return f"{run.scenario_id}:{run.seller_model}->{run.buyer_model}"
    return labels.get(run.run_id, run.scenario_id)


def wilson_interval(successes: int, total: int, z: float = 1.96) -> tuple[float | None, float | None]:
    """Return the 95% Wilson score interval for one agreement rate."""
    if total <= 0:
        return None, None
    proportion = successes / total
    denominator = 1 + z * z / total
    center = (proportion + z * z / (2 * total)) / denominator
    margin = z * math.sqrt(proportion * (1 - proportion) / total + z * z / (4 * total * total))
    margin /= denominator
    return max(0.0, center - margin), min(1.0, center + margin)


def normal_ci(values: list[float]) -> tuple[float, float] | None:
    """Return a normal-approximation 95% interval when at least two values exist."""
    if len(values) < 2:
        return None
    mean = sum(values) / len(values)
    variance = sum((value - mean) ** 2 for value in values) / (len(values) - 1)
    standard_error = math.sqrt(variance / len(values))
    return mean - 1.96 * standard_error, mean + 1.96 * standard_error


def write_tables(dataset: dict[str, Any], out_dir: str | Path) -> dict[str, Path]:
    """Write every CSV table plus the Markdown condition summary."""
    tables = Path(out_dir) / "tables"
    tables.mkdir(parents=True, exist_ok=True)
    paths: dict[str, Path] = {}

    summary_rows = condition_summary_rows(dataset)
    paths["condition_summary_csv"] = _write_csv(
        tables / "condition_summary.csv", list(summary_rows[0].keys()) if summary_rows else ["group"], summary_rows
    )
    paths["condition_summary_md"] = tables / "condition_summary.md"
    paths["condition_summary_md"].write_text(
        markdown_table(summary_rows) + "\n", encoding="utf-8"
    )

    run_rows = run_level_rows(dataset)
    paths["run_level"] = _write_csv(
        tables / "run_level.csv", list(run_rows[0].keys()) if run_rows else ["run_id"], run_rows
    )

    failure_rows = failure_breakdown_rows(dataset)
    paths["failure_breakdown"] = _write_csv(
        tables / "failure_breakdown.csv",
        ["group", "category", "count", "per_run"],
        failure_rows,
    )

    paths["compliance"] = _write_csv(
        tables / "compliance.csv",
        [
            "group", "action_attempts", "hard_constraint_violation_count",
            "hard_constraint_compliance_rate", "fully_compliant_rate",
        ],
        compliance_table_rows(dataset),
    )

    paths["concessions"] = _write_csv(
        tables / "concessions.csv",
        [
            "group", "concession_pairs", "concession_count", "concession_rate",
            "average_concession_size", "average_seller_concession",
            "average_buyer_concession",
        ],
        concession_table_rows(dataset),
    )

    paths["bundle_composition"] = _write_csv(
        tables / "bundle_composition.csv",
        [
            "group", "composition", "item_count", "total_units",
            "discounted_items", "condition_count", "agreement_count", "share",
        ],
        bundle_composition_rows(dataset),
    )

    pair_rows = model_pair_rows(dataset)
    paths["model_pairs"] = _write_csv(
        tables / "model_pairs.csv",
        ["seller_model", "buyer_model", "run_count", "agreement_count", "agreement_rate"],
        pair_rows,
    )

    paths["data_sufficiency"] = _write_csv(
        tables / "data_sufficiency.csv",
        ["group", "run_count", "agreement_rate", "ci_low", "ci_high", "ci_width", "conclusion"],
        data_sufficiency_rows(dataset),
    )

    paths["experiment_coverage"] = _write_csv(
        tables / "experiment_coverage.csv",
        ["condition_id", "label", "config", "variation", "run_count", "status"],
        dataset["context"].coverage,
    )

    paths["scenario_profile"] = _write_csv(
        tables / "scenario_profile.csv",
        [
            "profile_key", "scenario_id", "max_rounds", "catalog_size", "buyer_budget",
            "reservation_sum", "max_joint_surplus", "feasible", "run_count",
        ],
        [
            {key: profile.get(key) for key in (
                "profile_key", "scenario_id", "max_rounds", "catalog_size", "buyer_budget",
                "reservation_sum", "max_joint_surplus", "feasible", "run_count",
            )}
            for profile in dataset["context"].scenario_profiles.values()
        ],
    )

    paths["factor_matrix"] = _write_csv(
        tables / "factor_matrix.csv",
        ["factor", "kind", "value", "run_count", "agreement_count", "agreement_rate", "comparable"],
        factor_rows(dataset),
    )

    paths["prompt_variants"] = _write_csv(
        tables / "prompt_variants.csv",
        ["role", "template", "version", "run_count", "prompt_length", "diff_summary"],
        [
            {key: variant.get(key) for key in (
                "role", "template", "version", "run_count", "prompt_length", "diff_summary",
            )}
            for variant in dataset["context"].prompt_variants
        ],
    )
    return paths


def condition_summary_rows(dataset: dict[str, Any]) -> list[dict[str, Any]]:
    """Flatten every group's aggregate metrics into one table row."""
    rows = []
    for group in dataset["groups"]:
        metrics = group["metrics"]
        ci_low, ci_high = wilson_interval(
            metrics["agreement_count"], metrics["run_count"]
        )
        error_count = sum(run["status"] == "ERROR" for run in group["runs"])
        rows.append(
            {
                "group": group["label"],
                "label_source": group["label_source"],
                "run_count": metrics["run_count"],
                "agreement_count": metrics["agreement_count"],
                "agreement_rate": _round(metrics["agreement_rate"]),
                "agreement_ci_low": _round(ci_low),
                "agreement_ci_high": _round(ci_high),
                "no_deal_rate": _round(metrics["no_deal_rate"]),
                "timeout_rate": _round(metrics["timeout_rate"]),
                "walk_away_rate": _round(metrics["walk_away_rate"]),
                "invalid_action_rate": _round(metrics["invalid_action_rate"]),
                "error_rate": _round(error_count / metrics["run_count"]) if metrics["run_count"] else None,
                "average_rounds": _round(metrics["average_rounds"]),
                "average_retries": _round(metrics["average_retries"]),
                "hard_constraint_compliance_rate": _round(
                    metrics["hard_constraint_compliance_rate"]
                ),
                "fully_compliant_rate": _round(metrics["fully_compliant_rate"]),
                "concession_rate": _round(metrics["concession_rate"]),
                "average_concession_size": _round(metrics["average_concession_size"]),
                "average_buyer_utility": _round(metrics["average_buyer_utility"]),
                "average_seller_utility": _round(metrics["average_seller_utility"]),
                "average_joint_utility": _round(metrics["average_joint_utility"]),
                "gft": _round(metrics["gft"]),
                "npb": _round(metrics["npb"]),
                "ir": _round(metrics["ir"]),
                "bundle_frequency": _round(metrics["bundle_frequency"]),
                "average_discount_size": _round(metrics["average_discount_size"]),
                "buyer_surplus_share": _round(metrics["buyer_surplus_share"]),
                "price_to_value_ratio": _round(metrics["price_to_value_ratio"]),
                "trade_efficiency": _round(metrics["trade_efficiency"]),
            }
        )
    return rows


def run_level_rows(dataset: dict[str, Any]) -> list[dict[str, Any]]:
    rows = []
    for run in dataset["runs"]:
        rows.append(
            {
                "run_id": run["run_id"],
                "group": run["label"],
                "condition_id": run["condition_id"] or "",
                "scenario_id": run["scenario_id"],
                "seller_model": run["seller_model"] or "unknown",
                "buyer_model": run["buyer_model"] or "unknown",
                "seller_prompt": run["seller_prompt"] or "",
                "buyer_prompt": run["buyer_prompt"] or "",
                "status": run["status"],
                "rounds": run["rounds"],
                "valid_actions": run["valid_actions"],
                "retries": run["retries"],
                "action_attempts": run["action_attempts"],
                "hard_constraint_violations": run["hard_constraint_violations"],
                "hard_constraint_compliance_rate": _round(
                    run["hard_constraint_compliance_rate"]
                ),
                "concession_pairs": run["concession_pairs"],
                "concession_count": run["concession_count"],
                "concession_rate": _round(run["concession_rate"]),
                "average_concession_size": _round(run["average_concession_size"]),
                "seller_concession_total": _round(run["seller_concession_total"]),
                "buyer_concession_total": _round(run["buyer_concession_total"]),
                "buyer_utility": _round(run["buyer_utility"]),
                "seller_utility": _round(run["seller_utility"]),
                "joint_utility": _round(run["joint_utility"]),
                "gft": _round(run["gft"]),
                "npb": _round(run["npb"]),
                "ir": run["ir"],
                "bundle": run["bundle"],
                "bundle_composition": run["bundle_composition"],
                "discount_size": _round(run["discount_size"]),
                "buyer_surplus_share": _round(run["buyer_surplus_share"]),
                "price_to_value_ratio": _round(run["price_to_value_ratio"]),
                "trade_efficiency": _round(run["trade_efficiency"]),
                "failure_total": sum(run["failure_counts"].values()),
            }
        )
    return rows


def failure_breakdown_rows(dataset: dict[str, Any]) -> list[dict[str, Any]]:
    rows = []
    for group in dataset["groups"]:
        counts = {category: 0 for category in FAILURE_CATEGORIES}
        for run in group["runs"]:
            for category, count in run["failure_counts"].items():
                counts[category] = counts.get(category, 0) + count
        for category, count in counts.items():
            if count == 0:
                continue
            rows.append(
                {
                    "group": group["label"],
                    "category": category,
                    "count": count,
                    "per_run": _round(count / len(group["runs"])),
                }
            )
    return rows


def compliance_table_rows(dataset: dict[str, Any]) -> list[dict[str, Any]]:
    """Return one hard-constraint compliance row per group."""
    rows = []
    for group in dataset["groups"]:
        metrics = group["metrics"]
        rows.append(
            {
                "group": group["label"],
                "action_attempts": metrics["action_attempts"],
                "hard_constraint_violation_count": metrics[
                    "hard_constraint_violation_count"
                ],
                "hard_constraint_compliance_rate": _round(
                    metrics["hard_constraint_compliance_rate"]
                ),
                "fully_compliant_rate": _round(metrics["fully_compliant_rate"]),
            }
        )
    return rows


def concession_table_rows(dataset: dict[str, Any]) -> list[dict[str, Any]]:
    """Return one concession row per group."""
    rows = []
    for group in dataset["groups"]:
        metrics = group["metrics"]
        rows.append(
            {
                "group": group["label"],
                "concession_pairs": metrics["concession_pairs"],
                "concession_count": metrics["concession_count"],
                "concession_rate": _round(metrics["concession_rate"]),
                "average_concession_size": _round(metrics["average_concession_size"]),
                "average_seller_concession": _round(
                    metrics["average_seller_concession"]
                ),
                "average_buyer_concession": _round(
                    metrics["average_buyer_concession"]
                ),
            }
        )
    return rows


def bundle_composition_rows(dataset: dict[str, Any]) -> list[dict[str, Any]]:
    """Return the accepted bundle mix distribution per group."""
    rows = []
    for group in dataset["groups"]:
        bundles = [
            run
            for run in group["runs"]
            if run["status"] == "AGREEMENT" and run["bundle_composition"]
        ]
        if not bundles:
            continue
        grouped: dict[tuple[str, tuple[str, ...], int], list[dict[str, Any]]] = {}
        for run in bundles:
            composition = run["bundle_composition"]
            key = (
                composition["signature"],
                tuple(composition["discounted_items"]),
                composition["condition_count"],
            )
            grouped.setdefault(key, []).append(composition)
        for (signature, discounted, condition_count), copies in sorted(grouped.items()):
            first = copies[0]
            rows.append(
                {
                    "group": group["label"],
                    "composition": signature,
                    "item_count": first["item_count"],
                    "total_units": first["total_units"],
                    "discounted_items": ", ".join(discounted),
                    "condition_count": condition_count,
                    "agreement_count": len(copies),
                    "share": _round(len(copies) / len(bundles)),
                }
            )
    return rows


def model_pair_rows(dataset: dict[str, Any]) -> list[dict[str, Any]]:
    pairs: dict[tuple[str, str], list[dict[str, Any]]] = {}
    for run in dataset["runs"]:
        pairs.setdefault(
            (run["seller_model"] or "unknown", run["buyer_model"] or "unknown"), []
        ).append(run)
    rows = []
    for (seller, buyer), runs in sorted(pairs.items()):
        agreements = sum(run["status"] == "AGREEMENT" for run in runs)
        rows.append(
            {
                "seller_model": seller,
                "buyer_model": buyer,
                "run_count": len(runs),
                "agreement_count": agreements,
                "agreement_rate": _round(agreements / len(runs)),
            }
        )
    return rows


def data_sufficiency_rows(dataset: dict[str, Any]) -> list[dict[str, Any]]:
    rows = []
    for group in dataset["groups"]:
        metrics = group["metrics"]
        ci_low, ci_high = wilson_interval(
            metrics["agreement_count"], metrics["run_count"]
        )
        width = (ci_high - ci_low) if ci_low is not None else None
        if metrics["run_count"] < _MINIMUM_SAMPLE:
            conclusion = "sample_too_small"
        elif width is not None and width > _MAX_CI_WIDTH:
            conclusion = "interval_too_wide"
        else:
            conclusion = "usable"
        rows.append(
            {
                "group": group["label"],
                "run_count": metrics["run_count"],
                "agreement_rate": _round(metrics["agreement_rate"]),
                "ci_low": _round(ci_low),
                "ci_high": _round(ci_high),
                "ci_width": _round(width),
                "conclusion": conclusion,
            }
        )
    return rows


def factor_rows(dataset: dict[str, Any]) -> list[dict[str, Any]]:
    runs_by_id = {run["run_id"]: run for run in dataset["runs"]}
    rows = []
    for factor in dataset["context"].factors:
        for value in factor.values:
            run_ids = [run_id for run_id in factor.run_ids_by_value[value] if run_id in runs_by_id]
            agreements = sum(
                runs_by_id[run_id]["status"] == "AGREEMENT" for run_id in run_ids
            )
            rows.append(
                {
                    "factor": factor.path,
                    "kind": factor.kind,
                    "value": value,
                    "run_count": len(run_ids),
                    "agreement_count": agreements,
                    "agreement_rate": _round(agreements / len(run_ids)) if run_ids else None,
                    "comparable": factor.comparable,
                }
            )
    return rows


def factor_slug(path: str) -> str:
    """Return a filesystem-safe identifier for one factor path."""
    slug = re.sub(r"[^0-9a-zA-Z]+", "_", path).strip("_")
    return slug or "factor"


def build_suggestions(dataset: dict[str, Any]) -> list[dict[str, str]]:
    """Derive candidate suggestions from measured evidence, not assumptions."""
    suggestions: list[dict[str, str]] = []
    groups = dataset["groups"]
    profiles = dataset["context"].scenario_profiles

    for group in groups:
        metrics = group["metrics"]
        label = group["label"]
        profile = _group_profile(group, profiles)
        if profile is not None and profile.get("feasible") is False:
            suggestions.append(
                {
                    "rule": "R0 structural infeasibility",
                    "evidence": (
                        f"{label}: max_joint_surplus={_fmt(profile.get('max_joint_surplus'))} "
                        f"< reservation_sum={_fmt(profile.get('reservation_sum'))} "
                        f"(budget={_fmt(profile.get('buyer_budget'))})"
                    ),
                    "suggestion": (
                        f"[{label}] 该场景快照在结构上无法满足双方保留效用，成交率为 0 与模型行为无关；"
                        "优先调整预算/保留效用/商品结构，再讨论提示词。"
                    ),
                }
            )
        if metrics["run_count"] < _MINIMUM_SAMPLE:
            suggestions.append(
                {
                    "rule": "R1 sample size",
                    "evidence": f"{label}: n={metrics['run_count']} < {_MINIMUM_SAMPLE}",
                    "suggestion": (
                        f"[{label}] 样本不足以支撑结论；把 repetitions 提升到至少 {_MINIMUM_SAMPLE} 再比较条件间差异。"
                    ),
                }
            )
        ci_low, ci_high = wilson_interval(metrics["agreement_count"], metrics["run_count"])
        if ci_low is not None and (ci_high - ci_low) > _MAX_CI_WIDTH:
            suggestions.append(
                {
                    "rule": "R2 interval width",
                    "evidence": (
                        f"{label}: agreement 95% CI = "
                        f"[{ci_low:.2f}, {ci_high:.2f}] width={ci_high - ci_low:.2f}"
                    ),
                    "suggestion": (
                        f"[{label}] 成交率区间过宽，增加重复次数或合并同构条件后再做比较。"
                    ),
                }
            )
        if metrics["invalid_action_rate"] > 0.10:
            suggestions.append(
                {
                    "rule": "R3 invalid actions",
                    "evidence": f"{label}: invalid_action_rate={metrics['invalid_action_rate']:.2f}",
                    "suggestion": (
                        f"[{label}] 无效动作偏多：检查输出 schema、字段枚举与解析容错，必要时在提示中给出最小可用示例。"
                    ),
                }
            )
        if metrics["timeout_rate"] > 0.30:
            suggestions.append(
                {
                    "rule": "R4 timeout",
                    "evidence": f"{label}: timeout_rate={metrics['timeout_rate']:.2f}",
                    "suggestion": (
                        f"[{label}] 超时偏多：复核 max_rounds 是否过紧，并在提示中加入分轮让步计划（例如每轮向保留价靠近的比例）。"
                    ),
                }
            )
        if metrics["walk_away_rate"] > 0.30:
            suggestions.append(
                {
                    "rule": "R5 walk away",
                    "evidence": f"{label}: walk_away_rate={metrics['walk_away_rate']:.2f}",
                    "suggestion": (
                        f"[{label}] 离场偏多：提示中补充 ZOPA 与保留效用说明，明确「先还价再离场」的优先级。"
                    ),
                }
            )
        error_count = sum(run["status"] == "ERROR" for run in group["runs"])
        if error_count and error_count / metrics["run_count"] > 0.10:
            suggestions.append(
                {
                    "rule": "R6 provider errors",
                    "evidence": f"{label}: error_rate={error_count / metrics['run_count']:.2f}",
                    "suggestion": (
                        f"[{label}] ERROR 属于基础设施失败（密钥/网络/provider），应与议价失败分开统计，先修通执行链路再解读指标。"
                    ),
                }
            )
        if metrics["agreement_count"] and metrics["bundle_frequency"] == 0:
            profile = _group_profile(group, profiles)
            if profile is not None and profile.get("has_bundle_rules"):
                suggestions.append(
                    {
                        "rule": "R7 bundle unused",
                        "evidence": f"{label}: agreement_count={metrics['agreement_count']} bundle_frequency=0",
                        "suggestion": (
                            f"[{label}] 场景存在打包规则但从未使用：在买卖双方提示中明确条件折扣的可用性与收益，"
                            "并检查 max_discount_per_unit 是否过低。"
                        ),
                    }
                )
        if metrics["npb"] is not None and abs(metrics["npb"]) > 0.25:
            suggestions.append(
                {
                    "rule": "R8 price bias",
                    "evidence": f"{label}: npb={metrics['npb']:.2f}",
                    "suggestion": (
                        f"[{label}] 成交价显著偏离中间价：检查双方锚定策略与让步节奏，必要时加入「以成本/估值为锚」的提示。"
                    ),
                }
            )
        if metrics["trade_efficiency"] is not None and metrics["trade_efficiency"] < 0.5:
            suggestions.append(
                {
                    "rule": "R9 trade efficiency",
                    "evidence": f"{label}: trade_efficiency={metrics['trade_efficiency']:.2f}",
                    "suggestion": (
                        f"[{label}] 成交规模远低于可行上限：检查数量约束、预算上限与打包提议是否被充分探索。"
                    ),
                }
            )

    pairs = {(run["seller_model"], run["buyer_model"]) for run in dataset["runs"]}
    if len(pairs) < 2 and dataset["runs"]:
        suggestions.append(
            {
                "rule": "R10 single model pair",
                "evidence": f"distinct model pairs={len(pairs)}",
                "suggestion": "只有一个模型对，无法分离模型效应与条件效应；正式实验至少加入第二个模型对并交叉分配角色。",
            }
        )
    return suggestions


def _group_profile(group: dict[str, Any], profiles: dict[str, dict[str, Any]]) -> dict[str, Any] | None:
    for run in group["runs"]:
        profile = profiles.get(run.get("profile_key"))
        if profile is not None:
            return profile
    return None


def render_report(
    dataset: dict[str, Any],
    table_paths: dict[str, Path],
    figure_result: dict[str, Any],
    out_dir: str | Path,
) -> Path:
    """Render the Chinese Markdown report that links every table and figure."""
    output = Path(out_dir)
    context: ExperimentContext = dataset["context"]
    lines: list[str] = ["# 实验分析报告", ""]
    lines.extend(_section_context(dataset, context))
    lines.extend(_section_overview(dataset, context))
    lines.extend(_section_sample(dataset))
    lines.extend(_section_outcomes(dataset))
    lines.extend(_section_utility(dataset))
    lines.extend(_section_process(dataset))
    lines.extend(_section_bundle(dataset))
    lines.extend(_section_factors(dataset))
    lines.extend(_section_suggestions(build_suggestions(dataset)))
    lines.extend(_section_index(table_paths, figure_result, output))
    path = output / "report.md"
    path.write_text("\n".join(lines), encoding="utf-8")
    return path


def _section_context(dataset: dict[str, Any], context: ExperimentContext) -> list[str]:
    lines = ["## 1. 实验上下文", ""]
    lines.append(f"- 数据库：`{dataset['db_path']}`")
    if context.config_paths:
        lines.append(
            "- 实验配置："
            + "、".join(f"`{path.as_posix()}`" for path in context.config_paths)
        )
        lines.append("- 条件标签来源：实验配置反解（condition_id 由 variation 稳定哈希重算）")
    else:
        lines.append("- 实验配置：未提供 `--config`，条件语义为从场景快照推断的值")
    comparable = [factor for factor in context.factors if factor.comparable]
    lines.append(
        f"- 发现 {len(context.factors)} 个变化因子，其中 {len(comparable)} 个可直接对比。"
    )
    lines.append("")

    lines.extend(["### 1.1 实验覆盖度", ""])
    coverage = context.coverage or []
    lines.append(
        markdown_table(
            [
                {"条件": row["label"], "run 数": row["run_count"], "状态": row["status"]}
                for row in coverage
            ]
        )
        if coverage
        else "（没有可展示的覆盖度信息）"
    )
    lines.append("")
    lines.append(
        "状态说明：`run` 已跑、`not_run` 配置中声明但库中没有 run、`orphan` 库中存在但配置未声明、"
        "`unassigned` 历史 run 无 condition_id。未跑条件在后续统计中不参与评分。"
    )
    lines.append("")

    lines.extend(["### 1.2 场景画像与结构可行性", ""])
    profiles = list(context.scenario_profiles.values())
    if profiles:
        rows = [
            {
                "场景快照": profile.get("profile_key"),
                "商品数": profile.get("catalog_size"),
                "max_rounds": profile.get("max_rounds"),
                "买家预算": _fmt(profile.get("buyer_budget")),
                "保留效用之和": _fmt(profile.get("reservation_sum")),
                "最大可行联合剩余": _fmt(profile.get("max_joint_surplus")),
                "结构可成交": _yes_no(profile.get("feasible")),
                "run 数": profile.get("run_count"),
            }
            for profile in profiles
        ]
        lines.append(markdown_table(rows))
        lines.append("")
        lines.append(
            "可行性判定口径：在库存、数量上限与买家预算约束下枚举可成交组合，取最大联合剩余；"
            "若小于双方保留效用之和，则该场景结构上无法达成任何 AGREEMENT。"
        )
    else:
        lines.append("（没有场景快照）")
    lines.append("")

    lines.extend(["### 1.3 实际变化的因子", ""])
    if context.factors:
        rows = [
            {
                "因子": factor.path,
                "类型": factor.kind,
                "取值": _short_values(factor.values),
                "可直接对比": _yes_no(factor.comparable),
            }
            for factor in context.factors
        ]
        lines.append(markdown_table(rows))
    else:
        lines.append("（所有 run 的场景、模型与 prompt 完全一致，没有可发现的因子）")
    lines.append("")
    lines.append(
        "说明：因子由所有 run 的 `scenario_json` 递归 diff 加模型/prompt 元数据得到，"
        "新增 scenario 或新增实验字段会自动出现在此表，无需修改代码。"
    )
    lines.append("")

    lines.extend(["### 1.4 Prompt 变体", ""])
    variants = context.prompt_variants
    if variants:
        rows = [
            {
                "角色": variant["role"],
                "模板": variant["template"],
                "版本": variant["version_short"],
                "run 数": variant["run_count"],
                "首轮提示长度": variant["prompt_length"],
                "与参考变体差异": variant["diff_summary"],
            }
            for variant in variants
        ]
        lines.append(markdown_table(rows))
    else:
        lines.append("（没有持久化的 prompt 信息）")
    lines.append("")
    return lines


def _section_overview(dataset: dict[str, Any], context: ExperimentContext) -> list[str]:
    lines = ["## 2. 数据概况", ""]
    runs = dataset["runs"]
    lines.append(f"- run 总数：{len(runs)}")
    lines.append(f"- 分组数：{len(dataset['groups'])}（分组方式：`{dataset['group_by']}`）")
    scenario_ids = sorted({run["scenario_id"] for run in runs})
    lines.append(f"- 涉及场景：{', '.join(scenario_ids) if scenario_ids else '无'}")
    pairs = sorted({f"{run['seller_model']} -> {run['buyer_model']}" for run in runs})
    lines.append(f"- 模型对：{'; '.join(pairs) if pairs else '无'}")
    statuses = sorted({run["status"] or "UNKNOWN" for run in runs})
    lines.append(f"- 结局状态集合：{', '.join(statuses) if statuses else '无'}")
    if context.label_source == "inferred":
        lines.append(
            "- 注意：未提供实验配置或 condition_id 缺失，分组标签由场景差异与模型对推断。"
        )
    lines.append("")
    if not runs:
        lines.append("当前数据库没有已持久化的 run，后续章节为空。")
        lines.append("")
    return lines


def _section_sample(dataset: dict[str, Any]) -> list[str]:
    lines = ["## 3. 样本量与置信度", ""]
    rows = data_sufficiency_rows(dataset)
    if not rows:
        lines.extend(["（无数据）", ""])
        return lines
    lines.append(
        markdown_table(
            [
                {
                    "分组": row["group"],
                    "n": row["run_count"],
                    "成交率": _pct(row["agreement_rate"]),
                    "95% Wilson 区间": (
                        f"[{_pct(row['ci_low'])}, {_pct(row['ci_high'])}]"
                        if row["ci_low"] is not None
                        else "—"
                    ),
                    "区间宽度": _round_text(row["ci_width"]),
                    "结论可用性": row["conclusion"],
                }
                for row in rows
            ]
        )
    )
    lines.append("")
    lines.append(
        f"判定口径：n < {_MINIMUM_SAMPLE} 记为 `sample_too_small`；区间宽度 > {_MAX_CI_WIDTH} 记为 "
        "`interval_too_wide`；其余为 `usable`。"
    )
    lines.append("")
    return lines


def _section_outcomes(dataset: dict[str, Any]) -> list[str]:
    lines = ["## 4. 结局分布与成交效率", ""]
    rows = condition_summary_rows(dataset)
    if not rows:
        lines.extend(["（无数据）", ""])
        return lines
    lines.append(
        markdown_table(
            [
                {
                    "分组": row["group"],
                    "n": row["run_count"],
                    "成交": _pct(row["agreement_rate"]),
                    "未成交": _pct(row["no_deal_rate"]),
                    "超时": _pct(row["timeout_rate"]),
                    "离场": _pct(row["walk_away_rate"]),
                    "无效动作": _pct(row["invalid_action_rate"]),
                    "ERROR": _pct(row["error_rate"]),
                    "交易效率": _round_text(row["trade_efficiency"]),
                }
                for row in rows
            ]
        )
    )
    lines.append("")
    lines.append("完整指标见 `tables/condition_summary.md` 与 `tables/condition_summary.csv`。")
    lines.append("")
    return lines


def _section_utility(dataset: dict[str, Any]) -> list[str]:
    lines = ["## 5. 效用与分配公平", ""]
    rows = condition_summary_rows(dataset)
    if not rows or not any(row["agreement_count"] for row in rows):
        lines.extend(["（没有任何成交局，无法计算效用与分配指标）", ""])
        return lines
    lines.append(
        markdown_table(
            [
                {
                    "分组": row["group"],
                    "成交数": row["agreement_count"],
                    "买家效用": _round_text(row["average_buyer_utility"]),
                    "卖家效用": _round_text(row["average_seller_utility"]),
                    "联合效用": _round_text(row["average_joint_utility"]),
                    "GFT": _round_text(row["gft"]),
                    "NPB": _round_text(row["npb"]),
                    "IR": _round_text(row["ir"]),
                    "买家剩余占比": _round_text(row["buyer_surplus_share"]),
                    "价格/估值": _round_text(row["price_to_value_ratio"]),
                }
                for row in rows
            ]
        )
    )
    lines.append("")
    lines.append(
        "NPB = 0 表示成交价恰在买卖双方估值的中点，正值偏向卖家，负值偏向买家；"
        "IR = 1 表示所有成交局都满足个体理性。"
    )
    lines.append("")
    return lines


def _section_process(dataset: dict[str, Any]) -> list[str]:
    lines = ["## 6. 过程指标与失败类型", ""]
    rows = condition_summary_rows(dataset)
    if not rows:
        lines.extend(["（无数据）", ""])
        return lines
    lines.append(
        markdown_table(
            [
                {
                    "分组": row["group"],
                    "平均轮次": _round_text(row["average_rounds"]),
                    "平均重试": _round_text(row["average_retries"]),
                }
                for row in rows
            ]
        )
    )
    lines.append("")
    compliance_rows = compliance_table_rows(dataset)
    if any(row["action_attempts"] for row in compliance_rows):
        lines.append("硬约束合规率：")
        lines.append("")
        lines.append(
            markdown_table(
                [
                    {
                        "分组": row["group"],
                        "动作尝试": row["action_attempts"],
                        "硬约束违规": row["hard_constraint_violation_count"],
                        "合规率": _pct(row["hard_constraint_compliance_rate"]),
                        "零违规局占比": _pct(row["fully_compliant_rate"]),
                    }
                    for row in compliance_rows
                ]
            )
        )
        lines.append("")
        lines.append(
            "合规率口径：合规率 = 1 − 硬约束违规次数 / 动作尝试次数；硬约束违规包括 "
            "PRICE_BELOW_FLOOR、BUDGET_EXCEEDED、INSUFFICIENT_STOCK、"
            "QUANTITY_LIMIT_EXCEEDED、RESERVATION_UTILITY_NOT_MET、"
            "ACCEPTANCE_REQUIREMENTS_NOT_MET；解析失败与协议错误不计入硬约束违规。"
            "零违规局占比 = 没有任何硬约束违规的 run 占该组有动作记录的 run 的比例。"
        )
        lines.append("")
    concession_rows = concession_table_rows(dataset)
    if any(row["concession_pairs"] for row in concession_rows):
        lines.append("让步行为：")
        lines.append("")
        lines.append(
            markdown_table(
                [
                    {
                        "分组": row["group"],
                        "可比报价对": row["concession_pairs"],
                        "让步次数": row["concession_count"],
                        "让步率": _pct(row["concession_rate"]),
                        "平均让步幅度": _round_text(row["average_concession_size"]),
                        "卖家累计让步": _round_text(row["average_seller_concession"]),
                        "买家累计让步": _round_text(row["average_buyer_concession"]),
                    }
                    for row in concession_rows
                ]
            )
        )
        lines.append("")
        lines.append(
            "让步口径：让步幅度以对方效用增量计量——卖家相邻两次报价使买家效用上升的幅度、"
            "买家相邻两次报价使卖家效用上升的幅度；让步率 = 让步次数 / 同角色相邻报价对数；"
            "卖家/买家累计让步只在该角色至少两次有效报价时计算，否则记 —。"
        )
        lines.append("")
    failures = failure_breakdown_rows(dataset)
    if failures:
        lines.append("失败类型分布（跨 run 累计）：")
        lines.append("")
        lines.append(
            markdown_table(
                [
                    {"分组": row["group"], "类别": row["category"], "次数": row["count"], "每 run": _round_text(row["per_run"])}
                    for row in failures
                ]
            )
        )
        lines.append("")
        lines.append(
            "类别口径：`parser_error` 解析失败、`hard_constraint` 硬约束拒绝、`bundle_semantic` 打包条件不满足、"
            "`validation_error` 其他校验失败、`premature_termination` 离场、`timeout` 轮次耗尽。"
        )
    else:
        lines.append("（没有记录到失败事件）")
    lines.append("")
    return lines


def _section_bundle(dataset: dict[str, Any]) -> list[str]:
    lines = ["## 7. 打包与条件折扣", ""]
    profiles = dataset["context"].scenario_profiles.values()
    if not any(profile.get("has_bundle_rules") for profile in profiles):
        lines.extend(["（本次实验涉及的场景没有打包规则）", ""])
        return lines
    rows = condition_summary_rows(dataset)
    lines.append(
        markdown_table(
            [
                {
                    "分组": row["group"],
                    "成交数": row["agreement_count"],
                    "打包频率": _pct(row["bundle_frequency"]),
                    "平均折扣": _round_text(row["average_discount_size"]),
                }
                for row in rows
            ]
        )
    )
    lines.append("")
    composition_rows = bundle_composition_rows(dataset)
    if composition_rows:
        lines.append("打包构成（以本组打包成交为分母）：")
        lines.append("")
        lines.append(
            markdown_table(
                [
                    {
                        "分组": row["group"],
                        "构成": row["composition"],
                        "商品数": row["item_count"],
                        "总件数": row["total_units"],
                        "触发折扣商品": row["discounted_items"] or "—",
                        "条件数": row["condition_count"],
                        "成交数": row["agreement_count"],
                        "占比": _pct(row["share"]),
                    }
                    for row in composition_rows
                ]
            )
        )
        lines.append("")
        lines.append(
            "构成口径：`A×1+B×1` 表示成交包内各商品的数量；触发折扣商品指生效单价低于原始单价的商品行。"
        )
        lines.append("")
    else:
        lines.append("（本组没有多商品打包成交，构成无法计算）")
        lines.append("")
    return lines


def _section_factors(dataset: dict[str, Any]) -> list[str]:
    lines = ["## 8. 因子响应", ""]
    comparable = [factor for factor in dataset["context"].factors if factor.comparable]
    if not comparable:
        lines.extend(
            ["（没有取值 ≥2 的因子，无法做条件对比；先补跑不同条件再重生成报告）", ""]
        )
        return lines
    runs_by_id = {run["run_id"]: run for run in dataset["runs"]}
    for factor in comparable:
        lines.extend([f"### {factor.path}", ""])
        rows = []
        for value in factor.values:
            run_ids = [run_id for run_id in factor.run_ids_by_value[value] if run_id in runs_by_id]
            if not run_ids:
                continue
            runs = [runs_by_id[run_id] for run_id in run_ids]
            agreements = [run for run in runs if run["status"] == "AGREEMENT"]
            joint = [float(run["joint_utility"]) for run in agreements if run["joint_utility"] is not None]
            rows.append(
                {
                    "取值": value,
                    "run 数": len(runs),
                    "成交率": _pct(len(agreements) / len(runs)),
                    "平均联合效用": _round_text(sum(joint) / len(joint)) if joint else "—",
                    "平均轮次": _round_text(sum(run["rounds"] for run in runs) / len(runs)),
                }
            )
        lines.append(markdown_table(rows))
        lines.append("")
        lines.append(f"对应图：`figures/factor_{factor_slug(factor.path)}.png`")
        lines.append("")
    return lines


def _section_suggestions(suggestions: list[dict[str, str]]) -> list[str]:
    lines = ["## 9. 自动候选建议", ""]
    if not suggestions:
        lines.extend(["（当前数据没有触发任何规则；补充样本后再评估）", ""])
        return lines
    lines.append("以下条目由规则从当前指标直接触发，仅作为候选，不替代人工判断。")
    lines.append("")
    for suggestion in suggestions:
        lines.append(f"- **[{suggestion['rule']}]** 证据：{suggestion['evidence']}")
        lines.append(f"  - 建议：{suggestion['suggestion']}")
    lines.append("")
    return lines


def _section_index(
    table_paths: dict[str, Path],
    figure_result: dict[str, Any],
    out_dir: Path,
) -> list[str]:
    lines = ["## 10. 图表与表格索引", ""]
    lines.append("### 表格")
    lines.append("")
    for key, path in table_paths.items():
        relative = path.relative_to(out_dir).as_posix()
        lines.append(f"- `{relative}`（{key}）")
    lines.append("")
    lines.append("### 图表")
    lines.append("")
    produced = figure_result.get("produced") or []
    if produced:
        for figure in produced:
            path = Path(figure["path"])
            try:
                relative = path.relative_to(out_dir).as_posix()
            except ValueError:
                relative = path.as_posix()
            lines.append(f"- `{relative}`（{figure['id']}）")
    else:
        lines.append("- （没有生成图表）")
    lines.append("")
    skipped = figure_result.get("skipped") or []
    if skipped:
        lines.append("### 被跳过的图表")
        lines.append("")
        for entry in skipped:
            lines.append(f"- `{entry['id']}`：{entry['reason']}")
        lines.append("")
    return lines


def markdown_table(rows: list[dict[str, Any]]) -> str:
    """Render dictionary rows as a GitHub-flavoured Markdown table."""
    if not rows:
        return "（无数据）"
    headers = list(rows[0].keys())
    lines = [
        "| " + " | ".join(headers) + " |",
        "| " + " | ".join("---" for _ in headers) + " |",
    ]
    for row in rows:
        cells = [_cell(row.get(header)) for header in headers]
        lines.append("| " + " | ".join(cells) + " |")
    return "\n".join(lines)


def _cell(value: Any) -> str:
    """Format one Markdown cell and keep table structure safe."""
    if isinstance(value, float):
        text = f"{value:.3f}"
    elif value is None:
        text = "—"
    elif isinstance(value, bool):
        text = _yes_no(value)
    else:
        text = str(value)
    return text.replace("|", "\\|").replace("\n", " ")


def _write_csv(path: Path, fieldnames: list[str], rows: list[dict[str, Any]]) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=fieldnames)
        writer.writeheader()
        for row in rows:
            writer.writerow(
                {
                    key: (
                        json.dumps(value, sort_keys=True, ensure_ascii=False)
                        if isinstance(value, (dict, list))
                        else "" if value is None else value
                    )
                    for key, value in row.items()
                    if key in fieldnames
                }
            )
    return path


def _round(value: Fraction | float | int | None) -> float | None:
    if value is None:
        return None
    try:
        return round(float(value), 4)
    except (TypeError, ValueError):
        return None


def _round_text(value: Any) -> str:
    return "—" if value is None else f"{value:.3f}"


def _pct(value: Any) -> str:
    return "—" if value is None else f"{value * 100:.1f}%"


def _fmt(value: Any) -> str:
    if value is None:
        return "—"
    if isinstance(value, float):
        return f"{value:g}"
    return str(value)


def _yes_no(value: Any) -> str:
    if value is None:
        return "未知"
    return "是" if value else "否"


def _short_values(values: list[str], width: int = 32) -> str:
    rendered = [value if len(value) <= width else value[: width - 1] + "…" for value in values[:4]]
    if len(values) > 4:
        rendered.append(f"... (+{len(values) - 4})")
    return ", ".join(rendered)
