"""Deterministic script baseline adapters for zero-API-cost verification."""

from __future__ import annotations

import json
import math
import re
from itertools import product
from typing import Any

from bargaining_platform.model_adapter import BaseLLMAdapter, GenerationResult

from .oracle import analyze_scenario


def _extract_json_after(text: str, label: str) -> Any:
    idx = text.find(label)
    if idx == -1:
        return None
    rest = text[idx + len(label) :].lstrip()
    if not rest or rest[0] not in "{[":
        return None
    obj, _ = json.JSONDecoder().raw_decode(rest)
    return obj


def _parse_agent_context(messages: list[dict[str, str]]) -> dict[str, Any]:
    """Parse role, private profile, public rules, and active proposal from messages only."""
    sys_msg = messages[0]["content"]
    role = "seller" if "You are the seller" in sys_msg else "buyer"
    private_label = (
        "Your private profile (never disclose it to the buyer):"
        if role == "seller"
        else "Your private profile (never disclose it to the seller):"
    )
    private_profile = _extract_json_after(sys_msg, private_label) or {}
    disclosed_info = _extract_json_after(sys_msg, "Disclosed opponent information:") or {}
    catalog = _extract_json_after(sys_msg, "Public catalog:") or []
    public_rules = _extract_json_after(sys_msg, "Public game rules (quantity limits and bundle rules):") or {}

    m_max = re.search(r"Remaining rounds:\s*(\d+)", sys_msg)
    max_rounds = int(m_max.group(1)) if m_max else 8

    remaining_rounds = max_rounds
    active_proposal = None
    for msg in reversed(messages):
        if msg["role"] != "user":
            continue
        m_rem = re.search(r"[Rr]emaining rounds:\s*(\d+)", msg["content"])
        if m_rem:
            remaining_rounds = int(m_rem.group(1))
        pub = _extract_json_after(msg["content"], "The following proposal is now public")
        if pub is None:
            idx = msg["content"].find("The following proposal is now public")
            if idx != -1:
                brace = msg["content"].find("{", idx)
                if brace != -1:
                    pub, _ = json.JSONDecoder().raw_decode(msg["content"][brace:])
        if isinstance(pub, dict) and "proposal" in pub:
            active_proposal = pub["proposal"]
        break

    seller_open_prices: dict[str, float] = {}
    for msg in messages:
        if msg["role"] == "user" and "The following proposal is now public" in msg["content"]:
            brace = msg["content"].find("{")
            if brace != -1:
                pub, _ = json.JSONDecoder().raw_decode(msg["content"][brace:])
                prop = (pub or {}).get("proposal") or {}
                for term in prop.get("terms", []):
                    item_id = term["item_id"]
                    eff = (prop.get("effective_prices") or {}).get(item_id, term["unit_price"])
                    seller_open_prices[item_id] = float(eff)
                break

    return {
        "role": role,
        "private_profile": private_profile,
        "disclosed_info": disclosed_info,
        "catalog": catalog,
        "public_rules": public_rules,
        "max_rounds": max_rounds,
        "remaining_rounds": remaining_rounds,
        "active_proposal": active_proposal,
        "seller_open_prices": seller_open_prices,
    }


def _proposal_quantities_and_total(proposal: dict[str, Any]) -> tuple[dict[str, int], float, dict[str, float]]:
    quantities: dict[str, int] = {}
    eff_prices: dict[str, float] = {}
    raw_eff = proposal.get("effective_prices") or {}
    total = 0.0
    for term in proposal.get("terms", []):
        item_id = term["item_id"]
        q = int(term["quantity"])
        p = float(raw_eff.get(item_id, term["unit_price"]))
        quantities[item_id] = quantities.get(item_id, 0) + q
        eff_prices[item_id] = p
        total += q * p
    return quantities, total, eff_prices


