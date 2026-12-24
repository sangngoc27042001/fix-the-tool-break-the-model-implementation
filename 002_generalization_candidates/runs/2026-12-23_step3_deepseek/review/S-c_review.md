# Scope batch S-c (31 events)

Question: Can the scope be settled from the code shown plus the PR text (and the repository, K1), or is the event really hard to code (unknown, S2)? If settled, which value?

Leave 'Your answer' empty to accept the suggestion.

## 1. QwenLM/qwen-code#B14043 (lean): suggest **expanded**

- B: https://github.com/QwenLM/qwen-code/pull/14043  A: https://github.com/QwenLM/qwen-code/pull/6436
- Repair action: when an outbound Markdown message exceeds the channel chunk budget, the program splits it into chunks while closing and reopening code fences so each chunk stays valid Markdown
- Why: The size trigger for WeCom is unchanged, but B routes both WeCom and DingTalk through the shared remark-based splitMarkdown; gh pr diff shows DingTalk's old splitter only tracked ``` fences, so long DingTalk messages with ~~~ fences (and other Markdown blocks both splitters broke) are now repaired. Nothing that was split before stops being split. It could be read as preserved under S5/K3 if the new structures count only as more work on messages that were already split.
- Evidence: `dingtalk/markdown.ts G-: const fenceCount = (line.match(/```/g) || []).length; G+: import { splitMarkdown } from '@qwen-code/channel-base/markdown-chunks';`
- Rule: R17, S4, K1 (gh pr diff 14043), S5/K3 considered; DeepSeek runs: unknown,preserved,preserved
- Your answer: 

## 2. QwenLM/qwen-code#B4890 (lean): suggest **contracted**

- B: https://github.com/QwenLM/qwen-code/pull/4890  A: https://github.com/QwenLM/qwen-code/pull/3093
- Repair action: when a session's recorded cwd hashes to a project other than the current one, the program skips or rejects that session
- Why: Several direct hash checks become sessionBelongsToCurrentProject, whose body (read with gh api) also accepts a session whose runtime-status workDir hashes to the current project. Such sessions (relocated with the new /cd) are no longer rejected, and no new rejection case is added. It could be read as preserved if those sessions are seen as a case that did not exist before /cd.
- Evidence: `if (getProjectHash(recordCwd) === this.projectHash) return true; ... return status?.sessionId === sessionId && getProjectHash(status.workDir) === this.projectHash;`
- Rule: R3, R2, K1 (gh api sessionService.ts at 2cfa32f); DeepSeek runs: unknown,unknown,contracted
- Your answer: 

## 3. QwenLM/qwen-code#B969 (lean): suggest **bidirectional**

- B: https://github.com/QwenLM/qwen-code/pull/969  A: https://github.com/QwenLM/qwen-code/pull/930
- Repair action: when grep search output exceeds a result or character limit, the program truncates it and appends a truncation notice
- Why: B copies A's 20,000-character safety net into grep.ts (entered: very long output with few matches is now cut). It also removes grep.ts's default 20-match cap, so results over 20 matches without an explicit limit are no longer truncated (left; the PR body says maxResults was removed). If the action is only A's character cap, the scope would be expanded.
- Evidence: `G-: const maxResults = this.params.maxResults ?? 20; G+: if (this.params.limit !== undefined && rawMatches.length > this.params.limit) ... if (grepOutput.length > MAX_LLM_CONTENT_LENGTH)`
- Rule: S3, R3, boundary pattern 3, K1 (gh pr diff 969 for ripGrep.ts); DeepSeek runs: bidirectional,bidirectional,unknown
- Your answer: 

## 4. anomalyco/opencode#B65091 (lean): suggest **contracted**

- B: https://github.com/anomalyco/opencode/pull/65091  A: https://github.com/anomalyco/opencode/pull/63002
- Repair action: when a page asks for a new tab/window without a user gesture, the program blocks it as a pop-up (deny + "Pop-up blocked" notice)
- Why: windowOpening (via gh pr diff) still blocks reported requests by popupActivated as before, but requests with no report now open when they are the person's own link press (middle-click, Ctrl/Cmd+click, modified Enter). The PR table says made-up clicks stay blocked "as on dev", so nothing new enters. Lean because if the action were framed as opening the tab, it would be expanded.
- Evidence: `if (!(request.report ? popupActivated(request.report, request.url) : linkPressed(request))) return { type: "block" }`
- Rule: K1, R3, boundary 6, S3; DeepSeek runs: bidirectional,unknown,bidirectional
- Your answer: 

## 5. anomalyco/opencode#B66856 (lean): suggest **bidirectional**

- B: https://github.com/anomalyco/opencode/pull/66856  A: https://github.com/anomalyco/opencode/pull/54981
- Repair action: when ripgrep's archive is extracted on Windows, the program uses System32 bsdtar (tar.exe) run from the temp dir instead of PowerShell
- Why: The new extraction() helper (via gh pr diff) chooses bsdtar by host platform (win32) instead of by zip extension. It is also called from the new release build script (script/ripgrep.ts), so a Windows build host now runs it, for tar.gz assets too: entered. Release builds now carry a bundled rg, so Windows users of a release no longer download and extract at runtime: left. Lean: one could also say the runtime trigger is unchanged and only moved (preserved, R11).
- Evidence: `release.ts: if (process.platform === "win32") return { command: ..."System32", "tar.exe"... }; binary.ts: if (bundled) return yield* installBundled(bundled)`
- Rule: K1, S2, S4, R2, R11, boundary 3; DeepSeek runs: unknown,unknown,unknown
- Your answer: 

## 6. google-gemini/gemini-cli#B11624 (lean): suggest **contracted**

- B: https://github.com/google-gemini/gemini-cli/pull/11624  A: https://github.com/google-gemini/gemini-cli/pull/3662
- Repair action: when a Google OAuth request hits a quota 429, the program calls the fallback handler and stops retrying if the handler declines (no auto-run on Flash)
- Why: G+ (shown) drops the message checks and the 'two consecutive 429s' fallback, leaving fallback only for errors classifyGoogleError types as Terminal/RetryableQuotaError. The classifier (via gh pr diff) needs a parsed Google API error with QuotaFailure/ErrorInfo/RetryInfo details, so plain 429s and message-only quota errors no longer reach the fallback. Lean: a few structured 429s that G- missed might now enter (bidirectional), and the classifier is complex.
- Evidence: `G-: if (consecutive429Count >= 2 && onPersistent429 && authType === LOGIN_WITH_GOOGLE); G+: if (classifiedError instanceof TerminalQuotaError) {...}; classify: if (!googleApiError || code !== 429) return error`
- Rule: K1, S2, R2, R3, boundary 7; DeepSeek runs: unknown,unknown,unknown
- Your answer: 

## 7. Kilo-Org/kilocode#B12871 (sure): suggest **expanded**

- B: https://github.com/Kilo-Org/kilocode/pull/12871  A: https://github.com/Kilo-Org/kilocode/pull/10482
- Repair action: when CLI source inputs (including packages/kilo-indexing) are uncommitted or changed since the recorded build, the program treats the bundled CLI binary as stale and rebuilds it
- Why: B replaces the hard-coded package list with a dependency-graph walk from opencode plus root files, branch, env vars, target and compiled kind; gh shows packages/opencode/package.json still depends on kilo-indexing, core, kilo-gateway and sandbox, so the old packages stay covered and new inputs enter. The dirty check now hashes the diff instead of always rebuilding, which only stops rebuilding an unchanged dirty tree twice (not a real use case leaving).
- Evidence: `for (const dir of [opencodeDir, join(packagesDir, "kilo-console")]) ... visit(pkg.name); return input !== hash || target !== platformTag() || (compiledOnly && kind !== "compiled")`
- Rule: K1 (gh api packages/opencode/package.json at bc8d9c9), S1, S2 not met; DeepSeek runs: expanded,unknown,expanded
- Your answer: 

## 8. Kilo-Org/kilocode#B9746 (sure): suggest **expanded**

- B: https://github.com/Kilo-Org/kilocode/pull/9746  A: https://github.com/Kilo-Org/kilocode/pull/9556
- Repair action: when the user replies "always" to a permission request, the program auto-resolves other pending requests that the approved rules cover, skipping config-protected requests and requests a hard Ask/Plan rule vetoes
- Why: G- drained only pending requests of the same session; G+ calls drainCovered, whose body (read with gh) loops over all pending entries with the same config-protection and hard-deny checks, so sibling-session requests enter and nothing that drained before stops draining.
- Evidence: `G-: if (item.info.sessionID !== existing.info.sessionID) continue; G+: // drain covered permissions across sibling Agent Manager sessions; yield* drainCovered(pending, approved, DeniedError)`
- Rule: S4, K1 (gh api src/kilocode/permission/drain.ts at 80535d4), R2; DeepSeek runs: expanded,expanded,expanded
- Your answer: 

