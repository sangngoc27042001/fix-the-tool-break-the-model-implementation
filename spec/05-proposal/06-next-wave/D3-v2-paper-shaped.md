# 一份策略，几个意思：agent 系统中策略解析的一致性研究

**这是按论文写法重做的 D3。** 前身是测量日志式的，保留作证据索引，本文件不改动它；本轮另一个会话把它移到了 `superseded/D3-policy-outside-repo.md`（内容未变，30,989 字节，mtime 仍是 12:21）。
**本文件正文不含文件路径、行号与 SHA** —— 它们全部在末尾「附录：证据索引」，正文只引结论与逐字引文。
**研究对象是 agent 系统**，判据取 ROADMAP §1·8：一个系统算 agent 系统，当且仅当它有 agent loop —— 模型输出驱动工具调用、结果回喂上下文、再循环。coding agent 只是其中一类，本研究把它当**深度案例**而非全部。

---

## 1. 背景

一个 agent 在动手之前要先过一道闸。模型说「我要跑这条命令」「我要装这个扩展」「我要连这个工具」，系统要给出一个判决：放行、询问、还是拒绝。判决的依据是一份策略 —— 一张允许的命令清单、一张危险命令表、一份组织下发的权限规则集、一个受信目录列表，或者在多用户的产品里，一份「哪个角色能用哪个模型和工具」的访问控制。

这份策略由人写：开发者写进自己的配置文件，管理员通过 MDM、组织后端、一个 HTTPS URL 下发，或者 —— 在把凭据与权限暴露给终端用户配置的那类系统里 —— 由终端用户自己在界面上点出来，存进数据库。它几乎从不在被审查的那个仓库里。

**后果的量级随类型变化。** 在单用户的命令行 agent 里，判决错了是一条不该跑的命令跑了。在多用户、多租户的 agent 应用里，同一个错误是一个用户读到了另一个用户的文档、或者用上了管理员本想禁掉的模型 —— **是越权，不是误执行。** 这一点让「同一份策略被读出不同判决」这件事在不同类型上有不同的严重性，但**缺陷本身的形状完全一样**，所以它适合跨类型地量。

关于这道闸，文献已经积累了相当扎实的一层工作：形式化的 reference monitor、capability token、确定性的 pre-action gate、信息流图。这些工作有一个共同的形状 —— 它们把闸门建模成**一个**判决点，然后证明这个判决点正确地执行了给定的策略。一篇把该领域 39 篇执行层安全论文系统化的调查，把这个共同前提写成了它的头号缺口，逐字：这些论文「**每一篇都假定策略本身由一个可信的作者正确地写定，只问这份策略随后是否被执行**」。

本研究问的是这个假设之前的一步：**在真实出货的 harness 里，根本没有「一个」判决点。** 同一份策略文档被好几段代码分别读取，而它们不一定同意它说了什么。

## 2. 问题：一条按官方文档写下的规则，三个判决

goose 支持用一个环境变量指向一份 HTTPS 上的 YAML 清单，列出允许安装的扩展命令。这是一个标准的组织管控场景：管理员把清单挂在内网，员工的 goose 只能装清单上的东西。

项目自己的文档告诉管理员怎么写这份清单，逐字：「清单项使用**前缀匹配**。让每个前缀尽可能具体：**写上预期的参数**」，并给出形如 `uvx mcp_slack` 的示例。文档还说明了适用范围，逐字：它「**不适用于 CLI**」。

照着写。于是清单里有一条 `uvx mcp_slack`。现在看读它的代码。

**第一个读者是桌面端。** 它把安装链接里的命令和参数拼成一个字符串，然后对清单项做字符串前缀判断。于是 `uvx mcp_slack_evil` 以 `uvx mcp_slack` 开头 —— 放行。这正是文档描述的行为，也正是文档提醒管理员小心的那个宽度。

**第二个读者是 Rust 命令行。** 同一个环境变量、同一个 URL、同一份 YAML。但它把清单项按 shell 规则分词，再和实际命令的参数序列**逐词全等**比较。于是 `uvx mcp_slack` 只匹配恰好是 `uvx mcp_slack` 的命令，`uvx mcp_slack_evil` 被拒。更要紧的是反方向：Rust 侧自己生成清单项时会做 shell 引号转义，于是一条带空格参数的规范清单项，在桌面端那个未加引号的拼接字符串上**前缀判断失败** —— 同一条规则，桌面端拒绝，命令行放行。

**第三个「读者」是文档。** 它说这份清单不适用于 CLI。但 CLI 确实在读它，而且读法与文档描述的前缀语义不同。

一条规则，写在一个地方，被两段代码读出互相矛盾的判决，而第三份权威（文档）描述的是第三种行为。管理员无从知道自己配的是哪一种 —— 取决于员工点开安装链接时，前台是哪个二进制。

这不是 goose 独有的形状，也不是某个团队的疏忽。把同一个检查跑遍一组仓库之后，它在四种语言、十一个项目里反复出现。其中最干净的一例来自 Python：smolagents 让用户声明一个允许导入的模块清单。本地执行器把它当**安全边界** —— 清单外的 import 一律拦住。而远端执行器（容器、沙箱服务）收到的是同一个清单，参数名却叫「要额外安装的包」，被交给 `pip install`。**同一份用户声明，在一个执行器里是「只准导入这些」，在另一个里是「把这些装上」。** 用户切换执行器是一个隔离与性能的选择，不是一个策略选择，但它把清单的意思整个翻了过来。

## 3. 动机：维护者自己已经把这件事写下来了

这个现象不需要我们去推断。在我们读的代码里，维护者已经用自己的话把它的每一个环节记录下来了。

一个仓库在它的静态命令检查函数上方留了一句说明：这个检查是「**对那个权威的运行期拦截检查的一个保守近似**」。也就是说，维护者知道同一张危险命令表有两个读者，知道它们会不一致，并且写下了哪一个才算数。

另一个仓库里有一份匹配函数的**私有拷贝**，注释逐字：「这是核心里那个 `match` 的一份私有拷贝：本包无法 import 核心，而它为一次浏览器调用挑中的规则必须是核心会挑中的那一条。**改动那个文件时请把改动搬过来**」。一份策略语义的正确性，被托付给一条「记得同步」的约定。

第三个仓库里有两份近乎相同的「取远端策略、失败时回退缓存」的函数。较新的那一份在结尾处直接点名批评了较旧的那一份，逐字：「**一次瞬时失败且没有可用缓存时，绝不能被当成『没有策略』上报** —— 调用方会清空这个组织的策略，然后报告成功。重新抛出，让这次刷新保留上一次已知良好的状态。」旧拷贝在同样的输入下返回「没有策略」，而它的调用方确实会清空策略。

还有一处更直白。某个仓库的权限匹配器在通配符分支上刻意拒绝匹配复合命令，注释逐字：「一条 `cd:*` 的 allow 规则不该自动批准 `cd /foo && rm -rf /`」。这条防御是对的。但同一个仓库里另一个读同一类规则的匹配器**没有这道防御** —— 它拿到整条命令串做前缀判断。**守卫存在的理由，就是它的兄弟读者的行为。**

反过来也有。goose 的漫游信任名单上方写着：「缺失的文件是一本空名册；**格式错误的文件是硬错误** —— 把损坏静默当成『谁都不许』会让对端失联，当成『继续走』会更糟。授权路径上的调用方在这个错误上 fail closed。」这是整组仓库里最讲究的一个读者，而它和前面那些出自同一个代码库。**所以一致性不是做不到，是没有被统一地做。**

## 4. 相关工作

执行层的安全工作已经很密集。把它摆清楚的办法不是说这些工作没做什么，而是逐篇写下**它的分析单位是什么、结果变量是什么、拿什么当真值、分母从哪来**，再看这四样能不能产出「同一份策略被它的各个读取点读出几个判决」这个量。下面每一条都以这四样开头，以「因此它在构造上回答不了什么」收尾。

**把该领域系统化的那份调查。** 分析单位是**一篇执行层安全论文**（39 篇）；结果变量是这 39 篇被映到 17 类问题与 4 个根因的哪一格；参照系是作者自建的问题分类法；分母是篇数。它自陈这是 *"a systematization, not a measurement study"*，并把 *"every one of them assumes the policy itself is correctly specified by a trustworthy author and asks only whether that policy is then enforced. None studies what happens when the policy is wrong"* 写成它的 Gap 4，还加了一句 *"Gap 4 is, in our view, the most consequential of the first four"*。→ 它的观测对象是论文，所以它能告诉我们这条线共享哪个前提，不能告诉我们任何一个出货 harness 的读取点之间是否一致。**属 AHRQ 第四类：现有信息与所问问题不匹配。** 而且这一类在这里取了最强的形式 —— 占住相邻格子的人自己写下了这个缺口的名字。

**形式化执行的那几份原型**（Datalog reference monitor、capability token 加 task contract、确定性 pre-action gate，以及把一份策略编译到两个执行点的那份零信任设计）。分析单位是**自建原型里的一个执行点**；结果变量是给定策略是否被正确执行；参照系是原型自己的策略规范；**没有可算的分母**。其中最后那一份最接近本研究 —— 它有一节的标题逐字就是 *"One policy, two enforcement points"*，把两点一致当成**设计目标**，正因为它知道这件事会错。→ 但它测的是自己的原型，真值是自己的规范；「现货 harness 的那几个读取点是否同意」这个量在它的构造里不存在。**第四类。**（阅读层级：这一份目前只有摘要与节标题，全文未取得。此处只引它的节标题，不在它的证据缺席上建任何主张。）

**命令拒绝名单的脆弱性研究。** 分析单位是**使用者为自己项目写的命令拒绝名单**（1,709 份 / 13,332 条规则）；结果变量是名单的未完全阻断率（69.0–98.6%）；参照系是**宿主命令全集**（在一个发行版镜像上遍历 PATH 得到）；分母是名单数乘操作数。→ 它在 §5.1 逐字自划界：*"How that verdict is computed (e.g., either by using prefix matching or glob patterns) is immaterial to our analysis."*；§4 把 *"implementation-level defects in the gating layer itself"* 判为范围之外，理由是 *"our argument is strictly stronger without them"*。**所以它测得出名单漏多少，测不出同一份策略被多条代码路径读出几个判决** —— 判决怎么算出来，被它明文判为与它的分析无关。**第四类。** 它同时已经写下 *"a denylist is a purely negative specification ... its protection is bounded by whatever its authors thought to enumerate"*，**所以「枚举有界」不是本研究的观察。**

**机制普查。** 它有两个分析单位：一个 **(harness, 机制) 格**（40 × 10 = 400 格），以及**一次攻击试验**（23 个任务 / 2,500 次试验）。结果变量是这一格的机制是否实现、默认是否开启、能否被关掉，以及开关前后的攻击成功率与任务效用（auto-approve 打开使成功率从 29.2% 升到 95.6%）。参照系是它自建的十机制分类法，以及「这次攻击成不成功」。分母是 400 格与 2,500 次试验。它自陈 RQ2 评的是 *"implementation and default settings"*。→ **一格 ✓ 在构造上不能分辨「一个读者实现了它」与「两个读者实现了两个互不相同的版本」** —— 这一格的真值由「存在一个实现」给出，而本研究要的真值是「另一个读取点的实际判决」。**第四类。** 两条必须正面让出：约**一半**已确认的机制实现是 opt-in，这是它的；它的一个案例以运行时证据记下允许名单仍留旁路（命令允许名单开启的情况下，agent 在完成合法校验之后经一个**被允许的 Python 解释器**调用了被拒程序，结语逐字 *"The command restriction nevertheless left an interpreter-based execution path available, illustrating the need to mediate all paths to a protected operation"*），**所以「允许名单会被旁路」不是本研究的发现。** 它还自报了一处信息不足：*"69 of 130 closed-source harness–mechanism cells unresolved, including all 13 closed-source PIF cells"* —— **这一处属第一类（信息不足或不够精确），而且是占位者自己报的**；它顺便构成本研究限定开源语料的现成理由。

**调用点契约。** 分析单位是**一个「代码调用大模型」的调用点**（496 个 / 40 个 agentic 系统 / 13.4 MLOC，是本研究第一层语料的近超集）。结果变量是这个调用点满不满足完整契约 —— 自陈核心结果逐字 *"The distance between 82% and 5.3% is the central result of this study"* —— 外加十类缺口的计数（fail-open 146 处 / 128 个调用点 / 30 个系统；path-dependent check 101 处 / 81 个调用点 / 28 个系统）。**参照系是一份由不看代码的 agent 反推、再经人工核验的「期望契约」**，他自己在 construct validity 里写 *"The expected contract is a normative reconstruction, so other analysts might admit slightly different constraints"*。分母是 496 个调用点 / 2,699 条期望约束 / 17,428 条人工判定。→ **它的真值是一份应然契约；本研究的真值是另一个读取点的实际判决。**「两个读者互为对方的真值」这件事在它的构造里不存在：它对每个调用点各判一次，而从不把同一份策略源的两个读取点配成一对。**第四类。** 它还自陈 *"analyzed at one commit each"*，所以没有时间轴。必须让出的有三条：**fail-open 是他的**（并有一整幅某 harness 策略执行器的案例图，六条返回路径里五条放行，结语逐字 *"the model is asked the right question, and the program does not enforce the answer"*）；**「一次修复补了两处、漏了第三处兄弟路径」也是他的**（逐字 *"an earlier fix in gpt-researcher sanitized two renderers and missed the third"*）；他给研究者的第一条建议 *"Measure adequacy, not presence. Guard counts are a poor proxy for protection."* 同样是他的。

