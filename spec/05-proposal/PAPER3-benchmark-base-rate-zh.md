# 筛过之后还剩谁：评测 AI 修 bug 的题库继承了一条入选规则，以及一个没人检查过的前提

那些用来评测「AI 能不能自己修 bug」的题库，入选规则是从传统软件研究里原样继承来的：这个 issue 必须以开发者提交的补丁收尾。随规则一起被继承的，是一个没人检查过的前提 —— 筛过之后剩下的那一部分，仍然代表原来那一堆问题。在 harness 加托管模型这类系统上这个前提可疑，因为它们的 bug 可以在仓库之外被解决：第三方改一次服务器，缺陷就不再触发，而仓库里一行代码都没动。本文要测那条规则在一个仓库的已关闭总体上留下多少，以及被它筛掉的那一侧长什么样。

## 1. 背景

要回答「AI 能不能自己修 bug」，这一行的做法是建一个题库（benchmark）：到真实仓库收一批 bug 报告，给每条人工写一个能触发那个失败的测试，让 AI 去改代码，再数它让多少条测试从失败变成通过。那个通过率就是今天被公开引用的「AI 修复能力」。

本文的研究对象是这个流程用在哪一类系统上。那类系统由两部分拼成：一层程序反复驱动一个模型做决策、再按模型的回答去调工具（文献里叫 LLM agent system），社区把那层程序叫 harness。harness 在仓库里，可以 checkout；模型由第三方托管，不在仓库里 —— 而模型也是实现的一部分，它决定调哪个工具、怎么解析结果、下一步做什么。

## 2. 研究问题

这类题库的入选规则，是从传统软件研究里原样继承来的：**这个 issue 必须是以开发者提交的补丁收尾的。** 继承它的理由写得很明白 —— 补丁可以当根因的真值 —— 而这条判据在传统软件上已被广泛使用。

一份 bug 报告是一纸契约：报告者写下环境与步骤，维护者照着走一遍，看到同样的行为。整条缺陷生命周期的工具链都长在这个契约上，而契约有一个从未被写出来的前提：实现是可以被命名的，而命名它就足以重建它。报告者写下 `v3.51.0`，维护者 checkout `v3.51.0`，两人手里是同一个程序。

这类系统在三处同时打破这个前提。模型不在仓库里，checkout 取不到。报告者能写下的是 `gpt-5` 这样一个不固定指向某个具体版本的名字 —— 九家第一方服务商里只有两家公布这种名字到带日期快照的映射，而某家文档逐字写着这种名字「总是指向最新的稳定模型」。而即使钉住了快照，输出仍不确定：已有工作在三个模型、两套 harness 上收了六万条运行轨迹，温度为零时单次运行的通过率估计标准差仍超过一个半百分点，另一份分叉实验更进一步 —— 温度为零的「确定性」本身取决于服务端配置。

**我们观察到的那件事是：那条入选规则不是一道中性的质量闸，而是一道与被研究系统的定义性属性相关的筛子。** 它要求 issue 以补丁收尾；而这类系统的 bug 恰恰可以在仓库之外被解决 —— 第三方改一次服务器，那个缺陷就不再触发，而仓库里一行代码都没动。于是「有补丁」这个条件系统性地偏向某一类 bug，筛过之后剩下的那一部分不是原来那一堆的随机样本，**而偏差方向可以预先说出来。**

随规则一起被继承的，是一个从没有人检查过的前提：**筛过之后剩下的那一部分，仍然代表原来那一堆问题。** 这个前提是否成立，决定了那些通过率在说什么，而它从未被量过。

## 3. 动机：一条 22 天后自己消失的报告

2026 年 1 月 17 日，一位用户给某个编程助手提了一条 bug 报告，写得很规范：插件类型、版本号 3.51.0、三条编号的复现步骤 —— 把「OpenAI 兼容」那类提供者指向 Venice.ai 的端点，填入模型 id `openai-gpt-52`，发任何请求都会收到 400。

三分钟后机器人贴出了根因，而且是对的：harness 在模型 id 里做子串匹配，发现含 `gpt-5` 就判定这是某家的推理模型，于是把系统提示的角色从 `system` 换成 `developer`；而 Venice 的 `openai-gpt-52` 恰好含这个子串，它的端点只认 `system`。两天后报告者自己补了一条更新：

> *"An update: I also raised this issue with Venice.ai, and they've added support for the `developer` role for those models. As a result, **you'll no longer be able to reproduce this specific issue** with these models on their completion endpoint."*
> （我也把这件事告知了 Venice.ai，他们给这些模型加上了 `developer` 角色支持，所以**你再也复现不出这个具体问题了**。）

2026 年 2 月 10 日，一位维护者关闭了它，状态记为「已完成」—— 而整条时间线零个关联修复 PR、零个交叉引用、零个相关提交。那个缺陷，把别人家的模型 id 当成自己家的，一行代码都没动。

这条报告在 22 天里走完了三件事。它在仓库之外被解决，解决它的是一家第三方改了自己的服务器。它的公开状态是「已完成」，而题库的入选规则要的是补丁 —— 两者在这里分开了。而最要紧的是，**复现不出来可以不是任何人的错**：报告者没写错，维护者没偷懒，那台机器就是不在了。最后这一点不是这一条报告的特性，而是一个关于世界的事实 —— 对一部分历史 issue，重建当时那个运行环境在结构上已经不可能。

同一类处置的形状在维护者自己的话里反复出现。一位编程助手的维护者写 *"I am unable to reproduce this issue. It is likely the model not working as intelligently as expected. Please try to reproduce with Claude 4"*，把「换一个模型再试」当成了复现指令。一个通用框架的维护者写 *"Unable to reproduce this issue now. It seems like the underlying issue was resolved at some point"* —— 没有主语，没有提交。还有一位在给出「我复现不出来」时写明了他怎么试的：用内置的 openai 提供者指向 *"a local HTTP fixture, not a live model"*，也就是说他跑的那个系统里没有模型。而一个仓库的 bug 模板在最上面用粗体写着 *"All bug reports must be reproducible using Claude Sonnet 4.5"* —— 它把项目的复现门槛明确绑在一个模型上，而绑的是一个不固定指向某个具体版本的名字。