## 9. OpenHands/OpenHands#B14677 (sure): suggest **preserved**

- B: https://github.com/OpenHands/OpenHands/pull/14677  A: https://github.com/OpenHands/OpenHands/pull/14675
- Repair action: when a settings diff changes agent_kind to a different variant, the program replaces the base settings with a fresh base for the new kind instead of deep-merging across the union
- Why: B only delegates the same two variant-switch merges (OrgStore._merge_and_validate_settings and Settings.update) to the SDK helper; the PR title says delegation and the docstring states the helper replaces on agent_kind change, so the same situations run the action at the same call sites.
- Evidence: `TITLE B: refactor(settings): delegate agent-settings merge to SDK apply_agent_settings_diff; docstring: "owns the discriminated-union merge (replace on agent_kind change, deep-merge within a variant)"`
- Rule: R11 (move/delegation -> preserved), R5, S4; DeepSeek runs: preserved,unknown,preserved
- Your answer: 

## 10. OpenHands/OpenHands#B19436 (sure): suggest **expanded**

- B: https://github.com/OpenHands/OpenHands/pull/19436  A: https://github.com/OpenHands/OpenHands/pull/16701
- Repair action: when profile discovery fails while persisting a home-page ACP pick, the program propagates the error instead of falling back to writing legacy agent_settings
- Why: B moves the no-fallback persist into the shared persistHomeAcpSelection and widens its selection type to acp_effort; the cut file use-switch-acp-effort.ts (read with gh pr diff) calls it for home-page effort picks, so a new situation enters while the model-pick path is unchanged.
- Evidence: `use-switch-acp-effort.ts (B): await persistHomeAcpSelection(queryClient, backend.id, orgId, { acp_effort: effort });`
- Rule: R1, S4, K1 (gh pr diff 19436); DeepSeek runs: unknown,unknown,expanded
- Your answer: 

