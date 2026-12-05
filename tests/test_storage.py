import json
import sqlite3
from decimal import Decimal

import pytest

from bargaining_platform.engine import NegotiationEngine
from bargaining_platform.models import Action, Condition, Proposal, Term, ValidationResult
from bargaining_platform.scenario import load_scenario
from bargaining_platform.storage import (
    EventLogger,
    export_run_to_jsonl,
    load_run_from_sqlite,
    save_run_to_sqlite,
)


def _engine() -> NegotiationEngine:
    scenario = load_scenario("scenarios/shop_bundle.json")
    scenario["private_profiles"]["buyer"]["reservation_utility"] = 0
    scenario["private_profiles"]["seller"]["reservation_utility"] = 0
    return NegotiationEngine(scenario)


def _proposal(summary: str = "") -> Proposal:
    return Proposal(
        "event-1",
        [Term("purchase", "A", 1, 120, unit="piece")],
        [],
        summary,
        {"A": 120},
    )


def test_event_log_append_only():
    engine = _engine()
    proposal = _proposal()
    engine.step(Action("PROPOSE", proposal.proposal_id, proposal))
    engine.step(Action("ACCEPT", proposal.proposal_id))

    events = engine.event_logger.events

    assert [event.event_id for event in events] == [1, 2, 3, 4]
    assert [event.event_type for event in events] == [
        "ACTION_ATTEMPT",
        "STATE_TRANSITION",
        "ACTION_ATTEMPT",
        "STATE_TRANSITION",
    ]
    assert events[1].state_transition_summary == "Proposal updated; turn switched to buyer"
    assert events[-1].state_transition_summary == "Proposal accepted; game ended"
    assert isinstance(events, tuple)


def test_event_payloads_are_detached_from_logger():
    logger = EventLogger()
    parsed_action = {"proposal": {"terms": [{"item_id": "A"}]}}
    validation_result = {"ok": True}
    raw_output = {"text": "raw"}

    appended = logger.append(
        "ACTION_ATTEMPT",
        "seller",
        raw_output=raw_output,
        parsed_action=parsed_action,
        validation_result=validation_result,
    )
    parsed_action["proposal"]["terms"][0]["item_id"] = "changed"
    validation_result["ok"] = False
    raw_output["text"] = "changed"
    appended.parsed_action["proposal"]["terms"][0]["item_id"] = "changed-again"
    snapshot = logger.events
    snapshot[0].validation_result["ok"] = False

    stored = logger.events[0]
    assert stored.parsed_action["proposal"]["terms"][0]["item_id"] == "A"
    assert stored.validation_result["ok"] is True
    assert stored.raw_output == {"text": "raw"}


def test_invalid_action_logged():
    engine = _engine()
    proposal = _proposal()

    result = engine.step(Action("PROPOSE", proposal.proposal_id, proposal, actor="buyer"))

    assert result.error_code == "WRONG_TURN"
    events = engine.event_logger.events
    assert len(events) == 1
    assert events[0].event_type == "ACTION_ATTEMPT"
    assert events[0].validation_result["ok"] is False
    assert events[0].validation_result["error_code"] == "WRONG_TURN"


def test_private_summary_isolation():
    engine = _engine()
    proposal = _proposal("seller-only decision")
    engine.step(Action("PROPOSE", proposal.proposal_id, proposal))

    event = engine.event_logger.events[0]

    assert event.private_decision_summary == "seller-only decision"
    assert "decision_summary" not in event.parsed_action["proposal"]
    assert "decision_summary" not in engine.state.public_transcript[0]["proposal"]
    assert "seller-only decision" not in str(engine.state.public_transcript)


def test_sqlite_persistence(tmp_path):
    engine = _engine()
    proposal = _proposal()
    engine.step(Action("PROPOSE", proposal.proposal_id, proposal))
    engine.step(Action("ACCEPT", proposal.proposal_id))

    database = tmp_path / "runs.db"
    save_run_to_sqlite(
        "run-1", load_scenario("scenarios/shop_bundle.json"), engine.state.outcome,
        engine.event_logger.events, database,
    )
    saved = load_run_from_sqlite("run-1", database)

    assert saved["outcome_status"] == "AGREEMENT"
    assert len(saved["events"]) == len(engine.event_logger.events)
    assert [event["event_id"] for event in saved["events"]] == [1, 2, 3, 4]
    assert [event["round_number"] for event in saved["events"]] == [1, 1, 1, 1]
    assert "created_at" not in saved
    assert all("timestamp" not in event for event in saved["events"])
    assert saved["events"][0]["parsed_action"]["proposal"]["terms"][0]["item_id"] == "A"


