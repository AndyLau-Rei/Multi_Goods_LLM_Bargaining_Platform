from fractions import Fraction

import pytest

from bargaining_platform.engine import NegotiationEngine
from bargaining_platform.metrics import calculate_metrics, collect_run_metrics
from bargaining_platform.models import Action, Condition, Outcome, Proposal, Term
from bargaining_platform.scenario import load_scenario
from bargaining_platform.storage import save_run_to_sqlite


def _proposal() -> Proposal:
    return Proposal(
        "metric-offer",
        [Term("purchase", "A", 1, 100, unit="piece")],
        [],
        "",
        {"A": 100},
    )


def _bundle_proposal() -> Proposal:
    return Proposal(
        "bundle-offer",
        [
            Term("purchase", "A", 1, 120, unit="piece"),
            Term("purchase", "B", 1, 60, unit="piece"),
        ],
        [Condition("discount_if_item_in_bundle", "A", 20, "B", 1)],
        "",
        {"A": 120, "B": 60},
    )


def _scenario():
    scenario = load_scenario("scenarios/shop_bundle.json")
    scenario["private_profiles"]["buyer"]["reservation_utility"] = 0
    scenario["private_profiles"]["seller"]["reservation_utility"] = 0
    return scenario


def test_metrics_agreement_rate_gft_and_npb(tmp_path):
    scenario = _scenario()
    agreement = NegotiationEngine(scenario)
    proposal = _proposal()
    agreement.step(Action("PROPOSE", proposal.proposal_id, proposal))
    agreement.step(Action("ACCEPT", proposal.proposal_id))
    save_run_to_sqlite(
        "agreement", scenario, agreement.state.outcome,
        agreement.event_logger.events, tmp_path / "runs.db",
        condition_id="baseline",
    )

    no_deal = NegotiationEngine(scenario)
    no_deal.step(Action("PROPOSE", proposal.proposal_id, proposal))
    no_deal.step(Action("WALK_AWAY"))
    save_run_to_sqlite(
        "no-deal", scenario, no_deal.state.outcome,
        no_deal.event_logger.events, tmp_path / "runs.db",
        condition_id="baseline",
    )

    metrics = calculate_metrics(tmp_path / "runs.db")["baseline"]
    assert metrics["agreement_rate"] == 0.5
    assert metrics["no_deal_rate"] == 0.5
    assert metrics["gft"] == 60.0
    assert metrics["npb"] == 0.0
    assert metrics["ir"] == 1.0
    assert metrics["run_count"] == 2
    assert metrics["agreement_count"] == 1
    assert metrics["no_deal_count"] == 1
    assert metrics["walk_away_count"] == 1
    assert metrics["walk_away_rate"] == 0.5
    assert metrics["timeout_rate"] == 0.0
    assert metrics["invalid_action_rate"] == 0.0
    assert metrics["buyer_surplus_share"] == pytest.approx(0.5)
    assert metrics["price_to_value_ratio"] == pytest.approx(100 / 130)
    assert metrics["trade_efficiency"] == pytest.approx(60 / 460)


def test_rejected_bundle_keeps_price_path_but_has_no_deal_metrics(tmp_path):
    scenario = _scenario()
    engine = NegotiationEngine(scenario)
    proposal = _bundle_proposal()
    engine.step(Action("PROPOSE", proposal.proposal_id, proposal))
    engine.step(Action("WALK_AWAY"))
    database = tmp_path / "walk.db"
    save_run_to_sqlite("walk", scenario, engine.state.outcome, engine.event_logger.events, database)
    record, = collect_run_metrics(database)
    assert record["walked_away"] and len(record["price_path"]) == 1
    assert record["bundle"] is False
    for key in ("gft", "npb", "ir", "discount_size", "price_to_value_ratio", "bundle_composition"):
        assert record[key] is None


