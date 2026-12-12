# 那篇全文读到了,它推翻了我的主张

2026-12-11。用户自己下载了全文(`An_Empirical_Study_on_Downstream_Workarounds_for_Cross-Project_Bugs.pdf`),已用 pdftotext 提取并读完。

> **结论:第四种模式就是守卫条件,而且是四种里最大的一类。我「那四种属于动作轴」的主张是错的,必须整体撤回。**

---

## 1. 四种模式及其计数(逐字)

论文结论一节原话:

> **"Four patterns of workarounds are identified: using another method with similar functionality, restricting the buggy method to the range it can process, converting the inputs to a processable form, and correcting the outputs after using the buggy method."**

| | 模式 | 计数 | 性质 |
|---|---|---|---|
| 1 | Using a different method(换一个功能相近的方法) | **10/60** | 动作 |
| **2** | **Conditionally using the original method** —— 把有缺陷的上游方法**限制在它能处理的范围内** | **15/60** | **守卫条件** |
| 3 | Adapting the inputs to use original method(把输入转成可处理的形式) | **9/60** | 动作 |
| 4 | Converting the outputs(调用后修正输出) | **3/60** | 动作 |

合计 37。

> **⚠️ 不要拿这个 37 去印证论文那句「覆盖 37 个跨项目缺陷」** —— **10+15+9+3 是「绕过」的和,而那句话数的是「缺陷」**,两个分母不同,不能互相印证。
> 这正是我从五维证据框架采纳的「分母纪律」(§13.5)。**并列报告时只用逐字的 15/60,不要拿 37 当旁证。**

**第二种是四种里最大的一类。**

## 2. 第二种的定义和方法,逐字

> **"As we have stated in IV.B, most of the cross-project bugs are caused by one or more uncovered cases of the upstream methods. Therefore, an intuitive way to work around the bug is to only use the method in the cases that will not result in a failure."**

> **"Fifteen out of the 60 workarounds were designed to restrict the use of the buggy upstream method to its covered cases. There are two key points in proposing a workaround of this kind. First, the developers should determine under what conditions the original used upstream method would fail, i.e., the uncovered cases... After that, it is important to decide how to deal with the failed cases. During inspecting the 11 workarounds, we find that the developers either made used of another method or just raised an error or an exception."**

→ **他们不仅把「有条件地应用」立为一个模式并给出计数,还对 11 例做了子分析** —— 分解的是**失败分支里做什么**(退回另一个方法 / 直接抛错)。

> 🔴 ⚠️ **15 与 11 的关系:这是论文自身的不一致,而「11 是 15 的子集」是本记录替它做的一个解读(2026-12-12 标注)。**
> 逐字是 ***"Fifteen out of the 60 workarounds were designed to restrict..."***,紧接着是 ***"During inspecting the 11 workarounds..."*** —— **引文本身没有任何地方说 11 是那 15 的子集**,也没说 11 是别的什么的计数。可能是 (a) 15 例里只对 11 例做了子分析;(b) `11` 是 `15` 的笔误/排版错;(c) 11 指别的总体。
> ⚠️ **待核:原文(§IV 或该模式所在小节)有没有交代 11 的来处?**
> **处置**:凡引用这条子分析,**必须写「论文在同一段里先写 15、后写 11,未说明两者关系」,不得写成「15 例中的 11 例」**。好消息是**它不影响本文件的结论** —— 推翻我方主张的是 **15/60 这个计数本身**(四种里最大的一类),子分析的规模是多少都不改变这一点。

**它的示例图里是一个复合守卫**:注释 `# Pre-1.9 NumPy FFT routines are not threadsafe. For older NumPys, make...`,正文描述 `For pre-1.9 NumPy, if there are non-complex inputs, SciPy only calls ... from one thread at a time ... In other cases, they use their own FFT method instead` —— **版本检查 + 载荷形状检查 + 异常处理**,正是我分类里的「按身份」+「按内容」复合。

---

## 3. 被推翻的

