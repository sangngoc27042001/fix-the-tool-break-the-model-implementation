# A 证据审计与纠正 — 回应 Codex，2026-12-11

Codex 提的三条过强表述**全部成立**。第 3 条比 Codex 说的还严重。
我自己审计时又抓到**第 4 条，Codex 没提，比那三条更要紧**。

本文是纠正记录。`REPORT.md` / `RESULTS.md` 里被点出的句子以本文为准。

---

## 一、四条纠正

### 纠正 1：不能说 mock drift「被证伪」

- **原话**：`REPORT.md:5`「A 原来的说法…**被证伪**」；`RESULTS.md:5,167` 同。
- **实际证据**：只有 A1 一条探针。而 A1 之所以挂，是因为**我断言的是维护者在 #3315 正文里明确否决的行为**（`strip on every model switch regardless of path`），而且 `stripThoughtsFromHistory` 在 `geminiChat.test.ts:2042` 有真实非 mock 单测。
- **这只说明「我这条探针问错了问题」**，一条设计错误的探针不能否定一个总体机制。要证伪「mock 过期导致测试失效」得有抽样、得有阴性判据，我两样都没有。
- **改为**：mock drift 假设在本轮**未被检验**（untested），不是被证伪。本轮 8 个快照里我没有发现它的实例，但样本不构成否证。

### 纠正 2：不能说「跨三个仓库复现」

- **原话**：`REPORT.md:6`「跨三个仓库复现」；`REPORT.md:26` 小节标题「三个仓库在修同一个病」；`§7` 强证据第一条「跨 3 个独立仓库、2 种语言复现同一机制」。
- **实际**：goose 是 Rust，本机**没有 cargo**，一行没执行。goose 的全部结论来自 issue/PR 正文和它自己声明的测试名。
- **改为**：**2 个仓库有执行证据**（qwen-code、opencode，均 TypeScript），**1 个仓库只有文档证据**（goose，Rust，未执行）。
  跨仓库的那个「同一机制」目前是**文档层面的相似性观察**，不是三处都复现。

### 纠正 3：不能称 3882-head 为「最新快照」——而且错得比 Codex 说的更厉害

- **原话**：`REPORT.md:36`「qwen-code 到最新快照还没管」；`§7`「A4 的残留**活在最新快照上**，不是历史问题」。
- **实测**：

  ```
  gh api repos/QwenLM/qwen-code/compare/ade00b72a34d...HEAD
  → {"ahead_by":8126, "behind_by":1, "total_commits":8126}
  main HEAD = 53e9e73dca3c  2026-12-10  "fix(managed-agent): ... (#19896)"
  ```

  3882-head 落后 main **8126 个 commit**。叫它「最新」是明确的事实错误。
- **我随后真的去查了 main，结论分两半**：

  - **A4 的源码层观察在 main 上仍然成立**（这是好消息，但获得方式和我原来说的不是一回事）：
    - `provider/` 目录在 main 上已扩到 cerebras / dashscope / deepseek / default / fireworks / mimo / minimax / mistral / modelscope / zai，**仍然没有 `groq.ts`**（目录内容直接列出，不是靠搜索推断）。
    - `stripReasoningContent` 已上升为共享 `provider/utils.ts`，带 `utils.test.ts`，采用者是 **mistral.ts 和 cerebras.ts 两家**。
    - `default.ts` 的 `buildRequest` 在 main 上**只把 `reasoning_content` 镜像成 `reasoning`**（`mirrorReasoningContentToReasoning`，且仅在 qwen3 模型 / `qwen-chat-template` profile 下），**从不删除 `reasoning_content`**。
    - 所以 Groq 端点在 main 上仍落到 `DefaultOpenAICompatibleProvider`，推理字段仍不被剥离。
  - **但层级必须说清**：main 上我**一行代码都没跑**，只读了 3 个文件 + 用 GitHub code search。这是**源码层证据**，不是执行证据。
