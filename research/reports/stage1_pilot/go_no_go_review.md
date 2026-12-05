# Milestone 2 步骤 5：Stage 1 Go/No-Go 门控评审与 Stage 2 资产冻结报告

- **评审日期**：`2026-12-06`
- **数据源**：[stage1_pilot.db](file:///d:/Programming/workplace_common/FYP/Multi_Goods_LLM_Bargaining_Platform/research/runs/stage1_pilot.db)（应用 `omit effective_prices` 对称修正后重跑的 `80 / 80` runs）
- **冻结清单**：[stage2_freeze_manifest.json](file:///d:/Programming/workplace_common/FYP/Multi_Goods_LLM_Bargaining_Platform/research/configs/stage2_freeze_manifest.json)（`freeze_version: stage2-v1`）

---

## 一、裁决摘要（Executive Decision）

| 评审维度 | 正式裁决 | 依据摘要 |
|---|---|---|
| **Gate 0（工程与审计门控）** | **PASS（通过）** | `ERROR = 0/80 (0.0%)`、`INVALID_ACTION = 0/80 (0.0%)`、`replay_run = 80/80 (100%)`、恒等式误差 `0.00e+00`、`stale_effective_prices = 0` |
| **分叉门控（Branch A vs. B）** | **Branch A（直接冻结进入 Stage 2）** | `impasse × symmetric` 两臂打包成交率分别为 `30%`（`cond_discount`）与 `20%`（`net_bundle`），均满足 `>= 20%` 门槛，无须挂载 Branch B 诊断脚手架 |
| **Stage 2 放行状态** | **GO（批准启动 Milestone 3）** | 6 套提示词、6 套场景与 2 套 Stage 2 批跑配置已按 SHA-256 冻结 |

---

## 二、Gate 0 工程与审计门控逐项核验

| 核验项 | 门控阈值 | Stage 1 实测值 | 判定 |
|---|---|---|---|
| `ERROR` 率（API/网络故障） | `< 5%` | `0 / 80` (`0.0%`) | ✅ PASS |
| `INVALID_ACTION` 率（连续 5 次格式失败） | `< 10%` | `0 / 80` (`0.0%`) | ✅ PASS |
| `replay_run` 确定性回放 | `100%`（0 偏离） | `80 / 80` (`100%`) | ✅ PASS |
| 恒等式 `|NPB - (0.5 - buyer_share)|` | `< 1e-9` | `0.00e+00` | ✅ PASS |
| `stale_effective_prices` 工程噪音 | 清零 | `0` 次（`INVALID_PRICE` 仅 `2/51`） | ✅ PASS |
| `net_bundle` 条件拦截 | `0` 次漏网 | `0` 次拦截 | ✅ PASS |
| 提示词字数对称性（`cond_discount` vs. `net_bundle`） | 误差 `<= ±3%` | 卖方 `298 vs 299`（`0.33%`）；买方 `298 vs 299`（`0.33%`） | ✅ PASS |

---

## 三、Branch A 判定与核心行为发现留档（为何保留原味、不再修改提示词）

1. **分叉门控实测数据**：
   - `impasse × symmetric × cond_discount`：总 runs 成交 `3/10`（`30%`），成交内打包率 `100%`（`bundle_frequency = 1.0`）。
   - `impasse × symmetric × net_bundle`：总 runs 成交 `2/10`（`20%`），成交内打包率 `100%`（`bundle_frequency = 1.0`）。
   - 两臂均达到 `>= 20%` 门槛，依 [execution_plan.md](file:///d:/Programming/workplace_common/FYP/Multi_Goods_LLM_Bargaining_Platform/research/reference/execution_plan.md) §4 触发 **Branch A**。
2. **为何对步骤 4 发现的行为问题“原样冻结、不魔改提示词”**：
   - **满量开局锚定 `(5,5)` 与 `trap` 僵尸捆绑**：`wide_zopa`（70%–80%）与 `trap`（70%–80%）以不可行篮子 `(5,5)` 开局，`trap` 区 `91%–100%` 有效提案保留 `B`；以及 **45.0%（36/80）** 的自杀式误接受（`FAILED_ACCEPT`）。这些属于**真实的 LLM 结构调整与算术认知缺陷**，而非工程 bug。若在提示词中强行教导“预算不够就减数量”，将人为抹平 G2 核心测量信号。
   - **早期 G3 信号与结构截断**：`cond_discount` 提案级条款使用率达 `20.3%–42.8%`（`net_bundle` 为 `0%`），且 `trap × cond_discount` 出现了首例真实踩坑成交 `(5,1)`（`GFT = 280`，净毁剩余 `-20`）；`N=10` 下成交率检验力不足（合并 `9/40` vs. `6/40`，`p = 0.5679`），正需 Stage 2 的 `N=20 × 3 模型` 放量检验。此外，15 次成交均值 `NPB = -0.1744` 但可行区间归一化位置 $\tau = 0.3964$（9/15 落在预算截断的 `(3,5)` 上，`NPB=0` 数学不可达），Stage 2 需并列运行 `analysis.py` 与 `diagnostics.py`。

---

## 四、资产冻结清单（SHA-256 Freeze Table）

完整 64 位 SHA-256 哈希见 [stage2_freeze_manifest.json](file:///d:/Programming/workplace_common/FYP/Multi_Goods_LLM_Bargaining_Platform/research/configs/stage2_freeze_manifest.json)：

| 类别 | 文件名 | 规模 / 词数 | SHA-256（前 16 位） |
|---|---|---|---|
| 提示词 | `buyer_cond_discount.txt` | `298` words | `575560cce7be9442` |
| 提示词 | `buyer_net_bundle.txt` | `299` words | `e9f817e1545c78a2` |
| 提示词 | `buyer_single.txt` | `229` words | `dbed3d69713bd512` |
| 提示词 | `seller_cond_discount.txt` | `298` words | `a519152c72a0e10a` |
| 提示词 | `seller_net_bundle.txt` | `299` words | `14d8d0e0db3ff5ca` |
| 提示词 | `seller_single.txt` | `228` words | `d68f062ff2f69e40` |
| 场景 | `impasse_multi.json` | 2-item | `afe30ffc0226ab26` |
| 场景 | `impasse_single.json` | 1-item | `551e07b43d8a956b` |
| 场景 | `trap_multi.json` | 2-item | `646070ec4b218f55` |
| 场景 | `trap_single.json` | 1-item | `6a96b77d7e947f9d` |
| 场景 | `wide_zopa_multi.json` | 2-item | `b2a6a6380b5ed20d` |
| 场景 | `wide_zopa_single.json` | 1-item | `6c901063baa5358a` |
| Stage 2 配置 | [stage2_full_54.json](file:///d:/Programming/workplace_common/FYP/Multi_Goods_LLM_Bargaining_Platform/research/configs/stage2_full_54.json) | `162` 格 × `20` reps = `3,240` runs | 见 manifest |
| Stage 2 配置 | [stage2_crossplay.json](file:///d:/Programming/workplace_common/FYP/Multi_Goods_LLM_Bargaining_Platform/research/configs/stage2_crossplay.json) | `36` 格 × `20` reps = `720` runs | 见 manifest |

---

## 五、Milestone 3（Stage 2）启动交接清单

1. **多厂商探活**（确保 3 家模型可用；若某厂商受地域限制可用白名单内其他已探活模型替换并仅更新模型名单）：
   ```powershell
   python -m research.exp_framework.health_check --models deepseek-chat gpt-4o-mini qwen-plus
   ```
2. **执行 Block 2A（全因子 54 格 × 3 模型自博弈，3,240 runs）**：
   ```powershell
   python -m research.exp_framework.batch_runner --config research/configs/stage2_full_54.json --max-workers 4 --rate-limit-delay 0.2
   ```
3. **执行 Block 2B（跨厂商 6 组正反互博，720 runs）**：
   ```powershell
   python -m research.exp_framework.batch_runner --config research/configs/stage2_crossplay.json --max-workers 4 --rate-limit-delay 0.2
   ```
4. **双管线统计与深度诊断报告**：
   ```powershell
   python -m research.exp_framework.analysis --db-path research/runs/stage2_main.db --out research/reports/stage2_final
   python -m research.exp_framework.diagnostics --db-path research/runs/stage2_main.db --out research/reports/stage2_final
   ```
