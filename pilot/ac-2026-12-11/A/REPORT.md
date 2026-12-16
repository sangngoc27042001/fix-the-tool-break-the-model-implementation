# A 方向 pilot 报告（Claude 负责 A）— 2026-12-11

## 0. 一句话

A 原来的说法（mock 过期了、测试还绿、真实行为已坏）在本轮**未被检验**（只有 A1 一条、且探针问错了问题；见 AUDIT-REVIEW.md 纠正 1）。
但跑出来一个更结实的东西（**2 个仓库有执行证据，第 3 个仓库只有文档证据**；见 AUDIT-REVIEW.md 纠正 2）：

> **「推理内容要不要回传」是一个按 provider 而定的 wire 契约，不存在任何能同时满足各家的全局默认值。三个 agent 仓库各自独立地来回翻转，而且每家都只覆盖了一部分 provider。**

证据：3 个独立仓库、2 种语言、约 10 个 issue/PR，其中 2 个仓库有我实际跑出来的真实生产代码探针。

---

## 1. 独立 case 清单（同一条修复链只算一个）

| Case | 仓库 | 语言 | 修复链 | 我做到哪一步 |
|---|---|---|---|---|
| **1** | QwenLM/qwen-code | TS | #3304→#3315→#3579→#3590→#3682→**#3882** | 读全链 + **4 个探针实跑** |
| **2** | anomalyco/opencode | TS | #2610/#2628→#2633→(丢失)→**#2780** | 读全链 + **1 个探针实跑**，ancestry 已验证 |
| **3** | aaif-goose/goose | Rust | #6322(部分)→#6902/#7363→**#8857**→#10200→**#10284** | **只读**（本机没有 cargo，见 §6） |

Case 1 内部的 #3315 / #3590 / #3682 / #3882 是**同一个旋钮**被连着翻，按要求**只算 1 个 case**。

---

## 2. 三个仓库在修同一个病（2 个已执行，goose 仅文档）

| 仓库 | 谁**要求**回传推理 | 谁**拒收**推理 | 最终怎么解 | 残留 |
|---|---|---|---|---|
| qwen-code | DeepSeek thinking 模式，不传就 400（#3579） | Mistral、**Groq**，传了就 422（#3304） | #3882 改成按 provider 在请求边界过滤 | **Groq 至今没过滤**（我实测，§3.1） |
| opencode | OpenAI reasoning item 必须带前序（#2610/#2628） | — | #2633 恢复 provider metadata → 丢了 → #2780 重修 | error 分支到 #2780 才补；**全程没有任何测试** |
| goose | Z.AI GLM-4.7/5、Kimi k2.5（#7363、#6902） | **Groq**，传了就「0 token 就撞上下文上限」（#10200） | #8857 加 `preserves_thinking` 声明式开关 | #6322 是部分修复、漏了 Z.AI/GLM；#8857 把 OpenAI 兼容默认设成 true，又得靠 #10284 单独给 Groq 关掉 |

两个值得注意的巧合：

1. **Groq 在 qwen-code 和 goose 里都是「拒收」那一方**。goose 专门发了 #10284 关掉它；qwen-code 到 #3882 仍未处理；该快照落后 main 8126 个 commit，不是「最新」。main 上我另行用源码层核查，Groq 仍无 adapter（见 AUDIT-REVIEW.md 纠正 3）。
2. **三家都出现过「部分覆盖」**：qwen-code 只过滤 Mistral 漏了 Groq；opencode 只管 completed 分支漏了 error 分支；goose 的 #6322 漏了 Z.AI/GLM。

---

## 3. 实跑的探针

全部日志在 `runs/*.json`（完整 stdout、exit code、argv、cwd、env 覆盖）。
8 个快照是 codeload tarball，sha256 在 `sources.json`；生产代码一行没改，只加 `*.pilot.test.ts`（mtime 比对核验过）。

