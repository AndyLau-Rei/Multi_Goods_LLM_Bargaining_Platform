"""Tests for the availability-driven figure registry."""

import pytest

pytest.importorskip("matplotlib")

from bargaining_platform.context import load_context
from bargaining_platform.engine import NegotiationEngine
from bargaining_platform.figures import render_figures
from bargaining_platform.models import Action, Proposal, Term
from bargaining_platform.reporting import build_dataset, generate_report
from bargaining_platform.scenario import load_scenario
from bargaining_platform.storage import EventLogger, save_run_to_sqlite


def _scenario(budget=500):
    scenario = load_scenario("scenarios/shop_bundle.json")
    scenario["private_profiles"]["seller"]["reservation_utility"] = 0
    scenario["private_profiles"]["buyer"]["reservation_utility"] = 0
    scenario["private_profiles"]["buyer"]["budget"] = budget
    return scenario


def _save_agreement(db_path, run_id, scenario, condition_id):
    proposal = Proposal(
        "offer",
        [Term("purchase", "A", 1, 100, unit="piece")],
        [],
        "",
        {"A": 100},
    )
    engine = NegotiationEngine(scenario)
    engine.step(Action("PROPOSE", proposal.proposal_id, proposal))
    engine.step(Action("ACCEPT", proposal.proposal_id))
    save_run_to_sqlite(
        run_id,
        scenario,
        engine.state.outcome,
        engine.event_logger.events,
        db_path,
        condition_id=condition_id,
    )


def _save_outcome(db_path, run_id, scenario, condition_id, status):
    save_run_to_sqlite(
        run_id, scenario, {"status": status}, (), db_path, condition_id=condition_id
    )


@pytest.fixture()
def factor_dataset(tmp_path):
    db_path = tmp_path / "runs.db"
    low, high = _scenario(450), _scenario(500)
    _save_agreement(db_path, "low-1", low, "condition-aa11")
    _save_outcome(db_path, "low-2", low, "condition-aa11", "MAX_ROUNDS")
    _save_agreement(db_path, "high-1", high, "condition-bb22")
    _save_outcome(db_path, "high-2", high, "condition-bb22", "MAX_ROUNDS")
    return build_dataset(load_context(db_path))


def test_baseline_and_factor_figures_are_written(factor_dataset, tmp_path):
    result = render_figures(factor_dataset, tmp_path / "figures")
    produced = {entry["id"] for entry in result["produced"]}
    assert {
        "outcome_mix",
        "agreement_ci",
        "utility",
        "npb",
        "rounds",
        "failures",
        "bundle",
    } <= produced
    assert "factor_private_profiles_buyer_budget" in produced

    for figure_id in ("outcome_mix", "factor_private_profiles_buyer_budget"):
        path = tmp_path / "figures" / f"{figure_id}.png"
        assert path.exists()
        assert path.stat().st_size > 0

    skipped = {entry["id"]: entry["reason"] for entry in result["skipped"]}
    assert "round_trace" in skipped
    assert "no run has at least two proposals" in skipped["round_trace"]
    assert "feasibility" in skipped
    assert "model_pairs" in skipped


def test_structural_and_single_value_fields_get_no_factor_figure(factor_dataset, tmp_path):
    result = render_figures(factor_dataset, tmp_path / "figures_only")
    ids = {entry["id"] for entry in result["produced"]}
    assert ids == {
        "outcome_mix",
        "agreement_ci",
        "utility",
        "npb",
        "rounds",
        "failures",
        "bundle",
        "factor_private_profiles_buyer_budget",
    }


def test_zero_agreement_skips_utility_and_npb(tmp_path):
    db_path = tmp_path / "runs.db"
    scenario = _scenario(450)
    _save_outcome(db_path, "n-1", scenario, "condition-cc33", "NO_DEAL")
    dataset = build_dataset(load_context(db_path))

    result = render_figures(dataset, tmp_path / "figures")
    skipped = {entry["id"]: entry["reason"] for entry in result["skipped"]}
    assert "no agreement runs" in skipped["utility"]
    assert "npb" in skipped
    assert "bundle" in skipped

    figures = {path.name for path in (tmp_path / "figures").glob("*.png")}
    assert figures == {"outcome_mix.png", "agreement_ci.png", "rounds.png"}


