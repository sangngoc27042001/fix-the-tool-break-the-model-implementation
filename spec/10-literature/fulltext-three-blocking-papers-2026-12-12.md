# 三篇阻塞项的全文核查与占位判定

**2026-12-12。** 第④篇（`../05-proposal/PAPER4-repair-generalization-zh.md`）动笔前的阻塞项 1–3（附录 D 第 1/2/3 条）。
本次全部在 **arXiv HTML 全文**上读出，另加 HarnessFix 公开 artifact 仓库的**补充材料与源码（只读，未执行）**。

**取证口径。** 三篇的 arXiv API metadata 已一手核验（标识、标题、作者、日期、分类号），**书目记录从此不再是「原稿书目」**，L1/L2/L3 三条账本的「出处」列可改为「本项目一手」。

| 账本号 | 标识 | 标题（API 一手） | 作者（API 一手） | 日期 | 分类号 | 本次层级 |
|---|---|---|---|---|---|---|
| L1 | arXiv 2610.04921v1 | *Complex Agents, Shallow Tests: Demystifying and Enhancing Test Adequacy of Agent Harness in the Wild* | Yifan Xiong, Jingyi Ge, Zhenpeng Chen, Yiling Lou | 2026-10-04 | cs.SE（primary）, cs.AI | **§6–§7 全文一手**（§8.1/§8.2/§9 一并复核） |
| L2 | arXiv 2606.06324v2 | *From Failed Trajectories to Reliable LLM Agents: Diagnosing and Repairing Harness Flaws* | Mengzhuo Chen, Junjie Wang, Zhe Liu, Yawen Wang, Haiming Zheng, Qing Wang | v1 2026-06-04 / v2 2026-07-02 | cs.SE（primary）, cs.MA | **全文一手 + artifact 一手** |
| L3 | arXiv 2610.04658v1 | *RETRACE: From Entangled Repair Histories to Reusable Experience for CI Repair* | Rabeya Khatun Muna, Muhammad Ahasanuzzaman, Nakhla Rafi, Yisen Xu, Jinqiu Yang, Tse-Hsun Chen | 2026-10-03 | cs.SE（primary）, cs.AI | **全文一手（含全部附录与 prompt 模板）** |

> **安全口径。** 只读公开 arXiv HTML 与公开 GitHub 页面；**未执行任何论文附带代码、未安装任何依赖**；下载分别落在 `/tmp/p4-fulltext-a|b|c`、`/tmp/p4-hfix-site`，转换脚本另放 `/tmp/p4-tools`，以 `python3 -I` 运行；未联系任何作者或维护者；未取得也未声称任何 live API 或 historical CI 记录。

> **编号说明（2026-12-12 补）**：§二（L2）与§三（L3）的「问题 N」编号**都有缺号 —— 两节都没有「问题二」**（§二走 问题一→三→四→五→六；§三走 问题一→三→四）。**不重编**，因为正文与引文索引已按现号交叉引用。
> **⚠️ 待核：原提问清单里的「问题二」是什么，以及它为什么没有在本文件里被回答（是被别处回答掉了，还是漏答了）？** 本次回核在本文件内找不到任何关于第二问的痕迹，**所以这里不替它补一个理由，也不虚构一个「问题二」**。在回核之前，**缺号只能读作「本文件没有回答一个编号为二的问题」，不得读作「该问题不存在」或「该问题已解决」。**
> （缺号的处理口径同 `../05-proposal/PAPER4-repair-generalization-quotes.md` 对 L 编号缺号（无 L16/L17/L19）的处理：标出缺号、不重编、说明缺号不代表遗漏内容。）

---

## 一 · L1 = 2610.04921（HarnessTester）§6–§7

### 1.1 唯一要回答的问题

> **HarnessTester 生成的测试，有没有在「修复后的版本」上验证过「修复应当保留的那些合法行为」？**

**答：没有。** 那道闸的**方法那一半触发了，但只触发了「变体生成器」这一半，没有触发「判定依据」这一半。**

### 1.2 四构件（§6–§7，一手）

| 构件 | §6 HarnessTester（技术设计） | §7 RQ3（对比评测） |
|---|---|---|
| **分析单位** | 一个未被既有测试覆盖的 LDH 目标（iterative 覆盖驱动循环的一轮） | 一个 (agentic system, 技术, 设置) 格；10 个 agent × 2 个生成设置 |
| **结果变量** | §6 **没有结果变量** —— 整节是方法描述，不含任何判定 | **LDH 行/分支覆盖率增量**；**项目级行/分支覆盖率增量**；**变异分增量**；按语义类别的「未覆盖→全覆盖 / 部分→全覆盖」迁移率 |
| **参照系（拿什么当真值）** | 仓库自己的代码。逐字：契约上下文取自 *"relevant code context to show how these harness contracts are implemented in agent codebase"*、*"repository-specific context needed to construct contract-faithful test setups"* | 四个通用 test-generation baseline + 一个 contract-agnostic 变体；覆盖率/变异工具自身的判决 |
| **分母出处** | 10 个 agent 的 LDH 代码 | 10 个项目，每项目 120 分钟预算；变异池如 OpenClaw 46,967 个 mutant；语义类别迁移率 12.12–25.49% / 2.86–10.87% |

**§8.1（已读过，本次复核确认）的构件：** 单位 = 一条历史 harness 缺陷；分母 = **250 条**（Python 140 / TypeScript 110，10 个系统）；结果变量 = TP/FP 与检出率（HarnessTester 43/7 = 17.20%，Agnostic 15/5 = 6.00%，baseline 2/0 = 0.80%）+ 每个缺陷的美元成本（$1.80 vs $10.84）；**参照系 = 开发者那个补丁**。

### 1.3 占位判定

**落 AHRQ 第四类（现有信息与所问问题不匹配）。** §6–§7 的结果变量空间里只有覆盖率、变异分与覆盖迁移率，**第④篇那个量不在里面，不是它算得不准**。

**扩语料十倍判别法：** 把 H-Bench 的 250 条扩到 2,500 条 —— 第④篇那个量**仍然不会出现**。两个构造性原因叠在一起：
1. 入选判据把缺陷定义成「缺陷版本上没有任何测试能暴露它」，于是每一条的存在性都由那次历史修复证明；
2. 判定口径是**两态差分**，缺陷态与修复态之一都搬走了的修复与只搬走动作的修复**取同一个值**。
⇒ 第四类确认，扩大覆盖关不掉。（第④篇 §4.2 既有的第一类叠加项 —— 入选判据按构造偏好既有测试覆盖不到的缺陷 —— 不变。）

### 1.4 它占住哪几句话（逐字）

**判定口径那一句，确认为 §6–§8 范围内唯一的缺陷判定口径：**

> *"A bug is considered plausibly detected only if the generated test fails on the buggy version but passes on the fixed version."*（§8.1）

紧跟其后的人工复核同样以开发者补丁为准：

> *"We then manually review all plausible detections to verify whether the test exposes the same bug fixed by developers or instead constitutes a false positive."*（§8.1）

