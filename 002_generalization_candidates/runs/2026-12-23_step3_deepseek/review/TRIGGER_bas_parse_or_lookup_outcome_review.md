# Parse or lookup outcome (64 items)

Question: does **Parse or lookup outcome** apply to the trigger condition of this event?

## 1. Kilo-Org/kilocode#B13743: suggest **yes** (lean; DeepSeek p=0.52)

- B: https://github.com/Kilo-Org/kilocode/pull/13743
- Repair action: The program shows the completed indicator for a session that finished and has not been seen; after B also for a session with no close outcome that has a pending review suggestion.
- Decision path: Inline in activities: lookup of input.outcomes[id]?.reason; if present, close === 'completed' and not seen; if absent, suggested.has(id).
- Why: Whether the variable-key lookup in the outcomes map returns a close reason selects between the completed/seen test and the suggestion test.
- Evidence: `finished: close ? close === "completed" && !input.outcomes[id]?.seen : suggested.has(id),`
- Rule: R9 (variable-key lookup); boundary lookup pattern
- Your answer: 

## 2. OpenHands/OpenHands#B10528: suggest **yes** (lean; DeepSeek p=0.6)

- B: https://github.com/OpenHands/OpenHands/pull/10528
- Repair action: when a repo-root file is a recognized third-party instruction file (.cursorrules, now also AGENTS.md/AGENT.md variants), the program collects it and loads it as a RepoMicroagent with a fixed name instead of parsing frontmatter
- Decision path: load_microagents_from_dir collects repo-root special files only if they exist; BaseMicroagent.load calls _handle_third_party, which looks up path.name.lower() in PATH_TO_THIRD_PARTY_MICROAGENT_NAME and builds the RepoMicroagent if found; load returns it when not None.
- Why: The decision is whether a map lookup keyed by the file name returns a name; a missing result skips the repair.
- Evidence: `microagent_name = cls.PATH_TO_THIRD_PARTY_MICROAGENT_NAME.get(path.name.lower())`
- Rule: R9
- Your answer: 

## 3. OpenHands/OpenHands#B18686: suggest **yes** (lean; DeepSeek p=0.53)

- B: https://github.com/OpenHands/OpenHands/pull/18686
- Repair action: when a skill is deny-listed, or is a public (catalog) skill not in the enabled allow-list, the program filters it out so it is not loaded; non-public skills bypass the allow-list
- Decision path: The predicate returned by buildSkillEnablementFilter checks disabled.has(name), then !isPublic(name) || enabled.has(name); B made isPublic an argument that callers build with publicSkillTest(catalog), which falls back to the bundled catalog when no server listing exists.
- Why: The rule is variable-key set lookups (disabled.has, enabled.has, publicNames.has) and a fallback when the server catalog listing is missing.
- Evidence: `if (!catalog) return isCatalogSkill; ... return (name) => publicNames.has(name);`
- Rule: R9
- Your answer: 

## 4. OpenHands/OpenHands#B18834: suggest **no** (lean; DeepSeek p=0.47)

- B: https://github.com/OpenHands/OpenHands/pull/18834
- Repair action: when launching a conversation, the program attaches catalog skills to agent_launch_additions.skills: the skill the opening message invokes and, after B, for ACP profiles every enabled catalog skill
- Decision path: buildStartConversationRequest filters buildBundledSkills() inline with `skill.name === invokedSkillName || (options.agentProfileKind === "acp" && isEnabled(skill.name))`, where invokedSkillName comes from findInvokedCatalogSkill(query) and isEnabled from buildSkillEnablementFilter(...); the wrapper resolves skillEnablement only for ACP profiles.
- Why: The filter compares skill names and enablement; the 404-to-null fallback only picks which enablement source is used, not whether skills are attached.
- Evidence: `if (error instanceof HttpError && error.status === 404) return null;`
- Rule: R6; prompt lookup-outcome rule
- Your answer: 

## 5. OpenHands/OpenHands#B19144: suggest **no** (lean; DeepSeek p=0.43)

- B: https://github.com/OpenHands/OpenHands/pull/19144
- Repair action: When a cloud sandbox auto-resume request fails, the program retries the resume request (at G+ only for transient errors, a bounded number of times, while the resume is still active).
- Decision path: The retry predicate passed to useMutation (activeResumeKeyRef.current !== null && retryTransientRequest(failureCount, error)) decides each retry; retryTransientRequest is an imported predicate helper (body not shown). The useEffect guards (backendKind, sandbox_status, suppression) decide whether a resume is started at all and are unchanged by B.
- Why: The suppression lookup only decides whether a resume starts (unchanged by B); the retry decision does not depend on a lookup result.
- Evidence: `if (consumeCloudAutoResumeSuppression(conversation.id))`
- Rule: R6; S3
- Your answer: 

## 6. QwenLM/qwen-code#B10245: suggest **no** (lean; DeepSeek p=0.38)

- B: https://github.com/QwenLM/qwen-code/pull/10245
- Repair action: When the agent's final text is taken from its message history, the program scans most-recent-first and uses the first non-empty, non-thought assistant message.
- Decision path: lastVisibleAnswer (moved by B into agent-types) checks role === 'assistant', !thought and non-empty text inside its loop and returns that text; ArenaManager's getFinalTextFromTranscript and B's new TeamManager setupEventBridge call it (TeamManager unconditionally, then seeds a pending report if a text was found).
- Why: The selection is decided by message role, thought flag and empty text; the caller's undefined test comes after the selection and gates the follow-up seeding, not the repair.
- Evidence: `if (message.role !== 'assistant' || message.thought) continue;`
- Rule: R14; R6
- Your answer: 

## 7. QwenLM/qwen-code#B10315: suggest **no** (lean; DeepSeek p=0.47)

