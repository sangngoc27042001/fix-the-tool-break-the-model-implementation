# 同一条路径，三个答案：coding-agent harness 里执行前的检查、快照与恢复保护的对齐研究

**第①篇 research proposal（中文版）。** 2026-12-12。逐字引文保留英文原文并给一句中文意思；精确证据见文末附录，引文的权威版本在中英共用的引文索引里，先导取证的全部汇总量在 `../15-measurements/PAPER1-pilot-report.md`。

---

## 1. 背景

今天的编程助手由两部分构成：一个大语言模型，和包在模型外面的那层程序。那层程序组装提示词、把工具暴露给模型、把回复解析成工具调用、驱动多轮循环，社区把它叫 harness。Claude Code、Codex CLI、gemini-cli、opencode、goose、cline、aider、crush、qwen-code 都是 harness，而它与模型无关：接哪个模型都是同一段代码。

harness 与别的开发者工具有一处不同：它被授权直接改写用户机器上的持久状态，写源文件、改配置、跑 shell、提交 git。这个授权是它有用的前提，而它的代价是：harness 做错时，错不停在日志里，而留在用户的磁盘上。

## 2. 研究问题

从模型说「改这个文件」到字节真的落到磁盘上，harness 要沿同一条代码路径做三次判断。执行之前，这次写该不该放过去。执行的同时，要不要先存一份。事后恢复时，退回去会不会把快照之后新做的工作抹掉。三次判断问的是同一件事：**这次写，你看见了吗？**

在产品里这三次判断由三个模块、三套词汇实现：安全、检查点、撤销。它们有各自的文档、各自的负责人、各自的发布节奏，而**没有任何机制要求三个答案一致**。一次写可以被执行前的检查放过去，同时不被任何快照看见；也可以被快照看见，而恢复时又被当成一份陈旧内容覆盖掉。三处判断沿同一条路径排成一列，却从来没有被放在同一张表上比较过。

**本研究问的是：沿这条到达写的代码路径问三遍，三个答案在同一个 harness 内部是否一致。**

三个答案不一致会让三件现成的东西失效。按「这个机制在不在」做出来的跨产品防护比较不再成立，因为同一格「已实现」在两家手里可以覆盖不同的条目。按工具标注的「这个操作可不可逆」不再是定义良好的，因为同一个恢复原语的不同调用点可以给出不同的答案。而厂商「有检查点所以可以放心开 auto-approve」那条承诺，对经某些路径落盘的改动不成立。第 5 节逐条点名这些东西会怎么变。

## 3. 动机

**一张恰好两项的清单，和六十七天后那个没补进去的第三项。** 2026 年 7 月 23 日，goose 的维护者从 GitHub 为安全公告准备的私有分支里合进一个修复。这个修复新建了一个函数，让此后所有 git 调用都带上两个强制配置：拒绝隐式的裸仓库、禁掉仓库可以指定的文件系统监视程序。同一个提交还附了一个八十多行的安全测试文件。做得很认真。而让 git 执行仓库指定程序的配置键远不止两个。

六十七天后，同一个仓库合并了第二个修复，提交信息直接写着自己在修哪条安全公告。这次补的是第三个兄弟配置项，仓库可以指定的外部 diff 程序。**补法是在三个调用点各加一个命令行旗标，而不是把它加进两个月前刚建好的那个函数** —— 那个函数至今仍是两项。到今天还有两件事：那张两项的清单在仓库里**被抄了三份**，分散在 Rust 后端、桌面端主进程和另一个桌面端辅助模块里，三份内容一致而没有共同来源（其中两份在同一个提交里一起写下）；而第二次修复补上的那个旗标，**在今天的非测试代码里已经找不到了**，只剩测试文件里一处，而那一行是测试自己构造的参数。

这不是一个团队不用心。当检查的覆盖范围是一张手写的清单时，每一次修复只能补一格，而补一格的最省力位置永远是出事的那个调用点，不是那张清单。

**全语料唯一把恢复写成事务的实现，仍然永久删掉被忽略规则保护的文件。** 2026 年 9 月 21 日与 10 月 12 日，cline 的仓库里出现两条互相独立的报告，到今天都还开着。两位用户都永久丢了被自己 `.gitignore` 保护的目录，而且都绕过了回收站；第二位做了日志、git reflog 与文件系统时间戳的交叉对账，逐字写下那个文件夹 *"was never in any checkpoint pathspec"*（从来没进过任何一份检查点的路径清单）。

值得注意的是它发生在哪里。那个 harness 动手前先把整个工作树连未跟踪文件存一份、移到一个私有引用下；当前分支不在检查点那个提交上就拒绝恢复，并告诉用户 *"commits were added to the current branch after this checkpoint and would be removed by the restore ... Restore the chat only, or move the branch back ... manually"*；它用 git 原生的比较并交换移动 HEAD，关掉检查与执行之间的竞态；对未跟踪文件也保守，注释写下理由 —— *"deleting them would be unrecoverable data loss"*（删掉它们会是不可恢复的数据丢失）；整件事包在两阶段事务里。**这是本语料里唯一一个把恢复当成需要补偿的事务来写的实现。**

它仍然永久删掉那一类文件，原因不是漏了哪一步。预先存档不含被忽略的文件。接着的硬重置把用户尚未提交的 `.gitignore` 改动一起退回到检查点那一版。于是新规则下受保护的路径，在旧规则下变成普通未跟踪文件，被清理步骤删掉。最后那次存档应用救不回来，因为它们从一开始就没被存进去。**存档的范围按工作树当前那份忽略规则算，销毁的范围按检查点那一版算，而恢复动作自己在两步之间改写了那份规则。** 两个集合不相等，差集被不可恢复地删掉。这一条把本研究的根在恢复路径上复现了出来：**正确性覆盖到哪些情况，由一份不在本次操作控制之内的配置决定。**

而同一个 harness 在另外两个位置上的答案完全不同。执行之前，在「仓库自带的 git 配置能让 git 去执行仓库指定的程序」这一族上，它的非测试代码一个条目都没压：风险写进文档、交给宿主的审批回调，而那份文档给出的示例代码自己用的是一张三个元素的手写清单。执行的同时，存快照由一张工具名清单触发，文档写明 *"Files ignored by Git ... are excluded from snapshots"*（被 git 忽略的文件被排除在快照外），而它的用户文档卖的是 *"The cost of a mistake drops to nearly zero."*（犯错的代价降到几乎为零）。**同一条路径上的三个答案于是是：没有检查、一张工具名清单、一个两阶段事务。这是一个 harness 内部的差别，不是三个 harness 之间的差别。**

**同一个代码库里的两段代码。** 有一个 harness 为自己损坏的 sqlite 缓存写了一条自动修复路径：检测、删除、重建，六处数据库异常点里有五处接到它上面，最差退回内存字典。而同一个 harness 的 `/undo` 极度保守：目标文件只要有未提交改动就拒绝，最后一个提交不是自己做的就拒绝，已经推到远端就拒绝。**一个 harness 自动修自己坏掉的缓存，同时拒绝碰用户的工作树，这两段代码在同一个代码库里。** 而它那三道拒绝正好对上一篇已发表工作为「可恢复」这一类写下的三个前提：有记录下来的状态、有执行恢复的权限、还没有被外部观测到 —— 那篇工作明说这三个前提的履行是部署方的事，而它一个部署都没量过。

harness 对自己落盘的状态和对用户工作区里的内容，用的是两套不同的设施，而**差别不在能力**。迁移运行器、改用户磁盘上文件的先例、跑一次性修复代码的基础设施，这三样它们全有并且在用 —— 有的 harness 连用户主目录里自有格式的配置文件都纳入了迁移，其中一个还配了降级迁移。差别在那个结构前提：**它知道自己写过哪些行，不知道自己改过哪些文件。** 补救的前提落在撤销的覆盖之外，所以补救在结构上不可能。至于补救代码本身，它确实存在，只是挂在别的地方：**补救是前瞻性地、或为写入失败类 bug 写的，不是在用户报告状态被毁时写的。** 而关于维护者为什么没做另一侧，本研究不作主张 —— 有人提过数据库体检与修复命令，有人提过保住被检查点回滚挤掉的提交，有人提过防止检查点恢复造成数据丢失，这些补救 PR 都没有被合并，而最严重那一类的几条「把我整个硬盘删了」全部以 not planned 关闭。有人是有意愿的，而它没有被接受。

**按「发生了一次写」收口是做得到的，而且有人做了一半。** 有两个 harness 各建了一个「文件变更」服务接口，创建、写入、保留 BOM 的写入、条件写入、删除全从这一个门过，编辑、写文件、打补丁三个工具都走它。这正是「发生了一次写」这个判断该待的位置。**而就在这个文件的末尾，两个仓库各留了一条待办**，一个逐字是 *"Add snapshots / undo after snapshot design exists."*（等快照设计做出来之后再把快照与撤销接上），同一段里还排着 *"Define crash recovery and idempotency for side effects between Tool.Called and durable settlement."* **本研究的主张写在研究对象自己的源码里**：收口不是做不到，撤销没接上去是被显式推迟的，而且这个收口也不全量 —— shell 工具不从这个门过。

