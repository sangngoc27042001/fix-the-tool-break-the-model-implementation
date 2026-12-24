# 修复被复用之后，哪些场景最值得先测？—— 逐字引文、阅读层级与引用台账 / Verbatim quote index, reading levels and citation ledger

**本台账与现行稿共用**（`PAPER4-repair-scope-testing-zh.md`，2026-12-17 扶正自 V8；**英文稿与英文 PPT 尚未跟进本版**，对应 V7 的两份已移入 `history/`）。本台账未收录正文中 9 条逐字引文，它们出自 2026-12-16 的全文批次，见 `../10-literature/fulltext-batch-2026-12-16-resolves-v6-daggers.md`。正文只引关键的几条，精确引文全部在这里。

> **怎么读这里的 🔴 和「让出」。** 这些标记记的是**引用义务** —— 这一点别人先说过、或别人的器材是现成的，所以要引、要复用。**它们不等于方向被占。** 一个方向是否被占，必须按 `../00-active/Research_Gap研究缺口判断指南.md` 的五个问题逐篇判，且与判「没人做过」用同一套证据门槛；2026-12-16 的逐篇重判见 `../10-literature/重判-按指南五问-2026-12-16.md`，结论是**17 篇全文中研究问题与本研究相交的为 0 篇**。把器材相似读成方向被做过，是这份台账最容易引发的误读。
This single index is shared by both language versions. Quotes are English in both; reading levels are stated per source.

> **术语约定 / terminology.** 正文量的那个东西叫**修复适用范围（repair scope）**：一个版本在一个输入域上实际触发某动作的场景集合。邻近工作对“这条经验什么时候能用”各有各的叫法 —— `applicability conditions`、`repair conditions`、`task conditions` —— **引他们的词时一律照他们的词写，逐字引文内部一个字母不改**；量我们的量时写修复适用范围。两者的区别本身是一条证据，不是一处术语不统一。
> Paper 4 measures **repair scope**: the set of scenarios in which a given revision actually fires a given action over a given input domain. Neighbouring work names its own slot differently (`applicability conditions`, `repair conditions`, `task conditions`); those names are quoted exactly as they wrote them and are never rewritten into our term.

**读法 / How to read.** 每条给：**标识**、**承重的逐字引文**、**阅读层级**、以及**引用时必须随身带的限定**。
`✓ 全文一手` = full text, first-hand in this project. `◐ 抽读到可判层级` = read to a judgeable level (the sections carrying the unit of analysis, outcome variable, referent and counting base, read verbatim). `✗ 未取` = not obtained in this project; the bibliographic record comes from one of the two source drafts and is **not independently verified here**.

> ⚠️ **本索引只收逐字材料与阅读层级。** 本研究自己的先导取证留在 `../15-measurements/PAPER4-pilot-report.md`，一手原始材料（提交哈希、行号、issue 号）留在两份正文的附录 B。
> This index holds verbatim material and reading levels only. This project's own pilot evidence stays in the pilot report; first-hand raw material stays in appendix B of each proposal.

---

## 一 · 被研究对象自己写下的话（一手 diff / issue / 评论）

**qwen-code `87270610a7`（#11049, 2026-09-05）提交说明，三句，本研究的起点（正文 §1 第四条链）：**

> *"`determineProvider()` has no Cerebras branch, so `api.cerebras.ai` falls through to the default provider, which ships the field verbatim — every multi-turn request that replays a thinking turn fails with `400 status code (no body)`."*
>
> *"The strip helper moves from `mistral.ts` to the shared `provider/utils.ts` **unchanged**."*
>
> *"Detection is hostname-only: Cerebras serves third-party model names (qwen-3.8-27b, gpt-oss-120b, llama-\*), so a model-name fallback would misroute other providers' models."*

【✓ diff 一手 / first-hand diff】三句同在一段提交说明里。第二句是「动作被一般化」的证据，第三句是「适用范围没跟着走、而它的理由是对的」的证据。正文 §1 第四条链引这三句。
**Note for the English version**: all three sentences come from one commit message; the second evidences the generalized action, the third evidences a correct, explicitly-reasoned condition that nonetheless stayed per-provider.

**qwen-code `762f603e9`（#3729, 2026-04-29）测试注释：** *"The provider must always send the field."* 【✓ diff 一手】

**qwen-code `7910a5bd4`（#3882, 2026-05-09）注释：** *"Mistral's OpenAI-compatible endpoint rejects non-standard `messages[].reasoning_content` fields."* 【✓ diff 一手】

**opencode `195158c34c`（#48843, 2026-09-13）第二次修复的断言：** `export const valid = /^[A-Za-z0-9]{9}$/`；测试断言 `calls.forEach((id) => expect(id).toMatch(/^[A-Za-z0-9]{9}$/))`、`expect(new Set(calls).size).toBe(ids.length)`、`expect(results).toEqual(calls.toReversed())`。【✓ diff 一手】

**goose `3fbea00fd4`（2026-09-28）提交标题：** *"fix(security): remediate GHSA-6mg9-3cvh-9939 (#12537)"*。
⚠️ **随身带的限定 / mandatory qualification**：该编号在仓库级与全局 advisory API **均 404**，**公告未核实**；这条时间线的第二段只有提交信息一手证据。The advisory id returns 404 from both the repository and the global advisory API; **this leg of the timeline rests on the commit message alone.**【✓ diff 一手；公告未核实】

**cline issue #8714 第 3 条评论（`aiuax`, 2026-01-19T20:00:04Z）：**

> *"An update: I also raised this issue with Venice.ai, and they've added support for the `developer` role for those models. As a result, **you'll no longer be able to reproduce this specific issue** with these models on their completion endpoint."*

【✓ 评论 API 一手】同 issue 第 2 条评论（`github-actions[bot]`, 2026-01-17T23:50:35Z）引的代码：`["o1","o3","o4","gpt-5"].some((prefix) => modelId.includes(prefix))`。关闭时 `state_reason = completed`，12 条时间线事件里零个关联 PR。

---

## 二 · 承重的外部文献逐字

### L1 · arXiv **2610.04921**, *Complex Agents, Shallow Tests: Demystifying and Enhancing Test Adequacy of Agent Harness in the Wild*

自陈范围 / self-stated scope：
> *"the first empirical study to systematically investigate the test adequacy of harness in real-world agentic systems"*
> *"The generality of our findings can be scoped to our studied agents."*

定义 / definition：LLM-dependent harness = harness code with a data or control dependency on model output。

🔴 **正文 §3.3 第一扇门承重的那两句（题库入选判据）/ the two load-bearing sentences in §3.3：**
> *"mining historical bug-fixing commits and retaining bugs whose patches involve LDH code"*
> *"we retain only bugs that cannot be exposed by any test in the buggy revision"*

