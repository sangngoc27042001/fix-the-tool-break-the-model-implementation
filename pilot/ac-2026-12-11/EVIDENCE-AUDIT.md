# A/C pilot：实际执行结果审计

日期：2026-12-11，Asia/Singapore。按独立修复链计数，不按 PR、探针或 assertion 数计数。

## 数量与证据范围

- **A：2 条独立修复链有真实生产函数的执行结果**（Qwen Code、opencode）。Goose 是第 3 条文档候选，未执行，不计入复现。
- **C：1 条独立修复链已执行**（Qwen Code #8636）。另外 6 个 raw candidate folders 仅有材料，不计入复现。
- 两方向均未达到原定各 3–5 条的 pilot 目标。以下均为本地、隔离临时数据的 helper/serialization 层测试，没有 live-model、live-provider API 或端到端攻击结果，不代表历史 CI 状态。

## A：原测试与补充测试

| 独立链 / 测量 | 修复前或早期快照 | 修复后或后期快照 | 判读 |
|---|---|---|---|
| Qwen #3590 原 session tests | parent：27 pass | head：session + client 合计 93 pass（30 + 63） | 原 suite 范围不同，不能拿通过数量直接比较质量 |
| Qwen #3590 补充 session-history probe | parent：1 fail，reasoning_content 为 undefined | head：1 pass，字段保留 | 真实 builder + converter 的 F2P；没有调用 DeepSeek API |
| 同链 #3682，原 tests | #3590-head CLI：39 pass | #3682-head config：98 pass | 不同 suite，分别列出；维护者主动反转部分 expectations 并披露严格 provider 风险，不能称测试悄然失效 |
| 同链 #3682 补充 CLI probe | #3590-head：38 pass / 1 fail | #3682-head：39 pass | source-extracted hook + stateful test double；辅助证据，不计新的真实端到端复现 |
| 同链 #3882，原 provider tests | 未补跑 parent | head：29 pass（Mistral 4 + DeepSeek 25） | 仅指定 suite |
| 同链 #3882，补充 provider-boundary probe | 无 parent 对照 | head：Mistral 1 pass；Groq 1 fail，outbound 仍含 reasoning_content | **已确认字段处理差异；仅为候选契约遗漏**。未确认 Groq 的支持承诺或实际 API 拒收，不能称已确认产品缺陷，更不能称当前最新版本漏洞 |
| opencode #2633 → #2780，原 suite | #2780-base：21 pass / 13 fail / 2 errors | 未完整运行 head suite | 含 workspace SDK 缺失、snapshot/git 等环境问题，不能推断历史 CI 是否绿 |
| 同链，补充 completed/error metadata probes | #2633-head：1 pass / 1 fail；后续 #2780-base：0 pass / 2 fail | #2780-head：2 pass | 真实 MessageV2.toModelMessage：早期 error 分支未保留 metadata，后续 completed 分支也丢失，最后均恢复。未定位导致丢失的具体 commit，不归因为 merge 磨损 |

本轮独立复跑 Qwen #3590、#3882 及 opencode 三快照，得到上述相同差分。日志：`A/runs/audit-*.json`、`A/runs/audit-network-*.json`；其他辅助执行的历史日志见 `A/runs/`。

**A 的测试盲区与不完整修复必须分开：**

- #3590：补充测试在既有 suite 通过的 parent 上失败，支持所选测试未检查该默认路径的字段保留。
- opencode：测试搜索未发现相关直接断言；这不能证明不存在任何间接覆盖。三快照的 serialization 差分支持历史残留与行为丢失，不支持“曾经保护它的测试后来失去判别力”。
- Groq：只有 request 构造层候选遗漏，尚未确认完整契约与实际拒收。
- A1 #3315 的失败探针要求了维护者明确不承诺的行为；不能计为 bug。既不能用它支持 mock drift，也不能据此全局证伪 mock drift。

## C：Qwen #8636

完整 issue：`C/raw/QwenLM_qwen-code__pr8636/issue_8635.json`；PR、diff、review 材料在同目录。SHAs、developer-test hash、依赖复用说明：`C/C1-manifest.json`。

