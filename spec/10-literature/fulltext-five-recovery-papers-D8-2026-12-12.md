# 全文阅读：D8 占位相关的五篇 —— 主张一全被占，主结果无人碰

2026-12-12。**补读清单第 3 项**（原记录：三篇只读摘要、两篇层级未记录）。**五篇全部补到全文或全文级抽读。**

> 🔴 ⚠️ **导语与下表口径不一致，本次未能判定（2026-12-12 核）。** 导语的让步是「全文**或全文级抽读**」，而下表「现层级」五行**一律是 ✅ 全文**；两者只能有一个对。
> **本次回核的结果：无法判定是哪一行。** 本文件没有「我没读到的部分」一节，五篇都给出了深层数字（§2 表里 150 用例 / 83.54% vs 46.72% / 51%→66% vs 50%→44% / 536 tool × 20 server / 1,161→106→30），**看不出哪一篇只到抽读**；取证时的全文副本已不存在，无法回核。
> **按「层级只许降、不许升」的规矩处置**：**导语那个较弱的说法为准**，下表的 ✅ 不得被当作「五篇都通读过」来引用。既不删导语的让步（那会把整体层级升一级），也不凭猜把某一行降级。
> ⚠️ **待核：五篇里是否有一篇（或几篇）只到「全文级抽读」？是哪一篇？** 回核之前，**§0 的跨五篇 0 次计数一律按「本次检索所及，召回未知」读**，只作旁证。

| arXiv | 标题 | 原层级 | 现层级（⚠️ 见上方口径说明） |
|---|---|---|---|
| **2610.05622** | *UndoBench: Separating Task Competence from Recovery Capability in Tool-Using AI Agents* | 仅摘要 | ✅ 全文 |
| **2610.05241** | *StateWise: Diagnosing and Repairing Persistent Operational State Before Agent Actions*（Zhejiang Univ. + XJTU，Shouling Ji） | 仅摘要 | ✅ 全文 |
| **2611.14654** | *Cleaning an Agent's History Hurts When the World Still Holds the Error* | 仅摘要 | ✅ 全文 |
| **2611.22075** | *Can You Undo It? Reversibility Classes for AI Agent Actions*（Two Much Labs, Singapore，**research preprint**） | 未记录 | ✅ 全文 |
| **2611.40089** | *Losing and Reclaiming Control: How People Describe Control Breakdowns in Public AI Coding-Agent Incidents* | 未记录 | ✅ 全文 |

---

## 0. 一个跨五篇的硬计数（一手核实）

对 D8 的要素在五篇里逐一检索（**本次检索所及，召回未知** —— 层级口径见文件头的 ⚠️）：

| D8 的要素 | 05241 | 05622 | 14654 | 22075 | 40089 |
|---|---|---|---|---|---|
| **`asymmetr`（不对称）** | **0** | **0** | **0** | **0** | **0** |
| **`migrat`（迁移）** | **0** | 6 ⚠️ | **0** | **0** | **0** |
| `ignored by git` / `gitignore` | **0** | **0** | **0** | **0** | **0** |
| `snapshot` | 0 | 1 | 4 | 4 | 5 |
| `undo` | 0 | 62 | 2 | 12 | 6 |

⚠️ **UndoBench 那 6 次 `migration` 全是「DB schema migration」作为它的 benchmark 任务**（RB-DB-004 等），**不是 harness 给自己的落盘状态写的迁移**。一手核实。

> **「不对称」这个词与这个测量，五篇里一次也没有出现。**

---

## 1. 🔴 D8 的主张一被占透了 —— 四篇，不是一篇

原记录只把它归给 2611.27090。**实际上四篇各自独立讲了同一件事：**

| 来源 | 逐字 |
|---|---|
| **2611.27090**（此前已全文） | *"No harness or runtime exposes semantic inverse actions"*；M4 在 38 个实系统里 36 个 L0、**0 个 L4**。<br>🔴 **2026-12-12 数字更正**：它的结果四分类逐字是 *"19 describe the mechanism recovering the run, 54 partial recovery, 45 failure and **10 are unclear**"* —— **本项目此前三处都记成「19/54/45」，漏了那 10 条 unclear，引用必须补全。**<br>⚠️ **分母未钉住（2026-12-12 核）**：19 + 54 + 45 + 10 = **128**，而 **128 的分母本记录从未给出**（128 条什么？报告？事件？恢复尝试？）。同一篇的 M4 用的是另一个分母 —— **38 个实系统**（36 个 L0、0 个 L4）。**两个分母并列出现而本记录没有区分它们。** ⚠️ **待核：128 的分析单位与总体是什么，它与 38 个实系统是什么关系？** **引用 19/54/45/10 时必须写出它自己的分母，不得借用 38，也不得把四类算成百分比。** 另注意该文自陈 *"This outcome distribution should not be read as a failure rate."*<br>⭐ **而它比原记录强的一处（本次新摘）**：引言逐字 *"An Aider user ran /undo on a bad edit and **lost their own uncommitted work with it**"*、*"A Kilo Code user found that revert undid the main agent's edits but not its sub-agents'"*，并总结 *"**In each case a recovery mechanism did exactly what it was built for, on real work, and the user still lost something.**"* —— **「恢复动作自己造成损害」这件事它已经用真实报告点名了本语料两个仓库。** |
| **2611.22075** | 开篇第一句：*"**permission to call a tool does not establish whether a mistake can be undone**"*；明文拒绝 *"treat a restored local artifact as proof that disclosure has been undone"* |
| **2611.14654** | *"A recorded error can mislead the agent, but it is also evidence that the world has changed, and **deleting it does not undo the change**"* |
| **2611.40089** | *"seeing an action does not reveal how far it reached, **stopping the next step does not undo the last one**, and getting the system working again does not mean the person trusts its state"* |