🔴 **正文 §3.3 用的那条人工复核规则（它把本研究要测的事件写成假阳性）/ the rule that classes this study's target event as a false positive（its §8.1）：**
> *"Manual review identified typical false positives arising from fixtures that violated production-side agent-harness contracts or **assertions that assumed unsupported behavior**. ... fixtures and mocks must preserve production-established contracts to help the test reach the target in a valid way, and **must not demand behavior beyond existing contracts**."*

两个假阳性实例逐字（引上面那句时必须同时写出这个差别）/ its two FP instances, which must be quoted alongside：
> *"one test omitted a required command field from a tool-call payload but expected an undocumented fallback; another passed a bracketed IP literal to a helper whose caller supplies normalized hostnames."*

⚠️ **差别（正文 §3.3 必须同时写出）**：它的两个实例都是**无文档依据**的断言；本研究的义务来自**上游文档、协议规格或服务商自己的报错**。两者重合但不等同，重合处是：本研究要测的事件在那套会计里会被记成假阳性。**The difference must be stated: its FP instances are undocumented assertions, whereas this study's obligations come from upstream documentation, protocol specifications, or the provider's own error text.**

🔴 **正文 §4.4 复用的那条蒙眼规程（写成复用，不写成自创）/ the blinding protocol this study reuses rather than invents（its §7）：**
> *"we provide each technique with the buggy location (e.g., the functions or classes where the developer-submitted patch occurs) as the target code for test generation, **but without exposing the patch, bug description, or fixed-side implementation**."*

契约的来源是实现而不是上游文档（§6）/ its contracts come from the implementation, not upstream docs：
> *"...requires relevant code context to show how these harness contracts are implemented in agent codebase."*

缺陷判定口径（§8.1）/ its bug-detection criterion：
> *"A bug is considered plausibly detected only if the generated test fails on the buggy version but passes on the fixed version."*

构造事实：H-Bench = 250 条历史缺陷（Python 140 / TypeScript 110，10 个系统）；§8.2 的 100 functions per codebase 是为控成本选的；成本对比 $1.80 vs $10.84 per bug。
【✓ **全文一手**：§3–§5、§6–§7、§8、§9，2026-12-12】

### L5 · arXiv **2607.15684**, *Understanding Agent-Reactive Bugs at the Model-Harness Boundary*

> *"Accepted harness PRs mitigate AR bugs through **validation, tolerant parsing, prompt steering, registry checks, and runtime guards**."*
> *"many AR bugs manifest as silent errors without well-defined test oracles, which makes detection difficult."*
> 自陈范围：*"We cannot validate how users and developers detect, locate, and fix bugs without such information."*

构造事实 / construction facts：单位 = 一份缺陷报告；255 份人工标注；结果变量 = 症状×触发行为的分类 + 修复落在 harness 侧还是模型侧（二元）；终点变量止于「存在一个被合并的 harness PR」（62 个）。
【✓ 全文一手】
**正文引它支撑：** 附录 B.7「五个缓解模式名字全是动作」；§3.2「看真实历史修复吗」那一列的 ◐。

### L6 · arXiv **2611.39113**, *Repairing Model Context Protocol Software: Fix Patterns, Benchmark, and Agent Evaluation*

🔴 **正文附录 B.7 承重的两句（两级分工与碎片化计数）：**
> *"The groups locate the affected repair boundary, whereas the actions describe the change developers made at that boundary."*
> *"Nineteen patterns occur once and 30 occur at most twice."*（同处另一句：*"half of the patterns have at most two observations"*）

对象划界 / object boundary：excludes *"repositories that use MCP solely as a client, proxy, framework, or in tests"*。
另两句本研究让出 / ceded claims：*"Removing the symptom instead of repairing the behavior."*；*"A patch can satisfy incomplete tests while failing to restore the behavior required by the original issue, a longstanding concern in automated program repair."*
构造事实：Phase I 单位 = 一个 verified issue–repair record；221 fix-bearing issues → 197 可定位修复；10 groups × 60 action patterns；两次自陈不估计流行度。
【✓ 全文一手（本项目一手，30,808 词；见 `../10-literature/fulltext-four-missed-papers-2026-12-12.md` §二）】

### L7 · arXiv **2607.28871**, *Validation Evidence in LLM Repair Agents*

🔴 **正文 §3.3 第三扇门的立脚点 / the sentence this study stands on：**
> *"Evidence roles are assigned against the developer gold fix as reference standard, which introduces noise on tasks where the gold fix is **incomplete** or where **multiple valid fixes** exist."*

另两句：
> *"The gap between 'the agent ran a test' and 'the test targeted the defect' remains unmeasured."*
> *"A valid fail-to-pass test is still not a complete oracle: it can cover a single manifestation of the issue and steer repair toward a partial patch (Guo et al., 2026)."*

构造事实：G = *"the buggy code with the benchmark's gold patch applied"*；四个可比证据角色全部由 (B, G) 的通过/失败定义 → **本研究的对象本身就是 G，于是四格退化成两格**。
【◐ 抽读到可判层级（本项目一手）】

### L8 · arXiv **2607.00990**, *SWE-Doctor*（多面复现测试 / multi-faceted bug reproduction tests）

> *"We define each requirement as an observable behavior **stated in the issue report** that a correct patch should satisfy, such as an expected output, an exception condition, or a compatibility requirement."*

【✓ 全文一手】
**正文引它支撑：** §3.2 第四列的 ◐ 与附录 B.6「面取自 issue 报告，而一个还没人撞到的服务商在任何 issue 里都不会出现」。

### L9 · arXiv **2608.08239**, *The Replay Gap*

🔴 **正文 §4.4 省掉一次自证的那句 / the sentence that saves this study one self-validation：**
> *"across 11,702 replayed actions in 708 branches, 99.99% of return codes match and 707/708 branches reconstruct exactly — so environment reconstruction error is not a plausible source of the divergence we report"*

噪声地板 / noise floor（两个形式都逐字，两份正文 §4.4 引的是前一个短形式）：
> *"so even same-model replay is unsound on some serving stacks"*（§1 contribution 4）
> *"batched FP8 serving is not a deterministic oracle, so even same-model replay carries irreducible noise on some stacks."*（§4.4）
> *"Replay evaluation is structurally unable to observe any of these events, because none of them exist on the logged trajectory."*

⚠️ **随身带的限定（它自己写的）/ its own mandatory qualification：**
> *"Quantization differences (FP8 vs AWQ) entangle model capability with serving stack — our up/down comparisons are therefore between deployment configurations, not pure model scales."*

另一条**不得误引**的 / **do not misquote**：摘要那句 *"leaving only 3% of replayed states valid"* 只是 up 方向 swap@early 一个 arm（n=88）；contributions 写 3–8%；全 swap arm 的有效比例是 **3.2%–39.4%**。**正确写法：early-swap arm 约 3%，全 swap arm 3–39%。**
【✓ 全文一手】

