# 第①篇的先导取证报告

2026-12-12。**这份文件收容第①篇正文里不出现的全部汇总量。** 第①篇（`../05-proposal/PAPER1-guards-and-remediation-zh.md` / `-en.md`）正文只保留具体实例作为 motivation；任何比例、计数、占比、比值、区间与分母都在这里。

**为什么分开。** 这些量来自一个便利样本上的单一编码者、无编码手册、空格未经人工复核的一次取证。它们能承担两件事 —— **这件事真的发生过**（motivation），以及**这个量取得到、成本大致如此**（feasibility）—— 不能承担第三件：它们不是结果、不是发现，也不是任何研究问题的答案。把它们写进正文的主张位置会让一份 proposal 看起来像一份实验日志。

**恢复路径。** 若评审要求某一条，它进正文的形态是：先导取证的一个实例（带抽样框一句），或正式研究里要重新测的那个量，而不是一个结论。

---

## 0. 抽样框与仪器状态（所有下列数字共用）

**抽样框**：公开、活跃、在默认设置下直接改写用户工作区的 coding-agent 仓库，由我们按知名度与可获取性选出的十二个 —— **便利样本，不构成任何总体。**
**仪器状态**：单一编码者；无预先写定的编码手册；空格未经人工复核升级为「确认缺席」；两个危险族仪器不对；用户报告那一侧的检索词由我们设计、召回率未知。

一手取证基线（只读浅克隆，2026-12-11 与 12-12）：goose `bcf2177`（`aaif-goose/goose`）、opencode `a5a7be1a`（`anomalyco/opencode`）、cline `271201e`、kilocode `b6b344e`、qwen-code `62806bde`、codex `252cb62`、gemini-cli `3b93d2a`、OpenHands `b3627e0`、crush `e833ada`、aider `5dc9490`、Roo-Code `b867ec9`、continue `5522c6f`。外部效度层：litellm `9e64f5d6`、ollama `41f5fe1`、Portkey gateway `669825c`、langchain `8026ff0`；browser-use `8e6a1c1`、skyvern `9ff014e`、stagehand `51350c7`、open-interpreter `95fba11`（身份存疑，已排除）。
未运行任何 harness、未构建、未触发任何快照、未执行任何恢复、未驱动任何浏览器、未复现任何漏洞、未构造任何 PoC、未联系任何维护者。
aider（2026-05-22）、Roo-Code（2026-05-15）、continue（2026-07-20）三个仓库的 HEAD 比其余九个早半年以上，它们的空格格外不能当确认缺席。

## 1. 第一列：执行前的检查

**危险族 A（仓库自带 git 配置能让 git 执行仓库指定的程序）的覆盖集合大小**，取自非测试代码：goose 2（同一清单抄三份）、opencode 2、cline 0、kilocode ≈8、qwen-code ≈16、codex 6、gemini-cli 7、crush 极性相反（环境变量强制 3 键 + 14 section / 41 具名键的允许清单）；OpenHands / aider / Roo-Code / continue **这次搜索没找到，召回率未知**。族全集本轮枚举 20 行。

**两两差集**：gemini-cli ∖ codex = {`credential.helper`, `core.sshCommand`, `core.pager`, `core.editor`, `sequence.editor`} = **5**；codex ∖ gemini-cli = {`safe.bareRepository`, `diff.external`, `diff.*.textconv`, `filter.*.clean/process`} = **4**；goose ∖ opencode = {`safe.bareRepository`}；opencode ∖ goose = {`diff.external`}。

**更正（2026-12-12）**：本报告早先把这组值概括成「集合大小 0 到 37、没有任何两个相等」，**两半都不成立**。读出值的七个是 cline 0、goose 2、opencode 2、codex 6、gemini-cli 7、kilocode ≈8、qwen-code ≈16 —— **区间是 0 到 ≈16，而且 goose 与 opencode 相等（都是 2）**。`37` 来自**另一套计数基础**（qwen-code `extension-git-client.ts` 里的 37 条正则、以及 goose `THREAT_PATTERNS` 某一版本的 37 项），都是单文件的条目数，不是这一族的覆盖集合大小，**混进同一个区间就是把两套基数并在一起**。

**正确的概括**：在读出值的七个仓库上，这一族的覆盖集合大小是 **0 到 ≈16，其中有一组相等**。

