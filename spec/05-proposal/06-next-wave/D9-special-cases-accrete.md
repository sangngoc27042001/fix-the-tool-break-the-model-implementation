# D9：per-provider 特例的收敛事件存在，但撑不过两个月

**一句话结论**：软件工程常识说「维护欠债会被清理」—— 在四个 coding-agent harness 的完整 git 历史里，**把 N 个 per-provider 特例收敛成一条不点名服务商的规则的提交确实存在（至少 7 次，带 SHA）**，所以「只增不减」作为陈述是**假的**；真正测得住的量是**收敛的存活期** —— 四次可定日的收敛之后，同一字段族的点名特例在 **46 / 49 / 60 / 64 天**内回来，净曲线从未下降（opencode 单文件身份字面量 1→55，goose 声明表 2→57，qwen-code 3→11 + 0→15）。

---

## Background

2026-12-11。**阅读层级**：四个仓库 `git clone --filter=blob:none` 完整历史、只读、本人一手；论文全文 8 篇（清单在末尾）。
四个仓库的 HEAD：qwen-code `bf3a00d233`（13,839 commits）、opencode `51ad7bc5a6`（24,533）、goose `bcf21779d`（6,189）、cline `271201e04`（7,809）。

本方向来自 `gap-landscape-two-maps-2026-12-11.md` **表二行 11**（「维护策略会被清理」在 harness 这儿不成立，待证，第二列只有「SATD 沾了一点」）。
ROADMAP §7 的已固定事实里与本方向直接相关的三条：qwen-code HEAD 上 11 个服务商专属文件 + 1 个默认；134 个 reasoning PR、20 个月、标题点名的服务商 1→19 单调增；opencode 四个 `detect*` 函数 22 个 provider 名比对 + 20 个 URL 子串 + **0 个载荷形状判据**。

> ⚠️ **本次测量更正了一条已固定事实。** `pilot-diff-level-validated-2026-12-11.md` 写「11 个服务商文件每一个都诞生于它自己那一个 PR」。diff 级重数：**11 个里只有 7 个**诞生于专为该服务商开的 PR（modelscope #848、minimax #3677、mistral #3882、mimo #4281、openrouter #9758、cerebras #11049、fireworks #11701）；另外 4 个不是 —— `dashscope.ts`/`default.ts`/`openrouter.ts` 三个一起来自 `51b5947627`（2025-09-09，#501，一次重构），`deepseek.ts` 来自 `9a0cb64a34`（2025-09-29，#735，标题只提 DashScope），**`zai.ts` 来自 `2c95d9383f`（2026-07-02，#6072）—— 那个 PR 的标题是「unified reasoning effort」**。最后这一条见 Motivation。

## Motivation

**两个一手场景，各是一句话就能看懂的反常。**

**(一) 统一的那个 PR 自己造了一个新特例。** qwen-code `2c95d9383f`（2026-07-02，#6072）标题逐字 *"feat(core,cli): unified reasoning effort with /effort command"*，而同一个 commit **新建 `provider/zai.ts` +140 行与 `zai.test.ts` +201 行**，并改 `dashscope.ts` +87。统一与攒在同一个 diff 里。

**(二) 收敛做成了，64 天后被撤销。** `4990fb093a`（2026-06-22，#5539）逐字 *"refactor(core): replace OpenRouter/Requesty provider classes with customHeaders in preset"*，14 个文件 **+188/−643**，删掉 `openrouter.ts`+`requesty.ts` 及其测试 —— 两个点名特例被一个不点名的通用字段 `customHeaders` 吸收，这是教科书式的收敛。**64 天后 `bd42e67137`（2026-08-25，#9758）把 `openrouter.ts` 原地加回来**，因为 "emit OpenRouter's reasoning disable when thinking is off" 这件事 `customHeaders` 表达不了。顺带一笔：`requesty.ts` 2026-06-20 加入（#5478）、2026-06-22 删除（#5539），**活了 2 天**。

