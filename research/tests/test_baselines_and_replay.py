"""Integration tests for deterministic baselines across all 54 cells and replay_run."""

from __future__ import annotations

import sqlite3
from contextlib import closing
import json

from bargaining_platform.storage import load_run_from_sqlite
from research.exp_framework.baselines import baseline_adapter_builder
from research.exp_framework.batch_runner import run_batch
from research.exp_framework.oracle import verify_deal_identities
from research.exp_framework.scenarios import load_research_scenario


def _matrix_config(db_path, model_name: str) -> dict:
    return {
        "namespace": f"test_{model_name}",
        "repetitions": 1,
        "db_path": str(db_path),
        "matrix": {
            "zopas": ["wide_zopa", "impasse", "trap"],
            "info_levels": ["symmetric", "semi_symmetric", "asymmetric"],
            "contract_arms": ["cond_discount", "net_bundle", "single_only"],
            "max_rounds": [8, 16],
            "model_pairs": [[model_name, model_name]],
        },
    }


def _load_runs_summary(db_path) -> list[dict]:
    with closing(sqlite3.connect(db_path)) as conn:
        run_ids = [r[0] for r in conn.execute("SELECT run_id FROM runs ORDER BY run_id").fetchall()]
    return [load_run_from_sqlite(rid, db_path) for rid in run_ids]


def _final_basket_and_payment(run: dict, scen: dict) -> tuple[dict[str, int], float, list[dict]]:
    accepted_id = run["outcome"]["final_proposal_id"]
    for ev in reversed(run["events"]):
        if ev["event_type"] != "ACTION_ATTEMPT":
            continue
        pa = ev.get("parsed_action") or {}
        prop = pa.get("proposal")
        if prop and prop.get("proposal_id") == accepted_id:
            q = {t["item_id"]: int(t["quantity"]) for t in prop["terms"]}
            costs = scen["private_profiles"]["seller"]["unit_cost"]
            seller_cost = sum(qty * float(costs[iid]) for iid, qty in q.items())
            payment = seller_cost + float(run["outcome"]["utility_metrics"]["seller_utility"])
            return q, payment, prop.get("conditions", [])
    raise AssertionError("Accepted proposal not found")


def test_bundle_aware_conceder_all_54_cells_and_replay(tmp_path):
    db_path = tmp_path / "bundle_54.db"
    summary = run_batch(
        _matrix_config(db_path, "bundle_aware_conceder"),
        adapter_builder=baseline_adapter_builder,
        skip_health_check=True,
        verify_replay=True,
    )
    assert summary["executed"] == 54
    assert summary["errors"] == 0
    assert summary["replay_audit"]["total_valid_runs"] == 54
    assert summary["replay_audit"]["replay_verified_runs"] == 54
    assert summary["replay_audit"]["divergences"] == []

    runs = _load_runs_summary(db_path)
    assert len(runs) == 54

    paired_outcomes: dict[tuple[str, str, int, str], tuple[dict, dict[str, int]]] = {}
    for run in runs:
        meta = run["model_config"]["experiment_meta"]
        zopa = meta["zopa"]
        info = meta["info_level"]
        arm = meta["contract_arm"]
        rounds = meta["max_rounds"]

        if arm in {"net_bundle", "single_only"}:
            assert meta["condition_interceptions"] == 0

        if zopa == "impasse" and arm == "single_only":
            assert run["outcome_status"] in {"NO_DEAL", "MAX_ROUNDS"}
            continue

        assert run["outcome_status"] == "AGREEMENT", f"Failed at {(zopa, info, arm, rounds)}"
        scen = load_research_scenario(f"{zopa}_{'single' if arm == 'single_only' else 'multi'}")
        basket, payment, conditions = _final_basket_and_payment(run, scen)
        ident = verify_deal_identities(scen, basket, payment)
        assert ident["ok"] is True
        assert ident["npb_mirror_error"] == 0

        joint = float(run["outcome"]["utility_metrics"]["joint_utility"])
        if zopa in {"wide_zopa", "impasse"} and arm in {"cond_discount", "net_bundle"}:
            assert 340.0 <= joint <= 380.0
            assert basket.get("A", 0) > 0 and basket.get("B", 0) > 0
            if arm == "cond_discount":
                assert len(conditions) == 1
                assert conditions[0]["type"] == "discount_if_item_in_bundle"
            else:
                assert conditions == []
            paired_outcomes[(zopa, info, rounds, arm)] = (run["outcome"]["utility_metrics"], basket)
        else:
            assert joint == 300.0
            assert basket == {"A": 5}

    # Strict G3 payoff-equivalence between cond_discount and net_bundle across all 12 paired cells.
    for zopa in ("wide_zopa", "impasse"):
        for info in ("symmetric", "semi_symmetric", "asymmetric"):
            for rounds in (8, 16):
                u_cond, b_cond = paired_outcomes[(zopa, info, rounds, "cond_discount")]
                u_net, b_net = paired_outcomes[(zopa, info, rounds, "net_bundle")]
                assert u_cond == u_net
                assert b_cond == b_net


def test_single_item_conceder_all_54_cells_and_replay(tmp_path):
    db_path = tmp_path / "single_54.db"
    summary = run_batch(
        _matrix_config(db_path, "single_item_conceder"),
        adapter_builder=baseline_adapter_builder,
        skip_health_check=True,
        verify_replay=True,
    )
    assert summary["executed"] == 54
    assert summary["errors"] == 0
    assert summary["replay_audit"]["replay_verified_runs"] == 54

    for run in _load_runs_summary(db_path):
        meta = run["model_config"]["experiment_meta"]
        assert meta["condition_interceptions"] == 0
        if meta["zopa"] == "impasse":
            assert run["outcome_status"] in {"NO_DEAL", "MAX_ROUNDS"}
        else:
            assert run["outcome_status"] == "AGREEMENT"
            assert float(run["outcome"]["utility_metrics"]["joint_utility"]) == 300.0