def test_mixed_npb_figure_has_only_the_agreement_point(tmp_path):
    db_path = tmp_path / "mixed.db"
    scenario = _scenario()
    _save_agreement(db_path, "accepted", scenario, "mixed")
    engine = NegotiationEngine(scenario)
    proposal = Proposal("p", [Term("purchase", "A", 1, 120, "piece")], [], "", {"A": 120})
    engine.step(Action("PROPOSE", "p", proposal))
    engine.step(Action("WALK_AWAY"))
    save_run_to_sqlite("walk", scenario, engine.state.outcome, engine.event_logger.events,
                       db_path, condition_id="mixed")
    dataset = build_dataset(load_context(db_path))
    assert [run["npb"] for run in dataset["runs"] if run["npb"] is not None] == [0]
    render_figures(dataset, tmp_path / "figures")
    assert (tmp_path / "figures" / "npb.png").is_file()


def test_empty_database_still_produces_a_report(tmp_path):
    db_path = tmp_path / "empty.db"
    result = generate_report(db_path, tmp_path / "report", render_figures=True)

    text = result["report"].read_text(encoding="utf-8")
    assert "当前数据库没有已持久化的 run" in text
    assert result["figures"] == []
    assert any(entry["id"] == "*" for entry in result["skipped_figures"])


def test_unknown_scenario_needs_no_code_changes(tmp_path):
    db_path = tmp_path / "runs.db"
    scenario = {
        "scenario_id": "never-seen-protocol",
        "max_rounds": 6,
        "starting_role": "seller",
        "catalog": [{"id": "X", "type": "product", "unit": "piece", "seller_stock": 3}],
        "private_profiles": {
            "seller": {
                "unit_cost": {"X": 10},
                "reservation_utility": 0,
                "allowed_actions": ["PROPOSE", "COUNTER", "ACCEPT", "WALK_AWAY"],
            },
            "buyer": {
                "unit_value": {"X": 40},
                "budget": 200,
                "reservation_utility": 0,
                "allowed_actions": ["ACCEPT", "COUNTER", "WALK_AWAY"],
            },
        },
        "legal_ranges": {"max_quantity": {"X": 3}},
        "bundle_rules": {},
    }
    proposal = Proposal(
        "offer-x",
        [Term("purchase", "X", 1, 25, unit="piece")],
        [],
        "",
        {"X": 25},
    )
    logger = EventLogger()
    logger.append(
        "ACTION_ATTEMPT",
        "seller",
        parsed_action={"action_type": "PROPOSE", "proposal": proposal.to_dict()},
        validation_result={"ok": True},
        round_number=1,
    )
    outcome = {
        "status": "AGREEMENT",
        "utility_metrics": {"buyer_utility": 15, "seller_utility": 15, "joint_utility": 30},
    }
    save_run_to_sqlite("unknown-1", scenario, outcome, logger.events, db_path)

    result = generate_report(db_path, tmp_path / "report")
    text = result["report"].read_text(encoding="utf-8")
    assert "never-seen-protocol" in text
    assert result["factors"] == []
    assert (tmp_path / "report" / "figures" / "outcome_mix.png").exists()
    assert (tmp_path / "report" / "figures" / "utility.png").exists()


def test_round_trace_is_skipped_when_no_run_agrees(tmp_path):
    db_path = tmp_path / "runs.db"
    scenario = load_scenario("scenarios/shop_bundle.json")
    proposal = Proposal("p1", [Term("purchase", "A", 1, 120, unit="piece")], [], "", {"A": 120})
    counter = Proposal("p2", [Term("purchase", "A", 1, 100, unit="piece")], [], "", {"A": 100})
    logger = EventLogger()
    logger.append("ACTION_ATTEMPT", "seller", parsed_action={"action_type": "PROPOSE", "proposal": proposal.to_dict()}, validation_result={"ok": True}, round_number=1)
    logger.append("ACTION_ATTEMPT", "buyer", parsed_action={"action_type": "COUNTER", "proposal": counter.to_dict()}, validation_result={"ok": True}, round_number=1)
    save_run_to_sqlite("no-agree-1", scenario, {"status": "NO_DEAL"}, logger.events, db_path)

    result = generate_report(db_path, tmp_path / "report")
    assert not (tmp_path / "report" / "figures" / "npb.png").exists()
    assert not (tmp_path / "report" / "figures" / "round_trace.png").exists()
    assert any(entry["id"] == "round_trace" for entry in result["skipped_figures"])
