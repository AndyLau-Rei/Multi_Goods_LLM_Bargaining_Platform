"""Unit tests for Stage 2 batch_runner controls (max_reps, models filter, circuit breaker)."""

from __future__ import annotations

import json
import pytest

from bargaining_platform.model_adapter import AdapterError, BaseLLMAdapter, GenerationResult, MockLLMAdapter
from bargaining_platform.storage import load_run_from_sqlite, replay_run
from research.exp_framework.batch_runner import cell_condition_id, run_batch
from research.exp_framework.runner_ext import run_experiment_negotiation
from research.exp_framework.scenarios import load_research_scenario


def _offer() -> str:
    return json.dumps({
        "action_type": "PROPOSE",
        "proposal": {
            "terms": [
                {"type": "purchase", "item_id": "A", "quantity": 3, "unit_price": 110, "unit": "piece"},
                {"type": "purchase", "item_id": "B", "quantity": 4, "unit_price": 40, "unit": "piece"},
            ],
            "conditions": [],
            "decision_summary": "net bundle",
        },
    })


def _accept() -> str:
    return json.dumps({"action_type": "ACCEPT", "proposal": None})


class _ErrAdapter(BaseLLMAdapter):
    def generate(self, prompt, action_schema):
        raise AdapterError("HTTP 429")


def test_max_reps_wave1_to_wave2_resume_and_models_filter(tmp_path):
    db_path = tmp_path / "waves.db"
    cfg = {
        "namespace": "waves",
        "repetitions": 4,
        "db_path": str(db_path),
        "matrix": {
            "zopas": ["wide_zopa"],
            "info_levels": ["asymmetric"],
            "contract_arms": ["net_bundle"],
            "max_rounds": [8],
            "model_pairs": [["m1", "m1"], ["m2", "m2"]],
        },
    }

    def builder(_s, _b, _cell):
        return {"seller": MockLLMAdapter([_offer()]), "buyer": MockLLMAdapter([_accept()])}, None

    with pytest.raises(ValueError, match="No cells matched"):
        run_batch(cfg, adapter_builder=builder, models=["nonexistent"], skip_health_check=True)

    w1 = run_batch(cfg, adapter_builder=builder, models=["m1"], max_reps=2, skip_health_check=True)
    assert w1["total_jobs"] == 2
    assert w1["executed"] == 2
    assert w1["replay_audit"]["replay_verified_runs"] == 2

    w2 = run_batch(cfg, adapter_builder=builder, models=["m1"], max_reps=4, skip_health_check=True)
    assert w2["total_jobs"] == 4
    assert w2["skipped_completed"] == 2
    assert w2["executed"] == 2
    assert w2["replay_audit"]["replay_verified_runs"] == 4


def test_circuit_breaker_halts_remaining_jobs(tmp_path):
    db_path = tmp_path / "breaker.db"
    cfg = {
        "namespace": "breaker",
        "repetitions": 5,
        "db_path": str(db_path),
        "cells": [{
            "zopa": "wide_zopa",
            "info_level": "asymmetric",
            "contract_arm": "net_bundle",
            "max_rounds": 8,
            "seller_model": "m1",
            "buyer_model": "m1",
        }],
    }

    def err_builder(_s, _b, _cell):
        return {"seller": _ErrAdapter(), "buyer": MockLLMAdapter([_accept()])}, None

    res = run_batch(
        cfg,
        adapter_builder=err_builder,
        max_workers=1,
        max_consecutive_errors=2,
        skip_health_check=True,
    )
    assert res["circuit_breaker_triggered"] is True
    assert res["errors"] == 2
    assert res["aborted"] == 3
    assert res["executed"] == 2


def test_cell_condition_id_generation_params_backward_compatibility():
    base = {
        "zopa": "wide_zopa",
        "info_level": "asymmetric",
        "contract_arm": "net_bundle",
        "max_rounds": 8,
        "seller_model": "deepseek-chat",
        "buyer_model": "deepseek-chat",
    }
    cid_none = cell_condition_id(base, "ns")
    cid_empty = cell_condition_id({**base, "generation_params": {}}, "ns")
    cid_with_params = cell_condition_id(
        {**base, "generation_params": {"temperature": 0.7, "max_tokens": 1024}},
        "ns",
    )
    assert cid_none == cid_empty
    assert cid_with_params != cid_none


