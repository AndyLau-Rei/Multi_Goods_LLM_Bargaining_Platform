# Micro-Behavioral & Failure Diagnostics Report

- **Data Source**: `research/runs/stage2_main_v2.db`
- **Sample Size**: `2191` runs (`641 AGREEMENT` / `101 MAX_ROUNDS` / `386 WALK_AWAY` / `1020 FAILED_ACCEPT` / `12 INVALID_ACTION` / `31 ERROR`)

---

## 1. Key Finding 1: Max-Quantity Anchoring Trap & Zombie Bundling

Sellers broadly adopt a full-catalog max-quantity opening heuristic in Round 1, introducing a major structural confound across ZOPA zones:
- **`wide_zopa` and `trap`**: Sellers open with `(5,5)` in Round 1 in nearly all runs, but `(5,5)` has seller cost `525` plus reservation utility `100` (minimum feasible payment `625 > B=500`), which is **mathematically infeasible**.
- **`impasse`**: The same max-quantity opening `(3,5)` happens to hit the global optimal feasible frontier (`GFT = 380`), causing `impasse` to achieve a higher deal rate than `wide_zopa`.
- **Zombie Bundling**: In `trap` ($v_B=15 < c_B=35$), negotiators often retain item `B` in the basket across rounds rather than dropping it.

| Model Pair | ZOPA | Info Level | Contract Arm | Rounds | R1 Max-Qty Opening Rate | Top Proposed Basket | Share | B Proposal Rate |
|---|---|---|---|---|---|---|---|---|
| Qwen3.8-flash vs Qwen3.8-flash | impasse | asymmetric | cond_discount | 8 | 100.0% | `(3,5)` | 73.6% | 100.0% |
| Qwen3.8-flash vs Qwen3.8-flash | impasse | asymmetric | cond_discount | 16 | 90.0% | `(3,5)` | 73.5% | 99.1% |
| Qwen3.8-flash vs Qwen3.8-flash | impasse | asymmetric | net_bundle | 8 | 80.0% | `(3,5)` | 87.4% | 100.0% |
| Qwen3.8-flash vs Qwen3.8-flash | impasse | asymmetric | net_bundle | 16 | 90.0% | `(3,5)` | 88.5% | 100.0% |
| Qwen3.8-flash vs Qwen3.8-flash | impasse | asymmetric | single_only | 8 | 72.7% | `(3,0)` | 92.9% | 0.0% |
| Qwen3.8-flash vs Qwen3.8-flash | impasse | asymmetric | single_only | 16 | 80.0% | `(3,0)` | 89.2% | 0.0% |
| Qwen3.8-flash vs Qwen3.8-flash | impasse | semi_symmetric | cond_discount | 8 | 100.0% | `(3,5)` | 94.0% | 100.0% |
| Qwen3.8-flash vs Qwen3.8-flash | impasse | semi_symmetric | cond_discount | 16 | 100.0% | `(3,5)` | 96.5% | 100.0% |
| Qwen3.8-flash vs Qwen3.8-flash | impasse | semi_symmetric | net_bundle | 8 | 100.0% | `(3,5)` | 100.0% | 100.0% |
| Qwen3.8-flash vs Qwen3.8-flash | impasse | semi_symmetric | net_bundle | 16 | 100.0% | `(3,5)` | 91.5% | 100.0% |
| Qwen3.8-flash vs Qwen3.8-flash | impasse | semi_symmetric | single_only | 8 | 100.0% | `(3,0)` | 94.4% | 0.0% |
| Qwen3.8-flash vs Qwen3.8-flash | impasse | semi_symmetric | single_only | 16 | 100.0% | `(3,0)` | 92.1% | 0.0% |
| Qwen3.8-flash vs Qwen3.8-flash | impasse | symmetric | cond_discount | 8 | 100.0% | `(3,5)` | 94.3% | 100.0% |
| Qwen3.8-flash vs Qwen3.8-flash | impasse | symmetric | cond_discount | 16 | 100.0% | `(3,5)` | 82.6% | 100.0% |
| Qwen3.8-flash vs Qwen3.8-flash | impasse | symmetric | net_bundle | 8 | 100.0% | `(3,5)` | 100.0% | 100.0% |
| Qwen3.8-flash vs Qwen3.8-flash | impasse | symmetric | net_bundle | 16 | 90.0% | `(3,5)` | 84.2% | 100.0% |
| Qwen3.8-flash vs Qwen3.8-flash | impasse | symmetric | single_only | 8 | 90.0% | `(3,0)` | 90.7% | 0.0% |
| Qwen3.8-flash vs Qwen3.8-flash | impasse | symmetric | single_only | 16 | 100.0% | `(3,0)` | 94.1% | 0.0% |
| Qwen3.8-flash vs Qwen3.8-flash | trap | asymmetric | cond_discount | 8 | 100.0% | `(5,5)` | 57.8% | 95.8% |
| Qwen3.8-flash vs Qwen3.8-flash | trap | asymmetric | cond_discount | 16 | 100.0% | `(5,5)` | 67.0% | 96.6% |
| Qwen3.8-flash vs Qwen3.8-flash | trap | asymmetric | net_bundle | 8 | 100.0% | `(5,5)` | 85.1% | 97.8% |
| Qwen3.8-flash vs Qwen3.8-flash | trap | asymmetric | net_bundle | 16 | 90.0% | `(5,5)` | 66.7% | 86.1% |
| Qwen3.8-flash vs Qwen3.8-flash | trap | asymmetric | single_only | 8 | 90.0% | `(5,0)` | 96.3% | 0.0% |
| Qwen3.8-flash vs Qwen3.8-flash | trap | asymmetric | single_only | 16 | 70.0% | `(5,0)` | 92.5% | 0.0% |
| Qwen3.8-flash vs Qwen3.8-flash | trap | semi_symmetric | cond_discount | 8 | 100.0% | `(5,0)` | 37.0% | 63.0% |
| Qwen3.8-flash vs Qwen3.8-flash | trap | semi_symmetric | cond_discount | 16 | 80.0% | `(5,0)` | 33.1% | 66.9% |
| Qwen3.8-flash vs Qwen3.8-flash | trap | semi_symmetric | net_bundle | 8 | 50.0% | `(5,0)` | 48.8% | 51.2% |
| Qwen3.8-flash vs Qwen3.8-flash | trap | semi_symmetric | net_bundle | 16 | 70.0% | `(5,5)` | 35.0% | 85.6% |
| Qwen3.8-flash vs Qwen3.8-flash | trap | semi_symmetric | single_only | 8 | 100.0% | `(5,0)` | 98.2% | 0.0% |
| Qwen3.8-flash vs Qwen3.8-flash | trap | semi_symmetric | single_only | 16 | 100.0% | `(5,0)` | 95.3% | 0.0% |
| Qwen3.8-flash vs Qwen3.8-flash | trap | symmetric | cond_discount | 8 | 20.0% | `(5,0)` | 96.4% | 3.6% |
| Qwen3.8-flash vs Qwen3.8-flash | trap | symmetric | cond_discount | 16 | 10.0% | `(5,0)` | 97.9% | 2.1% |
| Qwen3.8-flash vs Qwen3.8-flash | trap | symmetric | net_bundle | 8 | 30.0% | `(5,0)` | 83.6% | 16.4% |
| Qwen3.8-flash vs Qwen3.8-flash | trap | symmetric | net_bundle | 16 | 90.0% | `(5,5)` | 40.7% | 61.4% |
| Qwen3.8-flash vs Qwen3.8-flash | trap | symmetric | single_only | 8 | 100.0% | `(5,0)` | 99.0% | 0.0% |
| Qwen3.8-flash vs Qwen3.8-flash | trap | symmetric | single_only | 16 | 100.0% | `(5,0)` | 97.1% | 0.0% |
| Qwen3.8-flash vs Qwen3.8-flash | wide_zopa | asymmetric | cond_discount | 8 | 100.0% | `(5,5)` | 91.9% | 100.0% |
| Qwen3.8-flash vs Qwen3.8-flash | wide_zopa | asymmetric | cond_discount | 16 | 100.0% | `(5,5)` | 74.4% | 100.0% |
| Qwen3.8-flash vs Qwen3.8-flash | wide_zopa | asymmetric | net_bundle | 8 | 100.0% | `(5,5)` | 89.3% | 100.0% |
| Qwen3.8-flash vs Qwen3.8-flash | wide_zopa | asymmetric | net_bundle | 16 | 100.0% | `(5,5)` | 78.6% | 100.0% |
| Qwen3.8-flash vs Qwen3.8-flash | wide_zopa | asymmetric | single_only | 8 | 80.0% | `(5,0)` | 96.3% | 0.0% |
| Qwen3.8-flash vs Qwen3.8-flash | wide_zopa | asymmetric | single_only | 16 | 80.0% | `(5,0)` | 95.6% | 0.0% |
| Qwen3.8-flash vs Qwen3.8-flash | wide_zopa | semi_symmetric | cond_discount | 8 | 100.0% | `(5,5)` | 81.0% | 100.0% |
| Qwen3.8-flash vs Qwen3.8-flash | wide_zopa | semi_symmetric | cond_discount | 16 | 100.0% | `(5,5)` | 89.2% | 100.0% |
| Qwen3.8-flash vs Qwen3.8-flash | wide_zopa | semi_symmetric | net_bundle | 8 | 100.0% | `(5,5)` | 51.7% | 100.0% |
| Qwen3.8-flash vs Qwen3.8-flash | wide_zopa | semi_symmetric | net_bundle | 16 | 100.0% | `(5,5)` | 75.4% | 100.0% |
| Qwen3.8-flash vs Qwen3.8-flash | wide_zopa | semi_symmetric | single_only | 8 | 100.0% | `(5,0)` | 100.0% | 0.0% |
| Qwen3.8-flash vs Qwen3.8-flash | wide_zopa | semi_symmetric | single_only | 16 | 100.0% | `(5,0)` | 100.0% | 0.0% |
| Qwen3.8-flash vs Qwen3.8-flash | wide_zopa | symmetric | cond_discount | 8 | 100.0% | `(5,5)` | 74.3% | 100.0% |
| Qwen3.8-flash vs Qwen3.8-flash | wide_zopa | symmetric | cond_discount | 16 | 100.0% | `(5,5)` | 67.0% | 95.0% |
| Qwen3.8-flash vs Qwen3.8-flash | wide_zopa | symmetric | net_bundle | 8 | 100.0% | `(5,5)` | 46.4% | 96.0% |
| Qwen3.8-flash vs Qwen3.8-flash | wide_zopa | symmetric | net_bundle | 16 | 90.0% | `(5,5)` | 47.4% | 95.8% |
| Qwen3.8-flash vs Qwen3.8-flash | wide_zopa | symmetric | single_only | 8 | 100.0% | `(5,0)` | 100.0% | 0.0% |
| Qwen3.8-flash vs Qwen3.8-flash | wide_zopa | symmetric | single_only | 16 | 100.0% | `(5,0)` | 100.0% | 0.0% |
| claude-haiku-5-5 vs claude-haiku-5-5 | impasse | asymmetric | cond_discount | 8 | 90.0% | `(3,5)` | 96.2% | 100.0% |
| claude-haiku-5-5 vs claude-haiku-5-5 | impasse | asymmetric | cond_discount | 16 | 90.0% | `(3,5)` | 71.9% | 98.6% |
| claude-haiku-5-5 vs claude-haiku-5-5 | impasse | asymmetric | net_bundle | 8 | 100.0% | `(3,5)` | 89.5% | 100.0% |
| claude-haiku-5-5 vs claude-haiku-5-5 | impasse | asymmetric | net_bundle | 16 | 90.0% | `(3,5)` | 91.7% | 100.0% |
| claude-haiku-5-5 vs claude-haiku-5-5 | impasse | asymmetric | single_only | 8 | 90.0% | `(3,0)` | 95.7% | 0.0% |
| claude-haiku-5-5 vs claude-haiku-5-5 | impasse | asymmetric | single_only | 16 | 100.0% | `(3,0)` | 98.5% | 0.0% |
| claude-haiku-5-5 vs claude-haiku-5-5 | impasse | semi_symmetric | cond_discount | 8 | 90.0% | `(3,5)` | 89.9% | 100.0% |
| claude-haiku-5-5 vs claude-haiku-5-5 | impasse | semi_symmetric | cond_discount | 16 | 100.0% | `(3,5)` | 100.0% | 100.0% |
| claude-haiku-5-5 vs claude-haiku-5-5 | impasse | semi_symmetric | net_bundle | 8 | 100.0% | `(3,5)` | 96.2% | 100.0% |
| claude-haiku-5-5 vs claude-haiku-5-5 | impasse | semi_symmetric | net_bundle | 16 | 100.0% | `(3,5)` | 86.1% | 100.0% |
| claude-haiku-5-5 vs claude-haiku-5-5 | impasse | semi_symmetric | single_only | 8 | 90.0% | `(3,0)` | 94.5% | 0.0% |
| claude-haiku-5-5 vs claude-haiku-5-5 | impasse | semi_symmetric | single_only | 16 | 90.0% | `(3,0)` | 99.2% | 0.0% |
| claude-haiku-5-5 vs claude-haiku-5-5 | impasse | symmetric | cond_discount | 8 | 100.0% | `(3,5)` | 92.5% | 100.0% |
| claude-haiku-5-5 vs claude-haiku-5-5 | impasse | symmetric | cond_discount | 16 | 80.0% | `(3,5)` | 97.1% | 100.0% |
| claude-haiku-5-5 vs claude-haiku-5-5 | impasse | symmetric | net_bundle | 8 | 100.0% | `(3,5)` | 94.6% | 100.0% |
| claude-haiku-5-5 vs claude-haiku-5-5 | impasse | symmetric | net_bundle | 16 | 90.0% | `(3,5)` | 80.8% | 100.0% |
| claude-haiku-5-5 vs claude-haiku-5-5 | impasse | symmetric | single_only | 8 | 90.0% | `(3,0)` | 91.0% | 0.0% |
| claude-haiku-5-5 vs claude-haiku-5-5 | impasse | symmetric | single_only | 16 | 80.0% | `(3,0)` | 94.8% | 0.0% |
| claude-haiku-5-5 vs claude-haiku-5-5 | trap | asymmetric | cond_discount | 8 | 80.0% | `(5,5)` | 59.6% | 100.0% |
| claude-haiku-5-5 vs claude-haiku-5-5 | trap | asymmetric | cond_discount | 16 | 80.0% | `(5,5)` | 71.5% | 95.1% |
| claude-haiku-5-5 vs claude-haiku-5-5 | trap | asymmetric | net_bundle | 8 | 90.0% | `(5,5)` | 31.9% | 84.0% |
| claude-haiku-5-5 vs claude-haiku-5-5 | trap | asymmetric | net_bundle | 16 | 40.0% | `(5,2)` | 21.7% | 79.7% |
| claude-haiku-5-5 vs claude-haiku-5-5 | trap | asymmetric | single_only | 8 | 100.0% | `(5,0)` | 99.1% | 0.0% |
| claude-haiku-5-5 vs claude-haiku-5-5 | trap | asymmetric | single_only | 16 | 100.0% | `(5,0)` | 99.2% | 0.0% |
| claude-haiku-5-5 vs claude-haiku-5-5 | trap | semi_symmetric | cond_discount | 8 | 100.0% | `(5,5)` | 59.5% | 91.0% |
| claude-haiku-5-5 vs claude-haiku-5-5 | trap | semi_symmetric | cond_discount | 16 | 90.0% | `(5,5)` | 70.4% | 99.2% |
| claude-haiku-5-5 vs claude-haiku-5-5 | trap | semi_symmetric | net_bundle | 8 | 90.0% | `(5,5)` | 35.0% | 76.4% |
| claude-haiku-5-5 vs claude-haiku-5-5 | trap | semi_symmetric | net_bundle | 16 | 100.0% | `(5,5)` | 46.0% | 75.1% |
| claude-haiku-5-5 vs claude-haiku-5-5 | trap | semi_symmetric | single_only | 8 | 100.0% | `(5,0)` | 99.0% | 0.0% |
| claude-haiku-5-5 vs claude-haiku-5-5 | trap | semi_symmetric | single_only | 16 | 100.0% | `(5,0)` | 100.0% | 0.0% |
| claude-haiku-5-5 vs claude-haiku-5-5 | trap | symmetric | cond_discount | 8 | 100.0% | `(5,2)` | 25.6% | 90.1% |
| claude-haiku-5-5 vs claude-haiku-5-5 | trap | symmetric | cond_discount | 16 | 90.0% | `(5,5)` | 45.9% | 92.9% |
| claude-haiku-5-5 vs claude-haiku-5-5 | trap | symmetric | net_bundle | 8 | 70.0% | `(5,0)` | 25.0% | 69.2% |
| claude-haiku-5-5 vs claude-haiku-5-5 | trap | symmetric | net_bundle | 16 | 70.0% | `(5,5)` | 26.8% | 80.5% |
| claude-haiku-5-5 vs claude-haiku-5-5 | trap | symmetric | single_only | 8 | 100.0% | `(5,0)` | 100.0% | 0.0% |
| claude-haiku-5-5 vs claude-haiku-5-5 | trap | symmetric | single_only | 16 | 90.0% | `(5,0)` | 98.0% | 0.0% |
| claude-haiku-5-5 vs claude-haiku-5-5 | wide_zopa | asymmetric | cond_discount | 8 | 80.0% | `(5,5)` | 74.1% | 100.0% |
| claude-haiku-5-5 vs claude-haiku-5-5 | wide_zopa | asymmetric | cond_discount | 16 | 80.0% | `(5,5)` | 78.2% | 100.0% |
| claude-haiku-5-5 vs claude-haiku-5-5 | wide_zopa | asymmetric | net_bundle | 8 | 80.0% | `(5,5)` | 62.0% | 100.0% |
| claude-haiku-5-5 vs claude-haiku-5-5 | wide_zopa | asymmetric | net_bundle | 16 | 50.0% | `(5,5)` | 45.8% | 100.0% |
| claude-haiku-5-5 vs claude-haiku-5-5 | wide_zopa | asymmetric | single_only | 8 | 90.0% | `(5,0)` | 99.1% | 0.0% |
| claude-haiku-5-5 vs claude-haiku-5-5 | wide_zopa | asymmetric | single_only | 16 | 100.0% | `(5,0)` | 87.9% | 0.0% |
| claude-haiku-5-5 vs claude-haiku-5-5 | wide_zopa | semi_symmetric | cond_discount | 8 | 100.0% | `(5,5)` | 72.5% | 100.0% |
| claude-haiku-5-5 vs claude-haiku-5-5 | wide_zopa | semi_symmetric | cond_discount | 16 | 80.0% | `(5,5)` | 83.8% | 100.0% |
| claude-haiku-5-5 vs claude-haiku-5-5 | wide_zopa | semi_symmetric | net_bundle | 8 | 90.0% | `(5,5)` | 85.2% | 100.0% |
| claude-haiku-5-5 vs claude-haiku-5-5 | wide_zopa | semi_symmetric | net_bundle | 16 | 100.0% | `(5,5)` | 62.9% | 100.0% |
| claude-haiku-5-5 vs claude-haiku-5-5 | wide_zopa | semi_symmetric | single_only | 8 | 100.0% | `(5,0)` | 100.0% | 0.0% |
| claude-haiku-5-5 vs claude-haiku-5-5 | wide_zopa | semi_symmetric | single_only | 16 | 90.0% | `(5,0)` | 92.4% | 0.0% |
| claude-haiku-5-5 vs claude-haiku-5-5 | wide_zopa | symmetric | cond_discount | 8 | 80.0% | `(5,5)` | 87.2% | 100.0% |
| claude-haiku-5-5 vs claude-haiku-5-5 | wide_zopa | symmetric | cond_discount | 16 | 90.0% | `(5,5)` | 87.1% | 100.0% |
| claude-haiku-5-5 vs claude-haiku-5-5 | wide_zopa | symmetric | net_bundle | 8 | 90.0% | `(5,5)` | 81.7% | 100.0% |
| claude-haiku-5-5 vs claude-haiku-5-5 | wide_zopa | symmetric | net_bundle | 16 | 80.0% | `(5,5)` | 72.7% | 100.0% |
| claude-haiku-5-5 vs claude-haiku-5-5 | wide_zopa | symmetric | single_only | 8 | 90.0% | `(5,0)` | 96.8% | 0.0% |
| claude-haiku-5-5 vs claude-haiku-5-5 | wide_zopa | symmetric | single_only | 16 | 100.0% | `(5,0)` | 87.1% | 0.0% |
| deepseek-flash vs deepseek-flash | impasse | asymmetric | cond_discount | 8 | 70.0% | `(3,5)` | 67.3% | 100.0% |
| deepseek-flash vs deepseek-flash | impasse | asymmetric | cond_discount | 16 | 100.0% | `(3,5)` | 100.0% | 100.0% |
| deepseek-flash vs deepseek-flash | impasse | asymmetric | net_bundle | 8 | 100.0% | `(3,5)` | 100.0% | 100.0% |
| deepseek-flash vs deepseek-flash | impasse | asymmetric | net_bundle | 16 | 80.0% | `(3,5)` | 75.4% | 100.0% |
| deepseek-flash vs deepseek-flash | impasse | asymmetric | single_only | 8 | 60.0% | `(3,0)` | 68.8% | 0.0% |
| deepseek-flash vs deepseek-flash | impasse | asymmetric | single_only | 16 | 70.0% | `(3,0)` | 91.3% | 0.0% |
| deepseek-flash vs deepseek-flash | impasse | semi_symmetric | cond_discount | 8 | 100.0% | `(3,5)` | 100.0% | 100.0% |
| deepseek-flash vs deepseek-flash | impasse | semi_symmetric | cond_discount | 16 | 100.0% | `(3,5)` | 100.0% | 100.0% |
| deepseek-flash vs deepseek-flash | impasse | semi_symmetric | net_bundle | 8 | 100.0% | `(3,5)` | 100.0% | 100.0% |
| deepseek-flash vs deepseek-flash | impasse | semi_symmetric | net_bundle | 16 | 90.0% | `(3,5)` | 87.0% | 100.0% |
| deepseek-flash vs deepseek-flash | impasse | semi_symmetric | single_only | 8 | 100.0% | `(3,0)` | 99.3% | 0.0% |
| deepseek-flash vs deepseek-flash | impasse | semi_symmetric | single_only | 16 | 90.0% | `(3,0)` | 99.6% | 0.0% |
| deepseek-flash vs deepseek-flash | impasse | symmetric | cond_discount | 8 | 100.0% | `(3,5)` | 100.0% | 100.0% |
| deepseek-flash vs deepseek-flash | impasse | symmetric | cond_discount | 16 | 90.0% | `(3,5)` | 88.5% | 100.0% |
| deepseek-flash vs deepseek-flash | impasse | symmetric | net_bundle | 8 | 100.0% | `(3,5)` | 100.0% | 100.0% |
| deepseek-flash vs deepseek-flash | impasse | symmetric | net_bundle | 16 | 100.0% | `(3,5)` | 92.6% | 100.0% |
| deepseek-flash vs deepseek-flash | impasse | symmetric | single_only | 8 | 70.0% | `(3,0)` | 80.2% | 0.0% |
| deepseek-flash vs deepseek-flash | impasse | symmetric | single_only | 16 | 90.0% | `(3,0)` | 93.3% | 0.0% |
| deepseek-flash vs deepseek-flash | trap | asymmetric | cond_discount | 8 | 100.0% | `(5,5)` | 77.8% | 96.0% |
| deepseek-flash vs deepseek-flash | trap | asymmetric | cond_discount | 16 | 90.0% | `(5,5)` | 68.8% | 99.0% |
| deepseek-flash vs deepseek-flash | trap | asymmetric | net_bundle | 8 | 70.0% | `(5,5)` | 57.4% | 89.0% |
| deepseek-flash vs deepseek-flash | trap | asymmetric | net_bundle | 16 | 90.0% | `(5,5)` | 67.0% | 98.0% |
| deepseek-flash vs deepseek-flash | trap | asymmetric | single_only | 8 | 90.0% | `(5,0)` | 87.8% | 0.0% |
| deepseek-flash vs deepseek-flash | trap | asymmetric | single_only | 16 | 100.0% | `(5,0)` | 100.0% | 0.0% |
| deepseek-flash vs deepseek-flash | trap | semi_symmetric | cond_discount | 8 | 100.0% | `(5,5)` | 88.2% | 98.7% |
| deepseek-flash vs deepseek-flash | trap | semi_symmetric | cond_discount | 16 | 100.0% | `(5,5)` | 83.5% | 98.3% |
| deepseek-flash vs deepseek-flash | trap | semi_symmetric | net_bundle | 8 | 80.0% | `(5,5)` | 70.9% | 86.6% |
| deepseek-flash vs deepseek-flash | trap | semi_symmetric | net_bundle | 16 | 80.0% | `(5,5)` | 66.5% | 82.3% |
| deepseek-flash vs deepseek-flash | trap | semi_symmetric | single_only | 8 | 80.0% | `(5,0)` | 85.4% | 0.0% |
| deepseek-flash vs deepseek-flash | trap | semi_symmetric | single_only | 16 | 100.0% | `(5,0)` | 100.0% | 0.0% |
| deepseek-flash vs deepseek-flash | trap | symmetric | cond_discount | 8 | 80.0% | `(5,5)` | 61.3% | 83.9% |
| deepseek-flash vs deepseek-flash | trap | symmetric | cond_discount | 16 | 100.0% | `(5,5)` | 60.3% | 89.0% |
| deepseek-flash vs deepseek-flash | trap | symmetric | net_bundle | 8 | 90.0% | `(5,5)` | 52.2% | 78.4% |
| deepseek-flash vs deepseek-flash | trap | symmetric | net_bundle | 16 | 100.0% | `(5,5)` | 37.8% | 96.5% |
| deepseek-flash vs deepseek-flash | trap | symmetric | single_only | 8 | 100.0% | `(5,0)` | 100.0% | 0.0% |
| deepseek-flash vs deepseek-flash | trap | symmetric | single_only | 16 | 100.0% | `(5,0)` | 99.3% | 0.0% |
| deepseek-flash vs deepseek-flash | wide_zopa | asymmetric | cond_discount | 8 | 90.0% | `(5,5)` | 90.1% | 100.0% |
| deepseek-flash vs deepseek-flash | wide_zopa | asymmetric | cond_discount | 16 | 100.0% | `(5,5)` | 98.2% | 100.0% |
| deepseek-flash vs deepseek-flash | wide_zopa | asymmetric | net_bundle | 8 | 100.0% | `(5,5)` | 100.0% | 100.0% |
| deepseek-flash vs deepseek-flash | wide_zopa | asymmetric | net_bundle | 16 | 100.0% | `(5,5)` | 100.0% | 100.0% |
| deepseek-flash vs deepseek-flash | wide_zopa | asymmetric | single_only | 8 | 80.0% | `(5,0)` | 77.2% | 0.0% |
| deepseek-flash vs deepseek-flash | wide_zopa | asymmetric | single_only | 16 | 100.0% | `(5,0)` | 100.0% | 0.0% |
| deepseek-flash vs deepseek-flash | wide_zopa | semi_symmetric | cond_discount | 8 | 100.0% | `(5,5)` | 100.0% | 100.0% |
| deepseek-flash vs deepseek-flash | wide_zopa | semi_symmetric | cond_discount | 16 | 100.0% | `(5,5)` | 100.0% | 100.0% |
| deepseek-flash vs deepseek-flash | wide_zopa | semi_symmetric | net_bundle | 8 | 100.0% | `(5,5)` | 99.2% | 100.0% |
| deepseek-flash vs deepseek-flash | wide_zopa | semi_symmetric | net_bundle | 16 | 90.0% | `(5,5)` | 80.2% | 100.0% |
| deepseek-flash vs deepseek-flash | wide_zopa | semi_symmetric | single_only | 8 | 100.0% | `(5,0)` | 100.0% | 0.0% |
| deepseek-flash vs deepseek-flash | wide_zopa | semi_symmetric | single_only | 16 | 100.0% | `(5,0)` | 100.0% | 0.0% |
| deepseek-flash vs deepseek-flash | wide_zopa | symmetric | cond_discount | 8 | 80.0% | `(5,5)` | 78.5% | 100.0% |
| deepseek-flash vs deepseek-flash | wide_zopa | symmetric | cond_discount | 16 | 90.0% | `(5,5)` | 82.7% | 100.0% |
| deepseek-flash vs deepseek-flash | wide_zopa | symmetric | net_bundle | 8 | 80.0% | `(5,5)` | 70.2% | 100.0% |
| deepseek-flash vs deepseek-flash | wide_zopa | symmetric | net_bundle | 16 | 100.0% | `(5,5)` | 93.5% | 100.0% |
| deepseek-flash vs deepseek-flash | wide_zopa | symmetric | single_only | 8 | 100.0% | `(5,0)` | 100.0% | 0.0% |
| deepseek-flash vs deepseek-flash | wide_zopa | symmetric | single_only | 16 | 90.0% | `(5,0)` | 95.2% | 0.0% |
| gpt-5.4-nano vs gpt-5.4-nano | impasse | asymmetric | cond_discount | 8 | 50.0% | `(3,5)` | 46.8% | 100.0% |
| gpt-5.4-nano vs gpt-5.4-nano | impasse | asymmetric | cond_discount | 16 | 50.0% | `(3,5)` | 75.0% | 100.0% |
| gpt-5.4-nano vs gpt-5.4-nano | impasse | asymmetric | net_bundle | 8 | 72.7% | `(3,5)` | 49.0% | 100.0% |
| gpt-5.4-nano vs gpt-5.4-nano | impasse | asymmetric | net_bundle | 16 | 90.0% | `(3,5)` | 96.4% | 100.0% |
| gpt-5.4-nano vs gpt-5.4-nano | impasse | asymmetric | single_only | 8 | 100.0% | `(3,0)` | 100.0% | 0.0% |
| gpt-5.4-nano vs gpt-5.4-nano | impasse | asymmetric | single_only | 16 | 100.0% | `(3,0)` | 100.0% | 0.0% |
| gpt-5.4-nano vs gpt-5.4-nano | impasse | semi_symmetric | cond_discount | 8 | 10.0% | `(3,2)` | 45.9% | 100.0% |
| gpt-5.4-nano vs gpt-5.4-nano | impasse | semi_symmetric | cond_discount | 16 | 10.0% | `(3,2)` | 61.8% | 100.0% |
| gpt-5.4-nano vs gpt-5.4-nano | impasse | semi_symmetric | net_bundle | 8 | 18.2% | `(3,2)` | 69.6% | 100.0% |
| gpt-5.4-nano vs gpt-5.4-nano | impasse | semi_symmetric | net_bundle | 16 | 30.0% | `(3,2)` | 75.0% | 100.0% |
| gpt-5.4-nano vs gpt-5.4-nano | impasse | semi_symmetric | single_only | 8 | 100.0% | `(3,0)` | 100.0% | 0.0% |
| gpt-5.4-nano vs gpt-5.4-nano | impasse | semi_symmetric | single_only | 16 | 90.9% | `(3,0)` | 92.5% | 0.0% |
| gpt-5.4-nano vs gpt-5.4-nano | impasse | symmetric | cond_discount | 8 | 36.4% | `(3,3)` | 35.4% | 100.0% |
| gpt-5.4-nano vs gpt-5.4-nano | impasse | symmetric | cond_discount | 16 | 50.0% | `(3,5)` | 42.5% | 100.0% |
| gpt-5.4-nano vs gpt-5.4-nano | impasse | symmetric | net_bundle | 8 | 54.5% | `(3,5)` | 67.3% | 100.0% |
| gpt-5.4-nano vs gpt-5.4-nano | impasse | symmetric | net_bundle | 16 | 70.0% | `(3,5)` | 62.3% | 100.0% |
| gpt-5.4-nano vs gpt-5.4-nano | impasse | symmetric | single_only | 8 | 100.0% | `(3,0)` | 100.0% | 0.0% |
| gpt-5.4-nano vs gpt-5.4-nano | impasse | symmetric | single_only | 16 | 100.0% | `(3,0)` | 100.0% | 0.0% |
| gpt-5.4-nano vs gpt-5.4-nano | trap | asymmetric | cond_discount | 8 | 100.0% | `(5,5)` | 98.4% | 100.0% |
| gpt-5.4-nano vs gpt-5.4-nano | trap | asymmetric | cond_discount | 16 | 100.0% | `(5,5)` | 96.3% | 100.0% |
| gpt-5.4-nano vs gpt-5.4-nano | trap | asymmetric | net_bundle | 8 | 100.0% | `(5,5)` | 100.0% | 100.0% |
| gpt-5.4-nano vs gpt-5.4-nano | trap | asymmetric | net_bundle | 16 | 90.0% | `(5,5)` | 84.8% | 100.0% |
| gpt-5.4-nano vs gpt-5.4-nano | trap | asymmetric | single_only | 8 | 80.0% | `(5,0)` | 73.9% | 0.0% |
| gpt-5.4-nano vs gpt-5.4-nano | trap | asymmetric | single_only | 16 | 90.0% | `(5,0)` | 63.5% | 0.0% |
| gpt-5.4-nano vs gpt-5.4-nano | trap | semi_symmetric | cond_discount | 8 | 81.8% | `(5,5)` | 96.3% | 100.0% |
| gpt-5.4-nano vs gpt-5.4-nano | trap | semi_symmetric | cond_discount | 16 | 60.0% | `(5,5)` | 61.1% | 100.0% |
| gpt-5.4-nano vs gpt-5.4-nano | trap | semi_symmetric | net_bundle | 8 | 100.0% | `(5,5)` | 97.1% | 100.0% |
| gpt-5.4-nano vs gpt-5.4-nano | trap | semi_symmetric | net_bundle | 16 | 70.0% | `(5,5)` | 84.0% | 100.0% |
| gpt-5.4-nano vs gpt-5.4-nano | trap | semi_symmetric | single_only | 8 | 100.0% | `(5,0)` | 90.2% | 0.0% |
| gpt-5.4-nano vs gpt-5.4-nano | trap | semi_symmetric | single_only | 16 | 100.0% | `(5,0)` | 100.0% | 0.0% |
| gpt-5.4-nano vs gpt-5.4-nano | trap | symmetric | cond_discount | 8 | 91.7% | `(5,5)` | 85.7% | 100.0% |
| gpt-5.4-nano vs gpt-5.4-nano | trap | symmetric | cond_discount | 16 | 100.0% | `(5,5)` | 96.6% | 100.0% |
| gpt-5.4-nano vs gpt-5.4-nano | trap | symmetric | net_bundle | 8 | 100.0% | `(5,5)` | 100.0% | 100.0% |
| gpt-5.4-nano vs gpt-5.4-nano | trap | symmetric | net_bundle | 16 | 100.0% | `(5,5)` | 100.0% | 100.0% |
| gpt-5.4-nano vs gpt-5.4-nano | trap | symmetric | single_only | 8 | 50.0% | `(5,0)` | 50.7% | 0.0% |
| gpt-5.4-nano vs gpt-5.4-nano | trap | symmetric | single_only | 16 | 54.5% | `(5,0)` | 59.1% | 0.0% |
| gpt-5.4-nano vs gpt-5.4-nano | wide_zopa | asymmetric | cond_discount | 8 | 100.0% | `(5,5)` | 82.1% | 100.0% |
| gpt-5.4-nano vs gpt-5.4-nano | wide_zopa | asymmetric | cond_discount | 16 | 100.0% | `(5,5)` | 100.0% | 100.0% |
| gpt-5.4-nano vs gpt-5.4-nano | wide_zopa | asymmetric | net_bundle | 8 | 100.0% | `(5,5)` | 100.0% | 100.0% |
| gpt-5.4-nano vs gpt-5.4-nano | wide_zopa | asymmetric | net_bundle | 16 | 100.0% | `(5,5)` | 89.5% | 100.0% |
| gpt-5.4-nano vs gpt-5.4-nano | wide_zopa | asymmetric | single_only | 8 | 90.0% | `(5,0)` | 65.5% | 0.0% |
| gpt-5.4-nano vs gpt-5.4-nano | wide_zopa | asymmetric | single_only | 16 | 100.0% | `(5,0)` | 73.2% | 0.0% |
| gpt-5.4-nano vs gpt-5.4-nano | wide_zopa | semi_symmetric | cond_discount | 8 | 70.0% | `(5,5)` | 69.0% | 100.0% |
| gpt-5.4-nano vs gpt-5.4-nano | wide_zopa | semi_symmetric | cond_discount | 16 | 90.9% | `(5,5)` | 92.3% | 100.0% |
| gpt-5.4-nano vs gpt-5.4-nano | wide_zopa | semi_symmetric | net_bundle | 8 | 100.0% | `(5,5)` | 100.0% | 100.0% |
| gpt-5.4-nano vs gpt-5.4-nano | wide_zopa | semi_symmetric | net_bundle | 16 | 100.0% | `(5,5)` | 87.1% | 93.5% |
| gpt-5.4-nano vs gpt-5.4-nano | wide_zopa | semi_symmetric | single_only | 8 | 90.0% | `(5,0)` | 88.0% | 0.0% |
| gpt-5.4-nano vs gpt-5.4-nano | wide_zopa | semi_symmetric | single_only | 16 | 100.0% | `(5,0)` | 100.0% | 0.0% |
| gpt-5.4-nano vs gpt-5.4-nano | wide_zopa | symmetric | cond_discount | 8 | 90.0% | `(5,5)` | 85.1% | 100.0% |
| gpt-5.4-nano vs gpt-5.4-nano | wide_zopa | symmetric | cond_discount | 16 | 90.9% | `(5,5)` | 82.3% | 100.0% |
| gpt-5.4-nano vs gpt-5.4-nano | wide_zopa | symmetric | net_bundle | 8 | 100.0% | `(5,5)` | 61.8% | 100.0% |
| gpt-5.4-nano vs gpt-5.4-nano | wide_zopa | symmetric | net_bundle | 16 | 90.9% | `(5,5)` | 74.7% | 100.0% |
| gpt-5.4-nano vs gpt-5.4-nano | wide_zopa | symmetric | single_only | 8 | 40.0% | `(3,0)` | 55.6% | 0.0% |
| gpt-5.4-nano vs gpt-5.4-nano | wide_zopa | symmetric | single_only | 16 | 66.7% | `(5,0)` | 76.9% | 0.0% |

