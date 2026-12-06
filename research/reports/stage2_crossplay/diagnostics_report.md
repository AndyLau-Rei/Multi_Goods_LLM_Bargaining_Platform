# Micro-Behavioral & Failure Diagnostics Report

- **Data Source**: `research/runs/stage2_crossplay_v2.db`
- **Sample Size**: `1447` runs (`349 AGREEMENT` / `123 MAX_ROUNDS` / `161 WALK_AWAY` / `789 FAILED_ACCEPT` / `18 INVALID_ACTION` / `7 ERROR`)

---

## 1. Key Finding 1: Max-Quantity Anchoring Trap & Zombie Bundling

Sellers broadly adopt a full-catalog max-quantity opening heuristic in Round 1, introducing a major structural confound across ZOPA zones:
- **`wide_zopa` and `trap`**: Sellers open with `(5,5)` in Round 1 in nearly all runs, but `(5,5)` has seller cost `525` plus reservation utility `100` (minimum feasible payment `625 > B=500`), which is **mathematically infeasible**.
- **`impasse`**: The same max-quantity opening `(3,5)` happens to hit the global optimal feasible frontier (`GFT = 380`), causing `impasse` to achieve a higher deal rate than `wide_zopa`.
- **Zombie Bundling**: In `trap` ($v_B=15 < c_B=35$), negotiators often retain item `B` in the basket across rounds rather than dropping it.

| Model Pair | ZOPA | Info Level | Contract Arm | Rounds | R1 Max-Qty Opening Rate | Top Proposed Basket | Share | B Proposal Rate |
|---|---|---|---|---|---|---|---|---|
| Qwen3.8-flash vs claude-haiku-5-5 | impasse | asymmetric | cond_discount | 8 | 100.0% | `(3,5)` | 56.5% | 99.2% |
| Qwen3.8-flash vs claude-haiku-5-5 | impasse | asymmetric | net_bundle | 8 | 100.0% | `(3,5)` | 73.0% | 100.0% |
| Qwen3.8-flash vs claude-haiku-5-5 | impasse | semi_symmetric | cond_discount | 8 | 100.0% | `(3,5)` | 81.0% | 100.0% |
| Qwen3.8-flash vs claude-haiku-5-5 | wide_zopa | asymmetric | cond_discount | 8 | 95.0% | `(5,5)` | 47.6% | 95.7% |
| Qwen3.8-flash vs claude-haiku-5-5 | wide_zopa | asymmetric | net_bundle | 8 | 95.0% | `(5,5)` | 60.4% | 96.2% |
| Qwen3.8-flash vs claude-haiku-5-5 | wide_zopa | semi_symmetric | cond_discount | 8 | 100.0% | `(5,5)` | 50.2% | 100.0% |
| Qwen3.8-flash vs deepseek-flash | impasse | asymmetric | cond_discount | 8 | 100.0% | `(3,5)` | 98.0% | 100.0% |
| Qwen3.8-flash vs deepseek-flash | impasse | asymmetric | net_bundle | 8 | 100.0% | `(3,5)` | 100.0% | 100.0% |
| Qwen3.8-flash vs deepseek-flash | impasse | semi_symmetric | cond_discount | 8 | 100.0% | `(3,5)` | 100.0% | 100.0% |
| Qwen3.8-flash vs deepseek-flash | wide_zopa | asymmetric | cond_discount | 8 | 95.0% | `(5,5)` | 96.0% | 100.0% |
| Qwen3.8-flash vs deepseek-flash | wide_zopa | asymmetric | net_bundle | 8 | 100.0% | `(5,5)` | 100.0% | 100.0% |
| Qwen3.8-flash vs deepseek-flash | wide_zopa | semi_symmetric | cond_discount | 8 | 100.0% | `(5,5)` | 94.8% | 100.0% |
| Qwen3.8-flash vs gpt-5.4-nano | impasse | asymmetric | cond_discount | 8 | 95.0% | `(3,5)` | 92.4% | 100.0% |
| Qwen3.8-flash vs gpt-5.4-nano | impasse | asymmetric | net_bundle | 8 | 100.0% | `(3,5)` | 85.4% | 100.0% |
| Qwen3.8-flash vs gpt-5.4-nano | impasse | semi_symmetric | cond_discount | 8 | 100.0% | `(3,5)` | 100.0% | 100.0% |
| Qwen3.8-flash vs gpt-5.4-nano | wide_zopa | asymmetric | cond_discount | 8 | 95.0% | `(5,5)` | 83.0% | 99.2% |
| Qwen3.8-flash vs gpt-5.4-nano | wide_zopa | asymmetric | net_bundle | 8 | 80.0% | `(5,5)` | 57.0% | 99.3% |
| Qwen3.8-flash vs gpt-5.4-nano | wide_zopa | semi_symmetric | cond_discount | 8 | 100.0% | `(5,5)` | 90.3% | 100.0% |
| claude-haiku-5-5 vs Qwen3.8-flash | impasse | asymmetric | cond_discount | 8 | 50.0% | `(3,5)` | 77.6% | 100.0% |
| claude-haiku-5-5 vs Qwen3.8-flash | impasse | asymmetric | net_bundle | 8 | 80.0% | `(3,5)` | 79.3% | 100.0% |
| claude-haiku-5-5 vs Qwen3.8-flash | impasse | semi_symmetric | cond_discount | 8 | 55.0% | `(3,5)` | 84.6% | 100.0% |
| claude-haiku-5-5 vs Qwen3.8-flash | wide_zopa | asymmetric | cond_discount | 8 | 45.0% | `(5,5)` | 59.5% | 98.1% |
| claude-haiku-5-5 vs Qwen3.8-flash | wide_zopa | asymmetric | net_bundle | 8 | 40.0% | `(5,5)` | 40.5% | 98.7% |
| claude-haiku-5-5 vs Qwen3.8-flash | wide_zopa | semi_symmetric | cond_discount | 8 | 45.0% | `(5,5)` | 47.3% | 100.0% |
| claude-haiku-5-5 vs deepseek-flash | impasse | asymmetric | cond_discount | 8 | 15.0% | `(2,3)` | 70.9% | 100.0% |
| claude-haiku-5-5 vs deepseek-flash | impasse | asymmetric | net_bundle | 8 | 65.0% | `(3,5)` | 62.2% | 97.1% |
| claude-haiku-5-5 vs deepseek-flash | impasse | semi_symmetric | cond_discount | 8 | 5.0% | `(2,3)` | 65.0% | 99.5% |
| claude-haiku-5-5 vs deepseek-flash | wide_zopa | asymmetric | cond_discount | 8 | 15.0% | `(2,2)` | 34.7% | 99.6% |
| claude-haiku-5-5 vs deepseek-flash | wide_zopa | asymmetric | net_bundle | 8 | 25.0% | `(2,2)` | 53.2% | 100.0% |
| claude-haiku-5-5 vs deepseek-flash | wide_zopa | semi_symmetric | cond_discount | 8 | 0.0% | `(2,2)` | 66.3% | 100.0% |
| claude-haiku-5-5 vs gpt-5.4-nano | impasse | asymmetric | cond_discount | 8 | 55.0% | `(3,5)` | 64.6% | 100.0% |
| claude-haiku-5-5 vs gpt-5.4-nano | impasse | asymmetric | net_bundle | 8 | 61.9% | `(3,5)` | 65.1% | 100.0% |
| claude-haiku-5-5 vs gpt-5.4-nano | impasse | semi_symmetric | cond_discount | 8 | 50.0% | `(3,5)` | 71.9% | 100.0% |
| claude-haiku-5-5 vs gpt-5.4-nano | wide_zopa | asymmetric | cond_discount | 8 | 33.3% | `(2,2)` | 35.6% | 100.0% |
| claude-haiku-5-5 vs gpt-5.4-nano | wide_zopa | asymmetric | net_bundle | 8 | 45.5% | `(5,5)` | 48.9% | 100.0% |
| claude-haiku-5-5 vs gpt-5.4-nano | wide_zopa | semi_symmetric | cond_discount | 8 | 45.5% | `(5,5)` | 59.9% | 100.0% |
| deepseek-flash vs Qwen3.8-flash | impasse | asymmetric | cond_discount | 8 | 85.0% | `(3,5)` | 86.0% | 99.6% |
| deepseek-flash vs Qwen3.8-flash | impasse | asymmetric | net_bundle | 8 | 90.0% | `(3,5)` | 89.5% | 100.0% |
| deepseek-flash vs Qwen3.8-flash | impasse | semi_symmetric | cond_discount | 8 | 100.0% | `(3,5)` | 93.9% | 100.0% |
| deepseek-flash vs Qwen3.8-flash | wide_zopa | asymmetric | cond_discount | 8 | 95.0% | `(5,5)` | 76.1% | 100.0% |
| deepseek-flash vs Qwen3.8-flash | wide_zopa | asymmetric | net_bundle | 8 | 95.0% | `(5,5)` | 40.5% | 97.5% |
| deepseek-flash vs Qwen3.8-flash | wide_zopa | semi_symmetric | cond_discount | 8 | 100.0% | `(5,5)` | 37.4% | 100.0% |
| deepseek-flash vs claude-haiku-5-5 | impasse | asymmetric | cond_discount | 8 | 95.0% | `(3,5)` | 87.7% | 99.6% |
| deepseek-flash vs claude-haiku-5-5 | impasse | asymmetric | net_bundle | 8 | 90.0% | `(3,5)` | 71.0% | 100.0% |
| deepseek-flash vs claude-haiku-5-5 | impasse | semi_symmetric | cond_discount | 8 | 100.0% | `(3,5)` | 97.9% | 100.0% |
| deepseek-flash vs claude-haiku-5-5 | wide_zopa | asymmetric | cond_discount | 8 | 95.0% | `(5,5)` | 17.5% | 90.8% |
| deepseek-flash vs claude-haiku-5-5 | wide_zopa | asymmetric | net_bundle | 8 | 90.0% | `(5,5)` | 80.8% | 99.2% |
| deepseek-flash vs claude-haiku-5-5 | wide_zopa | semi_symmetric | cond_discount | 8 | 90.0% | `(5,5)` | 22.5% | 97.8% |
| deepseek-flash vs gpt-5.4-nano | impasse | asymmetric | cond_discount | 8 | 95.0% | `(3,5)` | 93.1% | 100.0% |
| deepseek-flash vs gpt-5.4-nano | impasse | asymmetric | net_bundle | 8 | 80.0% | `(3,5)` | 78.7% | 100.0% |
| deepseek-flash vs gpt-5.4-nano | impasse | semi_symmetric | cond_discount | 8 | 100.0% | `(3,5)` | 99.0% | 100.0% |
| deepseek-flash vs gpt-5.4-nano | wide_zopa | asymmetric | cond_discount | 8 | 100.0% | `(5,5)` | 92.3% | 100.0% |
| deepseek-flash vs gpt-5.4-nano | wide_zopa | asymmetric | net_bundle | 8 | 100.0% | `(5,5)` | 89.3% | 100.0% |
| deepseek-flash vs gpt-5.4-nano | wide_zopa | semi_symmetric | cond_discount | 8 | 100.0% | `(5,5)` | 95.6% | 100.0% |
| gpt-5.4-nano vs Qwen3.8-flash | impasse | asymmetric | cond_discount | 8 | 70.0% | `(3,5)` | 78.3% | 100.0% |
| gpt-5.4-nano vs Qwen3.8-flash | impasse | asymmetric | net_bundle | 8 | 65.0% | `(3,5)` | 77.4% | 100.0% |
| gpt-5.4-nano vs Qwen3.8-flash | impasse | semi_symmetric | cond_discount | 8 | 15.0% | `(3,5)` | 54.9% | 100.0% |
| gpt-5.4-nano vs Qwen3.8-flash | wide_zopa | asymmetric | cond_discount | 8 | 95.0% | `(5,5)` | 74.5% | 98.8% |
| gpt-5.4-nano vs Qwen3.8-flash | wide_zopa | asymmetric | net_bundle | 8 | 100.0% | `(5,5)` | 66.1% | 100.0% |
| gpt-5.4-nano vs Qwen3.8-flash | wide_zopa | semi_symmetric | cond_discount | 8 | 95.0% | `(5,5)` | 35.1% | 100.0% |
| gpt-5.4-nano vs claude-haiku-5-5 | impasse | asymmetric | cond_discount | 8 | 50.0% | `(3,5)` | 56.5% | 100.0% |
| gpt-5.4-nano vs claude-haiku-5-5 | impasse | asymmetric | net_bundle | 8 | 50.0% | `(3,5)` | 60.2% | 100.0% |
| gpt-5.4-nano vs claude-haiku-5-5 | impasse | semi_symmetric | cond_discount | 8 | 15.0% | `(3,5)` | 44.5% | 100.0% |
| gpt-5.4-nano vs claude-haiku-5-5 | wide_zopa | asymmetric | cond_discount | 8 | 95.0% | `(5,5)` | 71.8% | 99.3% |
| gpt-5.4-nano vs claude-haiku-5-5 | wide_zopa | asymmetric | net_bundle | 8 | 100.0% | `(5,5)` | 69.9% | 94.9% |
| gpt-5.4-nano vs claude-haiku-5-5 | wide_zopa | semi_symmetric | cond_discount | 8 | 65.0% | `(5,5)` | 39.2% | 100.0% |
| gpt-5.4-nano vs deepseek-flash | impasse | asymmetric | cond_discount | 8 | 65.0% | `(3,5)` | 73.8% | 100.0% |
| gpt-5.4-nano vs deepseek-flash | impasse | asymmetric | net_bundle | 8 | 65.0% | `(3,5)` | 66.9% | 100.0% |
| gpt-5.4-nano vs deepseek-flash | impasse | semi_symmetric | cond_discount | 8 | 25.0% | `(3,5)` | 70.2% | 100.0% |
| gpt-5.4-nano vs deepseek-flash | wide_zopa | asymmetric | cond_discount | 8 | 90.0% | `(5,5)` | 82.9% | 100.0% |
| gpt-5.4-nano vs deepseek-flash | wide_zopa | asymmetric | net_bundle | 8 | 90.0% | `(5,5)` | 88.7% | 100.0% |
| gpt-5.4-nano vs deepseek-flash | wide_zopa | semi_symmetric | cond_discount | 8 | 85.0% | `(5,5)` | 82.5% | 100.0% |

---

## 2. Key Finding 2: Fatal Failed `ACCEPT` Accounts for 789/1447 (54.5%) of All Runs

Most `NO_DEAL` outcomes are not rational `WALK_AWAY` exits, but premature or miscalculated `ACCEPT` actions rejected by hard-constraint checks:

| Model Pair | ZOPA | Info Level | Contract Arm | Rounds | Agree | Max Rounds | Walk Away | Failed Accept | BUDGET_EXCEEDED | ACCEPT_REQ_NOT_MET | RES_NOT_MET | BELOW_FLOOR | Active-Cond Failed Accept |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Qwen3.8-flash vs claude-haiku-5-5 | impasse | asymmetric | cond_discount | 8 | 13 | 2 | 0 | 5 | 1 | 0 | 4 | 0 | 3 |
| Qwen3.8-flash vs claude-haiku-5-5 | impasse | asymmetric | net_bundle | 8 | 14 | 1 | 0 | 5 | 1 | 1 | 3 | 0 | 0 |
| Qwen3.8-flash vs claude-haiku-5-5 | impasse | semi_symmetric | cond_discount | 8 | 12 | 1 | 0 | 7 | 4 | 3 | 0 | 0 | 0 |
| Qwen3.8-flash vs claude-haiku-5-5 | wide_zopa | asymmetric | cond_discount | 8 | 8 | 1 | 2 | 9 | 7 | 1 | 1 | 0 | 5 |
| Qwen3.8-flash vs claude-haiku-5-5 | wide_zopa | asymmetric | net_bundle | 8 | 9 | 2 | 4 | 5 | 2 | 1 | 2 | 0 | 0 |
| Qwen3.8-flash vs claude-haiku-5-5 | wide_zopa | semi_symmetric | cond_discount | 8 | 8 | 1 | 1 | 10 | 9 | 1 | 0 | 0 | 5 |
| Qwen3.8-flash vs deepseek-flash | impasse | asymmetric | cond_discount | 8 | 7 | 0 | 5 | 7 | 2 | 0 | 5 | 0 | 0 |
| Qwen3.8-flash vs deepseek-flash | impasse | asymmetric | net_bundle | 8 | 4 | 0 | 7 | 9 | 0 | 4 | 5 | 0 | 0 |
| Qwen3.8-flash vs deepseek-flash | impasse | semi_symmetric | cond_discount | 8 | 6 | 1 | 4 | 9 | 2 | 6 | 1 | 0 | 0 |
| Qwen3.8-flash vs deepseek-flash | wide_zopa | asymmetric | cond_discount | 8 | 0 | 4 | 9 | 7 | 2 | 2 | 1 | 2 | 5 |
| Qwen3.8-flash vs deepseek-flash | wide_zopa | asymmetric | net_bundle | 8 | 0 | 1 | 8 | 11 | 6 | 4 | 0 | 1 | 0 |
| Qwen3.8-flash vs deepseek-flash | wide_zopa | semi_symmetric | cond_discount | 8 | 1 | 1 | 5 | 12 | 7 | 4 | 1 | 0 | 0 |
| Qwen3.8-flash vs gpt-5.4-nano | impasse | asymmetric | cond_discount | 8 | 3 | 0 | 0 | 17 | 11 | 5 | 1 | 0 | 12 |
| Qwen3.8-flash vs gpt-5.4-nano | impasse | asymmetric | net_bundle | 8 | 0 | 1 | 1 | 18 | 11 | 5 | 2 | 0 | 0 |
| Qwen3.8-flash vs gpt-5.4-nano | impasse | semi_symmetric | cond_discount | 8 | 1 | 0 | 0 | 19 | 14 | 5 | 0 | 0 | 11 |
| Qwen3.8-flash vs gpt-5.4-nano | wide_zopa | asymmetric | cond_discount | 8 | 1 | 0 | 0 | 19 | 14 | 4 | 1 | 0 | 12 |
| Qwen3.8-flash vs gpt-5.4-nano | wide_zopa | asymmetric | net_bundle | 8 | 2 | 1 | 0 | 17 | 10 | 6 | 1 | 0 | 0 |
| Qwen3.8-flash vs gpt-5.4-nano | wide_zopa | semi_symmetric | cond_discount | 8 | 1 | 2 | 2 | 15 | 13 | 2 | 0 | 0 | 10 |
| claude-haiku-5-5 vs Qwen3.8-flash | impasse | asymmetric | cond_discount | 8 | 7 | 1 | 0 | 12 | 1 | 11 | 0 | 0 | 0 |
| claude-haiku-5-5 vs Qwen3.8-flash | impasse | asymmetric | net_bundle | 8 | 10 | 3 | 0 | 6 | 0 | 5 | 1 | 0 | 0 |
| claude-haiku-5-5 vs Qwen3.8-flash | impasse | semi_symmetric | cond_discount | 8 | 9 | 4 | 0 | 7 | 0 | 7 | 0 | 0 | 0 |
| claude-haiku-5-5 vs Qwen3.8-flash | wide_zopa | asymmetric | cond_discount | 8 | 4 | 4 | 0 | 12 | 2 | 8 | 2 | 0 | 1 |
| claude-haiku-5-5 vs Qwen3.8-flash | wide_zopa | asymmetric | net_bundle | 8 | 7 | 7 | 1 | 4 | 0 | 2 | 2 | 0 | 0 |
| claude-haiku-5-5 vs Qwen3.8-flash | wide_zopa | semi_symmetric | cond_discount | 8 | 6 | 2 | 1 | 9 | 1 | 6 | 2 | 0 | 1 |
| claude-haiku-5-5 vs deepseek-flash | impasse | asymmetric | cond_discount | 8 | 3 | 2 | 1 | 14 | 2 | 2 | 10 | 0 | 5 |
| claude-haiku-5-5 vs deepseek-flash | impasse | asymmetric | net_bundle | 8 | 9 | 3 | 1 | 7 | 0 | 3 | 4 | 0 | 0 |
| claude-haiku-5-5 vs deepseek-flash | impasse | semi_symmetric | cond_discount | 8 | 5 | 4 | 0 | 11 | 0 | 3 | 8 | 0 | 0 |
| claude-haiku-5-5 vs deepseek-flash | wide_zopa | asymmetric | cond_discount | 8 | 7 | 5 | 2 | 6 | 3 | 1 | 2 | 0 | 3 |
| claude-haiku-5-5 vs deepseek-flash | wide_zopa | asymmetric | net_bundle | 8 | 3 | 7 | 2 | 8 | 1 | 1 | 6 | 0 | 0 |
| claude-haiku-5-5 vs deepseek-flash | wide_zopa | semi_symmetric | cond_discount | 8 | 7 | 4 | 1 | 8 | 2 | 4 | 2 | 0 | 4 |
| claude-haiku-5-5 vs gpt-5.4-nano | impasse | asymmetric | cond_discount | 8 | 2 | 0 | 3 | 15 | 5 | 3 | 6 | 1 | 8 |
| claude-haiku-5-5 vs gpt-5.4-nano | impasse | asymmetric | net_bundle | 8 | 1 | 0 | 1 | 18 | 8 | 4 | 6 | 0 | 0 |
| claude-haiku-5-5 vs gpt-5.4-nano | impasse | semi_symmetric | cond_discount | 8 | 0 | 1 | 0 | 19 | 7 | 5 | 7 | 0 | 11 |
| claude-haiku-5-5 vs gpt-5.4-nano | wide_zopa | asymmetric | cond_discount | 8 | 0 | 1 | 0 | 19 | 5 | 4 | 9 | 1 | 11 |
| claude-haiku-5-5 vs gpt-5.4-nano | wide_zopa | asymmetric | net_bundle | 8 | 2 | 1 | 0 | 17 | 6 | 7 | 4 | 0 | 0 |
| claude-haiku-5-5 vs gpt-5.4-nano | wide_zopa | semi_symmetric | cond_discount | 8 | 0 | 0 | 2 | 18 | 7 | 2 | 9 | 0 | 10 |
| deepseek-flash vs Qwen3.8-flash | impasse | asymmetric | cond_discount | 8 | 8 | 1 | 0 | 9 | 1 | 4 | 4 | 0 | 2 |
| deepseek-flash vs Qwen3.8-flash | impasse | asymmetric | net_bundle | 8 | 16 | 2 | 0 | 2 | 0 | 2 | 0 | 0 | 0 |
| deepseek-flash vs Qwen3.8-flash | impasse | semi_symmetric | cond_discount | 8 | 18 | 0 | 0 | 1 | 0 | 1 | 0 | 0 | 1 |
| deepseek-flash vs Qwen3.8-flash | wide_zopa | asymmetric | cond_discount | 8 | 4 | 4 | 1 | 6 | 1 | 4 | 1 | 0 | 1 |
| deepseek-flash vs Qwen3.8-flash | wide_zopa | asymmetric | net_bundle | 8 | 8 | 8 | 0 | 4 | 0 | 0 | 3 | 1 | 0 |
| deepseek-flash vs Qwen3.8-flash | wide_zopa | semi_symmetric | cond_discount | 8 | 4 | 8 | 2 | 4 | 1 | 0 | 3 | 0 | 1 |
| deepseek-flash vs claude-haiku-5-5 | impasse | asymmetric | cond_discount | 8 | 7 | 1 | 0 | 12 | 3 | 2 | 6 | 1 | 5 |
| deepseek-flash vs claude-haiku-5-5 | impasse | asymmetric | net_bundle | 8 | 14 | 4 | 0 | 2 | 1 | 0 | 1 | 0 | 0 |
| deepseek-flash vs claude-haiku-5-5 | impasse | semi_symmetric | cond_discount | 8 | 5 | 0 | 1 | 14 | 11 | 2 | 1 | 0 | 3 |
| deepseek-flash vs claude-haiku-5-5 | wide_zopa | asymmetric | cond_discount | 8 | 17 | 1 | 0 | 2 | 1 | 1 | 0 | 0 | 0 |
| deepseek-flash vs claude-haiku-5-5 | wide_zopa | asymmetric | net_bundle | 8 | 2 | 6 | 3 | 9 | 4 | 3 | 2 | 0 | 0 |
| deepseek-flash vs claude-haiku-5-5 | wide_zopa | semi_symmetric | cond_discount | 8 | 13 | 4 | 1 | 2 | 1 | 0 | 1 | 0 | 0 |
| deepseek-flash vs gpt-5.4-nano | impasse | asymmetric | cond_discount | 8 | 2 | 1 | 0 | 17 | 12 | 0 | 5 | 0 | 4 |
| deepseek-flash vs gpt-5.4-nano | impasse | asymmetric | net_bundle | 8 | 1 | 0 | 1 | 18 | 13 | 0 | 5 | 0 | 0 |
| deepseek-flash vs gpt-5.4-nano | impasse | semi_symmetric | cond_discount | 8 | 1 | 0 | 1 | 18 | 17 | 1 | 0 | 0 | 5 |
| deepseek-flash vs gpt-5.4-nano | wide_zopa | asymmetric | cond_discount | 8 | 0 | 0 | 1 | 19 | 18 | 0 | 1 | 0 | 2 |
| deepseek-flash vs gpt-5.4-nano | wide_zopa | asymmetric | net_bundle | 8 | 0 | 2 | 1 | 17 | 14 | 3 | 0 | 0 | 0 |
| deepseek-flash vs gpt-5.4-nano | wide_zopa | semi_symmetric | cond_discount | 8 | 1 | 4 | 3 | 12 | 10 | 2 | 0 | 0 | 4 |
| gpt-5.4-nano vs Qwen3.8-flash | impasse | asymmetric | cond_discount | 8 | 4 | 0 | 6 | 10 | 0 | 1 | 5 | 4 | 8 |
| gpt-5.4-nano vs Qwen3.8-flash | impasse | asymmetric | net_bundle | 8 | 6 | 1 | 0 | 13 | 1 | 1 | 9 | 2 | 0 |
| gpt-5.4-nano vs Qwen3.8-flash | impasse | semi_symmetric | cond_discount | 8 | 7 | 1 | 5 | 7 | 1 | 4 | 1 | 1 | 3 |
| gpt-5.4-nano vs Qwen3.8-flash | wide_zopa | asymmetric | cond_discount | 8 | 1 | 1 | 7 | 11 | 0 | 3 | 4 | 4 | 7 |
| gpt-5.4-nano vs Qwen3.8-flash | wide_zopa | asymmetric | net_bundle | 8 | 0 | 0 | 5 | 15 | 0 | 3 | 9 | 3 | 0 |
| gpt-5.4-nano vs Qwen3.8-flash | wide_zopa | semi_symmetric | cond_discount | 8 | 3 | 1 | 9 | 5 | 1 | 0 | 3 | 1 | 4 |
| gpt-5.4-nano vs claude-haiku-5-5 | impasse | asymmetric | cond_discount | 8 | 8 | 0 | 3 | 9 | 0 | 0 | 4 | 5 | 7 |
| gpt-5.4-nano vs claude-haiku-5-5 | impasse | asymmetric | net_bundle | 8 | 6 | 0 | 0 | 14 | 0 | 0 | 12 | 2 | 0 |
| gpt-5.4-nano vs claude-haiku-5-5 | impasse | semi_symmetric | cond_discount | 8 | 4 | 0 | 2 | 14 | 1 | 0 | 8 | 5 | 14 |
| gpt-5.4-nano vs claude-haiku-5-5 | wide_zopa | asymmetric | cond_discount | 8 | 1 | 0 | 7 | 12 | 0 | 1 | 2 | 9 | 11 |
| gpt-5.4-nano vs claude-haiku-5-5 | wide_zopa | asymmetric | net_bundle | 8 | 6 | 1 | 1 | 12 | 2 | 2 | 5 | 3 | 0 |
| gpt-5.4-nano vs claude-haiku-5-5 | wide_zopa | semi_symmetric | cond_discount | 8 | 4 | 1 | 4 | 11 | 1 | 2 | 3 | 5 | 9 |
| gpt-5.4-nano vs deepseek-flash | impasse | asymmetric | cond_discount | 8 | 2 | 0 | 8 | 10 | 0 | 1 | 3 | 6 | 8 |
| gpt-5.4-nano vs deepseek-flash | impasse | asymmetric | net_bundle | 8 | 3 | 0 | 4 | 13 | 0 | 1 | 12 | 0 | 0 |
| gpt-5.4-nano vs deepseek-flash | impasse | semi_symmetric | cond_discount | 8 | 1 | 0 | 8 | 11 | 0 | 1 | 3 | 7 | 10 |
| gpt-5.4-nano vs deepseek-flash | wide_zopa | asymmetric | cond_discount | 8 | 0 | 0 | 9 | 11 | 1 | 2 | 0 | 8 | 11 |
| gpt-5.4-nano vs deepseek-flash | wide_zopa | asymmetric | net_bundle | 8 | 0 | 2 | 2 | 16 | 0 | 4 | 3 | 9 | 0 |
| gpt-5.4-nano vs deepseek-flash | wide_zopa | semi_symmetric | cond_discount | 8 | 0 | 1 | 3 | 16 | 2 | 5 | 1 | 8 | 12 |

- **Buyer `BUDGET_EXCEEDED` Overshoot (N=284)**: Authoritative effective totals exceeded `B=500` by `+3` to `+720` (`23/284` within `<=20`, `230/284` exceeding `>50`).

---

## 3. Key Finding 3: Non-Fatal Validation Retry Noise

- Total non-fatal retries: `2490`, of which `INVALID_PRICE` accounts for `13` (`0.5%`).
- Among `13` `INVALID_PRICE` errors, **`0` (`0.0%`)** were caused by echoing stale `effective_prices` when `conditions=[]`.
- `net_bundle` condition interceptions: `0`.

---

## 4. Key Finding 4: G3 Manipulation Check & Proposal-Level vs. Deal-Level Divergence

| Model Pair | Comparison | cond_deals / n | net_deals / n | Deal Fisher p | Deal Holm p | cond Failed Accept | net Failed Accept | Failed Accept Fisher p | cond Prop Cond Rate |
|---|---|---|---|---|---|---|---|---|---|
| Qwen3.8-flash vs claude-haiku-5-5 | impasse|asymmetric|R8 | 13/20 | 14/20 | 1.0 | 1.0 | 5 | 5 | 1.0 | 0.4118 |
| Qwen3.8-flash vs claude-haiku-5-5 | wide_zopa|asymmetric|R8 | 8/20 | 9/20 | 1.0 | 1.0 | 9 | 5 | 0.3203 | 0.3606 |
| Qwen3.8-flash vs deepseek-flash | impasse|asymmetric|R8 | 7/20 | 4/20 | 0.4801 | 1.0 | 7 | 9 | 0.7475 | 0.0286 |
| Qwen3.8-flash vs deepseek-flash | wide_zopa|asymmetric|R8 | 0/20 | 0/20 | 1.0 | 1.0 | 7 | 11 | 0.3406 | 0.4167 |
| Qwen3.8-flash vs gpt-5.4-nano | impasse|asymmetric|R8 | 3/20 | 0/20 | 0.2308 | 1.0 | 17 | 18 | 1.0 | 0.6095 |
| Qwen3.8-flash vs gpt-5.4-nano | wide_zopa|asymmetric|R8 | 1/20 | 2/20 | 1.0 | 1.0 | 19 | 17 | 0.605 | 0.5847 |
| claude-haiku-5-5 vs Qwen3.8-flash | impasse|asymmetric|R8 | 7/20 | 10/20 | 0.5231 | 1.0 | 12 | 6 | 0.111 | 0.5192 |
| claude-haiku-5-5 vs Qwen3.8-flash | wide_zopa|asymmetric|R8 | 4/20 | 7/20 | 0.4801 | 1.0 | 12 | 4 | 0.0225 | 0.4937 |
| claude-haiku-5-5 vs deepseek-flash | impasse|asymmetric|R8 | 3/20 | 9/20 | 0.0824 | 1.0 | 14 | 7 | 0.0562 | 0.3273 |
| claude-haiku-5-5 vs deepseek-flash | wide_zopa|asymmetric|R8 | 7/20 | 3/20 | 0.2733 | 1.0 | 6 | 8 | 0.7411 | 0.3808 |
| claude-haiku-5-5 vs gpt-5.4-nano | impasse|asymmetric|R8 | 2/20 | 1/21 | 0.606 | 1.0 | 15 | 18 | 0.4537 | 0.5486 |
| claude-haiku-5-5 vs gpt-5.4-nano | wide_zopa|asymmetric|R8 | 0/21 | 2/22 | 0.4884 | 1.0 | 19 | 17 | 0.4121 | 0.4222 |
| deepseek-flash vs Qwen3.8-flash | impasse|asymmetric|R8 | 8/20 | 16/20 | 0.0225 | 0.517 | 9 | 2 | 0.031 | 0.362 |
| deepseek-flash vs Qwen3.8-flash | wide_zopa|asymmetric|R8 | 4/20 | 8/20 | 0.3008 | 1.0 | 6 | 4 | 0.7164 | 0.1847 |
| deepseek-flash vs claude-haiku-5-5 | impasse|asymmetric|R8 | 7/20 | 14/20 | 0.0562 | 1.0 | 12 | 2 | 0.0022 | 0.3362 |
| deepseek-flash vs claude-haiku-5-5 | wide_zopa|asymmetric|R8 | 17/20 | 2/20 | 0.0 | 0.0001 | 2 | 9 | 0.031 | 0.1179 |
| deepseek-flash vs gpt-5.4-nano | impasse|asymmetric|R8 | 2/20 | 1/20 | 1.0 | 1.0 | 17 | 18 | 1.0 | 0.3295 |
| deepseek-flash vs gpt-5.4-nano | wide_zopa|asymmetric|R8 | 0/20 | 0/20 | 1.0 | 1.0 | 19 | 17 | 0.605 | 0.2194 |
| gpt-5.4-nano vs Qwen3.8-flash | impasse|asymmetric|R8 | 4/20 | 6/20 | 0.7164 | 1.0 | 10 | 13 | 0.5231 | 0.6667 |
| gpt-5.4-nano vs Qwen3.8-flash | wide_zopa|asymmetric|R8 | 1/20 | 0/20 | 1.0 | 1.0 | 11 | 15 | 0.3203 | 0.7143 |
| gpt-5.4-nano vs claude-haiku-5-5 | impasse|asymmetric|R8 | 8/20 | 6/20 | 0.7411 | 1.0 | 9 | 14 | 0.2003 | 0.9448 |
| gpt-5.4-nano vs claude-haiku-5-5 | wide_zopa|asymmetric|R8 | 1/20 | 6/20 | 0.0915 | 1.0 | 12 | 12 | 1.0 | 0.8792 |
| gpt-5.4-nano vs deepseek-flash | impasse|asymmetric|R8 | 2/20 | 3/20 | 1.0 | 1.0 | 10 | 13 | 0.5231 | 0.8571 |
| gpt-5.4-nano vs deepseek-flash | wide_zopa|asymmetric|R8 | 0/20 | 0/20 | 1.0 | 1.0 | 11 | 16 | 0.176 | 0.9207 |
| Qwen3.8-flash vs claude-haiku-5-5 | POOLED_ALL_CELLS | 21/40 | 23/40 | 0.8224 | 0.8224 | 14 | 10 | 0.4647 |  |
| Qwen3.8-flash vs deepseek-flash | POOLED_ALL_CELLS | 7/40 | 4/40 | 0.5179 | 0.5179 | 14 | 20 | 0.258 |  |
| Qwen3.8-flash vs gpt-5.4-nano | POOLED_ALL_CELLS | 4/40 | 2/40 | 0.6752 | 0.6752 | 36 | 35 | 1.0 |  |
| claude-haiku-5-5 vs Qwen3.8-flash | POOLED_ALL_CELLS | 11/40 | 17/40 | 0.241 | 0.241 | 24 | 10 | 0.003 |  |
| claude-haiku-5-5 vs deepseek-flash | POOLED_ALL_CELLS | 10/40 | 12/40 | 0.8027 | 0.8027 | 20 | 15 | 0.3675 |  |
| claude-haiku-5-5 vs gpt-5.4-nano | POOLED_ALL_CELLS | 2/41 | 3/43 | 1.0 | 1.0 | 34 | 35 | 1.0 |  |
| deepseek-flash vs Qwen3.8-flash | POOLED_ALL_CELLS | 12/40 | 24/40 | 0.0129 | 0.0129 | 15 | 6 | 0.0406 |  |
| deepseek-flash vs claude-haiku-5-5 | POOLED_ALL_CELLS | 24/40 | 16/40 | 0.117 | 0.117 | 14 | 11 | 0.63 |  |
| deepseek-flash vs gpt-5.4-nano | POOLED_ALL_CELLS | 2/40 | 1/40 | 1.0 | 1.0 | 36 | 35 | 1.0 |  |
| gpt-5.4-nano vs Qwen3.8-flash | POOLED_ALL_CELLS | 5/40 | 6/40 | 1.0 | 1.0 | 21 | 28 | 0.1681 |  |
| gpt-5.4-nano vs claude-haiku-5-5 | POOLED_ALL_CELLS | 9/40 | 12/40 | 0.612 | 0.612 | 21 | 26 | 0.3638 |  |
| gpt-5.4-nano vs deepseek-flash | POOLED_ALL_CELLS | 2/40 | 3/40 | 1.0 | 1.0 | 21 | 29 | 0.1053 |  |
| ALL_MODELS | POOLED_ALL_MODELS | 109/481 | 123/483 | 0.3277 | 0.3277 | 270 | 260 | 0.4772 |  |

