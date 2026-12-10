# 001 Data crawling (v2, re-crawled 2026-12-10)

All data the study uses, crawled again from GitHub with a fixed cut-off. Nothing here depends on `implementation/` (v1). The scripts are copied from v1 and adapted; each script's header says where it came from and what changed.

**Cut-off: 2026-12-09 23:59:59 UTC.** A patch is in the population only if it was merged at or before this time. Later events are removed where they can be dated (see "Cut-off handling").

## Steps

| Step | Script | Output | Crawled (UTC) |
|---|---|---|---|
| 1. All merged PRs of 12 repos, with the issue references in their title/body and GitHub's closing-issue links (GraphQL) | `scripts/01_crawl_pr_links.py` | `data/raw/pr_links/<repo>.jsonl` (+ `.cursor`) | 2026-12-10 07:44–07:57 |
| 2. Select the population (rule below, cut-off, 9 agents) | `scripts/02_build_population.py` | `data/population_prs.csv`, `data/summary_by_repo.csv` | – |
| 3. One unit per patch: PR details, linked issues with up to 8 comments | `scripts/03_fetch_units.py` | `data/units/<repo>__<pr>.json` | 2026-12-10 from 08:08 |
| 3b. The diff of every patch: irrelevant files dropped, every other file kept **in full** | `scripts/03b_fetch_full_diffs.py` | `data/diffs/<repo>__<pr>.json` | 2026-12-10 10:45–12:18 (paused for rate limits) |
| 4. Timelines of every patch and every issue it closes (cross-references, referencing commits, reopen/close events) | `scripts/04_fetch_timelines.py` | `data/raw/timelines/{prs,issues}.jsonl` | 2026-12-10 08:08–09:06 |
| 5. Bare clones of the 9 repos (all branches) | `scripts/05_clone_repos.sh` | `data/raw/repos/<owner>_<repo>.git` | 2026-12-10 07:45; rerun from 08:17 after a network error on codex |
| 6. Revert commits in the clones | `scripts/06_scan_git_reverts.py` | `data/git_reverts.jsonl` | – |

Shared settings (cut-off, repo list, agent names): `scripts/config.py`. Logs: `logs/`. `scripts/run_all.sh` chains steps 2–6.

## Population rule (unchanged from v1)
A merged PR is a **patch** in the population if:
1. its title or body has a fixing keyword (fix/fixes/fixed/resolve/resolves/resolved) followed by an issue reference (`#N`, `owner/repo#N` or an issue URL), **and**
2. GitHub records that issue as closed by the PR (`closingIssuesReferences`).

Only the 9 agents below. Aider, Roo Code and Continue are crawled for comparison but excluded, as in v1.

## Counts (merged at or before the cut-off)

| Repo | Agent | Merged PRs | With a fixing reference | **Patches (population)** | % | Distinct issues |
|---|---|---|---|---|---|---|
| QwenLM/qwen-code | Qwen Code | 9,234 | 2,114 | **1,986** | 21.5 | 2,075 |
| google-gemini/gemini-cli | Gemini CLI | 6,946 | 2,576 | **1,864** | 26.8 | 1,905 |
| OpenHands/OpenHands | OpenHands | 8,873 | 1,572 | **1,523** | 17.2 | 1,531 |
| anomalyco/opencode | opencode | 13,970 | 1,150 | **1,019** | 7.3 | 1,140 |
| aaif-goose/goose | Goose | 6,687 | 735 | **720** | 10.8 | 731 |
| Kilo-Org/kilocode | Kilo Code | 7,042 | 664 | **627** | 8.9 | 657 |
| openai/codex | Codex CLI | 15,092 | 291 | **286** | 1.9 | 298 |
| cline/cline | Cline | 5,194 | 130 | **119** | 2.3 | 141 |
| charmbracelet/crush | Crush | 1,769 | 121 | **116** | 6.6 | 122 |
| **Total (9 agents)** | | **74,807** | **9,353** | **8,260** | **11.0** | **8,600** |
| Aider-AI/aider | excluded | 288 | 38 | 35 | 12.2 | |
| RooCodeInc/Roo-Code | excluded | 4,326 | 286 | 276 | 6.4 | |
| continuedev/continue | excluded | 4,078 | 174 | 145 | 3.6 | |