入选判据两句（§4.2 承重，原记录正确）：

> *"mining historical bug-fixing commits and retaining bugs whose patches involve LDH code"*
> *"To reduce leakage from existing regression tests, we retain only bugs that cannot be exposed by any test in the buggy revision, preventing the LLMs from simply reusing existing bug-revealing tests for test generation."*（§8.1；本次取到比原记录更完整的上下文）

**🔴 本次新取、而且对第④篇最要紧的一句 —— 它把第④篇要测的那类事件判成假阳性：**

> *"Manual review identified typical false positives arising from fixtures that violated production-side agent-harness contracts or **assertions that assumed unsupported behavior**. ... These cases reinforce the need for agent-harness contract fidelity: fixtures and mocks must preserve production-established contracts to help the test reach the target in a valid way, and **must not demand behavior beyond existing contracts**."*（§8.1）

两个 FP 实例逐字：*"one test omitted a required command field from a tool-call payload but expected an undocumented fallback; another passed a bracketed IP literal to a helper whose caller supplies normalized hostnames."*

**契约的来源，确认是实现而不是上游文档（§6，两句）：**

> *"agent harness contracts refer to the requirements that must hold across interactions among harness components for valid execution, such as expected data structures, execution preconditions, and interaction protocols."*
> *"...requires relevant code context to show how these harness contracts are implemented in agent codebase."*

**§4 里契约这个词的来处（本次顺带复核）：**

> *"These requirements resemble the classic notion of software contracts (Meyer, 1992; Beugnard et al., 1999), which specify the obligations and guarantees governing interactions between software components."*

**§8.2 是最接近「在修复后版本上跑」的一处，但它不是本问的测量。** 构造事实：目标是**为控成本选的每个 codebase 100 个含 LDH 的函数**（逐字 *"To control costs, we select 100 functions containing LDH code per agent codebase as test-generation targets."*），单位是一条缺陷（88 新 / 34 已知 / 69 确认 / 64 已修或已派修）。没有任何一条与某一次具体修复挂钩，没有独立重建的义务，没有把失效定位到动作或条件。

### 1.5 它的自划界（逐字）

> *"The generality of our findings can be scoped to our studied agents."*（§9 External Validity）
> *"As there are no existing test generation techniques designed for agent harness code, we compare HarnessTester with four state-of-the-art test generation techniques that are designed for general software systems."*（§7 Baselines）
> *"The semantic pattern analysis in RQ2 relies on manual labeling and may be subject to human judgment."*（§9 Internal Validity；两名标注者，κ=0.96，第三人裁决）

**附录级旁证（不作论证主干）：** 本次检索在 2610.04921 全文中对 `oracle`、`legitimate`、`equivalent`、`fixed revision` 四个词零命中；`regression` 仅两处（一处是 H-Bench 入选判据里的 *"existing regression tests"*，一处在参考文献标题里）。词频零命中只记这一行，判定不建立在它上面。本次检索召回率未知。

### 1.6 送给第④篇的 motivation 素材

1. **🔴 第④篇 §4.2 的论证可以换一条更硬的承重墙。** 现在 §4.2 最承重的是 H-Bench 入选判据；本次全文显示还有一条**更前置**的理由：**HarnessTester 在 §6–§8 的整条链上根本没有一个关于「这个修复的义务」的判定依据。** §7 判的是覆盖率与变异分，§8.1 判的是与开发者补丁的一致性。一侧折叠成覆盖率，一侧折叠成「与补丁一致」—— 两种折叠都把「这个修复的两半各自有没有活下来」压掉。
2. **🔴 最锋利的一句 motivation：「第④篇要测的事件，在最近邻那里被当成假阳性处理掉」。** *"must not demand behavior beyond existing contracts"* —— 一个断言了「仓库从未实现过的那条合法义务」的测试，在 HarnessTester 的会计里是 FP。这与第④篇 §4.2 既有的那条（题库构造时把一个不满足应有行为的「已修复版本」丢弃）是**同一个机制的第二个实例，而且这一次是写在方法学规则里，不是写在一次个案处置里**。⚠️ 随身带的限定：它的两个 FP 实例都是 *undocumented fallback* 与 *normalized hostnames*，即**无文档依据的断言**；而第④篇的义务来自上游文档与协议规格。引这句时必须同时写出这个差别，否则是误引。
3. **一条可以直接复用的方法学纪律（蒙眼规程）。** 逐字：*"we provide each technique with the buggy location (e.g., the functions or classes where the developer-submitted patch occurs) as the target code for test generation, **but without exposing the patch, bug description, or fixed-side implementation**."* —— 这正是第④篇 §7.2「第一位编码者在不看实现补丁的条件下重建义务」的已发表先例。**写成复用，不写成自创。**
4. **§4.3 闸判定的措辞必须收紧。** 「方法那一半已被供掉」成立，但供掉的是**变体生成器**（contract-faithful setup + behavioral partition 多样性），**不是判定依据**。同时 §7 已经做过 baseline 对比**与成本效益对比**（$1.80/bug vs $10.84/bug），所以第④篇让出「不比较验证协议的成本效益」这一条是**必须的**，不是客气。
5. **条件性限定可以撤掉。** 引文索引 L1 条下那句「§6–§7 读全之前这个判定是条件性的 / Until those sections are read in full, that verdict is conditional」—— **本次 §6–§7 已读全，那条限定撤销。**
   > 🔴 **层级口径更正（2026-12-12，只降不升）**：本条原来写「层级改为**§3–§5**、§6–§7、§8、§9 全文一手」，**比本文件开头表格自己记的宽** —— 开头表格记的是「**§6–§7 全文一手（§8.1/§8.2/§9 一并复核）**」，而**§3 与 §5 在本文件里没有任何证据**（§1.4 只逐字引到 §4、§4.2、§6、§8.1，§1.5 引到 §7 与 §9）。**现降回开头表格的口径。**
   > **L1 的层级以开头表格为准：§6–§7 全文一手，§8.1/§8.2/§9 一并复核；§4/§4.2 有个别句子顺带复核（已列在 §1.4）。§3 与 §5 未声明读过。**

---

## 二 · L2 = 2606.06324（HarnessFix）全文

### 2.1 四构件

