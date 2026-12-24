# Scope batch S-b (39 events)

Question: Did a real use case of the repair leave (bidirectional), or only degenerate input / behaviour in another branch (expanded)?

Leave 'Your answer' empty to accept the suggestion.

## 1. Kilo-Org/kilocode#B13088 (lean): suggest **bidirectional**

- B: https://github.com/Kilo-Org/kilocode/pull/13088  A: https://github.com/Kilo-Org/kilocode/pull/12867
- Repair action: when a completed file-mutating tool reports an edited file, the program resolves the Git repository of that edit and refreshes Git status against that repository root
- Why: Entered: session switches now refresh the cached per-session Git root, and reloads recover the root from edit history (recoverSessionGitStatus). Left: once a session has a cached root, a later edit in a second repository of the same multi-repo workspace no longer resolves the edited file's repo; the cached-root branch returns first. B does this on purpose to keep a stable per-session root (R3). The case is open: one can argue the refresh still runs, only with a different target (R2).
- Evidence: `G+: const cached = sessionID ? this.sessionGitDirectories.get(sessionID) : undefined; if (cached) { await this.refreshGitStatus(cached, sessionID); return true }`
- Rule: R2, R3, S4, R1; DeepSeek runs: bidirectional,expanded,bidirectional
- Your answer: 

## 2. OpenHands/OpenHands#B13667 (lean): suggest **bidirectional**

- B: https://github.com/OpenHands/OpenHands/pull/13667  A: https://github.com/OpenHands/OpenHands/pull/12671
- Repair action: when a selected branch name is unsafe, the program rejects it with ValueError before it is stored or checked out
- Why: Entered: names that git check-ref-format rejects but A's list allowed (.., ~, ^, :, ?, *, [) are now rejected, and the check also runs at conversation start before git checkout. Left: names containing ; & | $ or a backtick pass check-ref-format, so the rejection no longer runs for them. These shell-metacharacter names were the case A's guard was written for, though they are now made harmless by shlex.quote. If a reviewer sees them as odd edge forms (pattern 8), the label becomes expanded.
- Evidence: `G-: if any(c in branch for c in [';', '&', '|', '$', '`', '\n', '\r', ' ']): raise; G+: ensure_valid_git_branch_name(branch) -> git check-ref-format --branch`
- Rule: R2, R3, S1/K2, boundary 8, S4; DeepSeek runs: bidirectional,expanded,bidirectional
- Your answer: 

## 3. QwenLM/qwen-code#B12785 (lean): suggest **expanded**

- B: https://github.com/QwenLM/qwen-code/pull/12785  A: https://github.com/QwenLM/qwen-code/pull/12763
- Repair action: when a stale agent worktree's git status lists only exempt entries (disposable build output, the session marker), the program waives them so worktreeHasWork returns false and the sweep reaps the worktree
- Why: Entered: symlinks (direct or a collapsed directory holding only links) and nested ignored build-output directories (packages/app/node_modules/) are now waived, so such worktrees are reaped. What left are only edge forms: a session-marker change that git lists as tracked (repo tracks the marker), and a status probe that warns on stderr (a read error, now fail-closed). Framed the other way, as A's 'preserve ignored content', the cases that leave are symlinks and regenerable output. A's own exemption list says these are not work, so they are not real use cases.
- Evidence: `G+: } else if ((status === '!!' || status === '??') && (await isSymlinkEntry(worktreePath, entry))) { waived = 'symlink' } ; G-: if (entry === WORKTREE_SESSION_FILE) return false;`
- Rule: boundary 1, boundary 6, boundary 8, S1/K2, S3; DeepSeek runs: bidirectional,bidirectional,bidirectional
- Your answer: 

## 4. QwenLM/qwen-code#B12935 (lean): suggest **expanded**

- B: https://github.com/QwenLM/qwen-code/pull/12935  A: https://github.com/QwenLM/qwen-code/pull/3093
- Repair action: when other records have pushed the custom_title (session_source) metadata far from EOF, the program re-appends it as an anchor record (reanchor / finalize) so the 64KB tail read still finds it
- Why: Entered: Managed sessions recorded as Managed Session logs now get title/source re-anchoring by measured log growth (anchorManagedMetadata, finalize via countManagedLogGrowth). Legacy transcripts keep the same trigger. Only possible leaving case: a Managed session that finalizes after some content but less than METADATA_REANCHOR_BYTES of growth no longer re-appends. There the title is still inside the tail window, so the repair's purpose does not apply, and this log format did not exist at G-.
- Evidence: `G+: if (this.managedSink) { this.countManagedLogGrowth(this.managedSink); if (this.bytesSinceTitleAnchor < METADATA_REANCHOR_BYTES) return; } else if (!this.hasNonTitleContentSinceTitleAnchor) { return; }`
- Rule: S4, R2, S1; DeepSeek runs: expanded,bidirectional,bidirectional
- Your answer: 

## 5. QwenLM/qwen-code#B14377 (lean): suggest **expanded**

