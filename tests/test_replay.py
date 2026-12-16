import json
import sqlite3
from dataclasses import replace
from decimal import Decimal

import pytest

from bargaining_platform.engine import NegotiationEngine
from bargaining_platform.models import Action, Condition, Outcome, Proposal, Term, ValidationResult
from bargaining_platform.scenario import load_scenario
from bargaining_platform.storage import (
    ReplayDivergenceError,
    load_run_from_sqlite,
    replay_run,
    save_run_to_sqlite,
)


def _run(tmp_path):
    scenario = load_scenario("scenarios/shop_bundle.json")
    scenario["private_profiles"]["seller"]["reservation_utility"] = 0
    scenario["private_profiles"]["buyer"]["reservation_utility"] = 0
    engine = NegotiationEngine(scenario)
    proposal = Proposal(
        "replay-bundle",
        [
            Term("purchase", "A", 1, 120, unit="piece"),
            Term("purchase", "B", 1, 60, unit="piece"),
        ],
        [Condition("discount_if_item_in_bundle", "A", 20, "B", 1)],
        "",
        {"A": 120, "B": 60},
    )
    engine.step(Action("PROPOSE", proposal.proposal_id, proposal))
    engine.step(Action("ACCEPT", proposal.proposal_id))
    database = tmp_path / "replay.db"
    save_run_to_sqlite(
        "run-1", scenario, engine.state.outcome, engine.event_logger.events, database
    )
    return database, engine


def test_deterministic_replay_success(tmp_path):
    database, original = _run(tmp_path)

    replayed = replay_run("run-1", database)

    assert replayed.outcome.to_dict() == original.state.outcome.to_dict()
    assert replayed.public_transcript == original.state.public_transcript
    assert replayed.active_proposal.effective_prices == {"A": 100, "B": 60}


def test_replay_reads_existing_prompt_metadata(tmp_path):
    database, original = _run(tmp_path)
    with sqlite3.connect(database) as connection:
        connection.execute(
            "UPDATE events SET metadata_json = ? WHERE run_id = ? AND event_id = 1",
            (json.dumps({"prompt": "legacy private prompt"}), "run-1"),
        )

    assert load_run_from_sqlite("run-1", database)["events"][0]["metadata"]["prompt"] == "legacy private prompt"
    assert replay_run("run-1", database).outcome.to_dict() == original.state.outcome.to_dict()


def test_replay_detects_tampering(tmp_path):
    database, _ = _run(tmp_path)
    with sqlite3.connect(database) as connection:
        parsed = json.loads(
            connection.execute(
                "SELECT parsed_action_json FROM events WHERE run_id = ? AND event_id = 1",
                ("run-1",),
            ).fetchone()[0]
        )
        parsed["proposal"]["terms"][0]["unit_price"] = 121
        connection.execute(
            "UPDATE events SET parsed_action_json = ? WHERE run_id = ? AND event_id = 1",
            (json.dumps(parsed), "run-1"),
        )

    with pytest.raises(ReplayDivergenceError):
        replay_run("run-1", database)


def test_replay_legacy_budget_rejection_checks_raw_action(tmp_path):
    scenario = load_scenario("scenarios/single_product.json")
    engine = NegotiationEngine(scenario)
    proposal = Proposal(
        "legacy-offer",
        [Term("purchase", "A", 1, 1500, unit="piece")],
        [], "", {"A": 1500},
    )
    action = Action("PROPOSE", proposal.proposal_id, proposal, actor="seller")
    rejection = ValidationResult(
        False, "BUDGET_EXCEEDED", "The proposed total exceeds the allowed budget"
    ).to_dict()
    raw_action = action.to_dict()
    raw_action.pop("actor")
    raw = json.dumps(raw_action)
    attempt = engine.event_logger.append(
        "ACTION_ATTEMPT", "seller", raw_output=raw,
        parsed_action=action.to_dict(), validation_result=rejection,
    )
    terminal = engine.event_logger.append(
        "STATE_TRANSITION", "seller",
        state_transition_summary="Game ended: invalid action retry exhausted",
    )
    database = tmp_path / "legacy.db"
    save_run_to_sqlite(
        "legacy", scenario, Outcome("INVALID_ACTION"),
        (attempt, replace(attempt, event_id=2), replace(terminal, event_id=3)), database,
    )

    assert replay_run("legacy", database).outcome.status == "INVALID_ACTION"
    with sqlite3.connect(database) as connection:
        connection.execute(
            "UPDATE events SET raw_output_json = ? WHERE run_id = ? AND event_id = 1",
            (json.dumps(raw.replace("1500", "1200")), "legacy"),
        )
    with pytest.raises(ReplayDivergenceError):
        replay_run("legacy", database)


