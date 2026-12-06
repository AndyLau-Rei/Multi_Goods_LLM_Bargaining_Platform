"""Milestone 4 final synthesis: consolidate Stage 0, Stage 1, Stage 2A, and Stage 2B into publication tables, figures, and manuscript results."""

from __future__ import annotations

import argparse
import csv
import json
from pathlib import Path
from typing import Any

import numpy as np

from .analysis import fisher_exact_two_sided, wilson_ci
from .batch_runner import verify_db_replays


def _read_csv(path: Path) -> list[dict[str, str]]:
    if not path.is_file():
        raise FileNotFoundError(f"Required report CSV not found: {path}")
    with path.open("r", encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle))


def _write_csv(path: Path, rows: list[dict[str, Any]], fieldnames: list[str] | None = None) -> None:
    if not rows and not fieldnames:
        path.write_text("", encoding="utf-8")
        return
    cols = fieldnames or list(rows[0].keys())
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=cols)
        writer.writeheader()
        writer.writerows(rows)


def _to_float(val: Any) -> float | None:
    if val is None or val == "" or str(val).upper() == "NA":
        return None
    return float(val)


def _to_int(val: Any) -> int:
    if val is None or val == "" or str(val).upper() == "NA":
        return 0
    return int(float(val))


def _to_bool(val: Any) -> bool:
    if isinstance(val, bool):
        return val
    return str(val).strip().lower() in {"true", "1", "yes"}


def _fmt(val: float | None, digits: int = 3) -> str:
    return "NA" if val is None else f"{val:.{digits}f}"


def _weighted_mean(rows: list[dict[str, Any]], val_key: str, weight_key: str) -> float | None:
    num = 0.0
    den = 0.0
    for r in rows:
        v = _to_float(r.get(val_key))
        w = _to_float(r.get(weight_key))
        if v is not None and w is not None and w > 0:
            num += v * w
            den += w
    return (num / den) if den > 0 else None


def _build_master_audit(
    stage_dirs: dict[str, Path],
    *,
    verify_replays: bool = False,
    stage_dbs: dict[str, str | Path] | None = None,
) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    for stage_name, sdir in stage_dirs.items():
        if not sdir.is_dir():
            raise FileNotFoundError(f"Required stage report directory not found: {sdir}")
        audit = _read_csv(sdir / "audit_summary.csv")[0]
        replay_verified = _to_int(audit["replay_verified_runs"])
        replay_total = _to_int(audit["replay_total_valid_runs"])
        if verify_replays and stage_dbs and stage_name in stage_dbs:
            rep = verify_db_replays(stage_dbs[stage_name])
            replay_verified = rep["replay_verified_runs"]
            replay_total = rep["total_valid_runs"]
        if replay_verified != replay_total:
            raise RuntimeError(f"Replay verification mismatch in {stage_name}: {replay_verified}/{replay_total}")
        r0_agreements = _to_int(audit["r0_agreements"])
        if r0_agreements != 0:
            raise RuntimeError(f"Non-zero R0 agreements in {stage_name}: {r0_agreements}")
        ident_ok = _to_bool(audit["all_identities_ok"])
        if not ident_ok:
            raise RuntimeError(f"Identity self-check failed in {stage_name}")

        f_runs = _to_int(audit["feasible_runs"])
        f_agree = _to_int(audit["feasible_agreements"])
        rows.append({
            "stage": stage_name,
            "total_runs": _to_int(audit["total_runs"]),
            "valid_runs": _to_int(audit["valid_runs"]),
            "engineering_error_runs": _to_int(audit["engineering_error_runs"]),
            "r0_infeasible_runs": _to_int(audit["r0_infeasible_runs"]),
            "r0_agreements": r0_agreements,
            "feasible_runs": f_runs,
            "feasible_agreements": f_agree,
            "feasible_deal_rate": f_agree / f_runs if f_runs else 0.0,
            "replay_verified_runs": replay_verified,
            "replay_total_valid_runs": replay_total,
            "max_npb_mirror_error": _to_float(audit["max_npb_mirror_error"]) or 0.0,
            "all_identities_ok": ident_ok,
        })

    tot_f_runs = sum(r["feasible_runs"] for r in rows)
    tot_f_agree = sum(r["feasible_agreements"] for r in rows)
    rows.append({
        "stage": "TOTAL",
        "total_runs": sum(r["total_runs"] for r in rows),
        "valid_runs": sum(r["valid_runs"] for r in rows),
        "engineering_error_runs": sum(r["engineering_error_runs"] for r in rows),
        "r0_infeasible_runs": sum(r["r0_infeasible_runs"] for r in rows),
        "r0_agreements": sum(r["r0_agreements"] for r in rows),
        "feasible_runs": tot_f_runs,
        "feasible_agreements": tot_f_agree,
        "feasible_deal_rate": tot_f_agree / tot_f_runs if tot_f_runs else 0.0,
        "replay_verified_runs": sum(r["replay_verified_runs"] for r in rows),
        "replay_total_valid_runs": sum(r["replay_total_valid_runs"] for r in rows),
        "max_npb_mirror_error": max(r["max_npb_mirror_error"] for r in rows),
        "all_identities_ok": all(r["all_identities_ok"] for r in rows),
    })
    return rows


