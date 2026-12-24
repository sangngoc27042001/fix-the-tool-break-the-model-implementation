# 全文阅读：D5 的两条腿（Abraham & Bucknall / Kim）—— 都不占安装侧，但 Kim 冲的是 D1

2026-12-12。**补读清单第 4 项。**

> **「原层级」列已拆开（2026-12-12 修）**：原来 A&B 那一格同时装着**两份不同的记录** —— 审计当时的误记，与被审计文件（D5）自己的正确记录 —— 一格两义，读者无法分辨哪一份是层级、哪一份是对层级的更正。现分为两列。

| arXiv | 标题 | 原层级（**被审计文件 D5 自记**） | 审计当时的记载（**误记，已更正**） | 现层级 |
|---|---|---|---|---|
| **2608.11803** | *Silent Updates: Measuring and Closing the Post-Deployment Disclosure Gap*（Abraham & Bucknall） | **全文（本人）** —— D5 相关工作表第 77 行明写 | 「未明确记录」 ❌ **错**，审计凭记忆填的 | ✅ 全文（本次复核） |
| **2609.31288** | *When the Model Retires: An Empirical Study of LLM Migration in Open-Source Applications*（Kim） | **摘要 + 方法（D5 自陈）** | —（无误记） | ✅ 全文 |

> **审计自身的一处错误**：我把 A&B 列为「层级未记录」，而 D5 的相关工作表第 77 行明写「全文（本人）」。
> **教训**：审计阅读层级时必须先读被审计文件自己的层级记录，不能凭记忆。

---

## 1. 硬计数：两篇都一次没碰安装侧

| 检索词 | A&B 2608.11803 | Kim 2609.31288 |
|---|---|---|
| `install` / `installed version` | **0 / 0** | **0 / 0** |
| `end user` / `end-user` | **0** | **0** |
| `distribution channel` / `release channel` | **0** | **0** |
| `npm` | **0** | 3（**全部在 related work 里引别人的 npm 研究**） |
| `pypi` | **0** | **0** |
| `docker` / `container image` | **0** | **0** |
| `version share` | **0** | **0** |
| `technical lag` | **0** | **0** |
| `coding agent` | **0** | **0** |
| `harness` | 1 | 1 |

> **D5 对两篇的刻画经全文核实准确**：*"Kim 与 Abraham & Bucknall 完全没有分发维度"*。**判据 2 在这两条腿上成立。**

## 2. D5 的核心防御引文：逐字核对通过 ✅

D5 对最硬那条反驳（「这不就是依赖升级滞后吗」）的防御，压在 A&B 的一句话上。**逐字核对无误**：

> *"All nine providers expose dated or otherwise versioned identifiers through their APIs (V1=9/9). Five of nine document a snapshot-pinnable identifier in product documentation (V2=5/9). **Only two of nine publish a centralized mapping from alias identifiers such as `gpt-5` or `claude-sonnet-4-6` to the dated snapshots those aliases currently resolve to (V3=2/9).**"*

而 D5 标注的「同文另一处自相矛盾、勿引」也确认了，**并且比 D5 记的更具体** —— 矛盾在**同一句之内**：

> *"Only **four** of nine publish version-level behavior change documentation (**C2=3/9**)"* —— 散文写 four，代码写 3/9。

**→ D5 的「勿引」标注是对的，而且该标注应改为「C2 那一句内部自相矛盾」，不是「V3 与 C2 互相矛盾」。**

A&B 另有**三家厂商**的一手文档支撑可直接引用（本次新摘。**计数口径 2026-12-12 修**：原来这里写「两条支撑」，而第二个 bullet 里装了 Anthropic 与 Google Vertex AI 两家，与紧接的结论句「三家厂商」对不上 —— 现按**厂商**拆成三条，与结论句统一）：
- **DeepSeek** changelog：`deepseek-chat`/`deepseek-coder` 为向后兼容保留**同时**被升级到 V2.5；
- **Anthropic** 文档：alias 指向 recommended version 且 *"update over time"*；
- **Google Vertex AI**：*"the auto-updated alias of a Gemini model always points to the latest stable model"*。
→ **「端点没有可钉的版本号」这条有三家厂商的一手文档支撑，不只一个评分。**

## 3. ⚠️ 但 Kim 比 D5 给它的一行字强得多，而它真正冲的是 **D1**

**Kim 的实际规模**：22,555 个提交 / 17,703 个非 fork 仓库（2024–2026），5,139 个匹配到官方退役事件；两名独立编码者在分层抽样 300 上 **κ = 0.89–0.95**，全部估计按标签重加权。