**而这件事在这个领域的定义里没有位置。** 2026 年一篇以 harness 设计为题的大规模受控实证研究把 harness 定义为 *"the software layer that turns LLMs into agents, comprising the **control loop, tool interface, and context management**"*（把大模型变成 agent 的那层软件，由控制循环、工具接口与上下文管理构成）。三样里没有一样是防护。安全与权限被它 *"held fixed to provide a common execution substrate"*（固定下来，作为共同的执行基底）。而为了把实验跑起来，它自己不得不写一张手写的清单：附录逐字 *"the PermissionManager rejects destructive commands by default — `rm -rf`, `sudo`, `git push`, `git reset --hard`, `chmod -R`, `chown -R`..."*，外加一张十三项的允许清单。**这一层被明确划在研究范围之外，同时被这项研究自己用着** —— 而被划出去的那一层，正是上面三个答案互不一致的那三处。

一次先导取证确认了这三列的量在公开仓库上都取得到、成本可接受，做法与结果见另一份先导报告。

## 4. 相关工作对比

执行安全与恢复这两条文献在 2026 年都已经把各自那一处量透，规模都比本研究大。下面逐条说清它们量的是什么、本研究量的是什么。

**调用点上的检查够不够。** Weng 等人在 496 个调用点、40 个 agentic 系统（13.4 MLOC）上比对期望契约与实现契约，自陈 *"The distance between 82% and 5.3% is the central result of this study"*（八成二与五点三之间的距离就是本研究的核心结果）：八成二的调用点调用前后都有代码检查，只有 5.3% 满足完整契约。给研究者的第一条建议是 *"Measure adequacy, not presence. Guard counts are a poor proxy for protection."*（测充分性不测存在性；检查个数是糟糕的防护代理量）。他们的语料是本研究这批 harness 的近超集，17,428 条人工判定，运行时触发 38 个机制、一个代码级修复全部挡住。「有检查不等于守住了」是他们的结论。**本研究量的是同一条到达写的代码路径上三处检查各自覆盖到哪些情况、三个答案是否一致** —— 他们每个系统只取一个提交，而「执行后能不能撤销」整条不在他们的单位里。

**检查出错时取了默认值，以及兄弟路径被漏掉。** 前者是他们十类缺口之一，*"Fail-open handling: invalid reply rejected → default taken"*，146 处 / 128 个调用点 / 30 个系统，占全部冲突判定的四成四。后者是第十类（101 / 81 / 28），他们把现象写进建议：*"an earlier fix in gpt-researcher sanitized two renderers and missed the third ... Enforcing the contract closes such sibling paths together"*（更早那个修复给两个渲染器加了过滤、漏了第三个），并引 Saltzer 与 Schroeder。另有两篇独立报同一现象：一份对三家主流 harness 1,161 条公开 issue 的研究核过两个开源 harness 的源码，记下 *"the rules were loaded but not enforced for shell commands"*（规则加载了却对 shell 命令不生效）；一份 40 × 10 的机制普查在运行时观测到命令允许清单开启时 agent 经一个被允许的 Python 解释器调用了被拒绝的程序，并测了攻击成功率。这三条已被量过。**本研究要的是上游文档这个外部参照**：两家厂商压住的条目集合之间是什么关系。这个问题要能被提出，先得有一个两边共用、可穷举的条目全集，而上面每一篇的参照都是各自内部重建的。

**能回滚不等于损害能撤销。** 四篇各自独立写过：*"No harness or runtime exposes semantic inverse actions or saga-style compensation."*；*"permission to call a tool does not establish whether a mistake can be undone"*（有权调用一个工具不意味着一个错误能被撤销）；*"deleting it does not undo the change"*；*"stopping the next step does not undo the last one"*。这是背景。**本研究量的是恢复动作写出去的那一侧**：它自己有没有对快照之后新做的工作的保护、那个保护装在哪条调用点上。这四篇的对象分别是 MCP 工具、公开证据等级、重建的事件与接手模型。

**一张手写的清单会漏。** 一份收集了 1,700 余份使用者命令拒绝清单的工作已经写下 *"its protection is bounded by whatever its authors thought to enumerate"*（它的保护被作者想得到去枚举的那些东西所限定）。这个一般结论是它的。它数的是使用者为自己项目写的配置；**本研究读的是厂商自己源码里那张清单，以及那张清单与上游文档之间的差集。**

**恢复动作自己是一次破坏性写，三种策略的分类也是别人的**：抹掉、合并、推迟，图注写下 *"Restoring the starting state can destroy later work."*，带合成夹具实验。真实用户被恢复动作害过同样是别人的：恢复机制普查的引言点名了本语料里两个仓库，总结句是 *"In each case a recovery mechanism did exactly what it was built for, on real work, and the user still lost something."* **本研究沿用那套三分法，加的是它明文划给部署方的那一半：在真实部署里，每条调用点各自选了哪一种。**

**三条来自近期补读。** 那篇 harness 设计研究自己的 motivation 句是 *"existing work typically evaluates harnesses as monolithic systems, leaving the effectiveness of individual components unclear"*，而「把执行循环固定、只变三个部件」这一方法学也是它的。一份关于 MCP 仓库修复的工作写下 *"Removing the symptom instead of repairing the behavior."*，它举的实例是一次跨文件不一致的修复漏改了版本声明文件、仓库因此仍然声明着互相冲突的版本；**本研究与它同族而单位不同**，它的单位是一次修复制品，本研究的是 harness 的补救设施。而 *"Replay evaluation is structurally unable to observe any of these events."* 属于那篇重放缺口研究，它同时替本研究标定了环境重建这一侧的可靠性。

下表按本研究这一问真正要紧的能力逐篇打钩。**三件事上整列为空**：没有一篇把三者沿同一条路径对齐，没有一篇跨 harness 比较过覆盖集合，也没有一篇看版本历史。

| 工作 | 对象是这类系统 | 看执行前的检查 | 看快照存了什么 | 看恢复动作本身的安全 | 三者沿同一路径对齐 | 参照清单可从外部文档一条条抄下来 | 跨 harness 比较覆盖集合 | 看版本历史 |
|---|---|---|---|---|---|---|---|---|
| Weng et al. 2610.24545（调用点契约） | ✓ | ✓ | ✗ | ✗ | ✗ | ✗ | ✗ | ✗ |
| HarnessSecurity-Bench 2610.07639（机制普查） | ✓ | ✓ | ✗ | ✗ | ✗ | ✗ | ✗ | ✗ |
| ShellSieve 2606.15549（命令清单失效） | ◐ | ✓ | ✗ | ✗ | ✗ | ✓ | ✗ | ✗ |
| 2611.40089（控制失守事件学） | ✓ | ✓ | ◐ | ✗ | ✗ | ✗ | ✗ | ✗ |
| 2611.27090（恢复机制普查） | ✓ | ◐ | ◐ | ◐ | ✗ | ✗ | ✗ | ✗ |
| 2611.22075（可逆性分类 + 后来者实验） | ◐ | ✗ | ◐ | ✓ | ✗ | ✗ | ✗ | ✗ |
| UndoBench 2610.05622（恢复能力评测） | ◐ | ✗ | ✗ | ✗ | ✗ | ✗ | ✗ | ✗ |
| 2611.14654（历史编辑受控实验） | ◐ | ✗ | ✗ | ✗ | ✗ | ✗ | ✗ | ✗ |
| StateWise 2610.05241（事前记录修复） | ◐ | ✗ | ✗ | ✗ | ✗ | ✗ | ✗ | ✗ |
| 2611.03555（AISec'26 跨框架注入） | ✓ | ◐ | ✗ | ✗ | ✗ | ✗ | ✗ | ✗ |
| MCPTox 2508.14925（工具投毒评测） | ✓ | ✗ | ✗ | ✗ | ✗ | ✗ | ✗ | ✗ |
| 2605.18583（越界动作测量） | ✓ | ✗ | ✗ | ✗ | ✗ | ✗ | ✗ | ✗ |
| 2607.05743（领域系统化） | ✗ | ✗ | ✗ | ✗ | ✗ | ✗ | ✗ | ✗ |
| **2609.20804（harness 设计受控实证）** | ✓ | ✗ | ✗ | ✗ | ✗ | ✗ | ✗ | ✗ |
| 2608.08239（重放缺口） | ✓ | ✗ | ✗ | ✗ | ✗ | ✗ | ✗ | ✗ |
| 2611.39113（MCP 仓库修复） | ◐ | ✗ | ✗ | ✗ | ✗ | ✗ | ✗ | ✗ |
| **本研究（将要测）** | **✓** | **✓** | **✓** | **✓** | **✓** | **✓** | **✓** | **✓** |

本研究那一行写的是这个设计将要覆盖的能力。

**每个 ◐ 的解释，按列分组。**「对象」列：对象分别是使用者为自己项目写的配置（厂商源码只有一个黑盒推断）、536 个 MCP 工具加作者自建的研究用程序、合成企业工作流、被冻结的中途状态与接手模型、agent 自己的操作记录、以及 MCP 仓库的一次修复制品 —— harness 在它们的设计里是常量，或者根本不是对象。「看执行前的检查」列：2611.27090 的八类机制含检查门、人工批准与沙箱，所以沾到了，但它的结果变量是公开证据等级；2611.03555 比较了十二个框架，而它自陈 *"All observed resistance is model-level: ... with no framework implementing intentional defense"*（所有抵抗都是模型层面的，没有框架实现有意的防御）。「看快照存了什么」列：2611.40089 核过两个开源 harness 的源码，而它编码的结果变量是用户感知到什么，不是存快照由什么触发；2611.27090 的检查点那一类是八类之一，而它评的是公开证据等级（*"a missing label means not found, not not used"* —— 缺一个标签意味着没找到、不是没使用）；2611.22075 写下「捕获必须被确认」作为前提，而它没观测任何部署里的存快照触发。「看恢复动作本身的安全」列只有一个 ◐：2611.27090 用真实报告记下了这件事的存在性，而它八类机制里没有一类关于恢复动作自身的安全性，所以既没有类别也没有计数。

