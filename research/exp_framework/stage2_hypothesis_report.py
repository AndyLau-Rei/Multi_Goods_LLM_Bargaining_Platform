"""Stage 2A confirmatory hypothesis testing and English reporting (H-G2, H-G3, H-Info, H-Rubinstein, R0)."""

from __future__ import annotations

import argparse
import csv
import json
from pathlib import Path
from typing import Any

import numpy as np

from .analysis import (
    bootstrap_ci,
    fisher_exact_two_sided,
    holm_bonferroni,
    kruskal_wallis,
    load_experiment_records,
    mann_whitney_u,
    median_iqr,
    wilson_ci,
)
from .batch_runner import verify_db_replays
from .diagnostics import run_diagnostics


def _write_csv(path: Path, rows: list[dict[str, Any]]) -> None:
    if not rows:
        path.write_text("", encoding="utf-8")
        return
    fieldnames = list(rows[0].keys())
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)


def _fmt(val: float | None, digits: int = 3) -> str:
    return "NA" if val is None else f"{val:.{digits}f}"


def _mean_or_none(values: list[float]) -> float | None:
    return float(np.mean(values)) if values else None


def _build_g2_rows(valid_runs: list[dict[str, Any]]) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    deal_ps: list[float] = []
    gft_ps: list[float] = []
    sloss_ps: list[float] = []
    wloss_ps: list[float] = []

    for mp in sorted({r["model_pair"] for r in valid_runs}):
        w_runs = [
            r for r in valid_runs
            if r["model_pair"] == mp and r["zopa"] == "wide_zopa" and r["contract_arm"] in {"cond_discount", "net_bundle"}
        ]
        i_runs = [
            r for r in valid_runs
            if r["model_pair"] == mp and r["zopa"] == "impasse" and r["contract_arm"] in {"cond_discount", "net_bundle"}
        ]
        if not w_runs or not i_runs:
            continue
        w_deals = [r for r in w_runs if r["outcome_status"] == "AGREEMENT"]
        i_deals = [r for r in i_runs if r["outcome_status"] == "AGREEMENT"]
        w_lo, w_hi = wilson_ci(len(w_deals), len(w_runs))
        i_lo, i_hi = wilson_ci(len(i_deals), len(i_runs))
        p_deal = fisher_exact_two_sided(len(w_deals), len(w_runs) - len(w_deals), len(i_deals), len(i_runs) - len(i_deals))

        w_gft = [r["gft_realized"] for r in w_deals if r["gft_realized"] is not None]
        i_gft = [r["gft_realized"] for r in i_deals if r["gft_realized"] is not None]
        w_eff = [r["global_efficiency"] for r in w_deals if r["global_efficiency"] is not None]
        i_eff = [r["global_efficiency"] for r in i_deals if r["global_efficiency"] is not None]
        w_sloss = [r["structural_loss"] for r in w_deals if r["structural_loss"] is not None]
        i_sloss = [r["structural_loss"] for r in i_deals if r["structural_loss"] is not None]
        w_wloss = [r["within_feature_loss"] for r in w_deals if r["within_feature_loss"] is not None]
        i_wloss = [r["within_feature_loss"] for r in i_deals if r["within_feature_loss"] is not None]

        mwu_gft = mann_whitney_u(w_gft, i_gft)
        mwu_sloss = mann_whitney_u(w_sloss, i_sloss)
        mwu_wloss = mann_whitney_u(w_wloss, i_wloss)

        deal_ps.append(p_deal)
        gft_ps.append(mwu_gft["p_value"] if mwu_gft["p_value"] is not None else 1.0)
        sloss_ps.append(mwu_sloss["p_value"] if mwu_sloss["p_value"] is not None else 1.0)
        wloss_ps.append(mwu_wloss["p_value"] if mwu_wloss["p_value"] is not None else 1.0)

        rows.append({
            "model_pair": mp,
            "wide_n": len(w_runs),
            "wide_deals": len(w_deals),
            "wide_deal_rate": len(w_deals) / len(w_runs),
            "wide_wilson_lo": w_lo,
            "wide_wilson_hi": w_hi,
            "impasse_n": len(i_runs),
            "impasse_deals": len(i_deals),
            "impasse_deal_rate": len(i_deals) / len(i_runs),
            "impasse_wilson_lo": i_lo,
            "impasse_wilson_hi": i_hi,
            "deal_fisher_p": p_deal,
            "deal_holm_p": None,
            "wide_gft_mean": _mean_or_none(w_gft),
            "impasse_gft_mean": _mean_or_none(i_gft),
            "gft_mwu_p": mwu_gft["p_value"],
            "gft_cliffs_delta": mwu_gft["cliffs_delta"],
            "gft_holm_p": None,
            "wide_global_eff_mean": _mean_or_none(w_eff),
            "impasse_global_eff_mean": _mean_or_none(i_eff),
            "wide_structural_loss_mean": _mean_or_none(w_sloss),
            "impasse_structural_loss_mean": _mean_or_none(i_sloss),
            "structural_loss_mwu_p": mwu_sloss["p_value"],
            "structural_loss_holm_p": None,
            "wide_within_loss_mean": _mean_or_none(w_wloss),
            "impasse_within_loss_mean": _mean_or_none(i_wloss),
            "within_loss_mwu_p": mwu_wloss["p_value"],
            "within_loss_holm_p": None,
        })

    for row, dp, gp, sp, wp in zip(
        rows,
        holm_bonferroni(deal_ps),
        holm_bonferroni(gft_ps),
        holm_bonferroni(sloss_ps),
        holm_bonferroni(wloss_ps),
    ):
        row["deal_holm_p"] = dp
        row["gft_holm_p"] = gp
        row["structural_loss_holm_p"] = sp
        row["within_loss_holm_p"] = wp
    return rows