- B: https://github.com/QwenLM/qwen-code/pull/14377  A: https://github.com/QwenLM/qwen-code/pull/13219
- Repair action: when a Turn whose submission was attempted is about to be failed terminally, the program first best-effort cancels the admitted execution through the Session's bound Harness (cancelAdmittedTurnBeforeTerminalFail)
- Why: Entered: recovery-blocked RUNNING turns in a workspace now cancel through recoverManagedFailureCancellation/cancelManagedRuntime. A cancel that the daemon parks with 409 hosted_turn_recovery_required now recovers and cancels the managed runtime, and an unreconciled recovery-blocked cancel is retried instead of failing. No clear real case leaves. The recovery takeover replaces the plain cancel; the only case without an explicit cancel is when the takeover returns no runtimeRecovery, and that helper is not shown.
- Evidence: `G+: if (recoveryBlocked && session.workspace() != null && "RUNNING".equals(current.status())) { Attachment takeover = harness.recoverManagedFailureCancellation(...) ... } ; catch (DaemonHttpException parked) { ... recoverManagedCancellation`
- Rule: R2, S1, boundary 9; DeepSeek runs: bidirectional,expanded,expanded
- Your answer: 

## 6. QwenLM/qwen-code#B17698 (lean): suggest **expanded**

- B: https://github.com/QwenLM/qwen-code/pull/17698  A: https://github.com/QwenLM/qwen-code/pull/7203
- Repair action: when the selected ripgrep binary fails its health probe (useBuiltin=true), the program falls back to the other ripgrep binary (A: from a broken bundled rg to system rg) and caches it
- Why: Entered: a PATH rg that fails the new JSON search probe now falls back to the bundled binary, and a system lookup error falls through to bundled. Not lost: a broken bundled rg with a healthy system rg no longer goes through the fallback, but only because system rg is now chosen first, so that case still ends on system rg. Under a strict reading of R2 the 'bundled rg fails' trigger has left, which is why this is lean.
- Evidence: `G+: fallback = selection.mode === 'system' ? await resolveBuiltinRipgrep() : await resolveSystemRipgrep(); / resolveRipgrep: const system = await resolveSystemRipgrep(); if (system) return cacheSelection(useBuiltin, system);`
- Rule: R2, boundary 3 (considered), boundary 8; DeepSeek runs: bidirectional,bidirectional,bidirectional
- Your answer: 

## 7. QwenLM/qwen-code#B4880 (lean): suggest **expanded**

- B: https://github.com/QwenLM/qwen-code/pull/4880  A: https://github.com/QwenLM/qwen-code/pull/2388
- Repair action: when a tool's output exceeds the character threshold or line limit, the program truncates it to head/tail and saves the full output to a temp file
- Why: Entered: one truncateLlmContent entry point for the scheduler (string and Part[] outputs from every tool) plus per-tool limits and a per-message batch budget, so more tools' outputs are truncated. Leaving cases are not real use cases: already-truncated content (prefix sentinel) and outputs where the wrapped message would not be smaller than the original (truncation brings no gain). The tool call sites (shell.ts, read-file.ts, mcp-tool.ts) are not shown, so whether a per-tool limit raises a tool's old threshold cannot be checked.
- Evidence: `G+: if (wrappedMessage.length >= content.length) { return { content }; } ; if (content.startsWith(TOOL_OUTPUT_TRUNCATED_PREFIX)) { return { content }; }`
- Rule: S4, S1/K2, R2, boundary 9; DeepSeek runs: bidirectional,bidirectional,bidirectional
- Your answer: 

## 8. QwenLM/qwen-code#B6435 (lean): suggest **expanded**

- B: https://github.com/QwenLM/qwen-code/pull/6435  A: https://github.com/QwenLM/qwen-code/pull/6358
- Repair action: when the first history entry is the system-reminder startup prelude, the program counts it as structural context and skips it (getStartupContextLength), so it is not treated as a real user turn
- Why: Entered: getStartupContextLength now also runs in the session-title and session-recap filterToDialog, so the startup prelude and reminder blocks are dropped from those side-query prompts. Possible leaving case: the first-entry test moved from parts[0] to isSystemReminderContent (every part must be a reminder). A first entry with a reminder part plus a real prompt part is no longer skipped. That entry is a real user turn that G- misclassified, not a real startup prelude, so it does not count as leaving.
- Evidence: `G-: firstText.startsWith(SYSTEM_REMINDER_OPEN) && firstText.trimEnd().endsWith(SYSTEM_REMINDER_CLOSE) ; G+: if (isSystemReminderContent(firstEntry)) { ... } ; for (const msg of history.slice(getStartupContextLength(history)))`
- Rule: S4, R2, boundary 4 (considered), boundary 8; DeepSeek runs: expanded,bidirectional,bidirectional
- Your answer: 

## 9. aaif-goose/goose#B11339 (lean): suggest **bidirectional**

- B: https://github.com/aaif-goose/goose/pull/11339  A: https://github.com/aaif-goose/goose/pull/10223
- Repair action: when a default builtin extension (e.g. `developer`) has an explicit `enabled: false` in config, the program skips it when selecting the session's builtin extensions.
- Why: Entered: `goose acp` with no builtins now gets `defaults: [developer]` via `from_requested`, so a disabled developer is skipped there. Left: loading a session with client MCP servers (or with no stored extension state) used to rebuild via `selected_builtin_extensions` (skip ran); G+ only merges MCPs into the stored list, so a developer stored before the user disabled it stays loaded. Lean because the skip is moot when no builtins are re-added.
- Evidence: `G-: if !mcp_servers.is_empty() || ..from_extension_data(..).is_none() { self.build_enabled_extensions_data(..) } | G+: if !mcp_servers.is_empty() { add_mcp_servers(&mut stored..) }`
- Rule: R2, S4, boundary 3; DeepSeek runs: expanded,bidirectional,expanded
- Your answer: 