def test_replay_legacy_rejected_acceptance_retries(tmp_path):
    scenario = load_scenario("scenarios/single_product.json")
    engine = NegotiationEngine(scenario)
    proposal = Proposal(
        "legacy-accept",
        [Term("purchase", "A", 1, 900, unit="piece")],
        [], "", {"A": 900},
    )
    engine.step(Action("PROPOSE", proposal.proposal_id, proposal))
    action = Action("ACCEPT", proposal.proposal_id)
    rejection = ValidationResult(
        False, "PRICE_BELOW_FLOOR", "The proposed price is invalid"
    ).to_dict()
    attempt = engine.event_logger.append(
        "ACTION_ATTEMPT", "buyer", raw_output=json.dumps(action.to_dict()),
        parsed_action=action.to_dict(), validation_result=rejection,
    )
    terminal = engine.event_logger.append(
        "STATE_TRANSITION", "buyer",
        state_transition_summary="Game ended: invalid action retry exhausted",
    )
    database = tmp_path / "legacy-accept.db"
    save_run_to_sqlite(
        "legacy-accept", scenario, Outcome("INVALID_ACTION"),
        (*engine.event_logger.events[:2], attempt, replace(attempt, event_id=4),
         replace(terminal, event_id=5)), database
    )

    assert replay_run("legacy-accept", database).outcome.status == "INVALID_ACTION"


def test_replay_decimal_prices_and_discounts(tmp_path):
    scenario = load_scenario("scenarios/shop_bundle.json")
    scenario["private_profiles"]["seller"]["reservation_utility"] = 0
    scenario["private_profiles"]["buyer"]["reservation_utility"] = 0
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
    database = tmp_path / "decimal-replay.db"
    save_run_to_sqlite(
        "decimal-run", scenario, engine.state.outcome, engine.event_logger.events, database
    )

    replayed = replay_run("decimal-run", database)

    assert replayed.outcome.to_dict() == engine.state.outcome.to_dict()
    assert replayed.active_proposal.effective_prices == {"A": Decimal("100.25"), "B": 60.25}


@pytest.mark.parametrize("price", [Decimal("100"), Decimal("1E-7"), 100, Decimal("100.000000000000001")])
def test_replay_preserves_money_types(tmp_path, price):
    scenario = load_scenario("scenarios/shop_bundle.json")
    engine = NegotiationEngine(scenario)
    proposal = Proposal("p", [Term("purchase", "A", 1, price, "piece")], [], "", {"A": price})
    engine.step(Action("PROPOSE", "p", proposal))
    engine.step(Action("WALK_AWAY"))
    database = tmp_path / "runs.db"
    save_run_to_sqlite("money", scenario, engine.state.outcome, engine.event_logger.events, database)
    state = replay_run("money", database)
    restored = state.active_proposal.terms[0].unit_price
    assert type(restored) is type(price) and restored == price
    assert state.public_transcript == engine.state.public_transcript


def test_replay_historical_fractional_price_rejection(tmp_path):
    scenario = load_scenario("scenarios/shop_bundle.json")
    engine = NegotiationEngine(scenario)
    rejected = ValidationResult(False, "INVALID_PRICE", "The proposed price is invalid")
    engine.step(rejected, role="seller")
    proposal = Proposal("proposal-1", [Term("purchase", "A", 1, 100.1, "piece")], [], "", {"A": 100.1})
    parsed = Action("PROPOSE", "proposal-1", proposal, "seller").to_dict()
    parsed["proposal"].pop("decision_summary")
    corrected = Proposal("p", [Term("purchase", "A", 1, 100, "piece")], [], "", {"A": 100})
    engine.step(Action("PROPOSE", "p", corrected))
    engine.step(Action("WALK_AWAY"))
    events = list(engine.event_logger.events)
    events[0] = replace(events[0], parsed_action=parsed)
    database = tmp_path / "legacy.db"
    save_run_to_sqlite("legacy", scenario, engine.state.outcome, events, database)
    assert replay_run("legacy", database).public_transcript == engine.state.public_transcript
    events[0] = replace(events[0], validation_result={**rejected.to_dict(), "message": "changed"})
    save_run_to_sqlite("changed", scenario, engine.state.outcome, events, database)
    with pytest.raises(ReplayDivergenceError):
        replay_run("changed", database)


def test_replay_exact_decimal_terms_and_conditions(tmp_path):
    scenario = load_scenario("scenarios/shop_bundle.json")
    scenario["private_profiles"]["seller"]["reservation_utility"] = 0
    scenario["private_profiles"]["buyer"]["reservation_utility"] = 0
    engine = NegotiationEngine(scenario)
    proposal = Proposal(
        "exact-decimal-bundle",
        [
            Term("purchase", "A", 1, Decimal("120.5"), unit="piece"),
            Term("purchase", "B", 1, Decimal("60.25"), unit="piece"),
        ],
        [Condition("discount_if_item_in_bundle", "A", Decimal("20.25"), "B", 1)],
        "",
        {"A": Decimal("120.5"), "B": Decimal("60.25")},
    )
    engine.step(Action("PROPOSE", proposal.proposal_id, proposal))
    engine.step(Action("ACCEPT", proposal.proposal_id))
    database = tmp_path / "exact-decimal-replay.db"
    save_run_to_sqlite(
        "exact-decimal-run", scenario, engine.state.outcome, engine.event_logger.events, database
    )

    replayed = replay_run("exact-decimal-run", database)

    assert replayed.outcome.to_dict() == engine.state.outcome.to_dict()
    assert replayed.active_proposal.effective_prices == {
        "A": Decimal("100.25"),
        "B": Decimal("60.25"),
    }
