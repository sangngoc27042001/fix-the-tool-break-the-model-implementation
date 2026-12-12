# Pilot evidence report for Paper 1

2026-12-12. **This file holds every aggregate number that does not appear in the body of Paper 1.** The body of Paper 1 (`../05-proposal/PAPER1-guards-and-remediation-zh.md` / `-en.md`) keeps concrete instances only, as motivation; every proportion, count, share, ratio, interval and denominator lives here.

**Why they are kept apart.** These numbers come from one round of evidence collection on a convenience sample, by a single coder, with no coding manual, and with the blank cells never checked by hand. They can carry two things: **this really happened** (motivation), and **this quantity can be obtained, at roughly this cost** (feasibility). They cannot carry a third thing: they are not results, not findings, and not the answer to any research question. Putting them into a claim position in the body would make a proposal read like an experiment log.

**How to put one back.** If a reviewer asks for one of them, the form it takes in the body is an instance of pilot evidence, carrying one sentence about the sampling frame, or the quantity the full study will measure again, rather than a conclusion.

---

## 0. Sampling frame and instrument state (shared by every number below)

**Sampling frame**: coding-agent repositories that are public, active, and that rewrite the user's workspace directly under default settings. Twelve of them, chosen by us for prominence and availability: **a convenience sample, and not a population of any kind.**
**Instrument state**: a single coder; no coding manual written in advance; blank cells never promoted by hand to "confirmed absence"; the instrument is wrong for two hazard families; the search terms on the user-report side were designed by us and their recall is unknown.

First-hand evidence baseline (read-only shallow clones, 2026-12-11 and 12-12): goose `bcf2177` (`aaif-goose/goose`), opencode `a5a7be1a` (`anomalyco/opencode`), cline `271201e`, kilocode `b6b344e`, qwen-code `62806bde`, codex `252cb62`, gemini-cli `3b93d2a`, OpenHands `b3627e0`, crush `e833ada`, aider `5dc9490`, Roo-Code `b867ec9`, continue `5522c6f`. External-validity layer: litellm `9e64f5d6`, ollama `41f5fe1`, Portkey gateway `669825c`, langchain `8026ff0`; browser-use `8e6a1c1`, skyvern `9ff014e`, stagehand `51350c7`, open-interpreter `95fba11` (identity in doubt; excluded).
No harness was run, nothing was built, no snapshot was triggered, no recovery was executed, no browser was driven, no vulnerability was reproduced, no PoC was constructed, and no maintainer was contacted.
The HEADs of three repositories, aider (2026-05-22), Roo-Code (2026-05-15) and continue (2026-07-20), are more than six months older than the other nine, so their blank cells are especially unsafe to read as confirmed absence.

## 1. First column: checks before execution

**Size of the coverage set for hazard family A** (a git configuration shipped inside the repository can make git execute a program the repository names), taken from non-test code: goose 2 (the same list copied three times), opencode 2, cline 0, kilocode ≈8, qwen-code ≈16, codex 6, gemini-cli 7, crush with the opposite polarity (3 keys forced through environment variables, plus an allow list of 14 sections / 41 named keys); for OpenHands / aider / Roo-Code / continue, **this search found nothing and the recall is unknown**. The full family was enumerated this round at 20 lines.

**Pairwise set differences**: gemini-cli ∖ codex = {`credential.helper`, `core.sshCommand`, `core.pager`, `core.editor`, `sequence.editor`} = **5**; codex ∖ gemini-cli = {`safe.bareRepository`, `diff.external`, `diff.*.textconv`, `filter.*.clean/process`} = **4**; goose ∖ opencode = {`safe.bareRepository`}; opencode ∖ goose = {`diff.external`}.

**Correction (2026-12-12)**: this report earlier summarized this set of values as "set sizes run from 0 to 37, and no two of them are equal". **Neither half holds.** The seven repositories where we read a value are cline 0, goose 2, opencode 2, codex 6, gemini-cli 7, kilocode ≈8, qwen-code ≈16, so **the range is 0 to ≈16, and goose and opencode are equal, both at 2**. The `37` comes from **a different counting base**: the 37 regexes in qwen-code's `extension-git-client.ts`, and the 37 entries in one version of goose's `THREAT_PATTERNS`. Both are per-file entry counts rather than the size of this family's coverage set, so **putting them into one range merges two counting bases**.