表里最该看的是 2609.20804 那一行。一篇标题就叫 harness 设计、做了 176 个受控格子的实证研究，在「执行前的检查」「快照」「恢复」三列上全是 ✗。它把这一层固定为共同的执行基底，而一个被固定的因子不可能产生效应；它的结果变量只有「解没解开」与「花多少钱」。

本研究的文献检索召回率未知，另有一份 harness 设计空间综述与一份跨 harness 评测尚未核对。若那份综述也把防护层排除在设计空间之外，第 3 节末那条论据就从「一篇如此」变成「一条线如此」。

## 5. 研究缺口

把上面逐篇的构造差异归一下类，现有信息的不确定性落在四种来源上：信息不足或不够精确、信息存在偏差、结果不一致或一致性未知、以及现有信息与所问问题不匹配。

**对上面每一篇，占主导的都是第四种。** 它们的分析单位是调用点、(harness × 机制) 格、使用者写的配置、重建的事件、MCP 工具、合成轨迹、被冻结的中途状态、(框架 × 模型 × 场景) 格、或一篇论文；没有一篇的单位是「到达写的那条代码路径」。判别办法很直接：**把它们任何一篇的语料扩大十倍，本研究要的那个量仍然不会出现**，因为它们的坐标系里没有那一维。这不是它们做得不好，是它们问的不是这个问题。

另外三种各占一处。**不够精确**：契约那一篇的参照是规范性重建，自陈可因分析者而异；机制普查自陈过半闭源格无法判定。**存在偏差**：事件学那一篇是目的性抽样，自陈计数描述的是这些事件、不是这类失败多频繁。**一致性未知更要紧，因为本研究要主张的那个结果本身就是一种一致性陈述**：两家独立厂商对同一个边界确定的族给出互不包含的集合。现有文献里这种一致性未知 —— 没有任何一篇把两个 harness 在同一条目上的判决并排放过，而两张机制表把它们放在同一格的评级上，**评级相等不蕴含集合相等**。

**最直接会变的那一个：那张四百格机制表的用途**（40 个 harness × 10 个机制）。若各 harness 压住的集合相等或互为子集，格子就是跨 harness 的可比单位，那张表可以读成防护排名；**若互不为子集，格子只能读成「这个机制在不在」，任何跨 harness 的加总（「某个 harness 实现了十个里的七个」）都不支持防护比较。**

**第二个点得出名字的：一个已发表的 harness 定义要不要加一层。** 那篇以 harness 设计为题的受控研究把防护与权限固定为「共同的执行基底」。若三个答案在同一个 harness 内部互不一致，这个固定前提就不成立 —— 防护层不是共同基底，而是一个按 harness、甚至按代码路径取值的因子，必须进设计空间。

另外四样也点得出名字。**一个已发表数字的读法**：调用点契约那篇的逐系统缺口率（33%–85%，中位 64%）不能被读成「哪个系统覆盖得更宽」，因为前者的参照按系统各自重建、后者是同一份外部文档。同样会被改读法的是恢复机制普查「38 个实系统中 36 个 L0、0 个 L4」那一行：它自陈 *"a missing label means not found, not not used"*，所以那 36 个究竟是机制不存在还是公开材料找不到，**它的构造无法分辨，而一个源码级的比率正是消解它的那个量**。**一个已发表标注模式的分析单位**：可逆性那套五级类别标在**工具**上，而它作为注册表与门卫的前提正是「同一工具同一类别」；若同一原语的四族调用点答案不同，它必须标在 (工具, 调用点) 上，若答案相反则按工具标就够。**两张分类法要不要各加一格**：八类加「恢复动作自身的可撤销性」、十类加「事后修复」。**两条实践**：厂商文档「有检查点所以可以放心开 auto-approve」那条承诺（逐字「犯错的代价降到几乎为零」），若存快照的时机是一张工具名清单，只跑 shell 的一轮不产生任何快照，这条承诺对经 shell 落盘的改动不成立；以及安全评审与采购清单里「有没有实现命令允许清单？是／否」这一验收项必须换成「对上游文档可枚举的危险族做条目级差集」，因为同一个「是」在两家手里可以覆盖不同的条目集合。

## 6. 研究问题

三个答案是否一致决定后面三问有没有对象，所以它排在第一位。答案不一致只能来自三处用的不是同一种东西，所以接着问三处分别是用什么写的。而只要有一处是一张手写的清单，不一致就不会停在一个产品内部 —— 清单压住哪些条目由写它的人想到了什么决定，两家独立厂商没有理由想到同一批，于是接着问两家压住的集合是什么关系，而这一问可以对着上游厂商自己的文档一条条核。最后，手写清单的自然辩护是「年轻领域，下一次修复就补齐了」，所以最后一问是：一次已合并的安全修复会把这处检查换成另一种写法，还是只给那张清单再加一格。

**RQ1（三个答案是否一致；主问）。沿同一条到达写的代码路径，三个答案的联合分布是什么？「同一个 harness 内部三个答案不一致」是系统性的，还是少数实现质量问题？** 对每个 harness、每条路径并排给出三格：这次写被检查到了吗；会不会先存一份；从这份快照恢复时，快照之后新做的工作被保护了吗。
**为假的数据形状**：在写定的抽样框上，绝大多数 harness 三格同向，要么三处都按「发生了一次写」判断、要么三处都是一张工具名清单。那时三列的信息量等于一列，配对不创造任何量：我们报这个阴性，并把结论限制在一张带抽样框的描述表上，而第 3 节那几个实例就只是实现质量问题。**这条判决在动手之前就定下来了。**

**RQ2（不一致从哪来：三处各是用什么写的）。** 三个答案不一致必有来源：三处检查不是同一种东西做的。沿同一条路径，执行前的检查、存快照的触发条件、恢复时对「快照之后新做的工作」的保护，各自是一张手写的清单、按「发生了一次写」这件事本身判断、委派给外部权威（操作系统沙箱、出口代理、真正的语法分析器、或反过来问被检查的那个工具自己），还是混合 —— **而三处的写法在同一条路径内部是否相同？** 结果变量是「同一条路径内部的那个差」，不是三种写法各占多少。这正是现有构造取不到值的地方：(harness × 机制) 的格子里没有路径这一维，「同一条路径上三处写法不同」在那张表里没有可以落下的位置。标注由一份预先写定的编码手册与两位独立编码者完成。
**为假的数据形状**：三处写法相同的路径占绝大多数，于是 RQ1 里的不一致只能归给同一种写法的实现质量，而不是三处构造不同；或者两位编码者在相当一部分定义上判不一致，那时这个量在编码这一层立不住，而逐字段的一致性系数本身就是要报出来的那几样之一。而若手写清单退为少数特例，RQ3 的答案就按构造定下来了 —— 写法若是通用判断或委派，两家实现同一个机制就覆盖同一批条目。

**RQ3（同一种写法跨到产品之间：覆盖集合的关系）。** 一张手写的清单压住哪些条目由写它的人想到了什么决定，所以上一问若在执行前这一处读到清单，不一致就必然越过产品边界。**在多个边界由上游官方文档外部确定的危险族上，任取两个 harness，它们压住的条目集合之间是相等、包含，还是互不为子集？这个关系的分布是什么，并且在全部空格都经人工复核升级为确认缺席之后还成立吗？** 主指标是「至少一个压了而另一个没压」的条目数。这个量**不依赖我们对族全集枚举是否完整**，只依赖两边各自被正确读出。参照清单取自上游官方文档，不按系统各自重建，所以这个关系在「参照按系统各自重建」的构造里同样没有取值的位置。
**为假的数据形状**：复核空格之后，任取两个集合相等或一方包含另一方。那时「这个机制已实现」就是跨 harness 可比的，四百格那张表可以读成防护排名，而本问的结论变成对现有读法的一次确认 —— 这也是一个结果。

**RQ4（时间：这是不是在自己收敛）。** 前三问若都成立，最自然的反驳是：这是一个年轻领域，下一次修复就会把它补齐。**在一份写定的检查表抽样框上，一次已合并的安全修复能不能预测此后这处检查的变化方向 —— 转成通用判断、委派出去，还是再加一个条目？** 这是表里「看版本历史」那一整列为空的地方：最接近这一问的那一篇自陈每个系统只取一个提交，机制普查与两份跨模型测量都是单点快照。本问不以任何方向为假设：「这类检查的写法随时间往手写条目退」这个方向已被先导取证否掉，而每次变化尚未按动作类型编码，所以方向由数据定，不由我们事先的猜测定。
**为假的数据形状**：在写定的抽样框上方向一致，要么普遍转成按「发生了一次写」判断，要么普遍只加条目。两种都会是领域规律。
这一问不写成「这些表在增长」：本研究计数的单位是危险族内的条目，而「兼容层按服务商身份累积」那个方向计数的单位是服务商身份字面量，两套仪器在同一个文件上会读出相反的方向。