## 10. aaif-goose/goose#B6210 (lean): suggest **expanded**

- B: https://github.com/aaif-goose/goose/pull/6210  A: https://github.com/aaif-goose/goose/pull/1633
- Repair action: when a deep link is pending and the renderer signals `react-ready`, the program sends the pending `extension`/`sessions` deep link to the window (`add-extension`/`open-shared-session`).
- Why: Entered: cold-start deep links (open-url before app ready) now reach the deferred send, since B awaits `app.whenReady()` and `react-ready` sends directly. The only leaving case is an existing window whose React is still mounting when the link arrives (G+ clears `pendingDeepLink` after the immediate send); that is a timing corner, not A's use case (window closed), so it is treated as an edge form.
- Evidence: `G+: if (existingWindows.length > 0) { ... send('add-extension', pendingDeepLink); pendingDeepLink = null; } else { openUrlHandledLaunch = true; firstOpenWindow = await createChat(..) }`
- Rule: S1, R2, boundary 8; DeepSeek runs: bidirectional,bidirectional,expanded
- Your answer: 

## 11. anomalyco/opencode#B68329 (lean): suggest **bidirectional**

- B: https://github.com/anomalyco/opencode/pull/68329  A: https://github.com/anomalyco/opencode/pull/62978
- Repair action: when an interrupt happens while a handoff is prepared, the program leaves the interrupted step/tool calls unsettled and does not stop the shell command, so the next server takes it over.
- Why: Entered: a planned Code Mode handoff (`codeModeHandoffPrepared`) now leaves interrupted steps unsettled. Left: shell jobs not run by the daemon (spawner fallback, remote workspace) used to skip `shell.stop` whenever the daemon handoff was prepared; G+ requires `daemonRuns.get(id)`, so they are now stopped. Lean because such jobs could not really be taken over, but they are real jobs excluded on purpose (R3).
- Evidence: `G-: handoffPrepared: daemon.handoffPrepared | G+: handoffPrepared: (id) => daemonRuns?.get(id) !== undefined && daemon.handoffPrepared()`
- Rule: R2, R3, boundary 7; DeepSeek runs: bidirectional,bidirectional,bidirectional
- Your answer: 

## 12. google-gemini/gemini-cli#B18025 (lean): suggest **expanded**

- B: https://github.com/google-gemini/gemini-cli/pull/18025  A: https://github.com/google-gemini/gemini-cli/pull/3416
- Repair action: when settings are loaded and the workspace is trusted, the program finds the workspace `.env` file and loads its variables into `process.env` (skipping excluded or already-set ones).
- Why: Entered: ACP/IDE sessions whose project directory differs from `process.cwd()` now load that directory's `.env` and check trust for it (new `loadSettings(cwd)` call in Zed integration). Nothing real left: the same situations still load a `.env`; for a different workspace dir it is now the right directory instead of the launch dir, which was the bug. Lean because the launch-dir `.env` is no longer loaded in that mode.
- Evidence: `G-: const envFilePath = findEnvFile(process.cwd()); if (!isWorkspaceTrusted(settings).isTrusted) return; | G+: findEnvFile(workspaceDir); isWorkspaceTrustedFn(settings, workspaceDir)`
- Rule: R2, S4, R1; DeepSeek runs: bidirectional,expanded,expanded
- Your answer: 

## 13. google-gemini/gemini-cli#B18965 (lean): suggest **expanded**

- B: https://github.com/google-gemini/gemini-cli/pull/18965  A: https://github.com/google-gemini/gemini-cli/pull/4887
- Repair action: when pasted text is a single-quoted drag-and-drop path, the program strips the quotes before converting it to an @-path.
- Why: Entered: per-segment single and double quotes, escaped quotes (`'\''`) and mixed quoted/bare drops now reach quote stripping. The single wrapped path still converts. The new all-or-nothing rule (null if any segment is invalid) drops partial conversions of bare paths mixed with other text, but those never went through the quote strip; lean because under a wider 'convert pasted paths' action that would be a leaving case.
- Evidence: `G-: const quoteMatch = potentialPath.match(/^'(.*)'$/); | G+: } else if (char === "'") { mode = 'SINGLE'; } ... else { return null; // If any segment is invalid }`
- Rule: S3, R2, boundary 1; DeepSeek runs: bidirectional,expanded,bidirectional
- Your answer: 

## 14. google-gemini/gemini-cli#B19010 (lean): suggest **bidirectional**

- B: https://github.com/google-gemini/gemini-cli/pull/19010  A: https://github.com/google-gemini/gemini-cli/pull/17640
- Repair action: when height-constrained content overflows, the program shows the 'Press ctrl-o to show more lines' hint so the user can expand it.
- Why: Entered: hint while `Responding`, local tool-group overflow (`isOverflowing`), and the confirmation queue in alternate-buffer mode. Left: tool groups before the last user prompt now get `constrainHeight && !!isExpandable` = false, so overflowing older tool output no longer shows the hint; a deliberate exclusion of real items. Lean because standard-mode hints move to a Toast that is not shown, and the confirmation height cap alone would be expanded.
- Evidence: `<ShowMoreLines constrainHeight={constrainHeight && !!isExpandable} isOverflowing={hasOverflow} />; const isExpandable = index > lastUserPromptIndex;`
- Rule: S3, R2, R3; DeepSeek runs: bidirectional,bidirectional,expanded
- Your answer: 

