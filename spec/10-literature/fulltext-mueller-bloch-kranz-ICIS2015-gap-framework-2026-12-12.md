# 全文阅读：Müller-Bloch & Kranz, ICIS 2015 —— research gap 的识别框架

**读的是什么**：*A Framework for Rigorously Identifying Research Gaps in Qualitative Literature Reviews*，**Completed Research Paper**
**作者**：Christoph Müller-Bloch（Copenhagen Business School）、Johann Kranz（University of Göttingen）
**出处**：**Thirty Sixth International Conference on Information Systems, Fort Worth 2015** —— ICIS 2015 Proceedings, 2
**层级**：✅ **全文（19 页官方 PDF，本人读完）**

> **起因**：用户给了 Miles (2017) *"A Taxonomy of Research Gaps: Identifying and Defining the Seven Research Gaps"*。查明那是 Dallas 的一份**博士生工作坊讲义**，而它基本上是把本篇的六类**重命名**。**本篇是原始学术来源。**

---

## 0. 🔴 三条对通行说法（含我自己上一轮）的更正

| | 通行说法 / 我上一轮说的 | 原文核实 |
|---|---|---|
| **1** | 「这是一张七类 gap 的分类表」 | ❌ **它首先是一个四部件框架**：**Localization → Characterization → Verification → Presentation**（Figure 3）。六类 gap 只是其中 **Characterization** 这一个部件，作用是**倒推出该用哪种 localization 策略**（Table 5）。**把它当成一张分类表就丢掉了它最有用的那一半。** |
| **2** | 「有一类叫 Population Gap」 | ❌ **本篇没有这一类。** 它是 **Miles 从 Robinson et al. (2011) 另外加进去的**。本篇引 Robinson 只为一个前提：characterization 是识别 gap 的内在环节。**→ 我上一轮说「D5 是一个 Population Gap」是错的，撤回。** |
| **3** | 「六类的第四类叫 Methodological **Gap**」 | ❌ 原文是 **"Methodological conflict"**。六类的原名全部是小写子类名，见下表。 |

**另外两条原文事实**：
- 它细化的是 **Jacobs (2011)**，而且**Jacobs 的两个子类在数据里找不到** —— 逐字：*"Two sub-categories proposed by Jacobs (2011), **theoretical conflict and provocative exception, could not be identified**. Hence, six types of research gaps emerged from the data."*
- 另有一个与六类并列的主类 **Presentation**（parallel 21 / sequential 30），**它不是 gap 类型，是「怎么把 gap 写进论文」**。Miles 的「七类」把这个两层结构压平了。
  ⚠️ **21 / 30 的分母不是 40（2026-12-12 核）**：21 + 30 = **51 > 40 篇文献综述**，所以这两个数**不可能是对那 40 篇的划分**。合法的读法至少有两种：(a) 分析单位不是综述而是别的（例如每个 gap 的呈现方式，分母落在 555 一侧）；(b) 一篇综述可以同时用两种呈现（不互斥），51 自然大于 40。**本记录没有抄下是哪一种。** ⚠️ **待核：Presentation 的 parallel 21 / sequential 30 的分析单位与分母是什么？** **引用时不得写成「40 篇里 21 篇用 parallel」。**（对照：六类 gap 那张表是干净的划分 —— 467+36+31+11+7+3 = **555**，六个百分比与 555 逐一吻合。）

---

## 1. 六类 gap：逐字定义 + 频次（分母 555 个 gap，取自 40 篇文献综述）

| 类型（原名） | 定义（**逐字**） | n | 占比 |
|---|---|---|---|
| **Knowledge void** | *"Desired research findings do not exist."* | **467** | **84%** |
| **Methodological conflict** | *"A variation of research methods is necessary to generate new insights or **to avoid distorted findings**."* | 36 | 6.5% |
| **Theory application void** | *"Theory should be applied to certain research issues to generate new insights."* | 31 | 5.6% |
| **Evaluation void** | *"Research findings or propositions need to be evaluated or empirically verified."* | 11 | 2.0% |
| **Contradictory evidence** | *"Results from studies allow for conclusions in their own right, but are contradictory when examined from a more abstract point of view."* | **7** | 1.3% |
| **Action-knowledge conflict** | *"Professional behavior or practices deviate from research findings **or are not covered by research**."* | **3** | 0.5% |

**作者自己对这个分布的评论（逐字）**：*"We find that, **contrary to Jacobs's (2011) belief, knowledge voids are not occurring infrequently.** In fact, knowledge voids account for 467 (84 percent) of all research gaps."*

### Table 5：每一类对应的 localization 策略（逐字）

| 类型 | 策略 |
|---|---|
| Methodological conflict | *"Scrutinize if findings on a certain topic are **inconclusive with regard to applied research methods**."* |
| Contradictory evidence | *"Synthesize key findings and determine contradictions."* |
| Knowledge void | *"Analyze literature with regard to theoretical concepts ... and look for specific gaps or under-researched areas."* |
| Action-knowledge conflict | *"**Collect information about action** and relate this information to the knowledge base."* |
| Evaluation void | *"Analyze if research findings have been evaluated and empirically verified."* |
| Theory application void | *"Analyze the theories that have been employed ... and identify further theories that might contribute."* |

---

## 2. ⭐ Verification 那一节 —— 这是本篇对我们最有用的部分

**它是一套「这个 gap 到底存不存在」的程序，而我们此前用的是临场判据。**

**为什么需要它（逐字）**：
> *"not all literature reviews are exhaustive ... If a literature review is not exhaustive, however, there is a need to verify the research gaps derived from the synthesis since **papers may have been overlooked that reveal that the research gaps were closed before**."*

