"""Integration tests for Milestone 4 final synthesis report generation."""

from __future__ import annotations

import csv
import re
from pathlib import Path

import pytest

from research.exp_framework.stage2_final_report import generate_final_synthesis


def test_generate_final_synthesis_from_real_stage_reports(tmp_path: Path):
    out_dir = tmp_path / "stage2_final"
    summary = generate_final_synthesis(out_dir, render_figures=False)

    assert summary["total_runs"] == 5986
    assert summary["valid_runs"] == 5948
    assert summary["replay_verified_runs"] == 5948
    assert summary["max_npb_mirror_error"] == 0.0

    expected_files = [
        "master_audit_summary.csv",
        "table1_stage0_vs_stage2a_leaderboard.csv",
        "table2_g2_efficiency_synthesis.csv",
        "table3_g3_payoff_equivalence_synthesis.csv",
        "table4_info_rubinstein_r0_summary.csv",
        "table5_crossplay_anova_summary.csv",
        "table5b_crossplay_role_attribution.csv",
        "table6_prop33_truncation_verification.csv",
        "hypothesis_verdict_matrix.csv",
        "final_synthesis_report.md",
        "manuscript_results_draft.md",
    ]
    for fname in expected_files:
        path = out_dir / fname
        assert path.is_file(), f"Missing {fname}"
        text = path.read_text(encoding="utf-8")
        assert not re.search(r"[\u4e00-\u9fff]", text), f"CJK character found in {fname}"
        for tag in ("TBD", "TODO", "PLACEHOLDER", "[XX]"):
            assert tag not in text, f"Placeholder {tag} found in {fname}"

    with (out_dir / "master_audit_summary.csv").open(encoding="utf-8") as f:
        audit_rows = list(csv.DictReader(f))
    tot = next(r for r in audit_rows if r["stage"] == "TOTAL")
    assert int(tot["total_runs"]) == 5986
    assert int(tot["valid_runs"]) == 5948
    assert int(tot["engineering_error_runs"]) == 38
    assert int(tot["r0_agreements"]) == 0
    assert int(tot["replay_verified_runs"]) == 5948
    assert float(tot["max_npb_mirror_error"]) == 0.0

    with (out_dir / "table3_g3_payoff_equivalence_synthesis.csv").open(encoding="utf-8") as f:
        g3_rows = list(csv.DictReader(f))
    gp = next(r for r in g3_rows if r["model_pair"] == "STAGE2A_GRAND_POOLED")
    assert int(gp["cond_n"]) == 1440
    assert int(gp["net_n"]) == 1440
    assert float(gp["net_deal_rate"]) > float(gp["cond_deal_rate"])
    assert float(gp["deal_fisher_p"]) < 0.001

    with (out_dir / "hypothesis_verdict_matrix.csv").open(encoding="utf-8") as f:
        verdict_ids = [r["hypothesis_id"] for r in csv.DictReader(f)]
    assert verdict_ids == ["H-G2", "H-G3", "H-Info", "H-Rubinstein", "R0", "H-CrossProvider"]


def test_generate_final_synthesis_missing_dir_raises(tmp_path: Path):
    with pytest.raises(FileNotFoundError):
        generate_final_synthesis(
            tmp_path / "out",
            stage0_dir=tmp_path / "nonexistent_stage0",
            render_figures=False,
        )
