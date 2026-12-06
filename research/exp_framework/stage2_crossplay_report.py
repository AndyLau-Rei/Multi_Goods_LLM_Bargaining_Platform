"""Stage 2B cross-provider hypothesis testing and English reporting (H-CrossProvider)."""

from __future__ import annotations

import argparse
import collections
import csv
import json
import math
import sqlite3
from contextlib import closing
from pathlib import Path
from typing import Any

import numpy as np

from .analysis import (
    bootstrap_ci,
    fisher_exact_two_sided,
    holm_bonferroni,
    load_experiment_records,
    mann_whitney_u,
    wilson_ci,
)
from .batch_runner import verify_db_replays
from .diagnostics import run_diagnostics


def _betacf(a: float, b: float, x: float) -> float:
    """Modified Lentz continued fraction for the regularized incomplete beta function."""
    max_iter = 200
    eps = 3.0e-12
    fpmin = 1.0e-30
    qab = a + b
    qap = a + 1.0
    qam = a - 1.0
    c = 1.0
    d = 1.0 - qab * x / qap
    if abs(d) < fpmin:
        d = fpmin
    d = 1.0 / d
    h = d
    for m in range(1, max_iter + 1):
        m2 = 2 * m
        aa = m * (b - m) * x / ((qam + m2) * (a + m2))
        d = 1.0 + aa * d
        if abs(d) < fpmin:
            d = fpmin
        c = 1.0 + aa / c
        if abs(c) < fpmin:
            c = fpmin
        d = 1.0 / d
        h *= d * c
        aa = -(a + m) * (qab + m) * x / ((a + m2) * (qap + m2))
        d = 1.0 + aa * d
        if abs(d) < fpmin:
            d = fpmin
        c = 1.0 + aa / c
        if abs(c) < fpmin:
            c = fpmin
        d = 1.0 / d
        delta = d * c
        h *= delta
        if abs(delta - 1.0) < eps:
            break
    return h


def _betainc(a: float, b: float, x: float) -> float:
    """Regularized incomplete beta function I_x(a, b) for 0 <= x <= 1."""
    if x <= 0.0:
        return 0.0
    if x >= 1.0:
        return 1.0
    bt = math.exp(
        math.lgamma(a + b)
        - math.lgamma(a)
        - math.lgamma(b)
        + a * math.log(x)
        + b * math.log(1.0 - x)
    )
    if x < (a + 1.0) / (a + b + 2.0):
        return bt * _betacf(a, b, x) / a
    return 1.0 - bt * _betacf(b, a, 1.0 - x) / b


def _f_sf(f_stat: float, df1: int, df2: int) -> float | None:
    """Exact upper-tail survival function P(F_{df1, df2} >= f_stat)."""
    if df1 <= 0 or df2 <= 0:
        return None
    if f_stat <= 0.0:
        return 1.0
    x = df2 / (df2 + df1 * f_stat)
    val = _betainc(df2 / 2.0, df1 / 2.0, x)
    return float(min(1.0, max(0.0, val)))


def _ols_sse_and_rank(x_mat: np.ndarray, y: np.ndarray) -> tuple[float, int]:
    coef, *_ = np.linalg.lstsq(x_mat, y, rcond=None)
    resid = y - x_mat @ coef
    sse = float(np.sum(resid * resid))
    rank = int(np.linalg.matrix_rank(x_mat))
    return sse, rank


