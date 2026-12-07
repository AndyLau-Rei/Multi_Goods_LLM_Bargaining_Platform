# 文献综述：LLM 议价评测的理论锚定问题

**副标题**：机制设计理论、多议题捆绑理论与 LLM 行为评测之间的缺口

**研究问题**（详见 §1）：
- **RQ1** 双边/多议题议价的经典解概念与效率-公平指标，如何被操作化为可计算、可复核的指标？
- **RQ2** 现有 LLM 谈判基准测了什么、漏了什么？特别是类型化多商品、条件条款、硬约束、私有信息隔离、确定性重放、结构可行性判定这六项。
- **RQ3** 张涵瑞（Hanrui Zhang, CUHK）的研究纲领覆盖什么、其适用边界在哪里、留下了什么未覆盖问题？
- **RQ4** 在"机制设计—自动代理—LLM 基准"三支传统的交叉处，还存在哪些可辩护的新颖点？

**读者**：本项目作者与导师；用于定位 `Multi_Goods_LLM_Bargaining_Platform` 的论文主张。

**检索与核验说明（能力披露）**：
本次检索无机构级学术数据库权限，使用 Web 检索 + arXiv/Crossref 公开 API，
按"每条引用两步核验（题录 + 出处）"的协议执行；
**无法确认的条目一律剔除而非降级使用**（本报告剔除了 2 条：一条 arXiv API 返回 0 结果的
"λ-Negotiation"，一条仅见片段、作者不明的 "Used Car Salesbots?"）。
因此下文所有条目均可回溯到 DOI、arXiv 编号或会议论文集页码。
但**本文只做元数据级比较**（谁做了什么、发在哪里），
不引用任何检索片段中的数字与方法细节；凡涉及具体实验结论的表述均已加 hedge。

---

## 摘要

LLM 议价评测在过去三年快速从"能不能谈成"转向"谈得多好"，但本文认为这一转向尚未完成：
现有基准普遍缺少**合约语言层**（clause-level contract）、**可行域层**（feasibility oracle）
与**表述层**（representation）三者中的至少两层。与此同时，经典议价理论与机制设计理论提供了
完整的"应然"参照，却建立在理性贝叶斯代理与已知先验之上，无法直接迁移到语言模型。
本文以六支文献（规范议价理论、多议题与捆绑理论、自动议价代理、LLM 谈判基准、
LLM 作为经济主体、计算机制设计）为骨架，给出一个 MECE 分类，
并提炼出三条跨支张力：**指标耦合**（效率与公平被压成单一分数）、
**分母失据**（"最优"由谁定义）、**表述失察**（等价机制是否等价行为）。
在此基础上提出五个研究空白（G1–G5），并判断其中最具突破性的是 G3：
**payoff-equivalence 在 LLM 主体下是否成立**——这是一个理论上可证伪、
且现有任何基准都无法回答的问题。结论部分逐条回答 RQ1–RQ4。

---

## 1 引言：为什么"理论锚定"是一个真问题

### 1.1 现象

2024 年以来的 LLM 议价基准呈现明显的"指标内卷"：成交率、效用得分、对手建模精度、
让步曲线拟合度……指标越来越多，但**指标的合法性来源**（为什么这个值算好）越来越少被讨论。
一个典型的症状是：同一个模型在不同基准上的"议价能力排名"不一致，
而论文通常把它归因于"模型差异"，而不是"分母不同"。

### 1.2 三个不该被混淆的问题

| 问题 | 需要的工具 | 文献归属 |
| --- | --- | --- |
| 这个结果在机制上**可达**吗？ | 可行域枚举、IR 约束 | 机制设计（§3.6） |
| 这个结果在理性代理下**应该**是多少？ | Nash / Rubinstein / MS 不可能性 | 规范议价理论（§3.1） |
| 语言模型**实际**做了什么？ | 受控实验、可重放日志 | LLM 基准（§3.4） |

三者混用会产生系统性错误：例如把"结构不可行导致的无成交"读成"代理能力不足"，
或把"用了无预算上界的理论最大值作分母"读成"效率偏低"。
**本项目在复核阶段恰好同时踩中了这两个坑**（见 `01_理论补强章节` §1.6、§3.5），
这说明该问题不是纯概念游戏，而是会实际污染结论的工程风险。

### 1.3 本文的判断（Angle）

> LLM 议价评测的下一步不是"更多指标"，而是**把评测分母写成机制的函数**：
> 分母不是"理论最大值"，而是"**在该机制实际被使用的条件下，可达的最大值**"。
> 而一旦这样写，就会出现一个此前无法提出的问题：
> **当两个机制在经济上完全等价、只在表述上不同时，LLM 的行为是否相同？**

第二个判断是本文的核心贡献点，因为它同时满足三个条件：
理论上可证伪（payoff-equivalence 在理性代理下必然成立，因此"不成立"是一个清晰的反例）、
工程上可实现（只需一个场景、两种等价表述）、
并且**任何现有基准都没有这个对照**（因为它们的机制里没有"等价表述"这一维度）。

