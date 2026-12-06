"""Unit tests for research.exp_framework.diagnostics."""

from __future__ import annotations

from pathlib import Path

from research.exp_framework.diagnostics import (
    authoritative_proposal_totals,
    generate_diagnostics_report,
    run_diagnostics,
)
from research.exp_framework.scenarios import load_research_scenario


def test_authoritative_proposal_totals_applies_condition_discount():
    scenario = load_research_scenario("impasse_multi")
    proposal_data = {
        "proposal_id": "proposal-1",
        "terms": [
            {"type": "purchase", "item_id": "A", "quantity": 3, "unit_price": 115, "unit": "piece"},
            {"type": "purchase", "item_id": "B", "quantity": 5, "unit_price": 60, "unit": "piece"},
        ],
        "conditions": [
            {
                "type": "discount_if_item_in_bundle",
                "discounted_item_id": "B",
                "discount_per_unit": 20,
                "required_item_id": "A",
                "minimum_required_quantity": 3,
            }
        ],
        # Intentionally stale/un-discounted raw effective_prices as logged before engine recomputation
        "effective_prices": {"A": 115, "B": 60},
    }
    totals = authoritative_proposal_totals(proposal_data, scenario)
    assert totals["effective_prices"]["B"] == 40
    assert totals["original_total"] == 3 * 115 + 5 * 60
    assert totals["effective_total"] == 3 * 115 + 5 * 40


def test_generate_diagnostics_report_on_stage0_baselines(tmp_path: Path):
    db_path = Path("research/runs/stage0_baselines.db")
    if not db_path.exists():
        return
    diag = generate_diagnostics_report(db_path, tmp_path)
    assert diag["total_runs"] == 108
    assert (tmp_path / "diagnostics_outcome_breakdown.csv").is_file()
    assert (tmp_path / "diagnostics_manipulation_check.csv").is_file()
    assert (tmp_path / "diagnostics_g3_extended.csv").is_file()
    assert (tmp_path / "diagnostics_npb_structural.csv").is_file()
    assert (tmp_path / "diagnostics_prop33_truncation.csv").is_file()
    assert (tmp_path / "diagnostics_m1_knapsack.csv").is_file()
    assert (tmp_path / "diagnostics_m3_fairness.csv").is_file()
    md = (tmp_path / "diagnostics_report.md").read_text(encoding="utf-8")
    assert "Micro-Behavioral & Failure Diagnostics Report" in md
    assert len(diag["npb_structural"]) > 0
    assert len(diag["m1_knapsack"]) > 0
    assert len(diag["m3_fairness"]) > 0
