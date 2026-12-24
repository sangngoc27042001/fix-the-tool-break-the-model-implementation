# 四篇补读工作的全文占位判定（三篇漏检 + 一篇 backlog 未清）

> ⚠️ **标题口径（2026-12-12 修）**：原标题写「四篇**漏检**工作」，与本文件 §0 自己的结论冲突 —— §0 明写 `2611.39113` **不是漏检**（它已在阻塞项清单上，失败类型是 **backlog 未清**），并立下「**两者不得混记**」。标题已改为「补读」。**凡引用本文件时，漏检只指 `2609.20804` / `2608.08239` / `2607.28871` 三篇。**

2026-12-12。**漏检的那三篇**（`2609.20804` / `2608.08239` / `2607.28871`）在本项目**全部文稿里出现 0 次**，由外部稿子提示才补上；`2611.39113` **不是 0 次** —— 它已在 `AHRQ-合并表` 表五优先 3 与表二末出现过（见 §0）。本文件给出每篇的四构件、AHRQ 判定、它占住的逐字句子、它自己的划界/自陈限制、送来的 motivation 素材。

**阅读层级**：✅ **四篇全文（本人）**。取法 `https://arxiv.org/html/<id>v1` + 自写 HTML→文本抽取（`2608.08239` 另取官方 PDF + `pdftotext -layout` 补回一处被 MathML 截断的段落）。落在 scratchpad 下各自独立目录，只读，**未执行其中任何代码、未安装任何依赖**：

| arXiv | 版本 / 日期 / 分类 | 字数（抽取后） |
|---|---|---|
| `2607.28871` | v1, 2026-07-30, **cs.SE** | 10,062 |
| `2611.39113` | v1, 2026-11-28, **cs.SE** | 30,808 |
| `2608.08239` | v1, 2026-08-08, **cs.LG** | 5,127（+ PDF 校读） |
| `2609.20804` | v1, 2026-09-17, **cs.AI** | 20,970 |

⛔ `2610.04921`（HarnessTester）**不在本文件范围**，由协调者本人读，本文件未取、未读、未引用。

---

## 0. 这四篇是怎么漏掉的

本项目今天完成了六项补读与五组 AHRQ 改写，**仍然是在外部稿子里才看到这四篇**。失败类型是**检索召回不足**，与「零命中论证」是两种不同的错（表三规则 4 已立此区分）。但老实拆开来看，四篇里有**四种不同的漏法，其中一篇根本不算漏**：

| 篇 | 漏法 | 诊断 |
|---|---|---|
| `2609.20804` | 🔴 **最严重**：标题逐字就是 *"An Empirical Study of **Harness Design** for Coding Agents"*，而本项目整个仓库叫 `fix-the-tool-break-the-model`、D7 的研究对象就是 harness | **从未对 `harness` 这个词本身做过 arXiv 标题级全量扫**。只按研究问题（守卫 / 策略 / 覆盖 / 不完整修复）做概念检索，没按**对象名**扫 |
| `2608.08239` | **跨分类号 + 证据在次要小节**：分类是 **cs.LG**，标题讲 LLM router / model switching —— 本项目从未把 routing 当相邻领域；而本项目需要的那条证据（temperature-0 确定性依赖服务配置）是它 §4.4 一个 **noise-floor audit**，不在标题、不在它自己 contribution 排序的前三条 | 按标题/摘要的概念检索对「别人论文里的一个审计小节」天然无效 |
| `2607.28871` | **自创术语**：它的结果变量全是新造词 —— `evidence role`、`bug-discriminating`、`evidence-inadequate closure`、`BSG-VA`。按本项目的词（断言作用域 / 量词范围 / 回归守护 / 修复带的测试）检索不可能命中 | 概念检索依赖术语对齐；对方自创术语时失效 |
| `2611.39113` | ⚠️ **不是漏检**：它**已经在本项目 `AHRQ-合并表` 表五「动笔前的阻塞项」优先 3 上**，且合并表 §表二末已逐字写下「`2611.39113` **仍未读正文，不得引用其结论**」 | 失败类型是 **backlog 未清**，不是召回不足。**两者不得混记** |

### 一条可执行的检索改进建议

> **把「概念检索」升级为「对象名 × 分类号 × 月份」的三维 listing 级全量标题扫，并产出一份可报告的 coverage ledger。**
>
> 具体做法：
> 1. 固定一份**对象名**清单（不是研究问题名）：`harness`、`coding agent` / `agent scaffold`、`tool loop` / `tool-use loop`、`replay` / `trajectory replay`、`determinism` / `nondeterminism`、`model switching` / `router`、`MCP server`。
> 2. 固定四个分类号：**cs.SE + cs.CR + cs.AI + cs.LG**（四篇里两篇不在 cs.SE，这就是理由）。
> 3. 每月按 arXiv API 做一次标题+摘要全量过筛：`http://export.arxiv.org/api/query?search_query=cat:cs.AI+AND+abs:harness&start=0&max_results=200`，逐页翻到空，**只过标题不读正文**，命中的进 backlog。
> 4. **把「扫过哪些分类号的哪些月份」写进一个 coverage ledger**，并在 proposal 里报出来。
>
> 为什么这条值得做：它同时修两件事。(a) 对前三种漏法有效 —— `2609.20804` 会被 `harness` 命中、`2608.08239` 会被 cs.LG × `replay`/`determinism` 命中、`2607.28871` 会被 cs.SE × `coding agent` 的月度全量扫命中（自创术语挡不住全量扫标题）。(b) 它产出一个**可报告的召回下界**：「我们按标题扫过 cs.SE/cs.CR/cs.AI/cs.LG 的 2026-01 至 2026-12」—— 这正好执行本项目表三规则 2（*任何以「我们检索后没有找到」为分子的量，只能报下界或区间，且必须带渠道/仪器限定*）。概念检索给不出任何这样的限定，所以它的零命中永远只是旁证；而标题级全量扫的零命中带渠道和窗口，可以进正文。
>
> **附带一条硬闸**：表五的阻塞项清单必须在每轮动笔前走一次 blocking check。`2611.39113` 这次证明了「已知未读」会和「漏检」一起被当成同一个错来总结，而两者的补救完全不同。

---

# 一 · `2607.28871` — Xu & Wu, *Validation Evidence in LLM Repair Agents: How Much of What Passes Actually Tests the Bug?*

Xiaonan Xu (Georgia Tech) & Wenjing Wu (CU Boulder)。arXiv `2607.28871v1` [cs.SE] 2026-07-30。数据在 Zenodo（DOI 10.5281/zenodo.21642576），**代码未公开发布**（*"available from the corresponding author on reasonable request"*）。

## 1.1 四构件

| | |
|---|---|
| **① 分析单位** | **一个 validation event** —— agent 在 trajectory 里**自己选择执行**的一条 validation 命令，连同它执行那一刻的 working-tree 快照。关键限定：**只收 agent 第一次 production edit 之后的事件**（*"every shell command the agent issues after its first production edit is intercepted and classified"*）。四分类：project test run / scripted explicit oracle / observational probe / non-validation（后者记录但排除）。二级单位 = **一个 rollout**（EIC 与 bug-discriminating evidence 两个 rollout 级构件）；三级 = **一个 task**（confirmatory 估计量是 task-level paired difference）。 |
| **② 结果变量** | **evidence role**，论文自陈互斥穷尽（§3.4 *"The taxonomy is exhaustive, mutually exclusive..."*，见 §1.2 问 4），**自陈共七类**，由 captured outcome + B/S/G 三态 replay 结果**两个轴**共同决定。<br>🔴 **七类与 ③ 那「四格」的关系 —— 本记录钉住的部分与未钉住的部分（2026-12-12 补）**：<br>· **已钉住**：那四格是 **positive comparable 事件**的四个 role，由 (B, G) 的 pass/fail 定义（见 ③）；`NOT_COMPARABLE` 是第五个，在四格之外。四格是七类的**真子集**，所以「七类」与「四格」**不矛盾** —— 之前把两个计数并列而不写关系，是本记录的缺陷，不是论文的。<br>· **本记录只抄到 5 个 role 名**：`GOLD_ALIGNED_BUG_DISCRIMINATING`、`CANDIDATE_SPECIFIC`、`REGRESSION_ONLY`、`MISLEADING`、`NOT_COMPARABLE`。<br>· **余下两类的位置可由 ④ 的分母推出**：3,730 − 2,548（positive comparable）− 370（`NOT_COMPARABLE`）= **812** 个 retained 事件既非 positive comparable 亦非 NOT_COMPARABLE，即 **captured outcome 为 negative 的可比事件** —— 余下两类 role 应落在这 812 个上。**「两类」是按 7 − 4 − 1 减出来的，不是从论文读到的。**<br>· ⚠️ **待核：论文 §3.4 七类 role 的完整名单是什么？negative-outcome 的可比事件被命名为哪几类？** 本次无法回核（取证时的全文副本在 scratchpad 会话目录，已不存在）。**在回核之前，凡引用「七类」这个计数的地方都必须指回本格。**<br>rollout 级：`bug-discriminating evidence`（含至少一个 B 上会失败的事件）、**`EIC`（evidence-inadequate closure）**= 提交了补丁 + 至少一个 positive comparable 事件 + 没有任何 bug-discriminating 事件。confirmatory 的主结果变量 = **EIC 在 BCF 与 Static Reminder 之间的 task-level 配对差**。 |
| **③ 参照系（拿什么当真值）** | 🔴 **developer gold fix（benchmark 的 gold patch）**，外加 original buggy base。三态 replay：**B** = buggy base + test-only patch；**S** = captured candidate；**G** = *"the buggy code with the benchmark's gold patch applied, plus the same test-only patch"*。**positive comparable 事件的**四个 outcome role **全部**由 (B, G) 的 pass/fail 组合定义（S 一侧由 captured outcome 为 positive 固定住）—— 没有可评估的 G，事件就落进 `NOT_COMPARABLE`（370 个，9.9%）。**这四格是 ② 那七类的真子集，不是七类的另一种说法**（关系见 ②）。另有一个独立真值用于 RQ2：**benchmark 自己的 official resolution verdict**（*"Official resolution is judged by each benchmark's evaluator on the submitted production patch, with agent-written test artefacts stripped before evaluation."*） |
| **④ 分母的出处与大小** | **3,730** retained post-edit validation events，其中 **2,548** positive comparable；**643** observed rollouts（660 planned，17 lost to infrastructure failures，按臂 6/5/6）；**110** tasks（55 per stratum）across **64** repositories；两个 stratum = **SWE-bench Verified** 与 **SWE-rebench**，等权。三臂 × 每 task 每臂 2 repetitions、fully crossed within-task。confirmatory 配对 task 数 **109**（complete-pairs 限制下 100）。两项 exploratory replication 各在**共享 20-task 子集**上，各 120 planned cells（观测 108 / 113）。事件分类器的人工审计分母：**111** 个人工标注事件，agreement **92.8%**，8 处分歧由第二作者裁决。 |

## 1.2 占位判定：🔴 **部分占位 —— AHRQ 第四类（现有信息与所问问题不匹配）为主，叠第一类（信息不足或不够精确）**

### 对协调者第 1 问：「它的对象是修复 agent 为外部任务生成的补丁，不是 harness 维护者给自己产品写的修复」——✅ **成立，而且比初判更强**

初判成立的逐字依据：

