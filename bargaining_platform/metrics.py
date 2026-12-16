"""Calculate aggregate experiment metrics from persisted SQLite runs."""

from __future__ import annotations

import json
import sqlite3
from contextlib import closing
from decimal import Decimal
from fractions import Fraction
from itertools import product
from pathlib import Path
from typing import Any

from .models import GameState, Proposal, ValidationResult, json_safe
from .storage import DEFAULT_DB_PATH, _create_schema, _restore_action_numbers, load_run_from_sqlite
from .validator import calculate_effective_totals


_PARSER_ERRORS = {"MALFORMED_JSON", "SCHEMA_VIOLATION"}
_HARD_CONSTRAINT_ERRORS = {
    "PRICE_BELOW_FLOOR",
    "BUDGET_EXCEEDED",
    "ACCEPTANCE_REQUIREMENTS_NOT_MET",
    "INSUFFICIENT_STOCK",
    "QUANTITY_LIMIT_EXCEEDED",
    "RESERVATION_UTILITY_NOT_MET",
}
_BUNDLE_ERRORS = {"CONDITION_NOT_SATISFIED", "DISCOUNT_EXCEEDS_CAP"}
_MAX_PROFILE_COMBINATIONS = 200_000


def calculate_metrics(
    db_path: str | Path | None = DEFAULT_DB_PATH,
    condition_id: str | None = None,
    run_id: str | None = None,
) -> dict[str, dict[str, float | int | None]]:
    """Return aggregate metrics grouped by condition, using SQLite records only."""
    grouped: dict[str, list[dict[str, Any]]] = {}
    for metrics in collect_run_metrics(db_path, condition_id=condition_id, run_id=run_id):
        grouped.setdefault(metrics["condition_id"] or "unassigned", []).append(metrics)
    return {key: aggregate_run_metrics(runs) for key, runs in sorted(grouped.items())}


def collect_run_metrics(
    db_path: str | Path | None = DEFAULT_DB_PATH,
    condition_id: str | None = None,
    run_id: str | None = None,
    condition_ids: list[str] | tuple[str, ...] | None = None,
    run_ids: list[str] | None = None,
) -> list[dict[str, Any]]:
    """Return one structured metric record per persisted run, without aggregating."""
    database = Path(db_path or DEFAULT_DB_PATH)
    return [
        _run_metrics(row, events)
        for row, events in _load_run_records(database, condition_id, run_id, condition_ids, run_ids)
    ]


def generate_failure_report(
    run_id: str,
    db_path: str | Path | None = DEFAULT_DB_PATH,
) -> dict[str, Any]:
    """Extract structured validation and termination failures for one run."""
    run = load_run_from_sqlite(run_id, db_path or DEFAULT_DB_PATH)
    failures = _failures_from_events(run["events"], run["outcome_status"])

    counts: dict[str, int] = {}
    for failure in failures:
        counts[failure["category"]] = counts.get(failure["category"], 0) + 1
    return {
        "run_id": run_id,
        "outcome_status": run["outcome_status"],
        "failure_counts": counts,
        "failures": failures,
    }


def format_failure_report(report: dict[str, Any]) -> str:
    """Render a failure report without interpreting free-form model text."""
    lines = [
        f"Failure report for run {report['run_id']}",
        f"Outcome: {report['outcome_status']}",
    ]
    if not report["failures"]:
        lines.append("No failures recorded.")
        return "\n".join(lines)
    lines.append("Failures:")
    for failure in report["failures"]:
        lines.append(
            f"- Event {failure['event_id']}, Round {failure['round']}, "
            f"Actor: {failure['actor']}, Category: {failure['category']}, "
            f"Error: {failure['error_code']}, "
            f"Action attempted: {failure['action_attempted']}"
        )
    return "\n".join(lines)


def _failure(
    event: dict[str, Any],
    round_number: int,
    category: str,
    error_code: str,
    action: dict[str, Any] | None,
) -> dict[str, Any]:
    return {
        "event_id": event["event_id"],
        "event_type": event["event_type"],
        "round": round_number,
        "actor": event["actor"],
        "category": category,
        "error_code": error_code,
        "action_attempted": action if action is not None else event.get("raw_output"),
    }