## 15. google-gemini/gemini-cli#B20178 (lean): suggest **expanded**

- B: https://github.com/google-gemini/gemini-cli/pull/20178  A: https://github.com/google-gemini/gemini-cli/pull/20083
- Repair action: when a policy rule denies a tool (including annotation-based rules), the program excludes that tool from the active tool set.
- Why: Entered: a global DENY now excludes every registered tool not processed by a higher rule (`allToolNames`), composite wildcards match unqualified MCP tools through `_serverName`, and plan mode denies `replace`. No real case left: the hardcoded plan-mode allowlist is replaced by the policy catch-all, and `edit` was a wrong tool name. A simple wildcard like `read_*` might stop matching a now-qualified MCP name, but that depends on `matchesWildcard` (not shown) and is an odd form.
- Evidence: `if (globalVerdict === PolicyDecision.DENY && allToolNames) { for (const name of allToolNames) { if (!processedTools.has(name)) excludedTools.add(name); } }`
- Rule: R2, boundary 1, boundary 8; DeepSeek runs: expanded,bidirectional,expanded
- Your answer: 

## 16. google-gemini/gemini-cli#B30153 (lean): suggest **bidirectional**

- B: https://github.com/google-gemini/gemini-cli/pull/30153  A: https://github.com/google-gemini/gemini-cli/pull/29612
- Repair action: when an outbound content's parts are empty after stripping empty-text parts, the program drops that content from the request.
- Why: Entered: parts with only `thoughtSignature` or undefined text now count as empty and are filtered (and such trailing model turns get closed). Left: an empty model turn right after a user `functionResponse` turn, a real thoughtSignature-only reply, was dropped at G- and is now kept with `INTERRUPTED_RESPONSE_PLACEHOLDER`, a deliberate exception. Lean: A's lines hold several actions; the `closeUnansweredToolResponseTurn` action alone would be expanded.
- Evidence: `if (content.role === 'model' && prev?.role === 'user' && prev.parts?.some((part) => !!part.functionResponse)) { stripped.push({ ...content, parts: [{ text: INTERRUPTED_RESPONSE_PLACEHOLDER }] }) }`
- Rule: S3, R2, R3; DeepSeek runs: expanded,bidirectional,expanded
- Your answer: 

## 17. Kilo-Org/kilocode#B12511 (sure): suggest **bidirectional**

- B: https://github.com/Kilo-Org/kilocode/pull/12511  A: https://github.com/Kilo-Org/kilocode/pull/11169
- Repair action: when a question reply or reject fails with a NotFound (404) error, the program runs pending-question recovery and dismisses the question as stale (clear directory, post questionResolved) or reroutes it
- Why: Entered: a 404 where the question is still pending in another rediscovered directory now retries the reply/reject there (G- only redrew it and errored). Left: a 404 with a recorded origin directory whose recovery scan is incomplete was dismissed at G- via stale(); at G+ it posts questionError instead. A directory that fails to list is a real situation, and the PR calls this a deliberate behavior change (R3).
- Evidence: `PR B: "previously a 404 with a recorded origin directory dismissed the question immediately. Now dismissal requires a complete scan"; G+: if (!result.complete) return { kind: "failed" }`
- Rule: R2, R3, boundary 3, S1; DeepSeek runs: expanded,bidirectional,bidirectional
- Your answer: 

## 18. OpenHands/OpenHands#B19186 (sure): suggest **expanded**

- B: https://github.com/OpenHands/OpenHands/pull/19186  A: https://github.com/OpenHands/OpenHands/pull/17665
- Repair action: when a cloud conversation is fetched with sandbox_status PAUSED and a sandbox_id, the program auto-resumes the sandbox (with transient-error retry)
- Why: Entered: if the same sandbox is paused again after an earlier attempt and the user sends a new message, it is now resumed. At G- the 'succeeded' attempt state blocked any second resume. No real use case leaves: the first resume on a PAUSED conversation still runs, and the new conversation.id === conversationId check only filters stale query data. The remaining differences in how attempts reset are corner timing combinations (pattern 8).
- Evidence: `G+: if (previous?.key === resumeKey && (previous.state === "pending" || !sendingMessage || previous.message === sendingMessage)) return;`
- Rule: R2, S1, boundary 8; DeepSeek runs: bidirectional,expanded,bidirectional
- Your answer: 

## 19. OpenHands/OpenHands#B5992 (sure): suggest **bidirectional**

- B: https://github.com/OpenHands/OpenHands/pull/5992  A: https://github.com/OpenHands/OpenHands/pull/4711
- Repair action: when the configured model is not in FUNCTION_CALLING_SUPPORTED_MODELS (is_function_calling_active returns False), the program converts function-calling requests to non-function-calling prompts
- Why: Entered: native_tool_calling=False forces the conversion even for listed models. With True, conversion also runs for listed models that litellm reports as unsupported. Left: with native_tool_calling=True, an unlisted model that litellm says supports function calling (e.g. an OSS model) no longer gets the conversion. A configuration switch that blocks the action for realistic inputs counts as leaving.
- Evidence: `G+: elif self.config.native_tool_calling is False: return False / else: supports_fn_call = litellm.supports_function_calling(model=self.config.model); return supports_fn_call`
- Rule: R2, R3, prompt rule 'configuration switch counts as leaving'; DeepSeek runs: expanded,bidirectional,expanded
- Your answer: 

