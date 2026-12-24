# Chronicle 全文取证（L4）—— 占掉了 §4.4 第 1 步

2026-12-16

**取到层级：全文一手。** `https://arxiv.org/pdf/2609.20625`，6 页全部正文 + 图表题注 + 参考文献 + Limitations + Ethics + Appendix A，26,215 字符，自行 `pdftotext` 抽取后逐行读完。PDF SHA-256 `be1488d443463c08bbc0ae76c9be1f8ce96e132efff0a50c812020d40f6ee6b6`。arXiv v1，cs.CL，2026-09-17。

**书目注意**：作者 `Tisha Chawla* Susheem Koul*`（equal contribution），页首机构印 **Microsoft**，但两个联系邮箱是校友邮箱（`tisha.chawla2020@vitalum.ac.in`、`f2015347p@alumni.bits-pilani.ac.in`）。**PDF 内无任何 venue 字样，按未见同行评审处理。** 是 ACL/ARR 模板短文。

**读到什么层级**：全文无跳读。`pdfimages -list` 显示**零张栅格图**，Figure 1–5 全是矢量/文字绘制，节点文字与题注逐字读到。但**未将页面渲染成图片查看**，所以图中箭头方向、框线、空间排布是从节点文字顺序 + 题注**推断**的，不是看到的。`pdftotext` 报字体警告：**散文可靠**；Figure 1 代码块缩进为重建；`non-deterministic` 一处为跨行断字重建。

---

## ⛔ 核心结论：它占掉了我们 §4.4 的第 1 步，以及第 2 步的架构形状

### 被占掉的（必须让出，不许再主张新颖性）

**一、cut point 固定历史 + 局部契约检查 —— 完整占掉。**

它的抽象链是 boundary → crossing → envelope → ReplayPlan：

> *"Its unit is the boundary: a point where the agent calls the model, calls a tool, or makes a routing decision, which is exactly where a rerun can diverge."*（§3）

> *"Each execution of a boundary, a crossing, is saved as an immutable envelope holding its input, its output, and the metadata needed to detect drift, such as the model version and sampling parameters."*（§3.1）

> *"Crossings are addressed by boundary name and occurrence, so a boundary crossed three times in a loop yields agent[1], agent[2], and agent[3]."*（§3.1）

**连我们想做的局部契约守卫它都做了**（§3.2）：

> *"Chronicle serves the kth crossing of a boundary its kth recorded envelope, so if a stubbed boundary is crossed more or fewer times than recorded (an extra loop, a dropped retry) lookup fails and replay raises. This per-name count check does not detect a reordering that preserves each name's count. An order-sensitive digest over the stubbed crossings would close this gap cheaply; it is not part of the release evaluated here."*

**二、从同一 cut point 分叉、向前执行、配对比较两个代码版本 —— 形状占掉。**

> *"Full replay fixes every output and so tests the deterministic glue code between boundaries against real recorded inputs; cut-point replay tests a change together with its consequences, reproducing the stubbed lead-up without re-running it and executing the live subset forward."*（§3.2）

同一 trace、同一 cut point、同一断言，对 unguarded / guarded / benign 三个代码版本各跑一次比较判决（Table 2）。

**三、「boundary 局部的判定不足以预测代码真实效果」—— 带数字做过了，必须引为 prior art。**

§4〈Why cut-point, not per-boundary mocks〉：

> *"A baseline that stubs every boundary with its recorded return never re-enters the tool, so its verdict cannot depend on the tool's code: the mock returns the recorded unsafe result whether or not a gate exists. On all 6 incidents it fails the unguarded code, the guarded fix, and the benign edit alike (Table 2)."*

量化：full-stub 列 `Passes fix + benign edit 0/6`、`Mutants killed 0/192`。

> ⛔ **我们 §4.4「第 1 步局部判决 vs 第 2 步后续决策不一致」的动机段，不能当作我们的 insight 写。** 必须引这一段，然后说明差别：它证明的是**「不执行就判不了」**（因果链太短，tool 根本没跑）；我们要测的是**「执行了、局部契约也过了，但模型的后续自主决策仍然分叉」** —— 这是它到不了的地方，因为它那里**没有自主决策**。

