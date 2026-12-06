"""Deep micro-behavioral and failure diagnostics for persisted negotiation runs."""

from __future__ import annotations

import argparse
import collections
import csv
import json
import sqlite3
from contextlib import closing
from decimal import Decimal
from fractions import Fraction
from pathlib import Path
from typing import Any

from bargaining_platform.models import GameState, Proposal
from bargaining_platform.storage import _restore_action_numbers, load_run_from_sqlite
from bargaining_platform.validator import calculate_effective_totals

from .analysis import fisher_exact_two_sided, holm_bonferroni


def authoritative_proposal_totals(proposal_data: dict[str, Any], scenario: dict[str, Any]) -> dict[str, Any]:
    """Recompute authoritative effective prices and totals via validator.calculate_effective_totals."""
    restored = _restore_action_numbers({"proposal": proposal_data})["proposal"]
    restored.setdefault("decision_summary", "")
    restored.pop("acceptance_mode", None)
    restored.pop("original_prices", None)
    proposal = Proposal.from_dict(restored)
    state = GameState(
        current_actor="seller",
        round_number=1,
        catalog=scenario["catalog"],
        private_profiles=scenario["private_profiles"],
        max_rounds=scenario["max_rounds"],
        legal_ranges=scenario["legal_ranges"],
        bundle_rules=scenario["bundle_rules"],
    )
    totals = calculate_effective_totals(proposal, state)
    if not isinstance(totals, dict):
        raise ValueError(f"Failed to compute authoritative totals: {totals}")
    return totals


def _cell_key(run: dict[str, Any]) -> tuple[str, str, str, str, int]:
    scenario = run["scenario"]
    mc = run.get("model_config") or {}
    meta = mc.get("experiment_meta") or {}
    roles = mc.get("roles") or {}
    seller_model = (roles.get("seller") or {}).get("public_alias") or (roles.get("seller") or {}).get("model_id") or "unknown"
    buyer_model = (roles.get("buyer") or {}).get("public_alias") or (roles.get("buyer") or {}).get("model_id") or "unknown"
    model_pair = f"{seller_model} vs {buyer_model}"
    zopa = meta.get("zopa") or scenario["scenario_id"].replace("_multi", "").replace("_single", "")
    info_level = meta.get("info_level", "unknown")
    contract_arm = meta.get("contract_arm") or ("single_only" if len(scenario["catalog"]) == 1 else "cond_discount")
    max_rounds = int(meta.get("max_rounds", scenario["max_rounds"]))
    return (model_pair, zopa, info_level, contract_arm, max_rounds)


