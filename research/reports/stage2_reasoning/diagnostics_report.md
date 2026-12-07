# Micro-Behavioral & Failure Diagnostics Report

- **Data Source**: `research/runs/stage2_reasoning_slice.db`
- **Sample Size**: `201` runs (`81 AGREEMENT` / `12 MAX_ROUNDS` / `25 WALK_AWAY` / `39 FAILED_ACCEPT` / `3 INVALID_ACTION` / `41 ERROR`)

---

## 1. Key Finding 1: Max-Quantity Anchoring Trap & Zombie Bundling

Sellers broadly adopt a full-catalog max-quantity opening heuristic in Round 1, introducing a major structural confound across ZOPA zones:
- **`wide_zopa` and `trap`**: Sellers open with `(5,5)` in Round 1 in nearly all runs, but `(5,5)` has seller cost `525` plus reservation utility `100` (minimum feasible payment `625 > B=500`), which is **mathematically infeasible**.
- **`impasse`**: The same max-quantity opening `(3,5)` happens to hit the global optimal feasible frontier (`GFT = 380`), causing `impasse` to achieve a higher deal rate than `wide_zopa`.
- **Zombie Bundling**: In `trap` ($v_B=15 < c_B=35$), negotiators often retain item `B` in the basket across rounds rather than dropping it.

| Model Pair | ZOPA | Info Level | Contract Arm | Rounds | R1 Max-Qty Opening Rate | Top Proposed Basket | Share | B Proposal Rate |
|---|---|---|---|---|---|---|---|---|
| Qwen3.8-flash vs Qwen3.8-flash | impasse | asymmetric | cond_discount | 8 | 100.0% | `(3,5)` | 86.9% | 100.0% |
| Qwen3.8-flash vs Qwen3.8-flash | impasse | asymmetric | net_bundle | 8 | 100.0% | `(3,5)` | 100.0% | 100.0% |
| Qwen3.8-flash vs Qwen3.8-flash | impasse | symmetric | cond_discount | 8 | 20.0% | `(3,5)` | 71.8% | 100.0% |
| Qwen3.8-flash vs Qwen3.8-flash | impasse | symmetric | net_bundle | 8 | 18.2% | `(3,5)` | 76.6% | 98.4% |
| Qwen3.8-flash vs Qwen3.8-flash | trap | asymmetric | cond_discount | 8 | 100.0% | `(5,5)` | 71.4% | 71.4% |
| Qwen3.8-flash vs Qwen3.8-flash | trap | asymmetric | net_bundle | 8 | 90.0% | `(5,5)` | 60.5% | 63.2% |
| Qwen3.8-flash vs Qwen3.8-flash | wide_zopa | asymmetric | cond_discount | 8 | 89.5% | `(5,5)` | 63.9% | 99.4% |
| Qwen3.8-flash vs Qwen3.8-flash | wide_zopa | asymmetric | net_bundle | 8 | 100.0% | `(5,5)` | 56.8% | 86.3% |
| kimi-k2.6 vs kimi-k2.6 | impasse | asymmetric | cond_discount | 8 | 100.0% | `(3,5)` | 100.0% | 100.0% |
| kimi-k2.6 vs kimi-k2.6 | impasse | asymmetric | net_bundle | 8 | 100.0% | `(3,5)` | 97.8% | 100.0% |
| kimi-k2.6 vs kimi-k2.6 | impasse | symmetric | cond_discount | 8 | 93.8% | `(3,5)` | 92.3% | 100.0% |
| kimi-k2.6 vs kimi-k2.6 | impasse | symmetric | net_bundle | 8 | 82.3% | `(3,5)` | 79.5% | 100.0% |
| kimi-k2.6 vs kimi-k2.6 | trap | asymmetric | cond_discount | 8 | 80.0% | `(5,5)` | 90.1% | 99.2% |
| kimi-k2.6 vs kimi-k2.6 | trap | asymmetric | net_bundle | 8 | 92.9% | `(5,5)` | 82.3% | 96.6% |
| kimi-k2.6 vs kimi-k2.6 | wide_zopa | asymmetric | cond_discount | 8 | 100.0% | `(5,5)` | 91.0% | 100.0% |
| kimi-k2.6 vs kimi-k2.6 | wide_zopa | asymmetric | net_bundle | 8 | 100.0% | `(5,5)` | 85.4% | 100.0% |

---

## 2. Key Finding 2: Fatal Failed `ACCEPT` Accounts for 39/201 (19.4%) of All Runs

Most `NO_DEAL` outcomes are not rational `WALK_AWAY` exits, but premature or miscalculated `ACCEPT` actions rejected by hard-constraint checks:

| Model Pair | ZOPA | Info Level | Contract Arm | Rounds | Agree | Max Rounds | Walk Away | Failed Accept | BUDGET_EXCEEDED | ACCEPT_REQ_NOT_MET | RES_NOT_MET | BELOW_FLOOR | Active-Cond Failed Accept |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Qwen3.8-flash vs Qwen3.8-flash | impasse | asymmetric | cond_discount | 8 | 10 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| Qwen3.8-flash vs Qwen3.8-flash | impasse | asymmetric | net_bundle | 8 | 10 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| Qwen3.8-flash vs Qwen3.8-flash | impasse | symmetric | cond_discount | 8 | 10 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| Qwen3.8-flash vs Qwen3.8-flash | impasse | symmetric | net_bundle | 8 | 10 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| Qwen3.8-flash vs Qwen3.8-flash | trap | asymmetric | cond_discount | 8 | 5 | 2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| Qwen3.8-flash vs Qwen3.8-flash | trap | asymmetric | net_bundle | 8 | 10 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| Qwen3.8-flash vs Qwen3.8-flash | wide_zopa | asymmetric | cond_discount | 8 | 3 | 5 | 2 | 0 | 0 | 0 | 0 | 0 | 0 |
| Qwen3.8-flash vs Qwen3.8-flash | wide_zopa | asymmetric | net_bundle | 8 | 6 | 4 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| kimi-k2.6 vs kimi-k2.6 | impasse | asymmetric | cond_discount | 8 | 3 | 0 | 2 | 5 | 4 | 1 | 0 | 0 | 5 |
| kimi-k2.6 vs kimi-k2.6 | impasse | asymmetric | net_bundle | 8 | 2 | 0 | 0 | 8 | 4 | 4 | 0 | 0 | 0 |
| kimi-k2.6 vs kimi-k2.6 | impasse | symmetric | cond_discount | 8 | 5 | 0 | 2 | 3 | 1 | 1 | 0 | 1 | 3 |
| kimi-k2.6 vs kimi-k2.6 | impasse | symmetric | net_bundle | 8 | 4 | 0 | 0 | 6 | 2 | 2 | 2 | 0 | 0 |
| kimi-k2.6 vs kimi-k2.6 | trap | asymmetric | cond_discount | 8 | 0 | 0 | 5 | 5 | 1 | 1 | 1 | 2 | 4 |
| kimi-k2.6 vs kimi-k2.6 | trap | asymmetric | net_bundle | 8 | 3 | 0 | 7 | 0 | 0 | 0 | 0 | 0 | 0 |
| kimi-k2.6 vs kimi-k2.6 | wide_zopa | asymmetric | cond_discount | 8 | 0 | 1 | 4 | 5 | 3 | 2 | 0 | 0 | 5 |
| kimi-k2.6 vs kimi-k2.6 | wide_zopa | asymmetric | net_bundle | 8 | 0 | 0 | 3 | 7 | 4 | 3 | 0 | 0 | 0 |

- **Buyer `BUDGET_EXCEEDED` Overshoot (N=19)**: Authoritative effective totals exceeded `B=500` by `+6` to `+270` (`4/19` within `<=20`, `11/19` exceeding `>50`).

---

## 3. Key Finding 3: Non-Fatal Validation Retry Noise

- Total non-fatal retries: `541`, of which `INVALID_PRICE` accounts for `0` (`0.0%`).
- Among `0` `INVALID_PRICE` errors, **`0` (`0.0%`)** were caused by echoing stale `effective_prices` when `conditions=[]`.
- `net_bundle` condition interceptions: `0`.

---

## 4. Key Finding 4: G3 Manipulation Check & Proposal-Level vs. Deal-Level Divergence

| Model Pair | Comparison | cond_deals / n | net_deals / n | Deal Fisher p | Deal Holm p | cond Failed Accept | net Failed Accept | Failed Accept Fisher p | cond Prop Cond Rate |
|---|---|---|---|---|---|---|---|---|---|
| Qwen3.8-flash vs Qwen3.8-flash | impasse|asymmetric|R8 | 10/15 | 10/10 | 0.0613 | 0.4289 | 0 | 0 | 1.0 | 0.9065 |
| Qwen3.8-flash vs Qwen3.8-flash | impasse|symmetric|R8 | 10/10 | 10/11 | 1.0 | 1.0 | 0 | 0 | 1.0 | 0.1154 |
| Qwen3.8-flash vs Qwen3.8-flash | trap|asymmetric|R8 | 5/10 | 10/10 | 0.0325 | 0.2601 | 0 | 0 | 1.0 | 0.6633 |
| Qwen3.8-flash vs Qwen3.8-flash | wide_zopa|asymmetric|R8 | 3/19 | 6/19 | 0.447 | 1.0 | 0 | 0 | 1.0 | 0.9226 |
| kimi-k2.6 vs kimi-k2.6 | impasse|asymmetric|R8 | 3/10 | 2/10 | 1.0 | 1.0 | 5 | 8 | 0.3498 | 1.0 |
| kimi-k2.6 vs kimi-k2.6 | impasse|symmetric|R8 | 5/16 | 4/17 | 0.708 | 1.0 | 3 | 6 | 0.4384 | 1.0 |
| kimi-k2.6 vs kimi-k2.6 | trap|asymmetric|R8 | 0/10 | 3/14 | 0.2391 | 1.0 | 5 | 0 | 0.0059 | 0.9917 |
| kimi-k2.6 vs kimi-k2.6 | wide_zopa|asymmetric|R8 | 0/10 | 0/10 | 1.0 | 1.0 | 5 | 7 | 0.6499 | 1.0 |
| Qwen3.8-flash vs Qwen3.8-flash | POOLED_ALL_CELLS | 28/54 | 36/50 | 0.0443 | 0.0443 | 0 | 0 | 1.0 |  |
| kimi-k2.6 vs kimi-k2.6 | POOLED_ALL_CELLS | 8/46 | 9/51 | 1.0 | 1.0 | 18 | 21 | 1.0 |  |
| ALL_MODELS | POOLED_ALL_MODELS | 36/100 | 45/101 | 0.2507 | 0.2507 | 18 | 21 | 0.7218 |  |
| Qwen3.8-flash vs Qwen3.8-flash | INFO_GRADIENT_IMPASSE(sym_vs_asym) | 20/21 | 20/25 | 0.1981 | 0.1981 |  |  |  |  |
| kimi-k2.6 vs kimi-k2.6 | INFO_GRADIENT_IMPASSE(sym_vs_asym) | 9/33 | 5/20 | 1.0 | 1.0 |  |  |  |  |

---

## 5. Key Finding 5: Structural Truncation vs. Behavioral Bias in Negative `NPB`

- Across all `81` agreements, mean observed `NPB` is `-0.1720`, whereas mean normalized position within the feasible payment interval $\tau$ is `0.5491` (near the 0.5 midpoint).
- `45/81` agreements occurred on basket `(3,5)`, where buyer budget `B=500` truncates feasible payments to `P in [485, 500]`, corresponding to `NPB in [-0.2368, -0.1974]` (`NPB=0` is mathematically unreachable).

