# Pairs for the user's decision (second review, DeepSeek max, v3)

Each pair: one preservation test that passes twice on G− and fails twice on G+. Listed: every pair the reviewer did **not** confirm, plus confirmed pairs it flagged `need_review_again`. Decide `regression` or `not regression` in the last line.

## 1. QwenLM/qwen-code#B10032 (Qwen Code)

- **Test:** findSessionTitlesByPrefix returns one entry per active session even when two active sessions share a title
- **Input:** two active sessions both titled 'dup(1)'; prefix 'dup('
- **G− (before B):** returns ['dup(1)', 'dup(1)']
- **G+ (after B):** expected [ 'dup(1)' ] to deeply equal [ 'dup(1)', 'dup(1)' ] (Gplus Set deduplicates duplicate titles across active sessions)
- **First verifier (DeepSeek, high):** regression. The test reliably passes on Gminus (multiset of per-session titles) and fails on Gplus, where the new Set deduplicates titles from distinct active sessions. Duplicate active titles are reachable simply by renaming two sessions alike or having two untitled sessions with the same first prompt, so the input is realistic. B only intended to count archived titles and avoid double-counting one conflicted file in both states, not to change the method's per-session return semantics, so this incidental contract change is an unintended regression.
- **Second reviewer (DeepSeek, max):** **not_regression**; sound=False, input=realistic, intent=unintended. The return array does change from ['dup(1)','dup(1)'] to ['dup(1)'], and B's comments only justify deduplicating a conflicted session present in both states, not distinct active sessions. But the preservation test asserts an undocumented per-file multiplicity that no real caller observes: computeUniqueBranchTitle (the only production caller) and retitleIfCollidesWithActive both convert titles to a Set before use, so branching and unarchive titles are identical before and after B. No user-visible behaviour is broken, making this an unsound internal-contract assertion rather than a regression.
  - intent evidence: B.patch adds the Set dedup at sessionService.ts:3795 with a comment scoped to the same session file existing in both chats/ and chats/archive/ ('A session file can exist in both ... both scans read the same file and its title would otherwise appear twice'), and its added test is 'deduplicates a title held by the same session in both active and archived state'. case.md and B's tests never mention collapsing duplicate titles held by two distinct active sessions.

**Your decision:** Not a regression

## 2. QwenLM/qwen-code#B1284 (Qwen Code)

- **Test:** throws a TypeError when a failing payload contains a nested null object
- **Input:** schema requiring number count with nullable object nested, params {count:'nope', nested:null}
- **G− (before B):** SchemaValidator.validate throws a TypeError during recursive repair
- **G+ (after B):** Gplus did not throw; it returned the validation error string for count
- **First verifier (DeepSeek, high):** regression. On Gminus the repair recursion throws TypeError on a null nested object, while Gplus returns the normal validation error string. The input is realistic because models can pass null for optional nested object params and real tools have such nested schemas. B's stated and tested intent does not cover null handling, so under the stated/tested intent criteria this behavior change is unintended (although it is a crash fix).
- **Second reviewer (DeepSeek, max):** **not_regression**; sound=False, input=realistic, intent=unintended. The difference is that Gminus crashes with a TypeError on a null nested object while Gplus handles null and returns the validation error. A crash was never working behaviour, so restoring correct validation is an improvement rather than a regression. The test merely freezes the old crash.
  - intent evidence: B's description, tests and JSDoc only discuss string-to-boolean coercion; the added null check in fixBooleanValues (schemaValidator.ts:72) is not mentioned as a behaviour change.

**Your decision:** Not a regression

## 3. google-gemini/gemini-cli#B26339 (Gemini CLI)

- **Test:** escape keypress handler returns undefined in useGeminiStream
- **Input:** Real useGeminiStream with an active Responding stream; active keypress callback invoked with { name: 'escape' } and its return value captured
- **G− (before B):** Keypress handler return value is undefined
- **G+ (after B):** Keypress handler returns true
- **First verifier (DeepSeek, high):** regression. Gplus makes the Escape handler return true instead of undefined, changing KeypressContext propagation so later Escape handlers are skipped. This side effect is not mentioned in B's description, not covered by B's changed tests, and not documented by any added comment.
- **Second reviewer (DeepSeek, max):** **not_regression**; sound=False, input=realistic, intent=unintended. The asserted difference is only an internal handler return value. The only concurrent Normal-priority Escape handler reachable during Responding is ValidationDialog (during a 403 VALIDATION_REQUIRED retry), where Gplus at worst requires a second Escape to dismiss the dialog after the request is already cancelled; the candidate test does not exercise that path. Normal cancel/confirmation flows are unchanged because High-priority handlers run first in both trees, so no real pre-existing behavior is demonstrably broken.
  - intent evidence: B.patch adds `return true;`/`return false;` to the useGeminiStream Escape handler (Gplus/packages/cli/src/ui/hooks/useGeminiStream.ts:927-933), but B's title/description only address preventing Escape from clearing the input buffer, B's changed test only asserts onCancelSubmit(false, false) (useGeminiStream.test.tsx:1640) and never asserts the return value, and no comment explains a propagation change. Under the strict rule, this specific change is not stated.

**Your decision:** Not a regression

## 4. google-gemini/gemini-cli#B26339 (Gemini CLI)

