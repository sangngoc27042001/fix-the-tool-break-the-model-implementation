# 第④篇：逐字引文与阅读层级索引 / Verbatim quote index and reading levels

**中英两版共用这一份。** 两份正文只引结论与短句，精确引文全部在这里。
This single index is shared by both language versions of Paper 4. Quotes are English in both; reading levels are stated per source.

**读法 / How to read.** 每条给：**标识**、**承重的逐字引文**、**阅读层级**、以及**引用时必须随身带的限定**。
`✓ 全文一手` = full text, first-hand in this project. `◐ 抽读到可判层级` = read to a judgeable level (the sections carrying the unit of analysis, outcome variable, referent and counting base, read verbatim). `✗ 未取` = not obtained in this project; the bibliographic record comes from one of the two source drafts and is **not independently verified here**.

> ⚠️ **本索引只收别人已发表工作的逐字材料。** 本研究自己的先导取证留在 `../15-measurements/PAPER4-pilot-report.md`，一手原始材料（提交哈希、行号、issue 号）留在两份正文的附录 A。
> This index holds only other people's published material. This project's own pilot evidence stays in the pilot report; first-hand raw material stays in appendix A of each proposal.

---

## 一 · 被研究对象自己写下的话（一手 diff / issue / 评论）

**qwen-code `87270610a7`（#11049, 2026-09-05）提交说明，三句，第④篇的起点：**

> *"`determineProvider()` has no Cerebras branch, so `api.cerebras.ai` falls through to the default provider, which ships the field verbatim — every multi-turn request that replays a thinking turn fails with `400 status code (no body)`."*
>
> *"The strip helper moves from `mistral.ts` to the shared `provider/utils.ts` **unchanged**."*
>
> *"Detection is hostname-only: Cerebras serves third-party model names (qwen-3.8-27b, gpt-oss-120b, llama-\*), so a model-name fallback would misroute other providers' models."*

【✓ diff 一手 / first-hand diff】三句同在一段提交说明里。第二句是「动作被一般化」的证据，第三句是「条件没跟着走、而它的理由是对的」的证据。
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

🔴 **第④篇 §4.2 承重的那两句（题库入选判据）/ the two load-bearing sentences in §4.2：**
> *"mining historical bug-fixing commits and retaining bugs whose patches involve LDH code"*
> *"we retain only bugs that cannot be exposed by any test in the buggy revision"*

🔴 **第④篇 §4.2 本轮新取的那条规则（它把第④篇要测的事件写成假阳性）/ the rule that classes Paper 4's target event as a false positive（§8.1）：**
> *"Manual review identified typical false positives arising from fixtures that violated production-side agent-harness contracts or **assertions that assumed unsupported behavior**. ... fixtures and mocks must preserve production-established contracts to help the test reach the target in a valid way, and **must not demand behavior beyond existing contracts**."*

两个假阳性实例逐字（引上面那句时必须同时写出这个差别）/ its two FP instances, which must be quoted alongside：
> *"one test omitted a required command field from a tool-call payload but expected an undocumented fallback; another passed a bracketed IP literal to a helper whose caller supplies normalized hostnames."*

⚠️ **差别**：它的两个实例都是**无文档依据**的断言；第④篇的义务来自**上游文档与协议规格**。两者重合但不等同，重合处是：第④篇要测的事件在那套会计里会被记成假阳性。**The difference must be stated: its FP instances are undocumented assertions, whereas Paper 4's obligations come from upstream documentation and protocol specifications.**

🔴 **第④篇 §4.3 复用的那条蒙眼规程（写成复用，不写成自创）/ the blinding protocol Paper 4 reuses rather than invents（§7）：**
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
**第④篇引它支撑：** §3 末「五个缓解模式名字全是动作」；§4.1「看历史修复」那一列的 ◐。

### L6 · arXiv **2611.39113**, *Repairing Model Context Protocol Software: Fix Patterns, Benchmark, and Agent Evaluation*

🔴 **第④篇 §3 末与 §5 承重的两句：**
> *"The groups locate the affected repair boundary, whereas the actions describe the change developers made at that boundary."*
> *"Nineteen patterns occur once and 30 occur at most twice."*（同处另一句：*"half of the patterns have at most two observations"*）

