# 第④篇的历史版本

2026-12-16

现行版本是 `../PAPER4-repair-scope-testing-zh.md`（2026-12-17 扶正自 V8，**目前只有中文** + 共用引文索引 `../PAPER4-repair-scope-testing-quotes.md`）。这里的五个文件是它更早的来路，**留着是为了能回查，不是备选**；较近的版本演进在 `../history/`。

| 文件 | 它是什么 | 为什么被取代 |
|---|---|---|
| `PAPER4-repair-generalization-zh.md` / `-en.md` | 证据装置齐全的版本，18,714 字 | 读不懂。开头从研究对象立起，不是从一个具体场景讲起 |
| `PAPER4-repair-generalization-quotes.md` / `-quotes-en.md` | 上一版的引文索引 | 内容已并入 `../PAPER4-repair-scope-testing-quotes.md`，v2 的 75 条逐字片段一条不少 |
| `PAPER4-repair-scope-testing-zh-v3.md` | 可读性重写版，12,073 字 | 好读，但打钩表、逐字引文、逐篇的构件论证、每问的「如果为假」全部为零 |

现行版本是这两版的合并：**v3 的骨架与读感 + 上一版的证据装置**，并把术语从「条件」统一成「修复适用范围」。

## 为什么改这个名

「条件」是代码里的一行 `if`；「适用范围」是一个**集合** —— 有大小、有边界，能纳进一个场景，也能排除一个场景。

换成集合语义之后，结果变量从「一段判断代码在不在」变成「一个范围怎么变」（保持 / 扩大 / 缩小 / 双向变化 / 未知），**这是可量的**。

**例外**：别人论文里的逐字引文一律不动，包括 RETRACE 的 `applicability conditions`、HarnessFix 那句 `a natural language description of the task conditions under which the repair applies or does not apply`。转述他们自己的叫法时也照他们的词 —— **他们叫它什么，和我们量什么，是两件事**，现行版本 §2.5 专门写了这个对应关系。
