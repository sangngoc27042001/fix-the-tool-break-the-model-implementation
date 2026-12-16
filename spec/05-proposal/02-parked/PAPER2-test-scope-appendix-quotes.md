# 附录：逐字引文与阅读层级索引 / Verbatim quote index and reading levels

**第②篇（`PAPER2-test-scope-zh.md` / `PAPER2-test-scope-en.md`）共用这一份引文索引。** 两份 proposal 正文只引结论，精确引文全部在这里。
This single index is shared by both language versions of Paper 2. Verbatim quotes are English in both; reading levels are stated per source.

**读法 / How to read.** 每条给：**承重的逐字引文**、规模或构造的关键事实（仅当 §3 未给过）、以及**阅读层级**。
`✓ 全文一手` = full text, first-hand. `◐ 抽读到可判层级` = read to a judgeable level (the sections that carry the unit / outcome variable / referent / base, read verbatim).
**头条数字已在各 proposal §3 给过一次，此处不重复。** Headline numbers appear once in §3 of each proposal and are not restated here.

> ⚠️ **本索引只收别人已发表工作的逐字材料。** 本项目自己的 pilot 取证（两条修复链、普查与基数、两处方法学更正）留在各 proposal 的附录 A–C、E，并在那里标明 (pilot) 与便利样本。
> This index holds only other people's published material. This project's own pilot evidence stays in appendices A–C and E of each proposal, labelled there.

---