对象划界 / object boundary：excludes *"repositories that use MCP solely as a client, proxy, framework, or in tests"*。
另两句第④篇让出用 / ceded claims：*"Removing the symptom instead of repairing the behavior."*；*"A patch can satisfy incomplete tests while failing to restore the behavior required by the original issue, a longstanding concern in automated program repair."*
构造事实：Phase I 单位 = 一个 verified issue–repair record；221 fix-bearing issues → 197 可定位修复；10 groups × 60 action patterns；两次自陈不估计流行度。
【✓ 全文一手（本项目一手，30,808 词；见 `../10-literature/fulltext-four-missed-papers-2026-12-12.md` §二）】

### L7 · arXiv **2607.28871**, *Validation Evidence in LLM Repair Agents*

🔴 **第④篇 §4.2 的立脚点 / the sentence Paper 4 stands on：**
> *"Evidence roles are assigned against the developer gold fix as reference standard, which introduces noise on tasks where the gold fix is **incomplete** or where **multiple valid fixes** exist."*

另两句：
> *"The gap between 'the agent ran a test' and 'the test targeted the defect' remains unmeasured."*
> *"A valid fail-to-pass test is still not a complete oracle: it can cover a single manifestation of the issue and steer repair toward a partial patch (Guo et al., 2026)."*

构造事实：G = *"the buggy code with the benchmark's gold patch applied"*；四个可比证据角色全部由 (B, G) 的通过/失败定义 → **第④篇的对象本身就是 G，于是四格退化成两格**。
【◐ 抽读到可判层级（本项目一手）】

### L8 · arXiv **2607.00990**, *SWE-Doctor*（多面复现测试 / multi-faceted bug reproduction tests）

> *"We define each requirement as an observable behavior **stated in the issue report** that a correct patch should satisfy, such as an expected output, an exception condition, or a compatibility requirement."*

【✓ 全文一手】
**第④篇引它支撑：** §4.1 第四列的 ◐ 与 §4.2「面取自 issue 报告，而一个还没人撞到的服务商在任何 issue 里都不会出现」。

### L9 · arXiv **2608.08239**, *The Replay Gap*

🔴 **第④篇 §7.3 省掉一次自证的那句 / the sentence that saves Paper 4 one self-validation：**
> *"across 11,702 replayed actions in 708 branches, 99.99% of return codes match and 707/708 branches reconstruct exactly — so environment reconstruction error is not a plausible source of the divergence we report"*

噪声地板 / noise floor（两个形式都逐字，两份正文引的是前一个短形式）：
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

🔴 **第④篇 §4.2 用的那句自划界：**
> *"Other operational mechanisms, such as permission handling, post-edit diagnostics, and stuck detection, are **held fixed to provide a common execution substrate**."*

另一句第④篇让出：*"existing work typically evaluates harnesses as monolithic systems, leaving the effectiveness of individual components unclear"*。
自报的一处精度限制：*"Each setting is run once per task"*（176 个受控格，每格 n=1，无方差估计）。
【✓ 全文一手】

### L11 · arXiv **2610.24545**, *When Code Becomes an LLM Call*（调用点契约充分性）

> *"The distance between **82% and 5.3%** is the central result of this study"*
> *"**Measure adequacy, not presence. Guard counts are a poor proxy for protection.**"*
> *"without the sanitizer that an earlier XSS fix added to two sibling renderers"*
> 自陈快照：*"analyzed at **one commit each**"*；参照系自陈：*"a **normative reconstruction**"*

构造事实：496 个调用点 / 40 个 agentic 系统 / 13.4 MLOC；17,428 条人工判定。
【✓ 全文一手】
**第④篇引它支撑：** §3 的让出（有检查不等于守住了、一次修复漏兄弟路径）；§4.1 第三列的 ◐；§4.2「它是快照，所以『条件后来够不够』在它的设计里没有估计量」。

### L12 · arXiv **2604.08906**（ASE'26, DOI 10.1145/3832783.3834378）

> *"our goal is **taxonomy construction rather than prevalence estimation**"*
> *"we determined the affected conceptual components based on the functionality of the modified code and **checked if each bug fix had corresponding test cases**."*
> *"Developers include tests more often for Orchestration than Intelligence (66% vs. 47%), **leaving the most bug-prone layer undervalidated**."*