def _failure_category(error_code: str) -> str:
    if error_code in _PARSER_ERRORS:
        return "parser_error"
    if error_code in _HARD_CONSTRAINT_ERRORS:
        return "hard_constraint"
    if error_code in _BUNDLE_ERRORS:
        return "bundle_semantic"
    return "validation_error"


def _load_run_records(
    database: Path,
    condition_id: str | None,
    run_id: str | None,
    condition_ids: list[str] | tuple[str, ...] | None = None,
    run_ids: list[str] | None = None,
) -> list[tuple[sqlite3.Row, list[dict[str, Any]]]]:
    """Return every persisted run with its normalized event list."""
    if not database.exists():
        return []
    with closing(sqlite3.connect(database)) as connection:
        connection.row_factory = sqlite3.Row
        _create_schema(connection)
        query = """
            SELECT
                r.run_id, r.condition_id, r.scenario_id, r.outcome_status,
                r.outcome_json, r.scenario_json, r.model_config_json, r.error_message,
                e.event_id, e.event_type, e.actor, e.raw_output_json,
                e.parsed_action_json, e.validation_result_json,
                e.state_transition_summary, e.metadata_json, e.round_number
            FROM runs AS r
            LEFT JOIN events AS e ON e.run_id = r.run_id
        """
        parameters: tuple[Any, ...] = ()
        filters = []
        if condition_id is not None:
            filters.append("r.condition_id = ?")
            parameters += (condition_id,)
        if condition_ids:
            placeholders = ", ".join("?" for _ in condition_ids)
            filters.append(f"r.condition_id IN ({placeholders})")
            parameters += tuple(condition_ids)
        if run_ids is not None:
            if not run_ids:
                return []
            placeholders = ", ".join("?" for _ in run_ids)
            filters.append(f"r.run_id IN ({placeholders})")
            parameters += tuple(run_ids)
        if run_id is not None:
            filters.append("r.run_id = ?")
            parameters += (run_id,)
        if filters:
            query += " WHERE " + " AND ".join(filters)
        query += " ORDER BY r.run_id, e.event_id"
        records: dict[str, tuple[sqlite3.Row, list[dict[str, Any]]]] = {}
        order: list[str] = []
        for row in connection.execute(query, parameters):
            key = row["run_id"]
            if key not in records:
                records[key] = (row, [])
                order.append(key)
            if row["event_type"] is not None:
                records[key][1].append(_event_record(row))
    return [records[key] for key in order]


def _event_record(row: sqlite3.Row) -> dict[str, Any]:
    """Normalize one joined event row for metric and failure analysis."""
    return {
        "event_id": row["event_id"],
        "event_type": row["event_type"],
        "actor": row["actor"],
        "raw_output": _decode(row["raw_output_json"]),
        "parsed_action": _decode(row["parsed_action_json"]),
        "validation_result": _decode(row["validation_result_json"]) or {},
        "state_transition_summary": row["state_transition_summary"],
        "metadata": _decode(row["metadata_json"]),
        "round_number": row["round_number"],
    }


def _failures_from_events(
    events: list[dict[str, Any]],
    outcome_status: str | None,
) -> list[dict[str, Any]]:
    """Extract structured validation and termination failures from one event log."""
    failures: list[dict[str, Any]] = []
    valid_actions = 0
    timeout_seen = False

    for event in events:
        if event.get("event_type") == "ACTION_ATTEMPT":
            validation = event.get("validation_result") or {}
            action = event.get("parsed_action") or {}
            round_number = valid_actions // 2 + 1
            if validation.get("ok") is not True:
                error_code = validation.get("error_code") or "INVALID_ACTION"
                failures.append(
                    _failure(
                        event,
                        round_number,
                        _failure_category(error_code),
                        error_code,
                        action or None,
                    )
                )
            elif action.get("action_type") == "WALK_AWAY":
                failures.append(
                    _failure(
                        event,
                        round_number,
                        "premature_termination",
                        "WALK_AWAY",
                        action,
                    )
                )
            if validation.get("ok") is True:
                valid_actions += 1
        elif (
            event.get("event_type") == "STATE_TRANSITION"
            and "Maximum rounds" in (event.get("state_transition_summary") or "")
        ):
            timeout_seen = True
            failures.append(
                _failure(
                    event,
                    (valid_actions + 1) // 2,
                    "timeout",
                    "MAX_ROUNDS",
                    None,
                )
            )

    if outcome_status == "MAX_ROUNDS" and not timeout_seen:
        failures.append(
            {
                "event_id": None,
                "event_type": "OUTCOME",
                "round": (valid_actions + 1) // 2,
                "actor": None,
                "category": "timeout",
                "error_code": "MAX_ROUNDS",
                "action_attempted": None,
            }
        )
    return failures


