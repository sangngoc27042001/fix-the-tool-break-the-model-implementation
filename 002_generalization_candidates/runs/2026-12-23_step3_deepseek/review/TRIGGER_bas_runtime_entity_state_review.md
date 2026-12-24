# Runtime entity state (46 items)

Question: does **Runtime entity state** apply to the trigger condition of this event?

## 1. Kilo-Org/kilocode#B10278: suggest **yes** (lean; DeepSeek p=0.5)

- B: https://github.com/Kilo-Org/kilocode/pull/10278
- Repair action: when a send or command arrives with a local agent-manager context or (new in B) an explicit context directory, the program creates/continues the session in the directory chosen by resolveNewSessionDirectory instead of the default selected worktree
- Decision path: resolveSession passes its arguments and session state to resolveNewSessionDirectory, whose body (read via gh api at B's merge commit) tests sessionID, then B's new `if (input.contextDirectory) return input.contextDirectory`, then forceWorkspaceRoot for agentManagerContext === 'local' or a sessionDirectories lookup on current/context session IDs; resolveSession creates the session with the returned dir. Message handlers pass msg.contextDirectory through without their own if.
- Why: Outside B's new contextDirectory check, the helper decides by the current/context session IDs and the in-memory sessionDirectories map (session identity).
- Evidence: `currentSessionID: this.currentSession?.id,
      contextSessionID: this.contextSessionID,`
- Rule: R14 (session identity), K1
- Your answer: 

## 2. Kilo-Org/kilocode#B11631: suggest **no** (lean; DeepSeek p=0.37)

- B: https://github.com/Kilo-Org/kilocode/pull/11631
- Repair action: when the document is a notebook code cell in a supported language (previously Python only), the program enables autocomplete with whole-notebook context
- Decision path: supportsNotebook: non-notebook-cell URIs pass; otherwise `resolved?.cell.kind === Code && !!languageForId(document.languageId)`, a lookup in the new IDS table; getNotebookContext checks the scheme, supportsNotebook and resolveNotebook, then `if (!lang) return`.
- Why: The checks read the cell kind (object structure) and a language-table lookup; resolving the notebook is a lookup, not a status of a runtime entity.
- Evidence: `return resolved?.cell.kind === vscode.NotebookCellKind.Code && !!languageForId(document.languageId)`
- Rule: R14; R9
- Your answer: 

## 3. Kilo-Org/kilocode#B13229: suggest **no** (lean; DeepSeek p=0.52)

- B: https://github.com/Kilo-Org/kilocode/pull/13229
- Repair action: when a webview reports a focus change (now also Agent Manager prompt/terminal focus), the program updates the VS Code context keys so focus-aware shortcuts dispatch only in the focused area.
- Decision path: handleWebviewFocusMessage tests message.type, message.focused and message.target together with the presence of the provider options focusContext/focusTargetContext; setFocusTarget returns early when focusTargetContext is absent.
- Why: The focus information is read from fixed fields of the incoming message, which is Object structure, not stored entity status.
- Evidence: `if (message.type === "webviewFocusChanged" && message.focused === true) {`
- Rule: R14
- Your answer: 

## 4. Kilo-Org/kilocode#B7159: suggest **yes** (lean; DeepSeek p=0.6)

- B: https://github.com/Kilo-Org/kilocode/pull/7159
- Repair action: when the user approves or denies permission patterns as 'always', the program builds allow/deny rules from the pending request's valid patterns and persists them to global config
- Decision path: Inline in saveAlwaysRules: the pending request is looked up in s.pending; B changed validRules to metadata.rules plus always; each pattern is kept if it is in the caller's approvedAlways / deniedAlways sets; Config.updateGlobal runs when newRules is non-empty.
- Why: The candidate patterns B changed come from the pending permission request held in the in-memory s.pending queue.
- Evidence: `const existing = s.pending[input.requestID] ... new Set([...(existing.info.metadata?.rules ?? []), ...existing.info.always])`
- Rule: R14
- Your answer: 

## 5. OpenHands/OpenHands#B18394: suggest **yes** (lean; DeepSeek p=0.6)

- B: https://github.com/OpenHands/OpenHands/pull/18394
- Repair action: when a delete confirmation dialog opens, the program moves keyboard focus to the Cancel button (and restores focus to the opener on close)
- Decision path: The useEffect in DeleteConfirmationModal tests its isOpen prop (`if (!isOpen) return`); B's new draft caller passes isOpen={deleteDraftTarget !== null}, computed from its pending-delete state.
- Why: Whether the dialog is open comes from the in-memory pending delete target (deleteDraftTarget/deleteTarget state); at the modal it arrives as a prop, so caller-supplied also fits.
- Evidence: `isOpen={deleteDraftTarget !== null}`
- Rule: R16, R14
- Your answer: 

## 6. OpenHands/OpenHands#B18491: suggest **yes** (lean; DeepSeek p=0.57)

- B: https://github.com/OpenHands/OpenHands/pull/18491
- Repair action: when streamed text extends what is already revealed, the program reveals it progressively on an animation-frame clock (now at a steady reading pace, and also for a finished agent message still being revealed) instead of snapping to the full text
- Decision path: useStreamedText snaps if `!target.startsWith(revealedRef.current)` or requestAnimationFrame is missing, returns if fully revealed, else animates with PACE/MAX_LAG_MS; EventMessageComponent always calls the hook, choosing the delta content or (new in B) the finished agent reply as target, and keeps the streaming bubble while `streamedContent.length < finishedReply.length`.
- Why: Whether to animate depends on the in-memory reveal state: the currently revealed text (revealedRef) compared with the target, and the reveal progress that keeps the streaming bubble.
- Evidence: `!target.startsWith(revealedRef.current) ||`
- Rule: prompt basis guidance (in-memory state)
- Your answer: 

## 7. OpenHands/OpenHands#B19300: suggest **yes** (lean; DeepSeek p=0.38)

- B: https://github.com/OpenHands/OpenHands/pull/19300
- Repair action: when an Enterprise instance clearly uses something else for an integration a template needs (another git provider, or Jira DC instead of Jira Cloud) and the user has not connected it, the program marks the template unlikely so it is ranked last instead of hidden
- Decision path: getAutomationAvailability checks knownSelfHosted (deploymentMode === "self_hosted") and `missing.length > 0` before unlikely.set; the predicate helper getMissingIntegrations computes missing from builtIns, reportsGitProvider/reportsJira, the template's required/integration ids and the user's connected set.
- Why: B's connected set, which excludes templates from being marked, includes the live connection status of native integrations alongside installed MCP servers.
- Evidence: `getNativeIntegration(entry.id)?.isConnected === true, ... !connected.has(id) &&`
- Rule: R14, R16
- Your answer: 

## 8. OpenHands/OpenHands#B3848: suggest **no** (lean; DeepSeek p=0.55)

- B: https://github.com/OpenHands/OpenHands/pull/3848
- Repair action: when a file path is given to the select-file or save-file API, the program prepends the sandbox workspace mount path (save-file no longer rejects relative paths)
- Decision path: The join runs unconditionally in both endpoints; save_file has an unchanged agent-state gate for the whole endpoint and a missing-value check.
- Why: The path prefix runs on every save/select call; the agent-state check is an unchanged gate on the whole editing endpoint, not a condition on the path repair, so S6 gives no basis.
- Evidence: `file_path = os.path.join(
            runtime.config.workspace_mount_path_in_sandbox, file_path
        )`
- Rule: S6, R6
- Your answer: 

## 9. OpenHands/OpenHands#B863: suggest **no** (lean; DeepSeek p=0.4)

- B: https://github.com/OpenHands/OpenHands/pull/863
- Repair action: When the frontend has no locally set value for a setting, the program uses the backend's configured value instead (at G+: on init, keep the FE's non-empty value, otherwise take the BE value).
- Decision path: saveSettings compares each key of newSettings (BE configurations) with oldSettings (store/localStorage) and, with isInit true, keeps oldSettings[key] when it is non-empty; App passes isInit=true once after fetchConfigurations.
- Why: oldSettings are user settings persisted in localStorage (settings source), and initOnce is only a double-render guard, so no entity status decides the repair.
- Evidence: `localStorage.getItem(ArgConfigType.LLM_MODEL) || ""`
- Rule: R9; R14; R6
- Your answer: 

