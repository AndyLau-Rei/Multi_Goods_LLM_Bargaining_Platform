"""Patch 2: Reasoning-mode (enable_thinking=true) vs. baseline comparison report."""

from __future__ import annotations

import argparse
import csv
import json
import sqlite3
from contextlib import closing
from pathlib import Path
from typing import Any

import numpy as np

from .analysis import fisher_exact_two_sided, load_experiment_records
from .batch_runner import verify_db_replays
from .stage2_crossplay_report import _load_run_outcome_details


def _write_csv(path: Path, rows: list[dict[str, Any]]) -> None:
    if not rows:
        path.write_text("", encoding="utf-8")
        return
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)


def _fmt(val: float | None, digits: int = 3) -> str:
    return "NA" if val is None else f"{val:.{digits}f}"


def _thinking_flags(db_path: str | Path) -> dict[str, Any]:
    flags: dict[str, Any] = {}
    with closing(sqlite3.connect(db_path)) as conn:
        for run_id, mc_json in conn.execute("SELECT run_id, model_config_json FROM runs").fetchall():
            mc = json.loads(mc_json) if mc_json else {}
            gp = (mc.get("experiment_meta") or {}).get("generation_params") or {}
            flags[run_id] = gp.get("enable_thinking")
    return flags


def generate_reasoning_report(
    slice_db_path: str | Path,
    baseline_db_path: str | Path,
    out_dir: str | Path,
    *,
    baseline_model: str = "Qwen3.8-flash",
    report_name: str = "reasoning_slice_report.md",
) -> dict[str, Any]:
    """Compare enable_thinking=true / frontier slice against matched Stage 2A baseline."""
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)

    sl_replay = verify_db_replays(slice_db_path)
    bl_replay = verify_db_replays(baseline_db_path)
    sl_details = _load_run_outcome_details(slice_db_path)
    bl_details = _load_run_outcome_details(baseline_db_path)
    sl_flags = _thinking_flags(slice_db_path)

    sl_valid = [r for r in load_experiment_records(slice_db_path) if not r["is_error"]]
    slice_cells = {(r["zopa"], r["info_level"], r["contract_arm"], r["max_rounds"]) for r in sl_valid}
    bl_valid = [
        r for r in load_experiment_records(baseline_db_path)
        if not r["is_error"]
        and r["seller_model"] == baseline_model
        and r["buyer_model"] == baseline_model
        and (r["zopa"], r["info_level"], r["contract_arm"], r["max_rounds"]) in slice_cells
    ]

    arms: dict[str, list[dict[str, Any]]] = {f"{baseline_model} (thinking=false)": []}
    for r in bl_valid:
        rr = dict(r)
        rr["outcome_category"] = bl_details.get(r["run_id"], {}).get("outcome_category", r["outcome_status"])
        arms[f"{baseline_model} (thinking=false)"].append(rr)
    for r in sl_valid:
        rr = dict(r)
        rr["outcome_category"] = sl_details.get(r["run_id"], {}).get("outcome_category", r["outcome_status"])
        flag = sl_flags.get(r["run_id"])
        label = f"{r['seller_model']} (thinking={str(flag).lower() if flag is not None else 'na'})"
        arms.setdefault(label, []).append(rr)

    base_runs = arms[f"{baseline_model} (thinking=false)"]
    base_deals = sum(r["outcome_status"] == "AGREEMENT" for r in base_runs)
    base_fa = sum(r["outcome_category"] == "FAILED_ACCEPT" for r in base_runs)

    rows: list[dict[str, Any]] = []
    for arm_name, runs in arms.items():
        n = len(runs)
        deals = [r for r in runs if r["outcome_status"] == "AGREEMENT"]
        fa = sum(r["outcome_category"] == "FAILED_ACCEPT" for r in runs)

        def _rate_and_gft(sub: list[dict[str, Any]]) -> tuple[float | None, float | None, int, int]:
            if not sub:
                return None, None, 0, 0
            d = [r for r in sub if r["outcome_status"] == "AGREEMENT"]
            gfts = [r["gft_realized"] for r in d if r["gft_realized"] is not None]
            return len(d) / len(sub), (float(np.mean(gfts)) if gfts else None), len(d), len(sub)

        w_r, w_gft, wd, wn = _rate_and_gft([r for r in runs if r["zopa"] == "wide_zopa"])
        i_r, i_gft, id_, in_ = _rate_and_gft([r for r in runs if r["zopa"] == "impasse"])
        c_runs = [r for r in runs if r["contract_arm"] == "cond_discount"]
        n_runs = [r for r in runs if r["contract_arm"] == "net_bundle"]
        c_r, _, cd, cn = _rate_and_gft(c_runs)
        n_r, _, nd, nn = _rate_and_gft(n_runs)
        c_fa = sum(r["outcome_category"] == "FAILED_ACCEPT" for r in c_runs)
        n_fa = sum(r["outcome_category"] == "FAILED_ACCEPT" for r in n_runs)
        sym_r, _, sd, sn = _rate_and_gft([r for r in runs if r["zopa"] == "impasse" and r["info_level"] == "symmetric"])
        asym_r, _, ad, an = _rate_and_gft([r for r in runs if r["zopa"] == "impasse" and r["info_level"] == "asymmetric"])

        rows.append({
            "arm": arm_name,
            "n_valid": n,
            "overall_deal_rate": len(deals) / n if n else None,
            "failed_accept_rate": fa / n if n else None,
            "wide_deal_rate": w_r,
            "impasse_deal_rate": i_r,
            "m1_wide_vs_impasse_p": fisher_exact_two_sided(wd, wn - wd, id_, in_ - id_) if (wn and in_) else None,
            "wide_gft_mean": w_gft,
            "impasse_gft_mean": i_gft,
            "cond_deal_rate": c_r,
            "net_deal_rate": n_r,
            "m2_cond_vs_net_p": fisher_exact_two_sided(cd, cn - cd, nd, nn - nd) if (cn and nn) else None,
            "cond_fa_rate": c_fa / cn if cn else None,
            "net_fa_rate": n_fa / nn if nn else None,
            "imp_sym_deal_rate": sym_r,
            "imp_asym_deal_rate": asym_r,
            "m3_sym_vs_asym_p": fisher_exact_two_sided(sd, sn - sd, ad, an - ad) if (sn and an) else None,
            "vs_baseline_deal_p": fisher_exact_two_sided(len(deals), n - len(deals), base_deals, len(base_runs) - base_deals) if (n and base_runs) else None,
            "vs_baseline_fa_p": fisher_exact_two_sided(fa, n - fa, base_fa, len(base_runs) - base_fa) if (n and base_runs) else None,
        })

    _write_csv(out / "reasoning_slice_comparison.csv", rows)
    lines = [
        "# Reasoning-Mode & Frontier Diagnostic Slice Report",
        "",
        f"- **Slice DB**: `{slice_db_path}` (`{sl_replay['replay_verified_runs']}/{sl_replay['total_valid_runs']}` replay verified)",
        f"- **Matched Baseline DB**: `{baseline_db_path}` (`{bl_replay['replay_verified_runs']}/{bl_replay['total_valid_runs']}` replay verified)",
        "",
        "| Arm | N | Deal Rate | FA Rate | wide Deal | impasse Deal | M1 p | cond Deal | net Deal | M2 p | sym (imp) | asym (imp) | M3 p | vs Base Deal p |",
        "|---|---|---|---|---|---|---|---|---|---|---|---|---|---|",
    ]
    for r in rows:
        lines.append(
            f"| {r['arm']} | {r['n_valid']} | {_fmt(r['overall_deal_rate'])} | {_fmt(r['failed_accept_rate'])} | {_fmt(r['wide_deal_rate'])} | {_fmt(r['impasse_deal_rate'])} | {_fmt(r['m1_wide_vs_impasse_p'], 4)} | {_fmt(r['cond_deal_rate'])} | {_fmt(r['net_deal_rate'])} | {_fmt(r['m2_cond_vs_net_p'], 4)} | {_fmt(r['imp_sym_deal_rate'])} | {_fmt(r['imp_asym_deal_rate'])} | {_fmt(r['m3_sym_vs_asym_p'], 4)} | {_fmt(r['vs_baseline_deal_p'], 4)} |"
        )
    (out / report_name).write_text("\n".join(lines) + "\n", encoding="utf-8")
    return {"arms": len(rows), "slice_valid_runs": len(sl_valid), "baseline_matched_runs": len(bl_valid), "report_path": str(out / report_name)}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Compare reasoning-mode diagnostic slice against Stage 2A baseline")
    parser.add_argument("--slice-db", required=True, help="Path to reasoning slice SQLite DB")
    parser.add_argument("--baseline-db", default="research/runs/stage2_main_v2.db", help="Path to Stage 2A baseline SQLite DB")
    parser.add_argument("--out", required=True, help="Output directory")
    parser.add_argument("--baseline-model", default="Qwen3.8-flash", help="Baseline model alias")
    args = parser.parse_args(argv)
    print(json.dumps(generate_reasoning_report(args.slice_db, args.baseline_db, args.out, baseline_model=args.baseline_model), indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