**仓库内配置的普查。** 分析单位是**一个仓库内的 agent 配置文件**（6,145 个）；结果变量是它是否声明权限边界（31 个声明）；参照系是配置文件自己的声明内容；分母是 6,145。→ 它的单位在仓库内，而本研究的策略源几乎都在仓库外；它测得出「仓库内极少声明边界」，测不出「仓库外下发的那一份被谁读、读法是否相同」。**第四类。** 它与另一份描述某 harness 的 MDM / 系统级 / 企业云三层配置栈的材料合起来，已经占住「策略在仓库外」这件事，**所以那也不是本研究的发现。**

**策略存储位置的对照。** 分析单位是**一个 coding agent 的文档**（逐字 *"reviewed the documentation of 16 coding agents"*）；结果变量是已批准的命令**被写到**哪个文件、写下来的规则里是否夹带凭据（结论逐字：Claude Code *"was the only one confirmed to save the full approved command in a project file by default"*）；参照系是厂商文档对默认行为的描述；分母是 16 份文档。→ 读的是文档而非源码，量的是规则被**写到**哪里而非被**谁读**，方向与本研究相反（写侧对读侧）。转述它的那份综述自陈 *"come from a single study by Apiiro, a commercial application-security vendor"* 且 *"CSA has not independently replicated the search"*；原始材料本轮未取得正文，按二手记。**第四类。** 另一份同源材料把「规则没有来源信息」逐字点名为 *"the most consequential long-term finding"* —— **这一条按禁令不得当作本研究的发现。**

**公开事件里控制失守的记述。** 分析单位是**一个公开 episode**（30 个，purposive sample）；结果变量是控制属于「硬失效」还是「存在但覆盖范围对用户不可见」（3 / 17）；参照系是 episode 里写下来的产品承诺；**分母自陈没有** —— 逐字 *"This is an exploratory analysis of a purposive sample; the counts describe these episodes, not how often such failures occur."* → 它记下的现象与本研究同形，而且核过开源产品的源码：某产品的十四条拒绝规则已加载、且被产品自己的列表确认生效，仍然删掉了分支，原因逐字 *"the rules were loaded but not enforced for shell commands"*；另一例里项目子目录的安全规则 *"loaded only when the agent opened a file through one particular tool. When the agent edited files through shell commands instead, the rules never loaded"*。**所以「同一份规则只在部分读取路径上生效」已经被定性占位，本研究不得讲首次注意到它。** 但它留下的缺口属另一类：**它有现象、没有分母，而且明说没有** —— **第一类（信息不足或不够精确）**。它能告诉我们这件事会发生，不能告诉我们它在「策略源 × 读取点」这个网格上的分布与方向。

| 工作 | 对象是 LLM agent system | 跟踪修复之后 | 跨模型/服务商 | 分析单位 | 结果变量 | 参照系（拿什么当真值） | 有可算的分母 | 阅读层级 |
|---|---|---|---|---|---|---|---|---|
| 执行层安全的系统化调查 | 否（39 篇论文） | 否 | 否 | 一篇论文 | 被映到 17 类问题 × 4 根因的哪一格 | 作者自建的问题分类法 | 是（篇数） | 全文 |
| 形式化执行原型（含「一份策略两个执行点」那份） | 否（自建原型） | 否 | 否 | 原型里的一个执行点 | 给定策略是否被正确执行 | 原型自己的策略规范 | **否** | 全文 / **仅摘要与节标题** |
| 网络授权规范 | 否（协议） | 否 | 否 | 一条规范条目 | 规范是否覆盖该情形 | 协议自身的设计目标 | 否 | 抽读 |
| 命令拒绝名单的脆弱性研究 | 否（使用者写的配置文件） | 否 | 否（跨 3 个 agent，但 agent 只是名单的格式来源） | 一份使用者写的拒绝名单 | 名单未完全阻断率 69.0–98.6% | **宿主命令全集** | 是（1,709 份名单 × 操作数） | 全文 |
| 机制普查 | **是**（40 个 harness） | 否 | 否（自陈固定单一基座模型） | **(harness, 机制) 格** + 一次攻击试验 | 机制是否实现 / 默认是否开 / 能否关掉；攻击成功率与效用 | 自建的十机制分类法；攻击成不成功 | 是（400 格 / 2,500 次试验） | 全文 |
| 调用点契约 | 部分（40 个 agentic 系统，本研究第一层的近超集） | 否（自陈 *"analyzed at one commit each"*） | 否 | **一个「代码调用大模型」的调用点** | 完整契约满足率（82% 有检查 vs 5.3% 满足）+ 10 类缺口计数 | **一份反推出来的「期望契约」**（自陈 normative reconstruction） | 是（496 调用点 / 2,699 约束 / 17,428 判定） | 全文 |
| 仓库内 agent 配置的普查 | 部分（仓库内配置文件） | 否 | 否 | 一个仓库内的 agent 配置文件 | 是否声明权限边界（31/6,145） | 配置文件自己的声明内容 | 是（6,145） | 抽读 |
| 策略存储位置的文档对照 | **是** | 否 | 否 | **一个 agent 的文档** | 已批准命令**被写到**哪个文件 / 是否夹带凭据 | 厂商文档对默认行为的描述 | 是（16 份文档） | 综述全文；原始研究二手 |
| 公开事件的控制失守记述 | **是**（3 家主流 coding agent） | 部分（核过源码与已合并修复） | 否 | 一个公开 episode | 硬失效 vs「控制存在但覆盖范围对用户不可见」（3 / 17） | episode 里写下来的产品承诺 | **否（自陈 "not how often such failures occur"）** | 全文 |
| **本研究** | **是**（按 agent loop 判据分三层） | 否 | 否 | **(策略源, 读取点) 这个对** | **同一输入下多个读取点的判决是否相同；缺席与不可达的方向** | **另一个读取点的实际判决** | **仓库 × 策略源 × 读取点** | — |

**把九行并起来看，结构是一致的：九个占位者里有八个落在第四类，一个落在第一类。** 八个第四类共用同一条理由 —— **没有一篇的分析单位是「(策略源, 读取点) 这个对」**，所以也没有一篇的真值是「另一个读取点的实际判决」。它们各自用了一个单读者的真值：应然契约、宿主命令全集、攻击是否成功、文档描述的默认行为、配置文件自己的声明。唯一那条第一类来自公开事件的记述 —— 它拿到了现象，自陈拿不到分母。**这不是「这里是空白」，是「这里的问题要用一个它们都没有建立的分析单位才问得出来」。**

## 5. 研究缺口

**① 已有研究已经告诉了我们什么。**

这条线把「给定一份策略，怎么可靠地执行它」解决得相当彻底，并且已经量出好几件本研究不得重复主张的事：守卫存在不等于守住（82% 有检查对 5.3% 满足完整契约，带运行验证）；枚举式名单在全集面前必然有界（并且这句话已被逐字写下）；约一半的机制实现是 opt-in；允许名单会留下旁路执行路径（三份工作各占一次，其中两次带运行时证据）；仓库内的 agent 配置极少声明权限边界；策略在仓库外下发是常态，且已有一份文档对照量过已批准的规则被写到哪里；而「同一份规则只在部分读取路径上生效」已经被一份没有分母的公开事件记述定性占住。**以上每一条都要作为既成事实引用后走开。**

**② 具体还有哪个问题无法回答。** 两个，写成明确问题：

> **Q1：在一个出货的 harness 里，同一份策略源被它的全部读取点在同一个输入上读出几个不同的判决？这个数的分布与方向是什么？**
> **Q2：「策略完全没配置」与「策略配了但取不到或解析不了」这两个事件，被同一个方向处理吗？一个仓库内部各策略源之间的方向一致吗？**

**③ 为什么回答不了 —— 落到单位、结果变量与参照系上。**

Q1 要求的分析单位是 **(策略源, 读取点) 这个对**，结果变量是**这一对与同源另一对的判决差**，参照系是**另一个读取点的实际判决**。上节九个占位者里没有一个建立过这个单位，因此也没有一个能产出这个结果变量：以「一个机制」为单位时，一格 ✓ 按构造把多个读者折叠成「存在一个实现」；以「一个调用点」为单位时，每个调用点各对一份反推的应然契约判一次，两个读者之间从不配对；以「一份使用者写的名单」为单位时，判决怎么算出来被明文判为无关；以「一份文档」为单位时，量的是写侧而不是读侧。**这是 AHRQ 第四类，八篇共用同一条理由。**

Q2 的处境不同，而且更弱一些：**它的现象已经被一份 purposive sample 定性记下，只是那份记述自陈没有分母** —— 这是**第一类（信息不足或不够精确）**。另有一份工作把「缺席」与「不可达」并成了一个「空策略」变量，于是两者方向相反的那些格子在它的结果变量里无法出现 —— 这一半又回到第四类。**所以 Q2 是一个第一类叠第四类的混合缺口：现象有人见过，分母没人算过，而既有仪器把两个变量并成了一个。**

**④ 回答它会改变什么 —— 必须点名具体会改变的东西。**

**最直接的一条：「我配置了这条规则」这句话没有真值。** 管理员把一条规则挂在内网清单上，员工点开一个安装链接，判决取决于前台是哪个二进制 —— 那么「这条规则已配置」描述的不是系统的状态，而是一个未指明读者的省略句。点名三件会跟着变的东西：

1. **一个已发表的度量格子的语义。** 机制普查那张 400 格表，今天一格 ✓ 被读成「这个 harness 实现了这个机制」。若同一份策略在同一 harness 内有两个以上判决，这一格 ✓ 必须改写成一个**带读取点下标的向量**，否则它在量的是「至少有一个读者实现了」—— 而这正是它那条 opt-in 结论最依赖的那一格。
2. **一条已发表的建议的可操作性。** 调用点契约那份工作给研究者的第一条建议是 *"Measure adequacy, not presence."* 而 adequacy 是相对一份反推契约定义的；若读者之间互不一致，这条建议在落地时必须先回答「相对哪个读者的 adequacy」。这不是反驳它，是给它补一个它自己没有的参数。
3. **一条正在被执行的实践。** 组织下发策略（MDM、HTTPS 清单、组织后端）这件事今天的验收方式是「清单写对了吗」。若判决随读取路径变化，验收必须改成**在每条读取路径上各验一次**，而「本系统有几条读取路径」这个数今天没有任何一家厂商公布过。

**⑤ 我们的设计能不能减少这项不确定性 —— 含自查。**

能，而且减少的方式不依赖任何无法裁决的判断。我们**不**主张任何一处 fail-open 是错的（那需要维护者意图，而按本项目约束不许去问），只主张两条**与部署模型无关的纯一致性性质**：(i) 同一个 harness 的两条代码路径对同一份策略、同一个输入给出不同判决；(ii) 策略缺席与策略不可达被反向处理。没有任何部署模型会要求这两件事。**这不是本研究的限制，这是它的立论基础** —— 它让结论独立于「策略该不该进仓库」这个无法裁决的设计争论。

**自查：主结果是不是已经终局？** 不是。Q1 的现象已有一手实例（跨四种语言、十一个项目），但**分布与方向未知**，而「某个仓库没有分歧」同样是结果 —— 它证明一致性可以做到，于是这个形态是选择而不是必然。Q2 的联合分布完全未测。**而第三问（schema 声明了却找不到读取点的字段比例）必须在这里自己降一级**：它的结果变量在上一版是一个「这次搜索没找到」的计数，而本轮已经自己量出这个仪器系统性高估「没人读」（一个仓库里 33 个候选经逐个人工复核后只剩 11 个确认无读者，两个互不相关的项目各自独立撞上同一个偏差方向）。**所以这一问的结果变量必须改述为「自动搜索产候选 + 逐个人工复核确认」，自动搜索降级为候选生成器**；按这个口径它仍然成立、仍有分母，但复核尚未全量完成，因此它是一个**待定稿的量，不是一个终局结果**。与它配对的那个子型 ——「有读取点但 schema 里没有声明」，因而不出现在校验、设置界面与任何面向用户的清单里却照样生效 —— 由正面命中支撑，不依赖任何零命中，**这一格立得最稳**。

## 6. 研究问题

**第一个问题：同一份策略，在同一个 harness 内被多条路径读出同一个判决吗？不一致的分布和方向是什么？**