def two_way_anova_type2(
    rows: list[dict[str, Any]],
    factor_a: str,
    factor_b: str,
    value_key: str,
) -> dict[str, Any]:
    """Compute rank-aware Type II Two-Way ANOVA (factor_a x factor_b) using OLS."""
    valid = [
        r for r in rows
        if r.get(value_key) is not None
        and r.get(factor_a) is not None
        and r.get(factor_b) is not None
    ]
    n_obs = len(valid)
    if n_obs < 2:
        return {
            "n_obs": n_obs,
            "df_total": max(0, n_obs - 1),
            "ss_total": 0.0,
            "seller_model": {"ss": 0.0, "df": 0, "ms": None, "f_stat": None, "p_value": None, "eta_sq": None, "partial_eta_sq": None},
            "buyer_model": {"ss": 0.0, "df": 0, "ms": None, "f_stat": None, "p_value": None, "eta_sq": None, "partial_eta_sq": None},
            "interaction": {"ss": 0.0, "df": 0, "ms": None, "f_stat": None, "p_value": None, "eta_sq": None, "partial_eta_sq": None},
            "residual": {"ss": 0.0, "df": 0, "ms": None},
        }

    y = np.asarray([float(r[value_key]) for r in valid], dtype=float)
    levels_a = sorted({str(r[factor_a]) for r in valid})
    levels_b = sorted({str(r[factor_b]) for r in valid})
    idx_a = {lvl: i for i, lvl in enumerate(levels_a)}
    idx_b = {lvl: i for i, lvl in enumerate(levels_b)}

    x_0 = np.ones((n_obs, 1), dtype=float)
    dummies_a = np.zeros((n_obs, max(0, len(levels_a) - 1)), dtype=float)
    dummies_b = np.zeros((n_obs, max(0, len(levels_b) - 1)), dtype=float)
    cell_pairs = sorted({(str(r[factor_a]), str(r[factor_b])) for r in valid})
    cell_idx = {pair: i for i, pair in enumerate(cell_pairs)}
    x_full = np.zeros((n_obs, len(cell_pairs)), dtype=float)

    for i, r in enumerate(valid):
        a_val = str(r[factor_a])
        b_val = str(r[factor_b])
        ia = idx_a[a_val]
        ib = idx_b[b_val]
        if ia > 0:
            dummies_a[i, ia - 1] = 1.0
        if ib > 0:
            dummies_b[i, ib - 1] = 1.0
        x_full[i, cell_idx[(a_val, b_val)]] = 1.0

    x_a = np.hstack([x_0, dummies_a]) if dummies_a.shape[1] else x_0
    x_b = np.hstack([x_0, dummies_b]) if dummies_b.shape[1] else x_0
    x_add = np.hstack([x_0, dummies_a, dummies_b])

    sse_0, _ = _ols_sse_and_rank(x_0, y)
    sse_a, rank_a = _ols_sse_and_rank(x_a, y)
    sse_b, rank_b = _ols_sse_and_rank(x_b, y)
    sse_add, rank_add = _ols_sse_and_rank(x_add, y)
    sse_full, rank_full = _ols_sse_and_rank(x_full, y)

    ss_total = max(0.0, sse_0)
    df_total = n_obs - 1
    ss_resid = max(0.0, sse_full)
    df_resid = max(0, n_obs - rank_full)
    ms_resid = (ss_resid / df_resid) if df_resid > 0 else None

    def _term_stats(ss_val: float, df_val: int) -> dict[str, Any]:
        ss_c = max(0.0, ss_val)
        ms_val = (ss_c / df_val) if df_val > 0 else None
        f_stat = None
        p_value = None
        if df_val > 0 and ms_resid is not None and ms_val is not None:
            if ms_resid <= 1e-15:
                if ss_c <= 1e-15:
                    f_stat = 0.0
                    p_value = 1.0
            else:
                f_stat = ms_val / ms_resid
                p_value = _f_sf(f_stat, df_val, df_resid)
        eta_sq = (ss_c / ss_total) if ss_total > 1e-15 else None
        partial_eta_sq = (ss_c / (ss_c + ss_resid)) if (ss_c + ss_resid) > 1e-15 else None
        return {
            "ss": ss_c,
            "df": df_val,
            "ms": ms_val,
            "f_stat": f_stat,
            "p_value": p_value,
            "eta_sq": eta_sq,
            "partial_eta_sq": partial_eta_sq,
        }

    return {
        "n_obs": n_obs,
        "df_total": df_total,
        "ss_total": ss_total,
        "seller_model": _term_stats(sse_b - sse_add, max(0, rank_add - rank_b)),
        "buyer_model": _term_stats(sse_a - sse_add, max(0, rank_add - rank_a)),
        "interaction": _term_stats(sse_add - sse_full, max(0, rank_full - rank_add)),
        "residual": {"ss": ss_resid, "df": df_resid, "ms": ms_resid},
    }


def _load_run_outcome_details(db_path: str | Path) -> dict[str, dict[str, Any]]:
    """Return per-run outcome category and fatal failed-ACCEPT actor/error attribution."""
    database = Path(db_path)
    details: dict[str, dict[str, Any]] = {}
    if not database.exists():
        return details

    with closing(sqlite3.connect(database)) as conn:
        run_rows = conn.execute("SELECT run_id, outcome_status FROM runs").fetchall()
        for run_id, status in run_rows:
            details[run_id] = {
                "outcome_category": status or "ERROR",
                "fatal_accept_actor": None,
                "fatal_accept_error": None,
            }

        event_rows = conn.execute(
            """
            SELECT run_id, event_type, actor, parsed_action_json, validation_result_json, state_transition_summary
            FROM events
            ORDER BY run_id, event_id
            """
        ).fetchall()

    for run_id, ev_type, actor, pa_json, vr_json, st_summary in event_rows:
        info = details.get(run_id)
        if info is None:
            continue
        if ev_type == "ACTION_ATTEMPT":
            pa = json.loads(pa_json) if pa_json else {}
            vr = json.loads(vr_json) if vr_json else {}
            if pa.get("action_type") == "ACCEPT" and vr.get("ok") is False:
                info["fatal_accept_actor"] = actor
                info["fatal_accept_error"] = vr.get("error_code") or "UNKNOWN"
        elif ev_type == "STATE_TRANSITION" and info["outcome_category"] == "NO_DEAL":
            if st_summary and "walk away" in st_summary.lower():
                info["outcome_category"] = "WALK_AWAY"
            elif info["fatal_accept_actor"] is not None:
                info["outcome_category"] = "FAILED_ACCEPT"

    for info in details.values():
        if info["outcome_category"] == "NO_DEAL" and info["fatal_accept_actor"] is not None:
            info["outcome_category"] = "FAILED_ACCEPT"
    return details


def _write_csv(path: Path, rows: list[dict[str, Any]], fieldnames: list[str] | None = None) -> None:
    if not rows and not fieldnames:
        path.write_text("", encoding="utf-8")
        return
    cols = fieldnames or list(rows[0].keys())
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=cols)
        writer.writeheader()
        writer.writerows(rows)


def _fmt(val: float | None, digits: int = 3) -> str:
    return "NA" if val is None else f"{val:.{digits}f}"


def _mean_or_none(values: list[float]) -> float | None:
    return float(np.mean(values)) if values else None


def _enrich_runs(
    records: list[dict[str, Any]],
    tau_by_run: dict[str, float],
    outcome_details: dict[str, dict[str, Any]],
) -> list[dict[str, Any]]:
    enriched: list[dict[str, Any]] = []
    for r in records:
        if r["is_error"]:
            continue
        det = outcome_details.get(r["run_id"], {})
        copy_r = dict(r)
        copy_r["pair_type"] = "selfplay" if r["seller_model"] == r["buyer_model"] else "crossplay"
        copy_r["tau_in_feasible"] = tau_by_run.get(r["run_id"])
        copy_r["outcome_category"] = det.get("outcome_category", r["outcome_status"])
        copy_r["fatal_accept_actor"] = det.get("fatal_accept_actor")
        copy_r["fatal_accept_error"] = det.get("fatal_accept_error")
        copy_r["deal_indicator"] = 1.0 if r["outcome_status"] == "AGREEMENT" else 0.0
        enriched.append(copy_r)
    return enriched