这些人知道模型是实现的一部分，散文里说得很清楚；但他们能写进表格、标签和状态字段的东西，一个都表达不了这件事。

**那条入选规则在总体上留下多少，至今没有任何测量，包括我们的。** 一次先导取证确认了这几个量在公开数据上取得到、成本可接受，并暴露出自动判据的召回远低于人工复核；做法与结果见另一份先导报告。

## 4. 相关工作对比

### 4.1 ✓/✗ 对比表

列是对本文这个问题真正要紧的能力。最后一行是本研究将要测什么。

| 相关工作 | 对象是这类系统 | 看已关闭的 issue | 量「复现不出来」的占比 | **量入选规则筛掉了多少** | 看报告能不能固定实现 | 区分「已关闭」与「有补丁」 | 说得出从多少条里数 |
|---|---|---|---|---|---|---|---|
| 最近邻的那个题库（Rahardja 等） | ✓ | ✓ | ◐ | **✗** | ✗ | ✓ | ◐ |
| 自动化版本（Cheng 等） | ✓ | ✓ | ✗ | **✗** | ✗ | ✓ | ◐ |
| 多模型协作系统的 issue 研究（Rehman 等） | ◐ | ✓ | ◐ | **✗** | ✗ | ✗ | ✓ |
| 非可复现报告（Erfani Joorabchi 等，MSR 2014） | ✗ | ✓ | ✓ | **✗** | ◐ | ✗ | ✓ |
| 非可复现报告的因素（Rahman 等，EMSE 2022） | ✗ | ✓ | ✗ | **✗** | ◐ | ✗ | ✓ |
| 同样的输入有时过有时不过的测试（Luo 等 / Parry 等） | ✗ | ✗ | ✗ | **✗** | ✗ | ✗ | ✓ |
| 多源综述（把「外部状态/行为依赖」立为顶级一类） | ✗ | ✗ | ✗ | **✗** | ✗ | ✗ | ✗ |
| 评测中的随机性（Bjarnason 等） | ✗ | ✗ | ✗ | **✗** | ✗ | ✗ | ✓ |
| 模型切换后的重放有效性（Gonuguntla） | ✓ | ✗ | ✗ | **✗** | ✗ | ✗ | ✓ |
| 把托管 API 当版本依赖（立场论文） | ✗ | ✗ | ✗ | **✗** | ✗ | ✗ | ✗ |
| 某仓库安全标签报告的处置审计（Alkaslassy） | ✓ | ✓ | ✗ | **✗** | ✗ | ◐ | ✓ |
| 什么是对 AI 修复器好的报告（Khatib 等） | ✗ | ✓ | ✗ | **✗** | ◐ | ✗ | ✓ |
| AI 参与的报告的代价（Liu 等） | ✗ | ✓ | ✗ | **✗** | ✗ | ✗ | ✓ |
| MCP 修复题库的筛选账本 | ◐ | ✓ | ✗ | **◐** | ✗ | ✓ | ✓ |
| **本研究（我们将要测什么）** | **✓** | **✓** | **✓** | **✓** | **✓** | **✓** | **✓** |

**◐ 的逐条解释。** *最近邻「量占比」*：它报出 50/201，但那是在已经通过入选规则的那些里面算出来的，而被筛掉的 151 条从未被分摊到它自己给的四条原因上。*最近邻与自动化版本「说得出从多少条里数」*：它们说得出手里有多少条候选，却说不出这些候选是从仓库已关闭总体里的多少条筛出来的。*多模型协作「对象」*：判据与本研究部分重叠；*它的「量占比」*：那个 27/128 在「启示」一节，是已筛过的未解决子集上的人工计数，不是它三个研究问题里的任何一个，也没有区间。*两篇非可复现报告研究「报告能否固定实现」*：它们问报告信息够不够复现，但在它们的语料上「版本」这一栏有效，所以这个问题不会出现。*处置审计「区分已关闭与有补丁」*：它看关闭机制、问公开记录能否确立结局，但解释变量是自动化与热度，且只有一个仓库、一种标签。*Khatib 等「报告能否固定实现」*：它量报告里哪些特征能提高修复成功率（含复现脚本），但对象是传统仓库，那里「版本」一栏本来有效。*MCP 修复题库「对象」*：对象是 MCP 服务端与客户端，与本研究的判据部分重叠；*它的「量入选规则筛掉了多少」*：它逐级报了自己的筛选账本（13,875 → 60），这是本表里唯一不是 ✗ 的一格 —— 但它两次自陈 *does not estimate the frequency*，报的是自己语料的构成过程，不是那条规则在总体上留下多少。

第四列是十四篇相关工作里十三个 ✗ 加一个 ◐。这一列之所以空，有一个构造上的原因，下面按线说明。

### 4.2 可执行的 agent issue 题库

最近邻那份工作从 18 个这类系统收了 201 条真实 issue，投入约五百人时逐条重建触发失败的测试，留下 50 条。它的**分析单位**是一条已经以开发者提交的补丁关闭的 issue，**结果变量**是「调查者能不能重建一个触发失败的测试」，**参照系**是那个补丁本身加一道重复三次的剔除校验。它甚至逐字写下了本研究的前提：复现失败的原因之二是 *"External resources (e.g., agent-invoked tools, dependent libraries, or LLM providers) may have changed since the issue was reported, making it impossible to reproduce the same failure"*。同一条线上的自动化版本把复现自动化了，造出一个两百条的活基准；它自己把「相同输入可能产生不同输出」与「提供者、工具与资源频繁变化」列为这类系统的首要特征，然后在模型客户端边界打桩以构造可复现性。

