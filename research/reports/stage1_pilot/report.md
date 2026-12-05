# Experiment Statistical & Methodological Audit Report

- **Data Source**: `research/runs/stage1_pilot.db`
- **Deterministic Replay Seal**: `80 / 80` (0 divergences)
- **Identity Self-Check (run-level mean)**: `max |NPB - (0.5 - buyer_share)| = 0.00e+00` (all passed: `True`)

## 1. Five Methodological Audit Guardrails

| Guardrail | Value | Notes |
|---|---|---|
| Total / Valid Runs | 80 / 80 | Engineering failures (`ERROR`) isolated: 0 |
| Structurally Feasible Subset | 21 / 80 | Behavioral agreement rate excluding R0 infeasible cells |
| R0 Structurally Infeasible Group | 0 / 0 | `impasse x single_only`, theoretically no-deal |
| Sample Sufficiency Flag | `n < 10` or Wilson width `> 0.3` flagged as directional | See `cell_summary.csv` |

## 2. Summary by Model Pair (Feasible Subset vs. R0 Infeasible Group)

| Model Pair | Feasible N | Feasible Deal Rate | Mean Feasible GFT | Bundle Freq | Trap Rate | R0 N | R0 Deals |
|---|---|---|---|---|---|---|---|
| deepseek-chat vs deepseek-chat | 80 | 0.263 | 349.5 | 0.714 | 0.000 | 0 | 0 |

## 3. Output Artifacts
- `cell_summary.csv`: Per-cell deal rates, 95% Wilson CIs, GFT/NPB means, and Bootstrap CIs
- `efficiency_decomposition.csv`: G2 two-term efficiency decomposition (structural loss vs. within-feature loss)
- `g3_paired_comparison.csv`: G3 paired contract-arm comparison (Fisher exact / MWU + Holm-Bonferroni correction)
- `audit_summary.csv`: Summary metrics for the five audit guardrails
- `figures/`: 14 PNG figures rendered (split by model and ZOPA when groups > 18)