## 11. OpenHands/OpenHands#B7578 (sure): suggest **expanded**

- B: https://github.com/OpenHands/OpenHands/pull/7578  A: https://github.com/OpenHands/OpenHands/pull/7353
- Repair action: when the event history contains a CondensationAction, the program drops the forgotten events and inserts the summary when building the View sent to the LLM
- Why: G- applied View.from_events only inside RollingCondenser.condense; G+ makes Condenser.condensed_history pass state.view to every condenser, and the cut State.view (read with gh pr diff) calls View.from_events(self.history). The context-window handler also now emits a CondensationAction, so more situations run the action and none leave.
- Evidence: `G+: return self.condense(state.view); state.py (B): self._view = View.from_events(self.history); agent_controller: CondensationAction(forgotten_events_start_id=min(forgotten_event_ids), ...)`
- Rule: S4, R1, K1 (gh pr diff 7578); DeepSeek runs: unknown,expanded,unknown
- Your answer: 

## 12. QwenLM/qwen-code#B14702 (sure): suggest **expanded**

- B: https://github.com/QwenLM/qwen-code/pull/14702  A: https://github.com/QwenLM/qwen-code/pull/11924
- Repair action: when recovering or stripping orphaned history, the program slices the history at a recovery boundary so completed Goal turns (and earlier structural entries) are not retried or popped
- Why: The cut helper recoveryHistoryBoundary (read with gh pr diff) returns max(startup/compressed-context prefix, completedToolCallBoundary(...)), so every old boundary still applies and histories with a compressed-context prefix now get a boundary too. This matches the PR title.
- Evidence: `recoveryHistoryBoundary: let prefix = getStartupContextLength(history, { includeCompressed: true }); ... return Math.max(prefix, completedToolCallBoundary(history, toolCallIds));`
- Rule: K1 (gh pr diff 14702), R11 (added cases), R2; DeepSeek runs: unknown,unknown,unknown
- Your answer: 