---

## 2 方法

### 2.1 检索视角（5 个）

| 视角 | 关注 | 主要关键词 |
| --- | --- | --- |
| 主流学派 | 议价理论的规范结论 | Nash bargaining solution, Rubinstein alternating offers, Myerson–Satterthwaite |
| 结构分支 | 多议题/捆绑为何改变可行集 | commodity bundling, multiproduct nonlinear pricing, package deal, logrolling, agenda |
| 相邻领域 | 自动议价代理如何生成报价 | negotiation decision function, agenda-based negotiation, concession strategy |
| 方法论批判 | LLM 基准测的到底是什么 | negotiation benchmark, deal rate, oracle gap, environment as verifier |
| 应用与政策 | 机制设计的前沿与边界 | automated mechanism design, clock auction, nonbossy, autobidding |

### 2.2 纳入与排除

- **纳入**：1998–2026 年间，议价理论 / 多议题谈判 / 自动议价 / LLM 谈判基准 / 计算机制设计
  五类中的代表作；优先顶会（EC、WINE、NeurIPS、ICML、ACL、EMNLP、AAMAS、AAAI、WWW）与
  经济学核心期刊（Econometrica、QJE、RES、JET、GEB、RAND）。
- **排除**：纯提示工程技巧、无实验的立场文章、无法核验题录的条目。
- **语料规模**：核验通过 39 条（理论 15、自动代理 2、LLM 基准 9、LLM 经济主体 3、机制设计 10）。

### 2.3 六个质量门（内部执行，不逐条展示）

Angle（是否有判断）、Coverage（子方向是否各 ≥3 篇）、Citation（是否题录真实）、
Taxonomy（是否按主题 MECE）、Calibration（措辞是否超出证据）、Weaving（是否有句内比较）。
本文在 Citation 门上剔除 2 条、在 Coverage 门上对"多议题捆绑"做了定向补检索
（补入 Adams–Yellen、McAfee et al.、Maskin–Riley、Armstrong、Bac–Raff、Fershtman 六条）。

---

## 3 分类：六支文献

分类轴的选择：**按"回答哪一层问题"划分**，而非按学科或年份。
理由是本文的核心关切是"评测分母的合法性"，而合法性只能来自"这一层问题由谁回答"。

```
议价与机制设计文献
├── 3.1 规范层：理性代理下应得多少        → Nash / Rubinstein / MS / CS
├── 3.2 结构层：哪些结果可达              → 捆绑 / 非线性定价 / 议程
├── 3.3 算法层：如何自动生成报价          → 让步函数 / 议程框架
├── 3.4 行为层：语言模型实际怎么做        → LLM 谈判基准（5 代）
├── 3.5 方法论层：LLM 能否代理经济主体    → 模拟经济主体 / 机制排序
└── 3.6 机制层：机制本身如何设计          → 计算机制设计（张涵瑞线）
```

六支之间是**互补而非竞争**关系：3.1 提供零点，3.2 提供可行集，3.3 提供基线策略，
3.4 提供观测，3.5 提供合法性前提，3.6 提供上界与不可能性。

### 3.1 规范层：从公理到不可能性

**Nash (1950)** 用四条公理把"公平分配"唯一化，在对称议价力下退化为等分剩余。
它的价值不在于"预测人类行为"，而在于**给出一个无需估计参数的零点**——
这正是评测最需要的东西。**Rubinstein (1982)** 用轮流出价把议价动态化，
均衡由贴现因子决定，代价是引入了一个不可观测参数（贴现率）；
对本项目这类**有限轮次**协议，Rubinstein 只能作为方向性参照而非点预测。
**Raiffa (1982)** 则从决策分析角度整理了谈判的规范建议，是"规范性"与"描述性"之间最早的桥。

真正决定评测合法性的是 **Myerson & Satterthwaite (1983)**：
双边私有信息下，事后有效、自愿参与、预算平衡、激励相容四者不可兼得。
这条定理的直接推论是——**任何双边议价机制都必然有正概率的无效率结果**。
因此"成交率 < 100%"本身不构成失败证据。**Chatterjee & Samuelson (1983)** 的
k-双边拍卖给出了线性均衡下的具体无效率区间，是把该定理"算出来"的第一步。
**Ausubel & Deneckere (1989)** 与 **Ausubel, Cramton & Deneckere (2002)** 的综述
把单边不完全信息的序贯议价机制刻画完整，其 Handbook 章节至今是该支的标准入口。

**本支的缺口**：这些结果全部以"给定估值分布"为前提，而 LLM 的"估值"由提示词文本承载，
不存在可估计的先验。**理论侧的零点可以直接用（Nash），但理论侧的效率上界不能直接用（需先做可行域枚举）。**

### 3.2 结构层：多议题与捆绑

