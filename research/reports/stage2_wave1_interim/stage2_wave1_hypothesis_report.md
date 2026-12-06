# Stage 2A Confirmatory Hypothesis Testing Report

- **Data Source**: `research/runs/stage2_main_v2.db`
- **Deterministic Replay Seal**: `2160 / 2160` (0 divergences)
- **Identity Self-Check**: `max |NPB - (0.5 - buyer_share)| = 0.00e+00`
- **Engineering Failures Isolated**: `31` `ERROR` runs excluded from behavioral denominators

## 1. H-G2: Structural Creation vs. Allocation (wide_zopa vs. impasse)

| Model Pair | wide_zopa Deal Rate | impasse Deal Rate | Fisher p | Holm p | wide_zopa GFT | impasse GFT | MWU p | wide_zopa Struct Loss | impasse Struct Loss |
|---|---|---|---|---|---|---|---|---|---|
| Qwen3.8-flash vs Qwen3.8-flash | 0.183 | 0.517 | 0.0000 | 0.0000 | 320.0 | 372.6 | 0.0000 | 7.3 | 0.0 |
| claude-haiku-5-5 vs claude-haiku-5-5 | 0.067 | 0.217 | 0.0014 | 0.0027 | 312.5 | 367.7 | 0.0003 | 0.0 | 0.0 |
| deepseek-flash vs deepseek-flash | 0.050 | 0.342 | 0.0000 | 0.0000 | 306.7 | 378.0 | 0.0000 | 0.0 | 0.0 |
| gpt-5.4-nano vs gpt-5.4-nano | 0.017 | 0.117 | 0.0031 | 0.0031 | 340.0 | 340.0 | 1.0000 | 40.0 | 0.0 |

## 2. H-G3: Contract Payoff-Equivalence Pooled Summary (cond_discount vs. net_bundle)

| Model Pair | cond Deal Rate | net Deal Rate | Deal Fisher p | cond Bundle Freq | net Bundle Freq | Bundle Fisher p | cond GFT | net GFT | MWU p |
|---|---|---|---|---|---|---|---|---|---|
| Qwen3.8-flash vs Qwen3.8-flash | 0.378 | 0.411 | 0.5898 | 0.559 | 0.662 | 0.2304 | 328.5 | 339.2 | 0.1389 |
| claude-haiku-5-5 vs claude-haiku-5-5 | 0.122 | 0.278 | 0.0003 | 0.591 | 0.460 | 0.4432 | 331.8 | 322.4 | 0.3821 |
| deepseek-flash vs deepseek-flash | 0.144 | 0.233 | 0.0429 | 0.692 | 0.738 | 0.7830 | 348.5 | 346.2 | 0.7843 |
| gpt-5.4-nano vs gpt-5.4-nano | 0.028 | 0.061 | 0.1998 | 1.000 | 0.909 | 1.0000 | 316.0 | 350.9 | 0.1345 |

## 3. H-Info: Information Friction Gradient (symmetric vs. semi_symmetric vs. asymmetric)

| Model Pair | ZOPA | sym Deal | semi Deal | asym Deal | Rounds KW p | Holm sym vs. asym p |
|---|---|---|---|---|---|---|
| Qwen3.8-flash vs Qwen3.8-flash | impasse | 0.400 | 0.275 | 0.875 | 0.1175 | 0.0002 |
| Qwen3.8-flash vs Qwen3.8-flash | trap | 0.900 | 0.425 | 0.125 | 0.0000 | 0.0000 |
| Qwen3.8-flash vs Qwen3.8-flash | wide_zopa | 0.450 | 0.050 | 0.050 | 0.0514 | 0.0005 |
| claude-haiku-5-5 vs claude-haiku-5-5 | impasse | 0.200 | 0.175 | 0.275 | 0.0161 | 1.0000 |
| claude-haiku-5-5 vs claude-haiku-5-5 | trap | 0.350 | 0.325 | 0.275 | 0.1339 | 1.0000 |
| claude-haiku-5-5 vs claude-haiku-5-5 | wide_zopa | 0.050 | 0.025 | 0.125 | 0.0034 | 1.0000 |
| deepseek-flash vs deepseek-flash | impasse | 0.225 | 0.325 | 0.475 | 0.8988 | 0.2718 |
| deepseek-flash vs deepseek-flash | trap | 0.325 | 0.175 | 0.025 | 0.5156 | 0.0060 |
| deepseek-flash vs deepseek-flash | wide_zopa | 0.075 | 0.075 | 0.000 | 0.0502 | 1.0000 |
| gpt-5.4-nano vs gpt-5.4-nano | impasse | 0.225 | 0.050 | 0.075 | 0.3864 | 0.8042 |
| gpt-5.4-nano vs gpt-5.4-nano | trap | 0.000 | 0.000 | 0.000 | 0.1477 | 1.0000 |
| gpt-5.4-nano vs gpt-5.4-nano | wide_zopa | 0.000 | 0.050 | 0.000 | 0.1560 | 1.0000 |

## 4. H-Rubinstein: Finite-Horizon First-Mover Effect (max_rounds = 8 vs. 16)

| Model Pair | 8r Deal Rate | 16r Deal Rate | 8r NPB | 16r NPB | NPB Holm p | 8r tau | 16r tau | tau Holm p |
|---|---|---|---|---|---|---|---|---|
| Qwen3.8-flash vs Qwen3.8-flash | 0.508 | 0.550 | -0.1090 | -0.1161 | 1.0000 | 0.5870 | 0.5342 | 0.6131 |
| claude-haiku-5-5 vs claude-haiku-5-5 | 0.338 | 0.375 | -0.0542 | -0.0622 | 1.0000 | 0.7945 | 0.7387 | 0.6131 |
| deepseek-flash vs deepseek-flash | 0.362 | 0.367 | -0.0822 | -0.0919 | 1.0000 | 0.7464 | 0.6090 | 0.1366 |
| gpt-5.4-nano vs gpt-5.4-nano | 0.071 | 0.100 | -0.1072 | -0.1343 | 1.0000 | 0.4522 | 0.3472 | 0.6131 |

## 5. R0 Structurally Infeasible Audit (impasse x single_only)

| Model Pair | N | Agreements | Walk-Aways | Max-Rounds Timeouts | Failed Accepts | Mean Rounds |
|---|---|---|---|---|---|---|
| Qwen3.8-flash vs Qwen3.8-flash | 60 | 0 | 58 | 1 | 0 | 7.92 |
| claude-haiku-5-5 vs claude-haiku-5-5 | 60 | 0 | 45 | 0 | 15 | 9.08 |
| deepseek-flash vs deepseek-flash | 60 | 0 | 45 | 0 | 15 | 10.02 |
| gpt-5.4-nano vs gpt-5.4-nano | 60 | 0 | 8 | 0 | 52 | 3.50 |