def test_metrics_include_bundle_utilities_rounds_discount_and_retries(tmp_path):
    scenario = _scenario()
    engine = NegotiationEngine(scenario)
    proposal = _bundle_proposal()
    engine.step(Action("PROPOSE", proposal.proposal_id, proposal))
    invalid = engine.step(Action("ACCEPT", "stale-id"))
    assert invalid.error_code == "STALE_PROPOSAL_ID"
    engine.step(Action("ACCEPT", proposal.proposal_id))
    save_run_to_sqlite(
        "bundle-agreement",
        scenario,
        engine.state.outcome,
        engine.event_logger.events,
        tmp_path / "runs.db",
        condition_id="bundle",
    )

    metrics = calculate_metrics(tmp_path / "runs.db")["bundle"]
    assert metrics["agreement_rate"] == 1.0
    assert metrics["no_deal_rate"] == 0.0
    assert metrics["average_buyer_utility"] == 45.0
    assert metrics["average_seller_utility"] == 55.0
    assert metrics["average_joint_utility"] == 100.0
    assert metrics["average_rounds"] == 1.0
    assert metrics["bundle_frequency"] == 1.0
    assert metrics["average_discount_size"] == 20.0
    assert metrics["average_retries"] == 1.0
    assert metrics["gft"] == 100.0
    assert metrics["npb"] == 0.05
    assert metrics["ir"] == 1.0
    assert metrics["agreement_count"] == 1
    assert metrics["buyer_surplus_share"] == pytest.approx(0.45)
    assert metrics["price_to_value_ratio"] == pytest.approx(160 / 205)
    assert metrics["trade_efficiency"] == pytest.approx(100 / 460)
    assert metrics["average_bundle_items"] == 2.0
    assert metrics["average_bundle_units"] == 2.0
    assert metrics["bundle_mix_count"] == 1
    assert metrics["hard_constraint_compliance_rate"] == 1.0
    assert metrics["fully_compliant_rate"] == 1.0

    record = collect_run_metrics(tmp_path / "runs.db")[0]
    composition = record["bundle_composition"]
    assert composition["signature"] == "A×1+B×1"
    assert composition["items"] == ["A", "B"]
    assert composition["quantities"] == {"A": 1, "B": 1}
    assert composition["item_count"] == 2
    assert composition["total_units"] == 2
    assert composition["discounted_items"] == ["A"]
    assert composition["condition_count"] == 1


def test_metrics_track_concessions_and_hard_constraint_compliance(tmp_path):
    scenario = _scenario()
    engine = NegotiationEngine(scenario)
    seller_first = Proposal(
        "offer-1",
        [Term("purchase", "A", 1, 120, unit="piece")],
        [], "", {"A": 120},
    )
    over_stock = Proposal(
        "offer-bad",
        [Term("purchase", "A", 21, 90, unit="piece")],
        [], "", {"A": 90},
    )
    buyer_first = Proposal(
        "offer-2",
        [Term("purchase", "A", 1, 90, unit="piece")],
        [], "", {"A": 90},
    )
    seller_second = Proposal(
        "offer-3",
        [Term("purchase", "A", 1, 100, unit="piece")],
        [], "", {"A": 100},
    )
    buyer_second = Proposal(
        "offer-4",
        [Term("purchase", "A", 1, 95, unit="piece")],
        [], "", {"A": 95},
    )
    engine.step(Action("PROPOSE", seller_first.proposal_id, seller_first))
    rejected = engine.step(Action("COUNTER", seller_first.proposal_id, over_stock))
    assert rejected.error_code == "INSUFFICIENT_STOCK"
    engine.step(Action("COUNTER", seller_first.proposal_id, buyer_first))
    engine.step(Action("COUNTER", buyer_first.proposal_id, seller_second))
    engine.step(Action("COUNTER", seller_second.proposal_id, buyer_second))
    engine.step(Action("ACCEPT", buyer_second.proposal_id))
    save_run_to_sqlite(
        "concessions", scenario, engine.state.outcome,
        engine.event_logger.events, tmp_path / "runs.db",
        condition_id="concession",
    )

    record = collect_run_metrics(tmp_path / "runs.db")[0]
    assert record["status"] == "AGREEMENT"
    assert record["action_attempts"] == 6
    assert record["hard_constraint_violations"] == 1
    assert record["hard_constraint_compliance_rate"] == pytest.approx(5 / 6)
    assert record["fully_compliant"] is False
    assert record["concession_pairs"] == 2
    assert record["concession_count"] == 2
    assert float(record["concession_total"]) == 25.0
    assert float(record["average_concession_size"]) == 12.5
    assert float(record["seller_concession_total"]) == 20.0
    assert float(record["buyer_concession_total"]) == 5.0
    assert record["bundle_composition"] is None

    metrics = calculate_metrics(tmp_path / "runs.db")["concession"]
    assert metrics["concession_rate"] == 1.0
    assert metrics["average_concession_size"] == 12.5
    assert metrics["average_seller_concession"] == 20.0
    assert metrics["average_buyer_concession"] == 5.0
    assert metrics["hard_constraint_violation_count"] == 1
    assert metrics["hard_constraint_compliance_rate"] == pytest.approx(5 / 6)
    assert metrics["fully_compliant_rate"] == 0.0