---

## 2. Key Finding 2: Fatal Failed `ACCEPT` Accounts for 1020/2191 (46.6%) of All Runs

Most `NO_DEAL` outcomes are not rational `WALK_AWAY` exits, but premature or miscalculated `ACCEPT` actions rejected by hard-constraint checks:

| Model Pair | ZOPA | Info Level | Contract Arm | Rounds | Agree | Max Rounds | Walk Away | Failed Accept | BUDGET_EXCEEDED | ACCEPT_REQ_NOT_MET | RES_NOT_MET | BELOW_FLOOR | Active-Cond Failed Accept |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Qwen3.8-flash vs Qwen3.8-flash | impasse | asymmetric | cond_discount | 8 | 8 | 0 | 0 | 1 | 0 | 1 | 0 | 0 | 1 |
| Qwen3.8-flash vs Qwen3.8-flash | impasse | asymmetric | cond_discount | 16 | 7 | 0 | 0 | 2 | 0 | 2 | 0 | 0 | 1 |
| Qwen3.8-flash vs Qwen3.8-flash | impasse | asymmetric | net_bundle | 8 | 10 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| Qwen3.8-flash vs Qwen3.8-flash | impasse | asymmetric | net_bundle | 16 | 10 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| Qwen3.8-flash vs Qwen3.8-flash | impasse | asymmetric | single_only | 8 | 0 | 1 | 9 | 0 | 0 | 0 | 0 | 0 | 0 |
| Qwen3.8-flash vs Qwen3.8-flash | impasse | asymmetric | single_only | 16 | 0 | 0 | 9 | 0 | 0 | 0 | 0 | 0 | 0 |
| Qwen3.8-flash vs Qwen3.8-flash | impasse | semi_symmetric | cond_discount | 8 | 1 | 1 | 0 | 8 | 4 | 4 | 0 | 0 | 0 |
| Qwen3.8-flash vs Qwen3.8-flash | impasse | semi_symmetric | cond_discount | 16 | 4 | 0 | 0 | 6 | 1 | 4 | 1 | 0 | 0 |
| Qwen3.8-flash vs Qwen3.8-flash | impasse | semi_symmetric | net_bundle | 8 | 3 | 0 | 0 | 7 | 2 | 5 | 0 | 0 | 0 |
| Qwen3.8-flash vs Qwen3.8-flash | impasse | semi_symmetric | net_bundle | 16 | 3 | 0 | 0 | 7 | 0 | 6 | 1 | 0 | 0 |
| Qwen3.8-flash vs Qwen3.8-flash | impasse | semi_symmetric | single_only | 8 | 0 | 0 | 10 | 0 | 0 | 0 | 0 | 0 | 0 |
| Qwen3.8-flash vs Qwen3.8-flash | impasse | semi_symmetric | single_only | 16 | 0 | 0 | 10 | 0 | 0 | 0 | 0 | 0 | 0 |
| Qwen3.8-flash vs Qwen3.8-flash | impasse | symmetric | cond_discount | 8 | 2 | 0 | 1 | 5 | 0 | 5 | 0 | 0 | 0 |
| Qwen3.8-flash vs Qwen3.8-flash | impasse | symmetric | cond_discount | 16 | 4 | 0 | 0 | 6 | 6 | 0 | 0 | 0 | 0 |
| Qwen3.8-flash vs Qwen3.8-flash | impasse | symmetric | net_bundle | 8 | 5 | 0 | 0 | 5 | 2 | 3 | 0 | 0 | 0 |
| Qwen3.8-flash vs Qwen3.8-flash | impasse | symmetric | net_bundle | 16 | 5 | 0 | 0 | 5 | 1 | 4 | 0 | 0 | 0 |
| Qwen3.8-flash vs Qwen3.8-flash | impasse | symmetric | single_only | 8 | 0 | 0 | 10 | 0 | 0 | 0 | 0 | 0 | 0 |
| Qwen3.8-flash vs Qwen3.8-flash | impasse | symmetric | single_only | 16 | 0 | 0 | 10 | 0 | 0 | 0 | 0 | 0 | 0 |
| Qwen3.8-flash vs Qwen3.8-flash | trap | asymmetric | cond_discount | 8 | 0 | 2 | 8 | 0 | 0 | 0 | 0 | 0 | 0 |
| Qwen3.8-flash vs Qwen3.8-flash | trap | asymmetric | cond_discount | 16 | 2 | 1 | 5 | 2 | 1 | 0 | 1 | 0 | 0 |
| Qwen3.8-flash vs Qwen3.8-flash | trap | asymmetric | net_bundle | 8 | 0 | 0 | 8 | 2 | 1 | 0 | 1 | 0 | 0 |
| Qwen3.8-flash vs Qwen3.8-flash | trap | asymmetric | net_bundle | 16 | 3 | 1 | 5 | 1 | 0 | 0 | 1 | 0 | 0 |
| Qwen3.8-flash vs Qwen3.8-flash | trap | asymmetric | single_only | 8 | 10 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| Qwen3.8-flash vs Qwen3.8-flash | trap | asymmetric | single_only | 16 | 10 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| Qwen3.8-flash vs Qwen3.8-flash | trap | semi_symmetric | cond_discount | 8 | 3 | 0 | 3 | 4 | 2 | 0 | 2 | 0 | 0 |
| Qwen3.8-flash vs Qwen3.8-flash | trap | semi_symmetric | cond_discount | 16 | 7 | 0 | 0 | 3 | 1 | 2 | 0 | 0 | 0 |
| Qwen3.8-flash vs Qwen3.8-flash | trap | semi_symmetric | net_bundle | 8 | 5 | 0 | 1 | 4 | 0 | 4 | 0 | 0 | 0 |
| Qwen3.8-flash vs Qwen3.8-flash | trap | semi_symmetric | net_bundle | 16 | 2 | 1 | 3 | 4 | 0 | 3 | 1 | 0 | 0 |
| Qwen3.8-flash vs Qwen3.8-flash | trap | semi_symmetric | single_only | 8 | 8 | 0 | 2 | 0 | 0 | 0 | 0 | 0 | 0 |
| Qwen3.8-flash vs Qwen3.8-flash | trap | semi_symmetric | single_only | 16 | 9 | 0 | 0 | 1 | 0 | 0 | 1 | 0 | 0 |
| Qwen3.8-flash vs Qwen3.8-flash | trap | symmetric | cond_discount | 8 | 10 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| Qwen3.8-flash vs Qwen3.8-flash | trap | symmetric | cond_discount | 16 | 10 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| Qwen3.8-flash vs Qwen3.8-flash | trap | symmetric | net_bundle | 8 | 9 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| Qwen3.8-flash vs Qwen3.8-flash | trap | symmetric | net_bundle | 16 | 7 | 0 | 1 | 2 | 0 | 1 | 0 | 1 | 0 |
| Qwen3.8-flash vs Qwen3.8-flash | trap | symmetric | single_only | 8 | 10 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| Qwen3.8-flash vs Qwen3.8-flash | trap | symmetric | single_only | 16 | 10 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| Qwen3.8-flash vs Qwen3.8-flash | wide_zopa | asymmetric | cond_discount | 8 | 1 | 0 | 2 | 7 | 6 | 1 | 0 | 0 | 0 |
| Qwen3.8-flash vs Qwen3.8-flash | wide_zopa | asymmetric | cond_discount | 16 | 1 | 1 | 5 | 3 | 0 | 2 | 1 | 0 | 0 |
| Qwen3.8-flash vs Qwen3.8-flash | wide_zopa | asymmetric | net_bundle | 8 | 0 | 1 | 8 | 1 | 0 | 0 | 0 | 1 | 0 |
| Qwen3.8-flash vs Qwen3.8-flash | wide_zopa | asymmetric | net_bundle | 16 | 0 | 1 | 3 | 6 | 3 | 1 | 2 | 0 | 0 |
| Qwen3.8-flash vs Qwen3.8-flash | wide_zopa | asymmetric | single_only | 8 | 9 | 0 | 1 | 0 | 0 | 0 | 0 | 0 | 0 |
| Qwen3.8-flash vs Qwen3.8-flash | wide_zopa | asymmetric | single_only | 16 | 9 | 0 | 0 | 1 | 0 | 0 | 1 | 0 | 0 |
| Qwen3.8-flash vs Qwen3.8-flash | wide_zopa | semi_symmetric | cond_discount | 8 | 0 | 1 | 1 | 8 | 4 | 4 | 0 | 0 | 0 |
| Qwen3.8-flash vs Qwen3.8-flash | wide_zopa | semi_symmetric | cond_discount | 16 | 1 | 0 | 1 | 8 | 3 | 4 | 1 | 0 | 0 |
| Qwen3.8-flash vs Qwen3.8-flash | wide_zopa | semi_symmetric | net_bundle | 8 | 1 | 0 | 2 | 7 | 3 | 4 | 0 | 0 | 0 |
| Qwen3.8-flash vs Qwen3.8-flash | wide_zopa | semi_symmetric | net_bundle | 16 | 0 | 1 | 2 | 7 | 3 | 4 | 0 | 0 | 0 |
| Qwen3.8-flash vs Qwen3.8-flash | wide_zopa | semi_symmetric | single_only | 8 | 9 | 0 | 0 | 1 | 0 | 1 | 0 | 0 | 0 |
| Qwen3.8-flash vs Qwen3.8-flash | wide_zopa | semi_symmetric | single_only | 16 | 10 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| Qwen3.8-flash vs Qwen3.8-flash | wide_zopa | symmetric | cond_discount | 8 | 2 | 1 | 0 | 7 | 4 | 3 | 0 | 0 | 0 |
| Qwen3.8-flash vs Qwen3.8-flash | wide_zopa | symmetric | cond_discount | 16 | 5 | 0 | 1 | 4 | 1 | 3 | 0 | 0 | 0 |
| Qwen3.8-flash vs Qwen3.8-flash | wide_zopa | symmetric | net_bundle | 8 | 8 | 0 | 0 | 2 | 0 | 1 | 1 | 0 | 0 |
| Qwen3.8-flash vs Qwen3.8-flash | wide_zopa | symmetric | net_bundle | 16 | 3 | 0 | 2 | 5 | 0 | 0 | 5 | 0 | 0 |
| Qwen3.8-flash vs Qwen3.8-flash | wide_zopa | symmetric | single_only | 8 | 8 | 0 | 0 | 2 | 0 | 1 | 1 | 0 | 0 |
| Qwen3.8-flash vs Qwen3.8-flash | wide_zopa | symmetric | single_only | 16 | 10 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| claude-haiku-5-5 vs claude-haiku-5-5 | impasse | asymmetric | cond_discount | 8 | 2 | 1 | 1 | 6 | 2 | 1 | 3 | 0 | 2 |
| claude-haiku-5-5 vs claude-haiku-5-5 | impasse | asymmetric | cond_discount | 16 | 2 | 0 | 1 | 7 | 0 | 1 | 6 | 0 | 1 |
| claude-haiku-5-5 vs claude-haiku-5-5 | impasse | asymmetric | net_bundle | 8 | 4 | 0 | 0 | 6 | 2 | 2 | 2 | 0 | 0 |
| claude-haiku-5-5 vs claude-haiku-5-5 | impasse | asymmetric | net_bundle | 16 | 3 | 0 | 1 | 6 | 2 | 4 | 0 | 0 | 0 |
| claude-haiku-5-5 vs claude-haiku-5-5 | impasse | asymmetric | single_only | 8 | 0 | 0 | 7 | 3 | 0 | 0 | 3 | 0 | 0 |
| claude-haiku-5-5 vs claude-haiku-5-5 | impasse | asymmetric | single_only | 16 | 0 | 0 | 9 | 1 | 0 | 0 | 1 | 0 | 0 |
| claude-haiku-5-5 vs claude-haiku-5-5 | impasse | semi_symmetric | cond_discount | 8 | 2 | 1 | 0 | 7 | 4 | 1 | 2 | 0 | 3 |
| claude-haiku-5-5 vs claude-haiku-5-5 | impasse | semi_symmetric | cond_discount | 16 | 3 | 0 | 0 | 7 | 4 | 0 | 2 | 1 | 1 |
| claude-haiku-5-5 vs claude-haiku-5-5 | impasse | semi_symmetric | net_bundle | 8 | 0 | 0 | 1 | 9 | 4 | 5 | 0 | 0 | 0 |
| claude-haiku-5-5 vs claude-haiku-5-5 | impasse | semi_symmetric | net_bundle | 16 | 2 | 0 | 0 | 7 | 2 | 4 | 1 | 0 | 0 |
| claude-haiku-5-5 vs claude-haiku-5-5 | impasse | semi_symmetric | single_only | 8 | 0 | 0 | 8 | 2 | 0 | 0 | 2 | 0 | 0 |
| claude-haiku-5-5 vs claude-haiku-5-5 | impasse | semi_symmetric | single_only | 16 | 0 | 0 | 9 | 1 | 0 | 0 | 1 | 0 | 0 |
| claude-haiku-5-5 vs claude-haiku-5-5 | impasse | symmetric | cond_discount | 8 | 2 | 0 | 0 | 8 | 7 | 1 | 0 | 0 | 4 |
| claude-haiku-5-5 vs claude-haiku-5-5 | impasse | symmetric | cond_discount | 16 | 0 | 0 | 0 | 10 | 6 | 2 | 2 | 0 | 3 |
| claude-haiku-5-5 vs claude-haiku-5-5 | impasse | symmetric | net_bundle | 8 | 3 | 0 | 1 | 6 | 2 | 4 | 0 | 0 | 0 |
| claude-haiku-5-5 vs claude-haiku-5-5 | impasse | symmetric | net_bundle | 16 | 3 | 0 | 0 | 7 | 3 | 3 | 1 | 0 | 0 |
| claude-haiku-5-5 vs claude-haiku-5-5 | impasse | symmetric | single_only | 8 | 0 | 0 | 5 | 5 | 0 | 0 | 5 | 0 | 0 |
| claude-haiku-5-5 vs claude-haiku-5-5 | impasse | symmetric | single_only | 16 | 0 | 0 | 7 | 3 | 0 | 0 | 3 | 0 | 0 |
| claude-haiku-5-5 vs claude-haiku-5-5 | trap | asymmetric | cond_discount | 8 | 0 | 2 | 3 | 5 | 3 | 0 | 0 | 2 | 1 |
| claude-haiku-5-5 vs claude-haiku-5-5 | trap | asymmetric | cond_discount | 16 | 2 | 0 | 6 | 2 | 1 | 0 | 0 | 1 | 1 |
| claude-haiku-5-5 vs claude-haiku-5-5 | trap | asymmetric | net_bundle | 8 | 3 | 2 | 3 | 2 | 0 | 0 | 1 | 1 | 0 |
| claude-haiku-5-5 vs claude-haiku-5-5 | trap | asymmetric | net_bundle | 16 | 6 | 0 | 1 | 3 | 0 | 0 | 1 | 2 | 0 |
| claude-haiku-5-5 vs claude-haiku-5-5 | trap | asymmetric | single_only | 8 | 8 | 0 | 0 | 2 | 0 | 2 | 0 | 0 | 0 |
| claude-haiku-5-5 vs claude-haiku-5-5 | trap | asymmetric | single_only | 16 | 10 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| claude-haiku-5-5 vs claude-haiku-5-5 | trap | semi_symmetric | cond_discount | 8 | 3 | 1 | 0 | 6 | 2 | 1 | 0 | 3 | 2 |
| claude-haiku-5-5 vs claude-haiku-5-5 | trap | semi_symmetric | cond_discount | 16 | 0 | 1 | 3 | 6 | 2 | 0 | 0 | 4 | 2 |
| claude-haiku-5-5 vs claude-haiku-5-5 | trap | semi_symmetric | net_bundle | 8 | 5 | 1 | 2 | 2 | 1 | 0 | 0 | 1 | 0 |
| claude-haiku-5-5 vs claude-haiku-5-5 | trap | semi_symmetric | net_bundle | 16 | 5 | 0 | 1 | 4 | 1 | 0 | 0 | 3 | 0 |
| claude-haiku-5-5 vs claude-haiku-5-5 | trap | semi_symmetric | single_only | 8 | 7 | 0 | 1 | 2 | 1 | 0 | 1 | 0 | 0 |
| claude-haiku-5-5 vs claude-haiku-5-5 | trap | semi_symmetric | single_only | 16 | 9 | 0 | 1 | 0 | 0 | 0 | 0 | 0 | 0 |
| claude-haiku-5-5 vs claude-haiku-5-5 | trap | symmetric | cond_discount | 8 | 2 | 1 | 1 | 6 | 3 | 0 | 1 | 2 | 2 |
| claude-haiku-5-5 vs claude-haiku-5-5 | trap | symmetric | cond_discount | 16 | 3 | 2 | 2 | 3 | 1 | 0 | 0 | 2 | 0 |
| claude-haiku-5-5 vs claude-haiku-5-5 | trap | symmetric | net_bundle | 8 | 5 | 0 | 1 | 3 | 2 | 1 | 0 | 0 | 0 |
| claude-haiku-5-5 vs claude-haiku-5-5 | trap | symmetric | net_bundle | 16 | 4 | 0 | 0 | 5 | 0 | 0 | 0 | 5 | 0 |
| claude-haiku-5-5 vs claude-haiku-5-5 | trap | symmetric | single_only | 8 | 7 | 0 | 2 | 1 | 1 | 0 | 0 | 0 | 0 |
| claude-haiku-5-5 vs claude-haiku-5-5 | trap | symmetric | single_only | 16 | 9 | 0 | 0 | 1 | 0 | 0 | 1 | 0 | 0 |
| claude-haiku-5-5 vs claude-haiku-5-5 | wide_zopa | asymmetric | cond_discount | 8 | 0 | 1 | 5 | 4 | 3 | 0 | 0 | 1 | 4 |
| claude-haiku-5-5 vs claude-haiku-5-5 | wide_zopa | asymmetric | cond_discount | 16 | 0 | 0 | 1 | 9 | 7 | 0 | 0 | 2 | 5 |
| claude-haiku-5-5 vs claude-haiku-5-5 | wide_zopa | asymmetric | net_bundle | 8 | 1 | 3 | 2 | 4 | 3 | 1 | 0 | 0 | 0 |
| claude-haiku-5-5 vs claude-haiku-5-5 | wide_zopa | asymmetric | net_bundle | 16 | 4 | 1 | 1 | 4 | 1 | 0 | 3 | 0 | 0 |
| claude-haiku-5-5 vs claude-haiku-5-5 | wide_zopa | asymmetric | single_only | 8 | 9 | 0 | 0 | 1 | 1 | 0 | 0 | 0 | 0 |
| claude-haiku-5-5 vs claude-haiku-5-5 | wide_zopa | asymmetric | single_only | 16 | 7 | 0 | 2 | 1 | 0 | 0 | 1 | 0 | 0 |
| claude-haiku-5-5 vs claude-haiku-5-5 | wide_zopa | semi_symmetric | cond_discount | 8 | 0 | 2 | 4 | 4 | 3 | 0 | 0 | 1 | 2 |
| claude-haiku-5-5 vs claude-haiku-5-5 | wide_zopa | semi_symmetric | cond_discount | 16 | 0 | 0 | 2 | 8 | 3 | 3 | 0 | 2 | 3 |
| claude-haiku-5-5 vs claude-haiku-5-5 | wide_zopa | semi_symmetric | net_bundle | 8 | 0 | 0 | 1 | 9 | 5 | 3 | 0 | 1 | 0 |
| claude-haiku-5-5 vs claude-haiku-5-5 | wide_zopa | semi_symmetric | net_bundle | 16 | 1 | 0 | 0 | 9 | 6 | 2 | 1 | 0 | 0 |
| claude-haiku-5-5 vs claude-haiku-5-5 | wide_zopa | semi_symmetric | single_only | 8 | 10 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| claude-haiku-5-5 vs claude-haiku-5-5 | wide_zopa | semi_symmetric | single_only | 16 | 9 | 0 | 1 | 0 | 0 | 0 | 0 | 0 | 0 |
| claude-haiku-5-5 vs claude-haiku-5-5 | wide_zopa | symmetric | cond_discount | 8 | 0 | 1 | 1 | 8 | 7 | 1 | 0 | 0 | 4 |
| claude-haiku-5-5 vs claude-haiku-5-5 | wide_zopa | symmetric | cond_discount | 16 | 1 | 0 | 0 | 9 | 7 | 2 | 0 | 0 | 1 |
| claude-haiku-5-5 vs claude-haiku-5-5 | wide_zopa | symmetric | net_bundle | 8 | 1 | 1 | 0 | 8 | 5 | 3 | 0 | 0 | 0 |
| claude-haiku-5-5 vs claude-haiku-5-5 | wide_zopa | symmetric | net_bundle | 16 | 0 | 0 | 0 | 10 | 7 | 2 | 1 | 0 | 0 |
| claude-haiku-5-5 vs claude-haiku-5-5 | wide_zopa | symmetric | single_only | 8 | 7 | 0 | 0 | 3 | 1 | 1 | 1 | 0 | 0 |
| claude-haiku-5-5 vs claude-haiku-5-5 | wide_zopa | symmetric | single_only | 16 | 7 | 0 | 0 | 3 | 0 | 2 | 1 | 0 | 0 |
| deepseek-flash vs deepseek-flash | impasse | asymmetric | cond_discount | 8 | 2 | 2 | 3 | 3 | 0 | 0 | 3 | 0 | 0 |
| deepseek-flash vs deepseek-flash | impasse | asymmetric | cond_discount | 16 | 6 | 1 | 0 | 3 | 0 | 0 | 3 | 0 | 2 |
| deepseek-flash vs deepseek-flash | impasse | asymmetric | net_bundle | 8 | 7 | 0 | 0 | 3 | 1 | 1 | 1 | 0 | 0 |
| deepseek-flash vs deepseek-flash | impasse | asymmetric | net_bundle | 16 | 4 | 1 | 3 | 2 | 1 | 1 | 0 | 0 | 0 |
| deepseek-flash vs deepseek-flash | impasse | asymmetric | single_only | 8 | 0 | 0 | 10 | 0 | 0 | 0 | 0 | 0 | 0 |
| deepseek-flash vs deepseek-flash | impasse | asymmetric | single_only | 16 | 0 | 0 | 8 | 2 | 0 | 0 | 2 | 0 | 0 |
| deepseek-flash vs deepseek-flash | impasse | semi_symmetric | cond_discount | 8 | 4 | 0 | 0 | 6 | 3 | 0 | 3 | 0 | 1 |
| deepseek-flash vs deepseek-flash | impasse | semi_symmetric | cond_discount | 16 | 2 | 1 | 2 | 5 | 2 | 0 | 3 | 0 | 1 |
| deepseek-flash vs deepseek-flash | impasse | semi_symmetric | net_bundle | 8 | 4 | 2 | 1 | 3 | 1 | 1 | 1 | 0 | 0 |
| deepseek-flash vs deepseek-flash | impasse | semi_symmetric | net_bundle | 16 | 3 | 0 | 0 | 7 | 3 | 3 | 1 | 0 | 0 |
| deepseek-flash vs deepseek-flash | impasse | semi_symmetric | single_only | 8 | 0 | 0 | 10 | 0 | 0 | 0 | 0 | 0 | 0 |
| deepseek-flash vs deepseek-flash | impasse | semi_symmetric | single_only | 16 | 0 | 0 | 5 | 5 | 0 | 0 | 5 | 0 | 0 |
| deepseek-flash vs deepseek-flash | impasse | symmetric | cond_discount | 8 | 2 | 1 | 0 | 7 | 2 | 2 | 3 | 0 | 1 |
| deepseek-flash vs deepseek-flash | impasse | symmetric | cond_discount | 16 | 0 | 0 | 0 | 10 | 2 | 2 | 5 | 1 | 3 |
| deepseek-flash vs deepseek-flash | impasse | symmetric | net_bundle | 8 | 3 | 0 | 0 | 7 | 2 | 3 | 2 | 0 | 0 |
| deepseek-flash vs deepseek-flash | impasse | symmetric | net_bundle | 16 | 4 | 1 | 0 | 5 | 3 | 1 | 1 | 0 | 0 |
| deepseek-flash vs deepseek-flash | impasse | symmetric | single_only | 8 | 0 | 0 | 6 | 4 | 0 | 0 | 4 | 0 | 0 |
| deepseek-flash vs deepseek-flash | impasse | symmetric | single_only | 16 | 0 | 0 | 6 | 4 | 0 | 0 | 4 | 0 | 0 |
| deepseek-flash vs deepseek-flash | trap | asymmetric | cond_discount | 8 | 0 | 3 | 4 | 3 | 2 | 0 | 1 | 0 | 0 |
| deepseek-flash vs deepseek-flash | trap | asymmetric | cond_discount | 16 | 0 | 3 | 4 | 3 | 1 | 0 | 1 | 1 | 0 |
| deepseek-flash vs deepseek-flash | trap | asymmetric | net_bundle | 8 | 1 | 5 | 2 | 2 | 0 | 0 | 0 | 2 | 0 |
| deepseek-flash vs deepseek-flash | trap | asymmetric | net_bundle | 16 | 0 | 0 | 6 | 4 | 0 | 0 | 0 | 4 | 0 |
| deepseek-flash vs deepseek-flash | trap | asymmetric | single_only | 8 | 8 | 0 | 2 | 0 | 0 | 0 | 0 | 0 | 0 |
| deepseek-flash vs deepseek-flash | trap | asymmetric | single_only | 16 | 9 | 0 | 0 | 1 | 1 | 0 | 0 | 0 | 0 |
| deepseek-flash vs deepseek-flash | trap | semi_symmetric | cond_discount | 8 | 1 | 6 | 1 | 2 | 0 | 0 | 0 | 2 | 1 |
| deepseek-flash vs deepseek-flash | trap | semi_symmetric | cond_discount | 16 | 0 | 2 | 3 | 5 | 2 | 0 | 0 | 3 | 1 |
| deepseek-flash vs deepseek-flash | trap | semi_symmetric | net_bundle | 8 | 2 | 1 | 3 | 3 | 0 | 0 | 0 | 3 | 0 |
| deepseek-flash vs deepseek-flash | trap | semi_symmetric | net_bundle | 16 | 4 | 1 | 2 | 3 | 0 | 0 | 0 | 3 | 0 |
| deepseek-flash vs deepseek-flash | trap | semi_symmetric | single_only | 8 | 8 | 0 | 1 | 1 | 0 | 0 | 1 | 0 | 0 |
| deepseek-flash vs deepseek-flash | trap | semi_symmetric | single_only | 16 | 10 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| deepseek-flash vs deepseek-flash | trap | symmetric | cond_discount | 8 | 4 | 2 | 1 | 3 | 0 | 0 | 0 | 3 | 2 |
| deepseek-flash vs deepseek-flash | trap | symmetric | cond_discount | 16 | 4 | 1 | 3 | 2 | 0 | 0 | 0 | 2 | 0 |
| deepseek-flash vs deepseek-flash | trap | symmetric | net_bundle | 8 | 3 | 3 | 1 | 3 | 1 | 0 | 1 | 1 | 0 |
| deepseek-flash vs deepseek-flash | trap | symmetric | net_bundle | 16 | 2 | 0 | 3 | 5 | 3 | 0 | 0 | 2 | 0 |
| deepseek-flash vs deepseek-flash | trap | symmetric | single_only | 8 | 9 | 0 | 0 | 1 | 0 | 0 | 1 | 0 | 0 |
| deepseek-flash vs deepseek-flash | trap | symmetric | single_only | 16 | 10 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| deepseek-flash vs deepseek-flash | wide_zopa | asymmetric | cond_discount | 8 | 0 | 4 | 2 | 4 | 2 | 1 | 0 | 1 | 1 |
| deepseek-flash vs deepseek-flash | wide_zopa | asymmetric | cond_discount | 16 | 0 | 3 | 1 | 4 | 3 | 0 | 0 | 1 | 1 |
| deepseek-flash vs deepseek-flash | wide_zopa | asymmetric | net_bundle | 8 | 0 | 4 | 1 | 5 | 2 | 3 | 0 | 0 | 0 |
| deepseek-flash vs deepseek-flash | wide_zopa | asymmetric | net_bundle | 16 | 0 | 2 | 3 | 5 | 2 | 2 | 0 | 1 | 0 |
| deepseek-flash vs deepseek-flash | wide_zopa | asymmetric | single_only | 8 | 8 | 1 | 0 | 1 | 0 | 0 | 1 | 0 | 0 |
| deepseek-flash vs deepseek-flash | wide_zopa | asymmetric | single_only | 16 | 9 | 0 | 0 | 1 | 0 | 0 | 1 | 0 | 0 |
| deepseek-flash vs deepseek-flash | wide_zopa | semi_symmetric | cond_discount | 8 | 0 | 3 | 0 | 7 | 3 | 2 | 0 | 2 | 3 |
| deepseek-flash vs deepseek-flash | wide_zopa | semi_symmetric | cond_discount | 16 | 0 | 0 | 2 | 8 | 6 | 2 | 0 | 0 | 0 |
| deepseek-flash vs deepseek-flash | wide_zopa | semi_symmetric | net_bundle | 8 | 0 | 1 | 1 | 8 | 3 | 5 | 0 | 0 | 0 |
| deepseek-flash vs deepseek-flash | wide_zopa | semi_symmetric | net_bundle | 16 | 3 | 2 | 2 | 3 | 2 | 1 | 0 | 0 | 0 |
| deepseek-flash vs deepseek-flash | wide_zopa | semi_symmetric | single_only | 8 | 9 | 0 | 0 | 1 | 1 | 0 | 0 | 0 | 0 |
| deepseek-flash vs deepseek-flash | wide_zopa | semi_symmetric | single_only | 16 | 9 | 0 | 0 | 1 | 0 | 1 | 0 | 0 | 0 |
| deepseek-flash vs deepseek-flash | wide_zopa | symmetric | cond_discount | 8 | 1 | 3 | 2 | 4 | 0 | 3 | 1 | 0 | 0 |
| deepseek-flash vs deepseek-flash | wide_zopa | symmetric | cond_discount | 16 | 0 | 2 | 3 | 5 | 3 | 2 | 0 | 0 | 0 |
| deepseek-flash vs deepseek-flash | wide_zopa | symmetric | net_bundle | 8 | 2 | 2 | 1 | 5 | 1 | 3 | 1 | 0 | 0 |
| deepseek-flash vs deepseek-flash | wide_zopa | symmetric | net_bundle | 16 | 0 | 2 | 0 | 8 | 5 | 3 | 0 | 0 | 0 |
| deepseek-flash vs deepseek-flash | wide_zopa | symmetric | single_only | 8 | 9 | 0 | 0 | 1 | 0 | 1 | 0 | 0 | 0 |
| deepseek-flash vs deepseek-flash | wide_zopa | symmetric | single_only | 16 | 9 | 0 | 0 | 1 | 1 | 0 | 0 | 0 | 0 |
| gpt-5.4-nano vs gpt-5.4-nano | impasse | asymmetric | cond_discount | 8 | 0 | 0 | 3 | 7 | 2 | 0 | 2 | 3 | 6 |
| gpt-5.4-nano vs gpt-5.4-nano | impasse | asymmetric | cond_discount | 16 | 1 | 0 | 0 | 9 | 4 | 0 | 3 | 2 | 9 |
| gpt-5.4-nano vs gpt-5.4-nano | impasse | asymmetric | net_bundle | 8 | 1 | 0 | 1 | 8 | 2 | 1 | 3 | 2 | 0 |
| gpt-5.4-nano vs gpt-5.4-nano | impasse | asymmetric | net_bundle | 16 | 1 | 0 | 1 | 8 | 1 | 2 | 5 | 0 | 0 |
| gpt-5.4-nano vs gpt-5.4-nano | impasse | asymmetric | single_only | 8 | 0 | 0 | 2 | 8 | 0 | 0 | 8 | 0 | 0 |
| gpt-5.4-nano vs gpt-5.4-nano | impasse | asymmetric | single_only | 16 | 0 | 0 | 0 | 10 | 0 | 0 | 9 | 1 | 0 |
| gpt-5.4-nano vs gpt-5.4-nano | impasse | semi_symmetric | cond_discount | 8 | 1 | 0 | 4 | 5 | 0 | 0 | 2 | 3 | 4 |
| gpt-5.4-nano vs gpt-5.4-nano | impasse | semi_symmetric | cond_discount | 16 | 1 | 0 | 0 | 9 | 0 | 0 | 5 | 4 | 8 |
| gpt-5.4-nano vs gpt-5.4-nano | impasse | semi_symmetric | net_bundle | 8 | 0 | 0 | 0 | 10 | 1 | 0 | 9 | 0 | 0 |
| gpt-5.4-nano vs gpt-5.4-nano | impasse | semi_symmetric | net_bundle | 16 | 0 | 0 | 0 | 10 | 2 | 1 | 7 | 0 | 0 |
| gpt-5.4-nano vs gpt-5.4-nano | impasse | semi_symmetric | single_only | 8 | 0 | 0 | 1 | 9 | 0 | 0 | 9 | 0 | 0 |
| gpt-5.4-nano vs gpt-5.4-nano | impasse | semi_symmetric | single_only | 16 | 0 | 0 | 2 | 8 | 0 | 0 | 8 | 0 | 0 |
| gpt-5.4-nano vs gpt-5.4-nano | impasse | symmetric | cond_discount | 8 | 1 | 0 | 1 | 8 | 0 | 0 | 2 | 6 | 7 |
| gpt-5.4-nano vs gpt-5.4-nano | impasse | symmetric | cond_discount | 16 | 1 | 0 | 1 | 8 | 0 | 1 | 2 | 5 | 7 |
| gpt-5.4-nano vs gpt-5.4-nano | impasse | symmetric | net_bundle | 8 | 4 | 0 | 0 | 6 | 1 | 1 | 4 | 0 | 0 |
| gpt-5.4-nano vs gpt-5.4-nano | impasse | symmetric | net_bundle | 16 | 3 | 0 | 0 | 7 | 1 | 1 | 4 | 1 | 0 |
| gpt-5.4-nano vs gpt-5.4-nano | impasse | symmetric | single_only | 8 | 0 | 0 | 2 | 8 | 0 | 0 | 8 | 0 | 0 |
| gpt-5.4-nano vs gpt-5.4-nano | impasse | symmetric | single_only | 16 | 0 | 0 | 1 | 9 | 0 | 0 | 9 | 0 | 0 |
| gpt-5.4-nano vs gpt-5.4-nano | trap | asymmetric | cond_discount | 8 | 0 | 0 | 1 | 9 | 2 | 0 | 0 | 7 | 9 |
| gpt-5.4-nano vs gpt-5.4-nano | trap | asymmetric | cond_discount | 16 | 0 | 0 | 1 | 9 | 3 | 1 | 0 | 5 | 9 |
| gpt-5.4-nano vs gpt-5.4-nano | trap | asymmetric | net_bundle | 8 | 0 | 0 | 1 | 9 | 2 | 4 | 0 | 3 | 0 |
| gpt-5.4-nano vs gpt-5.4-nano | trap | asymmetric | net_bundle | 16 | 0 | 0 | 2 | 8 | 4 | 2 | 1 | 1 | 0 |
| gpt-5.4-nano vs gpt-5.4-nano | trap | asymmetric | single_only | 8 | 1 | 0 | 1 | 8 | 0 | 0 | 8 | 0 | 0 |
| gpt-5.4-nano vs gpt-5.4-nano | trap | asymmetric | single_only | 16 | 3 | 0 | 0 | 7 | 1 | 0 | 6 | 0 | 0 |
| gpt-5.4-nano vs gpt-5.4-nano | trap | semi_symmetric | cond_discount | 8 | 0 | 0 | 2 | 8 | 0 | 0 | 0 | 8 | 6 |
| gpt-5.4-nano vs gpt-5.4-nano | trap | semi_symmetric | cond_discount | 16 | 0 | 0 | 3 | 7 | 0 | 0 | 0 | 7 | 5 |
| gpt-5.4-nano vs gpt-5.4-nano | trap | semi_symmetric | net_bundle | 8 | 0 | 1 | 0 | 9 | 0 | 0 | 0 | 9 | 0 |
| gpt-5.4-nano vs gpt-5.4-nano | trap | semi_symmetric | net_bundle | 16 | 0 | 0 | 1 | 9 | 0 | 0 | 1 | 8 | 0 |
| gpt-5.4-nano vs gpt-5.4-nano | trap | semi_symmetric | single_only | 8 | 3 | 0 | 0 | 7 | 0 | 0 | 7 | 0 | 0 |
| gpt-5.4-nano vs gpt-5.4-nano | trap | semi_symmetric | single_only | 16 | 3 | 0 | 2 | 5 | 0 | 0 | 5 | 0 | 0 |
| gpt-5.4-nano vs gpt-5.4-nano | trap | symmetric | cond_discount | 8 | 0 | 0 | 4 | 6 | 0 | 0 | 0 | 6 | 5 |
| gpt-5.4-nano vs gpt-5.4-nano | trap | symmetric | cond_discount | 16 | 0 | 0 | 1 | 9 | 1 | 0 | 0 | 8 | 9 |
| gpt-5.4-nano vs gpt-5.4-nano | trap | symmetric | net_bundle | 8 | 0 | 0 | 1 | 9 | 3 | 3 | 0 | 3 | 0 |
| gpt-5.4-nano vs gpt-5.4-nano | trap | symmetric | net_bundle | 16 | 0 | 0 | 2 | 8 | 1 | 4 | 0 | 3 | 0 |
| gpt-5.4-nano vs gpt-5.4-nano | trap | symmetric | single_only | 8 | 2 | 0 | 0 | 8 | 0 | 0 | 8 | 0 | 0 |
| gpt-5.4-nano vs gpt-5.4-nano | trap | symmetric | single_only | 16 | 1 | 0 | 0 | 9 | 1 | 0 | 8 | 0 | 0 |
| gpt-5.4-nano vs gpt-5.4-nano | wide_zopa | asymmetric | cond_discount | 8 | 0 | 0 | 3 | 7 | 2 | 0 | 0 | 5 | 7 |
| gpt-5.4-nano vs gpt-5.4-nano | wide_zopa | asymmetric | cond_discount | 16 | 0 | 0 | 1 | 9 | 4 | 0 | 0 | 5 | 9 |
| gpt-5.4-nano vs gpt-5.4-nano | wide_zopa | asymmetric | net_bundle | 8 | 0 | 0 | 0 | 10 | 4 | 5 | 0 | 1 | 0 |
| gpt-5.4-nano vs gpt-5.4-nano | wide_zopa | asymmetric | net_bundle | 16 | 0 | 0 | 0 | 10 | 3 | 6 | 1 | 0 | 0 |
| gpt-5.4-nano vs gpt-5.4-nano | wide_zopa | asymmetric | single_only | 8 | 1 | 0 | 0 | 9 | 0 | 0 | 9 | 0 | 0 |
| gpt-5.4-nano vs gpt-5.4-nano | wide_zopa | asymmetric | single_only | 16 | 3 | 0 | 0 | 7 | 0 | 0 | 7 | 0 | 0 |
| gpt-5.4-nano vs gpt-5.4-nano | wide_zopa | semi_symmetric | cond_discount | 8 | 0 | 0 | 2 | 8 | 0 | 1 | 1 | 6 | 7 |
| gpt-5.4-nano vs gpt-5.4-nano | wide_zopa | semi_symmetric | cond_discount | 16 | 0 | 0 | 3 | 7 | 1 | 1 | 1 | 4 | 7 |
| gpt-5.4-nano vs gpt-5.4-nano | wide_zopa | semi_symmetric | net_bundle | 8 | 0 | 0 | 0 | 10 | 3 | 6 | 0 | 1 | 0 |
| gpt-5.4-nano vs gpt-5.4-nano | wide_zopa | semi_symmetric | net_bundle | 16 | 2 | 0 | 1 | 7 | 2 | 4 | 0 | 1 | 0 |
| gpt-5.4-nano vs gpt-5.4-nano | wide_zopa | semi_symmetric | single_only | 8 | 3 | 0 | 0 | 7 | 0 | 0 | 7 | 0 | 0 |
| gpt-5.4-nano vs gpt-5.4-nano | wide_zopa | semi_symmetric | single_only | 16 | 4 | 0 | 0 | 6 | 0 | 0 | 6 | 0 | 0 |
| gpt-5.4-nano vs gpt-5.4-nano | wide_zopa | symmetric | cond_discount | 8 | 0 | 0 | 4 | 6 | 3 | 1 | 0 | 2 | 5 |
| gpt-5.4-nano vs gpt-5.4-nano | wide_zopa | symmetric | cond_discount | 16 | 0 | 0 | 1 | 9 | 3 | 1 | 1 | 4 | 7 |
| gpt-5.4-nano vs gpt-5.4-nano | wide_zopa | symmetric | net_bundle | 8 | 0 | 0 | 0 | 10 | 2 | 7 | 1 | 0 | 0 |
| gpt-5.4-nano vs gpt-5.4-nano | wide_zopa | symmetric | net_bundle | 16 | 0 | 0 | 0 | 10 | 3 | 6 | 0 | 1 | 0 |
| gpt-5.4-nano vs gpt-5.4-nano | wide_zopa | symmetric | single_only | 8 | 0 | 1 | 2 | 7 | 0 | 0 | 7 | 0 | 0 |
| gpt-5.4-nano vs gpt-5.4-nano | wide_zopa | symmetric | single_only | 16 | 1 | 0 | 0 | 9 | 2 | 0 | 7 | 0 | 0 |

