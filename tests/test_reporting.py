"""Tests for the dataset, tables, and Chinese Markdown report."""

import csv
import json

import pytest

from bargaining_platform.context import load_context
from bargaining_platform.engine import NegotiationEngine
from bargaining_platform.models import Action, Condition, Proposal, Term
from bargaining_platform.reporting import (
    build_dataset,
    build_suggestions,
    condition_summary_rows,
    data_sufficiency_rows,
    failure_breakdown_rows,
    generate_report,
    normal_ci,
    run_level_rows,
    wilson_interval,
)
from bargaining_platform.scenario import load_scenario
from bargaining_platform.storage import EventLogger, save_run_to_sqlite


CONDITION_A = "condition-aaaa1111"
CONDITION_B = "condition-bbbb2222"


def _scenario():
    scenario = load_scenario("scenarios/shop_bundle.json")
    scenario["private_profiles"]["seller"]["reservation_utility"] = 0
    scenario["private_profiles"]["buyer"]["reservation_utility"] = 0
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


def _save_concession_bundle_agreement(db_path, run_id, scenario, condition_id):
    first = Proposal(
        "bundle-first",
        [Term("purchase", "A", 1, 120, unit="piece")],
        [], "", {"A": 120},
    )
    counter = Proposal(
        "bundle-counter",
        [
            Term("purchase", "A", 1, 120, unit="piece"),
            Term("purchase", "B", 1, 60, unit="piece"),
        ],
        [Condition("discount_if_item_in_bundle", "A", 20, "B", 1)],
        "", {"A": 120, "B": 60},
    )
    final = Proposal(
        "bundle-final",
        [
            Term("purchase", "A", 1, 125, unit="piece"),
            Term("purchase", "B", 1, 65, unit="piece"),
        ],
        [Condition("discount_if_item_in_bundle", "A", 20, "B", 1)],
        "", {"A": 125, "B": 65},
    )
    engine = NegotiationEngine(scenario)
    engine.step(Action("PROPOSE", first.proposal_id, first))
    engine.step(Action("COUNTER", first.proposal_id, counter))
    engine.step(Action("COUNTER", counter.proposal_id, final))
    engine.step(Action("ACCEPT", final.proposal_id))
    save_run_to_sqlite(
        run_id,
        scenario,
        engine.state.outcome,
        engine.event_logger.events,
        db_path,
        condition_id=condition_id,
    )


def _save_outcome(db_path, run_id, scenario, condition_id, status, events=(), error_message=None):
    save_run_to_sqlite(
        run_id,
        scenario,
        {"status": status},
        list(events),
        db_path,
        condition_id=condition_id,
        error_message=error_message,
    )


def _populate(db_path) -> None:
    scenario = _scenario()
    _save_agreement(db_path, "a-1", scenario, CONDITION_A)
    _save_agreement(db_path, "a-2", scenario, CONDITION_A)
    _save_outcome(db_path, "a-3", scenario, CONDITION_A, "MAX_ROUNDS")

    _save_outcome(db_path, "b-1", scenario, CONDITION_B, "NO_DEAL")
    logger = EventLogger()
    logger.append(
        "ACTION_ATTEMPT",
        "buyer",
        parsed_action={"action_type": "PROPOSE"},
        validation_result={"ok": False, "error_code": "SCHEMA_VIOLATION"},
        round_number=1,
    )
    _save_outcome(db_path, "b-2", scenario, CONDITION_B, "INVALID_ACTION", logger.events)
    _save_outcome(db_path, "b-3", scenario, CONDITION_B, "ERROR", error_message="provider failed")


@pytest.fixture()
def dataset(tmp_path):
    db_path = tmp_path / "runs.db"
    _populate(db_path)
    return build_dataset(load_context(db_path))


def test_wilson_and_normal_intervals():
    assert wilson_interval(0, 0) == (None, None)
    low, high = wilson_interval(10, 10)
    assert high == pytest.approx(1.0)
    assert 0.6 < low < 0.75
    assert normal_ci([1.0]) is None
    low, high = normal_ci([0.0, 2.0])
    assert low < 1.0 < high


