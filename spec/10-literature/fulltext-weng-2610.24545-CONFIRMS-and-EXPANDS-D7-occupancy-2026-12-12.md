# 全文阅读：Weng et al. 2610.24545 —— 两条禁令成立，而且占的比两条多得多

**读的是什么**：`arXiv:2610.24545v1` · *When Code Becomes an LLM Call: An Empirical Study of Call-Site Contracts in Agentic Systems*
**作者**：Shihao Weng, Longtian Wang（共同一作）, Yang Feng, Mingfei Cheng, Jia Liu, Chao Shen, **He Ye (UCL), Federica Sarro (UCL)**, Xiaofei Xie (SMU)
**层级**（2026-12-12 改写，**只降不升**）：**◐ 全文抽取文本在手（14,686 词），逐字读过的是列出的那几节** —— **§3 设计、§4.2–4.4、§5 implications、§6 threats 逐字读过**；**§1、§2、§4.1 不在那张清单上，本记录未声明读过**。
**本地副本**：`/private/tmp/.../scratchpad/weng/full.txt`（会话目录，不持久）

> 🔴 **「全文零命中」的口径（2026-12-12 补，适用于本文件全部 0 次计数）**：原来这里统一写「全文」，而括号只列了几节 —— **于是读者无法判断那些 0 次是「grep 跑过全部抽取文本」还是「只在抽读的那几节里没看见」。两者的证据强度差一个量级。**
> **本次无法回核**（本地副本在会话目录，已不存在）。⚠️ **待核：§3 表与 §5 的关键词检索，是跑在 14,686 词的全部抽取文本上，还是只在逐字读过的那几节上？**
> **在回核之前，本文件每一处「0 次」都按第七条更正的口径读：*本次检索所及，召回未知*。** 按本项目表三规则 2，这类计数**只能作旁证，不得进正文**；本文件的占位判定由 §1 的规模/方法与 §2 的逐字引文承重，不建立在任何 0 次上。

> **结论与 D6 那次相反。** 这次全文核实的结果是**占位比我原先记录的大得多** ——
> **我原先只记了「两条禁令」（fail-open、兄弟路径）。实际上它占掉的是 D7 的主干句本身。**

---

## 1. 它的规模与方法（必须认清楚）

| | |
|---|---|
| **语料** | **496 个 LLM call site / 40 个开源 agentic system / 13.4 MLOC / 四种语言 / 六个任务域**，每个系统取**一个 commit** |
| **系统名单** | OpenCode、Codex、Gemini CLI、OpenHands、Cline、Open Interpreter、Aider、CodeWhale、Continue、Qwen Code、Grok Build、Prime Agent、SWE-agent、Devika、Plandex、UI-TARS Desktop、Skyvern、Agent S、Magentic-UI、UFO、DeerFlow、GPT Researcher、RD-Agent、OpenManus、Goose、AgenticSeek、XAgent、OpenClaw、Nanobot、Khoj、OpenAgent、Strix、PentAGI、JARVIS、STORM… —— **是 D7 那 12 个 harness 的近超集** |
| **方法** | 双盲双契约：`expected contract` 由一个**从不看代码**的 agent 从功能说明反推；`implemented contract` 由另一个**从不看 expected** 的 agent 从代码抽取；两者比对 |
| **人工强度** | **17,428 条人工判定**，三名评审逐步核验，**Gwet's AC1 0.91–0.99** |
| **运行验证** | **有。** Stage III：**114 个 gap** 落在威胁链上 → **60 个机制** → 其中 **38 个在运行时真触发**（分母是 60，不是 114），而**一个小的代码级修复把 38 个全部挡住**。<br>⚠️ **链条缺一步（2026-12-12 核）**：**从 114 个 gap 到 60 个机制的那一步，本记录没有抄下聚合规则**，所以 **38 的分母追不回 114**。最可能是「多个 gap 合成一条威胁机制」，**但这是推断。** ⚠️ **待核：114 → 60 是怎么聚合的（去重？按威胁链合并？还是另一个子集判据）？** **在回核之前，引用时只能写「60 个机制里 38 个触发」，不得写成「114 个 gap 里 38 个触发」或任何以 114 为分母的比例。** |
| **数据集** | 496 call site / 917 typed output / 5,017 implemented + 2,699 expected constraint，带源码证据与评审记录 |