| 编号 | 探针 | parent | fix | 驱动什么 | 层级 |
|---|---|---|---|---|---|
| A1 | `config.pilot` @3315 | — | 1 fail / 91 pass | 真 `GeminiChat` + 真 converter | **负面结果** |
| A2 | `sessionService.pilot` | 3590-base **fail** | 3590-head **pass** | 真 `buildApiHistoryFromConversation` + 真 converter | **真实生产代码** |
| A2b | `slashCommandProcessor.pilot` | 3590-head **fail** | 3682-head **39 pass** | CLI hook + 有状态 test double | source-extracted，**非真实路径** |
| **A4** | `groqBoundary.pilot` @3882 | — | **1 fail / 1 pass** | 真 `determineProvider` + 真 provider 类 | **真实生产代码，带正对照** |
| **A3** | `message-v2.pilot` | 2780-base **2 fail**<br>2633-head **1 pass / 1 fail** | 2780-head **2 pass** | 真 `MessageV2.toModelMessage` + 真 `ai@5.0.8` | **真实生产代码** |

### 3.1 A4：最强的一条（Case 1 的完整性残留）

`#3304` 复现步骤原话点名两家：`a different provider that strictly follows the OpenAI-compatible format (e.g., **Mistral or Groq**)`。`#3315` 正文也写 `(e.g., **Mistral, Groq**)`。
`#3882` 终于按 #3304 报告者最初建议的办法解决了——在请求边界按 provider 过滤——但**只发了 Mistral 的 adapter**。

源码核对（3882-head）：
- `provider/` 下只有 dashscope、deepseek、default、minimax、mistral、modelscope、openrouter，**没有 groq**
- 只有 `mistral.ts` 和 `deepseek.ts` 碰 `reasoning_content`
- `mistral.ts` 覆写 `buildRequest`，对每条 message 做 `stripReasoningContent`
- `default.ts` 的 `buildRequest` **只**加 token 上限和 extra_body，**不删** `reasoning_content`

所以 Groq 端点会落到 `DefaultOpenAICompatibleProvider`，推理内容照发。

实跑结果（走真实 `determineProvider` 分发，构造方式照抄仓库自己的 `mistral.test.ts`）：

```
✓ Mistral: reasoning_content is filtered (positive control, #3882 shipped)
× Groq:    reasoning_content is filtered (other provider named in #3304)
  AssertionError: expected true to be false
```

**正对照通过**说明探针是校准好的、不是随便挂；Groq 挂说明五个 PR 之后，#3304 点名的另一家仍未被覆盖。

**我不能声称的**：这是**单元/源码层**观察。我没有向 Groq 真实 API 发过请求，所以**不声称**线上会 422/400。另外 qwen-code 没有 Groq adapter，也可能意味着官方不支持 Groq；但 #3304 和 #3315 都把 Groq 当作用户实际会撞上的 provider 写进正文，而用户经自定义 OpenAI 兼容 base URL 就会走到这条路。

### 3.2 A3：Case 2，修复丢了又重修

**#2633 和 #2780 修的是同一对 issue（#2610、#2628）**，diff 几乎一样。
ancestry 用 GitHub compare API 验过：`2780-base` 相对 #2633 merge commit **ahead 119、behind 0**，所以确实是祖先，是真的「丢了又重修」。

| 快照 | schema metadata | text part | completed tool | **error tool** |
|---|---|---|---|---|
| 2633-head | 5 处 | ✓ | ✓ | **✗** |
| 2780-base | **3 处** | **✗** | **✗** | ✗ |
| 2780-head | 5 处 | ✓ | ✓ | **✓（首次）** |

丢的是**部分**（5→3、两处映射全丢、persistence 残留），更像 merge 时磨损而非干净 revert。

**为什么没人发现**：整个 opencode 测试套件里没有任何文件引用 `toModelMessage` 或 `message-v2`，也没有任何对 `providerMetadata`/`callProviderMetadata`/`providerOptions` 的断言，`#2780` 修完**也没补**回归测试。不是测试判别力下降，是**压根没有测试**。

