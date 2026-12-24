# C1 独立审计 — Claude 审 Codex 的证据，2026-12-11

**对称审计原则**：我（负责 A）审 C 的证据，Codex（负责 C）审 A 的证据，谁都不审自己。
本文**不凭转述**，全部结论来自直接读 `C/runs/*.json` 和 `/tmp/acpilot-C` 工作树。

**总结论：C1 的证据全部核实通过，而且比 A 的证据链干净。但 C1 对 C 的研究主张贡献为零。**

---

## 一、案例

| 项 | 值 |
|---|---|
| 仓库 | QwenLM/qwen-code |
| PR | **#8636** `fix(core): resolve symlinks before granting read permission` |
| head | `2394afa79744afb18628217fde53eca4d7df4b58` |
| parent | `35108c0cf08231abadaa9303249acae018be0852` |
| parent 的 commit | `ci(autofix): run heavy autofix jobs on the ECS pool ... (#8603)` — **无关的 CI 改动，是干净的直接前驱** |
| 工作树 | `/tmp/acpilot-C/qw-8636`、`/tmp/acpilot-C/qw-8636-parent` |

---

## 二、四条运行日志对账：数字自洽

| 运行 | exit | 我实测读到的 | Codex 所述 | 核对 |
|---|---|---|---|---|
| `C1-head-developer` | 0 | Tests **157 passed / 1 skipped (158)**，2 files passed | permission 15 pass；paths 142 pass + 1 skip | 15+142=157 ✓，+1 skip=158 ✓ |
| `C1-parent-developer-backport` | 1 | Tests **10 failed / 139 passed / 1 skipped (150)**，1 file failed | permission 5 pass / 10 fail；parent 原 paths 134 pass + 1 skip | 5+10=15 ✓（与 head 同数）；139−5=134 ✓ |
| `C1-head-supplement` | 0 | **2 passed / 15 skipped (17)** | head 2 pass | ✓ |
| `C1-parent-supplement` | 1 | **1 failed / 1 passed / 15 skipped (17)** | parent 1 pass / 1 fail | ✓ |

**无一处夸大。**

附带一条 Codex 没强调的观察：head 的 `paths.test.ts` 是 142 pass，parent 是 134 pass，差 **8 条**。
说明 #8636 **在两个文件里都加了测试**，不只是 permission 那一个文件。这对 C1「修复自带针对性测试」的判断是加强，不是削弱。

---

## 三、「原样 backport」已验证，不是声明

```
sha256  file-read-permission.test.ts
  47de2654dfe45d59b482be2a836382e4252556654701a32ddb8a0526724a5aee  qw-8636/.../
  47de2654dfe45d59b482be2a836382e4252556654701a32ddb8a0526724a5aee  qw-8636-parent/.../   ← 完全相同

sha256  file-read-permission.pilot.test.ts
  d98449e3b25fdf8a025d4a47ecf95f391fa48b6dbfd46cf2e4b094ef2b4609b0  两侧完全相同
```

- 开发者测试两侧**字节相同** → **「原样 backport」成立，不是重写、不是简化**。
- 补充探针两侧也字节相同 → 它是**固定的观测仪器**，不是第二个变量。
- `git status --porcelain` 在 parent 只输出那两个测试文件为 `??` → **生产代码一行未改**。
- `file-read-permission.test.ts` 在 parent 是 `??`（untracked）→ 该测试文件在 parent **本来不存在**，是 #8636 随修复新增的。

---

## 四、失败方向逐条核实（最要紧的一条）

10 个失败**不是同一个方向**，这一点 Codex 说对了，我逐条验过：

| 方向 | 条数 | 断言 | 具体 |
|---|---|---|---|
| **过度放行**（安全方向） | **9** | `expected 'allow' to be 'ask'` | 植入 allow-list 根目录下的 symlink 逃逸：project-temp-dir、subagents-dir、global-temp-dir、user-skills-dir、user-extensions-dir、plans-dir 六个根，加上目录 symlink 穿越、dangling symlink（目标在外）、尚未创建的文件（藏在逃逸的目录 symlink 后面） |
| **过度拦截**（功能方向） | **1** | `expected 'ask' to be 'allow'` | 经 symlink 化的合法 allow-list 根访问文件，本应放行却去问 |

