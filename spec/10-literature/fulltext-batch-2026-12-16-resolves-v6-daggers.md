# 全文取证批次 — 2026-12-16（解 v6 的五个 †）

本批共 15 篇全文由子智能体自取 PDF、自行 `pdftotext` 抽取、逐行通读产出。
**用途：解掉 v6 中以 † 标注的待核项。** v6 已归档为 `../05-proposal/history/PAPER4-repair-scope-testing-zh-v6.md`，其后继 v7 已扶正为现行稿 `../05-proposal/PAPER4-repair-scope-testing-zh.md`，† 即在该稿中撤销。
v6 原第 874 行写明「[1]–[28] 和 [34] 的台账记录来自项目原稿，不能理解为本次已重新通读全部原文」，
并在 [1] 条目下注「正文记录已取得全文，早期文献表写未取全文，待按项目台账核对」——
**本文件即该核对的结果。**

## 一、五个 † 的处置

| v6 标注 | v6 写的阅读层级 | 本批实得 | 处置 |
|---|---|---|---|
| 代码克隆谱系 [1] † | 「阅读记录待核」 | **全文逐行**（ESEC/FSE 2005 会议版 10 页 8,596 词，+ UW TR 版交叉核对） | **†  可撤** |
| 从示例学习系统性编辑 [2] † | 「阅读记录待核」 | **全文逐行**（ICSE 2013，10 页 9,706 词） | **† 可撤** |
| 生成测试固化错误行为的风险 [11] † | 「具体判定规程待核；原评估集待核」 | **全文一手**（arXiv:2610.11835v1，20 页 11,536 词） | **† 可撤** |
| 自动补丁评估与过拟合 [26] † | 「**未取全文，L14**」 | **全文一手**（arXiv:1909.13694v3 = EMSE 2021，45 页 18,743 词） | **† 可撤** |
| 相近技能之间的适用范围与契约冲突 [27] † | 「**未取全文，L20**」 | **全文逐字**（arXiv:2606.10388v4，12 页 10,061 词，含附录 A/B/C；Figure 1–3 已渲染为图像查看） | **† 可撤** |

另：**补充补丁 [3]** 全文逐行（MSR 2012，10 页 7,289 词）+ EMSE 2017 扩展版**部分读**（仅 §4.4/§4.5/§5/§6 开头逐字，其余只扫过）；
**Getafix [34]** 全文（§1/2/4/5/6.1–6.4/6.7/7/8 逐字，§3.2–3.3、§4.2.1–4.2.3、§6.5–6.6 只扫过；**图未以图像查看，公式抽取失真故未引用**）。

## 二、逐篇要点（只记对本研究判决有用的）

### [1] Clone Genealogies（Kim 等，ESEC/FSE 2005）
- **问的问题**：一簇克隆代码在版本历史里怎么演变、演变模式有哪几类。
- **分析单位** clone genealogy；**结果变量** 是否含 consistent change、age/k-volatile、是否 locally unfactorable；
  **真值** CGE 工具自动判定（模式完备性用 Alloy 验证，非运行时验证）；**分母** carol 109 / dnsjava 125 genealogy（自 122/140 人工剔假阳）。
- **构造性缺口**：最底层 Code Snippet 只有 Text 与 Location 两个属性，而 CCFinder 的 parametrized token sequence
  **把标识符归一化掉**——守卫写 `vendor == "openai"` 与 `vendor == "anthropic"` 的 Text 完全相同。适用范围在表示层即不存在。
- **对本研究有利的自划界**（§7.2 逐字）：*"we could not observe the changes between each check-in or the changes that did not result in ∆LOCC ≠ 0 even if the clones' text changed."*
  → 「把守卫里的供应商名字换掉」通常不改变克隆总行数，按其自述即不可见。
- **需注意**（§6.2）：26%（carol）–34%（dnsjava）的 dead lineage 因 divergent change 而终止，是全篇唯一一处人工检查「同簇代码后来彼此走散」的原因。
  **但其分母是 dead lineages 而非复用事件，且不区分发散在动作还是守卫上。**

### [2] LASE（Meng、Kim 与 McKinley，ICSE 2013）
- **问的问题**：给几个示例编辑，能不能自动找到其他该改的位置并改对。
- **结果变量** precision / recall / accuracy，其中 **accuracy 定义为与开发者版本的语法相似度**，非行为正确性；
  **验证手段**（§VII-A 逐字）*"We check accuracy by visual inspection and compilation."* —— **目视加编译，不跑测试**。
- **不能说它「不处理条件」**：§I 明确会抽象条件中的名字，§II 的 motivating example 本身就是插入一个守卫。
  真正的缺口在于守卫被归入 E（动作）或 C（定位约束），**C 的角色是「在哪儿匹配得上」而非「该对谁生效」**。
- **必须承认它量过「一般化的代价」**：Table IV，`LASE` P=94 → `LASE AbsAll`（全抽象）P=**75**，掉 19 点；
  Table II index 12 随示例数增加 P 由 78→49→31。**本研究不得宣称无人量过一般化的代价**；可守的差别是它量工具定位精度，本研究量修复对谁生效的变化。