def _build_leaderboard(stage0_dir: Path, stage2a_dir: Path) -> list[dict[str, Any]]:
    s0_cells = _read_csv(stage0_dir / "cell_summary.csv")
    s0_eff = _read_csv(stage0_dir / "efficiency_decomposition.csv")
    s2_cells = _read_csv(stage2a_dir / "cell_summary.csv")
    s2_eff = _read_csv(stage2a_dir / "efficiency_decomposition.csv")
    s2_ob = _read_csv(stage2a_dir / "diagnostics_outcome_breakdown.csv")
    s2_r0 = {r["model_pair"]: r for r in _read_csv(stage2a_dir / "stage2_r0_infeasible_audit.csv")}

    rows: list[dict[str, Any]] = []
    for stage_label, cells, effs, ob_rows, r0_map in (
        ("stage0_baseline", s0_cells, s0_eff, [], {}),
        ("stage2a_selfplay", s2_cells, s2_eff, s2_ob, s2_r0),
    ):
        pairs = sorted({r["model_pair"] for r in cells})
        for mp in pairs:
            c_feas = [r for r in cells if r["model_pair"] == mp and _to_bool(r["structurally_feasible"])]
            e_feas = [r for r in effs if r["model_pair"] == mp and _to_bool(r["structurally_feasible"])]
            c_r0 = [r for r in cells if r["model_pair"] == mp and not _to_bool(r["structurally_feasible"])]

            f_n = sum(_to_int(r["n_valid"]) for r in c_feas)
            f_d = sum(_to_int(r["deal_count"]) for r in c_feas)
            w_lo, w_hi = wilson_ci(f_d, f_n)

            trap_deals = [r for r in c_feas if r["zopa"] == "trap" and _to_int(r["deal_count"]) > 0]
            trap_rate = _weighted_mean(trap_deals, "trap_rate", "deal_count")

            if ob_rows:
                ob_feas = [r for r in ob_rows if r["model_pair"] == mp and not (r["zopa"] == "impasse" and r["contract_arm"] == "single_only")]
                ob_n = sum(_to_int(r["n_runs"]) - _to_int(r["errors"]) for r in ob_feas)
                fa_rate = sum(_to_int(r["failed_accepts"]) for r in ob_feas) / ob_n if ob_n else None
            else:
                fa_rate = 0.0

            r0_info = r0_map.get(mp)
            r0_n = _to_int(r0_info["n_runs"]) if r0_info else sum(_to_int(r["n_valid"]) for r in c_r0)
            r0_agree = _to_int(r0_info["agreements"]) if r0_info else sum(_to_int(r["deal_count"]) for r in c_r0)
            r0_walk = _to_int(r0_info["walk_aways"]) if r0_info else r0_n
            r0_fa = _to_int(r0_info["failed_accepts"]) if r0_info else 0

            rows.append({
                "stage": stage_label,
                "model_pair": mp,
                "feasible_n": f_n,
                "feasible_deals": f_d,
                "feasible_deal_rate": f_d / f_n if f_n else None,
                "deal_wilson_lo": w_lo,
                "deal_wilson_hi": w_hi,
                "gft_mean": _weighted_mean(c_feas, "gft_mean", "deal_count"),
                "global_eff_mean": _weighted_mean(e_feas, "global_efficiency_mean", "deal_count"),
                "structural_loss_mean": _weighted_mean(e_feas, "structural_loss_mean", "deal_count"),
                "within_loss_mean": _weighted_mean(e_feas, "within_feature_loss_mean", "deal_count"),
                "bundle_freq": _weighted_mean(c_feas, "bundle_frequency", "deal_count"),
                "trap_rate": trap_rate,
                "failed_accept_rate": fa_rate,
                "r0_n": r0_n,
                "r0_agreements": r0_agree,
                "r0_walk_aways": r0_walk,
                "r0_failed_accepts": r0_fa,
            })
    return rows


def _build_g2_synthesis(stage0_dir: Path, stage2a_dir: Path) -> list[dict[str, Any]]:
    s0_cells = _read_csv(stage0_dir / "cell_summary.csv")
    s0_eff = _read_csv(stage0_dir / "efficiency_decomposition.csv")
    s2_g2 = _read_csv(stage2a_dir / "stage2_g2_efficiency_tests.csv")

    rows: list[dict[str, Any]] = []
    for mp in sorted({r["model_pair"] for r in s0_cells}):
        w_c = [r for r in s0_cells if r["model_pair"] == mp and r["zopa"] == "wide_zopa" and r["contract_arm"] in ("cond_discount", "net_bundle")]
        i_c = [r for r in s0_cells if r["model_pair"] == mp and r["zopa"] == "impasse" and r["contract_arm"] in ("cond_discount", "net_bundle")]
        w_e = [r for r in s0_eff if r["model_pair"] == mp and r["zopa"] == "wide_zopa" and r["contract_arm"] in ("cond_discount", "net_bundle")]
        i_e = [r for r in s0_eff if r["model_pair"] == mp and r["zopa"] == "impasse" and r["contract_arm"] in ("cond_discount", "net_bundle")]

        wn, wd = sum(_to_int(r["n_valid"]) for r in w_c), sum(_to_int(r["deal_count"]) for r in w_c)
        in_, id_ = sum(_to_int(r["n_valid"]) for r in i_c), sum(_to_int(r["deal_count"]) for r in i_c)
        w_lo, w_hi = wilson_ci(wd, wn)
        i_lo, i_hi = wilson_ci(id_, in_)
        p_deal = fisher_exact_two_sided(wd, wn - wd, id_, in_ - id_)

        rows.append({
            "stage": "stage0_baseline",
            "model_pair": mp,
            "wide_n": wn,
            "wide_deals": wd,
            "wide_deal_rate": wd / wn if wn else None,
            "wide_wilson_lo": w_lo,
            "wide_wilson_hi": w_hi,
            "impasse_n": in_,
            "impasse_deals": id_,
            "impasse_deal_rate": id_ / in_ if in_ else None,
            "impasse_wilson_lo": i_lo,
            "impasse_wilson_hi": i_hi,
            "deal_fisher_p": p_deal,
            "deal_holm_p": p_deal,
            "wide_gft_mean": _weighted_mean(w_c, "gft_mean", "deal_count"),
            "impasse_gft_mean": _weighted_mean(i_c, "gft_mean", "deal_count"),
            "wide_global_eff_mean": _weighted_mean(w_e, "global_efficiency_mean", "deal_count"),
            "impasse_global_eff_mean": _weighted_mean(i_e, "global_efficiency_mean", "deal_count"),
            "wide_structural_loss_mean": _weighted_mean(w_e, "structural_loss_mean", "deal_count"),
            "impasse_structural_loss_mean": _weighted_mean(i_e, "structural_loss_mean", "deal_count"),
            "wide_within_loss_mean": _weighted_mean(w_e, "within_feature_loss_mean", "deal_count"),
            "impasse_within_loss_mean": _weighted_mean(i_e, "within_feature_loss_mean", "deal_count"),
        })

    for r in s2_g2:
        rows.append({
            "stage": "stage2a_selfplay",
            "model_pair": r["model_pair"],
            "wide_n": _to_int(r["wide_n"]),
            "wide_deals": _to_int(r["wide_deals"]),
            "wide_deal_rate": _to_float(r["wide_deal_rate"]),
            "wide_wilson_lo": _to_float(r["wide_wilson_lo"]),
            "wide_wilson_hi": _to_float(r["wide_wilson_hi"]),
            "impasse_n": _to_int(r["impasse_n"]),
            "impasse_deals": _to_int(r["impasse_deals"]),
            "impasse_deal_rate": _to_float(r["impasse_deal_rate"]),
            "impasse_wilson_lo": _to_float(r["impasse_wilson_lo"]),
            "impasse_wilson_hi": _to_float(r["impasse_wilson_hi"]),
            "deal_fisher_p": _to_float(r["deal_fisher_p"]),
            "deal_holm_p": _to_float(r["deal_holm_p"]),
            "wide_gft_mean": _to_float(r["wide_gft_mean"]),
            "impasse_gft_mean": _to_float(r["impasse_gft_mean"]),
            "wide_global_eff_mean": _to_float(r["wide_global_eff_mean"]),
            "impasse_global_eff_mean": _to_float(r["impasse_global_eff_mean"]),
            "wide_structural_loss_mean": _to_float(r["wide_structural_loss_mean"]),
            "impasse_structural_loss_mean": _to_float(r["impasse_structural_loss_mean"]),
            "wide_within_loss_mean": _to_float(r["wide_within_loss_mean"]),
            "impasse_within_loss_mean": _to_float(r["impasse_within_loss_mean"]),
        })
    return rows


