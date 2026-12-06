# Experiment Statistical & Methodological Audit Report

- **Data Source**: `research/runs/stage2_crossplay_v2.db`
- **Deterministic Replay Seal**: `1440 / 1440` (0 divergences)
- **Identity Self-Check (run-level mean)**: `max |NPB - (0.5 - buyer_share)| = 0.00e+00` (all passed: `True`)

## 1. Five Methodological Audit Guardrails

| Guardrail | Value | Notes |
|---|---|---|
| Total / Valid Runs | 1447 / 1440 | Engineering failures (`ERROR`) isolated: 7 |
| Structurally Feasible Subset | 349 / 1440 | Behavioral agreement rate excluding R0 infeasible cells |
| R0 Structurally Infeasible Group | 0 / 0 | `impasse x single_only`, theoretically no-deal |
| Sample Sufficiency Flag | `n < 10` or Wilson width `> 0.3` flagged as directional | See `cell_summary.csv` |

## 2. Summary by Model Pair (Feasible Subset vs. R0 Infeasible Group)

| Model Pair | Feasible N | Feasible Deal Rate | Mean Feasible GFT | Bundle Freq | Trap Rate | R0 N | R0 Deals |
|---|---|---|---|---|---|---|---|
| Qwen3.8-flash vs claude-haiku-5-5 | 120 | 0.533 | 338.8 | 0.922 | NA | 0 | 0 |
| Qwen3.8-flash vs deepseek-flash | 120 | 0.150 | 375.6 | 1.000 | NA | 0 | 0 |
| Qwen3.8-flash vs gpt-5.4-nano | 120 | 0.067 | 355.0 | 1.000 | NA | 0 | 0 |
| claude-haiku-5-5 vs Qwen3.8-flash | 120 | 0.358 | 353.0 | 0.953 | NA | 0 | 0 |
| claude-haiku-5-5 vs deepseek-flash | 120 | 0.283 | 329.4 | 1.000 | NA | 0 | 0 |
| claude-haiku-5-5 vs gpt-5.4-nano | 120 | 0.042 | 312.0 | 1.000 | NA | 0 | 0 |
| deepseek-flash vs Qwen3.8-flash | 120 | 0.483 | 362.4 | 1.000 | NA | 0 | 0 |
| deepseek-flash vs claude-haiku-5-5 | 120 | 0.483 | 345.5 | 0.966 | NA | 0 | 0 |
| deepseek-flash vs gpt-5.4-nano | 120 | 0.042 | 368.0 | 1.000 | NA | 0 | 0 |
| gpt-5.4-nano vs Qwen3.8-flash | 120 | 0.175 | 351.4 | 1.000 | NA | 0 | 0 |
| gpt-5.4-nano vs claude-haiku-5-5 | 120 | 0.242 | 332.4 | 1.000 | NA | 0 | 0 |
| gpt-5.4-nano vs deepseek-flash | 120 | 0.050 | 340.0 | 1.000 | NA | 0 | 0 |

## 3. Output Artifacts
- `cell_summary.csv`: Per-cell deal rates, 95% Wilson CIs, GFT/NPB means, and Bootstrap CIs
- `efficiency_decomposition.csv`: G2 two-term efficiency decomposition (structural loss vs. within-feature loss)
- `g3_paired_comparison.csv`: G3 paired contract-arm comparison (Fisher exact / MWU + Holm-Bonferroni correction)
- `audit_summary.csv`: Summary metrics for the five audit guardrails
- `figures/`: No PNG figures rendered (matplotlib unavailable or disabled)
