"""Patch 4: Export Stage 2 final, M1/M3 diagnostics, and reasoning slice CSVs to LaTeX booktabs tables and macros."""

from __future__ import annotations

import argparse
import csv
import json
from pathlib import Path
from typing import Any


def _read_csv(path: Path) -> list[dict[str, str]]:
    if not path.is_file():
        return []
    with path.open("r", encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle))


def _esc(text: Any) -> str:
    s = "" if text is None else str(text)
    return s.replace("\\", "\\textbackslash{}").replace("_", "\\_").replace("%", "\\%").replace("&", "\\&")


def _num(val: Any, digits: int = 3) -> str:
    if val is None or val == "" or str(val).upper() == "NA":
        return "--"
    return f"{float(val):.{digits}f}"


def _pval(val: Any) -> str:
    if val is None or val == "" or str(val).upper() == "NA":
        return "--"
    v = float(val)
    if v < 1e-4:
        return f"{v:.2e}"
    return f"{v:.4f}"


def _short_model(pair: str) -> str:
    return pair.split(" vs ")[0]


def _booktabs(headers: list[str], rows: list[list[str]], align: str, caption: str, label: str) -> str:
    lines = [
        "\\begin{table}[htbp]",
        "\\centering",
        f"\\caption{{{caption}}}",
        f"\\label{{{label}}}",
        f"\\begin{{tabular}}{{{align}}}",
        "\\toprule",
        " & ".join(headers) + " \\\\",
        "\\midrule",
    ]
    for r in rows:
        lines.append(" & ".join(r) + " \\\\")
    lines.extend(["\\bottomrule", "\\end{tabular}", "\\end{table}", ""])
    return "\n".join(lines)