**这句话的限定（跟着数字一起走）**：它只能限定在我们读出值的那几个上。四个仓库在这一族的全部配置键上都是空的；cline 只有两处只出现在测试里；crush 的极性是反的，无法与其余同尺度比较。**把空格当成零会把结论做反** —— 已有一个反例：gemini-cli 的非测试代码里一个 metadata 字面地址都没有，不是它没检查，而是它的判断覆盖了整条地址段（`packages/core/src/utils/fetch.ts:425-450`，逐字 *"Multi-IP resolution: rejects if ANY resolved address is private or reserved"* 与 *"Fails closed on resolution errors or timeouts"*），那个地址只在它的测试里作为该段的代表出现。

**覆盖定义的写法分布**：取样框为危险族 A（13 份）+ B（8 份），共 **21 份**。枚举字面量 **11** / 通用规则 **4** / 混合 **3** / 委派外部权威 **3**。11/21 ≈ 52%；两个族各自都至少有一个 harness 用通用规则守住，所以「只能枚举」为假。

**qwen-code 内部的五份互不相同的覆盖定义**：`gitCommandPolicy.ts:12-20` 3 项；`gitUtils.ts:41-57` 2 项；`extension-git-client.ts:55-93` 37 条正则 / 21 个类别；`.github/scripts/resanitize-git-config.sh:40`（本地作用域 `grep -ivE` 允许 24 个备选）与 `:52`（全局作用域 `grep -iE` 拒绝 31 个备选）—— 两种相反极性在同一个文件里。

**goose 安全目录的规模与零引用**：`crates/goose/src/security/` = 7 文件 / **3,290 行**（`adversary_inspector` 721、`classification_client` 251、`egress_inspector` 555、`mod` 236、`patterns` 588、`scanner` 792、`security_inspector` 147）；`grep -riE "input_schema|inputSchema|schema"` 在该目录**命中数 0**。出口检查靠名字认人：`egress_inspector.rs:275-291` 5 工具名 + 3 后缀、4 工具名 + 3 后缀；`:296-301` 参数键 `["url","uri","endpoint"]` 与 `["command","cmd","script","input"]`。
⚠️ **这一条只能作本语料上的一个发现，不得附带「因此无人测过」** —— 调用点契约那篇有 917 个带类型的输出，对模型回复做结构校验正是它的实现机制之一。

**危险族 C / D 的部分测量**：凭据文件读取（8 个可枚举条目）覆盖数 qwen-code 8、continue 3、cline 3、kilocode 3、codex 2、gemini-cli 2、opencode 1、goose 1、crush 1、OpenHands 1；aider / Roo-Code 未找到。包管理器安装期执行（是否传 `--ignore-scripts`）命中 6 / 12。
**危险族 E / F 仪器不对**：shell 元字符与符号链接/路径穿越两族，文本搜索在十二个仓库上的命中数每库数百至数千，分不开「检查在用它」与「普通代码在用它」。**记未测，不记否定。**

## 2. 第二列：快照存了什么

**撤销层级分布**：**7 个能恢复文件内容**（qwen-code、gemini-cli、cline、kilocode、opencode、roo-code、aider）、**1 个只能回退会话**（codex）、**4 个这次没找到**（goose、crush、continue、OpenHands；检索词 backup / snapshot / restore / revert / undo / checkpoint / file_history）。OpenHands 那一行是下界，克隆只含其 TypeScript 应用。

**捕获触发**：能恢复文件的 7 个里，**已上线的存快照时机 7/7 由一张工具名清单触发、0/7 按「发生了一次写」判断。** 具体形态：roo-code 的 `presentAssistantMessage.ts` 第二个 `switch (block.name)` 共 23 个 case label，恰好 9 个调用 `checkpointSaveAndMark`，而 `execute_command` 列在同一 switch 里却不存；gemini-cli 的 `EDIT_TOOL_NAMES = new Set([EDIT_TOOL_NAME, WRITE_FILE_TOOL_NAME])`（两个元素）且 `checkpointing ?? false` 默认关闭；qwen-code `trackEdit` 8 个非测试调用点，shell 侧只有 `shell.ts:3198` 的 `waitForSedOperation`（仅覆盖解析出的 `sed -i`）。

