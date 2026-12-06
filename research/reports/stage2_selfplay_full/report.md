# Experiment Statistical & Methodological Audit Report

- **Data Source**: `research/runs/stage2_main_v2.db`
- **Deterministic Replay Seal**: `4320 / 4320` (0 divergences)
- **Identity Self-Check (run-level mean)**: `max |NPB - (0.5 - buyer_share)| = 0.00e+00` (all passed: `True`)

## 1. Five Methodological Audit Guardrails

| Guardrail | Value | Notes |
|---|---|---|
| Total / Valid Runs | 4351 / 4320 | Engineering failures (`ERROR`) isolated: 31 |
| Structurally Feasible Subset | 1403 / 3840 | Behavioral agreement rate excluding R0 infeasible cells |
| R0 Structurally Infeasible Group | 0 / 480 | `impasse x single_only`, theoretically no-deal |
| Sample Sufficiency Flag | `n < 10` or Wilson width `> 0.3` flagged as directional | See `cell_summary.csv` |

## 2. Summary by Model Pair (Feasible Subset vs. R0 Infeasible Group)

| Model Pair | Feasible N | Feasible Deal Rate | Mean Feasible GFT | Bundle Freq | Trap Rate | R0 N | R0 Deals |
|---|---|---|---|---|---|---|---|
| Qwen3.8-flash vs Qwen3.8-flash | 960 | 0.568 | 319.7 | 0.354 | 0.030 | 120 | 0 |
| claude-haiku-5-5 vs claude-haiku-5-5 | 960 | 0.440 | 306.2 | 0.209 | 0.013 | 120 | 0 |
| deepseek-flash vs deepseek-flash | 960 | 0.369 | 317.9 | 0.277 | 0.033 | 120 | 0 |
| gpt-5.4-nano vs gpt-5.4-nano | 960 | 0.085 | 313.7 | 0.329 | 0.043 | 120 | 0 |

## 3. Output Artifacts
- `cell_summary.csv`: Per-cell deal rates, 95% Wilson CIs, GFT/NPB means, and Bootstrap CIs
- `efficiency_decomposition.csv`: G2 two-term efficiency decomposition (structural loss vs. within-feature loss)
- `g3_paired_comparison.csv`: G3 paired contract-arm comparison (Fisher exact / MWU + Holm-Bonferroni correction)
- `audit_summary.csv`: Summary metrics for the five audit guardrails
- `figures/`: 108 PNG figures rendered (split by model and ZOPA when groups > 18)