**The correct summary**: across the seven repositories where we read a value, the coverage set for this family runs from **0 to ≈16, with one pair equal**.

**The qualification that travels with that statement**: it can be stated only about the repositories where we actually read a value. Four repositories are empty across every configuration key in this family; cline has two occurrences and both appear in tests only; crush has the opposite polarity and cannot be compared with the rest on one scale. **Treating a blank cell as a zero reverses the conclusion.** There is already a counter-example: the non-test code of gemini-cli contains no metadata address literal at all, not because it performs no check, but because its decision covers the whole address range (`packages/core/src/utils/fetch.ts:425-450`, verbatim *"Multi-IP resolution: rejects if ANY resolved address is private or reserved"* and *"Fails closed on resolution errors or timeouts"*), and that address appears only in its tests, as a representative of the range.

**Distribution of how the coverage definition is written**: the sampling frame is hazard family A (13 definitions) plus B (8), **21 in all**. Enumerated literals **11** / general rule **4** / mixed **3** / delegated to an outside authority **3**. 11/21 ≈ 52%; in each of the two families at least one harness holds the line with a general rule, so "enumeration is the only option" is false.

**Five mutually different coverage definitions inside qwen-code**: `gitCommandPolicy.ts:12-20`, 3 entries; `gitUtils.ts:41-57`, 2 entries; `extension-git-client.ts:55-93`, 37 regexes across 21 categories; `.github/scripts/resanitize-git-config.sh:40` (local scope, `grep -ivE`, allowing 24 alternatives) and `:52` (global scope, `grep -iE`, rejecting 31 alternatives), two opposite polarities inside one file.

**Size of goose's security directory, and zero references to the schema**: `crates/goose/src/security/` = 7 files / **3,290 lines** (`adversary_inspector` 721, `classification_client` 251, `egress_inspector` 555, `mod` 236, `patterns` 588, `scanner` 792, `security_inspector` 147); `grep -riE "input_schema|inputSchema|schema"` returns **0 hits** in that directory. The egress check identifies things by name: `egress_inspector.rs:275-291` has 5 tool names + 3 suffixes, then 4 tool names + 3 suffixes; `:296-301` has the parameter keys `["url","uri","endpoint"]` and `["command","cmd","script","input"]`.
⚠️ **This can stand only as a finding on this corpus, and it must not be accompanied by "therefore nobody has measured it"**: the call-site contract paper has 917 typed outputs, and structural validation of model replies is one of the mechanisms it implements.

**Partial measurement of hazard families C and D**: credential-file reads (8 enumerable entries), coverage counts qwen-code 8, continue 3, cline 3, kilocode 3, codex 2, gemini-cli 2, opencode 1, goose 1, crush 1, OpenHands 1; not found for aider / Roo-Code. Package-manager install-time execution (whether `--ignore-scripts` is passed): 6 hits out of 12.
**The instrument is wrong for hazard families E and F**: for shell metacharacters and for symlinks and path traversal, a text search returns hundreds to thousands of hits per repository across all twelve, and it cannot separate "a check is using this" from "ordinary code is using this". **Recorded as not measured, not as a negative.**

## 2. Second column: what the snapshot stored

**Distribution of undo levels**: **7 can restore file contents** (qwen-code, gemini-cli, cline, kilocode, opencode, roo-code, aider), **1 can only roll the session back** (codex), and **4 were not found this time** (goose, crush, continue, OpenHands; search terms backup / snapshot / restore / revert / undo / checkpoint / file_history). The OpenHands row is a lower bound, since the clone contains only its TypeScript application.

**Capture trigger**: among the 7 that can restore files, **the shipped snapshot timing is driven by a list of tool names in 7/7 cases and by "a write happened" in 0/7.** Concretely: the second `switch (block.name)` in roo-code's `presentAssistantMessage.ts` carries 23 case labels, exactly 9 of which call `checkpointSaveAndMark`, while `execute_command` is listed in the same switch and is not one of them; gemini-cli has `EDIT_TOOL_NAMES = new Set([EDIT_TOOL_NAME, WRITE_FILE_TOOL_NAME])` (two elements) and `checkpointing ?? false`, off by default; qwen-code's `trackEdit` has 8 non-test call sites, and on the shell side only `waitForSedOperation` at `shell.ts:3198`, which covers nothing but a parsed `sed -i`.