| 我写过的 | 实际 |
|---|---|
| 「那四种模式是代码形状,不是守卫条件」 | **错。** 第二种就是守卫条件,而且是最大的一类 |
| 「已知的三种属于动作轴,第四种未知」 | **已解决 —— 而那个未知的第四种,恰恰就是条件那一类** |
| 暗示条件轴不在他们的分类法里 | **错。** 它是他们最大的一格,而且他们还对 11 例做了子分析（**11 与 15 的关系原文未说明**,见 §2 的 ⚠️） |
| 「仅凭动作类别的边际计数无法唯一恢复条件分布」 | 字面仍成立,但**没什么用了** —— 他们**直接报了**「有条件应用」的计数:**15/60 = 25%** |
| 我那份一手编码的「48% 带守卫」是新测量 | **不能这么讲了。** 存在一个可比的已发表数字 **25%**,我的 48% 与它差 **2 倍** —— 几乎肯定是我的判定口径更宽(此前已有评审据外推怀疑过这一点),必须解释而不能回避 |

**用户的那句「这个工作很老了啊,LLM 之前的工作」是真的,但救不了这条主张** —— 一个关于条件轴的已发表计数,在一个可比的研究设计里,确实存在,与年代无关。

---

## 4. 还剩什么 —— 必须精确,不能自我安慰

**仅剩一条,而且比协议现在声称的薄得多:**

> 他们报了**一个数**:25% 的绕过是「有条件地应用」。他们还分解了**失败分支里做什么**(另一个方法 / 抛错)。
> **他们没有分解「那个条件读的是什么」** —— 版本 / 载荷形状 / 能力探测 / 配置 / 报错后重试,这几样没有被分开。他们自己的示例把版本与载荷形状**复合在一起而未拆分**。

→ **可守的措辞只能是**:
> **「已有工作报告了『修复是否被有条件地应用』这一比例(25%),并分解了失败分支的处理方式;但没有工作分解过那个条件本身读什么。我们测后者,并同时追踪它随后的变化。」**

这比原来的主张窄得多,而且它**紧邻**他们的第二种模式,不是独立于它。

---

## 5. 这是同一形状错误的第六次,而且是最严重的一次

前五次:假说先验为真 / 前提预定结论 / 结果与分组定义性耦合 / 为想要的结论读论文跳过填洞的那句 / 把「两轴可分」说成「那篇没抢占」。

**这一次**:**我在一篇读不到的论文的「证据缺席」上建了一个主张;等它终于被读到,缺席的那一块恰恰就是推翻我的那一块。**

而这正是两路评审**事先警告过的那个确切陷阱** —— agy 的原话是「这正是修正案 §17 为那篇 SOSP 论文记录的同一个陷阱」。**我当时把它写进了档,却还是又犯了一次。**

**还有一点必须记**:我上一轮把「四篇独立二手来源都只说『有四种』、无人枚举」说成「有一点信息量 —— 没有引用方认为具体内容重要到需要复述」。
**实际原因可能完全相反**:那四种里最大的一类是条件模式,**而引用方引它时关心的是别的东西**。**从「无人复述」推不出任何关于内容的结论 —— 我当时写了这句免责,却还是让那个观察留在了支持性的位置上。**

---

## 6. 要改的地方

| 位置 | 改成什么 |
|---|---|
| 修正案 §18 整节 | 标题与开头改为「**那篇全文已取得,它推翻了本节原有的主张**」;§18.1 全部重写 |
| 修正案 §18.1 | 删掉「已知三种属于动作轴、第四种未知」;改为**第二种是守卫条件、15/60、最大的一类** |
| 修正案 §18.2 | 两条禁令**保留且加强**;建议措辞按 §4 重写 |
| 修正案 §18.3 | 「48% 带守卫」必须**与他们的 25% 并列报告**,并说明口径差异 |
| 修正案 §18.4 | 「说出来的条件 vs 写进代码的条件」这一项**反而更有价值了** —— 因为他们报的是「有没有条件」,没有报「条件读什么」,也没有报「说的和写的是否一致」 |
| 修正案 §12.2b | 「分布 + 后续演化」的联合定位**仍然成立**,而且现在是**唯一**的立足点 |
| 入口 §5「不能说的话」 | 新增一条:**不得说那四种模式都是动作** |
| 入口 §4 三个主张 | 主张本身不变(键的分布 / 迁移 / 命运),但**问题一的 novelty 要相应收窄** |
| `apsec-resolution-firsthand-2026-12-11.md` | 顶部加一条指向本文件的作废横幅 |

**可行性与三个面的编码手册不受影响** —— 一手编码那 25 个案例的方法仍然有效,只是它的**定位**从「首次测量」变成「与一个已发表的 25% 并列的、更细一层的分解」。