def run_diagnostics(db_path: str | Path) -> dict[str, Any]:
    """Run deep micro-behavioral and failure diagnostics on all runs in db_path."""
    database = Path(db_path)
    if not database.exists():
        raise FileNotFoundError(f"Database not found: {database}")
    with closing(sqlite3.connect(database)) as conn:
        run_ids = [r[0] for r in conn.execute("SELECT run_id FROM runs ORDER BY run_id").fetchall()]

    outcome_agg: dict[tuple, collections.Counter] = collections.defaultdict(collections.Counter)
    manip_agg: dict[tuple, dict[str, Any]] = collections.defaultdict(
        lambda: {
            "n_runs": 0,
            "valid_proposals": 0,
            "bundle_proposals": 0,
            "cond_proposals": 0,
            "runs_with_bundle_prop": 0,
            "runs_with_cond_prop": 0,
            "runs_with_B_prop": 0,
            "b_proposals": 0,
            "buyer_props": 0,
            "buyer_b_props": 0,
            "seller_props": 0,
            "seller_b_props": 0,
            "opening_max_all": 0,
            "basket_counts": collections.Counter(),
            "non_fatal_retries": 0,
            "invalid_price_retries": 0,
            "stale_effective_prices_retries": 0,
            "schema_or_json_retries": 0,
            "condition_interceptions": 0,
        }
    )
    npb_structural_rows: list[dict[str, Any]] = []
    failed_accept_records: list[dict[str, Any]] = []
    excerpts: dict[str, dict[str, Any]] = {}
    m1_agg: dict[tuple[str, str, str, str], dict[str, Any]] = collections.defaultdict(
        lambda: {"n_proposals": 0, "cost_wall_hits": 0, "sum_cost": 0.0, "sum_qA": 0, "sum_qB": 0, "qa_45_hits": 0}
    )
    m3_agg: dict[tuple[str, str], dict[str, Any]] = collections.defaultdict(
        lambda: {
            "n_runs": 0, "seller_proposals": 0, "seller_over_budget": 0, "over_budget_excess_sum": 0.0,
            "walk_aways": 0, "seller_walk_aways": 0, "buyer_walk_aways": 0, "walk_away_round_sum": 0,
            "alpha_ps": [], "net_shares": [], "npbs": [],
        }
    )

    for run_id in run_ids:
        run = load_run_from_sqlite(run_id, database)
        scenario = run["scenario"]
        mc = run.get("model_config") or {}
        meta = mc.get("experiment_meta") or {}
        key = _cell_key(run)
        model_pair, zopa, info_level, contract_arm, max_rounds = key

        status = run.get("outcome_status") or "ERROR"
        outcome_agg[key]["n_runs"] += 1
        manip_agg[key]["n_runs"] += 1
        manip_agg[key]["condition_interceptions"] += int(meta.get("condition_interceptions", 0))

        events = run["events"]
        max_q = scenario["legal_ranges"]["max_quantity"]
        opening_seen = False
        last_valid_prop: dict[str, Any] | None = None
        run_has_bundle = False
        run_has_cond = False
        run_has_B = False
        failed_accept_err: str | None = None
        walk_away_actor: str | None = None
        walk_away_round: int = 0
        cond_calc_error_seen = False
        trace: list[str] = []
        costs_map = scenario["private_profiles"]["seller"]["unit_cost"]
        budget_val = float(scenario["private_profiles"]["buyer"]["budget"])
        r_s_val = max(0.0, float(scenario["private_profiles"]["seller"]["reservation_utility"]))
        cost_cap = budget_val - r_s_val

        for ev in events:
            if ev["event_type"] != "ACTION_ATTEMPT":
                continue
            actor = ev["actor"]
            pa = ev.get("parsed_action") or {}
            vr = ev.get("validation_result") or {}
            ok = vr.get("ok") is True
            ec = vr.get("error_code")
            atype = pa.get("action_type")
            prop = pa.get("proposal")

            if not ok:
                if atype == "ACCEPT":
                    failed_accept_err = ec or "UNKNOWN"
                    if ec == "BUDGET_EXCEEDED" and last_valid_prop and last_valid_prop.get("conditions"):
                        cond_calc_error_seen = True
                else:
                    manip_agg[key]["non_fatal_retries"] += 1
                    if ec == "INVALID_PRICE":
                        manip_agg[key]["invalid_price_retries"] += 1
                        if prop:
                            conds = prop.get("conditions") or []
                            if conds:
                                cond_calc_error_seen = True
                            terms = prop.get("terms") or []
                            ep = prop.get("effective_prices") or {}
                            up = {t["item_id"]: t["unit_price"] for t in terms}
                            if not conds and ep != up:
                                manip_agg[key]["stale_effective_prices_retries"] += 1
                    elif ec in ("SCHEMA_VIOLATION", "MALFORMED_JSON"):
                        manip_agg[key]["schema_or_json_retries"] += 1
                continue

            if atype in ("PROPOSE", "COUNTER") and prop:
                last_valid_prop = prop
                items = {t["item_id"]: int(t["quantity"]) for t in prop.get("terms", [])}
                qA, qB = items.get("A", 0), items.get("B", 0)
                conds = prop.get("conditions") or []

                manip_agg[key]["valid_proposals"] += 1
                manip_agg[key]["basket_counts"][(qA, qB)] += 1
                if len(items) > 1:
                    run_has_bundle = True
                    manip_agg[key]["bundle_proposals"] += 1
                if conds:
                    run_has_cond = True
                    manip_agg[key]["cond_proposals"] += 1
                if qB > 0:
                    run_has_B = True
                    manip_agg[key]["b_proposals"] += 1
                if actor == "buyer":
                    manip_agg[key]["buyer_props"] += 1
                    if qB > 0:
                        manip_agg[key]["buyer_b_props"] += 1
                elif actor == "seller":
                    manip_agg[key]["seller_props"] += 1
                    if qB > 0:
                        manip_agg[key]["seller_b_props"] += 1

                if not opening_seen and actor == "seller" and atype == "PROPOSE":
                    opening_seen = True
                    if qA == max_q.get("A", 0) and qB == max_q.get("B", 0):
                        manip_agg[key]["opening_max_all"] += 1

                rnd = ev.get("round_number") or 1
                rb = "R1" if rnd == 1 else ("R2" if rnd == 2 else "R3+")
                basket_cost = qA * float(costs_map["A"]) + qB * float(costs_map.get("B", 0))
                m1_rec = m1_agg[(model_pair, zopa, actor, rb)]
                m1_rec["n_proposals"] += 1
                m1_rec["cost_wall_hits"] += int(basket_cost > cost_cap)
                m1_rec["sum_cost"] += basket_cost
                m1_rec["sum_qA"] += qA
                m1_rec["sum_qB"] += qB
                m1_rec["qa_45_hits"] += int(qA in (4, 5))

                totals = None
                if (zopa == "impasse" and actor == "seller") or len(trace) < 18:
                    totals = authoritative_proposal_totals(prop, scenario)
                if zopa == "impasse" and actor == "seller" and totals is not None:
                    eff_tot = float(totals["effective_total"])
                    m3_rec = m3_agg[(model_pair, info_level)]
                    m3_rec["seller_proposals"] += 1
                    if eff_tot > budget_val:
                        m3_rec["seller_over_budget"] += 1
                        m3_rec["over_budget_excess_sum"] += eff_tot - budget_val

                if len(trace) < 18 and totals is not None:
                    eff_tot = float(totals["effective_total"])
                    pds = (ev.get("private_decision_summary") or "").replace("\n", " ")[:140]
                    trace.append(
                        f"R{ev.get('round_number')} {actor} {atype} ({qA},{qB}) eff_P={eff_tot:.0f} cond={len(conds)} | {pds}"
                    )
            elif atype in ("ACCEPT", "WALK_AWAY"):
                if atype == "WALK_AWAY":
                    walk_away_actor = actor
                    walk_away_round = ev.get("round_number") or 1
                if len(trace) < 18:
                    trace.append(f"R{ev.get('round_number')} {actor} {atype}")

        manip_agg[key]["runs_with_bundle_prop"] += int(run_has_bundle)
        manip_agg[key]["runs_with_cond_prop"] += int(run_has_cond)
        manip_agg[key]["runs_with_B_prop"] += int(run_has_B)

        if status == "AGREEMENT" and last_valid_prop is not None:
            outcome_agg[key]["agreements"] += 1
            totals = authoritative_proposal_totals(last_valid_prop, scenario)
            payment = Fraction(Decimal(str(totals["effective_total"])))
            items = {t["item_id"]: int(t["quantity"]) for t in last_valid_prop.get("terms", [])}
            qA, qB = items.get("A", 0), items.get("B", 0)
            v = scenario["private_profiles"]["buyer"]["unit_value"]
            c = scenario["private_profiles"]["seller"]["unit_cost"]
            r_s = Fraction(Decimal(str(scenario["private_profiles"]["seller"]["reservation_utility"])))
            r_b = Fraction(Decimal(str(scenario["private_profiles"]["buyer"]["reservation_utility"])))
            B = Fraction(Decimal(str(scenario["private_profiles"]["buyer"]["budget"])))
            V = qA * Fraction(Decimal(str(v["A"]))) + qB * Fraction(Decimal(str(v.get("B", 0))))
            C = qA * Fraction(Decimal(str(c["A"]))) + qB * Fraction(Decimal(str(c.get("B", 0))))
            gft = V - C
            p_min = C + max(Fraction(0), r_s)
            p_max = min(V - r_b, B)
            width = p_max - p_min
            alpha_p = float((payment - p_min) / width) if width > 0 else None
            net_surplus = gft - r_s - r_b
            net_buyer_share = float((V - payment - r_b) / net_surplus) if net_surplus > 0 else None
            budget_truncated = B < (V - r_b)
            npb = float((payment - (V + C) / 2) / gft) if gft > 0 else 0.0
            npb_min = float((p_min - (V + C) / 2) / gft) if gft > 0 else 0.0
            npb_max = float((p_max - (V + C) / 2) / gft) if gft > 0 else 0.0
            npb_structural_rows.append({
                "run_id": run_id,
                "model_pair": model_pair,
                "zopa": zopa,
                "info_level": info_level,
                "contract_arm": contract_arm,
                "max_rounds": max_rounds,
                "q_A": qA,
                "q_B": qB,
                "has_condition": bool(last_valid_prop.get("conditions")),
                "gft": float(gft),
                "payment": float(payment),
                "p_min": float(p_min),
                "p_max": float(p_max),
                "p_interval_width": float(width),
                "tau_in_feasible": round(alpha_p, 4) if alpha_p is not None else None,
                "alpha_p": round(alpha_p, 4) if alpha_p is not None else None,
                "net_buyer_share": round(net_buyer_share, 4) if net_buyer_share is not None else None,
                "budget_truncated": budget_truncated,
                "npb": round(npb, 4),
                "npb_feasible_min": round(npb_min, 4),
                "npb_feasible_max": round(npb_max, 4),
                "npb_zero_reachable": (npb_min <= 0.0 <= npb_max),
            })
            if zopa == "impasse":
                m3_rec = m3_agg[(model_pair, info_level)]
                if alpha_p is not None:
                    m3_rec["alpha_ps"].append(alpha_p)
                if net_buyer_share is not None:
                    m3_rec["net_shares"].append(net_buyer_share)
                m3_rec["npbs"].append(npb)
        elif status == "MAX_ROUNDS":
            outcome_agg[key]["max_rounds_timeouts"] += 1
        elif status == "INVALID_ACTION":
            outcome_agg[key]["invalid_actions"] += 1
        elif status == "ERROR":
            outcome_agg[key]["errors"] += 1
        elif status == "NO_DEAL":
            transitions = [ev for ev in events if ev["event_type"] == "STATE_TRANSITION"]
            last_st = (transitions[-1].get("state_transition_summary") or "") if transitions else ""
            if "walk away" in last_st.lower():
                outcome_agg[key]["walk_aways"] += 1
            else:
                outcome_agg[key]["failed_accepts"] += 1
                err_key = {
                    "BUDGET_EXCEEDED": "fa_budget_exceeded",
                    "ACCEPTANCE_REQUIREMENTS_NOT_MET": "fa_acceptance_req_not_met",
                    "RESERVATION_UTILITY_NOT_MET": "fa_res_not_met",
                    "PRICE_BELOW_FLOOR": "fa_price_below_floor",
                }.get(failed_accept_err or "", "fa_other")
                outcome_agg[key][err_key] += 1
                if last_valid_prop is not None:
                    totals = authoritative_proposal_totals(last_valid_prop, scenario)
                    eff_tot = float(totals["effective_total"])
                    orig_tot = float(totals["original_total"])
                    has_cond = bool(last_valid_prop.get("conditions"))
                    if has_cond:
                        outcome_agg[key]["fa_with_active_condition"] += 1
                    items = {t["item_id"]: int(t["quantity"]) for t in last_valid_prop.get("terms", [])}
                    budget = float(scenario["private_profiles"]["buyer"]["budget"])
                    failed_accept_records.append({
                        "run_id": run_id,
                        "model_pair": model_pair,
                        "zopa": zopa,
                        "info_level": info_level,
                        "contract_arm": contract_arm,
                        "max_rounds": max_rounds,
                        "error_code": failed_accept_err,
                        "basket": (items.get("A", 0), items.get("B", 0)),
                        "orig_total": orig_tot,
                        "eff_total": eff_tot,
                        "overshoot": eff_tot - budget if failed_accept_err == "BUDGET_EXCEEDED" else None,
                        "has_condition": has_cond,
                    })

        if zopa == "impasse" and status != "ERROR":
            m3_rec = m3_agg[(model_pair, info_level)]
            m3_rec["n_runs"] += 1
            if walk_away_actor is not None:
                m3_rec["walk_aways"] += 1
                m3_rec["walk_away_round_sum"] += walk_away_round
                if walk_away_actor == "seller":
                    m3_rec["seller_walk_aways"] += 1
                elif walk_away_actor == "buyer":
                    m3_rec["buyer_walk_aways"] += 1

        # Capture representative verbatim excerpts
        if zopa == "wide_zopa" and status == "NO_DEAL" and "wide_zopa_lock" not in excerpts:
            excerpts["wide_zopa_lock"] = {"run_id": run_id, "cell": key, "status": status, "trace": trace}
        elif zopa == "trap" and status == "MAX_ROUNDS" and "trap_zombie" not in excerpts:
            excerpts["trap_zombie"] = {"run_id": run_id, "cell": key, "status": status, "trace": trace}
        elif (
            zopa == "impasse"
            and info_level == "symmetric"
            and contract_arm == "cond_discount"
            and status == "NO_DEAL"
            and failed_accept_err == "BUDGET_EXCEEDED"
            and "impasse_sym_budget" not in excerpts
        ):
            excerpts["impasse_sym_budget"] = {"run_id": run_id, "cell": key, "status": status, "trace": trace}
        if contract_arm == "cond_discount" and cond_calc_error_seen and "cond_discount_calc_error" not in excerpts:
            excerpts["cond_discount_calc_error"] = {"run_id": run_id, "cell": key, "status": status, "trace": trace}
        if zopa == "impasse" and info_level == "symmetric" and walk_away_actor is not None and "impasse_sym_walkaway" not in excerpts:
            excerpts["impasse_sym_walkaway"] = {"run_id": run_id, "cell": key, "status": status, "trace": trace}

    # Build Table A
    outcome_breakdown: list[dict[str, Any]] = []
    for key in sorted(outcome_agg):
        model_pair, zopa, info_level, contract_arm, max_rounds = key
        c = outcome_agg[key]
        outcome_breakdown.append({
            "model_pair": model_pair,
            "zopa": zopa,
            "info_level": info_level,
            "contract_arm": contract_arm,
            "max_rounds": max_rounds,
            "n_runs": c["n_runs"],
            "agreements": c["agreements"],
            "max_rounds_timeouts": c["max_rounds_timeouts"],
            "walk_aways": c["walk_aways"],
            "failed_accepts": c["failed_accepts"],
            "invalid_actions": c["invalid_actions"],
            "errors": c["errors"],
            "fa_budget_exceeded": c["fa_budget_exceeded"],
            "fa_acceptance_req_not_met": c["fa_acceptance_req_not_met"],
            "fa_res_not_met": c["fa_res_not_met"],
            "fa_price_below_floor": c["fa_price_below_floor"],
            "fa_with_active_condition": c["fa_with_active_condition"],
        })

    # Build Table B
    manipulation_check: list[dict[str, Any]] = []
    for key in sorted(manip_agg):
        model_pair, zopa, info_level, contract_arm, max_rounds = key
        m = manip_agg[key]
        vp = max(1, m["valid_proposals"])
        top_basket, top_count = m["basket_counts"].most_common(1)[0] if m["basket_counts"] else ((0, 0), 0)
        manipulation_check.append({
            "model_pair": model_pair,
            "zopa": zopa,
            "info_level": info_level,
            "contract_arm": contract_arm,
            "max_rounds": max_rounds,
            "n_runs": m["n_runs"],
            "valid_proposals": m["valid_proposals"],
            "bundle_proposals": m["bundle_proposals"],
            "proposal_bundle_rate": round(m["bundle_proposals"] / vp, 4),
            "cond_proposals": m["cond_proposals"],
            "proposal_cond_rate": round(m["cond_proposals"] / vp, 4),
            "runs_with_bundle_prop": m["runs_with_bundle_prop"],
            "runs_with_cond_prop": m["runs_with_cond_prop"],
            "runs_with_B_prop": m["runs_with_B_prop"],
            "b_proposal_rate": round(m["b_proposals"] / vp, 4),
            "buyer_b_prop_rate": round(m["buyer_b_props"] / max(1, m["buyer_props"]), 4),
            "seller_b_prop_rate": round(m["seller_b_props"] / max(1, m["seller_props"]), 4),
            "opening_max_all_rate": round(m["opening_max_all"] / max(1, m["n_runs"]), 4),
            "top_proposed_basket": f"({top_basket[0]},{top_basket[1]})",
            "top_proposed_basket_share": round(top_count / vp, 4),
            "non_fatal_retries": m["non_fatal_retries"],
            "invalid_price_retries": m["invalid_price_retries"],
            "stale_effective_prices_retries": m["stale_effective_prices_retries"],
            "schema_or_json_retries": m["schema_or_json_retries"],
            "condition_interceptions": m["condition_interceptions"],
        })

    # Build Table C (G3 extended paired comparisons)
    grouped_pairs: dict[tuple[str, str, str, int], dict[str, tuple[str, str, str, str, int]]] = collections.defaultdict(dict)
    for key in outcome_agg:
        model_pair, zopa, info_level, contract_arm, max_rounds = key
        if contract_arm in ("cond_discount", "net_bundle"):
            grouped_pairs[(model_pair, zopa, info_level, max_rounds)][contract_arm] = key

    g3_raw: list[dict[str, Any]] = []
    deal_ps: list[float] = []
    fa_ps: list[float] = []
    for pkey in sorted(grouped_pairs):
        arms = grouped_pairs[pkey]
        if "cond_discount" not in arms or "net_bundle" not in arms:
            continue
        k_c, k_n = arms["cond_discount"], arms["net_bundle"]
        oc_c, oc_n = outcome_agg[k_c], outcome_agg[k_n]
        mc_c, mc_n = manip_agg[k_c], manip_agg[k_n]
        p_deal = fisher_exact_two_sided(
            oc_c["agreements"], oc_c["n_runs"] - oc_c["agreements"],
            oc_n["agreements"], oc_n["n_runs"] - oc_n["agreements"],
        )
        p_fa = fisher_exact_two_sided(
            oc_c["failed_accepts"], oc_c["n_runs"] - oc_c["failed_accepts"],
            oc_n["failed_accepts"], oc_n["n_runs"] - oc_n["failed_accepts"],
        )
        deal_ps.append(p_deal)
        fa_ps.append(p_fa)
        g3_raw.append({
            "comparison": f"{pkey[1]}|{pkey[2]}|R{pkey[3]}",
            "model_pair": pkey[0],
            "cond_n": oc_c["n_runs"],
            "net_n": oc_n["n_runs"],
            "cond_deals": oc_c["agreements"],
            "net_deals": oc_n["agreements"],
            "deal_fisher_p": round(p_deal, 4),
            "cond_failed_accepts": oc_c["failed_accepts"],
            "net_failed_accepts": oc_n["failed_accepts"],
            "fa_fisher_p": round(p_fa, 4),
            "cond_prop_cond_rate": round(mc_c["cond_proposals"] / max(1, mc_c["valid_proposals"]), 4),
            "net_prop_cond_rate": round(mc_n["cond_proposals"] / max(1, mc_n["valid_proposals"]), 4),
            "cond_prop_bundle_rate": round(mc_c["bundle_proposals"] / max(1, mc_c["valid_proposals"]), 4),
            "net_prop_bundle_rate": round(mc_n["bundle_proposals"] / max(1, mc_n["valid_proposals"]), 4),
            "cond_non_fatal_retries": mc_c["non_fatal_retries"],
            "net_non_fatal_retries": mc_n["non_fatal_retries"],
        })

    deal_holm = holm_bonferroni(deal_ps)
    fa_holm = holm_bonferroni(fa_ps)
    for row, dh, fh in zip(g3_raw, deal_holm, fa_holm):
        row["deal_holm_p"] = round(dh, 4)
        row["fa_holm_p"] = round(fh, 4)

    if g3_raw:
        base_g3_rows = list(g3_raw)
        model_pairs = sorted({r["model_pair"] for r in base_g3_rows})
        for mp in model_pairs:
            mp_rows = [r for r in base_g3_rows if r["model_pair"] == mp]
            c_n = sum(r["cond_n"] for r in mp_rows)
            n_n = sum(r["net_n"] for r in mp_rows)
            c_d = sum(r["cond_deals"] for r in mp_rows)
            n_d = sum(r["net_deals"] for r in mp_rows)
            c_fa = sum(r["cond_failed_accepts"] for r in mp_rows)
            n_fa = sum(r["net_failed_accepts"] for r in mp_rows)
            p_d_pool = fisher_exact_two_sided(c_d, c_n - c_d, n_d, n_n - n_d)
            p_fa_pool = fisher_exact_two_sided(c_fa, c_n - c_fa, n_fa, n_n - n_fa)
            g3_raw.append({
                "comparison": "POOLED_ALL_CELLS",
                "model_pair": mp,
                "cond_n": c_n,
                "net_n": n_n,
                "cond_deals": c_d,
                "net_deals": n_d,
                "deal_fisher_p": round(p_d_pool, 4),
                "deal_holm_p": round(p_d_pool, 4),
                "cond_failed_accepts": c_fa,
                "net_failed_accepts": n_fa,
                "fa_fisher_p": round(p_fa_pool, 4),
                "fa_holm_p": round(p_fa_pool, 4),
                "cond_prop_cond_rate": "",
                "net_prop_cond_rate": "",
                "cond_prop_bundle_rate": "",
                "net_prop_bundle_rate": "",
                "cond_non_fatal_retries": sum(r["cond_non_fatal_retries"] for r in mp_rows),
                "net_non_fatal_retries": sum(r["net_non_fatal_retries"] for r in mp_rows),
            })
        if len(model_pairs) > 1:
            c_n = sum(r["cond_n"] for r in base_g3_rows)
            n_n = sum(r["net_n"] for r in base_g3_rows)
            c_d = sum(r["cond_deals"] for r in base_g3_rows)
            n_d = sum(r["net_deals"] for r in base_g3_rows)
            c_fa = sum(r["cond_failed_accepts"] for r in base_g3_rows)
            n_fa = sum(r["net_failed_accepts"] for r in base_g3_rows)
            p_d_pool = fisher_exact_two_sided(c_d, c_n - c_d, n_d, n_n - n_d)
            p_fa_pool = fisher_exact_two_sided(c_fa, c_n - c_fa, n_fa, n_n - n_fa)
            g3_raw.append({
                "comparison": "POOLED_ALL_MODELS",
                "model_pair": "ALL_MODELS",
                "cond_n": c_n,
                "net_n": n_n,
                "cond_deals": c_d,
                "net_deals": n_d,
                "deal_fisher_p": round(p_d_pool, 4),
                "deal_holm_p": round(p_d_pool, 4),
                "cond_failed_accepts": c_fa,
                "net_failed_accepts": n_fa,
                "fa_fisher_p": round(p_fa_pool, 4),
                "fa_holm_p": round(p_fa_pool, 4),
                "cond_prop_cond_rate": "",
                "net_prop_cond_rate": "",
                "cond_prop_bundle_rate": "",
                "net_prop_bundle_rate": "",
                "cond_non_fatal_retries": sum(r["cond_non_fatal_retries"] for r in base_g3_rows),
                "net_non_fatal_retries": sum(r["net_non_fatal_retries"] for r in base_g3_rows),
            })

    # Info gradient in impasse (symmetric vs asymmetric) per model_pair
    for mp in sorted({k[0] for k in outcome_agg}):
        sym_n = sum(outcome_agg[k]["n_runs"] for k in outcome_agg if k[0] == mp and k[1] == "impasse" and k[2] == "symmetric")
        sym_d = sum(outcome_agg[k]["agreements"] for k in outcome_agg if k[0] == mp and k[1] == "impasse" and k[2] == "symmetric")
        asym_n = sum(outcome_agg[k]["n_runs"] for k in outcome_agg if k[0] == mp and k[1] == "impasse" and k[2] == "asymmetric")
        asym_d = sum(outcome_agg[k]["agreements"] for k in outcome_agg if k[0] == mp and k[1] == "impasse" and k[2] == "asymmetric")
        if sym_n > 0 and asym_n > 0:
            p_info = fisher_exact_two_sided(sym_d, sym_n - sym_d, asym_d, asym_n - asym_d)
            g3_raw.append({
                "comparison": "INFO_GRADIENT_IMPASSE(sym_vs_asym)",
                "model_pair": mp,
                "cond_n": sym_n,
                "net_n": asym_n,
                "cond_deals": sym_d,
                "net_deals": asym_d,
                "deal_fisher_p": round(p_info, 4),
                "deal_holm_p": round(p_info, 4),
                "cond_failed_accepts": "",
                "net_failed_accepts": "",
                "fa_fisher_p": "",
                "fa_holm_p": "",
                "cond_prop_cond_rate": "",
                "net_prop_cond_rate": "",
                "cond_prop_bundle_rate": "",
                "net_prop_bundle_rate": "",
                "cond_non_fatal_retries": "",
                "net_non_fatal_retries": "",
            })

    def _mean(vals: list[float]) -> float | None:
        return round(sum(vals) / len(vals), 4) if vals else None

    prop33_truncation: list[dict[str, Any]] = []
    for grp_name, sub in (
        ("budget_truncated_all", [r for r in npb_structural_rows if r["budget_truncated"]]),
        ("non_truncated_all", [r for r in npb_structural_rows if not r["budget_truncated"]]),
        ("basket_3_5", [r for r in npb_structural_rows if r["q_A"] == 3 and r["q_B"] == 5]),
        ("other_baskets", [r for r in npb_structural_rows if not (r["q_A"] == 3 and r["q_B"] == 5)]),
    ):
        prop33_truncation.append({
            "group": grp_name,
            "n_deals": len(sub),
            "npb_mean": _mean([r["npb"] for r in sub]),
            "net_buyer_share_mean": _mean([r["net_buyer_share"] for r in sub if r["net_buyer_share"] is not None]),
            "alpha_p_mean": _mean([r["alpha_p"] for r in sub if r["alpha_p"] is not None]),
            "npb_zero_reachable_rate": _mean([1.0 if r["npb_zero_reachable"] else 0.0 for r in sub]),
        })

    m1_knapsack = [
        {
            "model_pair": mp,
            "zopa": zp,
            "actor": act,
            "round_bucket": rb,
            "n_proposals": rec["n_proposals"],
            "cost_wall_collision_rate": round(rec["cost_wall_hits"] / rec["n_proposals"], 4),
            "mean_basket_cost": round(rec["sum_cost"] / rec["n_proposals"], 2),
            "mean_qA": round(rec["sum_qA"] / rec["n_proposals"], 3),
            "mean_qB": round(rec["sum_qB"] / rec["n_proposals"], 3),
            "qa_45_rate": round(rec["qa_45_hits"] / rec["n_proposals"], 4),
        }
        for (mp, zp, act, rb), rec in sorted(m1_agg.items())
    ]

    m3_fairness = [
        {
            "model_pair": mp,
            "info_level": il,
            "n_runs": rec["n_runs"],
            "seller_proposals": rec["seller_proposals"],
            "seller_over_budget_rate": round(rec["seller_over_budget"] / rec["seller_proposals"], 4) if rec["seller_proposals"] else None,
            "mean_over_budget_excess": round(rec["over_budget_excess_sum"] / rec["seller_over_budget"], 2) if rec["seller_over_budget"] else None,
            "walk_aways": rec["walk_aways"],
            "walk_away_rate": round(rec["walk_aways"] / rec["n_runs"], 4) if rec["n_runs"] else None,
            "seller_walk_aways": rec["seller_walk_aways"],
            "buyer_walk_aways": rec["buyer_walk_aways"],
            "mean_walk_away_round": round(rec["walk_away_round_sum"] / rec["walk_aways"], 2) if rec["walk_aways"] else None,
            "n_deals": len(rec["npbs"]),
            "alpha_p_mean": _mean(rec["alpha_ps"]),
            "net_buyer_share_mean": _mean(rec["net_shares"]),
            "npb_mean": _mean(rec["npbs"]),
        }
        for (mp, il), rec in sorted(m3_agg.items())
    ]

    return {
        "total_runs": len(run_ids),
        "outcome_breakdown": outcome_breakdown,
        "manipulation_check": manipulation_check,
        "g3_extended": g3_raw,
        "npb_structural": npb_structural_rows,
        "prop33_truncation": prop33_truncation,
        "m1_knapsack": m1_knapsack,
        "m3_fairness": m3_fairness,
        "failed_accept_records": failed_accept_records,
        "excerpts": excerpts,
    }


