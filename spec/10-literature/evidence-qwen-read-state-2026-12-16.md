# 取证 — v7 §1.2 的读取状态案例链（qwen-code）

**核验日期** 2026-12-16，经 `gh api` 取公开页面元数据与正文。
**起因**：现行稿 `../05-proposal/PAPER4-repair-scope-testing-zh.md`（扶正自 v7）的 §1.2 是全文开篇案例，但这四个编号
在本仓库（spec / 001_data_crawling / pilot）**此前零记录**，无 evidence 文件、无任何提及。

| 编号 | 类型 | 状态 | 关键时间 | 标题（逐字） |
|---|---|---|---|---|
| [#4239](https://github.com/QwenLM/qwen-code/issues/4239) | issue | closed | 2026-05-17 开 | *Assistant is forced to re-read files it already read, after the session has be…* |
| [#4243](https://github.com/QwenLM/qwen-code/pull/4243) | PR | **merged** | **2026-05-18T02:05:44Z** | *fix(core): preserve read-before-write state across idle microcompaction* |
| [#17465](https://github.com/QwenLM/qwen-code/pull/17465) | PR | **merged** | **2026-11-18T02:36:55Z** | *fix(core): converge Read unchanged-dedup with the preview lineage* |
| [#15526](https://github.com/QwenLM/qwen-code/issues/15526) | issue | **open** | 2026-10-25 开 | *bug(core): in warn mode the loop reminder is sent once, then a 59-call identic…* |

规模：#4243 为 3 commits / +807−25 / 8 文件；#17465 为 8 commits / +441−53 / 10 文件。
**两个 PR 都已合并** —— §1.2 若只对 #17465 写「后来合并的」，对 #4243 亦应如实（它早在 2026-05-18 即合并）。附录 B.4 的表已按两者的**合并日期**标注，与此处核验一致。

## §1.2 的逐条可核性

| v7 正文的陈述 | 一手记录 | 判 |
|---|---|---|
| 「模型连续 **59 次**用相同参数读取同一个文件」 | *"59 of those calls are consecutive"*（该文件共 70 次相同参数调用） | ✓ |
| 「每次都只得到"文件未变"的提示」 | 每次均为同一 **419-byte** 的 *"file unchanged since last read in this session"* stub | ✓ |
| 「持续了约 **25 分半**」 | *"from `10:53:17` to `11:18:50` UTC, **25.5 minutes**"*，同一 `promptId` 内 | ✓ |
| 「随后模型才换了（动作）」 | *"the model left the loop **by itself** at `11:19:12`, with a different call"* | ✓ |
| 「作者让真实模型读取**两个**文件，等空闲清理发生后，明确要求助手直接编辑、不再重读。助手第一次就编辑成功」 | #4243 comment 4470750499（tanzhenxin, 2026-05-17）*"Live interactive run (real model) — VERIFIED_FIXED. **Read two files**, idled past the threshold, then asked for an edit without a re-read: the edit applied on the first attempt, no re-read of the unchanged file"* | ✓ |

**§1.2 无一处与一手记录冲突。**

## #4243 的测试记录（comment 4470750499，逐字要点）

五格对照表，每格给 before / after：① 空闲后编辑已读文件 —— 前 ❌ 被拒 *"has not been read in this session"*；
② 空闲后覆写助手自己先前写的文件 —— 前 ❌ 同样误拒；③ 编辑磁盘上**确实变过**的文件 —— **前后都 ✅ 正确拦截**；
④ 重读一个缓存输出被空闲清理裁掉的文件 —— 前后都 ✅ 重新吐真实字节；⑤ 仍在最近窗口内的文件 —— 前 ⚠️ *"Also got reset unnecessarily"*，后 ✅ 未动。

验证手段自陈：**确定性单元 267/267 通过**，「不带模型」复现每个接缝（读取记录、读取捷径、空闲清理路径恢复、client 接线），
含三个保守回退（路径不可解析 / 不可 stat / inode 被替换）；另有一次真实模型交互运行；typecheck / build / bundle 均干净。

> **对本研究有用的是第 ③ 格和第 ⑤ 格**：修复必须让「真的变了就拦」继续成立（③ 前后同为 ✅），
> 同时把「不该重置的别重置」纠正过来（⑤）。这正是**动作不变、适用范围变了**的形态 ——
> 被改的不是「要不要拦」，而是「对谁拦」。

## #15526 的根因（同一现象在护栏层的第二例）

issue 正文自陈根因位于 `packages/core/src/services/loopDetectionService.ts`（0.26.0，0.26.1 常量与默认相同）：

- `remind(key, …)` 在 `loopProtectionHandled.has(key)` 时提前返回，而 **key 是循环的*种类***（`"identical"` / `"cap"` / `"shell"`），
  只在工具调用 key 改变或重试时才清。⇒ 第 3 次相同调用发了**一次**提醒，之后 **40 次一声不吭**。
- `model.skipLoopDetection` **默认 `true`**，所以专为这个形状设计的 `read_file_loop` 启发式（15 次调用窗口内 8 次读）**从未运行**。
- `warn` 模式下 `onAlwaysOnStopPoint()` 调 `remind()` 后返回 `false`：既不停也不升级。

报告者明确**不要求停**（并引 #9733 说明停有假阳：read → edit → read 的验证循环看着重复其实在推进），
只要求警告「确定性地、反复地、逐步明确地」到达。

> **这是同一枚硬币的另一面，§1.2 目前没用上。** 护栏自己的适用范围塌成了「每轮每种一次」——
> 被抑制的不是某一次提醒，而是该轮内这一*类*的全部后续提醒。
> 从模型视角看，*"a turn that repeated the same call 59 times looked exactly like a productive turn."*

## 引用时必须带的范围事实

- **#15526 仍 open**，是被观察到的症状，**不是一次修复** —— 不得与 #4239/#4243 的修复链并列为同类材料。
- 其环境为 **Windows 11 + qwen-code 0.26.0 + 本地 OpenAI 兼容模型 `ornith-1.5-35b-a3b`（262k 上下文）**，
  `settings.json` 未设 `model.loopProtection` / `model.skipLoopDetection` / `model.maxToolCallsPerTurn`，即**出厂默认生效**。
  单一会话、单一用户报告。
- 「70 次 / 59 次连续 / 25.5 分钟」为**报告者自述从会话 transcript 计数所得**（原文 *"counted, not estimated"*），
  本次核验到的是该自述本身，**未独立重放该会话**。
- 本文件只核**公开元数据与正文逐字**；两个 PR 的 diff 内容未在此次逐行审读。