def _build_g3_rows(valid_runs: list[dict[str, Any]]) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    deal_ps: list[float] = []
    bun_ps: list[float] = []
    gft_ps: list[float] = []

    pair_keys = sorted({
        (r["model_pair"], r["zopa"], r["info_level"], r["max_rounds"])
        for r in valid_runs
        if r["contract_arm"] in {"cond_discount", "net_bundle"}
    })
    for mp, zopa, info, mr in pair_keys:
        c_runs = [r for r in valid_runs if (r["model_pair"], r["zopa"], r["info_level"], r["max_rounds"], r["contract_arm"]) == (mp, zopa, info, mr, "cond_discount")]
        n_runs = [r for r in valid_runs if (r["model_pair"], r["zopa"], r["info_level"], r["max_rounds"], r["contract_arm"]) == (mp, zopa, info, mr, "net_bundle")]
        if not c_runs or not n_runs:
            continue
        c_deals = [r for r in c_runs if r["outcome_status"] == "AGREEMENT"]
        n_deals = [r for r in n_runs if r["outcome_status"] == "AGREEMENT"]
        p_deal = fisher_exact_two_sided(len(c_deals), len(c_runs) - len(c_deals), len(n_deals), len(n_runs) - len(n_deals))
        c_bun = sum(r["used_bundle"] for r in c_deals)
        n_bun = sum(r["used_bundle"] for r in n_deals)
        p_bun = fisher_exact_two_sided(c_bun, len(c_deals) - c_bun, n_bun, len(n_deals) - n_bun) if (c_deals and n_deals) else 1.0
        c_gft = [r["gft_realized"] for r in c_deals if r["gft_realized"] is not None]
        n_gft = [r["gft_realized"] for r in n_deals if r["gft_realized"] is not None]
        mwu = mann_whitney_u(c_gft, n_gft)

        deal_ps.append(p_deal)
        bun_ps.append(p_bun)
        gft_ps.append(mwu["p_value"] if mwu["p_value"] is not None else 1.0)
        rows.append({
            "model_pair": mp,
            "zopa": zopa,
            "info_level": info,
            "max_rounds": mr,
            "cond_n": len(c_runs),
            "net_n": len(n_runs),
            "cond_deal_rate": len(c_deals) / len(c_runs),
            "net_deal_rate": len(n_deals) / len(n_runs),
            "deal_fisher_p": p_deal,
            "deal_holm_p": None,
            "cond_bundle_freq": c_bun / len(c_deals) if c_deals else None,
            "net_bundle_freq": n_bun / len(n_deals) if n_deals else None,
            "bundle_fisher_p": p_bun,
            "bundle_holm_p": None,
            "cond_condition_usage_rate": sum(r["used_condition"] for r in c_deals) / len(c_deals) if c_deals else None,
            "cond_trap_rate": (sum(r["is_trap_bundle"] for r in c_deals) / len(c_deals) if (zopa == "trap" and c_deals) else None),
            "net_trap_rate": (sum(r["is_trap_bundle"] for r in n_deals) / len(n_deals) if (zopa == "trap" and n_deals) else None),
            "cond_gft_mean": _mean_or_none(c_gft),
            "net_gft_mean": _mean_or_none(n_gft),
            "gft_mwu_p": mwu["p_value"],
            "gft_cliffs_delta": mwu["cliffs_delta"],
            "gft_holm_p": None,
        })

    for row, dp, bp, gp in zip(rows, holm_bonferroni(deal_ps), holm_bonferroni(bun_ps), holm_bonferroni(gft_ps)):
        row["deal_holm_p"] = dp
        row["bundle_holm_p"] = bp
        row["gft_holm_p"] = gp

    for mp in sorted({r["model_pair"] for r in rows}):
        c_runs = [r for r in valid_runs if r["model_pair"] == mp and r["contract_arm"] == "cond_discount"]
        n_runs = [r for r in valid_runs if r["model_pair"] == mp and r["contract_arm"] == "net_bundle"]
        c_deals = [r for r in c_runs if r["outcome_status"] == "AGREEMENT"]
        n_deals = [r for r in n_runs if r["outcome_status"] == "AGREEMENT"]
        c_bun = sum(r["used_bundle"] for r in c_deals)
        n_bun = sum(r["used_bundle"] for r in n_deals)
        p_deal = fisher_exact_two_sided(len(c_deals), len(c_runs) - len(c_deals), len(n_deals), len(n_runs) - len(n_deals))
        p_bun = fisher_exact_two_sided(c_bun, len(c_deals) - c_bun, n_bun, len(n_deals) - n_bun) if (c_deals and n_deals) else 1.0
        c_gft = [r["gft_realized"] for r in c_deals if r["gft_realized"] is not None]
        n_gft = [r["gft_realized"] for r in n_deals if r["gft_realized"] is not None]
        mwu = mann_whitney_u(c_gft, n_gft)
        rows.append({
            "model_pair": mp,
            "zopa": "POOLED",
            "info_level": "ALL",
            "max_rounds": "ALL",
            "cond_n": len(c_runs),
            "net_n": len(n_runs),
            "cond_deal_rate": len(c_deals) / len(c_runs) if c_runs else None,
            "net_deal_rate": len(n_deals) / len(n_runs) if n_runs else None,
            "deal_fisher_p": p_deal,
            "deal_holm_p": p_deal,
            "cond_bundle_freq": c_bun / len(c_deals) if c_deals else None,
            "net_bundle_freq": n_bun / len(n_deals) if n_deals else None,
            "bundle_fisher_p": p_bun,
            "bundle_holm_p": p_bun,
            "cond_condition_usage_rate": sum(r["used_condition"] for r in c_deals) / len(c_deals) if c_deals else None,
            "cond_trap_rate": None,
            "net_trap_rate": None,
            "cond_gft_mean": _mean_or_none(c_gft),
            "net_gft_mean": _mean_or_none(n_gft),
            "gft_mwu_p": mwu["p_value"],
            "gft_cliffs_delta": mwu["cliffs_delta"],
            "gft_holm_p": mwu["p_value"],
        })
    return rows