def test_metrics_include_failure_rates_and_counts(tmp_path):
    scenario = _scenario()
    database = tmp_path / "runs.db"
    for run_id, outcome in (
        ("timeout", Outcome("MAX_ROUNDS")),
        ("invalid", Outcome("INVALID_ACTION")),
    ):
        save_run_to_sqlite(
            run_id, scenario, outcome, (), database, condition_id="failures",
        )

    metrics = calculate_metrics(database)["failures"]
    assert metrics["run_count"] == 2
    assert metrics["timeout_count"] == 1
    assert metrics["invalid_action_count"] == 1
    assert metrics["walk_away_count"] == 0
    assert metrics["timeout_rate"] == 0.5
    assert metrics["invalid_action_rate"] == 0.5
    assert metrics["walk_away_rate"] == 0.0
    assert metrics["agreement_rate"] == 0.0
    assert metrics["buyer_surplus_share"] is None
    assert metrics["price_to_value_ratio"] is None
    assert metrics["trade_efficiency"] is None


def test_metrics_recompute_decimal_bundle_prices_authoritatively(tmp_path):
    scenario = _scenario()
    engine = NegotiationEngine(scenario)
    proposal = Proposal(
        "decimal-bundle",
        [
            Term("purchase", "A", 1, 120.5, unit="piece"),
            Term("purchase", "B", 1, 60.25, unit="piece"),
        ],
        [Condition("discount_if_item_in_bundle", "A", 20.25, "B", 1)],
        "",
        {"A": 120.5, "B": 60.25},
    )
    engine.step(Action("PROPOSE", proposal.proposal_id, proposal))
    engine.step(Action("ACCEPT", proposal.proposal_id))
    database = tmp_path / "decimal-metrics.db"
    save_run_to_sqlite(
        "decimal-run", scenario, engine.state.outcome,
        engine.event_logger.events, database, condition_id="decimal",
    )

    [record] = collect_run_metrics(database, run_id="decimal-run")
    assert record["discount_size"] == Fraction("20.25")
    assert record["bundle_composition"]["discounted_items"] == ["A"]
    assert record["price_path"][0]["total_payment"] == pytest.approx(160.5)