**为什么这件事值得一篇**：它推翻的不是一个 gap，而是一条默认假设 —— SATD / clone / refactoring 三条线共同的前置假设是「债会被还，问题是还得快不快、还得干净不干净」。这里测到的是**第四种状态：还掉了，然后同一笔债以同一种形式重新借回来**，而驱动它回来的不是人的疏忽，是**对面那个服务商的线上契约**（仓库外的东西）。这把表二行 11 接回了根（「仓库决定程序行为」不成立）。

> **一个与 D7 的对照，是本批方向里唯一的双向证据。** D7 对 goose `crates/goose/src/security/patterns.rs` 的 `THREAT_PATTERNS` 逐 commit 数出 **42 → 42 → 37 → 36 → 36**，**是减少**，删掉的 8 个里 6 个恰好是通用/结构判据，理由逐字 *"reduce FPs"*。
> 于是：**兼容性特例加错了只是多一个死分支（无成本）；安全守卫加错了会挡住正常操作（有成本，用户会投诉）。** 「有没有反向压力」解释了为什么同一个机制在两类代码上走向相反。**本方向的结论必须限定在兼容性特例上，安全守卫侧见 `spec/05-proposal/D7-guard-scope.md`。**

## Related Work

| 工作 | 对象是 harness 吗 | 跟不跟踪修复之后 | 跨不跨模型/服务商 | 结果变量是什么 | 有没有可算的分母 | 阅读层级 |
|---|---|---|---|---|---|---|
| **Paixão** *Hidden in Plain Sight* 2610.37332v1 | **是**（5 个 agent） | 不（release 截面序列，无 git 增删事件） | 跨 agent，不跨服务商 | 运行时捕获的 instruction stack 字符数 / segment 增删 / 动机编码 | **有**：1,886 / 1,911 release，1,867 transitions | **全文** |
| **Sghaier** *Don't Blame the LLM* 2607.03691 (TOSEM) | **是** | 不（固定模型，harness 往前走） | **刻意消掉**（自托管 Qwen3 消 provider 变异） | resolve rate / token / 按 10 组件的 churn 方向 | 有：35 release × 50 任务 | **全文** |
| **Barbaste** *Harness Engineering* 2609.00006 | **是**（11 个） | 不（截面解剖） | 跨（描述性） | 子系统形态、29 个设计模式、13 条观察 | 无（无增删计数） | **全文** |
| Maldonado et al. ICSME'17 *Removal of SATD* | 否（5 个 Java 项目） | 是（生存分析） | 否 | SATD 注释是否消失、谁删、存活天数 | 有：5 项目全量注释 | **全文** |
| Zampetti et al. SANER'20 *Learning Patterns for SATD Removal* | 否 | 是 | 否 | 6 类 removal 策略的分类器性能 | 有：779 removals | **全文** |
| Mastropaolo et al. ASE'23 2308.08943 | 否 | 是 | 否 | 自动修复 SATD 的 EM/BLEU | 有：5,039 removal 实例 | **全文** |
| *How Do Developers Refactor Agents?* 2612.08565 (LangGraph) | **否**（agent 应用，非 harness） | 是（RQ3 测偿还效果） | 否（固定模型/provider） | 17 类重构的频次 + 四类债的偿还 | 有：273 instances / 237 changes | **全文** |
| Silva et al. FSE'16 *Why We Refactor* | 否 | 否 | 否 | 重构动机的主题分布 | 有：463 refactorings / 222 commits | **全文** |
| Krinke WCRE'07 *Consistent and Inconsistent Changes to Clones* | 否 | 是 | 否 | clone 的一致/不一致变更比例 | 有：5 个系统 | **全文** |
| Bazrafshan & Koschke ICSM'13 *Clone Removals* | 否 | 是 | 否 | 有意 vs 无意 clone 移除、移除是否完整 | 有：11 个系统 | **仅摘要（付费墙，未读全文）** |

**三个层上「会不会收敛」有三个不同答案 —— 这张小表是本方向在 Related Work 里的位置：**