def export_latex_artifacts(
    out_dir: str | Path = "research/reports/stage2_final/latex",
    *,
    final_dir: str | Path = "research/reports/stage2_final",
    stage2a_dir: str | Path = "research/reports/stage2_selfplay_full",
    reasoning_dir: str | Path = "research/reports/stage2_reasoning",
) -> dict[str, Any]:
    """Generate booktabs .tex tables and metrics_macros.tex strictly inside out_dir."""
    out = Path(out_dir)
    tables_dir = out / "tables"
    tables_dir.mkdir(parents=True, exist_ok=True)
    f_path, s2a_path, r_path = Path(final_dir), Path(stage2a_dir), Path(reasoning_dir)

    written_tables: list[str] = []

    def _write_table(name: str, content: str) -> None:
        p = tables_dir / name
        p.write_text(content, encoding="utf-8")
        written_tables.append(str(p))

    audit = _read_csv(f_path / "master_audit_summary.csv")
    if audit:
        _write_table(
            "table_audit.tex",
            _booktabs(
                ["Stage", "Total", "Valid", "Error", "R0 (Deals)", "Feasible (Deals)", "Rate", "Replay"],
                [
                    [
                        _esc(r["stage"]), r["total_runs"], r["valid_runs"], r["engineering_error_runs"],
                        f"{r['r0_infeasible_runs']} ({r['r0_agreements']})",
                        f"{r['feasible_runs']} ({r['feasible_agreements']})",
                        _num(r["feasible_deal_rate"]),
                        f"{r['replay_verified_runs']}/{r['replay_total_valid_runs']}",
                    ]
                    for r in audit
                ],
                "lrrrrrrr",
                "Study-Wide Audit and Replay Verification Summary",
                "tab:audit_summary",
            ),
        )

    lb = _read_csv(f_path / "table1_stage0_vs_stage2a_leaderboard.csv")
    if lb:
        _write_table(
            "table_leaderboard.tex",
            _booktabs(
                ["Stage", "Agent", "N", "Deal Rate [95\\% CI]", "GFT", "Eff.", "Struct. Loss", "Bundle", "FA Rate"],
                [
                    [
                        _esc(r["stage"]), _esc(_short_model(r["model_pair"])), r["feasible_n"],
                        f"{_num(r['feasible_deal_rate'])} [{_num(r['deal_wilson_lo'])}, {_num(r['deal_wilson_hi'])}]",
                        _num(r["gft_mean"], 1), _num(r["global_eff_mean"]),
                        _num(r["structural_loss_mean"], 1), _num(r["bundle_freq"]), _num(r["failed_accept_rate"]),
                    ]
                    for r in lb
                ],
                "llrrrrrrr",
                "Stage 0 Baselines vs. Stage 2A Self-Play Feasible Performance",
                "tab:leaderboard",
            ),
        )

    g2 = _read_csv(f_path / "table2_g2_efficiency_synthesis.csv")
    if g2:
        _write_table(
            "table_g2_efficiency.tex",
            _booktabs(
                ["Stage", "Agent", "wide Deal", "impasse Deal", "Holm $p$", "wide GFT", "impasse GFT", "wide Struct. Loss"],
                [
                    [
                        _esc(r["stage"]), _esc(_short_model(r["model_pair"])),
                        _num(r["wide_deal_rate"]), _num(r["impasse_deal_rate"]), _pval(r["deal_holm_p"]),
                        _num(r["wide_gft_mean"], 1), _num(r["impasse_gft_mean"], 1), _num(r["wide_structural_loss_mean"], 1),
                    ]
                    for r in g2
                ],
                "llrrrrrr",
                "H-G2 Two-Term Efficiency Decomposition Across wide\\_zopa and impasse",
                "tab:g2_efficiency",
            ),
        )

    g3 = _read_csv(f_path / "table3_g3_payoff_equivalence_synthesis.csv")
    if g3:
        _write_table(
            "table_g3_payoff_equivalence.tex",
            _booktabs(
                ["Stage", "Model / Scope", "cond Deal", "net Deal", "Deal $p$", "cond FA", "net FA", "FA $p$"],
                [
                    [
                        _esc(r["stage"]), _esc(_short_model(r["model_pair"])),
                        _num(r["cond_deal_rate"]), _num(r["net_deal_rate"]), _pval(r["deal_fisher_p"]),
                        r["cond_failed_accepts"], r["net_failed_accepts"], _pval(r["fa_fisher_p"]),
                    ]
                    for r in g3
                ],
                "llrrrrrr",
                "H-G3 Contract-Level Payoff-Equivalence Comparison (cond\\_discount vs. net\\_bundle)",
                "tab:g3_equivalence",
            ),
        )

    sec = _read_csv(f_path / "table4_info_rubinstein_r0_summary.csv")
    if sec:
        _write_table(
            "table_info_rubinstein.tex",
            _booktabs(
                ["Model", "trap sym", "trap asym", "trap $p_{\\text{Holm}}$", "8r $\\alpha_P$", "16r $\\alpha_P$", "$\\alpha_P$ $p_{\\text{Holm}}$", "R0 WA / FA"],
                [
                    [
                        _esc(_short_model(r["model_pair"])),
                        _num(r["trap_sym_deal"]), _num(r["trap_asym_deal"]), _pval(r["trap_holm_sym_vs_asym_p"]),
                        _num(r["r8_tau"]), _num(r["r16_tau"]), _pval(r["tau_holm_p"]),
                        f"{r['r0_walk_aways']} / {r['r0_failed_accepts']}",
                    ]
                    for r in sec
                ],
                "lrrrrrrr",
                "Information Gradient (H-Info), Horizon Effects (H-Rubinstein), and R0 Exits",
                "tab:info_rubinstein",
            ),
        )

    anova = [r for r in _read_csv(f_path / "table5_crossplay_anova_summary.csv") if r["scope"] == "full_4x4" and r["metric"] in ("deal_indicator", "buyer_share", "tau_in_feasible", "net_buyer_share")]
    if anova:
        _write_table(
            "table_crossplay_anova.tex",
            _booktabs(
                ["Metric", "Factor", "df", "$F$", "$p$-value", "$\\eta_p^2$"],
                [
                    [
                        _esc(r["metric"]), _esc(r["term"]),
                        f"{r['df_term']}, {r['df_resid']}",
                        _num(r["f_stat"]), _pval(r["p_value"]), _num(r["partial_eta_sq"], 4),
                    ]
                    for r in anova
                ],
                "llrrrr",
                "H-CrossProvider Type II Two-Way ANOVA (Aligned 4$\\times$4 Matrix)",
                "tab:crossplay_anova",
            ),
        )

    roles = [r for r in _read_csv(f_path / "table5b_crossplay_role_attribution.csv") if r["scope"] == "crossplay_only"]
    if roles:
        _write_table(
            "table_crossplay_roles.tex",
            _booktabs(
                ["Role", "Model", "N", "Deal Rate", "Buyer Share", "$s_b^{\\mathrm{net}}$", "$\\alpha_P$", "Fatal ACCEPT (Budget)"],
                [
                    [
                        _esc(r["role"]), _esc(r["model"]), r["n_valid"],
                        _num(r["deal_rate"]), _num(r["buyer_share_mean"], 4),
                        _num(r.get("net_buyer_share_mean"), 4), _num(r["tau_mean"], 4),
                        f"{r['fatal_accept_as_actor']} ({r['fa_actor_budget_exceeded']})",
                    ]
                    for r in roles
                ],
                "llrrrrrr",
                "Cross-Play Role Marginals and Fatal Failed-ACCEPT Attribution",
                "tab:crossplay_roles",
            ),
        )

    p33 = _read_csv(f_path / "table6_prop33_truncation_verification.csv")
    if p33:
        _write_table(
            "table_prop33_truncation.tex",
            _booktabs(
                ["Stage", "Group", "Deals", "$\\mathrm{NPB}$", "$s_b^{\\mathrm{net}}$", "$\\alpha_P$", "$\\mathrm{NPB}=0$ Reachable"],
                [
                    [
                        _esc(r["stage"]), _esc(r["group"]), r["n_deals"],
                        _num(r["npb_mean"], 4), _num(r["net_buyer_share_mean"], 4),
                        _num(r["alpha_p_mean"], 4), _num(r["npb_zero_reachable_rate"]),
                    ]
                    for r in p33
                ],
                "llrrrrr",
                "Proposition 3.3 Verification: Budget-Truncated vs. Non-Truncated Distributional Metrics",
                "tab:prop33_truncation",
            ),
        )

    m1 = [r for r in _read_csv(s2a_path / "diagnostics_m1_knapsack.csv") if r["actor"] == "seller" and r["round_bucket"] == "R1" and r["zopa"] in ("wide_zopa", "impasse")]
    if m1:
        _write_table(
            "table_m1_knapsack.tex",
            _booktabs(
                ["Model", "ZOPA", "R1 Props", "Cost-Wall Hit", "Mean Cost", "Mean $q_A$", "Mean $q_B$", "$q_A \\in \\{4,5\\}$"],
                [
                    [
                        _esc(_short_model(r["model_pair"])), _esc(r["zopa"]), r["n_proposals"],
                        _num(r["cost_wall_collision_rate"]), _num(r["mean_basket_cost"], 1),
                        _num(r["mean_qA"], 2), _num(r["mean_qB"], 2), _num(r["qa_45_rate"]),
                    ]
                    for r in m1
                ],
                "llrrrrrr",
                "M1 Bounded Knapsack Anchoring in Round 1 Seller Openings",
                "tab:m1_knapsack",
            ),
        )

    m3 = _read_csv(s2a_path / "diagnostics_m3_fairness.csv")
    if m3:
        _write_table(
            "table_m3_fairness.tex",
            _booktabs(
                ["Model", "Info", "N", "Over-Budget Rate", "Mean Excess", "Walk-Away Rate", "Deals", "$\\alpha_P$", "$s_b^{\\mathrm{net}}$"],
                [
                    [
                        _esc(_short_model(r["model_pair"])), _esc(r["info_level"]), r["n_runs"],
                        _num(r["seller_over_budget_rate"]), _num(r["mean_over_budget_excess"], 1),
                        _num(r["walk_away_rate"]), r["n_deals"],
                        _num(r["alpha_p_mean"], 4), _num(r["net_buyer_share_mean"], 4),
                    ]
                    for r in m3
                ],
                "llrrrrrrr",
                "M3 Visible Surplus Inequity and Walk-Away Diagnostics in impasse",
                "tab:m3_fairness",
            ),
        )

    rs = _read_csv(r_path / "reasoning_slice_comparison.csv")
    if rs:
        _write_table(
            "table_reasoning_slice.tex",
            _booktabs(
                ["Arm", "N", "Deal Rate", "FA Rate", "wide Deal", "impasse Deal", "cond Deal", "net Deal", "M2 $p$"],
                [
                    [
                        _esc(r["arm"]), r["n_valid"], _num(r["overall_deal_rate"]), _num(r["failed_accept_rate"]),
                        _num(r["wide_deal_rate"]), _num(r["impasse_deal_rate"]),
                        _num(r["cond_deal_rate"]), _num(r["net_deal_rate"]), _pval(r["m2_cond_vs_net_p"]),
                    ]
                    for r in rs
                ],
                "lrrrrrrrr",
                "Reasoning-Mode Ablation and Frontier Slice Comparison",
                "tab:reasoning_slice",
            ),
        )

    # Generate metrics_macros.tex
    macros: list[tuple[str, str]] = []
    tot_audit = next((r for r in audit if r["stage"] == "TOTAL"), None)
    if tot_audit:
        macros.extend([
            ("TotalRuns", tot_audit["total_runs"]),
            ("ValidRuns", tot_audit["valid_runs"]),
            ("ErrorRuns", tot_audit["engineering_error_runs"]),
            ("ReplayVerifiedRuns", tot_audit["replay_verified_runs"]),
            ("RZeroRuns", tot_audit["r0_infeasible_runs"]),
            ("RZeroDeals", tot_audit["r0_agreements"]),
        ])
    model_prefix = {
        "Qwen3.8-flash": "Qwen",
        "claude-haiku-5-5": "Claude",
        "deepseek-flash": "Deepseek",
        "gpt-5.4-nano": "GptNano",
    }
    for r in lb:
        m = _short_model(r["model_pair"])
        if m in model_prefix:
            p = model_prefix[m]
            macros.append((f"{p}DealRate", _num(r["feasible_deal_rate"])))
            macros.append((f"{p}MeanGft", _num(r["gft_mean"], 1)))
    gp = next((r for r in g3 if r["model_pair"] == "STAGE2A_GRAND_POOLED"), None)
    if gp:
        macros.extend([
            ("GThreeCondDealRate", _num(gp["cond_deal_rate"])),
            ("GThreeNetDealRate", _num(gp["net_deal_rate"])),
            ("GThreeDealFisherP", _pval(gp["deal_fisher_p"])),
        ])
    a_deal_b = next((r for r in anova if r["metric"] == "deal_indicator" and r["term"] == "buyer_model"), None)
    if a_deal_b:
        macros.extend([
            ("CrossplayBuyerDealF", _num(a_deal_b["f_stat"])),
            ("CrossplayBuyerDealP", _pval(a_deal_b["p_value"])),
            ("CrossplayBuyerDealEta", _num(a_deal_b["partial_eta_sq"], 4)),
        ])
    for r in rs:
        if r["arm"] == "Qwen3.8-flash (thinking=true)":
            macros.extend([
                ("QwenThinkDealRate", _num(r["overall_deal_rate"])),
                ("QwenThinkFaRate", _num(r["failed_accept_rate"])),
                ("QwenThinkVsBaseP", _pval(r["vs_baseline_deal_p"])),
            ])

    macro_lines = ["% Auto-generated by research/exp_framework/export_latex.py — do not edit manually"]
    for name, val in macros:
        macro_lines.append(f"\\newcommand{{\\{name}}}{{{val}}}")
    macros_path = out / "metrics_macros.tex"
    macros_path.write_text("\n".join(macro_lines) + "\n", encoding="utf-8")

    return {"tables_written": written_tables, "macros_path": str(macros_path), "macro_count": len(macros)}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Export research CSVs to LaTeX booktabs tables and macros")
    parser.add_argument("--out", default="research/reports/stage2_final/latex", help="Output directory inside research/")
    parser.add_argument("--final-dir", default="research/reports/stage2_final", help="Stage 2 final report directory")
    parser.add_argument("--stage2a-dir", default="research/reports/stage2_selfplay_full", help="Stage 2A report directory")
    parser.add_argument("--reasoning-dir", default="research/reports/stage2_reasoning", help="Reasoning slice report directory")
    args = parser.parse_args(argv)
    print(json.dumps(export_latex_artifacts(args.out, final_dir=args.final_dir, stage2a_dir=args.stage2a_dir, reasoning_dir=args.reasoning_dir), indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
