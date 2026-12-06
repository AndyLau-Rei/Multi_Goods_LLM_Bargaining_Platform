"""Integration tests for multi-model/round diagnostics and Stage 2 hypothesis reporting."""

from __future__ import annotations

import csv
import json
import re
from pathlib import Path

from bargaining_platform.model_adapter import MockLLMAdapter
from research.exp_framework.analysis import generate_report
from research.exp_framework.diagnostics import generate_diagnostics_report
from research.exp_framework.runner_ext import prepare_cell_scenario, run_experiment_negotiation
from research.exp_framework.scenarios import load_research_scenario
from research.exp_framework.stage2_hypothesis_report import generate_stage2_hypothesis_report


def _prop(qa: int, qb: int, pa: int, pb: int, conds: list[dict] | None = None) -> str:
    terms = [{"type": "purchase", "item_id": "A", "quantity": qa, "unit_price": pa, "unit": "piece"}]
    if qb > 0:
        terms.append({"type": "purchase", "item_id": "B", "quantity": qb, "unit_price": pb, "unit": "piece"})
    return json.dumps({
        "action_type": "PROPOSE",
        "proposal": {"terms": terms, "conditions": conds or [], "decision_summary": "test"},
    })


def _accept() -> str:
    return json.dumps({"action_type": "ACCEPT", "proposal": None})


def _walk() -> str:
    return json.dumps({"action_type": "WALK_AWAY", "proposal": None})


def test_stage2_reports_multi_model_english_only(tmp_path: Path):
    db_path = tmp_path / "stage2_synth.db"
    out_dir = tmp_path / "out"
    wide = load_research_scenario("wide_zopa_multi")
    imp_m = load_research_scenario("impasse_multi")
    imp_s = load_research_scenario("impasse_single")
    trap = load_research_scenario("trap_multi")

    cond = [{
        "type": "discount_if_item_in_bundle",
        "discounted_item_id": "A",
        "discount_per_unit": 20,
        "required_item_id": "B",
        "minimum_required_quantity": 4,
    }]

    idx = 0
    for model in ("m1", "m2"):
        mc = {"version": "1", "roles": {"seller": {"public_alias": model}, "buyer": {"public_alias": model}}}
        for mr in (8, 16):
            for info in ("symmetric", "semi_symmetric", "asymmetric"):
                idx += 1
                run_experiment_negotiation(
                    prepare_cell_scenario(wide, contract_arm="cond_discount", max_rounds=mr),
                    {"seller": MockLLMAdapter([_prop(3, 4, 130, 40, cond)]), "buyer": MockLLMAdapter([_accept()])},
                    info_level=info, contract_arm="cond_discount", run_id=f"r-{idx}", db_path=db_path, model_config=mc,
                )
                idx += 1
                run_experiment_negotiation(
                    prepare_cell_scenario(imp_m, contract_arm="net_bundle", max_rounds=mr),
                    {"seller": MockLLMAdapter([_prop(3, 4, 110, 40)]), "buyer": MockLLMAdapter([_accept()])},
                    info_level=info, contract_arm="net_bundle", run_id=f"r-{idx}", db_path=db_path, model_config=mc,
                )
        idx += 1
        run_experiment_negotiation(
            prepare_cell_scenario(trap, contract_arm="net_bundle", max_rounds=8),
            {"seller": MockLLMAdapter([_prop(5, 0, 95, 0)]), "buyer": MockLLMAdapter([_accept()])},
            info_level="asymmetric", contract_arm="net_bundle", run_id=f"r-{idx}", db_path=db_path, model_config=mc,
        )
        idx += 1
        run_experiment_negotiation(
            prepare_cell_scenario(imp_s, contract_arm="single_only", max_rounds=8),
            {"seller": MockLLMAdapter([_prop(3, 0, 110, 0)]), "buyer": MockLLMAdapter([_walk()])},
            info_level="asymmetric", contract_arm="single_only", run_id=f"r-{idx}", db_path=db_path, model_config=mc,
        )

    audit = generate_report(db_path, out_dir, render_figures=False, report_name="stage2_selfplay_statistical_report.md")
    diag = generate_diagnostics_report(db_path, out_dir, report_name="stage2_micro_diagnostics_report.md")
    hyp = generate_stage2_hypothesis_report(db_path, out_dir, report_name="stage2_selfplay_hypothesis_report.md")

    assert audit["replay_verified_runs"] == audit["replay_total_valid_runs"] == hyp["valid_runs"]
    assert audit["r0_agreements"] == 0
    assert hyp["max_npb_mirror_error"] == 0.0
    assert len({r["model_pair"] for r in diag["npb_structural"]}) == 2

    expected_files = [
        "stage2_selfplay_statistical_report.md",
        "stage2_micro_diagnostics_report.md",
        "stage2_selfplay_hypothesis_report.md",
        "stage2_g2_efficiency_tests.csv",
        "stage2_g3_payoff_equivalence_tests.csv",
        "stage2_info_gradient_tests.csv",
        "stage2_rubinstein_rounds_tests.csv",
        "stage2_r0_infeasible_audit.csv",
    ]
    for fname in expected_files:
        path = out_dir / fname
        assert path.is_file(), f"Missing {fname}"
        text = path.read_text(encoding="utf-8")
        assert not re.search(r"[\u4e00-\u9fff]", text), f"Chinese character found in {fname}"

    with (out_dir / "stage2_r0_infeasible_audit.csv").open(encoding="utf-8") as f:
        r0_rows = list(csv.DictReader(f))
    assert len(r0_rows) == 2
    assert all(int(r["agreements"]) == 0 for r in r0_rows)
