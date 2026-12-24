# 全文已读：Yin et al., *How Do Fixes Become Bugs?* (FSE 2011)

阅读层级：**全文一手阅读**。PDF 来源 `https://www.eecg.toronto.edu/~yuan/papers/fse11.pdf`，418,119 bytes，`pdftotext -layout` 提取为 794 行 / 98,412 字符，存 `/tmp/yin/`。作者 Zuoning Yin, Ding Yuan, Yuanyuan Zhou, Shankar Pasupathy, Lakshmi Bairavasundaram。

---

## 1. 它的「不正确修复」是怎么定的（逐字）

> **"A bug fix fx is defined as an incorrect fix if there is another following bug fix fy that fixes either a new problem introduced by fx, or the original problem that was not completely fixed by fx."**

发现候选的机制，逐字：

> **"if a latter change fy overwrites or deletes the code written in the previous change fx or fy just adds code in the proximity (+/-25 lines) of fx, we regard fx as an incorrect fix candidate for manual examination."**

第二条辅助机制是在 bug report / change log 里搜关键词（例：*"this patch fixed a regression introduced by the fix in Bug 12476"*）。论文自己说第一条更全面。候选之后**全部人工判定**，并且只收**能链接到 bug report 的**修复（非本质变更、feature、重命名一律排除，引 [16]）。

**所以它的结果变量是：后面有没有一个修复落在同一处。** 这与本项目四维结果向量里的「被重修」「被扩写」是同一形状 —— 它是**代码考古**，不是正确性判定。所谓「不正确」是由**后续人类行为**定义的，不是由任何可执行判据定义的。

## 2. 规模与数字（回答「数据量好找吗」）

| 项 | 数 |
|---|---|
| 四个 OS（1 商业 + FreeBSD / OpenSolaris / Linux 2.6） | 4 |
| 随机抽样 bug fixes | 2,000（每 OS 500） |
| 其中 post-release、进入人工检查的 | **970** |
| 判定为不正确 | 比例 **14.8%±2.9% ∼ 24.4%±3.7%** |
| 为了做模式分析另抽的第二套（race/deadlock/overflow/leak 各 20 × 4 库） | **320** |
| 不正确修复的后果分布 | crash 14.0% / hang 8.4% / 数据损坏或丢失 15.4% / 安全 5.6% / 性能 7.0% / 功能错误 45.1% —— ⚠️ **六项相加 = 95.5%，缺的 4.5% 本记录没有说明**（2026-12-12 核）。六个数都是一位小数，**四舍五入解释不了 4.5pp**；本记录里**没有「其它 / 未知」这一项**。⚠️ **待核：原文这张分布表有没有第七项（其它 / 不详），还是这六类并不穷尽？** **在回核之前不得把这六项当成对「不正确修复」的划分，也不得拿任一项去除 95.5% 做归一化。** |
| 按缺陷类型 | 并发 **39%**（race 49%、deadlock 35%）> 语义 17% > 内存 14% |
| 人因 | 不正确修复的 fixer 对相关文件的知识 10.9%，正确修复的 16.6%，**本可选到的最知识渊博者 63.1%**；27% 的不正确修复由从未改过该文件的人做出 |

**门槛参照**：要撑起这类主张，它人工判定了 **1,290 个**修复，跨 12 年、4 个代码库。

## 3. 它碰没碰「测试」这一层 —— **没有，全文只有两句推断**

全文关于测试的**全部实证内容**只有这些：

> §3 结尾：**"Since regression testing had already been applied before releasing the fixes, it also indicates general testing techniques may need to be tailored to be more effective in capturing the errors in patches."**

这是**从发布流程推断**的：「这些是 post-release 修复，流程规定发布前跑过回归测试，所以测试没抓住它们」。**它没有跑任何测试、没有看任何测试结果、没有测覆盖率、没有区分「测试跑过但通过」与「根本没有相关测试」。**

> §1（Figure 2 的 deadlock 例）：**"This deadlock was obviously not discovered during regression testing."**

单个案例，断言，无证据。

§4 结尾与 §4.2 里「how we can leverage those patterns to detect incorrect fixes in the testing process」是**规范性建议**（增量跑 checker、用 program slicing 以 patch 为切片准则、用 [30,28] 找同模式的其它位置），不是测量。

**结论：「看似通过了测试」在这篇里是一个未被检验的前提，而不是一个被测量的量。** 它的 implication 一栏写的是「测试技术可能需要针对补丁定制」—— 这是它留下的问题，不是它回答的问题。

## 4. 它的 related work 自述（§6），逐字要点

它把自己与 [6, 36, 33, 13] 区分为三点：(1) 做大型 OS 代码而非特定类型应用；(2) 同时做商业与开源；(3) **"Previous studies more focused on measuring incorrect fix ratios, while we went much beyond"** —— 即比例之外加了错误类型、模式、人因。

点名的前人：Śliwerski et al.（自动定位 fix-inducing changes；周五更容易出错）、Purushothaman et al.（Lucent 交换系统，聚焦单行改动）、Gu et al.（三个 Apache 项目，重点是一个新的 patch validation 工具）。

§7 自述的 future work 三条：语义缺陷的修复做更全面的研究、扩到非 OS 应用、**基于这些模式造 checker**。

---

## 5. 对「研究修复的正确性 —— 看似通过测试实际引入问题」这个方向意味着什么

**它不占这一格。** 它占的是「修复后来被重修的比例、按缺陷类型的分布、以及 fixer 的代码知识」。它的结果变量是考古学的，它对测试层只有一句从流程推出的推断。

**但不能因此就说这一格是空的 —— 真正的占位者在别处，必须先读：**

1. **APR overfitting 文献**。*"passed the tests but is wrong"* 正是它的定义性问题：Qi et al. (ISSTA 2015) 对 generate-and-validate 系统的 patch plausibility/correctness 分析；Smith et al. (FSE 2015) *Is the cure worse than the disease? Overfitting in automated program repair*；以及后续一整条 automated patch correctness assessment 线。**区别在对象**：那条线研究的是**机器生成的补丁**在**基准测试集 + 留出测试**上的表现；用户的问法是**真实仓库里的人类（与 agent）修复**。这个区别是否足以撑起一篇，取决于读完之后能不能说清「在真实仓库里，这件事的量级与机制与基准上不同」。
2. **supplementary / incomplete fix 文献**。Park, Kim et al. (ICSE 2012) *An empirical study of supplementary bug fixes* —— 人类代码里的不完整修复，与 Yin 的结果变量同形。
3. **JIT defect prediction / fix-inducing change**（Śliwerski、Kim、Kamei 一线）—— 它们预测「这次改动会不会引入缺陷」，同样不测「测试当时说了什么」。

**所以可守的空位只能是测试层本身**：对每一个被判定为需要重修的修复，**真的把当时的测试跑起来**，分开这三种情况 ——
(a) 有相关测试、跑过、通过了（真的「看似通过」）；
(b) 有测试但根本不覆盖被改的那条路径；
(c) 压根没有相关测试。
Yin 把这三者混在「regression testing had already been applied」这一句里。**十五年后这三者是可分的** —— CI 日志在、测试套件可跑、agent harness 是 JS/TS/Go 且套件分钟级。

**这一句话才是方向本身，而不是「修复的正确性」这个标题。** 标题层面它早被占了；可执行层面它没被占。