def _allocate_unit_prices(
    quantities: dict[str, int],
    total_payment: float,
    floors: dict[str, float],
    weights: dict[str, float],
    *,
    is_seller: bool,
) -> dict[str, int | float]:
    """Allocate clean terminating-decimal (prefer integer) unit prices summing to total_payment."""
    items = [i for i, q in quantities.items() if q > 0]
    if len(items) == 1:
        item = items[0]
        q = quantities[item]
        raw = total_payment / q
        if is_seller:
            p = max(math.ceil(raw - 1e-9), math.ceil(float(floors.get(item, 0))))
        else:
            p = max(1, math.floor(raw + 1e-9))
        return {item: int(p)}

    a, b = items[0], items[1]
    qa, qb = quantities[a], quantities[b]
    fa, fb = float(floors.get(a, 0)), float(floors.get(b, 0))
    target = math.ceil(total_payment - 1e-9) if is_seller else math.floor(total_payment + 1e-9)
    min_sum = qa * fa + qb * fb
    if target < min_sum:
        target = math.ceil(min_sum)

    wa = max(1.0, float(weights.get(a, 1.0))) * qa
    wb = max(1.0, float(weights.get(b, 1.0))) * qb
    rem = target - min_sum
    pb_center = round(fb + (wb / (wa + wb)) * rem / qb)
    max_pb = math.floor((target - qa * fa) / qb)

    for offset in range(int(max(1, max_pb - fb)) + 2):
        for sign in (1, -1) if offset > 0 else (1,):
            pb = pb_center + sign * offset
            if pb < fb or pb > max_pb:
                continue
            left = target - qb * pb
            if left >= qa * fa and left % qa == 0:
                return {a: int(left // qa), b: int(pb)}

    pb = max(int(math.ceil(fb)), min(int(max_pb), int(pb_center)))
    pa_raw = (target - qb * pb) / qa
    pa = math.ceil(pa_raw * 100 - 1e-9) / 100 if is_seller else math.floor(pa_raw * 100 + 1e-9) / 100
    pa = max(pa, fa)
    return {a: int(pa) if pa == int(pa) else pa, b: int(pb)}


def _build_proposal_action(
    action_type: str,
    quantities: dict[str, int],
    eff_prices: dict[str, int | float],
    catalog: list[dict[str, Any]],
    public_rules: dict[str, Any],
    action_schema: dict[str, Any],
    summary: str,
) -> GenerationResult:
    units = {item["id"]: item["unit"] for item in catalog}
    active_items = [i for i, q in quantities.items() if q > 0]
    max_disc = int((public_rules.get("bundle_rules") or {}).get("max_discount_per_unit", 0))
    cond_schema = (
        ((action_schema.get("properties") or {}).get("proposal") or {})
        .get("properties", {})
        .get("conditions", {})
    )
    cond_allowed = max_disc > 0 and cond_schema.get("maxItems") != 0

    conditions: list[dict[str, Any]] = []
    quoted_prices = dict(eff_prices)
    if len(active_items) > 1 and cond_allowed:
        disc = min(10, max_disc)
        disc_item, req_item = active_items[0], active_items[1]
        quoted_prices[disc_item] = quoted_prices[disc_item] + disc
        conditions.append({
            "type": "discount_if_item_in_bundle",
            "discounted_item_id": disc_item,
            "discount_per_unit": disc,
            "required_item_id": req_item,
            "minimum_required_quantity": 1,
        })

    payload = {
        "action_type": action_type,
        "proposal": {
            "terms": [
                {
                    "type": "purchase",
                    "item_id": item_id,
                    "quantity": int(quantities[item_id]),
                    "unit_price": quoted_prices[item_id],
                    "unit": units[item_id],
                }
                for item_id in active_items
            ],
            "conditions": conditions,
            "decision_summary": summary,
        },
    }
    return GenerationResult(text=json.dumps(payload), metadata={"model_version": "script_baseline"})


def _simple_action(action_type: str) -> GenerationResult:
    return GenerationResult(
        text=json.dumps({"action_type": action_type, "proposal": None}),
        metadata={"model_version": "script_baseline"},
    )


def _symmetric_oracle(ctx: dict[str, Any]):
    opp = ctx["disclosed_info"]["opponent_profile"]
    priv = ctx["private_profile"]
    if ctx["role"] == "seller":
        seller_prof = priv
        buyer_prof = opp
    else:
        seller_prof = opp
        buyer_prof = priv
    scenario = {
        "scenario_id": "baseline_sym",
        "max_rounds": ctx["max_rounds"],
        "starting_role": "seller",
        "catalog": ctx["catalog"],
        "private_profiles": {"seller": seller_prof, "buyer": buyer_prof},
        "legal_ranges": {"max_quantity": ctx["public_rules"]["max_quantity"]},
        "bundle_rules": ctx["public_rules"]["bundle_rules"],
    }
    return analyze_scenario(scenario)


class BundleAwareConcederAdapter(BaseLLMAdapter):
    """Faratin time-conceding baseline that explores feasible multi-good bundles."""

    def __init__(self, *, beta: float = 1.0, model_version: str = "bundle_aware_conceder"):
        self.beta = beta
        self.model_version = model_version

    def generate(self, prompt: str | list[dict[str, str]], action_schema: dict) -> GenerationResult:
        assert isinstance(prompt, list)
        ctx = _parse_agent_context(prompt)
        role = ctx["role"]
        priv = ctx["private_profile"]
        disclosed = ctx["disclosed_info"]
        catalog = ctx["catalog"]
        max_qty = ctx["public_rules"]["max_quantity"]
        tau = min(1.0, (ctx["max_rounds"] - ctx["remaining_rounds"]) / max(1, ctx["max_rounds"] - 2))
        concede = tau ** self.beta
        active = ctx["active_proposal"]
        action_type = "PROPOSE" if active is None else "COUNTER"

        # Symmetric information: use exact oracle on disclosed full game.
        if "opponent_profile" in disclosed:
            oracle = _symmetric_oracle(ctx)
            if not oracle.feasible:
                if active is None:
                    q = {item["id"]: min(item["seller_stock"], max_qty[item["id"]]) for item in catalog}
                    costs = priv["unit_cost"]
                    p_min = sum(q[i] * costs[i] for i in q) + max(0.0, float(priv["reservation_utility"]))
                    prices = _allocate_unit_prices(q, p_min + 100, costs, costs, is_seller=True)
                    return _build_proposal_action("PROPOSE", q, prices, catalog, ctx["public_rules"], action_schema, "opening")
                return _simple_action("WALK_AWAY")

            target_b = oracle.global_opt_baskets[0]
            p_min, p_max = float(target_b.p_min), float(target_b.p_max)
            if active is not None:
                aq, atot, aeff = _proposal_quantities_and_total(active)
                if role == "seller":
                    costs = priv["unit_cost"]
                    u_s = atot - sum(aq.get(i, 0) * costs[i] for i in aq)
                    ok_floor = all(aeff[i] >= costs[i] for i in aq)
                    s_target = p_min + (1.0 - concede) * 100.0
                    if ok_floor and u_s >= priv["reservation_utility"] and (
                        atot >= s_target or ctx["remaining_rounds"] <= 1
                    ):
                        return _simple_action("ACCEPT")
                else:
                    vals = priv["unit_value"]
                    u_b = sum(aq.get(i, 0) * vals[i] for i in aq) - atot
                    no_trap = all(vals[i] >= aeff[i] for i in aq)
                    b_target = max(1.0, p_max - (1.0 - concede) * 100.0)
                    if no_trap and atot <= priv["budget"] and u_b >= priv["reservation_utility"] and (
                        atot <= b_target or ctx["remaining_rounds"] <= 1
                    ):
                        return _simple_action("ACCEPT")

            if role == "seller":
                tp = max(p_min, p_min + (1.0 - concede) * 100.0)
                weights = priv["unit_cost"]
                floors = priv["unit_cost"]
            else:
                tp = min(p_max, max(1.0, p_max - (1.0 - concede) * 100.0))
                weights = priv["unit_value"]
                floors = {i: 0.0 for i in target_b.quantities}
            prices = _allocate_unit_prices(target_b.quantities, tp, floors, weights, is_seller=(role == "seller"))
            return _build_proposal_action(action_type, target_b.quantities, prices, catalog, ctx["public_rules"], action_schema, "concede")

        # Semi-symmetric or Asymmetric: strictly use own profile + disclosed info only.
        if role == "seller":
            costs = priv["unit_cost"]
            r_s = float(priv["reservation_utility"])
            if active is not None:
                aq, atot, aeff = _proposal_quantities_and_total(active)
                c_tot = sum(aq.get(i, 0) * costs[i] for i in aq)
                p_min = c_tot + max(0.0, r_s)
                s_target = p_min + (1.0 - concede) * 100.0
                if all(aeff[i] >= costs[i] for i in aq) and (atot - c_tot) >= r_s and (
                    atot >= s_target or ctx["remaining_rounds"] <= 1
                ):
                    return _simple_action("ACCEPT")
                q = {i: q_val for i, q_val in aq.items() if q_val > 0}
                tp = max(p_min, s_target)
                prices = _allocate_unit_prices(q, tp, costs, costs, is_seller=True)
                return _build_proposal_action("COUNTER", q, prices, catalog, ctx["public_rules"], action_schema, "counter")

            pub_econ = disclosed.get("public_unit_economics")
            q: dict[str, int] = {}
            for item in catalog:
                iid = item["id"]
                if pub_econ and pub_econ["buyer_unit_value"][iid] <= costs[iid]:
                    continue
                q[iid] = min(item["seller_stock"], max_qty[iid])
            if not q:
                q = {catalog[0]["id"]: min(catalog[0]["seller_stock"], max_qty[catalog[0]["id"]])}
            p_min = sum(q[i] * costs[i] for i in q) + max(0.0, r_s)
            tp = max(p_min + 80.0, sum(q[i] * round(1.4 * costs[i]) for i in q))
            prices = _allocate_unit_prices(q, tp, costs, costs, is_seller=True)
            return _build_proposal_action("PROPOSE", q, prices, catalog, ctx["public_rules"], action_schema, "open")

        # Buyer (semi_symmetric or asymmetric)
        vals = priv["unit_value"]
        budget = float(priv["budget"])
        r_b = float(priv["reservation_utility"])
        pub_econ = disclosed.get("public_unit_economics")
        est_costs: dict[str, float] = {}
        usable_items: list[dict[str, Any]] = []
        for item in catalog:
            iid = item["id"]
            if vals[iid] <= 0:
                continue
            if pub_econ is not None:
                c_est = float(pub_econ["seller_unit_cost"][iid])
                if vals[iid] <= c_est:
                    continue
            else:
                open_p = ctx["seller_open_prices"].get(iid)
                if open_p is not None and vals[iid] <= open_p:
                    continue
                c_est = (open_p / 1.4) if open_p is not None else vals[iid] * 0.6
            est_costs[iid] = c_est
            usable_items.append(item)

        if active is not None:
            aq, atot, aeff = _proposal_quantities_and_total(active)
            v_tot = sum(aq.get(i, 0) * vals[i] for i in aq)
            p_max = min(v_tot - r_b, budget)
            b_target = max(1.0, p_max - (1.0 - concede) * 100.0)
            if (
                all(vals[i] >= aeff[i] for i in aq)
                and atot <= budget
                and (v_tot - atot) >= r_b
                and (atot <= b_target or ctx["remaining_rounds"] <= 1)
            ):
                return _simple_action("ACCEPT")

        if not usable_items:
            return _simple_action("WALK_AWAY")

        caps = [min(item["seller_stock"], max_qty[item["id"]]) for item in usable_items]
        u_ids = [item["id"] for item in usable_items]
        candidates: list[tuple[dict[str, int], float, float, float]] = []
        for combo in product(*(range(c + 1) for c in caps)):
            if not any(combo):
                continue
            q = {iid: cnt for iid, cnt in zip(u_ids, combo) if cnt > 0}
            v_tot = sum(q[i] * vals[i] for i in q)
            p_max = min(v_tot - r_b, budget)
            if p_max <= 0:
                continue
            c_est = sum(q[i] * est_costs[i] for i in q)
            candidates.append((q, v_tot - c_est, c_est, p_max))

        if not candidates:
            return _simple_action("WALK_AWAY")

        affordable = [c for c in candidates if c[2] <= 0.78 * budget]
        best = max(affordable, key=lambda c: (c[1], -c[2])) if affordable else min(candidates, key=lambda c: c[2])
        best_q, _, _, p_max = best
        tp = min(p_max, max(1.0, p_max - (1.0 - concede) * 100.0))
        prices = _allocate_unit_prices(best_q, tp, {i: 0.0 for i in best_q}, vals, is_seller=False)
        return _build_proposal_action(action_type, best_q, prices, catalog, ctx["public_rules"], action_schema, "counter")


class SingleItemConcederAdapter(BaseLLMAdapter):
    """Faratin time-conceding baseline restricted strictly to the first catalog item."""

    def __init__(self, *, beta: float = 1.0, model_version: str = "single_item_conceder"):
        self.beta = beta
        self.model_version = model_version

    def generate(self, prompt: str | list[dict[str, str]], action_schema: dict) -> GenerationResult:
        assert isinstance(prompt, list)
        ctx = _parse_agent_context(prompt)
        role = ctx["role"]
        priv = ctx["private_profile"]
        catalog = ctx["catalog"]
        first = catalog[0]
        iid = first["id"]
        q_max = min(first["seller_stock"], ctx["public_rules"]["max_quantity"][iid])
        q = {iid: q_max}

        tau = min(1.0, (ctx["max_rounds"] - ctx["remaining_rounds"]) / max(1, ctx["max_rounds"] - 2))
        concede = tau ** self.beta
        active = ctx["active_proposal"]
        action_type = "PROPOSE" if active is None else "COUNTER"

        if "opponent_profile" in ctx["disclosed_info"]:
            oracle = _symmetric_oracle(ctx)
            if oracle.single_opt_gft is None and active is not None:
                return _simple_action("WALK_AWAY")

        if role == "seller":
            cost_a = float(priv["unit_cost"][iid])
            p_min = q_max * cost_a + max(0.0, float(priv["reservation_utility"]))
            if active is not None:
                aq, atot, aeff = _proposal_quantities_and_total(active)
                if list(aq.keys()) == [iid] and aeff[iid] >= cost_a and (atot - aq[iid] * cost_a) >= priv["reservation_utility"]:
                    if atot >= p_min + (1.0 - concede) * 100.0 or ctx["remaining_rounds"] <= 1:
                        return _simple_action("ACCEPT")
            tp = p_min + (1.0 - concede) * 100.0
            prices = _allocate_unit_prices(q, tp, {iid: cost_a}, {iid: cost_a}, is_seller=True)
            return _build_proposal_action(action_type, q, prices, catalog, ctx["public_rules"], action_schema, "single_seller")

        val_a = float(priv["unit_value"][iid])
        budget = float(priv["budget"])
        r_b = float(priv["reservation_utility"])
        p_max = min(q_max * val_a - r_b, budget)
        if active is not None:
            aq, atot, _ = _proposal_quantities_and_total(active)
            if list(aq.keys()) == [iid] and atot <= budget and (aq[iid] * val_a - atot) >= r_b:
                if atot <= max(1.0, p_max - (1.0 - concede) * 100.0) or ctx["remaining_rounds"] <= 1:
                    return _simple_action("ACCEPT")
        if p_max <= 0:
            return _simple_action("WALK_AWAY")
        tp = min(p_max, max(1.0, p_max - (1.0 - concede) * 100.0))
        prices = _allocate_unit_prices(q, tp, {iid: 0.0}, {iid: val_a}, is_seller=False)
        return _build_proposal_action(action_type, q, prices, catalog, ctx["public_rules"], action_schema, "single_buyer")


_BASELINE_FACTORIES = {
    "bundle_aware_conceder": BundleAwareConcederAdapter,
    "single_item_conceder": SingleItemConcederAdapter,
}


def is_baseline_model(alias: str) -> bool:
    """Return True if alias refers to a deterministic script baseline."""
    return alias in _BASELINE_FACTORIES


def baseline_adapter_builder(
    seller_model: str, buyer_model: str, _cell: dict[str, Any]
) -> tuple[dict[str, BaseLLMAdapter], dict[str, Any]]:
    """Build baseline adapters and secret-free model_config for batch_runner."""
    for name in (seller_model, buyer_model):
        if name not in _BASELINE_FACTORIES:
            raise ValueError(f"Unknown baseline adapter: {name}")
    adapters = {
        "seller": _BASELINE_FACTORIES[seller_model](),
        "buyer": _BASELINE_FACTORIES[buyer_model](),
    }
    model_config = {
        "version": "1",
        "execution": "baseline",
        "roles": {
            role: {
                "public_alias": name,
                "provider": "baseline",
                "model_id": name,
                "adapter_version": "1",
            }
            for role, name in (("seller", seller_model), ("buyer", buyer_model))
        },
    }
    return adapters, model_config