def _run_metrics(row: sqlite3.Row, events: list[dict[str, Any]]) -> dict[str, Any]:
    """Compute every per-run metric the report layer needs."""
    outcome = _decode(row["outcome_json"]) or {}
    scenario = _decode(row["scenario_json"]) or {}
    model_config = _decode(row["model_config_json"]) or {}
    roles = model_config.get("roles") or {}
    attempts = [event for event in events if event["event_type"] == "ACTION_ATTEMPT"]
    valid = [
        event for event in attempts
        if (event["validation_result"] or {}).get("ok") is True
    ]
    proposal = None
    price_path: list[dict[str, Any]] = []
    opponent_utilities: dict[str, list[Fraction]] = {"seller": [], "buyer": []}
    for position, event in enumerate(valid):
        action = event["parsed_action"] or {}
        if action.get("action_type") in {"PROPOSE", "COUNTER"} and action.get("proposal"):
            proposal = _authoritative_proposal(action["proposal"], scenario)
            total = _total_payment(proposal)
            price_path.append(
                {
                    "round": event.get("round_number") or position // 2 + 1,
                    "actor": event["actor"],
                    "action_type": action["action_type"],
                    "total_payment": float(total) if total is not None else None,
                }
            )
            utility = _opponent_utility(proposal, scenario, event["actor"])
            if utility is not None and event["actor"] in opponent_utilities:
                opponent_utilities[event["actor"]].append(utility)
        elif action.get("action_type") == "ACCEPT":
            break
    walked_away = any(
        (event["parsed_action"] or {}).get("action_type") == "WALK_AWAY"
        for event in valid
    )
    utilities = outcome.get("utility_metrics") or {}
    if row["outcome_status"] != "AGREEMENT":
        proposal = None
    run_view = {"proposal": proposal, "scenario": scenario, "outcome": outcome}
    paper = _paper_metrics(run_view)
    bundle = _is_bundle(proposal)
    bundle_composition = _bundle_composition(proposal)
    concessions = _concession_metrics(opponent_utilities)
    hard_constraint_violations = sum(
        (event["validation_result"] or {}).get("error_code") in _HARD_CONSTRAINT_ERRORS
        for event in attempts
    )
    failure_counts: dict[str, int] = {}
    for failure in _failures_from_events(events, row["outcome_status"]):
        failure_counts[failure["category"]] = failure_counts.get(failure["category"], 0) + 1
    seller_config = roles.get("seller") or {}
    buyer_config = roles.get("buyer") or {}
    return {
        "run_id": row["run_id"],
        "condition_id": row["condition_id"],
        "scenario_id": row["scenario_id"],
        "error_message": row["error_message"],
        "status": row["outcome_status"],
        "scenario": scenario,
        "model_config": model_config,
        "seller_model": seller_config.get("public_alias") or seller_config.get("model_id"),
        "buyer_model": buyer_config.get("public_alias") or buyer_config.get("model_id"),
        "seller_prompt_version": seller_config.get("prompt_version"),
        "buyer_prompt_version": buyer_config.get("prompt_version"),
        "rounds": (len(valid) + 1) // 2,
        "valid_actions": len(valid),
        "retries": sum(
            (event["validation_result"] or {}).get("ok") is not True
            for event in attempts
        ),
        "buyer_utility": _fraction(utilities.get("buyer_utility")),
        "seller_utility": _fraction(utilities.get("seller_utility")),
        "joint_utility": _fraction(utilities.get("joint_utility")),
        "action_attempts": len(attempts),
        "hard_constraint_violations": hard_constraint_violations,
        "hard_constraint_compliance_rate": (
            Fraction(len(attempts) - hard_constraint_violations, len(attempts))
            if attempts else None
        ),
        "fully_compliant": bool(attempts) and hard_constraint_violations == 0,
        "concession_pairs": concessions["concession_pairs"],
        "concession_count": concessions["concession_count"],
        "concession_rate": concessions["concession_rate"],
        "concession_total": concessions["concession_total"],
        "average_concession_size": concessions["average_concession_size"],
        "seller_concession_total": concessions["seller_concession_total"],
        "buyer_concession_total": concessions["buyer_concession_total"],
        "gft": paper["gft"],
        "npb": paper["npb"],
        "ir": paper["ir"],
        "bundle": bundle,
        "bundle_composition": bundle_composition,
        "discount_size": _discount_size(proposal) if bundle else None,
        "buyer_surplus_share": _surplus_share(run_view),
        "price_to_value_ratio": _price_to_value_ratio(run_view),
        "trade_efficiency": _trade_efficiency(run_view),
        "walked_away": walked_away,
        "failure_counts": failure_counts,
        "price_path": price_path,
    }


