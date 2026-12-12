# npm 按版本下载量 —— 每周前瞻快照

`npm_version_snapshot.py` 的说明文件。第一个快照已落盘于
`001_data_crawling/data/npm_snapshots/2026-12-11/`。

---

## 1. 为什么必须每周跑（不能补采）

| 想要的东西 | 端点 | 能回溯吗 | 有版本拆分吗 |
|---|---|---|---|
| 按版本的周下载量 | `api.npmjs.org/versions/<pkg>/last-week` | **不能，只有上一周** | 有 |
| 包级日下载量 | `api.npmjs.org/downloads/range/<a>:<b>/<pkg>` | 能（回到 2015 年） | **没有** |

实测确认（2026-12-11，`@anthropic-ai/claude-code`）：

```
/versions/<pkg>/last-week                 -> 200
/versions/<pkg>/last-day                  -> 404 {"error":"Not Found","statusCode":404}
/versions/<pkg>/last-month                -> 404
/versions/<pkg>/last-year                 -> 404
/versions/<pkg>/2026-12-01:2026-12-07     -> 404
/downloads/point/last-week/<pkg>          -> 200（含 start/end，但无版本拆分）
/downloads/range/2026-11-01:2026-12-07/<pkg> -> 200（日粒度，但无版本拆分）
```

**结论：「某版本的安装份额随时间衰减」这条曲线无法回溯重建。** 唯一的构造方式是从现在起每周存一个
横截面，再把横截面拼成面板数据。**漏一周 = 永久少一个数据点**，没有任何补救办法。D2（暴露窗口）、
D5（安装侧版本分布）、D7（守卫作用域）三个方向都建立在这条曲线上。

---

## 2. 怎么跑

```bash
cd /Users/wei/projects/git/fix-the-tool-break-the-model-implementation/001_data_crawling
python3 -I scripts/npm_version_snapshot.py
```

只用 Python 标准库，无需安装任何依赖，无需 token。全量一次 27 个 HTTP 请求（9 个包 × 3 个端点），
顺序执行，请求间 sleep 1.5 秒，耗时约 45 秒。

常用参数：

| 参数 | 作用 |
|---|---|
| `--date 2026-12-11` | 覆盖快照日期（用于补写/重跑某一天的目录） |
| `--sleep 2.0` | 调整请求间隔（默认 1.5 秒） |
| `--packages cline,@kilocode/cli` | 只抓子集（名字必须已在脚本的 `PACKAGES` 里） |
| `--slim-registry` | registry 文档只存 `name`/`dist-tags`/`time`（约为全量的 5%）。磁盘吃紧再用 —— 存全量原始体才是原始归档的意义 |
| `--out <dir>` | 换输出根目录 |

**幂等性**：同一个日期重跑会原地重写同一个目录，不产生带后缀的新目录、不追加重复行。所有 CSV
每次整体重写（先写 `.tmp` 再 `os.replace`），行序确定。已实测：连跑两次，`versions.csv` 字节一致，
重复键 0 行，无 `.tmp` 残留。

退出码：有任何采集失败时返回 1（便于定时任务告警），否则 0。

### 每周定时 —— 下面是命令，请自己决定是否安装（脚本不会替你装）

每周固定一天跑一次即可。注意上一周的窗口本身滞后约 2 天（见 §5），所以具体选哪天不重要，
**保持固定**才重要。

**launchd（macOS 推荐，比 cron 可靠，休眠错过会补跑）**

```bash
# 1) 写 plist（每周四 09:15 本地时间）
cat > ~/Library/LaunchAgents/local.npm-version-snapshot.plist <<'PLIST'
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0"><dict>
  <key>Label</key><string>local.npm-version-snapshot</string>
  <key>ProgramArguments</key><array>
    <string>/usr/bin/python3</string>
    <string>/Users/wei/projects/git/fix-the-tool-break-the-model-implementation/001_data_crawling/scripts/npm_version_snapshot.py</string>
  </array>
  <key>WorkingDirectory</key><string>/Users/wei/projects/git/fix-the-tool-break-the-model-implementation/001_data_crawling</string>
  <key>StartCalendarInterval</key><dict>
    <key>Weekday</key><integer>4</integer><key>Hour</key><integer>9</integer><key>Minute</key><integer>15</integer>
  </dict>
  <key>StandardOutPath</key><string>/tmp/npm_version_snapshot.log</string>
  <key>StandardErrorPath</key><string>/tmp/npm_version_snapshot.err</string>
</dict></plist>
PLIST

# 2) 装载 / 卸载 / 立刻试跑
launchctl bootstrap gui/$(id -u) ~/Library/LaunchAgents/local.npm-version-snapshot.plist
launchctl kickstart -p gui/$(id -u)/local.npm-version-snapshot
launchctl bootout gui/$(id -u)/local.npm-version-snapshot
```