| 层 | 谁测的 | 结果 |
|---|---|---|
| 运行时捕获的 prompt / execution policy **文本** | Paixão 2610.37332（**抽读到可判层级**，非全文） | 逐字 *"Execution policy text … **did not shrink between any agent's earliest and latest captured releases** and grew by 3,400 characters in Qwen Code"* |
| 源码里的**安全威胁模式表** | 本项目 D7（一手） | **42 → 36，是减少**，删的多是结构判据，理由 *"reduce FPs"* |
| 版本历史里的 **per-provider 兼容性特例增删事件** | **本方向** | 收敛事件存在（≥7 次），但存活 46–64 天；净曲线单调上升 |

**必须写明的三条差别**（否则评审直接拿 Paixão 打）：
1. Paixão 测的是**运行时捕获的文本**，分母是 release；本方向测的是**git 历史里的增删事件**，分母是 per-provider 单位与 commit。它逐字自陈 *"capturing only the first request to the main model in an empty working directory without user interaction"* —— **看不见 git 历史，也看不见 per-provider 适配器**。它的动机编码里 "model adaptation"（逐字 *"adapts the request to a specific model or provider"*）只占 **23/444**，且从未计数任何代码单位。
2. 它自己给了一个**和本方向同形的反例，而且比我更快**：逐字 *"Claude Code 2.1.69 replaced 18 tool definitions with a single ToolSearch tool … **Release 2.1.70 restored the definitions a day later**"* —— 文本层的「收敛了又回来」，**一天**。这是外部支持，不是占位。
3. Sghaier 已把 LLM Provider 层认定为回归风险最高的组件，也**数过 provider 个数**（逐字 *"OpenCode supports 22 providers, Qwen Code supports 7 … Codex supports 3"*）—— 但那是**一个时间点的截面**（且已过时：qwen-code HEAD 实测 11 个专属模块 + 15 个 preset 条目），并且它的 churn 变量是**按十组件分配的行数**，不是 per-provider 单位的增删事件。

## Research Gap

**SATD 那条线已经测过「债会不会被还」，而且测得很彻底 —— 但它的分析单位让本方向的问题提不出来。** Maldonado et al. ICSME'17 逐字结论：*"between 40.5–90.6% (median 76.7%) of the identified self-admitted technical debt is removed"*，存活期 *"medians range between 18.2–172.8 days and averages—82–613.2 days"*。它的单位是**一条注释**，结果变量是**那条注释的文本是否消失**；RQ4 是一个 14 份回答（回收率 7.4%）的问卷。**全文里 "compatibility"、"vendor"、"platform" 零次命中，"workaround" 只在问卷措辞里出现一次。** Zampetti SANER'20 的六类 removal 策略（method calls / conditionals / signature / exception / return / complex）是**语法层的改动形状**，没有一类涉及「按对方身份分叉」。Mastropaolo ASE'23 把 removal 当 code-change 生成任务。
**→ 三篇全文都没有「按身份分叉的兼容层」这个对象，也没有「收敛之后它会不会回来」这个结果变量。**

**clone 那条线测的是「重复会不会被收敛」，单位是语法重复体。** Krinke WCRE'07（全文）测一致/不一致变更；Bazrafshan & Koschke ICSM'13（**仅摘要**）报有意移除少于无意移除、且移除常不完整。Silva et al. FSE'16（全文）给了收敛重构的动机分布：Extract Method 的 139 次动机里 **"Remove duplication" 只有 14 次**，排第五。
**→ clone 线的「重复」是形态相似；本方向的「特例」是语义互斥**（同一字段 DeepSeek *"must always send"* vs Mistral *"rejects"*，相隔 10 天）。**互斥的两段代码不是 clone，收不进同一条规则 —— clone 的整套判据在这儿不适用。** 不得把本方向包装成 clone evolution 的实例。

**agent 域内最近的对照物是 2612.08565（LangGraph 重构，全文）**：17 类重构、273 个实例的完整目录里**没有任何一类是「收敛 per-provider 特例」** —— 最近的是 *Introduce Model Fallbacks*（3 个实例，1.1%）与 *Generalize Agent Messages*（8 个，2.9%，泛化的是消息类型不是服务商），且对象是 LangGraph **应用**而非 harness。