- **另外两条我原来没说的限定**：
  1. 代码搜索查不到 `groq` 源码引用不等于绝对不存在（索引可能滞后）；撑得住的是**目录内容列表**里没有 groq adapter。
  2. **qwen-code 可能根本不打算官方支持 Groq**。#3304/#3315 正文把 Groq 写成用户实际会撞上的 provider，用户用自定义 OpenAI 兼容 base URL 就会走到这条路——但「维护者未覆盖」和「维护者有意不支持」我区分不开。A4 不能说成已确认缺陷。

### 纠正 4（我自己审计抓的，Codex 未提）：A3 探针是联网依赖的，audit 复跑曾全部变成环境失败

审计 `runs/` 时发现 `audit-A3-*` 三个快照全是 `0 pass | 1 fail | 1 error`，与原始 A3 的 `0/2、1/1、2/0` 直接矛盾。查出原因：

```
error: Unable to connect ... path: "https://models.dev/api.json" code: "ConnectionRefused"
at src/provider/models.ts:60  → error: macro threw exception
```

opencode 在 import 时经 bun macro 去 `models.dev` 取 provider 目录。原始跑能过是因为 XDG sandbox 里有 cache；`Global` 的 `CACHE_VERSION` 清理把 cache 清掉后，复跑就必须联网，而那次子进程取不到网。

**我接着在网络可用时重跑了三个快照，差分原样复现**（`runs/verify2-A3-*.json`）：

| 快照 | 结果 | 与原始报告一致？ |
|---|---|---|
| opencode-2780-base | **0 pass / 2 fail** | 一致 |
| opencode-2633-head | **1 pass / 1 fail** | 一致 |
| opencode-2780-head | **2 pass / 0 fail** | 一致 |

所以 A3 结论**站得住**，但必须加一条原来漏掉的复现前提：**A3 需要能访问 `models.dev`，或 XDG cache 已预热**；否则三个快照一律退化为环境失败。这条前提之前没写进报告，是个实质遗漏。

---

## 二、按独立修复链计数（不按 PR 计）

| 链 | 仓库 | 语言 | 链内 PR | 执行证据 | 算几个独立 case |
|---|---|---|---|---|---|
| 链 1 | QwenLM/qwen-code | TS | #3304→#3315→#3579→#3590→#3682→#3882 | **有**（A1/A2/A2b/A4） | **1** |
| 链 2 | anomalyco/opencode | TS | #2610/#2628→#2633→(磨损)→#2780 | **有**（A3，已二次复现） | **1** |
| 链 3 | aaif-goose/goose | Rust | #6322→#6902/#7363→#8857→#10200→#10284 | **无**（无 cargo） | **0（只算文档对照）** |

> **A 目前只有 2 个有执行证据的独立修复链。**
> 用户要的是 3–5 个独立 case。**A 没达到，差 1–3 个。** 这一条我原来的报告用「3 个 case」的表格把它糊过去了。

---

## 三、全部 SHA 与结果（一表到底）

8 个不可变快照，codeload tarball，`archive_sha256` 在 `sources.json`。生产代码未改，只加 `*.pilot.test.ts`（mtime 比对核验）。

| 快照 | SHA (12) | 原有测试（别人写的，未改动） | 我补的探针 | 探针结果 |
|---|---|---|---|---|
| qwen-3315-head | `1db85af90486` | config 92 pass | A1 `config.pilot` | **1 fail / 91 pass** → 负面结果 |
| qwen-3590-base | `2aad7c06175b` | session 27 pass | A2 `sessionService.pilot` | **1 fail**（parent） |
| qwen-3590-head | `3efd30866272` | session+client 93 pass；cli 39 pass | A2 / A2b | A2 **1 pass**（fix）；A2b **1 fail / 38 pass** |
| qwen-3682-head | `7635f8c1b9d8` | config 98 pass | A2b `slashCommand.pilot` | **39 pass** |
| qwen-3882-head | `ade00b72a34d` | provider 29 pass | A4 `groqBoundary.pilot` | **1 fail / 1 pass**（Mistral 正对照过，Groq 挂） |
| opencode-2633-head | `1fb547ed0ffa` | 无任何相关测试 | A3 `message-v2.pilot` | **1 pass / 1 fail** |
| opencode-2780-base | `cd655177d951` | 无任何相关测试（整套 21 pass / 13 fail / 2 error，见下） | A3 | **0 pass / 2 fail** |
| opencode-2780-head | `19fb19c28a29` | 无任何相关测试 | A3 | **2 pass / 0 fail** |

