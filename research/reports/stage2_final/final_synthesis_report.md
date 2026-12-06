# Milestone 4 Final Synthesis Report: Theory-Anchored Multi-Goods LLM Bargaining

- **Study-Wide Run Volume**: `5986` total runs (`5948` valid behavioral/baseline runs, `38` isolated `ERROR` runs)
- **Deterministic Replay Seal**: `5948 / 5948` (`0` divergences)
- **Identity Self-Check**: `max |NPB - (0.5 - buyer_share)| = 0.00e+00`
- **R0 Structural Infeasibility Seal**: `0 / 492` agreements across all stages

## 1. Study-Wide Audit & Reproducibility Seal

| Stage | Total Runs | Valid Runs | Isolated Errors | R0 Runs (Deals) | Feasible Runs | Feasible Deals (Rate) | Replay Seal |
|---|---|---|---|---|---|---|---|
| stage0_baselines | 108 | 108 | 0 | 12 (0) | 96 | 84 (0.875) | 108/108 |
| stage1_pilot | 80 | 80 | 0 | 0 (0) | 80 | 15 (0.188) | 80/80 |
| stage2a_selfplay | 4351 | 4320 | 31 | 480 (0) | 3840 | 1403 (0.365) | 4320/4320 |
| stage2b_crossplay | 1447 | 1440 | 7 | 0 (0) | 1440 | 349 (0.242) | 1440/1440 |
| TOTAL | 5986 | 5948 | 38 | 492 (0) | 5456 | 1851 (0.339) | 5948/5948 |

## 2. Hypothesis Verdict Matrix

| Hypothesis | Scope | Key Metric Summary | Statistical Evidence | Verdict |
|---|---|---|---|---|
| H-G2 | Stage 0 + Stage 2A (wide_zopa vs. impasse) | Impasse GFT 340.8-378.5 (0.0 structural loss); wide_zopa GFT 293.2-353.3 (3.9-26.7 structural loss) | 3/4 LLMs show higher deal rate in impasse than wide_zopa (Holm p <= 0.0032); R1 max-qty (5,5) opening trap | Supported (with R1 max-qty confound) |
| H-G3 | Stage 2A (N=2,880) + Stage 2B (N=960) | Stage 2A pooled deal rate: 0.211 (cond) vs 0.277 (net); Stage 2B: 0.227 vs 0.256 | Stage 2A pooled Fisher p=0.00004 (failed accepts 767 vs 775, p=0.7937) | Payoff-equivalence falsified in Stage 2A |
| H-Info | Stage 2A (3 ZOPAs x 3 Info levels) | In trap, symmetric/semi info raises deal rates up to 0.938 vs 0.212 (asymmetric) for Qwen3.8-flash | 3/4 LLMs show Holm p < 1e-4 for sym vs. asym deal rate in trap; mixed/non-monotonic in impasse | Supported in trap; non-monotonic in impasse |
| H-Rubinstein | Stage 2A (48 feasible cells) | Raw NPB stays negative (-0.070 to -0.118) due to budget truncation on (3,5); tau=0.44-0.72 | 3/4 LLMs null on NPB/tau (Holm p=1.0); deepseek-flash tau drops 0.718->0.598 (Holm p=0.0203) | Not supported (null / model-specific) |
| R0 | All stages (N=492 R0 runs) | 0 / 492 agreements across all stages; Stage 2A exits: 302 WALK_AWAY, 163 FAILED_ACCEPT | 100% protocol compliance on zero false agreements; rational WALK_AWAY varies sharply by model | Verified (100% guardrail integrity) |
| H-CrossProvider | Stage 2B + matched Stage 2A (N=1,920; 446 deals) | Buyer identity drives deal rate (0.046-0.356) & buyer share (0.631-0.681); strong role-reversal gaps | Buyer ANOVA: deal F=72.41 (p=2.41e-44), share F=9.92 (p=2.44e-06); tau Seller F=11.83, Buyer F=16.09 | Strongly supported (buyer-dominated) |

## 3. Table 1: Stage 0 Baselines vs. Stage 2A Self-Play Leaderboard (Feasible Subset)