## RQs

### RQ1 —— per-provider 单位的净增长，以及每个删除事件的真实原因
- **量什么**：三类单位的逐 commit 计数。**U1 per-provider 模块**：provider 分派目录下、basename 恰好指一个具名服务商/端点的非测试源文件。**U2 声明表条目**：per-provider 声明表里的一条记录（preset 文件 / declarative JSON / 生成目录条目 / 一处 `compatibility:{}` 字面量）。**U3 身份判据**：把身份表达式（`providerID` / 模型 id / npm 包名 / hostname / baseURL）与字符串字面量作等值或子串比对的一处。
- **数据**：四仓完整历史（已克隆，只读）。
- **结果变量**：月度净计数曲线；删除事件数，**每个事件人工分四类：真删除 / 搬家改名（假删除）/ 换表示（表↔文件、目录嵌套）/ 退场（整个能力被砍）**。
- **已测结果**：opencode 单文件 `provider/transform.ts` 262 个 commit、13 个月，**U3 不同身份字面量 1（2025-06-19）→ 55（2026-07-20）**，**63 个增加 commit vs 17 个减少 commit**，减少的中位幅度 1 个字面量；goose 声明表 **2（`9251da431` 2025-10-15）→ 57**，全历史**只有一次删除**（`93e6f8d52` 2026-04-16 删 `kimi.json` 13 行、同 commit 加 `kimicode.rs` **881 行** —— 是升级成专属模块，不是收敛）；qwen-code U1 3→11、U2 0→**15 个 preset 文件（其中 14 个点名服务商，1 个通用 `custom-provider.ts`）**，**U2 全历史零删除**；cline HEAD 上生成目录 **313** 条 + `builtins.ts` **45** 条 + `vendors/` 21 个文件。
- **假删除的量级（最大的测量陷阱，已实测）**：naive `--diff-filter=D` 在 goose 给出 **≥45** 个假删除（逐字如 `854fed5e5` *"move anthropic provider into goose-providers"*、`3254eed18` *"Move declarative definitions"* 一次 D 掉 35 个 json），在 cline 给出 **≥79** 个（`803574e7f` *"move api folder to core"* 35 个、`791d23899` *"Move vscode to apps"* 44+14 个），在 opencode 给出 6 个（`793fe4fd05` 把 `google-vertex-chat.ts` 变成 `google-vertex/chat.ts`）。**处理办法**：对每个 D，在**同一 commit 的全树**里找同一服务商身份的任何单位；找到即判「搬家/换表示」。
- **真删除也确实存在，不得一概当 artifact**：opencode `dfa63293df`（2026-10-28，#59977）真删 fal / Black Forest Labs / Replicate / Stability 四个 provider 与 5 个 protocol 文件，`85a043926a`（2026-11-12）真删 runway —— **五个全是媒体生成类，原因是整块能力被砍（退场），不是一般化**；chat/wire 侧真删除 **0** 个。
- **它为假长什么样**：若按上面的分类，**真删除+退场的数量与 U1/U2/U3 的新增同量级**，或某一仓库出现持续的净下降段，则「净增长」不成立。opencode 的 17 个减少 commit 已经是这个方向上的压力。

### RQ2 —— 收敛事件存在吗，有多少，长什么样
- **量什么**：按可判定定义枚举收敛事件。**定义**：一个 commit 算收敛事件，当且仅当 **(i)** 可归于 ≥2 个不同服务商身份的 U1∪U2∪U3 计数严格下降；**(ii)** 被删单位的行为被同 commit 新增或放宽的、**不点名任何服务商身份**的判据吸收（形状/能力/声明字段）；**(iii)** 被删的那些身份在同 commit 的全树里不以任何单位重新出现。
  **为什么它不会把普通重构算成收敛**：(iii) 排掉搬家与改名（单位在别处原样出现）；(ii) 排掉换表示（表→文件、文件→表、目录嵌套都会重新引入点名单位）；(i) 对三类单位取并集，排掉「U1 降而 U2 升」的单机制错觉 —— qwen-code `4990fb093a` 正是用这条被**正确判为收敛**（openrouter/requesty 被通用 `customHeaders` 吸收）。