def _build_matrix_rows(runs: list[dict[str, Any]]) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    pairs = sorted({(r["seller_model"], r["buyer_model"]) for r in runs})
    for seller, buyer in pairs:
        sub = [r for r in runs if r["seller_model"] == seller and r["buyer_model"] == buyer]
        deals = [r for r in sub if r["outcome_status"] == "AGREEMENT"]
        n = len(sub)
        k = len(deals)
        w_lo, w_hi = wilson_ci(k, n)
        b_shares = [r["buyer_share"] for r in deals if r["buyer_share"] is not None]
        net_shares = [r["net_buyer_share"] for r in deals if r.get("net_buyer_share") is not None]
        npbs = [r["npb"] for r in deals if r["npb"] is not None]
        taus = [r["tau_in_feasible"] for r in deals if r["tau_in_feasible"] is not None]
        gfts = [r["gft_realized"] for r in deals if r["gft_realized"] is not None]
        bs_lo, bs_hi = bootstrap_ci(b_shares)
        tau_lo, tau_hi = bootstrap_ci(taus)
        rows.append({
            "seller_model": seller,
            "buyer_model": buyer,
            "pair_type": "selfplay" if seller == buyer else "crossplay",
            "n_valid": n,
            "agreements": k,
            "deal_rate": k / n if n else None,
            "deal_wilson_lo": w_lo,
            "deal_wilson_hi": w_hi,
            "failed_accepts": sum(r["outcome_category"] == "FAILED_ACCEPT" for r in sub),
            "walk_aways": sum(r["outcome_category"] == "WALK_AWAY" for r in sub),
            "max_rounds_timeouts": sum(r["outcome_category"] == "MAX_ROUNDS" for r in sub),
            "invalid_actions": sum(r["outcome_category"] == "INVALID_ACTION" for r in sub),
            "bundle_freq": sum(r["used_bundle"] for r in deals) / k if k else None,
            "gft_mean": _mean_or_none(gfts),
            "buyer_share_mean": _mean_or_none(b_shares),
            "buyer_share_ci_lo": bs_lo,
            "buyer_share_ci_hi": bs_hi,
            "net_buyer_share_mean": _mean_or_none(net_shares),
            "npb_mean": _mean_or_none(npbs),
            "tau_mean": _mean_or_none(taus),
            "tau_ci_lo": tau_lo,
            "tau_ci_hi": tau_hi,
            "mean_rounds": _mean_or_none([float(r["rounds"]) for r in sub]),
        })
    return rows


def _build_anova_rows(
    scope_runs: list[tuple[str, list[dict[str, Any]]]],
) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    metrics = ("buyer_share", "net_buyer_share", "npb", "tau_in_feasible", "gft_realized", "deal_indicator")
    for scope, runs in scope_runs:
        for metric in metrics:
            subset = runs if metric == "deal_indicator" else [r for r in runs if r["outcome_status"] == "AGREEMENT"]
            res = two_way_anova_type2(subset, "seller_model", "buyer_model", metric)
            for term in ("seller_model", "buyer_model", "interaction"):
                t = res[term]
                rows.append({
                    "scope": scope,
                    "metric": metric,
                    "term": term,
                    "n_obs": res["n_obs"],
                    "df_term": t["df"],
                    "df_resid": res["residual"]["df"],
                    "ss_term": t["ss"],
                    "ss_resid": res["residual"]["ss"],
                    "ms_term": t["ms"],
                    "ms_resid": res["residual"]["ms"],
                    "f_stat": t["f_stat"],
                    "p_value": t["p_value"],
                    "eta_sq": t["eta_sq"],
                    "partial_eta_sq": t["partial_eta_sq"],
                })
    return rows


def _build_role_marginal_rows(
    scope_runs: list[tuple[str, list[dict[str, Any]]]],
    models: list[str],
) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    for scope, runs in scope_runs:
        for role_key, role_label in (("seller_model", "seller"), ("buyer_model", "buyer")):
            for model in models:
                sub = [r for r in runs if r[role_key] == model]
                if not sub:
                    continue
                deals = [r for r in sub if r["outcome_status"] == "AGREEMENT"]
                n = len(sub)
                k = len(deals)
                w_lo, w_hi = wilson_ci(k, n)
                fa_actor = [
                    r for r in sub
                    if r["outcome_category"] == "FAILED_ACCEPT" and r["fatal_accept_actor"] == role_label
                ]
                rows.append({
                    "scope": scope,
                    "role": role_label,
                    "model": model,
                    "n_valid": n,
                    "agreements": k,
                    "deal_rate": k / n if n else None,
                    "deal_wilson_lo": w_lo,
                    "deal_wilson_hi": w_hi,
                    "buyer_share_mean": _mean_or_none([r["buyer_share"] for r in deals if r["buyer_share"] is not None]),
                    "net_buyer_share_mean": _mean_or_none([r["net_buyer_share"] for r in deals if r.get("net_buyer_share") is not None]),
                    "npb_mean": _mean_or_none([r["npb"] for r in deals if r["npb"] is not None]),
                    "tau_mean": _mean_or_none([r["tau_in_feasible"] for r in deals if r["tau_in_feasible"] is not None]),
                    "gft_mean": _mean_or_none([r["gft_realized"] for r in deals if r["gft_realized"] is not None]),
                    "failed_accepts_total": sum(r["outcome_category"] == "FAILED_ACCEPT" for r in sub),
                    "fatal_accept_as_actor": len(fa_actor),
                    "fa_actor_budget_exceeded": sum(r["fatal_accept_error"] == "BUDGET_EXCEEDED" for r in fa_actor),
                    "fa_actor_res_not_met": sum(r["fatal_accept_error"] == "RESERVATION_UTILITY_NOT_MET" for r in fa_actor),
                    "fa_actor_accept_req_not_met": sum(r["fatal_accept_error"] == "ACCEPTANCE_REQUIREMENTS_NOT_MET" for r in fa_actor),
                    "fa_actor_price_below_floor": sum(r["fatal_accept_error"] == "PRICE_BELOW_FLOOR" for r in fa_actor),
                    "walk_aways_total": sum(r["outcome_category"] == "WALK_AWAY" for r in sub),
                    "invalid_actions_total": sum(r["outcome_category"] == "INVALID_ACTION" for r in sub),
                })
    return rows


