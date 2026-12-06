# 论文理论公式对齐与 `research/` 平台功能补丁说明书

> **用途**：将论文 [03_model_theory.tex](file:///d:/Programming/workplace_LaTeX/FYP_report/writing/sections/03_model_theory.tex) 与 [04_experimental_design.tex](file:///d:/Programming/workplace_LaTeX/FYP_report/writing/sections/04_experimental_design.tex) 中确立的形式化公式、命题与实验设计，逐一映射到 [research/exp_framework/](file:///d:/Programming/workplace_common/FYP/Multi_Goods_LLM_Bargaining_Platform/research/exp_framework) 的现有代码实现与待补齐功能，作为后续补丁开发与最终数据分析的实施规范。

---

## 一、论文核心公式与代码实现对齐清单

### 1.1 硬约束可行域与 R0 结构可行性判定（Definition 3.1 & Eq. 1–3）

对任一离散非空篮子 $\beta = (q_A, q_B) \in \mathcal{B}(S) = \{(q_A, q_B) \in \mathbb{Z}_{\ge 0}^2 \setminus \{(0,0)\} : q_i \le \min(\bar{q}_i, s_i)\}$：

$$V(\beta) = q_A v_A + q_B v_B, \qquad C(\beta) = q_A c_A + q_B c_B, \qquad \GFT(\beta) = V(\beta) - C(\beta)$$

$$P_{\min}(\beta) = C(\beta) + r_s \quad (r_s \ge 0), \qquad P_{\max}(\beta) = \min\!\big(V(\beta) - r_b,\; B\big)$$

$$\beta \in \mathcal{F}_{\text{global}}(S) \iff P_{\min}(\beta) \le P_{\max}(\beta) \iff \GFT(\beta) \ge r_s + r_b \;\;\text{且}\;\; C(\beta) \le B - r_s$$

- **R0 结构可行性谓词**：$\mathrm{Feas}(S) \equiv (\mathcal{F}_{\text{global}}(S) \ne \emptyset)$；仅使用单品的篮子子集为 $\mathcal{F}_{\text{single}}(S) = \mathcal{F}_{\text{global}}(S) \cap \mathcal{B}_{\text{single}}(S)$。
- **代码现状**：[oracle.py](file:///d:/Programming/workplace_common/FYP/Multi_Goods_LLM_Bargaining_Platform/research/exp_framework/oracle.py#L54-L129) 已基于 `Fraction` 精确实现（其中 `p_min = cost + max(0, r_s)` 在 $r_s \ge 0$ 下与论文完全等价）。

---

### 1.2 合约层收益等价性（Definition 3.2 & Proposition 3.1）

两种合约语法在有效单价下限 $p_i^{\mathrm{eff}}(\sigma) \ge c_i$（所有 $q_i > 0$）与 $r_s \ge 0$ 条件下：
- **$\mathcal{L}_{\text{net}}$（`net_bundle`）**：无条件条款，直接报价 $(p_A, p_B)$，$P(\sigma) = \sum_{i:q_i>0} q_i p_i$。
- **$\mathcal{L}_{\text{cond}}$（`cond_discount`）**：允许跨商品条件折扣 $\delta = (i_{\text{target}}, i_{\text{trigger}}, k, d)$，$d \in [0, \bar{d}]$：
  $$p_i^{\mathrm{eff}}(\sigma) = \begin{cases} p_i - d \cdot \mathbb{I}(q_{i_{\text{trigger}}} \ge k) & i = i_{\text{target}}, \\ p_i & \text{否则}, \end{cases} \qquad P(\sigma) = \sum_{i:q_i>0} q_i p_i^{\mathrm{eff}}(\sigma)$$
- **Proposition 3.1**：$\Omega(\mathcal{L}_{\text{cond}}; S) = \Omega(\mathcal{L}_{\text{net}}; S) = \{(\beta, P) \in \mathcal{B}(S) \times \mathbb{R}_{\ge 0} : P_{\min}(\beta) \le P \le P_{\max}(\beta)\}$，且两者在任意依赖收益的理性均衡概念下诱导完全相同的均衡结果分布集合。
- **代码现状**：已通过 `runner_ext.py` 与 `stage2_full_54` / `stage2_crossplay` 验证并实现零偏离回放。

---

### 1.3 两项效率分解与有界背包结构（Proposition 3.2 & Remark 3.1）

对任一成交可行篮子 $\hat{\beta} \in \mathcal{F}_{\text{global}}(S)$，定义执行条件化可行集 $\mathcal{F}_{\text{exec}}(\hat{\beta}; S)$（若 $\hat{\beta} \in \mathcal{B}_{\text{single}}$ 则取 $\mathcal{F}_{\text{single}}$，若 $\hat{\beta} \in \mathcal{B}_{\text{bundle}}$ 则取 $\mathcal{F}_{\text{global}}$），记 $\mathrm{GFT}^{\star}_{\text{global}}(S) = \max_{\mathcal{F}_{\text{global}}} \GFT(\beta)$ 与 $\mathrm{GFT}^{\star}_{\text{exec}}(\hat{\beta}; S) = \max_{\mathcal{F}_{\text{exec}}} \GFT(\beta)$：

$$\mathrm{TotalGap}(\hat{\beta}) = \underbrace{\big(\mathrm{GFT}^{\star}_{\text{global}}(S) - \mathrm{GFT}^{\star}_{\text{exec}}(\hat{\beta}; S)\big)}_{\mathrm{StructuralLoss}(\hat{\beta}) \ge 0} + \underbrace{\big(\mathrm{GFT}^{\star}_{\text{exec}}(\hat{\beta}; S) - \GFT(\hat{\beta})\big)}_{\mathrm{WithinFeatureLoss}(\hat{\beta}) \ge 0}$$

- **有界背包结构（Remark 3.1）**：求 $\mathrm{GFT}^{\star}_{\text{global}}(S)$ 等价于成本容量为 $B - r_s$ 的二维有界背包问题：
  $$\max_{(q_A, q_B) \in \mathcal{B}(S)} q_A(v_A - c_A) + q_B(v_B - c_B) \quad \text{s.t.} \quad q_A c_A + q_B c_B \le B - r_s,\;\; \GFT(q_A, q_B) \ge r_s + r_b$$
  在基准参数（$v_A=130, c_A=70, v_B=75, c_B=35, B=500, r_s=100$）下，成本上限为 $400$；A 的单位毛利更高（$60 > 40$），但 B 的**单位成本剩余密度**更高（$40/35 \approx 1.143 > 60/70 \approx 0.857$）。贪心按单位毛利优先加载 $q_A \in \{4,5\}$ 的启发式策略会在 `wide_zopa` 撞上 $C(\beta) \le 400$ 成本墙，而 `impasse` 限制 $\bar{q}_A = 3$ 恰好剔除了该诱饵。
- **代码现状**：两项分解已在 [oracle.py](file:///d:/Programming/workplace_common/FYP/Multi_Goods_LLM_Bargaining_Platform/research/exp_framework/oracle.py#L132-L164) 精确实现；但 **有界背包报价轨迹诊断（成本墙碰撞率、逐轮 $q_A/q_B$ 轨迹）尚未在 `diagnostics.py` 中实现**。

---

### 1.4 预算约束 NBS、未锚定 $\NPB$ 畸变与双锚定分配指标（Proposition 3.3）

对成交合约 $(\hat{\beta}, P)$，论文同时定义三个分配指标：

1. **未锚定标准化价格偏置（$\NPB$）**（沿用 Deng et al., 2024 口径）：
   $$\NPB(\hat{\beta}, P) = \frac{P - \tfrac{1}{2}\bigl(V(\hat{\beta}) + C(\hat{\beta})\bigr)}{\GFT(\hat{\beta})} = \frac{1}{2} - \frac{V(\hat{\beta}) - P}{\GFT(\hat{\beta})}$$
2. **可行域内锚定支付位置（$\alpha_P$）**（代码中现称 `tau_in_feasible`）：
   $$\alpha_P(\hat{\beta}, P) = \frac{P - P_{\min}(\hat{\beta})}{P_{\max}(\hat{\beta}) - P_{\min}(\hat{\beta})} \in [0, 1] \quad \text{（当 } P_{\max}(\hat{\beta}) > P_{\min}(\hat{\beta}) \text{）}$$
3. **扣除保留效用后的净买方剩余份额（$s_b^{\mathrm{net}}$）**：
   $$s_b^{\mathrm{net}}(\hat{\beta}, P) = \frac{u_b(\hat{\beta}, P) - r_b}{\GFT(\hat{\beta}) - r_s - r_b} = \frac{V(\hat{\beta}) - P - r_b}{\GFT(\hat{\beta}) - r_s - r_b} \in [0, 1] \quad \text{（当 } \GFT(\hat{\beta}) > r_s + r_b \text{）}$$

**Proposition 3.3 关键理论结论**：
- 固定篮子 $\beta$ 的预算截断 Nash 支付为 $P^{\star}(\beta) = \min\!\big(\tfrac{V(\beta)+C(\beta)+r_s-r_b}{2},\; B\big)$。
- 若未触及预算上限（$P^{\mathrm{mid}} \le B$），$s_b^{\mathrm{net}}(\beta, P^{\star}) = 1/2$，但 $\NPB(\beta, P^{\star}) = \frac{r_s - r_b}{2\,\GFT(\beta)} \ne 0$（当 $r_s \ne r_b$）。
- 若预算截断（$B < P^{\mathrm{mid}}$），所有可行支付满足 $\NPB(\beta, P) \le \frac{B - \frac{1}{2}(V(\beta)+C(\beta))}{\GFT(\beta)}$；特别在 `(3,5)` 上（$V=765, C=385, B=500 < 575$），即使卖方拿满上限（$\alpha_P = 1$），$\NPB$ 仍被机械压负（$\NPB \le -0.197$）。
- 当预算不约束（$B \ge V(\beta) - r_b$）时，$\alpha_P = 1 - s_b^{\mathrm{net}}$；进一步当 $r_s = r_b = 0$ 时三者退化为 $\alpha_P = 1 - s_b^{\mathrm{net}} = \frac{1}{2} + \NPB$。

- **代码现状**：`npb`、`buyer_share`（总剩余份额）和 `tau_in_feasible`（即 $\alpha_P$）已实现；**$s_b^{\mathrm{net}}$（`net_buyer_share`）尚未实现**，且 `diagnostics.py:210` 在区间退化（$P_{\max}=P_{\min}$）时默认返回 `0.5` 而非 `None`。

---

## 二、仍需在 `research/` 中补齐的 4 项功能补丁

### 补丁 1：补齐 $s_b^{\mathrm{net}}$ 计算、边界规范与 Proposition 3.3 验证表
- **涉及文件**：`research/exp_framework/oracle.py`、`analysis.py`、`diagnostics.py`、`stage2_crossplay_report.py`、`stage2_final_report.py`
- **具体需求**：
  1. 在 `oracle.verify_deal_identities(...)` 中新增：
     - `net_buyer_share`：$s_b^{\mathrm{net}} = (u_b - r_b) / (\GFT - r_s - r_b)$（若分母 $\le 0$ 返回 `None`）；
     - `alpha_p`（兼容别名 `tau_in_feasible`）：$(P - P_{\min}) / (P_{\max} - P_{\min})$（**当 $P_{\max} == P_{\min}$ 时严格返回 `None`**，而非 `0.5`，与 Proposition 3.3 对齐）；
     - 新增恒等式校验：当 $B \ge V(\beta) - r_b$ 且 $\GFT > r_s + r_b$ 时，校验 $|\alpha_P - (1 - s_b^{\mathrm{net}})| < 10^{-9}$。
  2. 在 `diagnostics.py` 的 `npb_structural` 表及 `stage2_crossplay_report.py` 的 4×4 矩阵 / ANOVA 中纳入 `net_buyer_share` 与 `alpha_p`，并按篮子是否预算截断（如 `(3,5)` vs. 非截断篮子）分组汇报 **`NPB` vs. $s_b^{\mathrm{net}}$ vs. $\alpha_P$** 的对比表，直接验证 Proposition 3.3。

### 补丁 2：新增“推理模式 + 旗舰模型”配对诊断切片（Section 4.2 Block 4）
- **涉及文件**：`research/configs/stage2_reasoning_slice.json`（新建）、`research/exp_framework/stage2_reasoning_report.py`（新建）、`research/tests/test_stage2_reasoning_report.py`（新建）
- **具体需求**：
  1. **实验配置（8 个关键格 × $T=8$ × $N=10$ 或 $20$）**：
     - 单元格：`{wide_zopa, impasse, trap} × {asymmetric} × {cond_discount, net_bundle}`（6 格） + `{impasse} × {symmetric} × {cond_discount, net_bundle}`（2 格）。
     - 模型对比组：
       - **同权重因果消融**：`Qwen3.8-flash`（`enable_thinking=true`）对比 Stage 2A 中的 `Qwen3.8-flash`（`enable_thinking=false`）；
       - **旗舰模型对照**：1 个前沿推理/旗舰模型（需先通过 `health_check.py` 探活并记录有效生成参数）。
  2. **输出报表**：对比三组（`thinking=false` vs. `thinking=true` vs. 旗舰模型）在 `wide_zopa` vs. `impasse` 成交率（检验 M1）、`cond_discount` vs. `net_bundle` 成交率与失败率（检验 M2）、`impasse × sym` vs. `asym`（检验 M3）以及 `FAILED_ACCEPT` 占比上的 Fisher 精确检验与效率分解表。

### 补丁 3：补全 M1 与 M3 机制检验的微行为日志审计（`diagnostics.py` 扩展）
- **涉及文件**：`research/exp_framework/diagnostics.py`、`research/tests/test_diagnostics.py`
- **具体需求**（M2 的重试与 `FAILED_ACCEPT` 已基本覆盖，重点补齐 M1 全轮次轨迹与 M3 价格/退出机制）：
  1. **M1 有界背包贪心锚定轨迹（`diagnostics_m1_knapsack.csv`）**：
     - 对所有有效 `PROPOSE`/`COUNTER` 计算 `basket_cost` $= C(\beta)$、**成本墙碰撞率** $\mathbb{I}(C(\beta) > B - r_s)$、以及按轮次（Round 1, 2, 3+）统计平均 $q_A$、$q_B$ 与 $q_A \in \{4,5\}$ 占比，分别对比 `wide_zopa` 与 `impasse` 以及买方 vs. 卖方。
  2. **M3 可见剩余不公僵局检验（`diagnostics_m3_fairness.csv`）**：
     - 在 `impasse` 场景下按 `info_level`（`symmetric` / `semi_symmetric` / `asymmetric`）分层统计：
       - 卖方**超预算要价率** $\mathbb{I}(P(\sigma) > B)$ 及其平均超额金额 $P(\sigma) - B$；
       - `WALK_AWAY` 发生率、执行方（卖方 vs. 买方）及平均退出轮次；
       - 成交局中的 $\alpha_P$ 与 $s_b^{\mathrm{net}}$ 分布对比。
  3. **定性摘录配额扩展**：在 `excerpts` 中新增 `cond_discount_calc_error`（条件折扣算错导致 `INVALID_PRICE` 或 `BUDGET_EXCEEDED`）与 `impasse_sym_walkaway`（完全信息下卖方超预算要价或提前退出的完整推理摘要）的自动抓取，直接服务论文 Section 5.7 的编码案例分析。

### 补丁 4：LaTeX `booktabs` 表格与数值宏自动导出器（`export_latex.py`）
- **涉及文件**：`research/exp_framework/export_latex.py`（新建）→ 输出至论文目录 `writing/tables/*.tex` 与 `writing/metrics_macros.tex`
- **具体需求**：
  1. 读取 `research/reports/stage2_final/` 与上述补丁 1–3 生成的最终 CSV，自动生成符合论文 `booktabs` 风格的 `.tex` 表格片段（含 95% Wilson/Bootstrap CI 与 Holm 校正后 $p$ 值），直接供 [05_results_audit.tex](file:///d:/Programming/workplace_LaTeX/FYP_report/writing/sections/05_results_audit.tex) 通过 `\input{tables/...}` 引用。
  2. 生成 `metrics_macros.tex`（例如各模型可行域成交率、G3 合并 Fisher $p$ 值、4×4 ANOVA 的 $F$ 值与 $\eta_p^2$、推理切片对比值等），彻底消除手抄数字风险，满足“实验一更新、整篇论文自动刷新”的防返工规范。