**存在性、那个带数的比例（50/201）、本文的核心假设本身、以及自动复现，都是这条线已有的成果，本文直接引用。差异在一个轴上：分析单位。** 它那 50/201 是在已经满足「有补丁」这个条件的那些里面算出来的，它从未取过仓库的已关闭总体；而那两道入选过滤器（关闭原因为已完成、至少一个关联 PR 合入）在第一步就丢掉了本研究的人群。**我们量的正是那条条件在总体上留下多少，以及被它丢掉的那一侧长什么样。**

### 4.3 非可复现 bug 报告

这条线上的两篇是两篇，不得合并引用。MSR 2014 那份工作的**分析单位**是一条 bug 报告，从 188,319 条里数出非可复现报告占 17%（各仓库 4%–28%）并给出六类原因，**参照系是 Bugzilla 的 `WORKSFORME` 解决状态字段** —— 一个由分诊者填写的结构化判决，可以直接查。EMSE 2022（1,600 → 576 条）的**结果变量**是 11 个因素，**参照系**是研究者人工归因加开发者验证。

**「复现不出来的占比」这个量属于这条线，本文引用它而不重测。差异在参照系这个轴上**：GitHub 没有 `WORKSFORME` 这种字段，它的关闭原因只有 completed / not_planned / duplicate，一个都不表达复现判断。**所以我们问的是另一个问题 —— 在一个没有这种字段的生态里，一个「已关闭」状态还证明了什么。**

### 4.4 这类系统的 issue 研究

拿着最大 issue 规模的那份工作在 21 个开源多模型协作系统上收了 22,848 条已关闭 issue、筛到 944 条做三套分类法，**参照系**是两位编码者的人工分类。它的三个研究问题没有一个是关于可复现性的；它给的那个数（128 条未解决的 issue 里 27 条涉及复现困难）出现在「启示」一节，是一个已筛子集上的人工计数，不是它的结果变量，也没有区间。**它把这件事明写留给了别人 —— 列为启示第六条并写进结论段。我们接的正是它留下的那一条。**

### 4.5 不确定性与托管模型的漂移

一份分叉实验把真实运行切开、重建环境、换一个模型接着跑，分叉后 61%–94% 的动作被重写，重放状态仍然有效的比例在 early-swap 那一臂约 3%、在全部 swap 臂是 3%–39%；最锋利的一句是 *"batched FP8 serving is not a deterministic oracle, so even same-model replay carries irreducible noise on some stacks."*（批量 FP8 服务不是一个确定的神谕，所以在某些服务栈上连同模型重放也带着不可消除的噪声。）这句的适用范围由它自己划定：FP8 侧是 4B、AWQ 侧是 14B，两个变量同时变，所以那是 *"between deployment configurations, not pure model scales"*。另有一篇立场论文系统论证过托管 API 会在版本号不变时漂移，加两份一手测量。

**这类系统的不确定性与托管服务的漂移都已被量过，本文当既成事实引用，只测它们在 issue 记录上的后果。** 同一篇分叉实验还替我们省掉一次自证：*"across 11,702 replayed actions in 708 branches, 99.99% of return codes match and 707/708 branches reconstruct exactly"* —— **环境层的重放是可靠的，所以风险点在模型侧，不在容器重建。**

### 4.6 题库的筛选账本

一份 MCP 修复题库逐级报了自己的筛选账本（13,875 → 60，13 个中间步骤加一份替换账本），并两次自陈 *"describes the composition of MCP-RepairBench and does not estimate the frequency of these repairs in MCP repositories"*；它另报出 452 个相关的已关闭 issue 里 220 条（48.7%）能验证到修复。**报筛选过程这件事属于它。我们量的是另一件 —— 筛掉的那一部分与留下的那一部分在总体上各占多大，也正是它明说自己不做的事。它那个 48.7% 的判据（能验证到修复）比我们的（已完成 + 合入 PR）宽，两者不可直接相比，而这恰好说明这个量对判据很敏感，所以判据要事先写死。**

### 4.7 同样的输入有时过有时不过的测试

这条线最拥挤，而区别站在定义上。五份全文逐字核过它的构件：「相对于**一个给定的软件版本**」「尽管执行的是**未被改动的代码**」「**同一版本的被测代码**」。**它要求存在一个可被握住的实现版本，而那正是本研究对象上不存在的东西，所以那个判别标准在这里没有定义。** 根因一侧也对得上：它对外部不确定性的标准处方是把外部那一侧换成桩，而对这类系统这等于删掉被测行为 —— §3 那条维护者自陈就是这个处方在真实分诊里执行了一次的样子。这条线上有一个例外：一份多源综述把「外部状态/行为依赖」立为顶级一类，另有一条访谈证据（一位开发者说他做的命令行工具包装不同提供者的包，「总是有随机的变化」）。那是一个表格行加三句散文，没有普遍度数字。**所以这一类是被命名了而从未被量过，而把它量出来正是本文要做的事。**

### 4.8 三份相邻但轴不同的

一份问「什么样的 bug 报告对 AI 修复 agent 是好的」，**分析单位**是一条传统仓库 issue 配一次 agent 运行（433 条 issue × 87 个 agent），**参照系**是 SWE-bench Verified 的金标补丁，结论是复现脚本与定位线索显著提高解决率。**轴正交，而它反向加强本研究的动机：这一行刚刚量出复现脚本最有用，而对这类系统的 bug 恰恰写不出来。** 一份研究 AI 作为报告者的影响，在 101 个项目的 120,918 条报告上量出维护者拒掉 23.53% 的 AI 生成复现器、对照组 5.14% —— **轴是「谁写的报告」，不是「被报告的系统是什么」。** 还有一份独立研究者的预印本审计了某一个仓库里带安全标签的报告（3,267 条里分层抽 120 条，**参照系是公开记录本身**），报出 70 条被自动化关闭且无公开处置记录、81 条结局含糊，并明文把受控复现与跨仓库结局研究留待将来 —— **它与我们在「行政性关闭遮蔽了解决」这一点上重叠，而它留待将来的那两件正是我们要做的；参照系也不同** —— 以公开记录为参照系能报出「没有公开处置记录」，报不出「那个判断没有被做出」，因为在那个参照系里，记录里缺一条与没人做过那个判断是同一个样子；分辨这两者要人工读，还要一臂判断确实被写下来的语料作校准。

