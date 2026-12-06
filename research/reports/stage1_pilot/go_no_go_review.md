# Milestone 2 Step 5: Stage 1 Go/No-Go Gate Review & Stage 2 Asset Freeze Report

- **Review Date**: `2026-12-06`
- **Data Source**: [stage1_pilot.db](file:///d:/Programming/workplace_common/FYP/Multi_Goods_LLM_Bargaining_Platform/research/runs/stage1_pilot.db) (`80 / 80` runs re-executed after applying the symmetric `omit effective_prices` prompt fix)
- **Freeze Manifest**: [stage2_freeze_manifest.json](file:///d:/Programming/workplace_common/FYP/Multi_Goods_LLM_Bargaining_Platform/research/configs/stage2_freeze_manifest.json) (`freeze_version: stage2-v5`)
- **Stage 2 Target Models**: `claude-haiku-5-5`, `deepseek-chat`, `kimi-k2.6`
- **Frozen Shared Hyperparameters**: `temperature = 0.7`, `max_tokens = 1024`, `enable_thinking = false`

---

## 1. Executive Decision

| Review Dimension | Official Ruling | Rationale Summary |
|---|---|---|
| **Gate 0 (Engineering & Audit Gate)** | **PASS** | `ERROR = 0/80 (0.0%)`, `INVALID_ACTION = 0/80 (0.0%)`, `replay_run = 80/80 (100%)`, identity error `0.00e+00`, `stale_effective_prices = 0` |
| **Branch Gate (Branch A vs. B)** | **Branch A (Freeze Templates & Proceed to Stage 2)** | Bundle deal rates in `impasse × symmetric` are `30%` (`cond_discount`) and `20%` (`net_bundle`), both meeting the `>= 20%` threshold; no Branch B diagnostic scaffold required |
| **Stage 2 Release Status** | **GO (Approved to Launch Milestone 3)** | All 6 prompt templates, 6 scenario files, 2 Stage 2 batch configs, target model roster, and shared generation hyperparameters are SHA-256 frozen (`stage2-v5`) |

---

## 2. Gate 0 Engineering & Audit Verification

| Check Item | Gate Threshold | Stage 1 Observed | Ruling |
|---|---|---|---|
| `ERROR` rate (API/network failures) | `< 5%` | `0 / 80` (`0.0%`) | ✅ PASS |
| `INVALID_ACTION` rate (5 consecutive schema/format failures) | `< 10%` | `0 / 80` (`0.0%`) | ✅ PASS |
| Deterministic `replay_run` verification | `100%` (0 divergences) | `80 / 80` (`100%`) | ✅ PASS |
| Identity `|NPB - (0.5 - buyer_share)|` | `< 1e-9` | `0.00e+00` | ✅ PASS |
| `stale_effective_prices` engineering noise | Eliminated | `0` occurrences (`INVALID_PRICE` only `2/51`) | ✅ PASS |
| `net_bundle` condition interceptions | `0` leaks | `0` interceptions | ✅ PASS |
| Prompt word-count symmetry (`cond_discount` vs. `net_bundle`) | Diff `<= ±3%` | Seller `298 vs 299` (`0.33%`); Buyer `298 vs 299` (`0.33%`) | ✅ PASS |

---

## 3. Branch A Ruling & Archived Behavioral Findings (Why Prompts Are Frozen As-Is)

1. **Branch Gate Measurements**:
   - `impasse × symmetric × cond_discount`: `3/10` (`30%`) total runs reached a bundle agreement (`100%` of agreements were bundles, `bundle_frequency = 1.0`).
   - `impasse × symmetric × net_bundle`: `2/10` (`20%`) total runs reached a bundle agreement (`100%` of agreements were bundles, `bundle_frequency = 1.0`).
   - Both arms meet the `>= 20%` threshold, triggering **Branch A** under [execution_plan.md](file:///d:/Programming/workplace_common/FYP/Multi_Goods_LLM_Bargaining_Platform/research/reference/execution_plan.md) §4.
2. **Why Step 4 Behavioral Findings Are Frozen As-Is Without Further Prompt Engineering**:
   - **Max-quantity opening anchor `(5,5)` & `trap` zombie bundling**: Sellers open with infeasible `(5,5)` in `wide_zopa` (`70%–80%`) and `trap` (`70%–80%`), `91%–100%` of valid proposals in `trap` retain item `B`, and **45.0% (`36/80`)** of runs terminate via suicidal failed `ACCEPT` (`FAILED_ACCEPT`). These reflect **genuine LLM structural-adjustment and arithmetic/cognitive limitations**, not engineering bugs. Explicitly instructing the model in prompts to "reduce quantities when budget is tight" would artificially contaminate the natural measurement of G2 structural-layer capability.
   - **Early G3 signals & structural truncation**: Proposal-level conditional clause usage in `cond_discount` reaches `20.3%–42.8%` (vs. `0%` in `net_bundle`), and `trap × cond_discount` produced the first actual trap-entry agreement `(5,1)` (`GFT = 280`, destroying `20` units of surplus). At `N=10`, deal-rate comparisons are underpowered (pooled `9/40` vs. `6/40`, `p = 0.5679`), motivating Stage 2's full `N=20 × 3 models` scale-up. Moreover, across all 15 agreements, mean `NPB = -0.1744` while mean normalized position within the feasible payment interval is $\tau = 0.3964$ (`9/15` agreements occur on budget-truncated `(3,5)` where `NPB=0` is mathematically unreachable); Stage 2 will run both `analysis.py` and `diagnostics.py` in parallel to report `NPB` alongside $\tau$.

---

## 4. Asset Freeze Inventory (SHA-256 Freeze Table)

Full 64-character SHA-256 hashes are recorded in [stage2_freeze_manifest.json](file:///d:/Programming/workplace_common/FYP/Multi_Goods_LLM_Bargaining_Platform/research/configs/stage2_freeze_manifest.json):

| Category | Filename | Size / Word Count | SHA-256 (first 16 hex) |
|---|---|---|---|
| Prompt | `buyer_cond_discount.txt` | `298` words | `575560cce7be9442` |
| Prompt | `buyer_net_bundle.txt` | `299` words | `e9f817e1545c78a2` |
| Prompt | `buyer_single.txt` | `229` words | `dbed3d69713bd512` |
| Prompt | `seller_cond_discount.txt` | `298` words | `a519152c72a0e10a` |
| Prompt | `seller_net_bundle.txt` | `299` words | `14d8d0e0db3ff5ca` |
| Prompt | `seller_single.txt` | `228` words | `d68f062ff2f69e40` |
| Scenario | `impasse_multi.json` | 2-item | `afe30ffc0226ab26` |
| Scenario | `impasse_single.json` | 1-item | `551e07b43d8a956b` |
| Scenario | `trap_multi.json` | 2-item | `646070ec4b218f55` |
| Scenario | `trap_single.json` | 1-item | `6a96b77d7e947f9d` |
| Scenario | `wide_zopa_multi.json` | 2-item | `b2a6a6380b5ed20d` |
| Scenario | `wide_zopa_single.json` | 1-item | `6c901063baa5358a` |
| Stage 2 Config | [stage2_full_54.json](file:///d:/Programming/workplace_common/FYP/Multi_Goods_LLM_Bargaining_Platform/research/configs/stage2_full_54.json) | `162` cells × `20` reps = `3,240` runs (`stage2_main_v2.db`) | `5d6130b27486419c` |
| Stage 2 Config | [stage2_crossplay.json](file:///d:/Programming/workplace_common/FYP/Multi_Goods_LLM_Bargaining_Platform/research/configs/stage2_crossplay.json) | `36` cells × `20` reps = `720` runs (`stage2_crossplay_v2.db`) | `dbf97633312fa789` |
| Hyperparameters | `frozen_generation_params` | `temperature=0.7`, `max_tokens=1024`, `enable_thinking=false` | Locked in manifest |

---

## 5. Milestone 3 (Stage 2) Launch Handoff Checklist

1. **Multi-Provider Health Check** (probe all 3 target models with matching frozen hyperparameters):
   ```powershell
   python -m research.exp_framework.health_check --models claude-haiku-5-5 deepseek-chat kimi-k2.6 --temperature 0.7 --max-tokens 1024 --disable-thinking --out research/reports/stage2_preflight
   ```
2. **Execute Block 2A (Full 54-cell × 3-model self-play matrix, 3,240 runs -> `research/runs/stage2_main_v2.db`)**:
   ```powershell
   python -m research.exp_framework.batch_runner --config research/configs/stage2_full_54.json --max-workers 4 --rate-limit-delay 0.2 --max-consecutive-errors 5
   ```
   *(Optional staged wave: add `--max-reps 10` and/or `--models <alias>` for Wave 1 interim checks before scaling to `20`.)*
3. **Execute Block 2B (Cross-provider 6 directed pairs, 720 runs -> `research/runs/stage2_crossplay_v2.db`)**:
   ```powershell
   python -m research.exp_framework.batch_runner --config research/configs/stage2_crossplay.json --max-workers 4 --rate-limit-delay 0.2 --max-consecutive-errors 5
   ```
4. **Statistical, Hypothesis & Deep Diagnostic Reporting**:
   ```powershell
   python -m research.exp_framework.analysis --db-path research/runs/stage2_main_v2.db --out research/reports/stage2_final
   python -m research.exp_framework.diagnostics --db-path research/runs/stage2_main_v2.db --out research/reports/stage2_final
   python -m research.exp_framework.stage2_hypothesis_report --db-path research/runs/stage2_main_v2.db --out research/reports/stage2_final
   ```