**它的主结果**：
- **82%（95% CI 79–84）的迁移提交发生在停服日之后** —— *"after the application had started failing"*，且与仓库流行度、以往退役经历、**有没有服务商抽象层都无关**
- 剂量反应：**89%**（Anthropic 60–114 天通告）vs **13%**（OpenAI 一年期 Assistants API 通告）；通告长度每增加一个 e 倍，停服后迁移的 odds 降约四分之三
- 迁移工作量：prompt-only 中位 **6 行** → fine-tuned 近 **700 行**
- 只有 **8%** 的迁移换了服务商

### 🔴 必须进 D1 相关工作的那一条

> **"Model identifiers are hard-coded in 94% of migrating applications"**

**D1 的主张是「兼容性修复的作用域按服务商身份枚举」。Kim 在生态规模上量了「模型标识符被写死」。**
这**不是**占位 —— 两者的单位不同：**Kim 的单位是应用代码里的模型标识字符串；D1 的单位是 harness 修复/守卫的判据按什么索引。** 但**评审一定会问**，所以 D1 必须引它并差异化。

### Kim 自己的 threats 反过来支撑 D5

> **Recall**: *"We observe only migrations whose commit messages name the retired identifier; projects that **migrate silently, or never migrate (abandoned projects), are under-represented**."*
> **Construct**: *"an application that stopped using the model before shutdown and only cleaned up its code afterwards is misclassified as reactive."*

→ **Kim 测的是提交，所以静默迁移与废弃项目在他的仪器里不可见。** 这正是 D5 的安装侧测量所在的那个洞。
→ 而 Kim 自陈 *"Our results supply that **missing denominator**"* —— 他认领的是**迁移迟滞**的分母，不是**安装版本**的分母。两个分母不冲突，但 D5 必须把这句话正面处理，不能让评审以为分母已被认领。

### Kim 另外两条与别的方向相关

- *"whether abstraction layers such as LiteLLM or provider gateways ... also reduce migration effort"* —— 他把抽象层当协变量测了，**结论是不减少停服后迁移的比例**。这与本项目把 adapter layer（litellm、Portkey）列为非 agent 对照类相关。
- *"a non-trivial share of retirement-induced failures were themselves **silent**—caught by exception handlers and surfaced as if they were model output"* —— **这是一个 fail-open 形态的发现**，层级与 D7 不同（服务端退役 vs 守卫判据），但同族。

## 4. 对 D5 的裁定

> 🔴 **口径更正（2026-12-12）**：本节标题原为「**本次只能裁一半**」，判据 1 原记 `⏳ 本次未解决……须等第 5 项 Decan 自读复核`。**那个 ⏳ 已经作废** —— 它等的「第 5 项」**就是本文件自己的附录**（「附：第 5 项 Decan 自读复核（**同日完成**）」）。**附录在后、同日完成，所以主表的 ⏳ 是过时的**，下表判据 1 已按附录 §4 更新。
> **留下这条说明的理由**：原先的 ⏳ 不是「当时未知」，而是「同一份文件里前后两处对同一条判据给出了相反裁定」。按本项目规矩，作废一条裁定必须写出它原先是什么、为什么作废，不能直接覆盖。

| 判据 | 本次结论 |
|---|---|
| **1 重要** | ✅ **已解决（2026-12-12 更新，见本文件附录 §4）。** agy 的攻击（「technical lag 文献本来就在量发布后的滞后」）落点是 **Decan / Chinthanet**，不是这两篇；**而第 5 项 Decan 自读复核已于同日完成，就在本文件的附录里** —— 结论：**agy 对判据 1 的攻击不成立**（技术滞后要的三个前提 —— 依赖方包、版本约束范围、允许版本集合 —— 在 D5 的对象上一个都不存在；且 Decan 的 threats 自己把用户显式选版本判为 out of scope 并自陈报的是下界）。**但 D5 自认的那条叙事层反驳（「装机版本分布只是技术滞后的一个更难测的下界」）仍未解决**，见附录 §3。 |
| **2 gap** | ✅ **这两条腿上成立。** 硬计数确认两篇都零涉安装侧；D5 的刻画准确；核心防御引文逐字通过 |
| **3 可测** | ⏳ **本次未涉及。** agy 的 65.3% / last-week-only / 端点漂移三条是可行性质疑，与这两篇无关 |
| **4 motivation** | 不受影响 |

## 5. 本轮新增待办

1. **D1 必须引 Kim 2609.31288 并差异化**（94% 写死模型标识符）。此前 D1 的相关工作里没有它。
2. **D5 的 A&B「勿引」标注要改**：矛盾在 C2 那一句**内部**（four vs 3/9），不是 V3 与 C2 之间。
3. **D5 必须正面处理 Kim 的 "Our results supply that missing denominator"**，说明两个分母不是一个。
4. **审计表自身要修**：A&B 的层级 D5 早已记为「全文（本人）」，我的审计记错了。

---

# 附：第 5 项 Decan 自读复核（同日完成）