| 构件 | 内容（一手） |
|---|---|
| **分析单位** | 三层并存，必须分开记：① 诊断单位 = 一个 **TraceStep**；② 修复单位 = 一条**合并后的 flaw record**（一个 recurring harness flaw pattern）；③ 结果单位 = 一个 (benchmark, harness 版本) 格 |
| **结果变量** | **Task Completion Rate（TCR）** 在 held-out test split 上，三次独立运行的算术平均；**token 消耗（M）**；RQ2 = 五个维度的**诊断准确率**（Step / Cause / Anchor / Layer / **第五维：本表两格给了两个名字 —— 这里写 `Operator`，下面「参照系」格的 Fleiss κ 清单写 `Edit scope`**）；RQ4 = 换 task model 后的 TCR 差<br>🔴 ⚠️ **待核（2026-12-12 核）：RQ2 第五个维度在原文里叫什么？** 同一张表里同一个维度出现两个名字，**必有一错**；本次无法判定是哪一个（两个名字在该文的词汇里都讲得通 —— §III-C 的 repair specification 既有 *selected repair operators* 也有 *Edit constraints*）。**在回核之前，引用 RQ2 五个维度时必须写「第五维（`Operator` / `Edit scope`，名称待核）」，不得择一。** |
| **参照系（真值）** | ① 四个 benchmark 自己的任务完成判决（GAIA 公开 ground truth / SWE-Bench Verified / AppWorld / Terminal-Bench 2.0 Verified）；② RQ2 = **三名标注者裁决后的人工标签**（Fleiss' κ 总体：Step 0.76 / Cause 0.74 / Anchor 0.73 / Layer 0.80 / **`Edit scope`** 0.75，80 条轨迹 —— ⚠️ **第五维的名字与「结果变量」格写的 `Operator` 不一致，见上格的待核**）；③ 补丁接受 = 一个 held-out validation set 上的「目标改进达标 + 回归不超限」 |
| **分母出处** | 四个 benchmark：GAIA 150 条抽样（60/30/60）、SWE-Bench Verified 250 条（100/50/100）、AppWorld 225 条（90/45/90）、TB2 85 条（34/17/34）；RQ2 = 80 条轨迹（每 benchmark 20 条）；**motivational study = 30 个 agent 系统 / 约 57,780 条开发记录 / 26,174 条 harness 相关记录（45.3%）/ 13,238 条关联到具体 fixing commit 或 PR 的 harness issue** |

主结果逐字：*"it improves the performance over the initial harnesses by 6.3% to 18.4%"*；RQ4 = GAIA harness 用 GPT-5 mini 修好后直接搬给四个别的 task model，源模型 +18.4，四个目标模型 +5.5 / +7.8 / +9.5 / +8.9。

### 2.2 🔴 问题一：它的「修复操作」定义里有没有「适用条件」这一维？

**答：operator 上没有；memory record 上有，而且是自由文本。所以第④篇 RQ2 要重写措辞，不必重写问题。**

**(a) 论文级 —— Table II 的 repair operator 是纯动作词汇表。** 七层 × 每层约六个操作（**≈42 个操作**），全部是动名词动作短语。抄录三层为证：

> ⚠️ **「操作」与「operator family」是两个粒度，本记录没有把它们的关系钉住（2026-12-12 核）**：这里按论文 Table II 数的是 **≈42 个操作**，而 2.2(d) 的 artifact 级事实数的是 **18 个 operator family**（`OperatorDefinition.family`）。**18 与 42 相差一倍多，而换算关系原文与 artifact 都没给**，所以 **18 无法从本记录核出来**。⚠️ **待核：Table II 的「操作」与 registry 的 `family` 是什么对应关系（多个操作归一个 family？还是发布版只实现了 42 个中的 18 个？）？** **引用时两个数必须各自带单位**（「Table II 约 42 个**操作**」/「发布版 registry 有 18 个 **operator family**」），**不得混用，也不得由其中一个推出另一个**。七层本身是钉住的 —— 2.6 的层分布七项相加 25.4+21.5+18.1+13.2+9.3+7.0+5.5 = **100.0%**。

> Tool Interface → *"Tool-schema narrowing; argument validation; tool-candidate ranking and retrieval; tool documentation and error-message repair; read/write tool separation; transactional tool wrapping."*
> Lifecycle and Orchestration → *"Loop guarding; explicit task-state modeling; retry and timeout bounding; verification-gated finalization; workflow-state checkpointing; delegated-output validation."*
> Governance and Security → *"Least-privilege credentialing; high-impact action approval gating; policy-check enforcement; audit-decision logging; out-of-scope action blocking; escalation-rule definition."*

同表另一列 *Typical flaws* 是**症状/触发**，不是「这件事对谁成立」。

**(b) repair specification 的三组字段 = 动作边界 + 事后义务，没有适用前件。** 逐字：

> *"(a) **Target and scope** binds the specification to a concrete flaw record, its implicated harness layers, selected repair operators, and representative diagnosis records."*
> *"(b) **Edit constraints** bind the operators' editable resource template to concrete harness artifacts in the target implementation, while listing forbidden artifacts."*
> *"(c) **Required behavior** translates the expected effect of the operators into concrete behavioral requirements. It describes the harness behavior that **must hold after** applying the candidate change."*

(a) 是「哪一条 flaw、哪些 artifact」= 位置；(b) 是允许/禁止改哪些文件 = 位置；(c) 是**事后**必须成立的行为 = 后件。三组都不是「这个动作什么时候生效」。

**(c) 🔴 唯一的条件槽在 §III-D 的 harness repair memory 里，逐字：**

> *"Each memory record contains the flaw record, implicated harness layers, repair specification, diff summary, results from pre-validation check and validation set assessment, the validation tasks that regressed, and **a natural language description of the task conditions under which the repair applies or does not apply**."*

⇒ **HarnessFix 的「可复用容器」确实有一个条件槽** —— 但它 (i) 不在 operator 上，而在 per-repair 的 memory record 上；(ii) 是**自由文本**；(iii) 它的条件是**benchmark 任务层面的**（哪些 validation task 回归了），不是服务商/模型/主机层面的；(iv) 它由 validation-set 结果反推，不由上游文档推出。

**(d) artifact 级复核（已发布仓库 `github.com/HarnessFix/HarnessFix`，`main` 分支，只读）。**
`failure_analysis/operator_registry.py` 里 `OperatorDefinition` 这个 dataclass 的**全部字段**：

```
family / summary / target_defect_classes / target_metrics / regression_risks
static_checks / rollback_conditions
swe_allowed_paths / gaia_allowed_paths / appworld_allowed_paths
validation_thresholds
```

按第④篇的两半对位：`family` + `summary` = **动作**；`*_allowed_paths` = **位置**（按 benchmark 各一张文件白名单）；`target_defect_classes` = **选择条件**（诊断出的缺陷类属于 X 时才用这个 operator）；`rollback_conditions` / `regression_risks` / `validation_thresholds` = **事后撤销与验收**。**没有一个字段是「这个动作在什么情况下才该生效」。**

**四条**与第④篇 §3 同形的源码事实，分布在**两个文件**里（只陈述源码，不作可触发性判定）。
> **口径更正（2026-12-12）**：这句引导原写「**同一文件里两处**」，与下面列出的内容对不上 —— 实际是**四条**，且只有前两条在 `operator_registry.py`，**后两条在 `harness_memory.py`**。计数与范围都已改正。