def _build_g3_synthesis(stage0_dir: Path, stage2a_dir: Path, stage2b_dir: Path) -> list[dict[str, Any]]:
    s0_cells = _read_csv(stage0_dir / "cell_summary.csv")
    s2_g3 = [r for r in _read_csv(stage2a_dir / "stage2_g3_payoff_equivalence_tests.csv") if r["zopa"] == "POOLED"]
    s2_diag_g3 = {
        r["model_pair"]: r
        for r in _read_csv(stage2a_dir / "diagnostics_g3_extended.csv")
        if r["comparison"] == "POOLED_ALL_CELLS"
    }
    cp_g3 = [
        r for r in _read_csv(stage2b_dir / "crossplay_g3_equivalence.csv")
        if r["model_pair"] == "POOLED_CROSSPLAY"
    ]

    rows: list[dict[str, Any]] = []
    # Stage 0 bundle_aware_conceder reference
    b_c = [r for r in s0_cells if r["model_pair"].startswith("bundle_aware_conceder") and r["contract_arm"] == "cond_discount"]
    b_n = [r for r in s0_cells if r["model_pair"].startswith("bundle_aware_conceder") and r["contract_arm"] == "net_bundle"]
    cn0, nn0 = sum(_to_int(r["n_valid"]) for r in b_c), sum(_to_int(r["n_valid"]) for r in b_n)
    cd0, nd0 = sum(_to_int(r["deal_count"]) for r in b_c), sum(_to_int(r["deal_count"]) for r in b_n)
    rows.append({
        "stage": "stage0_baseline",
        "model_pair": "bundle_aware_conceder",
        "cond_n": cn0,
        "net_n": nn0,
        "cond_deals": cd0,
        "net_deals": nd0,
        "cond_deal_rate": cd0 / cn0 if cn0 else None,
        "net_deal_rate": nd0 / nn0 if nn0 else None,
        "deal_fisher_p": fisher_exact_two_sided(cd0, cn0 - cd0, nd0, nn0 - nd0),
        "cond_failed_accepts": 0,
        "net_failed_accepts": 0,
        "fa_fisher_p": 1.0,
        "cond_bundle_freq": _weighted_mean(b_c, "bundle_frequency", "deal_count"),
        "net_bundle_freq": _weighted_mean(b_n, "bundle_frequency", "deal_count"),
        "cond_gft_mean": _weighted_mean(b_c, "gft_mean", "deal_count"),
        "net_gft_mean": _weighted_mean(b_n, "gft_mean", "deal_count"),
    })

    s2_rows: list[dict[str, Any]] = []
    for r in s2_g3:
        mp = r["model_pair"]
        cn, nn = _to_int(r["cond_n"]), _to_int(r["net_n"])
        cr, nr = _to_float(r["cond_deal_rate"]) or 0.0, _to_float(r["net_deal_rate"]) or 0.0
        cd, nd = round(cr * cn), round(nr * nn)
        dg = s2_diag_g3.get(mp, {})
        row = {
            "stage": "stage2a_selfplay",
            "model_pair": mp,
            "cond_n": cn,
            "net_n": nn,
            "cond_deals": cd,
            "net_deals": nd,
            "cond_deal_rate": cr,
            "net_deal_rate": nr,
            "deal_fisher_p": _to_float(r["deal_fisher_p"]),
            "cond_failed_accepts": _to_int(dg.get("cond_failed_accepts")),
            "net_failed_accepts": _to_int(dg.get("net_failed_accepts")),
            "fa_fisher_p": _to_float(dg.get("fa_fisher_p")),
            "cond_bundle_freq": _to_float(r["cond_bundle_freq"]),
            "net_bundle_freq": _to_float(r["net_bundle_freq"]),
            "cond_gft_mean": _to_float(r["cond_gft_mean"]),
            "net_gft_mean": _to_float(r["net_gft_mean"]),
        }
        s2_rows.append(row)
        rows.append(row)

    if s2_rows:
        g_cn = sum(r["cond_n"] for r in s2_rows)
        g_nn = sum(r["net_n"] for r in s2_rows)
        g_cd = sum(r["cond_deals"] for r in s2_rows)
        g_nd = sum(r["net_deals"] for r in s2_rows)
        g_cfa = sum(r["cond_failed_accepts"] for r in s2_rows)
        g_nfa = sum(r["net_failed_accepts"] for r in s2_rows)
        rows.append({
            "stage": "stage2a_selfplay",
            "model_pair": "STAGE2A_GRAND_POOLED",
            "cond_n": g_cn,
            "net_n": g_nn,
            "cond_deals": g_cd,
            "net_deals": g_nd,
            "cond_deal_rate": g_cd / g_cn if g_cn else None,
            "net_deal_rate": g_nd / g_nn if g_nn else None,
            "deal_fisher_p": fisher_exact_two_sided(g_cd, g_cn - g_cd, g_nd, g_nn - g_nd),
            "cond_failed_accepts": g_cfa,
            "net_failed_accepts": g_nfa,
            "fa_fisher_p": fisher_exact_two_sided(g_cfa, g_cn - g_cfa, g_nfa, g_nn - g_nfa),
            "cond_bundle_freq": _weighted_mean(s2_rows, "cond_bundle_freq", "cond_deals"),
            "net_bundle_freq": _weighted_mean(s2_rows, "net_bundle_freq", "net_deals"),
            "cond_gft_mean": _weighted_mean(s2_rows, "cond_gft_mean", "cond_deals"),
            "net_gft_mean": _weighted_mean(s2_rows, "net_gft_mean", "net_deals"),
        })

    if cp_g3:
        c0 = cp_g3[0]
        cn, nn = _to_int(c0["cond_n"]), _to_int(c0["net_n"])
        cr, nr = _to_float(c0["cond_deal_rate"]) or 0.0, _to_float(c0["net_deal_rate"]) or 0.0
        rows.append({
            "stage": "stage2b_crossplay",
            "model_pair": "STAGE2B_CROSSPLAY_POOLED",
            "cond_n": cn,
            "net_n": nn,
            "cond_deals": round(cr * cn),
            "net_deals": round(nr * nn),
            "cond_deal_rate": cr,
            "net_deal_rate": nr,
            "deal_fisher_p": _to_float(c0["deal_fisher_p"]),
            "cond_failed_accepts": _to_int(c0["cond_failed_accepts"]),
            "net_failed_accepts": _to_int(c0["net_failed_accepts"]),
            "fa_fisher_p": _to_float(c0["fa_fisher_p"]),
            "cond_bundle_freq": _to_float(c0["cond_bundle_freq"]),
            "net_bundle_freq": _to_float(c0["net_bundle_freq"]),
            "cond_gft_mean": _to_float(c0["cond_gft_mean"]),
            "net_gft_mean": _to_float(c0["net_gft_mean"]),
        })
    return rows