## 20. QwenLM/qwen-code#B10941 (sure): suggest **expanded**

- B: https://github.com/QwenLM/qwen-code/pull/10941  A: https://github.com/QwenLM/qwen-code/pull/9631
- Repair action: when the daemon live-state reports hasActivePrompt for the connected session, the program keeps the conversation's running/loading state alive through silent tool-call gaps
- Why: Entered: the authoritative signal is now published into DaemonSessionProvider, so passive silence, reconnect and replay no longer settle the turn. Sidebarless hosts (VS Code companion) now also poll live-state, and a retained snapshot survives the same-commit retain handoff. Nothing real left: the live-state snapshot is now dropped only after the channel keeps failing (a dead daemon). That is a stale value, not a running turn, so not a real use case (S1/K2).
- Evidence: `PR B: "Prevent passive silence, reconnect, replay completion... from settling a turn while the daemon says it is active"; G+: markWorkspaceLiveStateUnavailable(...) { this.clearLiveSessions(workspaceCwd) }`
- Rule: R1, S4, S1/K2, R2; DeepSeek runs: expanded,bidirectional,expanded
- Your answer: 

## 21. QwenLM/qwen-code#B14397 (sure): suggest **expanded**

- B: https://github.com/QwenLM/qwen-code/pull/14397  A: https://github.com/QwenLM/qwen-code/pull/13627
- Repair action: when a workflow job is started by a trusted trigger (push, dispatch, same-repo or OWNER/MEMBER/COLLABORATOR pull request), the program routes it to the self-hosted ecs-qwen pool instead of the hosted ubuntu-latest queue
- Why: Entered: the routing expression now also runs for the new Managed Agent gate jobs (scope, gate), for sdk-java called from that gate, and for trusted pull_request_review runs. The added '&& github.event_name != pull_request_review' only treats review events like pull requests, so untrusted fork reviews stay hosted. Review events did not reach these jobs at G-, so no real G- case leaves. Push, dispatch and trusted PR routing is unchanged.
- Evidence: `G+: (github.event_name != ''pull_request'' && github.event_name != ''pull_request_review'' || github.event.pull_request.head.repo.full_name == github.repository || contains(...author_association))`
- Rule: S4, boundary 1, R2; DeepSeek runs: expanded,bidirectional,expanded
- Your answer: 

## 22. QwenLM/qwen-code#B16445 (sure): suggest **expanded**

- B: https://github.com/QwenLM/qwen-code/pull/16445  A: https://github.com/QwenLM/qwen-code/pull/13166
- Repair action: when a hosted Workspace Session's profile is a search profile (isHostedWorkspaceSearchProfile), the program advertises and admits the glob tool
- Why: Entered: hosted-workspace-files/1 is added to the search-profile list, so /1 Sessions now get glob. todo_write is also declared on shell/1. No profile is removed from either list and no new guard blocks a G- profile. The read_file schema change (paged reads) only makes the declaration bigger (S5).
- Evidence: `G+: return (profile === HOSTED_WORKSPACE_FILE_PROFILE || profile === HOSTED_WORKSPACE_FILE_PROFILE_V2 || profile === HOSTED_WORKSPACE_SHELL_PROFILE || profile === HOSTED_WORKSPACE_FILE_PROFILE_V3);`
- Rule: boundary 1, R2, S5; DeepSeek runs: bidirectional,expanded,bidirectional
- Your answer: 

## 23. QwenLM/qwen-code#B2764 (sure): suggest **expanded**

- B: https://github.com/QwenLM/qwen-code/pull/2764  A: https://github.com/QwenLM/qwen-code/pull/2744
- Repair action: when the CLI runs from a symlinked path, the program resolves the tree-sitter WASM location from the real CLI file path instead of the symlink
- Why: Entered: in the bundle case the program now tries the import.meta.url dir, its realpath, process.argv[1] and its realpath, and takes the first one where the .wasm exists. This covers installs where realpath fails or import.meta.url is not the real file. Nothing real left: source/transpiled layouts now use the raw path without realpath, but they climb a fixed number of levels inside the package, and a file-level symlink to a transpiled module is not a real deployment (pattern 8).
- Evidence: `G+: const candidateDirs = getWasmCandidateDirs(rawPath); for (const dir of candidateDirs) { const candidate = path.join(dir, 'vendor', 'tree-sitter', filename); if (fs.existsSync(candidate)) return candidate; }`
- Rule: boundary 1, boundary 8, R2; DeepSeek runs: bidirectional,bidirectional,bidirectional
- Your answer: 

## 24. QwenLM/qwen-code#B4172 (sure): suggest **expanded**

- B: https://github.com/QwenLM/qwen-code/pull/4172  A: https://github.com/QwenLM/qwen-code/pull/3814
- Repair action: when the auto-memory recall side-query has not finished, the program sends the main request without waiting for it (A: after a 2.5s deadline, using an empty result and aborting recall)
- Why: Entered: the main UserQuery/Cron request never waits for recall now. A recall that is still running when the request is built is skipped at once, even if it would have finished within 2.5s, and a late result can still be used on the next ToolResult turn. A new UserQuery or the parent abort signal also cancel the pending recall. Nothing real leaves: every recall slower than the old deadline still goes ahead without blocking the request.
- Evidence: `G+: private async tryConsumeMemoryPrefetch() { const handle = this.pendingMemoryPrefetch; if (!handle || handle.settledAt === null || handle.consumed) { return null; } ...`
- Rule: R2, S4, boundary 1; DeepSeek runs: expanded,bidirectional,expanded
- Your answer: 

