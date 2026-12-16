# A 方向 pilot 结果（Claude 执行）— 2026-12-11

A 方向要验证的说法：**一个已合并修复所承诺的行为，以及守护它的测试，会不会在后续版本里悄悄失效？**

我原来给 A 设的机制是「mock 过期了，测试还绿着，真实行为已经坏了」。**这个机制本轮未被检验**——只有 A1 一条探针，而那条探针问错了问题，不构成否证（见 AUDIT-REVIEW.md 纠正 1）。
跑出来的是另一个机制，比原来的更结实，下面分 case 说。

所有运行日志在 `runs/*.json`，每条都存了完整 stdout、exit code、argv、cwd 和 env 覆盖。
8 个快照是 codeload tarball 解包，sha256 记在 `sources.json`，生产代码一行没改（只加了 `*.pilot.test.ts`，已用 mtime 比对核验过）。

---

## 一、结果总表

| 编号 | 探针 | parent | fix | 探针驱动的是什么 | 算不算有效 F2P |
|---|---|---|---|---|---|
| A1 | `config.pilot` @ 3315-head | — | 1 fail / 91 pass | 真实 `GeminiChat` + 真实 converter | **不算（负面结果）** |
| A2 | `sessionService.pilot` | 3590-base **fail** | 3590-head **pass** | 真实 `buildApiHistoryFromConversation` + 真实 converter | **算，真实生产代码** |
| A2b | `slashCommandProcessor.pilot` | 3590-head **fail** | 3682-head **39 pass** | CLI hook + 有状态的 test double | 算，但**只是 source-extracted 探针** |
| A3 | `message-v2.pilot` | 2780-base **2 fail**<br>2633-head **1 pass / 1 fail** | 2780-head **2 pass** | 真实 `MessageV2.toModelMessage` + 真实 `ai@5.0.8` | **算，真实生产代码，独立 family** |

基线（别人写的测试，没动过）：3315 config 92 pass；3590-base session 27 pass；3590-head session+client 93 pass；3682 cli 39 pass；3882 provider 29 pass。

---

## 二、A1：负面结果，我原来的探针问错了问题

**我断言的是维护者明确否决掉的东西，所以这不是缺陷。**

PR #3315 正文自己写着：strip 是 `on every model switch regardless of path`，而且把「保留」的范围限定在**同一个模型的多轮对话**，验证方式是手工开 `--openai-logging` 看。
我的探针却去断言「换模型之后 reasoning 还在」——这正是他们决定不要的行为。

而且 `stripThoughtsFromHistory` 在 `geminiChat.test.ts:2042` 有**真实的、非 mock 的**单测，直接对真实 history 断言。所以「这个函数只被 mock 盖住」也不成立。

→ A1 不支持 A，记为负面结果。

---

## 三、A2 + A2b：同一个旋钮被连着翻了三次（不能算独立 case）

先说一个我必须更正的事实错误：我原来的探针写的是「DeepSeek 专属」，**这是错的**。
converter 里是 `if (reasoningContent) { message.reasoning_content = ... }`，**跟 provider 无关**，只看 thought 部分活没活下来。

还有一个方法问题：A2 第一版探针报的是 `OpenAIContentConverter is not a constructor` —— 这是**结构性失败**（模块压根没链上），按我自己定的分类不能算行为失败。重写成仓库 `converter.test.ts` 自己的真实调用约定后，两边文件 sha256 一致，才拿到真正的断言失败。

### 真正的机制：两个 provider 的 wire 契约互斥

| PR | 干了什么 | 为谁 |
|---|---|---|
| #3304 → **#3315** | 换模型时 strip 掉 reasoning | 严格 OpenAI-compatible（Mistral、Groq）**拒收** `reasoning_content`，会 422 |
| #3579 → **#3590** | 默认值 `true`→`false`，并删掉 idle latch | DeepSeek thinking 模式**要求**把 `reasoning_content` 回传，不传就 400 |
| **#3682** | 把 strip 整个删掉 | 维护者定调：strip-on-event 方向本身是错的 |

