"""Unit tests for Stage 2 batch_runner controls (max_reps, models filter, circuit breaker)."""

from __future__ import annotations

import json
import pytest

from bargaining_platform.model_adapter import AdapterError, BaseLLMAdapter, MockLLMAdapter
from research.exp_framework.batch_runner import run_batch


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