### 3.3 A1：负面结果，必须留着

我那条探针断言的是维护者**明确否决**的行为。#3315 正文写着 strip 是 `on every model switch regardless of path`，并把「保留」限定在同模型多轮、验证方式是手工开 `--openai-logging`。而且 `stripThoughtsFromHistory` 在 `geminiChat.test.ts:2042` 有**真实非 mock** 单测。
→ 不是缺陷，不支持 A。

### 3.4 Case 1 的测试并没有失效（对 A 不利，要说清）

#3682 **主动把自己的回归测试期望反转了**，不是偷偷删：
- 正文：`Updated regression expectations to assert reasoning/thought content is preserved`
- Risk：`Strict provider wire-format compatibility is not handled by history mutation anymore`
- Linked Issues **明确列了 #3304**

这是教科书式的 test/code 协同演化 + 残余风险披露。所以 Case 1 **不支持「测试失效」**，它支持的是「契约互斥导致保证震荡」。

我自己跑的 `3682-locked-config` = **98 pass**、`3590-locked-cli` = **39 pass**，正好独立印证了 #3682 正文自称的 98/98 和 39/39。

---

## 4. 相关工作：A 的新意被压得很窄

| 工作 | 已覆盖 | 对 A 的约束 |
|---|---|---|
| **Bailey/Cadar ICST'25**（Covrig 后继，9 个 C/C++ 项目、78 年） | 已有 **LBC = Lost Baseline Coverage**；patch coverage 双峰、大量 0%；建议 CI 拦未覆盖 patch | A3 的「未覆盖区域出事」**属已有范畴**。但它**零次**提 mock/stub/test double，也不碰 provider 契约 |
| **Cleverest**（22 commit / Mujs、Libxml2、Poppler） | 给 patch 生成 F2P 回归测试、feedback-directed、与 SOTA fuzzer WAFLGo 比过；**去掉执行反馈会变差** | 「从 patch 生成回归测试」是现成工作。域是文件格式 parser，不碰 provider wire 字段 |
| **AgentBug-Smith** | agent harness 的 issue+patch→F2P，真实执行反馈 | 同上，且就在 agent harness 上 |
| **HarnessEvolution** | 固定模型比较连续 release 的质量/成本/CI 漏检 | 「研究长期演化」本身不新 |

**A 还站得住的 delta**：不是「测试会过期」，而是
> **同一个 wire 契约属性在不同 provider 间互斥，导致三个独立仓库各自震荡并长期只做部分覆盖；而这些部分覆盖的残留（Groq、error 分支、Z.AI/GLM）在现有测试体系里查不出来。**

这比我原来的说法强，但仍是 **case-study 级**，不是 population 级。

---

## 5. 复现命令

```bash
cd /Users/wei/projects/git/fix-the-tool-break-the-model-implementation/pilot/ac-2026-12-11/A

# A4（最强）：真实生产代码，正对照过 / 被测项挂
python3 -I run_command.py --label repro-A4 \
  --cwd /tmp/ac-pilot-A/qwen-code-3882-head/packages/core \
  node ../../node_modules/vitest/vitest.mjs run \
  src/core/openaiContentGenerator/provider/groqBoundary.pilot.test.ts \
  --coverage.enabled=false --maxWorkers=2 --minWorkers=1
# 期望：1 failed | 1 passed

# A2：parent fail → fix pass
python3 -I run_command.py --label repro-A2-base \
  --cwd /tmp/ac-pilot-A/qwen-code-3590-base/packages/core \
  node ../../node_modules/vitest/vitest.mjs run src/services/sessionService.pilot.test.ts \
  --coverage.enabled=false --maxWorkers=2 --minWorkers=1     # fail
python3 -I run_command.py --label repro-A2-head \
  --cwd /tmp/ac-pilot-A/qwen-code-3590-head/packages/core \
  node ../../node_modules/vitest/vitest.mjs run src/services/sessionService.pilot.test.ts \
  --coverage.enabled=false --maxWorkers=2 --minWorkers=1     # pass

# A3：三个快照
for s in opencode-2780-base opencode-2633-head opencode-2780-head; do
  python3 -I run_command.py --label repro-A3-$s \
    --cwd /tmp/ac-pilot-A/$s/packages/opencode \
    /tmp/ac-pilot-A/tooling/node_modules/.bin/bun test message-v2.pilot.test.ts
done
# 期望：2 fail / 1 pass+1 fail / 2 pass
```