以上是本次检索与全文阅读所及的相关工作，覆盖只能读作「本次检索所及」，召回率未知。每一篇的逐字证据、来源与阅读层级见文末附录。

## 5. 研究缺口

这个领域持有的假设是：一份 bug 报告所命名的环境，是可以被重建的。这个假设支撑的不只是复现这一个动作，而是整条工具链，以及最要紧的一条 —— 把「关闭」读作「解决」。在这类系统上它不成立，于是两个方向的推断同时失效：没复现出来不等于缺陷不存在；复现不出来了也不等于缺陷被修好了。而 issue 追踪器只有一组状态字段，它们把这两种情形写成同一个词。

**这个缺口靠多测一些关不掉。** 把每条线拿什么当真值摆在一起 —— 一个补丁、一次在模型客户端边界的打桩、一个 Bugzilla 字段 —— 这三样在本研究要数的那一堆上分别是：**不存在**，因为我们要数的正是没有补丁就被关掉的那些；**等于把被测行为本身删掉**，因为把模型换成固件之后剩下的只有解析器；**在 GitHub 上没有对应字段**，因为那三种关闭原因一个都不表达复现判断。三扇门逐一关上，剩下的只有一条路：换分析单位，从「已经通过规则的那些」换到「仓库的已关闭总体」。

落到四类缺口上，主干是**第四类：现有信息与所问问题不匹配**。最近邻的计数从那道入选规则之后才开始 —— 它自选的候选已经全部通过了补丁过滤器，所以「那条规则在总体上留下多少」不在它的分析单位里。这不是它少算了一位，是它的构造里没有这个位置。同一类的另外三个形态是仪器（Bugzilla 的那个字段搬不过来）、分类格子（两套原因分类法在各自语料上归纳出的格子里没有「那个实现变了而旧的已不存在」这一格）、以及判别标准（「同样的输入有时过有时不过」要求一个被钉住的版本）。**第四类只能靠换分析单位关掉，扩大覆盖关不掉它。**

**第二类也在场：信息存在偏差，而偏差方向可以预先说出来。** 两道题库入选判据都与被研究系统的定义性属性相关 —— 一道要求有补丁，一道要求失败在模型被打桩掉之后仍稳定重现。所以留下的那一小块不是随机样本，而在今天的报告方式里，关于 AI 修复能力的结论与关于这两道判据的结论分不开。**第一类同样在场**：「外部状态/行为依赖」已被命名而从未被量过。

区分第一类与第四类有一个可检验的判别法，而它同时回答了「你只是把别人的四个要点换算成了百分比」这条反驳。如果这真的只是换算，那么从最近邻那篇里就该能把我们要测的那个量推出来。推不出来 —— 它从未取过仓库的已关闭总体。**把它的 201 条扩到 2,010 条，那个比例仍然不会出现**：扩大覆盖能关掉的是第一类，这里要换的是分析单位。

### 回答它会改变什么

那条线上已经有工作在用这些题库下得出「这类系统自己的 bug，AI 只能解决其中 0.67%–4.67%」这样的结论。这个百分比是在两道筛选之后剩下的那一小块上得到的，而第一道规则在总体上留下多少此前从未被量过 —— 它在那条流水线上是前提，不是变量。

这一问的后果是：**被改变的不是那个数字的值，而是它能支持的推论范围。**

- 筛过之后还剩的那一部分跟原产地差不多 ⇒ 「0.67%–4.67%」是一个关于**「AI 修复能力」**的陈述；
- 它只有原产地的一半 ⇒ 同一个数字**同时**是一个关于**「入选规则」**的陈述 —— **而今天这两者分不开。**

这个后果不取决于我们手上有什么数字，只取决于那两个分支哪一个是真的 —— 而今天没有人知道，因为那个量从来没有在总体上被量过。当两道筛选规则都与被研究系统的定义性属性相关时，那个 0.67%–4.67% 能推广到什么范围就是一个未被回答的问题，而回答它必须先把第一道规则在总体上留下多少量出来。

第二个被点名的是一个实践：把 GitHub 上的「已关闭」读作「已解决」。在这类仓库上，一个自动关闭不活跃 issue 的机器人会把大量 issue 关掉，而那个计时器不携带任何「能不能复现」的信息 —— 它可能已经替掉了那个本该由人做出的判断。任何把「已关闭」当「已解决」来统计的做法，在这类仓库上统计到的就可能是那个计时器。要检验它，必须先分辨「判断不存在」与「判断没被记录」。

## 6. 研究问题

入选规则把「以补丁收尾」当成缺陷为真且已被解决的凭据，所以第一件要查的是这张凭据在这类仓库上实际证明了什么（RQ1）。如果复现判断多数不在记录里，这个结果有两个互不相容的读法：没人去做那个判断，于是缺的只是一条记录，那条规则仍然是一道中性的质量闸；或者那个判断根本取不到，因为报告从一开始就没携带能把那次失败重新建立起来的东西 —— 分辨这两个读法就是 RQ2 要做的事。只有后一个成立，「有补丁」才从一道质量闸变成一道与被研究系统的定义性属性对齐的筛子，它留下多少、丢掉的那一侧长什么样才成为承重的量（RQ3）。RQ4 拆的是替代解释：RQ1 与 RQ3 都是跨臂比较，而两臂的差距可以由自动关闭机器人、issue 类型构成、分诊文化中的任何一个单独造出来。**「那条入选规则是一道与被研究系统的定义性属性相关的筛子」要成立，差距的来源就必须钉在系统这一类上，而不是钉在仓库的行政习惯上 —— 这正是 RQ4 要分开的两样东西。**