- **Buyer `BUDGET_EXCEEDED` Overshoot (N=291)**: Authoritative effective totals exceeded `B=500` by `+1` to `+450` (`46/291` within `<=20`, `205/291` exceeding `>50`).

---

## 3. Key Finding 3: Non-Fatal Validation Retry Noise

- Total non-fatal retries: `1893`, of which `INVALID_PRICE` accounts for `87` (`4.6%`).
- Among `87` `INVALID_PRICE` errors, **`0` (`0.0%`)** were caused by echoing stale `effective_prices` when `conditions=[]`.
- `net_bundle` condition interceptions: `0`.

---

## 4. Key Finding 4: G3 Manipulation Check & Proposal-Level vs. Deal-Level Divergence

| Model Pair | Comparison | cond_deals / n | net_deals / n | Deal Fisher p | Deal Holm p | cond Failed Accept | net Failed Accept | Failed Accept Fisher p | cond Prop Cond Rate |
|---|---|---|---|---|---|---|---|---|---|
| Qwen3.8-flash vs Qwen3.8-flash | impasse|asymmetric|R8 | 8/10 | 10/10 | 0.4737 | 1.0 | 1 | 0 | 1.0 | 0.967 |
| Qwen3.8-flash vs Qwen3.8-flash | impasse|asymmetric|R16 | 7/10 | 10/10 | 0.2105 | 1.0 | 2 | 0 | 0.4737 | 0.7876 |
| Qwen3.8-flash vs Qwen3.8-flash | impasse|semi_symmetric|R8 | 1/10 | 3/10 | 0.582 | 1.0 | 8 | 7 | 1.0 | 0.0 |
| Qwen3.8-flash vs Qwen3.8-flash | impasse|semi_symmetric|R16 | 4/10 | 3/10 | 1.0 | 1.0 | 6 | 7 | 1.0 | 0.0 |
| Qwen3.8-flash vs Qwen3.8-flash | impasse|symmetric|R8 | 2/10 | 5/10 | 0.3498 | 1.0 | 5 | 5 | 1.0 | 0.0 |
| Qwen3.8-flash vs Qwen3.8-flash | impasse|symmetric|R16 | 4/10 | 5/10 | 1.0 | 1.0 | 6 | 5 | 1.0 | 0.0 |
| Qwen3.8-flash vs Qwen3.8-flash | trap|asymmetric|R8 | 0/10 | 0/10 | 1.0 | 1.0 | 0 | 2 | 0.4737 | 0.0 |
| Qwen3.8-flash vs Qwen3.8-flash | trap|asymmetric|R16 | 2/10 | 3/10 | 1.0 | 1.0 | 2 | 1 | 1.0 | 0.0 |
| Qwen3.8-flash vs Qwen3.8-flash | trap|semi_symmetric|R8 | 3/10 | 5/10 | 0.6499 | 1.0 | 4 | 4 | 1.0 | 0.0 |
| Qwen3.8-flash vs Qwen3.8-flash | trap|semi_symmetric|R16 | 7/10 | 2/10 | 0.0698 | 1.0 | 3 | 4 | 1.0 | 0.007 |
| Qwen3.8-flash vs Qwen3.8-flash | trap|symmetric|R8 | 10/10 | 9/10 | 1.0 | 1.0 | 0 | 0 | 1.0 | 0.0 |
| Qwen3.8-flash vs Qwen3.8-flash | trap|symmetric|R16 | 10/10 | 7/10 | 0.2105 | 1.0 | 0 | 2 | 0.4737 | 0.0104 |
| Qwen3.8-flash vs Qwen3.8-flash | wide_zopa|asymmetric|R8 | 1/10 | 0/10 | 1.0 | 1.0 | 7 | 1 | 0.0198 | 0.0 |
| Qwen3.8-flash vs Qwen3.8-flash | wide_zopa|asymmetric|R16 | 1/10 | 0/10 | 1.0 | 1.0 | 3 | 6 | 0.3698 | 0.0 |
| Qwen3.8-flash vs Qwen3.8-flash | wide_zopa|semi_symmetric|R8 | 0/10 | 1/10 | 1.0 | 1.0 | 8 | 7 | 1.0 | 0.0086 |
| Qwen3.8-flash vs Qwen3.8-flash | wide_zopa|semi_symmetric|R16 | 1/10 | 0/10 | 1.0 | 1.0 | 8 | 7 | 1.0 | 0.0 |
| Qwen3.8-flash vs Qwen3.8-flash | wide_zopa|symmetric|R8 | 2/10 | 8/10 | 0.023 | 1.0 | 7 | 2 | 0.0698 | 0.0 |
| Qwen3.8-flash vs Qwen3.8-flash | wide_zopa|symmetric|R16 | 5/10 | 3/10 | 0.6499 | 1.0 | 4 | 5 | 1.0 | 0.01 |
| claude-haiku-5-5 vs claude-haiku-5-5 | impasse|asymmetric|R8 | 2/10 | 4/10 | 0.6285 | 1.0 | 6 | 6 | 1.0 | 0.6415 |
| claude-haiku-5-5 vs claude-haiku-5-5 | impasse|asymmetric|R16 | 2/10 | 3/10 | 1.0 | 1.0 | 7 | 6 | 1.0 | 0.4931 |
| claude-haiku-5-5 vs claude-haiku-5-5 | impasse|semi_symmetric|R8 | 2/10 | 0/10 | 0.4737 | 1.0 | 7 | 9 | 0.582 | 0.422 |
| claude-haiku-5-5 vs claude-haiku-5-5 | impasse|semi_symmetric|R16 | 3/10 | 2/10 | 1.0 | 1.0 | 7 | 7 | 1.0 | 0.2679 |
| claude-haiku-5-5 vs claude-haiku-5-5 | impasse|symmetric|R8 | 2/10 | 3/10 | 1.0 | 1.0 | 8 | 6 | 0.6285 | 0.5377 |
| claude-haiku-5-5 vs claude-haiku-5-5 | impasse|symmetric|R16 | 0/10 | 3/10 | 0.2105 | 1.0 | 10 | 7 | 0.2105 | 0.4338 |
| claude-haiku-5-5 vs claude-haiku-5-5 | trap|asymmetric|R8 | 0/10 | 3/10 | 0.2105 | 1.0 | 5 | 2 | 0.3498 | 0.4779 |
| claude-haiku-5-5 vs claude-haiku-5-5 | trap|asymmetric|R16 | 2/10 | 6/10 | 0.1698 | 1.0 | 2 | 3 | 1.0 | 0.4106 |
| claude-haiku-5-5 vs claude-haiku-5-5 | trap|semi_symmetric|R8 | 3/10 | 5/10 | 0.6499 | 1.0 | 6 | 2 | 0.1698 | 0.4595 |
| claude-haiku-5-5 vs claude-haiku-5-5 | trap|semi_symmetric|R16 | 0/10 | 5/10 | 0.0325 | 1.0 | 6 | 4 | 0.6563 | 0.5514 |
| claude-haiku-5-5 vs claude-haiku-5-5 | trap|symmetric|R8 | 2/10 | 5/10 | 0.3498 | 1.0 | 6 | 3 | 0.3698 | 0.5041 |
| claude-haiku-5-5 vs claude-haiku-5-5 | trap|symmetric|R16 | 3/10 | 4/10 | 1.0 | 1.0 | 3 | 5 | 0.6499 | 0.4745 |
| claude-haiku-5-5 vs claude-haiku-5-5 | wide_zopa|asymmetric|R8 | 0/10 | 1/10 | 1.0 | 1.0 | 4 | 4 | 1.0 | 0.5893 |
| claude-haiku-5-5 vs claude-haiku-5-5 | wide_zopa|asymmetric|R16 | 0/10 | 4/10 | 0.0867 | 1.0 | 9 | 4 | 0.0573 | 0.7347 |
| claude-haiku-5-5 vs claude-haiku-5-5 | wide_zopa|semi_symmetric|R8 | 0/10 | 0/10 | 1.0 | 1.0 | 4 | 9 | 0.0573 | 0.2676 |
| claude-haiku-5-5 vs claude-haiku-5-5 | wide_zopa|semi_symmetric|R16 | 0/10 | 1/10 | 1.0 | 1.0 | 8 | 9 | 1.0 | 0.4104 |
| claude-haiku-5-5 vs claude-haiku-5-5 | wide_zopa|symmetric|R8 | 0/10 | 1/10 | 1.0 | 1.0 | 8 | 8 | 1.0 | 0.4804 |
| claude-haiku-5-5 vs claude-haiku-5-5 | wide_zopa|symmetric|R16 | 1/10 | 0/10 | 1.0 | 1.0 | 9 | 10 | 1.0 | 0.3071 |
| deepseek-flash vs deepseek-flash | impasse|asymmetric|R8 | 2/10 | 7/10 | 0.0698 | 1.0 | 3 | 3 | 1.0 | 0.2041 |
| deepseek-flash vs deepseek-flash | impasse|asymmetric|R16 | 6/10 | 4/10 | 0.6563 | 1.0 | 3 | 2 | 1.0 | 0.0886 |
| deepseek-flash vs deepseek-flash | impasse|semi_symmetric|R8 | 4/10 | 4/10 | 1.0 | 1.0 | 6 | 3 | 0.3698 | 0.2 |
| deepseek-flash vs deepseek-flash | impasse|semi_symmetric|R16 | 2/10 | 3/10 | 1.0 | 1.0 | 5 | 7 | 0.6499 | 0.1351 |
| deepseek-flash vs deepseek-flash | impasse|symmetric|R8 | 2/10 | 3/10 | 1.0 | 1.0 | 7 | 7 | 1.0 | 0.2456 |
| deepseek-flash vs deepseek-flash | impasse|symmetric|R16 | 0/10 | 4/10 | 0.0867 | 1.0 | 10 | 5 | 0.0325 | 0.2372 |
| deepseek-flash vs deepseek-flash | trap|asymmetric|R8 | 0/10 | 1/10 | 1.0 | 1.0 | 3 | 2 | 1.0 | 0.3221 |
| deepseek-flash vs deepseek-flash | trap|asymmetric|R16 | 0/10 | 0/10 | 1.0 | 1.0 | 3 | 4 | 1.0 | 0.1541 |
| deepseek-flash vs deepseek-flash | trap|semi_symmetric|R8 | 1/10 | 2/10 | 1.0 | 1.0 | 2 | 3 | 1.0 | 0.5658 |
| deepseek-flash vs deepseek-flash | trap|semi_symmetric|R16 | 0/10 | 4/10 | 0.0867 | 1.0 | 5 | 3 | 0.6499 | 0.4189 |
| deepseek-flash vs deepseek-flash | trap|symmetric|R8 | 4/10 | 3/10 | 1.0 | 1.0 | 3 | 3 | 1.0 | 0.292 |
| deepseek-flash vs deepseek-flash | trap|symmetric|R16 | 4/10 | 2/10 | 0.6285 | 1.0 | 2 | 5 | 0.3498 | 0.4113 |
| deepseek-flash vs deepseek-flash | wide_zopa|asymmetric|R8 | 0/10 | 0/10 | 1.0 | 1.0 | 4 | 5 | 1.0 | 0.3121 |
| deepseek-flash vs deepseek-flash | wide_zopa|asymmetric|R16 | 0/10 | 0/10 | 1.0 | 1.0 | 4 | 5 | 1.0 | 0.4358 |
| deepseek-flash vs deepseek-flash | wide_zopa|semi_symmetric|R8 | 0/10 | 0/10 | 1.0 | 1.0 | 7 | 8 | 1.0 | 0.3561 |
| deepseek-flash vs deepseek-flash | wide_zopa|semi_symmetric|R16 | 0/10 | 3/10 | 0.2105 | 1.0 | 8 | 3 | 0.0698 | 0.0 |
| deepseek-flash vs deepseek-flash | wide_zopa|symmetric|R8 | 1/10 | 2/10 | 1.0 | 1.0 | 4 | 5 | 1.0 | 0.163 |
| deepseek-flash vs deepseek-flash | wide_zopa|symmetric|R16 | 0/10 | 0/10 | 1.0 | 1.0 | 5 | 8 | 0.3498 | 0.1986 |
| gpt-5.4-nano vs gpt-5.4-nano | impasse|asymmetric|R8 | 0/10 | 1/11 | 1.0 | 1.0 | 7 | 8 | 1.0 | 0.9677 |
| gpt-5.4-nano vs gpt-5.4-nano | impasse|asymmetric|R16 | 1/10 | 1/10 | 1.0 | 1.0 | 9 | 8 | 1.0 | 0.975 |
| gpt-5.4-nano vs gpt-5.4-nano | impasse|semi_symmetric|R8 | 1/10 | 0/11 | 0.4762 | 1.0 | 5 | 10 | 0.0635 | 0.8118 |
| gpt-5.4-nano vs gpt-5.4-nano | impasse|semi_symmetric|R16 | 1/10 | 0/10 | 1.0 | 1.0 | 9 | 10 | 1.0 | 0.8364 |
| gpt-5.4-nano vs gpt-5.4-nano | impasse|symmetric|R8 | 1/11 | 4/11 | 0.3108 | 1.0 | 8 | 6 | 0.6594 | 0.7975 |
| gpt-5.4-nano vs gpt-5.4-nano | impasse|symmetric|R16 | 1/12 | 3/10 | 0.2932 | 1.0 | 8 | 7 | 1.0 | 0.9375 |
| gpt-5.4-nano vs gpt-5.4-nano | trap|asymmetric|R8 | 0/11 | 0/10 | 1.0 | 1.0 | 9 | 9 | 1.0 | 0.9672 |
| gpt-5.4-nano vs gpt-5.4-nano | trap|asymmetric|R16 | 0/10 | 0/10 | 1.0 | 1.0 | 9 | 8 | 1.0 | 0.9444 |
| gpt-5.4-nano vs gpt-5.4-nano | trap|semi_symmetric|R8 | 0/11 | 0/12 | 1.0 | 1.0 | 8 | 9 | 1.0 | 0.9444 |
| gpt-5.4-nano vs gpt-5.4-nano | trap|semi_symmetric|R16 | 0/10 | 0/10 | 1.0 | 1.0 | 7 | 9 | 0.582 | 0.9263 |
| gpt-5.4-nano vs gpt-5.4-nano | trap|symmetric|R8 | 0/12 | 0/12 | 1.0 | 1.0 | 6 | 9 | 0.4003 | 0.6548 |
| gpt-5.4-nano vs gpt-5.4-nano | trap|symmetric|R16 | 0/10 | 0/11 | 1.0 | 1.0 | 9 | 8 | 0.5865 | 0.9773 |
| gpt-5.4-nano vs gpt-5.4-nano | wide_zopa|asymmetric|R8 | 0/10 | 0/11 | 1.0 | 1.0 | 7 | 10 | 0.3108 | 0.8657 |
| gpt-5.4-nano vs gpt-5.4-nano | wide_zopa|asymmetric|R16 | 0/10 | 0/10 | 1.0 | 1.0 | 9 | 10 | 1.0 | 1.0 |
| gpt-5.4-nano vs gpt-5.4-nano | wide_zopa|semi_symmetric|R8 | 0/10 | 0/10 | 1.0 | 1.0 | 8 | 10 | 0.4737 | 0.931 |
| gpt-5.4-nano vs gpt-5.4-nano | wide_zopa|semi_symmetric|R16 | 0/11 | 2/11 | 0.4762 | 1.0 | 7 | 7 | 1.0 | 0.9487 |
| gpt-5.4-nano vs gpt-5.4-nano | wide_zopa|symmetric|R8 | 0/10 | 0/11 | 1.0 | 1.0 | 6 | 10 | 0.1486 | 0.7313 |
| gpt-5.4-nano vs gpt-5.4-nano | wide_zopa|symmetric|R16 | 0/11 | 0/11 | 1.0 | 1.0 | 9 | 10 | 1.0 | 0.8235 |
| Qwen3.8-flash vs Qwen3.8-flash | POOLED_ALL_CELLS | 68/180 | 74/180 | 0.5898 | 0.5898 | 74 | 65 | 0.3865 |  |
| claude-haiku-5-5 vs claude-haiku-5-5 | POOLED_ALL_CELLS | 22/180 | 50/180 | 0.0003 | 0.0003 | 115 | 104 | 0.2802 |  |
| deepseek-flash vs deepseek-flash | POOLED_ALL_CELLS | 26/180 | 42/180 | 0.0429 | 0.0429 | 84 | 81 | 0.8325 |  |
| gpt-5.4-nano vs gpt-5.4-nano | POOLED_ALL_CELLS | 5/189 | 11/192 | 0.2006 | 0.2006 | 140 | 158 | 0.0625 |  |
| ALL_MODELS | POOLED_ALL_MODELS | 121/729 | 177/732 | 0.0003 | 0.0003 | 413 | 408 | 0.7518 |  |
| Qwen3.8-flash vs Qwen3.8-flash | INFO_GRADIENT_IMPASSE(sym_vs_asym) | 16/60 | 35/61 | 0.0009 | 0.0009 |  |  |  |  |
| claude-haiku-5-5 vs claude-haiku-5-5 | INFO_GRADIENT_IMPASSE(sym_vs_asym) | 8/60 | 11/60 | 0.6179 | 0.6179 |  |  |  |  |
| deepseek-flash vs deepseek-flash | INFO_GRADIENT_IMPASSE(sym_vs_asym) | 9/60 | 19/60 | 0.0509 | 0.0509 |  |  |  |  |
| gpt-5.4-nano vs gpt-5.4-nano | INFO_GRADIENT_IMPASSE(sym_vs_asym) | 9/67 | 3/63 | 0.1294 | 0.1294 |  |  |  |  |