def aggregate_run_metrics(runs: list[dict[str, Any]]) -> dict[str, float | int | None]:
    """Aggregate per-run metric records into the condition-level metric set."""
    total = len(runs)
    if total == 0:
        return {
            "run_count": 0,
            "agreement_count": 0,
            "no_deal_count": 0,
            "timeout_count": 0,
            "walk_away_count": 0,
            "invalid_action_count": 0,
            "agreement_rate": None,
            "no_deal_rate": None,
            "timeout_rate": None,
            "walk_away_rate": None,
            "invalid_action_rate": None,
            "action_attempts": 0,
            "hard_constraint_violation_count": 0,
            "hard_constraint_compliance_rate": None,
            "fully_compliant_rate": None,
            "concession_pairs": 0,
            "concession_count": 0,
            "concession_rate": None,
            "average_concession_size": None,
            "average_seller_concession": None,
            "average_buyer_concession": None,
            "average_bundle_items": None,
            "average_bundle_units": None,
            "bundle_mix_count": 0,
        }
    agreements = [run for run in runs if run["status"] == "AGREEMENT"]
    no_deals = [run for run in runs if run["status"] == "NO_DEAL"]
    timeout_count = sum(run["status"] == "MAX_ROUNDS" for run in runs)
    walk_away_count = sum(run["walked_away"] for run in runs)
    invalid_action_count = sum(run["status"] == "INVALID_ACTION" for run in runs)
    bundle_runs = [run for run in agreements if run["bundle"]]
    bundle_compositions = [
        run["bundle_composition"] for run in bundle_runs if run["bundle_composition"]
    ]
    ir_values = [run["ir"] for run in agreements if run["ir"] is not None]
    attempt_runs = [run for run in runs if run["action_attempts"]]
    action_attempts = sum(run["action_attempts"] for run in runs)
    hard_constraint_violation_count = sum(
        run["hard_constraint_violations"] for run in runs
    )
    concession_pairs = sum(run["concession_pairs"] for run in runs)
    concession_count = sum(run["concession_count"] for run in runs)
    concession_total = sum(
        (
            run["concession_total"]
            for run in runs
            if run["concession_total"] is not None
        ),
        Fraction(0),
    )

    def mean(values: list[Fraction | int | None]) -> float | None:
        values = [value for value in values if value is not None]
        return float(sum(values, Fraction(0)) / len(values)) if values else None

    return {
        "run_count": total,
        "agreement_count": len(agreements),
        "no_deal_count": len(no_deals),
        "timeout_count": timeout_count,
        "walk_away_count": walk_away_count,
        "invalid_action_count": invalid_action_count,
        "agreement_rate": len(agreements) / total,
        "no_deal_rate": len(no_deals) / total,
        "timeout_rate": timeout_count / total,
        "walk_away_rate": walk_away_count / total,
        "invalid_action_rate": invalid_action_count / total,
        "action_attempts": action_attempts,
        "hard_constraint_violation_count": hard_constraint_violation_count,
        "hard_constraint_compliance_rate": (
            (action_attempts - hard_constraint_violation_count) / action_attempts
            if action_attempts else None
        ),
        "fully_compliant_rate": (
            sum(run["hard_constraint_violations"] == 0 for run in attempt_runs)
            / len(attempt_runs)
            if attempt_runs else None
        ),
        "concession_pairs": concession_pairs,
        "concession_count": concession_count,
        "concession_rate": concession_count / concession_pairs if concession_pairs else None,
        "average_concession_size": (
            float(concession_total / concession_count) if concession_count else None
        ),
        "average_seller_concession": mean(
            [run["seller_concession_total"] for run in runs]
        ),
        "average_buyer_concession": mean(
            [run["buyer_concession_total"] for run in runs]
        ),
        "average_bundle_items": mean(
            [composition["item_count"] for composition in bundle_compositions]
        ),
        "average_bundle_units": mean(
            [composition["total_units"] for composition in bundle_compositions]
        ),
        "bundle_mix_count": len(
            {composition["signature"] for composition in bundle_compositions}
        ),
        "average_buyer_utility": mean([run["buyer_utility"] for run in agreements]),
        "average_seller_utility": mean([run["seller_utility"] for run in agreements]),
        "average_joint_utility": mean([run["joint_utility"] for run in agreements]),
        "average_rounds": sum(run["rounds"] for run in runs) / total,
        "bundle_frequency": len(bundle_runs) / len(agreements) if agreements else 0.0,
        "average_discount_size": mean(
            [run["discount_size"] for run in bundle_runs]
        ),
        "average_retries": sum(run["retries"] for run in runs) / total,
        "gft": mean([run["gft"] for run in agreements]),
        "npb": mean([run["npb"] for run in agreements]),
        "ir": sum(ir_values) / len(ir_values) if ir_values else None,
        "buyer_surplus_share": mean(
            [run["buyer_surplus_share"] for run in agreements]
        ),
        "price_to_value_ratio": mean(
            [run["price_to_value_ratio"] for run in agreements]
        ),
        "trade_efficiency": mean([run["trade_efficiency"] for run in agreements]),
    }