构造事实：820 → 501 人工核验 → **409** 个已修缺陷；κ > 0.89；人工六人月。
【✓ 全文一手】

### L13 · arXiv **2505.20749**, *AgentIssue-Bench*

🔴 **第④篇 §7.3 那条关于世界的限制 / the world-level limit in §7.3：**
> *"External resources (e.g., agent-invoked tools, dependent libraries, or LLM providers) **may have changed since the issue was reported, making it impossible to reproduce the same failure**"*

另一条：*"(i) The nondeterminism of LLMs leads to unstable model outputs"*；入选判据第一条：*"The issue has been closed with a developer-committed patch to address the issue"*；规模：18 个系统、201 条 issue → 50 个任务、约 500 人时。
【◐ 抽读到可判层级（本项目一手）】
⚠️ **正确表述 / correct phrasing**：这是**关于世界的事实，不是关于我们工作量的事实**。可以跑，但能跑成的只是一个子集，而那个子集的大小本身就是一个结果。This is a fact about the world, not about our effort budget: the study is runnable, the runnable part is a subset, and the size of that subset is itself a result.

### L15 · Yin et al., *How Do Fixes Become Bugs?*, FSE'11

「一个修复后来又被修了一次」这个结果变量的定义出处；970 + 320 条人工裁决。【✓ 全文一手】
**第④篇引它支撑：** §5「这个代理量的失效条件」与 §8。

### L18 · arXiv **2606.18168**, *All Smoke, No Alarm: Oracle Signals in Agent-Authored Test Code*

> *"test file counts substantially overestimate verification strength"*
> 威胁自陈：*"Our regex-based taxonomy classifies syntactic oracle signals in patch diffs, not complete source files"*

构造事实：86,156 个累积测试文件补丁 / 33,596 个 agent PR / 2,807 个仓库 / 五个 agent；**产品代码那一侧的 diff 在流水线里被丢弃**。
【✓ 全文一手】

### L2 · arXiv **2606.06324**, *From Failed Trajectories to Reliable LLM Agents: Diagnosing and Repairing Harness Flaws*

🔴 **第④篇 §3 末与 §5 承重的那句（目前最大的同一现象实例，出自公开补充材料 `docs/motivation_study.md`）：**
> *"To identify repair strategies, the study selects **13,238 harness-related issues linked to concrete fixing commits or pull requests**. Two authors inspect issue descriptions **and associated code changes**, then use card sorting to group modifications with **similar targets and behavioral effects**."*

🔴 **唯一的条件位置在 §III-D 的 memory record 上，而且是自由文本（正文只引这一句）：**
> *"Each memory record contains the flaw record, implicated harness layers, repair specification, diff summary, results from pre-validation check and validation set assessment, the validation tasks that regressed, and **a natural language description of the task conditions under which the repair applies or does not apply**."*

repair specification 的三组字段（都不是适用前件）/ its three specification field groups, none an applicability precondition：
> *"(a) **Target and scope** binds the specification to a concrete flaw record, its implicated harness layers, selected repair operators, and representative diagnosis records."*
> *"(b) **Edit constraints** bind the operators' editable resource template to concrete harness artifacts in the target implementation, while listing forbidden artifacts."*
> *"(c) **Required behavior** ... describes the harness behavior that **must hold after** applying the candidate change."*

第④篇可直接引为既成事实的让出 / ceded as established（§VI）：
> *"For example, a lifecycle repair that preserves partial work can also change the evidence available to verification and **the conditions under which finalization should be accepted**."*

第④篇的整个研究对象在它这里的待遇（§RQ4）/ how Paper 4's object is treated there：
> *"Apart from **minimal model-provider compatibility handling required to execute the target APIs**, no target-model-specific harness repair is performed."*