### L10 · arXiv **2609.20804**, *An Empirical Study of Harness Design for Coding Agents*

harness 定义（不含防护层）/ its definition of harness, which excludes the guard layer：
> *"A coding harness is the software layer that turns LLMs into agents, comprising the control loop, tool interface, and context management"*

🔴 **正文附录 B.7 用的那句自划界：**
> *"Other operational mechanisms, such as permission handling, post-edit diagnostics, and stuck detection, are **held fixed to provide a common execution substrate**."*

另一句本研究让出：*"existing work typically evaluates harnesses as monolithic systems, leaving the effectiveness of individual components unclear"*。
自报的一处精度限制：*"Each setting is run once per task"*（176 个受控格，每格 n=1，无方差估计）。
【✓ 全文一手】

### L11 · arXiv **2610.24545**, *When Code Becomes an LLM Call*（调用点契约充分性）

> *"The distance between **82% and 5.3%** is the central result of this study"*
> *"**Measure adequacy, not presence. Guard counts are a poor proxy for protection.**"*
> *"without the sanitizer that an earlier XSS fix added to two sibling renderers"*
> 自陈快照：*"analyzed at **one commit each**"*；参照系自陈：*"a **normative reconstruction**"*

构造事实：496 个调用点 / 40 个 agentic 系统 / 13.4 MLOC；17,428 条人工判定。
【✓ 全文一手】
**正文引它支撑：** 让出（有检查不等于守住了、一次修复漏兄弟路径）；§3.2 第三列的 ◐；§3.3 第三扇门「它是快照，所以『那个范围后来够不够』在它的设计里没有估计量」。

### L12 · arXiv **2604.08906**（ASE'26, DOI 10.1145/3832783.3834378）

> *"our goal is **taxonomy construction rather than prevalence estimation**"*
> *"we determined the affected conceptual components based on the functionality of the modified code and **checked if each bug fix had corresponding test cases**."*
> *"Developers include tests more often for Orchestration than Intelligence (66% vs. 47%), **leaving the most bug-prone layer undervalidated**."*

构造事实：820 → 501 人工核验 → **409** 个已修缺陷；κ > 0.89；人工六人月。
【✓ 全文一手】

### L13 · arXiv **2505.20749**, *AgentIssue-Bench*

🔴 **正文 §4.4 那条关于世界的限制（“能跑成的那一部分有多大，本身就是一个要报的结果”）/ the world-level limit in §4.4：**
> *"External resources (e.g., agent-invoked tools, dependent libraries, or LLM providers) **may have changed since the issue was reported, making it impossible to reproduce the same failure**"*

另一条：*"(i) The nondeterminism of LLMs leads to unstable model outputs"*；入选判据第一条：*"The issue has been closed with a developer-committed patch to address the issue"*；规模：18 个系统、201 条 issue → 50 个任务、约 500 人时。
【◐ 抽读到可判层级（本项目一手）】
⚠️ **正确表述 / correct phrasing**：这是**关于世界的事实，不是关于我们工作量的事实**。可以跑，但能跑成的只是一个子集，而那个子集的大小本身就是一个结果。This is a fact about the world, not about our effort budget: the study is runnable, the runnable part is a subset, and the size of that subset is itself a result.

### L15 · Yin et al., *How Do Fixes Become Bugs?*, FSE'11

「一个修复后来又被修了一次」这个结果变量的定义出处；970 + 320 条人工裁决。【✓ 全文一手】
**正文引它支撑：** §3.5 RQ2 那块看不见的地方与 §5.2 的代理量边界。

### L18 · arXiv **2606.18168**, *All Smoke, No Alarm: Oracle Signals in Agent-Authored Test Code*

> *"test file counts substantially overestimate verification strength"*
> 威胁自陈：*"Our regex-based taxonomy classifies syntactic oracle signals in patch diffs, not complete source files"*

构造事实：86,156 个累积测试文件补丁 / 33,596 个 agent PR / 2,807 个仓库 / 五个 agent；**产品代码那一侧的 diff 在流水线里被丢弃**。
【✓ 全文一手】

### L2 · arXiv **2606.06324**, *From Failed Trajectories to Reliable LLM Agents: Diagnosing and Repairing Harness Flaws*

🔴 **正文附录 B.7 承重的那句（目前最大的同一现象实例，出自公开补充材料 `docs/motivation_study.md`）：**
> *"To identify repair strategies, the study selects **13,238 harness-related issues linked to concrete fixing commits or pull requests**. Two authors inspect issue descriptions **and associated code changes**, then use card sorting to group modifications with **similar targets and behavioral effects**."*

🔴 **唯一与“对谁生效”有关的位置在 §III-D 的 memory record 上，而且是自由文本（正文 §2.5 只引这一句，并写明那是他们的叫法）：**
> *"Each memory record contains the flaw record, implicated harness layers, repair specification, diff summary, results from pre-validation check and validation set assessment, the validation tasks that regressed, and **a natural language description of the task conditions under which the repair applies or does not apply**."*

repair specification 的三组字段（都不是适用前件）/ its three specification field groups, none an applicability precondition：
> *"(a) **Target and scope** binds the specification to a concrete flaw record, its implicated harness layers, selected repair operators, and representative diagnosis records."*
> *"(b) **Edit constraints** bind the operators' editable resource template to concrete harness artifacts in the target implementation, while listing forbidden artifacts."*
> *"(c) **Required behavior** ... describes the harness behavior that **must hold after** applying the candidate change."*

可直接引为既成事实的让出 / ceded as established（§VI）：
> *"For example, a lifecycle repair that preserves partial work can also change the evidence available to verification and **the conditions under which finalization should be accepted**."*

本研究的整个对象在它这里的待遇（§RQ4）/ how this study's object is treated there：
> *"Apart from **minimal model-provider compatibility handling required to execute the target APIs**, no target-model-specific harness repair is performed."*

⚠️ **三条使用限制 / three usage limits：**
1. **全文没有 Threats to Validity / Limitations / Future Work 任何一节**，可引的自限只有 *"**As an early effort to study agent harness reliability**, this work highlights the value of aligning runtime trajectories with harness implementations..."*（§VIII）。**对 L2 不能用「自陈强于词频」那条规则，只能摊构件**（正文附录 B.7 如此处理）。
2. **全文没有 *specification consolidation* 这个步骤。** *Harness Flaw Consolidation*（§III-B 2）合并的是**诊断**，索引键是 implicated harness layer，判据是 root cause + supporting evidence；与 repair specification 是两件事，不得并称。
3. **artifact 级事实只作附录旁证，并带两条限定**：公开发布版 `main` 分支 `OperatorDefinition` 的字段为 `family / summary / target_defect_classes / target_metrics / regression_risks / static_checks / rollback_conditions / *_allowed_paths / validation_thresholds`，无「这个动作什么时候才该生效」一项；`build_memory_entry()` 的键里最接近的是 `improved_ids` / `regressed_ids`（一串任务 id）。限定一：**无法核实这是不是产出论文结果的那一版**；限定二：散文与制品的这处不一致**不得写成对作者的指责**。

