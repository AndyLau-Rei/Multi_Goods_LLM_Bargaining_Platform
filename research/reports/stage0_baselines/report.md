# Experiment Statistical & Methodological Audit Report

- **Data Source**: `research/runs/stage0_baselines.db`
- **Deterministic Replay Seal**: `108 / 108` (0 divergences)
- **Identity Self-Check (run-level mean)**: `max |NPB - (0.5 - buyer_share)| = 0.00e+00` (all passed: `True`)

## 1. Five Methodological Audit Guardrails

| Guardrail | Value | Notes |
|---|---|---|
| Total / Valid Runs | 108 / 108 | Engineering failures (`ERROR`) isolated: 0 |
| Structurally Feasible Subset | 84 / 96 | Behavioral agreement rate excluding R0 infeasible cells |
| R0 Structurally Infeasible Group | 0 / 12 | `impasse x single_only`, theoretically no-deal |
| Sample Sufficiency Flag | `n < 10` or Wilson width `> 0.3` flagged as directional | See `cell_summary.csv` |

## 2. Summary by Model Pair (Feasible Subset vs. R0 Infeasible Group)

| Model Pair | Feasible N | Feasible Deal Rate | Mean Feasible GFT | Bundle Freq | Trap Rate | R0 N | R0 Deals |
|---|---|---|---|---|---|---|---|
| bundle_aware_conceder vs bundle_aware_conceder | 48 | 1.000 | 336.7 | 0.500 | 0.000 | 6 | 0 |
| single_item_conceder vs single_item_conceder | 48 | 0.750 | 300.0 | 0.000 | 0.000 | 6 | 0 |

## 3. Output Artifacts
- `cell_summary.csv`: Per-cell deal rates, 95% Wilson CIs, GFT/NPB means, and Bootstrap CIs
- `efficiency_decomposition.csv`: G2 two-term efficiency decomposition (structural loss vs. within-feature loss)
- `g3_paired_comparison.csv`: G3 paired contract-arm comparison (Fisher exact / MWU + Holm-Bonferroni correction)
- `audit_summary.csv`: Summary metrics for the five audit guardrails
- `figures/`: 53 PNG figures rendered (split by model and ZOPA when groups > 18)