- **自划界**（§IX）：*"L ASE only learns from examples changed in syntactically similar ways."* → 适用范围的改写常是语义相似语法不同，按其自述连 edit script 都推不出。

### [11] On the Risks of using LLM-Generated Tests（arXiv:2610.11835v1）
- **核心数**：生成测试中 **8.4%–16.9% 为 fault-enforcing**，而 fault-revealing 仅 2.4%–4.8%（3.5–6.5 倍）；**63% 的 PR 至少含一条**。
- **根因逐字**：*"We keep the acceptance criterion of existing regression test approaches unchanged: a test is accepted only if it passes on the code the generator sees. This is the risk we study."*
  → **本研究任何「只保留在被测版本上通过的生成测试」的步骤都会继承这一污染率。** 其 §6.3 的缓解（从规格/文档/PR 描述导出预期；把失败测试报为可能的代码缺陷而非修掉或丢弃）**属方法设计，不属威胁小节**。
- **分母**：145 PR / 60,780 变异体 / 56,165 可执行 / **16,416 个已分类 (mutant, test) 对** / 2,480 传播 FE 对 / 53,288 次评估。
- **它不报自身 oracle 的精确率召回率**（真值是注入的），**无 κ**（自述类别为确定性结果、无人工改判）。
- 可借：「制造偏差而非还原真值」范式、Stage-2/Stage-3 过滤、**带删失的 Kaplan–Meier 生存分析**、99.8% 提交前复跑的循环性自检。

### [26] Automated Patch Assessment for Program Repair at Scale（arXiv:1909.13694v3，EMSE 2021）
- **唯一一篇报告自身 oracle 错误率的**：**FP 6/257 = 2.3%，召回 10/12 = 83.3%**。
  **注意：2.3% ≠ 1 − 精确率**；在被标出子集上的精确率为 10/16 = 62.5%，可从 §4.3 推出但论文未印。
- **6 个 FP 里有 5 个正是「两种行为都合法」**（浮点优化、异常位置、人类补丁本身不完美）。
- **「写宽了」在文献里有名字**：B-Overfitting = 引入回归，A-Overfitting = 修不彻底。
  **但其自动 oracle 不区分 A 与 B**（只有 §7.1 的人工事后分析区分）⇒ **这正是本研究的位置**。
- 动机引文：*"we found it is hard to determine the correctness of a semantically equivalent patch due to lacking unified assessment criteria."*
- 第二来源手法：把判决寄回原作者确认（10/10 确认）。
- Fig. 4 的粗化代价：去掉 D_exc_loc 仅损 2.2%，去掉全部异常类别损失 **56.5%** 的检出力。

### [27] Right Family, Wrong Skill（arXiv:2606.10388v4）
- **问的问题**：检索结果里有没有能力相同但契约冲突的那一个技能。
- **结果变量** Recall@K / HSR@K / CleanHit@K，**全是 0/1 的列表成员指示量**；**分母** 留出 823 units / 1,235 queries，候选池 7,615 与 774。
- **对照是作者制造的**（§3.2：改同能力同胞的对应部分），**无时间轴、无复用事件** ⇒ 构造上产不出跨复用的范围变化。
- **自划界**（§5 逐字，对本研究极有用）：
  *"They do not establish which skill an agent will select or what will happen during tool or skill execution."*
  *"HSR consequently measures exposure of the annotated sibling, not the prevalence of all incompatible skills in a registry."*
  → **它明说自己量的不是一个范围集合的大小。**
- 可引的经验证据（§4.4）：512-token reranker 输入下 **308/1,235** 的两个标记候选变成 token-identical（single-query 302/411），4,096 token 降到 61。
  **机制是截断而非提炼，引用时必须说清这一点。**

### [3] Supplementary Bug Fixes（Park 等，MSR 2012）——「问题」一列离本文最近的一篇
- §IV-B 第 2 类 *"The conditional statement of an initial fix is not correct"*，**100 例中 23 例**（EMSE 扩展版 200 例中 15%）。
  **本研究不得声称「没人注意到修复的条件会写错」。**
- **但其 porting 判定（EMSE §4.5 逐字）要求** *"more than 80 % of the lines of the added code were detected as a clone of the corresponding initial patches"*
  → **「动作照搬、适用条件被重写」的复用恰好跌破这条线**，被归入「与初次补丁不相似」而不再被单独计数。**本研究关注的事件类被其测量工具排除。**
- §V 把本研究要做的事交给了未来工作（逐字）：*"An analysis tool that represents differences in control flows of changed block might mitigate such difficulties."*
- 已被它做掉的负面结果：*"predicting a supplementary fix location using code clone analysis alone is insufficient."* **本研究只能引用，不得据为己有。**