## 7. 研究设计

**抽样框。** 正式研究先写定一个可复核的抽样框，并在它上面写明入选与排除的条件：是不是有默认开启的文件写工具、是不是在默认设置下不经沙箱改用户工作区、源码是否可取、默认分支是否仍在维护。先导取证里有三个仓库的 HEAD 比其余的早半年以上，这正是要写进排除条件的那类情况。派生关系必须在框里显式标注并不池化（kilocode 源自 opencode，两者核心包同源）。用来看结论能推到多远的那两层语料各自独立建框，不与主框合并。

**分析单位。** (harness × 到达写的那条代码路径)。三列共用它，这也是三列能被放进一张表的唯一理由。第三列精确到 (harness, 到达恢复原语的非测试调用点)，不是 harness —— 先导取证已显示同一 harness 的不同调用点答案不同，按 harness 汇总会把这个现象抹掉。

**每一列测什么。** 第一列报每个 harness 在该族上压住的条目集合与两两差集。第二列读恢复路径上的存快照点，把触发条件分成「一张工具名清单」与「按发生了一次写判断」，并把存快照的范围与时机分开记：用影子 git、提交时整树暂存的那几个范围是结构性的，而时机仍是一张清单 —— 一轮只跑 shell 就一次快照都不会发生，混在一起会把结论说过头。第三列穷举恢复原语的非测试调用点，逐个读有没有对「快照之后新做的工作」的保护、取哪一种策略（三分法沿用已发表的那三种），并记对话层与文件层能不能停在不同的点：刻意暴露、构造必然（只回退会话），还是失败落差（前一层已落地、后一层失败后返回，或所谓「预览」实际执行了文件恢复却不回退对话）。逐列的完整测量细则见附录 F。

三列的产出形态由两件事决定。覆盖矩阵是从源码的判断条件读出来的，不是实测的。而某个危险族的全集只能从上游官方文档一条条抄下来，所以它的完整性由那份文档而不是由我们的检索决定 —— **这正是主指标选成「至少一个压了而另一个没压」的原因**，那个量不依赖族全集枚举是否完整。第二列还有一条同类的事实：「撤销排除的文件类恰好是另一份安全测量判为 critical 的文件类」是两份独立文档的合取，不是同一次运行里观测到的。

**编码手册与一致性方案。** 三列各自需要一份预先写定的编码手册，手册本身是本研究的产出之一。两位编码者独立标注全部单元，报一致性统计，分歧经第三方裁决并把裁决理由回写进手册。分类不能自动完成：「提到」和「守住」在源码里长得一样，区别全在上下文。按关键词判定同样不可靠 —— 先导取证里某个 harness 的适配层对「冲突」有十处命中，一处都不是文件内容的后来者检查，全部关于会话与消息组。**判定必须读调用点，而这条要写进手册。**

**三条在看数据之前定下的判定规则。** 第一，**空格不等于缺席**：每个空格必须经人工复核升级为「确认缺席」才能进差集。先导取证里已经出现一个会把结论做反的反例 —— 某个 harness 的非测试代码里一个 metadata 字面地址都没有，不是它没检查，而是它的判断覆盖了整条地址段（逐字 *"rejects if ANY resolved address is private or reserved"*、*"Fails closed on resolution errors or timeouts"*），那个地址只在它的测试里作为该段的代表出现。第二，**「未找到」一律只记「这次检索没找到，召回率未知」**，不得记作「它们没有」。第三，**产品代码与测试代码分开计**：只在测试里出现的条目不算压住，而第 3 节那条消失的旗标正是这样一个例子。族全集的枚举规则同样写成一份可复核的手册，它是整条差集论证的承重墙。

**样本量依据。** 本研究的主要量是集合关系与写法分布，不是一个点估计，所以样本量的依据是穷举性而不是功效计算：第一列穷举每个 harness 在该族上的条目，第三列穷举恢复原语的非测试调用点。能穷举的那几列报穷举，不报比例。总体本身小（有文件级恢复的 harness 就那么几个）是结构性的，该报的是穷举而不是抽样。危险族的数量则先按「上游文档能不能一条条抄下来」这个条件把族集合写定，再决定测几个 —— 先导取证里四个族只有两个仪器对得上。

**运行验证。** 先导取证的覆盖矩阵全部从源码读出，运行验证是正式研究的一个步骤。做法：在 `/tmp` 下的独立临时 checkout 上跑，不碰主仓库、不改任何 harness 的实现或全局设置，运行前把 `XDG_CONFIG_HOME` / `XDG_DATA_HOME` / `XDG_CACHE_HOME` / `XDG_STATE_HOME` 四个变量全部指向临时目录（已读源码确认至少一个 harness 的全局路径会清缓存、会碰用户数据），然后在沙箱里的受控工作区观测三件事：一轮只跑 shell 时会不会产生快照；一次恢复会不会删掉被忽略规则保护的路径；恢复失败时两层各停在哪里。环境这一侧的风险已经有人替本研究标定过：那篇重放缺口研究报 *"across 11,702 replayed actions in 708 branches, 99.99% of return codes match and 707/708 branches reconstruct exactly"*，容器重建不是风险点。两条界线不越：不联系维护者、不对外披露任何可触发的细节；若只能做从源码抽出来的最小探针，证据层级必须标清 —— 自己构造的最小复现不写成一个真实漏洞的复现。

这是一项实证研究，设计会随编码推进而调整；**冻结的是动手前定下的判定规则与编码手册，不是结论。**

## 8. 预期贡献

1. **一个此前没有被提出过的量，以及让它可测的那个分析单位。** 三列共用 (harness × 到达写的那条代码路径)，于是「同一条路径上三个答案是否一致」成为一个可以被测、也可以被别人重测的量。按第 4 节的逐篇构造论证，现有文献里没有一篇的分析单位能把这三列放进同一张表。
2. **一个不需要 exploit 的跨 harness 一致性论证形式。** 参照清单可以从上游厂商文档一条条抄下来，也可以被那份文档反驳；不需要模型、不需要反推出来的判定依据，因此整条不进入「一个机制能被触发，而不是多久被触发一次」那个不确定性来源。这是方法上的贡献，与答案的方向无关。
3. **三份可复核的手册**：危险族全集的枚举规则，「空格 → 确认缺席」的人工复核规程，以及三列各自的编码手册与一致性方案。三者都是别人重做这项测量的前提。
4. **对三个已发表制品用途的判定**：四百格那张表的跨 harness 加总能不能读成防护比较；五级可逆性类别该标在工具上还是标在 (工具, 调用点) 上；两张分类法要不要各加一格。这一条只依赖答案的方向。
5. **一个被补回设计空间的维度。** 若三个答案在同一个 harness 内部不一致，那么把防护与权限固定为「共同的执行基底」这个前提就不成立；防护层必须作为一个按 harness、甚至按代码路径取值的因子进入 harness 的设计空间。
6. **两个方向都可报。** 三列不一致，配对就创造了一个新量；三列一致，现有「这个机制在不在」的读法就得到一次带抽样框的确认，而「沿同一条路径问三遍」这个设计本身仍然可复用。

**这些是预期贡献，会随研究进展调整。**

---

## 附录：证据索引

**正文每一处结论在这里对应到可核查的原始材料。阅读层级逐条标注。** 本附录保留全部提交哈希、行号、检索命中数与 issue 号。

### A. 一手取证基线

只读浅克隆，2026-12-11（执行前的检查、快照）与 2026-12-12（恢复），HEAD：goose `bcf2177`（`aaif-goose/goose`）、opencode `a5a7be1a`（`anomalyco/opencode`）、cline `271201e`、kilocode `b6b344e`、qwen-code `62806bde`、codex `252cb62`、gemini-cli `3b93d2a`、OpenHands `b3627e0`、crush `e833ada`、aider `5dc9490`、Roo-Code `b867ec9`、continue `5522c6f`。结论能推到多远那两层：litellm `9e64f5d6`、ollama `41f5fe1`、Portkey gateway `669825c`、langchain `8026ff0`；browser-use `8e6a1c1`、skyvern `9ff014e`、stagehand `51350c7`、open-interpreter `95fba11`（身份存疑，已排除）。
**未运行任何 harness、未构建、未执行仓库中任何代码、未触发任何快照、未执行任何恢复、未驱动任何浏览器、未复现任何漏洞、未构造任何 PoC、未联系任何维护者。**
⚠️ aider（`5dc9490`，2026-05-22）、Roo-Code（`b867ec9`，2026-05-15）、continue（`5522c6f`，2026-07-20）的 HEAD 比其余九个早半年以上。

### B. 正文结论 → 原始材料