**RQ1：那条入选规则把「以补丁收尾」当真值；在这类系统的仓库里，一个「已关闭」的状态实际上证明了什么？具体地 —— 那个复现判断是不存在，还是存在但没被记录？**
在两臂各自的分层样本上人工编码处置理由，分出「做出了判断并写下来」「做出了判断但没写」「没有做出判断」「由自动计时器关闭」四种，并据此估计每一臂的召回。
**如果它为假，数据会长这样**：人工编码得到的判断占比与自动仪器一致，也就是召回接近 1；那么「判断被记录下来的比例」就等于「判断被做出的比例」，本问退化为一个计数问题。

**RQ2：一份关于这类系统的报告要携带什么，那个失败才可能在之后被重新建立？而项目自己要求的字段离那个集合有多远？**
仓库一级读每个项目的 bug 模板，列出它要求的字段；报告一级抽出模型标识并按能否解析到一个固定快照二分；再去验证有了这些字段是不是真的能重建 —— 这一半要靠实际跑起来才能答。
**如果它为假，数据会长这样**：多数报告给出带日期的快照与随机性参数，而照着它们跑能把那个失败重新建立起来；那么距离为零：这类系统的报告携带的东西足够重建那次失败。我们报这个阴性 —— 这条判决在动手之前就定下来了。

**RQ3：那条入选规则在总体上筛掉了多少，而它筛掉的那个多数在什么意义上与留下的不同？两个因子在同一组仓库上各是多少？**
在一个有定义的抽样框上按系统类型分层估计规则留下多少；在被筛掉的一侧分层抽样人工编码，分出「报告本身不足」「环境差异」「仓库内被顺带修掉」「在仓库外被解决」四类，并单独量第四类 —— 它在既有两套原因分类法里都没有格子。第二个因子同样要靠实际跑起来才能在同一组仓库上量出来。
**如果它为假，数据会长这样**：两边占比相同，这条从传统软件继承来的规则迁移无损；或者被筛掉的一侧与留下的一侧在问题类型上同分布，选择偏差无害。**两种都是数得出来的阴性，而它们同时确立那些已发表的通过率就是关于修复能力的陈述。这是整个方向的判决点，而这条判决在动手之前就定下来了。**

**RQ4：那个判断是被自动计时器替掉的，还是三个替代解释之一 —— 维护者更倾向不写判断就关、这类系统的 issue 更多是功能请求与使用问题、传统开发工具的分诊文化更明确地要求写下结论？**
按仓库有无自动关闭机器人分层，并按 issue 类型分层、人工编码处置理由。
**如果它为假，数据会长这样**：按 issue 类型分层后差距消失，或者在没有机器人的那一组里差距同样存在。

## 7. 研究设计

**抽样框。** 先用公开检索与判据筛定这类系统的总体，再在仓库一级按系统类型分层、按已关闭 issue 规模概率比例抽样，在 issue 一级于每个入选仓库的全部已关闭 issue 里随机抽。不用「最近 N 条」这类上限 —— 那个上限本身就是便利抽样，而且它让高流量仓库的窗口更短。对照臂（规模与语言可比的传统开发工具）与非这类系统的对照层（适配层与模型服务项目）按同一程序独立抽样；三层永远分开数、分开报。

**按系统类型分层是一个必须的设计决定。** 先导取证里跨类型的跨度接近四倍，而通用框架那一类与传统开发工具几乎相同 —— 所以任何结论都只能按类型陈述，不能按整类陈述。这件事有一个对我们不利的后果：最近邻那个题库的 18 个系统恰以通用框架为主，也就是跨类型里损失最轻的那一类，它的候选池受这条规则的损失比编程助手类轻。

**分析单位。** 一条已关闭 issue（RQ1、RQ3、RQ4）；一条写下了可识别模型标识的报告（RQ2 报告级）；一个仓库（RQ2 模板级）；一次复现尝试（RQ2 与 RQ3 的后半）。

**每一问怎么测。** 取数用 GraphQL：每条 issue 取标题、正文、创建与关闭时刻、关闭原因、前十个标签、最后三条评论，第二遍取关联 PR 判定有没有合入的修复。RQ1 与 RQ4 在已关闭 issue 上编码处置机制，并按机器人与 issue 类型分层；RQ2 在仓库一级读模板字段、在报告一级抽模型标识，再用复现尝试验证那些字段够不够；RQ3 在抽样框上估计规则留下多少，并在被筛掉的一侧编码四类归因。**人工编码在这里承重，原因在仪器上**：GitHub 的关闭原因只有 completed / not_planned / duplicate 三种，一个都不表达复现判断，所以这个判断只在有人恰好把它写进散文时才可见，而任何自动仪器都分辨不了「判断没做出来」与「判断做出来了但没写下来」。

**编码规则，在动手前定下并写进编码手册。** 处置判断以人工为准，自动仪器只作候选生成器。类目五个：做出判断并写下、做出判断未写下、未做出判断、由自动计时器关闭、以合入补丁收尾。入选规则按「关闭原因为已完成且至少一个关联 PR 被合入」实现，口径与最近邻那篇「以开发者提交的补丁收尾」相近但不相同，事先写明。模板一级的「能固定实现」判据是带日期的快照 id、随机性参数、随机种子，或明确索要快照名与发布日期。自动正则的扫描范围沿用先导里验证并修正过的那一版：处置判断只扫标签与最后三条评论，绝不扫 issue 正文 —— 正文含模板表头「Steps to reproduce」，扫它是纯词形假阳性；模型标识抽取只扫正文。手册在编码开始前固定，测完冻结。