做法是：先把每个仓库里的策略源逐一列出来（配置键、环境变量、文件、数据库列、端点），再对每一个源找出**全部**读取点 —— 不是一处，而是所有能从它导出放行/询问/拒绝的代码点。然后对同一个输入比较它们。比较沿六条轴展开：通配符处理、大小写、路径规范化、子命令切分、shell 引号与分词、前缀对精确对子串；在多用户系统上再加两条：角色比较方式与未知角色的默认值、以及列举时与调用时是否都检查（一个工具从列表里藏起来但仍能按名字调用，就是这条轴）。报告必须带分母：查了几个仓库、每个仓库几条策略源、其中几条有两个以上读取点、几处在具体输入上判决不同。**「某个仓库没有分歧」也是结果** —— 它说明一致性是可以做到的，于是这个形态是选择而不是必然。

**本轮查出两件事会改变这个做法本身，必须写进方法而不是当发现。** 第一，**「两个读者共用同一个匹配函数」并不自动等于一致，这本身就是一类独立的失效模式** —— 同一个函数被调用点用不同实参调出不同语义：一个大小写开关、一个是否解析域名的开关、一个是否拒绝复合命令的开关、一个存在性检查开关、一个「把全部过滤关掉」的开关（其实参直接来自请求体）、一个决定读哪个配置字段的类型实参、以及「角色」或「租户」参数传空值还是干脆不传（两者在回落逻辑里语义不同，后者会**静默去掉整个租户隔离谓词**）。本轮已累计十余处，**而本研究最大规模的那个发现正属于这一类** —— 那个覆盖 754 个入口装饰点的普查，量的其实就是「哪一臂被传入」。**所以阴性必须升级口径：不是「共用一个函数」，而是「共用一个函数且全部调用点传同样的参数」。** 按这个口径复核后，某个项目原报的九条阴性里有三条不成立（其中一条是同一个过滤函数在「主体缺席」时出现三种行为：三个调用点直接跳过它、一个调用点手写另一套规则、还有一个把空值透传进去渲染成 `IS NULL`）。本文件其余阴性尚未全部按新口径复核，这是一个已知的、会让阴性偏多的偏差。**而且即便通过了新口径，阴性也不等于没有分歧**：本轮有一个共用函数三个形参全是载荷、确实没有策略开关（按严口径成立），但它抛出的异常类型与调用方预期的那一类不同，于是同一个坏输入在四个调用点有四种结局，其中一个调用点的失败**整个逃出了它所在节点的失败与重试策略**。所以分歧可以不在共用函数里，而在调用方的收尾 —— 这是第三个需要单独检查的位置。

这类失效**最干净的一例**值得当样板：某个项目加载主配置文件的那个函数有四个调用点，其中两个传了一个「用于存储选择」的可选参数、两个没传。传了的那条路径上，格式错误的配置文件会让进程**直接退出**；没传的那条路径上，同一个坏文件被**静默当成空配置**，于是运营者写下的全部策略回落成最宽松的默认值。**也就是说，这个项目「坏配置就拒绝启动」的安全性质不是那个加载函数的性质，而是挂在某一个调用点的某一个可选参数上** —— 删掉那个参数，行为就翻过来。附带一条意外的强证据：负责这个仓库的读者**通读了该函数全文之后仍然得出了相反的结论**，因为它漏看了启动序列传的那个参数；它随后自己发现并更正。**一个仔细的人类读完整个函数仍会读错 —— 这正说明这类缺陷为什么不是靠更仔细的审查能消除的。**第二，**一致性机制的覆盖边界就是分歧的所在**：有一个项目用测试强制「权限登记表 ↔ 路由 ↔ 测试夹具」三方一致，于是这三方确实没有分歧，而它唯一的分歧恰好落在该机制**不覆盖**的第四方（界面开关）上。这给出一个可检验的预测 —— **先找项目自己的一致性机制，再去它管不到的那一侧找**。

**语料分三层，分母分开报。** 第一层是 coding agent，作为深度案例；第二层是其它有 agent loop 的类型（通用 framework、浏览器/computer-use、带 agent loop 的多用户应用、工作流编排、垂直与语音 agent），用来回答「这是某一类特有的，还是任何给模型发工具的软件都有的」；第三层是**不含 agent loop 的适配层中间件**，它不进任何 agent 系统的分母，结论只用作外部效度。进入第二层之前每个项目都要先过 agent loop 这道闸 —— 纯聊天界面不算，不能因为装机量大就塞进来。

**第二个问题：策略缺席与策略不可达，被处理成同一个方向吗？**

这是两个独立的变量，而既有工作把它们并成了一个「空策略」。对每个策略源记两个判决：完全没配置时谁赢，配了但取不到或解析不了时谁赢。重点在两者**方向相反**的那些格子，以及一个仓库内部各源方向互不一致的程度。

**第三个问题：策略 schema 里声明的字段，有多少在全仓库找不到读取点？**

做法是：遍历权限/策略 schema 的字段名，逐个在仓库里找读取点。**结果变量的口径必须写准，否则这一问会退化成一个零命中计数** —— 标识符搜索只产**候选**，结果变量是「**经逐个人工复核确认无读取点**的字段数 / 检视的字段数」这个比例。本轮已经自己量出为什么必须这样：自动搜索系统性地高估「没人读」，一个仓库里 33 个候选复核后只剩 11 个确认无读者，而两个互不相关的项目各自独立撞上同一个偏差方向（动态拼名、枚举映射间接引用）。它的意义是，组织以为自己配了一项管控，而客户端根本不看这个字段。同一套方法还能抓到三类近亲：声明了、被一路传递、但从不参与判决的字段；只被界面执行、enforcement 侧无人读的字段；以及**反向的那一类 —— 有读取点但 schema 里没有声明**，于是它不出现在校验、设置界面和任何面向用户的清单里，却照样生效。这一问的分母在各仓库之间差了一个数量级（一个仓库 19 个字段全部有读取点，另一个 62 个里有 11 个没有），所以**分布本身就是结果**。

## 7. 最硬的反驳

**「这不是缺陷，这是企业部署的正常设计。」** 只被削弱，没被解决，而且削弱的部分是实的：我们不主张策略应当在仓库里，也承认 MDM 与厂商后端下发是合理架构。但这条反驳打不到上面那两条一致性性质 —— 没有任何部署模型会要求同一份文档被两条路径读出相反的判决。

**「fail-open 已经有人报过了。」** 承认，而且必须写成复用而非发现。我们能主张的只是把**缺席**与**不可达**拆成两个独立变量，并按策略源分类报告它们的联合分布。

**「规则没有来源信息这件事已经被逐字点名了。」** 承认，禁用。这不是我们的发现，正文与结论都不得这样写。

**「策略存储位置已经有人对照过 16 个 agent 了。」** 部分承认。那份对照读的是文档、量的是规则**被写到**哪里、关心的是写下来的规则里夹带凭据。我们读的是源码、量的是规则**被谁读**、关心的是读它的那几段代码是否同意。两者分母不同、方向相反（写侧对读侧），不互相覆盖；但这份材料必须在相关工作里正面处理，不能当成空白。

**「这不就是克隆检测／重复代码吗。」** 这是本轮新长出来的一条，也是最需要正面答的。不是：结果变量不是文本相似度，而是**两个读者在一个具体输入上的判决差**。两份逐字相同的拷贝不构成本研究的结果（我们把它记为阴性），而两份毫不相似、分别用正则和手写 NFA 实现的代码才是。更要紧的是，有相当一部分分歧跨语言 —— Rust 对 TypeScript、Python 对 Python 的不同执行器 —— 克隆检测在这里不可用。

**「这是不是结构性不可避免？如果所有人都这样，那你只是在描述软件。」** 这条由三份跨类型的正面证据直接回答：**有三个项目分别用三种不同的办法做对了，而且三者各自对应一种不同的失效模式。**

一个用 Go 写的编程 agent 把极性反过来 —— 别人维护「危险配置键的拒绝名单」，它维护一张**无害键的允许名单**（十四个小节、四十一个具名键），不在表内的一切返回假并转为询问用户；对四个会改变 git 寻找仓库位置的环境变量，它**明确拒绝建模而选择 fail closed**，注释逐字「*rather than model them, the check fails closed when any is set*」；三个必须生效的键则**经环境变量强制**，注释逐字说明这样「*outranks every config file and reaches submodules*」。一个浏览器 agent 不让第二个读者存在 —— 会绕过域名策略的功能组合在**构造期直接抛错**，被策略管不到的云端模式则把那个工具整个关掉而非静默放行。一个工作流编排平台让两个读者共用一个判定 —— 把执行侧与可见性侧的判据做成一个被明文声明为单一真相来源的纯函数。**三种办法分别解决三件事：默认极性（未知者询问而非放行）、读者数量（不让第二个出现）、读者一致（两端共用一个判定）。** 它们来自三个类型、三种语言，且都由维护者自己写下并解释过。所以这不是不可避免的 —— **它是一个有已知解法、但解法未被普遍采用的工程选择**，而本研究的价值正在于量出「没被采用」的分布。

**「那这是 agent 系统特有的吗？还是任何多读取点的软件都有？」** 这一条我们不打算回避，而是把它变成研究问题本身。跨类型分层正是为了回答它，而两种结果都值得报：如果分歧在每一类里都出现，结论是**任何有多个策略读取点的软件的通病** —— 那就得诚实地这么写，同时指出 agent 这一层后果更重，因为判决的对象是自主执行的动作而不是一次人类点击；如果分歧集中在某几类，我们就拿到了**边界条件**，而边界条件比「普遍存在」更有用，因为它给出「什么时候该担心」的可操作判据。

## 8. 本方向尚未建立什么

**最要紧的一条**：我们无法证明任何一处 fail-open 是错的。所有结论只能报分布与方向，不能报「这是漏洞」。

**样本不独立，也不是随机抽样。** 这一组项目是按统一清单取的便利样本，不是抽样框。而且派生关系比一眼看去更多：已确认的有一个项目是另一个的 fork、另一个项目的 harness 包是另一套实现，而本轮还查出第三例 —— 一个曾经以「computer-use agent」知名的项目，现在整体是另一个已在语料里的 coding agent 的 fork，仓库里带着声明基线提交的 fork 说明和同名的策略文件。**派生关系必须逐个查，不能按项目名或历史印象判断**；凡是派生的，都不能当独立观测。

**本方向无法做任何时间性论断。** 全部语料都是 `--depth 1` 浅克隆，每个仓库只有一个被切断历史的提交，`git blame` 与历史检索都不可用。**所以本文件任何一处都不能说某个分歧「何时引入」、「存在了多久」或「是不是新近出现的」** —— 这与同项目另外几份以版本历史为分母的提案正好相反，不能互相借用。若要加入时间维度，必须重新全量克隆。 没跑任何 harness、没构造任何 PoC。那些「一个读者放行、另一个拒绝」是读代码读出来的，不是跑出来的；是否在真实部署中被触发，未核实。

**所有「找不到读取点」都只是「这次搜索没找到，召回率未知」。** 这一条适用于本文件每一处阴性陈述。我们没有做到穷尽，也没有办法证明穷尽。**而由此得出的一条口径规则，在第 5、6 节已经执行**：标识符搜索的空结果只产**候选**，不产结果变量；第三个研究问题的结果变量必须是经逐个人工复核确认的那一部分，而自动搜索降级为候选生成器。**任何一次搜索的空结果都不得单独充当缺口论证或结果变量** —— 它证明的是「这次搜索没找到」，不是「这个读取点不存在」。

**第三个研究问题的仪器有一个已知的系统性偏差，方向已经确定，而且两个互不相关的项目各自独立撞上了它。** 「无读取点」全部靠字段名做标识符搜索判定，而真实读取点可以不含那个字面量：一个项目里有一行代码**按前缀动态拼出**配置名，使 33 个「搜不到读者」的字段里 4 个是假阳性（复核后 33 → 11，872 个字段约 1.3%）；另一个项目的读取点经**枚举映射间接引用**，使 22 个企业版旗标一度被误判为无人读。**所以这类比例一律系统性地高估「没人读」，必须逐个人工复核才能定稿** —— 这一条适用于本文件报的每一个字段比例，包括第一层那些尚未复核的。两个项目、两种不同的间接机制、同一个偏差方向，说明这不是某次疏忽而是该仪器的固有性质。

**字段比例的口径还不齐。** 每个仓库的「schema 字段数」是人工界定的，各仓库对「哪些字段算策略字段」的切法不同，所以这些比例目前只能并列，不能直接相加或求平均；附录里那个合计只是描述性的，不是一个可比的率。我们另外写过一个统一的自动化普查脚本，但它的范围判据太宽（会把任意接口成员算进来），本文件**不**采用它的数字作为结论。其中两个仓库的字段普查是抽样而非穷尽，已在附录标注。

**语料本身不是一个干净的「活跃 harness」切片。** 清单里有仓库已归档、有仓库主干停更数月、有仓库已重构到只剩前端而把 agent 移到了另一个仓库、还有一个公开仓库里已经没有源码。这些都在附录里逐条标注，但它意味着「十二个仓库」这个分母不是同质的。