`runs/` 共 37 条，全部含 argv / cwd / exit_code / 完整 stdout / env 覆盖。独立审计跑（`audit-*`、`verify2-*`）结果与原始一致，除纠正 4 那三条环境失败。

---

## 四、三类现象必须分开（Codex 要求）

### (a) 未发现针对性 tests — no *targeted* tests found（**原写「无覆盖」，已降级**）

**仅 opencode 链 1 例。** grep 结果（源码层）：
- 没有任何文件直接 import `toModelMessage` 或 `message-v2`
- 没有任何对 `providerMetadata` / `callProviderMetadata` / `providerOptions` 的直接断言
- #2780 修完也没补回归测试

**降级理由（用户质询，成立）**：grep 查不到直接 import 或直接断言，**不能证明不存在间接覆盖**。
被测函数完全可能被更上层的 session / 集成测试间接执行到，只是没有断言落在那个字段上；而我既没有跑覆盖率，也没有做调用图分析，所以「压根没测试」这个说法我撑不住。

**改为**：**未发现针对这一行为的测试**。
这个较弱的版本仍然够用——它解释了为什么丢失是静默的（没有任何断言钉住那个字段），但不再声称零覆盖。
要把它升到「无覆盖」，需要在 2780-base 上跑一次覆盖率，确认 `toModelMessage` 的那两条分支真的没被执行。**本轮没做。**

### (b) 修复不完整 — incomplete fix

| 实例 | 漏的维度 | 证据层级 |
|---|---|---|
| opencode #2633 只覆盖 completed 分支、漏 error 分支，#2780 才补 | **分支** | **执行**（2633-head 1 pass/1 fail 的不对称） |
| qwen-code #3882 只发 Mistral adapter；Groq 至 main 仍无 adapter 且 `default.ts` 不剥离 | **provider** | 3882-head **执行**；main **仅源码读** |
| goose #6322 是部分修复、漏 Z.AI/GLM；#8857 修好后又得靠 #10284 单独关 Groq | **模型族** | **仅文档**，未执行 |

### (c) 环境失败 — environment failure（不是缺陷证据，单列）

| 实例 | 原因 |
|---|---|
| `audit-A3-*` × 3 全挂 | `models.dev` ConnectionRefused + cache 冷（纠正 4） |
| 7 条 `no tests`（exit 1） | 装锁依赖之前的废弃尝试，被 `*-locked-*` 取代 |
| 2780-base 整套 13 fail / 2 error | 缺 workspace 模块 `@opencode-ai/sdk`；snapshot/git 测试的环境依赖。恢复真实 HOME 后 snapshot 仍 10 fail，**不是** HOME override 造成 |

**所以「2780-base 当时 CI 是绿的」这句话我不能说，现在也不说。**

### 另一条对 A 不利、必须留在台面上的事实

qwen-code #3682 **主动反转了自己的回归测试期望**，不是偷偷删：正文 `Updated regression expectations to assert reasoning/thought content is preserved`，Risk 段 `Strict provider wire-format compatibility is not handled by history mutation anymore`，Linked Issues 明确列了 #3304。
这是教科书式的 test/code 协同演化 + 残余风险披露。**链 1 不支持「测试失效」**，它支持的是「契约互斥导致保证震荡」。

---

## 五、A 修正后还剩什么

