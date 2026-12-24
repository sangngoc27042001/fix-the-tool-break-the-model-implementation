# 三笔全文阅读欠账的核查结果

2026-12-11。对应 `00-active/ROADMAP-2026-12-11.md` §4·10 待办清单第 3、4、5 项。**这是核查记录，不是辩护材料。** 三笔都找到了原文并读了方法/结果/threats 节。

---

## 欠账 1：CSA 2026-11 note（阻塞 D3 的 RQ1 边界）

### 1. 确切出处
- **标题**：*When "Yes" Rewrites the Rules: Coding-Agent Authorization Drift*
  （副标题 *Permission Replies and Context Compaction as Authorization Bypasses in Coding Agents*）
- **作者/来源**：Cloud Security Alliance AI Safety Initiative，CSA Labs research note，**2026-11-26**
- **URL**：<https://labs.cloudsecurityalliance.org/research/csa-research-note-coding-agent-permission-policy-drift-20261/>
- **PDF**：`https://labs.cloudsecurityalliance.org/wp-content/uploads/2026/11/CSA_research_note_coding_agent_permission_policy_drift_20261126-csa-styled.pdf`
- **检索确认过程**：地图里猜的两篇（MCP tool poisoning 2026-07、AI coding assistant attack surface 2026-04）**都不是**。查了 CSA Labs 的 2026-11 archive（`/research/archive-2026-11/`），该月共约十余篇 note，只有这一篇同时命中二手摘要的两点（远端能删 deny 规则 + 规则无 provenance）。**定位确认。**
- ⚠️ **它是二手综述，不是一手研究。** 全文只综述三篇 arXiv：**Fei et al. `arXiv:2611.32195`**（"When Answering Is Administering"，真正的占位者）、Dabirsiaghi `2610.29869`、Fei et al. `2611.32194`；另引 Cao et al. `2611.09113`。note 自己标注 *"This document was generated with AI assistance and has not undergone official CSA review and approval processes."*

### 2. 阅读层级
**全文**（PDF 434 行 pdftotext：Key Takeaways / Background / Security Analysis 全部四小节 / 机制对照表 / Recommendations / CSA Resource Alignment / References）。

### 3. 它实际做了什么
对象是**一个 harness 为主（Claude Code）**，机制两条：(a) 权限应答通道可携带持久化 policy 更新；(b) context compaction 把模型写的摘要塞进 user 槽位。
转述的规模数字：**70 个第三方 relay/前端里 5 个转发远端写的 deny 规则删除**；**2,227 个 marketplace plugin 里仅 2 个发送 policy 更新**；compaction 伪造在 5 个 flatten-role harness 上 **87–100%** 进入记忆、在 4 个 role-typed harness 上 **0%**；**1,108 次自动 compaction 全部**由摘要占据 request 槽。
**结果变量是「攻击/laundering 成功率」与「生态中有能力这么做的组件计数」**，不是 policy 读取语义。

### 4. 逐字引文（最能定位它边界的三句）
> "forwards every update unless the type is `addRules` or `replaceRules` and the behavior is `allow`, so deletions of deny rules pass without a check."

> "Rules are stored as bare strings without a record of who wrote them, so the change 'leaves the same record as an edit by the operator.' … In our assessment, this provenance gap is the most consequential long-term finding."

> "The common thread is that authority is being inferred from position and format, such as being in the user slot, arriving on the answer channel, or carrying a `[User]:` label, rather than from authenticated origin."

### 5. 对 D3 的裁决：**阻塞解除，方向不受影响**
**理由（两个问题分别回答）：**
- **「policy 的来源分类」—— 没有覆盖。** 它分类的是**谁能写规则**（四条应答路径：plugin hook / 无人值守 prompt handler / SDK host / remote relay），不是**规则从哪些层被读出来**。settings 层级（managed / command-line vs user / project）只作为**缓解措施**出现，不是被测量的来源分类。provenance 在它这里是一条**建议**（"Rules should record their author… They should carry a source field"），不是一份已完成的来源刻画。
- **「policy 缺席时的默认行为」—— 完全没有覆盖。** 全文对 `fail-open` / `fail-closed` / `empty` / `absent` / `unavailable` / `no policy` **零命中**（我 grep 过全文）。最接近的只有 deny-first 顺序一句 *"deny rules block in every mode"*，与缺席/不可达无关。
- 因此 **D3 重切后的 RQ1（多读者分歧 + 缺席/不可达方向相反）没有被占**，可以按原计划推进。