**类型学的覆盖是不均的，跨类型结论因此只能是初步的。** 第一层十二个项目做了完整的逐读取点普查；第二层有四个多用户应用与三个工作流编排平台做到了同口径普查，但通用 framework 与浏览器 agent 只做了定向检查，垂直与语音 agent 两类**完全没做**。所以「这是不是某一类特有的」目前只能给方向，不能给比例。此外第二层的分母带两处口径残余：其中一个项目枚举了 58 条策略源但只读完 24 条的读取点集（表里按 24 计），另一个项目的策略源计数规则会让它在 85 与 65 之间摆动。自行核实后新增的两个 coding agent 已取得源码但未分析。第一层内部也有一块没读完：某个仓库的沙箱启动器一侧（近 1,600 行，加上三个按操作系统分头实现的参数构造器）只列到了策略源一级，没有逐读取点和核心侧比对。

**本轮犯过一次规则一点名的错误，写在这里而不是藏起来。** 我曾用「委派任务的转录文件尺寸长时间不变」判定四个普查未执行 —— 那个仪器产不出「是否执行」这个变量，而其中一份随后送达并带回了本轮第二层最大的一批证据。**凡是「没出信号」，先核对仪器能不能产出目标变量；答不上来只能记「未测」。**

**有一类项目的策略执行代码根本不在它自己的仓库里。** 工作流编排那一类里有一个项目，本轮发现它的策略组件已经被移出主仓库、改由一个单独发布的包提供，仓库里只剩一个十余行的兼容垫片。我们**没有取得那个外部包**，所以对它的行为一律标「未取得，召回率未知」。这既是覆盖缺口，也顺便说明「决定它安不安全的那份东西不在这个仓库里」这件事可以发生在代码一侧，而不只是配置一侧。

**不知道那些无读取点的字段是否曾经有过读取点。** 可能是重构遗留而非设计缺陷；要判断必须查 git 历史，本轮没查。

**不知道维护者意图。** 不发漏洞、不联系维护者，所以也不会知道。

---

## 附录 A：证据索引

**正文每一处结论在这里对应到可核查的原始材料。阅读层级逐条标注。**
**本附录中「未找到」一律指「这次搜索没找到，召回率未知」，不表示确认缺席。**