**一致性与召回。** 每一臂各自抽分层样本，两人独立编码，报 Cohen's Kappa；并以人工编码为真值分别估计每一臂的召回率与精度。这是设计的一部分，不是一次事后检查：精度相当不能推出召回相当，所以两臂的召回估计出来之前，任何跨臂比较只能读作「记录下来的占比」。

**样本量依据（按先导观测的量级定，可改）。** 要把一个百分之二量级的占比的 95% 区间半宽压到 ±0.5 个百分点，每臂需要约 3,000 条；要在 ±2 个百分点内估计「规则留下多少」（量级在两成到四成），每臂约 2,300 条。人工编码不覆盖全样本，只覆盖分层子样本。

**复现实验。** 从被筛掉的一侧按处置机制与归因分层抽样，逐条做独立 checkout、按报告写下的步骤尝试重建并触发那个失败。抽样按分层规模比例加权，而且每层单独报 —— 各层极不均衡，等权会让最小的那层主导结论，而纯比例加权又会把最小那层压到个位数，所以用「每层下限 20 条 + 余下按比例分配」，汇总估计再按各层规模回权。工程约束：独立 checkout 放临时目录；运行前把 `XDG_CONFIG_HOME` / `XDG_DATA_HOME` / `XDG_CACHE_HOME` / `XDG_STATE_HOME` 四个变量全部指向临时目录，以免碰到开发者自己的配置；只用公开仓库；沙箱内、仅用于研究；不联系维护者、不在 issue 留言、不披露漏洞；不改动主项目实现或任何全局设置。我们自己构造的最小复现不写成「这是一个真实缺陷的复现」，玩具例子与变异体不计入复现成功。

**能跑成的只会是一个子集，而那个子集的大小本身就是一个结果。** 最近邻用约五百人时把 201 条做到 50 条，并把原因之二逐字写成外部资源可能在 issue 被报告之后已经改变，使得复现同一个失败成为不可能。所以我们把「尝试了多少条、跑成了多少条、跑不成的各自因为什么」连同比例一起报。有一件事不必再自证 —— 那份分叉实验已经标定过环境层的重放是可靠的，所以风险点在模型侧，不在容器重建。

**不在本研究范围内的四样**：复现的自动化；AI 修复能力本身的评测；私有渠道里发生了什么；模型行为漂移本身的直接测量 —— 已下线的那些模型版本在世界上不存在。

这是一项实证研究，设计会随编码推进而调整；**冻结的是动手前定下的判定规则与编码手册，不是结论。**

## 8. 预期贡献

以下是做完之后预期能新增的东西，会随研究进展调整。

1. **一个在已关闭总体上有定义的量**：那条入选规则留下多少，按系统类型分层，配有抽样框与区间。它今天在那条流水线上是一个前提而不是一个变量；做完之后它变成一个可报的量，而「那个已发表的 0.67%–4.67% 能推广到什么范围」随之从一个无法判断的问题变成一个可判断的问题。
2. **一个关于记录的结论**：在这类仓库上一个「已关闭」状态证明了什么 —— 分辨「复现判断不存在」与「判断存在但没被记录」，并附每一臂各自的召回估计与一致性系数，使跨臂比较第一次有意义。
3. **一个在既有两套原因分类法里没有格子的类别的分布**：「那个实现变了，而旧的那个在世界上已经不存在了」，具体形态是「在仓库外被解决」。今天它只有实例，做完之后它有分布。
4. **两个因子在同一组仓库上的联合测量**，第二个靠复现实验，把今天只能当量级的那个乘积换成一个有口径的数；并附「尝试了多少条、跑成了多少条、跑不成的各自因为什么」—— 那个跑不成的子集的大小本身就是一个结果。
5. **一份可重算的分析层与一份仪器记录**，含两轮精度检查与六条试过但不成立的做法（包括 `works for me` 在 GitHub 散文里的语义反转），使下一个人不必重犯。
6. **一条可检验的判别法**：把被引那篇的语料扩大十倍，我们这个量会不会出现？不会，就说明只能换分析单位，扩大覆盖关不掉它。

---

## 附录：证据索引

**正文每一处结论在这里对应到可核查的原始材料。全部数据取得于 2026-12-12。先导取证的抽样框、全部汇总量与仪器自查见独立报告 `../15-measurements/PAPER3-pilot-report.md`。**

### A·1 §3 的故事（全部一手）

| 正文位置 | 原始材料 |
|---|---|
| 报告正文与三条复现步骤 | `cline/cline` **#8714**，*"Cline injects incorrect role for specific OpenAI Compatible endpoint + model combination"*，Cline Version 3.51.0，`Provider/Model: openai-compatible:openai-gpt-52`，创建 2026-01-17T23:47:57Z |
| 机器人给出的根因 | 同 issue 第 2 条评论（`github-actions[bot]`，2026-01-17T23:50:35Z）：*"When Cline detects a model ID containing \"gpt-5\", it automatically switches to using the `developer` role instead of `system`"*，引代码 `["o1","o3","o4","gpt-5"].some((prefix) => modelId.includes(prefix))` |
| 报告者的原话 | 同 issue 第 3 条评论（`aiuax`，2026-01-19T20:00:04Z），正文已逐字引 |
| 关闭时无补丁 | 时间线 12 条事件：`closed` 2026-02-10T19:09:56Z by `ClineXDiego`，`state_reason = completed`；**零个 `cross-referenced`、零个关联 PR、零个 `referenced` 提交** |
| 「原样存活」不可核实 | HEAD `e75f316`（2026-12-11）为 monorepo；`src/core/api/providers/openai.ts` 不存在，`isReasoningModelFamily` 全树找不到 → 正文已写明不可核实 |
| 同形子串匹配仍在 | HEAD `apps/vscode/src/utils/model-utils.ts`：`return modelId.includes("gpt-5") \|\| modelId.includes("gpt5")` |
| 角色已成声明式字段 | HEAD `apps/vscode/src/shared/api.ts`：`systemRole?: "developer" \| "system"`；`sdk/packages/shared/src/llms/model-info.ts`：`systemRole: z.enum(["system","developer"]).optional()`。**记录中无任何事件把它与 #8714 连起来** |

