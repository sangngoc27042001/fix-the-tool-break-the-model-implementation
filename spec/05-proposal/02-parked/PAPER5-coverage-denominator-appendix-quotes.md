# 第⑤篇共用引文索引 —— 分母不在仓库里

**中英两版共用。** 对应 `PAPER5-coverage-denominator-zh.md` 与 `PAPER5-coverage-denominator-en.md`。
先导取证的全部汇总量、口径与两处更正见 `../15-measurements/PAPER5-pilot-report.md`。

本文件三节：**A. 逐字引文**（正文引到的每一句外部文献原文）、**B. 引用台账**（一篇一行，含**阅读层级** —— 这一列从 §4 的 ✓/✗ 表里删掉之后搬到这里）、**C. 阅读层级的判定规则与未取得清单**。

---

## A. 逐字引文

英文原文逐字，中文为意思的一句话转述，不是译文规范。引文只用来支撑它旁边那一条主张，不外推。

### A1 守卫充分性（Weng 等，2610.24545）

> *"Measure adequacy, not presence. Guard counts are a poor proxy for protection."*

测充分性，不要测存在性；检查个数是糟糕的防护代理量。**正文用它说明「同向但回答不了」**，不用它支持本研究的任何主张。

> *"analyzed at one commit each"*

每个系统只分析一个提交。**这是「纯快照、无时间轴」这条构造判定的逐字依据**，也是本研究对它作非占位判定的基础。

另：该文的 *"Path-dependent check"* 一类（101 个 gap / 81 处调用点 / 28 个系统），以及 *"without the sanitizer that an earlier XSS fix added to two sibling renderers"* —— **「一个修复补了两处、漏了兄弟代码路径」这件事已被它量过并写进建议，所以本研究不主张它为新。**

### A2 指令栈普查（Paixão 等，2610.37332）

> *"does not capture variation from user customization, alternative model choices, or later interactions"*

它的设计不涉及用户定制、替代模型选择、或后续交互带来的变化。**出自该文威胁一节（l.653-659）。** 正文用它说明按服务商分流的那些分支在它的可观测空间里不存在。

### A3 命令清单（ShellSieve，2606.15549）

> *"How that verdict is computed ... is immaterial to our analysis"*

那个判决在内部如何计算与我们的分析无关。**出自该文 §5.1。** 正文用它说明「判决在内部如何计算」正是本研究的结果变量。

> *"bounded by what authors thought to enumerate"*

被作者想得到去枚举的那些东西所限定。**「枚举式名单的边界等于作者的想象力」这件事已被它逐字写下，所以本研究不主张它为新。**

### A4 测试实践普查（Pan 等，Tangent，2608.08413）

> *"excluded repositories that primarily served as agent-building examples, frameworks, or projects focused on tasks peripheral to agent functionality"*

排除以 agent 构建示例、框架、以及 agent 功能周边任务为主的仓库。**出自该文 Phase 4**；叠加 *"at least 20 test modules"* 一闸，并且只收 Python。**这是「本研究的对象在它的抽样框外、观测数为零」这条判定的逐字依据。**
（口径更正，已记录在 `../10-literature/bibliography-corrections-2026-12-12.md`：该文「164 仓库」是 Phase 3 的输出，Phase 4 过滤后最终标注语料是 **12 个项目**，其中一个 T1 coding agent 都没有。）

### A5 harness 测试充分性（Xiong 等，2610.04921）

> *"the first empirical study to systematically investigate the test adequacy of harness in real-world agentic systems"*

**本项目对这一篇的一手阅读记录在 `PAPER2-test-scope-appendix-quotes.md`（10 个系统，Python 与 TypeScript；LLM-dependent harness 定义为对模型输出有数据或控制依赖的 harness 代码）。本篇不重复阅读该文**（它由另一组在读），引用的是本项目已有的一手记录。
其判断规则形态分类法的四个取值 **Presence/Shape、Value or Pattern Matching、Size/Threshold、Policy Guard**，以及 `Provider I/O Normalization` 为最大一类，是本篇 §4 两条「不得主张」的来源。

### A6 模型退役迁移（Kim，2609.31288）

