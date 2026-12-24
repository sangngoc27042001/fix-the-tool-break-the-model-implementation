# Testora 全文取证（L25）

2026-12-16

**取到层级：全文一手。** 来源 `https://arxiv.org/html/2503.18597v3`（正文 9,973 词，参考文献 3,106 词）。单作者 Michael Pradel（CISPA / Stuttgart）。arXiv abs 页 comments 字段逐字为 `"Accepted at IEEE/ACM International Conference on Software Engineering (ICSE) 2026"`，v1 2025-03-24 / v2 2025-07-28 / v3 2025-11-06。

## 取得路径（四条逐一记录）

| URL | 结果 |
|---|---|
| `https://doi.org/10.1145/3744916.3764527` | 302 → `dl.acm.org/doi/10.1145/3744916.3764527` |
| `https://dl.acm.org/doi/10.1145/3744916.3764527` | **HTTP 403 Forbidden，响应体未取回。属 bot 拦截 —— 不能据此断定它是收费墙；ACM 侧 open/paywall 状态未确认** |
| `https://arxiv.org/html/2503.18597v3` | 200，324,840 bytes，**本记录的唯一正文来源** |
| `https://github.com/michaelpradel/Testora/raw/main/ICSE2026_paper.pdf` | 200，626,669 bytes，camera-ready 公开可下（仅 HEAD 验证，**未下载、未与 arXiv v3 逐字比对**） |

## 读到什么层级（本条是重点，不许简化成「全文」两个字）

**逐字读完**：Abstract；§1（含 Figure 1 文字）；§2.1–§2.6.2 全部（含 §2.5 四个步骤与两个脚注、§2.6.2 五个问题全文）；§3 引言与四个 RQ；§3.1 四个小节全部；§3.2、§3.2.1（含 Figure 4、5 代码）、§3.2.2（含 Figure 6）；§3.3；§3.4；§3.5；§4.1；§4.2；§5 四个小节全部；§6；Data Availability。Table 1、3、4、5 全部单元格数值逐个读过。

**只做结构化提取、未作行文精读**：Table 2 的 30 行（七个字段内容完整，但是表格 dump）。

**完全没有看到**：
- **Figure 2（流程图）、Figure 7（tokens 箱线图）、Figure 8（time 箱线图）是图像，未查看。** §3.5 中关于 Figure 7/8 的结论来自正文叙述，不是读图。
- 参考文献列表未逐条读（只在 §5 行文中读到 author-year）。
- Acknowledgments 之后未读。
- **camera-ready PDF 未与 arXiv v3 逐字比对。** v3 即录用版是**推断**（comments 字段 + 2025-11-06 提交于录用之后），**不是验证**。

> 本条按「哪几节逐字读过、哪几节只扫过、哪些根本没看」三分法写，是对本项目反复出现的「标注写全文、括号里只列几节」缺陷的反面做法。

## 一、它的 oracle 是什么

**意图来源**（§2.1 把 PR 形式化为五元组 `pr = (t, d, Δ, m_c, m_d)`；§2.6.1 列出九项 context）：PR title、description、diff、commit messages、讨论评论，加上测试用例、两版输出、以及被调函数的 docstring。

**没有「意图抽取」这个步骤。** 原文整段进 prompt，由 LLM 回答五个固定问题，五个答案做 **AND**：任一门不过即判 `intended`。只有第五问真正用到自然语言意图，Q1–Q4 是四个独立的 false-positive 过滤器。

> *"Our key insight is to address these challenges by providing an LLM with the natural language information provided in the PR, such as the PR title, description, and commit messages."*（§2.6）

**docstring 不是意图来源**，是「这个测试的调用合不合法」的判据（§2.6.1 末句明写 pre-conditions），用 LSP 取。

**粒度错配，靠 LLM 自己跨**：预期是「整个 PR 一段自由散文」，判定发生在「单个行为差异」`(c, o_old, o_new)` 上，对外输出又回到 PR 级二值。

**oracle 自己的准确率**（§3.4 + Table 5）：默认 GPT-4o-mini multi-question **precision 55% / recall 67% / F1 60%**。真值是**一位资深研究者两遍标注的 164 条**（139 intended / 25 unintended），**单标注者、无第二编码者、无 Cohen's κ**，§4.2 自认 threat。

**反直觉实测**：multi-question 并不总赢 —— GPT-4o 上 single-question F1 更高（71% vs 53%），作者选 multi-question 的理由是 precision/recall 更平衡。**照搬这个结构必须自己做消融。**

