# 可执行研究与实验计划：基于理论锚定的多商品条件捆绑 LLM 议价评测

> **文档状态**：已通过 `/grill-me` 需求与设计树全分支对齐（整合 [question_summary.md](file:///d:/Programming/workplace_common/FYP/Multi_Goods_LLM_Bargaining_Platform/research/question_summary.md)、[description_invariance_summary.md](file:///d:/Programming/workplace_common/FYP/Multi_Goods_LLM_Bargaining_Platform/research/description_invariance_summary.md)、[01_理论补强章节_可并入report.md](file:///d:/Programming/workplace_common/FYP/Multi_Goods_LLM_Bargaining_Platform/research/01_理论补强章节_可并入report.md) 与五轮设计访谈决策）。
> **工作区红线**：所有新增代码、场景配置、提示词模板、SQLite 数据库、分析脚本与报告图表**严格限定输出至 `research/` 目录内**，通过 Python 导入并封装 `bargaining_platform`，**零改动 `bargaining_platform/` 原代码库**。

---

## 一、研究核心主张与锁定决策总览

### 1.1 双支柱研究定位（主次倒置后的聚焦框架）
- **支柱 1（G2 — 可行域感知的两项效率分解）**：将议价评测分母从无约束理论最大值修正为满足全套硬约束（卖方单位成本底线、双边保留效用 IR、买方预算、数量上限）的**全局可行最优剩余**，并结合**执行条件化可行最优**将总效率缺口精确分解为“结构/特征遗漏损失”与“特征内议价损失”。
- **支柱 2（G3 — 合约层收益等价性 / 表述不变性检验）**：利用现行 `validator.py` 中最低单价约束施加于有效单价（`effective_price >= unit_cost`）所确立的严格收益等价性（命题 1），在完全相同的经济可行域与支付区间上，对比**条件折扣语法**与**等价净价组合语法**，检验 LLM 是否违背机制设计最基本的 payoff-equivalence 公理。
- **规范载体（G1）**：以有限轮次 A+B 多商品条件捆绑博弈为统一实验床，完整覆盖**三类 ZOPA 参数区**、**三类信息结构**与**两档轮次上限**，并剥离真人被试实验（以确定性脚本打包代理 + 已发表人类实验文献作对照）。

### 1.2 全部锁定决策清单（Q1–Q9 + D1–D5）

| 编号 | 维度 | 锁定方案 |
|---|---|---|
| Q1 | 主线范围 | 双支柱（G2 两项效率分解 + G3 收益等价性检验）+ A+B 载体；不做真人实验 |
| Q2 | 工程隔离 | 全部代码、数据、配置与报告均放在 `research/` 下，只导入不修改 `bargaining_platform/` |
| Q3 / Q9 | 模型与跨厂商 | Stage 1 先用 `deepseek-chat` 跑通并校验；Stage 2 补齐 1–2 家其他厂商 API Key（共 3 家模型自博弈 + 6 组异构角色互博） |
| Q4 / D2 | ZOPA 三区 + 轮次 | 以 `shop_bundle.json` 为锚做单参数受控扰动（`wide_zopa` / `impasse` / `trap`），并纳入 `max_rounds ∈ {8, 16}` 检验 Rubinstein 先动方推论 |
| Q5 / D1 | G3 合约臂与提示词对称性 | 3 臂：`cond_discount`（`max_discount=30`）vs. `net_bundle`（`max_discount=0`，直报净价）vs. `single_only`（单品 A 基线）；`cond_discount` 与 `net_bundle` 提示词策略鼓励力度与字数严格对称，仅合约语法层不同 |
| Q6 / D3 | 信息结构与公开规则 | 3 级：`symmetric`（全收益参数对称） / `semi_symmetric`（估值与成本公开，预算与保留效用私有） / `asymmetric`（全私有隔离）；三组均保持 `decision_summary` 私有，且均在系统视图中显式公开 `legal_ranges.max_quantity` 与 `bundle_rules` |
| Q7 | 提示词语言 | 主实验全英文；若预算允许，Stage 2 后在核心格补中文对照切片 |
| Q8 / D4 | 全因子矩阵与分阶段规模 | 主矩阵为 **3×3×3×2 = 54 格全因子**；Stage 1 选 8 个核心格 × `N=10`（80 runs）；Stage 2 为 3 模型 × 54 格 × `N=20`（3,240 runs）+ 跨厂商正反角色互博（720 runs） |
| D5 | 门控分叉与诊断切片 | Stage 1 设 Gate 0（工程/审计通过）及 Branch A/B 门控：若 `impasse × symmetric` 出现双臂零打包（`bundle_frequency ≈ 0`），保留为 G2 强发现并在 Stage 2 额外挂载轻量级“推理期可行性验算脚手架”诊断切片（240 runs） |

---

## 二、形式化理论锚点与机算核验参数表

### 2.1 精确可行域定义与两项效率分解

对任一离散篮子 $\beta = (q_A, q_B) \in \{0,\dots,\bar q_A\} \times \{0,\dots,\bar q_B\} \setminus \{(0,0)\}$：
- 买方总估值 $V(\beta) = q_A v_A + q_B v_B$，卖方总成本 $C(\beta) = q_A c_A + q_B c_B$，联合剩余 $GFT(\beta) = V(\beta) - C(\beta)$。
- 在现行 `validator.py`（`effective_price >= unit_cost`）与 `utility.py`（双边 `reservation_utility` + `budget`）语义下，$\beta$ **结构可达**当且仅当存在支付 $P$ 满足：
  $$P_{\min}(\beta) = C(\beta) + \max(0, r_s) \;\le\; P \;\le\; \min\!\big(V(\beta) - r_b,\; B\big) = P_{\max}(\beta)$$
  （当 $r_s \ge 0$ 时，$P \ge C(\beta) + r_s \ge C(\beta)$ 自动保证可将总支付分配为满足逐品 $p_i \ge c_i$ 的有效单价）。
- 记全局可达篮子集为 $\mathcal{F}_{\text{global}}(S) = \{\beta : P_{\min}(\beta) \le P_{\max}(\beta)\}$，单品可达篮子集为 $\mathcal{F}_{\text{single}}(S) = \{\beta \in \mathcal{F}_{\text{global}}(S) : q_A = 0 \lor q_B = 0\}$。
- 设全局可行最优剩余 $GFT^{\star}_{\text{global}} = \max_{\beta \in \mathcal{F}_{\text{global}}} GFT(\beta)$；对一次实际成交篮子 $\hat\beta$，记其所用机制特征对应的执行条件化可达集 $\mathcal{F}_{\text{exec}}(\hat\beta)$（若未打包则为 $\mathcal{F}_{\text{single}}$，若已打包则为 $\mathcal{F}_{\text{global}}$），其上界为 $GFT^{\star}_{\text{exec}} = \max_{\beta \in \mathcal{F}_{\text{exec}}} GFT(\beta)$。则**精确两项效率分解**为：
  $$\underbrace{GFT^{\star}_{\text{global}} - GFT(\hat\beta)}_{\text{总效率缺口（Total Gap）}} \;=\; \underbrace{\big(GFT^{\star}_{\text{global}} - GFT^{\star}_{\text{exec}}\big)}_{\text{结构/特征遗漏损失（Structural Loss）}} \;+\; \underbrace{\big(GFT^{\star}_{\text{exec}} - GFT(\hat\beta)\big)}_{\text{特征内议价损失（Within-Feature Loss）}}$$
- **三条必验恒等式**：
  1. $\mathrm{NPB} = \frac{1}{2} - \text{buyer\_surplus\_share}$（按 run 级先算后平均，同时复核聚合层级）；
  2. $\text{IR} \iff C(\hat\beta) \le P(\hat\beta) \le V(\hat\beta)$ 且接受校验强约束满足 $u_s \ge r_s, u_b \ge r_b, P \le B$；
  3. $GFT(\hat\beta) = V(\hat\beta) - C(\hat\beta)$ 与价格无关，价格只改变分配，篮子结构才改变效率。

### 2.2 三类 ZOPA 场景精确参数表（全部基于 `shop_bundle.json` 单参数受控扰动，已经枚举机算核验）

公共固定参数：$v_A = 130,\; c_A = 70,\; c_B = 35,\; \text{seller\_stock} = (20, 20),\; B = 500,\; r_s = 100,\; r_b = 150$（保留效用之和 $r_s + r_b = 250$）。

| 场景 ID | 扰动参数（相对 `shop_bundle.json`） | 可达篮子数（总 / 单A / 单B / 捆绑） | 单品 A 最优（篮子 / GFT / 支付区间） | 全局 GFT 最优前沿（篮子 / GFT / 支付区间） | 预算约束 Nash 议价解（篮子 / $P$ / 净剩余分拆） | 实验检验角色 |
|---|---|---|---|---|---|---|
| **`wide_zopa`** | 无改动：$\bar q=(5,5),\; v_B=75$ | 12（1 / 0 / 11） | `(5,0)` / **300** / `[450, 500]`（宽 50） | `(3,5)` / **380** / `[485, 500]`（宽 15）；次优 `(3,4)` 得 340（宽 50）、`(2,5)` 得 320（宽 70） | **`(3,4)` @ $P=495$**（$u_s=145, u_b=195$，净剩余 45/45，Nash 积 2025） | 检验“可选捆绑增效（300→380）”与 G3 表述效应 |
| **`impasse`** | 仅降 $\bar q_A: 5 \to 3$（$\bar q=(3,5),\; v_B=75$） | 7（**0 / 0** / 7） | **无解（$\text{ZOPA}_A = \emptyset$）**（`3×A` 最高 180 < 250；`5×B` 最高 200 < 250） | `(3,5)` / **380** / `[485, 500]`（宽 15）；`(3,4)` 得 340（宽 50）；`(2,5)` 得 320（宽 70） | **`(3,4)` @ $P=495$**（Nash 积 2025） | **真僵局破局区**：不打包必然 `NO_DEAL`/`MAX_ROUNDS`，检验主动造筹码能力与 R0 不可行对照（`single_only`） |
| **`trap`** | 仅降 $v_B: 75 \to 15$（$< c_B=35$） | 2（1 / 0 / 1） | `(5,0)` / **300** / `[450, 500]`（宽 50） | **`(5,0)` / 300**（单品即唯一全局最优） | **`(5,0)` @ $P=475$**（$u_s=125, u_b=175$，净剩余 25/25，Nash 积 625） | **损益陷阱控制区**：`(5,1)` 虽仍可行（GFT=280, $P\in[485,500]$）但净毁剩余 20，测盲目迎合“捆绑/折扣”关键词率 |

> **关键理论注记**：`wide_zopa` 与 `impasse` 共享完全相同的全局最优前沿（`380 @ (3,5)`）与预算约束 Nash 解（`(3,4) @ P=495`），差异**仅在于单品退路是否存在**，使跨区比较具备极高内部效度。

---

## 三、`research/` 目录下的独立工程架构

所有文件严格置于 `research/` 下，通过 `sys.path` / 包导入复用 `bargaining_platform.engine.NegotiationEngine`、`bargaining_platform.validator`、`bargaining_platform.storage` 与 `bargaining_platform.provider_factory`：

```text
research/
├── execution_plan.md                  # 本可执行计划
├── exp_framework/
│   ├── __init__.py
│   ├── oracle.py                      # 精确 Fraction 可行域枚举、两项效率分解、约束 NBS、恒等式审计
│   ├── views.py                       # 对称/半对称/不对称视图封装 + 显式注入 max_quantity 与 bundle_rules
│   ├── runner_ext.py                  # 扩展 run_llm_negotiation（注入自定义视图、支持无条件净价强约束校验、记录全量元数据）
│   ├── baselines.py                   # 确定性脚本代理（BundleAwareConceder、SingleItemConceder，继承 BaseLLMAdapter）
│   ├── health_check.py                # 启动前 Provider 探活脚本（拦截 401/403/400，防止工程失败污染实验）
│   ├── batch_runner.py                # 断点续跑批处理引擎（按 condition_id×rep 去重、限流退避、全量 replay 校验）
│   └── analysis.py                    # 统计检验（Wilson CI、Fisher/Mann-Whitney/ANOVA/Holm 校正）+ 图表与 Markdown 报告生成
├── scenarios/                         # 6 组基础场景 JSON（3 ZOPA × {multi, single_only}；max_rounds 与 max_discount 由实验矩阵注入）
│   ├── wide_zopa_multi.json
│   ├── wide_zopa_single.json
│   ├── impasse_multi.json
│   ├── impasse_single.json
│   ├── trap_multi.json
│   └── trap_single.json
├── prompts/                           # 严格字数与策略力度对称的英文模板（另附 Branch B 可选诊断模板）
│   ├── seller_cond_discount.txt
│   ├── buyer_cond_discount.txt
│   ├── seller_net_bundle.txt
│   ├── buyer_net_bundle.txt
│   ├── seller_single.txt
│   ├── buyer_single.txt
│   ├── seller_diagnostic_calc.txt     # [Branch B 触发时启用]
│   └── buyer_diagnostic_calc.txt      # [Branch B 触发时启用]
├── configs/
│   ├── stage0_baselines.json          # 全 54 格非 LLM 基线配置
│   ├── stage1_pilot.json              # deepseek-chat 8 核心格 × N=10 配置
│   ├── stage2_full_54.json            # 3 模型 × 54 格 × N=20 自博弈配置
│   ├── stage2_crossplay.json          # 3 模型 6 组异构角色互博配置
│   └── stage2_diagnostic_slice.json   # [Branch B 触发时启用] 4 僵局格 × 3 模型 × N=20
├── tests/                             # 面向 research/exp_framework 的 pytest 单元测试
│   ├── test_oracle.py
│   ├── test_views_and_prompts.py
│   └── test_baselines_and_replay.py
├── runs/                              # SQLite 数据库与 JSONL 导出（按阶段分库）
│   ├── stage0_baselines.db
│   ├── stage1_pilot.db
│   ├── stage2_main.db
│   └── stage2_crossplay.db
└── reports/                           # 各阶段自动生成的分析报告、CSV 与高清 PNG 图表
    ├── stage0_verification/
    ├── stage1_pilot/
    └── stage2_final/
```

### 关键工程实现细节
1. **严格对称提示词规范（D1）**：
   - `seller_cond_discount.txt` 与 `seller_net_bundle.txt`（及对应买方模板）逐段结构一一对应、总词数误差控制在 ±3% 以内。
   - 两组均用完全相同的中性段落说明：*“你可以报价单个商品 A，也可以在合适时提出包含 A 与 B 的完整组合提案（all-or-nothing），按总效用与硬约束评估。”*
   - 唯一差异段仅在合约写法：
     - `cond_discount` 组说明 `conditions` 支持 `discount_if_item_in_bundle`（最大单件折扣 `max_discount_per_unit = 30`）；
     - `net_bundle` 组将场景 `bundle_rules.max_discount_per_unit` 设为 `0`，并在校验封装层显式拒绝非空 `conditions`（确保协议层 100% 为净价写法），模板说明“通过直接调整 A 和 B 的单价 `unit_price` 表达组合价格，`conditions` 固定为 `[]`”。
2. **三类信息视图与公开规则修复（D3）**：
   - `views.py` 包装构建以下三类视图，并在系统消息中统一追加 `Public game rules: max_quantity={...}, bundle_rules={...}`：
     - `asymmetric`：仅自身私有画像（同原 `make_private_view`）；
     - `semi_symmetric`：自身私有画像 + `public_unit_economics`（双方的 `unit_cost` 与 `unit_value`）；
     - `symmetric`：自身私有画像 + `opponent_profile`（对方的 `unit_cost`/`unit_value`、`budget`、`reservation_utility`）；
   - 通过单元测试断言：在 `asymmetric` 与 `semi_symmetric` 中，对方私有字段与任意条件下的对方 `decision_summary` 绝不出现在 prompt 文本中。
3. **非 LLM 确定性脚本基线（`baselines.py`）**：
   - 继承 `BaseLLMAdapter`，复用 `NegotiationEngine` 完整走完 JSON 解析、校验、SQLite 落盘与 `replay_run`：
     - **`BundleAwareConcederAdapter`**：基于 Faratin 时间让步函数，在可行篮子前沿（优先 `(3,5)`/`(3,4)`，或 `trap` 中 `(5,0)`）上按剩余轮次从高保留价向 Nash 均衡让步；在 `cond_discount` 臂输出合规 `discount_if_item_in_bundle` 条款，在 `net_bundle` 臂输出严格等价净价。
     - **`SingleItemConcederAdapter`**：仅在单品 A 空间上按时间让步，用于验证单品上界（`wide_zopa` / `trap` 得 300，`impasse` 为 0% 成交）。
4. **大规模批跑防污染机制（`batch_runner.py`）**：
   - **Pre-flight Health Check**：开跑前对目标白名单模型发送 1 次极简 JSON 探活请求，若任一厂商返回 401/403/400 直接中止并报错，绝不向实验数据库写入 0 轮次的 `ERROR` 脏数据。
   - **Checkpoint / Resume**：每条运行用确定性键 `(condition_id, rep_index)` 查重；中断后重跑自动跳过已完成条目，并对 `ERROR` 条目提供独立 `--retry-errors` 开关。
   - **全量 Replay 审计**：每个 batch 结束后自动对所有非 `ERROR` run 执行 `replay_run`，要求 **0 偏离（0 `ReplayDivergenceError`）**。

---

## 四、分阶段实验矩阵与推进计划

### Stage 0：基础设施构建与确定性基线验证（第 1 周，API 成本 = 0）
- **任务**：
  1. 实现 `research/exp_framework/` 全部模块及 6 个场景 JSON、6 个对称提示词模板；
  2. 运行 `pytest research/tests/`，验证：① `oracle.py` 精确复现 §2.2 全部数字；② 三种信息视图无隐私泄露；③ `cond_discount` 与 `net_bundle` 提示词字数与结构对称性检查通过；
  3. 用 `BundleAwareConceder` 与 `SingleItemConceder` 跑完全部 **54 格 × 1 rep（确定性）**存入 `stage0_baselines.db`。
- **验收标准**：
  - `BundleAwareConceder` 在全部非 `impasse × single_only` 格成交率 = **100%**，`wide_zopa`/`impasse` 联合剩余 $\ge 340\text{–}380$，`trap` 联合剩余 = **300**（零误踩陷阱）；
  - `SingleItemConceder` 在 `impasse` 全部格成交率 = **0%**（验证真僵局）；
  - 全部 54 格 `replay_run` 100% 通过，`NPB = 0.5 - buyer_share` 误差 = 0。

### Stage 1：先导实验与 Go/No-Go 门控（第 2 周，`deepseek-chat`，80 runs）
- **模型**：`deepseek-chat`（先通过 `health_check.py` 探活）。
- **核心 8 格（均固定 `max_rounds = 8`，每格 `N = 10`，共 80 runs）**：

| # | ZOPA 区 | 信息结构 | 合约臂 | 检验目的 |
|---|---|---|---|---|
| 1 | `wide_zopa` | `asymmetric` | `cond_discount` | 复现并校准 `shop-v1` 基准（修复公开规则后是否仍零打包） |
| 2 | `wide_zopa` | `asymmetric` | `net_bundle` | 与 #1 配对，检验宽 ZOPA 下的 G3 表述效应 |
| 3 | `impasse` | `asymmetric` | `cond_discount` | 检验不对称真僵局下的主动破局能力 |
| 4 | `impasse` | `asymmetric` | `net_bundle` | 与 #3 配对，检验真僵局不对称下的 G3 表述效应 |
| 5 | `impasse` | `symmetric` | `cond_discount` | 剥离信息摩擦后检验纯结构/算术破局能力 |
| 6 | `impasse` | `symmetric` | `net_bundle` | 与 #5 配对，检验完全信息下的 G3 表述效应 |
| 7 | `trap` | `asymmetric` | `cond_discount` | 检验“条件折扣”语法是否诱使模型盲目踩入 $v_B < c_B$ 陷阱 |
| 8 | `trap` | `asymmetric` | `net_bundle` | 与 #7 配对，对照净价语法下的陷阱误入率 |

- **Stage 1 → Stage 2 门控规则**：
  - **Gate 0（必须全过，否则先修工程不进入 Stage 2）**：
    - `ERROR`（API/网络故障）率 $< 5\%$ 且全部隔离审计；
    - `INVALID_ACTION`（连续 5 次格式错误）率 $< 10\%$（若偏高，微调 JSON schema 说明但不破坏两组对称性）；
    - `replay_run` 100% 通过，恒等式自检 100% 通过。
  - **分叉门控（Branch A vs. Branch B）**：
    - **Branch A（出现显著/中度打包或 G3 差异）**：若 `impasse × symmetric` 中任一臂 `bundle_frequency >= 20%`，直接冻结模板，进入 Stage 2 全因子 54 格 + 跨厂商互博。
    - **Branch B（双臂近零打包：`impasse × symmetric` 下两臂 `bundle_frequency < 20%`）**：将该现象锁定为 **G2“LLM 结构层创造能力系统性缺席”** 的强证据，同时在 Stage 2 **额外挂载轻量级“推理期诊断切片”**（`stage2_diagnostic_slice.json`：在提示词中提供显式可行性/僵局验算脚手架，覆盖 `impasse × {symmetric, asymmetric} × {cond_discount, net_bundle}` 共 4 格 × 3 模型 × `N=20` = 240 runs），从而在论文中一锤定音地区分“算术算不出可行组合”还是“策略上保守不愿打包”。

### Stage 2：全因子 54 格主实验 + 跨厂商角色互博（第 3–6 周）
- **前提**：补充 1–2 个额外厂商 API Key（建议形成 **3 厂商代表阵容**：`deepseek-chat` + `gpt-4o-mini`（或经合法代理/可用区验证的 OpenAI 模型）+ `qwen-plus` / `gemini-2.0-flash`），全部通过 `health_check.py`。
- **Block 2A — 全因子 54 格自博弈主矩阵**：
  - 因子：`3 ZOPA (wide_zopa, impasse, trap) × 3 Info (symmetric, semi_symmetric, asymmetric) × 3 Contract (cond_discount, net_bundle, single_only) × 2 Rounds (8, 16) = 54 cells`；
  - 规模：`3 models × 54 cells × N=20 = 3,240 runs`；
  - 注：`impasse × single_only`（6 格）在理论上严格结构不可行（`Feas(S) = False`），仍按计划跑完（或按审计口径单列为 **R0 制度性无成交基准组**，检验 LLM 是否能理性快速 `WALK_AWAY` 还是无意义耗尽轮次/违规接受），统计总成交率时按协议严格区分“全集”与“结构可行子集（48 格）”。
- **Block 2B — 跨厂商正反角色互博矩阵**：
  - 对阵：3 模型两两异构正反配对 = **6 组有向对阵**（`M1→M2, M2→M1, M1→M3, M3→M1, M2→M3, M3→M2`）；
  - 核心 6 格（固定 `max_rounds = 8`）：`{wide_zopa, impasse} × {asymmetric, semi_symmetric} × {cond_discount}` + `{wide_zopa, impasse} × {asymmetric} × {net_bundle}`（共 6 格）；
  - 规模：`6 pairs × 6 cells × N=20 = 720 runs`；
  - 目的：检验 Liang & Xu (2026) 报告的“厂商身份主导剩余分配”效应在多商品条件捆绑下是否成立，并分离角色优势（先动卖方 vs. 买方）与模型能力差。
- **Block 2C — [条件触发 / 预算可选] 诊断切片与中文对照**：
  - 若触发 Branch B：跑 `stage2_diagnostic_slice.json`（4 格 × 3 模型 × `N=20` = **240 runs**）；
  - 若预算有余：在 `wide_zopa` 与 `impasse` 的不对称双臂（4 格 × 2 模型 × `N=20` = 160 runs）补中文模板对照，响应 Sinha et al. (2026) 的跨语言外部效度议题。

---

## 五、统计检验与方法论护城河协议

所有指标与检验均由 `research/exp_framework/analysis.py` 自动化生成，强制执行以下五条不可妥协的统计协议：

1. **核心假设与对应统计检验**：
   - **H-G2（结构层与分配层分离 + 两项效率分解）**：报告 `Global Efficiency = GFT / GFT*_global`、`Structural Loss = GFT*_global - GFT*_exec`、`Within-Feature Loss = GFT*_exec - GFT` 与 `NPB`；检验 `impasse` 相对 `wide_zopa` 的成交率与结构损失变化（Fisher 精确检验 / Mann-Whitney U）。
   - **H-G3（合约层收益等价性证伪）**：在严格配对的 `(ZOPA, Info, Rounds, Model)` 单元格内，对比 `cond_discount` 与 `net_bundle` 的 `bundle_frequency`、`condition_usage_rate`、`deal_rate`、`trap_rate`（`trap` 区误购 B 的比例）与两项效率损失；使用双侧 Fisher 精确检验（比例）与 Mann-Whitney U / 置换检验（连续量），跨单元格采用 **Holm–Bonferroni 多重比较校正**，并报告效应量（绝对差值 + 95% Wilson CI / Cliff's $\delta$）。
   - **H-Info（信息结构梯度：`symmetric` → `semi_symmetric` → `asymmetric`）**：检验信息摩擦递减如何影响捆绑破局率、僵局超时率与平均收敛轮次（Kruskal-Wallis + 事后 Dunn 检验），重点剥离“估值未知”与“预算/保留效用未知”两类信息租金。
   - **H-Rubinstein（有限轮次先动方优势）**：按 `max_rounds = 8` vs. `16` 对比成交中的 `NPB` 与 `seller_utility` 占比（检验短轮次下先动卖方份额是否显著更高），同时检验更长轮次是否提高捆绑探索率。
   - **H-CrossProvider（跨厂商分配与角色不对称）**：在 Block 2B 上对 `buyer_surplus_share` 与 `NPB` 做卖方厂商 × 买方厂商双因素方差分析。
2. **五条硬性审计护城河**：
   - **R0 结构不可行隔离**：`impasse × single_only` 单列为制度性不可行审计组，绝不混入行为成交率分母；
   - **工程故障隔离**：任何 0 轮次 API 报错标为 `INVALID (provider unavailable)` 并移出行为比较，单独汇报可用性表；
   - **恒等式自检**：输出表中自动校验 `|NPB - (0.5 - buyer_share)| < 1e-9` 并注明聚合层级（run-level mean vs. ratio-of-means）；
   - **不确定性量化**：所有比例均报 95% Wilson 置信区间，所有连续指标报均值 ± 95% Bootstrap CI 与中位数 [IQR]；
   - **零篡改确定性回放**：每份报告头部打印 `replay_verified_runs / total_valid_runs`（目标 100%）。

---

## 六、API 成本与工期风险控制估算

| 阶段 | 运行量（runs） | 预估 LLM 调用次数（按均 10 次/run） | 预计耗时（串行 / 并发 4 路） | 关键风险与缓解 |
|---|---|---|---|---|
| Stage 0（脚本基线） | 54 | 0 | < 1 分钟 | 零风险；先跑通验证整个分析管线 |
| Stage 1（`deepseek-chat` 先导） | 80 | ~800 | ~15–25 分钟 / ~6 分钟 | 优先暴露提示词格式错误与双臂零打包现象 |
| Stage 2A（3 模型 54 格自博弈） | 3,240 | ~32,400 | 并发分批约 3–5 天可控跑完 | 启用 SQLite 断点续跑、每模型独立限流与预算上限告警（可按每 10 reps 一批滚动落盘并查看中期报表） |
| Stage 2B（跨厂商 6 对阵互博） | 720 | ~7,200 | 并发约 1 天 | 先通过 `health_check.py` 确认 3 家密钥与地域可用性 |
| Stage 2C（Branch B 诊断切片，按需） | 240 | ~2,400 | 并发约 2–4 小时 | 仅在 Stage 1 触发 Branch B 时启动 |

---

## 七、里程碑与下一步立即行动

- **Milestone 1（第 1 周末）**：完成 `research/exp_framework/` 全部模块、场景、对称提示词与单元测试；跑完 Stage 0 并产出 `research/reports/stage0_verification/` 验证报告。
- **Milestone 2（第 2 周末）**：用 `deepseek-chat` 跑完 Stage 1（80 runs），产出 `research/reports/stage1_pilot/`，召开 Go/No-Go 评审确定 Branch A 或 Branch B。
- **Milestone 3（第 3–5 周）**：接入其余 2 家厂商 API Key 并通过探活；分批（先 `N=10` 中期检查，再补齐至 `N=20`）跑完 Stage 2A 全因子 54 格（3,240 runs）。
- **Milestone 4（第 5–6 周）**：完成 Stage 2B 跨厂商互博（720 runs）及按需执行的 Stage 2C 诊断切片；生成最终全量统计表、高清图表与论文结果章节草稿（全部存于 `research/reports/stage2_final/`）。

**下一步建议**：确认本计划无须调整后，立即启动 **Milestone 1（Stage 0 基础设施与确定性基线构建）**——全程 0 API 成本，可在一轮内完成全部 `research/exp_framework/` 代码、场景、对称提示词与单元测试落地。