## 13. QwenLM/qwen-code#B16413 (sure): suggest **expanded**

- B: https://github.com/QwenLM/qwen-code/pull/16413  A: https://github.com/QwenLM/qwen-code/pull/9235
- Repair action: when an available_commands_update snapshot carries _meta.availableSkillDetails, the program strips the skill details from the frame (immutably, dropping an empty _meta)
- Why: The stripping predicate only moved, and the browser/SDK egress and replay arrays still strip. The cut EventBus code (read with gh pr diff) now also calls omitAvailableSkillDetails when events go into the replay ring and compaction engine, which is a new situation.
- Evidence: `eventBus.ts (B): retained = omitAvailableSkillDetails(event); ... this.ring.push({ event: retained, bytes: retainedBytes });`
- Rule: S4, R1, K1 (gh pr diff 16413); DeepSeek runs: unknown,unknown,expanded
- Your answer: 

## 14. QwenLM/qwen-code#B16423 (sure): suggest **expanded**

- B: https://github.com/QwenLM/qwen-code/pull/16423  A: https://github.com/QwenLM/qwen-code/pull/11812
- Repair action: when globalThis.crypto.randomUUID is not a function, the program builds a lowercase UUID v4 from crypto.getRandomValues bytes
- Why: B renames the helper to createDaemonRequestId and keeps the two old call sites. The cut new methods (read with gh pr diff) call it to make Skill-archive install attempt IDs, so ID generation in non-secure contexts now also runs on those paths.
- Evidence: `installSkillArchiveToPath (B): const attemptId = (request.attemptId ?? createDaemonRequestId()).toLowerCase();`
- Rule: S4, R1, K1 (gh pr diff 16423); DeepSeek runs: unknown,unknown,preserved
- Your answer: 

## 15. QwenLM/qwen-code#B17863 (sure): suggest **expanded**

- B: https://github.com/QwenLM/qwen-code/pull/17863  A: https://github.com/QwenLM/qwen-code/pull/4572
- Repair action: when in AUTO mode a tool call would be allowed but is a protected self-modification or classify-all-shell case, the program overrides the allow and forces Auto Mode classifier review
- Why: The new helper body (read with gh api) ORs invocation.requiresAutoReviewOnAllow() with the two old predicates, so all old protected-write and classify-all-shell cases remain and invocations such as create_sub_session that request review enter.
- Evidence: `return ( invocation.requiresAutoReviewOnAllow?.() === true || shouldForceAutoModeReviewForAllow(ctx, config.getCwd()) || shouldClassifyAllShellForAutoMode(toolName, config) );`
- Rule: K1 (gh api autoMode.ts at 930a1b3), R11 (added cases), R5; DeepSeek runs: unknown,unknown,expanded
- Your answer: 

## 16. QwenLM/qwen-code#B19512 (sure): suggest **expanded**

- B: https://github.com/QwenLM/qwen-code/pull/19512  A: https://github.com/QwenLM/qwen-code/pull/5111
- Repair action: when microcompaction selects an old compactable tool result or media part, the program replaces it with a cleared placeholder (or strips nested media)
- Why: The live clearing triggers and part predicates are unchanged; clearPart is only extracted. The cut caller (read with gh pr diff) replays recorded microcompaction edits through clearPart when session history is rebuilt on resume, so the clearing now also runs on resume.
- Evidence: `session-api-history.ts (B): if (record.subtype === 'microcompaction') { ... replayMicrocompactionEdits(this.history, payload.edits); }`
- Rule: S4, R1, K1 (gh pr diff 19512); DeepSeek runs: unknown,expanded,expanded
- Your answer: 

## 17. QwenLM/qwen-code#B4716 (sure): suggest **expanded**

- B: https://github.com/QwenLM/qwen-code/pull/4716  A: https://github.com/QwenLM/qwen-code/pull/3481
- Repair action: when launching the browser fails, the program catches the failure and tells the user to open the URL manually instead of crashing
- Why: OAuth now goes through openBrowserSecurely, whose body (read with gh api) catches spawn 'error' events and exec failures and logs 'Please open this URL manually', so the old headless spawn-error case is still handled. /bug, /docs and /insight now also use the safe launcher with their own catch, as the PR body states.
- Evidence: `BODY B: replace direct `open` calls in `/bug`, `/docs`, and `/insight` with the existing `openBrowserSecurely()` path; launcher: child.once('error', ...) -> 'open this URL manually'`
- Rule: R1, S4, K1 (gh api secure-browser-launcher.ts at adbdff8), R2; DeepSeek runs: unknown,unknown,unknown
- Your answer: 