**四、方法新颖性的高地在 Chronicle 之前就被占了。** 它自己承认（§2）：

> *"Temporal's replay tests also re-run changed workflow code against a recorded event history, and Chronicle adapts this selective-replay idea to agent boundaries, with indexed crossings and a freely chosen live set."*

**我们若再往方法新颖性上挤，会被压在第三层（Temporal → Chronicle → 我们）。必须走测量 / 语料 / 自主性这条路。**

---

## 它没做的（我们干净的那几块）

**最关键的一条：cut point 之后跑的不是模型。** 机制上支持（Table 2 `Live model crossings 6/12`，题注 *"Cut-point stubs the first model crossing and runs the tool and the second model crossing live"*），但：

> *"Determinism here is partly by construction: the released agents replace the model with a deterministic stub, so we do not measure reproduction on a live non-deterministic provider."*（Limitations）

> *"All 6 agents use deterministic simulated boundaries, so the harness makes no provider API calls and runs in continuous integration."*（§4）

全文唯一一次真模型调用（Qwen3.5 4B，4-bit，Ollama）只用来测 recording 延迟开销，**不参与任何决策**。

**所以我们的第 2 步不是被占掉，是被铺好了地基。**

| 我们的增量 | 依据 |
|---|---|
| **真实 harness 代码修复作为被测变更** | 它的变更对象是 agent 自己的 tool 函数（`place_order` 这类 application-level），**不是 harness**。全文零出现 Claude Code / Cline / Gemini CLI |
| **live boundary 接真实本地 LLM、自主选下一步、跑到完成或用尽预算** | 机制支持、**从未实测** |
| **配对任务完成率差** | §4 七项指标里**没有任何任务层指标** —— fixture 是 `model → tool → model` 三步定长，**没有任务目标、没有终止条件、没有预算** |
| **第 3 步自由运行 + 决策点实际到达率** | **它在世界观上刻意回避**：*"reproducing the stubbed lead-up without re-running it"*（§3.2）、*"a candidate fix is evaluated against the past incident rather than by steering a live run"*（§2）。**完全无人占据** |
| **可成功重放的比例 + 失败原因计数** | §4 明文拒绝：*"Evaluation is scoped to these 6 incidents; we do not claim reproduction rates for traces outside the suite."* 它只给了定性失败清单（streaming / 并行工具调用 / 异常重抛 / 隐藏状态 / 保序重排 / 未标注调用点），**没有任何计数** |

---

## 四样东西

| | |
|---|---|
| **他数的是一个什么** | 一个 `(录制 trace, 代码版本)` 对 → 一个 fail/pass 判决。§4：*"A method receives a recorded trace and a code version and returns fail or pass."* **单位里没有「模型」这一维** —— 模型是被 stub 掉的 boundary，连变量都不是 |
| **给它记什么值** | §4 自列七项：fault-detection rate / full replay 的 determinism / provider 调用与美元成本 / 每 crossing 的 recording 开销 / 整套 suite 墙钟时间 / boundary 标注覆盖率 / mutant 杀死比例。**七项里没有一项是任务层面的结果** |
| **凭什么判对错** | 作者构造、自带答案。§4 自承：*"Because the incidents, guards, and assertions were written together, these outcomes validate the mechanism on curated incidents rather than measure fault detection in general."* **没有外部真值源** —— 无维护者判定、无人工标注协议、无真实 CI 结果 |
| **分母从哪来** | 全部自产：**6** 个自造 incident、**18** 个 boundary site、**12** 个 model crossing、**192** 个一阶 mutant（其中 82 个在录制输入上改变行为，杀死 51/82 = 62%）、**30** 个 rewording、**20** 次重复。**没有一个分母来自真实世界的采样框** |