**`failure_analysis/operator_registry.py` 里的两条：**
- `operator_allowed_paths(mode, family)`：`swe` / `gaia` / `appworld` 三个 mode 从 operator 自己的字段取白名单；**第四个 benchmark `terminal_bench` 的白名单写死在这个 dispatch 分支里、对 18 个 operator family 全部相同**；未知 mode 落到 `else:` 分支**静默取 appworld 的白名单**。
- `format_operator_registry_for_prompt(mode)`：真正进到修复提示词里的 operator 只有三项 —— `family` / `target_defect_classes` / `allowed_paths`。`regression_risks`、`rollback_conditions`、`static_checks` **不进提示词**。
**`harness_memory.py` 里的两条：**
- `build_memory_entry()` 产出的键：`timestamp, mode, version, outcome, plan_path, summary, defect_classes, operator_families, affected_components, changed_files, audit_passed, gate_passed, regression_causes, improved_ids, regressed_ids`。**没有「适用条件」这个字段**；最接近的是 `improved_ids` / `regressed_ids`（**一串任务 id**）与 `regression_causes`。`format_memories_for_prompt()` 搬给下一轮的是：outcome、version、operator_families、defect_classes、summary、regression_causes、changed_files。
- `_score_memory()` 的检索打分按 (mode, affected_components, defect_classes, operator_families) 匹配，**operator 匹配权重最高（+3）** —— 即按**动作**与**位置**索引。

⚠️ **这条 artifact 级证据必须带两条限定才能用。** ① 它是 `main` 分支上的公开发布版本，**本项目无法核实它是不是产出论文结果的那一版**；② 论文 §III-D 的散文**声称**有一个 NL 适用条件字段，而发布版 schema 里没有 —— 这是**散文与制品之间的不一致**，而把它写成对作者的指责会越界。**建议的用法**：正文只引 §III-D 的散文（容器**有**槽、而且是自由文本），artifact 的 schema 事实放附录，作为「这个槽在落地时是一串任务 id 而不是一条规则」的旁证，并逐字带上两条限定。

### 2.3 问题三：规格补全（specification consolidation）做的是什么？

**它不存在。** 全文里没有叫 *specification consolidation* 的步骤。原稿的描述把两件事并成了一件：

- **Harness Flaw Consolidation（§III-B 2）** 合并的是**诊断**，不是规格。索引键是 **implicated harness layer**，合并判据是 **root cause + supporting evidence**。字段逐字：*"(a) Flaw summary ... includes a flaw identifier, one or more implicated harness layers, and a common root cause summary. (b) Supporting diagnosis records ... includes the representative diagnosis records and the shared diagnostic basis used to merge them, such as common failure signals, responsible TraceSteps, and root cause rationales."* ⇒ **「在哪里」+「为什么」，没有「对谁成立」。**
- **Repair specification（§III-C 2）** 是按 flaw record 实例化的三组字段（见 2.2(b)）。⇒ **补的是动作的边界与事后义务，不是适用前件。**

🔴 **直接后果：第④篇 §4.1 对比表里 HarnessFix 那一行「把修复拆成动作与条件两半」的 ◐ 要保留，但 ◐ 的出处必须从「修复操作 + 规格补全」改成「§III-D 的 memory record 里那条自由文本适用条件」。** 现在的出处写法在全文上站不住。

### 2.4 问题四：有没有把一个修复搬到另一个 issue / 另一个仓库上，看丢了什么？

**没有。** RQ4 搬的是**修好的 harness**，搬到**四个别的 task model** 上，跑**同一个 held-out GAIA split**。它变的是模型，不是 issue、不是仓库。而且它自己写明把第④篇的整个研究对象当成了「让实验能跑起来的管道活」：

> *"Apart from **minimal model-provider compatibility handling required to execute the target APIs**, no target-model-specific harness repair is performed for these transfer runs."*

### 2.5 问题五：它的自划界、自陈限制与 future work（逐字）

🔴 **全文没有 Threats to Validity / Limitations / Future Work 任何一节。** 这是一条可核的**结构性缺席**（不是词频论证）：`threat`、`future work` 零命中；`limitation` 只在 *"due to space limitations"* 这个短语里出现两次。全文能找到的自限只有三句：

> *"**As an early effort to study agent harness reliability**, this work highlights the value of aligning runtime trajectories with harness implementations for diagnosis-aware repair, offering a new perspective on improving the reliability of LLM agents."*（§VIII Conclusion）
> *"...due to space limitations, detailed collection and classification procedures are provided on our website."*（§II-B 1）
> *"We further use a similar LLM-assisted and human-validated process to characterize the distribution of harness flaws and summarize common repair strategies, with detailed procedures provided on our website due to space limitations."*（§II-B 3）

⇒ **第④篇对 L2 不能引任何「他自己把这一半划了出去」的自陈**（AHRQ 规则 3 在这里用不上），只能引**构件**。这一点必须写进 §4.2，否则那一段的论证形式会在 L2 这一行上空掉。

### 2.6 🔴 问题六：补充材料那条记录的核实结果

**原记录成立，而且取到了精确分母。** HarnessFix 的「网站」= `https://github.com/HarnessFix/HarnessFix`（论文逐字：*"We release the source code on the anonymous website..."*）。其中 `docs/motivation_study.md` 的 *Repair-Strategy Extraction* 一节逐字：

> *"To identify repair strategies, the study selects **13,238 harness-related issues linked to concrete fixing commits or pull requests**. Two authors inspect issue descriptions **and associated code changes**, then use card sorting to group modifications with **similar targets and behavioral effects**. Semantically equivalent cards are merged through open coding, disputed cases are adjudicated by a third author, and the resulting repair strategies are summarized as repair operators in the paper."*

同一页另外几个构造事实（一手）：分类器审计 = 两名作者独立读 300 条随机样本、第三人裁决，**precision 97% / recall 94%**；层分类 **96% accuracy** on inspected sample；层分布 = Lifecycle 25.4% / Tool Interface 21.5% / Observability 18.1% / Context-Memory 13.2% / Execution 9.3% / Verification 7.0% / Governance 5.5%。

⇒ **第④篇不得以任何形式写「既有工作不分析真实 patch」。** 这条此前已撤回，现在在一手材料上确认，分母是 **13,238**。

🔴 **但同一句话给出了本次最强的一条 motivation：那次 card sorting 的两根轴是 *targets and behavioral effects* —— 位置 + 动作，没有第三根轴。** 这与 L6（2611.39113）那句 *"The groups locate the affected repair boundary, whereas the actions describe the change developers made at that boundary."* 是**同构的两级分工**，而这一次的分母是 **13,238 条关联了真实 fixing commit/PR 的 issue、作者逐条读过代码改动**。这是第④篇目前能拿到的**最大分母的同一现象实例**（对比：L5 的 5 个缓解模式名、L6 的 60 个动作模式）。

### 2.7 占位判定

**主判：AHRQ 第四类（现有信息与所问问题不匹配）。** TCR 与诊断准确率这两个结果变量**无法分解**成「动作存活」与「条件存活」。RQ4 那个 +5.5 到 +9.5 的迁移增益，既可以是「条件跟着走了」，也可以是「条件本来就不参与这四个 benchmark 的失败」，它的设计里没有把两者分开的估计量。

