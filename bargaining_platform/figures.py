"""Render report figures from whatever the current experiment actually contains.

Every figure declares a ``requires`` predicate. The renderer walks the registry,
draws the figures whose data exists, and records an explicit skip reason for the
rest, so adding a new scenario or factor never requires editing this module's
figure list.
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Callable

import matplotlib

matplotlib.use("Agg")

from matplotlib.figure import Figure  # noqa: E402

from .reporting import factor_slug, normal_ci, wilson_interval  # noqa: E402


STATUS_ORDER = ("AGREEMENT", "NO_DEAL", "MAX_ROUNDS", "INVALID_ACTION", "ERROR", "UNKNOWN")
STATUS_COLORS = {
    "AGREEMENT": "#2f7d4f",
    "NO_DEAL": "#b06a2c",
    "MAX_ROUNDS": "#4a6fa5",
    "INVALID_ACTION": "#8a5aa8",
    "ERROR": "#a83b3b",
    "UNKNOWN": "#8a8a8a",
}


@dataclass
class FigureSpec:
    """One figure whose availability is decided by the dataset itself."""

    id: str
    requires: Callable[[dict[str, Any]], bool]
    reason: Callable[[dict[str, Any]], str]
    draw: Callable[[dict[str, Any], Any], None]


def render_figures(dataset: dict[str, Any], out_dir: str | Path) -> dict[str, Any]:
    """Draw every available figure and explain every skipped one."""
    output = Path(out_dir)
    output.mkdir(parents=True, exist_ok=True)
    produced: list[dict[str, str]] = []
    skipped: list[dict[str, str]] = []
    for spec in figure_specs(dataset):
        if not dataset["runs"]:
            skipped.append({"id": spec.id, "reason": "no persisted runs"})
            continue
        if not spec.requires(dataset):
            skipped.append({"id": spec.id, "reason": spec.reason(dataset)})
            continue
        figure = Figure(figsize=(7, 4), dpi=150)
        axes = figure.add_subplot(111)
        spec.draw(dataset, axes)
        figure.tight_layout()
        path = output / f"{spec.id}.png"
        figure.savefig(path, bbox_inches="tight")
        figure.clear()
        produced.append({"id": spec.id, "path": str(path)})
    return {"produced": produced, "skipped": skipped}


def figure_specs(dataset: dict[str, Any]) -> list[FigureSpec]:
    """Return baseline specs plus one response chart per comparable factor."""
    specs = [
        FigureSpec(
            "outcome_mix",
            requires=lambda data: bool(data["runs"]),
            reason=lambda data: "no persisted runs",
            draw=_draw_outcome_mix,
        ),
        FigureSpec(
            "agreement_ci",
            requires=lambda data: bool(data["runs"]),
            reason=lambda data: "no persisted runs",
            draw=_draw_agreement_ci,
        ),
        FigureSpec(
            "utility",
            requires=lambda data: any(group["metrics"]["agreement_count"] for group in data["groups"]),
            reason=lambda data: "no agreement runs, utility and efficiency are undefined",
            draw=_draw_utility,
        ),
        FigureSpec(
            "npb",
            requires=lambda data: any(run["npb"] is not None for run in data["runs"]),
            reason=lambda data: "no agreement run exposes a normalized price bias",
            draw=_draw_npb,
        ),
        FigureSpec(
            "rounds",
            requires=lambda data: bool(data["runs"]),
            reason=lambda data: "no persisted runs",
            draw=_draw_rounds,
        ),
        FigureSpec(
            "failures",
            requires=lambda data: any(run["failure_counts"] for run in data["runs"]),
            reason=lambda data: "no recorded validation or termination failures",
            draw=_draw_failures,
        ),
        FigureSpec(
            "round_trace",
            requires=lambda data: any(
                run["status"] == "AGREEMENT" and len(run["price_path"]) >= 2
                for run in data["runs"]
            ),
            reason=lambda data: "no run has at least two proposals to trace",
            draw=_draw_round_trace,
        ),
        FigureSpec(
            "model_pairs",
            requires=lambda data: _distinct_pairs(data) >= 2,
            reason=lambda data: "only one seller/buyer model pair is present",
            draw=_draw_model_pairs,
        ),
        FigureSpec(
            "bundle",
            requires=lambda data: bool(_bundle_profiles(data))
            and any(group["metrics"]["agreement_count"] for group in data["groups"]),
            reason=lambda data: "no scenario with bundle rules and agreement runs",
            draw=_draw_bundle,
        ),
        FigureSpec(
            "feasibility",
            requires=lambda data: any(
                profile.get("feasible") is False for profile in data["context"].scenario_profiles.values()
            ),
            reason=lambda data: "every scenario snapshot is structurally tradeable",
            draw=_draw_feasibility,
        ),
    ]
    for factor in dataset["context"].factors:
        if not factor.comparable:
            continue
        specs.append(
            FigureSpec(
                f"factor_{factor_slug(factor.path)}",
                requires=lambda data, factor=factor: factor.comparable,
                reason=lambda data, factor=factor: (
                    f"factor {factor.path} is structural or has fewer than two usable values"
                ),
                draw=lambda data, axes, factor=factor: _draw_factor(data, factor, axes),
            )
        )
    return specs


def _draw_outcome_mix(dataset: dict[str, Any], axes: Any) -> None:
    groups = dataset["groups"]
    positions = list(range(len(groups)))
    bottoms = [0.0] * len(groups)
    for status in STATUS_ORDER:
        shares = []
        for group in groups:
            total = len(group["runs"])
            count = sum((run["status"] or "UNKNOWN") == status for run in group["runs"])
            shares.append(count / total if total else 0.0)
        if not any(shares):
            continue
        axes.bar(positions, shares, bottom=bottoms, label=status, color=STATUS_COLORS[status])
        bottoms = [bottom + share for bottom, share in zip(bottoms, shares)]
    axes.set_xticks(positions)
    axes.set_xticklabels(
        [f"{_short(group['label'])}\n(n={len(group['runs'])})" for group in groups],
        rotation=15,
        ha="right",
        fontsize=7,
    )
    axes.set_ylabel("Share of runs")
    axes.set_ylim(0, 1)
    axes.set_title("Outcome mix by group")
    axes.legend(fontsize=7, loc="upper right", frameon=False)


def _draw_agreement_ci(dataset: dict[str, Any], axes: Any) -> None:
    groups = dataset["groups"]
    positions = list(range(len(groups)))
    rates = []
    errors = []
    for group in groups:
        metrics = group["metrics"]
        low, high = wilson_interval(metrics["agreement_count"], metrics["run_count"])
        rate = metrics["agreement_rate"] or 0.0
        rates.append(rate)
        errors.append([rate - (low or 0.0), (high or 0.0) - rate])
    axes.bar(positions, rates, color=STATUS_COLORS["AGREEMENT"], width=0.55)
    axes.errorbar(
        positions,
        rates,
        yerr=[[error[0] for error in errors], [error[1] for error in errors]],
        fmt="none",
        ecolor="#333333",
        capsize=4,
    )
    for position, group, rate in zip(positions, groups, rates):
        axes.text(
            position,
            min(rate + 0.05, 1.02),
            f"{rate:.0%}\nn={group['metrics']['run_count']}",
            ha="center",
            fontsize=7,
        )
    axes.set_xticks(positions)
    axes.set_xticklabels(
        [_short(group["label"]) for group in groups], rotation=15, ha="right", fontsize=7
    )
    axes.set_ylim(0, 1.12)
    axes.set_ylabel("Agreement rate")
    axes.set_title("Agreement rate with 95% Wilson interval")


def _draw_utility(dataset: dict[str, Any], axes: Any) -> None:
    groups = [group for group in dataset["groups"] if group["metrics"]["agreement_count"]]
    positions = list(range(len(groups)))
    width = 0.25
    for offset, key, label, color in (
        (-width, "average_buyer_utility", "Buyer utility", "#3b6ea5"),
        (0.0, "average_seller_utility", "Seller utility", "#b06a2c"),
        (width, "average_joint_utility", "Joint utility", "#2f7d4f"),
    ):
        values = [group["metrics"][key] or 0.0 for group in groups]
        axes.bar([position + offset for position in positions], values, width, label=label, color=color)
    axes.set_xticks(positions)
    axes.set_xticklabels(
        [_short(group["label"]) for group in groups], rotation=15, ha="right", fontsize=7
    )
    axes.set_ylabel("Mean utility (agreements)")
    axes.set_title("Utility split and trade efficiency")
    efficiency_axes = axes.twinx()
    efficiency = [group["metrics"]["trade_efficiency"] or 0.0 for group in groups]
    efficiency_axes.plot(
        positions, efficiency, color="#333333", marker="o", linewidth=1, label="Trade efficiency"
    )
    efficiency_axes.set_ylim(0, 1.05)
    efficiency_axes.set_ylabel("Trade efficiency")
    handles, labels = axes.get_legend_handles_labels()
    handles2, labels2 = efficiency_axes.get_legend_handles_labels()
    axes.legend(handles + handles2, labels + labels2, fontsize=7, frameon=False)


def _draw_npb(dataset: dict[str, Any], axes: Any) -> None:
    groups = [
        group
        for group in dataset["groups"]
        if any(run["npb"] is not None for run in group["runs"])
    ]
    for position, group in enumerate(groups):
        values = [float(run["npb"]) for run in group["runs"] if run["npb"] is not None]
        offsets = [_jitter(index) for index in range(len(values))]
        axes.scatter(
            [position + offset for offset in offsets],
            values,
            s=28,
            color=STATUS_COLORS["AGREEMENT"],
            alpha=0.8,
        )
        if len(values) >= 2:
            mean = sum(values) / len(values)
            interval = normal_ci(values)
            axes.plot([position - 0.2, position + 0.2], [mean, mean], color="#333333")
            if interval is not None:
                errors = [[mean - interval[0]], [interval[1] - mean]]
                axes.errorbar([position], [mean], yerr=errors, fmt="none", ecolor="#333333", capsize=5)
    axes.axhline(0, color="#666666", linewidth=1, linestyle="--")
    axes.set_xticks(range(len(groups)))
    axes.set_xticklabels(
        [_short(group["label"]) for group in groups], rotation=15, ha="right", fontsize=7
    )
    axes.set_ylabel("Normalized price bias (0 = midpoint)")
    axes.set_title("Where agreements land between buyer and seller")


def _draw_rounds(dataset: dict[str, Any], axes: Any) -> None:
    groups = dataset["groups"]
    positions = list(range(len(groups)))
    width = 0.38
    rounds = [group["metrics"]["average_rounds"] for group in groups]
    retries = [group["metrics"]["average_retries"] for group in groups]
    axes.bar([position - width / 2 for position in positions], rounds, width, label="Mean rounds", color="#4a6fa5")
    axes.bar([position + width / 2 for position in positions], retries, width, label="Mean retries", color="#a83b3b")
    axes.set_xticks(positions)
    axes.set_xticklabels(
        [_short(group["label"]) for group in groups], rotation=15, ha="right", fontsize=7
    )
    axes.set_ylabel("Count per run")
    axes.set_title("Rounds and invalid-output retries")
    axes.legend(fontsize=7, frameon=False)


def _draw_failures(dataset: dict[str, Any], axes: Any) -> None:
    groups = dataset["groups"]
    categories = sorted(
        {
            category
            for group in groups
            for run in group["runs"]
            for category in run["failure_counts"]
        }
    )
    positions = list(range(len(groups)))
    bottoms = [0] * len(groups)
    for category in categories:
        counts = []
        for group in groups:
            counts.append(sum(run["failure_counts"].get(category, 0) for run in group["runs"]))
        axes.bar(positions, counts, bottom=bottoms, label=category)
        bottoms = [bottom + count for bottom, count in zip(bottoms, counts)]
    axes.set_xticks(positions)
    axes.set_xticklabels(
        [_short(group["label"]) for group in groups], rotation=15, ha="right", fontsize=7
    )
    axes.set_ylabel("Failures (all runs)")
    axes.set_title("Failure categories by group")
    axes.legend(fontsize=7, frameon=False)


def _draw_round_trace(dataset: dict[str, Any], axes: Any) -> None:
    for group in dataset["groups"]:
        candidates = [
            run for run in group["runs"]
            if run["status"] == "AGREEMENT" and len(run["price_path"]) >= 2
        ]
        if not candidates:
            continue
        run = max(candidates, key=lambda item: (len(item["price_path"]), item["rounds"]))
        points = [point for point in run["price_path"] if point["total_payment"] is not None]
        axes.plot(
            range(1, len(points) + 1),
            [point["total_payment"] for point in points],
            marker="o",
            markersize=3,
            linewidth=1.2,
            label=_short(group["label"]),
        )
    axes.set_xlabel("Proposal index")
    axes.set_ylabel("Effective total payment")
    axes.set_title("Longest agreement path per group")
    axes.legend(fontsize=6, frameon=False)


def _draw_model_pairs(dataset: dict[str, Any], axes: Any) -> None:
    sellers, buyers, entries, rates = _model_pairs(dataset)
    image = axes.imshow(rates, cmap="Blues", vmin=0, vmax=1)
    for row in range(len(sellers)):
        for column in range(len(buyers)):
            entry = entries[row][column]
            if entry["runs"] == 0:
                text = "n/a"
            else:
                text = f"{entry['rate']:.0%}\nn={entry['runs']}"
            axes.text(column, row, text, ha="center", va="center", fontsize=7)
    axes.set_xticks(range(len(buyers)))
    axes.set_xticklabels([_short(buyer, 14) for buyer in buyers], rotation=20, ha="right", fontsize=7)
    axes.set_yticks(range(len(sellers)))
    axes.set_yticklabels([_short(seller, 16) for seller in sellers], fontsize=7)
    axes.set_xlabel("Buyer model")
    axes.set_ylabel("Seller model")
    axes.set_title("Agreement rate by model pair")
    axes.figure.colorbar(image, ax=axes, fraction=0.04)


def _draw_bundle(dataset: dict[str, Any], axes: Any) -> None:
    groups = [group for group in dataset["groups"] if group["metrics"]["agreement_count"]]
    positions = list(range(len(groups)))
    frequencies = [group["metrics"]["bundle_frequency"] or 0.0 for group in groups]
    axes.bar(positions, frequencies, color="#2f7d4f", width=0.55)
    for position, group in zip(positions, groups):
        discount = group["metrics"]["average_discount_size"]
        axes.text(
            position,
            min(frequencies[position] + 0.04, 1.02),
            "discount " + ("—" if discount is None else f"{discount:.1f}"),
            ha="center",
            fontsize=7,
        )
    axes.set_xticks(positions)
    axes.set_xticklabels(
        [_short(group["label"]) for group in groups], rotation=15, ha="right", fontsize=7
    )
    axes.set_ylim(0, 1.12)
    axes.set_ylabel("Share of agreements using bundles")
    axes.set_title("Bundle usage and mean discount")


def _draw_feasibility(dataset: dict[str, Any], axes: Any) -> None:
    profiles = [
        profile
        for profile in dataset["context"].scenario_profiles.values()
        if profile.get("max_joint_surplus") is not None
    ]
    positions = list(range(len(profiles)))
    width = 0.38
    surplus = [profile["max_joint_surplus"] or 0.0 for profile in profiles]
    reservations = [profile["reservation_sum"] or 0.0 for profile in profiles]
    axes.bar([position - width / 2 for position in positions], surplus, width, label="Max joint surplus", color="#4a6fa5")
    axes.bar([position + width / 2 for position in positions], reservations, width, label="Reservation sum", color="#b06a2c")
    for position, profile in zip(positions, profiles):
        axes.text(
            position,
            max(surplus[position], reservations[position]),
            "infeasible" if profile.get("feasible") is False else "feasible",
            ha="center",
            va="bottom",
            fontsize=7,
        )
    axes.set_xticks(positions)
    axes.set_xticklabels(
        [_short(str(profile.get("profile_key")), 22) for profile in profiles],
        rotation=15,
        ha="right",
        fontsize=7,
    )
    axes.set_ylabel("Utility units")
    axes.set_title("Structural feasibility of each scenario snapshot")
    axes.legend(fontsize=7, frameon=False)


def _draw_factor(dataset: dict[str, Any], factor: Any, axes: Any) -> None:
    runs_by_id = {run["run_id"]: run for run in dataset["runs"]}
    values = []
    rates = []
    counts = []
    joint = []
    for value in factor.values:
        runs = [
            runs_by_id[run_id]
            for run_id in factor.run_ids_by_value[value]
            if run_id in runs_by_id
        ]
        if not runs:
            continue
        agreements = [run for run in runs if run["status"] == "AGREEMENT"]
        values.append(value)
        counts.append(len(runs))
        rates.append(len(agreements) / len(runs))
        utilities = [float(run["joint_utility"]) for run in agreements if run["joint_utility"] is not None]
        joint.append(sum(utilities) / len(utilities) if utilities else 0.0)
    positions = list(range(len(values)))
    axes.bar(positions, rates, color=STATUS_COLORS["AGREEMENT"], width=0.55)
    for position, rate, count in zip(positions, rates, counts):
        axes.text(position, min(rate + 0.04, 1.02), f"{rate:.0%}\nn={count}", ha="center", fontsize=7)
    axes.set_xticks(positions)
    axes.set_xticklabels([_short(value, 18) for value in values], rotation=15, ha="right", fontsize=7)
    axes.set_ylim(0, 1.12)
    axes.set_ylabel("Agreement rate")
    axes.set_title(f"Factor response: {factor.path}")
    utility_axes = axes.twinx()
    utility_axes.plot(positions, joint, color="#b06a2c", marker="o", linewidth=1, label="Mean joint utility")
    utility_axes.set_ylabel("Mean joint utility")
    utility_axes.legend(fontsize=7, frameon=False, loc="lower right")


def _model_pairs(
    dataset: dict[str, Any],
) -> tuple[list[str], list[str], list[list[dict[str, float]]], list[list[float]]]:
    sellers = sorted({run["seller_model"] or "unknown" for run in dataset["runs"]})
    buyers = sorted({run["buyer_model"] or "unknown" for run in dataset["runs"]})
    entries = []
    rates = []
    for seller in sellers:
        entry_row = []
        rate_row = []
        for buyer in buyers:
            runs = [
                run for run in dataset["runs"]
                if (run["seller_model"] or "unknown") == seller
                and (run["buyer_model"] or "unknown") == buyer
            ]
            agreements = sum(run["status"] == "AGREEMENT" for run in runs)
            rate = agreements / len(runs) if runs else 0.0
            entry_row.append({"runs": len(runs), "rate": rate})
            rate_row.append(rate)
        entries.append(entry_row)
        rates.append(rate_row)
    return sellers, buyers, entries, rates


def _distinct_pairs(dataset: dict[str, Any]) -> int:
    return len(
        {
            (run["seller_model"] or "unknown", run["buyer_model"] or "unknown")
            for run in dataset["runs"]
        }
    )


def _bundle_profiles(dataset: dict[str, Any]) -> list[dict[str, Any]]:
    return [
        profile
        for profile in dataset["context"].scenario_profiles.values()
        if profile.get("has_bundle_rules")
    ]


def _jitter(index: int) -> float:
    return math.sin(index * 2.4) * 0.08


def _short(value: str, width: int = 26) -> str:
    text = str(value)
    return text if len(text) <= width else text[: width - 1] + "…"