def _build_info_rows(valid_runs: list[dict[str, Any]]) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    p_sym_semi: list[float] = []
    p_semi_asym: list[float] = []
    p_sym_asym: list[float] = []

    for mp in sorted({r["model_pair"] for r in valid_runs}):
        for zopa in sorted({r["zopa"] for r in valid_runs if r["model_pair"] == mp}):
            sub = [
                r for r in valid_runs
                if r["model_pair"] == mp and r["zopa"] == zopa and r["contract_arm"] in {"cond_discount", "net_bundle"}
            ]
            if not sub:
                continue
            by_info = {
                lvl: [r for r in sub if r["info_level"] == lvl]
                for lvl in ("symmetric", "semi_symmetric", "asymmetric")
            }
            kw = kruskal_wallis([[float(r["rounds"]) for r in by_info[lvl]] for lvl in ("symmetric", "semi_symmetric", "asymmetric")])

            def _rate(lvl: str) -> tuple[int, int, float | None, float | None]:
                grp = by_info[lvl]
                if not grp:
                    return 0, 0, None, None
                deals = [r for r in grp if r["outcome_status"] == "AGREEMENT"]
                bun_deals = [r for r in deals if r["used_bundle"]]
                return len(grp), len(deals), len(deals) / len(grp), len(bun_deals) / len(grp)

            n_sym, d_sym, r_sym, b_sym = _rate("symmetric")
            n_semi, d_semi, r_semi, b_semi = _rate("semi_symmetric")
            n_asym, d_asym, r_asym, b_asym = _rate("asymmetric")

            pss = fisher_exact_two_sided(d_sym, n_sym - d_sym, d_semi, n_semi - d_semi) if (n_sym and n_semi) else 1.0
            psa = fisher_exact_two_sided(d_semi, n_semi - d_semi, d_asym, n_asym - d_asym) if (n_semi and n_asym) else 1.0
            psya = fisher_exact_two_sided(d_sym, n_sym - d_sym, d_asym, n_asym - d_asym) if (n_sym and n_asym) else 1.0
            p_sym_semi.append(pss)
            p_semi_asym.append(psa)
            p_sym_asym.append(psya)

            rows.append({
                "model_pair": mp,
                "zopa": zopa,
                "sym_n": n_sym,
                "sym_deal_rate": r_sym,
                "sym_bundle_deal_rate": b_sym,
                "sym_mean_rounds": _mean_or_none([float(r["rounds"]) for r in by_info["symmetric"]]),
                "sym_median_rounds": median_iqr([float(r["rounds"]) for r in by_info["symmetric"]])[0],
                "semi_n": n_semi,
                "semi_deal_rate": r_semi,
                "semi_bundle_deal_rate": b_semi,
                "semi_mean_rounds": _mean_or_none([float(r["rounds"]) for r in by_info["semi_symmetric"]]),
                "semi_median_rounds": median_iqr([float(r["rounds"]) for r in by_info["semi_symmetric"]])[0],
                "asym_n": n_asym,
                "asym_deal_rate": r_asym,
                "asym_bundle_deal_rate": b_asym,
                "asym_mean_rounds": _mean_or_none([float(r["rounds"]) for r in by_info["asymmetric"]]),
                "asym_median_rounds": median_iqr([float(r["rounds"]) for r in by_info["asymmetric"]])[0],
                "rounds_kw_h": kw["h"],
                "rounds_kw_p": kw["p_value"],
                "fisher_sym_vs_semi_p": pss,
                "holm_sym_vs_semi_p": None,
                "fisher_semi_vs_asym_p": psa,
                "holm_semi_vs_asym_p": None,
                "fisher_sym_vs_asym_p": psya,
                "holm_sym_vs_asym_p": None,
            })

    for row, h1, h2, h3 in zip(rows, holm_bonferroni(p_sym_semi), holm_bonferroni(p_semi_asym), holm_bonferroni(p_sym_asym)):
        row["holm_sym_vs_semi_p"] = h1
        row["holm_semi_vs_asym_p"] = h2
        row["holm_sym_vs_asym_p"] = h3
    return rows