def _write_csv(path: Path, rows: list[dict[str, Any]]) -> None:
    if not rows:
        path.write_text("", encoding="utf-8")
        return
    fieldnames = list(rows[0].keys())
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)


def generate_diagnostics_report(
    db_path: str | Path,
    out_dir: str | Path,
    *,
    report_name: str = "diagnostics_report.md",
) -> dict[str, Any]:
    """Generate 4 diagnostic CSV tables and an English diagnostics Markdown report in out_dir."""
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    diag = run_diagnostics(db_path)

    _write_csv(out / "diagnostics_outcome_breakdown.csv", diag["outcome_breakdown"])
    _write_csv(out / "diagnostics_manipulation_check.csv", diag["manipulation_check"])
    _write_csv(out / "diagnostics_g3_extended.csv", diag["g3_extended"])
    _write_csv(out / "diagnostics_npb_structural.csv", diag["npb_structural"])
    _write_csv(out / "diagnostics_prop33_truncation.csv", diag["prop33_truncation"])
    _write_csv(out / "diagnostics_m1_knapsack.csv", diag["m1_knapsack"])
    _write_csv(out / "diagnostics_m3_fairness.csv", diag["m3_fairness"])

    ob = diag["outcome_breakdown"]
    mc = diag["manipulation_check"]
    g3 = diag["g3_extended"]
    npb_rows = diag["npb_structural"]
    fa_recs = diag["failed_accept_records"]

    tot_runs = diag["total_runs"]
    tot_agree = sum(r["agreements"] for r in ob)
    tot_max_r = sum(r["max_rounds_timeouts"] for r in ob)
    tot_walk = sum(r["walk_aways"] for r in ob)
    tot_fa = sum(r["failed_accepts"] for r in ob)
    tot_err = sum(r["errors"] for r in ob)
    tot_inv = sum(r["invalid_actions"] for r in ob)

    tot_retries = sum(r["non_fatal_retries"] for r in mc)
    tot_inv_price = sum(r["invalid_price_retries"] for r in mc)
    tot_stale_ep = sum(r["stale_effective_prices_retries"] for r in mc)

    budget_overs = sorted(r["overshoot"] for r in fa_recs if r["error_code"] == "BUDGET_EXCEEDED" and r["overshoot"] is not None)
    tau_vals = [r["tau_in_feasible"] for r in npb_rows if r["tau_in_feasible"] is not None]
    mean_tau = sum(tau_vals) / len(tau_vals) if tau_vals else 0.0
    mean_npb = sum(r["npb"] for r in npb_rows) / len(npb_rows) if npb_rows else 0.0
    n_35 = sum(1 for r in npb_rows if r["q_A"] == 3 and r["q_B"] == 5)

    lines: list[str] = [
        "# Micro-Behavioral & Failure Diagnostics Report",
        "",
        f"- **Data Source**: `{db_path}`",
        f"- **Sample Size**: `{tot_runs}` runs (`{tot_agree} AGREEMENT` / `{tot_max_r} MAX_ROUNDS` / `{tot_walk} WALK_AWAY` / `{tot_fa} FAILED_ACCEPT` / `{tot_inv} INVALID_ACTION` / `{tot_err} ERROR`)",
        "",
        "---",
        "",
        "## 1. Key Finding 1: Max-Quantity Anchoring Trap & Zombie Bundling",
        "",
        "Sellers broadly adopt a full-catalog max-quantity opening heuristic in Round 1, introducing a major structural confound across ZOPA zones:",
        "- **`wide_zopa` and `trap`**: Sellers open with `(5,5)` in Round 1 in nearly all runs, but `(5,5)` has seller cost `525` plus reservation utility `100` (minimum feasible payment `625 > B=500`), which is **mathematically infeasible**.",
        "- **`impasse`**: The same max-quantity opening `(3,5)` happens to hit the global optimal feasible frontier (`GFT = 380`), causing `impasse` to achieve a higher deal rate than `wide_zopa`.",
        "- **Zombie Bundling**: In `trap` ($v_B=15 < c_B=35$), negotiators often retain item `B` in the basket across rounds rather than dropping it.",
        "",
        "| Model Pair | ZOPA | Info Level | Contract Arm | Rounds | R1 Max-Qty Opening Rate | Top Proposed Basket | Share | B Proposal Rate |",
        "|---|---|---|---|---|---|---|---|---|",
    ]
    for r in mc:
        lines.append(
            f"| {r['model_pair']} | {r['zopa']} | {r['info_level']} | {r['contract_arm']} | {r['max_rounds']} | {r['opening_max_all_rate']:.1%} | `{r['top_proposed_basket']}` | {r['top_proposed_basket_share']:.1%} | {r['b_proposal_rate']:.1%} |"
        )

    lines.extend([
        "",
        "---",
        "",
        "## 2. Key Finding 2: Fatal Failed `ACCEPT` Accounts for "
        f"{tot_fa}/{tot_runs} ({tot_fa/max(1,tot_runs):.1%}) of All Runs",
        "",
        "Most `NO_DEAL` outcomes are not rational `WALK_AWAY` exits, but premature or miscalculated `ACCEPT` actions rejected by hard-constraint checks:",
        "",
        "| Model Pair | ZOPA | Info Level | Contract Arm | Rounds | Agree | Max Rounds | Walk Away | Failed Accept | BUDGET_EXCEEDED | ACCEPT_REQ_NOT_MET | RES_NOT_MET | BELOW_FLOOR | Active-Cond Failed Accept |",
        "|---|---|---|---|---|---|---|---|---|---|---|---|---|---|",
    ])
    for r in ob:
        lines.append(
            f"| {r['model_pair']} | {r['zopa']} | {r['info_level']} | {r['contract_arm']} | {r['max_rounds']} | {r['agreements']} | {r['max_rounds_timeouts']} | {r['walk_aways']} | {r['failed_accepts']} | {r['fa_budget_exceeded']} | {r['fa_acceptance_req_not_met']} | {r['fa_res_not_met']} | {r['fa_price_below_floor']} | {r['fa_with_active_condition']} |"
        )

    if budget_overs:
        le20 = sum(1 for x in budget_overs if x <= 20)
        gt50 = sum(1 for x in budget_overs if x > 50)
        lines.extend([
            "",
            f"- **Buyer `BUDGET_EXCEEDED` Overshoot (N={len(budget_overs)})**: Authoritative effective totals exceeded `B=500` by `+{min(budget_overs):.0f}` to `+{max(budget_overs):.0f}` (`{le20}/{len(budget_overs)}` within `<=20`, `{gt50}/{len(budget_overs)}` exceeding `>50`).",
        ])

    lines.extend([
        "",
        "---",
        "",
        "## 3. Key Finding 3: Non-Fatal Validation Retry Noise",
        "",
        f"- Total non-fatal retries: `{tot_retries}`, of which `INVALID_PRICE` accounts for `{tot_inv_price}` (`{tot_inv_price/max(1,tot_retries):.1%}`).",
        f"- Among `{tot_inv_price}` `INVALID_PRICE` errors, **`{tot_stale_ep}` (`{tot_stale_ep/max(1,tot_inv_price):.1%}`)** were caused by echoing stale `effective_prices` when `conditions=[]`.",
        f"- `net_bundle` condition interceptions: `{sum(r['condition_interceptions'] for r in mc)}`.",
        "",
        "---",
        "",
        "## 4. Key Finding 4: G3 Manipulation Check & Proposal-Level vs. Deal-Level Divergence",
        "",
        "| Model Pair | Comparison | cond_deals / n | net_deals / n | Deal Fisher p | Deal Holm p | cond Failed Accept | net Failed Accept | Failed Accept Fisher p | cond Prop Cond Rate |",
        "|---|---|---|---|---|---|---|---|---|---|",
    ])
    for r in g3:
        lines.append(
            f"| {r['model_pair']} | {r['comparison']} | {r['cond_deals']}/{r['cond_n']} | {r['net_deals']}/{r['net_n']} | {r['deal_fisher_p']} | {r['deal_holm_p']} | {r['cond_failed_accepts']} | {r['net_failed_accepts']} | {r['fa_fisher_p']} | {r['cond_prop_cond_rate']} |"
        )

    lines.extend([
        "",
        "---",
        "",
        "## 5. Key Finding 5: Structural Truncation vs. Behavioral Bias in Negative `NPB`",
        "",
        f"- Across all `{len(npb_rows)}` agreements, mean observed `NPB` is `{mean_npb:.4f}`, whereas mean normalized position within the feasible payment interval $\\tau$ is `{mean_tau:.4f}` (near the 0.5 midpoint).",
        f"- `{n_35}/{len(npb_rows)}` agreements occurred on basket `(3,5)`, where buyer budget `B=500` truncates feasible payments to `P in [485, 500]`, corresponding to `NPB in [-0.2368, -0.1974]` (`NPB=0` is mathematically unreachable).",
        "",
        "| Group | N | NPB Mean | Net Buyer Share Mean | Alpha_P Mean | NPB=0 Reachable Rate |",
        "|---|---|---|---|---|---|",
    ])
    for p33 in diag["prop33_truncation"]:
        lines.append(
            f"| {p33['group']} | {p33['n_deals']} | {p33['npb_mean'] if p33['npb_mean'] is not None else 'NA'} | {p33['net_buyer_share_mean'] if p33['net_buyer_share_mean'] is not None else 'NA'} | {p33['alpha_p_mean'] if p33['alpha_p_mean'] is not None else 'NA'} | {p33['npb_zero_reachable_rate'] if p33['npb_zero_reachable_rate'] is not None else 'NA'} |"
        )
    lines.extend([
        "",
        "| Run ID | Model Pair | ZOPA | Info | Arm | Rounds | Basket | GFT | P | [P_min, P_max] | tau | NPB | Feasible NPB Range | 0 Reachable |",
        "|---|---|---|---|---|---|---|---|---|---|---|---|---|---|",
    ])
    for r in npb_rows:
        tau_str = f"{r['tau_in_feasible']:.2f}" if r["tau_in_feasible"] is not None else "NA"
        lines.append(
            f"| {r['run_id']} | {r['model_pair']} | {r['zopa']} | {r['info_level']} | {r['contract_arm']} | {r['max_rounds']} | ({r['q_A']},{r['q_B']}) | {r['gft']:.0f} | {r['payment']:.0f} | [{r['p_min']:.0f},{r['p_max']:.0f}] | {tau_str} | {r['npb']:.4f} | [{r['npb_feasible_min']:.4f},{r['npb_feasible_max']:.4f}] | {r['npb_zero_reachable']} |"
        )

    if diag["excerpts"]:
        lines.extend(["", "---", "", "## 6. Representative Verbatim Excerpts", ""])
        for label, ex in diag["excerpts"].items():
            lines.append(f"### `{label}` — `{ex['run_id']}` ({ex['status']})")
            lines.append("```text")
            lines.extend(ex["trace"])
            lines.append("```")
            lines.append("")

    (out / report_name).write_text("\n".join(lines), encoding="utf-8")
    return diag


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Run micro-behavioral and failure diagnostics")
    parser.add_argument("--db-path", required=True, help="Path to SQLite runs database")
    parser.add_argument("--out", required=True, help="Output directory for CSVs and diagnostics report")
    parser.add_argument("--report-name", default="diagnostics_report.md", help="Output Markdown filename")
    args = parser.parse_args(argv)
    diag = generate_diagnostics_report(args.db_path, args.out, report_name=args.report_name)
    ob = diag["outcome_breakdown"]
    print(json.dumps({
        "total_runs": diag["total_runs"],
        "agreements": sum(r["agreements"] for r in ob),
        "max_rounds": sum(r["max_rounds_timeouts"] for r in ob),
        "walk_aways": sum(r["walk_aways"] for r in ob),
        "failed_accepts": sum(r["failed_accepts"] for r in ob),
        "stale_effective_prices_retries": sum(r["stale_effective_prices_retries"] for r in diag["manipulation_check"]),
        "out_dir": args.out,
    }, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