**主方法：forward search（逐字）**：
> *"it may be reasonable to conduct a **forward search**, based on the articles from which the respective research gaps emerged or that are closely linked to the research gap. The rationale of this approach is that **other researchers who may have closed the research gap would also quote the articles from which the research gap emerges to justify their studies**."*

**🔴 一条直接适用于我们辩论的规则（逐字）**：
> *"It is also possible that the verification process reveals that **other reviewers have identified the respective research gap before. This would not necessarily challenge the existence of the research gap.** However, this information would still be of good use, as it would **highlight the relevance** of the research gap. Furthermore, if other scholars have identified the respective research gap, **this may be an indication that the research gap may indeed exist**."*

> ⚠️ **但必须读准**：这条说的是「**别人识别过**这个 gap」不构成否定。而 forward search 的目的恰恰是查「这个 gap **有没有被关掉**」。**「识别过」与「关掉了」是两件事，这条不能拿来挡掉真正的占位。**

**不要求穷尽（逐字）**：
> *"analyzing all prior research is **neither always possible nor economical and necessary**."*

**还允许文献之外的三角验证（逐字）**：
> *"a survey or a focus group with practitioners could be very helpful to assess and discuss the **validity, applicability, and also priority** of the research gaps."*

---

## 3. 把本项目的方向映到这六类（**定义已核实，映射为我的判断**）

| 方向 / 结果 | 类型 | 依据 |
|---|---|---|
| **D12 头条**（agent 1.81% vs 传统 4.00%，置信区间互不相交，**与假设相反**） | **Contradictory evidence** | 定义严丝合缝；而这一类在 555 个里只有 **7 个（1.3%）** |
| **D9 的反转**（「只增不减」被自己数据否掉）、**D6 的 2.04×**（方向与被复现四次的体裁相反） | **Contradictory evidence** | 同上 |
| **D8 的不对称**（同一代码库里自动修自己的缓存、而 `/undo` 四重拒绝碰用户工作树）；**D7 的 `security/` 3,290 行从不引用工具自己声明的 schema**；**D11 的 cline 守卫最严却仍永久删 gitignored 文件** | **Action-knowledge conflict** | 定义的后半句正是它 —— *"**or are not covered by research**"*。这一类在 555 个里只有 **3 个（0.5%）**，是最稀有的一格 |
| **D7 残余**（把反推出来的规范性 oracle 换成上游文档确定边界的外部可穷举 oracle） | **Methodological conflict** | 定义里的 *"**to avoid distorted findings**"* 就是这条论证；而 Table 5 的策略逐字是 *"scrutinize if findings ... are **inconclusive with regard to applied research methods**"* |
| **D12 第二因子**（基准入选判据的基率从未被量）、**D1 的配置分母**、**D8 的 273/0** | **Evaluation void** | *"Research findings or propositions need to be evaluated or empirically verified"* —— D12 那条是教科书形态：基准**继承了判据，同时继承了「它留下的比例可接受」这个命题，而没人评估过它** |
| **D5** | **Methodological conflict**（可能叠加 Evaluation void） | ⚠️ **更正我上一轮**：本篇没有 Population Gap。D5 的论证是「把技术滞后这个构件用在它处理不了的总体上会得出失真的结论」，落在 *"avoid distorted findings"* |
| **我们大部分「没人测过 X」的说法** | **Knowledge void** | 🔴 **而这一类占全部 gap 的 84%** |

### 🔴 由这张映射得出的两条，比映射本身要紧

**第一条：我们的默认说法落在最不具区分度的那一格。** 「没人测过 X」= knowledge void = **84%**。而我们最强的几个结果其实落在 **1.3% 与 0.5%** 的两格里，却一直被当成 motivation example 或「负面结果」在用。
**→ 这不是换个说法包装，这是我们把稀有的那一类说成了最常见的那一类。**

**第二条：agy 否决 D7 残余的那句话，按已核实的定义是范畴错误。**
它说残余「只是 **oracle 升级**，底层仍是已知的 partial coverage」。而 **Methodological conflict 这一类的全部内容就是「方法需要变，以免得出失真的结论」** —— 换 oracle 正是这一类的定义形态，不是它的反例。
**→ 这不解决「够不够大」（那是判据 1 的事），但「只是 oracle 升级 ⇒ 因此不算 gap」这个推理不成立。**

### ⚠️ 一条对我们不利、必须同时认的

Verification 那条「别人识别过不构成否定」**救不了 D7 的主干**。因为 Weng 不是「识别了」那个 gap，**他是把它关掉了** —— 82% vs 5.3% 带运行验证。而 forward search 的全部目的就是查「有没有被关掉」。
**→ 本篇在这一点上支持 agy，不支持我。**

---

## 4. 这篇还给了我们一件现成的东西

**它的四部件里我们只做了两个**：Localization（做了，很多）、Verification（今天六项补读就是在做这个，而且方法与它的 forward search 同形）。
**Characterization 我们从来没系统做过** —— 也就是没有为每个方向指认它属于哪一类 gap，因此也没有用它反推该用哪种 localization 策略。
**Presentation 我们做过一半** —— 九份 proposal 都是 sequential（综述完再给 gap）。本篇的建议逐字：*"literature reviews would benefit from employing **parallel** presentation to demonstrate the origins of the research gaps **and additionally** present them separately"*。

**→ 一条可执行的后续**：给每个方向标出 gap 类型，然后按 Table 5 检查我们用的 localization 策略对不对上。**D8 的那一格尤其值得查：action-knowledge conflict 的策略逐字是 "collect information about action" —— 而我们恰好只读了代码，没收集过任何从业者的 action 信息。**