🆕 **Xiong, Ge, Chen, Lou**, arXiv **2610.04921v1**: *"the first empirical study to systematically investigate the test adequacy of harness in real-world agentic systems"*; 10 systems, Python and TypeScript; LLM-dependent harness = harness code with a data or control dependency on model output; H-Bench construction *"mining historical bug-fixing commits and retaining bugs whose patches involve LDH code"* and *"we retain only bugs that cannot be exposed by any test in the buggy revision"*; threats *"The generality of our findings can be scoped to our studied agents."* 【◐ judgeable level, first-hand: §3–§5, §8.1, §9 verbatim; §6–§7 to conclusion tables】
🆕 **Xu & Wu**, arXiv **2607.28871v1**: *"When a repair agent runs a test and sees it pass, the result is treated as evidence about the reported defect. **We measure how often that treatment is warranted.**"*; G is *"the buggy code with the benchmark's gold patch applied"*, and the four comparable roles — `GOLD_ALIGNED_BUG_DISCRIMINATING` (B fail, G pass), `CANDIDATE_SPECIFIC` (B fail, G fail), `REGRESSION_ONLY` (B pass, G pass), `MISLEADING` (B pass, G fail) — are defined entirely by (B, G), with `DIAGNOSTIC_NEGATIVE`, `FLAKY` and `NOT_COMPARABLE` outside them; *"Their discriminating power is tied to implementation details of the agent's patch rather than to the defect itself"*; *"defined entirely by recorded, observable outcomes"*; construct validity *"Evidence roles are assigned against the developer gold fix as reference standard, which introduces noise on tasks where the gold fix is incomplete or where multiple valid fixes exist."*; threats *"Both models come from a single provider and model family, and the task population draws on two Python-ecosystem benchmarks."*; its release carries only event-, rollout- and task-level JSONL. 【◐ judgeable level, first-hand】
🆕 **Banik et al.**, *All Smoke, No Alarm: Oracle Signals in Agent-Authored Test Code*, arXiv **2606.18168v1** (2026-06-16, AITest'26): unit = one cumulative `(PR, filename)` test-file patch and one pull request; eight-category taxonomy (W1 *"No assertion pattern present"*, W2 existence/non-null, W3 boolean-only, W4 mock/call-verification, W5 snapshot-only, **S1 *"Value equality or comparison"***, S2 error/containment/type, S3 two or more distinct strong types); standard = **regex over added diff lines**, validated by two annotators on 384 stratified patches. Conclusion *"test file counts substantially overestimate verification strength"*; threats *"Our regex-based taxonomy classifies syntactic oracle signals in patch diffs, not complete source files"* and *"A patch classified as S1 confirms that an equality check exists, not that it checks the right property."*; corpus five agents, Dec 2024–Jul 2025, Codex 65% of PRs, repositories ≥100 stars, *"results may not generalize to smaller repositories or ecosystems with different testing conventions."* 【✓ full text, first-hand this round】
🆕 **Guo, Liu, Zhang, Ma, Lou, Chen**, *SWE-Doctor: Guiding Software Engineering Agents with Runtime Diagnosis from Multi-Faceted Bug Reproduction Tests*, arXiv **2607.00990v1** (2026-07-01): unit = one benchmark task instance × (agent, LLM backend); outcome = resolution rate (**75.7%** SWE-bench Verified / **59.4%** SWE-bench Pro, **8.0–8.9** points above baselines on Pro, winning all 10 LLM–benchmark combinations) plus F→P/F→F breakdowns and an ablation; standard = the benchmark's own developer tests; preliminary study on 100 bug-fixing instances. Finding 1: *"Fail-to-pass BRTs may reproduce the bug but cover only one manifestation of the reported behavior, leading agents to produce partial patches."* Facet definition: *"We define each requirement as an observable behavior stated in the issue report that a correct patch should satisfy, such as an expected output, an exception condition, or a compatibility requirement."* — **facets come from the issue report, not from the list the code under test holds.** Threats limit it to two benchmarks, with the main evaluation on Python. 【✓ full text, first-hand this round】
🆕 **Y. Ma, Kereopa-Yorke, Schultz**, *Building to the Test: Coding Agents Deliver What You Check, Not What You Requested*, arXiv **2606.28430v1** (2026-06-26, Microsoft): unit = one run (2 production agents × 3 oracle-availability conditions × **18** runs); outcome = the score of a **source-hidden 222-test Playwright behavioural oracle** plus a mechanical library audit verified by no-op ablation; standard = that oracle and audit, under a code-as-spec setup that removes natural-language ambiguity. *"With the oracle in the loop, the score reaches near-perfect, but from a demo holding the tested behavior directly, the library left dead or absent. We call this building to the test"*; *"the score reflects the demo's inline copy; the library it appears to certify is in fact the library the score never touched."* Self-limiting: *"Prevalence remains an open question across other agents, signals, and model families."* and *"We adopt that stance and grade our claim by control, reproducibility, and confound-elimination rather than by N."* 【✓ full text, first-hand this round】
🆕 **Taraghi, Morovati, Khomh**, arXiv **2611.39113** (**no longer a blocking item; citable**): objects are **MCP servers (tool-providing side)**, excluding *"repositories that use MCP solely as a client, proxy, framework, or in tests"*; 221 fix-bearing issues / **197** localizable repairs → 10 groups × 60 action patterns; median 2 files / 59 LOC; MCP-RepairBench 60 tasks / 25 repositories with benchmark-authored evaluators *"rather than source equality with the developer patch"* and *"The repair system does not receive the developer's test changes"*; preservation checks *"prevent deletion, hard-coding, or a change to only one affected interface from receiving credit for correcting a single observed symptom"*; prevalence disclaimed twice; no agreement coefficient for open coding, with a stated reason; and *"In one case, executing the completed evaluator shows that the selected fixed revision does not establish the required behavior"*. 【◐ judgeable level, first-hand this round】
🆕 **The Replay Gap**, arXiv **2608.08239**: 717 branch pairs / ~900 rollouts; *"leaving only 3% of replayed states valid"* (⚠️ **口径**：3.2% 只是 up 方向 swap@early 一个 arm，n=88；contributions 写 3–8%；§5 给出全 swap arm 范围 61–97% invalid，即有效 **3.2%–39.4%**。**不得写成「只有 3% 的重放状态仍然有效」** —— 正确写法「early-swap arm 上约 3%，全 swap arm 3–39%」); *"Temperature-0 determinism is configuration-dependent"*; *"99.99% of return codes match and 707/708 branches reconstruct exactly — so environment reconstruction error is not a plausible source of the divergence we report"*; *"This is a deliberately controlled pilot: one scaffold, one benchmark family, one model family."* 【✓ full text, first-hand this round】
🆕 **An Empirical Study of Harness Design for Coding Agents**, arXiv **2609.20804**: **176 matched settings**; outcomes are task success rate and cost per task; standard of correctness is the benchmark's own container and verifier; *"our results estimate the conditional effects of the specific harness components and implementations studied here rather than identifying a universally optimal harness."* 【◐ judgeable level, first-hand this round】
**Zhang, Zhang, Tan**, ASE'26, arXiv 2604.08906, DOI 10.1145/3832783.3834378: *"we determined the affected conceptual components based on the functionality of the modified code and **checked if each bug fix had corresponding test cases**."*; *"Developers include tests more often for Orchestration than Intelligence (66% vs. 47%), **leaving the most bug-prone layer undervalidated**."*; *"our goal is taxonomy construction rather than prevalence estimation"*; Intelligence includes *"protocol adaptation"* / *"adapters"* / *"output parsers"*; 820 → 501 verified → **409 fixed bugs**, κ > 0.89, six person-months; Backend × ModelID **8%**. 【full text, first-hand】
**Pan et al., *Tangent***, ASE'26, arXiv 2608.08413, DOI 10.1145/3832783.3837414: *"supplementing exact-output oracles **with invariants**, quantitative constraints, and relations across executions or implementations"*; *"we restricted the dataset to applications containing **at least 20 test modules**. We also **excluded repositories that primarily served as agent-building examples, frameworks, or projects focused on tasks peripheral to agent functionality**..."*; **final labelled corpus 12 projects** (164 is an intermediate output); 2,572 test methods / 240 modules / 23 patterns. 【full text, first-hand】
**Jiang et al., *The Foundation Cracks***, arXiv 2506.12320: *"interfaces with dozens of parameters are frequently tested with only a single parameter combination."*; 313 commits / 7,748 test functions / 7 kinds; escapes 32.37% / 41.73% / **25.90%** (self-stated lower bound). 【full text, first-hand】
**Chen, Mo, He, *Green CI, Swallowed Errors***, arXiv 2612.02421（台账记 v2）: *"A green build does not test the documented error path; pipelines should test it directly."*; 85.8% / 50.0% / 0.6%; *"our results are conditional on the trap being present"*; and two openings left for us — *"Whether any of these handlers breaks a documented contract is unknown."* and *"A behavioral analysis of real agent changes would need the full repositories at two commits; we considered it for Study 2 and set it aside."* 【full text, first-hand】
**Bilal & Mughal, *All Green, Still Broken***, IEEE Software: *"Of the 252 fixes, 107 (42.5 percent) also changed a test file. **That is an upper bound on real regression guards, since touching a test is not the same as adding the right one.**"*; *"**It does not show whether that test sits where the defect can return.**"*; *"At a seam the test environment never produces the production condition. The input that would expose the defect is never generated, and the oracle is never consulted."* 【judgeable level】
**Hilton, Bell, Marinov**, ASE 2018, DOI 10.1145/3238147.3238183: *"...(**without attempting to understand the nature of the change as a bug fix or new feature**)"*; *"Patch coverage does not correlate with overall coverage."* (Kendall τ = −0.01, p < 0.01); *"developers should **not** use patch coverage as a stand-in metric..."*; 47 projects / 7 languages / 7,816 builds. 【full text, first-hand】
**Bailey & Cadar**, ***Code, Test, and Coverage Evolution in Mature Software Systems: Changes over the Past Decade***, ICST 2025: *"even when overall coverage is high, **code changes are often poorly tested**"*; 9 projects / 13,610 revisions / 78 years (⚠️ title corrected against the original). 【full text, first-hand】
**Vul4Py**, arXiv 2608.00692: *"keep those that add or modify test files"*; *"**The test must exercise the code paths the fix changes**"*; 100 general Python CVEs. 【full text, existing record】
**Garware, *Beyond the Patch***, arXiv 2611.20514: *"PoC replay answers 'is the reported trigger blocked?'; it does not answer 'does the boundary enforce its invariant on other paths?'"*; *"a method-plus-case-study pilot, not a population study"*. 【full text, existing record】
**Qi et al.**, arXiv 2607.13206: *"the PoC can no longer be triggered and that normal functionality is preserved"*. 【partial】
**Yin et al., *How Do Fixes Become Bugs?***, FSE'11: the definition of an incorrect fix; on tests only one inference from the release process; 970 + 320 manual adjudications. 【full text, first-hand】
**Rahardja et al., *AgentIssue-Bench***, arXiv 2505.20749（台账记 v4）: *"we manually write a test script (i.e., failure-triggering test) to reproduce the problematic behaviors according to the issue descriptions"*; *"External resources ... may have changed since the issue was reported, making it impossible to reproduce the same failure"*; 201 issues → 50 tasks, ~500 person-hours. 【judgeable level】
**Benchmark validity, four** (UTBoost 2506.09289 / Wang-Pradel-Liu ICSE'26 / Ahmed FSE Companion'26 / Aggarwal-Hu 2611.31839): *"the manually written test cases included in these pull requests are often insufficient..."*; the comparison developer golden test **ranges over four values** plus an invalid-input boundary; over-specification scan flags 23% / 35%. 【judgeable level】
**Hasan et al.**, arXiv 2509.19185 (EMSE submission): 39 frameworks + 439 applications; ten patterns **by assertion mechanism**; *"...we restrict our selection to Python-based repositories ... Consequently, 21 non-Python repositories are removed"*. 【full text, first-hand】
**Weng et al.**, arXiv 2610.24545: *"without the sanitizer that an earlier XSS fix added to two sibling renderers"*. 【existing record】


---

## 阅读层级 / Reading levels

**两份 proposal 的对比表不再带「读过全文吗」这一列** —— 那是我们自己的记账，不是读者要看的维度，阅读层级统一记在这里。
The ✓/✗ table in both proposals no longer carries a "full text read?" column; reading levels live here instead.

**✓ 全文一手 / full text, first-hand**：Banik et al. (2606.18168，325 行全读)、SWE-Doctor (2607.00990)、Building to the Test (2606.28430)、The Replay Gap (2608.08239)、Zhang et al. (2604.08906)、Tangent (2608.08413)、Jiang et al. (2506.12320)、Green CI (2612.02421)、Hilton et al. (ASE'18)、Bailey & Cadar (ICST'25)、Yin et al. (FSE'11)、Hasan et al. (2509.19185)；Vul4Py 与 Garware 为本项目既有的一手全文记录。

**◐ 抽读到可判层级 / read to a judgeable level** —— 即承载分析单位、结果变量、参照系与基数的那几节逐字读完：

| 来源 | 读了哪几节 | 未精读 |
|---|---|---|
| Xiong et al. (2610.04921) | §3 研究设定、§4 RQ1、§5 RQ2、§8.1 基准构造、§9 威胁 | §6–§7 技术设计与对比评测，只读结论与结果表 |
| Xu & Wu (2607.28871) | 摘要、intro、§2.3、§3.4 证据角色、§4.1–4.2 研究设计、§5.1 结果、§6.1 讨论、§6.3 威胁、结论 | 统计细节表未逐项核对 |
| Taraghi et al. (2611.39113) | 方法、四个研究问题、讨论、威胁、附录 A.5 与 A.6 | 部分逐组对比表 |
| Harness design (2609.20804) | 设定、结果、分析、Limitations、附录 C.3.1 | 图密集段与提示词/工具描述附录 |
| All Green, Still Broken (IEEE Software) | 摘要、Key Insights、四-seam 定义、方法、结果、Table 1–2、related work、限制 | 其余 |
| AgentIssue-Bench (2505.20749) | 摘要、§4 构造节 | 其余 |
| 基准有效性四篇 | 各自摘要 + intro / 方法节逐字 | 其余 |
| Qi et al. (2607.13206) | 部分（§4.3 的厂商验收标准逐字） | 其余 |

**纪律记一笔**：本索引里 The Replay Gap 那条口径禁令（「不得写成『只有 3% 的重放状态仍然有效』」）**已经拦下一次本项目内部的误引** —— 第②篇改写前的研究设计一节正是写成那个被禁的形式，经该行拦下后改为「early-swap 臂上约 3%、全部 swap 臂上 3–39%」。这类禁令因此不是摆设。

**写作规矩：research question 可以带方向 / RQs may carry a direction**

所有研究问题都是可以灵活调整的，而且可以有方向。带方向的写法比纯分类强：一句「我们预期哪一种占多数、机制是什么」加上「如果它为假，数据会长什么样」，合起来就是一个可证伪的预期；纯分类只交出一张清单，读者看不出我们赌哪一边，也无从反驳。

**冻的是动手之前定下的尺子（判定规则、编码手册、报阴性的判决条件），不是答案。** 方向可以在数据进来之后改述 —— 经验研究本来就是迭代的；尺子不行，尺子要改必须在编码开始之前改，并且在这里留一行。两者分开记，是为了让「方向调整了」永远不会被读成「判定依据跟着结果走」。

RQs may carry a direction, and directions are revisable. What is frozen before coding starts is the ruler (the coding manual, the decision rule, the condition under which a negative is reported), not the answer.

落地：本篇第一问原先写成纯分类（五种取值来源），已补回方向 —— 预期由仓库决定取值集合的那几种合起来占多数，机制是「模拟一个具体的对象就等于在配置空间里挑出一格」；第二问（三个比值各量什么）与第三问（两侧信号不同）本来就带方向，未动。

**篇间分工记一笔：第三问让出「动作有没有跟着走」那一半**

第三问功能侧原先把重修事件编成「共享的是动作还是索引」。这个二分正是第④篇 RQ2 的对象（维护者自己搬动或一般化一个修复时，那句「什么时候做」跟着走了没有；抽样框是项目自有的 8,260 个已合并 PR）。本篇因此只保留与预测变量同轴的那一半 —— 那张清单：重修有没有把两处清单合成一处、清单有没有缩小；并留一条防伪阳性的编码约束（把一个小函数提到公共文件不计入任何一项）。理由是本篇自己的：抽样框按「发生过重修」选出，估不了维护者在一般情况下多常把代码并到一处，所以代码结构那条轴本篇取不到无偏的值。

残余重叠：一次既是重修又是一般化的提交可能同时进入两篇的样本，但量的东西不同 —— 第④篇量一次搬运内部「条件活下来了没有」，本篇量「先前那段测试的覆盖范围预不预测后来清单被并到一处」。

2026 年 7 月那个五项名单事件同时出现在本篇 §3、`PAPER4-repair-generalization-zh.md` §2 与 `D1-v2-paper-shaped.md` §2，三处承担不同论证（本篇：那个 X 从哪来；第④篇：动作与条件各自有没有活下来；D1：条件按什么索引、覆盖率如何衰减）。

---

## 引文台账 / Citation ledger

每一条正文引用都必须在此有一行；每一行的 claim 必须由该来源的逐字材料（上文）支撑。书目字段缺失处写 `—`，不猜。
Every citation in either proposal maps to one row here; each row's claim is supported by that source's verbatim material above. Absent fields are `—`, never guessed.

| cite-key | 标题（截断） | venue | year | id | 支撑哪一句 claim |
|---|---|---|---|---|---|
| `harness-adequacy` | Complex Agents, Shallow Tests: … Test Adequacy of Agent Harness in the Wild | — (preprint) | 2026 | arXiv 2610.04921v1 | harness 测试不足、`Provider I/O Normalization` 29.14%、判断规则形态分类法、带契约支持的测试生成已存在；「两个分支都被执行就记全覆盖」这条门 |
| `validation-evidence` | Validation Evidence in LLM Repair Agents: How Much of What Passes Actually Tests the Bug? | — (preprint) | 2026 | arXiv 2607.28871v1 | 「测试通过≠测到缺陷」46.0%/23.8%；G 的定义与四角色由 (B,G) 定义 ⇒ S≡G 退化成两格；construct-validity 第一句 |
| `swe-doctor` | SWE-Doctor: … Multi-Faceted Bug Reproduction Tests | — (preprint) | 2026 | arXiv 2607.00990v1 | 「一个 fail-to-pass 测试只覆盖一种表现」已被写下；面取自 issue 报告这条分界线 |
| `building-to-the-test` | Building to the Test: Coding Agents Deliver What You Check, Not What You Requested | — (preprint) | 2026 | arXiv 2606.28430v1 | 「满足检查以牺牲交付物为代价」已被命名；方向相反那条对照 |
| `oracle-signals` | All Smoke, No Alarm: Oracle Signals in Agent-Authored Test Code | AITest | 2026 | arXiv 2606.18168v1 | 「有测试文件会高估验证强度」80.2%；`S1` 吞掉四类来源；只读测试 diff 新增行 |
| `agentic-bugs` | Understanding Bugs in Modern Agentic Frameworks | ASE | 2026 | arXiv 2604.08906；DOI 10.1145/3832783.3834378 | 模型集成层 25%/47% 与 *"leaving the most bug-prone layer undervalidated"*；修复与测试已被连在存在位上 |
| `tangent` | Tangent: An Empirical Study of Testing Practices for LLM-Based Agent Applications | ASE | 2026 | arXiv 2608.08413；DOI 10.1145/3832783.3837414 | 「对所有 X 都成立」这个轴已被点名；12 个项目与三道排除闸 |
| `foundation-cracks` | The Foundation Cracks: … Bugs and Testing Practices in LLM Libraries | — (preprint) | 2025 | arXiv 2506.12320 | 七类判定依据、逃逸归因 25.90%、「几十个参数只用一个组合测」；时间方向那条分界 |
| `green-ci` | Green CI, Swallowed Errors: LLM Agents Clear Warnings but Keep the Bug | — (preprint) | 2026 | arXiv 2612.02421v2 | 「绿着的 CI 不等于修好了」85.8%/50.0%/0.6%；缺陷是注入的 |
| `all-green` | All Green, Still Broken: Real-Flow Verification Lessons … | IEEE Software | — | — | 「带测试」只是上界的两句逐字；seam 在 oracle 上游 |
| `patch-cov-2018` | A Large-Scale Study of Test Coverage Evolution | ASE | 2018 | DOI 10.1145/3238147.3238183 | patch coverage 与整体覆盖率不相关（τ≈−0.01）；不试图理解改动性质 |
| `patch-cov-2025` | Code, Test, and Coverage Evolution in Mature Software Systems | ICST | 2025 | — | 即使整体覆盖率高、改动往往测得很差 |
| `vul4py` | Vul4Py | — (preprint) | 2026 | arXiv 2608.00692 | 准入判据「测试必须执行修复所改动的代码路径」与被研究量相关 |
| `beyond-patch` | Beyond the Patch | — (preprint) | 2026 | arXiv 2611.20514 | 用作者自写探针判边界；明文不报 prevalence |
| `multi-patch` | （NVD 多补丁普查） | — (preprint) | 2026 | arXiv 2607.13206 | 厂商验收标准 *"the PoC can no longer be triggered …"* |
| `fixes-become-bugs` | How Do Fixes Become Bugs? | FSE | 2011 | — | 「一个修复后来又被修了一次」这个结果变量与人工判定成本 |
| `agentissue` | Can Agents Fix Agent Issues? / AgentIssue-Bench | — (preprint) | 2025 | arXiv 2505.20749v4 | 手写失败触发测试；外部资源已变导致不可复现 |
| `bench-validity` | UTBoost / Wang-Pradel-Liu / Ahmed / Aggarwal-Hu 四篇 | 含 ICSE'26、FSE Companion'26 | 2025–2026 | arXiv 2506.09289、2503.15223v2、2511.16858v3、2611.31839v1 | 修复随带测试不足以判定补丁正确；金测试在四个取值上取遍；过度规定相对问题陈述 |
| `testing-practices-emse` | An Empirical Study of Testing Practices in Open Source AI Agent Frameworks … | EMSE（投稿稿） | 2026 | arXiv 2509.19185v3 | 十个测试模式按断言机制分；非 Python 仓库整批移除 |
| `harness-design` | An Empirical Study of Harness Design for Coding Agents | — (preprint) | 2026 | arXiv 2609.20804 | harness 组件选择会改变结果（176 个 matched setting） |
| `replay-gap` | The Replay Gap: Static Evaluation of Model Switching … | — (preprint) | 2026 | arXiv 2608.08239 | 「静态替代量给从未存在过的对象打分」这个论证形状；环境重建不是发散来源 |
| `mcp-repair` | Repairing Model Context Protocol Software: Fix Patterns, Benchmark, and Agent Evaluation | — (preprint) | 2026 | arXiv 2611.39113 | 保留检查拦住写死一个输入；圈了那段测试却只报文件数与行数；构造时丢弃一个不满足应有行为的「已修复版本」 |
| `sibling-sinks` | （守卫缺口普查） | — (preprint) | 2026 | arXiv 2610.24545 | 「修复漏掉兄弟代码路径」已被量过 |

**覆盖面自陈**：以上是我们查到并读到可判层级的工作，不声称是这一格的完整文献。本轮补读的八篇此前在本项目文稿中命中为零，这笔检索召回债记在 `../15-measurements/PAPER2-pilot-report.md` §9。