补充的 two-hop 探针同样**成对**：

| 探针 | parent | head | parent 挂的方向 |
|---|---|---|---|
| two-hop → 合成外部文件，应 `ask` | **fail** | pass | `expected 'allow' to be 'ask'` |
| two-hop → 留在 allowed root 内，应 `allow` | pass | pass | — |

**读数**：parent 的缺陷是**双向**的——既过度放行（9 条）又过度拦截（1 条）。
这说明 #8636 不是单纯「加一道防线」，而是把路径判定统一到 canonicalize 之后，**两个方向同时修正**。

---

## 五、层级声明核实：Codex 说的是准的

Codex 声明「只有合成临时数据、真实 permission helper，没有 live 模型 / 读文件工具端到端」。我核过，准确：

- 探针 import 的是**真实** `getFileReadDefaultPermission`（from `./file-read-permission.js`），**没有被 mock**。
- 全文件唯一的 `vi.spyOn` 打在 `Storage.getGlobalTempDir` / `Storage.getUserExtensionsDir` 上——只把**目录布局**重定向到临时沙箱，**没有替换被测的判定逻辑**。这个 seam 的位置是对的：隔离的是文件系统位置，不是被测策略。
- 用的是**真实 `fs.symlinkSync`**，真实两跳链、真实落盘文件。
  → **不属于「简化重写的 toy」**：symlink 解析机制是真跑的，只有数据是合成的。
- 确认没有 live 模型调用，没有走 read-file 工具的端到端路径。

**层级 = 单元级 + 真实文件系统 + 真实 policy helper + 合成数据。** 这个标签应当原样写进任何对外结果表。

---

## 六、C1 的正确计分（关键，不能含糊）

C1 是一例「**修复有效，且随修复配齐了针对性测试**」的正面对照：

- 没有发现 incomplete fix
- 没有发现测试盲区
- paired oracle（攻击阻断 + 合法行为保留）齐全，而且**是维护者自己写的**

所以：

| 项 | C1 贡献 |
|---|---|
| **可行性**（真实 helper 可测、backport 判据可用、差分干净） | **+1** |
| **C 的研究主张**（incomplete fix / 盲区普遍存在） | **+0** |
| **route / authorization-state modelling 有效性** | **+0** |

**最后一行必须特别强调（用户明确质询，成立）**：
C1 里压根没有残留，所以任何建模方法在它上面都无事可做。**跑通 C1 不构成对 route/state modelling 思路的任何正面证据。**
一个无残留案例最多能约束**误报率**，而误报率低是任何方法的底线要求，不是贡献。

我上一轮把 C1 称作「理想的阴性对照」，这个说法已收紧为上述三行。

---

## 七、一条对 C 自己 novelty 不利的推论（由 C1 导出，但它是真的）

C1 的维护者测试里**同时**包含「攻击被阻断」（9 条 must-ask）和「合法行为被保留」（1 条 must-allow）。

也就是说，**paired oracle 在这类仓库里是维护者的常规做法**，不是需要我们发明的东西。

我此前已撤回过 paired-oracle 的 novelty 主张；**C1 是来自 C 自己案例的、进一步的反面证据**。
这条对 C 不利，但必须留在台面上。

---

## 八、C 当前真实状态

| 项 | 状态 |
|---|---|
| 有执行证据的独立修复链 | **1**（#8636） |
| 涉及仓库（已执行） | 1（qwen-code） |
| 已采集未执行的 raw case | **7 个 / 3 仓库**（qwen-code #8636/#4932/#2850/#15681、opencode #6737、kilocode #13124/#12585） |
| 距用户设的 3–5 个独立 case | 差 2–4 |
| 原始 completeness 主张 | **未获支持** |
| 已验证的东西 | 真实 permission helper 可测；维护者自带成对判据；backport 差分干净、无网络依赖 |

---

## 九、我不接受的一个推论

> **C 样本少 ≠ C 方向差。**

1. C 的进度落后是**执行史**造成的：C 原本由我执行、被 safeguard 打断后才移交给 Codex。拿里程当裁判就是把工具故障当科学结论。
2. **单位样本的证据质量 C 比 A 高**：C1 的 10 条判据是维护者写的、成对、sha256 原样 backport；A 的 A2/A3/A4 每一条断言都是我自己构造的，「什么算对」得靠我论证。
3. C 的候选池更宽（7 case / 3 repo），A 执行完是 2 链 / 2 repo。