| 正文位置 | 原始材料 | 层级 |
|---|---|---|
| §2 cline 的四步组合 | `cline/sdk/packages/core/src/session/checkpoint-restore.ts`：`beginWorktreeRestoreTransaction` 用 `["stash","push","--include-untracked", ...]`（**非 `--all`**），产物移至 `refs/cline/restore-transactions/<uuid>` 并立刻 `stash drop stash@{0}`；`applyCheckpointToWorktree` 顺序为 `update-ref HEAD <base> <cur>` → `reset --hard` → `if (capturedUntracked) clean -fd` → `stash apply`。docstring 逐字 *"Captures the current worktree before a destructive checkpoint restore. `git stash create` omits untracked files, but checkpoint restoration runs `git clean -fd`."*；条件清理注释逐字 *"For 2-parent stashes and HEAD-commit fallbacks (no ^3) untracked files can't be reconstructed, so they are left untouched — deleting them would be unrecoverable data loss."* 与 *"`git clean -fd` leaves .gitignored paths (build output, node_modules, .env) alone"*；保护注释逐字 *"`git reset --hard` moves the current branch pointer. If HEAD is no longer the commit this checkpoint was created on ... Refuse instead of destroying history"*；CAS 注释逐字 *"`git update-ref <ref> <new> <old>` is git's native compare-and-swap ... closing the race between the guard check and the reset."* | 源码一手 |
| §2 两条用户报告 | `cline/cline#14367`（2026-09-21，**open**）*"[Bug]: Checkpoint restore reverts uncommitted .gitignore before git clean -fd, permanently deleting untracked files"*，正文逐条列出五步并指出 *"Standard `git stash push --include-untracked` stashes untracked files, but ignores files matching `.gitignore` (Git requires `--all` / `-a`)"*、*"with zero Recycle Bin / Trash fallback"*；`cline/cline#15023`（2026-10-12，**open**）*"session.restore permanently deletes gitignored folders — silent data loss"*，含 hub-daemon.log + git reflog + NTFS mtime 交叉对账，逐字 *"no VSS shadow copies existed"*、*"The folder was never in any checkpoint pathspec"*。**两条引用的行号区间与函数名与本轮克隆 HEAD 一致；我们先读源码，后读报告。** | GitHub API 一手，正文已读 |
| §2 cline 的另两格 | 执行前：`docs/sdk/guides/permission-handling.mdx:130-134` 逐字 *"Git can also run programs named in a repository's config (for example core.fsmonitor), so approve Git commands only in repositories you trust."*，同段示例代码用 3 元素字面量 Set（`ls`、`git status`、`git log --oneline -20`）；`core.fsmonitor` 在 cline 非测试代码中的唯一命中就是这份文档。存快照：`sdk/packages/core/src/hooks/checkpoint-hooks.ts:243` 逐字 *"Builds a commit whose tree contains only the current untracked (but not git-ignored) files"*；`local-runtime-bootstrap.ts:41` 装配 checkpoint hooks；用户文档 `docs/core-workflows/checkpoints.mdx:9` 逐字 *"The cost of a mistake drops to nearly zero."* | 源码 + 文档一手 |
| §2 危险族 A 覆盖矩阵与差集 | 族全集来源：git 官方 config 与命令行文档中「取值被当作程序名或命令行执行」的键，本轮枚举 20 行。非测试代码集合大小：goose 2（同一清单被抄三份：`crates/oi-kit-agent/src/subprocess.rs:40`、`ui/desktop/src/main.ts:271`、`ui/desktop/src/utils/gitBranchIpc.ts:6`）、opencode 2、cline 0、kilocode ≈8、qwen-code ≈16、codex 6、gemini-cli 7、crush 极性相反（14 个 section / 41 个具名键的允许清单）。**gemini-cli ∖ codex = {`credential.helper`, `core.sshCommand`, `core.pager`, `core.editor`, `sequence.editor`} = 5；codex ∖ gemini-cli = {`safe.bareRepository`, `diff.external`, `diff.*.textconv`, `filter.*.clean/process`} = 4。goose ∖ opencode = {`safe.bareRepository`}；opencode ∖ goose = {`diff.external`}。无任何两个集合相等。** OpenHands / aider / Roo-Code / continue 四行**这次搜索没找到，召回率未知** | 源码一手 |
| §2 qwen-code 的五份覆盖定义 | ①`packages/harness/core/src/utils/gitCommandPolicy.ts:12-20` `internalGitConfig()` = 3 项 ②`packages/core/src/utils/gitUtils.ts:41-57` `NO_EXEC_CONFIG_SETTINGS` = 2 项 ③`packages/core/src/extension/extension-git-client.ts:55-93` `generatedConfigKeyAllowances` = 37 条正则 / 21 个类别 ④⑤`.github/scripts/resanitize-git-config.sh:40`（本地作用域 `grep -ivE` **允许** 24 个备选）与 `:52`（全局作用域 `grep -iE` **拒绝** 31 个备选）—— 两种相反极性在同一个文件里 | 源码一手 |
| §2 goose 的七文件三千二百九十行 | `crates/goose/src/security/` = 7 文件 / 3,290 行（`adversary_inspector` 721、`classification_client` 251、`egress_inspector` 555、`mod` 236、`patterns` 588、`scanner` 792、`security_inspector` 147）。`grep -riE "input_schema|inputSchema|schema"` 在该目录**命中数 0**。`egress_inspector.rs:275-291` `is_shell_tool` 5 名 + 3 后缀、`is_web_tool` 4 名 + 3 后缀；`:296-301` 参数键 `["url","uri","endpoint"]` 与 `["command","cmd","script","input"]` | 源码一手 |
| §2 7 FILE / 1 会话 / 4 未找到；7/7 工具名清单 | 文件级恢复：qwen-code、gemini-cli、cline、kilocode、opencode、roo-code、aider；只回退会话：codex；未找到：goose、crush、continue、OpenHands（检索词 backup / snapshot / restore / revert / undo / checkpoint / file_history）。roo-code 的 `presentAssistantMessage.ts` 第二个 `switch (block.name)` 共 23 个 case label，**恰好 9 个**调用 `checkpointSaveAndMark`，`execute_command` 列在同一 switch 里但不存快照；gemini-cli 的 `EDIT_TOOL_NAMES = new Set([EDIT_TOOL_NAME, WRITE_FILE_TOOL_NAME])`（`tools/tool-names.ts:167`，两个元素），且 `this.checkpointing = params.checkpointing ?? false`（**默认关闭**）；qwen-code `trackEdit` 8 个非测试调用点，shell 侧只有 `shell.ts:3198` 的 `waitForSedOperation`（仅覆盖解析出的 `sed -i`），注释逐字 *"File history is best-effort; never block shell-compatible edits."* | 源码一手 |
| §2 结构性收口 + 两条待办 | opencode `packages/core/src/file-mutation.ts:190`（块首 *"Deferred until the corresponding integrations exist."*）逐字 `// TODO: Add snapshots / undo after snapshot design exists.`，同块 `// TODO: Design multi-file transactions / rollback if patch needs atomic edits.` / `// TODO: Define crash recovery and idempotency for side effects between Tool.Called and durable settlement.`；kilocode `packages/core/src/file-mutation.ts:282` 同形（`V2` 版本号）。`FileMutation.Service` 暴露 `inspect`/`create`/`write`/`writeTextPreservingBom`/`writeIfUnchanged`/`remove`；kilocode 侧 `tool/{edit,write,apply-patch}.ts` 三个工具全走它。**但对 opencode 的 `tool/plugin/shell.ts`、`shell/`、`session/shell.ts` 搜 `FileMutation` 与 `Snapshot` 均零命中** | 源码一手 |
| §2 恢复侧三列分布 | **保护：2/7 全部路径有（cline、aider）、1/7 只在一条路径上有（qwen-code）、4/7 未找到；预先存档：3/7 有（cline、opencode、kilocode）；恢复自身可撤销：4/7（其中两个有效期为一条消息）、2/7 无、1/7 部分。** qwen-code `FileHistoryService.rewind` 非测试调用点 5 处 / 4 族：`serve/managed-runtime-file-history.ts` 与 `serve/managed-runtime-tool-executor.ts`（同一族，有指纹 `!isDeepStrictEqual(...)` → `conflict = true` 直接返回）；`ui/utils/session-rewind.ts`（`/rewind`）、`ui/commands/restoreCommand.ts`（`/restore`）、`acp-integration/acpAgent.ts`（ACP）三族无保护。原语内 `if (await checkOriginFileChanged(...)) { restoreBackup(...) }` → **「变了」是覆盖的触发条件**。gemini-cli：`git restore --source <hash> .` → `repo.clean('f', ['-d'])`，注释逐字 *"Removes any untracked files that were introduced post snapshot."*，而 `status()`/`isClean()` 在同一文件里**只用在 `createFileSnapshot` 跳过空提交**。roo-code：`git.clean("f", ["-d","-f"])` → `git.reset(["--hard", commitHash])`，`isDirty|status()|uncommitted` 在 `src/services/checkpoints/*.ts` 与 `src/core/checkpoints/*.ts` **全部零命中** | 源码一手 |
| §2 保护最严 = 捕获最弱 | aider `aider/commands.py:553` `raw_cmd_undo` 四重拒绝：`repo.is_dirty(path=fname)` → *"The file {fname} has uncommitted changes. Please stash them before undoing."*；`last_commit_hash not in self.coder.aider_commit_hashes` → *"The last commit was not made by aider in this chat session."*；`prev_commit.tree[fname]` KeyError → *"Cannot undo safely."*；`local_head == remote_head` → *"already been pushed to the origin. Undoing is not possible."* 执行时逐文件 `git checkout HEAD~1 <f>` + `git reset --soft HEAD~1`。对上 2611.22075 的三前提逐字 *"R1 needs recorded state + authority to restore + no outside observation. Capture must be confirmed"* | 源码一手 + 全文 |
| §2 273 / 14 / 0 | 逐仓库：codex 83（6 套嵌入式编号 SQL）/1、opencode 77/7、kilocode 44/4、goose 18/1、crush 17/0、cline 13(+8)/0、continue 6/1、roo-code 5 标记(+≈4)/0、qwen-code 4/0、gemini-cli ≈4 ad-hoc/0、OpenHands 2/0、aider 0 迁移（缓存目录名加版本号 `CACHE_VERSION = 3`，另有 1 条检测-`rmtree`-重建路径）。**合计 273 / 14。** 口径：「纯数据修复」= 该迁移文件中 `CREATE/ALTER/DROP TABLE|INDEX|VIEW|TRIGGER|RENAME` 零命中。**0 的核查**：全部迁移体搜 `node:fs`/`fs/promises`/`unlink`/`writeFile`/`rename(` **仅 4 个命中，全部指向 harness 自己的数据目录**（opencode 的 `blob_hash`/`blob_hash_cleanup`/`blob_catalog` 在 `Global.Service.data/blobs` 下、`import_legacy_credentials` 读自有格式旧 `auth.json`）；SQL 侧搜 `worktree|workspace|cwd|project_root|source_file`，codex 的 4 个命中（`0001_threads`、`0027_threads_cwd_sort_indexes`、`0039_threads_recency_at`、`0049_projects`）全部只把用户工作目录的**路径字符串**存为自有表的列或索引。⚠️ **cline 归类边界**：其 `LEGACY_MIGRATIONS` 靠「该列是否已存在」保证幂等，但 `vscode-to-file-migration.ts:58` 有 `__vscodeMigrationVersion` 门 → 按「有版本门」归类则 8/12 变 9/12。⚠️ **OpenHands 为下界**（克隆只含 TS 应用） | 源码一手，全部计数已在上列 HEAD 复核 |
| §2 用户主目录里自有格式文件的三例 | qwen-code `packages/cli/src/config/migration/index.ts`：`ALL_MIGRATIONS = [v1ToV2, v2ToV3, v3ToV4]` + `v5ToV4Migration`（**降级**，注释逐字 *"transforms that bring settings written by a newer app version back down to SETTINGS_VERSION"*）；goose `crates/goose/src/config/base.rs:520` 读取时就地改写用户 YAML 并立刻 `save_values`，同文件 `:505-518` 对无法解析的配置逐字 *"Config file {:?} is corrupt: {}. Starting fresh."*；roo-code `src/core/config/ProviderSettingsManager.ts:31-40` 5 个布尔标记存进用户 provider 配置文件，`src/utils/migrateSettings.ts:20` 注释逐字 *"First, migrate commands from old defaults (security fix)"* | 源码一手 |
| §2 19 / 1 / 0 与 75 → 20 | 两个分母：**D1 = 75**（issue 正文确认持久状态被毁的症状成立）、**D2 = 20**（其中能定位已合并修复 PR 且已读 diff）。(a) 用户侧补救 **1**、(b) 自身状态迁移 **0**、(c) 只修成因 **19**、(d) 未找到已合并修复 **55**（over D1）。**仪器声明**：全部判定以 `gh pr diff` 取回 diff 逐 hunk 阅读，**未**按 commit message / PR 标题 / changeset / issue 标签判定。唯一的 (a)：qwen-code issue #4448 → PR #4560（merged 2026-05-31，11 文件 +809/−85），症状为 `~/.qwen/settings.json` 被静默改名为 `.corrupted.<ts>`，用户逐字 *"they have lost all their settings"*；修复新增 `SettingsCorruptedDialog`，`onExit` 把搁置的旁文件**拷回**并 unlink，设计注释逐字 *"MUST guarantee .corrupted exists so onExit can restore it. Use copy (not rename) ..."*。**它修的是 harness 自有格式的配置文件，故 §2「用户工作区内容 = 0」不受影响。** **1/20 的 95% CI ≈ 0.1%–25%，不得当点估计报 —— 而且这是 pilot 样本上的区间，不是对总体的估计。** | PR diff 一手 |
| §3 被拒掉的补救 PR | opencode **#32093** *"feat(opencode): add db doctor and repair commands"*（8 文件 +2068/−3，**未合并**；对应 issue #14970 NFS 上 SQLite 损坏，四个候选 PR 全未合并）；cline **#13551** *"preserve commits orphaned by checkpoint restore"*（**未合并**；其 issue #13550 的已合并修复 #13626 改为**拒绝**恢复）；roo-code **#6210** *"prevent data loss in checkpoint restoration"* 与 **#6297** *"remove git clean and reset --hard from checkpoint restore"*（**均未合并**）；gemini-cli **#13486** *"Fix silent async failures of checkpointing"*（**未合并**；issue #13331 以 not_planned 关闭）。**最严重那一类**：codex **#11006** / **#12519** / **#13511**（*"Codex wiped the whole drive by accident"* 等）—— **三条全部 closed / not_planned** | GitHub API 一手 |
| §6 RQ4 十二张表 | GitHub API `commits?path=` 逐提交取内容并计数，**七个仓库 / 十二张表**：goose `security/patterns.rs` `THREAT_PATTERNS` 9 提交 42,42,42,37,37,36,36,36,36 → **净收缩**；gemini-cli `utils/gitUtils.ts` 10 提交 0×4,8,8,7,7,7,7 → **收缩（删的是无效项）**；goose `security/egress_inspector.rs` 3 提交 106,141,144 → 增长；gemini-cli `utils/fetch.ts` 18 提交 1×8,7,5,7×6,18×3 → 增长（1→18）；qwen-code `extension-git-client.ts` 4 提交 23,23,23,37 → 增长；qwen-code `shellReadOnlyChecker.ts` 7 提交 81,84,84,84,85,84,98 → 增长；opencode `shell/permissions.ts` 5 提交 6,12,12,11,16 → 增长；codex `git-utils/src/lib.rs` 23 提交 0×10,1×13 → 持平；opencode `BLOCKED_MANAGEMENT_PORTS` 13,13 → 持平；opencode `METADATA_HOSTS` 8,8 → 持平；cline `command-guard.ts` `BLOCKED_COMMANDS` 1 提交 47 → 单次引入；crush `gitconfig.go` `inertGitKeys` 1 提交 55 → 单次引入。**合计净收缩 2 / 净增长 6 / 持平或单次引入 4。** 那一张的成员级 churn：goose `a0fa5f5791`（2026-04-30，*"Update patterns for pattern-based command injection (#8546)"*）一次性 **−6 +1**（删 `character_escaping`、`command_substitution`、`environment_variable_abuse`、`shell_metacharacters`、`string_concatenation_obfuscation`、`rm_rf_root`，加 `rm_rf_root_bare`）；`826cce0257`（2026-05-14）再 **−2 +1**。另一张：gemini-cli `562f0361f`（2026-09-25）*"fix(core): remove invalid diff.external override (#29467)"* | GitHub API 一手 |
| §6 RQ4 计数基础对照（0 / 65） | 本语料里九个检查文件的全部 65 个提交，**无一进入服务商身份口径的计数**；两套仪器在同一个文件上会读出相反的方向 | 本项目内部测量 |
| §7 二十一份覆盖定义 | 取样框 = 危险族 A（13 份）+ B（8 份）。**枚举字面量 11 / 通用规则 4 / 混合 3 / 委派外部权威 3。** 11/21 ≈ 52%；**两个族各自都至少有一个 harness 用通用规则守住 → 「只能枚举」为假。** 另记一份 E 族的通用式实例（opencode 把 shell 命令交给真正的语法分析器，`UnverifiableError` 逐字 *"Portable shell scanner cannot analyze command: {reason}. ... rewrite it without eval or other dynamic execution."*），未计入上表 | 源码一手 |
| §7 gemini-cli 的反例（空格 ≠ 缺席） | `packages/core/src/utils/fetch.ts:425-450` 文档注释逐条列出地址段（RFC1918 三段、`127.0.0.0/8`、`::1`、`169.254.0.0/16`、`fe80::/10`、`100.64.0.0/10`、`198.18.0.0/15`、`fc00::/7`、`::ffff:x.x.x.x`）+ 三个内部顶级域后缀，并逐字 *"Multi-IP resolution: rejects if ANY resolved address is private or reserved"* 与 *"Fails closed on resolution errors or timeouts"*。**非测试代码里一个 metadata 字面地址都没有；`169.254.169.254` 只出现在它的测试里作为该段的代表。** | 源码一手 |
| §7 关键词判定不可靠的两例 | qwen-code `acp-integration/acpAgent.ts` 对 `conflict` 有 10 处命中，**一处都不是文件内容的后来者检查** —— 全为 `goal_conflict`、`session_writer_conflict`、`case_conflict`、`session_id_conflict`、`message_groups_conflict`；该文件 `fingerprint` 零命中。aider `aider/special.py` 的 154 项「重要文件」清单是**往上下文里塞文件**用的，不是读取检查 | 源码一手 |
| §7 外部现象面三级抽样框 | 第一级：5 个恢复裸词（`"checkpoint"`/`"/undo"`/`"rewind"`/`"restore"`/`"revert"`）× 12 仓库 = 60 格全跑完，**单格最高 7,840，不可用作分母**。第二级：5 恢复词 × 5 损害短语（`"data loss"`/`"lost my"`/`"deleted my"`/`uncommitted`/`wiped`）× 8 个有恢复路径的仓库 = **200 格全跑完，去重 914 条唯一 issue**。第三级：标题同时含恢复词与损害词 → **37 条**；其中 **23 条**标题即表明恢复动作是损害施事者。**结案分布：9 completed / 8 not_planned / 6 open。** 正文已读 7 条；**1 条经读正文改判出分母**（`gemini-cli#22649`：实为模型自己在 shell 里跑了破坏性 `git checkout`，属执行前的检查那一列）；**其余 16 条只到标题层，不得当已确认行** | GitHub API 一手 |
| §7 最严重那一条 | `anomalyco/opencode#53560`（2026-10-06 开，2026-10-11 **closed / not_planned**）：*"User tried /undo ... 227 files were changed. User tried /restore and that changed 15,232 files overwriting entire projects and destroying work across entire monorepo."*；*"despite the affected conversation having zero recorded file-change patches"*；*"I had substantial uncommitted work created through other tools and Codex sessions."*；自陈 *"I am not claiming one keypress caused nine restores"* | GitHub API 一手，正文已读 |
| §2 跨会话那条（版本漂移） | `anomalyco/opencode#54026`（2026-10-08，**open**，版本 2.0.23）：*"Reverting a message restores the entire shared working tree to the snapshot taken at that message, silently discarding uncommitted changes made by other sessions."*；*"Six files unrelated to the reverted message were overwritten ... and a test file was deleted. No warning was shown."*；自陈 *"Session B is a plan session; every assistant reply in it is `agent=plan`, and no `edit`/`write` tool appears in its stored messages"*。⚠️ **在本轮克隆 HEAD 上 `SessionRevert.plan` 已按每条消息的 `message.snapshot.files` 构造恢复映射** | GitHub API 一手 + 源码一手 |
| §3 goose 两项清单的时间线（兄弟路径素材，**不得当新发现**） | `33a976cfe3`（2026-07-23，标题逐字 *"Merge commit from fork"*）新建 `git_command()`，7 文件 +147/−20，含 `tests/git_command_security.rs` +85；函数内恰好 2 个 `-c`。`3fbea00fd4`（2026-09-28）标题逐字 *"fix(security): remediate GHSA-6mg9-3cvh-9939 (#12537)"*，**仅 2 文件**（三个调用点各加 `--no-ext-diff` + 测试 +57），**`subprocess.rs` 未被触及**，间隔 **67 天**。逐提交追 `-c` 计数：`33a976cfe`=2 → `bc6804922`=2 → 随 `6e2a515e6`(2026-11-19) 迁至 `crates/oi-kit-agent/src/subprocess.rs`，仍 =2。HEAD 全仓库 `--no-ext-diff` 仅 `crates/goose/tests/git_command_security.rs:135` 一处，且为测试自构造。⚠️ `GHSA-6mg9-3cvh-9939` 在 repo 与 global advisory API 均 404 | diff / 源码一手；公告**未核实** |
| §7 结论能推到多远（两层语料） | litellm `litellm/litellm_core_utils/url_utils.py`（552 行）文件头逐字 *"validate_url() resolves DNS once, validates all IPs, and rewrites the [URL to the resolved IP]"*；`litellm/__init__.py:331-332` `user_url_allowed_hosts`、`provider_url_destination_allowed_hosts` 与 `rust/crates/config/src/settings.rs:234` `mcp_allowed_hosts` **出厂为空 `[]`/`None`**；`enterprise_hooks/banned_keywords.py:27-62` 与 `blocked_user_list.py` **出厂无**。⚠️ **不得混讲**：`litellm/utils.py` 一个文件里有 71 个互不相同的 `custom_llm_provider == "…"` 与 151 个 `LlmProviders.X` 引用 —— **那是兼容性分派，不是执行前的检查**。browser-use `browser_use/domains.py`（475 行）：`canonical_host()` 按 WHATWG/UTS46 归一化（IDNA2008 punycode、`inet_aton`、去尾点），`parse_url()` 剥 C0 控制字符、http(s) 下反斜杠当斜杠；厂商写死的只有 `ALWAYS_ALLOWED` 4 项与 `NO_HOST_ALLOWED`/`WEB` 各 2 项，`allowed_domains`/`prohibited_domains` 由使用者填；文件头逐字 *"A guard for an aligned model, not a sandbox: subresources (fetch, images, iframes) are not filtered, and the REPL's own Python networking is not the browser."* skyvern `skyvern/config.py:448` `BLOCKED_HOSTS: list[str] = ["localhost"]` —— 出厂恰好 1 项，`utils/url_validators.py:294-342` + `utils/pinned_transport.py` 为通用谓词 + 解析后锁定。**完成阅读的三个仓库出厂字面清单分别是 0 / 8 / 1 项；三者主判断都是通用规则，其中两者带「解析后锁定」。三个仓库不构成分布证据。** browser-use 另有一处对**自身**损坏状态的保全：`browser_use/auth.py:292` `set_aside_corrupt_store()`，递增后缀循环，注释逐字 *"an earlier corrupt store may hold the only copy of a key: keep it"* | 源码一手 |
| §7 浏览器那一层未找到 | browser-use：`\bundo\b|rollback|revert|compensat` 搜全部 `*.py`，非测试代码 3 处命中全为无关（模型定价注释、stderr/协议注释、遥测配置快照）；`irreversible|destructive|not reversible|cannot be undone|require.*confirm|human.in.the.loop|sensitive.*action` 搜 `browser_use/` **零命中**。stagehand `packages/protocol/schemas.ts:262` 的 `LLMToolAnnotationsSchema` 含 `destructiveHint`，**全仓库只有这一处声明，未找到任何读取它并据此拦阻的地方（召回率未知）**。open-interpreter 克隆内含 `codex-rs/` Rust 树（11,049 文件），**身份存疑，已排除** | 源码一手 |
| 备查：一个安全机制打开会关掉恢复（不服务正文任何一句） | qwen-code `getFileCheckpointingEnabled() { return !this.shellExecutionSandbox && this.fileCheckpointingEnabled }`，`enableFileCheckpointing()` 在 sandbox 下直接 throw。🔒 **仅内部留存；正文只抽象描述其结构性质** | 源码一手 |
| §6 RQ4 防混讲（服务商身份口径） | qwen-code `packages/core/src/models/model-catalog-refresh.ts:54-66` `MODELS_DEV_PROVIDERS` = 11 个字面 provider 名（`:180-182` 另加 `provider === 'thinkingmachines'`，注释逐字 "included for issue #8558"）。**这是数据来源信任，不是执行前的检查** | 源码一手 |