### A·2 §3 的维护者自陈（全部一手逐字）

| 内容 | 来源与原文 |
|---|---|
| 把复现不出来归因给模型 | `cline/cline#5127`（`saoudrizwan`）：*"I am unable to reproduce this issue. It is likely the model not working as intelligently as expected. Please try to reproduce with Claude 4, and report back if you continue to run into this issue."* |
| 「模型的问题我们这边无法处理」 | `livekit/agents#2248`（`davidzhao`）：*"inconsistent behavior would be an issue with the model itself. we are unable to address that from our side..."* |
| 「某个时点被解决掉了」 | `microsoft/autogen#3615`（`peterychang`）：*"Unable to reproduce this issue now. It seems like the underlying issue was resolved at some point"* |
| 复现被条件化在提供者上 | `anomalyco/opencode#64598`（`rekram1-node`）：*"Closing this since it's running against an unofficial third-party Responses proxy ... Feel free to reopen if you can reproduce this against the official OpenAI provider."* |
| 复现时模型被换成固件 | `aaif-goose/goose#12661`（`A1exZabr`）：*"I used the built-in `openai` provider pointed at **a local HTTP fixture, not a live model**."* |
| 报告者因模型而自行关闭 | `deepset-ai/haystack#9408`（`poipoi-li`）：*"...i try other models in other machine but can not reproduce the behavior, so i close the issue."* |
| 复现门槛绑在一个不固定的名字上 | `cline/cline` `.github/ISSUE_TEMPLATE/bug_report.yml`：*"**Important:** All bug reports must be reproducible using Claude Sonnet 4.5. Cline uses complex prompts so less capable models may not work as expected."* |

### A·3 相关工作的一手逐字证据（节选）

