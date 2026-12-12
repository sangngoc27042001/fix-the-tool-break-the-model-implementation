# 三篇拦路工作的全文阅读：Chen / Sghaier / Rahman

2026-12-11。阅读层级：**全文一手阅读**（PDF 下载 + `pdftotext -layout`，存 `/tmp/rw/<arxiv-id>/`）。
在此之前，草稿和两张地图里关于这三篇的全部定位都来自**二手一句话描述**。地图第 146 行自己写过这个警告。

| 文献 | arXiv | 日期 | 行数 |
|---|---|---|---|
| Chen et al., *Understanding Agent-Reactive Bugs at the Model-Harness Boundary* | 2607.15684v1 | 2026-07-17 | 763 |
| Sghaier et al., *Don't Blame the LLM: How Agent Harness Evolution Shapes Coding Agent Quality*（投 TOSEM，46 页） | 2607.03691v2 | 2026-07-20 | 2679 |
| Rahman et al., *Will It Survive? Deciphering the Fate of AI Agent-Authored Code in Open Source* | 2601.16809v3 | 2026-11-14 | 835 |

---

## 1. Chen et al. —— 撞得最狠的一篇，但它停在「有一个合并的 PR」

### 它占了什么

- **framing 本身**。它给这个边界取了名字：**agent-reactive (AR) bugs**，定义为「只有当某个特定的 LLM 行为遇上处理不当的 harness 代码时才出现的 bug」。占比 **8.4%** of all actively discussed issues。
- **数据**：255 个人工标注的 bug report，来自 Codex / Gemini-CLI / LangChain / CrewAI。
- **双轴分类法**：5 类 symptom × 8 类 triggering behavior。
- **修复分析（RQ3）**：把每个 issue 的修复目标编码成 harness / backend LLM / 含糊，用户侧和开发者侧各一个码。结果：用户侧 **114/255 (45%)** 自己开了 harness PR、49 (19%) 抱怨 harness；开发者侧 **62 (24%)** 以一个合并的 harness PR 收尾、39 (15%) 明确归因于模型、**116 (46%) 含糊**、38 (15%) 无人理。用户开的 114 个 PR 里**只有 43 (38%) 被合并**。
- **错配现象**：19/255 (7%) 的 issue 从「用户主张 harness 侧修」流向「开发者说这要靠模型解决」，集中在 Task Instruction Non-compliance (15%) 和 Statement Fabrication (10%)。
- **缓解模式（和 fix pattern 重叠的那部分）**：*"Accepted harness PRs mitigate AR bugs through **validation, tolerant parsing, prompt steering, registry checks, and runtime guards**."*
- **⚠️ 它还占了地图表二「测试断言的就是你在意的那个性质」那一行**，逐字：*"many AR bugs manifest as silent errors without well-defined test oracles, which makes detection difficult."* 并在 §V.B 把「设计 trace-based oracle」列为 research opportunity。
  → **那一行不能再标「空」。** 它是定性主张、没有测量，但 framing 已被占。

### 它没做什么（逐字可引）

1. **从不跟踪一个修复合并之后的命运。** 它的终点变量就是「存在一个被合并的 harness PR」(D-HarnessPR)。修复本身此后如何，全文不问。
2. **完全没有跨模型维度。** 分析单元是 issue，修复目标是二元的 harness / LLM，不是「对哪些配置成立」。
3. **没有时间轴**，不涉及 provider 端点、SDK 版本、能力表。
4. **自陈的范围限制**：*"We cannot validate how users and developers detect, locate, and fix bugs without such information."* —— 只能看 issue 和 PR 里写下来的东西。
5. **规模**：合并的 harness PR 总共 **62 个**。本地语料是 8,260 个候选 linked PR。

---

## 2. Sghaier et al. —— **不是拦路的，是送礼的**

### 设计（第一手确认，地图第 35 行的描述正确）

固定模型、只变 harness：自托管 Qwen3-Next-80B-A3B-Instruct 走 vLLM 的 **OpenAI-compatible** 本地端点，评测 Qwen Code CLI 的 **35 个连续 release** × **50 个分层抽样的 SWE-bench Verified 任务** × 2 次运行 = 3,500 次推理。RQ0 另外铺了 5 个 harness 的 release 演化（>2 release/天）。

主结论：固定模型下，**跨 release 的 resolve rate 没有统计显著改善**，而后期版本的 token 与 tool call 消耗接近翻倍。

### 为什么是礼物

**Finding 18 逐字**：

> **"LLM Provider transitions associate with high regression risk; ... Releases with significant Provider changes show effectiveness degradation (DE2: ρ = −0.336, partial ρ = −0.221)."**

**Findings（§1 摘要处）逐字**：

> **"The LLM Provider layer and Context Management [carry the most quality regression risk]."**

而它的 threats 一节，逐字：

