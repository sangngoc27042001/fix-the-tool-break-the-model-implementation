# Numbers before coding

**PR A** is a fix PR. **PR B** is a candidate generalization PR: a later merged PR in the same repository that removes or rewrites lines that A added.

## 1. Cut-off and PR A
- **Cut-off:** a PR counts only if it was merged at or before **2026-12-09 23:59:59 UTC**. The data was crawled on 2026-12-10, and 112 PRs merged after the cut-off are excluded.
- **Scope:** 9 agents (Qwen Code, Gemini CLI, OpenHands, opencode, Goose, Kilo Code, Codex CLI, Crush, Cline).
- **Issue-closing PRs (PR A): 8,260.** A PR is in the pool when its title or body has a fixing keyword followed by an issue reference and GitHub records that issue as closed by the PR.

| Step | PRs |
|---|---|
| Merged PRs up to the cut-off | 74,807 |
| With a fixing keyword and an issue reference | 9,353 |
| **Also closing that issue on GitHub (PR A pool)** | **8,260** |

## 2. PR B and the filters
B can be any merged PR, inside or outside the 8,260, because a generalizing PR does not have to close an issue.

| Step (each keeps the previous ones) | Pairs A→B | Unique B | Unique A |
|---|---|---|---|
| B removes lines that an A added (rewrite of at least 1 line; test, doc and lock files ignored) | 21,642 | 10,655 | 5,009 |
| B title is not revert, docs, ci, build, test, style, release or bump | 21,022 | 10,268 | 4,930 |
| B changes at most 1,000 source or config lines | 14,412 | 8,593 | 4,047 |
| B merged 0 to 365 days after A | 14,097 | **8,512** | 4,036 |

Of the 8,512 B, 2,269 are inside the 8,260 and 6,243 are outside it. B rows are deduplicated: each B appears once with all its candidate A's (5,816 have one A, 2,696 have two or more, up to 35; the model sees the 4 strongest).

| Repository | B |
|---|---|
| Gemini CLI | 1,966 |
| Qwen Code | 1,588 |
| OpenHands | 1,571 |
| opencode | 978 |
| Codex CLI | 852 |
| Goose | 782 |
| Kilo Code | 528 |
| Cline | 146 |
| Crush | 101 |

## 3. What needs coding
**8,512 PR B.** For each one the model decides whether B is a generalization of one of its A's and, for those that are, codes the characteristics (scope evolution, trigger location, trigger basis).

Coverage limits: B's outside the 8,260 are found through first-parent history of the default branch, and the match of a PR to its commit is incomplete for kilocode (68%), opencode (66%) and crush (71%). Pairs whose rewritten lines were moved or renamed are not found, because matching is exact on line text.

Source: `06_count_funnel.py` (writes `data/funnel_counts.json`) and `../001_data_crawling/README.md`.