def _total_payment(proposal: dict[str, Any] | None) -> Fraction | None:
    """Return the effective payment of one proposal across all terms."""
    if not proposal:
        return None
    total = Fraction(0)
    for term in proposal.get("terms") or []:
        quantity = _fraction(term.get("quantity"))
        price = _price(proposal, term.get("item_id"), term.get("unit_price"))
        if quantity is None or price is None:
            return None
        total += quantity * price
    return total


def _opponent_utility(
    proposal: dict[str, Any], scenario: dict[str, Any], actor: str
) -> Fraction | None:
    """Return the other role's utility at this proposal, from scenario profiles."""
    profiles = scenario.get("private_profiles", {})
    values = profiles.get("buyer", {}).get("unit_value", {})
    costs = profiles.get("seller", {}).get("unit_cost", {})
    buyer_utility = Fraction(0)
    seller_utility = Fraction(0)
    for term in proposal.get("terms") or []:
        item_id = term.get("item_id")
        quantity = _fraction(term.get("quantity"))
        price = _price(proposal, item_id, term.get("unit_price"))
        value = _fraction(values.get(item_id))
        cost = _fraction(costs.get(item_id))
        if quantity is None or price is None or value is None or cost is None:
            return None
        buyer_utility += quantity * (value - price)
        seller_utility += quantity * (price - cost)
    if actor == "seller":
        return buyer_utility
    if actor == "buyer":
        return seller_utility
    return None


def _concession_metrics(
    opponent_utilities: dict[str, list[Fraction]],
) -> dict[str, Any]:
    """Measure how each actor's successive proposals move the opponent's utility."""
    totals = {"seller": Fraction(0), "buyer": Fraction(0)}
    pairs = 0
    count = 0
    total = Fraction(0)
    for actor, utilities in opponent_utilities.items():
        for previous, current in zip(utilities, utilities[1:]):
            pairs += 1
            change = current - previous
            if change > 0:
                count += 1
                total += change
                totals[actor] += change
    return {
        "concession_pairs": pairs,
        "concession_count": count,
        "concession_rate": Fraction(count, pairs) if pairs else None,
        "concession_total": total if pairs else None,
        "average_concession_size": total / count if count else None,
        "seller_concession_total": (
            totals["seller"] if len(opponent_utilities["seller"]) >= 2 else None
        ),
        "buyer_concession_total": (
            totals["buyer"] if len(opponent_utilities["buyer"]) >= 2 else None
        ),
    }


def _surplus_share(run: dict[str, Any]) -> Fraction | None:
    """Return the buyer's share of realized joint utility."""
    utilities = run["outcome"].get("utility_metrics") or {}
    buyer = _fraction(utilities.get("buyer_utility"))
    joint = _fraction(utilities.get("joint_utility"))
    if buyer is None or joint is None or joint <= 0:
        return None
    return buyer / joint