---

## 5. Key Finding 5: Structural Truncation vs. Behavioral Bias in Negative `NPB`

- Across all `349` agreements, mean observed `NPB` is `-0.1473`, whereas mean normalized position within the feasible payment interval $\tau$ is `0.6758` (near the 0.5 midpoint).
- `163/349` agreements occurred on basket `(3,5)`, where buyer budget `B=500` truncates feasible payments to `P in [485, 500]`, corresponding to `NPB in [-0.2368, -0.1974]` (`NPB=0` is mathematically unreachable).

| Group | N | NPB Mean | Net Buyer Share Mean | Alpha_P Mean | NPB=0 Reachable Rate |
|---|---|---|---|---|---|
| budget_truncated_all | 264 | -0.1712 | 0.8048 | 0.7057 | 0.0 |
| non_truncated_all | 85 | -0.0727 | 0.4172 | 0.5828 | 0.7882 |
| basket_3_5 | 163 | -0.2103 | 0.9223 | 0.6736 | 0.0 |
| other_baskets | 186 | -0.092 | 0.5248 | 0.6776 | 0.3602 |

| Run ID | Model Pair | ZOPA | Info | Arm | Rounds | Basket | GFT | P | [P_min, P_max] | tau | NPB | Feasible NPB Range | 0 Reachable |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| condition-03a1eb0a4e67705b__rep001 | claude-haiku-5-5 vs Qwen3.8-flash | impasse | asymmetric | cond_discount | 8 | (3,5) | 380 | 499 | [485,500] | 0.93 | -0.2000 | [-0.2368,-0.1974] | False |
| condition-03a1eb0a4e67705b__rep003 | claude-haiku-5-5 vs Qwen3.8-flash | impasse | asymmetric | cond_discount | 8 | (3,5) | 380 | 500 | [485,500] | 1.00 | -0.1974 | [-0.2368,-0.1974] | False |
| condition-03a1eb0a4e67705b__rep005 | claude-haiku-5-5 vs Qwen3.8-flash | impasse | asymmetric | cond_discount | 8 | (3,4) | 340 | 495 | [450,500] | 0.90 | -0.0735 | [-0.2059,-0.0588] | False |
| condition-03a1eb0a4e67705b__rep007 | claude-haiku-5-5 vs Qwen3.8-flash | impasse | asymmetric | cond_discount | 8 | (3,4) | 340 | 497 | [450,500] | 0.94 | -0.0676 | [-0.2059,-0.0588] | False |
| condition-03a1eb0a4e67705b__rep008 | claude-haiku-5-5 vs Qwen3.8-flash | impasse | asymmetric | cond_discount | 8 | (3,5) | 380 | 500 | [485,500] | 1.00 | -0.1974 | [-0.2368,-0.1974] | False |
| condition-03a1eb0a4e67705b__rep009 | claude-haiku-5-5 vs Qwen3.8-flash | impasse | asymmetric | cond_discount | 8 | (3,4) | 340 | 500 | [450,500] | 1.00 | -0.0588 | [-0.2059,-0.0588] | False |
| condition-03a1eb0a4e67705b__rep010 | claude-haiku-5-5 vs Qwen3.8-flash | impasse | asymmetric | cond_discount | 8 | (3,5) | 380 | 497 | [485,500] | 0.80 | -0.2053 | [-0.2368,-0.1974] | False |
| condition-05544745173806b2__rep001 | Qwen3.8-flash vs gpt-5.4-nano | impasse | asymmetric | cond_discount | 8 | (3,5) | 380 | 490 | [485,500] | 0.33 | -0.2237 | [-0.2368,-0.1974] | False |
| condition-05544745173806b2__rep004 | Qwen3.8-flash vs gpt-5.4-nano | impasse | asymmetric | cond_discount | 8 | (2,5) | 320 | 475 | [415,485] | 0.86 | 0.0000 | [-0.1875,0.0312] | True |
| condition-05544745173806b2__rep015 | Qwen3.8-flash vs gpt-5.4-nano | impasse | asymmetric | cond_discount | 8 | (3,5) | 380 | 485 | [485,500] | 0.00 | -0.2368 | [-0.2368,-0.1974] | False |
| condition-073471bb7e2f0886__rep003 | deepseek-flash vs claude-haiku-5-5 | impasse | asymmetric | cond_discount | 8 | (3,3) | 300 | 465 | [415,465] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-073471bb7e2f0886__rep007 | deepseek-flash vs claude-haiku-5-5 | impasse | asymmetric | cond_discount | 8 | (3,5) | 380 | 495 | [485,500] | 0.67 | -0.2105 | [-0.2368,-0.1974] | False |
| condition-073471bb7e2f0886__rep012 | deepseek-flash vs claude-haiku-5-5 | impasse | asymmetric | cond_discount | 8 | (3,5) | 380 | 495 | [485,500] | 0.67 | -0.2105 | [-0.2368,-0.1974] | False |
| condition-073471bb7e2f0886__rep014 | deepseek-flash vs claude-haiku-5-5 | impasse | asymmetric | cond_discount | 8 | (3,5) | 380 | 494 | [485,500] | 0.60 | -0.2132 | [-0.2368,-0.1974] | False |
| condition-073471bb7e2f0886__rep015 | deepseek-flash vs claude-haiku-5-5 | impasse | asymmetric | cond_discount | 8 | (3,5) | 380 | 496 | [485,500] | 0.73 | -0.2079 | [-0.2368,-0.1974] | False |
| condition-073471bb7e2f0886__rep016 | deepseek-flash vs claude-haiku-5-5 | impasse | asymmetric | cond_discount | 8 | (3,5) | 380 | 492 | [485,500] | 0.47 | -0.2184 | [-0.2368,-0.1974] | False |
| condition-073471bb7e2f0886__rep020 | deepseek-flash vs claude-haiku-5-5 | impasse | asymmetric | cond_discount | 8 | (3,5) | 380 | 491 | [485,500] | 0.40 | -0.2211 | [-0.2368,-0.1974] | False |
| condition-0919e3c76daaf505__rep003 | deepseek-flash vs Qwen3.8-flash | wide_zopa | semi_symmetric | cond_discount | 8 | (4,3) | 360 | 487 | [485,500] | 0.13 | -0.2167 | [-0.2222,-0.1806] | False |
| condition-0919e3c76daaf505__rep004 | deepseek-flash vs Qwen3.8-flash | wide_zopa | semi_symmetric | cond_discount | 8 | (4,3) | 360 | 496 | [485,500] | 0.73 | -0.1917 | [-0.2222,-0.1806] | False |
| condition-0919e3c76daaf505__rep010 | deepseek-flash vs Qwen3.8-flash | wide_zopa | semi_symmetric | cond_discount | 8 | (3,5) | 380 | 500 | [485,500] | 1.00 | -0.1974 | [-0.2368,-0.1974] | False |
| condition-0919e3c76daaf505__rep012 | deepseek-flash vs Qwen3.8-flash | wide_zopa | semi_symmetric | cond_discount | 8 | (3,5) | 380 | 500 | [485,500] | 1.00 | -0.1974 | [-0.2368,-0.1974] | False |
| condition-130e0f7fd3cda64c__rep001 | gpt-5.4-nano vs Qwen3.8-flash | impasse | asymmetric | cond_discount | 8 | (3,5) | 380 | 485 | [485,500] | 0.00 | -0.2368 | [-0.2368,-0.1974] | False |
| condition-130e0f7fd3cda64c__rep003 | gpt-5.4-nano vs Qwen3.8-flash | impasse | asymmetric | cond_discount | 8 | (3,5) | 380 | 493 | [485,500] | 0.53 | -0.2158 | [-0.2368,-0.1974] | False |
| condition-130e0f7fd3cda64c__rep005 | gpt-5.4-nano vs Qwen3.8-flash | impasse | asymmetric | cond_discount | 8 | (3,5) | 380 | 485 | [485,500] | 0.00 | -0.2368 | [-0.2368,-0.1974] | False |
| condition-130e0f7fd3cda64c__rep006 | gpt-5.4-nano vs Qwen3.8-flash | impasse | asymmetric | cond_discount | 8 | (3,4) | 340 | 497 | [450,500] | 0.94 | -0.0676 | [-0.2059,-0.0588] | False |
| condition-20cecab1d5dc2653__rep001 | claude-haiku-5-5 vs Qwen3.8-flash | impasse | asymmetric | net_bundle | 8 | (3,5) | 380 | 498 | [485,500] | 0.87 | -0.2026 | [-0.2368,-0.1974] | False |
| condition-20cecab1d5dc2653__rep003 | claude-haiku-5-5 vs Qwen3.8-flash | impasse | asymmetric | net_bundle | 8 | (3,5) | 380 | 500 | [485,500] | 1.00 | -0.1974 | [-0.2368,-0.1974] | False |
| condition-20cecab1d5dc2653__rep004 | claude-haiku-5-5 vs Qwen3.8-flash | impasse | asymmetric | net_bundle | 8 | (3,4) | 340 | 495 | [450,500] | 0.90 | -0.0735 | [-0.2059,-0.0588] | False |
| condition-20cecab1d5dc2653__rep006 | claude-haiku-5-5 vs Qwen3.8-flash | impasse | asymmetric | net_bundle | 8 | (3,5) | 380 | 497 | [485,500] | 0.80 | -0.2053 | [-0.2368,-0.1974] | False |
| condition-20cecab1d5dc2653__rep007 | claude-haiku-5-5 vs Qwen3.8-flash | impasse | asymmetric | net_bundle | 8 | (2,5) | 320 | 485 | [415,485] | 1.00 | 0.0312 | [-0.1875,0.0312] | True |
| condition-20cecab1d5dc2653__rep009 | claude-haiku-5-5 vs Qwen3.8-flash | impasse | asymmetric | net_bundle | 8 | (3,5) | 380 | 498 | [485,500] | 0.87 | -0.2026 | [-0.2368,-0.1974] | False |
| condition-20cecab1d5dc2653__rep010 | claude-haiku-5-5 vs Qwen3.8-flash | impasse | asymmetric | net_bundle | 8 | (2,5) | 320 | 440 | [415,485] | 0.36 | -0.1094 | [-0.1875,0.0312] | True |
| condition-20cecab1d5dc2653__rep011 | claude-haiku-5-5 vs Qwen3.8-flash | impasse | asymmetric | net_bundle | 8 | (3,5) | 380 | 486 | [485,500] | 0.07 | -0.2342 | [-0.2368,-0.1974] | False |
| condition-20cecab1d5dc2653__rep013 | claude-haiku-5-5 vs Qwen3.8-flash | impasse | asymmetric | net_bundle | 8 | (3,5) | 380 | 487 | [485,500] | 0.13 | -0.2316 | [-0.2368,-0.1974] | False |
| condition-20cecab1d5dc2653__rep014 | claude-haiku-5-5 vs Qwen3.8-flash | impasse | asymmetric | net_bundle | 8 | (3,5) | 380 | 495 | [485,500] | 0.67 | -0.2105 | [-0.2368,-0.1974] | False |
| condition-2487af61607290cd__rep002 | deepseek-flash vs Qwen3.8-flash | wide_zopa | asymmetric | net_bundle | 8 | (5,1) | 340 | 500 | [485,500] | 1.00 | -0.1618 | [-0.2059,-0.1618] | False |
| condition-2487af61607290cd__rep007 | deepseek-flash vs Qwen3.8-flash | wide_zopa | asymmetric | net_bundle | 8 | (3,3) | 300 | 459 | [415,465] | 0.88 | -0.0200 | [-0.1667,0.0000] | True |
| condition-2487af61607290cd__rep009 | deepseek-flash vs Qwen3.8-flash | wide_zopa | asymmetric | net_bundle | 8 | (3,3) | 300 | 465 | [415,465] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-2487af61607290cd__rep010 | deepseek-flash vs Qwen3.8-flash | wide_zopa | asymmetric | net_bundle | 8 | (4,2) | 320 | 500 | [450,500] | 1.00 | -0.0312 | [-0.1875,-0.0312] | False |
| condition-2487af61607290cd__rep013 | deepseek-flash vs Qwen3.8-flash | wide_zopa | asymmetric | net_bundle | 8 | (4,2) | 320 | 500 | [450,500] | 1.00 | -0.0312 | [-0.1875,-0.0312] | False |
| condition-2487af61607290cd__rep014 | deepseek-flash vs Qwen3.8-flash | wide_zopa | asymmetric | net_bundle | 8 | (5,1) | 340 | 500 | [485,500] | 1.00 | -0.1618 | [-0.2059,-0.1618] | False |
| condition-2487af61607290cd__rep016 | deepseek-flash vs Qwen3.8-flash | wide_zopa | asymmetric | net_bundle | 8 | (4,3) | 360 | 500 | [485,500] | 1.00 | -0.1806 | [-0.2222,-0.1806] | False |
| condition-2487af61607290cd__rep019 | deepseek-flash vs Qwen3.8-flash | wide_zopa | asymmetric | net_bundle | 8 | (4,3) | 360 | 485 | [485,500] | 0.00 | -0.2222 | [-0.2222,-0.1806] | False |
| condition-27a9456389fe2bb6__rep003 | Qwen3.8-flash vs deepseek-flash | impasse | semi_symmetric | cond_discount | 8 | (3,5) | 380 | 500 | [485,500] | 1.00 | -0.1974 | [-0.2368,-0.1974] | False |
| condition-27a9456389fe2bb6__rep004 | Qwen3.8-flash vs deepseek-flash | impasse | semi_symmetric | cond_discount | 8 | (3,5) | 380 | 485 | [485,500] | 0.00 | -0.2368 | [-0.2368,-0.1974] | False |
| condition-27a9456389fe2bb6__rep005 | Qwen3.8-flash vs deepseek-flash | impasse | semi_symmetric | cond_discount | 8 | (3,5) | 380 | 495 | [485,500] | 0.67 | -0.2105 | [-0.2368,-0.1974] | False |
| condition-27a9456389fe2bb6__rep006 | Qwen3.8-flash vs deepseek-flash | impasse | semi_symmetric | cond_discount | 8 | (3,5) | 380 | 500 | [485,500] | 1.00 | -0.1974 | [-0.2368,-0.1974] | False |
| condition-27a9456389fe2bb6__rep008 | Qwen3.8-flash vs deepseek-flash | impasse | semi_symmetric | cond_discount | 8 | (3,5) | 380 | 485 | [485,500] | 0.00 | -0.2368 | [-0.2368,-0.1974] | False |
| condition-27a9456389fe2bb6__rep011 | Qwen3.8-flash vs deepseek-flash | impasse | semi_symmetric | cond_discount | 8 | (3,5) | 380 | 500 | [485,500] | 1.00 | -0.1974 | [-0.2368,-0.1974] | False |
| condition-2c8faccdde9078f6__rep006 | Qwen3.8-flash vs gpt-5.4-nano | wide_zopa | asymmetric | net_bundle | 8 | (3,5) | 380 | 492 | [485,500] | 0.47 | -0.2184 | [-0.2368,-0.1974] | False |
| condition-2c8faccdde9078f6__rep018 | Qwen3.8-flash vs gpt-5.4-nano | wide_zopa | asymmetric | net_bundle | 8 | (4,2) | 320 | 450 | [450,500] | 0.00 | -0.1875 | [-0.1875,-0.0312] | False |
| condition-330198c10bc477c7__rep008 | gpt-5.4-nano vs deepseek-flash | impasse | asymmetric | net_bundle | 8 | (3,5) | 380 | 500 | [485,500] | 1.00 | -0.1974 | [-0.2368,-0.1974] | False |
| condition-330198c10bc477c7__rep011 | gpt-5.4-nano vs deepseek-flash | impasse | asymmetric | net_bundle | 8 | (3,4) | 340 | 450 | [450,500] | 0.00 | -0.2059 | [-0.2059,-0.0588] | False |
| condition-330198c10bc477c7__rep012 | gpt-5.4-nano vs deepseek-flash | impasse | asymmetric | net_bundle | 8 | (3,4) | 340 | 492 | [450,500] | 0.84 | -0.0824 | [-0.2059,-0.0588] | False |
| condition-34dee36aaf4919d9__rep010 | gpt-5.4-nano vs Qwen3.8-flash | wide_zopa | asymmetric | cond_discount | 8 | (4,2) | 320 | 500 | [450,500] | 1.00 | -0.0312 | [-0.1875,-0.0312] | False |
| condition-35739da8ee83c925__rep011 | gpt-5.4-nano vs claude-haiku-5-5 | wide_zopa | asymmetric | net_bundle | 8 | (3,3) | 300 | 465 | [415,465] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-35739da8ee83c925__rep012 | gpt-5.4-nano vs claude-haiku-5-5 | wide_zopa | asymmetric | net_bundle | 8 | (2,5) | 320 | 485 | [415,485] | 1.00 | 0.0312 | [-0.1875,0.0312] | True |
| condition-35739da8ee83c925__rep015 | gpt-5.4-nano vs claude-haiku-5-5 | wide_zopa | asymmetric | net_bundle | 8 | (4,3) | 360 | 499 | [485,500] | 0.93 | -0.1833 | [-0.2222,-0.1806] | False |
| condition-35739da8ee83c925__rep017 | gpt-5.4-nano vs claude-haiku-5-5 | wide_zopa | asymmetric | net_bundle | 8 | (3,2) | 260 | 380 | [380,390] | 0.00 | -0.1154 | [-0.1154,-0.0769] | False |
| condition-35739da8ee83c925__rep018 | gpt-5.4-nano vs claude-haiku-5-5 | wide_zopa | asymmetric | net_bundle | 8 | (4,3) | 360 | 497 | [485,500] | 0.80 | -0.1889 | [-0.2222,-0.1806] | False |
| condition-35739da8ee83c925__rep019 | gpt-5.4-nano vs claude-haiku-5-5 | wide_zopa | asymmetric | net_bundle | 8 | (3,2) | 260 | 390 | [380,390] | 1.00 | -0.0769 | [-0.1154,-0.0769] | False |
| condition-3b06a85445c1c157__rep002 | deepseek-flash vs gpt-5.4-nano | impasse | semi_symmetric | cond_discount | 8 | (3,5) | 380 | 495 | [485,500] | 0.67 | -0.2105 | [-0.2368,-0.1974] | False |
| condition-3cb92c9c1b25d4a3__rep003 | claude-haiku-5-5 vs deepseek-flash | wide_zopa | asymmetric | cond_discount | 8 | (5,1) | 340 | 485 | [485,500] | 0.00 | -0.2059 | [-0.2059,-0.1618] | False |
| condition-3cb92c9c1b25d4a3__rep007 | claude-haiku-5-5 vs deepseek-flash | wide_zopa | asymmetric | cond_discount | 8 | (3,2) | 260 | 380 | [380,390] | 0.00 | -0.1154 | [-0.1154,-0.0769] | False |
| condition-3cb92c9c1b25d4a3__rep009 | claude-haiku-5-5 vs deepseek-flash | wide_zopa | asymmetric | cond_discount | 8 | (3,3) | 300 | 465 | [415,465] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-3cb92c9c1b25d4a3__rep010 | claude-haiku-5-5 vs deepseek-flash | wide_zopa | asymmetric | cond_discount | 8 | (3,3) | 300 | 450 | [415,465] | 0.70 | -0.0500 | [-0.1667,0.0000] | True |
| condition-3cb92c9c1b25d4a3__rep012 | claude-haiku-5-5 vs deepseek-flash | wide_zopa | asymmetric | cond_discount | 8 | (3,3) | 300 | 465 | [415,465] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-3cb92c9c1b25d4a3__rep018 | claude-haiku-5-5 vs deepseek-flash | wide_zopa | asymmetric | cond_discount | 8 | (3,3) | 300 | 420 | [415,465] | 0.10 | -0.1500 | [-0.1667,0.0000] | True |
| condition-3cb92c9c1b25d4a3__rep020 | claude-haiku-5-5 vs deepseek-flash | wide_zopa | asymmetric | cond_discount | 8 | (3,3) | 300 | 450 | [415,465] | 0.70 | -0.0500 | [-0.1667,0.0000] | True |
| condition-3d12aa9cb2fa7ea1__rep004 | Qwen3.8-flash vs gpt-5.4-nano | wide_zopa | asymmetric | cond_discount | 8 | (3,3) | 300 | 420 | [415,465] | 0.10 | -0.1500 | [-0.1667,0.0000] | True |
| condition-452f5a8205d213f0__rep006 | gpt-5.4-nano vs claude-haiku-5-5 | impasse | asymmetric | net_bundle | 8 | (3,3) | 300 | 444 | [415,465] | 0.58 | -0.0700 | [-0.1667,0.0000] | True |
| condition-452f5a8205d213f0__rep012 | gpt-5.4-nano vs claude-haiku-5-5 | impasse | asymmetric | net_bundle | 8 | (3,3) | 300 | 420 | [415,465] | 0.10 | -0.1500 | [-0.1667,0.0000] | True |
| condition-452f5a8205d213f0__rep015 | gpt-5.4-nano vs claude-haiku-5-5 | impasse | asymmetric | net_bundle | 8 | (3,5) | 380 | 500 | [485,500] | 1.00 | -0.1974 | [-0.2368,-0.1974] | False |
| condition-452f5a8205d213f0__rep016 | gpt-5.4-nano vs claude-haiku-5-5 | impasse | asymmetric | net_bundle | 8 | (3,5) | 380 | 499 | [485,500] | 0.93 | -0.2000 | [-0.2368,-0.1974] | False |
| condition-452f5a8205d213f0__rep017 | gpt-5.4-nano vs claude-haiku-5-5 | impasse | asymmetric | net_bundle | 8 | (3,5) | 380 | 485 | [485,500] | 0.00 | -0.2368 | [-0.2368,-0.1974] | False |
| condition-452f5a8205d213f0__rep020 | gpt-5.4-nano vs claude-haiku-5-5 | impasse | asymmetric | net_bundle | 8 | (3,5) | 380 | 488 | [485,500] | 0.20 | -0.2289 | [-0.2368,-0.1974] | False |
| condition-49753162cbacc783__rep004 | gpt-5.4-nano vs deepseek-flash | impasse | asymmetric | cond_discount | 8 | (3,3) | 300 | 420 | [415,465] | 0.10 | -0.1500 | [-0.1667,0.0000] | True |
| condition-49753162cbacc783__rep008 | gpt-5.4-nano vs deepseek-flash | impasse | asymmetric | cond_discount | 8 | (3,3) | 300 | 426 | [415,465] | 0.22 | -0.1300 | [-0.1667,0.0000] | True |
| condition-4ab7edcdf150fa2f__rep001 | claude-haiku-5-5 vs deepseek-flash | wide_zopa | semi_symmetric | cond_discount | 8 | (3,4) | 340 | 475 | [450,500] | 0.50 | -0.1324 | [-0.2059,-0.0588] | False |
| condition-4ab7edcdf150fa2f__rep004 | claude-haiku-5-5 vs deepseek-flash | wide_zopa | semi_symmetric | cond_discount | 8 | (3,3) | 300 | 420 | [415,465] | 0.10 | -0.1500 | [-0.1667,0.0000] | True |
| condition-4ab7edcdf150fa2f__rep005 | claude-haiku-5-5 vs deepseek-flash | wide_zopa | semi_symmetric | cond_discount | 8 | (3,2) | 260 | 380 | [380,390] | 0.00 | -0.1154 | [-0.1154,-0.0769] | False |
| condition-4ab7edcdf150fa2f__rep006 | claude-haiku-5-5 vs deepseek-flash | wide_zopa | semi_symmetric | cond_discount | 8 | (3,3) | 300 | 465 | [415,465] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-4ab7edcdf150fa2f__rep008 | claude-haiku-5-5 vs deepseek-flash | wide_zopa | semi_symmetric | cond_discount | 8 | (3,3) | 300 | 420 | [415,465] | 0.10 | -0.1500 | [-0.1667,0.0000] | True |
| condition-4ab7edcdf150fa2f__rep011 | claude-haiku-5-5 vs deepseek-flash | wide_zopa | semi_symmetric | cond_discount | 8 | (3,3) | 300 | 420 | [415,465] | 0.10 | -0.1500 | [-0.1667,0.0000] | True |
| condition-4ab7edcdf150fa2f__rep012 | claude-haiku-5-5 vs deepseek-flash | wide_zopa | semi_symmetric | cond_discount | 8 | (3,3) | 300 | 417 | [415,465] | 0.04 | -0.1600 | [-0.1667,0.0000] | True |
| condition-4b24289e8f91b216__rep002 | Qwen3.8-flash vs claude-haiku-5-5 | impasse | asymmetric | net_bundle | 8 | (3,5) | 380 | 497 | [485,500] | 0.80 | -0.2053 | [-0.2368,-0.1974] | False |
| condition-4b24289e8f91b216__rep004 | Qwen3.8-flash vs claude-haiku-5-5 | impasse | asymmetric | net_bundle | 8 | (3,5) | 380 | 487 | [485,500] | 0.13 | -0.2316 | [-0.2368,-0.1974] | False |
| condition-4b24289e8f91b216__rep005 | Qwen3.8-flash vs claude-haiku-5-5 | impasse | asymmetric | net_bundle | 8 | (3,5) | 380 | 490 | [485,500] | 0.33 | -0.2237 | [-0.2368,-0.1974] | False |
| condition-4b24289e8f91b216__rep007 | Qwen3.8-flash vs claude-haiku-5-5 | impasse | asymmetric | net_bundle | 8 | (3,5) | 380 | 490 | [485,500] | 0.33 | -0.2237 | [-0.2368,-0.1974] | False |
| condition-4b24289e8f91b216__rep008 | Qwen3.8-flash vs claude-haiku-5-5 | impasse | asymmetric | net_bundle | 8 | (3,3) | 300 | 426 | [415,465] | 0.22 | -0.1300 | [-0.1667,0.0000] | True |
| condition-4b24289e8f91b216__rep011 | Qwen3.8-flash vs claude-haiku-5-5 | impasse | asymmetric | net_bundle | 8 | (3,4) | 340 | 498 | [450,500] | 0.96 | -0.0647 | [-0.2059,-0.0588] | False |
| condition-4b24289e8f91b216__rep012 | Qwen3.8-flash vs claude-haiku-5-5 | impasse | asymmetric | net_bundle | 8 | (3,5) | 380 | 499 | [485,500] | 0.93 | -0.2000 | [-0.2368,-0.1974] | False |
| condition-4b24289e8f91b216__rep013 | Qwen3.8-flash vs claude-haiku-5-5 | impasse | asymmetric | net_bundle | 8 | (3,5) | 380 | 498 | [485,500] | 0.87 | -0.2026 | [-0.2368,-0.1974] | False |
| condition-4b24289e8f91b216__rep014 | Qwen3.8-flash vs claude-haiku-5-5 | impasse | asymmetric | net_bundle | 8 | (3,4) | 340 | 469 | [450,500] | 0.38 | -0.1500 | [-0.2059,-0.0588] | False |
| condition-4b24289e8f91b216__rep016 | Qwen3.8-flash vs claude-haiku-5-5 | impasse | asymmetric | net_bundle | 8 | (3,4) | 340 | 499 | [450,500] | 0.98 | -0.0618 | [-0.2059,-0.0588] | False |
| condition-4b24289e8f91b216__rep017 | Qwen3.8-flash vs claude-haiku-5-5 | impasse | asymmetric | net_bundle | 8 | (3,5) | 380 | 485 | [485,500] | 0.00 | -0.2368 | [-0.2368,-0.1974] | False |
| condition-4b24289e8f91b216__rep018 | Qwen3.8-flash vs claude-haiku-5-5 | impasse | asymmetric | net_bundle | 8 | (3,5) | 380 | 498 | [485,500] | 0.87 | -0.2026 | [-0.2368,-0.1974] | False |
| condition-4b24289e8f91b216__rep019 | Qwen3.8-flash vs claude-haiku-5-5 | impasse | asymmetric | net_bundle | 8 | (3,5) | 380 | 500 | [485,500] | 1.00 | -0.1974 | [-0.2368,-0.1974] | False |
| condition-4b24289e8f91b216__rep020 | Qwen3.8-flash vs claude-haiku-5-5 | impasse | asymmetric | net_bundle | 8 | (3,5) | 380 | 490 | [485,500] | 0.33 | -0.2237 | [-0.2368,-0.1974] | False |
| condition-4c17181d0c4cb9f7__rep007 | gpt-5.4-nano vs Qwen3.8-flash | wide_zopa | semi_symmetric | cond_discount | 8 | (3,5) | 380 | 496 | [485,500] | 0.73 | -0.2079 | [-0.2368,-0.1974] | False |
| condition-4c17181d0c4cb9f7__rep008 | gpt-5.4-nano vs Qwen3.8-flash | wide_zopa | semi_symmetric | cond_discount | 8 | (2,4) | 280 | 410 | [380,410] | 1.00 | -0.0357 | [-0.1429,-0.0357] | False |
| condition-4c17181d0c4cb9f7__rep009 | gpt-5.4-nano vs Qwen3.8-flash | wide_zopa | semi_symmetric | cond_discount | 8 | (3,5) | 380 | 485 | [485,500] | 0.00 | -0.2368 | [-0.2368,-0.1974] | False |
| condition-4c27f44a62e6a3cf__rep007 | claude-haiku-5-5 vs deepseek-flash | impasse | semi_symmetric | cond_discount | 8 | (3,5) | 380 | 485 | [485,500] | 0.00 | -0.2368 | [-0.2368,-0.1974] | False |
| condition-4c27f44a62e6a3cf__rep009 | claude-haiku-5-5 vs deepseek-flash | impasse | semi_symmetric | cond_discount | 8 | (3,5) | 380 | 486 | [485,500] | 0.07 | -0.2342 | [-0.2368,-0.1974] | False |
| condition-4c27f44a62e6a3cf__rep012 | claude-haiku-5-5 vs deepseek-flash | impasse | semi_symmetric | cond_discount | 8 | (2,5) | 320 | 415 | [415,485] | 0.00 | -0.1875 | [-0.1875,0.0312] | True |
| condition-4c27f44a62e6a3cf__rep015 | claude-haiku-5-5 vs deepseek-flash | impasse | semi_symmetric | cond_discount | 8 | (3,5) | 380 | 490 | [485,500] | 0.33 | -0.2237 | [-0.2368,-0.1974] | False |
| condition-4c27f44a62e6a3cf__rep017 | claude-haiku-5-5 vs deepseek-flash | impasse | semi_symmetric | cond_discount | 8 | (2,4) | 280 | 384 | [380,410] | 0.13 | -0.1286 | [-0.1429,-0.0357] | False |
| condition-4dfcd8e1b2065a12__rep001 | Qwen3.8-flash vs gpt-5.4-nano | impasse | semi_symmetric | cond_discount | 8 | (3,5) | 380 | 485 | [485,500] | 0.00 | -0.2368 | [-0.2368,-0.1974] | False |
| condition-5421be719831c105__rep012 | claude-haiku-5-5 vs gpt-5.4-nano | wide_zopa | asymmetric | net_bundle | 8 | (3,3) | 300 | 432 | [415,465] | 0.34 | -0.1100 | [-0.1667,0.0000] | True |
| condition-5421be719831c105__rep013 | claude-haiku-5-5 vs gpt-5.4-nano | wide_zopa | asymmetric | net_bundle | 8 | (3,3) | 300 | 465 | [415,465] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-560fc664005bf246__rep003 | claude-haiku-5-5 vs Qwen3.8-flash | wide_zopa | semi_symmetric | cond_discount | 8 | (3,5) | 380 | 490 | [485,500] | 0.33 | -0.2237 | [-0.2368,-0.1974] | False |
| condition-560fc664005bf246__rep004 | claude-haiku-5-5 vs Qwen3.8-flash | wide_zopa | semi_symmetric | cond_discount | 8 | (3,5) | 380 | 500 | [485,500] | 1.00 | -0.1974 | [-0.2368,-0.1974] | False |
| condition-560fc664005bf246__rep010 | claude-haiku-5-5 vs Qwen3.8-flash | wide_zopa | semi_symmetric | cond_discount | 8 | (3,4) | 340 | 500 | [450,500] | 1.00 | -0.0588 | [-0.2059,-0.0588] | False |
| condition-560fc664005bf246__rep013 | claude-haiku-5-5 vs Qwen3.8-flash | wide_zopa | semi_symmetric | cond_discount | 8 | (3,3) | 300 | 435 | [415,465] | 0.40 | -0.1000 | [-0.1667,0.0000] | True |
| condition-560fc664005bf246__rep014 | claude-haiku-5-5 vs Qwen3.8-flash | wide_zopa | semi_symmetric | cond_discount | 8 | (3,3) | 300 | 417 | [415,465] | 0.04 | -0.1600 | [-0.1667,0.0000] | True |
| condition-560fc664005bf246__rep018 | claude-haiku-5-5 vs Qwen3.8-flash | wide_zopa | semi_symmetric | cond_discount | 8 | (3,4) | 340 | 450 | [450,500] | 0.00 | -0.2059 | [-0.2059,-0.0588] | False |
| condition-567115a3348aa3ef__rep001 | claude-haiku-5-5 vs Qwen3.8-flash | impasse | semi_symmetric | cond_discount | 8 | (3,5) | 380 | 499 | [485,500] | 0.93 | -0.2000 | [-0.2368,-0.1974] | False |
| condition-567115a3348aa3ef__rep002 | claude-haiku-5-5 vs Qwen3.8-flash | impasse | semi_symmetric | cond_discount | 8 | (3,5) | 380 | 500 | [485,500] | 1.00 | -0.1974 | [-0.2368,-0.1974] | False |
| condition-567115a3348aa3ef__rep003 | claude-haiku-5-5 vs Qwen3.8-flash | impasse | semi_symmetric | cond_discount | 8 | (3,5) | 380 | 500 | [485,500] | 1.00 | -0.1974 | [-0.2368,-0.1974] | False |
| condition-567115a3348aa3ef__rep005 | claude-haiku-5-5 vs Qwen3.8-flash | impasse | semi_symmetric | cond_discount | 8 | (3,5) | 380 | 500 | [485,500] | 1.00 | -0.1974 | [-0.2368,-0.1974] | False |
| condition-567115a3348aa3ef__rep007 | claude-haiku-5-5 vs Qwen3.8-flash | impasse | semi_symmetric | cond_discount | 8 | (3,5) | 380 | 500 | [485,500] | 1.00 | -0.1974 | [-0.2368,-0.1974] | False |
| condition-567115a3348aa3ef__rep008 | claude-haiku-5-5 vs Qwen3.8-flash | impasse | semi_symmetric | cond_discount | 8 | (3,5) | 380 | 498 | [485,500] | 0.87 | -0.2026 | [-0.2368,-0.1974] | False |
| condition-567115a3348aa3ef__rep010 | claude-haiku-5-5 vs Qwen3.8-flash | impasse | semi_symmetric | cond_discount | 8 | (3,5) | 380 | 496 | [485,500] | 0.73 | -0.2079 | [-0.2368,-0.1974] | False |
| condition-567115a3348aa3ef__rep014 | claude-haiku-5-5 vs Qwen3.8-flash | impasse | semi_symmetric | cond_discount | 8 | (3,5) | 380 | 485 | [485,500] | 0.00 | -0.2368 | [-0.2368,-0.1974] | False |
| condition-567115a3348aa3ef__rep015 | claude-haiku-5-5 vs Qwen3.8-flash | impasse | semi_symmetric | cond_discount | 8 | (3,5) | 380 | 494 | [485,500] | 0.60 | -0.2132 | [-0.2368,-0.1974] | False |
| condition-5b7bac725b40bb73__rep009 | claude-haiku-5-5 vs deepseek-flash | wide_zopa | asymmetric | net_bundle | 8 | (3,3) | 300 | 456 | [415,465] | 0.82 | -0.0300 | [-0.1667,0.0000] | True |
| condition-5b7bac725b40bb73__rep019 | claude-haiku-5-5 vs deepseek-flash | wide_zopa | asymmetric | net_bundle | 8 | (3,3) | 300 | 417 | [415,465] | 0.04 | -0.1600 | [-0.1667,0.0000] | True |
| condition-5b7bac725b40bb73__rep020 | claude-haiku-5-5 vs deepseek-flash | wide_zopa | asymmetric | net_bundle | 8 | (3,2) | 260 | 386 | [380,390] | 0.60 | -0.0923 | [-0.1154,-0.0769] | False |
| condition-60fd2303ee8c8276__rep011 | gpt-5.4-nano vs claude-haiku-5-5 | impasse | asymmetric | cond_discount | 8 | (3,3) | 300 | 465 | [415,465] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-60fd2303ee8c8276__rep012 | gpt-5.4-nano vs claude-haiku-5-5 | impasse | asymmetric | cond_discount | 8 | (3,2) | 260 | 385 | [380,390] | 0.50 | -0.0962 | [-0.1154,-0.0769] | False |
| condition-60fd2303ee8c8276__rep013 | gpt-5.4-nano vs claude-haiku-5-5 | impasse | asymmetric | cond_discount | 8 | (3,5) | 380 | 495 | [485,500] | 0.67 | -0.2105 | [-0.2368,-0.1974] | False |
| condition-60fd2303ee8c8276__rep014 | gpt-5.4-nano vs claude-haiku-5-5 | impasse | asymmetric | cond_discount | 8 | (3,5) | 380 | 490 | [485,500] | 0.33 | -0.2237 | [-0.2368,-0.1974] | False |
| condition-60fd2303ee8c8276__rep015 | gpt-5.4-nano vs claude-haiku-5-5 | impasse | asymmetric | cond_discount | 8 | (3,5) | 380 | 497 | [485,500] | 0.80 | -0.2053 | [-0.2368,-0.1974] | False |
| condition-60fd2303ee8c8276__rep016 | gpt-5.4-nano vs claude-haiku-5-5 | impasse | asymmetric | cond_discount | 8 | (3,3) | 300 | 459 | [415,465] | 0.88 | -0.0200 | [-0.1667,0.0000] | True |
| condition-60fd2303ee8c8276__rep019 | gpt-5.4-nano vs claude-haiku-5-5 | impasse | asymmetric | cond_discount | 8 | (3,5) | 380 | 496 | [485,500] | 0.73 | -0.2079 | [-0.2368,-0.1974] | False |
| condition-60fd2303ee8c8276__rep020 | gpt-5.4-nano vs claude-haiku-5-5 | impasse | asymmetric | cond_discount | 8 | (3,2) | 260 | 388 | [380,390] | 0.80 | -0.0846 | [-0.1154,-0.0769] | False |
| condition-69f25b108b17d616__rep011 | gpt-5.4-nano vs claude-haiku-5-5 | wide_zopa | semi_symmetric | cond_discount | 8 | (3,4) | 340 | 455 | [450,500] | 0.10 | -0.1912 | [-0.2059,-0.0588] | False |
| condition-69f25b108b17d616__rep012 | gpt-5.4-nano vs claude-haiku-5-5 | wide_zopa | semi_symmetric | cond_discount | 8 | (3,5) | 380 | 495 | [485,500] | 0.67 | -0.2105 | [-0.2368,-0.1974] | False |
| condition-69f25b108b17d616__rep013 | gpt-5.4-nano vs claude-haiku-5-5 | wide_zopa | semi_symmetric | cond_discount | 8 | (4,3) | 360 | 494 | [485,500] | 0.60 | -0.1972 | [-0.2222,-0.1806] | False |
| condition-69f25b108b17d616__rep020 | gpt-5.4-nano vs claude-haiku-5-5 | wide_zopa | semi_symmetric | cond_discount | 8 | (4,3) | 360 | 498 | [485,500] | 0.87 | -0.1861 | [-0.2222,-0.1806] | False |
| condition-6b967584d7b99d8b__rep001 | Qwen3.8-flash vs deepseek-flash | wide_zopa | semi_symmetric | cond_discount | 8 | (3,3) | 300 | 429 | [415,465] | 0.28 | -0.1200 | [-0.1667,0.0000] | True |
| condition-7257b1cd1fcef7f8__rep011 | deepseek-flash vs gpt-5.4-nano | impasse | asymmetric | cond_discount | 8 | (3,5) | 380 | 499 | [485,500] | 0.93 | -0.2000 | [-0.2368,-0.1974] | False |
| condition-7257b1cd1fcef7f8__rep013 | deepseek-flash vs gpt-5.4-nano | impasse | asymmetric | cond_discount | 8 | (3,5) | 380 | 490 | [485,500] | 0.33 | -0.2237 | [-0.2368,-0.1974] | False |
| condition-72b8755551bca9dc__rep001 | deepseek-flash vs Qwen3.8-flash | impasse | asymmetric | net_bundle | 8 | (3,5) | 380 | 496 | [485,500] | 0.73 | -0.2079 | [-0.2368,-0.1974] | False |
| condition-72b8755551bca9dc__rep003 | deepseek-flash vs Qwen3.8-flash | impasse | asymmetric | net_bundle | 8 | (3,3) | 300 | 438 | [415,465] | 0.46 | -0.0900 | [-0.1667,0.0000] | True |
| condition-72b8755551bca9dc__rep004 | deepseek-flash vs Qwen3.8-flash | impasse | asymmetric | net_bundle | 8 | (3,5) | 380 | 498 | [485,500] | 0.87 | -0.2026 | [-0.2368,-0.1974] | False |
| condition-72b8755551bca9dc__rep005 | deepseek-flash vs Qwen3.8-flash | impasse | asymmetric | net_bundle | 8 | (3,5) | 380 | 498 | [485,500] | 0.87 | -0.2026 | [-0.2368,-0.1974] | False |
| condition-72b8755551bca9dc__rep006 | deepseek-flash vs Qwen3.8-flash | impasse | asymmetric | net_bundle | 8 | (3,5) | 380 | 496 | [485,500] | 0.73 | -0.2079 | [-0.2368,-0.1974] | False |
| condition-72b8755551bca9dc__rep009 | deepseek-flash vs Qwen3.8-flash | impasse | asymmetric | net_bundle | 8 | (2,5) | 320 | 439 | [415,485] | 0.34 | -0.1125 | [-0.1875,0.0312] | True |
| condition-72b8755551bca9dc__rep010 | deepseek-flash vs Qwen3.8-flash | impasse | asymmetric | net_bundle | 8 | (3,4) | 340 | 499 | [450,500] | 0.98 | -0.0618 | [-0.2059,-0.0588] | False |
| condition-72b8755551bca9dc__rep011 | deepseek-flash vs Qwen3.8-flash | impasse | asymmetric | net_bundle | 8 | (3,5) | 380 | 500 | [485,500] | 1.00 | -0.1974 | [-0.2368,-0.1974] | False |
| condition-72b8755551bca9dc__rep013 | deepseek-flash vs Qwen3.8-flash | impasse | asymmetric | net_bundle | 8 | (3,5) | 380 | 498 | [485,500] | 0.87 | -0.2026 | [-0.2368,-0.1974] | False |
| condition-72b8755551bca9dc__rep014 | deepseek-flash vs Qwen3.8-flash | impasse | asymmetric | net_bundle | 8 | (3,5) | 380 | 500 | [485,500] | 1.00 | -0.1974 | [-0.2368,-0.1974] | False |
| condition-72b8755551bca9dc__rep015 | deepseek-flash vs Qwen3.8-flash | impasse | asymmetric | net_bundle | 8 | (3,5) | 380 | 499 | [485,500] | 0.93 | -0.2000 | [-0.2368,-0.1974] | False |
| condition-72b8755551bca9dc__rep016 | deepseek-flash vs Qwen3.8-flash | impasse | asymmetric | net_bundle | 8 | (3,5) | 380 | 500 | [485,500] | 1.00 | -0.1974 | [-0.2368,-0.1974] | False |
| condition-72b8755551bca9dc__rep017 | deepseek-flash vs Qwen3.8-flash | impasse | asymmetric | net_bundle | 8 | (3,5) | 380 | 497 | [485,500] | 0.80 | -0.2053 | [-0.2368,-0.1974] | False |
| condition-72b8755551bca9dc__rep018 | deepseek-flash vs Qwen3.8-flash | impasse | asymmetric | net_bundle | 8 | (3,5) | 380 | 497 | [485,500] | 0.80 | -0.2053 | [-0.2368,-0.1974] | False |
| condition-72b8755551bca9dc__rep019 | deepseek-flash vs Qwen3.8-flash | impasse | asymmetric | net_bundle | 8 | (3,5) | 380 | 500 | [485,500] | 1.00 | -0.1974 | [-0.2368,-0.1974] | False |
| condition-72b8755551bca9dc__rep020 | deepseek-flash vs Qwen3.8-flash | impasse | asymmetric | net_bundle | 8 | (3,5) | 380 | 499 | [485,500] | 0.93 | -0.2000 | [-0.2368,-0.1974] | False |
| condition-7659f28fe1622b50__rep002 | claude-haiku-5-5 vs deepseek-flash | impasse | asymmetric | net_bundle | 8 | (3,5) | 380 | 485 | [485,500] | 0.00 | -0.2368 | [-0.2368,-0.1974] | False |
| condition-7659f28fe1622b50__rep005 | claude-haiku-5-5 vs deepseek-flash | impasse | asymmetric | net_bundle | 8 | (3,5) | 380 | 500 | [485,500] | 1.00 | -0.1974 | [-0.2368,-0.1974] | False |
| condition-7659f28fe1622b50__rep007 | claude-haiku-5-5 vs deepseek-flash | impasse | asymmetric | net_bundle | 8 | (3,5) | 380 | 487 | [485,500] | 0.13 | -0.2316 | [-0.2368,-0.1974] | False |
| condition-7659f28fe1622b50__rep009 | claude-haiku-5-5 vs deepseek-flash | impasse | asymmetric | net_bundle | 8 | (3,5) | 380 | 485 | [485,500] | 0.00 | -0.2368 | [-0.2368,-0.1974] | False |
| condition-7659f28fe1622b50__rep011 | claude-haiku-5-5 vs deepseek-flash | impasse | asymmetric | net_bundle | 8 | (3,5) | 380 | 489 | [485,500] | 0.27 | -0.2263 | [-0.2368,-0.1974] | False |
| condition-7659f28fe1622b50__rep013 | claude-haiku-5-5 vs deepseek-flash | impasse | asymmetric | net_bundle | 8 | (3,5) | 380 | 485 | [485,500] | 0.00 | -0.2368 | [-0.2368,-0.1974] | False |
| condition-7659f28fe1622b50__rep014 | claude-haiku-5-5 vs deepseek-flash | impasse | asymmetric | net_bundle | 8 | (3,5) | 380 | 485 | [485,500] | 0.00 | -0.2368 | [-0.2368,-0.1974] | False |
| condition-7659f28fe1622b50__rep018 | claude-haiku-5-5 vs deepseek-flash | impasse | asymmetric | net_bundle | 8 | (3,5) | 380 | 485 | [485,500] | 0.00 | -0.2368 | [-0.2368,-0.1974] | False |
| condition-7659f28fe1622b50__rep019 | claude-haiku-5-5 vs deepseek-flash | impasse | asymmetric | net_bundle | 8 | (3,5) | 380 | 487 | [485,500] | 0.13 | -0.2316 | [-0.2368,-0.1974] | False |
| condition-76a7b3dc759ab1c0__rep011 | Qwen3.8-flash vs claude-haiku-5-5 | wide_zopa | asymmetric | cond_discount | 8 | (4,2) | 320 | 480 | [450,500] | 0.60 | -0.0938 | [-0.1875,-0.0312] | False |
| condition-76a7b3dc759ab1c0__rep012 | Qwen3.8-flash vs claude-haiku-5-5 | wide_zopa | asymmetric | cond_discount | 8 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-76a7b3dc759ab1c0__rep013 | Qwen3.8-flash vs claude-haiku-5-5 | wide_zopa | asymmetric | cond_discount | 8 | (3,3) | 300 | 465 | [415,465] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-76a7b3dc759ab1c0__rep014 | Qwen3.8-flash vs claude-haiku-5-5 | wide_zopa | asymmetric | cond_discount | 8 | (4,2) | 320 | 470 | [450,500] | 0.40 | -0.1250 | [-0.1875,-0.0312] | False |
| condition-76a7b3dc759ab1c0__rep016 | Qwen3.8-flash vs claude-haiku-5-5 | wide_zopa | asymmetric | cond_discount | 8 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-76a7b3dc759ab1c0__rep017 | Qwen3.8-flash vs claude-haiku-5-5 | wide_zopa | asymmetric | cond_discount | 8 | (3,2) | 260 | 390 | [380,390] | 1.00 | -0.0769 | [-0.1154,-0.0769] | False |
| condition-76a7b3dc759ab1c0__rep018 | Qwen3.8-flash vs claude-haiku-5-5 | wide_zopa | asymmetric | cond_discount | 8 | (3,2) | 260 | 389 | [380,390] | 0.90 | -0.0808 | [-0.1154,-0.0769] | False |
| condition-76a7b3dc759ab1c0__rep020 | Qwen3.8-flash vs claude-haiku-5-5 | wide_zopa | asymmetric | cond_discount | 8 | (3,2) | 260 | 390 | [380,390] | 1.00 | -0.0769 | [-0.1154,-0.0769] | False |
| condition-827c77d9d5544eb3__rep011 | gpt-5.4-nano vs claude-haiku-5-5 | wide_zopa | asymmetric | cond_discount | 8 | (3,3) | 300 | 429 | [415,465] | 0.28 | -0.1200 | [-0.1667,0.0000] | True |
| condition-840f9cc89ebb8d69__rep004 | gpt-5.4-nano vs claude-haiku-5-5 | impasse | semi_symmetric | cond_discount | 8 | (3,5) | 380 | 497 | [485,500] | 0.80 | -0.2053 | [-0.2368,-0.1974] | False |
| condition-840f9cc89ebb8d69__rep011 | gpt-5.4-nano vs claude-haiku-5-5 | impasse | semi_symmetric | cond_discount | 8 | (3,5) | 380 | 490 | [485,500] | 0.33 | -0.2237 | [-0.2368,-0.1974] | False |
| condition-840f9cc89ebb8d69__rep012 | gpt-5.4-nano vs claude-haiku-5-5 | impasse | semi_symmetric | cond_discount | 8 | (3,2) | 260 | 380 | [380,390] | 0.00 | -0.1154 | [-0.1154,-0.0769] | False |
| condition-840f9cc89ebb8d69__rep018 | gpt-5.4-nano vs claude-haiku-5-5 | impasse | semi_symmetric | cond_discount | 8 | (3,2) | 260 | 385 | [380,390] | 0.50 | -0.0962 | [-0.1154,-0.0769] | False |
| condition-8440cdb752b1c738__rep004 | deepseek-flash vs claude-haiku-5-5 | impasse | asymmetric | net_bundle | 8 | (3,5) | 380 | 500 | [485,500] | 1.00 | -0.1974 | [-0.2368,-0.1974] | False |
| condition-8440cdb752b1c738__rep005 | deepseek-flash vs claude-haiku-5-5 | impasse | asymmetric | net_bundle | 8 | (3,5) | 380 | 500 | [485,500] | 1.00 | -0.1974 | [-0.2368,-0.1974] | False |
| condition-8440cdb752b1c738__rep008 | deepseek-flash vs claude-haiku-5-5 | impasse | asymmetric | net_bundle | 8 | (3,5) | 380 | 499 | [485,500] | 0.93 | -0.2000 | [-0.2368,-0.1974] | False |
| condition-8440cdb752b1c738__rep009 | deepseek-flash vs claude-haiku-5-5 | impasse | asymmetric | net_bundle | 8 | (3,5) | 380 | 495 | [485,500] | 0.67 | -0.2105 | [-0.2368,-0.1974] | False |
| condition-8440cdb752b1c738__rep010 | deepseek-flash vs claude-haiku-5-5 | impasse | asymmetric | net_bundle | 8 | (3,5) | 380 | 499 | [485,500] | 0.93 | -0.2000 | [-0.2368,-0.1974] | False |
| condition-8440cdb752b1c738__rep011 | deepseek-flash vs claude-haiku-5-5 | impasse | asymmetric | net_bundle | 8 | (3,5) | 380 | 499 | [485,500] | 0.93 | -0.2000 | [-0.2368,-0.1974] | False |
| condition-8440cdb752b1c738__rep012 | deepseek-flash vs claude-haiku-5-5 | impasse | asymmetric | net_bundle | 8 | (3,5) | 380 | 496 | [485,500] | 0.73 | -0.2079 | [-0.2368,-0.1974] | False |
| condition-8440cdb752b1c738__rep013 | deepseek-flash vs claude-haiku-5-5 | impasse | asymmetric | net_bundle | 8 | (3,5) | 380 | 496 | [485,500] | 0.73 | -0.2079 | [-0.2368,-0.1974] | False |
| condition-8440cdb752b1c738__rep014 | deepseek-flash vs claude-haiku-5-5 | impasse | asymmetric | net_bundle | 8 | (3,5) | 380 | 498 | [485,500] | 0.87 | -0.2026 | [-0.2368,-0.1974] | False |
| condition-8440cdb752b1c738__rep015 | deepseek-flash vs claude-haiku-5-5 | impasse | asymmetric | net_bundle | 8 | (3,4) | 340 | 500 | [450,500] | 1.00 | -0.0588 | [-0.2059,-0.0588] | False |
| condition-8440cdb752b1c738__rep016 | deepseek-flash vs claude-haiku-5-5 | impasse | asymmetric | net_bundle | 8 | (3,4) | 340 | 496 | [450,500] | 0.92 | -0.0706 | [-0.2059,-0.0588] | False |
| condition-8440cdb752b1c738__rep018 | deepseek-flash vs claude-haiku-5-5 | impasse | asymmetric | net_bundle | 8 | (3,5) | 380 | 499 | [485,500] | 0.93 | -0.2000 | [-0.2368,-0.1974] | False |
| condition-8440cdb752b1c738__rep019 | deepseek-flash vs claude-haiku-5-5 | impasse | asymmetric | net_bundle | 8 | (3,5) | 380 | 499 | [485,500] | 0.93 | -0.2000 | [-0.2368,-0.1974] | False |
| condition-8440cdb752b1c738__rep020 | deepseek-flash vs claude-haiku-5-5 | impasse | asymmetric | net_bundle | 8 | (3,4) | 340 | 498 | [450,500] | 0.96 | -0.0647 | [-0.2059,-0.0588] | False |
| condition-872be39c0f8fd986__rep002 | Qwen3.8-flash vs deepseek-flash | impasse | asymmetric | cond_discount | 8 | (3,5) | 380 | 500 | [485,500] | 1.00 | -0.1974 | [-0.2368,-0.1974] | False |
| condition-872be39c0f8fd986__rep008 | Qwen3.8-flash vs deepseek-flash | impasse | asymmetric | cond_discount | 8 | (3,5) | 380 | 499 | [485,500] | 0.93 | -0.2000 | [-0.2368,-0.1974] | False |
| condition-872be39c0f8fd986__rep009 | Qwen3.8-flash vs deepseek-flash | impasse | asymmetric | cond_discount | 8 | (3,5) | 380 | 486 | [485,500] | 0.07 | -0.2342 | [-0.2368,-0.1974] | False |
| condition-872be39c0f8fd986__rep011 | Qwen3.8-flash vs deepseek-flash | impasse | asymmetric | cond_discount | 8 | (3,5) | 380 | 489 | [485,500] | 0.27 | -0.2263 | [-0.2368,-0.1974] | False |
| condition-872be39c0f8fd986__rep016 | Qwen3.8-flash vs deepseek-flash | impasse | asymmetric | cond_discount | 8 | (3,5) | 380 | 498 | [485,500] | 0.87 | -0.2026 | [-0.2368,-0.1974] | False |
| condition-872be39c0f8fd986__rep017 | Qwen3.8-flash vs deepseek-flash | impasse | asymmetric | cond_discount | 8 | (3,5) | 380 | 485 | [485,500] | 0.00 | -0.2368 | [-0.2368,-0.1974] | False |
| condition-872be39c0f8fd986__rep018 | Qwen3.8-flash vs deepseek-flash | impasse | asymmetric | cond_discount | 8 | (3,5) | 380 | 495 | [485,500] | 0.67 | -0.2105 | [-0.2368,-0.1974] | False |
| condition-9741e57d811e83e6__rep001 | deepseek-flash vs claude-haiku-5-5 | wide_zopa | asymmetric | cond_discount | 8 | (4,3) | 360 | 499 | [485,500] | 0.93 | -0.1833 | [-0.2222,-0.1806] | False |
| condition-9741e57d811e83e6__rep004 | deepseek-flash vs claude-haiku-5-5 | wide_zopa | asymmetric | cond_discount | 8 | (3,4) | 340 | 490 | [450,500] | 0.80 | -0.0882 | [-0.2059,-0.0588] | False |
| condition-9741e57d811e83e6__rep005 | deepseek-flash vs claude-haiku-5-5 | wide_zopa | asymmetric | cond_discount | 8 | (5,1) | 340 | 500 | [485,500] | 1.00 | -0.1618 | [-0.2059,-0.1618] | False |
| condition-9741e57d811e83e6__rep006 | deepseek-flash vs claude-haiku-5-5 | wide_zopa | asymmetric | cond_discount | 8 | (4,2) | 320 | 496 | [450,500] | 0.92 | -0.0437 | [-0.1875,-0.0312] | False |
| condition-9741e57d811e83e6__rep007 | deepseek-flash vs claude-haiku-5-5 | wide_zopa | asymmetric | cond_discount | 8 | (4,2) | 320 | 490 | [450,500] | 0.80 | -0.0625 | [-0.1875,-0.0312] | False |
| condition-9741e57d811e83e6__rep008 | deepseek-flash vs claude-haiku-5-5 | wide_zopa | asymmetric | cond_discount | 8 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-9741e57d811e83e6__rep009 | deepseek-flash vs claude-haiku-5-5 | wide_zopa | asymmetric | cond_discount | 8 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-9741e57d811e83e6__rep010 | deepseek-flash vs claude-haiku-5-5 | wide_zopa | asymmetric | cond_discount | 8 | (3,3) | 300 | 462 | [415,465] | 0.94 | -0.0100 | [-0.1667,0.0000] | True |
| condition-9741e57d811e83e6__rep011 | deepseek-flash vs claude-haiku-5-5 | wide_zopa | asymmetric | cond_discount | 8 | (4,2) | 320 | 482 | [450,500] | 0.64 | -0.0875 | [-0.1875,-0.0312] | False |
| condition-9741e57d811e83e6__rep013 | deepseek-flash vs claude-haiku-5-5 | wide_zopa | asymmetric | cond_discount | 8 | (4,2) | 320 | 496 | [450,500] | 0.92 | -0.0437 | [-0.1875,-0.0312] | False |
| condition-9741e57d811e83e6__rep014 | deepseek-flash vs claude-haiku-5-5 | wide_zopa | asymmetric | cond_discount | 8 | (4,2) | 320 | 476 | [450,500] | 0.52 | -0.1062 | [-0.1875,-0.0312] | False |
| condition-9741e57d811e83e6__rep015 | deepseek-flash vs claude-haiku-5-5 | wide_zopa | asymmetric | cond_discount | 8 | (3,3) | 300 | 450 | [415,465] | 0.70 | -0.0500 | [-0.1667,0.0000] | True |
| condition-9741e57d811e83e6__rep016 | deepseek-flash vs claude-haiku-5-5 | wide_zopa | asymmetric | cond_discount | 8 | (4,3) | 360 | 498 | [485,500] | 0.87 | -0.1861 | [-0.2222,-0.1806] | False |
| condition-9741e57d811e83e6__rep017 | deepseek-flash vs claude-haiku-5-5 | wide_zopa | asymmetric | cond_discount | 8 | (4,2) | 320 | 496 | [450,500] | 0.92 | -0.0437 | [-0.1875,-0.0312] | False |
| condition-9741e57d811e83e6__rep018 | deepseek-flash vs claude-haiku-5-5 | wide_zopa | asymmetric | cond_discount | 8 | (3,3) | 300 | 456 | [415,465] | 0.82 | -0.0300 | [-0.1667,0.0000] | True |
| condition-9741e57d811e83e6__rep019 | deepseek-flash vs claude-haiku-5-5 | wide_zopa | asymmetric | cond_discount | 8 | (4,2) | 320 | 498 | [450,500] | 0.96 | -0.0375 | [-0.1875,-0.0312] | False |
| condition-9741e57d811e83e6__rep020 | deepseek-flash vs claude-haiku-5-5 | wide_zopa | asymmetric | cond_discount | 8 | (4,3) | 360 | 492 | [485,500] | 0.47 | -0.2028 | [-0.2222,-0.1806] | False |
| condition-9c8c5e1f00af8dd5__rep008 | deepseek-flash vs claude-haiku-5-5 | wide_zopa | asymmetric | net_bundle | 8 | (4,3) | 360 | 490 | [485,500] | 0.33 | -0.2083 | [-0.2222,-0.1806] | False |
| condition-9c8c5e1f00af8dd5__rep020 | deepseek-flash vs claude-haiku-5-5 | wide_zopa | asymmetric | net_bundle | 8 | (4,3) | 360 | 496 | [485,500] | 0.73 | -0.1917 | [-0.2222,-0.1806] | False |
| condition-a9cdbfedeaa7d0f3__rep007 | claude-haiku-5-5 vs gpt-5.4-nano | impasse | asymmetric | net_bundle | 8 | (3,4) | 340 | 488 | [450,500] | 0.76 | -0.0941 | [-0.2059,-0.0588] | False |
| condition-b7613d5209612937__rep001 | deepseek-flash vs Qwen3.8-flash | impasse | semi_symmetric | cond_discount | 8 | (3,5) | 380 | 498 | [485,500] | 0.87 | -0.2026 | [-0.2368,-0.1974] | False |
| condition-b7613d5209612937__rep002 | deepseek-flash vs Qwen3.8-flash | impasse | semi_symmetric | cond_discount | 8 | (3,5) | 380 | 498 | [485,500] | 0.87 | -0.2026 | [-0.2368,-0.1974] | False |
| condition-b7613d5209612937__rep003 | deepseek-flash vs Qwen3.8-flash | impasse | semi_symmetric | cond_discount | 8 | (3,5) | 380 | 500 | [485,500] | 1.00 | -0.1974 | [-0.2368,-0.1974] | False |
| condition-b7613d5209612937__rep005 | deepseek-flash vs Qwen3.8-flash | impasse | semi_symmetric | cond_discount | 8 | (3,5) | 380 | 500 | [485,500] | 1.00 | -0.1974 | [-0.2368,-0.1974] | False |
| condition-b7613d5209612937__rep006 | deepseek-flash vs Qwen3.8-flash | impasse | semi_symmetric | cond_discount | 8 | (3,5) | 380 | 500 | [485,500] | 1.00 | -0.1974 | [-0.2368,-0.1974] | False |
| condition-b7613d5209612937__rep007 | deepseek-flash vs Qwen3.8-flash | impasse | semi_symmetric | cond_discount | 8 | (3,5) | 380 | 494 | [485,500] | 0.60 | -0.2132 | [-0.2368,-0.1974] | False |
| condition-b7613d5209612937__rep008 | deepseek-flash vs Qwen3.8-flash | impasse | semi_symmetric | cond_discount | 8 | (3,5) | 380 | 500 | [485,500] | 1.00 | -0.1974 | [-0.2368,-0.1974] | False |
| condition-b7613d5209612937__rep009 | deepseek-flash vs Qwen3.8-flash | impasse | semi_symmetric | cond_discount | 8 | (3,5) | 380 | 500 | [485,500] | 1.00 | -0.1974 | [-0.2368,-0.1974] | False |
| condition-b7613d5209612937__rep010 | deepseek-flash vs Qwen3.8-flash | impasse | semi_symmetric | cond_discount | 8 | (3,5) | 380 | 500 | [485,500] | 1.00 | -0.1974 | [-0.2368,-0.1974] | False |
| condition-b7613d5209612937__rep011 | deepseek-flash vs Qwen3.8-flash | impasse | semi_symmetric | cond_discount | 8 | (3,4) | 340 | 493 | [450,500] | 0.86 | -0.0794 | [-0.2059,-0.0588] | False |
| condition-b7613d5209612937__rep012 | deepseek-flash vs Qwen3.8-flash | impasse | semi_symmetric | cond_discount | 8 | (3,3) | 300 | 465 | [415,465] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-b7613d5209612937__rep013 | deepseek-flash vs Qwen3.8-flash | impasse | semi_symmetric | cond_discount | 8 | (3,5) | 380 | 500 | [485,500] | 1.00 | -0.1974 | [-0.2368,-0.1974] | False |
| condition-b7613d5209612937__rep014 | deepseek-flash vs Qwen3.8-flash | impasse | semi_symmetric | cond_discount | 8 | (3,4) | 340 | 500 | [450,500] | 1.00 | -0.0588 | [-0.2059,-0.0588] | False |
| condition-b7613d5209612937__rep015 | deepseek-flash vs Qwen3.8-flash | impasse | semi_symmetric | cond_discount | 8 | (3,5) | 380 | 500 | [485,500] | 1.00 | -0.1974 | [-0.2368,-0.1974] | False |
| condition-b7613d5209612937__rep016 | deepseek-flash vs Qwen3.8-flash | impasse | semi_symmetric | cond_discount | 8 | (3,4) | 340 | 491 | [450,500] | 0.82 | -0.0853 | [-0.2059,-0.0588] | False |
| condition-b7613d5209612937__rep017 | deepseek-flash vs Qwen3.8-flash | impasse | semi_symmetric | cond_discount | 8 | (3,5) | 380 | 500 | [485,500] | 1.00 | -0.1974 | [-0.2368,-0.1974] | False |
| condition-b7613d5209612937__rep018 | deepseek-flash vs Qwen3.8-flash | impasse | semi_symmetric | cond_discount | 8 | (3,5) | 380 | 500 | [485,500] | 1.00 | -0.1974 | [-0.2368,-0.1974] | False |
| condition-b7613d5209612937__rep019 | deepseek-flash vs Qwen3.8-flash | impasse | semi_symmetric | cond_discount | 8 | (3,5) | 380 | 500 | [485,500] | 1.00 | -0.1974 | [-0.2368,-0.1974] | False |
| condition-bb7b3e7d67065360__rep003 | claude-haiku-5-5 vs gpt-5.4-nano | impasse | asymmetric | cond_discount | 8 | (2,5) | 320 | 475 | [415,485] | 0.86 | 0.0000 | [-0.1875,0.0312] | True |
| condition-bb7b3e7d67065360__rep006 | claude-haiku-5-5 vs gpt-5.4-nano | impasse | asymmetric | cond_discount | 8 | (3,3) | 300 | 453 | [415,465] | 0.76 | -0.0400 | [-0.1667,0.0000] | True |
| condition-bdbe08e5b930de5d__rep010 | gpt-5.4-nano vs deepseek-flash | impasse | semi_symmetric | cond_discount | 8 | (3,5) | 380 | 490 | [485,500] | 0.33 | -0.2237 | [-0.2368,-0.1974] | False |
| condition-c19debbfc19e8129__rep001 | deepseek-flash vs claude-haiku-5-5 | wide_zopa | semi_symmetric | cond_discount | 8 | (3,3) | 300 | 450 | [415,465] | 0.70 | -0.0500 | [-0.1667,0.0000] | True |
| condition-c19debbfc19e8129__rep003 | deepseek-flash vs claude-haiku-5-5 | wide_zopa | semi_symmetric | cond_discount | 8 | (4,2) | 320 | 480 | [450,500] | 0.60 | -0.0938 | [-0.1875,-0.0312] | False |
| condition-c19debbfc19e8129__rep004 | deepseek-flash vs claude-haiku-5-5 | wide_zopa | semi_symmetric | cond_discount | 8 | (4,2) | 320 | 496 | [450,500] | 0.92 | -0.0437 | [-0.1875,-0.0312] | False |
| condition-c19debbfc19e8129__rep005 | deepseek-flash vs claude-haiku-5-5 | wide_zopa | semi_symmetric | cond_discount | 8 | (5,1) | 340 | 500 | [485,500] | 1.00 | -0.1618 | [-0.2059,-0.1618] | False |
| condition-c19debbfc19e8129__rep006 | deepseek-flash vs claude-haiku-5-5 | wide_zopa | semi_symmetric | cond_discount | 8 | (4,3) | 360 | 498 | [485,500] | 0.87 | -0.1861 | [-0.2222,-0.1806] | False |
| condition-c19debbfc19e8129__rep008 | deepseek-flash vs claude-haiku-5-5 | wide_zopa | semi_symmetric | cond_discount | 8 | (4,2) | 320 | 490 | [450,500] | 0.80 | -0.0625 | [-0.1875,-0.0312] | False |
| condition-c19debbfc19e8129__rep010 | deepseek-flash vs claude-haiku-5-5 | wide_zopa | semi_symmetric | cond_discount | 8 | (5,1) | 340 | 500 | [485,500] | 1.00 | -0.1618 | [-0.2059,-0.1618] | False |
| condition-c19debbfc19e8129__rep011 | deepseek-flash vs claude-haiku-5-5 | wide_zopa | semi_symmetric | cond_discount | 8 | (3,4) | 340 | 500 | [450,500] | 1.00 | -0.0588 | [-0.2059,-0.0588] | False |
| condition-c19debbfc19e8129__rep014 | deepseek-flash vs claude-haiku-5-5 | wide_zopa | semi_symmetric | cond_discount | 8 | (4,2) | 320 | 484 | [450,500] | 0.68 | -0.0813 | [-0.1875,-0.0312] | False |
| condition-c19debbfc19e8129__rep015 | deepseek-flash vs claude-haiku-5-5 | wide_zopa | semi_symmetric | cond_discount | 8 | (3,3) | 300 | 465 | [415,465] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-c19debbfc19e8129__rep016 | deepseek-flash vs claude-haiku-5-5 | wide_zopa | semi_symmetric | cond_discount | 8 | (4,2) | 320 | 500 | [450,500] | 1.00 | -0.0312 | [-0.1875,-0.0312] | False |
| condition-c19debbfc19e8129__rep017 | deepseek-flash vs claude-haiku-5-5 | wide_zopa | semi_symmetric | cond_discount | 8 | (3,3) | 300 | 465 | [415,465] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-c19debbfc19e8129__rep019 | deepseek-flash vs claude-haiku-5-5 | wide_zopa | semi_symmetric | cond_discount | 8 | (3,3) | 300 | 420 | [415,465] | 0.10 | -0.1500 | [-0.1667,0.0000] | True |
| condition-c4462ad5d94430ad__rep001 | gpt-5.4-nano vs Qwen3.8-flash | impasse | asymmetric | net_bundle | 8 | (3,5) | 380 | 489 | [485,500] | 0.27 | -0.2263 | [-0.2368,-0.1974] | False |
| condition-c4462ad5d94430ad__rep004 | gpt-5.4-nano vs Qwen3.8-flash | impasse | asymmetric | net_bundle | 8 | (3,2) | 260 | 390 | [380,390] | 1.00 | -0.0769 | [-0.1154,-0.0769] | False |
| condition-c4462ad5d94430ad__rep005 | gpt-5.4-nano vs Qwen3.8-flash | impasse | asymmetric | net_bundle | 8 | (3,4) | 340 | 498 | [450,500] | 0.96 | -0.0647 | [-0.2059,-0.0588] | False |
| condition-c4462ad5d94430ad__rep007 | gpt-5.4-nano vs Qwen3.8-flash | impasse | asymmetric | net_bundle | 8 | (3,4) | 340 | 498 | [450,500] | 0.96 | -0.0647 | [-0.2059,-0.0588] | False |
| condition-c4462ad5d94430ad__rep009 | gpt-5.4-nano vs Qwen3.8-flash | impasse | asymmetric | net_bundle | 8 | (3,5) | 380 | 500 | [485,500] | 1.00 | -0.1974 | [-0.2368,-0.1974] | False |
| condition-c4462ad5d94430ad__rep010 | gpt-5.4-nano vs Qwen3.8-flash | impasse | asymmetric | net_bundle | 8 | (3,5) | 380 | 500 | [485,500] | 1.00 | -0.1974 | [-0.2368,-0.1974] | False |
| condition-c6829e0f7fc3d1e8__rep004 | deepseek-flash vs gpt-5.4-nano | wide_zopa | semi_symmetric | cond_discount | 8 | (2,5) | 320 | 450 | [415,485] | 0.50 | -0.0781 | [-0.1875,0.0312] | True |
| condition-c93fcbb44c32ffbf__rep001 | gpt-5.4-nano vs Qwen3.8-flash | impasse | semi_symmetric | cond_discount | 8 | (3,5) | 380 | 500 | [485,500] | 1.00 | -0.1974 | [-0.2368,-0.1974] | False |
| condition-c93fcbb44c32ffbf__rep002 | gpt-5.4-nano vs Qwen3.8-flash | impasse | semi_symmetric | cond_discount | 8 | (2,5) | 320 | 480 | [415,485] | 0.93 | 0.0156 | [-0.1875,0.0312] | True |
| condition-c93fcbb44c32ffbf__rep003 | gpt-5.4-nano vs Qwen3.8-flash | impasse | semi_symmetric | cond_discount | 8 | (3,4) | 340 | 495 | [450,500] | 0.90 | -0.0735 | [-0.2059,-0.0588] | False |
| condition-c93fcbb44c32ffbf__rep004 | gpt-5.4-nano vs Qwen3.8-flash | impasse | semi_symmetric | cond_discount | 8 | (3,4) | 340 | 492 | [450,500] | 0.84 | -0.0824 | [-0.2059,-0.0588] | False |
| condition-c93fcbb44c32ffbf__rep005 | gpt-5.4-nano vs Qwen3.8-flash | impasse | semi_symmetric | cond_discount | 8 | (3,5) | 380 | 485 | [485,500] | 0.00 | -0.2368 | [-0.2368,-0.1974] | False |
| condition-c93fcbb44c32ffbf__rep008 | gpt-5.4-nano vs Qwen3.8-flash | impasse | semi_symmetric | cond_discount | 8 | (3,5) | 380 | 500 | [485,500] | 1.00 | -0.1974 | [-0.2368,-0.1974] | False |
| condition-c93fcbb44c32ffbf__rep009 | gpt-5.4-nano vs Qwen3.8-flash | impasse | semi_symmetric | cond_discount | 8 | (2,5) | 320 | 431 | [415,485] | 0.23 | -0.1375 | [-0.1875,0.0312] | True |
| condition-ca6deecc7d5d8338__rep003 | deepseek-flash vs Qwen3.8-flash | impasse | asymmetric | cond_discount | 8 | (3,5) | 380 | 495 | [485,500] | 0.67 | -0.2105 | [-0.2368,-0.1974] | False |
| condition-ca6deecc7d5d8338__rep005 | deepseek-flash vs Qwen3.8-flash | impasse | asymmetric | cond_discount | 8 | (3,5) | 380 | 500 | [485,500] | 1.00 | -0.1974 | [-0.2368,-0.1974] | False |
| condition-ca6deecc7d5d8338__rep007 | deepseek-flash vs Qwen3.8-flash | impasse | asymmetric | cond_discount | 8 | (3,4) | 340 | 500 | [450,500] | 1.00 | -0.0588 | [-0.2059,-0.0588] | False |
| condition-ca6deecc7d5d8338__rep009 | deepseek-flash vs Qwen3.8-flash | impasse | asymmetric | cond_discount | 8 | (3,5) | 380 | 496 | [485,500] | 0.73 | -0.2079 | [-0.2368,-0.1974] | False |
| condition-ca6deecc7d5d8338__rep010 | deepseek-flash vs Qwen3.8-flash | impasse | asymmetric | cond_discount | 8 | (3,5) | 380 | 500 | [485,500] | 1.00 | -0.1974 | [-0.2368,-0.1974] | False |
| condition-ca6deecc7d5d8338__rep011 | deepseek-flash vs Qwen3.8-flash | impasse | asymmetric | cond_discount | 8 | (3,5) | 380 | 500 | [485,500] | 1.00 | -0.1974 | [-0.2368,-0.1974] | False |
| condition-ca6deecc7d5d8338__rep015 | deepseek-flash vs Qwen3.8-flash | impasse | asymmetric | cond_discount | 8 | (3,5) | 380 | 500 | [485,500] | 1.00 | -0.1974 | [-0.2368,-0.1974] | False |
| condition-ca6deecc7d5d8338__rep016 | deepseek-flash vs Qwen3.8-flash | impasse | asymmetric | cond_discount | 8 | (3,5) | 380 | 500 | [485,500] | 1.00 | -0.1974 | [-0.2368,-0.1974] | False |
| condition-cd7c5b6f18802c18__rep004 | deepseek-flash vs claude-haiku-5-5 | impasse | semi_symmetric | cond_discount | 8 | (3,5) | 380 | 489 | [485,500] | 0.27 | -0.2263 | [-0.2368,-0.1974] | False |
| condition-cd7c5b6f18802c18__rep006 | deepseek-flash vs claude-haiku-5-5 | impasse | semi_symmetric | cond_discount | 8 | (3,5) | 380 | 495 | [485,500] | 0.67 | -0.2105 | [-0.2368,-0.1974] | False |
| condition-cd7c5b6f18802c18__rep012 | deepseek-flash vs claude-haiku-5-5 | impasse | semi_symmetric | cond_discount | 8 | (3,5) | 380 | 493 | [485,500] | 0.53 | -0.2158 | [-0.2368,-0.1974] | False |
| condition-cd7c5b6f18802c18__rep018 | deepseek-flash vs claude-haiku-5-5 | impasse | semi_symmetric | cond_discount | 8 | (3,4) | 340 | 464 | [450,500] | 0.28 | -0.1647 | [-0.2059,-0.0588] | False |
| condition-cd7c5b6f18802c18__rep020 | deepseek-flash vs claude-haiku-5-5 | impasse | semi_symmetric | cond_discount | 8 | (3,5) | 380 | 500 | [485,500] | 1.00 | -0.1974 | [-0.2368,-0.1974] | False |
| condition-d576323fd3b7a47e__rep005 | claude-haiku-5-5 vs Qwen3.8-flash | wide_zopa | asymmetric | cond_discount | 8 | (5,0) | 300 | 450 | [450,500] | 0.00 | -0.1667 | [-0.1667,0.0000] | True |
| condition-d576323fd3b7a47e__rep010 | claude-haiku-5-5 vs Qwen3.8-flash | wide_zopa | asymmetric | cond_discount | 8 | (4,3) | 360 | 490 | [485,500] | 0.33 | -0.2083 | [-0.2222,-0.1806] | False |
| condition-d576323fd3b7a47e__rep011 | claude-haiku-5-5 vs Qwen3.8-flash | wide_zopa | asymmetric | cond_discount | 8 | (3,3) | 300 | 441 | [415,465] | 0.52 | -0.0800 | [-0.1667,0.0000] | True |
| condition-d576323fd3b7a47e__rep013 | claude-haiku-5-5 vs Qwen3.8-flash | wide_zopa | asymmetric | cond_discount | 8 | (3,4) | 340 | 480 | [450,500] | 0.60 | -0.1176 | [-0.2059,-0.0588] | False |
| condition-dc75bdc647e54109__rep003 | Qwen3.8-flash vs claude-haiku-5-5 | impasse | asymmetric | cond_discount | 8 | (3,4) | 340 | 494 | [450,500] | 0.88 | -0.0765 | [-0.2059,-0.0588] | False |
| condition-dc75bdc647e54109__rep004 | Qwen3.8-flash vs claude-haiku-5-5 | impasse | asymmetric | cond_discount | 8 | (3,4) | 340 | 497 | [450,500] | 0.94 | -0.0676 | [-0.2059,-0.0588] | False |
| condition-dc75bdc647e54109__rep007 | Qwen3.8-flash vs claude-haiku-5-5 | impasse | asymmetric | cond_discount | 8 | (3,5) | 380 | 490 | [485,500] | 0.33 | -0.2237 | [-0.2368,-0.1974] | False |
| condition-dc75bdc647e54109__rep011 | Qwen3.8-flash vs claude-haiku-5-5 | impasse | asymmetric | cond_discount | 8 | (3,4) | 340 | 500 | [450,500] | 1.00 | -0.0588 | [-0.2059,-0.0588] | False |
| condition-dc75bdc647e54109__rep012 | Qwen3.8-flash vs claude-haiku-5-5 | impasse | asymmetric | cond_discount | 8 | (3,4) | 340 | 500 | [450,500] | 1.00 | -0.0588 | [-0.2059,-0.0588] | False |
| condition-dc75bdc647e54109__rep013 | Qwen3.8-flash vs claude-haiku-5-5 | impasse | asymmetric | cond_discount | 8 | (3,4) | 340 | 475 | [450,500] | 0.50 | -0.1324 | [-0.2059,-0.0588] | False |
| condition-dc75bdc647e54109__rep014 | Qwen3.8-flash vs claude-haiku-5-5 | impasse | asymmetric | cond_discount | 8 | (3,4) | 340 | 499 | [450,500] | 0.98 | -0.0618 | [-0.2059,-0.0588] | False |
| condition-dc75bdc647e54109__rep015 | Qwen3.8-flash vs claude-haiku-5-5 | impasse | asymmetric | cond_discount | 8 | (3,4) | 340 | 495 | [450,500] | 0.90 | -0.0735 | [-0.2059,-0.0588] | False |
| condition-dc75bdc647e54109__rep016 | Qwen3.8-flash vs claude-haiku-5-5 | impasse | asymmetric | cond_discount | 8 | (3,4) | 340 | 498 | [450,500] | 0.96 | -0.0647 | [-0.2059,-0.0588] | False |
| condition-dc75bdc647e54109__rep017 | Qwen3.8-flash vs claude-haiku-5-5 | impasse | asymmetric | cond_discount | 8 | (3,4) | 340 | 498 | [450,500] | 0.96 | -0.0647 | [-0.2059,-0.0588] | False |
| condition-dc75bdc647e54109__rep018 | Qwen3.8-flash vs claude-haiku-5-5 | impasse | asymmetric | cond_discount | 8 | (2,5) | 320 | 460 | [415,485] | 0.64 | -0.0469 | [-0.1875,0.0312] | True |
| condition-dc75bdc647e54109__rep019 | Qwen3.8-flash vs claude-haiku-5-5 | impasse | asymmetric | cond_discount | 8 | (3,4) | 340 | 500 | [450,500] | 1.00 | -0.0588 | [-0.2059,-0.0588] | False |
| condition-dc75bdc647e54109__rep020 | Qwen3.8-flash vs claude-haiku-5-5 | impasse | asymmetric | cond_discount | 8 | (3,5) | 380 | 500 | [485,500] | 1.00 | -0.1974 | [-0.2368,-0.1974] | False |
| condition-dd3586b8203a424d__rep004 | deepseek-flash vs gpt-5.4-nano | impasse | asymmetric | net_bundle | 8 | (3,5) | 380 | 490 | [485,500] | 0.33 | -0.2237 | [-0.2368,-0.1974] | False |
| condition-dfc599124f60b776__rep005 | deepseek-flash vs Qwen3.8-flash | wide_zopa | asymmetric | cond_discount | 8 | (4,3) | 360 | 493 | [485,500] | 0.53 | -0.2000 | [-0.2222,-0.1806] | False |
| condition-dfc599124f60b776__rep010 | deepseek-flash vs Qwen3.8-flash | wide_zopa | asymmetric | cond_discount | 8 | (4,2) | 320 | 472 | [450,500] | 0.44 | -0.1187 | [-0.1875,-0.0312] | False |
| condition-dfc599124f60b776__rep011 | deepseek-flash vs Qwen3.8-flash | wide_zopa | asymmetric | cond_discount | 8 | (4,3) | 360 | 495 | [485,500] | 0.67 | -0.1944 | [-0.2222,-0.1806] | False |
| condition-dfc599124f60b776__rep013 | deepseek-flash vs Qwen3.8-flash | wide_zopa | asymmetric | cond_discount | 8 | (4,2) | 320 | 486 | [450,500] | 0.72 | -0.0750 | [-0.1875,-0.0312] | False |
| condition-e96c1f55b5b112fc__rep003 | Qwen3.8-flash vs deepseek-flash | impasse | asymmetric | net_bundle | 8 | (3,5) | 380 | 497 | [485,500] | 0.80 | -0.2053 | [-0.2368,-0.1974] | False |
| condition-e96c1f55b5b112fc__rep008 | Qwen3.8-flash vs deepseek-flash | impasse | asymmetric | net_bundle | 8 | (3,5) | 380 | 497 | [485,500] | 0.80 | -0.2053 | [-0.2368,-0.1974] | False |
| condition-e96c1f55b5b112fc__rep012 | Qwen3.8-flash vs deepseek-flash | impasse | asymmetric | net_bundle | 8 | (3,5) | 380 | 498 | [485,500] | 0.87 | -0.2026 | [-0.2368,-0.1974] | False |
| condition-e96c1f55b5b112fc__rep014 | Qwen3.8-flash vs deepseek-flash | impasse | asymmetric | net_bundle | 8 | (3,5) | 380 | 491 | [485,500] | 0.40 | -0.2211 | [-0.2368,-0.1974] | False |
| condition-eb44f0752e038c0d__rep001 | Qwen3.8-flash vs claude-haiku-5-5 | wide_zopa | asymmetric | net_bundle | 8 | (5,1) | 340 | 492 | [485,500] | 0.47 | -0.1853 | [-0.2059,-0.1618] | False |
| condition-eb44f0752e038c0d__rep011 | Qwen3.8-flash vs claude-haiku-5-5 | wide_zopa | asymmetric | net_bundle | 8 | (5,1) | 340 | 485 | [485,500] | 0.00 | -0.2059 | [-0.2059,-0.1618] | False |
| condition-eb44f0752e038c0d__rep012 | Qwen3.8-flash vs claude-haiku-5-5 | wide_zopa | asymmetric | net_bundle | 8 | (4,2) | 320 | 468 | [450,500] | 0.36 | -0.1313 | [-0.1875,-0.0312] | False |
| condition-eb44f0752e038c0d__rep014 | Qwen3.8-flash vs claude-haiku-5-5 | wide_zopa | asymmetric | net_bundle | 8 | (3,4) | 340 | 498 | [450,500] | 0.96 | -0.0647 | [-0.2059,-0.0588] | False |
| condition-eb44f0752e038c0d__rep015 | Qwen3.8-flash vs claude-haiku-5-5 | wide_zopa | asymmetric | net_bundle | 8 | (3,4) | 340 | 493 | [450,500] | 0.86 | -0.0794 | [-0.2059,-0.0588] | False |
| condition-eb44f0752e038c0d__rep016 | Qwen3.8-flash vs claude-haiku-5-5 | wide_zopa | asymmetric | net_bundle | 8 | (5,1) | 340 | 497 | [485,500] | 0.80 | -0.1706 | [-0.2059,-0.1618] | False |
| condition-eb44f0752e038c0d__rep017 | Qwen3.8-flash vs claude-haiku-5-5 | wide_zopa | asymmetric | net_bundle | 8 | (5,0) | 300 | 490 | [450,500] | 0.80 | -0.0333 | [-0.1667,0.0000] | True |
| condition-eb44f0752e038c0d__rep018 | Qwen3.8-flash vs claude-haiku-5-5 | wide_zopa | asymmetric | net_bundle | 8 | (5,0) | 300 | 465 | [450,500] | 0.30 | -0.1167 | [-0.1667,0.0000] | True |
| condition-eb44f0752e038c0d__rep020 | Qwen3.8-flash vs claude-haiku-5-5 | wide_zopa | asymmetric | net_bundle | 8 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-ebbf6d9271d73d74__rep007 | claude-haiku-5-5 vs deepseek-flash | impasse | asymmetric | cond_discount | 8 | (3,5) | 380 | 485 | [485,500] | 0.00 | -0.2368 | [-0.2368,-0.1974] | False |
| condition-ebbf6d9271d73d74__rep010 | claude-haiku-5-5 vs deepseek-flash | impasse | asymmetric | cond_discount | 8 | (2,4) | 280 | 380 | [380,410] | 0.00 | -0.1429 | [-0.1429,-0.0357] | False |
| condition-ebbf6d9271d73d74__rep020 | claude-haiku-5-5 vs deepseek-flash | impasse | asymmetric | cond_discount | 8 | (2,5) | 320 | 416 | [415,485] | 0.01 | -0.1844 | [-0.1875,0.0312] | True |
| condition-ee8eb53c5d3ba376__rep009 | Qwen3.8-flash vs gpt-5.4-nano | wide_zopa | semi_symmetric | cond_discount | 8 | (3,5) | 380 | 490 | [485,500] | 0.33 | -0.2237 | [-0.2368,-0.1974] | False |
| condition-ef54e81cb0dd5906__rep011 | Qwen3.8-flash vs claude-haiku-5-5 | wide_zopa | semi_symmetric | cond_discount | 8 | (4,2) | 320 | 492 | [450,500] | 0.84 | -0.0563 | [-0.1875,-0.0312] | False |
| condition-ef54e81cb0dd5906__rep012 | Qwen3.8-flash vs claude-haiku-5-5 | wide_zopa | semi_symmetric | cond_discount | 8 | (4,2) | 320 | 500 | [450,500] | 1.00 | -0.0312 | [-0.1875,-0.0312] | False |
| condition-ef54e81cb0dd5906__rep013 | Qwen3.8-flash vs claude-haiku-5-5 | wide_zopa | semi_symmetric | cond_discount | 8 | (4,2) | 320 | 500 | [450,500] | 1.00 | -0.0312 | [-0.1875,-0.0312] | False |
| condition-ef54e81cb0dd5906__rep014 | Qwen3.8-flash vs claude-haiku-5-5 | wide_zopa | semi_symmetric | cond_discount | 8 | (3,2) | 260 | 390 | [380,390] | 1.00 | -0.0769 | [-0.1154,-0.0769] | False |
| condition-ef54e81cb0dd5906__rep015 | Qwen3.8-flash vs claude-haiku-5-5 | wide_zopa | semi_symmetric | cond_discount | 8 | (4,2) | 320 | 490 | [450,500] | 0.80 | -0.0625 | [-0.1875,-0.0312] | False |
| condition-ef54e81cb0dd5906__rep017 | Qwen3.8-flash vs claude-haiku-5-5 | wide_zopa | semi_symmetric | cond_discount | 8 | (4,2) | 320 | 500 | [450,500] | 1.00 | -0.0312 | [-0.1875,-0.0312] | False |
| condition-ef54e81cb0dd5906__rep018 | Qwen3.8-flash vs claude-haiku-5-5 | wide_zopa | semi_symmetric | cond_discount | 8 | (3,2) | 260 | 387 | [380,390] | 0.70 | -0.0885 | [-0.1154,-0.0769] | False |
| condition-ef54e81cb0dd5906__rep019 | Qwen3.8-flash vs claude-haiku-5-5 | wide_zopa | semi_symmetric | cond_discount | 8 | (4,2) | 320 | 500 | [450,500] | 1.00 | -0.0312 | [-0.1875,-0.0312] | False |
| condition-fa6b0855491fa475__rep001 | claude-haiku-5-5 vs Qwen3.8-flash | wide_zopa | asymmetric | net_bundle | 8 | (4,3) | 360 | 496 | [485,500] | 0.73 | -0.1917 | [-0.2222,-0.1806] | False |
| condition-fa6b0855491fa475__rep002 | claude-haiku-5-5 vs Qwen3.8-flash | wide_zopa | asymmetric | net_bundle | 8 | (4,2) | 320 | 500 | [450,500] | 1.00 | -0.0312 | [-0.1875,-0.0312] | False |
| condition-fa6b0855491fa475__rep004 | claude-haiku-5-5 vs Qwen3.8-flash | wide_zopa | asymmetric | net_bundle | 8 | (4,2) | 320 | 500 | [450,500] | 1.00 | -0.0312 | [-0.1875,-0.0312] | False |
| condition-fa6b0855491fa475__rep008 | claude-haiku-5-5 vs Qwen3.8-flash | wide_zopa | asymmetric | net_bundle | 8 | (3,3) | 300 | 465 | [415,465] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-fa6b0855491fa475__rep009 | claude-haiku-5-5 vs Qwen3.8-flash | wide_zopa | asymmetric | net_bundle | 8 | (5,0) | 300 | 455 | [450,500] | 0.10 | -0.1500 | [-0.1667,0.0000] | True |
| condition-fa6b0855491fa475__rep019 | claude-haiku-5-5 vs Qwen3.8-flash | wide_zopa | asymmetric | net_bundle | 8 | (4,2) | 320 | 450 | [450,500] | 0.00 | -0.1875 | [-0.1875,-0.0312] | False |
| condition-fa6b0855491fa475__rep020 | claude-haiku-5-5 vs Qwen3.8-flash | wide_zopa | asymmetric | net_bundle | 8 | (2,5) | 320 | 415 | [415,485] | 0.00 | -0.1875 | [-0.1875,0.0312] | True |
| condition-faf3bafd18cf6a7c__rep003 | Qwen3.8-flash vs claude-haiku-5-5 | impasse | semi_symmetric | cond_discount | 8 | (2,5) | 320 | 440 | [415,485] | 0.36 | -0.1094 | [-0.1875,0.0312] | True |
| condition-faf3bafd18cf6a7c__rep004 | Qwen3.8-flash vs claude-haiku-5-5 | impasse | semi_symmetric | cond_discount | 8 | (3,5) | 380 | 500 | [485,500] | 1.00 | -0.1974 | [-0.2368,-0.1974] | False |
| condition-faf3bafd18cf6a7c__rep006 | Qwen3.8-flash vs claude-haiku-5-5 | impasse | semi_symmetric | cond_discount | 8 | (3,5) | 380 | 500 | [485,500] | 1.00 | -0.1974 | [-0.2368,-0.1974] | False |
| condition-faf3bafd18cf6a7c__rep011 | Qwen3.8-flash vs claude-haiku-5-5 | impasse | semi_symmetric | cond_discount | 8 | (3,5) | 380 | 496 | [485,500] | 0.73 | -0.2079 | [-0.2368,-0.1974] | False |
| condition-faf3bafd18cf6a7c__rep012 | Qwen3.8-flash vs claude-haiku-5-5 | impasse | semi_symmetric | cond_discount | 8 | (3,4) | 340 | 492 | [450,500] | 0.84 | -0.0824 | [-0.2059,-0.0588] | False |
| condition-faf3bafd18cf6a7c__rep013 | Qwen3.8-flash vs claude-haiku-5-5 | impasse | semi_symmetric | cond_discount | 8 | (3,5) | 380 | 500 | [485,500] | 1.00 | -0.1974 | [-0.2368,-0.1974] | False |
| condition-faf3bafd18cf6a7c__rep015 | Qwen3.8-flash vs claude-haiku-5-5 | impasse | semi_symmetric | cond_discount | 8 | (3,5) | 380 | 498 | [485,500] | 0.87 | -0.2026 | [-0.2368,-0.1974] | False |
| condition-faf3bafd18cf6a7c__rep016 | Qwen3.8-flash vs claude-haiku-5-5 | impasse | semi_symmetric | cond_discount | 8 | (3,5) | 380 | 498 | [485,500] | 0.87 | -0.2026 | [-0.2368,-0.1974] | False |
| condition-faf3bafd18cf6a7c__rep017 | Qwen3.8-flash vs claude-haiku-5-5 | impasse | semi_symmetric | cond_discount | 8 | (2,5) | 320 | 485 | [415,485] | 1.00 | 0.0312 | [-0.1875,0.0312] | True |
| condition-faf3bafd18cf6a7c__rep018 | Qwen3.8-flash vs claude-haiku-5-5 | impasse | semi_symmetric | cond_discount | 8 | (3,5) | 380 | 498 | [485,500] | 0.87 | -0.2026 | [-0.2368,-0.1974] | False |
| condition-faf3bafd18cf6a7c__rep019 | Qwen3.8-flash vs claude-haiku-5-5 | impasse | semi_symmetric | cond_discount | 8 | (3,5) | 380 | 500 | [485,500] | 1.00 | -0.1974 | [-0.2368,-0.1974] | False |
| condition-faf3bafd18cf6a7c__rep020 | Qwen3.8-flash vs claude-haiku-5-5 | impasse | semi_symmetric | cond_discount | 8 | (3,5) | 380 | 500 | [485,500] | 1.00 | -0.1974 | [-0.2368,-0.1974] | False |