def test_condition_summary_rates_and_wilson_bounds(dataset):
    rows = {row["group"]: row for row in condition_summary_rows(dataset)}
    row = rows[CONDITION_A]
    assert row["run_count"] == 3
    assert row["agreement_count"] == 2
    assert row["agreement_rate"] == pytest.approx(2 / 3, abs=1e-4)
    assert row["timeout_rate"] == pytest.approx(1 / 3, abs=1e-4)
    assert row["agreement_ci_low"] == pytest.approx(0.2077, abs=1e-3)
    assert row["agreement_ci_high"] == pytest.approx(0.9385, abs=1e-3)
    assert row["average_buyer_utility"] == pytest.approx(30.0)
    assert row["average_seller_utility"] == pytest.approx(30.0)
    assert row["gft"] == pytest.approx(60.0)
    assert row["hard_constraint_compliance_rate"] == pytest.approx(1.0)
    assert row["fully_compliant_rate"] == pytest.approx(1.0)
    assert row["concession_rate"] is None

    other = rows[CONDITION_B]
    assert other["agreement_rate"] == pytest.approx(0.0)
    assert other["error_rate"] == pytest.approx(1 / 3, abs=1e-4)
    assert other["invalid_action_rate"] == pytest.approx(1 / 3, abs=1e-4)


def test_failure_breakdown_classifies_events(dataset):
    rows = failure_breakdown_rows(dataset)
    by_key = {(row["group"], row["category"]): row for row in rows}
    assert by_key[(CONDITION_A, "timeout")]["count"] == 1
    assert by_key[(CONDITION_A, "timeout")]["per_run"] == pytest.approx(1 / 3, abs=1e-4)
    assert by_key[(CONDITION_B, "parser_error")]["count"] == 1
    assert by_key[(CONDITION_B, "parser_error")]["per_run"] == pytest.approx(1 / 3, abs=1e-4)


def test_run_level_rows_cover_every_run(dataset):
    rows = run_level_rows(dataset)
    assert len(rows) == 6
    assert {row["run_id"] for row in rows} == {"a-1", "a-2", "a-3", "b-1", "b-2", "b-3"}
    for key in (
        "group", "condition_id", "status", "rounds", "retries", "failure_total",
        "action_attempts", "hard_constraint_violations", "concession_pairs",
        "concession_count", "bundle_composition",
    ):
        assert key in rows[0]
    errors = [row for row in rows if row["status"] == "ERROR"]
    assert len(errors) == 1


def test_run_csv_only_scores_agreements(tmp_path):
    db = tmp_path / "mixed.db"
    scenario = _scenario()
    _save_agreement(db, "agreed", scenario, CONDITION_A)
    engine = NegotiationEngine(scenario)
    proposal = Proposal("p", [Term("purchase", "A", 1, 120, "piece")], [], "", {"A": 120})
    engine.step(Action("PROPOSE", "p", proposal))
    engine.step(Action("WALK_AWAY"))
    _save_outcome(db, "walk", scenario, CONDITION_A, "NO_DEAL", engine.event_logger.events)
    generate_report(db, tmp_path / "report", render_figures=False)
    with (tmp_path / "report" / "tables" / "run_level.csv").open(encoding="utf-8-sig", newline="") as stream:
        rows = {row["run_id"]: row for row in csv.DictReader(stream)}
    assert float(rows["agreed"]["npb"]) == 0
    for key in ("gft", "npb", "ir", "discount_size", "price_to_value_ratio"):
        assert rows["walk"][key] == ""


def test_data_sufficiency_flags_small_groups(dataset):
    rows = data_sufficiency_rows(dataset)
    assert {row["conclusion"] for row in rows} == {"sample_too_small"}
    assert all(row["ci_width"] is not None for row in rows)


def test_suggestions_follow_triggered_evidence(dataset):
    rules = {suggestion["rule"] for suggestion in build_suggestions(dataset)}
    assert "R1 sample size" in rules
    assert "R4 timeout" in rules
    assert "R6 provider errors" in rules
    assert "R10 single model pair" in rules


def test_null_condition_id_falls_back_to_inferred_label(tmp_path):
    db_path = tmp_path / "legacy.db"
    _save_agreement(db_path, "legacy-1", _scenario(), None)
    dataset = build_dataset(load_context(db_path))
    assert dataset["runs"][0]["label"] == "inferred: shop-v1"
    assert dataset["groups"][0]["label_source"] == "inferred"