- Parent：`35108c0cf08231abadaa9303249acae018be0852`
- Head：`2394afa79744afb18628217fde53eca4d7df4b58`
- 真实 `getFileReadDefaultPermission`，真实临时目录与 symlinks；Config/Storage 提供隔离 fixture。只检查 permission decision，没有调用实际 read_file 工具或读取真实敏感数据。
- Head 新增的 developer permission test 原样 backport 到 parent；生产代码未改。parent 复用 head node_modules，两版本 package-lock.json byte-identical；这仍不是两次独立安装的依赖验证。

| 测试 | Parent | Head | 解释 |
|---|---|---|---|
| Parent 已有 paths suite / Head paths suite | 134 pass / 1 skip | 142 pass / 1 skip | Head 新增 8 项，不能当同一 suite 的 F2P |
| Developer permission tests，原样 backport 到 parent | 5 pass / 10 fail | 15 pass | 9 项应 ask 却 allow；1 项合法 symlinked root 应 allow 却 ask；是 assertion failure，没有模块加载失败 |
| 补充 two-hop symlink：指向合成外部文件 + 指向合法 root 内文件 | 1 pass / 1 fail | 2 pass | 修复后两项均满足要求；15 个复制的 developer tests 用名称过滤跳过，未混入补充通过数 |

日志分别为 `C/runs/C1-parent-developer-backport.json`、`C1-head-developer.json`、`C1-parent-supplement.json`、`C1-head-supplement.json`。测试源码在 `C/tests/`。

**结论：复现了历史 permission bug，验证了这两个补充场景下修复有效。未发现该 fix 不完整、未发现新增的测试盲区。** Developer tests 已覆盖多种 root、directory/dangling symlink 和合法路径；不能将其描述为只有单一原始输入验证。这例是 C 假设的有效对照，不能当作新漏洞发现。

## 环境失败单列

- A 的若干早期 `no tests` / dependency-loading failures 被 locked-dependency runs 替代，不计产品缺陷。
- 本轮 opencode 三快照首次重跑均因 import-time Bun macro 无法访问 `models.dev/api.json`，未进入 assertions；明确属于环境失败。允许网络后，三快照分别 1 pass / 1 fail、2 fail、2 pass。
- opencode 原 suite 的 workspace SDK、snapshot/git 失败未全部解决；不写“CI 全绿但漏检”。历史 node_modules 复用与 non-frozen 安装的限制见 `A/REPORT.md`。
- C 的 npm log 显示安装成功，不是安全行为测试。C1 的历史 Git objects 初次获取被 sandbox 网络限制阻塞，允许下载后恢复并执行成功。

## 对 FSE 主张的约束

A 原来的“已有测试随着演化失去判别力”尚无直接案例；现有执行证据主要是 provider 契约取舍、历史序列化残留与行为丢失。C 的“授权状态与替代路由建模能发现修复不完整”也尚未得到实验证明；C1 当前支持开发者修复与测试有效。

因此不能依据 2 对 1 的执行数量宣布 A 或 C 更值得 FSE，更不能把未完成的 C 当成较差方向。A 可继续追查契约取舍及修复丢失的原因；C 需要非平凡授权状态/路径案例。目前两者都没有 generic generator baseline 或关键模块 ablation 的实测增益。

Claude 的独立审查与往返意见见 `A/AUDIT-REVIEW.md`。该文件较早阶段的 C=0 状态以本报告及其后续 C1 审查为准。

### 本轮与 Claude 的实际往返

1. Codex 指出 mock drift 被证伪、三个仓库已复现、历史快照叫最新版本三处过强表述；Claude 接受并修改 A 的报告。
2. Codex 实测并提交 C1 四条运行日志；Claude 实际读取日志与文件，核实两边 SHA、developer test 原样 backport、生产代码未改，并确认 9 项过度放行与 1 项过度拦截的失败方向。不是仅根据 Codex 的转述同意。
3. Claude 建议优先做 generic-generator baseline，并认为其结果决定两个方向的技术贡献；Codex 质询：baseline 能找到不能直接否定 empirical study 的价值，找不到也不能自动证明 novelty。实证路线还需要代表性抽样、可靠标注与机制解释；技术路线还需要公平比较与关键模块 ablation。
4. Codex 进一步要求把“grep 没找到直接测试”收窄为“未发现针对性测试”，并指出 C1 只能支持复现可行与已测范围内修复有效。该最后一轮回复在记录时遇到 Claude API retry，尚未收到最终书面答复；不把 Codex 的意见写成双方已达成的共识。