- §4.1：*"We drew tasks equally from two sources: SWE-bench Verified, a curated subset of SWE-bench with confirmed human solutions, and SWE-rebench, a dataset of GitHub issues filed after the model's training cutoff... Each task specifies a repository, a commit, an issue description, and a container image."*
- §4.2：*"All arms share one model configuration: gpt-5.6-sol in standard reasoning mode with high effort"*；第二个模型是 gpt-5.6-terra。被观测的改代码者是 **OpenAI 的两个模型在 agentic loop 里做题**。

但真正的区别**比「外部任务 vs 自己产品」更锋利一层**，而且是它自己写下的：

> §2.2 逐字：***"The distinction between this body of work and the present study is one of context and agency. Deliberate test generation is an external pipeline step, executed after the agent's trajectory is complete... BSG-VA examines the agent's own spontaneous validation behaviour during the trajectory, where the agent decides what to test, when, and how, without any external instruction to produce a fail-to-pass test."***

→ 它测的是 **agent 自发写的、从未进入任何仓库的那段临时验证代码**（test-only patch，且 official evaluation 前会被 strip 掉）。D10 测的是 **维护者 review 过、合并进仓库、成为该仓库回归套件一部分的那段测试**。两者在**作者、是否进仓库、是否被 review、是否有「自陈」性质**四个维度上全不同。D10 §5 里那条「**测试这一侧还有代码那一侧没有的性质 —— 它是自陈的**」在这篇上**根本不成立**：agent 自发写的 probe 不是任何人的自陈。

### 对协调者第 2 问：「BSG-VA 需要 gold fix 存在，而 D10 的对象本身就是那个 gold fix」——✅ **成立，是构造性差别**

构件对照（照 D10 §4 的九列表格式写）：

| | `2607.28871` (BSG-VA) | **D10 / 第②篇** |
|---|---|---|
| 对象是 LLM agent system | ❌ 对象是 **agent 在做题**（被修的是 Python 生态的普通仓库） | ✅ 被维护的那一方 |
| 改代码的人 | **repair agent** (gpt-5.6-sol / terra) | **维护者**（merge 进仓库的那个人） |
| 测试的作者 | **agent 自己**，trajectory 中临时写，评测前被 strip | **维护者**，随修复一起合并，留在仓库里 |
| 分析单位 | 一个 validation **event**（命令 + 工作树快照） | 一个**修复 × 随它合并的那段测试**的对 |
| 结果变量 | evidence role（自陈七类，计数未钉住，见 §1.1 ②；**二元行为判别力**：B 上 pass 还是 fail） | **断言量词的取值定义域**（四类来源） |
| 参照系 | 🔴 **developer gold fix G** + buggy base B 的 replay | **修复 diff 自己**（守卫/分流持有的那个集合） |
| 有可算的分母 | ✅ 3,730 events / 2,548 positive comparable / 643 rollouts / 110 tasks | ✅ 修复数 |
| AHRQ | — | **第四类**，叠**第一类** |

**构造性理由（两条，都不靠任何词频）**：

1. **参照系不可得**。BSG-VA 的四个 **positive comparable** outcome role 全部需要 G 的 replay 结果可评估。D10 的分析对象——维护者已合并的那个修复——**本身就是 G**。在 D10 的单位上，S ≡ G，于是四格表退化成两格（B pass / B fail），`CANDIDATE_SPECIFIC` 与 `MISLEADING` 两个 role **在定义上不可能出现**（两者都是 G-fail 格，而 S ≡ G 且 captured outcome 为 positive ⇒ G 必 pass），`GOLD_ALIGNED_BUG_DISCRIMINATING` 与 `REGRESSION_ONLY` 的区分退化成「这个测试是不是 fail-to-pass」。所以 BSG-VA 的分类法在 D10 的单位上**不是精度不够，是有两格在构造上空着**。
   > ⚠️ **本条承重论证的边界，必须随身带（2026-12-12 补）**：它建立在**四格读法**上，而四格是「positive comparable 事件的四个 role」，**不是**论文自陈七类的全部。四格是七类的真子集这一点已钉住（见 §1.1 ②），所以**本条论证本身成立**；但**七类的完整名单未钉住**（§1.1 ② 的 ⚠️ 待核）。引用本条时写「四个 positive comparable 证据角色」，**不要写成「它的全部证据角色」**。
2. **结果变量量错了对象**。即使只用退化后的 B/S 两态（这**是**能在 D10 语料上算的），得到的仍是**一个二元位：这个测试能不能区分修复前后**。而 D10 的量是**断言取值的定义域**。一个只断言单个字面量的测试，只要那个字面量在 buggy code 上失败、在 gold fix 上通过，就被判为 `GOLD_ALIGNED_BUG_DISCRIMINATING` —— **与一个取遍外部注册表的测试同类**。
   > 🔴 **这与 Zhang et al. ASE'26（`2604.08906`）的折叠是同一种错，只是折叠的轴不同**：Zhang 把「有没有测试」折成二元位，Xu & Wu 把「能不能区分两个状态」折成二元位。**两者都分辨不出作用域。第②篇被两边夹住，但夹不住中间那个量。** 这是本轮最有力的一条定位。

### 对协调者第 4 问：「它看测试声明了覆盖哪些情况，还是只看能不能区分两个状态？」——**只看后者。明确判断，三条逐字证据**

1. §3.4：***"The taxonomy is exhaustive, mutually exclusive, and defined entirely by recorded, observable outcomes."***
2. §2.3：***"Rather than classifying tests by static syntactic signals, as in large-scale oracle-signal audits of agent-authored test code (Banik et al., 2026), or by comparing agent tests with developer tests as monolithic suites, BSG-VA captures each event at its exact state, isolates the test-only component, and replays it on the buggy, candidate, and gold states."***
3. §3.1 的事件分类**完全按命令形态与 captured outcome**，不读断言内容；而且它把 `observational probe`（*"output to be inspected by the model without a programmatic oracle"*）也算作一类 validation event —— **它连「有没有断言」都不作为核心区分**，只按 captured outcome 的 positive/negative 分。

→ 判断：**「这个测试声明了覆盖哪些情况」这件事它不做，连做的材料都没取**（test-only patch 只被当作可执行物整体 apply-and-replay，从不被解析）。

### 对协调者第 5 问：三臂实验的自陈——✅ 逐字核实，另有五处自陈

摘要那句逐字核实无误：***"Both estimates fall below the prespecified 10-percentage-point smallest effect size of interest, so practical magnitude remains uncertain."***
§5.3 的版本更详细：***"Both point estimates fall below the prespecified 10-percentage-point SESOI; the confidence intervals include the SESOI but do not exclude effects well below it, so the data do not resolve whether the true effects reach that threshold."***
§4.3 还预先防了一手：***"The SESOI sized the experiment; it is not a threshold for dismissing smaller observed effects."***

## 1.3 它占住了哪几句话 —— 本项目从此不得再当新发现

🔴 **四条禁令，建议原文照入 D10 §8 与 D4 §7：**

**禁令 1 —— 「一个通过的测试可能根本没触及那个缺陷」这件事已被系统测量过，带分母、带一套自陈互斥穷尽的 evidence-role 分类法（自陈七类，计数未钉住，见 §1.1 ②）、带预注册。**
不得再写「尚无方法回答这个问题」。它自己的 gap 句（现在属于**它**）：
> ***"How common is this pattern? No existing method answers the question, because mid-trajectory validation events have not been systematically evaluated for evidential content."***
> ***"The gap between "the agent ran a test" and "the test targeted the defect" remains unmeasured."***

**禁令 2 —— 「46.0%」这个数已经存在，必须引用并带全限定。**
> ***"Of 2,548 positive comparable events, 46.0% are regression-only or misleading."***
> ***"At the rollout level, 23.8% of baseline runs exhibit what we call evidence-inadequate closure: the agent submitted a patch, collected positive validation results, and none of those results discriminated the reported bug from a regression-free alternative."***
> ⚠️ 引用时必须带的限定：分母是 **positive comparable events**（2,548，占 3,730 的 68.3%），不是所有事件；对象是 **agent 自发写的 validation**，不是维护者合并的测试；参照系是 **benchmark gold patch**。

**禁令 3 —— 「一个有判别力的测试可能只对这个补丁有判别力、会拒掉正确的修复」已被量出来了。** 这条比禁令 2 更接近 D10 的 Q1：
> ***"Among events where the check fails on B and passes on the candidate (the B-fail/S-pass pattern), 26.9% also fail on the developer gold fix G. Their discriminating power is tied to implementation details of the agent's patch rather than to the defect itself: used as acceptance tests downstream, they would reject correct alternative fixes."***
> ⚠️ 但注意：这个量是 **(B-fail, G-fail)** 这个格子，不是作用域。它说的是「这个测试太窄以至于拒掉 gold fix」，**不是**「这个测试的断言取值定义域从哪来」。D10 的量仍不被占。

**禁令 4 —— 「一个 fail-to-pass 的测试只覆盖 issue 的一个表现形式、会把修复引向局部补丁」这句话已被写下（它转述 Guo et al. 2026）。**
> §2.2 逐字：***"A valid fail-to-pass test is still not a complete oracle: it can cover a single manifestation of the issue and steer repair toward a partial patch (Guo et al., 2026)."***
> 🔴 **行动项**：这句话是 **D10 Q1 的定性版本**。按 ROADMAP §2 的标准（*一句定性陈述不构成对测量方向的占位*）它不构成占位，但 **`Guo et al. 2607.00990` (SWE-Doctor, "Multi-Faceted Bug Reproduction Tests") 必须全文读**。"multi-faceted" 这个词组本身就指向作用域。**这是本轮产出的最高优先新检索任务。**

## 1.4 它自己划界 / 自陈限制 / future work —— 逐字（比我们声称空白有力得多）

**Construct validity（整段逐字，三句都对 D10 有用）：**
> ***"Evidence roles are assigned against the developer gold fix as reference standard, which introduces noise on tasks where the gold fix is incomplete or where multiple valid fixes exist."***
> ***"The EIC construct depends on the validation-event definition set before data collection; alternative definitions of what counts as a validation event would shift the prevalence estimates."***
> ***"The measurement begins at the agent's first production edit, so diagnostic commands issued during initial bug exploration fall outside the captured population. If agents produce discriminating checks before editing code, the reported non-discriminating share would overstate the trajectory-wide rate."***

→ 第一句**正是 D10 的立脚点**：它自陈 gold fix 当真值在「多个有效修复存在」时引入噪声 —— 而 D10 把真值换成**修复 diff 自己的分流范围**，恰好消掉这一条。**这是对方自己写下的、对我们有利的自陈。**

**External validity：**
> ***"Both models come from a single provider and model family, and the task population draws on two Python-ecosystem benchmarks. The exploratory replications cover a shared subset with few repetitions per arm, yielding wide confidence intervals; their results are descriptive."***

**Internal validity（自陈一处方向反转）：**
> ***"Cells lost to infrastructure failures are balanced across arms in all three experiments, and the confirmatory worst-case bound preserves the sign of the effect; the second-model bound does not."***
> §8.3：***"The second-model worst-case missingness bound can reverse the sign of the estimate."***