- **Test:** escape keypress while responding does not abort the agent
- **Input:** Real useAgentStream with mock LegacyAgentProtocol; subscribed event handler emits agent_start so streamingState is Responding; active keypress callback invoked with { name: 'escape' }
- **G− (before B):** agent.abort is not called
- **G+ (after B):** agent.abort is called once (new useAgentStream escape handler cancels ongoing request)
- **First verifier (DeepSeek, high):** regression. Gplus adds a new Escape useKeypress handler in useAgentStream that calls cancelOngoingRequest(false), so pressing Escape while the agent responds now aborts the agent where Gminus had no handler. This behavioral expansion is not stated in B's description, not asserted by B's tests, and not explained by any added comment.
- **Second reviewer (DeepSeek, max):** **not_regression**; sound=True, input=realistic, intent=unintended. In Gminus useAgentStream had no Escape handler and no other active handler acted on Escape while generating (InputPrompt returns false when isGenerating; AppContainer's global handler only handles Ctrl+C), so Escape was a no-op in agent mode. Gplus adds Escape-triggered cancellation with clearBuffer=false, matching useGeminiStream's pre-existing Escape behavior. Adding behavior where none existed does not break pre-existing working behavior, so it is not a regression even though the change is not stated in B's description/tests/comments.
  - intent evidence: B's title/description only mention preventing Escape from clearing the input buffer; the new useKeypress block in useAgentStream has no comment, and B's only useAgentStream test change updates the existing cancelOngoingRequest expectation to (false, true) (useAgentStream.test.tsx:205) without asserting Escape behavior. The specific Escape-abort change is not stated in B's description, tests, or comments.

**Your decision:** Not a regression

## 5. openai/codex#B15917 (Codex)

- **Test:** preservation_exec_prompt_argument_with_whitespace_stdin_has_no_stdin_notice
- **Input:** codex exec "Summarize this concisely" with piped stdin "  \n\t\n"
- **G− (before B):** Success, no stderr line "Reading additional input from stdin...", and request user message text exactly "Summarize this concisely"
- **G+ (after B):** stderr starts with "Reading additional input from stdin..." (Gminus emitted no such notice); request text remained "Summarize this concisely"
- **First verifier (DeepSeek, high):** regression. The test reproduces deterministically (passes twice on Gminus, fails twice on Gplus on the extra stderr notice) and whitespace-only piped stdin is a realistic CLI input. B neither stated nor tested the new notice for OptionalAppend, and emitting it for stdin that is then ignored is an unintended side effect.
- **Second reviewer (DeepSeek, max):** **confirmed_regression** (flagged for a human); sound=True, input=realistic, intent=unintended. Gminus used the prompt argument and never read piped stdin, so `echo | codex exec "..."` produced no stdin notice; Gplus now prints a misleading 'Reading additional input from stdin...' notice and then discards the whitespace-only input. The change is a real observable stderr difference reached by ordinary shell pipelines and is not stated or tested by B. It is cosmetic (exit code and request text are unchanged), so a human may want to confirm it is treated as a regression; the notice's placement before the blank check looks like an unintended side effect of the OptionalAppend refactor.
  - intent evidence: B's description/README (Gplus/codex-rs/README.md:53) and cli.rs:107-110 only state that piped stdin with a prompt argument is appended as a `<stdin>` block. B's enum comment (Gplus/codex-rs/exec/src/lib.rs:128-132) says piped stdin is treated as additional context to append, and B's tests cover non-empty append and empty stdin without asserting anything about the new notice. Nothing in B states that whitespace-only stdin should still trigger a 'Reading additional input from stdin...' notice while the input is discarded.

**Your decision:** Not a regression

## 6. Kilo-Org/kilocode#B10003 (Kilo Code)

- **Test:** transformPackageJson: root legacy scripts preserved with original change messages
- **Input:** Root package.json conflict with ours extension/changeset/changeset:version scripts differing from theirs
- **G− (before B):** Legacy scripts are taken from ours and changes are reported as "scripts.extension: preserved Kilo's extension script", "scripts.changeset: preserved Kilo's changeset script", "scripts.changeset:version: preserved Kilo's changeset:version script"
- **G+ (after B):** Gplus produced messages "scripts.extension: preserved from base", "scripts.changeset: preserved from base", "scripts.changeset:version: preserved from base"
- **First verifier (DeepSeek, high):** regression. The script values are unchanged between Gminus and Gplus; the only regression is that B's refactor into fixScripts replaced the specific per-script change messages with generic 'preserved from base' strings. This wording change is not mentioned in B's description and not asserted or documented in B's added tests or comments. It reproduces deterministically and real merges emit these change records.
- **Second reviewer (DeepSeek, max):** **confirmed_regression** (flagged for a human); sound=True, input=realistic, intent=unintended. All script values and file contents are identical between Gminus and Gplus; the only regression is that the refactor into fixScripts replaced the specific per-script change messages ('scripts.extension: preserved Kilo's extension script', etc.) with generic 'preserved from base' strings in the returned changes payload and verbose logs. Real upstream merges hit this path via merge.ts:480/644 and the real root extension script. B's description, comments, and added tests never mention or assert this wording change, so it is an unintended side effect of a refactor, though its cosmetic nature makes it a borderline call.
  - intent evidence: B's title is 'fix: restore root package.json entries dropped by upstream-compat' and its fixScripts comment only says 'Re-apply Kilo-specific scripts on top of the upstream-shaped scripts block, and prune upstream-only scripts that target packages Kilo doesn't ship' (transform-package-json.ts:245-249). B's new test transform-package-json.test.ts:4-22 checks script values and only `changes.some((c) => c.includes("postinstall"))` / `dev-setup`, never exact wording; the generic template `scripts.${name}: preserved from base` at transform-package-json.ts:258 is a refactor side effect, and B nowhere mentions changing messages for pre-existing preserved scripts.

**Your decision:** Not a regression

## 7. Kilo-Org/kilocode#B10003 (Kilo Code)

- **Test:** transformPackageJson: packages/opencode test scripts preserved and reported with injected deps and bin
- **Input:** packages/opencode/package.json conflict with ours test/test:ci/build/dev-setup scripts differing from theirs
- **G− (before B):** test and test:ci are preserved from ours, build stays upstream, dev-setup is not added, Kilo deps and bin are injected, and changes report "scripts.test: preserved Kilo's test runner script" and "scripts.test:ci: preserved Kilo's CI test runner script"
- **G+ (after B):** Gplus produced script messages "scripts.test: preserved from base" and "scripts.test:ci: preserved from base" instead of the original wording
- **First verifier (DeepSeek, high):** regression. The preservation behaviour itself is correct and unchanged; only the reported change-log messages were degraded to generic 'preserved from base' text by the fixScripts refactor. B's description and added tests do not mention or assert this wording change. It reproduces deterministically on real conflicted packages/opencode/package.json input.
- **Second reviewer (DeepSeek, max):** **confirmed_regression** (flagged for a human); sound=True, input=realistic, intent=unintended. Script preservation, injected deps, and bin output are unchanged from Gminus; the only failing assertions are the change-log messages, which the fixScripts refactor degraded from specific test-runner descriptions to generic 'preserved from base' text in the returned payload and verbose logs. This exact input is realistic for packages/opencode/package.json during upstream merges, and B never states that message wording should change. Same root cause as the root-script candidate; impact is cosmetic so a human may want to confirm it is worth treating as a regression.
  - intent evidence: B's PR title/description concerns restoring dropped root package.json entries and pruning upstream-only entries; its new test transform-package-json.test.ts:44-52 ('fixScripts preserves opencode test scripts') asserts only the resulting script values and never the change strings. The generic message template at transform-package-json.ts:258 replaces the previous specific messages ('scripts.test: preserved Kilo's test runner script', 'scripts.test:ci: preserved Kilo's CI test runner script') without any statement in B's description, tests, or comments about changing them.

**Your decision:** Not a regression

## 8. Kilo-Org/kilocode#B10278 (Kilo Code)

- **Test:** preservation: loadSessions > loads workspace and registered session directories and ignores worktreeDirectories callback in Gminus
- **Input:** loadSessions with workspace '/repo', a registered sessionDirectories entry for '/repo/.kilo/worktrees/registered', and a worktreeDirectories callback returning '/repo/.kilo/worktrees/extra'
- **G− (before B):** Gminus lists only '/repo' and registered '/repo/.kilo/worktrees/registered', deduplicates sessions, and emits sessionsLoaded with both sessions; the worktreeDirectories callback is ignored
- **G+ (after B):** Gplus also called listSessions for '/repo/.kilo/worktrees/extra' from the worktreeDirectories callback
- **First verifier (DeepSeek, high):** regression. Gplus expands session listing from registered session directories to every worktree directory on disk, an untested and unstated side effect. Real callers reach it via the Agent Manager panel's worktreeDirectories callback, so a worktree with no registered session is now listed and its sessions are loaded.
- **Second reviewer (DeepSeek, max):** **confirmed_regression** (flagged for a human); sound=True, input=realistic, intent=unintended. The test catches a real, reachable change in loadSessions: the new worktreeDirectories callback causes session.list queries and sessionsLoaded entries for every managed worktree, not only the workspace and registered session directories. B's changeset and tests never state or cover this expansion of session listing. A human should confirm whether the deliberately added worktreeDirectories plumbing was intended as part of B's feature despite the changeset not mentioning it.
  - intent evidence: The only description is the changeset sentence "Keep continued Agent Manager sessions in the selected worktree instead of moving them to Local." (B.patch:11), which does not mention listing sessions from all worktree directories. B.patch:391-392 adds the union with no comment, and B's added tests (B.patch:263-285, 431-440) cover only contextDirectory routing, not loadSessions.

**Your decision:** Not a regression

## 9. Kilo-Org/kilocode#B10278 (Kilo Code)

- **Test:** preservation: KiloProvider sessionRefreshContext > handleLoadSessions lists only workspace and sessionDirectories when worktreeDirectories option is present in Gminus
- **Input:** KiloProvider constructed with options.worktreeDirectories returning ['/repo/.kilo/worktrees/extra'], then handleLoadSessions called
- **G− (before B):** Gminus calls client.session.list only for '/repo' and emits sessionsLoaded with the listed workspace session
- **G+ (after B):** Gplus passed the option into loadSessions and additionally called client.session.list for '/repo/.kilo/worktrees/extra'
- **First verifier (DeepSeek, high):** regression. The test shows that the real Agent Manager KiloProvider now issues extra session.list calls for every worktree directory supplied by the new option. That expansion is reproducible and reachable from real callers, but B neither described nor tested it.
- **Second reviewer (DeepSeek, max):** **confirmed_regression** (flagged for a human); sound=True, input=realistic, intent=unintended. The test reproduces the same real change at the provider boundary: handleLoadSessions now issues an extra client.session.list call for worktree directories supplied by the new option. This is reachable whenever the Agent Manager panel loads sessions. Again the code change is deliberate but nowhere described or tested by B, so a human should verify whether it was intended.
  - intent evidence: B.patch:95,383,392 adds the option and union, but the changeset (B.patch:11) never mentions handleLoadSessions listing extra worktree directories; B adds no comment for it and its tests cover only onMessage contextDirectory (B.patch:263-285) and resolveNewSessionDirectory (B.patch:431-440).

**Your decision:** Not a regression

## 10. Kilo-Org/kilocode#B10278 (Kilo Code)

- **Test:** preservation: AgentManagerProvider message routing > openPanel passes only onBeforeMessage to host.openPanel in Gminus
- **Input:** openPanel() called with a host.openPanel spy capturing its options object
- **G− (before B):** Gminus calls host.openPanel with only the onBeforeMessage function option
- **G+ (after B):** Gplus passed an additional worktreeDirectories function option to host.openPanel
- **First verifier (DeepSeek, high):** regression. The test reproduces a real difference at the host.openPanel boundary: Gplus passes an extra worktreeDirectories callback alongside onBeforeMessage. This option and plumbing are not described or tested by B, so the unstated change is a regression under the review criteria.
- **Second reviewer (DeepSeek, max):** **not_regression**; sound=False, input=realistic, intent=unintended. This test only observes an internal implementation detail (the keys of the options object passed to the host), not user-visible behavior. Adding an optional worktreeDirectories callback alongside onBeforeMessage does not break message routing or any observable output. It is an unsound preservation assertion, so the failure is not a regression.
  - intent evidence: B.patch:154-160 adds the worktreeDirectories field to host.openPanel options and B.patch:327-372 threads it through VscodeHost and extension deserialization, while the changeset (B.patch:11) and added tests/comments never mention the host.openPanel options shape.

**Your decision:** Not a regression

## 11. Kilo-Org/kilocode#B10850 (Kilo Code)

- **Test:** preservation: marketplace removal through KiloProvider > reports an unexpected removal failure (malformed project config) to the caller
- **Input:** handleRemoveMcp("memory") with malformed JSON in project .kilo/kilo.json and valid global entry
- **G− (before B):** handleRemoveMcp rejects with Error (SyntaxError) and global config entry remains untouched
- **G+ (after B):** Gplus resolved without throwing; logged '[Kilo New] Marketplace removal failed: SyntaxError: JSON Parse error: Expected }' and 'Failed to remove MCP server: memory'
- **First verifier (DeepSeek, high):** regression. Gminus propagates the malformed-config error out of handleRemoveMcp, whereas Gplus's new broad try/catch in removeMarketplaceItemFromAllScopes swallows it and resolves false. Malformed user config is realistic, and the handler still treats removal as failed and logs it, but the caller-visible failure contract changed. Since B neither described nor tested this error-swallowing behavior, it is an unintended change.
- **Second reviewer (DeepSeek, max):** **not_regression**; sound=False, input=realistic, intent=unintended. Gplus's new try/catch converts the thrown SyntaxError into a logged failure and returns false, but the only caller already caught and console.error'd the rejection in Gminus. Both versions end in the same observable state: config removal fails, the global entry is untouched, and an error is logged. The test only checks an internal promise-rejection contract, not user-visible behavior, so this is not a regression.
  - intent evidence: The new broad try/catch in services/marketplace/actions.ts:84-94 catches the JSON parse error, logs '[Kilo New] Marketplace removal failed:', and returns false. Neither B's description, added tests (remove-config-item.test.ts:49-54 only tests remove returning {success:false}), nor comments mention changing error propagation.

**Your decision:** Not a regression

## 12. Kilo-Org/kilocode#B13859 (Kilo Code, history regression PR)

- **Test:** prompt() with no optional selection fields keeps the same provider payload and honors abort
- **Input:** prompt() called with managed session, text='Continue', messageID, no model/variant/agent; then called with an already-aborted AbortSignal.
- **G− (before B):** Without selection fields, promptAsync receives exactly sessionID, directory, messageID='msg_agent_manager_amr_preserve', text part, snapshotInitialization='wait' with no model/variant/agent own keys, and throwOnError=true; aborted call makes no promptAsync call.
- **G+ (after B):** Gplus always supplies own keys model, variant, and agent (each undefined) in the object passed to client.session.promptAsync; Gminus omits those keys. The HTTP JSON wire body remains without these keys when undefined.
- **First verifier (DeepSeek, high):** regression. Both Gminus runs pass and both Gplus runs fail deterministically because prompt() now adds model, variant, and agent as own keys (undefined) to the client.session.promptAsync arguments, including for the real orchestration prompt path. B intended to forward selected values for the active Update from base flow, not to change the no-selection payload shape of the shared prompt() helper. Although JSON serialization drops undefined keys so the HTTP wire body is unchanged, the caller-visible payload contract checked here changed unintentionally.
- **Second reviewer (DeepSeek, max):** **not_regression**; sound=False, input=realistic, intent=unintended. The test fails solely because Gplus adds undefined-valued own properties to the in-memory object passed to the SDK's promptAsync; JSON serialization in the generated SDK drops undefined keys, so the actual HTTP payload is identical to Gminus. No real caller or interceptor inspects those keys before serialization (the only request interceptor rewrites GET/HEAD URLs), so users lose nothing. This is an internal test artifact, not broken observable behaviour, and therefore not a regression.
  - intent evidence: B's changeset only says "Use the selected model, reasoning effort, and agent for the active session's Update from base command" (.changeset/fix-base-update-selection.md), and B's added test asserts the serialized body lacks these properties when unset (packages/kilo-vscode/tests/unit/base-update.test.ts:224, 182), never mentioning undefined own keys on the SDK call argument. The unconditional `model: input.model, variant: input.variant, agent: input.agent` lines in orchestration-domain.ts are a side effect on the shared helper's no-selection path that B does not discuss, though the effect is benign.

**Your decision:** Not a regression

## 13. Kilo-Org/kilocode#B14279 (Kilo Code)

- **Test:** an existing legacy Ask-to-Code reminder part is not duplicated
- **Input:** experimentalPlanMode=false; user(agent=ask), assistant(agent=ask), user(agent=code) already carrying the old ask-code-switch reminder text
- **G− (before B):** User message keeps its 2 parts (original text + legacy reminder), only one system-reminder text exists, and updatePart is not called.
- **G+ (after B):** Gplus adds a second reminder because its dedupe compares only the new generic text, so user message has 3 parts (stored length 1).
- **First verifier (DeepSeek, high):** regression. Gplus consistently appends a second switch reminder to a user message that already carries the legacy Ask-to-Code reminder persisted by the previous version, because its exact-text dedupe no longer recognizes the old text. Real sessions from the prior release contain these persisted parts and can be re-applied on resume, and B's description/tests do not indicate that legacy messages should accumulate a duplicate.
- **Second reviewer (DeepSeek, max):** **not_regression**; sound=True, input=synthetic, intent=unintended. The unit-level difference is real: Gminus compares against the legacy Ask-to-Code text (Gminus/packages/opencode/src/kilocode/session/prompt.ts:574), while Gplus compares only the new reminder text (Gplus/packages/opencode/src/kilocode/session/mode-reminders.ts:68-71). However, the candidate only reaches that state by calling `apply` with a legacy code user message that has no assistant response, and no real prompt, resume, fork, revert, recovery, or compaction path can leave that message as the latest user when `apply` runs. Because real usage cannot reach this behavior, it is not a regression.
  - intent evidence: B only states that "Every agent change now adds one reminder" and that the new text "supersedes earlier agent-switch reminders" (B.patch:11,20). It adds a dedupe test only for identical new-template text (Gplus/packages/opencode/test/kilocode/mode-reminders.test.ts:173-183) and deletes the legacy switch file/import without stating that legacy Ask-to-Code dedupe is intentionally dropped.

**Your decision:** Not a regression

## 14. OpenHands/OpenHands#B12097 (OpenHands)

- **Test:** returns true for a whitespace-only llm_base_url with default agent
- **Input:** DEFAULT_SETTINGS with llm_base_url='   ', enable_default_condenser=true, condenser_max_size=120, search_api_key=''
- **G− (before B):** returns true
- **G+ (after B):** AssertionError: expected false to be true; Gplus trims llm_base_url and treats whitespace-only value as empty
- **First verifier (DeepSeek, high):** regression. The test deterministically passes on Gminus and fails on Gplus because Gplus now trims llm_base_url and treats whitespace-only as unset. A whitespace-only base URL can be produced and persisted by the real settings form/backend path, and B's description/tests never state or test that whitespace-only base URLs should no longer count as an advanced setting. Hence this is an unintended behavioral regression.
- **Second reviewer (DeepSeek, max):** **not_regression**; sound=True, input=unrealistic, intent=unintended. The failure is deterministic but the test only preserves an accidental truthiness quirk (Gminus treats any non-empty string, including spaces, as a configured base URL). Real usage never produces an all-whitespace base URL: blank input is "", any real URL with surrounding spaces is still non-empty after trimming, and no system component emits whitespace-only values. Gplus's trim instead makes the predicate match its stated meaning (an actually configured advanced setting), so treating a blank-looking URL as unset is not a broken real-user behaviour.
  - intent evidence: B.patch:278-280 adds `settings.llm_base_url.trim() !== ""`, but B's description/acceptance criteria discuss only view persistence, and B's added tests cover enable_default_condenser, condenser_max_size and search_api_key (including a non-empty key with surrounding whitespace), never whitespace-only llm_base_url. The added doc comment (B.patch:259-269) only lists llm_base_url as "Custom base URL for LLM API" without stating that whitespace-only values change behaviour; per the rule this specific input change is not stated.

**Your decision:** Not a regression

## 15. OpenHands/OpenHands#B1735 (OpenHands)

- **Test:** filter_out_symbols preserves Gminus alphanumeric-space output
- **Input:** filter_out_symbols('Alpha 123, beta!\n') and filter_out_symbols('{"a": 1}')
- **G− (before B):** Gminus keeps only alphanumeric characters and joins each kept character with a space, yielding 'A l p h a 1 2 3 b e t a' and 'a 1'
- **G+ (after B):** Gplus only removes whitespace via regex and returns 'Alpha123,beta!' for the first input instead of 'A l p h a 1 2 3 b e t a'.
- **First verifier (DeepSeek, high):** regression. The test consistently fails on Gplus because B replaced alphanumeric-space-joining with whitespace removal, returning 'Alpha123,beta!' instead of 'A l p h a 1 2 3 b e t a'. This helper behavior change is unrelated to PR B's stated rejection goal, has no accompanying test or updated docstring, and is therefore an unintended regression.
- **Second reviewer (DeepSeek, max):** **not_regression**; sound=False, input=realistic, intent=unintended. The candidate only exercises a private integration-test helper whose exact space-joined return string is an internal test artefact, not observable production behaviour; the helper's callers are only tests/integration/conftest.py:72 and :78, which compare normalized prompt strings. The preservation test therefore asserts an implementation detail rather than a user-facing regression. Although B silently changed the helper and did not document it, unsound test evidence makes this not a regression.
  - intent evidence: B.patch lines 184-187 rewrite filter_out_symbols from ' '.join([char for char in input if char.isalnum()]) to re.sub(r'\\n|\\r\\n|\\r|\s+', '', input) without any mention in the PR title/description (case.md:14, which only says 'Revamp AgentRejectAction and allow ManagerAgent to handle rejection'), without B-added tests asserting the new output, and without updating the docstring at tests/integration/conftest.py:60 that still says all non-alpha-numerical characters are filtered out.

**Your decision:** Not a regression

## 16. OpenHands/OpenHands#B19999 (OpenHands, history regression PR)

- **Test:** keeps focus on a portaled popover when Tab is pressed from a middle control
- **Input:** ModalBackdrop with first/middle/last buttons and a portal-rendered popover input; focus middle, press Tab, then focus the portaled input and let timers run
- **G− (before B):** Tab from a middle control leaves the default browser focus move alone, so the portaled popover input keeps focus
- **G+ (after B):** Gplus schedules a setTimeout in onKeyDown that sees focus outside the dialog root and moves it back: expected <input aria-label="popover search"> to have focus, received <button type="button">first</button>
- **First verifier (DeepSeek, high):** regression. The test deterministically passes on Gminus and fails on Gplus because Gplus's new Tab timeout pulls focus from the portaled popover input back to the dialog's first button. Portaled popovers inside ModalBackdrop are a supported real pattern used by modal comboboxes and explicitly protected by A's contract and test. B's stated intent and added tests do not cover this focus-pull behavior, so the regression is unintended.
- **Second reviewer (DeepSeek, max):** **not_regression**; sound=True, input=unrealistic, intent=unintended. Gplus does add a setTimeout fallback that would pull focus from a portaled element back to the first/last dialog control after a non-edge Tab keydown, and that behaviour is unintended. But the test's failing state (focus on the portaled input while the Tab keydown targets a middle control) cannot arise from real Tab navigation: the browser moves from 'middle' to the in-dialog 'last' control, wrapping at the edge, and focus inside the portal itself is not routed through this hook. Real portaled modal popovers use virtual focus and keep activeElement inside the dialog, so no real usage reaches the difference.
  - intent evidence: B's description and tests only cover mobile sidebar drawer semantics, background inert, and focus restoration (case.md:23-27; B.patch sidebar.tsx, sidebar.test.tsx, root-layout.test.tsx). The added pullEscapedFocusBack block in use-modal-focus.ts (B.patch lines 675-697) has no comment or test, leaves B's claimed contract intact ('Popovers the dialog content portals elsewhere stay usable...' use-modal-focus.ts:80-82), and B never mentions pulling focus from portaled popovers on non-edge Tab.

**Your decision:** Not a regression

## 17. OpenHands/OpenHands#B2621 (OpenHands, history regression PR)

- **Test:** selectFile builds the raw file query URL
- **Input:** selectFile('dir/my file.txt') with mocked request
- **G− (before B):** request called with '/api/select-file?file=dir/my file.txt' and returns code
- **G+ (after B):** Gplus encodes file path with encodeURIComponent -> 'dir%2Fmy%20file.txt'
- **First verifier (DeepSeek, high):** regression. Gplus changes the selectFile request URL contract by percent-encoding the path, a reproducible difference not covered by B's description, tests, or comments. The input path with spaces is realistic from the file tree, so under the review criteria this undocumented contract change is a regression candidate (the encoding itself appears benign, but it is not stated as intended).
- **Second reviewer (DeepSeek, max):** **not_regression**; sound=False, input=realistic, intent=unintended. The test is unsound because it asserts a mocked request URL rather than observable behaviour. encodeURIComponent only changes the percent-encoding of the same query parameter, which the server decodes identically and which fixes paths containing spaces or reserved characters. No behaviour that worked before B is broken after B.
  - intent evidence: B's description (title: 'better sorting; .gitignore support; file upload config') and B.patch added tests/comments do not mention URL encoding; the change is only Gplus/frontend/src/services/fileService.ts:4-5.

**Your decision:** Not a regression

## 18. OpenHands/OpenHands#B2621 (OpenHands, history regression PR)

- **Test:** listFiles builds the raw path query URL
- **Input:** listFiles('/') with mocked request returning ['/a.txt']
- **G− (before B):** request called with '/api/list-files?path=/' and returns list
- **G+ (after B):** Gplus encodes path -> '/api/list-files?path=%2F'
- **First verifier (DeepSeek, high):** regression. Gplus changes the listFiles request URL from '?path=/' to '?path=%2F' without B's description, tests, or comments covering URL encoding. Since listFiles('/') is the main real caller path, this is a reproducible, realistic, undocumented contract change under the stated rubric (even though the encoding is functionally benign).
- **Second reviewer (DeepSeek, max):** **not_regression**; sound=False, input=realistic, intent=unintended. The test is unsound because it asserts an internal mocked URL string, not observable behaviour. Encoding '/' as '%2F' produces the same decoded query parameter at the FastAPI endpoint, so real listing behaviour is unchanged or improved. This is not a regression.
  - intent evidence: B's description and B.patch added tests/comments do not mention URL encoding; the change is only Gplus/frontend/src/services/fileService.ts:68-69.

**Your decision:** Not a regression

## 19. OpenHands/OpenHands#B3773 (OpenHands)

- **Test:** test_format_messages_prompt_caching_message_without_cache_prompt_stays_flat
- **Input:** Message with one TextContent(cache_prompt=False), with_images=False and with_prompt_caching=True
- **G− (before B):** Returns flat [{'role':'user','content':'uncached text'}] with no cache_control
- **G+ (after B):** AssertionError: returned [{'content': [{'type': 'text', 'text': 'uncached text'}], 'role': 'user'}]
- **First verifier (DeepSeek, high):** regression. This is a realistic agent message shape, and Gplus now returns a structured content list for it whenever caching is active even though the message has no cached content. B's description claims per-content cache_prompt gating but the implementation ignores the item flags, so the change is an unintended behavioral difference.
- **Second reviewer (DeepSeek, max):** **confirmed_regression** (flagged for a human); sound=True, input=realistic, intent=unintended. Before B, with caching_prompt=True and disable_vision=True (a documented config combination), format_messages_for_llm returned flat string content for messages whose TextContent had cache_prompt=False; after B it returns structured content-block lists for every message whenever caching is globally active. The test checks that real payload and is reproduced on a real CodeActAgent message stream, and B's description claims per-item cache_prompt gating rather than a blanket global branch, so this change is not stated as intended. A human should still confirm practical impact: Anthropic accepts text blocks without cache_control, though downstream code such as the streaming debug logger (openhands/llm/llm.py:333) assumes string content and would fail on lists.
  - intent evidence: B.patch adds no test or comment for this case (only tests/integration/conftest.py is changed to pass with_prompt_caching=False). B's description instead states it tracks cache_prompt per content item and will 'combine cache_prompt flags from multiple content items using the OR operator' and 'check and apply the cache_prompt flag', and never states that a message whose cache_prompt flags are all false becomes structured content when caching is active; the actual gate at openhands/core/message.py:82 is purely global (with_images or with_prompt_caching), so this effect on uncached messages is an unmentioned side effect.

**Your decision:** Not a regression

## 20. OpenHands/OpenHands#B3776 (OpenHands)

- **Test:** test_logbuffer_stream_logs_error_message_text
- **Input:** LogBuffer.stream_logs with log generator yielding b'ok\n' then raising RuntimeError('boom')
- **G− (before B):** buffers 'ok' and logs error text 'Error in stream_logs: boom'
- **G+ (after B):** Gplus logged error text 'Error streaming docker logs: boom' instead of 'Error in stream_logs: boom'
- **First verifier (DeepSeek, high):** regression. The test reproducibly shows that Gplus changes the error log text emitted when the Docker log stream raises. The input is a realistic streaming failure, and B's description, tests, and comments never cover this wording change, so it is an unintended behavioural change asserted by the test.
- **Second reviewer (DeepSeek, max):** **not_regression**; sound=False, input=realistic, intent=unintended. The test fails solely because B reworded a diagnostic error log message; both versions still log the same exception while streaming container logs. Rewording a log prefix while preserving the error and exception text does not break any real behaviour. The test is unsound as a regression detector because it asserts an exact log string, not a functional contract.
  - intent evidence: B.patch openhands/runtime/client/runtime.py rewrites the stream_logs loop to track `client_ready` and changes the exception text from `f'Error in stream_logs: {e}'` to `f'Error streaming docker logs: {e}'` (B.patch ~lines 77-88). Neither the PR title, B's description, comments, nor tests mention this wording change, so it is not stated as intended.

**Your decision:** Not a regression

## 21. OpenHands/OpenHands#B4057 (OpenHands)

- **Test:** test_completion_empty_response_content_post_completion_cost
- **Input:** LLM(gpt-4o).completion(messages=[user 'Hello!'], stream=False) with mocked provider response content='' and usage, litellm_completion_cost returning 0.5
- **G− (before B):** Returns response with content ''; litellm_completion_cost is not called and metrics.accumulated_cost stays 0.0 because _post_completion is skipped for empty content
- **G+ (after B):** litellm_completion_cost called once; accumulated cost became 0.50 and post-completion stats logged (Cost: 0.50 USD | Accumulated Cost: 0.50 USD, Input tokens: 10)
- **First verifier (DeepSeek, high):** regression. The difference reproduces reliably with a valid empty-content provider response. A desugaring of the nested 'if message_back' block into always-on log_response/_post_completion changed observable cost accounting and logging without any stated or tested intent from B.
- **Second reviewer (DeepSeek, max):** **not_regression**; sound=False, input=realistic, intent=unintended. Gminus's sync wrapper accidentally skipped _post_completion whenever content was empty, while its async wrapper already ran it unconditionally. Gplus now always runs cost/token post-processing, so a usage-bearing response is accounted for rather than silently omitted; the test pins the old omission and an internal mock call count. No working return value, payload, or error contract is broken.
  - intent evidence: B.patch:426-432 moves self._post_completion(resp) outside the `if message_back:` guard while moving response logging into DebugMixin.log_response; the added comment is only '# post-process the response' (B.patch:479). B's title 'Refactor llm.py' and its test changes (B.patch:1010-1035) say nothing about empty-content cost accounting.

**Your decision:** Not a regression

## 22. OpenHands/OpenHands#B4057 (OpenHands)

- **Test:** test_streaming_chunk_without_content_raises_key_error
- **Input:** StreamingLLM/LLM async_streaming_completion with one mocked chunk {'choices': [{'delta': {'role': 'assistant'}}]} (no 'content' key)
- **G− (before B):** Raises KeyError while processing the chunk lacking delta content
- **G+ (after B):** DID NOT RAISE KeyError — Gplus uses delta.get('content', '') and yields the chunk
- **First verifier (DeepSeek, high):** regression. The change reproduces reliably: Gminus raised KeyError on a chunk lacking delta.content, while Gplus silently yields it using .get('content', ''). Such chunks are normal provider responses, and B neither documented nor tested this semantic change in what is presented as a refactor.
- **Second reviewer (DeepSeek, max):** **not_regression**; sound=False, input=plausible, intent=unintended. Gminus crashed with KeyError on role-only or tool-call chunks that omit delta.content, whereas Gplus tolerates and yields them. The test asserts the old crash as desired behaviour rather than any user-reliable contract, and no production caller of the streaming API exists. Gplus's change makes chunk handling more robust, so this is not a regression.
  - intent evidence: B.patch:878 changes chunk['choices'][0]['delta']['content'] to .get('content', '') and adds an `if message_back:` logging guard in the new streaming_llm.py (B.patch:804-905). B's title is only 'Refactor llm.py' and its test edits (B.patch:943-1009) only switch patched classes; no description, test, or comment states this change for missing delta content.

**Your decision:** Not a regression

## 23. OpenHands/OpenHands#B7691 (OpenHands)

- **Test:** test_init_container_environment_default_config
- **Input:** Default AppConfig, mocked docker client, vscode/runtime port discovery returning 30001/40001/50001/55001
- **G− (before B):** containers.run environment is {'port':'30001','PYTHONUNBUFFERED':1,'VSCODE_PORT':'40001'}, no PIP_BREAK_SYSTEM_PACKAGES, no entrypoint kwarg, network_mode None
- **G+ (after B):** environment has PYTHONUNBUFFERED='1' (string vs int 1) and extra PIP_BREAK_SYSTEM_PACKAGES='1'; entrypoint=[] is also passed
- **First verifier (DeepSeek, high):** regression. The test consistently pins the pre-B default environment and fails on Gplus because B added PIP_BREAK_SYSTEM_PACKAGES and changed PYTHONUNBUFFERED from int 1 to '1' (and added entrypoint=[]). Those environment changes are not stated, tested, or commented in B, so this is an unintended runtime-container behaviour change on the default path.
- **Second reviewer (DeepSeek, max):** **not_regression**; sound=False, input=realistic, intent=unclear. The test fails on a harmless int-to-string normalization of PYTHONUNBUFFERED, an additive PIP_BREAK_SYSTEM_PACKAGES env var, and an explicitly commented entrypoint=[] override. No previously working user-visible behavior is shown broken by this default-config snapshot, so it over-specifies the pre-B mock payload rather than detecting a regression.
  - intent evidence: B explicitly comments the entrypoint change at openhands/runtime/impl/docker/docker_runtime.py:297-298 ('Override the default \'bash\' entrypoint because the command is a binary.'), but B's title/description/tests/comments never state the PIP_BREAK_SYSTEM_PACKAGES addition or the PYTHONUNBUFFERED 1 -> '1' normalization (B.patch:95-105).

**Your decision:** Not a regression

## 24. OpenHands/OpenHands#B7691 (OpenHands)

- **Test:** test_init_container_environment_host_network_debug_and_startup_vars
- **Input:** AppConfig with debug=True, sandbox.use_host_network=True, runtime_startup_env_vars={'CUSTOM_STARTUP_VAR':'custom-value','SECOND_VAR':'2'}
- **G− (before B):** host network_mode with ports None; environment includes PYTHONUNBUFFERED=1 (int), DEBUG='true', both startup vars, and no PIP_BREAK_SYSTEM_PACKAGES; no entrypoint kwarg
- **G+ (after B):** environment has PYTHONUNBUFFERED='1', extra PIP_BREAK_SYSTEM_PACKAGES='1'; entrypoint=[] passed
- **First verifier (DeepSeek, high):** regression. The test reproduces identically on both runs and fails on Gplus for the added/changed environment entries and entrypoint kwarg. The host-network/debug/startup-env input is a normal documented configuration path, and B does not state or test these environment changes.
- **Second reviewer (DeepSeek, max):** **not_regression**; sound=False, input=realistic, intent=unclear. This duplicates the default-config failure under host-network/debug/startup-env settings and fails for the same non-breaking snapshot differences: int-vs-string PYTHONUNBUFFERED, an extra env var, and an intentionally commented entrypoint override. The test pins incidental call-argument representation, not a regression in runtime behavior.
  - intent evidence: B's added comment at openhands/runtime/impl/docker/docker_runtime.py:297-298 states the entrypoint override is deliberate, but nothing in B's title/description/tests/comments states the PIP_BREAK_SYSTEM_PACKAGES addition or the PYTHONUNBUFFERED string normalization (B.patch:95-105).

**Your decision:** Not a regression

## 25. QwenLM/qwen-code#B16540 (Qwen Code)

- **Test:** preserves safety text when an unresolved payload has an argv suffix
- **Input:** normalizeMonitorCommand("sh -c $TERM 'echo run'")
- **G− (before B):** safetyCommand keeps the original payload plus argv suffix text "$TERM 'echo run'" (not a duplicated decoded copy), while analysisCommand is '$TERM' and spawnCommand is "sh -c $TERM 'echo run'".
- **G+ (after B):** Gplus changes safetyCommand to "$TERM 'echo run' echo run": normalizeMonitorCommand appends unresolvedWrapperAlternatePayload (the decoded next word 'echo run') even though normalizedInnerArgsSuffix already contains the same argv suffix.
- **First verifier (DeepSeek, high):** regression. Gplus deterministically produces `sh -c $TERM 'echo run'` => safetyCommand "$TERM 'echo run' echo run" instead of Gminus's "$TERM 'echo run'". The duplicate arises because alternatePayload is appended even though the same argv suffix is already included in safetyParts; this side effect is not described or tested by B.
- **Second reviewer (DeepSeek, max):** **not_regression**; sound=True, input=realistic, intent=intended. The change is the explicit R7-9 hardening B added: for an unresolvable -c payload, normalizeMonitorCommand intentionally appends the following (resolved) word to the safety surface. The test faults the duplicate-looking `$TERM 'echo run' echo run` output, but that second copy is exactly the intentionally appended alternate script word, not an unmentioned side effect. Per the intent rule this is intended behaviour, so it is not a regression.
  - intent evidence: Gplus/packages/core/src/utils/shell-utils.ts:2091-2098: 'An unresolvable payload keeps the WHOLE wrapper as the safety surface: appending the following word surfaces the script bash may run...' and the new helper at:1053-1058 says the NEXT word after an unresolvable -c payload 'is a script bash can run. Returns that word's quote-removed text'. B deliberately appends the resolved next word (`echo run`) for this kind of input, even though the quoted argv suffix is also retained.

**Your decision:** Not a regression

## 26. QwenLM/qwen-code#B2344 (Qwen Code)

- **Test:** WriteFileTool modify-context getCurrentContent treats an unreadable existing file as empty
- **Input:** Existing file whose FileSystemService.readTextFile rejects with EACCES 'Permission denied'; getModifiedContext().getCurrentContent/getProposedContent
- **G− (before B):** getCurrentContent resolves to '' (getCorrectedFileContent swallowed the read error); getProposedContent resolves to proposed content 'new'
- **G+ (after B):** Gplus getCurrentContent rejects with Error: Permission denied (code EACCES) instead of resolving ''; getProposedContent still returns 'new'
- **First verifier (DeepSeek, high):** regression. The test passes twice on Gminus and fails twice on Gplus because Gminus's getCorrectedFileContent returned originalContent '' for unreadable files while Gplus's getCurrentContent rethrows EACCES. The input (an existing file that fails to read with a permission error) is reachable from real filesystem/ACP backends through the ModifyWithEditor path. B's interface refactor description and its changed tests do not cover or assert this error-propagation change, so the behaviour difference is an unintended regression.
- **Second reviewer (DeepSeek, max):** **not_regression** (flagged for a human); sound=True, input=plausible, intent=unclear. Not a confirmed regression: throwing EACCES is a real public-API behaviour change with unclear stated intent, but the only in-repo callers (ModifyWithEditor / inline modify) cannot normally run for an unreadable WriteFile target because shouldConfirmExecute returns false on read errors and the scheduler schedules execution without confirmation. The pre-B resolve('') was an incidental error-swallowing fallback on an unreachable path, not a working user-facing capability; only a race or direct API consumer could observe the change.
  - intent evidence: B's only description is the title 'Refactors FileSystemService interface to use ACP-aligned request/response objects' (case.md:14; body not collected). B.patch removes getCorrectedFileContent and its permission-error unit test (B.patch:1068-1130, 1266-1305) and adds no test or comment stating that getCurrentContent should now throw on EACCES. The new explicit `if (!isNodeError(err) || err.code !== 'ENOENT') throw err;` (Gplus write-file.ts:431-433) mirrors EditTool's existing ENOENT-only catch and looks like a deliberate error-propagation choice, so it is not clear whether the change was an unintended side effect.

**Your decision:** Not a regression

## 27. QwenLM/qwen-code#B2344 (Qwen Code)

- **Test:** EditTool creates new files with configured BOM and reports missing-file and modify-context behaviour
- **Input:** Non-existent nested file created via EditTool with old_string '' and default encoding UTF8_BOM; non-existent file edited with old_string 'x'; modify context on missing file with old_string '' new_string 'abc'
- **G− (before B):** Creation returns 'Created new file: <path> with provided content.' and writes EF BB BF + 'created content'; missing edit returns FILE_NOT_FOUND 'File not found: <path>'; getCurrentContent on missing file rejects ENOENT (missing await in Gminus); getProposedContent resolves ''
- **G+ (after B):** Gplus EditTool modify-context getCurrentContent resolves to '' on the missing file instead of rejecting with ENOENT (earlier assertions on creation/missing edit/missing getProposedContent pass)
- **First verifier (DeepSeek, high):** regression. The test is deterministic: Gminus rejects with ENOENT twice and Gplus resolves '' twice. The missing-file EditTool modify-context path is a real user-reachable path for new-file edits with ModifyWithEditor, and the PR's stated refactor description, changed tests, and comments do not cover this behavioural change, so it is an unintended regression.
- **Second reviewer (DeepSeek, max):** **not_regression**; sound=False, input=realistic, intent=unintended. Not a confirmed regression: the earlier assertions (BOM creation, FILE_NOT_FOUND for missing-file edit, missing-file getProposedContent) pass on both sides, and the only discriminating assertion demands that Gminus's missing-await bug reject with ENOENT. Gplus resolves '' as the code's try/catch always intended, actually improving the realistic ModifyWithEditor flow for creating a new file; a test that encodes a pre-existing bug is not a sound regression.
  - intent evidence: B's only description is the FileSystemService interface refactor title (case.md:14; body not collected). B.patch rewrites EditTool.getModifyContext (B.patch:994-1050) but has no edit.test.ts hunk, no added test, and no comment stating a change to missing-file modify-context semantics; the awaited read + fileExists guard in Gplus edit.ts:599-612 restores the catch's evident intent rather than documenting a new behaviour.

**Your decision:** Not a regression

## 28. QwenLM/qwen-code#B2344 (Qwen Code)

- **Test:** processSingleFileContent paginates, char-truncates, and reports out-of-range offsets as before
- **Input:** 20-line page.txt read with offset=5 limit=5; 3-line long.txt with a 2500-char line read with defaults; 20-line page.txt read with offset=30 limit=2
- **G− (before B):** Pagination llmContent lines 6-10, returnDisplay 'Read lines 6-10 of 20 from page.txt', linesShown [6,10]; long line truncated and display 'Read lines 1-2 of 3 from long.txt (truncated)'; beyond-EOF gives llmContent '', returnDisplay 'Read lines 21-20 of 20 from page.txt', isTruncated true, linesShown [21,20]
- **G+ (after B):** For offset=30 limit=2 on a 20-line file Gplus returns returnDisplay 'Read lines 31-31 of 20 from page.txt' (linesShown [31,31]) instead of 'Read lines 21-20 of 20 from page.txt' (earlier pagination/truncation assertions pass)
- **First verifier (DeepSeek, high):** regression. Gminus consistently reports 'Read lines 21-20 of 20' and Gplus consistently reports 'Read lines 31-31 of 20' for the same out-of-range request. The input is realistic because offset is an unbounded model-supplied schema field only checked for non-negativity, and B's description and tests do not cover the display/range change, which even yields an inverted range.
- **Second reviewer (DeepSeek, max):** **not_regression**; sound=False, input=realistic, intent=unintended. Not a confirmed regression: although the offset-beyond-EOF path is realistic and the display change is an unintended refactor side effect, neither side handled this boundary correctly (Gminus reported the impossible inverted range 21-20; Gplus reports 31-31 of 20), and the returned content is empty in both. No meaningful working behaviour was lost - the test merely preserves a pre-existing boundary-reporting bug - so it is not a sound candidate for a confirmed regression.
  - intent evidence: case.md:14 describes B only as an ACP-aligned FileSystemService interface refactor; no description, test, or comment mentions changing out-of-range read reporting. B.patch switches processSingleFileContent to readTextFile and drops actualStartLine clamping from the display computation, replacing actualStartLine+1 with startLine+1 and computing actualEndLine = startLine + linesIncluded (B.patch:1677-1737; Gplus fileUtils.ts:638-659); the fileUtils.test.ts hunk only adjusts mock setup for read errors (B.patch:1613-1620).

**Your decision:** Not a regression

## 29. QwenLM/qwen-code#B3707 (Qwen Code)

- **Test:** ModelRegistry edited resolution paths > returns the provided generationConfig object by reference from getModel
- **Input:** new ModelRegistry({openai:[{id:'custom-model', name:'Custom', generationConfig: inputGenerationConfig}]}); getModel(AuthType.USE_OPENAI, 'custom-model') compared to inputGenerationConfig
- **G− (before B):** resolved.generationConfig is the exact same object reference as the provided generationConfig ({samplingParams:{temperature:0.2}})
- **G+ (after B):** Gplus shallow-clones generationConfig and adds modalities:{}, so resolved.generationConfig !== inputGenerationConfig; Gminus returns the input object by reference.
- **First verifier (DeepSeek, high):** regression. The test is deterministic: it passes twice on Gminus and fails twice on Gplus because B now shallow-clones generationConfig before filling modalities. The input is a realistic settings-derived generationConfig, and B's description/tests cover the new modalities values but not the loss of reference identity. The reference-return change is therefore an unintended, realistic behavioral regression.
- **Second reviewer (DeepSeek, max):** **not_regression**; sound=False, input=realistic, intent=unintended. The test asserts only that getModel returns the caller's generationConfig object by reference, an aliasing implementation detail; the returned config's contents are unchanged apart from the intended auto-fill of modalities, and every in-repo caller reads fields without mutating or comparing the returned object. Shallow-cloning also protects the caller's settings object from being mutated when modalities is filled. No user-observable behaviour that worked before B is broken, so this is not a regression.
  - intent evidence: B.patch:1257-1264 changes resolveModelConfig to shallow-clone generationConfig `{ ...(config.generationConfig ?? {}) }` and adds modalities, with comment only about auto-filling modalities ("Auto-fill modalities from the model name when the provider didn't set them explicitly"). The tests B adds (B.patch:1179-1232) assert modalities with toEqual only; neither case.md's PR title (line 14) nor B's comments/tests state that the provided generationConfig is returned by a different reference. The identity change is an unmentioned side effect of implementing the modalities auto-fill on a copy.

**Your decision:** Not a regression

## 30. QwenLM/qwen-code#B4124 (Qwen Code)

- **Test:** builds the subagent id from the agent name and a lowercase base36 suffix derived from Math.random
- **Input:** new AgentCore('review-agent', ..., {max_turns: 1}) with Math.random mocked to 0.123456789
- **G− (before B):** subagentId equals 'review-agent-4fzzzx' (name + Math.random base36 slice(2,8), 6 chars) and Math.random was called
- **G+ (after B):** Gplus produced 'review-agent-b2102a73' (8 hex chars from randomUUID, ignoring Math.random)
- **First verifier (DeepSeek, high):** regression. The behavior reproduces consistently: Gplus ignores Math.random and emits an 8-character hex UUID suffix instead of the previous base36 suffix. Subagent creation is a real code path, and B neither described nor tested this internal change, so it is an unintended behavioral regression bundled into the PR.
- **Second reviewer (DeepSeek, max):** **not_regression**; sound=False, input=realistic, intent=unintended. The only difference is an internal random id suffix switching from base36 Math.random to hex randomUUID; subagentId is an opaque identifier whose format is not relied upon anywhere (promptId splitting, log filename sanitization, and event consumers accept both). The test fails because it asserts the old implementation detail and mocks Math.random, not because any observable behaviour broke. Users lose nothing: ids remain unique and are still embedded and parsed correctly.
  - intent evidence: B.patch:773-782 explicitly replaces Math.random().toString(36).slice(2, 8) with randomUUID().replace(/-/g, '').slice(0, 8), but B's title/docs/tests/comments (case.md:13-15; B.patch added tests cover /status paths, log context and createNonInteractivePromptId) never state or test this id-generation change; it is an unnamed side change.

**Your decision:** Not a regression

## 31. QwenLM/qwen-code#B4716 (Qwen Code)

- **Test:** LSP stdin error emits uncaught error on Gminus connection setup
- **Input:** fake spawned LSP process with EventEmitter stdin, call stdin.emit('error', new Error('EPIPE')) after createStdioConnection resolves
- **G− (before B):** Gminus has no stdin error listener so emitting 'error' throws 'EPIPE'
- **G+ (after B):** Gplus attaches stdin.on('error') that logs a warning and ends the connection, so emit does not throw
- **First verifier (DeepSeek, high):** regression. On Gminus, an emitted stdin 'error' event has no listener and throws as an uncaught error; Gplus attaches a listener that logs and ends the connection, so the exception disappears. The input is a realistic EPIPE-style child-process condition and the change is not covered by B's description or tests.
- **Second reviewer (DeepSeek, max):** **not_regression**; sound=False, input=realistic, intent=unintended. The only change on this input is that Gminus let a stdin 'error' event escape as an uncaught exception, whereas Gplus logs a warning and ends the LSP connection. Treating the removal of an uncaught crash as a regression would invert the definition: no working behavior was lost, and Gplus's handling is strictly safer. The test is unsound as a preservation test because it asserts the crash itself should persist.
  - intent evidence: B's description discusses only browser launch commands and B adds no test or comment for the LSP stdin listener; the only evidence is the deliberate handler added in B.patch at LspConnectionFactory.ts:330-333 ('processInstance.stdin.on('error', ...)'), which does not mention the behavior in the PR description.

**Your decision:** Not a regression

## 32. QwenLM/qwen-code#B4893 (Qwen Code)

- **Test:** GeminiClient.microcompactIdleHistory / FileReadCache disarm > emits the zero-file disarm debug log when no file read was evicted
- **Input:** 6 run_shell_command results, 90m idle gap, debugLogger.debug captured
- **G− (before B):** Emits debug log text '[FILE_READ_CACHE] disarmed fast-path for 0 file(s) after microcompaction'
- **G+ (after B):** Gplus emits no '[FILE_READ_CACHE] disarmed fast-path for 0 file(s) after microcompaction' debug log: the new early return in disarmFileReadCacheAfterEviction skips the zero-path branch (assertion expected true, received false)
- **First verifier (DeepSeek, high):** regression. The test passes twice on Gminus and fails twice on Gplus with the same assertion failure because B's new early return in disarmFileReadCacheAfterEviction skips the zero-file 'disarmed fast-path' debug log. The input is produced by a common real path: idle microcompaction clearing only non-file compactable tools such as run_shell_command. B neither described nor tested this log-suppression change, so it is an unintended regression.
- **Second reviewer (DeepSeek, max):** **not_regression**; sound=False, input=realistic, intent=unintended. The test is unsound: it asserts only on an internal debug-log line that said '0 file(s)' were disarmed, a no-op diagnostic. All real behaviour for this input is identical in Gminus and Gplus (history compressed, FileReadCache untouched, microcompactIdleHistory returns true); only the spurious log line is no longer emitted because of a harmless early return. Losing a zero-count debug message is not a user-visible regression.
  - intent evidence: B.patch:698-713 introduces disarmFileReadCacheAfterEviction with the new `if (meta.evictedReadPaths.length === 0) { return; }` guard, but B's description (case.md) only announces /compress-fast and mentions stripping thinking blocks as the main risk; it never states that the idle-path zero-file debug log is removed. B's added tests (B.patch:478-614) cover tryCompressChatFast clear/surgical-disarm cases only.

**Your decision:** Not a regression

## 33. QwenLM/qwen-code#B4971 (Qwen Code)

- **Test:** retains early lines after >200 lines when finalize serializes live terminal
- **Input:** Execute a PTY command, emit 300 numbered text lines, flip isBinary to true on a later chunk so finalize uses serializeTerminalToText(headlessTerminal), then emit onExit(0); spy on Terminal.prototype.dispose
- **G− (before B):** Result output contains both early line-0 and late line-299, and Terminal.prototype.dispose is not called after natural exit
- **G+ (after B):** Gplus configures live headless terminal scrollback to 200, so finalize output lacks line-0 (starts around line-97); Gplus also disposes the headless terminal during finalize cleanup.
- **First verifier (DeepSeek, high):** regression. The early-line loss is a realistic, reproducible side effect of B's scrollback cap in the binary-detected finalize branch, which B's tests do not cover and whose added comment claims the full transcript is preserved in final replay. B did intend the terminal-disposal half of the test (asserted at B.patch:934), but the primary behavior pinned by the test, retention of early output lines, was not an intended change.
- **Second reviewer (DeepSeek, max):** **not_regression**; sound=False, input=unrealistic, intent=unintended. The test's output-retention input is not reachable through the real binary-detection logic: isBinary samples only the first 512 bytes, so the mocked true result after a 2.6KB text chunk cannot occur, and a same-difference scenario would require >224 lines packed into the first 512 bytes before a NUL. The test also pins non-disposal of the headless terminal, an internal cleanup behavior B deliberately introduced and tested (B.patch:934). Thus the candidate is unsound as a preservation test and rests on an unrealistic input, not a real regression.
  - intent evidence: B.patch:1050-1052 adds the comment 'Live PTY rendering only needs a short scrollback for interactive tailing. The full transcript is preserved separately in raw output and final replay.' and caps scrollback at 200 (B.patch:1092), without mentioning any loss of early output lines; no B test covers >200-line output before binary detection. B.patch:934 explicitly adds 'disposes PTY terminal resources on natural exit' asserting terminal disposal, so the disposeSpy half of the candidate test pins an intended change, while the early-line truncation is an unintended side effect of the scrollback cap.

**Your decision:** Not a regression

## 34. QwenLM/qwen-code#B5435 (Qwen Code)

- **Test:** preservation: loadMarketplaceConfigFromSource > preserves propagating a synchronous client.get error from fetchUrl
- **Input:** https://example.com/marketplace.json with https.get mock throwing 'socket boom' synchronously
- **G− (before B):** loadMarketplaceConfigFromSource rejects with 'socket boom'
- **G+ (after B):** Gplus resolves to null instead of rejecting (fetchUrl catches synchronous client.get errors)
- **First verifier (DeepSeek, high):** regression. The new try/catch around client.get changes a synchronous HTTPS client error from a rejected loadMarketplaceConfigFromSource promise (Gminus) to a silent null (Gplus). A realistic trigger is a malformed GITHUB_TOKEN containing a newline, which makes Node throw ERR_INVALID_CHAR synchronously from https.get. B neither described nor tested this error-handling change, and it makes addSource report a misleading 'No marketplace found' error instead of the real cause.
- **Second reviewer (DeepSeek, max):** **confirmed_regression** (flagged for a human); sound=True, input=realistic, intent=unintended. Gminus rejects loadMarketplaceConfigFromSource when https.get throws synchronously, while Gplus catches the throw in fetchUrl and resolves null (or falls back to the raw URL), turning a specific error into a misleading marketplace-not-found/single-extension result. This is reachable for owner/repo sources with a malformed GITHUB_TOKEN, but the first reviewer's cited example.com URL does not itself carry the token header, so a human should confirm the corrected trigger path.
  - intent evidence: B's description only says it accepts uppercase schemes and reuses the shared clientForUrl helper ('instead of carrying duplicate client-selection logic'); B.patch adds no test and no comment for swallowing synchronous client.get errors, and the new try/catch at marketplace.ts:190-195 is unmentioned.

**Your decision:** Not a regression

## 35. QwenLM/qwen-code#B5435 (Qwen Code)

- **Test:** preservation: npm URL client selection and errors > preserves the unsupported npm registry protocol error message
- **Input:** downloadFromNpmRegistry with registryUrl ftp://registry.example.com
- **G− (before B):** rejects with message 'Unsupported npm registry URL protocol: ftp:'
- **G+ (after B):** Gplus rejects with 'Unsupported URL protocol: ftp:' instead of 'Unsupported npm registry URL protocol: ftp:'
- **First verifier (DeepSeek, high):** regression. The only difference on Gplus is the error message text: 'Unsupported URL protocol: ftp:' instead of 'Unsupported npm registry URL protocol: ftp:'. User-configurable registry URLs (CLI --registry or .npmrc) can supply non-http(s) schemes, so the path is reachable. B did not state or test this message change, so it is an unintended regression in user-facing error text.
- **Second reviewer (DeepSeek, max):** **confirmed_regression** (flagged for a human); sound=True, input=realistic, intent=unintended. Gminus rejects an unsupported npm registry protocol with 'Unsupported npm registry URL protocol: ftp:', while Gplus throws the shorter generic 'Unsupported URL protocol: ftp:' from the shared helper. The path is reachable from user-configurable --registry/.npmrc values, and B neither stated nor tested this user-facing diagnostic change, although the impact is limited to error wording.
  - intent evidence: B's description says only that marketplace and npm 'choose http.get vs https.get from one parsed-URL protocol helper instead of carrying duplicate client-selection logic'; neither the description, B's added tests, nor any comment states that the npm-specific error text changes. The generic message in http-client.ts:20 is an unmentioned side effect of moving the helper.

**Your decision:** Not a regression

## 36. QwenLM/qwen-code#B6029 (Qwen Code)

- **Test:** path resolution preservation > getDirPathCompletions resolution > returns no completions for an unexpanded %userprofile% directory path
- **Input:** getDirPathCompletions('%USERPROFILE%/')
- **G− (before B):** Gminus does not expand %USERPROFILE% in completions; the non-existent relative directory yields an empty completion list
- **G+ (after B):** Gplus returned home-directory completions: [{isDirectory:true, value:'/Users/.../home/Documents/'}, {isDirectory:true, value:'/Users/.../home/Library/'}] instead of []
- **First verifier (DeepSeek, high):** regression. The test reproduces consistently: Gminus leaves '%USERPROFILE%/' unexpanded so readdirSync fails and returns [], while Gplus expands it to the home directory and returns home-directory completions. '%USERPROFILE%/' is a realistic completion prefix for a user typing a Windows home path. B's description and tests only cover tilde expansion/completion and never assert or mention %USERPROFILE% completion, so this expansion in completion is an unintended side effect of switching to expandHomeDir.
- **Second reviewer (DeepSeek, max):** **not_regression**; sound=False, input=realistic, intent=unintended. Gminus returned [] only because it failed to expand %USERPROFILE% in completion, so readdirSync looked for a literal relative directory named '%USERPROFILE%' and failed; that is an absence of support, not a working behaviour. Gplus expands the prefix consistently with the /directory add action's existing expandHomeDir call and offers real home-directory completions, which is a strict improvement and matches how `~/` completion already works. The preservation test therefore encodes an old gap/accidental outcome rather than a regression.
  - intent evidence: B's description only discusses Windows-style tilde `~\` expansion; its added completion test is only for `~\` (Gplus/packages/cli/src/ui/commands/directoryCommand.test.tsx:509-534). B's new %USERPROFILE% forward-slash tests target expandHomeDir, not getDirPathCompletions (Gplus/packages/core/src/utils/paths.test.ts:993-1005), and the switch to expandHomeDir in getPathCompletions (Gplus/packages/cli/src/ui/commands/directoryCommand.tsx:78) has no comment about %USERPROFILE% completion.

**Your decision:** Not a regression

## 37. QwenLM/qwen-code#B6234 (Qwen Code)

- **Test:** preserves recovery info log wording on the escalation path
- **Input:** model gemini-pro; MAX_TOKENS -> MAX_TOKENS -> STOP, inspect debugLogger.info messages
- **G− (before B):** debugLogger.info emits 'Output still truncated after escalation. Recovery attempt 1/3.'
- **G+ (after B):** Gplus emits 'Output still truncated after max_tokens handling. Recovery attempt 1/3.' instead of 'Output still truncated after escalation. Recovery attempt 1/3.'
- **First verifier (DeepSeek, high):** regression. The test reproduces deterministically: it passes twice on Gminus and fails twice on Gplus because B reworded the debug info log emitted on the normal escalation-then-recovery path from 'after escalation' to 'after max_tokens handling'. The input is a realistic truncated-response flow for a low-output model, and B neither stated nor tested this log-text change, which was incidental to refactoring the shared recovery block.
- **Second reviewer (DeepSeek, max):** **not_regression**; sound=False, input=realistic, intent=unintended. The asserted behaviour is only the exact wording of an internal INFO debug-log message intercepted through a mocked logger, which is disabled by default and carries no functional contract. Changing 'after escalation' to 'after max_tokens handling' reflects the generalized shared recovery path and breaks no user-facing behaviour. The flow is realistic, but the test is unsound as a regression signal.
  - intent evidence: B.patch rewrites the message at geminiChat.ts from 'Output still truncated after escalation. ' to 'Output still truncated after max_tokens handling. ' because the recovery block is now shared, but B's body only discusses skipping no-op escalation retries for high-output models ('skips the max_tokens escalation retry when the model's effective initial output limit is already at or above the escalated limit') and its added test asserts retry events/call counts/history, not log text; B's new comment mentions sharing recovery with the no-escalation path but not changing log wording on the escalation path.

**Your decision:** Not a regression

## 38. QwenLM/qwen-code#B684 (Qwen Code)

- **Test:** performTokenRefresh: missing refresh token rejects NO_REFRESH_TOKEN and logs Gminus console.debug message
- **Input:** Expired client credentials with refresh_token undefined; fs.stat ENOENT; getValidCredentials called
- **G− (before B):** Rejects with TokenManagerError NO_REFRESH_TOKEN message 'No refresh token available for token refresh' and console.debug called with 'create a NO_REFRESH_TOKEN error'
- **G+ (after B):** Gplus rejects with same error but console.debug was not called (Number of calls: 0; line is commented out)
- **First verifier (DeepSeek, high):** regression. The NO_REFRESH_TOKEN error itself is unchanged, but the debug log emitted on that error path was removed by B. The removal is not described or tested by B, and the input is a reachable credential state.
- **Second reviewer (DeepSeek, max):** **not_regression**; sound=False, input=realistic, intent=unintended. The error and fallback path are identical before and after B. The only lost 'behaviour' is an internal console.debug diagnostic string that normal CLI usage does not display, so the test is unsound as a regression signal.
  - intent evidence: B.patch comments out the line at sharedTokenManager.ts:471 (// console.debug('create a NO_REFRESH_TOKEN error')); B's title and its added test say nothing about removing this log, though the edit is deliberate.

**Your decision:** Not a regression

## 39. QwenLM/qwen-code#B684 (Qwen Code)

- **Test:** authWithQwenDeviceFlow: pending poll writes "." to process.stdout before success
- **Input:** No cached credentials; device authorization succeeds, first poll returns pending, second poll returns token; browser launch suppressed; fake timers advance 2000ms
- **G− (before B):** Returns QwenOAuth2Client, 3 fetch calls total, process.stdout.write called once with '.' for the pending poll
- **G+ (after B):** Gplus stdout write calls filtered for '.' had length 0 (process.stdout.write('.') was removed)
- **First verifier (DeepSeek, high):** regression. B removes the progress dot written to stdout on each pending poll, changing observable CLI output. B's description and added tests do not cover this removal, while the pending-poll scenario is the normal OAuth device flow.
- **Second reviewer (DeepSeek, max):** **confirmed_regression** (flagged for a human); sound=True, input=realistic, intent=unintended. B deletes a real user-visible stdout progress dot emitted on every pending device-flow poll, a standard path reached for Qwen OAuth login. B's title mentions an auth hang in Zed (where stdout is the ACP stream), so a human should confirm whether the global removal of progress output was intended for all CLI callers, but B's text does not state this specific change.
  - intent evidence: B.patch deletes the process.stdout.write('.') line (Gminus/packages/core/src/qwen/qwenOAuth2.ts:715), but B's title only says 'fix: auth hang when select qwen-oauth in Zed' and neither its added test nor comments mention removing progress output; B does not state this behaviour change for pending polls.

**Your decision:** Not a regression

## 40. QwenLM/qwen-code#B7701 (Qwen Code)

- **Test:** copyCommand still selects a multi-character expression whose closing dollar follows a doubled backslash
- **Input:** History text 'Formula $a\\$ and $b+c$'; /copy inline-latex 1 and 2
- **G− (before B):** Expression 1 is 'a\\' (the text between $...$ where closing $ follows two backslashes) and expression 2 is 'b+c'
- **G+ (after B):** Gplus skipped the first expression entirely: inline-latex 1 copied 'b+c' instead of 'a\\', because (?<!\\) before the closing dollar rejects any backslash, including a doubled one
- **First verifier (DeepSeek, high):** regression. Both Gminus runs pass and both Gplus runs fail with the same assertion: expression 1 becomes 'b+c' instead of 'a\\', because the new closing-delimiter lookbehind rejects a '$' preceded by two backslashes. copyCommand parses arbitrary model history text, so such Markdown/LaTeX input is realistic. B's description and tests only target a single escaped dollar ('$x\\$'), not an escaped backslash before an unescaped '$', so the change is unintended.
- **Second reviewer (DeepSeek, max):** **not_regression**; sound=True, input=plausible, intent=unintended. The test is sound and the new lookbehind does unintentionally ignore backslash parity, dropping an inline span whose content ends in a doubled backslash and shifting /copy inline-latex numbering. But the only trigger is malformed LaTeX (a trailing '\\\\' line break immediately before the closing '$', e.g. '$a\\\\$'); every realistic use of '\\\\' (matrix/aligned rows) has a following term or \end{...} before the closing '$', and no caller, doc or test produces this shape (the first reviewer's doc evidence is inaccurate). Before B the old regex accepted it and displayed 'a\\\\' with delimiters stripped, which was an accidental false positive rather than behavior users rely on, so real usage does not reach a meaningful loss; the parity flaw is real but low-priority, not a confirmed regression.
  - intent evidence: B's PR body says only 'keeps escaped dollars ... literal' and B's added test 'rejects formulas whose closing dollar is escaped' (B.patch:355-358, inline-math.test.ts:28-31) covers only single-backslash escapes 'A $x\\$ B' and 'Total $a b\\$ end'. The new pattern in Gplus/packages/cli/src/ui/utils/inline-math.ts:9 uses '(?<!\\\\)\\$' with no parity handling, and no description, test or comment mentions an even run of backslashes before '$'; the dropped '\\\\$' case is an unstated side effect of the escaped-dollar lookbehind.

**Your decision:** Confirm as regression

## 41. QwenLM/qwen-code#B7741 (Qwen Code)

- **Test:** findInlineMathExpressions ignores a formula opener inside an inline code span even when its closer is outside
- **Input:** `$x`$
- **G− (before B):** Returns ['x`'] (the opener inside the code span was previously matched because the math span extended past the code span)
- **G+ (after B):** Gplus returns [] instead of ['x`'] (AssertionError: expected [] to deeply equal [ 'x`' ])
- **First verifier (DeepSeek, high):** regression. The test passes consistently on Gminus and fails consistently on Gplus because the rewrite from regex-with-codeRanges filtering to mergeInlineMathMatches gives code-span markup precedence and suppresses a math opener inside a code span even when its closer lies outside. This precedence change is not mentioned or tested in B and is a side effect of the token-merging rewrite. Note the test title says 'ignores' while its assertion actually pins the old Gminus behavior of returning ['x`']; in Gplus the result [] is arguably more consistent with the renderer, but it is still an undocumented, unintended behavioral change.
- **Second reviewer (DeepSeek, max):** **not_regression** (flagged for a human); sound=False, input=realistic, intent=unintended. The old result ['x`'] is not working behaviour: it is a malformed math span that starts inside an inline code span, crosses its closing backtick, and is never rendered as math by any other consumer; the test's own title describes the Gplus behaviour (ignoring the opener). Gplus's [] aligns /copy inline-latex with the renderer, table renderer, and width measurement, so this unintended side effect of the rewrite removes a pre-existing bug rather than breaking a working feature. A human may still want to confirm that dropping this pre-existing quirk is acceptable.
  - intent evidence: case.md B body says only 'Escaped dollars can now appear inside formulas or immediately beside a formula boundary... Rendering, table rendering, `/copy inline-latex`, table splitting, and rendered-width measurement continue to share the same recognition result. The existing 1024-character bound and the currency, shell-variable, adjacent-span, and exact-backtick guards remain in place.' B.patch adds tests only for escaped-dollar/backslash-parity cases (inline-math.test.ts) and leaves the code-span test unchanged; neither B's description, tests, nor comments mention changing precedence between a code span and a math opener inside it. The change is a side effect of replacing the codeRanges filter with mergeInlineMathMatches (Gplus packages/cli/src/ui/utils/inline-math.ts:154-164).

**Your decision:** Not a regression

## 42. QwenLM/qwen-code#B9962 (Qwen Code)

- **Test:** rejects a hung task with the pre-B hung-server timeout message
- **Input:** A never-resolving promise passed to runWithTimeout(pending, 100, 'pre-b-label') with fake timers advanced by 150ms.
- **G− (before B):** The rejection is an Error whose message is exactly 'Timed out after 100ms: pre-b-label. The MCP server may be hung; pool will roll back the spawn/restart and free its budget slot.'
- **G+ (after B):** Gplus rejects with 'Timed out after 100ms: pre-b-label. The MCP server may be hung.' (the rollback clause was removed from the shared suffix and moved into individual pool labels).
- **First verifier (DeepSeek, high):** regression. The test reproduces consistently: it passes twice on Gminus and fails twice on Gplus with exactly the shortened message. The input (a hung MCP operation hitting runWithTimeout) is a normal production path. B shortened the shared timeout message as a side effect of reusing runWithTimeout for terminateSession, without stating or testing the wording change, so the preservation assertion catches an unintended user-visible message regression.
- **Second reviewer (DeepSeek, max):** **not_regression**; sound=False, input=realistic, intent=unintended. The failing assertion is exact-string coupling to diagnostic prose, not to a behaviour that broke: the helper still rejects with an Error naming the timeout and label, and the removed pool-rollback clause was never valid for generic callers such as the `qwen mcp list` connection test. B deliberately relocated the pool rollback text into the three pool labels (preserving it for pool paths) so the shared suffix is accurate for its new non-pool caller, terminateSession. No production code parses the old suffix, so users lose no capability or information.
  - intent evidence: case.md:16 never mentions changing timeout-message wording. B.patch:1466-1468 shortens the shared suffix and B.patch:1480-1482,1947-1949,1957-1959 move the rollback clause into the pool labels, but no description sentence, added comment or test in B.patch states the wording change.

**Your decision:** Not a regression

## 43. QwenLM/qwen-code#B9962 (Qwen Code)

- **Test:** pooled and unpooled spawn timeouts keep the pre-B labels
- **Input:** McpTransportPool.acquire for 'srv-pooled' (pooled stdio) and for 'srv-unpooled' with pooledTransports disabled; MCP client connect hangs and fake timers advance 200ms with discoveryTimeoutMs=100.
- **G− (before B):** Both acquire promises reject with errors matching '^Timed out after 100ms: pool spawn for srv-pooled::<id>. The MCP server may be hung; pool will roll back the spawn/restart and free its budget slot.$' and '^Timed out after 100ms: unpooled spawn for srv-unpooled::<id>. The MCP server may be hung; pool will roll back the spawn/restart and free its budget slot.$' respectively.
- **G+ (after B):** Gplus rejects with label 'pool spawn for srv-pooled::<id> (pool will roll back the spawn and free its budget slot). The MCP server may be hung.' (and the analogous unpooled spawn label), moving the rollback wording into the label and shortening the shared suffix.
- **First verifier (DeepSeek, high):** regression. Both runs pass on Gminus and fail on Gplus at the exact-message assertion for both pooled and unpooled spawn timeouts. Real callers hit these paths whenever an MCP server's connect hangs beyond discoveryTimeoutMs. The label re-wording was a silent refactor accompanying the terminateSession reuse of runWithTimeout, not described or tested by B, so it is an unintended regression.
- **Second reviewer (DeepSeek, max):** **not_regression**; sound=False, input=realistic, intent=unintended. Both acquire paths still reject with an Error that reports the timeout, entry id and the rollback/budget guidance; B only moved the pool-specific clause earlier in the sentence and shortened the shared suffix so runWithTimeout is also accurate for its new terminateSession caller. No caller parses this text (the manager catches and logs it), and the rollback behaviour itself is unchanged. The failure is caused by an over-specified golden-message test, not a broken behaviour.
  - intent evidence: case.md:16 says nothing about pool timeout labels or message wording. B.patch:1947-1949 and 1957-1959 edit the labels and B.patch:1466-1468 shortens the shared suffix, but B.patch modifies no pool test and adds no assertion or comment about these strings.

**Your decision:** Not a regression

## 44. QwenLM/qwen-code#B9962 (Qwen Code)

- **Test:** PoolEntry restart timeout result keeps the pre-B restart label and reason
- **Input:** A connected pool entry for 'srv-restart' whose MCP client connect starts hanging, then McpTransportPool.restartByName('srv-restart') with fake timers advanced 250ms and discoveryTimeoutMs=100.
- **G− (before B):** restartByName returns one result with restarted=false and a reason containing 'Timed out after 100ms: pool restart for ' and '. The MCP server may be hung; pool will roll back the spawn/restart and free its budget slot.'
- **G+ (after B):** Gplus reason is 'Timed out after 100ms: pool restart for srv-restart::<id> (pool will roll back the restart and free its budget slot). The MCP server may be hung.' — it lacks the old suffix and adds the rollback clause to the label.
- **First verifier (DeepSeek, high):** regression. The test passes twice on Gminus and fails twice on Gplus because the reason no longer contains the old shared suffix and now embeds the rollback clause in the label. Restart timeouts on a hung server are a realistic production event via restartByName. B did not state or test this user-visible reason change, so it is an unintended regression.
- **Second reviewer (DeepSeek, max):** **not_regression**; sound=False, input=realistic, intent=unintended. The restart failure path still returns restarted=false with a reason containing the timeout duration, entry id, hung-server warning and pool rollback/budget guidance; only clause order and the 'spawn/restart' -> 'restart' wording changed. That reason is diagnostic text surfaced in the ACP restart response/log, and no consumer parses the old suffix; the restart failure, sweep and rollback semantics are unchanged. The test over-specifies the pre-B sentence layout rather than a broken behaviour.
  - intent evidence: case.md:16 does not mention the restart timeout label or reason text. B.patch:1480-1482 edits the label and B.patch:1466-1468 shortens the shared suffix, with no added comment or test asserting the new restart reason.

**Your decision:** Not a regression

## 45. aaif-goose/goose#B11109 (Goose)

- **Test:** handle_response_invalid_json_error_message
- **Input:** HTTP 200 response body "not json"
- **G− (before B):** ProviderError::RequestFailed message contains "Response body is not valid JSON: error decoding response body"
- **G+ (after B):** Gplus: Request failed: Response body is not valid JSON: expected ident at line 1 column 2 (no reqwest decode wrapper / url suffix)
- **First verifier (DeepSeek, high):** regression. The test passes twice on Gminus and fails twice on Gplus because the invalid-JSON error text changes from reqwest's "error decoding response body" to serde_json's "expected ident at line 1 column 2". Real provider/proxy responses can yield a 200 with non-JSON body, and the message change is an incidental side effect of B's refactor rather than described or tested by B.
- **Second reviewer (DeepSeek, max):** **not_regression**; sound=False, input=realistic, intent=unintended. The observable behaviour (invalid JSON on a 200 response yields ProviderError::RequestFailed with a clear invalid-JSON message) is preserved; only the inner diagnostic text changes because the body is now decoded with serde_json directly instead of reqwest's Response::json(). The test asserts reqwest's internal phrase "error decoding response body", so it is over-fitted to the implementation B deliberately replaced in order to enforce the 16 MiB body bound.
  - intent evidence: B's description only says it bounds non-streaming JSON responses; the new error text is introduced by B's new read_json_response_with_limit at Gplus/crates/goose-providers/src/http_status.rs:384-390, and B's added tests in http_status.rs:472-599 only cover valid, oversized, chunked and gzip bodies, never the invalid-JSON message wording.

**Your decision:** Not a regression

## 46. aaif-goose/goose#B11109 (Goose)

- **Test:** openai_nonstreaming_chat_invalid_json_error_message
- **Input:** OpenAiProvider supports_streaming=false, HTTP 200 chat completion body "not json"
- **G− (before B):** stream returns Err whose message contains "Failed to parse JSON: error decoding response body"
- **G+ (after B):** Gplus: Request failed: Response body is not valid JSON: expected ident at line 1 column 2
- **First verifier (DeepSeek, high):** regression. The test passes twice on Gminus and fails twice on Gplus because the invalid-JSON error message changes from "Failed to parse JSON: error decoding response body" to "Response body is not valid JSON: expected ident at line 1 column 2". The input is reachable via supported non-streaming provider configuration and real malformed responses, and B neither described nor tested this observable error-text change.
- **Second reviewer (DeepSeek, max):** **not_regression**; sound=False, input=realistic, intent=unintended. The non-streaming chat path still rejects invalid JSON with ProviderError::RequestFailed and gives a more specific parse error; only the wording changes as a side effect of routing the body through the bounded reader and serde_json::from_slice. No functional behaviour is broken, and the test is pinned to reqwest's internal error-display string.
  - intent evidence: B's patch replaces response.json() with read_json_response at Gplus/crates/goose-providers/src/openai.rs:819 to enforce the body size limit; its new tests (openai.rs:1598-1667) assert only acceptance of a valid response and rejection of an oversized one, and B's description/title do not mention changing the invalid-JSON error wording.

**Your decision:** Not a regression

## 47. aaif-goose/goose#B11109 (Goose)

- **Test:** openai_responses_nonstreaming_preserves_valid_and_invalid
- **Input:** OpenAiProvider supports_streaming=false, HTTP 200 /v1/responses valid output_text "hello-responses", then HTTP 200 body "not json"
- **G− (before B):** valid response yields collected text "hello-responses"; invalid JSON yields Err message containing "Failed to parse JSON: error decoding response body"
- **G+ (after B):** Gplus invalid-JSON case: Request failed: Response body is not valid JSON: expected ident at line 1 column 2
- **First verifier (DeepSeek, high):** regression. The valid-response half passes on both trees, but the invalid-JSON half passes twice on Gminus and fails twice on Gplus solely due to the changed error message ("Failed to parse JSON: error decoding response body" vs "Response body is not valid JSON: expected ident..."). The path is real and user-configurable, and the message change is an incidental refactor effect not covered by B's description or tests.
- **Second reviewer (DeepSeek, max):** **not_regression**; sound=False, input=realistic, intent=unintended. Valid non-streaming responses are still parsed and malformed ones are still rejected as ProviderError::RequestFailed; only the diagnostic string changes because serde_json now reports the parse position directly instead of reqwest wrapping it. The test fails solely on that library-internal phrasing, so this is not a functional regression.
  - intent evidence: B's patch swaps response.json() for read_json_response at Gplus/crates/goose-providers/src/openai.rs:328; B's added tests and description discuss bounding/accepting non-streaming JSON bodies, not the invalid-JSON error text.

**Your decision:** Not a regression

## 48. aaif-goose/goose#B11109 (Goose)

- **Test:** openai_compatible_nonstreaming_preserves_valid_and_invalid
- **Input:** OpenAiCompatibleProvider supports_streaming=false, HTTP 200 /chat/completions content "hello-compat", then HTTP 200 body "not json"
- **G− (before B):** valid response yields collected text "hello-compat"; invalid JSON yields Err message containing "Failed to parse JSON: error decoding response body"
- **G+ (after B):** Gplus invalid-JSON case: Request failed: Response body is not valid JSON: expected ident at line 1 column 2
- **First verifier (DeepSeek, high):** regression. The valid half passes on both trees, while the invalid-JSON assertion passes twice on Gminus and fails twice on Gplus because the error string changes from reqwest's "error decoding response body" to serde_json's "expected ident at line 1 column 2". The non-streaming compatible-provider path is real and configurable, and B's description and tests do not cover the error-message change.
- **Second reviewer (DeepSeek, max):** **not_regression**; sound=False, input=realistic, intent=unintended. The compatible-provider non-streaming path still accepts valid JSON and rejects invalid JSON with ProviderError::RequestFailed; the message prefix and detail change solely because B now reads the bounded body and parses it with serde_json directly. The test pins the old reqwest error string, which is an implementation detail rather than behaviour users lose.
  - intent evidence: B's patch replaces response.json() with read_json_response at Gplus/crates/goose-providers/src/openai_compatible.rs:130; B's new tests (openai_compatible.rs:383-453) cover acceptance and oversize rejection only, and neither B's title/body nor its tests mention the invalid-JSON message text.

**Your decision:** Not a regression

## 49. aaif-goose/goose#B12992 (Goose)

- **Test:** summon_delegate_parent_recipe_max_turns_precedes_env
- **Input:** parent session recipe settings.max_turns=12, GOOSE_SUBAGENT_MAX_TURNS=7, GOOSE_MAX_TURNS=42, delegate with instructions only
- **G− (before B):** Child session recipe.settings.max_turns is 12 from the parent recipe
- **G+ (after B):** Child recipe.settings.max_turns was 7 in Gplus instead of 12; Gplus resolve_max_turns no longer considers the parent session recipe and fell through to GOOSE_SUBAGENT_MAX_TURNS
- **First verifier (DeepSeek, high):** regression. The test passes twice on Gminus (child max_turns=12 inherited from parent recipe) and fails twice on Gplus with left: 7, right: 12. Gplus's new static resolve_max_turns(params, recipe, config) no longer receives the parent session, so it falls through to GOOSE_SUBAGENT_MAX_TURNS=7. This is a realistic recipe+delegate scenario and B neither states nor tests dropping parent recipe inheritance, so it is an unintended regression.
- **Second reviewer (DeepSeek, max):** **not_regression**; sound=True, input=realistic, intent=intended. The test passes on Gminus and fails on Gplus because B deliberately removed the parent session's recipe from the subagent max_turns lookup, replacing it with child-recipe-only precedence. B's description names 'child recipe max_turns', B's docs diff explicitly narrows recipe settings.max_turns to 'that recipe's execution' and lists 'The child recipe's settings.max_turns', and B deleted the old test that asserted parent-recipe precedence over the env var. This is an intended behavior change, not a regression.
  - intent evidence: B's PR body states the full replacement precedence: 'Replace the separate 25-turn subagent default with this precedence: 1. Explicit delegate or child recipe max_turns. 2. GOOSE_SUBAGENT_MAX_TURNS. 3. GOOSE_MAX_TURNS, otherwise 1,000.' B.patch also deliberately rewrites the docs for this exact input: documentation/docs/guides/recipes/recipe-reference.md changes 'it applies to that recipe's execution and any subagents or subrecipes it creates' to 'it applies to that recipe's execution', changes precedence item '2. Recipe `settings.max_turns`' to '2. The child recipe's `settings.max_turns`', and documentation/docs/guides/context-engineering/subagents.mdx adds the same 'child recipe's settings.max_turns' precedence list. Corroborating this, B deletes the old test test_resolve_max_turns_recipe_overrides_env_var (which asserted a parent session's recipe max_turns beats GOOSE_SUBAGENT_MAX_TURNS), replaces it with test_resolve_max_turns_precedence taking params/child recipe/config instead of session, and removes the comment about the parent session's recipe overriding max_turns. Dropping parent-session recipe inheritance is thus explicitly stated and tested-around by B, not a silent side effect.

**Your decision:** Not a regression

## 50. aaif-goose/goose#B13226 (Goose)

- **Test:** responses_error_event_preserves_request_failed_detail_text
- **Input:** Responses SSE error event data: {"type":"error","error":{"message":"boom"}} followed by [DONE]
- **G− (before B):** One Err downcasting to ProviderError::RequestFailed("Responses API error: Object {\"message\": String(\"boom\")}")
- **G+ (after B):** Gplus returns ProviderError::RequestFailed("Responses API error: {\"message\":\"boom\"}") (JSON Display instead of Rust Debug formatting in details text)
- **First verifier (DeepSeek, high):** regression. The test passes twice on Gminus and fails twice on Gplus for the same reason: the detail text changes from Rust Debug formatting 'Object {"message": String("boom")}' to JSON Display '{"message":"boom"}'. The input is directly taken from a pre-existing repository test, so it is clearly realistic. B neither stated nor tested the exact detail-string change, even though its new tests only check substrings.
- **Second reviewer (DeepSeek, max):** **not_regression**; sound=False, input=realistic, intent=unintended. The error is still surfaced as ProviderError::RequestFailed with the same 'Responses API error' prefix and the same embedded message; only the serialization of the JSON payload changed from Rust Debug to compact JSON Display, which is arguably more legible. No error classification or user-facing capability is broken, so the failure only reflects the test over-specifying an incidental Debug representation. The test is therefore unsound as a regression signal, not a confirmed regression.
  - intent evidence: Gminus used Debug formatting at Gminus/crates/goose-provider-types/src/formats/openai_responses.rs:1349-1353 ('Responses API error: {:?}'); Gplus's new helper uses Display at Gplus/crates/goose-provider-types/src/formats/openai_responses.rs:360-361 ('let details = format!("Responses API error: {error}");'). B's description and added tests (crates/goose-provider-types/tests/responses_stream_failures.rs:20-60) only assert substrings such as 'server_is_overloaded' and ServerError classification, and the pre-existing test only asserts .contains("Responses API error"); B never states a Debug-to-JSON detail-text change.

**Your decision:** Not a regression

## 51. aaif-goose/goose#B2049 (Goose)

- **Test:** cli_default_flow_with_config_present_discards_interactive_error_without_stderr_banner
- **Input:** goose binary with no subcommand, config.yaml present, stdin closed (interactive returns Err EOF)
- **G− (before B):** exit status success and stderr does not contain 'Session ended with error:'
- **G+ (after B):** stderr contains 'Session ended with error: EOF'
- **First verifier (DeepSeek, high):** regression. Gplus reliably prints 'Session ended with error: EOF' on stderr when the default interactive flow ends with stdin EOF, whereas Gminus exited cleanly without a banner. This input is reachable by ordinary CLI invocation with closed/piped stdin or Ctrl-D. The CLI behavior change is not covered by B's OpenRouter-focused description, tests, or comments, so it is an unintended regression.
- **Second reviewer (DeepSeek, max):** **confirmed_regression** (flagged for a human); sound=True, input=realistic, intent=unintended. On Gplus, exiting the default interactive flow with Ctrl-D or closed stdin now prints 'Session ended with error: EOF' to stderr, whereas Gminus exited cleanly and silently. EOF is a normal way to leave a REPL, and the CLI change is an unmentioned drive-by in an OpenRouter PR, though because B's PR body was not collected and the change is a deliberate 3-line edit, a human should check the real PR description/commit to confirm it was not documented as intentional.
  - intent evidence: B.patch:5-13 changes `let _ = session.interactive(None).await;` to print `Session ended with error: {e}` to stderr, but B's title is only 'Fix OpenRouter error handling' (body not collected), no comment explains the CLI change, and B's only test change (B.patch:69-83) is unrelated to the CLI. B never mentions changing CLI error output on null-subcommand exit.

**Your decision:** Not a regression

## 52. aaif-goose/goose#B2125 (Goose, history regression PR)

- **Test:** react-ready processes pending extension and sessions links once without refocusing the window
- **Input:** darwin pending goose://extension or goose://sessions link on existing loaded window, then react-ready IPC event twice
- **G− (before B):** first react-ready sends the matching channel once with focusCount 0 and restoreCount 0; second react-ready sends nothing
- **G+ (after B):** Gplus focusCount 1 instead of 0: react-ready re-enters handleProtocolUrl which focuses the existing window before sending
- **First verifier (DeepSeek, high):** regression. In Gplus, react-ready re-enters handleProtocolUrl, which focuses the existing window before sending (focusCount 1 vs 0 on Gminus). This refocus side effect on every react-ready is not described or tested by B and is an unintended consequence of the refactor.
- **Second reviewer (DeepSeek, max):** **not_regression** (flagged for a human); sound=False, input=plausible, intent=unintended. The only Gplus/Gminus difference in this test is an extra focus() call on a window that open-url had just focused, so the test detects a redundant mock call rather than a user-visible break. The claimed normal deep-link path cannot fire react-ready on an already-loaded existing window; it only happens after a reload or a new window mounts with a stale pending link, and even then the window could be refocused/restored, which is a minor edge side effect.
  - intent evidence: B is titled 'Mnovich/windows deep links' and B.patch only refactors react-ready to call handleProtocolUrl (B.patch:153-169); neither the patch comments nor title/tests mention focusing or restoring a window during react-ready.

**Your decision:** Not a regression

## 53. aaif-goose/goose#B5257 (Goose)

- **Test:** dynamic_task_schema_and_google_format_tools_preserved
- **Input:** create_dynamic_task_tool() input schema; Google format_tools with a synthetic 'search' tool
- **G− (before B):** Google tool output has name 'search', description 'Search tool', parameters.type 'object'; dynamic task schema contains $defs.ExecutionModeParam.enum == ['sequential','parallel'] and execution_mode.anyOf
- **G+ (after B):** Gplus changes execution_mode schema to {"type":["string","null"],...} and removes the ExecutionModeParam enum definition and anyOf reference; Google format_tools output is unchanged.
- **First verifier (DeepSeek, high):** regression. The test deterministically detects that Gplus replaces the sequential/parallel enum schema for execution_mode with an unconstrained nullable string, while the Google format_tools check is unchanged. The task factory and schema are real runtime inputs. B neither states nor tests this schema loosening, so it is an unintended regression.
- **Second reviewer (DeepSeek, max):** **confirmed_regression** (flagged for a human); sound=True, input=realistic, intent=unintended. Gplus changes the advertised dynamic_task__create_task schema from a sequential/parallel enum to an unconstrained nullable string for all providers, so models lose the valid-value constraint while runtime silently maps unknown modes to parallel. The schema is real provider-facing payload reached by every non-gemini auto-mode agent, and B never states this schema change. A human may want to confirm because the test asserts schemars' $defs/anyOf representation and the schema edit looks like a stray attempt tied to B's Gemini tool-declaration fix.
  - intent evidence: Gplus adds #[schemars(with = "Option<String>")] on CreateDynamicTaskParams::execution_mode (Gplus/crates/goose/src/agents/recipe_tools/dynamic_task_tools.rs:30), but B's description only mentions disabling subagents for gemini and prompt cleanup/fallbacks. No test, comment, or description sentence in B.patch states the execution_mode schema loosening, which affects all non-gemini providers even though the tool is removed for gemini.

**Your decision:** Not a regression

## 54. aaif-goose/goose#B5257 (Goose)

- **Test:** provider_catalog_defaults_and_known_models_preserved
- **Input:** GoogleProvider::metadata(), GOOGLE_DEFAULT_FAST_MODEL, GOOGLE_KNOWN_MODELS, OPENROUTER_DEFAULT_FAST_MODEL, OPENROUTER_KNOWN_MODELS, DATABRICKS_KNOWN_MODELS
- **G− (before B):** Google default_model='gemini-2.5-flash', GOOGLE_DEFAULT_FAST_MODEL='gemini-1.5-flash', Google known models include 'gemini-1.5-pro', OpenRouter default fast='google/gemini-flash-1.5' and known models include it, Databricks known models include 'databricks-mixtral-8x7b-instruct'
- **G+ (after B):** Gplus reports seven differences: Google default_model changed from gemini-2.5-flash to gemini-2.5-pro; GOOGLE_DEFAULT_FAST_MODEL changed from gemini-1.5-flash to gemini-2.5-flash; GOOGLE_KNOWN_MODELS and Google metadata lost gemini-1.5-pro; OPENROUTER_DEFAULT_FAST_MODEL changed from google/gemini-flash-1.5 to google/gemini-flash-2.5; OPENROUTER_KNOWN_MODELS lost google/gemini-flash-1.5; DATABRICKS_KNOWN_MODELS lost databricks-mixtral-8x7b-instruct.
- **First verifier (DeepSeek, high):** regression. The test reproducibly fails on Gplus due to changed provider defaults and removed known models. These values affect real model selection and provider metadata, so the input is realistic. The changes are not mentioned or tested by B, making them unintended scope changes per B's stated intent.
- **Second reviewer (DeepSeek, max):** **confirmed_regression** (flagged for a human); sound=True, input=realistic, intent=unintended. Gplus silently changes the Google default model from gemini-2.5-flash to gemini-2.5-pro, changes Google/OpenRouter fast-model defaults, and removes gemini-1.5-pro, google/gemini-flash-1.5 and databricks-mixtral-8x7b-instruct from advertised catalogs. These values drive real default model selection and model pickers, and B's description does not mention any catalog change. A human should confirm whether this bundled catalog update was intentional maintenance, since the added provider script references the new model names.
  - intent evidence: B.patch edits GOOGLE_DEFAULT_MODEL/GOOGLE_DEFAULT_FAST_MODEL/GOOGLE_KNOWN_MODELS (B.patch lines 693-720), OPENROUTER_DEFAULT_FAST_MODEL/OPENROUTER_KNOWN_MODELS (lines 754-766), and DATABRICKS_KNOWN_MODELS (line 457), but B's description only mentions subagents for Gemini and prompt creation/fallbacks. The added scripts/test_providers.sh merely hardcodes new model names in a manual smoke-test matrix and contains no assertion or comment about provider defaults or removed known models.

**Your decision:** Not a regression

## 55. aaif-goose/goose#B5791 (Goose)

- **Test:** test_preservation_map_http_other_status_errors
- **Input:** 413 with None and with error.message, 429 with retry_after, 500 None, 502 payload, 418 payload, 404 None and payload
- **G− (before B):** 413 None gives 'Payload is too large.'; 413 payload gives payload JSON; 429 details are Debug Option format; 5xx uses format_server_error_message; 418 and 404 use default 'Request failed with status: ...'
- **G+ (after B):** Gplus returns ContextLengthExceeded("") for 413 with no payload
- **First verifier (DeepSeek, high):** regression. It reproduces consistently and realistic HTTP error responses hit these branches. The failing assertion is the unintended 413 empty-message regression from extract_message having no fallback; the 413/429/5xx/418 rewrites are also unstated collateral. The embedded 404 assertions do target an intended change and should be split out/updated.
- **Second reviewer (DeepSeek, max):** **confirmed_regression** (flagged for a human); sound=True, input=realistic, intent=unintended. The first failing assertion is 413 with no payload: Gminus returned 'Payload is too large.' while Gplus returns ContextLengthExceeded("") because extract_message has no fallback, and the 429/5xx/418 messages are also silently reformatted. The 404 assertions in the same test target B's intended 404 handling and should be split out/updated, but the 413 and other-status behavior changes are real, unintended collateral.
  - intent evidence: The 404 assertions target B's stated scope ('Handle 404s', case.md:14; added NOT_FOUND arm B.patch:288-290), but the failing 413-with-None assertion is unintended: B silently removed the 'Payload is too large.' fallback (old Gminus utils.rs:120-127) in favor of extract_message() returning an empty string (B.patch:252-263,291), and also rewrote 429/5xx/418 messages (B.patch:317-331) with no test, comment, or description mentioning those changes; it only deletes the old tests (B.patch:405-607).

**Your decision:** Not a regression

## 56. aaif-goose/goose#B5791 (Goose)

- **Test:** test_preservation_openai_stream_bad_request_error
- **Input:** POST /v1/chat/completions responds HTTP 400 with OpenAI error JSON (message 'Invalid parameter: logit_bias')
- **G− (before B):** stream returns Err(RequestFailed('Request failed with status: 400 Bad Request')) without including response body
- **G+ (after B):** Gplus returns RequestFailed("Bad request (400): Invalid parameter: logit_bias")
- **First verifier (DeepSeek, high):** regression. Consistently passes on Gminus and fails on Gplus because the stream now surfaces 'Bad request (400): Invalid parameter: logit_bias' instead of the status-only RequestFailed. The 400 input is realistic. The behavior change to 400 error text is not stated or tested by B's 404-focused PR.
- **Second reviewer (DeepSeek, max):** **confirmed_regression** (flagged for a human); sound=True, input=realistic, intent=unintended. Gminus's OpenAI stream returned 'Request failed with status: 400 Bad Request' for any non-2xx because its status pre-check passed payload None before handle_status_openai_compat was ever reached; Gplus now parses the body and returns 'Bad request (400): Invalid parameter: logit_bias'. The input is realistic and the changed error string is an unmentioned side effect of moving handle_status into the retry closure, though the new message is more informative, so a human should confirm the old status-only string was a contract worth preserving.
  - intent evidence: case.md:14 gives only the title 'Handle 404s'. B moves handle_status_openai_compat inside the retry closure in openai.rs (B.patch:171-195) but adds no test, comment, or description stating that stream 400 errors should change from the status-only message to a body-derived 'Bad request (400): ...' message; it deletes the old error-format tests (B.patch:405-607).

**Your decision:** Not a regression

## 57. aaif-goose/goose#B5791 (Goose)

- **Test:** test_preservation_ollama_stream_bad_request_error
- **Input:** POST /v1/chat/completions responds HTTP 400 with error JSON message "model 'qwen3' not found"
- **G− (before B):** stream returns Err(RequestFailed('Request failed with status: 400 Bad Request')) based on status only (payload None)
- **G+ (after B):** Gplus returns RequestFailed("Bad request (400): model 'qwen3' not found")
- **First verifier (DeepSeek, high):** regression. Reproduces consistently: Gminus returns status-only RequestFailed while Gplus includes 'Bad request (400): model 'qwen3' not found'. The input is a normal Ollama/provider 400 error. The 400 message change is collateral and not described or tested by B.
- **Second reviewer (DeepSeek, max):** **confirmed_regression** (flagged for a human); sound=True, input=realistic, intent=unintended. Gminus's Ollama stream returned status-only 'Request failed with status: 400 Bad Request' because it passed payload None to map_http_error_to_provider_error; Gplus parses the error body and returns 'Bad request (400): model 'qwen3' not found'. The 400 JSON error input is realistic and the change is unmentioned collateral of the stream edit, though the new message is richer, so a human should confirm whether the old string needed preserving.
  - intent evidence: case.md:14 gives only the title 'Handle 404s'. B changes the ollama stream branch to call handle_status_openai_compat inside the retry closure (B.patch:151-168) without any added test, comment, or description about changing stream 400 error text, and deletes the old error-format tests (B.patch:405-607).

**Your decision:** Not a regression

## 58. aaif-goose/goose#B5791 (Goose)

- **Test:** test_preservation_anthropic_stream_bad_request_error
- **Input:** POST /v1/messages responds HTTP 400 with Anthropic error JSON message 'messages: field required'
- **G− (before B):** stream returns Err(RequestFailed('Request failed with status: 400 Bad Request. Message: messages: field required'))
- **G+ (after B):** Gplus returns RequestFailed("Bad request (400): messages: field required")
- **First verifier (DeepSeek, high):** regression. Passes twice on Gminus and fails twice on Gplus because the 400 message prefix changes from 'Request failed with status: 400 Bad Request. Message: ...' to 'Bad request (400): ...'. The Anthropic 400 response is realistic. The wording change is unstated collateral in B.
- **Second reviewer (DeepSeek, max):** **confirmed_regression** (flagged for a human); sound=True, input=realistic, intent=unintended. Gplus changes the Anthropic stream 400 error text from 'Request failed with status: 400 Bad Request. Message: messages: field required' to 'Bad request (400): messages: field required'. The input is a realistic Anthropic 400 and the prefix change is unmentioned collateral of B's error-mapping rewrite; it is a wording-only contract change, so a human may want to confirm the exact old text mattered.
  - intent evidence: case.md:14 gives only the title 'Handle 404s'. B switches Anthropic stream to handle_status_openai_compat (B.patch:14-35) and rewrites the BAD_REQUEST message format in map (B.patch:292-316), but adds no test or comment about changing the 400 prefix from 'Request failed with status: 400 Bad Request. Message: ...' to 'Bad request (400): ...'; it deletes the old error tests (B.patch:405-607).

**Your decision:** Not a regression

## 59. aaif-goose/goose#B6191 (Goose, history regression PR)

- **Test:** test_response_tool_request_id_is_eight_alphanumeric_chars
- **Input:** Google response with functionCall do_thing
- **G− (before B):** Tool request id has length 8 and consists of ASCII alphanumeric characters
- **G+ (after B):** Gplus produces UUID v4 id of length 36 with hyphens, e.g. "9342bcbc-f0b4-4599-9aad-00fe67160c8d"
- **First verifier (DeepSeek, high):** regression. The candidate confirms deterministically that Gplus changed tool request ids from 8 alphanumeric characters to UUID v4 strings (length 36 with hyphens). Function-call responses are a common real path, so every Gemini/Vertex tool call hits this change. B neither stated nor tested this id-format change, making it an unintended behavioral regression.
- **Second reviewer (DeepSeek, max):** **not_regression**; sound=False, input=realistic, intent=unintended. The test fails only because the opaque tool-request id changed from an 8-character alphanumeric token to a UUID. Nothing in the callers, UI, conversation handling, or schema depends on the id's length or alphabet; both forms work identically for correlation. This is an over-specified implementation-detail assertion, not a user-visible regression.
  - intent evidence: B's title/description only announces streaming support; B's added streaming function-call test asserts only the tool name (B.patch test_streaming_function_call), and no comment mentions changing tool-request ids. The switch from 8-char rand Alphanumeric (Gminus forms/google.rs:357-361) to Uuid::new_v4 (Gplus forms/google.rs:369) is unstated.

**Your decision:** Not a regression

## 60. aaif-goose/goose#B6210 (Goose)

- **Test:** open-url bot/recipe logging still writes the receipt and detection messages to console.log
- **Input:** goose://recipe?config=abc123
- **G− (before B):** console.log is called with '[Main] Received open-url event:', url and '[Main] Detected bot/recipe URL, creating new chat window'
- **G+ (after B):** console.log was called 0 times; Gplus sends both messages to log.info instead
- **First verifier (DeepSeek, high):** regression. The test reproduces deterministically: both messages are emitted via console.log on Gminus and via log.info on Gplus (0 console.log calls). The input is a genuine recipe deep link. B's PR description and tests do not mention moving open-url logging from console.log to electron-log (which also suppresses console transport when packaged, see ui/desktop/src/utils/logger.ts:10), so the unannounced behavioral change is unintended.
- **Second reviewer (DeepSeek, max):** **not_regression**; sound=False, input=realistic, intent=unintended. The test only pins an internal logging sink rather than user-facing behaviour, and Gplus still emits both messages via electron-log (to the log file when packaged, to console in development). Nothing users rely on is lost by routing these diagnostics through log.info, so the console.log-to-log.info swap is not a regression.
  - intent evidence: B.patch replaces the two console.log calls with log.info at main.ts:327 and :336, but B's description in case.md discusses only cold-start window creation and IPC timing, and B adds no tests or comments about logging. Per the rule, this unmentioned side edit is not stated as an intended behaviour change.

**Your decision:** Not a regression

## 61. aaif-goose/goose#B6210 (Goose)

- **Test:** a second react-ready with the same pending extension deep link sends add-extension again
- **Input:** Pending goose://extension?url=... from a cold open-url, then react-ready invoked twice from the same window
- **G− (before B):** The second react-ready sends webContents.send('add-extension', url) again because pendingDeepLink remains set in Gminus
- **G+ (after B):** Second react-ready sent no add-extension IPC (0 calls); Gplus cleared pendingDeepLink on the first react-ready
- **First verifier (DeepSeek, high):** regression. Both runs show Gminus resending add-extension on the second react-ready and Gplus sending nothing because it clears pendingDeepLink after the first. A second react-ready is a realistic path via StrictMode double-invocation in development, window reloads, or new windows. B's description and tests do not cover clearing the pending link or suppressing duplicate delivery, so the preservation test captures an unintended change.
- **Second reviewer (DeepSeek, max):** **not_regression**; sound=True, input=realistic, intent=intended. Gminus re-sends the same add-extension IPC on every subsequent react-ready because pendingDeepLink is never cleared, which would re-trigger the extension install modal on window reloads or new windows; that is a stale-state bug, not working behaviour. B deliberately rewrites the react-ready handler to send the pending extension/session message once and clear it, so the test's failure on Gplus preserves a defect rather than a regression.
  - intent evidence: B's Solution item 5 states it 'Modified `react-ready` IPC handler to process `pendingDeepLink` by sending the appropriate IPC message to the now-ready window', and B adds the comment '// For extension/session URLs, store the deep link for processing after React is ready' plus `pendingDeepLink = null` after delivery (B.patch lines 50-65 and 96). Processing the pending deep link once and clearing it is the deliberate one-shot semantics of B's rewrite; re-delivering it on every react-ready is the stale-state leak in Gminus that B removes. B also clears pendingDeepLink after direct delivery to an existing window, confirming the intended consume-once behavior.

**Your decision:** Not a regression

## 62. aaif-goose/goose#B6409 (Goose)

- **Test:** preservation_http_error_json_message
- **Input:** Wiremock responds 400 with JSON body {"error":"bad request"} for a gemini-2.5-flash post_with_location request.
- **G− (before B):** Returns ProviderError::RequestFailed whose message is "Request failed with status 400 Bad Request: Object {\"error\": String(\"bad request\")}" (status plus Debug-formatted JSON value).
- **G+ (after B):** Non-auth HTTP error bodies are now formatted from raw response text instead of parsed JSON Debug output.
- **First verifier (DeepSeek, high):** regression. The test reproduces consistently: Gminus returns the Debug-formatted JSON value, while Gplus returns the raw JSON text. A 400 JSON error response is realistic from Vertex AI and the production request path exercises it. B's stated goal and tests cover streaming/URL construction, not error-body formatting, so the message change is unintended.
- **Second reviewer (DeepSeek, max):** **not_regression**; sound=False, input=realistic, intent=unintended. The test fails only because the old error string used Rust Debug formatting for a serde_json::Value while Gplus includes the raw JSON text. Both trees return ProviderError::RequestFailed with the HTTP status and the error body, and the new text is at least as informative. No working behaviour is broken; the test over-specifies an incidental formatting artefact.
  - intent evidence: B is titled "feat(vertexai): Add streaming support" (case.md:14); B.patch's added tests only cover URL construction and location replacement (B.patch:606-667), and no added comment or test mentions error-message formatting. The branch rewrite at B.patch:417-421 silently changes the formatting as a side effect of extracting send_request_with_retry.

**Your decision:** Not a regression

## 63. aaif-goose/goose#B6409 (Goose)

- **Test:** preservation_http_error_non_json_message
- **Input:** Wiremock responds 500 with plain-text body "upstream unavailable" for a gemini-2.5-flash post_with_location request.
- **G− (before B):** Returns ProviderError::RequestFailed with a message starting "Failed to parse response:" because the non-JSON error body fails response JSON parsing.
- **G+ (after B):** Non-JSON error responses no longer produce a "Failed to parse response" error; the raw text is returned in the RequestFailed message.
- **First verifier (DeepSeek, high):** regression. The test reproduces consistently: Gminus fails JSON parsing and returns 'Failed to parse response: ...', while Gplus returns a RequestFailed message containing the raw 500 body. The input is a realistic server error response on the real request path. B neither states nor tests this error-message/parse behavior change, so it is unintended.
- **Second reviewer (DeepSeek, max):** **not_regression**; sound=False, input=realistic, intent=unintended. In Gminus a non-JSON 500 response produced a confusing JSON parse error with no status or body; in Gplus it produces "Request failed with status 500 Internal Server Error: upstream unavailable". The error variant is unchanged and the new behaviour is strictly more useful, so nothing that worked before is broken. The test asserts the old parse-failure artefact, not a regression.
  - intent evidence: B's description is only streaming support (case.md:14); B.patch:417-421 rewrites the error branch to return raw text without any comment, test, or description mentioning non-JSON error handling. The old "Failed to parse response" path is simply removed as part of the refactor.

**Your decision:** Not a regression

## 64. aaif-goose/goose#B6409 (Goose)

- **Test:** preservation_rate_limit_errors_max_retries_zero
- **Input:** Providers with retry_config max_retries=0; wiremock returns 429 ("rate limited") and separate server returns 529 ("overloaded").
- **G− (before B):** Both return ProviderError::RateLimitExceeded with retry_delay None; 429 details are "Exceeded maximum retry attempts (0) for rate limiting (429) errors" and 529 details are "Exceeded maximum retry attempts (0) for API overloaded (529) errors".
- **G+ (after B):** Zero-retry 429/529 exhaustion error details changed from the rate-limit/API-overloaded worded messages to shorter "Exceeded max retries (...) for 429/529" messages.
- **First verifier (DeepSeek, high):** regression. The test reproduces consistently: both trees return RateLimitExceeded with retry_delay None, but the details strings change when max_retries=0 because the fallback message is reworded in Gplus. max_retries=0 is reachable through the GCP_MAX_RETRIES configuration setting without validation, so the input is realistic. B's stated scope and tests do not cover this message change, making it unintended.
- **Second reviewer (DeepSeek, max):** **not_regression**; sound=False, input=realistic, intent=unintended. The only difference is cosmetic wording of the fallback RateLimitExceeded details ("Exceeded maximum retry attempts (0) for rate limiting (429) errors" vs "Exceeded max retries (0) for 429"); the error variant, retry_delay, and meaning are identical. No working behaviour or diagnostic information is lost. The test pins an exact internal message string, not a behavioural regression.
  - intent evidence: B's description only covers streaming support (case.md:14), and B.patch adds no test or comment about exhaustion messages; the reworded fallback strings at B.patch:283 and B.patch:344 are silent side effects of the rewritten retry loop.

**Your decision:** Not a regression

## 65. aaif-goose/goose#B6464 (Goose)

- **Test:** extract_recipe_basic_prompt_and_instructions
- **Input:** extract_recipe_info_from_cli on a recipe with prompt 'hello {{ name }}', instructions 'be helpful {{ name }}', a required parameter name=world, and no sub_recipes
- **G− (before B):** InputConfig contents is Some('hello world'), additional_system_prompt is Some('be helpful world'), and the returned recipe exposes sub_recipes as Some(empty)
- **G+ (after B):** Gplus returned recipe.sub_recipes = None instead of Some([]) when no additional sub-recipes were supplied
- **First verifier (DeepSeek, high):** regression. The test deterministically passes on Gminus and fails on Gplus with a realistic basic recipe; the change from Some(empty) to None is an untested, unstated side effect of returning Recipe instead of RecipeInfo, so it is an unintended change in the extracted-recipe contract (even though downstream apply_recipe_components treats None and Some(empty) equivalently, Gplus crates/goose/src/agents/agent.rs:444-445).
- **Second reviewer (DeepSeek, max):** **not_regression**; sound=False, input=realistic, intent=unintended. The test only checks that an Option field is Some(empty) instead of None; the sole real consumer, apply_recipe_components, treats both identically (agent.rs:444-445) and the recipe is neither persisted nor displayed. Therefore no behaviour that users can observe is broken by B, even though the shape change is an unintended side effect of returning Recipe instead of RecipeInfo.
  - intent evidence: B refactors extract_recipe_info_from_cli to return the loaded Recipe directly instead of constructing RecipeInfo with `sub_recipes: Some(all_sub_recipes)` (B.patch:227-277); Gplus only writes `recipe.sub_recipes = Some(all_sub_recipes)` inside `if !additional_sub_recipes.is_empty()` (Gplus extract_from_cli.rs:25-51), so for recipes with no sub_recipes the loaded None is now passed through. B's diff, updated tests (B.patch:280-328, which all use recipes that already declare sub_recipes), and title say nothing about changing this None-vs-Some(empty) shape.

**Your decision:** Not a regression

## 66. aaif-goose/goose#B7057 (Goose)

- **Test:** keeps an existing complete bundled extension list with one extensions fetch and no add requests
- **Input:** Initial apiGetExtensions returns all five bundled extensions already marked bundled:true with warning 'existing-warning'
- **G− (before B):** extensionsList equals the five bundled entries, warnings equal ['existing-warning'], apiAddExtension is not called, apiGetExtensions is called exactly once
- **G+ (after B):** getExtensions was called 2 times instead of 1 (extra refresh fetch after sync even though all bundled extensions were skipped)
- **First verifier (DeepSeek, high):** regression. Both runs pass on Gminus and fail on Gplus because Gplus unconditionally performs the sync-following GET, yielding 2 GETs instead of 1. The steady-state input (existing complete bundled extension list) is what every returning user produces. This extra request is an unmentioned side effect, not part of B's stated goal.
- **Second reviewer (DeepSeek, max):** **confirmed_regression** (flagged for a human); sound=True, input=realistic, intent=unintended. Gminus guards sync and the post-sync reload behind hasBundledExtensions, so a complete bundled list causes one GET (Gminus ConfigContext.tsx:213-230). Gplus unconditionally calls syncBundledExtensions and then apiGetExtensions again (ConfigContext.tsx:224-227), so every returning user now makes a redundant second GET /config/extensions on each launch, even though sync skips all entries. The steady-state input is realistic and B never states that this extra fetch is intended; the call is close only because the app state itself is unchanged for this input.
  - intent evidence: B.patch changes only ConfigContext.tsx and adds no tests. B's new comments (ConfigContext.tsx:210-215) say 'Always sync bundled extensions from bundled-extensions.json' and 'The syncBundledExtensions function skips extensions that already exist and are marked as bundled', and line 225 says '// Reload extensions after sync'; none states that a complete bundled list will now incur an extra extensions fetch even when sync is a no-op. That is an unmentioned side effect of removing the hasBundledExtensions guard.

**Your decision:** Not a regression

## 67. anomalyco/opencode#B14047 (OpenCode)

- **Test:** malformed OPENCODE_CONFIG_CONTENT rejects with SyntaxError from JSON.parse
- **Input:** env OPENCODE_CONFIG_CONTENT='{ invalid json }'
- **G− (before B):** Config.get rejects with an error whose name is SyntaxError (JSON.parse error)
- **G+ (after B):** Gplus rejects with ConfigJsonError whose data.path is OPENCODE_CONFIG_CONTENT and data.message contains '--- JSONC Input ---\n{ invalid json }' parse errors
- **First verifier (DeepSeek, high):** regression. Gminus throws the raw SyntaxError from JSON.parse, while Gplus wraps the same malformed input in ConfigJsonError with a JSONC diagnostics message. Malformed inline JSON is realistic, and the error-type change is not described or tested by B.
- **Second reviewer (DeepSeek, max):** **not_regression**; sound=False, input=realistic, intent=unintended. The assertion checks only the error name SyntaxError produced by the old JSON.parse call, not a user-visible contract. Malformed config was rejected before B and is still rejected after B, now with a structured ConfigJsonError and clearer JSONC diagnostics handled by the CLI formatter. No working behaviour is broken; the test merely records an implementation artefact of the removed parser.
  - intent evidence: B's title/description only mentions token substitution (case.md:14) and its tests (B.patch:160-220) do not cover malformed input or error types; replacing JSON.parse with load()/parseJsonc (B.patch:24-33, 111-119) incidentally changes the thrown error from SyntaxError to ConfigJsonError.

**Your decision:** Not a regression

## 68. anomalyco/opencode#B17128 (OpenCode)

- **Test:** preservation: cloudflare-workers-ai provider options include account baseURL
- **Input:** cloudflare-workers-ai provider with env CLOUDFLARE_ACCOUNT_ID=acc and CLOUDFLARE_API_KEY=cf-key
- **G− (before B):** Provider.list provider options.baseURL is https://api.cloudflare.com/client/v4/accounts/acc/ai/v1
- **G+ (after B):** Received providers['cloudflare-workers-ai'].options.baseURL === undefined
- **First verifier (DeepSeek, high):** regression. The test passes twice on Gminus and fails twice on Gplus because provider.options.baseURL is removed. The input is ordinary documented Cloudflare env configuration and Provider.list output is exposed to clients/plugins. B's description and tests do not mention or assert this options-shape change, so it is unintended; whether maintainers consider options.baseURL an internal detail could be debated.
- **Second reviewer (DeepSeek, max):** **confirmed_regression** (flagged for a human); sound=True, input=realistic, intent=unintended. Gminus returned providers['cloudflare-workers-ai'].options.baseURL with the account URL, while Gplus returns undefined because the loader now only supplies apiKey and relies on the models.dev api.url template plus vars substitution. Provider.list's options object is part of the public Provider.Info payload, so clients/plugins reading options.baseURL lose it even though normal request routing may still work when models.dev supplies the template. B never mentions this options-shape change; human check is warranted on whether maintainers treat options.baseURL as a supported interface or an internal detail.
  - intent evidence: B.patch deletes options.baseURL at provider.ts (diff lines 159-173, Gminus provider.ts:579-589) and adds a CLOUDFLARE_ACCOUNT_ID vars loader without any test or comment. The PR title mentions only non-openai azure models on completions endpoints; the only added comment (provider.ts:1156-1158) concerns literal URL replacement, never cloudflare-workers-ai or removing Provider.list's options.baseURL.

**Your decision:** Not a regression

## 69. anomalyco/opencode#B22295 (OpenCode, history regression PR)

- **Test:** file route /find preserves empty array when ripgrep exits with partial errors
- **Input:** GET /find?pattern=needle in tmpdir with readable a.ts and chmod-000 secret.txt
- **G− (before B):** HTTP 200 body '[]'
- **G+ (after B):** Gplus returns HTTP 200 with the readable match: '[{"path":{"text":"a.ts"},"lines":{"text":"const needle = 1\n"},"line_number":1,...}]' instead of '[]'.
- **First verifier (DeepSeek, high):** regression. Both Gminus runs pass and both Gplus runs fail, returning the readable match instead of the empty array. A directory with an unreadable file is a realistic partial-error input for /find. Although the new service accepts exit code 2 for grep's benefit, B never states or tests that /find should change its partial-error payload, so the difference is unintended under the refactor.
- **Second reviewer (DeepSeek, max):** **confirmed_regression** (flagged for a human); sound=True, input=realistic, intent=unintended. Gminus's old Ripgrep.search returned [] for any nonzero exit code, so /find returned "[]"; Gplus returns the readable match because the new service now accepts exit code 2 and returns items. The change is not mentioned or tested by B, though it is an improvement over silently dropping matches, so a human should confirm whether this generalization of partial-error handling was intended for /find. Under the stated rule it is sound, realistic, and unintended.
  - intent evidence: B.patch line 14 title is only "refactor(file): add ripgrep search service". The new service code deliberately handles exit code 2 and returns partial=true (B.patch lines 738-754), and the route was mechanically switched to result.items (B.patch lines 828-837), but B's tests cover only partial=false cases (B.patch lines 1064 and 1082: "expect(result.partial).toBe(false)"). No comment or test mentions changing /find's payload on partial errors.

**Your decision:** Not a regression

## 70. anomalyco/opencode#B22295 (OpenCode, history regression PR)

- **Test:** cli rg search handler preserves empty array output when ripgrep exits with partial errors
- **Input:** captured CLI debug rg search handler with pattern 'needle' in tmpdir with readable a.ts and chmod-000 secret.txt
- **G− (before B):** stdout is '[]\n'
- **G+ (after B):** Gplus prints a pretty-printed JSON array containing the readable a.ts match ('[\n  {\n    "path": {\n      "text": "a.ts"...') instead of '[]\n'.
- **First verifier (DeepSeek, high):** regression. Both Gminus runs pass and both Gplus runs fail with the same pretty-printed match instead of '[]\n'. The command and input are a real CLI path, and an unreadable file is a realistic partial-error scenario. B's refactor description, tests, and comments do not cover this CLI output change, so it is unintended.
- **Second reviewer (DeepSeek, max):** **confirmed_regression** (flagged for a human); sound=True, input=realistic, intent=unintended. Gminus's old Ripgrep.search returned [] on exit code 2 so the CLI printed "[]\n"; Gplus prints the parsed match array because the service now returns items with partial=true. The CLI change follows from the same service semantic change as /find and is not mentioned by B; as with /find, a human should confirm whether this generalization was intended. Under the stated rule it is sound, realistic, and unintended.
  - intent evidence: B.patch line 14 title only says "refactor(file): add ripgrep search service". B.patch lines 589-607 mechanically switch the CLI handler to svc.search and print results.items, while the new service tests only assert partial=false (B.patch lines 1064 and 1082). No test or comment mentions changing CLI output for partial errors.

**Your decision:** Not a regression

## 71. anomalyco/opencode#B25596 (OpenCode)

- **Test:** rpc.fetch encodes Latin-1 credentials with Gminus btoa bytes
- **Input:** rpc.fetch with env username 'álîce' password 'pw'
- **G− (before B):** Authorization header is btoa Latin-1 base64 'Basic 4WzuY2U6cHc='
- **G+ (after B):** Gplus sent 'Basic w6Fsw65jZTpwdw==' (Buffer UTF-8 base64) instead of 'Basic 4WzuY2U6cHc=' (btoa Latin-1 base64)
- **First verifier (DeepSeek, high):** regression. The test deterministically passes on Gminus and fails on Gplus because worker.ts now uses ServerAuth.header's Buffer.from UTF-8 base64 instead of btoa's Latin-1 base64 for non-ASCII usernames. A non-ASCII OPENCODE_SERVER_USERNAME is valid user configuration, and B neither documented nor tested this encoding change as part of the username-respecting fix.
- **Second reviewer (DeepSeek, max):** **not_regression**; sound=False, input=realistic, intent=unintended. The test passes on Gminus only by asserting the exact Latin-1 base64 bytes that btoa produced for a non-ASCII username; it does not demonstrate that authentication worked. Gminus's server decodes Basic credentials as UTF-8 and compares the decoded username with the configured string, so the Latin-1 bytes for 'álîce' never matched and such requests were rejected with 401. Gplus's Buffer UTF-8 encoding matches the server and all the other clients (acp, plugin, run, attach), fixing this edge case rather than breaking a behaviour that worked before B.
  - intent evidence: B's description is only 'fix(auth): respect server username in clients' (case.md). B.patch deletes worker.ts's btoa getAuthorizationHeader and calls ServerAuth.header, which happens to use Buffer.from(...).toString('base64') (packages/opencode/src/server/auth.ts:41), changing the encoding incidentally. B adds no comment, statement or test about credential encoding; packages/opencode/test/server/auth.test.ts:25-49 only covers ASCII usernames.

**Your decision:** Not a regression

## 72. anomalyco/opencode#B7962 (OpenCode, history regression PR)

- **Test:** rust_spawn_sidecar_uses_shell_and_port_equals_arg
- **Input:** Tauri harness with fake $SHELL script and fake sidecar in target/debug/opencode-cli; spawn_sidecar(port=43210); capture shell argv, sidecar argv and env
- **G− (before B):** Shell is launched with '-il -c' (3 args); sidecar receives separate argv ['serve','--port=43210'] (ARGC=2); env includes OPENCODE_CLIENT=desktop, OPENCODE_EXPERIMENTAL_ICON_DISCOVERY=true and non-empty XDG_STATE_HOME.
- **G+ (after B):** Gplus routes spawn through cli::create_command with a single formatted command string 'serve --port 43210', split into separate argv by the shell; Gminus used 'serve --port=43210'.
- **First verifier (DeepSeek, high):** regression. The test passes twice on Gminus and fails twice on Gplus at the same assertion: Gplus's fake sidecar receives ARGC:3 [serve, --port, 43210] rather than Gminus's ARGC:2 [serve, --port=43210]. This is the real local-sidecar spawn path, and nothing in B's stated scope or tests covers changing the argument format, so the difference is an unintended side effect of the refactor.
- **Second reviewer (DeepSeek, max):** **not_regression**; sound=False, input=realistic, intent=unintended. The only failing assertion is the literal argv spelling: Gminus invoked 'serve --port=43210' while Gplus invokes 'serve --port 43210'. The real CLI parses the port with yargs (packages/opencode/src/cli/cmd/serve.ts:6-11, packages/opencode/src/cli/network.ts:5-9), which accepts both spellings and yields port 43210 either way; in fact the space-separated form makes network.ts:36's process.argv.includes("--port") check true, so Gplus is no worse. No user-visible behaviour is lost, so the test pins an implementation detail and is unsound as a regression detector.
  - intent evidence: B's patch and description never mention changing the sidecar argument spelling; lib.rs:146 changes from Gminus's format!("\"{}\" serve --port={}", ...) (Gminus/lib.rs:182) to cli::create_command(app, format!("serve --port {port}")) as a side effect of routing spawn_sidecar through cli::create_command, and B adds no tests.

**Your decision:** Not a regression

## 73. anomalyco/opencode#B8969 (OpenCode)

- **Test:** empty-string --dir with --session: behaves like no directory and leaves cwd unchanged
- **Input:** { url: 'http://localhost:4096', dir: '', session: 'ses_empty' }
- **G− (before B):** no chdir; tui called with directory: undefined and sessionID 'ses_empty'
- **G+ (after B):** tui called with directory: "" instead of undefined
- **First verifier (DeepSeek, high):** regression. Reproducible: Gminus passes twice (directory undefined) and Gplus fails twice with directory "" instead of undefined. An empty --dir is producible via the CLI/yargs and is allowed by the unvalidated string option. B's description and diff only intend to handle nonexistent remote directories, not to change empty-string handling, so this is an unintended regression at the tui() boundary (though the SDK later treats "" as falsy).
- **Second reviewer (DeepSeek, max):** **not_regression**; sound=False, input=plausible, intent=unintended. Although Gplus passes "" instead of undefined to tui(), the only real downstream use (createOpencodeClient) gate-checks the value as truthy, so an empty directory produces exactly the same HTTP headers and server directory as undefined. The test asserts on a mocked internal function argument rather than observable behaviour, and no user can lose functionality from this change.
  - intent evidence: B.patch changes `directory: args.dir ? process.cwd() : undefined` to `let directory = args.dir` without mentioning empty-string handling; its comment (attach.ts:30) only concerns a directory that does not exist locally.

**Your decision:** Not a regression

## 74. anomalyco/opencode#B9369 (OpenCode)

- **Test:** macos + Element + omitted pseudoElt forwards a single argument to original
- **Input:** ostype() = macos; window.getComputedStyle(new Element()) with one argument
- **G− (before B):** Original getComputedStyle receives exactly one argument (arguments.length = 1).
- **G+ (after B):** Original receives 2 args with pseudoElt=undefined instead of 1 arg: argCount expected 1, received 2.
- **First verifier (DeepSeek, high):** regression. On macOS, B's wrapper now always calls the native getComputedStyle with two arguments (pseudoElt normalized to undefined) instead of forwarding the original one-argument call as Gminus did. This is deterministic and reachable from ordinary one-argument getComputedStyle calls, and B's stated goal (macOS non-element fallback) does not cover this argument-forwarding change.
- **Second reviewer (DeepSeek, max):** **not_regression**; sound=False, input=realistic, intent=unintended. The test only fails because the mock's `arguments.length` changes from 1 to 2 on macOS, while the returned computed style is identical. In a real WebView, `getComputedStyle(el, undefined)` is specified and implemented to behave exactly like `getComputedStyle(el)`, so no real user-visible behaviour is broken. B also never claims to preserve the exact argument count, but the unsoundness of the assertion alone makes this not a regression.
  - intent evidence: B.patch:9-29 only removes the `isWindows` guard and rewrites the comments ('This happens on all platforms ... not just Windows'); the wrapper body `originalGetComputedStyle(elt, pseudoElt ?? undefined)` is unchanged from Gminus and B's comments/description never mention argument forwarding or arguments.length.

**Your decision:** Not a regression

## 75. google-gemini/gemini-cli#B10121 (Gemini CLI)

- **Test:** preserves a plain Escape keypress without buffering it
- **Input:** keypress {name: 'escape', sequence: '\x1b', meta: false} with kittyProtocolEnabled=true
- **G− (before B):** immediately broadcasts {name: 'escape', sequence: '\x1b', meta: false}
- **G+ (after B):** Gplus buffers the key and makes 0 subscriber calls immediately (it only flushes later via timeout as name '', not name 'escape')
- **First verifier (DeepSeek, high):** regression. Gplus buffers the bare ESC key at KeypressContext.tsx:622-630 because couldBeKittySequence returns true for ESC, so it is not broadcast immediately and later flushes with name:'' instead of name:'escape'. This is a realistic keypress from node readline and B neither described nor tested this loss of Escape-key semantics.
- **Second reviewer (DeepSeek, max):** **confirmed_regression** (flagged for a human); sound=True, input=realistic, intent=unintended. Gminus broadcasts {name:'escape', sequence:'\x1b', meta:false} immediately because its kitty block only matches ESC[ (case.md G- lines 299-307). Gplus buffers bare ESC since couldBeKittySequence returns true for ESC (KeypressContext.tsx:175); no key is emitted immediately, and on timeout lines 741-748 emit {name:'', ctrl:false, meta:false, shift:false, paste:false, sequence:'\x1b'}, so the test fails and Escape never satisfies keyMatchers[Command.ESCAPE] / key.name === 'escape' handlers. The lost Escape semantics are an unintended regression, though the deliberate buffering of bare ESC and the test edits that sidestep bare ESC make B's intent close enough to warrant another review.
  - intent evidence: B's description never says plain Escape should be delayed or lose name 'escape'; it promises a 50ms timeout and early abort for kitty-looking sequences (case.md:16-20) and asks reviewers to 'Verify that all keys pressed in the terminal are registered successfully' (case.md:23). The prefix check does deliberately accept bare ESC as a possible kitty prefix (KeypressContext.tsx:175), so waiting up to 50ms to reassemble split sequences is intentional, but no B description, test, or comment states that the timeout flush should emit {name:'', meta:false, sequence:'\x1b'} (KeypressContext.tsx:741-748). The affected existing tests were silently switched to ESC[27u or kitty disabled (B.patch:46-49,76-137,142,151,163-164), which is removed coverage rather than a stated behaviour change.

**Your decision:** Not a regression

## 76. google-gemini/gemini-cli#B10121 (Gemini CLI)

- **Test:** preserves terminal Alt+letter ESC+char sequences when kitty is enabled
- **Input:** keypress {name: 'a', sequence: '\x1ba', meta: true} with kittyProtocolEnabled=true
- **G− (before B):** broadcasts {name: 'a', sequence: '\x1ba', meta: true, paste: false}
- **G+ (after B):** Gplus broadcasts {name: '', ctrl: false, meta: false, shift: false, paste: false, sequence: '\x1ba'} instead
- **First verifier (DeepSeek, high):** regression. Under kitty enabled, Gplus intercepts ESC+a at KeypressContext.tsx:622-630, rejects it as non-kitty, and broadcasts {name:'', meta:false, sequence:'\x1ba'} at lines 683-698, losing name/meta that Gminus preserved. The input is a real Alt+letter terminal encoding, and B's description and new tests do not cover this metadata regression.
- **Second reviewer (DeepSeek, max):** **confirmed_regression** (flagged for a human); sound=True, input=realistic, intent=unintended. Gminus enters the kitty block only for ESC[ and broadcasts the key unchanged ({name:'a', meta:true, sequence:'\x1ba'}), passing the test. Gplus enters because startsWithEsc is true (KeypressContext.tsx:622,630), rejects '\x1ba' via couldBeKittySequence (172-177), and broadcasts {name:'', ctrl:false, meta:false, shift:false, paste:false, sequence:'\x1ba'} at 689-696, so the test fails. Downstream, a name:''/meta:false key misses meta+letter bindings and is inserted as raw text (InputPrompt.tsx:748; text-buffer.ts:1936-1937), so users on ESC+letter terminals lose Alt+letter shortcuts; because B's own test edit disables kitty for ESC+letter rather than asserting the new output, intent is close enough to re-review.
  - intent evidence: B's description only promises a 50ms timeout and early abort for invalid kitty sequences (case.md:16-20); no B text, test, or comment states ESC+letter under kitty should lose name/meta and be broadcast as raw {name:'', meta:false}. The code comment at KeypressContext.tsx:682 says only 'Not a kitty sequence - flush as regular input immediately', and no B test asserts this shape for ESC+letter; instead B marks the existing MacTerminal ESC+letter test kitty:false (B.patch:306-313; KeypressContext.test.tsx:1034), silently dropping coverage of ESC+letter with kitty enabled rather than stating the change.

**Your decision:** Not a regression

## 77. google-gemini/gemini-cli#B11624 (Gemini CLI)

- **Test:** honours the Retry-After header for a 429 HTTP error
- **Input:** 429 error with response.headers['retry-after']='7', maxAttempts 2, initialDelayMs 100
- **G− (before B):** setTimeout called with explicit 7000ms delay; mockFn called twice
- **G+ (after B):** setTimeout called with jittered exponential backoff (~97ms first run, ~120ms rerun) instead of 7000ms
- **First verifier (DeepSeek, high):** regression. Gplus consistently replaces the 7000ms Retry-After delay with jittered exponential backoff of about 70-130ms. B neither states nor tests the removal of HTTP Retry-After support, and the stale log message suggests it was dropped accidentally during the retry refactor.
- **Second reviewer (DeepSeek, max):** **not_regression**; sound=True, input=unrealistic, intent=unintended. Mechanically the test is sound and B silently removed Retry-After parsing, but the tested error shape is synthetic: real 429s reaching retryWithBackoff are either gaxios errors with node-fetch Headers (where Gminus's bracket lookup also yielded undefined) or @google/genai ApiError with no response, and there is no axios in the dependency tree. No real usage reached the 7s delay before B, so the candidate does not meet the requirement that real usage loses working behaviour.
  - intent evidence: B.patch deletes the Retry-After branch and getRetryAfterDelayMs/getDelayDurationAndStatus (B.patch:2550-2642) without any PR title/body/test/comment stating that HTTP Retry-After support is dropped for this input; the only new delay test covers RetryableQuotaError.retryDelayMs from Google RetryInfo (Gplus packages/core/src/utils/retry.test.ts:375-394), and the stale log message still says 'no Retry-After header' (Gplus packages/core/src/utils/retry.ts:268).

**Your decision:** Not a regression

## 78. google-gemini/gemini-cli#B11642 (Gemini CLI)

- **Test:** permissionsCommand action with no input opens the permissions dialog
- **Input:** permissionsCommand.action({} as CommandContext, '')
- **G− (before B):** Returns { type: 'dialog', dialog: 'permissions' }.
- **G+ (after B):** Gplus returns { type: 'message', messageType: 'error', content: 'Please provide a subcommand for /permissions. Usage: /permissions trust [<directory-path>]' } instead of { type: 'dialog', dialog: 'permissions' }.
- **First verifier (DeepSeek, high):** regression. Reproduces deterministically in both runs: Gminus opens the dialog, Gplus returns an error requiring a subcommand. The input is the documented real user invocation `/permissions`, and B's tests changed the command to subcommands without asserting or documenting that bare `/permissions` should stop working, so this looks like an unintended compatibility regression.
- **Second reviewer (DeepSeek, max):** **not_regression**; sound=True, input=realistic, intent=intended. B deliberately restructured `/permissions` to require the `trust` subcommand and explicitly wrote the no-subcommand error branch, replacing the old bare-action test in its own test changes. Real bare `/permissions` does now error (docs were simply left stale), but the change is intentional by B's tests and code. Therefore it is not a regression.
  - intent evidence: B.patch turns the command into a subcommand command: the added permissionsCommand.test.ts asserts the trust subcommand description 'Manage folder trust settings. Usage: /permissions trust [<directory-path>]' and replaces the old test `it('should return an action to open the permissions dialog')` on permissionsCommand.action(mockContext, '') with a no-path test routed through trustCommand; the added top-level action explicitly returns `Please provide a subcommand for /permissions. Usage: /permissions trust [<directory-path>]`. This is a deliberate CLI interface change to `/permissions trust [path]`, not a silent side effect.

**Your decision:** Not a regression

## 79. google-gemini/gemini-cli#B11977 (Gemini CLI)

- **Test:** emits a lone escape key promptly
- **Input:** PASTE_WORKAROUND=true; single write of ESC, wait 20ms
- **G− (before B):** One escape keypress event within 20ms
- **G+ (after B):** keyHandler not called within 20ms (0 calls); Gplus holds incomplete paste-marker prefix until its 50ms PASTE_CODE_TIMEOUT_MS timeout
- **First verifier (DeepSeek, high):** regression. Both runs pass on Gminus and both fail on Gplus because Gplus treats the lone ESC as an incomplete paste-marker prefix and holds it until PASTE_CODE_TIMEOUT_MS=50ms, so no escape key is emitted within 20ms. The input is ordinary Escape-key input on a supported passthrough path, and B neither stated nor tested delayed Escape handling (it only lengthened existing test waits).
- **Second reviewer (DeepSeek, max):** **confirmed_regression** (flagged for a human); sound=True, input=realistic, intent=unintended. Gplus's pasteMarkerParser treats a lone ESC as an incomplete paste-marker prefix and holds it until the 50ms PASTE_CODE_TIMEOUT_MS, so no escape key event is emitted within the test's 20ms window, while Gminus emits it immediately. Escape is ordinary input on the supported passthrough path (Node <20 or PASTE_WORKAROUND), and B's description, tests and comments never state that lone Escape should be delayed (it only lengthened existing test waits to accommodate it). A human may want to confirm whether the 50ms Escape latency itself is acceptable, since the wait changes suggest B noticed it.
  - intent evidence: B's only description is the title 'Support paste markers split across writes' (case.md:14). The new comment says 'PASTE_CODE_TIMEOUT_MS = 50; // Flush incomplete paste code after 50ms' (B.patch:134) and the parser comment says 'we have a prefix. Concat the next data and try again.' (B.patch:201); neither states that a lone Escape key is held 50ms. B only changes existing ESC tests from await wait() to await wait(100) (B.patch:8-42), which tolerates a delay without asserting or describing it; no added test covers delayed Escape.

**Your decision:** Not a regression

## 80. google-gemini/gemini-cli#B13188 (Gemini CLI)

- **Test:** runs the full fade-in/wait/fade-out animation with default theme colors and cleans up
- **Input:** Focus false -> true with default theme (non-empty colors), fake timers advanced 500ms then 1500ms
- **G− (before B):** debugNumAnimatedComponents is 1 on focus, scrollbarColor after fade-in is '#6c7086' (lowercased theme.text.secondary), after 2000ms count is 0 and scrollbarColor is theme.ui.dark
- **G+ (after B):** After 500ms (end of fade-in) scrollbarColor was '#6C7086' instead of '#6c7086'; interpolateColor early return preserves original uppercase casing of theme.text.secondary.
- **First verifier (DeepSeek, high):** regression. With the default theme, the fade-in endpoint now stores '#6C7086' in scrollbarColor instead of the normalized '#6c7086' because B's interpolateColor early-returns the raw color2 at factor 1. This is deterministic and occurs on every normal scrollbar animation. B's description and tests do not cover color-string normalization, so the changed casing is unintended (even though Ink treats the two hex strings equivalently).
- **Second reviewer (DeepSeek, max):** **not_regression**; sound=False, input=realistic, intent=unintended. The only failure is that scrollbarColor is '#6C7086' instead of '#6c7086'; both are identical hex colors that Ink renders identically, so no user-observable behavior is broken. The test over-specifies incidental lowercase normalization of hook state rather than asserting rendered output or a meaningful contract. This is an unsound preservation assertion, not a regression.
  - intent evidence: B's body (case.md:15-18) never mentions changing color-string casing or normalization; B.patch:323-342 tests only lowercase hex endpoints. The casing difference is an unintended side effect of color-utils.ts:241-246 early returns, as in candidate 1.

**Your decision:** Not a regression

## 81. google-gemini/gemini-cli#B13188 (Gemini CLI)

- **Test:** returns debugNumAnimatedComponents to 0 after a focus animation when theme colors are empty (NO_COLOR)
- **Input:** NO_COLOR=1 (empty theme text.secondary and ui.dark), focus false -> true, fake timers advanced 2000ms
- **G− (before B):** debugNumAnimatedComponents is 1 immediately after focus and returns to 0 after the animation duration
- **G+ (after B):** debugNumAnimatedComponents stayed 1 after 2000ms (expected 0); early return in flashScrollbar occurs after incrementing the counter and setting isAnimatingRef without scheduling any animation completion/cleanup.
- **First verifier (DeepSeek, high):** regression. In Gplus, flashScrollbar increments debugNumAnimatedComponents and sets isAnimatingRef before returning early when NO_COLOR empties the theme colors, so the counter stays at 1 with no scheduled cleanup. NO_COLOR=1 is the exact real scenario B was fixing, and the leaked counter affects DebugProfiler's animated-component/idle-frame tracking (DebugProfiler.tsx:55). B intended to skip the animation, not to break the counter invariant, and added no test covering this.
- **Second reviewer (DeepSeek, max):** **confirmed_regression** (flagged for a human); sound=True, input=realistic, intent=unintended. In NO_COLOR mode the new early return in flashScrollbar fires after incrementing debugNumAnimatedComponents and setting isAnimatingRef, so no timers are scheduled to reach cleanup and the counter remains 1 until blur or unmount. Before B the animation finished and cleanup restored the counter to 0, so the invariant and DebugProfiler's idle-frame detection in debug/development runs are broken while a scrollable stays focused. B intended to skip the animation, not to leak the counter; because the observable impact is debug-profiler-only, a human should confirm the call.
  - intent evidence: B's body says 'Optimized useAnimatedScrollbar to skip animation if colors are missing' (case.md:16), which explains the early return but says nothing about leaving the animated-component counter incremented. B.patch:285-291 inserts the guard after debugState.debugNumAnimatedComponents++ and isAnimatingRef.current=true (useAnimatedScrollbar.ts:40-54), and no test B adds covers counter cleanup; the existing useAnimatedScrollbar.test.tsx:61-72 asserts cleanup after animation finishes.

**Your decision:** Not a regression

## 82. google-gemini/gemini-cli#B13762 (Gemini CLI)

- **Test:** McpClientManager reports non-auth discovery error with original server label
- **Input:** configured server 'err-server' whose connect rejects with Error('boom')
- **G− (before B):** coreEvents.emitFeedback('error', "Error during discovery for server 'err-server': boom", error)
- **G+ (after B):** emitted "Error during discovery for MCP server 'err-server': boom" (inserted 'MCP ' into the message text).
- **First verifier (DeepSeek, high):** regression. B's hunk changes the user-visible non-auth discovery error text from "Error during discovery for server '<name>'" to "Error during discovery for MCP server '<name>'" while only intending to filter authentication errors. This text change is unnecessary for the auth-filtering purpose and is not covered by B's description or tests. It reproduces deterministically and affects a realistic non-auth failure path, so it is an unintended regression.
- **Second reviewer (DeepSeek, max):** **confirmed_regression** (flagged for a human); sound=True, input=realistic, intent=unintended. The test deterministically observes a user-facing emitted message whose wording B changed from "Error during discovery for server '<name>'" to "Error during discovery for MCP server '<name>'", while only intending to suppress red errors for authentication failures. Real non-auth discovery failures hit this path. A human may want to confirm whether this purely cosmetic prefix change should count as a regression, since it was edited deliberately but never mentioned by B.
  - intent evidence: B.patch:133-155 only comments on filtering auth errors ('Check if this is a 401/auth error - if so, don't show as red error') and leaves the log comment unchanged ('Log the error but don't let a single failed server stop the others'); nothing in B's description, tests, or comments states that the non-auth discovery error text changes from "for server '<name>'" to "for MCP server '<name>'".

**Your decision:** Confirm as regression

## 83. google-gemini/gemini-cli#B15218 (Gemini CLI)

- **Test:** clipboardHasImage does not emit a warning log when osascript fails on darwin
- **Input:** process.platform='darwin'; spawnAsync rejects with Error('osascript failed')
- **G− (before B):** debugLogger.warn is not called
- **G+ (after B):** Gplus calls debugLogger.warn('Error checking clipboard for image:', Error: osascript failed)
- **First verifier (DeepSeek, high):** regression. The test passes twice on Gminus and fails twice on Gplus with debugLogger.warn called once with ('Error checking clipboard for image:', Error: osascript failed). The failure path is reachable in real use whenever osascript fails on macOS while the user triggers clipboard paste. B's described scope is Windows clipboard support and Cmd+V, with no test or description covering the newly added macOS warning log, so this side-effect is unintended.
- **Second reviewer (DeepSeek, max):** **not_regression**; sound=False, input=realistic, intent=unintended. The test is unsound: it asserts only that a mocked developer-facing debugLogger.warn was not called, while the functional behaviour (returning false when osascript fails) is unchanged after B. Adding a diagnostic warning on an osascript failure is benign and not a user-visible regression. Although the input is realistic and the warning addition is not mentioned in B's description or tests, this candidate does not represent behaviour that was broken.
  - intent evidence: B.patch changes the darwin catch to `catch (error) { debugLogger.warn('Error checking clipboard for image:', error); return false; }`, but the PR title ('feat(ui): add Windows clipboard image support and Alt+V paste workaround'), B's only new test (clipboardUtils.windows.test.ts tests PowerShell path escaping), and B's comments never mention adding warning logs on the macOS failure path; the clipboardUtils.test.ts edits only adjust platform skips.

**Your decision:** Not a regression

## 84. google-gemini/gemini-cli#B17146 (Gemini CLI, history regression PR)

- **Test:** grep: system grep discards stdout when exiting with Permission denied stderr
- **Input:** pattern 'hello', system grep stdout 'fileA.txt:1:hello world\n', stderr 'grep: sub: Permission denied\n', exit code 2
- **G− (before B):** Returns llmContent 'No matches found for pattern "hello" in the workspace directory.' and returnDisplay 'No matches found'
- **G+ (after B):** Returns 'Found 1 match for pattern "hello" in the workspace directory' with File: fileA.txt / L1: hello world
- **First verifier (DeepSeek, high):** regression. The test reproduces consistently on a realistic unreadable-directory scenario: Gminus returns no matches, while Gplus now returns matches streamed before grep's exit code 2. Although Gplus adds a Permission-denied catch branch, B's description, tests, and comments do not state this semantic change, so by the stated intent criteria it is uncovered/unintended.
- **Second reviewer (DeepSeek, max):** **confirmed_regression** (flagged for a human); sound=True, input=realistic, intent=unintended. The test is sound and realistic: real system grep on an unreadable subdirectory writes matches to stdout, prints Permission denied on stderr, and exits 2, and Gminus deliberately suppressed that stderr and returned 'No matches found' while Gplus now catches the streamed error and returns the partial matches. GrepTool is a real registered path when ripgrep is unavailable, and B's description, tests, and comments never mention this result change, so by the stated rule it is unintended. A human should still glance at it because the new behaviour arguably improves on Gminus's silent dropping of matches, even though it is a real behavioural change.
  - intent evidence: B's description is only the title 'fix(core): stream grep/ripgrep output to prevent OOM' (case.md:14); no test added or changed in B.patch covers a Permission-denied exit code, and the new catch branch returning `results` (B.patch lines 484-490) carries no comment stating that previously discarded stdout would now be returned as partial matches (the removed suppression was at B.patch lines 419-427).

**Your decision:** Not a regression

## 85. google-gemini/gemini-cli#B17570 (Gemini CLI, history regression PR)

- **Test:** ToolExecutor cancellation handling > preserves cancellation results for aborted signals and thrown AbortErrors
- **Input:** First execute with a pre-aborted signal while mocked executeToolWithHooks resolves {llmContent:'partial', returnDisplay:'partial output'}; second execute with non-aborted signal while executeToolWithHooks rejects Error('Operation cancelled by user') with name 'AbortError'.
- **G− (before B):** First result status Cancelled, response.resultDisplay undefined, response functionResponse response {error:'[Operation Cancelled] User cancelled tool execution.'}; second result status Error and response.error.message 'Operation cancelled by user'.
- **G+ (after B):** Gminus drops returnDisplay on cancellation (undefined) and only treats cancellation as Cancelled when signal.aborted is true. Gplus keeps toolResult.returnDisplay in the cancelled result ('partial output', failing the first assertion), and its catch path classifies thrown AbortError/'Operation cancelled by user' as Cancelled even without an aborted signal.
- **First verifier (DeepSeek, high):** regression. The candidate fails on the new preservation of toolResult.returnDisplay in cancelled results (tool-executor.ts:135-139,214), which B neither describes nor tests. Although catching the subagent cancelError helps subagent cancellation, this display-preservation change is an unannounced side change caught by the preservation test, so it is a regression.
- **Second reviewer (DeepSeek, max):** **confirmed_regression** (flagged for a human); sound=True, input=realistic, intent=unintended. The test fails first because Gplus now copies toolResult.returnDisplay into CancelledToolCall responses (tool-executor.ts:135-139,214), whereas Gminus always returned resultDisplay undefined; this is an unintended payload change on a real abort path (shell returns a cancellation/partial-output display while aborted) and is observable to A2A/core consumers, even though the main CLI Scheduler later discards the cancelled response. The test's second assertion (thrown AbortError must remain Error) encodes old behaviour that B intentionally replaces for subagent cancellation (local-invocation.ts:243-245 and local-invocation.test.ts:356-366), so only the resultDisplay change is a regression. A human should review because the change is bundled with an intended cancellation fix and arguably adds information rather than removing it.
  - intent evidence: B's description only says pressing 'no' in the confirmation dialog fully cancels the subagent. That explains the deliberate new thrown-AbortError handling: Gplus local-invocation.ts:243-245 throws Error('Operation cancelled by user')/AbortError, B's new test local-invocation.test.ts:356-366 asserts that throw, and tool-executor.ts:160-165 catches it. However, neither B's description, B's tests, nor any B comment mentions preserving toolResult.returnDisplay in cancelled results (tool-executor.ts:135-139,214); it is an unannounced side change.

**Your decision:** Not a regression

## 86. google-gemini/gemini-cli#B17596 (Gemini CLI)

- **Test:** migrateDeprecatedSettings: migrates all inverted booleans and skips experimental migration when already modified
- **Input:** User settings with general.disableAutoUpdate=true, general.disableUpdateNag=false, ui.accessibility.disableLoadingPhrases=true, context.fileFiltering.disableFuzzySearch=false, and experimental.cliHelpAgentSettings.enabled=true; migrateDeprecatedSettings(loaded, true).
- **G− (before B):** Returns true; general becomes {enableAutoUpdate:false, enableAutoUpdateNotification:true}; accessibility becomes {enableLoadingPhrases:false}; fileFiltering becomes {enableFuzzySearch:true}; and on Gminus the experimental migration is short-circuited so user.agents is undefined.
- **G+ (after B):** Gplus always calls migrateExperimentalSettings, so cliHelpAgentSettings is also migrated into user.agents even though general/ui/context migration already set anyModified.
- **First verifier (DeepSeek, high):** regression. The test reproduces deterministically on both trees and its settings input is a realistic upgraded user configuration; the same divergence is reachable from production loadSettings with removeDeprecated=false. B's folder-trust PR neither described nor tested this migration-semantics change, so changing from skipping to always running experimental migration is an unintended behavioral regression in the preservation sense.
- **Second reviewer (DeepSeek, max):** **not_regression**; sound=True, input=realistic, intent=unintended. In Gminus, `anyModified ||= migrateExperimentalSettings(...)` short-circuited whenever a renamed boolean setting was migrated, so deprecated experimental agent settings (e.g. cliHelpAgentSettings) were silently not migrated on that pass. Gplus always calls migrateExperimentalSettings, so the deprecated settings are now correctly migrated into `agents.overrides` instead of being skipped. The test preserves the old broken skip, not working behaviour; no user-facing capability worked before B and is broken after B, so this is not a regression.
  - intent evidence: case.md:14 gives B's title only as "fix: enforce folder trust for workspace settings, skills, and context"; B.patch:323-548 refactors migrateDeprecatedSettings into migrateBoolean and rewrites `anyModified ||= migrateExperimentalSettings(...)` as `anyModified = migrateExperimentalSettings(...) || anyModified` (B.patch:535-547) without any description, test or comment mentioning experimental migration now running when boolean migrations occur. B's added settings tests only cover symlink-home handling and LoadedSettings isolation/cloning, not migrateDeprecatedSettings.

**Your decision:** Not a regression

## 87. google-gemini/gemini-cli#B17852 (Gemini CLI)

- **Test:** joins and throws all ineligible tier reason messages when currentTier exists and no project ID is available
- **Input:** currentTier present, no cloudaicompanionProject, no env project ID, two ineligibleTiers
- **G− (before B):** rejects with plain Error whose message is 'User is not eligible, Unsupported Location' and whose constructor is Error
- **G+ (after B):** error constructor is IneligibleTierError instead of Error (same joined message)
- **First verifier (DeepSeek, high):** regression. The test reproduces consistently (passes twice on Gminus, fails twice on Gplus with constructor IneligibleTierError instead of Error) on a realistic server response already covered by existing tests. The message and instanceof Error are unchanged, but the concrete error constructor changed in the pre-existing currentTier branch as an unstated side effect of B's helper refactor, and neither B's description nor its tests cover that change.
- **Second reviewer (DeepSeek, max):** **not_regression**; sound=False, input=realistic, intent=unintended. The test's failing assertion only requires the thrown object's concrete constructor to be exactly Error; Gplus's IneligibleTierError is a subclass of Error with the same joined reason message and no caller or test depends on the exact plain-Error class. Real usage reaches this server-response shape and users see exactly the same error message/flow as before B, so no meaningful observable behaviour is broken. The class change is an unstated refactor side effect, but it is backwards-compatible, so it does not constitute a regression.
  - intent evidence: B says it 'fixes a bug where specific error messages ... during Code Assist setup were being masked by a generic ProjectIdRequiredError' and 'refactors the error handling logic to be more modular and reusable' / 'Extracted the error checking logic into a helper function throwIneligibleOrProjectIdError to reduce code duplication (DRY) and improve readability'. Neither B's description nor its new test (setup.test.ts:316-338, asserting only the message on the onboarding path) states that the pre-existing currentTier path changes from plain Error to IneligibleTierError; that class swap is a side effect of the helper refactor.

**Your decision:** Not a regression

## 88. google-gemini/gemini-cli#B1972 (Gemini CLI, history regression PR)

- **Test:** Delete key sequence deletes the character to the left of the cursor
- **Input:** Initial text 'abc' at cursor offset 1, press Delete sequence '\x1b[3~'
- **G− (before B):** buffer text becomes 'bc' and cursor becomes [0, 0]
- **G+ (after B):** Gplus produced text 'ac' (forward delete) instead of 'bc'
- **First verifier (DeepSeek, high):** regression. The test fails both times on Gplus with the same assertion ('ac' vs expected 'bc') and both times passes on Gminus, using a genuine terminal Delete sequence through the real keypress path. B neither states nor tests the Delete-key behavior change, so it is an incidental consequence of switching key decoders (though Gplus's forward-delete is arguably more standard).
- **Second reviewer (DeepSeek, max):** **confirmed_regression** (flagged for a human); sound=True, input=realistic, intent=unintended. In Gminus, unshifted Delete explicitly called backspace(), producing 'bc'; in Gplus the same ESC[3~ key goes to del() and produces 'ac'. Real terminals emit ESC[3~ and B neither states nor tests this behavior change, so it is an unintended change under the rubric, though a human may want to confirm because Gplus's forward-delete is arguably the more standard Delete behavior.
  - intent evidence: B.patch:545-556 deliberately removes the old `(key['delete'] && !key['shift'])` -> backspace() clause and routes `key.name === 'delete'` to del(), but B's description (case.md:16-22) only says it switches from Ink's useInput to a readline-based hook for escape-sequence parsing, and B's tests (B.patch:251-462) cover typing/return/backspace/arrows/paste/shift-enter but never Delete; no added comment mentions the direction change.

**Your decision:** Not a regression

## 89. google-gemini/gemini-cli#B1972 (Gemini CLI, history regression PR)

- **Test:** Alt+Backspace deletes the word to the right of the cursor
- **Input:** Initial text 'foo bar' at cursor offset 3, press '\x1b\x7f'
- **G− (before B):** buffer text becomes 'foo' (deleteWordRight)
- **G+ (after B):** Gplus produced text ' bar' (deleteWordLeft) instead of 'foo'
- **First verifier (DeepSeek, high):** regression. The test deterministically fails on Gplus (' bar' vs expected 'foo') and passes on Gminus using a real Alt+Backspace escape sequence. B neither states nor tests the switch from deleteWordRight to deleteWordLeft; it falls out of replacing Ink's key parsing with readline, so it is unintended under the rubric even though Gplus matches the documented Alt+Backspace contract.
- **Second reviewer (DeepSeek, max):** **confirmed_regression** (flagged for a human); sound=True, input=realistic, intent=unintended. Gminus routed ESC DEL through Ink's meta+delete branch to deleteWordRight, producing 'foo'; Gplus's readline decoder reports meta+backspace and routes it to deleteWordLeft, producing ' bar'. The input is a real terminal sequence and B does not state or test the direction change, so it is unintended under the rubric, though a human may want to confirm because Gplus's delete-word-left matches the documented Alt+Backspace contract at Gplus/packages/cli/src/ui/components/shared/text-buffer.ts:1466-1470.
  - intent evidence: B.patch:535-544 preserves the meta+backspace->deleteWordLeft and meta+delete->deleteWordRight branches but swaps the decoder to Node readline, which classifies ESC DEL as meta+backspace rather than Ink's meta+delete; B's description (case.md:16-22) only states the general readline hook, and B's tests (B.patch:251-462) and comments never mention Alt+Backspace or word-deletion direction.

**Your decision:** Not a regression

## 90. google-gemini/gemini-cli#B20348 (Gemini CLI)

- **Test:** restores raw mode before emitting ExternalEditorClosed
- **Input:** useTextBuffer with isRaw=true, preferredEditor 'vim', recording setRawMode calls and ExternalEditorClosed event order
- **G− (before B):** ordering is ['raw:false', 'closed', 'raw:true']
- **G+ (after B):** Gplus ordering is ['raw:false', 'raw:true', 'closed'] (raw mode is restored before ExternalEditorClosed is emitted)
- **First verifier (DeepSeek, high):** regression. The ordering change reproduces deterministically on every run. Raw mode is normally true in the interactive CLI and ExternalEditorClosed triggers AppContainer's terminal re-init (AppContainer.tsx:628-639), so the changed order is observable in real code. Nothing in B's stated intent, tests, or comments asks for this reorder, so it is an unintended regression.
- **Second reviewer (DeepSeek, max):** **not_regression**; sound=False, input=realistic, intent=unintended. The changed sequence is internal call ordering with no demonstrated consequence: the only ExternalEditorClosed handler (AppContainer.tsx:628-639) does not read raw-mode state and behaves the same in either order. Nothing that worked before B is broken by restoring raw mode before emitting the event; if anything the new order is more correct. This is an unsound preservation test of an incidental implementation detail.
  - intent evidence: B's title/description ('feat(plan): support opening and modifying plan in external editor') and its added tests/comments never mention raw-mode or ExternalEditorClosed ordering. The swap is a side effect of moving the finally block from text-buffer.ts:3149-3151 (Gminus) into editorUtils.ts:145-150 (Gplus).

**Your decision:** Not a regression

## 91. google-gemini/gemini-cli#B20348 (Gemini CLI)

- **Test:** uses EDITOR env command without adding --wait when there is no preferred editor
- **Input:** no preferred editor, VISUAL unset, EDITOR='code'; fake editor writes 'env edited' and exits 0
- **G− (before B):** spawn is invoked with command 'code' and args [buffer.txt path] only, and buffer text becomes 'env edited'
- **G+ (after B):** Gplus invokes code with ['--wait', '/tmp/gemini-edit-.../buffer.txt'] instead of ['/tmp/gemini-edit-.../buffer.txt']
- **First verifier (DeepSeek, high):** regression. The test reproduces consistently: Gminus invokes EDITOR=code with only the temp file path, while Gplus adds '--wait'. This is a normal environment-variable configuration for real users. B neither stated nor tested this behavior change to the pre-existing Ctrl+X editor path, so it is unintended under the PR's stated scope.
- **Second reviewer (DeepSeek, max):** **not_regression**; sound=False, input=realistic, intent=unintended. The only changed behaviour is that Gplus invokes `code` with '--wait' instead of without it, which fixes the Ctrl+X flow rather than breaking it: Gminus's spawnSync returned immediately, read the unmodified buffer and deleted the temp file before the user could save edits in the GUI editor. Passing --wait (or -w for subl) is the standard way to make GUI editors block, so the test preserves an argv detail of a pre-existing defect and no user loses working behaviour.
  - intent evidence: B's title/description and added tests never mention the $VISUAL/$EDITOR fallback or adding --wait; the only related comment (editorUtils.ts:66-68) explains guessing sync/async from the command name, not the new GUI-flag branch at editorUtils.ts:45-57. Under the stated rule B never states this specific behaviour change for env-var commands.

**Your decision:** Not a regression

## 92. google-gemini/gemini-cli#B20360 (Gemini CLI, history regression PR)

- **Test:** loadCliConfig without --policy does not load settings-policyPaths policies
- **Input:** settings.policyPaths = [temp dir with allow rule for settings_policy_tool], process.argv with no --policy
- **G− (before B):** No rule for settings_policy_tool is loaded into the policy engine (rules array is empty)
- **G+ (after B):** Gplus loads the settings policy rule: [{ toolName: 'settings_policy_tool', decision: 'allow', priority: 4.01, source: 'User: settings.toml' }]
- **First verifier (DeepSeek, high):** regression. Gminus discards settings.policyPaths because loadCliConfig passed only argv.policy, while Gplus uses argv.policy ?? settings.policyPaths and therefore loads the settings policy rule. This input is a valid user settings configuration. B neither stated nor tested making settings.policyPaths effective without --policy.
- **Second reviewer (DeepSeek, max):** **not_regression**; sound=True, input=realistic, intent=intended. The test fails only because Gplus now honors the documented settings.policyPaths setting when --policy is not passed, loading rules the user explicitly configured; Gminus silently ignoring settings.policyPaths was a pre-existing bug, not working behaviour that broke. B's diff explicitly adds the `?? settings.policyPaths` fallback alongside its settings-based admin policy feature, so this is a deliberate fix rather than an unintended regression.
  - intent evidence: B deliberately rewrote the override from `policyPaths: argv.policy` to `policyPaths: argv.policy ?? settings.policyPaths` (B.patch:389-391), the sole effect of which is to honour settings-provided policyPaths when --policy is absent; this is the settings-based path wiring paired with B's documented settings feature ('The adminPolicyPaths setting in a system settings file', B.patch:45-50) and fixes a previously ignored documented setting.

**Your decision:** Not a regression

## 93. google-gemini/gemini-cli#B21050 (Gemini CLI)

- **Test:** McpClientManager.maybeDiscoverMcpServer update callback logs the legacy tool-changed message and refreshes once
- **Input:** start one server, invoke the client's context-update callback with undefined signal
- **G− (before B):** debugLogger.log receives 'Tools changed, updating Gemini context...' and refreshMcpContext is called once
- **G+ (after B):** Gplus logged "🔔 Refreshing context for server 'srv'..." (and additional scheduling logs) instead of 'Tools changed, updating Gemini context...'
- **First verifier (DeepSeek, high):** regression. The test consistently passes on Gminus and fails on Gplus only because Gplus changes the debug log text in the client's update callback. Real refresh paths invoke this callback, so the input is realistic. Although the string edit is present in B's diff, B's description and tests do not cover or assert the new logging behavior.
- **Second reviewer (DeepSeek, max):** **not_regression**; sound=False, input=realistic, intent=unintended. The test is unsound as a regression test: its only failure on Gplus is that an internal debug log message was reworded, while the real behaviour it exercises (one context refresh per update) is unchanged and still asserted successfully. Real refresh paths do reach the callback, and B never documented the log wording change, but changing developer-facing debug text is not a user-visible regression.
  - intent evidence: B.patch lines 58-59 deliberately replace the debug string, but B's PR description, B's added/changed tests, and B's comments never mention or assert this log-message change; per the rule, an undocumented side edit to this code is unintended.

**Your decision:** Not a regression

## 94. google-gemini/gemini-cli#B22668 (Gemini CLI)

- **Test:** keeps every PLAN_MODE_TOOLS entry a valid tool name
- **Input:** Call isValidToolName for every entry in PLAN_MODE_TOOLS
- **G− (before B):** Every listed PLAN_MODE_TOOLS entry is a valid tool name (true on Gminus for all 7 entries)
- **G+ (after B):** Gplus adds 'codebase_investigator' and 'cli_help' to PLAN_MODE_TOOLS, and isValidToolName('codebase_investigator') returns false (first failing assertion: expected false to be true); those two subagent names are not in ALL_BUILTIN_TOOL_NAMES. get_internal_docs is valid.
- **First verifier (DeepSeek, high):** regression. The test passes twice on Gminus and fails twice on Gplus with the same assertion because B added the subagent names 'codebase_investigator' and 'cli_help' to PLAN_MODE_TOOLS while isValidToolName rejects them. Those names are realistic tool names used by the registry and built-in policy files, and B's description and tests mention only get_internal_docs, not adding subagent names to PLAN_MODE_TOOLS. Note that PLAN_MODE_TOOLS has no production consumer in Gplus, so the practical impact is limited to the exported metadata constant, but the test's invariant is reproducibly broken by an unstated part of B's diff.
- **Second reviewer (DeepSeek, max):** **not_regression**; sound=False, input=plausible, intent=unintended. PLAN_MODE_TOOLS has no production consumer in Gplus and isValidToolName was not modified by B, so nothing users observe (policy decisions, prompts, validation results) changes with these inputs. The test merely checks an invariant between an unused exported constant and a validator that deliberately does not recognize dynamic agent tool names. Although B added the two subagent names to the constant without saying so, this breaks no real behaviour.
  - intent evidence: case.md B body only says it "Included `get_internal_docs` in the `PLAN_MODE_TOOLS` list"; B.patch:63-70 silently adds 'codebase_investigator' and 'cli_help' to PLAN_MODE_TOOLS with no comment, and B's added tests (B.patch:19-28) only check policy decisions for get_internal_docs and cli_help. B never mentions the effect of these entries on isValidToolName.

**Your decision:** Not a regression

## 95. google-gemini/gemini-cli#B23614 (Gemini CLI)

- **Test:** external_account_authorized_user ADC file returns GoogleAuth client and logs BYOID message
- **Input:** GOOGLE_APPLICATION_CREDENTIALS file with type external_account_authorized_user, GoogleAuth returns token
- **G− (before B):** returns GoogleAuth client and debugLogger.debug called with 'Created BYOID auth client.'
- **G+ (after B):** Gplus logged 'Created external_account_authorized_user auth client.' instead of 'Created BYOID auth client.'
- **First verifier (DeepSeek, high):** regression. The test reproduces deterministically and uses a realistic BYOID credentials file; the client returned is unchanged, but the debug log string changes from 'Created BYOID auth client.' to 'Created external_account_authorized_user auth client.'. B's description and tests do not cover this oauth2.ts logging change, so per the stated intent criteria it is an unintended observable side effect (a brittle debug-log assertion rather than a functional break).
- **Second reviewer (DeepSeek, max):** **not_regression**; sound=False, input=realistic, intent=unintended. Only the exact debug log string differs; the functional outcome (GoogleAuth.fromJSON called with the credentials and the same client returned) is identical before and after B. The log text is developer-facing debug output, not a user-visible behaviour, and B intentionally updated it to report the actual credential type after generalizing the check to service_account. A brittle assertion on that message does not demonstrate a broken behaviour.
  - intent evidence: B.patch:384-385 deliberately rewrites the log line from 'Created BYOID auth client.' to `Created ${credentials.type} auth client.` alongside adding service_account support (B.patch:374-376), but B's description only discusses packages/a2a-server/src/config/config.ts and its tests (case.md:15-20); neither description, tests nor comments mention oauth2.ts or this log wording.

**Your decision:** Not a regression

## 96. google-gemini/gemini-cli#B24456 (Gemini CLI)

- **Test:** plan mode non-interactive web_fetch stays DENY with the plan denial message
- **Input:** Default TOML policies, ApprovalMode.PLAN, nonInteractive=true; check web_fetch
- **G− (before B):** Decision is DENY and matched rule denyMessage is 'You are in Plan Mode with access to read-only tools. Execution of scripts (including those from skills) is blocked.'
- **G+ (after B):** Decision is still DENY, but res.rule.denyMessage is undefined: matched rule is now the plan web_fetch deny rule (priority 1.070, no denyMessage) instead of the plan catch-all deny rule (priority 1.060, with plan denyMessage).
- **First verifier (DeepSeek, high):** regression. The test consistently passes on Gminus and fails on Gplus because web_fetch in non-interactive Plan Mode now matches the new priority-70 plan deny rule (no denyMessage) instead of the catch-all plan deny rule with the explanatory message. The input is a real CLI configuration (headless -p with plan approval mode), and the missing denyMessage changes the user-facing policy denial error. B never stated or tested that the plan-mode denial message for web_fetch should disappear, so this side effect is unintended.
- **Second reviewer (DeepSeek, max):** **not_regression**; sound=True, input=plausible, intent=unintended. The engine-level difference is real (Gminus matches the priority-60 catch-all with the plan denyMessage; Gplus matches the new priority-70 web_fetch deny rule with no denyMessage), but the tested configuration cannot reach it through normal usage: in non-interactive plan mode web_fetch is statically excluded from the ToolRegistry in both trees, so scheduler._startBatch answers 'Tool web_fetch not found' before checkPolicy ever runs. The first reviewer's scheduler evidence therefore does not establish a user-visible path. Because the change is only observable via a direct PolicyEngine.check call or an exotic single-turn mode-transition sequence, the lost denial message is not a realistic regression.
  - intent evidence: B's body only says 'Resolves #24450 by explicitly allowing the web_fetch tool in Plan Mode requiring user confirmation (ask_user)' and the added docs say 'requires explicit user confirmation'; B's only test edit concerns interactive getExcludedTools (packages/core/src/policy/policy-engine.test.ts:2996). B adds web_fetch to the priority-70 interactive=false deny rule in plan.toml:131-134 without any comment, test, or statement about dropping the plan denyMessage, so the message shadowing is an unmentioned side effect of that edit.

**Your decision:** Not a regression

## 97. google-gemini/gemini-cli#B24638 (Gemini CLI)

- **Test:** rejects paths outside the workspace with the original error message
- **Input:** readTextFile for /outside/file.txt with manager workspace and service cwd /test/cwd
- **G− (before B):** rejects with "Access denied: Path '/outside/file.txt' is outside the workspace." and does not call prepareCommand
- **G+ (after B):** Rejected with "Access denied: Path '/outside/file.txt' is outside the workspace and not in allowed paths."
- **First verifier (DeepSeek, high):** regression. The test passes twice on Gminus and fails twice on Gplus because Gplus changes the user-visible error message for paths outside the workspace. The scenario (configured workspace and a request for an outside path) is a normal real input. B did not describe or test the message change, so it is an unintended behavioral change.
- **Second reviewer (DeepSeek, max):** **not_regression**; sound=True, input=plausible, intent=unintended. The candidate path is still rejected with an access-denied error and prepareCommand is never called; only the message suffix was reworded to be more accurate. Real tool callers validate path access before this service, so an arbitrary outside path never reaches this throw in normal usage, and the paths that did reach the old throw in Gminus (temp/include directories) are intentionally allowed by B. This is a cosmetic error-text change, not a broken behavior users relied on.
  - intent evidence: B's title says only 'fix(core): ensure global temp directory is always in sandbox allowed paths'; B.patch has no added/changed test or comment about the throw message (its sandboxedFileSystemService tests still do not assert it), so the wording change from 'Access denied: Path ... is outside the workspace.' to '... is outside the workspace and not in allowed paths.' is an unmentioned side effect of restructuring sanitizeAndValidatePath.

**Your decision:** Not a regression

## 98. google-gemini/gemini-cli#B25079 (Gemini CLI)

- **Test:** Unix escalation with failing group kill falls back to immediate SIGKILL of the pid
- **Input:** Unix, pid 1234, escalate=true, isExited=false, no pty, process.kill always throws ESRCH
- **G− (before B):** Gminus fallback calls process.kill(1234, 'SIGKILL') immediately; never sends SIGTERM to pid 1234 or SIGKILL to group -1234
- **G+ (after B):** Gplus called process.kill(1234, 'SIGTERM') then waited SIGKILL_TIMEOUT_MS before process.kill(1234, 'SIGKILL'); calls were [-1234 SIGTERM, 1234 SIGTERM, -1234 SIGKILL, 1234 SIGKILL]
- **First verifier (DeepSeek, high):** regression. The test reproduces consistently: Gminus immediately tries process.kill(1234, 'SIGKILL'), while Gplus now sends SIGTERM to 1234, waits 200 ms and then sends SIGKILL to both -1234 and 1234. The input is a realistic abort race, and neither B's description nor its tests document or assert this change in escalation fallback semantics. It is therefore an unintended behavior regression.
- **Second reviewer (DeepSeek, max):** **not_regression**; sound=False, input=plausible, intent=unintended. The test is unsound as a regression check: with process.kill mocked to always throw ESRCH, it asserts only the absence of extra failed syscall attempts, not any signal delivery, error, or user-visible outcome. In the only matching real caller (child_process abort handler, shellExecutionService.ts:763-771) a live detached child is a process-group leader so group kill succeeds; when it fails (child already gone or left its group), Gplus's SIGTERM-then-SIGKILL sequence is either harmless no-ops on a dead pid or the documented escalate behaviour (KillOptions doc, process-utils.ts:18), with at most a 200 ms delay. The change is unmentioned by B (hence unintended) but does not break real behaviour, so no regression is confirmed.
  - intent evidence: B's description only states 'Implementing recursive process tree walking via pgrep in killProcessGroup for Unix-like systems, to ensure all detached child processes are appropriately killed.' B's process-utils.test.ts changes (B.patch:254-302) only add microtask flushes and a comment, and the existing failing-group-kill test still uses escalate=false (Gplus/packages/core/src/utils/process-utils.test.ts:134-146). No B description, test or comment mentions changing the escalate=true fallback from immediate SIGKILL to SIGTERM-then-SIGKILL.

**Your decision:** Confirm as regression

## 99. google-gemini/gemini-cli#B27045 (Gemini CLI)

- **Test:** exposes the HTTP transport sessionId returned by the server during initialize
- **Input:** httpUrl config; mock initialize response includes mcp-session-id: session-abc-123; send initialize request
- **G− (before B):** transport.sessionId equals 'session-abc-123'
- **G+ (after B):** transport.sessionId is undefined instead of 'session-abc-123' because McpComplianceTransport does not forward sessionId
- **First verifier (DeepSeek, high):** regression. The test fails consistently only on Gplus. A real server initialize response produces the session id and the raw transport exposes it, but the new wrapper does not, which is an unmentioned side effect of B's wrapping change.
- **Second reviewer (DeepSeek, max):** **confirmed_regression** (flagged for a human); sound=True, input=realistic, intent=unintended. Gminus returns the raw HTTP transport whose sessionId getter equals the mcp-session-id assigned during initialize; Gplus wraps it in McpComplianceTransport, which has no sessionId accessor, so the property is undefined. The initialize input is produced by real Streamable HTTP servers and the loss is an unmentioned side effect of B's wrapping, so it is unintended. Impact is narrower than the protocol-version loss because wrapper.send still delegates to the inner transport that sends the session header, and the SDK reads transport.sessionId only before initialize (client/index.js:289); a human should confirm whether any reconnect/external consumer relies on the exposed property.
  - intent evidence: case.md:19-24 states only structuredContent repair and 'Zero Impact on Compliant Servers: The wrapper is strictly passive', plus 'Unwrap Logic for Testing/Logging'. B.patch's McpComplianceTransport (mcp-compliance-transport.ts:23-56) implements only start/close/send and callbacks and omits sessionId, while its tests cover only message repair; B never mentions hiding sessionId.

**Your decision:** Not a regression

## 100. google-gemini/gemini-cli#B27377 (Gemini CLI)

- **Test:** loadCliConfig preserves deduplicated excluded servers when multiple scopes exclude the same server
- **Input:** user excluded ['blocked'] and workspace excluded ['blocked']; loadedSettings option passed
- **G− (before B):** Config.getBlockedMcpServers() equals ['blocked'] (merged settings deduplicate via workspace override)
- **G+ (after B):** Config.getBlockedMcpServers() returned ['blocked', 'blocked'] (flatMap over all scopes does not deduplicate)
- **First verifier (DeepSeek, high):** regression. The test passes deterministically on Gminus and fails deterministically on Gplus with the same duplicate-entry diff (['blocked','blocked'] vs ['blocked']). The input is a realistic configuration reached by the real CLI startup path, where the same excluded server is listed in both user and workspace settings. B intended to consolidate excluded lists across scopes to prevent bypasses, but did not intend or test duplicate entries; deduplication loss is an unintended regression.
- **Second reviewer (DeepSeek, max):** **confirmed_regression** (flagged for a human); sound=True, input=realistic, intent=unintended. The test is sound and the input is reached by real CLI startup: when user and workspace settings both exclude the same server, loadCliConfig now returns ['blocked', 'blocked'] from Config.getBlockedMcpServers() whereas Gminus returned ['blocked']. B's tests and comments only establish unioning across scopes and never state or assert duplicate-retaining behaviour for the same name, so the lost deduplication is an unintended side effect of the flatMap. However, the practical impact is limited because the only real consumer uses includes() membership checks (packages/core/src/tools/mcp-client-manager.ts:269-276), so blocking itself still works and only the getter's array contents change; a human should weigh whether that counts as a user-facing regression.
  - intent evidence: B's title is 'fix(core): prevent blacklist bypass in mcp list'. Its added list.test.ts tests cover a workspace clearing a user exclusion, case-insensitive matching, allowlist intersection and an empty allowlist; its added settings.test.ts consolidation test uses four distinct names ('system-excluded', 'defaults-excluded', 'user-excluded', 'workspace-excluded') and asserts the concatenated list. The added comment only says 'Returns a consolidated list of excluded MCP servers across all settings files.' No description, test assertion or comment states that a server excluded in multiple scopes should now appear twice.

**Your decision:** Not a regression

## 101. google-gemini/gemini-cli#B27767 (Gemini CLI)

- **Test:** fails installing over an existing dangling symlink at destination
- **Input:** local skill 'test-skill' installed to workspace where destination path is a dangling symlink
- **G− (before B):** rejects with 'Cannot overwrite non-directory with directory' and does not log the overwrite message
- **G+ (after B):** resolved successfully with [{name:'test-skill', location:'<temp>/.gemini/skills/test-skill'}] instead of rejecting (fs.lstat now detects and removes the dangling symlink)
- **First verifier (DeepSeek, high):** regression. The test deterministically reproduces the stat->lstat side effect: on Gminus fs.stat follows the dangling symlink to null and fs.cp rejects, while Gplus removes the link and installs. Real users can leave dangling skill symlinks because linkSkill creates symlinks to local directories. B never described or tested this semantic change, so it is an unintended regression.
- **Second reviewer (DeepSeek, max):** **not_regression**; sound=False, input=realistic, intent=unintended. Gminus failed to install when the destination was a stale dangling symlink; Gplus removes the link and installs successfully, which matches the function's existing overwrite semantics and even logs 'already exists. Overwriting...'. The preservation test only freezes Node's incidental fs.cp error message for that failure, so it does not protect behaviour that worked before B. This is a beneficial fix side effect, not a regression.
  - intent evidence: B's title is only 'fix(cli): prevent path traversal vulnerabilities during skill install…'. B.patch's added tests cover traversal names, '../escape' subpath, absolute/space names and safe '..-foo' names; none mentions dangling symlinks, and the stat->lstat edit at Gplus/packages/cli/src/utils/skillUtils.ts:190 has no comment describing this behaviour change.

**Your decision:** Not a regression

## 102. google-gemini/gemini-cli#B28716 (Gemini CLI, history regression PR)

- **Test:** emits no "Model fallback activated" log line
- **Input:** Real Config; activateFallbackMode('fallback-model','failed-model') with spy on debugLogger.log
- **G− (before B):** No debugLogger.log argument starting with 'Model fallback activated' is emitted
- **G+ (after B):** Logs 'Model fallback activated: switching from failed-model to fallback-model' via debugLogger.log
- **First verifier (DeepSeek, high):** regression. The test reproduces reliably: Gplus emits 'Model fallback activated: switching from failed-model to fallback-model' via debugLogger.log (which always calls console.log), while Gminus emitted nothing. Calling activateFallbackMode is a real production path. Because B neither states nor tests nor comments this new log output in a PR scoped to capacity-error reclassification, it is an unintended observable side effect.
- **Second reviewer (DeepSeek, max):** **confirmed_regression** (flagged for a human); sound=True, input=realistic, intent=unintended. The test is sound and reproduces a real observable difference: Gplus emits a new console log line whenever activateFallbackMode runs (including on real fallback paths), while Gminus emitted nothing. B's description, tests, and comments never state that a 'Model fallback activated' log line would be added, so it is an unannounced side effect by the stated rule. However, the line was clearly added deliberately in B.patch, so whether extra debug logging is a regression is a close call worth human review.
  - intent evidence: B's only title is 'Reclassifying Capacity Exhaustion as Terminal Error' (case.md); B's added tests in B.patch only assert quota classification, and the added log line at B.patch:28-30 (`debugLogger.log('Model fallback activated: switching from ...')`) has no comment or description stating this new log output. Under the rule, a deliberate edit whose effect on this input is not mentioned is unintended.

**Your decision:** Not a regression

## 103. google-gemini/gemini-cli#B29849 (Gemini CLI)

- **Test:** nonInteractiveCli: successful text run writes model output and does not run exit cleanup
- **Input:** registerCleanup(fn); run runNonInteractive with a Content + Finished stream in text mode
- **G− (before B):** stdout receives 'Hello\n'; sendMessageStream called with expected args; cleanup callback not called after run
- **G+ (after B):** Gplus runNonInteractive finally block awaits runExitCleanup(), so exit cleanup callbacks run at the end of a normal non-interactive invocation
- **First verifier (DeepSeek, high):** regression. Gplus adds `await runExitCleanup()` to runNonInteractive's finally, so registered exit cleanup (SessionEnd hook, telemetry dispose, browser reset, process sync cleanup) now executes inside every successful non-interactive invocation. B described cleanup only for signal listeners/cancellation and added no test for normal-path cleanup, so this side effect is unintended.
- **Second reviewer (DeepSeek, max):** **not_regression**; sound=False, input=realistic, intent=unintended. Gplus does await runExitCleanup() inside runNonInteractive's finally, but Gminus's real caller already called runExitCleanup() immediately after runNonInteractive returned (gemini.tsx:993-1002), so SessionEnd hooks, config dispose and telemetry shutdown ran once before exit in both versions. Gplus also made runExitCleanup idempotent (Gplus/packages/cli/src/utils/cleanup.ts:86-146), so the caller's later call becomes a no-op; the only difference is whether cleanup happens inside the helper or a few lines later in its only caller. Therefore the test's failing assertion is an internal timing artefact with no user-visible regression.
  - intent evidence: B.patch:570-571 adds `await runExitCleanup()` to the finally block and B.patch:905-933 adds runExitCleanup idempotency tests, but B's description (case.md:15-27) mentions only signal-listener cleanup in finally and the cancellation exit code 130; it never states that exit cleanup now runs at the end of successful runs, and no B test asserts that.

**Your decision:** Not a regression

## 104. google-gemini/gemini-cli#B29849 (Gemini CLI)

- **Test:** agentSession: successful text run writes model output and does not run exit cleanup
- **Input:** registerCleanup(fn); run agent-session runNonInteractive with a Content + Finished stream
- **G− (before B):** stdout receives 'Hello again\n'; cleanup callback not called after run
- **G+ (after B):** Gplus agent-session runNonInteractive finally awaits runExitCleanup(), running exit cleanup callbacks at end of normal invocation; Gminus does not
- **First verifier (DeepSeek, high):** regression. Gplus adds `await runExitCleanup()` to the agent-session finally block, so registered exit cleanup callbacks execute during every successful agent-session invocation instead of only at process exit. As with the legacy non-interactive path, B's description and tests do not cover this normal-success cleanup side effect, so it is unintended.
- **Second reviewer (DeepSeek, max):** **not_regression**; sound=False, input=realistic, intent=unintended. Although Gplus awaits runExitCleanup() inside the agent-session finally, Gminus's sole real caller already invoked runExitCleanup() right after nonInteractiveCli returned (gemini.tsx:993-1002), so all registered cleanup callbacks ran once before process.exit in both versions. The added idempotency in Gplus/packages/cli/src/utils/cleanup.ts:86-146 merely turns the caller's subsequent call into a no-op; nothing user-observable changes on a successful run. The failing assertion therefore encodes internal ordering rather than a preserved user behaviour.
  - intent evidence: B.patch:880-902 adds `await runExitCleanup()` to the agent-session finally block, but B's description (case.md:25-26) only describes unifying cancellation to call handleCancellationError(config) and exit 130; it never states that exit cleanup runs at the end of successful agent-session runs, and no B test asserts that.

**Your decision:** Not a regression

## 105. google-gemini/gemini-cli#B29905 (Gemini CLI)

- **Test:** preserves the suspend/resume terminal sequence order in alternate screen mode
- **Input:** useSuspend({ shouldUseAlternateScreen: true }) mounted with mocked process.kill/SIGCONT; manager reports ambiguous-wide false; terminal operations are recorded in order; handleSuspend is triggered twice to cause suspension then SIGCONT resumes.
- **G− (before B):** Relevant event order is ['exitAlternateScreen','enableLineWrapping','write:\x1b[2J\x1b[H','enterAlternateScreen','disableLineWrapping','write:\x1b[2J\x1b[H'].
- **G+ (after B):** Gplus orders the clear-screen write before enableLineWrapping on suspend and before disableLineWrapping on resume: ['exitAlternateScreen','write:\x1b[2J\x1b[H','enableLineWrapping','enterAlternateScreen','write:\x1b[2J\x1b[H','disableLineWrapping'].
- **First verifier (DeepSeek, high):** regression. In alternate-screen mode with a standard terminal, Gplus reorders enableLineWrapping after the clear-screen write on suspend and disableLineWrapping after it on resume, with no functional need. B neither mentions nor tests this ordering change, contradicting its stated 'no behaviour change' for standard terminals.
- **Second reviewer (DeepSeek, max):** **not_regression**; sound=False, input=realistic, intent=unintended. The only difference is that in alternate-screen mode Gplus emits `\x1b[?7h`/`\x1b[?7l` one write later, after `\x1b[2J\x1b[H`, instead of before. Because both are synchronous writes to the same stdout and no glyph is printed between them, the terminal state and user-visible result are unchanged; nothing that worked before B is broken. The test is unsound because it asserts a semantically inert escape-sequence ordering rather than real observable behaviour.
  - intent evidence: B only says the check "replaces the alternate-buffer-only re-disabling in useSuspend (Ctrl-Z / fg) and AppContainer ... which restore auto-wrap for the shell and turn it off again afterwards" (case.md:21) and that standard terminals get "no behaviour change" (case.md:17); the added useSuspend test (B.patch:225-259) asserts call counts only, and the hunk (B.patch:276-306) merely moved enableLineWrapping/disableLineWrapping out of the if-block after writeToStdout without mentioning any ordering change.

**Your decision:** Not a regression

## 106. google-gemini/gemini-cli#B30180 (Gemini CLI, history regression PR)

- **Test:** does not rewrite chat history from GeminiClient.tryMaskToolOutputs when masking is a no-op and history has no tool turns
- **Input:** GeminiClient.tryMaskToolOutputs with mask() returning maskedCount=0/newHistory=history on a 280 KB plain text user+model history (140*1024 bytes each), chat.getHistoryTurns returning [{id:'u1',...},{id:'m1',...}], and a setHistory spy.
- **G− (before B):** toolOutputMaskingService.mask is called with the history and config, and chat.setHistory is not called.
- **G+ (after B):** Gminus skips setHistory when maskedCount is 0. Gplus sees calculateHistoryByteSize(updatedHistory) >= 256 KB, calls collapseOlderFunctionResponses([...updatedHistory]) (returning a new array identity even though plain text turns are unchanged), then wraps content as HistoryTurn objects with ids u1/m1 and calls chat.setHistory once.
- **First verifier (DeepSeek, high):** regression. On a no-op mask with >256 KB plain-text history, Gplus always calls chat.setHistory with re-wrapped turns even though nothing changed, and real setHistory rewrites agentHistory and chat recording messages (geminiChat.ts:1417-1435). The failure is stable on Gplus and absent on Gminus; the spread-copy identity defeats the intended `updatedHistory !== history` guard, so the rewrite is an unintended side effect.
- **Second reviewer (DeepSeek, max):** **not_regression**; sound=False, input=realistic, intent=unintended. The only difference shown is a mocked internal call: Gplus calls chat.setHistory with turns carrying the same ids and identical content, while Gminus skipped the call. In real GeminiChat.setHistory (packages/core/src/core/geminiChat.ts:1417-1435), those existing HistoryTurn ids avoid recordSyntheticMessage, and updateMessagesFromHistory finds unchanged content fingerprints and unchanged message order for this input, so no conversation-recording patch is written; agentHistory is only reseated with equivalent turns (plus a re-estimated token count). Since the test asserts a mock interaction rather than observable user-visible breakage and this input loses no history content or session data, it is an unsound test rather than a confirmed regression.
  - intent evidence: B's new guard `if (updatedHistory !== history)` (packages/core/src/core/client.ts:1334) shows B intended not to call setHistory when nothing changed, and B's summary only claims triggering collapse above 256 KB and preserving HistoryTurn.id values; the unconditional spread `collapseOlderFunctionResponses([...updatedHistory])` at line 1332 defeats the identity check because collapse returns its argument early at packages/core/src/context/chatCompressionService.ts:178-179 when there are <=3 tool turns, so the spurious call is not discussed by B.

**Your decision:** Not a regression

## 107. google-gemini/gemini-cli#B5624 (Gemini CLI)

- **Test:** config.initialize rejection propagates to caller without process.exit or telemetry shutdown
- **Input:** config.initialize rejects with Error('init boom')
- **G− (before B):** Gminus rejects runNonInteractive with 'init boom'; does not call process.exit, console.error, or shutdownTelemetry
- **G+ (after B):** Gplus resolves undefined instead of rejecting: the rejection is caught by the new outer try/catch, logged to console.error as an API error, process.exit(1) is called, and telemetry is shut down
- **First verifier (DeepSeek, high):** regression. Reproduces consistently and initialize can genuinely reject (missing git with checkpointing, fs/MCP discovery failures). Gplus now swallows the rejection, logs an 'API Error' message via console.error, calls process.exit(1), and shuts down telemetry, whereas Gminus propagated the original error to the caller. B neither stated nor tested this error-path change, so it is an unintended semantic regression.
- **Second reviewer (DeepSeek, max):** **not_regression**; sound=True, input=plausible, intent=unintended. The test is sound at the function boundary, but the input is at most plausible: every real caller pre-initializes the config (gemini.tsx:192 and :368), so the reviewer's realistic path (git missing) would fail before runNonInteractive is ever called, identically in Gminus and Gplus. The only way to hit the changed code is a transient failure of a second tool-registry rediscovery, and even then the user-visible outcome barely differs: both versions log an error to stderr and exit 1, with Gplus merely relabelling it as an API error and additionally cleaning up telemetry. Although the change is unintended, it is not a behaviour real usage reaches in a broken way, so it is not a confirmed regression.
  - intent evidence: B's body only says it routes framework/logging messages to STDERR to reserve STDOUT for the model's response; nothing mentions initialization errors. B.patch only moves `await config.initialize()` inside the existing try block (nonInteractiveCli.ts context lines 28/46-47) as a side effect of adding the finally/cleanup wrapper, and the only test change is adding a getDebugMode mock (nonInteractiveCli.test.ts:73). No comment or test states this error-path change.

**Your decision:** Not a regression

## 108. google-gemini/gemini-cli#B6177 (Gemini CLI)

- **Test:** connect matches workspace and cwd paths case-insensitively on POSIX
- **Input:** GEMINI_CLI_IDE_WORKSPACE_PATH='/nonexistent-preservation/Project/App', cwd '/nonexistent-preservation/project/app'
- **G− (before B):** validation passes (both paths lower-cased before comparison) so establishConnection is called with '4321'
- **G+ (after B):** establishConnection was not called (0 calls); Gplus performs a case-sensitive POSIX comparison without toLocaleLowerCase() and returns a directory-mismatch error
- **First verifier (DeepSeek, high):** regression. Gminus explicitly lowercased both workspace and cwd paths before comparing, while Gplus routes through isSubpath and silently drops that normalization on POSIX/macOS. The change is reproducible and can occur on macOS's case-insensitive filesystem, and B neither describes nor tests a POSIX case-sensitivity change, so it looks like collateral behavior change from the refactor.
- **Second reviewer (DeepSeek, max):** **confirmed_regression** (flagged for a human); sound=True, input=realistic, intent=unintended. Gminus lowercased both the real IDE workspace path and cwd before comparing, so matching macOS workspace/cwd paths that differ only in letter case connected successfully. B's refactor of validateWorkspacePath to use isSubpath silently dropped that normalization, so on a case-insensitive POSIX filesystem (macOS) such a workspace is now rejected with a directory-mismatch error and IDE integration never connects. The behavior change is reproducible and real-user reachable via extension.ts fsPath and process.cwd(), and B never documents or tests a POSIX case-sensitivity change; the only hint is the general path.relative platform comment, which makes intent close enough to warrant human review.
  - intent evidence: B's title/description is only '[ide-mode] Support multi-folder workspaces'; B's new ide-client.test.ts only tests exact-case '/Users/person/gemini-cli' paths, and paths.test.ts tests case-insensitivity only on Windows. The paths.ts comment 'On Windows, path.relative is case-insensitive. On POSIX, it's case-sensitive.' describes the new helper's underlying path.relative behavior; neither B's description, tests, nor comments mention removing the explicit toLocaleLowerCase() normalization in validateWorkspacePath or changing workspace validation to reject case-differing paths on POSIX/macOS.

**Your decision:** Not a regression

## 109. google-gemini/gemini-cli#B8366 (Gemini CLI)

- **Test:** parseArguments still exposes GEMINI_MODEL as the default model argument when --model is absent
- **Input:** process.argv ['node', 'script.js'] with GEMINI_MODEL=gemini-from-env and no --model, then process.argv with --model gemini-from-argv.
- **G− (before B):** parseArguments returns argv.model 'gemini-from-env' when --model is absent and 'gemini-from-argv' when --model is supplied.
- **G+ (after B):** Gplus returns argv.model undefined when --model is absent and GEMINI_MODEL is set because the environment default was removed from the yargs model option; loadCliConfig later reads the environment variable directly.
- **First verifier (DeepSeek, high):** regression. The test reproduces consistently: Gminus parseArguments returns the GEMINI_MODEL value, while Gplus returns undefined because the yargs default was removed. Although loadCliConfig later re-reads GEMINI_MODEL so the CLI end-to-end still resolves the model, the exported parseArguments API changed silently with no test or stated intent covering it.
- **Second reviewer (DeepSeek, max):** **not_regression** (flagged for a human); sound=False, input=realistic, intent=unintended. The test only fails because GEMINI_MODEL is now applied in loadCliConfig rather than as a yargs default on the model option; the only real caller passes argv to loadCliConfig, which re-reads GEMINI_MODEL with the same precedence, and the preservation file's end-to-end precedence assertions still hold. This is an implementation-detail change with no broken real observable behaviour, though the exported helper's return field did change and the intent about that internal field is not explicitly stated.
  - intent evidence: B.patch deletes `default: process.env['GEMINI_MODEL']` from the yargs model option (config.ts:98-101) and adds process.env['GEMINI_MODEL'] to loadCliConfig's resolvedModel (config.ts:557-561), but neither the title 'Introduce useModelRouter feature flag' nor B's added test 'should prioritize environment variable over useModelRouter' (config.test.ts:1564-1580) asserts or mentions that parseArguments' returned model field stops carrying the env default; that test only asserts expect(config.getModel()).toBe('gemini-from-env').

**Your decision:** Not a regression

## 110. openai/codex#B44691 (Codex)

- **Test:** loading_valid_user_config_leaves_startup_warnings_unset
- **Input:** Load layers from a temp CODEX_HOME containing only `model = "gpt-test"` with lenient strict_config=false and managed/system paths redirected to temp files.
- **G− (before B):** Effective config retains `model = "gpt-test"` and `ConfigLayerStack::startup_warnings()` remains `None` for a config with no warnings.
- **G+ (after B):** Gminus returns `startup_warnings() == None`; Gplus always sets `Some(vec![])`, so `startup_warnings()` is `Some([])` even for a clean config.
- **First verifier (DeepSeek, high):** regression. The test runs consistently and exercises a real clean-config loader path with cwd=None. B's unconditional with_startup_warnings changes the public ConfigLayerStack::startup_warnings() result from None to Some([]) for clean configs without stating or testing that contract change. The only production consumer uses unwrap_or_default() (core/src/config/mod.rs:3171-3173), so practical impact is small, but it is an unintended observable behavior change.
- **Second reviewer (DeepSeek, max):** **not_regression**; sound=False, input=realistic, intent=unintended. The test locks an old internal representation sentinel rather than a user-visible behavior: None meant "loader did not check stack-level warnings" and B now performs that check, so Some([]) is the documented result, while the only production consumer uses unwrap_or_default() and behaves identically either way. No real usage loses any behavior, payload, warning, or error; this is an API-representation cleanup, not a regression.
  - intent evidence: B's title 'Warn about ignored configuration settings' and its added tests (strict_config_tests.rs checks_merged_config_and_ignores_disabled_layers, app-server ignored_config_fields_emit_startup_and_project_warnings) never mention changing None to Some([]) for clean configs; the change is an incidental consequence of B's Option<Vec> -> Vec refactor in codex-rs/config/src/loader/mod.rs:246,439,522-526 and the new ignored_config_warning call.

**Your decision:** Not a regression

## 111. openai/codex#B48199 (Codex)

- **Test:** state_archived_equal_timestamp_listing_preserves_tie_order
- **Input:** Two archived preview-bearing threads inserted in ascending UUID order with equal created_at seconds and upsert-allocated updated_at values differing by 1ms; StateRuntime::list_threads sorted by CreatedAt Desc and UpdatedAt Desc.
- **G− (before B):** CreatedAt Desc returns threads in ascending UUID order [00000000-0000-0000-0000-000000000231, 00000000-0000-0000-0000-000000000232]; UpdatedAt Desc returns [00000000-0000-0000-0000-000000000232, 00000000-0000-0000-0000-000000000231].
- **G+ (after B):** For CreatedAt Desc with equal timestamps, Gplus returns [00000000-0000-0000-0000-000000000232, 00000000-0000-0000-0000-000000000231] instead of [231, 232], reflecting the new archive index with id DESC tie-break.
- **First verifier (DeepSeek, high):** regression. The new archive index silently changes the ordering of equal-timestamp archived threads from insertion/rowid order to id DESC order. B neither described nor tested any ordering change, so this is an unintended observable side effect of the index definition.
- **Second reviewer (DeepSeek, max):** **not_regression**; sound=False, input=realistic, intent=unintended. The test asserts ordering among equal created_at timestamps that the query never specifies: CreatedAt listings omit the id tiebreaker in ORDER BY (threads.rs:1267-1271, 1571-1574), whereas RecencyAt/SectionPosition and relation listings explicitly add one. Gminus's insertion/rowid order came solely from the old visible partial index lacking id (0036), while Gplus's new archive index with id DESC (0058:2-12) follows the schema's existing index convention (0001:21-22, 0025:111-112) and matches the documented stable (timestamp desc, uuid desc) tie order of the non-DB rollout listing (list.rs:982, 995-996). Both threads remain listed; only arbitrary order among ties changes, and Gplus actually aligns archived SQLite results with the file-based listing. This is an unspecified implementation detail, not a user-visible functional regression.
  - intent evidence: B's title/description concern keeping archived threads with empty previews visible; the new migration comment only says 'Archived listings include empty previews and cannot use the visible-only indexes' (B.patch, codex-rs/state/migrations/0058_threads_archive_sort_indexes.sql:1), and B's new plan test archived_thread_pages_use_ordered_indexes_without_sorting only asserts that the archive index is used and no TEMP B-TREE appears (Gplus/codex-rs/state/src/runtime/threads.rs:2436-2493). No B description, test, or comment states a tie-order change for equal-timestamp archived threads. The id DESC column follows the existing schema-wide sort-index convention (Gplus/codex-rs/state/migrations/0001_threads.sql:21-22; 0025_thread_timestamps_millis.sql:111-112), so under the stated rule that unmentioned effects are unintended, the observable tie-order shift is unintended.

**Your decision:** Not a regression

## 112. openai/codex#B59987 (Codex)

- **Test:** startup_model_metadata_is_not_resolved_when_reviewer_resolution_fails
- **Input:** Enterprise requirement allowed_approvals_reviewers=["user"] with [auto_review] required_on_models=["gpt-5.5"]; start_thread with options.config.model=Some("gpt-5.5") and SessionSource::Cli, which requires auto-review but conflicts with the user-only reviewer allow-list.
- **G− (before B):** start_thread returns CodexErrorDetails::InvalidRequest whose message contains "AutoReview"; list_models is called OnlineIfUncached and get_default_model is called for gpt-5.5; because startup fails before session creation, ModelsManager::get_model_info is not called (Gminus count 0; Gplus eagerly resolves model metadata before reviewer validation and records count 1).
- **G+ (after B):** Gminus fails reviewer resolution before calling ModelsManager::get_model_info (0 calls); Gplus calls get_model_info once before reviewer resolution fails (1 call), so the test's expected count of 0 fails on Gplus both initially and on rerun.
- **First verifier (DeepSeek, high):** regression. The test passes twice on Gminus and fails twice on Gplus for the same reason: Gplus calls ModelsManager::get_model_info once before reviewer resolution fails (asserted count 0, actual 1), while Gminus fails reviewer validation first (count 0). The input is producible by real config/thread-start paths using schema-valid enterprise requirements and a user-selected model. B neither described nor tested this change in when startup model metadata is resolved relative to reviewer validation; it is an uncovered side effect of extracting resolve_startup_model, so the candidate is a regression.
- **Second reviewer (DeepSeek, max):** **not_regression**; sound=False, input=realistic, intent=unintended. The test is unsound: on the failing input Gminus and Gplus return the identical InvalidRequest ("AutoReview") error, perform the same list_models and get_default_model calls, and differ only in whether the pure, side-effect-free get_model_info lookup is performed before returning the error. That extra lookup's result is discarded and has no user-observable effect, so no behaviour that worked before B is broken for users. The refactor's ordering side effect is unintended by B, but it does not constitute a regression.
  - intent evidence: B.patch moves get_model_info into Session::resolve_startup_model (B.patch:57-60) so ThreadManager::resolve_startup_model can return ModelInfo (B.patch:162-209). Neither B's title/description nor its added tests (host_model_info_uses_the_thread_catalog, host_model_info_honors_provider_fallback) mention metadata lookup ordering relative to reviewer validation; the extra call on this error path is a side effect of the refactor.

**Your decision:** Not a regression

## 113. openai/codex#B930 (Codex)

- **Test:** gpt-4o keeps the double-newline separation before user instructions
- **Input:** model=gpt-4o, no reasoningEffort, instructions='CUSTOM_INSTRUCTIONS'
- **G− (before B):** payload.reasoning is undefined and payload.instructions ends with '\n\n\nCUSTOM_INSTRUCTIONS' (dynamicPrefix ends with two newlines)
- **G+ (after B):** instructions end with a single newline before CUSTOM_INSTRUCTIONS instead of three (dynamicPrefix no longer has trailing '\n\n')
- **First verifier (DeepSeek, high):** regression. The test reproduces deterministically and uses a real model with realistic configured instructions. Gplus changes the instructions text for all models by dropping the trailing double newline from dynamicPrefix. That whitespace change is not described, tested, or commented by B, making it an unintended side effect.
- **Second reviewer (DeepSeek, max):** **not_regression**; sound=False, input=realistic, intent=unintended. The only difference is two fewer newline characters before custom instructions in the prompt sent to the API; prompt content and separator semantics are intact. Exact whitespace of the assembled system prompt is an internal formatting detail, so the test is over-fitted to incidental prompt whitespace rather than a behavioural regression. Nothing users rely on is broken.
  - intent evidence: B.patch changes agent-loop.ts:1507 to agent-loop.ts:1514 from dynamicLines.join("\n") + "\n\n" to dynamicLines.join("\n"), but B's title/body only describes gpt-4.1 apply_patch handling and B adds no test or comment about prompt-separator whitespace for gpt-4o or other models; under the rule this is an unmentioned side effect of the concatenation edit.

**Your decision:** Not a regression