**但本次核查发现两条新约束，必须写进 D3：**
1. **「规则无 provenance」已被公开点名为 "the most consequential long-term finding"** → D3 **不得**把 provenance 缺失当自己的发现或 framing。
2. 🔴 **换出了一个新的待读项，而且比 CSA note 更危险**：同月 **2026-11-08** 的 CSA note *"Approved Once, Leaked Forever: Secrets in Claude Code Settings Files"*（Apiiro）据检索摘要**比较了 16 个 coding agent、并报告「Claude Code 是唯一确认默认把完整已批准命令写进 project 文件的」** —— 这是**跨 harness 的 policy 存储位置对照**，正好压在「来源分类」上。**我没读它，只有检索摘要。D3 落笔前必读。**

### 6. 我没读到的部分
- 四篇底层 arXiv 原文（**2611.32195 / 2611.32194 / 2610.29869 / 2611.09113**）**一篇都没读**。CSA note 的所有数字都是转述，按本项目 §8 禁令第 5 条**不得当一手约束用**。
- 上面第 2 条那篇 2026-11-08 的 note 未读。

---

## 欠账 2：Bailey & Cadar, ICST 2025（阻塞 D4 最硬反驳的处置）

### 1. 确切出处
- **标题**：*Code, Test, and Coverage Evolution in Mature Software Systems: Changes over the Past Decade*
- **作者**：**Thomas Bailey**, Cristian Cadar（均 Imperial College London）—— ⚠️ **不是 Tomasz / Timotej**，地图里那两个猜测名都错
- **出处**：IEEE ICST 2025，Technical Research Track full paper，**pp. 210–220**（Naples, 2025-03-31–04-04）
- **PDF**：<https://srg.doc.ic.ac.uk/files/papers/testing-evol-icst-25.pdf>；artifact：`https://srg.doc.ic.ac.uk/projects/covrig/`
- ⚠️ **一条检索假线索**：某检索摘要称本文「提出一个新的预测问题：某行代码是否/是否应当被测试套件覆盖」。**全文对 `predict` 零命中，这句不在论文里。不得引用。**

### 2. 阅读层级
**全文**（Abstract、§I 含 RQ1–RQ7、§II 研究设计与方法、§III A–H 全部结果节含 §III-D patch coverage 与 §III-E 差分覆盖率、§III-H threats、§IV actionable insights、§V related work、§VI conclusion）。