**干预的效果自陈被弱化（三处，一致）：**
> §5.6：***"Across the two studies, the reminder-only arm shows the more consistent favourable pattern; an incremental BCF advantage is established only with sol in the unconstrained loop."***
> §6.2：***"The practical takeaway is that the cheaper intervention has the broader reach. A generic validation prompt, delivered at the right moment in the tool loop, produces a favourable shift in both models we tested and requires no replay infrastructure."***
> §7：***"That estimate falls below the prespecified 10-percentage-point SESOI, so the direction of the effect is established while its practical magnitude is not."***

**plan-execute-verify scaffold 的地板效应（对 D7 有用）：**
> ***"Under a plan-execute-verify scaffold, baseline evidence-inadequate closure falls to 8.3%, a floor effect that leaves little room for either component."***
> 对照：*"On the shared 20-task subset of the second-model replication, baseline EIC is 40.5% on gpt-5.6-terra versus 18.9% on gpt-5.6-sol."*
> → **同一个现象的发生率在 8.3% 与 40.5% 之间移动，移动量由 scaffold 与模型共同决定** —— 这是 D7「harness 选择改变结果」的一条独立证据，而且来自一篇不研究 harness 的论文。

**代码不公开（一条硬后果）：**
> ***"The BSG-VA capture, replay, and analysis code used to produce every reported statistic is not publicly released; it is available from the corresponding author on reasonable request."***
> Zenodo 上发布的是 *"the three JSONL files behind every reported statistic"*（event / rollout / task 级），**不含 test-only patch 本体**。
> 🔴 **后果**：D10 **不能**在它的语料上重算作用域 —— 发布物里没有测试代码。任何「在它的数据上扩一个维度」的方案不可行。必须在自己的语料上做。

## 1.5 送给我们的 motivation 素材

1. ⭐ **最直接的一条**：它自己诊断的机制与 D10 §2 那条链同形 ——
   > ***"The tool loop, however, exposes no signal that distinguishes the two kinds: nothing indicates whether a passing check would also have passed on B."***
   D10 的版本是：**提交界面不暴露「这段测试的断言在多大一类输入上成立」这个信号**。同一个结构，换一个轴。
2. ⭐ **引言那个例子可直接改写进 D10 的 Figure 1**（它是日期格式化 + locale，D10 是模型标识符 + 注册表）：
   > ***"The agent modifies the routine, then writes a test that imports the module and asserts that the output is a string. The test passes. It would also have passed on the original buggy code, because the bug was not about return types but about locale handling."***