def test_metrics_count_quantity_limit_and_reservation_as_hard_constraints(tmp_path):
    scenario = _scenario()
    scenario["private_profiles"]["buyer"]["reservation_utility"] = 100
    engine = NegotiationEngine(scenario)
    over_limit = Proposal(
        "over-limit",
        [Term("purchase", "A", 6, 90, unit="piece")],
        [], "", {"A": 90},
    )
    low_surplus = Proposal(
        "low-surplus",
        [Term("purchase", "A", 1, 120, unit="piece")],
        [], "", {"A": 120},
    )
    assert engine.step(Action("PROPOSE", over_limit.proposal_id, over_limit)).error_code == "QUANTITY_LIMIT_EXCEEDED"
    engine.step(Action("PROPOSE", low_surplus.proposal_id, low_surplus))
    assert engine.step(Action("ACCEPT", low_surplus.proposal_id)).error_code == "RESERVATION_UTILITY_NOT_MET"
    database = tmp_path / "hard-constraints.db"
    save_run_to_sqlite(
        "hc-run", scenario, engine.state.outcome,
        engine.event_logger.events, database, condition_id="hc",
    )

    [record] = collect_run_metrics(database, run_id="hc-run")
    assert record["hard_constraint_violations"] == 2
    assert record["failure_counts"]["hard_constraint"] == 2
    assert record["fully_compliant"] is False


def test_aggregate_compliance_rate_pools_attempts_across_unequal_runs():
    from bargaining_platform.metrics import aggregate_run_metrics

    runs = [
        {
            "status": "NO_DEAL",
            "walked_away": False,
            "bundle": False,
            "bundle_composition": None,
            "ir": None,
            "action_attempts": 2,
            "hard_constraint_violations": 1,
            "hard_constraint_compliance_rate": Fraction(1, 2),
            "concession_pairs": 0,
            "concession_count": 0,
            "concession_total": None,
            "seller_concession_total": None,
            "buyer_concession_total": None,
            "buyer_utility": None,
            "seller_utility": None,
            "joint_utility": None,
            "rounds": 1,
            "discount_size": None,
            "retries": 1,
            "gft": None,
            "npb": None,
            "buyer_surplus_share": None,
            "price_to_value_ratio": None,
            "trade_efficiency": None,
        },
        {
            "status": "AGREEMENT",
            "walked_away": False,
            "bundle": False,
            "bundle_composition": None,
            "ir": True,
            "action_attempts": 10,
            "hard_constraint_violations": 0,
            "hard_constraint_compliance_rate": Fraction(1, 1),
            "concession_pairs": 0,
            "concession_count": 0,
            "concession_total": None,
            "seller_concession_total": None,
            "buyer_concession_total": None,
            "buyer_utility": Fraction(10),
            "seller_utility": Fraction(10),
            "joint_utility": Fraction(20),
            "rounds": 5,
            "discount_size": None,
            "retries": 0,
            "gft": Fraction(20),
            "npb": Fraction(0),
            "buyer_surplus_share": Fraction(1, 2),
            "price_to_value_ratio": Fraction(1, 2),
            "trade_efficiency": Fraction(1, 2),
        },
    ]

    metrics = aggregate_run_metrics(runs)
    assert metrics["action_attempts"] == 12
    assert metrics["hard_constraint_violation_count"] == 1
    assert metrics["hard_constraint_compliance_rate"] == pytest.approx(11 / 12)
    assert metrics["fully_compliant_rate"] == 0.5


def test_trade_efficiency_matches_budget_feasible_surplus(tmp_path):
    from bargaining_platform.context import scenario_profile

    scenario = _scenario()
    # Optimal feasible bundle under budget=500 is 5*A (cost 350) + 4*B (cost 140) => joint surplus 460.
    optimal = Proposal(
        "opt",
        [Term("purchase", "A", 5, 72, unit="piece"), Term("purchase", "B", 4, 35, unit="piece")],
        [], "", {"A": 72, "B": 35},
    )
    engine = NegotiationEngine(scenario)
    engine.step(Action("PROPOSE", optimal.proposal_id, optimal))
    engine.step(Action("ACCEPT", optimal.proposal_id))
    database = tmp_path / "eff.db"
    save_run_to_sqlite("eff-run", scenario, engine.state.outcome, engine.event_logger.events, database)

    [record] = collect_run_metrics(database, run_id="eff-run")
    assert float(record["joint_utility"]) == scenario_profile(scenario)["max_joint_surplus"]
    assert record["trade_efficiency"] == 1