def test_batch_runner_generation_params_override_resume_and_health_check(tmp_path, monkeypatch):
    db_path = tmp_path / "hp_batch.db"
    cfg = {
        "namespace": "hp_batch",
        "repetitions": 1,
        "db_path": str(db_path),
        "generation_params": {"temperature": 0.7, "max_tokens": 1024, "enable_thinking": False},
        "cells": [{
            "zopa": "wide_zopa",
            "info_level": "asymmetric",
            "contract_arm": "net_bundle",
            "max_rounds": 8,
            "seller_model": "m1",
            "buyer_model": "m1",
        }],
    }
    seen_params: list[dict | None] = []

    def builder(_s, _b, cell):
        seen_params.append(cell.get("generation_params"))
        return {"seller": MockLLMAdapter([_offer()]), "buyer": MockLLMAdapter([_accept()])}, None

    first = run_batch(cfg, adapter_builder=builder, skip_health_check=True)
    assert first["executed"] == 1
    assert seen_params[-1] == {"temperature": 0.7, "max_tokens": 1024, "enable_thinking": False}

    # Different temperature override produces a distinct condition_id and executes fresh.
    second = run_batch(
        cfg,
        adapter_builder=builder,
        skip_health_check=True,
        generation_params={"temperature": 0.2},
    )
    assert second["executed"] == 1
    assert second["skipped_completed"] == 0
    assert seen_params[-1] == {"temperature": 0.2, "max_tokens": 1024, "enable_thinking": False}
    assert second["replay_audit"]["replay_verified_runs"] == 2

    # Verify health_check forwarding when adapter_builder is None.
    health_calls: list[tuple[list[str], dict | None]] = []

    def fake_assert_healthy(aliases, *, timeout=None, generation_params=None):
        health_calls.append((list(aliases), generation_params))
        return []

    monkeypatch.setattr("research.exp_framework.batch_runner.assert_models_healthy", fake_assert_healthy)
    monkeypatch.setattr(
        "research.exp_framework.batch_runner.create_provider_role_adapters",
        lambda _s, _b, timeout=None, generation_params=None: (
            {"seller": MockLLMAdapter([_offer()]), "buyer": MockLLMAdapter([_accept()])},
            {"generation_params": generation_params},
        ),
    )
    third = run_batch(cfg, generation_params={"temperature": 0.5})
    assert third["executed"] == 1
    assert health_calls == [(["m1", "m1"], {"temperature": 0.5, "max_tokens": 1024, "enable_thinking": False})]


def test_runner_ext_persists_reasoning_tokens_in_event_metadata(tmp_path):
    class _ReasoningMock(BaseLLMAdapter):
        def __init__(self, text: str, reasoning_tokens: int | None):
            self._text = text
            self._reasoning_tokens = reasoning_tokens

        def generate(self, prompt, action_schema):
            meta = {"model_version": "mock-r", "prompt_tokens": 10, "completion_tokens": 5, "latency_ms": 1.0}
            if self._reasoning_tokens is not None:
                meta["reasoning_tokens"] = self._reasoning_tokens
            return GenerationResult(self._text, meta)

    db_path = tmp_path / "reasoning.db"
    scenario = load_research_scenario("wide_zopa_multi")
    eng = run_experiment_negotiation(
        scenario,
        {
            "seller": _ReasoningMock(_offer(), 42),
            "buyer": _ReasoningMock(_accept(), None),
        },
        info_level="asymmetric",
        contract_arm="net_bundle",
        run_id="run-reasoning",
        db_path=db_path,
    )
    assert eng.state.outcome.status == "AGREEMENT"
    persisted = load_run_from_sqlite("run-reasoning", db_path)
    seller_attempt = next(
        e for e in persisted["events"]
        if e["event_type"] == "ACTION_ATTEMPT" and e["actor"] == "seller"
    )
    assert seller_attempt["metadata"]["reasoning_tokens"] == 42
    replay_run("run-reasoning", db_path)