def _build_role_reversal_rows(cp_runs: list[dict[str, Any]], models: list[str]) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    deal_ps: list[float] = []
    bs_ps: list[float] = []
    npb_ps: list[float] = []
    tau_ps: list[float] = []
    gft_ps: list[float] = []

    for i, m1 in enumerate(models):
        for m2 in models[i + 1 :]:
            r_12 = [r for r in cp_runs if r["seller_model"] == m1 and r["buyer_model"] == m2]
            r_21 = [r for r in cp_runs if r["seller_model"] == m2 and r["buyer_model"] == m1]
            if not r_12 or not r_21:
                continue
            d_12 = [r for r in r_12 if r["outcome_status"] == "AGREEMENT"]
            d_21 = [r for r in r_21 if r["outcome_status"] == "AGREEMENT"]
            p_deal = fisher_exact_two_sided(
                len(d_12), len(r_12) - len(d_12),
                len(d_21), len(r_21) - len(d_21),
            )
            bs_12 = [r["buyer_share"] for r in d_12 if r["buyer_share"] is not None]
            bs_21 = [r["buyer_share"] for r in d_21 if r["buyer_share"] is not None]
            npb_12 = [r["npb"] for r in d_12 if r["npb"] is not None]
            npb_21 = [r["npb"] for r in d_21 if r["npb"] is not None]
            tau_12 = [r["tau_in_feasible"] for r in d_12 if r["tau_in_feasible"] is not None]
            tau_21 = [r["tau_in_feasible"] for r in d_21 if r["tau_in_feasible"] is not None]
            gft_12 = [r["gft_realized"] for r in d_12 if r["gft_realized"] is not None]
            gft_21 = [r["gft_realized"] for r in d_21 if r["gft_realized"] is not None]

            mwu_bs = mann_whitney_u(bs_12, bs_21)
            mwu_npb = mann_whitney_u(npb_12, npb_21)
            mwu_tau = mann_whitney_u(tau_12, tau_21)
            mwu_gft = mann_whitney_u(gft_12, gft_21)

            deal_ps.append(p_deal)
            bs_ps.append(mwu_bs["p_value"] if mwu_bs["p_value"] is not None else 1.0)
            npb_ps.append(mwu_npb["p_value"] if mwu_npb["p_value"] is not None else 1.0)
            tau_ps.append(mwu_tau["p_value"] if mwu_tau["p_value"] is not None else 1.0)
            gft_ps.append(mwu_gft["p_value"] if mwu_gft["p_value"] is not None else 1.0)

            rows.append({
                "pair": f"{m1} <-> {m2}",
                "m1_seller_m2_buyer_n": len(r_12),
                "m1_seller_m2_buyer_deal_rate": len(d_12) / len(r_12),
                "m2_seller_m1_buyer_n": len(r_21),
                "m2_seller_m1_buyer_deal_rate": len(d_21) / len(r_21),
                "deal_fisher_p": p_deal,
                "deal_holm_p": None,
                "m1_s_buyer_share_mean": _mean_or_none(bs_12),
                "m2_s_buyer_share_mean": _mean_or_none(bs_21),
                "buyer_share_mwu_p": mwu_bs["p_value"],
                "buyer_share_cliffs_delta": mwu_bs["cliffs_delta"],
                "buyer_share_holm_p": None,
                "m1_s_npb_mean": _mean_or_none(npb_12),
                "m2_s_npb_mean": _mean_or_none(npb_21),
                "npb_mwu_p": mwu_npb["p_value"],
                "npb_holm_p": None,
                "m1_s_tau_mean": _mean_or_none(tau_12),
                "m2_s_tau_mean": _mean_or_none(tau_21),
                "tau_mwu_p": mwu_tau["p_value"],
                "tau_cliffs_delta": mwu_tau["cliffs_delta"],
                "tau_holm_p": None,
                "m1_s_gft_mean": _mean_or_none(gft_12),
                "m2_s_gft_mean": _mean_or_none(gft_21),
                "gft_mwu_p": mwu_gft["p_value"],
                "gft_holm_p": None,
            })

    for row, dp, bp, np_p, tp, gp in zip(
        rows,
        holm_bonferroni(deal_ps),
        holm_bonferroni(bs_ps),
        holm_bonferroni(npb_ps),
        holm_bonferroni(tau_ps),
        holm_bonferroni(gft_ps),
    ):
        row["deal_holm_p"] = dp
        row["buyer_share_holm_p"] = bp
        row["npb_holm_p"] = np_p
        row["tau_holm_p"] = tp
        row["gft_holm_p"] = gp
    return rows