写死占 **94%**；停服日之后才迁移占 **82%**；迁移改动中位 **6 行**（prompt-only）到近 **700 行**（fine-tuned）；分母为 **22,555** 个提交匹配出的 **5,139** 个迁移，两名独立编码者 κ **0.89–0.95**。
**对本研究正面支撑的那一条：它把「有没有服务商抽象层」当协变量测了，结论是不降低停服后才迁移的比例。** 这个零在该文里没有解释。

### A7 harness 演化（Ben Sghaier 等，2607.03691，TOSEM）

分母 **35 个 release × 50 个任务**，跑在一个固定的自托管模型上；按十个架构组件统计行变动。威胁一节自陈管不了 model-harness 组合。

### A8 agent 代码存活（Rahman 等，2609.22610）

生存分析；参照系是同一仓库此后的版本历史。**本研究用它说明「在它的结果变量上，一个覆盖率已经掉到几个百分点的修复读数是最健康的那一档」。**

### A9 技术滞后（Decan 等，ICSME 2018）

单位是依赖方包的一条声明依赖，结果变量是技术滞后天数，参照系是依赖约束允许的版本集合，分母是版本格。**这是 §4 唯一在「分母会在修复之后由第三方增长」那一列上为 ✓ 的工作，如实记上。** 它把「用户实际在运行哪个版本」判为范围之外。

### A10 结构性不可复现（本研究运行侧上限的依据）

> *"External resources (e.g., agent-invoked tools, dependent libraries, or LLM providers) may have changed since the issue was reported, making it impossible to reproduce the same failure."*

外部资源（agent 调用的工具、依赖库、或模型服务商）可能在 issue 被报告之后已经改变，使得同一个失败无法复现。**出自唯一建立在这类系统 issue 上的基准的自陈失败原因。** 正文用它说明运行侧的上限是关于世界的事实，不是关于我们工作量的事实。

### A11 被研究对象自己的话（一手源码与 diff，不是文献）

这四条在 `PAPER5-coverage-denominator-zh.md` 的附录 B 表里逐条对应提交号，此处只汇总逐字文本：

> *"leaks the production `<thinking>` shape without provider provenance"* / *"the defense is provider-gated, so endpoints whose provider does not opt in remain exposed."*
> *"The provider must always send the field."*（`762f603e9`, #3729）／*"Mistral's OpenAI-compatible endpoint rejects non-standard `messages[].reasoning_content` fields."*（`7910a5bd4`, #3882）
> *"Re-sync this table on a dependency bump: a new matcher that this table misses fails credentialed installs pre-spawn."*
> *"This is a simple blacklist, not a shell interpreter. ... entries are easy to add"* / *"models (especially weaker ones) use it to edit files anyway"*
> *"so a new region is added in one place"*（`26fba7cd45`, #11856）

---

## B. 引用台账

一篇一行。**阅读层级一列就是从 §4 的 ✓/✗ 表里删掉的那一列** —— 它是我们自己的记账，读者默认我们读过全文，所以不进正文，但信息不丢。
`标识符` 列里凡本项目记录中未核到的一律写 `—`，**不猜**。`支撑哪一条主张` 指正文里真正靠它站住的那一句。