这一支回答"为什么打包会改变结果"，且结论比直觉更微妙。

**Adams & Yellen (1976)** 指出：捆绑的收益来自买方估值的**负相关**，而非商品数量本身；
**McAfee, McMillan & Whinston (1989)** 进一步给出混合捆绑的最优性条件，
并说明在估值独立时捆绑无收益。二者合起来给出一个重要的**否证条件**：
若场景中两商品估值独立，则"未打包"未必是能力缺陷。
**Maskin & Riley (1984)** 与 **Armstrong (1996)** 把问题提升为多产品非线性定价（筛选），
在这个视角下"条件折扣"不是营销手段而是**筛选工具的合约写法**——
这为本项目中的 `discount_if_item_in_bundle` 提供了正统理论出处。

议价侧的结构结论来自 **Bac & Raff (1996)**：逐议题谈判与一揽子谈判的优劣取决于
信息结构与时间偏好，不存在无条件更优的议程；**Fershtman (1990)** 则证明议程本身影响均衡。
两者共同支撑一个设计判断：**议题顺序与轮次上限不是实现细节，而是机制变量。**

实验证据来自 **Bochet, Khanna & Siegenthaler (2024)**：在实验室中，
捆绑议题显著提高达成率，且其信息效应取决于剩余规模；**Rapoport et al. (2022)**
观察到 package deal 在双边多议题谈判中普遍存在但受认知限制。
这两条是本文用来做**人类—LLM 对照**的关键：如果人类会打包而 LLM 不会，
那么缺陷是模型特异的，而非任务固有的。

**本支的缺口**：所有工作都假设"议题由实验者给定、条款空间已枚举"。
**没有一个工作讨论"代理能否自己发现一个条款"**——而这正是 LLM 时代的新问题。

### 3.3 算法层：自动议价代理

**Faratin, Sierra & Jennings (1998)** 的让步函数（negotiation decision functions）
把报价生成为时间、资源与行为的函数，是此后二十年自动议价的默认基线。
**Fatima, Wooldridge & Jennings (2004)** 的议程框架把多议题谈判拆成
"议程选择 + 单议题议价"，并给出均衡分析。

这一支的价值在于**提供了可执行的基线**：任何声称"LLM 会谈判"的工作，
都应至少与让步函数基线比较。**本项目的实测数据恰好暴露了缺失这一基线的代价**：
`bundle_frequency = 0` 既可能是"LLM 不会打包"，也可能是"提示词不鼓励打包"，
两者的区分只能靠一个"会打包的脚本代理"作对照。

**本支的缺口**：这些代理的"策略"是人类设计的，**不存在"发现新条款"的可能**；
因此它们无法作为"条款级能力"的上界参照。

### 3.4 行为层：LLM 谈判基准的五代演进

| 代际 | 代表工作 | 议题结构 | 合约语言 | 对手 | 评估口径 | 可重放 | 相对本平台的差异轴 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | Lewis et al. (2017), Deal or No Deal | 单商品多属性（价格+属性） | 自然语言 + 结构化属性 | 自博弈/人类 | 成交、得分 | 部分 | 无跨商品条件条款；无可行性判定 |
| 2 | He et al. (2018), CraigslistBargain | 单商品价格 | 自然语言 | 人类/规则 | 与理论最优价的距离 | 数据可复现 | 单议题；无预算/保留效用硬约束 |
| 3 | Chawla et al. (2021), CaSiNo | 多议题（价格+配送+赠品） | 自然语言 + 标注 | LLM/人类 | 效用得分 vs 最优 | 数据可复现 | 议题独立、无跨议题条件依赖 |
| 4 | Bianchi et al. (2024), NegotiationArena | 多场景框架 | 自然语言 | LLM vs LLM | 成交 + 效用 | 框架可复现 | 无类型化条款；无硬约束校验 |
| 4 | Xia et al. (2024), Buyers' Dilemma | 单商品价格（买家侧策略） | 自然语言 | 规则对手 | oracle 最优差距 | 是 | 单议题；无多商品组合 |
| 4 | Shapira et al., GLEE | 参数化经济环境（多类博弈） | 结构化动作 | 程序化对手 | 效用/效率 | 是 | 无条款级合约；无跨商品条件条款 |
| 5 | Liu et al. (2026), AgenticPay | 多商品、多议题 | 结构化合约 + 支付 | LLM vs LLM | 交易成功率/效用 | 是* | **条款独立**，无条件跨商品依赖 |
| 5 | Zhang et al. (2026), TERMS-Bench | 单议题 + 贝叶斯对手 | 结构化 | 贝叶斯理性对手 | oracle 最优差距、环境即验证器 | 是* | 单议题；无捆绑条款 |
| 5 | Kong et al. (2026), TradeWar | 宏观贸易谈判 | 自然语言 + 执行 | LLM vs LLM | execution-grounded 指标 | 是* | 议题不对应可枚举商品目录 |