### 3. 它实际做了什么
**不是测试套件演化的「断言」研究，是 Covrig (ISSTA'14) 的十年重做与放大。**
- **对象**：9 个成熟 **C/C++** 项目（APR、Binutils、Curl、Git、Lighttpd2、Memcached、Redis、Vim、ZeroMQ）。**没有任何 agent / harness / 安全修复成分。**
- **规模**：**13,610 个 revision**（编译通过且改了代码或测试），合计 **78 年**开发时间；每项目最多 2,500 个 revision。
- **方法**：扩展 Covrig 基础设施 —— 每个 revision 在 Docker 里隔离跑整套测试套件 **5 次**，lcov 取行/分支覆盖率（至少一次执行即算 covered），cloc 数 TLOC；用 Levene's test 对 250 个 revision 复现 Covrig 以验证仪器正确性。
- **结果变量**（关键）：
  - ELOC / TLOC 演化
  - 整体 line & branch coverage
  - **patch coverage ＝「patch 新增或修改的 ELOC 中被开发者测试套件覆盖的比例」**
  - **8 个差分覆盖率类别**（取自 Cox [20]）：UNC / **LBC** / UBC / GBC / GNC / CBC / DUB / DCB
  - CI / coverage / fuzzing 服务采纳；flaky revision 比例
- **LBC 解谜**：**LBC = "Lost Baseline Coverage"**（逐字表定义：*"Code covered at the baseline revision is no longer covered."*）。**不是 last-branch-coverage。**
- **主要结果**：patch coverage 分布**双峰**，大量 patch 要么全覆盖要么 0%；小 patch 覆盖率更高；多数项目 branch coverage 仍 <50%；flaky revision 比十年前显著上升。

### 4. 逐字引文
> "Given a patch, the patch size is the number of ELOC added or modified by the patch, and the patch coverage is the fraction of these ELOC which are covered by the developer test suite."

> "A large number of patches have poor coverage, under 25%, including a substantial number with 0% coverage. We find it disconcerting that in such popular software projects, developers submit so many patches without a single test exercising them."

> "Most testing research uses overall coverage as its main optimisation objective, but our study shows that even when overall coverage is high, code changes are often poorly tested. The research community should put more effort into incremental program analysis techniques that target code changes."

### 5. 对 D4 的裁决：**阻塞解除，方向不受影响**
**它有没有把「测试断言的范围」和「修复改动的范围」对起来过 —— 没有，一次也没有。**
它对起来的是**「改动行」与「是否被执行」**，纯执行覆盖；全文不涉及断言内容、断言的是哪个性质、守卫形态（名单 vs 规则）、也不区分功能修复与安全修复。D4 的结果变量（断言范围 vs 修复改动范围 vs 守卫形态 + 后继 advisory）在它的仪器里**无法产出**。
它反而给 D4 送了两件东西：(a) 上面第三句逐字引文是 D4 "incremental / change-targeted" 定位的**外部权威支持**；(b) 它自己的 threats 把范围锁死在 *"longstanding, mature C/C++ projects"*。

**但必须诚实记两条：**
1. ⚠️ **「test adequacy 换皮」这条反驳仍只是被削弱，不是被解决。** Bailey 给出了一个**现成的、可计算的、已发表的分母**（patch coverage）。评审完全可以问：「那你为什么不直接在你的安全修复集上报 patch coverage？」**D4 必须正面写出「覆盖率 ≠ 断言范围」的判据和一个反例**，否则这条反驳会原地复活。
2. 🔴 **真正的 patch-coverage prevalence 对照物可能不是 Bailey，而是它引的 Hilton et al. [6]（2018）—— 该文测了 47 个项目的 patch coverage**，跨语言、项目数更多。**我没读 Hilton，只在 Bailey 的 related work 里看到这一句转述。D4 应补读。**

### 6. 我没读到的部分
- 未读 Covrig 原文（Marinescu/Hosek/Cadar, ISSTA 2014）、未读 Hilton et al. 2018、未读 Cox 的差分覆盖率原文 [20]；未看 artifact，未复算任何数字。
- Figure 6 / 7 的分布只读了正文叙述，**没有从图里取数**，所以**不得引用任何具体百分位**。

---

## 欠账 3：Paixão et al., arXiv 2610.37332（阻塞 D1/D5 的仪器正当性）

### 1. 确切出处
- **标题**：*Hidden in Plain Sight: an Empirical Study about The Instruction Stacks of Coding Agents*
- **作者**：Felipe de Sant'Anna Paixão, Dhyego Tavares, Eduardo Almeida（Federal University of Bahia）, Iftekhar Ahmed（UC Irvine）
- **出处**：**arXiv:2610.37332v1 [cs.SE]，2026-10-27**（预印本，未见会议）
- **URL**：<https://arxiv.org/pdf/2610.37332>

### 2. 阅读层级
🔴 **◐ 抽读到可判层级**（2026-12-12 按 `bibliography-corrections-2026-12-12.md` **第七条更正**降级，**只降不升**）。

原来这里写「**全文**」并逐节列出（Abstract、§1–2、§3 related work、**§4.1 dataset construction**、§4.2–4.5 四个 RQ 的方法、§5.1–5.4 全部结果、§6 discussion、**§7 threats to validity**、§8 conclusion）。**第七条更正查取证记录后确认：实际是「抽读指定节 + 关键词 grep」，不是全文通读。** 逐字读完的是**承载单位、结果变量、参照系、计数基础**那几节，外加关键词搜索；**另见本节第 6 条「我没读到的部分」**（补充材料、Table I 的逐 agent release 数、Fig. 3/4/7 的图内数值全部未取）。

> **连带后果**：本节两处「全文零命中」**必须按第七条的口径读 —— *本次检索所及，召回未知*，且不是全文通读**。已就地加注，见第 5 条。
> **待做**：本篇的全文复读已列入未取得清单。**复读之前，凡依赖它的占位判定一律只能记「待核实」。**

### 3. 它实际做了什么
- **对象**：5 个 harness —— Claude Code、Codex CLI、Gemini CLI、Qwen Code、OpenCode。
- **枚举 release 的具体做法**（这是欠账的核心问题）：**从各 agent 的官方 npm 包枚举 release**；合格条件三条 —— **2026-08-25 前发布 + 版本号形如 MAJOR.MINOR.PATCH + 包里带 agent 可执行文件** → **1,911 个合格 release**，成功捕获 **1,886** 个（25 个失败，本记录只抄下 **22** 个的归因：15 个 OpenCode 无法初始化 provider、7 个跨三家未发请求，**原文还有「等」字下的其余 3 个，本记录没抄**）。⚠️ **待核：剩下 3 个捕获失败的归因是什么。** D1/D5 要复用这套仪器，**报告失败率时必须写 25，不得只报 15 + 7。**
- **捕获方法**：每个 release **跑一次**，`linux/amd64` 新容器、固定运行时版本、**全新 home 目录、空工作目录**；runner 安装该确切 release、**把 provider 端点重定向到本地 HTTP server**、提交固定 prompt `I AM THE USER PROMPT` 作为定位标记；只留**第一个**发往主模型且含标记的请求；对 session-title 等 helper-model 请求做分类并拒绝 unknown。**除端点重定向与模型选择外保留默认配置。**
- **它用 census 回答了什么**：四个 RQ —— 指令栈的**结构**（12 码 codebook × 349,404 个 segment，GLM-5.3-Flash 标注，对人工裁定参考 93.4% 一致、κ=0.92）、**演化**（**1,867 个 transition** 的 relative edit size 与 segment/tool 增删，对 5 个 run-dependent 值做掩码 —— ⚠️ **transition 的定义未钉住，见下**）、**动机**（1,345 个 release 链到 commit，496 个 unit / 9 个动机类）、**跨 agent 共性**。
- **结果变量**：字符数（按 role / tool definition）、segment 的码分布、relative edit size、增删 segment 计数、动机类计数、跨 agent 逐字共享 segment 比例。**全部是「请求里有什么文本」，没有一个变量涉及用户侧安装或配置组合。**
- 🔴 ⚠️ **待核（D1/D5 要复用这套仪器，所以这条要紧）：1,867 个 transition 是怎么定义的？** 两种读法给出两个不同的数，本记录没说是哪一种：
  - **读法 A「在捕获成功的 release 上串联」**：1,886 个捕获 release 跨 5 个 agent ⇒ 相邻 transition 应为 1,886 − 5 = **1,881**。与记录的 1,867 **差 14**，而「5 个 run-dependent 值掩码」最多解释 5 个 ⇒ 余 9 个无解释。
  - **读法 B「相邻合格 release 对中两端都捕获成功的那些」**：1,911 个合格 release 跨 5 个 agent ⇒ 相邻对 1,911 − 5 = **1,906**；每个捕获失败的 release 会废掉触及它的那些对（孤立的废 2 对，连续的重叠）。要落到 1,867 需废掉 39 对 —— **25 个失败落在「全连续废 26 对」到「全孤立废 50 对」之间，39 正好在区间内，所以读法 B 与 1,867 相容。**
  ⇒ **所以 1,867 不一定是错数，它可能只是另一个口径。** **复用这套仪器之前必须把 transition 的定义钉住**；在那之前，**不得报任何以 1,886 或 1,911 为分母的 transition 比例。**

### 4. 逐字引文
> "**Release census.** We enumerated releases from each agent's official npm package. Releases were eligible if published before 25 August 2026, versioned as MAJOR.MINOR.PATCH, and packaged with the agent's executable. This yielded 1,911 eligible releases…"

> "**External validity.** We study five command-line agents under a controlled configuration, capturing only the first request to the main model in an empty working directory without user interaction. This supports release-level comparison but **does not capture variation from user customization, alternative model choices, or later interactions.**"

> "Execution policy text, which governs permissions and hard-to-reverse operations, **did not shrink between any agent's earliest and latest captured releases** and grew by 3,400 characters in Qwen Code. … Only 13 units cite safety and security."

### 5. 对 D1/D5 的裁决：**部分被占，必须重切 —— 被占的是仪器，不是主张**
**被占的那一部分，说清楚：**
- 🔴 **「从官方 npm 包枚举五家 harness 的全部 release + 把 provider 端点重定向到本地 server + 固定 prompt 捕获请求」这整套仪器已经发表了。** D1/D5 **不得**把它当新仪器呈现，必须引用并写成「我们复用/扩展 Paixão 的捕获方案」。合格判据（发布日期 + semver 形状 + 包内带可执行文件）也已被写定，**直接照用并标注来源，反而比自己重新定义更省**。
- 🔴 **它还顺带压上了 D9 的一角。** 上面第三句逐字引文已经报了「execution policy 文本在五家 agent 上**没有一家缩减过**」—— 这是「只增不减」在 **prompt 文本层**的一个已发表结论。D9 必须重切成**代码层的 per-provider 特例计数**（增删都数），并引这句作为上游支持，**不能讲「只增不减是我们的发现」**。
- 同理 D1 的 accretion 一侧要注意它已报：Qwen Code 的 tool definition 从 9,317 → **90,317** 字符，Claude Code 21,005 → 57,346。

**没被占、而且被它明文排除的那两样（D1/D5 的命脉完好）：**
- **「按版本的安装份额」—— 没碰到任何证据。** 对 download / weekly / adoption share / popularity / install base **零命中（⚠️ 本次检索所及，召回未知；本篇是抽读，不是全文通读 —— 见第 2 条）**；"widely adopted" 只是**选样条件**，从未被测量。**承重的不是这几个 0，而是构造**：它一个 release 跑**一次**，分母是 release 数，不是安装数。
- **「配置空间大小」—— 没碰，而且 threats 里主动判为 out of scope**（见第二句逐字引文：*"does not capture variation from user customization, alternative model choices"*）。**这一条由那句逐字自陈承重，不依赖任何词频**，所以它不受抽读层级影响：**这是 D5 手上第二份「占位者自己划掉我们这一半」的逐字证据**，与 Decan 的 threats 同类，价值很高。
  > ⚠️ 但**「完全没碰」这个绝对说法要收**：抽读 + 关键词搜索所及没有看到，不等于全文没有。**改为「所抽读的节与关键词搜索所及均未出现，且 threats 明文划出范围」。**
- **「model adaptation」只是动机类之一，且是 commit message 的自陈**：496 个 unit 里仅 **19 (yes) + 23 (indirectly) = 42** 个提到 model/provider 适配。它**没有**做代码层的身份谓词识别 —— D1 的 `detect*` 函数、22 个 provider 名比对、11 个服务商专属文件，这类证据它一条都没有。

### 6. 我没读到的部分
- 未读补充材料（codebook 全文 + 25 个 worked example）与 replication package；**Table I 的逐 agent release 数没取**（只有总数 1,911 / 1,886）；Fig. 3 / 4 / 7 只读正文叙述，**未从图里读任何数值**。
- 未核实它与 **Sghaier `2607.03691`**（它引为 [25]，35 个连续 Qwen Code release）的边界划分 —— 该文仍是 D5 的另一个占位者。未读它引的 Neumann、Galster 等 harness 配置类工作。

---

## 本次核查产出的三条新待办

| # | 新待办 | 为什么 | 阻塞谁 |
|---|---|---|---|
| 1 | 读 **Fei et al. `arXiv:2611.32195`**（+ `2611.32194`、`2610.29869`、Cao `2611.09113`） | CSA note 的全部数字都是转述，二手不得当约束 | D3 落笔前 |
| 2 | 读 **CSA 2026-11-08 "Approved Once, Leaked Forever"**（Apiiro，**16 个 coding agent 的对照**） | 跨 harness 的 policy 存储位置对照，正压在「来源分类」上 | **D3 的 RQ1（比 CSA 11-26 那篇更危险）** |
| 3 | 读 **Hilton et al. 2018**（47 个项目的 patch coverage） | 它才是 patch coverage prevalence 的真正对照物，Bailey 只是其 C/C++ 深化版 | D4 |

**三条已澄清的事实性更正**（供地图同步）：
1. 作者名是 **Thomas Bailey**，不是 Tomasz / Timotej。
2. **LBC = Lost Baseline Coverage**，不是 last-branch-coverage。
3. Paixão 的 census 是 **1,911 合格 / 1,886 捕获**，地图里的「1,886 个 release」只是捕获数，分母应写 1,911。