**叠加一条 AHRQ 第一类（信息不足或不够精确），而且只适用于一处：** operator 词汇表是从 13,238 条「issue ↔ 真实代码改动」里 card sorting 出来的，**而 card sorting 的轴是 (target, behavioral effect)**。于是那 13,238 条补丁里可能存在的条件信息，在产出的 operator 集合里**没有可表示的位置** —— 这是仪器不够精确，不是总体有偏。

**扩语料十倍判别法：** 13,238 → 132,380 条。card sorting 还是两根轴，Table II 还是动作词汇表，TCR 还是一个数。**第④篇那个量仍然不出现 ⇒ 第四类确认。**

**第④篇 §4.1 对比表 HarnessFix 那一行的改动：** 「把修复拆成两半」= ◐（出处改为 §III-D memory record）；「把修复搬到另一个 issue 上看丢了什么」= **✗**（现表是 ◐，应降为 ✗：它搬的是 harness 到别的模型，不是修复到别的 issue）；其余不变。

### 2.8 送给第④篇的 motivation 素材

1. **🔴 最大分母的同一现象实例**：13,238 条关联真实修复提交/PR 的 issue，人工读过代码改动，card sorting 的轴是 *targets and behavioral effects*，产出 Table II 这张纯动作词汇表。
2. **🔴 一条「容器有槽但槽里装的是外延」的一手实例**（限定见 2.2(d)）：论文散文说 memory record 有一条 *"natural language description of the task conditions under which the repair applies or does not apply"*；发布版 `build_memory_entry()` 里最接近的是 `improved_ids` / `regressed_ids` —— **一串任务 id**。这正是第④篇 §3 第二条链（五项字面名单 vs 一条形状规则）的另一个形态：**条件以枚举形式存在，而不是以规则形式存在**。
3. **第④篇的研究对象，在 L2 这里是让实验跑起来的管道活**：*"minimal model-provider compatibility handling required to execute the target APIs"*。这一句可以直接进 §1 或 §3，用来说明这一层在相邻工作里的待遇。
4. **一句说明「一个修复的条件会外溢到别的层」的让出**：*"For example, a lifecycle repair that preserves partial work can also change the evidence available to verification and **the conditions under which finalization should be accepted**."*（§VI）—— 这是别人写下的「条件会随修复而变」，第④篇应当引它作既成事实，不作自己的发现。
5. **一条检索索引的构造事实**：`_score_memory()` 按 (mode, affected_components, defect_classes, operator_families) 匹配、operator 权重最高 —— **按动作与位置索引**。这正是第④篇 §5「按动作索引的修复知识」那条前提的一个一手实例。

---

## 三 · L3 = 2610.04658（RETRACE）全文

### 3.1 四构件

| 构件 | 内容（一手） |
|---|---|
| **分析单位** | 一条 **PR 级 CI 修复实例**；其内部再分解为**原子问题**（atomic problem）；每个历史修复的经验记录 z_ij 带三个表示 (L1, L2, L3) |
| **结果变量** | **Pass@1** —— 逐字 *"the percentage of instances repaired on the first attempt"*；另报每实例平均输入 token（M）与推理成本（$） |
| **参照系（真值）** | **仓库自己的完整 GitHub Actions workflow 重跑。** 逐字：*"Each generated patch is applied to the failing revision and evaluated by rerunning the complete GitHub Actions workflow; an instance is resolved only if the workflow passes."*；以及 *"The repair is successful only if every CI job and validation passes."* **这是一个真正独立于补丁的外部判决 —— 对它不能用「用补丁检验补丁」那条反驳。** |
| **分母出处** | CI-Repair-Bench：**565 条 PR 级 CI 修复 / 101 个仓库 / 12 个失败类别**；按仓库内时间序最早 ⌊30%⌋ 划为历史集 ⇒ **157 条历史修复 + 408 条评测目标**；Codex 跑随机 200 条子集；抽象层级消融在**固定的 200 条子集**上；83.7%（473 条）实例含多种并发失败类型 |

### 3.2 🔴 问题一：它恢复出的「可复用经验」包含适用条件吗？

**答：包含，而且是三层里两层的强制字段，理由也写出来了。这一条直接打掉第④篇主干句的全称形式。**

**L2 逐字：**
> *"An LLM abstracts the concrete record into a repair strategy for similar repository contexts by replacing specific file paths, symbol names, and literal edits with the roles they play and the repair operations performed on them. The resulting strategy describes the failure mechanism, diagnostic signals, relationships among affected artifacts, repair steps, validation procedure, and any known pitfalls. Details such as dependency versions, configuration requirements, API assumptions, and workflow structure are kept **only when they determine whether the strategy applies**."*

**L3 逐字：**
> *"The pattern removes repository-specific identifiers and implementation details while preserving the general failure mechanism, diagnostic signals, artifact roles, repair principles, **applicability conditions**, and historically observed follow-on problems."*

**L2 的 prompt 模板（Listing 11）把条件列为必填输出：**
> INSTRUCTIONS 3：*"- conditions under which the strategy applies;"*
> OUTPUT：*"- contextual repair strategies with **applicability conditions**, diagnostic signals, ordered actions, verification guidance, and pitfalls."*

**L3 的 prompt 模板（Listing 12）把条件列为九项必填输出的第三项：**
> OUTPUT：*"Each pattern should contain: - failure type and generalized failure pattern; - underlying failure mechanism; - **applicability conditions**; - observable diagnostic signals; - generalized repair approach; - ordered repair steps; - verification guidance; - **supporting historical evidence**; and - relevant dependent or follow-on changes."*

**检索阶段还有一道专门的适用性闸（Appendix B.1.3 *Applicability Selection*）：**
> *"Because semantic similarity does not guarantee applicability, an LLM further compares each candidate with the target evidence and retains only experience whose failure mechanism, **repair conditions, and assumptions** match the target."*（§3.3）
> *"Semantic similarity alone does not determine whether a retrieved candidate is applicable to the target problem. ... Repository-specific paths, commands, and assumptions from a historical repair are treated as guidance and must be adapted to the target repository. If no candidate is considered applicable, the current problem is retained without historical guidance."*（Appendix B.1.3）

**连「条件是从什么推出来的」这一维也有槽**：L3 prompt 要求 *"Preserve concrete L1 examples as supporting evidence for the generalized pattern"*，输出字段里有 *"supporting historical evidence"*。

⇒ **第④篇 RQ2 的第三个子项（条件的来源有没有被保留）在 RETRACE 的容器里同样有位置。** 这一点必须在正文承认。

### 3.3 🔴🔴 问题三（决定性）：它有没有量过「经验被提炼出来之后，适用条件有没有跟着走」？

**答：没有。它把这件事写成了设计要求，然后只用下游 Pass@1 衡量。**

**(a) 唯一与抽象有关的测量是 Table 4，而它的结果变量是 Pass@1：**

| Abstraction Level | Resolved | Pass@1 (%) | Δ (pp) |
|---|---|---|---|
| L1 | 52/200 | 26.0 | – |
| L1+L2 | 56/200 | 28.0 | +2.0 |
| L1+L2+L3 | 61/200 | 30.5 | +4.5 |