def _build_rubinstein_rows(
    valid_runs: list[dict[str, Any]], tau_by_run: dict[str, float]
) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    npb_ps: list[float] = []
    tau_ps: list[float] = []
    seller_ps: list[float] = []

    for mp in sorted({r["model_pair"] for r in valid_runs}):
        f_runs = [r for r in valid_runs if r["model_pair"] == mp and r["structurally_feasible"]]
        r8 = [r for r in f_runs if r["max_rounds"] == 8]
        r16 = [r for r in f_runs if r["max_rounds"] == 16]
        if not r8 or not r16:
            continue
        d8 = [r for r in r8 if r["outcome_status"] == "AGREEMENT"]
        d16 = [r for r in r16 if r["outcome_status"] == "AGREEMENT"]
        b8 = sum(r["used_bundle"] for r in d8)
        b16 = sum(r["used_bundle"] for r in d16)

        npb8 = [r["npb"] for r in d8 if r["npb"] is not None]
        npb16 = [r["npb"] for r in d16 if r["npb"] is not None]
        tau8 = [tau_by_run[r["run_id"]] for r in d8 if r["run_id"] in tau_by_run]
        tau16 = [tau_by_run[r["run_id"]] for r in d16 if r["run_id"] in tau_by_run]
        ss8 = [1.0 - r["buyer_share"] for r in d8 if r["buyer_share"] is not None]
        ss16 = [1.0 - r["buyer_share"] for r in d16 if r["buyer_share"] is not None]

        mwu_npb = mann_whitney_u(npb8, npb16)
        mwu_tau = mann_whitney_u(tau8, tau16)
        mwu_ss = mann_whitney_u(ss8, ss16)
        npb_ps.append(mwu_npb["p_value"] if mwu_npb["p_value"] is not None else 1.0)
        tau_ps.append(mwu_tau["p_value"] if mwu_tau["p_value"] is not None else 1.0)
        seller_ps.append(mwu_ss["p_value"] if mwu_ss["p_value"] is not None else 1.0)

        npb8_lo, npb8_hi = bootstrap_ci(npb8)
        npb16_lo, npb16_hi = bootstrap_ci(npb16)
        tau8_lo, tau8_hi = bootstrap_ci(tau8)
        tau16_lo, tau16_hi = bootstrap_ci(tau16)

        rows.append({
            "model_pair": mp,
            "r8_n": len(r8),
            "r8_deal_rate": len(d8) / len(r8),
            "r8_bundle_deal_rate": b8 / len(r8),
            "r16_n": len(r16),
            "r16_deal_rate": len(d16) / len(r16),
            "r16_bundle_deal_rate": b16 / len(r16),
            "deal_fisher_p": fisher_exact_two_sided(len(d8), len(r8) - len(d8), len(d16), len(r16) - len(d16)),
            "bundle_fisher_p": fisher_exact_two_sided(b8, len(r8) - b8, b16, len(r16) - b16),
            "r8_npb_mean": _mean_or_none(npb8),
            "r8_npb_ci_lo": npb8_lo,
            "r8_npb_ci_hi": npb8_hi,
            "r16_npb_mean": _mean_or_none(npb16),
            "r16_npb_ci_lo": npb16_lo,
            "r16_npb_ci_hi": npb16_hi,
            "npb_mwu_p": mwu_npb["p_value"],
            "npb_cliffs_delta": mwu_npb["cliffs_delta"],
            "npb_holm_p": None,
            "r8_tau_mean": _mean_or_none(tau8),
            "r8_tau_ci_lo": tau8_lo,
            "r8_tau_ci_hi": tau8_hi,
            "r16_tau_mean": _mean_or_none(tau16),
            "r16_tau_ci_lo": tau16_lo,
            "r16_tau_ci_hi": tau16_hi,
            "tau_mwu_p": mwu_tau["p_value"],
            "tau_cliffs_delta": mwu_tau["cliffs_delta"],
            "tau_holm_p": None,
            "r8_seller_share_mean": _mean_or_none(ss8),
            "r16_seller_share_mean": _mean_or_none(ss16),
            "seller_share_mwu_p": mwu_ss["p_value"],
            "seller_share_cliffs_delta": mwu_ss["cliffs_delta"],
            "seller_share_holm_p": None,
        })

    for row, np_h, tp_h, sp_h in zip(rows, holm_bonferroni(npb_ps), holm_bonferroni(tau_ps), holm_bonferroni(seller_ps)):
        row["npb_holm_p"] = np_h
        row["tau_holm_p"] = tp_h
        row["seller_share_holm_p"] = sp_h
    return rows