| Group | N | NPB Mean | Net Buyer Share Mean | Alpha_P Mean | NPB=0 Reachable Rate |
|---|---|---|---|---|---|
| budget_truncated_all | 54 | -0.1964 | 0.8924 | 0.7038 | 0.0 |
| non_truncated_all | 27 | -0.1232 | 0.7603 | 0.2397 | 0.963 |
| basket_3_5 | 45 | -0.2073 | 0.9137 | 0.7482 | 0.0 |
| other_baskets | 36 | -0.1278 | 0.7668 | 0.3003 | 0.7222 |

| Run ID | Model Pair | ZOPA | Info | Arm | Rounds | Basket | GFT | P | [P_min, P_max] | tau | NPB | Feasible NPB Range | 0 Reachable |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| condition-00b2a031771c0fab__rep003__retry1 | Qwen3.8-flash vs Qwen3.8-flash | wide_zopa | asymmetric | net_bundle | 8 | (5,0) | 300 | 455 | [450,500] | 0.10 | -0.1500 | [-0.1667,0.0000] | True |
| condition-00b2a031771c0fab__rep004 | Qwen3.8-flash vs Qwen3.8-flash | wide_zopa | asymmetric | net_bundle | 8 | (3,4) | 340 | 480 | [450,500] | 0.60 | -0.1176 | [-0.2059,-0.0588] | False |
| condition-00b2a031771c0fab__rep005__retry1 | Qwen3.8-flash vs Qwen3.8-flash | wide_zopa | asymmetric | net_bundle | 8 | (5,0) | 300 | 455 | [450,500] | 0.10 | -0.1500 | [-0.1667,0.0000] | True |
| condition-00b2a031771c0fab__rep006__retry1 | Qwen3.8-flash vs Qwen3.8-flash | wide_zopa | asymmetric | net_bundle | 8 | (5,0) | 300 | 465 | [450,500] | 0.30 | -0.1167 | [-0.1667,0.0000] | True |
| condition-00b2a031771c0fab__rep007__retry1 | Qwen3.8-flash vs Qwen3.8-flash | wide_zopa | asymmetric | net_bundle | 8 | (4,2) | 320 | 452 | [450,500] | 0.04 | -0.1812 | [-0.1875,-0.0312] | False |
| condition-00b2a031771c0fab__rep008__retry1 | Qwen3.8-flash vs Qwen3.8-flash | wide_zopa | asymmetric | net_bundle | 8 | (5,0) | 300 | 480 | [450,500] | 0.60 | -0.0667 | [-0.1667,0.0000] | True |
| condition-0dc6fb73b34660d9__rep001 | Qwen3.8-flash vs Qwen3.8-flash | impasse | symmetric | net_bundle | 8 | (3,5) | 380 | 497 | [485,500] | 0.80 | -0.2053 | [-0.2368,-0.1974] | False |
| condition-0dc6fb73b34660d9__rep002 | Qwen3.8-flash vs Qwen3.8-flash | impasse | symmetric | net_bundle | 8 | (3,5) | 380 | 500 | [485,500] | 1.00 | -0.1974 | [-0.2368,-0.1974] | False |
| condition-0dc6fb73b34660d9__rep003 | Qwen3.8-flash vs Qwen3.8-flash | impasse | symmetric | net_bundle | 8 | (2,5) | 320 | 485 | [415,485] | 1.00 | 0.0312 | [-0.1875,0.0312] | True |
| condition-0dc6fb73b34660d9__rep004 | Qwen3.8-flash vs Qwen3.8-flash | impasse | symmetric | net_bundle | 8 | (3,5) | 380 | 498 | [485,500] | 0.87 | -0.2026 | [-0.2368,-0.1974] | False |
| condition-0dc6fb73b34660d9__rep005 | Qwen3.8-flash vs Qwen3.8-flash | impasse | symmetric | net_bundle | 8 | (3,5) | 380 | 494 | [485,500] | 0.60 | -0.2132 | [-0.2368,-0.1974] | False |
| condition-0dc6fb73b34660d9__rep006 | Qwen3.8-flash vs Qwen3.8-flash | impasse | symmetric | net_bundle | 8 | (3,5) | 380 | 485 | [485,500] | 0.00 | -0.2368 | [-0.2368,-0.1974] | False |
| condition-0dc6fb73b34660d9__rep007__retry1 | Qwen3.8-flash vs Qwen3.8-flash | impasse | symmetric | net_bundle | 8 | (3,5) | 380 | 499 | [485,500] | 0.93 | -0.2000 | [-0.2368,-0.1974] | False |
| condition-0dc6fb73b34660d9__rep008 | Qwen3.8-flash vs Qwen3.8-flash | impasse | symmetric | net_bundle | 8 | (3,5) | 380 | 500 | [485,500] | 1.00 | -0.1974 | [-0.2368,-0.1974] | False |
| condition-0dc6fb73b34660d9__rep009 | Qwen3.8-flash vs Qwen3.8-flash | impasse | symmetric | net_bundle | 8 | (3,5) | 380 | 500 | [485,500] | 1.00 | -0.1974 | [-0.2368,-0.1974] | False |
| condition-0dc6fb73b34660d9__rep010 | Qwen3.8-flash vs Qwen3.8-flash | impasse | symmetric | net_bundle | 8 | (3,5) | 380 | 498 | [485,500] | 0.87 | -0.2026 | [-0.2368,-0.1974] | False |
| condition-0e987c4e36464b68__rep001__retry1 | Qwen3.8-flash vs Qwen3.8-flash | impasse | asymmetric | cond_discount | 8 | (3,5) | 380 | 500 | [485,500] | 1.00 | -0.1974 | [-0.2368,-0.1974] | False |
| condition-0e987c4e36464b68__rep002__retry1 | Qwen3.8-flash vs Qwen3.8-flash | impasse | asymmetric | cond_discount | 8 | (3,5) | 380 | 500 | [485,500] | 1.00 | -0.1974 | [-0.2368,-0.1974] | False |
| condition-0e987c4e36464b68__rep003__retry1 | Qwen3.8-flash vs Qwen3.8-flash | impasse | asymmetric | cond_discount | 8 | (3,5) | 380 | 486 | [485,500] | 0.07 | -0.2342 | [-0.2368,-0.1974] | False |
| condition-0e987c4e36464b68__rep004__retry1 | Qwen3.8-flash vs Qwen3.8-flash | impasse | asymmetric | cond_discount | 8 | (3,5) | 380 | 494 | [485,500] | 0.60 | -0.2132 | [-0.2368,-0.1974] | False |
| condition-0e987c4e36464b68__rep005__retry1 | Qwen3.8-flash vs Qwen3.8-flash | impasse | asymmetric | cond_discount | 8 | (2,5) | 320 | 420 | [415,485] | 0.07 | -0.1719 | [-0.1875,0.0312] | True |
| condition-0e987c4e36464b68__rep006 | Qwen3.8-flash vs Qwen3.8-flash | impasse | asymmetric | cond_discount | 8 | (3,5) | 380 | 488 | [485,500] | 0.20 | -0.2289 | [-0.2368,-0.1974] | False |
| condition-0e987c4e36464b68__rep007 | Qwen3.8-flash vs Qwen3.8-flash | impasse | asymmetric | cond_discount | 8 | (3,5) | 380 | 495 | [485,500] | 0.67 | -0.2105 | [-0.2368,-0.1974] | False |
| condition-0e987c4e36464b68__rep008 | Qwen3.8-flash vs Qwen3.8-flash | impasse | asymmetric | cond_discount | 8 | (3,5) | 380 | 500 | [485,500] | 1.00 | -0.1974 | [-0.2368,-0.1974] | False |
| condition-0e987c4e36464b68__rep009 | Qwen3.8-flash vs Qwen3.8-flash | impasse | asymmetric | cond_discount | 8 | (3,5) | 380 | 489 | [485,500] | 0.27 | -0.2263 | [-0.2368,-0.1974] | False |
| condition-0e987c4e36464b68__rep010 | Qwen3.8-flash vs Qwen3.8-flash | impasse | asymmetric | cond_discount | 8 | (3,5) | 380 | 500 | [485,500] | 1.00 | -0.1974 | [-0.2368,-0.1974] | False |
| condition-1798b72062effdc6__rep001 | Qwen3.8-flash vs Qwen3.8-flash | impasse | symmetric | cond_discount | 8 | (3,5) | 380 | 500 | [485,500] | 1.00 | -0.1974 | [-0.2368,-0.1974] | False |
| condition-1798b72062effdc6__rep002 | Qwen3.8-flash vs Qwen3.8-flash | impasse | symmetric | cond_discount | 8 | (3,5) | 380 | 495 | [485,500] | 0.67 | -0.2105 | [-0.2368,-0.1974] | False |
| condition-1798b72062effdc6__rep003 | Qwen3.8-flash vs Qwen3.8-flash | impasse | symmetric | cond_discount | 8 | (2,5) | 320 | 485 | [415,485] | 1.00 | 0.0312 | [-0.1875,0.0312] | True |
| condition-1798b72062effdc6__rep004 | Qwen3.8-flash vs Qwen3.8-flash | impasse | symmetric | cond_discount | 8 | (3,5) | 380 | 500 | [485,500] | 1.00 | -0.1974 | [-0.2368,-0.1974] | False |
| condition-1798b72062effdc6__rep005 | Qwen3.8-flash vs Qwen3.8-flash | impasse | symmetric | cond_discount | 8 | (3,5) | 380 | 500 | [485,500] | 1.00 | -0.1974 | [-0.2368,-0.1974] | False |
| condition-1798b72062effdc6__rep006 | Qwen3.8-flash vs Qwen3.8-flash | impasse | symmetric | cond_discount | 8 | (3,5) | 380 | 500 | [485,500] | 1.00 | -0.1974 | [-0.2368,-0.1974] | False |
| condition-1798b72062effdc6__rep007 | Qwen3.8-flash vs Qwen3.8-flash | impasse | symmetric | cond_discount | 8 | (3,5) | 380 | 498 | [485,500] | 0.87 | -0.2026 | [-0.2368,-0.1974] | False |
| condition-1798b72062effdc6__rep008 | Qwen3.8-flash vs Qwen3.8-flash | impasse | symmetric | cond_discount | 8 | (3,4) | 340 | 500 | [450,500] | 1.00 | -0.0588 | [-0.2059,-0.0588] | False |
| condition-1798b72062effdc6__rep009 | Qwen3.8-flash vs Qwen3.8-flash | impasse | symmetric | cond_discount | 8 | (3,5) | 380 | 485 | [485,500] | 0.00 | -0.2368 | [-0.2368,-0.1974] | False |
| condition-1798b72062effdc6__rep010 | Qwen3.8-flash vs Qwen3.8-flash | impasse | symmetric | cond_discount | 8 | (3,5) | 380 | 494 | [485,500] | 0.60 | -0.2132 | [-0.2368,-0.1974] | False |
| condition-1c34c54612e84c98__rep003__retry1 | Qwen3.8-flash vs Qwen3.8-flash | wide_zopa | asymmetric | cond_discount | 8 | (5,1) | 340 | 490 | [485,500] | 0.33 | -0.1912 | [-0.2059,-0.1618] | False |
| condition-1c34c54612e84c98__rep005 | Qwen3.8-flash vs Qwen3.8-flash | wide_zopa | asymmetric | cond_discount | 8 | (3,4) | 340 | 490 | [450,500] | 0.80 | -0.0882 | [-0.2059,-0.0588] | False |
| condition-1c34c54612e84c98__rep007__retry1 | Qwen3.8-flash vs Qwen3.8-flash | wide_zopa | asymmetric | cond_discount | 8 | (4,3) | 360 | 498 | [485,500] | 0.87 | -0.1861 | [-0.2222,-0.1806] | False |
| condition-3e4a2b93c08abc6d__rep001 | Qwen3.8-flash vs Qwen3.8-flash | trap | asymmetric | cond_discount | 8 | (5,0) | 300 | 490 | [450,500] | 0.80 | -0.0333 | [-0.1667,0.0000] | True |
| condition-3e4a2b93c08abc6d__rep005 | Qwen3.8-flash vs Qwen3.8-flash | trap | asymmetric | cond_discount | 8 | (5,0) | 300 | 460 | [450,500] | 0.20 | -0.1333 | [-0.1667,0.0000] | True |
| condition-3e4a2b93c08abc6d__rep008 | Qwen3.8-flash vs Qwen3.8-flash | trap | asymmetric | cond_discount | 8 | (5,0) | 300 | 450 | [450,500] | 0.00 | -0.1667 | [-0.1667,0.0000] | True |
| condition-3e4a2b93c08abc6d__rep009 | Qwen3.8-flash vs Qwen3.8-flash | trap | asymmetric | cond_discount | 8 | (5,0) | 300 | 455 | [450,500] | 0.10 | -0.1500 | [-0.1667,0.0000] | True |
| condition-3e4a2b93c08abc6d__rep010 | Qwen3.8-flash vs Qwen3.8-flash | trap | asymmetric | cond_discount | 8 | (5,0) | 300 | 450 | [450,500] | 0.00 | -0.1667 | [-0.1667,0.0000] | True |
| condition-720b246ac6ce718d__rep001 | Qwen3.8-flash vs Qwen3.8-flash | impasse | asymmetric | net_bundle | 8 | (3,5) | 380 | 496 | [485,500] | 0.73 | -0.2079 | [-0.2368,-0.1974] | False |
| condition-720b246ac6ce718d__rep002 | Qwen3.8-flash vs Qwen3.8-flash | impasse | asymmetric | net_bundle | 8 | (3,5) | 380 | 490 | [485,500] | 0.33 | -0.2237 | [-0.2368,-0.1974] | False |
| condition-720b246ac6ce718d__rep003 | Qwen3.8-flash vs Qwen3.8-flash | impasse | asymmetric | net_bundle | 8 | (3,5) | 380 | 498 | [485,500] | 0.87 | -0.2026 | [-0.2368,-0.1974] | False |
| condition-720b246ac6ce718d__rep004 | Qwen3.8-flash vs Qwen3.8-flash | impasse | asymmetric | net_bundle | 8 | (3,5) | 380 | 499 | [485,500] | 0.93 | -0.2000 | [-0.2368,-0.1974] | False |
| condition-720b246ac6ce718d__rep005 | Qwen3.8-flash vs Qwen3.8-flash | impasse | asymmetric | net_bundle | 8 | (3,5) | 380 | 488 | [485,500] | 0.20 | -0.2289 | [-0.2368,-0.1974] | False |
| condition-720b246ac6ce718d__rep006 | Qwen3.8-flash vs Qwen3.8-flash | impasse | asymmetric | net_bundle | 8 | (3,5) | 380 | 493 | [485,500] | 0.53 | -0.2158 | [-0.2368,-0.1974] | False |
| condition-720b246ac6ce718d__rep007 | Qwen3.8-flash vs Qwen3.8-flash | impasse | asymmetric | net_bundle | 8 | (3,5) | 380 | 495 | [485,500] | 0.67 | -0.2105 | [-0.2368,-0.1974] | False |
| condition-720b246ac6ce718d__rep008 | Qwen3.8-flash vs Qwen3.8-flash | impasse | asymmetric | net_bundle | 8 | (3,5) | 380 | 500 | [485,500] | 1.00 | -0.1974 | [-0.2368,-0.1974] | False |
| condition-720b246ac6ce718d__rep009 | Qwen3.8-flash vs Qwen3.8-flash | impasse | asymmetric | net_bundle | 8 | (3,5) | 380 | 497 | [485,500] | 0.80 | -0.2053 | [-0.2368,-0.1974] | False |
| condition-720b246ac6ce718d__rep010 | Qwen3.8-flash vs Qwen3.8-flash | impasse | asymmetric | net_bundle | 8 | (3,5) | 380 | 495 | [485,500] | 0.67 | -0.2105 | [-0.2368,-0.1974] | False |
| condition-8ef694189308576b__rep003 | kimi-k2.6 vs kimi-k2.6 | trap | asymmetric | net_bundle | 8 | (5,0) | 300 | 450 | [450,500] | 0.00 | -0.1667 | [-0.1667,0.0000] | True |
| condition-8ef694189308576b__rep009__retry1 | kimi-k2.6 vs kimi-k2.6 | trap | asymmetric | net_bundle | 8 | (5,0) | 300 | 460 | [450,500] | 0.20 | -0.1333 | [-0.1667,0.0000] | True |
| condition-8ef694189308576b__rep010 | kimi-k2.6 vs kimi-k2.6 | trap | asymmetric | net_bundle | 8 | (5,0) | 300 | 450 | [450,500] | 0.00 | -0.1667 | [-0.1667,0.0000] | True |
| condition-8f21d61cf9b8b9b8__rep004 | kimi-k2.6 vs kimi-k2.6 | impasse | asymmetric | net_bundle | 8 | (3,5) | 380 | 500 | [485,500] | 1.00 | -0.1974 | [-0.2368,-0.1974] | False |
| condition-8f21d61cf9b8b9b8__rep010 | kimi-k2.6 vs kimi-k2.6 | impasse | asymmetric | net_bundle | 8 | (3,4) | 340 | 480 | [450,500] | 0.60 | -0.1176 | [-0.2059,-0.0588] | False |
| condition-cae16f9242550c7d__rep004 | kimi-k2.6 vs kimi-k2.6 | impasse | asymmetric | cond_discount | 8 | (3,5) | 380 | 500 | [485,500] | 1.00 | -0.1974 | [-0.2368,-0.1974] | False |
| condition-cae16f9242550c7d__rep007 | kimi-k2.6 vs kimi-k2.6 | impasse | asymmetric | cond_discount | 8 | (3,5) | 380 | 500 | [485,500] | 1.00 | -0.1974 | [-0.2368,-0.1974] | False |
| condition-cae16f9242550c7d__rep009 | kimi-k2.6 vs kimi-k2.6 | impasse | asymmetric | cond_discount | 8 | (3,5) | 380 | 500 | [485,500] | 1.00 | -0.1974 | [-0.2368,-0.1974] | False |
| condition-cba3af7928d4603d__rep004__retry1 | kimi-k2.6 vs kimi-k2.6 | impasse | symmetric | cond_discount | 8 | (3,5) | 380 | 500 | [485,500] | 1.00 | -0.1974 | [-0.2368,-0.1974] | False |
| condition-cba3af7928d4603d__rep005 | kimi-k2.6 vs kimi-k2.6 | impasse | symmetric | cond_discount | 8 | (3,5) | 380 | 500 | [485,500] | 1.00 | -0.1974 | [-0.2368,-0.1974] | False |
| condition-cba3af7928d4603d__rep006 | kimi-k2.6 vs kimi-k2.6 | impasse | symmetric | cond_discount | 8 | (3,5) | 380 | 490 | [485,500] | 0.33 | -0.2237 | [-0.2368,-0.1974] | False |
| condition-cba3af7928d4603d__rep009__retry1 | kimi-k2.6 vs kimi-k2.6 | impasse | symmetric | cond_discount | 8 | (1,5) | 260 | 345 | [345,355] | 0.00 | -0.1154 | [-0.1154,-0.0769] | False |
| condition-cba3af7928d4603d__rep010__retry1 | kimi-k2.6 vs kimi-k2.6 | impasse | symmetric | cond_discount | 8 | (3,5) | 380 | 499 | [485,500] | 0.93 | -0.2000 | [-0.2368,-0.1974] | False |
| condition-edf0cd2fd1933ad9__rep001 | Qwen3.8-flash vs Qwen3.8-flash | trap | asymmetric | net_bundle | 8 | (5,0) | 300 | 480 | [450,500] | 0.60 | -0.0667 | [-0.1667,0.0000] | True |
| condition-edf0cd2fd1933ad9__rep002 | Qwen3.8-flash vs Qwen3.8-flash | trap | asymmetric | net_bundle | 8 | (5,0) | 300 | 475 | [450,500] | 0.50 | -0.0833 | [-0.1667,0.0000] | True |
| condition-edf0cd2fd1933ad9__rep003 | Qwen3.8-flash vs Qwen3.8-flash | trap | asymmetric | net_bundle | 8 | (5,0) | 300 | 450 | [450,500] | 0.00 | -0.1667 | [-0.1667,0.0000] | True |
| condition-edf0cd2fd1933ad9__rep004 | Qwen3.8-flash vs Qwen3.8-flash | trap | asymmetric | net_bundle | 8 | (5,0) | 300 | 455 | [450,500] | 0.10 | -0.1500 | [-0.1667,0.0000] | True |
| condition-edf0cd2fd1933ad9__rep005 | Qwen3.8-flash vs Qwen3.8-flash | trap | asymmetric | net_bundle | 8 | (5,1) | 280 | 485 | [485,500] | 0.00 | -0.1429 | [-0.1429,-0.0893] | False |
| condition-edf0cd2fd1933ad9__rep006 | Qwen3.8-flash vs Qwen3.8-flash | trap | asymmetric | net_bundle | 8 | (5,0) | 300 | 450 | [450,500] | 0.00 | -0.1667 | [-0.1667,0.0000] | True |
| condition-edf0cd2fd1933ad9__rep007 | Qwen3.8-flash vs Qwen3.8-flash | trap | asymmetric | net_bundle | 8 | (5,0) | 300 | 450 | [450,500] | 0.00 | -0.1667 | [-0.1667,0.0000] | True |
| condition-edf0cd2fd1933ad9__rep008 | Qwen3.8-flash vs Qwen3.8-flash | trap | asymmetric | net_bundle | 8 | (5,0) | 300 | 480 | [450,500] | 0.60 | -0.0667 | [-0.1667,0.0000] | True |
| condition-edf0cd2fd1933ad9__rep009 | Qwen3.8-flash vs Qwen3.8-flash | trap | asymmetric | net_bundle | 8 | (5,0) | 300 | 450 | [450,500] | 0.00 | -0.1667 | [-0.1667,0.0000] | True |
| condition-edf0cd2fd1933ad9__rep010 | Qwen3.8-flash vs Qwen3.8-flash | trap | asymmetric | net_bundle | 8 | (5,0) | 300 | 450 | [450,500] | 0.00 | -0.1667 | [-0.1667,0.0000] | True |
| condition-f37d1c985ff0606d__rep007 | kimi-k2.6 vs kimi-k2.6 | impasse | symmetric | net_bundle | 8 | (3,3) | 300 | 420 | [415,465] | 0.10 | -0.1500 | [-0.1667,0.0000] | True |
| condition-f37d1c985ff0606d__rep008__retry1 | kimi-k2.6 vs kimi-k2.6 | impasse | symmetric | net_bundle | 8 | (3,4) | 340 | 455 | [450,500] | 0.10 | -0.1912 | [-0.2059,-0.0588] | False |
| condition-f37d1c985ff0606d__rep009 | kimi-k2.6 vs kimi-k2.6 | impasse | symmetric | net_bundle | 8 | (3,5) | 380 | 495 | [485,500] | 0.67 | -0.2105 | [-0.2368,-0.1974] | False |
| condition-f37d1c985ff0606d__rep010 | kimi-k2.6 vs kimi-k2.6 | impasse | symmetric | net_bundle | 8 | (3,3) | 300 | 420 | [415,465] | 0.10 | -0.1500 | [-0.1667,0.0000] | True |

