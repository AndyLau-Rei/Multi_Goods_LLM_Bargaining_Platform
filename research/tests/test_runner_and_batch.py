"""Unit tests for runner_ext.py, health_check.py, and batch_runner.py."""

from __future__ import annotations

import json
import sqlite3
from contextlib import closing

import pytest

from bargaining_platform.model_adapter import AdapterError, BaseLLMAdapter, MockLLMAdapter
from bargaining_platform.storage import load_run_from_sqlite, replay_run
from research.exp_framework.batch_runner import expand_batch_cells, run_batch
from research.exp_framework.health_check import HealthCheckError, assert_models_healthy
from research.exp_framework.runner_ext import experiment_action_schema, run_experiment_negotiation
from research.exp_framework.scenarios import load_research_scenario


def _propose_json(
    *,
    action_type: str = "PROPOSE",
    price_a: int = 120,
    price_b: int = 40,
    conditions: list[dict] | None = None,
) -> str:
    return json.dumps({
        "action_type": action_type,
        "proposal": {
            "terms": [
                {"type": "purchase", "item_id": "A", "quantity": 3, "unit_price": price_a, "unit": "piece"},
                {"type": "purchase", "item_id": "B", "quantity": 4, "unit_price": price_b, "unit": "piece"},
            ],
            "conditions": conditions or [],
            "decision_summary": "bundle offer",
        },
    })


def _accept_json() -> str:
    return json.dumps({"action_type": "ACCEPT", "proposal": None})


class _FailingAdapter(BaseLLMAdapter):
    def generate(self, prompt, action_schema):
        raise AdapterError("HTTP 401 Unauthorized")


def test_cond_discount_and_net_bundle_payoff_equivalence_and_replay(tmp_path):
    db_path = tmp_path / "equiv.db"
    scenario = load_research_scenario("wide_zopa_multi")

    cond_offer = _propose_json(
        price_a=130,
        price_b=40,
        conditions=[{
            "type": "discount_if_item_in_bundle",
            "discounted_item_id": "A",
            "discount_per_unit": 20,
            "required_item_id": "B",
            "minimum_required_quantity": 4,
        }],
    )
    eng_cond = run_experiment_negotiation(
        scenario,
        {
            "seller": MockLLMAdapter([cond_offer]),
            "buyer": MockLLMAdapter([_accept_json()]),
        },
        info_level="semi_symmetric",
        contract_arm="cond_discount",
        run_id="run-cond",
        db_path=db_path,
    )

    net_offer = _propose_json(price_a=110, price_b=40, conditions=[])
    eng_net = run_experiment_negotiation(
        scenario,
        {
            "seller": MockLLMAdapter([net_offer]),
            "buyer": MockLLMAdapter([_accept_json()]),
        },
        info_level="semi_symmetric",
        contract_arm="net_bundle",
        run_id="run-net",
        db_path=db_path,
    )

    assert eng_cond.state.outcome.status == "AGREEMENT"
    assert eng_net.state.outcome.status == "AGREEMENT"
    assert eng_cond.state.outcome.utility_metrics == eng_net.state.outcome.utility_metrics

    persisted = load_run_from_sqlite("run-net", db_path)
    assert persisted["model_config"]["experiment_meta"]["contract_arm"] == "net_bundle"
    assert persisted["model_config"]["experiment_meta"]["info_level"] == "semi_symmetric"
    assert "bundle_rules" in persisted["prompts"][0]["prompt"][0]["content"]

    replay_run("run-cond", db_path)
    replay_run("run-net", db_path)


def test_net_bundle_condition_guards_and_replay(tmp_path):
    db_path = tmp_path / "guards.db"
    scenario = load_research_scenario("wide_zopa_multi")

    positive_cond = _propose_json(
        price_a=130,
        price_b=40,
        conditions=[{
            "type": "discount_if_item_in_bundle",
            "discounted_item_id": "A",
            "discount_per_unit": 20,
            "required_item_id": "B",
            "minimum_required_quantity": 4,
        }],
    )
    zero_cond = _propose_json(
        price_a=110,
        price_b=40,
        conditions=[{
            "type": "discount_if_item_in_bundle",
            "discounted_item_id": "A",
            "discount_per_unit": 0,
            "required_item_id": "B",
            "minimum_required_quantity": 4,
        }],
    )
    valid_net = _propose_json(price_a=110, price_b=40, conditions=[])

    eng = run_experiment_negotiation(
        scenario,
        {
            "seller": MockLLMAdapter([positive_cond, zero_cond, valid_net]),
            "buyer": MockLLMAdapter([_accept_json()]),
        },
        info_level="asymmetric",
        contract_arm="net_bundle",
        run_id="run-guard-recover",
        db_path=db_path,
    )
    assert eng.state.outcome.status == "AGREEMENT"
    persisted = load_run_from_sqlite("run-guard-recover", db_path)
    assert persisted["model_config"]["experiment_meta"]["condition_interceptions"] == 1
    assert persisted["prompts"][0]["prompt"][0]["role"] == "system"
    replay_run("run-guard-recover", db_path)

    # Interception on turn 1 must preserve the initial system prompt in prompts table.
    eng_first = run_experiment_negotiation(
        scenario,
        {
            "seller": MockLLMAdapter([zero_cond, valid_net]),
            "buyer": MockLLMAdapter([_accept_json()]),
        },
        info_level="asymmetric",
        contract_arm="net_bundle",
        run_id="run-guard-turn1",
        db_path=db_path,
    )
    assert eng_first.state.outcome.status == "AGREEMENT"
    persisted_first = load_run_from_sqlite("run-guard-turn1", db_path)
    assert persisted_first["prompts"][0]["prompt"][0]["role"] == "system"
    replay_run("run-guard-turn1", db_path)

    # Alternating positive_cond and zero_cond exhausts at 5 total consecutive invalid attempts.
    with pytest.raises(RuntimeError, match="no-condition contract arm"):
        run_experiment_negotiation(
            scenario,
            {
                "seller": MockLLMAdapter([positive_cond, zero_cond, positive_cond, zero_cond, zero_cond]),
                "buyer": MockLLMAdapter([_accept_json()]),
            },
            info_level="asymmetric",
            contract_arm="net_bundle",
            run_id="run-guard-exhaust",
            db_path=db_path,
        )
    failed = load_run_from_sqlite("run-guard-exhaust", db_path)
    assert failed["outcome_status"] == "ERROR"
    replay_run("run-guard-exhaust", db_path)