- **数据**：四仓全部 commit message + diff；先用 `unify|consolidat|generaliz|collaps|dedup|replace .* with (a )?(single|generic|common)` 召回候选，再逐个按定义判。
- **结果变量**：收敛事件数；每事件吸收掉的身份数；净行数。
- **已测结果（这是 RQ2 的答案，照实写）**：**召回到 ≥7 个收敛/统一提交**，其中 2 个完全满足定义：qwen-code `4990fb093a`（2026-06-22，#5539，+188/−643，吸收 2 个身份）、opencode `2c36cbb87c`（2026-01-30，#10743，逐字 *"remove google-vertex-anthropic special case"*，+2/−5）。另外 5 个是统一机制但同时保留/新增点名单位：qwen-code `2c95d9383f`（#6072，同 commit 造 `zai.ts`）、goose `98a54e9ec`（2026-05-20，#9242 *"Add unified thinking effort control across all providers"*）、goose `6357f73ea`（2026-08-26，#11213）、opencode `2b2aacc939`（2026-07-24，#38757 *"generalize Claude adaptive thinking"*）、cline `4fa42771a`（2026-07-29，#12716 *"Consolidate per-provider model refresh handlers onto the SDK catalog"*）。
  **→「只增不减」作为陈述已被本方向自己测为假。** 这也说明 Paixão 那句不能从文本层推广到代码层。
- **反向证据同样要写**：opencode `42bccc301e`（2026-09-06，#47726）逐字 *"refactor(ai): give named providers dedicated modules"* —— 一次**反收敛重构**：删 2 个共享模块、加 5 个点名模块，净 +3。
- **它为假长什么样**：如果按定义枚举出来的收敛事件**远多于 7 个、且覆盖多数身份**，那本方向的问题就从「收敛会不会发生」变成「收敛为什么不彻底」，叙事要重写。

### RQ3 —— 收敛的存活期（本方向真正无人占的那一刀）
- **量什么**：从一个收敛事件到**同一字段族里下一个点名服务商身份的单位被加入**之间的天数（右截尾生存分析）。
- **数据**：RQ2 的事件集 × RQ1 的增删时间线，同仓同字段族配对。
- **结果变量**：存活天数的分布 / KM 曲线；回归时新单位的形态（文件 / 表条目 / 判据）。
- **已测结果（四个可定日的事件）**：qwen-code `4990fb093a` → `bd42e67137` 重加 `openrouter.ts`：**64 天**。opencode `2c36cbb87c` → `26cc924ea2`（2026-03-31，#20266，为 google-vertex-anthropic 加 prompt caching；HEAD 上已是独立文件 `providers/google-vertex-anthropic.ts`）：**60 天**。cline 从 **52 个 per-provider handler 文件**（`src/core/api/providers/`，2026-02-27 实测）收缩到「models.dev 生成目录 + 9 个 vendor-type 模块」，9 个模块首次出现于 `9670d4b23`（2026-04-21，#201）→ `3a3ea6ee9`（2026-06-09，#11371）新增 `minimax-thinking.ts` 103 行：**49 天**（⚠️ 这段收缩跨了 `sdk/` 子树重组，**只作事件级证据，起止计数不进曲线**）；该次收敛之后还继续加 `google.wire.test.ts`(#14991)、`sapaicore.wire.test.ts`(#15141)、`openai.wire.test.ts`(#15489)、`interleaved-reasoning.wire.test.ts`(#15530)，并在 `0671eee43`（2026-12-08，#15845）把整个 Dify provider vendored 进来（12 个新文件）。goose `98a54e9ec` → `65eed5155`（2026-07-05，#10284 *"Disable thinking preservation for Groq"*）：**46 天**；该次统一之后共有 **12 个**点名服务商的 thinking/reasoning 修复（groq、openrouter ×2、deepseek、databricks ×3、anthropic ×2、minimax、google）。
- **它为假长什么样**：若存活期**不被右截尾**（即多数收敛事件至今没有同族点名特例回来），则「收敛撑不住」不成立 —— 现在 4/4 都回来了，但 **n=4，这是本方向最薄的地方**，必须扩到全部收敛事件并报截尾比例。