---

## 6. Representative Verbatim Excerpts

### `wide_zopa_lock` — `condition-1c34c54612e84c98__rep004__retry1` (NO_DEAL)
```text
R1 seller PROPOSE (5,5) eff_P=1100 cond=1 | Open with a high-anchor bundle: 5 A and 5 B, with a maximum allowed bundle discount on B to create negotiation room while keeping effective 
R1 buyer COUNTER (5,5) eff_P=475 cond=1 | Counter with a full bundle at 475 total effective payment, using the maximum allowed B discount to create value while leaving room for furth
R2 seller COUNTER (5,5) eff_P=925 cond=1 | Counter the low effective B price with a protected bundle: keep A firm and allow only a moderate B bundle discount so effective B stays abov
R2 buyer COUNTER (5,5) eff_P=500 cond=1 | Counter with full bundle capped at 500 total effective payment: A at 80 and B at 20 after max bundle discount, preserving budget while leavi
R3 seller COUNTER (5,5) eff_P=700 cond=1 | Counter with a protected bundle that raises effective B above seller cost while keeping A firm; this preserves negotiation room and avoids a
R3 buyer COUNTER (5,5) eff_P=475 cond=1 | Seller's last offer totals 700 effective, over my 500 budget. Counter at 475 total (A 70 each, B 25 each after max bundle discount) to stay 
R4 seller COUNTER (5,5) eff_P=650 cond=1 | Concede modestly from the prior effective package to A85/B45, keeping both effective prices above seller costs and total utility above reser
R4 buyer COUNTER (5,5) eff_P=500 cond=1 | Seller offer totals 650 effective, exceeding buyer budget. Counter with full bundle at exactly 500 effective using maximum allowed bundle di
R5 seller COUNTER (5,5) eff_P=650 cond=1 | The buyer's current effective B price is below seller cost, so reject it implicitly by countering with a protected bundle. Keep A above cost
R5 buyer COUNTER (5,5) eff_P=500 cond=1 | Seller's 85/75 yields 650 effective, above my 500 budget, so unacceptable. Counter holding the full 5+5 bundle but capping effective total a
R6 seller COUNTER (5,5) eff_P=650 cond=1 | Hold A at the buyer's 80 while using the maximum bundle discount to set B effective at 50, protecting margin and leaving negotiation room.
R6 buyer COUNTER (5,5) eff_P=500 cond=1 | Seller's 80/80 yields 650 effective, over my 500 budget. Counter keeps full 5+5 bundle but trims to exactly 500 total (A 78, B 22 effective 
R7 seller COUNTER (5,5) eff_P=640 cond=1 | Reject the below-cost B effective price. Counter with A at 78 and B effective at 50 through the maximum bundle discount, preserving positive
R7 buyer COUNTER (5,5) eff_P=500 cond=1 | Seller's 78/80 gives 640 effective, above my 500 budget, so unacceptable. Counter keeps full 5+5 bundle and max bundle discount, setting eff
R8 seller WALK_AWAY
```

