# 全文阅读：Rahman et al. 2609.22610 —— 它不占 D6，之前的 kill 作废

**读的是什么**：`arXiv:2609.22610v1 [cs.SE] 18 Sep 2026`
**标题**：*Does Order Matter? An Empirical Investigation into the Impact of File Ordering on Code Review Effectiveness*
**作者**：Md Shamimur Rahman, Zadia Codabux, Chanchal K. Roy（University of Saskatchewan）
**层级**（2026-12-12 改写，**只降不升**）：**◐ 全文抽取文本在手（HTML v1 → 15,583 词），逐字读过的是列出的那几节** —— **§4 方法、§5.3 RQ3、§6.1、§7.2、§8 threats 逐字读过**；**§1–§3、§5.1–§5.2、§6.2 以后不在那张清单上，本记录未声明读过**。
**本地副本**：`/private/tmp/.../scratchpad/rahman/full.txt`（会话目录，不持久）

> 🔴 **与 `fulltext-weng-2610.24545-*.md` 同一处缺陷（2026-12-12 核）**：原来这里写「**全文**」，而括号只列了几节 —— **于是 §3③ 那几个「0 次」无法判断是「grep 跑过全部 15,583 词」还是「只在抽读的那几节里没看见」。**
> **本次无法回核**（本地副本在会话目录，已不存在）。⚠️ **待核：§3③ 的关键词检索跑在全部抽取文本上，还是只在逐字读过的那几节上？**
> **要紧之处**：本篇的结论是**撤销一条 kill**，而撤销的四条理由里 **③ 完全建立在词频 0 次上**（见 §3③ 就地加注）。按本项目「说别人占了和说别人没占门槛必须对等」（本文件 §6）的规矩，**撤销 kill 的理由也不能靠词频承重**。好消息是 ①②④ 三条都由逐字自陈与构造承重，**不依赖任何 0 次**，所以撤销 kill 的结论不受影响。

> **为什么读**：此前 D6 被判「体裁被占四遍、而且**它的设计就是我们的设计**」而不该成篇。
> 四篇里三篇（Nejati ICSE'23、Thongtanunam MSR'15、Kansab EMSE）是全文读的，**承担最致命那条的这一篇只读了摘要 + intro**。

---

## 结论

> ## **它不占 D6。曝露变量根本不是同一个东西，而且它的稳健性检验把 D6 研究的那批文件按扩展名剔掉了。**

**之前那条 kill 作废。**

---

## 1. 它实际做了什么

| | |
|---|---|
| **语料** | 330,343 个多文件 PR / 756,814 个 file instance / **182 个 GitHub 项目**（133 个 Apache：≥500 star、≥5,000 commit；49 个 SEART：≥10,000 commit、≥100 contributor、≥10,000 star）；Java/Python/C/C++/JavaScript，**偏 Java** |
| **曝露变量** | **文件在 PR 里的默认呈现位置**（按路径字母序）。逐字：*"file position in this study should be interpreted as the default presentation position and a meaningful **interface-level exposure**"* |
| **结果变量（RQ1/2）** | **latent bug** —— 文件在紧随的 bug-fixing PR 里又被改 |
| **结果变量（RQ3）** | **该文件是否收到任何 inline comment**（hurdle 第一段 logistic）+ **收到几条**（第二段 Poisson） |
| **模型协变量** | 逐字：*"We fit two specifications: a baseline model that includes only **buggy status**, and an extended model that adds **PR size**"* —— **就这两个** |
| **主结果** | 位置：latent bug 率 position 1 的 **56.7%** → position 30 的 **61.5%**；PR 大小：非线性，**约十个文件时风险最低**，两端都抬高 |
| **那个 8.7%** | **是 PR 大小 → 收到评论的 odds**，不是位置、不是文件类别：*"Each additional file in a PR decreased the likelihood of receiving a comment by 8.7% (coefficient = −0.092, odds ratio = 0.91)"* |
| **"attention-effectiveness gap"** | 他命名的：收到更多评论的文件**并没有更少**地卷入后续 bug fix（>57% 仍被卷入）→ **可见的 review 活动 ≠ 缺陷被防住** |

## 2. 哪些是真被占的

**这几条必须认，而且 D6 若成篇必须引用并差异化：**

1. **"attention-effectiveness gap" 这个名字和这个发现是他的** —— 评论量不等于缺陷防护，已在 33 万 PR 上量过。
2. **PR 大小稀释注意力（8.7%/文件）是他的。**
3. **「PR 内逐文件」这个分析单位 + hurdle 模型处理零膨胀**，作为**技术手段**他已实例化。
4. **位置偏置（positional bias）整条线不是他起的**（Baum ASE'17、Fregnan、Bagirov 在前），但他是**第一个把位置连到 latent defect 的大规模研究**。

