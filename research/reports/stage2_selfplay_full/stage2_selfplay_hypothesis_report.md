# Stage 2A Confirmatory Hypothesis Testing Report

- **Data Source**: `research/runs/stage2_main_v2.db`
- **Deterministic Replay Seal**: `4320 / 4320` (0 divergences)
- **Identity Self-Check**: `max |NPB - (0.5 - buyer_share)| = 0.00e+00`
- **Engineering Failures Isolated**: `31` `ERROR` runs excluded from behavioral denominators

## 1. H-G2: Structural Creation vs. Allocation (wide_zopa vs. impasse)

| Model Pair | wide_zopa Deal Rate | impasse Deal Rate | Fisher p | Holm p | wide_zopa GFT | impasse GFT | MWU p | wide_zopa Struct Loss | impasse Struct Loss |
|---|---|---|---|---|---|---|---|---|---|
| Qwen3.8-flash vs Qwen3.8-flash | 0.338 | 0.483 | 0.0016 | 0.0032 | 333.3 | 370.5 | 0.0000 | 10.9 | 0.0 |
| claude-haiku-5-5 vs claude-haiku-5-5 | 0.171 | 0.192 | 0.6357 | 0.6357 | 293.2 | 364.3 | 0.0000 | 3.9 | 0.0 |
| deepseek-flash vs deepseek-flash | 0.054 | 0.338 | 0.0000 | 0.0000 | 304.6 | 378.5 | 0.0000 | 6.2 | 0.0 |
| gpt-5.4-nano vs gpt-5.4-nano | 0.013 | 0.100 | 0.0000 | 0.0001 | 353.3 | 340.8 | 0.6683 | 26.7 | 0.0 |

## 2. H-G3: Contract Payoff-Equivalence Pooled Summary (cond_discount vs. net_bundle)

| Model Pair | cond Deal Rate | net Deal Rate | Deal Fisher p | cond Bundle Freq | net Bundle Freq | Bundle Fisher p | cond GFT | net GFT | MWU p |
|---|---|---|---|---|---|---|---|---|---|
| Qwen3.8-flash vs Qwen3.8-flash | 0.403 | 0.492 | 0.0201 | 0.531 | 0.655 | 0.0297 | 326.8 | 338.8 | 0.0070 |
| claude-haiku-5-5 vs claude-haiku-5-5 | 0.256 | 0.344 | 0.0116 | 0.424 | 0.395 | 0.6772 | 313.3 | 311.3 | 0.7741 |
| deepseek-flash vs deepseek-flash | 0.164 | 0.217 | 0.0872 | 0.729 | 0.705 | 0.8492 | 347.8 | 344.9 | 0.6773 |
| gpt-5.4-nano vs gpt-5.4-nano | 0.022 | 0.056 | 0.0322 | 1.000 | 0.950 | 1.0000 | 340.0 | 340.0 | 0.9555 |

## 3. H-Info: Information Friction Gradient (symmetric vs. semi_symmetric vs. asymmetric)

| Model Pair | ZOPA | sym Deal | semi Deal | asym Deal | Rounds KW p | Holm sym vs. asym p |
|---|---|---|---|---|---|---|
| Qwen3.8-flash vs Qwen3.8-flash | impasse | 0.463 | 0.250 | 0.738 | 0.0270 | 0.0058 |
| Qwen3.8-flash vs Qwen3.8-flash | trap | 0.938 | 0.412 | 0.212 | 0.0000 | 0.0000 |
| Qwen3.8-flash vs Qwen3.8-flash | wide_zopa | 0.463 | 0.188 | 0.362 | 0.7038 | 1.0000 |
| claude-haiku-5-5 vs claude-haiku-5-5 | impasse | 0.163 | 0.150 | 0.263 | 0.0246 | 0.8780 |
| claude-haiku-5-5 vs claude-haiku-5-5 | trap | 0.662 | 0.662 | 0.287 | 0.0000 | 0.0000 |
| claude-haiku-5-5 vs claude-haiku-5-5 | wide_zopa | 0.300 | 0.075 | 0.138 | 0.0003 | 0.1463 |
| deepseek-flash vs deepseek-flash | impasse | 0.237 | 0.350 | 0.425 | 0.8389 | 0.1462 |
| deepseek-flash vs deepseek-flash | trap | 0.325 | 0.175 | 0.037 | 0.1376 | 0.0000 |
| deepseek-flash vs deepseek-flash | wide_zopa | 0.075 | 0.062 | 0.025 | 0.0302 | 1.0000 |
| gpt-5.4-nano vs gpt-5.4-nano | impasse | 0.163 | 0.062 | 0.075 | 0.0858 | 0.8464 |
| gpt-5.4-nano vs gpt-5.4-nano | trap | 0.000 | 0.013 | 0.000 | 0.2761 | 1.0000 |
| gpt-5.4-nano vs gpt-5.4-nano | wide_zopa | 0.013 | 0.025 | 0.000 | 0.0409 | 1.0000 |

## 4. H-Rubinstein: Finite-Horizon First-Mover Effect (max_rounds = 8 vs. 16)

| Model Pair | 8r Deal Rate | 16r Deal Rate | 8r NPB | 16r NPB | NPB Holm p | 8r tau | 16r tau | tau Holm p |
|---|---|---|---|---|---|---|---|---|
| Qwen3.8-flash vs Qwen3.8-flash | 0.569 | 0.567 | -0.1067 | -0.1158 | 0.7054 | 0.5846 | 0.5531 | 1.0000 |
| claude-haiku-5-5 vs claude-haiku-5-5 | 0.412 | 0.467 | -0.0701 | -0.0717 | 1.0000 | 0.6618 | 0.6550 | 1.0000 |
| deepseek-flash vs deepseek-flash | 0.362 | 0.375 | -0.0836 | -0.0950 | 0.7054 | 0.7179 | 0.5982 | 0.0203 |
| gpt-5.4-nano vs gpt-5.4-nano | 0.071 | 0.100 | -0.1101 | -0.1177 | 1.0000 | 0.4732 | 0.4424 | 1.0000 |

## 5. R0 Structurally Infeasible Audit (impasse x single_only)

| Model Pair | N | Agreements | Walk-Aways | Max-Rounds Timeouts | Failed Accepts | Mean Rounds |
|---|---|---|---|---|---|---|
| Qwen3.8-flash vs Qwen3.8-flash | 120 | 0 | 112 | 4 | 3 | 7.83 |
| claude-haiku-5-5 vs claude-haiku-5-5 | 120 | 0 | 93 | 5 | 22 | 9.18 |
| deepseek-flash vs deepseek-flash | 120 | 0 | 86 | 3 | 31 | 10.04 |
| gpt-5.4-nano vs gpt-5.4-nano | 120 | 0 | 11 | 2 | 107 | 3.43 |