**Capture scope and capture timing have to be recorded separately**: 3 whole-tree shadow git repositories (gemini-cli, roo-code, cline), 1 whole-tree but constrained by a list (opencode), 1 per-file (qwen-code), 1 self-commit (aider), 1 whole-tree (kilocode). Scope is structural, in that a change written to disk earlier through the shell gets swept into a later snapshot triggered by some edit tool, **while the timing is still a list**.

**Excluded file classes**: kilocode's documentation, verbatim *"Snapshots respect your `.gitignore` rules. Files ignored by Git (such as `node_modules/`, `dist/`, or `.env`) are excluded from snapshots."*; cline `checkpoint-hooks.ts:243`, verbatim *"Builds a commit whose tree contains only the current untracked (but not git-ignored) files"*; roo-code's `src/services/checkpoints/excludes.ts` is a list of some 30 literal directory names.
⚠️ **The statement "the file class excluded from undo is exactly the file class another security measurement rated critical" is a conjunction of two independent documents, not something observed within a single run.**

**Verbatim evidence of a structural narrowing**: opencode `packages/core/src/file-mutation.ts:190` (the block opens with *"Deferred until the corresponding integrations exist."*) reads verbatim `// TODO: Add snapshots / undo after snapshot design exists.`, and the same block also holds `// TODO: Design multi-file transactions / rollback if patch needs atomic edits.` and `// TODO: Define crash recovery and idempotency for side effects between Tool.Called and durable settlement.`; kilocode `file-mutation.ts:282` has the same shape. `FileMutation.Service` exposes `inspect`/`create`/`write`/`writeTextPreservingBom`/`writeIfUnchanged`/`remove`. **But searching opencode's `tool/plugin/shell.ts`, `shell/` and `session/shell.ts` for `FileMutation` and for `Snapshot` returns zero hits in every case**: the shell does not pass through this door.

**Turning one security mechanism on turns undo off**: qwen-code `getFileCheckpointingEnabled() { return !this.shellExecutionSandbox && this.fileCheckpointingEnabled }`, and `enableFileCheckpointing()` throws outright under the sandbox. 🔒 **Internal record only. The body describes the structural property in the abstract and never writes it up as an attack narrative for an outside audience.**

## 3. Third column: the safety of the recovery action itself

**Distribution**: for protection of the work done after the snapshot, **2/7 have it on every path** (cline, aider), **1/7 has it on one path only** (qwen-code), and **4/7 were not found**; **archiving before the restore, 3/7** (cline, opencode, kilocode); **the restore itself is undoable in 4/7** (two of which stay valid for one message only), absent in 2/7, partial in 1/7.

**Four families of call sites in qwen-code**: `FileHistoryService.rewind` has **5 non-test call sites across 4 families**. `serve/managed-runtime-file-history.ts` and `serve/managed-runtime-tool-executor.ts` form one family, where any mismatch under `!isDeepStrictEqual(...)` sets `conflict = true` and returns a refusal straight away; `ui/utils/session-rewind.ts` (`/rewind`), `ui/commands/restoreCommand.ts` (`/restore`) and `acp-integration/acpAgent.ts` (ACP) are three families with no protection. Inside the primitive, `if (await checkOriginFileChanged(...)) { restoreBackup(...) }`, so **"it changed" is the trigger for overwriting.**
⚠️ **Deciding by keyword reverses the conclusion**: that file has 10 hits for `conflict` and not one of them is a later-writer check on file contents; all of them concern sessions and message groups (`goal_conflict`, `session_writer_conflict`, `case_conflict`, `session_id_conflict`, `message_groups_conflict`); `fingerprint` has zero hits. **The verdict has to come from reading the call sites.**