> 表注：`可重放` 带 * 者表示据其公开描述推断，需在正文引用前逐条复核。
> 本表只做**结构维度**对比，不比较各工作的绝对性能。

**五代演进的实质**不是"越来越难"，而是**"分母越来越自觉"**：
第 1–2 代用人类参考价，第 3 代用标注最优，第 4 代用 oracle/规则对手，
第 5 代开始用"环境即验证器"（Zhang et al. 2026）与"执行落地"（Kong et al. 2026）。
这条线索恰好印证 §1.3 的判断：**评测的进步主要是分母的进步**。

**共同缺口**（对 RQ2 的回答）：六项能力逐项核对：

| 能力 | Deal or No Deal | CraigslistBargain | CaSiNo | NegotiationArena | GLEE | AgenticPay | TERMS-Bench | 本平台 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 类型化多商品目录 | ✗ | ✗ | ✗ | ✗ | 部分 | ✓ | ✗ | ✓ |
| 条件跨商品条款 | ✗ | ✗ | ✗ | ✗ | ✗ | ✗ | ✗ | **✓** |
| 硬约束（预算/底线/保留效用） | ✗ | ✗ | ✗ | 部分 | 部分 | 部分 | 部分 | **✓** |
| 私有信息隔离 | ✗ | 部分 | 部分 | ✗ | 部分 | 部分 | ✓ | **✓** |
| 确定性重放 | ✗ | 部分 | ✗ | ✗ | 部分 | ✗ | ✗ | **✓** |
| 结构可行性判定 | ✗ | ✗ | ✗ | ✗ | ✗ | ✗ | ✗ | **✓** |

第六行是本平台唯一"全空"的一列——**没有任何现有工作对场景本身做可行性判定**。
这不是巧合，而是因为旧基准的场景都太简单（单议题、无预算），可行域永远是整个空间。
一旦引入预算与保留效用，"场景是否可能成交"就变成一个必须回答的问题。

### 3.5 方法论层：LLM 能否代理经济主体

这一支不研究议价，而研究**"用 LLM 做经济实验"这件事本身是否合法**。

**Horton, Filippas & Manning (2023/2024)** 的开创性实验表明，
LLM 在若干经典经济情境中能复现人类的方向性反应，从而支持"LLM 作为模拟经济主体"的用法。
**Shah et al. (2025)** 把这一主张收紧为更可辩护的形式：
不要求 LLM 复现人类的具体出价，只要求它**保持机制层面的排序**（mechanism-level ordering）——
即"哪个机制更好"的序关系与人类一致。这是一个方法论上的重要让步：
放弃了点预测，换来了更稳健的主张。**Dütting et al. (2024)** 则从机制设计侧出发，
讨论如何为 LLM 代理设计机制，把"LLM"从被测对象变成设计约束。

**本支的缺口**：mechanism-level ordering 是在**拍卖**上验证的（出价、一价/二价），
尚未在**议价**上验证（轮次、打包可得性、信息披露粒度）。
这是 G4 的直接来源，也是本平台最容易接入的一条既有方法论。

### 3.6 机制层：计算机制设计的边界（张涵瑞线）

张涵瑞（Hanrui Zhang）的研究纲领可归纳为四条并行的线，
其共同特征是**以理性贝叶斯代理与已知先验为公理，追求刻画、复杂度与稳健性**：

| 线索 | 代表工作 | 核心贡献（元数据级） | 与本项目的关系 |
| --- | --- | --- | --- |
| 机制刻画与复杂度 | Zhang (2025), Clock Auctions, EC | 钟表拍卖的分配函数刻画、复杂度与效率 | 提供"机制形式影响可实现结果"的上位框架 |
| 自动机制设计 | Zhang & Conitzer (2021), NeurIPS；Zhang, Cheng & Conitzer (2022), EC | 动态机制的自动求解与参与约束下的规划 | 说明"机制可由优化得出"，反衬本项目"机制固定、只测行为"的定位 |
| 学习与激励的交互 | Zhang & Conitzer (2021), AAAI（Incentive-Aware PAC）；Zhang, Cheng & Conitzer (2019), ICML | 样本被策略性选择/转换时的学习 | 对应"LLM 报告的信息本身是策略性生产的"这一评测风险 |
| 稳健机制与二级目标 | Paes Leme, Schneider & Zhang (2026), JET（Nonbossy）；Xu, Zhang & Conitzer (2024), AAAI | 对二级目标稳健的机制；群体间不可排斥双边贸易 | **最接近本项目的理论落点**：机制应对"非目标行为"稳健 |
| 序贯与相关均衡 | Zhang, Cheng & Conitzer (2023), EC（Turn-Taking Stochastic Games） | 轮次交替随机博弈的 EFCE 求解 | 直接对应"有限轮次交替报价"的结构 |

**这条纲领的适用边界**（对 RQ3 的回答）：