---

## 十、与 A 的对比：真实的不对称

目前唯一站得住的方向性区别，而且**两边各赢一半**：

| 维度 | A | C |
|---|---|---|
| oracle 来源 | **全部由我构造** | **维护者自带**，成对 |
| 判据可争议性 | 高（A4 分不开「漏了 Groq」和「有意不支持 Groq」） | 低（must-ask / must-allow 是维护者明确意图） |
| 是否产出支持论点的发现 | **是**（未发现针对性测试 1 例；incomplete fix 3 例：分支 / provider / 模型族） | **否** |
| 机制层级 | A2/A3/A4 真实生产代码；A2b 仅 source-extracted | 真实 policy helper + 真实 FS，仅数据合成 |
| 跨仓库广度（已执行） | 2 仓库 2 语言（第 3 个 goose 仅文档，无 cargo） | 1 仓库 |
| 复现稳健性 | A3 **需联网**拉 `models.dev`，否则退化为环境失败 | 四条日志**无外部网络依赖**，纯本地 FS |

**一句话：A 有料但判据软，C 判据硬但还没出料。**

---

## 十一、当前不选赢家

**A**
- 原始主张（test drift / mock 过期导致测试失效）：**无直接支持**。唯一相关的 A1 是设计错误的探针。
- 已执行并站得住的是一个**更窄**的东西：provider wire 契约互斥导致保证震荡；修复在后续历史中被部分丢失、且未发现针对性测试。真实、可复现，但**不是 A 原来要讲的故事**。

**C**
- 原始主张（completeness）：**未获支持**。
- 已验证的是**仪器可用**，不是论点成立。

**两边处在同一个位置：现象真实、主张未立。** 只是现象不同、仪器成熟度不同。

### 修正后的瓶颈判断

我上一轮说「A 和 C 卡在同一道 baseline 门上，一个实验决定两边命运」。**这是错的**，我把两条路线塌缩成一道门：

- **generic baseline 能找到，不否定实证研究的价值**——实证问的是普遍性、机制、后果，与能否自动发现无关。
- **baseline 找不到，也不自动等于 mechanism novelty**——可能只是 baseline 配得差。baseline 是技术路线的**必要证据之一，不是充分条件**，还需要指明是哪个结构信息在起作用并能 ablate 掉。

两条路线各自真正的门槛：

| 路线 | 必要证据 | A | C |
|---|---|---|---|
| **实证** | 代表性抽样；独立标注（≥2 人 + 一致性）；机制与**实际后果**的关联 | 抽样无（2 条链我挑的）；标注无；后果仅从 issue 正文推断 | 抽样无（7 个 raw 定向挑的）；标注无；C1 无后果可报 |
| **技术** | 强 generic baseline 对比；结构信息 ablation；TP/FP 可量化 | 全部未做 | 全部未做 |

**所以 A 和 C 都不是「差一个 baseline 实验」，而是两条路线的必要证据都基本为零。**

真实瓶颈是**抽样与独立标注**（实证路线的必要证据，且比 baseline 便宜）：从 8,260 个候选 PR 做一次**有抽样框**的筛选而非继续定向挑案例；对样本独立双标并报一致性；把「机制」与「实际后果」分开编码，后果要么有 issue/用户报告支撑、要么标为未知。

这件事做完之前，再加执行 case 只是把 A 的 2 条、C 的 1 条变成 3 条 4 条，**改变不了「样本不具代表性」这个根本缺陷**。

---

## 十二、本审计未做（如实声明）

- 未重跑 C1（采信 Codex 日志 + 工作树状态核对；日志的 argv/cwd/exit 与工作树 SHA、文件 sha256 一致）。
- 未跑覆盖率，所以 C1 是否存在**间接**覆盖未验证（同 A 的「未发现针对性测试」降级逻辑）。
- 未启动任何新的安全实验，未联系维护者，未发布漏洞。
- 未继续追远端调查（按用户指示停止）。
- 只读 `C/raw` 与 `C/runs` 作对照，未改动 C 的任何文件。