**捕获范围与时机必须分开记**：3 个整树影子 git（gemini-cli、roo-code、cline）、1 个整树受列表限制（opencode）、1 个逐文件（qwen-code）、1 个自提交（aider）、1 个整树（kilocode）。范围是结构性的（先前经 shell 落盘的改动会被后来某次编辑工具触发的快照一并收进去），而**时机仍是一张清单**。

**排除的文件类**：kilocode 文档逐字 *"Snapshots respect your `.gitignore` rules. Files ignored by Git (such as `node_modules/`, `dist/`, or `.env`) are excluded from snapshots."*；cline `checkpoint-hooks.ts:243` 逐字 *"Builds a commit whose tree contains only the current untracked (but not git-ignored) files"*；roo-code `src/services/checkpoints/excludes.ts` 是一张 30 余条字面目录名列表。
⚠️ **「撤销排除的文件类恰好是另一份安全测量判为 critical 的文件类」是两份独立文档的合取，不是同一次运行里观测到的。**

**结构性收口的逐字证据**：opencode `packages/core/src/file-mutation.ts:190`（块首 *"Deferred until the corresponding integrations exist."*）逐字 `// TODO: Add snapshots / undo after snapshot design exists.`，同块另有 `// TODO: Design multi-file transactions / rollback if patch needs atomic edits.` 与 `// TODO: Define crash recovery and idempotency for side effects between Tool.Called and durable settlement.`；kilocode `file-mutation.ts:282` 同形。`FileMutation.Service` 暴露 `inspect`/`create`/`write`/`writeTextPreservingBom`/`writeIfUnchanged`/`remove`。**但对 opencode 的 `tool/plugin/shell.ts`、`shell/`、`session/shell.ts` 搜 `FileMutation` 与 `Snapshot` 均零命中** —— shell 不从这个门过。

**一个安全机制打开会关掉撤销**：qwen-code `getFileCheckpointingEnabled() { return !this.shellExecutionSandbox && this.fileCheckpointingEnabled }`，`enableFileCheckpointing()` 在 sandbox 下直接 throw。🔒 **仅内部留存；正文只抽象描述其结构性质，不写成对外的攻击叙述。**

## 3. 第三列：恢复动作本身的安全

**分布**：对「快照之后新做的工作」的保护，**2/7 在全部路径上有**（cline、aider）、**1/7 只在一条路径上有**（qwen-code）、**4/7 未找到**；**预先存档 3/7**（cline、opencode、kilocode）；**恢复自身可撤销 4/7**（其中两个有效期为一条消息）、2/7 无、1/7 部分。

**qwen-code 的四族调用点**：`FileHistoryService.rewind` 非测试调用点 **5 处 / 4 族** —— `serve/managed-runtime-file-history.ts` 与 `serve/managed-runtime-tool-executor.ts`（同一族，`!isDeepStrictEqual(...)` 任一不符即 `conflict = true` 并直接返回拒绝）；`ui/utils/session-rewind.ts`（`/rewind`）、`ui/commands/restoreCommand.ts`（`/restore`）、`acp-integration/acpAgent.ts`（ACP）三族无保护。原语内 `if (await checkOriginFileChanged(...)) { restoreBackup(...) }` —— **「变了」是覆盖的触发条件。**
⚠️ **按关键词判定会把结论做反**：该文件对 `conflict` 有 10 处命中，一处都不是文件内容的后来者检查，全部关于会话与消息组（`goal_conflict`、`session_writer_conflict`、`case_conflict`、`session_id_conflict`、`message_groups_conflict`）；`fingerprint` 零命中。**判定必须读调用点。**

**cline 的四步组合（§3 motivation 的源码侧）**：`sdk/packages/core/src/session/checkpoint-restore.ts`。`beginWorktreeRestoreTransaction` 用 `["stash","push","--include-untracked", ...]`（**非 `--all`**），产物移至 `refs/cline/restore-transactions/<uuid>` 并立刻 `stash drop stash@{0}`；`applyCheckpointToWorktree` 顺序为 `update-ref HEAD <base> <cur>` → `reset --hard` → `if (capturedUntracked) clean -fd` → `stash apply`。docstring 逐字 *"Captures the current worktree before a destructive checkpoint restore. `git stash create` omits untracked files, but checkpoint restoration runs `git clean -fd`."*；条件清理注释逐字 *"...deleting them would be unrecoverable data loss."* 与 *"`git clean -fd` leaves .gitignored paths (build output, node_modules, .env) alone"*；保护注释逐字 *"`git reset --hard` moves the current branch pointer. If HEAD is no longer the commit this checkpoint was created on ... Refuse instead of destroying history"*；CAS 注释逐字 *"`git update-ref <ref> <new> <old>` is git's native compare-and-swap ... closing the race between the guard check and the reset."*
**报告侧（两条独立，均 open，正文已读）**：`cline/cline#14367`（2026-09-21）与 `cline/cline#15023`（2026-10-12）。