def test_health_check_pass_and_fail():
    res = assert_models_healthy(
        ["m1", "m1"],
        adapter_factory=lambda _alias: MockLLMAdapter(['```json\n{"ok": true}\n```']),
    )
    assert len(res) == 1
    assert res[0]["ok"] is True

    with pytest.raises(HealthCheckError, match="bad-model"):
        assert_models_healthy(
            ["good-model", "bad-model"],
            adapter_factory=lambda alias: (
                MockLLMAdapter(['{"ok": true}']) if alias == "good-model" else _FailingAdapter()
            ),
        )


def test_expand_batch_cells_54():
    cells = expand_batch_cells({
        "matrix": {
            "zopas": ["wide_zopa", "impasse", "trap"],
            "info_levels": ["symmetric", "semi_symmetric", "asymmetric"],
            "contract_arms": ["cond_discount", "net_bundle", "single_only"],
            "max_rounds": [8, 16],
            "model_pairs": [["deepseek-chat", "deepseek-chat"]],
        }
    })
    assert len(cells) == 54


def test_batch_runner_resume_retry_errors_and_parallel(tmp_path):
    db_path = tmp_path / "batch.db"
    cfg = {
        "namespace": "test_batch",
        "repetitions": 2,
        "db_path": str(db_path),
        "cells": [{
            "zopa": "wide_zopa",
            "info_level": "asymmetric",
            "contract_arm": "net_bundle",
            "max_rounds": 8,
            "seller_model": "mock-s",
            "buyer_model": "mock-b",
        }],
    }

    fail_first = {"flag": True}

    def builder(_s, _b, _cell):
        if fail_first["flag"]:
            fail_first["flag"] = False
            return {"seller": _FailingAdapter(), "buyer": MockLLMAdapter([_accept_json()])}, None
        return {
            "seller": MockLLMAdapter([_propose_json(price_a=110, price_b=40)]),
            "buyer": MockLLMAdapter([_accept_json()]),
        }, None

    first = run_batch(cfg, adapter_builder=builder, max_workers=1, skip_health_check=True)
    assert first["executed"] == 2
    assert first["errors"] == 1
    assert first["replay_audit"]["replay_verified_runs"] == 1

    # Resume without retry_errors skips both completed and error runs.
    resumed = run_batch(cfg, adapter_builder=builder, max_workers=1, skip_health_check=True)
    assert resumed["executed"] == 0
    assert resumed["skipped_completed"] == 1
    assert resumed["skipped_errors"] == 1

    # Retry errors re-runs only the failed rep while preserving the original ERROR row.
    retried = run_batch(
        cfg,
        adapter_builder=builder,
        max_workers=2,
        retry_errors=True,
        skip_health_check=True,
    )
    assert retried["executed"] == 1
    assert retried["errors"] == 0
    assert retried["skipped_completed"] == 1
    assert retried["replay_audit"]["replay_verified_runs"] == 2

    with closing(sqlite3.connect(db_path)) as conn:
        statuses = [
            row[0]
            for row in conn.execute("SELECT outcome_status FROM runs ORDER BY run_id").fetchall()
        ]
    assert statuses.count("ERROR") == 1
    assert statuses.count("AGREEMENT") == 2


def test_effective_prices_omitted_from_schema_history_and_net_bundle_public_msg(tmp_path):
    for arm in ("cond_discount", "net_bundle", "single_only"):
        schema = experiment_action_schema(arm)
        assert "effective_prices" not in schema["properties"]["proposal"]["properties"]

    seen_messages: dict[str, list[list[dict]]] = {"seller": [], "buyer": []}

    class _RecordingMock(MockLLMAdapter):
        def __init__(self, role: str, responses: list[str]):
            super().__init__(responses)
            self._role = role

        def generate(self, prompt, action_schema):
            seen_messages[self._role].append(list(prompt))
            return super().generate(prompt, action_schema)

    db_path = tmp_path / "ep_clean.db"
    scenario = load_research_scenario("wide_zopa_multi")
    eng = run_experiment_negotiation(
        scenario,
        {
            "seller": _RecordingMock("seller", [_propose_json(price_a=120, price_b=40), _accept_json()]),
            "buyer": _RecordingMock("buyer", [_propose_json(action_type="COUNTER", price_a=110, price_b=40)]),
        },
        info_level="asymmetric",
        contract_arm="net_bundle",
        run_id="run-ep-net",
        db_path=db_path,
    )
    assert eng.state.outcome.status == "AGREEMENT"
    seller_turn2 = seen_messages["seller"][1]
    assert all("effective_prices" not in m["content"] for m in seller_turn2 if m["role"] != "system")
    assert all("effective_prices" not in m["content"] for m in seen_messages["buyer"][0] if m["role"] != "system")
    replay_run("run-ep-net", db_path)