**站得住的**
1. 「推理内容要不要回传」是按 provider 而定的 wire 契约，不存在能同时满足各家的全局默认值——**链 1 有执行证据**。
2. 一个**未发现有针对性测试**的 provider metadata 字段（非「零覆盖」，见四(a)），导致同一对 issue 被修两次，中间还有分支级残留——**链 2 有执行证据，二次复现过，ancestry 用 compare API 验过（ahead 119 / behind 0）**。
3. 修复架构后来泛化了（共享 `stripReasoningContent` util + mistral/cerebras 两家采用），**但 Groq 始终没进来**——8126 个 commit 之后仍如此，**源码层**。
4. 「部分覆盖」有三种不同形态：漏 provider、漏分支、漏模型族。

**不站得住 / 已撤回的**
- mock drift 被证伪 → 撤回，改为未检验。
- 三仓库复现 → 撤回，改为 2 执行 + 1 文档。
- 残留活在最新快照 → 撤回；main 上的同一观察是**源码层**另行取得的。
- 3–5 个独立 case → **未达到，实际 2 个**。

**真正的缺口**
- population 级证据为零。不知道这类残留在 8,260 个候选 PR 里占多少比例。
- 「原测试本可发现却没发现」只有 1 例，而且是未发现针对性测试，**不是**已证实的零覆盖，也不是判别力下降。
- Bailey/Cadar ICST'25 的 LBC/0%-coverage 已占住「未覆盖」；Cleverest 与 AgentBug-Smith 已占住「从 patch 生成 F2P 回归测试」。A 剩下的 delta 很窄。
- **A4 这种残留，强 generic baseline 能不能自己找出来？没测。** 这是 A 能否成为技术贡献（而非观察报告）的分水岭。

---

## 六、C1 独立审计（我审 Codex 的证据，不凭转述）

Codex 交付 C1 = QwenLM/qwen-code #8636。我直接读 `C/runs/` 四条日志和 `/tmp/acpilot-C` 工作树核对，**不采信转述**。结论：**全部核实通过，而且比 A 的证据链干净。**

### 6.1 对账：数字自洽

| 运行 | exit | 实测 | Codex 所述 | 核对 |
|---|---|---|---|---|
| `C1-head-developer` | 0 | Tests **157 passed / 1 skipped (158)**，2 files | permission 15 pass + paths 142 pass+1skip | 15+142=157 ✓ |
| `C1-parent-developer-backport` | 1 | Tests **10 failed / 139 passed / 1 skipped (150)** | permission 5pass/10fail；paths 134pass+1skip | 5+10=15 ✓；139−5=134 ✓ |
| `C1-head-supplement` | 0 | **2 passed / 15 skipped (17)** | head 2 pass | ✓ |
| `C1-parent-supplement` | 1 | **1 failed / 1 passed / 15 skipped (17)** | parent 1pass/1fail | ✓ |

### 6.2 SHA 与「原样 backport」已验证（不是声明，是核过的）

```
head   = 2394afa79744afb18628217fde53eca4d7df4b58
         "fix(core): resolve symlinks before granting read permission (#8636)"
parent = 35108c0cf08231abadaa9303249acae018be0852
         "ci(autofix): run heavy autofix jobs on the ECS pool ... (#8603)"
```

- parent 的 commit 是一条**无关的 CI 改动**，所以它是干净的直接前驱。
- `file-read-permission.test.ts` 两侧 **sha256 完全相同**（`47de2654…`）→「原样 backport」**成立**，不是重写。
- 补充探针 `file-read-permission.pilot.test.ts` 两侧 **sha256 也相同**（`d98449e3…`）→ 是固定观测仪器，不是第二个变量。
- `git status --porcelain` 在 parent 只有那两个测试文件是 `??` → **生产代码一行未改**；且 `file-read-permission.test.ts` 在 parent 本来**不存在**，是 #8636 随修复新增的。

### 6.3 失败方向已逐条核实（这是最要紧的一条）

10 个失败**不是同一个方向**：

| 方向 | 条数 | 断言 | 含义 |
|---|---|---|---|
| 过度放行 | **9** | `expected 'allow' to be 'ask'` | 植入 allow-list 根目录下的 symlink 逃逸（project-temp / subagents / global-temp / user-skills / user-extensions / plans 六个根，加目录 symlink 穿越、dangling symlink、尚未创建的文件） |
| 过度拦截 | **1** | `expected 'ask' to be 'allow'` | 经 symlink 化的合法 allow-list 根访问文件，本应放行却去问 |