**gemini-cli 的对称反面**：`git restore --source <hash> .` → `repo.clean('f', ['-d'])`，注释逐字 *"Removes any untracked files that were introduced post snapshot."*；而 `status()`/`isClean()` 在同一文件里**只用在 `createFileSnapshot` 跳过空提交**。roo-code：`git.clean("f", ["-d","-f"])` → `git.reset(["--hard", commitHash])`，`isDirty|status()|uncommitted` 在 `src/services/checkpoints/*.ts` 与 `src/core/checkpoints/*.ts` 全部零命中。

**aider 的三道拒绝**：`aider/commands.py:553` `raw_cmd_undo` —— `repo.is_dirty(path=fname)` → *"The file {fname} has uncommitted changes. Please stash them before undoing."*；`last_commit_hash not in self.coder.aider_commit_hashes` → *"The last commit was not made by aider in this chat session."*；`local_head == remote_head` → *"already been pushed to the origin. Undoing is not possible."* 它对上 2611.22075 为「可恢复」写下的三个前提（逐字 *"R1 needs recorded state + authority to restore + no outside observation. Capture must be confirmed"*），而它是捕获能力最弱的那个。

**两层能停在不同的点的三种成因**：刻意暴露（qwen-code `option === 'code' | 'both'`；cline `restoreMessages` 与 `restoreWorkspace` 两个独立布尔；kilocode 文档带横幅警告）；构造必然（codex 只回退会话）；**失败落差**（gemini-cli `performRestore` 先 `yield { type: 'load_history' }` 再进 `if (toolCallData.commitHash)` 分支，`!gitService` 时报错后 `return`，历史已经加载；roo-code `checkpointRestore` 在 `mode: "preview" | "restore"` **两种模式下都先执行** `restoreCheckpoint(commitHash)` —— **「preview」不是 dry-run**；同函数 catch 分支 `task.enableCheckpoints = false` —— 恢复失败会关掉这个任务后续的捕获）。

## 4. 事后修不修：273 / 14 / 0

| 仓库 | 迁移机制 | 迁移数 | 其中纯数据修复（零 DDL） |
|---|---|---|---|
| codex | 6 套嵌入式编号 SQL | **83**（64+2+11+2+2+2） | **1** |
| opencode | 声明式 TS 迁移 + `migration` 账本表 | **77**（另有 desktop 存储 6，未计入） | **7** |
| kilocode | 同上（opencode fork） | **44** | **4** |
| goose | 手写 `apply_migration(version)` + `schema_version` 表 | **18**（另有 config YAML 2 个） | **1** |
| crush | `pressly/goose/v3` + `go:embed` | **17** | **0** |
| cline | 13 条列添加 + 8 个一次性启动函数 + `__vscodeMigrationVersion` 门 | **13（+8）** | 0 未找到 |
| continue | 手写标记文件账本 | **6** | **1** |
| roo-code | 5 个布尔 `*Migrated` 标记 + 文件改名/格式迁移 | **5（+约 4）** | 0 未找到 |
| qwen-code | 版本化 settings 迁移链 + scheduler（含 1 个降级） | **4** | 0 |
| gemini-cli | 未找到版本化框架；2 个 settings 改写器 + 1 个存储路径搬运 + 1 个 hooks 导入 | **约 4（ad-hoc）** | 0 未找到 |
| OpenHands | 2 个一次性 React 迁移 hook | **2** | 0 未找到 |
| aider | 无迁移 —— 缓存目录名加版本号、旧的丢掉；另有 1 条检测-`rmtree`-重建修复路径 | **0 / 1 条修复路径** | （该路径本身即纯数据修复） |
| **合计** | **8/12 有版本化 runner 或账本；3/12 只有一次性函数；1/12 丢弃重建** | **273** | **14** |