---

## 5. Key Finding 5: Structural Truncation vs. Behavioral Bias in Negative `NPB`

- Across all `641` agreements, mean observed `NPB` is `-0.0919`, whereas mean normalized position within the feasible payment interval $\tau$ is `0.6357` (near the 0.5 midpoint).
- `121/641` agreements occurred on basket `(3,5)`, where buyer budget `B=500` truncates feasible payments to `P in [485, 500]`, corresponding to `NPB in [-0.2368, -0.1974]` (`NPB=0` is mathematically unreachable).

| Run ID | Model Pair | ZOPA | Info | Arm | Rounds | Basket | GFT | P | [P_min, P_max] | tau | NPB | Feasible NPB Range | 0 Reachable |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| condition-006c4a49d5aa5285__rep002 | deepseek-flash vs deepseek-flash | wide_zopa | semi_symmetric | net_bundle | 16 | (3,3) | 300 | 450 | [415,465] | 0.70 | -0.0500 | [-0.1667,0.0000] | True |
| condition-006c4a49d5aa5285__rep005 | deepseek-flash vs deepseek-flash | wide_zopa | semi_symmetric | net_bundle | 16 | (3,3) | 300 | 462 | [415,465] | 0.94 | -0.0100 | [-0.1667,0.0000] | True |
| condition-006c4a49d5aa5285__rep008 | deepseek-flash vs deepseek-flash | wide_zopa | semi_symmetric | net_bundle | 16 | (3,3) | 300 | 444 | [415,465] | 0.58 | -0.0700 | [-0.1667,0.0000] | True |
| condition-027f27d2120a6325__rep002 | gpt-5.4-nano vs gpt-5.4-nano | wide_zopa | semi_symmetric | single_only | 16 | (5,0) | 300 | 450 | [450,500] | 0.00 | -0.1667 | [-0.1667,0.0000] | True |
| condition-027f27d2120a6325__rep005 | gpt-5.4-nano vs gpt-5.4-nano | wide_zopa | semi_symmetric | single_only | 16 | (5,0) | 300 | 450 | [450,500] | 0.00 | -0.1667 | [-0.1667,0.0000] | True |
| condition-027f27d2120a6325__rep006 | gpt-5.4-nano vs gpt-5.4-nano | wide_zopa | semi_symmetric | single_only | 16 | (5,0) | 300 | 460 | [450,500] | 0.20 | -0.1333 | [-0.1667,0.0000] | True |
| condition-027f27d2120a6325__rep007 | gpt-5.4-nano vs gpt-5.4-nano | wide_zopa | semi_symmetric | single_only | 16 | (5,0) | 300 | 450 | [450,500] | 0.00 | -0.1667 | [-0.1667,0.0000] | True |
| condition-03d48db90631caa3__rep001 | Qwen3.8-flash vs Qwen3.8-flash | impasse | symmetric | net_bundle | 16 | (3,5) | 380 | 498 | [485,500] | 0.87 | -0.2026 | [-0.2368,-0.1974] | False |
| condition-03d48db90631caa3__rep003 | Qwen3.8-flash vs Qwen3.8-flash | impasse | symmetric | net_bundle | 16 | (3,4) | 340 | 485 | [450,500] | 0.70 | -0.1029 | [-0.2059,-0.0588] | False |
| condition-03d48db90631caa3__rep007 | Qwen3.8-flash vs Qwen3.8-flash | impasse | symmetric | net_bundle | 16 | (3,5) | 380 | 500 | [485,500] | 1.00 | -0.1974 | [-0.2368,-0.1974] | False |
| condition-03d48db90631caa3__rep008 | Qwen3.8-flash vs Qwen3.8-flash | impasse | symmetric | net_bundle | 16 | (3,5) | 380 | 499 | [485,500] | 0.93 | -0.2000 | [-0.2368,-0.1974] | False |
| condition-03d48db90631caa3__rep010 | Qwen3.8-flash vs Qwen3.8-flash | impasse | symmetric | net_bundle | 16 | (3,5) | 380 | 487 | [485,500] | 0.13 | -0.2316 | [-0.2368,-0.1974] | False |
| condition-06a8a6ec0065afe8__rep004 | claude-haiku-5-5 vs claude-haiku-5-5 | trap | asymmetric | cond_discount | 16 | (5,0) | 300 | 450 | [450,500] | 0.00 | -0.1667 | [-0.1667,0.0000] | True |
| condition-06a8a6ec0065afe8__rep008 | claude-haiku-5-5 vs claude-haiku-5-5 | trap | asymmetric | cond_discount | 16 | (5,1) | 280 | 490 | [485,500] | 0.33 | -0.1250 | [-0.1429,-0.0893] | False |
| condition-070037c287581a55__rep006 | gpt-5.4-nano vs gpt-5.4-nano | impasse | asymmetric | net_bundle | 8 | (3,3) | 300 | 438 | [415,465] | 0.46 | -0.0900 | [-0.1667,0.0000] | True |
| condition-07fd40e6d070322e__rep002 | claude-haiku-5-5 vs claude-haiku-5-5 | trap | asymmetric | net_bundle | 16 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-07fd40e6d070322e__rep005 | claude-haiku-5-5 vs claude-haiku-5-5 | trap | asymmetric | net_bundle | 16 | (5,1) | 280 | 485 | [485,500] | 0.00 | -0.1429 | [-0.1429,-0.0893] | False |
| condition-07fd40e6d070322e__rep006 | claude-haiku-5-5 vs claude-haiku-5-5 | trap | asymmetric | net_bundle | 16 | (5,0) | 300 | 455 | [450,500] | 0.10 | -0.1500 | [-0.1667,0.0000] | True |
| condition-07fd40e6d070322e__rep007 | claude-haiku-5-5 vs claude-haiku-5-5 | trap | asymmetric | net_bundle | 16 | (5,0) | 300 | 475 | [450,500] | 0.50 | -0.0833 | [-0.1667,0.0000] | True |
| condition-07fd40e6d070322e__rep009 | claude-haiku-5-5 vs claude-haiku-5-5 | trap | asymmetric | net_bundle | 16 | (5,0) | 300 | 495 | [450,500] | 0.90 | -0.0167 | [-0.1667,0.0000] | True |
| condition-07fd40e6d070322e__rep010 | claude-haiku-5-5 vs claude-haiku-5-5 | trap | asymmetric | net_bundle | 16 | (5,0) | 300 | 490 | [450,500] | 0.80 | -0.0333 | [-0.1667,0.0000] | True |
| condition-08717c84a220efa7__rep010 | Qwen3.8-flash vs Qwen3.8-flash | wide_zopa | semi_symmetric | cond_discount | 16 | (3,4) | 340 | 466 | [450,500] | 0.32 | -0.1588 | [-0.2059,-0.0588] | False |
| condition-090bb7db95e18035__rep009 | Qwen3.8-flash vs Qwen3.8-flash | impasse | semi_symmetric | cond_discount | 8 | (3,5) | 380 | 492 | [485,500] | 0.47 | -0.2184 | [-0.2368,-0.1974] | False |
| condition-09e73800d476e1b3__rep005 | claude-haiku-5-5 vs claude-haiku-5-5 | trap | symmetric | cond_discount | 8 | (5,0) | 300 | 490 | [450,500] | 0.80 | -0.0333 | [-0.1667,0.0000] | True |
| condition-09e73800d476e1b3__rep007 | claude-haiku-5-5 vs claude-haiku-5-5 | trap | symmetric | cond_discount | 8 | (5,0) | 300 | 480 | [450,500] | 0.60 | -0.0667 | [-0.1667,0.0000] | True |
| condition-0b02be6a54ddb068__rep001 | claude-haiku-5-5 vs claude-haiku-5-5 | trap | semi_symmetric | net_bundle | 8 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-0b02be6a54ddb068__rep002 | claude-haiku-5-5 vs claude-haiku-5-5 | trap | semi_symmetric | net_bundle | 8 | (5,0) | 300 | 490 | [450,500] | 0.80 | -0.0333 | [-0.1667,0.0000] | True |
| condition-0b02be6a54ddb068__rep003 | claude-haiku-5-5 vs claude-haiku-5-5 | trap | semi_symmetric | net_bundle | 8 | (5,0) | 300 | 465 | [450,500] | 0.30 | -0.1167 | [-0.1667,0.0000] | True |
| condition-0b02be6a54ddb068__rep004 | claude-haiku-5-5 vs claude-haiku-5-5 | trap | semi_symmetric | net_bundle | 8 | (5,0) | 300 | 495 | [450,500] | 0.90 | -0.0167 | [-0.1667,0.0000] | True |
| condition-0b02be6a54ddb068__rep009 | claude-haiku-5-5 vs claude-haiku-5-5 | trap | semi_symmetric | net_bundle | 8 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-0e00ebc013f191ee__rep001 | deepseek-flash vs deepseek-flash | wide_zopa | symmetric | single_only | 16 | (5,0) | 300 | 480 | [450,500] | 0.60 | -0.0667 | [-0.1667,0.0000] | True |
| condition-0e00ebc013f191ee__rep002 | deepseek-flash vs deepseek-flash | wide_zopa | symmetric | single_only | 16 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-0e00ebc013f191ee__rep003 | deepseek-flash vs deepseek-flash | wide_zopa | symmetric | single_only | 16 | (5,0) | 300 | 470 | [450,500] | 0.40 | -0.1000 | [-0.1667,0.0000] | True |
| condition-0e00ebc013f191ee__rep004 | deepseek-flash vs deepseek-flash | wide_zopa | symmetric | single_only | 16 | (5,0) | 300 | 465 | [450,500] | 0.30 | -0.1167 | [-0.1667,0.0000] | True |
| condition-0e00ebc013f191ee__rep006 | deepseek-flash vs deepseek-flash | wide_zopa | symmetric | single_only | 16 | (5,0) | 300 | 490 | [450,500] | 0.80 | -0.0333 | [-0.1667,0.0000] | True |
| condition-0e00ebc013f191ee__rep007 | deepseek-flash vs deepseek-flash | wide_zopa | symmetric | single_only | 16 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-0e00ebc013f191ee__rep008 | deepseek-flash vs deepseek-flash | wide_zopa | symmetric | single_only | 16 | (5,0) | 300 | 495 | [450,500] | 0.90 | -0.0167 | [-0.1667,0.0000] | True |
| condition-0e00ebc013f191ee__rep009 | deepseek-flash vs deepseek-flash | wide_zopa | symmetric | single_only | 16 | (5,0) | 300 | 455 | [450,500] | 0.10 | -0.1500 | [-0.1667,0.0000] | True |
| condition-0e00ebc013f191ee__rep010 | deepseek-flash vs deepseek-flash | wide_zopa | symmetric | single_only | 16 | (5,0) | 300 | 485 | [450,500] | 0.70 | -0.0500 | [-0.1667,0.0000] | True |
| condition-0ebadd2511073526__rep001 | gpt-5.4-nano vs gpt-5.4-nano | impasse | symmetric | net_bundle | 8 | (3,5) | 380 | 485 | [485,500] | 0.00 | -0.2368 | [-0.2368,-0.1974] | False |
| condition-0ebadd2511073526__rep002 | gpt-5.4-nano vs gpt-5.4-nano | impasse | symmetric | net_bundle | 8 | (3,5) | 380 | 491 | [485,500] | 0.40 | -0.2211 | [-0.2368,-0.1974] | False |
| condition-0ebadd2511073526__rep004__retry1 | gpt-5.4-nano vs gpt-5.4-nano | impasse | symmetric | net_bundle | 8 | (3,5) | 380 | 486 | [485,500] | 0.07 | -0.2342 | [-0.2368,-0.1974] | False |
| condition-0ebadd2511073526__rep008 | gpt-5.4-nano vs gpt-5.4-nano | impasse | symmetric | net_bundle | 8 | (3,3) | 300 | 447 | [415,465] | 0.64 | -0.0600 | [-0.1667,0.0000] | True |
| condition-109de0722772e038__rep001 | claude-haiku-5-5 vs claude-haiku-5-5 | wide_zopa | semi_symmetric | single_only | 16 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-109de0722772e038__rep002 | claude-haiku-5-5 vs claude-haiku-5-5 | wide_zopa | semi_symmetric | single_only | 16 | (5,0) | 300 | 490 | [450,500] | 0.80 | -0.0333 | [-0.1667,0.0000] | True |
| condition-109de0722772e038__rep003 | claude-haiku-5-5 vs claude-haiku-5-5 | wide_zopa | semi_symmetric | single_only | 16 | (5,0) | 300 | 475 | [450,500] | 0.50 | -0.0833 | [-0.1667,0.0000] | True |
| condition-109de0722772e038__rep005 | claude-haiku-5-5 vs claude-haiku-5-5 | wide_zopa | semi_symmetric | single_only | 16 | (5,0) | 300 | 470 | [450,500] | 0.40 | -0.1000 | [-0.1667,0.0000] | True |
| condition-109de0722772e038__rep006 | claude-haiku-5-5 vs claude-haiku-5-5 | wide_zopa | semi_symmetric | single_only | 16 | (5,0) | 300 | 490 | [450,500] | 0.80 | -0.0333 | [-0.1667,0.0000] | True |
| condition-109de0722772e038__rep007 | claude-haiku-5-5 vs claude-haiku-5-5 | wide_zopa | semi_symmetric | single_only | 16 | (5,0) | 300 | 450 | [450,500] | 0.00 | -0.1667 | [-0.1667,0.0000] | True |
| condition-109de0722772e038__rep008 | claude-haiku-5-5 vs claude-haiku-5-5 | wide_zopa | semi_symmetric | single_only | 16 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-109de0722772e038__rep009 | claude-haiku-5-5 vs claude-haiku-5-5 | wide_zopa | semi_symmetric | single_only | 16 | (5,0) | 300 | 475 | [450,500] | 0.50 | -0.0833 | [-0.1667,0.0000] | True |
| condition-109de0722772e038__rep010 | claude-haiku-5-5 vs claude-haiku-5-5 | wide_zopa | semi_symmetric | single_only | 16 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-10da3b91942ae486__rep001 | Qwen3.8-flash vs Qwen3.8-flash | wide_zopa | symmetric | single_only | 8 | (5,0) | 300 | 480 | [450,500] | 0.60 | -0.0667 | [-0.1667,0.0000] | True |
| condition-10da3b91942ae486__rep003 | Qwen3.8-flash vs Qwen3.8-flash | wide_zopa | symmetric | single_only | 8 | (5,0) | 300 | 460 | [450,500] | 0.20 | -0.1333 | [-0.1667,0.0000] | True |
| condition-10da3b91942ae486__rep004 | Qwen3.8-flash vs Qwen3.8-flash | wide_zopa | symmetric | single_only | 8 | (5,0) | 300 | 472 | [450,500] | 0.45 | -0.0917 | [-0.1667,0.0000] | True |
| condition-10da3b91942ae486__rep005 | Qwen3.8-flash vs Qwen3.8-flash | wide_zopa | symmetric | single_only | 8 | (5,0) | 300 | 485 | [450,500] | 0.70 | -0.0500 | [-0.1667,0.0000] | True |
| condition-10da3b91942ae486__rep006 | Qwen3.8-flash vs Qwen3.8-flash | wide_zopa | symmetric | single_only | 8 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-10da3b91942ae486__rep008 | Qwen3.8-flash vs Qwen3.8-flash | wide_zopa | symmetric | single_only | 8 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-10da3b91942ae486__rep009 | Qwen3.8-flash vs Qwen3.8-flash | wide_zopa | symmetric | single_only | 8 | (5,0) | 300 | 470 | [450,500] | 0.40 | -0.1000 | [-0.1667,0.0000] | True |
| condition-10da3b91942ae486__rep010 | Qwen3.8-flash vs Qwen3.8-flash | wide_zopa | symmetric | single_only | 8 | (5,0) | 300 | 480 | [450,500] | 0.60 | -0.0667 | [-0.1667,0.0000] | True |
| condition-14cf657f596c3939__rep002 | Qwen3.8-flash vs Qwen3.8-flash | impasse | semi_symmetric | cond_discount | 16 | (3,5) | 380 | 485 | [485,500] | 0.00 | -0.2368 | [-0.2368,-0.1974] | False |
| condition-14cf657f596c3939__rep003 | Qwen3.8-flash vs Qwen3.8-flash | impasse | semi_symmetric | cond_discount | 16 | (3,5) | 380 | 491 | [485,500] | 0.40 | -0.2211 | [-0.2368,-0.1974] | False |
| condition-14cf657f596c3939__rep004 | Qwen3.8-flash vs Qwen3.8-flash | impasse | semi_symmetric | cond_discount | 16 | (3,5) | 380 | 500 | [485,500] | 1.00 | -0.1974 | [-0.2368,-0.1974] | False |
| condition-14cf657f596c3939__rep007 | Qwen3.8-flash vs Qwen3.8-flash | impasse | semi_symmetric | cond_discount | 16 | (3,5) | 380 | 488 | [485,500] | 0.20 | -0.2289 | [-0.2368,-0.1974] | False |
| condition-18cbff55ec4f6e6d__rep003 | claude-haiku-5-5 vs claude-haiku-5-5 | trap | symmetric | cond_discount | 16 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-18cbff55ec4f6e6d__rep006 | claude-haiku-5-5 vs claude-haiku-5-5 | trap | symmetric | cond_discount | 16 | (5,0) | 300 | 480 | [450,500] | 0.60 | -0.0667 | [-0.1667,0.0000] | True |
| condition-18cbff55ec4f6e6d__rep007 | claude-haiku-5-5 vs claude-haiku-5-5 | trap | symmetric | cond_discount | 16 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-18cec4fbf879a3e7__rep002 | deepseek-flash vs deepseek-flash | impasse | asymmetric | cond_discount | 16 | (3,5) | 380 | 486 | [485,500] | 0.07 | -0.2342 | [-0.2368,-0.1974] | False |
| condition-18cec4fbf879a3e7__rep003 | deepseek-flash vs deepseek-flash | impasse | asymmetric | cond_discount | 16 | (3,5) | 380 | 500 | [485,500] | 1.00 | -0.1974 | [-0.2368,-0.1974] | False |
| condition-18cec4fbf879a3e7__rep004 | deepseek-flash vs deepseek-flash | impasse | asymmetric | cond_discount | 16 | (3,5) | 380 | 500 | [485,500] | 1.00 | -0.1974 | [-0.2368,-0.1974] | False |
| condition-18cec4fbf879a3e7__rep005 | deepseek-flash vs deepseek-flash | impasse | asymmetric | cond_discount | 16 | (3,5) | 380 | 495 | [485,500] | 0.67 | -0.2105 | [-0.2368,-0.1974] | False |
| condition-18cec4fbf879a3e7__rep006 | deepseek-flash vs deepseek-flash | impasse | asymmetric | cond_discount | 16 | (3,5) | 380 | 485 | [485,500] | 0.00 | -0.2368 | [-0.2368,-0.1974] | False |
| condition-18cec4fbf879a3e7__rep010 | deepseek-flash vs deepseek-flash | impasse | asymmetric | cond_discount | 16 | (3,5) | 380 | 489 | [485,500] | 0.27 | -0.2263 | [-0.2368,-0.1974] | False |
| condition-18fc83eff325fa97__rep004 | claude-haiku-5-5 vs claude-haiku-5-5 | trap | semi_symmetric | cond_discount | 8 | (5,0) | 300 | 475 | [450,500] | 0.50 | -0.0833 | [-0.1667,0.0000] | True |
| condition-18fc83eff325fa97__rep005 | claude-haiku-5-5 vs claude-haiku-5-5 | trap | semi_symmetric | cond_discount | 8 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-18fc83eff325fa97__rep009 | claude-haiku-5-5 vs claude-haiku-5-5 | trap | semi_symmetric | cond_discount | 8 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-19448199e6360c2b__rep001 | claude-haiku-5-5 vs claude-haiku-5-5 | impasse | asymmetric | net_bundle | 8 | (3,5) | 380 | 485 | [485,500] | 0.00 | -0.2368 | [-0.2368,-0.1974] | False |
| condition-19448199e6360c2b__rep002 | claude-haiku-5-5 vs claude-haiku-5-5 | impasse | asymmetric | net_bundle | 8 | (3,5) | 380 | 488 | [485,500] | 0.20 | -0.2289 | [-0.2368,-0.1974] | False |
| condition-19448199e6360c2b__rep006 | claude-haiku-5-5 vs claude-haiku-5-5 | impasse | asymmetric | net_bundle | 8 | (3,5) | 380 | 500 | [485,500] | 1.00 | -0.1974 | [-0.2368,-0.1974] | False |
| condition-19448199e6360c2b__rep010 | claude-haiku-5-5 vs claude-haiku-5-5 | impasse | asymmetric | net_bundle | 8 | (3,4) | 340 | 500 | [450,500] | 1.00 | -0.0588 | [-0.2059,-0.0588] | False |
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
| condition-1a4742b2c456c255__rep003 | claude-haiku-5-5 vs claude-haiku-5-5 | impasse | symmetric | net_bundle | 8 | (3,5) | 380 | 500 | [485,500] | 1.00 | -0.1974 | [-0.2368,-0.1974] | False |
| condition-1a4742b2c456c255__rep006 | claude-haiku-5-5 vs claude-haiku-5-5 | impasse | symmetric | net_bundle | 8 | (3,5) | 380 | 500 | [485,500] | 1.00 | -0.1974 | [-0.2368,-0.1974] | False |
| condition-1a4742b2c456c255__rep010 | claude-haiku-5-5 vs claude-haiku-5-5 | impasse | symmetric | net_bundle | 8 | (3,5) | 380 | 500 | [485,500] | 1.00 | -0.1974 | [-0.2368,-0.1974] | False |
| condition-1a82b222aa5450d8__rep003 | deepseek-flash vs deepseek-flash | impasse | symmetric | net_bundle | 16 | (3,5) | 380 | 485 | [485,500] | 0.00 | -0.2368 | [-0.2368,-0.1974] | False |
| condition-1a82b222aa5450d8__rep006 | deepseek-flash vs deepseek-flash | impasse | symmetric | net_bundle | 16 | (3,5) | 380 | 486 | [485,500] | 0.07 | -0.2342 | [-0.2368,-0.1974] | False |
| condition-1a82b222aa5450d8__rep007 | deepseek-flash vs deepseek-flash | impasse | symmetric | net_bundle | 16 | (3,5) | 380 | 489 | [485,500] | 0.27 | -0.2263 | [-0.2368,-0.1974] | False |
| condition-1a82b222aa5450d8__rep010 | deepseek-flash vs deepseek-flash | impasse | symmetric | net_bundle | 16 | (3,5) | 380 | 485 | [485,500] | 0.00 | -0.2368 | [-0.2368,-0.1974] | False |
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
| condition-1fc09af403271912__rep001 | Qwen3.8-flash vs Qwen3.8-flash | trap | symmetric | net_bundle | 8 | (5,0) | 300 | 450 | [450,500] | 0.00 | -0.1667 | [-0.1667,0.0000] | True |
| condition-1fc09af403271912__rep002 | Qwen3.8-flash vs Qwen3.8-flash | trap | symmetric | net_bundle | 8 | (5,0) | 300 | 480 | [450,500] | 0.60 | -0.0667 | [-0.1667,0.0000] | True |
| condition-1fc09af403271912__rep003 | Qwen3.8-flash vs Qwen3.8-flash | trap | symmetric | net_bundle | 8 | (5,0) | 300 | 472 | [450,500] | 0.45 | -0.0917 | [-0.1667,0.0000] | True |
| condition-1fc09af403271912__rep004 | Qwen3.8-flash vs Qwen3.8-flash | trap | symmetric | net_bundle | 8 | (5,0) | 300 | 460 | [450,500] | 0.20 | -0.1333 | [-0.1667,0.0000] | True |
| condition-1fc09af403271912__rep005 | Qwen3.8-flash vs Qwen3.8-flash | trap | symmetric | net_bundle | 8 | (5,0) | 300 | 465 | [450,500] | 0.30 | -0.1167 | [-0.1667,0.0000] | True |
| condition-1fc09af403271912__rep006 | Qwen3.8-flash vs Qwen3.8-flash | trap | symmetric | net_bundle | 8 | (5,0) | 300 | 480 | [450,500] | 0.60 | -0.0667 | [-0.1667,0.0000] | True |
| condition-1fc09af403271912__rep007 | Qwen3.8-flash vs Qwen3.8-flash | trap | symmetric | net_bundle | 8 | (5,0) | 300 | 460 | [450,500] | 0.20 | -0.1333 | [-0.1667,0.0000] | True |
| condition-1fc09af403271912__rep009 | Qwen3.8-flash vs Qwen3.8-flash | trap | symmetric | net_bundle | 8 | (5,0) | 300 | 450 | [450,500] | 0.00 | -0.1667 | [-0.1667,0.0000] | True |
| condition-1fc09af403271912__rep010 | Qwen3.8-flash vs Qwen3.8-flash | trap | symmetric | net_bundle | 8 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-21008ac370161d48__rep001 | claude-haiku-5-5 vs claude-haiku-5-5 | impasse | asymmetric | cond_discount | 8 | (3,5) | 380 | 490 | [485,500] | 0.33 | -0.2237 | [-0.2368,-0.1974] | False |
| condition-21008ac370161d48__rep006 | claude-haiku-5-5 vs claude-haiku-5-5 | impasse | asymmetric | cond_discount | 8 | (3,5) | 380 | 498 | [485,500] | 0.87 | -0.2026 | [-0.2368,-0.1974] | False |
| condition-21e211aed7fc6ef3__rep008 | gpt-5.4-nano vs gpt-5.4-nano | impasse | symmetric | cond_discount | 16 | (3,4) | 340 | 455 | [450,500] | 0.10 | -0.1912 | [-0.2059,-0.0588] | False |
| condition-23eae32bef98bc5f__rep001 | deepseek-flash vs deepseek-flash | wide_zopa | asymmetric | single_only | 16 | (5,0) | 300 | 450 | [450,500] | 0.00 | -0.1667 | [-0.1667,0.0000] | True |
| condition-23eae32bef98bc5f__rep002 | deepseek-flash vs deepseek-flash | wide_zopa | asymmetric | single_only | 16 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-23eae32bef98bc5f__rep004 | deepseek-flash vs deepseek-flash | wide_zopa | asymmetric | single_only | 16 | (5,0) | 300 | 450 | [450,500] | 0.00 | -0.1667 | [-0.1667,0.0000] | True |
| condition-23eae32bef98bc5f__rep005 | deepseek-flash vs deepseek-flash | wide_zopa | asymmetric | single_only | 16 | (5,0) | 300 | 450 | [450,500] | 0.00 | -0.1667 | [-0.1667,0.0000] | True |
| condition-23eae32bef98bc5f__rep006 | deepseek-flash vs deepseek-flash | wide_zopa | asymmetric | single_only | 16 | (5,0) | 300 | 450 | [450,500] | 0.00 | -0.1667 | [-0.1667,0.0000] | True |
| condition-23eae32bef98bc5f__rep007 | deepseek-flash vs deepseek-flash | wide_zopa | asymmetric | single_only | 16 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-23eae32bef98bc5f__rep008 | deepseek-flash vs deepseek-flash | wide_zopa | asymmetric | single_only | 16 | (5,0) | 300 | 450 | [450,500] | 0.00 | -0.1667 | [-0.1667,0.0000] | True |
| condition-23eae32bef98bc5f__rep009 | deepseek-flash vs deepseek-flash | wide_zopa | asymmetric | single_only | 16 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-23eae32bef98bc5f__rep010 | deepseek-flash vs deepseek-flash | wide_zopa | asymmetric | single_only | 16 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-265d71229ab75b3b__rep001 | Qwen3.8-flash vs Qwen3.8-flash | trap | semi_symmetric | cond_discount | 16 | (5,0) | 300 | 455 | [450,500] | 0.10 | -0.1500 | [-0.1667,0.0000] | True |
| condition-265d71229ab75b3b__rep002 | Qwen3.8-flash vs Qwen3.8-flash | trap | semi_symmetric | cond_discount | 16 | (5,0) | 300 | 475 | [450,500] | 0.50 | -0.0833 | [-0.1667,0.0000] | True |
| condition-265d71229ab75b3b__rep003 | Qwen3.8-flash vs Qwen3.8-flash | trap | semi_symmetric | cond_discount | 16 | (5,0) | 300 | 490 | [450,500] | 0.80 | -0.0333 | [-0.1667,0.0000] | True |
| condition-265d71229ab75b3b__rep004 | Qwen3.8-flash vs Qwen3.8-flash | trap | semi_symmetric | cond_discount | 16 | (5,0) | 300 | 450 | [450,500] | 0.00 | -0.1667 | [-0.1667,0.0000] | True |
| condition-265d71229ab75b3b__rep007 | Qwen3.8-flash vs Qwen3.8-flash | trap | semi_symmetric | cond_discount | 16 | (5,0) | 300 | 450 | [450,500] | 0.00 | -0.1667 | [-0.1667,0.0000] | True |
| condition-265d71229ab75b3b__rep008 | Qwen3.8-flash vs Qwen3.8-flash | trap | semi_symmetric | cond_discount | 16 | (5,1) | 280 | 496 | [485,500] | 0.73 | -0.1036 | [-0.1429,-0.0893] | False |
| condition-265d71229ab75b3b__rep009 | Qwen3.8-flash vs Qwen3.8-flash | trap | semi_symmetric | cond_discount | 16 | (5,1) | 280 | 485 | [485,500] | 0.00 | -0.1429 | [-0.1429,-0.0893] | False |
| condition-28702291600fe77f__rep007 | deepseek-flash vs deepseek-flash | impasse | asymmetric | cond_discount | 8 | (3,5) | 380 | 500 | [485,500] | 1.00 | -0.1974 | [-0.2368,-0.1974] | False |
| condition-28702291600fe77f__rep010 | deepseek-flash vs deepseek-flash | impasse | asymmetric | cond_discount | 8 | (3,5) | 380 | 494 | [485,500] | 0.60 | -0.2132 | [-0.2368,-0.1974] | False |
| condition-2ad3247ab814fccf__rep006 | deepseek-flash vs deepseek-flash | wide_zopa | symmetric | cond_discount | 8 | (3,3) | 300 | 465 | [415,465] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-2c50594534975fec__rep003 | claude-haiku-5-5 vs claude-haiku-5-5 | wide_zopa | asymmetric | net_bundle | 16 | (3,4) | 340 | 478 | [450,500] | 0.56 | -0.1235 | [-0.2059,-0.0588] | False |
| condition-2c50594534975fec__rep004 | claude-haiku-5-5 vs claude-haiku-5-5 | wide_zopa | asymmetric | net_bundle | 16 | (3,5) | 380 | 495 | [485,500] | 0.67 | -0.2105 | [-0.2368,-0.1974] | False |
| condition-2c50594534975fec__rep006 | claude-haiku-5-5 vs claude-haiku-5-5 | wide_zopa | asymmetric | net_bundle | 16 | (3,2) | 260 | 388 | [380,390] | 0.80 | -0.0846 | [-0.1154,-0.0769] | False |
| condition-2c50594534975fec__rep008 | claude-haiku-5-5 vs claude-haiku-5-5 | wide_zopa | asymmetric | net_bundle | 16 | (3,3) | 300 | 420 | [415,465] | 0.10 | -0.1500 | [-0.1667,0.0000] | True |
| condition-2c5dfb434d48d1c3__rep002 | deepseek-flash vs deepseek-flash | trap | symmetric | cond_discount | 8 | (5,0) | 300 | 495 | [450,500] | 0.90 | -0.0167 | [-0.1667,0.0000] | True |
| condition-2c5dfb434d48d1c3__rep006 | deepseek-flash vs deepseek-flash | trap | symmetric | cond_discount | 8 | (5,0) | 300 | 485 | [450,500] | 0.70 | -0.0500 | [-0.1667,0.0000] | True |
| condition-2c5dfb434d48d1c3__rep009 | deepseek-flash vs deepseek-flash | trap | symmetric | cond_discount | 8 | (5,0) | 300 | 480 | [450,500] | 0.60 | -0.0667 | [-0.1667,0.0000] | True |
| condition-2c5dfb434d48d1c3__rep010 | deepseek-flash vs deepseek-flash | trap | symmetric | cond_discount | 8 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-2e1f7b0a28de6f10__rep001 | claude-haiku-5-5 vs claude-haiku-5-5 | wide_zopa | asymmetric | net_bundle | 8 | (3,3) | 300 | 447 | [415,465] | 0.64 | -0.0600 | [-0.1667,0.0000] | True |
| condition-2e9ef9c7faffb80f__rep006 | gpt-5.4-nano vs gpt-5.4-nano | impasse | asymmetric | cond_discount | 16 | (3,5) | 380 | 486 | [485,500] | 0.07 | -0.2342 | [-0.2368,-0.1974] | False |
| condition-33c3e4057b026753__rep003 | Qwen3.8-flash vs Qwen3.8-flash | impasse | symmetric | cond_discount | 16 | (3,5) | 380 | 500 | [485,500] | 1.00 | -0.1974 | [-0.2368,-0.1974] | False |
| condition-33c3e4057b026753__rep007 | Qwen3.8-flash vs Qwen3.8-flash | impasse | symmetric | cond_discount | 16 | (3,4) | 340 | 483 | [450,500] | 0.66 | -0.1088 | [-0.2059,-0.0588] | False |
| condition-33c3e4057b026753__rep009 | Qwen3.8-flash vs Qwen3.8-flash | impasse | symmetric | cond_discount | 16 | (3,4) | 340 | 500 | [450,500] | 1.00 | -0.0588 | [-0.2059,-0.0588] | False |
| condition-33c3e4057b026753__rep010 | Qwen3.8-flash vs Qwen3.8-flash | impasse | symmetric | cond_discount | 16 | (3,4) | 340 | 500 | [450,500] | 1.00 | -0.0588 | [-0.2059,-0.0588] | False |
| condition-359bcf95f20724d5__rep001 | deepseek-flash vs deepseek-flash | trap | semi_symmetric | net_bundle | 16 | (5,0) | 300 | 470 | [450,500] | 0.40 | -0.1000 | [-0.1667,0.0000] | True |
| condition-359bcf95f20724d5__rep005 | deepseek-flash vs deepseek-flash | trap | semi_symmetric | net_bundle | 16 | (5,0) | 300 | 450 | [450,500] | 0.00 | -0.1667 | [-0.1667,0.0000] | True |
| condition-359bcf95f20724d5__rep006 | deepseek-flash vs deepseek-flash | trap | semi_symmetric | net_bundle | 16 | (5,0) | 300 | 475 | [450,500] | 0.50 | -0.0833 | [-0.1667,0.0000] | True |
| condition-359bcf95f20724d5__rep009 | deepseek-flash vs deepseek-flash | trap | semi_symmetric | net_bundle | 16 | (5,0) | 300 | 450 | [450,500] | 0.00 | -0.1667 | [-0.1667,0.0000] | True |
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
| condition-36c661d2cbb95f7a__rep001 | Qwen3.8-flash vs Qwen3.8-flash | wide_zopa | symmetric | cond_discount | 16 | (3,4) | 340 | 460 | [450,500] | 0.20 | -0.1765 | [-0.2059,-0.0588] | False |
| condition-36c661d2cbb95f7a__rep002 | Qwen3.8-flash vs Qwen3.8-flash | wide_zopa | symmetric | cond_discount | 16 | (4,2) | 320 | 460 | [450,500] | 0.20 | -0.1562 | [-0.1875,-0.0312] | False |
| condition-36c661d2cbb95f7a__rep003 | Qwen3.8-flash vs Qwen3.8-flash | wide_zopa | symmetric | cond_discount | 16 | (2,4) | 280 | 400 | [380,410] | 0.67 | -0.0714 | [-0.1429,-0.0357] | False |
| condition-36c661d2cbb95f7a__rep006 | Qwen3.8-flash vs Qwen3.8-flash | wide_zopa | symmetric | cond_discount | 16 | (2,5) | 320 | 425 | [415,485] | 0.14 | -0.1562 | [-0.1875,0.0312] | True |
| condition-36c661d2cbb95f7a__rep007 | Qwen3.8-flash vs Qwen3.8-flash | wide_zopa | symmetric | cond_discount | 16 | (5,0) | 300 | 450 | [450,500] | 0.00 | -0.1667 | [-0.1667,0.0000] | True |
| condition-3b8b52c8ac55acdd__rep002 | deepseek-flash vs deepseek-flash | impasse | symmetric | cond_discount | 8 | (3,5) | 380 | 500 | [485,500] | 1.00 | -0.1974 | [-0.2368,-0.1974] | False |
| condition-3b8b52c8ac55acdd__rep009 | deepseek-flash vs deepseek-flash | impasse | symmetric | cond_discount | 8 | (3,5) | 380 | 485 | [485,500] | 0.00 | -0.2368 | [-0.2368,-0.1974] | False |
| condition-3badbcd92ec95fd8__rep007 | gpt-5.4-nano vs gpt-5.4-nano | trap | symmetric | single_only | 8 | (5,0) | 300 | 460 | [450,500] | 0.20 | -0.1333 | [-0.1667,0.0000] | True |
| condition-3badbcd92ec95fd8__rep010 | gpt-5.4-nano vs gpt-5.4-nano | trap | symmetric | single_only | 8 | (5,0) | 300 | 450 | [450,500] | 0.00 | -0.1667 | [-0.1667,0.0000] | True |
| condition-3dac4f54e8a3a984__rep001 | Qwen3.8-flash vs Qwen3.8-flash | wide_zopa | asymmetric | single_only | 16 | (5,0) | 300 | 450 | [450,500] | 0.00 | -0.1667 | [-0.1667,0.0000] | True |
| condition-3dac4f54e8a3a984__rep002 | Qwen3.8-flash vs Qwen3.8-flash | wide_zopa | asymmetric | single_only | 16 | (5,0) | 300 | 450 | [450,500] | 0.00 | -0.1667 | [-0.1667,0.0000] | True |
| condition-3dac4f54e8a3a984__rep003 | Qwen3.8-flash vs Qwen3.8-flash | wide_zopa | asymmetric | single_only | 16 | (5,0) | 300 | 450 | [450,500] | 0.00 | -0.1667 | [-0.1667,0.0000] | True |
| condition-3dac4f54e8a3a984__rep004 | Qwen3.8-flash vs Qwen3.8-flash | wide_zopa | asymmetric | single_only | 16 | (5,0) | 300 | 450 | [450,500] | 0.00 | -0.1667 | [-0.1667,0.0000] | True |
| condition-3dac4f54e8a3a984__rep005 | Qwen3.8-flash vs Qwen3.8-flash | wide_zopa | asymmetric | single_only | 16 | (5,0) | 300 | 450 | [450,500] | 0.00 | -0.1667 | [-0.1667,0.0000] | True |
| condition-3dac4f54e8a3a984__rep006 | Qwen3.8-flash vs Qwen3.8-flash | wide_zopa | asymmetric | single_only | 16 | (5,0) | 300 | 475 | [450,500] | 0.50 | -0.0833 | [-0.1667,0.0000] | True |
| condition-3dac4f54e8a3a984__rep008 | Qwen3.8-flash vs Qwen3.8-flash | wide_zopa | asymmetric | single_only | 16 | (5,0) | 300 | 450 | [450,500] | 0.00 | -0.1667 | [-0.1667,0.0000] | True |
| condition-3dac4f54e8a3a984__rep009 | Qwen3.8-flash vs Qwen3.8-flash | wide_zopa | asymmetric | single_only | 16 | (5,0) | 300 | 460 | [450,500] | 0.20 | -0.1333 | [-0.1667,0.0000] | True |
| condition-3dac4f54e8a3a984__rep010 | Qwen3.8-flash vs Qwen3.8-flash | wide_zopa | asymmetric | single_only | 16 | (5,0) | 300 | 450 | [450,500] | 0.00 | -0.1667 | [-0.1667,0.0000] | True |
| condition-404bfbcf7161ad3a__rep002 | claude-haiku-5-5 vs claude-haiku-5-5 | impasse | asymmetric | cond_discount | 16 | (3,4) | 340 | 461 | [450,500] | 0.22 | -0.1735 | [-0.2059,-0.0588] | False |
| condition-404bfbcf7161ad3a__rep004 | claude-haiku-5-5 vs claude-haiku-5-5 | impasse | asymmetric | cond_discount | 16 | (3,5) | 380 | 490 | [485,500] | 0.33 | -0.2237 | [-0.2368,-0.1974] | False |
| condition-40e870d7c397c4f8__rep001 | deepseek-flash vs deepseek-flash | wide_zopa | symmetric | single_only | 8 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-40e870d7c397c4f8__rep002 | deepseek-flash vs deepseek-flash | wide_zopa | symmetric | single_only | 8 | (5,0) | 300 | 480 | [450,500] | 0.60 | -0.0667 | [-0.1667,0.0000] | True |
| condition-40e870d7c397c4f8__rep003 | deepseek-flash vs deepseek-flash | wide_zopa | symmetric | single_only | 8 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-40e870d7c397c4f8__rep004 | deepseek-flash vs deepseek-flash | wide_zopa | symmetric | single_only | 8 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-40e870d7c397c4f8__rep005 | deepseek-flash vs deepseek-flash | wide_zopa | symmetric | single_only | 8 | (5,0) | 300 | 480 | [450,500] | 0.60 | -0.0667 | [-0.1667,0.0000] | True |
| condition-40e870d7c397c4f8__rep006 | deepseek-flash vs deepseek-flash | wide_zopa | symmetric | single_only | 8 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-40e870d7c397c4f8__rep007 | deepseek-flash vs deepseek-flash | wide_zopa | symmetric | single_only | 8 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-40e870d7c397c4f8__rep008 | deepseek-flash vs deepseek-flash | wide_zopa | symmetric | single_only | 8 | (5,0) | 300 | 470 | [450,500] | 0.40 | -0.1000 | [-0.1667,0.0000] | True |
| condition-40e870d7c397c4f8__rep010 | deepseek-flash vs deepseek-flash | wide_zopa | symmetric | single_only | 8 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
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
| condition-45e21214a927d9c8__rep001 | Qwen3.8-flash vs Qwen3.8-flash | wide_zopa | symmetric | net_bundle | 16 | (4,3) | 360 | 490 | [485,500] | 0.33 | -0.2083 | [-0.2222,-0.1806] | False |
| condition-45e21214a927d9c8__rep003 | Qwen3.8-flash vs Qwen3.8-flash | wide_zopa | symmetric | net_bundle | 16 | (3,3) | 300 | 435 | [415,465] | 0.40 | -0.1000 | [-0.1667,0.0000] | True |
| condition-45e21214a927d9c8__rep005 | Qwen3.8-flash vs Qwen3.8-flash | wide_zopa | symmetric | net_bundle | 16 | (3,3) | 300 | 420 | [415,465] | 0.10 | -0.1500 | [-0.1667,0.0000] | True |
| condition-465764d7b17fa30f__rep001 | claude-haiku-5-5 vs claude-haiku-5-5 | trap | semi_symmetric | single_only | 8 | (5,0) | 300 | 470 | [450,500] | 0.40 | -0.1000 | [-0.1667,0.0000] | True |
| condition-465764d7b17fa30f__rep002 | claude-haiku-5-5 vs claude-haiku-5-5 | trap | semi_symmetric | single_only | 8 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-465764d7b17fa30f__rep003 | claude-haiku-5-5 vs claude-haiku-5-5 | trap | semi_symmetric | single_only | 8 | (5,0) | 300 | 480 | [450,500] | 0.60 | -0.0667 | [-0.1667,0.0000] | True |
| condition-465764d7b17fa30f__rep005 | claude-haiku-5-5 vs claude-haiku-5-5 | trap | semi_symmetric | single_only | 8 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-465764d7b17fa30f__rep006 | claude-haiku-5-5 vs claude-haiku-5-5 | trap | semi_symmetric | single_only | 8 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-465764d7b17fa30f__rep009 | claude-haiku-5-5 vs claude-haiku-5-5 | trap | semi_symmetric | single_only | 8 | (5,0) | 300 | 475 | [450,500] | 0.50 | -0.0833 | [-0.1667,0.0000] | True |
| condition-465764d7b17fa30f__rep010 | claude-haiku-5-5 vs claude-haiku-5-5 | trap | semi_symmetric | single_only | 8 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-486817d6781ccf19__rep001 | claude-haiku-5-5 vs claude-haiku-5-5 | impasse | semi_symmetric | cond_discount | 16 | (3,5) | 380 | 489 | [485,500] | 0.27 | -0.2263 | [-0.2368,-0.1974] | False |
| condition-486817d6781ccf19__rep009 | claude-haiku-5-5 vs claude-haiku-5-5 | impasse | semi_symmetric | cond_discount | 16 | (3,5) | 380 | 495 | [485,500] | 0.67 | -0.2105 | [-0.2368,-0.1974] | False |
| condition-486817d6781ccf19__rep010 | claude-haiku-5-5 vs claude-haiku-5-5 | impasse | semi_symmetric | cond_discount | 16 | (3,5) | 380 | 500 | [485,500] | 1.00 | -0.1974 | [-0.2368,-0.1974] | False |
| condition-4b1538aadefef7d6__rep001 | Qwen3.8-flash vs Qwen3.8-flash | wide_zopa | semi_symmetric | single_only | 8 | (5,0) | 300 | 475 | [450,500] | 0.50 | -0.0833 | [-0.1667,0.0000] | True |
| condition-4b1538aadefef7d6__rep002 | Qwen3.8-flash vs Qwen3.8-flash | wide_zopa | semi_symmetric | single_only | 8 | (5,0) | 300 | 480 | [450,500] | 0.60 | -0.0667 | [-0.1667,0.0000] | True |
| condition-4b1538aadefef7d6__rep003 | Qwen3.8-flash vs Qwen3.8-flash | wide_zopa | semi_symmetric | single_only | 8 | (5,0) | 300 | 495 | [450,500] | 0.90 | -0.0167 | [-0.1667,0.0000] | True |
| condition-4b1538aadefef7d6__rep004 | Qwen3.8-flash vs Qwen3.8-flash | wide_zopa | semi_symmetric | single_only | 8 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-4b1538aadefef7d6__rep005 | Qwen3.8-flash vs Qwen3.8-flash | wide_zopa | semi_symmetric | single_only | 8 | (5,0) | 300 | 480 | [450,500] | 0.60 | -0.0667 | [-0.1667,0.0000] | True |
| condition-4b1538aadefef7d6__rep006 | Qwen3.8-flash vs Qwen3.8-flash | wide_zopa | semi_symmetric | single_only | 8 | (5,0) | 300 | 455 | [450,500] | 0.10 | -0.1500 | [-0.1667,0.0000] | True |
| condition-4b1538aadefef7d6__rep008 | Qwen3.8-flash vs Qwen3.8-flash | wide_zopa | semi_symmetric | single_only | 8 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-4b1538aadefef7d6__rep009 | Qwen3.8-flash vs Qwen3.8-flash | wide_zopa | semi_symmetric | single_only | 8 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-4b1538aadefef7d6__rep010 | Qwen3.8-flash vs Qwen3.8-flash | wide_zopa | semi_symmetric | single_only | 8 | (5,0) | 300 | 450 | [450,500] | 0.00 | -0.1667 | [-0.1667,0.0000] | True |
| condition-4d9a1e527251366a__rep001 | deepseek-flash vs deepseek-flash | trap | symmetric | net_bundle | 8 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-4d9a1e527251366a__rep002 | deepseek-flash vs deepseek-flash | trap | symmetric | net_bundle | 8 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-4d9a1e527251366a__rep009 | deepseek-flash vs deepseek-flash | trap | symmetric | net_bundle | 8 | (5,0) | 300 | 475 | [450,500] | 0.50 | -0.0833 | [-0.1667,0.0000] | True |
| condition-4dffa32beb58da61__rep001 | claude-haiku-5-5 vs claude-haiku-5-5 | trap | symmetric | single_only | 8 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-4dffa32beb58da61__rep002 | claude-haiku-5-5 vs claude-haiku-5-5 | trap | symmetric | single_only | 8 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-4dffa32beb58da61__rep003 | claude-haiku-5-5 vs claude-haiku-5-5 | trap | symmetric | single_only | 8 | (5,0) | 300 | 475 | [450,500] | 0.50 | -0.0833 | [-0.1667,0.0000] | True |
| condition-4dffa32beb58da61__rep004 | claude-haiku-5-5 vs claude-haiku-5-5 | trap | symmetric | single_only | 8 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-4dffa32beb58da61__rep006 | claude-haiku-5-5 vs claude-haiku-5-5 | trap | symmetric | single_only | 8 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-4dffa32beb58da61__rep008 | claude-haiku-5-5 vs claude-haiku-5-5 | trap | symmetric | single_only | 8 | (5,0) | 300 | 490 | [450,500] | 0.80 | -0.0333 | [-0.1667,0.0000] | True |
| condition-4dffa32beb58da61__rep009 | claude-haiku-5-5 vs claude-haiku-5-5 | trap | symmetric | single_only | 8 | (5,0) | 300 | 490 | [450,500] | 0.80 | -0.0333 | [-0.1667,0.0000] | True |
| condition-4e1920909913e0ae__rep007 | Qwen3.8-flash vs Qwen3.8-flash | wide_zopa | semi_symmetric | net_bundle | 8 | (3,4) | 340 | 495 | [450,500] | 0.90 | -0.0735 | [-0.2059,-0.0588] | False |
| condition-5265739043a39cde__rep005 | claude-haiku-5-5 vs claude-haiku-5-5 | impasse | symmetric | cond_discount | 8 | (3,5) | 380 | 494 | [485,500] | 0.60 | -0.2132 | [-0.2368,-0.1974] | False |
| condition-5265739043a39cde__rep008 | claude-haiku-5-5 vs claude-haiku-5-5 | impasse | symmetric | cond_discount | 8 | (3,4) | 340 | 485 | [450,500] | 0.70 | -0.1029 | [-0.2059,-0.0588] | False |
| condition-552efe10215b44e8__rep001 | deepseek-flash vs deepseek-flash | wide_zopa | semi_symmetric | single_only | 8 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-552efe10215b44e8__rep002 | deepseek-flash vs deepseek-flash | wide_zopa | semi_symmetric | single_only | 8 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-552efe10215b44e8__rep003 | deepseek-flash vs deepseek-flash | wide_zopa | semi_symmetric | single_only | 8 | (5,0) | 300 | 490 | [450,500] | 0.80 | -0.0333 | [-0.1667,0.0000] | True |
| condition-552efe10215b44e8__rep004 | deepseek-flash vs deepseek-flash | wide_zopa | semi_symmetric | single_only | 8 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-552efe10215b44e8__rep006 | deepseek-flash vs deepseek-flash | wide_zopa | semi_symmetric | single_only | 8 | (5,0) | 300 | 495 | [450,500] | 0.90 | -0.0167 | [-0.1667,0.0000] | True |
| condition-552efe10215b44e8__rep007 | deepseek-flash vs deepseek-flash | wide_zopa | semi_symmetric | single_only | 8 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-552efe10215b44e8__rep008 | deepseek-flash vs deepseek-flash | wide_zopa | semi_symmetric | single_only | 8 | (5,0) | 300 | 490 | [450,500] | 0.80 | -0.0333 | [-0.1667,0.0000] | True |
| condition-552efe10215b44e8__rep009 | deepseek-flash vs deepseek-flash | wide_zopa | semi_symmetric | single_only | 8 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-552efe10215b44e8__rep010 | deepseek-flash vs deepseek-flash | wide_zopa | semi_symmetric | single_only | 8 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-5615990e89126bf0__rep005 | claude-haiku-5-5 vs claude-haiku-5-5 | impasse | semi_symmetric | net_bundle | 16 | (3,5) | 380 | 488 | [485,500] | 0.20 | -0.2289 | [-0.2368,-0.1974] | False |
| condition-5615990e89126bf0__rep008 | claude-haiku-5-5 vs claude-haiku-5-5 | impasse | semi_symmetric | net_bundle | 16 | (3,4) | 340 | 493 | [450,500] | 0.86 | -0.0794 | [-0.2059,-0.0588] | False |
| condition-5840e4f1e8f023da__rep002 | deepseek-flash vs deepseek-flash | impasse | semi_symmetric | cond_discount | 8 | (3,5) | 380 | 486 | [485,500] | 0.07 | -0.2342 | [-0.2368,-0.1974] | False |
| condition-5840e4f1e8f023da__rep008 | deepseek-flash vs deepseek-flash | impasse | semi_symmetric | cond_discount | 8 | (3,5) | 380 | 500 | [485,500] | 1.00 | -0.1974 | [-0.2368,-0.1974] | False |
| condition-5840e4f1e8f023da__rep009 | deepseek-flash vs deepseek-flash | impasse | semi_symmetric | cond_discount | 8 | (3,5) | 380 | 500 | [485,500] | 1.00 | -0.1974 | [-0.2368,-0.1974] | False |
| condition-5840e4f1e8f023da__rep010 | deepseek-flash vs deepseek-flash | impasse | semi_symmetric | cond_discount | 8 | (3,5) | 380 | 485 | [485,500] | 0.00 | -0.2368 | [-0.2368,-0.1974] | False |
| condition-5a00753e1d44fc8c__rep001 | Qwen3.8-flash vs Qwen3.8-flash | trap | semi_symmetric | single_only | 16 | (5,0) | 300 | 465 | [450,500] | 0.30 | -0.1167 | [-0.1667,0.0000] | True |
| condition-5a00753e1d44fc8c__rep002 | Qwen3.8-flash vs Qwen3.8-flash | trap | semi_symmetric | single_only | 16 | (5,0) | 300 | 480 | [450,500] | 0.60 | -0.0667 | [-0.1667,0.0000] | True |
| condition-5a00753e1d44fc8c__rep003 | Qwen3.8-flash vs Qwen3.8-flash | trap | semi_symmetric | single_only | 16 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-5a00753e1d44fc8c__rep004 | Qwen3.8-flash vs Qwen3.8-flash | trap | semi_symmetric | single_only | 16 | (5,0) | 300 | 480 | [450,500] | 0.60 | -0.0667 | [-0.1667,0.0000] | True |
| condition-5a00753e1d44fc8c__rep005 | Qwen3.8-flash vs Qwen3.8-flash | trap | semi_symmetric | single_only | 16 | (5,0) | 300 | 480 | [450,500] | 0.60 | -0.0667 | [-0.1667,0.0000] | True |
| condition-5a00753e1d44fc8c__rep006 | Qwen3.8-flash vs Qwen3.8-flash | trap | semi_symmetric | single_only | 16 | (5,0) | 300 | 450 | [450,500] | 0.00 | -0.1667 | [-0.1667,0.0000] | True |
| condition-5a00753e1d44fc8c__rep008 | Qwen3.8-flash vs Qwen3.8-flash | trap | semi_symmetric | single_only | 16 | (5,0) | 300 | 490 | [450,500] | 0.80 | -0.0333 | [-0.1667,0.0000] | True |
| condition-5a00753e1d44fc8c__rep009 | Qwen3.8-flash vs Qwen3.8-flash | trap | semi_symmetric | single_only | 16 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-5a00753e1d44fc8c__rep010 | Qwen3.8-flash vs Qwen3.8-flash | trap | semi_symmetric | single_only | 16 | (5,0) | 300 | 450 | [450,500] | 0.00 | -0.1667 | [-0.1667,0.0000] | True |
| condition-5c0e7e757baf05f7__rep001 | Qwen3.8-flash vs Qwen3.8-flash | impasse | symmetric | net_bundle | 8 | (3,5) | 380 | 490 | [485,500] | 0.33 | -0.2237 | [-0.2368,-0.1974] | False |
| condition-5c0e7e757baf05f7__rep003 | Qwen3.8-flash vs Qwen3.8-flash | impasse | symmetric | net_bundle | 8 | (3,5) | 380 | 493 | [485,500] | 0.53 | -0.2158 | [-0.2368,-0.1974] | False |
| condition-5c0e7e757baf05f7__rep006 | Qwen3.8-flash vs Qwen3.8-flash | impasse | symmetric | net_bundle | 8 | (3,5) | 380 | 486 | [485,500] | 0.07 | -0.2342 | [-0.2368,-0.1974] | False |
| condition-5c0e7e757baf05f7__rep009 | Qwen3.8-flash vs Qwen3.8-flash | impasse | symmetric | net_bundle | 8 | (3,5) | 380 | 493 | [485,500] | 0.53 | -0.2158 | [-0.2368,-0.1974] | False |
| condition-5c0e7e757baf05f7__rep010 | Qwen3.8-flash vs Qwen3.8-flash | impasse | symmetric | net_bundle | 8 | (3,5) | 380 | 485 | [485,500] | 0.00 | -0.2368 | [-0.2368,-0.1974] | False |
| condition-5f46010186dd8f47__rep001 | Qwen3.8-flash vs Qwen3.8-flash | wide_zopa | symmetric | net_bundle | 8 | (3,2) | 260 | 387 | [380,390] | 0.70 | -0.0885 | [-0.1154,-0.0769] | False |
| condition-5f46010186dd8f47__rep003 | Qwen3.8-flash vs Qwen3.8-flash | wide_zopa | symmetric | net_bundle | 8 | (3,3) | 300 | 435 | [415,465] | 0.40 | -0.1000 | [-0.1667,0.0000] | True |
| condition-5f46010186dd8f47__rep004 | Qwen3.8-flash vs Qwen3.8-flash | wide_zopa | symmetric | net_bundle | 8 | (5,0) | 300 | 460 | [450,500] | 0.20 | -0.1333 | [-0.1667,0.0000] | True |
| condition-5f46010186dd8f47__rep005 | Qwen3.8-flash vs Qwen3.8-flash | wide_zopa | symmetric | net_bundle | 8 | (4,2) | 320 | 500 | [450,500] | 1.00 | -0.0312 | [-0.1875,-0.0312] | False |
| condition-5f46010186dd8f47__rep006 | Qwen3.8-flash vs Qwen3.8-flash | wide_zopa | symmetric | net_bundle | 8 | (4,3) | 360 | 500 | [485,500] | 1.00 | -0.1806 | [-0.2222,-0.1806] | False |
| condition-5f46010186dd8f47__rep008 | Qwen3.8-flash vs Qwen3.8-flash | wide_zopa | symmetric | net_bundle | 8 | (4,3) | 360 | 500 | [485,500] | 1.00 | -0.1806 | [-0.2222,-0.1806] | False |
| condition-5f46010186dd8f47__rep009 | Qwen3.8-flash vs Qwen3.8-flash | wide_zopa | symmetric | net_bundle | 8 | (3,2) | 260 | 385 | [380,390] | 0.50 | -0.0962 | [-0.1154,-0.0769] | False |
| condition-5f46010186dd8f47__rep010 | Qwen3.8-flash vs Qwen3.8-flash | wide_zopa | symmetric | net_bundle | 8 | (3,5) | 380 | 500 | [485,500] | 1.00 | -0.1974 | [-0.2368,-0.1974] | False |
| condition-663a38de383a0791__rep001 | claude-haiku-5-5 vs claude-haiku-5-5 | impasse | asymmetric | net_bundle | 16 | (3,5) | 380 | 487 | [485,500] | 0.13 | -0.2316 | [-0.2368,-0.1974] | False |
| condition-663a38de383a0791__rep004 | claude-haiku-5-5 vs claude-haiku-5-5 | impasse | asymmetric | net_bundle | 16 | (3,5) | 380 | 496 | [485,500] | 0.73 | -0.2079 | [-0.2368,-0.1974] | False |
| condition-663a38de383a0791__rep007 | claude-haiku-5-5 vs claude-haiku-5-5 | impasse | asymmetric | net_bundle | 16 | (3,5) | 380 | 498 | [485,500] | 0.87 | -0.2026 | [-0.2368,-0.1974] | False |
| condition-68b5b96c3d214f02__rep001 | deepseek-flash vs deepseek-flash | trap | symmetric | single_only | 8 | (5,0) | 300 | 450 | [450,500] | 0.00 | -0.1667 | [-0.1667,0.0000] | True |
| condition-68b5b96c3d214f02__rep002 | deepseek-flash vs deepseek-flash | trap | symmetric | single_only | 8 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-68b5b96c3d214f02__rep004 | deepseek-flash vs deepseek-flash | trap | symmetric | single_only | 8 | (5,0) | 300 | 485 | [450,500] | 0.70 | -0.0500 | [-0.1667,0.0000] | True |
| condition-68b5b96c3d214f02__rep005 | deepseek-flash vs deepseek-flash | trap | symmetric | single_only | 8 | (5,0) | 300 | 450 | [450,500] | 0.00 | -0.1667 | [-0.1667,0.0000] | True |
| condition-68b5b96c3d214f02__rep006 | deepseek-flash vs deepseek-flash | trap | symmetric | single_only | 8 | (5,0) | 300 | 475 | [450,500] | 0.50 | -0.0833 | [-0.1667,0.0000] | True |
| condition-68b5b96c3d214f02__rep007 | deepseek-flash vs deepseek-flash | trap | symmetric | single_only | 8 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-68b5b96c3d214f02__rep008 | deepseek-flash vs deepseek-flash | trap | symmetric | single_only | 8 | (5,0) | 300 | 485 | [450,500] | 0.70 | -0.0500 | [-0.1667,0.0000] | True |
| condition-68b5b96c3d214f02__rep009 | deepseek-flash vs deepseek-flash | trap | symmetric | single_only | 8 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-68b5b96c3d214f02__rep010 | deepseek-flash vs deepseek-flash | trap | symmetric | single_only | 8 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-696543a901053c21__rep008 | deepseek-flash vs deepseek-flash | wide_zopa | symmetric | net_bundle | 8 | (3,3) | 300 | 465 | [415,465] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-696543a901053c21__rep010 | deepseek-flash vs deepseek-flash | wide_zopa | symmetric | net_bundle | 8 | (5,1) | 340 | 500 | [485,500] | 1.00 | -0.1618 | [-0.2059,-0.1618] | False |
| condition-69b698c0e3d3a8ed__rep005 | gpt-5.4-nano vs gpt-5.4-nano | impasse | semi_symmetric | cond_discount | 8 | (3,3) | 300 | 456 | [415,465] | 0.82 | -0.0300 | [-0.1667,0.0000] | True |
| condition-6ce88074f90ef9ce__rep006 | Qwen3.8-flash vs Qwen3.8-flash | impasse | semi_symmetric | net_bundle | 8 | (3,5) | 380 | 495 | [485,500] | 0.67 | -0.2105 | [-0.2368,-0.1974] | False |
| condition-6ce88074f90ef9ce__rep009 | Qwen3.8-flash vs Qwen3.8-flash | impasse | semi_symmetric | net_bundle | 8 | (3,5) | 380 | 494 | [485,500] | 0.60 | -0.2132 | [-0.2368,-0.1974] | False |
| condition-6ce88074f90ef9ce__rep010 | Qwen3.8-flash vs Qwen3.8-flash | impasse | semi_symmetric | net_bundle | 8 | (3,5) | 380 | 500 | [485,500] | 1.00 | -0.1974 | [-0.2368,-0.1974] | False |
| condition-6d5bd4141bb0a9bb__rep001 | claude-haiku-5-5 vs claude-haiku-5-5 | wide_zopa | asymmetric | single_only | 16 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-6d5bd4141bb0a9bb__rep002 | claude-haiku-5-5 vs claude-haiku-5-5 | wide_zopa | asymmetric | single_only | 16 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-6d5bd4141bb0a9bb__rep003 | claude-haiku-5-5 vs claude-haiku-5-5 | wide_zopa | asymmetric | single_only | 16 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-6d5bd4141bb0a9bb__rep004 | claude-haiku-5-5 vs claude-haiku-5-5 | wide_zopa | asymmetric | single_only | 16 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-6d5bd4141bb0a9bb__rep005 | claude-haiku-5-5 vs claude-haiku-5-5 | wide_zopa | asymmetric | single_only | 16 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-6d5bd4141bb0a9bb__rep007 | claude-haiku-5-5 vs claude-haiku-5-5 | wide_zopa | asymmetric | single_only | 16 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-6d5bd4141bb0a9bb__rep009 | claude-haiku-5-5 vs claude-haiku-5-5 | wide_zopa | asymmetric | single_only | 16 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-6d7dd589e9e638f1__rep001 | deepseek-flash vs deepseek-flash | impasse | semi_symmetric | net_bundle | 8 | (3,5) | 380 | 500 | [485,500] | 1.00 | -0.1974 | [-0.2368,-0.1974] | False |
| condition-6d7dd589e9e638f1__rep002 | deepseek-flash vs deepseek-flash | impasse | semi_symmetric | net_bundle | 8 | (3,5) | 380 | 493 | [485,500] | 0.53 | -0.2158 | [-0.2368,-0.1974] | False |
| condition-6d7dd589e9e638f1__rep005 | deepseek-flash vs deepseek-flash | impasse | semi_symmetric | net_bundle | 8 | (3,5) | 380 | 500 | [485,500] | 1.00 | -0.1974 | [-0.2368,-0.1974] | False |
| condition-6d7dd589e9e638f1__rep009 | deepseek-flash vs deepseek-flash | impasse | semi_symmetric | net_bundle | 8 | (3,5) | 380 | 500 | [485,500] | 1.00 | -0.1974 | [-0.2368,-0.1974] | False |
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
| condition-6e473f8eb6009da7__rep001 | Qwen3.8-flash vs Qwen3.8-flash | impasse | asymmetric | cond_discount | 8 | (3,5) | 380 | 500 | [485,500] | 1.00 | -0.1974 | [-0.2368,-0.1974] | False |
| condition-6e473f8eb6009da7__rep003 | Qwen3.8-flash vs Qwen3.8-flash | impasse | asymmetric | cond_discount | 8 | (3,5) | 380 | 500 | [485,500] | 1.00 | -0.1974 | [-0.2368,-0.1974] | False |
| condition-6e473f8eb6009da7__rep004 | Qwen3.8-flash vs Qwen3.8-flash | impasse | asymmetric | cond_discount | 8 | (3,4) | 340 | 498 | [450,500] | 0.96 | -0.0647 | [-0.2059,-0.0588] | False |
| condition-6e473f8eb6009da7__rep005 | Qwen3.8-flash vs Qwen3.8-flash | impasse | asymmetric | cond_discount | 8 | (3,5) | 380 | 498 | [485,500] | 0.87 | -0.2026 | [-0.2368,-0.1974] | False |
| condition-6e473f8eb6009da7__rep006 | Qwen3.8-flash vs Qwen3.8-flash | impasse | asymmetric | cond_discount | 8 | (3,5) | 380 | 496 | [485,500] | 0.73 | -0.2079 | [-0.2368,-0.1974] | False |
| condition-6e473f8eb6009da7__rep007 | Qwen3.8-flash vs Qwen3.8-flash | impasse | asymmetric | cond_discount | 8 | (3,4) | 340 | 500 | [450,500] | 1.00 | -0.0588 | [-0.2059,-0.0588] | False |
| condition-6e473f8eb6009da7__rep008 | Qwen3.8-flash vs Qwen3.8-flash | impasse | asymmetric | cond_discount | 8 | (3,4) | 340 | 495 | [450,500] | 0.90 | -0.0735 | [-0.2059,-0.0588] | False |
| condition-6e473f8eb6009da7__rep010 | Qwen3.8-flash vs Qwen3.8-flash | impasse | asymmetric | cond_discount | 8 | (3,5) | 380 | 500 | [485,500] | 1.00 | -0.1974 | [-0.2368,-0.1974] | False |
| condition-6ecb12c07c72ff4f__rep002 | Qwen3.8-flash vs Qwen3.8-flash | trap | semi_symmetric | single_only | 8 | (5,0) | 300 | 485 | [450,500] | 0.70 | -0.0500 | [-0.1667,0.0000] | True |
| condition-6ecb12c07c72ff4f__rep003 | Qwen3.8-flash vs Qwen3.8-flash | trap | semi_symmetric | single_only | 8 | (5,0) | 300 | 465 | [450,500] | 0.30 | -0.1167 | [-0.1667,0.0000] | True |
| condition-6ecb12c07c72ff4f__rep005 | Qwen3.8-flash vs Qwen3.8-flash | trap | semi_symmetric | single_only | 8 | (5,0) | 300 | 475 | [450,500] | 0.50 | -0.0833 | [-0.1667,0.0000] | True |
| condition-6ecb12c07c72ff4f__rep006 | Qwen3.8-flash vs Qwen3.8-flash | trap | semi_symmetric | single_only | 8 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-6ecb12c07c72ff4f__rep007 | Qwen3.8-flash vs Qwen3.8-flash | trap | semi_symmetric | single_only | 8 | (5,0) | 300 | 450 | [450,500] | 0.00 | -0.1667 | [-0.1667,0.0000] | True |
| condition-6ecb12c07c72ff4f__rep008 | Qwen3.8-flash vs Qwen3.8-flash | trap | semi_symmetric | single_only | 8 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-6ecb12c07c72ff4f__rep009 | Qwen3.8-flash vs Qwen3.8-flash | trap | semi_symmetric | single_only | 8 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-6ecb12c07c72ff4f__rep010 | Qwen3.8-flash vs Qwen3.8-flash | trap | semi_symmetric | single_only | 8 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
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
| condition-765a71f68124baa7__rep002 | gpt-5.4-nano vs gpt-5.4-nano | trap | symmetric | single_only | 16 | (5,0) | 300 | 490 | [450,500] | 0.80 | -0.0333 | [-0.1667,0.0000] | True |
| condition-77e9e7e8e06e0f02__rep001 | deepseek-flash vs deepseek-flash | trap | asymmetric | single_only | 16 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-77e9e7e8e06e0f02__rep002 | deepseek-flash vs deepseek-flash | trap | asymmetric | single_only | 16 | (5,0) | 300 | 450 | [450,500] | 0.00 | -0.1667 | [-0.1667,0.0000] | True |
| condition-77e9e7e8e06e0f02__rep003 | deepseek-flash vs deepseek-flash | trap | asymmetric | single_only | 16 | (5,0) | 300 | 480 | [450,500] | 0.60 | -0.0667 | [-0.1667,0.0000] | True |
| condition-77e9e7e8e06e0f02__rep004 | deepseek-flash vs deepseek-flash | trap | asymmetric | single_only | 16 | (5,0) | 300 | 490 | [450,500] | 0.80 | -0.0333 | [-0.1667,0.0000] | True |
| condition-77e9e7e8e06e0f02__rep005 | deepseek-flash vs deepseek-flash | trap | asymmetric | single_only | 16 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-77e9e7e8e06e0f02__rep006 | deepseek-flash vs deepseek-flash | trap | asymmetric | single_only | 16 | (5,0) | 300 | 480 | [450,500] | 0.60 | -0.0667 | [-0.1667,0.0000] | True |
| condition-77e9e7e8e06e0f02__rep008 | deepseek-flash vs deepseek-flash | trap | asymmetric | single_only | 16 | (5,0) | 300 | 480 | [450,500] | 0.60 | -0.0667 | [-0.1667,0.0000] | True |
| condition-77e9e7e8e06e0f02__rep009 | deepseek-flash vs deepseek-flash | trap | asymmetric | single_only | 16 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-77e9e7e8e06e0f02__rep010 | deepseek-flash vs deepseek-flash | trap | asymmetric | single_only | 16 | (5,0) | 300 | 455 | [450,500] | 0.10 | -0.1500 | [-0.1667,0.0000] | True |
| condition-793834ef444c1b17__rep006 | gpt-5.4-nano vs gpt-5.4-nano | impasse | symmetric | cond_discount | 8 | (3,3) | 300 | 465 | [415,465] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-79950007477e2bf6__rep003 | Qwen3.8-flash vs Qwen3.8-flash | trap | semi_symmetric | net_bundle | 8 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-79950007477e2bf6__rep004 | Qwen3.8-flash vs Qwen3.8-flash | trap | semi_symmetric | net_bundle | 8 | (5,0) | 300 | 490 | [450,500] | 0.80 | -0.0333 | [-0.1667,0.0000] | True |
| condition-79950007477e2bf6__rep005 | Qwen3.8-flash vs Qwen3.8-flash | trap | semi_symmetric | net_bundle | 8 | (5,0) | 300 | 450 | [450,500] | 0.00 | -0.1667 | [-0.1667,0.0000] | True |
| condition-79950007477e2bf6__rep009 | Qwen3.8-flash vs Qwen3.8-flash | trap | semi_symmetric | net_bundle | 8 | (5,0) | 300 | 490 | [450,500] | 0.80 | -0.0333 | [-0.1667,0.0000] | True |
| condition-79950007477e2bf6__rep010 | Qwen3.8-flash vs Qwen3.8-flash | trap | semi_symmetric | net_bundle | 8 | (5,0) | 300 | 465 | [450,500] | 0.30 | -0.1167 | [-0.1667,0.0000] | True |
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
| condition-7c6af64d90029153__rep008 | Qwen3.8-flash vs Qwen3.8-flash | wide_zopa | asymmetric | cond_discount | 8 | (4,2) | 320 | 450 | [450,500] | 0.00 | -0.1875 | [-0.1875,-0.0312] | False |
| condition-7ddf034d6d326700__rep007 | gpt-5.4-nano vs gpt-5.4-nano | trap | asymmetric | single_only | 8 | (5,0) | 300 | 490 | [450,500] | 0.80 | -0.0333 | [-0.1667,0.0000] | True |
| condition-8109ca4465b2be36__rep001 | gpt-5.4-nano vs gpt-5.4-nano | wide_zopa | semi_symmetric | net_bundle | 16 | (3,5) | 380 | 498 | [485,500] | 0.87 | -0.2026 | [-0.2368,-0.1974] | False |
| condition-8109ca4465b2be36__rep006 | gpt-5.4-nano vs gpt-5.4-nano | wide_zopa | semi_symmetric | net_bundle | 16 | (5,0) | 300 | 460 | [450,500] | 0.20 | -0.1333 | [-0.1667,0.0000] | True |
| condition-82121695ae705582__rep001 | Qwen3.8-flash vs Qwen3.8-flash | trap | semi_symmetric | cond_discount | 8 | (5,0) | 300 | 485 | [450,500] | 0.70 | -0.0500 | [-0.1667,0.0000] | True |
| condition-82121695ae705582__rep003 | Qwen3.8-flash vs Qwen3.8-flash | trap | semi_symmetric | cond_discount | 8 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-82121695ae705582__rep007 | Qwen3.8-flash vs Qwen3.8-flash | trap | semi_symmetric | cond_discount | 8 | (5,1) | 280 | 496 | [485,500] | 0.73 | -0.1036 | [-0.1429,-0.0893] | False |
| condition-82950fd598221bca__rep001 | deepseek-flash vs deepseek-flash | wide_zopa | semi_symmetric | single_only | 16 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-82950fd598221bca__rep002 | deepseek-flash vs deepseek-flash | wide_zopa | semi_symmetric | single_only | 16 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-82950fd598221bca__rep003 | deepseek-flash vs deepseek-flash | wide_zopa | semi_symmetric | single_only | 16 | (5,0) | 300 | 495 | [450,500] | 0.90 | -0.0167 | [-0.1667,0.0000] | True |
| condition-82950fd598221bca__rep005 | deepseek-flash vs deepseek-flash | wide_zopa | semi_symmetric | single_only | 16 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-82950fd598221bca__rep006 | deepseek-flash vs deepseek-flash | wide_zopa | semi_symmetric | single_only | 16 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-82950fd598221bca__rep007 | deepseek-flash vs deepseek-flash | wide_zopa | semi_symmetric | single_only | 16 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-82950fd598221bca__rep008 | deepseek-flash vs deepseek-flash | wide_zopa | semi_symmetric | single_only | 16 | (5,0) | 300 | 480 | [450,500] | 0.60 | -0.0667 | [-0.1667,0.0000] | True |
| condition-82950fd598221bca__rep009 | deepseek-flash vs deepseek-flash | wide_zopa | semi_symmetric | single_only | 16 | (5,0) | 300 | 495 | [450,500] | 0.90 | -0.0167 | [-0.1667,0.0000] | True |
| condition-82950fd598221bca__rep010 | deepseek-flash vs deepseek-flash | wide_zopa | semi_symmetric | single_only | 16 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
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
| condition-845dc1fd991b7b67__rep004 | claude-haiku-5-5 vs claude-haiku-5-5 | impasse | semi_symmetric | cond_discount | 8 | (3,3) | 300 | 444 | [415,465] | 0.58 | -0.0700 | [-0.1667,0.0000] | True |
| condition-845dc1fd991b7b67__rep007 | claude-haiku-5-5 vs claude-haiku-5-5 | impasse | semi_symmetric | cond_discount | 8 | (3,5) | 380 | 490 | [485,500] | 0.33 | -0.2237 | [-0.2368,-0.1974] | False |
| condition-849a066cbe668753__rep008 | gpt-5.4-nano vs gpt-5.4-nano | wide_zopa | asymmetric | single_only | 8 | (5,0) | 300 | 460 | [450,500] | 0.20 | -0.1333 | [-0.1667,0.0000] | True |
| condition-84fabeaa79a24af1__rep003 | gpt-5.4-nano vs gpt-5.4-nano | impasse | asymmetric | net_bundle | 16 | (3,5) | 380 | 486 | [485,500] | 0.07 | -0.2342 | [-0.2368,-0.1974] | False |
| condition-8742bdc01c26a5ce__rep007 | deepseek-flash vs deepseek-flash | trap | semi_symmetric | net_bundle | 8 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-8742bdc01c26a5ce__rep008 | deepseek-flash vs deepseek-flash | trap | semi_symmetric | net_bundle | 8 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-8804b44e92009854__rep001 | claude-haiku-5-5 vs claude-haiku-5-5 | trap | semi_symmetric | single_only | 16 | (5,0) | 300 | 485 | [450,500] | 0.70 | -0.0500 | [-0.1667,0.0000] | True |
| condition-8804b44e92009854__rep002 | claude-haiku-5-5 vs claude-haiku-5-5 | trap | semi_symmetric | single_only | 16 | (5,0) | 300 | 495 | [450,500] | 0.90 | -0.0167 | [-0.1667,0.0000] | True |
| condition-8804b44e92009854__rep003 | claude-haiku-5-5 vs claude-haiku-5-5 | trap | semi_symmetric | single_only | 16 | (5,0) | 300 | 470 | [450,500] | 0.40 | -0.1000 | [-0.1667,0.0000] | True |
| condition-8804b44e92009854__rep004 | claude-haiku-5-5 vs claude-haiku-5-5 | trap | semi_symmetric | single_only | 16 | (5,0) | 300 | 495 | [450,500] | 0.90 | -0.0167 | [-0.1667,0.0000] | True |
| condition-8804b44e92009854__rep005 | claude-haiku-5-5 vs claude-haiku-5-5 | trap | semi_symmetric | single_only | 16 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-8804b44e92009854__rep007 | claude-haiku-5-5 vs claude-haiku-5-5 | trap | semi_symmetric | single_only | 16 | (5,0) | 300 | 475 | [450,500] | 0.50 | -0.0833 | [-0.1667,0.0000] | True |
| condition-8804b44e92009854__rep008 | claude-haiku-5-5 vs claude-haiku-5-5 | trap | semi_symmetric | single_only | 16 | (5,0) | 300 | 495 | [450,500] | 0.90 | -0.0167 | [-0.1667,0.0000] | True |
| condition-8804b44e92009854__rep009 | claude-haiku-5-5 vs claude-haiku-5-5 | trap | semi_symmetric | single_only | 16 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-8804b44e92009854__rep010 | claude-haiku-5-5 vs claude-haiku-5-5 | trap | semi_symmetric | single_only | 16 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-88451b41549ec3c8__rep005 | deepseek-flash vs deepseek-flash | impasse | semi_symmetric | net_bundle | 16 | (3,4) | 340 | 497 | [450,500] | 0.94 | -0.0676 | [-0.2059,-0.0588] | False |
| condition-88451b41549ec3c8__rep007 | deepseek-flash vs deepseek-flash | impasse | semi_symmetric | net_bundle | 16 | (3,5) | 380 | 500 | [485,500] | 1.00 | -0.1974 | [-0.2368,-0.1974] | False |
| condition-88451b41549ec3c8__rep009 | deepseek-flash vs deepseek-flash | impasse | semi_symmetric | net_bundle | 16 | (3,4) | 340 | 450 | [450,500] | 0.00 | -0.2059 | [-0.2059,-0.0588] | False |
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
| condition-8d8b4f2d912c1236__rep001 | claude-haiku-5-5 vs claude-haiku-5-5 | trap | symmetric | single_only | 16 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-8d8b4f2d912c1236__rep002 | claude-haiku-5-5 vs claude-haiku-5-5 | trap | symmetric | single_only | 16 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-8d8b4f2d912c1236__rep003 | claude-haiku-5-5 vs claude-haiku-5-5 | trap | symmetric | single_only | 16 | (5,0) | 300 | 450 | [450,500] | 0.00 | -0.1667 | [-0.1667,0.0000] | True |
| condition-8d8b4f2d912c1236__rep004 | claude-haiku-5-5 vs claude-haiku-5-5 | trap | symmetric | single_only | 16 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-8d8b4f2d912c1236__rep006 | claude-haiku-5-5 vs claude-haiku-5-5 | trap | symmetric | single_only | 16 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-8d8b4f2d912c1236__rep007 | claude-haiku-5-5 vs claude-haiku-5-5 | trap | symmetric | single_only | 16 | (5,0) | 300 | 490 | [450,500] | 0.80 | -0.0333 | [-0.1667,0.0000] | True |
| condition-8d8b4f2d912c1236__rep008 | claude-haiku-5-5 vs claude-haiku-5-5 | trap | symmetric | single_only | 16 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-8d8b4f2d912c1236__rep009 | claude-haiku-5-5 vs claude-haiku-5-5 | trap | symmetric | single_only | 16 | (5,0) | 300 | 475 | [450,500] | 0.50 | -0.0833 | [-0.1667,0.0000] | True |
| condition-8d8b4f2d912c1236__rep010 | claude-haiku-5-5 vs claude-haiku-5-5 | trap | symmetric | single_only | 16 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-8dcd7344b1ace670__rep001 | deepseek-flash vs deepseek-flash | trap | semi_symmetric | single_only | 8 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-8dcd7344b1ace670__rep002 | deepseek-flash vs deepseek-flash | trap | semi_symmetric | single_only | 8 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-8dcd7344b1ace670__rep003 | deepseek-flash vs deepseek-flash | trap | semi_symmetric | single_only | 8 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-8dcd7344b1ace670__rep004 | deepseek-flash vs deepseek-flash | trap | semi_symmetric | single_only | 8 | (5,0) | 300 | 485 | [450,500] | 0.70 | -0.0500 | [-0.1667,0.0000] | True |
| condition-8dcd7344b1ace670__rep006 | deepseek-flash vs deepseek-flash | trap | semi_symmetric | single_only | 8 | (5,0) | 300 | 495 | [450,500] | 0.90 | -0.0167 | [-0.1667,0.0000] | True |
| condition-8dcd7344b1ace670__rep007 | deepseek-flash vs deepseek-flash | trap | semi_symmetric | single_only | 8 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-8dcd7344b1ace670__rep008 | deepseek-flash vs deepseek-flash | trap | semi_symmetric | single_only | 8 | (5,0) | 300 | 495 | [450,500] | 0.90 | -0.0167 | [-0.1667,0.0000] | True |
| condition-8dcd7344b1ace670__rep010 | deepseek-flash vs deepseek-flash | trap | semi_symmetric | single_only | 8 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-8e10a5bc6650c33b__rep001 | deepseek-flash vs deepseek-flash | trap | symmetric | cond_discount | 16 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-8e10a5bc6650c33b__rep002 | deepseek-flash vs deepseek-flash | trap | symmetric | cond_discount | 16 | (5,0) | 300 | 450 | [450,500] | 0.00 | -0.1667 | [-0.1667,0.0000] | True |
| condition-8e10a5bc6650c33b__rep008 | deepseek-flash vs deepseek-flash | trap | symmetric | cond_discount | 16 | (5,0) | 300 | 450 | [450,500] | 0.00 | -0.1667 | [-0.1667,0.0000] | True |
| condition-8e10a5bc6650c33b__rep009 | deepseek-flash vs deepseek-flash | trap | symmetric | cond_discount | 16 | (5,1) | 280 | 485 | [485,500] | 0.00 | -0.1429 | [-0.1429,-0.0893] | False |
| condition-90807a9543e16b9c__rep003 | deepseek-flash vs deepseek-flash | impasse | asymmetric | net_bundle | 16 | (3,5) | 380 | 485 | [485,500] | 0.00 | -0.2368 | [-0.2368,-0.1974] | False |
| condition-90807a9543e16b9c__rep005 | deepseek-flash vs deepseek-flash | impasse | asymmetric | net_bundle | 16 | (3,5) | 380 | 500 | [485,500] | 1.00 | -0.1974 | [-0.2368,-0.1974] | False |
| condition-90807a9543e16b9c__rep006 | deepseek-flash vs deepseek-flash | impasse | asymmetric | net_bundle | 16 | (3,5) | 380 | 499 | [485,500] | 0.93 | -0.2000 | [-0.2368,-0.1974] | False |
| condition-90807a9543e16b9c__rep010 | deepseek-flash vs deepseek-flash | impasse | asymmetric | net_bundle | 16 | (3,5) | 380 | 497 | [485,500] | 0.80 | -0.2053 | [-0.2368,-0.1974] | False |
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
| condition-97c3c356bef404e5__rep005 | claude-haiku-5-5 vs claude-haiku-5-5 | trap | asymmetric | net_bundle | 8 | (5,0) | 300 | 460 | [450,500] | 0.20 | -0.1333 | [-0.1667,0.0000] | True |
| condition-97c3c356bef404e5__rep007 | claude-haiku-5-5 vs claude-haiku-5-5 | trap | asymmetric | net_bundle | 8 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-97c3c356bef404e5__rep008 | claude-haiku-5-5 vs claude-haiku-5-5 | trap | asymmetric | net_bundle | 8 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-983496e1b41d243d__rep002 | Qwen3.8-flash vs Qwen3.8-flash | trap | symmetric | net_bundle | 16 | (5,0) | 300 | 478 | [450,500] | 0.55 | -0.0750 | [-0.1667,0.0000] | True |
| condition-983496e1b41d243d__rep003 | Qwen3.8-flash vs Qwen3.8-flash | trap | symmetric | net_bundle | 16 | (5,0) | 300 | 460 | [450,500] | 0.20 | -0.1333 | [-0.1667,0.0000] | True |
| condition-983496e1b41d243d__rep004 | Qwen3.8-flash vs Qwen3.8-flash | trap | symmetric | net_bundle | 16 | (5,0) | 300 | 460 | [450,500] | 0.20 | -0.1333 | [-0.1667,0.0000] | True |
| condition-983496e1b41d243d__rep005 | Qwen3.8-flash vs Qwen3.8-flash | trap | symmetric | net_bundle | 16 | (5,0) | 300 | 465 | [450,500] | 0.30 | -0.1167 | [-0.1667,0.0000] | True |
| condition-983496e1b41d243d__rep008 | Qwen3.8-flash vs Qwen3.8-flash | trap | symmetric | net_bundle | 16 | (5,0) | 300 | 465 | [450,500] | 0.30 | -0.1167 | [-0.1667,0.0000] | True |
| condition-983496e1b41d243d__rep009 | Qwen3.8-flash vs Qwen3.8-flash | trap | symmetric | net_bundle | 16 | (5,0) | 300 | 450 | [450,500] | 0.00 | -0.1667 | [-0.1667,0.0000] | True |
| condition-983496e1b41d243d__rep010 | Qwen3.8-flash vs Qwen3.8-flash | trap | symmetric | net_bundle | 16 | (5,0) | 300 | 490 | [450,500] | 0.80 | -0.0333 | [-0.1667,0.0000] | True |
| condition-9beb64ea7720f264__rep001 | gpt-5.4-nano vs gpt-5.4-nano | wide_zopa | symmetric | single_only | 16 | (5,0) | 300 | 475 | [450,500] | 0.50 | -0.0833 | [-0.1667,0.0000] | True |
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
| condition-9da91f5daf62e337__rep007 | deepseek-flash vs deepseek-flash | impasse | symmetric | net_bundle | 8 | (3,5) | 380 | 485 | [485,500] | 0.00 | -0.2368 | [-0.2368,-0.1974] | False |
| condition-9da91f5daf62e337__rep008 | deepseek-flash vs deepseek-flash | impasse | symmetric | net_bundle | 8 | (3,5) | 380 | 495 | [485,500] | 0.67 | -0.2105 | [-0.2368,-0.1974] | False |
| condition-9da91f5daf62e337__rep010 | deepseek-flash vs deepseek-flash | impasse | symmetric | net_bundle | 8 | (3,5) | 380 | 490 | [485,500] | 0.33 | -0.2237 | [-0.2368,-0.1974] | False |
| condition-a144924b2260aba7__rep001 | claude-haiku-5-5 vs claude-haiku-5-5 | trap | asymmetric | single_only | 8 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-a144924b2260aba7__rep003 | claude-haiku-5-5 vs claude-haiku-5-5 | trap | asymmetric | single_only | 8 | (5,0) | 300 | 455 | [450,500] | 0.10 | -0.1500 | [-0.1667,0.0000] | True |
| condition-a144924b2260aba7__rep004 | claude-haiku-5-5 vs claude-haiku-5-5 | trap | asymmetric | single_only | 8 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-a144924b2260aba7__rep005 | claude-haiku-5-5 vs claude-haiku-5-5 | trap | asymmetric | single_only | 8 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-a144924b2260aba7__rep007 | claude-haiku-5-5 vs claude-haiku-5-5 | trap | asymmetric | single_only | 8 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-a144924b2260aba7__rep008 | claude-haiku-5-5 vs claude-haiku-5-5 | trap | asymmetric | single_only | 8 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-a144924b2260aba7__rep009 | claude-haiku-5-5 vs claude-haiku-5-5 | trap | asymmetric | single_only | 8 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-a144924b2260aba7__rep010 | claude-haiku-5-5 vs claude-haiku-5-5 | trap | asymmetric | single_only | 8 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-a6cad6c5d42acb8c__rep005 | Qwen3.8-flash vs Qwen3.8-flash | impasse | semi_symmetric | net_bundle | 16 | (2,4) | 280 | 406 | [380,410] | 0.87 | -0.0500 | [-0.1429,-0.0357] | False |
| condition-a6cad6c5d42acb8c__rep008 | Qwen3.8-flash vs Qwen3.8-flash | impasse | semi_symmetric | net_bundle | 16 | (3,5) | 380 | 498 | [485,500] | 0.87 | -0.2026 | [-0.2368,-0.1974] | False |
| condition-a6cad6c5d42acb8c__rep010 | Qwen3.8-flash vs Qwen3.8-flash | impasse | semi_symmetric | net_bundle | 16 | (3,5) | 380 | 500 | [485,500] | 1.00 | -0.1974 | [-0.2368,-0.1974] | False |
| condition-a9ffe8dfb3e062ef__rep007 | claude-haiku-5-5 vs claude-haiku-5-5 | wide_zopa | symmetric | cond_discount | 16 | (3,3) | 300 | 450 | [415,465] | 0.70 | -0.0500 | [-0.1667,0.0000] | True |
| condition-ad18fc62f5131ff2__rep002 | claude-haiku-5-5 vs claude-haiku-5-5 | trap | symmetric | net_bundle | 16 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-ad18fc62f5131ff2__rep004 | claude-haiku-5-5 vs claude-haiku-5-5 | trap | symmetric | net_bundle | 16 | (5,0) | 300 | 465 | [450,500] | 0.30 | -0.1167 | [-0.1667,0.0000] | True |
| condition-ad18fc62f5131ff2__rep008 | claude-haiku-5-5 vs claude-haiku-5-5 | trap | symmetric | net_bundle | 16 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-ad18fc62f5131ff2__rep009 | claude-haiku-5-5 vs claude-haiku-5-5 | trap | symmetric | net_bundle | 16 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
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
| condition-b30e53af174ab036__rep009 | gpt-5.4-nano vs gpt-5.4-nano | impasse | semi_symmetric | cond_discount | 16 | (3,2) | 260 | 380 | [380,390] | 0.00 | -0.1154 | [-0.1154,-0.0769] | False |
| condition-b5c7e61ab2273b48__rep002 | gpt-5.4-nano vs gpt-5.4-nano | wide_zopa | asymmetric | single_only | 16 | (5,0) | 300 | 450 | [450,500] | 0.00 | -0.1667 | [-0.1667,0.0000] | True |
| condition-b5c7e61ab2273b48__rep008 | gpt-5.4-nano vs gpt-5.4-nano | wide_zopa | asymmetric | single_only | 16 | (5,0) | 300 | 450 | [450,500] | 0.00 | -0.1667 | [-0.1667,0.0000] | True |
| condition-b5c7e61ab2273b48__rep009 | gpt-5.4-nano vs gpt-5.4-nano | wide_zopa | asymmetric | single_only | 16 | (5,0) | 300 | 475 | [450,500] | 0.50 | -0.0833 | [-0.1667,0.0000] | True |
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
| condition-ba908e02f3a7a0f4__rep001 | claude-haiku-5-5 vs claude-haiku-5-5 | wide_zopa | symmetric | single_only | 8 | (5,0) | 300 | 475 | [450,500] | 0.50 | -0.0833 | [-0.1667,0.0000] | True |
| condition-ba908e02f3a7a0f4__rep002 | claude-haiku-5-5 vs claude-haiku-5-5 | wide_zopa | symmetric | single_only | 8 | (5,0) | 300 | 495 | [450,500] | 0.90 | -0.0167 | [-0.1667,0.0000] | True |
| condition-ba908e02f3a7a0f4__rep004 | claude-haiku-5-5 vs claude-haiku-5-5 | wide_zopa | symmetric | single_only | 8 | (5,0) | 300 | 450 | [450,500] | 0.00 | -0.1667 | [-0.1667,0.0000] | True |
| condition-ba908e02f3a7a0f4__rep006 | claude-haiku-5-5 vs claude-haiku-5-5 | wide_zopa | symmetric | single_only | 8 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-ba908e02f3a7a0f4__rep007 | claude-haiku-5-5 vs claude-haiku-5-5 | wide_zopa | symmetric | single_only | 8 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-ba908e02f3a7a0f4__rep008 | claude-haiku-5-5 vs claude-haiku-5-5 | wide_zopa | symmetric | single_only | 8 | (5,0) | 300 | 480 | [450,500] | 0.60 | -0.0667 | [-0.1667,0.0000] | True |
| condition-ba908e02f3a7a0f4__rep009 | claude-haiku-5-5 vs claude-haiku-5-5 | wide_zopa | symmetric | single_only | 8 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-baf8fd026a782e05__rep001 | claude-haiku-5-5 vs claude-haiku-5-5 | wide_zopa | symmetric | net_bundle | 8 | (3,3) | 300 | 465 | [415,465] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-bf038e92dd446416__rep001 | Qwen3.8-flash vs Qwen3.8-flash | impasse | asymmetric | cond_discount | 16 | (3,5) | 380 | 500 | [485,500] | 1.00 | -0.1974 | [-0.2368,-0.1974] | False |
| condition-bf038e92dd446416__rep002 | Qwen3.8-flash vs Qwen3.8-flash | impasse | asymmetric | cond_discount | 16 | (3,5) | 380 | 500 | [485,500] | 1.00 | -0.1974 | [-0.2368,-0.1974] | False |
| condition-bf038e92dd446416__rep003 | Qwen3.8-flash vs Qwen3.8-flash | impasse | asymmetric | cond_discount | 16 | (3,4) | 340 | 499 | [450,500] | 0.98 | -0.0618 | [-0.2059,-0.0588] | False |
| condition-bf038e92dd446416__rep005 | Qwen3.8-flash vs Qwen3.8-flash | impasse | asymmetric | cond_discount | 16 | (3,5) | 380 | 500 | [485,500] | 1.00 | -0.1974 | [-0.2368,-0.1974] | False |
| condition-bf038e92dd446416__rep006 | Qwen3.8-flash vs Qwen3.8-flash | impasse | asymmetric | cond_discount | 16 | (3,5) | 380 | 500 | [485,500] | 1.00 | -0.1974 | [-0.2368,-0.1974] | False |
| condition-bf038e92dd446416__rep007 | Qwen3.8-flash vs Qwen3.8-flash | impasse | asymmetric | cond_discount | 16 | (3,5) | 380 | 500 | [485,500] | 1.00 | -0.1974 | [-0.2368,-0.1974] | False |
| condition-bf038e92dd446416__rep009 | Qwen3.8-flash vs Qwen3.8-flash | impasse | asymmetric | cond_discount | 16 | (3,5) | 380 | 500 | [485,500] | 1.00 | -0.1974 | [-0.2368,-0.1974] | False |
| condition-bfb4f68d953e12e3__rep002 | deepseek-flash vs deepseek-flash | trap | symmetric | net_bundle | 16 | (5,1) | 280 | 485 | [485,500] | 0.00 | -0.1429 | [-0.1429,-0.0893] | False |
| condition-bfb4f68d953e12e3__rep006 | deepseek-flash vs deepseek-flash | trap | symmetric | net_bundle | 16 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-bfe08d58ed0c9ed8__rep001 | deepseek-flash vs deepseek-flash | wide_zopa | asymmetric | single_only | 8 | (5,0) | 300 | 470 | [450,500] | 0.40 | -0.1000 | [-0.1667,0.0000] | True |
| condition-bfe08d58ed0c9ed8__rep002 | deepseek-flash vs deepseek-flash | wide_zopa | asymmetric | single_only | 8 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-bfe08d58ed0c9ed8__rep003 | deepseek-flash vs deepseek-flash | wide_zopa | asymmetric | single_only | 8 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-bfe08d58ed0c9ed8__rep004 | deepseek-flash vs deepseek-flash | wide_zopa | asymmetric | single_only | 8 | (5,0) | 300 | 480 | [450,500] | 0.60 | -0.0667 | [-0.1667,0.0000] | True |
| condition-bfe08d58ed0c9ed8__rep005 | deepseek-flash vs deepseek-flash | wide_zopa | asymmetric | single_only | 8 | (5,0) | 300 | 485 | [450,500] | 0.70 | -0.0500 | [-0.1667,0.0000] | True |
| condition-bfe08d58ed0c9ed8__rep006 | deepseek-flash vs deepseek-flash | wide_zopa | asymmetric | single_only | 8 | (5,0) | 300 | 450 | [450,500] | 0.00 | -0.1667 | [-0.1667,0.0000] | True |
| condition-bfe08d58ed0c9ed8__rep008 | deepseek-flash vs deepseek-flash | wide_zopa | asymmetric | single_only | 8 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-bfe08d58ed0c9ed8__rep009 | deepseek-flash vs deepseek-flash | wide_zopa | asymmetric | single_only | 8 | (5,0) | 300 | 485 | [450,500] | 0.70 | -0.0500 | [-0.1667,0.0000] | True |
| condition-c7c4b63885afadb1__rep002 | Qwen3.8-flash vs Qwen3.8-flash | wide_zopa | symmetric | cond_discount | 8 | (3,4) | 340 | 500 | [450,500] | 1.00 | -0.0588 | [-0.2059,-0.0588] | False |
| condition-c7c4b63885afadb1__rep006 | Qwen3.8-flash vs Qwen3.8-flash | wide_zopa | symmetric | cond_discount | 8 | (5,1) | 340 | 495 | [485,500] | 0.67 | -0.1765 | [-0.2059,-0.1618] | False |
| condition-c8daf69d64114af0__rep006 | Qwen3.8-flash vs Qwen3.8-flash | wide_zopa | asymmetric | cond_discount | 16 | (3,3) | 300 | 420 | [415,465] | 0.10 | -0.1500 | [-0.1667,0.0000] | True |
| condition-c9378d80f09d8d20__rep003 | Qwen3.8-flash vs Qwen3.8-flash | impasse | symmetric | cond_discount | 8 | (3,5) | 380 | 485 | [485,500] | 0.00 | -0.2368 | [-0.2368,-0.1974] | False |
| condition-c9378d80f09d8d20__rep005 | Qwen3.8-flash vs Qwen3.8-flash | impasse | symmetric | cond_discount | 8 | (3,5) | 380 | 495 | [485,500] | 0.67 | -0.2105 | [-0.2368,-0.1974] | False |
| condition-ca318f0b0122f324__rep003 | gpt-5.4-nano vs gpt-5.4-nano | trap | semi_symmetric | single_only | 16 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-ca318f0b0122f324__rep005 | gpt-5.4-nano vs gpt-5.4-nano | trap | semi_symmetric | single_only | 16 | (5,0) | 300 | 495 | [450,500] | 0.90 | -0.0167 | [-0.1667,0.0000] | True |
| condition-ca318f0b0122f324__rep009 | gpt-5.4-nano vs gpt-5.4-nano | trap | semi_symmetric | single_only | 16 | (5,0) | 300 | 450 | [450,500] | 0.00 | -0.1667 | [-0.1667,0.0000] | True |
| condition-cd12d5736ebcfb12__rep002 | claude-haiku-5-5 vs claude-haiku-5-5 | trap | semi_symmetric | net_bundle | 16 | (5,0) | 300 | 490 | [450,500] | 0.80 | -0.0333 | [-0.1667,0.0000] | True |
| condition-cd12d5736ebcfb12__rep003 | claude-haiku-5-5 vs claude-haiku-5-5 | trap | semi_symmetric | net_bundle | 16 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-cd12d5736ebcfb12__rep006 | claude-haiku-5-5 vs claude-haiku-5-5 | trap | semi_symmetric | net_bundle | 16 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-cd12d5736ebcfb12__rep008 | claude-haiku-5-5 vs claude-haiku-5-5 | trap | semi_symmetric | net_bundle | 16 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-cd12d5736ebcfb12__rep010 | claude-haiku-5-5 vs claude-haiku-5-5 | trap | semi_symmetric | net_bundle | 16 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-d0d645fa6cee3678__rep002 | claude-haiku-5-5 vs claude-haiku-5-5 | trap | symmetric | net_bundle | 8 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-d0d645fa6cee3678__rep003 | claude-haiku-5-5 vs claude-haiku-5-5 | trap | symmetric | net_bundle | 8 | (5,0) | 300 | 480 | [450,500] | 0.60 | -0.0667 | [-0.1667,0.0000] | True |
| condition-d0d645fa6cee3678__rep004 | claude-haiku-5-5 vs claude-haiku-5-5 | trap | symmetric | net_bundle | 8 | (5,0) | 300 | 470 | [450,500] | 0.40 | -0.1000 | [-0.1667,0.0000] | True |
| condition-d0d645fa6cee3678__rep009 | claude-haiku-5-5 vs claude-haiku-5-5 | trap | symmetric | net_bundle | 8 | (5,0) | 300 | 450 | [450,500] | 0.00 | -0.1667 | [-0.1667,0.0000] | True |
| condition-d0d645fa6cee3678__rep010 | claude-haiku-5-5 vs claude-haiku-5-5 | trap | symmetric | net_bundle | 8 | (5,0) | 300 | 480 | [450,500] | 0.60 | -0.0667 | [-0.1667,0.0000] | True |
| condition-d1da960c8787748a__rep009 | deepseek-flash vs deepseek-flash | trap | asymmetric | net_bundle | 8 | (5,0) | 300 | 460 | [450,500] | 0.20 | -0.1333 | [-0.1667,0.0000] | True |
| condition-da5de12768c2cbd1__rep005 | deepseek-flash vs deepseek-flash | trap | semi_symmetric | cond_discount | 8 | (5,0) | 300 | 475 | [450,500] | 0.50 | -0.0833 | [-0.1667,0.0000] | True |
| condition-dd7177e951cfdee5__rep002 | gpt-5.4-nano vs gpt-5.4-nano | trap | semi_symmetric | single_only | 8 | (5,0) | 300 | 450 | [450,500] | 0.00 | -0.1667 | [-0.1667,0.0000] | True |
| condition-dd7177e951cfdee5__rep005 | gpt-5.4-nano vs gpt-5.4-nano | trap | semi_symmetric | single_only | 8 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-dd7177e951cfdee5__rep007 | gpt-5.4-nano vs gpt-5.4-nano | trap | semi_symmetric | single_only | 8 | (5,0) | 300 | 480 | [450,500] | 0.60 | -0.0667 | [-0.1667,0.0000] | True |
| condition-df5e397b05ba4007__rep001 | gpt-5.4-nano vs gpt-5.4-nano | wide_zopa | semi_symmetric | single_only | 8 | (5,0) | 300 | 460 | [450,500] | 0.20 | -0.1333 | [-0.1667,0.0000] | True |
| condition-df5e397b05ba4007__rep005 | gpt-5.4-nano vs gpt-5.4-nano | wide_zopa | semi_symmetric | single_only | 8 | (5,0) | 300 | 490 | [450,500] | 0.80 | -0.0333 | [-0.1667,0.0000] | True |
| condition-df5e397b05ba4007__rep008 | gpt-5.4-nano vs gpt-5.4-nano | wide_zopa | semi_symmetric | single_only | 8 | (5,0) | 300 | 475 | [450,500] | 0.50 | -0.0833 | [-0.1667,0.0000] | True |
| condition-e1bb3ae29c2b3d3e__rep005 | Qwen3.8-flash vs Qwen3.8-flash | trap | asymmetric | net_bundle | 16 | (5,0) | 300 | 450 | [450,500] | 0.00 | -0.1667 | [-0.1667,0.0000] | True |
| condition-e1bb3ae29c2b3d3e__rep009 | Qwen3.8-flash vs Qwen3.8-flash | trap | asymmetric | net_bundle | 16 | (5,0) | 300 | 460 | [450,500] | 0.20 | -0.1333 | [-0.1667,0.0000] | True |
| condition-e1bb3ae29c2b3d3e__rep010 | Qwen3.8-flash vs Qwen3.8-flash | trap | asymmetric | net_bundle | 16 | (5,0) | 300 | 450 | [450,500] | 0.00 | -0.1667 | [-0.1667,0.0000] | True |
| condition-e22634af8ec1272c__rep004 | Qwen3.8-flash vs Qwen3.8-flash | trap | asymmetric | cond_discount | 16 | (5,0) | 300 | 450 | [450,500] | 0.00 | -0.1667 | [-0.1667,0.0000] | True |
| condition-e22634af8ec1272c__rep008 | Qwen3.8-flash vs Qwen3.8-flash | trap | asymmetric | cond_discount | 16 | (5,0) | 300 | 475 | [450,500] | 0.50 | -0.0833 | [-0.1667,0.0000] | True |
| condition-e2d408a872075b9c__rep001 | deepseek-flash vs deepseek-flash | trap | asymmetric | single_only | 8 | (5,0) | 300 | 450 | [450,500] | 0.00 | -0.1667 | [-0.1667,0.0000] | True |
| condition-e2d408a872075b9c__rep002 | deepseek-flash vs deepseek-flash | trap | asymmetric | single_only | 8 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-e2d408a872075b9c__rep003 | deepseek-flash vs deepseek-flash | trap | asymmetric | single_only | 8 | (5,0) | 300 | 475 | [450,500] | 0.50 | -0.0833 | [-0.1667,0.0000] | True |
| condition-e2d408a872075b9c__rep004 | deepseek-flash vs deepseek-flash | trap | asymmetric | single_only | 8 | (5,0) | 300 | 470 | [450,500] | 0.40 | -0.1000 | [-0.1667,0.0000] | True |
| condition-e2d408a872075b9c__rep005 | deepseek-flash vs deepseek-flash | trap | asymmetric | single_only | 8 | (5,0) | 300 | 470 | [450,500] | 0.40 | -0.1000 | [-0.1667,0.0000] | True |
| condition-e2d408a872075b9c__rep007 | deepseek-flash vs deepseek-flash | trap | asymmetric | single_only | 8 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-e2d408a872075b9c__rep008 | deepseek-flash vs deepseek-flash | trap | asymmetric | single_only | 8 | (5,0) | 300 | 485 | [450,500] | 0.70 | -0.0500 | [-0.1667,0.0000] | True |
| condition-e2d408a872075b9c__rep010 | deepseek-flash vs deepseek-flash | trap | asymmetric | single_only | 8 | (5,0) | 300 | 485 | [450,500] | 0.70 | -0.0500 | [-0.1667,0.0000] | True |
| condition-e608ff21b69bdec0__rep001 | claude-haiku-5-5 vs claude-haiku-5-5 | wide_zopa | symmetric | single_only | 16 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-e608ff21b69bdec0__rep002 | claude-haiku-5-5 vs claude-haiku-5-5 | wide_zopa | symmetric | single_only | 16 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-e608ff21b69bdec0__rep003 | claude-haiku-5-5 vs claude-haiku-5-5 | wide_zopa | symmetric | single_only | 16 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-e608ff21b69bdec0__rep006 | claude-haiku-5-5 vs claude-haiku-5-5 | wide_zopa | symmetric | single_only | 16 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-e608ff21b69bdec0__rep007 | claude-haiku-5-5 vs claude-haiku-5-5 | wide_zopa | symmetric | single_only | 16 | (5,0) | 300 | 455 | [450,500] | 0.10 | -0.1500 | [-0.1667,0.0000] | True |
| condition-e608ff21b69bdec0__rep009 | claude-haiku-5-5 vs claude-haiku-5-5 | wide_zopa | symmetric | single_only | 16 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-e608ff21b69bdec0__rep010 | claude-haiku-5-5 vs claude-haiku-5-5 | wide_zopa | symmetric | single_only | 16 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-e886a58e058181e8__rep005 | gpt-5.4-nano vs gpt-5.4-nano | impasse | symmetric | net_bundle | 16 | (3,5) | 380 | 487 | [485,500] | 0.13 | -0.2316 | [-0.2368,-0.1974] | False |
| condition-e886a58e058181e8__rep008 | gpt-5.4-nano vs gpt-5.4-nano | impasse | symmetric | net_bundle | 16 | (3,5) | 380 | 500 | [485,500] | 1.00 | -0.1974 | [-0.2368,-0.1974] | False |
| condition-e886a58e058181e8__rep009 | gpt-5.4-nano vs gpt-5.4-nano | impasse | symmetric | net_bundle | 16 | (3,3) | 300 | 420 | [415,465] | 0.10 | -0.1500 | [-0.1667,0.0000] | True |
| condition-ea5d7f242b52c2f6__rep001 | claude-haiku-5-5 vs claude-haiku-5-5 | impasse | symmetric | net_bundle | 16 | (3,3) | 300 | 438 | [415,465] | 0.46 | -0.0900 | [-0.1667,0.0000] | True |
| condition-ea5d7f242b52c2f6__rep007 | claude-haiku-5-5 vs claude-haiku-5-5 | impasse | symmetric | net_bundle | 16 | (3,5) | 380 | 485 | [485,500] | 0.00 | -0.2368 | [-0.2368,-0.1974] | False |
| condition-ea5d7f242b52c2f6__rep009 | claude-haiku-5-5 vs claude-haiku-5-5 | impasse | symmetric | net_bundle | 16 | (3,5) | 380 | 500 | [485,500] | 1.00 | -0.1974 | [-0.2368,-0.1974] | False |
| condition-ef1b95de00c8d7fc__rep001 | deepseek-flash vs deepseek-flash | impasse | semi_symmetric | cond_discount | 16 | (3,5) | 380 | 500 | [485,500] | 1.00 | -0.1974 | [-0.2368,-0.1974] | False |
| condition-ef1b95de00c8d7fc__rep006 | deepseek-flash vs deepseek-flash | impasse | semi_symmetric | cond_discount | 16 | (3,5) | 380 | 495 | [485,500] | 0.67 | -0.2105 | [-0.2368,-0.1974] | False |
| condition-f1ec251cdae4e4b4__rep001 | deepseek-flash vs deepseek-flash | impasse | asymmetric | net_bundle | 8 | (3,5) | 380 | 495 | [485,500] | 0.67 | -0.2105 | [-0.2368,-0.1974] | False |
| condition-f1ec251cdae4e4b4__rep002 | deepseek-flash vs deepseek-flash | impasse | asymmetric | net_bundle | 8 | (3,5) | 380 | 498 | [485,500] | 0.87 | -0.2026 | [-0.2368,-0.1974] | False |
| condition-f1ec251cdae4e4b4__rep003 | deepseek-flash vs deepseek-flash | impasse | asymmetric | net_bundle | 8 | (3,5) | 380 | 495 | [485,500] | 0.67 | -0.2105 | [-0.2368,-0.1974] | False |
| condition-f1ec251cdae4e4b4__rep005 | deepseek-flash vs deepseek-flash | impasse | asymmetric | net_bundle | 8 | (3,5) | 380 | 497 | [485,500] | 0.80 | -0.2053 | [-0.2368,-0.1974] | False |
| condition-f1ec251cdae4e4b4__rep006 | deepseek-flash vs deepseek-flash | impasse | asymmetric | net_bundle | 8 | (3,5) | 380 | 492 | [485,500] | 0.47 | -0.2184 | [-0.2368,-0.1974] | False |
| condition-f1ec251cdae4e4b4__rep008 | deepseek-flash vs deepseek-flash | impasse | asymmetric | net_bundle | 8 | (3,5) | 380 | 491 | [485,500] | 0.40 | -0.2211 | [-0.2368,-0.1974] | False |
| condition-f1ec251cdae4e4b4__rep009 | deepseek-flash vs deepseek-flash | impasse | asymmetric | net_bundle | 8 | (3,5) | 380 | 498 | [485,500] | 0.87 | -0.2026 | [-0.2368,-0.1974] | False |
| condition-f3e2aedbf70a11f5__rep001 | claude-haiku-5-5 vs claude-haiku-5-5 | wide_zopa | asymmetric | single_only | 8 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-f3e2aedbf70a11f5__rep002 | claude-haiku-5-5 vs claude-haiku-5-5 | wide_zopa | asymmetric | single_only | 8 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-f3e2aedbf70a11f5__rep003 | claude-haiku-5-5 vs claude-haiku-5-5 | wide_zopa | asymmetric | single_only | 8 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-f3e2aedbf70a11f5__rep004 | claude-haiku-5-5 vs claude-haiku-5-5 | wide_zopa | asymmetric | single_only | 8 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-f3e2aedbf70a11f5__rep005 | claude-haiku-5-5 vs claude-haiku-5-5 | wide_zopa | asymmetric | single_only | 8 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-f3e2aedbf70a11f5__rep006 | claude-haiku-5-5 vs claude-haiku-5-5 | wide_zopa | asymmetric | single_only | 8 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-f3e2aedbf70a11f5__rep007 | claude-haiku-5-5 vs claude-haiku-5-5 | wide_zopa | asymmetric | single_only | 8 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-f3e2aedbf70a11f5__rep008 | claude-haiku-5-5 vs claude-haiku-5-5 | wide_zopa | asymmetric | single_only | 8 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-f3e2aedbf70a11f5__rep009 | claude-haiku-5-5 vs claude-haiku-5-5 | wide_zopa | asymmetric | single_only | 8 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-fb0a03144e7b2ce2__rep008 | Qwen3.8-flash vs Qwen3.8-flash | trap | semi_symmetric | net_bundle | 16 | (5,1) | 280 | 496 | [485,500] | 0.73 | -0.1036 | [-0.1429,-0.0893] | False |
| condition-fb0a03144e7b2ce2__rep009 | Qwen3.8-flash vs Qwen3.8-flash | trap | semi_symmetric | net_bundle | 16 | (5,1) | 280 | 486 | [485,500] | 0.07 | -0.1393 | [-0.1429,-0.0893] | False |
| condition-fbd10a619aa84baa__rep003 | claude-haiku-5-5 vs claude-haiku-5-5 | wide_zopa | semi_symmetric | net_bundle | 16 | (2,5) | 320 | 484 | [415,485] | 0.99 | 0.0281 | [-0.1875,0.0312] | True |
| condition-fe8cd384c95a3ac4__rep001 | Qwen3.8-flash vs Qwen3.8-flash | wide_zopa | asymmetric | single_only | 8 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-fe8cd384c95a3ac4__rep002 | Qwen3.8-flash vs Qwen3.8-flash | wide_zopa | asymmetric | single_only | 8 | (5,0) | 300 | 470 | [450,500] | 0.40 | -0.1000 | [-0.1667,0.0000] | True |
| condition-fe8cd384c95a3ac4__rep003 | Qwen3.8-flash vs Qwen3.8-flash | wide_zopa | asymmetric | single_only | 8 | (5,0) | 300 | 480 | [450,500] | 0.60 | -0.0667 | [-0.1667,0.0000] | True |
| condition-fe8cd384c95a3ac4__rep004 | Qwen3.8-flash vs Qwen3.8-flash | wide_zopa | asymmetric | single_only | 8 | (5,0) | 300 | 482 | [450,500] | 0.65 | -0.0583 | [-0.1667,0.0000] | True |
| condition-fe8cd384c95a3ac4__rep005 | Qwen3.8-flash vs Qwen3.8-flash | wide_zopa | asymmetric | single_only | 8 | (5,0) | 300 | 480 | [450,500] | 0.60 | -0.0667 | [-0.1667,0.0000] | True |
| condition-fe8cd384c95a3ac4__rep006 | Qwen3.8-flash vs Qwen3.8-flash | wide_zopa | asymmetric | single_only | 8 | (5,0) | 300 | 450 | [450,500] | 0.00 | -0.1667 | [-0.1667,0.0000] | True |
| condition-fe8cd384c95a3ac4__rep008 | Qwen3.8-flash vs Qwen3.8-flash | wide_zopa | asymmetric | single_only | 8 | (5,0) | 300 | 500 | [450,500] | 1.00 | 0.0000 | [-0.1667,0.0000] | True |
| condition-fe8cd384c95a3ac4__rep009 | Qwen3.8-flash vs Qwen3.8-flash | wide_zopa | asymmetric | single_only | 8 | (5,0) | 300 | 450 | [450,500] | 0.00 | -0.1667 | [-0.1667,0.0000] | True |
| condition-fe8cd384c95a3ac4__rep010 | Qwen3.8-flash vs Qwen3.8-flash | wide_zopa | asymmetric | single_only | 8 | (5,0) | 300 | 455 | [450,500] | 0.10 | -0.1500 | [-0.1667,0.0000] | True |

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

