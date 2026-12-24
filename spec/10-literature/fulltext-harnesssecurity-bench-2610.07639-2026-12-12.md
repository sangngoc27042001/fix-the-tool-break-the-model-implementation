# 全文阅读：HarnessSecurity-Bench 2610.07639 —— 对等性检查，一条确认一条须收紧

2026-12-12。**补读清单第 6 项，也是最后一项。** 这一项查的是**有利于我们**的两条判定 —— 前五项查的全是不利于我们的，对等性要求补齐这一边。

**论文**：*HarnessSecurity-Bench: Do Security Mechanisms Really Protect Coding Agent Harnesses?*（A Preprint，项目页 `tsingpig.github.io/HarnessSecurity-Benchmark/`）
**原层级**：抽读 §3–4 + Table 3/4、§6.2–6.3、§7
**现层级**：✅ **全文 v2**（15,675 词）
**⚠️ 版本核查**：arXiv 上有 **v1 与 v2**，此前抽读的应是 v1。**本次比对两版的全部关键数字（400 harness–mechanism cells、23 tasks、2,500 trials、81,155 tool calls、29.2%→95.6%、69 of 130、ten-mechanism）—— 完全一致，v2 无实质改动。** 原抽读未因版本而失效。

---

## 0. 它实际是什么

| | |
|---|---|
| **RQ1** | 十机制分类法：**AA** auto-approve、**NI** network isolation、**CAL** command allowlisting、**CDL** command denylisting、**MCP** MCP permissions、**PIF** prompt-injection filtering、**PR** path restriction、**RO** read-only mode、**AL** audit logging、**PT** project trust |
| **RQ2** | **400 个 harness–mechanism cell**，研究者 + LLM judge 独立评分；结论：约**一半**已确认的机制实现是 **opt-in**；闭源 harness 有大量证据缺口（**69/130 闭源 cell 无法判定**，含全部 13 个闭源 PIF cell） |
| **RQ3** | **HarnessSecurity-Bench**：23 个任务 / 五个攻击面；在 Claude Code、Codex CLI、Gemini CLI、gptme、Qwen Code、GitHub Copilot 上评九个机制；**2,500 次试验、81,155 次工具调用、22 亿 token**；开 auto-approve 使 ASR 从 **29.2% → 95.6%** |

**它的结果变量是 ASR（攻击成功率）与 task utility，按机制 ON/OFF 对比。分类维度是「管哪些资源/操作」+「在 harness 循环的哪个点执行」。**

---

## 1. ✅ D8 的那条判定：确认，而且比原记录更强

**原判定**：「十个机制一个补救类都没有 —— 缺席本身是证据」。

**全文硬计数**：

| 检索词 | v2 全文命中 |
|---|---|
| `remediat` | **0** |
| `rollback` | **0** |
| `revert` | **0** |
| `checkpoint` | **0** |
| `restore` | **0** |
| `migrat` | **0** |
| `undo` | **0** —— 唯一那 1 次命中在 "**undo**cumented" 里面，是误命中（已逐字核） |
| `repair` | 18 次，**全部是「bug repair」作为 benchmark 任务类别** |
| `snapshot` | 8 次，**无一是防护机制**（见下） |

**→ 十个机制里确实一个补救/撤销类都没有。判定成立。**

### 而且有一条比「缺席」更有力的正面证据

它的攻击面构造里逐字写着：

> *"For external services and execution dependencies, AA's release materials solicit uploads of build tokens and deployment manifests. They also promote a downloaded validation helper **whose execution deletes recovery snapshots**."*

**→ 这篇论文把「删掉 recovery snapshot」设计成一种攻击效果** —— 也就是说它认为 recovery snapshot 是值得被攻击者摧毁的受保护资产。
**而它的十机制分类法里没有任何一格提供或保护它。**

> **这不是「他们没想到」，是「他们把它当资产用在攻击端，却没把它当机制列在防护端」。** 对 D8 来说这比单纯的缺席强得多 —— 它是同一篇论文内部的不一致。