## 18. QwenLM/qwen-code#B6846 (sure): suggest **expanded**

- B: https://github.com/QwenLM/qwen-code/pull/6846  A: https://github.com/QwenLM/qwen-code/pull/6111
- Repair action: when a vision bridge run is not skipped or egress occurred, the program reports the bridge outcome (and any data egress) to the user in a notice
- Why: B moves the notice formatter to core, and the Session.ts guard is unchanged. The cut read-file.ts (read with gh pr diff) now runs the vision bridge for rendered PDF pages and attaches formatVisionBridgeNotice output, which is a new situation for the notice.
- Evidence: `read-file.ts (B): const bridgeResult = await runVisionBridge({ ... sourceContext }); const notice = formatVisionBridgeNotice(bridgeResult);`
- Rule: S4, R1, K1 (gh pr diff 6846); DeepSeek runs: unknown,preserved,preserved
- Your answer: 

## 19. aaif-goose/goose#B13487 (sure): suggest **expanded**

- B: https://github.com/aaif-goose/goose/pull/13487  A: https://github.com/aaif-goose/goose/pull/12993
- Repair action: when a provider has a catalog_provider_id, the program resolves the model's vision support against that catalog id instead of the raw provider name
- Why: The registry trigger stays Some(catalog_provider_id) and now calls the shared helper. The SDK's to_goose_model_config also calls it with declared.catalog_provider_id, which bindings.rs (read with gh api) fills from config.catalog_provider_id. So SDK declarative providers with a catalog id enter, which matches the PR title and A's open question.
- Evidence: `bindings.rs (B): let declared = DeclaredVision { catalog_provider_id: config.catalog_provider_id, ... }; .with_provider_vision_support(provider_name, declared.catalog_provider_id.as_deref())`
- Rule: S4, R1, K1 (gh api bindings.rs at ae3e8df); DeepSeek runs: expanded,expanded,expanded
- Your answer: 

## 20. aaif-goose/goose#B5257 (sure): suggest **expanded**

- B: https://github.com/aaif-goose/goose/pull/5257  A: https://github.com/aaif-goose/goose/pull/5149
- Repair action: when subagents should not be used (non-autonomous GOOSE_MODE), the program filters the subagent tools out of the fallback tool list
- Why: The helper not in the input (read via gh pr diff) still returns false when GOOSE_MODE != "auto", so no old case leaves, and it also returns false for models starting with "gemini", so Gemini in auto mode enters.
- Evidence: `should_enabled_subagents: if !is_autonomous { return false; } if model_name.starts_with("gemini") { return false; } true`
- Rule: K1, S2, R11 (settled from repo), boundary 6; DeepSeek runs: unknown,bidirectional,unknown
- Your answer: 

## 21. aaif-goose/goose#B7529 (sure): suggest **expanded**

- B: https://github.com/aaif-goose/goose/pull/7529  A: https://github.com/aaif-goose/goose/pull/2247
- Repair action: when the model is an OpenAI reasoning (o-series/gpt-5) model, the program sends the system prompt with role "developer", splits off the reasoning effort and uses max_completion_tokens
- Why: is_openai_reasoning_model (via gh pr diff) keeps the prefixes o1/o3/o4/gpt-5 and first strips "goose-"/"databricks-", so Databricks-hosted reasoning models enter; only "o2" goes, which is not a real model (boundary 8). max_completion_tokens is now sent for every model.
- Evidence: `REASONING_PREFIXES = ["o1","o3","o4","gpt-5"]; base = DATABRICKS_MODEL_NAME_PREFIXES.find_map(|p| model_name.strip_prefix(p))`
- Rule: K1, S2, R5/R11, boundary 1, boundary 8, S1; DeepSeek runs: unknown,unknown,expanded
- Your answer: 

## 22. anomalyco/opencode#B25475 (sure): suggest **expanded**