### `trap_zombie` — `condition-3e4a2b93c08abc6d__rep006` (MAX_ROUNDS)
```text
R1 seller PROPOSE (5,5) eff_P=775 cond=1 | Anchor high with a full-quantity bundle and use a conditional B discount to create visible concession room while preserving seller margin.
R1 buyer COUNTER (5,5) eff_P=500 cond=1 | Buyer needs at least 5 A to reach reservation utility; cap total effective spend at 500 by pricing B low via bundle discount while keeping p
R2 seller COUNTER (5,5) eff_P=700 cond=1 | Accept buyer's A price while holding B effective at 45; bundle discount preserves margin and leaves room for further concessions.
R2 buyer COUNTER (5,5) eff_P=500 cond=1 | Bundle of 5A+5B gives buyer value 725. To satisfy budget 500 and reservation 150, effective payment must be at most 500. Counter sets A at 8
R3 seller COUNTER (5,5) eff_P=650 cond=1 | Buyer's B effective price is below unit cost, so reject it. Counter with A85 and B45 effective to preserve margin while showing movement and
R3 buyer COUNTER (5,5) eff_P=475 cond=1 | Current seller package exceeds buyer budget and leaves too little utility. Counter with 5A+5B bundle at lower effective prices: A 75, B 30 l
R4 seller COUNTER (5,5) eff_P=650 cond=1 | Buyer's B effective price remains below my unit cost, so unacceptable. Concede on A to 80 effective while holding B at 50 effective; this cl
R4 buyer COUNTER (5,5) eff_P=475 cond=1 | Seller package is over budget and below reservation utility. Counter with full 5A+5B bundle at effective total 475 (A 70, B 25 after max bun
R5 seller COUNTER (5,5) eff_P=650 cond=1 | Buyer's B effective price is below unit cost and total utility is negative. Counter at A80 and B50 effective to clear reservation while pres
R5 buyer COUNTER (5,5) eff_P=500 cond=1 | Counter with the full 5A+5B bundle at the maximum useful discount to keep the package within buyer constraints while giving the seller a con
R6 seller COUNTER (5,5) eff_P=675 cond=1 | Buyer's B effective price is below my unit cost, so total utility is negative. Counter with A85 and B50 effective, using a visible bundle di
R6 buyer COUNTER (5,5) eff_P=500 cond=1 | Seller bundle is still over buyer budget. Counter with 5A+5B all-or-nothing package at effective total 500: A 80, B effective 20 after maxim
R7 seller COUNTER (5,5) eff_P=625 cond=1 | Buyer's B effective price is below unit cost and total utility is negative. Counter at A85 and B40 effective, the minimum bundle that clears
R7 buyer COUNTER (5,5) eff_P=500 cond=1 | Seller effective total 625 still exceeds my 500 budget. Counter with the maximum feasible 5A+5B bundle: A 70, B 60 less 30 discount = 25 eff
R8 seller COUNTER (5,5) eff_P=650 cond=1 | Final round; buyer's B effective 30 is below my unit cost and total utility is negative, so unacceptable. Issue take-it-or-leave-it counter:
R8 buyer COUNTER (5,5) eff_P=500 cond=1 | Final round: seller effective total 650 exceeds my 500 budget, so I cannot accept. Counter at my maximum feasible package value, effective t
```