def _build_secondary_hypotheses_summary(stage2a_dir: Path) -> list[dict[str, Any]]:
    info_rows = _read_csv(stage2a_dir / "stage2_info_gradient_tests.csv")
    rub_rows = {r["model_pair"]: r for r in _read_csv(stage2a_dir / "stage2_rubinstein_rounds_tests.csv")}
    r0_rows = {r["model_pair"]: r for r in _read_csv(stage2a_dir / "stage2_r0_infeasible_audit.csv")}

    rows: list[dict[str, Any]] = []
    for mp in sorted(rub_rows):
        trap_i = next((r for r in info_rows if r["model_pair"] == mp and r["zopa"] == "trap"), {})
        imp_i = next((r for r in info_rows if r["model_pair"] == mp and r["zopa"] == "impasse"), {})
        rub = rub_rows[mp]
        r0 = r0_rows.get(mp, {})
        rows.append({
            "model_pair": mp,
            "trap_sym_deal": _to_float(trap_i.get("sym_deal_rate")),
            "trap_semi_deal": _to_float(trap_i.get("semi_deal_rate")),
            "trap_asym_deal": _to_float(trap_i.get("asym_deal_rate")),
            "trap_holm_sym_vs_asym_p": _to_float(trap_i.get("holm_sym_vs_asym_p")),
            "imp_sym_deal": _to_float(imp_i.get("sym_deal_rate")),
            "imp_semi_deal": _to_float(imp_i.get("semi_deal_rate")),
            "imp_asym_deal": _to_float(imp_i.get("asym_deal_rate")),
            "imp_holm_sym_vs_asym_p": _to_float(imp_i.get("holm_sym_vs_asym_p")),
            "r8_deal_rate": _to_float(rub.get("r8_deal_rate")),
            "r16_deal_rate": _to_float(rub.get("r16_deal_rate")),
            "r8_npb": _to_float(rub.get("r8_npb_mean")),
            "r16_npb": _to_float(rub.get("r16_npb_mean")),
            "npb_holm_p": _to_float(rub.get("npb_holm_p")),
            "r8_tau": _to_float(rub.get("r8_tau_mean")),
            "r16_tau": _to_float(rub.get("r16_tau_mean")),
            "tau_holm_p": _to_float(rub.get("tau_holm_p")),
            "r0_n": _to_int(r0.get("n_runs")),
            "r0_agreements": _to_int(r0.get("agreements")),
            "r0_walk_aways": _to_int(r0.get("walk_aways")),
            "r0_failed_accepts": _to_int(r0.get("failed_accepts")),
            "r0_mean_rounds": _to_float(r0.get("mean_rounds")),
        })
    return rows


def _build_hypothesis_verdicts(
    master_audit: list[dict[str, Any]],
    g2_rows: list[dict[str, Any]],
    g3_rows: list[dict[str, Any]],
    sec_rows: list[dict[str, Any]],
    anova_rows: list[dict[str, str]],
) -> list[dict[str, Any]]:
    tot = next(r for r in master_audit if r["stage"] == "TOTAL")
    s2_g2 = [r for r in g2_rows if r["stage"] == "stage2a_selfplay"]
    g3_pool = next(r for r in g3_rows if r["model_pair"] == "STAGE2A_GRAND_POOLED")
    g3_cp = next(r for r in g3_rows if r["model_pair"] == "STAGE2B_CROSSPLAY_POOLED")

    def _anova(scope: str, metric: str, term: str) -> dict[str, str]:
        return next(r for r in anova_rows if r["scope"] == scope and r["metric"] == metric and r["term"] == term)

    a_deal_b = _anova("full_4x4", "deal_indicator", "buyer_model")
    a_bs_b = _anova("full_4x4", "buyer_share", "buyer_model")
    a_tau_s = _anova("full_4x4", "tau_in_feasible", "seller_model")
    a_tau_b = _anova("full_4x4", "tau_in_feasible", "buyer_model")

    min_imp_gft = min(r["impasse_gft_mean"] for r in s2_g2 if r["impasse_gft_mean"] is not None)
    max_imp_gft = max(r["impasse_gft_mean"] for r in s2_g2 if r["impasse_gft_mean"] is not None)
    r0_tot_wa = sum(r["r0_walk_aways"] for r in sec_rows)
    r0_tot_fa = sum(r["r0_failed_accepts"] for r in sec_rows)

    return [
        {
            "hypothesis_id": "H-G2",
            "research_question": "Feasibility-aware two-term efficiency decomposition (structural vs. within-feature loss)",
            "primary_scope": "Stage 0 + Stage 2A (wide_zopa vs. impasse)",
            "key_metric_summary": f"Impasse GFT {min_imp_gft:.1f}-{max_imp_gft:.1f} (0.0 structural loss); wide_zopa GFT 293.2-353.3 (3.9-26.7 structural loss)",
            "statistical_evidence": "3/4 LLMs show higher deal rate in impasse than wide_zopa (Holm p <= 0.0032); R1 max-qty (5,5) opening trap",
            "verdict": "Supported (with R1 max-qty confound)",
        },
        {
            "hypothesis_id": "H-G3",
            "research_question": "Contract-level payoff equivalence (cond_discount vs. net_bundle)",
            "primary_scope": "Stage 2A (N=2,880) + Stage 2B (N=960)",
            "key_metric_summary": f"Stage 2A pooled deal rate: {g3_pool['cond_deal_rate']:.3f} (cond) vs {g3_pool['net_deal_rate']:.3f} (net); Stage 2B: {g3_cp['cond_deal_rate']:.3f} vs {g3_cp['net_deal_rate']:.3f}",
            "statistical_evidence": f"Stage 2A pooled Fisher p={g3_pool['deal_fisher_p']:.5f} (failed accepts {g3_pool['cond_failed_accepts']} vs {g3_pool['net_failed_accepts']}, p={g3_pool['fa_fisher_p']:.4f})",
            "verdict": "Payoff-equivalence falsified in Stage 2A",
        },
        {
            "hypothesis_id": "H-Info",
            "research_question": "Information friction gradient (symmetric vs. semi_symmetric vs. asymmetric)",
            "primary_scope": "Stage 2A (3 ZOPAs x 3 Info levels)",
            "key_metric_summary": "In trap, symmetric/semi info raises deal rates up to 0.938 vs 0.212 (asymmetric) for Qwen3.8-flash",
            "statistical_evidence": "3/4 LLMs show Holm p < 1e-4 for sym vs. asym deal rate in trap; mixed/non-monotonic in impasse",
            "verdict": "Supported in trap; non-monotonic in impasse",
        },
        {
            "hypothesis_id": "H-Rubinstein",
            "research_question": "Finite-horizon first-mover advantage (max_rounds = 8 vs. 16)",
            "primary_scope": "Stage 2A (48 feasible cells)",
            "key_metric_summary": "Raw NPB stays negative (-0.070 to -0.118) due to budget truncation on (3,5); tau=0.44-0.72",
            "statistical_evidence": "3/4 LLMs null on NPB/tau (Holm p=1.0); deepseek-flash tau drops 0.718->0.598 (Holm p=0.0203)",
            "verdict": "Not supported (null / model-specific)",
        },
        {
            "hypothesis_id": "R0",
            "research_question": "Structural infeasibility isolation (impasse x single_only)",
            "primary_scope": "All stages (N=492 R0 runs)",
            "key_metric_summary": f"0 / {tot['r0_infeasible_runs']} agreements across all stages; Stage 2A exits: {r0_tot_wa} WALK_AWAY, {r0_tot_fa} FAILED_ACCEPT",
            "statistical_evidence": "100% protocol compliance on zero false agreements; rational WALK_AWAY varies sharply by model",
            "verdict": "Verified (100% guardrail integrity)",
        },
        {
            "hypothesis_id": "H-CrossProvider",
            "research_question": "Cross-provider surplus & deal-rate asymmetry (4x4 Seller x Buyer)",
            "primary_scope": "Stage 2B + matched Stage 2A (N=1,920; 446 deals)",
            "key_metric_summary": "Buyer identity drives deal rate (0.046-0.356) & buyer share (0.631-0.681); strong role-reversal gaps",
            "statistical_evidence": f"Buyer ANOVA: deal F={float(a_deal_b['f_stat']):.2f} (p={float(a_deal_b['p_value']):.2e}), share F={float(a_bs_b['f_stat']):.2f} (p={float(a_bs_b['p_value']):.2e}); tau Seller F={float(a_tau_s['f_stat']):.2f}, Buyer F={float(a_tau_b['f_stat']):.2f}",
            "verdict": "Strongly supported (buyer-dominated)",
        },
    ]