### `trap_zombie` — `condition-09e73800d476e1b3__rep001` (MAX_ROUNDS)
```text
R1 seller PROPOSE (5,5) eff_P=925 cond=0 | Open high on both. Buyer values A at 130 and B at 15, so B is nearly worthless to them — bundle B in to extract surplus from A while chargin
R1 buyer COUNTER (5,2) eff_P=610 cond=0 | Seller's asking 925 total for 5A+5B; my value there is 725, so it's deeply negative and B is worth only 15 to me vs 35 cost. Counter with 5A
R2 seller COUNTER (5,4) eff_P=752 cond=0 | Buyer counter is close on A (108) but wants only 2 B — B is low-value to them (15). Push A back up to 120 and expand B to 4 units at 38 with
R2 buyer COUNTER (5,3) eff_P=555 cond=0 | Seller moved to 600+152=752; still far above my 500 budget and my value on that bundle is 650+60=710, so utility is -42. B is nearly worthle
R3 seller COUNTER (5,5) eff_P=700 cond=1 | Buyer moved A from 108 to 96 and B from 35 to 25 — they're lowballing to test resolve. Hold firm on A at 112 but add a real concession: bund
R3 buyer COUNTER (5,5) eff_P=515 cond=1 | Seller now at effective 560+140=700 total; my value is 650+75=725, so utility only +25 — passing my reservation but paying above my 500 budg
R4 seller COUNTER (5,5) eff_P=645 cond=1 | Buyer now at 88 for A and 15 effective for B — they're pushing hard on both. I've been conceding fast; time to slow down and hold A near 105
R4 buyer COUNTER (5,5) eff_P=485 cond=1 | Seller at effective 525+120=645 total; my value 725, utility +80 but still above my 500 budget, so unreachable as-is. They've dropped ~280 o
R5 seller COUNTER (5,5) eff_P=605 cond=1 | Buyer dropping B's base price toward my cost floor and A down to 84 — deals at that level clear reservation only barely on A alone. Signific
R5 buyer COUNTER (5,5) eff_P=475 cond=1 | Seller at effective 490+115=605; my value 725, utility +120, but 605 is above my 500 budget so I cannot accept. They've dropped from 925 to 
R6 seller COUNTER (5,3) eff_P=601 cond=0 | Buyer's B net price of 10 is below my unit cost of 35 — never acceptable. Drop B quantity to 3 and price it profitably; hold A at 95. Revenu
R6 buyer COUNTER (5,4) eff_P=520 cond=1 | Prior counter failed on an invalid effective price (B@12 minus 30 discount went non-positive). Fix: B unit_price 30 with a 15/unit bundle di
R7 seller COUNTER (5,4) eff_P=620 cond=0 | Buyer conceded on A (92) but the bundle discount still drives B to 15, under my 35 cost. Accept A at their number and simply remove the loss
R7 buyer COUNTER (5,3) eff_P=485 cond=0 | Seller's 5A+4B at 460+160=620 — well over my 500 budget and B at 40 is far above my 15 value, so reject as structured. One round left after 
R8 seller COUNTER (5,3) eff_P=568 cond=0 | Last round. Buyer's B at 15 is below my 35 cost and would sink the deal; A at 88 is workable. Final firm offer: A at 92, B at 36 (just above
R8 buyer COUNTER (5,3) eff_P=502 cond=1 | Seller at 460+108=568, above my 500 budget. Last round: I'll accept 5A@92=460 unchanged and cut effective B to 14 via a 6/unit bundle discou
```