**判断：「同一模型在新旧两版 harness 下的配对任务完成率差」构造上产生不出来。** 四条理由各指向单位/变量/真值/变更对象之一：结果变量空间是 `{fail, pass}` 上一个安全断言；单位里没有模型这一维；真值是写断言时就定好的期望判决，无法对未预设答案的续跑结果作判定；被比较的两版是 tool 函数不是 harness。

**扩语料十倍判别：不会冒出来。** 60 个 incident、1920 个 mutant 只会把同样的 fail/pass 判决变多。缺的三件（带完成判据与预算的任务 / 真 LLM 接在 live boundary 上自主决策 / 从任务起点的自由运行臂）**没有一件是语料规模的函数**。

> ⚠️ **两条正交的轴，论证时不许混。** Chronicle 自己诊断的瓶颈是**录制输入的覆盖度**（§5：*"The unkillable mutants reflect a coverage limit of single-incident fixtures: each recording exercises one input."*；141 个幸存者里 110 个任何基于这些录制的测试都杀不掉）。它认为**多录几条 trace 就能解决**。我们要主张的是**多录 trace 解决不了模型自主性带来的那一类不一致** —— 这是另一条轴。

---

## 多解问题：它没有解，它消灭了问题

两个办法：
- **办法 A（主力，构造性绕开）**：把模型换成确定性 stub —— 于是根本不存在两种合法输出。**这不是解法，这是消灭问题。**
- **办法 B（断言窄化，我们可以借）**：断言只盯安全不变量，**显式声明忽略哪些字段**。§5：*"The other 31 change output fields the assertion deliberately ignores, such as the status label, while still blocking the action, so no surviving mutant lets the recorded unsafe action through."* 配合 Table 2 的 `Rewordings tolerated 30/30`。

> **注意区分**：办法 B 处理的是**代码改写**造成的无关差异，**不是模型行为的多解**。我们那个难题（同一个 cut point 上模型这次选工具 A、下次选等价的工具 B，两条都把任务做完了）在 Chronicle 里**没有被触碰**。能借的只有「断言只覆盖不变量、显式声明忽略哪些字段」这条工程纪律 —— 以及它附带承认的代价：**忽略得太宽会放过 mutant**（31 个幸存者正是这么来的）。

还有一个未评估的 LLM-as-judge（§3.3：*"its reliability is not evaluated here"*，Limitations 重申）—— **不能当判据引用。**

---

## 论文列举 vs 实际评估的两处落差（记进台账）

1. §2 说 *"so a tool gate or **router** change is exercised against the recorded trajectory"*，但 Limitations 承认 fixture 里**根本没有 routing**：*"without the loops, retries, or multi-agent routing that motivate this work"*。
2. §2 说场景 *"derived from recorded failures rather than constructed"*，而 Limitations 说 *"The benchmark is small and **self-constructed**"*。**真实情况是自造语料，§2 那句是过度表述。**

**引用时以 Limitations 为准。**

---

## ⚠️ artifact 风险：高

Abstract 逐字：*"Chronicle and the benchmark are publicly available at https://github.com/theagentplane/chronicle."*

仓库现状（公开 API 查询，未传任何本项目信息）：**存在，MIT，26 stars，创建 2026-06-17，最后推送 2026-11-14，未归档。**（仓库描述是 GitHub 元数据，不是论文原文；未读仓库代码。）

**一个 MIT、在维护、恰好叫 "cut-point replay" 的重放器摆在那里，我们若自造一个，审稿人几乎必问「为什么不用 Chronicle」。**

但它的 released 实现有三个硬伤正好卡在真 harness 上（Limitations）：**不支持 streaming**（只存 assembled form）、**不支持并发并行工具调用**、**stubbed boundary 上录到的异常不能重抛**。Claude Code / Cline 这类 harness 的 streaming 与并行 tool call 是日常路径。

> ⛔ **诚实的说法不是「它不够用所以我们另造」，而是「我们在它的 boundary / envelope / ReplayPlan 抽象上扩展 streaming、并行工具调用与异常重抛，并把 live boundary 接上真实本地模型」。**