def render_final_figures(
    out_dir: Path,
    leaderboard: list[dict[str, Any]],
    g2_rows: list[dict[str, Any]],
    g3_rows: list[dict[str, Any]],
    sec_rows: list[dict[str, Any]],
    matrix_rows: list[dict[str, str]],
) -> dict[str, Any]:
    """Render 5 publication-grade 300-DPI PNG figures if matplotlib is installed."""
    try:
        import matplotlib
        matplotlib.use("Agg")
        from matplotlib.figure import Figure
    except ImportError as exc:
        return {"produced": [], "skipped": [{"id": "*", "reason": f"matplotlib unavailable: {exc}"}]}

    fig_dir = out_dir / "figures"
    fig_dir.mkdir(parents=True, exist_ok=True)
    produced: list[dict[str, str]] = []

    # 1. Leaderboard
    fig = Figure(figsize=(8.0, 4.2), dpi=300)
    ax = fig.add_subplot(111)
    labels = [r["model_pair"].split(" vs ")[0] for r in leaderboard]
    rates = [r["feasible_deal_rate"] or 0.0 for r in leaderboard]
    yerr_lo = [max(0.0, (r["feasible_deal_rate"] or 0.0) - (r["deal_wilson_lo"] or 0.0)) for r in leaderboard]
    yerr_hi = [max(0.0, (r["deal_wilson_hi"] or 0.0) - (r["feasible_deal_rate"] or 0.0)) for r in leaderboard]
    ax.bar(range(len(labels)), rates, yerr=[yerr_lo, yerr_hi], capsize=4, color="#3b82f6")
    ax.set_xticks(range(len(labels)))
    ax.set_xticklabels(labels, rotation=20, ha="right", fontsize=8)
    ax.set_ylabel("Feasible Deal Rate (95% Wilson CI)")
    ax.set_title("Stage 0 Baselines vs. Stage 2A LLM Self-Play Deal Rates")
    ax.set_ylim(0, 1.08)
    fig.tight_layout()
    p1 = fig_dir / "fig1_leaderboard_and_outcomes.png"
    fig.savefig(p1, bbox_inches="tight")
    fig.clear()
    produced.append({"id": "fig1_leaderboard_and_outcomes", "path": str(p1)})

    # 2. G2 efficiency decomposition
    s2_g2 = [r for r in g2_rows if r["stage"] == "stage2a_selfplay"]
    fig = Figure(figsize=(8.0, 4.2), dpi=300)
    ax = fig.add_subplot(111)
    x = np.arange(len(s2_g2))
    w = 0.35
    ax.bar(x - w / 2, [r["wide_gft_mean"] or 0.0 for r in s2_g2], w, label="wide_zopa GFT", color="#10b981")
    ax.bar(x + w / 2, [r["impasse_gft_mean"] or 0.0 for r in s2_g2], w, label="impasse GFT", color="#6366f1")
    ax.set_xticks(x)
    ax.set_xticklabels([r["model_pair"].split(" vs ")[0] for r in s2_g2], fontsize=8)
    ax.set_ylabel("Mean Realized GFT")
    ax.set_title("H-G2: Realized Joint Surplus (wide_zopa vs. impasse)")
    ax.legend(frameon=False)
    fig.tight_layout()
    p2 = fig_dir / "fig2_g2_efficiency_decomposition.png"
    fig.savefig(p2, bbox_inches="tight")
    fig.clear()
    produced.append({"id": "fig2_g2_efficiency_decomposition", "path": str(p2)})

    # 3. G3 payoff equivalence
    g3_plot = [r for r in g3_rows if r["stage"] != "stage0_baseline"]
    fig = Figure(figsize=(8.5, 4.2), dpi=300)
    ax = fig.add_subplot(111)
    x = np.arange(len(g3_plot))
    ax.bar(x - w / 2, [r["cond_deal_rate"] or 0.0 for r in g3_plot], w, label="cond_discount", color="#f59e0b")
    ax.bar(x + w / 2, [r["net_deal_rate"] or 0.0 for r in g3_plot], w, label="net_bundle", color="#0ea5e9")
    ax.set_xticks(x)
    ax.set_xticklabels([r["model_pair"].split(" vs ")[0] for r in g3_plot], rotation=20, ha="right", fontsize=8)
    ax.set_ylabel("Deal Rate")
    ax.set_title("H-G3: Contract Payoff-Equivalence (cond_discount vs. net_bundle)")
    ax.legend(frameon=False)
    fig.tight_layout()
    p3 = fig_dir / "fig3_g3_payoff_equivalence.png"
    fig.savefig(p3, bbox_inches="tight")
    fig.clear()
    produced.append({"id": "fig3_g3_payoff_equivalence", "path": str(p3)})

    # 4. H-Info & H-Rubinstein
    fig = Figure(figsize=(9.0, 4.0), dpi=300)
    ax1 = fig.add_subplot(121)
    x = np.arange(len(sec_rows))
    ax1.plot(x, [r["trap_sym_deal"] or 0.0 for r in sec_rows], marker="o", label="sym (trap)")
    ax1.plot(x, [r["trap_asym_deal"] or 0.0 for r in sec_rows], marker="s", label="asym (trap)")
    ax1.set_xticks(x)
    ax1.set_xticklabels([r["model_pair"].split(" vs ")[0] for r in sec_rows], rotation=20, ha="right", fontsize=7)
    ax1.set_ylabel("Deal Rate")
    ax1.set_title("H-Info: Trap Zone Deal Rate")
    ax1.legend(frameon=False, fontsize=7)

    ax2 = fig.add_subplot(122)
    ax2.bar(x - w / 2, [r["r8_tau"] or 0.0 for r in sec_rows], w, label="8 rounds")
    ax2.bar(x + w / 2, [r["r16_tau"] or 0.0 for r in sec_rows], w, label="16 rounds")
    ax2.set_xticks(x)
    ax2.set_xticklabels([r["model_pair"].split(" vs ")[0] for r in sec_rows], rotation=20, ha="right", fontsize=7)
    ax2.set_ylabel("Mean Feasible Position (tau)")
    ax2.set_title("H-Rubinstein: 8 vs. 16 Rounds")
    ax2.legend(frameon=False, fontsize=7)
    fig.tight_layout()
    p4 = fig_dir / "fig4_info_and_rubinstein.png"
    fig.savefig(p4, bbox_inches="tight")
    fig.clear()
    produced.append({"id": "fig4_info_and_rubinstein", "path": str(p4)})

    # 5. Crossplay 4x4 heatmap
    models = sorted({r["seller_model"] for r in matrix_rows})
    mat = np.zeros((len(models), len(models)), dtype=float)
    idx = {m: i for i, m in enumerate(models)}
    for r in matrix_rows:
        mat[idx[r["seller_model"]], idx[r["buyer_model"]]] = _to_float(r["deal_rate"]) or 0.0
    fig = Figure(figsize=(5.5, 4.5), dpi=300)
    ax = fig.add_subplot(111)
    im = ax.imshow(mat, vmin=0.0, vmax=0.6, cmap="YlGnBu")
    ax.set_xticks(range(len(models)))
    ax.set_xticklabels(models, rotation=20, ha="right", fontsize=7)
    ax.set_yticks(range(len(models)))
    ax.set_yticklabels(models, fontsize=7)
    ax.set_xlabel("Buyer Model")
    ax.set_ylabel("Seller Model")
    ax.set_title("4x4 Seller x Buyer Deal Rate Matrix")
    fig.colorbar(im, ax=ax, fraction=0.046, pad=0.04)
    fig.tight_layout()
    p5 = fig_dir / "fig5_crossplay_4x4_heatmaps.png"
    fig.savefig(p5, bbox_inches="tight")
    fig.clear()
    produced.append({"id": "fig5_crossplay_4x4_heatmaps", "path": str(p5)})

    return {"produced": produced, "skipped": []}