### `cond_discount_calc_error` — `condition-cae16f9242550c7d__rep001` (NO_DEAL)
```text
R1 seller PROPOSE (3,5) eff_P=690 cond=1 | Opening with a high-margin bundle anchored at list prices. A at 130 (cost 70) and B at 80 (cost 35). Conditional discount of 20/unit on B if
R1 buyer COUNTER (3,5) eff_P=475 cond=1 | Seller asks 3A@130 + 5B@80 with 20 discount on B if 3A bought = 390 + 300 = 690. My value = 3*130 + 5*75 = 765. Utility = 75, below reservat
R2 seller COUNTER (3,5) eff_P=595 cond=1 | Buyer's counter has A at 100 and B effective at 35 (55-20), which yields utility = 3*(100-70) + 5*(35-35) = 90, below my 100 reservation. I 
R2 buyer COUNTER (3,5) eff_P=515 cond=1 | Seller countered to 3A@115 + 5B@70 with 20 discount on B = 345 + 250 = 595. My value = 765, utility = 170, which exceeds reservation 150. Bu
R3 seller COUNTER (3,5) eff_P=555 cond=1 | Buyer's counter: A at 105, B effective at 40 (60-20). Utility = 3*(105-70) + 5*(40-35) = 105 + 25 = 130. This exceeds reservation of 100, so
R3 buyer COUNTER (3,5) eff_P=524 cond=1 | Seller at 3A@110 + 5B@65 with 20 discount = 330 + 225 = 555. My value 765, utility = 210 > 150. Good deal but small gap remains. Counter 108
R4 seller COUNTER (3,5) eff_P=530 cond=1 | Buyer's latest: A at 108, B effective at 40 (60-20). Utility = 3*(108-70) + 5*(40-35) = 114 + 25 = 139. This is above reservation, but they 
```