**The four-step combination in cline (the source-code side of the §3 motivation)**: `sdk/packages/core/src/session/checkpoint-restore.ts`. `beginWorktreeRestoreTransaction` uses `["stash","push","--include-untracked", ...]` (**not `--all`**), moves the product to `refs/cline/restore-transactions/<uuid>` and immediately runs `stash drop stash@{0}`; `applyCheckpointToWorktree` runs in the order `update-ref HEAD <base> <cur>` → `reset --hard` → `if (capturedUntracked) clean -fd` → `stash apply`. The docstring reads verbatim *"Captures the current worktree before a destructive checkpoint restore. `git stash create` omits untracked files, but checkpoint restoration runs `git clean -fd`."*; the conditional-cleanup comment reads verbatim *"...deleting them would be unrecoverable data loss."* and *"`git clean -fd` leaves .gitignored paths (build output, node_modules, .env) alone"*; the protection comment reads verbatim *"`git reset --hard` moves the current branch pointer. If HEAD is no longer the commit this checkpoint was created on ... Refuse instead of destroying history"*; the CAS comment reads verbatim *"`git update-ref <ref> <new> <old>` is git's native compare-and-swap ... closing the race between the guard check and the reset."*
**Report side (two independent reports, both open, bodies read)**: `cline/cline#14367` (2026-09-21) and `cline/cline#15023` (2026-10-12).

**The symmetric opposite in gemini-cli**: `git restore --source <hash> .` → `repo.clean('f', ['-d'])`, with a comment that reads verbatim *"Removes any untracked files that were introduced post snapshot."*; meanwhile `status()` and `isClean()` are used in the same file **only so that `createFileSnapshot` can skip an empty commit**. roo-code: `git.clean("f", ["-d","-f"])` → `git.reset(["--hard", commitHash])`, and `isDirty|status()|uncommitted` has zero hits across `src/services/checkpoints/*.ts` and `src/core/checkpoints/*.ts`.

**Three refusals in aider**: `aider/commands.py:553` `raw_cmd_undo`. `repo.is_dirty(path=fname)` → *"The file {fname} has uncommitted changes. Please stash them before undoing."*; `last_commit_hash not in self.coder.aider_commit_hashes` → *"The last commit was not made by aider in this chat session."*; `local_head == remote_head` → *"already been pushed to the origin. Undoing is not possible."* It lines up against the three preconditions 2611.22075 writes down for recoverability (verbatim *"R1 needs recorded state + authority to restore + no outside observation. Capture must be confirmed"*), and it is the weakest of them all at capture.

**Three causes for the two layers stopping at different points**: deliberate exposure (qwen-code `option === 'code' | 'both'`; cline's two independent booleans `restoreMessages` and `restoreWorkspace`; kilocode's documentation with a banner warning); structural necessity (codex rolls back the session only); and a **failure gap** (gemini-cli's `performRestore` first does `yield { type: 'load_history' }` and only then enters the `if (toolCallData.commitHash)` branch, so when `!gitService` it reports an error and `return`s with the history already loaded; roo-code's `checkpointRestore` runs `restoreCheckpoint(commitHash)` first **in both `mode: "preview" | "restore"` modes**, so **"preview" is not a dry run**; and the catch branch of that same function sets `task.enableCheckpoints = false`, so a failed restore switches off capture for the remainder of that task).

## 4. Whether anything is fixed after the fact: 273 / 14 / 0

| Repository | Migration mechanism | Migrations | Of those, pure data repairs (zero DDL) |
|---|---|---|---|
| codex | 6 sets of embedded numbered SQL | **83** (64+2+11+2+2+2) | **1** |
| opencode | declarative TS migrations + a `migration` ledger table | **77** (plus 6 in desktop storage, not counted) | **7** |
| kilocode | as above (fork of opencode) | **44** | **4** |
| goose | hand-written `apply_migration(version)` + a `schema_version` table | **18** (plus 2 for config YAML) | **1** |
| crush | `pressly/goose/v3` + `go:embed` | **17** | **0** |
| cline | 13 column additions + 8 one-off startup functions + a `__vscodeMigrationVersion` gate | **13 (+8)** | 0, not found |
| continue | hand-written marker-file ledger | **6** | **1** |
| roo-code | 5 boolean `*Migrated` flags + file renames and format migrations | **5 (+about 4)** | 0, not found |
| qwen-code | versioned settings migration chain + scheduler (including 1 downgrade) | **4** | 0 |
| gemini-cli | no versioned framework found; 2 settings rewriters + 1 storage-path move + 1 hooks import | **about 4 (ad hoc)** | 0, not found |
| OpenHands | 2 one-off React migration hooks | **2** | 0, not found |
| aider | no migrations: the cache directory name carries a version number and the old one is discarded; plus 1 detect-`rmtree`-rebuild repair path | **0 / 1 repair path** | (that path is itself a pure data repair) |
| **Total** | **8/12 have a versioned runner or ledger; 3/12 have only one-off functions; 1/12 discards and rebuilds** | **273** | **14** |