构造事实：TCR on held-out split，三次独立运行均值，+6.3% 到 +18.4%；RQ2 诊断准确率五维，Fleiss' κ 0.73–0.80，80 条轨迹；四个 benchmark 共 710 条抽样任务；motivational study = 30 个系统 / 约 57,780 条开发记录 / 26,174 条 harness 相关（45.3%）/ 13,238 条关联具体修复提交或 PR；分类器审计 300 条 precision 97% / recall 94%。
【✓ **全文一手 + 公开 artifact 一手**，2026-12-12】

### L3 · arXiv **2610.04658**, *RETRACE: From Entangled Repair Histories to Reusable Experience for CI Repair*

🔴 **正文 §3.2「拆成动作与适用范围两半吗」那一列全表唯一的 ✓，出处是这三处：**
> L2 表示：*"Details such as dependency versions, configuration requirements, API assumptions, and workflow structure are kept **only when they determine whether the strategy applies**."*
> L3 表示：*"The pattern removes repository-specific identifiers and implementation details while preserving the general failure mechanism, diagnostic signals, artifact roles, repair principles, **applicability conditions**, and historically observed follow-on problems."*
> 检索闸（§3.3 / Appendix B.1.3）：*"Because semantic similarity does not guarantee applicability, an LLM further compares each candidate with the target evidence and retains only experience whose failure mechanism, **repair conditions, and assumptions** match the target."*

L3 的 prompt 模板把 `applicability conditions` 列为九项必填输出的第三项，并另有一个证据来源字段（**这是他们的字段名，正文 §2.5 照引**）：
> *"Each pattern should contain: - failure type and generalized failure pattern; - underlying failure mechanism; - **applicability conditions**; - observable diagnostic signals; - generalized repair approach; - ordered repair steps; - verification guidance; - **supporting historical evidence**; and - relevant dependent or follow-on changes."*

🔴 **正文 §3.3 第二扇门的真值（真正外部，所以不得用「用补丁检验补丁」反驳它）：**
> *"Each generated patch is applied to the failing revision and evaluated by rerunning the complete GitHub Actions workflow; **an instance is resolved only if the workflow passes**."*

🔴 **正文 §3.3 让出提出权的那一句 / the sentence whose authorship this study cedes：**
> *"**Information originating from historical repairs is retained as guidance rather than treated as evidence that the same condition necessarily holds in the target repository.**"*（Appendix B.1.4）

另一条让出 / another ceded claim：
> *"A concrete repair record preserves implementation details, but these details may not transfer when repositories use different files, symbols, dependencies, or code structures."*

抽象忠实度只写成设计约束、从不被测量 / fidelity is a design constraint, never measured：
> *"The higher-level representations must remain supported by the lower-level repair evidence and do not introduce new repair information."*（§3.2）

构造事实：唯一与抽象层级有关的测量是 Pass@1（L1 26.0% → L1+L2 28.0% → L1+L2+L3 30.5%，Δ +4.5 pp，固定 200 条子集）；CI-Repair-Bench = 565 条 PR 级 CI 修复 / 101 个仓库 / 12 个失败类别 → 157 条历史 + 408 条评测目标；全文零处人工标注、零处标注者间一致性、零个忠实度指标。自陈优先权：*"To our knowledge, it is the first approach to reconstruct and reuse problem-level repair experience from multi-commit CI histories."*
⚠️ **对它只能用「这个结果变量在构造上不可分解」关门，不能说它的真值更弱。**
【✓ **全文一手（含全部附录与三组 prompt 模板）**，2026-12-12】

### L25 · *Testora: Using Natural Language Intent to Detect Behavioral Regressions*, ICSE 2026（arXiv **2503.18597v3**, DOI 10.1145/3744916.3764527，单作者 Michael Pradel, CISPA）

**阅读层级（照抄，不许简化）：** **全文一手** —— `https://arxiv.org/html/2503.18597v3`，9,973 词，§1–§6 与 Data Availability 逐字读完。同时必须注明三件没看的：**Figure 2 / 7 / 8 是图像，未查看**（本项目关于其 §3.5 的结论来自正文叙述，不是读图）；**Table 2 的 30 行是结构化提取，不是行文精读**；**ICSE camera-ready PDF 未下载，未与 arXiv v3 逐字比对**（「v3 即录用版」是推断，不是验证）。ACM DOI 返回 **403 Forbidden —— 是 bot 拦截，不是收费墙，ACM 侧 open/paywall 状态未确认**。
Reading level: full text of arXiv v3 read verbatim (§1–§6 and Data Availability); Figures 2/7/8 not viewed as images; Table 2 structurally extracted, not close-read; the ICSE camera-ready PDF was not downloaded or compared against v3. The ACM DOI returns 403 Forbidden, which is bot blocking; whether ACM serves it open or paywalled is unconfirmed.

🔴 **必须让出的优先权（正文 §3.3 引为既成事实）/ the priority that must be ceded：**

> *"We are the first to present the idea of using natural language artifacts associated with a code change as the basis for a regression testing oracle."*（§1）

**本文的独立契约是这条路线的下游。** delta 只能定在两处构造性的：(i) **输出等价关系** —— 它只有精确字符串相等，并把非确定性整类丢弃；(ii) **把适用范围从自由文本提升为一个被表示、被测量的量**。
⛔ **不许**把 delta 定在「它没做 agent harness」（语料差异，扩语料即可）或「它没做排序」（artifact 里有未评估的排序实现）。

🔴 **它自己划的语料界（正文 §3.1 引）/ its own corpus boundary：**

> *"Libraries: ... we discard projects that are end-user applications, frameworks, and tutorial-style projects."*（§3.1；§4.1 再自限到接口定义清楚的 API）

它自己把编程智能体的 harness 留在了界外 —— 这是「自划界」那一段的第四个实例。

🔴 **范围信息的唯一入口（正文 §3.3 引）/ the only way scope information enters：**

> *"Consider the stated purpose and logical implications of the PR"*（artifact 的 Q5）

⛔ **措辞必须照这句写，不许写成「Testora 看不见范围」** —— 上面这半句评审能拿来反驳。正确措辞：**范围信息可以作为自由文本进入它的 oracle，但从不被表示、从不被隔离、从不被测量，因此它不产出任何关于范围的量。**
Scope information can enter its oracle as free text, but is never represented, never isolated and never measured; it therefore produces no quantity about scope.