**cron（如果你更习惯）** —— macOS 下 cron 需要给 `/usr/sbin/cron` 开 Full Disk Access，
且机器睡着就直接错过，不补跑：

```bash
( crontab -l 2>/dev/null; echo '15 9 * * 4 cd /Users/wei/projects/git/fix-the-tool-break-the-model-implementation/001_data_crawling && /usr/bin/python3 -I scripts/npm_version_snapshot.py >> /tmp/npm_version_snapshot.log 2>&1' ) | crontab -
```

跑完检查：`cat data/npm_snapshots/<日期>/errors.csv`（只有表头 = 全部成功）。

---

## 3. 数据格式

```
data/npm_snapshots/<YYYY-MM-DD>/
├── raw/
│   ├── registry/<pkg>.json.gz             registry 全量文档，响应体原样（gzip）
│   ├── downloads_versions/<pkg>.json.gz   versions/last-week 响应体原样
│   └── downloads_point/<pkg>.json.gz      downloads/point/last-week 响应体原样
├── versions.csv          扁平主表
├── dist_tags.csv         tag -> version（latest / beta / nightly / ...）
├── packages.csv          每包汇总 + 跨端点对账
├── suspect_pinned.csv    诊断：疑似被钉住的版本
├── errors.csv            失败记录
└── manifest.json         运行元数据 + 每个归档体的 sha256
```

文件名把 `@scope/name` 转成 `scope__name`（如 `anthropic-ai__claude-code`）。

**原始 JSON 原样存档**是刻意的：以后口径一定会变（要不要算 nightly、要不要算平台变体、份额分母取
哪个），汇总算错了可以重算，原始体丢了就没了。`manifest.json` 记录每个**解压后**响应体的 sha256
和字节数，可随时校验。已实测：27 个归档全部 gzip 可读、JSON 合法、sha256 与 manifest 一致。

### `versions.csv`（主表）

| 字段 | 含义 |
|---|---|
| `snapshot_date` | 本次快照日期（UTC），面板数据的时间轴 |
| `package` | npm 包名 |
| `version` | 版本字符串。**不保证是合法 semver**，见 §5 |
| `published_at` | 该版本在 registry `time` 里的发布时刻（ISO8601 UTC）。空 = registry 里没有这个版本 |
| `downloads_last_week` | 该版本在上一周的下载次数。registry 有、下载数据里没有的版本记 0（npm 省略零下载版本） |

一行 = 一个（快照日期, 包, 版本）。本次 23,787 行。

### `packages.csv`（汇总与对账）

`n_versions_registry`（registry 的版本数）、`n_versions_with_downloads`、`n_versions_csv_rows`、
`n_keys_downloads_only`（只在下载数据里出现的键数，**应当接近 0，否则就是 §5 的脏键**）、
`sum_version_downloads`（版本下载量之和）、`package_point_downloads` / `point_window_start` /
`point_window_end`（包级端点给出的总量与**权威的周窗口**）、`latest_version`、
`latest_published_at`、`registry_created`、`registry_modified`、`n_suspect_pinned`。

### `suspect_pinned.csv`（诊断，不是结论）

实现 §4 的剔除规则：单版本份额 > 5% **且** 版本龄 > 180 天的版本单列出来，带 `share_of_version_sum`
和 `age_days`。**这是待人工归因的候选名单，不是可直接引用的数字。**

---

## 4. 两个必须写进任何分析里的口径坑

### 坑 1：下载量是**流量**，不是**存量**

`downloads` 计的是 tarball 被请求的次数，不是装机数、不是活跃用户数、不是「有多少台机器上装着这个
版本」。污染源至少包括：CI 每次构建重新拉取、Docker 无缓存构建、`npx` 一次性执行、公共镜像站回源、
企业 proxy 预热。**同一台开发机一周可能贡献 0 次（有缓存）或 200 次（CI）。**