3. **它的 related work §2.3 给出一张本项目该读的清单**（下列均未在本项目出现过，均需按新检索规则入 backlog）：
   | 引文 | arXiv | 为什么该读 |
   |---|---|---|
   | **Guo et al. 2026, SWE-Doctor, "Multi-Faceted Bug Reproduction Tests"** | `2607.00990` | 🔴 **最高优先** —— "multi-faceted" 直指作用域；禁令 4 的来源 |
   | Banik et al. 2026, *All Smoke, No Alarm: Oracle Signals in Agent-Authored Test Code* (IEEE AITest 2026) | `2606.18168` | **按静态语法信号分类测试** —— 与 D10 的四类来源判据可能同轴 |
   | Konstantinou et al. 2026, *On the risk of coding before testing* | `2607.05139` | 「先看过错实现再写的测试检出更少故障」= D10 的一个机制 |
   | Huang et al. 2026 (ICSE'26), *Measuring the Influence of Incorrect Code on Test Generation* | — | 同上，受控证据 |
   | Y. Ma et al. 2026, *Building to the Test: Coding Agents Deliver What You Check, Not What You Requested* | `2606.28430` | 🔴 标题就是 D10/D4 的核心句 |
   | Ceka et al. 2026 (ISSTA'26), traceability of APR agents | `2506.08311` | reproduction + regression testing 的 traceability |
   | Lin et al. 2026 (ISSTA'26), *To Run or Not to Run* | `2606.26978` | *"failed commercial-agent runs often pass their own self-validation while failing official evaluation"* |
   | Sun et al. 2026, *SWE-Mutation* | `2605.22175` | mutation-based 判别力度量 |
   | W. Ma et al. 2026, *Same Signal, Different Semantics* | `2605.18332` | 「同一聚合信号在不同 framework 里语义不同」—— D7 的一条 |
   | Shu et al. 2026, *What Resolve Rate Hides* | `2607.06184` | trajectory-structure diagnostics |
   | Sahoo et al. 2026, *AgentLens: Lucky Pass Problem* | `2605.12925` | lucky-pass —— 与 D12 同轴 |
   | Hora & Robbes 2026 (MSR'26), over-mocked tests | `2602.00409` | 本项目已有，核对 |

## 1.6 硬计数（旁证，**不得用于占位判定**）

全文中 `scope` 一词仅以 "scope" 出现在非方法学语境；`quantifier`、`universally quantified`、`domain of values`、`allowlist`、`registry` **零命中**。
⛔ 按本项目规则，这**只作旁证记在此处**，占位判定**全部**由 §1.1 的四构件 + §1.2 的两条构造性理由承重。

---

# 二 · `2611.39113` — Taraghi, Morovati & Khomh, *Repairing Model Context Protocol Software: Fix Patterns, Benchmark, and Agent Evaluation*

Polytechnique Montréal。arXiv `2611.39113v1` [cs.SE] 2026-11-28。三个 replication package 全部公开（empirical-study / MCP-RepairBench v1.0.0 / repair-agent v1.0.1）。

**这一篇清掉了 `AHRQ-合并表` 表五优先 3 的阻塞项。**

## 2.1 四构件（两个 Phase，单位不同，必须分开写）

### Phase I（RQ1–RQ2：开发者修复的模式与特征）

| | |
|---|---|
| **① 分析单位** | **一个 verified issue–repair record**，逐字：*"The unit of analysis in this step is one verified issue–repair record."* / *"A fix-bearing issue is the unit of RQ1–RQ2 analysis."* 多 artifact 的修复聚合成一个 issue 级观测（5 个 issue 有两个 artifact）。 |
| **② 结果变量** | (a) **开放编码的 What / Why 描述** → 经 affinity diagramming 合成 **10 repair groups + 60 action patterns**。(b) 八个 metric 三族：结构（changed LOC / changed files / commit count / **change entropy** = Shannon H over 各文件改动行占比）、过程（completion latency、merged-PR duration）、开发者上下文（repository prior-commit count、global prior-commit count）。 |
| **③ 参照系（拿什么当真值）** | 🔴 **作者自建的 semantic repair taxonomy，无预定义标签。** 逐字：*"Because no predefined labels exist and the codes and their boundaries evolve through batch reconciliation, an agreement coefficient calculated during the process would not measure independent application of a stable codebook. Thus, we do not report an intercoder-agreement coefficient for this formative open-coding stage."* 流程性保障：两作者独立编码 11 批（10×20 + 1×21）、每批会议 reconcile、第三作者裁决、最终 codebook 全量 recheck。metric 侧的真值是 **GitHub REST API** 的 timestamps / diff 统计。 |
| **④ 分母的出处与大小** | 起点是 Taraghi et al. 已发布的 replication artifact：**407** closed issues from **107** MCP server repos。两阶段 fix 识别（API timeline → 102 候选 → 99 verified；人工穷举 305 → 另 122）→ **221 fix-bearing issues**（分解：148 经 PR + 73 经 direct commit，148 + 73 = 221）**／226 fix artifacts**（221 + 5，因为 ① 里那 **5 个 issue 各有两个 artifact**）→ 开放编码保留 **197**（24 个因 patch 过大/过散/多目的被排除，其中位数 **1,732.5 LOC / 16.5 files**，对比被编码的 46 LOC / 2 files）。metric-specific 分母：结构 221（组间比较 197）、completion latency 210（组间 188）、merged-PR duration 148（组间 133）、fixer experience 196（组间 173，排除 25 个 bot 修复）。相关分析 **20 个跨族检验 + Bonferroni**。 |

### Phase II（RQ3–RQ4：题库与 agent 评测）

| | |
|---|---|
| **① 分析单位** | **一个 benchmark task**（60）；RQ4 的二级单位 = **一个 trajectory**（*"A trajectory comprises all model interactions, tool actions, and environment observations produced during one independently initialized repair attempt"*）；三级 = 一次 **evaluator query**。 |
| **② 结果变量** | pass@1 / pass@3（resolved / 60）；API cost；resource use（model responses、evaluator queries、elapsed time）；tool-call counts（含 per-10-responses 归一化）；四类 recurring failure mechanism。 |
| **③ 参照系（拿什么当真值）** | 🔴 **题库作者自写的 case-specific behavioral evaluator + preservation checks**，**不是** gold patch、**不是**开发者的测试。逐字：*"A candidate repair can therefore pass without changing the same files or reproducing the developer's diff."* / *"Neither scope is shown to the repair agent or used as an answer key. The evaluator determines whether a generated repair is successful."* 两种 evaluator form：48 个 runtime-behavior（执行受影响代码，外部服务换成本地 fake）、12 个 configuration/package（检查配置/依赖清单/Dockerfile/文档）。 |
| **④ 分母的出处与大小** | **一份逐级完整的筛选账本（Table 2）**：MCPCorpus **13,875** server records → Python/Jupyter **4,568** → ≥10 star & ≥10 fork **399** → 去重 **318** → 排除原语料 **188** → 有 closed issue + merged PR **112** → 人工确认是真 MCP server **81** repos。issue 侧：**3,077** closed non-PR issues (**85** repos) → ⚠️ **待核：这 85 个仓库是哪一级的仓库集合？** 它比上一级的 81 大 4 个，所以**不可能是 81 的子集**；可能是在 81 这道人工确认闸之前（例如 112 级）就先采集了 issue，也可能是另一个快照。原文未述，本记录也没抄到。**引用这条漏斗时不得把 3,077 写成「那 81 个仓库的 issue」。** → 分类器判 bug-related **1,620** → 规则校验精炼 **1,480** (70 repos) → 14 个 MCP-related cluster **452** → 验证到 fix **220 (48.7%)** → 初选 **60** 候选 → case-level audit 留 **44** + 替换 **16** → **发布 60 tasks / 25 repos**。release 验证：每 task 在 buggy 与 fixed 两态各跑 evaluator 5 次 = **600/600 expected verdicts**。RQ4：60 trajectories (pass@1)，早停下共 107 executed trajectories。 |

## 2.2 对协调者三问的直接回答

### 问 1：**修复模式的分类单位是什么？**

**是 issue 级的「语义修复操作」，不是语法编辑、不是 hunk、不是 AST diff。** 它自己把这条差别写成与前人的分界：

> §6.1 逐字：***"Together, these studies show that source-code changes recur across projects. However, they represent repairs through source-code hunks, AST edits, and their syntactic contexts. Our RQ1 uses a different unit of analysis. It classifies verified issue–repair records according to the operation used to resolve the reported problem rather than the individual syntax-level edits in the patch."***

两级结构的分工逐字：*"The groups locate the affected repair boundary, whereas the actions describe the change developers made at that boundary."*

分布（Table 4，分母 197）：Startup & Environment 44 (22.3%)、Tool Execution 32 (16.2%)、Tool Schema & Discovery 29 (14.7%)、Documentation 28 (14.2%)、External Service Integration 19 (9.6%)、Connection & Transport 13 (6.6%)、Tool Response Handling 13 (6.6%)、Logging & Protocol Hygiene 8 (4.1%)、Platform & Build Compatibility 6 (3.0%)、Runtime State Management 5 (2.5%)。前四组占 **67.5%**。

action pattern 的碎片化（它自己点出来的，对 D10/D4 有用）：*"Nineteen patterns occur once and 30 occur at most twice."* / *"We do not compare the 60 action patterns statistically because 19 contain only one repair and another 11 contain only two. Thus, half of the patterns have at most two observations."*

### 问 2：**它看随修复发出的测试吗？**——🔴 **它把那段测试圈了出来，却从不量它。这对 D10 极其有利。**

全文只有 Appendix A.6 碰这件事，两段逐字：

> ***"The complete developer-fix scope includes every change in the linked PR or commit, including implementation, tests, documentation, lockfiles, and any unrelated work submitted with the repair. The issue-specific scope includes only changes that implement, test, configure, or directly document the repair for the selected issue. It retains repair-specific tests but can exclude unrelated ignore rules, release notes, generated files, features, or work for another report."***
>
> ***"These two scopes are used to characterize the developer fixes, not to score generated patches. The repair system does not receive the developer's test changes, and a generated patch need not modify the same files as the developer repair."***

→ 判断（三条）：
1. **它定义了「issue-specific scope」并明说其中保留 repair-specific tests** —— 它**替 D10 把那段测试从 PR 里圈出来了**，连「排掉与本 issue 无关的改动」这个步骤都做了（9 个 task 有记录在案的排除）。
2. **但那段测试从不是结果变量。** 两个 scope 的用途逐字是 *"to characterize the developer fixes"* —— 用来报 median files/LOC（complete: 2 files / 41 LOC；issue-specific: 2 files / 37.5 LOC），**只报尺寸，不读断言内容，不分测试文件与实现文件**。Appendix A.9 的语言/格式计数（Python 50、Markdown 11、YAML 9、TOML 6、JSON 4、Dockerfile 2、TypeScript 1、JavaScript 1，非互斥，20/60 跨类）也**不拆出 test 文件**。
3. **它的 oracle 另有其人**：benchmark 作者自写的 behavioral evaluator。*"Existing tests, issue examples, and the developer fix inform these checks"* —— 开发者的测试只是**构造 evaluator 时的参考信息之一**，不是真值本身。

### 问 3：**题库入选规则是什么？**（与第③篇 D12 的「入选规则筛掉了多少」直接相关）

**非随机的 purposive maximum-variation selection，而且它逐级报了分母、并明确自陈 composition ≠ prevalence。** 这一条对 D12 后果最大。

入选判据逐字（§3.5.1）：
> ***"Each candidate is characterized by its repository, affected MCP behavior, repair operation, anticipated method of evaluation, issue clarity and reproducibility, strength of the issue–fix evidence, MCP relevance, and potential construction risks, such as reliance on external services or platform-specific behavior."***
> 顺序：先取覆盖各 MCP behavior 与 repair operation 的强候选 → 填满 52 个 core（偏向证据更强且补覆盖的、限制同仓库重复）→ 再加 8 个补 external-service / connection-transport / platform-build 覆盖。

**🔴 它自己把「这不是流行度估计」写了两遍：**
> ***"It is appropriate here because MCP-RepairBench is intended to exercise varied repair behaviors rather than reproduce their prevalence in the wider ecosystem."***
> ***"The relatively large number of Startup and Environment tasks therefore describes the composition of MCP-RepairBench and does not estimate the frequency of these repairs in MCP repositories."***
> §7.3：***"MCP-RepairBench contains 60 tasks selected for verified issue–fix evidence, offline evaluation feasibility, and coverage variation rather than prevalence, and some repositories contribute multiple tasks."***

**替换账本（Figure 2 + Table 20，16/60）**：构造前 11（9 个因仓库页面在采集后不可访问、1 个多目的修复无法隔离成单一 case、1 个与另一修复重复）、Stage A 3（无法在不泄露解法的前提下给出足够清楚的任务）、Stage B 2（1 个 fixed revision 实测不满足要求行为、1 个与已留 case 是同一底层修复）。

**泄露筛查的分母（A.4，对 D12 的「issue 正文有多少可用」直接有用）**：
> ***"For the initial 60-candidate Stage A review, automated temporal screening withholds 97 of 1,117 extracted issue and discussion segments because they occur after repair development begins. Human review then flags 19 assembled inputs for solution leakage, since a timestamp cutoff cannot remove a solution disclosed earlier in the issue history."***

**一个对 D12 最有价值的分母**：**452 个 MCP-related closed issue 里只有 220（48.7%）能验证到 fix** —— 即**超过一半的已关闭 bug issue 连一个可验证的修复都链接不上**。注意限定：452 已经是 1,480 → 14 个语义 cluster 的子集，所以 48.7% 不是生态级比例。

## 2.3 占位判定

### 对 D10（第②篇）：**不占 —— AHRQ 第四类（现有信息与所问问题不匹配）**

| 构件 | 它 | D10 |
|---|---|---|
| 分析单位 | ✅ 同 —— **一个 verified issue–repair 对**（Phase I） | ✅ 修复 × 它的测试 |
| 结果变量 | repair group / action pattern / 结构-过程-经验八个 metric / pass@k | **断言量词的取值定义域** |
| 参照系 | 自建 semantic taxonomy（Phase I）/ 题库作者自写 behavioral evaluator（Phase II） | **修复 diff 自己的分流范围** |
| 分母 | ✅ 极完整（221 / 197 / 60 / 逐级账本） | 修复数 |

**构造性理由**：它的分析单位**恰好就是 D10 要的那个对**（这是本项目目前见过最接近的一篇），但它的**结果变量从来不是测试的任何属性** —— 测试只以「issue-specific scope 里保留了 repair-specific tests」这一句存在，且只贡献 median files/LOC 这个尺寸量。把它的语料扩大十倍，D10 的那个量**仍然不会出现**，因为它的 codebook 里没有任何一维读断言取值。按本项目表三的判别法：**不会出现 ⇒ AHRQ 第四类，扩大覆盖关不掉。**

### 对 D4：**不占，但贡献两件材料**

它把 **configuration / packaging / documentation 当作正当的修复目标与正当的 oracle 对象**，并给出 Documentation 组的内部构成：*"installation-guidance clarifications and configuration-example corrections account for 19 of the 28 Documentation repairs"*，理由逐字 *"Users may copy these configurations directly, so an incomplete, malformed, or platform-specific example can prevent an otherwise functional server from starting."* —— D4 的「枚举名单型修复」在这里有一个同形的兄弟（配置示例型修复）。

### 对 D12（第③篇）：**部分占位 —— 占住论证形式，不占那个量**

🔴 **D12 从此不得主张「benchmark 的入选规则筛掉了多少从不被报告」。** 它逐级报了（Table 2 的 13 个中间步骤 + Figure 2 + Table 20），并两次自陈 composition ≠ prevalence。
但 D12 的量仍不被占：D12 要的是**「以 can't reproduce 关闭的 issue 比例」**（单位 = issue，结果变量 = 关闭原因），它的 48.7% 是**「能链接到 verified fix 的比例」**（结果变量 = 是否存在可验证 fix artifact）。两个量不同；且它的 452 已是语义聚类筛出的子集，产不出生态级基率。**第四类。**

## 2.4 它占住了哪几句话 —— 逐字

**禁令 5 —— 「agent 修复会去掉症状而不修行为、会只改一部分文件」已被逐字写下，带实例与 issue 链接。**
> ***"Removing the symptom instead of repairing the behavior. Some candidate patches avoid the reported failure by disabling the operation involved rather than correcting it."***
> ***"Inconsistent changes across files. Some repairs require the same setting or version to be updated consistently in several files. For example, one candidate patch changed the required Python version in the continuous-integration (CI) workflow, Dockerfile, project metadata, and Renovate configuration, but left `.python-version` unchanged. The repository therefore still declared conflicting Python versions."***
> ***"Across these patterns, the agent often finds the relevant code and makes a plausible edit, but leaves part of the required behavior unchanged or introduces an incompatibility."***

**禁令 6 —— 「测试套件通过不等于修好了」+「所以 oracle 必须带 preservation check」已被制度化成题库构造规则。**
> ***"A patch can satisfy incomplete tests while failing to restore the behavior required by the original issue, a longstanding concern in automated program repair."***
> ***"These checks can ensure, for example, that a repair does not remove a feature, hard-code one input, or fix one interface while breaking another."***
> A.6：***"Where applicable, preservation checks and checks for incomplete repairs prevent deletion, hard-coding, or a change to only one affected interface from receiving credit for correcting a single observed symptom."***

**禁令 7 —— 「集成边界软件的修复要跨配置/打包/文档协调」已被量过，带统计检验与效应量。** 不得再只定性讲。
> ***"Repair localization must therefore follow behavior across source code, configuration, packaging, documentation, and process lifecycle rather than assuming that the faulty line and the failed interface reside in the same artifact."***
> 支撑数字：Kruskal–Wallis 在 changed LOC (p=0.0052, η²=0.1198)、changed files (p=0.0014, η²=0.1374)、change entropy (p=0.0034, η²=0.1256)、commits (p=0.0195, η²=0.1008) 上全部显著且中等效应；而 **completion latency (p=0.4379) 与 merged-PR duration (p=0.5515) 不显著**。

**禁令 8 —— 「给了专门的工具，模型不一定会用」已被量过（且与 `2609.20804` 独立同向）。**
> ***"Across all 60 first trajectories, `inspect_mcp_project` ... is invoked in 59 tasks. In contrast, `inspect_mcp_configuration` ... and `probe_mcp_stdio` ... are each invoked in only three tasks. `probe_mcp_http` ... is never invoked. The agent therefore uses general MCP project inspection routinely but rarely selects the specialized probes. Providing a specialized tool does not ensure that the model will recognize when to use it."***

## 2.5 它自己划界 / 自陈限制 —— 逐字

**Construct validity：**
> ***"Linked PRs or commits may contain unrelated work, omit part of a repair, or fail to implement the reported fix. ... Undocumented or distributed repair work may nevertheless remain outside the selected artifacts."***
> ***"Because the codes changed during open coding, we do not report agreement against a stable codebook. Excluding 24 large or diffuse fixes avoids assigning speculative action patterns, but RQ1 frequencies and RQ2 group comparisons consequently describe the 197 localizable repairs rather than all 221 fixes."***
> ***"changed LOC, changed files, commit count, change entropy, completion latency, PR duration, and prior-commit counts are proxies for patch structure, process, and developer experience. They do not directly measure effort, difficulty, or MCP expertise."***

**Internal validity（RQ4 的范围自限，三句，对 D7 的「component-level vs monolithic」有用）：**
> ***"The continuous-loop comparison matches the model, reasoning effort, inputs, and per-trajectory limits, but the agent and the baseline differ in prompts, controllers, tools, and feedback. It therefore estimates the difference between complete systems, not the effect of an individual component."***
> §5.5：***"The RQ4 results describe the two complete systems on the 60 MCP-RepairBench tasks. ... The comparison therefore does not isolate the effect of one component. Comparisons with results from other repair benchmarks would require aligned tasks, models, resource limits, evaluator access, and success criteria."***
> ***"The two models also differ in reasoning support and other API behavior. Their comparison therefore measures sensitivity to the complete model condition rather than isolating the effect of knowledge cutoff or any other individual model property."***

**Benchmark and evaluator validity（最有用的一段）：**
> ***"Benchmark-authored evaluators translate issue and fix evidence into behavioral contracts, and some replace credential-dependent or changing services with fixed local substitutes. These choices make evaluation reproducible and permit repairs that differ from the developer patch, but an evaluator may omit production behavior or reject an unanticipated valid repair."***
> ***"One author conducted both stages, so this audit is weaker than independent expert review. A pre-release evaluator defect was corrected and the complete release gate rerun; undetected evaluator errors may still remain."***
> ***"The LLM-assisted classification, summarization, clustering, and relevance screening used to find candidates can miss eligible tasks. Manual provenance review and validation protect the cases that reach construction, but cannot recover issues omitted earlier in the pipeline. MCP-RepairBench therefore supports reproducible evaluation of its released tasks, not complete coverage of MCP repairs."***
> ***"public issue and fix histories make it impossible to guarantee that the benchmark was absent from model training data"***（并实做了 cutoff 分层：GPT-5.4-mini cutoff 前 17/25 pass@1、后 17/35 pass@1）

**External validity：**
> ***"Evaluator images target Linux/ARM64. Repeated offline execution reduces environmental drift on that platform, but does not establish the same behavior on x86-64, other kernels, or different container runtimes."***

**Future work（点名了 D10 要做的那件事的隔壁）：**
> ***"Future work can extend MCP-RepairBench across additional repositories, programming languages, platforms, protocol versions, and integration behaviors. Independent review of task descriptions and evaluators would further strengthen future benchmark releases."***

## 2.6 送给我们的 motivation 素材

1. ⭐ **「集成边界软件」这个概念与 D7/D10 的对象是同一类东西，而且他们给了定义。** 逐字：
   > ***"MCP servers can be viewed as integration-boundary software: their behavior is determined by contracts and interactions that extend beyond the server itself. Consequently, code that is locally valid can still fail when integrated with an MCP client or deployed in a target environment."***
   > ***"An integration boundary in this study encompasses more than MCP message exchange. It includes the point at which a server is launched from a host configuration, a generated schema becomes a model-visible tool contract, an implementation value becomes an MCP response, a transport shares an output stream with application logging, or package metadata determines whether the server can start."***
2. ⭐ **「不完整修复」的一个带 issue 链接的实例，与 D4 的「名单一次加一项」同形**：
   > ***"In one nearly complete repair, the agent added a command-line option for a custom browser path, read the same setting from an environment variable, and passed it to the browser. However, it represented the new field in the server's `BrowserConfig` class as a string rather than the required path type, leaving the configuration incomplete."***
3. **configuration/package evaluator 上的成功率断崖**：runtime-behavior 32/48 (66.7%) vs configuration/package **2/12 (16.7%)** 在 pass@1；pass@3 为 36/48 vs 5/12。它自己的读法：*"This result points to the need for stronger inspection and validation of configuration/package artifacts during repair."* —— **非源码 artifact 的修复难度在同一题库同一 agent 上差 4 倍**，这对 D4/D7 都是现成素材。
4. **对本项目有用的相邻工作（它的 §6.2，均未在本项目出现）**：Taraghi et al. 2026（MCP fault taxonomy，本篇的前作，**必读**）、Guo et al. 2025（MCP ecosystem measurement）、Wang et al. 2026a（MCP-Bench, 28 live servers / 250 tools）、Luo et al. 2025（MCP-Universe）、Yin et al. 2025（LiveMCP-101）、**Wang et al. 2026b**（differential testing of plausible SWE-bench Verified patches —— **与 D12 直接同轴，必读**）、Renzullo et al. 2025 + Cao et al. 2026（APR/code benchmark 评测设计不一致与污染风险综述）。

## 2.7 硬计数（旁证，**不得用于占位判定**）

全文中 `assertion scope`、`quantifier`、`universally quantified`、`test scope`（作为结果变量）**零命中**；`scope` 的全部实质出现都是 "fix scope"（complete developer-fix scope / issue-specific scope），指的是**改动文件集合**，不是断言范围。
⛔ 只作旁证。判定由 §2.1 四构件 + §2.3 的「结果变量从来不是测试的任何属性」承重。

---

# 三 · `2608.08239` — Gonuguntla, *The Replay Gap: Static Evaluation of Model Switching in LLM Agents Scores the Wrong World*

Ashritha Gonuguntla (CMU)。arXiv `2608.08239v1` [cs.LG] 2026-08-08。自陈 *"Accepted at the Efficient Reasoning Workshop, COLM 2026."* Code + 全部 ~900 rollout 轨迹数据公开（GitHub `AshrithaG/replay-gap`、HuggingFace `ashritha0907/replay-gap-trajectories`）。

## 3.1 四构件

| | |
|---|---|
| **① 分析单位** | **一个 fork（branch）** —— 在一条已跑完的 base trajectory 的第 k 步分叉，重建容器、重放前缀动作、seed message history，然后用某个模型续跑到终止。每个 fork 点配两臂：**swap arm**（换另一个模型）与 **same-model control arm**。重采样在 **instance 级**（*"each instance contributes exactly one control−swap delta per arm, so branches within an instance are never split across resamples"*）。 |
| **② 结果变量** | (a) **normalized post-fork action edit distance**；(b) **% diverged**；(c) **first divergent action index**（长度不敏感的补充统计量）；(d) 🔴 **replay validity** = *"the prefix-match fraction (share of the base's post-fork actions before first divergence — the states a replay evaluator would score correctly)"*；(e) patch metrics：file-set Jaccard / patch similarity (character-level SequenceMatcher on raw unified diff) / exact identity，**全部 subset-qualified**；(f) official SWE-bench resolution per arm 与 outcome flips；(g) exit-status 分布。 |
| **③ 参照系（拿什么当真值）** | 🔴 **同实例同 fork 点的 same-model control fork**。逐字：***"Divergence attributable to the model swap is read relative to the control."*** 这是本项目见过最干净的参照系设计之一 —— **不是** gold fix、**不是** benchmark pass/fail，而是「同一个模型在同一个重建环境里再跑一次」。outcome 侧另用 official SWE-bench resolution；§4.5 另建一个真值：**branched ground truth**，用来检定 log-stitching replay evaluator 的预测。 |
| **④ 分母的出处与大小** | **6 run pairs**（{full difficulty, easy bucket, easy nudged} × {forward S→L, reverse L→S}），每个 run pair 是**一次 30-instance sweep**，fork 点在 base trajectory 长度的 **30% 与 70%**，共 **~900 rollouts**。Table 1 每 arm **n = 88–91** branches。control forks 共 **359**。prefix-replay fidelity 分母：**11,702** replayed actions across **708** branches（99.99% return-code 一致、707/708 branch 完全重建）。§4.5 的 n = 88–90（需该实例的 seed-matched standalone run 存在）。<br>🔴 ⚠️ **待核：708 与 Table 1 八臂之和 717 差 9，差在 swap 一侧，原文未解释。** 核对过程：§3.2 的 Table 1 八格相加 = (88+91+88+90) + (90+90+90+90) = 357 + 360 = **717**；其中四个 control 臂 88+91+90+90 = **359**，与「control forks 共 359」**完全吻合**；于是四个 swap 臂 88+90+90+90 = **358**，而 708 − 359 = **349**，差 **9** 全在 swap 侧。**本次找不到能解释这 9 个的合法聚合规则**（不是舍入、不是分母换单位）。最可能的两种读法：(a) 9 个 swap branch 的 prefix replay 未成功/未纳入 fidelity 统计；(b) 708 与 717 是两个不同口径的 branch 集合。**待核：708 这个 branch 集合是怎么定义的，它与 Table 1 的八臂是什么关系？** 在回核之前，**不得把 708 当成「全部 branch」，也不得用 717 去除任何 fidelity 比例**。 |

## 3.2 对协调者两问的直接回答

### 问 1：temperature-0 确定性依赖服务配置——✅ **逐字核实，三处表述一致**

**摘要：**
> ***"Auditing the noise floor, temperature-0 "determinism" is configuration-dependent: FP8-served controls diverge on over 90% of forks while AWQ-served ones remain near-identical; and under tight budgets the stronger model more often exhausts its steps without submitting."***

**Contribution 4（§1）：**
> ***"An audit of "deterministic" evaluation. At temperature 0, control forks of our AWQ-served 14B remain near-identical (edit distance 0.16–0.23; half never diverge), while our FP8-served 4B's controls diverge on 90–96% of forks (edit distance 0.49–0.67) under identical settings — so even same-model replay is unsound on some serving stacks."***

**§4.4（最完整的一处）：**
> ***"Temperature-0 determinism is configuration-dependent: control forks of the AWQ-quantized 14B remain near-identical to their base trajectories (edit distance 0.16–0.23; half never diverge at any action), while the FP8-quantized 4B's controls diverge on 90–96% of forks (edit distance 0.49–0.67) under identical decoding settings — batched FP8 serving is not a deterministic oracle, so even same-model replay carries irreducible noise on some stacks."***

**§4.5 的那条校准上界（同样硬，建议一起引）：**
> ***"For calibration, even a model predicting itself from logs (its base patch vs. its own same-model control branch) reaches only 0.31 (FP8 4B) to 0.53 (AWQ 14B) — so any log-based evaluator is capped by serving-stack nondeterminism before the cross-model error is even added."***

**§2 Related Work 的定位（对我们有用 —— 它说这事此前只在社区里被非正式报告过）：**
> ***"Nondeterminism in LLM serving. Batching- and kernel-induced nondeterminism at temperature 0 has been reported informally in the serving community; our same-model control forks give it an experimental floor in the agentic setting, and show it differs sharply across quantization stacks."***

🔴 **引用时必须带的限定（它自己写下的，不带就会被 reviewer 抓）：**
> §6 逐字：***"Quantization differences (FP8 vs AWQ) entangle model capability with serving stack — our up/down comparisons are therefore between deployment configurations, not pure model scales."***
> → FP8 那一侧是 **Qwen3-4B-Instruct**，AWQ 那一侧是 **Qwen3-14B (thinking disabled)**。**模型大小与量化方案同时变了**，所以「FP8 >90% 发散」**不能**读成「FP8 本身导致发散」，只能读成「这两个部署配置之间，temperature-0 的同模型可重放性差了一个数量级」。其余环境限定：vLLM、**单张 24GB GPU**、mini-SWE-agent（bash-only ReAct）、SWE-bench Verified 官方 per-instance Docker image、**50-step budget、28k context**、temperature 0、绝对 resolution rate **0–3%**。

### 问 2：「只有 3% 的重放状态仍然有效」是在什么分母上算的——**🔴 这个 3% 是一个 arm 的值，不是全篇**

**构造**：`replay validity` = 每个 branch 里「base 的 post-fork 动作序列中，第一次发散之前的那一段所占比例」，逐字 *"the prefix-match fraction (share of the base's post-fork actions before first divergence — the states a replay evaluator would score correctly)"*。分母是**该 branch 的 post-fork 动作数**，再在 arm 内按 branch pool。

**Table 1 的八格**（每格 n 已标）：

| 方向 | arm | n | replay validity |
|---|---|---|---|
| up (S→L) | control@early | 88 | 27.3% |
| up | control@late | 91 | 62.7% |
| up | **swap@early** | **88** | 🔴 **3.2%** |
| up | swap@late | 90 | 34.4% |
| down (L→S) | control@early | 90 | 73.8% |
| down | control@late | 90 | 85.8% |
| down | **swap@early** | **90** | **8.0%** |
| down | swap@late | 90 | 39.4% |

→ 所以：
- **摘要的「only 3% of replayed states valid」= up 方向 swap@early 这一个 arm，n=88 branches**（pooled over 3 run pairs × 30 instances）。
- **§1 contribution 写的是区间**：*"leaving 3–8% of replayed states valid"* —— up 3.2% / down 8.0%，**两个 early-swap arm**。
- **§4.1 用补数表述**：*"a replay evaluator of an early swap scores 92–97% of post-fork decisions against a state that never occurs"*。
- **§5 给出全 swap arm 的范围**：*"static replay scores 92–97% of post-fork decisions against invalid states for early swaps (61–97% across all swap arms)"* —— 即 **全部四个 swap arm 的 replay validity 在 3.2%–39.4% 之间**。

⚠️ **本项目引用时必须写「early-swap arm 上 3%，全 swap arm 3–39%」，不能写「只有 3% 的重放状态有效」。** 后者会被精确打掉。

## 3.3 占位判定

### 对 D12（第③篇）：**部分占位 —— 占住一句话，不占那个量。AHRQ 第四类**

| 构件 | 它 | D12 |
|---|---|---|
| 分析单位 | 一个 **fork**（instance × fork position × arm） | 一个 **bug 报告 / issue** |
| 结果变量 | action-level divergence / replay validity / outcome flips | 以 "can't reproduce" 关闭的 issue 比例 |
| 参照系 | **same-model control fork** | issue 的关闭原因（自陈） |
| 分母 | 6 run pairs × 30 instances / 708 branches / 359 controls | issue 数 |

**构造性理由**：它的单位是**执行轨迹的一个分叉点**，产不出任何以 issue 为单位的量；它的参照系是「同模型再跑一次」，与「报告者/维护者是否能复现」无关。把它的 instance 数扩十倍，D12 的那个比例仍然不会出现。**第四类。**

### 对 D11 / D8（重放线）：**不占，但给出两条可直接用的工程事实**

1. 🔴 **环境层面的前缀重放是可靠的，不可靠的是模型侧。** 逐字：*"replay fidelity: across 11,702 replayed actions in 708 branches, 99.99% of return codes match and 707/708 branches reconstruct exactly ... so environment reconstruction error is not a plausible source of the divergence we report"*；Appendix B 逐 run pair 列表，6 个 run pair 里 5 个 100.00%。
   → **对 D8/D11 的后果**：若本项目要做任何「在两个提交上重放」的取证，**容器/命令级环境重建不是瓶颈**（已有一篇用 11,702 个动作标定过）；瓶颈在模型侧的不确定性。这条可以直接写进方法节，省掉一次自证。
2. **patch-identity 指标会被 empty-vs-empty 悄悄抬高**，它给出了纠正做法：
   > ***"Patch-identity metrics inflate silently: when neither side submits a non-empty patch, naive patch identity scores 1.0; restricted to branch pairs where both sides submitted real patches, identity drops (e.g., 0.60–0.67 for late arms and 0.00 for early arms in the forward runs, on small n). We report all patch-level numbers subset-qualified and recommend the practice."***

## 3.4 它占住了哪几句话 —— 逐字

**禁令 9 —— 🔴「同一输入不保证同一输出」在 agent 设定上已有实验地板，带分母。** 本项目从此不得把它当作需要自己建立的前提，必须引用。
> ***"batched FP8 serving is not a deterministic oracle, so even same-model replay carries irreducible noise on some stacks."***
> ***"so even same-model replay is unsound on some serving stacks."***
> （分母：6 run pairs / 359 control forks / 708 branches / 11,702 replayed actions）

**禁令 10 —— 「重放式评测会给一个从未发生过的世界打分」这句话已被量过、带 CI、带零对照。**
> ***"Replay-based benchmarks score the wrong world for agentic routing"***
> ***"All five outcome flips we observe occur in swap arms — upgrades rescuing unsolved instances, a downgrade losing the sole solve — and zero occur across 359 control forks."***
> ***"Replay evaluation is structurally unable to observe any of these events, because none of them exist on the logged trajectory."***
> 配对效应量（Bonferroni 校正后仍排除零）：up@early +0.267、up@late +0.254、down@early +0.663、down@late +0.453；98.75% CI 下界 +0.172 / +0.175 / +0.560 / +0.347。

**禁令 11 —— 「有信息的评估器可以比恒定预测器更差」这个反直觉结论已被写下。**
> ***"For a null reference: the trivial always-predict-failure evaluator scores 2/5 on these same calls (it is right wherever replay hallucinated a success) — so the logged information made the stitch evaluator strictly worse than a constant predictor."***
> ⚠️ 带限定：*"The success count is small (five decisive events) and we claim no more than the sign of the result; but the sign is uniform, and it is the direction replay's structural blindness predicts."*

**禁令 12 —— 「原始一致率会被多数类抬高、决定性的是少数类那几次判决」这个读法已被写下。** 这条对 D12 的方法学最有用。
> ***"Raw outcome agreement is 97–100% — and vacuous, since predicting universal failure is almost always right in this regime. The decisive calls tell the real story: replay predicted failure for all three switching successes that actually occurred, and both successes it did predict never materialized — 0-for-5 on every prediction where success was at stake."***

## 3.5 它自己划界 / 自陈限制 —— 逐字（整段 §6 极其规矩）

> ***"This is a deliberately controlled pilot: one scaffold, one benchmark family, one model family (two quantized members), n=30 instances per run pair at temperature 0, and a 24 GB serving budget (28k context) that keeps absolute resolution rates low (0–3%)."***
> ***"Action-level divergence and the one-sided flip evidence do not require competent agents to be valid — replayed states are off-distribution regardless of task success — but we show the inputs to replay evaluation are invalid rather than demonstrating end-to-end router mis-ranking; measuring mis-ranking in competent regimes, with unquantized pools and a third fork position, is the immediate next step alongside OPE-corrected estimators."***
> ***"Quantization differences (FP8 vs AWQ) entangle model capability with serving stack — our up/down comparisons are therefore between deployment configurations, not pure model scales."***
> ***"Prefix replay assumes command-level environment determinism, which we verify rather than assume (99.99% return-code agreement over 11,702 replayed actions), and the branch model inherits the base model's in-context style through the replayed prefix, which is part of the phenomenon rather than an artifact, but merits study."***

另有三处自限：
> §4.5：***"We do not claim any specific published benchmark implements precisely this stitching rule; we test the assumption they share — that a model's logged performance on an instance transfers to the switched-to position — which any log-based evaluator of mid-trajectory switching must make in some form. Our result bounds what that assumption can deliver in this regime."***
> §4.3（"thoroughness tax" 被明确降级为观察）：***"Budgets (an observation, not yet a regularity): ... consistent with it exploring and verifying more per task, though "this budget starves this model on this stack" is an equally available reading."***
> §4.2：***"Absolute resolution rates are low in our constrained regime (base rates 0–3%), so we report outcome flips exactly as observed"***

**对 off-policy 修正的两条障碍（整段逐字，从 PDF 校读补回 —— HTML 版这里被 MathML 截断）：**
> ***"Applying them to agentic routing raises two obstacles our data speaks to. First, horizon: over 50-step trajectories the product of per-step ratios collapses the effective sample size, precisely the regime where importance sampling is known to degenerate — and our measured divergence (first divergence at post-fork action <1 for early upgrades) says the ratios are far from 1 immediately. Second, support: an LLM policy's action space is unbounded text, so the behavior policy assigns vanishing probability to most target actions, violating the coverage assumption these estimators need. This makes branched ground truth valuable beyond measurement — it is the only way to validate whichever estimator one adopts. We report the gap here and leave estimator design to future work."***

## 3.6 送给我们的 motivation 素材

1. ⭐⭐ **最强的一件**：它与 `2609.20804` 构成一对**同年、互相不知道的直接冲突**：
   - `2609.20804`（2026-09）：176 个 matched setting，SGLang BF16 **temperature 0**，自陈 ***"Each setting is run once per task"*** —— 每格 n=1，无方差估计。
   - `2608.08239`（2026-08）：同一类设定下量出 **FP8-served controls 在 90–96% 的 fork 上发散**，并逐字写 ***"even same-model replay is unsound on some serving stacks"***。
   → **一篇以 harness 为对象的 empirical study 把 single-run temperature-0 当作可靠测量；另一篇在一个月前量出同一设定下的同模型重放都不可靠。** 这是现成的、可直接写进本项目 intro 的一段 motivation，而且**双方都是已发表的、带分母的工作**，不需要我们自己建立任何前提。
2. ⭐ **它把「闭环 vs 开环」说得极干净**，可直接改写进 D11/D8 的 framing：
   > ***"An agent's action at step k determines the observation at step k+1; the trajectory is a closed loop through the environment. Replay evaluation silently assumes an open loop — that if a router had substituted model B at step k, the remainder of model A's logged trajectory would still have happened."***
3. **它对「发散本身不是发现」的自觉，是本项目该学的句子**：
   > ***"That trajectories diverge at all is not surprising — an agent is a closed loop, and divergence is the null hypothesis. What routing research needs, and what no one has measured, is the magnitude and structure of the divergence: how fast, how far above the noise floor of the serving stack itself, how it depends on swap direction and position, and whether it reaches outcomes."***
   → 这是 **「有分母的阴性是发现」的孪生命题：有噪声地板的阳性才是发现。** 建议进 D8/D11 的方法节。
4. **结构性规律（三条，可作为 D8/D11 的先验）**：fork 越深发散越小（*"late handoffs inherit the base's completed work through the workspace"*）；升级立刻发散、降级晚且少；强模型在紧预算下更常耗尽步数不提交（24/30 vs 17/30，z≈2.0，未校正，单 run pair）。

## 3.7 硬计数（旁证，**不得用于占位判定**）

全文 `allowlist` / `denylist` / `permission` / `policy`（机读策略义）/ `guard` **零命中**；`configuration` 的全部实质出现都指 **serving configuration / quantization stack**。
⛔ 只作旁证。

---

# 四 · `2609.20804` — Fan et al., *An Empirical Study of Harness Design for Coding Agents*

Run-Ze Fan (UMass Amherst) 等 9 人，UMass / Emory / UNC Charlotte，自陈 *"Work completed during internships at Zoom Video Communications"*。arXiv `2609.20804v1` [cs.AI] 2026-09-17。

🔴 **这是四篇里漏检最严重的一篇** —— 标题逐字含 "Harness Design"。

## 4.1 四构件

| | |
|---|---|
| **① 分析单位** | **一个 matched setting** = (model × benchmark × context-window budget × context-management tier)，或 (model × benchmark × component ablation)，共 **176**。二级单位 = **一个 task-paired outcome**（统计检验用 two-sided exact McNemar on task-paired outcomes + Benjamini–Hochberg FDR 0.05）。三级单位 = **一个 turn / action**（由 LLM judge 按 taxonomy 标注 workflow phase）。 |
| **② 结果变量** | 主：**task success rate (SR %)** 与 **mean cost per task ($)**（按 OpenRouter 2026-08 价格计）。次（trajectory 级）：median trajectory length、**window-overflow rate**、peak-context ratio（除以 nominal budget）、M1 elision 与 M3 summarization 调用次数、`recall_event` 调用率、runs terminated without an edit、stalled-at-localization 比例、**re-patch count**（对已改过的文件再改）、median largest edit (lines)、create/replace 占 file-writing 动作的比例、phase composition（Localize / Reproduce / Fix / Verify / Other；Terminal-Bench 为 Understand / Write Code / Verify / Other）。 |
| **③ 参照系（拿什么当真值）** | **benchmark 自己的 verifier** —— SWE-Bench Verified 的 held-out test suite 与 Terminal-Bench 2.1 的 verifier（经 Harbor，*"which owns each task's container and verifier while the host agent acts on the container"*）。组间对照的参照是 **matched baseline**（T0 / planning-on / full tool set）。trajectory 标注的参照系是 **LLM judge（GPT-5.5，reasoning high，temperature 0.6）**，并以**三名人工标注者**校准：200 条 trajectory 分三份不重叠、**15,610** 个标注单元（5,306 Terminal-Bench action + 10,254 SWE-Bench action + 50 failure-stage），**raw agreement ≈ 94.2%、weighted mean Cohen's κ = 0.929**（per-split 88.7%–98.4%，κ 0.858–0.980）。 |
| **④ 分母的出处与大小** | **176 settings** = 4 models × 2 benchmarks × 22 settings（20 个 context-management = 5 tier × 4 budget，加 2 个 component ablation）。模型：Nemotron-3 **30B / 120B / 550B**（族内能力轴）+ **Mistral-Medium-3.5-128B**（跨族）。题库：**SWE-Bench Verified 500** tasks、**Terminal-Bench 2.1 89** tasks。budget：32k / 64k / 96k / 128k。🔴 **每个 setting 每个 task 只跑一次**。recall (M2) 专项分母：**32** 个 model–benchmark–window 比较（T2 vs T1）、**64** 个 T2+T4 setting。服务：SGLang、**BF16**、temperature 0、top-p 0.95、每轮输出上限 16,384 tokens、每 task 至多 **300 步**。 |

## 4.2 对协调者三问的直接回答

### 问 1：**变的是哪三个组件、固定的是什么？**

**变（三个）：**
1. **Planning** —— 一个由模型维护的显式持久任务计划：system instruction 定协议 + 第一轮 reminder 要求先出计划 + `update_plan` 工具 + 后续每轮把计划**注入模型输入但不存进对话历史**。关闭时移除 instruction / reminder / 注入 / 工具四者。自限逐字：*"our results estimate the effect of this persistent planning scaffold rather than the effect of planning as a general reasoning strategy."*
2. **Action space** —— `predefined tool set`（read_file / write_file / edit_file / list_files / glob_files / grep_text / web_fetch / bash）**vs** `bash-only`。明确排除 web search，理由逐字：*"we exclude web search because SWE-Bench tasks originate from public GitHub issues, and search could expose the corresponding pull request and ground-truth patch"*。
3. **Context management** —— 三个可组合机制 **M1 elision**（把过期 tool observation 的正文换成 stub）、**M2 recall**（存外部、`recall_event` 可读回，使 elision 可逆）、**M3 summarization**（折进 running summary，由**同一个被评模型**的一次无工具调用产生）。五层：T0 (−/−/−)、T1 (M1)、T2 (M1+M2)、T3 (M3)、T4 (M1+M2+M3，soft 阈值 B₁=0.6 先 elide、hard 阈值 B₂=0.85 再 summarize，verbatim recent window 预算 0.3、下限两轮)。

**固定（四类，逐字两处）：**
> §1：***"Other operational mechanisms, such as permission handling, post-edit diagnostics, and stuck detection, are held fixed to provide a common execution substrate."***
> §2：***"Other supporting components like, workspace access controls, post-edit diagnostics, and stuck detection remain fixed across ablations to isolate each intervention's effect."***
固定项明细：**ReAct execution loop**；**Safety 三道 gate**（见下）；**post-edit diagnostics**（编辑 Python 文件后跑 ruff / pyflakes / syntax-only fallback，结果附在 tool result 上）；**stuck detection**（同名同参数连续 5 次插一次 reminder，连续 8 次相同失败则提前终止；*"Permission denials do not count as failures for this purpose."*）。

### 问 2：**它有没有碰「安全检查覆盖了哪些情况」或「修复的作用域」？**

**🔴 两件都没测，但第一件被它描述得极细、并明确排除在研究范围之外。这对 D7 后果最大。**

**（a）安全检查覆盖了哪些情况 —— 不测，但有一份现成的枚举名单写在附录里。**

§2.4 `Safety` 整段逐字：
> ***"Every action that reads or modifies the workspace passes through three gates. A workspace guard resolves each path and rejects any that escapes the project root, including through symlinks. A read-before-write check refuses to edit or overwrite a file that has not been read in the current session, and detects external modification through a content hash. A permission layer then classifies each action as allow, ask, or deny. Tool errors are returned to the model as observations rather than raised, so a failed action never crashes the loop and the model can recover from it."***

Appendix 8（tool descriptions）里给出**具体名单**，逐字：
> ***"the PermissionManager rejects destructive commands by default — `rm -rf`, `sudo`, `git push`, `git reset --hard`, `chmod -R`, `chown -R` all return a denied error. Don't expect them to be approved. Read-only commands in the default allow list — `git status`, `git diff`, `git log`, `git branch`, `git show`, `ls`, `pwd`, `rg`, `cat`, `head`, `tail`, `wc`, `file` — run without prompting. Everything else goes through the approval callback."***
> ***"Sensitive paths (`.env`, secrets) trigger a permission prompt via the configured approval callback."***
> system prompt 里对模型的交代：***"For destructive shell commands you will be asked for permission. Don't expect approval."*** / ***"Avoid destructive commands — they will be denied by the permission layer."***

→ **判断**：这是一份**由作者自己写进自己 harness 的、枚举式的 deny list（6 项）+ 枚举式 allow list（13 项）+ 一条敏感路径规则**，被当作 **fixed common substrate**，**从不被 ablate、从不被测覆盖率、从不问漏了什么**。它的参照系是 benchmark verifier（任务解没解开），不是宿主命令全集。

**（b）修复的作用域 —— 不测。** 它有**编辑粒度**的量（Table 7：re-patch 次数、median largest edit lines、create/replace 占比），但那是 **agent 的编辑行为粒度**，不是「修复断言在多大一类输入上成立」。它从不读任何修复的测试、不读任何断言、也不以维护者的修复为对象（它的对象是 agent 在做题）。

### 问 3：**它对 harness 的定义与本项目一致吗？**——🔴 **不一致，而且不一致的方向正好是 D7 的研究对象。这比「一致」有用得多。**

它的定义（两处逐字）：
> §5.2：***"A coding harness is the software layer that turns LLMs into agents, comprising the control loop, tool interface, and context management through which they act on a codebase."***
> §1：***"a coding harness, a software layer whose components intervene on different aspects of agent behavior: a planning scaffold maintains task structure, an action interface determines how model intentions become executable operations, and a context-management policy decides what interaction history remains available under a finite window."***

→ **它的 harness = control loop + tool interface + context management（三件）。守卫 / permission layer / 策略源 / 读取点全部不在定义里** —— 尽管它自己的实现里有一套完整的（§2.4 + Appendix 8），它把那一层划在「supporting components ... held fixed to provide a common execution substrate」。

→ **D7 的 harness 定义包含守卫机制、策略源与读取点**。两套定义的差集**恰好就是 D7 的对象**。
→ ⭐ **这是 D7 最好的一句 motivation，而且是对方替我们写的**：**一篇以 harness 为唯一研究对象、做到 176 个受控格子的 empirical study，把 safety/permission 整层当作「fixed execution substrate」排除在研究范围之外。** 不是他们疏忽 —— 是这个社区的 harness 概念里就不含那一层。

## 4.3 占位判定：**部分占位 —— AHRQ 第四类为主**

| 构件 | 它 | **D7** |
|---|---|---|
| 分析单位 | 一个 **matched setting**（model × benchmark × budget × tier），176 | 一个 **(harness, 机制)** 格 / 一个 **(策略源, 读取点)** 对 |
| 结果变量 | **task success rate + cost per task** | 机制在不在 / 默认开不开 / 能不能关掉；守卫判据覆盖了哪些情况 |
| 参照系 | **benchmark verifier**（任务解没解开） | **宿主命令全集** / 另一个读取点的实际判决 |
| 分母 | 176 settings；SWE-Bench 500 + Terminal-Bench 89；**每格 n=1** | 12 张守卫表 / 400 格 |

**构造性理由**：它的结果变量**只有两个**——解没解开、花多少钱。守卫机制在它的构造里**不可能有结果变量**，因为它被固定了（固定项没有变异就没有效应）。把它的 setting 数扩到 1,760，D7 的量**仍然不会出现**。**第四类。**

⚠️ 它另有一处自报的**第一类**：*"Each setting is run once per task"* —— 单次运行、无重复、无方差估计，而 `2608.08239` 已量出同一类设定下同模型重放可能在 90–96% 的 fork 上发散。**它的 176 格每格 n=1 这件事，是本项目可以指出的一处真实的「信息不够精确」**（而且不是我们猜的，是它自己写的 + 另一篇量的）。

## 4.4 它占住了哪几句话 —— 逐字

🔴 **五条禁令，建议入 D7 §8：**

**禁令 13 —— 「harness 被当整体系统评测、组件级效果不清」这句话是别人的 motivation 句，不得当本项目的新发现。**
> ***"Coding harnesses shape how autonomous coding agents translate model capabilities into long-horizon software-engineering performance, yet existing work typically evaluates harnesses as monolithic systems, leaving the effectiveness of individual components unclear."***
> ***"However, comparisons between complete harnesses conflate multiple mechanisms, so a performance difference between two agents does not reveal whether the gain comes from planning, tool design, context management, or their interaction with the underlying model."***

**禁令 14 —— 「固定 execution loop、每次只变一个组件」这个 component-level 受控比较的方法学形态不得当新贡献。** 它已做到 176 格 + McNemar 配对 + BH FDR。
> ***"we study this question with a lightweight coding harness whose execution loop is fixed while three components are varied: planning, action space, and context management"***
> ***"This modular design allows us to hold the model, task, execution loop, and unablated components fixed while estimating the conditional effect of each implemented intervention."***
> → D7 若主张 component-level，必须**引用它作为方法学先例**，并把自己的 delta 说清：**它分解的是性能组件，D7 分解的是防护组件；它的参照系是 benchmark verdict，D7 的参照系是宿主命令全集。**

**禁令 15 —— 「harness 而非模型决定性能」已被量过，带具体百分点。**
> ***"These choices are not incidental implementation details: changing the harness while holding the model fixed can substantially change model performance."***
> ***"Research on their design has shown that the harness, not the model alone, governs performance."***
> 具体量：managed（T1–T4）与 T0 的 SR 差在 32k/64k/96k/128k 上分别为 **35.7 / 15.9 / 5.5 / 2.7** 个百分点（SWE-Bench）、**9.5 / 7.5 / 4.8 / 2.8**（Terminal-Bench）；T0 的 window-overflow rate 从 **78.7% → 8.7%**（SWE-Bench）、**61.0% → 12.1%**（Terminal-Bench），而 *"all managed tiers have zero overflow failures throughout"*。
> 另一条跨 harness 的现成引文（它转述 Cao et al. 2026）：*"Claude-Opus-4.5 performs best with OpenHands among the evaluated harnesses, whereas Claude-Sonnet-4.5 performs best with SWE-Agent, suggesting that harness preferences can vary across models."*

**禁令 16 —— 「harness 的守卫是作者枚举出来的 deny/allow 名单」这件事已被写在附录里，不得当本项目的发现。** 见 §4.2(a) 的逐字名单。
> ⚠️ 但**边界**：它只**展示**了一份名单，从不问这份名单漏了什么、不问同一条规则在几个读取点上被读成几个判决。**D7 的量不被占**（第四类）。D7 要让出的只有「harness 的守卫以枚举名单形式实现」这个**事实陈述**。

**禁令 17 —— 「给了可逆/专门的机制，模型几乎不用」已被量过（且与 `2611.39113` 独立同向）。**
> ***"making elided content recoverable adds machinery that models rarely use and yields no accuracy gain"***
> ***"Among the 64 T2 and T4 settings, 36 (56.3%) never call `recall_event`, the median invocation rate is zero, and the equal-weight mean falls from 0.540 calls per task at 32k to 0.069, 0.011, and 0.007 at 64k, 96k, and 128k; the 16 planning and action-space settings at T4/128k record no recall calls at all."***
> ***"These results suggest that lossless storage adds machinery most models seldom use, and retrieving elided observations does not consistently translate into completed tasks."***
> → **两篇独立工作在两个完全不同的机制族上量出同一现象**（`recall_event` 56.3% settings 零调用 / `probe_mcp_http` 从不调用）。这是一条**可合并引用**的素材。

## 4.5 它自己划界 / 自陈限制 —— 逐字（整段 Limitations）

> ***"First, our results estimate the conditional effects of the specific harness components and implementations studied here rather than identifying a universally optimal harness. Planning is instantiated through one prompt and update mechanism, and context management follows one threshold-based policy with fixed compaction settings. The action-space intervention is a bundled interface change that jointly varies tool availability, interface-specific prompts, file-state tracking, and automatic post-edit diagnostics, so it does not isolate the effect of tool count or action granularity from the other properties of the interface."***
> ***"Second, the coverage of the design space and the statistical power are limited. Planning and the action space are ablated only under the default T4/128k configuration due to limited computing resources, and a full factorial study would be required to determine whether their effects persist under other combinations of components and context budgets. Each setting is run once per task, and Terminal-Bench contains only 89 tasks, so many Terminal-Bench contrasts do not reach significance under the paired McNemar test; our conclusions there rest on consistent directions across models and budgets rather than on individually significant cells."***
> ***"Last, the external validity of our conclusions is bounded by the models and tasks evaluated. We study three sizes from the Nemotron-3 family and Mistral-Medium-3.5-128B on two long-horizon coding benchmarks, of which SWE-Bench Verified is Python-only. Model size is only an imperfect proxy for capability, since differences in training, prior exposure to tool interfaces, and native shell proficiency may also contribute to the observed trends, as Mistral's benchmark-dependent interface preference shows. The crossover points reported here should therefore be validated before being transferred to other model families, harness implementations, or task types outside software engineering."***

另两处自限：
> §2.1：***"Therefore, our results estimate the effect of this persistent planning scaffold rather than the effect of planning as a general reasoning strategy."***
> §2.2：***"The comparison should therefore be interpreted as the effect of the complete action interface, including tool availability, interface instructions, state tracking, and validation support, rather than as the isolated effect of tool count or action granularity."***
> Appendix 9.5 note：***"Consequently, the action-space ablation changes both tool availability and the instructions through which those tools are presented to the model."***

## 4.6 送给我们的 motivation 素材

1. ⭐⭐ **最强的一条（见 §4.2 问 3）**：它的 harness 定义不含守卫层，而它自己的实现里有一整套。**「harness 研究社区的 harness 概念里不含防护层」这件事，由一篇标题就叫 Harness Design 的论文的定义句证明。** 这比任何零命中都硬。
2. ⭐⭐ **与 `2608.08239` 的直接冲突（见 §3.6 第 1 条）**：它每格 n=1 的 temperature-0 单次运行 vs 另一篇量出 FP8 下 90–96% 的同模型 fork 发散。**两篇同年、互不引用。**
3. ⭐ **「条件系统问题」这个结论句可直接被 D7 借用并改轴**：
   > ***"Harness design is thus a conditional systems problem in which each component should be selected for the target model, task type, and resource budget rather than adopted as a default."***
   D7 的版本：**守卫设计同样是条件系统问题，而现有的机制普查用一格 ✓ 把它读成了无条件的「实现了」。**
4. ⭐ **它量出了一个对 D7 有用的、与防护无关但同形的现象**：在 Nemotron-3 30B 上，bash-only 导致 *"66% of bash-only trajectories terminate after such out-of-interface emissions, shortening the average trajectory from 71 to 15 turns"* —— 模型发出 harness 的 registry 里不存在的 tool call，**harness 无法把它解析成可执行动作**。这是「工具接口的名单是枚举的、名单外的东西直接掉地上」的一个带分母的实例。
5. **它的 related work §5.2 给出一份本项目该读的清单**（均未在本项目出现，均需入 backlog）：
   | 引文 | 为什么该读 |
   |---|---|
   | **Cao et al. 2026（cross-harness evaluation）** | 🔴 跨 harness × 跨模型的偏好反转；且它警告 web search 会暴露 ground-truth patch |
   | **Rombaut 2026（harness design-space survey）** | 🔴 harness 设计空间综述 —— D7 必须核对它有没有把守卫列进设计空间 |
   | **Bogavelli et al. 2025, AgentArch** | model-specific architecture preferences |
   | **Mehtiyev & Assunção 2026** | 大规模 trajectory 研究：framework 间行为差异随模型代际变化 |
   | **Liu 2026** | prompt-level scaffolding 的 full-factorial 设计（短时程） |
   | **Wang et al. 2026**（prompt-engineering for SE） | 「单个干预对更强模型反而无用甚至有害」 |
   | **Wong et al. 2025** | harness 的长期记忆 |
   | **Lewis 2026** | 「换 harness 不换模型就能改变性能」的来源之一 |

## 4.7 硬计数（旁证，**不得用于占位判定**）

`allowlist` / `denylist` 作为**被研究对象**零命中（名单本身以 "default allow list" / "rejects ... by default" 的形式出现在 Appendix 8 的工具描述里，是实现说明不是结果变量）；`coverage` 的全部出现都指 **design-space coverage** 或 **context coverage**，无一指守卫覆盖；`determinism` / `nondeterminism` / `variance across runs` **零命中**（与它 n=1 的设计一致）。
⛔ 只作旁证。判定由 §4.1 四构件 + §4.3 的「固定项没有变异就没有效应」承重。

---

# 五 · 汇总表

## 5.1 四篇的占位判定

| 篇 | 冲谁 | 判定 | AHRQ | 一句话理由（构造性，不含词频） |
|---|---|---|---|---|
| **`2607.28871`** | **D10 / 第②篇** | 🔴 **部分占位** | **第四类**，叠**第一类** | 对象是 **agent 自发写的、评测前被 strip 的临时验证**，参照系是 **benchmark gold patch**；而 D10 的对象**本身就是** gold fix，**positive comparable 的**四格表有两格在构造上空着（四格的范围见 §1.1 ②）；且它的结果变量是**二元行为判别力**，与 Zhang ASE'26 的二元存在位是同一种折叠的两个轴 |
| **`2611.39113`** | D10 的阻塞项；D4；D12 | **对 D10 不占** / **对 D12 部分占位** | **第四类**（两处） | 分析单位**恰好**是「修复 × 它的 artifact」，但**结果变量从不是测试的任何属性**（那段测试只贡献 median files/LOC），oracle 另由题库作者自写；对 D12 占住「筛选账本必须逐级报」这个论证形式，不占「can't reproduce 关闭比例」这个量 |
| **`2608.08239`** | D12 / 第③篇；D11/D8 重放线 | **部分占位** | **第四类** | 分析单位是**执行轨迹的一个 fork**，参照系是 **same-model control fork**，产不出任何 issue 级的量；但占住「同一输入不保证同一输出」这句，且比本项目手上任何材料都硬 |
| **`2609.20804`** | **D7**（项目级 framing） | 🔴 **部分占位** | **第四类**（自报一处**第一类**：每格 n=1） | 结果变量只有「解没解开 + 花多少钱」两个，守卫层被**固定**为 execution substrate —— **固定项没有变异就没有效应**；但占住 harness framing、component-level 方法学、枚举名单的事实陈述 |

## 5.2 本轮新增的五条禁令归属（建议落点）

| 禁令 | 内容 | 落点 |
|---|---|---|
| 1–4 | 「通过的测试可能没触及那个缺陷」已被系统测量；46.0% / 23.8% / 26.9% 三个数已存在；fail-to-pass 只覆盖一个 manifestation 已被写下 | **D10 §8**、D4 §7 |
| 5–8 | agent 去症状不修行为 / 跨文件不一致 / preservation check / 专门工具不被用 | **D10 §8**、D4 §7 |
| 9–12 | temperature-0 确定性依赖服务配置；重放给不存在的世界打分；有信息的评估器可比恒定预测器更差；原始一致率被多数类抬高 | **D12 §8**、D8/D11 方法节 |
| 13–17 | harness 被当整体评测；component-level 受控比较；harness 决定性能；守卫是枚举名单；可逆机制几乎不被用 | **D7 §8** |

## 5.3 本轮产出的新检索任务（按优先级）

| 优先 | 目标 | 理由 |
|---|---|---|
| **1** | `2607.00990` **Guo et al., SWE-Doctor, "Multi-Faceted Bug Reproduction Tests"** | "multi-faceted" 直指作用域；禁令 4 的定性陈述来源；**可能是 D10 最近的占位者** |
| **2** | `2606.18168` **Banik et al., All Smoke No Alarm: Oracle Signals in Agent-Authored Test Code** (AITest'26) | 按**静态语法信号**分类测试 —— 可能与 D10 的四类来源判据同轴 |
| **3** | `2606.28430` **Y. Ma et al., Building to the Test: Coding Agents Deliver What You Check, Not What You Requested** | 标题就是 D10/D4 的核心句 |
| **4** | **Rombaut 2026**（harness design-space survey）+ **Cao et al. 2026**（cross-harness evaluation） | D7 必须核对综述里有没有把守卫列进 harness 设计空间 |
| **5** | **Wang et al. 2026b**（differential testing of plausible SWE-bench Verified patches） | 与 D12 直接同轴 |
| **6** | `2607.05139` Konstantinou + Huang et al. ICSE'26 | 「先看过错实现再写测试」的两份受控证据 |
| **7** | **Taraghi et al. 2026**（MCP fault taxonomy，`2611.39113` 的前作） | `2611.39113` 的全部分母都从它来 |
| **8** | 其余见 §1.5 表与 §4.6 表 | 按新检索规则统一入 backlog |

## 5.4 两条须同步修改的既有记录

1. **`AHRQ-合并表` 表二末那句须更新**：*"`2611.39113` 仍未读正文，不得引用其结论"* → **已读全文（本文件 §二），禁令 5–8 已可引用**。表五优先 3 可划掉。
2. **D10 §5 的一条自陈须加限定**：「**测试这一侧还有代码那一侧没有的性质 —— 它是自陈的**」这句话在 `2607.28871` 的对象上**不成立**（agent 自发写的 probe 不是任何人的自陈）。这不是削弱 D10 —— **恰恰是 D10 与它最锋利的区别，建议把这条升格为 D10 §4 对照表的第一行。**