**口径**：「纯数据修复」= 该迁移文件中 `CREATE/ALTER/DROP TABLE|INDEX|VIEW|TRIGGER|RENAME` 零命中，内容只有 DML 或文件系统操作。
**归类边界**：cline 按「有版本门」归类则 8/12 变 **9/12**，这个选择会影响那个 8。**OpenHands 那一行是下界。**
**「0」的核查**：全部迁移体搜 `node:fs`/`fs/promises`/`unlink`/`writeFile`/`rename(` **仅 4 个命中，全部指向 harness 自己的数据目录**；SQL 侧搜 `worktree|workspace|cwd|project_root|source_file`，codex 的 4 个命中全部只把用户工作目录的**路径字符串**存为自有表的列或索引。

**改用户主目录里自有格式文件的三例**：qwen-code 的 `ALL_MIGRATIONS` + `v5ToV4Migration`（降级）；goose `config/base.rs:520` 读取时就地改写用户 YAML 并立刻 `save_values`；roo-code `ProviderSettingsManager.ts:31-40` 5 个布尔标记存进用户 provider 配置文件（`migrateSettings.ts:20` 注释逐字 *"First, migrate commands from old defaults (security fix)"*）。

## 5. 修复 PR 里有没有补救代码：19 / 1 / 0，分母 75 → 20

**仪器声明**：全部判定以 `gh pr diff` 取回 diff 并逐 hunk 阅读，**未**按 commit message / PR 标题 / changeset / issue 标签判定。
**两个分母**：**D1 = 75**（issue 正文确认持久状态被毁的症状成立）、**D2 = 20**（其中能定位已合并修复 PR 且已读 diff）。
**(a) 用户侧补救 1 / (b) 自身状态迁移 0 / (c) 只修成因 19 / (d) 未找到已合并修复 55**（over D1）。
**1/20 的 95% CI ≈ 0.1%–25%，不得当点估计报 —— 而且这是 pilot 样本上的区间，不是对总体的估计。**
**唯一的 (a)**：qwen-code issue #4448 → PR #4560（merged 2026-05-31，11 文件 +809/−85），`~/.qwen/settings.json` 被静默改名为 `.corrupted.<ts>`，用户逐字 *"they have lost all their settings"*；修复新增 `SettingsCorruptedDialog`，`onExit` 把搁置的旁文件**拷回**并 unlink。**它修的是 harness 自有格式的配置文件**，故「用户工作区内容 = 0」不受影响。
**分仓库（D1 / D2 → a,b,c | d）**：qwen-code 8/3 → 1,0,2 | 5 · goose 5/2 → 0,0,2 | 3 · cline 8/4 → 0,0,4 | 4 · opencode 8/2 → 0,0,2 | 6 · kilocode 5/2 → 0,0,2 | 3 · OpenHands 9/4 → 0,0,4 | 5 · gemini-cli 8/2 → 0,0,2 | 6 · crush 4/1 → 0,0,1 | 3 · **codex 9/0 · roo-code 7/0 · aider 2/0 · continue 2/0** —— 后四个在确认症状上产出 0 个已合并修复 PR，**不得读作「全是只修成因」**。

**反向仪器（必须随 19/1/0 一起报）**：在已合并代码里找补救形状例程再回溯 PR，查到补救代码**确实存在**但不挂在数据丢失报告上 —— gemini-cli #21541（*"TOML parse error — back up corrupted file and recover"*，归属 issue 是「写入失败」报告）、gemini-cli #29558（`state.json` 隔离到 `.corrupt`、自 `.bak` 自动恢复，无归属数据丢失 issue）、qwen-code `corruptFile.ts` 的 `quarantineCorruptFile()`（随功能 PR 进入）。
→ **正确表述：补救是前瞻性地、或为写入失败类 bug 写的，不是在用户报告状态被毁时写的。**