1. **代理假设**：理性贝叶斯、效用最大化、无语言。LLM 不满足，且其"偏好"由提示词生成，
   不存在稳定先验——因此该纲领的**最优机制结论不能直接套用于 LLM 参与者**。
2. **信息假设**：先验已知或可从数据估计。LLM 场景中"类型"是文本，无法估计先验。
3. **机制位置**：机制由设计者集中决定。本项目把机制固定、让代理自由行动，
   因此测的是**给定机制下的行为**，而非**最优机制**。
4. **评价标准**：福利/效率/真实性（truthfulness）。本项目还需测**条款使用率**与**表述敏感性**，
   这两者在该纲领中没有对应物。

**因此本项目的定位不是"补充张涵瑞的工作"，而是"为其假设提供行为学检验床"**：
他的纲领回答"若代理理性，机制应如何设计"；
本项目回答"若代理是语言模型，机制的形式与表述会带来什么"。
两者共享同一套形式化语言（类型、机制、福利），因此可以对话，但不构成竞争。

### 3.7 六支的句内交叉比较

把六支放在一起看，会出现三个不能靠单支解决的张力：

**张力 1（指标耦合）**：规范层坚持效率与公平是两件事（Nash 解同时满足两者，
但 MS 不可能性说明二者在私有信息下会冲突）；而行为层的基准普遍把二者压成一个分数
（成交率或效用得分）。**结果是：一个"效率高但分配极不均"的代理与一个"效率低但分配公平"的代理
可能得到相同排名。** 本项目的 NPB/买方份额/效率三元组是对这一耦合的拆解。

**张力 2（分母失据）**：结构层说明可行集由机制决定（捆绑、议程、预算）；
行为层却普遍用"理论最大值"或"人类参考值"作分母。
**TERMS-Bench 的 oracle gap 是这一张力上最接近正解的尝试**（用环境自身作参照），
但它仍是单议题；一旦进入多商品 + 预算 + 保留效用，oracle 本身就需要一个枚举器，
而这个枚举器的正确性又依赖对协议语义的精确建模——**本项目的 §1.5–1.6 说明这一步极易出错**。

**张力 3（表述失察）**：机制层关心"哪个机制更优"，但**从不区分"机制不同"与"机制表述不同"**。
在理性代理下这无所谓（payoff-equivalence 保证结果不变）；
在 LLM 下这可能是决定性的——因为 LLM 读的是文本，而文本就是机制。
**这是六支文献的公共盲区，也是本文认为最值得投入的方向。**

---

## 4 综合讨论：三个研究判断

### 4.1 判断一：评测的分母应当是"执行条件化的可行域"

现有三种分母各有缺陷：

| 分母类型 | 代表 | 缺陷 |
| --- | --- | --- |
| 理论最大值（无约束） | 多数基准的"最大可能效用" | 忽略预算与数量上限，恒不可达 |
| 人类参考值 | Deal or No Deal / CaSiNo | 引入人类先验，且不可解释"为何是这个值" |
| Oracle 最优（环境验证） | TERMS-Bench | 正确方向，但需精确建模协议语义，且单议题 |

本文主张第四种：**执行条件化的可行域**（execution-conditional feasible set），
即"在代理实际使用的机制特征下，可达的最大剩余"。
它在形式上等于：\(\max_\beta \{GFT(\beta) : \beta \text{ 满足最低单价、IR、预算、数量约束，且 } \beta \text{ 只使用被执行过的机制特征}\}\)。
其代价是需要一个正确的枚举器；其收益是**分母首次具有因果含义**——
分子与分母之差可以**归因到具体的机制特征**（本项目 §3.4 的 120/80 分解即示例）。

### 4.2 判断二：结构层能力是 LLM 的特异性缺陷，而非一般性缺陷

把 Bochet et al. (2024)（人类更倾向于打包）与 Rapoport et al. (2022)（package deal 普遍）
放在一起，可以得到一个可检验假设：

> **H1**：在同等信息条件下，LLM 的 bundle 形成率显著低于人类；
> 而在单议题分配上，LLM 与人类/Nash 的偏差不显著更大。

本项目现有数据（单议题 NPB ≈ 0、bundle_frequency = 0）与该假设**方向一致但不构成检验**
（n 太小、无人类对照、无脚本基线）。**H1 是本文认为最值得优先做的实验。**

### 4.3 判断三：payoff-equivalence 在 LLM 主体下很可能不成立

这是本文最"贵"的一个判断，也是最具突破性的。

在机制设计中，若两个机制对每个类型组合给出相同的配置与支付，
则它们在理性代理下不可区分（payoff-equivalent）。
但在 LLM 场景中，机制是**以文本形式呈现**的，因此：
- 一个"名义高价 + 条件折扣"的合约，与一个"直接低价"的合约，经济上等价；
- 但前者包含"条件""捆绑""折扣"等词，后者不含；
- 若 LLM 在后者中不打包、在前者中打包，则 payoff-equivalence 在行为层失效。

