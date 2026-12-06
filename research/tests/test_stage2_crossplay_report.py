"""Unit and integration tests for Stage 2B H-CrossProvider ANOVA and reporting."""

from __future__ import annotations

import csv
import json
import math
import re
from pathlib import Path

from bargaining_platform.model_adapter import MockLLMAdapter
from research.exp_framework.runner_ext import prepare_cell_scenario, run_experiment_negotiation
from research.exp_framework.scenarios import load_research_scenario
from research.exp_framework.stage2_crossplay_report import (
    _f_sf,
    generate_crossplay_report,
    two_way_anova_type2,
)


def _prop(qa: int, qb: int, pa: int, pb: int) -> str:
    terms = [{"type": "purchase", "item_id": "A", "quantity": qa, "unit_price": pa, "unit": "piece"}]
    if qb > 0:
        terms.append({"type": "purchase", "item_id": "B", "quantity": qb, "unit_price": pb, "unit": "piece"})
    return json.dumps({
        "action_type": "PROPOSE",
        "proposal": {"terms": terms, "conditions": [], "decision_summary": "test"},
    })


def _accept() -> str:
    return json.dumps({"action_type": "ACCEPT", "proposal": None})


def test_f_sf_matches_analytical_identities():
    for f_val in (0.5, 1.5, 4.0, 12.0):
        for df2 in (3, 10, 40):
            expected = (1.0 + 2.0 * f_val / df2) ** (-df2 / 2.0)
            assert abs(_f_sf(f_val, 2, df2) - expected) < 1e-10
        for df1 in (3, 8, 25):
            expected = 1.0 - (df1 * f_val / (2.0 + df1 * f_val)) ** (df1 / 2.0)
            assert abs(_f_sf(f_val, df1, 2) - expected) < 1e-10
        expected_11 = 1.0 - (2.0 / math.pi) * math.atan(math.sqrt(f_val))
        assert abs(_f_sf(f_val, 1, 1) - expected_11) < 1e-10


def test_two_way_anova_type2_balanced_and_missing_diagonal():
    # Balanced 2x2 with n=2 per cell (8 obs): y = 10 + 2*A + 4*B + 2*A*B +/- 1
    balanced = [
        {"seller_model": "s0", "buyer_model": "b0", "val": 9.0},
        {"seller_model": "s0", "buyer_model": "b0", "val": 11.0},
        {"seller_model": "s0", "buyer_model": "b1", "val": 13.0},
        {"seller_model": "s0", "buyer_model": "b1", "val": 15.0},
        {"seller_model": "s1", "buyer_model": "b0", "val": 11.0},
        {"seller_model": "s1", "buyer_model": "b0", "val": 13.0},
        {"seller_model": "s1", "buyer_model": "b1", "val": 17.0},
        {"seller_model": "s1", "buyer_model": "b1", "val": 19.0},
    ]
    res_bal = two_way_anova_type2(balanced, "seller_model", "buyer_model", "val")
    assert res_bal["n_obs"] == 8
    assert res_bal["residual"]["df"] == 4
    assert abs(res_bal["residual"]["ss"] - 8.0) < 1e-9
    assert res_bal["seller_model"]["df"] == 1
    assert res_bal["buyer_model"]["df"] == 1
    assert res_bal["interaction"]["df"] == 1
    assert abs(res_bal["seller_model"]["ss"] - 18.0) < 1e-9
    assert abs(res_bal["buyer_model"]["ss"] - 50.0) < 1e-9
    assert abs(res_bal["interaction"]["ss"] - 2.0) < 1e-9
    assert abs(res_bal["seller_model"]["f_stat"] - 9.0) < 1e-9
    assert abs(res_bal["buyer_model"]["f_stat"] - 25.0) < 1e-9
    assert abs(res_bal["interaction"]["f_stat"] - 1.0) < 1e-9

    # Unbalanced 4x4 with missing diagonal cells (off-diagonal only, 12 cells x 2 reps)
    models = ["m1", "m2", "m3", "m4"]
    missing_diag = []
    for i, s in enumerate(models):
        for j, b in enumerate(models):
            if s == b:
                continue
            missing_diag.append({"seller_model": s, "buyer_model": b, "val": float(i * 2 + j)})
            missing_diag.append({"seller_model": s, "buyer_model": b, "val": float(i * 2 + j + 0.5)})
    res_md = two_way_anova_type2(missing_diag, "seller_model", "buyer_model", "val")
    assert res_md["seller_model"]["df"] == 3
    assert res_md["buyer_model"]["df"] == 3
    assert res_md["interaction"]["df"] == 5
    for term in ("seller_model", "buyer_model", "interaction"):
        p_val = res_md[term]["p_value"]
        assert p_val is not None and 0.0 <= p_val <= 1.0