| Stage | Model Pair | Feasible N | Deals | Deal Rate (95% CI) | GFT | Global Eff | Struct Loss | Within Loss | Bundle Freq | Trap Rate | Failed Accept Rate |
|---|---|---|---|---|---|---|---|---|---|---|---|
| stage0_baseline | bundle_aware_conceder vs bundle_aware_conceder | 48 | 48 | 1.000 [0.926, 1.000] | 336.7 | 0.991 | 0.0 | 3.3 | 0.500 | 0.000 | 0.000 |
| stage0_baseline | single_item_conceder vs single_item_conceder | 48 | 36 | 0.750 [0.612, 0.851] | 300.0 | 0.930 | 26.7 | 0.0 | 0.000 | 0.000 | 0.000 |
| stage2a_selfplay | Qwen3.8-flash vs Qwen3.8-flash | 960 | 545 | 0.568 [0.536, 0.599] | 319.7 | 0.976 | 1.6 | 7.6 | 0.354 | 0.030 | 0.259 |
| stage2a_selfplay | claude-haiku-5-5 vs claude-haiku-5-5 | 960 | 422 | 0.440 [0.408, 0.471] | 306.2 | 0.973 | 0.4 | 9.9 | 0.209 | 0.013 | 0.400 |
| stage2a_selfplay | deepseek-flash vs deepseek-flash | 960 | 354 | 0.369 [0.339, 0.400] | 317.9 | 0.991 | 0.2 | 3.2 | 0.277 | 0.033 | 0.374 |
| stage2a_selfplay | gpt-5.4-nano vs gpt-5.4-nano | 960 | 82 | 0.085 [0.069, 0.105] | 313.7 | 0.966 | 1.0 | 11.7 | 0.329 | 0.043 | 0.804 |

## 4. Table 3: G3 Contract-Level Payoff Equivalence (cond_discount vs. net_bundle)

| Stage | Model Pair | cond N | net N | cond Deal | net Deal | Deal Fisher p | cond FA | net FA | FA Fisher p | cond GFT | net GFT |
|---|---|---|---|---|---|---|---|---|---|---|---|
| stage0_baseline | bundle_aware_conceder | 18 | 18 | 1.000 | 1.000 | 1.0000 | 0 | 0 | 1.0000 | 348.9 | 348.9 |
| stage2a_selfplay | Qwen3.8-flash vs Qwen3.8-flash | 360 | 360 | 0.403 | 0.492 | 0.0201 | 131 | 108 | 0.0816 | 326.8 | 338.8 |
| stage2a_selfplay | claude-haiku-5-5 vs claude-haiku-5-5 | 360 | 360 | 0.256 | 0.344 | 0.0116 | 181 | 179 | 0.9406 | 313.3 | 311.3 |
| stage2a_selfplay | deepseek-flash vs deepseek-flash | 360 | 360 | 0.164 | 0.217 | 0.0872 | 169 | 174 | 0.7654 | 347.8 | 344.9 |
| stage2a_selfplay | gpt-5.4-nano vs gpt-5.4-nano | 360 | 360 | 0.022 | 0.056 | 0.0322 | 286 | 314 | 0.0192 | 340.0 | 340.0 |
| stage2a_selfplay | STAGE2A_GRAND_POOLED | 1440 | 1440 | 0.211 | 0.277 | 0.0000 | 767 | 775 | 0.7937 | 327.1 | 331.5 |
| stage2b_crossplay | STAGE2B_CROSSPLAY_POOLED | 480 | 480 | 0.227 | 0.256 | 0.3270 | 270 | 260 | 0.5592 | 338.7 | 352.2 |

## 5. Output Artifacts
- `master_audit_summary.csv`, `hypothesis_verdict_matrix.csv`
- `table1_stage0_vs_stage2a_leaderboard.csv`, `table2_g2_efficiency_synthesis.csv`, `table3_g3_payoff_equivalence_synthesis.csv`
- `table4_info_rubinstein_r0_summary.csv`, `table5_crossplay_anova_summary.csv`, `table5b_crossplay_role_attribution.csv`, `table6_prop33_truncation_verification.csv`
- `manuscript_results_draft.md`
- `figures/`: No PNG figures rendered (matplotlib unavailable: No module named 'matplotlib')