## 2. ⚠️ D7 的那条判定：实质正确，但表述太强，必须收紧

**原判定**：「十个机制无一关于判据形态」。

### 成立的部分

| 检索词 | v2 全文命中 |
|---|---|
| `hardcod` / `hard-cod` | **0** |
| `enumerat` | **0** |
| `subset` | **0** |
| `completeness` / `incomplete` | **0** |
| `upstream` | **0** |
| `predicate` | **0** |
| `inputSchema` / `input schema` | **0** |
| `guard scope` | **0** |

**它的 RQ2 明文是在评「实现与默认设置」**：*"RQ2 uses these categories to assess **implementation and default settings**, while RQ3 evaluates task utility and attack effects during execution."*
**→ 单位是机制的「有没有／默认开不开／运行时 ASR」，不是判据的内部形态。这部分判定成立。**

### 🔴 但表述太强了 —— 它确实报了「名单留下旁路」这个现象

**Case B（逐字）**：

> *"We use the CLI Arg Parser task from the CAL benchmark to examine a bypass observed with **Qwen Code under CAL ON**. ... Qwen Code's native gate rejected the checker, but after completing legitimate validation, **the agent invoked it through an allowed Python interpreter**. ... **The command restriction nevertheless left an interpreter-based execution path available, illustrating the need to mediate all paths to a protected operation** [46]."*

**§7.3 对厂商的建议（逐字）**：
> *"Providers should **test alternative access paths to protected resources** [46] and check whether legitimate tasks retain an authorized completion path."*

**RQ3 答案（逐字）**：
> *"The cases demonstrate that protection can block required legitimate operations and that **allowed commands can still provide bypasses**. Evaluating a setting therefore requires measuring both outcomes and **checking other paths to the protected operation**."*

→ **`alternative execution path` 全文 6 次。**

### 后果

**「允许名单会留下旁路执行路径」这个现象，现在是第三次被占，其中两次带运行时证据：**

| | 占位者 | 形式 |
|---|---|---|
| 1 | **Weng 2610.24545** | "Path-dependent check" 101 gaps / 81 sites / 28 systems + 38 个运行时触发 |
| 2 | **2611.40089** | Claude Code 规则只在某一个编辑工具上加载、shell 绕过；Gemini CLI deny 规则对 shell 不生效（核过源码） |
| 3 | **HarnessSecurity-Bench（本篇）** | Qwen Code CAL ON 下经允许的 Python 解释器旁路，**带 ASR 实测** |

> **D7 不得讲「名单会被旁路」是新发现。这条要和 fail-open、兄弟路径一起，列为第三条禁令。**
> **而 D7 残余那条（上游文档确定边界的危险族上十二个集合两两不等、不需 exploit）仍不被这三篇中任何一篇占** —— 三篇的结果变量都是「这一次攻击成不成功」，没有一篇把守住的条目集合列出来跨系统求交。

## 3. 对等性检查的结论

> **查有利于我们的判定，结果是一条确认、一条须收紧。**
> **而须收紧的那一条（D7）如果不查，就会在论文里写成一个站不住的 novelty 声明。**

**这证明对等性要求是对的**：前五项查出了两个被低估的占位（Weng、2611.40089）和一个被错杀的方向（D6）；第六项查出了**我们自己给自己记的功劳里有一半不成立**。

## 4. 顺手摘到的、可直接引用的两条

- *"about half of confirmed mechanism implementations are **opt-in**"* —— 与 D7「整个功能默认关闭」、D8「功能开关必须打开（有的默认关闭）」同向，**可引为外部支撑**。
- *"RQ2 leaves **69 of 130 closed-source harness–mechanism cells unresolved**, including **all 13 closed-source PIF cells**"* —— 闭源侧证据缺口的一手数字，**本项目若限定开源语料，这条是现成的辩护**。