| cite-key | 工作 | 标识符 | 阅读层级 | 支撑哪一条主张 |
|---|---|---|---|---|
| `fix-patterns` | Islam 等，SelfHeal（agent 修复模式，23 种，EASE '26） | 2604.17699 | 全文（项目一手） | 单位=一个已合并的修复、结果变量=属哪一类、参照系=编码者手册、无分母 ⇒ 作用域在结果变量之外；也是「为什么这不是又一份修复模式 taxonomy」那一节的对照对象 |
| `test-practices` | Pan 等，Tangent（测试实践普查，ASE'26） | 2608.08413 | 全文（项目一手） | Phase 4 明文排除本研究对象且只收 Python ⇒ 在本研究总体上观测数为零（AHRQ 第一类叠加的唯一一处） |
| `boundary-bugs` | Chen 等（模型-harness 边界的缺陷报告） | 2607.15684 | 全文（项目一手） | 编码停在「存在一个合并的 PR」⇒ 不跟踪修复之后 |
| `harness-adequacy` | Xiong 等（harness 测试充分性 + 契约式测试生成） | 2610.04921 | **全文，但本篇不自行阅读**：引用 `PAPER2-test-scope-appendix-quotes.md` 的项目一手记录（该文由另一组在读） | 判断规则形态分类法四取值 + `Provider I/O Normalization` 为最大一类 ⇒ 本篇两条「不得主张」；其分母是仓库内部计数 ⇒ 无外部增长人口 |
| `harness-evolution` | Ben Sghaier 等（harness 演化，TOSEM） | 2607.03691 | **◐ 抽读到可判层级** —— 承载单位、结果变量、参照系、分母那几节逐字读完 + 关键词全文穷尽 grep | 固定模型把服务商变化当 confound 消掉 ⇒ 本研究的估计量在它的设计下退化成常数；其逐 release 解决率序列是「曲线还是曲面」那条贡献的对象 |
| `code-survival` | Rahman 等（agent 写的代码的存活） | 2609.22610 | 全文（项目一手） | 参照系在仓库内部 ⇒ 侵蚀事件不产生任何仓库内信号，衰减的修复读数最健康 |
| `prompt-census` | Paixão 等（指令栈 release 普查） | 2610.37332 | **◐ 抽读到可判层级**（同上口径） | 空目录、无交互、只抓第一个请求 ⇒ 按服务商分流的分支未被走到；威胁一节自划界 |
| `model-retirement` | Kim（模型退役迁移） | 2609.31288 | 全文（项目一手） | 唯一真正的外部日历，但仪器只在有官方公告的事件上开火 ⇒ 静默到达读不出；抽象层协变量的零效应是本研究两个分支要解释的对象 |
| `guard-adequacy` | Weng 等（调用点契约充分性） | 2610.24545 | 全文（项目一手） | 纯快照 + 规范性重构的参照系 ⇒ 无时间轴、两类守卫同值。**这条非占位判定是条件性的**（见 C 节） |
| `command-list` | Chen & Lin，ShellSieve（命令清单） | 2606.15549 | 全文（项目一手） | 判决过程声明为黑箱 ⇒ 那正是本研究的结果变量；`bounded by what authors thought to enumerate` ⇒ 三条禁令之一的在先工作 |
| `technical-lag` | Decan 等（技术滞后，ICSME 2018） | —（会议论文，本项目记录中无 arXiv 标识） | 全文（项目一手） | 版本格是真正会由第三方增长的外部人口（本节唯一 ✓）；但三个构造前提在 harness 修复上一个都不存在 |
| `model-or-harness` | Zhang 等（Model or Harness，4 harness × 4 模型 × 6 基准、5 万余条轨迹） | 2610.32483 | **二手，一条一行描述，无一手阅读** | **不支撑任何主张。** ✓/✗ 表整行留空；它是「跨服务商测量已经做过」这条反驳最可能的来源，**第二问的新颖性在它上面是条件性的** |
| `gateway-line` | 网关与转换层（跨服务商对话状态翻译的形式化与测试） | 2611.15543（Liu 等）、2604.09360（Ding） | **二手，一条一行描述，无一手阅读** | **不支撑任何主张**，不进 ✓/✗ 表；只写处置 |
| `agentissue-bench` | 唯一建立在这类系统 issue 上的基准（结构性不可复现自陈） | —（标识符未在本项目记录中核到） | 自陈逐字已核 | 运行侧上限是关于世界的事实 |
| `tnt-llm` | TnT-LLM（taxonomy generation：定长摘要 → generation/update/review 三提示 → 作者复核） | —（标识符未在本项目记录中核到） | 方法来源，按正常引文引 | §7 编码手册第一段的做法来源 |
| `pitfalls` | Engineering Pitfalls in AI Coding Tools（FSE'26） | 2603.20847 | **未取得全文** | **不支撑本篇任何主张**；合成总书目前须取得 |

**覆盖范围声明：** 以上是本次检索与本项目取得所及，不是完整文献。**本篇对自己的任何贡献都不使用「首次」或「此前无人研究」。** 任何「这次检索没找到 X」只记为「这次检索未找到，召回率未知」，不记为「不存在」。

---