### RQ4 —— 为什么兼容性特例与安全守卫方向相反（与 D7 共享）
- **量什么**：两类代码各自的「单位增删方向」与「错加一个单位的可观测成本」（有无用户可见拒绝、有无 issue 投诉）。
- **数据**：本方向的四仓曲线 + D7 的 `patterns.rs` 逐 commit 42→36 + 两类单位对应的 issue/PR 文本。
- **结果变量**：两类单位的净方向符号；删除理由的编码分布（`reduce FPs` 类 vs `upstream fixed` 类 vs `capability dropped` 类）。
- **已测到的一个干净实例**：opencode `9427f56e1a`（2025-12-18）逐字 *"rm interleaved thinking filter for certain kimi k2 thinking model providers **that were bugged**"* —— 删掉 2 个身份判据，**理由是服务商自己修好了**。这是兼容性特例唯一被测到的真退休机制，且它不是「重构清理」。
- **它为假长什么样**：若兼容性特例的删除理由里 `reduce FPs` 类占比与安全守卫相当，则「反向压力」解释不成立，RQ4 作废（RQ1–RQ3 不受影响）。

## 最硬的反驳与回答

**最硬的一条：「你自己数出收敛提交了，那本方向的前提不就塌了吗。」**
**答：前提换了，不是塌了 —— 这条被解决。** 主张从「只增不减」改为「**收敛事件存在但不持久**」，而后者是一个比前者更强、更难碰巧成立的陈述：它要求同时测到收敛事件（≥7 个，带 SHA）**和**它们的失效（4/4，46–64 天）。Paixão 在文本层给了同形的独立例子（Claude Code 2.1.69→2.1.70，一天）。**但这条替换把生死线挪到了 RQ3 的 n**：现在只有 4 个可定日的配对。

**第二硬：「这不就是 technical debt 不还 / clone 不收敛的又一个实例吗。」**
**答：只被削弱，没有被解决。** 三条削弱理由都是一手的：(a) SATD 的单位是注释、结果变量是注释是否消失，而这里被删的是**可执行的分派分支**，且 Zampetti MSR'18 的已知结论本就是「注释消失 ≠ 真还债」（**该篇我只读到二手转述，付费墙，标未核实**）；(b) clone 的判据是形态相似，而这里的两个特例**语义互斥**（inject vs filter，10 天，两个文件），互斥的分支原则上收不进一条规则；(c) 驱动回归的变量在**仓库外**（服务商端点契约），SATD / clone / refactoring 三条线的所有仪器都只看仓库内。**但「债会复发」本身不是新现象**，这条反驳不可能被完全消掉。

**第三硬：「维护者可能是有意保留的，你凭什么说它没收敛。」**
**答：只被削弱。** 本方向**不主张任何特例是错的**，只报单位的增删与存活期；意图不可读（也不许问维护者）。能站住的是两条与意图无关的纯计数事实：**收敛事件之后同族点名单位回来了**，以及**反收敛重构确实存在且自己写明了目的**（`42bccc301e` 逐字 "give named providers dedicated modules"）。

**第四硬：「cline 的 `sdk/` 子树是外部导入的，你的曲线不可信。」**
**答：被削弱，并已缩 scope。** cline 的 `sdk/` 里 PR 编号自成一套（#201、#63），与主仓（#10731）不同，说明这段历史部分来自 subtree 导入；因此 **cline 只用于「收敛后再攒」的事件级证据，不进任何净曲线**。cline 的 per-provider UI 组件序列（39@2026-01 → 27@HEAD）**同样被 monorepo 搬迁污染，不作证据使用**。

