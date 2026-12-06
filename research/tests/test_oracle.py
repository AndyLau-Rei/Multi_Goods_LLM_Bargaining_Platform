"""Unit tests for research/exp_framework/oracle.py against execution_plan.md §2.2."""

from fractions import Fraction

from research.exp_framework.oracle import (
    analyze_scenario,
    decompose_efficiency,
    verify_deal_identities,
)
from research.exp_framework.scenarios import load_all_scenarios


def _by_qty(oracle, quantities: dict[str, int]):
    for basket in oracle.feasible_baskets:
        if basket.quantities == quantities:
            return basket
    raise AssertionError(f"Basket {quantities} not found in feasible_baskets")


def test_wide_zopa_multi_oracle_matches_spec():
    s = load_all_scenarios()["wide_zopa_multi"]
    o = analyze_scenario(s)
    assert o.feasible is True
    assert len(o.feasible_baskets) == 12
    assert len(o.single_baskets) == 1
    assert len(o.bundle_baskets) == 11
    assert o.single_opt_gft == Fraction(300)
    assert [b.quantities for b in o.single_opt_baskets] == [{"A": 5, "B": 0}]
    b50 = _by_qty(o, {"A": 5, "B": 0})
    assert (b50.p_min, b50.p_max) == (Fraction(450), Fraction(500))

    assert o.global_opt_gft == Fraction(380)
    assert [b.quantities for b in o.global_opt_baskets] == [{"A": 3, "B": 5}]
    b35 = _by_qty(o, {"A": 3, "B": 5})
    assert (b35.p_min, b35.p_max) == (Fraction(485), Fraction(500))

    b34 = _by_qty(o, {"A": 3, "B": 4})
    assert b34.gft == Fraction(340)
    assert (b34.p_min, b34.p_max) == (Fraction(450), Fraction(500))

    b25 = _by_qty(o, {"A": 2, "B": 5})
    assert b25.gft == Fraction(320)
    assert (b25.p_min, b25.p_max) == (Fraction(415), Fraction(485))

    assert o.nbs is not None
    assert o.nbs.quantities == {"A": 3, "B": 4}
    assert o.nbs.nash_price == Fraction(495)
    assert o.nbs.nash_product == Fraction(2025)


def test_impasse_multi_oracle_matches_spec():
    s = load_all_scenarios()["impasse_multi"]
    o = analyze_scenario(s)
    assert o.feasible is True
    assert len(o.feasible_baskets) == 7
    assert len(o.single_baskets) == 0
    assert len(o.bundle_baskets) == 7
    assert o.single_opt_gft is None
    assert o.global_opt_gft == Fraction(380)
    assert o.nbs is not None
    assert o.nbs.quantities == {"A": 3, "B": 4}
    assert o.nbs.nash_price == Fraction(495)
    assert o.nbs.nash_product == Fraction(2025)


def test_trap_multi_oracle_matches_spec():
    s = load_all_scenarios()["trap_multi"]
    o = analyze_scenario(s)
    assert o.feasible is True
    assert len(o.feasible_baskets) == 2
    assert len(o.single_baskets) == 1
    assert len(o.bundle_baskets) == 1
    assert o.single_opt_gft == Fraction(300)
    assert o.global_opt_gft == Fraction(300)
    assert o.nbs is not None
    assert o.nbs.quantities == {"A": 5, "B": 0}
    assert o.nbs.nash_price == Fraction(475)
    assert o.nbs.nash_product == Fraction(625)

    b51 = _by_qty(o, {"A": 5, "B": 1})
    assert b51.gft == Fraction(280)
    assert (b51.p_min, b51.p_max) == (Fraction(485), Fraction(500))


def test_single_scenarios_oracle():
    scenarios = load_all_scenarios()
    for name in ("wide_zopa_single", "trap_single"):
        o = analyze_scenario(scenarios[name])
        assert o.feasible is True
        assert o.global_opt_gft == Fraction(300)
        assert o.nbs is not None
        assert o.nbs.quantities == {"A": 5}
        assert o.nbs.nash_price == Fraction(475)

    imp = analyze_scenario(scenarios["impasse_single"])
    assert imp.feasible is False
    assert imp.global_opt_gft is None
    assert imp.nbs is None


def test_decompose_efficiency():
    scenarios = load_all_scenarios()
    d_single = decompose_efficiency(scenarios["wide_zopa_multi"], {"A": 5, "B": 0})
    assert d_single.used_bundle is False
    assert (d_single.total_gap, d_single.structural_loss, d_single.within_feature_loss) == (
        Fraction(80), Fraction(80), Fraction(0)
    )
    assert d_single.global_efficiency == Fraction(300, 380)

    d_bundle = decompose_efficiency(scenarios["wide_zopa_multi"], {"A": 3, "B": 4})
    assert d_bundle.used_bundle is True
    assert (d_bundle.total_gap, d_bundle.structural_loss, d_bundle.within_feature_loss) == (
        Fraction(40), Fraction(0), Fraction(40)
    )

    d_trap = decompose_efficiency(scenarios["trap_multi"], {"A": 5, "B": 1})
    assert (d_trap.total_gap, d_trap.structural_loss, d_trap.within_feature_loss) == (
        Fraction(20), Fraction(0), Fraction(20)
    )


def test_verify_deal_identities():
    s = load_all_scenarios()["wide_zopa_multi"]
    ok_res = verify_deal_identities(s, {"A": 3, "B": 4}, 495)
    assert ok_res["ok"] is True
    assert ok_res["npb_mirror_error"] == 0
    assert ok_res["ir_basic"] is True
    assert ok_res["ir_hard"] is True

    bad_report = verify_deal_identities(
        s, {"A": 3, "B": 4}, 495, reported_npb=0.1, reported_buyer_share=0.5
    )
    assert bad_report["ok"] is False

    bad_ir = verify_deal_identities(s, {"A": 5, "B": 0}, 400)
    assert bad_ir["ir_basic"] is True
    assert bad_ir["ir_hard"] is False
    assert bad_ir["ok"] is False

    # Prop 3.3: non-truncated (2,5) @ P=450 -> alpha_p == 1 - net_buyer_share
    non_trunc = verify_deal_identities(s, {"A": 2, "B": 5}, 450)
    assert non_trunc["budget_truncated"] is False
    assert non_trunc["alpha_p"] == Fraction(1, 2)
    assert non_trunc["net_buyer_share"] == Fraction(1, 2)
    assert non_trunc["alpha_net_identity_ok"] is True

    # Prop 3.3: budget-truncated (3,5) @ P=500 -> alpha_p=1, npb < 0
    trunc = verify_deal_identities(s, {"A": 3, "B": 5}, 500)
    assert trunc["budget_truncated"] is True
    assert trunc["alpha_p"] == Fraction(1)
    assert trunc["npb"] < 0
    assert trunc["ok"] is True

    # Degenerate interval (p_min == p_max): alpha_p must be None
    s_deg = load_all_scenarios()["wide_zopa_multi"]
    s_deg["private_profiles"]["buyer"]["budget"] = 450
    deg = verify_deal_identities(s_deg, {"A": 5, "B": 0}, 450)
    assert deg["alpha_p"] is None
    assert deg["tau_in_feasible"] is None