> **"Our evaluation uses a single LLM (Qwen3-Next-80B-A3B-Instruct). We selected this model because ... it can be self-hosted via vLLM on dedicated hardware, eliminating external API variability as a confound. Different models may interact with agent harness changes differently. ... Our findings should be interpreted as evidence that agent harness matters, not as universal quantitative predictions for all model-harness combinations."**

→ **一篇 TOSEM 规模的受控实验，把 provider-adapter 层认定为回归风险最高的架构组件；而它得出这个结论的方式，是把 provider 变化当 confound 消掉。** 它自己点名了「different model-harness combinations」是它不能讲的话。

**这是目前能拿到的最强 motivation 句**：不是我们说这层重要，是一个控制了变量的研究量出这层最危险，然后说自己管不了这层真正危险的那个维度。

它还顺手提供了结构词汇：Provider Adapter / Streaming Handler / token 账本三个子元件；以及各 harness 支持的 provider 数（OpenCode 22、Qwen Code 7、Gemini CLI 1）。

---

## 3. Rahman et al. —— 对象不撞，**方法撞**

AIDev 数据集，**215 个仓库**、**2,794 个合并的 agent PR**、**648,959 行**（排除 vendored/generated 路径），对「行被修改的时间」做**生存分析**，和同仓库的人类代码比。

主结果：agent 代码**不是**更早被改；PR 等权时反而更晚（HR = 0.83, 95% CI [0.75, 0.93]），由 Copilot/Codex 这类 supervised assistant 驱动（HR = 0.76），Devin 整体无差异（HR = 0.95）。修改意图分布与人类代码相似（Cramér's V = 0.080）。文件大小与近期改动量比 token 特征更能预测是否被改（AUC-ROC 0.78 vs 0.70）。

**对象不同**：它研究**普通仓库里 agent 写的代码**，不是 **harness 里修 harness 的那些修复**。
**但方法撞**：「合并之后发生了什么」+ 生存分析，在这个空间已经是已知做法。

→ **不能把「跟踪一个修复合并之后的命运」本身当 novelty。** 右截尾生存分析会被直接拿来比较；要讲的必须是**结果变量是什么**，而不是「我们跟踪了 post-merge」。

---

## 4. 对两张地图的更新

| 地图原来的话 | 读完之后 |
|---|---|
| 表一第 5 格「证明它是对的」 | 加 Chen：oracle 缺席已被定性主张并写成 research opportunity |
| 表二「测试断言的就是你在意的那个性质」= **空** | **不再空**（Chen 定性占位；仍无人测量） |
| 表二「一个合并了、测过的修复会一直是对的」= **空** | **仍然空**。Chen 停在 merge，Rahman 的对象是 agent 写的代码而非 harness 修复，Sghaier 固定了模型 |
| 表一第 8 格「Sghaier 方向是反的」 | **确认，且比原描述更有利** —— 他不只方向反，还量出 provider 层风险最高，并在 threats 里明说管不了 model-harness 组合 |
| 「跟踪 post-merge」可作卖点 | **撤回**。Rahman 已用生存分析做过 post-merge 命运 |
| Chen「examines the fixes proposed by users and implemented by developers」（草稿一句话） | 精确化：它编码的是**修复发生在哪一层**（harness/LLM）和**用户与开发者是否错配**，不是修复的内容形态，也不是修复之后 |

## 5. 本轮没有做的

- SelfHeal（2604.17699）此前已全文读过，本轮未重读。
- Chen 的 RQ1/RQ2（5 个 symptom、8 个 triggering behavior 的具体取值与计数）只读到表三汇总行，**逐类定义未精读** —— 若要主张分类法不重叠，必须回去逐类核对。
- Sghaier 的 RQ1/RQ2 统计细节（35 个 release 的曲线、development pattern 相关性）只读了 Finding 行与 threats，**未逐节核对**。

---

# 补：真正撞车的那两篇（用户指出我这轮漏了）

用户给的两条链接：`2604.17699`（SelfHeal）与 `2608.08413`（**Tangent**）。
**这两篇才是用户说的「撞车的两篇」** —— 对应他原计划的「fix pattern」与「测试策略」两半。上面我把 Chen 当成第二个撞车者，是猜的，错了。

**`2608.08413` 在草稿的 `refs.bib` 里完全不存在**（grep 无命中）。SelfHeal 在（`islam_selfheal_2026`），但只被写成一句「derive fix patterns for bugs in LLM agents」。

## Tangent（ASE 2026, Munich；IBM Research + Georgia Tech + UGA）

Rangeet Pan, Tyler Stennett, Divya Sankar, Bridget McGinn, Alessandro Orso, Raju Pavuluri, Saurabh Sinha, Maja Vukovic。arXiv 2608.08413v1, 2026-08-09。DOI 10.1145/3832783.3837414。

### 它占了什么