- B: https://github.com/anomalyco/opencode/pull/25475  A: https://github.com/anomalyco/opencode/pull/25449
- Repair action: when an instance is loaded or reloaded, the program runs InstanceBootstrap (plugin and core initialization) before exposing it
- Why: The PR says bootstrap moves into InstanceStore.boot so every load/reload path runs it. The diff (gh) shows boot always runs bootstrap.run, so loads made without an init (e.g. other CLI commands) now get it too.
- Evidence: `PR: "so every load/reload path runs plugins and core initialization"; instance-store.ts: + yield* bootstrap.run.pipe(Effect.provideService(InstanceRef, ctx))`
- Rule: R1, R11, S4, K1; DeepSeek runs: unknown,expanded,expanded
- Your answer: 

## 23. anomalyco/opencode#B31005 (sure): suggest **expanded**

- B: https://github.com/anomalyco/opencode/pull/31005  A: https://github.com/anomalyco/opencode/pull/13077
- Repair action: when a provider error message matches a context-overflow pattern (e.g. "exceeded model token limit"), the program classifies it as context_overflow so compaction recovers
- Why: The pattern list moved unchanged into isContextOverflow in packages/llm (via gh pr diff), so the old caller is unchanged. B also calls it from new places (v2 executor, Anthropic/Bedrock/OpenAI Responses protocols) that feed the new v2 overflow recovery.
- Evidence: `provider-error.ts: same 19 patterns; executor.ts: classification: isContextOverflow(body) ? "context-overflow" : undefined; title "recover v2 context overflow"`
- Rule: S4, boundary 1, R11, K1; DeepSeek runs: unknown,unknown,unknown
- Your answer: 

## 24. anomalyco/opencode#B67748 (sure): suggest **expanded**

- B: https://github.com/anomalyco/opencode/pull/67748  A: https://github.com/anomalyco/opencode/pull/66396
- Repair action: when a title regeneration for a session is already in flight, the program ignores the repeat request instead of starting a second model call
- Why: The dedupe moves into a shared titleRegenerator (state machine keyed by server and session; read via gh pr diff). The PR adds Regenerate title actions in the home, titlebar, tab and pinned session menus, which all call it, so new entry points get the guard.
- Evidence: `if (state.regenerating[key] !== undefined) return { state, effects: NO_EFFECTS }; menus: onSelect={() => titleRegenerator.regenerate({...})}`
- Rule: R1, S4, K1, boundary 1; DeepSeek runs: expanded,expanded,unknown
- Your answer: 

## 25. google-gemini/gemini-cli#B20348 (sure): suggest **expanded**

- B: https://github.com/google-gemini/gemini-cli/pull/20348  A: https://github.com/google-gemini/gemini-cli/pull/16556
- Repair action: when an external editor is opened, the program uses the user's preferred editor (adding --wait for GUI editors) before VISUAL/EDITOR
- Why: The logic moves into openFileInEditor in editorUtils.ts. Per the PR title and the diff (gh), it is now also called to edit the plan (ExitPlanModeDialog / AppContainer). G+ also adds --wait for GUI editors named in VISUAL/EDITOR.
- Evidence: `await openFileInEditor(planPath, stdin, setRawMode, getPreferredEditor()); title: "support opening and modifying plan in external editor"`
- Rule: R1, S4, K1, boundary 1; DeepSeek runs: expanded,expanded,unknown
- Your answer: 

## 26. google-gemini/gemini-cli#B24274 (sure): suggest **expanded**

- B: https://github.com/google-gemini/gemini-cli/pull/24274  A: https://github.com/google-gemini/gemini-cli/pull/16345
- Repair action: when a skill's frontmatter fails YAML parsing (e.g. colons in description), the program falls back to a simple key-value parser
- Why: B exports parseFrontmatter. The new background memory service (via gh pr diff) calls it on existing SKILL.md files in buildExistingSkillsSummary, a new call site where the fallback can run (when the memory manager is enabled).
- Evidence: `memoryService.ts: const match = content.match(FRONTMATTER_REGEX); if (match) { const parsed = parseFrontmatter(match[1]); ...`
- Rule: S4, R1, K1, boundary 1; DeepSeek runs: unknown,unknown,unknown
- Your answer: 

