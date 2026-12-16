# v8 引用核证 — 2026-12-17（89 条 GitHub 引用）

对象：`../05-proposal/PAPER4-repair-scope-testing-zh.md`（2026-12-17 扶正自 V8）正文与附录 B.6–B.8 中的全部 GitHub 引用。
方法：逐条 `gh api repos/<repo>/issues/<n>`，比对**存在性**、**类型**（issue / PR，与正文称呼是否一致）、**状态**、**合并与否**、**日期**。

## 一、总览

| 仓库 | 引用数 | 结果 |
|---|---:|---|
| `QwenLM/qwen-code` | 32 | 全部存在，类型相符 |
| `aaif-goose/goose` | 3 | 全部存在，类型相符 |
| `anomalyco/opencode` | 14 | 全部存在，类型相符 |
| `anthropics/claude-code` | 2 | 全部存在，类型相符 |
| `cline/cline` | 10 | 全部存在，类型相符 |
| `google-gemini/gemini-cli` | 17 | 全部存在，类型相符 |
| `openai/codex` | 8 | 全部存在，类型相符 |
| `vercel/ai` | 3 | 全部存在，类型相符 |

**89 / 89 通过，0 条不符。** 无失效链接，无 issue/PR 类型错标。

## 二、仓库改名的核实

正文使用 `anomalyco/opencode`。核证时先怀疑应为 `sst/opencode`，经 `gh api repos/sst/opencode` 查证，
该路径**重定向至 `anomalyco/opencode`**（stars 233,523），即仓库已改名，**正文写的是现名，正确**。

## 三、正文点名日期与状态的逐条比对

| 引用 | 正文写 | API 实得 | |
|---|---|---|---|
| qwen-code #6754 | 7 月 12 日合并 | merged 2026-07-12 | ✓ |
| qwen-code #6783 | **当天**回滚 | merged 2026-07-12 | ✓ 同日 |
| qwen-code #6794 | 7 月 14 日 | merged 2026-07-14 | ✓ |
| qwen-code #7034 | 7 月 16 日原报告 | issue created 2026-07-16 | ✓ |
| qwen-code #7039 | 7 月 17 日 | merged 2026-07-17 | ✓ |
| qwen-code #9026 | 8 月 12 日 | issue created 2026-08-12 | ✓ |
| qwen-code #9196 | 8 月 24 日 | merged 2026-08-24 | ✓ |
| gemini-cli #20801 | 3 月 2 日 | merged 2026-03-02 | ✓ |
| gemini-cli #20987 | 3 月 3 日 | merged 2026-03-03 | ✓ |
| gemini-cli #6203 | 2025 年 | issue created 2025-08-14 | ✓ |
| gemini-cli #30840 | 截至 12-16 **仍开放** | state=open（12-17 复查仍 open），created 2026-12-15 | ✓ |
| gemini-cli #30828 | 记录故障 | state=**open**，created 2026-12-14 | ✓ |
| opencode #26819 | 5 月 14 日 | merged 2026-05-14 | ✓ |
| opencode #30973 | 6 月 5 日 | merged 2026-06-05 | ✓ |

两条因果链的时间顺序成立：
- opencode #26819 合并 **05-14** → 用户报故障 #27716 开于 **05-15**
- codex 用户日志 #13040 开于 **02-27** → 纠正 #13070 合并于 **02-28**

## 四、commit SHA、评论与发布 tag

| 对象 | 结果 |
|---|---|
| `openai/codex` `675f165c56e0…` | 存在，2026-01-20 |
| `openai/codex` `eb90e20c0bbf…` | 存在，2026-01-20，*Persist text elements through TUI input and history* |
| `cline/cline` `7cb0c524e567…` | 存在，**2024-10-03**，*Add OpenRouter custom model scheme*（与正文「早期代码」相符） |
| 评论 `4475183003` | 存在，2026-05-18，挂在 opencode #27716 |
| 评论 `4606099530` | 存在，2026-06-02，挂在 opencode #27716 |
| tag `v1.14.50` 下 `transform.ts` | 存在，47,348 bytes |
| tag `v1.14.51` 下 `transform.ts` | 存在，47,081 bytes |
| tag `v1.15.3` 下 `transform.ts` | 存在，47,014 bytes |

## 五、本次**未**核证的内容（重要）

本轮只核**标识符、类型、状态、日期**。以下正文数字**来自项目自述，未独立复跑或逐行比对**：

- qwen-code #6754 的「476 项针对性测试通过」、#6783 的「约 14 个测试文件中 31 项失败」、#6794 的「222 项通过」
- cline #9544 的「9,824 个 token 写入成功」、#9592 的「112,955 / 131,072 / 244,027 / 204,800」
- codex #13040 的「`[Pasted Content 3525 chars]`」
- qwen-code #9196 的「总计五次尝试」、#18242 的「请求从四次降至两次」
- opencode 两个发布版本之间条件分支的差异（正文已自注「发布版本之间还可能存在其他改动」）

正文 B.6 开头已声明「本文未独立复跑这些仓库」，与本记录一致。

## 六、原始数据

逐条结果位于会话临时目录 `$CLAUDE_JOB_DIR/tmp/v8_verify.tsv`（89 行，随任务清理消失）。
如需重跑：对 `../05-proposal/PAPER4-repair-scope-testing-zh.md` 抽取
`https://github.com/<repo>/(issues|pull)/<n>`，逐条 `gh api repos/<repo>/issues/<n>`。

