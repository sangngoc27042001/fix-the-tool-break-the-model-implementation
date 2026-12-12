# 书目更正清单（合成总书目前必须统一）

2026-12-12。来源：D10 / D11 / D12 三个子调研的一手全文核实。**每一条都是在原文或官方 PDF 上核过的，不是检索结果。**

| # | 此前记的 | 一手核实后 | 影响哪里 |
|---|---|---|---|
| 1 | *"Works For Me! Characterizing Non-reproducible Bug Reports"* = **ICSM 2014** | **MSR 2014** | D12 相关工作；任何引非可复现报告占比的地方 |
| 2 | 把 *"Works For Me! Characterizing Non-reproducible Bug Reports"* 与 *"Works for Me! Cannot Reproduce"* 当同一篇 | **是两篇**：前者 Erfani Joorabchi, Mirzaaghaei, Mesbah（**MSR 2014**，分母 188,319）；后者 **Rahman et al. EMSE 2022**（576 条、11 因素） | 同上 |
| 3 | Bailey & Cadar ICST'25 的标题按 Covrig 重做记述 | 真实标题是 ***Code, Test, and Coverage Evolution in Mature Software Systems: Changes over the Past Decade*** | D4 §4 与附录；D10 相关工作 |
| 4 | Tangent（2608.08413）的标注语料「来自 **164** 仓库」 | **164 是 Phase 3 的输出**；Phase 4 过滤后最终标注语料是 **12 个项目**（Table 1 逐项列出，**一个 T1 coding agent 都没有**）。另：Phase 4 还有一道此前漏记的闸 —— ***"at least 20 test modules"*** | D4 / D10；任何引 Tangent 语料规模的地方 |
| 5 | Hapuarachchi 2611.27090 的结果分布「**19 / 54 / 45**」 | 逐字是 ***"19 describe the mechanism recovering the run, 54 partial recovery, 45 failure and 10 are unclear"*** —— **漏了那 10 条 unclear**；且该文自陈 *"This outcome distribution should not be read as a failure rate."* | ROADMAP §4·16、D8 §6 与附录、五篇恢复类记录（**三处均已改**） |
| 6 | 引 2611.40089 的 *"which version of the state is real?"* 来撑「对话层 vs 文件层分歧」 | 该处讲的是**对话的两个视图之间**（重启后新会话消失、旧 checkpoint 带 Continue 回来，而 *"the later, completed work remained in the **saved transcript on disk**"*）。**撑那条分界线的是另一句**（§6.3 *"separate restoring the conversation from restoring the workspace"*），**那一句成立** | 五篇恢复类记录（**已改**）；D8 §6；D11 |

## 一条方法学教训

**第 4、5 两条都是「我们转述了一个数字，而转述丢了一个限定」**：164 丢了「这是中间产物」，19/54/45 丢了第四格。
**第 6 条是「我们把一句引文用在了它不支持的主张上」。**

> **三类错合起来的规则：引一个数字时，必须同时记下它是哪一步的输出、它的类别是否穷举、以及它原句在论证里承担什么。**