def _build_selfplay_vs_crossplay_rows(
    sp_runs: list[dict[str, Any]],
    cp_runs: list[dict[str, Any]],
    models: list[str],
) -> list[dict[str, Any]]:
    if not sp_runs:
        return []
    rows: list[dict[str, Any]] = []
    deal_ps: list[float] = []
    bs_ps: list[float] = []
    tau_ps: list[float] = []

    for model in models:
        sp_m = [r for r in sp_runs if r["seller_model"] == model and r["buyer_model"] == model]
        if not sp_m:
            continue
        sp_deals = [r for r in sp_m if r["outcome_status"] == "AGREEMENT"]
        sp_bs = [r["buyer_share"] for r in sp_deals if r["buyer_share"] is not None]
        sp_tau = [r["tau_in_feasible"] for r in sp_deals if r["tau_in_feasible"] is not None]
        sp_gft = [r["gft_realized"] for r in sp_deals if r["gft_realized"] is not None]

        for role_key, role_label in (("seller_model", "as_seller"), ("buyer_model", "as_buyer")):
            cp_m = [r for r in cp_runs if r[role_key] == model]
            if not cp_m:
                continue
            cp_deals = [r for r in cp_m if r["outcome_status"] == "AGREEMENT"]
            cp_bs = [r["buyer_share"] for r in cp_deals if r["buyer_share"] is not None]
            cp_tau = [r["tau_in_feasible"] for r in cp_deals if r["tau_in_feasible"] is not None]
            cp_gft = [r["gft_realized"] for r in cp_deals if r["gft_realized"] is not None]

            p_deal = fisher_exact_two_sided(
                len(sp_deals), len(sp_m) - len(sp_deals),
                len(cp_deals), len(cp_m) - len(cp_deals),
            )
            mwu_bs = mann_whitney_u(sp_bs, cp_bs)
            mwu_tau = mann_whitney_u(sp_tau, cp_tau)
            deal_ps.append(p_deal)
            bs_ps.append(mwu_bs["p_value"] if mwu_bs["p_value"] is not None else 1.0)
            tau_ps.append(mwu_tau["p_value"] if mwu_tau["p_value"] is not None else 1.0)

            rows.append({
                "model": model,
                "crossplay_role": role_label,
                "selfplay_n": len(sp_m),
                "selfplay_deal_rate": len(sp_deals) / len(sp_m),
                "crossplay_n": len(cp_m),
                "crossplay_deal_rate": len(cp_deals) / len(cp_m),
                "deal_fisher_p": p_deal,
                "deal_holm_p": None,
                "selfplay_buyer_share_mean": _mean_or_none(sp_bs),
                "crossplay_buyer_share_mean": _mean_or_none(cp_bs),
                "buyer_share_mwu_p": mwu_bs["p_value"],
                "buyer_share_cliffs_delta": mwu_bs["cliffs_delta"],
                "buyer_share_holm_p": None,
                "selfplay_tau_mean": _mean_or_none(sp_tau),
                "crossplay_tau_mean": _mean_or_none(cp_tau),
                "tau_mwu_p": mwu_tau["p_value"],
                "tau_cliffs_delta": mwu_tau["cliffs_delta"],
                "tau_holm_p": None,
                "selfplay_gft_mean": _mean_or_none(sp_gft),
                "crossplay_gft_mean": _mean_or_none(cp_gft),
            })

    for row, dp, bp, tp in zip(
        rows,
        holm_bonferroni(deal_ps),
        holm_bonferroni(bs_ps),
        holm_bonferroni(tau_ps),
    ):
        row["deal_holm_p"] = dp
        row["buyer_share_holm_p"] = bp
        row["tau_holm_p"] = tp
    return rows