## 二、它怎么处理「两种行为都合法」—— 靠排除，不靠推理

**它没有「可接受输出集合」这个概念。** 五道排除，分散在三节：

1. 生成阶段 prompt 就禁止不确定性（§2.4.2）
2. 比较是**精确字符串相等** `o_old = o_new`，**没有等价关系**（§2.5）
3. 两边都抛异常就丢弃（§2.5 step 1）
4. 重跑一遍杀 flaky（§2.5 step 2）
5. Q1 把 minor 差异、Q2 把非确定性归入 `intended`（§2.6.2）

**artifact 的 `SelectExpectedBehaviorPrompt` 强制二选一**：

> *"Which of the two outputs is the expected behavior of the example? Explain your reasoning, and then write in `<ANSWER>` and `</ANSWER>` tags either "Output 1" or "Output 2"."*

**没有「两个都对」这个选项。** 这是 Testora 的 oracle 搬过来最大的一处缺口。

**对我们的直接后果**：它的 **Q2 语义在我们这儿必须反过来**。它问「这个差异是不是非确定性造成的？是 ⇒ 丢弃」；在我们的场景里**非确定性是全集**，照搬等于把样本丢光。替换不是「这是不是非确定性」，而是「两个输出是不是落在同一个可接受集合里」—— 而这个概念 Testora 没有，**只能重写，不能搬**。

## 三、四样东西

| | |
|---|---|
| **他数的是一个什么** | 两层：管线/报告层是**一个 PR**；分类/测量层是**一个行为差异** `(c, o_old, o_new)`。**单位里没有「条件／对手方／版本」这一维** —— 整条管线固定在一对 commit、一对 Docker 环境上 |
| **给它记什么值** | 值域 **`{intended, unintended}`**。就这两个 |
| **凭什么判对错** | 两套互不相同的真值：RQ1 是**开发者本人的反应**（上报 issue、13 reported / 11 confirmed / 9 fixed，Table 2 有真实 issue 号）—— 这是外部的、不依赖 oracle 的真值；RQ3 是**一位标注者两遍人工标注**，其判据本质上和 oracle 同一个（人读 vs LLM 读同样的 PR 文字） |
| **分母从哪来** | **1,274 PR**（2024-10-02 起每项目连续 ≤500 个 PR 号，只留 merged）→ 749 过滤 → **525 详查** → **100 有行为差异**；oracle 准确率另一个分母是 **164 条标注**。⚠️ **RQ1 那 30 个发现没有公布分母**（只说 "hundreds of real-world PRs"），所以「19 regression / N PR」这个比率在论文里算不出来 |

## 四、决定性判断：构造上产生不出「修复适用范围怎么变」

- **分析单位**：每条记录只在**一个固定条件**下取值。范围变化需要**跨条件比较**。缺的不是分辨率，是**自由度**。
- **结果变量**：一个二值标签，**无论样本多少都无法编码「范围从 {X} 变成 {X, Y}」这种集合差**。
- **真值 schema**：artifact `data/ground_truth/template.json` 是 `{test_code, old_output, new_output, label, comment}` —— **没有任何字段承载范围**。即使标注者脑子里用了范围推理，schema 不留下它。

**扩语料十倍判别**：不会自己冒出来。扩到 12,740 只会得到更多 (PR, 行为差异) 对和同样的两个标签。要让它出现，必须**改造** Testora（给单位加条件轴、把结果变量换成集合差、把真值 schema 换成带条件标注的结构），不是**放大**它。⇒ **AHRQ 第四类（现有信息与所问问题不匹配），不是第一类。**

## 五、必须让出的优先权

§1 contribution 逐字：

> *"We are the first to present the idea of using natural language artifacts associated with a code change as the basis for a regression testing oracle."*

**我们的 oracle 是它的下游，必须引用并承认。**

**delta 只能定在两处构造性的**：
1. **输出等价关系** —— 它只有字符串精确相等，且把非确定性整类丢弃
2. **把适用范围从自由文本提升为一个被表示、被测量的量**

## 六、⛔ 不许这样写

**不许写「Testora 看不见范围」。** artifact 的 Q5 比论文多半句：

> *"Consider the stated purpose and logical implications of the PR."*

评审能拿这半句反驳。**唯一经得起推敲的措辞**：