**五道排除，不是等价关系（正文 §3.3 承重，逐条带节号）：** 生成测试时 prompt 禁止 non-determinism（§2.4.2）→ 精确字符串相等（§2.5）→ 两边都抛异常的用例丢弃（§2.5 step 1）→ 复跑杀 flaky（§2.5 step 2）→ 人工复核 Q1/Q2 把 minor 与非确定性差异归入 intended（§2.6.2）。**它的 Q2 在本项目的场景里必须反过来问**：它问「这个差异是不是非确定性造成的？是 ⇒ intended ⇒ 丢弃」，而在我们的场景里非确定性是全集，照搬等于把样本丢光；要换成「两个输出是不是落在同一个可接受集合里」。**而它没有「可接受输出集合」这个概念**：`SelectExpectedBehaviorPrompt` 强制在两个输出里二选一，没有「都对」这个选项。

**分母与规模：** 1,274 个 PR → 749 过滤 → **525 详查** → 100 有行为差异；oracle 准确率另一个分母是 **164 条人工标注**；每个 PR 执行 76–135 次测试。

**oracle 不能当判决器（正文 §4.5 引）：** 默认配置精确率 **55%** / 召回率 **67%**（GPT-4o-mini、multi-question），单标注者、无第二编码者、无 κ（§4.2 自陈 threat）。只能当候选筛选器或加弃判。**反直觉实测：multi-question 并不总赢** —— GPT-4o 上 single-question 的 F1 更高（**71% 对 53%**），作者选 multi-question 的理由是 precision/recall 更平衡。照搬这种多问结构必须自己做消融。

**可借用的（正文 §4.4 引）：** §2.6.1 的九项 context pack，尤其是用 LSP 把被调函数的 docstring 拉进来当「这个调用合不合法」的判据。搬到本项目：把被改动路径对应的供应商兼容性文档与协议版本说明拉进来，当「这个请求形态在这个供应商、这个版本下合不合法」的判据。

**RQ4 的具名弱基线（正文 §4.6）：** artifact 里有 `src/testora/prompts/PRRegressionBugRanking.py` 与 `RegressionFinder.py:555` 的 `filter_and_sort_prs_by_risk()`，让 LLM 只看 PR 标题给回归风险排序。三个限定必须同时写明：**released artifact 里是死代码**（该函数全文件只在第 555 行出现一次，无调用点）、**论文一字未提**、**没有任何 RQ 评估它**。正文记作「LLM 标题风险排序，按 [9] 的 artifact 实现、但该 artifact 未对其作评估」。

**paper ↔ artifact 两处不一致（引用时按论文为准并注明）：** `select_expected_behavior()` 在代码里被真实调用（`RegressionFinder.py:524`），但**论文 §2 没描述这个组件**，§3.2 把这个区分写成人工完成的；artifact 默认 prompt 是 **V7**，文件头注释写它是为 **GPT-5** 优化的，而论文 Table 5 的数字是 GPT-4o-mini / GPT-4o / DeepSeek-R1 —— **要复现它的 precision/recall 必须用论文配置，不能跑 artifact 默认值。**

### L4 · arXiv **2609.20625**, *Chronicle: Cut-Point Replay for Regression Testing of LLM Agents*（v1, cs.CL, 2026-09-17）

**阅读层级（照抄，不许简化）：** **全文一手** —— 6 页全部正文 + 图表题注 + 参考文献 + Limitations + Ethics + Appendix A，26,215 字符，自行 `pdftotext` 抽取后逐行读完，PDF SHA-256 `be1488d443463c08bbc0ae76c9be1f8ce96e132efff0a50c812020d40f6ee6b6`。**Figure 1–5 为矢量/文字绘制，节点文字与题注逐字读到，但未将页面渲染成图片查看** —— 箭头方向、框线与空间排布是从节点文字顺序与题注推断的，不是看到的；**Figure 1 的代码块缩进为重建**。
**书目纪律：** 作者 Tisha Chawla、Susheem Koul（equal contribution），页首机构印 **Microsoft**，但两个联系邮箱是校友邮箱（`@vitalum.ac.in`、`@alumni.bits-pilani.ac.in`）。**PDF 内无任何 venue 字样，按未见同行评审处理，不要写成 Microsoft 的工作。** artifact 风险高：`https://github.com/theagentplane/chronicle` 存在、MIT、26 stars、最后推送 2026-11-14、未归档 —— 自造重放器必被问「为什么不用它」。
**论文列举 vs 实际评估两处落差，引用一律以 Limitations 为准：** §2 说一次 router change 被对着录制轨迹检验，而 Limitations 承认 fixture 里没有 routing（*"without the loops, retries, or multi-agent routing that motivate this work"*）；§2 说场景 *"derived from recorded failures rather than constructed"*，Limitations 说 *"The benchmark is small and **self-constructed**"*。

🔴 **方法新颖性归它与更早的 Temporal（正文 §3.1 引为既成事实）：**

> *"Its unit is the boundary: a point where the agent calls the model, calls a tool, or makes a routing decision, which is exactly where a rerun can diverge."*（§3）
>
> *"Each execution of a boundary, a crossing, is saved as an immutable envelope holding its input, its output, and the metadata needed to detect drift, such as the model version and sampling parameters."*（§3.1）
>
> *"Crossings are addressed by boundary name and occurrence, so a boundary crossed three times in a loop yields agent[1], agent[2], and agent[3]."*（§3.1）
>
> *"Temporal's replay tests also re-run changed workflow code against a recorded event history, and Chronicle adapts this selective-replay idea to agent boundaries, with indexed crossings and a freely chosen live set."*（§2）

⛔ **因此不得在重放机制上主张新颖性** —— 链条是 Temporal → Chronicle → 本文。正文的写法是复用并扩展（streaming、并行工具调用、异常重抛、live boundary 接真模型），**不是「它不够用所以我们另造」**。

🔴 **「不执行就判不了」已有数字，正文 §1.2 引为 prior art：**

> *"A baseline that stubs every boundary with its recorded return never re-enters the tool, so its verdict cannot depend on the tool's code: the mock returns the recorded unsafe result whether or not a gate exists. On all 6 incidents it fails the unguarded code, the guarded fix, and the benign edit alike (Table 2)."*（§4〈Why cut-point, not per-boundary mocks〉）

full-stub 两格：`Passes fix + benign edit 0/6`、`Mutants killed 0/192`。**差别措辞**：它证明的是不执行就判不了（因果链截断在工具之前）；本文测的是执行了、局部契约也过了，模型的后续自主决策仍然分叉 —— 它到不了那里，**因为它那里没有自主决策**。

🔴 **它没做、而本文要做的（正文 §3.1 的四块增量 + 第五块）：**