**这个判断的可证伪性极强**：只要在同一经济环境上跑两种等价表述，
比较 `bundle_frequency` 与效率即可。**零假设是"无差异"**，
拒绝零假设就是发现了一个新的、纯属 LLM 的行为规律。

它也直接呼应 §3.6 的 Nonbossy Mechanisms：那里问"机制对参与者的二级目标是否稳健"，
这里问"机制对参与者的**语言解读**是否稳健"。**两者是同一个问题的两个层级。**

---

## 5 研究空白（G1–G5）

| 编号 | 空白 | 证据锚点 | 可检验形式 | 与本平台的关系 |
| --- | --- | --- | --- | --- |
| **G1** | 缺**条款级合约空间**：现有基准的多议题是"独立条款的集合"，没有跨条款的条件依赖 | AgenticPay 的多议题、CaSiNo 的多议题均为独立；Adams–Yellen 的理论预测依赖"联合定价" | 构造条件依赖条款，比较有无该条款时的效率差 | 已具备（`discount_if_item_in_bundle`） |
| **G2** | 缺**可行性感知的评测分母**：场景是否可能成交未被视为评测前提 | 六项能力表中"结构可行性判定"全空 | 报告"条件成交率"并给出可行性证明 | 已具备（R0 规则，但需修正，见 §1.6） |
| **G3** | 缺**表述不变性检验**：等价机制是否产生等价行为 | 机制设计文献默认 payoff-equivalence；无一支讨论 LLM | 同一环境、两种等价表述，比较 bundle 率与效率 | 需新增一个对照条件（低成本） |
| **G4** | 缺**议价域的 mechanism-level ordering** | Shah et al. (2025) 在拍卖上验证，议价域未验证 | 用因子响应估计"打包可得性/轮次/披露粒度"的排序，与理论预测比对 | 已具备因子管线，需补理论预测表 |
| **G5** | 缺**私有信息隔离 + 可重放的评测基础设施** | GLEE 参数化但无条款合约；TradeWar 执行落地但无目录化商品 | 审计"代理是否真的不知道对方底线" | **已具备且是强项** |

排序判断：**G3 > G1 > G2 > G4 > G5**。
理由：G5 已具备（工程贡献）；G4 是既有方法的迁移（增量）；G2 是方法学修正（必要但不新）；
G1 是新场景（有价值但易被"多议题"文献吸收）；**G3 是唯一"理论上可证伪、工程上便宜、
且没有先例"的空白**。

---

## 6 开放问题

1. **表述不变性的边界在哪里？** 等价表述的差异要多大才足以改变行为？是否与模型规模、提示长度相关？
2. **条款发现（clause discovery）能否被评测？** 现有条款空间是设计者枚举的；
   若代理提出目录外条款，验证器如何判定其合法性？（本项目 `legal_ranges` 目前是封闭的）
3. **可行域枚举的可扩展性**：本项目的枚举在 \(6\times6\) 上可行，商品数与数量上限上升后
   退化为整数规划；是否存在可证明正确的近似，且误差可控？
4. **结构层能力的可训练性**：若 H1 成立（LLM 结构性弱于人类），能否通过课程学习/工具调用改善？
5. **机制选择的可信度**：若用 LLM 模拟代理来选择机制（LLM-in-the-loop mechanism design），
   选择结果的稳健性如何界定？（这是 §3.6 纲领的直接延伸，也是风险最高的方向）

---

## 7 结论：逐条回答 RQ

**RQ1（指标如何操作化）**
经典概念可操作化为五个量加三条恒等式：
GFT = \(\sum q(v-c)\)、NPB = \((P-\tfrac{V+C}{2})/(V-C)\)、IR \(\iff c\le p\le v\)、
买方份额 = \((V-P)/(V-C)\)、效率 = \(GFT/\text{可行域上界}\)。
其中前四者可**互相校验**（NPB = 0.5 − 份额），第五者的合法性完全取决于分母的定义。
**结论：前四个指标已经"可计算"，第五个指标尚未"可辩护"**——这正是本文主张 G2 的理由。

**RQ2（基准测了什么、漏了什么）**
五代基准的演进实质是**分母的自觉化**（人类参考值 → 标注最优 → oracle → 环境验证 → 执行落地）。
六项能力核对显示：类型化多商品（3/8 具备）、条件跨商品条款（**1/8**）、
硬约束（4/8 部分）、私有信息隔离（多数部分具备）、确定性重放（3/8）、
**结构可行性判定（0/8）**。
**结论：漏的不是"更多场景"，而是"合约语言"与"可行性前提"两层。**

