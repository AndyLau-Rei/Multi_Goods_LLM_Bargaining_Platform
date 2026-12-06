# Experiment Statistical & Methodological Audit Report

- **Data Source**: `research/runs/stage2_main_v2.db`
- **Deterministic Replay Seal**: `2160 / 2160` (0 divergences)
- **Identity Self-Check (run-level mean)**: `max |NPB - (0.5 - buyer_share)| = 0.00e+00` (all passed: `True`)

## 1. Five Methodological Audit Guardrails

| Guardrail | Value | Notes |
|---|---|---|
| Total / Valid Runs | 2191 / 2160 | Engineering failures (`ERROR`) isolated: 31 |
| Structurally Feasible Subset | 641 / 1920 | Behavioral agreement rate excluding R0 infeasible cells |
| R0 Structurally Infeasible Group | 0 / 240 | `impasse x single_only`, theoretically no-deal |
| Sample Sufficiency Flag | `n < 10` or Wilson width `> 0.3` flagged as directional | See `cell_summary.csv` |

## 2. Summary by Model Pair (Feasible Subset vs. R0 Infeasible Group)

| Model Pair | Feasible N | Feasible Deal Rate | Mean Feasible GFT | Bundle Freq | Trap Rate | R0 N | R0 Deals |
|---|---|---|---|---|---|---|---|
| Qwen3.8-flash vs Qwen3.8-flash | 480 | 0.529 | 319.1 | 0.343 | 0.043 | 60 | 0 |
| claude-haiku-5-5 vs claude-haiku-5-5 | 480 | 0.356 | 310.6 | 0.211 | 0.023 | 60 | 0 |
| deepseek-flash vs deepseek-flash | 480 | 0.365 | 318.3 | 0.280 | 0.027 | 60 | 0 |
| gpt-5.4-nano vs gpt-5.4-nano | 480 | 0.085 | 315.6 | 0.366 | 0.000 | 60 | 0 |

## 3. Output Artifacts
- `cell_summary.csv`: Per-cell deal rates, 95% Wilson CIs, GFT/NPB means, and Bootstrap CIs
- `efficiency_decomposition.csv`: G2 two-term efficiency decomposition (structural loss vs. within-feature loss)
- `g3_paired_comparison.csv`: G3 paired contract-arm comparison (Fisher exact / MWU + Holm-Bonferroni correction)
- `audit_summary.csv`: Summary metrics for the five audit guardrails
- `figures/`: No PNG figures rendered (matplotlib unavailable or disabled)