同一个属性，一边要求「必须删」，一边要求「必须留」，**没有任何一个全局默认值能同时满足两边**。而三次修复选的都是全局默认，不是按 provider 分流（#3590 正文自己写了 "a provider-aware strategy can be added later"）。

代码层面我逐个快照查过：

| 快照 | #3315 那个 strip 调用 | idle latch |
|---|---|---|
| 3315-head | 在（config.ts:1283） | 5 处 |
| 3590-base | 在（:1431） | 5 处 |
| 3590-head | 在（:1427） | **0 处**（#3590 删了） |
| 3682-head | **没了** | 0 处 |

### 但测试并没有失效——这里要诚实

#3682 **主动把自己的回归测试期望反转了**，不是偷偷删掉：
- 正文：`Updated regression expectations to assert reasoning/thought content is preserved`
- Risk 段：`Strict provider wire-format compatibility is not handled by history mutation anymore`
- Linked Issues 里**明确列了 #3304**

这是教科书式的 test 和 code 协同演化 + 残余风险披露。**所以这条链不支持「测试失效」，它支持的是「契约互斥导致保证来回震荡」。**

A1/A2/A2b 是同一个旋钮的三次翻转，**Qwen 这边实质只有 1 个 case**。

A2b 还有个层级限制：它是在 CLI hook 的 mock 缝上观察的（把 call counter 换成有状态的 double），**不是真实生产代码路径**。只有 A2 和 A3 是真实代码。

---

## 四、A3：最强的一条，而且独立于 Qwen

opencode `MessageV2.toModelMessage` 负责把存下来的 part 转成要发给模型的 wire message。provider 的 item ID（`providerMetadata` / `callProviderMetadata`）就在这儿传递。

### 同一对 issue 被修了两次

**#2633 和 #2780 修的是同一对 issue（#2610、#2628）**，diff 几乎一样。

ancestry 我用 GitHub compare API 验证过：`2780-base` 相对 #2633 的 merge commit **ahead 119、behind 0** —— 所以 #2633 确实是祖先，这是真的「修复丢了又重修」，不是两个并行分支。

| 快照 | schema metadata 字段 | text part | completed tool | **error tool** |
|---|---|---|---|---|
| 2633-head | 5 处 | ✓ | ✓ | **✗** |
| 2780-base | **3 处** | **✗** | **✗** | ✗ |
| 2780-head | 5 处 | ✓ | ✓ | **✓（首次）** |

两点读数：
1. #2633 的修复在那 119 个 commit 里被**部分**丢掉了（schema 字段 5→3、两处映射全丢、persistence 残留）。是部分丢失，不是干净 revert —— 更像 merge 时的磨损。
2. #2633 自己也**不完整**：只管了 completed 分支，漏了 error 分支。我的探针正好在 2633-head 测出这个不对称（completed 过、error 挂）。#2780 才首次补上。

### 为什么没人发现：根本没有测试能发现

整个 opencode 测试套件里：
- **没有任何文件**引用 `toModelMessage` 或 `message-v2`
- **没有任何**对 `providerMetadata` / `callProviderMetadata` / `providerOptions` 的断言
- #2780 修完**也没补**回归测试

所以这次丢失必然是静默的——不是测试判别力下降，是**压根没有测试**。

### 一个我不能声称的东西

我**不能说「2780-base 当时 CI 是绿的」**。那个套件在我这儿跑不干净：21 pass / 13 fail / 2 error。原因有两个，都不是项目缺陷：
- 缺 workspace 模块 `@opencode-ai/sdk`（共享 node_modules 导致）
- snapshot/git 测试本身的环境依赖

我验证过：恢复真实 HOME 之后 snapshot 仍然 10 fail，**所以不是我加的 HOME override 造成的**。

A3 的论据只建立在**源码层面的 grep 事实**上（没有测试引用那个函数），这跟套件能不能跑无关，所以结论仍然站得住。

---

## 五、相关工作把 A 的 novelty 压得很窄