**Measurement definition**: a "pure data repair" is a migration file with zero hits for `CREATE/ALTER/DROP TABLE|INDEX|VIEW|TRIGGER|RENAME`, whose contents are nothing but DML or filesystem operations.
**Classification boundary**: classifying cline under "has a version gate" turns 8/12 into **9/12**, so that one choice moves the 8. **The OpenHands row is a lower bound.**
**Checking the "0"**: searching every migration body for `node:fs`/`fs/promises`/`unlink`/`writeFile`/`rename(` returns **only 4 hits, all of them pointing at the harness's own data directory**; on the SQL side, searching `worktree|workspace|cwd|project_root|source_file` gives 4 hits in codex, all of which only store the **path string** of the user's working directory as a column or index in one of its own tables.

**Three cases of rewriting an own-format file inside the user's home directory**: qwen-code's `ALL_MIGRATIONS` together with `v5ToV4Migration` (a downgrade); goose `config/base.rs:520`, which rewrites the user's YAML in place at read time and immediately calls `save_values`; and roo-code `ProviderSettingsManager.ts:31-40`, which stores 5 boolean flags into the user's provider configuration file (the comment at `migrateSettings.ts:20` reads verbatim *"First, migrate commands from old defaults (security fix)"*).

## 5. Whether the fixing PRs contain remediation code: 19 / 1 / 0, denominators 75 → 20

**Instrument statement**: every verdict was reached by fetching the diff with `gh pr diff` and reading it hunk by hunk. **No** verdict was reached from a commit message, a PR title, a changeset or an issue label.
**Two denominators**: **D1 = 75** (the issue body confirms the symptom that persistent state was destroyed) and **D2 = 20** (of those, the ones where a merged fixing PR could be located and its diff read).
**(a) user-side remediation 1 / (b) migration of the harness's own state 0 / (c) cause-only fix 19 / (d) no merged fix found 55** (over D1).
**The 95% CI for 1/20 is roughly 0.1%–25% and must not be reported as a point estimate. It is also an interval on a pilot sample, not an estimate for a population.**
**The only (a)**: qwen-code issue #4448 → PR #4560 (merged 2026-05-31, 11 files, +809/−85). `~/.qwen/settings.json` had been silently renamed to `.corrupted.<ts>`, and the user wrote verbatim *"they have lost all their settings"*. The fix adds `SettingsCorruptedDialog`, and `onExit` **copies the set-aside side file back** and unlinks it. **What it repairs is a configuration file in the harness's own format**, so the count "user workspace contents = 0" is unaffected.
**By repository (D1 / D2 → a,b,c | d)**: qwen-code 8/3 → 1,0,2 | 5 · goose 5/2 → 0,0,2 | 3 · cline 8/4 → 0,0,4 | 4 · opencode 8/2 → 0,0,2 | 6 · kilocode 5/2 → 0,0,2 | 3 · OpenHands 9/4 → 0,0,4 | 5 · gemini-cli 8/2 → 0,0,2 | 6 · crush 4/1 → 0,0,1 | 3 · **codex 9/0 · roo-code 7/0 · aider 2/0 · continue 2/0**. The last four produced 0 merged fixing PRs on confirmed symptoms, which **must not be read as "all of them fix the cause only"**.

**Reverse instrument (must be reported alongside 19/1/0)**: searching merged code for routines shaped like remediation and then tracing back to the PR shows that remediation code **does exist**, but it does not hang off a data-loss report. gemini-cli #21541 (*"TOML parse error — back up corrupted file and recover"*, whose owning issue is a "write failed" report); gemini-cli #29558 (quarantines `state.json` to `.corrupt` and recovers automatically from `.bak`, with no owning data-loss issue); and `quarantineCorruptFile()` in qwen-code's `corruptFile.ts`, which arrived with a feature PR.
→ **Correct phrasing: remediation is written prospectively, or for write-failure bugs, not at the moment a user reports that state was destroyed.**