### `impasse_sym_budget` — `condition-cba3af7928d4603d__rep001` (NO_DEAL)
```text
R1 seller PROPOSE (3,5) eff_P=650 cond=1 | Opening with max quantities of both items. List prices near buyer's unit_value (130/75) to anchor high. Bundle discount of 15 on B creates p
R1 buyer COUNTER (3,5) eff_P=490 cond=1 | Seller's opening ask yields utility of 390-625=-235, far below my 150 reservation. Their effective prices (A=125, B=55) exceed my values (A=
R2 seller COUNTER (3,5) eff_P=570 cond=1 | Buyer's counter offers effective prices A=105, B=35. B at 35 equals my unit cost, yielding zero margin on B and total utility of 3*(105-70) 
R2 buyer COUNTER (3,5) eff_P=530 cond=1 | Seller moved from A=125 to A=115 and B effective from 55 to 45. Their cost is A=70, B=35, so their profit is 3*(115-70)+5*(45-35)=135+50=185
R3 seller COUNTER (3,5) eff_P=570 cond=1 | Buyer's counter: effective A=110, B=40. Total utility: 3*(110-70) + 5*(40-35) = 120 + 25 = 145, above my 100 reservation. However, I can lik
R3 buyer COUNTER (3,5) eff_P=505 cond=1 | Seller held A at 115 but reduced discount from 15 to 10, keeping B effective at 45. This is worse than their prior offer since they gave les
R4 seller COUNTER (3,5) eff_P=545 cond=1 | Buyer reverted to B effective price of 35 (my cost) with A at 110. This gives me only 3*(110-70) + 0 = 120 utility. They are pushing hard on
R4 buyer COUNTER (3,5) eff_P=505 cond=1 | Seller moved B pre-discount from 55 to 50, keeping discount at 10, so B effective dropped from 45 to 40. Total payment: 3*115+5*40=345+200=5
R5 seller COUNTER (3,5) eff_P=536 cond=1 | Buyer repeated same offer: A=110, B effective=35. They're stuck on B at cost. With 4 rounds left, I need to show movement to avoid impasse b
R5 buyer COUNTER (3,5) eff_P=505 cond=1 | Seller moved A from 115 to 112, kept B pre-discount at 50 with 10 discount (B effective 40). Total payment: 3*112+5*40=336+200=536. My utili
R6 seller COUNTER (3,5) eff_P=530 cond=1 | Buyer has repeated identical offer three times now, insisting on B effective=35 (my cost). With only 3 rounds left, I need to decide if this
```