> *"Determinism here is partly by construction: the released agents replace the model with a deterministic stub, so we do not measure reproduction on a live non-deterministic provider."*（Limitations）
>
> *"a candidate fix is evaluated against the past incident rather than by steering a live run"*（§2）
>
> *"Evaluation is scoped to these 6 incidents; we do not claim reproduction rates for traces outside the suite."*（§4）

四块增量：真实 harness 代码修复作为被测变更（它的变更对象是 agent 自己的 tool 函数，全文零出现 Claude Code / Cline / Gemini CLI）· live boundary 接真实本地模型自主选下一步（机制支持、从未实测）· 配对任务完成率差（§4 七项指标里没有任何任务层指标；fixture 是 `model → tool → model` 三步定长，无任务目标、无终止条件、无预算）· 从任务起点自由运行估实际到达率（世界观上回避）。第五块：可成功重放的比例 + 失败原因计数（它明文拒绝给，只有定性清单：streaming / 并行工具调用 / 异常重抛 / 隐藏状态 / 保序重排 / 未标注调用点，**零计数**）。

🔴 **本文要固定而它明确不覆盖的那一类状态（正文 §4.4 第一步引）：**

> *"An envelope stores a boundary's input and output, not the work inside it, so replaying it is faithful as long as its output depends only on that recorded input; a boundary that reads hidden state, such as a clock or a database, is the exception."*（§3.1 末）
>
> *"The guarantee is conditional on coverage: an unmarked non-deterministic call runs live and escapes the check."*（§3.2 末）
>
> *"Chronicle serves the kth crossing of a boundary its kth recorded envelope, so if a stubbed boundary is crossed more or fewer times than recorded (an extra loop, a dropped retry) lookup fails and replay raises. This per-name count check does not detect a reordering that preserves each name's count. An order-sensitive digest over the stubbed crossings would close this gap cheaply; it is not part of the release evaluated here."*（§3.2）

它固定的是 boundary I/O，不是进程状态；**随机种子不固定**（model version 与 sampling parameters 只作 drift 元数据）。

**⚠️ 两条正交的轴，论证时不许混（正文 §4.4 第二步写明）：** 它自诊的瓶颈是录制输入的覆盖度，逐字 *"The unkillable mutants reflect a coverage limit of single-incident fixtures: each recording exercises one input."*（§5），它认为多录几条 trace 就能解决；本文主张的是多录 trace 解决不了模型自主性带来的那一类不一致。混写会被评审打成「那你多录几条不就行了」。

**可借的纪律，连代价一起引（正文 §3.3）：** *"The other 31 change output fields the assertion deliberately ignores, such as the status label, while still blocking the action, so no surviving mutant lets the recorded unsafe action through."*（§5）—— 断言只盯不变量、显式声明忽略哪些字段，代价是忽略过宽会放过 mutant（31 个幸存者即由此而来）。⛔ 它那个 LLM-as-judge **不能当判据引用**：*"its reliability is not evaluated here"*（§3.3，Limitations 重申）。

**四样东西：** 单位是一个「录制 trace × 代码版本」对 → 一个 fail/pass 判决（*"A method receives a recorded trace and a code version and returns fail or pass."*，§4），**单位里没有模型这一维**；记的值是七项（fault-detection rate / determinism / provider 成本 / recording 开销 / 墙钟时间 / 标注覆盖率 / mutant 杀死比例），**无一项任务层**；真值是作者连同 incident、guard、断言一起写的，自陈 *"Because the incidents, guards, and assertions were written together, these outcomes validate the mechanism on curated incidents rather than measure fault detection in general."*（§4）；分母 6 / 18 / 12 / 192 / 82 / 30 / 20 **全部自产，无总体抽样** —— 对比表「从多少个里数出来的」那一格因此是 ◐。

### L24 · arXiv **2607.16024v1**, *DiffTestGen: Change-Directed LLM-Based Testing for Exposing Behavioral Differences*（Hu, Cadar, Pradel）

**阅读层级：** **全文一手**（12 页，约 9,473 词）。arXiv 无 comments 字段，**未标注投稿或录用会议**。

⚠️ **必须主动让步，措辞照抄（正文 §3.4）：**

> DiffTestGen 的 union coverage 是**范围移动可被观测的必要条件**，而不是范围移动的**度量**。

理由：两侧（老/新）的 changed-line 覆盖在第一步就被相加成一个标量，全文从未分侧报告；而且它数的是**行**，不是**输入**。

⚠️ **构念切开：** 它唯一的分解是 public / private / special method，那是**改动函数对测试工具的可达性**，不是**动作对运行时输入的适用性**。两者极易混淆，正文必须显式切开。

⚠️ **我们的 diff 基线据此升级（正文 §4.6）：** 朴素 diff 文本只到 251 PR，加静态可达性到 330，再加 changed-line 覆盖反馈到 350 —— **最强的 change-anchored 信号是 changed-line coverage，不是 diff 本身**。主对照实现改为「按候选场景对 changed lines 的 union coverage 降序排」并标出处，另留一个 diff-size 基线作下界。

🔴 **可引的两条（均对本文有利）：**

> *"Unlike this design, DiffTestGen adopts a simpler and more general notion of closeness based purely on line distance, without relying on control-dependence or conditional structures."*（§V-A，它主动放弃控制依赖推理并写成取舍）
>
> *"such changes are unlikely to be captured when targeting behavioral changes"*（§III-C1，对三法皆败的 69 个 PR 归因，类别里有 "compatibility adjustments"）

后一句是它用自己的数据说明**纯差分执行对兼容性调整这一类改动是盲的**，而这一类正是本项目语料的主干。

**四样东西：** 单位是一个真实 GitHub PR；记的值是能否生成暴露行为差异的测试；真值是两版执行结果之差加人工复核；分母 **463 个 PR**（继承自前人数据集：Testora data 439 + ChaCo data 34，**重叠 10 个**）与 15,055 个生成测试；成本每 PR 31,260 tokens / $0.041 / 15.86 分钟。被测是确定性 Python 库（keras / marshmallow / pandas / scipy），LLM 在这里是测试生成器不是被测对象 —— 所以「在别的合法模型行为下还成立吗」那一格填 **“—”**（不适用），不是 ✗。
⛔ **不要试图跑它的代码**：Python 专用（AST、命名约定判 public/private、per-commit Python 隔离环境），主流 harness 是 TypeScript。**借 metric，不借 tool。**

### L26 · arXiv **2608.00378v2**（2026-12-08）, *CASPER — Change-Aware Slice Prioritization for Efficient Regression Testing of LLM-based systems in the software issue resolution domain*（Muse, Briand, Lu, Gallaba；Ottawa + Huawei Canada）