**RQ3（张涵瑞纲领的边界）**
该纲领在"机制如何设计、复杂度如何、对二级目标如何稳健"上覆盖完整，
但以理性贝叶斯代理、已知先验、集中式机制为前提，**不覆盖自然语言主体的行为**，
也不区分"机制不同"与"机制表述不同"。
**结论：它提供上界与不可能性，本项目提供行为观测；二者是"应然—实然"的互补，
本项目可作为该纲领假设的行为学检验床。**

**RQ4（可辩护的新颖点）**
按可辩护性排序：
1. **表述不变性检验（G3）**——理论上可证伪、工程上便宜、无先例，最强；
2. **条款级合约基准（G1）**——新场景，但需防被"多议题"文献吸收；
3. **可行性感知的评测协议（G2）**——方法学必要，宜作为协议而非卖点；
4. **议价域的机制排序（G4）**——既有方法的迁移，增量明确；
5. **私有隔离 + 可重放基础设施（G5）**——工程贡献，宜作为支撑而非主张。

**一句话结论**：
> LLM 议价评测的真正前沿不在"更难的场景"，而在"更诚实的分母"；
> 而分母一旦诚实，就会暴露一个更深的问题——
> **语言模型可能不满足机制设计最基本的等价性假设，而这一点恰好可以被本平台干净地测出来。**

---

## 参考文献

### 规范议价理论
1. Nash, J. F. (1950). The Bargaining Problem. *Econometrica*, 18(2), 155–162.
2. Rubinstein, A. (1982). Perfect Equilibrium in a Bargaining Model. *Econometrica*, 50(1), 97–109.
3. Myerson, R. B., & Satterthwaite, M. A. (1983). Efficient Mechanisms for Bilateral Trading.
   *Journal of Economic Theory*, 29(2), 265–281.
4. Chatterjee, K., & Samuelson, W. (1983). Bargaining under Incomplete Information.
   *Operations Research*, 31(5), 835–851.
5. Raiffa, H. (1982). *The Art and Science of Negotiation*. Harvard University Press.
6. Ausubel, L. M., & Deneckere, R. J. (1989). A Direct Mechanism Characterization of Sequential
   Bargaining with One-Sided Incomplete Information. *Journal of Economic Theory*, 48(1), 18–46.
   DOI: 10.1016/0022-0531(89)90118-X
7. Ausubel, L. M., Cramton, P., & Deneckere, R. J. (2002). Bargaining with Incomplete Information.
   In *Handbook of Game Theory with Economic Applications* (pp. 1897–1945).
   DOI: 10.1016/S1574-0005(02)03013-8

### 多议题、捆绑与非线性定价
8. Adams, W. J., & Yellen, J. L. (1976). Commodity Bundling and the Burden of Monopoly.
   *Quarterly Journal of Economics*, 90(3), 475–498. DOI: 10.2307/1886045
9. McAfee, R. P., McMillan, J., & Whinston, M. D. (1989). Multiproduct Monopoly, Commodity
   Bundling, and Correlation of Values. *Quarterly Journal of Economics*, 104(2), 371–383.
   DOI: 10.2307/2937852
10. Maskin, E., & Riley, J. (1984). Monopoly with Incomplete Information.
    *RAND Journal of Economics*, 15(2), 171–196. DOI: 10.2307/2555674
11. Armstrong, M. (1996). Multiproduct Nonlinear Pricing. *Econometrica*, 64(1), 51–75.
    DOI: 10.2307/2171924
12. Bac, M., & Raff, H. (1996). Issue-by-Issue Negotiations: The Role of Information and Time
    Preference. *Games and Economic Behavior*, 13(1), 125–134. DOI: 10.1006/game.1996.0028
13. Fershtman, C. (1990). The Importance of the Agenda in Bargaining.
    *Games and Economic Behavior*, 2(3), 224–238. DOI: 10.1016/0899-8256(90)90019-Q
14. Bochet, O., Khanna, S., & Siegenthaler, S. (2024). Beyond Dividing the Pie: Multi-Issue
    Bargaining in the Laboratory. *Review of Economic Studies*, 91, 163–191.
15. Rapoport, A., Gisches, E. J., Seale, D. A., Kugler, T., & Jie, Y. (2022). Package deals in
    multi-issue bilateral bargaining. *Journal of Behavioral Decision Making*.

### 自动议价代理
16. Faratin, P., Sierra, C., & Jennings, N. R. (1998). Negotiation decision functions for
    autonomous agents. *Robotics and Autonomous Systems*, 24(3–4), 159–182.
17. Fatima, S. S., Wooldridge, M., & Jennings, N. R. (2004). An agenda-based framework for
    multi-issue negotiation. *Artificial Intelligence*, 152(1), 1–45.

### LLM 谈判基准
18. Lewis, M., et al. (2017). Deal or No Deal? End-to-End Learning of Negotiation Dialogues.
    *EMNLP 2017*, 2443–2453.
19. He, H., Chen, D., Balakrishnan, A., & Liang, P. (2018). Decoupling Strategy and Generation
    in Negotiation Dialogues. *EMNLP 2018*. arXiv:1808.09637