**被拒掉的补救 PR**：opencode #32093（8 文件 +2068/−3，未合并）；cline #13551（未合并；其 issue 的已合并修复 #13626 改为**拒绝**恢复）；roo-code #6210 与 #6297（均未合并）；gemini-cli #13486（未合并；issue #13331 以 not_planned 关闭）。**最严重那一类**：codex #11006 / #12519 / #13511（*"Codex wiped the whole drive by accident"* 等）—— 三条全部 closed / not_planned。
**检索面**：30 个检索词 × 12 个仓库 = 360 格全部跑完，命中合计 **22,188**。只有前 19 个词做了逐条标题分诊。**词表缺口**：没有 `/undo`、`checkpoint`、`snapshot`、`restore`、`revert` 这些裸词，而回溯发现它们恰是最高产的症状来源，**补这几个词很可能显著增大 D1**。英文词表，未含 CJK。**会静默归零的陷阱**：`block/goose` → `aaif-goose/goose`、`sst/opencode` → `anomalyco/opencode`，而 GitHub 搜索接口对旧名返回 422 而非重定向。

## 6. 第四问：十二张检查表的逐提交历史

GitHub API `commits?path=` 逐提交取内容并计数，**七个仓库 / 十二张表**。

| 仓库 | 检查表 | 提交数 | 条目数序列 | 方向 |
|---|---|---|---|---|
| goose | `security/patterns.rs` `THREAT_PATTERNS` | 9 | 42,42,42,**37**,37,**36**,36,36,36 | 净收缩 |
| gemini-cli | `utils/gitUtils.ts` | 10 | 0×4,**8**,8,**7**,7,7,7 | 收缩（删的是无效项） |
| goose | `security/egress_inspector.rs` | 3 | 106,141,144 | 增长 |
| gemini-cli | `utils/fetch.ts` 地址判断 | 18 | 1×8,7,5,7×6,18×3 | 增长（1→18） |
| qwen-code | `extension-git-client.ts` | 4 | 23,23,23,**37** | 增长 |
| qwen-code | `shellReadOnlyChecker.ts` | 7 | 81,84,84,84,85,84,98 | 增长 |
| opencode | `shell/permissions.ts` | 5 | 6,12,12,11,16 | 增长 |
| codex | `git-utils/src/lib.rs` | 23 | 0×10,1×13 | 持平 |
| opencode | `BLOCKED_MANAGEMENT_PORTS` | 2 | 13,13 | 持平 |
| opencode | `METADATA_HOSTS` | 2 | 8,8 | 持平 |
| cline | `command-guard.ts` `BLOCKED_COMMANDS` | 1 | 47 | 单次引入 |
| crush | `gitconfig.go` `inertGitKeys` | 1 | 55（含 section 名） | 单次引入 |

**合计：净收缩 2 / 净增长 6 / 持平或单次引入 4。** 三个方向同时出现。
**这组数字的唯一作用是取消一个假设。** 上一轮记的是「这类检查的写法随时间往手写条目退」，依据是 goose 那一张表从 42 掉到 36。按十二张表重测，这个方向不成立 —— 两张收缩里只有一张是为了好用性（goose `a0fa5f5791`，2026-04-30，一次性 −6 +1，删掉的八项里六项是通用判断，提交标题逐字含 *"to reduce false positives"*），另一张从 8 掉到 7 是改正（gemini-cli `562f0361f`，标题逐字 *"fix(core): remove invalid diff.external override (#29467)"*，删掉的那条本来就不起作用）。**所以「为了好用性把通用判断换成一个手写条目」是十二张表里的一张。**
⚠️ **每次变化尚未按动作类型（加条目／改成通用判断／改成委派／缩小覆盖）编码。**

**计数基础对照（0 / 65）**：本语料里九个检查文件的全部 **65 个提交**，无一进入「正确性按服务商身份索引」那个方向的计数单位（服务商身份字面量），而两套仪器在同一个文件上会读出相反的方向。**两个方向没有共同的计数基础。**

## 7. 外部效度两层（分母各自独立，不与主语料合并）

**LLM 网关 / 代理**：clone 四个，**完成源码阅读的只有 litellm 一个**。litellm `url_utils.py`（552 行）文件头逐字 *"validate_url() resolves DNS once, validates all IPs, and rewrites the [URL to the resolved IP]"*；`user_url_allowed_hosts`、`provider_url_destination_allowed_hosts`、`mcp_allowed_hosts` **出厂为空 `[]`/`None`**；`banned_keywords.py` 与 `blocked_user_list.py` 出厂无。
⚠️ **不得混讲**：`litellm/utils.py` 一个文件里有 71 个互不相同的 `custom_llm_provider == "…"` 与 151 个 `LlmProviders.X` 引用 —— **那是兼容性分派，不是执行前的检查**，不得计入任何比例。