def _price_to_value_ratio(run: dict[str, Any]) -> Fraction | None:
    """Return effective payment divided by the buyer's valuation of the accepted terms."""
    proposal = run["proposal"]
    if not proposal:
        return None
    values = (
        run["scenario"].get("private_profiles", {}).get("buyer", {}).get("unit_value", {})
    )
    value = Fraction(0)
    payment = Fraction(0)
    for term in proposal.get("terms") or []:
        item_id = term.get("item_id")
        quantity = _fraction(term.get("quantity"))
        price = _price(proposal, item_id, term.get("unit_price"))
        unit_value = _fraction(values.get(item_id))
        if quantity is None or price is None or unit_value is None:
            return None
        value += quantity * unit_value
        payment += quantity * price
    return payment / value if value > 0 else None


def _trade_efficiency(run: dict[str, Any]) -> Fraction | None:
    """Return realized joint utility divided by the maximum feasible joint utility."""
    utilities = run["outcome"].get("utility_metrics") or {}
    joint = _fraction(utilities.get("joint_utility"))
    maximum, _ = max_feasible_surplus(run["scenario"])
    if joint is None or maximum is None or maximum <= 0:
        return None
    return joint / maximum


def max_feasible_surplus(scenario: dict[str, Any]) -> tuple[Fraction | None, bool]:
    """Return the best joint surplus reachable under stock, quantity, budget, and reservation caps."""
    profiles = scenario.get("private_profiles") or {}
    seller = profiles.get("seller") or {}
    buyer = profiles.get("buyer") or {}
    values = buyer.get("unit_value") or {}
    costs = seller.get("unit_cost") or {}
    limits = (scenario.get("legal_ranges") or {}).get("max_quantity") or {}
    usable = []
    for item in scenario.get("catalog") or []:
        item_id = item.get("id")
        stock = item.get("seller_stock")
        limit = limits.get(item_id, stock)
        caps = [v for v in (stock, limit) if isinstance(v, int) and not isinstance(v, bool)]
        quantity = min(caps) if caps else 0
        value = _fraction(values.get(item_id))
        cost = _fraction(costs.get(item_id))
        if value is not None and cost is not None and value > cost and quantity > 0:
            usable.append((value, cost, quantity))
    if not usable:
        return Fraction(0), False
    budget = _fraction(buyer.get("budget"))
    seller_floor = max(Fraction(0), _fraction(seller.get("reservation_utility")) or Fraction(0))
    combinations = 1
    for _, _, quantity in usable:
        combinations *= quantity + 1
    if combinations <= _MAX_PROFILE_COMBINATIONS:
        best: Fraction | None = None
        for chosen in product(*(range(quantity + 1) for _, _, quantity in usable)):
            if not any(chosen):
                continue
            cost = sum((c * count for (_, c, _), count in zip(usable, chosen)), Fraction(0))
            if budget is not None and cost + seller_floor > budget:
                continue
            value = sum((v * count for (v, _, _), count in zip(usable, chosen)), Fraction(0))
            surplus = value - cost
            best = surplus if best is None else max(best, surplus)
        return best, budget is not None
    return sum(((v - c) * quantity for v, c, quantity in usable), Fraction(0)), False


def _paper_metrics(run: dict[str, Any]) -> dict[str, Fraction | None | bool]:
    proposal = run["proposal"]
    if not proposal:
        return {"gft": None, "npb": None, "ir": None}
    scenario = run["scenario"]
    buyer_values = scenario.get("private_profiles", {}).get("buyer", {}).get("unit_value", {})
    seller_costs = scenario.get("private_profiles", {}).get("seller", {}).get("unit_cost", {})
    terms = proposal.get("terms") or []
    if not terms:
        return {"gft": None, "npb": None, "ir": None}
    value = Fraction(0)
    cost = Fraction(0)
    payment = Fraction(0)
    for term in terms:
        item_id = term.get("item_id")
        quantity = _fraction(term.get("quantity"))
        unit_price = _price(proposal, item_id, term.get("unit_price"))
        if (
            item_id not in buyer_values
            or item_id not in seller_costs
            or unit_price is None
            or quantity is None
        ):
            return {"gft": None, "npb": None, "ir": None}
        value += quantity * _fraction(buyer_values[item_id])
        cost += quantity * _fraction(seller_costs[item_id])
        payment += quantity * unit_price
    surplus = value - cost
    if surplus == 0:
        return {"gft": Fraction(0), "npb": None, "ir": cost <= payment <= value}
    npb = (payment - (value + cost) / 2) / surplus
    return {"gft": surplus, "npb": npb, "ir": cost <= payment <= value}


