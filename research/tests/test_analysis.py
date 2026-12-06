"""Unit and integration tests for research/exp_framework/analysis.py."""

from __future__ import annotations

import json
import pytest

from bargaining_platform.model_adapter import AdapterError, BaseLLMAdapter, MockLLMAdapter
from research.exp_framework.analysis import (
    _slice_groups,
    bootstrap_ci,
    fisher_exact_two_sided,
    generate_report,
    holm_bonferroni,
    kruskal_wallis,
    mann_whitney_u,
    wilson_ci,
)
from research.exp_framework.runner_ext import run_experiment_negotiation
from research.exp_framework.scenarios import load_research_scenario


class _ErrAdapter(BaseLLMAdapter):
    def generate(self, prompt, action_schema):
        raise AdapterError("HTTP 503")


def test_statistical_primitives():
    lo, hi = wilson_ci(0, 10)
    assert lo == 0.0 and 0.25 < hi < 0.35

    lo_b, hi_b = bootstrap_ci([10.0, 20.0, 30.0, 40.0])
    assert 10.0 <= lo_b <= 25.0 <= hi_b <= 40.0

    # Identical 2x2 table -> p == 1.0; strongly separated -> p < 0.01
    assert fisher_exact_two_sided(5, 5, 5, 5) == pytest.approx(1.0)
    assert fisher_exact_two_sided(10, 0, 0, 10) < 1e-4

    mwu = mann_whitney_u([1.0, 2.0, 3.0], [10.0, 11.0, 12.0])
    assert mwu["u"] == 0.0
    assert mwu["cliffs_delta"] == pytest.approx(-1.0)
    assert mwu["p_value"] < 0.06

    kw = kruskal_wallis([[1.0, 2.0], [5.0, 6.0], [10.0, 11.0]])
    assert kw["h"] > 4.0 and kw["p_value"] < 0.15

    adj = holm_bonferroni([0.01, 0.04, 0.03])
    assert adj == pytest.approx([0.03, 0.06, 0.06])