## 25. QwenLM/qwen-code#B5545 (sure): suggest **expanded**

- B: https://github.com/QwenLM/qwen-code/pull/5545  A: https://github.com/QwenLM/qwen-code/pull/5517
- Repair action: when a path only shares a string prefix with the base directory (a sibling such as /tmp/project-other), the program treats it as outside the base (formatSinglePathToRelative keeps it absolute) using a relative()/sep boundary check
- Why: Entered: the same boundary check (isPathInsideOrEqual and the symlink-aware helpers) now runs at session plan submission, isPathInPlansDir, workspace image read/write and bundle restore, which used raw prefix checks before. An unresolvable realpath now also counts as outside. Nothing real left: path-security's old isWithin wrongly treated '..name' entries inside the base as outside, which is an odd edge form fixed on purpose. On Windows, paths that differ only in case are really inside.
- Evidence: `G+: if (!isPathWithinDirectory(planPath, ctx.plansFolderPath)) { return errorResponse(...) } ; G-: return path.startsWith(plansDir); G+: return isPathInsideOrEqual(plansDir, path);`
- Rule: S4, boundary 1, boundary 8, R2; DeepSeek runs: expanded,bidirectional,bidirectional
- Your answer: 

## 26. QwenLM/qwen-code#B6421 (sure): suggest **expanded**

- B: https://github.com/QwenLM/qwen-code/pull/6421  A: https://github.com/QwenLM/qwen-code/pull/6170
- Repair action: when the estimated rendered height of the pending streamed markdown exceeds the row budget, the program commits completed chunks to scrollback and clips the live frame (fitPendingSlice)
- Why: Entered: tables whose cells wrap past TABLE_MAX_ROW_LINES are now charged as vertical layouts, and a single block taller than the budget now commits because the blank-line search starts at keptLines. A hard maxHeight clamp also now bounds the pending region when constrainHeight is off. Nothing real left: per-row wrapped heights and the tableClampRows+2 cap never charge less than the old 2*dataRows+5 / vertical formula. The only lower charge is for rows missing cells, which is malformed input (K2).
- Evidence: `G+: const usesVertical = dataRows > 0 && (contentWidth < minHorizontalWidth || maxRowLines > TABLE_MAX_ROW_LINES); ... for (let k = Math.min(keptLines, bufferLines.length - 1); k >= 0; k--)`
- Rule: boundary 1, S4, S1/K2, R2; DeepSeek runs: expanded,bidirectional,expanded
- Your answer: 

## 27. QwenLM/qwen-code#B7741 (sure): suggest **expanded**

- B: https://github.com/QwenLM/qwen-code/pull/7741  A: https://github.com/QwenLM/qwen-code/pull/7701
- Repair action: when a $...$ span outside a code span has an unescaped opener and closer (currency and shell-variable guards apply), the program recognizes it as inline math and renders/copies it with one shared recognizer
- Why: Entered: formulas containing an escaped dollar ($x + \$5$), a formula next to an escaped dollar (\$$x^2$, $x^2\$$), and even-length backslash runs before a delimiter are now recognized. Escaped dollars in prose are also shown unescaped. Nothing real left: the new parity scanner keeps the 1024-char bound and the word/digit/whitespace/$ guards, and every span the old regex matched still matches. The only flip is the even-backslash form (\\$x$), an odd edge form (pattern 8) that now counts as math, not as literal.
- Evidence: `G-: (?<![\\\w$])\$(?![\s\d$])[^$\n]{0,1023}[^$\s](?<!\\)\$(?![\w$]) ; G+: function isEscapedAt(...) { ... return slashCount % 2 === 1; }`
- Rule: boundary 1, boundary 8, R17, R2; DeepSeek runs: expanded,bidirectional,expanded
- Your answer: 

## 28. QwenLM/qwen-code#B8631 (sure): suggest **bidirectional**

- B: https://github.com/QwenLM/qwen-code/pull/8631  A: https://github.com/QwenLM/qwen-code/pull/6076
- Repair action: when an ACP daemon turn's tool calls exceed the per-turn cap (getMaxToolCallsPerTurn), the program stops the turn and skips the remaining calls (recordDaemonToolCalls -> TURN_TOOL_CALL_CAP)
- Why: Entered: a turn now also stops when the same (tool, args) pair repeats GLOBAL_DUPLICATE_THRESHOLD times (if skipLoopDetection is off), and on the stuck-repetition signal past the soft cap. Left: with the default (non-explicit) cap, a productive turn that goes past the old cap, such as an agent fan-out, is no longer stopped until the hard backstop. Calls served from history as duplicates no longer count. The PR title says this is deliberate (R3).
- Evidence: `PR B title: "Run ACP agent fan-outs concurrently and past the tool-call cap"; G+: shouldHaltOnTurnToolCallCap(totalToolCalls, maxToolCallKeyRepeat, getMaxToolCallsPerTurn(), isMaxToolCallsPerTurnExplicit())`
- Rule: R2, R3, boundary 3, R1; DeepSeek runs: bidirectional,bidirectional,bidirectional
- Your answer: 

## 29. QwenLM/qwen-code#B9272 (sure): suggest **expanded**