**阅读层级：** **全文一手**（53 页，26,718 词），ACM 期刊投稿格式，replication package **尚未公开**。
**📕 书目更正：** 标题此前记作 *"...Regression Testing of LLM-based Systems"*，**漏了后半段限定语** `in the software issue resolution domain`。以 v2 全文为准，合成总书目时统一。

🔴 **必须让出的两处（正文 §3.4 明写）：**

1. **预算受限的 top-k 排序评估不是新的。** §3.5.1 的 `K ∈ {10%, 25%, 50%, 75%, 90%, 95%}` + Recall@K + AURC 已经做完 —— 正文直接采用并引用它的评估协议（同领域、Briand 组、现成标准），新颖性全押在排序键上。
2. **「一次变更同时让一批场景变好、另一批变坏」不是新发现。** Table 3 每个 dataset 都同时有 regressed 与 improved slice（model change：42 个 impacted 里 18 regressed、24 improved），而 R/I/NC 是它的**第一排序键**：

> *"Because model outputs are probabilistic, a new version can improve overall accuracy while still mispredicting cases it previously got right."*（§1）

**与它的区分只有三条，第三条最强：** 因 vs 果（它按执行受影响排，我们按场景归属变化排）· 事后 vs 事前（它的分组来自实测，我们要求先预测再检验）· **无条件 vs 条件化** —— 它四次变更全部是单 YAML 文件的无条件全局编辑（Appendix A.1/A.2 可核），**在它的语料里「适用范围」这个变量根本没有变异，全是全集**；我们把一个常量变成了变量。

🔴 **对本文有利、可直接引的两条：**

> *"Future work will investigate the applicability of CASPER under a broader range of LLM-based system changes, including modifications to retrieval components, **tool integrations**, and inference configurations."*（§7，作者自己把工具集成变更划进未覆盖区）
>
> *"the contributions of CASPER's components are change-dependent rather than uniformly beneficial."*（它报自家负面结果：16 个配置里 1 个输给随机 —— model change N=2，AURC 0.4042 vs 0.4615，相对降 12.43%；消融不单调有利）

⇒ **本文 RQ4 若出现混合结果，有现成的引用支撑。**

**四样东西：** 单位是一个 test slice；记的值是 Recall@K 与 AURC；真值是 SWE-bench 二值 `patch_success`（**无等价关系**，τ=0 最敏感档，作者自承真值标签在重复执行下是否稳定没做）；分母 **1 个被试系统（mini-swe-agent）/ 4 次变更 / 每次 500 个实例 / 49·49·34·64 个 slice / 59 个 regressed slice**，约 4000 次 agent 执行建真值。对象那一格是 ◐：主被试确实是 agent harness，但只有一个，另一次到 OpenHands 的移植演示无任何定量结果，作者自陈 *"does not establish its general effectiveness"*。「那次复用是维护者自己做的吗」填 **“—”**：它那里没有「复用」这个概念，change ≡ 不可再分的版本序对 (V0, V1)。

### 其它作既成事实引用的（全文一手）

- **arXiv 2606.28430**, *Building to the Test: Coding Agents Deliver What You Check, Not What You Requested* —— 「agent 交付你检查的东西」已被命名并展示；自限：*"Prevalence remains an open question across other agents, signals, and model families."*
- **arXiv 2608.08413**（Tangent, ASE'26）—— 未来工作逐字 *"supplementing exact-output oracles **with invariants**, quantitative constraints, and relations across executions or implementations"*。**本研究是这条建议的一个实例，不是它的提出者。**
- **IEEE Software**, *All Green, Still Broken* —— *"touching a test is not the same as adding the right one"*；*"It does not show whether that test sits where the defect can return."*
- **arXiv 2609.31288**（模型退役迁移）—— 写死的模型标识占 94%；参照系是三家服务商官方的退役公告与日期（一个真正的外部日历）。
- **arXiv 2609.37864**, *AgentBug-Smith* —— 真实 issue–patch 对、可执行 harness 案例、技能提炼与未见仓库评价。
- **arXiv 2604.17699**, *SelfHeal* —— 修复模式与含适用条件的规则。【◐ 前轮全文，本轮未重读】

---

## 三 · 🔴 本项目未取全文的工作：判定一律条件性

> **本项目的硬规则：相邻工作是否已经回答某一问，只能建立在全文上。** 下列各篇的书目记录来自两份外部原稿，**本项目未独立核验其作者、刊物与年份**，正文对它们的陈述一律用「报告」「提出」「按其描述」等限定语气，**不得写成「它不涉及」**。
> **Project rule**: whether a neighbouring work already answers one of our questions can only be judged on full text. For the entries below, the bibliographic record comes from the two source drafts and is **not independently verified here**; the proposals therefore hedge ("reports", "proposes", "as described") and never assert what these works do *not* do.

| 账本号 | 标识（原稿给出） | 为什么它要紧 | 本项目层级 |
|---|---|---|---|
| **L14** | He Ye, Matias Martinez, Martin Monperrus, *Automated Patch Assessment for Program Repair at Scale*, EMSE, DOI 10.1007/s10664-020-09920-w | 正文 §3.3 第三扇门与 §5.2 用它作「用参照实现生成保留测试判断过拟合」的标准办法，**按其描述转述，不写它没做什么** | **✗ 未取全文** |
| **L20** | arXiv **2606.10388**, *Right Family, Wrong Skill: Evaluating Risk Exposure in Agent Skill Retrieval* | 相近技能之间的适用范围与契约冲突 | **✗ 未取全文** |
| **L21** | arXiv **2604.10345**（Argus，理由恢复）；arXiv **2510.04494**（NaturalEdit，自然语言表示的语义损失）；Getafix（2019） | 同上，另一个 ✓：理由覆盖、无依据补充、自然语言表示的语义损失与上下文约束 | **✗ 未取全文** |
| **L22** | arXiv **2506.10484**, *ExpeRepair* | 「具体案例 + 抽象经验并用」已经做过 —— 不得把它当新方法 | **✗ 未取全文** |
| **L23** | Hongwei Li, Yongjun Wang, *Big Data and Cognitive Computing* 10(2):60, DOI 10.3390/bdcc10020060 | 原因索引的修复模式 + 静态 issue 上下文 + 自然语言建议 + 人工评价 | **✗ 未取全文** |

**合起来的后果 / combined consequence：** L2、L3、L6 已读到全文（见上节）；仍未取全文的是 L14、L20、L21、L22、L23 与 L27–L30（**L4、L24、L25、L26 本轮均已取得全文，见第二节**）。其中 **L20 与 L21 的优先级最高**：对比表「看的那次复用是维护者自己做的吗」那一列上它们是唯一两个 ◐，而那一列是本篇的落脚处。L4、L24、L25、L26 取得全文之后，对比表里只剩 L14、L20、L21、L27–L30 对应的七行留空，**在取得全文之前继续整行留空，不得用摘要填格**。排序那一列现在已有一个 ✓（L26）与一个 ◐（L24），**所以排序本身不再是缺口**：正文 §3.4 改为采用 L26 的评估协议，新颖性只押在排序键上。按本项目规则，对这几篇一律不写它们没有做什么。