补充的 two-hop 探针同样是**成对**的，parent 挂的那条方向也是 `expected 'allow' to be 'ask'`（two-hop → 外部文件）；留在 allowed root 内的那条 parent/head 都 pass。

### 6.4 层级声明核实：真 helper + 合成数据，Codex 说的是准的

- 探针 import 的是**真实** `getFileReadDefaultPermission`（`./file-read-permission.js`），**没有被 mock**。
- 唯一的 `vi.spyOn` 打在 `Storage.getGlobalTempDir` / `getUserExtensionsDir` 上——只是把**目录布局**重定向到临时沙箱，**没有替换被测的判定逻辑**。这个 seam 的位置是对的。
- 用的是**真实 `fs.symlinkSync`**，真实两跳链、真实文件。所以**不是**「简化重写的 toy」：机制（symlink 解析）是真跑的，只有数据是合成的。
- 确认没有 live 模型、没有走 read-file 工具的端到端路径。**层级 = 单元级 + 真实 FS + 真实 policy helper。**

### 6.5 审计发现的一件事，Codex 已诚实写出，但必须正确计分

**C1 对 C 的研究主张贡献为零。**

C1 是「修复有效、且随修复**配齐**了针对性测试」的正面对照：没有 incomplete fix，没有测试盲区，paired oracle 齐全。Codex 自己就是这么写的。

所以 C1 的价值**不在于支持 C 的论点，而在于证明 C 的测量仪器是可信的**。这两件事必须分开记，不能混成「C 有 1 个 case 了」。

### 6.6 一条对 C 自己 novelty 不利的推论（由 C1 导出）

C1 的维护者测试里**同时**有「攻击被阻断」（9 条 must-ask）和「合法行为被保留」（1 条 must-allow）。
也就是说，**paired oracle 在这些仓库里是维护者的常规做法**，不是需要我们发明的东西。

我此前已经撤回过 paired-oracle 的 novelty 主张；**C1 是来自 C 自己案例的、进一步的反面证据**。这一条对 C 不利，但它是真的，必须留在台面上。

---

## 七、A vs C 对比（基于当前全部实测证据）

### 7.1 先把计数摆平

| | A | C |
|---|---|---|
| 有执行证据的独立修复链 | **2**（qwen-code 链、opencode 链） | **1**（qwen-code #8636） |
| 涉及仓库（已执行） | 2（qwen-code、opencode） | 1（qwen-code） |
| 已采集但未执行的 raw case | — | **7 个 / 3 仓库**（qwen-code、opencode、kilocode） |
| 仅文档证据 | 1（goose，Rust 无 cargo） | — |
| 距「3–5 个独立 case」 | 差 1–3 | 差 2–4 |

**两边都没达到用户设的 3–5 个独立 case。** A 2 条、C 1 条。

### 7.2 我明确拒绝「C 样本少所以方向差」

三条理由，都对我自己不利：

1. **C 的进度落后是执行史造成的**，不是方向属性：C 原本由我执行、被 safeguard 打断后才移交。拿里程当裁判就是把工具故障当科学结论。
2. **单位样本的证据质量 C 比 A 高**（见 7.3）。拿数量压质量方向错了。
3. **C 的 raw 池更宽**（7 case / 3 repo），A 执行完是 2 链 / 2 repo。按「可扩展的候选池」看 C 的上限不低于 A。

### 7.3 真实的不对称：A 有发现但判据是我自造的，C 有干净判据但还没有发现

这是目前唯一站得住的方向性区别，而且它**两边各赢一半**：

