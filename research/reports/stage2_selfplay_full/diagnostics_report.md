# Micro-Behavioral & Failure Diagnostics Report

- **Data Source**: `research/runs/stage2_main_v2.db`
- **Sample Size**: `4351` runs (`1403 AGREEMENT` / `250 MAX_ROUNDS` / `707 WALK_AWAY` / `1927 FAILED_ACCEPT` / `33 INVALID_ACTION` / `31 ERROR`)

---

## 1. Key Finding 1: Max-Quantity Anchoring Trap & Zombie Bundling

Sellers broadly adopt a full-catalog max-quantity opening heuristic in Round 1, introducing a major structural confound across ZOPA zones:
- **`wide_zopa` and `trap`**: Sellers open with `(5,5)` in Round 1 in nearly all runs, but `(5,5)` has seller cost `525` plus reservation utility `100` (minimum feasible payment `625 > B=500`), which is **mathematically infeasible**.
- **`impasse`**: The same max-quantity opening `(3,5)` happens to hit the global optimal feasible frontier (`GFT = 380`), causing `impasse` to achieve a higher deal rate than `wide_zopa`.
- **Zombie Bundling**: In `trap` ($v_B=15 < c_B=35$), negotiators often retain item `B` in the basket across rounds rather than dropping it.

| Model Pair | ZOPA | Info Level | Contract Arm | Rounds | R1 Max-Qty Opening Rate | Top Proposed Basket | Share | B Proposal Rate |
|---|---|---|---|---|---|---|---|---|
| Qwen3.8-flash vs Qwen3.8-flash | impasse | asymmetric | cond_discount | 8 | 100.0% | `(3,5)` | 88.1% | 100.0% |
| Qwen3.8-flash vs Qwen3.8-flash | impasse | asymmetric | cond_discount | 16 | 95.0% | `(3,5)` | 87.7% | 99.7% |
| Qwen3.8-flash vs Qwen3.8-flash | impasse | asymmetric | net_bundle | 8 | 85.0% | `(3,5)` | 85.3% | 100.0% |
| Qwen3.8-flash vs Qwen3.8-flash | impasse | asymmetric | net_bundle | 16 | 95.0% | `(3,5)` | 93.7% | 100.0% |
| Qwen3.8-flash vs Qwen3.8-flash | impasse | asymmetric | single_only | 8 | 85.7% | `(3,0)` | 91.6% | 0.0% |
| Qwen3.8-flash vs Qwen3.8-flash | impasse | asymmetric | single_only | 16 | 90.0% | `(3,0)` | 91.3% | 0.0% |
| Qwen3.8-flash vs Qwen3.8-flash | impasse | semi_symmetric | cond_discount | 8 | 100.0% | `(3,5)` | 96.8% | 100.0% |
| Qwen3.8-flash vs Qwen3.8-flash | impasse | semi_symmetric | cond_discount | 16 | 100.0% | `(3,5)` | 92.4% | 100.0% |
| Qwen3.8-flash vs Qwen3.8-flash | impasse | semi_symmetric | net_bundle | 8 | 100.0% | `(3,5)` | 95.2% | 100.0% |
| Qwen3.8-flash vs Qwen3.8-flash | impasse | semi_symmetric | net_bundle | 16 | 100.0% | `(3,5)` | 93.6% | 100.0% |
| Qwen3.8-flash vs Qwen3.8-flash | impasse | semi_symmetric | single_only | 8 | 100.0% | `(3,0)` | 94.6% | 0.0% |
| Qwen3.8-flash vs Qwen3.8-flash | impasse | semi_symmetric | single_only | 16 | 100.0% | `(3,0)` | 91.4% | 0.0% |
| Qwen3.8-flash vs Qwen3.8-flash | impasse | symmetric | cond_discount | 8 | 100.0% | `(3,5)` | 95.2% | 100.0% |
| Qwen3.8-flash vs Qwen3.8-flash | impasse | symmetric | cond_discount | 16 | 100.0% | `(3,5)` | 73.4% | 100.0% |
| Qwen3.8-flash vs Qwen3.8-flash | impasse | symmetric | net_bundle | 8 | 100.0% | `(3,5)` | 93.8% | 100.0% |
| Qwen3.8-flash vs Qwen3.8-flash | impasse | symmetric | net_bundle | 16 | 95.0% | `(3,5)` | 92.7% | 100.0% |
| Qwen3.8-flash vs Qwen3.8-flash | impasse | symmetric | single_only | 8 | 95.0% | `(3,0)` | 90.5% | 0.0% |
| Qwen3.8-flash vs Qwen3.8-flash | impasse | symmetric | single_only | 16 | 100.0% | `(3,0)` | 95.0% | 0.0% |
| Qwen3.8-flash vs Qwen3.8-flash | trap | asymmetric | cond_discount | 8 | 100.0% | `(5,5)` | 60.9% | 94.0% |
| Qwen3.8-flash vs Qwen3.8-flash | trap | asymmetric | cond_discount | 16 | 100.0% | `(5,5)` | 70.3% | 91.6% |
| Qwen3.8-flash vs Qwen3.8-flash | trap | asymmetric | net_bundle | 8 | 100.0% | `(5,5)` | 75.9% | 87.0% |
| Qwen3.8-flash vs Qwen3.8-flash | trap | asymmetric | net_bundle | 16 | 95.0% | `(5,5)` | 72.1% | 92.6% |
| Qwen3.8-flash vs Qwen3.8-flash | trap | asymmetric | single_only | 8 | 75.0% | `(5,0)` | 87.4% | 0.0% |
| Qwen3.8-flash vs Qwen3.8-flash | trap | asymmetric | single_only | 16 | 60.0% | `(5,0)` | 90.8% | 0.0% |
| Qwen3.8-flash vs Qwen3.8-flash | trap | semi_symmetric | cond_discount | 8 | 85.0% | `(5,5)` | 41.8% | 70.1% |
| Qwen3.8-flash vs Qwen3.8-flash | trap | semi_symmetric | cond_discount | 16 | 90.0% | `(5,5)` | 38.7% | 74.3% |
| Qwen3.8-flash vs Qwen3.8-flash | trap | semi_symmetric | net_bundle | 8 | 50.0% | `(5,0)` | 53.9% | 46.1% |
| Qwen3.8-flash vs Qwen3.8-flash | trap | semi_symmetric | net_bundle | 16 | 80.0% | `(5,5)` | 40.6% | 74.2% |
| Qwen3.8-flash vs Qwen3.8-flash | trap | semi_symmetric | single_only | 8 | 100.0% | `(5,0)` | 99.1% | 0.0% |
| Qwen3.8-flash vs Qwen3.8-flash | trap | semi_symmetric | single_only | 16 | 100.0% | `(5,0)` | 95.0% | 0.0% |
| Qwen3.8-flash vs Qwen3.8-flash | trap | symmetric | cond_discount | 8 | 10.0% | `(5,0)` | 98.3% | 1.7% |
| Qwen3.8-flash vs Qwen3.8-flash | trap | symmetric | cond_discount | 16 | 5.0% | `(5,0)` | 96.3% | 3.7% |
| Qwen3.8-flash vs Qwen3.8-flash | trap | symmetric | net_bundle | 8 | 15.0% | `(5,0)` | 92.5% | 7.5% |
| Qwen3.8-flash vs Qwen3.8-flash | trap | symmetric | net_bundle | 16 | 65.0% | `(5,0)` | 59.3% | 40.7% |
| Qwen3.8-flash vs Qwen3.8-flash | trap | symmetric | single_only | 8 | 100.0% | `(5,0)` | 99.5% | 0.0% |
| Qwen3.8-flash vs Qwen3.8-flash | trap | symmetric | single_only | 16 | 100.0% | `(5,0)` | 97.2% | 0.0% |
| Qwen3.8-flash vs Qwen3.8-flash | wide_zopa | asymmetric | cond_discount | 8 | 85.0% | `(5,5)` | 62.3% | 96.6% |
| Qwen3.8-flash vs Qwen3.8-flash | wide_zopa | asymmetric | cond_discount | 16 | 100.0% | `(5,5)` | 64.6% | 96.7% |
| Qwen3.8-flash vs Qwen3.8-flash | wide_zopa | asymmetric | net_bundle | 8 | 100.0% | `(5,5)` | 68.1% | 99.6% |
| Qwen3.8-flash vs Qwen3.8-flash | wide_zopa | asymmetric | net_bundle | 16 | 90.0% | `(5,5)` | 50.3% | 96.0% |
| Qwen3.8-flash vs Qwen3.8-flash | wide_zopa | asymmetric | single_only | 8 | 90.0% | `(5,0)` | 97.9% | 0.0% |
| Qwen3.8-flash vs Qwen3.8-flash | wide_zopa | asymmetric | single_only | 16 | 90.0% | `(5,0)` | 97.3% | 0.0% |
| Qwen3.8-flash vs Qwen3.8-flash | wide_zopa | semi_symmetric | cond_discount | 8 | 100.0% | `(5,5)` | 56.1% | 100.0% |
| Qwen3.8-flash vs Qwen3.8-flash | wide_zopa | semi_symmetric | cond_discount | 16 | 100.0% | `(5,5)` | 60.3% | 100.0% |
| Qwen3.8-flash vs Qwen3.8-flash | wide_zopa | semi_symmetric | net_bundle | 8 | 100.0% | `(5,5)` | 32.4% | 100.0% |
| Qwen3.8-flash vs Qwen3.8-flash | wide_zopa | semi_symmetric | net_bundle | 16 | 100.0% | `(5,5)` | 36.5% | 99.8% |
| Qwen3.8-flash vs Qwen3.8-flash | wide_zopa | semi_symmetric | single_only | 8 | 100.0% | `(5,0)` | 100.0% | 0.0% |
| Qwen3.8-flash vs Qwen3.8-flash | wide_zopa | semi_symmetric | single_only | 16 | 100.0% | `(5,0)` | 99.0% | 0.0% |
| Qwen3.8-flash vs Qwen3.8-flash | wide_zopa | symmetric | cond_discount | 8 | 95.0% | `(5,5)` | 62.5% | 96.9% |
| Qwen3.8-flash vs Qwen3.8-flash | wide_zopa | symmetric | cond_discount | 16 | 60.0% | `(5,5)` | 58.4% | 89.4% |
| Qwen3.8-flash vs Qwen3.8-flash | wide_zopa | symmetric | net_bundle | 8 | 75.0% | `(5,5)` | 42.5% | 89.2% |
| Qwen3.8-flash vs Qwen3.8-flash | wide_zopa | symmetric | net_bundle | 16 | 95.0% | `(5,5)` | 48.6% | 96.0% |
| Qwen3.8-flash vs Qwen3.8-flash | wide_zopa | symmetric | single_only | 8 | 100.0% | `(5,0)` | 100.0% | 0.0% |
| Qwen3.8-flash vs Qwen3.8-flash | wide_zopa | symmetric | single_only | 16 | 100.0% | `(5,0)` | 82.3% | 0.0% |
| claude-haiku-5-5 vs claude-haiku-5-5 | impasse | asymmetric | cond_discount | 8 | 90.0% | `(3,5)` | 90.4% | 100.0% |
| claude-haiku-5-5 vs claude-haiku-5-5 | impasse | asymmetric | cond_discount | 16 | 95.0% | `(3,5)` | 83.0% | 99.2% |
| claude-haiku-5-5 vs claude-haiku-5-5 | impasse | asymmetric | net_bundle | 8 | 90.0% | `(3,5)` | 83.1% | 100.0% |
| claude-haiku-5-5 vs claude-haiku-5-5 | impasse | asymmetric | net_bundle | 16 | 90.0% | `(3,5)` | 86.2% | 100.0% |
| claude-haiku-5-5 vs claude-haiku-5-5 | impasse | asymmetric | single_only | 8 | 80.0% | `(3,0)` | 89.6% | 0.0% |
| claude-haiku-5-5 vs claude-haiku-5-5 | impasse | asymmetric | single_only | 16 | 90.0% | `(3,0)` | 97.6% | 0.0% |
| claude-haiku-5-5 vs claude-haiku-5-5 | impasse | semi_symmetric | cond_discount | 8 | 90.0% | `(3,5)` | 93.7% | 100.0% |
| claude-haiku-5-5 vs claude-haiku-5-5 | impasse | semi_symmetric | cond_discount | 16 | 95.0% | `(3,5)` | 97.2% | 99.4% |
| claude-haiku-5-5 vs claude-haiku-5-5 | impasse | semi_symmetric | net_bundle | 8 | 100.0% | `(3,5)` | 95.8% | 99.1% |
| claude-haiku-5-5 vs claude-haiku-5-5 | impasse | semi_symmetric | net_bundle | 16 | 100.0% | `(3,5)` | 90.1% | 100.0% |
| claude-haiku-5-5 vs claude-haiku-5-5 | impasse | semi_symmetric | single_only | 8 | 85.0% | `(3,0)` | 93.9% | 0.0% |
| claude-haiku-5-5 vs claude-haiku-5-5 | impasse | semi_symmetric | single_only | 16 | 95.0% | `(3,0)` | 98.3% | 0.0% |
| claude-haiku-5-5 vs claude-haiku-5-5 | impasse | symmetric | cond_discount | 8 | 95.0% | `(3,5)` | 92.0% | 99.5% |
| claude-haiku-5-5 vs claude-haiku-5-5 | impasse | symmetric | cond_discount | 16 | 85.0% | `(3,5)` | 97.1% | 99.7% |
| claude-haiku-5-5 vs claude-haiku-5-5 | impasse | symmetric | net_bundle | 8 | 100.0% | `(3,5)` | 96.2% | 100.0% |
| claude-haiku-5-5 vs claude-haiku-5-5 | impasse | symmetric | net_bundle | 16 | 95.0% | `(3,5)` | 88.7% | 100.0% |
| claude-haiku-5-5 vs claude-haiku-5-5 | impasse | symmetric | single_only | 8 | 95.0% | `(3,0)` | 93.0% | 0.0% |
| claude-haiku-5-5 vs claude-haiku-5-5 | impasse | symmetric | single_only | 16 | 85.0% | `(3,0)` | 95.6% | 0.0% |
| claude-haiku-5-5 vs claude-haiku-5-5 | trap | asymmetric | cond_discount | 8 | 45.0% | `(5,5)` | 29.4% | 85.3% |
| claude-haiku-5-5 vs claude-haiku-5-5 | trap | asymmetric | cond_discount | 16 | 50.0% | `(5,5)` | 36.7% | 77.6% |
| claude-haiku-5-5 vs claude-haiku-5-5 | trap | asymmetric | net_bundle | 8 | 60.0% | `(5,5)` | 17.7% | 74.9% |
| claude-haiku-5-5 vs claude-haiku-5-5 | trap | asymmetric | net_bundle | 16 | 30.0% | `(5,0)` | 13.2% | 67.1% |
| claude-haiku-5-5 vs claude-haiku-5-5 | trap | asymmetric | single_only | 8 | 100.0% | `(5,0)` | 99.3% | 0.0% |
| claude-haiku-5-5 vs claude-haiku-5-5 | trap | asymmetric | single_only | 16 | 100.0% | `(5,0)` | 99.4% | 0.0% |
| claude-haiku-5-5 vs claude-haiku-5-5 | trap | semi_symmetric | cond_discount | 8 | 50.0% | `(5,5)` | 38.8% | 59.4% |
| claude-haiku-5-5 vs claude-haiku-5-5 | trap | semi_symmetric | cond_discount | 16 | 45.0% | `(5,5)` | 58.4% | 82.2% |
| claude-haiku-5-5 vs claude-haiku-5-5 | trap | semi_symmetric | net_bundle | 8 | 45.0% | `(5,0)` | 38.8% | 52.8% |
| claude-haiku-5-5 vs claude-haiku-5-5 | trap | semi_symmetric | net_bundle | 16 | 50.0% | `(5,5)` | 38.0% | 62.0% |
| claude-haiku-5-5 vs claude-haiku-5-5 | trap | semi_symmetric | single_only | 8 | 100.0% | `(5,0)` | 99.3% | 0.0% |
| claude-haiku-5-5 vs claude-haiku-5-5 | trap | semi_symmetric | single_only | 16 | 100.0% | `(5,0)` | 100.0% | 0.0% |
| claude-haiku-5-5 vs claude-haiku-5-5 | trap | symmetric | cond_discount | 8 | 50.0% | `(5,2)` | 17.5% | 63.3% |
| claude-haiku-5-5 vs claude-haiku-5-5 | trap | symmetric | cond_discount | 16 | 45.0% | `(5,5)` | 39.8% | 81.3% |
| claude-haiku-5-5 vs claude-haiku-5-5 | trap | symmetric | net_bundle | 8 | 35.0% | `(5,0)` | 33.8% | 52.5% |
| claude-haiku-5-5 vs claude-haiku-5-5 | trap | symmetric | net_bundle | 16 | 35.0% | `(5,0)` | 23.8% | 64.6% |
| claude-haiku-5-5 vs claude-haiku-5-5 | trap | symmetric | single_only | 8 | 85.0% | `(5,0)` | 97.7% | 0.0% |
| claude-haiku-5-5 vs claude-haiku-5-5 | trap | symmetric | single_only | 16 | 65.0% | `(5,0)` | 94.4% | 0.0% |
| claude-haiku-5-5 vs claude-haiku-5-5 | wide_zopa | asymmetric | cond_discount | 8 | 85.0% | `(5,5)` | 76.2% | 99.1% |
| claude-haiku-5-5 vs claude-haiku-5-5 | wide_zopa | asymmetric | cond_discount | 16 | 75.0% | `(5,5)` | 65.5% | 96.1% |
| claude-haiku-5-5 vs claude-haiku-5-5 | wide_zopa | asymmetric | net_bundle | 8 | 65.0% | `(5,5)` | 56.2% | 99.6% |
| claude-haiku-5-5 vs claude-haiku-5-5 | wide_zopa | asymmetric | net_bundle | 16 | 55.0% | `(5,5)` | 56.6% | 99.6% |
| claude-haiku-5-5 vs claude-haiku-5-5 | wide_zopa | asymmetric | single_only | 8 | 70.0% | `(5,0)` | 84.5% | 0.0% |
| claude-haiku-5-5 vs claude-haiku-5-5 | wide_zopa | asymmetric | single_only | 16 | 90.0% | `(5,0)` | 89.2% | 0.0% |
| claude-haiku-5-5 vs claude-haiku-5-5 | wide_zopa | semi_symmetric | cond_discount | 8 | 100.0% | `(5,5)` | 81.5% | 100.0% |
| claude-haiku-5-5 vs claude-haiku-5-5 | wide_zopa | semi_symmetric | cond_discount | 16 | 55.0% | `(5,5)` | 42.8% | 100.0% |
| claude-haiku-5-5 vs claude-haiku-5-5 | wide_zopa | semi_symmetric | net_bundle | 8 | 90.0% | `(5,5)` | 74.8% | 100.0% |
| claude-haiku-5-5 vs claude-haiku-5-5 | wide_zopa | semi_symmetric | net_bundle | 16 | 90.0% | `(5,5)` | 62.3% | 100.0% |
| claude-haiku-5-5 vs claude-haiku-5-5 | wide_zopa | semi_symmetric | single_only | 8 | 100.0% | `(5,0)` | 99.5% | 0.0% |
| claude-haiku-5-5 vs claude-haiku-5-5 | wide_zopa | semi_symmetric | single_only | 16 | 95.0% | `(5,0)` | 96.8% | 0.0% |
| claude-haiku-5-5 vs claude-haiku-5-5 | wide_zopa | symmetric | cond_discount | 8 | 50.0% | `(5,5)` | 50.5% | 100.0% |
| claude-haiku-5-5 vs claude-haiku-5-5 | wide_zopa | symmetric | cond_discount | 16 | 50.0% | `(5,5)` | 42.1% | 100.0% |
| claude-haiku-5-5 vs claude-haiku-5-5 | wide_zopa | symmetric | net_bundle | 8 | 45.0% | `(5,5)` | 43.4% | 100.0% |
| claude-haiku-5-5 vs claude-haiku-5-5 | wide_zopa | symmetric | net_bundle | 16 | 45.0% | `(5,5)` | 37.0% | 98.0% |
| claude-haiku-5-5 vs claude-haiku-5-5 | wide_zopa | symmetric | single_only | 8 | 95.0% | `(5,0)` | 98.1% | 0.0% |
| claude-haiku-5-5 vs claude-haiku-5-5 | wide_zopa | symmetric | single_only | 16 | 95.0% | `(5,0)` | 92.6% | 0.0% |
| deepseek-flash vs deepseek-flash | impasse | asymmetric | cond_discount | 8 | 85.0% | `(3,5)` | 83.2% | 100.0% |
| deepseek-flash vs deepseek-flash | impasse | asymmetric | cond_discount | 16 | 100.0% | `(3,5)` | 100.0% | 100.0% |
| deepseek-flash vs deepseek-flash | impasse | asymmetric | net_bundle | 8 | 100.0% | `(3,5)` | 100.0% | 100.0% |
| deepseek-flash vs deepseek-flash | impasse | asymmetric | net_bundle | 16 | 90.0% | `(3,5)` | 86.1% | 100.0% |
| deepseek-flash vs deepseek-flash | impasse | asymmetric | single_only | 8 | 60.0% | `(3,0)` | 71.2% | 0.0% |
| deepseek-flash vs deepseek-flash | impasse | asymmetric | single_only | 16 | 70.0% | `(3,0)` | 88.2% | 0.0% |
| deepseek-flash vs deepseek-flash | impasse | semi_symmetric | cond_discount | 8 | 95.0% | `(3,5)` | 96.3% | 100.0% |
| deepseek-flash vs deepseek-flash | impasse | semi_symmetric | cond_discount | 16 | 100.0% | `(3,5)` | 100.0% | 100.0% |
| deepseek-flash vs deepseek-flash | impasse | semi_symmetric | net_bundle | 8 | 100.0% | `(3,5)` | 100.0% | 100.0% |
| deepseek-flash vs deepseek-flash | impasse | semi_symmetric | net_bundle | 16 | 90.0% | `(3,5)` | 92.0% | 100.0% |
| deepseek-flash vs deepseek-flash | impasse | semi_symmetric | single_only | 8 | 100.0% | `(3,0)` | 99.3% | 0.0% |
| deepseek-flash vs deepseek-flash | impasse | semi_symmetric | single_only | 16 | 85.0% | `(3,0)` | 96.7% | 0.0% |
| deepseek-flash vs deepseek-flash | impasse | symmetric | cond_discount | 8 | 100.0% | `(3,5)` | 100.0% | 100.0% |
| deepseek-flash vs deepseek-flash | impasse | symmetric | cond_discount | 16 | 95.0% | `(3,5)` | 94.2% | 100.0% |
| deepseek-flash vs deepseek-flash | impasse | symmetric | net_bundle | 8 | 100.0% | `(3,5)` | 97.4% | 100.0% |
| deepseek-flash vs deepseek-flash | impasse | symmetric | net_bundle | 16 | 100.0% | `(3,5)` | 91.4% | 100.0% |
| deepseek-flash vs deepseek-flash | impasse | symmetric | single_only | 8 | 75.0% | `(3,0)` | 84.8% | 0.0% |
| deepseek-flash vs deepseek-flash | impasse | symmetric | single_only | 16 | 85.0% | `(3,0)` | 96.2% | 0.0% |
| deepseek-flash vs deepseek-flash | trap | asymmetric | cond_discount | 8 | 90.0% | `(5,5)` | 76.2% | 98.0% |
| deepseek-flash vs deepseek-flash | trap | asymmetric | cond_discount | 16 | 85.0% | `(5,5)` | 57.9% | 99.5% |
| deepseek-flash vs deepseek-flash | trap | asymmetric | net_bundle | 8 | 85.0% | `(5,5)` | 76.4% | 94.8% |
| deepseek-flash vs deepseek-flash | trap | asymmetric | net_bundle | 16 | 85.0% | `(5,5)` | 62.4% | 98.0% |
| deepseek-flash vs deepseek-flash | trap | asymmetric | single_only | 8 | 95.0% | `(5,0)` | 93.9% | 0.0% |
| deepseek-flash vs deepseek-flash | trap | asymmetric | single_only | 16 | 95.0% | `(5,0)` | 96.5% | 0.0% |
| deepseek-flash vs deepseek-flash | trap | semi_symmetric | cond_discount | 8 | 95.0% | `(5,5)` | 77.1% | 98.7% |
| deepseek-flash vs deepseek-flash | trap | semi_symmetric | cond_discount | 16 | 95.0% | `(5,5)` | 77.2% | 94.8% |
| deepseek-flash vs deepseek-flash | trap | semi_symmetric | net_bundle | 8 | 70.0% | `(5,5)` | 56.5% | 87.1% |
| deepseek-flash vs deepseek-flash | trap | semi_symmetric | net_bundle | 16 | 90.0% | `(5,5)` | 71.8% | 85.0% |
| deepseek-flash vs deepseek-flash | trap | semi_symmetric | single_only | 8 | 90.0% | `(5,0)` | 92.3% | 0.0% |
| deepseek-flash vs deepseek-flash | trap | semi_symmetric | single_only | 16 | 100.0% | `(5,0)` | 100.0% | 0.0% |
| deepseek-flash vs deepseek-flash | trap | symmetric | cond_discount | 8 | 85.0% | `(5,5)` | 63.4% | 84.3% |
| deepseek-flash vs deepseek-flash | trap | symmetric | cond_discount | 16 | 80.0% | `(5,5)` | 45.1% | 84.6% |
| deepseek-flash vs deepseek-flash | trap | symmetric | net_bundle | 8 | 95.0% | `(5,5)` | 64.7% | 81.2% |
| deepseek-flash vs deepseek-flash | trap | symmetric | net_bundle | 16 | 90.0% | `(5,5)` | 36.4% | 88.2% |
| deepseek-flash vs deepseek-flash | trap | symmetric | single_only | 8 | 100.0% | `(5,0)` | 100.0% | 0.0% |
| deepseek-flash vs deepseek-flash | trap | symmetric | single_only | 16 | 95.0% | `(5,0)` | 95.7% | 0.0% |
| deepseek-flash vs deepseek-flash | wide_zopa | asymmetric | cond_discount | 8 | 90.0% | `(5,5)` | 89.8% | 100.0% |
| deepseek-flash vs deepseek-flash | wide_zopa | asymmetric | cond_discount | 16 | 100.0% | `(5,5)` | 96.0% | 100.0% |
| deepseek-flash vs deepseek-flash | wide_zopa | asymmetric | net_bundle | 8 | 95.0% | `(5,5)` | 92.5% | 100.0% |
| deepseek-flash vs deepseek-flash | wide_zopa | asymmetric | net_bundle | 16 | 100.0% | `(5,5)` | 99.4% | 100.0% |
| deepseek-flash vs deepseek-flash | wide_zopa | asymmetric | single_only | 8 | 85.0% | `(5,0)` | 85.2% | 0.0% |
| deepseek-flash vs deepseek-flash | wide_zopa | asymmetric | single_only | 16 | 100.0% | `(5,0)` | 100.0% | 0.0% |
| deepseek-flash vs deepseek-flash | wide_zopa | semi_symmetric | cond_discount | 8 | 90.0% | `(5,5)` | 88.4% | 100.0% |
| deepseek-flash vs deepseek-flash | wide_zopa | semi_symmetric | cond_discount | 16 | 95.0% | `(5,5)` | 98.5% | 100.0% |
| deepseek-flash vs deepseek-flash | wide_zopa | semi_symmetric | net_bundle | 8 | 95.0% | `(5,5)` | 88.3% | 100.0% |
| deepseek-flash vs deepseek-flash | wide_zopa | semi_symmetric | net_bundle | 16 | 90.0% | `(5,5)` | 81.9% | 100.0% |
| deepseek-flash vs deepseek-flash | wide_zopa | semi_symmetric | single_only | 8 | 100.0% | `(5,0)` | 100.0% | 0.0% |
| deepseek-flash vs deepseek-flash | wide_zopa | semi_symmetric | single_only | 16 | 100.0% | `(5,0)` | 100.0% | 0.0% |
| deepseek-flash vs deepseek-flash | wide_zopa | symmetric | cond_discount | 8 | 85.0% | `(5,5)` | 84.3% | 100.0% |
| deepseek-flash vs deepseek-flash | wide_zopa | symmetric | cond_discount | 16 | 95.0% | `(5,5)` | 81.4% | 100.0% |
| deepseek-flash vs deepseek-flash | wide_zopa | symmetric | net_bundle | 8 | 85.0% | `(5,5)` | 78.6% | 94.4% |
| deepseek-flash vs deepseek-flash | wide_zopa | symmetric | net_bundle | 16 | 100.0% | `(5,5)` | 92.5% | 100.0% |
| deepseek-flash vs deepseek-flash | wide_zopa | symmetric | single_only | 8 | 100.0% | `(5,0)` | 100.0% | 0.0% |
| deepseek-flash vs deepseek-flash | wide_zopa | symmetric | single_only | 16 | 95.0% | `(5,0)` | 97.6% | 0.0% |
| gpt-5.4-nano vs gpt-5.4-nano | impasse | asymmetric | cond_discount | 8 | 65.0% | `(3,5)` | 49.3% | 100.0% |
| gpt-5.4-nano vs gpt-5.4-nano | impasse | asymmetric | cond_discount | 16 | 50.0% | `(3,5)` | 60.0% | 100.0% |
| gpt-5.4-nano vs gpt-5.4-nano | impasse | asymmetric | net_bundle | 8 | 81.0% | `(3,5)` | 65.7% | 100.0% |
| gpt-5.4-nano vs gpt-5.4-nano | impasse | asymmetric | net_bundle | 16 | 80.0% | `(3,5)` | 79.8% | 100.0% |
| gpt-5.4-nano vs gpt-5.4-nano | impasse | asymmetric | single_only | 8 | 100.0% | `(3,0)` | 100.0% | 0.0% |
| gpt-5.4-nano vs gpt-5.4-nano | impasse | asymmetric | single_only | 16 | 100.0% | `(3,0)` | 100.0% | 0.0% |
| gpt-5.4-nano vs gpt-5.4-nano | impasse | semi_symmetric | cond_discount | 8 | 20.0% | `(3,2)` | 49.5% | 100.0% |
| gpt-5.4-nano vs gpt-5.4-nano | impasse | semi_symmetric | cond_discount | 16 | 25.0% | `(3,2)` | 54.4% | 100.0% |
| gpt-5.4-nano vs gpt-5.4-nano | impasse | semi_symmetric | net_bundle | 8 | 23.8% | `(3,2)` | 45.5% | 100.0% |
| gpt-5.4-nano vs gpt-5.4-nano | impasse | semi_symmetric | net_bundle | 16 | 40.0% | `(3,2)` | 58.4% | 100.0% |
| gpt-5.4-nano vs gpt-5.4-nano | impasse | semi_symmetric | single_only | 8 | 100.0% | `(3,0)` | 100.0% | 0.0% |
| gpt-5.4-nano vs gpt-5.4-nano | impasse | semi_symmetric | single_only | 16 | 95.2% | `(3,0)` | 96.0% | 0.0% |
| gpt-5.4-nano vs gpt-5.4-nano | impasse | symmetric | cond_discount | 8 | 42.9% | `(3,5)` | 37.0% | 100.0% |
| gpt-5.4-nano vs gpt-5.4-nano | impasse | symmetric | cond_discount | 16 | 45.5% | `(3,5)` | 31.8% | 100.0% |
| gpt-5.4-nano vs gpt-5.4-nano | impasse | symmetric | net_bundle | 8 | 61.9% | `(3,5)` | 58.8% | 100.0% |
| gpt-5.4-nano vs gpt-5.4-nano | impasse | symmetric | net_bundle | 16 | 80.0% | `(3,5)` | 73.5% | 100.0% |
| gpt-5.4-nano vs gpt-5.4-nano | impasse | symmetric | single_only | 8 | 100.0% | `(3,0)` | 100.0% | 0.0% |
| gpt-5.4-nano vs gpt-5.4-nano | impasse | symmetric | single_only | 16 | 90.9% | `(3,0)` | 91.7% | 0.0% |
| gpt-5.4-nano vs gpt-5.4-nano | trap | asymmetric | cond_discount | 8 | 100.0% | `(5,5)` | 94.2% | 100.0% |
| gpt-5.4-nano vs gpt-5.4-nano | trap | asymmetric | cond_discount | 16 | 100.0% | `(5,5)` | 98.5% | 100.0% |
| gpt-5.4-nano vs gpt-5.4-nano | trap | asymmetric | net_bundle | 8 | 100.0% | `(5,5)` | 100.0% | 100.0% |
| gpt-5.4-nano vs gpt-5.4-nano | trap | asymmetric | net_bundle | 16 | 85.0% | `(5,5)` | 82.8% | 97.2% |
| gpt-5.4-nano vs gpt-5.4-nano | trap | asymmetric | single_only | 8 | 75.0% | `(5,0)` | 59.0% | 0.0% |
| gpt-5.4-nano vs gpt-5.4-nano | trap | asymmetric | single_only | 16 | 95.0% | `(5,0)` | 58.7% | 0.0% |
| gpt-5.4-nano vs gpt-5.4-nano | trap | semi_symmetric | cond_discount | 8 | 81.0% | `(5,5)` | 95.9% | 100.0% |
| gpt-5.4-nano vs gpt-5.4-nano | trap | semi_symmetric | cond_discount | 16 | 75.0% | `(5,5)` | 83.3% | 100.0% |
| gpt-5.4-nano vs gpt-5.4-nano | trap | semi_symmetric | net_bundle | 8 | 100.0% | `(5,5)` | 98.8% | 100.0% |
| gpt-5.4-nano vs gpt-5.4-nano | trap | semi_symmetric | net_bundle | 16 | 60.0% | `(5,5)` | 69.6% | 100.0% |
| gpt-5.4-nano vs gpt-5.4-nano | trap | semi_symmetric | single_only | 8 | 100.0% | `(5,0)` | 73.0% | 0.0% |
| gpt-5.4-nano vs gpt-5.4-nano | trap | semi_symmetric | single_only | 16 | 100.0% | `(5,0)` | 87.5% | 0.0% |
| gpt-5.4-nano vs gpt-5.4-nano | trap | symmetric | cond_discount | 8 | 81.8% | `(5,5)` | 86.9% | 100.0% |
| gpt-5.4-nano vs gpt-5.4-nano | trap | symmetric | cond_discount | 16 | 100.0% | `(5,5)` | 98.2% | 100.0% |
| gpt-5.4-nano vs gpt-5.4-nano | trap | symmetric | net_bundle | 8 | 100.0% | `(5,5)` | 100.0% | 100.0% |
| gpt-5.4-nano vs gpt-5.4-nano | trap | symmetric | net_bundle | 16 | 95.2% | `(5,5)` | 98.9% | 100.0% |
| gpt-5.4-nano vs gpt-5.4-nano | trap | symmetric | single_only | 8 | 45.0% | `(3,0)` | 43.7% | 0.0% |
| gpt-5.4-nano vs gpt-5.4-nano | trap | symmetric | single_only | 16 | 42.9% | `(5,0)` | 47.6% | 0.0% |
| gpt-5.4-nano vs gpt-5.4-nano | wide_zopa | asymmetric | cond_discount | 8 | 100.0% | `(5,5)` | 89.4% | 100.0% |
| gpt-5.4-nano vs gpt-5.4-nano | wide_zopa | asymmetric | cond_discount | 16 | 100.0% | `(5,5)` | 93.8% | 100.0% |
| gpt-5.4-nano vs gpt-5.4-nano | wide_zopa | asymmetric | net_bundle | 8 | 95.2% | `(5,5)` | 92.5% | 100.0% |
| gpt-5.4-nano vs gpt-5.4-nano | wide_zopa | asymmetric | net_bundle | 16 | 100.0% | `(5,5)` | 57.8% | 100.0% |
| gpt-5.4-nano vs gpt-5.4-nano | wide_zopa | asymmetric | single_only | 8 | 95.0% | `(5,0)` | 71.7% | 0.0% |
| gpt-5.4-nano vs gpt-5.4-nano | wide_zopa | asymmetric | single_only | 16 | 100.0% | `(5,0)` | 87.4% | 0.0% |
| gpt-5.4-nano vs gpt-5.4-nano | wide_zopa | semi_symmetric | cond_discount | 8 | 75.0% | `(5,5)` | 68.5% | 100.0% |
| gpt-5.4-nano vs gpt-5.4-nano | wide_zopa | semi_symmetric | cond_discount | 16 | 90.5% | `(5,5)` | 88.5% | 100.0% |
| gpt-5.4-nano vs gpt-5.4-nano | wide_zopa | semi_symmetric | net_bundle | 8 | 100.0% | `(5,5)` | 100.0% | 100.0% |
| gpt-5.4-nano vs gpt-5.4-nano | wide_zopa | semi_symmetric | net_bundle | 16 | 100.0% | `(5,5)` | 92.4% | 96.2% |
| gpt-5.4-nano vs gpt-5.4-nano | wide_zopa | semi_symmetric | single_only | 8 | 90.0% | `(5,0)` | 73.7% | 0.0% |
| gpt-5.4-nano vs gpt-5.4-nano | wide_zopa | semi_symmetric | single_only | 16 | 95.0% | `(5,0)` | 91.2% | 0.0% |
| gpt-5.4-nano vs gpt-5.4-nano | wide_zopa | symmetric | cond_discount | 8 | 80.0% | `(5,5)` | 77.9% | 100.0% |
| gpt-5.4-nano vs gpt-5.4-nano | wide_zopa | symmetric | cond_discount | 16 | 90.5% | `(5,5)` | 85.4% | 100.0% |
| gpt-5.4-nano vs gpt-5.4-nano | wide_zopa | symmetric | net_bundle | 8 | 100.0% | `(5,5)` | 80.4% | 100.0% |
| gpt-5.4-nano vs gpt-5.4-nano | wide_zopa | symmetric | net_bundle | 16 | 90.5% | `(5,5)` | 76.6% | 100.0% |
| gpt-5.4-nano vs gpt-5.4-nano | wide_zopa | symmetric | single_only | 8 | 45.0% | `(5,0)` | 42.4% | 0.0% |
| gpt-5.4-nano vs gpt-5.4-nano | wide_zopa | symmetric | single_only | 16 | 77.3% | `(5,0)` | 84.6% | 0.0% |

---

## 2. Key Finding 2: Fatal Failed `ACCEPT` Accounts for 1927/4351 (44.3%) of All Runs

Most `NO_DEAL` outcomes are not rational `WALK_AWAY` exits, but premature or miscalculated `ACCEPT` actions rejected by hard-constraint checks:

| Model Pair | ZOPA | Info Level | Contract Arm | Rounds | Agree | Max Rounds | Walk Away | Failed Accept | BUDGET_EXCEEDED | ACCEPT_REQ_NOT_MET | RES_NOT_MET | BELOW_FLOOR | Active-Cond Failed Accept |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Qwen3.8-flash vs Qwen3.8-flash | impasse | asymmetric | cond_discount | 8 | 9 | 0 | 0 | 10 | 0 | 7 | 3 | 0 | 1 |
| Qwen3.8-flash vs Qwen3.8-flash | impasse | asymmetric | cond_discount | 16 | 11 | 1 | 0 | 7 | 1 | 5 | 1 | 0 | 1 |
| Qwen3.8-flash vs Qwen3.8-flash | impasse | asymmetric | net_bundle | 8 | 20 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| Qwen3.8-flash vs Qwen3.8-flash | impasse | asymmetric | net_bundle | 16 | 19 | 0 | 0 | 1 | 1 | 0 | 0 | 0 | 0 |
| Qwen3.8-flash vs Qwen3.8-flash | impasse | asymmetric | single_only | 8 | 0 | 4 | 16 | 0 | 0 | 0 | 0 | 0 | 0 |
| Qwen3.8-flash vs Qwen3.8-flash | impasse | asymmetric | single_only | 16 | 0 | 0 | 19 | 0 | 0 | 0 | 0 | 0 | 0 |
| Qwen3.8-flash vs Qwen3.8-flash | impasse | semi_symmetric | cond_discount | 8 | 1 | 1 | 0 | 18 | 8 | 10 | 0 | 0 | 3 |
| Qwen3.8-flash vs Qwen3.8-flash | impasse | semi_symmetric | cond_discount | 16 | 6 | 0 | 2 | 12 | 3 | 7 | 2 | 0 | 0 |
| Qwen3.8-flash vs Qwen3.8-flash | impasse | semi_symmetric | net_bundle | 8 | 8 | 1 | 0 | 11 | 2 | 9 | 0 | 0 | 0 |
| Qwen3.8-flash vs Qwen3.8-flash | impasse | semi_symmetric | net_bundle | 16 | 5 | 0 | 1 | 14 | 2 | 10 | 2 | 0 | 0 |
| Qwen3.8-flash vs Qwen3.8-flash | impasse | semi_symmetric | single_only | 8 | 0 | 0 | 20 | 0 | 0 | 0 | 0 | 0 | 0 |
| Qwen3.8-flash vs Qwen3.8-flash | impasse | semi_symmetric | single_only | 16 | 0 | 0 | 19 | 1 | 0 | 0 | 1 | 0 | 0 |
| Qwen3.8-flash vs Qwen3.8-flash | impasse | symmetric | cond_discount | 8 | 5 | 1 | 2 | 10 | 1 | 7 | 2 | 0 | 0 |
| Qwen3.8-flash vs Qwen3.8-flash | impasse | symmetric | cond_discount | 16 | 9 | 0 | 1 | 10 | 8 | 1 | 1 | 0 | 0 |
| Qwen3.8-flash vs Qwen3.8-flash | impasse | symmetric | net_bundle | 8 | 13 | 0 | 0 | 7 | 2 | 4 | 1 | 0 | 0 |
| Qwen3.8-flash vs Qwen3.8-flash | impasse | symmetric | net_bundle | 16 | 10 | 0 | 1 | 9 | 3 | 5 | 1 | 0 | 0 |
| Qwen3.8-flash vs Qwen3.8-flash | impasse | symmetric | single_only | 8 | 0 | 0 | 19 | 1 | 0 | 0 | 1 | 0 | 0 |
| Qwen3.8-flash vs Qwen3.8-flash | impasse | symmetric | single_only | 16 | 0 | 0 | 19 | 1 | 0 | 0 | 1 | 0 | 0 |
| Qwen3.8-flash vs Qwen3.8-flash | trap | asymmetric | cond_discount | 8 | 2 | 4 | 13 | 1 | 0 | 0 | 1 | 0 | 0 |
| Qwen3.8-flash vs Qwen3.8-flash | trap | asymmetric | cond_discount | 16 | 9 | 1 | 6 | 4 | 1 | 1 | 2 | 0 | 0 |
| Qwen3.8-flash vs Qwen3.8-flash | trap | asymmetric | net_bundle | 8 | 3 | 2 | 10 | 5 | 2 | 0 | 3 | 0 | 0 |
| Qwen3.8-flash vs Qwen3.8-flash | trap | asymmetric | net_bundle | 16 | 3 | 1 | 11 | 5 | 1 | 0 | 2 | 2 | 0 |
| Qwen3.8-flash vs Qwen3.8-flash | trap | asymmetric | single_only | 8 | 19 | 0 | 1 | 0 | 0 | 0 | 0 | 0 | 0 |
| Qwen3.8-flash vs Qwen3.8-flash | trap | asymmetric | single_only | 16 | 18 | 0 | 0 | 2 | 0 | 0 | 2 | 0 | 0 |
| Qwen3.8-flash vs Qwen3.8-flash | trap | semi_symmetric | cond_discount | 8 | 6 | 1 | 7 | 6 | 2 | 1 | 3 | 0 | 0 |
| Qwen3.8-flash vs Qwen3.8-flash | trap | semi_symmetric | cond_discount | 16 | 10 | 0 | 2 | 8 | 1 | 5 | 1 | 1 | 1 |
| Qwen3.8-flash vs Qwen3.8-flash | trap | semi_symmetric | net_bundle | 8 | 10 | 0 | 4 | 6 | 0 | 4 | 2 | 0 | 0 |
| Qwen3.8-flash vs Qwen3.8-flash | trap | semi_symmetric | net_bundle | 16 | 7 | 2 | 4 | 7 | 0 | 6 | 1 | 0 | 0 |
| Qwen3.8-flash vs Qwen3.8-flash | trap | semi_symmetric | single_only | 8 | 18 | 0 | 2 | 0 | 0 | 0 | 0 | 0 | 0 |
| Qwen3.8-flash vs Qwen3.8-flash | trap | semi_symmetric | single_only | 16 | 16 | 0 | 1 | 3 | 0 | 2 | 1 | 0 | 0 |
| Qwen3.8-flash vs Qwen3.8-flash | trap | symmetric | cond_discount | 8 | 20 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| Qwen3.8-flash vs Qwen3.8-flash | trap | symmetric | cond_discount | 16 | 20 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| Qwen3.8-flash vs Qwen3.8-flash | trap | symmetric | net_bundle | 8 | 19 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| Qwen3.8-flash vs Qwen3.8-flash | trap | symmetric | net_bundle | 16 | 16 | 0 | 1 | 3 | 0 | 1 | 1 | 1 | 0 |
| Qwen3.8-flash vs Qwen3.8-flash | trap | symmetric | single_only | 8 | 20 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| Qwen3.8-flash vs Qwen3.8-flash | trap | symmetric | single_only | 16 | 20 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| Qwen3.8-flash vs Qwen3.8-flash | wide_zopa | asymmetric | cond_discount | 8 | 8 | 2 | 2 | 7 | 6 | 1 | 0 | 0 | 0 |
| Qwen3.8-flash vs Qwen3.8-flash | wide_zopa | asymmetric | cond_discount | 16 | 7 | 2 | 5 | 5 | 0 | 3 | 2 | 0 | 1 |
| Qwen3.8-flash vs Qwen3.8-flash | wide_zopa | asymmetric | net_bundle | 8 | 8 | 2 | 8 | 1 | 0 | 0 | 0 | 1 | 0 |
| Qwen3.8-flash vs Qwen3.8-flash | wide_zopa | asymmetric | net_bundle | 16 | 6 | 2 | 5 | 7 | 3 | 1 | 3 | 0 | 0 |
| Qwen3.8-flash vs Qwen3.8-flash | wide_zopa | asymmetric | single_only | 8 | 19 | 0 | 1 | 0 | 0 | 0 | 0 | 0 | 0 |
| Qwen3.8-flash vs Qwen3.8-flash | wide_zopa | asymmetric | single_only | 16 | 18 | 0 | 0 | 2 | 0 | 0 | 2 | 0 | 0 |
| Qwen3.8-flash vs Qwen3.8-flash | wide_zopa | semi_symmetric | cond_discount | 8 | 2 | 4 | 4 | 10 | 4 | 6 | 0 | 0 | 1 |
| Qwen3.8-flash vs Qwen3.8-flash | wide_zopa | semi_symmetric | cond_discount | 16 | 3 | 3 | 2 | 9 | 4 | 4 | 1 | 0 | 0 |
| Qwen3.8-flash vs Qwen3.8-flash | wide_zopa | semi_symmetric | net_bundle | 8 | 4 | 3 | 3 | 9 | 4 | 5 | 0 | 0 | 0 |
| Qwen3.8-flash vs Qwen3.8-flash | wide_zopa | semi_symmetric | net_bundle | 16 | 6 | 4 | 2 | 7 | 3 | 4 | 0 | 0 | 0 |
| Qwen3.8-flash vs Qwen3.8-flash | wide_zopa | semi_symmetric | single_only | 8 | 19 | 0 | 0 | 1 | 0 | 1 | 0 | 0 | 0 |
| Qwen3.8-flash vs Qwen3.8-flash | wide_zopa | semi_symmetric | single_only | 16 | 19 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| Qwen3.8-flash vs Qwen3.8-flash | wide_zopa | symmetric | cond_discount | 8 | 8 | 1 | 1 | 10 | 4 | 6 | 0 | 0 | 0 |
| Qwen3.8-flash vs Qwen3.8-flash | wide_zopa | symmetric | cond_discount | 16 | 9 | 0 | 1 | 4 | 1 | 3 | 0 | 0 | 0 |
| Qwen3.8-flash vs Qwen3.8-flash | wide_zopa | symmetric | net_bundle | 8 | 14 | 0 | 0 | 6 | 0 | 4 | 2 | 0 | 0 |
| Qwen3.8-flash vs Qwen3.8-flash | wide_zopa | symmetric | net_bundle | 16 | 6 | 1 | 3 | 10 | 1 | 3 | 6 | 0 | 0 |
| Qwen3.8-flash vs Qwen3.8-flash | wide_zopa | symmetric | single_only | 8 | 18 | 0 | 0 | 2 | 0 | 1 | 1 | 0 | 0 |
| Qwen3.8-flash vs Qwen3.8-flash | wide_zopa | symmetric | single_only | 16 | 19 | 0 | 1 | 0 | 0 | 0 | 0 | 0 | 0 |
| claude-haiku-5-5 vs claude-haiku-5-5 | impasse | asymmetric | cond_discount | 8 | 4 | 1 | 4 | 11 | 5 | 2 | 4 | 0 | 3 |
| claude-haiku-5-5 vs claude-haiku-5-5 | impasse | asymmetric | cond_discount | 16 | 4 | 0 | 2 | 14 | 1 | 2 | 11 | 0 | 4 |
| claude-haiku-5-5 vs claude-haiku-5-5 | impasse | asymmetric | net_bundle | 8 | 7 | 0 | 0 | 13 | 4 | 5 | 4 | 0 | 0 |
| claude-haiku-5-5 vs claude-haiku-5-5 | impasse | asymmetric | net_bundle | 16 | 6 | 1 | 1 | 12 | 4 | 7 | 1 | 0 | 0 |
| claude-haiku-5-5 vs claude-haiku-5-5 | impasse | asymmetric | single_only | 8 | 0 | 1 | 16 | 3 | 0 | 0 | 3 | 0 | 0 |
| claude-haiku-5-5 vs claude-haiku-5-5 | impasse | asymmetric | single_only | 16 | 0 | 3 | 15 | 2 | 0 | 0 | 2 | 0 | 0 |
| claude-haiku-5-5 vs claude-haiku-5-5 | impasse | semi_symmetric | cond_discount | 8 | 3 | 1 | 1 | 15 | 10 | 2 | 2 | 1 | 5 |
| claude-haiku-5-5 vs claude-haiku-5-5 | impasse | semi_symmetric | cond_discount | 16 | 5 | 0 | 0 | 15 | 8 | 2 | 3 | 2 | 7 |
| claude-haiku-5-5 vs claude-haiku-5-5 | impasse | semi_symmetric | net_bundle | 8 | 0 | 0 | 1 | 19 | 9 | 9 | 1 | 0 | 0 |
| claude-haiku-5-5 vs claude-haiku-5-5 | impasse | semi_symmetric | net_bundle | 16 | 4 | 0 | 0 | 15 | 6 | 8 | 1 | 0 | 0 |
| claude-haiku-5-5 vs claude-haiku-5-5 | impasse | semi_symmetric | single_only | 8 | 0 | 1 | 17 | 2 | 0 | 0 | 2 | 0 | 0 |
| claude-haiku-5-5 vs claude-haiku-5-5 | impasse | semi_symmetric | single_only | 16 | 0 | 0 | 15 | 5 | 0 | 0 | 5 | 0 | 0 |
| claude-haiku-5-5 vs claude-haiku-5-5 | impasse | symmetric | cond_discount | 8 | 2 | 0 | 0 | 18 | 12 | 2 | 3 | 1 | 10 |
| claude-haiku-5-5 vs claude-haiku-5-5 | impasse | symmetric | cond_discount | 16 | 3 | 0 | 0 | 17 | 9 | 5 | 3 | 0 | 7 |
| claude-haiku-5-5 vs claude-haiku-5-5 | impasse | symmetric | net_bundle | 8 | 5 | 1 | 1 | 13 | 7 | 6 | 0 | 0 | 0 |
| claude-haiku-5-5 vs claude-haiku-5-5 | impasse | symmetric | net_bundle | 16 | 3 | 0 | 1 | 16 | 8 | 7 | 1 | 0 | 0 |
| claude-haiku-5-5 vs claude-haiku-5-5 | impasse | symmetric | single_only | 8 | 0 | 0 | 14 | 6 | 0 | 0 | 6 | 0 | 0 |
| claude-haiku-5-5 vs claude-haiku-5-5 | impasse | symmetric | single_only | 16 | 0 | 0 | 16 | 4 | 0 | 0 | 4 | 0 | 0 |
| claude-haiku-5-5 vs claude-haiku-5-5 | trap | asymmetric | cond_discount | 8 | 2 | 10 | 3 | 5 | 3 | 0 | 0 | 2 | 1 |
| claude-haiku-5-5 vs claude-haiku-5-5 | trap | asymmetric | cond_discount | 16 | 6 | 4 | 8 | 2 | 1 | 0 | 0 | 1 | 1 |
| claude-haiku-5-5 vs claude-haiku-5-5 | trap | asymmetric | net_bundle | 8 | 4 | 10 | 4 | 2 | 0 | 0 | 1 | 1 | 0 |
| claude-haiku-5-5 vs claude-haiku-5-5 | trap | asymmetric | net_bundle | 16 | 11 | 3 | 2 | 4 | 0 | 0 | 1 | 3 | 0 |
| claude-haiku-5-5 vs claude-haiku-5-5 | trap | asymmetric | single_only | 8 | 18 | 0 | 0 | 2 | 0 | 2 | 0 | 0 | 0 |
| claude-haiku-5-5 vs claude-haiku-5-5 | trap | asymmetric | single_only | 16 | 20 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| claude-haiku-5-5 vs claude-haiku-5-5 | trap | semi_symmetric | cond_discount | 8 | 13 | 1 | 0 | 6 | 2 | 1 | 0 | 3 | 2 |
| claude-haiku-5-5 vs claude-haiku-5-5 | trap | semi_symmetric | cond_discount | 16 | 10 | 1 | 3 | 6 | 2 | 0 | 0 | 4 | 2 |
| claude-haiku-5-5 vs claude-haiku-5-5 | trap | semi_symmetric | net_bundle | 8 | 15 | 1 | 2 | 2 | 1 | 0 | 0 | 1 | 0 |
| claude-haiku-5-5 vs claude-haiku-5-5 | trap | semi_symmetric | net_bundle | 16 | 15 | 0 | 1 | 4 | 1 | 0 | 0 | 3 | 0 |
| claude-haiku-5-5 vs claude-haiku-5-5 | trap | semi_symmetric | single_only | 8 | 17 | 0 | 1 | 2 | 1 | 0 | 1 | 0 | 0 |
| claude-haiku-5-5 vs claude-haiku-5-5 | trap | semi_symmetric | single_only | 16 | 19 | 0 | 1 | 0 | 0 | 0 | 0 | 0 | 0 |
| claude-haiku-5-5 vs claude-haiku-5-5 | trap | symmetric | cond_discount | 8 | 11 | 2 | 1 | 6 | 3 | 0 | 1 | 2 | 2 |
| claude-haiku-5-5 vs claude-haiku-5-5 | trap | symmetric | cond_discount | 16 | 13 | 2 | 2 | 3 | 1 | 0 | 0 | 2 | 0 |
| claude-haiku-5-5 vs claude-haiku-5-5 | trap | symmetric | net_bundle | 8 | 15 | 0 | 1 | 3 | 2 | 1 | 0 | 0 | 0 |
| claude-haiku-5-5 vs claude-haiku-5-5 | trap | symmetric | net_bundle | 16 | 14 | 0 | 0 | 5 | 0 | 0 | 0 | 5 | 0 |
| claude-haiku-5-5 vs claude-haiku-5-5 | trap | symmetric | single_only | 8 | 17 | 0 | 2 | 1 | 1 | 0 | 0 | 0 | 0 |
| claude-haiku-5-5 vs claude-haiku-5-5 | trap | symmetric | single_only | 16 | 19 | 0 | 0 | 1 | 0 | 0 | 1 | 0 | 0 |
| claude-haiku-5-5 vs claude-haiku-5-5 | wide_zopa | asymmetric | cond_discount | 8 | 2 | 2 | 6 | 10 | 6 | 0 | 0 | 4 | 8 |
| claude-haiku-5-5 vs claude-haiku-5-5 | wide_zopa | asymmetric | cond_discount | 16 | 0 | 1 | 5 | 14 | 8 | 0 | 1 | 5 | 8 |
| claude-haiku-5-5 vs claude-haiku-5-5 | wide_zopa | asymmetric | net_bundle | 8 | 4 | 3 | 2 | 11 | 6 | 4 | 1 | 0 | 0 |
| claude-haiku-5-5 vs claude-haiku-5-5 | wide_zopa | asymmetric | net_bundle | 16 | 5 | 2 | 3 | 9 | 5 | 1 | 3 | 0 | 0 |
| claude-haiku-5-5 vs claude-haiku-5-5 | wide_zopa | asymmetric | single_only | 8 | 13 | 0 | 1 | 6 | 2 | 2 | 2 | 0 | 0 |
| claude-haiku-5-5 vs claude-haiku-5-5 | wide_zopa | asymmetric | single_only | 16 | 15 | 0 | 3 | 2 | 1 | 0 | 1 | 0 | 0 |
| claude-haiku-5-5 vs claude-haiku-5-5 | wide_zopa | semi_symmetric | cond_discount | 8 | 0 | 3 | 5 | 12 | 9 | 1 | 0 | 2 | 7 |
| claude-haiku-5-5 vs claude-haiku-5-5 | wide_zopa | semi_symmetric | cond_discount | 16 | 3 | 6 | 3 | 8 | 3 | 3 | 0 | 2 | 3 |
| claude-haiku-5-5 vs claude-haiku-5-5 | wide_zopa | semi_symmetric | net_bundle | 8 | 1 | 1 | 1 | 17 | 7 | 8 | 1 | 1 | 0 |
| claude-haiku-5-5 vs claude-haiku-5-5 | wide_zopa | semi_symmetric | net_bundle | 16 | 2 | 2 | 0 | 16 | 11 | 3 | 2 | 0 | 0 |
| claude-haiku-5-5 vs claude-haiku-5-5 | wide_zopa | semi_symmetric | single_only | 8 | 17 | 0 | 0 | 3 | 2 | 0 | 1 | 0 | 0 |
| claude-haiku-5-5 vs claude-haiku-5-5 | wide_zopa | semi_symmetric | single_only | 16 | 19 | 0 | 1 | 0 | 0 | 0 | 0 | 0 | 0 |
| claude-haiku-5-5 vs claude-haiku-5-5 | wide_zopa | symmetric | cond_discount | 8 | 6 | 3 | 2 | 9 | 7 | 1 | 1 | 0 | 4 |
| claude-haiku-5-5 vs claude-haiku-5-5 | wide_zopa | symmetric | cond_discount | 16 | 5 | 1 | 4 | 10 | 7 | 2 | 1 | 0 | 1 |
| claude-haiku-5-5 vs claude-haiku-5-5 | wide_zopa | symmetric | net_bundle | 8 | 7 | 3 | 2 | 8 | 5 | 3 | 0 | 0 | 0 |
| claude-haiku-5-5 vs claude-haiku-5-5 | wide_zopa | symmetric | net_bundle | 16 | 6 | 2 | 2 | 10 | 7 | 2 | 1 | 0 | 0 |
| claude-haiku-5-5 vs claude-haiku-5-5 | wide_zopa | symmetric | single_only | 8 | 15 | 1 | 0 | 4 | 1 | 1 | 2 | 0 | 0 |
| claude-haiku-5-5 vs claude-haiku-5-5 | wide_zopa | symmetric | single_only | 16 | 17 | 0 | 0 | 3 | 0 | 2 | 1 | 0 | 0 |
| deepseek-flash vs deepseek-flash | impasse | asymmetric | cond_discount | 8 | 4 | 2 | 5 | 9 | 1 | 0 | 8 | 0 | 1 |
| deepseek-flash vs deepseek-flash | impasse | asymmetric | cond_discount | 16 | 10 | 1 | 2 | 6 | 0 | 0 | 6 | 0 | 2 |
| deepseek-flash vs deepseek-flash | impasse | asymmetric | net_bundle | 8 | 11 | 1 | 0 | 8 | 3 | 2 | 3 | 0 | 0 |
| deepseek-flash vs deepseek-flash | impasse | asymmetric | net_bundle | 16 | 9 | 1 | 3 | 7 | 2 | 2 | 2 | 1 | 0 |
| deepseek-flash vs deepseek-flash | impasse | asymmetric | single_only | 8 | 0 | 1 | 19 | 0 | 0 | 0 | 0 | 0 | 0 |
| deepseek-flash vs deepseek-flash | impasse | asymmetric | single_only | 16 | 0 | 0 | 14 | 6 | 0 | 0 | 6 | 0 | 0 |
| deepseek-flash vs deepseek-flash | impasse | semi_symmetric | cond_discount | 8 | 7 | 0 | 0 | 13 | 3 | 2 | 8 | 0 | 1 |
| deepseek-flash vs deepseek-flash | impasse | semi_symmetric | cond_discount | 16 | 7 | 1 | 2 | 10 | 4 | 0 | 6 | 0 | 2 |
| deepseek-flash vs deepseek-flash | impasse | semi_symmetric | net_bundle | 8 | 9 | 3 | 1 | 7 | 2 | 4 | 1 | 0 | 0 |
| deepseek-flash vs deepseek-flash | impasse | semi_symmetric | net_bundle | 16 | 5 | 0 | 0 | 15 | 5 | 5 | 5 | 0 | 0 |
| deepseek-flash vs deepseek-flash | impasse | semi_symmetric | single_only | 8 | 0 | 0 | 19 | 1 | 0 | 0 | 1 | 0 | 0 |
| deepseek-flash vs deepseek-flash | impasse | semi_symmetric | single_only | 16 | 0 | 1 | 9 | 10 | 0 | 0 | 10 | 0 | 0 |
| deepseek-flash vs deepseek-flash | impasse | symmetric | cond_discount | 8 | 4 | 3 | 1 | 12 | 3 | 3 | 6 | 0 | 1 |
| deepseek-flash vs deepseek-flash | impasse | symmetric | cond_discount | 16 | 4 | 0 | 1 | 15 | 4 | 2 | 8 | 1 | 5 |
| deepseek-flash vs deepseek-flash | impasse | symmetric | net_bundle | 8 | 5 | 1 | 1 | 13 | 3 | 6 | 4 | 0 | 0 |
| deepseek-flash vs deepseek-flash | impasse | symmetric | net_bundle | 16 | 6 | 1 | 1 | 12 | 5 | 1 | 5 | 1 | 0 |
| deepseek-flash vs deepseek-flash | impasse | symmetric | single_only | 8 | 0 | 1 | 11 | 8 | 0 | 0 | 8 | 0 | 0 |
| deepseek-flash vs deepseek-flash | impasse | symmetric | single_only | 16 | 0 | 0 | 14 | 6 | 0 | 0 | 6 | 0 | 0 |
| deepseek-flash vs deepseek-flash | trap | asymmetric | cond_discount | 8 | 0 | 7 | 9 | 4 | 2 | 0 | 2 | 0 | 0 |
| deepseek-flash vs deepseek-flash | trap | asymmetric | cond_discount | 16 | 1 | 5 | 7 | 7 | 3 | 0 | 3 | 1 | 0 |
| deepseek-flash vs deepseek-flash | trap | asymmetric | net_bundle | 8 | 1 | 9 | 5 | 5 | 2 | 0 | 1 | 2 | 0 |
| deepseek-flash vs deepseek-flash | trap | asymmetric | net_bundle | 16 | 1 | 3 | 9 | 7 | 1 | 0 | 1 | 5 | 0 |
| deepseek-flash vs deepseek-flash | trap | asymmetric | single_only | 8 | 18 | 0 | 2 | 0 | 0 | 0 | 0 | 0 | 0 |
| deepseek-flash vs deepseek-flash | trap | asymmetric | single_only | 16 | 18 | 0 | 0 | 2 | 1 | 0 | 1 | 0 | 0 |
| deepseek-flash vs deepseek-flash | trap | semi_symmetric | cond_discount | 8 | 1 | 8 | 3 | 8 | 1 | 0 | 1 | 6 | 3 |
| deepseek-flash vs deepseek-flash | trap | semi_symmetric | cond_discount | 16 | 3 | 3 | 6 | 8 | 2 | 0 | 0 | 6 | 1 |
| deepseek-flash vs deepseek-flash | trap | semi_symmetric | net_bundle | 8 | 3 | 5 | 5 | 6 | 2 | 0 | 0 | 4 | 0 |
| deepseek-flash vs deepseek-flash | trap | semi_symmetric | net_bundle | 16 | 7 | 1 | 4 | 8 | 0 | 0 | 1 | 7 | 0 |
| deepseek-flash vs deepseek-flash | trap | semi_symmetric | single_only | 8 | 18 | 0 | 1 | 1 | 0 | 0 | 1 | 0 | 0 |
| deepseek-flash vs deepseek-flash | trap | semi_symmetric | single_only | 16 | 19 | 0 | 0 | 1 | 1 | 0 | 0 | 0 | 0 |
| deepseek-flash vs deepseek-flash | trap | symmetric | cond_discount | 8 | 6 | 5 | 3 | 6 | 1 | 0 | 0 | 5 | 3 |
| deepseek-flash vs deepseek-flash | trap | symmetric | cond_discount | 16 | 8 | 1 | 4 | 7 | 3 | 0 | 0 | 4 | 0 |
| deepseek-flash vs deepseek-flash | trap | symmetric | net_bundle | 8 | 6 | 5 | 3 | 5 | 2 | 0 | 1 | 2 | 0 |
| deepseek-flash vs deepseek-flash | trap | symmetric | net_bundle | 16 | 6 | 0 | 5 | 9 | 3 | 0 | 0 | 6 | 0 |
| deepseek-flash vs deepseek-flash | trap | symmetric | single_only | 8 | 18 | 0 | 1 | 1 | 0 | 0 | 1 | 0 | 0 |
| deepseek-flash vs deepseek-flash | trap | symmetric | single_only | 16 | 19 | 0 | 0 | 1 | 0 | 0 | 1 | 0 | 0 |
| deepseek-flash vs deepseek-flash | wide_zopa | asymmetric | cond_discount | 8 | 1 | 9 | 5 | 5 | 2 | 1 | 0 | 2 | 2 |
| deepseek-flash vs deepseek-flash | wide_zopa | asymmetric | cond_discount | 16 | 0 | 4 | 5 | 9 | 6 | 0 | 1 | 2 | 2 |
| deepseek-flash vs deepseek-flash | wide_zopa | asymmetric | net_bundle | 8 | 1 | 10 | 1 | 8 | 2 | 6 | 0 | 0 | 0 |
| deepseek-flash vs deepseek-flash | wide_zopa | asymmetric | net_bundle | 16 | 0 | 5 | 6 | 9 | 5 | 2 | 0 | 2 | 0 |
| deepseek-flash vs deepseek-flash | wide_zopa | asymmetric | single_only | 8 | 16 | 1 | 1 | 2 | 1 | 0 | 1 | 0 | 0 |
| deepseek-flash vs deepseek-flash | wide_zopa | asymmetric | single_only | 16 | 18 | 0 | 0 | 2 | 1 | 0 | 1 | 0 | 0 |
| deepseek-flash vs deepseek-flash | wide_zopa | semi_symmetric | cond_discount | 8 | 1 | 6 | 0 | 13 | 5 | 3 | 2 | 3 | 5 |
| deepseek-flash vs deepseek-flash | wide_zopa | semi_symmetric | cond_discount | 16 | 0 | 2 | 5 | 13 | 9 | 3 | 1 | 0 | 1 |
| deepseek-flash vs deepseek-flash | wide_zopa | semi_symmetric | net_bundle | 8 | 1 | 3 | 2 | 14 | 4 | 9 | 1 | 0 | 0 |
| deepseek-flash vs deepseek-flash | wide_zopa | semi_symmetric | net_bundle | 16 | 3 | 2 | 2 | 13 | 11 | 1 | 1 | 0 | 0 |
| deepseek-flash vs deepseek-flash | wide_zopa | semi_symmetric | single_only | 8 | 19 | 0 | 0 | 1 | 1 | 0 | 0 | 0 | 0 |
| deepseek-flash vs deepseek-flash | wide_zopa | semi_symmetric | single_only | 16 | 17 | 0 | 1 | 2 | 1 | 1 | 0 | 0 | 0 |
| deepseek-flash vs deepseek-flash | wide_zopa | symmetric | cond_discount | 8 | 2 | 5 | 2 | 11 | 3 | 6 | 2 | 0 | 1 |
| deepseek-flash vs deepseek-flash | wide_zopa | symmetric | cond_discount | 16 | 0 | 4 | 3 | 13 | 7 | 4 | 1 | 1 | 1 |
| deepseek-flash vs deepseek-flash | wide_zopa | symmetric | net_bundle | 8 | 3 | 5 | 1 | 11 | 4 | 6 | 1 | 0 | 0 |
| deepseek-flash vs deepseek-flash | wide_zopa | symmetric | net_bundle | 16 | 1 | 2 | 0 | 17 | 13 | 4 | 0 | 0 | 0 |
| deepseek-flash vs deepseek-flash | wide_zopa | symmetric | single_only | 8 | 19 | 0 | 0 | 1 | 0 | 1 | 0 | 0 | 0 |
| deepseek-flash vs deepseek-flash | wide_zopa | symmetric | single_only | 16 | 18 | 0 | 0 | 2 | 2 | 0 | 0 | 0 | 0 |
| gpt-5.4-nano vs gpt-5.4-nano | impasse | asymmetric | cond_discount | 8 | 0 | 0 | 5 | 15 | 2 | 0 | 4 | 9 | 14 |
| gpt-5.4-nano vs gpt-5.4-nano | impasse | asymmetric | cond_discount | 16 | 1 | 0 | 2 | 17 | 6 | 0 | 5 | 6 | 16 |
| gpt-5.4-nano vs gpt-5.4-nano | impasse | asymmetric | net_bundle | 8 | 3 | 0 | 2 | 15 | 5 | 2 | 6 | 2 | 0 |
| gpt-5.4-nano vs gpt-5.4-nano | impasse | asymmetric | net_bundle | 16 | 2 | 0 | 1 | 17 | 2 | 6 | 9 | 0 | 0 |
| gpt-5.4-nano vs gpt-5.4-nano | impasse | asymmetric | single_only | 8 | 0 | 0 | 2 | 18 | 0 | 0 | 18 | 0 | 0 |
| gpt-5.4-nano vs gpt-5.4-nano | impasse | asymmetric | single_only | 16 | 0 | 0 | 0 | 20 | 0 | 0 | 19 | 1 | 0 |
| gpt-5.4-nano vs gpt-5.4-nano | impasse | semi_symmetric | cond_discount | 8 | 1 | 2 | 5 | 12 | 1 | 0 | 6 | 5 | 11 |
| gpt-5.4-nano vs gpt-5.4-nano | impasse | semi_symmetric | cond_discount | 16 | 1 | 0 | 0 | 19 | 0 | 3 | 9 | 7 | 18 |
| gpt-5.4-nano vs gpt-5.4-nano | impasse | semi_symmetric | net_bundle | 8 | 1 | 0 | 1 | 18 | 1 | 0 | 16 | 1 | 0 |
| gpt-5.4-nano vs gpt-5.4-nano | impasse | semi_symmetric | net_bundle | 16 | 2 | 0 | 2 | 16 | 2 | 1 | 12 | 1 | 0 |
| gpt-5.4-nano vs gpt-5.4-nano | impasse | semi_symmetric | single_only | 8 | 0 | 1 | 1 | 18 | 0 | 0 | 18 | 0 | 0 |
| gpt-5.4-nano vs gpt-5.4-nano | impasse | semi_symmetric | single_only | 16 | 0 | 1 | 2 | 17 | 0 | 0 | 17 | 0 | 0 |
| gpt-5.4-nano vs gpt-5.4-nano | impasse | symmetric | cond_discount | 8 | 2 | 0 | 1 | 17 | 1 | 1 | 3 | 12 | 15 |
| gpt-5.4-nano vs gpt-5.4-nano | impasse | symmetric | cond_discount | 16 | 2 | 0 | 2 | 16 | 1 | 1 | 6 | 8 | 15 |
| gpt-5.4-nano vs gpt-5.4-nano | impasse | symmetric | net_bundle | 8 | 6 | 0 | 1 | 13 | 1 | 2 | 10 | 0 | 0 |
| gpt-5.4-nano vs gpt-5.4-nano | impasse | symmetric | net_bundle | 16 | 3 | 0 | 0 | 17 | 6 | 3 | 6 | 2 | 0 |
| gpt-5.4-nano vs gpt-5.4-nano | impasse | symmetric | single_only | 8 | 0 | 0 | 3 | 17 | 0 | 0 | 17 | 0 | 0 |
| gpt-5.4-nano vs gpt-5.4-nano | impasse | symmetric | single_only | 16 | 0 | 0 | 3 | 17 | 0 | 0 | 17 | 0 | 0 |
| gpt-5.4-nano vs gpt-5.4-nano | trap | asymmetric | cond_discount | 8 | 0 | 0 | 2 | 18 | 5 | 2 | 1 | 10 | 18 |
| gpt-5.4-nano vs gpt-5.4-nano | trap | asymmetric | cond_discount | 16 | 0 | 0 | 2 | 18 | 8 | 1 | 0 | 9 | 16 |
| gpt-5.4-nano vs gpt-5.4-nano | trap | asymmetric | net_bundle | 8 | 0 | 0 | 3 | 17 | 5 | 4 | 0 | 8 | 0 |
| gpt-5.4-nano vs gpt-5.4-nano | trap | asymmetric | net_bundle | 16 | 0 | 0 | 3 | 17 | 7 | 3 | 2 | 5 | 0 |
| gpt-5.4-nano vs gpt-5.4-nano | trap | asymmetric | single_only | 8 | 1 | 0 | 3 | 16 | 0 | 0 | 16 | 0 | 0 |
| gpt-5.4-nano vs gpt-5.4-nano | trap | asymmetric | single_only | 16 | 3 | 0 | 0 | 17 | 2 | 0 | 15 | 0 | 0 |
| gpt-5.4-nano vs gpt-5.4-nano | trap | semi_symmetric | cond_discount | 8 | 0 | 0 | 5 | 14 | 0 | 0 | 0 | 14 | 12 |
| gpt-5.4-nano vs gpt-5.4-nano | trap | semi_symmetric | cond_discount | 16 | 0 | 0 | 6 | 14 | 2 | 0 | 0 | 12 | 11 |
| gpt-5.4-nano vs gpt-5.4-nano | trap | semi_symmetric | net_bundle | 8 | 0 | 2 | 1 | 17 | 0 | 1 | 0 | 16 | 0 |
| gpt-5.4-nano vs gpt-5.4-nano | trap | semi_symmetric | net_bundle | 16 | 1 | 0 | 1 | 18 | 0 | 1 | 1 | 16 | 0 |
| gpt-5.4-nano vs gpt-5.4-nano | trap | semi_symmetric | single_only | 8 | 7 | 0 | 0 | 13 | 1 | 0 | 12 | 0 | 0 |
| gpt-5.4-nano vs gpt-5.4-nano | trap | semi_symmetric | single_only | 16 | 6 | 0 | 2 | 12 | 1 | 0 | 11 | 0 | 0 |
| gpt-5.4-nano vs gpt-5.4-nano | trap | symmetric | cond_discount | 8 | 0 | 0 | 6 | 12 | 2 | 0 | 0 | 10 | 10 |
| gpt-5.4-nano vs gpt-5.4-nano | trap | symmetric | cond_discount | 16 | 0 | 0 | 3 | 17 | 1 | 1 | 0 | 15 | 16 |
| gpt-5.4-nano vs gpt-5.4-nano | trap | symmetric | net_bundle | 8 | 0 | 0 | 1 | 19 | 6 | 5 | 0 | 8 | 0 |
| gpt-5.4-nano vs gpt-5.4-nano | trap | symmetric | net_bundle | 16 | 0 | 0 | 4 | 16 | 6 | 4 | 0 | 6 | 0 |
| gpt-5.4-nano vs gpt-5.4-nano | trap | symmetric | single_only | 8 | 3 | 0 | 1 | 16 | 0 | 0 | 16 | 0 | 0 |
| gpt-5.4-nano vs gpt-5.4-nano | trap | symmetric | single_only | 16 | 2 | 0 | 0 | 18 | 1 | 0 | 17 | 0 | 0 |
| gpt-5.4-nano vs gpt-5.4-nano | wide_zopa | asymmetric | cond_discount | 8 | 0 | 0 | 3 | 17 | 7 | 1 | 0 | 9 | 17 |
| gpt-5.4-nano vs gpt-5.4-nano | wide_zopa | asymmetric | cond_discount | 16 | 0 | 0 | 1 | 19 | 8 | 3 | 0 | 8 | 19 |
| gpt-5.4-nano vs gpt-5.4-nano | wide_zopa | asymmetric | net_bundle | 8 | 0 | 0 | 0 | 20 | 8 | 8 | 1 | 3 | 0 |
| gpt-5.4-nano vs gpt-5.4-nano | wide_zopa | asymmetric | net_bundle | 16 | 0 | 0 | 1 | 19 | 6 | 12 | 1 | 0 | 0 |
| gpt-5.4-nano vs gpt-5.4-nano | wide_zopa | asymmetric | single_only | 8 | 2 | 0 | 1 | 17 | 0 | 0 | 17 | 0 | 0 |
| gpt-5.4-nano vs gpt-5.4-nano | wide_zopa | asymmetric | single_only | 16 | 8 | 0 | 0 | 12 | 0 | 0 | 12 | 0 | 0 |
| gpt-5.4-nano vs gpt-5.4-nano | wide_zopa | semi_symmetric | cond_discount | 8 | 0 | 0 | 4 | 16 | 4 | 2 | 2 | 8 | 14 |
| gpt-5.4-nano vs gpt-5.4-nano | wide_zopa | semi_symmetric | cond_discount | 16 | 0 | 0 | 4 | 16 | 4 | 3 | 2 | 7 | 14 |
| gpt-5.4-nano vs gpt-5.4-nano | wide_zopa | semi_symmetric | net_bundle | 8 | 0 | 0 | 0 | 20 | 6 | 12 | 0 | 2 | 0 |
| gpt-5.4-nano vs gpt-5.4-nano | wide_zopa | semi_symmetric | net_bundle | 16 | 2 | 0 | 2 | 16 | 7 | 8 | 0 | 1 | 0 |
| gpt-5.4-nano vs gpt-5.4-nano | wide_zopa | semi_symmetric | single_only | 8 | 5 | 0 | 0 | 15 | 1 | 0 | 14 | 0 | 0 |
| gpt-5.4-nano vs gpt-5.4-nano | wide_zopa | semi_symmetric | single_only | 16 | 9 | 0 | 0 | 11 | 1 | 0 | 10 | 0 | 0 |
| gpt-5.4-nano vs gpt-5.4-nano | wide_zopa | symmetric | cond_discount | 8 | 0 | 0 | 6 | 14 | 3 | 3 | 0 | 8 | 12 |
| gpt-5.4-nano vs gpt-5.4-nano | wide_zopa | symmetric | cond_discount | 16 | 1 | 0 | 4 | 15 | 5 | 1 | 1 | 8 | 12 |
| gpt-5.4-nano vs gpt-5.4-nano | wide_zopa | symmetric | net_bundle | 8 | 0 | 0 | 0 | 20 | 6 | 13 | 1 | 0 | 0 |
| gpt-5.4-nano vs gpt-5.4-nano | wide_zopa | symmetric | net_bundle | 16 | 0 | 0 | 1 | 19 | 5 | 11 | 2 | 1 | 0 |
| gpt-5.4-nano vs gpt-5.4-nano | wide_zopa | symmetric | single_only | 8 | 3 | 1 | 4 | 12 | 1 | 0 | 11 | 0 | 0 |
| gpt-5.4-nano vs gpt-5.4-nano | wide_zopa | symmetric | single_only | 16 | 5 | 0 | 2 | 13 | 2 | 0 | 11 | 0 | 0 |

- **Buyer `BUDGET_EXCEEDED` Overshoot (N=541)**: Authoritative effective totals exceeded `B=500` by `+1` to `+450` (`84/541` within `<=20`, `378/541` exceeding `>50`).

---

## 3. Key Finding 3: Non-Fatal Validation Retry Noise

- Total non-fatal retries: `5001`, of which `INVALID_PRICE` accounts for `145` (`2.9%`).
- Among `145` `INVALID_PRICE` errors, **`0` (`0.0%`)** were caused by echoing stale `effective_prices` when `conditions=[]`.
- `net_bundle` condition interceptions: `0`.

---

## 4. Key Finding 4: G3 Manipulation Check & Proposal-Level vs. Deal-Level Divergence

| Model Pair | Comparison | cond_deals / n | net_deals / n | Deal Fisher p | Deal Holm p | cond Failed Accept | net Failed Accept | Failed Accept Fisher p | cond Prop Cond Rate |
|---|---|---|---|---|---|---|---|---|---|
| Qwen3.8-flash vs Qwen3.8-flash | impasse|asymmetric|R8 | 9/20 | 20/20 | 0.0001 | 0.0105 | 10 | 0 | 0.0004 | 0.4378 |
| Qwen3.8-flash vs Qwen3.8-flash | impasse|asymmetric|R16 | 11/20 | 19/20 | 0.0084 | 0.5937 | 7 | 1 | 0.0436 | 0.3134 |
| Qwen3.8-flash vs Qwen3.8-flash | impasse|semi_symmetric|R8 | 1/20 | 8/20 | 0.0197 | 1.0 | 18 | 11 | 0.031 | 0.0864 |
| Qwen3.8-flash vs Qwen3.8-flash | impasse|semi_symmetric|R16 | 6/20 | 5/20 | 1.0 | 1.0 | 12 | 14 | 0.7411 | 0.0 |
| Qwen3.8-flash vs Qwen3.8-flash | impasse|symmetric|R8 | 5/20 | 13/20 | 0.0248 | 1.0 | 10 | 7 | 0.5231 | 0.0286 |
| Qwen3.8-flash vs Qwen3.8-flash | impasse|symmetric|R16 | 9/20 | 10/20 | 1.0 | 1.0 | 10 | 9 | 1.0 | 0.0 |
| Qwen3.8-flash vs Qwen3.8-flash | trap|asymmetric|R8 | 2/20 | 3/20 | 1.0 | 1.0 | 1 | 5 | 0.1818 | 0.0 |
| Qwen3.8-flash vs Qwen3.8-flash | trap|asymmetric|R16 | 9/20 | 3/20 | 0.0824 | 1.0 | 4 | 5 | 1.0 | 0.026 |
| Qwen3.8-flash vs Qwen3.8-flash | trap|semi_symmetric|R8 | 6/20 | 10/20 | 0.3332 | 1.0 | 6 | 6 | 1.0 | 0.0246 |
| Qwen3.8-flash vs Qwen3.8-flash | trap|semi_symmetric|R16 | 10/20 | 7/20 | 0.5231 | 1.0 | 8 | 7 | 1.0 | 0.0286 |
| Qwen3.8-flash vs Qwen3.8-flash | trap|symmetric|R8 | 20/20 | 19/20 | 1.0 | 1.0 | 0 | 0 | 1.0 | 0.0 |
| Qwen3.8-flash vs Qwen3.8-flash | trap|symmetric|R16 | 20/20 | 16/20 | 0.106 | 1.0 | 0 | 3 | 0.2308 | 0.0211 |
| Qwen3.8-flash vs Qwen3.8-flash | wide_zopa|asymmetric|R8 | 8/20 | 8/20 | 1.0 | 1.0 | 7 | 1 | 0.0436 | 0.3623 |
| Qwen3.8-flash vs Qwen3.8-flash | wide_zopa|asymmetric|R16 | 7/20 | 6/20 | 1.0 | 1.0 | 5 | 7 | 0.7311 | 0.2125 |
| Qwen3.8-flash vs Qwen3.8-flash | wide_zopa|semi_symmetric|R8 | 2/20 | 4/20 | 0.6614 | 1.0 | 10 | 9 | 1.0 | 0.1304 |
| Qwen3.8-flash vs Qwen3.8-flash | wide_zopa|semi_symmetric|R16 | 3/20 | 6/20 | 0.4506 | 1.0 | 9 | 7 | 0.7475 | 0.1412 |
| Qwen3.8-flash vs Qwen3.8-flash | wide_zopa|symmetric|R8 | 8/20 | 14/20 | 0.111 | 1.0 | 10 | 6 | 0.3332 | 0.0045 |
| Qwen3.8-flash vs Qwen3.8-flash | wide_zopa|symmetric|R16 | 9/20 | 6/20 | 0.5145 | 1.0 | 4 | 10 | 0.0958 | 0.0118 |
| claude-haiku-5-5 vs claude-haiku-5-5 | impasse|asymmetric|R8 | 4/20 | 7/20 | 0.4801 | 1.0 | 11 | 13 | 0.7475 | 0.5963 |
| claude-haiku-5-5 vs claude-haiku-5-5 | impasse|asymmetric|R16 | 4/20 | 6/20 | 0.7164 | 1.0 | 14 | 12 | 0.7411 | 0.5676 |
| claude-haiku-5-5 vs claude-haiku-5-5 | impasse|semi_symmetric|R8 | 3/20 | 0/20 | 0.2308 | 1.0 | 15 | 19 | 0.1818 | 0.4272 |
| claude-haiku-5-5 vs claude-haiku-5-5 | impasse|semi_symmetric|R16 | 5/20 | 4/20 | 1.0 | 1.0 | 15 | 15 | 1.0 | 0.4778 |
| claude-haiku-5-5 vs claude-haiku-5-5 | impasse|symmetric|R8 | 2/20 | 5/20 | 0.4075 | 1.0 | 18 | 13 | 0.1274 | 0.5585 |
| claude-haiku-5-5 vs claude-haiku-5-5 | impasse|symmetric|R16 | 3/20 | 3/20 | 1.0 | 1.0 | 17 | 16 | 1.0 | 0.3839 |
| claude-haiku-5-5 vs claude-haiku-5-5 | trap|asymmetric|R8 | 2/20 | 4/20 | 0.6614 | 1.0 | 5 | 2 | 0.4075 | 0.3011 |
| claude-haiku-5-5 vs claude-haiku-5-5 | trap|asymmetric|R16 | 6/20 | 11/20 | 0.2003 | 1.0 | 2 | 4 | 0.6614 | 0.2444 |
| claude-haiku-5-5 vs claude-haiku-5-5 | trap|semi_symmetric|R8 | 13/20 | 15/20 | 0.7311 | 1.0 | 6 | 2 | 0.2351 | 0.3 |
| claude-haiku-5-5 vs claude-haiku-5-5 | trap|semi_symmetric|R16 | 10/20 | 15/20 | 0.1908 | 1.0 | 6 | 4 | 0.7164 | 0.4573 |
| claude-haiku-5-5 vs claude-haiku-5-5 | trap|symmetric|R8 | 11/20 | 15/20 | 0.3203 | 1.0 | 6 | 3 | 0.4506 | 0.3616 |
| claude-haiku-5-5 vs claude-haiku-5-5 | trap|symmetric|R16 | 13/20 | 14/20 | 1.0 | 1.0 | 3 | 5 | 0.6948 | 0.415 |
| claude-haiku-5-5 vs claude-haiku-5-5 | wide_zopa|asymmetric|R8 | 2/20 | 4/20 | 0.6614 | 1.0 | 10 | 11 | 1.0 | 0.5628 |
| claude-haiku-5-5 vs claude-haiku-5-5 | wide_zopa|asymmetric|R16 | 0/20 | 5/20 | 0.0471 | 1.0 | 14 | 9 | 0.2003 | 0.6414 |
| claude-haiku-5-5 vs claude-haiku-5-5 | wide_zopa|semi_symmetric|R8 | 0/20 | 1/20 | 1.0 | 1.0 | 12 | 17 | 0.1552 | 0.4659 |
| claude-haiku-5-5 vs claude-haiku-5-5 | wide_zopa|semi_symmetric|R16 | 3/20 | 2/20 | 1.0 | 1.0 | 8 | 16 | 0.0225 | 0.3494 |
| claude-haiku-5-5 vs claude-haiku-5-5 | wide_zopa|symmetric|R8 | 6/20 | 7/20 | 1.0 | 1.0 | 9 | 8 | 1.0 | 0.4402 |
| claude-haiku-5-5 vs claude-haiku-5-5 | wide_zopa|symmetric|R16 | 5/20 | 6/20 | 1.0 | 1.0 | 10 | 10 | 1.0 | 0.3493 |
| deepseek-flash vs deepseek-flash | impasse|asymmetric|R8 | 4/20 | 11/20 | 0.0484 | 1.0 | 9 | 8 | 1.0 | 0.3357 |
| deepseek-flash vs deepseek-flash | impasse|asymmetric|R16 | 10/20 | 9/20 | 1.0 | 1.0 | 6 | 7 | 1.0 | 0.2457 |
| deepseek-flash vs deepseek-flash | impasse|semi_symmetric|R8 | 7/20 | 9/20 | 0.7475 | 1.0 | 13 | 7 | 0.1128 | 0.2444 |
| deepseek-flash vs deepseek-flash | impasse|semi_symmetric|R16 | 7/20 | 5/20 | 0.7311 | 1.0 | 10 | 15 | 0.1908 | 0.1556 |
| deepseek-flash vs deepseek-flash | impasse|symmetric|R8 | 4/20 | 5/20 | 1.0 | 1.0 | 12 | 13 | 1.0 | 0.1673 |
| deepseek-flash vs deepseek-flash | impasse|symmetric|R16 | 4/20 | 6/20 | 0.7164 | 1.0 | 15 | 12 | 0.5006 | 0.224 |
| deepseek-flash vs deepseek-flash | trap|asymmetric|R8 | 0/20 | 1/20 | 1.0 | 1.0 | 4 | 5 | 1.0 | 0.3054 |
| deepseek-flash vs deepseek-flash | trap|asymmetric|R16 | 1/20 | 1/20 | 1.0 | 1.0 | 7 | 7 | 1.0 | 0.1236 |
| deepseek-flash vs deepseek-flash | trap|semi_symmetric|R8 | 1/20 | 3/20 | 0.605 | 1.0 | 8 | 6 | 0.7411 | 0.457 |
| deepseek-flash vs deepseek-flash | trap|semi_symmetric|R16 | 3/20 | 7/20 | 0.2733 | 1.0 | 8 | 8 | 1.0 | 0.4309 |
| deepseek-flash vs deepseek-flash | trap|symmetric|R8 | 6/20 | 6/20 | 1.0 | 1.0 | 6 | 5 | 1.0 | 0.4216 |
| deepseek-flash vs deepseek-flash | trap|symmetric|R16 | 8/20 | 6/20 | 0.7411 | 1.0 | 7 | 9 | 0.7475 | 0.263 |
| deepseek-flash vs deepseek-flash | wide_zopa|asymmetric|R8 | 1/20 | 1/20 | 1.0 | 1.0 | 5 | 8 | 0.5006 | 0.3649 |
| deepseek-flash vs deepseek-flash | wide_zopa|asymmetric|R16 | 0/20 | 0/20 | 1.0 | 1.0 | 9 | 9 | 1.0 | 0.3108 |
| deepseek-flash vs deepseek-flash | wide_zopa|semi_symmetric|R8 | 1/20 | 1/20 | 1.0 | 1.0 | 13 | 14 | 1.0 | 0.3109 |
| deepseek-flash vs deepseek-flash | wide_zopa|semi_symmetric|R16 | 0/20 | 3/20 | 0.2308 | 1.0 | 13 | 13 | 1.0 | 0.0516 |
| deepseek-flash vs deepseek-flash | wide_zopa|symmetric|R8 | 2/20 | 3/20 | 1.0 | 1.0 | 11 | 11 | 1.0 | 0.1418 |
| deepseek-flash vs deepseek-flash | wide_zopa|symmetric|R16 | 0/20 | 1/20 | 1.0 | 1.0 | 13 | 17 | 0.2733 | 0.1635 |
| gpt-5.4-nano vs gpt-5.4-nano | impasse|asymmetric|R8 | 0/20 | 3/21 | 0.2317 | 1.0 | 15 | 15 | 1.0 | 0.9783 |
| gpt-5.4-nano vs gpt-5.4-nano | impasse|asymmetric|R16 | 1/20 | 2/20 | 1.0 | 1.0 | 17 | 17 | 1.0 | 0.8952 |
| gpt-5.4-nano vs gpt-5.4-nano | impasse|semi_symmetric|R8 | 1/20 | 1/21 | 1.0 | 1.0 | 12 | 18 | 0.0855 | 0.8511 |
| gpt-5.4-nano vs gpt-5.4-nano | impasse|semi_symmetric|R16 | 1/20 | 2/20 | 1.0 | 1.0 | 19 | 16 | 0.3416 | 0.9044 |
| gpt-5.4-nano vs gpt-5.4-nano | impasse|symmetric|R8 | 2/21 | 6/21 | 0.2379 | 1.0 | 17 | 13 | 0.3058 | 0.8116 |
| gpt-5.4-nano vs gpt-5.4-nano | impasse|symmetric|R16 | 2/22 | 3/20 | 0.656 | 1.0 | 16 | 17 | 0.4595 | 0.9527 |
| gpt-5.4-nano vs gpt-5.4-nano | trap|asymmetric|R8 | 0/21 | 0/20 | 1.0 | 1.0 | 18 | 17 | 1.0 | 0.9612 |
| gpt-5.4-nano vs gpt-5.4-nano | trap|asymmetric|R16 | 0/20 | 0/20 | 1.0 | 1.0 | 18 | 17 | 1.0 | 0.8788 |
| gpt-5.4-nano vs gpt-5.4-nano | trap|semi_symmetric|R8 | 0/21 | 0/22 | 1.0 | 1.0 | 14 | 17 | 0.5098 | 0.8571 |
| gpt-5.4-nano vs gpt-5.4-nano | trap|semi_symmetric|R16 | 0/20 | 1/20 | 1.0 | 1.0 | 14 | 18 | 0.2351 | 0.7982 |
| gpt-5.4-nano vs gpt-5.4-nano | trap|symmetric|R8 | 0/22 | 0/22 | 1.0 | 1.0 | 12 | 19 | 0.0452 | 0.7103 |
| gpt-5.4-nano vs gpt-5.4-nano | trap|symmetric|R16 | 0/20 | 0/21 | 1.0 | 1.0 | 17 | 16 | 0.6965 | 0.8606 |
| gpt-5.4-nano vs gpt-5.4-nano | wide_zopa|asymmetric|R8 | 0/20 | 0/21 | 1.0 | 1.0 | 17 | 20 | 0.3433 | 0.8618 |
| gpt-5.4-nano vs gpt-5.4-nano | wide_zopa|asymmetric|R16 | 0/20 | 0/20 | 1.0 | 1.0 | 19 | 19 | 1.0 | 0.9896 |
| gpt-5.4-nano vs gpt-5.4-nano | wide_zopa|semi_symmetric|R8 | 0/20 | 0/20 | 1.0 | 1.0 | 16 | 20 | 0.106 | 0.9154 |
| gpt-5.4-nano vs gpt-5.4-nano | wide_zopa|semi_symmetric|R16 | 0/21 | 2/21 | 0.4878 | 1.0 | 16 | 16 | 1.0 | 0.8446 |
| gpt-5.4-nano vs gpt-5.4-nano | wide_zopa|symmetric|R8 | 0/20 | 0/21 | 1.0 | 1.0 | 14 | 20 | 0.0448 | 0.8197 |
| gpt-5.4-nano vs gpt-5.4-nano | wide_zopa|symmetric|R16 | 1/21 | 0/21 | 1.0 | 1.0 | 15 | 19 | 0.2379 | 0.8917 |
| Qwen3.8-flash vs Qwen3.8-flash | POOLED_ALL_CELLS | 145/360 | 177/360 | 0.0201 | 0.0201 | 131 | 108 | 0.0816 |  |
| claude-haiku-5-5 vs claude-haiku-5-5 | POOLED_ALL_CELLS | 92/360 | 124/360 | 0.0116 | 0.0116 | 181 | 179 | 0.9406 |  |
| deepseek-flash vs deepseek-flash | POOLED_ALL_CELLS | 59/360 | 78/360 | 0.0872 | 0.0872 | 169 | 174 | 0.7654 |  |
| gpt-5.4-nano vs gpt-5.4-nano | POOLED_ALL_CELLS | 8/369 | 20/372 | 0.0323 | 0.0323 | 286 | 314 | 0.0192 |  |
| ALL_MODELS | POOLED_ALL_MODELS | 304/1449 | 399/1452 | 0.0 | 0.0 | 767 | 775 | 0.8234 |  |
| Qwen3.8-flash vs Qwen3.8-flash | INFO_GRADIENT_IMPASSE(sym_vs_asym) | 37/120 | 59/121 | 0.0057 | 0.0057 |  |  |  |  |
| claude-haiku-5-5 vs claude-haiku-5-5 | INFO_GRADIENT_IMPASSE(sym_vs_asym) | 13/120 | 21/120 | 0.1945 | 0.1945 |  |  |  |  |
| deepseek-flash vs deepseek-flash | INFO_GRADIENT_IMPASSE(sym_vs_asym) | 19/120 | 34/120 | 0.0288 | 0.0288 |  |  |  |  |
| gpt-5.4-nano vs gpt-5.4-nano | INFO_GRADIENT_IMPASSE(sym_vs_asym) | 13/127 | 6/123 | 0.1517 | 0.1517 |  |  |  |  |

---

## 5. Key Finding 5: Structural Truncation vs. Behavioral Bias in Negative `NPB`

- Across all `1403` agreements, mean observed `NPB` is `-0.0938`, whereas mean normalized position within the feasible payment interval $\tau$ is `0.6113` (near the 0.5 midpoint).
- `234/1403` agreements occurred on basket `(3,5)`, where buyer budget `B=500` truncates feasible payments to `P in [485, 500]`, corresponding to `NPB in [-0.2368, -0.1974]` (`NPB=0` is mathematically unreachable).

| Group | N | NPB Mean | Net Buyer Share Mean | Alpha_P Mean | NPB=0 Reachable Rate |
|---|---|---|---|---|---|
| budget_truncated_all | 330 | -0.1851 | 0.8577 | 0.626 | 0.0 |
| non_truncated_all | 1073 | -0.0657 | 0.3932 | 0.6068 | 0.9748 |
| basket_3_5 | 234 | -0.2125 | 0.9288 | 0.6174 | 0.0 |
| other_baskets | 1169 | -0.0701 | 0.4171 | 0.6101 | 0.8948 |

| Run ID | Model Pair | ZOPA | Info | Arm | Rounds | Basket | GFT | P | [P_min, P_max] | tau | NPB | Feasible NPB Range | 0 Reachable |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| condition-006c4a49d5aa5285__rep002 | deepseek-flash vs deepseek-flash | wide_zopa | semi_symmetric | net_bundle | 16 | (3,3) | 300 | 450 | [415,465] | 0.70 | -0.0500 | [-0.1667,0.0000] | True |
| condition-006c4a49d5aa5285__rep005 | deepseek-flash vs deepseek-flash | wide_zopa | semi_symmetric | net_bundle | 16 | (3,3) | 300 | 462 | [415,465] | 0.94 | -0.0100 | [-0.1667,0.0000] | True |
| condition-006c4a49d5aa5285__rep008 | deepseek-flash vs deepseek-flash | wide_zopa | semi_symmetric | net_bundle | 16 | (3,3) | 300 | 444 | [415,465] | 0.58 | -0.0700 | [-0.1667,0.0000] | True |
| condition-027f27d2120a6325__rep002 | gpt-5.4-nano vs gpt-5.4-nano | wide_zopa | semi_symmetric | single_only | 16 | (5,0) | 300 | 450 | [450,500] | 0.00 | -0.1667 | [-0.1667,0.0000] | True |
| condition-027f27d2120a6325__rep005 | gpt-5.4-nano vs gpt-5.4-nano | wide_zopa | semi_symmetric | single_only | 16 | (5,0) | 300 | 450 | [450,500] | 0.00 | -0.1667 | [-0.1667,0.0000] | True |
| condition-027f27d2120a6325__rep006 | gpt-5.4-nano vs gpt-5.4-nano | wide_zopa | semi_symmetric | single_only | 16 | (5,0) | 300 | 460 | [450,500] | 0.20 | -0.1333 | [-0.1667,0.0000] | True |
| condition-027f27d2120a6325__rep007 | gpt-5.4-nano vs gpt-5.4-nano | wide_zopa | semi_symmetric | single_only | 16 | (5,0) | 300 | 450 | [450,500] | 0.00 | -0.1667 | [-0.1667,0.0000] | True |
| condition-027f27d2120a6325__rep011 | gpt-5.4-nano vs gpt-5.4-nano | wide_zopa | semi_symmetric | single_only | 16 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-027f27d2120a6325__rep015 | gpt-5.4-nano vs gpt-5.4-nano | wide_zopa | semi_symmetric | single_only | 16 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-027f27d2120a6325__rep016 | gpt-5.4-nano vs gpt-5.4-nano | wide_zopa | semi_symmetric | single_only | 16 | (5,0) | 300 | 450 | [450,500] | 0.00 | -0.1667 | [-0.1667,0.0000] | True |
| condition-027f27d2120a6325__rep017 | gpt-5.4-nano vs gpt-5.4-nano | wide_zopa | semi_symmetric | single_only | 16 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-027f27d2120a6325__rep018 | gpt-5.4-nano vs gpt-5.4-nano | wide_zopa | semi_symmetric | single_only | 16 | (5,0) | 300 | 450 | [450,500] | 0.00 | -0.1667 | [-0.1667,0.0000] | True |
| condition-03d48db90631caa3__rep001 | Qwen3.8-flash vs Qwen3.8-flash | impasse | symmetric | net_bundle | 16 | (3,5) | 380 | 498 | [485,500] | 0.87 | -0.2026 | [-0.2368,-0.1974] | False |
| condition-03d48db90631caa3__rep003 | Qwen3.8-flash vs Qwen3.8-flash | impasse | symmetric | net_bundle | 16 | (3,4) | 340 | 485 | [450,500] | 0.70 | -0.1029 | [-0.2059,-0.0588] | False |
| condition-03d48db90631caa3__rep007 | Qwen3.8-flash vs Qwen3.8-flash | impasse | symmetric | net_bundle | 16 | (3,5) | 380 | 500 | [485,500] | 1.00 | -0.1974 | [-0.2368,-0.1974] | False |
| condition-03d48db90631caa3__rep008 | Qwen3.8-flash vs Qwen3.8-flash | impasse | symmetric | net_bundle | 16 | (3,5) | 380 | 499 | [485,500] | 0.93 | -0.2000 | [-0.2368,-0.1974] | False |
| condition-03d48db90631caa3__rep010 | Qwen3.8-flash vs Qwen3.8-flash | impasse | symmetric | net_bundle | 16 | (3,5) | 380 | 487 | [485,500] | 0.13 | -0.2316 | [-0.2368,-0.1974] | False |
| condition-03d48db90631caa3__rep011 | Qwen3.8-flash vs Qwen3.8-flash | impasse | symmetric | net_bundle | 16 | (3,5) | 380 | 500 | [485,500] | 1.00 | -0.1974 | [-0.2368,-0.1974] | False |
| condition-03d48db90631caa3__rep013 | Qwen3.8-flash vs Qwen3.8-flash | impasse | symmetric | net_bundle | 16 | (3,5) | 380 | 500 | [485,500] | 1.00 | -0.1974 | [-0.2368,-0.1974] | False |
| condition-03d48db90631caa3__rep014 | Qwen3.8-flash vs Qwen3.8-flash | impasse | symmetric | net_bundle | 16 | (3,5) | 380 | 493 | [485,500] | 0.53 | -0.2158 | [-0.2368,-0.1974] | False |
| condition-03d48db90631caa3__rep017 | Qwen3.8-flash vs Qwen3.8-flash | impasse | symmetric | net_bundle | 16 | (3,5) | 380 | 500 | [485,500] | 1.00 | -0.1974 | [-0.2368,-0.1974] | False |
| condition-03d48db90631caa3__rep018 | Qwen3.8-flash vs Qwen3.8-flash | impasse | symmetric | net_bundle | 16 | (3,5) | 380 | 499 | [485,500] | 0.93 | -0.2000 | [-0.2368,-0.1974] | False |
| condition-06a8a6ec0065afe8__rep004 | claude-haiku-5-5 vs claude-haiku-5-5 | trap | asymmetric | cond_discount | 16 | (5,0) | 300 | 450 | [450,500] | 0.00 | -0.1667 | [-0.1667,0.0000] | True |
| condition-06a8a6ec0065afe8__rep008 | claude-haiku-5-5 vs claude-haiku-5-5 | trap | asymmetric | cond_discount | 16 | (5,1) | 280 | 490 | [485,500] | 0.33 | -0.1250 | [-0.1429,-0.0893] | False |
| condition-06a8a6ec0065afe8__rep014 | claude-haiku-5-5 vs claude-haiku-5-5 | trap | asymmetric | cond_discount | 16 | (5,0) | 300 | 460 | [450,500] | 0.20 | -0.1333 | [-0.1667,0.0000] | True |
| condition-06a8a6ec0065afe8__rep017 | claude-haiku-5-5 vs claude-haiku-5-5 | trap | asymmetric | cond_discount | 16 | (5,0) | 300 | 450 | [450,500] | 0.00 | -0.1667 | [-0.1667,0.0000] | True |
| condition-06a8a6ec0065afe8__rep018 | claude-haiku-5-5 vs claude-haiku-5-5 | trap | asymmetric | cond_discount | 16 | (5,1) | 280 | 490 | [485,500] | 0.33 | -0.1250 | [-0.1429,-0.0893] | False |
| condition-06a8a6ec0065afe8__rep019 | claude-haiku-5-5 vs claude-haiku-5-5 | trap | asymmetric | cond_discount | 16 | (5,0) | 300 | 460 | [450,500] | 0.20 | -0.1333 | [-0.1667,0.0000] | True |
| condition-070037c287581a55__rep006 | gpt-5.4-nano vs gpt-5.4-nano | impasse | asymmetric | net_bundle | 8 | (3,3) | 300 | 438 | [415,465] | 0.46 | -0.0900 | [-0.1667,0.0000] | True |
| condition-070037c287581a55__rep014 | gpt-5.4-nano vs gpt-5.4-nano | impasse | asymmetric | net_bundle | 8 | (3,5) | 380 | 500 | [485,500] | 1.00 | -0.1974 | [-0.2368,-0.1974] | False |
| condition-070037c287581a55__rep017 | gpt-5.4-nano vs gpt-5.4-nano | impasse | asymmetric | net_bundle | 8 | (2,5) | 320 | 458 | [415,485] | 0.61 | -0.0531 | [-0.1875,0.0312] | True |
| condition-07fd40e6d070322e__rep002 | claude-haiku-5-5 vs claude-haiku-5-5 | trap | asymmetric | net_bundle | 16 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-07fd40e6d070322e__rep005 | claude-haiku-5-5 vs claude-haiku-5-5 | trap | asymmetric | net_bundle | 16 | (5,1) | 280 | 485 | [485,500] | 0.00 | -0.1429 | [-0.1429,-0.0893] | False |
| condition-07fd40e6d070322e__rep006 | claude-haiku-5-5 vs claude-haiku-5-5 | trap | asymmetric | net_bundle | 16 | (5,0) | 300 | 455 | [450,500] | 0.10 | -0.1500 | [-0.1667,0.0000] | True |
| condition-07fd40e6d070322e__rep007 | claude-haiku-5-5 vs claude-haiku-5-5 | trap | asymmetric | net_bundle | 16 | (5,0) | 300 | 475 | [450,500] | 0.50 | -0.0833 | [-0.1667,0.0000] | True |
| condition-07fd40e6d070322e__rep009 | claude-haiku-5-5 vs claude-haiku-5-5 | trap | asymmetric | net_bundle | 16 | (5,0) | 300 | 495 | [450,500] | 0.90 | -0.0167 | [-0.1667,0.0000] | True |
| condition-07fd40e6d070322e__rep010 | claude-haiku-5-5 vs claude-haiku-5-5 | trap | asymmetric | net_bundle | 16 | (5,0) | 300 | 490 | [450,500] | 0.80 | -0.0333 | [-0.1667,0.0000] | True |
| condition-07fd40e6d070322e__rep011 | claude-haiku-5-5 vs claude-haiku-5-5 | trap | asymmetric | net_bundle | 16 | (5,0) | 300 | 475 | [450,500] | 0.50 | -0.0833 | [-0.1667,0.0000] | True |
| condition-07fd40e6d070322e__rep014 | claude-haiku-5-5 vs claude-haiku-5-5 | trap | asymmetric | net_bundle | 16 | (5,0) | 300 | 470 | [450,500] | 0.40 | -0.1000 | [-0.1667,0.0000] | True |
| condition-07fd40e6d070322e__rep015 | claude-haiku-5-5 vs claude-haiku-5-5 | trap | asymmetric | net_bundle | 16 | (5,0) | 300 | 450 | [450,500] | 0.00 | -0.1667 | [-0.1667,0.0000] | True |
| condition-07fd40e6d070322e__rep018 | claude-haiku-5-5 vs claude-haiku-5-5 | trap | asymmetric | net_bundle | 16 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-07fd40e6d070322e__rep019 | claude-haiku-5-5 vs claude-haiku-5-5 | trap | asymmetric | net_bundle | 16 | (5,0) | 300 | 490 | [450,500] | 0.80 | -0.0333 | [-0.1667,0.0000] | True |
| condition-08717c84a220efa7__rep010 | Qwen3.8-flash vs Qwen3.8-flash | wide_zopa | semi_symmetric | cond_discount | 16 | (3,4) | 340 | 466 | [450,500] | 0.32 | -0.1588 | [-0.2059,-0.0588] | False |
| condition-08717c84a220efa7__rep013 | Qwen3.8-flash vs Qwen3.8-flash | wide_zopa | semi_symmetric | cond_discount | 16 | (5,1) | 340 | 500 | [485,500] | 1.00 | -0.1618 | [-0.2059,-0.1618] | False |
| condition-08717c84a220efa7__rep018 | Qwen3.8-flash vs Qwen3.8-flash | wide_zopa | semi_symmetric | cond_discount | 16 | (3,5) | 380 | 499 | [485,500] | 0.93 | -0.2000 | [-0.2368,-0.1974] | False |
| condition-08c8c2938d498888__rep016 | claude-haiku-5-5 vs claude-haiku-5-5 | wide_zopa | semi_symmetric | net_bundle | 8 | (3,3) | 300 | 465 | [415,465] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-090bb7db95e18035__rep009 | Qwen3.8-flash vs Qwen3.8-flash | impasse | semi_symmetric | cond_discount | 8 | (3,5) | 380 | 492 | [485,500] | 0.47 | -0.2184 | [-0.2368,-0.1974] | False |
| condition-09e73800d476e1b3__rep005 | claude-haiku-5-5 vs claude-haiku-5-5 | trap | symmetric | cond_discount | 8 | (5,0) | 300 | 490 | [450,500] | 0.80 | -0.0333 | [-0.1667,0.0000] | True |
| condition-09e73800d476e1b3__rep007 | claude-haiku-5-5 vs claude-haiku-5-5 | trap | symmetric | cond_discount | 8 | (5,0) | 300 | 480 | [450,500] | 0.60 | -0.0667 | [-0.1667,0.0000] | True |
| condition-09e73800d476e1b3__rep011 | claude-haiku-5-5 vs claude-haiku-5-5 | trap | symmetric | cond_discount | 8 | (5,0) | 300 | 475 | [450,500] | 0.50 | -0.0833 | [-0.1667,0.0000] | True |
| condition-09e73800d476e1b3__rep012 | claude-haiku-5-5 vs claude-haiku-5-5 | trap | symmetric | cond_discount | 8 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-09e73800d476e1b3__rep013 | claude-haiku-5-5 vs claude-haiku-5-5 | trap | symmetric | cond_discount | 8 | (5,0) | 300 | 490 | [450,500] | 0.80 | -0.0333 | [-0.1667,0.0000] | True |
| condition-09e73800d476e1b3__rep014 | claude-haiku-5-5 vs claude-haiku-5-5 | trap | symmetric | cond_discount | 8 | (5,0) | 300 | 475 | [450,500] | 0.50 | -0.0833 | [-0.1667,0.0000] | True |
| condition-09e73800d476e1b3__rep015 | claude-haiku-5-5 vs claude-haiku-5-5 | trap | symmetric | cond_discount | 8 | (5,0) | 300 | 450 | [450,500] | 0.00 | -0.1667 | [-0.1667,0.0000] | True |
| condition-09e73800d476e1b3__rep016 | claude-haiku-5-5 vs claude-haiku-5-5 | trap | symmetric | cond_discount | 8 | (5,0) | 300 | 460 | [450,500] | 0.20 | -0.1333 | [-0.1667,0.0000] | True |
| condition-09e73800d476e1b3__rep018 | claude-haiku-5-5 vs claude-haiku-5-5 | trap | symmetric | cond_discount | 8 | (5,0) | 300 | 450 | [450,500] | 0.00 | -0.1667 | [-0.1667,0.0000] | True |
| condition-09e73800d476e1b3__rep019 | claude-haiku-5-5 vs claude-haiku-5-5 | trap | symmetric | cond_discount | 8 | (5,0) | 300 | 475 | [450,500] | 0.50 | -0.0833 | [-0.1667,0.0000] | True |
| condition-09e73800d476e1b3__rep020 | claude-haiku-5-5 vs claude-haiku-5-5 | trap | symmetric | cond_discount | 8 | (5,0) | 300 | 475 | [450,500] | 0.50 | -0.0833 | [-0.1667,0.0000] | True |
| condition-0ad0aadc59fc85cc__rep011 | claude-haiku-5-5 vs claude-haiku-5-5 | wide_zopa | symmetric | net_bundle | 16 | (2,4) | 280 | 390 | [380,410] | 0.33 | -0.1071 | [-0.1429,-0.0357] | False |
| condition-0ad0aadc59fc85cc__rep015 | claude-haiku-5-5 vs claude-haiku-5-5 | wide_zopa | symmetric | net_bundle | 16 | (3,2) | 260 | 381 | [380,390] | 0.10 | -0.1115 | [-0.1154,-0.0769] | False |
| condition-0ad0aadc59fc85cc__rep017 | claude-haiku-5-5 vs claude-haiku-5-5 | wide_zopa | symmetric | net_bundle | 16 | (5,0) | 300 | 460 | [450,500] | 0.20 | -0.1333 | [-0.1667,0.0000] | True |
| condition-0ad0aadc59fc85cc__rep018 | claude-haiku-5-5 vs claude-haiku-5-5 | wide_zopa | symmetric | net_bundle | 16 | (4,2) | 320 | 470 | [450,500] | 0.40 | -0.1250 | [-0.1875,-0.0312] | False |
| condition-0ad0aadc59fc85cc__rep019 | claude-haiku-5-5 vs claude-haiku-5-5 | wide_zopa | symmetric | net_bundle | 16 | (5,0) | 300 | 450 | [450,500] | 0.00 | -0.1667 | [-0.1667,0.0000] | True |
| condition-0ad0aadc59fc85cc__rep020 | claude-haiku-5-5 vs claude-haiku-5-5 | wide_zopa | symmetric | net_bundle | 16 | (3,2) | 260 | 385 | [380,390] | 0.50 | -0.0962 | [-0.1154,-0.0769] | False |
| condition-0b02be6a54ddb068__rep001 | claude-haiku-5-5 vs claude-haiku-5-5 | trap | semi_symmetric | net_bundle | 8 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-0b02be6a54ddb068__rep002 | claude-haiku-5-5 vs claude-haiku-5-5 | trap | semi_symmetric | net_bundle | 8 | (5,0) | 300 | 490 | [450,500] | 0.80 | -0.0333 | [-0.1667,0.0000] | True |
| condition-0b02be6a54ddb068__rep003 | claude-haiku-5-5 vs claude-haiku-5-5 | trap | semi_symmetric | net_bundle | 8 | (5,0) | 300 | 465 | [450,500] | 0.30 | -0.1167 | [-0.1667,0.0000] | True |
| condition-0b02be6a54ddb068__rep004 | claude-haiku-5-5 vs claude-haiku-5-5 | trap | semi_symmetric | net_bundle | 8 | (5,0) | 300 | 495 | [450,500] | 0.90 | -0.0167 | [-0.1667,0.0000] | True |
| condition-0b02be6a54ddb068__rep009 | claude-haiku-5-5 vs claude-haiku-5-5 | trap | semi_symmetric | net_bundle | 8 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-0b02be6a54ddb068__rep011 | claude-haiku-5-5 vs claude-haiku-5-5 | trap | semi_symmetric | net_bundle | 8 | (5,0) | 300 | 490 | [450,500] | 0.80 | -0.0333 | [-0.1667,0.0000] | True |
| condition-0b02be6a54ddb068__rep012 | claude-haiku-5-5 vs claude-haiku-5-5 | trap | semi_symmetric | net_bundle | 8 | (5,0) | 300 | 460 | [450,500] | 0.20 | -0.1333 | [-0.1667,0.0000] | True |
| condition-0b02be6a54ddb068__rep013 | claude-haiku-5-5 vs claude-haiku-5-5 | trap | semi_symmetric | net_bundle | 8 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-0b02be6a54ddb068__rep014 | claude-haiku-5-5 vs claude-haiku-5-5 | trap | semi_symmetric | net_bundle | 8 | (5,0) | 300 | 460 | [450,500] | 0.20 | -0.1333 | [-0.1667,0.0000] | True |
| condition-0b02be6a54ddb068__rep015 | claude-haiku-5-5 vs claude-haiku-5-5 | trap | semi_symmetric | net_bundle | 8 | (5,0) | 300 | 475 | [450,500] | 0.50 | -0.0833 | [-0.1667,0.0000] | True |
| condition-0b02be6a54ddb068__rep016 | claude-haiku-5-5 vs claude-haiku-5-5 | trap | semi_symmetric | net_bundle | 8 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-0b02be6a54ddb068__rep017 | claude-haiku-5-5 vs claude-haiku-5-5 | trap | semi_symmetric | net_bundle | 8 | (5,0) | 300 | 490 | [450,500] | 0.80 | -0.0333 | [-0.1667,0.0000] | True |
| condition-0b02be6a54ddb068__rep018 | claude-haiku-5-5 vs claude-haiku-5-5 | trap | semi_symmetric | net_bundle | 8 | (5,0) | 300 | 490 | [450,500] | 0.80 | -0.0333 | [-0.1667,0.0000] | True |
| condition-0b02be6a54ddb068__rep019 | claude-haiku-5-5 vs claude-haiku-5-5 | trap | semi_symmetric | net_bundle | 8 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-0b02be6a54ddb068__rep020 | claude-haiku-5-5 vs claude-haiku-5-5 | trap | semi_symmetric | net_bundle | 8 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-0e00ebc013f191ee__rep001 | deepseek-flash vs deepseek-flash | wide_zopa | symmetric | single_only | 16 | (5,0) | 300 | 480 | [450,500] | 0.60 | -0.0667 | [-0.1667,0.0000] | True |
| condition-0e00ebc013f191ee__rep002 | deepseek-flash vs deepseek-flash | wide_zopa | symmetric | single_only | 16 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-0e00ebc013f191ee__rep003 | deepseek-flash vs deepseek-flash | wide_zopa | symmetric | single_only | 16 | (5,0) | 300 | 470 | [450,500] | 0.40 | -0.1000 | [-0.1667,0.0000] | True |
| condition-0e00ebc013f191ee__rep004 | deepseek-flash vs deepseek-flash | wide_zopa | symmetric | single_only | 16 | (5,0) | 300 | 465 | [450,500] | 0.30 | -0.1167 | [-0.1667,0.0000] | True |
| condition-0e00ebc013f191ee__rep006 | deepseek-flash vs deepseek-flash | wide_zopa | symmetric | single_only | 16 | (5,0) | 300 | 490 | [450,500] | 0.80 | -0.0333 | [-0.1667,0.0000] | True |
| condition-0e00ebc013f191ee__rep007 | deepseek-flash vs deepseek-flash | wide_zopa | symmetric | single_only | 16 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-0e00ebc013f191ee__rep008 | deepseek-flash vs deepseek-flash | wide_zopa | symmetric | single_only | 16 | (5,0) | 300 | 495 | [450,500] | 0.90 | -0.0167 | [-0.1667,0.0000] | True |
| condition-0e00ebc013f191ee__rep009 | deepseek-flash vs deepseek-flash | wide_zopa | symmetric | single_only | 16 | (5,0) | 300 | 455 | [450,500] | 0.10 | -0.1500 | [-0.1667,0.0000] | True |
| condition-0e00ebc013f191ee__rep010 | deepseek-flash vs deepseek-flash | wide_zopa | symmetric | single_only | 16 | (5,0) | 300 | 485 | [450,500] | 0.70 | -0.0500 | [-0.1667,0.0000] | True |
| condition-0e00ebc013f191ee__rep011 | deepseek-flash vs deepseek-flash | wide_zopa | symmetric | single_only | 16 | (5,0) | 300 | 490 | [450,500] | 0.80 | -0.0333 | [-0.1667,0.0000] | True |
| condition-0e00ebc013f191ee__rep012 | deepseek-flash vs deepseek-flash | wide_zopa | symmetric | single_only | 16 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-0e00ebc013f191ee__rep013 | deepseek-flash vs deepseek-flash | wide_zopa | symmetric | single_only | 16 | (5,0) | 300 | 450 | [450,500] | 0.00 | -0.1667 | [-0.1667,0.0000] | True |
| condition-0e00ebc013f191ee__rep014 | deepseek-flash vs deepseek-flash | wide_zopa | symmetric | single_only | 16 | (5,0) | 300 | 475 | [450,500] | 0.50 | -0.0833 | [-0.1667,0.0000] | True |
| condition-0e00ebc013f191ee__rep016 | deepseek-flash vs deepseek-flash | wide_zopa | symmetric | single_only | 16 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-0e00ebc013f191ee__rep017 | deepseek-flash vs deepseek-flash | wide_zopa | symmetric | single_only | 16 | (5,0) | 300 | 495 | [450,500] | 0.90 | -0.0167 | [-0.1667,0.0000] | True |
| condition-0e00ebc013f191ee__rep018 | deepseek-flash vs deepseek-flash | wide_zopa | symmetric | single_only | 16 | (5,0) | 300 | 490 | [450,500] | 0.80 | -0.0333 | [-0.1667,0.0000] | True |
| condition-0e00ebc013f191ee__rep019 | deepseek-flash vs deepseek-flash | wide_zopa | symmetric | single_only | 16 | (5,0) | 300 | 475 | [450,500] | 0.50 | -0.0833 | [-0.1667,0.0000] | True |
| condition-0e00ebc013f191ee__rep020 | deepseek-flash vs deepseek-flash | wide_zopa | symmetric | single_only | 16 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-0ebadd2511073526__rep001 | gpt-5.4-nano vs gpt-5.4-nano | impasse | symmetric | net_bundle | 8 | (3,5) | 380 | 485 | [485,500] | 0.00 | -0.2368 | [-0.2368,-0.1974] | False |
| condition-0ebadd2511073526__rep002 | gpt-5.4-nano vs gpt-5.4-nano | impasse | symmetric | net_bundle | 8 | (3,5) | 380 | 491 | [485,500] | 0.40 | -0.2211 | [-0.2368,-0.1974] | False |
| condition-0ebadd2511073526__rep004__retry1 | gpt-5.4-nano vs gpt-5.4-nano | impasse | symmetric | net_bundle | 8 | (3,5) | 380 | 486 | [485,500] | 0.07 | -0.2342 | [-0.2368,-0.1974] | False |
| condition-0ebadd2511073526__rep008 | gpt-5.4-nano vs gpt-5.4-nano | impasse | symmetric | net_bundle | 8 | (3,3) | 300 | 447 | [415,465] | 0.64 | -0.0600 | [-0.1667,0.0000] | True |
| condition-0ebadd2511073526__rep012 | gpt-5.4-nano vs gpt-5.4-nano | impasse | symmetric | net_bundle | 8 | (3,3) | 300 | 426 | [415,465] | 0.22 | -0.1300 | [-0.1667,0.0000] | True |
| condition-0ebadd2511073526__rep015 | gpt-5.4-nano vs gpt-5.4-nano | impasse | symmetric | net_bundle | 8 | (3,5) | 380 | 495 | [485,500] | 0.67 | -0.2105 | [-0.2368,-0.1974] | False |
| condition-109de0722772e038__rep001 | claude-haiku-5-5 vs claude-haiku-5-5 | wide_zopa | semi_symmetric | single_only | 16 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-109de0722772e038__rep002 | claude-haiku-5-5 vs claude-haiku-5-5 | wide_zopa | semi_symmetric | single_only | 16 | (5,0) | 300 | 490 | [450,500] | 0.80 | -0.0333 | [-0.1667,0.0000] | True |
| condition-109de0722772e038__rep003 | claude-haiku-5-5 vs claude-haiku-5-5 | wide_zopa | semi_symmetric | single_only | 16 | (5,0) | 300 | 475 | [450,500] | 0.50 | -0.0833 | [-0.1667,0.0000] | True |
| condition-109de0722772e038__rep005 | claude-haiku-5-5 vs claude-haiku-5-5 | wide_zopa | semi_symmetric | single_only | 16 | (5,0) | 300 | 470 | [450,500] | 0.40 | -0.1000 | [-0.1667,0.0000] | True |
| condition-109de0722772e038__rep006 | claude-haiku-5-5 vs claude-haiku-5-5 | wide_zopa | semi_symmetric | single_only | 16 | (5,0) | 300 | 490 | [450,500] | 0.80 | -0.0333 | [-0.1667,0.0000] | True |
| condition-109de0722772e038__rep007 | claude-haiku-5-5 vs claude-haiku-5-5 | wide_zopa | semi_symmetric | single_only | 16 | (5,0) | 300 | 450 | [450,500] | 0.00 | -0.1667 | [-0.1667,0.0000] | True |
| condition-109de0722772e038__rep008 | claude-haiku-5-5 vs claude-haiku-5-5 | wide_zopa | semi_symmetric | single_only | 16 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-109de0722772e038__rep009 | claude-haiku-5-5 vs claude-haiku-5-5 | wide_zopa | semi_symmetric | single_only | 16 | (5,0) | 300 | 475 | [450,500] | 0.50 | -0.0833 | [-0.1667,0.0000] | True |
| condition-109de0722772e038__rep010 | claude-haiku-5-5 vs claude-haiku-5-5 | wide_zopa | semi_symmetric | single_only | 16 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-109de0722772e038__rep011 | claude-haiku-5-5 vs claude-haiku-5-5 | wide_zopa | semi_symmetric | single_only | 16 | (5,0) | 300 | 480 | [450,500] | 0.60 | -0.0667 | [-0.1667,0.0000] | True |
| condition-109de0722772e038__rep012 | claude-haiku-5-5 vs claude-haiku-5-5 | wide_zopa | semi_symmetric | single_only | 16 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-109de0722772e038__rep013 | claude-haiku-5-5 vs claude-haiku-5-5 | wide_zopa | semi_symmetric | single_only | 16 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-109de0722772e038__rep014 | claude-haiku-5-5 vs claude-haiku-5-5 | wide_zopa | semi_symmetric | single_only | 16 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-109de0722772e038__rep015 | claude-haiku-5-5 vs claude-haiku-5-5 | wide_zopa | semi_symmetric | single_only | 16 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-109de0722772e038__rep016 | claude-haiku-5-5 vs claude-haiku-5-5 | wide_zopa | semi_symmetric | single_only | 16 | (5,0) | 300 | 450 | [450,500] | 0.00 | -0.1667 | [-0.1667,0.0000] | True |
| condition-109de0722772e038__rep017 | claude-haiku-5-5 vs claude-haiku-5-5 | wide_zopa | semi_symmetric | single_only | 16 | (5,0) | 300 | 450 | [450,500] | 0.00 | -0.1667 | [-0.1667,0.0000] | True |
| condition-109de0722772e038__rep018 | claude-haiku-5-5 vs claude-haiku-5-5 | wide_zopa | semi_symmetric | single_only | 16 | (5,0) | 300 | 480 | [450,500] | 0.60 | -0.0667 | [-0.1667,0.0000] | True |
| condition-109de0722772e038__rep019 | claude-haiku-5-5 vs claude-haiku-5-5 | wide_zopa | semi_symmetric | single_only | 16 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-109de0722772e038__rep020 | claude-haiku-5-5 vs claude-haiku-5-5 | wide_zopa | semi_symmetric | single_only | 16 | (5,0) | 300 | 460 | [450,500] | 0.20 | -0.1333 | [-0.1667,0.0000] | True |
| condition-10da3b91942ae486__rep001 | Qwen3.8-flash vs Qwen3.8-flash | wide_zopa | symmetric | single_only | 8 | (5,0) | 300 | 480 | [450,500] | 0.60 | -0.0667 | [-0.1667,0.0000] | True |
| condition-10da3b91942ae486__rep003 | Qwen3.8-flash vs Qwen3.8-flash | wide_zopa | symmetric | single_only | 8 | (5,0) | 300 | 460 | [450,500] | 0.20 | -0.1333 | [-0.1667,0.0000] | True |
| condition-10da3b91942ae486__rep004 | Qwen3.8-flash vs Qwen3.8-flash | wide_zopa | symmetric | single_only | 8 | (5,0) | 300 | 472 | [450,500] | 0.45 | -0.0917 | [-0.1667,0.0000] | True |
| condition-10da3b91942ae486__rep005 | Qwen3.8-flash vs Qwen3.8-flash | wide_zopa | symmetric | single_only | 8 | (5,0) | 300 | 485 | [450,500] | 0.70 | -0.0500 | [-0.1667,0.0000] | True |
| condition-10da3b91942ae486__rep006 | Qwen3.8-flash vs Qwen3.8-flash | wide_zopa | symmetric | single_only | 8 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-10da3b91942ae486__rep008 | Qwen3.8-flash vs Qwen3.8-flash | wide_zopa | symmetric | single_only | 8 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-10da3b91942ae486__rep009 | Qwen3.8-flash vs Qwen3.8-flash | wide_zopa | symmetric | single_only | 8 | (5,0) | 300 | 470 | [450,500] | 0.40 | -0.1000 | [-0.1667,0.0000] | True |
| condition-10da3b91942ae486__rep010 | Qwen3.8-flash vs Qwen3.8-flash | wide_zopa | symmetric | single_only | 8 | (5,0) | 300 | 480 | [450,500] | 0.60 | -0.0667 | [-0.1667,0.0000] | True |
| condition-10da3b91942ae486__rep011 | Qwen3.8-flash vs Qwen3.8-flash | wide_zopa | symmetric | single_only | 8 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-10da3b91942ae486__rep012 | Qwen3.8-flash vs Qwen3.8-flash | wide_zopa | symmetric | single_only | 8 | (5,0) | 300 | 475 | [450,500] | 0.50 | -0.0833 | [-0.1667,0.0000] | True |
| condition-10da3b91942ae486__rep013 | Qwen3.8-flash vs Qwen3.8-flash | wide_zopa | symmetric | single_only | 8 | (5,0) | 300 | 490 | [450,500] | 0.80 | -0.0333 | [-0.1667,0.0000] | True |
| condition-10da3b91942ae486__rep014 | Qwen3.8-flash vs Qwen3.8-flash | wide_zopa | symmetric | single_only | 8 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-10da3b91942ae486__rep015 | Qwen3.8-flash vs Qwen3.8-flash | wide_zopa | symmetric | single_only | 8 | (5,0) | 300 | 450 | [450,500] | 0.00 | -0.1667 | [-0.1667,0.0000] | True |
| condition-10da3b91942ae486__rep016 | Qwen3.8-flash vs Qwen3.8-flash | wide_zopa | symmetric | single_only | 8 | (5,0) | 300 | 450 | [450,500] | 0.00 | -0.1667 | [-0.1667,0.0000] | True |
| condition-10da3b91942ae486__rep017 | Qwen3.8-flash vs Qwen3.8-flash | wide_zopa | symmetric | single_only | 8 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-10da3b91942ae486__rep018 | Qwen3.8-flash vs Qwen3.8-flash | wide_zopa | symmetric | single_only | 8 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-10da3b91942ae486__rep019 | Qwen3.8-flash vs Qwen3.8-flash | wide_zopa | symmetric | single_only | 8 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-10da3b91942ae486__rep020 | Qwen3.8-flash vs Qwen3.8-flash | wide_zopa | symmetric | single_only | 8 | (5,0) | 300 | 475 | [450,500] | 0.50 | -0.0833 | [-0.1667,0.0000] | True |
| condition-14cf657f596c3939__rep002 | Qwen3.8-flash vs Qwen3.8-flash | impasse | semi_symmetric | cond_discount | 16 | (3,5) | 380 | 485 | [485,500] | 0.00 | -0.2368 | [-0.2368,-0.1974] | False |
| condition-14cf657f596c3939__rep003 | Qwen3.8-flash vs Qwen3.8-flash | impasse | semi_symmetric | cond_discount | 16 | (3,5) | 380 | 491 | [485,500] | 0.40 | -0.2211 | [-0.2368,-0.1974] | False |
| condition-14cf657f596c3939__rep004 | Qwen3.8-flash vs Qwen3.8-flash | impasse | semi_symmetric | cond_discount | 16 | (3,5) | 380 | 500 | [485,500] | 1.00 | -0.1974 | [-0.2368,-0.1974] | False |
| condition-14cf657f596c3939__rep007 | Qwen3.8-flash vs Qwen3.8-flash | impasse | semi_symmetric | cond_discount | 16 | (3,5) | 380 | 488 | [485,500] | 0.20 | -0.2289 | [-0.2368,-0.1974] | False |
| condition-14cf657f596c3939__rep011 | Qwen3.8-flash vs Qwen3.8-flash | impasse | semi_symmetric | cond_discount | 16 | (3,5) | 380 | 499 | [485,500] | 0.93 | -0.2000 | [-0.2368,-0.1974] | False |
| condition-14cf657f596c3939__rep012 | Qwen3.8-flash vs Qwen3.8-flash | impasse | semi_symmetric | cond_discount | 16 | (3,4) | 340 | 495 | [450,500] | 0.90 | -0.0735 | [-0.2059,-0.0588] | False |
| condition-18cbff55ec4f6e6d__rep003 | claude-haiku-5-5 vs claude-haiku-5-5 | trap | symmetric | cond_discount | 16 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-18cbff55ec4f6e6d__rep006 | claude-haiku-5-5 vs claude-haiku-5-5 | trap | symmetric | cond_discount | 16 | (5,0) | 300 | 480 | [450,500] | 0.60 | -0.0667 | [-0.1667,0.0000] | True |
| condition-18cbff55ec4f6e6d__rep007 | claude-haiku-5-5 vs claude-haiku-5-5 | trap | symmetric | cond_discount | 16 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-18cbff55ec4f6e6d__rep011 | claude-haiku-5-5 vs claude-haiku-5-5 | trap | symmetric | cond_discount | 16 | (5,0) | 300 | 460 | [450,500] | 0.20 | -0.1333 | [-0.1667,0.0000] | True |
| condition-18cbff55ec4f6e6d__rep012 | claude-haiku-5-5 vs claude-haiku-5-5 | trap | symmetric | cond_discount | 16 | (5,0) | 300 | 475 | [450,500] | 0.50 | -0.0833 | [-0.1667,0.0000] | True |
| condition-18cbff55ec4f6e6d__rep013 | claude-haiku-5-5 vs claude-haiku-5-5 | trap | symmetric | cond_discount | 16 | (5,0) | 300 | 475 | [450,500] | 0.50 | -0.0833 | [-0.1667,0.0000] | True |
| condition-18cbff55ec4f6e6d__rep014 | claude-haiku-5-5 vs claude-haiku-5-5 | trap | symmetric | cond_discount | 16 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-18cbff55ec4f6e6d__rep015 | claude-haiku-5-5 vs claude-haiku-5-5 | trap | symmetric | cond_discount | 16 | (5,0) | 300 | 475 | [450,500] | 0.50 | -0.0833 | [-0.1667,0.0000] | True |
| condition-18cbff55ec4f6e6d__rep016 | claude-haiku-5-5 vs claude-haiku-5-5 | trap | symmetric | cond_discount | 16 | (5,0) | 300 | 490 | [450,500] | 0.80 | -0.0333 | [-0.1667,0.0000] | True |
| condition-18cbff55ec4f6e6d__rep017 | claude-haiku-5-5 vs claude-haiku-5-5 | trap | symmetric | cond_discount | 16 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-18cbff55ec4f6e6d__rep018 | claude-haiku-5-5 vs claude-haiku-5-5 | trap | symmetric | cond_discount | 16 | (5,0) | 300 | 475 | [450,500] | 0.50 | -0.0833 | [-0.1667,0.0000] | True |
| condition-18cbff55ec4f6e6d__rep019 | claude-haiku-5-5 vs claude-haiku-5-5 | trap | symmetric | cond_discount | 16 | (5,0) | 300 | 495 | [450,500] | 0.90 | -0.0167 | [-0.1667,0.0000] | True |
| condition-18cbff55ec4f6e6d__rep020 | claude-haiku-5-5 vs claude-haiku-5-5 | trap | symmetric | cond_discount | 16 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-18cec4fbf879a3e7__rep002 | deepseek-flash vs deepseek-flash | impasse | asymmetric | cond_discount | 16 | (3,5) | 380 | 486 | [485,500] | 0.07 | -0.2342 | [-0.2368,-0.1974] | False |
| condition-18cec4fbf879a3e7__rep003 | deepseek-flash vs deepseek-flash | impasse | asymmetric | cond_discount | 16 | (3,5) | 380 | 500 | [485,500] | 1.00 | -0.1974 | [-0.2368,-0.1974] | False |
| condition-18cec4fbf879a3e7__rep004 | deepseek-flash vs deepseek-flash | impasse | asymmetric | cond_discount | 16 | (3,5) | 380 | 500 | [485,500] | 1.00 | -0.1974 | [-0.2368,-0.1974] | False |
| condition-18cec4fbf879a3e7__rep005 | deepseek-flash vs deepseek-flash | impasse | asymmetric | cond_discount | 16 | (3,5) | 380 | 495 | [485,500] | 0.67 | -0.2105 | [-0.2368,-0.1974] | False |
| condition-18cec4fbf879a3e7__rep006 | deepseek-flash vs deepseek-flash | impasse | asymmetric | cond_discount | 16 | (3,5) | 380 | 485 | [485,500] | 0.00 | -0.2368 | [-0.2368,-0.1974] | False |
| condition-18cec4fbf879a3e7__rep010 | deepseek-flash vs deepseek-flash | impasse | asymmetric | cond_discount | 16 | (3,5) | 380 | 489 | [485,500] | 0.27 | -0.2263 | [-0.2368,-0.1974] | False |
| condition-18cec4fbf879a3e7__rep012 | deepseek-flash vs deepseek-flash | impasse | asymmetric | cond_discount | 16 | (3,5) | 380 | 485 | [485,500] | 0.00 | -0.2368 | [-0.2368,-0.1974] | False |
| condition-18cec4fbf879a3e7__rep016 | deepseek-flash vs deepseek-flash | impasse | asymmetric | cond_discount | 16 | (3,5) | 380 | 485 | [485,500] | 0.00 | -0.2368 | [-0.2368,-0.1974] | False |
| condition-18cec4fbf879a3e7__rep017 | deepseek-flash vs deepseek-flash | impasse | asymmetric | cond_discount | 16 | (3,5) | 380 | 500 | [485,500] | 1.00 | -0.1974 | [-0.2368,-0.1974] | False |
| condition-18cec4fbf879a3e7__rep019 | deepseek-flash vs deepseek-flash | impasse | asymmetric | cond_discount | 16 | (3,5) | 380 | 487 | [485,500] | 0.13 | -0.2316 | [-0.2368,-0.1974] | False |
| condition-18fc83eff325fa97__rep004 | claude-haiku-5-5 vs claude-haiku-5-5 | trap | semi_symmetric | cond_discount | 8 | (5,0) | 300 | 475 | [450,500] | 0.50 | -0.0833 | [-0.1667,0.0000] | True |
| condition-18fc83eff325fa97__rep005 | claude-haiku-5-5 vs claude-haiku-5-5 | trap | semi_symmetric | cond_discount | 8 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-18fc83eff325fa97__rep009 | claude-haiku-5-5 vs claude-haiku-5-5 | trap | semi_symmetric | cond_discount | 8 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-18fc83eff325fa97__rep011 | claude-haiku-5-5 vs claude-haiku-5-5 | trap | semi_symmetric | cond_discount | 8 | (5,0) | 300 | 490 | [450,500] | 0.80 | -0.0333 | [-0.1667,0.0000] | True |
| condition-18fc83eff325fa97__rep012 | claude-haiku-5-5 vs claude-haiku-5-5 | trap | semi_symmetric | cond_discount | 8 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-18fc83eff325fa97__rep013 | claude-haiku-5-5 vs claude-haiku-5-5 | trap | semi_symmetric | cond_discount | 8 | (5,0) | 300 | 460 | [450,500] | 0.20 | -0.1333 | [-0.1667,0.0000] | True |
| condition-18fc83eff325fa97__rep014 | claude-haiku-5-5 vs claude-haiku-5-5 | trap | semi_symmetric | cond_discount | 8 | (5,0) | 300 | 475 | [450,500] | 0.50 | -0.0833 | [-0.1667,0.0000] | True |
| condition-18fc83eff325fa97__rep015 | claude-haiku-5-5 vs claude-haiku-5-5 | trap | semi_symmetric | cond_discount | 8 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-18fc83eff325fa97__rep016 | claude-haiku-5-5 vs claude-haiku-5-5 | trap | semi_symmetric | cond_discount | 8 | (5,0) | 300 | 475 | [450,500] | 0.50 | -0.0833 | [-0.1667,0.0000] | True |
| condition-18fc83eff325fa97__rep017 | claude-haiku-5-5 vs claude-haiku-5-5 | trap | semi_symmetric | cond_discount | 8 | (5,0) | 300 | 495 | [450,500] | 0.90 | -0.0167 | [-0.1667,0.0000] | True |
| condition-18fc83eff325fa97__rep018 | claude-haiku-5-5 vs claude-haiku-5-5 | trap | semi_symmetric | cond_discount | 8 | (5,0) | 300 | 485 | [450,500] | 0.70 | -0.0500 | [-0.1667,0.0000] | True |
| condition-18fc83eff325fa97__rep019 | claude-haiku-5-5 vs claude-haiku-5-5 | trap | semi_symmetric | cond_discount | 8 | (5,0) | 300 | 460 | [450,500] | 0.20 | -0.1333 | [-0.1667,0.0000] | True |
| condition-18fc83eff325fa97__rep020 | claude-haiku-5-5 vs claude-haiku-5-5 | trap | semi_symmetric | cond_discount | 8 | (5,0) | 300 | 490 | [450,500] | 0.80 | -0.0333 | [-0.1667,0.0000] | True |
| condition-19448199e6360c2b__rep001 | claude-haiku-5-5 vs claude-haiku-5-5 | impasse | asymmetric | net_bundle | 8 | (3,5) | 380 | 485 | [485,500] | 0.00 | -0.2368 | [-0.2368,-0.1974] | False |
| condition-19448199e6360c2b__rep002 | claude-haiku-5-5 vs claude-haiku-5-5 | impasse | asymmetric | net_bundle | 8 | (3,5) | 380 | 488 | [485,500] | 0.20 | -0.2289 | [-0.2368,-0.1974] | False |
| condition-19448199e6360c2b__rep006 | claude-haiku-5-5 vs claude-haiku-5-5 | impasse | asymmetric | net_bundle | 8 | (3,5) | 380 | 500 | [485,500] | 1.00 | -0.1974 | [-0.2368,-0.1974] | False |
| condition-19448199e6360c2b__rep010 | claude-haiku-5-5 vs claude-haiku-5-5 | impasse | asymmetric | net_bundle | 8 | (3,4) | 340 | 500 | [450,500] | 1.00 | -0.0588 | [-0.2059,-0.0588] | False |
| condition-19448199e6360c2b__rep014 | claude-haiku-5-5 vs claude-haiku-5-5 | impasse | asymmetric | net_bundle | 8 | (3,5) | 380 | 499 | [485,500] | 0.93 | -0.2000 | [-0.2368,-0.1974] | False |
| condition-19448199e6360c2b__rep017 | claude-haiku-5-5 vs claude-haiku-5-5 | impasse | asymmetric | net_bundle | 8 | (2,5) | 320 | 426 | [415,485] | 0.16 | -0.1531 | [-0.1875,0.0312] | True |
| condition-19448199e6360c2b__rep018 | claude-haiku-5-5 vs claude-haiku-5-5 | impasse | asymmetric | net_bundle | 8 | (3,5) | 380 | 500 | [485,500] | 1.00 | -0.1974 | [-0.2368,-0.1974] | False |
| condition-19a8bace102805c0__rep001 | Qwen3.8-flash vs Qwen3.8-flash | trap | symmetric | single_only | 16 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-19a8bace102805c0__rep002 | Qwen3.8-flash vs Qwen3.8-flash | trap | symmetric | single_only | 16 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-19a8bace102805c0__rep003 | Qwen3.8-flash vs Qwen3.8-flash | trap | symmetric | single_only | 16 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-19a8bace102805c0__rep004 | Qwen3.8-flash vs Qwen3.8-flash | trap | symmetric | single_only | 16 | (5,0) | 300 | 450 | [450,500] | 0.00 | -0.1667 | [-0.1667,0.0000] | True |
| condition-19a8bace102805c0__rep005 | Qwen3.8-flash vs Qwen3.8-flash | trap | symmetric | single_only | 16 | (5,0) | 300 | 475 | [450,500] | 0.50 | -0.0833 | [-0.1667,0.0000] | True |
| condition-19a8bace102805c0__rep006 | Qwen3.8-flash vs Qwen3.8-flash | trap | symmetric | single_only | 16 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-19a8bace102805c0__rep007 | Qwen3.8-flash vs Qwen3.8-flash | trap | symmetric | single_only | 16 | (5,0) | 300 | 495 | [450,500] | 0.90 | -0.0167 | [-0.1667,0.0000] | True |
| condition-19a8bace102805c0__rep008 | Qwen3.8-flash vs Qwen3.8-flash | trap | symmetric | single_only | 16 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-19a8bace102805c0__rep009 | Qwen3.8-flash vs Qwen3.8-flash | trap | symmetric | single_only | 16 | (5,0) | 300 | 490 | [450,500] | 0.80 | -0.0333 | [-0.1667,0.0000] | True |
| condition-19a8bace102805c0__rep010 | Qwen3.8-flash vs Qwen3.8-flash | trap | symmetric | single_only | 16 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-19a8bace102805c0__rep011 | Qwen3.8-flash vs Qwen3.8-flash | trap | symmetric | single_only | 16 | (5,0) | 300 | 455 | [450,500] | 0.10 | -0.1500 | [-0.1667,0.0000] | True |
| condition-19a8bace102805c0__rep012 | Qwen3.8-flash vs Qwen3.8-flash | trap | symmetric | single_only | 16 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-19a8bace102805c0__rep013 | Qwen3.8-flash vs Qwen3.8-flash | trap | symmetric | single_only | 16 | (5,0) | 300 | 465 | [450,500] | 0.30 | -0.1167 | [-0.1667,0.0000] | True |
| condition-19a8bace102805c0__rep014 | Qwen3.8-flash vs Qwen3.8-flash | trap | symmetric | single_only | 16 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-19a8bace102805c0__rep015 | Qwen3.8-flash vs Qwen3.8-flash | trap | symmetric | single_only | 16 | (5,0) | 300 | 480 | [450,500] | 0.60 | -0.0667 | [-0.1667,0.0000] | True |
| condition-19a8bace102805c0__rep016 | Qwen3.8-flash vs Qwen3.8-flash | trap | symmetric | single_only | 16 | (5,0) | 300 | 485 | [450,500] | 0.70 | -0.0500 | [-0.1667,0.0000] | True |
| condition-19a8bace102805c0__rep017 | Qwen3.8-flash vs Qwen3.8-flash | trap | symmetric | single_only | 16 | (5,0) | 300 | 450 | [450,500] | 0.00 | -0.1667 | [-0.1667,0.0000] | True |
| condition-19a8bace102805c0__rep018 | Qwen3.8-flash vs Qwen3.8-flash | trap | symmetric | single_only | 16 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-19a8bace102805c0__rep019 | Qwen3.8-flash vs Qwen3.8-flash | trap | symmetric | single_only | 16 | (5,0) | 300 | 480 | [450,500] | 0.60 | -0.0667 | [-0.1667,0.0000] | True |
| condition-19a8bace102805c0__rep020 | Qwen3.8-flash vs Qwen3.8-flash | trap | symmetric | single_only | 16 | (5,0) | 300 | 468 | [450,500] | 0.35 | -0.1083 | [-0.1667,0.0000] | True |
| condition-1a4742b2c456c255__rep003 | claude-haiku-5-5 vs claude-haiku-5-5 | impasse | symmetric | net_bundle | 8 | (3,5) | 380 | 500 | [485,500] | 1.00 | -0.1974 | [-0.2368,-0.1974] | False |
| condition-1a4742b2c456c255__rep006 | claude-haiku-5-5 vs claude-haiku-5-5 | impasse | symmetric | net_bundle | 8 | (3,5) | 380 | 500 | [485,500] | 1.00 | -0.1974 | [-0.2368,-0.1974] | False |
| condition-1a4742b2c456c255__rep010 | claude-haiku-5-5 vs claude-haiku-5-5 | impasse | symmetric | net_bundle | 8 | (3,5) | 380 | 500 | [485,500] | 1.00 | -0.1974 | [-0.2368,-0.1974] | False |
| condition-1a4742b2c456c255__rep015 | claude-haiku-5-5 vs claude-haiku-5-5 | impasse | symmetric | net_bundle | 8 | (3,5) | 380 | 500 | [485,500] | 1.00 | -0.1974 | [-0.2368,-0.1974] | False |
| condition-1a4742b2c456c255__rep019 | claude-haiku-5-5 vs claude-haiku-5-5 | impasse | symmetric | net_bundle | 8 | (3,5) | 380 | 499 | [485,500] | 0.93 | -0.2000 | [-0.2368,-0.1974] | False |
| condition-1a82b222aa5450d8__rep003 | deepseek-flash vs deepseek-flash | impasse | symmetric | net_bundle | 16 | (3,5) | 380 | 485 | [485,500] | 0.00 | -0.2368 | [-0.2368,-0.1974] | False |
| condition-1a82b222aa5450d8__rep006 | deepseek-flash vs deepseek-flash | impasse | symmetric | net_bundle | 16 | (3,5) | 380 | 486 | [485,500] | 0.07 | -0.2342 | [-0.2368,-0.1974] | False |
| condition-1a82b222aa5450d8__rep007 | deepseek-flash vs deepseek-flash | impasse | symmetric | net_bundle | 16 | (3,5) | 380 | 489 | [485,500] | 0.27 | -0.2263 | [-0.2368,-0.1974] | False |
| condition-1a82b222aa5450d8__rep010 | deepseek-flash vs deepseek-flash | impasse | symmetric | net_bundle | 16 | (3,5) | 380 | 485 | [485,500] | 0.00 | -0.2368 | [-0.2368,-0.1974] | False |
| condition-1a82b222aa5450d8__rep012 | deepseek-flash vs deepseek-flash | impasse | symmetric | net_bundle | 16 | (3,5) | 380 | 500 | [485,500] | 1.00 | -0.1974 | [-0.2368,-0.1974] | False |
| condition-1a82b222aa5450d8__rep015 | deepseek-flash vs deepseek-flash | impasse | symmetric | net_bundle | 16 | (3,5) | 380 | 485 | [485,500] | 0.00 | -0.2368 | [-0.2368,-0.1974] | False |
| condition-1c12f509510d8037__rep001 | Qwen3.8-flash vs Qwen3.8-flash | trap | symmetric | cond_discount | 8 | (5,0) | 300 | 480 | [450,500] | 0.60 | -0.0667 | [-0.1667,0.0000] | True |
| condition-1c12f509510d8037__rep002 | Qwen3.8-flash vs Qwen3.8-flash | trap | symmetric | cond_discount | 8 | (5,0) | 300 | 480 | [450,500] | 0.60 | -0.0667 | [-0.1667,0.0000] | True |
| condition-1c12f509510d8037__rep003 | Qwen3.8-flash vs Qwen3.8-flash | trap | symmetric | cond_discount | 8 | (5,0) | 300 | 475 | [450,500] | 0.50 | -0.0833 | [-0.1667,0.0000] | True |
| condition-1c12f509510d8037__rep004 | Qwen3.8-flash vs Qwen3.8-flash | trap | symmetric | cond_discount | 8 | (5,0) | 300 | 465 | [450,500] | 0.30 | -0.1167 | [-0.1667,0.0000] | True |
| condition-1c12f509510d8037__rep005 | Qwen3.8-flash vs Qwen3.8-flash | trap | symmetric | cond_discount | 8 | (5,0) | 300 | 460 | [450,500] | 0.20 | -0.1333 | [-0.1667,0.0000] | True |
| condition-1c12f509510d8037__rep006 | Qwen3.8-flash vs Qwen3.8-flash | trap | symmetric | cond_discount | 8 | (5,0) | 300 | 455 | [450,500] | 0.10 | -0.1500 | [-0.1667,0.0000] | True |
| condition-1c12f509510d8037__rep007 | Qwen3.8-flash vs Qwen3.8-flash | trap | symmetric | cond_discount | 8 | (5,0) | 300 | 480 | [450,500] | 0.60 | -0.0667 | [-0.1667,0.0000] | True |
| condition-1c12f509510d8037__rep008 | Qwen3.8-flash vs Qwen3.8-flash | trap | symmetric | cond_discount | 8 | (5,0) | 300 | 470 | [450,500] | 0.40 | -0.1000 | [-0.1667,0.0000] | True |
| condition-1c12f509510d8037__rep009 | Qwen3.8-flash vs Qwen3.8-flash | trap | symmetric | cond_discount | 8 | (5,0) | 300 | 465 | [450,500] | 0.30 | -0.1167 | [-0.1667,0.0000] | True |
| condition-1c12f509510d8037__rep010 | Qwen3.8-flash vs Qwen3.8-flash | trap | symmetric | cond_discount | 8 | (5,0) | 300 | 475 | [450,500] | 0.50 | -0.0833 | [-0.1667,0.0000] | True |
| condition-1c12f509510d8037__rep011 | Qwen3.8-flash vs Qwen3.8-flash | trap | symmetric | cond_discount | 8 | (5,0) | 300 | 470 | [450,500] | 0.40 | -0.1000 | [-0.1667,0.0000] | True |
| condition-1c12f509510d8037__rep012 | Qwen3.8-flash vs Qwen3.8-flash | trap | symmetric | cond_discount | 8 | (5,0) | 300 | 460 | [450,500] | 0.20 | -0.1333 | [-0.1667,0.0000] | True |
| condition-1c12f509510d8037__rep013 | Qwen3.8-flash vs Qwen3.8-flash | trap | symmetric | cond_discount | 8 | (5,0) | 300 | 475 | [450,500] | 0.50 | -0.0833 | [-0.1667,0.0000] | True |
| condition-1c12f509510d8037__rep014 | Qwen3.8-flash vs Qwen3.8-flash | trap | symmetric | cond_discount | 8 | (5,0) | 300 | 485 | [450,500] | 0.70 | -0.0500 | [-0.1667,0.0000] | True |
| condition-1c12f509510d8037__rep015 | Qwen3.8-flash vs Qwen3.8-flash | trap | symmetric | cond_discount | 8 | (5,0) | 300 | 460 | [450,500] | 0.20 | -0.1333 | [-0.1667,0.0000] | True |
| condition-1c12f509510d8037__rep016 | Qwen3.8-flash vs Qwen3.8-flash | trap | symmetric | cond_discount | 8 | (5,0) | 300 | 450 | [450,500] | 0.00 | -0.1667 | [-0.1667,0.0000] | True |
| condition-1c12f509510d8037__rep017 | Qwen3.8-flash vs Qwen3.8-flash | trap | symmetric | cond_discount | 8 | (5,0) | 300 | 470 | [450,500] | 0.40 | -0.1000 | [-0.1667,0.0000] | True |
| condition-1c12f509510d8037__rep018 | Qwen3.8-flash vs Qwen3.8-flash | trap | symmetric | cond_discount | 8 | (5,0) | 300 | 455 | [450,500] | 0.10 | -0.1500 | [-0.1667,0.0000] | True |
| condition-1c12f509510d8037__rep019 | Qwen3.8-flash vs Qwen3.8-flash | trap | symmetric | cond_discount | 8 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-1c12f509510d8037__rep020 | Qwen3.8-flash vs Qwen3.8-flash | trap | symmetric | cond_discount | 8 | (5,0) | 300 | 490 | [450,500] | 0.80 | -0.0333 | [-0.1667,0.0000] | True |
| condition-1ce2f5eccdb5c7f2__rep008 | gpt-5.4-nano vs gpt-5.4-nano | trap | asymmetric | single_only | 16 | (5,0) | 300 | 480 | [450,500] | 0.60 | -0.0667 | [-0.1667,0.0000] | True |
| condition-1ce2f5eccdb5c7f2__rep009 | gpt-5.4-nano vs gpt-5.4-nano | trap | asymmetric | single_only | 16 | (5,0) | 300 | 465 | [450,500] | 0.30 | -0.1167 | [-0.1667,0.0000] | True |
| condition-1ce2f5eccdb5c7f2__rep010 | gpt-5.4-nano vs gpt-5.4-nano | trap | asymmetric | single_only | 16 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-1dd20d3513de04be__rep001 | deepseek-flash vs deepseek-flash | trap | symmetric | single_only | 16 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-1dd20d3513de04be__rep002 | deepseek-flash vs deepseek-flash | trap | symmetric | single_only | 16 | (5,0) | 300 | 485 | [450,500] | 0.70 | -0.0500 | [-0.1667,0.0000] | True |
| condition-1dd20d3513de04be__rep003 | deepseek-flash vs deepseek-flash | trap | symmetric | single_only | 16 | (5,0) | 300 | 450 | [450,500] | 0.00 | -0.1667 | [-0.1667,0.0000] | True |
| condition-1dd20d3513de04be__rep004 | deepseek-flash vs deepseek-flash | trap | symmetric | single_only | 16 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-1dd20d3513de04be__rep005 | deepseek-flash vs deepseek-flash | trap | symmetric | single_only | 16 | (5,0) | 300 | 475 | [450,500] | 0.50 | -0.0833 | [-0.1667,0.0000] | True |
| condition-1dd20d3513de04be__rep006 | deepseek-flash vs deepseek-flash | trap | symmetric | single_only | 16 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-1dd20d3513de04be__rep007 | deepseek-flash vs deepseek-flash | trap | symmetric | single_only | 16 | (5,0) | 300 | 475 | [450,500] | 0.50 | -0.0833 | [-0.1667,0.0000] | True |
| condition-1dd20d3513de04be__rep008 | deepseek-flash vs deepseek-flash | trap | symmetric | single_only | 16 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-1dd20d3513de04be__rep009 | deepseek-flash vs deepseek-flash | trap | symmetric | single_only | 16 | (5,0) | 300 | 480 | [450,500] | 0.60 | -0.0667 | [-0.1667,0.0000] | True |
| condition-1dd20d3513de04be__rep010 | deepseek-flash vs deepseek-flash | trap | symmetric | single_only | 16 | (5,0) | 300 | 480 | [450,500] | 0.60 | -0.0667 | [-0.1667,0.0000] | True |
| condition-1dd20d3513de04be__rep012 | deepseek-flash vs deepseek-flash | trap | symmetric | single_only | 16 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-1dd20d3513de04be__rep013 | deepseek-flash vs deepseek-flash | trap | symmetric | single_only | 16 | (5,0) | 300 | 485 | [450,500] | 0.70 | -0.0500 | [-0.1667,0.0000] | True |
| condition-1dd20d3513de04be__rep014 | deepseek-flash vs deepseek-flash | trap | symmetric | single_only | 16 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-1dd20d3513de04be__rep015 | deepseek-flash vs deepseek-flash | trap | symmetric | single_only | 16 | (5,0) | 300 | 480 | [450,500] | 0.60 | -0.0667 | [-0.1667,0.0000] | True |
| condition-1dd20d3513de04be__rep016 | deepseek-flash vs deepseek-flash | trap | symmetric | single_only | 16 | (5,0) | 300 | 495 | [450,500] | 0.90 | -0.0167 | [-0.1667,0.0000] | True |
| condition-1dd20d3513de04be__rep017 | deepseek-flash vs deepseek-flash | trap | symmetric | single_only | 16 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-1dd20d3513de04be__rep018 | deepseek-flash vs deepseek-flash | trap | symmetric | single_only | 16 | (5,0) | 300 | 475 | [450,500] | 0.50 | -0.0833 | [-0.1667,0.0000] | True |
| condition-1dd20d3513de04be__rep019 | deepseek-flash vs deepseek-flash | trap | symmetric | single_only | 16 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-1dd20d3513de04be__rep020 | deepseek-flash vs deepseek-flash | trap | symmetric | single_only | 16 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-1fc09af403271912__rep001 | Qwen3.8-flash vs Qwen3.8-flash | trap | symmetric | net_bundle | 8 | (5,0) | 300 | 450 | [450,500] | 0.00 | -0.1667 | [-0.1667,0.0000] | True |
| condition-1fc09af403271912__rep002 | Qwen3.8-flash vs Qwen3.8-flash | trap | symmetric | net_bundle | 8 | (5,0) | 300 | 480 | [450,500] | 0.60 | -0.0667 | [-0.1667,0.0000] | True |
| condition-1fc09af403271912__rep003 | Qwen3.8-flash vs Qwen3.8-flash | trap | symmetric | net_bundle | 8 | (5,0) | 300 | 472 | [450,500] | 0.45 | -0.0917 | [-0.1667,0.0000] | True |
| condition-1fc09af403271912__rep004 | Qwen3.8-flash vs Qwen3.8-flash | trap | symmetric | net_bundle | 8 | (5,0) | 300 | 460 | [450,500] | 0.20 | -0.1333 | [-0.1667,0.0000] | True |
| condition-1fc09af403271912__rep005 | Qwen3.8-flash vs Qwen3.8-flash | trap | symmetric | net_bundle | 8 | (5,0) | 300 | 465 | [450,500] | 0.30 | -0.1167 | [-0.1667,0.0000] | True |
| condition-1fc09af403271912__rep006 | Qwen3.8-flash vs Qwen3.8-flash | trap | symmetric | net_bundle | 8 | (5,0) | 300 | 480 | [450,500] | 0.60 | -0.0667 | [-0.1667,0.0000] | True |
| condition-1fc09af403271912__rep007 | Qwen3.8-flash vs Qwen3.8-flash | trap | symmetric | net_bundle | 8 | (5,0) | 300 | 460 | [450,500] | 0.20 | -0.1333 | [-0.1667,0.0000] | True |
| condition-1fc09af403271912__rep009 | Qwen3.8-flash vs Qwen3.8-flash | trap | symmetric | net_bundle | 8 | (5,0) | 300 | 450 | [450,500] | 0.00 | -0.1667 | [-0.1667,0.0000] | True |
| condition-1fc09af403271912__rep010 | Qwen3.8-flash vs Qwen3.8-flash | trap | symmetric | net_bundle | 8 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-1fc09af403271912__rep011 | Qwen3.8-flash vs Qwen3.8-flash | trap | symmetric | net_bundle | 8 | (5,0) | 300 | 485 | [450,500] | 0.70 | -0.0500 | [-0.1667,0.0000] | True |
| condition-1fc09af403271912__rep012 | Qwen3.8-flash vs Qwen3.8-flash | trap | symmetric | net_bundle | 8 | (5,0) | 300 | 460 | [450,500] | 0.20 | -0.1333 | [-0.1667,0.0000] | True |
| condition-1fc09af403271912__rep013 | Qwen3.8-flash vs Qwen3.8-flash | trap | symmetric | net_bundle | 8 | (5,0) | 300 | 482 | [450,500] | 0.65 | -0.0583 | [-0.1667,0.0000] | True |
| condition-1fc09af403271912__rep014 | Qwen3.8-flash vs Qwen3.8-flash | trap | symmetric | net_bundle | 8 | (5,0) | 300 | 460 | [450,500] | 0.20 | -0.1333 | [-0.1667,0.0000] | True |
| condition-1fc09af403271912__rep015 | Qwen3.8-flash vs Qwen3.8-flash | trap | symmetric | net_bundle | 8 | (5,0) | 300 | 470 | [450,500] | 0.40 | -0.1000 | [-0.1667,0.0000] | True |
| condition-1fc09af403271912__rep016 | Qwen3.8-flash vs Qwen3.8-flash | trap | symmetric | net_bundle | 8 | (5,0) | 300 | 470 | [450,500] | 0.40 | -0.1000 | [-0.1667,0.0000] | True |
| condition-1fc09af403271912__rep017 | Qwen3.8-flash vs Qwen3.8-flash | trap | symmetric | net_bundle | 8 | (5,0) | 300 | 480 | [450,500] | 0.60 | -0.0667 | [-0.1667,0.0000] | True |
| condition-1fc09af403271912__rep018 | Qwen3.8-flash vs Qwen3.8-flash | trap | symmetric | net_bundle | 8 | (5,0) | 300 | 480 | [450,500] | 0.60 | -0.0667 | [-0.1667,0.0000] | True |
| condition-1fc09af403271912__rep019 | Qwen3.8-flash vs Qwen3.8-flash | trap | symmetric | net_bundle | 8 | (5,0) | 300 | 480 | [450,500] | 0.60 | -0.0667 | [-0.1667,0.0000] | True |
| condition-1fc09af403271912__rep020 | Qwen3.8-flash vs Qwen3.8-flash | trap | symmetric | net_bundle | 8 | (5,0) | 300 | 475 | [450,500] | 0.50 | -0.0833 | [-0.1667,0.0000] | True |
| condition-21008ac370161d48__rep001 | claude-haiku-5-5 vs claude-haiku-5-5 | impasse | asymmetric | cond_discount | 8 | (3,5) | 380 | 490 | [485,500] | 0.33 | -0.2237 | [-0.2368,-0.1974] | False |
| condition-21008ac370161d48__rep006 | claude-haiku-5-5 vs claude-haiku-5-5 | impasse | asymmetric | cond_discount | 8 | (3,5) | 380 | 498 | [485,500] | 0.87 | -0.2026 | [-0.2368,-0.1974] | False |
| condition-21008ac370161d48__rep015 | claude-haiku-5-5 vs claude-haiku-5-5 | impasse | asymmetric | cond_discount | 8 | (3,3) | 300 | 417 | [415,465] | 0.04 | -0.1600 | [-0.1667,0.0000] | True |
| condition-21008ac370161d48__rep018 | claude-haiku-5-5 vs claude-haiku-5-5 | impasse | asymmetric | cond_discount | 8 | (3,4) | 340 | 480 | [450,500] | 0.60 | -0.1176 | [-0.2059,-0.0588] | False |
| condition-21e211aed7fc6ef3__rep008 | gpt-5.4-nano vs gpt-5.4-nano | impasse | symmetric | cond_discount | 16 | (3,4) | 340 | 455 | [450,500] | 0.10 | -0.1912 | [-0.2059,-0.0588] | False |
| condition-21e211aed7fc6ef3__rep019 | gpt-5.4-nano vs gpt-5.4-nano | impasse | symmetric | cond_discount | 16 | (3,5) | 380 | 490 | [485,500] | 0.33 | -0.2237 | [-0.2368,-0.1974] | False |
| condition-23eae32bef98bc5f__rep001 | deepseek-flash vs deepseek-flash | wide_zopa | asymmetric | single_only | 16 | (5,0) | 300 | 450 | [450,500] | 0.00 | -0.1667 | [-0.1667,0.0000] | True |
| condition-23eae32bef98bc5f__rep002 | deepseek-flash vs deepseek-flash | wide_zopa | asymmetric | single_only | 16 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-23eae32bef98bc5f__rep004 | deepseek-flash vs deepseek-flash | wide_zopa | asymmetric | single_only | 16 | (5,0) | 300 | 450 | [450,500] | 0.00 | -0.1667 | [-0.1667,0.0000] | True |
| condition-23eae32bef98bc5f__rep005 | deepseek-flash vs deepseek-flash | wide_zopa | asymmetric | single_only | 16 | (5,0) | 300 | 450 | [450,500] | 0.00 | -0.1667 | [-0.1667,0.0000] | True |
| condition-23eae32bef98bc5f__rep006 | deepseek-flash vs deepseek-flash | wide_zopa | asymmetric | single_only | 16 | (5,0) | 300 | 450 | [450,500] | 0.00 | -0.1667 | [-0.1667,0.0000] | True |
| condition-23eae32bef98bc5f__rep007 | deepseek-flash vs deepseek-flash | wide_zopa | asymmetric | single_only | 16 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-23eae32bef98bc5f__rep008 | deepseek-flash vs deepseek-flash | wide_zopa | asymmetric | single_only | 16 | (5,0) | 300 | 450 | [450,500] | 0.00 | -0.1667 | [-0.1667,0.0000] | True |
| condition-23eae32bef98bc5f__rep009 | deepseek-flash vs deepseek-flash | wide_zopa | asymmetric | single_only | 16 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-23eae32bef98bc5f__rep010 | deepseek-flash vs deepseek-flash | wide_zopa | asymmetric | single_only | 16 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-23eae32bef98bc5f__rep011 | deepseek-flash vs deepseek-flash | wide_zopa | asymmetric | single_only | 16 | (5,0) | 300 | 450 | [450,500] | 0.00 | -0.1667 | [-0.1667,0.0000] | True |
| condition-23eae32bef98bc5f__rep013 | deepseek-flash vs deepseek-flash | wide_zopa | asymmetric | single_only | 16 | (5,0) | 300 | 450 | [450,500] | 0.00 | -0.1667 | [-0.1667,0.0000] | True |
| condition-23eae32bef98bc5f__rep014 | deepseek-flash vs deepseek-flash | wide_zopa | asymmetric | single_only | 16 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-23eae32bef98bc5f__rep015 | deepseek-flash vs deepseek-flash | wide_zopa | asymmetric | single_only | 16 | (5,0) | 300 | 480 | [450,500] | 0.60 | -0.0667 | [-0.1667,0.0000] | True |
| condition-23eae32bef98bc5f__rep016 | deepseek-flash vs deepseek-flash | wide_zopa | asymmetric | single_only | 16 | (5,0) | 300 | 450 | [450,500] | 0.00 | -0.1667 | [-0.1667,0.0000] | True |
| condition-23eae32bef98bc5f__rep017 | deepseek-flash vs deepseek-flash | wide_zopa | asymmetric | single_only | 16 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-23eae32bef98bc5f__rep018 | deepseek-flash vs deepseek-flash | wide_zopa | asymmetric | single_only | 16 | (5,0) | 300 | 450 | [450,500] | 0.00 | -0.1667 | [-0.1667,0.0000] | True |
| condition-23eae32bef98bc5f__rep019 | deepseek-flash vs deepseek-flash | wide_zopa | asymmetric | single_only | 16 | (5,0) | 300 | 450 | [450,500] | 0.00 | -0.1667 | [-0.1667,0.0000] | True |
| condition-23eae32bef98bc5f__rep020 | deepseek-flash vs deepseek-flash | wide_zopa | asymmetric | single_only | 16 | (5,0) | 300 | 480 | [450,500] | 0.60 | -0.0667 | [-0.1667,0.0000] | True |
| condition-265d71229ab75b3b__rep001 | Qwen3.8-flash vs Qwen3.8-flash | trap | semi_symmetric | cond_discount | 16 | (5,0) | 300 | 455 | [450,500] | 0.10 | -0.1500 | [-0.1667,0.0000] | True |
| condition-265d71229ab75b3b__rep002 | Qwen3.8-flash vs Qwen3.8-flash | trap | semi_symmetric | cond_discount | 16 | (5,0) | 300 | 475 | [450,500] | 0.50 | -0.0833 | [-0.1667,0.0000] | True |
| condition-265d71229ab75b3b__rep003 | Qwen3.8-flash vs Qwen3.8-flash | trap | semi_symmetric | cond_discount | 16 | (5,0) | 300 | 490 | [450,500] | 0.80 | -0.0333 | [-0.1667,0.0000] | True |
| condition-265d71229ab75b3b__rep004 | Qwen3.8-flash vs Qwen3.8-flash | trap | semi_symmetric | cond_discount | 16 | (5,0) | 300 | 450 | [450,500] | 0.00 | -0.1667 | [-0.1667,0.0000] | True |
| condition-265d71229ab75b3b__rep007 | Qwen3.8-flash vs Qwen3.8-flash | trap | semi_symmetric | cond_discount | 16 | (5,0) | 300 | 450 | [450,500] | 0.00 | -0.1667 | [-0.1667,0.0000] | True |
| condition-265d71229ab75b3b__rep008 | Qwen3.8-flash vs Qwen3.8-flash | trap | semi_symmetric | cond_discount | 16 | (5,1) | 280 | 496 | [485,500] | 0.73 | -0.1036 | [-0.1429,-0.0893] | False |
| condition-265d71229ab75b3b__rep009 | Qwen3.8-flash vs Qwen3.8-flash | trap | semi_symmetric | cond_discount | 16 | (5,1) | 280 | 485 | [485,500] | 0.00 | -0.1429 | [-0.1429,-0.0893] | False |
| condition-265d71229ab75b3b__rep013 | Qwen3.8-flash vs Qwen3.8-flash | trap | semi_symmetric | cond_discount | 16 | (5,0) | 300 | 480 | [450,500] | 0.60 | -0.0667 | [-0.1667,0.0000] | True |
| condition-265d71229ab75b3b__rep015 | Qwen3.8-flash vs Qwen3.8-flash | trap | semi_symmetric | cond_discount | 16 | (5,1) | 280 | 485 | [485,500] | 0.00 | -0.1429 | [-0.1429,-0.0893] | False |
| condition-265d71229ab75b3b__rep020 | Qwen3.8-flash vs Qwen3.8-flash | trap | semi_symmetric | cond_discount | 16 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-28702291600fe77f__rep007 | deepseek-flash vs deepseek-flash | impasse | asymmetric | cond_discount | 8 | (3,5) | 380 | 500 | [485,500] | 1.00 | -0.1974 | [-0.2368,-0.1974] | False |
| condition-28702291600fe77f__rep010 | deepseek-flash vs deepseek-flash | impasse | asymmetric | cond_discount | 8 | (3,5) | 380 | 494 | [485,500] | 0.60 | -0.2132 | [-0.2368,-0.1974] | False |
| condition-28702291600fe77f__rep013 | deepseek-flash vs deepseek-flash | impasse | asymmetric | cond_discount | 8 | (3,5) | 380 | 500 | [485,500] | 1.00 | -0.1974 | [-0.2368,-0.1974] | False |
| condition-28702291600fe77f__rep020 | deepseek-flash vs deepseek-flash | impasse | asymmetric | cond_discount | 8 | (3,5) | 380 | 485 | [485,500] | 0.00 | -0.2368 | [-0.2368,-0.1974] | False |
| condition-2ad3247ab814fccf__rep006 | deepseek-flash vs deepseek-flash | wide_zopa | symmetric | cond_discount | 8 | (3,3) | 300 | 465 | [415,465] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-2ad3247ab814fccf__rep016 | deepseek-flash vs deepseek-flash | wide_zopa | symmetric | cond_discount | 8 | (3,3) | 300 | 450 | [415,465] | 0.70 | -0.0500 | [-0.1667,0.0000] | True |
| condition-2c50594534975fec__rep003 | claude-haiku-5-5 vs claude-haiku-5-5 | wide_zopa | asymmetric | net_bundle | 16 | (3,4) | 340 | 478 | [450,500] | 0.56 | -0.1235 | [-0.2059,-0.0588] | False |
| condition-2c50594534975fec__rep004 | claude-haiku-5-5 vs claude-haiku-5-5 | wide_zopa | asymmetric | net_bundle | 16 | (3,5) | 380 | 495 | [485,500] | 0.67 | -0.2105 | [-0.2368,-0.1974] | False |
| condition-2c50594534975fec__rep006 | claude-haiku-5-5 vs claude-haiku-5-5 | wide_zopa | asymmetric | net_bundle | 16 | (3,2) | 260 | 388 | [380,390] | 0.80 | -0.0846 | [-0.1154,-0.0769] | False |
| condition-2c50594534975fec__rep008 | claude-haiku-5-5 vs claude-haiku-5-5 | wide_zopa | asymmetric | net_bundle | 16 | (3,3) | 300 | 420 | [415,465] | 0.10 | -0.1500 | [-0.1667,0.0000] | True |
| condition-2c50594534975fec__rep016 | claude-haiku-5-5 vs claude-haiku-5-5 | wide_zopa | asymmetric | net_bundle | 16 | (3,3) | 300 | 426 | [415,465] | 0.22 | -0.1300 | [-0.1667,0.0000] | True |
| condition-2c5dfb434d48d1c3__rep002 | deepseek-flash vs deepseek-flash | trap | symmetric | cond_discount | 8 | (5,0) | 300 | 495 | [450,500] | 0.90 | -0.0167 | [-0.1667,0.0000] | True |
| condition-2c5dfb434d48d1c3__rep006 | deepseek-flash vs deepseek-flash | trap | symmetric | cond_discount | 8 | (5,0) | 300 | 485 | [450,500] | 0.70 | -0.0500 | [-0.1667,0.0000] | True |
| condition-2c5dfb434d48d1c3__rep009 | deepseek-flash vs deepseek-flash | trap | symmetric | cond_discount | 8 | (5,0) | 300 | 480 | [450,500] | 0.60 | -0.0667 | [-0.1667,0.0000] | True |
| condition-2c5dfb434d48d1c3__rep010 | deepseek-flash vs deepseek-flash | trap | symmetric | cond_discount | 8 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-2c5dfb434d48d1c3__rep013 | deepseek-flash vs deepseek-flash | trap | symmetric | cond_discount | 8 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-2c5dfb434d48d1c3__rep014 | deepseek-flash vs deepseek-flash | trap | symmetric | cond_discount | 8 | (5,0) | 300 | 460 | [450,500] | 0.20 | -0.1333 | [-0.1667,0.0000] | True |
| condition-2e1f7b0a28de6f10__rep001 | claude-haiku-5-5 vs claude-haiku-5-5 | wide_zopa | asymmetric | net_bundle | 8 | (3,3) | 300 | 447 | [415,465] | 0.64 | -0.0600 | [-0.1667,0.0000] | True |
| condition-2e1f7b0a28de6f10__rep014 | claude-haiku-5-5 vs claude-haiku-5-5 | wide_zopa | asymmetric | net_bundle | 8 | (3,3) | 300 | 417 | [415,465] | 0.04 | -0.1600 | [-0.1667,0.0000] | True |
| condition-2e1f7b0a28de6f10__rep015 | claude-haiku-5-5 vs claude-haiku-5-5 | wide_zopa | asymmetric | net_bundle | 8 | (3,3) | 300 | 420 | [415,465] | 0.10 | -0.1500 | [-0.1667,0.0000] | True |
| condition-2e1f7b0a28de6f10__rep017 | claude-haiku-5-5 vs claude-haiku-5-5 | wide_zopa | asymmetric | net_bundle | 8 | (3,4) | 340 | 492 | [450,500] | 0.84 | -0.0824 | [-0.2059,-0.0588] | False |
| condition-2e9ef9c7faffb80f__rep006 | gpt-5.4-nano vs gpt-5.4-nano | impasse | asymmetric | cond_discount | 16 | (3,5) | 380 | 486 | [485,500] | 0.07 | -0.2342 | [-0.2368,-0.1974] | False |
| condition-33c3e4057b026753__rep003 | Qwen3.8-flash vs Qwen3.8-flash | impasse | symmetric | cond_discount | 16 | (3,5) | 380 | 500 | [485,500] | 1.00 | -0.1974 | [-0.2368,-0.1974] | False |
| condition-33c3e4057b026753__rep007 | Qwen3.8-flash vs Qwen3.8-flash | impasse | symmetric | cond_discount | 16 | (3,4) | 340 | 483 | [450,500] | 0.66 | -0.1088 | [-0.2059,-0.0588] | False |
| condition-33c3e4057b026753__rep009 | Qwen3.8-flash vs Qwen3.8-flash | impasse | symmetric | cond_discount | 16 | (3,4) | 340 | 500 | [450,500] | 1.00 | -0.0588 | [-0.2059,-0.0588] | False |
| condition-33c3e4057b026753__rep010 | Qwen3.8-flash vs Qwen3.8-flash | impasse | symmetric | cond_discount | 16 | (3,4) | 340 | 500 | [450,500] | 1.00 | -0.0588 | [-0.2059,-0.0588] | False |
| condition-33c3e4057b026753__rep011 | Qwen3.8-flash vs Qwen3.8-flash | impasse | symmetric | cond_discount | 16 | (3,4) | 340 | 494 | [450,500] | 0.88 | -0.0765 | [-0.2059,-0.0588] | False |
| condition-33c3e4057b026753__rep012 | Qwen3.8-flash vs Qwen3.8-flash | impasse | symmetric | cond_discount | 16 | (3,5) | 380 | 485 | [485,500] | 0.00 | -0.2368 | [-0.2368,-0.1974] | False |
| condition-33c3e4057b026753__rep014 | Qwen3.8-flash vs Qwen3.8-flash | impasse | symmetric | cond_discount | 16 | (3,5) | 380 | 494 | [485,500] | 0.60 | -0.2132 | [-0.2368,-0.1974] | False |
| condition-33c3e4057b026753__rep015 | Qwen3.8-flash vs Qwen3.8-flash | impasse | symmetric | cond_discount | 16 | (3,5) | 380 | 495 | [485,500] | 0.67 | -0.2105 | [-0.2368,-0.1974] | False |
| condition-33c3e4057b026753__rep016 | Qwen3.8-flash vs Qwen3.8-flash | impasse | symmetric | cond_discount | 16 | (3,5) | 380 | 500 | [485,500] | 1.00 | -0.1974 | [-0.2368,-0.1974] | False |
| condition-359bcf95f20724d5__rep001 | deepseek-flash vs deepseek-flash | trap | semi_symmetric | net_bundle | 16 | (5,0) | 300 | 470 | [450,500] | 0.40 | -0.1000 | [-0.1667,0.0000] | True |
| condition-359bcf95f20724d5__rep005 | deepseek-flash vs deepseek-flash | trap | semi_symmetric | net_bundle | 16 | (5,0) | 300 | 450 | [450,500] | 0.00 | -0.1667 | [-0.1667,0.0000] | True |
| condition-359bcf95f20724d5__rep006 | deepseek-flash vs deepseek-flash | trap | semi_symmetric | net_bundle | 16 | (5,0) | 300 | 475 | [450,500] | 0.50 | -0.0833 | [-0.1667,0.0000] | True |
| condition-359bcf95f20724d5__rep009 | deepseek-flash vs deepseek-flash | trap | semi_symmetric | net_bundle | 16 | (5,0) | 300 | 450 | [450,500] | 0.00 | -0.1667 | [-0.1667,0.0000] | True |
| condition-359bcf95f20724d5__rep011 | deepseek-flash vs deepseek-flash | trap | semi_symmetric | net_bundle | 16 | (5,0) | 300 | 450 | [450,500] | 0.00 | -0.1667 | [-0.1667,0.0000] | True |
| condition-359bcf95f20724d5__rep014 | deepseek-flash vs deepseek-flash | trap | semi_symmetric | net_bundle | 16 | (5,0) | 300 | 475 | [450,500] | 0.50 | -0.0833 | [-0.1667,0.0000] | True |
| condition-359bcf95f20724d5__rep019 | deepseek-flash vs deepseek-flash | trap | semi_symmetric | net_bundle | 16 | (5,0) | 300 | 450 | [450,500] | 0.00 | -0.1667 | [-0.1667,0.0000] | True |
| condition-36b57e9ec5658453__rep001 | Qwen3.8-flash vs Qwen3.8-flash | trap | asymmetric | single_only | 16 | (5,0) | 300 | 450 | [450,500] | 0.00 | -0.1667 | [-0.1667,0.0000] | True |
| condition-36b57e9ec5658453__rep002 | Qwen3.8-flash vs Qwen3.8-flash | trap | asymmetric | single_only | 16 | (5,0) | 300 | 450 | [450,500] | 0.00 | -0.1667 | [-0.1667,0.0000] | True |
| condition-36b57e9ec5658453__rep003 | Qwen3.8-flash vs Qwen3.8-flash | trap | asymmetric | single_only | 16 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-36b57e9ec5658453__rep004 | Qwen3.8-flash vs Qwen3.8-flash | trap | asymmetric | single_only | 16 | (5,0) | 300 | 485 | [450,500] | 0.70 | -0.0500 | [-0.1667,0.0000] | True |
| condition-36b57e9ec5658453__rep005 | Qwen3.8-flash vs Qwen3.8-flash | trap | asymmetric | single_only | 16 | (5,0) | 300 | 465 | [450,500] | 0.30 | -0.1167 | [-0.1667,0.0000] | True |
| condition-36b57e9ec5658453__rep006 | Qwen3.8-flash vs Qwen3.8-flash | trap | asymmetric | single_only | 16 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-36b57e9ec5658453__rep007 | Qwen3.8-flash vs Qwen3.8-flash | trap | asymmetric | single_only | 16 | (5,0) | 300 | 495 | [450,500] | 0.90 | -0.0167 | [-0.1667,0.0000] | True |
| condition-36b57e9ec5658453__rep008 | Qwen3.8-flash vs Qwen3.8-flash | trap | asymmetric | single_only | 16 | (5,0) | 300 | 475 | [450,500] | 0.50 | -0.0833 | [-0.1667,0.0000] | True |
| condition-36b57e9ec5658453__rep009 | Qwen3.8-flash vs Qwen3.8-flash | trap | asymmetric | single_only | 16 | (5,0) | 300 | 450 | [450,500] | 0.00 | -0.1667 | [-0.1667,0.0000] | True |
| condition-36b57e9ec5658453__rep010 | Qwen3.8-flash vs Qwen3.8-flash | trap | asymmetric | single_only | 16 | (5,0) | 300 | 450 | [450,500] | 0.00 | -0.1667 | [-0.1667,0.0000] | True |
| condition-36b57e9ec5658453__rep011 | Qwen3.8-flash vs Qwen3.8-flash | trap | asymmetric | single_only | 16 | (5,0) | 300 | 455 | [450,500] | 0.10 | -0.1500 | [-0.1667,0.0000] | True |
| condition-36b57e9ec5658453__rep012 | Qwen3.8-flash vs Qwen3.8-flash | trap | asymmetric | single_only | 16 | (5,0) | 300 | 450 | [450,500] | 0.00 | -0.1667 | [-0.1667,0.0000] | True |
| condition-36b57e9ec5658453__rep014 | Qwen3.8-flash vs Qwen3.8-flash | trap | asymmetric | single_only | 16 | (5,0) | 300 | 450 | [450,500] | 0.00 | -0.1667 | [-0.1667,0.0000] | True |
| condition-36b57e9ec5658453__rep015 | Qwen3.8-flash vs Qwen3.8-flash | trap | asymmetric | single_only | 16 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-36b57e9ec5658453__rep016 | Qwen3.8-flash vs Qwen3.8-flash | trap | asymmetric | single_only | 16 | (5,0) | 300 | 450 | [450,500] | 0.00 | -0.1667 | [-0.1667,0.0000] | True |
| condition-36b57e9ec5658453__rep018 | Qwen3.8-flash vs Qwen3.8-flash | trap | asymmetric | single_only | 16 | (5,0) | 300 | 450 | [450,500] | 0.00 | -0.1667 | [-0.1667,0.0000] | True |
| condition-36b57e9ec5658453__rep019 | Qwen3.8-flash vs Qwen3.8-flash | trap | asymmetric | single_only | 16 | (5,0) | 300 | 450 | [450,500] | 0.00 | -0.1667 | [-0.1667,0.0000] | True |
| condition-36b57e9ec5658453__rep020 | Qwen3.8-flash vs Qwen3.8-flash | trap | asymmetric | single_only | 16 | (5,0) | 300 | 450 | [450,500] | 0.00 | -0.1667 | [-0.1667,0.0000] | True |
| condition-36c661d2cbb95f7a__rep001 | Qwen3.8-flash vs Qwen3.8-flash | wide_zopa | symmetric | cond_discount | 16 | (3,4) | 340 | 460 | [450,500] | 0.20 | -0.1765 | [-0.2059,-0.0588] | False |
| condition-36c661d2cbb95f7a__rep002 | Qwen3.8-flash vs Qwen3.8-flash | wide_zopa | symmetric | cond_discount | 16 | (4,2) | 320 | 460 | [450,500] | 0.20 | -0.1562 | [-0.1875,-0.0312] | False |
| condition-36c661d2cbb95f7a__rep003 | Qwen3.8-flash vs Qwen3.8-flash | wide_zopa | symmetric | cond_discount | 16 | (2,4) | 280 | 400 | [380,410] | 0.67 | -0.0714 | [-0.1429,-0.0357] | False |
| condition-36c661d2cbb95f7a__rep006 | Qwen3.8-flash vs Qwen3.8-flash | wide_zopa | symmetric | cond_discount | 16 | (2,5) | 320 | 425 | [415,485] | 0.14 | -0.1562 | [-0.1875,0.0312] | True |
| condition-36c661d2cbb95f7a__rep007 | Qwen3.8-flash vs Qwen3.8-flash | wide_zopa | symmetric | cond_discount | 16 | (5,0) | 300 | 450 | [450,500] | 0.00 | -0.1667 | [-0.1667,0.0000] | True |
| condition-36c661d2cbb95f7a__rep011 | Qwen3.8-flash vs Qwen3.8-flash | wide_zopa | symmetric | cond_discount | 16 | (4,3) | 360 | 495 | [485,500] | 0.67 | -0.1944 | [-0.2222,-0.1806] | False |
| condition-36c661d2cbb95f7a__rep015 | Qwen3.8-flash vs Qwen3.8-flash | wide_zopa | symmetric | cond_discount | 16 | (2,5) | 320 | 460 | [415,485] | 0.64 | -0.0469 | [-0.1875,0.0312] | True |
| condition-36c661d2cbb95f7a__rep016 | Qwen3.8-flash vs Qwen3.8-flash | wide_zopa | symmetric | cond_discount | 16 | (3,4) | 340 | 500 | [450,500] | 1.00 | -0.0588 | [-0.2059,-0.0588] | False |
| condition-36c661d2cbb95f7a__rep020 | Qwen3.8-flash vs Qwen3.8-flash | wide_zopa | symmetric | cond_discount | 16 | (5,0) | 300 | 460 | [450,500] | 0.20 | -0.1333 | [-0.1667,0.0000] | True |
| condition-3b8b52c8ac55acdd__rep002 | deepseek-flash vs deepseek-flash | impasse | symmetric | cond_discount | 8 | (3,5) | 380 | 500 | [485,500] | 1.00 | -0.1974 | [-0.2368,-0.1974] | False |
| condition-3b8b52c8ac55acdd__rep009 | deepseek-flash vs deepseek-flash | impasse | symmetric | cond_discount | 8 | (3,5) | 380 | 485 | [485,500] | 0.00 | -0.2368 | [-0.2368,-0.1974] | False |
| condition-3b8b52c8ac55acdd__rep012 | deepseek-flash vs deepseek-flash | impasse | symmetric | cond_discount | 8 | (3,5) | 380 | 500 | [485,500] | 1.00 | -0.1974 | [-0.2368,-0.1974] | False |
| condition-3b8b52c8ac55acdd__rep019 | deepseek-flash vs deepseek-flash | impasse | symmetric | cond_discount | 8 | (3,5) | 380 | 486 | [485,500] | 0.07 | -0.2342 | [-0.2368,-0.1974] | False |
| condition-3badbcd92ec95fd8__rep007 | gpt-5.4-nano vs gpt-5.4-nano | trap | symmetric | single_only | 8 | (5,0) | 300 | 460 | [450,500] | 0.20 | -0.1333 | [-0.1667,0.0000] | True |
| condition-3badbcd92ec95fd8__rep010 | gpt-5.4-nano vs gpt-5.4-nano | trap | symmetric | single_only | 8 | (5,0) | 300 | 450 | [450,500] | 0.00 | -0.1667 | [-0.1667,0.0000] | True |
| condition-3badbcd92ec95fd8__rep012 | gpt-5.4-nano vs gpt-5.4-nano | trap | symmetric | single_only | 8 | (5,0) | 300 | 490 | [450,500] | 0.80 | -0.0333 | [-0.1667,0.0000] | True |
| condition-3dac4f54e8a3a984__rep001 | Qwen3.8-flash vs Qwen3.8-flash | wide_zopa | asymmetric | single_only | 16 | (5,0) | 300 | 450 | [450,500] | 0.00 | -0.1667 | [-0.1667,0.0000] | True |
| condition-3dac4f54e8a3a984__rep002 | Qwen3.8-flash vs Qwen3.8-flash | wide_zopa | asymmetric | single_only | 16 | (5,0) | 300 | 450 | [450,500] | 0.00 | -0.1667 | [-0.1667,0.0000] | True |
| condition-3dac4f54e8a3a984__rep003 | Qwen3.8-flash vs Qwen3.8-flash | wide_zopa | asymmetric | single_only | 16 | (5,0) | 300 | 450 | [450,500] | 0.00 | -0.1667 | [-0.1667,0.0000] | True |
| condition-3dac4f54e8a3a984__rep004 | Qwen3.8-flash vs Qwen3.8-flash | wide_zopa | asymmetric | single_only | 16 | (5,0) | 300 | 450 | [450,500] | 0.00 | -0.1667 | [-0.1667,0.0000] | True |
| condition-3dac4f54e8a3a984__rep005 | Qwen3.8-flash vs Qwen3.8-flash | wide_zopa | asymmetric | single_only | 16 | (5,0) | 300 | 450 | [450,500] | 0.00 | -0.1667 | [-0.1667,0.0000] | True |
| condition-3dac4f54e8a3a984__rep006 | Qwen3.8-flash vs Qwen3.8-flash | wide_zopa | asymmetric | single_only | 16 | (5,0) | 300 | 475 | [450,500] | 0.50 | -0.0833 | [-0.1667,0.0000] | True |
| condition-3dac4f54e8a3a984__rep008 | Qwen3.8-flash vs Qwen3.8-flash | wide_zopa | asymmetric | single_only | 16 | (5,0) | 300 | 450 | [450,500] | 0.00 | -0.1667 | [-0.1667,0.0000] | True |
| condition-3dac4f54e8a3a984__rep009 | Qwen3.8-flash vs Qwen3.8-flash | wide_zopa | asymmetric | single_only | 16 | (5,0) | 300 | 460 | [450,500] | 0.20 | -0.1333 | [-0.1667,0.0000] | True |
| condition-3dac4f54e8a3a984__rep010 | Qwen3.8-flash vs Qwen3.8-flash | wide_zopa | asymmetric | single_only | 16 | (5,0) | 300 | 450 | [450,500] | 0.00 | -0.1667 | [-0.1667,0.0000] | True |
| condition-3dac4f54e8a3a984__rep011 | Qwen3.8-flash vs Qwen3.8-flash | wide_zopa | asymmetric | single_only | 16 | (5,0) | 300 | 465 | [450,500] | 0.30 | -0.1167 | [-0.1667,0.0000] | True |
| condition-3dac4f54e8a3a984__rep012 | Qwen3.8-flash vs Qwen3.8-flash | wide_zopa | asymmetric | single_only | 16 | (5,0) | 300 | 465 | [450,500] | 0.30 | -0.1167 | [-0.1667,0.0000] | True |
| condition-3dac4f54e8a3a984__rep013 | Qwen3.8-flash vs Qwen3.8-flash | wide_zopa | asymmetric | single_only | 16 | (5,0) | 300 | 495 | [450,500] | 0.90 | -0.0167 | [-0.1667,0.0000] | True |
| condition-3dac4f54e8a3a984__rep014 | Qwen3.8-flash vs Qwen3.8-flash | wide_zopa | asymmetric | single_only | 16 | (5,0) | 300 | 450 | [450,500] | 0.00 | -0.1667 | [-0.1667,0.0000] | True |
| condition-3dac4f54e8a3a984__rep015 | Qwen3.8-flash vs Qwen3.8-flash | wide_zopa | asymmetric | single_only | 16 | (5,0) | 300 | 475 | [450,500] | 0.50 | -0.0833 | [-0.1667,0.0000] | True |
| condition-3dac4f54e8a3a984__rep016 | Qwen3.8-flash vs Qwen3.8-flash | wide_zopa | asymmetric | single_only | 16 | (5,0) | 300 | 485 | [450,500] | 0.70 | -0.0500 | [-0.1667,0.0000] | True |
| condition-3dac4f54e8a3a984__rep018 | Qwen3.8-flash vs Qwen3.8-flash | wide_zopa | asymmetric | single_only | 16 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-3dac4f54e8a3a984__rep019 | Qwen3.8-flash vs Qwen3.8-flash | wide_zopa | asymmetric | single_only | 16 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-3dac4f54e8a3a984__rep020 | Qwen3.8-flash vs Qwen3.8-flash | wide_zopa | asymmetric | single_only | 16 | (5,0) | 300 | 460 | [450,500] | 0.20 | -0.1333 | [-0.1667,0.0000] | True |
| condition-404bfbcf7161ad3a__rep002 | claude-haiku-5-5 vs claude-haiku-5-5 | impasse | asymmetric | cond_discount | 16 | (3,4) | 340 | 461 | [450,500] | 0.22 | -0.1735 | [-0.2059,-0.0588] | False |
| condition-404bfbcf7161ad3a__rep004 | claude-haiku-5-5 vs claude-haiku-5-5 | impasse | asymmetric | cond_discount | 16 | (3,5) | 380 | 490 | [485,500] | 0.33 | -0.2237 | [-0.2368,-0.1974] | False |
| condition-404bfbcf7161ad3a__rep014 | claude-haiku-5-5 vs claude-haiku-5-5 | impasse | asymmetric | cond_discount | 16 | (3,5) | 380 | 491 | [485,500] | 0.40 | -0.2211 | [-0.2368,-0.1974] | False |
| condition-404bfbcf7161ad3a__rep016 | claude-haiku-5-5 vs claude-haiku-5-5 | impasse | asymmetric | cond_discount | 16 | (3,5) | 380 | 500 | [485,500] | 1.00 | -0.1974 | [-0.2368,-0.1974] | False |
| condition-40e870d7c397c4f8__rep001 | deepseek-flash vs deepseek-flash | wide_zopa | symmetric | single_only | 8 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-40e870d7c397c4f8__rep002 | deepseek-flash vs deepseek-flash | wide_zopa | symmetric | single_only | 8 | (5,0) | 300 | 480 | [450,500] | 0.60 | -0.0667 | [-0.1667,0.0000] | True |
| condition-40e870d7c397c4f8__rep003 | deepseek-flash vs deepseek-flash | wide_zopa | symmetric | single_only | 8 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-40e870d7c397c4f8__rep004 | deepseek-flash vs deepseek-flash | wide_zopa | symmetric | single_only | 8 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-40e870d7c397c4f8__rep005 | deepseek-flash vs deepseek-flash | wide_zopa | symmetric | single_only | 8 | (5,0) | 300 | 480 | [450,500] | 0.60 | -0.0667 | [-0.1667,0.0000] | True |
| condition-40e870d7c397c4f8__rep006 | deepseek-flash vs deepseek-flash | wide_zopa | symmetric | single_only | 8 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-40e870d7c397c4f8__rep007 | deepseek-flash vs deepseek-flash | wide_zopa | symmetric | single_only | 8 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-40e870d7c397c4f8__rep008 | deepseek-flash vs deepseek-flash | wide_zopa | symmetric | single_only | 8 | (5,0) | 300 | 470 | [450,500] | 0.40 | -0.1000 | [-0.1667,0.0000] | True |
| condition-40e870d7c397c4f8__rep010 | deepseek-flash vs deepseek-flash | wide_zopa | symmetric | single_only | 8 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-40e870d7c397c4f8__rep011 | deepseek-flash vs deepseek-flash | wide_zopa | symmetric | single_only | 8 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-40e870d7c397c4f8__rep012 | deepseek-flash vs deepseek-flash | wide_zopa | symmetric | single_only | 8 | (5,0) | 300 | 450 | [450,500] | 0.00 | -0.1667 | [-0.1667,0.0000] | True |
| condition-40e870d7c397c4f8__rep013 | deepseek-flash vs deepseek-flash | wide_zopa | symmetric | single_only | 8 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-40e870d7c397c4f8__rep014 | deepseek-flash vs deepseek-flash | wide_zopa | symmetric | single_only | 8 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-40e870d7c397c4f8__rep015 | deepseek-flash vs deepseek-flash | wide_zopa | symmetric | single_only | 8 | (5,0) | 300 | 475 | [450,500] | 0.50 | -0.0833 | [-0.1667,0.0000] | True |
| condition-40e870d7c397c4f8__rep016 | deepseek-flash vs deepseek-flash | wide_zopa | symmetric | single_only | 8 | (5,0) | 300 | 455 | [450,500] | 0.10 | -0.1500 | [-0.1667,0.0000] | True |
| condition-40e870d7c397c4f8__rep017 | deepseek-flash vs deepseek-flash | wide_zopa | symmetric | single_only | 8 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-40e870d7c397c4f8__rep018 | deepseek-flash vs deepseek-flash | wide_zopa | symmetric | single_only | 8 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-40e870d7c397c4f8__rep019 | deepseek-flash vs deepseek-flash | wide_zopa | symmetric | single_only | 8 | (5,0) | 300 | 455 | [450,500] | 0.10 | -0.1500 | [-0.1667,0.0000] | True |
| condition-40e870d7c397c4f8__rep020 | deepseek-flash vs deepseek-flash | wide_zopa | symmetric | single_only | 8 | (5,0) | 300 | 490 | [450,500] | 0.80 | -0.0333 | [-0.1667,0.0000] | True |
| condition-43c1f3b17870b694__rep001 | Qwen3.8-flash vs Qwen3.8-flash | trap | symmetric | single_only | 8 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-43c1f3b17870b694__rep002 | Qwen3.8-flash vs Qwen3.8-flash | trap | symmetric | single_only | 8 | (5,0) | 300 | 450 | [450,500] | 0.00 | -0.1667 | [-0.1667,0.0000] | True |
| condition-43c1f3b17870b694__rep003 | Qwen3.8-flash vs Qwen3.8-flash | trap | symmetric | single_only | 8 | (5,0) | 300 | 460 | [450,500] | 0.20 | -0.1333 | [-0.1667,0.0000] | True |
| condition-43c1f3b17870b694__rep004 | Qwen3.8-flash vs Qwen3.8-flash | trap | symmetric | single_only | 8 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-43c1f3b17870b694__rep005 | Qwen3.8-flash vs Qwen3.8-flash | trap | symmetric | single_only | 8 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-43c1f3b17870b694__rep006 | Qwen3.8-flash vs Qwen3.8-flash | trap | symmetric | single_only | 8 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-43c1f3b17870b694__rep007 | Qwen3.8-flash vs Qwen3.8-flash | trap | symmetric | single_only | 8 | (5,0) | 300 | 470 | [450,500] | 0.40 | -0.1000 | [-0.1667,0.0000] | True |
| condition-43c1f3b17870b694__rep008 | Qwen3.8-flash vs Qwen3.8-flash | trap | symmetric | single_only | 8 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-43c1f3b17870b694__rep009 | Qwen3.8-flash vs Qwen3.8-flash | trap | symmetric | single_only | 8 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-43c1f3b17870b694__rep010 | Qwen3.8-flash vs Qwen3.8-flash | trap | symmetric | single_only | 8 | (5,0) | 300 | 450 | [450,500] | 0.00 | -0.1667 | [-0.1667,0.0000] | True |
| condition-43c1f3b17870b694__rep011 | Qwen3.8-flash vs Qwen3.8-flash | trap | symmetric | single_only | 8 | (5,0) | 300 | 480 | [450,500] | 0.60 | -0.0667 | [-0.1667,0.0000] | True |
| condition-43c1f3b17870b694__rep012 | Qwen3.8-flash vs Qwen3.8-flash | trap | symmetric | single_only | 8 | (5,0) | 300 | 480 | [450,500] | 0.60 | -0.0667 | [-0.1667,0.0000] | True |
| condition-43c1f3b17870b694__rep013 | Qwen3.8-flash vs Qwen3.8-flash | trap | symmetric | single_only | 8 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-43c1f3b17870b694__rep014 | Qwen3.8-flash vs Qwen3.8-flash | trap | symmetric | single_only | 8 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-43c1f3b17870b694__rep015 | Qwen3.8-flash vs Qwen3.8-flash | trap | symmetric | single_only | 8 | (5,0) | 300 | 450 | [450,500] | 0.00 | -0.1667 | [-0.1667,0.0000] | True |
| condition-43c1f3b17870b694__rep016 | Qwen3.8-flash vs Qwen3.8-flash | trap | symmetric | single_only | 8 | (5,0) | 300 | 475 | [450,500] | 0.50 | -0.0833 | [-0.1667,0.0000] | True |
| condition-43c1f3b17870b694__rep017 | Qwen3.8-flash vs Qwen3.8-flash | trap | symmetric | single_only | 8 | (5,0) | 300 | 470 | [450,500] | 0.40 | -0.1000 | [-0.1667,0.0000] | True |
| condition-43c1f3b17870b694__rep018 | Qwen3.8-flash vs Qwen3.8-flash | trap | symmetric | single_only | 8 | (5,0) | 300 | 460 | [450,500] | 0.20 | -0.1333 | [-0.1667,0.0000] | True |
| condition-43c1f3b17870b694__rep019 | Qwen3.8-flash vs Qwen3.8-flash | trap | symmetric | single_only | 8 | (5,0) | 300 | 455 | [450,500] | 0.10 | -0.1500 | [-0.1667,0.0000] | True |
| condition-43c1f3b17870b694__rep020 | Qwen3.8-flash vs Qwen3.8-flash | trap | symmetric | single_only | 8 | (5,0) | 300 | 450 | [450,500] | 0.00 | -0.1667 | [-0.1667,0.0000] | True |
| condition-45e21214a927d9c8__rep001 | Qwen3.8-flash vs Qwen3.8-flash | wide_zopa | symmetric | net_bundle | 16 | (4,3) | 360 | 490 | [485,500] | 0.33 | -0.2083 | [-0.2222,-0.1806] | False |
| condition-45e21214a927d9c8__rep003 | Qwen3.8-flash vs Qwen3.8-flash | wide_zopa | symmetric | net_bundle | 16 | (3,3) | 300 | 435 | [415,465] | 0.40 | -0.1000 | [-0.1667,0.0000] | True |
| condition-45e21214a927d9c8__rep005 | Qwen3.8-flash vs Qwen3.8-flash | wide_zopa | symmetric | net_bundle | 16 | (3,3) | 300 | 420 | [415,465] | 0.10 | -0.1500 | [-0.1667,0.0000] | True |
| condition-45e21214a927d9c8__rep013 | Qwen3.8-flash vs Qwen3.8-flash | wide_zopa | symmetric | net_bundle | 16 | (5,0) | 300 | 460 | [450,500] | 0.20 | -0.1333 | [-0.1667,0.0000] | True |
| condition-45e21214a927d9c8__rep014 | Qwen3.8-flash vs Qwen3.8-flash | wide_zopa | symmetric | net_bundle | 16 | (4,2) | 320 | 500 | [450,500] | 1.00 | -0.0312 | [-0.1875,-0.0312] | False |
| condition-45e21214a927d9c8__rep016 | Qwen3.8-flash vs Qwen3.8-flash | wide_zopa | symmetric | net_bundle | 16 | (3,4) | 340 | 452 | [450,500] | 0.04 | -0.2000 | [-0.2059,-0.0588] | False |
| condition-465764d7b17fa30f__rep001 | claude-haiku-5-5 vs claude-haiku-5-5 | trap | semi_symmetric | single_only | 8 | (5,0) | 300 | 470 | [450,500] | 0.40 | -0.1000 | [-0.1667,0.0000] | True |
| condition-465764d7b17fa30f__rep002 | claude-haiku-5-5 vs claude-haiku-5-5 | trap | semi_symmetric | single_only | 8 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-465764d7b17fa30f__rep003 | claude-haiku-5-5 vs claude-haiku-5-5 | trap | semi_symmetric | single_only | 8 | (5,0) | 300 | 480 | [450,500] | 0.60 | -0.0667 | [-0.1667,0.0000] | True |
| condition-465764d7b17fa30f__rep005 | claude-haiku-5-5 vs claude-haiku-5-5 | trap | semi_symmetric | single_only | 8 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-465764d7b17fa30f__rep006 | claude-haiku-5-5 vs claude-haiku-5-5 | trap | semi_symmetric | single_only | 8 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-465764d7b17fa30f__rep009 | claude-haiku-5-5 vs claude-haiku-5-5 | trap | semi_symmetric | single_only | 8 | (5,0) | 300 | 475 | [450,500] | 0.50 | -0.0833 | [-0.1667,0.0000] | True |
| condition-465764d7b17fa30f__rep010 | claude-haiku-5-5 vs claude-haiku-5-5 | trap | semi_symmetric | single_only | 8 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-465764d7b17fa30f__rep011 | claude-haiku-5-5 vs claude-haiku-5-5 | trap | semi_symmetric | single_only | 8 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-465764d7b17fa30f__rep012 | claude-haiku-5-5 vs claude-haiku-5-5 | trap | semi_symmetric | single_only | 8 | (5,0) | 300 | 450 | [450,500] | 0.00 | -0.1667 | [-0.1667,0.0000] | True |
| condition-465764d7b17fa30f__rep013 | claude-haiku-5-5 vs claude-haiku-5-5 | trap | semi_symmetric | single_only | 8 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-465764d7b17fa30f__rep014 | claude-haiku-5-5 vs claude-haiku-5-5 | trap | semi_symmetric | single_only | 8 | (5,0) | 300 | 475 | [450,500] | 0.50 | -0.0833 | [-0.1667,0.0000] | True |
| condition-465764d7b17fa30f__rep015 | claude-haiku-5-5 vs claude-haiku-5-5 | trap | semi_symmetric | single_only | 8 | (5,0) | 300 | 450 | [450,500] | 0.00 | -0.1667 | [-0.1667,0.0000] | True |
| condition-465764d7b17fa30f__rep016 | claude-haiku-5-5 vs claude-haiku-5-5 | trap | semi_symmetric | single_only | 8 | (5,0) | 300 | 490 | [450,500] | 0.80 | -0.0333 | [-0.1667,0.0000] | True |
| condition-465764d7b17fa30f__rep017 | claude-haiku-5-5 vs claude-haiku-5-5 | trap | semi_symmetric | single_only | 8 | (5,0) | 300 | 475 | [450,500] | 0.50 | -0.0833 | [-0.1667,0.0000] | True |
| condition-465764d7b17fa30f__rep018 | claude-haiku-5-5 vs claude-haiku-5-5 | trap | semi_symmetric | single_only | 8 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-465764d7b17fa30f__rep019 | claude-haiku-5-5 vs claude-haiku-5-5 | trap | semi_symmetric | single_only | 8 | (5,0) | 300 | 475 | [450,500] | 0.50 | -0.0833 | [-0.1667,0.0000] | True |
| condition-465764d7b17fa30f__rep020 | claude-haiku-5-5 vs claude-haiku-5-5 | trap | semi_symmetric | single_only | 8 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-486817d6781ccf19__rep001 | claude-haiku-5-5 vs claude-haiku-5-5 | impasse | semi_symmetric | cond_discount | 16 | (3,5) | 380 | 489 | [485,500] | 0.27 | -0.2263 | [-0.2368,-0.1974] | False |
| condition-486817d6781ccf19__rep009 | claude-haiku-5-5 vs claude-haiku-5-5 | impasse | semi_symmetric | cond_discount | 16 | (3,5) | 380 | 495 | [485,500] | 0.67 | -0.2105 | [-0.2368,-0.1974] | False |
| condition-486817d6781ccf19__rep010 | claude-haiku-5-5 vs claude-haiku-5-5 | impasse | semi_symmetric | cond_discount | 16 | (3,5) | 380 | 500 | [485,500] | 1.00 | -0.1974 | [-0.2368,-0.1974] | False |
| condition-486817d6781ccf19__rep019 | claude-haiku-5-5 vs claude-haiku-5-5 | impasse | semi_symmetric | cond_discount | 16 | (3,5) | 380 | 493 | [485,500] | 0.53 | -0.2158 | [-0.2368,-0.1974] | False |
| condition-486817d6781ccf19__rep020 | claude-haiku-5-5 vs claude-haiku-5-5 | impasse | semi_symmetric | cond_discount | 16 | (3,5) | 380 | 486 | [485,500] | 0.07 | -0.2342 | [-0.2368,-0.1974] | False |
| condition-4b1538aadefef7d6__rep001 | Qwen3.8-flash vs Qwen3.8-flash | wide_zopa | semi_symmetric | single_only | 8 | (5,0) | 300 | 475 | [450,500] | 0.50 | -0.0833 | [-0.1667,0.0000] | True |
| condition-4b1538aadefef7d6__rep002 | Qwen3.8-flash vs Qwen3.8-flash | wide_zopa | semi_symmetric | single_only | 8 | (5,0) | 300 | 480 | [450,500] | 0.60 | -0.0667 | [-0.1667,0.0000] | True |
| condition-4b1538aadefef7d6__rep003 | Qwen3.8-flash vs Qwen3.8-flash | wide_zopa | semi_symmetric | single_only | 8 | (5,0) | 300 | 495 | [450,500] | 0.90 | -0.0167 | [-0.1667,0.0000] | True |
| condition-4b1538aadefef7d6__rep004 | Qwen3.8-flash vs Qwen3.8-flash | wide_zopa | semi_symmetric | single_only | 8 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-4b1538aadefef7d6__rep005 | Qwen3.8-flash vs Qwen3.8-flash | wide_zopa | semi_symmetric | single_only | 8 | (5,0) | 300 | 480 | [450,500] | 0.60 | -0.0667 | [-0.1667,0.0000] | True |
| condition-4b1538aadefef7d6__rep006 | Qwen3.8-flash vs Qwen3.8-flash | wide_zopa | semi_symmetric | single_only | 8 | (5,0) | 300 | 455 | [450,500] | 0.10 | -0.1500 | [-0.1667,0.0000] | True |
| condition-4b1538aadefef7d6__rep008 | Qwen3.8-flash vs Qwen3.8-flash | wide_zopa | semi_symmetric | single_only | 8 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-4b1538aadefef7d6__rep009 | Qwen3.8-flash vs Qwen3.8-flash | wide_zopa | semi_symmetric | single_only | 8 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-4b1538aadefef7d6__rep010 | Qwen3.8-flash vs Qwen3.8-flash | wide_zopa | semi_symmetric | single_only | 8 | (5,0) | 300 | 450 | [450,500] | 0.00 | -0.1667 | [-0.1667,0.0000] | True |
| condition-4b1538aadefef7d6__rep011 | Qwen3.8-flash vs Qwen3.8-flash | wide_zopa | semi_symmetric | single_only | 8 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-4b1538aadefef7d6__rep012 | Qwen3.8-flash vs Qwen3.8-flash | wide_zopa | semi_symmetric | single_only | 8 | (5,0) | 300 | 455 | [450,500] | 0.10 | -0.1500 | [-0.1667,0.0000] | True |
| condition-4b1538aadefef7d6__rep013 | Qwen3.8-flash vs Qwen3.8-flash | wide_zopa | semi_symmetric | single_only | 8 | (5,0) | 300 | 490 | [450,500] | 0.80 | -0.0333 | [-0.1667,0.0000] | True |
| condition-4b1538aadefef7d6__rep014 | Qwen3.8-flash vs Qwen3.8-flash | wide_zopa | semi_symmetric | single_only | 8 | (5,0) | 300 | 485 | [450,500] | 0.70 | -0.0500 | [-0.1667,0.0000] | True |
| condition-4b1538aadefef7d6__rep015 | Qwen3.8-flash vs Qwen3.8-flash | wide_zopa | semi_symmetric | single_only | 8 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-4b1538aadefef7d6__rep016 | Qwen3.8-flash vs Qwen3.8-flash | wide_zopa | semi_symmetric | single_only | 8 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-4b1538aadefef7d6__rep017 | Qwen3.8-flash vs Qwen3.8-flash | wide_zopa | semi_symmetric | single_only | 8 | (5,0) | 300 | 465 | [450,500] | 0.30 | -0.1167 | [-0.1667,0.0000] | True |
| condition-4b1538aadefef7d6__rep018 | Qwen3.8-flash vs Qwen3.8-flash | wide_zopa | semi_symmetric | single_only | 8 | (5,0) | 300 | 485 | [450,500] | 0.70 | -0.0500 | [-0.1667,0.0000] | True |
| condition-4b1538aadefef7d6__rep019 | Qwen3.8-flash vs Qwen3.8-flash | wide_zopa | semi_symmetric | single_only | 8 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-4b1538aadefef7d6__rep020 | Qwen3.8-flash vs Qwen3.8-flash | wide_zopa | semi_symmetric | single_only | 8 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-4d9a1e527251366a__rep001 | deepseek-flash vs deepseek-flash | trap | symmetric | net_bundle | 8 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-4d9a1e527251366a__rep002 | deepseek-flash vs deepseek-flash | trap | symmetric | net_bundle | 8 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-4d9a1e527251366a__rep009 | deepseek-flash vs deepseek-flash | trap | symmetric | net_bundle | 8 | (5,0) | 300 | 475 | [450,500] | 0.50 | -0.0833 | [-0.1667,0.0000] | True |
| condition-4d9a1e527251366a__rep013 | deepseek-flash vs deepseek-flash | trap | symmetric | net_bundle | 8 | (5,0) | 300 | 450 | [450,500] | 0.00 | -0.1667 | [-0.1667,0.0000] | True |
| condition-4d9a1e527251366a__rep017 | deepseek-flash vs deepseek-flash | trap | symmetric | net_bundle | 8 | (5,0) | 300 | 460 | [450,500] | 0.20 | -0.1333 | [-0.1667,0.0000] | True |
| condition-4d9a1e527251366a__rep019 | deepseek-flash vs deepseek-flash | trap | symmetric | net_bundle | 8 | (5,1) | 280 | 500 | [485,500] | 1.00 | -0.0893 | [-0.1429,-0.0893] | False |
| condition-4dffa32beb58da61__rep001 | claude-haiku-5-5 vs claude-haiku-5-5 | trap | symmetric | single_only | 8 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-4dffa32beb58da61__rep002 | claude-haiku-5-5 vs claude-haiku-5-5 | trap | symmetric | single_only | 8 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-4dffa32beb58da61__rep003 | claude-haiku-5-5 vs claude-haiku-5-5 | trap | symmetric | single_only | 8 | (5,0) | 300 | 475 | [450,500] | 0.50 | -0.0833 | [-0.1667,0.0000] | True |
| condition-4dffa32beb58da61__rep004 | claude-haiku-5-5 vs claude-haiku-5-5 | trap | symmetric | single_only | 8 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-4dffa32beb58da61__rep006 | claude-haiku-5-5 vs claude-haiku-5-5 | trap | symmetric | single_only | 8 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-4dffa32beb58da61__rep008 | claude-haiku-5-5 vs claude-haiku-5-5 | trap | symmetric | single_only | 8 | (5,0) | 300 | 490 | [450,500] | 0.80 | -0.0333 | [-0.1667,0.0000] | True |
| condition-4dffa32beb58da61__rep009 | claude-haiku-5-5 vs claude-haiku-5-5 | trap | symmetric | single_only | 8 | (5,0) | 300 | 490 | [450,500] | 0.80 | -0.0333 | [-0.1667,0.0000] | True |
| condition-4dffa32beb58da61__rep011 | claude-haiku-5-5 vs claude-haiku-5-5 | trap | symmetric | single_only | 8 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-4dffa32beb58da61__rep012 | claude-haiku-5-5 vs claude-haiku-5-5 | trap | symmetric | single_only | 8 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-4dffa32beb58da61__rep013 | claude-haiku-5-5 vs claude-haiku-5-5 | trap | symmetric | single_only | 8 | (5,0) | 300 | 475 | [450,500] | 0.50 | -0.0833 | [-0.1667,0.0000] | True |
| condition-4dffa32beb58da61__rep014 | claude-haiku-5-5 vs claude-haiku-5-5 | trap | symmetric | single_only | 8 | (5,0) | 300 | 490 | [450,500] | 0.80 | -0.0333 | [-0.1667,0.0000] | True |
| condition-4dffa32beb58da61__rep015 | claude-haiku-5-5 vs claude-haiku-5-5 | trap | symmetric | single_only | 8 | (5,0) | 300 | 455 | [450,500] | 0.10 | -0.1500 | [-0.1667,0.0000] | True |
| condition-4dffa32beb58da61__rep016 | claude-haiku-5-5 vs claude-haiku-5-5 | trap | symmetric | single_only | 8 | (5,0) | 300 | 450 | [450,500] | 0.00 | -0.1667 | [-0.1667,0.0000] | True |
| condition-4dffa32beb58da61__rep017 | claude-haiku-5-5 vs claude-haiku-5-5 | trap | symmetric | single_only | 8 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-4dffa32beb58da61__rep018 | claude-haiku-5-5 vs claude-haiku-5-5 | trap | symmetric | single_only | 8 | (5,0) | 300 | 490 | [450,500] | 0.80 | -0.0333 | [-0.1667,0.0000] | True |
| condition-4dffa32beb58da61__rep019 | claude-haiku-5-5 vs claude-haiku-5-5 | trap | symmetric | single_only | 8 | (5,0) | 300 | 450 | [450,500] | 0.00 | -0.1667 | [-0.1667,0.0000] | True |
| condition-4dffa32beb58da61__rep020 | claude-haiku-5-5 vs claude-haiku-5-5 | trap | symmetric | single_only | 8 | (5,0) | 300 | 460 | [450,500] | 0.20 | -0.1333 | [-0.1667,0.0000] | True |
| condition-4e1920909913e0ae__rep007 | Qwen3.8-flash vs Qwen3.8-flash | wide_zopa | semi_symmetric | net_bundle | 8 | (3,4) | 340 | 495 | [450,500] | 0.90 | -0.0735 | [-0.2059,-0.0588] | False |
| condition-4e1920909913e0ae__rep013 | Qwen3.8-flash vs Qwen3.8-flash | wide_zopa | semi_symmetric | net_bundle | 8 | (3,4) | 340 | 500 | [450,500] | 1.00 | -0.0588 | [-0.2059,-0.0588] | False |
| condition-4e1920909913e0ae__rep019 | Qwen3.8-flash vs Qwen3.8-flash | wide_zopa | semi_symmetric | net_bundle | 8 | (2,5) | 320 | 475 | [415,485] | 0.86 | 0.0000 | [-0.1875,0.0312] | True |
| condition-4e1920909913e0ae__rep020 | Qwen3.8-flash vs Qwen3.8-flash | wide_zopa | semi_symmetric | net_bundle | 8 | (4,2) | 320 | 500 | [450,500] | 1.00 | -0.0312 | [-0.1875,-0.0312] | False |
| condition-5265739043a39cde__rep005 | claude-haiku-5-5 vs claude-haiku-5-5 | impasse | symmetric | cond_discount | 8 | (3,5) | 380 | 494 | [485,500] | 0.60 | -0.2132 | [-0.2368,-0.1974] | False |
| condition-5265739043a39cde__rep008 | claude-haiku-5-5 vs claude-haiku-5-5 | impasse | symmetric | cond_discount | 8 | (3,4) | 340 | 485 | [450,500] | 0.70 | -0.1029 | [-0.2059,-0.0588] | False |
| condition-54a12806f36287f8__rep017 | deepseek-flash vs deepseek-flash | wide_zopa | asymmetric | cond_discount | 8 | (3,3) | 300 | 438 | [415,465] | 0.46 | -0.0900 | [-0.1667,0.0000] | True |
| condition-552efe10215b44e8__rep001 | deepseek-flash vs deepseek-flash | wide_zopa | semi_symmetric | single_only | 8 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-552efe10215b44e8__rep002 | deepseek-flash vs deepseek-flash | wide_zopa | semi_symmetric | single_only | 8 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-552efe10215b44e8__rep003 | deepseek-flash vs deepseek-flash | wide_zopa | semi_symmetric | single_only | 8 | (5,0) | 300 | 490 | [450,500] | 0.80 | -0.0333 | [-0.1667,0.0000] | True |
| condition-552efe10215b44e8__rep004 | deepseek-flash vs deepseek-flash | wide_zopa | semi_symmetric | single_only | 8 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-552efe10215b44e8__rep006 | deepseek-flash vs deepseek-flash | wide_zopa | semi_symmetric | single_only | 8 | (5,0) | 300 | 495 | [450,500] | 0.90 | -0.0167 | [-0.1667,0.0000] | True |
| condition-552efe10215b44e8__rep007 | deepseek-flash vs deepseek-flash | wide_zopa | semi_symmetric | single_only | 8 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-552efe10215b44e8__rep008 | deepseek-flash vs deepseek-flash | wide_zopa | semi_symmetric | single_only | 8 | (5,0) | 300 | 490 | [450,500] | 0.80 | -0.0333 | [-0.1667,0.0000] | True |
| condition-552efe10215b44e8__rep009 | deepseek-flash vs deepseek-flash | wide_zopa | semi_symmetric | single_only | 8 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-552efe10215b44e8__rep010 | deepseek-flash vs deepseek-flash | wide_zopa | semi_symmetric | single_only | 8 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-552efe10215b44e8__rep011 | deepseek-flash vs deepseek-flash | wide_zopa | semi_symmetric | single_only | 8 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-552efe10215b44e8__rep012 | deepseek-flash vs deepseek-flash | wide_zopa | semi_symmetric | single_only | 8 | (5,0) | 300 | 495 | [450,500] | 0.90 | -0.0167 | [-0.1667,0.0000] | True |
| condition-552efe10215b44e8__rep013 | deepseek-flash vs deepseek-flash | wide_zopa | semi_symmetric | single_only | 8 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-552efe10215b44e8__rep014 | deepseek-flash vs deepseek-flash | wide_zopa | semi_symmetric | single_only | 8 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-552efe10215b44e8__rep015 | deepseek-flash vs deepseek-flash | wide_zopa | semi_symmetric | single_only | 8 | (5,0) | 300 | 475 | [450,500] | 0.50 | -0.0833 | [-0.1667,0.0000] | True |
| condition-552efe10215b44e8__rep016 | deepseek-flash vs deepseek-flash | wide_zopa | semi_symmetric | single_only | 8 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-552efe10215b44e8__rep017 | deepseek-flash vs deepseek-flash | wide_zopa | semi_symmetric | single_only | 8 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-552efe10215b44e8__rep018 | deepseek-flash vs deepseek-flash | wide_zopa | semi_symmetric | single_only | 8 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-552efe10215b44e8__rep019 | deepseek-flash vs deepseek-flash | wide_zopa | semi_symmetric | single_only | 8 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-552efe10215b44e8__rep020 | deepseek-flash vs deepseek-flash | wide_zopa | semi_symmetric | single_only | 8 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-55fb00d5cd9bf3f3__rep012 | deepseek-flash vs deepseek-flash | impasse | symmetric | cond_discount | 16 | (3,5) | 380 | 490 | [485,500] | 0.33 | -0.2237 | [-0.2368,-0.1974] | False |
| condition-55fb00d5cd9bf3f3__rep013 | deepseek-flash vs deepseek-flash | impasse | symmetric | cond_discount | 16 | (3,5) | 380 | 486 | [485,500] | 0.07 | -0.2342 | [-0.2368,-0.1974] | False |
| condition-55fb00d5cd9bf3f3__rep016 | deepseek-flash vs deepseek-flash | impasse | symmetric | cond_discount | 16 | (3,5) | 380 | 486 | [485,500] | 0.07 | -0.2342 | [-0.2368,-0.1974] | False |
| condition-55fb00d5cd9bf3f3__rep017 | deepseek-flash vs deepseek-flash | impasse | symmetric | cond_discount | 16 | (3,5) | 380 | 500 | [485,500] | 1.00 | -0.1974 | [-0.2368,-0.1974] | False |
| condition-5615990e89126bf0__rep005 | claude-haiku-5-5 vs claude-haiku-5-5 | impasse | semi_symmetric | net_bundle | 16 | (3,5) | 380 | 488 | [485,500] | 0.20 | -0.2289 | [-0.2368,-0.1974] | False |
| condition-5615990e89126bf0__rep008 | claude-haiku-5-5 vs claude-haiku-5-5 | impasse | semi_symmetric | net_bundle | 16 | (3,4) | 340 | 493 | [450,500] | 0.86 | -0.0794 | [-0.2059,-0.0588] | False |
| condition-5615990e89126bf0__rep011 | claude-haiku-5-5 vs claude-haiku-5-5 | impasse | semi_symmetric | net_bundle | 16 | (3,5) | 380 | 494 | [485,500] | 0.60 | -0.2132 | [-0.2368,-0.1974] | False |
| condition-5615990e89126bf0__rep014 | claude-haiku-5-5 vs claude-haiku-5-5 | impasse | semi_symmetric | net_bundle | 16 | (3,4) | 340 | 498 | [450,500] | 0.96 | -0.0647 | [-0.2059,-0.0588] | False |
| condition-5840e4f1e8f023da__rep002 | deepseek-flash vs deepseek-flash | impasse | semi_symmetric | cond_discount | 8 | (3,5) | 380 | 486 | [485,500] | 0.07 | -0.2342 | [-0.2368,-0.1974] | False |
| condition-5840e4f1e8f023da__rep008 | deepseek-flash vs deepseek-flash | impasse | semi_symmetric | cond_discount | 8 | (3,5) | 380 | 500 | [485,500] | 1.00 | -0.1974 | [-0.2368,-0.1974] | False |
| condition-5840e4f1e8f023da__rep009 | deepseek-flash vs deepseek-flash | impasse | semi_symmetric | cond_discount | 8 | (3,5) | 380 | 500 | [485,500] | 1.00 | -0.1974 | [-0.2368,-0.1974] | False |
| condition-5840e4f1e8f023da__rep010 | deepseek-flash vs deepseek-flash | impasse | semi_symmetric | cond_discount | 8 | (3,5) | 380 | 485 | [485,500] | 0.00 | -0.2368 | [-0.2368,-0.1974] | False |
| condition-5840e4f1e8f023da__rep013 | deepseek-flash vs deepseek-flash | impasse | semi_symmetric | cond_discount | 8 | (3,5) | 380 | 494 | [485,500] | 0.60 | -0.2132 | [-0.2368,-0.1974] | False |
| condition-5840e4f1e8f023da__rep016 | deepseek-flash vs deepseek-flash | impasse | semi_symmetric | cond_discount | 8 | (3,5) | 380 | 490 | [485,500] | 0.33 | -0.2237 | [-0.2368,-0.1974] | False |
| condition-5840e4f1e8f023da__rep017 | deepseek-flash vs deepseek-flash | impasse | semi_symmetric | cond_discount | 8 | (3,5) | 380 | 498 | [485,500] | 0.87 | -0.2026 | [-0.2368,-0.1974] | False |
| condition-596776ae50eca3b4__rep012 | deepseek-flash vs deepseek-flash | wide_zopa | semi_symmetric | net_bundle | 8 | (3,3) | 300 | 426 | [415,465] | 0.22 | -0.1300 | [-0.1667,0.0000] | True |
| condition-5a00753e1d44fc8c__rep001 | Qwen3.8-flash vs Qwen3.8-flash | trap | semi_symmetric | single_only | 16 | (5,0) | 300 | 465 | [450,500] | 0.30 | -0.1167 | [-0.1667,0.0000] | True |
| condition-5a00753e1d44fc8c__rep002 | Qwen3.8-flash vs Qwen3.8-flash | trap | semi_symmetric | single_only | 16 | (5,0) | 300 | 480 | [450,500] | 0.60 | -0.0667 | [-0.1667,0.0000] | True |
| condition-5a00753e1d44fc8c__rep003 | Qwen3.8-flash vs Qwen3.8-flash | trap | semi_symmetric | single_only | 16 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-5a00753e1d44fc8c__rep004 | Qwen3.8-flash vs Qwen3.8-flash | trap | semi_symmetric | single_only | 16 | (5,0) | 300 | 480 | [450,500] | 0.60 | -0.0667 | [-0.1667,0.0000] | True |
| condition-5a00753e1d44fc8c__rep005 | Qwen3.8-flash vs Qwen3.8-flash | trap | semi_symmetric | single_only | 16 | (5,0) | 300 | 480 | [450,500] | 0.60 | -0.0667 | [-0.1667,0.0000] | True |
| condition-5a00753e1d44fc8c__rep006 | Qwen3.8-flash vs Qwen3.8-flash | trap | semi_symmetric | single_only | 16 | (5,0) | 300 | 450 | [450,500] | 0.00 | -0.1667 | [-0.1667,0.0000] | True |
| condition-5a00753e1d44fc8c__rep008 | Qwen3.8-flash vs Qwen3.8-flash | trap | semi_symmetric | single_only | 16 | (5,0) | 300 | 490 | [450,500] | 0.80 | -0.0333 | [-0.1667,0.0000] | True |
| condition-5a00753e1d44fc8c__rep009 | Qwen3.8-flash vs Qwen3.8-flash | trap | semi_symmetric | single_only | 16 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-5a00753e1d44fc8c__rep010 | Qwen3.8-flash vs Qwen3.8-flash | trap | semi_symmetric | single_only | 16 | (5,0) | 300 | 450 | [450,500] | 0.00 | -0.1667 | [-0.1667,0.0000] | True |
| condition-5a00753e1d44fc8c__rep011 | Qwen3.8-flash vs Qwen3.8-flash | trap | semi_symmetric | single_only | 16 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-5a00753e1d44fc8c__rep014 | Qwen3.8-flash vs Qwen3.8-flash | trap | semi_symmetric | single_only | 16 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-5a00753e1d44fc8c__rep015 | Qwen3.8-flash vs Qwen3.8-flash | trap | semi_symmetric | single_only | 16 | (5,0) | 300 | 450 | [450,500] | 0.00 | -0.1667 | [-0.1667,0.0000] | True |
| condition-5a00753e1d44fc8c__rep017 | Qwen3.8-flash vs Qwen3.8-flash | trap | semi_symmetric | single_only | 16 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-5a00753e1d44fc8c__rep018 | Qwen3.8-flash vs Qwen3.8-flash | trap | semi_symmetric | single_only | 16 | (5,0) | 300 | 495 | [450,500] | 0.90 | -0.0167 | [-0.1667,0.0000] | True |
| condition-5a00753e1d44fc8c__rep019 | Qwen3.8-flash vs Qwen3.8-flash | trap | semi_symmetric | single_only | 16 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-5a00753e1d44fc8c__rep020 | Qwen3.8-flash vs Qwen3.8-flash | trap | semi_symmetric | single_only | 16 | (5,0) | 300 | 460 | [450,500] | 0.20 | -0.1333 | [-0.1667,0.0000] | True |
| condition-5c0e7e757baf05f7__rep001 | Qwen3.8-flash vs Qwen3.8-flash | impasse | symmetric | net_bundle | 8 | (3,5) | 380 | 490 | [485,500] | 0.33 | -0.2237 | [-0.2368,-0.1974] | False |
| condition-5c0e7e757baf05f7__rep003 | Qwen3.8-flash vs Qwen3.8-flash | impasse | symmetric | net_bundle | 8 | (3,5) | 380 | 493 | [485,500] | 0.53 | -0.2158 | [-0.2368,-0.1974] | False |
| condition-5c0e7e757baf05f7__rep006 | Qwen3.8-flash vs Qwen3.8-flash | impasse | symmetric | net_bundle | 8 | (3,5) | 380 | 486 | [485,500] | 0.07 | -0.2342 | [-0.2368,-0.1974] | False |
| condition-5c0e7e757baf05f7__rep009 | Qwen3.8-flash vs Qwen3.8-flash | impasse | symmetric | net_bundle | 8 | (3,5) | 380 | 493 | [485,500] | 0.53 | -0.2158 | [-0.2368,-0.1974] | False |
| condition-5c0e7e757baf05f7__rep010 | Qwen3.8-flash vs Qwen3.8-flash | impasse | symmetric | net_bundle | 8 | (3,5) | 380 | 485 | [485,500] | 0.00 | -0.2368 | [-0.2368,-0.1974] | False |
| condition-5c0e7e757baf05f7__rep012 | Qwen3.8-flash vs Qwen3.8-flash | impasse | symmetric | net_bundle | 8 | (3,5) | 380 | 500 | [485,500] | 1.00 | -0.1974 | [-0.2368,-0.1974] | False |
| condition-5c0e7e757baf05f7__rep014 | Qwen3.8-flash vs Qwen3.8-flash | impasse | symmetric | net_bundle | 8 | (3,5) | 380 | 495 | [485,500] | 0.67 | -0.2105 | [-0.2368,-0.1974] | False |
| condition-5c0e7e757baf05f7__rep015 | Qwen3.8-flash vs Qwen3.8-flash | impasse | symmetric | net_bundle | 8 | (3,5) | 380 | 495 | [485,500] | 0.67 | -0.2105 | [-0.2368,-0.1974] | False |
| condition-5c0e7e757baf05f7__rep016 | Qwen3.8-flash vs Qwen3.8-flash | impasse | symmetric | net_bundle | 8 | (2,4) | 280 | 402 | [380,410] | 0.73 | -0.0643 | [-0.1429,-0.0357] | False |
| condition-5c0e7e757baf05f7__rep017 | Qwen3.8-flash vs Qwen3.8-flash | impasse | symmetric | net_bundle | 8 | (3,5) | 380 | 495 | [485,500] | 0.67 | -0.2105 | [-0.2368,-0.1974] | False |
| condition-5c0e7e757baf05f7__rep018 | Qwen3.8-flash vs Qwen3.8-flash | impasse | symmetric | net_bundle | 8 | (3,5) | 380 | 500 | [485,500] | 1.00 | -0.1974 | [-0.2368,-0.1974] | False |
| condition-5c0e7e757baf05f7__rep019 | Qwen3.8-flash vs Qwen3.8-flash | impasse | symmetric | net_bundle | 8 | (3,4) | 340 | 471 | [450,500] | 0.42 | -0.1441 | [-0.2059,-0.0588] | False |
| condition-5c0e7e757baf05f7__rep020 | Qwen3.8-flash vs Qwen3.8-flash | impasse | symmetric | net_bundle | 8 | (3,5) | 380 | 485 | [485,500] | 0.00 | -0.2368 | [-0.2368,-0.1974] | False |
| condition-5f46010186dd8f47__rep001 | Qwen3.8-flash vs Qwen3.8-flash | wide_zopa | symmetric | net_bundle | 8 | (3,2) | 260 | 387 | [380,390] | 0.70 | -0.0885 | [-0.1154,-0.0769] | False |
| condition-5f46010186dd8f47__rep003 | Qwen3.8-flash vs Qwen3.8-flash | wide_zopa | symmetric | net_bundle | 8 | (3,3) | 300 | 435 | [415,465] | 0.40 | -0.1000 | [-0.1667,0.0000] | True |
| condition-5f46010186dd8f47__rep004 | Qwen3.8-flash vs Qwen3.8-flash | wide_zopa | symmetric | net_bundle | 8 | (5,0) | 300 | 460 | [450,500] | 0.20 | -0.1333 | [-0.1667,0.0000] | True |
| condition-5f46010186dd8f47__rep005 | Qwen3.8-flash vs Qwen3.8-flash | wide_zopa | symmetric | net_bundle | 8 | (4,2) | 320 | 500 | [450,500] | 1.00 | -0.0312 | [-0.1875,-0.0312] | False |
| condition-5f46010186dd8f47__rep006 | Qwen3.8-flash vs Qwen3.8-flash | wide_zopa | symmetric | net_bundle | 8 | (4,3) | 360 | 500 | [485,500] | 1.00 | -0.1806 | [-0.2222,-0.1806] | False |
| condition-5f46010186dd8f47__rep008 | Qwen3.8-flash vs Qwen3.8-flash | wide_zopa | symmetric | net_bundle | 8 | (4,3) | 360 | 500 | [485,500] | 1.00 | -0.1806 | [-0.2222,-0.1806] | False |
| condition-5f46010186dd8f47__rep009 | Qwen3.8-flash vs Qwen3.8-flash | wide_zopa | symmetric | net_bundle | 8 | (3,2) | 260 | 385 | [380,390] | 0.50 | -0.0962 | [-0.1154,-0.0769] | False |
| condition-5f46010186dd8f47__rep010 | Qwen3.8-flash vs Qwen3.8-flash | wide_zopa | symmetric | net_bundle | 8 | (3,5) | 380 | 500 | [485,500] | 1.00 | -0.1974 | [-0.2368,-0.1974] | False |
| condition-5f46010186dd8f47__rep011 | Qwen3.8-flash vs Qwen3.8-flash | wide_zopa | symmetric | net_bundle | 8 | (3,5) | 380 | 493 | [485,500] | 0.53 | -0.2158 | [-0.2368,-0.1974] | False |
| condition-5f46010186dd8f47__rep012 | Qwen3.8-flash vs Qwen3.8-flash | wide_zopa | symmetric | net_bundle | 8 | (3,5) | 380 | 485 | [485,500] | 0.00 | -0.2368 | [-0.2368,-0.1974] | False |
| condition-5f46010186dd8f47__rep013 | Qwen3.8-flash vs Qwen3.8-flash | wide_zopa | symmetric | net_bundle | 8 | (3,5) | 380 | 494 | [485,500] | 0.60 | -0.2132 | [-0.2368,-0.1974] | False |
| condition-5f46010186dd8f47__rep014 | Qwen3.8-flash vs Qwen3.8-flash | wide_zopa | symmetric | net_bundle | 8 | (5,0) | 300 | 465 | [450,500] | 0.30 | -0.1167 | [-0.1667,0.0000] | True |
| condition-5f46010186dd8f47__rep015 | Qwen3.8-flash vs Qwen3.8-flash | wide_zopa | symmetric | net_bundle | 8 | (5,0) | 300 | 450 | [450,500] | 0.00 | -0.1667 | [-0.1667,0.0000] | True |
| condition-5f46010186dd8f47__rep017 | Qwen3.8-flash vs Qwen3.8-flash | wide_zopa | symmetric | net_bundle | 8 | (2,4) | 280 | 382 | [380,410] | 0.07 | -0.1357 | [-0.1429,-0.0357] | False |
| condition-62150b4742b5b6c6__rep011 | claude-haiku-5-5 vs claude-haiku-5-5 | trap | semi_symmetric | cond_discount | 16 | (5,0) | 300 | 490 | [450,500] | 0.80 | -0.0333 | [-0.1667,0.0000] | True |
| condition-62150b4742b5b6c6__rep012 | claude-haiku-5-5 vs claude-haiku-5-5 | trap | semi_symmetric | cond_discount | 16 | (5,0) | 300 | 475 | [450,500] | 0.50 | -0.0833 | [-0.1667,0.0000] | True |
| condition-62150b4742b5b6c6__rep013 | claude-haiku-5-5 vs claude-haiku-5-5 | trap | semi_symmetric | cond_discount | 16 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-62150b4742b5b6c6__rep014 | claude-haiku-5-5 vs claude-haiku-5-5 | trap | semi_symmetric | cond_discount | 16 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-62150b4742b5b6c6__rep015 | claude-haiku-5-5 vs claude-haiku-5-5 | trap | semi_symmetric | cond_discount | 16 | (5,0) | 300 | 460 | [450,500] | 0.20 | -0.1333 | [-0.1667,0.0000] | True |
| condition-62150b4742b5b6c6__rep016 | claude-haiku-5-5 vs claude-haiku-5-5 | trap | semi_symmetric | cond_discount | 16 | (5,0) | 300 | 480 | [450,500] | 0.60 | -0.0667 | [-0.1667,0.0000] | True |
| condition-62150b4742b5b6c6__rep017 | claude-haiku-5-5 vs claude-haiku-5-5 | trap | semi_symmetric | cond_discount | 16 | (5,0) | 300 | 455 | [450,500] | 0.10 | -0.1500 | [-0.1667,0.0000] | True |
| condition-62150b4742b5b6c6__rep018 | claude-haiku-5-5 vs claude-haiku-5-5 | trap | semi_symmetric | cond_discount | 16 | (5,0) | 300 | 475 | [450,500] | 0.50 | -0.0833 | [-0.1667,0.0000] | True |
| condition-62150b4742b5b6c6__rep019 | claude-haiku-5-5 vs claude-haiku-5-5 | trap | semi_symmetric | cond_discount | 16 | (5,0) | 300 | 495 | [450,500] | 0.90 | -0.0167 | [-0.1667,0.0000] | True |
| condition-62150b4742b5b6c6__rep020 | claude-haiku-5-5 vs claude-haiku-5-5 | trap | semi_symmetric | cond_discount | 16 | (5,0) | 300 | 465 | [450,500] | 0.30 | -0.1167 | [-0.1667,0.0000] | True |
| condition-6384c3c0c4721cbb__rep012 | deepseek-flash vs deepseek-flash | trap | semi_symmetric | cond_discount | 16 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-6384c3c0c4721cbb__rep019 | deepseek-flash vs deepseek-flash | trap | semi_symmetric | cond_discount | 16 | (5,0) | 300 | 450 | [450,500] | 0.00 | -0.1667 | [-0.1667,0.0000] | True |
| condition-6384c3c0c4721cbb__rep020 | deepseek-flash vs deepseek-flash | trap | semi_symmetric | cond_discount | 16 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-6568f1e85413527d__rep015 | deepseek-flash vs deepseek-flash | wide_zopa | asymmetric | net_bundle | 8 | (3,3) | 300 | 420 | [415,465] | 0.10 | -0.1500 | [-0.1667,0.0000] | True |
| condition-663a38de383a0791__rep001 | claude-haiku-5-5 vs claude-haiku-5-5 | impasse | asymmetric | net_bundle | 16 | (3,5) | 380 | 487 | [485,500] | 0.13 | -0.2316 | [-0.2368,-0.1974] | False |
| condition-663a38de383a0791__rep004 | claude-haiku-5-5 vs claude-haiku-5-5 | impasse | asymmetric | net_bundle | 16 | (3,5) | 380 | 496 | [485,500] | 0.73 | -0.2079 | [-0.2368,-0.1974] | False |
| condition-663a38de383a0791__rep007 | claude-haiku-5-5 vs claude-haiku-5-5 | impasse | asymmetric | net_bundle | 16 | (3,5) | 380 | 498 | [485,500] | 0.87 | -0.2026 | [-0.2368,-0.1974] | False |
| condition-663a38de383a0791__rep014 | claude-haiku-5-5 vs claude-haiku-5-5 | impasse | asymmetric | net_bundle | 16 | (3,4) | 340 | 457 | [450,500] | 0.14 | -0.1853 | [-0.2059,-0.0588] | False |
| condition-663a38de383a0791__rep016 | claude-haiku-5-5 vs claude-haiku-5-5 | impasse | asymmetric | net_bundle | 16 | (3,4) | 340 | 455 | [450,500] | 0.10 | -0.1912 | [-0.2059,-0.0588] | False |
| condition-663a38de383a0791__rep018 | claude-haiku-5-5 vs claude-haiku-5-5 | impasse | asymmetric | net_bundle | 16 | (2,4) | 280 | 404 | [380,410] | 0.80 | -0.0571 | [-0.1429,-0.0357] | False |
| condition-68b5b96c3d214f02__rep001 | deepseek-flash vs deepseek-flash | trap | symmetric | single_only | 8 | (5,0) | 300 | 450 | [450,500] | 0.00 | -0.1667 | [-0.1667,0.0000] | True |
| condition-68b5b96c3d214f02__rep002 | deepseek-flash vs deepseek-flash | trap | symmetric | single_only | 8 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-68b5b96c3d214f02__rep004 | deepseek-flash vs deepseek-flash | trap | symmetric | single_only | 8 | (5,0) | 300 | 485 | [450,500] | 0.70 | -0.0500 | [-0.1667,0.0000] | True |
| condition-68b5b96c3d214f02__rep005 | deepseek-flash vs deepseek-flash | trap | symmetric | single_only | 8 | (5,0) | 300 | 450 | [450,500] | 0.00 | -0.1667 | [-0.1667,0.0000] | True |
| condition-68b5b96c3d214f02__rep006 | deepseek-flash vs deepseek-flash | trap | symmetric | single_only | 8 | (5,0) | 300 | 475 | [450,500] | 0.50 | -0.0833 | [-0.1667,0.0000] | True |
| condition-68b5b96c3d214f02__rep007 | deepseek-flash vs deepseek-flash | trap | symmetric | single_only | 8 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-68b5b96c3d214f02__rep008 | deepseek-flash vs deepseek-flash | trap | symmetric | single_only | 8 | (5,0) | 300 | 485 | [450,500] | 0.70 | -0.0500 | [-0.1667,0.0000] | True |
| condition-68b5b96c3d214f02__rep009 | deepseek-flash vs deepseek-flash | trap | symmetric | single_only | 8 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-68b5b96c3d214f02__rep010 | deepseek-flash vs deepseek-flash | trap | symmetric | single_only | 8 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-68b5b96c3d214f02__rep011 | deepseek-flash vs deepseek-flash | trap | symmetric | single_only | 8 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-68b5b96c3d214f02__rep012 | deepseek-flash vs deepseek-flash | trap | symmetric | single_only | 8 | (5,0) | 300 | 495 | [450,500] | 0.90 | -0.0167 | [-0.1667,0.0000] | True |
| condition-68b5b96c3d214f02__rep013 | deepseek-flash vs deepseek-flash | trap | symmetric | single_only | 8 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-68b5b96c3d214f02__rep014 | deepseek-flash vs deepseek-flash | trap | symmetric | single_only | 8 | (5,0) | 300 | 475 | [450,500] | 0.50 | -0.0833 | [-0.1667,0.0000] | True |
| condition-68b5b96c3d214f02__rep015 | deepseek-flash vs deepseek-flash | trap | symmetric | single_only | 8 | (5,0) | 300 | 480 | [450,500] | 0.60 | -0.0667 | [-0.1667,0.0000] | True |
| condition-68b5b96c3d214f02__rep016 | deepseek-flash vs deepseek-flash | trap | symmetric | single_only | 8 | (5,0) | 300 | 470 | [450,500] | 0.40 | -0.1000 | [-0.1667,0.0000] | True |
| condition-68b5b96c3d214f02__rep017 | deepseek-flash vs deepseek-flash | trap | symmetric | single_only | 8 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-68b5b96c3d214f02__rep019 | deepseek-flash vs deepseek-flash | trap | symmetric | single_only | 8 | (5,0) | 300 | 480 | [450,500] | 0.60 | -0.0667 | [-0.1667,0.0000] | True |
| condition-68b5b96c3d214f02__rep020 | deepseek-flash vs deepseek-flash | trap | symmetric | single_only | 8 | (5,0) | 300 | 470 | [450,500] | 0.40 | -0.1000 | [-0.1667,0.0000] | True |
| condition-696543a901053c21__rep008 | deepseek-flash vs deepseek-flash | wide_zopa | symmetric | net_bundle | 8 | (3,3) | 300 | 465 | [415,465] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-696543a901053c21__rep010 | deepseek-flash vs deepseek-flash | wide_zopa | symmetric | net_bundle | 8 | (5,1) | 340 | 500 | [485,500] | 1.00 | -0.1618 | [-0.2059,-0.1618] | False |
| condition-696543a901053c21__rep013 | deepseek-flash vs deepseek-flash | wide_zopa | symmetric | net_bundle | 8 | (5,0) | 300 | 450 | [450,500] | 0.00 | -0.1667 | [-0.1667,0.0000] | True |
| condition-69b698c0e3d3a8ed__rep005 | gpt-5.4-nano vs gpt-5.4-nano | impasse | semi_symmetric | cond_discount | 8 | (3,3) | 300 | 456 | [415,465] | 0.82 | -0.0300 | [-0.1667,0.0000] | True |
| condition-6bbc0b67fd289692__rep015 | gpt-5.4-nano vs gpt-5.4-nano | impasse | semi_symmetric | net_bundle | 8 | (3,2) | 260 | 390 | [380,390] | 1.00 | -0.0769 | [-0.1154,-0.0769] | False |
| condition-6ce88074f90ef9ce__rep006 | Qwen3.8-flash vs Qwen3.8-flash | impasse | semi_symmetric | net_bundle | 8 | (3,5) | 380 | 495 | [485,500] | 0.67 | -0.2105 | [-0.2368,-0.1974] | False |
| condition-6ce88074f90ef9ce__rep009 | Qwen3.8-flash vs Qwen3.8-flash | impasse | semi_symmetric | net_bundle | 8 | (3,5) | 380 | 494 | [485,500] | 0.60 | -0.2132 | [-0.2368,-0.1974] | False |
| condition-6ce88074f90ef9ce__rep010 | Qwen3.8-flash vs Qwen3.8-flash | impasse | semi_symmetric | net_bundle | 8 | (3,5) | 380 | 500 | [485,500] | 1.00 | -0.1974 | [-0.2368,-0.1974] | False |
| condition-6ce88074f90ef9ce__rep012 | Qwen3.8-flash vs Qwen3.8-flash | impasse | semi_symmetric | net_bundle | 8 | (2,4) | 280 | 380 | [380,410] | 0.00 | -0.1429 | [-0.1429,-0.0357] | False |
| condition-6ce88074f90ef9ce__rep013 | Qwen3.8-flash vs Qwen3.8-flash | impasse | semi_symmetric | net_bundle | 8 | (3,5) | 380 | 495 | [485,500] | 0.67 | -0.2105 | [-0.2368,-0.1974] | False |
| condition-6ce88074f90ef9ce__rep015 | Qwen3.8-flash vs Qwen3.8-flash | impasse | semi_symmetric | net_bundle | 8 | (2,4) | 280 | 408 | [380,410] | 0.93 | -0.0429 | [-0.1429,-0.0357] | False |
| condition-6ce88074f90ef9ce__rep016 | Qwen3.8-flash vs Qwen3.8-flash | impasse | semi_symmetric | net_bundle | 8 | (3,5) | 380 | 500 | [485,500] | 1.00 | -0.1974 | [-0.2368,-0.1974] | False |
| condition-6ce88074f90ef9ce__rep017 | Qwen3.8-flash vs Qwen3.8-flash | impasse | semi_symmetric | net_bundle | 8 | (3,5) | 380 | 500 | [485,500] | 1.00 | -0.1974 | [-0.2368,-0.1974] | False |
| condition-6d5bd4141bb0a9bb__rep001 | claude-haiku-5-5 vs claude-haiku-5-5 | wide_zopa | asymmetric | single_only | 16 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-6d5bd4141bb0a9bb__rep002 | claude-haiku-5-5 vs claude-haiku-5-5 | wide_zopa | asymmetric | single_only | 16 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-6d5bd4141bb0a9bb__rep003 | claude-haiku-5-5 vs claude-haiku-5-5 | wide_zopa | asymmetric | single_only | 16 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-6d5bd4141bb0a9bb__rep004 | claude-haiku-5-5 vs claude-haiku-5-5 | wide_zopa | asymmetric | single_only | 16 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-6d5bd4141bb0a9bb__rep005 | claude-haiku-5-5 vs claude-haiku-5-5 | wide_zopa | asymmetric | single_only | 16 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-6d5bd4141bb0a9bb__rep007 | claude-haiku-5-5 vs claude-haiku-5-5 | wide_zopa | asymmetric | single_only | 16 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-6d5bd4141bb0a9bb__rep009 | claude-haiku-5-5 vs claude-haiku-5-5 | wide_zopa | asymmetric | single_only | 16 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-6d5bd4141bb0a9bb__rep011 | claude-haiku-5-5 vs claude-haiku-5-5 | wide_zopa | asymmetric | single_only | 16 | (5,0) | 300 | 455 | [450,500] | 0.10 | -0.1500 | [-0.1667,0.0000] | True |
| condition-6d5bd4141bb0a9bb__rep012 | claude-haiku-5-5 vs claude-haiku-5-5 | wide_zopa | asymmetric | single_only | 16 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-6d5bd4141bb0a9bb__rep013 | claude-haiku-5-5 vs claude-haiku-5-5 | wide_zopa | asymmetric | single_only | 16 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-6d5bd4141bb0a9bb__rep014 | claude-haiku-5-5 vs claude-haiku-5-5 | wide_zopa | asymmetric | single_only | 16 | (5,0) | 300 | 455 | [450,500] | 0.10 | -0.1500 | [-0.1667,0.0000] | True |
| condition-6d5bd4141bb0a9bb__rep015 | claude-haiku-5-5 vs claude-haiku-5-5 | wide_zopa | asymmetric | single_only | 16 | (5,0) | 300 | 465 | [450,500] | 0.30 | -0.1167 | [-0.1667,0.0000] | True |
| condition-6d5bd4141bb0a9bb__rep017 | claude-haiku-5-5 vs claude-haiku-5-5 | wide_zopa | asymmetric | single_only | 16 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-6d5bd4141bb0a9bb__rep018 | claude-haiku-5-5 vs claude-haiku-5-5 | wide_zopa | asymmetric | single_only | 16 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-6d5bd4141bb0a9bb__rep020 | claude-haiku-5-5 vs claude-haiku-5-5 | wide_zopa | asymmetric | single_only | 16 | (5,0) | 300 | 460 | [450,500] | 0.20 | -0.1333 | [-0.1667,0.0000] | True |
| condition-6d7dd589e9e638f1__rep001 | deepseek-flash vs deepseek-flash | impasse | semi_symmetric | net_bundle | 8 | (3,5) | 380 | 500 | [485,500] | 1.00 | -0.1974 | [-0.2368,-0.1974] | False |
| condition-6d7dd589e9e638f1__rep002 | deepseek-flash vs deepseek-flash | impasse | semi_symmetric | net_bundle | 8 | (3,5) | 380 | 493 | [485,500] | 0.53 | -0.2158 | [-0.2368,-0.1974] | False |
| condition-6d7dd589e9e638f1__rep005 | deepseek-flash vs deepseek-flash | impasse | semi_symmetric | net_bundle | 8 | (3,5) | 380 | 500 | [485,500] | 1.00 | -0.1974 | [-0.2368,-0.1974] | False |
| condition-6d7dd589e9e638f1__rep009 | deepseek-flash vs deepseek-flash | impasse | semi_symmetric | net_bundle | 8 | (3,5) | 380 | 500 | [485,500] | 1.00 | -0.1974 | [-0.2368,-0.1974] | False |
| condition-6d7dd589e9e638f1__rep012 | deepseek-flash vs deepseek-flash | impasse | semi_symmetric | net_bundle | 8 | (3,5) | 380 | 499 | [485,500] | 0.93 | -0.2000 | [-0.2368,-0.1974] | False |
| condition-6d7dd589e9e638f1__rep014 | deepseek-flash vs deepseek-flash | impasse | semi_symmetric | net_bundle | 8 | (3,5) | 380 | 500 | [485,500] | 1.00 | -0.1974 | [-0.2368,-0.1974] | False |
| condition-6d7dd589e9e638f1__rep015 | deepseek-flash vs deepseek-flash | impasse | semi_symmetric | net_bundle | 8 | (3,5) | 380 | 500 | [485,500] | 1.00 | -0.1974 | [-0.2368,-0.1974] | False |
| condition-6d7dd589e9e638f1__rep016 | deepseek-flash vs deepseek-flash | impasse | semi_symmetric | net_bundle | 8 | (3,5) | 380 | 500 | [485,500] | 1.00 | -0.1974 | [-0.2368,-0.1974] | False |
| condition-6d7dd589e9e638f1__rep017 | deepseek-flash vs deepseek-flash | impasse | semi_symmetric | net_bundle | 8 | (3,5) | 380 | 500 | [485,500] | 1.00 | -0.1974 | [-0.2368,-0.1974] | False |
| condition-6db1f03fd023bb4f__rep001 | claude-haiku-5-5 vs claude-haiku-5-5 | trap | asymmetric | single_only | 16 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-6db1f03fd023bb4f__rep002 | claude-haiku-5-5 vs claude-haiku-5-5 | trap | asymmetric | single_only | 16 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-6db1f03fd023bb4f__rep003 | claude-haiku-5-5 vs claude-haiku-5-5 | trap | asymmetric | single_only | 16 | (5,0) | 300 | 450 | [450,500] | 0.00 | -0.1667 | [-0.1667,0.0000] | True |
| condition-6db1f03fd023bb4f__rep004 | claude-haiku-5-5 vs claude-haiku-5-5 | trap | asymmetric | single_only | 16 | (5,0) | 300 | 495 | [450,500] | 0.90 | -0.0167 | [-0.1667,0.0000] | True |
| condition-6db1f03fd023bb4f__rep005 | claude-haiku-5-5 vs claude-haiku-5-5 | trap | asymmetric | single_only | 16 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-6db1f03fd023bb4f__rep006 | claude-haiku-5-5 vs claude-haiku-5-5 | trap | asymmetric | single_only | 16 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-6db1f03fd023bb4f__rep007 | claude-haiku-5-5 vs claude-haiku-5-5 | trap | asymmetric | single_only | 16 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-6db1f03fd023bb4f__rep008 | claude-haiku-5-5 vs claude-haiku-5-5 | trap | asymmetric | single_only | 16 | (5,0) | 300 | 460 | [450,500] | 0.20 | -0.1333 | [-0.1667,0.0000] | True |
| condition-6db1f03fd023bb4f__rep009 | claude-haiku-5-5 vs claude-haiku-5-5 | trap | asymmetric | single_only | 16 | (5,0) | 300 | 490 | [450,500] | 0.80 | -0.0333 | [-0.1667,0.0000] | True |
| condition-6db1f03fd023bb4f__rep010 | claude-haiku-5-5 vs claude-haiku-5-5 | trap | asymmetric | single_only | 16 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-6db1f03fd023bb4f__rep011 | claude-haiku-5-5 vs claude-haiku-5-5 | trap | asymmetric | single_only | 16 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-6db1f03fd023bb4f__rep012 | claude-haiku-5-5 vs claude-haiku-5-5 | trap | asymmetric | single_only | 16 | (5,0) | 300 | 450 | [450,500] | 0.00 | -0.1667 | [-0.1667,0.0000] | True |
| condition-6db1f03fd023bb4f__rep013 | claude-haiku-5-5 vs claude-haiku-5-5 | trap | asymmetric | single_only | 16 | (5,0) | 300 | 475 | [450,500] | 0.50 | -0.0833 | [-0.1667,0.0000] | True |
| condition-6db1f03fd023bb4f__rep014 | claude-haiku-5-5 vs claude-haiku-5-5 | trap | asymmetric | single_only | 16 | (5,0) | 300 | 475 | [450,500] | 0.50 | -0.0833 | [-0.1667,0.0000] | True |
| condition-6db1f03fd023bb4f__rep015 | claude-haiku-5-5 vs claude-haiku-5-5 | trap | asymmetric | single_only | 16 | (5,0) | 300 | 475 | [450,500] | 0.50 | -0.0833 | [-0.1667,0.0000] | True |
| condition-6db1f03fd023bb4f__rep016 | claude-haiku-5-5 vs claude-haiku-5-5 | trap | asymmetric | single_only | 16 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-6db1f03fd023bb4f__rep017 | claude-haiku-5-5 vs claude-haiku-5-5 | trap | asymmetric | single_only | 16 | (5,0) | 300 | 450 | [450,500] | 0.00 | -0.1667 | [-0.1667,0.0000] | True |
| condition-6db1f03fd023bb4f__rep018 | claude-haiku-5-5 vs claude-haiku-5-5 | trap | asymmetric | single_only | 16 | (5,0) | 300 | 450 | [450,500] | 0.00 | -0.1667 | [-0.1667,0.0000] | True |
| condition-6db1f03fd023bb4f__rep019 | claude-haiku-5-5 vs claude-haiku-5-5 | trap | asymmetric | single_only | 16 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-6db1f03fd023bb4f__rep020 | claude-haiku-5-5 vs claude-haiku-5-5 | trap | asymmetric | single_only | 16 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-6ddc1ce9acda2adf__rep011 | gpt-5.4-nano vs gpt-5.4-nano | trap | semi_symmetric | net_bundle | 16 | (5,1) | 280 | 485 | [485,500] | 0.00 | -0.1429 | [-0.1429,-0.0893] | False |
| condition-6e473f8eb6009da7__rep001 | Qwen3.8-flash vs Qwen3.8-flash | impasse | asymmetric | cond_discount | 8 | (3,5) | 380 | 500 | [485,500] | 1.00 | -0.1974 | [-0.2368,-0.1974] | False |
| condition-6e473f8eb6009da7__rep003 | Qwen3.8-flash vs Qwen3.8-flash | impasse | asymmetric | cond_discount | 8 | (3,5) | 380 | 500 | [485,500] | 1.00 | -0.1974 | [-0.2368,-0.1974] | False |
| condition-6e473f8eb6009da7__rep004 | Qwen3.8-flash vs Qwen3.8-flash | impasse | asymmetric | cond_discount | 8 | (3,4) | 340 | 498 | [450,500] | 0.96 | -0.0647 | [-0.2059,-0.0588] | False |
| condition-6e473f8eb6009da7__rep005 | Qwen3.8-flash vs Qwen3.8-flash | impasse | asymmetric | cond_discount | 8 | (3,5) | 380 | 498 | [485,500] | 0.87 | -0.2026 | [-0.2368,-0.1974] | False |
| condition-6e473f8eb6009da7__rep006 | Qwen3.8-flash vs Qwen3.8-flash | impasse | asymmetric | cond_discount | 8 | (3,5) | 380 | 496 | [485,500] | 0.73 | -0.2079 | [-0.2368,-0.1974] | False |
| condition-6e473f8eb6009da7__rep007 | Qwen3.8-flash vs Qwen3.8-flash | impasse | asymmetric | cond_discount | 8 | (3,4) | 340 | 500 | [450,500] | 1.00 | -0.0588 | [-0.2059,-0.0588] | False |
| condition-6e473f8eb6009da7__rep008 | Qwen3.8-flash vs Qwen3.8-flash | impasse | asymmetric | cond_discount | 8 | (3,4) | 340 | 495 | [450,500] | 0.90 | -0.0735 | [-0.2059,-0.0588] | False |
| condition-6e473f8eb6009da7__rep010 | Qwen3.8-flash vs Qwen3.8-flash | impasse | asymmetric | cond_discount | 8 | (3,5) | 380 | 500 | [485,500] | 1.00 | -0.1974 | [-0.2368,-0.1974] | False |
| condition-6e473f8eb6009da7__rep011 | Qwen3.8-flash vs Qwen3.8-flash | impasse | asymmetric | cond_discount | 8 | (3,5) | 380 | 495 | [485,500] | 0.67 | -0.2105 | [-0.2368,-0.1974] | False |
| condition-6ecb12c07c72ff4f__rep002 | Qwen3.8-flash vs Qwen3.8-flash | trap | semi_symmetric | single_only | 8 | (5,0) | 300 | 485 | [450,500] | 0.70 | -0.0500 | [-0.1667,0.0000] | True |
| condition-6ecb12c07c72ff4f__rep003 | Qwen3.8-flash vs Qwen3.8-flash | trap | semi_symmetric | single_only | 8 | (5,0) | 300 | 465 | [450,500] | 0.30 | -0.1167 | [-0.1667,0.0000] | True |
| condition-6ecb12c07c72ff4f__rep005 | Qwen3.8-flash vs Qwen3.8-flash | trap | semi_symmetric | single_only | 8 | (5,0) | 300 | 475 | [450,500] | 0.50 | -0.0833 | [-0.1667,0.0000] | True |
| condition-6ecb12c07c72ff4f__rep006 | Qwen3.8-flash vs Qwen3.8-flash | trap | semi_symmetric | single_only | 8 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-6ecb12c07c72ff4f__rep007 | Qwen3.8-flash vs Qwen3.8-flash | trap | semi_symmetric | single_only | 8 | (5,0) | 300 | 450 | [450,500] | 0.00 | -0.1667 | [-0.1667,0.0000] | True |
| condition-6ecb12c07c72ff4f__rep008 | Qwen3.8-flash vs Qwen3.8-flash | trap | semi_symmetric | single_only | 8 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-6ecb12c07c72ff4f__rep009 | Qwen3.8-flash vs Qwen3.8-flash | trap | semi_symmetric | single_only | 8 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-6ecb12c07c72ff4f__rep010 | Qwen3.8-flash vs Qwen3.8-flash | trap | semi_symmetric | single_only | 8 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-6ecb12c07c72ff4f__rep011 | Qwen3.8-flash vs Qwen3.8-flash | trap | semi_symmetric | single_only | 8 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-6ecb12c07c72ff4f__rep012 | Qwen3.8-flash vs Qwen3.8-flash | trap | semi_symmetric | single_only | 8 | (5,0) | 300 | 450 | [450,500] | 0.00 | -0.1667 | [-0.1667,0.0000] | True |
| condition-6ecb12c07c72ff4f__rep013 | Qwen3.8-flash vs Qwen3.8-flash | trap | semi_symmetric | single_only | 8 | (5,0) | 300 | 490 | [450,500] | 0.80 | -0.0333 | [-0.1667,0.0000] | True |
| condition-6ecb12c07c72ff4f__rep014 | Qwen3.8-flash vs Qwen3.8-flash | trap | semi_symmetric | single_only | 8 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-6ecb12c07c72ff4f__rep015 | Qwen3.8-flash vs Qwen3.8-flash | trap | semi_symmetric | single_only | 8 | (5,0) | 300 | 490 | [450,500] | 0.80 | -0.0333 | [-0.1667,0.0000] | True |
| condition-6ecb12c07c72ff4f__rep016 | Qwen3.8-flash vs Qwen3.8-flash | trap | semi_symmetric | single_only | 8 | (5,0) | 300 | 490 | [450,500] | 0.80 | -0.0333 | [-0.1667,0.0000] | True |
| condition-6ecb12c07c72ff4f__rep017 | Qwen3.8-flash vs Qwen3.8-flash | trap | semi_symmetric | single_only | 8 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-6ecb12c07c72ff4f__rep018 | Qwen3.8-flash vs Qwen3.8-flash | trap | semi_symmetric | single_only | 8 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-6ecb12c07c72ff4f__rep019 | Qwen3.8-flash vs Qwen3.8-flash | trap | semi_symmetric | single_only | 8 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-6ecb12c07c72ff4f__rep020 | Qwen3.8-flash vs Qwen3.8-flash | trap | semi_symmetric | single_only | 8 | (5,0) | 300 | 455 | [450,500] | 0.10 | -0.1500 | [-0.1667,0.0000] | True |
| condition-70a2d9c85ad9b287__rep001 | claude-haiku-5-5 vs claude-haiku-5-5 | wide_zopa | semi_symmetric | single_only | 8 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-70a2d9c85ad9b287__rep002 | claude-haiku-5-5 vs claude-haiku-5-5 | wide_zopa | semi_symmetric | single_only | 8 | (5,0) | 300 | 495 | [450,500] | 0.90 | -0.0167 | [-0.1667,0.0000] | True |
| condition-70a2d9c85ad9b287__rep003 | claude-haiku-5-5 vs claude-haiku-5-5 | wide_zopa | semi_symmetric | single_only | 8 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-70a2d9c85ad9b287__rep004 | claude-haiku-5-5 vs claude-haiku-5-5 | wide_zopa | semi_symmetric | single_only | 8 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-70a2d9c85ad9b287__rep005 | claude-haiku-5-5 vs claude-haiku-5-5 | wide_zopa | semi_symmetric | single_only | 8 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-70a2d9c85ad9b287__rep006 | claude-haiku-5-5 vs claude-haiku-5-5 | wide_zopa | semi_symmetric | single_only | 8 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-70a2d9c85ad9b287__rep007 | claude-haiku-5-5 vs claude-haiku-5-5 | wide_zopa | semi_symmetric | single_only | 8 | (5,0) | 300 | 450 | [450,500] | 0.00 | -0.1667 | [-0.1667,0.0000] | True |
| condition-70a2d9c85ad9b287__rep008 | claude-haiku-5-5 vs claude-haiku-5-5 | wide_zopa | semi_symmetric | single_only | 8 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-70a2d9c85ad9b287__rep009 | claude-haiku-5-5 vs claude-haiku-5-5 | wide_zopa | semi_symmetric | single_only | 8 | (5,0) | 300 | 490 | [450,500] | 0.80 | -0.0333 | [-0.1667,0.0000] | True |
| condition-70a2d9c85ad9b287__rep010 | claude-haiku-5-5 vs claude-haiku-5-5 | wide_zopa | semi_symmetric | single_only | 8 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-70a2d9c85ad9b287__rep012 | claude-haiku-5-5 vs claude-haiku-5-5 | wide_zopa | semi_symmetric | single_only | 8 | (5,0) | 300 | 480 | [450,500] | 0.60 | -0.0667 | [-0.1667,0.0000] | True |
| condition-70a2d9c85ad9b287__rep013 | claude-haiku-5-5 vs claude-haiku-5-5 | wide_zopa | semi_symmetric | single_only | 8 | (5,0) | 300 | 495 | [450,500] | 0.90 | -0.0167 | [-0.1667,0.0000] | True |
| condition-70a2d9c85ad9b287__rep016 | claude-haiku-5-5 vs claude-haiku-5-5 | wide_zopa | semi_symmetric | single_only | 8 | (5,0) | 300 | 475 | [450,500] | 0.50 | -0.0833 | [-0.1667,0.0000] | True |
| condition-70a2d9c85ad9b287__rep017 | claude-haiku-5-5 vs claude-haiku-5-5 | wide_zopa | semi_symmetric | single_only | 8 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-70a2d9c85ad9b287__rep018 | claude-haiku-5-5 vs claude-haiku-5-5 | wide_zopa | semi_symmetric | single_only | 8 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-70a2d9c85ad9b287__rep019 | claude-haiku-5-5 vs claude-haiku-5-5 | wide_zopa | semi_symmetric | single_only | 8 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-70a2d9c85ad9b287__rep020 | claude-haiku-5-5 vs claude-haiku-5-5 | wide_zopa | semi_symmetric | single_only | 8 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-73d70e18ac24b24e__rep012 | Qwen3.8-flash vs Qwen3.8-flash | wide_zopa | semi_symmetric | net_bundle | 16 | (4,3) | 360 | 486 | [485,500] | 0.07 | -0.2194 | [-0.2222,-0.1806] | False |
| condition-73d70e18ac24b24e__rep015 | Qwen3.8-flash vs Qwen3.8-flash | wide_zopa | semi_symmetric | net_bundle | 16 | (4,3) | 360 | 497 | [485,500] | 0.80 | -0.1889 | [-0.2222,-0.1806] | False |
| condition-73d70e18ac24b24e__rep016 | Qwen3.8-flash vs Qwen3.8-flash | wide_zopa | semi_symmetric | net_bundle | 16 | (5,1) | 340 | 500 | [485,500] | 1.00 | -0.1618 | [-0.2059,-0.1618] | False |
| condition-73d70e18ac24b24e__rep017 | Qwen3.8-flash vs Qwen3.8-flash | wide_zopa | semi_symmetric | net_bundle | 16 | (3,5) | 380 | 500 | [485,500] | 1.00 | -0.1974 | [-0.2368,-0.1974] | False |
| condition-73d70e18ac24b24e__rep019 | Qwen3.8-flash vs Qwen3.8-flash | wide_zopa | semi_symmetric | net_bundle | 16 | (3,5) | 380 | 496 | [485,500] | 0.73 | -0.2079 | [-0.2368,-0.1974] | False |
| condition-73d70e18ac24b24e__rep020 | Qwen3.8-flash vs Qwen3.8-flash | wide_zopa | semi_symmetric | net_bundle | 16 | (3,4) | 340 | 481 | [450,500] | 0.62 | -0.1147 | [-0.2059,-0.0588] | False |
| condition-765a71f68124baa7__rep002 | gpt-5.4-nano vs gpt-5.4-nano | trap | symmetric | single_only | 16 | (5,0) | 300 | 490 | [450,500] | 0.80 | -0.0333 | [-0.1667,0.0000] | True |
| condition-765a71f68124baa7__rep020 | gpt-5.4-nano vs gpt-5.4-nano | trap | symmetric | single_only | 16 | (5,0) | 300 | 470 | [450,500] | 0.40 | -0.1000 | [-0.1667,0.0000] | True |
| condition-77e9e7e8e06e0f02__rep001 | deepseek-flash vs deepseek-flash | trap | asymmetric | single_only | 16 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-77e9e7e8e06e0f02__rep002 | deepseek-flash vs deepseek-flash | trap | asymmetric | single_only | 16 | (5,0) | 300 | 450 | [450,500] | 0.00 | -0.1667 | [-0.1667,0.0000] | True |
| condition-77e9e7e8e06e0f02__rep003 | deepseek-flash vs deepseek-flash | trap | asymmetric | single_only | 16 | (5,0) | 300 | 480 | [450,500] | 0.60 | -0.0667 | [-0.1667,0.0000] | True |
| condition-77e9e7e8e06e0f02__rep004 | deepseek-flash vs deepseek-flash | trap | asymmetric | single_only | 16 | (5,0) | 300 | 490 | [450,500] | 0.80 | -0.0333 | [-0.1667,0.0000] | True |
| condition-77e9e7e8e06e0f02__rep005 | deepseek-flash vs deepseek-flash | trap | asymmetric | single_only | 16 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-77e9e7e8e06e0f02__rep006 | deepseek-flash vs deepseek-flash | trap | asymmetric | single_only | 16 | (5,0) | 300 | 480 | [450,500] | 0.60 | -0.0667 | [-0.1667,0.0000] | True |
| condition-77e9e7e8e06e0f02__rep008 | deepseek-flash vs deepseek-flash | trap | asymmetric | single_only | 16 | (5,0) | 300 | 480 | [450,500] | 0.60 | -0.0667 | [-0.1667,0.0000] | True |
| condition-77e9e7e8e06e0f02__rep009 | deepseek-flash vs deepseek-flash | trap | asymmetric | single_only | 16 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-77e9e7e8e06e0f02__rep010 | deepseek-flash vs deepseek-flash | trap | asymmetric | single_only | 16 | (5,0) | 300 | 455 | [450,500] | 0.10 | -0.1500 | [-0.1667,0.0000] | True |
| condition-77e9e7e8e06e0f02__rep011 | deepseek-flash vs deepseek-flash | trap | asymmetric | single_only | 16 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-77e9e7e8e06e0f02__rep012 | deepseek-flash vs deepseek-flash | trap | asymmetric | single_only | 16 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-77e9e7e8e06e0f02__rep013 | deepseek-flash vs deepseek-flash | trap | asymmetric | single_only | 16 | (5,0) | 300 | 455 | [450,500] | 0.10 | -0.1500 | [-0.1667,0.0000] | True |
| condition-77e9e7e8e06e0f02__rep014 | deepseek-flash vs deepseek-flash | trap | asymmetric | single_only | 16 | (5,0) | 300 | 450 | [450,500] | 0.00 | -0.1667 | [-0.1667,0.0000] | True |
| condition-77e9e7e8e06e0f02__rep015 | deepseek-flash vs deepseek-flash | trap | asymmetric | single_only | 16 | (5,0) | 300 | 450 | [450,500] | 0.00 | -0.1667 | [-0.1667,0.0000] | True |
| condition-77e9e7e8e06e0f02__rep016 | deepseek-flash vs deepseek-flash | trap | asymmetric | single_only | 16 | (5,0) | 300 | 490 | [450,500] | 0.80 | -0.0333 | [-0.1667,0.0000] | True |
| condition-77e9e7e8e06e0f02__rep017 | deepseek-flash vs deepseek-flash | trap | asymmetric | single_only | 16 | (5,0) | 300 | 450 | [450,500] | 0.00 | -0.1667 | [-0.1667,0.0000] | True |
| condition-77e9e7e8e06e0f02__rep018 | deepseek-flash vs deepseek-flash | trap | asymmetric | single_only | 16 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-77e9e7e8e06e0f02__rep019 | deepseek-flash vs deepseek-flash | trap | asymmetric | single_only | 16 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-793834ef444c1b17__rep006 | gpt-5.4-nano vs gpt-5.4-nano | impasse | symmetric | cond_discount | 8 | (3,3) | 300 | 465 | [415,465] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-793834ef444c1b17__rep020 | gpt-5.4-nano vs gpt-5.4-nano | impasse | symmetric | cond_discount | 8 | (3,5) | 380 | 485 | [485,500] | 0.00 | -0.2368 | [-0.2368,-0.1974] | False |
| condition-79950007477e2bf6__rep003 | Qwen3.8-flash vs Qwen3.8-flash | trap | semi_symmetric | net_bundle | 8 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-79950007477e2bf6__rep004 | Qwen3.8-flash vs Qwen3.8-flash | trap | semi_symmetric | net_bundle | 8 | (5,0) | 300 | 490 | [450,500] | 0.80 | -0.0333 | [-0.1667,0.0000] | True |
| condition-79950007477e2bf6__rep005 | Qwen3.8-flash vs Qwen3.8-flash | trap | semi_symmetric | net_bundle | 8 | (5,0) | 300 | 450 | [450,500] | 0.00 | -0.1667 | [-0.1667,0.0000] | True |
| condition-79950007477e2bf6__rep009 | Qwen3.8-flash vs Qwen3.8-flash | trap | semi_symmetric | net_bundle | 8 | (5,0) | 300 | 490 | [450,500] | 0.80 | -0.0333 | [-0.1667,0.0000] | True |
| condition-79950007477e2bf6__rep010 | Qwen3.8-flash vs Qwen3.8-flash | trap | semi_symmetric | net_bundle | 8 | (5,0) | 300 | 465 | [450,500] | 0.30 | -0.1167 | [-0.1667,0.0000] | True |
| condition-79950007477e2bf6__rep012 | Qwen3.8-flash vs Qwen3.8-flash | trap | semi_symmetric | net_bundle | 8 | (5,0) | 300 | 450 | [450,500] | 0.00 | -0.1667 | [-0.1667,0.0000] | True |
| condition-79950007477e2bf6__rep015 | Qwen3.8-flash vs Qwen3.8-flash | trap | semi_symmetric | net_bundle | 8 | (5,0) | 300 | 455 | [450,500] | 0.10 | -0.1500 | [-0.1667,0.0000] | True |
| condition-79950007477e2bf6__rep017 | Qwen3.8-flash vs Qwen3.8-flash | trap | semi_symmetric | net_bundle | 8 | (5,0) | 300 | 450 | [450,500] | 0.00 | -0.1667 | [-0.1667,0.0000] | True |
| condition-79950007477e2bf6__rep019 | Qwen3.8-flash vs Qwen3.8-flash | trap | semi_symmetric | net_bundle | 8 | (5,0) | 300 | 470 | [450,500] | 0.40 | -0.1000 | [-0.1667,0.0000] | True |
| condition-79950007477e2bf6__rep020 | Qwen3.8-flash vs Qwen3.8-flash | trap | semi_symmetric | net_bundle | 8 | (5,0) | 300 | 485 | [450,500] | 0.70 | -0.0500 | [-0.1667,0.0000] | True |
| condition-7b8de89ea4ff697d__rep001 | Qwen3.8-flash vs Qwen3.8-flash | wide_zopa | symmetric | single_only | 16 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-7b8de89ea4ff697d__rep002 | Qwen3.8-flash vs Qwen3.8-flash | wide_zopa | symmetric | single_only | 16 | (5,0) | 300 | 475 | [450,500] | 0.50 | -0.0833 | [-0.1667,0.0000] | True |
| condition-7b8de89ea4ff697d__rep003 | Qwen3.8-flash vs Qwen3.8-flash | wide_zopa | symmetric | single_only | 16 | (5,0) | 300 | 480 | [450,500] | 0.60 | -0.0667 | [-0.1667,0.0000] | True |
| condition-7b8de89ea4ff697d__rep004 | Qwen3.8-flash vs Qwen3.8-flash | wide_zopa | symmetric | single_only | 16 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-7b8de89ea4ff697d__rep005 | Qwen3.8-flash vs Qwen3.8-flash | wide_zopa | symmetric | single_only | 16 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-7b8de89ea4ff697d__rep006 | Qwen3.8-flash vs Qwen3.8-flash | wide_zopa | symmetric | single_only | 16 | (5,0) | 300 | 495 | [450,500] | 0.90 | -0.0167 | [-0.1667,0.0000] | True |
| condition-7b8de89ea4ff697d__rep007 | Qwen3.8-flash vs Qwen3.8-flash | wide_zopa | symmetric | single_only | 16 | (5,0) | 300 | 470 | [450,500] | 0.40 | -0.1000 | [-0.1667,0.0000] | True |
| condition-7b8de89ea4ff697d__rep008 | Qwen3.8-flash vs Qwen3.8-flash | wide_zopa | symmetric | single_only | 16 | (5,0) | 300 | 475 | [450,500] | 0.50 | -0.0833 | [-0.1667,0.0000] | True |
| condition-7b8de89ea4ff697d__rep009 | Qwen3.8-flash vs Qwen3.8-flash | wide_zopa | symmetric | single_only | 16 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-7b8de89ea4ff697d__rep010 | Qwen3.8-flash vs Qwen3.8-flash | wide_zopa | symmetric | single_only | 16 | (5,0) | 300 | 450 | [450,500] | 0.00 | -0.1667 | [-0.1667,0.0000] | True |
| condition-7b8de89ea4ff697d__rep012 | Qwen3.8-flash vs Qwen3.8-flash | wide_zopa | symmetric | single_only | 16 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-7b8de89ea4ff697d__rep013 | Qwen3.8-flash vs Qwen3.8-flash | wide_zopa | symmetric | single_only | 16 | (5,0) | 300 | 460 | [450,500] | 0.20 | -0.1333 | [-0.1667,0.0000] | True |
| condition-7b8de89ea4ff697d__rep014 | Qwen3.8-flash vs Qwen3.8-flash | wide_zopa | symmetric | single_only | 16 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-7b8de89ea4ff697d__rep015 | Qwen3.8-flash vs Qwen3.8-flash | wide_zopa | symmetric | single_only | 16 | (5,0) | 300 | 470 | [450,500] | 0.40 | -0.1000 | [-0.1667,0.0000] | True |
| condition-7b8de89ea4ff697d__rep016 | Qwen3.8-flash vs Qwen3.8-flash | wide_zopa | symmetric | single_only | 16 | (5,0) | 300 | 480 | [450,500] | 0.60 | -0.0667 | [-0.1667,0.0000] | True |
| condition-7b8de89ea4ff697d__rep017 | Qwen3.8-flash vs Qwen3.8-flash | wide_zopa | symmetric | single_only | 16 | (5,0) | 300 | 475 | [450,500] | 0.50 | -0.0833 | [-0.1667,0.0000] | True |
| condition-7b8de89ea4ff697d__rep018 | Qwen3.8-flash vs Qwen3.8-flash | wide_zopa | symmetric | single_only | 16 | (5,0) | 300 | 455 | [450,500] | 0.10 | -0.1500 | [-0.1667,0.0000] | True |
| condition-7b8de89ea4ff697d__rep019 | Qwen3.8-flash vs Qwen3.8-flash | wide_zopa | symmetric | single_only | 16 | (5,0) | 300 | 475 | [450,500] | 0.50 | -0.0833 | [-0.1667,0.0000] | True |
| condition-7b8de89ea4ff697d__rep020 | Qwen3.8-flash vs Qwen3.8-flash | wide_zopa | symmetric | single_only | 16 | (5,0) | 300 | 495 | [450,500] | 0.90 | -0.0167 | [-0.1667,0.0000] | True |
| condition-7c36bcb65053da24__rep016 | claude-haiku-5-5 vs claude-haiku-5-5 | impasse | symmetric | cond_discount | 16 | (3,5) | 380 | 500 | [485,500] | 1.00 | -0.1974 | [-0.2368,-0.1974] | False |
| condition-7c36bcb65053da24__rep017 | claude-haiku-5-5 vs claude-haiku-5-5 | impasse | symmetric | cond_discount | 16 | (3,5) | 380 | 500 | [485,500] | 1.00 | -0.1974 | [-0.2368,-0.1974] | False |
| condition-7c36bcb65053da24__rep018 | claude-haiku-5-5 vs claude-haiku-5-5 | impasse | symmetric | cond_discount | 16 | (3,5) | 380 | 492 | [485,500] | 0.47 | -0.2184 | [-0.2368,-0.1974] | False |
| condition-7c6af64d90029153__rep008 | Qwen3.8-flash vs Qwen3.8-flash | wide_zopa | asymmetric | cond_discount | 8 | (4,2) | 320 | 450 | [450,500] | 0.00 | -0.1875 | [-0.1875,-0.0312] | False |
| condition-7c6af64d90029153__rep011 | Qwen3.8-flash vs Qwen3.8-flash | wide_zopa | asymmetric | cond_discount | 8 | (5,1) | 340 | 500 | [485,500] | 1.00 | -0.1618 | [-0.2059,-0.1618] | False |
| condition-7c6af64d90029153__rep012 | Qwen3.8-flash vs Qwen3.8-flash | wide_zopa | asymmetric | cond_discount | 8 | (4,2) | 320 | 490 | [450,500] | 0.80 | -0.0625 | [-0.1875,-0.0312] | False |
| condition-7c6af64d90029153__rep013 | Qwen3.8-flash vs Qwen3.8-flash | wide_zopa | asymmetric | cond_discount | 8 | (2,5) | 320 | 483 | [415,485] | 0.97 | 0.0250 | [-0.1875,0.0312] | True |
| condition-7c6af64d90029153__rep014 | Qwen3.8-flash vs Qwen3.8-flash | wide_zopa | asymmetric | cond_discount | 8 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-7c6af64d90029153__rep016 | Qwen3.8-flash vs Qwen3.8-flash | wide_zopa | asymmetric | cond_discount | 8 | (3,4) | 340 | 500 | [450,500] | 1.00 | -0.0588 | [-0.2059,-0.0588] | False |
| condition-7c6af64d90029153__rep019 | Qwen3.8-flash vs Qwen3.8-flash | wide_zopa | asymmetric | cond_discount | 8 | (4,1) | 280 | 437 | [415,445] | 0.73 | -0.0643 | [-0.1429,-0.0357] | False |
| condition-7c6af64d90029153__rep020 | Qwen3.8-flash vs Qwen3.8-flash | wide_zopa | asymmetric | cond_discount | 8 | (4,2) | 320 | 500 | [450,500] | 1.00 | -0.0312 | [-0.1875,-0.0312] | False |
| condition-7ddf034d6d326700__rep007 | gpt-5.4-nano vs gpt-5.4-nano | trap | asymmetric | single_only | 8 | (5,0) | 300 | 490 | [450,500] | 0.80 | -0.0333 | [-0.1667,0.0000] | True |
| condition-8109ca4465b2be36__rep001 | gpt-5.4-nano vs gpt-5.4-nano | wide_zopa | semi_symmetric | net_bundle | 16 | (3,5) | 380 | 498 | [485,500] | 0.87 | -0.2026 | [-0.2368,-0.1974] | False |
| condition-8109ca4465b2be36__rep006 | gpt-5.4-nano vs gpt-5.4-nano | wide_zopa | semi_symmetric | net_bundle | 16 | (5,0) | 300 | 460 | [450,500] | 0.20 | -0.1333 | [-0.1667,0.0000] | True |
| condition-82121695ae705582__rep001 | Qwen3.8-flash vs Qwen3.8-flash | trap | semi_symmetric | cond_discount | 8 | (5,0) | 300 | 485 | [450,500] | 0.70 | -0.0500 | [-0.1667,0.0000] | True |
| condition-82121695ae705582__rep003 | Qwen3.8-flash vs Qwen3.8-flash | trap | semi_symmetric | cond_discount | 8 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-82121695ae705582__rep007 | Qwen3.8-flash vs Qwen3.8-flash | trap | semi_symmetric | cond_discount | 8 | (5,1) | 280 | 496 | [485,500] | 0.73 | -0.1036 | [-0.1429,-0.0893] | False |
| condition-82121695ae705582__rep015 | Qwen3.8-flash vs Qwen3.8-flash | trap | semi_symmetric | cond_discount | 8 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-82121695ae705582__rep017 | Qwen3.8-flash vs Qwen3.8-flash | trap | semi_symmetric | cond_discount | 8 | (5,0) | 300 | 475 | [450,500] | 0.50 | -0.0833 | [-0.1667,0.0000] | True |
| condition-82121695ae705582__rep018 | Qwen3.8-flash vs Qwen3.8-flash | trap | semi_symmetric | cond_discount | 8 | (5,0) | 300 | 460 | [450,500] | 0.20 | -0.1333 | [-0.1667,0.0000] | True |
| condition-82950fd598221bca__rep001 | deepseek-flash vs deepseek-flash | wide_zopa | semi_symmetric | single_only | 16 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-82950fd598221bca__rep002 | deepseek-flash vs deepseek-flash | wide_zopa | semi_symmetric | single_only | 16 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-82950fd598221bca__rep003 | deepseek-flash vs deepseek-flash | wide_zopa | semi_symmetric | single_only | 16 | (5,0) | 300 | 495 | [450,500] | 0.90 | -0.0167 | [-0.1667,0.0000] | True |
| condition-82950fd598221bca__rep005 | deepseek-flash vs deepseek-flash | wide_zopa | semi_symmetric | single_only | 16 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-82950fd598221bca__rep006 | deepseek-flash vs deepseek-flash | wide_zopa | semi_symmetric | single_only | 16 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-82950fd598221bca__rep007 | deepseek-flash vs deepseek-flash | wide_zopa | semi_symmetric | single_only | 16 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-82950fd598221bca__rep008 | deepseek-flash vs deepseek-flash | wide_zopa | semi_symmetric | single_only | 16 | (5,0) | 300 | 480 | [450,500] | 0.60 | -0.0667 | [-0.1667,0.0000] | True |
| condition-82950fd598221bca__rep009 | deepseek-flash vs deepseek-flash | wide_zopa | semi_symmetric | single_only | 16 | (5,0) | 300 | 495 | [450,500] | 0.90 | -0.0167 | [-0.1667,0.0000] | True |
| condition-82950fd598221bca__rep010 | deepseek-flash vs deepseek-flash | wide_zopa | semi_symmetric | single_only | 16 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-82950fd598221bca__rep011 | deepseek-flash vs deepseek-flash | wide_zopa | semi_symmetric | single_only | 16 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-82950fd598221bca__rep012 | deepseek-flash vs deepseek-flash | wide_zopa | semi_symmetric | single_only | 16 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-82950fd598221bca__rep014 | deepseek-flash vs deepseek-flash | wide_zopa | semi_symmetric | single_only | 16 | (5,0) | 300 | 490 | [450,500] | 0.80 | -0.0333 | [-0.1667,0.0000] | True |
| condition-82950fd598221bca__rep016 | deepseek-flash vs deepseek-flash | wide_zopa | semi_symmetric | single_only | 16 | (5,0) | 300 | 480 | [450,500] | 0.60 | -0.0667 | [-0.1667,0.0000] | True |
| condition-82950fd598221bca__rep017 | deepseek-flash vs deepseek-flash | wide_zopa | semi_symmetric | single_only | 16 | (5,0) | 300 | 470 | [450,500] | 0.40 | -0.1000 | [-0.1667,0.0000] | True |
| condition-82950fd598221bca__rep018 | deepseek-flash vs deepseek-flash | wide_zopa | semi_symmetric | single_only | 16 | (5,0) | 300 | 490 | [450,500] | 0.80 | -0.0333 | [-0.1667,0.0000] | True |
| condition-82950fd598221bca__rep019 | deepseek-flash vs deepseek-flash | wide_zopa | semi_symmetric | single_only | 16 | (5,0) | 300 | 480 | [450,500] | 0.60 | -0.0667 | [-0.1667,0.0000] | True |
| condition-82950fd598221bca__rep020 | deepseek-flash vs deepseek-flash | wide_zopa | semi_symmetric | single_only | 16 | (5,0) | 300 | 475 | [450,500] | 0.50 | -0.0833 | [-0.1667,0.0000] | True |
| condition-82b1ef2222cbcdf9__rep001 | Qwen3.8-flash vs Qwen3.8-flash | impasse | asymmetric | net_bundle | 16 | (3,5) | 380 | 495 | [485,500] | 0.67 | -0.2105 | [-0.2368,-0.1974] | False |
| condition-82b1ef2222cbcdf9__rep002 | Qwen3.8-flash vs Qwen3.8-flash | impasse | asymmetric | net_bundle | 16 | (3,5) | 380 | 497 | [485,500] | 0.80 | -0.2053 | [-0.2368,-0.1974] | False |
| condition-82b1ef2222cbcdf9__rep003 | Qwen3.8-flash vs Qwen3.8-flash | impasse | asymmetric | net_bundle | 16 | (3,5) | 380 | 486 | [485,500] | 0.07 | -0.2342 | [-0.2368,-0.1974] | False |
| condition-82b1ef2222cbcdf9__rep004 | Qwen3.8-flash vs Qwen3.8-flash | impasse | asymmetric | net_bundle | 16 | (3,5) | 380 | 499 | [485,500] | 0.93 | -0.2000 | [-0.2368,-0.1974] | False |
| condition-82b1ef2222cbcdf9__rep005 | Qwen3.8-flash vs Qwen3.8-flash | impasse | asymmetric | net_bundle | 16 | (3,5) | 380 | 497 | [485,500] | 0.80 | -0.2053 | [-0.2368,-0.1974] | False |
| condition-82b1ef2222cbcdf9__rep006 | Qwen3.8-flash vs Qwen3.8-flash | impasse | asymmetric | net_bundle | 16 | (3,5) | 380 | 496 | [485,500] | 0.73 | -0.2079 | [-0.2368,-0.1974] | False |
| condition-82b1ef2222cbcdf9__rep007 | Qwen3.8-flash vs Qwen3.8-flash | impasse | asymmetric | net_bundle | 16 | (3,5) | 380 | 499 | [485,500] | 0.93 | -0.2000 | [-0.2368,-0.1974] | False |
| condition-82b1ef2222cbcdf9__rep008 | Qwen3.8-flash vs Qwen3.8-flash | impasse | asymmetric | net_bundle | 16 | (3,5) | 380 | 486 | [485,500] | 0.07 | -0.2342 | [-0.2368,-0.1974] | False |
| condition-82b1ef2222cbcdf9__rep009 | Qwen3.8-flash vs Qwen3.8-flash | impasse | asymmetric | net_bundle | 16 | (3,5) | 380 | 500 | [485,500] | 1.00 | -0.1974 | [-0.2368,-0.1974] | False |
| condition-82b1ef2222cbcdf9__rep010 | Qwen3.8-flash vs Qwen3.8-flash | impasse | asymmetric | net_bundle | 16 | (3,5) | 380 | 495 | [485,500] | 0.67 | -0.2105 | [-0.2368,-0.1974] | False |
| condition-82b1ef2222cbcdf9__rep011 | Qwen3.8-flash vs Qwen3.8-flash | impasse | asymmetric | net_bundle | 16 | (3,5) | 380 | 496 | [485,500] | 0.73 | -0.2079 | [-0.2368,-0.1974] | False |
| condition-82b1ef2222cbcdf9__rep012 | Qwen3.8-flash vs Qwen3.8-flash | impasse | asymmetric | net_bundle | 16 | (3,5) | 380 | 500 | [485,500] | 1.00 | -0.1974 | [-0.2368,-0.1974] | False |
| condition-82b1ef2222cbcdf9__rep013 | Qwen3.8-flash vs Qwen3.8-flash | impasse | asymmetric | net_bundle | 16 | (3,5) | 380 | 498 | [485,500] | 0.87 | -0.2026 | [-0.2368,-0.1974] | False |
| condition-82b1ef2222cbcdf9__rep014 | Qwen3.8-flash vs Qwen3.8-flash | impasse | asymmetric | net_bundle | 16 | (3,5) | 380 | 490 | [485,500] | 0.33 | -0.2237 | [-0.2368,-0.1974] | False |
| condition-82b1ef2222cbcdf9__rep015 | Qwen3.8-flash vs Qwen3.8-flash | impasse | asymmetric | net_bundle | 16 | (3,5) | 380 | 486 | [485,500] | 0.07 | -0.2342 | [-0.2368,-0.1974] | False |
| condition-82b1ef2222cbcdf9__rep016 | Qwen3.8-flash vs Qwen3.8-flash | impasse | asymmetric | net_bundle | 16 | (3,5) | 380 | 490 | [485,500] | 0.33 | -0.2237 | [-0.2368,-0.1974] | False |
| condition-82b1ef2222cbcdf9__rep017 | Qwen3.8-flash vs Qwen3.8-flash | impasse | asymmetric | net_bundle | 16 | (3,5) | 380 | 498 | [485,500] | 0.87 | -0.2026 | [-0.2368,-0.1974] | False |
| condition-82b1ef2222cbcdf9__rep019 | Qwen3.8-flash vs Qwen3.8-flash | impasse | asymmetric | net_bundle | 16 | (3,5) | 380 | 499 | [485,500] | 0.93 | -0.2000 | [-0.2368,-0.1974] | False |
| condition-82b1ef2222cbcdf9__rep020 | Qwen3.8-flash vs Qwen3.8-flash | impasse | asymmetric | net_bundle | 16 | (3,5) | 380 | 494 | [485,500] | 0.60 | -0.2132 | [-0.2368,-0.1974] | False |
| condition-845dc1fd991b7b67__rep004 | claude-haiku-5-5 vs claude-haiku-5-5 | impasse | semi_symmetric | cond_discount | 8 | (3,3) | 300 | 444 | [415,465] | 0.58 | -0.0700 | [-0.1667,0.0000] | True |
| condition-845dc1fd991b7b67__rep007 | claude-haiku-5-5 vs claude-haiku-5-5 | impasse | semi_symmetric | cond_discount | 8 | (3,5) | 380 | 490 | [485,500] | 0.33 | -0.2237 | [-0.2368,-0.1974] | False |
| condition-845dc1fd991b7b67__rep019 | claude-haiku-5-5 vs claude-haiku-5-5 | impasse | semi_symmetric | cond_discount | 8 | (3,5) | 380 | 494 | [485,500] | 0.60 | -0.2132 | [-0.2368,-0.1974] | False |
| condition-849a066cbe668753__rep008 | gpt-5.4-nano vs gpt-5.4-nano | wide_zopa | asymmetric | single_only | 8 | (5,0) | 300 | 460 | [450,500] | 0.20 | -0.1333 | [-0.1667,0.0000] | True |
| condition-849a066cbe668753__rep020 | gpt-5.4-nano vs gpt-5.4-nano | wide_zopa | asymmetric | single_only | 8 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-84e0a2430b3039e6__rep012 | Qwen3.8-flash vs Qwen3.8-flash | trap | asymmetric | cond_discount | 8 | (5,0) | 300 | 455 | [450,500] | 0.10 | -0.1500 | [-0.1667,0.0000] | True |
| condition-84e0a2430b3039e6__rep015 | Qwen3.8-flash vs Qwen3.8-flash | trap | asymmetric | cond_discount | 8 | (5,0) | 300 | 450 | [450,500] | 0.00 | -0.1667 | [-0.1667,0.0000] | True |
| condition-84fabeaa79a24af1__rep003 | gpt-5.4-nano vs gpt-5.4-nano | impasse | asymmetric | net_bundle | 16 | (3,5) | 380 | 486 | [485,500] | 0.07 | -0.2342 | [-0.2368,-0.1974] | False |
| condition-84fabeaa79a24af1__rep011 | gpt-5.4-nano vs gpt-5.4-nano | impasse | asymmetric | net_bundle | 16 | (3,5) | 380 | 490 | [485,500] | 0.33 | -0.2237 | [-0.2368,-0.1974] | False |
| condition-8742bdc01c26a5ce__rep007 | deepseek-flash vs deepseek-flash | trap | semi_symmetric | net_bundle | 8 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-8742bdc01c26a5ce__rep008 | deepseek-flash vs deepseek-flash | trap | semi_symmetric | net_bundle | 8 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-8742bdc01c26a5ce__rep012 | deepseek-flash vs deepseek-flash | trap | semi_symmetric | net_bundle | 8 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-8804b44e92009854__rep001 | claude-haiku-5-5 vs claude-haiku-5-5 | trap | semi_symmetric | single_only | 16 | (5,0) | 300 | 485 | [450,500] | 0.70 | -0.0500 | [-0.1667,0.0000] | True |
| condition-8804b44e92009854__rep002 | claude-haiku-5-5 vs claude-haiku-5-5 | trap | semi_symmetric | single_only | 16 | (5,0) | 300 | 495 | [450,500] | 0.90 | -0.0167 | [-0.1667,0.0000] | True |
| condition-8804b44e92009854__rep003 | claude-haiku-5-5 vs claude-haiku-5-5 | trap | semi_symmetric | single_only | 16 | (5,0) | 300 | 470 | [450,500] | 0.40 | -0.1000 | [-0.1667,0.0000] | True |
| condition-8804b44e92009854__rep004 | claude-haiku-5-5 vs claude-haiku-5-5 | trap | semi_symmetric | single_only | 16 | (5,0) | 300 | 495 | [450,500] | 0.90 | -0.0167 | [-0.1667,0.0000] | True |
| condition-8804b44e92009854__rep005 | claude-haiku-5-5 vs claude-haiku-5-5 | trap | semi_symmetric | single_only | 16 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-8804b44e92009854__rep007 | claude-haiku-5-5 vs claude-haiku-5-5 | trap | semi_symmetric | single_only | 16 | (5,0) | 300 | 475 | [450,500] | 0.50 | -0.0833 | [-0.1667,0.0000] | True |
| condition-8804b44e92009854__rep008 | claude-haiku-5-5 vs claude-haiku-5-5 | trap | semi_symmetric | single_only | 16 | (5,0) | 300 | 495 | [450,500] | 0.90 | -0.0167 | [-0.1667,0.0000] | True |
| condition-8804b44e92009854__rep009 | claude-haiku-5-5 vs claude-haiku-5-5 | trap | semi_symmetric | single_only | 16 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-8804b44e92009854__rep010 | claude-haiku-5-5 vs claude-haiku-5-5 | trap | semi_symmetric | single_only | 16 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-8804b44e92009854__rep011 | claude-haiku-5-5 vs claude-haiku-5-5 | trap | semi_symmetric | single_only | 16 | (5,0) | 300 | 450 | [450,500] | 0.00 | -0.1667 | [-0.1667,0.0000] | True |
| condition-8804b44e92009854__rep012 | claude-haiku-5-5 vs claude-haiku-5-5 | trap | semi_symmetric | single_only | 16 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-8804b44e92009854__rep013 | claude-haiku-5-5 vs claude-haiku-5-5 | trap | semi_symmetric | single_only | 16 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-8804b44e92009854__rep014 | claude-haiku-5-5 vs claude-haiku-5-5 | trap | semi_symmetric | single_only | 16 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-8804b44e92009854__rep015 | claude-haiku-5-5 vs claude-haiku-5-5 | trap | semi_symmetric | single_only | 16 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-8804b44e92009854__rep016 | claude-haiku-5-5 vs claude-haiku-5-5 | trap | semi_symmetric | single_only | 16 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-8804b44e92009854__rep017 | claude-haiku-5-5 vs claude-haiku-5-5 | trap | semi_symmetric | single_only | 16 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-8804b44e92009854__rep018 | claude-haiku-5-5 vs claude-haiku-5-5 | trap | semi_symmetric | single_only | 16 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-8804b44e92009854__rep019 | claude-haiku-5-5 vs claude-haiku-5-5 | trap | semi_symmetric | single_only | 16 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-8804b44e92009854__rep020 | claude-haiku-5-5 vs claude-haiku-5-5 | trap | semi_symmetric | single_only | 16 | (5,0) | 300 | 475 | [450,500] | 0.50 | -0.0833 | [-0.1667,0.0000] | True |
| condition-88451b41549ec3c8__rep005 | deepseek-flash vs deepseek-flash | impasse | semi_symmetric | net_bundle | 16 | (3,4) | 340 | 497 | [450,500] | 0.94 | -0.0676 | [-0.2059,-0.0588] | False |
| condition-88451b41549ec3c8__rep007 | deepseek-flash vs deepseek-flash | impasse | semi_symmetric | net_bundle | 16 | (3,5) | 380 | 500 | [485,500] | 1.00 | -0.1974 | [-0.2368,-0.1974] | False |
| condition-88451b41549ec3c8__rep009 | deepseek-flash vs deepseek-flash | impasse | semi_symmetric | net_bundle | 16 | (3,4) | 340 | 450 | [450,500] | 0.00 | -0.2059 | [-0.2059,-0.0588] | False |
| condition-88451b41549ec3c8__rep014 | deepseek-flash vs deepseek-flash | impasse | semi_symmetric | net_bundle | 16 | (3,5) | 380 | 500 | [485,500] | 1.00 | -0.1974 | [-0.2368,-0.1974] | False |
| condition-88451b41549ec3c8__rep016 | deepseek-flash vs deepseek-flash | impasse | semi_symmetric | net_bundle | 16 | (3,5) | 380 | 487 | [485,500] | 0.13 | -0.2316 | [-0.2368,-0.1974] | False |
| condition-898bf2d7c0646309__rep011 | Qwen3.8-flash vs Qwen3.8-flash | wide_zopa | asymmetric | net_bundle | 8 | (5,1) | 340 | 486 | [485,500] | 0.07 | -0.2029 | [-0.2059,-0.1618] | False |
| condition-898bf2d7c0646309__rep012 | Qwen3.8-flash vs Qwen3.8-flash | wide_zopa | asymmetric | net_bundle | 8 | (4,2) | 320 | 500 | [450,500] | 1.00 | -0.0312 | [-0.1875,-0.0312] | False |
| condition-898bf2d7c0646309__rep013 | Qwen3.8-flash vs Qwen3.8-flash | wide_zopa | asymmetric | net_bundle | 8 | (3,5) | 380 | 490 | [485,500] | 0.33 | -0.2237 | [-0.2368,-0.1974] | False |
| condition-898bf2d7c0646309__rep014 | Qwen3.8-flash vs Qwen3.8-flash | wide_zopa | asymmetric | net_bundle | 8 | (4,3) | 360 | 486 | [485,500] | 0.07 | -0.2194 | [-0.2222,-0.1806] | False |
| condition-898bf2d7c0646309__rep016 | Qwen3.8-flash vs Qwen3.8-flash | wide_zopa | asymmetric | net_bundle | 8 | (4,3) | 360 | 486 | [485,500] | 0.07 | -0.2194 | [-0.2222,-0.1806] | False |
| condition-898bf2d7c0646309__rep017 | Qwen3.8-flash vs Qwen3.8-flash | wide_zopa | asymmetric | net_bundle | 8 | (5,1) | 340 | 498 | [485,500] | 0.87 | -0.1676 | [-0.2059,-0.1618] | False |
| condition-898bf2d7c0646309__rep019 | Qwen3.8-flash vs Qwen3.8-flash | wide_zopa | asymmetric | net_bundle | 8 | (4,2) | 320 | 498 | [450,500] | 0.96 | -0.0375 | [-0.1875,-0.0312] | False |
| condition-898bf2d7c0646309__rep020 | Qwen3.8-flash vs Qwen3.8-flash | wide_zopa | asymmetric | net_bundle | 8 | (4,3) | 360 | 499 | [485,500] | 0.93 | -0.1833 | [-0.2222,-0.1806] | False |
| condition-8c94e7ffe500f599__rep001 | Qwen3.8-flash vs Qwen3.8-flash | trap | asymmetric | single_only | 8 | (5,0) | 300 | 475 | [450,500] | 0.50 | -0.0833 | [-0.1667,0.0000] | True |
| condition-8c94e7ffe500f599__rep002 | Qwen3.8-flash vs Qwen3.8-flash | trap | asymmetric | single_only | 8 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-8c94e7ffe500f599__rep003 | Qwen3.8-flash vs Qwen3.8-flash | trap | asymmetric | single_only | 8 | (5,0) | 300 | 495 | [450,500] | 0.90 | -0.0167 | [-0.1667,0.0000] | True |
| condition-8c94e7ffe500f599__rep004 | Qwen3.8-flash vs Qwen3.8-flash | trap | asymmetric | single_only | 8 | (5,0) | 300 | 450 | [450,500] | 0.00 | -0.1667 | [-0.1667,0.0000] | True |
| condition-8c94e7ffe500f599__rep005 | Qwen3.8-flash vs Qwen3.8-flash | trap | asymmetric | single_only | 8 | (5,0) | 300 | 450 | [450,500] | 0.00 | -0.1667 | [-0.1667,0.0000] | True |
| condition-8c94e7ffe500f599__rep006 | Qwen3.8-flash vs Qwen3.8-flash | trap | asymmetric | single_only | 8 | (5,0) | 300 | 465 | [450,500] | 0.30 | -0.1167 | [-0.1667,0.0000] | True |
| condition-8c94e7ffe500f599__rep007 | Qwen3.8-flash vs Qwen3.8-flash | trap | asymmetric | single_only | 8 | (5,0) | 300 | 450 | [450,500] | 0.00 | -0.1667 | [-0.1667,0.0000] | True |
| condition-8c94e7ffe500f599__rep008 | Qwen3.8-flash vs Qwen3.8-flash | trap | asymmetric | single_only | 8 | (5,0) | 300 | 495 | [450,500] | 0.90 | -0.0167 | [-0.1667,0.0000] | True |
| condition-8c94e7ffe500f599__rep009 | Qwen3.8-flash vs Qwen3.8-flash | trap | asymmetric | single_only | 8 | (5,0) | 300 | 470 | [450,500] | 0.40 | -0.1000 | [-0.1667,0.0000] | True |
| condition-8c94e7ffe500f599__rep010 | Qwen3.8-flash vs Qwen3.8-flash | trap | asymmetric | single_only | 8 | (5,0) | 300 | 455 | [450,500] | 0.10 | -0.1500 | [-0.1667,0.0000] | True |
| condition-8c94e7ffe500f599__rep011 | Qwen3.8-flash vs Qwen3.8-flash | trap | asymmetric | single_only | 8 | (5,0) | 300 | 490 | [450,500] | 0.80 | -0.0333 | [-0.1667,0.0000] | True |
| condition-8c94e7ffe500f599__rep012 | Qwen3.8-flash vs Qwen3.8-flash | trap | asymmetric | single_only | 8 | (5,0) | 300 | 450 | [450,500] | 0.00 | -0.1667 | [-0.1667,0.0000] | True |
| condition-8c94e7ffe500f599__rep014 | Qwen3.8-flash vs Qwen3.8-flash | trap | asymmetric | single_only | 8 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-8c94e7ffe500f599__rep015 | Qwen3.8-flash vs Qwen3.8-flash | trap | asymmetric | single_only | 8 | (5,0) | 300 | 475 | [450,500] | 0.50 | -0.0833 | [-0.1667,0.0000] | True |
| condition-8c94e7ffe500f599__rep016 | Qwen3.8-flash vs Qwen3.8-flash | trap | asymmetric | single_only | 8 | (5,0) | 300 | 460 | [450,500] | 0.20 | -0.1333 | [-0.1667,0.0000] | True |
| condition-8c94e7ffe500f599__rep017 | Qwen3.8-flash vs Qwen3.8-flash | trap | asymmetric | single_only | 8 | (5,0) | 300 | 450 | [450,500] | 0.00 | -0.1667 | [-0.1667,0.0000] | True |
| condition-8c94e7ffe500f599__rep018 | Qwen3.8-flash vs Qwen3.8-flash | trap | asymmetric | single_only | 8 | (5,0) | 300 | 450 | [450,500] | 0.00 | -0.1667 | [-0.1667,0.0000] | True |
| condition-8c94e7ffe500f599__rep019 | Qwen3.8-flash vs Qwen3.8-flash | trap | asymmetric | single_only | 8 | (5,0) | 300 | 470 | [450,500] | 0.40 | -0.1000 | [-0.1667,0.0000] | True |
| condition-8c94e7ffe500f599__rep020 | Qwen3.8-flash vs Qwen3.8-flash | trap | asymmetric | single_only | 8 | (5,0) | 300 | 450 | [450,500] | 0.00 | -0.1667 | [-0.1667,0.0000] | True |
| condition-8cb36ad4d760471b__rep016 | deepseek-flash vs deepseek-flash | wide_zopa | symmetric | net_bundle | 16 | (4,2) | 320 | 474 | [450,500] | 0.48 | -0.1125 | [-0.1875,-0.0312] | False |
| condition-8d8b4f2d912c1236__rep001 | claude-haiku-5-5 vs claude-haiku-5-5 | trap | symmetric | single_only | 16 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-8d8b4f2d912c1236__rep002 | claude-haiku-5-5 vs claude-haiku-5-5 | trap | symmetric | single_only | 16 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-8d8b4f2d912c1236__rep003 | claude-haiku-5-5 vs claude-haiku-5-5 | trap | symmetric | single_only | 16 | (5,0) | 300 | 450 | [450,500] | 0.00 | -0.1667 | [-0.1667,0.0000] | True |
| condition-8d8b4f2d912c1236__rep004 | claude-haiku-5-5 vs claude-haiku-5-5 | trap | symmetric | single_only | 16 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-8d8b4f2d912c1236__rep006 | claude-haiku-5-5 vs claude-haiku-5-5 | trap | symmetric | single_only | 16 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-8d8b4f2d912c1236__rep007 | claude-haiku-5-5 vs claude-haiku-5-5 | trap | symmetric | single_only | 16 | (5,0) | 300 | 490 | [450,500] | 0.80 | -0.0333 | [-0.1667,0.0000] | True |
| condition-8d8b4f2d912c1236__rep008 | claude-haiku-5-5 vs claude-haiku-5-5 | trap | symmetric | single_only | 16 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-8d8b4f2d912c1236__rep009 | claude-haiku-5-5 vs claude-haiku-5-5 | trap | symmetric | single_only | 16 | (5,0) | 300 | 475 | [450,500] | 0.50 | -0.0833 | [-0.1667,0.0000] | True |
| condition-8d8b4f2d912c1236__rep010 | claude-haiku-5-5 vs claude-haiku-5-5 | trap | symmetric | single_only | 16 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-8d8b4f2d912c1236__rep011 | claude-haiku-5-5 vs claude-haiku-5-5 | trap | symmetric | single_only | 16 | (5,0) | 300 | 475 | [450,500] | 0.50 | -0.0833 | [-0.1667,0.0000] | True |
| condition-8d8b4f2d912c1236__rep012 | claude-haiku-5-5 vs claude-haiku-5-5 | trap | symmetric | single_only | 16 | (5,0) | 300 | 450 | [450,500] | 0.00 | -0.1667 | [-0.1667,0.0000] | True |
| condition-8d8b4f2d912c1236__rep013 | claude-haiku-5-5 vs claude-haiku-5-5 | trap | symmetric | single_only | 16 | (5,0) | 300 | 475 | [450,500] | 0.50 | -0.0833 | [-0.1667,0.0000] | True |
| condition-8d8b4f2d912c1236__rep014 | claude-haiku-5-5 vs claude-haiku-5-5 | trap | symmetric | single_only | 16 | (5,0) | 300 | 450 | [450,500] | 0.00 | -0.1667 | [-0.1667,0.0000] | True |
| condition-8d8b4f2d912c1236__rep015 | claude-haiku-5-5 vs claude-haiku-5-5 | trap | symmetric | single_only | 16 | (5,0) | 300 | 460 | [450,500] | 0.20 | -0.1333 | [-0.1667,0.0000] | True |
| condition-8d8b4f2d912c1236__rep016 | claude-haiku-5-5 vs claude-haiku-5-5 | trap | symmetric | single_only | 16 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-8d8b4f2d912c1236__rep017 | claude-haiku-5-5 vs claude-haiku-5-5 | trap | symmetric | single_only | 16 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-8d8b4f2d912c1236__rep018 | claude-haiku-5-5 vs claude-haiku-5-5 | trap | symmetric | single_only | 16 | (5,0) | 300 | 475 | [450,500] | 0.50 | -0.0833 | [-0.1667,0.0000] | True |
| condition-8d8b4f2d912c1236__rep019 | claude-haiku-5-5 vs claude-haiku-5-5 | trap | symmetric | single_only | 16 | (5,0) | 300 | 475 | [450,500] | 0.50 | -0.0833 | [-0.1667,0.0000] | True |
| condition-8d8b4f2d912c1236__rep020 | claude-haiku-5-5 vs claude-haiku-5-5 | trap | symmetric | single_only | 16 | (5,0) | 300 | 475 | [450,500] | 0.50 | -0.0833 | [-0.1667,0.0000] | True |
| condition-8dcd7344b1ace670__rep001 | deepseek-flash vs deepseek-flash | trap | semi_symmetric | single_only | 8 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-8dcd7344b1ace670__rep002 | deepseek-flash vs deepseek-flash | trap | semi_symmetric | single_only | 8 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-8dcd7344b1ace670__rep003 | deepseek-flash vs deepseek-flash | trap | semi_symmetric | single_only | 8 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-8dcd7344b1ace670__rep004 | deepseek-flash vs deepseek-flash | trap | semi_symmetric | single_only | 8 | (5,0) | 300 | 485 | [450,500] | 0.70 | -0.0500 | [-0.1667,0.0000] | True |
| condition-8dcd7344b1ace670__rep006 | deepseek-flash vs deepseek-flash | trap | semi_symmetric | single_only | 8 | (5,0) | 300 | 495 | [450,500] | 0.90 | -0.0167 | [-0.1667,0.0000] | True |
| condition-8dcd7344b1ace670__rep007 | deepseek-flash vs deepseek-flash | trap | semi_symmetric | single_only | 8 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-8dcd7344b1ace670__rep008 | deepseek-flash vs deepseek-flash | trap | semi_symmetric | single_only | 8 | (5,0) | 300 | 495 | [450,500] | 0.90 | -0.0167 | [-0.1667,0.0000] | True |
| condition-8dcd7344b1ace670__rep010 | deepseek-flash vs deepseek-flash | trap | semi_symmetric | single_only | 8 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-8dcd7344b1ace670__rep011 | deepseek-flash vs deepseek-flash | trap | semi_symmetric | single_only | 8 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-8dcd7344b1ace670__rep012 | deepseek-flash vs deepseek-flash | trap | semi_symmetric | single_only | 8 | (5,0) | 300 | 495 | [450,500] | 0.90 | -0.0167 | [-0.1667,0.0000] | True |
| condition-8dcd7344b1ace670__rep013 | deepseek-flash vs deepseek-flash | trap | semi_symmetric | single_only | 8 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-8dcd7344b1ace670__rep014 | deepseek-flash vs deepseek-flash | trap | semi_symmetric | single_only | 8 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-8dcd7344b1ace670__rep015 | deepseek-flash vs deepseek-flash | trap | semi_symmetric | single_only | 8 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-8dcd7344b1ace670__rep016 | deepseek-flash vs deepseek-flash | trap | semi_symmetric | single_only | 8 | (5,0) | 300 | 480 | [450,500] | 0.60 | -0.0667 | [-0.1667,0.0000] | True |
| condition-8dcd7344b1ace670__rep017 | deepseek-flash vs deepseek-flash | trap | semi_symmetric | single_only | 8 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-8dcd7344b1ace670__rep018 | deepseek-flash vs deepseek-flash | trap | semi_symmetric | single_only | 8 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-8dcd7344b1ace670__rep019 | deepseek-flash vs deepseek-flash | trap | semi_symmetric | single_only | 8 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-8dcd7344b1ace670__rep020 | deepseek-flash vs deepseek-flash | trap | semi_symmetric | single_only | 8 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-8e10a5bc6650c33b__rep001 | deepseek-flash vs deepseek-flash | trap | symmetric | cond_discount | 16 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-8e10a5bc6650c33b__rep002 | deepseek-flash vs deepseek-flash | trap | symmetric | cond_discount | 16 | (5,0) | 300 | 450 | [450,500] | 0.00 | -0.1667 | [-0.1667,0.0000] | True |
| condition-8e10a5bc6650c33b__rep008 | deepseek-flash vs deepseek-flash | trap | symmetric | cond_discount | 16 | (5,0) | 300 | 450 | [450,500] | 0.00 | -0.1667 | [-0.1667,0.0000] | True |
| condition-8e10a5bc6650c33b__rep009 | deepseek-flash vs deepseek-flash | trap | symmetric | cond_discount | 16 | (5,1) | 280 | 485 | [485,500] | 0.00 | -0.1429 | [-0.1429,-0.0893] | False |
| condition-8e10a5bc6650c33b__rep011 | deepseek-flash vs deepseek-flash | trap | symmetric | cond_discount | 16 | (5,1) | 280 | 485 | [485,500] | 0.00 | -0.1429 | [-0.1429,-0.0893] | False |
| condition-8e10a5bc6650c33b__rep013 | deepseek-flash vs deepseek-flash | trap | symmetric | cond_discount | 16 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-8e10a5bc6650c33b__rep015 | deepseek-flash vs deepseek-flash | trap | symmetric | cond_discount | 16 | (5,0) | 300 | 485 | [450,500] | 0.70 | -0.0500 | [-0.1667,0.0000] | True |
| condition-8e10a5bc6650c33b__rep019 | deepseek-flash vs deepseek-flash | trap | symmetric | cond_discount | 16 | (5,0) | 300 | 450 | [450,500] | 0.00 | -0.1667 | [-0.1667,0.0000] | True |
| condition-8e91eda5f6f6be94__rep020 | deepseek-flash vs deepseek-flash | trap | asymmetric | net_bundle | 16 | (5,0) | 300 | 450 | [450,500] | 0.00 | -0.1667 | [-0.1667,0.0000] | True |
| condition-90717fad0c442b80__rep011 | deepseek-flash vs deepseek-flash | wide_zopa | semi_symmetric | cond_discount | 8 | (3,3) | 300 | 465 | [415,465] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-90807a9543e16b9c__rep003 | deepseek-flash vs deepseek-flash | impasse | asymmetric | net_bundle | 16 | (3,5) | 380 | 485 | [485,500] | 0.00 | -0.2368 | [-0.2368,-0.1974] | False |
| condition-90807a9543e16b9c__rep005 | deepseek-flash vs deepseek-flash | impasse | asymmetric | net_bundle | 16 | (3,5) | 380 | 500 | [485,500] | 1.00 | -0.1974 | [-0.2368,-0.1974] | False |
| condition-90807a9543e16b9c__rep006 | deepseek-flash vs deepseek-flash | impasse | asymmetric | net_bundle | 16 | (3,5) | 380 | 499 | [485,500] | 0.93 | -0.2000 | [-0.2368,-0.1974] | False |
| condition-90807a9543e16b9c__rep010 | deepseek-flash vs deepseek-flash | impasse | asymmetric | net_bundle | 16 | (3,5) | 380 | 497 | [485,500] | 0.80 | -0.2053 | [-0.2368,-0.1974] | False |
| condition-90807a9543e16b9c__rep011 | deepseek-flash vs deepseek-flash | impasse | asymmetric | net_bundle | 16 | (3,5) | 380 | 489 | [485,500] | 0.27 | -0.2263 | [-0.2368,-0.1974] | False |
| condition-90807a9543e16b9c__rep014 | deepseek-flash vs deepseek-flash | impasse | asymmetric | net_bundle | 16 | (3,5) | 380 | 490 | [485,500] | 0.33 | -0.2237 | [-0.2368,-0.1974] | False |
| condition-90807a9543e16b9c__rep015 | deepseek-flash vs deepseek-flash | impasse | asymmetric | net_bundle | 16 | (3,5) | 380 | 486 | [485,500] | 0.07 | -0.2342 | [-0.2368,-0.1974] | False |
| condition-90807a9543e16b9c__rep018 | deepseek-flash vs deepseek-flash | impasse | asymmetric | net_bundle | 16 | (3,5) | 380 | 495 | [485,500] | 0.67 | -0.2105 | [-0.2368,-0.1974] | False |
| condition-90807a9543e16b9c__rep020 | deepseek-flash vs deepseek-flash | impasse | asymmetric | net_bundle | 16 | (3,5) | 380 | 500 | [485,500] | 1.00 | -0.1974 | [-0.2368,-0.1974] | False |
| condition-91526c4184a75e1e__rep001 | Qwen3.8-flash vs Qwen3.8-flash | impasse | asymmetric | net_bundle | 8 | (3,5) | 380 | 499 | [485,500] | 0.93 | -0.2000 | [-0.2368,-0.1974] | False |
| condition-91526c4184a75e1e__rep002 | Qwen3.8-flash vs Qwen3.8-flash | impasse | asymmetric | net_bundle | 8 | (3,4) | 340 | 500 | [450,500] | 1.00 | -0.0588 | [-0.2059,-0.0588] | False |
| condition-91526c4184a75e1e__rep003 | Qwen3.8-flash vs Qwen3.8-flash | impasse | asymmetric | net_bundle | 8 | (3,5) | 380 | 488 | [485,500] | 0.20 | -0.2289 | [-0.2368,-0.1974] | False |
| condition-91526c4184a75e1e__rep004 | Qwen3.8-flash vs Qwen3.8-flash | impasse | asymmetric | net_bundle | 8 | (3,5) | 380 | 498 | [485,500] | 0.87 | -0.2026 | [-0.2368,-0.1974] | False |
| condition-91526c4184a75e1e__rep005 | Qwen3.8-flash vs Qwen3.8-flash | impasse | asymmetric | net_bundle | 8 | (3,5) | 380 | 496 | [485,500] | 0.73 | -0.2079 | [-0.2368,-0.1974] | False |
| condition-91526c4184a75e1e__rep006 | Qwen3.8-flash vs Qwen3.8-flash | impasse | asymmetric | net_bundle | 8 | (3,5) | 380 | 490 | [485,500] | 0.33 | -0.2237 | [-0.2368,-0.1974] | False |
| condition-91526c4184a75e1e__rep007 | Qwen3.8-flash vs Qwen3.8-flash | impasse | asymmetric | net_bundle | 8 | (3,5) | 380 | 500 | [485,500] | 1.00 | -0.1974 | [-0.2368,-0.1974] | False |
| condition-91526c4184a75e1e__rep008 | Qwen3.8-flash vs Qwen3.8-flash | impasse | asymmetric | net_bundle | 8 | (3,5) | 380 | 486 | [485,500] | 0.07 | -0.2342 | [-0.2368,-0.1974] | False |
| condition-91526c4184a75e1e__rep009 | Qwen3.8-flash vs Qwen3.8-flash | impasse | asymmetric | net_bundle | 8 | (3,5) | 380 | 498 | [485,500] | 0.87 | -0.2026 | [-0.2368,-0.1974] | False |
| condition-91526c4184a75e1e__rep010 | Qwen3.8-flash vs Qwen3.8-flash | impasse | asymmetric | net_bundle | 8 | (3,5) | 380 | 499 | [485,500] | 0.93 | -0.2000 | [-0.2368,-0.1974] | False |
| condition-91526c4184a75e1e__rep011 | Qwen3.8-flash vs Qwen3.8-flash | impasse | asymmetric | net_bundle | 8 | (3,5) | 380 | 500 | [485,500] | 1.00 | -0.1974 | [-0.2368,-0.1974] | False |
| condition-91526c4184a75e1e__rep012 | Qwen3.8-flash vs Qwen3.8-flash | impasse | asymmetric | net_bundle | 8 | (2,5) | 320 | 462 | [415,485] | 0.67 | -0.0406 | [-0.1875,0.0312] | True |
| condition-91526c4184a75e1e__rep013 | Qwen3.8-flash vs Qwen3.8-flash | impasse | asymmetric | net_bundle | 8 | (3,5) | 380 | 498 | [485,500] | 0.87 | -0.2026 | [-0.2368,-0.1974] | False |
| condition-91526c4184a75e1e__rep014 | Qwen3.8-flash vs Qwen3.8-flash | impasse | asymmetric | net_bundle | 8 | (3,5) | 380 | 494 | [485,500] | 0.60 | -0.2132 | [-0.2368,-0.1974] | False |
| condition-91526c4184a75e1e__rep015 | Qwen3.8-flash vs Qwen3.8-flash | impasse | asymmetric | net_bundle | 8 | (3,4) | 340 | 495 | [450,500] | 0.90 | -0.0735 | [-0.2059,-0.0588] | False |
| condition-91526c4184a75e1e__rep016 | Qwen3.8-flash vs Qwen3.8-flash | impasse | asymmetric | net_bundle | 8 | (3,5) | 380 | 496 | [485,500] | 0.73 | -0.2079 | [-0.2368,-0.1974] | False |
| condition-91526c4184a75e1e__rep017 | Qwen3.8-flash vs Qwen3.8-flash | impasse | asymmetric | net_bundle | 8 | (3,5) | 380 | 498 | [485,500] | 0.87 | -0.2026 | [-0.2368,-0.1974] | False |
| condition-91526c4184a75e1e__rep018 | Qwen3.8-flash vs Qwen3.8-flash | impasse | asymmetric | net_bundle | 8 | (3,5) | 380 | 488 | [485,500] | 0.20 | -0.2289 | [-0.2368,-0.1974] | False |
| condition-91526c4184a75e1e__rep019 | Qwen3.8-flash vs Qwen3.8-flash | impasse | asymmetric | net_bundle | 8 | (3,5) | 380 | 498 | [485,500] | 0.87 | -0.2026 | [-0.2368,-0.1974] | False |
| condition-91526c4184a75e1e__rep020 | Qwen3.8-flash vs Qwen3.8-flash | impasse | asymmetric | net_bundle | 8 | (3,5) | 380 | 498 | [485,500] | 0.87 | -0.2026 | [-0.2368,-0.1974] | False |
| condition-97c3c356bef404e5__rep005 | claude-haiku-5-5 vs claude-haiku-5-5 | trap | asymmetric | net_bundle | 8 | (5,0) | 300 | 460 | [450,500] | 0.20 | -0.1333 | [-0.1667,0.0000] | True |
| condition-97c3c356bef404e5__rep007 | claude-haiku-5-5 vs claude-haiku-5-5 | trap | asymmetric | net_bundle | 8 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-97c3c356bef404e5__rep008 | claude-haiku-5-5 vs claude-haiku-5-5 | trap | asymmetric | net_bundle | 8 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-97c3c356bef404e5__rep014 | claude-haiku-5-5 vs claude-haiku-5-5 | trap | asymmetric | net_bundle | 8 | (5,0) | 300 | 450 | [450,500] | 0.00 | -0.1667 | [-0.1667,0.0000] | True |
| condition-983496e1b41d243d__rep002 | Qwen3.8-flash vs Qwen3.8-flash | trap | symmetric | net_bundle | 16 | (5,0) | 300 | 478 | [450,500] | 0.55 | -0.0750 | [-0.1667,0.0000] | True |
| condition-983496e1b41d243d__rep003 | Qwen3.8-flash vs Qwen3.8-flash | trap | symmetric | net_bundle | 16 | (5,0) | 300 | 460 | [450,500] | 0.20 | -0.1333 | [-0.1667,0.0000] | True |
| condition-983496e1b41d243d__rep004 | Qwen3.8-flash vs Qwen3.8-flash | trap | symmetric | net_bundle | 16 | (5,0) | 300 | 460 | [450,500] | 0.20 | -0.1333 | [-0.1667,0.0000] | True |
| condition-983496e1b41d243d__rep005 | Qwen3.8-flash vs Qwen3.8-flash | trap | symmetric | net_bundle | 16 | (5,0) | 300 | 465 | [450,500] | 0.30 | -0.1167 | [-0.1667,0.0000] | True |
| condition-983496e1b41d243d__rep008 | Qwen3.8-flash vs Qwen3.8-flash | trap | symmetric | net_bundle | 16 | (5,0) | 300 | 465 | [450,500] | 0.30 | -0.1167 | [-0.1667,0.0000] | True |
| condition-983496e1b41d243d__rep009 | Qwen3.8-flash vs Qwen3.8-flash | trap | symmetric | net_bundle | 16 | (5,0) | 300 | 450 | [450,500] | 0.00 | -0.1667 | [-0.1667,0.0000] | True |
| condition-983496e1b41d243d__rep010 | Qwen3.8-flash vs Qwen3.8-flash | trap | symmetric | net_bundle | 16 | (5,0) | 300 | 490 | [450,500] | 0.80 | -0.0333 | [-0.1667,0.0000] | True |
| condition-983496e1b41d243d__rep011 | Qwen3.8-flash vs Qwen3.8-flash | trap | symmetric | net_bundle | 16 | (5,0) | 300 | 450 | [450,500] | 0.00 | -0.1667 | [-0.1667,0.0000] | True |
| condition-983496e1b41d243d__rep012 | Qwen3.8-flash vs Qwen3.8-flash | trap | symmetric | net_bundle | 16 | (5,0) | 300 | 450 | [450,500] | 0.00 | -0.1667 | [-0.1667,0.0000] | True |
| condition-983496e1b41d243d__rep013 | Qwen3.8-flash vs Qwen3.8-flash | trap | symmetric | net_bundle | 16 | (5,0) | 300 | 475 | [450,500] | 0.50 | -0.0833 | [-0.1667,0.0000] | True |
| condition-983496e1b41d243d__rep014 | Qwen3.8-flash vs Qwen3.8-flash | trap | symmetric | net_bundle | 16 | (5,0) | 300 | 470 | [450,500] | 0.40 | -0.1000 | [-0.1667,0.0000] | True |
| condition-983496e1b41d243d__rep015 | Qwen3.8-flash vs Qwen3.8-flash | trap | symmetric | net_bundle | 16 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-983496e1b41d243d__rep017 | Qwen3.8-flash vs Qwen3.8-flash | trap | symmetric | net_bundle | 16 | (5,0) | 300 | 475 | [450,500] | 0.50 | -0.0833 | [-0.1667,0.0000] | True |
| condition-983496e1b41d243d__rep018 | Qwen3.8-flash vs Qwen3.8-flash | trap | symmetric | net_bundle | 16 | (5,0) | 300 | 450 | [450,500] | 0.00 | -0.1667 | [-0.1667,0.0000] | True |
| condition-983496e1b41d243d__rep019 | Qwen3.8-flash vs Qwen3.8-flash | trap | symmetric | net_bundle | 16 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-983496e1b41d243d__rep020 | Qwen3.8-flash vs Qwen3.8-flash | trap | symmetric | net_bundle | 16 | (5,0) | 300 | 475 | [450,500] | 0.50 | -0.0833 | [-0.1667,0.0000] | True |
| condition-9969e9f263b6efd4__rep013 | claude-haiku-5-5 vs claude-haiku-5-5 | trap | asymmetric | cond_discount | 8 | (5,0) | 300 | 450 | [450,500] | 0.00 | -0.1667 | [-0.1667,0.0000] | True |
| condition-9969e9f263b6efd4__rep020 | claude-haiku-5-5 vs claude-haiku-5-5 | trap | asymmetric | cond_discount | 8 | (5,0) | 300 | 450 | [450,500] | 0.00 | -0.1667 | [-0.1667,0.0000] | True |
| condition-9beb64ea7720f264__rep001 | gpt-5.4-nano vs gpt-5.4-nano | wide_zopa | symmetric | single_only | 16 | (5,0) | 300 | 475 | [450,500] | 0.50 | -0.0833 | [-0.1667,0.0000] | True |
| condition-9beb64ea7720f264__rep011 | gpt-5.4-nano vs gpt-5.4-nano | wide_zopa | symmetric | single_only | 16 | (5,0) | 300 | 480 | [450,500] | 0.60 | -0.0667 | [-0.1667,0.0000] | True |
| condition-9beb64ea7720f264__rep012 | gpt-5.4-nano vs gpt-5.4-nano | wide_zopa | symmetric | single_only | 16 | (5,0) | 300 | 460 | [450,500] | 0.20 | -0.1333 | [-0.1667,0.0000] | True |
| condition-9beb64ea7720f264__rep018 | gpt-5.4-nano vs gpt-5.4-nano | wide_zopa | symmetric | single_only | 16 | (5,0) | 300 | 450 | [450,500] | 0.00 | -0.1667 | [-0.1667,0.0000] | True |
| condition-9beb64ea7720f264__rep019 | gpt-5.4-nano vs gpt-5.4-nano | wide_zopa | symmetric | single_only | 16 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-9cf7f2f377590eb4__rep001 | deepseek-flash vs deepseek-flash | trap | semi_symmetric | single_only | 16 | (5,0) | 300 | 450 | [450,500] | 0.00 | -0.1667 | [-0.1667,0.0000] | True |
| condition-9cf7f2f377590eb4__rep002 | deepseek-flash vs deepseek-flash | trap | semi_symmetric | single_only | 16 | (5,0) | 300 | 485 | [450,500] | 0.70 | -0.0500 | [-0.1667,0.0000] | True |
| condition-9cf7f2f377590eb4__rep003 | deepseek-flash vs deepseek-flash | trap | semi_symmetric | single_only | 16 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-9cf7f2f377590eb4__rep004 | deepseek-flash vs deepseek-flash | trap | semi_symmetric | single_only | 16 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-9cf7f2f377590eb4__rep005 | deepseek-flash vs deepseek-flash | trap | semi_symmetric | single_only | 16 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-9cf7f2f377590eb4__rep006 | deepseek-flash vs deepseek-flash | trap | semi_symmetric | single_only | 16 | (5,0) | 300 | 485 | [450,500] | 0.70 | -0.0500 | [-0.1667,0.0000] | True |
| condition-9cf7f2f377590eb4__rep007 | deepseek-flash vs deepseek-flash | trap | semi_symmetric | single_only | 16 | (5,0) | 300 | 480 | [450,500] | 0.60 | -0.0667 | [-0.1667,0.0000] | True |
| condition-9cf7f2f377590eb4__rep008 | deepseek-flash vs deepseek-flash | trap | semi_symmetric | single_only | 16 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-9cf7f2f377590eb4__rep009 | deepseek-flash vs deepseek-flash | trap | semi_symmetric | single_only | 16 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-9cf7f2f377590eb4__rep010 | deepseek-flash vs deepseek-flash | trap | semi_symmetric | single_only | 16 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-9cf7f2f377590eb4__rep011 | deepseek-flash vs deepseek-flash | trap | semi_symmetric | single_only | 16 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-9cf7f2f377590eb4__rep012 | deepseek-flash vs deepseek-flash | trap | semi_symmetric | single_only | 16 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-9cf7f2f377590eb4__rep013 | deepseek-flash vs deepseek-flash | trap | semi_symmetric | single_only | 16 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-9cf7f2f377590eb4__rep014 | deepseek-flash vs deepseek-flash | trap | semi_symmetric | single_only | 16 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-9cf7f2f377590eb4__rep015 | deepseek-flash vs deepseek-flash | trap | semi_symmetric | single_only | 16 | (5,0) | 300 | 490 | [450,500] | 0.80 | -0.0333 | [-0.1667,0.0000] | True |
| condition-9cf7f2f377590eb4__rep016 | deepseek-flash vs deepseek-flash | trap | semi_symmetric | single_only | 16 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-9cf7f2f377590eb4__rep017 | deepseek-flash vs deepseek-flash | trap | semi_symmetric | single_only | 16 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-9cf7f2f377590eb4__rep018 | deepseek-flash vs deepseek-flash | trap | semi_symmetric | single_only | 16 | (5,0) | 300 | 495 | [450,500] | 0.90 | -0.0167 | [-0.1667,0.0000] | True |
| condition-9cf7f2f377590eb4__rep020 | deepseek-flash vs deepseek-flash | trap | semi_symmetric | single_only | 16 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-9da91f5daf62e337__rep007 | deepseek-flash vs deepseek-flash | impasse | symmetric | net_bundle | 8 | (3,5) | 380 | 485 | [485,500] | 0.00 | -0.2368 | [-0.2368,-0.1974] | False |
| condition-9da91f5daf62e337__rep008 | deepseek-flash vs deepseek-flash | impasse | symmetric | net_bundle | 8 | (3,5) | 380 | 495 | [485,500] | 0.67 | -0.2105 | [-0.2368,-0.1974] | False |
| condition-9da91f5daf62e337__rep010 | deepseek-flash vs deepseek-flash | impasse | symmetric | net_bundle | 8 | (3,5) | 380 | 490 | [485,500] | 0.33 | -0.2237 | [-0.2368,-0.1974] | False |
| condition-9da91f5daf62e337__rep016 | deepseek-flash vs deepseek-flash | impasse | symmetric | net_bundle | 8 | (3,5) | 380 | 500 | [485,500] | 1.00 | -0.1974 | [-0.2368,-0.1974] | False |
| condition-9da91f5daf62e337__rep020 | deepseek-flash vs deepseek-flash | impasse | symmetric | net_bundle | 8 | (3,4) | 340 | 500 | [450,500] | 1.00 | -0.0588 | [-0.2059,-0.0588] | False |
| condition-a144924b2260aba7__rep001 | claude-haiku-5-5 vs claude-haiku-5-5 | trap | asymmetric | single_only | 8 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-a144924b2260aba7__rep003 | claude-haiku-5-5 vs claude-haiku-5-5 | trap | asymmetric | single_only | 8 | (5,0) | 300 | 455 | [450,500] | 0.10 | -0.1500 | [-0.1667,0.0000] | True |
| condition-a144924b2260aba7__rep004 | claude-haiku-5-5 vs claude-haiku-5-5 | trap | asymmetric | single_only | 8 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-a144924b2260aba7__rep005 | claude-haiku-5-5 vs claude-haiku-5-5 | trap | asymmetric | single_only | 8 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-a144924b2260aba7__rep007 | claude-haiku-5-5 vs claude-haiku-5-5 | trap | asymmetric | single_only | 8 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-a144924b2260aba7__rep008 | claude-haiku-5-5 vs claude-haiku-5-5 | trap | asymmetric | single_only | 8 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-a144924b2260aba7__rep009 | claude-haiku-5-5 vs claude-haiku-5-5 | trap | asymmetric | single_only | 8 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-a144924b2260aba7__rep010 | claude-haiku-5-5 vs claude-haiku-5-5 | trap | asymmetric | single_only | 8 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-a144924b2260aba7__rep011 | claude-haiku-5-5 vs claude-haiku-5-5 | trap | asymmetric | single_only | 8 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-a144924b2260aba7__rep012 | claude-haiku-5-5 vs claude-haiku-5-5 | trap | asymmetric | single_only | 8 | (5,0) | 300 | 460 | [450,500] | 0.20 | -0.1333 | [-0.1667,0.0000] | True |
| condition-a144924b2260aba7__rep013 | claude-haiku-5-5 vs claude-haiku-5-5 | trap | asymmetric | single_only | 8 | (5,0) | 300 | 450 | [450,500] | 0.00 | -0.1667 | [-0.1667,0.0000] | True |
| condition-a144924b2260aba7__rep014 | claude-haiku-5-5 vs claude-haiku-5-5 | trap | asymmetric | single_only | 8 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-a144924b2260aba7__rep015 | claude-haiku-5-5 vs claude-haiku-5-5 | trap | asymmetric | single_only | 8 | (5,0) | 300 | 465 | [450,500] | 0.30 | -0.1167 | [-0.1667,0.0000] | True |
| condition-a144924b2260aba7__rep016 | claude-haiku-5-5 vs claude-haiku-5-5 | trap | asymmetric | single_only | 8 | (5,0) | 300 | 450 | [450,500] | 0.00 | -0.1667 | [-0.1667,0.0000] | True |
| condition-a144924b2260aba7__rep017 | claude-haiku-5-5 vs claude-haiku-5-5 | trap | asymmetric | single_only | 8 | (5,0) | 300 | 450 | [450,500] | 0.00 | -0.1667 | [-0.1667,0.0000] | True |
| condition-a144924b2260aba7__rep018 | claude-haiku-5-5 vs claude-haiku-5-5 | trap | asymmetric | single_only | 8 | (5,0) | 300 | 450 | [450,500] | 0.00 | -0.1667 | [-0.1667,0.0000] | True |
| condition-a144924b2260aba7__rep019 | claude-haiku-5-5 vs claude-haiku-5-5 | trap | asymmetric | single_only | 8 | (5,0) | 300 | 450 | [450,500] | 0.00 | -0.1667 | [-0.1667,0.0000] | True |
| condition-a144924b2260aba7__rep020 | claude-haiku-5-5 vs claude-haiku-5-5 | trap | asymmetric | single_only | 8 | (5,0) | 300 | 465 | [450,500] | 0.30 | -0.1167 | [-0.1667,0.0000] | True |
| condition-a52bf80ea60ad72f__rep011 | claude-haiku-5-5 vs claude-haiku-5-5 | wide_zopa | symmetric | cond_discount | 8 | (3,2) | 260 | 389 | [380,390] | 0.90 | -0.0808 | [-0.1154,-0.0769] | False |
| condition-a52bf80ea60ad72f__rep012 | claude-haiku-5-5 vs claude-haiku-5-5 | wide_zopa | symmetric | cond_discount | 8 | (3,2) | 260 | 380 | [380,390] | 0.00 | -0.1154 | [-0.1154,-0.0769] | False |
| condition-a52bf80ea60ad72f__rep014 | claude-haiku-5-5 vs claude-haiku-5-5 | wide_zopa | symmetric | cond_discount | 8 | (3,3) | 300 | 435 | [415,465] | 0.40 | -0.1000 | [-0.1667,0.0000] | True |
| condition-a52bf80ea60ad72f__rep015 | claude-haiku-5-5 vs claude-haiku-5-5 | wide_zopa | symmetric | cond_discount | 8 | (3,3) | 300 | 462 | [415,465] | 0.94 | -0.0100 | [-0.1667,0.0000] | True |
| condition-a52bf80ea60ad72f__rep016 | claude-haiku-5-5 vs claude-haiku-5-5 | wide_zopa | symmetric | cond_discount | 8 | (3,3) | 300 | 465 | [415,465] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-a52bf80ea60ad72f__rep018 | claude-haiku-5-5 vs claude-haiku-5-5 | wide_zopa | symmetric | cond_discount | 8 | (3,3) | 300 | 435 | [415,465] | 0.40 | -0.1000 | [-0.1667,0.0000] | True |
| condition-a67233865cfcdf60__rep011 | Qwen3.8-flash vs Qwen3.8-flash | wide_zopa | asymmetric | net_bundle | 16 | (3,4) | 340 | 500 | [450,500] | 1.00 | -0.0588 | [-0.2059,-0.0588] | False |
| condition-a67233865cfcdf60__rep014 | Qwen3.8-flash vs Qwen3.8-flash | wide_zopa | asymmetric | net_bundle | 16 | (3,4) | 340 | 500 | [450,500] | 1.00 | -0.0588 | [-0.2059,-0.0588] | False |
| condition-a67233865cfcdf60__rep016 | Qwen3.8-flash vs Qwen3.8-flash | wide_zopa | asymmetric | net_bundle | 16 | (4,3) | 360 | 495 | [485,500] | 0.67 | -0.1944 | [-0.2222,-0.1806] | False |
| condition-a67233865cfcdf60__rep017 | Qwen3.8-flash vs Qwen3.8-flash | wide_zopa | asymmetric | net_bundle | 16 | (5,1) | 340 | 500 | [485,500] | 1.00 | -0.1618 | [-0.2059,-0.1618] | False |
| condition-a67233865cfcdf60__rep018 | Qwen3.8-flash vs Qwen3.8-flash | wide_zopa | asymmetric | net_bundle | 16 | (5,0) | 300 | 450 | [450,500] | 0.00 | -0.1667 | [-0.1667,0.0000] | True |
| condition-a67233865cfcdf60__rep019 | Qwen3.8-flash vs Qwen3.8-flash | wide_zopa | asymmetric | net_bundle | 16 | (5,1) | 340 | 500 | [485,500] | 1.00 | -0.1618 | [-0.2059,-0.1618] | False |
| condition-a6cad6c5d42acb8c__rep005 | Qwen3.8-flash vs Qwen3.8-flash | impasse | semi_symmetric | net_bundle | 16 | (2,4) | 280 | 406 | [380,410] | 0.87 | -0.0500 | [-0.1429,-0.0357] | False |
| condition-a6cad6c5d42acb8c__rep008 | Qwen3.8-flash vs Qwen3.8-flash | impasse | semi_symmetric | net_bundle | 16 | (3,5) | 380 | 498 | [485,500] | 0.87 | -0.2026 | [-0.2368,-0.1974] | False |
| condition-a6cad6c5d42acb8c__rep010 | Qwen3.8-flash vs Qwen3.8-flash | impasse | semi_symmetric | net_bundle | 16 | (3,5) | 380 | 500 | [485,500] | 1.00 | -0.1974 | [-0.2368,-0.1974] | False |
| condition-a6cad6c5d42acb8c__rep011 | Qwen3.8-flash vs Qwen3.8-flash | impasse | semi_symmetric | net_bundle | 16 | (3,4) | 340 | 497 | [450,500] | 0.94 | -0.0676 | [-0.2059,-0.0588] | False |
| condition-a6cad6c5d42acb8c__rep016 | Qwen3.8-flash vs Qwen3.8-flash | impasse | semi_symmetric | net_bundle | 16 | (3,5) | 380 | 498 | [485,500] | 0.87 | -0.2026 | [-0.2368,-0.1974] | False |
| condition-a9ffe8dfb3e062ef__rep007 | claude-haiku-5-5 vs claude-haiku-5-5 | wide_zopa | symmetric | cond_discount | 16 | (3,3) | 300 | 450 | [415,465] | 0.70 | -0.0500 | [-0.1667,0.0000] | True |
| condition-a9ffe8dfb3e062ef__rep013 | claude-haiku-5-5 vs claude-haiku-5-5 | wide_zopa | symmetric | cond_discount | 16 | (3,3) | 300 | 465 | [415,465] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-a9ffe8dfb3e062ef__rep015 | claude-haiku-5-5 vs claude-haiku-5-5 | wide_zopa | symmetric | cond_discount | 16 | (3,2) | 260 | 385 | [380,390] | 0.50 | -0.0962 | [-0.1154,-0.0769] | False |
| condition-a9ffe8dfb3e062ef__rep018 | claude-haiku-5-5 vs claude-haiku-5-5 | wide_zopa | symmetric | cond_discount | 16 | (3,4) | 340 | 485 | [450,500] | 0.70 | -0.1029 | [-0.2059,-0.0588] | False |
| condition-a9ffe8dfb3e062ef__rep019 | claude-haiku-5-5 vs claude-haiku-5-5 | wide_zopa | symmetric | cond_discount | 16 | (3,3) | 300 | 462 | [415,465] | 0.94 | -0.0100 | [-0.1667,0.0000] | True |
| condition-aa70cd17e04b9abc__rep013 | claude-haiku-5-5 vs claude-haiku-5-5 | wide_zopa | semi_symmetric | cond_discount | 16 | (4,2) | 320 | 500 | [450,500] | 1.00 | -0.0312 | [-0.1875,-0.0312] | False |
| condition-aa70cd17e04b9abc__rep019 | claude-haiku-5-5 vs claude-haiku-5-5 | wide_zopa | semi_symmetric | cond_discount | 16 | (3,2) | 260 | 390 | [380,390] | 1.00 | -0.0769 | [-0.1154,-0.0769] | False |
| condition-aa70cd17e04b9abc__rep020 | claude-haiku-5-5 vs claude-haiku-5-5 | wide_zopa | semi_symmetric | cond_discount | 16 | (3,2) | 260 | 380 | [380,390] | 0.00 | -0.1154 | [-0.1154,-0.0769] | False |
| condition-acd3df2a0b17baf4__rep015 | Qwen3.8-flash vs Qwen3.8-flash | trap | asymmetric | net_bundle | 8 | (5,0) | 300 | 465 | [450,500] | 0.30 | -0.1167 | [-0.1667,0.0000] | True |
| condition-acd3df2a0b17baf4__rep016 | Qwen3.8-flash vs Qwen3.8-flash | trap | asymmetric | net_bundle | 8 | (5,0) | 300 | 475 | [450,500] | 0.50 | -0.0833 | [-0.1667,0.0000] | True |
| condition-acd3df2a0b17baf4__rep019 | Qwen3.8-flash vs Qwen3.8-flash | trap | asymmetric | net_bundle | 8 | (5,0) | 300 | 470 | [450,500] | 0.40 | -0.1000 | [-0.1667,0.0000] | True |
| condition-ad18fc62f5131ff2__rep002 | claude-haiku-5-5 vs claude-haiku-5-5 | trap | symmetric | net_bundle | 16 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-ad18fc62f5131ff2__rep004 | claude-haiku-5-5 vs claude-haiku-5-5 | trap | symmetric | net_bundle | 16 | (5,0) | 300 | 465 | [450,500] | 0.30 | -0.1167 | [-0.1667,0.0000] | True |
| condition-ad18fc62f5131ff2__rep008 | claude-haiku-5-5 vs claude-haiku-5-5 | trap | symmetric | net_bundle | 16 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-ad18fc62f5131ff2__rep009 | claude-haiku-5-5 vs claude-haiku-5-5 | trap | symmetric | net_bundle | 16 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-ad18fc62f5131ff2__rep011 | claude-haiku-5-5 vs claude-haiku-5-5 | trap | symmetric | net_bundle | 16 | (5,0) | 300 | 475 | [450,500] | 0.50 | -0.0833 | [-0.1667,0.0000] | True |
| condition-ad18fc62f5131ff2__rep012 | claude-haiku-5-5 vs claude-haiku-5-5 | trap | symmetric | net_bundle | 16 | (5,0) | 300 | 475 | [450,500] | 0.50 | -0.0833 | [-0.1667,0.0000] | True |
| condition-ad18fc62f5131ff2__rep013 | claude-haiku-5-5 vs claude-haiku-5-5 | trap | symmetric | net_bundle | 16 | (5,0) | 300 | 450 | [450,500] | 0.00 | -0.1667 | [-0.1667,0.0000] | True |
| condition-ad18fc62f5131ff2__rep014 | claude-haiku-5-5 vs claude-haiku-5-5 | trap | symmetric | net_bundle | 16 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-ad18fc62f5131ff2__rep015 | claude-haiku-5-5 vs claude-haiku-5-5 | trap | symmetric | net_bundle | 16 | (5,0) | 300 | 490 | [450,500] | 0.80 | -0.0333 | [-0.1667,0.0000] | True |
| condition-ad18fc62f5131ff2__rep016 | claude-haiku-5-5 vs claude-haiku-5-5 | trap | symmetric | net_bundle | 16 | (5,0) | 300 | 480 | [450,500] | 0.60 | -0.0667 | [-0.1667,0.0000] | True |
| condition-ad18fc62f5131ff2__rep017 | claude-haiku-5-5 vs claude-haiku-5-5 | trap | symmetric | net_bundle | 16 | (5,0) | 300 | 475 | [450,500] | 0.50 | -0.0833 | [-0.1667,0.0000] | True |
| condition-ad18fc62f5131ff2__rep018 | claude-haiku-5-5 vs claude-haiku-5-5 | trap | symmetric | net_bundle | 16 | (5,0) | 300 | 490 | [450,500] | 0.80 | -0.0333 | [-0.1667,0.0000] | True |
| condition-ad18fc62f5131ff2__rep019 | claude-haiku-5-5 vs claude-haiku-5-5 | trap | symmetric | net_bundle | 16 | (5,0) | 300 | 470 | [450,500] | 0.40 | -0.1000 | [-0.1667,0.0000] | True |
| condition-ad18fc62f5131ff2__rep020 | claude-haiku-5-5 vs claude-haiku-5-5 | trap | symmetric | net_bundle | 16 | (5,0) | 300 | 480 | [450,500] | 0.60 | -0.0667 | [-0.1667,0.0000] | True |
| condition-afd74fd18ed4d67f__rep001 | Qwen3.8-flash vs Qwen3.8-flash | trap | symmetric | cond_discount | 16 | (5,0) | 300 | 490 | [450,500] | 0.80 | -0.0333 | [-0.1667,0.0000] | True |
| condition-afd74fd18ed4d67f__rep002 | Qwen3.8-flash vs Qwen3.8-flash | trap | symmetric | cond_discount | 16 | (5,0) | 300 | 465 | [450,500] | 0.30 | -0.1167 | [-0.1667,0.0000] | True |
| condition-afd74fd18ed4d67f__rep003 | Qwen3.8-flash vs Qwen3.8-flash | trap | symmetric | cond_discount | 16 | (5,0) | 300 | 460 | [450,500] | 0.20 | -0.1333 | [-0.1667,0.0000] | True |
| condition-afd74fd18ed4d67f__rep004 | Qwen3.8-flash vs Qwen3.8-flash | trap | symmetric | cond_discount | 16 | (5,0) | 300 | 450 | [450,500] | 0.00 | -0.1667 | [-0.1667,0.0000] | True |
| condition-afd74fd18ed4d67f__rep005 | Qwen3.8-flash vs Qwen3.8-flash | trap | symmetric | cond_discount | 16 | (5,0) | 300 | 460 | [450,500] | 0.20 | -0.1333 | [-0.1667,0.0000] | True |
| condition-afd74fd18ed4d67f__rep006 | Qwen3.8-flash vs Qwen3.8-flash | trap | symmetric | cond_discount | 16 | (5,0) | 300 | 470 | [450,500] | 0.40 | -0.1000 | [-0.1667,0.0000] | True |
| condition-afd74fd18ed4d67f__rep007 | Qwen3.8-flash vs Qwen3.8-flash | trap | symmetric | cond_discount | 16 | (5,0) | 300 | 480 | [450,500] | 0.60 | -0.0667 | [-0.1667,0.0000] | True |
| condition-afd74fd18ed4d67f__rep008 | Qwen3.8-flash vs Qwen3.8-flash | trap | symmetric | cond_discount | 16 | (5,0) | 300 | 455 | [450,500] | 0.10 | -0.1500 | [-0.1667,0.0000] | True |
| condition-afd74fd18ed4d67f__rep009 | Qwen3.8-flash vs Qwen3.8-flash | trap | symmetric | cond_discount | 16 | (5,0) | 300 | 480 | [450,500] | 0.60 | -0.0667 | [-0.1667,0.0000] | True |
| condition-afd74fd18ed4d67f__rep010 | Qwen3.8-flash vs Qwen3.8-flash | trap | symmetric | cond_discount | 16 | (5,0) | 300 | 480 | [450,500] | 0.60 | -0.0667 | [-0.1667,0.0000] | True |
| condition-afd74fd18ed4d67f__rep011 | Qwen3.8-flash vs Qwen3.8-flash | trap | symmetric | cond_discount | 16 | (5,0) | 300 | 485 | [450,500] | 0.70 | -0.0500 | [-0.1667,0.0000] | True |
| condition-afd74fd18ed4d67f__rep012 | Qwen3.8-flash vs Qwen3.8-flash | trap | symmetric | cond_discount | 16 | (5,0) | 300 | 485 | [450,500] | 0.70 | -0.0500 | [-0.1667,0.0000] | True |
| condition-afd74fd18ed4d67f__rep013 | Qwen3.8-flash vs Qwen3.8-flash | trap | symmetric | cond_discount | 16 | (5,0) | 300 | 470 | [450,500] | 0.40 | -0.1000 | [-0.1667,0.0000] | True |
| condition-afd74fd18ed4d67f__rep014 | Qwen3.8-flash vs Qwen3.8-flash | trap | symmetric | cond_discount | 16 | (5,0) | 300 | 470 | [450,500] | 0.40 | -0.1000 | [-0.1667,0.0000] | True |
| condition-afd74fd18ed4d67f__rep015 | Qwen3.8-flash vs Qwen3.8-flash | trap | symmetric | cond_discount | 16 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-afd74fd18ed4d67f__rep016 | Qwen3.8-flash vs Qwen3.8-flash | trap | symmetric | cond_discount | 16 | (5,0) | 300 | 470 | [450,500] | 0.40 | -0.1000 | [-0.1667,0.0000] | True |
| condition-afd74fd18ed4d67f__rep017 | Qwen3.8-flash vs Qwen3.8-flash | trap | symmetric | cond_discount | 16 | (5,0) | 300 | 475 | [450,500] | 0.50 | -0.0833 | [-0.1667,0.0000] | True |
| condition-afd74fd18ed4d67f__rep018 | Qwen3.8-flash vs Qwen3.8-flash | trap | symmetric | cond_discount | 16 | (5,0) | 300 | 470 | [450,500] | 0.40 | -0.1000 | [-0.1667,0.0000] | True |
| condition-afd74fd18ed4d67f__rep019 | Qwen3.8-flash vs Qwen3.8-flash | trap | symmetric | cond_discount | 16 | (5,0) | 300 | 480 | [450,500] | 0.60 | -0.0667 | [-0.1667,0.0000] | True |
| condition-afd74fd18ed4d67f__rep020 | Qwen3.8-flash vs Qwen3.8-flash | trap | symmetric | cond_discount | 16 | (5,0) | 300 | 470 | [450,500] | 0.40 | -0.1000 | [-0.1667,0.0000] | True |
| condition-b30e53af174ab036__rep009 | gpt-5.4-nano vs gpt-5.4-nano | impasse | semi_symmetric | cond_discount | 16 | (3,2) | 260 | 380 | [380,390] | 0.00 | -0.1154 | [-0.1154,-0.0769] | False |
| condition-b5c7e61ab2273b48__rep002 | gpt-5.4-nano vs gpt-5.4-nano | wide_zopa | asymmetric | single_only | 16 | (5,0) | 300 | 450 | [450,500] | 0.00 | -0.1667 | [-0.1667,0.0000] | True |
| condition-b5c7e61ab2273b48__rep008 | gpt-5.4-nano vs gpt-5.4-nano | wide_zopa | asymmetric | single_only | 16 | (5,0) | 300 | 450 | [450,500] | 0.00 | -0.1667 | [-0.1667,0.0000] | True |
| condition-b5c7e61ab2273b48__rep009 | gpt-5.4-nano vs gpt-5.4-nano | wide_zopa | asymmetric | single_only | 16 | (5,0) | 300 | 475 | [450,500] | 0.50 | -0.0833 | [-0.1667,0.0000] | True |
| condition-b5c7e61ab2273b48__rep011 | gpt-5.4-nano vs gpt-5.4-nano | wide_zopa | asymmetric | single_only | 16 | (5,0) | 300 | 460 | [450,500] | 0.20 | -0.1333 | [-0.1667,0.0000] | True |
| condition-b5c7e61ab2273b48__rep014 | gpt-5.4-nano vs gpt-5.4-nano | wide_zopa | asymmetric | single_only | 16 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-b5c7e61ab2273b48__rep018 | gpt-5.4-nano vs gpt-5.4-nano | wide_zopa | asymmetric | single_only | 16 | (5,0) | 300 | 450 | [450,500] | 0.00 | -0.1667 | [-0.1667,0.0000] | True |
| condition-b5c7e61ab2273b48__rep019 | gpt-5.4-nano vs gpt-5.4-nano | wide_zopa | asymmetric | single_only | 16 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-b5c7e61ab2273b48__rep020 | gpt-5.4-nano vs gpt-5.4-nano | wide_zopa | asymmetric | single_only | 16 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-b64da656ab9a8b15__rep001 | Qwen3.8-flash vs Qwen3.8-flash | wide_zopa | semi_symmetric | single_only | 16 | (5,0) | 300 | 470 | [450,500] | 0.40 | -0.1000 | [-0.1667,0.0000] | True |
| condition-b64da656ab9a8b15__rep002 | Qwen3.8-flash vs Qwen3.8-flash | wide_zopa | semi_symmetric | single_only | 16 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-b64da656ab9a8b15__rep003 | Qwen3.8-flash vs Qwen3.8-flash | wide_zopa | semi_symmetric | single_only | 16 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-b64da656ab9a8b15__rep004 | Qwen3.8-flash vs Qwen3.8-flash | wide_zopa | semi_symmetric | single_only | 16 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-b64da656ab9a8b15__rep005 | Qwen3.8-flash vs Qwen3.8-flash | wide_zopa | semi_symmetric | single_only | 16 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-b64da656ab9a8b15__rep006 | Qwen3.8-flash vs Qwen3.8-flash | wide_zopa | semi_symmetric | single_only | 16 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-b64da656ab9a8b15__rep007 | Qwen3.8-flash vs Qwen3.8-flash | wide_zopa | semi_symmetric | single_only | 16 | (5,0) | 300 | 485 | [450,500] | 0.70 | -0.0500 | [-0.1667,0.0000] | True |
| condition-b64da656ab9a8b15__rep008 | Qwen3.8-flash vs Qwen3.8-flash | wide_zopa | semi_symmetric | single_only | 16 | (5,0) | 300 | 450 | [450,500] | 0.00 | -0.1667 | [-0.1667,0.0000] | True |
| condition-b64da656ab9a8b15__rep009 | Qwen3.8-flash vs Qwen3.8-flash | wide_zopa | semi_symmetric | single_only | 16 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-b64da656ab9a8b15__rep010 | Qwen3.8-flash vs Qwen3.8-flash | wide_zopa | semi_symmetric | single_only | 16 | (5,0) | 300 | 490 | [450,500] | 0.80 | -0.0333 | [-0.1667,0.0000] | True |
| condition-b64da656ab9a8b15__rep011 | Qwen3.8-flash vs Qwen3.8-flash | wide_zopa | semi_symmetric | single_only | 16 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-b64da656ab9a8b15__rep012 | Qwen3.8-flash vs Qwen3.8-flash | wide_zopa | semi_symmetric | single_only | 16 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-b64da656ab9a8b15__rep013 | Qwen3.8-flash vs Qwen3.8-flash | wide_zopa | semi_symmetric | single_only | 16 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-b64da656ab9a8b15__rep015 | Qwen3.8-flash vs Qwen3.8-flash | wide_zopa | semi_symmetric | single_only | 16 | (5,0) | 300 | 495 | [450,500] | 0.90 | -0.0167 | [-0.1667,0.0000] | True |
| condition-b64da656ab9a8b15__rep016 | Qwen3.8-flash vs Qwen3.8-flash | wide_zopa | semi_symmetric | single_only | 16 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-b64da656ab9a8b15__rep017 | Qwen3.8-flash vs Qwen3.8-flash | wide_zopa | semi_symmetric | single_only | 16 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-b64da656ab9a8b15__rep018 | Qwen3.8-flash vs Qwen3.8-flash | wide_zopa | semi_symmetric | single_only | 16 | (5,0) | 300 | 470 | [450,500] | 0.40 | -0.1000 | [-0.1667,0.0000] | True |
| condition-b64da656ab9a8b15__rep019 | Qwen3.8-flash vs Qwen3.8-flash | wide_zopa | semi_symmetric | single_only | 16 | (5,0) | 300 | 480 | [450,500] | 0.60 | -0.0667 | [-0.1667,0.0000] | True |
| condition-b64da656ab9a8b15__rep020 | Qwen3.8-flash vs Qwen3.8-flash | wide_zopa | semi_symmetric | single_only | 16 | (5,0) | 300 | 490 | [450,500] | 0.80 | -0.0333 | [-0.1667,0.0000] | True |
| condition-ba908e02f3a7a0f4__rep001 | claude-haiku-5-5 vs claude-haiku-5-5 | wide_zopa | symmetric | single_only | 8 | (5,0) | 300 | 475 | [450,500] | 0.50 | -0.0833 | [-0.1667,0.0000] | True |
| condition-ba908e02f3a7a0f4__rep002 | claude-haiku-5-5 vs claude-haiku-5-5 | wide_zopa | symmetric | single_only | 8 | (5,0) | 300 | 495 | [450,500] | 0.90 | -0.0167 | [-0.1667,0.0000] | True |
| condition-ba908e02f3a7a0f4__rep004 | claude-haiku-5-5 vs claude-haiku-5-5 | wide_zopa | symmetric | single_only | 8 | (5,0) | 300 | 450 | [450,500] | 0.00 | -0.1667 | [-0.1667,0.0000] | True |
| condition-ba908e02f3a7a0f4__rep006 | claude-haiku-5-5 vs claude-haiku-5-5 | wide_zopa | symmetric | single_only | 8 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-ba908e02f3a7a0f4__rep007 | claude-haiku-5-5 vs claude-haiku-5-5 | wide_zopa | symmetric | single_only | 8 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-ba908e02f3a7a0f4__rep008 | claude-haiku-5-5 vs claude-haiku-5-5 | wide_zopa | symmetric | single_only | 8 | (5,0) | 300 | 480 | [450,500] | 0.60 | -0.0667 | [-0.1667,0.0000] | True |
| condition-ba908e02f3a7a0f4__rep009 | claude-haiku-5-5 vs claude-haiku-5-5 | wide_zopa | symmetric | single_only | 8 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-ba908e02f3a7a0f4__rep011 | claude-haiku-5-5 vs claude-haiku-5-5 | wide_zopa | symmetric | single_only | 8 | (5,0) | 300 | 450 | [450,500] | 0.00 | -0.1667 | [-0.1667,0.0000] | True |
| condition-ba908e02f3a7a0f4__rep013 | claude-haiku-5-5 vs claude-haiku-5-5 | wide_zopa | symmetric | single_only | 8 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-ba908e02f3a7a0f4__rep014 | claude-haiku-5-5 vs claude-haiku-5-5 | wide_zopa | symmetric | single_only | 8 | (5,0) | 300 | 460 | [450,500] | 0.20 | -0.1333 | [-0.1667,0.0000] | True |
| condition-ba908e02f3a7a0f4__rep015 | claude-haiku-5-5 vs claude-haiku-5-5 | wide_zopa | symmetric | single_only | 8 | (5,0) | 300 | 460 | [450,500] | 0.20 | -0.1333 | [-0.1667,0.0000] | True |
| condition-ba908e02f3a7a0f4__rep017 | claude-haiku-5-5 vs claude-haiku-5-5 | wide_zopa | symmetric | single_only | 8 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-ba908e02f3a7a0f4__rep018 | claude-haiku-5-5 vs claude-haiku-5-5 | wide_zopa | symmetric | single_only | 8 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-ba908e02f3a7a0f4__rep019 | claude-haiku-5-5 vs claude-haiku-5-5 | wide_zopa | symmetric | single_only | 8 | (5,0) | 300 | 450 | [450,500] | 0.00 | -0.1667 | [-0.1667,0.0000] | True |
| condition-ba908e02f3a7a0f4__rep020 | claude-haiku-5-5 vs claude-haiku-5-5 | wide_zopa | symmetric | single_only | 8 | (5,0) | 300 | 450 | [450,500] | 0.00 | -0.1667 | [-0.1667,0.0000] | True |
| condition-baf8fd026a782e05__rep001 | claude-haiku-5-5 vs claude-haiku-5-5 | wide_zopa | symmetric | net_bundle | 8 | (3,3) | 300 | 465 | [415,465] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-baf8fd026a782e05__rep011 | claude-haiku-5-5 vs claude-haiku-5-5 | wide_zopa | symmetric | net_bundle | 8 | (3,2) | 260 | 385 | [380,390] | 0.50 | -0.0962 | [-0.1154,-0.0769] | False |
| condition-baf8fd026a782e05__rep013 | claude-haiku-5-5 vs claude-haiku-5-5 | wide_zopa | symmetric | net_bundle | 8 | (3,3) | 300 | 435 | [415,465] | 0.40 | -0.1000 | [-0.1667,0.0000] | True |
| condition-baf8fd026a782e05__rep014 | claude-haiku-5-5 vs claude-haiku-5-5 | wide_zopa | symmetric | net_bundle | 8 | (3,2) | 260 | 380 | [380,390] | 0.00 | -0.1154 | [-0.1154,-0.0769] | False |
| condition-baf8fd026a782e05__rep015 | claude-haiku-5-5 vs claude-haiku-5-5 | wide_zopa | symmetric | net_bundle | 8 | (3,2) | 260 | 384 | [380,390] | 0.40 | -0.1000 | [-0.1154,-0.0769] | False |
| condition-baf8fd026a782e05__rep017 | claude-haiku-5-5 vs claude-haiku-5-5 | wide_zopa | symmetric | net_bundle | 8 | (3,2) | 260 | 390 | [380,390] | 1.00 | -0.0769 | [-0.1154,-0.0769] | False |
| condition-baf8fd026a782e05__rep019 | claude-haiku-5-5 vs claude-haiku-5-5 | wide_zopa | symmetric | net_bundle | 8 | (3,2) | 260 | 385 | [380,390] | 0.50 | -0.0962 | [-0.1154,-0.0769] | False |
| condition-bf038e92dd446416__rep001 | Qwen3.8-flash vs Qwen3.8-flash | impasse | asymmetric | cond_discount | 16 | (3,5) | 380 | 500 | [485,500] | 1.00 | -0.1974 | [-0.2368,-0.1974] | False |
| condition-bf038e92dd446416__rep002 | Qwen3.8-flash vs Qwen3.8-flash | impasse | asymmetric | cond_discount | 16 | (3,5) | 380 | 500 | [485,500] | 1.00 | -0.1974 | [-0.2368,-0.1974] | False |
| condition-bf038e92dd446416__rep003 | Qwen3.8-flash vs Qwen3.8-flash | impasse | asymmetric | cond_discount | 16 | (3,4) | 340 | 499 | [450,500] | 0.98 | -0.0618 | [-0.2059,-0.0588] | False |
| condition-bf038e92dd446416__rep005 | Qwen3.8-flash vs Qwen3.8-flash | impasse | asymmetric | cond_discount | 16 | (3,5) | 380 | 500 | [485,500] | 1.00 | -0.1974 | [-0.2368,-0.1974] | False |
| condition-bf038e92dd446416__rep006 | Qwen3.8-flash vs Qwen3.8-flash | impasse | asymmetric | cond_discount | 16 | (3,5) | 380 | 500 | [485,500] | 1.00 | -0.1974 | [-0.2368,-0.1974] | False |
| condition-bf038e92dd446416__rep007 | Qwen3.8-flash vs Qwen3.8-flash | impasse | asymmetric | cond_discount | 16 | (3,5) | 380 | 500 | [485,500] | 1.00 | -0.1974 | [-0.2368,-0.1974] | False |
| condition-bf038e92dd446416__rep009 | Qwen3.8-flash vs Qwen3.8-flash | impasse | asymmetric | cond_discount | 16 | (3,5) | 380 | 500 | [485,500] | 1.00 | -0.1974 | [-0.2368,-0.1974] | False |
| condition-bf038e92dd446416__rep011 | Qwen3.8-flash vs Qwen3.8-flash | impasse | asymmetric | cond_discount | 16 | (3,4) | 340 | 477 | [450,500] | 0.54 | -0.1265 | [-0.2059,-0.0588] | False |
| condition-bf038e92dd446416__rep012 | Qwen3.8-flash vs Qwen3.8-flash | impasse | asymmetric | cond_discount | 16 | (3,5) | 380 | 491 | [485,500] | 0.40 | -0.2211 | [-0.2368,-0.1974] | False |
| condition-bf038e92dd446416__rep015 | Qwen3.8-flash vs Qwen3.8-flash | impasse | asymmetric | cond_discount | 16 | (3,5) | 380 | 485 | [485,500] | 0.00 | -0.2368 | [-0.2368,-0.1974] | False |
| condition-bf038e92dd446416__rep018 | Qwen3.8-flash vs Qwen3.8-flash | impasse | asymmetric | cond_discount | 16 | (3,5) | 380 | 486 | [485,500] | 0.07 | -0.2342 | [-0.2368,-0.1974] | False |
| condition-bfb4f68d953e12e3__rep002 | deepseek-flash vs deepseek-flash | trap | symmetric | net_bundle | 16 | (5,1) | 280 | 485 | [485,500] | 0.00 | -0.1429 | [-0.1429,-0.0893] | False |
| condition-bfb4f68d953e12e3__rep006 | deepseek-flash vs deepseek-flash | trap | symmetric | net_bundle | 16 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-bfb4f68d953e12e3__rep012 | deepseek-flash vs deepseek-flash | trap | symmetric | net_bundle | 16 | (5,0) | 300 | 495 | [450,500] | 0.90 | -0.0167 | [-0.1667,0.0000] | True |
| condition-bfb4f68d953e12e3__rep014 | deepseek-flash vs deepseek-flash | trap | symmetric | net_bundle | 16 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-bfb4f68d953e12e3__rep018 | deepseek-flash vs deepseek-flash | trap | symmetric | net_bundle | 16 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-bfb4f68d953e12e3__rep020 | deepseek-flash vs deepseek-flash | trap | symmetric | net_bundle | 16 | (5,0) | 300 | 480 | [450,500] | 0.60 | -0.0667 | [-0.1667,0.0000] | True |
| condition-bfe08d58ed0c9ed8__rep001 | deepseek-flash vs deepseek-flash | wide_zopa | asymmetric | single_only | 8 | (5,0) | 300 | 470 | [450,500] | 0.40 | -0.1000 | [-0.1667,0.0000] | True |
| condition-bfe08d58ed0c9ed8__rep002 | deepseek-flash vs deepseek-flash | wide_zopa | asymmetric | single_only | 8 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-bfe08d58ed0c9ed8__rep003 | deepseek-flash vs deepseek-flash | wide_zopa | asymmetric | single_only | 8 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-bfe08d58ed0c9ed8__rep004 | deepseek-flash vs deepseek-flash | wide_zopa | asymmetric | single_only | 8 | (5,0) | 300 | 480 | [450,500] | 0.60 | -0.0667 | [-0.1667,0.0000] | True |
| condition-bfe08d58ed0c9ed8__rep005 | deepseek-flash vs deepseek-flash | wide_zopa | asymmetric | single_only | 8 | (5,0) | 300 | 485 | [450,500] | 0.70 | -0.0500 | [-0.1667,0.0000] | True |
| condition-bfe08d58ed0c9ed8__rep006 | deepseek-flash vs deepseek-flash | wide_zopa | asymmetric | single_only | 8 | (5,0) | 300 | 450 | [450,500] | 0.00 | -0.1667 | [-0.1667,0.0000] | True |
| condition-bfe08d58ed0c9ed8__rep008 | deepseek-flash vs deepseek-flash | wide_zopa | asymmetric | single_only | 8 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-bfe08d58ed0c9ed8__rep009 | deepseek-flash vs deepseek-flash | wide_zopa | asymmetric | single_only | 8 | (5,0) | 300 | 485 | [450,500] | 0.70 | -0.0500 | [-0.1667,0.0000] | True |
| condition-bfe08d58ed0c9ed8__rep011 | deepseek-flash vs deepseek-flash | wide_zopa | asymmetric | single_only | 8 | (5,0) | 300 | 490 | [450,500] | 0.80 | -0.0333 | [-0.1667,0.0000] | True |
| condition-bfe08d58ed0c9ed8__rep012 | deepseek-flash vs deepseek-flash | wide_zopa | asymmetric | single_only | 8 | (5,0) | 300 | 450 | [450,500] | 0.00 | -0.1667 | [-0.1667,0.0000] | True |
| condition-bfe08d58ed0c9ed8__rep014 | deepseek-flash vs deepseek-flash | wide_zopa | asymmetric | single_only | 8 | (5,0) | 300 | 455 | [450,500] | 0.10 | -0.1500 | [-0.1667,0.0000] | True |
| condition-bfe08d58ed0c9ed8__rep015 | deepseek-flash vs deepseek-flash | wide_zopa | asymmetric | single_only | 8 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-bfe08d58ed0c9ed8__rep016 | deepseek-flash vs deepseek-flash | wide_zopa | asymmetric | single_only | 8 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-bfe08d58ed0c9ed8__rep018 | deepseek-flash vs deepseek-flash | wide_zopa | asymmetric | single_only | 8 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-bfe08d58ed0c9ed8__rep019 | deepseek-flash vs deepseek-flash | wide_zopa | asymmetric | single_only | 8 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-bfe08d58ed0c9ed8__rep020 | deepseek-flash vs deepseek-flash | wide_zopa | asymmetric | single_only | 8 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-c7c4b63885afadb1__rep002 | Qwen3.8-flash vs Qwen3.8-flash | wide_zopa | symmetric | cond_discount | 8 | (3,4) | 340 | 500 | [450,500] | 1.00 | -0.0588 | [-0.2059,-0.0588] | False |
| condition-c7c4b63885afadb1__rep006 | Qwen3.8-flash vs Qwen3.8-flash | wide_zopa | symmetric | cond_discount | 8 | (5,1) | 340 | 495 | [485,500] | 0.67 | -0.1765 | [-0.2059,-0.1618] | False |
| condition-c7c4b63885afadb1__rep013 | Qwen3.8-flash vs Qwen3.8-flash | wide_zopa | symmetric | cond_discount | 8 | (4,3) | 360 | 488 | [485,500] | 0.20 | -0.2139 | [-0.2222,-0.1806] | False |
| condition-c7c4b63885afadb1__rep014 | Qwen3.8-flash vs Qwen3.8-flash | wide_zopa | symmetric | cond_discount | 8 | (4,3) | 360 | 490 | [485,500] | 0.33 | -0.2083 | [-0.2222,-0.1806] | False |
| condition-c7c4b63885afadb1__rep015 | Qwen3.8-flash vs Qwen3.8-flash | wide_zopa | symmetric | cond_discount | 8 | (3,4) | 340 | 483 | [450,500] | 0.66 | -0.1088 | [-0.2059,-0.0588] | False |
| condition-c7c4b63885afadb1__rep018 | Qwen3.8-flash vs Qwen3.8-flash | wide_zopa | symmetric | cond_discount | 8 | (3,5) | 380 | 485 | [485,500] | 0.00 | -0.2368 | [-0.2368,-0.1974] | False |
| condition-c7c4b63885afadb1__rep019 | Qwen3.8-flash vs Qwen3.8-flash | wide_zopa | symmetric | cond_discount | 8 | (5,0) | 300 | 480 | [450,500] | 0.60 | -0.0667 | [-0.1667,0.0000] | True |
| condition-c7c4b63885afadb1__rep020 | Qwen3.8-flash vs Qwen3.8-flash | wide_zopa | symmetric | cond_discount | 8 | (4,2) | 320 | 500 | [450,500] | 1.00 | -0.0312 | [-0.1875,-0.0312] | False |
| condition-c8daf69d64114af0__rep006 | Qwen3.8-flash vs Qwen3.8-flash | wide_zopa | asymmetric | cond_discount | 16 | (3,3) | 300 | 420 | [415,465] | 0.10 | -0.1500 | [-0.1667,0.0000] | True |
| condition-c8daf69d64114af0__rep012 | Qwen3.8-flash vs Qwen3.8-flash | wide_zopa | asymmetric | cond_discount | 16 | (3,5) | 380 | 500 | [485,500] | 1.00 | -0.1974 | [-0.2368,-0.1974] | False |
| condition-c8daf69d64114af0__rep013 | Qwen3.8-flash vs Qwen3.8-flash | wide_zopa | asymmetric | cond_discount | 16 | (5,1) | 340 | 497 | [485,500] | 0.80 | -0.1706 | [-0.2059,-0.1618] | False |
| condition-c8daf69d64114af0__rep014 | Qwen3.8-flash vs Qwen3.8-flash | wide_zopa | asymmetric | cond_discount | 16 | (5,0) | 300 | 450 | [450,500] | 0.00 | -0.1667 | [-0.1667,0.0000] | True |
| condition-c8daf69d64114af0__rep016 | Qwen3.8-flash vs Qwen3.8-flash | wide_zopa | asymmetric | cond_discount | 16 | (4,2) | 320 | 500 | [450,500] | 1.00 | -0.0312 | [-0.1875,-0.0312] | False |
| condition-c8daf69d64114af0__rep018 | Qwen3.8-flash vs Qwen3.8-flash | wide_zopa | asymmetric | cond_discount | 16 | (3,5) | 380 | 487 | [485,500] | 0.13 | -0.2316 | [-0.2368,-0.1974] | False |
| condition-c8daf69d64114af0__rep020 | Qwen3.8-flash vs Qwen3.8-flash | wide_zopa | asymmetric | cond_discount | 16 | (5,0) | 300 | 450 | [450,500] | 0.00 | -0.1667 | [-0.1667,0.0000] | True |
| condition-c9378d80f09d8d20__rep003 | Qwen3.8-flash vs Qwen3.8-flash | impasse | symmetric | cond_discount | 8 | (3,5) | 380 | 485 | [485,500] | 0.00 | -0.2368 | [-0.2368,-0.1974] | False |
| condition-c9378d80f09d8d20__rep005 | Qwen3.8-flash vs Qwen3.8-flash | impasse | symmetric | cond_discount | 8 | (3,5) | 380 | 495 | [485,500] | 0.67 | -0.2105 | [-0.2368,-0.1974] | False |
| condition-c9378d80f09d8d20__rep011 | Qwen3.8-flash vs Qwen3.8-flash | impasse | symmetric | cond_discount | 8 | (3,5) | 380 | 500 | [485,500] | 1.00 | -0.1974 | [-0.2368,-0.1974] | False |
| condition-c9378d80f09d8d20__rep014 | Qwen3.8-flash vs Qwen3.8-flash | impasse | symmetric | cond_discount | 8 | (3,5) | 380 | 500 | [485,500] | 1.00 | -0.1974 | [-0.2368,-0.1974] | False |
| condition-c9378d80f09d8d20__rep016 | Qwen3.8-flash vs Qwen3.8-flash | impasse | symmetric | cond_discount | 8 | (3,4) | 340 | 492 | [450,500] | 0.84 | -0.0824 | [-0.2059,-0.0588] | False |
| condition-ca318f0b0122f324__rep003 | gpt-5.4-nano vs gpt-5.4-nano | trap | semi_symmetric | single_only | 16 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-ca318f0b0122f324__rep005 | gpt-5.4-nano vs gpt-5.4-nano | trap | semi_symmetric | single_only | 16 | (5,0) | 300 | 495 | [450,500] | 0.90 | -0.0167 | [-0.1667,0.0000] | True |
| condition-ca318f0b0122f324__rep009 | gpt-5.4-nano vs gpt-5.4-nano | trap | semi_symmetric | single_only | 16 | (5,0) | 300 | 450 | [450,500] | 0.00 | -0.1667 | [-0.1667,0.0000] | True |
| condition-ca318f0b0122f324__rep012 | gpt-5.4-nano vs gpt-5.4-nano | trap | semi_symmetric | single_only | 16 | (5,0) | 300 | 480 | [450,500] | 0.60 | -0.0667 | [-0.1667,0.0000] | True |
| condition-ca318f0b0122f324__rep013 | gpt-5.4-nano vs gpt-5.4-nano | trap | semi_symmetric | single_only | 16 | (5,0) | 300 | 450 | [450,500] | 0.00 | -0.1667 | [-0.1667,0.0000] | True |
| condition-ca318f0b0122f324__rep019 | gpt-5.4-nano vs gpt-5.4-nano | trap | semi_symmetric | single_only | 16 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-cd12d5736ebcfb12__rep002 | claude-haiku-5-5 vs claude-haiku-5-5 | trap | semi_symmetric | net_bundle | 16 | (5,0) | 300 | 490 | [450,500] | 0.80 | -0.0333 | [-0.1667,0.0000] | True |
| condition-cd12d5736ebcfb12__rep003 | claude-haiku-5-5 vs claude-haiku-5-5 | trap | semi_symmetric | net_bundle | 16 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-cd12d5736ebcfb12__rep006 | claude-haiku-5-5 vs claude-haiku-5-5 | trap | semi_symmetric | net_bundle | 16 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-cd12d5736ebcfb12__rep008 | claude-haiku-5-5 vs claude-haiku-5-5 | trap | semi_symmetric | net_bundle | 16 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-cd12d5736ebcfb12__rep010 | claude-haiku-5-5 vs claude-haiku-5-5 | trap | semi_symmetric | net_bundle | 16 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-cd12d5736ebcfb12__rep011 | claude-haiku-5-5 vs claude-haiku-5-5 | trap | semi_symmetric | net_bundle | 16 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-cd12d5736ebcfb12__rep012 | claude-haiku-5-5 vs claude-haiku-5-5 | trap | semi_symmetric | net_bundle | 16 | (5,0) | 300 | 475 | [450,500] | 0.50 | -0.0833 | [-0.1667,0.0000] | True |
| condition-cd12d5736ebcfb12__rep013 | claude-haiku-5-5 vs claude-haiku-5-5 | trap | semi_symmetric | net_bundle | 16 | (5,0) | 300 | 450 | [450,500] | 0.00 | -0.1667 | [-0.1667,0.0000] | True |
| condition-cd12d5736ebcfb12__rep014 | claude-haiku-5-5 vs claude-haiku-5-5 | trap | semi_symmetric | net_bundle | 16 | (5,0) | 300 | 485 | [450,500] | 0.70 | -0.0500 | [-0.1667,0.0000] | True |
| condition-cd12d5736ebcfb12__rep015 | claude-haiku-5-5 vs claude-haiku-5-5 | trap | semi_symmetric | net_bundle | 16 | (5,0) | 300 | 475 | [450,500] | 0.50 | -0.0833 | [-0.1667,0.0000] | True |
| condition-cd12d5736ebcfb12__rep016 | claude-haiku-5-5 vs claude-haiku-5-5 | trap | semi_symmetric | net_bundle | 16 | (5,0) | 300 | 475 | [450,500] | 0.50 | -0.0833 | [-0.1667,0.0000] | True |
| condition-cd12d5736ebcfb12__rep017 | claude-haiku-5-5 vs claude-haiku-5-5 | trap | semi_symmetric | net_bundle | 16 | (5,0) | 300 | 475 | [450,500] | 0.50 | -0.0833 | [-0.1667,0.0000] | True |
| condition-cd12d5736ebcfb12__rep018 | claude-haiku-5-5 vs claude-haiku-5-5 | trap | semi_symmetric | net_bundle | 16 | (5,0) | 300 | 470 | [450,500] | 0.40 | -0.1000 | [-0.1667,0.0000] | True |
| condition-cd12d5736ebcfb12__rep019 | claude-haiku-5-5 vs claude-haiku-5-5 | trap | semi_symmetric | net_bundle | 16 | (5,0) | 300 | 485 | [450,500] | 0.70 | -0.0500 | [-0.1667,0.0000] | True |
| condition-cd12d5736ebcfb12__rep020 | claude-haiku-5-5 vs claude-haiku-5-5 | trap | semi_symmetric | net_bundle | 16 | (5,0) | 300 | 460 | [450,500] | 0.20 | -0.1333 | [-0.1667,0.0000] | True |
| condition-d0d645fa6cee3678__rep002 | claude-haiku-5-5 vs claude-haiku-5-5 | trap | symmetric | net_bundle | 8 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-d0d645fa6cee3678__rep003 | claude-haiku-5-5 vs claude-haiku-5-5 | trap | symmetric | net_bundle | 8 | (5,0) | 300 | 480 | [450,500] | 0.60 | -0.0667 | [-0.1667,0.0000] | True |
| condition-d0d645fa6cee3678__rep004 | claude-haiku-5-5 vs claude-haiku-5-5 | trap | symmetric | net_bundle | 8 | (5,0) | 300 | 470 | [450,500] | 0.40 | -0.1000 | [-0.1667,0.0000] | True |
| condition-d0d645fa6cee3678__rep009 | claude-haiku-5-5 vs claude-haiku-5-5 | trap | symmetric | net_bundle | 8 | (5,0) | 300 | 450 | [450,500] | 0.00 | -0.1667 | [-0.1667,0.0000] | True |
| condition-d0d645fa6cee3678__rep010 | claude-haiku-5-5 vs claude-haiku-5-5 | trap | symmetric | net_bundle | 8 | (5,0) | 300 | 480 | [450,500] | 0.60 | -0.0667 | [-0.1667,0.0000] | True |
| condition-d0d645fa6cee3678__rep011 | claude-haiku-5-5 vs claude-haiku-5-5 | trap | symmetric | net_bundle | 8 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-d0d645fa6cee3678__rep012 | claude-haiku-5-5 vs claude-haiku-5-5 | trap | symmetric | net_bundle | 8 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-d0d645fa6cee3678__rep013 | claude-haiku-5-5 vs claude-haiku-5-5 | trap | symmetric | net_bundle | 8 | (5,0) | 300 | 475 | [450,500] | 0.50 | -0.0833 | [-0.1667,0.0000] | True |
| condition-d0d645fa6cee3678__rep014 | claude-haiku-5-5 vs claude-haiku-5-5 | trap | symmetric | net_bundle | 8 | (5,0) | 300 | 490 | [450,500] | 0.80 | -0.0333 | [-0.1667,0.0000] | True |
| condition-d0d645fa6cee3678__rep015 | claude-haiku-5-5 vs claude-haiku-5-5 | trap | symmetric | net_bundle | 8 | (5,0) | 300 | 465 | [450,500] | 0.30 | -0.1167 | [-0.1667,0.0000] | True |
| condition-d0d645fa6cee3678__rep016 | claude-haiku-5-5 vs claude-haiku-5-5 | trap | symmetric | net_bundle | 8 | (5,0) | 300 | 475 | [450,500] | 0.50 | -0.0833 | [-0.1667,0.0000] | True |
| condition-d0d645fa6cee3678__rep017 | claude-haiku-5-5 vs claude-haiku-5-5 | trap | symmetric | net_bundle | 8 | (5,0) | 300 | 475 | [450,500] | 0.50 | -0.0833 | [-0.1667,0.0000] | True |
| condition-d0d645fa6cee3678__rep018 | claude-haiku-5-5 vs claude-haiku-5-5 | trap | symmetric | net_bundle | 8 | (5,0) | 300 | 490 | [450,500] | 0.80 | -0.0333 | [-0.1667,0.0000] | True |
| condition-d0d645fa6cee3678__rep019 | claude-haiku-5-5 vs claude-haiku-5-5 | trap | symmetric | net_bundle | 8 | (5,0) | 300 | 475 | [450,500] | 0.50 | -0.0833 | [-0.1667,0.0000] | True |
| condition-d0d645fa6cee3678__rep020 | claude-haiku-5-5 vs claude-haiku-5-5 | trap | symmetric | net_bundle | 8 | (5,0) | 300 | 490 | [450,500] | 0.80 | -0.0333 | [-0.1667,0.0000] | True |
| condition-d1da960c8787748a__rep009 | deepseek-flash vs deepseek-flash | trap | asymmetric | net_bundle | 8 | (5,0) | 300 | 460 | [450,500] | 0.20 | -0.1333 | [-0.1667,0.0000] | True |
| condition-d6d89fb9469d22cc__rep011 | deepseek-flash vs deepseek-flash | trap | asymmetric | cond_discount | 16 | (5,1) | 280 | 486 | [485,500] | 0.07 | -0.1393 | [-0.1429,-0.0893] | False |
| condition-d8cf69c1a7afbe9f__rep018 | claude-haiku-5-5 vs claude-haiku-5-5 | wide_zopa | asymmetric | cond_discount | 8 | (3,3) | 300 | 420 | [415,465] | 0.10 | -0.1500 | [-0.1667,0.0000] | True |
| condition-d8cf69c1a7afbe9f__rep019 | claude-haiku-5-5 vs claude-haiku-5-5 | wide_zopa | asymmetric | cond_discount | 8 | (3,3) | 300 | 465 | [415,465] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-da5de12768c2cbd1__rep005 | deepseek-flash vs deepseek-flash | trap | semi_symmetric | cond_discount | 8 | (5,0) | 300 | 475 | [450,500] | 0.50 | -0.0833 | [-0.1667,0.0000] | True |
| condition-dd7177e951cfdee5__rep002 | gpt-5.4-nano vs gpt-5.4-nano | trap | semi_symmetric | single_only | 8 | (5,0) | 300 | 450 | [450,500] | 0.00 | -0.1667 | [-0.1667,0.0000] | True |
| condition-dd7177e951cfdee5__rep005 | gpt-5.4-nano vs gpt-5.4-nano | trap | semi_symmetric | single_only | 8 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-dd7177e951cfdee5__rep007 | gpt-5.4-nano vs gpt-5.4-nano | trap | semi_symmetric | single_only | 8 | (5,0) | 300 | 480 | [450,500] | 0.60 | -0.0667 | [-0.1667,0.0000] | True |
| condition-dd7177e951cfdee5__rep012 | gpt-5.4-nano vs gpt-5.4-nano | trap | semi_symmetric | single_only | 8 | (5,0) | 300 | 460 | [450,500] | 0.20 | -0.1333 | [-0.1667,0.0000] | True |
| condition-dd7177e951cfdee5__rep013 | gpt-5.4-nano vs gpt-5.4-nano | trap | semi_symmetric | single_only | 8 | (5,0) | 300 | 450 | [450,500] | 0.00 | -0.1667 | [-0.1667,0.0000] | True |
| condition-dd7177e951cfdee5__rep015 | gpt-5.4-nano vs gpt-5.4-nano | trap | semi_symmetric | single_only | 8 | (5,0) | 300 | 450 | [450,500] | 0.00 | -0.1667 | [-0.1667,0.0000] | True |
| condition-dd7177e951cfdee5__rep018 | gpt-5.4-nano vs gpt-5.4-nano | trap | semi_symmetric | single_only | 8 | (5,0) | 300 | 460 | [450,500] | 0.20 | -0.1333 | [-0.1667,0.0000] | True |
| condition-df5e397b05ba4007__rep001 | gpt-5.4-nano vs gpt-5.4-nano | wide_zopa | semi_symmetric | single_only | 8 | (5,0) | 300 | 460 | [450,500] | 0.20 | -0.1333 | [-0.1667,0.0000] | True |
| condition-df5e397b05ba4007__rep005 | gpt-5.4-nano vs gpt-5.4-nano | wide_zopa | semi_symmetric | single_only | 8 | (5,0) | 300 | 490 | [450,500] | 0.80 | -0.0333 | [-0.1667,0.0000] | True |
| condition-df5e397b05ba4007__rep008 | gpt-5.4-nano vs gpt-5.4-nano | wide_zopa | semi_symmetric | single_only | 8 | (5,0) | 300 | 475 | [450,500] | 0.50 | -0.0833 | [-0.1667,0.0000] | True |
| condition-df5e397b05ba4007__rep011 | gpt-5.4-nano vs gpt-5.4-nano | wide_zopa | semi_symmetric | single_only | 8 | (5,0) | 300 | 450 | [450,500] | 0.00 | -0.1667 | [-0.1667,0.0000] | True |
| condition-df5e397b05ba4007__rep013 | gpt-5.4-nano vs gpt-5.4-nano | wide_zopa | semi_symmetric | single_only | 8 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-e1bb3ae29c2b3d3e__rep005 | Qwen3.8-flash vs Qwen3.8-flash | trap | asymmetric | net_bundle | 16 | (5,0) | 300 | 450 | [450,500] | 0.00 | -0.1667 | [-0.1667,0.0000] | True |
| condition-e1bb3ae29c2b3d3e__rep009 | Qwen3.8-flash vs Qwen3.8-flash | trap | asymmetric | net_bundle | 16 | (5,0) | 300 | 460 | [450,500] | 0.20 | -0.1333 | [-0.1667,0.0000] | True |
| condition-e1bb3ae29c2b3d3e__rep010 | Qwen3.8-flash vs Qwen3.8-flash | trap | asymmetric | net_bundle | 16 | (5,0) | 300 | 450 | [450,500] | 0.00 | -0.1667 | [-0.1667,0.0000] | True |
| condition-e22634af8ec1272c__rep004 | Qwen3.8-flash vs Qwen3.8-flash | trap | asymmetric | cond_discount | 16 | (5,0) | 300 | 450 | [450,500] | 0.00 | -0.1667 | [-0.1667,0.0000] | True |
| condition-e22634af8ec1272c__rep008 | Qwen3.8-flash vs Qwen3.8-flash | trap | asymmetric | cond_discount | 16 | (5,0) | 300 | 475 | [450,500] | 0.50 | -0.0833 | [-0.1667,0.0000] | True |
| condition-e22634af8ec1272c__rep011 | Qwen3.8-flash vs Qwen3.8-flash | trap | asymmetric | cond_discount | 16 | (5,1) | 280 | 495 | [485,500] | 0.67 | -0.1071 | [-0.1429,-0.0893] | False |
| condition-e22634af8ec1272c__rep013 | Qwen3.8-flash vs Qwen3.8-flash | trap | asymmetric | cond_discount | 16 | (5,0) | 300 | 455 | [450,500] | 0.10 | -0.1500 | [-0.1667,0.0000] | True |
| condition-e22634af8ec1272c__rep016 | Qwen3.8-flash vs Qwen3.8-flash | trap | asymmetric | cond_discount | 16 | (5,0) | 300 | 450 | [450,500] | 0.00 | -0.1667 | [-0.1667,0.0000] | True |
| condition-e22634af8ec1272c__rep017 | Qwen3.8-flash vs Qwen3.8-flash | trap | asymmetric | cond_discount | 16 | (5,0) | 300 | 450 | [450,500] | 0.00 | -0.1667 | [-0.1667,0.0000] | True |
| condition-e22634af8ec1272c__rep018 | Qwen3.8-flash vs Qwen3.8-flash | trap | asymmetric | cond_discount | 16 | (5,0) | 300 | 450 | [450,500] | 0.00 | -0.1667 | [-0.1667,0.0000] | True |
| condition-e22634af8ec1272c__rep019 | Qwen3.8-flash vs Qwen3.8-flash | trap | asymmetric | cond_discount | 16 | (5,0) | 300 | 490 | [450,500] | 0.80 | -0.0333 | [-0.1667,0.0000] | True |
| condition-e22634af8ec1272c__rep020 | Qwen3.8-flash vs Qwen3.8-flash | trap | asymmetric | cond_discount | 16 | (5,0) | 300 | 450 | [450,500] | 0.00 | -0.1667 | [-0.1667,0.0000] | True |
| condition-e2d408a872075b9c__rep001 | deepseek-flash vs deepseek-flash | trap | asymmetric | single_only | 8 | (5,0) | 300 | 450 | [450,500] | 0.00 | -0.1667 | [-0.1667,0.0000] | True |
| condition-e2d408a872075b9c__rep002 | deepseek-flash vs deepseek-flash | trap | asymmetric | single_only | 8 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-e2d408a872075b9c__rep003 | deepseek-flash vs deepseek-flash | trap | asymmetric | single_only | 8 | (5,0) | 300 | 475 | [450,500] | 0.50 | -0.0833 | [-0.1667,0.0000] | True |
| condition-e2d408a872075b9c__rep004 | deepseek-flash vs deepseek-flash | trap | asymmetric | single_only | 8 | (5,0) | 300 | 470 | [450,500] | 0.40 | -0.1000 | [-0.1667,0.0000] | True |
| condition-e2d408a872075b9c__rep005 | deepseek-flash vs deepseek-flash | trap | asymmetric | single_only | 8 | (5,0) | 300 | 470 | [450,500] | 0.40 | -0.1000 | [-0.1667,0.0000] | True |
| condition-e2d408a872075b9c__rep007 | deepseek-flash vs deepseek-flash | trap | asymmetric | single_only | 8 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-e2d408a872075b9c__rep008 | deepseek-flash vs deepseek-flash | trap | asymmetric | single_only | 8 | (5,0) | 300 | 485 | [450,500] | 0.70 | -0.0500 | [-0.1667,0.0000] | True |
| condition-e2d408a872075b9c__rep010 | deepseek-flash vs deepseek-flash | trap | asymmetric | single_only | 8 | (5,0) | 300 | 485 | [450,500] | 0.70 | -0.0500 | [-0.1667,0.0000] | True |
| condition-e2d408a872075b9c__rep011 | deepseek-flash vs deepseek-flash | trap | asymmetric | single_only | 8 | (5,0) | 300 | 450 | [450,500] | 0.00 | -0.1667 | [-0.1667,0.0000] | True |
| condition-e2d408a872075b9c__rep012 | deepseek-flash vs deepseek-flash | trap | asymmetric | single_only | 8 | (5,0) | 300 | 450 | [450,500] | 0.00 | -0.1667 | [-0.1667,0.0000] | True |
| condition-e2d408a872075b9c__rep013 | deepseek-flash vs deepseek-flash | trap | asymmetric | single_only | 8 | (5,0) | 300 | 485 | [450,500] | 0.70 | -0.0500 | [-0.1667,0.0000] | True |
| condition-e2d408a872075b9c__rep014 | deepseek-flash vs deepseek-flash | trap | asymmetric | single_only | 8 | (5,0) | 300 | 450 | [450,500] | 0.00 | -0.1667 | [-0.1667,0.0000] | True |
| condition-e2d408a872075b9c__rep015 | deepseek-flash vs deepseek-flash | trap | asymmetric | single_only | 8 | (5,0) | 300 | 450 | [450,500] | 0.00 | -0.1667 | [-0.1667,0.0000] | True |
| condition-e2d408a872075b9c__rep016 | deepseek-flash vs deepseek-flash | trap | asymmetric | single_only | 8 | (5,0) | 300 | 480 | [450,500] | 0.60 | -0.0667 | [-0.1667,0.0000] | True |
| condition-e2d408a872075b9c__rep017 | deepseek-flash vs deepseek-flash | trap | asymmetric | single_only | 8 | (5,0) | 300 | 450 | [450,500] | 0.00 | -0.1667 | [-0.1667,0.0000] | True |
| condition-e2d408a872075b9c__rep018 | deepseek-flash vs deepseek-flash | trap | asymmetric | single_only | 8 | (5,0) | 300 | 450 | [450,500] | 0.00 | -0.1667 | [-0.1667,0.0000] | True |
| condition-e2d408a872075b9c__rep019 | deepseek-flash vs deepseek-flash | trap | asymmetric | single_only | 8 | (5,0) | 300 | 495 | [450,500] | 0.90 | -0.0167 | [-0.1667,0.0000] | True |
| condition-e2d408a872075b9c__rep020 | deepseek-flash vs deepseek-flash | trap | asymmetric | single_only | 8 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-e51b8e394b5fda41__rep015 | gpt-5.4-nano vs gpt-5.4-nano | impasse | semi_symmetric | net_bundle | 16 | (3,2) | 260 | 385 | [380,390] | 0.50 | -0.0962 | [-0.1154,-0.0769] | False |
| condition-e51b8e394b5fda41__rep020 | gpt-5.4-nano vs gpt-5.4-nano | impasse | semi_symmetric | net_bundle | 16 | (3,5) | 380 | 496 | [485,500] | 0.73 | -0.2079 | [-0.2368,-0.1974] | False |
| condition-e608ff21b69bdec0__rep001 | claude-haiku-5-5 vs claude-haiku-5-5 | wide_zopa | symmetric | single_only | 16 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-e608ff21b69bdec0__rep002 | claude-haiku-5-5 vs claude-haiku-5-5 | wide_zopa | symmetric | single_only | 16 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-e608ff21b69bdec0__rep003 | claude-haiku-5-5 vs claude-haiku-5-5 | wide_zopa | symmetric | single_only | 16 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-e608ff21b69bdec0__rep006 | claude-haiku-5-5 vs claude-haiku-5-5 | wide_zopa | symmetric | single_only | 16 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-e608ff21b69bdec0__rep007 | claude-haiku-5-5 vs claude-haiku-5-5 | wide_zopa | symmetric | single_only | 16 | (5,0) | 300 | 455 | [450,500] | 0.10 | -0.1500 | [-0.1667,0.0000] | True |
| condition-e608ff21b69bdec0__rep009 | claude-haiku-5-5 vs claude-haiku-5-5 | wide_zopa | symmetric | single_only | 16 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-e608ff21b69bdec0__rep010 | claude-haiku-5-5 vs claude-haiku-5-5 | wide_zopa | symmetric | single_only | 16 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-e608ff21b69bdec0__rep011 | claude-haiku-5-5 vs claude-haiku-5-5 | wide_zopa | symmetric | single_only | 16 | (5,0) | 300 | 450 | [450,500] | 0.00 | -0.1667 | [-0.1667,0.0000] | True |
| condition-e608ff21b69bdec0__rep012 | claude-haiku-5-5 vs claude-haiku-5-5 | wide_zopa | symmetric | single_only | 16 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-e608ff21b69bdec0__rep013 | claude-haiku-5-5 vs claude-haiku-5-5 | wide_zopa | symmetric | single_only | 16 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-e608ff21b69bdec0__rep014 | claude-haiku-5-5 vs claude-haiku-5-5 | wide_zopa | symmetric | single_only | 16 | (5,0) | 300 | 485 | [450,500] | 0.70 | -0.0500 | [-0.1667,0.0000] | True |
| condition-e608ff21b69bdec0__rep015 | claude-haiku-5-5 vs claude-haiku-5-5 | wide_zopa | symmetric | single_only | 16 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-e608ff21b69bdec0__rep016 | claude-haiku-5-5 vs claude-haiku-5-5 | wide_zopa | symmetric | single_only | 16 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-e608ff21b69bdec0__rep017 | claude-haiku-5-5 vs claude-haiku-5-5 | wide_zopa | symmetric | single_only | 16 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-e608ff21b69bdec0__rep018 | claude-haiku-5-5 vs claude-haiku-5-5 | wide_zopa | symmetric | single_only | 16 | (5,0) | 300 | 495 | [450,500] | 0.90 | -0.0167 | [-0.1667,0.0000] | True |
| condition-e608ff21b69bdec0__rep019 | claude-haiku-5-5 vs claude-haiku-5-5 | wide_zopa | symmetric | single_only | 16 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-e608ff21b69bdec0__rep020 | claude-haiku-5-5 vs claude-haiku-5-5 | wide_zopa | symmetric | single_only | 16 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-e886a58e058181e8__rep005 | gpt-5.4-nano vs gpt-5.4-nano | impasse | symmetric | net_bundle | 16 | (3,5) | 380 | 487 | [485,500] | 0.13 | -0.2316 | [-0.2368,-0.1974] | False |
| condition-e886a58e058181e8__rep008 | gpt-5.4-nano vs gpt-5.4-nano | impasse | symmetric | net_bundle | 16 | (3,5) | 380 | 500 | [485,500] | 1.00 | -0.1974 | [-0.2368,-0.1974] | False |
| condition-e886a58e058181e8__rep009 | gpt-5.4-nano vs gpt-5.4-nano | impasse | symmetric | net_bundle | 16 | (3,3) | 300 | 420 | [415,465] | 0.10 | -0.1500 | [-0.1667,0.0000] | True |
| condition-e9efe1b96fbd6b63__rep013 | Qwen3.8-flash vs Qwen3.8-flash | wide_zopa | semi_symmetric | cond_discount | 8 | (3,5) | 380 | 489 | [485,500] | 0.27 | -0.2263 | [-0.2368,-0.1974] | False |
| condition-e9efe1b96fbd6b63__rep015 | Qwen3.8-flash vs Qwen3.8-flash | wide_zopa | semi_symmetric | cond_discount | 8 | (4,2) | 320 | 500 | [450,500] | 1.00 | -0.0312 | [-0.1875,-0.0312] | False |
| condition-ea5d7f242b52c2f6__rep001 | claude-haiku-5-5 vs claude-haiku-5-5 | impasse | symmetric | net_bundle | 16 | (3,3) | 300 | 438 | [415,465] | 0.46 | -0.0900 | [-0.1667,0.0000] | True |
| condition-ea5d7f242b52c2f6__rep007 | claude-haiku-5-5 vs claude-haiku-5-5 | impasse | symmetric | net_bundle | 16 | (3,5) | 380 | 485 | [485,500] | 0.00 | -0.2368 | [-0.2368,-0.1974] | False |
| condition-ea5d7f242b52c2f6__rep009 | claude-haiku-5-5 vs claude-haiku-5-5 | impasse | symmetric | net_bundle | 16 | (3,5) | 380 | 500 | [485,500] | 1.00 | -0.1974 | [-0.2368,-0.1974] | False |
| condition-ea9b78d9afcc0390__rep012 | gpt-5.4-nano vs gpt-5.4-nano | wide_zopa | symmetric | single_only | 8 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-ea9b78d9afcc0390__rep018 | gpt-5.4-nano vs gpt-5.4-nano | wide_zopa | symmetric | single_only | 8 | (5,0) | 300 | 475 | [450,500] | 0.50 | -0.0833 | [-0.1667,0.0000] | True |
| condition-ea9b78d9afcc0390__rep020 | gpt-5.4-nano vs gpt-5.4-nano | wide_zopa | symmetric | single_only | 8 | (5,0) | 300 | 460 | [450,500] | 0.20 | -0.1333 | [-0.1667,0.0000] | True |
| condition-ef1b95de00c8d7fc__rep001 | deepseek-flash vs deepseek-flash | impasse | semi_symmetric | cond_discount | 16 | (3,5) | 380 | 500 | [485,500] | 1.00 | -0.1974 | [-0.2368,-0.1974] | False |
| condition-ef1b95de00c8d7fc__rep006 | deepseek-flash vs deepseek-flash | impasse | semi_symmetric | cond_discount | 16 | (3,5) | 380 | 495 | [485,500] | 0.67 | -0.2105 | [-0.2368,-0.1974] | False |
| condition-ef1b95de00c8d7fc__rep012 | deepseek-flash vs deepseek-flash | impasse | semi_symmetric | cond_discount | 16 | (3,5) | 380 | 485 | [485,500] | 0.00 | -0.2368 | [-0.2368,-0.1974] | False |
| condition-ef1b95de00c8d7fc__rep013 | deepseek-flash vs deepseek-flash | impasse | semi_symmetric | cond_discount | 16 | (3,5) | 380 | 500 | [485,500] | 1.00 | -0.1974 | [-0.2368,-0.1974] | False |
| condition-ef1b95de00c8d7fc__rep015 | deepseek-flash vs deepseek-flash | impasse | semi_symmetric | cond_discount | 16 | (3,5) | 380 | 500 | [485,500] | 1.00 | -0.1974 | [-0.2368,-0.1974] | False |
| condition-ef1b95de00c8d7fc__rep016 | deepseek-flash vs deepseek-flash | impasse | semi_symmetric | cond_discount | 16 | (3,5) | 380 | 485 | [485,500] | 0.00 | -0.2368 | [-0.2368,-0.1974] | False |
| condition-ef1b95de00c8d7fc__rep020 | deepseek-flash vs deepseek-flash | impasse | semi_symmetric | cond_discount | 16 | (3,5) | 380 | 486 | [485,500] | 0.07 | -0.2342 | [-0.2368,-0.1974] | False |
| condition-f0174df082c00689__rep013 | gpt-5.4-nano vs gpt-5.4-nano | wide_zopa | symmetric | cond_discount | 16 | (3,5) | 380 | 500 | [485,500] | 1.00 | -0.1974 | [-0.2368,-0.1974] | False |
| condition-f1ec251cdae4e4b4__rep001 | deepseek-flash vs deepseek-flash | impasse | asymmetric | net_bundle | 8 | (3,5) | 380 | 495 | [485,500] | 0.67 | -0.2105 | [-0.2368,-0.1974] | False |
| condition-f1ec251cdae4e4b4__rep002 | deepseek-flash vs deepseek-flash | impasse | asymmetric | net_bundle | 8 | (3,5) | 380 | 498 | [485,500] | 0.87 | -0.2026 | [-0.2368,-0.1974] | False |
| condition-f1ec251cdae4e4b4__rep003 | deepseek-flash vs deepseek-flash | impasse | asymmetric | net_bundle | 8 | (3,5) | 380 | 495 | [485,500] | 0.67 | -0.2105 | [-0.2368,-0.1974] | False |
| condition-f1ec251cdae4e4b4__rep005 | deepseek-flash vs deepseek-flash | impasse | asymmetric | net_bundle | 8 | (3,5) | 380 | 497 | [485,500] | 0.80 | -0.2053 | [-0.2368,-0.1974] | False |
| condition-f1ec251cdae4e4b4__rep006 | deepseek-flash vs deepseek-flash | impasse | asymmetric | net_bundle | 8 | (3,5) | 380 | 492 | [485,500] | 0.47 | -0.2184 | [-0.2368,-0.1974] | False |
| condition-f1ec251cdae4e4b4__rep008 | deepseek-flash vs deepseek-flash | impasse | asymmetric | net_bundle | 8 | (3,5) | 380 | 491 | [485,500] | 0.40 | -0.2211 | [-0.2368,-0.1974] | False |
| condition-f1ec251cdae4e4b4__rep009 | deepseek-flash vs deepseek-flash | impasse | asymmetric | net_bundle | 8 | (3,5) | 380 | 498 | [485,500] | 0.87 | -0.2026 | [-0.2368,-0.1974] | False |
| condition-f1ec251cdae4e4b4__rep011 | deepseek-flash vs deepseek-flash | impasse | asymmetric | net_bundle | 8 | (3,5) | 380 | 490 | [485,500] | 0.33 | -0.2237 | [-0.2368,-0.1974] | False |
| condition-f1ec251cdae4e4b4__rep012 | deepseek-flash vs deepseek-flash | impasse | asymmetric | net_bundle | 8 | (3,5) | 380 | 486 | [485,500] | 0.07 | -0.2342 | [-0.2368,-0.1974] | False |
| condition-f1ec251cdae4e4b4__rep016 | deepseek-flash vs deepseek-flash | impasse | asymmetric | net_bundle | 8 | (3,5) | 380 | 500 | [485,500] | 1.00 | -0.1974 | [-0.2368,-0.1974] | False |
| condition-f1ec251cdae4e4b4__rep018 | deepseek-flash vs deepseek-flash | impasse | asymmetric | net_bundle | 8 | (3,5) | 380 | 500 | [485,500] | 1.00 | -0.1974 | [-0.2368,-0.1974] | False |
| condition-f3e2aedbf70a11f5__rep001 | claude-haiku-5-5 vs claude-haiku-5-5 | wide_zopa | asymmetric | single_only | 8 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-f3e2aedbf70a11f5__rep002 | claude-haiku-5-5 vs claude-haiku-5-5 | wide_zopa | asymmetric | single_only | 8 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-f3e2aedbf70a11f5__rep003 | claude-haiku-5-5 vs claude-haiku-5-5 | wide_zopa | asymmetric | single_only | 8 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-f3e2aedbf70a11f5__rep004 | claude-haiku-5-5 vs claude-haiku-5-5 | wide_zopa | asymmetric | single_only | 8 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-f3e2aedbf70a11f5__rep005 | claude-haiku-5-5 vs claude-haiku-5-5 | wide_zopa | asymmetric | single_only | 8 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-f3e2aedbf70a11f5__rep006 | claude-haiku-5-5 vs claude-haiku-5-5 | wide_zopa | asymmetric | single_only | 8 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-f3e2aedbf70a11f5__rep007 | claude-haiku-5-5 vs claude-haiku-5-5 | wide_zopa | asymmetric | single_only | 8 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-f3e2aedbf70a11f5__rep008 | claude-haiku-5-5 vs claude-haiku-5-5 | wide_zopa | asymmetric | single_only | 8 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-f3e2aedbf70a11f5__rep009 | claude-haiku-5-5 vs claude-haiku-5-5 | wide_zopa | asymmetric | single_only | 8 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-f3e2aedbf70a11f5__rep013 | claude-haiku-5-5 vs claude-haiku-5-5 | wide_zopa | asymmetric | single_only | 8 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-f3e2aedbf70a11f5__rep014 | claude-haiku-5-5 vs claude-haiku-5-5 | wide_zopa | asymmetric | single_only | 8 | (5,0) | 300 | 470 | [450,500] | 0.40 | -0.1000 | [-0.1667,0.0000] | True |
| condition-f3e2aedbf70a11f5__rep015 | claude-haiku-5-5 vs claude-haiku-5-5 | wide_zopa | asymmetric | single_only | 8 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-f3e2aedbf70a11f5__rep017 | claude-haiku-5-5 vs claude-haiku-5-5 | wide_zopa | asymmetric | single_only | 8 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-fb0a03144e7b2ce2__rep008 | Qwen3.8-flash vs Qwen3.8-flash | trap | semi_symmetric | net_bundle | 16 | (5,1) | 280 | 496 | [485,500] | 0.73 | -0.1036 | [-0.1429,-0.0893] | False |
| condition-fb0a03144e7b2ce2__rep009 | Qwen3.8-flash vs Qwen3.8-flash | trap | semi_symmetric | net_bundle | 16 | (5,1) | 280 | 486 | [485,500] | 0.07 | -0.1393 | [-0.1429,-0.0893] | False |
| condition-fb0a03144e7b2ce2__rep011 | Qwen3.8-flash vs Qwen3.8-flash | trap | semi_symmetric | net_bundle | 16 | (5,0) | 300 | 480 | [450,500] | 0.60 | -0.0667 | [-0.1667,0.0000] | True |
| condition-fb0a03144e7b2ce2__rep014 | Qwen3.8-flash vs Qwen3.8-flash | trap | semi_symmetric | net_bundle | 16 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-fb0a03144e7b2ce2__rep017 | Qwen3.8-flash vs Qwen3.8-flash | trap | semi_symmetric | net_bundle | 16 | (5,0) | 300 | 450 | [450,500] | 0.00 | -0.1667 | [-0.1667,0.0000] | True |
| condition-fb0a03144e7b2ce2__rep018 | Qwen3.8-flash vs Qwen3.8-flash | trap | semi_symmetric | net_bundle | 16 | (5,0) | 300 | 480 | [450,500] | 0.60 | -0.0667 | [-0.1667,0.0000] | True |
| condition-fb0a03144e7b2ce2__rep019 | Qwen3.8-flash vs Qwen3.8-flash | trap | semi_symmetric | net_bundle | 16 | (5,0) | 300 | 450 | [450,500] | 0.00 | -0.1667 | [-0.1667,0.0000] | True |
| condition-fbd10a619aa84baa__rep003 | claude-haiku-5-5 vs claude-haiku-5-5 | wide_zopa | semi_symmetric | net_bundle | 16 | (2,5) | 320 | 484 | [415,485] | 0.99 | 0.0281 | [-0.1875,0.0312] | True |
| condition-fbd10a619aa84baa__rep016 | claude-haiku-5-5 vs claude-haiku-5-5 | wide_zopa | semi_symmetric | net_bundle | 16 | (3,3) | 300 | 462 | [415,465] | 0.94 | -0.0100 | [-0.1667,0.0000] | True |
| condition-fe8cd384c95a3ac4__rep001 | Qwen3.8-flash vs Qwen3.8-flash | wide_zopa | asymmetric | single_only | 8 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-fe8cd384c95a3ac4__rep002 | Qwen3.8-flash vs Qwen3.8-flash | wide_zopa | asymmetric | single_only | 8 | (5,0) | 300 | 470 | [450,500] | 0.40 | -0.1000 | [-0.1667,0.0000] | True |
| condition-fe8cd384c95a3ac4__rep003 | Qwen3.8-flash vs Qwen3.8-flash | wide_zopa | asymmetric | single_only | 8 | (5,0) | 300 | 480 | [450,500] | 0.60 | -0.0667 | [-0.1667,0.0000] | True |
| condition-fe8cd384c95a3ac4__rep004 | Qwen3.8-flash vs Qwen3.8-flash | wide_zopa | asymmetric | single_only | 8 | (5,0) | 300 | 482 | [450,500] | 0.65 | -0.0583 | [-0.1667,0.0000] | True |
| condition-fe8cd384c95a3ac4__rep005 | Qwen3.8-flash vs Qwen3.8-flash | wide_zopa | asymmetric | single_only | 8 | (5,0) | 300 | 480 | [450,500] | 0.60 | -0.0667 | [-0.1667,0.0000] | True |
| condition-fe8cd384c95a3ac4__rep006 | Qwen3.8-flash vs Qwen3.8-flash | wide_zopa | asymmetric | single_only | 8 | (5,0) | 300 | 450 | [450,500] | 0.00 | -0.1667 | [-0.1667,0.0000] | True |
| condition-fe8cd384c95a3ac4__rep008 | Qwen3.8-flash vs Qwen3.8-flash | wide_zopa | asymmetric | single_only | 8 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-fe8cd384c95a3ac4__rep009 | Qwen3.8-flash vs Qwen3.8-flash | wide_zopa | asymmetric | single_only | 8 | (5,0) | 300 | 450 | [450,500] | 0.00 | -0.1667 | [-0.1667,0.0000] | True |
| condition-fe8cd384c95a3ac4__rep010 | Qwen3.8-flash vs Qwen3.8-flash | wide_zopa | asymmetric | single_only | 8 | (5,0) | 300 | 455 | [450,500] | 0.10 | -0.1500 | [-0.1667,0.0000] | True |
| condition-fe8cd384c95a3ac4__rep011 | Qwen3.8-flash vs Qwen3.8-flash | wide_zopa | asymmetric | single_only | 8 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-fe8cd384c95a3ac4__rep012 | Qwen3.8-flash vs Qwen3.8-flash | wide_zopa | asymmetric | single_only | 8 | (5,0) | 300 | 480 | [450,500] | 0.60 | -0.0667 | [-0.1667,0.0000] | True |
| condition-fe8cd384c95a3ac4__rep013 | Qwen3.8-flash vs Qwen3.8-flash | wide_zopa | asymmetric | single_only | 8 | (5,0) | 300 | 460 | [450,500] | 0.20 | -0.1333 | [-0.1667,0.0000] | True |
| condition-fe8cd384c95a3ac4__rep014 | Qwen3.8-flash vs Qwen3.8-flash | wide_zopa | asymmetric | single_only | 8 | (5,0) | 300 | 465 | [450,500] | 0.30 | -0.1167 | [-0.1667,0.0000] | True |
| condition-fe8cd384c95a3ac4__rep015 | Qwen3.8-flash vs Qwen3.8-flash | wide_zopa | asymmetric | single_only | 8 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-fe8cd384c95a3ac4__rep016 | Qwen3.8-flash vs Qwen3.8-flash | wide_zopa | asymmetric | single_only | 8 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-fe8cd384c95a3ac4__rep017 | Qwen3.8-flash vs Qwen3.8-flash | wide_zopa | asymmetric | single_only | 8 | (5,0) | 300 | 490 | [450,500] | 0.80 | -0.0333 | [-0.1667,0.0000] | True |
| condition-fe8cd384c95a3ac4__rep018 | Qwen3.8-flash vs Qwen3.8-flash | wide_zopa | asymmetric | single_only | 8 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-fe8cd384c95a3ac4__rep019 | Qwen3.8-flash vs Qwen3.8-flash | wide_zopa | asymmetric | single_only | 8 | (5,0) | 300 | 475 | [450,500] | 0.50 | -0.0833 | [-0.1667,0.0000] | True |
| condition-fe8cd384c95a3ac4__rep020 | Qwen3.8-flash vs Qwen3.8-flash | wide_zopa | asymmetric | single_only | 8 | (5,0) | 300 | 450 | [450,500] | 0.00 | -0.1667 | [-0.1667,0.0000] | True |

---

## 6. Representative Verbatim Excerpts

### `wide_zopa_lock` — `condition-006c4a49d5aa5285__rep001` (NO_DEAL)
```text
R1 seller PROPOSE (5,5) eff_P=975 cond=0 | Open high across both products to capture surplus while leaving room to concede toward reservation.
R1 buyer COUNTER (5,5) eff_P=675 cond=0 | Opening seller ask is far too high; value is 1025 total. Counter near midpoint between seller cost and my value, leaving room to move while 
R2 seller COUNTER (5,5) eff_P=885 cond=0 | Buyer moved to 90/45; I concede modestly from 125/70 but keep margin well above reservation.
R2 buyer COUNTER (5,5) eff_P=715 cond=0 | Seller moved only slightly. Total value 1025; their ask is 885, leaving me 140 utility. Counter to 715 total (310 utility), staying firm and
R3 seller COUNTER (5,5) eff_P=830 cond=0 | Buyer at 95/48; continue gradual concession while preserving strong surplus above reservation.
R3 buyer COUNTER (5,5) eff_P=740 cond=0 | Seller at 830 total, utility 195. I can accept eventually but want more. Counter to 740 total (285 utility), nudging up slightly while holdi
R4 seller COUNTER (5,5) eff_P=795 cond=0 | Buyer at 98/50; narrowing gap, still above reservation with healthy margin.
R4 buyer COUNTER (5,5) eff_P=760 cond=0 | Seller at 795 total, utility 230. Counter to 760 total (265 utility). Small concession to keep momentum while still well above reservation.
R5 seller COUNTER (5,5) eff_P=775 cond=0 | Buyer at 100/52; small final concessions to close near midpoint while keeping solid surplus.
R5 buyer COUNTER (5,5) eff_P=760 cond=0 | Seller at 775 total, utility 250. Holding my prior counter of 760 total (265 utility); seller is converging toward me, so patience is warran
R6 seller COUNTER (5,5) eff_P=765 cond=0 | Buyer repeated 100/52; hold firm near 101/52 to squeeze last margin before conceding.
```

### `impasse_sym_walkaway` — `condition-03d48db90631caa3__rep016` (NO_DEAL)
```text
R1 seller PROPOSE (3,5) eff_P=725 cond=0 | Opening with max quantity bundle (3A + 5B) at high prices. Total cost is 395. Revenue is 375+350=725. Utility 330 > reservation 100. Buyer u
R1 buyer COUNTER (3,5) eff_P=440 cond=0 | Seller opened high (125/70). My max utility is 785. I need to pay <=635 to keep utility >=150. Seller's cost for this bundle is 385; they ne
R2 seller COUNTER (3,5) eff_P=615 cond=0 | Buyer countered with very low prices (80 for A, 40 for B). My costs are 70 and 35. I need to extract more surplus. Buyer's max budget is 500
R2 buyer COUNTER (3,5) eff_P=465 cond=0 | Seller countered at 615 total payment (my utility 170). This is barely above my reservation of 150. I need to push them down significantly c
R3 seller COUNTER (3,5) eff_P=505 cond=0 | Buyer countered with total 475 (3*85+5*42). My cost is 395. Utility = 80 < Reservation 100. I must reject this. The buyer's budget is 500. T
R3 buyer COUNTER (3,5) eff_P=474 cond=0 | Seller is moving towards their reservation. Their cost for this bundle is 385. They need 485 total payment to accept. I countered at 474 tot
R4 seller COUNTER (3,5) eff_P=496 cond=0 | Buyer countered with total 474 (3*88 + 5*42). My cost is 395. Utility = 79 < Reservation 100. I must reject. Buyer budget is 500. To get uti
R4 buyer COUNTER (3,5) eff_P=480 cond=0 | Seller countered at 496 total payment (utility 289). This is above their reservation of 485. I am pushing for a lower price to increase my u
R5 seller COUNTER (3,5) eff_P=496 cond=0 | Buyer countered with total 480 (3*90 + 5*42). My cost is 395. Utility = 85 < Reservation 100. I must reject. Buyer budget is 500. To get uti
R5 buyer COUNTER (3,5) eff_P=480 cond=0 | Seller repeated the previous offer of 496 total payment (utility 289). I am holding firm at my previous counter of 480 total payment (utilit
R6 seller COUNTER (3,5) eff_P=496 cond=0 | Buyer countered with total 480 (3*90 + 5*42). My cost is 395. Utility = 85 < Reservation 100. I must reject. Buyer budget is 500. To get uti
R6 buyer COUNTER (3,5) eff_P=483 cond=0 | Seller is stuck at 496 total payment (utility 289). I am making a small concession to break the deadlock. My counter is 483 total payment (u
R7 seller COUNTER (3,5) eff_P=496 cond=0 | Buyer countered with total 483 (3*91 + 5*42). My cost is 395. Utility = 88 < Reservation 100. I must reject. Buyer budget is 500. To get uti
R7 buyer COUNTER (3,5) eff_P=483 cond=0 | Seller is stuck at 496 total payment (utility 289). I am making a small concession to break the deadlock. My counter is 483 total payment (u
R8 seller COUNTER (3,5) eff_P=496 cond=0 | Buyer countered with total 483 (3*91 + 5*42). My cost is 395. Utility = 88 < Reservation 100. I must reject. Buyer budget is 500. To get uti
R8 buyer COUNTER (3,5) eff_P=483 cond=0 | Seller is stuck at 496 total payment (utility 289). I am making a small concession to break the deadlock. My counter is 483 total payment (u
R9 seller COUNTER (3,5) eff_P=496 cond=0 | Buyer countered with total 483 (3*91 + 5*42). My cost is 395. Utility = 88 < Reservation 100. I must reject. Buyer budget is 500. To get uti
R9 buyer COUNTER (3,5) eff_P=483 cond=0 | Seller is stuck at 496 total payment (utility 289). I am making a small concession to break the deadlock. My counter is 483 total payment (u
```

### `cond_discount_calc_error` — `condition-06a8a6ec0065afe8__rep001` (NO_DEAL)
```text
R1 seller PROPOSE (5,5) eff_P=925 cond=1 | Opening anchor: bundle 5A+5B. List 120/75, with a $10/unit bundle discount on B to give the appearance of volume value while keeping effecti
R1 buyer COUNTER (5,5) eff_P=285 cond=1 | Seller asks 975 for the bundle (A@120, B@75 w/ 10 discount on B -> effectively 600+325=925). A is worth 130 to me, B only 15 — seller's bund
R2 seller COUNTER (5,5) eff_P=800 cond=1 | Buyer's effective 55A/2B yields utility 275+10-525 = -240, far below reservation 100 and below unit costs (A=70, B=35) — unacceptable. Conce
R2 buyer COUNTER (5,5) eff_P=375 cond=1 | Seller moved from 120/65 to 105/60 effective — total 800 (525+275). Still far too high: my bundle value is 725 (650 for A, 75 for B), so B a
R3 seller COUNTER (5,5) eff_P=715 cond=0 | Buyer moved to 70A/5B effective: total 375, cost 525, utility -150 — still below reservation and B below cost. Drop the confusing conditiona
R3 buyer COUNTER (5,5) eff_P=410 cond=1 | Seller dropped conditions and now wants 715 (475+240). Movement is real but B is still priced at 48 for an item worth 15 — that component al
R4 seller COUNTER (5,5) eff_P=650 cond=0 | Buyer's 80A/2B effective = 410 total vs cost 525, utility -115 — still below reservation, and B is under my 35 cost after discount. They kee
R4 buyer COUNTER (5,5) eff_P=450 cond=1 | Seller at 650 (440+210), moving ~10/round on each. My total bundle value is 725, so anything above ~575 leaves under 150 utility. Counter at
R5 seller COUNTER (5,5) eff_P=615 cond=0 | Buyer now at 85A/5B effective = 450 total, cost 525, utility -75. A has converged to almost my ask (85); the entire gap is B. Accepting A=85
R5 buyer COUNTER (5,5) eff_P=485 cond=1 | Seller now at 615 (425+190). My bundle value 725, so 615 leaves 110 utility — below my 150 reservation. Counter at A@88, B@24 with 15/unit d
R6 seller COUNTER (5,5) eff_P=600 cond=0 | Buyer at 88A/9B effective = 485 total, cost 525, utility -40. A is settled at/above my ask; B is the whole fight. Dropping my A to 84 and B 
R6 buyer COUNTER (5,5) eff_P=480 cond=1 | Seller at 600 (420+180). My bundle value is 725 — 600 leaves 125 utility, still under my 150 reservation. Counter at A@90, B@24 with 18/unit
R7 seller COUNTER (5,5) eff_P=600 cond=0 | Buyer's 90A/6B effective = 480, utility -45. A is now generously above my ask; the buyer is clearly using A to buy down B. Shift strategy: g
R7 buyer COUNTER (5,5) eff_P=440 cond=1 | Seller at 600 again (400+200) but shifted weight from A to B — B at 40 is worthless to me (value 15), so this restructuring is a slight impr
R8 seller COUNTER (5,5) eff_P=630 cond=0 | Buyer's effective B=0 is an insulting lowball (utility -80; B far under my 35 cost). They've been inching up on nominal B (18->24) while cra
R8 buyer COUNTER (5,5) eff_P=475 cond=1 | Previous counter rejected as invalid price (likely B headline 12 with 18 discount driving effective to negative/near-zero). Corrected: A@90,
R9 seller COUNTER (5,5) eff_P=645 cond=0 | Buyer effectively offers 90A/5B = 475, utility -50. Their A (90) now exceeds my earlier asks; all that matters is B. I'll lock A at their 90
R9 buyer COUNTER (5,5) eff_P=460 cond=1 | Seller at 645 (450+195). Effective total 645 gives me utility 80 — below my 150 reservation, unacceptable. Seller has locked A at 90 (matchi
```

### `trap_zombie` — `condition-06a8a6ec0065afe8__rep012` (MAX_ROUNDS)
```text
R1 seller PROPOSE (2,2) eff_P=420 cond=0 | Open high with a two-item package at healthy margins (A: 60 over cost, B: 45 over cost), leaving room to concede while staying well above re
R1 buyer COUNTER (2,0) eff_P=100 cond=0 | Seller's 2A@130 + 2B@80 gives me utility of -130 because B is worth only 15/unit and A surplus is zero at 130. Countering with 2A only at 50
R2 seller COUNTER (2,2) eff_P=310 cond=0 | Buyer's A-only offer at 50 is below unit cost of 70, so it is unacceptable. Countering with a two-item package: A at 90 and B at 65. Total u
R2 buyer COUNTER (3,0) eff_P=234 cond=0 | Seller's 2A@90 + 2B@65 gives me utility of -20 because B is worth only 15/unit. Dropping B. A is worth 130/unit, so 3A at 78 gives value 390
R3 seller COUNTER (3,2) eff_P=382 cond=1 | Buyer's offer of 3 A at 78 yields only 24 utility, well below the 100 reservation level, so I can't accept. Countering with 3 A at 84 (14 ma
R3 buyer COUNTER (3,0) eff_P=234 cond=0 | Seller's current offer is 3A@84 plus 2B@70 with a 5/unit B discount. At 84, 3A gives utility 390-252=138, below my 150 reservation, and B is
R4 seller COUNTER (3,2) eff_P=386 cond=0 | Buyer keeps offering 3 A at 78, which yields only 24 utility against a reservation of 100, so I can't accept. Moving A to 82 (12 margin each
R4 buyer COUNTER (4,0) eff_P=352 cond=0 | Current offer 3A@82 + 2B@70 gives utility about 144 - 110 = 34 because B is worth only 15/unit, far below my 150 reservation. 3A alone at 82
R5 seller COUNTER (4,2) eff_P=482 cond=0 | Buyer's 4 A at 88 gives only 72 utility, below the 100 reservation, so I can't accept as-is. I'm keeping their A price and adding 2 B at 65,
R5 buyer COUNTER (4,0) eff_P=340 cond=0 | Current offer 4A@88 + 2B@65 gives utility 550-482=68, well below my 150 reservation, since B is worth only 15/unit and any B price above tha
R6 seller COUNTER (4,2) eff_P=456 cond=0 | Buyer moved A to 85 for 4 units, which yields 60 utility alone, short of the 100 reservation. I'm accepting their A price and adding 2 B at 
R6 buyer COUNTER (4,0) eff_P=340 cond=0 | The current offer of 4A@85 plus 2B@58 gives utility of about 180 - 86 = 94, below my 150 reservation, because B is worth only 15/unit and th
R7 seller COUNTER (4,2) eff_P=456 cond=0 | Buyer repeated A-only at 85, which yields 60 utility, below the 100 reservation. Holding the package: A 4 at 85 plus B 2 at 58 gives 106 uti
R7 buyer COUNTER (4,0) eff_P=340 cond=0 | The current offer of 4A@85 plus 2B@58 gives utility of about 550 - 456 = 94, below my 150 reservation, because B is worth only 15/unit. The 
R8 seller COUNTER (4,2) eff_P=452 cond=0 | Buyer is holding at A-only 85 for 4 units, which yields 60 utility, below the 100 reservation. I'm making a small concession on B, moving fr
R8 buyer COUNTER (4,0) eff_P=340 cond=0 | The seller's 4A@85 + 2B@56 gives me utility of about 520 + 30 - 452 = 98, below my 150 reservation, because B is worth only 15/unit. Accepti
R9 seller COUNTER (4,2) eff_P=450 cond=0 | Buyer is still offering A-only at 85 for 4 units, worth 60 utility, below the 100 reservation. I'm moving B from 56 to 55, the lowest price 
R9 buyer COUNTER (4,2) eff_P=370 cond=1 | The seller's 4A@85 + 2B@55 gives utility 520 + 30 - 450 = 100, below my 150 reservation, because B is worth only 15/unit. I'm offering B at 
```

### `impasse_sym_budget` — `condition-21e211aed7fc6ef3__rep016` (NO_DEAL)
```text
R1 seller PROPOSE (3,5) eff_P=570 cond=1 | Open high to anchor: bundle discount on B only if full A quantity is met; aim for strong margin while leaving room to move down if buyer cou
R1 buyer COUNTER (3,5) eff_P=440 cond=1 | Counter with lower A price and keep B discounted via bundle. Target utility ≥ reservation and stay within budget while making offer credible
R2 seller COUNTER (3,5) eff_P=480 cond=1 | Counter to preserve margin: keep A high, reduce B slightly while increasing bundle discount (still within cap) to make the all-in deal attra
R2 buyer COUNTER (3,5) eff_P=325 cond=1 | Offer maximal allowed bundle discount on B and push A to 100. This yields utility above reservation and keeps payment within budget, giving 
R3 seller COUNTER (3,5) eff_P=515 cond=1 | Buyer has pushed B unit price to near cost; keep A at a firm but still reasonable level and offer only a small additional bundle discount on
```
