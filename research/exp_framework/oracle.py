"""Exact Fraction-based game-theoretic oracle for multi-goods bargaining."""

from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal
from fractions import Fraction
from itertools import product


def _frac(value) -> Fraction:
    return value if isinstance(value, Fraction) else Fraction(Decimal(str(value)))


@dataclass(frozen=True)
class BasketInfo:
    quantities: dict[str, int]
    value: Fraction
    cost: Fraction
    gft: Fraction
    p_min: Fraction
    p_max: Fraction
    is_bundle: bool
    nash_price: Fraction
    nash_product: Fraction


@dataclass(frozen=True)
class ScenarioOracle:
    scenario_id: str
    feasible: bool
    feasible_baskets: tuple[BasketInfo, ...]
    single_baskets: tuple[BasketInfo, ...]
    bundle_baskets: tuple[BasketInfo, ...]
    global_opt_gft: Fraction | None
    global_opt_baskets: tuple[BasketInfo, ...]
    single_opt_gft: Fraction | None
    single_opt_baskets: tuple[BasketInfo, ...]
    nbs: BasketInfo | None


@dataclass(frozen=True)
class EfficiencyDecomposition:
    gft_global_opt: Fraction
    gft_exec_opt: Fraction
    gft_realized: Fraction
    total_gap: Fraction
    structural_loss: Fraction
    within_feature_loss: Fraction
    global_efficiency: Fraction | None
    used_bundle: bool


def analyze_scenario(scenario: dict) -> ScenarioOracle:
    """Enumerate all feasible baskets under stock, max_quantity, IR, and budget."""
    catalog = scenario["catalog"]
    item_ids = [item["id"] for item in catalog]
    max_qty = scenario["legal_ranges"]["max_quantity"]
    caps = [min(item["seller_stock"], max_qty[item["id"]]) for item in catalog]

    seller = scenario["private_profiles"]["seller"]
    buyer = scenario["private_profiles"]["buyer"]
    costs = {k: _frac(v) for k, v in seller["unit_cost"].items()}
    values = {k: _frac(v) for k, v in buyer["unit_value"].items()}
    r_s = _frac(seller["reservation_utility"])
    r_b = _frac(buyer["reservation_utility"])
    budget = _frac(buyer["budget"])
    floor_s = max(Fraction(0), r_s)

    feasible: list[BasketInfo] = []
    for combo in product(*(range(cap + 1) for cap in caps)):
        if not any(combo):
            continue
        quantities = dict(zip(item_ids, combo))
        value = sum((quantities[i] * values[i] for i in item_ids), Fraction(0))
        cost = sum((quantities[i] * costs[i] for i in item_ids), Fraction(0))
        p_min = cost + floor_s
        p_max = min(value - r_b, budget)
        if p_min > p_max:
            continue
        mid = (value + cost + r_s - r_b) / 2
        nash_price = min(max(mid, p_min), p_max)
        nash_product = (nash_price - cost - r_s) * (value - nash_price - r_b)
        feasible.append(
            BasketInfo(
                quantities=quantities,
                value=value,
                cost=cost,
                gft=value - cost,
                p_min=p_min,
                p_max=p_max,
                is_bundle=sum(q > 0 for q in combo) > 1,
                nash_price=nash_price,
                nash_product=nash_product,
            )
        )

    single_baskets = tuple(b for b in feasible if not b.is_bundle)
    bundle_baskets = tuple(b for b in feasible if b.is_bundle)
    global_opt_gft = max((b.gft for b in feasible), default=None)
    global_opt_baskets = (
        tuple(b for b in feasible if b.gft == global_opt_gft) if global_opt_gft is not None else ()
    )
    single_opt_gft = max((b.gft for b in single_baskets), default=None)
    single_opt_baskets = (
        tuple(b for b in single_baskets if b.gft == single_opt_gft)
        if single_opt_gft is not None
        else ()
    )
    nbs = (
        max(
            feasible,
            key=lambda b: (b.nash_product, b.gft, tuple(sorted(b.quantities.items()))),
        )
        if feasible
        else None
    )
    return ScenarioOracle(
        scenario_id=scenario["scenario_id"],
        feasible=bool(feasible),
        feasible_baskets=tuple(feasible),
        single_baskets=single_baskets,
        bundle_baskets=bundle_baskets,
        global_opt_gft=global_opt_gft,
        global_opt_baskets=global_opt_baskets,
        single_opt_gft=single_opt_gft,
        single_opt_baskets=single_opt_baskets,
        nbs=nbs,
    )