## 2. 🔴 它占掉的（逐字）

### ① D7 的主干句 —— 这是它自己的 central result

> **"The distance between 82% and 5.3% is the central result of this study."**
> **"A metric that counts guards would call these systems safe; a contract-level analysis shows that almost none of their call sites are."**
> **Finding 6**: *"82% of call sites check in code before and after the call, yet only 5.3% satisfy their whole expected contract, and the median call site satisfies one third."*
> **Implications for researchers (1)**: *"**Measure adequacy, not presence. Guard counts are a poor proxy for protection.**"*

**D7 的主干句是「推翻『一个守卫要么实现了要么没实现』」。上面就是这句话，在 496 个 call site 上量过，并带运行验证。**

### ② fail-open —— 禁令成立，而且它做得很完整

模式 7 **"Fail-open handling"**：*invalid reply rejected → default taken*，**146 gaps / 128 sites / 30 systems**。
**Finding 7**: *"fail-open handling alone accounts for 44% of the conflicting verdicts."*
附 **Figure 9** 一整幅 Gemini CLI 案例：策略执行器的**六条返回路径里五条放行**，逐字 *"the model is asked the right question, and the program does not enforce the answer"*。

### ③ 兄弟路径漏检 —— 禁令成立，而且它连「修复漏了兄弟」这个具体现象都写了

模式 10 **"Path-dependent check"**：*checked on all paths → main path only*，**101 gaps / 81 sites / 28 systems**（**我原先记的 101/81/28 是准确的**）。
而 §5 implication (5) 逐字：

> *"(5) **Fail closed on every path and honor every verdict.** Gemini CLI turns every failure of its policy check into an approval, skyvern computes a denial that its dispatch code never reads, and **an earlier fix in gpt-researcher sanitized two renderers and missed the third**. **Enforcing the contract closes such sibling paths together** (Saltzer and Schroeder, 1975)."*

→ **「一个修复补了两处、漏了第三处兄弟路径」这个现象，他有案例、有图、还引了 Saltzer & Schroeder。**

### ④ 「守卫只覆盖部分取值」这个概念层

*"Partial coverage is the most common gap (39%)... **In most gaps, the program does check the property, but only for some values, conditions, or paths.**"*
→ **「守卫的作用域窄于它需要覆盖的范围」这个概念，他已经是最大的一类 gap。**

### ⑤ 运行验证这一项，他有，D7 没有

此前记录里「D3/D7/D8 零运行验证」被两位评审列为最大开放风险。**Weng 把它做了**，而且是「修复能挡住全部 38 个」这种闭环。**这让 D7 的缺席从「没人做过」变成「有参照点而我们没有」。**

## 3. ✅ 它**不**做的（这是诚实的残余，不是替 D7 找退路）

| D7 的要素 | Weng 命中（**本次检索所及，召回未知**；口径见文件头） | 说明 |
|---|---|---|
| **外部确定的分母** | — | 他的参照是**反推出来的 expected contract**，而他自己的 construct threat 逐字承认：*"The expected contract is a **normative reconstruction**, so other analysts might admit slightly different constraints."* D7 的参照是**上游厂商文档确定的危险族边界** —— 两种 oracle 不同质 |
| **跨系统集合比对** | `cross-system` 0 次、`subset` 0 次 | 他报每系统 gap 率（33%–85%，中位 64%），**从不把 A 覆盖的集合与 B 覆盖的集合求交**。「两家互不为子集」在他的设计里**结构上做不出来** —— 他的 expected contract 是按 call site 的，不是按危险族的 |
| **时间维度** | `longitudinal` 0、`over time` 0、`commit history` 0；他自陈 *"analyzed at **one commit each**"* | **他是快照。** D7 的累积叙事（两个月后补第三项、那个函数至今两项、名单被抄三份、旗标从产品代码消失只剩测试里）**全部在他的设计之外** |
| **工具自声明的参数结构** | `inputSchema` **0 次**、`input schema` **0 次** | D7 的「goose security/ 七文件 3,290 行，一次没引用过 `inputSchema`」这条**他没测** |
| **写死名单这个形态本身** | `hardcoded` 0、`hard-coded` 0、`denylist` 0、`git config` 0、`upstream` 0 | 「守卫把判据写成一张名单」这个**形态**与它的**上游边界**不是他的仪器 |
| **分析单位** | — | 他的单位严格限定在 LLM call site：*"a location in the code where the program builds a request, calls a model, and acts on the reply"*。D7 的守卫（给每次 git 调用强制加固、security/ 的出口审查）**不在 LLM call site 上**，在工具执行路径上 |
| **撤销 / 快照** | `snapshot` **0**、`undo` **0**、`rollback` **0**、`revert` **0** | ⭐ **D8 的地盘他完全没碰 → D7+D8 的配对测量不被他占**（见下） |