> **结论：「代码能回滚 ≠ 损害能撤销」是背景，不是发现。D8 不得把它当主张。**
> **agy 这一条是对的，而且比它说的更强 —— 它说一篇，实际是四篇。**

## 2. 但五篇各自做的事，都不是 D8 的主结果

| 论文 | 它的对象 | 它的主张 | 占 D8 吗 |
|---|---|---|---|
| **StateWise** | **agent 自己的记忆记录**（环境事实、仓库策略、开发者意图、任务进度）。`workspace` 11 次指的是 workspace **配置**，`persistent state` 指**记录** | 提出一个框架：动作执行**前**诊断并修复过期记录；150 个可执行用例，93.3% vs 基线 38.7% | ❌ **技术/框架论文**，修的是**记录**不是被改坏的文件。`migrat`/`undo`/`checkpoint`/`snapshot` **各 0** |
| **UndoBench** | **企业 API 工作流**（支付、CRM、云供给、DB schema migration、跨境汇款），8 个域、合成环境 | benchmark：**任务能力 ≠ 恢复能力**（83.54% vs CRSR 46.72%）；naive retry 在 53.33% 的试次里造成重复外部效果；恢复是**分阶段**的 | ❌ 测的是**模型/agent 的恢复行为**，不读 harness 源码 |
| **Cleaning an Agent's History** | **接手模型**（receiver）在 AgentCE-Bench / AppWorld 上的续跑 | 受控实验：历史编辑的效果**取决于它描述的那个世界**；把记录弄干净而世界仍留着错误，**比不编辑更差**（51%→66% vs 50%→44%；27 点交互） | ❌ 对象是**记录与模型**，不是 harness 的补救设施 |
| **Can You Undo It?** | **536 个 MCP tool / 20 个 MCP server** | 提出 Reversibility Classes（R0–R4 声明式词汇 + 分类器 + 门卫 + 注册表） | ❌ **机制论文**，对象是 MCP tool 不是 coding-agent harness；自陈 registry 条目是 **draft**、用 AI 协助起草、*"**this is not independent agreement**"*、实验全用 **synthetic local fixtures**、*"does not establish registry-wide accuracy, reduced production harm or general recovery reliability"* |
| **Losing and Reclaiming Control** | **Claude Code / Codex / Gemini CLI 的 1,161 条公开 issue** → 筛 106 → 重建 **30 个 episode** | HCI 框架「perceived control contract」；3 个 episode 硬控制失效，**17 个控制存在但人看不见它覆盖什么/由哪部分执行** | ⚠️ **最接近的一篇，见 §3** |

## 3. ⚠️ 2611.40089 是一个此前漏掉的 collider，而它同时冲 D7 和 D8

**这篇原先层级未记录，读完发现它是本批最该认真对待的。**

**它对 D7 的冲击**（此前完全没登记）：

- **开篇案例就是 Gemini CLI 的 deny 规则**：14 条 deny 规则已加载、policy listing 确认 active，agent 仍然删了分支两次 —— *"the rules were loaded but **not enforced for shell commands**"*。
- **一个 Claude Code 案例**：安全规则放在项目子目录（文档支持的功能），*"The rules loaded **only when the agent opened a file through one particular tool**. When the agent **edited files through shell commands instead, the rules never loaded**, and a corrupted file reached version control and backups before anyone noticed."*
- **而且他们核了源码**：*"For the two open-source products, we checked several mechanisms against source code and merged fixes."*

→ **「守卫只在声明过的编辑工具上生效、shell 绕过它」这个现象，这篇有实例、有编码、有源码核对。** 这是 D7 在 Weng 之外的**第二个占位者**。

**但它自己封了一道口，而这道口正是 D7 残余的位置：**
> *"This is an **exploratory analysis of a purposive sample**; the counts describe these episodes, **not how often such failures occur**."*
> *"We **do not claim** the first taxonomy of agent failure or the first evidence that agents violate constraints."*