- **数据**：1,190 个候选仓库 → 1,723 agents、4,111 tools、324 仓库；人工标注 **240 个 test module / 2,572 个 test method**。另有 **10 位资深工业界从业者的结构化访谈**。
  🔴 **2026-12-12 更正（D10 子调研一手复核）**：此前写「来自 164 仓库中筛出的」**不准** —— **164 是 Phase 3 的输出**；**Phase 4 过滤之后，最终标注语料只有 12 个项目**（Table 1 逐项列出：Agentic Fleet / AgentPool / AI Investment Agent / AIAgents4Pharma / Any Agent / Docmind-AI-LLM / Intelli / Maverick-MCP / OpenChatBI / RF-MCP / Solace Agent Mesh / Upsonic —— **一个 T1 coding agent 都没有**）。
  🔴 **而且此前漏记了一道闸**：Phase 4 的排除规则里还有 **"at least 20 test modules"** 这一条，它本身就会刷掉很多 harness。排除规则逐字：*"we restricted the dataset to applications containing **at least 20 test modules**. We also **excluded repositories that primarily served as agent-building examples, frameworks, or projects focused on tasks peripheral to agent functionality**, such as agent sandbox creation and other supporting infrastructure."* → **harness 被排除两次（语言 + 这条规则），加上这道 ≥20 的闸是第三次。**
  ⚠️ **一条不得越界的话**：Tangent 的 future work 逐字把这个轴点了名 —— *"supplementing exact-output oracles **with invariants**, quantitative constraints, and relations across executions or implementations"*。**所以任何方向都不得讲「首次注意到不变式这个轴」。**
- **RQ1 测试层级**：**61.8% 是 unit level**（单独测一个 tool 或 agent），约三分之一测交互行为，**只有 7.5% 碰 non-functional**（安全、性能）。
- **RQ2 测试模式**：**23 个 pattern**，跨 test fixtures / data / objectives / assertions 四类。逐字：*"mocking is widespread, 39.9% of tests rely on simple example-like inputs, and few tests exercise complex scenarios, execution environments, or system boundaries."*
- **RQ3**：结构复杂度低。
- **摘要里的总结论逐字**：*"Tests often rely on **simplistic inputs, heavy mocking, and shallow validation**, and exhibit low structural complexity."*

→ **「agent 的测试又浅又重度 mock」这个发现已经被占，而且是 ASE 正刊、带 2,572 个人工标注和 10 个访谈。**
→ pilot 里那三例（goose 测开关名、qwen-code 测历史改写、opencode 什么都没测）**不是新发现，是 Tangent 这个发现的三个实例。** 这条必须承认。

### 它的边界（逐字，这是关键）

**Phase 1**：*"mining GitHub repositories whose **primary programming language is Python**. This scope reflects the composition of the agentic ecosystem"*；≥50 star；依赖 11 个 agent/tool-building framework。

**Phase 4 排除规则**：*"We also **excluded repositories that primarily served as agent-building examples, frameworks, or projects focused on tasks peripheral to agent functionality**, such as agent sandbox creation and other supporting infrastructure."*

**External Validity 自陈**：*"Our analysis focuses on Python GitHub repositories using popular agent-development frameworks ... which may limit generalizability to **other languages**, proprietary systems, or frameworks."*

→ **coding-agent harness 被排除了两次**：一次按语言（opencode / cline / kilocode / qwen-code 是 TypeScript，goose 是 Rust），一次按那条排除规则 —— harness 正是它扔掉的「framework / supporting infrastructure」那一类。
→ 它研究的是**用框架搭出来的 Python agent 应用**；我们的对象是**那个框架本身**。

### 它没做什么

**它从不把测试和缺陷或修复连起来。** 全文把测试当**制品**来刻画：层级、模式、复杂度。没有 bug，没有 fix，没有结果变量。它说「测试又浅又 mock 得厉害」，但**从没展示过某个浅测试放过了什么、或制造了什么**。

（方法记一笔：相关性筛选用 Gemini 2.5 Flash 做标注 agent + Gemini 2.5 Pro 做裁决，再人工复核。）

## 因此，测试这一半还剩什么

**不是「测试长什么样」（已被占），而是「修复合并的那一刻，测试说了什么，以及它后来是不是错的」。**

把测试当**共犯**而不是当制品。最硬的实例已经在手上：**opencode PR #45056 发了 67 行新测试，而正是这些测试制造了 Mistral tool-call ID 碰撞** —— 测试只覆盖 Mistral 原生 ID，和代码编码了同一个未经验证的信念。cline #15167 的断言打在 SDK 入参而非 wire body，SDK 静默丢键。goose PR #12675 自己在测试里写着 *"Not tested against a real Databricks workspace."*

Tangent 结构上说不出这类话：它没有 fix，没有后续，也没有 harness。

这也把测试这一半接回了「修复 × 配置」那个框架：**一个 mock 掉某个 provider 的测试，只断言了配置空间里的一格。** 测试不是独立的一半，它是同一个量的一部分。