可做的：比较**同一包内部**版本之间的相对结构（哪些版本还在被拉、尾部有多长）。
不可做的：把 `downloads_last_week` 当成「还有多少用户停留在旧版本」的无偏估计。
D5 的措辞必须是「安装侧请求分布」，不是「装机版本分布」。

### 坑 2：`@anthropic-ai/claude-code` 的 `2.0.55` 独占约 10.1% 的周下载量

实测（2026-12-11 快照）：

```
2.0.55   发布 2025-11-26T22:54:58Z   版本龄 379 天   1,440,196 次   = 版本下载量之和的 10.14%
```

一个 379 天前的旧版本吃掉十分之一的周流量，几乎必定是**被钉住的镜像或 CI**（某个
`npm i @anthropic-ai/claude-code@2.0.55` 写死在教程/Dockerfile/CI 配置里），不是一万台机器上有真人
在用它。

> **不做归因不得使用任何百分比。** 在把任何 share/占比写进论文或图表之前，必须先对
> `suspect_pinned.csv` 里的每一行做人工归因（去搜这个精确版本号出现在哪些 Dockerfile、CI 模板、
> 教程、镜像里）。
>
> **建议剔除规则**：单版本份额 > 5% 且版本龄 > 180 天者**单列**（不是默默删掉），并给出
> **敏感性分析**（含/不含这些版本两套数字）。脚本已经按这条规则自动生成 `suspect_pinned.csv`。

**而且这不是孤例 —— 本次快照一次抓出 6 行，其中 4 个不同厂商的异常版本发布于同一周：**

| 包 | 版本 | 发布时间 | 份额 | 版本龄 |
|---|---|---|---|---|
| `@anthropic-ai/claude-code` | 2.0.55 | 2025-11-26 | 10.14% | 379 天 |
| `@google/gemini-cli` | 0.18.4 | 2025-11-26 | 20.94% | 379 天 |
| `@qwen-code/qwen-code` | 0.2.2 | 2025-11-19 | 18.53% | 387 天 |
| `cline` | 1.0.7 | 2025-11-27 | 6.45% | 379 天 |
| `cline` | 0.8.2 | **2015-03-09** | 10.21% | 4295 天 |
| `@cline/cli` | 0.0.13 | 2026-05-07 | 86.19% | 217 天 |

四个互不相干的厂商，异常版本集中在 2025-11-19 ~ 2025-11-27 这 9 天里。这指向一个**共同外部成因**
（很可能是那段时间某个被大量复制的安装指引 / 镜像基础层 / benchmark 套件把版本号写死了），
而不是四家各自的用户行为。**在确定这个共同成因之前，这四个版本的份额都不能当真。**
`@cline/cli` 的 86.19% 是另一类情况：该包周下载量总共只有 210 次，百分比在这种量级上没有意义。

---

## 5. 实测到的端点行为与限制

**`registry.npmjs.org/<pkg>`（全量文档）**
- `time`：`version -> ISO8601 发布时刻`，另有 `created` / `modified`。实测版本覆盖完整（`cline`
  403 个版本对应 403 条 `time`，无缺失）。
- `dist-tags`：`tag -> version`。远不止 latest/beta —— 本次共 292 条，其中 `@openai/codex`
  **219 个 tag**、`opencode-ai` **39 个**（大量 `snapshot-*`）。所以「latest 是哪个版本」要从
  `dist_tags.csv` 里按 `tag='latest'` 取，不能假设只有一两个 tag。
- **缩略文档（`Accept: application/vnd.npm.install-v1+json`）不含 `time`**，所以必须取全量文档。
- 体积不小：`opencode-ai` 25.1 MB、`@openai/codex` 22.5 MB（未压缩）。gzip 后一次快照约 **8.9 MB**
  （registry 7.0 MB + 下载数据 148 KB），按每周一次约 **460 MB/年**。嫌多可用 `--slim-registry`
  （`opencode-ai` 25 MB → 130 KB gzip），代价是丢掉原始归档的可重算性。

**`api.npmjs.org/versions/<pkg>/last-week`（唯一的版本拆分来源）**
- 响应只有两个顶层字段：`package`、`downloads`。**没有 `start` / `end`** —— 响应不自描述窗口，
  所以脚本额外抓 `downloads/point/last-week` 来钉住窗口（本次：`2026-12-03 .. 2026-12-09`）。