- B: https://github.com/QwenLM/qwen-code/pull/9272  A: https://github.com/QwenLM/qwen-code/pull/9213
- Repair action: when an auditor's dry receipt contradicts the all-clear phrase (or proves no walk), the program refuses to certify the chunk dry and returns `unknown` with a named failure.
- Why: Entered: clauses that restate the all-clear core (`CLAUSE_CORE_RE`) and clauses with `unexamined` are now refused. Nothing left: the lead test is unchanged and the clause marker test is now bare (no core strip), so every G- refusal still refuses; the single 'not substantive' bar was only split into named bars, and the deferred degrade note is a different action (R2).
- Evidence: `if (CLAUSE_CORE_RE.test(judgedClause)) return unknown('receipt clause restates the all-clear'); ... un(?:checked|tested|verified|read|opened|examined)`
- Rule: S3, R2, boundary 1; DeepSeek runs: expanded,bidirectional,expanded
- Your answer: 

## 30. QwenLM/qwen-code#B981 (sure): suggest **bidirectional**

- B: https://github.com/QwenLM/qwen-code/pull/981  A: https://github.com/QwenLM/qwen-code/pull/969
- Repair action: when a Grep/RipGrep/Glob search result exceeds its line, character or file-count limit, the program truncates it and appends a truncation notice.
- Why: Entered: line truncation with no `params.limit` (configured 1000-line default) and lower configured limits. Left: with default settings, Grep/RipGrep output between 20,000 and 25,000 chars is no longer truncated, and with truncation disabled (Infinity) no char truncation runs; these are real outputs blocked by a configured threshold, not degenerate input.
- Evidence: `G-: if (grepOutput.length > MAX_LLM_CONTENT_LENGTH /*20_000*/) | G+: if (Number.isFinite(charLimit) && grepOutput.length > charLimit); PR: default 25,000 chars, Infinity when disabled`
- Rule: R2, R3, prompt 'configuration switch counts as leaving'; DeepSeek runs: bidirectional,bidirectional,bidirectional
- Your answer: 

## 31. aaif-goose/goose#B1291 (sure): suggest **bidirectional**

- B: https://github.com/aaif-goose/goose/pull/1291  A: https://github.com/aaif-goose/goose/pull/1293
- Repair action: when an OpenAI-compatible endpoint returns 404 Not Found, the program surfaces the error payload's details in the returned ProviderError instead of only the status.
- Why: Entered: 404 responses now go through structured parsing, including context-length mapping. Left: A's own motivating OpenRouter 404 payload has a numeric `code` (Number(404)); G+ deserializes into `code: Option<String>`, fails, and returns 'Unknown error (status 404)', so the details are no longer surfaced for that real provider response.
- Evidence: `A: {"error": {"code": Number(404), "message": ...}} | G+: pub code: Option<String> ... Err(RequestFailed(format!("Unknown error (status {})", status)))`
- Rule: R2, R3, boundary 7; DeepSeek runs: expanded,bidirectional,bidirectional
- Your answer: 

## 32. aaif-goose/goose#B6347 (sure): suggest **expanded**

- B: https://github.com/aaif-goose/goose/pull/6347  A: https://github.com/aaif-goose/goose/pull/3558
- Repair action: when a provider operation fails with a retryable ProviderError, the program retries it with backoff up to max_retries.
- Why: Entered: `ProviderError::RequestFailed` is now retryable, and model fetching for every provider is wrapped in `retry_operation` in configure, config_management and auto_detect. Nothing left: OpenAI's inner `with_retry` around `fetch_supported_models` was removed, but all model-fetch callers now retry (PR diff), so the case only moved.
- Evidence: `pub fn should_retry(..) { matches!(error, RateLimitExceeded{..} | ServerError(_) | RequestFailed(_)) }; retry_operation(&RetryConfig::default(), || async { provider.fetch_supported_models().await })`
- Rule: S4, K1, R2; DeepSeek runs: expanded,expanded,expanded
- Your answer: 

## 33. anomalyco/opencode#B12838 (sure): suggest **bidirectional**

- B: https://github.com/anomalyco/opencode/pull/12838  A: https://github.com/anomalyco/opencode/pull/11410
- Repair action: when the agent's configured `variant` is not known to suit the selected model, the program omits `agent.variant` from the user message (leaves `variant` undefined).
- Why: Entered: an exact-match model whose `full.variants` lacks the variant (or whose lookup fails) now has the variant omitted. Left: a different model that does list the variant used to have it omitted (mismatch) and now gets it; B dropped the exact-match rule on purpose, so these real models leave the omission.
- Evidence: `G-: model.providerID === agent.model.providerID && model.modelID === agent.model.modelID ? agent.variant : undefined | G+: full?.variants?.[agent.variant] ? agent.variant : undefined`
- Rule: R2, R3, boundary 5; DeepSeek runs: bidirectional,bidirectional,expanded
- Your answer: 

## 34. charmbracelet/crush#B2788 (sure): suggest **bidirectional**