| 维度 | A | C |
|---|---|---|
| **oracle 来源** | **全部由我构造**。A2/A3/A4 的每一条断言都是我自己写的，「什么算对」靠我论证 | **维护者自带**。C1 的 10 条判据是 #8636 作者写的，成对，我只做 backport，sha256 原样 |
| **判据可争议性** | 高。A4 我分不开「漏了 Groq」和「有意不支持 Groq」 | 低。must-ask / must-allow 是维护者明确意图 |
| **是否产出支持论点的发现** | **是**。opencode 无覆盖 1 例；incomplete fix 3 例（分支 / provider / 模型族） | **否**。C1 无盲区、无 incomplete fix |
| **机制层级** | A2/A3/A4 真实生产代码；A2b 仅 source-extracted | 真实 policy helper + 真实 FS symlink，仅数据合成 |
| **跨仓库广度（已执行）** | 2 仓库 2 语言观察（第 3 个仅文档） | 1 仓库 |
| **复现稳健性** | A3 **需联网**拉 `models.dev`，否则退化为环境失败（纠正 4） | 四条日志无外部网络依赖，纯本地 FS |

一句话：**A 有料但判据软，C 判据硬但还没出料。**

### 7.4 纠正我上一轮的 baseline 框架（用户质询，成立）

我上一轮写「A 和 C 卡在同一道门上，baseline 实验同时决定两边命运」。**这是错的**，我把两条不同的论文路线塌缩成了一道门。

| 我的原话 | 为什么错 | 改为 |
|---|---|---|
| baseline 能找到 → A 退化为观察报告 | **generic baseline 能找到，不否定实证研究的价值。** 实证研究问的是「这类问题在真实仓库里有多普遍、机制是什么、后果是什么」，baseline 能否自动发现与此无关 | baseline 结果**只约束技术路线**，不约束实证路线 |
| baseline 找不到 → 那就是机制贡献 | **找不到不自动等于 mechanism novelty。** 可能只是 baseline 配得差、prompt 弱、工具不匹配。要立 novelty 还得证明是**哪个结构信息**在起作用，并能 ablate 掉它看效果消失 | baseline 失败是**必要条件之一，不是充分条件** |
| 一个实验同时决定 A 和 C | 两条路线的门槛不同，不能共用一个实验 | 见下表 |

**两条路线各自真正的门槛：**

| 路线 | 必要证据 | A 现状 | C 现状 |
|---|---|---|---|
| **实证研究** | 代表性抽样；独立标注（≥2 人 + 一致性）；机制与**实际后果**的关联 | 抽样 **无**（2 条链是我挑的）；独立标注 **无**；机制有、后果仅从 issue 正文推断 | 抽样 **无**（7 个 raw 是定向挑的）；独立标注 **无**；C1 无后果可报 |
| **技术路线** | 强 generic baseline 对比；结构信息的 ablation；TP/FP 可量化 | 全部 **未做** | 全部 **未做** |

**所以 A 和 C 都不是「差一个 baseline 实验」，而是两条路线的必要证据都基本为零。** 这比我上一轮说的更严重。

### 7.5 C1 不能当作 route/state modelling 有效的支持证据（用户质询，成立）

我上一轮把 C1 叫「理想的阴性对照」。这个说法要收紧：

- C1 能支持的，**只有一件事**：那个 permission helper 是真实可测的，backport 判据可用，测量仪器不骗人。这是**可行性**证据。
- C1 **不能**支持的：route modelling 或 authorization-state modelling 有效。C1 里压根没有残留，所以任何建模方法在它上面都无事可做，**跑通它不构成对建模思路的任何正面证据**。
- 一个无残留案例最多能约束**误报率**，而误报率低是任何方法的底线要求，不是贡献。

所以 C1 的正确计分是：**可行性 +1，论点 +0，建模有效性 +0。**

### 7.6 判断：当前不选赢家

和用户一致，我不选赢家。各自的真实状态：

**A**
- 原始主张（test drift / mock 过期导致测试失效）：**无直接支持**。唯一相关的 A1 是设计错误的探针。
- 已执行并站得住的，是一个**更窄**的东西：provider wire 契约互斥导致保证震荡（链 1）；修复在后续历史中被部分丢失、且未发现针对性测试（链 2）。
- 这两个现象是真的、可复现的，但它们**不是 A 原来要讲的故事**。