| 工作 | 已经覆盖 | 对 A 的约束 |
|---|---|---|
| **Bailey/Cadar, ICST'25**（Covrig 后继，9 个 C/C++ 项目、78 年、每项目至多 2500 revision） | 已有 **LBC = Lost Baseline Coverage** 分类；patch coverage 双峰、大量 0%；建议 CI 直接拦未覆盖的 patch | A3 的「未覆盖区域出事」**属于它已有范畴，不新**。但它**零次**提到 mock/stub/fake/test double，也不碰 provider 契约 |
| **Cleverest**（22 commit / Mujs、Libxml2、Poppler） | 给 patch 生成 F2P 回归测试，feedback-directed，跟 SOTA fuzzer WAFLGo 比过；**去掉执行反馈会变差** | 「从 patch 生成回归测试」是现成工作。它的域是文件格式输入的 parser，不碰授权状态和 provider wire 字段 |
| **AgentBug-Smith** | agent harness 的 issue+patch→F2P，真实执行反馈 | 同上，而且就在 agent harness 上 |

**A 剩下的 delta 只有一条**：同一个 issue 因为一个**没有测试的 provider wire 字段**丢失而被修两次，外加分支级残留。
这是 case-study 级，**不是** population 级，也**没有**支撑我原来说 A 需要的 fixture/mock drift 机制。

---

## 六、偏差与限制（如实记录）

1. `opencode-2633-head` 和 `2780-base` 的 `node_modules` 是**符号链接到 2780-head 的**。缓解证据：三个快照各自的 lock 都 pin `ai@5.0.8`，装上的也是 5.0.8，所以**被测模块没有版本混淆**。
2. `2780-head` 的依赖是 **frozen lockfile 失败后用非 frozen 装的**，`bun.lock` 因此被改动（mtime 比对里能看到）。
3. 2780-base 既有套件跑不干净（见上），**不能用来声称历史 CI 状态**。
4. 没有调用任何 live model API，**不声称** live API 结果或历史 CI 结果。
5. runner 加了 XDG 四个变量 + HOME 指向 `/tmp/ac-pilot-A/xdg-sandbox`。这不是卫生习惯而是**必需**：opencode `global/index.ts` 在 import 时跑 top-level await，`CACHE_VERSION` 不匹配就 `fs.rm` 整个 cache 目录；而 A3 的 import 链 `message-v2 → lsp → config/config → global` 真的会碰到它。不隔离就会删掉操作者真实的 `~/.cache/opencode`。

---

## 七、最小 F2P（可复现命令）

```bash
# A2：真实生产代码，parent fail → fix pass
cd /tmp/ac-pilot-A/qwen-code-3590-base/packages/core && \
  node ../../node_modules/vitest/vitest.mjs run src/services/sessionService.pilot.test.ts   # fail
cd /tmp/ac-pilot-A/qwen-code-3590-head/packages/core && \
  node ../../node_modules/vitest/vitest.mjs run src/services/sessionService.pilot.test.ts   # pass

# A3：真实生产代码，独立 family
cd /tmp/ac-pilot-A/opencode-2780-base/packages/opencode && \
  bun test message-v2.pilot.test.ts    # 2 fail
cd /tmp/ac-pilot-A/opencode-2633-head/packages/opencode && \
  bun test message-v2.pilot.test.ts    # 1 pass / 1 fail  ← 分支级残留
cd /tmp/ac-pilot-A/opencode-2780-head/packages/opencode && \
  bun test message-v2.pilot.test.ts    # 2 pass
```
（跑 opencode 那三条**必须**先设好 XDG 四个变量，见上面第 5 条。用 `run_command.py` 会自动设。）

---

## 八、我对 A 的结论

- 原机制（mock drift）**未检验**，非证伪。
- 换出来的真机制（provider wire 契约互斥 → 保证震荡；未测试的 provider 字段 → 重复修复）**真实且可复现**。
- 但在 Bailey/Cadar + Cleverest + AgentBug-Smith 面前，只剩 **case-study 级增量**。
- 独立 case 数：Qwen 链算 1 个（三次翻转同一旋钮），opencode 算 1 个。**离「3–5 个独立案例」还差**。

→ 我把 A 从之前给的 2.5 分**下调**。