- `last-day` / `last-month` / `last-year` / 任意 `<from>:<to>` **全部 404**。
- **键不保证是合法 semver。** 实测在 `@anthropic-ai/claude-code` 和 `@qwen-code/qwen-code` 里各抓到
  一个被 URL 污染的键：
  ```
  1.0.59.tgz?spm=a2ty_o01.29997173.0.0.6eb95171ufF5jA&file=claude-code-1.0.59
  ```
  `spm=` 是阿里系的追踪参数 —— 这些键来自某个国内镜像站的请求路径。说明该端点的键是从**请求路径**
  派生的，不是从版本表派生的。**任何计算前都要先和 registry 的版本列表做 join**；
  `packages.csv` 的 `n_keys_downloads_only` 就是这类脏键的计数（本次 2 个，各 1 次下载）。
- 零下载的版本直接被省略（本次 `@openai/codex` 6,840 个版本里 73 个没出现）。

**`api.npmjs.org/downloads/point/last-week/<pkg>` 与 `downloads/range/<a>:<b>/<pkg>`**
- 有 `start` / `end`，无版本拆分。`range` 可回到 2015 年（包存在之前的日期返回 0），
  单次查询跨度超过约 18 个月会被**静默截断**（请求 `2024-01-01:2025-12-31`，返回
  `start=2024-06-30`）—— 必须核对返回的 `start`，不能假设等于你请求的。
- **日序列滞后约 2 天**：2026-12-11 查询时，`2026-12-10` 和 `2026-12-11` 都返回 0。
  做日级分析要丢掉末尾 2 天。

**跨端点不可对账（重要）**

`sum_version_downloads` 与 `package_point_downloads` 对同一个包、同一个「上一周」给出不同的数：

| 包 | 版本量之和 | 包级 point | 差异 |
|---|---|---|---|
| `@google/gemini-cli` | 783,918 | 603,998 | **+29.8%** |
| `@qwen-code/qwen-code` | 391,133 | 304,734 | **+28.3%** |
| `cline` | 75,310 | 64,766 | +16.3% |
| `@anthropic-ai/claude-code` | 14,205,804 | 12,646,490 | +12.3% |
| `@kilocode/cli` | 38,963 | 38,179 | +2.1% |
| `opencode-ai` | 3,391,013 | 3,360,693 | +0.9% |
| `@openai/codex` | 29,461,793 | 29,333,090 | +0.4% |
| `@opencode/cli` | 1,176,040 | 1,176,040 | 0.0% |
| `@cline/cli` | 210 | 210 | 0.0% |

差异**不是固定偏移**（0% 到 +30%），也**不是窗口错位**：拿 `downloads/range` 的日序列去滑窗求和，
没有任何一个 7 天窗口能对上 `14,205,804`（最接近的 `2026-11-29..2026-12-05` 还差 −1.67%，
官方口径的 `2026-12-03..2026-12-09` 差 −11.0%）。两个端点的计数/过滤规则不同。

> **操作规则：份额只能在同一个端点的响应内部计算**（分母用 `sum_version_downloads`，这也是
> 脚本的做法）。**绝不要**用版本量做分子、包级量做分母 —— 那会凭空造出最多 30% 的误差。

---

## 6. 包清单：核实了什么、否掉了什么

全部在 2026-12-11 对 `registry.npmjs.org` 实测，判据是 HTTP 200 **加上** repository/maintainers
与上游项目一致（光有 200 不算 —— 占名包也返回 200）。

### 采集中（9 个）

| 包 | agent | role | 版本数 | 周下载量 | 备注 |
|---|---|---|---|---|---|
| `@openai/codex` | Codex CLI | primary | 6,840 | 29,461,793 | 版本串含平台变体，如 `0.174.0-linux-x64` |
| `@anthropic-ai/claude-code` | Claude Code | primary | 579 | 14,205,804 | 见坑 2 |
| `opencode-ai` | opencode | **superseded** | 12,268 | 3,391,013 | 12,268 个版本（大量 `snapshot-*`）、39 个 dist-tag |
| `@opencode/cli` | opencode | primary | 1,792 | 1,176,040 | 当前包名 |
| `@google/gemini-cli` | Gemini CLI | primary | 839 | 783,918 | repo `google-gemini/gemini-cli` |
| `@qwen-code/qwen-code` | Qwen Code | primary | 766 | 391,133 | repo `QwenLM/qwen-code` |
| `cline` | Cline | primary | 403 | 75,310 | **名字复用，见下** |
| `@kilocode/cli` | Kilo Code | primary | 290 | 38,963 | repo `Kilo-Org/kilocode` |
| `@cline/cli` | Cline | secondary | 8 | 210 | 同组织（maintainers 与 `cline` 重合），repo `cline/sdk`，自述 `[EXPERIMENTAL]` |