| 正文位置 | 原始材料 | 层级 |
|---|---|---|
| §2 goose 清单的文档语义 | `documentation/docs/guides/allowlist.md:69-71` *"Allowlist entries use prefix matching. Keep each prefix as specific as possible: 1. **Include expected arguments**"*；示例 `uvx mcp_slack` 见 `:44-52`；适用范围 `:9-10` *"It does not apply to the CLI, recipes, schedules, extensions in `config.yaml`, `--with-extension`, or extensions that are already installed."* | 源码一手 |
| §2 桌面端前缀读法 | goose `ui/desktop/src/components/ExtensionInstallModal.tsx:195-197` `command.startsWith(allowedCmd)`；主体字符串拼接见 `:147-149` `` `${cmd} ${args.join(' ')}`.trim() `` | 本人复核（`sed -n` 逐行比对） |
| §2 Rust 逐词全等读法 | goose `crates/goose/src/config/extension_install.rs:82-83` `shell_words::split(&entry.command).is_ok_and(\|words\| words.iter().eq(std::iter::once(cmd).chain(args)))`；同一环境变量读取点 `:18-23` | 本人复核 |
| §2 CLI 确实在读它（与文档矛盾） | 同上 `:18`；唯一非测试调用方 `crates/goose-cli/src/cli.rs:2331` + `:2394` | 子代理定位，本人复核读取点 |
| §2 引号方向的反例 | goose `extension_install.rs:8-10` `shell_words::join(...)` 生成规范项；其自带测试 `:112-113`/`:129` 断言未加引号的 `"npx -y weather two words"` 对 Rust 侧为错误，而该串正是 TS 侧构造的形式 | 子代理，带逐字片段 |
| §2 smolagents 语义反转 | 本地执行器：`src/smolagents/agents.py:1604-1607` → `LocalPythonExecutor(self.additional_authorized_imports, ...)`，拦截点 `src/smolagents/local_python_executor.py:372-382` `check_import_authorized`。远端执行器：`agents.py:1617-1620` → `remote_executors[...](self.additional_authorized_imports, ...)`，参数名 `additional_imports`，文档字符串 `src/smolagents/remote_executors.py:58`/`:340`/`:556` *"Additional Python packages to install."*，用途 `:137-141` `run_code_raise_errors(f"!pip install {' '.join(additional_imports)}")`。对 `remote_executors.py` 搜 `authoriz\|check_import\|BASE_BUILTIN` 零命中 —— **这次搜索没找到，召回率未知** | 本人一手 |
| §3 「保守近似」自述 | crush `internal/shell/shell.go:437-440` *"so it is a conservative approximation of the authoritative blockHandler check."*；权威读者 `internal/shell/run.go:390` | 本人一手 |
| §3 私有拷贝与「记得同步」 | opencode `packages/plugin-browser/src/wildcard.ts:3-11` *"This is a private copy of `match` in `packages/core/src/util/wildcard.ts` ... Port a change to that file here"* | 本人复核 |
| §3 新拷贝点名批评旧拷贝 | cline `apps/vscode/src/core/storage/remote-config/sdk-control-plane.ts:107-112` *"A transient failure with no usable cache must NOT be reported as \"no config\" — the caller would clear the org's policy and report success. Rethrow so the refresh preserves the last known-good state instead."*；旧拷贝 `apps/vscode/src/core/storage/remote-config/fetch.ts:136-138` `return undefined`，其调用方 `:242-248` `clearRemoteConfig()` | 本人复核 |
| §3 复合命令守卫及其兄弟 | qwen-code `packages/harness/core/src/tools/shell-permissions/shellPermissions.ts:480-487` *"a \"cd:*\" allow rule should not auto-approve \"cd /foo && rm -rf /\""* + `if (blockCompound) return false`；无此守卫的兄弟读者 `packages/core/src/utils/shell-utils.ts:81` | 本人一手 |
| §3 讲究的 fail-closed 读者 | goose `crates/goose-roaming/src/trust.rs:63-66` *"a *malformed* file is a hard error — silently treating corruption as \"no one is allowed\" would strand peers, and treating it as \"keep going\" would be worse. Callers on the authorization path fail closed on this error."* | 子代理，带逐字片段 |
| §4 执行层调查的头号缺口 | Rashidi 2607.05743 §6.4 *"every one of them assumes the policy itself is correctly specified by a trustworthy author and asks only whether that policy is then enforced. None studies what happens when the policy is wrong"*；§10 *"Gap 4 is, in our view, the most consequential of the first four"*；自陈 §9 *"This is a systematization, not a measurement study"* | 全文 |
| §4 「一份策略两个执行点」的原型 | ZTAC 2610.14488 §4.5 *"One policy, two enforcement points"* | 摘要 + 节标题（**未读全文**） |
| §4 fail-open 已被报 | Weng et al. 2610.24545 Finding 7 *"judges the call against an empty policy when the tool has none, and returns ALLOW when the reply is empty, does not parse, or the request fails. Five of the six return paths allow the call"* | 抽读 |
| §4 机制网格 | HarnessSecurity-Bench 2610.07639，40 harness × 10 mechanism = 400 cell | 抽读 |
| §4 仓库内配置普查 | A Deterministic Control Plane 2606.26924，6,145 个仓库内 agent 配置文件，31 个声明权限边界 | 抽读 |
| §4 策略在仓库外已被描述 | Harness Engineering 2609.00006 §12.3/§14.3，Codex 的 MDM / host-wide system / enterprise cloud 三层 | 抽读 |
| §4 ⛔ 禁用项：规则无 provenance | CSA Labs *"When 'Yes' Rewrites the Rules: Coding-Agent Authorization Drift"*，2026-11-26，逐字 *"the most consequential long-term finding"* —— **不得当作本研究的发现** | 二手（综述） |
| §4 16 个 agent 的策略存储位置（本轮新读） | CSA Labs *"Approved Once, Leaked Forever: Secrets in Claude Code Settings Files"*，2026-11-08，转述 Apiiro 2026-11-06 博文。逐字：*"reviewed the documentation of 16 coding agents"*、Claude Code *"was the only one confirmed to save the full approved command in a project file by default"*。该综述自陈 *"come from a single study by Apiiro, a commercial application-security vendor"* 且 *"CSA has not independently replicated the search"*。**不含**每个 agent 的存储位置对照表，**不讨论**策略缺席/不可达，**不讨论**同一文件是否被多条路径读取（逐条向原文核对过）。Apiiro 原博文本轮抓取只拿到导航骨架，**正文未取得，标二手** | 综述全文；原始研究二手 |
| 附录 C codex：两套 force 旗标语法互不相容 | codex `shell-command/src/command_safety/is_dangerous_command.rs:205-214`（POSIX：`flags.contains('f')`，因此拒 `-Force`）对 `shell-command/src/command_safety/windows_dangerous_commands.rs:343-351`（Windows：`eq_ignore_ascii_case("-force")`，因此拒 `-f`）。两者对 `powershell -Command "rm test -f"` 均不命中 | 本人复核 |
| 附录 C codex：关掉旧稿的「未核实」 | 缓存失效 `cloud-config/src/service.rs:264-267` → 后端 5 次重试耗尽 `:346-362` → `Err` 存入快照 `:148-152` → 三个消费点一致传播：`config/src/loader/mod.rs:256`、`config/src/loader/managed_requirements.rs:57` 与 `:105-108`，均为 `snapshot.bundle.map_err(io::Error::other)?` | 本人复核 |
| 附录 C codex：同仓库内方向相反 | `app-server/src/config_manager.rs:665-666` `loader_overrides.ignore_managed_requirements \|= self.refresh_local_network_policy().await.is_err();` → 受管层整体被跳过（`loader/mod.rs:252`）；而网络策略那一支 fail closed（`app-server/src/application_network.rs:148-159`） | 本人复核 |
| 附录 C gemini-cli：两个锚点不一致使整类规则失效 | `packages/core/src/policy/utils.ts:162` 用 `\\x00`（匹配真 NUL），`:191` 用 `\\\\0`（运行期是 `\0` 两字符，正则要求字面反斜杠加 `0`）；而主体串由 `packages/core/src/policy/stable-stringify.ts:136-141` 写入真 NUL，并在注释里说明会把用户数据里的 NUL 转义成 `\u0000` | 本人复核 |
| 附录 C gemini-cli：有读取点但 schema 无声明 | 读取点 `packages/core/src/policy/config.ts:633-636` `settings.mcp?.autoAllowInHeadless`，放行规则 `:648-658`；类型声明在 `packages/core/src/policy/types.ts:357`。对 `packages/cli/src/config/settingsSchema.ts` 搜该键 **0 命中** —— 这次搜索没找到，召回率未知 | 本人复核（计数为 0） |
| 附录 C browser-use：维护者在构造期拒绝第二个读者 | 唯一匹配类 `browser_use/domains.py:198` `class DomainRules`；`browser_use/agent/service.py:442-445` *"Agent(web_search=True) cannot be combined with allowed_domains: search would reach sites the browser may not open"*；`browser_use/mcp/cli_mcp.py:85-87` *"this server's allowed_domains / prohibited_domains hold only on its own Chromium, and a cloud browser would open any site"*；按动作设域名的旧选项已移除 `browser_use/tools.py:184-187` | 本人一手 |
| 附录 C LibreChat：一个字段，五个语义不同的读者，两个判决相反 | `packages/api/src/app/permissions.ts:87-96` 注释逐字 *"`schedules` is dual-purpose. The BOOLEAN form is the RUNTIME kill switch read by getLimits, NOT a permission config: treating it as explicit would write SCHEDULES.USE into the role docs…"*，随后 `if (typeof schedules !== 'object' \|\| schedules == null) return false;` → 不算显式 → 角色保持默认 `USE: true` → **放行**；而 `packages/data-schemas/src/app/resolution.ts:3165-3175` 的 `isRuntimeDisabled` 对 `value === false` 返回 true → **运行期拒绝** | 本人复核（注释与分支逐字命中） |
| §6 方法 / 附录 C LibreChat：一个可选参数决定「坏配置拒绝启动」还是「静默回落」 | `packages/api/src/app/loader.ts:234` 的 `loadCustomConfig` 四个调用点：`api/server/index.js:309` 与 `api/server/experimental.js:530` 传 `{ storageSelection: true }`、`packages/api/src/app/postgres.ts:56` 传 `{ mode: 'reload', storageSelection: true }`、`api/server/services/Config/app.js:46` 只传 `{ mode }` 并接 `?? {}`。短路在 `loader.ts:248-258`，只豁免 `cause.code === 'ENOENT' && !process.env.CONFIG_PATH`，其余一律 `throw new ConfigReloadError(...)`。于是**文件缺失 → 放行（回落默认值）而格式错误 → 退出**，方向相反；项目自己的测试标题逐字 *"permits an absent default file, but never malformed YAML or an explicit missing source"*（`packages/api/src/app/persistence.spec.ts:173`）。⚠️ 子代理最初报的是「缺失 ≡ 格式错」，**该结论已由它自己撤回并更正**；更正后的版本经我逐字复核 | 本人复核（四个调用点与短路逐字命中） |
| 附录 C LibreChat：模型白名单中间件是死代码 | `api/server/routes/agents/chat.js:21` 该中间件被注释掉（`// validateModel,`）；全仓库非测试命中只有其自身定义 `api/server/middleware/validateModel.js:18`/`:68`、再导出 `api/server/middleware/index.js:33`/`:55`、以及一处文档注释 `packages/api/src/agents/validation.ts:422`。**这次搜索没找到任何把它挂上路由的地方，召回率未知** | 本人复核（注释行与全部命中逐字核对） |
| 附录 C LibreChat：共享函数、分歧调用点 | `db.getUserPrincipals` 被三处分别传 `role: rawShare.tenantId === user.tenantId ? user.role : null`（`packages/api/src/shared-links/access.ts:137`）、**省略** `role`（`packages/api/src/shared-links/service.ts:245-250`）、`role: req.user.role`（`api/server/middleware/accessResources/canAccessResource.js:119-125`）；而 `packages/data-schemas/src/methods/userGroup.ts:838-840` `if (userRole === undefined) { userRole = user?.role; }` 使 `null` 与 `undefined` 语义不同 | 子代理报告（逐字片段） |
| 附录 C anything-llm：自称「the one registry」，而分歧落在它管不到的第四方 | `server/utils/permissions/index.js:5-13` 逐字 *"This file is the one registry. A route or a piece of UI that is not for every user asks for one of the permissions below (or is admin only) and never compares role names itself."*；`:35-38` 说明三方一致性由测试强制。其唯一分歧在界面开关一侧（`localModels.manage` 守服务端 5 条路由，而唯一 UI 入口由另一个权限守卫） | 本人复核（registry 自述逐字命中） |
| 附录 C anything-llm：总开关在不可达时 fail open | `server/models/systemSettings.js:770-778` `isMultiUserMode` 的 `catch (error) { console.error(...); return false; }` → 读失败即「单用户模式」→ 非 strict 路由全部直通。同一个「数据库不可达」事件下，`User.get`、`Role.permissionsByName`、`Workspace.whereWithUser` 三个读者**都 deny**，只有总开关 allow | 本人复核 |
| 附录 C dify：一个开关两条不等价的臂（754 个入口点普查） | 旧角色臂 `api/controllers/console/flask_admission.py:149` `if allowed_roles is not None and not dify_config.RBAC_ENABLED and account.role not in allowed_roles:`；RBAC 臂 `api/controllers/common/rbac/checks.py:43` `if not dify_config.RBAC_ENABLED: return`；OpenAPI 侧 `api/controllers/openapi/auth/requirements.py:444`。754 个装饰点：两臂 191 / 仅 RBAC 臂 159 / 仅角色臂 32 / 两臂皆无 372。维护者注释 `api/controllers/console/workflow_run_archive.py:144` 逐字 *"shortcut: allowed_roles only applies with RBAC disabled; add RBAC checks here when enabling it."* | 子代理报告（含抽样复核 3/3） |
| 附录 C dify：缺席拒绝 / 不可达放行 | `api/libs/workspace_permission.py:35-44` —— `if not permission.allow_member_invite: raise Forbidden(...)`，而 `except Exception:` 只记日志后继续；字段默认值 `api/services/enterprise/enterprise_service.py:52-56` `default=False`。属主转移同形于 `:69-78` | 本人复核（两段逐字命中） |
| 附录 C dify：缺席取私有 / 读失败取公开 | `api/services/enterprise/enterprise_service.py:336-343` `except Exception: ... access_mode = "public"`，注释逐字 *"Preserve the existing copy behavior, including read failures for old apps without settings."*；同一字段的缺席默认值 `:40-44` 为 `WebAppAccessMode.PRIVATE.value` | 本人复核 |
| 附录 C dify：共用函数、调用点实参不同，**且其中三处违反本仓库自己写下的契约** | 同一个凭据可见性过滤函数 `api/repositories/credentials/query_repository.py:31`，六个接受可空主体的方法对「主体缺席」有三种行为：`:138`、`:192` 两处**手写**另一套 `or_(visibility == ALL_TEAM, user_id.is_(None))`；`:306`、`:365`、`:426` 三处是 `if actor_id is not None:`，即**缺席时完全不过滤**；`:329` 把空值**透传**进共用函数，渲染成 `IS NULL`。而成文契约 `api/services/credentials/query.py:72-79` 逐字写着 *"An absent actor is reserved for trusted internal callers… Metadata discovery is narrower: without an actor it sees only team-shared credentials, never personal or partially shared credentials."* —— 这段话只对得上那两处手写的，**三处「什么都不加」与它直接相反**。另一例 `api/controllers/common/rbac/checks.py:54-69` 的 `for ... if allowed: return ... raise Forbidden()` 是**首个通过即放行**（OR），传更多检查反而更宽松 | 本人复核（六个方法的分支与契约逐字命中） |
| 附录 C dify：**阴性不等于没有分歧** —— 分歧可以落在调用方的收尾 | 代码执行器的共用函数 `api/core/helper/code_executor/code_executor.py:69` 三个形参全是载荷、无策略开关，按严口径**是阴性**；但 `:132` 的 `CodeExecutionResponse.model_validate(response_data)` 抛的是 pydantic 校验异常而非该模块自己的执行异常，于是同一个「沙箱回了 200 但 body 形状不合法」的输入，四个调用点四种结局 —— 其中 `api/core/workflow/node_factory.py:328` 的 `return isinstance(error, CodeExecutionError)` 对该异常为假，**该失败因此逃出了代码节点的失败与重试策略** | 本人复核（两行逐字命中） |
| §7 三份跨类型正面证据之一：crush 的极性反转 + 明确 fail-closed | crush `internal/shell/gitconfig.go`（单提交 `e594ced59`，2026-11-30）：三个键经环境变量强制，注释逐字 *"gitHardeningConfig is forced through the environment, which outranks every config file and reaches submodules"*；随后维护 `inertGitKeys` **允许名单**（14 个 section / 41 个具名键 / 4 个 section 整节放行），`inertGitKey()` 对不在表内的一切返回 false → 转为询问用户；对 4 个会改变 git 寻找仓库位置的环境变量明确 fail-closed，注释逐字 *"rather than model them, the check fails closed when any is set"* | 转引自 `D7-v2-paper-shaped.md`（该文件标为源码一手），**本人未独立复核** |
| §7 三份正面证据之二：browser-use 在构造期拒绝第二个读者 | 见本附录前面那条 browser-use 行（`agent/service.py:442-445` 与 `mcp/cli_mcp.py:85-87`） | 本人一手 |
| §7 三份正面证据之三 / 附录 C n8n：维护者自建的「单一真相来源」基座，逐字 | `packages/cli/src/public-api/public-api-route-resolver.ts:180-184` 文档字符串逐字 *"Single source of truth for any/all semantics, shared by `PublicApiControllerRegistry` (enforcement) and `discover.service` (visibility) **so the two can't disagree about who may call a route**."* —— 它共用的正是本研究「列举 vs 调用」那条轴的两端；该项目 8 处分歧几乎全在此基座之外 | 本人复核（逐字命中） |
| 附录 C Flowise：安全警告点名的那个变量名，没有读取点 | `docker/.env.example:217-218` 文档化的是 `PUPPETEER_EXECUTABLE_FILE_PATH` / `PLAYWRIGHT_EXECUTABLE_FILE_PATH`（`docker/worker/.env.example:216-217` 同），而代码读的是 `packages/components/nodes/documentloaders/Puppeteer/Puppeteer.ts:187` 的 `process.env.PUPPETEER_EXECUTABLE_PATH` 与 `.../Playwright/Playwright.ts:196` 的 `PLAYWRIGHT_EXECUTABLE_PATH`。**同一对名字既是「声明了无人读」又是「被读但未声明」**，而这正是该仓库自己的安全警告所点名的字段 | 本人复核（四处逐字命中） |
| 附录 C Flowise / Langflow：两条 (C) 类最值得写的 | Flowise 的 `E2B_APIKEY` **决定代码沙箱的模块白名单是否被执行**，却不在任何声明源里；Langflow 的 `AUTHZ_SUPERUSER_BYPASS` 广告了一个 superuser 绕过开关，仓内只有测试碰它、执行委派给**本轮未取得**的外部包 | 子代理报告，**本人未复核** |
| 附录 C 许可证服务器不可达：**同一类里三种相反姿态** | **n8n：降级到免费档。** `packages/cli/src/license.ts` 的初始化 catch 只记日志，`isLicensed` 一律返回 false；于是**同一事件同时往两个方向走** —— 授权型能力被撤销（`packages/cli/src/controller.registry.ts:292-301` 返回 403），而**限制型策略同时停止执行**，`packages/cli/src/modules/type-availability-policies/node-type-policy.check.ts:126-129` 注释逐字 *"An expired license stops enforcing, matching the `@Licensed` routes that author the policy: a customer who cannot edit the policy must not keep being blocked by it."* 另有时序不一致：未授权启动则模块根本不 `init()`，**既不执行策略也无法编写策略**。**Flowise：fail closed**（保留企业档位、只清许可证有效标志 → 全站 401，RBAC 不被丢弃）。**Langflow：没有许可证服务器**（授权委派给未取得的外部包） | n8n 两段本人复核（逐字命中）；另两个子代理报告，本人未复核 |
| 附录 C Flowise：共用函数 + 调用点参数名不一致，而注释声称相反 | 共用的限流器 `packages/server/src/utils/rateLimit.ts:134` 读 `req.params.id`，而 MCP 路由把参数命名为 `packages/server/src/routes/mcp-endpoint/index.ts:36` 的 `'/:chatflowId'` → **该路由的限流永不命中**；而 `packages/server/src/controllers/mcp-endpoint/index.ts:34-36` 的注释逐字声称 *"Rate limiter middleware for MCP endpoint — reuses per-chatflow rate limiters."* | 本人复核（三处逐字命中） |
| 附录 C Langflow：允许名单取并集，**设成空值比默认更宽** | `src/lfx/src/lfx/services/settings/groups/variables.py:62` `result = list(set(VARIABLES_TO_GET_FROM_ENVIRONMENT + value))` —— 是**并集**、永不取交集，所以运营者写一条「只允许这一个」的清单并不会收窄内建清单；写成空字符串得到 `[""]`，并集后再 `extend(AGENTIC_VARIABLES)`（`:64-65`），**结果比默认更多**。这是「空清单语义反转」里最极端的一种：不是「空=全部」，而是「空=比默认更多」 | 本人复核（逐字命中） |
| 附录 C Flowise：schema 与界面都有、却什么都不门控的 per-flow 开关 | `packages/server/src/database/entities/ChatFlow.ts:23-24` 声明 `deployed?: boolean`，界面两处写入（`packages/ui/src/views/canvas/index.jsx:233`、`packages/ui/src/views/agentflowsv2/Canvas.jsx:242`），但**这次搜索没找到任何授权或执行代码读它，召回率未知** | 子代理报告（含其查询），本人未复核 |
| 附录 C Langflow 阴性口径 | 其 8 个共享判定函数中 `is_host_allowed` 按新口径应剔除 —— 同一函数同时服务 SSRF 的「例外表（空=无例外）」与知识库的「排他表（空=全拒）」，`src/lfx/src/lfx/base/knowledge_bases/backends/destination_policy.py:74-78` 注释逐字 *"Empty means *nothing* tenant-supplied is approved — this is an exclusive list, so an empty one denies rather than allows."* **极性相反**。其余 7 个未逐调用点核参数，故整列标「待定」 | 子代理报告，本人未复核 |
| 附录 A·注 子代理行号的可信度判据（本轮摸索出来的） | 同一个子代理自陈：**凡用 `grep -n` 取得的行号可信；凡在 `sed -n 'A,Bp'` 的输出窗口里用算术数出来的会偏 4 行以上**；另有一类 1 行偏移来自引用了 `@classmethod` 装饰器那一行而非 `def` 行。本文件凡标「本人复核」的行号都是我重新定位过的 | 方法学 |
| 附录 C dify：租户隔离谓词可被空值静默去掉 | `api/repositories/app_definition_query_repository.py:230-231` `if tenant_id is not None: statement = statement.where(App.tenant_id == tenant_id)`，而 `api/models/model.py:2235` `tenant_id: Mapped[str \| None] = mapped_column(StringUUID, nullable=True, default=None)` | 本人复核（两处逐字命中） |
| 附录 C dify：产品级策略字段无准入读取点（比 env var 更适合 (C) 节） | 个人访问令牌的 dataset 资源选择被持久化、写时校验、界面展示，但唯一的准入判定 `api/services/personal_access_token_service.py:419` 只读 `resource_type == "app"`；路由声明的策略档次分布为 `WORKSPACE_OPERATIONS` 107 / `RESOURCE_CALLS` 15 / 其余 8，**只有 16/130 ≈ 12% 的路由所声明的档次会去读资源作用域**，而全部 dataset 与 KnowledgeFS 路由声明的都是不读的那档 | 子代理报告（含其自跑的计数命令），**本人未复核** |
| 附录 C dify：字段普查的仪器偏差 | 872 个声明字段 / 33 个名字搜不到读者 / **复核后 11 个确认无读者**；4 个假阳性源自 `api/libs/helper.py:484` 的动态拼名（其回退 `:485-486` 为 fail-closed）。报告自陈：三个 token 作用域类策略源因其自己委派的子任务未返回而**未计入分母** | 子代理报告，方法已写明 |
| 附录 C open-webui：两个同名函数 admin 语义相反 | 两处定义 `backend/open_webui/utils/models.py:519` 与 `backend/open_webui/utils/access_control/__init__.py:371`；前者无 admin 豁免（唯一角色引用是未注册路由模型 `:526-528`），后者 `:394-396` *"Enforce for every non-admin role (including pending); never fail open."* + `if user.role != 'admin':`。import 分流：`backend/open_webui/main.py:278-283` 取 `utils.models`（无豁免），`backend/open_webui/routers/openai.py:43` 与 `routers/ollama.py:36` 取 `utils.access_control`（有豁免）。**需 admin 凭据，非提权** | 子代理报告 + 本人复核（定义数、两处 import、无豁免分支均命中） |
| 附录 C open-webui：「策略为空」三种意思 | `backend/open_webui/models/access_grants.py:85-110` 文档字符串 *"None → public read (user:\* read) — except files which are private"*；`backend/open_webui/utils/access_control/__init__.py:118-124` 文档字符串 *"None or [] → private (owner-only, deny all)"*；启动时迁移 `utils/access_control/__init__.py:184-215` 把显式空值写成空授权列表（私有）。报告自陈「公开」那条**找不到调用方**、前端同意它的读者亦为死代码，均标召回未知 | 子代理报告（逐字片段），本人未逐条复核 |
| 附录 C open-webui：仅前端执行的权限叶子有了分母 | 72 个权限叶子 / **13 个后端无读取点（18.1%）**；225 个配置符号 / 3 个无读者（+1 仅 import）；111 个点分键 / 1 个；2 个「被读但未声明」 | 子代理报告，方法已在其报告中写明 |
| 附录 C open-webui：四个读者、两处分歧（我一手复核，与报告 D2 互证） | 调用时闸 `backend/open_webui/utils/access_control/__init__.py:371` `check_model_access`，注释 `:395` 逐字 *"Enforce for every non-admin role (including pending); never fail open."*，`:396` `if user.role != 'admin':`，基础模型链 `:420`。三个列举过滤器：`backend/open_webui/utils/models.py:566-570`（整体被 `user.role == 'user' or (user.role == 'admin' and not BYPASS_ADMIN_ACCESS_CONTROL)` 包住）、`backend/open_webui/routers/openai.py:727`、`backend/open_webui/routers/ollama.py:457`（后两者无角色门、也无基础模型链检查）。`has_base_model_access` 的调用点只有 `utils/models.py:563` 与 `utils/access_control/__init__.py:420` | 本人一手 |
| 附录 C Skyvern：两个读者共用一道开关 + 出厂黑名单默认不生效 | 两个读取函数 `skyvern/utils/url_validators.py:277` `classify_host` 与 `:333` `resolve_fetch_host_ips`，都先调 `:247` `_is_allowed_host`；该助手 `:248-250` 注释逐字 *"Kill switch: every host-blocking check, including the DNS-pinning path in resolve_fetch_host_ips, starts here."*，且 `if not settings.ENABLE_URL_VALIDATION and not ignore_kill_switch: return True`。出厂值 `skyvern/config.py:448` `BLOCKED_HOSTS: list[str] = ["localhost"]` 对 `:452` `ENABLE_URL_VALIDATION: bool = False`。提示字符串 `url_validators.py:26` *"Self-hosted deployments can add the host to ALLOWED_HOSTS or set ENABLE_URL_VALIDATION=false."*；有意豁免的注释 `:337` *"Checked before ALLOWED_HOSTS and the ENABLE_URL_VALIDATION kill switch, which do not govern it."* | 本人一手 |
| 附录 C litellm（对照层，不进 agent 分母） | 判决函数 `litellm/proxy/auth/auth_checks.py:5177`/`:5716`/`:6222`，对这三个名字在 `litellm/` 下排除 `/proxy/` 搜索 **0 命中** —— 这次搜索没找到，召回率未知；两个 access-group 来源 `litellm/router_api.py:574` 与 `litellm/repositories/access_group_repository.py:12`（`:19-28` 带 `use_writer` 读写分离） | 本人一手 |
| §6 六条轴与分母 | 见附录 B、C | — |
| §8 自动化普查被弃用 | 脚本 `/tmp/d3v2/scripts/field_census.py`；其范围判据把路径含 `settings`/`policy` 等词的全部接口成员计入，某仓库算出 744 个「schema 文件」/3,367 个字段，噪声过大，**不采用** | 本人一手 |