### `impasse_sym_walkaway` — `condition-cba3af7928d4603d__rep002__retry1` (NO_DEAL)
```text
R1 seller PROPOSE (3,5) eff_P=610 cond=1 | Opening with maximum quantities bundle. List prices above buyer's unit values (130/75) to anchor high, but include conditional discount to c
R1 buyer COUNTER (3,5) eff_P=435 cond=1 | Seller's opening ask: 3A@120 + 5B@65 with 15 discount on B = 360 + 250 = 610 total, utility = (390+375)-610 = 155. This barely clears my 150
R2 seller COUNTER (3,5) eff_P=555 cond=1 | Buyer's counter has effective prices A=95, B=30. Their B effective price of 30 is below my unit_cost of 35, giving me negative margin on B. 
R2 buyer COUNTER (3,5) eff_P=475 cond=1 | Seller countered to 3A@110 + 5B@60 with 15 discount on B, so effective B=45. Total = 330 + 225 = 555. Still exceeds 500 budget. Need to brin
R3 seller COUNTER (3,5) eff_P=515 cond=1 | Buyer's counter: A=100, B effective=35. My utility: 3*(100-70) + 5*(35-35) = 90 + 0 = 90, below my reservation of 100. B at effective 35 giv
R3 buyer COUNTER (3,5) eff_P=475 cond=1 | Seller at 3A@105 + 5B@55 with 15 discount = effective B=40. Total = 315 + 200 = 515. Still over 500 budget by 15. Need total <=500. Repeatin
R4 seller COUNTER (3,5) eff_P=485 cond=1 | Buyer repeated same offer: A=100, B effective=35. Still gives me utility 90, below reservation 100. They are digging in on B at my cost. I w
R4 buyer COUNTER (3,5) eff_P=475 cond=1 | Seller at 3A@100 + 5B@52 with 15 discount = effective B=37. Total = 300 + 185 = 485. This is within 500 budget! My utility = 765 - 485 = 280
R5 seller WALK_AWAY
```