## 10. QwenLM/qwen-code#B13324: suggest **yes** (lean; DeepSeek p=0.57)

- B: https://github.com/QwenLM/qwen-code/pull/13324
- Repair action: when a completed tool call belongs to a Goal turn, the program records its result with Goal provenance; B also records nested Code Mode results (with a fallback recorder and the code_mode_tool_result subtype) so original Goal evidence is kept
- Decision path: In recordToolResults: the recorder is this.chatRecordingService or, for nested Code Mode calls with goalContext, the config recorder (`if (!recorder) continue`); goalToolResultProvenance returns options only when request.goalContext is set; the options are spread into recorder.recordToolResult.
- Why: The deciding goalContext is the active Goal-turn permit, i.e. whether the session is currently in a Goal turn, which is runtime session state carried on the request.
- Evidence: `(nested && call.request.goalContext ? this.config.getChatRecordingService() : undefined); ... if (!goalContext) return undefined;`
- Rule: R14, R16
- Your answer: 

## 11. QwenLM/qwen-code#B13833: suggest **yes** (lean; DeepSeek p=0.57)

- B: https://github.com/QwenLM/qwen-code/pull/13833
- Repair action: When the execCommand copy fallback runs while focus is inside a dialog or popover layer, the program appends the hidden textarea inside that layer (at G+ also through shadow roots) instead of the document body.
- Decision path: Inline in copyViaExecCommand: walks from document.activeElement (through shadow roots) and uses ancestor.closest('[role=dialog], [data-radix-popper-content-wrapper]'); layer ?? document.body decides the container. writeClipboardText (not shown) calls this fallback when the Clipboard API is unavailable.
- Why: The decision depends on which element currently holds focus in the running UI (document.activeElement and the shadow root's active element), live UI state like an editor cursor.
- Evidence: `let previousFocus = document.activeElement;
  while (previousFocus?.shadowRoot?.activeElement)`
- Rule: taxonomy basis 12
- Your answer: 

## 12. QwenLM/qwen-code#B14265: suggest **no** (lean; DeepSeek p=0.6)

- B: https://github.com/QwenLM/qwen-code/pull/14265
- Repair action: when a tool call is glob in a Session whose profile declares glob (the /2 search profiles and, after B, the read profile), the program treats the call as pre-approved and does not ask the operator
- Decision path: In approve(): `refusals[index] || skill-catalog || hookPermission allow || !hostedApprovalAsks(approval.settings, request.call.name, globProfile)` then continue; globProfile = isHostedWorkspaceGlobProfile(this.profile), where this.profile is set from the constructor extras.
- Why: The profile is fixed at creation (caller-supplied), and the in-memory hookPermission/unanswered state belongs to other skip paths, not the glob pre-approval.
- Evidence: `private readonly profile?: string;`
- Rule: R16, R6
- Your answer: 

## 13. QwenLM/qwen-code#B15318: suggest **yes** (lean; DeepSeek p=0.55)

- B: https://github.com/QwenLM/qwen-code/pull/15318
- Repair action: when the effective compaction selector resolves to the main model's route (B: by route equivalence, not raw string equality) and the other gates hold, the program sends the compression through the shared cache-sharing request instead of the cold summarizer path
- Decision path: Inline in compress: canShareCache = sideQueryOnMainRoute (from the local onMainRoute helper B extracted) && providerSupportsCacheSharing && hasProviderTokenCount && sharedRequestFits (against reactiveContextCeiling from opts.observedServerCeiling) && !opts.requestPayloadTooLarge.
- Why: The gate requires the chat session's last prompt token count to be provider-reported, not estimated, which is in-memory chat state that excludes estimate-only sessions.
- Evidence: `(chat.getLastPromptTokenCount?.() ?? 0) > 0 && chat.isLastPromptTokenCountEstimated?.() !== true;`
- Rule: R14, R6
- Your answer: 

## 14. QwenLM/qwen-code#B17031: suggest **no** (lean; DeepSeek p=0.4)

- B: https://github.com/QwenLM/qwen-code/pull/17031
- Repair action: when an assistant turn in history contains thinking blocks with a missing or empty signature (after B also on native Anthropic), the program drops those blocks from completed turns and throws locally for an active tool-use loop
- Decision path: The generator computes dropUnsignedAssistantThinking = (!isDeepSeek && isNativeAnthropic) || demoteForeignThoughtToText and passes it as an option; the converter runs dropUnsignedThinkingFromAssistantMessages only if the option is set; inside, role, isUnsignedThinking and the activeToolUseTurns scan decide drop vs throw.
- Why: The active-tool-loop test scans message roles and block types in history, which is object structure under R14, not entity status.
- Evidence: `assistant.role !== 'assistant' ||
        !hasBlockType(assistant, 'tool_use')`
- Rule: R14
- Your answer: 

## 15. QwenLM/qwen-code#B17698: suggest **no** (lean; DeepSeek p=0.6)

- B: https://github.com/QwenLM/qwen-code/pull/17698
- Repair action: when the selected ripgrep fails the health check, the program resolves the alternative ripgrep (after B in both directions: system to bundled or bundled to system), verifies it and caches it for the session
- Decision path: resolveHealthyRipgrep catches the throw from ensureRipgrepHealthy (exit code and probe output), rethrows `if (!useBuiltin)`, picks the fallback by selection.mode, rethrows if no fallback resolves or it is unhealthy too.
- Why: The cached health entry only short-circuits a re-probe of an already healthy binary; the fallback is decided by the probe result and useBuiltin.
- Evidence: `cachedHealth.selection.command === selection.command &&
    cachedHealth.working`
- Rule: R6; prompt Step 1
- Your answer: 

## 16. QwenLM/qwen-code#B18672: suggest **yes** (lean; DeepSeek p=0.57)

- B: https://github.com/QwenLM/qwen-code/pull/18672
- Repair action: when history browsing starts and later returns to the draft, the program remembers and restores the draft's composer tags (now per history kind, including shell mode) and discards them on a fresh panel recall
- Decision path: Arrow handlers call rememberHistoryDraftTags on navigate-up and call restoreHistoryDraftTags under `if (returningToShellDraft)` / `if (returningToPromptDraft)`; the helpers pick the kind from shellModeRef and skip when the stored tags are null; restoreSelectedHistoryMatch clears the current kind's tags.
- Why: The decision reads in-memory editor state: shell-mode ref, navigation state, and the stored draft-tag slot.
- Evidence: `const returningToShellDraft = !history.isNavigating();`
- Rule: R14, R16
- Your answer: 

## 17. QwenLM/qwen-code#B18747: suggest **no** (lean; DeepSeek p=0.62)

- B: https://github.com/QwenLM/qwen-code/pull/18747
- Repair action: when a tool result carries media, the program moves the media out of the tool output into a follow-up user message (B makes this the default for images too, keeping a regular tool image inline only when splitToolMedia is explicitly false)
- Decision path: In convertGeminiContentsToResponsesInput's promoteMediaPart closure: `mediaPart.type === 'input_image' && options?.splitToolMedia === false && !isCustomToolOutput` keeps the image inline, otherwise the media is staged; isCustomToolOutput = freeformExec && (fr.name === EXEC || customCallIds.has(fr.id)); a non-empty pendingToolMediaParts pushes the user message.
- Why: customCallIds and pendingToolMediaParts are local conversion bookkeeping over message parts, not the status of runtime entities; part-type checks are Object structure.
- Evidence: `if (pendingToolMediaParts.length > 0) {`
- Rule: R14
- Your answer: 

## 18. QwenLM/qwen-code#B19512: suggest **no** (lean; DeepSeek p=0.63)

- B: https://github.com/QwenLM/qwen-code/pull/19512
- Repair action: when microcompaction selects a compactable tool result or media part for clearing (after B also when replaying recorded edits on session resume), the program replaces it with a cleared placeholder or strips nested media
- Decision path: microcompactHistory fires on the time trigger (evaluateTimeBasedTrigger: settings minutes vs gap) or the size trigger (tool-result chars vs settings threshold), then per part checks clearMap kind, isAlreadyCleared, COMPACTABLE_TOOLS, isErrorResponse and the persisted-stub test before clearPart; replayMicrocompactionEdits applies recorded edits by source key and occurrence.
- Why: The checks read message parts (object structure), settings, sizes and times; no status of a runtime entity (pending, liveness, queue) decides the clearing.
- Evidence: `if (kind === undefined) return part;
        if (isAlreadyCleared(part)) return part;`
- Rule: R14
- Your answer: 

## 19. QwenLM/qwen-code#B3735: suggest **no** (lean; DeepSeek p=0.53)

- B: https://github.com/QwenLM/qwen-code/pull/3735
- Repair action: when a chat's prompt token count exceeds the compression threshold (and no prior failed attempt, unless forced), the program summarizes the older history into a compressed summary (now per chat, including subagents)
- Decision path: ChatCompressionService.compress gates inline on threshold, hasFailedCompressionAttempt/force and originalTokenCount vs threshold*contextLimit (all passed via opts), then on findCompressSplitPoint's result (empty compress slice or tiny fraction gives NOOP); findCompressSplitPoint's role/functionCall checks (B added the in-flight fallback) decide whether a split exists.
- Why: The failed-attempt flag reaches compress as an option field, so at the decision point it is caller-supplied.
- Evidence: `if (threshold <= 0 || (hasFailedCompressionAttempt && !force)) {`
- Rule: R8, prompt 'decide by source at point of decision'
- Your answer: 

## 20. QwenLM/qwen-code#B4023: suggest **yes** (lean; DeepSeek p=0.6)

- B: https://github.com/QwenLM/qwen-code/pull/4023
- Repair action: when a prior turn left orphaned trailing user entries (retry, and now an auto-restored cancelled prompt), the program strips them from the in-memory chat history
- Decision path: The Retry path and the AppContainer auto-restore flow (gh: guarded by identity/content checks on the cancelled turn) call GeminiClient.stripOrphanedUserEntriesFromHistory, which delegates to chat.stripOrphanedUserEntriesFromHistory and clears caches only if entries were removed.
- Why: The auto-restore guard reads in-memory turn state (last turn user item identity, content-produced flag, history items).
- Evidence: `lastUserItem.id !== cancelledTurnUserItem.id ||`
- Rule: K1, R14/R16
- Your answer: 

## 21. QwenLM/qwen-code#B4890: suggest **yes** (lean; DeepSeek p=0.38)

- B: https://github.com/QwenLM/qwen-code/pull/4890
- Repair action: when a session does not belong to the current project, the program skips or rejects it (list, load, remove, rename, fork)
- Decision path: Call sites test sessionBelongsToCurrentProject(sessionId, cwd); per the PR diff (gh) it compares the record cwd's project hash and otherwise reads the session's runtime status file (sessionId, workDir).
- Why: Per the PR diff fetched with gh, the helper falls back to the session's runtime status (its sessionId and current workDir), which is session state.
- Evidence: `const status = await readRuntimeStatus(this.storage.getRuntimeStatusPath(sessionId)); return status?.sessionId === sessionId &&`
- Rule: K1, R5
- Your answer: 

## 22. QwenLM/qwen-code#B6234: suggest **no** (lean; DeepSeek p=0.53)

- B: https://github.com/QwenLM/qwen-code/pull/6234
- Repair action: when a response is truncated at MAX_TOKENS, the program runs multi-turn continuation recovery (now also directly when escalation would be a no-op)
- Decision path: sendMessageStream branches inline on `lastError === null && lastFinishReason === MAX_TOKENS && !maxTokensEscalated && !hasUserMaxTokensOverride` (override from samplingParams or the QWEN_CODE_MAX_OUTPUT_TOKENS env, gh), then loops while recoveryFinishReason is MAX_TOKENS and recoveryCount < limit, skipping turns with a functionCall.
- Why: maxTokensEscalated is a local once-per-send guard; the deciding information is finish reason, counts, settings/env and message structure.
- Evidence: `!maxTokensEscalated &&
          !hasUserMaxTokensOverride`
- Rule: R6, R16
- Your answer: 

## 23. QwenLM/qwen-code#B6683: suggest **no** (lean; DeepSeek p=0.43)

- B: https://github.com/QwenLM/qwen-code/pull/6683
- Repair action: when output is truncated at MAX_TOKENS, the program re-sends an escalated or continuation-recovery stream; B makes those follow-up streams retry (rollback + delay + RETRY) when they throw InvalidStreamError such as a leaked protocol tag
- Decision path: Outer guard in the send generator `lastError === null && lastFinishReason === MAX_TOKENS && !maxTokensEscalated && !hasUserMaxTokensOverride`, then `shouldEscalateMaxOutputTokens` / the recovery while-loop (finish reason MAX_TOKENS, count < limit, hasFunctionCall skip) call the local streamWithInvalidStreamRetries, whose catch tests `instanceof InvalidStreamError` and `retryCount >= maxRetries`; processStreamResponse throws InvalidStreamError when `protocolTagDetector.leaked` (B dropped the !hasToolCall exemption).
- Why: Only a one-shot local maxTokensEscalated flag guards repetition; the deciding information is the error type, finish reason, message parts and counts, not entity status.
- Evidence: `lastFinishReason === FinishReason.MAX_TOKENS &&
          !maxTokensEscalated`
- Rule: R14, R6
- Your answer: 

## 24. QwenLM/qwen-code#B8631: suggest **yes** (lean; DeepSeek p=0.4)

- B: https://github.com/QwenLM/qwen-code/pull/8631
- Repair action: when an ACP daemon turn exceeds the per-turn tool-call cap (now an adaptive cap with a stuck-repetition signal, plus a global duplicate halt), the program stops the turn and records every call of the batch as skipped
- Decision path: runToolCalls tests `if (recordDaemonToolCalls(...executableCalls))` and then records skipped calls; recordDaemonToolCalls returns early on `loopState.loopDetected`, updates totalToolCalls and per-key repeat counts, and decides via shouldHaltOnTurnToolCallCap(total, maxRepeat, getMaxToolCallsPerTurn(), isMaxToolCallsPerTurnExplicit()) and `!getSkipLoopDetection() && maxToolCallKeyRepeat >= GLOBAL_DUPLICATE_THRESHOLD`.
- Why: The decision reads the per-turn in-memory tracker: the loopDetected flag and the accumulated per-(tool,args) repeat map that feeds the stuck signal.
- Evidence: `if (!loopState || loopState.loopDetected)
    return loopState?.loopDetected ?? false;`
- Rule: R16, basis guidance (in-memory state)
- Your answer: 

## 25. QwenLM/qwen-code#B9272: suggest **yes** (lean; DeepSeek p=0.55)

- B: https://github.com/QwenLM/qwen-code/pull/9272
- Repair action: when an auditor's return fails a certification bar (lead contradicts, clause restates the all-clear, clause contradicts, names no walk, too thin, findings unread), the program classifies it unknown instead of dry so the chunk stays under audit
- Decision path: classifyReturn checks rec.returned, a filed finding, tool-call counts, territory read, receipt match and standalone form, then B's split polarity bars (NEGATION_MARKER_RE, CLAUSE_CORE_RE) inline, namesTheWalk/substantiveClause helpers, and the findingsRead argument.
- Why: Whether the auditor agent returned at all is the status of a runtime entity and gates the verdict first.
- Evidence: `if (!rec.returned) {
    return { outcome: 'unknown', failure: 'auditor never returned' };`
- Rule: R14, R16
- Your answer: 

## 26. aaif-goose/goose#B13239: suggest **yes** (lean; DeepSeek p=0.38)

- B: https://github.com/aaif-goose/goose/pull/13239
- Repair action: when a LiteLLM model appears in the cached /model/info data, the program uses its reported capabilities (prompt caching, and now vision) instead of the fallback default
- Decision path: model_info(name) finds the model in the cached get_or_fetch_models() list; supports_cache_control returns its flag (else name heuristic) and stream applies breakpoints under `!prompt_cache_disabled() && supports_cache_control(...)`; for vision, stream checks `supports_vision.is_none()`, fills it from model_info, and passes the config to create_request.
- Why: The lookup runs against the in-memory cached_model_info collection, which the boundary rule counts as runtime state alongside the lookup outcome.
- Evidence: `self.get_or_fetch_models()
            .await
            .ok()?
            .into_iter()
            .find(|m| m.name == model_name)`
- Rule: boundary pattern for lookups in in-memory collections, R9
- Your answer: 

## 27. aaif-goose/goose#B5257: suggest **no** (lean; DeepSeek p=0.6)

- B: https://github.com/aaif-goose/goose/pull/5257
- Repair action: when subagents should not be enabled (now also for Gemini models), the program filters the subagent tools out of the tool list
- Decision path: In prepare_tools_and_prompt the filter runs inside the unchanged router-disabled/empty-tools fallback branch and is gated by B's predicate should_enabled_subagents(&model_name).
- Why: B's changed decision is the model/mode predicate; the outer router_enabled/tools.is_empty() branch is unchanged control flow that selects the tool-listing path, not a runtime-status check on the repair.
- Evidence: `if !should_enabled_subagents(&model_name) { tools.retain(|tool| {`
- Rule: R6
- Your answer: 

## 28. anomalyco/opencode#B20772: suggest **no** (lean; DeepSeek p=0.4)

- B: https://github.com/anomalyco/opencode/pull/20772
- Repair action: when launching the opencode binary, the program uses cross-spawn (which handles Windows shims) instead of node spawn
- Decision path: The SDK's createOpencodeServer/createOpencodeTui now call cross-spawn `launch` on every path; no runtime condition in shown code decides it (the platform handling is inside cross-spawn).
- Why: No runtime condition decides the cross-spawn launch; exitCode/signalCode checks belong to stop().
- Evidence: `const proc = launch(`opencode`, args, {`
- Rule: S6, S3
- Your answer: 

## 29. anomalyco/opencode#B21964: suggest **no** (lean; DeepSeek p=0.4)

- B: https://github.com/anomalyco/opencode/pull/21964
- Repair action: when LSP reports error diagnostics after a write/edit/patch, the program limits them to 20 per file (and 5 other files in write) with an '... and N more' suffix
- Decision path: LSP.Diagnostic.report filters `severity === 1`, returns '' when none, slices to MAX_PER_FILE and adds the suffix when `more > 0`; write's loop skips other files once `projectDiagnosticsCount >= MAX_PROJECT_DIAGNOSTICS_FILES`; callers append only `if (block)`.
- Why: The decision uses diagnostic counts and a local per-call counter, not the status of runtime entities such as sessions, queues or processes.
- Evidence: `if (!current && projectDiagnosticsCount >= MAX_PROJECT_DIAGNOSTICS_FILES) continue`
- Rule: R14
- Your answer: 

## 30. anomalyco/opencode#B26276: suggest **no** (lean; DeepSeek p=0.47)

- B: https://github.com/anomalyco/opencode/pull/26276
- Repair action: when a completed tool result has a media attachment that the provider cannot accept in tool results (Bedrock now per MIME type), the program moves it into a synthetic user message
- Decision path: In toModelMessagesEffect the local predicate supportsMediaInToolResult (SDK package, model id, MIME prefix) decides per attachment; path guards are assistant role, tool part with status completed, not compacted / stripMedia, and an unchanged skip of errored assistant messages.
- Why: part.state.status and part.state.time.compacted are fields of a stored message part, which R14 treats as Object structure; stripMedia is a caller option.
- Evidence: `if (part.state.status === "completed") { ... part.state.time.compacted || options?.stripMedia ? []`
- Rule: R14, R8
- Your answer: 

## 31. anomalyco/opencode#B65494: suggest **yes** (lean; DeepSeek p=0.55)

- B: https://github.com/anomalyco/opencode/pull/65494
- Repair action: when a model calls an alias tool name (bash, now also Bash) and no tool has that name, the program runs the aliased tool (shell) with the same input
- Decision path: Inline in the execute.before hook: skip 'execute', event.info absent (no tool by that name), alias found in the aliases map (B added Bash), and the alias target found in the current tool list from ctx.tool.list().
- Why: The rewrite needs the alias target to be found in the currently registered tool list, an in-memory collection, so the find on program state counts (prompt boundary for find on in-memory collections).
- Evidence: `const aliased = alias === undefined ? undefined : tools.find((tool) => tool.id === alias)`
- Rule: prompt boundary (lookup on in-memory state), R9
- Your answer: 

## 32. anomalyco/opencode#B68824: suggest **yes** (lean; DeepSeek p=0.63)

- B: https://github.com/anomalyco/opencode/pull/68824
- Repair action: When a compaction request on the unshrunk conversation is rejected as payload-too-large (now also media-limit), the program resends the conversation as text.
- Decision path: In the compaction loop: cause instanceof AIError, cause.details.kind payload-too-large or media-limit (set by classifyProviderFailure from status, codes and message regexes), and the current request is prepared.request or shrink.history.
- Why: The identity test on the loop's current request (unshrunk prepared request or history) is in-memory program state that limits the text resend to the first attempts.
- Evidence: `(request === prepared.request || request === shrink.history)`
- Rule: prompt basis rule (in-memory program state)
- Your answer: 

## 33. google-gemini/gemini-cli#B11624: suggest **yes** (lean; DeepSeek p=0.53)

- B: https://github.com/google-gemini/gemini-cli/pull/11624
- Repair action: when a request fails with a quota error for a Google-login user, the program calls the fallback handler and either retries on the fallback model or stops instead of auto-executing
- Decision path: retryWithBackoff catch: `classifiedError = classifyGoogleError(error)` (error-classification layer, body not shown), `instanceof TerminalQuotaError` / `instanceof RetryableQuotaError` with `attempt >= maxAttempts`, then `if (onPersistent429 && authType === AuthType.LOGIN_WITH_GOOGLE)` calling onPersistent429 and `if (fallbackModel)` continue. The UI fallback handler: `config.isInFallbackMode()`, `contentGeneratorConfig.authType !== LOGIN_WITH_GOOGLE`, `error instanceof TerminalQuotaError` (dialog vs stop).
- Why: The fallback handler, which decides whether the fallback happens, first tests the runtime fallback-mode state (and a pending-dialog ref).
- Evidence: `if (config.isInFallbackMode()) {
        return null;
      }`
- Rule: R16, R14
- Your answer: 

## 34. google-gemini/gemini-cli#B12587: suggest **no** (lean; DeepSeek p=0.6)

- B: https://github.com/google-gemini/gemini-cli/pull/12587
- Repair action: when resizing a PTY throws an error showing the PTY already exited (ESRCH or a message containing 'Cannot resize a pty that has already exited'), the program swallows the error instead of rethrowing.
- Decision path: The error test sits inline in resizePty's catch block and in AppContainer's new catch around resizePty; the isPtyActive and activePtyId guards only decide whether a resize is attempted, not whether an error is ignored.
- Why: The ignore decision reads the error code/message; process-liveness guards are pre-existing and not on the ignore path.
- Evidence: `(('code' in e && e.code === 'ESRCH') ||`
- Rule: R6
- Your answer: 

## 35. google-gemini/gemini-cli#B18470: suggest **no** (lean; DeepSeek p=0.57)

- B: https://github.com/google-gemini/gemini-cli/pull/18470
- Repair action: when an @-included or tool path lies outside the allowed workspace/read paths, the program refuses it (tools return a path error; @-includes are flagged for a read-permission prompt instead of read)
- Decision path: Config.validatePathAccess(path, 'read') (body via gh pr diff: 'read' first checks workspace readable paths, then isPathAllowed) returns an error string; checkPermissions and each tool test it in their own if (checkPermissions also requires fileExists).
- Why: The session read allow-list is user-granted access, better described as permission/approval state than entity status.
- Evidence: `getWorkspaceContext().isPathReadable(absolutePath)`
- Rule: R14; K1
- Your answer: 

## 36. google-gemini/gemini-cli#B20178: suggest **no** (lean; DeepSeek p=0.4)

- B: https://github.com/google-gemini/gemini-cli/pull/20178
- Repair action: when in plan mode, the program excludes from the model's active tools the tools that policy rules deny (e.g. non-read-only MCP tools, write tools)
- Decision path: PolicyEngine.getExcludedTools evaluates plan.toml rules (mode, annotation match, wildcard tool-name match using the new _serverName-qualified name, and the new global-DENY catch-all over allToolNames) and returns the excluded set; ToolRegistry.getActiveTools/isActiveTool only filter by membership in that set.
- Why: The decision reads policy rules, approval mode and tool annotations/names; the set of registered tools is not a status of runtime entities.
- Evidence: `if (!processedTools.has(name)) {
          excludedTools.add(name);`
- Rule: R14
- Your answer: 

## 37. google-gemini/gemini-cli#B20205: suggest **no** (lean; DeepSeek p=0.6)

- B: https://github.com/google-gemini/gemini-cli/pull/20205
- Repair action: before the agent's first model turn, the program waits for MCP server initialization to finish so MCP tools are available
- Decision path: Config.initialize still awaits only when `!this.interactive || this.experimentalZedIntegration`; B adds waitForMcpInit() (awaits the stored promise if set) and calls it unconditionally from a2a loadConfig and Zed Session.prompt.
- Why: The only check, a null test on the stored init promise, is a defensive guard; the new paths wait unconditionally.
- Evidence: `if (this.mcpInitializationPromise) {
      await this.mcpInitializationPromise;`
- Rule: S6; R6 (defensive null guard)
- Your answer: 

## 38. google-gemini/gemini-cli#B30050: suggest **no** (lean; DeepSeek p=0.63)

- B: https://github.com/google-gemini/gemini-cli/pull/30050
- Repair action: when a buffered SSE event's data fails JSON parsing, the program drops the chunk and logs an InvalidChunkEvent('Malformed JSON chunk') instead of yielding it
- Decision path: Inside flushBuffer: an emptiness guard on bufferedLines, then the try/catch around parseChunk whose failure triggers the log; flushBuffer is called on a blank line and, new in B, unconditionally at stream EOF.
- Why: The only state check is an emptiness guard on the line buffer, which only skips the empty case (R6); the deciding information is the JSON parse failure, and the EOF flush is control flow, not a state test.
- Evidence: `if (bufferedLines.length === 0) {
          return;
        }`
- Rule: R6, prompt defensive-check exclusion
- Your answer: 

## 39. google-gemini/gemini-cli#B6178: suggest **no** (lean; DeepSeek p=0.47)

- B: https://github.com/google-gemini/gemini-cli/pull/6178
- Repair action: when a path (after fully resolving symlinks, including non-existent targets) is not within any workspace root, the program rejects it by returning false
- Decision path: isPathWithinWorkspace calls fullyResolvedPath (B's new ENOENT/symlink rule; other resolution failures throw and are caught as false), then loops over this.directories calling the predicate isPathWithinRoot.
- Why: this.directories is the set of workspace root paths used for a path-containment test, not the status of a runtime entity; the information is file path structure.
- Evidence: `for (const dir of this.directories) {`
- Rule: R14 (entity status), prompt basis source rule
- Your answer: 

## 40. openai/codex#B24351: suggest **yes** (lean; DeepSeek p=0.6)

- B: https://github.com/openai/codex/pull/24351
- Repair action: when the previous list item rendered more than one line (previously: contained a code block), the program inserts a blank separator line before the next list marker
- Decision path: In end_tag(TagEnd::Item): `self.text.lines.len().saturating_sub(start_line_count) > 1` sets the per-list needs_blank flag; start_item takes that flag and calls push_blank_line() when it is set.
- Why: The decision reads writer state that changes at runtime: the list_needs_blank_before_next_item flag stack and the recorded item start line counts.
- Evidence: `let start_line_count = self.list_item_start_line_counts.pop().unwrap_or_default();`
- Rule: R16; R14
- Your answer: 

## 41. openai/codex#B2576: suggest **no** (lean; DeepSeek p=0.53)

- B: https://github.com/openai/codex/pull/2576
- Repair action: when a tool call in the prompt input has no matching output item for its call_id, the program synthesizes an 'aborted' output item and prepends it to the prompt input
- Decision path: Inline in try_run_turn: filter prompt items by variant (FunctionCall, LocalShellCall, CustomToolCall added by B), test membership of each call_id in completed_call_ids, then an emptiness check on missing_calls before prepending.
- Why: The check scans prompt history items by variant and call_id pairing, which R14 codes as Object structure (plus lookup), not entity status.
- Evidence: `ResponseItem::CustomToolCall { call_id, .. } => Some(call_id),`
- Rule: R14
- Your answer: 

## 42. openai/codex#B32229: suggest **no** (lean; DeepSeek p=0.57)

- B: https://github.com/openai/codex/pull/32229
- Repair action: when stored MCP OAuth credentials are near expiry, the program refreshes the OAuth tokens (now inside a serialized transaction) and persists the refreshed credentials
- Decision path: refresh_if_needed_in checks token_needs_refresh(expires_at) from the cached last_credentials before spawning refresh_transaction; refresh_transaction rereads stored credentials, errors if missing, re-checks token_needs_refresh(latest.expires_at), and checks the refresh token is present before calling refresh_token().
- Why: The deciding information is the token expiry time compared against now and the stored credentials reread from the credential store; the in-memory cache only supplies the timestamp, which is a duration check, not entity status.
- Evidence: `if !token_needs_refresh(latest.expires_at) {`
- Rule: prompt basis source rule, R14
- Your answer: 

## 43. openai/codex#B45811: suggest **no** (lean; DeepSeek p=0.5)

- B: https://github.com/openai/codex/pull/45811
- Repair action: when keyboard enhancement is disabled by the env override or by WSL with a VS Code (new in B: or inconclusive) terminal detection, the program skips enabling keyboard enhancement
- Decision path: enable_keyboard_enhancement returns early on keyboard_enhancement_disabled(), which reads the env var, running_in_wsl and detect_vscode_terminal; keyboard_enhancement_disabled_for checks parse_bool_env and `is_wsl && matches!(VsCode | Unknown)`; read_windows_vscode_detection_with_timeout maps spawn failure, timeout and non-1 exit codes to Unknown.
- Why: The OnceLock only memoizes the detection and the child polling serves the timeout; the deciding information is environment, exit status and the deadline, not entity status.
- Evidence: `*WINDOWS_VSCODE_DETECTION.get_or_init(read_windows_vscode_detection)`
- Rule: prompt Step 1 (helpers that only compute/cache excluded); R14
- Your answer: 

## 44. QwenLM/qwen-code#B3270: suggest **yes** (sure; DeepSeek p=0.63)

- B: https://github.com/QwenLM/qwen-code/pull/3270
- Repair action: when buffered raw terminal data is paste-like (has a return or now an embedded tab, not a single return) and paste mode is not active, the program flushes it as a paste event; otherwise it writes it directly
- Decision path: flushRawBuffer tests isPaste || !shouldFlushRawDataAsPaste(rawDataBuffer); the helper (B extracted it and added tab) checks bytes 0x0d/0x09 and lengths.
- Why: isPaste is a flag that changes while the program runs (bracketed paste mode) and on its own excludes wrapping at the action site.
- Evidence: `if (isPaste || !shouldFlushRawDataAsPaste(rawDataBuffer)) {`
- Rule: R16
- Your answer: 

## 45. anomalyco/opencode#B22371: suggest **no** (sure; DeepSeek p=0.4)

- B: https://github.com/anomalyco/opencode/pull/22371
- Repair action: when the provider is a LiteLLM proxy or (now) GitHub Copilot, no tools are active and the history has tool calls, the program injects a dummy _noop tool
- Decision path: Inline guard before the injection: provider identity / litellmProxy option, empty tools map, hasToolCalls(input.messages).
- Why: Scanning message history for tool calls is a message-kind check, which R14 assigns to Object structure, not Runtime entity state.
- Evidence: `Object.keys(tools).length === 0 &&
            hasToolCalls(input.messages)`
- Rule: R14
- Your answer: 

## 46. google-gemini/gemini-cli#B30186: suggest **no** (sure; DeepSeek p=0.43)

- B: https://github.com/google-gemini/gemini-cli/pull/30186
- Repair action: when the request contents or history end with a user turn that has no non-thought content (only thought or empty text parts), the program replaces its parts with a continuation prompt
- Decision path: ensureTerminalUserTurn and replaceEmptyTrailingUserTurn test the last turn's role ('user') in their own if and call the predicate helper hasNonThoughtContent, which B changed to ignore thought and empty-text parts.
- Why: The checks read the role and part types of the last conversation turn, which R14 codes as Object structure and shape, not entity status.
- Evidence: `if (last?.content.role !== 'user' || hasNonThoughtContent(last.content)) {`
- Rule: R14
- Your answer: 