## 附录 B：语料与其不同质之处

`git clone --depth 1`，2026-12-11，全部只读。

| 层 | 仓库 | HEAD | 最后提交 | 语言 | 备注 |
|---|---|---|---|---|---|
| 1 | QwenLM/qwen-code | `62806bde` | 2026-12-11 | TS | |
| 1 | google-gemini/gemini-cli | `3b93d2a` | 2026-12-10 | TS | |
| 1 | OpenHands/OpenHands | `b3627e0` | 2026-12-11 | **TS** | ⚠ **已重构为前端/Electron 应用，仅 18 个 `.py`**；Python agent 已移出 |
| 2 | open-webui/open-webui | `f8e9e6c` | 2026-12-08 | Python·Svelte | ⚠ **此 HEAD 与文献描述的 open-webui 差异很大**：`PersistentConfig` 已不存在（`grep -c 'PersistentConfig('` → 0），配置改为一个 480 键的扁平点分字典；`access_control` JSON 列已被规范化的授权表取代并新增两类主体；`utils/access_control` 是**包**而非单文件。**跨仓库比较必须按此调整** |
| 1 | OpenHands/software-agent-sdk | `943ad37` | 2026-12-10 | Python | 因上一行而**本轮自行补充**，是 OpenHands 的策略层所在 |
| 1 | sst/opencode | `a5a7be1a` | 2026-12-10 | TS + Rust | |
| 1 | block/goose | `bcf2177` | 2026-12-10 | Rust + TS | |
| 1 | Kilo-Org/kilocode | `b6b344e` | 2026-12-10 | TS | opencode 的派生 —— **与 opencode 不独立** |
| 1 | openai/codex | `252cb62` | 2026-12-11 | Rust | |
| 1 | cline/cline | `271201e` | 2026-12-09 | TS | |
| 1 | charmbracelet/crush | `e833ada` | 2026-12-10 | **Go** | |
| 1 | Aider-AI/aider | `5dc9490` | **2026-05-22** | Python | ⚠ 主干停更半年 |
| 1 | RooCodeInc/Roo-Code | `b867ec9` | **2026-05-15** | TS | ⚠ **GitHub 上已 archived** |
| 1 | continuedev/continue | `5522c6f` | **2026-07-21** | TS | ⚠ `main` 停更；仓库 `pushed_at` 较新是 dependabot 分支所致 |
| 2 | zed-industries/zed | `1e20d4d` | 2026-12-11 | Rust | 已取得源码，**本轮未分析** |
| 2 | plandex-ai/plandex | `e2d7720` | 2025-10-03 | Go | 已取得源码，**本轮未分析** |
| 3 | smolagents / agno / openai-agents-python / pydantic-ai | 见下 | 2026-12 | Python | 定向检查 |
| 3 | crewai, langroid, praisonai, langchain, llama_index, autogen, haystack, semantic-kernel | — | 2026-11~12 | Python / C# | 仅做策略面扫描，未做同口径普查 |
| 3 | letta-ai/letta | `8816d3a` | 2026-10-18 | — | ⚠ **该公开仓库此 HEAD 下无源码**（仅 docs/policy markdown，`.py` 计数 0）→ 排除 |

### B·1 类型学与 agent loop 闸门（按 ROADMAP §1·8）

⚠️ **与协调者消息的口径差异，必须记下来**：协调者的消息描述了一个「九类」类型学，其中把 Ollama / vLLM 列为「T2 LLM 网关」、把 MCP 生态列为一类、并把 litellm / Portkey 当作类型之一。**ROADMAP §1·8 的成文规定与此不同**，且是针对这三点专门写的：模型服务侧（Ollama / vLLM）「**整个移出类型学**」；适配层（litellm / Portkey）「**不是 agent 系统**……**不进 agent 系统的任何分母**」；工具提供侧（MCP server）「**移出**」。§1·8 共 **六**类加两个非 agent 对照类，不是九类。**本文件按成文的 §1·8 执行**，并在此标明分歧，而不是悄悄采用消息里的编号。

每个进入第二层的项目都先过 agent loop 闸门（模型输出驱动工具调用、结果回喂、再循环）。闸门证据：

| §1·8 类型 | 项目 | agent loop 证据（本人一手） | 判定 |
|---|---|---|---|
| T1 coding agent | 12 个（见上表） | 已知 | ✓ 深度语料 |
| T2 通用 framework | smolagents / agno / openai-agents-python / pydantic-ai / langchain 等 | 已知 | ✓（本轮只做定向检查） |
| **T4 带 agent loop 的应用** | dify | `api/core/agent/fc_agent_runner.py:162` `while function_call_state and iteration_step <= max_iteration_steps` | **✓ 入选** |
| T4 | open-webui | 工具调用迭代上界 `max_tool_call_iterations`，绑定于 `backend/open_webui/utils/middleware.py:6257`；常量定义 `backend/open_webui/env.py:1115-1124` | **✓ 入选** |
| T4 | LibreChat | `packages/api/src/agents`、`api/server/controllers/agents` | **✓ 入选**（org 已从 `danny-avila` 改名为 `LibreChat-AI`） |
| T4 | anything-llm | `server/utils/agents/aibitat/index.js:974` `handleExecution(...)`、`:1056-1057` `completionStream.functionCall` | **✓ 入选** |
| T4 | n8n | `packages/@n8n/nodes-langchain/nodes/agents/Agent/agents/ToolsAgent` | **✓ 入选** |
| T4 | Flowise | `packages/components/nodes/agents/{ToolAgent,ReActAgentChat,XMLAgent,…}` | **✓ 入选**，但 **GitHub 上已 archived**，末次提交 2026-08-13 |
| T4 | Langflow | `src/lfx/src/lfx/components/models_and_agents/agent.py` + `agent_helpers/{single_tool_call,tool_call_id}_middleware.py` | **✓ 入选** |
| **T3 浏览器·computer-use** | browser-use | `browser_use/agent/service.py:186` *"agent.run(max_steps=...) runs the loop."* | **✓ 入选** |
| ~~T3~~ | ~~open-interpreter~~ | — | ⚠ **排除，且这是一条重要更正**：仓库已改名为 `openinterpreter/openinterpreter`，语言由 Python 变为 Rust，原因是**它现在是 openai/codex 的一个 fork** —— 仓库内有 `codex-rs/` 整棵树与一份 `FORK_DELTA.md`，逐字写明 *"Official Codex base: `90b9cdaa1fb2c4dc87af6f3924aebf7eed024c1d`"*，且 `codex-rs/core/src/exec_policy.rs`、`codex-rs/execpolicy-rules/src/rule.rs`、`codex-rs/shell-command/src/command_safety/is_dangerous_command.rs` 三个策略文件在两个仓库里都存在。**它既不是浏览器/computer-use agent，也不是对 codex 的独立观测**，计入会重复计数 |
| T3 | Skyvern | `skyvern/forge/agent.py` 的 step 执行 + `max_steps_override`（`skyvern/forge/sdk/core/skyvern_context.py:769`） | **✓ 入选** |
| T3 | Stagehand | 核心库是浏览器自动化原语（act/extract/observe）；`maxSteps`/agent 循环的命中**只在** `packages/evals/`（评测框架）与 `packages/integrations/mastra/`（第三方集成适配）里 —— 这次搜索没有在核心库里找到 agent loop，召回率未知 | ⚠ **按 §1·8 的闸门不计入 agent 系统分母**（循环由调用方提供）；其扩展里的一条机制观察单独记录，见 C·2 末 |
| T5 / T6 | 垂直 agent / 语音·实时 agent | — | **本轮未做** |
| **非 agent 对照层** | litellm | **无 agent loop**，是被委托的适配中间件 | **单列，不进任何 agent 分母** |
| 非 agent 对照层 | Portkey gateway | 仓库已核实存在（`Portkey-AI/gateway`） | 未分析 |
| **移出类型学** | Ollama / vLLM / MCP server | §1·8 明文移出 | 不作为研究对象 |