def test_generate_crossplay_report_end_to_end_english_only(tmp_path: Path):
    sp_db = tmp_path / "selfplay.db"
    cp_db = tmp_path / "crossplay.db"
    out_dir = tmp_path / "out"

    wide = load_research_scenario("wide_zopa_multi")
    imp = load_research_scenario("impasse_multi")

    # Self-play DB: 2 models x 2 core cells + 1 extra non-core cell (16 rounds) to verify filtering
    idx = 0
    for model in ("m1", "m2"):
        mc = {"version": "1", "roles": {"seller": {"public_alias": model}, "buyer": {"public_alias": model}}}
        for scen, zopa, arm in ((wide, "wide_zopa", "net_bundle"), (imp, "impasse", "net_bundle")):
            idx += 1
            run_experiment_negotiation(
                prepare_cell_scenario(scen, contract_arm=arm, max_rounds=8),
                {"seller": MockLLMAdapter([_prop(3, 4, 110, 40)]), "buyer": MockLLMAdapter([_accept()])},
                info_level="asymmetric", contract_arm=arm, run_id=f"sp-{idx}", db_path=sp_db, model_config=mc,
                experiment_meta={"zopa": zopa, "max_rounds": 8, "rep_index": 1},
            )
        # Non-core cell (max_rounds=16) should be excluded from matched self-play
        idx += 1
        run_experiment_negotiation(
            prepare_cell_scenario(wide, contract_arm="net_bundle", max_rounds=16),
            {"seller": MockLLMAdapter([_prop(3, 4, 110, 40)]), "buyer": MockLLMAdapter([_accept()])},
            info_level="asymmetric", contract_arm="net_bundle", run_id=f"sp-{idx}", db_path=sp_db, model_config=mc,
            experiment_meta={"zopa": "wide_zopa", "max_rounds": 16, "rep_index": 1},
        )

    # Cross-play DB: 2 directed pairs x 2 core cells, including a buyer-triggered BUDGET_EXCEEDED failed ACCEPT
    for seller, buyer in (("m1", "m2"), ("m2", "m1")):
        mc = {"version": "1", "roles": {"seller": {"public_alias": seller}, "buyer": {"public_alias": buyer}}}
        idx += 1
        run_experiment_negotiation(
            prepare_cell_scenario(wide, contract_arm="net_bundle", max_rounds=8),
            {"seller": MockLLMAdapter([_prop(3, 4, 110, 40)]), "buyer": MockLLMAdapter([_accept()])},
            info_level="asymmetric", contract_arm="net_bundle", run_id=f"cp-{idx}", db_path=cp_db, model_config=mc,
            experiment_meta={"zopa": "wide_zopa", "max_rounds": 8, "rep_index": 1},
        )
        idx += 1
        run_experiment_negotiation(
            prepare_cell_scenario(imp, contract_arm="net_bundle", max_rounds=8),
            {"seller": MockLLMAdapter([_prop(3, 5, 110, 40)]), "buyer": MockLLMAdapter([_accept()])},
            info_level="asymmetric", contract_arm="net_bundle", run_id=f"cp-{idx}", db_path=cp_db, model_config=mc,
            experiment_meta={"zopa": "impasse", "max_rounds": 8, "rep_index": 1},
        )

    summary = generate_crossplay_report(cp_db, out_dir, selfplay_db_path=sp_db)
    assert summary["crossplay_replay_verified"] == summary["crossplay_replay_total"] == 4
    assert summary["selfplay_replay_verified"] == summary["selfplay_replay_total"] == 6
    assert summary["matched_selfplay_runs"] == 4
    assert summary["full_4x4_valid_runs"] == 8
    assert summary["max_npb_mirror_error"] == 0.0

    expected_files = [
        "stage2_crossplay_hypothesis_report.md",
        "crossplay_4x4_matrix.csv",
        "crossplay_two_way_anova.csv",
        "crossplay_role_marginals.csv",
        "crossplay_role_reversal_tests.csv",
        "crossplay_selfplay_vs_crossplay.csv",
        "crossplay_g3_equivalence.csv",
    ]
    for fname in expected_files:
        path = out_dir / fname
        assert path.is_file(), f"Missing {fname}"
        text = path.read_text(encoding="utf-8")
        assert not re.search(r"[\u4e00-\u9fff]", text), f"Chinese character found in {fname}"

    with (out_dir / "crossplay_two_way_anova.csv").open(encoding="utf-8") as f:
        anova_rows = list(csv.DictReader(f))
    scopes = {r["scope"] for r in anova_rows}
    assert scopes == {"full_4x4", "crossplay_only"}

    with (out_dir / "crossplay_role_marginals.csv").open(encoding="utf-8") as f:
        marg_rows = list(csv.DictReader(f))
    cp_buyers = [r for r in marg_rows if r["scope"] == "crossplay_only" and r["role"] == "buyer"]
    assert sum(int(r["fatal_accept_as_actor"]) for r in cp_buyers) == 2
    assert sum(int(r["fa_actor_budget_exceeded"]) for r in cp_buyers) == 2