## C. 阅读层级的判定规则，与未取得清单

### C1 四个层级的定义

- **全文（项目一手）**：承载论证的那几节逐字读完，而且书目信息与数字都从原文核过。
- **◐ 抽读到可判层级**：分析单位、结果变量、参照系、分母这四样所在的章节逐字读完，加上关键词的全文穷尽 grep；**足以支撑构件论证，不足以称全文。** 本篇据此把 Ben Sghaier `2607.03691` 与 Paixão `2610.37332` 记为 ◐。
  > 这两篇是本轮发现的一处**不利更正**：D1 的 §4 表曾把它们记作全文，而前序取证记录写的是「抽读指定节 + 关键词全文穷尽 grep」。本篇按后者记，并把全文复读列入下面的清单。两篇的构件论证不受影响，因为它们都建立在已逐字核过的自划界句上。
- **二手**：只有一条别人写的描述。**不得当证据用，不得填进 ✓/✗ 表。**
- **未取得**：没有任何一手或可判层级的材料。

### C2 为什么 ✓/✗ 表里有一整行留空

Zhang 等（`2610.32483`）整行 `—`。**填格会把「我们没读」伪装成「它没做」** —— 一个二手的一行描述足以让我们点名它为最可能的占位者，不足以让我们逐格判它做了什么没做什么。这条处置与「占位判定必须建立在全文上、且占位与非占位的证据门槛必须对称」同源：**「被占了」是更危险的那个错误，因为一个被判死的方向不会再被复查。**

### C3 Weng 那条非占位判定的条件性

本篇判 Weng 等（`2610.24545`）**没有占住**本研究这一问，依据是两条已逐字核过的全文事实：每个系统只分析一个提交（纯快照）、参照系是内部反推的规范性重构。**若这条判定被推翻，受影响的是第一问的新颖性；第二问的覆盖率衰减不受影响**，因为那需要一个会在修复之后由第三方增长的外部人口，而该文没有。

### C4 仍待取得（按优先级）

1. **`2610.32483`（Zhang 等）全文** —— 定稿前第一件事，它决定第二问的新颖性表述。若它的设计里确实带一个会自己增长的外部人口，第二问必须重写。
2. **网关与转换层那条线的全文**（`2611.15543`、`2604.09360`）—— 本项目一篇全文都没有，所以正文只写处置、不写判定。
3. **浏览器兼容性与设备碎片化两条线的全文** —— §5 那条最硬反驳的最可能来源，本项目一篇全文都没有。检索方向：把「一个修复或一次特性检测覆盖多少个浏览器或机型」当结果变量的工作，以及以共享能力表的版本历史当分母的工作。**在取得之前，正文不对这两条线说任何「它们没做」的话。**
4. **Ben Sghaier `2607.03691` 与 Paixão `2610.37332` 的全文复读** —— 把 ◐ 升到全文。
5. **`2603.20847`（FSE'26）全文** —— 本篇不依赖它，合成总书目前须取得。
6. **AgentIssue-Bench 与 TnT-LLM 的标识符复核** —— 两条都按正常引文引用，但标识符未在本项目记录中核到，台账里写 `—`，定稿前补。

### C5 跨篇与跨方向的共享事件

| 事件 | 本篇的论证 | 另外几篇的论证 |
|---|---|---|
| 2026-04-29 `762f603e9`（#3729）与 2026-05-09 `7910a5bd4`（#3882）那一对相反判决 | 那个条件准入了多少配置 | 第②篇：那几段测试「对所有 X 都成立」的 X 从哪来；第④篇：动作与条件在一次搬运里各自有没有活下来 |
| 2026-09-15 `26fba7cd45`（#11856）那次收敛及其 84 天后续 | 收敛产物仍按身份索引 ⇒ 覆盖率不因收敛改善 | D9：收敛之后攒特例更省力 ⇒ 收敛不是终态 |

**两处都在各自正文里标成「同一事件，另 N 篇亦引」并写出各自的论证**，否则是评审眼里的同一个结果被计了多次。D1 ↔ D9 的归属判定过程见 `../_archive/15-measurements/AHRQ-gap-rewrite-D1-D9-2026-12-12.md`。