**第二层核实结果（查了 5 个、确认 2 个、否掉 3 个）**：`zed-industries/zed` 与 `plandex-ai/plandex` 有公开源码，已加入；`sourcegraph/amp` 在 GitHub API 上 404（只搜到第三方封装），**未找到公开源码仓库**；`Factory-AI/factory` 仅含 `.factory`/`.github`/README/`docs`，无源码；`github/copilot-cli` 仅含 README/changelog/`install.sh`/`container`，是分发与 issue 仓库，无源码。三者均按「未找到源码」否掉，不按「不存在」记。

## 附录 C：分母（**三层分开，不得合并**）

每个仓库的口径是：**策略源数 / 其中有 ≥2 个判决读取点的 / 在具体输入上建立起判决不同的处数 / 已证明共用同一匹配函数的（阴性）**。

### C·1 第一层 —— coding agent（深度语料，主结果）

| 仓库 | 语言 | 策略源 | ≥2 读取点 | 建立的分歧 | 共用匹配器（阴性） | schema 字段 / 未找到读取点 |
|---|---|---|---|---|---|---|
| goose | Rust+TS | 28 | 18 | **15** | 7 | 31 / 5（16%） |
| opencode | TS+Rust | 30 | 14 | **6**（+2 推断） | 7 | 45 / 5（11%；含生产未读 7/45） |
| kilocode | TS | 27 | 20 | **18** | 6 | 117 / 6（+2 传递未读 = 6.8%） |
| cline | TS | 22 | 15 | **14** | 7 | 62 / 11（17.7%；含死读与仅界面则 20/62） |
| gemini-cli | TS | 31（逐读取点展开 24） | 11 | **9** | 4 | 19 / **0** |
| codex | Rust | 20 | 5 | **6** | 2 | 57 / 1（抽样，非穷尽） |
| qwen-code | TS | 1（shell 权限规则）+ 多表 | 4 个匹配器 | **3** | 1（两读者共用 glob 编译器） | 未做 |
| crush | Go | 3 | 1 | **3** | — | 4 / 0（schema 自带语义注释） |
| continue | TS | 1（命令闸）+ YAML 规则 | 3 | **1** | — | 未做 |
| roo-code | TS | 1 | 1 个判决函数 | **0** | 1 | 未做 |
| aider | Python | **0 条规则式策略源** | — | **0** | — | 不适用 |
| openhands-sdk | Python | 风险→确认 | 2 个确认函数 | **1**（+1 无调用方） | — | 未做 |

**第一层小计：十二个项目共 **76** 处分歧。** 其中六个做了完整逐读取点普查的项目（goose、opencode、kilocode、cline、codex、gemini-cli）合计 **158 条策略源 / 83 条有 ≥2 个读取点 / 22 条共用匹配器阴性** —— 这是目前最硬的分母。

### C·2 第二层 —— 其它有 agent loop 的类型（广度语料，回答「是否某一类特有」）

| 类型 | 项目 | 语言 | 策略源 | ≥2 读取点 | 建立的分歧 | 阴性 |
|---|---|---|---|---|---|---|
| T2 通用 framework | smolagents | Python | 1 | 2 个执行器 | **1** | — |
| T2 | agno | Python | 2 | 2 条注册路径 | **1** | — |
| T2 | openai-agents-python | Python | 1（MCP 过滤） | 列举 vs 调用 | **1**（召回未知） | — |
| T2 | pydantic-ai | Python | 1（集中在一个模块） | 1 | **0** | 1 |
| **T3 浏览器 agent** | browser-use | Python | 1（域名允许/禁止清单） | 1 个匹配类，多处调用 | **0** | **1 + 两处主动拒绝组合** |
| T3 | Skyvern | Python | 1（主机黑/白名单） | 2 个读取函数 | **0** | **1**（两者共用同一道开关） |
| **T4 多用户应用** | **open-webui** | Python | **41** | **33** | **14** | **9** |
| **T4 多用户应用** | **dify** | Python | **36** | **34** | **26 可达**（识别 34） | **13** |
| T4 多用户应用 | **LibreChat** | TS | **58** | **46** | **23**（2 条推断） | **13**（旧口径） |
| T4 多用户应用 | **anything-llm** | JS | **85**（计数规则见下） | **74** | **33** | **17** |
| **T4 工作流编排** | **n8n** | TS | **18** | **15** | **8** | **4**（新口径；+3 重复但一致） |
| T4 工作流编排 | **Langflow** | Python | **24**（枚举 58） | **20** | **7** | **7**（待定；见下） |
| T4 工作流编排 | **Flowise** | TS | **48** | **21** | **9** | **5**（+4 重复但一致） |
| T5 / T6 | 垂直 agent / 语音·实时 agent | — | **本轮完全未做** | — | — | — |

**第二层小计：13 个项目 / 317 条策略源 / 121 处分歧 / 71 条阴性**（另有 7 条「重复实现但追踪后未找到分歧」单列，不计入阴性）。 ⚠️ **三处口径问题，偏差方向都已知**：(i) 只有 dify 做了**可达性过滤**（识别 34 处，只把「仓库内存在能产生该状态的写入路径」的 26 处计为可达），**其余项目没做这一步，所以它们偏高、dify 偏保守**，这个过滤应成为定稿前的统一步骤，而且它的判据（对每个涉事列查一次「有没有写该值的代码点」）是可机械复核的，补做成本不高；(ii) 策略源的计数规则是「每条命名权限计一个策略源」，两个多用户应用都按此办（一个 21 条、一个 19 条命名权限），**若改成「权限登记表整体计一条」，其中一个的策略源会从 85 降到 65** —— 规则必须在论文里写明，否则这个分母不可解释；(iii) 阴性里只有三个项目按新口径（含调用点参数一致）复核过，其余是旧口径、**偏多**；而按新口径复核的那三个各自都掉了数（n8n 由 6 降到 4，其中一条还转成了新分歧），**这个方向是单向的**。
垂直与语音两类完全未做，所以**第二层仍不足以支撑跨类型的比例**，只能说「在已查的两个通用 framework、四个多用户应用、三个工作流编排平台里都出现，在已查的两个浏览器 agent 里都没出现」。

**工作流编排这三个项目给出了本研究最接近结论的一个格局，而且它比「正面」更有意思 —— 它把那条边界精确地画出来了。** 其中一个项目把策略判定抽成了共享纯函数加单一执行基座，并在代码里写明：一个判定「某组已授予的 API-key 作用域是否满足某条路由要求」的函数，文档字符串逐字称自己是 any/all 语义的**单一真相来源**，由执行侧与可见性侧共用，「**so the two can't disagree about who may call a route**」—— 它共用的正是「列举 vs 调用」这条轴的两端，而这一条在严口径下确实成立。

**但同一个集中式权限包里，另一个共享函数翻车了，而翻车的位置恰好说明了问题。** 那个函数统一了「怎么比较作用域」这个算法，却把「**按任一满足还是按全部满足**」做成了一个**可选参数**，默认取「任一满足」。后端每次都显式传「全部满足」，前端则把路由声明里的选项原样透传 —— 而前端六个多作用域路由守卫里**只有一个传了**。于是一个只持「创建用户」而不持「更新用户」的自定义角色：前端按「任一满足」**放行**并渲染出编辑控件，后端按「全部满足」**拒绝**。**统一了算法，没统一那个决定算法语义的参数 —— 分歧就长在这个没被统一的维度上。** 这比「机制之内不分歧」准确得多：**一致性机制保护的是它显式统一的那个维度，它没统一的维度照旧分歧，哪怕两侧调用的是同一个函数。** 对照之下，同类里那个已归档的项目连这一层都没有，分歧直接长在「同一条规则被独立写了两三遍」上。

⚠️ **一条方法学更正，必须自己记下来。** 我曾一度判定这四个委派普查「没有真正跑起来」，依据是它们的转录文件尺寸长时间停在空壳。**那个判据是错的仪器** —— 子任务在长工具调用期间不写转录，尺寸不变并不意味着未执行。open-webui 那份随后送达了，带 41 条策略源与 14 处分歧。这正是 §1·9 规则一点名的那个形状：**用一个产不出目标变量的仪器去下否定结论**。正确写法是「截至写作时报告未送达」，而不是「未执行」。

**open-webui 是第一个 T4 数据点，而且它正是协调者预期的那一类后果**：41 条策略源、33 条有 ≥2 个读取点、**14 处分歧**、9 条共用检查函数的阴性。四条最有代表性的：

- **两个同名函数，admin 语义相反。** 仓库里有**两个**都叫「检查模型访问」的实现：一个对 admin 整体豁免，另一个没有任何 admin 豁免。不同路由 import 不同的那一个 —— 主聊天入口走无豁免的那个（拒绝），某个兼容端点走有豁免的那个（放行且先把该模型的参数与系统提示应用上去）。**同一份授权数据、同一个主体、两条路由、相反判决。** 要紧的是报告自己把影响口径压住了：这需要 admin 凭据，所以**不是非 admin 提权**，而是「运营者专门用来阻止 admin 读用户工作区内容的那个开关被绕过」。
- **「策略为空」在三个翻译器里三种意思。** 一个翻译器的文档字符串写「`None` → 公开可读」，另一个写「`None` 或 `[]` → 私有、仅属主」，两份文档**同时出货且互相矛盾**；而真正在启动时跑的那个迁移函数把显式写出的空值写成空授权列表（即私有）。报告同时指出「`None` → 公开」那条**目前找不到调用方**、前端那个同意它的读者也是死代码（两处均标「这次搜索没找到，召回率未知」）—— 这个自我压制的校准是对的。
- **13 个权限叶子只有前端执行，后端没有任何读取点**（72 个权限叶子里的 13 个，18.1%）。这是「只被界面执行」那个子型第一次有了分母。
- **同一个前端判定函数被复制 6 份，其中 5 份把新引入的一类主体判错。** 这是我在第一层反复看到的「私有拷贝 + 记得同步」的同形物，而且这次是 6 份里 5 份不同步。

**dify 是第二个 T4 数据点，而且给出了本研究目前最量化的那个结构性发现**：33 条策略源、31 条有 ≥2 个读取点、**21 处分歧**、9 条阴性。

- **一个开关，两条互不等价的臂。** 它的 RBAC 总开关把权限检查分成两套：旧的角色臂**只在 RBAC 关闭时**生效，新的 RBAC 检查**在 RBAC 关闭时直接返回**。报告对全部 **754 个入口装饰点**做了普查（正则抽取 + 3/3 抽样复核）：两臂都有 **191** 个；**只有 RBAC 臂的 159 个** —— 开关关掉时它们没有任何角色门；**只有旧角色臂的 32 个** —— 开关打开时它们没有任何权限门；两臂都没有的 372 个。**维护者把这件事的两半都写在注释里**，其中一条逐字说「这个快捷方式只在 RBAC 关闭时适用；启用它时请在此加上 RBAC 检查」。这是「同一个声明意图、两个读者、覆盖面取决于一个配置开关」最硬的一例，而且带着可数的分母。
- **缺席拒绝、不可达放行**（第二个研究问题的最干净实例）：企业版的工作区邀请策略，字段缺席时取 `default=False` → 抛 Forbidden → **拒绝**；而拉取该策略的服务不可达时异常被吞掉、流程继续 → **放行**。同一个策略、两种取不到的方式、方向相反；同形的还有属主转移那一条。
- **同一份访问模式，缺席取「私有」、读失败取「公开」**：复制应用那条路径在读取源应用的访问模式失败时回落为 `"public"`，注释逐字称之为「保留既有复制行为」；而该字段缺席时的默认值是「私有」。

我另外一手复核了 open-webui 的列举/调用不一致，与其报告的 D2 相互印证：三个列举时过滤器各有不同的入口条件（一个整体被「角色必须是 `user`、或 admin 且未开绕过」包住，另两个无角色门），而调用时那个闸的注释逐字写着「对每一个非 admin 角色（**包括 pending**）都执行；绝不 fail open」；基础模型链的检查只在调用时和其中一个过滤器里做。方向都是「列举宽、调用严」。

**Stagehand 给出一个新的读者种类，但它不进分母。** 它的核心库按 §1·8 的闸门不算 agent 系统（循环由调用方提供），所以下面这条只作机制观察：它的浏览器扩展里有一份域名策略，被**两套完全不同的引擎**执行 —— 一套是仓库内手写的主机名匹配器（自己做小写化与去尾点、用标签正则校验、显式拒绝含 `://`、`/`、`:`、`?`、`#` 的模式、只允许前导 `*.`），另一套是把同一份策略**编译成浏览器的 declarativeNetRequest 规则**，匹配由浏览器引擎完成。**第二个读者根本不是这个仓库里的代码。** 我**没有**建立具体分歧 —— 那需要断言浏览器引擎的匹配语义（子域默认行为、IDN/punycode、端口），而那不在我能读到的范围内，所以标「未核实，不作主张」。它的价值是把「谁在读这份策略」这个分类扩了一格：读者可以是一个第三方引擎。这与工作流编排那一类里「策略执行代码被移出仓库」、以及第一层里「判决本身走网络」是同一族现象。

