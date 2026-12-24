# Real-world examples: action, condition and generalization (draft)

Data: [`examples.csv`](examples.csv), 59 rows. 20 are marked `featured = yes`.
Status: **draft**. Cards were written by Haiku agents from PR text and diffs. For the 20 featured rows I checked the key code lines by hand against the diffs. Outcomes (later failure, revert) are **not** checked yet.

## 1. How the examples were found

1. Started from the 8,260 population PRs (all 9 agents).
2. Computed cheap features from the stored diffs, units and revert list: lines moved between files, `if`/literal-list lines removed and added, wording cues ("consolidate", "follow-up", "widen"), references to earlier population PRs, later revert.
3. Two candidate pools:
   - **Pairs (15):** a PR that references an earlier population PR and touches some of the same files.
   - **Singles (44):** a PR whose diff looks like a move or lift (fix/refactor/perf titles; docs, CI and feat excluded), at most 2 per repository and area.
4. One Haiku agent per 5 candidates filled one card each (fields in `examples.csv`). The brief for each agent was the PR, its issue, and the diff.

The screen is a heuristic, so it says nothing about how common generalizations are. It covers 8 of the 9 repositories (Crush produced no candidate). Only 15 pairs came out of the reference screen, so most examples are single PRs where the original repair is **not shown**.

## 2. What the 59 cards show (Haiku's coding, not yet checked)

| Question | Count |
|---|---|
| Generalization (lift, merge, rewrite) | 30 yes, 13 unclear, 16 no |
| Fits the action + condition story | 7 yes, 36 partly, 16 no |
| Repair has **no** condition | 11 |
| Condition kind: literal list / other / platform-runtime / config flag | 9 / 15 / 7 / 6 |
| Condition kind: provider-host / permission-mode / **message-stream-shape** | 4 / 2 / **3** |

## 3. Featured examples (20)

Condition kinds are the 1.5 list in `what-I-understand.md`, plus those the cards needed.

### Generalizations where the condition moves, changes or is replaced

| ID | Repo / PR | Action | Condition before → after |
|---|---|---|---|
| C19 | qwen-code #10315 | Moves the queued follow-up flush to an always-mounted component | `!isTerminalStatus(status)` → listed statuses `COMPLETED \|\| CANCELLED \|\| FAILED` (**replaced by literal values**) |
| C25 | qwen-code #13466 | Four stop-reason sentences into one shared file | `Object.hasOwn(AgentTerminateMode, reason)` decides raw token vs message (**rewritten as general check**) |
| C47 | cline #7920 | One streaming path replaces a per-model switch | `case "o4-mini": case "o3": …` kept as a literal model list; only `o1` becomes a prefix match (**partly rewritten**) |
| C43 | goose #7139 | Skip platform extensions unknown to the code | name list → `PLATFORM_EXTENSIONS.contains_key(name)` (**rewritten as table lookup**; the old code is not in the diff) |
| C52 | gemini-cli #20639 | Remove a hardcoded non-interactive exclusion list | `if (!interactive)` list **dropped**, decision left to the Policy Engine |
| C54 | goose #8659 | Run the shell tool under bash/sh | `$SHELL` check → `which("bash")` plus `GOOSE_SHELL` override (**replaced**); bundled refactors |
| C32 | opencode #13659 | One Windows path-rewrite helper | `process.platform !== "win32"` kept; Cygwin and WSL forms **merged** into one helper |
| C36 | kilocode #13124 | Re-apply the read-only guard after user config | guard re-applied for ask/plan; boundary drawn by **provenance**, not the mode alone |
| C20 | gemini-cli #13565 | One `shouldEnterAlternateScreen` check | `isAlternateBufferEnabled && !screenReader`; the screen-reader check was **missing** at one call site before |
| C07 | qwen-code #12870 (after #12798) | Reject `BigDecimal` with bad scale | `scale() > MAX` → `scale() > MAX \|\| scale() < -MAX` (**widened**) |

### Generalizations where the condition stays the same

| ID | Repo / PR | Action | Condition |
|---|---|---|---|
| C29 | qwen-code #13981 | One shared reader for `file_history_snapshot` records | `record.type … subtype …` **kept same**, now in one place (message shape) |
| C33 | opencode #65118 | Shared `joinLegacyVariant` helper | `typeof data.model !== "string" \|\| data.model.includes("#")` kept same; PR body says a behaviour change came with it |
| C41 | gemini-cli #6910 | One `resolvePathFromEnv` helper | `['0','false','1','true'].includes(…)` kept; helper also adds trimming and a try/catch |
| C49 | OpenHands #18490 | Retry helper stops retrying 4xx | `!isRetryableError(error)` **narrows** what is retried |

### Not generalizations (counter-examples)

| ID | Repo / PR | Why it is a counter-example |
|---|---|---|
| C11 | qwen-code #11701 (after #11049) | Same shape as the Cerebras repair, but a **parallel copy** for Fireworks: new class, own host check, no shared place. Merge into one table did not happen |
| C13 | qwen-code #5945 (after #5906) | Reuses the shared `minimum` check from #5906 for one more key: **copy of use**, no lift |
| C22 | qwen-code #19682 | A relocation to fix a file-size limit: no repair, no condition |
| C17 | OpenHands #12006 | Two settings types merged into one: no applies-when condition |
| C30 | kilocode #5150 | A guard `toolUseBlocks.length > 1` is a **no-op guard**, so "remove it and see" says it is not a condition |
| C34 | OpenHands #17665 | A plain bug fix; the test-only delay is not a condition on when the repair applies |

## 4. What this suggests (to be checked, not conclusions)

1. **Conditions are broader than provider.** Only 4 of 59 cards have a provider/host condition. Literal lists, platform and config flags are more common. This supports your supervisor's "look beyond provider-specific examples".
2. **The condition is often not a hard-coded value.** In C19, C47, C54 and C43 the old rule is replaced by a list or table, which is the form "replaced by a string of literal values". In C29, C33, C41 it stays the same. In C52 it is dropped. This is the starting material for the bottom-up types in RQ0.
3. **Chains from the proposal need care.** The Cerebras → Fireworks pair (C11) is a copy, not a generalization. If the proposal uses it as a generalization example, it needs a caveat.
4. **Q4 looks real.** Only 3 of 59 cards have a message/stream-shape condition (C26, C29, C55), the kind RQ3 can vary. This is a Haiku count and needs checking, but it points the same way as Q4.
5. **Many "generalizations" bundle other changes** (C32, C54, C20). Coding the move needs a rule for bundled PRs.

## 5. Limits

- Haiku cards are drafts. The briefs cut diffs at 9,000 characters, so some conditions are marked "not visible".
- The original repair is shown for only the pairs. Single-PR examples do not show how the earlier repair looked, so `condition_after` is often `unclear` (17 of 59).
- Outcome over time is not checked. Reverts (2,008 in the data) and timelines (`data/raw/timelines`) are the next source.
- The pair screen needs a reference to an earlier PR, so it misses generalizations that do not link back. A screen on `git log -S` for a moved line would find more.
- Crush is missing, and codex and cline have few rows.

## 6. Suggested next steps

1. Check the 20 featured cards fully against the PR pages, then fix `examples.csv`.
2. For the single-PR examples, find the original repair with `git log -S` in the clones.
3. Add outcomes from timelines and reverts.
4. Tell me which 15–20 you want as the final set, and I will rebuild it with the corrections.