## 3. 哪些不占 —— 而这是推翻 kill 的四条

### ① 曝露变量不同，而且不是近似不同

他测的是**界面位置**（字母序路径排在第几）。
D6 测的是**文件的语义角色**（载体类别）。

**这两个变量在他的论文里连协变量都不是** —— 他的模型里只有 `buggy` 和 `PR_size`。
**他自己把文件语义性质列为未控制的混淆**，逐字：

> *"The observed association between file position and latent bug likelihood **may partially reflect file-intrinsic properties** that correlate with alphabetical naming conventions rather than a positional mechanism per se. For instance, files that appear early under alphabetical ordering **may more often be core abstractions or shared utilities**..."*

→ **他把「文件是什么」当成自己结果的威胁，而那恰好是 D6 的自变量。**

### ② 他的稳健性检验把 D6 的研究对象剔掉了

> *"we repeat the analyses on a **restricted subset of programming and logic implementation files (filtered by extension)** and observe consistent patterns, suggesting the results are not driven solely by heterogeneous file types."*

→ 他处理「文件类型异质」的办法是**按扩展名只留实现代码**。
**而非代码的配置/schema/数据载体文件，正是他筛掉的那一批，也正是 D6 研究的那一批。**
**他不是测了它然后得出结论，他是把它移出了语料。**

### ③ 语料里没有 LLM agent system，一个都没有

`harness` **0 次**；`LLM` / `coding agent` / `AI agent` **0 次** —— ⚠️ **本次检索所及，召回未知；本篇是抽读到可判层级，不是全文通读**（口径见文件头）。
**承重的不是这几个 0，而是它自己写下的选样门槛**：语料是 Apache 基金会 + ≥10,000 commit / ≥100 contributor / ≥10,000 star 的成熟仓库 —— **这套门槛结构上排除几乎所有 agent harness**（绝大多数仓库年龄不足两年）。**即使那几个 0 全部作废，这条门槛论证仍然成立。**

### ④ 他的 §7.2 把 D6 的方向明文写成 future work

> *"Future work should **distinguish whether observed comments primarily address surface-level concerns such as style and formatting, or reflect deeper semantic evaluation**."*
> *"Subsequent studies can compare dependency-aware, risk-prioritized, module-based, or **semantically grouped** orderings against alphabetical ordering..."*

而他的 construct threat 自己封了口：

> *"our RQ3 findings should be interpreted as evidence about **visible review interaction** rather than a direct measurement of reviewer cognition or **semantic scrutiny**."*

## 4. 读完之后它对 D6 的作用反过来了

**原来以为它是 D6 的死因。实际上它给 D6 提供了一条承重前提。**

D6 测到的是：**载体文件收到的人类行内讨论是普通代码的 2.04 倍**（95% CI [1.65, 2.53]），方向**与「重要制品被轻放」的体裁预期相反**。

此前这个反转被当成「D6 的主张被自己的数据推翻了」。
**但按 Rahman 的主结果，「收到更多评论」恰恰不等于「缺陷被防住」** —— 他在 33 万 PR 上量出收到更多评论的文件**仍有 >57% 卷入后续 bug fix**。

→ **所以 2.04× 不是「载体文件没问题」的安心证据。**
→ **Rahman 提供的正是让这个 2.04× 不构成安心的那条外部依据。** 这是**接续**而不是**撞车**。

## 5. D6 现在的真实状态（不美化）

**kill 撤销 ≠ D6 变强。** 撤销之后它回到按自身条件受评，而它自身的开放项是：

| | 状态 |
|---|---|
| **判据 1 问题重要** | 需要重写 —— 不能再讲「载体文件被轻放」（被自己数据否了），要讲「注意力按语义角色分配，而按 Rahman 更多注意力并不等于防住」 |
| **判据 2 gap** | **本次核实：不被占。** 曝露变量、协变量、语料、作者自划界四处都不占 |
| **判据 3 可测** | ⚠️ **真实开放项**：差异轴（载体类别内部按波及面的梯度）**目前只有 3 个仓库两臂都有 → 未测**。可加仓库（用户已批准扩大仓库数） |
| **判据 4 motivation** | 有，**2.04× 本身就是**，而且现在有了让它刺人的外部依据 |

## 6. 这次栽的是同一个坑

本项目 `MEMORY.md` 里已有一条「读全文再说没人做过」，起因是 APSEC 那篇全文到手后**缺席的那一块恰恰是推翻主张的那一块**。

**这次是镜像版本**：全文到手后，**「被占」的那一块恰恰是不被占的那一块**。

> **教训升级版**：占位判定的两个方向都要全文 —— **说别人占了**和**说别人没占**，门槛必须对等。
> 而**「别人占了」这个方向更危险，因为它杀掉的方向不会再被人检查。**