112 PRs were merged between the cut-off and the crawl; they are excluded (`merged_after_cutoff` in `summary_by_repo.csv`).

**Completeness:** all 8,260 patches have a unit, a diff, a PR timeline, and every linked issue (8,803 references to 8,600 distinct issues) has its data and timeline. 0 PRs or issues missing.

**Diffs (step 3b), no size caps.** Irrelevant files are dropped with v1's filter (lock files, generated files, snapshots, minified/vendored code, binaries and images, paths containing "changelog"); every other file is kept in full, source files before test files. Each file records `files_in_diff`, `files_dropped`, `diff_chars_raw` (before the filter), `diff_chars` (after) and `method`.
- 8,260 / 8,260 diffs, 0 errors. 8,252 from `gh pr diff`; 8 too large for GitHub's diff API were rebuilt from the local clone (`git diff merge-base(base, head)..head`), so they are complete too.
- Size after the filter: 244 MB in total; median 6.5 KB, 90th percentile 42 KB, largest 57 MB. 2,760 diffs are longer than v1's old 12,000-character cap and 269 longer than 100 KB. 2,813 files were dropped by the filter.
- 13 diffs are empty: 9 PRs change only dropped files (images, `bun.lock`/`flake.lock`, `docs/changelogs/index.md`); for 4 PRs GitHub reports 0 changed files (OpenHands#18220, goose#7488, crush#3806, gemini-cli#26147).
- Truncation for LLM input is left to the step that uses the diffs.

**Revert commits:** 2,008 up to the cut-off (3 later ones skipped).

## Cut-off handling
| Data | Dated? | What is done |
|---|---|---|
| PRs in the population | merge time | only merged ≤ cut-off |
| Issue comments in units | yes (`created_at`) | comments after the cut-off dropped (none occurred in the 8 kept per issue) |
| Timeline events | yes (`createdAt`) | kept in the raw files; **the analysis must drop events after the cut-off** |
| Revert commits | committer date | only ≤ cut-off |
| PR/issue title, body, labels, state, closing links | no | as GitHub showed them at crawl time; edits after the cut-off cannot be detected |

For a 90-day follow-up window (RQ2), 2,040 patches were merged after 2026-09-10, so their window is cut short by the cut-off.

## Differences from v1 (`implementation/`, crawled 2026-11-26)
- Population 8,260 instead of 8,030: 8,028 patches are in both. All 232 new patches were merged after the v1 crawl. 2 v1 patches are gone because GitHub now returns 404 for them (OpenHands#14812; Kilo Code #12173 and its issue #12172).
- No pilot units are copied; the sample will be drawn again from this population.
- Issue comments in units carry `created_at`; units carry `pr_missing`.
- **Diffs are not capped** (v1: 4,000 characters per file, 12,000 per diff). Diffs too large for GitHub are rebuilt from the local clone instead of the REST files endpoint (which omits the patches of large files).
- Unit text keeps v1's caps: PR and issue bodies 3,000 characters; 8 issue comments (first 4 and last 4 of the first 40) of 600 characters; 60 files listed.
- v1's `fetch_comments.py` (comments of sources that mention a patch) is not here: it needs the RQ2 link detection first, so it belongs to the RQ2 step.

## Notes
- GitHub REST allows 5,000 requests per hour, and also throttles bursts (secondary limit). Step 3b waits for the reset when the hourly quota is used up, and 2 minutes on a burst limit.
- `data/raw/repos` is 6.7 GB (full bare clones). Step 6 only needs commit messages, so the clones could be replaced with `--filter=blob:none` clones to save space.
