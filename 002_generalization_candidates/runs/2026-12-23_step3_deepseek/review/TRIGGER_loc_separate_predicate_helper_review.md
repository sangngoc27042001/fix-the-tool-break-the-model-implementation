# Separate predicate helper (101 items)

Question: does **Separate predicate helper** apply to the trigger condition of this event?

## 1. Kilo-Org/kilocode#B10278: suggest **yes** (lean; DeepSeek p=0.6)

- B: https://github.com/Kilo-Org/kilocode/pull/10278
- Repair action: when a send or command arrives with a local agent-manager context or (new in B) an explicit context directory, the program creates/continues the session in the directory chosen by resolveNewSessionDirectory instead of the default selected worktree
- Decision path: resolveSession passes its arguments and session state to resolveNewSessionDirectory, whose body (read via gh api at B's merge commit) tests sessionID, then B's new `if (input.contextDirectory) return input.contextDirectory`, then forceWorkspaceRoot for agentManagerContext === 'local' or a sessionDirectories lookup on current/context session IDs; resolveSession creates the session with the returned dir. Message handlers pass msg.contextDirectory through without their own if.
- Why: resolveNewSessionDirectory is a separate helper that returns which directory to use, and resolveSession acts on the returned value (gh api at B's merge commit).
- Evidence: `if (input.contextDirectory) return input.contextDirectory`
- Rule: R4, K1 (gh api read)
- Your answer: 

## 2. Kilo-Org/kilocode#B13531: suggest **no** (lean; DeepSeek p=0.37)

- B: https://github.com/Kilo-Org/kilocode/pull/13531
- Repair action: when a question dock (and the agent-manager chat focus) would auto-focus, the program skips focusing if the webview lacks document focus or, after B, a text control is the active element, so typing focus is not stolen
- Decision path: Inline guard in the QuestionDock requestAnimationFrame callback `if (!document.hasFocus() || isTextControl(document.activeElement)) return` before btn.focus(); B adds the same test to createChatFocus's focus(force) as `(!force && isTextControl(document.activeElement))`.
- Why: The rule B changed is the inline guard at the focus site; isTextControl is a small helper used inside that inline condition, which the prompt says does not add a predicate-helper location.
- Evidence: `if (!document.hasFocus() || isTextControl(document.activeElement)) return`
- Rule: prompt 'small helpers' rule; R4
- Your answer: 

## 3. Kilo-Org/kilocode#B14706: suggest **no** (lean; DeepSeek p=0.65)

- B: https://github.com/Kilo-Org/kilocode/pull/14706
- Repair action: when an ignore pattern is a bare directory name (no slash, no glob magic), the program expands it into anchored prune globs (x/**, **/x, **/x/**) so glob/watcher engines skip the directory (B moved this into FileIgnore.globs() and reused it in the scanner and watcher)
- Decision path: Inside FileIgnore.globs(): `if (pattern.includes("/") || MAGIC.test(pattern)) continue` before adding the expanded globs; discovery(), watcherIgnoreGlobs() and scanDirectory call globs() unconditionally.
- Why: globs() is a named helper but it performs the expansion itself and returns the globs, not a decision for other code to act on.
- Evidence: `export function globs(): string[] {`
- Rule: R4
- Your answer: 

## 4. Kilo-Org/kilocode#B9746: suggest **no** (lean; DeepSeek p=0.57)

- B: https://github.com/Kilo-Org/kilocode/pull/9746
- Repair action: when an 'always' approval is given (reply or saveAlwaysRules), the program auto-resolves other pending permission requests whose patterns are all allowed by the approved ruleset and not vetoed, now across sibling sessions
- Decision path: reply returns early for 'once'/'reject' and config-protected requests, then calls drainCovered unconditionally; drainCovered (src/kilocode/permission/drain.ts, read via gh api) skips `exclude` and ConfigProtection.isRequest entries, evaluates each pattern against entry.ruleset/approved and hardRuleset, and resolves only when all are allow.
- Why: Permission.evaluate and ConfigProtection.isRequest are small helpers inside drainCovered's inline condition; the rule B moved lives in drainCovered, which also acts.
- Evidence: `const rule = Permission.evaluate(entry.info.permission, pattern, entry.ruleset, approved)`
- Rule: R4; prompt 'small helpers' rule
- Your answer: 

## 5. OpenHands/OpenHands#B10528: suggest **no** (lean; DeepSeek p=0.57)

- B: https://github.com/OpenHands/OpenHands/pull/10528
- Repair action: when a repo-root file is a recognized third-party instruction file (.cursorrules, now also AGENTS.md/AGENT.md variants), the program collects it and loads it as a RepoMicroagent with a fixed name instead of parsing frontmatter
- Decision path: load_microagents_from_dir collects repo-root special files only if they exist; BaseMicroagent.load calls _handle_third_party, which looks up path.name.lower() in PATH_TO_THIRD_PARTY_MICROAGENT_NAME and builds the RepoMicroagent if found; load returns it when not None.
- Why: _handle_third_party both performs the lookup and constructs the RepoMicroagent, so it checks and acts; it is not a helper that only returns a decision.
- Evidence: `if microagent_name is not None:
            return RepoMicroagent(`
- Rule: R4
- Your answer: 

## 6. OpenHands/OpenHands#B17736: suggest **no** (lean; DeepSeek p=0.32)

- B: https://github.com/OpenHands/OpenHands/pull/17736
- Repair action: when a canvas extension install (now also refresh) mutation fails, the program shows an error toast with the server's detail if the error has an API response body, otherwise the shared transport wording or fallback
- Decision path: The mutation's onError fires on failure and calls displayInstallError, which tests `getApiErrorBody(error)` inline and calls displayErrorToast with the chosen message.
- Why: displayInstallError both tests the error body and displays the toast (checks and acts); getApiErrorBody is a small helper inside its inline condition.
- Evidence: `function displayInstallError(error: unknown, fallback: string) {
  displayErrorToast(
    getApiErrorBody(error)`
- Rule: R4
- Your answer: 

## 7. OpenHands/OpenHands#B18834: suggest **yes** (lean; DeepSeek p=0.62)

- B: https://github.com/OpenHands/OpenHands/pull/18834
- Repair action: when launching a conversation, the program attaches catalog skills to agent_launch_additions.skills: the skill the opening message invokes and, after B, for ACP profiles every enabled catalog skill
- Decision path: buildStartConversationRequest filters buildBundledSkills() inline with `skill.name === invokedSkillName || (options.agentProfileKind === "acp" && isEnabled(skill.name))`, where invokedSkillName comes from findInvokedCatalogSkill(query) and isEnabled from buildSkillEnablementFilter(...); the wrapper resolves skillEnablement only for ACP profiles.
- Why: Which skills qualify is computed by named helpers (findInvokedCatalogSkill returns the invoked skill, buildSkillEnablementFilter returns the isEnabled predicate) whose results the inline filter uses.
- Evidence: `const isEnabled = buildSkillEnablementFilter(
    options.skillEnablement ?? toSkillEnablement(options.settings),`
- Rule: prompt predicate-helper definition; R4
- Your answer: 

## 8. OpenHands/OpenHands#B19186: suggest **yes** (lean; DeepSeek p=0.45)

- B: https://github.com/OpenHands/OpenHands/pull/19186
- Repair action: when a cloud conversation's sandbox is PAUSED (after B, also when a new message is being sent or retried), the program resumes the sandbox via resumeCloudSandbox, retrying transient failures
- Decision path: The hook computes resumeKey inline only for backendKind === "cloud", not backendChanged, isFetched and sandbox_status === "PAUSED"; the effect skips when consumeCloudAutoResumeSuppression(conversationId) is true or the previous attempt is pending/has no new sending message; the mutation guards on activeResumeKeyRef and retries via retryTransientRequest(failureCount, error).
- Why: Named helpers return parts of the decision that the hook acts on: consumeCloudAutoResumeSuppression excludes intentional pauses and retryTransientRequest decides whether a failed resume is retried.
- Evidence: `if (consumeCloudAutoResumeSuppression(conversationId)) {`
- Rule: prompt predicate-helper definition; R6
- Your answer: 

## 9. OpenHands/OpenHands#B20021: suggest **no** (lean; DeepSeek p=0.32)

- B: https://github.com/OpenHands/OpenHands/pull/20021
- Repair action: when a Local conversation's origin serves an editor and the runtime is ready or (after B) the conversation is paused, the program runs the /vscode/status capability probe and gates the VS Code URL query on it
- Decision path: Inline in useUnifiedVSCodeUrl: statusQuery enabled when `!isCloud && originServesEditor && canQueryLocalEditor && !!conversationId`, with canQueryLocalEditor = runtimeIsReady || isExecutionPaused(execution_status); localQuery additionally needs editorIsAvailable.
- Why: The rule B changed is the inline enabled condition in the hook; isExecutionPaused and useRuntimeIsReady are small helpers inside that inline condition.
- Evidence: `const canQueryLocalEditor =
    runtimeIsReady || isExecutionPaused(conversation?.execution_status);`
- Rule: prompt 'small helpers' rule
- Your answer: 

## 10. QwenLM/qwen-code#B10007: suggest **yes** (lean; DeepSeek p=0.37)

- B: https://github.com/QwenLM/qwen-code/pull/10007
- Repair action: when an untracked file (or workspace artifact) is opened, the program refuses to follow a symlink, using O_NOFOLLOW or, where it is missing, an lstat/open/fstat identity check, and for diff reads falls back to a plain open only when identity is unverifiable (inode 0)
- Decision path: openNoFollow tests `typeof noFollowFlag === 'number'`, else refuses symlinks and runs assertSameIdentity (hasVerifiableInode, dev/ino), which throws ELOOP or EUNVERIFIABLE; openUntrackedForDiffRead catches and falls back to open(absPath) only if isUnverifiableIdentityError(error); callers gate on lstat(...).isFile() first.
- Why: isUnverifiableIdentityError (and hasVerifiableInode) are named predicates returning the decision, which the fallback site tests in its own if.
- Evidence: `export function isUnverifiableIdentityError(error: unknown): boolean {`
- Rule: prompt predicate-helper definition
- Your answer: 

## 11. QwenLM/qwen-code#B10032: suggest **no** (lean; DeepSeek p=0.3)

- B: https://github.com/QwenLM/qwen-code/pull/10032
- Repair action: When a branch title is picked, the program skips numeric suffixes whose titles are already taken (at G+ also by archived sessions) so no two sessions share a display name.
- Decision path: findSessionTitlesByPrefix (now scanning active and archived via findSessionTitlesByPrefixInState) returns the taken titles that computeUniqueBranchTitle (not shown) checks; B's new retitleIfCollidesWithActive calls computeUniqueBranchTitle only when the unarchived title is held by an active session.
- Why: findSessionTitlesByPrefix returns the list of taken titles (data the suffix picker uses), not a decision on whether or which way the repair applies.
- Evidence: `return [...new Set([...active, ...archived])];`
- Rule: prompt (helper that only computes a value is not a predicate); R4
- Your answer: 

## 12. QwenLM/qwen-code#B12500: suggest **yes** (lean; DeepSeek p=0.8)

- B: https://github.com/QwenLM/qwen-code/pull/12500
- Repair action: when the optional Streamable HTTP GET SSE probe is rejected with a listed status, the program rewrites the response to the SDK's 405 'unsupported' sentinel so the client continues POST-only (B added 422 and 501 to the status set)
- Decision path: In the createStreamableHttpCompatibilityFetch wrapper: `if (!isStreamableHttpGetSseRequest(effectiveInit) || !STREAMABLE_HTTP_GET_SSE_FALLBACK_STATUSES.has(response.status)) return response;` and then the rewrite (usage lines fetched with gh api at B's merge commit; cut from the input).
- Why: The named predicate isStreamableHttpGetSseRequest decides on its own whether the request is the optional GET SSE probe (method, Last-Event-ID, Accept), excluding POST and resumption requests.
- Evidence: `function isStreamableHttpGetSseRequest(init?: RequestInit): boolean {`
- Rule: taxonomy def 3, R6
- Your answer: 

## 13. QwenLM/qwen-code#B12773: suggest **no** (lean; DeepSeek p=0.27)

- B: https://github.com/QwenLM/qwen-code/pull/12773
- Repair action: When a picked model row carries a base URL, the program persists the auxiliary model selector with the \0baseUrl endpoint suffix so the exact provider endpoint is pinned (at G+ also for fast and compaction models).
- Decision path: encodeAuxModelSelector tests selected.includes('::'), parses the key and appends the suffix when parsed.baseUrl is present; handleSelect calls it under if (isFastModelMode) / isVisionModelMode / compaction / image branches (fast and compaction call sites added by B).
- Why: encodeAuxModelSelector both checks and builds the selector; parseModelSelectionKey only parses a value, so no helper returns a decision for other code.
- Evidence: `return parsed.baseUrl ? `${selector}\0${parsed.baseUrl}` : selector;`
- Rule: R4
- Your answer: 

## 14. QwenLM/qwen-code#B13626: suggest **no** (lean; DeepSeek p=0.38)

- B: https://github.com/QwenLM/qwen-code/pull/13626
- Repair action: when a main-branch CI run fails on attempt 1 and every failed job's annotations match INFRA_FAILURE_SIGNATURES (now including 'failed to be acquired'), the workflow reruns the failed jobs once instead of filing an autofix issue
- Decision path: The 'Detect infrastructure-only failures' step checks RUN_ATTEMPT == '1', greps each failed job's annotations against INFRA_FAILURE_SIGNATURES, and sets infra_only=true only if all match; the rerun_infra job runs on `if: needs.analyze.outputs.infra_only == 'true'`.
- Why: The decision is an inline workflow step that hands a job output to the rerun job (upstream passing) reading a signature list (declarative); no named helper function computes it.
- Evidence: `if grep -qiE "${INFRA_FAILURE_SIGNATURES}" <<< "${annotations}"; then`
- Rule: R7; R12
- Your answer: 

## 15. QwenLM/qwen-code#B14292: suggest **yes** (lean; DeepSeek p=0.77)

- B: https://github.com/QwenLM/qwen-code/pull/14292
- Repair action: when a built-in tool writes a workspace file, the program builds a workspace artifact candidate for it; B replaces A's extension whitelist (skip) with an updateOnly candidate for non-artifact-like files or record_as_artifact=false
- Decision path: resolveRecordedWorkspaceFile returns null when recording is disabled, the path cannot be made workspace-canonical, or it has a skipped directory; buildWorkspaceArtifactCandidate returns null on that or on safety checks, then sets updateOnly when the ARTIFACT_KIND_BY_EXTENSION lookup misses or options.recordAsArtifact === false (passed from write_file).
- Why: resolveRecordedWorkspaceFile (and pathHasSkippedDirectoryComponent) decide, by returning null or not, whether a candidate is built; the builder acts on that result.
- Evidence: `const recorded = resolveRecordedWorkspaceFile(config, filePath); if (!recorded) { return null; }`
- Rule: R4, taxonomy def 3
- Your answer: 

## 16. QwenLM/qwen-code#B15008: suggest **yes** (lean; DeepSeek p=0.52)

- B: https://github.com/QwenLM/qwen-code/pull/15008
- Repair action: when a spawned vendored binary entry (ripgrep, after B also qwen-landlock-run) in the packed CLI tarball is missing or lacks all three exec bits, the release gate throws and exits 1 instead of letting the publish proceed
- Decision path: checkReleaseTarballExecBits tests each expected entry inline (`mode === undefined` or `(mode & 0o111) !== 0o111`); the expected set comes from expectedSpawnedEntries, which walks SPAWNED_VENDORED_BINARIES platform directories and applies each spec's skip predicate; main catches the throw and sets exit 1.
- Why: expectedSpawnedEntries, which B rewrote, is a separate helper that returns which entries must be checked (applying the per-binary skip predicates), and the gate acts on that list.
- Evidence: `for (const platform of platforms) {
      if (!platform.isDirectory() || spec.skip(platform.name)) continue;`
- Rule: prompt 'rule B changed lives in a helper'; R4
- Your answer: 

## 17. QwenLM/qwen-code#B16060: suggest **no** (lean; DeepSeek p=0.5)

- B: https://github.com/QwenLM/qwen-code/pull/16060
- Repair action: when the Linux installer smoke test runs for a required installer kind (AppImage/deb by default, rpm when requested), the program extracts that installer and verifies its bundled runtime (and the rpm dependency/glibc contract)
- Decision path: The workflow step adds `--require rpm --expect-glibc` when `matrix.rpm == 'true'`; parseInstallerArgs builds the required list (default appImage,deb); findLinuxInstallers resolves exactly one file per required kind; main calls smokeInstaller only `if (installer)`, and smokeInstaller branches on type (rpm adds verifyRpmDependencies).
- Why: parseInstallerArgs and findLinuxInstallers parse options and resolve files; they convert values used by the smoke run rather than return a decision for other code.
- Evidence: `const selected = required.length ? required : ['appImage', 'deb'];`
- Rule: prompt 'helper that only converts or resolves' exclusion
- Your answer: 

## 18. QwenLM/qwen-code#B17031: suggest **no** (lean; DeepSeek p=0.27)

- B: https://github.com/QwenLM/qwen-code/pull/17031
- Repair action: when an assistant turn in history contains thinking blocks with a missing or empty signature (after B also on native Anthropic), the program drops those blocks from completed turns and throws locally for an active tool-use loop
- Decision path: The generator computes dropUnsignedAssistantThinking = (!isDeepSeek && isNativeAnthropic) || demoteForeignThoughtToText and passes it as an option; the converter runs dropUnsignedThinkingFromAssistantMessages only if the option is set; inside, role, isUnsignedThinking and the activeToolUseTurns scan decide drop vs throw.
- Why: The rule B changed is the inline expression in the generator; isAnthropicNativeBaseUrl, modelSupportsAdaptiveThinking and isUnsignedThinking are small helpers inside inline conditions.
- Evidence: `const dropUnsignedAssistantThinking =
      (!isDeepSeek && isNativeAnthropic) || demoteForeignThoughtToText;`
- Rule: prompt 'small helpers' rule
- Your answer: 

## 19. QwenLM/qwen-code#B17042: suggest **no** (lean; DeepSeek p=0.27)

- B: https://github.com/QwenLM/qwen-code/pull/17042
- Repair action: when a segment's trailing CR is the whole redirection target (now also after the `>|`/`N>|` clobber spellings), the program keeps the CR as the filename instead of trimming it as a CRLF line ending
- Decision path: The split loop that builds segments tests the named regex CR_IS_WHOLE_REDIRECT_TARGET inline (operator === '\n' && !CR_IS_WHOLE_REDIRECT_TARGET.test(raw)) and only then strips the CR; B changed the regex's operator list.
- Why: The rule is a regex constant read inline, not a separately named function that returns a decision.
- Evidence: `const CR_IS_WHOLE_REDIRECT_TARGET = /(^|[ \t])(?:<<-?|[12]?>\||1>>|1>|>>|>|2>>|2>|&>>|&>|<)\r$/;`
- Rule: R4, taxonomy 3
- Your answer: 

## 20. QwenLM/qwen-code#B17122: suggest **no** (lean; DeepSeek p=0.33)

- B: https://github.com/QwenLM/qwen-code/pull/17122
- Repair action: when a todo_list result display is marked unchanged (after B also when it arrives as a JSON string), the program ignores it by returning null from todo snapshot extraction
- Decision path: extractTodosFromResultDisplay parses string input, requires type === 'todo_list' with a todos array, and returns null when `record['unchanged'] === true`.
- Why: The function itself performs the repair as named (returning null so the snapshot is ignored) rather than returning a decision for a separate action site.
- Evidence: `if (record['unchanged'] === true) return null;
  return record['todos'] as TodoItem[];`
- Rule: R4
- Your answer: 

## 21. QwenLM/qwen-code#B17698: suggest **yes** (lean; DeepSeek p=0.53)

- B: https://github.com/QwenLM/qwen-code/pull/17698
- Repair action: when the selected ripgrep fails the health check, the program resolves the alternative ripgrep (after B in both directions: system to bundled or bundled to system), verifies it and caches it for the session
- Decision path: resolveHealthyRipgrep catches the throw from ensureRipgrepHealthy (exit code and probe output), rethrows `if (!useBuiltin)`, picks the fallback by selection.mode, rethrows if no fallback resolves or it is unhealthy too.
- Why: ensureRipgrepHealthy, which B changed, is a separate helper that decides health (code === 0 and probe match) and signals it by throwing; resolveHealthyRipgrep acts on that result.
- Evidence: `working =
      code === 0 &&
      (system ? hasProbeMatch(stdout) : stdout.startsWith('ripgrep'));`
- Rule: prompt predicate-helper definition
- Your answer: 

## 22. QwenLM/qwen-code#B18616: suggest **yes** (lean; DeepSeek p=0.78)

- B: https://github.com/QwenLM/qwen-code/pull/18616
- Repair action: when a tool payload is canonical JSON (now also when it carries an explicit language, e.g. exec source) and fits the Markdown budget, the program renders it as a highlighted fenced code block instead of plain text
- Decision path: ToolPayloadBlock tests `(payload.json || payload.language !== undefined) && shown.length <= MAX_MARKDOWN_READ_CHARS`; GenericToolDetails builds the payload with language 'javascript' when getExecSource(tool) returns source (toolName === 'exec' and non-empty source).
- Why: The new situation is decided by getExecSource, which returns the source only for exec calls and undefined otherwise.
- Evidence: `if (tool.toolName.toLowerCase() !== 'exec') return undefined;`
- Rule: taxonomy 3, R4
- Your answer: 

## 23. QwenLM/qwen-code#B18672: suggest **no** (lean; DeepSeek p=0.2)

- B: https://github.com/QwenLM/qwen-code/pull/18672
- Repair action: when history browsing starts and later returns to the draft, the program remembers and restores the draft's composer tags (now per history kind, including shell mode) and discards them on a fresh panel recall
- Decision path: Arrow handlers call rememberHistoryDraftTags on navigate-up and call restoreHistoryDraftTags under `if (returningToShellDraft)` / `if (returningToPromptDraft)`; the helpers pick the kind from shellModeRef and skip when the stored tags are null; restoreSelectedHistoryMatch clears the current kind's tags.
- Why: The helpers perform the remember/restore themselves; none returns a decision for other code to act on.
- Evidence: `const restoreHistoryDraftTags = useCallback(() => {`
- Rule: R4
- Your answer: 

## 24. QwenLM/qwen-code#B19512: suggest **yes** (lean; DeepSeek p=0.53)

- B: https://github.com/QwenLM/qwen-code/pull/19512
- Repair action: when microcompaction selects a compactable tool result or media part for clearing (after B also when replaying recorded edits on session resume), the program replaces it with a cleared placeholder or strips nested media
- Decision path: microcompactHistory fires on the time trigger (evaluateTimeBasedTrigger: settings minutes vs gap) or the size trigger (tool-result chars vs settings threshold), then per part checks clearMap kind, isAlreadyCleared, COMPACTABLE_TOOLS, isErrorResponse and the persisted-stub test before clearPart; replayMicrocompactionEdits applies recorded edits by source key and occurrence.
- Why: Named helpers return parts of the decision that the clearing code acts on, e.g. evaluateTimeBasedTrigger returns whether the idle trigger fires and getClearableToolOutput/isAlreadyCleared classify parts.
- Evidence: `export function evaluateTimeBasedTrigger(
  lastApiCompletionTimestamp: number | null,
  settings: ClearContextOnIdleSettings,`
- Rule: prompt predicate-helper definition
- Your answer: 

## 25. QwenLM/qwen-code#B2368: suggest **no** (lean; DeepSeek p=0.6)

- B: https://github.com/QwenLM/qwen-code/pull/2368
- Repair action: when /memory show --project or --global is run, the program reads the configured context memory filenames (after B all of them) instead of a hard-coded QWEN.md, showing those that exist and are non-empty
- Decision path: No real runtime condition: each subcommand calls findAllExistingMemoryFiles, which loops over getAllGeminiMdFilenames(), skips files whose read throws, and keeps non-empty contents.
- Why: getAllGeminiMdFilenames only resolves the configured names, and findAllExistingMemoryFiles performs the reads itself.
- Evidence: `for (const filename of getAllGeminiMdFilenames()) {`
- Rule: prompt 'helper that only converts or resolves' exclusion
- Your answer: 

## 26. QwenLM/qwen-code#B3707: suggest **yes** (lean; DeepSeek p=0.78)

- B: https://github.com/QwenLM/qwen-code/pull/3707
- Repair action: when a subagent's model selector is not 'inherit' (or an in-process spawn supplies authOverrides.authType), the program builds a dedicated per-agent ContentGenerator view so the subagent uses the selected model/provider without changing the parent Config
- Decision path: buildRuntimeContentGeneratorView calls parseSubagentModelSelection(config.model) and returns undefined `if (selection.inherits)`, otherwise creates the view; createPerAgentConfig builds it only `if (authOverrides?.authType)`.
- Why: parseSubagentModelSelection returns whether the selector inherits (and which auth/model), and the action site tests that result in its own if.
- Evidence: `const selection = parseSubagentModelSelection(config.model);
    if (selection.inherits) {
      return undefined;`
- Rule: prompt predicate-helper definition
- Your answer: 

## 27. QwenLM/qwen-code#B3735: suggest **yes** (lean; DeepSeek p=0.33)

- B: https://github.com/QwenLM/qwen-code/pull/3735
- Repair action: when a chat's prompt token count exceeds the compression threshold (and no prior failed attempt, unless forced), the program summarizes the older history into a compressed summary (now per chat, including subagents)
- Decision path: ChatCompressionService.compress gates inline on threshold, hasFailedCompressionAttempt/force and originalTokenCount vs threshold*contextLimit (all passed via opts), then on findCompressSplitPoint's result (empty compress slice or tiny fraction gives NOOP); findCompressSplitPoint's role/functionCall checks (B added the in-flight fallback) decide whether a split exists.
- Why: findCompressSplitPoint returns the split, and a zero split makes compress skip; B changed its fallback for in-flight function calls.
- Evidence: `if (!hasFunctionCall(lastContent)) return contents.length;
    return splitPointRetainingTrailingPairs(contents, retainCount);`
- Rule: taxonomy 3
- Your answer: 

## 28. QwenLM/qwen-code#B3771: suggest **yes** (lean; DeepSeek p=0.78)

- B: https://github.com/QwenLM/qwen-code/pull/3771
- Repair action: when several subagents are shown, the program gives keyboard focus to only one (pending confirmation lock first, now falling back to the first running subagent) instead of all
- Decision path: ToolGroupMessage computes keyboardFocusedSubagentCallId (focus lock ?? first running subagent via isRunningAgent) and isSubagentFocused inline, then passes isFocused to ToolMessage/AgentExecutionDisplay which activates keyboard handling.
- Why: B added isRunningAgent, a predicate that selects the running subagent that newly receives focus.
- Evidence: `toolCalls.find((tc) => isRunningAgent(tc.resultDisplay))?.callId ?? null,`
- Rule: taxonomy 3
- Your answer: 

## 29. QwenLM/qwen-code#B4124: suggest **no** (lean; DeepSeek p=0.43)

- B: https://github.com/QwenLM/qwen-code/pull/4124
- Repair action: when resolving the OpenAI log directory, the program resolves the default or a relative custom directory against the provided working directory instead of process.cwd(), falling back to process.cwd() when none is given
- Decision path: resolveOpenAILogDir (extracted by B and reused by the session paths command) uses `cwd || process.cwd()`, returns the default when !customLogDir, expands '~', and resolves relative paths against baseCwd.
- Why: resolveOpenAILogDir performs the resolution and returns the path; it is not a helper returning a decision for other code.
- Evidence: `export function resolveOpenAILogDir(
  customLogDir?: string,
  cwd?: string,
): string {`
- Rule: R4
- Your answer: 

## 30. QwenLM/qwen-code#B4893: suggest **yes** (lean; DeepSeek p=0.53)

- B: https://github.com/QwenLM/qwen-code/pull/4893
- Repair action: when the idle-time trigger fires (or the caller forces it, as /compress-fast now does), the program clears old compactable tool results and media parts from history while keeping the most recent N
- Decision path: In microcompactHistory: `opts?.force ? {gapMs:0} : evaluateTimeBasedTrigger(lastApiCompletionTimestamp, settings)` then `if (!trigger) return`; compressFast passes `{force:true}`. evaluateTimeBasedTrigger (separate helper, body not shown) decides the idle-gap case.
- Why: The time-based decision is computed by the named helper evaluateTimeBasedTrigger, whose result the action function tests in its own if; B kept it on the non-forced path.
- Evidence: `: evaluateTimeBasedTrigger(lastApiCompletionTimestamp, settings);
  if (!trigger) {`
- Rule: R4, R5, prompt location rules
- Your answer: 

## 31. QwenLM/qwen-code#B4909: suggest **yes** (lean; DeepSeek p=0.77)

- B: https://github.com/QwenLM/qwen-code/pull/4909
- Repair action: when an extracted extension archive has no supported manifest at its root but a single top-level directory that holds one, the program flattens it by moving that directory's files up and removing the directory
- Decision path: flattenSingleExtensionDirectory checks root manifest, entry count <= 2, a lone directory, and the manifest inside it (via hasSupportedExtensionSourceManifest over SUPPORTED_EXTENSION_MANIFESTS), then a collision check; extractArchiveFile calls it after isSupportedArchivePath, and checkForExtensionUpdate calls extractArchiveFile only when isSupportedArchivePath(source).
- Why: hasSupportedExtensionSourceManifest is a separate boolean helper whose result the flatten function tests twice to decide.
- Evidence: `if (!hasSupportedExtensionSourceManifest(rootPath)) {`
- Rule: R4
- Your answer: 

## 32. QwenLM/qwen-code#B4971: suggest **yes** (lean; DeepSeek p=0.55)

- B: https://github.com/QwenLM/qwen-code/pull/4971
- Repair action: when a tool result display is oversized, the program truncates it to a bounded preview (now for every display kind, for recording and in-memory history), instead of keeping the full content
- Decision path: sanitizeToolCallResultForRecording tests isFileDiffDisplay(...), else calls compactToolResultDisplayForRecording, which dispatches on type predicates (isAgentResultDisplay, isAnsiOutputDisplay, ...); the compaction functions then compare lengths with MAX_RETAINED_* limits inline (compactString, compactFileDiff, compactAnsiOutput).
- Why: Named predicate helpers (isFileDiffDisplay, isAgentResultDisplay, isTodoResultDisplay ...) return booleans that decide which display kinds are compacted, and the action sites test them in their own if.
- Evidence: `if (isFileDiffDisplay(resultDisplay)) {
    return compactFileDiff(resultDisplay, purpose) as T;`
- Rule: R4, taxonomy def 3
- Your answer: 

## 33. QwenLM/qwen-code#B5505: suggest **yes** (lean; DeepSeek p=0.77)

- B: https://github.com/QwenLM/qwen-code/pull/5505
- Repair action: when a model ID matches a modality pattern (e.g. /^kimi-k2\./), the program assigns that family's default input modalities (image and video) instead of text-only
- Decision path: The situations are the entries of the MODALITY_PATTERNS table, which B widened (kimi-k2.5 -> kimi-k2.); a lookup function (body not shown) returns the first matching entry's modalities, which the model registry assigns.
- Why: A separate function returns the default modalities for the model name (which way the repair goes), and other code applies them.
- Evidence: `Return the default input modalities for a model based on its name.`
- Rule: taxonomy 3, R4, R5
- Your answer: 

## 34. QwenLM/qwen-code#B5892: suggest **yes** (lean; DeepSeek p=0.73)

- B: https://github.com/QwenLM/qwen-code/pull/5892
- Repair action: on Windows, when a PTY shell is torn down (exit cleanup, cancel, and now normal completion or post-promote settle while the shell is still alive), the program kills the shell process (tree) with taskkill
- Decision path: getCleanupStrategy picks windowsStrategy by `os.platform() === 'win32'`; the finalizer and firePostSettle check `os.platform() === 'win32' && ShellExecutionService.isPtyActive(pid)` (process.kill(pid,0) liveness) and call windowsKillPid(pid, tree) where tree = cancelKillDispatched; performCancelKill checks `!ptyProcess.pid || exited` and win32.
- Why: The new reap call sites test the named predicate ShellExecutionService.isPtyActive (liveness check), and getCleanupStrategy returns which strategy applies; both are helpers returning the decision.
- Evidence: `os.platform() === 'win32' &&
            ShellExecutionService.isPtyActive(ptyProcess.pid)`
- Rule: R4, taxonomy def 3; isPtyActive body checked via gh api (K1)
- Your answer: 

## 35. QwenLM/qwen-code#B6114: suggest **no** (lean; DeepSeek p=0.63)

- B: https://github.com/QwenLM/qwen-code/pull/6114
- Repair action: when a cancel is requested for an active prompt, the program cancels the session and, only if the turn is still current, undelivered and the cancel succeeded, marks it cancelled, stops streaming and emits a cancellation event (otherwise reports failure)
- Decision path: B moved the checks into requestActivePromptCancellation, which tests `!active`, `active.deliveryStarted`, and after the await `!cancelSucceeded || active.deliveryStarted || (turnEnded && !active.cancelled)` and then performs the cancel itself; /cancel and adapter stop buttons call it.
- Why: requestActivePromptCancellation both checks and performs the cancellation, and the caller-side helpers (isAuthorizedForSharedSession, findActiveSessionId) were not changed by B and do not decide the repaired situations.
- Evidence: `active.cancelled = true;
        this.stopActiveStreaming(active, sessionId, reason);`
- Rule: R4, R6
- Your answer: 

## 36. QwenLM/qwen-code#B6370: suggest **yes** (lean; DeepSeek p=0.25)

- B: https://github.com/QwenLM/qwen-code/pull/6370
- Repair action: when an ACP read is rejected as outside the workspace (or symlink escape) and the path is under an allowed local read root (now also /tmp and env-listed roots), the program falls back to a local file read
- Decision path: AcpFileSystemService.readTextFile (gh) catches the ACP error, tests isLocalReadFallbackErrorKind(errorKind) and getLocalReadFallbackPath (real path under one of options.localReadRoots), then calls this.fallback.readTextFile; the roots list is built by buildAcpLocalReadRoots and passed in at setup.
- Why: isLocalReadFallbackErrorKind and getLocalReadFallbackPath return the decision that readTextFile tests.
- Evidence: `const fallbackPath = shouldTryLocalReadFallback
        ? await this.getLocalReadFallbackPath(params.path)`
- Rule: K1, taxonomy 3
- Your answer: 

## 37. QwenLM/qwen-code#B7548: suggest **yes** (lean; DeepSeek p=0.7)

- B: https://github.com/QwenLM/qwen-code/pull/7548
- Repair action: when a numeric SDK limit option (max_session_turns, and now max_tool_calls and max_subagent_depth) is not a real integer or is out of range, the program rejects the options with a ValidationError
- Decision path: In validate_query_options, each option has an inline `if option is not None and (not _is_int(option) or <range test>)` that raises; the integer part of A's rule was extracted into the helper `_is_int`, which B's new checks reuse.
- Why: B moved A's integer rule (isinstance int and not bool) into the named predicate _is_int and reused it at the new checks; validate_query_options tests its result and raises.
- Evidence: `def _is_int(value: object) -> bool:
    return isinstance(value, int) and not isinstance(value, bool)`
- Rule: prompt location rule (rule B changed lives in a helper), R4
- Your answer: 

## 38. QwenLM/qwen-code#B7651: suggest **yes** (lean; DeepSeek p=0.6)

- B: https://github.com/QwenLM/qwen-code/pull/7651
- Repair action: when the estimated always-loaded context (context files plus, after B, the auto-memory section) exceeds 15% of the active model's context window, the program adds an oversized-context warning to Config.getWarnings()
- Decision path: buildMemoryContextWarning reads contextWindowSize from the content-generator/models config (or tokenLimit of the model), compares the estimated tokens with contextWindowSize * MEMORY_CONTEXT_WARNING_RATIO and returns the warning or undefined; getWarnings appends whatever it returns (B widened its input).
- Why: buildMemoryContextWarning computes whether the warning applies and returns it (or undefined) for getWarnings to add.
- Evidence: `if (estimatedTokens <= thresholdTokens) { return undefined; }`
- Rule: taxonomy 3, R4
- Your answer: 

## 39. QwenLM/qwen-code#B8536: suggest **no** (lean; DeepSeek p=0.53)

- B: https://github.com/QwenLM/qwen-code/pull/8536
- Repair action: when a DashScope request forces tool_choice=required while thinking is enabled, the program deletes tool_choice (B now gates the enable_thinking clause to qwen-family wire models)
- Decision path: Inline in the pipeline request builder: `isDashScope && typed['tool_choice'] === 'required' && (thinkingMandatory || (isQwenFamilyWireModel(model) && (typed['enable_thinking'] === true || reasoning_effort string not 'none')))`; thinkingMandatory = requiresThinking(model) (requiredThinkingModels.has or config flag).
- Why: The rule B changed is written inline in the function that deletes tool_choice; isQwenFamilyWireModel and requiresThinking only supply parts of that inline condition.
- Evidence: `(isQwenFamilyWireModel(model) &&
          (typed['enable_thinking'] === true ||`
- Rule: prompt location rule (small helpers inside inline condition do not add predicate helper)
- Your answer: 

## 40. QwenLM/qwen-code#B9272: suggest **no** (lean; DeepSeek p=0.3)

- B: https://github.com/QwenLM/qwen-code/pull/9272
- Repair action: when an auditor's return fails a certification bar (lead contradicts, clause restates the all-clear, clause contradicts, names no walk, too thin, findings unread), the program classifies it unknown instead of dry so the chunk stays under audit
- Decision path: classifyReturn checks rec.returned, a filed finding, tool-call counts, territory read, receipt match and standalone form, then B's split polarity bars (NEGATION_MARKER_RE, CLAUSE_CORE_RE) inline, namesTheWalk/substantiveClause helpers, and the findingsRead argument.
- Why: B inlined the old contradictsThePhrase helper; the bars B changed are written inline in classifyReturn, which performs the unknown classification itself; namesTheWalk is an unchanged small part.
- Evidence: `if (CLAUSE_CORE_RE.test(judgedClause))
    return unknown('receipt clause restates the all-clear');`
- Rule: R4
- Your answer: 

## 41. QwenLM/qwen-code#B9930: suggest **no** (lean; DeepSeek p=0.48)

- B: https://github.com/QwenLM/qwen-code/pull/9930
- Repair action: when a session-scoped ext method is called with a session id (a live session, or now any well-formed id), the program runs it inside that session's async logging context so debug logs go to the right session file
- Decision path: Inline in extMethod: `typeof sessionId === 'string' && sessionId.length > 0 && this.isSessionScopedExtMethod(method) && (session !== undefined || SESSION_ID_RE.test(sessionId))` then sessionIdContext.run(...); session = this.sessions.get(sessionId).
- Why: The rule B changed is written inline in extMethod, which performs the context binding; isSessionScopedExtMethod is an unchanged small helper for one part of that condition.
- Evidence: `this.isSessionScopedExtMethod(method) &&
        (session !== undefined || SESSION_ID_RE.test(sessionId))`
- Rule: prompt location rule, R4
- Your answer: 

## 42. aaif-goose/goose#B10660: suggest **yes** (lean; DeepSeek p=0.67)

- B: https://github.com/aaif-goose/goose/pull/10660
- Repair action: when the first ACP prompt carrying the handoff context fails (send error, and now streamed error, cancel, refusal or dropped stream), the program resets handoff_context_sent so the next prompt resends the context
- Decision path: stream() gets claim.first_prompt from claim_handoff_context(messages) and passes it to HandoffContextClaimGuard::new as `pending`; rollback()/Drop reset the flag only `if self.pending`; the stream loop calls rollback on AcpUpdate::Error and on Complete with StopReason::Cancelled|Refusal, commit otherwise.
- Why: claim_handoff_context is a separate helper that returns the claim (first_prompt), and that returned value decides whether any rollback can happen.
- Evidence: `let claim = self.claim_handoff_context(messages);`
- Rule: taxonomy def 3, R5
- Your answer: 

## 43. aaif-goose/goose#B11339: suggest **no** (lean; DeepSeek p=0.63)

- B: https://github.com/aaif-goose/goose/pull/11339
- Repair action: when a default builtin extension is explicitly disabled in config, the program skips loading it at session start
- Decision path: selected_builtin_extensions checks `configured_enabled_state(config, builtin) != Some(false)` for builtins in the `defaults` list and pushes the rest; whether a builtin is in `defaults` (checked) or `explicit` (never checked) is decided upstream by AcpBuiltinSelection::from_requested, which `goose acp` run() now uses.
- Why: configured_enabled_state only looks up the config value and from_requested only builds the selection; the deciding comparison is in selected_builtin_extensions.
- Evidence: `configured_enabled_state(config, builtin) != Some(false)`
- Rule: R4; prompt: value-resolving helper is not a predicate
- Your answer: 

## 44. aaif-goose/goose#B12919: suggest **no** (lean; DeepSeek p=0.33)

- B: https://github.com/aaif-goose/goose/pull/12919
- Repair action: when a recipe/bot deep link arrives, the program delivers it to an existing regular chat window (getRegularWindows, now with a start-recipe IPC) instead of a standalone app window or always a new window, creating a window only when none exists
- Decision path: handleRecipeDeepLink: regularWindows = getRegularWindows(); target = focused regular window or regularWindows[0]; `if (targetWindow)` reuse and deliver (queued until react-ready), else createChat. Both the second-instance (non-darwin) and open-url handlers route bot/recipe hostnames to it.
- Why: getRegularWindows only returns the list of candidate windows; it does not return a decision, and the reuse-or-create check is written inline in handleRecipeDeepLink.
- Evidence: `const targetWindow = focused && regularWindows.includes(focused) ? focused : regularWindows[0];
  if (targetWindow) {`
- Rule: prompt (value-resolving helpers are not predicate helpers), R4
- Your answer: 

## 45. aaif-goose/goose#B12979: suggest **yes** (lean; DeepSeek p=0.63)

- B: https://github.com/aaif-goose/goose/pull/12979
- Repair action: when an OpenRouter model has no exact catalog row, the program uses the context length OpenRouter reports (B adds fallbacks through the base model after stripping a trailing :variant tag)
- Decision path: In OpenRouterProvider::get_context_limit's resolver closure: `if let Some((canonical, false)) = &canonical` returns the exact catalog limit; otherwise it looks up the live exact id, then the catalog base row, then the live base id; maybe_get_canonical_model_with_variant_fallback decides exact vs base fallback (only for provider == "openrouter") and strip_openrouter_variant splits the id at ':'.
- Why: B's new helper returns which way the lookup went (exact row or base fallback) and the closure branches on that flag.
- Evidence: `let canonical = maybe_get_canonical_model_with_variant_fallback(&self.name, model); ... if let Some((canonical, false)) = &canonical {`
- Rule: R4, taxonomy def 3
- Your answer: 

## 46. aaif-goose/goose#B13239: suggest **yes** (lean; DeepSeek p=0.33)

- B: https://github.com/aaif-goose/goose/pull/13239
- Repair action: when a LiteLLM model appears in the cached /model/info data, the program uses its reported capabilities (prompt caching, and now vision) instead of the fallback default
- Decision path: model_info(name) finds the model in the cached get_or_fetch_models() list; supports_cache_control returns its flag (else name heuristic) and stream applies breakpoints under `!prompt_cache_disabled() && supports_cache_control(...)`; for vision, stream checks `supports_vision.is_none()`, fills it from model_info, and passes the config to create_request.
- Why: supports_cache_control is a helper that returns the decision from the model_info lookup, and stream acts on it.
- Evidence: `if let Some(model_info) = self.model_info(&model.model_name).await {
            return model_info.supports_cache_control.unwrap_or(false);`
- Rule: R4, taxonomy def 3
- Your answer: 

## 47. aaif-goose/goose#B13487: suggest **no** (lean; DeepSeek p=0.58)

- B: https://github.com/aaif-goose/goose/pull/13487
- Repair action: when a provider has a catalog_provider_id, the program looks up the model's vision support in the catalog under that id (now shared by the provider registry and the SDK), instead of losing image support for renamed providers
- Decision path: normalize_model_config: `if let Some(catalog_provider_id) = self.catalog_provider_id.as_deref()` then with_provider_vision_support(name, Some(id)); the SDK's to_goose_model_config calls with_provider_vision_support(provider_name, declared.catalog_provider_id) directly, so the presence check moves into that function (model.rs, not shown).
- Why: No helper returns a decision; the with_*_vision_support builders perform the lookup and set the field themselves.
- Evidence: `model = model.with_declared_vision_support(&self.metadata.known_models);`
- Rule: R4
- Your answer: 

## 48. aaif-goose/goose#B5518: suggest **no** (lean; DeepSeek p=0.53)

- B: https://github.com/aaif-goose/goose/pull/5518
- Repair action: when an OpenAI provider request fails with a retryable error, the program retries it through ProviderRetry::with_retry (B adds it to complete, stream, model listing and embeddings)
- Decision path: Each call site wraps the request in self.with_retry(...) unconditionally; inside the closure, non-success status is mapped with map_http_error_to_provider_error and a JSON `error` field becomes ProviderError::Authentication; with_retry (retry.rs, not shown) decides retry by error kind.
- Why: No separate helper that returns a retry decision is shown or named; the code shown only classifies errors and calls with_retry.
- Evidence: `return Err(super::utils::map_http_error_to_provider_error(
                        status, None,`
- Rule: R5, R11
- Your answer: 

## 49. aaif-goose/goose#B5741: suggest **no** (lean; DeepSeek p=0.37)

- B: https://github.com/aaif-goose/goose/pull/5741
- Repair action: when stored OAuth credentials for an MCP server exist and still refresh, the program reuses them instead of redoing the browser OAuth flow, clearing them otherwise (B moves persistence into a CredentialStore installed on the AuthorizationManager so refreshed tokens are saved too)
- Decision path: oauth_flow installs GooseCredentialStore via set_credential_store, then `if auth_manager.initialize_from_store().await?` (store load returns None when the secret is missing) and `if auth_manager.refresh_token().await.is_ok()` decide reuse; otherwise credential_store.clear() and the full flow, ending with credential_store.save(...).
- Why: initialize_from_store loads state and reports success; it is a lookup result rather than a dedicated predicate, and the reuse/clear decision is written in oauth_flow.
- Evidence: `if auth_manager.initialize_from_store().await? {
        if auth_manager.refresh_token().await.is_ok() {`
- Rule: R4, R5
- Your answer: 

## 50. aaif-goose/goose#B6191: suggest **no** (lean; DeepSeek p=0.23)

- B: https://github.com/aaif-goose/goose/pull/6191
- Repair action: when a Gemini response text part carries a thought signature, the program treats it as thinking only if the response also has function calls, otherwise as regular text (streaming now skips signed text)
- Decision path: process_response_part_impl tests `part.get(THOUGHT_SIGNATURE_KEY)` and matches (signature, signed_text_handling); the mode is chosen upstream: process_response_part passes SkipSignedText, process_response_part_non_streaming picks SignedTextAsThinking vs SignedTextAsRegularText from has_function_calls (computed in response_to_message by scanning parts for functionCall).
- Why: process_response_part_impl both checks the signature/mode and builds the content, and the wrappers only choose and pass the mode, so no helper returns a decision for other code to act on.
- Evidence: `(Some(sig), SignedTextHandling::SignedTextAsThinking) => {
                Some(MessageContent::thinking(text.to_string(), sig.to_string()))`
- Rule: R4, R7
- Your answer: 

## 51. aaif-goose/goose#B6464: suggest **no** (lean; DeepSeek p=0.28)

- B: https://github.com/aaif-goose/goose/pull/6464
- Repair action: when a CLI session is resumed, the program reloads the extension configs saved in the session (falling back to enabled extensions) so recipe extensions return (B unifies this with new-session resolution and CLI-flag extensions in one load path)
- Decision path: build_session: `if session_config.resume` -> get_session(...).ok().and_then(EnabledExtensionsState::from_extension_data) -> saved extensions, else `unwrap_or_else(get_enabled_extensions)`; new sessions use resolve_extensions_for_new_session(recipe extensions); load_extensions is then called unconditionally.
- Why: from_extension_data and resolve_extensions_for_new_session resolve a value (saved state or a list); they do not return a decision that other code branches on.
- Evidence: `.and_then(|s| EnabledExtensionsState::from_extension_data(&s.extension_data))`
- Rule: R4, prompt (helpers that only resolve a value)
- Your answer: 

## 52. aaif-goose/goose#B8386: suggest **yes** (lean; DeepSeek p=0.7)

- B: https://github.com/aaif-goose/goose/pull/8386
- Repair action: when stored OAuth credentials exist, the program refreshes the token and reuses them instead of running the browser OAuth flow (B now does this proactively before the first connect, not only after a 401)
- Decision path: create_streamable_http_client: `if credential_store.load().await.is_ok_and(|c| c.is_some())` calls oauth_flow; otherwise after connect `if should_attempt_oauth_fallback(&client_res)` calls oauth_flow; inside oauth_flow `if auth_manager.initialize_from_store().await?` then `match auth_manager.refresh_token()` returns on Ok, else clears and falls back to browser auth.
- Why: The fallback path is gated by the named predicate should_attempt_oauth_fallback, and initialize_from_store returns whether stored credentials exist; oauth_flow acts on those results.
- Evidence: `if should_attempt_oauth_fallback(&client_res) {
        match oauth_flow(&uri.to_string(), &name.to_string()).await {`
- Rule: taxonomy def 3, R5, R6
- Your answer: 

## 53. anomalyco/opencode#B21964: suggest **no** (lean; DeepSeek p=0.53)

- B: https://github.com/anomalyco/opencode/pull/21964
- Repair action: when LSP reports error diagnostics after a write/edit/patch, the program limits them to 20 per file (and 5 other files in write) with an '... and N more' suffix
- Decision path: LSP.Diagnostic.report filters `severity === 1`, returns '' when none, slices to MAX_PER_FILE and adds the suffix when `more > 0`; write's loop skips other files once `projectDiagnosticsCount >= MAX_PROJECT_DIAGNOSTICS_FILES`; callers append only `if (block)`.
- Why: report both checks the error count and performs the truncation itself; it returns the formatted block, not a decision.
- Evidence: `const limited = errors.slice(0, MAX_PER_FILE)
      const more = errors.length - MAX_PER_FILE`
- Rule: R4
- Your answer: 

## 54. anomalyco/opencode#B33686: suggest **yes** (lean; DeepSeek p=0.37)

- B: https://github.com/anomalyco/opencode/pull/33686
- Repair action: when the permission ruleset denies a tool's permission everywhere, the program disables (hides) that tool; MCP resource tools map to the 'read' permission, and B adds list_mcp_resource_templates to that list
- Decision path: disabled(tools, ruleset) maps each tool to a permission via the edits/reads lists, finds the last matching rule, and returns the set of tools whose rule is `pattern === '*' && action === 'deny'`; callers hide the returned tools.
- Why: disabled() is a separately named helper that returns which tools are denied, and other code acts on that result.
- Evidence: `export function disabled(tools: string[], ruleset: PermissionV1.Ruleset): Set<string> {`
- Rule: R4, taxonomy def 3
- Your answer: 

## 55. anomalyco/opencode#B56669: suggest **no** (lean; DeepSeek p=0.43)

- B: https://github.com/anomalyco/opencode/pull/56669
- Repair action: when a Responses stream field arrives as null, the program treats it as absent (decodes it to undefined) instead of failing or passing null downstream; B extends this from namespace to most stream fields
- Decision path: The schema helper optionalNullish decodes with `Option.filter(Predicate.isNotNullish)`, turning null into absent; the StreamItem/TypedEvent schemas apply it to each field (A's inline `item.namespace ?? undefined` in resolveItem was removed).
- Why: Predicate.isNotNullish is a generic library predicate used inside the helper's own filter; no named helper returns a decision for other code to act on.
- Evidence: `Option.filter(Predicate.isNotNullish)`
- Rule: prompt location rule (small helpers inside condition)
- Your answer: 

## 56. anomalyco/opencode#B6420: suggest **no** (lean; DeepSeek p=0.23)

- B: https://github.com/anomalyco/opencode/pull/6420
- Repair action: when a SKILL.md matches the Claude skills glob under a .claude directory, the program loads it as a skill (B: .claude dirs walked up from the directory to the worktree, plus ~/.claude if it exists)
- Decision path: In Skill.state: Filesystem.up finds `.claude` dirs between Instance.directory and worktree; `if (await exists(globalClaude)) claudeDirs.push(globalClaude)`; CLAUDE_SKILL_GLOB ("skills/**/SKILL.md", changed by B) scanned in each dir; addSkill skips unparsable files.
- Why: Filesystem.up only resolves the list of .claude directories to scan; it returns values, not a decision.
- Evidence: `Filesystem.up({
        targets: [".claude"],`
- Rule: prompt (helpers that resolve values are not predicate helpers)
- Your answer: 

## 57. anomalyco/opencode#B65208: suggest **no** (lean; DeepSeek p=0.58)

- B: https://github.com/anomalyco/opencode/pull/65208
- Repair action: under full_codemode, the program keeps built-in tools out of Code Mode (as direct tools) for models that are not GPT/Claude; B removes this model condition so built-ins go into Code Mode for every model
- Decision path: At G+ modelTools always returns an empty direct set; Tool.snapshot places a tool in Code Mode when `codeModeEnabled && defaultCodeMode(tool) && !keepDirect?.has(name)`, where keepDirect comes from options.tools passed by SessionContext and defaultCodeMode reads the registration option codemode set from the full_codemode flag (snapshot code read via gh pr diff of A, K1).
- Why: The model predicate (strongModel/isAnthropic) that decided direct placement was deleted by B; modelTools now returns a constant empty direct set, so no helper decides placement.
- Evidence: `return { hidden, direct: new Set<string>() }`
- Rule: R4, R10
- Your answer: 

## 58. anomalyco/opencode#B65969: suggest **yes** (lean; DeepSeek p=0.8)

- B: https://github.com/anomalyco/opencode/pull/65969
- Repair action: when a session's browser was taken by another window and the person comes back (or the other window lets go), the program re-registers (reattaches) the session's browser here
- Decision path: wake() now skips blocked sessions unless `phase.reason === "replaced" ? takes : created`; callers dispatch session.wake with a takes flag, and the session.released case (dispatched when the new predicate sessionReplaced holds) calls wake with takes=true.
- Why: B added sessionReplaced, a predicate whose result decides dispatching session.released, which reattaches (gh pr diff, K1).
- Evidence: `() => sessionReplaced(machine(), sessionKey) && unheld(ref),
        () => dispatch({ type: "session.released", sessionKey }),`
- Rule: taxonomy definition 3; K1
- Your answer: 

## 59. anomalyco/opencode#B67748: suggest **yes** (lean; DeepSeek p=0.73)

- B: https://github.com/anomalyco/opencode/pull/67748
- Repair action: when a title regeneration is already in flight for a session, the program does not start a second one (repeat triggers join it, and menus disable the action)
- Decision path: The shared regenerator's reducer transitionSessionTitleRegenerate skips with `if (state.regenerating[key] !== undefined) return { state, effects: NO_EFFECTS }` on regenerate.requested; menus and commands disable the trigger via the regenerating() predicate; the controller routes a bare (empty) title to regenerate (gh pr diff, K1).
- Why: regenerating()/regeneratingTitle(id) return whether a regeneration is in flight, and B's menus and commands use that result to disable repeat triggers.
- Evidence: `disabled={title().editing || props.action.regeneratingTitle(id)}`
- Rule: taxonomy definition 3
- Your answer: 

## 60. anomalyco/opencode#B68329: suggest **yes** (lean; DeepSeek p=0.58)

- B: https://github.com/anomalyco/opencode/pull/68329
- Repair action: when a step or shell job is interrupted (not by the user) while a handoff is prepared (daemon ticket, or now a planned Code Mode handoff), the program leaves the tool calls unsettled / keeps the command running for the next server instead of settling or stopping them
- Decision path: step.ts: `(streamInterrupted || tools.interrupted) && tools.declines.length === 0 && input.interruption?.() !== 'user' && handingOff()` then Effect.interrupt; handingOff = `input.handoffPrepared?.() === true || input.codeModeHandoffPrepared?.() === true`; the same is passed to tools as `handoff:`. shell plugin: onInterrupt `shell.handoffPrepared(info.id) ? void : stop`, where handoffPrepared(id) = `daemonRuns?.get(id) !== undefined && daemon.handoffPrepared()`.
- Why: The handoff decision is computed by named helpers (handingOff, shell.handoffPrepared(id)) that return booleans, which the step and the job's interrupt handler act on.
- Evidence: `const handingOff = () => input.handoffPrepared?.() === true || input.codeModeHandoffPrepared?.() === true`
- Rule: R4, taxonomy def 3
- Your answer: 

## 61. anomalyco/opencode#B69000: suggest **yes** (lean; DeepSeek p=0.53)

- B: https://github.com/anomalyco/opencode/pull/69000
- Repair action: when a committed revert (and now a fork) starts from a message boundary, the program keeps or rebuilds the instruction state as it was at that boundary instead of clearing it, clearing only when it cannot be rebuilt
- Decision path: rewind: `if (!state || state.through_seq < boundary) return`; `kept = at(db, sessionID, boundary - 1)`; `if (!kept)` delete, else update through_seq/current_values. at() returns undefined when `seq < state.epoch_start` or a notice lacks a decodable delta. projectFork: `if (event.data.instructions)` then `epoch ? initialize(..., epoch) : initialize(fallback)`.
- Why: The helper at() decides whether the state at the boundary can be rebuilt (it returns undefined before the epoch start or when a delta is missing), and rewind and projectFork branch on that result.
- Evidence: `if (!state || seq < state.epoch_start) return undefined`
- Rule: taxonomy def 3, R4
- Your answer: 

## 62. anomalyco/opencode#B69113: suggest **no** (lean; DeepSeek p=0.32)

- B: https://github.com/anomalyco/opencode/pull/69113
- Repair action: when a project is closed (from the sidebar, and now from Settings and Home), the program closes that project's tabs on the server before hiding the project
- Decision path: Settings ProjectOptions and Home `hide` now call sessions.closeProject unconditionally (menu item shown under `added()`); closeProject selects tabs with `tab.server === server && pathKey(tabProjectDirectory(...)) === pathKey(project.worktree)` and closes them, then ctx.projects.hide(project).
- Why: The tab-matching condition is written inline in closeProject, which closes the tabs itself; tabProjectDirectory and pathKey only resolve values used in that comparison.
- Evidence: `tab.server === server &&
          pathKey(tabProjectDirectory(ctx, tab, tabs.info[tabKey(tab)]?.directory) ?? "") === pathKey(project.worktree)`
- Rule: R4, prompt (value-resolving helpers)
- Your answer: 

## 63. charmbracelet/crush#B2542: suggest **no** (lean; DeepSeek p=0.63)

- B: https://github.com/charmbracelet/crush/pull/2542
- Repair action: when XDG_CONFIG_HOME is unset, the program falls back to ~/.config for the user config directory (git global ignore, crush ignore, commands, skills, global config)
- Decision path: The new home.Config() does `cmp.Or(os.Getenv("XDG_CONFIG_HOME"), filepath.Join(Dir(), ".config"))`; callers use its result unconditionally.
- Why: home.Config performs the fallback (returns the chosen path) rather than returning a decision for other code to act on.
- Evidence: `func Config() string {`
- Rule: R4
- Your answer: 

## 64. charmbracelet/crush#B3535: suggest **no** (lean; DeepSeek p=0.53)

- B: https://github.com/charmbracelet/crush/pull/3535
- Repair action: when the chat's follow flag is set and new (or child-session) messages arrive, the program scrolls the chat to the bottom, selects the last item and restarts paused animations (B moves this into ScrollToBottomAndSelectLast).
- Decision path: The inline `if m.chat.Follow()` in updateSessionMessage and handleChildSessionMessage decides whether ScrollToBottomAndSelectLast is called; Follow() is a plain getter of the follow flag. B also adds a ctrl+end key case and a follow re-anchor in Draw.
- Why: Follow() is a field getter, not a helper that computes a decision; the rule lives inline at the call site.
- Evidence: `if m.chat.Follow() {`
- Rule: R4, prompt 'small helpers do not add predicate helper'
- Your answer: 

## 65. cline/cline#B14395: suggest **yes** (lean; DeepSeek p=0.53)

- B: https://github.com/cline/cline/pull/14395
- Repair action: when the turn is in an API-error phase where Retry is offered, the program submits the preserved composer draft as a messageResponse and consumes it only after it is sent (instead of losing it).
- Decision path: recoverySeq is computed inline in useMessageHandlers from turnState.phase === 'error' and buttonsForPhase(...).primaryAction === 'retry'; handleSendMessage takes the recoveryDraft path, and sendErrorRecoveryResponse also requires claimErrorRecovery() (dedupe of a second recovery action).
- Why: The deciding rule 'Retry is offered' is delegated to buttonsForPhase, which maps the turn state and anchor message to a button set; claimErrorRecovery also returns a go/no-go.
- Evidence: `buttonsForPhase(turnState, getTurnStateMessage(messages, turnState)).primaryAction === "retry"`
- Rule: prompt location rules, R4
- Your answer: 

## 66. google-gemini/gemini-cli#B11624: suggest **no** (lean; DeepSeek p=0.73)

- B: https://github.com/google-gemini/gemini-cli/pull/11624
- Repair action: when a request fails with a quota error for a Google-login user, the program calls the fallback handler and either retries on the fallback model or stops instead of auto-executing
- Decision path: retryWithBackoff catch: `classifiedError = classifyGoogleError(error)` (error-classification layer, body not shown), `instanceof TerminalQuotaError` / `instanceof RetryableQuotaError` with `attempt >= maxAttempts`, then `if (onPersistent429 && authType === AuthType.LOGIN_WITH_GOOGLE)` calling onPersistent429 and `if (fallbackModel)` continue. The UI fallback handler: `config.isInFallbackMode()`, `contentGeneratorConfig.authType !== LOGIN_WITH_GOOGLE`, `error instanceof TerminalQuotaError` (dialog vs stop).
- Why: B replaced the isProQuotaExceededError predicates with classifyGoogleError, which maps failures to error types; that is the error-classification layer rather than a predicate helper.
- Evidence: `const classifiedError = classifyGoogleError(error);

      if (classifiedError instanceof TerminalQuotaError) {`
- Rule: R13, taxonomy location 4 vs 3
- Your answer: 

## 67. google-gemini/gemini-cli#B12587: suggest **no** (lean; DeepSeek p=0.43)

- B: https://github.com/google-gemini/gemini-cli/pull/12587
- Repair action: when resizing a PTY throws an error showing the PTY already exited (ESRCH or a message containing 'Cannot resize a pty that has already exited'), the program swallows the error instead of rethrowing.
- Decision path: The error test sits inline in resizePty's catch block and in AppContainer's new catch around resizePty; the isPtyActive and activePtyId guards only decide whether a resize is attempted, not whether an error is ignored.
- Why: isPtyActive only prevents the resize attempt; the ignore decision is the inline error test.
- Evidence: `if (!this.isPtyActive(pid)) {
      return;`
- Rule: R6
- Your answer: 

## 68. google-gemini/gemini-cli#B15218: suggest **yes** (lean; DeepSeek p=0.75)

- B: https://github.com/google-gemini/gemini-cli/pull/15218
- Repair action: when the clipboard contains an image on macOS or (after B) Windows, the program saves it to a temporary .gemini-clipboard file and returns its path
- Decision path: saveClipboardImage's inline platform gate (darwin or win32); the paste handler (not shown) is reached via the PASTE_CLIPBOARD key binding and checks clipboardHasImage, a predicate B also widened to Windows (PowerShell ContainsImage / macOS osascript regex).
- Why: clipboardHasImage is a separate boolean predicate B changed, which the paste path checks before saving (caller not shown; per A's PR text).
- Evidence: `export async function clipboardHasImage(): Promise<boolean> {
  if (process.platform === 'win32') {`
- Rule: R4, K1
- Your answer: 

## 69. google-gemini/gemini-cli#B16200: suggest **yes** (lean; DeepSeek p=0.47)

- B: https://github.com/google-gemini/gemini-cli/pull/16200
- Repair action: when the process runs in GitHub Actions (GITHUB_SHA set or SURFACE=Github), the program redacts environment variables even if redaction is disabled in the configuration.
- Decision path: The early-return guard in sanitizeEnvironment reads the redaction setting and the GitHub env markers; inside the loop the per-variable redaction is decided by shouldRedactEnvironmentVariable, tested in sanitizeEnvironment's own if.
- Why: Which variables get redacted is computed by the separate predicate shouldRedactEnvironmentVariable (receiving isStrictSanitization), while sanitizeEnvironment acts on its result.
- Evidence: `!shouldRedactEnvironmentVariable(
        key,
        value,`
- Rule: prompt location rules, R4
- Your answer: 

## 70. google-gemini/gemini-cli#B17585: suggest **no** (lean; DeepSeek p=0.3)

- B: https://github.com/google-gemini/gemini-cli/pull/17585
- Repair action: when the context the system prompt depends on changes (now also a transition into or out of PLAN approval mode), the program refreshes the active chat's system instruction.
- Decision path: The new inline isPlanModeTransition check in setApprovalMode decides whether updateSystemInstructionIfInitialized is called; that wrapper and GeminiClient.updateSystemInstruction only add client-initialized guards.
- Why: The plan-transition rule is a local inline expression; isInitialized() is a readiness guard, not a predicate deciding which situations refresh.
- Evidence: `const isPlanModeTransition =
      currentMode !== mode &&`
- Rule: R4, R6
- Your answer: 

## 71. google-gemini/gemini-cli#B19991: suggest **no** (lean; DeepSeek p=0.32)

- B: https://github.com/google-gemini/gemini-cli/pull/19991
- Repair action: when the Gemini 3.1 launch flag is on (and, for the custom-tools variant, auth type is USE_GEMINI), the program resolves the preview model to the 3.1 variant, now also inside the preview policy chain with Flash fallback.
- Decision path: resolvePolicyChain reads the experiment flag and auth type and passes useGemini31/useCustomToolModel to resolveModel and getModelPolicyChain; getModelPolicyChain tests options.previewEnabled before calling resolveModel.
- Why: resolveModel performs the model mapping (the action) rather than returning a yes/no decision for others to act on.
- Evidence: `const previewModel = resolveModel(
      PREVIEW_GEMINI_MODEL,`
- Rule: R4, prompt 'helper that only resolves a value'
- Your answer: 

## 72. google-gemini/gemini-cli#B21881: suggest **no** (lean; DeepSeek p=0.43)

- B: https://github.com/google-gemini/gemini-cli/pull/21881
- Repair action: when a quota error is classified as retryable (RetryableQuotaError with server delay), the retry logic waits and retries; B now classifies delays over 5 minutes as TerminalQuotaError instead.
- Decision path: classifyGoogleError compares the parsed retry delay with MAX_RETRYABLE_DELAY_SECONDS at three sites and returns the error type; retryWithBackoff (not shown, per A's PR text) catches RetryableQuotaError and retries.
- Why: classifyGoogleError is an error-classification layer, not a predicate returning whether to retry.
- Evidence: `if (retryDelaySeconds > MAX_RETRYABLE_DELAY_SECONDS) {`
- Rule: R13
- Your answer: 

## 73. google-gemini/gemini-cli#B22407: suggest **yes** (lean; DeepSeek p=0.77)

- B: https://github.com/google-gemini/gemini-cli/pull/22407
- Repair action: when a session is deleted manually, the program also removes its logs, tool outputs and session directory, now for every session file sharing the derived shortId (parent and subagents).
- Decision path: deleteSession derives a shortId and getMatchingSessionFiles returns the files to clean; deleteSessionAndArtifacts reads each file's sessionId and calls the cleanup helpers only if it was found; each helper has existence/containment guards.
- Why: getMatchingSessionFiles is a separate helper returning which session files the cleanup applies to.
- Evidence: `return files.filter(
      (f) =>
        f.startsWith(SESSION_FILE_PREFIX) && f.endsWith(`-${shortId}.json`),`
- Rule: prompt location rules
- Your answer: 

## 74. google-gemini/gemini-cli#B22890: suggest **yes** (lean; DeepSeek p=0.7)

- B: https://github.com/google-gemini/gemini-cli/pull/22890
- Repair action: when automatic cleanup deletes a session, the program also purges the session directory (plans, tasks), logs and tool outputs, now for all files sharing the session's shortId except the current session.
- Decision path: identifySessionsToDelete selects expired/corrupt/over-limit sessions; cleanupExpiredSessions derives a shortId, filters matching filenames, parses each file's sessionId, skips the current session and calls deleteSessionArtifactsAsync only with a sessionId; that helper has path-containment guards.
- Why: identifySessionsToDelete (and deriveShortIdFromFileName) are separate helpers returning which sessions the cleanup applies to.
- Evidence: `const sessionsToDelete = await identifySessionsToDelete(
      allFiles,`
- Rule: prompt location rules
- Your answer: 

## 75. google-gemini/gemini-cli#B23903: suggest **no** (lean; DeepSeek p=0.77)

- B: https://github.com/google-gemini/gemini-cli/pull/23903
- Repair action: when a session is deleted (manually or by expiry cleanup), the program removes its logs, tool outputs, session directory and now subagent session artifacts
- Decision path: No real condition on the cleanup itself: deleteSessionAndArtifacts calls deleteSessionArtifactsAsync and deleteSubagentSessionDirAndArtifactsAsync whenever a sessionId is read; remaining checks are degenerate/safety guards (empty/'.'/'..' ids, path escape, ENOENT).
- Why: validateAndSanitizeSessionId only rejects degenerate ids; identifySessionsToDelete decides session deletion itself, not the artifact cleanup.
- Evidence: `if (!sessionId || sessionId === '.' || sessionId === '..') {`
- Rule: R6, S1
- Your answer: 

## 76. google-gemini/gemini-cli#B24456: suggest **no** (lean; DeepSeek p=0.23)

- B: https://github.com/google-gemini/gemini-cli/pull/24456
- Repair action: when a tool call in plan mode targets one of the listed tools, the program asks the user (interactive) or denies (non-interactive); B adds web_fetch to the list.
- Decision path: The decision is the plan.toml rule data (toolName list, modes, interactive) evaluated by the policy engine, whose code is not shown.
- Why: The deciding entries are declarative policy rules; no separate predicate helper is shown or changed.
- Evidence: `toolName = ["ask_user", "save_memory", "web_fetch"]`
- Rule: R12
- Your answer: 

## 77. google-gemini/gemini-cli#B24638: suggest **no** (lean; DeepSeek p=0.63)

- B: https://github.com/google-gemini/gemini-cli/pull/24638
- Repair action: when a sandboxed file operation targets a path outside the workspace and outside the sandbox include directories (now incl. global temp), the program rejects it with an access-denied error
- Decision path: sanitizeAndValidatePath checks workspace containment, then loops over sandboxManager.getOptions().includeDirectories, and throws otherwise; readTextFile/writeTextFile call it unconditionally.
- Why: The named function performs the action (throws) rather than returning a decision for other code.
- Evidence: `private sanitizeAndValidatePath(filePath: string): string {`
- Rule: R4
- Your answer: 

## 78. google-gemini/gemini-cli#B27377: suggest **yes** (lean; DeepSeek p=0.68)

- B: https://github.com/google-gemini/gemini-cli/pull/27377
- Repair action: when an allowlist is defined (now including an empty one) and the MCP server is not in it, the program blocks the server (status Blocked / not loaded)
- Decision path: canLoadServer computes allowed:false with blockType 'allowlist' when config.allowedList !== undefined and not found; callers such as getServerStatus test loadResult.allowed and act; B also passes consolidated lists into it.
- Why: canLoadServer is the 'single source of truth' that returns whether a server may load; other code performs the block.
- Evidence: `if (config.allowedList !== undefined) {`
- Rule: R4; taxonomy def 3
- Your answer: 

## 79. google-gemini/gemini-cli#B28689: suggest **no** (lean; DeepSeek p=0.4)

- B: https://github.com/google-gemini/gemini-cli/pull/28689
- Repair action: when a caught error is a quota/rate-limit error (now also a nested gaxios streaming error whose cause holds the API error), the program classifies it as TerminalQuotaError or RetryableQuotaError so retry/fallback logic can act.
- Decision path: classifyGoogleError (with parseGoogleApiError and B's new fromCauseError feeding the parsed status/details) assigns the error type; the retry/fallback code elsewhere acts on it. B also adds an early return for already-classified errors.
- Why: parseGoogleApiError/fromCauseError only extract the structured error that classification uses; they do not return a retry decision.
- Evidence: `fromGaxiosError(errorObj) ??
    fromApiError(errorObj) ??
    fromCauseError(errorObj);`
- Rule: prompt 'helper that only converts or resolves a value'
- Your answer: 

## 80. google-gemini/gemini-cli#B29451: suggest **yes** (lean; DeepSeek p=0.5)

- B: https://github.com/google-gemini/gemini-cli/pull/29451
- Repair action: when compression (or B's new pressure-gated collapse of older tool responses) produces a new history, the program rebuilds the turn list, now reusing existing turn IDs by index, and installs it with chat.setHistory.
- Decision path: tryCompressChat tests the CompressionStatus returned by compressionService.compress (COMPRESSED/CONTENT_TRUNCATED, with newHistory) and, in B's new path, originalTokenCount >= threshold*tokenLimit(model) plus whether collapseOlderFunctionResponses changed the history (which depends on protected turns and the exempt retrieval-tool set).
- Why: compress returns the status that decides the replacement, and isExemptRetrievalTool decides which responses can be collapsed.
- Evidence: `} else if (info.compressionStatus === CompressionStatus.COMPRESSED) {`
- Rule: prompt location rules
- Your answer: 

## 81. google-gemini/gemini-cli#B6501: suggest **no** (lean; DeepSeek p=0.8)

- B: https://github.com/google-gemini/gemini-cli/pull/6501
- Repair action: when the cached Google accounts file is missing, empty, unparseable or has an invalid schema, the program falls back to the default state { active: null, old: [] } instead of failing.
- Decision path: parseAndValidateAccounts checks empty content and schema and itself returns the default state; readAccountsSync/readAccounts return the default in their catch blocks (ENOENT or parse error); callers use the result without checks.
- Why: parseAndValidateAccounts both checks and performs the fallback by returning the default state; no helper returns a decision for others to act on.
- Evidence: `if (!isValid) {
    console.log('Invalid accounts file schema, starting fresh.');
    return defaultState;`
- Rule: R4
- Your answer: 

## 82. google-gemini/gemini-cli#B6910: suggest **yes** (lean; DeepSeek p=0.65)

- B: https://github.com/google-gemini/gemini-cli/pull/6910
- Repair action: when GEMINI_SYSTEM_MD / GEMINI_WRITE_SYSTEM_MD holds a switch word in any letter case, the program treats it as an on/off switch rather than a path; otherwise it resolves the value (with ~ expansion) as the prompt file path.
- Decision path: resolvePathFromEnv lowercases the value, tests it against the switch words and returns {isSwitch, isDisabled, value}; getCoreSystemPrompt tests value/isDisabled/isSwitch to enable the override or write. existsSync only throws after the override is chosen.
- Why: resolvePathFromEnv returns which way the value applies (switch, disabled, path) and getCoreSystemPrompt acts on that result.
- Evidence: `if (systemMdResolution.value && !systemMdResolution.isDisabled) {`
- Rule: prompt location rules, R4
- Your answer: 

## 83. openai/codex#B1880: suggest **no** (lean; DeepSeek p=0.3)

- B: https://github.com/openai/codex/pull/1880
- Repair action: when a task is running and the user presses Ctrl+C (now also Ctrl+Z), the program interrupts the task: clears the quit hint, submits Op::Interrupt and resets the live UI state.
- Decision path: interrupt_running_task checks bottom_pane.is_task_running() inline before acting; on_ctrl_c has the same check, on_ctrl_z calls it unconditionally, and app.rs dispatches on the key code and Chat state.
- Why: is_task_running() is a state getter used inline in the acting function, not a helper computing the rule.
- Evidence: `fn interrupt_running_task(&mut self) {
        if self.bottom_pane.is_task_running() {`
- Rule: R4
- Your answer: 

## 84. openai/codex#B19016: suggest **yes** (lean; DeepSeek p=0.58)

- B: https://github.com/openai/codex/pull/19016
- Repair action: when the fs sandbox helper runs outside legacy Landlock and a helper executable's parent directory is not already readable, the program adds that directory as a read entry to the sandbox policy (B adds the codex-linux-sandbox alias parent).
- Decision path: run picks the root list (empty under use_legacy_landlock, else helper_read_roots) and always calls add_helper_runtime_permissions; that function skips each root for which file_system_policy.can_read_path_with_cwd returns true.
- Why: The per-root skip is decided by the policy predicate can_read_path_with_cwd, tested in the action function's own if.
- Evidence: `if file_system_policy.can_read_path_with_cwd(helper_read_root.as_path(), cwd) {
            continue;`
- Rule: prompt location rules
- Your answer: 

## 85. openai/codex#B39285: suggest **no** (lean; DeepSeek p=0.63)

- B: https://github.com/openai/codex/pull/39285
- Repair action: when building a file-change approval request, the program recovers the FileChange item's changes from buffered ItemStarted/ItemCompleted notifications or historical turns of the matching turn
- Decision path: The free function file_change_changes (extracted by B and reused for active-thread and replay paths) filters notifications by event kind and turn_id_matches, then find_map(file_change_item_changes(item, item_id)) looks up the item; all checks are inline in the function that performs the recovery.
- Why: turn_id_matches and file_change_item_changes are small unchanged helpers used inside the inline condition; no separately named helper returns a decision that other code acts on.
- Evidence: `.find_map(|item| file_change_item_changes(item, item_id))`
- Rule: R4; prompt (small helpers in inline condition do not add predicate helper)
- Your answer: 

## 86. openai/codex#B46072: suggest **no** (lean; DeepSeek p=0.65)

- B: https://github.com/openai/codex/pull/46072
- Repair action: when a message or tool output contains an image content item, the program replaces its raw size with an image token estimate (now also for file-backed images instead of 0)
- Decision path: The estimate functions match ContentItem::InputImage and call estimate_image_reference_bytes, which matches Inline vs File and the detail level and returns the corresponding estimate.
- Why: No helper returns a decision for other code to act on; the new helper computes the estimate (the action) directly.
- Evidence: `pub(crate) fn estimate_image_reference_bytes(`
- Rule: R4
- Your answer: 

## 87. openai/codex#B63710: suggest **yes** (lean; DeepSeek p=0.37)

- B: https://github.com/openai/codex/pull/63710
- Repair action: when the terminal is Windows Terminal (now also Ghostty via TERM=xterm-ghostty) and FORCE_COLOR is not set, the program promotes the detected ANSI-16 color level to truecolor for rendering.
- Decision path: ansi_color_level and color_level_for_terminal in terminal-detection test TERM/WT_SESSION/terminal name/FORCE_COLOR and return the chosen level; current_diff_render_style_context maps the returned level with no check of its own.
- Why: color_level_for_terminal/ansi_color_level compute which level applies and other code uses the result directly.
- Evidence: `if env.var("TERM").as_deref() == Some(GHOSTTY_TERM)
        && !env.has("FORCE_COLOR")`
- Rule: R4, prompt location rules
- Your answer: 

## 88. OpenHands/OpenHands#B6187: suggest **no** (sure; DeepSeek p=0.3)

- B: https://github.com/OpenHands/OpenHands/pull/6187
- Repair action: When multi-line CLI input is enabled, the program reads lines until '/exit' and joins them instead of reading a single line.
- Decision path: read_input tests its cli_multiline_input argument and performs the read itself; callers pass config.cli_multiline_input. B's new read_task calls read_input only when no file/task arg is given and stdin is not a TTY.
- Why: read_input both checks the flag and performs the multi-line read; no helper returns a decision for other code to act on.
- Evidence: `def read_input(cli_multiline_input: bool = False) -> str:
    if cli_multiline_input:`
- Rule: R4
- Your answer: 

## 89. QwenLM/qwen-code#B12985: suggest **no** (sure; DeepSeek p=0.5)

- B: https://github.com/QwenLM/qwen-code/pull/12985
- Repair action: when a list-valued mcp add option (--oauth-scopes, and after B --include-tools/--exclude-tools) is given, the program normalizes it by splitting on commas, trimming and dropping empties, treating a negated-only flag as unset
- Decision path: splitCommaList returns undefined for an omitted flag and unset/empty for a value list with no strings, otherwise splits every string; the handler and addMcpServer call it unconditionally for the three options.
- Why: splitCommaList performs the normalization itself and returns the normalized list, not a decision for other code.
- Evidence: `return strings
    .flatMap((value) => value.split(','))`
- Rule: R4
- Your answer: 

## 90. QwenLM/qwen-code#B16445: suggest **yes** (sure; DeepSeek p=0.63)

- B: https://github.com/QwenLM/qwen-code/pull/16445
- Repair action: when a Session's saved hosted-workspace profile is one of the search profiles (after B also hosted-workspace-files/1), the turn advertises the glob tool
- Decision path: HostedWorkspaceToolTurn's declaration method returns early for residentWorkspace and the read profile, then calls the predicate isHostedWorkspaceSearchProfile (which B widened) and includes HOSTED_GLOB_TOOL via `search ? [...] : []`. Repair action choice uncertain: A's changed line is a schema `additionalProperties: false`.
- Why: The rule B changed lives in isHostedWorkspaceSearchProfile, which returns a boolean the turn acts on.
- Evidence: `profile === HOSTED_WORKSPACE_FILE_PROFILE ||`
- Rule: R4
- Your answer: 

## 91. QwenLM/qwen-code#B17218: suggest **yes** (sure; DeepSeek p=0.78)

- B: https://github.com/QwenLM/qwen-code/pull/17218
- Repair action: when a tool-result send records a repeated identical tool call that the loop detector flags, the program hard-stops the turn (LoopDetected, end interaction, return), now also for host-guarded sessions
- Decision path: For SendMessageType.ToolResult, each functionResponse part is fed to loopDetector.recordToolResultByCallId(...); if it returns true the client yields LoopDetected and returns. B removed the `!options?.toolLoopGuardsByHost` gate here and in the stream-loop checkAlwaysOnSafeties guard.
- Why: The loop detector's recordToolResultByCallId (and checkAlwaysOnSafeties) return the detection decision, and the client stops the turn in its own if.
- Evidence: `if (
            this.loopDetector.recordToolResultByCallId(
              functionResponseId,`
- Rule: prompt predicate-helper definition
- Your answer: 

## 92. QwenLM/qwen-code#B4716: suggest **no** (sure; DeepSeek p=0.27)

- B: https://github.com/QwenLM/qwen-code/pull/4716
- Repair action: when launching the browser fails, the program catches the error and logs a warning plus the URL for manual opening instead of crashing
- Decision path: launchBrowser wraps openBrowserSecurely(url) in try/catch; the catch block logs and shows the manual URL; the caller only launches if !config.isBrowserLaunchSuppressed().
- Why: The recovery is a catch block inside launchBrowser itself; openBrowserSecurely is the launcher, not a helper returning a decision.
- Evidence: `try {
      await openBrowserSecurely(url);
    } catch (err) {`
- Rule: R4
- Your answer: 

## 93. QwenLM/qwen-code#B5709: suggest **no** (sure; DeepSeek p=0.6)

- B: https://github.com/QwenLM/qwen-code/pull/5709
- Repair action: when a session-list cursor is invalid (non-finite, now also negative, whitespace-only or above MAX_SAFE_INTEGER), the program rejects the request with an invalid-params / invalid-cursor error
- Decision path: parseAcpSessionListCursor and parseSessionCursor contain the compound check (`trimmed === '' || !Number.isFinite(parsed) || parsed < 0 || parsed > MAX_SAFE_INTEGER`) and throw themselves; callers invoke them unconditionally or behind a null guard.
- Why: The parse functions both contain the check and perform the rejection (throw), so they are the action function, not a helper returning a decision.
- Evidence: `parsedCursor > Number.MAX_SAFE_INTEGER
  ) {
    throw RequestError.invalidParams(`
- Rule: R4
- Your answer: 

## 94. QwenLM/qwen-code#B6216: suggest **no** (sure; DeepSeek p=0.65)

- B: https://github.com/QwenLM/qwen-code/pull/6216
- Repair action: when a shell command runs on Windows with PowerShell (and, after B, cmd.exe), the program prefixes the command with a statement that forces UTF-8 output
- Decision path: applyUtf8Prefix itself checks os.platform() !== 'win32' and switches on the shell type before returning the prefixed command; execute paths call it unconditionally.
- Why: No helper returns a decision for other code to act on; the named function performs the action itself.
- Evidence: `commandToExecute = applyUtf8Prefix(commandToExecute, shell);`
- Rule: R4
- Your answer: 

## 95. QwenLM/qwen-code#B8440: suggest **yes** (sure; DeepSeek p=0.3)

- B: https://github.com/QwenLM/qwen-code/pull/8440
- Repair action: when pending group history is recorded or injected, the program drops entries from senders that are not authorized (now skipped in pairing-policy groups, where the group's approval decides instead)
- Decision path: recordPendingGroupHistory: `groupPolicy !== 'pairing' && !this.gate.isAllowed(senderId)` returns; prependGroupHistoryContext filters with gate.isAllowed unless groupPolicy is 'pairing'; drainPendingGroupHistory returns [] when pairing and `!this.groupGate.isGroupApproved(chatId)`.
- Why: The authorization decision is computed by named predicates SenderGate.isAllowed and GroupGate.isGroupApproved, which return booleans that the history functions act on.
- Evidence: `entries.filter((entry) => this.gate.isAllowed(entry.senderId));`
- Rule: R4, taxonomy def 3
- Your answer: 

## 96. anomalyco/opencode#B2075: suggest **no** (sure; DeepSeek p=0.63)

- B: https://github.com/anomalyco/opencode/pull/2075
- Repair action: when a log attribute value is an error (now also a non-nil interface value), the program converts it to a string before sending
- Decision path: Handle calls sanitizeValue for every attribute unconditionally; sanitizeValue checks the value type (error, interface kind) and returns the converted value.
- Why: sanitizeValue performs the conversion itself rather than returning a decision for other code.
- Evidence: `return err.Error()`
- Rule: R4
- Your answer: 

## 97. anomalyco/opencode#B25721: suggest **no** (sure; DeepSeek p=0.63)

- B: https://github.com/anomalyco/opencode/pull/25721
- Repair action: when an Azure SDK object offers the responses API and completion URLs are not requested, the program builds the model with sdk.responses(modelID) (B adds fallbacks to messages/chat/languageModel for SDKs such as Anthropic-on-Azure)
- Decision path: selectAzureLanguageModel tests `useChat && sdk.chat`, then `if (sdk.responses)` and calls sdk.responses itself; getModel calls it unconditionally with `Boolean(options?.["useCompletionUrls"])`.
- Why: selectAzureLanguageModel performs the action (returns the built model) rather than returning a decision for other code to act on.
- Evidence: `function selectAzureLanguageModel(sdk: any, modelID: string, useChat: boolean) {`
- Rule: R4
- Your answer: 

## 98. google-gemini/gemini-cli#B11642: suggest **no** (sure; DeepSeek p=0.37)

- B: https://github.com/google-gemini/gemini-cli/pull/11642
- Repair action: when a directory path starts with %userprofile% or is ~ / ~/..., the program replaces the prefix with the home directory and normalizes the path.
- Decision path: The prefix checks are inside expandHomeDir, which also performs the expansion; B moves it to directoryUtils and reuses it from permissionsCommand, whose only guard is an empty-input check.
- Why: No helper returns a decision; the function that checks is the one that acts.
- Evidence: `export function expandHomeDir(p: string): string {`
- Rule: R4
- Your answer: 

## 99. google-gemini/gemini-cli#B17245: suggest **no** (sure; DeepSeek p=0.27)

- B: https://github.com/google-gemini/gemini-cli/pull/17245
- Repair action: when a string holds a ${...} placeholder, the program replaces it with the value from the variable context and leaves it unchanged when the key is missing.
- Decision path: The ternary on context[key] inside hydrateString decides each substitution; recursivelyHydrateStrings only routes string values to it, and B adds new call sites (hooks, skills, agents) with extension settings merged into the context.
- Why: The lookup check is inline in hydrateString, which performs the replacement; validateVariables only throws on missing required vars.
- Evidence: `context[key] == null ? match : context[key],`
- Rule: R4
- Your answer: 

## 100. google-gemini/gemini-cli#B29989: suggest **yes** (sure; DeepSeek p=0.73)

- B: https://github.com/google-gemini/gemini-cli/pull/29989
- Repair action: when text holds escaped newline sequences (\n, \r\n), the program converts them to real newlines, now sparing double-escaped backslashes, code spans, quoted escape tokens and Windows drive paths.
- Decision path: normalizeEscapedNewlines checks for \n and backticks, finds matching backtick runs (map lookup of the last run per length) to skip code spans, and normalizeNonCodeSegment's replace callback skips preserved tokens and matches for which the predicate isWindowsDrivePathSegment returns true; callers invoke it unconditionally.
- Why: isWindowsDrivePathSegment is a separate predicate whose true result excludes a match from conversion, tested in the callback's own if.
- Evidence: `if (isWindowsDrivePathSegment(segment, offset, match.length)) {
        return match;`
- Rule: prompt location rules, R4
- Your answer: 

## 101. openai/codex#B12948: suggest **yes** (sure; DeepSeek p=0.65)

- B: https://github.com/openai/codex/pull/12948
- Repair action: when an item's content holds inline base64 image data URLs (now also custom tool call outputs), the program replaces the raw base64 payload size with a fixed per-image estimate when estimating tokens
- Decision path: estimate_response_item_model_visible_bytes calls image_data_url_estimate_adjustment, whose match arms (B added CustomToolCallOutput) and base64_data_url_payload_len (data:/image/ base64 test) return payload bytes and image count; the estimator applies the adjustment unless `payload_bytes == 0 || image_count == 0` (history.rs read via gh at the B merge commit).
- Why: The rule B changed (the CustomToolCallOutput match arm) lives in image_data_url_estimate_adjustment, a helper that returns whether and how much to adjust; the estimator acts on its result.
- Evidence: `ResponseItem::FunctionCallOutput { output, .. }
        | ResponseItem::CustomToolCallOutput { output, .. } => {`
- Rule: R4; taxonomy def 3; K1 (gh api history.rs)
- Your answer: 