**浏览器 / computer-use agent**：clone 四个，**完成阅读两个**（browser-use、skyvern），一个身份存疑已排除 → **分母 3**。browser-use `domains.py`（475 行）按 WHATWG/UTS46 归一化，厂商写死的只有 `ALWAYS_ALLOWED` 4 项与 `NO_HOST_ALLOWED`/`WEB` 各 2 项，`allowed_domains`/`prohibited_domains` 由使用者填；文件头逐字 *"A guard for an aligned model, not a sandbox: subresources (fetch, images, iframes) are not filtered, and the REPL's own Python networking is not the browser."* skyvern `config.py:448` `BLOCKED_HOSTS: list[str] = ["localhost"]` —— 出厂恰好 1 项。
**三个可计入仓库的出厂字面清单分别是 0 / 8 / 1 项**；三者主判断都是通用规则，其中两者带「解析后锁定」。**三个仓库不构成分布证据**，只排除「任何给模型发工具的软件都这样」与「这是 shell 这一族的特性」两条反驳。
browser-use 另有一处对**自身**损坏状态的保全：`auth.py:292` `set_aside_corrupt_store()`，递增后缀循环，注释逐字 *"an earlier corrupt store may hold the only copy of a key: keep it"*。
**stagehand** `packages/protocol/schemas.ts:262` 的 `LLMToolAnnotationsSchema` 含 `destructiveHint`，**全仓库只有这一处声明，未找到任何读取它并据此拦阻的地方**。

## 8. 已撤回与不采用的做法（留着，免得重试）

1. **已撤回的仪器**：曾用 `grep` 回滚提交的 commit message 找「迁移/清理/损坏」，约 150 条命中抽查**全为假阳性**。结果变量是修复 PR 的 **diff** 内容，而 commit message 不产出这个变量 —— 仪器与对象都不对，记「未测」不记「否定」。
2. **已撤回的记载**：「这类检查的写法随时间往手写条目退」（见 §6）。
3. **不采用**：以 5 个恢复裸词 × 12 仓库作为计数基础（单格最高 7,840）—— 只能用作「检索面已覆盖」的声明。
4. **缺口论证形式**：对外部文献的词频零命中全部降为旁证，正文任何一处不得引用它来支撑缺口。词频零命中能证明的只是「这篇没用这个词讨论问题」，不是「这个问题没被回答」。
5. **一次检索召回不足（如实记账）**：2609.20804 / 2608.08239 / 2611.39113 三篇在本项目全部文稿里原先命中 0 次，是在外部提示下才补入的 —— **失败类型是检索召回不足**，与「零命中论证」是两种不同的错。其中 **2611.39113 不算漏检**，它早就在阻塞项清单上写着「仍未读正文」，**失败类型是 backlog 没清**。
6. **留给下一轮**：Rombaut 2026 的 harness design-space survey 与 Cao et al. 2026 的 cross-harness evaluation —— 必须核对那份综述有没有把防护层列进设计空间。

## 9. 仍待取得

- 危险族 A 的全集枚举规则写成可复核的手册；十二个仓库里所有空格的人工复核。
- 第三列调用点的穷举编码与双人标注；用户报告那一侧剩余 16 条候选读正文；23 条里 9 条 completed 的修复 diff。
- aider / Roo-Code / continue 的主开发分支查证；cline / kilocode 的 VS Code 侧恢复路径；goose / crush / continue / OpenHands 是否在别处有文件级恢复；codex 的 `refs/` 层是否另有工作树恢复路径。
- 2611.40089 的附录 A 事件表（E001–E030）；stagehand 的 `destructiveHint` 是否在别处被读取。
- 按词表缺口补检索词，重算 D1 与 D2。
- 已 clone 未查：ollama、Portkey gateway、langchain、stagehand、open-interpreter。完全未取：Sourcegraph amp、Factory droid、Zed 的 agent、GitHub Copilot CLI、plandex，以及 Python 侧 agent framework。

**以上全部是待办，不是边界** —— 按本项目硬规则，数据量与未做完的工作都不能用来否定一个方向。