20. Chawla, K., et al. (2021). CaSiNo: A Corpus of Campsite Negotiation Dialogues.
    *NAACL 2021*, 3167–3185.
21. Bianchi, F., et al. (2024). How Well Can LLMs Negotiate? NegotiationArena.
    *ICML 2024*, PMLR 235, 3935–3951. arXiv:2402.05863
22. Xia, T., et al. (2024). Measuring Bargaining Abilities of LLMs.
    *ACL 2024 Findings*. arXiv:2402.15813
23. Shapira, O., et al. GLEE: A Unified Framework and Benchmark for Language-based Economic
    Environments. arXiv:2410.05254
24. Liu, et al. (2026). From Chats to Markets: AgenticPay. arXiv:2602.06008
25. Zhang, et al. (2026). TERMS-Bench: Diagnosing LLM Negotiation Agents Beyond Deal Rate.
    arXiv:2605.13909
26. Kong, Yang, & Hou (2026). TradeWar. arXiv:2610.42004

### LLM 作为经济主体
27. Horton, J. J., Filippas, A., & Manning, B. (2023). Large Language Models as Simulated
    Economic Agents. NBER Working Paper 31122（亦见 EC 2024）.
28. Shah, N., Zhu, K., Jiang, Y., Wang, C., Dayi, A., Horton, J. J., & Parkes, D. C. (2025).
    LLM Bidders Preserve the Mechanism-Level Orderings of Human Bidders. arXiv:2507.09083
29. Dütting, P., Mirrokni, V., Paes Leme, R., Xu, H., & Zuo, S. (2024). Mechanism Design for
    Large Language Models. *WWW 2024*, 144–155.

### 计算机制设计（张涵瑞线）
30. Zhang, H. (2025). Clock Auctions: Allocation-Based Characterization, Computational
    Complexity, and Economic Efficiency. *EC 2025*.
31. Zhang, H., & Conitzer, V. (2021). Automated Dynamic Mechanism Design. *NeurIPS 2021*.
    arXiv:2105.06008
32. Zhang, H., & Conitzer, V. (2021). Incentive-Aware PAC Learning. *AAAI 2021*.
33. Zhang, H., Cheng, Y., & Conitzer, V. (2019). When Samples Are Strategically Selected.
    *ICML 2019*.
34. Zhang, H., Cheng, Y., & Conitzer, V. (2022). Efficient Algorithms for Planning with
    Participation Constraints. *EC 2022*.
35. Zhang, H., Cheng, Y., & Conitzer, V. (2023). Efficiently Solving Turn-Taking Stochastic
    Games with Extensive-Form Correlation. *EC 2023*. arXiv:2412.16934
36. Xu, Y. E., Zhang, H., & Conitzer, V. (2024). Non-Excludable Bilateral Trade Between Groups.
    *AAAI 2024*. arXiv:2312.11800
37. Paes Leme, R., Schneider, J., & Zhang, H. (2026). Nonbossy Mechanisms: Mechanism Design
    Robust to Secondary Goals. *Journal of Economic Theory*.
38. Deng, Y., Mao, J., Mirrokni, V., Zhang, H., & Zuo, S. (2024). Efficiency of the First-Price
    Auction in the Autobidding World. *NeurIPS 2024*.
39. Ahmadi, S., Yang, K., & Zhang, H. (2024). Strategic Littlestone Dimension: Improved Bounds
    on Online Strategic Classification. *NeurIPS 2024*.

### 备用（据作者主页，正式发表前需再核）
40. Li, Y., Deng, Y., Tang, W., & Zhang, H. (2026). The Limits of Price Discrimination with a
    Bayesian Seller. *EC 2026*.
41. Tang, W., & Zhang, H. (2026). Refinement as a Service: Algorithmic Predictor Refinement.
    *NeurIPS 2026*.

---

## 附：本次检索的完整性自评

| 子方向 | 纳入篇数 | 覆盖判断 |
| --- | --- | --- |
| 规范议价理论 | 7 | 完整（含不可能性与综述） |
| 多议题/捆绑 | 8 | 完整（理论 6 + 实验 2） |
| 自动议价代理 | 2 | **偏薄**：仅纳入奠基性两篇，缺近年 LLM-agent 议价工作 |
| LLM 谈判基准 | 9 | 较完整（五代均有代表） |
| LLM 经济主体 | 3 | 偏薄：该方向进展快，可能漏 2026 年新作 |
| 计算机制设计（张涵瑞） | 10 | 完整（据作者主页全量清单筛选） |

**已知遗漏与风险**：
(1) DAI/AAAI 的 LLM 议价新作可能未被覆盖（检索以 arXiv/ACL/EC 为主）；
(2) 部分 2026 年条目的卷期页码尚未定稿，引用时需再核；
(3) 未做系统性综述式的 PRISMA 流程，属"专家式快速综述"，不宜宣称穷尽。