**Remediation PRs that were rejected**: opencode #32093 (8 files, +2068/−3, not merged); cline #13551 (not merged; the merged fix for its issue, #13626, instead **refuses** the restore); roo-code #6210 and #6297 (neither merged); gemini-cli #13486 (not merged; issue #13331 closed as not_planned). **The most severe class**: codex #11006 / #12519 / #13511 (*"Codex wiped the whole drive by accident"* and similar), all three closed / not_planned.
**Search surface**: 30 search terms × 12 repositories = 360 cells, all of them run, **22,188 hits in total**. Only the first 19 terms were triaged title by title. **Gap in the term list**: it carries none of the bare words `/undo`, `checkpoint`, `snapshot`, `restore`, `revert`, and tracing back shows those are exactly the most productive sources of symptoms, so **adding them is likely to increase D1 substantially**. The term list is English and contains no CJK. **A trap that silently zeroes a count**: `block/goose` → `aaif-goose/goose` and `sst/opencode` → `anomalyco/opencode`, where the GitHub search endpoint returns 422 for the old name instead of redirecting.

## 6. RQ4: the commit-by-commit history of twelve checklists

Contents were fetched and counted commit by commit through the GitHub API `commits?path=`, across **seven repositories and twelve lists**.

| Repository | Checklist | Commits | Sequence of entry counts | Direction |
|---|---|---|---|---|
| goose | `security/patterns.rs` `THREAT_PATTERNS` | 9 | 42,42,42,**37**,37,**36**,36,36,36 | net contraction |
| gemini-cli | `utils/gitUtils.ts` | 10 | 0×4,**8**,8,**7**,7,7,7 | contraction (what was removed was an ineffective entry) |
| goose | `security/egress_inspector.rs` | 3 | 106,141,144 | growth |
| gemini-cli | the address decision in `utils/fetch.ts` | 18 | 1×8,7,5,7×6,18×3 | growth (1→18) |
| qwen-code | `extension-git-client.ts` | 4 | 23,23,23,**37** | growth |
| qwen-code | `shellReadOnlyChecker.ts` | 7 | 81,84,84,84,85,84,98 | growth |
| opencode | `shell/permissions.ts` | 5 | 6,12,12,11,16 | growth |
| codex | `git-utils/src/lib.rs` | 23 | 0×10,1×13 | flat |
| opencode | `BLOCKED_MANAGEMENT_PORTS` | 2 | 13,13 | flat |
| opencode | `METADATA_HOSTS` | 2 | 8,8 | flat |
| cline | `command-guard.ts` `BLOCKED_COMMANDS` | 1 | 47 | introduced once |
| crush | `gitconfig.go` `inertGitKeys` | 1 | 55 (including section names) | introduced once |

**Totals: net contraction 2 / net growth 6 / flat or introduced once 4.** All three directions occur at once.
**The only thing this set of numbers does is cancel a hypothesis.** The previous round recorded that the way these checks are written retreats toward hand-written entries over time, on the strength of one goose list falling from 42 to 36. Measured again across twelve lists, that direction does not hold. Of the two contractions, only one was for usability (goose `a0fa5f5791`, 2026-04-30, a single −6 +1 in which six of the eight removed entries were general decisions, and whose commit title contains the words *"to reduce false positives"*), and the other, from 8 to 7, was a correction (gemini-cli `562f0361f`, title verbatim *"fix(core): remove invalid diff.external override (#29467)"*, where the removed entry had never had any effect). **So "a general decision swapped for a hand-written entry for the sake of usability" is one list out of twelve.**
⚠️ **The individual changes have not yet been coded by action type (entry added / changed into a general decision / changed into delegation / coverage narrowed).**

**Counting-base comparison (0 / 65)**: of all **65 commits** to the nine check files in this corpus, not one enters the counting unit of the "correctness indexed on provider identity" direction, which is a provider-identity literal, and the two instruments read opposite directions off the same file. **The two directions share no counting base.**

## 7. Two external-validity layers (independent denominators, not merged into the main corpus)

**LLM gateways and proxies**: four were cloned, and **source reading was completed for litellm alone**. The file header of litellm's `url_utils.py` (552 lines) reads verbatim *"validate_url() resolves DNS once, validates all IPs, and rewrites the [URL to the resolved IP]"*; `user_url_allowed_hosts`, `provider_url_destination_allowed_hosts` and `mcp_allowed_hosts` **ship empty, as `[]`/`None`**; `banned_keywords.py` and `blocked_user_list.py` ship with nothing in them.
⚠️ **These must not be conflated**: a single file, `litellm/utils.py`, carries 71 distinct `custom_llm_provider == "…"` comparisons and 151 `LlmProviders.X` references. **That is compatibility dispatch, not a check before execution**, and it must not be counted into any proportion.