def test_generate_report_guardrails_and_outputs(tmp_path):
    db_path = tmp_path / "mixed.db"
    out_dir = tmp_path / "report"
    wide = load_research_scenario("wide_zopa_multi")
    imp_s = load_research_scenario("impasse_single")

    cond_offer = json.dumps({
        "action_type": "PROPOSE",
        "proposal": {
            "terms": [
                {"type": "purchase", "item_id": "A", "quantity": 3, "unit_price": 130, "unit": "piece"},
                {"type": "purchase", "item_id": "B", "quantity": 4, "unit_price": 40, "unit": "piece"},
            ],
            "conditions": [{
                "type": "discount_if_item_in_bundle",
                "discounted_item_id": "A",
                "discount_per_unit": 20,
                "required_item_id": "B",
                "minimum_required_quantity": 4,
            }],
            "decision_summary": "cond",
        },
    })
    net_offer = json.dumps({
        "action_type": "PROPOSE",
        "proposal": {
            "terms": [
                {"type": "purchase", "item_id": "A", "quantity": 3, "unit_price": 110, "unit": "piece"},
                {"type": "purchase", "item_id": "B", "quantity": 4, "unit_price": 40, "unit": "piece"},
            ],
            "conditions": [],
            "decision_summary": "net",
        },
    })
    single_offer = json.dumps({
        "action_type": "PROPOSE",
        "proposal": {
            "terms": [{"type": "purchase", "item_id": "A", "quantity": 3, "unit_price": 110, "unit": "piece"}],
            "conditions": [],
            "decision_summary": "single",
        },
    })
    accept = json.dumps({"action_type": "ACCEPT", "proposal": None})
    walk = json.dumps({"action_type": "WALK_AWAY", "proposal": None})

    run_experiment_negotiation(
        wide, {"seller": MockLLMAdapter([cond_offer]), "buyer": MockLLMAdapter([accept])},
        info_level="asymmetric", contract_arm="cond_discount", run_id="r-cond", db_path=db_path,
    )
    run_experiment_negotiation(
        wide, {"seller": MockLLMAdapter([net_offer]), "buyer": MockLLMAdapter([accept])},
        info_level="asymmetric", contract_arm="net_bundle", run_id="r-net", db_path=db_path,
    )
    run_experiment_negotiation(
        imp_s, {"seller": MockLLMAdapter([single_offer]), "buyer": MockLLMAdapter([walk])},
        info_level="asymmetric", contract_arm="single_only", run_id="r-r0", db_path=db_path,
    )
    with pytest.raises(AdapterError):
        run_experiment_negotiation(
            wide, {"seller": _ErrAdapter(), "buyer": MockLLMAdapter([accept])},
            info_level="asymmetric", contract_arm="net_bundle", run_id="r-err", db_path=db_path,
        )

    audit = generate_report(db_path, out_dir)
    assert audit["total_runs"] == 4
    assert audit["engineering_error_runs"] == 1
    assert audit["valid_runs"] == 3
    assert audit["r0_infeasible_runs"] == 1
    assert audit["feasible_runs"] == 2
    assert audit["feasible_agreements"] == 2
    assert audit["replay_verified_runs"] == 3
    assert audit["replay_total_valid_runs"] == 3
    assert audit["max_npb_mirror_error"] == 0.0
    assert audit["all_identities_ok"] is True

    for fname in ("report.md", "cell_summary.csv", "efficiency_decomposition.csv", "g3_paired_comparison.csv", "audit_summary.csv"):
        assert (out_dir / fname).is_file()
    report_text = (out_dir / "report.md").read_text(encoding="utf-8")
    assert "# Experiment Statistical & Methodological Audit Report" in report_text

    # Test semantic slicing with > max_groups
    synth_groups = [
        {
            "label": f"condition-{i:08x}",
            "runs": [{
                "seller_model": "m1",
                "buyer_model": "m1",
                "model_config": {"experiment_meta": {"zopa": zopa, "info_level": info, "contract_arm": "net_bundle", "max_rounds": 8}},
            }],
        }
        for i, (zopa, info) in enumerate([("wide_zopa", "symmetric"), ("wide_zopa", "asymmetric"), ("trap", "symmetric")])
    ]
    slices = _slice_groups({"groups": synth_groups}, max_groups=2)
    assert len(slices) == 2
    assert slices[0][0] == "m1__trap"
    assert slices[1][0] == "m1__wide_zopa"
    assert [g["label"] for g in slices[1][2]] == ["sym|net|8r", "asym|net|8r"]

    # When matplotlib is installed, split figures should be produced under figures/
    try:
        import matplotlib  # noqa: F401
        has_mpl = True
    except ImportError:
        has_mpl = False
    if has_mpl:
        figs = list((out_dir / "figures").glob("*.png"))
        assert any(f.name == "agreement_ci.png" for f in figs)


def test_render_split_figures_clamps_floating_point_ci_rounding(tmp_path):
    """Ensure wilson_interval(0, 22) floating-point rounding never triggers negative yerr."""
    from research.exp_framework.analysis import render_split_figures

    db_path = tmp_path / "zero_22.db"
    out_dir = tmp_path / "figs_out"
    wide = load_research_scenario("wide_zopa_multi")
    offer = json.dumps({
        "action_type": "PROPOSE",
        "proposal": {
            "terms": [{"type": "purchase", "item_id": "A", "quantity": 3, "unit_price": 110, "unit": "piece"}],
            "conditions": [],
            "decision_summary": "offer",
        },
    })
    walk = json.dumps({"action_type": "WALK_AWAY", "proposal": None})
    for idx in range(22):
        run_experiment_negotiation(
            wide,
            {"seller": MockLLMAdapter([offer]), "buyer": MockLLMAdapter([walk])},
            info_level="asymmetric",
            contract_arm="net_bundle",
            run_id=f"r-{idx:02d}",
            db_path=db_path,
        )
    result = render_split_figures(db_path, out_dir)
    assert isinstance(result, dict)
    assert "produced" in result and "skipped" in result