> 范围信息可以作为自由文本进入 Testora 的 oracle，但**从不被表示、从不被隔离、从不被测量**，因此 Testora 不产出任何关于范围的量。

**也不许**把 delta 定在「它没做 agent harness」（语料差异，评审会说扩语料即可）或「它没做排序」（见第七条）。

## 七、它自己划下的界（进 §3.1）

§3.1 选样标准逐字：

> *"Libraries: To ensure that the projects have a well-defined API that can be tested via generated tests we focus on libraries, i.e., we discard projects that are end-user applications, frameworks, and tutorial-style projects."*

§4.1 再自限到 well-defined API、unit-level testing。**它自己把 agent harness 留在了界外** —— 这是「相邻位置上的工作自己划下的界」这条论证的又一个实例。

## 八、artifact 里那个未发表的排序器（RQ4 要主动纳入）

`src/testora/prompts/PRRegressionBugRanking.py` + `RegressionFinder.py:555` 的 `filter_and_sort_prs_by_risk()`：

> *"The following is a list of titles of pull requests in the `<repo_name>` project. Rank them by their likelihood to accidentally introduce a regression bug."*

机制：每 20 个 PR 一批 → LLM 输出 high/medium/low risk → 丢弃 low → 返回 high+medium 有序列表。**输入只有 PR 标题，没有 diff、没有范围。**

**三个限定必须同时写明，不许夸大也不许漏**：
- **released artifact 里是死代码**（`filter_and_sort_prs_by_risk` 全文件只在第 555 行出现一次，无调用点）
- **论文一字未提**
- **没有任何 RQ 评估它**

**处置：主动纳入 RQ4 对比，命名为「LLM-title-risk ranking, as implemented but unevaluated in the Testora artifact」。** 比等评审翻出来好，且「按范围变化 vs 按标题风险 vs 按 diff」三者并列让 RQ4 更结实。论文层面 Testora 确实没做排序（§2.3 是两个确定性 filter，§5 主动和 test prioritization 文献划界），这一点不变。

## 九、paper ↔ artifact 两处不一致（引用时按论文为准并注明）

- `select_expected_behavior()` 在代码里**被真实调用**（`RegressionFinder.py:524`，注释写 "to handle coincidental bug fixes"），但**论文 §2 没有描述这个组件**，§3.2 把 regression / coincidental fix 的区分写成人工完成的。
- artifact 默认分类 prompt 是 **V7**，文件头注释写它是为 **GPT-5** 优化的；论文 Table 5 的数字是 GPT-4o-mini / GPT-4o / DeepSeek-R1。**要复现它的 precision/recall 必须用论文配置，不能跑 artifact 默认值。**

## 十、可借用的（进 §4 工程口径）

**§2.6.1 的九项 context pack**，尤其是**用 LSP 把被调函数的 docstring 拉进来，当「这个调用合不合法」的判据**。映射到我们：把被改动路径对应的**供应商兼容性文档**拉进来，当「这个请求形态在这个供应商下合不合法」的判据 —— 近乎现成的范围证据源。

**但它的 oracle 不能当判决器**（55% / 67%，单标注者，不报置信度、不支持 abstention）。只能当候选筛选器，或者加 abstention。

## ⚠️ 新增阻塞项

Testora §5 "Natural language and code" 引了**代码—注释不一致检测**这一脉（Panthaplackel et al. 2021；Rong et al. 2025），并把自己与之区分：

> *"Unlike prior work, we leverage this resource as the basis for a regression oracle and integrate it into an automatic regression testing technique."*

**「文字说了一个条件、代码没实现」这条线比 Testora 离我们更近，而这两篇本轮没有读。** 在主张「把适用范围从自由文本提升为被测量的量」之前，**必须取这两篇的全文**。优先级与 L24–L26 同级。

## 词频纪律

本条中所有「它没有 X」类结论，依据均为**分析单位、结果变量、真值来源三者的构造**（§2.1 输入定义、§2.6.1 context 清单、§2.6.2 五问与 AND 合成、§2.5 字符串相等、§3.1 抽样与标注协议、artifact `template.json` 的 schema），**没有任何一条用词频**。

九条逐字引文已用 `grep -F` 对原始 HTML（324,840 bytes）做 byte-exact 存在性核验，9/9 通过。

⚠️ arXiv HTML 把引用渲染为 author-year 形式，**ACM camera-ready 很可能是数字编号** —— 引用含参考文献标记的句子时只取不含标记的部分。