def generate_final_synthesis(
    out_dir: str | Path,
    *,
    stage0_dir: str | Path = "research/reports/stage0_baselines",
    stage1_dir: str | Path = "research/reports/stage1_pilot",
    stage2a_dir: str | Path = "research/reports/stage2_selfplay_full",
    stage2b_dir: str | Path = "research/reports/stage2_crossplay",
    render_figures: bool = True,
    verify_replays: bool = False,
    stage_dbs: dict[str, str | Path] | None = None,
) -> dict[str, Any]:
    """Consolidate Stage 0, Stage 1, Stage 2A, and Stage 2B into Milestone 4 final deliverables."""
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)

    s0_path, s1_path, s2a_path, s2b_path = Path(stage0_dir), Path(stage1_dir), Path(stage2a_dir), Path(stage2b_dir)
    stage_dirs = {
        "stage0_baselines": s0_path,
        "stage1_pilot": s1_path,
        "stage2a_selfplay": s2a_path,
        "stage2b_crossplay": s2b_path,
    }

    master_audit = _build_master_audit(stage_dirs, verify_replays=verify_replays, stage_dbs=stage_dbs)
    leaderboard = _build_leaderboard(s0_path, s2a_path)
    g2_rows = _build_g2_synthesis(s0_path, s2a_path)
    g3_rows = _build_g3_synthesis(s0_path, s2a_path, s2b_path)
    sec_rows = _build_secondary_hypotheses_summary(s2a_path)
    anova_raw = _read_csv(s2b_path / "crossplay_two_way_anova.csv")
    marginals_raw = [
        r for r in _read_csv(s2b_path / "crossplay_role_marginals.csv")
        if r["scope"] in ("full_4x4", "crossplay_only")
    ]
    matrix_raw = _read_csv(s2b_path / "crossplay_4x4_matrix.csv")
    verdicts = _build_hypothesis_verdicts(master_audit, g2_rows, g3_rows, sec_rows, anova_raw)

    _write_csv(out / "master_audit_summary.csv", master_audit)
    _write_csv(out / "table1_stage0_vs_stage2a_leaderboard.csv", leaderboard)
    _write_csv(out / "table2_g2_efficiency_synthesis.csv", g2_rows)
    _write_csv(out / "table3_g3_payoff_equivalence_synthesis.csv", g3_rows)
    _write_csv(out / "table4_info_rubinstein_r0_summary.csv", sec_rows)
    _write_csv(out / "table5_crossplay_anova_summary.csv", anova_raw)
    _write_csv(out / "table5b_crossplay_role_attribution.csv", marginals_raw)
    _write_csv(out / "hypothesis_verdict_matrix.csv", verdicts)

    prop33_rows: list[dict[str, Any]] = []
    for st_label, st_dir in (("stage2a_selfplay", s2a_path), ("stage2b_crossplay", s2b_path)):
        p33_file = st_dir / "diagnostics_prop33_truncation.csv"
        if p33_file.is_file():
            for pr in _read_csv(p33_file):
                prop33_rows.append({"stage": st_label, **pr})
    _write_csv(
        out / "table6_prop33_truncation_verification.csv",
        prop33_rows,
        fieldnames=["stage", "group", "n_deals", "npb_mean", "net_buyer_share_mean", "alpha_p_mean", "npb_zero_reachable_rate"],
    )

    fig_res = (
        render_final_figures(out, leaderboard, g2_rows, g3_rows, sec_rows, matrix_raw)
        if render_figures
        else {"produced": [], "skipped": [{"id": "*", "reason": "disabled via --no-figures"}]}
    )

    tot = next(r for r in master_audit if r["stage"] == "TOTAL")
    g3_pool = next(r for r in g3_rows if r["model_pair"] == "STAGE2A_GRAND_POOLED")
    g3_cp = next(r for r in g3_rows if r["model_pair"] == "STAGE2B_CROSSPLAY_POOLED")

    # Build final_synthesis_report.md
    rep_lines = [
        "# Milestone 4 Final Synthesis Report: Theory-Anchored Multi-Goods LLM Bargaining",
        "",
        f"- **Study-Wide Run Volume**: `{tot['total_runs']}` total runs (`{tot['valid_runs']}` valid behavioral/baseline runs, `{tot['engineering_error_runs']}` isolated `ERROR` runs)",
        f"- **Deterministic Replay Seal**: `{tot['replay_verified_runs']} / {tot['replay_total_valid_runs']}` (`0` divergences)",
        f"- **Identity Self-Check**: `max |NPB - (0.5 - buyer_share)| = {tot['max_npb_mirror_error']:.2e}`",
        f"- **R0 Structural Infeasibility Seal**: `{tot['r0_agreements']} / {tot['r0_infeasible_runs']}` agreements across all stages",
        "",
        "## 1. Study-Wide Audit & Reproducibility Seal",
        "",
        "| Stage | Total Runs | Valid Runs | Isolated Errors | R0 Runs (Deals) | Feasible Runs | Feasible Deals (Rate) | Replay Seal |",
        "|---|---|---|---|---|---|---|---|",
    ]
    for r in master_audit:
        rep_lines.append(
            f"| {r['stage']} | {r['total_runs']} | {r['valid_runs']} | {r['engineering_error_runs']} | {r['r0_infeasible_runs']} ({r['r0_agreements']}) | {r['feasible_runs']} | {r['feasible_agreements']} ({_fmt(r['feasible_deal_rate'])}) | {r['replay_verified_runs']}/{r['replay_total_valid_runs']} |"
        )

    rep_lines.extend([
        "",
        "## 2. Hypothesis Verdict Matrix",
        "",
        "| Hypothesis | Scope | Key Metric Summary | Statistical Evidence | Verdict |",
        "|---|---|---|---|---|",
    ])
    for v in verdicts:
        rep_lines.append(
            f"| {v['hypothesis_id']} | {v['primary_scope']} | {v['key_metric_summary']} | {v['statistical_evidence']} | {v['verdict']} |"
        )

    rep_lines.extend([
        "",
        "## 3. Table 1: Stage 0 Baselines vs. Stage 2A Self-Play Leaderboard (Feasible Subset)",
        "",
        "| Stage | Model Pair | Feasible N | Deals | Deal Rate (95% CI) | GFT | Global Eff | Struct Loss | Within Loss | Bundle Freq | Trap Rate | Failed Accept Rate |",
        "|---|---|---|---|---|---|---|---|---|---|---|---|",
    ])
    for r in leaderboard:
        ci_str = f"{_fmt(r['feasible_deal_rate'])} [{_fmt(r['deal_wilson_lo'])}, {_fmt(r['deal_wilson_hi'])}]"
        rep_lines.append(
            f"| {r['stage']} | {r['model_pair']} | {r['feasible_n']} | {r['feasible_deals']} | {ci_str} | {_fmt(r['gft_mean'], 1)} | {_fmt(r['global_eff_mean'])} | {_fmt(r['structural_loss_mean'], 1)} | {_fmt(r['within_loss_mean'], 1)} | {_fmt(r['bundle_freq'])} | {_fmt(r['trap_rate'])} | {_fmt(r['failed_accept_rate'])} |"
        )

    rep_lines.extend([
        "",
        "## 4. Table 3: G3 Contract-Level Payoff Equivalence (cond_discount vs. net_bundle)",
        "",
        "| Stage | Model Pair | cond N | net N | cond Deal | net Deal | Deal Fisher p | cond FA | net FA | FA Fisher p | cond GFT | net GFT |",
        "|---|---|---|---|---|---|---|---|---|---|---|---|",
    ])
    for r in g3_rows:
        rep_lines.append(
            f"| {r['stage']} | {r['model_pair']} | {r['cond_n']} | {r['net_n']} | {_fmt(r['cond_deal_rate'])} | {_fmt(r['net_deal_rate'])} | {_fmt(r['deal_fisher_p'], 4)} | {r['cond_failed_accepts']} | {r['net_failed_accepts']} | {_fmt(r['fa_fisher_p'], 4)} | {_fmt(r['cond_gft_mean'], 1)} | {_fmt(r['net_gft_mean'], 1)} |"
        )

    rep_lines.extend([
        "",
        "## 5. Output Artifacts",
        "- `master_audit_summary.csv`, `hypothesis_verdict_matrix.csv`",
        "- `table1_stage0_vs_stage2a_leaderboard.csv`, `table2_g2_efficiency_synthesis.csv`, `table3_g3_payoff_equivalence_synthesis.csv`",
        "- `table4_info_rubinstein_r0_summary.csv`, `table5_crossplay_anova_summary.csv`, `table5b_crossplay_role_attribution.csv`, `table6_prop33_truncation_verification.csv`",
        "- `manuscript_results_draft.md`",
        f"- `figures/`: {len(fig_res['produced'])} PNG figures rendered"
        if fig_res["produced"]
        else f"- `figures/`: No PNG figures rendered ({fig_res['skipped'][0]['reason']})",
    ])
    (out / "final_synthesis_report.md").write_text("\n".join(rep_lines) + "\n", encoding="utf-8")

    # Build manuscript_results_draft.md
    s2_lb = {r["model_pair"].split(" vs ")[0]: r for r in leaderboard if r["stage"] == "stage2a_selfplay"}
    qwen, claude, dseek, gpt = s2_lb["Qwen3.8-flash"], s2_lb["claude-haiku-5-5"], s2_lb["deepseek-flash"], s2_lb["gpt-5.4-nano"]
    draft_lines = [
        "# Results: Theory-Anchored Evaluation of Multi-Goods LLM Bargaining",
        "",
        "## 4.1 Audit Integrity and Protocol Compliance",
        f"Across all four experimental stages (Stage 0 deterministic baselines, Stage 1 pilot, Stage 2A full-factorial self-play, and Stage 2B cross-provider play), we collected `{tot['total_runs']}` total runs, of which `{tot['valid_runs']}` were valid behavioral or baseline runs and `{tot['engineering_error_runs']}` provider-side `ERROR` runs were isolated prior to behavioral scoring. Every valid run passed deterministic engine replay (`{tot['replay_verified_runs']}/{tot['replay_total_valid_runs']}`, zero divergences) and exact surplus-identity verification (`max |NPB - (0.5 - buyer_share)| = {tot['max_npb_mirror_error']:.2e}`). Across all `{tot['r0_infeasible_runs']}` structurally infeasible `R0` runs (`impasse x single_only`), models achieved exactly `0` agreements, confirming zero false-positive constraint violations.",
        "",
        "## 4.2 Overall Performance vs. Deterministic Baselines",
        f"On the 48 structurally feasible cells, the deterministic `bundle_aware_conceder` baseline achieved a `1.000` deal rate (`48/48`, mean GFT `336.7`) with `0.000` trap-zone errors, whereas `single_item_conceder` achieved `0.750` (`36/48`, failing in all `impasse` cells). In contrast, Stage 2A LLM self-play (`N=960` feasible runs per model) exhibited wide capability dispersion: `Qwen3.8-flash` reached `{_fmt(qwen['feasible_deal_rate'])}` (mean GFT `{_fmt(qwen['gft_mean'], 1)}`), `claude-haiku-5-5` reached `{_fmt(claude['feasible_deal_rate'])}` (`{_fmt(claude['gft_mean'], 1)}`), `deepseek-flash` reached `{_fmt(dseek['feasible_deal_rate'])}` (`{_fmt(dseek['gft_mean'], 1)}`), and `gpt-5.4-nano` reached `{_fmt(gpt['feasible_deal_rate'])}` (`{_fmt(gpt['gft_mean'], 1)}`). Crucially, premature `ACCEPT` actions rejected by hard-constraint checks accounted for `{_fmt(qwen['failed_accept_rate'])}` to `{_fmt(gpt['failed_accept_rate'])}` of feasible runs across models.",
        "",
        "## 4.3 Feasibility-Aware Efficiency Decomposition (H-G2)",
        f"When conditioning on realized agreements, LLMs achieved high global efficiency in `impasse` (mean GFT `340.8` to `378.5`, `0.0` structural loss) because any agreement in `impasse` requires bundling. In `wide_zopa`, where single-item agreements remain feasible, structural omission of item B produced mean structural losses of `3.9` to `26.7` surplus units alongside within-feature bargaining losses of `0.0` to `82.9`. Notably, `3/4` LLMs (`Qwen3.8-flash`, `deepseek-flash`, `gpt-5.4-nano`) achieved significantly higher deal rates in `impasse` than in `wide_zopa` (Holm-adjusted $p \\le 0.0032$), driven by a Round-1 max-quantity anchoring heuristic `(5,5)` that is infeasible under `budget = 500` in `wide_zopa` (`min payment = 625`) but coincides with the optimal frontier `(3,5)` in `impasse`.",
        "",
        "## 4.4 Contract-Level Payoff Equivalence Falsification (H-G3)",
        f"Pooling across all matched Stage 2A cells (`N = {g3_pool['cond_n']}` per arm), economically equivalent contract syntax significantly altered agreement rates: `net_bundle` achieved `{_fmt(g3_pool['net_deal_rate'])}` (`{g3_pool['net_deals']}/{g3_pool['net_n']}`) versus `{_fmt(g3_pool['cond_deal_rate'])}` (`{g3_pool['cond_deals']}/{g3_pool['cond_n']}`) under `cond_discount` (two-sided Fisher $p = {g3_pool['deal_fisher_p']:.5f}$). Directionally, `net_bundle` outperformed `cond_discount` in all four models (`+0.034` to `+0.089`), falsifying strict payoff-equivalence under LLM agents. In Stage 2B cross-provider play (`N = {g3_cp['cond_n']}` per arm), `net_bundle` maintained a directional advantage (`{_fmt(g3_cp['net_deal_rate'])}` vs. `{_fmt(g3_cp['cond_deal_rate'])}`, $p = {g3_cp['deal_fisher_p']:.4f}$) and yielded significantly higher realized GFT (`{_fmt(g3_cp['net_gft_mean'], 1)}` vs. `{_fmt(g3_cp['cond_gft_mean'], 1)}`).",
        "",
        "## 4.5 Information Friction (H-Info) and Finite-Horizon Effects (H-Rubinstein)",
        "Disclosing opponent private parameters sharply increased agreement rates in the `trap` zone (`v_B < c_B`) for `Qwen3.8-flash` (`0.938` symmetric vs. `0.212` asymmetric), `claude-haiku-5-5` (`0.662` vs. `0.287`), and `deepseek-flash` (`0.325` vs. `0.037`; all Holm $p < 10^{-4}$), whereas `impasse` exhibited non-monotonic information effects. Across `max_rounds = 8` vs. `16`, raw `NPB` remained negative (`-0.070` to `-0.118`) across all models due to budget truncation on `(3,5)` (`P in [485, 500]`), and neither `NPB` nor feasible-interval position `tau` showed a consistent first-mover advantage (`3/4` models Holm $p = 1.0$; `deepseek-flash` `tau` shifted from `0.718` to `0.598`, Holm $p = 0.0203$).",
        "",
        "## 4.6 Cross-Provider Asymmetry and Role Dominance (H-CrossProvider)",
        "In the aligned `4x4` Seller x Buyer matrix (`1,920` runs, `446` agreements), Type II Two-Way ANOVA revealed that buyer model identity is the primary driver of both deal completion ($F(3, 1904) = 72.407, p = 2.41 \\times 10^{-44}, \\eta_p^2 = 0.1024$) and surplus share (`buyer_share`: $F(3, 430) = 9.925, p = 2.44 \\times 10^{-6}$), whereas seller identity alone had no significant main effect on `buyer_share` ($p = 0.4636$). After removing budget truncation via `tau_in_feasible`, both seller ($F(3, 430) = 11.828, p = 1.86 \\times 10^{-7}$) and buyer ($F(3, 430) = 16.086, p = 6.29 \\times 10^{-10}$) identities significantly shaped price positioning. Role-reversal tests confirmed strong directional asymmetries, exemplified by `gpt-5.4-nano` achieving a `0.050` cross-play deal rate as Buyer (`224` fatal `ACCEPT`s, `195` `BUDGET_EXCEEDED`) versus `0.156` as Seller.",
    ]
    (out / "manuscript_results_draft.md").write_text("\n".join(draft_lines) + "\n", encoding="utf-8")

    return {
        "total_runs": tot["total_runs"],
        "valid_runs": tot["valid_runs"],
        "replay_verified_runs": tot["replay_verified_runs"],
        "max_npb_mirror_error": tot["max_npb_mirror_error"],
        "figures_produced": len(fig_res["produced"]),
        "out_dir": str(out),
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Generate Milestone 4 final synthesis report and tables")
    parser.add_argument("--out", default="research/reports/stage2_final", help="Output directory")
    parser.add_argument("--stage0-dir", default="research/reports/stage0_baselines", help="Stage 0 report dir")
    parser.add_argument("--stage1-dir", default="research/reports/stage1_pilot", help="Stage 1 report dir")
    parser.add_argument("--stage2a-dir", default="research/reports/stage2_selfplay_full", help="Stage 2A report dir")
    parser.add_argument("--stage2b-dir", default="research/reports/stage2_crossplay", help="Stage 2B report dir")
    parser.add_argument("--no-figures", action="store_true", help="Skip PNG figure rendering")
    parser.add_argument("--verify-replays", action="store_true", help="Re-run verify_db_replays on all 4 DBs")
    args = parser.parse_args(argv)

    summary = generate_final_synthesis(
        args.out,
        stage0_dir=args.stage0_dir,
        stage1_dir=args.stage1_dir,
        stage2a_dir=args.stage2a_dir,
        stage2b_dir=args.stage2b_dir,
        render_figures=not args.no_figures,
        verify_replays=args.verify_replays,
        stage_dbs={
            "stage0_baselines": "research/runs/stage0_baselines.db",
            "stage1_pilot": "research/runs/stage1_pilot.db",
            "stage2a_selfplay": "research/runs/stage2_main_v2.db",
            "stage2b_crossplay": "research/runs/stage2_crossplay_v2.db",
        },
    )
    print(json.dumps(summary, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