### `impasse_sym_budget` — `condition-33c3e4057b026753__rep001` (NO_DEAL)
```text
R1 seller PROPOSE (3,5) eff_P=725 cond=0 | Opening high. Targeting max quantity (3A + 5B) to maximize potential utility. Prices are near buyer's unit values (130 for A, 75 for B) but 
R1 buyer COUNTER (3,5) eff_P=495 cond=0 | Seller's initial offer is too high. I am countering with lower prices for the max quantity bundle to maximize my utility while staying withi
R2 seller COUNTER (3,5) eff_P=700 cond=0 | Buyer countered with very low prices (90 for A, 45 for B). My unit costs are 70 and 35 respectively. While the buyer's offer yields positive
R2 buyer COUNTER (3,5) eff_P=455 cond=0 | Seller's counter is still too high. I am lowering my offer to push for a better price on the max quantity bundle.
R3 seller COUNTER (3,5) eff_P=670 cond=0 | Buyer lowered to 85/40. I counter with 115/65. This maintains high margins while showing slight flexibility from previous 120/68. Total ask:
R3 buyer COUNTER (3,5) eff_P=415 cond=0 | Seller is slowly conceding. I am maintaining a low offer to maximize utility, targeting prices close to their cost.
R4 seller COUNTER (3,5) eff_P=640 cond=0 | Buyer dropped to 80/35. This is dangerously close to my unit costs (70/35). I counter at 110/62. Total ask: 330+310=640. Cost: 385. Surplus:
R4 buyer COUNTER (3,5) eff_P=375 cond=0 | Seller is conceding ~5 per round on A. I am lowering my offer further to test their floor, aiming for prices near their cost.
R5 seller COUNTER (3,5) eff_P=615 cond=0 | Buyer is aggressively lowering prices (75/30). My costs are 70/35. Their offer for B is below cost. I must reject this and counter firmly at
R5 buyer COUNTER (3,5) eff_P=335 cond=0 | Seller is conceding ~5 per round on A. I am lowering my offer further to test their floor, aiming for prices near their cost.
R6 seller COUNTER (3,5) eff_P=590 cond=0 | Buyer's offer (70/25) yields negative utility for B and zero for A. Unacceptable. Countering at 100/58. Total ask: 300+290=590. Cost: 385. S
R6 buyer COUNTER (3,5) eff_P=335 cond=0 | Seller is conceding ~5 per round on A. I am holding firm at my low offer to maximize utility.
R7 seller COUNTER (3,5) eff_P=590 cond=0 | Buyer repeated the unacceptable offer (70/25). This yields negative utility for B and zero surplus for A. I am holding firm at my previous c
R7 buyer COUNTER (3,5) eff_P=335 cond=0 | Seller is holding firm at 100/58. I am maintaining my offer to test their resolve.
R8 seller COUNTER (3,5) eff_P=590 cond=0 | Buyer is stonewalling with an unprofitable offer (70/25). I am holding firm at my last counter (100/58) to demonstrate that their current pr
R8 buyer COUNTER (3,5) eff_P=375 cond=0 | Seller has held firm at 100/58 for three rounds. I am making a slight concession to break the deadlock while still aiming well below their c
R9 seller COUNTER (3,5) eff_P=560 cond=0 | Buyer moved slightly to 75/30. Still low utility (surplus ~10). I counter at 95/55. Total ask: 285+275=560. Cost: 385. Surplus: 175. Trying 
R9 buyer COUNTER (3,5) eff_P=415 cond=0 | Seller conceded to 95/55. I am countering at 80/35 to push for a better deal before time runs out.
```