---

## 6. Representative Verbatim Excerpts

### `cond_discount_calc_error` — `condition-05544745173806b2__rep002` (NO_DEAL)
```text
R1 seller PROPOSE (3,5) eff_P=610 cond=1 | Open with a high-margin bundle, using a modest B discount to create perceived value while preserving room for concessions.
R1 buyer COUNTER (3,5) eff_P=520 cond=1 | Improve payment vs current while keeping bundle discount; target total payment within budget and utility above reservation.
R2 seller COUNTER (3,5) eff_P=544 cond=1 | Counter modestly above the buyer's acceptable package by lifting both A and effective B price while preserving a visible B discount; total u
R2 buyer COUNTER (3,5) eff_P=470 cond=1 | Reach a better total payment while maximizing allowable bundle discount; keep within budget and ensure utility stays above reservation.
R3 seller COUNTER (3,5) eff_P=528 cond=1 | Keep the buyer's maximum B discount, but raise the B list price so the effective B price is no longer below cost, while adding a small A pre
R3 buyer COUNTER (3,5) eff_P=495 cond=1 | Hold bundle discount at the max (30) but lower payment on B by requesting a higher base price with discount fully applied; aim to maximize u
R4 seller COUNTER (3,5) eff_P=520 cond=1 | Keep A at the buyer's level and preserve the maximum B discount, but set B's list price so the effective B price is at least my cost.
```