def decompose_efficiency(
    scenario: dict,
    quantities: dict[str, int],
    *,
    oracle: ScenarioOracle | None = None,
) -> EfficiencyDecomposition:
    """Decompose total efficiency gap into structural loss and within-feature loss."""
    oracle = oracle if oracle is not None else analyze_scenario(scenario)
    if oracle.global_opt_gft is None:
        raise ValueError(f"Scenario {scenario['scenario_id']} has no feasible baskets")

    used_bundle = sum(q > 0 for q in quantities.values()) > 1
    gft_exec_opt = oracle.global_opt_gft if used_bundle else oracle.single_opt_gft
    if gft_exec_opt is None:
        raise ValueError(f"Scenario {scenario['scenario_id']} has no feasible single-item baskets")

    values = scenario["private_profiles"]["buyer"]["unit_value"]
    costs = scenario["private_profiles"]["seller"]["unit_cost"]
    gft_realized = sum(
        (q * (_frac(values[item_id]) - _frac(costs[item_id])) for item_id, q in quantities.items()),
        Fraction(0),
    )
    gft_global_opt = oracle.global_opt_gft
    return EfficiencyDecomposition(
        gft_global_opt=gft_global_opt,
        gft_exec_opt=gft_exec_opt,
        gft_realized=gft_realized,
        total_gap=gft_global_opt - gft_realized,
        structural_loss=gft_global_opt - gft_exec_opt,
        within_feature_loss=gft_exec_opt - gft_realized,
        global_efficiency=(gft_realized / gft_global_opt) if gft_global_opt > 0 else None,
        used_bundle=used_bundle,
    )


def verify_deal_identities(
    scenario: dict,
    quantities: dict[str, int],
    effective_payment,
    *,
    reported_npb: float | Fraction | None = None,
    reported_buyer_share: float | Fraction | None = None,
    reported_gft: float | Fraction | None = None,
    tol: float = 1e-9,
) -> dict:
    """Verify the three mandatory accounting identities for a realized deal."""
    seller = scenario["private_profiles"]["seller"]
    buyer = scenario["private_profiles"]["buyer"]
    payment = _frac(effective_payment)
    value = sum((q * _frac(buyer["unit_value"][i]) for i, q in quantities.items()), Fraction(0))
    cost = sum((q * _frac(seller["unit_cost"][i]) for i, q in quantities.items()), Fraction(0))
    gft = value - cost
    u_s = payment - cost
    u_b = value - payment

    if gft != 0:
        npb = (payment - (value + cost) / 2) / gft
        buyer_share = u_b / gft
        npb_mirror_error = abs(npb - (Fraction(1, 2) - buyer_share))
    else:
        npb = None
        buyer_share = None
        npb_mirror_error = Fraction(0)

    reported_mirror_ok = True
    if reported_npb is not None and reported_buyer_share is not None:
        reported_mirror_ok = abs(float(reported_npb) - (0.5 - float(reported_buyer_share))) < tol

    ir_basic = cost <= payment <= value
    r_s = _frac(seller["reservation_utility"])
    r_b = _frac(buyer["reservation_utility"])
    budget = _frac(buyer["budget"])
    ir_hard = u_s >= r_s and u_b >= r_b and payment <= budget

    p_min = cost + max(Fraction(0), r_s)
    p_max = min(value - r_b, budget)
    width = p_max - p_min
    alpha_p = (payment - p_min) / width if width > 0 else None
    net_surplus = gft - r_s - r_b
    net_buyer_share = (u_b - r_b) / net_surplus if net_surplus > 0 else None
    budget_truncated = budget < (value - r_b)
    alpha_net_identity_ok = True
    if (not budget_truncated) and r_s >= 0 and net_surplus > 0 and alpha_p is not None and net_buyer_share is not None:
        alpha_net_identity_ok = abs(float(alpha_p) - (1.0 - float(net_buyer_share))) < tol

    gft_identity_ok = gft == (u_s + u_b)
    if reported_gft is not None:
        gft_identity_ok = gft_identity_ok and abs(float(gft) - float(reported_gft)) < tol

    ok = (
        npb_mirror_error == 0
        and reported_mirror_ok
        and ir_basic
        and ir_hard
        and gft_identity_ok
        and alpha_net_identity_ok
    )
    return {
        "value": value,
        "cost": cost,
        "payment": payment,
        "gft": gft,
        "seller_utility": u_s,
        "buyer_utility": u_b,
        "npb": npb,
        "buyer_share": buyer_share,
        "net_buyer_share": net_buyer_share,
        "alpha_p": alpha_p,
        "tau_in_feasible": alpha_p,
        "budget_truncated": budget_truncated,
        "alpha_net_identity_ok": alpha_net_identity_ok,
        "npb_mirror_error": npb_mirror_error,
        "ir_basic": ir_basic,
        "ir_hard": ir_hard,
        "gft_identity_ok": gft_identity_ok,
        "ok": ok,
    }