⚠️ **三条使用限制 / three usage limits：**
1. **全文没有 Threats to Validity / Limitations / Future Work 任何一节**，可引的自限只有 *"**As an early effort to study agent harness reliability**, this work highlights the value of aligning runtime trajectories with harness implementations..."*（§VIII）。**对 L2 不能用「自陈强于词频」那条规则，只能摊构件。**
2. **全文没有 *specification consolidation* 这个步骤。** *Harness Flaw Consolidation*（§III-B 2）合并的是**诊断**，索引键是 implicated harness layer，判据是 root cause + supporting evidence；与 repair specification 是两件事，不得并称。
3. **artifact 级事实只作附录旁证，并带两条限定**：公开发布版 `main` 分支 `OperatorDefinition` 的字段为 `family / summary / target_defect_classes / target_metrics / regression_risks / static_checks / rollback_conditions / *_allowed_paths / validation_thresholds`，无「这个动作什么时候才该生效」一项；`build_memory_entry()` 的键里最接近的是 `improved_ids` / `regressed_ids`（一串任务 id）。限定一：**无法核实这是不是产出论文结果的那一版**；限定二：散文与制品的这处不一致**不得写成对作者的指责**。

构造事实：TCR on held-out split，三次独立运行均值，+6.3% 到 +18.4%；RQ2 诊断准确率五维，Fleiss' κ 0.73–0.80，80 条轨迹；四个 benchmark 共 710 条抽样任务；motivational study = 30 个系统 / 约 57,780 条开发记录 / 26,174 条 harness 相关（45.3%）/ 13,238 条关联具体修复提交或 PR；分类器审计 300 条 precision 97% / recall 94%。
【✓ **全文一手 + 公开 artifact 一手**，2026-12-12】

### L3 · arXiv **2610.04658**, *RETRACE: From Entangled Repair Histories to Reusable Experience for CI Repair*

🔴 **第④篇 §4.1「拆成两半」那一列全表唯一的 ✓，出处是这三处：**
> L2 表示：*"Details such as dependency versions, configuration requirements, API assumptions, and workflow structure are kept **only when they determine whether the strategy applies**."*
> L3 表示：*"The pattern removes repository-specific identifiers and implementation details while preserving the general failure mechanism, diagnostic signals, artifact roles, repair principles, **applicability conditions**, and historically observed follow-on problems."*
> 检索闸（§3.3 / Appendix B.1.3）：*"Because semantic similarity does not guarantee applicability, an LLM further compares each candidate with the target evidence and retains only experience whose failure mechanism, **repair conditions, and assumptions** match the target."*

L3 的 prompt 模板把条件列为九项必填输出的第三项，并另有一个证据来源字段：
> *"Each pattern should contain: - failure type and generalized failure pattern; - underlying failure mechanism; - **applicability conditions**; - observable diagnostic signals; - generalized repair approach; - ordered repair steps; - verification guidance; - **supporting historical evidence**; and - relevant dependent or follow-on changes."*

🔴 **第④篇 §4.2 第四种折叠的真值（真正外部，所以不得用「用补丁检验补丁」反驳它）：**
> *"Each generated patch is applied to the failing revision and evaluated by rerunning the complete GitHub Actions workflow; **an instance is resolved only if the workflow passes**."*

🔴 **第④篇 §5 让出提出权的那一句 / the sentence whose authorship Paper 4 cedes：**
> *"**Information originating from historical repairs is retained as guidance rather than treated as evidence that the same condition necessarily holds in the target repository.**"*（Appendix B.1.4）

另一条让出 / another ceded claim：
> *"A concrete repair record preserves implementation details, but these details may not transfer when repositories use different files, symbols, dependencies, or code structures."*

抽象忠实度只写成设计约束、从不被测量 / fidelity is a design constraint, never measured：
> *"The higher-level representations must remain supported by the lower-level repair evidence and do not introduce new repair information."*（§3.2）

构造事实：唯一与抽象层级有关的测量是 Pass@1（L1 26.0% → L1+L2 28.0% → L1+L2+L3 30.5%，Δ +4.5 pp，固定 200 条子集）；CI-Repair-Bench = 565 条 PR 级 CI 修复 / 101 个仓库 / 12 个失败类别 → 157 条历史 + 408 条评测目标；全文零处人工标注、零处标注者间一致性、零个忠实度指标。自陈优先权：*"To our knowledge, it is the first approach to reconstruct and reuse problem-level repair experience from multi-commit CI histories."*
⚠️ **第④篇对它只能用「这个结果变量在构造上不可分解」关门，不能说它的真值更弱。**
【✓ **全文一手（含全部附录与三组 prompt 模板）**，2026-12-12】

