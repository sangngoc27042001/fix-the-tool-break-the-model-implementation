# Upstream parameter-passing code (101 items)

Question: does **Upstream parameter-passing code** apply to the trigger condition of this event?

## 1. Kilo-Org/kilocode#B10278: suggest **yes** (lean; DeepSeek p=0.38)

- B: https://github.com/Kilo-Org/kilocode/pull/10278
- Repair action: when a send or command arrives with a local agent-manager context or (new in B) an explicit context directory, the program creates/continues the session in the directory chosen by resolveNewSessionDirectory instead of the default selected worktree
- Decision path: resolveSession passes its arguments and session state to resolveNewSessionDirectory, whose body (read via gh api at B's merge commit) tests sessionID, then B's new `if (input.contextDirectory) return input.contextDirectory`, then forceWorkspaceRoot for agentManagerContext === 'local' or a sessionDirectories lookup on current/context session IDs; resolveSession creates the session with the returned dir. Message handlers pass msg.contextDirectory through without their own if.
- Why: The deciding contextDirectory (and agentManagerContext) values are set by the webview message and passed through resolveSession into the helper, which tests them.
- Evidence: `contextDirectory,
      sessionDirectories: this.sessionDirectories,`
- Rule: R7
- Your answer: 

## 2. Kilo-Org/kilocode#B12846: suggest **yes** (lean; DeepSeek p=0.55)

- B: https://github.com/Kilo-Org/kilocode/pull/12846
- Repair action: when an untrusted Markdown source file is read, the program confines the read to a matching allowed scope (project scope or, new in B, a globally allowlisted external directory) and rejects it if no scope matches.
- Decision path: KilocodeMarkdown.read returns early when options.trusted, otherwise picks the scope from options.sourceScope (a list now computed upstream in config.ts via ExternalMarkdown.scopes from global permission.markdown_source rules) by path containment and throws if none matches.
- Why: The trusted flag and the allowed scope list are computed upstream and passed in options; read only applies them.
- Evidence: `ConfigAgent.load(dir, warnings, dirTrusted, dirFileScope, sourceScopes(["agent", "agents"])),`
- Rule: R7
- Your answer: 

## 3. Kilo-Org/kilocode#B13229: suggest **yes** (lean; DeepSeek p=0.67)

- B: https://github.com/Kilo-Org/kilocode/pull/13229
- Repair action: when a webview reports a focus change (now also Agent Manager prompt/terminal focus), the program updates the VS Code context keys so focus-aware shortcuts dispatch only in the focused area.
- Decision path: handleWebviewFocusMessage tests message.type, message.focused and message.target together with the presence of the provider options focusContext/focusTargetContext; setFocusTarget returns early when focusTargetContext is absent.
- Why: The context-key options set by the code that creates the provider decide whether this provider updates contexts at all.
- Evidence: `if (message.type === "webviewFocusChanged" && this.opts.focusContext) {`
- Rule: R7, R16
- Your answer: 

## 4. Kilo-Org/kilocode#B13340: suggest **yes** (lean; DeepSeek p=0.27)

- B: https://github.com/Kilo-Org/kilocode/pull/13340
- Repair action: when the last finished assistant turn has a usable provider report, the program uses the provider-reported context size (instead of the char estimate) as the baseline for the output-token cap and, after B, for the preflight compaction check
- Decision path: prompt.ts passes `reportedContextTokens: KiloSessionOverflow.baseline({assistant, finished})` with no if of its own; baseline() returns undefined for a missing/summary/trailing-unfinished/zero-usage turn; llm.ts forwards the value to capOutputTokens and shouldCompact, where `typeof input.reported === "number" && input.reported > 0` selects the reported baseline.
- Why: The decision value (reported count or undefined) is computed in prompt.ts via baseline() and passed down as reportedContextTokens/reported to the code that applies it.
- Evidence: `reported: input.reportedContextTokens,`
- Rule: R7
- Your answer: 

## 5. Kilo-Org/kilocode#B7690: suggest **yes** (lean; DeepSeek p=0.23)

- B: https://github.com/Kilo-Org/kilocode/pull/7690
- Repair action: when a configLoaded or configUpdated message arrives while the user has unsaved draft changes, the program re-applies the draft on top of the server config (stripping nulls) so pending settings do not snap back
- Decision path: The message handler in ConfigProvider selects configLoaded/configUpdated and skips while saving; it passes isDirty() into resolveConfig, whose own `if (dirty)` decides whether the draft is merged.
- Why: resolveConfig performs the merge but only tests a dirty boolean that the caller computes from its own signal and passes in.
- Evidence: `setConfig(resolveConfig(message.config, draft(), isDirty())) ... if (dirty) return stripNulls(deepMerge(server, draft))`
- Rule: R7
- Your answer: 

## 6. Kilo-Org/kilocode#B9746: suggest **no** (lean; DeepSeek p=0.3)

- B: https://github.com/Kilo-Org/kilocode/pull/9746
- Repair action: when an 'always' approval is given (reply or saveAlwaysRules), the program auto-resolves other pending permission requests whose patterns are all allowed by the approved ruleset and not vetoed, now across sibling sessions
- Decision path: reply returns early for 'once'/'reject' and config-protected requests, then calls drainCovered unconditionally; drainCovered (src/kilocode/permission/drain.ts, read via gh api) skips `exclude` and ConfigProtection.isRequest entries, evaluates each pattern against entry.ruleset/approved and hardRuleset, and resolves only when all are allow.
- Why: Callers pass the pending map and approved ruleset as data; no flag computed elsewhere switches the drain on or off (the new `saved` flag only guards re-pushing rules).
- Evidence: `yield* drainCovered(pending as unknown as Map<string, PendingEntry>, approved, DeniedError)`
- Rule: R7
- Your answer: 

## 7. OpenHands/OpenHands#B16863: suggest **no** (lean; DeepSeek p=0.27)

- B: https://github.com/OpenHands/OpenHands/pull/16863
- Repair action: when the profile is linked to a provider connection, or (added by B) the backend is cloud with an OpenHands provider model and no subscription auth, the program hides the inline API key/base URL inputs (and drops api_key/base_url from the saved payload)
- Decision path: Inline in buildHeader: `isLinkedToConnection || hideInlineCredentials`, where hideInlineCredentials = isCloud && isOpenHandsProviderModel(modelValue) && !isSubscriptionAuth; buildPayload has its own inline isCloud && isOpenHandsProviderModel(...) before deleting api_key/base_url.
- Why: All checks are written inline in buildHeader/buildPayload where the inputs are hidden or keys deleted; isCloud is read from the backend context in the same component, not a flag passed into separate action code.
- Evidence: `const hideInlineCredentials = isCloud && showOpenHandsApiKeyHelp && !isSubscriptionAuth;`
- Rule: R7, prompt upstream rule
- Your answer: 

## 8. OpenHands/OpenHands#B18394: suggest **yes** (lean; DeepSeek p=0.6)

- B: https://github.com/OpenHands/OpenHands/pull/18394
- Repair action: when a delete confirmation dialog opens, the program moves keyboard focus to the Cancel button (and restores focus to the opener on close)
- Decision path: The useEffect in DeleteConfirmationModal tests its isOpen prop (`if (!isOpen) return`); B's new draft caller passes isOpen={deleteDraftTarget !== null}, computed from its pending-delete state.
- Why: The modal's effect performs the focus move and only tests the isOpen prop, a boolean the caller computes from deleteDraftTarget and passes in.
- Evidence: `isOpen={deleteDraftTarget !== null} ... if (!isOpen) return undefined;`
- Rule: R7
- Your answer: 

## 9. OpenHands/OpenHands#B18686: suggest **yes** (lean; DeepSeek p=0.35)

- B: https://github.com/OpenHands/OpenHands/pull/18686
- Repair action: when a skill is deny-listed, or is a public (catalog) skill not in the enabled allow-list, the program filters it out so it is not loaded; non-public skills bypass the allow-list
- Decision path: The predicate returned by buildSkillEnablementFilter checks disabled.has(name), then !isPublic(name) || enabled.has(name); B made isPublic an argument that callers build with publicSkillTest(catalog), which falls back to the bundled catalog when no server listing exists.
- Why: B turned the public-skill test into an argument: callers compute it (publicSkillTest from the server catalog) and pass it to the filter, which applies it without deciding membership itself.
- Evidence: `isPublic: (name: string) => boolean = isCatalogSkill, ... return !isPublic(skillName) || enabled.has(skillName);`
- Rule: R7, taxonomy def 5
- Your answer: 

## 10. OpenHands/OpenHands#B19101: suggest **yes** (lean; DeepSeek p=0.47)

- B: https://github.com/OpenHands/OpenHands/pull/19101
- Repair action: when the backend reports a self-hosted (Enterprise) deployment, the program hides catalog templates that overlap built-in integrations (B folded this into getAutomationAvailability, which also hides entries needing built-in integrations elsewhere and ranks unsupported ones last)
- Decision path: getAutomationAvailability tests `deploymentMode === "self_hosted"` and builds the hidden set; the launcher passes `hidden` down as hiddenAutomationIds; getRecommendedRailGroups (and the section) filter entries with `!hiddenAutomationIds?.has(entry.id)`.
- Why: The hidden set is computed upstream (getAutomationAvailability in the launcher) and passed as an argument to the code that filters the templates.
- Evidence: `hidden: hiddenAutomationIds,`
- Rule: R7
- Your answer: 

## 11. OpenHands/OpenHands#B19186: suggest **yes** (lean; DeepSeek p=0.35)

- B: https://github.com/OpenHands/OpenHands/pull/19186
- Repair action: when a cloud conversation's sandbox is PAUSED (after B, also when a new message is being sent or retried), the program resumes the sandbox via resumeCloudSandbox, retrying transient failures
- Decision path: The hook computes resumeKey inline only for backendKind === "cloud", not backendChanged, isFetched and sandbox_status === "PAUSED"; the effect skips when consumeCloudAutoResumeSuppression(conversationId) is true or the previous attempt is pending/has no new sending message; the mutation guards on activeResumeKeyRef and retries via retryTransientRequest(failureCount, error).
- Why: The hook receives backendKind and backendChanged from its caller and tests them to decide whether the resume can run.
- Evidence: `!backendChanged &&
    isFetched &&
    backendKind === "cloud" &&`
- Rule: R7
- Your answer: 

## 12. OpenHands/OpenHands#B19300: suggest **no** (lean; DeepSeek p=0.53)

- B: https://github.com/OpenHands/OpenHands/pull/19300
- Repair action: when an Enterprise instance clearly uses something else for an integration a template needs (another git provider, or Jira DC instead of Jira Cloud) and the user has not connected it, the program marks the template unlikely so it is ranked last instead of hidden
- Decision path: getAutomationAvailability checks knownSelfHosted (deploymentMode === "self_hosted") and `missing.length > 0` before unlikely.set; the predicate helper getMissingIntegrations computes missing from builtIns, reportsGitProvider/reportsJira, the template's required/integration ids and the user's connected set.
- Why: The launcher passes data (built-in and connected integration sets), not a flag that switches the repair; the decision is made in getAutomationAvailability/getMissingIntegrations.
- Evidence: `getAutomationAvailability({ deploymentMode, builtInIntegrations, connectedIntegrations, })`
- Rule: R7, prompt upstream rule
- Your answer: 

## 13. QwenLM/qwen-code#B10032: suggest **no** (lean; DeepSeek p=0.23)

- B: https://github.com/QwenLM/qwen-code/pull/10032
- Repair action: When a branch title is picked, the program skips numeric suffixes whose titles are already taken (at G+ also by archived sessions) so no two sessions share a display name.
- Decision path: findSessionTitlesByPrefix (now scanning active and archived via findSessionTitlesByPrefixInState) returns the taken titles that computeUniqueBranchTitle (not shown) checks; B's new retitleIfCollidesWithActive calls computeUniqueBranchTitle only when the unarchived title is held by an active session.
- Why: No flag or limit chosen elsewhere switches the repair; the title list is fetched by the picker itself, ordinary data rather than a decision flag.
- Evidence: `async findSessionTitlesByPrefix(prefix: string): Promise<string[]>`
- Rule: prompt Upstream rule; R7
- Your answer: 

## 14. QwenLM/qwen-code#B10301: suggest **yes** (lean; DeepSeek p=0.67)

- B: https://github.com/QwenLM/qwen-code/pull/10301
- Repair action: when the resolved critical posting floor is in effect and drafted inline comments fall past it, the program moves them out of the posting set into the deferral list (B extends this to axes-classified Criticals and to the ledger's deferral split)
- Decision path: floorEnforcedReroute (body not shown) decides which drafts move; composeReview only tests `reroute.indices.length > 0` before dropping them, and B computes floorInEffect via criticalFloorInEffect once and passes it to buildPostedLedger and composeReviewBody.
- Why: B computes the floor-in-effect decision once and passes it as an argument to buildPostedLedger (the deferral split) and the body composer, which apply it without re-deciding.
- Evidence: `const floorInEffect = criticalFloorInEffect(...); const postedLedger = buildPostedLedger(effective, ..., carriedWorkList, floorInEffect);`
- Rule: R7, taxonomy def 5
- Your answer: 

## 15. QwenLM/qwen-code#B1060: suggest **yes** (lean; DeepSeek p=0.6)

- B: https://github.com/QwenLM/qwen-code/pull/1060
- Repair action: when the bundled ripgrep binary is not available (or the built-in is disabled), the program falls back to the system rg command
- Decision path: performRipgrepSearch passes config.getUseBuiltinRipgrep() to getRipgrepCommand, which tests `if (useBuiltin)` and `if (rgPath && (await fileExists(rgPath)))` (getBuiltinRipgrep returns null on unsupported platform/arch) and otherwise calls getSystemRipgrep(); the caller then throws if the result is null.
- Why: The caller reads the setting and passes it as the useBuiltin flag that getRipgrepCommand tests.
- Evidence: `const rgCommand = await getRipgrepCommand(
        this.config.getUseBuiltinRipgrep(),`
- Rule: R7
- Your answer: 

## 16. QwenLM/qwen-code#B10941: suggest **yes** (lean; DeepSeek p=0.72)

- B: https://github.com/QwenLM/qwen-code/pull/10941
- Repair action: when the daemon's live state reports an active prompt for the session, the program keeps the turn running (indicator and promptStatus) through silent gaps instead of settling it to idle
- Decision path: useSessionActivePromptState computes hasActivePrompt and authoritative from the store's live-session snapshot and revision; useDaemonActivePromptBridge publishes `authoritative ? hasActivePrompt : undefined` via setDaemonActivePrompt, and the provider's settle logic (not shown) tests that value.
- Why: The hooks compute the daemon active-prompt flag and pass it into the provider through setDaemonActivePrompt; the provider's settle code applies it without making the decision (A also passed it as a hasActivePrompt prop).
- Evidence: `const daemonActivePrompt = authoritative ? hasActivePrompt : undefined; ... setDaemonActivePrompt(daemonActivePrompt, { workspaceCwd, sessionId });`
- Rule: R7, taxonomy def 5
- Your answer: 

## 17. QwenLM/qwen-code#B12184: suggest **yes** (lean; DeepSeek p=0.37)

- B: https://github.com/QwenLM/qwen-code/pull/12184
- Repair action: when a stable Desktop release is already published (GitHub release stable, GitHub feed and OSS feed both at the version) and no bypass input applies, the program sets already_published=true so the build, publish and sync-oss jobs are skipped
- Decision path: All checks sit in the 'published' workflow step (event/input bypass guard, gh release view, feed downloads and version comparisons) before it writes already_published=true; downstream job guards (not shown) read that output to skip.
- Why: The skip itself happens in the build, publish and sync jobs, which only test the already_published output the probe step computed (A's PR text says the output is wired into those guards).
- Evidence: `skipping build, publish and sync-oss ... echo 'already_published=true' >> "$GITHUB_OUTPUT"`
- Rule: R7, taxonomy def 5, R1/K1 for the PR text
- Your answer: 

## 18. QwenLM/qwen-code#B12531: suggest **yes** (lean; DeepSeek p=0.63)

- B: https://github.com/QwenLM/qwen-code/pull/12531
- Repair action: when a saved permission or disabled-tool rule names an MCP tool by its pre-normalization (raw or legacy) spelling, the program still matches it to the normalized registered tool (B narrowed this: legacy aliases only with a preserved server boundary, grants guarded against colliding servers, and a restrictive-only fallback for deny/ask lists)
- Decision path: matchesRule's MCP branch picks `restrictive && canonicalCtxToolName.startsWith('mcp__') ? matchesToolPattern(...) : matchesMcpName(...)` and returns false on no match; matchesMcpName/matchesMcpPattern compare the rule against registered, raw and published legacy spellings (resolveLegacyMcpSpelling requires the alias in toolAliases); matchesRestrictiveMcpName is the deny-only fallback; permissionAliases filters aliases with legacyReductionVouchesForServer; hasAmbiguousMcpGrant guards grants (its caller is not shown).
- Why: Callers pass the restrictive flag (and the tool's aliases and producer identity) that matchesRule tests to switch the legacy-spelling fallback on or off.
- Evidence: `mcpIdentity?: McpToolIdentity,
  restrictive = false,`
- Rule: R7
- Your answer: 

## 19. QwenLM/qwen-code#B13324: suggest **no** (lean; DeepSeek p=0.55)

- B: https://github.com/QwenLM/qwen-code/pull/13324
- Repair action: when a completed tool call belongs to a Goal turn, the program records its result with Goal provenance; B also records nested Code Mode results (with a fallback recorder and the code_mode_tool_result subtype) so original Goal evidence is kept
- Decision path: In recordToolResults: the recorder is this.chatRecordingService or, for nested Code Mode calls with goalContext, the config recorder (`if (!recorder) continue`); goalToolResultProvenance returns options only when request.goalContext is set; the options are spread into recorder.recordToolResult.
- Why: The decision to stamp is made in recordToolResults and the provenance helper, which choose whether to pass options; recordToolResult just writes the options it gets and tests no switch, which is the caller-invoking pattern.
- Evidence: `recorder.recordToolResult(call.response.responseParts, result, ...(options ? ([options] as const) : ([] as const)),`
- Rule: R7, prompt upstream rule
- Your answer: 

## 20. QwenLM/qwen-code#B13788: suggest **yes** (lean; DeepSeek p=0.57)

- B: https://github.com/QwenLM/qwen-code/pull/13788
- Repair action: when a compression side-query's estimated prompt plus requested output would exceed the effective window, the program clamps the requested output budget to the remaining window (now capped at the server-reported ceiling on the main route)
- Decision path: compress() computes reactiveContextCeiling from opts.observedServerCeiling, opts.observedServerCeilingKind, sideQueryOnMainRoute and opts.requestRouteKey, sets budgetWindow (or the compaction model window found in the registry), and passes it to computeCompactionOutputBudget; the ceiling values are threaded in from the reactive overflow handler.
- Why: The deciding ceiling, its kind and the route key are computed by the reactive overflow handler and passed through TryCompressOptions/CompressOptions into the code that applies the clamp.
- Evidence: `observedServerCeiling?: number;`
- Rule: R7; taxonomy def 5
- Your answer: 

## 21. QwenLM/qwen-code#B14265: suggest **no** (lean; DeepSeek p=0.3)

- B: https://github.com/QwenLM/qwen-code/pull/14265
- Repair action: when a tool call is glob in a Session whose profile declares glob (the /2 search profiles and, after B, the read profile), the program treats the call as pre-approved and does not ask the operator
- Decision path: In approve(): `refusals[index] || skill-catalog || hookPermission allow || !hostedApprovalAsks(approval.settings, request.call.name, globProfile)` then continue; globProfile = isHostedWorkspaceGlobProfile(this.profile), where this.profile is set from the constructor extras.
- Why: approve() computes globProfile itself from its own field and passes it to the predicate helper hostedApprovalAsks; the code that skips asking is not handed a decision made elsewhere.
- Evidence: `const globProfile = this.globProfile; ... !hostedApprovalAsks(approval.settings, request.call.name, globProfile)`
- Rule: R7, prompt upstream rule
- Your answer: 

## 22. QwenLM/qwen-code#B14292: suggest **yes** (lean; DeepSeek p=0.5)

- B: https://github.com/QwenLM/qwen-code/pull/14292
- Repair action: when a built-in tool writes a workspace file, the program builds a workspace artifact candidate for it; B replaces A's extension whitelist (skip) with an updateOnly candidate for non-artifact-like files or record_as_artifact=false
- Decision path: resolveRecordedWorkspaceFile returns null when recording is disabled, the path cannot be made workspace-canonical, or it has a skipped directory; buildWorkspaceArtifactCandidate returns null on that or on safety checks, then sets updateOnly when the ARTIFACT_KIND_BY_EXTENSION lookup misses or options.recordAsArtifact === false (passed from write_file).
- Why: write_file passes the record_as_artifact flag in as an option, and the builder tests it to switch the candidate to updateOnly.
- Evidence: `...(kind === undefined || options.recordAsArtifact === false ? { updateOnly: true } : {}),`
- Rule: R7
- Your answer: 

## 23. QwenLM/qwen-code#B14702: suggest **no** (lean; DeepSeek p=0.27)

- B: https://github.com/QwenLM/qwen-code/pull/14702
- Repair action: when recovering conversation history, the program slices history from the recovery boundary (now also bounded by an optional count) so completed tool-call turns are excluded and only later unanswered input is retried
- Decision path: getHistoryForRecovery takes the boundary from recoveryHistoryBoundary (helper, body not shown) and, inline, picks the start as Math.max(boundary, anchor - count) when the caller passes count.
- Why: count is an ordinary size argument, not a flag set elsewhere to switch the repair on or off.
- Evidence: `getHistoryForRecovery(count?: number): Content[] {`
- Rule: R7, prompt upstream rule
- Your answer: 

## 24. QwenLM/qwen-code#B15318: suggest **yes** (lean; DeepSeek p=0.6)

- B: https://github.com/QwenLM/qwen-code/pull/15318
- Repair action: when the effective compaction selector resolves to the main model's route (B: by route equivalence, not raw string equality) and the other gates hold, the program sends the compression through the shared cache-sharing request instead of the cold summarizer path
- Decision path: Inline in compress: canShareCache = sideQueryOnMainRoute (from the local onMainRoute helper B extracted) && providerSupportsCacheSharing && hasProviderTokenCount && sharedRequestFits (against reactiveContextCeiling from opts.observedServerCeiling) && !opts.requestPayloadTooLarge.
- Why: The reactive caller passes decision inputs in opts (requestPayloadTooLarge, observedServerCeiling/Kind, requestRouteKey) that the compression code tests to exclude or size the shared path.
- Evidence: `sharedRequestFits && ... !opts.requestPayloadTooLarge;`
- Rule: R7, R8
- Your answer: 

## 25. QwenLM/qwen-code#B15687: suggest **yes** (lean; DeepSeek p=0.47)

- B: https://github.com/QwenLM/qwen-code/pull/15687
- Repair action: when a context file's canonical identity was already loaded, the program does not load it again: A dedupes discovered files; B also skips @imports that resolve to a file already loaded at top level
- Decision path: dedupeByCanonicalIdentity checks seenIdentities and drops duplicates itself; B makes it also build topLevelFiles, passed via readMemoryFiles and importState into processImports, which skips with `if (await isTopLevelFile(fullPath, importState.topLevelFiles)) continue;`.
- Why: The topLevelFiles set is computed in dedupeByCanonicalIdentity and passed down through readMemoryFiles and importState; processImports only applies it to skip imports.
- Evidence: `processedFiles: new Set([path.resolve(filePath)]), topLevelFiles, ... if (await isTopLevelFile(fullPath, importState.topLevelFiles)) continue;`
- Rule: taxonomy def 5 ('a list ... computed elsewhere'), R7
- Your answer: 

## 26. QwenLM/qwen-code#B16060: suggest **yes** (lean; DeepSeek p=0.75)

- B: https://github.com/QwenLM/qwen-code/pull/16060
- Repair action: when the Linux installer smoke test runs for a required installer kind (AppImage/deb by default, rpm when requested), the program extracts that installer and verifies its bundled runtime (and the rpm dependency/glibc contract)
- Decision path: The workflow step adds `--require rpm --expect-glibc` when `matrix.rpm == 'true'`; parseInstallerArgs builds the required list (default appImage,deb); findLinuxInstallers resolves exactly one file per required kind; main calls smokeInstaller only `if (installer)`, and smokeInstaller branches on type (rpm adds verifyRpmDependencies).
- Why: Which installer kinds are smoke-tested is chosen upstream by the workflow matrix and passed down as --require and the required list that the smoke code applies.
- Evidence: `if [ '${{ matrix.rpm }}' = 'true' ]; then
            args+=(--require rpm --expect-glibc '${{ matrix.glibc_floor }}')`
- Rule: R7; taxonomy definition 5
- Your answer: 

## 27. QwenLM/qwen-code#B16532: suggest **yes** (lean; DeepSeek p=0.27)

- B: https://github.com/QwenLM/qwen-code/pull/16532
- Repair action: when a session still has event subscribers, the program keeps it out of automatic close (retains it) instead of reclaiming it
- Decision path: The subscriber rule lives in the predicate helper entryIsAutoCloseCandidate, which now exempts channel-sourced entries when the caller passes allowChannelSubscribers; the reaper only tests the helper's result (`if (!entryIsAutoCloseCandidate(...)) continue`) and passes allowChannelSubscribers: true.
- Why: The reaper passes the decision flag allowChannelSubscribers that the helper tests to switch the subscriber guard off for channel entries.
- Evidence: `opts?.allowChannelSubscribers === true && entry.sourceType === 'channel'`
- Rule: R7
- Your answer: 

## 28. QwenLM/qwen-code#B17513: suggest **yes** (lean; DeepSeek p=0.53)

- B: https://github.com/QwenLM/qwen-code/pull/17513
- Repair action: when cache retention is configured to '1h', the program stamps ttl:'1h' on cache_control anchors to request the extended cache tier instead of omitting ttl (B extends this from Anthropic anchors to qwen4 DashScope cache breakpoints)
- Decision path: Converter code is not in the input; per gh pr diff (K1), B adds DashScope resolveCacheControl(model), which returns the ttl:'1h' marker when the wire model starts with 'qwen4' and this.contentGeneratorConfig.cacheRetention === '1h'; addCacheControlToContentArray passes that marker unchanged to addCacheControlToContent.
- Why: The chosen marker is computed once and passed as an argument into addCacheControlToContent, which applies it without deciding (A threads cacheRetention through per-call options as well).
- Evidence: `stableBlock.excludeTail : 0, cacheMarker, ),`
- Rule: taxonomy def 5, K1 (gh pr diff)
- Your answer: 

## 29. QwenLM/qwen-code#B17698: suggest **yes** (lean; DeepSeek p=0.37)

- B: https://github.com/QwenLM/qwen-code/pull/17698
- Repair action: when the selected ripgrep fails the health check, the program resolves the alternative ripgrep (after B in both directions: system to bundled or bundled to system), verifies it and caches it for the session
- Decision path: resolveHealthyRipgrep catches the throw from ensureRipgrepHealthy (exit code and probe output), rethrows `if (!useBuiltin)`, picks the fallback by selection.mode, rethrows if no fallback resolves or it is unhealthy too.
- Why: The fallback code tests the useBuiltin flag supplied by its caller (the useBuiltinRipgrep setting) to switch the fallback off.
- Evidence: `if (!useBuiltin) {
      throw error;
    }`
- Rule: R7
- Your answer: 

## 30. QwenLM/qwen-code#B18282: suggest **yes** (lean; DeepSeek p=0.75)

- B: https://github.com/QwenLM/qwen-code/pull/18282
- Repair action: when the bot PAT secrets are absent, the workflow falls back to github.token and the github-actions[bot] login instead of resolving the bot identity with gh api user
- Decision path: Each affected step computes HAS_BOT_PAT in its env from the secrets, and its shell tests `if [ "$HAS_BOT_PAT" = 'true' ]`; the GH_TOKEN expression falls back with `|| github.token`; the publish step exports BOT_LOGIN for triage-publish.mjs.
- Why: The workflow expression computes HAS_BOT_PAT and hands it to the shell as an env variable, which only tests it, and the publish step exports BOT_LOGIN to the publisher script.
- Evidence: `HAS_BOT_PAT: "${{ (secrets.QWEN_CODE_BOT_TOKEN || secrets.CI_BOT_PAT) != '' }}" ... if [ "$HAS_BOT_PAT" = 'true' ]; then`
- Rule: R7, taxonomy def 5
- Your answer: 

## 31. QwenLM/qwen-code#B18440: suggest **yes** (lean; DeepSeek p=0.5)

- B: https://github.com/QwenLM/qwen-code/pull/18440
- Repair action: when the latest turn is absent or was cancelled before Harness admission, the program asks the Harness for recovery evidence with a null prompt target, so the Harness checks its last accepted input (B reuses this for unattached replicas)
- Decision path: recoveryPrompt(turn) returns null when turn == null or cancelledBeforeAdmission(turn) (status CANCELLED, no submission, no event epoch); evidence() and B's unattachedEvidence() pass that target to harness.inspectRecovery / inspectUnattachedRecovery; unattachedEvidence runs only when `evidence == null && publicView && no cached attachment`.
- Why: The target is chosen in recoveryPrompt and passed as an argument to the Harness connector, which acts on a null target (session-level check) without deciding it.
- Evidence: `String target = recoveryPrompt(turn); ... harness.inspectUnattachedRecovery(session, target);`
- Rule: R7, taxonomy def 5
- Your answer: 

## 32. QwenLM/qwen-code#B18616: suggest **yes** (lean; DeepSeek p=0.8)

- B: https://github.com/QwenLM/qwen-code/pull/18616
- Repair action: when a tool payload is canonical JSON (now also when it carries an explicit language, e.g. exec source) and fits the Markdown budget, the program renders it as a highlighted fenced code block instead of plain text
- Decision path: ToolPayloadBlock tests `(payload.json || payload.language !== undefined) && shown.length <= MAX_MARKDOWN_READ_CHARS`; GenericToolDetails builds the payload with language 'javascript' when getExecSource(tool) returns source (toolName === 'exec' and non-empty source).
- Why: The language/json fields are computed by the caller and tested by ToolPayloadBlock.
- Evidence: `? { text: execSource, json: false, language: 'javascript' }`
- Rule: R7
- Your answer: 

## 33. QwenLM/qwen-code#B18726: suggest **no** (lean; DeepSeek p=0.3)

- B: https://github.com/QwenLM/qwen-code/pull/18726
- Repair action: when a job runs on the self-hosted ECS pool, the workflow runs the pool-safe steps (restore ownership, sweep stale .qwen/.qwen.root-orig/trusted-ci-classifier entries, set up Maven); B reuses them via anchors in the Hosted Java E2E lanes it routes to ECS
- Decision path: Each step is guarded by `if: runner.environment == 'self-hosted'`; inside the sweep, each stale entry is removed only if it exists (`[ ! -e ] && [ ! -L ]` → continue). The runner environment is set by the job's runs-on routing (repository, kill-switch variable, trusted trigger).
- Why: The steps test the runner environment directly in their own guard; no flag computed elsewhere is passed into the cleanup code.
- Evidence: `if: "${{ runner.environment == 'self-hosted' }}"`
- Rule: R7
- Your answer: 

## 34. QwenLM/qwen-code#B18747: suggest **yes** (lean; DeepSeek p=0.47)

- B: https://github.com/QwenLM/qwen-code/pull/18747
- Repair action: when a tool result carries media, the program moves the media out of the tool output into a follow-up user message (B makes this the default for images too, keeping a regular tool image inline only when splitToolMedia is explicitly false)
- Decision path: In convertGeminiContentsToResponsesInput's promoteMediaPart closure: `mediaPart.type === 'input_image' && options?.splitToolMedia === false && !isCustomToolOutput` keeps the image inline, otherwise the media is staged; isCustomToolOutput = freeformExec && (fr.name === EXEC || customCallIds.has(fr.id)); a non-empty pendingToolMediaParts pushes the user message.
- Why: B added the splitToolMedia option that the caller passes in, and the converter tests it to switch inline-versus-promoted handling.
- Evidence: `splitToolMedia?: boolean; ... mediaPart.type === 'input_image' && options?.splitToolMedia === false && !isCustomToolOutput`
- Rule: R7, R8
- Your answer: 

## 35. QwenLM/qwen-code#B19344: suggest **yes** (lean; DeepSeek p=0.58)

- B: https://github.com/QwenLM/qwen-code/pull/19344
- Repair action: when a prompt ledger exceeds the maxBytes ceiling (at stat time or during chunked reading), the program fails closed with an EFBIG error instead of reading an unbounded buffer, and reconciliation aborts
- Decision path: Inside readPromptLedgerRecordsAsync: `if (maxBytes !== undefined && stat.size > maxBytes) throw createOversizedLedgerError(...)` and, in the bounded chunk loop, `if (total > maxBytes) throw ...`; maxBytes comes from the caller's options (the reconcile path, per the PR text 1 MiB), whose catch returns without appending.
- Why: The ceiling is an option the caller supplies; the reader tests it (undefined disables the check) and throws, so the limit is chosen upstream and applied here.
- Evidence: `const maxBytes = options?.maxBytes; if (maxBytes !== undefined && stat.size > maxBytes) {`
- Rule: R7, taxonomy def 5 ('a limit')
- Your answer: 

## 36. QwenLM/qwen-code#B19512: suggest **yes** (lean; DeepSeek p=0.28)

- B: https://github.com/QwenLM/qwen-code/pull/19512
- Repair action: when microcompaction selects a compactable tool result or media part for clearing (after B also when replaying recorded edits on session resume), the program replaces it with a cleared placeholder or strips nested media
- Decision path: microcompactHistory fires on the time trigger (evaluateTimeBasedTrigger: settings minutes vs gap) or the size trigger (tool-result chars vs settings threshold), then per part checks clearMap kind, isAlreadyCleared, COMPACTABLE_TOOLS, isErrorResponse and the persisted-stub test before clearPart; replayMicrocompactionEdits applies recorded edits by source key and occurrence.
- Why: On B's new resume path, replayMicrocompactionEdits receives edits that collectMicrocompactionEdits computed earlier and applies them without re-deciding.
- Evidence: `export function replayMicrocompactionEdits(
  history: Content[],
  edits: readonly MicrocompactionEdit[],`
- Rule: taxonomy definition 5; S4
- Your answer: 

## 37. QwenLM/qwen-code#B2423: suggest **yes** (lean; DeepSeek p=0.8)

- B: https://github.com/QwenLM/qwen-code/pull/2423
- Repair action: when writing a new file and no default file encoding is configured, the program auto-detects whether to write a UTF-8 BOM via needsUtf8Bom (BOM for some extensions on non-UTF-8 Windows) instead of always writing UTF-8 without BOM
- Decision path: EditToolInvocation/WriteFile inline test the configured userEncoding (UTF8_BOM -> true; undefined -> needsUtf8Bom(file_path)); needsUtf8Bom checks the extension and os.platform() === 'win32' with a non-UTF-8 system encoding; the result is passed as bom to writeTextFile, which writes the BOM.
- Why: The tool computes the useBOM flag and passes it as the bom option to the file system service that writes the BOM.
- Evidence: `bom: useBOM,`
- Rule: R7
- Your answer: 

## 38. QwenLM/qwen-code#B3735: suggest **yes** (lean; DeepSeek p=0.3)

- B: https://github.com/QwenLM/qwen-code/pull/3735
- Repair action: when a chat's prompt token count exceeds the compression threshold (and no prior failed attempt, unless forced), the program summarizes the older history into a compressed summary (now per chat, including subagents)
- Decision path: ChatCompressionService.compress gates inline on threshold, hasFailedCompressionAttempt/force and originalTokenCount vs threshold*contextLimit (all passed via opts), then on findCompressSplitPoint's result (empty compress slice or tiny fraction gives NOOP); findCompressSplitPoint's role/functionCall checks (B added the in-flight fallback) decide whether a split exists.
- Why: force, hasFailedCompressionAttempt and originalTokenCount are computed by callers and passed in opts for compress to test.
- Evidence: `hasFailedCompressionAttempt,
      originalTokenCount,
      signal,
    } = opts;`
- Rule: R7
- Your answer: 

## 39. QwenLM/qwen-code#B3753: suggest **yes** (lean; DeepSeek p=0.5)

- B: https://github.com/QwenLM/qwen-code/pull/3753
- Repair action: when a proxy URL is available (from --proxy, after B also settings.proxy, then proxy env vars), the program normalizes it and installs it as the global HTTP dispatcher
- Decision path: Channel path: resolveProxy(cliProxy, settingsProxy) builds the precedence chain and its own `if (proxyUrl)` calls setGlobalDispatcher; main CLI path: loadCliConfig computes `proxy: argv.proxy || settings.proxy || env...` and passes it to Config, which applies the dispatcher (per A's PR text, Config constructor; not shown).
- Why: On the main CLI path, the precedence chain B changed sits in loadCliConfig, which passes the chosen proxy to Config; Config installs the dispatcher without making the choice (the channel path's resolveProxy is Same function).
- Evidence: `proxy: argv.proxy || settings.proxy || ... process.env['http_proxy'],`
- Rule: taxonomy def 5, R1/K1 for the A PR text on Config
- Your answer: 

## 40. QwenLM/qwen-code#B4153: suggest **no** (lean; DeepSeek p=0.23)

- B: https://github.com/QwenLM/qwen-code/pull/4153
- Repair action: when a subagent's model selector resolves to a concrete model (bare id, authType:model, or fast, now with cross-auth resolution), the program builds a dedicated per-agent content generator instead of inheriting the parent
- Decision path: buildRuntimeContentGeneratorView calls resolveModelOverride -> resolveModelId (inherit -> undefined, fast -> fastModel, bare id -> auth type via configured models) and returns early when it is undefined, else calls createRuntimeContentGeneratorView.
- Why: Only ordinary values (model id, auth overrides) flow into createRuntimeContentGeneratorView; no decision flag is tested there.
- Evidence: `const view = await createRuntimeContentGeneratorView(
      base,
      base,
      resolvedModel.modelId,`
- Rule: prompt Upstream (decision flag only)
- Your answer: 

## 41. QwenLM/qwen-code#B4824: suggest **yes** (lean; DeepSeek p=0.52)

- B: https://github.com/QwenLM/qwen-code/pull/4824
- Repair action: when a UserQuery, Cron or Hook turn starts after the idle gap exceeds the configured threshold (or, new in B, when memory pressure reaches hard/critical), the program clears old compactable tool results in the API history
- Decision path: sendMessageStream tests `shouldCompact` (message type UserQuery/Cron/Hook, changed by B) before calling microcompactHistory, whose helper evaluateTimeBasedTrigger compares the idle gap with settings.toolResultsThresholdMinutes; B's new compact_history step in MemoryPressureMonitor calls microcompactHistory with a timestamp and a threshold forced to 0 so the trigger always fires.
- Why: B's memory-pressure caller computes a forced zero threshold and timestamp and passes them to microcompactHistory, whose time-based trigger then fires without making the original decision itself.
- Evidence: `const result = microcompactHistory(history, Date.now() - 1, { ...settings, toolResultsThresholdMinutes: ... : 0,`
- Rule: R7, S4
- Your answer: 

## 42. QwenLM/qwen-code#B4943: suggest **yes** (lean; DeepSeek p=0.38)

- B: https://github.com/QwenLM/qwen-code/pull/4943
- Repair action: when bare mode (or, new in B, safe mode) is active, the program drops settings-driven customizations (core tools, permissions, hooks, MCP servers, slash-command denylist, sandbox settings) from the startup config
- Decision path: loadCliConfig tests `bareMode || safeMode` inline at each settings field; safeMode is computed from argv.safeMode or isSafeModeEnv() (QWEN_CODE_SAFE_MODE), and derived flags (bareMode, disableAllHooks, enableManagedAutoMemory false) are passed into Config, whose getters (getBareMode/isSafeMode) are tested by downstream code.
- Why: loadCliConfig computes mode flags and passes them into ConfigParameters (bareMode, disableAllHooks: true, emptied lists) that Config and its consumers apply without deciding the mode themselves.
- Evidence: `disableAllHooks: bareMode ? true : (settings.disableAllHooks ?? false),`
- Rule: R7, R8
- Your answer: 

## 43. QwenLM/qwen-code#B4971: suggest **no** (lean; DeepSeek p=0.23)

- B: https://github.com/QwenLM/qwen-code/pull/4971
- Repair action: when a tool result display is oversized, the program truncates it to a bounded preview (now for every display kind, for recording and in-memory history), instead of keeping the full content
- Decision path: sanitizeToolCallResultForRecording tests isFileDiffDisplay(...), else calls compactToolResultDisplayForRecording, which dispatches on type predicates (isAgentResultDisplay, isAnsiOutputDisplay, ...); the compaction functions then compare lengths with MAX_RETAINED_* limits inline (compactString, compactFileDiff, compactAnsiOutput).
- Why: The limit and purpose arguments come from fixed constants inside the same module; purpose only changes marker text, and no decision flag computed elsewhere switches the truncation on or off.
- Evidence: `function compactString(
  value: string,
  purpose: CompactionPurpose,
  limit = MAX_RETAINED_TOOL_RESULT_DISPLAY_CHARS,`
- Rule: R7, prompt 'Upstream only for decision flag'
- Your answer: 

## 44. QwenLM/qwen-code#B5807: suggest **no** (lean; DeepSeek p=0.23)

- B: https://github.com/QwenLM/qwen-code/pull/5807
- Repair action: when an IDE connection config's workspacePath points at a different workspace than cwd, the program skips that config and falls through to the next source
- Decision path: getConnectionConfigFromFile tests each source (env lock file, legacy file, lock-file scan) with the predicate helper matchesCurrentWorkspace / validateWorkspacePath and continues when it fails; tryFallbackPorts also branches on workspacePath; connect() tests workspaceRejectedPorts before trying the env port.
- Why: The skip decision is made where the action runs, via a predicate helper; no flag or option is computed elsewhere and passed in to switch it (workspaceRejectedPorts is in-object runtime state used for a follow-on check).
- Evidence: `if (IdeClient.matchesCurrentWorkspace(config, cwd)) { return config; }`
- Rule: R4, R7
- Your answer: 

## 45. QwenLM/qwen-code#B5892: suggest **yes** (lean; DeepSeek p=0.77)

- B: https://github.com/QwenLM/qwen-code/pull/5892
- Repair action: on Windows, when a PTY shell is torn down (exit cleanup, cancel, and now normal completion or post-promote settle while the shell is still alive), the program kills the shell process (tree) with taskkill
- Decision path: getCleanupStrategy picks windowsStrategy by `os.platform() === 'win32'`; the finalizer and firePostSettle check `os.platform() === 'win32' && ShellExecutionService.isPtyActive(pid)` (process.kill(pid,0) liveness) and call windowsKillPid(pid, tree) where tree = cancelKillDispatched; performCancelKill checks `!ptyProcess.pid || exited` and win32.
- Why: windowsKillPid receives the `tree` flag (cancelKillDispatched, set in performCancelKill) and tests it to choose tree-kill versus shell-only kill.
- Evidence: `windowsKillPid(ptyProcess.pid, cancelKillDispatched);`
- Rule: R7
- Your answer: 

## 46. QwenLM/qwen-code#B6846: suggest **yes** (lean; DeepSeek p=0.55)

- B: https://github.com/QwenLM/qwen-code/pull/6846
- Repair action: when the primary model is text-only and a vision bridge is configured, the program converts image parts (new in B: rendered PDF pages from read_file) to text via the vision model and reports a notice
- Decision path: Session tests `hasImageParts(parts) && shouldRunVisionBridge(config)` before calling runVisionBridge; B's read_file path computes `preparePdfForVisionBridge = shouldRunVisionBridge(config)`, passes it as an option to processSingleFileContent, then tests result.pdfVisionBridgeCandidate before calling transcribePdfCandidate -> runVisionBridge (read-file.ts read via gh pr diff).
- Why: read_file computes the preparePdfForVisionBridge flag and passes it to processSingleFileContent, which uses it to decide whether to prepare a PDF bridge candidate (seen with gh pr diff).
- Evidence: `const preparePdfForVisionBridge = shouldRunVisionBridge(this.config); ... preparePdfForVisionBridge,`
- Rule: R7, K1
- Your answer: 

## 47. QwenLM/qwen-code#B7028: suggest **yes** (lean; DeepSeek p=0.3)

- B: https://github.com/QwenLM/qwen-code/pull/7028
- Repair action: when ACP setModel persists a model selection, the program writes model.baseUrl as the disambiguator: the resolved route's baseUrl for a route selector, otherwise an empty-string tombstone that clears a stale one
- Decision path: In Session.setModel, `if (options.persistDefault ?? true)` gates persistence; inside, `resolvedRoute && !resolvedRoute.isRuntime ? (resolvedRoute.baseUrl ?? '') : ''` decides tombstone vs baseUrl; resolvedRoute comes from resolveAcpModelOption over config.getAllConfiguredModels().
- Why: Whether the persist (and so the tombstone write) happens is switched by the persistDefault option that calling code chooses.
- Evidence: `options: { persistDefault?: boolean } = {}, ... if (options.persistDefault ?? true) {`
- Rule: R7, R8
- Your answer: 

## 48. QwenLM/qwen-code#B7612: suggest **yes** (lean; DeepSeek p=0.33)

- B: https://github.com/QwenLM/qwen-code/pull/7612
- Repair action: when a reply belongs to a Telegram forum topic, the program sends it with message_thread_id so it lands in that topic
- Decision path: sendTelegramMessage tests `threadId === undefined` to decide whether to add message_thread_id; B's callers sendMessage and sendResponseMessage compute threadId from the AsyncLocalStorage inbound route or the session target (same channel and chat) and pass it in.
- Why: B's change is in callers that compute threadId and pass it as an argument; sendTelegramMessage only tests whether it is set.
- Evidence: `await this.sendTelegramMessage(chatId, text, threadId);`
- Rule: R7
- Your answer: 

## 49. QwenLM/qwen-code#B7720: suggest **yes** (lean; DeepSeek p=0.32)

- B: https://github.com/QwenLM/qwen-code/pull/7720
- Repair action: when a slash token is typed after other input, the program routes it through the slash suggestion menu with a filtered command list instead of ghost text (now also for stacked skill tokens after a valid skill prefix)
- Decision path: The useMemo in useCommandCompletion finds the mid-input token (findMidInputSlashCommand), computes isStackedSkill via isValidStackedSkillPrefix, isRegularMidInput and the exact-match exclusion, and returns completionMode SLASH plus slashCompletionContext; slashCommandsForCompletion then filters by context and these values are handed to the slash-completion hook.
- Why: The decision (completionMode, context and filtered command list) is computed upstream and passed to the slash-completion code that performs the menu completion.
- Evidence: `const slashCommandsForCompletion = useMemo(() => { if (slashCompletionContext === SlashCompletionContext.STACKED_SKILL) {`
- Rule: R7
- Your answer: 

## 50. QwenLM/qwen-code#B7741: suggest **yes** (lean; DeepSeek p=0.53)

- B: https://github.com/QwenLM/qwen-code/pull/7741
- Repair action: when a $...$ span is a valid inline-math span (unescaped delimiters by backslash parity, not currency, not inside code), the program renders it as LaTeX instead of literal text
- Decision path: The recognition rule lives in inline-math.ts helpers (readInlineMathSpan via findNextInlineMath / mergeInlineMathMatches, changed by B), gated by the enableInlineMath flag passed from the renderer props; RenderInline, getPlainTextLength and renderMarkdownToAnsi only test the yielded token.kind === 'math' and render.
- Why: The enableInlineMath flag is chosen by the caller (component prop) and passed into mergeInlineMathMatches, which tests it to switch math recognition on or off.
- Evidence: `let nextMath = enableInlineMath ? findNextInlineMath(text) : null;`
- Rule: R7
- Your answer: 

## 51. QwenLM/qwen-code#B8087: suggest **yes** (lean; DeepSeek p=0.28)

- B: https://github.com/QwenLM/qwen-code/pull/8087
- Repair action: when a final GitHub comment write fails with a definite no-write error (403 or 429 with x-ratelimit-remaining 0), the program retries the write and (new in B) persists it as a pending delivery retried on the next connect
- Decision path: isDefiniteNoWriteGithubError (predicate, B changed it) is passed by publishFinalResponse/retryPendingFinalDeliveries as the shouldRetry argument through createIssueComment to githubApi, whose loop tests `attempt === retries || !shouldRetry(err)`; publishFinalResponse's catch also tests `threadId && isDefiniteNoWriteGithubError(err)` before enqueueing.
- Why: The deciding predicate is chosen by publishFinalResponse and passed down as the shouldRetry argument that githubApi applies.
- Evidence: `3,
        isDefiniteNoWriteGithubError,`
- Rule: R7; taxonomy def 5
- Your answer: 

## 52. QwenLM/qwen-code#B8418: suggest **no** (lean; DeepSeek p=0.37)

- B: https://github.com/QwenLM/qwen-code/pull/8418
- Repair action: when compression runs with a prompt-cache-capable provider (Anthropic, or after B any USE_OPENAI/QWEN_OAUTH auth), cache control is not disabled and the compaction model is the main model, the program sends the cache-sharing compression request that reuses the main prompt prefix
- Decision path: supportsCompressionCacheSharing/supportsOpenAIPrefixCaching (helpers B changed) decide by enableCacheControl and authType; compress itself (per repo, K1) also requires usesMainModel, a provider token count and that the shared request fits before sending it.
- Why: The promptCacheSharing flag B adds switches the adapter's explicit breakpoint marking, a different behaviour from A's choice of the cache-sharing path, which reads config directly.
- Evidence: `promptCacheSharing?: boolean;`
- Rule: S3, R7
- Your answer: 

## 53. QwenLM/qwen-code#B8525: suggest **yes** (lean; DeepSeek p=0.32)

- B: https://github.com/QwenLM/qwen-code/pull/8525
- Repair action: when a tiered Qwen 3.8 request carries conflicting thinking knobs (reasoning_effort with thinking_budget or enable_thinking), the program drops the lower-priority knob(s) from the DashScope request
- Decision path: buildRequest computes selectedThinkingKnob with the helper selectDashScopeThinkingKnob (model tier and layer fields) and passes it to mergeExtraBodyAndResolveKnobs and dropConflictingThinkingKnobs, which test selectedThinkingKnob.field and the merged request fields before deleting keys.
- Why: buildRequest computes the winning knob and passes it as an argument; the functions that delete keys apply that choice rather than making it.
- Evidence: `return this.mergeExtraBodyAndResolveKnobs( result, extraBody, request.model, selectedThinkingKnob, );`
- Rule: R7
- Your answer: 

## 54. aaif-goose/goose#B10660: suggest **yes** (lean; DeepSeek p=0.73)

- B: https://github.com/aaif-goose/goose/pull/10660
- Repair action: when the first ACP prompt carrying the handoff context fails (send error, and now streamed error, cancel, refusal or dropped stream), the program resets handoff_context_sent so the next prompt resends the context
- Decision path: stream() gets claim.first_prompt from claim_handoff_context(messages) and passes it to HandoffContextClaimGuard::new as `pending`; rollback()/Drop reset the flag only `if self.pending`; the stream loop calls rollback on AcpUpdate::Error and on Complete with StopReason::Cancelled|Refusal, commit otherwise.
- Why: The guard that performs the reset receives first_prompt from stream() as its creation-time `pending` field and only tests it.
- Evidence: `HandoffContextClaimGuard::new(self.handoff_context_sent.clone(), claim.first_prompt);`
- Rule: R7, R16
- Your answer: 

## 55. aaif-goose/goose#B11339: suggest **yes** (lean; DeepSeek p=0.2)

- B: https://github.com/aaif-goose/goose/pull/11339
- Repair action: when a default builtin extension is explicitly disabled in config, the program skips loading it at session start
- Decision path: selected_builtin_extensions checks `configured_enabled_state(config, builtin) != Some(false)` for builtins in the `defaults` list and pushes the rest; whether a builtin is in `defaults` (checked) or `explicit` (never checked) is decided upstream by AcpBuiltinSelection::from_requested, which `goose acp` run() now uses.
- Why: run() now computes the builtin selection (defaults vs explicit) via from_requested and passes it to the server; that split switches the disabled check on or off for a builtin.
- Evidence: `builtins: AcpBuiltinSelection::from_requested(builtins),`
- Rule: R7
- Your answer: 

## 56. aaif-goose/goose#B13239: suggest **yes** (lean; DeepSeek p=0.22)

- B: https://github.com/aaif-goose/goose/pull/13239
- Repair action: when a LiteLLM model appears in the cached /model/info data, the program uses its reported capabilities (prompt caching, and now vision) instead of the fallback default
- Decision path: model_info(name) finds the model in the cached get_or_fetch_models() list; supports_cache_control returns its flag (else name heuristic) and stream applies breakpoints under `!prompt_cache_disabled() && supports_cache_control(...)`; for vision, stream checks `supports_vision.is_none()`, fills it from model_info, and passes the config to create_request.
- Why: stream computes supports_vision and passes it in the model config to create_request, which applies it (keeps or omits images) without making the lookup decision.
- Evidence: `goose_providers::formats::openai::create_request(
            &effective_model_config,`
- Rule: R7, taxonomy def 5
- Your answer: 

## 57. aaif-goose/goose#B6210: suggest **no** (lean; DeepSeek p=0.27)

- B: https://github.com/aaif-goose/goose/pull/6210
- Repair action: when a deep link arrives before a window/React is ready, the program keeps it as pendingDeepLink and delivers the IPC message when React reports ready (B defers on cold start and sends directly in the react-ready handler)
- Decision path: The open-url handler (guarded by `process.platform !== 'win32'`) sends add-extension/open-shared-session at once only when `existingWindows.length > 0`, otherwise creates a window and leaves pendingDeepLink set; the react-ready handler tests `pendingDeepLink && window` and the URL hostname before sending.
- Why: pendingDeepLink is shared module state read by the handler, not a flag or argument passed into the action code by a caller.
- Evidence: `pendingDeepLink = url;
    log.info('[Main] Stored pending deep link for processing after React ready:', url);`
- Rule: R7, R16
- Your answer: 

## 58. aaif-goose/goose#B6347: suggest **no** (lean; DeepSeek p=0.28)

- B: https://github.com/aaif-goose/goose/pull/6347
- Repair action: when a provider call fails with a retryable error, the program retries with backoff (B adds RequestFailed to the retryable set via a should_retry predicate and retries model fetching through a new retry_operation at the configure call site)
- Decision path: with_retry / retry_operation loop: `if should_retry(&error) && attempts < config.max_retries` then delay and continue; should_retry matches RateLimitExceeded, ServerError and RequestFailed; the configure dialog wraps the model fetch in retry_operation (call site cut; imports and PR title show it).
- Why: retry_operation receives an ordinary RetryConfig (limits and delays), not a decision flag computed elsewhere to switch retry on or off.
- Evidence: `pub async fn retry_operation<F, Fut, T>(
    config: &RetryConfig,`
- Rule: R7, prompt Upstream rule
- Your answer: 

## 59. anomalyco/opencode#B20602: suggest **yes** (lean; DeepSeek p=0.72)

- B: https://github.com/anomalyco/opencode/pull/20602
- Repair action: when the preferred shell is unsuitable (denied like fish/nu for acceptable use, or not resolvable), the program falls back to another shell (Windows: pwsh/powershell/git-bash/COMSPEC; else zsh/bash/sh); B adds a configured shell, a META table and an existence check
- Decision path: preferred/acceptable(configShell): `if (configShell) return select(configShell[, {acceptable:true}])` else select(process.env.SHELL); select tests `file && (!opts?.acceptable || ok(file))` (ok reads META deny), then resolve(file) (stat/which), then `process.platform === "win32"` -> win()[0] else fallback(); Pty.create uses `input.command || Shell.preferred(cfg.shell)`.
- Why: select tests the acceptable option chosen by its caller, and the configured shell is passed in by Pty/bash callers.
- Evidence: `if (file && (!opts?.acceptable || ok(file))) {`
- Rule: R7
- Your answer: 

## 60. anomalyco/opencode#B25721: suggest **yes** (lean; DeepSeek p=0.62)

- B: https://github.com/anomalyco/opencode/pull/25721
- Repair action: when an Azure SDK object offers the responses API and completion URLs are not requested, the program builds the model with sdk.responses(modelID) (B adds fallbacks to messages/chat/languageModel for SDKs such as Anthropic-on-Azure)
- Decision path: selectAzureLanguageModel tests `useChat && sdk.chat`, then `if (sdk.responses)` and calls sdk.responses itself; getModel calls it unconditionally with `Boolean(options?.["useCompletionUrls"])`.
- Why: getModel computes the useChat flag from options and passes it to the action function, which tests it to switch away from responses.
- Evidence: `if (useChat && sdk.chat) return sdk.chat(modelID)`
- Rule: R7
- Your answer: 

## 61. anomalyco/opencode#B28148: suggest **yes** (lean; DeepSeek p=0.3)

- B: https://github.com/anomalyco/opencode/pull/28148
- Repair action: when tool output exceeds the line limit (new in B: or the width-derived character limit), the program collapses it to a preview with a click-to-expand toggle
- Decision path: Each tool component computes maxLines and maxChars (from terminal width, new in B) and calls collapseToolOutput, which compares line and character counts and returns {output, overflow}; the component then tests `expanded() || !collapsed().overflow`.
- Why: The components compute the limits (maxChars from terminal width, new in B) and pass them to collapseToolOutput, which compares against them without choosing them.
- Evidence: `const maxChars = createMemo(() => maxLines * Math.max(20, ctx.width - 6))`
- Rule: taxonomy 5 (limit passed in), R7
- Your answer: 

## 62. anomalyco/opencode#B65091: suggest **no** (lean; DeepSeek p=0.3)

- B: https://github.com/anomalyco/opencode/pull/65091
- Repair action: when a page asks for a new tab or window with no user gesture behind it, the program blocks it as a pop-up (deny and show a notice); B lets the person's own middle/modified click on a link count as that gesture
- Decision path: setWindowOpenHandler calls windowOpening (window-open.ts, via gh pr diff) which returns ask/refuse/block/open using popupActivated(report) or linkPressed (owner, press freshness against ACTIVATION_LIFESPAN_MS, link-report URL, disposition, hovered URL); the handler acts on `if (opening.type === "block")`. The `press` it uses is recorded by B in createBrowserPage's input handlers (left/middle button, Enter, not during agent runs).
- Why: The press, hovered and report values are runtime state handed to the decision helper, not a flag that the action code itself tests to switch the repair.
- Evidence: `if (mouse.button === "left" || mouse.button === "middle") press = { type: "mouse", button: mouse.button, at: performance.now() }`
- Rule: prompt (upstream only for a decision flag tested by action code)
- Your answer: 

## 63. anomalyco/opencode#B65208: suggest **yes** (lean; DeepSeek p=0.55)

- B: https://github.com/anomalyco/opencode/pull/65208
- Repair action: under full_codemode, the program keeps built-in tools out of Code Mode (as direct tools) for models that are not GPT/Claude; B removes this model condition so built-ins go into Code Mode for every model
- Decision path: At G+ modelTools always returns an empty direct set; Tool.snapshot places a tool in Code Mode when `codeModeEnabled && defaultCodeMode(tool) && !keepDirect?.has(name)`, where keepDirect comes from options.tools passed by SessionContext and defaultCodeMode reads the registration option codemode set from the full_codemode flag (snapshot code read via gh pr diff of A, K1).
- Why: Snapshot applies values chosen elsewhere: the keepDirect set passed in options and the codemode option set at tool registration from the full_codemode flag.
- Evidence: `const keepDirect = options?.tools?.direct`
- Rule: R7, R16, K1
- Your answer: 

## 64. anomalyco/opencode#B68329: suggest **yes** (lean; DeepSeek p=0.65)

- B: https://github.com/anomalyco/opencode/pull/68329
- Repair action: when a step or shell job is interrupted (not by the user) while a handoff is prepared (daemon ticket, or now a planned Code Mode handoff), the program leaves the tool calls unsettled / keeps the command running for the next server instead of settling or stopping them
- Decision path: step.ts: `(streamInterrupted || tools.interrupted) && tools.declines.length === 0 && input.interruption?.() !== 'user' && handingOff()` then Effect.interrupt; handingOff = `input.handoffPrepared?.() === true || input.codeModeHandoffPrepared?.() === true`; the same is passed to tools as `handoff:`. shell plugin: onInterrupt `shell.handoffPrepared(info.id) ? void : stop`, where handoffPrepared(id) = `daemonRuns?.get(id) !== undefined && daemon.handoffPrepared()`.
- Why: The step receives handoffPrepared/codeModeHandoffPrepared as Input callbacks computed elsewhere, and passes a `handoff` callback on to tool execution, which applies it.
- Evidence: `handoff: () => input.interruption?.() !== "user" && handingOff(),`
- Rule: R7
- Your answer: 

## 65. anomalyco/opencode#B7962: suggest **yes** (lean; DeepSeek p=0.53)

- B: https://github.com/anomalyco/opencode/pull/7962
- Repair action: when a custom server URL is configured (desktop setting or, new in B, server.port in the CLI config), the desktop app connects to it with a health check and retry/start-local dialog instead of spawning the local sidecar
- Decision path: The setup task computes custom_url from get_default_server_url or get_server_url_from_config (config.server.port) and passes it to setup_server_connection, which tests `if let Some(url) = custom_url` and check_server_health before falling back to the local server.
- Why: The setup task decides custom_url and passes it to setup_server_connection, which only tests whether it is present.
- Evidence: `let res = match setup_server_connection(&app, custom_url).await {`
- Rule: R7
- Your answer: 

## 66. cline/cline#B10635: suggest **yes** (lean; DeepSeek p=0.23)

- B: https://github.com/cline/cline/pull/10635
- Repair action: when the SAP AI Core model is one of the listed Claude (B: and Nova) models, the program sends the request through the converse-stream endpoint with cache controls and parses the response with the Sonnet-3.7 stream handler (B: caching only if the model supports prompt cache)
- Decision path: Inline in createMessageWithDeployments: `anthropicModels.includes(model.id) || novaModels.includes(model.id)`, then `if (converseStreamModels.includes(model.id))` (B's new list), `enableCaching = model.info.supportsPromptCache === true` choosing applyCacheControlToMessages and passed to prepareSystemMessages; response side `else if (converseStreamModels.includes(model.id)) yield* this.streamCompletionSonnet37(...)`.
- Why: B computes enableCaching from catalog data and passes it as a flag to Bedrock.prepareSystemMessages, which switches caching on or off with it (body not shown).
- Evidence: `const systemMessages = Bedrock.prepareSystemMessages(systemPrompt, enableCaching)`
- Rule: R7, R5 (body not shown)
- Your answer: 

## 67. google-gemini/gemini-cli#B15601: suggest **yes** (lean; DeepSeek p=0.78)

- B: https://github.com/google-gemini/gemini-cli/pull/15601
- Repair action: when the user picks 'always allow' for a shell command, the program adds an in-memory allow rule whose argsPattern matches the command prefix (B: one whole-word rule per root command, also for ProceedAlways)
- Decision path: ShellToolInvocation.getPolicyUpdateOptions: `outcome === ProceedAlwaysAndSave || outcome === ProceedAlways`, `rootCommands.length > 0` returns commandPrefix; the base class (not shown) sends it as UPDATE_POLICY; createPolicyUpdater tests `if (message.commandPrefix)` and adds prefix rules, else an argsPattern rule.
- Why: The shell invocation computes commandPrefix from the confirmation outcome and passes it in the message; the policy updater tests it to choose granular prefix rules.
- Evidence: `if (message.commandPrefix) {
        // Convert commandPrefix(es) to argsPatterns for in-memory rules`
- Rule: R7
- Your answer: 

## 68. google-gemini/gemini-cli#B15935: suggest **yes** (lean; DeepSeek p=0.23)

- B: https://github.com/google-gemini/gemini-cli/pull/15935
- Repair action: when YOLO mode is disabled by settings (new in B: or by the admin secureModeEnabled setting), the program refuses to start in YOLO mode and forces the default approval mode, and blocks enabling YOLO later
- Decision path: loadCliConfig tests `settings.security?.disableYoloMode || settings.admin?.secureModeEnabled` inline before throwing or resetting approvalMode; it also computes the same combined value and passes it as disableYoloMode into Config, whose getter is read by the runtime YOLO toggle.
- Why: loadCliConfig computes the combined disableYoloMode flag (changed by B) and passes it into Config for the runtime YOLO toggle to apply.
- Evidence: `disableYoloMode: settings.security?.disableYoloMode || settings.admin?.secureModeEnabled,`
- Rule: R7, R8
- Your answer: 

## 69. google-gemini/gemini-cli#B16270: suggest **no** (lean; DeepSeek p=0.4)

- B: https://github.com/google-gemini/gemini-cli/pull/16270
- Repair action: when the terminal does not support the Kitty protocol but supports modifyOtherKeys (new in B: or did not answer the query but answered device attributes), the program enables modifyOtherKeys
- Decision path: enableSupportedModes tests kittySupported, then `modifyOtherKeysSupported === true || (modifyOtherKeysSupported === undefined && deviceAttributesSupported)`; those fields are set by the detection handler from regex matches on the terminal's responses.
- Why: The deciding values are detection results stored on the same object at runtime, not a flag or option passed in by caller code.
- Evidence: `(this.modifyOtherKeysSupported === undefined && this.deviceAttributesSupported)`
- Rule: R7, R16
- Your answer: 

## 70. google-gemini/gemini-cli#B17146: suggest **yes** (lean; DeepSeek p=0.47)

- B: https://github.com/google-gemini/gemini-cli/pull/17146
- Repair action: when grep results reach the total match limit, the program stops collecting matches (new in B: stops reading the streamed ripgrep output) and marks the results as limited
- Decision path: execute sets totalMaxMatches and passes it as maxMatches into performRipgrepSearch, whose streaming loop tests `results.length >= maxMatches` and breaks; execute then tests the same limit to mark truncation.
- Why: B moves the cap into performRipgrepSearch: execute chooses the limit and passes it as an option, and the streaming loop only compares against it.
- Evidence: `maxMatches: totalMaxMatches, ... if (results.length >= maxMatches) { break;`
- Rule: taxonomy 5 (limit passed in), R7
- Your answer: 

## 71. google-gemini/gemini-cli#B17242: suggest **yes** (lean; DeepSeek p=0.53)

- B: https://github.com/google-gemini/gemini-cli/pull/17242
- Repair action: while slash commands are not loaded, config is not initialized, or (new in B) a session is being resumed, the program hides the input prompt and shows the initialization display
- Decision path: AppContainer computes isInputActive (now including !isResuming from useSessionResume) and passes it with isResuming through UI state; Composer tests `!uiState.slashCommands || !uiState.isConfigInitialized || uiState.isResuming` to render ConfigInitDisplay and `uiState.isInputActive` to render InputPrompt.
- Why: AppContainer computes isInputActive and isResuming and passes them through UI state; Composer applies them without making the decision.
- Evidence: `!isResuming && !!slashCommands && ... isInputActive, isResuming,`
- Rule: R7
- Your answer: 

## 72. google-gemini/gemini-cli#B18295: suggest **yes** (lean; DeepSeek p=0.67)

- B: https://github.com/google-gemini/gemini-cli/pull/18295
- Repair action: when skills are about to be installed (B: or linked), the program shows a security consent prompt describing them and cancels unless the user consents (B: wording switched by isLink)
- Decision path: linkSkill/installSkill: `if (!(await requestConsent(skills, targetDir))) throw`. handleLink's consent callback: `if (consent) return true` else requestConsentNonInteractive; skillsConsentString tests `isLink` to choose Linking/Installing wording.
- Why: The callers pass `isLink = true` to skillsConsentString, which tests it to build the changed wording.
- Evidence: `const action = isLink ? 'Linking' : 'Installing';`
- Rule: R7
- Your answer: 

## 73. google-gemini/gemini-cli#B19010: suggest **yes** (lean; DeepSeek p=0.75)

- B: https://github.com/google-gemini/gemini-cli/pull/19010
- Repair action: when height is constrained and content overflows, the program truncates history/tool/confirmation content to the available height and shows the Ctrl+O 'show more lines' hint (new in B: also in standard-buffer mode for the last response, with the hint shown only in alternate-buffer mode)
- Decision path: MainContent computes isExpandable (index after the last user prompt) and availableTerminalHeight (`constrainHeight || !isExpandable`) and passes them as props; ToolConfirmationQueue computes availableContentHeight from constrainHeight; ToolGroupMessage computes hasOverflow and renders ShowMoreLines with constrainHeight && isExpandable; ShowMoreLines tests isAlternateBuffer, isOverflowing, constrainHeight and streamingState.
- Why: Parents compute availableTerminalHeight, isExpandable and isOverflowing and pass them as props; the rendering components apply them without making the decision.
- Evidence: `availableTerminalHeight={ uiState.constrainHeight || !isExpandable ? staticAreaMaxItemHeight : undefined }`
- Rule: R7, R8
- Your answer: 

## 74. google-gemini/gemini-cli#B19012: suggest **yes** (lean; DeepSeek p=0.3)

- B: https://github.com/google-gemini/gemini-cli/pull/19012
- Repair action: when a tool call should not appear in the history (Ask User in progress or errored without result; new in B: write/edit operations run in Plan Mode), the program filters it out of the tool group display
- Decision path: ToolGroupMessage filters toolCalls with the predicate helper shouldHideToolCall({displayName, status, approvalMode, hasResultDisplay}); approvalMode is captured by the scheduler at invocation, preserved across status transitions, and copied onto the display object by mapToDisplay.
- Why: The approval mode that decides Plan-Mode hiding is captured upstream by the scheduler and passed along on the tool-call objects to the predicate, which does not read the current mode itself.
- Evidence: `approvalMode: call.approvalMode, ... approvalMode: t.approvalMode,`
- Rule: R7, R16
- Your answer: 

## 75. google-gemini/gemini-cli#B20178: suggest **no** (lean; DeepSeek p=0.3)

- B: https://github.com/google-gemini/gemini-cli/pull/20178
- Repair action: when in plan mode, the program excludes from the model's active tools the tools that policy rules deny (e.g. non-read-only MCP tools, write tools)
- Decision path: PolicyEngine.getExcludedTools evaluates plan.toml rules (mode, annotation match, wildcard tool-name match using the new _serverName-qualified name, and the new global-DENY catch-all over allToolNames) and returns the excluded set; ToolRegistry.getActiveTools/isActiveTool only filter by membership in that set.
- Why: allToolNames and toolMetadata are ordinary data passed down, not a decision flag set elsewhere to switch the repair on or off.
- Evidence: `if (globalVerdict === PolicyDecision.DENY && allToolNames) {`
- Rule: prompt Upstream only for decision flags; R7
- Your answer: 

## 76. google-gemini/gemini-cli#B22231: suggest **yes** (lean; DeepSeek p=0.23)

- B: https://github.com/google-gemini/gemini-cli/pull/22231
- Repair action: when an environment variable value matches a secret pattern in NEVER_ALLOWED_VALUE_PATTERNS, the program removes it from the environment passed to a spawned process
- Decision path: sanitizeEnvironment (via sandboxManager.prepareCommand) returns early when redaction is disabled and not strict, else calls shouldRedactEnvironmentVariable per variable, which tests the value patterns B bounded (code read via gh api at merge commit).
- Why: The on/off flag enableEnvironmentVariableRedaction is chosen upstream and passed in the sanitization config that the action code tests.
- Evidence: `sanitizationConfigOverride ?? shellExecutionConfig.sanitizationConfig,`
- Rule: R7; K1
- Your answer: 

## 77. google-gemini/gemini-cli#B25816: suggest **yes** (lean; DeepSeek p=0.32)

- B: https://github.com/google-gemini/gemini-cli/pull/25816
- Repair action: when a session log has too few user messages or no user/assistant messages (after rewinds), the program excludes it from session processing (new in B: computed for JSONL logs used by the memory and summary services)
- Decision path: loadConversationRecord computes userMessageCount and hasUserOrAssistantMessage from message types, now tracking kinds per message id so rewinds remove them (indexOf on the rewind target, map delete/clear); memoryService's shouldProcessConversation reads userMessageCount from the returned record via getUserMessageCount and compares with MIN_USER_MESSAGES, alongside kind and idle-time checks.
- Why: The loader computes userMessageCount / hasUserOrAssistantMessage and passes them on the returned record; the deciding code in memoryService only compares the passed count with its threshold.
- Evidence: `conversation.userMessageCount ?? conversation.messages.filter((message) => message.type === 'user').length`
- Rule: R7, taxonomy 5
- Your answer: 

## 78. google-gemini/gemini-cli#B29451: suggest **no** (lean; DeepSeek p=0.32)

- B: https://github.com/google-gemini/gemini-cli/pull/29451
- Repair action: when compression (or B's new pressure-gated collapse of older tool responses) produces a new history, the program rebuilds the turn list, now reusing existing turn IDs by index, and installs it with chat.setHistory.
- Decision path: tryCompressChat tests the CompressionStatus returned by compressionService.compress (COMPRESSED/CONTENT_TRUNCATED, with newHistory) and, in B's new path, originalTokenCount >= threshold*tokenLimit(model) plus whether collapseOlderFunctionResponses changed the history (which depends on protected turns and the exempt retrieval-tool set).
- Why: The flags passed to compress decide how compression runs, but the replacement code does not test a decision flag set elsewhere.
- Evidence: `this.hasFailedCompressionAttempt,`
- Rule: R7
- Your answer: 

## 79. google-gemini/gemini-cli#B29506: suggest **yes** (lean; DeepSeek p=0.32)

- B: https://github.com/google-gemini/gemini-cli/pull/29506
- Repair action: when an allowed shell command contains redirection and the matching rule does not allow redirection (new in B: always for command-prefix rules, even in AUTO_EDIT/YOLO, and using the sub-command's own rule), the program downgrades ALLOW to ASK_USER
- Decision path: The shell-check method calls the predicate helper shouldDowngradeForRedirection(command, allowRedirection, rule) and, if true, tests `aggregateDecision === ALLOW` before downgrading; the helper tests allowRedirection, hasRedirection(command), rule.argsPattern and the approval mode; allowRedirection comes from the matched rule (set when the user saves an 'always allow').
- Why: allowRedirection is a flag stored on the policy rule by other code (policy update options) and passed into the helper, which only tests it.
- Evidence: `subResult.rule?.allowRedirection ?? allowRedirection, subResult.rule,`
- Rule: R7, R8
- Your answer: 

## 80. google-gemini/gemini-cli#B29833: suggest **yes** (lean; DeepSeek p=0.42)

- B: https://github.com/google-gemini/gemini-cli/pull/29833
- Repair action: when a shell command uses flags or high-risk arguments that appear in untrusted context, the program flags them and asks for confirmation (new in B: unknown flags only match external content, workspace-local paths are exempt, approved flags are remembered)
- Decision path: findUntrustedFlags tests each token against untrustedTokens/externalTokens (built by extractUntrustedContext from tool-output provenance), SAFE/HIGH_RISK flag sets, isHighRiskPatternToken and isWorkspaceLocalPath(token, options) with cwd and isPathWithinWorkspace passed by the caller; remote provenance comes from isRemoteContentCommand using the new REMOTE_CONTENT_COMMAND_ROOTS and COMMAND_WRAPPER_ROOTS sets.
- Why: The caller passes options (cwd, isPathWithinWorkspace) and the context data carries externalTokens computed elsewhere; findUntrustedFlags applies them to exempt or select tokens.
- Evidence: `export function findUntrustedFlags( command: string, untrustedContext: UntrustedContextData, options?: UntrustedFlagOptions,`
- Rule: R7
- Your answer: 

## 81. google-gemini/gemini-cli#B3727: suggest **yes** (lean; DeepSeek p=0.77)

- B: https://github.com/google-gemini/gemini-cli/pull/3727
- Repair action: when respectGitIgnore (new in B: or respectGeminiIgnore) is enabled and a file or folder is ignored, the program leaves it out of the folder structure (folders shown as ignored)
- Decision path: readFullStructure tests `options.fileFilteringOptions.respectGitIgnore && fileService.shouldGitIgnoreFile(...)` or the geminiignore equivalent inline; fileFilteringOptions is passed in by getFolderStructure's caller (defaulting to DEFAULT_FILE_FILTERING_OPTIONS), and loadCliConfig builds it from settings for memory loading.
- Why: Callers choose the respectGitIgnore/respectGeminiIgnore flags and pass them in fileFilteringOptions; readFullStructure only tests them.
- Evidence: `fileFilteringOptions: options?.fileFilteringOptions ?? DEFAULT_FILE_FILTERING_OPTIONS,`
- Rule: R7, R8
- Your answer: 

## 82. google-gemini/gemini-cli#B5624: suggest **yes** (lean; DeepSeek p=0.62)

- B: https://github.com/google-gemini/gemini-cli/pull/5624
- Repair action: when console messages are emitted in the patched console (new in B: non-interactive mode routes them to stderr), the program redirects them away from normal output and drops debug messages unless debug mode is on
- Decision path: runNonInteractive constructs ConsolePatcher with stderr: true and debugMode from config and calls patch() to install it; the patched method tests params.stderr and `type !== 'debug' || params.debugMode`.
- Why: stderr and debugMode are chosen by the caller and passed as constructor params that the patched method tests.
- Evidence: `if (this.params.stderr) { if (type !== 'debug' || this.params.debugMode) {`
- Rule: R7, R16
- Your answer: 

## 83. google-gemini/gemini-cli#B7634: suggest **yes** (lean; DeepSeek p=0.57)

- B: https://github.com/google-gemini/gemini-cli/pull/7634
- Repair action: when a request hits persistent 429/quota errors, the program falls back to the Flash model (retry or stop according to the handler's intent) instead of auto-running Flash on the current prompt
- Decision path: retryWithBackoff calls onPersistent429Callback (guard `if (!currentAttemptModel) return null`), which calls the new centralized handleFallback (body not shown); it invokes the UI fallbackHandler (checks isInFallbackMode, OAuth authType, isProQuotaExceededError/isGenericQuotaExceededError) and applies the returned intent ('retry' / 'stop' / 'auth').
- Why: handleFallback applies a FallbackIntent that the injected UI handler decides and returns, and gets authType passed through the retry options, so the deciding values are computed elsewhere.
- Evidence: `config.setFallbackModelHandler(fallbackHandler); ... onPersistent429: onPersistent429Callback,
        authType: this.config.getContentGeneratorConfig()?.authType,`
- Rule: R7; taxonomy def 5
- Your answer: 

## 84. openai/codex#B15480: suggest **yes** (lean; DeepSeek p=0.27)

- B: https://github.com/openai/codex/pull/15480
- Repair action: when the terminal is known to swallow Alt+Up (Apple Terminal, Warp, VS Code; new in B: running inside tmux), the program binds queued-message editing to Shift+Left instead
- Decision path: The helper queued_message_edit_binding_for_terminal(terminal_info()) tests the tmux multiplexer and the terminal name and returns the binding; ChatWidget constructors store it in queued_message_edit_binding and pass it to the bottom pane, and key handling/hint rendering use the stored binding.
- Why: The binding is decided at construction and passed into the widget and bottom pane, whose key handling and hint apply it without deciding.
- Evidence: `let queued_message_edit_binding = queued_message_edit_binding_for_terminal(terminal_info());`
- Rule: taxonomy 5, R7
- Your answer: 

## 85. openai/codex#B16041: suggest **yes** (lean; DeepSeek p=0.37)

- B: https://github.com/openai/codex/pull/16041
- Repair action: when an MCP server startup update reports Failed (or a startup round settles with failed/cancelled servers), the program surfaces warnings, now suppressing stale post-settle updates until a full new round is buffered
- Decision path: update_mcp_startup_status: if ignore-mode flag is set, buffers updates and returns unless expected servers all reported (contains_key lookups) with a Starting or lag flag; else warns on Failed via on_warning; finish_mcp_startup (warnings) is called only when complete_when_settled (caller arg) and all expected servers settled.
- Why: Callers pass complete_when_settled (true for app-server notifications, false for tests), which the action code tests before emitting completion warnings.
- Evidence: `/*complete_when_settled*/ true,`
- Rule: R7
- Your answer: 

## 86. openai/codex#B19016: suggest **yes** (lean; DeepSeek p=0.32)

- B: https://github.com/openai/codex/pull/19016
- Repair action: when the fs sandbox helper runs outside legacy Landlock and a helper executable's parent directory is not already readable, the program adds that directory as a read entry to the sandbox policy (B adds the codex-linux-sandbox alias parent).
- Decision path: run picks the root list (empty under use_legacy_landlock, else helper_read_roots) and always calls add_helper_runtime_permissions; that function skips each root for which file_system_policy.can_read_path_with_cwd returns true.
- Why: The upstream run function computes the roots list (empty under legacy Landlock) that switches the repair off, and the action code just applies it.
- Evidence: `let helper_read_roots = if sandbox.use_legacy_landlock {
            Vec::new()`
- Rule: R7, taxonomy 5
- Your answer: 

## 87. openai/codex#B61581: suggest **no** (lean; DeepSeek p=0.3)

- B: https://github.com/openai/codex/pull/61581
- Repair action: when a turn is interrupted (and, after B, when a turn ends because of an automatic rollout stop such as SessionBudgetExceeded), the program records a model-visible interrupted-turn marker in history and flushes it
- Decision path: handle_task_abort guards with `if reason == TurnAbortReason::Interrupted` before calling record_interrupted_turn_history; on_task_finished computes stop_cause with `.filter(is_automatic_rollout_stop)` and calls it only `if let Some(cause)`; inside, interrupted_turn_history_marker returns None when the config-derived marker is Disabled.
- Why: Callers pass the error cause as data that selects which guidance text is used, not a flag computed elsewhere to switch the marker on or off.
- Evidence: `.and_then(|error| error.codex_error_info.as_ref()),`
- Rule: R7; prompt upstream rule
- Your answer: 

## 88. OpenHands/OpenHands#B19144: suggest **no** (sure; DeepSeek p=0.27)

- B: https://github.com/OpenHands/OpenHands/pull/19144
- Repair action: When a cloud sandbox auto-resume request fails, the program retries the resume request (at G+ only for transient errors, a bounded number of times, while the resume is still active).
- Decision path: The retry predicate passed to useMutation (activeResumeKeyRef.current !== null && retryTransientRequest(failureCount, error)) decides each retry; retryTransientRequest is an imported predicate helper (body not shown). The useEffect guards (backendKind, sandbox_status, suppression) decide whether a resume is started at all and are unchanged by B.
- Why: No decision flag is computed elsewhere and passed to the retry code; failureCount and error are framework inputs, not a switch for this repair.
- Evidence: `retryTransientRequest(failureCount, error)`
- Rule: R7; prompt Upstream rule
- Your answer: 

## 89. OpenHands/OpenHands#B6187: suggest **yes** (sure; DeepSeek p=0.53)

- B: https://github.com/OpenHands/OpenHands/pull/6187
- Repair action: When multi-line CLI input is enabled, the program reads lines until '/exit' and joins them instead of reading a single line.
- Decision path: read_input tests its cli_multiline_input argument and performs the read itself; callers pass config.cli_multiline_input. B's new read_task calls read_input only when no file/task arg is given and stdin is not a TTY.
- Why: At G+ the action code tests a boolean argument that callers read from config and pass in.
- Evidence: `read_input, config.cli_multiline_input`
- Rule: R7
- Your answer: 

## 90. OpenHands/OpenHands#B863: suggest **yes** (sure; DeepSeek p=0.57)

- B: https://github.com/OpenHands/OpenHands/pull/863
- Repair action: When the frontend has no locally set value for a setting, the program uses the backend's configured value instead (at G+: on init, keep the FE's non-empty value, otherwise take the BE value).
- Decision path: saveSettings compares each key of newSettings (BE configurations) with oldSettings (store/localStorage) and, with isInit true, keeps oldSettings[key] when it is non-empty; App passes isInit=true once after fetchConfigurations.
- Why: App passes isInit=true and saveSettings tests that flag to decide whether to keep the FE value.
- Evidence: `if (isInit && oldSettings[key] !== "") {`
- Rule: R7
- Your answer: 

## 91. QwenLM/qwen-code#B13033: suggest **yes** (sure; DeepSeek p=0.8)

- B: https://github.com/QwenLM/qwen-code/pull/13033
- Repair action: when a tool-result batch carries an Agent tool result (B adds bridged tool_call responses that resolve to Agent), the program forces the active-todo reminder due and injects it into the request
- Decision path: Inline in the client send path: a loop over requestToSend sets carriesAgentToolResult (direct Agent name, or bridged tool_call id correlated with history and resolved to Agent, skipping refusal/cancellation errors); the result is passed as the force argument to config.takeActiveTodoReminder.
- Why: The code that makes the reminder due, takeActiveTodoReminder, receives a force flag computed by the caller's Agent-result check.
- Evidence: `const activeTodoReminder = carriesAgentToolResult ? this.config.takeActiveTodoReminder(prompt_id, true) : this.config.takeActiveTodoReminder(prompt_id);`
- Rule: R7
- Your answer: 

## 92. QwenLM/qwen-code#B14377: suggest **yes** (sure; DeepSeek p=0.77)

- B: https://github.com/QwenLM/qwen-code/pull/14377
- Repair action: when a Turn whose submission was attempted is about to be terminally failed, the program cancels the admitted Turn through the Session's bound Harness first (B adds recovery-based cancellation after restarts and retries while it is not ready)
- Decision path: fail() re-reads the Turn, checks submissionAttempted, computes recoveryBlocked from the failure code and passes it to cancelAdmittedTurnBeforeTerminalFail, which checks harnessEventEpoch, workspace-files availability, `recoveryBlocked && workspace && RUNNING`, harnessBootId/bindHarness, and a caught 409 hosted_turn_recovery_required.
- Why: fail() computes recoveryBlocked and passes it as a boolean argument that the cancellation helper tests to choose the recovery path.
- Evidence: `cancelAdmittedTurnBeforeTerminalFail(current, recoveryBlocked); ... if (recoveryBlocked && session.workspace() != null`
- Rule: R7
- Your answer: 

## 93. QwenLM/qwen-code#B17122: suggest **no** (sure; DeepSeek p=0.3)

- B: https://github.com/QwenLM/qwen-code/pull/17122
- Repair action: when a todo_list result display is marked unchanged (after B also when it arrives as a JSON string), the program ignores it by returning null from todo snapshot extraction
- Decision path: extractTodosFromResultDisplay parses string input, requires type === 'todo_list' with a todos array, and returns null when `record['unchanged'] === true`.
- Why: No flag computed elsewhere is passed in; the function reads the unchanged field of the result display it examines.
- Evidence: `function extractTodosFromResultDisplay(
  resultDisplay: unknown,`
- Rule: R7
- Your answer: 

## 94. QwenLM/qwen-code#B18209: suggest **yes** (sure; DeepSeek p=0.77)

- B: https://github.com/QwenLM/qwen-code/pull/18209
- Repair action: when the model request payload was too large, the program slims the compaction side-query input by capping text parts to PAYLOAD_OVERFLOW_SIDE_QUERY_TEXT_CAP (and, after B, stripping unsigned thoughts) so the compression request fits
- Decision path: getColdInput in the compression function tests opts.requestPayloadTooLarge and passes the matching options object to slimCompactionInput, which applies maxTextChars/stripUnsignedThoughts; the flag itself is set upstream by the 413 handling, which is not shown.
- Why: The decision flag requestPayloadTooLarge arrives in opts from upstream, and the cap is passed as an option to slimCompactionInput, which applies it.
- Evidence: `coldInput ??= slimCompactionInput(sideQueryHistory, undefined, opts.requestPayloadTooLarge ? {...`
- Rule: R7, taxonomy 5
- Your answer: 

## 95. QwenLM/qwen-code#B2073: suggest **yes** (sure; DeepSeek p=0.78)

- B: https://github.com/QwenLM/qwen-code/pull/2073
- Repair action: when an existing file is overwritten, the program preserves its original BOM (and now its non-UTF-8 encoding) on write-back
- Decision path: writeTextFile tests options.bom and `encoding && !isUtf8CompatibleEncoding(encoding) && iconvEncodingExists(encoding)`; the write/edit tools compute bom/encoding from the existing file (readTextFileWithInfo) only when the file is not new, and pass them as options.
- Why: Callers compute bom/encoding and pass them; writeTextFile applies them.
- Evidence: `const bom = options?.bom ?? false;
    const encoding = options?.encoding;`
- Rule: R7
- Your answer: 

## 96. QwenLM/qwen-code#B3771: suggest **yes** (sure; DeepSeek p=0.8)

- B: https://github.com/QwenLM/qwen-code/pull/3771
- Repair action: when several subagents are shown, the program gives keyboard focus to only one (pending confirmation lock first, now falling back to the first running subagent) instead of all
- Decision path: ToolGroupMessage computes keyboardFocusedSubagentCallId (focus lock ?? first running subagent via isRunningAgent) and isSubagentFocused inline, then passes isFocused to ToolMessage/AgentExecutionDisplay which activates keyboard handling.
- Why: The focus decision is computed upstream and passed as the isFocused prop that the display applies.
- Evidence: `Whether this subagent owns keyboard input for confirmations and
   * Ctrl+E/Ctrl+F display shortcuts.`
- Rule: R7
- Your answer: 

## 97. QwenLM/qwen-code#B8749: suggest **yes** (sure; DeepSeek p=0.78)

- B: https://github.com/QwenLM/qwen-code/pull/8749
- Repair action: when the status line already shows context usage, the footer hides its built-in context usage indicator
- Decision path: Footer skips the indicator with `!hideContextIndicator`; the flag is computed in useStatusLine by the new helper resolveHideContextIndicator (explicit setting, over-limit / keepAutomatic args, preset items in CONTEXT_PRESET_ITEM_IDS); Footer passes isNarrow and measured width into useStatusLine.
- Why: The hide decision is computed in useStatusLine/resolveHideContextIndicator and passed to Footer as the hideContextIndicator flag; Footer also passes isNarrow as keepAutomaticContextIndicator.
- Evidence: `hideContextIndicator: resolveHideContextIndicator(`
- Rule: R7
- Your answer: 

## 98. anomalyco/opencode#B63022: suggest **yes** (sure; DeepSeek p=0.75)

- B: https://github.com/anomalyco/opencode/pull/63022
- Repair action: when refreshing a stored OAuth credential, the program re-reads the row under the shared lock and, if the refresh token it holds is no longer current, returns the stored tokens instead of spending it (and discards a save if the row changed meanwhile)
- Decision path: Credential.refresh (moved here by B): `if (current?.value.type !== "oauth") return undefined`, `if (!input.stale(current.value, now))` skip and return stored, then `latest.value.access !== current.value.access || latest.value.refresh !== current.value.refresh` discard. The `stale` predicate is supplied by connectProvider: `stale: (current) => current.refresh === token`.
- Why: The action code in Credential.refresh tests a predicate it receives from the caller, which the caller built from its own refresh token.
- Evidence: `if (!input.stale(current.value, yield* Clock.currentTimeMillis)) {`
- Rule: R7, taxonomy location 5
- Your answer: 

## 99. anomalyco/opencode#B65969: suggest **yes** (sure; DeepSeek p=0.8)

- B: https://github.com/anomalyco/opencode/pull/65969
- Repair action: when a session's browser was taken by another window and the person comes back (or the other window lets go), the program re-registers (reattaches) the session's browser here
- Decision path: wake() now skips blocked sessions unless `phase.reason === "replaced" ? takes : created`; callers dispatch session.wake with a takes flag, and the session.released case (dispatched when the new predicate sessionReplaced holds) calls wake with takes=true.
- Why: Callers choose the takes flag that wake tests (true for route, prompt, open; false for focus or agent edges).
- Evidence: `dispatch({ type: "session.wake", sessionKey: session.key, takes: true })`
- Rule: R7
- Your answer: 

## 100. google-gemini/gemini-cli#B25720: suggest **yes** (sure; DeepSeek p=0.73)

- B: https://github.com/google-gemini/gemini-cli/pull/25720
- Repair action: when an allowed shell command contains redirection (now also command/process substitution or subshells), the program downgrades the policy decision from ALLOW to ASK_USER
- Decision path: check() calls checkShellCommand when `isShellCommand && toolName`, passing rule.allowRedirection; checkShellCommand downgrades if shouldDowngradeForRedirection(command, allowRedirection) and aggregateDecision is ALLOW, skips REDIRECTION_NAMES entries (B extended them) and recursively checks wrapper/sub-commands via check(..., true).
- Why: The caller passes the rule's allowRedirection flag, and the downgrade code tests it to switch the repair off.
- Evidence: `rule.allowRedirection, ... if (this.shouldDowngradeForRedirection(command, allowRedirection)) {`
- Rule: R7
- Your answer: 

## 101. openai/codex#B47417: suggest **yes** (sure; DeepSeek p=0.52)

- B: https://github.com/openai/codex/pull/47417
- Repair action: when --no-alt-screen is set, tui.alternate_screen is never, or (new in B) auto mode runs in Terminal.app over SSH, the program disables the alternate screen so the TUI stays inline with native scrollback
- Decision path: The predicate helper determine_alt_screen_mode (lib.rs) returns the decision from the CLI flag, the config mode and the startup-probed terminal_app_over_ssh; run_ratatui_app passes the result as the `enabled` flag to Tui::set_alt_screen_enabled, which tests it (`if !enabled && self.owned_screen`) and stores alt_screen_enabled, tested later by overlay/owned-screen code (e.g. prepare_owned_screen).
- Why: The decision is computed upstream (determine_alt_screen_mode in run_ratatui_app) and passed as a boolean flag to set_alt_screen_enabled, whose code tests it and stores alt_screen_enabled for the screen code to apply.
- Evidence: `tui.set_alt_screen_enabled(use_alt_screen); ... pub fn set_alt_screen_enabled(&mut self, enabled: bool) { if !enabled && self.owned_screen {`
- Rule: R7, prompt Step 2 upstream rule (decision flag set elsewhere to switch the repair on/off)
- Your answer: 