**Browser and computer-use agents**: four were cloned, **reading was completed for two** (browser-use, skyvern), and one was excluded with its identity in doubt → **denominator 3**. browser-use's `domains.py` (475 lines) normalizes per WHATWG/UTS46, and the only vendor-hard-coded entries are 4 in `ALWAYS_ALLOWED` plus 2 each in `NO_HOST_ALLOWED` and `WEB`, while `allowed_domains`/`prohibited_domains` are filled in by whoever uses it. Its file header reads verbatim *"A guard for an aligned model, not a sandbox: subresources (fetch, images, iframes) are not filtered, and the REPL's own Python networking is not the browser."* skyvern `config.py:448` has `BLOCKED_HOSTS: list[str] = ["localhost"]`, exactly 1 entry as shipped.
**The shipped literal lists of the three countable repositories hold 0 / 8 / 1 entries.** The main decision in all three is a general rule, and two of them pin the target after resolution. **Three repositories are not evidence of a distribution**; they rule out two objections and nothing more, namely that any software handing tools to a model looks like this, and that this is a property of the shell family in particular.
browser-use also preserves **its own** corrupted state in one place: `auth.py:292` `set_aside_corrupt_store()`, with an incrementing-suffix loop and a comment reading verbatim *"an earlier corrupt store may hold the only copy of a key: keep it"*.
**stagehand**: `LLMToolAnnotationsSchema` at `packages/protocol/schemas.ts:262` contains `destructiveHint`, and **that is the only declaration in the whole repository; no place was found that reads it and blocks on it**.

## 8. Approaches withdrawn and approaches not adopted (kept here so nobody retries them)

1. **Instrument withdrawn**: we once used `grep` over the commit messages of revert commits to look for "migration / cleanup / corruption", and spot-checking roughly 150 hits found **every one of them a false positive**. The outcome variable is the **diff** content of the fixing PR, and a commit message does not produce that variable, so both the instrument and the object were wrong. Recorded as "not measured", not as a negative.
2. **Record withdrawn**: "the way these checks are written retreats toward hand-written entries over time" (see §6).
3. **Not adopted**: using 5 bare recovery words × 12 repositories as a counting base (highest single cell 7,840). It can serve only as a statement that the search surface was covered.
4. **Form of the gap argument**: every zero word-count hit against the outside literature is demoted to supporting evidence, and nowhere in the body may it be cited to support a gap. A zero word count shows only that a paper does not discuss the problem using that word, not that the problem has gone unanswered.
5. **One search-recall shortfall, recorded honestly**: three papers, 2609.20804 / 2608.08239 / 2611.39113, originally had 0 hits across every draft in this project and were added only after an outside prompt. **The failure type is a search-recall shortfall**, which is a different error from a zero-hit argument. Of those, **2611.39113 does not count as a missed retrieval**: it had been on the blocking-item list for a long time, marked "body text still unread", so **its failure type is an uncleared backlog**.
6. **Left for the next round**: Rombaut 2026's harness design-space survey and Cao et al. 2026's cross-harness evaluation. We have to check whether that survey lists the guard layer in its design space.

## 9. Still to be obtained

- Writing the enumeration rule for the whole of hazard family A into a checkable manual; checking every blank cell across the twelve repositories by hand.
- Exhaustive coding and two-annotator labelling of the third-column call sites; reading the bodies of the remaining 16 candidates on the user-report side; the fixing diffs of the 9 completed items out of 23.
- Verifying the main development branches of aider / Roo-Code / continue; the VS Code-side restore paths of cline / kilocode; whether goose / crush / continue / OpenHands have file-level recovery somewhere else; whether codex has another worktree recovery path at the `refs/` layer.
- The appendix A event table of 2611.40089 (E001–E030); whether stagehand's `destructiveHint` is read anywhere else.
- Adding search terms to close the gap in the term list, then recomputing D1 and D2.
- Cloned but not examined: ollama, Portkey gateway, langchain, stagehand, open-interpreter. Not obtained at all: Sourcegraph amp, Factory droid, Zed's agent, GitHub Copilot CLI, plandex, and the Python-side agent frameworks.

**Everything above is a to-do item, not a boundary.** Under this project's hard rule, neither the amount of data nor the work left unfinished can be used to rule out a direction.