→ **它没有分母，而且明说自己没有。** D7 残余的那个「上游文档确定边界的危险族 + 十二个集合两两不等」正是一个分母论证。

**它对 D8 的冲击**：
- *"the person's question was not 'how do I undo this?' but **'which version of the state is real?'**"*
  🔴 **2026-12-12 更正（D11 子调研一手复核）**：这一处讲的是**对话的两个视图之间**的分歧 —— 原文的情境是 *"After two restarts, the newer conversation was gone and an old checkpoint reappeared with a Continue button"*，与之对照的是 *"the later, completed work remained in the **saved transcript on disk**"*。**它不是「对话 vs 工作区」。** 任何引它来撑「对话层与文件层分歧」的地方都必须改述 —— 支撑那条分界线的是**另一句**（§6.3 *"separate restoring the conversation from restoring the workspace"*），**那一句成立**。
- *"even a merged fix left already-stuck histories **without a supported repair**"* —— 接近 D8 的「19/20 修复只修成因」，但是**单个 case family、定性**。
- 恢复负担编码：moderate 11 / high 5 / extreme 2 / low 1 / 未记载 11。

**⭐ 而它有一条反过来帮 D8 的**：它的设计建议之一逐字 ——
> *"A recovery interface should ... **separate restoring the conversation from restoring the workspace** or any outside system."*

→ **「harness 自己的状态」与「用户工作区」这条分界线不是 D8 为了让数字好看而划的** —— 一篇独立的 HCI 研究把同一条分界线作为设计建议提出来了。**这正面回应 agy 的「靠剔除 settings.json 收窄到 workspace」那条质疑的一半**：分界线有外部依据。

## 4. D8 的裁定

| 判据 | 改判后 |
|---|---|
| **1 重要** | ⚠️ **主张必须换。** 「代码能回滚 ≠ 损害能撤销」是**背景**（四篇已占）。D8 的主张只能是**不对称本身**：harness 为自己的落盘状态建了完整的迁移与修复设施，为用户工作区里被它弄坏的内容什么都没建 —— **而两边的差别不在能力也不在意愿，在记录** |
| **2 gap** | ✅ **主结果不被占（本次五篇全文核实）。** `asymmetr` 五篇全 0；harness 自状态迁移普查无人做（`migrat` 的 6 次是 UndoBench 的 benchmark 任务）；`gitignore`/`ignored by git` 五篇全 0 → 排除文件类那一层无人碰；修复 PR 里有无补救代码的那条独立证据线无人做；被拒的补救 PR 这条无人做 |
| **3 可测** | 已做完（273/0 是穷举核对） |
| **4 motivation** | 强，且**新增一条外部支撑**：2611.40089 独立地把「恢复会话」与「恢复工作区」作为必须分开的两件事写进设计建议 |

### 对 agy 两条质疑的回应（基于全文，不是基于我的记忆）

| agy 的质疑 | 全文核实后 |
|---|---|
| 「『能回滚≠能撤损害』已被 2611.27090 占」 | ✅ **成立，而且更强 —— 是四篇而非一篇。** D8 的判据 1 原表述作废 |
| 「残余 273/0 推翻不了假设」 | ⚠️ **这是一个质量判断，留给三方辩论。** 但可以确定一件事：**273/0 不是主张一的缩小版，它是另一个测量**，分母是十二个仓库的迁移清单，五篇里无一触及 |
| 「靠剔除 `settings.json` 收窄到『workspace』才过关」 | ⚠️ **部分不成立。** D8 原文没有剔除它 —— 它把那条**归入**「只要格式是 harness 自己定义的」这一类并明写出来。而这条分界线有外部依据：2611.40089 独立提出 *"separate restoring the conversation from restoring the workspace"*。**不过「0 还是 1」这个修辞差别仍在，273 比 1 与 273 比 0 的叙事强度不同，这一点我同意 agy** |

## 5. 本轮补读新增的两条待办

1. **2611.40089 必须进 D7 与 D8 的 related work，并正面比较。** 它此前完全没登记层级，而它是 D7 的第二占位者。
2. **D8 的主张一必须改写成背景**，并引全部四篇（2611.27090 / 2611.22075 / 2611.14654 / 2611.40089）。

## 6. 三次补读的方向统计

| | 结果 |
|---|---|
| **D6（Rahman）** | 占位**不成立** → kill 作废 |
| **D7（Weng）** | 占位**成立且远超原记录** → 判据 2 不成立 |
| **D8（五篇）** | 主张一占位**成立且是四篇不是一篇**；**主结果不被占** |

> **三次三种结果。** 没有一次与补读前的记录相同 —— **而三次都是只有读了全文才知道。**