逐字：*"Table 4 shows a similar progression across abstraction levels: Pass@1 increases from 26.0% with L1 to 28.0% with L1+L2 and 30.5% with L1+L2+L3, for a total gain of 4.5 points over L1."*

**这张表分辨不了两件事**：条件跟着走了所以更好用；还是条件被丢掉、而丢掉之后反而更通用所以更好用。**Pass@1 把两半折叠成一位。**

**(b) 忠实度只被写成设计约束，从不被测量。两处逐字：**
> *"The higher-level representations must remain supported by the lower-level repair evidence and do not introduce new repair information."*（§3.2）
> *"Do not introduce a generalized pattern, repair action, or dependency that is unsupported by the supplied L1 and L2 experience."*（Listing 12 prompt）

**(c) 🔴 它自己明确拒绝断言条件迁移，把判断交给下游 LLM，并且不审计这个判断（Appendix B.1.4，逐字）：**
> *"Depending on the retrieved level, this information may include prior root causes, affected artifacts, concrete repair actions, repair strategies, **applicability conditions**, validation guidance, and relevant problem relationships. **Information originating from historical repairs is retained as guidance rather than treated as evidence that the same condition necessarily holds in the target repository.**"*

**(d) 全文没有任何对重建记录本身的人工核验。** 结构性事实：全文零处人工标注、零处标注者间一致性、零个忠实度/保真度指标；整条重建流水线（三阶段 endpoint + 三阶段 development + 三阶段 reconciliation）**全部由 LLM 执行**，唯一的外部校验是下游 Pass@1（真 CI 重跑）与 Appendix E.1 的**已解实例重叠**（MiniMax-M2.5：146/408 至少一种策略解出，90 条三种配置都解出，full 唯一解出 12 条；DeepSeek-V4-Flash：144/408，99 条全解，full 唯一解出 17 条）—— **仍然是 Pass@1 派生量。**
附录级旁证（不作主干）：本次检索对 `faithful`、`fidelity`、`annotat`、`agreement`、`kappa` 在 2610.04658 全文零命中；`manual` 仅一处且在 prompt 模板内（*"applicable repair tools or manual actions"*）。本次检索召回率未知。

**(e) Appendix A.2 的 Repair Recurrence 也不是那个量。** 它的两个相似度是：structural = 在 *"failure types, validation commands, dependencies, and modified files"* 上的 mean Jaccard；lexical = TF–IDF unigram/bigram 余弦。**结构属性里一样没有「适用条件」这一维** —— 又是失败类型 + 位置 + 动作。

⇒ **第④篇 RQ2 不是独立问题的那个触发条件（「它量过条件跟不跟着走」）没有成立。RQ2 作为一个问题仍然没有被占。但 RQ2 的前提（容器没有条件的位置）被打掉了。**

### 3.4 问题四：「对象差别」（CI 修复 vs harness 兼容性修复）能不能单独承重？

**不能，而且本项目自己的 AHRQ 规则 1 已经禁了这个理由：**「一条 gap 若去掉零命中就立不住，几乎总是因为它主张的是『我们关心的那个切面没被讨论』，而不是『对方的构造回答不了这个问题』。前者不是 gap，是我们的关注点。」**对象差别正是「我们的关注点」那一类。**

能承重的只有四条构造差，逐条摆出：

| # | 构造差 | 为什么它承重 |
|---|---|---|
| **1** | **结果变量**：RETRACE = Pass@1（一位）；第④篇 = (动作存活, 条件存活, 条件来源存活) 三元组 | Pass@1 在构造上不可分解。Table 4 的 +4.5 pp 同时与「条件跟着走」和「条件被丢掉而更通用」相容 ⇒ **AHRQ 第四类** |
| **2** | **分析单位**：RETRACE = (PR 实例, 原子问题)；第④篇 = (一个修复, 一次搬运) | 第④篇 RQ3 要求两侧在**同一批修复**上各出一个取值。RETRACE 的单位里没有「一次搬运」这个维度，配对在它的设计里不可定义 |
| **3** | **承载物归属**：RETRACE 的 L2/L3 是**它自己生成的**容器；第④篇 RQ2 测的是**已经存在的**三个承载物（修复自己创建/挪进去的共享制品、已发表修复模式表里对应的标签、维护者自己的散文） | 两者测的不是同一类东西。L2/L3 不在第④篇那三个承载物的集合里 |
| **4** | **参照系**：RETRACE = 完整 CI workflow 重跑；第④篇 = 独立重建的义务 + 同一契约的下一次修复 | ⚠️ **这一条只能用来说「两者的真值不同」，不能用来说 RETRACE 的真值更弱。** RETRACE 的 CI 重跑是一个真正外部的判决；第④篇**不得**对它用「用补丁检验补丁」这条反驳（那条只适用于 L7 三态重放与 L14 补丁评估） |

**扩语料十倍判别法：** 565 → 5,650 条 PR。Pass@1 仍然是一位，仍然不分解成动作存活与条件存活 ⇒ **AHRQ 第四类，扩大覆盖关不掉。**

### 3.5 占位判定

**主判：AHRQ 第四类（现有信息与所问问题不匹配）。** 第④篇 RQ2 那个量不在 RETRACE 的结果变量空间里。

**但必须同时记一条第④篇自己的构造错误（不是 AHRQ 四类里的任何一类，是第④篇的错）：** 第④篇主干句的全称形式「搬运修复的那些现成容器……**没有装条件的位置**」**在 RETRACE 的 L2/L3 上为假**，而且是**有意设计、理由写在正文里**的假。这不是「RETRACE 占了 RQ2」，这是「第④篇的前提被一个一手反例推翻」。按本项目的既有教训（本项目 auto-memory 的 `fulltext-before-claiming-absence.md`：曾在证据缺席上建主张，全文到手后被推翻），**这正是第二次同类事故，必须在正文层面改口，不能靠措辞含糊过去。**

**第④篇 §4.1 对比表「从混杂历史恢复可复用经验」那一行从全破折号改为：**

| 相关工作 | 对象是这类系统吗 | 看真实的历史修复吗 | 把修复拆成动作与条件两半吗 | 看这个修复在别的合法模型行为下还成不成立吗 | 把修复搬到另一个 issue 上看丢了什么吗 | 真的跑起来验证吗 | 我们是从多少个里数出来的 |
|---|---|---|---|---|---|---|---|
| 从混杂历史恢复可复用经验（RETRACE） | ✗ | ✓ | **✓** | ✗ | **◐** | ✓ | ✓ |

- 「拆成两半」= **✓**（L2/L3 把动作与适用条件分列为必填字段，是全表唯一的 ✓）。
- 「搬到另一个 issue 上看丢了什么」= **◐**：它**搬**（L3 跨仓库检索），但**不看丢了什么**（结果变量是 Pass@1）。
- 「对象」= ✗（CI 修复；而这一格**不承重**，承重的是前三列）。