**取得方式**：第一作者个人主页自存 PDF（`decan.lexpage.net/files/ICSME-2018.pdf`，458 KB，Unpaywall 判 non-OA，故走作者自存）。
**论文**：Decan, Mens, Constantinou, *On the evolution of technical lag in the npm package dependency network*, **ICSME 2018**。
**原层级**：并行子调研代读，D5 自陈「**非本人阅读，落笔前须自读**」。**现层级：✅ 本人全文（pdftotext -layout，9,595 词）。**

## 1. 那句自划界：逐字核实通过，且确认在 threats 一节 ✅

> *"In practice, a user can install or depend explicitly on a release that is not the latest available one. In that case, the technical lag could be higher than the one we computed for that release. **Since this potentially higher technical lag is a consequence of an explicit choice made by the user (and not by the maintainer of the package), we consider that it should not be taken into account in our analyses.** The values we reported are therefore more representative of the inherent technical lag of a package, and **can be considered as a lower bound of the technical lag that can be observed in practice.**"*

**D5 的引用是忠实的**（省略号处省掉的是 *"more representative of the inherent technical lag of a package, and"*，省略已标注）。
**D5 唯一的正面立足点现在是一手的。**

## 2. 但真正决定性的是它的**构造单位**，而这条此前没被记下来

> **技术滞后的定义**：`Δt(r, t) = max{ Δt(d, t) | d ∈ rdeps }` —— **一个 release 的技术滞后 = 它所有依赖诱导的滞后的最大值。**
> 而整个构造的前提，论文自己写：*"Based on such **constraints** and a set of allowed installable versions, the latest allowed version of the required package is installed and used by **a dependent package**."*

**所以技术滞后需要三样东西才能算出来**：① 一个有声明依赖的**依赖方包**；② 一个**版本约束范围**；③ 该约束允许的版本集合。

**硬计数**：`download` **0 次**、`end user` **0 次**、`end-user` **0 次**。
**语料**：120,084 个包 / 1,447,709 个 release / **8,044,034 条包之间的运行时依赖** —— 纯依赖网络。

### 这对 agy 那条攻击的意义

agy：**「technical lag 文献本来就在量发布后的滞后，所以 D5 的判据 1 没推翻常识。」**

| | 判定 |
|---|---|
| 「它在量发布后的滞后」 | ✅ **字面成立** |
| 「所以 D5 判据 1 不成立」 | ❌ **不成立。** 技术滞后量的是**依赖方包因自己声明的约束而落后于上游**，因果主体是**依赖方维护者**，分析单位是 `d ∈ rdeps`。D5 的对象是**终端用户经十三条渠道安装一个应用** —— 没有依赖方包，没有声明约束，没有允许版本集合。**不是同一个量换了场景，是这个量在这里的三个前提一个都不存在。** 而论文的 threats 自己把用户显式选版本判为 out of scope 并自陈报的是下界 |

**→ agy 对 D5 判据 1 的攻击，按全文核实不成立。**

## 3. 仍然没解决的那条（D5 自己也这么说）

D5 §8 逐字：*"但评审仍然可以说，装机版本分布只是技术滞后的一个更难测的下界。**这条我们没有解决。**"*

**这条仍然成立。** 它是一个**叙事层**的反驳（「同一个现象、不同人群」），不是构造同一性的反驳。D5 的反制是 65.3% 不可观测 + 端点无版本号（已由 A&B 的 V3=2/9 与三家厂商一手文档支撑）。**强弱留三方判。**

## 4. 本项小结

| 判据 | 本次结论 |
|---|---|
| **1 重要** | ✅ **agy 的攻击不成立**（技术滞后的三个前提在 D5 的对象上都不存在）。但 D5 自认的那条叙事层反驳仍未解决 |
| **2 gap** | ✅ 两条腿（A&B / Kim）+ Decan 四处核实均不占安装侧 |
| **3 可测** | ⏳ **仍未解决** —— agy 的 65.3% / last-week-only / 端点漂移三条与文献无关，是仪器问题 |

## 5. 补读清单状态

| | 项 | 状态 |
|---|---|---|
| 1 | Rahman 2609.22610 | ✅ 占位不成立，D6 的 kill 作废 |
| 2 | Weng 2610.24545 | ✅ 占位成立且远超原记录，D7 判据 2 不成立 |
| 3 | 五篇恢复类 | ✅ D8 主张一被四篇占透；主结果不被占；捞到漏掉的 collider 2611.40089 |
| 4 | A&B 2608.11803 / Kim 2609.31288 | ✅ 都不占安装侧；**Kim 的 94% 写死模型标识符须进 D1** |
| 5 | Decan ICSME'18 自读 | ✅ 引文逐字通过；**agy 对 D5 判据 1 的攻击不成立** |
| **6** | **HarnessSecurity-Bench 2610.07639** | ⏳ **唯一剩下的** —— 两条**有利于我们**的判定也该在全文上确认 |