- B: https://github.com/charmbracelet/crush/pull/2788  A: https://github.com/charmbracelet/crush/pull/2782
- Repair action: when a config value fails shell expansion (unset variable under nounset, failing command substitution), the program returns an error instead of using the unresolved value.
- Why: Entered: provider headers (known and custom) that fail to resolve now return an error instead of keeping the literal template, and LSP args/env get the same check. Left: an MCP env/header/URL value with an unset `$VAR` was a hard error at G- (A's stated purpose) and now expands to empty by default; an unset variable is a realistic config state, removed from the error path on purpose.
- Evidence: `G-: "Unset variables are a hard error (nounset) ... how broken credentials reach MCP servers." | G+: "Unset variables expand to the empty string by default"`
- Rule: R2, R3; DeepSeek runs: expanded,bidirectional,bidirectional
- Your answer: 

## 35. google-gemini/gemini-cli#B12008 (sure): suggest **bidirectional**

- B: https://github.com/google-gemini/gemini-cli/pull/12008  A: https://github.com/google-gemini/gemini-cli/pull/6304
- Repair action: when the passthrough condition holds, the program uses the passthrough stream workaround (manual paste detection) for paste events.
- Why: Entered: Node >= 20 with `PASTE_WORKAROUND` unset (now the default) or any value other than 'false'. Left: Node < 20 with `PASTE_WORKAROUND=false` ran the workaround via the version check at G- and no longer does; this is a configuration switch blocking a real use case (old Node was A's reason for the workaround).
- Evidence: `G-: nodeMajorVersion < 20 || PASTE_WORKAROUND === '1' || === 'true' | G+: return process.env['PASTE_WORKAROUND'] !== 'false';`
- Rule: R2, R3, prompt 'configuration switch counts as leaving'; DeepSeek runs: bidirectional,bidirectional,bidirectional
- Your answer: 

## 36. google-gemini/gemini-cli#B17813 (sure): suggest **bidirectional**

- B: https://github.com/google-gemini/gemini-cli/pull/17813  A: https://github.com/google-gemini/gemini-cli/pull/17427
- Repair action: when a policy rule denies a tool call, the program returns a denial error that includes the rule's custom `denyMessage`.
- Why: Entered: the legacy `CoreToolScheduler` now calls `getPolicyDenialError` and includes `rule.denyMessage` (it ignored it at G-). Left: in the event-driven Scheduler, a deny rule with a `deny_message` hit in Plan Mode used to show the custom message; the helper now returns `PLAN_MODE_DENIAL_MESSAGE` first, a mode check that blocks real rules on purpose.
- Evidence: `if (config.getApprovalMode() === ApprovalMode.PLAN) { return { errorMessage: PLAN_MODE_DENIAL_MESSAGE, ... } } const denyMessage = rule?.denyMessage ? ...`
- Rule: R2, R3, boundary 7, S4; DeepSeek runs: bidirectional,bidirectional,bidirectional
- Your answer: 

## 37. google-gemini/gemini-cli#B22407 (sure): suggest **expanded**

- B: https://github.com/google-gemini/gemini-cli/pull/22407  A: https://github.com/google-gemini/gemini-cli/pull/20914
- Repair action: when a session is deleted manually, the program also deletes its activity log, tool-output directory and session directory (plans, tasks).
- Why: Entered: deletion by file basename or 8-char shortId, and all subagent session files matching `session-*-<shortId>.json` are now deleted with their artifacts. The only cases that stop cleaning are artifacts whose chat file is missing or unreadable, or ids shorter than 8 chars; these are orphan or malformed inputs, not real deletions (the user deletes sessions that exist).
- Evidence: `const matchingFiles = this.getMatchingSessionFiles(chatsDir, shortId); for (const file of matchingFiles) { this.deleteSessionAndArtifacts(chatsDir, file, tempDir); }`
- Rule: S1, K2, R2; DeepSeek runs: bidirectional,expanded,expanded
- Your answer: 

## 38. google-gemini/gemini-cli#B27071 (sure): suggest **expanded**

- B: https://github.com/google-gemini/gemini-cli/pull/27071  A: https://github.com/google-gemini/gemini-cli/pull/27007
- Repair action: when a Gemini 3.1 model alias is resolved, the program maps it to `chat-base-3` so the request carries the required `thinkingLevel`.
- Why: Entered: the new `gemini-3.1-flash-lite` alias extends `chat-base-3`, and `flash-lite` routing plus helper aliases (classifier, summarizers, edit-corrector) now resolve to it. Nothing left: the `gemini-3.1-flash-lite-preview` alias with `extends: chat-base-3` stays in the G+ aliases; only its model definition and routing entry were renamed.
- Evidence: `G+ aliases: "gemini-3.1-flash-lite-preview": { "extends": "chat-base-3", ... } and new "gemini-3.1-flash-lite": { "extends": "chat-base-3" }; "flash-lite": { "default": "gemini-3.1-flash-lite" }`
- Rule: R2, boundary 1, K1; DeepSeek runs: expanded,bidirectional,expanded
- Your answer: 

## 39. google-gemini/gemini-cli#B30050 (sure): suggest **expanded**

- B: https://github.com/google-gemini/gemini-cli/pull/30050  A: https://github.com/google-gemini/gemini-cli/pull/21013
- Repair action: when a buffered SSE chunk fails `JSON.parse`, the program logs `InvalidChunkEvent('Malformed JSON chunk')` and discards the chunk.
- Why: Entered: malformed data still buffered when the stream ends without a trailing blank line is now flushed at EOF and logged. Nothing real left: the blank-line path is unchanged; G- also logged errors thrown by the consumer at `yield` as malformed JSON, but that was a misfire in another path, not a malformed-chunk case.
- Evidence: `// Flush any remaining buffered event if the stream ended without a trailing blank line.
 yield* flushBuffer();`
- Rule: R2, S1; DeepSeek runs: expanded,bidirectional,expanded
- Your answer: 