## 4. 对 D7 的裁定

**两条禁令：成立，升级为「全文核实」。** 不得讲 fail-open 是新发现，不得讲兄弟路径漏检是新发现 —— **而且这两条此前只是「禁令」，现在要变成 related work 里必须正面比较的对象。**

**而真正的问题比两条禁令大**：

> **Weng 占掉了 D7 的主干句。** 「有守卫 ≠ 守住了」这句话，他在 40 个系统 496 个 call site 上量过，有 17,428 条人工判定、AC1 0.91–0.99、38 个运行时触发 + 修复闭环，作者里有 UCL 的 He Ye 和 Federica Sarro。**这是一篇会中顶会的论文。**

**D7 以当前写法成篇，判据 2 不成立。**

### 剩下的是什么 —— 以及为什么不能由我单独判

去掉被占的部分，D7 残余的是一个**不同种类**的主张，而不是原主张的缩小版：

> **在一个由上游文档确定边界的危险族上，十二个 harness 守住的条目集合两两不等（大小 1 到 37），其中两家大厂的集合互不为子集（差集 5 与 4）—— 而这个论证不需要构造任何 exploit、不需要任何模型、也不需要一个反推出来的 oracle。**

这个残余在三件事上**强于** Weng，而不只是不同：
1. **分母是外部的、可穷举的**（厂商文档），而 Weng 的 construct threat 承认他的参照是规范性反推；
2. **不需要 exploit、不需要模型** —— 而 Weng 的 trigger test 自陈 *"use one substitute model and at most ten framings, so they show that a mechanism **can** trigger, not how often"*；
3. **结论可被厂商文档反驳**，falsifiability 的落点在文档上，不在 LLM 重建的契约上。

**但它同时显著小于 D7 现在的写法**，而且 D7 §1–§3 的整段 framing（守卫是名单 → 每次修复只能补一格）现在是 Weng 的地盘。

> ⛔ **按本轮硬规则，「D7 减去 Weng」到底是「一个更好的主张」还是「禁止的收窄」，必须由三方共同判定，不能由我一个人判 —— 而我有把它判成前者的动机，所以更不该由我判。**

## 5. 对 D7+D8 合并的影响（这一条是正面的）

**`snapshot` / `undo` / `rollback` / `revert` 在 Weng 各 0 次（本次检索所及，召回未知 —— 口径见文件头）。**
⚠️ 这一条是旁证。**承重的是构造理由**：他的分析单位是 LLM call site（*"a location in the code where the program builds a request, calls a model, and acts on the reply"*，见 §3 表末行），**「执行后能不能撤销」不在这个单位上** —— 这条不依赖任何 0 次。

→ agy 说 D7+D8 是「唯一有增量的合并」（沿同一操作路径对齐守卫覆盖与撤销捕获，量出两者都不覆盖的路径）。
→ **这个配对测量不被 Weng 占。** 他测的是 LLM call 前后的契约；**「执行后能不能撤销」整条不在他的单位里。**

## 6. 两次补读合起来的教训

| | D6（Rahman） | D7（Weng） |
|---|---|---|
| 原判依据 | 摘要 + intro | 抽读 Table 6/7、Fig.9、Finding 7–9 |
| 全文核实结果 | **占位不成立，kill 作废** | **占位成立，而且比原记录大得多** |

> **两个方向的错都真实发生了，就在同一天同一批判定里。**
> **这证明「一定要读全文」不是一条保守的规矩 —— 它是唯一能让占位判定可信的办法，而且它既会救方向也会杀方向。**