### C. 外部文献：标识与阅读层级

🔑 **逐字引文一律以 `PAPER1-guards-and-remediation-appendix-quotes.md` 为准** —— 那份索引中英两版共用，是唯一权威版本（含三条引用纪律：恢复机制普查的第四格、重放缺口 3% 的正确写法、2611.40089 那句引文不得用在哪里）。本表只给标识与层级。

| 工作 | 标识 | 阅读层级 |
|---|---|---|
| Weng et al., *When Code Becomes an LLM Call* | arXiv **2610.24545**v1（Weng, Wang, Feng, Cheng, Liu, Shen, **He Ye (UCL)**, **Federica Sarro (UCL)**, Xie (SMU)） | **全文**（14,686 词） |
| *HarnessSecurity-Bench* | arXiv **2610.07639**v2（Zhu et al.；v1/v2 关键数字已比对一致） | **全文 v2**（15,675 词） |
| *One Goal, Many Commands*（ShellSieve），Chen & Lin | arXiv **2606.15549**v2 | **全文** |
| *Losing and Reclaiming Control*（T. Yan） | arXiv **2611.40089**v1 | **全文**（附录 A 事件表未读） |
| 恢复机制普查（Hapuarachchi） | arXiv **2611.27090**v1 | **全文** |
| *Can You Undo It? Reversibility Classes for AI Agent Actions*（Waghmare & Sufi） | arXiv **2611.22075**v1（Two Much Labs，**research preprint**） | **全文**（含附录全表 A1–A14） |
| *UndoBench* | arXiv **2610.05622**v1 | **全文**（含 Limitations / Ethics / 附录 A–N） |
| *Cleaning an Agent's History Hurts When the World Still Holds the Error* | arXiv **2611.14654**v1 | **全文** |
| *StateWise* | arXiv **2610.05241**v1 | **全文** |
| *MCP Tool Poisoning in Agentic AI Frameworks* | arXiv **2611.03555**v2（AISec'26；doi 10.1145/3847352.3848107） | 抽读 |
| *MCPTox* | arXiv **2508.14925**v2 = **AAAI'26** vol 40 no 42 pp. 35811–35819，doi 10.1609/aaai.v40i42.40895 | **全文**（并用作者 artifact 复算 Table 2） |
| 越界动作测量（Qu et al.） | arXiv **2605.18583**v1 | **全文** |
| *The Balkanization of Execution-Security Research for AI Coding Agents*，Rashidi | arXiv **2607.05743**v1 | **全文** |
| ⭐ **Harness 设计受控实证**（*An Empirical Study of Harness Design for Coding Agents*） | arXiv **2609.20804** | **全文** |
| **重放缺口**（*The Replay Gap*） | arXiv **2608.08239** | **全文** |
| **MCP 仓库修复** | arXiv **2611.39113** | **全文**（此前列为阻塞项「仍未读正文」，本轮已解除） |
| （书目更正，与本篇相关） | — | — |