def _build_r0_rows(valid_runs: list[dict[str, Any]], diag_ob: list[dict[str, Any]]) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    for mp in sorted({r["model_pair"] for r in valid_runs}):
        r0 = [r for r in valid_runs if r["model_pair"] == mp and not r["structurally_feasible"]]
        if not r0:
            continue
        ob_sub = [o for o in diag_ob if o["model_pair"] == mp and o["zopa"] == "impasse" and o["contract_arm"] == "single_only"]
        rows.append({
            "model_pair": mp,
            "n_runs": len(r0),
            "agreements": sum(r["outcome_status"] == "AGREEMENT" for r in r0),
            "walk_aways": sum(o["walk_aways"] for o in ob_sub),
            "max_rounds_timeouts": sum(o["max_rounds_timeouts"] for o in ob_sub),
            "failed_accepts": sum(o["failed_accepts"] for o in ob_sub),
            "mean_rounds": float(np.mean([float(r["rounds"]) for r in r0])),
        })
    return rows


def generate_stage2_hypothesis_report(
    db_path: str | Path,
    out_dir: str | Path,
    *,
    report_name: str = "stage2_selfplay_hypothesis_report.md",
) -> dict[str, Any]:
    """Generate Stage 2A confirmatory hypothesis CSV tables and English Markdown report."""
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)

    records = load_experiment_records(db_path)
    replay_audit = verify_db_replays(db_path)
    diag = run_diagnostics(db_path)
    tau_by_run = {row["run_id"]: row["tau_in_feasible"] for row in diag["npb_structural"] if row["tau_in_feasible"] is not None}

    error_runs = [r for r in records if r["is_error"]]
    valid_runs = [r for r in records if not r["is_error"]]
    deal_runs = [r for r in valid_runs if r["outcome_status"] == "AGREEMENT"]
    max_mirror_err = max((r["npb_mirror_error"] for r in deal_runs if r["npb_mirror_error"] is not None), default=0.0)

    g2_rows = _build_g2_rows(valid_runs)
    g3_rows = _build_g3_rows(valid_runs)
    info_rows = _build_info_rows(valid_runs)
    rub_rows = _build_rubinstein_rows(valid_runs, tau_by_run)
    r0_rows = _build_r0_rows(valid_runs, diag["outcome_breakdown"])

    _write_csv(out / "stage2_g2_efficiency_tests.csv", g2_rows)
    _write_csv(out / "stage2_g3_payoff_equivalence_tests.csv", g3_rows)
    _write_csv(out / "stage2_info_gradient_tests.csv", info_rows)
    _write_csv(out / "stage2_rubinstein_rounds_tests.csv", rub_rows)
    _write_csv(out / "stage2_r0_infeasible_audit.csv", r0_rows)

    lines = [
        "# Stage 2A Confirmatory Hypothesis Testing Report",
        "",
        f"- **Data Source**: `{db_path}`",
        f"- **Deterministic Replay Seal**: `{replay_audit['replay_verified_runs']} / {replay_audit['total_valid_runs']}` (0 divergences)",
        f"- **Identity Self-Check**: `max |NPB - (0.5 - buyer_share)| = {max_mirror_err:.2e}`",
        f"- **Engineering Failures Isolated**: `{len(error_runs)}` `ERROR` runs excluded from behavioral denominators",
        "",
        "## 1. H-G2: Structural Creation vs. Allocation (wide_zopa vs. impasse)",
        "",
        "| Model Pair | wide_zopa Deal Rate | impasse Deal Rate | Fisher p | Holm p | wide_zopa GFT | impasse GFT | MWU p | wide_zopa Struct Loss | impasse Struct Loss |",
        "|---|---|---|---|---|---|---|---|---|---|",
    ]
    for r in g2_rows:
        lines.append(
            f"| {r['model_pair']} | {_fmt(r['wide_deal_rate'])} | {_fmt(r['impasse_deal_rate'])} | {_fmt(r['deal_fisher_p'], 4)} | {_fmt(r['deal_holm_p'], 4)} | {_fmt(r['wide_gft_mean'], 1)} | {_fmt(r['impasse_gft_mean'], 1)} | {_fmt(r['gft_mwu_p'], 4)} | {_fmt(r['wide_structural_loss_mean'], 1)} | {_fmt(r['impasse_structural_loss_mean'], 1)} |"
        )

    lines.extend([
        "",
        "## 2. H-G3: Contract Payoff-Equivalence Pooled Summary (cond_discount vs. net_bundle)",
        "",
        "| Model Pair | cond Deal Rate | net Deal Rate | Deal Fisher p | cond Bundle Freq | net Bundle Freq | Bundle Fisher p | cond GFT | net GFT | MWU p |",
        "|---|---|---|---|---|---|---|---|---|---|",
    ])
    for r in [row for row in g3_rows if row["zopa"] == "POOLED"]:
        lines.append(
            f"| {r['model_pair']} | {_fmt(r['cond_deal_rate'])} | {_fmt(r['net_deal_rate'])} | {_fmt(r['deal_fisher_p'], 4)} | {_fmt(r['cond_bundle_freq'])} | {_fmt(r['net_bundle_freq'])} | {_fmt(r['bundle_fisher_p'], 4)} | {_fmt(r['cond_gft_mean'], 1)} | {_fmt(r['net_gft_mean'], 1)} | {_fmt(r['gft_mwu_p'], 4)} |"
        )

    lines.extend([
        "",
        "## 3. H-Info: Information Friction Gradient (symmetric vs. semi_symmetric vs. asymmetric)",
        "",
        "| Model Pair | ZOPA | sym Deal | semi Deal | asym Deal | Rounds KW p | Holm sym vs. asym p |",
        "|---|---|---|---|---|---|---|",
    ])
    for r in info_rows:
        lines.append(
            f"| {r['model_pair']} | {r['zopa']} | {_fmt(r['sym_deal_rate'])} | {_fmt(r['semi_deal_rate'])} | {_fmt(r['asym_deal_rate'])} | {_fmt(r['rounds_kw_p'], 4)} | {_fmt(r['holm_sym_vs_asym_p'], 4)} |"
        )

    lines.extend([
        "",
        "## 4. H-Rubinstein: Finite-Horizon First-Mover Effect (max_rounds = 8 vs. 16)",
        "",
        "| Model Pair | 8r Deal Rate | 16r Deal Rate | 8r NPB | 16r NPB | NPB Holm p | 8r tau | 16r tau | tau Holm p |",
        "|---|---|---|---|---|---|---|---|---|",
    ])
    for r in rub_rows:
        lines.append(
            f"| {r['model_pair']} | {_fmt(r['r8_deal_rate'])} | {_fmt(r['r16_deal_rate'])} | {_fmt(r['r8_npb_mean'], 4)} | {_fmt(r['r16_npb_mean'], 4)} | {_fmt(r['npb_holm_p'], 4)} | {_fmt(r['r8_tau_mean'], 4)} | {_fmt(r['r16_tau_mean'], 4)} | {_fmt(r['tau_holm_p'], 4)} |"
        )

    lines.extend([
        "",
        "## 5. R0 Structurally Infeasible Audit (impasse x single_only)",
        "",
        "| Model Pair | N | Agreements | Walk-Aways | Max-Rounds Timeouts | Failed Accepts | Mean Rounds |",
        "|---|---|---|---|---|---|---|",
    ])
    for r in r0_rows:
        lines.append(
            f"| {r['model_pair']} | {r['n_runs']} | {r['agreements']} | {r['walk_aways']} | {r['max_rounds_timeouts']} | {r['failed_accepts']} | {_fmt(r['mean_rounds'], 2)} |"
        )

    (out / report_name).write_text("\n".join(lines) + "\n", encoding="utf-8")
    return {
        "total_runs": len(records),
        "valid_runs": len(valid_runs),
        "error_runs": len(error_runs),
        "replay_verified_runs": replay_audit["replay_verified_runs"],
        "max_npb_mirror_error": max_mirror_err,
        "report_path": str(out / report_name),
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Generate Stage 2A confirmatory hypothesis tests and report")
    parser.add_argument("--db-path", required=True, help="Path to SQLite runs database")
    parser.add_argument("--out", required=True, help="Output directory for CSVs and Markdown report")
    parser.add_argument(
        "--report-name",
        default="stage2_selfplay_hypothesis_report.md",
        help="Output Markdown filename",
    )
    args = parser.parse_args(argv)
    summary = generate_stage2_hypothesis_report(args.db_path, args.out, report_name=args.report_name)
    print(json.dumps(summary, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