def test_report_contains_every_section_and_relative_link(tmp_path):
    db_path = tmp_path / "runs.db"
    _populate(db_path)
    result = generate_report(db_path, tmp_path / "report", render_figures=False)

    assert result["report"].name == "report.md"
    text = result["report"].read_text(encoding="utf-8")
    headings = (
        "## 1. 实验上下文",
        "## 2. 数据概况",
        "## 3. 样本量与置信度",
        "## 4. 结局分布与成交效率",
        "## 5. 效用与分配公平",
        "## 6. 过程指标与失败类型",
        "## 7. 打包与条件折扣",
        "## 8. 因子响应",
        "## 9. 自动候选建议",
        "## 10. 图表与表格索引",
    )
    for heading in headings:
        assert heading in text
    assert "tables/condition_summary.csv" in text
    assert "tables/run_level.csv" in text
    assert (tmp_path / "report" / "tables" / "condition_summary.csv").exists()
    assert (tmp_path / "report" / "tables" / "experiment_coverage.csv").exists()


def test_report_includes_compliance_concessions_and_bundle_composition(tmp_path):
    db_path = tmp_path / "runs.db"
    _populate(db_path)
    _save_concession_bundle_agreement(db_path, "bundle-1", _scenario(), CONDITION_A)
    result = generate_report(db_path, tmp_path / "report", render_figures=False)

    text = result["report"].read_text(encoding="utf-8")
    assert "硬约束合规率" in text
    assert "让步行为" in text
    assert "A×1+B×1" in text

    tables = tmp_path / "report" / "tables"
    with (tables / "compliance.csv").open(encoding="utf-8", newline="") as stream:
        compliance = {row["group"]: row for row in csv.DictReader(stream)}
    row = compliance[CONDITION_A]
    assert row["action_attempts"] == "8"
    assert row["hard_constraint_violation_count"] == "0"
    assert row["hard_constraint_compliance_rate"] == "1.0"

    with (tables / "concessions.csv").open(encoding="utf-8", newline="") as stream:
        concessions = {row["group"]: row for row in csv.DictReader(stream)}
    row = concessions[CONDITION_A]
    assert row["concession_pairs"] == "1"
    assert row["concession_count"] == "1"
    assert row["concession_rate"] == "1.0"
    assert row["average_concession_size"] == "25.0"
    assert row["average_seller_concession"] == "25.0"
    assert row["average_buyer_concession"] == ""

    with (tables / "bundle_composition.csv").open(encoding="utf-8", newline="") as stream:
        compositions = list(csv.DictReader(stream))
    assert len(compositions) == 1
    assert compositions[0]["group"] == CONDITION_A
    assert compositions[0]["composition"] == "A×1+B×1"
    assert compositions[0]["item_count"] == "2"
    assert compositions[0]["total_units"] == "2"
    assert compositions[0]["discounted_items"] == "A"
    assert compositions[0]["condition_count"] == "1"
    assert compositions[0]["agreement_count"] == "1"
    assert compositions[0]["share"] == "1.0"


def test_unrun_conditions_are_marked_not_scored(tmp_path):
    db_path = tmp_path / "runs.db"
    _populate(db_path)
    config = {
        "repetitions": 1,
        "scenario_path": "scenarios/shop_bundle.json",
        "variations": [{"max_rounds": 6}],
    }
    config_path = tmp_path / "experiment_unrun.json"
    config_path.write_text(json.dumps(config), encoding="utf-8")

    result = generate_report(
        db_path,
        tmp_path / "report",
        config_paths=[config_path],
        render_figures=False,
    )
    text = result["report"].read_text(encoding="utf-8")
    assert "not_run" in text
    coverage = (tmp_path / "report" / "tables" / "experiment_coverage.csv").read_text(
        encoding="utf-8"
    )
    assert "not_run" in coverage
    assert "orphan" in coverage
    # The unrun variation must not appear as a scored group.
    assert not any("experiment_unrun" in group for group in result["groups"])


def test_build_dataset_filters_metrics_query_by_condition_ids(tmp_path, monkeypatch):
    from bargaining_platform import reporting as reporting_module

    db_path = tmp_path / "runs.db"
    _populate(db_path)
    seen = []
    original = reporting_module.collect_run_metrics

    def spy_collect(*args, **kwargs):
        records = original(*args, **kwargs)
        seen.append([record["run_id"] for record in records])
        return records

    monkeypatch.setattr(reporting_module, "collect_run_metrics", spy_collect)
    dataset = build_dataset(
        load_context(db_path, condition_ids=[CONDITION_A]),
        condition_ids=[CONDITION_A],
    )

    assert [run["run_id"] for run in dataset["runs"]] == ["a-1", "a-2", "a-3"]
    assert seen == [["a-1", "a-2", "a-3"]]

    empty = build_dataset(
        load_context(db_path, condition_ids=["condition-missing"]),
        condition_ids=["condition-missing"],
    )
    assert empty["runs"] == []
    assert len(seen) == 1