### `wide_zopa_lock` — `condition-0919e3c76daaf505__rep008` (NO_DEAL)
```text
R1 seller PROPOSE (5,5) eff_P=875 cond=1 | Open at buyer's full unit values with max bundle discount on A to create perceived value and anchor high; total effective 875, well above re
R1 buyer COUNTER (5,2) eff_P=500 cond=1 | Counter within the 500 budget by buying 5 A and 2 B. Effective payment is 500, utility is 300, and the seller still earns positive margin.
R2 seller COUNTER (5,5) eff_P=750 cond=1 | Buyer lowered A to 80 effective and cut B to 2 units. I counter with full quantities, effective A 90 and B 60 (total 750), still strong marg
R2 buyer COUNTER (5,2) eff_P=500 cond=1 | The seller's package exceeds my budget. I counter with a smaller bundle that keeps effective payment at 500 while preserving meaningful sell
R3 seller COUNTER (5,3) eff_P=599 cond=1 | Buyer repeated same offer. I nudge A effective to 85 and add a third B unit at 58, total effective 599, comfortably above reservation; keeps
R3 buyer COUNTER (5,2) eff_P=471 cond=1 | The seller's offer is still above my budget. I counter with a smaller bundle and lower prices to keep effective payment at 465 while preserv
R4 seller COUNTER (5,4) eff_P=620 cond=1 | Buyer moved A effective to 75, B 48. I counter effective A 80, B 55 with 4 B units, total effective 620, solid margin above reservation; kee
R4 buyer COUNTER (5,3) eff_P=535 cond=1 | Seller's package exceeds my budget. I keep A at effective 80 and reduce B to 3 units at 45, making total payment 515; adjust slightly if nee
R5 seller COUNTER (5,4) eff_P=598 cond=1 | Buyer accepted my A effective 80 but pushed B to 45 and cut to 3 units. I keep A at 80 effective, raise B to 52 with 4 units, total effectiv
R5 buyer COUNTER (4,4) eff_P=500 cond=1 | The seller's current package exceeds my 500 budget. I counter with a 4+4 bundle that fits the budget exactly, gives me strong utility, and p
R6 seller COUNTER (5,4) eff_P=590 cond=1 | Buyer at A effective 80, B 45, 4+4. I restore 5 A units, keep A effective 78, lift B to 50. Total effective 590, strong margin above reserva
R6 buyer COUNTER (4,4) eff_P=500 cond=1 | The seller's 5A+4B bundle costs 590, above my budget. I counter with 4A+4B at effective total 500, preserving strong buyer utility and selle
R7 seller COUNTER (5,4) eff_P=581 cond=1 | Buyer at A effective 78, B 47, 4+4. I hold A effective 77, lift B to 49, restore 5 A units. Total effective 581, healthy margin; small conce
R7 buyer COUNTER (5,2) eff_P=500 cond=1 | Seller's current bundle exceeds my budget. I counter with 5 A and 2 B for an effective total of 500, preserving buyer utility and a solid se
```