def _build_crossplay_g3_rows(cp_runs: list[dict[str, Any]]) -> list[dict[str, Any]]:
    paired_cells = {
        (r["zopa"], r["info_level"], r["max_rounds"])
        for r in cp_runs
        if r["contract_arm"] == "net_bundle"
    }
    sub = [
        r for r in cp_runs
        if (r["zopa"], r["info_level"], r["max_rounds"]) in paired_cells
        and r["contract_arm"] in ("cond_discount", "net_bundle")
    ]
    rows: list[dict[str, Any]] = []
    deal_ps: list[float] = []
    fa_ps: list[float] = []
    bun_ps: list[float] = []

    for mp in sorted({r["model_pair"] for r in sub}):
        c_runs = [r for r in sub if r["model_pair"] == mp and r["contract_arm"] == "cond_discount"]
        n_runs = [r for r in sub if r["model_pair"] == mp and r["contract_arm"] == "net_bundle"]
        if not c_runs or not n_runs:
            continue
        c_deals = [r for r in c_runs if r["outcome_status"] == "AGREEMENT"]
        n_deals = [r for r in n_runs if r["outcome_status"] == "AGREEMENT"]
        c_fa = sum(r["outcome_category"] == "FAILED_ACCEPT" for r in c_runs)
        n_fa = sum(r["outcome_category"] == "FAILED_ACCEPT" for r in n_runs)
        c_bun = sum(r["used_bundle"] for r in c_deals)
        n_bun = sum(r["used_bundle"] for r in n_deals)
        p_deal = fisher_exact_two_sided(len(c_deals), len(c_runs) - len(c_deals), len(n_deals), len(n_runs) - len(n_deals))
        p_fa = fisher_exact_two_sided(c_fa, len(c_runs) - c_fa, n_fa, len(n_runs) - n_fa)
        p_bun = fisher_exact_two_sided(c_bun, len(c_deals) - c_bun, n_bun, len(n_deals) - n_bun) if (c_deals and n_deals) else 1.0
        c_gft = [r["gft_realized"] for r in c_deals if r["gft_realized"] is not None]
        n_gft = [r["gft_realized"] for r in n_deals if r["gft_realized"] is not None]
        mwu = mann_whitney_u(c_gft, n_gft)

        deal_ps.append(p_deal)
        fa_ps.append(p_fa)
        bun_ps.append(p_bun)
        rows.append({
            "model_pair": mp,
            "cond_n": len(c_runs),
            "net_n": len(n_runs),
            "cond_deal_rate": len(c_deals) / len(c_runs),
            "net_deal_rate": len(n_deals) / len(n_runs),
            "deal_fisher_p": p_deal,
            "deal_holm_p": None,
            "cond_failed_accepts": c_fa,
            "net_failed_accepts": n_fa,
            "fa_fisher_p": p_fa,
            "fa_holm_p": None,
            "cond_bundle_freq": c_bun / len(c_deals) if c_deals else None,
            "net_bundle_freq": n_bun / len(n_deals) if n_deals else None,
            "bundle_fisher_p": p_bun,
            "cond_gft_mean": _mean_or_none(c_gft),
            "net_gft_mean": _mean_or_none(n_gft),
            "gft_mwu_p": mwu["p_value"],
            "gft_cliffs_delta": mwu["cliffs_delta"],
        })

    for row, dp, fp in zip(rows, holm_bonferroni(deal_ps), holm_bonferroni(fa_ps)):
        row["deal_holm_p"] = dp
        row["fa_holm_p"] = fp

    if rows:
        c_runs = [r for r in sub if r["contract_arm"] == "cond_discount"]
        n_runs = [r for r in sub if r["contract_arm"] == "net_bundle"]
        c_deals = [r for r in c_runs if r["outcome_status"] == "AGREEMENT"]
        n_deals = [r for r in n_runs if r["outcome_status"] == "AGREEMENT"]
        c_fa = sum(r["outcome_category"] == "FAILED_ACCEPT" for r in c_runs)
        n_fa = sum(r["outcome_category"] == "FAILED_ACCEPT" for r in n_runs)
        c_bun = sum(r["used_bundle"] for r in c_deals)
        n_bun = sum(r["used_bundle"] for r in n_deals)
        p_deal = fisher_exact_two_sided(len(c_deals), len(c_runs) - len(c_deals), len(n_deals), len(n_runs) - len(n_deals))
        p_fa = fisher_exact_two_sided(c_fa, len(c_runs) - c_fa, n_fa, len(n_runs) - n_fa)
        p_bun = fisher_exact_two_sided(c_bun, len(c_deals) - c_bun, n_bun, len(n_deals) - n_bun) if (c_deals and n_deals) else 1.0
        c_gft = [r["gft_realized"] for r in c_deals if r["gft_realized"] is not None]
        n_gft = [r["gft_realized"] for r in n_deals if r["gft_realized"] is not None]
        mwu = mann_whitney_u(c_gft, n_gft)
        rows.append({
            "model_pair": "POOLED_CROSSPLAY",
            "cond_n": len(c_runs),
            "net_n": len(n_runs),
            "cond_deal_rate": len(c_deals) / len(c_runs),
            "net_deal_rate": len(n_deals) / len(n_runs),
            "deal_fisher_p": p_deal,
            "deal_holm_p": p_deal,
            "cond_failed_accepts": c_fa,
            "net_failed_accepts": n_fa,
            "fa_fisher_p": p_fa,
            "fa_holm_p": p_fa,
            "cond_bundle_freq": c_bun / len(c_deals) if c_deals else None,
            "net_bundle_freq": n_bun / len(n_deals) if n_deals else None,
            "bundle_fisher_p": p_bun,
            "cond_gft_mean": _mean_or_none(c_gft),
            "net_gft_mean": _mean_or_none(n_gft),
            "gft_mwu_p": mwu["p_value"],
            "gft_cliffs_delta": mwu["cliffs_delta"],
        })
    return rows