### 本轮新增：RQ4 带进来的排序文献与三篇更早的软件工程文献

| 账本号 | 标识 | 为什么它要紧 | 本项目层级 |
|---|---|---|---|
| **L27** | arXiv **2610.11835**, *On the Risks of using LLM-Generated Tests for Regression Testing* | 生成测试会把缺陷固化成预期行为 —— RQ4 用模型生成候选，所以这条是必须随身带的风险 | **✗ 未取全文** |
| **L28** | Kim 等, *An Empirical Study of Code Clone Genealogies*, 2005 | 追踪相似代码随版本分化与合并的现成形式 | **✗ 未取全文** |
| **L29** | Meng, Kim & McKinley, *LASE: Locating and Applying Systematic Edits by Learning from Examples*, ICSE 2013 | 把编辑操作与「这段编辑适合用在哪些上下文」分开的现成形式 | **✗ 未取全文** |
| **L30** | Park 等, *An Empirical Study of Supplementary Bug Fixes*, MSR 2012 | 初次修复与补充修复的关系 | **✗ 未取全文** |

> **编号说明 / numbering**：L 编号按本台账；正文用 [1]–[28] 编号，对照见下表。本文件此前记过「无 L16、L17、L19」，与正文台账不符 —— 现按正文台账统一：L16 = SelfHeal，L17 = AgentBug-Smith，L19 = 模型退役迁移。


---

## 五 · 正文编号与台账号对照 / Reference numbers ↔ ledger ids

两份正文附录 C 用 [1]–[28] 编号；本台账用 L 号。对比表（正文 §3.2）里**整行留空**的，层级列写的就是原因。

| 正文 | 台账 | 标识 | 层级 | 对比表 |
|---|---|---|---|---|
| [1] | L28 | Code Clone Genealogies (2005) | ✗ 未取全文 | 整行留空 |
| [2] | L29 | LASE (ICSE 2013) | ✗ 未取全文 | 整行留空 |
| [3] | L30 | Supplementary Bug Fixes (MSR 2012) | ✗ 未取全文 | 整行留空 |
| [4] | L2 | arXiv 2606.06324 | ✓ 全文 + 公开 artifact | 有符号 |
| [5] | L3 | arXiv 2610.04658 (RETRACE) | ✓ 全文（含附录与 prompt 模板） | 有符号 |
| [6] | L1 | arXiv 2610.04921 | ✓ 全文 | 有符号 |
| [7] | L4 | arXiv 2609.20625 (Chronicle) | ✗ 未取全文（仅核对摘要） | 整行留空 |
| [8] | L24 | arXiv 2607.16024 (DiffTestGen) | ✗ 未取全文 | 整行留空 |
| [9] | L25 | Testora (ICSE 2026 / arXiv 2503.18597v3) | ✓ 全文一手（未看项见第二节） | 有符号 |
| [10] | L26 | arXiv 2608.00378 (CASPER) | ✗ 未取全文 | 整行留空 |
| [11] | L27 | arXiv 2610.11835 | ✗ 未取全文 | 整行留空 |
| [12] | L5 | arXiv 2607.15684 | ✓ 全文 | 有符号 |
| [13] | L6 | arXiv 2611.39113 | ✓ 全文 | 有符号 |
| [14] | L7 | arXiv 2607.28871 | ◐ 抽读到可判层级 | 有符号 |
| [15] | L8 | arXiv 2607.00990 (SWE-Doctor) | ✓ 全文 | 有符号 |
| [16] | L9 | arXiv 2608.08239 (The Replay Gap) | ✓ 全文 | 有符号 |
| [17] | L10 | arXiv 2609.20804 | ✓ 全文 | 有符号 |
| [18] | L11 | arXiv 2610.24545 | ✓ 全文 | 有符号 |
| [19] | L12 | arXiv 2604.08906 (ASE'26) | ✓ 全文 | 有符号 |
| [20] | L13 | arXiv 2505.20749 (AgentIssue-Bench) | ◐ 抽读到可判层级 | 有符号 |
| [21] | L15 | Yin et al., FSE'11 | ✓ 全文 | 有符号 |
| [22] | L18 | arXiv 2606.18168 | ✓ 全文 | 有符号 |
| [23] | L19 | arXiv 2609.31288 | ✓ 全文 | 有符号 |
| [24] | L17 | arXiv 2609.37864 (AgentBug-Smith) | ✓ 全文 | 有符号 |
| [25] | L16 | arXiv 2604.17699 (SelfHeal) | ◐ 前轮全文，本轮未重读 | 有符号 |
| [26] | L14 | Ye et al., EMSE | ✗ 未取全文 | 整行留空 |
| [27] | L20 | arXiv 2606.10388 | ✗ 未取全文 | 整行留空 |
| [28] | L21 | Argus / NaturalEdit / Getafix | ✗ 未取全文 | 整行留空 |

正文未编号但作既成事实引用的：arXiv 2606.28430、arXiv 2608.08413（Tangent）、IEEE Software *All Green, Still Broken*、L22（ExpeRepair）、L23（BDCC 10(2):60）。

**留空的读法 / how to read a blank row.** 对比表里一行全空，意思是**本项目没读到能判断那四样东西的层级**，不是那篇工作没做这些事。正文因此对这些工作一律用「按其描述」「报告」「提出」，**不写它们没有做什么**；“给候选输入排过序吗”这一列正是如此：有符号的行全是 ✗，而真正做排序的 L24–L26 整行留空，所以那一列只用来标出排序依据的差别，不用来主张缺口。

---

## 四 · 书目更正（与本篇相关的，合成总书目时必须统一）

照 `../10-literature/bibliography-corrections-2026-12-12.md`：

1. Tangent（2608.08413）的最终人工标注语料是 **12 个项目**，164 是中间步骤的输出；Phase 4 另有一道 *"at least 20 test modules"* 的闸。
2. Bailey & Cadar ICST'25 的真实标题是 ***Code, Test, and Coverage Evolution in Mature Software Systems: Changes over the Past Decade***。
3. *Works For Me!* 是 **MSR 2014**，不是 ICSM 2014；它与 Rahman et al. 的 **EMSE 2022** 是两篇不同的论文，不得合并引用。

**一条方法学纪律**（本项目既有教训）：引一个数字时，必须同时记下它是哪一步的输出、它的类别是否穷举、以及它原句在论证里承担什么。
**One discipline carried over**: when quoting a number, record which pipeline step produced it, whether its categories are exhaustive, and what load its original sentence carries.