### 其它第④篇作既成事实引用的（全文一手）

- **arXiv 2606.28430**, *Building to the Test: Coding Agents Deliver What You Check, Not What You Requested* —— 「agent 交付你检查的东西」已被命名并展示；自限：*"Prevalence remains an open question across other agents, signals, and model families."*
- **arXiv 2608.08413**（Tangent, ASE'26）—— 未来工作逐字 *"supplementing exact-output oracles **with invariants**, quantitative constraints, and relations across executions or implementations"*。**第④篇是这条建议的一个实例，不是它的提出者。**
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
| **L4** | arXiv **2609.20625**, *Chronicle: Cut-Point Replay for Regression Testing of LLM Agents* | **第④篇运行侧做法的最近邻**（在选定的不确定性边界上重放记录下来的事件、生成回归测试、用变异评估）。必须对齐或写成复用 | **✗ 未取全文** |
| **L14** | He Ye, Matias Martinez, Martin Monperrus, *Automated Patch Assessment for Program Repair at Scale*, EMSE, DOI 10.1007/s10664-020-09920-w | 第④篇 §2 / §4.2 / §5 用它作「用参照实现生成保留测试判断过拟合」的标准办法；§5 第三个点名对象 | **✗ 未取全文** |
| **L20** | arXiv **2606.10388**, *Right Family, Wrong Skill: Evaluating Risk Exposure in Agent Skill Retrieval* | 「搬成可复用描述再看丢了什么」那一列的两个 ✓ 之一：相近技能之间的条件与契约冲突 | **✗ 未取全文** |
| **L21** | arXiv **2604.10345**（Argus，理由恢复）；arXiv **2510.04494**（NaturalEdit，自然语言表示的语义损失）；Getafix（2019） | 同上，另一个 ✓：理由覆盖、无依据补充、自然语言表示的语义损失与上下文约束 | **✗ 未取全文** |
| **L22** | arXiv **2506.10484**, *ExpeRepair* | 「具体案例 + 抽象经验并用」已经做过 —— 第④篇不得把它当新方法 | **✗ 未取全文** |
| **L23** | Hongwei Li, Yongjun Wang, *Big Data and Cognitive Computing* 10(2):60, DOI 10.3390/bdcc10020060 | 原因索引的修复模式 + 静态 issue 上下文 + 自然语言建议 + 人工评价 | **✗ 未取全文** |

> **编号说明**：本文件的 L 编号**有缺号（无 L16、L17、L19）**。缺号来自取证过程中删除的三条候选，**不重编**，因为正文与其它引文索引已按现号交叉引用；缺号不代表遗漏内容。

**合起来的后果 / combined consequence：** L2、L3 本轮已读到全文（见上节），第三篇 **L6（arXiv 2611.39113）**的解除记在第①篇那份引文索引里，**三篇阻塞项至此全部解除**；仍未取全文的是 L4、L14、L20、L21、L22、L23。其中 **L20 与 L21 的优先级最高**：对比表「看的那次搬动是维护者自己做的吗」那一列上它们是唯一两个 ◐，而那一列是第④篇的落脚处。按本项目规则，对这几篇一律不写它们没有做什么。

---

## 四 · 书目更正（与本篇相关的，合成总书目时必须统一）

照 `../10-literature/bibliography-corrections-2026-12-12.md`：

1. Tangent（2608.08413）的最终人工标注语料是 **12 个项目**，164 是中间步骤的输出；Phase 4 另有一道 *"at least 20 test modules"* 的闸。
2. Bailey & Cadar ICST'25 的真实标题是 ***Code, Test, and Coverage Evolution in Mature Software Systems: Changes over the Past Decade***。
3. *Works For Me!* 是 **MSR 2014**，不是 ICSM 2014；它与 Rahman et al. 的 **EMSE 2022** 是两篇不同的论文，不得合并引用。

**一条方法学纪律**（本项目既有教训）：引一个数字时，必须同时记下它是哪一步的输出、它的类别是否穷举、以及它原句在论证里承担什么。
**One discipline carried over**: when quoting a number, record which pipeline step produced it, whether its categories are exhaustive, and what load its original sentence carries.