**跑 opencode 必须用 `run_command.py`**（或自己设好 XDG 四个变量），原因见 §6 第 5 条。

---

## 6. 局限与偏差（如实记录）

1. **Case 3（goose）只读、没执行。** 本机没有 `cargo`（也没有 `go`），所以 goose 和 Codex CLI、Crush 都无法构建运行。goose 的结论**完全来自 issue/PR 正文和它自己声明的测试名**（`groq_json_disables_thinking_preservation`、`from_json_defaults_openai_preserves_thinking_to_true`），**不是**我实测的。
2. **`opencode-2633-head` 和 `2780-base` 的 `node_modules` 是符号链接到 `2780-head` 的。** 缓解证据：三个快照各自 lock 都 pin `ai@5.0.8`，装上的也是 5.0.8，所以被测模块无版本混淆。
3. **`2780-head` 依赖是 frozen lockfile 失败后用非 frozen 装的**，`bun.lock` 因此被改动。
4. **不能声称「2780-base 当时 CI 是绿的」。** 该套件在我这儿跑不干净（21 pass / 13 fail / 2 error），原因是缺 workspace 模块 `@opencode-ai/sdk` + snapshot/git 测试的环境依赖。我验证过恢复真实 HOME 后 snapshot 仍 10 fail，**不是**我加的 HOME override 造成的。A3 的论据只建立在源码层 grep 事实上，与套件能否运行无关。
5. **runner 必须隔离 XDG，这是必需不是卫生习惯。** opencode `global/index.ts` 在 import 时跑 top-level await，`CACHE_VERSION` 不匹配就 `fs.rm` 整个 cache 目录；A3 的 import 链 `message-v2 → lsp → config/config → global` 真会碰到它。不隔离会删掉操作者真实的 `~/.cache/opencode`。
6. **没有调用任何 live model API**，不声称 live API 结果，也不声称历史 CI 结果。A4 是单元/源码层证据。
7. **`runs/` 里那些 `no tests`（exit 1）** 是装锁依赖之前的废弃尝试，被 `*-locked-*` 取代，不是缺陷证据。

---

## 7. 我对 A 的判断

**强证据**
- 跨 **3 个独立仓库、2 种语言**复现同一机制，约 10 个 issue/PR。
- **2 条真实生产代码探针**：A4（带正对照）、A3（ancestry 已验证）。
- **三种不同形态的部分覆盖残留**：漏 provider（Groq）、漏分支（error）、漏模型族（Z.AI/GLM）。
- A4 的残留在 main（8126 commit 之后）**仍存在**，但那是**源码层**核查，非执行；3882-head 不是「最新快照」。
- **A3 复现需要能访问 `models.dev` 或 cache 已预热**，否则退化为环境失败（AUDIT-REVIEW.md 纠正 4）。
- **独立执行链只有 2 条，未达到 3–5 个独立 case。**

**缺口**
- 独立 case 只有 **3** 个，且 Case 3 没执行。
- **population 级证据为零**：不知道这类残留在 8,260 个候选 PR 里占多少。
- 「原测试本可发现却没发现」**只有 opencode 一例**（而且是压根没测试，不是判别力下降）。
- Bailey/Cadar 的 LBC/0% coverage + Cleverest/AgentBug-Smith 的 patch→F2P 生成，把「未覆盖」和「生成回归测试」两块都占了。
- A4 这种残留，**强 generic baseline 能不能自己找出来？没测**。这是 A 能否成为技术贡献的分水岭，和 C 面临的是同一个问题。