### [34] Getafix（Bader 等，OOPSLA 2019）
- **它已经表示并量化了适用范围**：edit pattern 的 before part + code context + error context 构成机器可判定的适用条件（§4.3 逐字
  *"Such contextual code helps deciding when a pattern is applicable"*）；specialization score 即「可匹配位置数」的倒数（§5.2 逐字
  *"patterns that are applicable at fewer code locations"*），且进入排序公式。
- **三条构造性差别**：① 语义 vs 语法 —— 它把上下文逐字限定为 *"the code surrounding the static analysis warning"*（§1），
  并自承 *"Since the message is application-specific, learning to predict it is a hard problem."*（§6.2.2）；
  ② **可分离性** —— before 与 after 出自同一次反合一、共享占位符编号，「动作搬走而范围没跟着」在其表示中不可能发生；
  ③ 范围确实会变（聚类合并每步放宽），但那是算法泛化而非维护者推广，**且该放宽量从未被报告为结果**。
- **分母**：1,268 对真实 before/after 文件 / 6 个缺陷类别；部署侧 NPE acceptance **42%**，另约 60%；
  §6.7 另记 *"Around 9% of the time, a semantically equivalent fix to that suggested by Getafix was written."*

### 其余本批读完但 v6 未标 † 的
- **Argus**（arXiv:2604.10345，53 页，核心节逐字、若干节只扫过，图未以图像查看）：
  其采用的 Al Safwan 理由分类法含 `Constraints`，而 **§3.4.1 逐字** *"We found no artifact content expressing Constraints or Dependency."*
  —— 63 个真实 commit / 291 制品 / **2,602 句中实例数 0**。**分母很小，引用时须如实标。**
  **执行项：把「Constraints ≠ repair scope」写进正文前，必须读 Al Safwan 原文（Argus ref [16]/[98]），目前只有 Argus 的转述。**
- **NaturalEdit**（arXiv:2510.04494v3，全文逐字，图未以图像查看）：§4.1.2 逐字
  *"errors arose when this representation omitted or simplified key semantics, such as boundary conditions or constraints needed for correct edits."*
  —— 自然语言表示丢失边界条件有实测后果（Pass@1 均降 1.92%，最大 8.98%）。§7 自承未量化「表示有没有把意图丢了」的发生率。
- **Panthaplackel 等（AAAI 2021）**：**必须删掉「一致性检测只看单版本快照」这类说法** —— 其 just-in-time setting 就是版本对设计，且全文结论是版本对胜过单快照。
  差异不在看几个版本，而在被追踪的是一个**原子注释字符串**、判据是字符串不等号、结果变量 ∈ {0,1}。自报 17–20% 标注噪声，单标注者无 κ。
- **Rong 等（ICSE 2025）**：§VI Threats 逐字 *"a more nuanced distinction between CCI issues may be needed"* 与
  *"We find that these phenomena have not been addressed in a targeted manner in existing research so far"* —— **对方阵营自己承认的缺口，可引**。
  **引用风险：Abstract 的 65.0%/55.9% 与 Figure 3 的标注方向相反**，引用时须注明方向有歧义或只报两个数不配模式。读的是 2024-09 preprint，非 IEEE camera-ready。
- **Ma、Yang 与 Kästner（CAIN 2024）**：§3.2.2 *"55% do not cause a consistent performance drop or increase across prompts"*；
  §3.2.3 *"Almost always (87.9%) when overall accuracy improves in an update, at least one previously correct prediction regresses."*；
  §3.2.5 90% 的退化落在 toxic 讨论上而该类仅占 42.5%。
  **「一次变更让一批变好一批变坏」在 prompt 侧 2024 年已做掉，本研究只能引用。** 其 §4.1 自承切片依赖外部元数据。
- **Liu 等（ASE '26）**：**书目更正 —— 标题是 *From Plan to Action: How Well Do Agents Follow the Plan?*，不是 *Evaluating Plan Compliance…*；arXiv:2604.12147v3，轨迹数 21,120（网传 16,991 来自旧版本）。**
  其 PPC = |Φ ∩ 出现过的 phase| / |Φ| **在形式上就是集合覆盖率**，本研究不得主张「把范围表示成集合并测量」在形式上新；
  差异在集合的所指（制品中被发现的适用条件 vs system prompt 规定的流程相位）。§8 构造效度逐字
  *"may omit fine-grained or project-specific actions"* —— 供应商特有的兼容性分支正落在它明说会被抽象掉的那一层。

## 三、本批不改变的判决

按 `../00-active/Research_Gap研究缺口判断指南.md` 的五个问题重判（见 `重判-按指南五问-2026-12-16.md`）：
**17 篇全文中，研究问题与本研究相交的为 0 篇。** 本文件只解阅读层级的 †，不改变该结论。

## 四、未落盘的限制

本批报告由子智能体在会话内产出，**原始 PDF 与抽取文本位于 `/Users/wei/.claude/jobs/177c4e01/tmp/` 下，随任务清理而消失**。
上表的页数与词数来自各报告自述，**未在本文件写作时重新核验**。
引用具体结论前按所标节号复核原文。