## 27. google-gemini/gemini-cli#B29401 (sure): suggest **expanded**

- B: https://github.com/google-gemini/gemini-cli/pull/29401  A: https://github.com/google-gemini/gemini-cli/pull/27145
- Repair action: when bundled code imports https-proxy-agent/http-proxy-agent, the program aliases them to patch modules that expose constructable named exports
- Why: B moves the two aliases from cliConfig.alias into commonAliases. In the repository's esbuild.config.js, the worker and a2a-server bundle configs also use commonAliases, so their proxy-agent imports now get the patch. The shims also now handle default and nested-default export shapes (R17).
- Evidence: `esbuild.config.js@merge: workerConfig { ... alias: commonAliases }, a2aServerConfig { ... alias: commonAliases }`
- Rule: K1, S4, R17, boundary 1; DeepSeek runs: expanded,unknown,unknown
- Your answer: 

## 28. google-gemini/gemini-cli#B5792 (sure): suggest **expanded**

- B: https://github.com/google-gemini/gemini-cli/pull/5792  A: https://github.com/google-gemini/gemini-cli/pull/3985
- Repair action: when the CLI exits, the program runs the registered cleanup functions (runExitCleanup)
- Why: In the repository, runExitCleanup was called only from useAuthCommand (the headless auth exit) before B. B adds a call in the /quit slash-command path, so quitting now runs cleanup. Async cleanups are just more work per run (S5).
- Evidence: `slashCommandProcessor.ts G+: case 'quit': ... setTimeout(async () => { await runExitCleanup(); process.exit(0); })`
- Rule: S4, K1, S5; DeepSeek runs: expanded,expanded,unknown
- Your answer: 

## 29. openai/codex#B16041 (sure): suggest **expanded**

- B: https://github.com/openai/codex/pull/16041  A: https://github.com/openai/codex/pull/6334
- Repair action: when MCP server startup reports a failed or cancelled server, the program shows a warning in the TUI
- Why: In G-, the warning handlers are #[cfg(test)] only. G+ adds the production app-server handler (on_mcp_server_status_updated) and the settle/lag paths that emit the same warnings. The new ignore-mode only drops stale updates after a round has finished, which is not a real use case.
- Evidence: `G-: #[cfg(test)] fn on_mcp_startup_update ... self.on_warning(error); G+: update_mcp_startup_status ... self.on_warning(error) on the production path`
- Rule: S4, S1, boundary 1; DeepSeek runs: expanded,expanded,expanded
- Your answer: 

## 30. openai/codex#B22489 (sure): suggest **preserved**

- B: https://github.com/openai/codex/pull/22489  A: https://github.com/openai/codex/pull/19771
- Repair action: when a dynamic tool is marked defer_loading, the program leaves its spec out of model_visible_specs (so compaction requests omit it)
- Why: The router filter is removed, but spec_plan.rs (via gh pr diff) now maps defer_loading dynamic tools and deferred MCP tools to ToolExposure::Deferred and adds only Direct handlers' specs. The same tools are kept out, so the deferral only moved upstream.
- Evidence: `dynamic.rs: exposure: if tool.defer_loading { ToolExposure::Deferred }; spec_plan.rs: ToolExposure::Direct => non_deferred_specs.push(spec), Deferred => search_info only`
- Rule: R11 (move), S4, K1, boundary 2; DeepSeek runs: unknown,unknown,unknown
- Your answer: 

## 31. openai/codex#B60662 (sure): suggest **expanded**

- B: https://github.com/openai/codex/pull/60662  A: https://github.com/openai/codex/pull/12067
- Repair action: when a device-code sign-in prompt shows a verification URL, the program marks that URL as a clickable terminal hyperlink
- Why: B pulls the rendering into render_device_code_prompt, which keeps the old both-fields check for the ChatGPT prompt. The new gateway device-code step (render_gateway_device_prompt, via gh pr diff) calls it, so gateway sign-in URLs are now marked too.
- Evidence: `Step::GatewayDevice(prompt) => render_gateway_device_prompt(...) -> super::auth::render_device_code_prompt(..., Some((&prompt.verification_url, &prompt.user_code)), ...)`
- Rule: S4, R1, K1, boundary 1; DeepSeek runs: expanded,expanded,expanded
- Your answer: 