| 工作 | 逐字 | 阅读层级 |
|---|---|---|
| **Rahardja et al., *Can Agents Fix Agent Issues?* / AgentIssue-Bench（arXiv 2505.20749v4）** | 入选判据第一条：*"(i) The issue has been closed with a developer-committed patch to address the issue, as patches can serve as ground truth for understanding root causes of agent issues"*；自陈：*"This criteria has been widely used in constructing high-quality issue resolution benchmarks for traditional software systems"*；18 个系统 / *"we first manually analyze 201 real-world agent issues"* / *"500 person-hours ... 50 agent issue resolution tasks"*；复现失败原因：*"(i) The nondeterminism of LLMs leads to unstable model outputs"*、*"(ii) External resources (e.g., agent-invoked tools, dependent libraries, or LLM providers) may have changed since the issue was reported, making it impossible to reproduce the same failure"*；「同样的输入有时过有时不过」的剔除校验：*"we repeat the previous two steps three times for each issue so as to eliminate the test flakiness."*；限制：*"the current benchmark size is limited..."*；解决率 **0.67%–4.67%**。**一手核实：被筛掉的 151 条从未被分摊到那四条原因上，只以「规模有限」出现在限制一节** | 全文 |
| **Cheng et al., *AgentBug-Smith*（arXiv 2609.37864v1）** | 打桩规则：*"Mocking is permitted only at model-client or network boundaries to isolate test execution from nondeterministic external networks and third-party model APIs"*；入选过滤：`state_reason = completed` + *"some linked PR is merged into main or master"*；自列特征：*"Nondeterminism — identical inputs may yield different outputs"*、*"External dependence — providers, tools, and resources change frequently"* | 全文 |
| **Rehman et al.（arXiv 2610.00905v1）** | *"We collected 22,848 closed issues from 21 open-source LLM-based MAS ... reduce the dataset to 944 issues"*；*"27 of the 128 unsolved issues involve difficulties in reproducing the reported problems"*；**Implication 6**：*"Researchers could investigate methods for improving the reproducibility of issues in LLM-based MAS."* **一手核实：三个研究问题无一关于可复现性** | 全文 |
| **Erfani Joorabchi, Mirzaaghaei, Mesbah（*Works For Me!*, MSR 2014 —— 非 ICSM）** | Definition 1；*"Overall 188,319 / 32,124 / 17% / 3%"*，各仓库 4%–28%；「环境差异」(24%) 列缓存/第三方软件/VM/SDK/硬件/网络与服务器配置；最大一类「Interbug Dependencies」(45%)：*"cannot be reproduced because it has been implicitly fixed: a) as a result or a side effect of other bug fixes"* | 全文 |
| **Rahman, Khomh, Castelluccio（EMSE 2022，与上一行**是两篇**）** | *"Total 1,600 / 576"*；F9：*"Third-Party Defects ... do not have a way to install the same third-party software which is the root cause of the bug."* | 全文 |
| **同样的输入有时过有时不过的测试：五份全文逐字** | Luo et al. FSE'14：*"their outcome is non-deterministic with respect to a given software version"* / *"an unmodified test is expected to either always pass or always fail for the same code under test"*，处方：*"One of the best fixes for this category is to use mocks."*；Eck et al. FSE'19：*"despite exercising unchanged code"*；iDFlakies ICST'19：*"the same version of the code under test"*；Parry et al. TOSEM：*"without changes to the code under test"* | 全文（五份逐字核对） |
| **必须自陈的两条** | Rasheed et al. 多源综述（arXiv 2212.00908）Table 4 把 *"External state/behaviour dependency"* 立为顶级一类，行含 *"Reliance on production service"*、*"API changes — Evolving REST APIs due to changing requirements"* —— **一个表格行 + 三句散文、零普遍度数字**；Habchi et al.（arXiv 2112.04919）开发者 P7：*"I work on a command-line interface that wraps packages from different providers, it seems simple but there are always random changes"* —— **一条未量化的访谈证据，不得当成不存在** | 全文 |
| **Bjarnason, Silva, Monperrus（arXiv 2602.07150v3）** | *"60,000 agentic trajectories ... three models and two scaffolds"*；*"standard deviations exceeding 1.5 percentage points even at temperature 0"* | 全文 |
| **Gupta（ICML 立场论文）** | *"Hosted APIs can change behavior over time, undermining the scientific interpretability of results even when evaluation code and prompts are held fixed"* | 全文 |
| **Gonuguntla, *The Replay Gap*（arXiv 2608.08239, 2026）** | *"we fork live SWE-bench agent trajectories at controlled points, rebuild the environment, continue each fork with a different model ... swaps exceed their matched control floors by +0.25 to +0.66 normalized edit distance (multiplicity-corrected CIs exclude zero), **rewriting 61-94% of post-fork actions**; 74-77% of early swaps diverge at the first post-fork action, versus 6-35% of controls, **leaving only 3% of replayed states valid**."*（**全文核实后此句不得照引**：3.2% 只是 up 方向 swap@early 一个 arm，n=88；contributions 写 3–8%（up 3.2% / down 8.0%）；§5 给出全 swap arm 范围 **61–97% invalid，即有效 3.2%–39.4%**。**正确写法：early-swap arm 约 3%，全 swap arm 3–39%**）/ *"Auditing the noise floor, **temperature-0 \"determinism\" is configuration-dependent: FP8-served controls diverge on over 90% of forks**"* / **最锋利的一句** *"batched FP8 serving is not a deterministic oracle, so even same-model replay carries irreducible noise on some stacks."* / **它自己的限定，引用必须带**：*"Quantization differences (FP8 vs AWQ) entangle model capability with serving stack — our up/down comparisons are therefore between deployment configurations, not pure model scales."*（FP8 侧 4B、AWQ 侧 14B，两个变量同时变）/ **环境层的标定** *"across 11,702 replayed actions in 708 branches, 99.99% of return codes match and 707/708 branches reconstruct exactly"*。**只作背景引用**；分析单位是运行轨迹上的模型切换，不是已关闭 issue 的记录，**不得用它替换本篇的测量**。**对 §7 的用处**：环境可重建不是风险点，模型行为才是 | 全文（2026-12-12） |
| **MCP 修复题库（arXiv 2611.39113）** | 逐级筛选账本 **13,875 → 60**（13 个中间步骤 + 一份替换账本）；两次自陈 *"describes the composition of MCP-RepairBench and **does not estimate the frequency** of these repairs in MCP repositories"*；另报 **452 个相关的已关闭 issue 里 220（48.7%）能验证到修复** | **占掉「第一个报筛选过程」这个说法**（见 §4.6）。**不占「筛掉的与留下的在总体上各占多少」** —— 他明说不估计频率。那个 48.7% 可作同族外部对照（判据更宽，不可直接相比） | 全文 |
| **Alkaslassy（Zenodo 预印本 v1.7，非同行评议）** | *"A frozen November 6, 2026 census contains 3,267 issues carrying the area:security label"*；*"70 sampled issues were closed by automation without a documented public resolution ... and 81 had an ambiguous public outcome"*；自划界：*"The controlled reproduction and full cross-repository outcome studies are deferred."* | 全文（非同行评议预印本） |
| **Khatib et al.（arXiv 2607.07593v1）** | *"433 SWE-bench Verified issues attempted by 87 repair agents"*；复现脚本与定位线索与更高解决率相关 | 全文 |
| **Liu et al., *Copilot or Culprit?*（arXiv 2611.25605v2）** | *"120,918 bug reports from 101 open-source projects"*；*"maintainers reject 23.53% of AI-generated reproducers, compared with 5.14% of others"* | 全文 |
| **Abraham & Bucknall（arXiv 2608.11803）** | 九家第一方服务商中只有两家公布不固定名字→带日期快照的映射（**同文另一处 C2=3/9 与之自相矛盾，勿引**）；Google Vertex 文档：*"the auto-updated alias of a Gemini model always points to the latest stable model"* | 全文 |

**未取得，不得当证据用**：Zolfaghari et al., *Software: Practice and Experience* 51(5) 2021（付费墙）。Parry 综述对它的转述只能记作 Parry 的主张。

### A·4 书目更正（合成总书目时必须统一）

1. *"Works For Me! Characterizing Non-reproducible Bug Reports"* 是 **MSR 2014**，不是 ICSM 2014。
2. 它与 *"Works for Me! Cannot Reproduce"*（**Rahman et al., EMSE 2022**）**是两篇不同的论文，不得合并引用**。

### A·5 检索召回的一次失败（如实登记）

本篇定稿前有四篇相关工作是在外部提示下才补上的，在本项目此前全部文稿中出现 0 次。**失败类型是检索召回不足。**

| 工作 | 与本篇的关系 | 处置 |
|---|---|---|
| `2608.08239` Gonuguntla, *The Replay Gap* | **直接关系到本篇的前提** | 已读全文（2026-12-12）并作背景引用（A·3）；一处摘要转述已更正（3% → early-swap 约 3% / 全 swap 3–39%） |
| `2610.04921`（harness 的测试充分性） | 较远 | 仅登记，本篇不引 |
| `2607.28871`（修复 agent 的验证证据） | 较远 | 仅登记，本篇不引 |
| `2609.20804`（harness 组件设计的受控比较） | 较远 | 仅登记，本篇不引 |

→ 已写进 §4 末段：**本研究的文献检索召回率未知**，对相关工作完备性的任何陈述只能读作「本次检索所及」。

**另一条性质不同、但后果更大的更新**：`2611.39113`（MCP 修复题库）此前是**已知但未读正文**（不是检索召回不足），现已读全文 —— 它**改掉了本篇的一个主张**：不得再说「第一个报出入选规则的筛选过程」（§4.2、§4.6、A·3）。

