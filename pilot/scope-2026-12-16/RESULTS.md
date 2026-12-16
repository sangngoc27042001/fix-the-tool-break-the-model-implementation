# 范围先导 — 2026-12-16（无模型部分，已完成）

> **定位：这是 pilot，不进正文。**
> 本文件的任何数字都不得作为论文结果引用。按项目规矩，自有测量只能服务
> (a) motivation example、(b) feasibility 两种用途。
> 理由不止是纪律：状态网格是本轮构造的枚举，**72 不是一个总体的分母**；
> 主体只有一个、修复链只有一条。
> 可以进正文的只有两样：①§1 的那个具体例子（动作搬走、范围没跟着走），
> ②§4 的「这套测量跑得起来」。

主体 qwen-code。G− = `3590-base` (`2aad7c06…`)，G+ = `3590-head` (`3efd3086…`)，
codeload tarball 重取、SHA 与 `../ac-2026-12-11/A/sources.json` 一致，生产代码一行未改
（只加 `probe.pilot.test.ts`）。探针驱动真实 `buildApiHistoryFromConversation`、
真实 `GeminiChat.stripThoughtsFromHistory` / `…KeepRecent`、真实
`convertGeminiRequestToOpenAI`，零 stub。网格 360 格/臂，0 运行期错误。

**无模型，全确定性。** 量的是「分叉的必要条件」（出站请求变没变），不是分叉率本身。

## 1. 修复的适用范围是四个独立调用点，在三个时间被分别撤掉

| 版本 | sessionService 默认 | 换模型 (config.ts) | 闲置 (client.ts KeepRecent(1)) | 斜杠命令 |
|---|---|---|---|---|
| 3315-head | `= true` | 在 | 在 (584) | 在 (560) |
| 3590-base | `= true` | 在 (1431) | 在 (717) | 在 (642) |
| 3590-head | `= false` | 在 (1427) | **删** | 在 (642) |
| 3682-head | `= false` | **删** | **删** | **删** |

那个 `true`→`false` 只管住四个点里的一个（resume）。

## 2. 两臂出站载荷差异（分叉必要条件）

| 路径 | 格数 | wire 不同 | 占比 |
|---|---|---|---|
| P1 resume（默认值） | 72 | 48 | **66.7%** |
| P2 resume（强制 true） | 72 | 0 | 0.0% |
| P3 换模型 | 72 | 0 | 0.0% |
| P4 闲置 | 72 | 0 | 0.0% |

P2–P4 全 0.0% 是对照：两个快照只差一个适用范围默认值，别的都相同。

## 3. 同名 strip，两套「什么算 thought」（分母 = 有签名的格）

| 签名挂在 | resume 泄漏 | 换模型泄漏 |
|---|---|---|
| thought 自己身上 | 0/18 | 0/18 |
| 兄弟 text part | **6/18** | 0/18 |
| functionCall part | **6/18** | 0/18 |

`stripThoughtsFromContent` 只过滤 `part.thought`；`geminiChat.stripThoughtsFromHistory`
还删幸存 part 上的 `thoughtSignature`。动作搬到第二个点，范围没跟着搬 →
resume 在自以为 strip 干净时漏 12 个孤儿签名。

## 4. 单一全局默认满足不了两家供应商

判据取自 PR 正文（已核）：严格 OpenAI 兼容(Mistral/Groq) 拒收 `reasoning_content`→422；
DeepSeek thinking 要求回传→400。

| 臂 | 严格 OpenAI 坏 | DeepSeek 坏 |
|---|---|---|
| G− 3590-base | 0/72 | **72/72** |
| G+ 3590-head | **48/72** | 24/72 |

（此表第一版算错过：曾用 strip **之后**的状态选格，G− 被筛空成 `0/0`。已改为按输入选格。）

## 5. 闲置路径：行为没变，范围变了

方法行为两臂逐字节相同（48/72 ≡ 48/72，wire 差异 0/72），但调用点在 G+ 被删。
**任何只测这个函数的测试，两臂都给同样的绿色。**

## 没做的

分叉率本身（切点之后让真实模型自主续跑）**未做** —— 需要本地模型权重，本轮未下载。
GPU 主机 (`nusgpu`/`lab`/`sjump`) 需交互密码，未登录。
本文件任何数字都不是「模型决策分叉率」。