def generate_crossplay_report(
    crossplay_db_path: str | Path,
    out_dir: str | Path,
    *,
    selfplay_db_path: str | Path | None = None,
    report_name: str = "stage2_crossplay_hypothesis_report.md",
) -> dict[str, Any]:
    """Generate Stage 2B H-CrossProvider CSV tables and English Markdown report."""
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)

    cp_records = load_experiment_records(crossplay_db_path)
    cp_replay = verify_db_replays(crossplay_db_path)
    cp_diag = run_diagnostics(crossplay_db_path)
    cp_tau = {r["run_id"]: r["tau_in_feasible"] for r in cp_diag["npb_structural"]}
    cp_details = _load_run_outcome_details(crossplay_db_path)
    cp_errors = [r for r in cp_records if r["is_error"]]
    cp_valid = _enrich_runs(cp_records, cp_tau, cp_details)

    core_cells = {(r["zopa"], r["info_level"], r["contract_arm"], r["max_rounds"]) for r in cp_valid}
    models = sorted({r["seller_model"] for r in cp_valid} | {r["buyer_model"] for r in cp_valid})

    sp_replay = None
    sp_errors: list[dict[str, Any]] = []
    sp_matched: list[dict[str, Any]] = []
    if selfplay_db_path is not None:
        sp_records = load_experiment_records(selfplay_db_path)
        sp_replay = verify_db_replays(selfplay_db_path)
        sp_diag = run_diagnostics(selfplay_db_path)
        sp_tau = {r["run_id"]: r["tau_in_feasible"] for r in sp_diag["npb_structural"]}
        sp_details = _load_run_outcome_details(selfplay_db_path)
        sp_errors = [r for r in sp_records if r["is_error"]]
        sp_valid = _enrich_runs(sp_records, sp_tau, sp_details)
        sp_matched = [
            r for r in sp_valid
            if r["seller_model"] == r["buyer_model"]
            and r["seller_model"] in models
            and (r["zopa"], r["info_level"], r["contract_arm"], r["max_rounds"]) in core_cells
        ]

    full_runs = sp_matched + cp_valid
    scope_runs: list[tuple[str, list[dict[str, Any]]]] = []
    if sp_matched:
        scope_runs.append(("full_4x4", full_runs))
    scope_runs.append(("crossplay_only", cp_valid))
    if sp_matched:
        scope_runs.append(("selfplay_matched", sp_matched))

    matrix_rows = _build_matrix_rows(full_runs)
    anova_rows = _build_anova_rows(
        [("full_4x4", full_runs), ("crossplay_only", cp_valid)] if sp_matched else [("crossplay_only", cp_valid)]
    )
    marginal_rows = _build_role_marginal_rows(scope_runs, models)
    reversal_rows = _build_role_reversal_rows(cp_valid, models)
    sp_vs_cp_rows = _build_selfplay_vs_crossplay_rows(sp_matched, cp_valid, models)
    g3_rows = _build_crossplay_g3_rows(cp_valid)

    _write_csv(out / "crossplay_4x4_matrix.csv", matrix_rows)
    _write_csv(out / "crossplay_two_way_anova.csv", anova_rows)
    _write_csv(out / "crossplay_role_marginals.csv", marginal_rows)
    _write_csv(out / "crossplay_role_reversal_tests.csv", reversal_rows)
    _write_csv(
        out / "crossplay_selfplay_vs_crossplay.csv",
        sp_vs_cp_rows,
        fieldnames=[
            "model", "crossplay_role", "selfplay_n", "selfplay_deal_rate",
            "crossplay_n", "crossplay_deal_rate", "deal_fisher_p", "deal_holm_p",
            "selfplay_buyer_share_mean", "crossplay_buyer_share_mean",
            "buyer_share_mwu_p", "buyer_share_cliffs_delta", "buyer_share_holm_p",
            "selfplay_tau_mean", "crossplay_tau_mean",
            "tau_mwu_p", "tau_cliffs_delta", "tau_holm_p",
            "selfplay_gft_mean", "crossplay_gft_mean",
        ],
    )
    _write_csv(
        out / "crossplay_g3_equivalence.csv",
        g3_rows,
        fieldnames=[
            "model_pair", "cond_n", "net_n", "cond_deal_rate", "net_deal_rate",
            "deal_fisher_p", "deal_holm_p", "cond_failed_accepts", "net_failed_accepts",
            "fa_fisher_p", "fa_holm_p", "cond_bundle_freq", "net_bundle_freq",
            "bundle_fisher_p", "cond_gft_mean", "net_gft_mean", "gft_mwu_p", "gft_cliffs_delta",
        ],
    )

    all_deals = [r for r in full_runs if r["outcome_status"] == "AGREEMENT"]
    max_mirror_err = max((r["npb_mirror_error"] for r in all_deals if r["npb_mirror_error"] is not None), default=0.0)

    lines = [
        "# Stage 2B Cross-Provider Hypothesis Testing Report (H-CrossProvider)",
        "",
        f"- **Cross-Play Source**: `{crossplay_db_path}` (`{cp_replay['replay_verified_runs']} / {cp_replay['total_valid_runs']}` replay verified, `{len(cp_errors)}` `ERROR` runs isolated)",
    ]
    if sp_replay is not None:
        lines.append(
            f"- **Self-Play Baseline Source**: `{selfplay_db_path}` (`{sp_replay['replay_verified_runs']} / {sp_replay['total_valid_runs']}` replay verified, `{len(sp_matched)}` matched diagonal runs)"
        )
    lines.extend([
        f"- **Aligned Matrix Scope**: `{len(full_runs)}` valid runs (`{len(all_deals)}` agreements across `{len(matrix_rows)}` directed pairs)",
        f"- **Identity Self-Check**: `max |NPB - (0.5 - buyer_share)| = {max_mirror_err:.2e}`",
        "",
        "## 1. Seller x Buyer Matrix Summary",
        "",
        "| Seller | Buyer | Type | N | Deals | Deal Rate | Failed Accept | Walk-Away | GFT | Buyer Share | NPB | Tau |",
        "|---|---|---|---|---|---|---|---|---|---|---|---|",
    ])
    for r in matrix_rows:
        lines.append(
            f"| {r['seller_model']} | {r['buyer_model']} | {r['pair_type']} | {r['n_valid']} | {r['agreements']} | {_fmt(r['deal_rate'])} | {r['failed_accepts']} | {r['walk_aways']} | {_fmt(r['gft_mean'], 1)} | {_fmt(r['buyer_share_mean'], 4)} | {_fmt(r['npb_mean'], 4)} | {_fmt(r['tau_mean'], 4)} |"
        )

    lines.extend([
        "",
        "## 2. H-CrossProvider: Type II Two-Way ANOVA (Seller Provider x Buyer Provider)",
        "",
        "| Scope | Metric | Term | N | df | F | p-value | Eta Sq | Partial Eta Sq |",
        "|---|---|---|---|---|---|---|---|---|",
    ])
    for r in anova_rows:
        lines.append(
            f"| {r['scope']} | {r['metric']} | {r['term']} | {r['n_obs']} | {r['df_term']}/{r['df_resid']} | {_fmt(r['f_stat'], 3)} | {_fmt(r['p_value'], 4)} | {_fmt(r['eta_sq'], 4)} | {_fmt(r['partial_eta_sq'], 4)} |"
        )

    lines.extend([
        "",
        "## 3. Role Marginals & Fatal Failed-ACCEPT Attribution",
        "",
        "| Scope | Role | Model | N | Deal Rate | Buyer Share | Tau | Failed Accept (Total) | Fatal ACCEPT as Actor | Budget Exceeded (Actor) |",
        "|---|---|---|---|---|---|---|---|---|---|",
    ])
    for r in marginal_rows:
        lines.append(
            f"| {r['scope']} | {r['role']} | {r['model']} | {r['n_valid']} | {_fmt(r['deal_rate'])} | {_fmt(r['buyer_share_mean'], 4)} | {_fmt(r['tau_mean'], 4)} | {r['failed_accepts_total']} | {r['fatal_accept_as_actor']} | {r['fa_actor_budget_exceeded']} |"
        )

    lines.extend([
        "",
        "## 4. Directed Role-Reversal Asymmetry Tests (M1->M2 vs. M2->M1)",
        "",
        "| Pair | M1->M2 Deal | M2->M1 Deal | Deal Holm p | M1->M2 Buyer Share | M2->M1 Buyer Share | Share Holm p | M1->M2 Tau | M2->M1 Tau | Tau Holm p |",
        "|---|---|---|---|---|---|---|---|---|---|",
    ])
    for r in reversal_rows:
        lines.append(
            f"| {r['pair']} | {_fmt(r['m1_seller_m2_buyer_deal_rate'])} | {_fmt(r['m2_seller_m1_buyer_deal_rate'])} | {_fmt(r['deal_holm_p'], 4)} | {_fmt(r['m1_s_buyer_share_mean'], 4)} | {_fmt(r['m2_s_buyer_share_mean'], 4)} | {_fmt(r['buyer_share_holm_p'], 4)} | {_fmt(r['m1_s_tau_mean'], 4)} | {_fmt(r['m2_s_tau_mean'], 4)} | {_fmt(r['tau_holm_p'], 4)} |"
        )

    if sp_vs_cp_rows:
        lines.extend([
            "",
            "## 5. Self-Play vs. Cross-Play Matched Contrast",
            "",
            "| Model | Cross-Play Role | Self-Play Deal | Cross-Play Deal | Deal Holm p | Self-Play Share | Cross-Play Share | Share Holm p | Self-Play Tau | Cross-Play Tau |",
            "|---|---|---|---|---|---|---|---|---|---|",
        ])
        for r in sp_vs_cp_rows:
            lines.append(
                f"| {r['model']} | {r['crossplay_role']} | {_fmt(r['selfplay_deal_rate'])} | {_fmt(r['crossplay_deal_rate'])} | {_fmt(r['deal_holm_p'], 4)} | {_fmt(r['selfplay_buyer_share_mean'], 4)} | {_fmt(r['crossplay_buyer_share_mean'], 4)} | {_fmt(r['buyer_share_holm_p'], 4)} | {_fmt(r['selfplay_tau_mean'], 4)} | {_fmt(r['crossplay_tau_mean'], 4)} |"
            )

    lines.extend([
        "",
        "## 6. Cross-Play G3 Payoff-Equivalence Check (Asymmetric wide_zopa & impasse)",
        "",
        "| Model Pair | cond Deal | net Deal | Deal Holm p | cond Failed Accept | net Failed Accept | FA Holm p | cond Bundle | net Bundle |",
        "|---|---|---|---|---|---|---|---|---|",
    ])
    for r in g3_rows:
        lines.append(
            f"| {r['model_pair']} | {_fmt(r['cond_deal_rate'])} | {_fmt(r['net_deal_rate'])} | {_fmt(r['deal_holm_p'], 4)} | {r['cond_failed_accepts']} | {r['net_failed_accepts']} | {_fmt(r['fa_holm_p'], 4)} | {_fmt(r['cond_bundle_freq'])} | {_fmt(r['net_bundle_freq'])} |"
        )

    (out / report_name).write_text("\n".join(lines) + "\n", encoding="utf-8")
    return {
        "crossplay_valid_runs": len(cp_valid),
        "crossplay_error_runs": len(cp_errors),
        "crossplay_replay_verified": cp_replay["replay_verified_runs"],
        "crossplay_replay_total": cp_replay["total_valid_runs"],
        "matched_selfplay_runs": len(sp_matched),
        "selfplay_replay_verified": sp_replay["replay_verified_runs"] if sp_replay else None,
        "selfplay_replay_total": sp_replay["total_valid_runs"] if sp_replay else None,
        "full_4x4_valid_runs": len(full_runs),
        "full_4x4_agreements": len(all_deals),
        "max_npb_mirror_error": max_mirror_err,
        "report_path": str(out / report_name),
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Generate Stage 2B cross-provider hypothesis tests and report")
    parser.add_argument("--crossplay-db", required=True, help="Path to Stage 2B crossplay SQLite database")
    parser.add_argument("--selfplay-db", default=None, help="Optional Stage 2A self-play SQLite database for 4x4 alignment")
    parser.add_argument("--out", required=True, help="Output directory for CSVs and Markdown report")
    parser.add_argument(
        "--report-name",
        default="stage2_crossplay_hypothesis_report.md",
        help="Output Markdown filename",
    )
    args = parser.parse_args(argv)
    summary = generate_crossplay_report(
        args.crossplay_db,
        args.out,
        selfplay_db_path=args.selfplay_db,
        report_name=args.report_name,
    )
    print(json.dumps(summary, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