def test_model_config_column_migrates_existing_runs_table(tmp_path):
    database = tmp_path / "old.db"
    with sqlite3.connect(database) as connection:
        connection.executescript("""
            CREATE TABLE runs (
                run_id TEXT PRIMARY KEY, scenario_id TEXT NOT NULL,
                max_rounds INTEGER NOT NULL, outcome_status TEXT,
                created_at TEXT NOT NULL, scenario_json TEXT NOT NULL,
                outcome_json TEXT
            );
            CREATE TABLE events (
                run_id TEXT NOT NULL, event_id INTEGER NOT NULL,
                timestamp TEXT NOT NULL, event_type TEXT NOT NULL, actor TEXT,
                raw_output_json TEXT, parsed_action_json TEXT,
                validation_result_json TEXT, state_transition_summary TEXT,
                private_decision_summary TEXT,
                PRIMARY KEY (run_id, event_id)
            );
        """)

    with pytest.raises(KeyError):
        load_run_from_sqlite("not-present", database)
    with sqlite3.connect(database) as connection:
        run_columns = {row[1] for row in connection.execute("PRAGMA table_info(runs)")}
        event_columns = {row[1] for row in connection.execute("PRAGMA table_info(events)")}
    assert {"condition_id", "model_config_json", "error_message"} <= run_columns
    assert {"metadata_json", "round_number"} <= event_columns
    assert "created_at" not in run_columns
    assert "timestamp" not in event_columns


def test_failed_run_persists_error_message(tmp_path):
    engine = _engine()
    database = tmp_path / "runs.db"
    save_run_to_sqlite(
        "run-error", load_scenario("scenarios/shop_bundle.json"), {"status": "ERROR"},
        engine.event_logger.events, database,
        error_message="Buyer agent failed: HTTP 401 Unauthorized",
    )
    saved = load_run_from_sqlite("run-error", database)

    assert saved["outcome_status"] == "ERROR"
    assert saved["error_message"] == "Buyer agent failed: HTTP 401 Unauthorized"


def test_jsonl_export_preserves_details(tmp_path):
    engine = _engine()
    proposal = Proposal(
        "bundle-1",
        [
            Term("purchase", "A", 1, 100, unit="piece"),
            Term("purchase", "B", 1, 60, unit="piece"),
        ],
        [Condition("discount_if_item_in_bundle", "A", 0.5, "B", 1)],
        "",
        {"A": Decimal("99.5"), "B": 60},
    )
    engine.event_logger.append(
        "ACTION_ATTEMPT",
        "seller",
        parsed_action={"proposal": proposal.to_dict()},
        validation_result=ValidationResult(False, "CONDITION_NOT_SATISFIED", "invalid").to_dict(),
    )

    output = tmp_path / "run.jsonl"
    export_run_to_jsonl("run-2", engine.event_logger.events, output)
    records = [json.loads(line) for line in output.read_text(encoding="utf-8").splitlines()]

    record = records[-1]
    assert record["run_id"] == "run-2"
    assert record["parsed_action"]["proposal"]["conditions"][0]["type"] == (
        "discount_if_item_in_bundle"
    )
    assert record["parsed_action"]["proposal"]["effective_prices"]["A"] == "99.5"
    assert record["validation_result"]["error_code"] == "CONDITION_NOT_SATISFIED"
    assert record["round_number"] == 1
    assert "timestamp" not in record


def test_decimal_prices_are_json_serializable_in_public_transcript():
    engine = _engine()
    proposal = Proposal(
        "decimal-1",
        [
            Term("purchase", "A", 1, 100.0, unit="piece"),
            Term("purchase", "B", 1, 60.0, unit="piece"),
        ],
        [Condition("discount_if_item_in_bundle", "A", 0.5, "B", 1)],
        "",
        {"A": 100.0, "B": 60.0},
    )

    state = engine.step(Action("PROPOSE", proposal.proposal_id, proposal))
    serialized = json.dumps(state.public_transcript)

    assert "99.5" in serialized
    assert json.loads(serialized)[0]["proposal"]["effective_prices"]["A"] == "99.5"
    assert json.loads(serialized)[0]["proposal"]["terms"][0]["unit_price"] == 100.0
    assert state.active_proposal.effective_prices["A"] == Decimal("99.5")


def test_read_only_database_skips_ddl_and_missing_db_stays_absent(tmp_path):
    from bargaining_platform.storage import _create_schema

    missing = tmp_path / "typo.db"
    with pytest.raises(KeyError):
        load_run_from_sqlite("run-1", missing)
    assert not missing.exists()

    engine = _engine()
    proposal = _proposal()
    engine.step(Action("PROPOSE", proposal.proposal_id, proposal))
    engine.step(Action("ACCEPT", proposal.proposal_id))
    database = tmp_path / "readonly.db"
    save_run_to_sqlite(
        "run-ro", load_scenario("scenarios/shop_bundle.json"), engine.state.outcome,
        engine.event_logger.events, database,
    )
    with sqlite3.connect(f"{database.as_uri()}?mode=ro", uri=True) as ro_connection:
        _create_schema(ro_connection)
    assert load_run_from_sqlite("run-ro", database)["outcome_status"] == "AGREEMENT"