**opencode 的双包确认（陷阱一）**：旧名 `opencode-ai` 停在 `1.19.6`（2026-11-17），当前包
`@opencode/cli` 已到 `2.5.1`（2026-12-09）—— 旧包落后一个 major。但旧包周下载量是当前包的
**2.88 倍**（3,391,013 / 1,176,040；包级端点 2.86 倍）。两个包同一个 maintainer（`thdxr`）。
**两个都要持续抓** —— 「用户迁移慢于发布者迁移」这件事本身就是 D5 的发现。

**`cline` 的名字复用陷阱（新发现，比预期的更脏）**：这个 npm 名**创建于 2013-09-04**，属于一个
与 AI agent 完全无关的老项目。`0.1.0`~`0.8.2`（2013–2015）**不是 Cline**，而其中 `0.8.2`
至今仍有 7,689 次/周下载（占该包 10.21%）。
**→ 必须按 `published_at` 过滤，不能按版本号大小过滤。** Cline CLI 真正的区间是 3.x（2026 年）。

### 已核实并否掉（4 个）

| 名字 | 判定 | 理由 |
|---|---|---|
| `gemini-cli`（无 scope） | 否 | HTTP 200 但**发布了 0 个版本**、无 repository —— 占名/保留名，不是 Gemini CLI |
| `kilocode`（无 scope） | 否 | 仅 3 个版本（最后 2025-10-01）、无 repository、maintainers 与 Kilo-Org 无关、周下载 261 次。真包是 `@kilocode/cli` |
| `claude-dev` | 否 | 仅 2 个版本（2025-04），发布者 `vijjapu` 是第三方。`claude-dev` 是 Cline 的 **VS Code 扩展 id**，不是 Cline 发布的 npm 包 |
| `kilo-code` | 否 | HTTP 404，不存在 |

否掉的名字和理由也写在脚本的 `REJECTED_NAMES` 里，并随每次快照写进 `manifest.json`，决策可审计。

### 不在 npm / 不在本脚本范围

- **`goose`（陷阱二）**：Goose 不在 npm 上（`goose-ai`、`@block/goose` 均 404）。
  **而且 homebrew 有个同名陷阱：brew formula `goose` 是数据库迁移工具，AI agent 是 cask
  `block-goose`。** 本脚本**只做 npm，brew 完全不在范围内** —— 如果以后要加 brew 侧的安装量，
  那是另一个采集器，且必须先踩清这个同名问题。
- **OpenHands**：`openhands-ai` 在 npm 上 404，项目发布在 PyPI，本脚本不覆盖。
- 另有 `@charmland/crush`（205 个版本，repo `charmbracelet/crush`）与 `@continuedev/cli`
  （332 个版本，repo `continuedev/continue`）确实存在于 npm 上，但不在本次任务给定的清单内，
  **未纳入采集**。要加的话改脚本的 `PACKAGES` 即可（请保持「200 + repo/maintainers 核实」的判据）。

---

## 7. 采集礼仪

- User-Agent：`npm-version-snapshot/1.0 (research data collection; public npm API; no auth)`
  —— 通用客户端名，**不含任何人的邮箱或联系方式**。
- 顺序执行，一次一个请求，请求间 sleep（默认 1.5 秒）。**没有并发。**
- 一次全量 27 个请求 —— 这不是爬取，量级上就是手点几下网页。
- 只读公开数据，不需要 token，不发任何写请求。
- 重试只针对 429 / 5xx / 传输错误，指数退避，最多 4 次。**404 不重试** —— 它是关于这个包的事实，
  不是瞬时故障，直接记进 `errors.csv`。
- 失败绝不静默跳过：`errors.csv` 记下 package / endpoint / 完整 URL / HTTP 码 / 错误信息 / 尝试次数，
  且进程退出码为 1。