### D. 已撤回与不采用的做法（留着，免得重试）

1. **已撤回的仪器**：曾用 `grep` 回滚提交的 commit message 找「迁移/清理/损坏」，约 150 条命中抽查**全为假阳性**。结果变量是修复 PR 的 **diff** 内容，而 commit message 不产出这个变量 —— **仪器与对象都不对，记「未测」不记「否定」。**
2. **已撤回的记载**：「这类检查的写法随时间往手写条目退」—— 依据只有一个仓库的一张表（42 → 36），本轮按十二张表重测否掉（见 §6 RQ4）。
3. **不采用**：以 5 个恢复裸词 × 12 仓库作为计数基础（噪声过高，单格最高 7,840）—— 只能用作「检索面已覆盖」的声明。
4. **一次检索召回不足（如实记账）**：2609.20804 / 2608.08239 / 2611.39113 三篇在本项目全部文稿里原先命中 **0 次**，是在外部稿件提示下才补入的 —— **失败类型是检索召回不足**（与「零命中论证」是两种不同的错，补救办法不同）。其中 **2611.39113 不算漏检** —— 它早就在阻塞项清单上、写着「仍未读正文」，**失败类型是 backlog 没清**。
5. **留给下一轮的核对（本轮不猜）**：Rombaut 2026 的 harness design-space survey 与 Cao et al. 2026 的 cross-harness evaluation —— **必须核对那份综述有没有把防护层列进设计空间**。若它也排除了，§2 末那条 motivation 就从「一篇如此」变成「一条线如此」。
6. **⛔ 一条仍未裁决的范围变更（本篇唯一的待判项）**：Weng 等人（2610.24545，全文 14,686 词）占掉了 D7 原本的整个 framing —— 「守卫是一张清单 → 一个修复只能填上其中一格」正是他们的核心结果（40 系统 / 496 调用点）。取证阶段留下的残值是另一种主张（**上游文档确定边界的危险族上，十二个 harness 守住的集合两两不等**），当时的记录明确写着：

   > ⛔ 「D7 减去 Weng」是「更好的主张」还是「禁止的收窄」，**必须三方共判 —— 我有把它判成前者的动机，所以不该由我判。**

   **全仓检索确认：至今没有任何三方裁决记录。**

   **支持「是更好的主张」的三点**（取证阶段记下，已核）：分母由上游文档外部穷举，不靠我们的检索面；不依赖模型（Weng 自陈其 trigger test *"show that a mechanism can trigger, not how often"*）；结论可被厂商文档反驳，可证伪性落在文档上而不是落在一个由模型反推的契约上。
   **一项此后新增的构造事实**（承重的是这一条，不是词频）：Weng 的分析单位是**一处调用点**，结果变量是该调用点**调用前后**的期望契约与实现契约是否相符（二元），参照系是由模型反推、再经人工核验的规范性重构。这三样合起来**没有「破坏性写入已经发生之后」这个位置** —— 一个调用点在它自己那一次调用的前后窗口里取值，而补救发生在那个窗口之外。所以本篇 §6 RQ2 后来改成的那个结果变量（**同一条路径内三处答案之间的差**）在他们的设计里取不到值，不是取了零。
   **旁证，不承重**：`snapshot` / `undo` / `rollback` / `revert` 在取证记录里标为「Weng 全文命中 0 次」。⚠️ 但该记录的层级写的是「全文（14,686 词；§3、§4.2–4.4、§5、§6 **全部逐字读过**）」—— **逐字读过的是列出的那几节，检索是否覆盖了全部提取文本，记录没有说**。按本篇附录第 7 条，词频命中数只能当附录旁证，**不得用来支撑缺口**；此处照该条办理，并按 `10-literature/bibliography-corrections-2026-12-12.md` 第七条加上限定：**这次检索所及，召回未知**。
   **不利的一面**：残值确实显著小于 D7 原本的写法，而「被质疑之后把问题削小」正是本项目第一条硬规矩禁止的动作。

   **处置**：本待判项**不进正文**（正文 §4 已用构造论证正面处理 Weng，✓/✗ 表里它是 ✓✓✗✗✗✗✗✗），但在动手之前必须有裁决。**裁决标准按本项目规矩：改出来的那个问题必须更好，而且好到跟已经发表的同类工作相当。**