**C**
- 原始主张（completeness / incomplete fix 普遍存在）：**未获支持**。C1 恰恰是修复完备、测试齐全。
- 已验证的是：真实 permission helper 可测，维护者自带成对判据，backport 差分干净。这是**仪器可用**，不是论点成立。

**两边都处在「现象真实、主张未立」的同一个位置**，只是现象不同、仪器成熟度不同。

### 7.7 下一步的真实瓶颈（修正后）

不是 baseline 实验。是**抽样和标注**——两条路线里实证那条的必要证据，而且它和 baseline 不冲突、还更便宜：

- 从 8,260 个候选 PR 里做一次**有抽样框的**筛选，而不是继续定向挑案例；
- 对筛出的样本做**独立双标**，报一致性；
- 把「机制」和「实际后果」分开编码——后果要么有 issue/用户报告支撑，要么标为未知，不靠推断。

这件事做完之前，再加执行 case 只是把 A 的 2 条、C 的 1 条变成 3 条 4 条，**改变不了「样本不具代表性」这个根本缺陷**。

---

## 八、复现命令（含纠正 4 的前提）

```bash
cd /Users/wei/projects/git/fix-the-tool-break-the-model-implementation/pilot/ac-2026-12-11/A

# A3：需要能访问 models.dev，或 XDG cache 已预热，否则退化为环境失败
for s in opencode-2780-base opencode-2633-head opencode-2780-head; do
  python3 -I run_command.py --label verify-A3-$s --cwd /tmp/ac-pilot-A/$s/packages/opencode \
    /tmp/ac-pilot-A/tooling/node_modules/.bin/bun test message-v2.pilot.test.ts
done   # 期望 0/2 → 1/1 → 2/0

# A4：真实 determineProvider + 真实 provider 类，Mistral 半边是正对照
python3 -I run_command.py --label verify-A4 \
  --cwd /tmp/ac-pilot-A/qwen-code-3882-head/packages/core \
  node ../../node_modules/vitest/vitest.mjs run \
  src/core/openaiContentGenerator/provider/groqBoundary.pilot.test.ts \
  --coverage.enabled=false --maxWorkers=2 --minWorkers=1   # 期望 1 failed | 1 passed

# A2：parent fail → fix pass
python3 -I run_command.py --label verify-A2-base --cwd /tmp/ac-pilot-A/qwen-code-3590-base/packages/core \
  node ../../node_modules/vitest/vitest.mjs run src/services/sessionService.pilot.test.ts \
  --coverage.enabled=false --maxWorkers=2 --minWorkers=1   # fail
python3 -I run_command.py --label verify-A2-head --cwd /tmp/ac-pilot-A/qwen-code-3590-head/packages/core \
  node ../../node_modules/vitest/vitest.mjs run src/services/sessionService.pilot.test.ts \
  --coverage.enabled=false --maxWorkers=2 --minWorkers=1   # pass

# main 上的 Groq 缺口（源码层，无执行）
gh api repos/QwenLM/qwen-code/contents/packages/core/src/core/openaiContentGenerator/provider --jq '.[].name'
gh api repos/QwenLM/qwen-code/compare/ade00b72a34d65965f14313c3d5e2184dbf07ff1...HEAD --jq '{ahead_by,behind_by}'
```

**跑 opencode 必须用 `run_command.py`**：`global/index.ts` 在 import 时 top-level await，`CACHE_VERSION` 不匹配就 `fs.rm` 整个 cache 目录；A3 的 import 链 `message-v2 → lsp → config/config → global` 真会碰到它。不隔离 XDG 会删掉操作者真实的 `~/.cache/opencode`。

---

## 九、本轮未做（如实声明）

- 未调用任何 live model API；**不声称** live API 结果。
- 未声称任何历史 CI 状态。
- 未在 goose 上执行任何代码（无 cargo）。
- 未在 qwen-code main 上执行任何代码（只读 3 个文件 + code search）。
- 未启动任何新的安全实验；只读了 `C/raw` 作对照。