### 3.6 它的自划界（逐字）

> *"RETRACE has three main limitations. First, intermediate development history may be incomplete or unavailable, restricting reconstruction to the evidence preserved in the endpoint repair. Second, some repair histories span multiple problems and substantial execution and change context, making LLM-based attribution and filtering more challenging. Third, validating each repair through the complete CI workflow would provide stronger feedback before proceeding to subsequent problems, but repeatedly executing these workflows is computationally and time intensive."*（§5）
> *"CI workflows often depend on custom actions, services, configurations, and environments that are difficult to reproduce locally. RETRACE therefore relies on lightweight local validation when feasible rather than full CI execution after each repair step."*（§5）
> *"RETRACE never re-executes the complete CI workflow between repair steps."*（§3.3）
> 优先权自陈：*"To our knowledge, it is the first approach to reconstruct and reuse problem-level repair experience from multi-commit CI histories."*（§2）
> 检索构造自陈：*"No minimum cosine-similarity threshold is used. The retrieved records are candidate experiences and are subsequently checked for applicability."*；*"L1 is restricted to the same repository and workflow, L2 to the same repository, and L3 permits cross-repository retrieval."*；*"RETRACE retains the top K=5 records independently from each enabled level."*（Appendix B.1.3；编码器 = `all-MiniLM-L6-v2`）

**三条自陈限制里没有一条是关于抽象忠实度的。** 这是本次核查里对第④篇最有用的一个**构造观察**：RETRACE 把抽象忠实度写成硬约束（*"must remain supported by"* / *"Do not introduce"*），列进 limitations 的是数据可得性、归因难度与 CI 重跑成本 —— **忠实度这件事既没有被测量，也没有被列为限制。**

### 3.7 送给第④篇的 motivation 素材

1. **🔴 §4.2 要加进第四种折叠，而且它是最硬的一种：下游修复成功率。** 现在 §4.2 写了三种（折叠成「有没有测试」、折叠成「能不能区分缺陷态与修复态」、折叠成「这个被报告的缺陷解没解开」）。RETRACE 的 Pass@1 是第四种，而且它的真值是**真正外部的**（完整 CI workflow 重跑），所以**不能用「用补丁检验补丁」打它** —— 只能用「这个结果变量在构造上不可分解」打它。这一条反而让 §4.2 更强：它证明即使换成一个真正外部的真值，那个量仍然不出现。
2. **🔴 一条别人写下的、第④篇可以直接引为既成事实的句子**：*"Information originating from historical repairs is retained as guidance rather than treated as evidence that the same condition necessarily holds in the target repository."* —— **「历史修复的条件在新对象上成不成立，是未知的」这件事，已经被最近邻自己写下来了。** 第④篇不是提出者，是**第一个去量它的人**。这是比「没人做过」强得多的定位。
3. **一条让出**：*"A concrete repair record preserves implementation details, but these details may not transfer when repositories use different files, symbols, dependencies, or code structures."* —— 「具体修复搬不动」这件事已被写下，第④篇不得把它当自己的发现。
4. **RQ2 的第四个承载物（本次核查最有用的设计后果，见 **§4.3**）。**
   > **交叉引用更正（2026-12-12）**：原写「见 §4 结论第 5 条」，指错了。第四个承载物的材料在 **§4.3「一处设计改动（本次核查最有用的后果）」**；而 §4.4 第 5 条讲的是另一件事（「对 L2 不能用『自陈强于词频』这条规则」），§4.2 第 5 条讲的是**第四种折叠**（Pass@1），都不是第四个承载物。
5. **Repair Recurrence 的结构属性清单**（*"failure types, validation commands, dependencies, and modified files"*）是又一个「按失败类型 + 位置 + 动作索引、没有条件维」的一手实例，可进附录。

---

## 四 · 结论：第④篇 RQ2 的处置

### 4.1 四选一

> # **重写（rewrite RQ2）。**

不是「坐实」：主干句的全称形式**已被一手反例推翻**（RETRACE L2/L3 的强制 *applicability conditions* 字段）。
不是「整篇应当放弃」：那道 stop-gate 的**经验问题那一半，在三篇全文上都没有触发** —— 没有一篇用「独立重建的义务 + 同一契约的下一次修复」这个参照系去量一个已合并修复在一族合法行为上的存活，RQ1 与 RQ3 不受任何影响。
不是「并进 RQ1」：RQ3（两种搬运是否在同一批修复上一起失败）**要求两侧在同一批修复上各出一个取值**。把 RQ2 并进 RQ1 会直接消灭 RQ3，而 RQ3 是本篇唯一一个在三篇里都没有可定义估计量的新量。**并进 RQ1 的代价大于重写的代价。**

### 4.2 必须改的八处，逐条

| # | 位置 | 现在怎么写 | 必须改成 | 为什么 |
|---|---|---|---|---|
| **1** | **主干句**（§1 前言、§2 末、§3 末、§8） | 「搬运修复的那些现成容器（共享函数 / 修复模式标签 / 提炼出来的技能 / 修复操作库）有装动作的位置，**没有装条件的位置** —— 而丢掉条件的不是作者，是容器。」 | 「一个修复由动作和决定这个动作什么时候生效的那个条件两半组成。**容器有没有条件的位置，是一个在真实承载物之间取值不同的变量** —— 共享工具函数与修复模式标签没有那个位置，而把修复提炼成可复用模式的流水线把它列为必填字段。**没被量过的是另一件事：在一次真实的搬运里，那个位置上装的到底是不是原修复的那个条件。**」 | RETRACE L2/L3 的必填 *applicability conditions* 字段使全称形式为假；新形式是构件形式，不依赖任何缺席 |
| **2** | **§4.1 对比表** | RETRACE 那一行**整行留空** | 按 3.5 填：对象 ✗ / 历史修复 ✓ / **拆成两半 ✓** / 合法行为变体 ✗ / **搬到别处看丢了什么 ◐** / 跑起来 ✓ / 分母 ✓ | 已取全文，留空就是把「我们没读」继续挂着；而填上 ✓ 是诚实的代价 |
| **3** | **§4.1 对比表** | 「拆成两半这一列**没有任何一篇是 ✓**」 | 「这一列有一个 ✓，落在 RETRACE 上：它的 L2 与 L3 把适用条件列为必填字段。**而全表没有任何一篇量过那个字段里装的是不是原修复的那个条件。**」 | 同上 |
| **4** | **§4.1 / §4.3** | HarnessFix 的 ◐ 出处 = 「修复操作加修复后的规格补全」 | ◐ 出处改为「**§III-D 的 harness repair memory 里那条自由文本适用条件**」；并把「搬到另一个 issue 上看丢了什么」从 ◐ **降为 ✗** | 全文里没有 *specification consolidation* 这个步骤；repair operator 与 repair specification 三组字段都不含适用前件；RQ4 搬的是 harness 到别的**模型**，不是修复到别的 issue |
| **5** | **§4.2** | 三种折叠 | **加第四种：下游修复成功率（Pass@1）**，并写明它的真值是完整 CI workflow 重跑、因此「用补丁检验补丁」这条反驳**对它不适用**，关住它的是「这个结果变量在构造上不可分解」 | 这是本次唯一一个带真正外部真值的占位者，不写进去会被评审一击 |
| **6** | **§4.3 第一段（方法那一半）** | 「闸触发了……这个判定建立在该文技术设计与对比评测两节上，而本项目目前只读到那两节的结论表」 | **撤掉条件性限定**，并收紧为：HarnessTester 供上的是**变体生成器**（contract-faithful setup + behavioral partition 多样性），**不是判定依据**（§7 的结果变量是覆盖率与变异分；§8.1 的判定是两态差分加人工比对开发者补丁）。「不提出测试生成方法、不比较验证协议成本效益」这两条让出**必须保留** —— §7/§8.1 已经做过 baseline 对比与每缺陷成本对比（$1.80 vs $10.84） | §6–§7 已读全 |
| **7** | **§4.3 第三段（搬运这一侧）** | 「悬置在三篇尚未取得全文的工作上……若它的操作定义里带适用条件这一维，RQ2 的新颖性要重写」 | 改成三段式判定：**L2 的 operator 没有那一维、memory record 有（自由文本）；L3 的 L2/L3 有、而且是必填；三篇都没有量过条件存活。⇒ RQ2 的问题位置保留，RQ2 的前提与新颖性落点全部重写。** 悬置只剩 L4（2609.20625）与 L20/L21/L22/L23 | 阻塞项 1–3 已解除 |
| **8** | **§5 Research Gap 第二半** | 「**按动作索引的**修复知识可以被复用 —— 修复模式表、修复操作库、提炼出来的技能都建立在这件事上，而它是前提，不是一个被检验过的变量」 | 「**一份可复用描述里的条件槽被填对了**，是整条线的前提：RETRACE 把它写成必填字段、HarnessFix 把它写成一条自由文本记录、修复模式表与缓解模式表连槽都没有 —— **而三种做法都没有量过那个槽里装的是不是原修复的那个条件。**」 | 「按动作索引」对 RETRACE 不成立（L3 按失败机制 + 适用条件索引） |