- B: https://github.com/QwenLM/qwen-code/pull/10315
- Repair action: When an agent settles to idle with queued follow-up messages, the program joins them into one prompt, clears the queue and enqueues it to the agent.
- Decision path: The useEffect in AgentQueueFlusher (one mounted per registered agent by the provider, B's new location) checks terminal statuses (drop), then streamingState === Idle, messageQueue.length > 0 and status !== undefined, plus a dedupe ref, and performs the join/clear/enqueue inline.
- Why: The map get defaults a missing queue to empty and the decision is an emptiness test on runtime queue contents plus streaming status, not a lookup success test.
- Evidence: `const messageQueue = agentMessageQueues.get(agentId) ?? EMPTY_MESSAGE_QUEUE;`
- Rule: prompt (emptiness not a lookup); R14
- Your answer: 

## 8. QwenLM/qwen-code#B11084: suggest **yes** (lean; DeepSeek p=0.47)

- B: https://github.com/QwenLM/qwen-code/pull/11084
- Repair action: when an ask_user_question answer key is not a canonical in-range decimal index, the program ignores that answer (B moved the parser to trusted-user-answers.ts and reused it to normalize host-confirmed answers for auto classification)
- Decision path: parseAnswerQuestionIndex returns undefined for non-safe-integer, negative, out-of-range or non-canonical keys; normalizeTrustedUserAnswers (new) tests `if (questionIndex === undefined) continue;` and skips; it is reached via TrustedUserAnswers.record from the scheduler when an approved ask_user_question is confirmed.
- Why: The skip depends on whether parsing the key into a valid index succeeded (undefined result).
- Evidence: `if (questionIndex === undefined) continue;`
- Rule: boundary pattern (missing result skips)
- Your answer: 

## 9. QwenLM/qwen-code#B11596: suggest **no** (lean; DeepSeek p=0.48)

- B: https://github.com/QwenLM/qwen-code/pull/11596
- Repair action: when the Responses endpoint rejects a replayed reasoning item id (and, after B, rejects encrypted reasoning content), the program retries the request once with those reasoning items downgraded
- Decision path: connect() classifies a non-2xx response onto the error (`err.reasoningIdRejection = parseReasoningIdRejection(...)`, `err.encryptedReasoningRejected = isEncryptedReasoningRejection(status, body)` - status 400 and error code invalid_encrypted_content); connectWithReasoningReplayRecovery catches, calls buildReasoningReplayRetry (reads those error fields, returns undefined when nothing would change) and `if (!retryRequest) throw error;` before reconnecting once.
- Why: Parse failures of the error body only return false as a degenerate guard; what selects the retry is the status and error code.
- Evidence: `if (!envelope || !isPlainObject(envelope.value)) return false;`
- Rule: R6, K2
- Your answer: 

## 10. QwenLM/qwen-code#B11684: suggest **yes** (lean; DeepSeek p=0.55)

- B: https://github.com/QwenLM/qwen-code/pull/11684
- Repair action: when the Responses endpoint rejects a replayed reasoning item id as over its maximum length, the program downgrades/removes the rejected reasoning items and (new in B) removes their following function-call group and the group's outputs before the single retry
- Decision path: The rejection (ReasoningIdRejection, produced by parsing the 400 error elsewhere) reaches downgradeRejectedReasoningItems, which checks the named item is reasoning, the id length vs maxLength, exceedsMax per item, followingCallGroup for the unit, and droppedCallIds/unitDroppedOriginals set lookups to drop outputs and bare episodes.
- Why: Whether an output or bare reasoning is removed depends on variable-key lookups in sets built during the pass (droppedCallIds, unitDroppedOriginals).
- Evidence: `droppedCallIds.has(`${item.type}:${item.call_id}`)`
- Rule: R9
- Your answer: 

## 11. QwenLM/qwen-code#B12773: suggest **yes** (lean; DeepSeek p=0.6)

- B: https://github.com/QwenLM/qwen-code/pull/12773
- Repair action: When a picked model row carries a base URL, the program persists the auxiliary model selector with the \0baseUrl endpoint suffix so the exact provider endpoint is pinned (at G+ also for fast and compaction models).
- Decision path: encodeAuxModelSelector tests selected.includes('::'), parses the key and appends the suffix when parsed.baseUrl is present; handleSelect calls it under if (isFastModelMode) / isVisionModelMode / compaction / image branches (fast and compaction call sites added by B).
- Why: Whether the suffix is written depends on whether parsing the selection key found a \0baseUrl part.
- Evidence: `const nullIdx = rest.indexOf('\0'); if (nullIdx >= 0) { ... baseUrl: rest.slice(nullIdx + 1),`
- Rule: taxonomy basis 8
- Your answer: 

## 12. QwenLM/qwen-code#B12972: suggest **yes** (lean; DeepSeek p=0.5)

- B: https://github.com/QwenLM/qwen-code/pull/12972
- Repair action: when a protocol integer (attestation protocolVersion/epoch, and after B the worker ready record, provision seed and request protocolVersion) is not an exact integer of the required value, the program rejects the response or record with a protocol error
- Decision path: requiredPositiveLong: `Long value = BrokerValues.exactLong(response.get(field)); if (value == null || value <= 0) throw protocol(...)`; requireProtocol: `if (!Long.valueOf(2L).equals(BrokerValues.exactLong(...))) throw`; exactLong returns null unless exactInteger accepts the parsed type (Integer/Long/BigInteger/integral BigDecimal) and the value fits in a long.
- Why: The rejection fires when converting the parsed JSON value to an exact long fails (exactLong returns null).
- Evidence: `Long value = BrokerValues.exactLong(response.get(field));
        if (value == null || value <= 0) {`
- Rule: taxonomy basis 8
- Your answer: 

## 13. QwenLM/qwen-code#B13788: suggest **yes** (lean; DeepSeek p=0.4)

- B: https://github.com/QwenLM/qwen-code/pull/13788
- Repair action: when a compression side-query's estimated prompt plus requested output would exceed the effective window, the program clamps the requested output budget to the remaining window (now capped at the server-reported ceiling on the main route)
- Decision path: compress() computes reactiveContextCeiling from opts.observedServerCeiling, opts.observedServerCeilingKind, sideQueryOnMainRoute and opts.requestRouteKey, sets budgetWindow (or the compaction model window found in the registry), and passes it to computeCompactionOutputBudget; the ceiling values are threaded in from the reactive overflow handler.
- Why: Off the main route, the clamp window depends on whether the registry lookup found an entry with a window, falling back to contextLimit otherwise.
- Evidence: `: (compactionModelWindow ?? contextLimit);`
- Rule: R9; prompt basis (find/lookup missing result)
- Your answer: 

## 14. QwenLM/qwen-code#B14117: suggest **yes** (lean; DeepSeek p=0.53)

- B: https://github.com/QwenLM/qwen-code/pull/14117
- Repair action: when a server's declared extensions provably do not cover the queried file's attributable extension, the program treats the server as irrelevant and excludes it from vetoing a clean diagnostics result
- Decision path: Predicate helper serverDeclaredIrrelevant (with isAttributableDiagnosticExtension and declaredOwnerExtensions) decides; requireReadyHandles, newlyReadyDiagnosticHandles and unreachableDiagnosticServers filter on its result. It reads the URI extension, the alias tables B extended, and server config (languages, extensionToLanguage), optionally restricted by serverName.
- Why: Whether diagnosticExtensionsForLanguageId finds a table row (undefined vs list) decides the fallback ownership set, and an unparseable URI yields undefined extension.
- Evidence: `return base === undefined && aliases === undefined
    ? undefined`
- Rule: R9
- Your answer: 

## 15. QwenLM/qwen-code#B14265: suggest **no** (lean; DeepSeek p=0.63)

- B: https://github.com/QwenLM/qwen-code/pull/14265
- Repair action: when a tool call is glob in a Session whose profile declares glob (the /2 search profiles and, after B, the read profile), the program treats the call as pre-approved and does not ask the operator
- Decision path: In approve(): `refusals[index] || skill-catalog || hookPermission allow || !hostedApprovalAsks(approval.settings, request.call.name, globProfile)` then continue; globProfile = isHostedWorkspaceGlobProfile(this.profile), where this.profile is set from the constructor extras.
- Why: The glob pre-approval does not depend on whether a lookup succeeds; the hookPermission map read is a separate reason to skip asking, not part of the glob rule B changed.
- Evidence: `this.hookPermission.get(request.call.callId) === 'allow' ||`
- Rule: R6, R9
- Your answer: 

## 16. QwenLM/qwen-code#B14292: suggest **yes** (lean; DeepSeek p=0.38)

- B: https://github.com/QwenLM/qwen-code/pull/14292
- Repair action: when a built-in tool writes a workspace file, the program builds a workspace artifact candidate for it; B replaces A's extension whitelist (skip) with an updateOnly candidate for non-artifact-like files or record_as_artifact=false
- Decision path: resolveRecordedWorkspaceFile returns null when recording is disabled, the path cannot be made workspace-canonical, or it has a skipped directory; buildWorkspaceArtifactCandidate returns null on that or on safety checks, then sets updateOnly when the ARTIFACT_KIND_BY_EXTENSION lookup misses or options.recordAsArtifact === false (passed from write_file).
- Why: The path rule depends on whether canonical resolution returns a workspace path (null skips), and the kind map lookup missing switches to updateOnly.
- Evidence: `const workspacePath = toCanonicalWorkspaceArtifactPath(resolvedFile, resolvedRoot); if (!workspacePath) { return null; }`
- Rule: R9, prompt boundary 'find/get/map lookup whose missing result skips'
- Your answer: 

## 17. QwenLM/qwen-code#B14377: suggest **no** (lean; DeepSeek p=0.4)

- B: https://github.com/QwenLM/qwen-code/pull/14377
- Repair action: when a Turn whose submission was attempted is about to be terminally failed, the program cancels the admitted Turn through the Session's bound Harness first (B adds recovery-based cancellation after restarts and retries while it is not ready)
- Decision path: fail() re-reads the Turn, checks submissionAttempted, computes recoveryBlocked from the failure code and passes it to cancelAdmittedTurnBeforeTerminalFail, which checks harnessEventEpoch, workspace-files availability, `recoveryBlocked && workspace && RUNNING`, harnessBootId/bindHarness, and a caught 409 hosted_turn_recovery_required.
- Why: The only lookup-missing branch (findTurn returning null) is a defensive guard for a vanished row, not a real use case of the cancellation.
- Evidence: `TurnRecord current = store.findTurn(...).orElse(null); if (current == null) { return true; }`
- Rule: R6, prompt defensive-check exclusion
- Your answer: 

## 18. QwenLM/qwen-code#B15318: suggest **no** (lean; DeepSeek p=0.48)

- B: https://github.com/QwenLM/qwen-code/pull/15318
- Repair action: when the effective compaction selector resolves to the main model's route (B: by route equivalence, not raw string equality) and the other gates hold, the program sends the compression through the shared cache-sharing request instead of the cold summarizer path
- Decision path: Inline in compress: canShareCache = sideQueryOnMainRoute (from the local onMainRoute helper B extracted) && providerSupportsCacheSharing && hasProviderTokenCount && sharedRequestFits (against reactiveContextCeiling from opts.observedServerCeiling) && !opts.requestPayloadTooLarge.
- Why: resolveModelId's possibly-undefined result only falls back to the raw selector for comparison; whether resolution succeeds does not decide the path.
- Evidence: `(resolved?.modelId ?? model) === config.getModel() &&`
- Rule: prompt basis 'parse or lookup outcome'
- Your answer: 

## 19. QwenLM/qwen-code#B16060: suggest **no** (lean; DeepSeek p=0.63)

- B: https://github.com/QwenLM/qwen-code/pull/16060
- Repair action: when the Linux installer smoke test runs for a required installer kind (AppImage/deb by default, rpm when requested), the program extracts that installer and verifies its bundled runtime (and the rpm dependency/glibc contract)
- Decision path: The workflow step adds `--require rpm --expect-glibc` when `matrix.rpm == 'true'`; parseInstallerArgs builds the required list (default appImage,deb); findLinuxInstallers resolves exactly one file per required kind; main calls smokeInstaller only `if (installer)`, and smokeInstaller branches on type (rpm adds verifyRpmDependencies).
- Why: `if (installer)` only skips kinds the caller did not require; the deciding information is the caller-supplied --require option, and a missing required installer throws rather than skips.
- Evidence: `for (const [type, installer] of Object.entries(kinds)) {
    if (installer) smokeInstaller(installer, type, expectGlibc);`
- Rule: R6; prompt lookup-outcome rule
- Your answer: 

## 20. QwenLM/qwen-code#B16149: suggest **no** (lean; DeepSeek p=0.63)

- B: https://github.com/QwenLM/qwen-code/pull/16149
- Repair action: when a numeric channel field value is at or below exclusiveMinimum or above maximum (and is not the unchanged stored value), the program rejects it as invalid config / outOfRange
- Decision path: Inline in assertDescriptorValue (store) and validateChannelEditorDraft (editor): field kind and number type checks, range comparisons against exclusiveMinimum/maximum, and B's unchanged-stored-value exemption; the !Number.isFinite(parsed) check leads to a separate 'number' error branch.
- Why: The failed-number parse goes to a different error ('number'), not the out-of-range rejection, and the stored-value comparison reads the stored config value rather than whether a lookup succeeded.
- Evidence: `if (!Number.isFinite(parsed)) { errors[field.key] = 'number'; } else if ( !unchanged && ((field.exclusiveMinimum`
- Rule: R2, R6, K2, R9
- Your answer: 

## 21. QwenLM/qwen-code#B17218: suggest **no** (lean; DeepSeek p=0.52)

- B: https://github.com/QwenLM/qwen-code/pull/17218
- Repair action: when a tool-result send records a repeated identical tool call that the loop detector flags, the program hard-stops the turn (LoopDetected, end interaction, return), now also for host-guarded sessions
- Decision path: For SendMessageType.ToolResult, each functionResponse part is fed to loopDetector.recordToolResultByCallId(...); if it returns true the client yields LoopDetected and returns. B removed the `!options?.toolLoopGuardsByHost` gate here and in the stream-loop checkAlwaysOnSafeties guard.
- Why: The only lookup-like guard skips parts without a call id (defensive); the decision is the detector's duplicate determination.
- Evidence: `if (!functionResponseId) continue;`
- Rule: R6
- Your answer: 

## 22. QwenLM/qwen-code#B17513: suggest **no** (lean; DeepSeek p=0.48)

- B: https://github.com/QwenLM/qwen-code/pull/17513
- Repair action: when cache retention is configured to '1h', the program stamps ttl:'1h' on cache_control anchors to request the extended cache tier instead of omitting ttl (B extends this from Anthropic anchors to qwen4 DashScope cache breakpoints)
- Decision path: Converter code is not in the input; per gh pr diff (K1), B adds DashScope resolveCacheControl(model), which returns the ttl:'1h' marker when the wire model starts with 'qwen4' and this.contentGeneratorConfig.cacheRetention === '1h'; addCacheControlToContentArray passes that marker unchanged to addCacheControlToContent.
- Why: No parse or lookup result decides it; the value is compared with '1h' directly.
- Evidence: `this.contentGeneratorConfig.cacheRetention === '1h'`
- Rule: prompt basis guidance
- Your answer: 

## 23. QwenLM/qwen-code#B18747: suggest **yes** (lean; DeepSeek p=0.63)

- B: https://github.com/QwenLM/qwen-code/pull/18747
- Repair action: when a tool result carries media, the program moves the media out of the tool output into a follow-up user message (B makes this the default for images too, keeping a regular tool image inline only when splitToolMedia is explicitly false)
- Decision path: In convertGeminiContentsToResponsesInput's promoteMediaPart closure: `mediaPart.type === 'input_image' && options?.splitToolMedia === false && !isCustomToolOutput` keeps the image inline, otherwise the media is staged; isCustomToolOutput = freeformExec && (fr.name === EXEC || customCallIds.has(fr.id)); a non-empty pendingToolMediaParts pushes the user message.
- Why: Whether the output counts as a custom tool output (which forces promotion) depends on a variable-key lookup of the call id in customCallIds.
- Evidence: `(fr.name === ToolNames.EXEC || customCallIds.has(fr.id ?? ''));`
- Rule: R9
- Your answer: 

## 24. QwenLM/qwen-code#B19450: suggest **no** (lean; DeepSeek p=0.5)

- B: https://github.com/QwenLM/qwen-code/pull/19450
- Repair action: when the title follows the user's language and the selected excerpt cuts off the latest user message, the program prepends a user-language sample (now also on the opening-anchored head path)
- Decision path: tryGenerateSessionTitle sets useConversationLanguage from the output-language preference (missing or 'auto' marker) and chooses flattenToHead vs flattenToTail by anchorOpening (options.preferOpening); each flatten function adds the sample only when preserveUserLanguage and the latest user text does not survive the cut.
- Why: preference === undefined reflects an absent preference setting/file rather than a failed parse or map lookup; other searches only skip degenerate empties.
- Evidence: `const useConversationLanguage = preference === undefined || isAuto;`
- Rule: R6, prompt Parse or lookup
- Your answer: 

## 25. QwenLM/qwen-code#B4909: suggest **no** (lean; DeepSeek p=0.42)

- B: https://github.com/QwenLM/qwen-code/pull/4909
- Repair action: when an extracted extension archive has no supported manifest at its root but a single top-level directory that holds one, the program flattens it by moving that directory's files up and removing the directory
- Decision path: flattenSingleExtensionDirectory checks root manifest, entry count <= 2, a lone directory, and the manifest inside it (via hasSupportedExtensionSourceManifest over SUPPORTED_EXTENSION_MANIFESTS), then a collision check; extractArchiveFile calls it after isSupportedArchivePath, and checkForExtensionUpdate calls extractArchiveFile only when isSupportedArchivePath(source).
- Why: The find over directory entries is a filesystem structure test, and the URL-parse failure in getSupportedArchiveExtension only rejects malformed sources (degenerate).
- Evidence: `if (!lonelyDir) {
    return;
  }`
- Rule: R6, K2
- Your answer: 

## 26. QwenLM/qwen-code#B5892: suggest **no** (lean; DeepSeek p=0.48)

- B: https://github.com/QwenLM/qwen-code/pull/5892
- Repair action: on Windows, when a PTY shell is torn down (exit cleanup, cancel, and now normal completion or post-promote settle while the shell is still alive), the program kills the shell process (tree) with taskkill
- Decision path: getCleanupStrategy picks windowsStrategy by `os.platform() === 'win32'`; the finalizer and firePostSettle check `os.platform() === 'win32' && ShellExecutionService.isPtyActive(pid)` (process.kill(pid,0) liveness) and call windowsKillPid(pid, tree) where tree = cancelKillDispatched; performCancelKill checks `!ptyProcess.pid || exited` and win32.
- Why: isPtyActive checks process liveness with process.kill(pid, 0), not a map or parse lookup, so it is runtime entity state.
- Evidence: `return process.kill(pid, 0);`
- Rule: R9, R14; body via gh api (K1)
- Your answer: 

## 27. QwenLM/qwen-code#B6421: suggest **yes** (lean; DeepSeek p=0.58)

- B: https://github.com/QwenLM/qwen-code/pull/6421
- Repair action: when the streaming pending buffer's estimated rendered height exceeds the commit budget, the program commits finished chunks (up to a blank-line boundary) into scrollback
- Decision path: useGeminiStream's loop calls fitPendingSlice (returns keptLines/clipped; B changed the table height estimate), breaks when not clipped, searches back from keptLines for a blank line and breaks when none is found or the split point is invalid, then calls commitItem.
- Why: Not finding a blank-line boundary (B changed where the search starts) skips the commit.
- Evidence: `if (boundaryLine < 0) break; // no block boundary yet → keep pending`
- Rule: prompt boundary (find missing result)
- Your answer: 

## 28. QwenLM/qwen-code#B7425: suggest **yes** (lean; DeepSeek p=0.58)

- B: https://github.com/QwenLM/qwen-code/pull/7425
- Repair action: when a session transcript is about to be deleted, the program salvages its usage summary into usage history first (now also for a co-existing archived copy, best-effort), so deletion still proceeds
- Decision path: removeSessionFiles checks the session-id pattern, whether readProjectSessionHead finds the active or archived transcript, and (B) fs.existsSync(archivedPath) before calling salvageUsageBestEffort and deleting.
- Why: Whether readProjectSessionHead finds the active or archived transcript decides which salvage-and-delete branch runs.
- Evidence: `const active = await this.readProjectSessionHead(sessionId, activePath); if (active) {`
- Rule: prompt boundary (lookup whose missing result skips/allows), R9
- Your answer: 

## 29. QwenLM/qwen-code#B8536: suggest **yes** (lean; DeepSeek p=0.63)

- B: https://github.com/QwenLM/qwen-code/pull/8536
- Repair action: when a DashScope request forces tool_choice=required while thinking is enabled, the program deletes tool_choice (B now gates the enable_thinking clause to qwen-family wire models)
- Decision path: Inline in the pipeline request builder: `isDashScope && typed['tool_choice'] === 'required' && (thinkingMandatory || (isQwenFamilyWireModel(model) && (typed['enable_thinking'] === true || reasoning_effort string not 'none')))`; thinkingMandatory = requiresThinking(model) (requiredThinkingModels.has or config flag).
- Why: thinkingMandatory, on the decision path, comes from a variable-key lookup of the model in the runtime-learned requiredThinkingModels set.
- Evidence: `this.requiredThinkingModels.has(normalizedModel) ||`
- Rule: R9, boundary pattern for lookups
- Your answer: 

## 30. QwenLM/qwen-code#B8590: suggest **no** (lean; DeepSeek p=0.48)

- B: https://github.com/QwenLM/qwen-code/pull/8590
- Repair action: when a shell command contains command substitution (now also a line-continuation-hidden $( or ${parameter@P}), the program flags it, shows the substitution warning and does not auto-approve it as read-only
- Decision path: The lexical scanner detectCommandSubstitution (predicate helper, used by hasShellSubstitution and checkCommandPermissions) and the AST classifier evaluateSubstitutions/classifyInternal (node types @/P, re-classification after removing line continuations) decide; callers act on the result.
- Why: B's changed checks are lexical scans of the command text and AST node-type tests; the pre-existing root.hasError parse guard is not what B changed and is not the substitution decision itself.
- Evidence: `/^\$\{[A-Za-z_][A-Za-z0-9_]*@P\}/.test(command.slice(i))`
- Rule: R6, S3
- Your answer: 

## 31. aaif-goose/goose#B11177: suggest **no** (lean; DeepSeek p=0.63)

- B: https://github.com/aaif-goose/goose/pull/11177
- Repair action: when thinking is disabled for an adaptive Claude model, the program sends an explicit thinking {type: disabled} field instead of omitting it
- Decision path: In bedrock_anthropic_thinking_fields (and the Anthropic formatter) the Disabled branch tests requires_explicit_thinking_disable, a predicate that checks the canonical catalog thinking_mode == Adaptive; the thinking type comes from configured reasoning/effort; the Anthropic path also checks !obj.contains_key("thinking").
- Why: The deciding information is the model's catalog thinking_mode (model metadata), not whether the catalog lookup or the anthropic. prefix split succeeded; an unknown model simply is not adaptive.
- Evidence: `canonical_thinking_mode(provider_name, model_name) == Some(ThinkingMode::Adaptive)`
- Rule: R9, prompt boundary (model identity)
- Your answer: 

## 32. aaif-goose/goose#B11339: suggest **no** (lean; DeepSeek p=0.57)

- B: https://github.com/aaif-goose/goose/pull/11339
- Repair action: when a default builtin extension is explicitly disabled in config, the program skips loading it at session start
- Decision path: selected_builtin_extensions checks `configured_enabled_state(config, builtin) != Some(false)` for builtins in the `defaults` list and pushes the rest; whether a builtin is in `defaults` (checked) or `explicit` (never checked) is decided upstream by AcpBuiltinSelection::from_requested, which `goose acp` run() now uses.
- Why: The check reads the configured enabled value (missing and true both load); it is a settings value, not a lookup success test.
- Evidence: `configured_enabled_state(config, builtin) != Some(false)`
- Rule: R9 (settings field takes the source category)
- Your answer: 

## 33. aaif-goose/goose#B13043: suggest **no** (lean; DeepSeek p=0.63)

- B: https://github.com/aaif-goose/goose/pull/13043
- Repair action: when a non-cancelled ACP turn ends on an error message (authentication in A, now any error), the program returns a JSON-RPC error from session/prompt instead of EndTurn
- Decision path: forward_agent_stream tracks last_message_was_error and, after the stream when !was_cancelled, loads the saved session and applies turn_failure and find_map(prompt_error_from_message_content); the latter maps MessageContent::Error kinds (Authentication, CreditsExhausted, other) to typed JSON-RPC errors that the client's isAcpTurnError then handles.
- Why: The Option chain tests whether the conversation ends on an error and which content part is an error, which is message structure (R14), not a variable-key lookup or parse result.
- Evidence: `.and_then(turn_failure)
                    .and_then(|message| {`
- Rule: R14; R9
- Your answer: 

## 34. aaif-goose/goose#B13226: suggest **no** (lean; DeepSeek p=0.6)

- B: https://github.com/aaif-goose/goose/pull/13226
- Repair action: when the models endpoint returns an error object, the program classifies it by its type into a specific ProviderError (auth, rate limit, credits, server, now context length)
- Decision path: fetch_models_from_api checks `json.get("error")` and calls the extracted error_for_type, which matches the error type and returns the ProviderError.
- Why: The deciding checks read a fixed `error` field and its `type` string, not whether a parse or lookup succeeded.
- Evidence: `json.get("error")`
- Rule: R9 (fixed field = Object structure)
- Your answer: 

## 35. aaif-goose/goose#B5518: suggest **no** (lean; DeepSeek p=0.42)

- B: https://github.com/aaif-goose/goose/pull/5518
- Repair action: when an OpenAI provider request fails with a retryable error, the program retries it through ProviderRetry::with_retry (B adds it to complete, stream, model listing and embeddings)
- Decision path: Each call site wraps the request in self.with_retry(...) unconditionally; inside the closure, non-success status is mapped with map_http_error_to_provider_error and a JSON `error` field becomes ProviderError::Authentication; with_retry (retry.rs, not shown) decides retry by error kind.
- Why: No map lookup or parse-success test decides the retry; JSON parse failures only become errors before the retry decision, which uses the error kind.
- Evidence: `let json = handle_response_openai_compat(response).await?;`
- Rule: prompt basis rules
- Your answer: 

## 36. aaif-goose/goose#B6210: suggest **no** (lean; DeepSeek p=0.37)

- B: https://github.com/aaif-goose/goose/pull/6210
- Repair action: when a deep link arrives before a window/React is ready, the program keeps it as pendingDeepLink and delivers the IPC message when React reports ready (B defers on cold start and sends directly in the react-ready handler)
- Decision path: The open-url handler (guarded by `process.platform !== 'win32'`) sends add-extension/open-shared-session at once only when `existingWindows.length > 0`, otherwise creates a window and leaves pendingDeepLink set; the react-ready handler tests `pendingDeepLink && window` and the URL hostname before sending.
- Why: The `window` presence check after fromWebContents is defensive; the deferral is decided by whether windows exist and a link is pending, not by a failed lookup or parse.
- Evidence: `const window = BrowserWindow.fromWebContents(event.sender); ... if (pendingDeepLink && window) {`
- Rule: R6, prompt defensive-check exclusion
- Your answer: 

## 37. anomalyco/opencode#B21964: suggest **no** (lean; DeepSeek p=0.47)

- B: https://github.com/anomalyco/opencode/pull/21964
- Repair action: when LSP reports error diagnostics after a write/edit/patch, the program limits them to 20 per file (and 5 other files in write) with an '... and N more' suffix
- Decision path: LSP.Diagnostic.report filters `severity === 1`, returns '' when none, slices to MAX_PER_FILE and adds the suffix when `more > 0`; write's loop skips other files once `projectDiagnosticsCount >= MAX_PROJECT_DIAGNOSTICS_FILES`; callers append only `if (block)`.
- Why: The map lookup `diagnostics[path] ?? []` only supplies an empty default; truncation is decided by the count compared with the limit.
- Evidence: `LSP.Diagnostic.report(filePath, diagnostics[normalizedFilePath] ?? [])`
- Rule: R6 (defensive defaults), boundary patterns
- Your answer: 

## 38. anomalyco/opencode#B31618: suggest **yes** (lean; DeepSeek p=0.63)

- B: https://github.com/anomalyco/opencode/pull/31618
- Repair action: when a per-server MCP timeout is not set, the program falls back to the experimental MCP timeout (or default) for MCP tool and catalog requests
- Decision path: The helper requestTimeout chooses the timeout with a ?? chain: in-memory s.config[name]?.timeout, then the configured server entry timeout, then the fallback; call sites pass its result to the request functions.
- Why: The fallback runs when the variable-key lookup s.config[name] (and the configured entry) yields no timeout, which R9 treats as a lookup outcome.
- Evidence: `return s.config[name]?.timeout ?? staticTimeout ?? fallback`
- Rule: R9
- Your answer: 

## 39. anomalyco/opencode#B34686: suggest **no** (lean; DeepSeek p=0.37)

- B: https://github.com/anomalyco/opencode/pull/34686
- Repair action: when store is not true and the model's SDK package is a Responses provider (now including @ai-sdk/github-copilot), the program strips itemId from provider options before serialization
- Decision path: Inline in message(): options.store !== true, key (sdkKey result) truthy, model.api.npm in the provider list; the mapping callback skips options without an itemId under key.
- Why: The key check is defensive (every listed SDK has a key) and the callback's test is presence of the fixed itemId field, which is object structure, not a lookup outcome.
- Evidence: `if (!options?.[key] || !("itemId" in options[key])) return options`
- Rule: R6, R9
- Your answer: 

## 40. anomalyco/opencode#B6420: suggest **no** (lean; DeepSeek p=0.58)

- B: https://github.com/anomalyco/opencode/pull/6420
- Repair action: when a SKILL.md matches the Claude skills glob under a .claude directory, the program loads it as a skill (B: .claude dirs walked up from the directory to the worktree, plus ~/.claude if it exists)
- Decision path: In Skill.state: Filesystem.up finds `.claude` dirs between Instance.directory and worktree; `if (await exists(globalClaude)) claudeDirs.push(globalClaude)`; CLAUDE_SKILL_GLOB ("skills/**/SKILL.md", changed by B) scanned in each dir; addSkill skips unparsable files.
- Why: The parse checks in addSkill only skip malformed SKILL.md files (degenerate input); the situations are chosen by directory existence and glob path matches.
- Evidence: `const parsed = Info.pick({ name: true, description: true }).safeParse(md.data)
      if (!parsed.success) return`
- Rule: R6, K2
- Your answer: 

## 41. charmbracelet/crush#B2982: suggest **no** (lean; DeepSeek p=0.63)

- B: https://github.com/charmbracelet/crush/pull/2982
- Repair action: when the model can reason and the configured reasoning effort is one of the model's supported levels and no effort option is already set, the program injects the reasoning effort into provider options
- Decision path: Inline in getProviderOptions: shouldSetEffort (catalog CanReason and ReasoningLevels contains configured effort), plus per-provider !hasEffort / !hasReasoningEffort checks on the merged options map and the provider type switch.
- Why: The has-key tests use fixed keys on the merged provider-options configuration, which R9 assigns to the settings source, and the effort membership test is against catalog levels, not a lookup outcome.
- Evidence: `_, hasReasoningEffort := mergedOptions["reasoning_effort"]`
- Rule: R9
- Your answer: 

## 42. google-gemini/gemini-cli#B14297: suggest **no** (lean; DeepSeek p=0.53)

- B: https://github.com/google-gemini/gemini-cli/pull/14297
- Repair action: when an MCP server provides initialization instructions, the program includes them in the system instructions under a heading for that server
- Decision path: B removed the useInstructions config gate; the only remaining check in getMcpInstructions is whether client.getInstructions() returned a non-empty value.
- Why: The remaining truthiness check only skips servers with empty or missing instructions, a degenerate guard, so no basis category applies.
- Evidence: `const clientInstructions = client.getInstructions();
      if (clientInstructions) {`
- Rule: R6, S6, S1
- Your answer: 

## 43. google-gemini/gemini-cli#B14456: suggest **no** (lean; DeepSeek p=0.53)

- B: https://github.com/google-gemini/gemini-cli/pull/14456
- Repair action: after memory is refreshed, the program updates the chat's system instruction if the chat is initialized (B: shared refreshMemory, now also used by the a2a server's /memory refresh and add)
- Decision path: refreshMemory calls `config.updateSystemInstructionIfInitialized()` unconditionally after reloading; the check is inferred inside that method from its name. CLI refresh calls refreshMemory under `if (config)`; a2a RefreshMemoryCommand calls it unconditionally; AddMemoryCommand calls it after `if (tool)`.
- Why: The `getTool` lookup in AddMemoryCommand only guards against a missing save_memory tool, a defensive check that does not pick real situations of the repair.
- Evidence: `const tool = toolRegistry.getTool(result.toolName);
    if (tool) {`
- Rule: R6
- Your answer: 

## 44. google-gemini/gemini-cli#B15679: suggest **yes** (lean; DeepSeek p=0.5)

- B: https://github.com/google-gemini/gemini-cli/pull/15679
- Repair action: in non-interactive mode, when the auth type is missing, mismatches the enforced type or fails validation, the program reports the error (as JSON when output is JSON) and exits
- Decision path: validateNonInteractiveAuth checks enforcedType mismatch, `!effectiveAuthType`, and validateAuthMethod's error, then its catch outputs JSON or text; B's new sandbox path calls it only when `!partialConfig.isInteractive()`.
- Why: One check fires when resolving an auth type from settings or environment yields nothing, a real failure case the repair reports.
- Evidence: `if (!effectiveAuthType) {`
- Rule: prompt basis definition 8; R6 (real case, not a defensive guard)
- Your answer: 

## 45. google-gemini/gemini-cli#B16051: suggest **no** (lean; DeepSeek p=0.63)

- B: https://github.com/google-gemini/gemini-cli/pull/16051
- Repair action: when /terminal-setup runs in a detected VS Code-style terminal without kitty protocol, the program writes Shift+Enter/Ctrl+Enter keybindings to that terminal's keybindings.json
- Decision path: Detection helpers getTerminalProgram/detectTerminal classify the terminal from env vars and parent process name; terminalSetup checks isKittyProtocolEnabled, !terminal and a switch that calls configureX (configureVSCodeStyle).
- Why: The null result only means none of the env/process-name checks matched; the information used is environment variables and process name text, not a parse or lookup success.
- Evidence: `if (!terminal) {`
- Rule: prompt parse-or-lookup boundary; R6
- Your answer: 

## 46. google-gemini/gemini-cli#B17422: suggest **yes** (lean; DeepSeek p=0.57)

- B: https://github.com/google-gemini/gemini-cli/pull/17422
- Repair action: when a tool name refers to a subagent, the program skips registering it in the subagent's tool registry to prevent recursion (B: also when the tool list is omitted and all parent tools are inherited)
- Decision path: registerToolByName (B's helper that checks and acts): `if (allAgentNames.has(toolName)) return`. create() calls it for string refs under `if (definition.toolConfig)` and, new in B, for every parent tool name in the else branch.
- Why: The skip is decided by a variable-key membership lookup in the set of registered agent names.
- Evidence: `if (allAgentNames.has(toolName)) {`
- Rule: R9
- Your answer: 

## 47. google-gemini/gemini-cli#B22407: suggest **yes** (lean; DeepSeek p=0.5)

- B: https://github.com/google-gemini/gemini-cli/pull/22407
- Repair action: when a session is deleted manually, the program also removes its logs, tool outputs and session directory, now for every session file sharing the derived shortId (parent and subagents).
- Decision path: deleteSession derives a shortId and getMatchingSessionFiles returns the files to clean; deleteSessionAndArtifacts reads each file's sessionId and calls the cleanup helpers only if it was found; each helper has existence/containment guards.
- Why: Artifact cleanup runs only if parsing the session file yields a sessionId (B added this gate).
- Evidence: `if (fullSessionId) {
        this.deleteSessionLogs(fullSessionId, tempDir);`
- Rule: R6, R9
- Your answer: 

## 48. google-gemini/gemini-cli#B25816: suggest **yes** (lean; DeepSeek p=0.63)

- B: https://github.com/google-gemini/gemini-cli/pull/25816
- Repair action: when a session log has too few user messages or no user/assistant messages (after rewinds), the program excludes it from session processing (new in B: computed for JSONL logs used by the memory and summary services)
- Decision path: loadConversationRecord computes userMessageCount and hasUserOrAssistantMessage from message types, now tracking kinds per message id so rewinds remove them (indexOf on the rewind target, map delete/clear); memoryService's shouldProcessConversation reads userMessageCount from the returned record via getUserMessageCount and compares with MIN_USER_MESSAGES, alongside kind and idle-time checks.
- Why: Which messages still count depends on whether the rewind target id is found in the tracked ids (found: remove after it; not found: clear all), the rewind handling B changed.
- Evidence: `const idx = messageIds.indexOf(rewindId); if (idx !== -1) { ... messageKinds.delete(removedId); } else { ... messageKinds.clear();`
- Rule: R9 (variable-key lookup)
- Your answer: 

## 49. google-gemini/gemini-cli#B28472: suggest **no** (lean; DeepSeek p=0.43)

- B: https://github.com/google-gemini/gemini-cli/pull/28472
- Repair action: When cached credentials are ADC-type credentials (formerly external_account_authorized_user or service_account, now any type other than authorized_user), the program builds a GoogleAuth client from them instead of the OAuth2 flow.
- Decision path: In initOauthClient, the loop over loaded credentials calls the isAdcCredentials predicate (type field != 'authorized_user'); the ADC client is returned only if getAccessToken yields a token, failures fall through.
- Why: Loading and parsing credential files happens in a helper that only supplies the input list; the decision tests the credential type, not whether parsing succeeded.
- Evidence: `for (const credentials of credentialsList) { if (isAdcCredentials(credentials)) {`
- Rule: Step 1 (helpers that only compute a value excluded)
- Your answer: 

## 50. google-gemini/gemini-cli#B29581: suggest **no** (lean; DeepSeek p=0.45)

- B: https://github.com/google-gemini/gemini-cli/pull/29581
- Repair action: when an @-command path with a trailing line/column/range suffix does not resolve directly, the program strips the suffix and retries resolving (and uses the base path for ignore checks, extraction and permission checks)
- Decision path: resolveAtCommandPath retries inline after fs.stat fails / nothing resolves, if stripLineNumberSuffix (LINE_NUMBER_SUFFIX_REGEX) returns a different base path; resolveFilePaths, tryExtractPath and checkPermissions reuse the helper; callers invoke resolution unconditionally.
- Why: The retry depends on the path not existing on disk (Filesystem) and on a regex match of the suffix (lexical, excluded from lookup outcome).
- Evidence: `const strippedPath = stripLineNumberSuffix(pathName);`
- Rule: prompt basis boundary
- Your answer: 

## 51. google-gemini/gemini-cli#B29989: suggest **yes** (lean; DeepSeek p=0.42)

- B: https://github.com/google-gemini/gemini-cli/pull/29989
- Repair action: when text holds escaped newline sequences (\n, \r\n), the program converts them to real newlines, now sparing double-escaped backslashes, code spans, quoted escape tokens and Windows drive paths.
- Decision path: normalizeEscapedNewlines checks for \n and backticks, finds matching backtick runs (map lookup of the last run per length) to skip code spans, and normalizeNonCodeSegment's replace callback skips preserved tokens and matches for which the predicate isWindowsDrivePathSegment returns true; callers invoke it unconditionally.
- Why: Whether a code span is preserved depends on a map lookup finding a later closing run of the same length.
- Evidence: `(maxRunIndexByLen.get(openRun.len) ?? -1) <= r`
- Rule: R9
- Your answer: 

## 52. google-gemini/gemini-cli#B4622: suggest **no** (lean; DeepSeek p=0.47)

- B: https://github.com/google-gemini/gemini-cli/pull/4622
- Repair action: when browser launch is suppressed (NO_BROWSER or no usable browser environment), the program uses the manual user-code auth flow instead of opening a browser
- Decision path: B moves `getNoBrowser() || !shouldAttemptBrowserLaunch()` into Config.isBrowserLaunchSuppressed(); getOauthClient tests it in its own if and runs the user-code loop inline; callers in main/useAuthCommand add their own authType === LOGIN_WITH_GOOGLE checks.
- Why: The cached-credential check decides whether login is needed at all; the repair's trigger uses config/env (NO_BROWSER, environment detection), not a parse/lookup outcome.
- Evidence: `if (await loadCachedCredentials(client)) {`
- Rule: R6
- Your answer: 

## 53. google-gemini/gemini-cli#B6178: suggest **yes** (lean; DeepSeek p=0.55)

- B: https://github.com/google-gemini/gemini-cli/pull/6178
- Repair action: when a path (after fully resolving symlinks, including non-existent targets) is not within any workspace root, the program rejects it by returning false
- Decision path: isPathWithinWorkspace calls fullyResolvedPath (B's new ENOENT/symlink rule; other resolution failures throw and are caught as false), then loops over this.directories calling the predicate isPathWithinRoot.
- Why: Whether realpath resolution succeeds (or fails with a usable ENOENT path) decides rejection: other resolution failures are rethrown and turned into return false.
- Evidence: `if (isNodeError(e) && e.code === 'ENOENT' && e.path && !this.isFileSymlink(e.path)) { return e.path; } throw e;`
- Rule: prompt Parse or lookup outcome definition
- Your answer: 

## 54. openai/codex#B16041: suggest **yes** (lean; DeepSeek p=0.63)

- B: https://github.com/openai/codex/pull/16041
- Repair action: when an MCP server startup update reports Failed (or a startup round settles with failed/cancelled servers), the program surfaces warnings, now suppressing stale post-settle updates until a full new round is buffered
- Decision path: update_mcp_startup_status: if ignore-mode flag is set, buffers updates and returns unless expected servers all reported (contains_key lookups) with a Starting or lag flag; else warns on Failed via on_warning; finish_mcp_startup (warnings) is called only when complete_when_settled (caller arg) and all expected servers settled.
- Why: The round-promotion and settle checks use variable-key map lookups (contains_key(name)) and the presence of expected_servers.
- Evidence: `expected_servers
                    .iter()
                    .all(|name| self.mcp_startup_pending_next_round.contains_key(name));`
- Rule: R9
- Your answer: 

## 55. openai/codex#B19016: suggest **no** (lean; DeepSeek p=0.47)

- B: https://github.com/openai/codex/pull/19016
- Repair action: when the fs sandbox helper runs outside legacy Landlock and a helper executable's parent directory is not already readable, the program adds that directory as a read entry to the sandbox policy (B adds the codex-linux-sandbox alias parent).
- Decision path: run picks the root list (empty under use_legacy_landlock, else helper_read_roots) and always calls add_helper_runtime_permissions; that function skips each root for which file_system_policy.can_read_path_with_cwd returns true.
- Why: The parent()/from_absolute_path success checks only drop malformed paths (degenerate input); they do not select real situations.
- Evidence: `if let Some(parent) = path.parent()
            && let Ok(root) = AbsolutePathBuf::from_absolute_path(parent)`
- Rule: R6, K2
- Your answer: 

## 56. openai/codex#B44691: suggest **yes** (lean; DeepSeek p=0.5)

- B: https://github.com/openai/codex/pull/44691
- Repair action: when a warning is a startup config warning already recorded or a fallback model metadata warning whose slug was already shown, the program suppresses displaying it again
- Decision path: The predicate WarningDisplayState::should_display decides: B's new membership test in the in-memory startup_config_warnings set, and A's slug extraction from the message text (fallback_model_metadata_warning_slug) with insert into the seen-slug set; the display site acts on the bool.
- Why: The decision depends on whether the slug extraction returns None and on set lookups with a variable key (contains / insert result), which R9 treats as lookup outcomes.
- Evidence: `!self.startup_config_warnings.contains(message) && fallback_model_metadata_warning_slug(message).is_none_or(`
- Rule: R9
- Your answer: 

## 57. openai/codex#B45811: suggest **yes** (lean; DeepSeek p=0.6)

- B: https://github.com/openai/codex/pull/45811
- Repair action: when keyboard enhancement is disabled by the env override or by WSL with a VS Code (new in B: or inconclusive) terminal detection, the program skips enabling keyboard enhancement
- Decision path: enable_keyboard_enhancement returns early on keyboard_enhancement_disabled(), which reads the env var, running_in_wsl and detect_vscode_terminal; keyboard_enhancement_disabled_for checks parse_bool_env and `is_wsl && matches!(VsCode | Unknown)`; read_windows_vscode_detection_with_timeout maps spawn failure, timeout and non-1 exit codes to Unknown.
- Why: Whether the env override parses as a boolean and whether the probe returned any output decide the path (override applies, or Unknown).
- Evidence: `if let Some(disabled) = parse_bool_env(disable_env) {
        return disabled;`
- Rule: prompt basis (parse succeeded/failed)
- Your answer: 

## 58. openai/codex#B8917: suggest **yes** (lean; DeepSeek p=0.53)

- B: https://github.com/openai/codex/pull/8917
- Repair action: when MCP resource tool arguments are empty or parse to JSON null, the program treats them as absent (Ok(None))
- Decision path: Inline in parse_arguments: whitespace-empty check, then serde parse (failure returns an error), then B's value.is_null() check.
- Why: B's new trigger is that the parse returned a null value, which matches 'parse returned an empty or missing value'; the alternative reading is Object structure (runtime value type).
- Evidence: `let value: Value = serde_json::from_str(raw_args)...?; if value.is_null() { Ok(None) }`
- Rule: prompt basis definition
- Your answer: 

## 59. openai/codex#B9473: suggest **no** (lean; DeepSeek p=0.63)

- B: https://github.com/openai/codex/pull/9473
- Repair action: when a pasted Windows drive path is seen on Linux under WSL, the program converts it to the /mnt/<drive> path
- Decision path: normalize_windows_path (now also called after unquoting and after shlex single-token split) checks the drive/UNC lexical form, cfg linux and is_probably_wsl, then calls convert_windows_path_to_wsl, which has its own drive-letter guards.
- Why: The conversion is decided by the lexical path form and WSL platform detection; the file:// URL parse is a separate branch for another input kind, and the converter's Option result is the action's own output.
- Evidence: `if is_probably_wsl() && let Some(converted) = convert_windows_path_to_wsl(input)`
- Rule: R6, Step 1 exclusions
- Your answer: 

## 60. aaif-goose/goose#B6191: suggest **no** (sure; DeepSeek p=0.37)

- B: https://github.com/aaif-goose/goose/pull/6191
- Repair action: when a Gemini response text part carries a thought signature, the program treats it as thinking only if the response also has function calls, otherwise as regular text (streaming now skips signed text)
- Decision path: process_response_part_impl tests `part.get(THOUGHT_SIGNATURE_KEY)` and matches (signature, signed_text_handling); the mode is chosen upstream: process_response_part passes SkipSignedText, process_response_part_non_streaming picks SignedTextAsThinking vs SignedTextAsRegularText from has_function_calls (computed in response_to_message by scanning parts for functionCall).
- Why: The checks read fixed fields of the response part (thoughtSignature, text, functionCall), which count as object structure, not a variable-key lookup or a parse outcome.
- Evidence: `let signature = part.get(THOUGHT_SIGNATURE_KEY).and_then(|v| v.as_str());`
- Rule: R9, R14
- Your answer: 

## 61. aaif-goose/goose#B6464: suggest **yes** (sure; DeepSeek p=0.58)

- B: https://github.com/aaif-goose/goose/pull/6464
- Repair action: when a CLI session is resumed, the program reloads the extension configs saved in the session (falling back to enabled extensions) so recipe extensions return (B unifies this with new-session resolution and CLI-flag extensions in one load path)
- Decision path: build_session: `if session_config.resume` -> get_session(...).ok().and_then(EnabledExtensionsState::from_extension_data) -> saved extensions, else `unwrap_or_else(get_enabled_extensions)`; new sessions use resolve_extensions_for_new_session(recipe extensions); load_extensions is then called unconditionally.
- Why: Restoring depends on whether the session and its saved extension state are found; a missing result falls back to enabled extensions.
- Evidence: `.and_then(|s| EnabledExtensionsState::from_extension_data(&s.extension_data))
            ...
            .unwrap_or_else(get_enabled_extensions)`
- Rule: R9, basis boundary
- Your answer: 

## 62. anomalyco/opencode#B26268: suggest **no** (sure; DeepSeek p=0.55)

- B: https://github.com/anomalyco/opencode/pull/26268
- Repair action: when the model is a GPT-5 codex model, the program exposes a restricted set of reasoning-effort variants (no 'none' for older codex; xhigh/none by version)
- Decision path: variants() switches on model.api.npm and (openrouter) `id.includes("gpt")` before calling openaiCompatibleReasoningEfforts / openaiReasoningEfforts; those call the gpt5CodexReasoningEfforts helper (GPT5_FAMILY_RE and 'codex' test, version regex) and return its list `if (codexEfforts)`.
- Why: The checks are regex and substring tests on the model id (model identity); `version === undefined` comes from a regex on the name, not from a parse or lookup of external data.
- Evidence: `if (!GPT5_FAMILY_RE.test(apiId) || !apiId.includes("codex")) return undefined`
- Rule: prompt boundary: name pattern tests are Model, provider
- Your answer: 

## 63. anomalyco/opencode#B43675: suggest **yes** (sure; DeepSeek p=0.47)

- B: https://github.com/anomalyco/opencode/pull/43675
- Repair action: when a permission.asked event belongs to the run's session (B: or one of its subagent sessions), the program replies to it (approve once in auto mode, otherwise reject)
- Decision path: Inline in loop(): `event.type === "permission.asked"`, `if (!sessions.has(permission.sessionID)) continue` (sessions set grows on session.created with a tracked parentID), then `if (auto)` choosing the reply.
- Why: The decision is a variable-key membership lookup in the in-memory sessions set; a miss skips the reply.
- Evidence: `if (!sessions.has(permission.sessionID)) continue`
- Rule: R9, prompt boundary (lookup whose missing result skips)
- Your answer: 

## 64. anomalyco/opencode#B67748: suggest **yes** (sure; DeepSeek p=0.53)

- B: https://github.com/anomalyco/opencode/pull/67748
- Repair action: when a title regeneration is already in flight for a session, the program does not start a second one (repeat triggers join it, and menus disable the action)
- Decision path: The shared regenerator's reducer transitionSessionTitleRegenerate skips with `if (state.regenerating[key] !== undefined) return { state, effects: NO_EFFECTS }` on regenerate.requested; menus and commands disable the trigger via the regenerating() predicate; the controller routes a bare (empty) title to regenerate (gh pr diff, K1).
- Why: The skip depends on a variable-key lookup in the in-flight map returning a value.
- Evidence: `state.regenerating[key] !== undefined`
- Rule: R9
- Your answer: 