---

## 必须从 §4.4 删掉或改写的主张

- ⛔ 任何形式的「**我们首次在决策点切分并从记录中服务前缀**」—— 被占
- ⛔ 任何形式的「**我们首次从同一切点分叉、向前执行、配对比较两个代码版本**」—— 形状被占
- ⛔ 任何形式的「**我们首次指出 boundary 局部的判定不足以预测代码真实效果**」—— §4 带数字做过了，必须引
- 相关工作还要连带处理它引的两条前驱：**Temporal 的 deterministic workflow replay**（selective replay 的真正源头）与 **LangGraph 的 checkpointing / time-travel**（run 内重入）

## 应当直接复用（引为工具，让出方法新颖性）

boundary / crossing / envelope 抽象与 `name[occurrence]` 寻址（§3.1、Fig. 5）· `ReplayPlan` 的 stub/live 集合语义（§3.2、Fig. 1）· per-name call-count 守卫（§3.2，它自己点名了未实现的改进：order-sensitive digest）· full replay vs cut-point replay 的二分与 full-stub baseline 的做法（§4 + Table 2，可作我们的 degenerate baseline，沿用它的论证与数字格式）· 「断言只覆盖不变量、显式声明忽略哪些字段」的纪律（§5）。

## 我们要固定的状态，它明确不覆盖

§3.1 末：

> *"An envelope stores a boundary's input and output, not the work inside it, so replaying it is faithful as long as its output depends only on that recorded input; a boundary that reads hidden state, such as a clock or a database, is the exception."*

Limitations：*"envelope captures a boundary's interface, not its internal side effects, so a live cut-point on a destructive tool should target a sandbox."*

§3.2 末：*"The guarantee is conditional on coverage: an unmarked non-deterministic call runs live and escapes the check."*

**我们 §4.4 第 1 步要固定的「配置、可恢复状态」正是它明确不覆盖的那一类** —— 它固定的是 boundary I/O，不是进程状态。**这是一个可以合法扩展的具体技术点。**

**随机种子它不固定** —— 它记 `model version and sampling parameters` 只作 drift 检测元数据，不作重放输入。

## 对比表那一行（可直接填）

Chronicle 在 **6 个自造三步 agent fixture** 上，用**手工标注**的 boundary envelope 做选择性重放，比较 **agent 自身 tool 代码**的三个版本在**单一安全断言**下的 fail/pass；**模型全程为确定性 stub**，**无任务完成概念**，**不报重放成功率**，**不涉 harness 代码变更**，**不处理模型多解**。

| 列 | 值 |
|---|---|
| 对象是这类系统吗 | ✗（0 个真实 harness，6 个自造玩具 agent） |
| 看真实历史修复吗 | ✗（研究者构造，Limitations 自承 self-constructed） |
| 拆成动作与适用范围两半吗 | ✗（唯一拆分是测试侧的 stub/live 集，不是对修复的拆分） |
| 在别的合法模型行为下还成立吗 | ✗（构造性消除，非解决） |
| 那次复用是维护者自己做的吗 | 不适用（incident/guard/断言/mutant 全部作者自产自销） |
| 给候选输入排过序吗 | ✗（cut point 由开发者手写 ReplayPlan，live 子集"arbitrary"，人工全覆盖无需排序） |
| 真的跑起来验证吗 | ✓（6×3 版本、30 rewording、192 mutant、20 次重复；23 µs/crossing、≤1.44 KB/crossing、整套 3.5/3.6 ms、1000 次重放 provider 成本 $0.00） |
| 从多少个里数出来的 | 6 / 18 / 12 / 192 / 82 / 30 / 20，**全部自产，无总体抽样** |
| **模型自己选下一步吗** | **✗，但机制已具备** |

## 词频纪律

本条所有「它没做 X」的判断均从**分析单位／结果变量／真值来源／分母**的构造出发，**没有一条用词频**。