### 4.3 一处设计改动（本次核查最有用的后果）

🔴 **RQ2 的承载物从三个扩到四个。** 现在 §7.1 的三个承载物（共享制品 / 已发表修复模式表的标签 / 维护者散文）里，**前两个在构造上就没有条件槽**，于是 RQ2 的条件保留率会是一个**近乎必然的 0** —— 而一个必然的 0 不是发现，是重言式。本次核查给出了解法：**加第四个承载物 = 一份带条件槽的可复用描述**（按 RETRACE L2/L3 已发表的 prompt 协议重建，并标明是重建；或 HarnessFix 那类 memory record 形态）。它是唯一有条件槽的承载物，于是：

- 它给出**对照组**：槽存在时，条件保留率是多少？条件来源保留率是多少？
- 它把 RQ2 从「容器有没有槽」（已被 RETRACE 回答）**转成「槽里装的是不是原修复的那个条件」**（三篇都没答）。
- 它让 §7.4 那次受控检查（把已确认的条件从承载物里删掉再放回）**有一个真正能装回去的承载物**。

### 4.4 代价，说清

1. **RQ2 不再能把新颖性放在「容器装不下条件」这个现象上。** 新颖性落在**结果变量**上：条件存活率 + 条件来源存活率，以及它与动作存活率的差。这是一个更窄、但可核的落点。
2. **§3 四条一手链的论证地位不变，但必须显式划范围。** 那四条链讲的是**真实仓库里已经存在的承载物**（共享工具函数、字面名单、三份抄本、仓库外的世界）；RETRACE 的 L2/L3 是**一条流水线生成的**容器，不在那个集合里。**这个范围区分必须写在 §3 里，不能只写在 §4。** 否则评审一句「RETRACE 的 L3 有 applicability conditions」就能打掉 §3 的整条动机。
3. **必须向 HarnessFix 让出一整句话。** 第④篇**不得以任何形式**写「既有工作不分析真实 patch」或「既有工作不读提交说明」—— 13,238 条关联真实 fixing commit/PR 的 issue、作者逐条读过代码改动。此条此前已撤回，现在在一手材料上确认并带上了分母。
4. **必须向 RETRACE 让出「条件迁移是未知的」这句话的提出权。** 逐字 *"retained as guidance rather than treated as evidence that the same condition necessarily holds in the target repository."* 第④篇是**第一个去量它的人**，不是提出者。按本项目既有规矩，这本来也不许写「首次」。
5. **对 L2 不能用「自陈强于词频」这条规则。** HarnessFix 全文没有 Threats to Validity / Limitations / Future Work 任何一节，可引的自限只有 *"As an early effort to study agent harness reliability"*。§4.2 那一段对 L2 只能走构件路线。
6. **RQ1 与 RQ3 的新颖性在本次之后更硬，不是更软。** 三篇各自用的真值分别是：仓库自己的实现契约 + 开发者补丁（L1）、benchmark 的任务完成判决 + 人工诊断标签（L2）、完整 CI workflow 重跑（L3）。**三个都不是「从上游文档与协议独立重建的义务」，三个都没有「同一契约的下一次修复」这个参照。** 而最后一条，L3 的 CI 重跑是一个真正外部的真值，它的存在反而证明：**问题不在真值够不够外部，在结果变量能不能分解。**

### 4.5 附录 D 阻塞项清单的更新

| 原条目 | 状态 |
|---|---|
| 1. 2610.04921 §6–§7 读全 | ✅ **已解除**（本文 §一） |
| 2. 2606.06324 全文 | ✅ **已解除**（本文 §二；并额外取得 artifact 的补充材料与 operator/memory schema） |
| 3. 2610.04658 全文 | ✅ **已解除**（本文 §三；含全部附录与三组 prompt 模板） |
| 4. 2609.20625（Chronicle）全文 | 🔴 **仍阻塞** —— 运行侧做法的最近邻，须对齐或写成复用 |
| 5. 2606.10388 / 2604.10345 / 2510.04494 / Getafix / 2506.10484 / Ye et al. / BDCC 10(2):60 | 🔴 **仍阻塞**（七篇）。🔴 **优先级上调**：本次核查证明「容器有没有条件槽」是一个会取到两个值的变量，于是 **L20（相近技能之间的条件与契约冲突）与 L21（理由恢复 / NaturalEdit / Getafix）那两个 ✓ 的具体内容现在直接决定 RQ2 的对照组怎么建**，不再只是对比表上的一格 |
| 6–9 | 不变 |

**书目账本的更新：** L1 / L2 / L3 三条的「出处」列从「原稿书目」改为「**本项目一手（arXiv API metadata + 全文）**」；三篇的作者、标题、日期、分类号见本文开头表。**此后对这三篇的陈述不再需要「报告」「按其描述」这类限定语气**，但对 L2 的 artifact 级事实仍须带 2.2(d) 那两条限定。