def _is_bundle(proposal: dict[str, Any] | None) -> bool:
    return bool(proposal and len({term.get("item_id") for term in proposal.get("terms", [])}) > 1)


def _bundle_composition(proposal: dict[str, Any] | None) -> dict[str, Any] | None:
    """Describe the accepted item mix of a multi-item package."""
    if not _is_bundle(proposal):
        return None
    quantities: dict[str, int] = {}
    unit_prices: dict[str, Any] = {}
    for term in proposal.get("terms") or []:
        item_id = term.get("item_id")
        quantity = term.get("quantity")
        if not isinstance(item_id, str) or not isinstance(quantity, int):
            return None
        quantities[item_id] = quantities.get(item_id, 0) + quantity
        unit_prices[item_id] = term.get("unit_price")
    effective = proposal.get("effective_prices") or {}
    discounted = []
    for item_id in quantities:
        original_price = _fraction(unit_prices.get(item_id))
        effective_price = _fraction(effective.get(item_id, unit_prices.get(item_id)))
        if (
            original_price is not None
            and effective_price is not None
            and effective_price < original_price
        ):
            discounted.append(item_id)
    items = sorted(quantities)
    return {
        "signature": "+".join(f"{item}×{quantities[item]}" for item in items),
        "items": items,
        "quantities": {item: quantities[item] for item in items},
        "item_count": len(items),
        "total_units": sum(quantities.values()),
        "discounted_items": sorted(discounted),
        "condition_count": len(proposal.get("conditions") or []),
    }


def _discount_size(proposal: dict[str, Any] | None) -> Fraction | None:
    """Return the mean per-unit discount across discounted item lines."""
    if not proposal:
        return None
    effective = proposal.get("effective_prices") or {}
    discounts: list[Fraction] = []
    for term in proposal.get("terms", []):
        item_id = term.get("item_id")
        original_price = _fraction(term.get("unit_price"))
        effective_price = _fraction(
            effective.get(item_id, term.get("unit_price"))
        )
        quantity = _fraction(term.get("quantity"))
        if original_price is None or effective_price is None or quantity is None:
            return None
        difference = original_price - effective_price
        if difference != 0:
            discounts.append(difference)
    return sum(discounts, Fraction(0)) / len(discounts) if discounts else Fraction(0)


def _authoritative_proposal(
    proposal_data: dict[str, Any], scenario: dict[str, Any]
) -> dict[str, Any]:
    """Recompute prices from typed terms and conditions, ignoring logged price outputs."""
    data = _restore_action_numbers({"proposal": proposal_data})["proposal"]
    data.setdefault("decision_summary", "")
    data.pop("acceptance_mode", None)
    data.pop("original_prices", None)
    data["effective_prices"] = {}
    try:
        proposal = Proposal.from_dict(data)
        state = GameState(
            current_actor="seller",
            round_number=1,
            catalog=scenario["catalog"],
            private_profiles=scenario["private_profiles"],
            max_rounds=scenario["max_rounds"],
            legal_ranges=scenario["legal_ranges"],
            bundle_rules=scenario["bundle_rules"],
        )
        totals = calculate_effective_totals(proposal, state)
    except (KeyError, TypeError, ValueError):
        return data
    if isinstance(totals, ValidationResult):
        return data
    data["effective_prices"] = json_safe(totals["effective_prices"])
    return data


def _price(proposal: dict, item_id: str, fallback: Any) -> Fraction | None:
    prices = proposal.get("effective_prices") or {}
    return _fraction(prices.get(item_id, fallback))


def _fraction(value: Any) -> Fraction | None:
    if value is None:
        return None
    try:
        return Fraction(Decimal(str(value)))
    except (ArithmeticError, ValueError):
        return None


def _decode(value: str | None) -> Any:
    return json.loads(value) if value is not None else None
