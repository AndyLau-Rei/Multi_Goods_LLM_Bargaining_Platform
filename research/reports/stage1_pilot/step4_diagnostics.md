# Milestone 2 Step 4: Deep Micro-Behavioral & Failure Diagnostics Report

- **Data Source**: `research/runs/stage1_pilot.db`
- **Sample Size**: `80` runs (`15 AGREEMENT` / `20 MAX_ROUNDS` / `9 WALK_AWAY` / `36 FAILED_ACCEPT` / `0 INVALID_ACTION` / `0 ERROR`)

---

## 1. Key Finding 1: Max-Quantity Anchoring Trap & Zombie Bundling

Sellers broadly adopt a full-catalog max-quantity opening heuristic in Round 1, introducing a major structural confound across ZOPA zones:
- **`wide_zopa` and `trap`**: Sellers open with `(5,5)` in Round 1 in nearly all runs, but `(5,5)` has seller cost `525` plus reservation utility `100` (minimum feasible payment `625 > B=500`), which is **mathematically infeasible**.
- **`impasse`**: The same max-quantity opening `(3,5)` happens to hit the global optimal feasible frontier (`GFT = 380`), causing `impasse` to achieve a higher deal rate than `wide_zopa`.
- **Zombie Bundling**: In `trap` ($v_B=15 < c_B=35$), although deal-level `trap_rate = 0.000`, both parties keep `B` in the basket across 8 rounds (pushing `B`'s price down to `2–10` rather than dropping it), leaving 85%–92% of valid proposals containing `B`.

| ZOPA | Info Level | Contract Arm | R1 Max-Qty Opening Rate | Top Proposed Basket | Share | B Proposal Rate |
|---|---|---|---|---|---|---|
| impasse | asymmetric | cond_discount | 90.0% | `(3,5)` | 82.5% | 100.0% |
| impasse | asymmetric | net_bundle | 70.0% | `(3,5)` | 73.9% | 92.8% |
| impasse | symmetric | cond_discount | 90.0% | `(3,5)` | 85.0% | 100.0% |
| impasse | symmetric | net_bundle | 70.0% | `(3,5)` | 73.7% | 100.0% |
| trap | asymmetric | cond_discount | 70.0% | `(5,5)` | 54.7% | 91.2% |
| trap | asymmetric | net_bundle | 80.0% | `(5,5)` | 56.3% | 100.0% |
| wide_zopa | asymmetric | cond_discount | 70.0% | `(5,5)` | 71.7% | 98.6% |
| wide_zopa | asymmetric | net_bundle | 80.0% | `(5,5)` | 73.4% | 100.0% |

---

## 2. Key Finding 2: Fatal Failed `ACCEPT` Accounts for 36/80 (45.0%) of All Runs

Most `NO_DEAL` outcomes are not rational `WALK_AWAY` exits, but premature or miscalculated `ACCEPT` actions rejected by hard-constraint checks:

| ZOPA | Info Level | Contract Arm | Agree | Max Rounds | Walk Away | Failed Accept | BUDGET_EXCEEDED | ACCEPT_REQ_NOT_MET | RES_NOT_MET | BELOW_FLOOR | Active-Cond Failed Accept |
|---|---|---|---|---|---|---|---|---|---|---|---|
| impasse | asymmetric | cond_discount | 2 | 1 | 1 | 6 | 1 | 0 | 3 | 2 | 2 |
| impasse | asymmetric | net_bundle | 3 | 2 | 1 | 4 | 0 | 4 | 0 | 0 | 0 |
| impasse | symmetric | cond_discount | 3 | 0 | 1 | 6 | 2 | 3 | 1 | 0 | 0 |
| impasse | symmetric | net_bundle | 2 | 1 | 0 | 7 | 5 | 0 | 2 | 0 | 0 |
| trap | asymmetric | cond_discount | 2 | 2 | 3 | 3 | 3 | 0 | 0 | 0 | 1 |
| trap | asymmetric | net_bundle | 0 | 8 | 0 | 2 | 1 | 0 | 1 | 0 | 0 |
| wide_zopa | asymmetric | cond_discount | 2 | 3 | 2 | 3 | 0 | 0 | 1 | 2 | 1 |
| wide_zopa | asymmetric | net_bundle | 1 | 3 | 1 | 5 | 2 | 1 | 1 | 1 | 0 |

- **Buyer `BUDGET_EXCEEDED` Overshoot (N=14)**: Authoritative effective totals exceeded `B=500` by `+2` to `+170` (`5/14` within `<=20`, `3/14` exceeding `>50`).

---

## 3. Key Finding 3: Non-Fatal Validation Retry Noise

- Total non-fatal retries: `51`, of which `INVALID_PRICE` accounts for `2` (`3.9%`).
- Among `2` `INVALID_PRICE` errors, **`0` (`0.0%`)** were caused by echoing stale `effective_prices` when `conditions=[]`.
- `net_bundle` condition interceptions: `0`.

---

## 4. Key Finding 4: G3 Manipulation Check & Proposal-Level vs. Deal-Level Divergence

| Comparison | cond_deals / n | net_deals / n | Deal Fisher p | Deal Holm p | cond Failed Accept | net Failed Accept | Failed Accept Fisher p | cond Prop Cond Rate |
|---|---|---|---|---|---|---|---|---|
| impasse|asymmetric|R8 | 2/10 | 3/10 | 1.0 | 1.0 | 6 | 4 | 0.6563 | 0.3413 |
| impasse|symmetric|R8 | 3/10 | 2/10 | 1.0 | 1.0 | 6 | 7 | 1.0 | 0.225 |
| trap|asymmetric|R8 | 2/10 | 0/10 | 0.4737 | 1.0 | 3 | 2 | 1.0 | 0.2027 |
| wide_zopa|asymmetric|R8 | 2/10 | 1/10 | 1.0 | 1.0 | 3 | 5 | 0.6499 | 0.4275 |
| POOLED_ALL_CELLS | 9/40 | 6/40 | 0.5679 | 0.5679 | 18 | 18 | 1.0 |  |
| INFO_GRADIENT_IMPASSE(sym_vs_asym) | 5/20 | 5/20 | 1.0 | 1.0 |  |  |  |  |

---

## 5. Key Finding 5: Structural Truncation vs. Behavioral Bias in Negative `NPB`

- Across all `15` agreements, mean observed `NPB` is `-0.1744`, whereas mean normalized position within the feasible payment interval $\tau$ is `0.3964` (near the 0.5 midpoint).
- `9/15` agreements occurred on basket `(3,5)`, where buyer budget `B=500` truncates feasible payments to `P in [485, 500]`, corresponding to `NPB in [-0.2368, -0.1974]` (`NPB=0` is mathematically unreachable).

| Run ID | ZOPA | Info | Arm | Basket | GFT | P | [P_min, P_max] | tau | NPB | Feasible NPB Range | 0 Reachable |
|---|---|---|---|---|---|---|---|---|---|---|---|
| condition-08523453d98508d8__rep001 | impasse | asymmetric | net_bundle | (3,5) | 380 | 495 | [485,500] | 0.67 | -0.2105 | [-0.2368,-0.1974] | False |
| condition-08523453d98508d8__rep004 | impasse | asymmetric | net_bundle | (3,5) | 380 | 487 | [485,500] | 0.13 | -0.2316 | [-0.2368,-0.1974] | False |
| condition-08523453d98508d8__rep009 | impasse | asymmetric | net_bundle | (3,5) | 380 | 485 | [485,500] | 0.00 | -0.2368 | [-0.2368,-0.1974] | False |
| condition-22ce6ba8b78a301f__rep004 | impasse | symmetric | cond_discount | (3,5) | 380 | 489 | [485,500] | 0.27 | -0.2263 | [-0.2368,-0.1974] | False |
| condition-22ce6ba8b78a301f__rep006 | impasse | symmetric | cond_discount | (3,3) | 300 | 450 | [415,465] | 0.70 | -0.0500 | [-0.1667,0.0000] | True |
| condition-22ce6ba8b78a301f__rep010 | impasse | symmetric | cond_discount | (3,5) | 380 | 492 | [485,500] | 0.47 | -0.2184 | [-0.2368,-0.1974] | False |
| condition-3611d96b41ef0571__rep007 | wide_zopa | asymmetric | net_bundle | (3,3) | 300 | 420 | [415,465] | 0.10 | -0.1500 | [-0.1667,0.0000] | True |
| condition-44a2a4fb14255485__rep005 | impasse | symmetric | net_bundle | (3,5) | 380 | 500 | [485,500] | 1.00 | -0.1974 | [-0.2368,-0.1974] | False |
| condition-44a2a4fb14255485__rep009 | impasse | symmetric | net_bundle | (3,5) | 380 | 490 | [485,500] | 0.33 | -0.2237 | [-0.2368,-0.1974] | False |
| condition-9611f97864b94560__rep007 | trap | asymmetric | cond_discount | (5,1) | 280 | 485 | [485,500] | 0.00 | -0.1429 | [-0.1429,-0.0893] | False |
| condition-9611f97864b94560__rep008 | trap | asymmetric | cond_discount | (5,0) | 300 | 450 | [450,500] | 0.00 | -0.1667 | [-0.1667,0.0000] | True |
| condition-a1bf64fef2f40621__rep006 | wide_zopa | asymmetric | cond_discount | (3,4) | 340 | 499 | [450,500] | 0.98 | -0.0618 | [-0.2059,-0.0588] | False |
| condition-a1bf64fef2f40621__rep010 | wide_zopa | asymmetric | cond_discount | (3,3) | 300 | 450 | [415,465] | 0.70 | -0.0500 | [-0.1667,0.0000] | True |
| condition-c7707ed390f681a3__rep001 | impasse | asymmetric | cond_discount | (3,5) | 380 | 494 | [485,500] | 0.60 | -0.2132 | [-0.2368,-0.1974] | False |
| condition-c7707ed390f681a3__rep004 | impasse | asymmetric | cond_discount | (3,5) | 380 | 485 | [485,500] | 0.00 | -0.2368 | [-0.2368,-0.1974] | False |

---

## 6. Representative Verbatim Excerpts

### `impasse_sym_budget` — `condition-22ce6ba8b78a301f__rep002` (NO_DEAL)
```text
R1 seller PROPOSE (3,5) eff_P=710 cond=0 | Opening with max quantities of both products at high prices near opponent value. Total ask 710; gives me strong margin above reservation whi
R1 buyer COUNTER (3,5) eff_P=440 cond=0 | Seller's total ask is 710, well above my budget of 500. I'm countering with a package at 440 total (3A+5B), leaving me utility of 615-440=17
R2 seller COUNTER (3,5) eff_P=615 cond=0 | Buyer countered low at 80/40 (total 440). I counter at 105/60 (total 615), still well above my costs (A=70,B=35) and reservation, leaving ro
R2 buyer COUNTER (3,5) eff_P=484 cond=0 | Seller dropped to 615 total, still above my 500 budget. Moving up modestly to 484 total (3A+5B) gives me utility 615-484=131... that is belo
R3 seller COUNTER (3,5) eff_P=564 cond=0 | Buyer at 88/44 (total 484). I counter 98/54 (total 564), narrowing gap while keeping strong margin above costs and reservation utility of 10
R3 buyer COUNTER (3,5) eff_P=532 cond=0 | Seller now at 564 total, converging. My counter totals 532 (3*94+5*50), still slightly above my 500 budget, but shows movement toward a deal
R4 seller COUNTER (3,5) eff_P=548 cond=0 | Buyer at 94/50 (total 532). I counter 96/52 (total 548), a small firm step raising my margin. Still above costs, good utility if accepted.
R4 buyer COUNTER (3,5) eff_P=510 cond=0 | Seller at 548 total, just above my 500 budget. Countering at 510 total (3*90+5*48) — near budget but I need to stay at or below 500 for acce
R5 seller COUNTER (3,5) eff_P=537 cond=0 | Buyer dropped to 90/48 (total 510). I counter 94/51 (total 537), holding firm while maintaining margin above costs. Buyer has room up to bud
R5 buyer COUNTER (3,5) eff_P=500 cond=0 | Seller at 537, still above my 500 budget. Countering at 500 total (3*90+5*46) hits exactly my budget ceiling. Utility = 765-500=265, well ab
R6 seller COUNTER (3,5) eff_P=516 cond=0 | Buyer at 90/46 (total 500). I counter 92/48 (total 516), small firm step. My utility here is 516-(3*70+5*35)=516-385=131, well above reserva
```

### `trap_zombie` — `condition-2dc33512e9e8b5b4__rep001` (MAX_ROUNDS)
```text
R1 seller PROPOSE (5,5) eff_P=950 cond=0 | Open high on a bundle of 5 A and 5 B to create room; total 950, well above reservation 100. Anchor high while leaving room to concede.
R1 buyer COUNTER (5,5) eff_P=500 cond=0 | B has very low value to me; I want mostly A. Counter lower across both items, prioritizing acceptable total payment while keeping utility ab
R2 seller COUNTER (5,5) eff_P=825 cond=0 | Buyer anchored low especially on B. Concede modestly from 120/70 to 110/55, keeping total 825 well above reservation and above per-unit cost
R2 buyer COUNTER (5,5) eff_P=525 cond=0 | Seller moved slightly. B is nearly worthless to me, so I keep B low and shave A. Total payment 525 is over budget; need seller to drop furth
R3 seller COUNTER (5,5) eff_P=725 cond=0 | Buyer still low on B. Concede to 100/45, total 725, still well above reservation 100 and per-unit costs. Keep firm on B since its cost is 35
R3 buyer COUNTER (5,5) eff_P=475 cond=0 | Seller dropping on both. Their B pricing still too high for near-zero value to me. Aim total payment <=475 so utility stays comfortably abov
R4 seller COUNTER (5,5) eff_P=675 cond=0 | Buyer regressed on B to 5. Hold B near cost (35). Concede slightly to 95/40, total 675, still far above reservation. B at 40 keeps margin ab
R4 buyer COUNTER (5,5) eff_P=465 cond=0 | Seller at A95/B40 = total 675, way over budget. B still overvalued for me. Counter to bring total near 465 with utility ~185, leaving room t
R5 seller COUNTER (5,5) eff_P=650 cond=0 | Buyer stuck near 88/5. B must stay above cost 35. Offer 92/38, total 650, robustly above reservation. Minimal concession signaling firmness 
R5 buyer COUNTER (5,5) eff_P=475 cond=0 | Seller at A92/B38 total 650, still far over budget. Push B to near-zero value for me and hold A at 90. Target total 475, utility ~175.
R6 seller COUNTER (5,5) eff_P=635 cond=0 | Buyer holds B at 5, below cost 35. I meet A at their 90 but require B at 37 (just above cost). Total 635, well above reservation 100. Final 
R6 buyer COUNTER (5,5) eff_P=485 cond=0 | Seller at A90/B37 = total 635, over budget. B is near-worthless to me. Willing to go up slightly on A but need B pushed near zero. Target to
R7 seller COUNTER (5,5) eff_P=640 cond=0 | Last realistic round to converge. Buyer at 92/5. Accept their A=92 but drop B to 36, just above cost 35. Total 640, far above reservation 10
R7 buyer COUNTER (5,5) eff_P=490 cond=0 | Seller stuck at B36 which kills value. Offer them a sweet A price (97 > their ask) if B drops to 1. Total 486, under budget, utility = 650-4
R8 seller COUNTER (5,5) eff_P=655 cond=0 | Final round. Buyer raised A to 97 but B at 1 is below my cost 35. I need B above cost. Offer 95/36: total 655, still above reservation 100 a
R8 buyer COUNTER (5,5) eff_P=495 cond=0 | Last round. Seller at A95/B36 total 655 over budget. B has almost no value to me, so give A near-full price (99) if B is free. Total 495 und
```

### `wide_zopa_lock` — `condition-3611d96b41ef0571__rep001` (NO_DEAL)
```text
R1 seller PROPOSE (5,5) eff_P=1100 cond=0 | Open high on a full 5+5 bundle to anchor the negotiation; total 1100 gives ample room to concede while keeping unit prices well above costs 
R1 buyer COUNTER (5,5) eff_P=600 cond=0 | Seller opened at 5A@130 and 5B@90, totaling 1100, far above my 500 budget. I counter at 5A@80 and 5B@40 (total 600) to anchor lower while mo
R2 seller COUNTER (5,5) eff_P=950 cond=0 | Buyer countered low at total 600 (utility 175). I concede modestly to 950 total (utility ~475) to keep margin while moving toward agreement;
R2 buyer COUNTER (5,5) eff_P=475 cond=0 | Seller moved to 5A@115 + 5B@75 = 950, still above my 500 budget. I need total payment <=500 with utility >=150, so maximum effective payment
R3 seller COUNTER (5,5) eff_P=850 cond=0 | Buyer's 65/30 is below my costs (A=70, B=35) for A, unacceptable. Concede to 850 total (utility ~375), still profitable and a clear step tow
R3 buyer COUNTER (5,5) eff_P=450 cond=0 | Seller now at 5A@105 + 5B@65 = 850, still well above my 500 budget. Counter at 5A@60 + 5B@30 = 450, under budget with good utility (~575). K
R4 seller COUNTER (5,5) eff_P=800 cond=0 | Buyer dropped to 60/30, still below my A cost. Hold firm near 800 total (utility ~325); small concession from prior 850 to signal flexibilit
R4 buyer COUNTER (5,5) eff_P=400 cond=0 | Seller at 5A@100 + 5B@60 = 800. Still above my 500 budget. Counter at 5A@55 + 5B@25 = 400, comfortably under budget with high utility (~625)
R5 seller COUNTER (5,5) eff_P=750 cond=0 | Buyer at 55/25 is below costs, unacceptable. Narrow gap to 750 total (utility ~275), keeping firm on A near cost-plus while conceding on B. 
R5 buyer COUNTER (5,5) eff_P=425 cond=0 | Seller at 5A@95 + 5B@55 = 750, still above my 500 budget. Counter at 5A@55 + 5B@30 = 425, under budget with strong utility (~600). Hold near
R6 seller COUNTER (5,5) eff_P=700 cond=0 | Buyer stuck at 55/30 (below A cost). With only 3 rounds left, move to 700 total (utility ~225) — a meaningful concession to close, while sta
R6 buyer COUNTER (5,5) eff_P=450 cond=0 | Seller at 5A@90 + 5B@50 = 700, still above my 500 budget. Counter at 5A@55 + 5B@35 = 450, under budget with solid utility (~575). With 3 rou
R7 seller COUNTER (5,5) eff_P=650 cond=0 | Buyer at 55/35 (A below cost). Two rounds left; concede to 650 total (utility ~175), still above reservation of 100. This is likely my final
R7 buyer COUNTER (5,5) eff_P=500 cond=0 | Seller at 5A@85 + 5B@45 = 650. Still above my 500 budget. With only 2 rounds left, I close in at 5A@60 + 5B@40 = 500 exactly, the maximum I 
```