**Skyvern 是第二个 T3 阴性。** 同一对主机黑/白名单有两个读取函数，但两者都先经过同一个允许判定助手，因此在这个策略源上**一致**；唯一的分歧是维护者写明的一处有意豁免（某类云身份服务主机的检查「在 ALLOWED_HOSTS 与 ENABLE_URL_VALIDATION 开关之前执行，不受它们管辖」）。但它顺手给出一条**默认值**问题，属于第二个研究问题：主机黑名单出厂带一项（本机），而总开关 `ENABLE_URL_VALIDATION` **出厂为关**，于是允许判定助手直接返回「允许」—— **出厂的那条黑名单在默认配置下不生效**；而给用户看的提示字符串却建议自托管者「把主机加进 ALLOWED_HOSTS 或把 ENABLE_URL_VALIDATION 设为 false」，即措辞假定它本来是开的。这与第一层 goose 的「文档说前缀匹配、且说不适用于 CLI」是同一族的文档／默认值错配。

**browser-use 是目前最强的阴性，值得单独说。** 域名清单只有一个匹配类，所有入口都 import 它；而且维护者不是让两个读者各自判决，是**在构造期拒绝会产生第二个读者的组合**：开了网页搜索又设了域名白名单，直接抛错，逐字理由是搜索「会到达浏览器不许打开的站点」；云端浏览器模式下这组清单管不着，于是把那个工具**整个关掉**而不是静默地不执行，逐字说明这组清单「只在它自己的 Chromium 上成立，而云端浏览器会打开任何站点」；连曾经存在的「按动作设域名」这个选项也被移除，改为报错指向唯一那个浏览器级选项。**这是「一致性是可以做到的」最干净的一例 —— 而且它恰好出现在 §1·8 预测可能不同的那一类里。**

### C·3 第三层 —— 非 agent 对照层（**不进任何 agent 分母**，结论仅作外部效度）

**litellm**（`9e64f5d6`，无 agent loop，是被 agent 委托的适配中间件）：
- 模型访问策略的判决函数 `_can_object_call_model`、`can_key_call_model`、`can_user_call_model` 全部位于 `litellm/proxy/auth/auth_checks.py`（分别 `:5177`、`:5716`、`:6222`）。对这三个名字在 `litellm/` 下排除 `/proxy/` 搜索 → **0 命中**，即**这次搜索没有在 proxy 之外找到 key/team 模型白名单的执行点，召回率未知**。于是同一份 `model_list` + `access_groups` 配置，经 proxy 入口受白名单约束，经 SDK / Router 库模式（文档支持的用法）则不受 —— 这不是「两个读者判决不同」，而是**执行点按入口缺失**。
- 「某个 access group 包含哪些模型」有两个来源：Router 的内存注册表（`litellm/router_api.py:574` `_core_get_model_access_groups`，源自 config.yaml）与数据库表（`litellm/repositories/access_group_repository.py:12` `table_name = "litellm_accessgrouptable"`）。后者还自带读写分离（`:19-28` 的 `use_writer`），**刚写入的组从副本读与从主库读可以得到不同答案** —— 一个与策略语义无关、纯基础设施造成的分歧面。
- Portkey gateway 仓库已核实存在，未分析。

**按 §1·8，以上结论不得计入 agent 系统的任何分母。** 它回答的是外部效度问题：当跨服务商适配交给专门的中间件时，形态会不同吗 —— 初步答案是「分歧从匹配语义转移到了执行点位置与数据来源」。

### C·4 合计与解读

**agent 系统两层合计把 n 从 2 做到 197**（第一层 76 + 第二层 121，不含推断与潜在条目）。这个数字受上面三处口径问题约束，**不是一个可以单独引用的指标**；可引用的是分层后的那几个。对照层单列、不计入。其中：

- **跨语言**的分歧（Rust↔TS 各两例、Python 的不同执行器、Go 的两个工具路径）至少 6 处 —— 克隆检测在这些上不可用；
- **零分歧的项目 2 个，而且分属两层**：roo-code（第一层）与 pydantic-ai（第二层 T2），做法都是「一个判决函数，全部宿主共用」；roo-code 的那一个还是复合命令感知的（按 `&&`/`||`/`;`/`|` 切分，任一子命令被拒则整条拒）。**这是「形态是选择不是必然」的直接证据，而且它在两个类型里各出现一次。** 另有 22 条策略源被证明「多个读取点共用同一个匹配函数」，这些阴性同样支撑这一点。
- **没有规则式策略源的项目 1 个**（aider，第一层：135 个命令行参数里没有一个是 allow/deny 规则，只有一个全局 `--yes` 开关；搜 `dangerous`/`denylist`/`blocklist` 零命中 —— 这次搜索没找到，召回率未知）。
- 字段普查（**全部来自第一层**）合计 **331 个字段 / 28 个未找到读取点**，但六个仓库的切法不同，**这个合计只是描述性的**；可比的是那个跨度：从 0/19 到 11/62。第二层的字段普查尚未开始。
- **多用户那一类的后果确实更重，而形状完全一样**：两个多用户应用的 35 处分歧在机制上与第一层同形（列举宽调用严、两个同名函数语义相反、私有拷贝不同步、空值多义、缺席与不可达反向），但后果从「一条不该跑的命令」变成「管控 admin 的开关被某条路由绕过」或「一个配置开关决定 159 个入口点有没有角色门」。**这支持把后果严重性与缺陷形状分开报** —— 形状可跨类型比较，后果不能。同时注意影响口径是被压住的：open-webui 最锋利那条需要 admin 凭据，**不是非 admin 提权**。
- **第二层的字段普查第一次有了分母，而且两个项目给出的是两个不同的子型**：open-webui 的 72 个权限叶子里 **13 个后端完全没有读取点、只有前端执行（18.1%）** —— 「只被界面执行」这个子型从轶事变成了比例；另有 225 个配置符号里 3 个无读者、111 个点分键里 1 个、2 个「被读但从未声明」。dify 则是目前唯一做了**逐个人工复核**的：872 个声明字段里 33 个「名字搜不到读者」，复核后**只有 11 个确认无人读（约 1.3%）**，其余由动态拼名、派生属性等机制解释。**这两个比例与第一层的 331/28 口径都不同，不可合并**；而 dify 那条还顺手量出了这个仪器的偏差方向（见「尚未建立什么」）。
- **跨类型的初步读数（方向，不是比例）**：分歧在 coding agent、通用 framework、**四个**多用户应用与**三个**工作流编排平台里都出现，而在**两个**已查的浏览器 agent 里都**没有**出现 —— 后两者的策略面恰恰最窄（各一张主机/域名清单），一个靠单一匹配类加主动拒绝组合，另一个靠两个读者共用同一道开关。这与 §1·8 的边界条件假说一致：**策略面越窄、入口越少，越容易只保留一个读者**；而策略面最宽的那几个（29 到 85 条策略源）分歧也最多（13 到 33 处）。**这个「策略源数↔分歧数」的正向关系现在有九个点、跨四个类型，是目前最像结论的东西；但策略面宽度与项目类型在本语料里共变，分不开。** 而且本轮冒出两个看起来比「类型」更有解释力的候选变量：一是 agent loop 里**有没有调用时复查**（有的那个多用户应用 13 处分歧，两个 loop 都只按名字取函数后直接执行的那个 ≈33 处）；二是项目**有没有建一个被明确声明为单一真相来源的判定基座**（建了的那个，分歧几乎全落在基座之外）。**三个变量都留作假说，本轮不下结论** —— 按 §1·8，「是否 agent 特有」的两种答案都值得报，不得提前站边。

**第二个问题（缺席 vs 不可达方向相反）已扩到六个仓库共 24 处以上**：goose 4、opencode 3、kilocode 6、cline 7、gemini-cli 4（其中最锋利的一对是：沙箱完全没配置则无沙箱且不出声，配了但写错则直接拒绝启动）、crush 1（同一份危险命令表：命令解析失败时 bash 工具视为干净而终端工具直接拒绝）、codex 2。旧稿只有 goose 一例。
**本轮还关掉了旧稿的一个「未核实」**：codex 在「企业策略拉取失败且缓存已过期」时的上层行为已经走通 —— 错误被三个消费点一致地向上传播，整个配置加载失败，于是根本不产生判决，**方向与「完全没配置」（放行）相反**。但同一个仓库的另一条路径在同一类错误上把整个受管层**整体丢弃**（fail open），只有网络策略那一支保持 fail closed。
**同时报方向相反的阴性面**：goose 的漫游信任名单、opencode 的文件根与出口策略、cline 的工作区信任名单，都做到了缺席与不可解析同向。

**第三个问题的四个新子型**（旧稿只有「字段无读取点」一种）：(i) 声明了、被一路传递、但从不参与判决；(ii) 只被界面执行、enforcement 侧无人读（cline 的两个「用户不可关闭」承诺属于这类）；(iii) 有读取点但在该 schema 拷贝里未声明，因而经 zod strip 后永远是 undefined（cline 7 个）；(iv) **反向 —— 有读取点、但 schema 里完全没有声明**：gemini-cli 的一个键能在无人值守模式下自动放行全部 MCP 服务器，而它不在 settings schema、不在设置界面、不在校验里，用户或工作区写上去就生效（搜 settings schema 零命中 —— 这次搜索没找到，召回率未知）。
另有两个新形态不是字段而是判决逻辑本身：openhands-sdk 里一个自述「实现默认确认逻辑」的函数，**这次搜索除它自己的定义外没找到任何调用点，召回率未知**，而它对中等风险的判决与真正被调用的那个确认策略相反；qwen-code 的 glob 编译器有一个 `caseInsensitive` 参数，默认关闭，**这次搜索没找到任何传入 true 的调用点，召回率未知**。

## 附录 D：🔒 仅内部留存，不得对外

1. goose 的一处权限判决与界面显示不一致，子代理按既定口径标为「possible real exploitable path — internal record only」，涉及 `crates/goose/src/permission/permission_inspector.rs` 与 `crates/goose/src/acp/server/tools.rs`。**不展开利用细节，不对外，不联系维护者，不构造 PoC。**
2. qwen-code 的 legacy 回退匹配器缺少复合命令守卫（见附录 A §3 行）。**该路径在当前 HEAD 的可达性本轮未走通**，故仅内部留存；本文件正文只把它当一致性分歧陈述，不作可利用性主张。
3. cline 的一个目录相关环境变量会让前缀匹配把祖先目录下全部子目录判为受信。前提是已能控制进程环境变量，按配置交互记录，不作提权主张。
4. open-webui 有两类授权面观察：(a) 角色门遗漏使某个非 `user`、非 `admin` 角色绕过列举时过滤 —— 调用时的闸仍然拒绝，后果限于清单可见性；(b) 两个同名检查函数的 admin 语义相反，使某条路由绕过「阻止 admin 读用户工作区内容」的那个开关 —— **需 admin 凭据，不构成非 admin 提权**。两者**仅内部留存、不得对外，不展开利用细节，不联系维护者，不构造 PoC**；正文只把它们当一致性分歧陈述。
5. LibreChat 两条，子代理按既定口径标为「possible real exploitable path — internal record only」：角色编辑器的界面判据与服务端能力判据不同（`api/server/routes/roles.js` 与 `client/src/components/ui/AdminSettingsDialog.tsx`）；以及 agent 复制路径在注册表不可达时沿用源 agent 的工具集（`api/server/controllers/agents/v1.js`，维护者自己在相邻注释里写出了这个担忧）。
6. anything-llm 两条，同口径：embed 创建接受任意 workspace 标识而界面只呈现创建者可达的 workspace（`server/endpoints/embedManagement.js` + `server/models/embedConfig.js`）；以及多用户总开关在读取失败时回落为单用户模式（`server/models/systemSettings.js` + `server/utils/middleware/validatedRequest.js` + `server/utils/permissions/settingsAccess.js`），其数据库故障前置条件的可达性标 INFERRED。
   **以上四条均不展开利用细节、不对外、不联系维护者、不构造 PoC**；正文只把它们当一致性分歧与 fail-open 方向陈述。
7. gemini-cli 的一处后台子代理构造了一个自动批准全部工具调用的策略引擎，且该引擎缺少受信目录回调因而把所有目录视为受信，子代理按既定口径标为「possible real exploitable path — internal record only」，涉及 `packages/core/src/services/memoryService.ts`。**不展开利用细节，不对外，不联系维护者，不构造 PoC。** 正文只把它当一致性分歧陈述。

**仍待取得**：ZTAC 2610.14488 全文（现为摘要+节标题）；Apiiro 2026-11-06 原博文全文（现为二手转述）。两者在落笔前必须补齐，不得在其证据缺席上建主张。