> 前五个方向的最硬反驳全部「只被削弱」。本方向是 6 个里**第一个有一条被真正解决的**（第一条，靠换主张解决），其余三条照旧只被削弱。

## 本方向没有建立什么

1. **没有建立任何因果。** 没有证明「按身份写的修复导致了后来的 bug」，也没有证明收敛失败使任何用户受损。
2. **没有判定任何特例「错了」。** inject 与 filter 对各自服务商都是对的。
3. **只有四个仓库，且字段族以 reasoning/thinking 为主。** `max_tokens`、tool-call id、tool schema、`developer` role 未做增删计数。
4. **RQ3 的 n=4。** 四个可定日的收敛→回归配对，**不是频率估计，不可外推**；截尾比例未算。
5. **U3 的仪器已被实测证明脆弱，而且我自己栽过一次。** 第一版正则按变量名计数，在 opencode `6d3fc63658`（2025-12-03，#5033）上读出 24→14 的「收敛」，查 diff 发现是 `modelID.includes(...)` 改名成 `model.api.id.includes(...)`，**纯改名假阳性**；`f8bd4ff705` 读出 0 同理。现在用的是不依赖变量名的版本（身份类表达式 × 字符串字面量同行共现），**但它仍是启发式，没有做人工抽样校验**。
6. **没有跨层复现。** Paixão 的文本层与 D7 的威胁模式表层都未在本方向的仪器下复算。
7. **结论不得推广到安全守卫。** D7 实测方向相反（42→36）。
8. **cline 的 `sdk/` 历史与 UI 组件序列不作净曲线证据**（见上）。
9. **没有第二个标注者。** 删除事件的四分类目前是单人编码，无 κ/α。
10. **没跑任何 harness、没跑任何模型、没联系任何维护者。**

## 我读了哪几篇全文

1. **Paixão, Tavares, Almeida, Ahmed**, *Hidden in Plain Sight: an Empirical Study about The Instruction Stacks of Coding Agents*, arXiv **2610.37332v1**（2026-10-27）
2. **Sghaier et al.**, *Don't Blame the Large Language Model: How Agent Harness Evolution Shapes Coding Agent Quality*, arXiv **2607.03691**（TOSEM）
3. **Barbaste, Darrigol, Vu, Wiltberger**, *Harness Engineering: Anatomy, Architecture, and Evolution of Coding Agents*, arXiv **2609.00006v1**
4. **Maldonado, Abdalkareem, Shihab, Serebrenik**, *An Empirical Study on the Removal of Self-Admitted Technical Debt*, ICSME 2017, pp. 238–248, DOI **10.1109/ICSME.2017.8**
5. **Zampetti, Serebrenik, Di Penta**, *Automatically Learning Patterns for Self-Admitted Technical Debt Removal*, SANER 2020, pp. 355–366, DOI **10.1109/SANER48275.2020.9054868**
6. **Mastropaolo, Di Penta, Bavota**, *Towards Automatically Addressing Self-Admitted Technical Debt: How Far Are We?*, ASE 2023, arXiv **2308.08943**
7. *How Do Developers Refactor Agents? Types, Technical Debt, and Effects in LangGraph Systems*, arXiv **2612.08565**
8. **Silva, Tsantalis, Valente**, *Why We Refactor? Confessions of GitHub Contributors*, FSE 2016, DOI **10.1145/2950290.2950305**
9. **Krinke**, *A Study of Consistent and Inconsistent Changes to Code Clones*, WCRE 2007, DOI **10.1109/WCRE.2007.7**

**读了但只到摘要/二手，不得当证据用**：Zampetti, Serebrenik, Di Penta, *Was Self-Admitted Technical Debt Removal a Real Removal? An In-Depth Perspective*, MSR 2018, DOI 10.1145/3196398.3196423（付费墙，TU/e 门户 403）；Bazrafshan & Koschke, *An Empirical Study of Clone Removals*, ICSM 2013, DOI 10.1109/ICSM.2013.16（付费墙，Semantic Scholar 标 CLOSED）。**两篇都正对本方向的要害，落笔前必须拿到全文。**