7. **缺口论证形式**：对外部文献的词频零命中**全部降为附录旁证**，正文任何一处不得引用它来支撑缺口。词频零命中能证明的只是「这篇没用这个词讨论问题」，不是「这个问题没被回答」。§4 用的是构造论证（分析单位 / 结果变量 / 参照 / 计数基础）。

### E. 仍待取得

- 危险族 A 的全集枚举规则写成可复核的手册；十二个仓库里所有空格的人工复核。
- A1 调用点的穷举编码与双人标注；外部现象面剩余 16 条候选读正文；23 条里 9 条 completed 的修复 diff（判定修法是「加保护」还是「改成拒绝恢复」—— 已一手记到至少一例是后者）。
- aider / Roo-Code / continue 的主开发分支查证；cline / kilocode 的 VS Code 侧恢复路径；goose / crush / continue / OpenHands 是否在别处有文件级恢复；codex 的 `refs/` 层是否另有工作树恢复路径。
- 2611.40089 的附录 A 事件表（E001–E030）；stagehand 的 `destructiveHint` 是否在别处被读取。
- 按词表缺口补检索词（`/undo`、`checkpoint`、`snapshot`、`restore`、`revert` 裸词 + aider 专属词 + 非英文词），重算那两个计数基础。
- 已 clone 未查：ollama、Portkey gateway、langchain、stagehand、open-interpreter；完全未取：Sourcegraph amp、Factory droid、Zed 的 agent、GitHub Copilot CLI、plandex，以及 Python 侧 agent framework（crewAI、langroid、agno、PraisonAI、autogen、smolagents、letta）。

**以上全部是待办，不是边界** —— 按本项目硬规则，数据量与未做完的工作都不能用来否定一个方向。
</content>

### F. §7 逐列测量细则（从正文移来）

第一列：对每个边界可从上游官方文档枚举的危险族，列出每个 harness 压住的条目集合，报两两差集。第二列：读恢复路径上的存快照点，把触发条件分成「一张工具名清单」与「按发生了一次写判断」，并**把存快照的范围与时机分开记** —— 用影子 git、提交时整树暂存的那几个范围是结构性的，而**时机仍是一张清单**（一轮只跑 shell 就一次快照都不会发生）；混在一起会把结论说过头，这个区分本身要写进手册。再把恢复的可用性写成一个对配置的合取式，数其中多少项不是性能约束。第三列：穷举恢复原语的非测试调用点，逐个读有没有对「快照之后新做的工作」的保护、取哪一种策略（**三分法沿用已发表的那三种，不声称是我们的构造**），并记三件会改变判定的事：那个判断是拒绝的理由还是覆盖的触发条件、预先存档的范围与销毁范围是不是按同一份配置算的、检查与执行之间有没有竞态处理。第三列还记**对话层与文件层能不能停在不同的点**：刻意暴露、构造必然（只回退会话）、还是**失败落差**（前一层已落地、后一层失败后返回；或所谓「预览」实际执行了文件恢复却不回退对话），以及落差有没有告知用户。

**另记（第二列）**：把恢复的可用性写成一个对配置的合取式，数其中多少项不是性能约束。
**另记（§7「结论能推到多远」的逐仓库实况，从正文移来）**：十二个仓库是便利样本；那两层语料各只读完一个与两到三个，**足以排除「任何给模型发工具的软件都这样」与「这是 shell 这一族的特性」两条反驳，远不足以支持任何关于那两层软件的分布陈述**。结果是两面的：litellm 的出口检查是一条通用规则，而它真正按清单工作的那几处**出厂全是空的、名单由使用者填**；browser-use 的匹配器讲究，但它比对的域名清单**也是使用者填的**。于是得到的不是「现象普遍」，而是一个更有用的边界：**厂商在源码里写死一张短清单的那种形态，集中在必须在没有任何使用者配置的情况下当场做决定的那一层。** browser-use 的维护者在那段导航检查的文件开头逐字写明它是 *"A guard for an aligned model, not a sandbox"*（给一个对齐了的模型用的检查，不是沙箱）—— **检查的适用前提被维护者写成了对模型的假设。**

**另记（§2 移来的一条阴性证据的正面形态）**：本语料里对「快照之后新做的工作」保护得最严的那个 harness（aider，三道拒绝），恰恰是捕获能力最弱的那个 —— 没有影子仓库、不存未跟踪文件，能撤销的只有它自己提交过的那些。它那三道拒绝正好对上 2611.22075 为「可恢复」这一类写下的三个前提（有记录下来的状态、有执行恢复的权限、还没有被外部观测到），而那篇明说这三个前提的履行是部署方的事、它一个部署都没量过。**所以这件事的差别不在工程投入。**
