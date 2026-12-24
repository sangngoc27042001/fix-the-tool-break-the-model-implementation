# Caller invoking action implementation (165 items)

Question: does **Caller invoking action implementation** apply to the trigger condition of this event?

## 1. Kilo-Org/kilocode#B10278: suggest **no** (lean; DeepSeek p=0.47)

- B: https://github.com/Kilo-Org/kilocode/pull/10278
- Repair action: when a send or command arrives with a local agent-manager context or (new in B) an explicit context directory, the program creates/continues the session in the directory chosen by resolveNewSessionDirectory instead of the default selected worktree
- Decision path: resolveSession passes its arguments and session state to resolveNewSessionDirectory, whose body (read via gh api at B's merge commit) tests sessionID, then B's new `if (input.contextDirectory) return input.contextDirectory`, then forceWorkspaceRoot for agentManagerContext === 'local' or a sessionDirectories lookup on current/context session IDs; resolveSession creates the session with the returned dir. Message handlers pass msg.contextDirectory through without their own if.
- Why: The message handlers and handleSendMessage call resolveSession unconditionally and only pass contextDirectory along; no caller has its own if deciding whether to run the directory choice (R7).
- Evidence: `resolved = await this.resolveSession(sessionID, draftID, context, contextDirectory)`
- Rule: R7
- Your answer: 

## 2. Kilo-Org/kilocode#B10952: suggest **no** (lean; DeepSeek p=0.32)

- B: https://github.com/Kilo-Org/kilocode/pull/10952
- Repair action: when the agent is a restricted mode (ask, plan, now also architect, case-insensitive), the program merges the agent's permission ruleset and deny rules over saved session permissions and supplies it as hard rules so edits cannot be re-enabled
- Decision path: guardPermissions and hardPermissions each test `modes.includes(mode(input.agent.name))` and then build the merged/hard ruleset; askPermission calls both unconditionally. B added 'architect' to the modes list and also added .plans/*.md to the planEditRules permission map.
- Why: askPermission calls guardPermissions and hardPermissions unconditionally; the check and the rule merge sit together in those functions (R4), so no caller has its own deciding if.
- Evidence: `ruleset: Permission.merge(agent.permission, guardPermissions({ agent, session })),`
- Rule: R4, R7
- Your answer: 

## 3. Kilo-Org/kilocode#B11631: suggest **no** (lean; DeepSeek p=0.2)

- B: https://github.com/Kilo-Org/kilocode/pull/11631
- Repair action: when the document is a notebook code cell in a supported language (previously Python only), the program enables autocomplete with whole-notebook context
- Decision path: supportsNotebook: non-notebook-cell URIs pass; otherwise `resolved?.cell.kind === Code && !!languageForId(document.languageId)`, a lookup in the new IDS table; getNotebookContext checks the scheme, supportsNotebook and resolveNotebook, then `if (!lang) return`.
- Why: The callers that gate autocomplete on supportsNotebook are not shown; the shown decision is a predicate helper plus inline checks in getNotebookContext, which builds the context itself.
- Evidence: `if (document.uri.scheme !== "vscode-notebook-cell" || !supportsNotebook(document)) return`
- Rule: taxonomy def 2 vs 3; R4
- Your answer: 

## 4. Kilo-Org/kilocode#B12511: suggest **yes** (lean; DeepSeek p=0.75)

- B: https://github.com/Kilo-Org/kilocode/pull/12511
- Repair action: when replying to or rejecting a question fails with NotFound, the program re-scans pending questions and either dismisses it as stale or (new in B) retries the reply in the rediscovered directory
- Decision path: In the catch block, isNotFoundError(error) decides whether recover() is called; recover() rescans and returns a route (retry/stale/failed, stale also performs dismissal), and the handler acts on route.kind and route.dir !== dir.
- Why: The handler's catch conditionally calls recover(), a separate function that performs the rescan and stale dismissal, only when the error is NotFound.
- Evidence: `const route = isNotFoundError(error) ? await recover(ctx, requestID) : undefined`
- Rule: taxonomy def 2; R7
- Your answer: 

## 5. Kilo-Org/kilocode#B12871: suggest **yes** (lean; DeepSeek p=0.62)

- B: https://github.com/Kilo-Org/kilocode/pull/12871
- Repair action: when the CLI source inputs (workspace package dependency closure, lockfile, patches, scripts, selected env) no longer match the stored version metadata, the program treats the bundled CLI binary as stale and rebuilds it
- Decision path: main computes ready (file exists with resources), forceRebuild and --compiled flags from process.argv, and stale via the predicate isStale (hash vs stored input/target/kind; missing version file or failed hash handled in catch/if); `if (ready && !rebuild) return`, then main removes the binary and calls ensureBuiltBinary.
- Why: main holds its own rebuild check and then calls the separate build implementation ensureBuiltBinary (with writeSourceWrapper fallback), so the deciding function invokes the action implementation.
- Evidence: `if (ready && !rebuild) { ... return }  ...  const sourceBinPath = await ensureBuiltBinary().catch(async (err) => {`
- Rule: prompt location guidance, R7
- Your answer: 

## 6. Kilo-Org/kilocode#B13340: suggest **no** (lean; DeepSeek p=0.22)

- B: https://github.com/Kilo-Org/kilocode/pull/13340
- Repair action: when the last finished assistant turn has a usable provider report, the program uses the provider-reported context size (instead of the char estimate) as the baseline for the output-token cap and, after B, for the preflight compaction check
- Decision path: prompt.ts passes `reportedContextTokens: KiloSessionOverflow.baseline({assistant, finished})` with no if of its own; baseline() returns undefined for a missing/summary/trailing-unfinished/zero-usage turn; llm.ts forwards the value to capOutputTokens and shouldCompact, where `typeof input.reported === "number" && input.reported > 0` selects the reported baseline.
- Why: prompt.ts and llm.ts pass the value along unconditionally; no caller has its own if deciding whether to call the code that applies the reported baseline.
- Evidence: `reportedContextTokens: KiloSessionOverflow.baseline({`
- Rule: R7
- Your answer: 

## 7. Kilo-Org/kilocode#B13683: suggest **yes** (lean; DeepSeek p=0.53)

- B: https://github.com/Kilo-Org/kilocode/pull/13683
- Repair action: when an image URL is not a base64 image data URL the host can decode, the program rejects it for host preview (parseImage returns null; the webview now keeps its modal fallback instead of posting previewImage)
- Decision path: parseImage calls B's new shared predicate imageMime (regex PATTERN) and tests `if (!mime) return null`, then rejects on parseBase64 failure; B's new webview onImageClick callback also tests `if (!imageMime(dataUrl)) return false` before posting previewImage, and UserMessageDisplay falls back to the modal when the callback returns false.
- Why: B's new webview callback has its own imageMime check that decides whether to call the host preview path (previewImage handled by parseImage), excluding non-decodable URLs on that path.
- Evidence: `if (!imageMime(dataUrl)) return false
        vscode.postMessage({ type: "previewImage", dataUrl, filename: filename || "image" })`
- Rule: R6, R7
- Your answer: 

## 8. Kilo-Org/kilocode#B13859: suggest **yes** (lean; DeepSeek p=0.58)

- B: https://github.com/Kilo-Org/kilocode/pull/13859
- Repair action: when a prompt is submitted (now including Update from base for the active composer session), the program resolves and sends the explicit agent (and model/variant) selection so the server does not fall back to a stale agent
- Decision path: submission() resolves the agent/model/variant; sendMessage/sendCommand call it unconditionally, and B's useBaseUpdate calls it only when `sessionId === session?.currentSessionID()` (after the worktree guard); handleBaseUpdate passes msg.agent/model/variant to prompt.
- Why: useBaseUpdate has its own B-added active-session check deciding whether to call the separate submission() function that resolves and supplies the selection.
- Evidence: `const selection = sessionId && sessionId === session?.currentSessionID() ? session : undefined`
- Rule: R6, R7
- Your answer: 

## 9. Kilo-Org/kilocode#B14200: suggest **no** (lean; DeepSeek p=0.5)

- B: https://github.com/Kilo-Org/kilocode/pull/14200
- Repair action: when the user presses the undo shortcut and an Enhance result can be reverted, the program restores the pre-enhance text into the chat input
- Decision path: handleKeyDown tests `undoKey(e) === "undo" && preEnhanceText !== null` (B moved the key test into the shared undoKey helper, now also matching keyCode 90) and restores inline; the textarea onKeyDown first calls undo(e), which returns false for exactly this case so handleKeyDown runs.
- Why: The restore is performed inline in handleKeyDown, which holds the check; the onKeyDown wrapper's undo(e) only lets the enhanced-undo case fall through and does not decide which situations get the restore.
- Evidence: `if (undo(e)) return
              handleKeyDown(e)`
- Rule: R4, R6, R7
- Your answer: 

## 10. OpenHands/OpenHands#B11332: suggest **yes** (lean; DeepSeek p=0.53)

- B: https://github.com/OpenHands/OpenHands/pull/11332
- Repair action: when the condensed view grows beyond max_size (now also when it has an unhandled condensation request), the rolling condenser condenses the history by forgetting or summarizing old events
- Decision path: Each condenser's should_condense predicate returns `len(view) > self.max_size or view.unhandled_condensation_request` (B added the second part); the RollingCondenser base (described in A's PR text, not shown) calls get_condensation when should_condense is true.
- Why: The condensation is implemented in the separate get_condensation method, and the rolling condenser invokes it only when the should_condense trigger is true (per A's PR text; base class not shown).
- Evidence: ``should_condense`, a trigger which determines when the condensation should happen.`
- Rule: R5/K1 (inferred from PR text), prompt location guidance
- Your answer: 

## 11. OpenHands/OpenHands#B13329: suggest **no** (lean; DeepSeek p=0.47)

- B: https://github.com/OpenHands/OpenHands/pull/13329
- Repair action: when a repository is selected, the program uses {working_dir}/{repo_name} as the project root (otherwise working_dir) for project skills, and now also for setup.sh, git hooks and workspace.working_dir
- Decision path: The new helper get_project_dir tests `if selected_repository:` and returns the chosen directory; callers in the service base and the skills router pass the result on without their own condition (the router's isinstance check only gates whether the skills loader exists).
- Why: Callers assign get_project_dir's result unconditionally; the router's isinstance check on the service type is a capability guard that does not decide repo versus no-repo directory selection.
- Evidence: `if isinstance(app_conversation_service, AppConversationServiceBase):
            project_dir = get_project_dir(`
- Rule: R6, R7
- Your answer: 

## 12. OpenHands/OpenHands#B16409: suggest **yes** (lean; DeepSeek p=0.37)

- B: https://github.com/OpenHands/OpenHands/pull/16409
- Repair action: when the launcher builds a URL for a locally launched agent-server, the program addresses it as 127.0.0.1 instead of localhost (B routed every such URL through getAgentServerBaseUrl)
- Decision path: No runtime condition decides the IPv4 choice (S6); B added getAgentServerBaseUrl(config) and calls it from getLocalServiceRoutes (inside `if (config.launchAgentServer)`), startAutomationBackend, seedAutomationSecret, main's readiness wait, buildAutomationBackendEnv and buildLocalServiceRouteArgs.
- Why: With no runtime condition, the location is where the action is wired in: several functions call the separate helper that performs it.
- Evidence: `AUTOMATION_AGENT_SERVER_URL: getAgentServerBaseUrl(config),`
- Rule: S6
- Your answer: 

## 13. OpenHands/OpenHands#B17617: suggest **no** (lean; DeepSeek p=0.33)

- B: https://github.com/OpenHands/OpenHands/pull/17617
- Repair action: when building a Canvas link or URL that leaves the SPA, the program prefixes the Canvas base path (and resolves against the origin), leaving URLs that already carry an origin unchanged
- Decision path: buildAgentCanvasPath/buildAgentCanvasUrl (src/utils/base-path.ts, read via gh pr diff and gh api) test hasOwnOrigin(path) (scheme regex or '//'), then whether getAgentCanvasBasePath() is non-empty (from import.meta.env.VITE_BASE_PATH or a window-injected value) before prefixing; call sites invoke these helpers unconditionally.
- Why: Call sites (links, toasts, share and export URLs) call the base-path helpers unconditionally; the deciding checks live inside the helpers.
- Evidence: `function absoluteCanvasUrl(path: string) {
  return buildAgentCanvasUrl(path);
}`
- Rule: R7, K1 (gh pr diff)
- Your answer: 

## 14. OpenHands/OpenHands#B18030: suggest **yes** (lean; DeepSeek p=0.6)

- B: https://github.com/OpenHands/OpenHands/pull/18030
- Repair action: when an API request fails with a server response (a response body, now also an SDK HttpError), the program shows the server's readable message or a localized fallback instead of the connection wording or raw transport text
- Decision path: displayInstallError (A's site) now calls B's new getApiOrConnectionErrorMessage unconditionally; that function tests `getApiErrorBody(error) || isSdkHttpError(error)` and then calls getApiErrorMessage (which extracts message/detail/validation/error fields and returns the fallback for a bodiless HttpError), otherwise retrieveAxiosErrorMessage || fallback.
- Why: getApiOrConnectionErrorMessage holds its own if deciding whether to call the separate implementation getApiErrorMessage that extracts the server's message.
- Evidence: `if (getApiErrorBody(error) || isSdkHttpError(error)) {
    return getApiErrorMessage(error, fallback);`
- Rule: R7
- Your answer: 

## 15. OpenHands/OpenHands#B18051: suggest **yes** (lean; DeepSeek p=0.55)

- B: https://github.com/OpenHands/OpenHands/pull/18051
- Repair action: when a failed request has no API response body and is not an SDK HttpError (network failure or timeout), the program returns the shared user-facing connection message or the caller's fallback instead of raw client text
- Decision path: getApiOrConnectionErrorMessage tests hasApiErrorResponse(error) (body or HttpError); in the else branch B now calls getUserFacingConnectionErrorMessage directly instead of retrieveAxiosErrorMessage, falling back to the caller's message.
- Why: The connection wording is produced by the separate function getUserFacingConnectionErrorMessage, which getApiOrConnectionErrorMessage calls only on the branch selected by its own hasApiErrorResponse check.
- Evidence: `if (hasApiErrorResponse(error)) {
    return getApiErrorMessage(error, fallback);
  }
  return getUserFacingConnectionErrorMessage(error) || fallback;`
- Rule: R7
- Your answer: 

## 16. OpenHands/OpenHands#B18228: suggest **yes** (lean; DeepSeek p=0.53)

- B: https://github.com/OpenHands/OpenHands/pull/18228
- Repair action: when the tab boots with a URL that names a registered backend, or (new in B) only an org with the locked cloud backend registered, the program adopts and persists that selection instead of the stored backend
- Decision path: readInitialSelection calls readBackendSelectionFromUrl and B's new readLockedCloudOrgFromUrl (each parses the query string, checks param presence and registered-backend membership, and returns a selection or null); readInitialSelection tests each result in its own if and calls writeStoredActiveBackend.
- Why: readInitialSelection tests the helper result in its own if and then calls the separate persistence function writeStoredActiveBackend that stores the adopted selection.
- Evidence: `if (handedBack) {
    writeStoredActiveBackend(handedBack);
    removeOrgFromCurrentUrl();`
- Rule: prompt location guidance, R7
- Your answer: 

## 17. OpenHands/OpenHands#B18419: suggest **no** (lean; DeepSeek p=0.3)

- B: https://github.com/OpenHands/OpenHands/pull/18419
- Repair action: when a launch would fall back to the legacy agent_settings path for a profile that is restricted (secret_refs array) or whose detail cannot be read, the program keeps the profile id and launches on the server-resolved profile path
- Decision path: All checks sit in resolveConversationLaunch (B moved them there): prefersAgentSettings conditions, then the secret_refs array test with a fail-closed catch, and the final return choosing the launch; launchConversation calls createConversation unconditionally with the resolved launch.
- Why: launchConversation calls resolveConversationLaunch and createConversation unconditionally and only passes the returned launch on; it has no if of its own deciding the restricted-profile case.
- Evidence: `const task = await AgentServerConversationService.createConversation({
    ...options,
    ...launchProfileOptions(launch),`
- Rule: R7
- Your answer: 

## 18. OpenHands/OpenHands#B18491: suggest **no** (lean; DeepSeek p=0.58)

- B: https://github.com/OpenHands/OpenHands/pull/18491
- Repair action: when streamed text extends what is already revealed, the program reveals it progressively on an animation-frame clock (now at a steady reading pace, and also for a finished agent message still being revealed) instead of snapping to the full text
- Decision path: useStreamedText snaps if `!target.startsWith(revealedRef.current)` or requestAnimationFrame is missing, returns if fully revealed, else animates with PACE/MAX_LAG_MS; EventMessageComponent always calls the hook, choosing the delta content or (new in B) the finished agent reply as target, and keeps the streaming bubble while `streamedContent.length < finishedReply.length`.
- Why: EventMessageComponent calls useStreamedText unconditionally (hooks cannot be nested) and only selects the target string; the reveal checks are inside the hook.
- Evidence: `const streamedContent = useStreamedText(
    isStreamingDeltaEvent(event) ? (event.content ?? "") : finishedReply,`
- Rule: R7
- Your answer: 

## 19. OpenHands/OpenHands#B18537: suggest **no** (lean; DeepSeek p=0.68)

- B: https://github.com/OpenHands/OpenHands/pull/18537
- Repair action: when a conversation tab is requested (now also via the in-app navigateToTab), the program broadcasts a panel-reveal request that, at phone width and off the panel page, opens /conversations/:id/panel
- Decision path: navigateToTab (both the canvas-ui and the hook version) calls requestPanelReveal unconditionally, which notifies listeners; useConversationPanelRoute (not shown, described in both PR texts) subscribes only at phone width and navigates only when off the panel page.
- Why: B's new call sites invoke requestPanelReveal unconditionally; the deciding checks (phone width, off panel page) sit in the listener hook that performs the navigation.
- Evidence: `setIsOverviewPanelShown(false);
    requestPanelReveal();`
- Rule: R7, R5
- Your answer: 

## 20. OpenHands/OpenHands#B18817: suggest **yes** (lean; DeepSeek p=0.63)

- B: https://github.com/OpenHands/OpenHands/pull/18817
- Repair action: when building a repository, branch or pull-request link (now for every provider, and for SSH-remote browse links), the program encodes each repository path segment once via encodePathSegment (decode then encode, raw-encode fallback on a malformed escape)
- Decision path: construct* functions call encodeRepositoryPath/encodePathSegment unconditionally on every provider branch; browseUrlFor (changed by B) reuses http(s) remotes as-is and only re-encodes the parsed repository for other schemes; inside encodePathSegment a try/catch on decodeURIComponent selects the fallback.
- Why: browseUrlFor has its own scheme check, changed by B, that decides whether the separate encodePathSegment implementation is called (only for non-http(s) remotes).
- Evidence: `if (/^https?:\/\//i.test(parsed.url)) {`
- Rule: R6, R7
- Your answer: 

## 21. OpenHands/OpenHands#B19144: suggest **no** (lean; DeepSeek p=0.5)

- B: https://github.com/OpenHands/OpenHands/pull/19144
- Repair action: When a cloud sandbox auto-resume request fails, the program retries the resume request (at G+ only for transient errors, a bounded number of times, while the resume is still active).
- Decision path: The retry predicate passed to useMutation (activeResumeKeyRef.current !== null && retryTransientRequest(failureCount, error)) decides each retry; retryTransientRequest is an imported predicate helper (body not shown). The useEffect guards (backendKind, sandbox_status, suppression) decide whether a resume is started at all and are unchanged by B.
- Why: The retry is performed by TanStack through the registered retry option (a framework registration), and B changed only that predicate; the useEffect that calls resumeSandbox decides the resume, not the retry.
- Evidence: `retry: (failureCount, error) => activeResumeKeyRef.current !== null && retryTransientRequest(failureCount, error)`
- Rule: prompt location guidance (framework registrations excluded); S3; R6
- Your answer: 

## 22. OpenHands/OpenHands#B19351: suggest **yes** (lean; DeepSeek p=0.67)

- B: https://github.com/OpenHands/OpenHands/pull/19351
- Repair action: When an environment-sourced user message starts with an SDK steering prefix (empty-response nudge, and at G+ the Stop hook feedback), the program renders it as an informational note instead of a regular chat message.
- Decision path: isCorrectiveNudge (separate predicate) tests event.source === 'environment' and a prefix match against the CORRECTIVE_NUDGE_PREFIXES list; EventMessage (not shown) tests its result and routes to the CorrectiveNudgeMessage component.
- Why: The note rendering is done by a separate component (CorrectiveNudgeMessage) that EventMessage conditionally renders on isCorrectiveNudge's result, per PR A; EventMessage's code is not shown.
- Evidence: `route matching events to it from `EventMessage``
- Rule: taxonomy location 2; R5/K1 (call site inferred from PR text)
- Your answer: 

## 23. OpenHands/OpenHands#B6187: suggest **yes** (lean; DeepSeek p=0.5)

- B: https://github.com/OpenHands/OpenHands/pull/6187
- Repair action: When multi-line CLI input is enabled, the program reads lines until '/exit' and joins them instead of reading a single line.
- Decision path: read_input tests its cli_multiline_input argument and performs the read itself; callers pass config.cli_multiline_input. B's new read_task calls read_input only when no file/task arg is given and stdin is not a TTY.
- Why: B added read_task, which calls the separate read_input only under its own branch (no -f/-t and stdin not a TTY), so a caller's own check decides whether the input reader runs.
- Evidence: `elif not sys.stdin.isatty():
        task_str = read_input(cli_multiline_input)`
- Rule: taxonomy location 2; R6 (caller check added by B); R7
- Your answer: 

## 24. OpenHands/OpenHands#B6913: suggest **no** (lean; DeepSeek p=0.72)

- B: https://github.com/OpenHands/OpenHands/pull/6913
- Repair action: When an event has no tool-call response id (or none matches), the program falls back to the event's own response_id to find its token usage record.
- Decision path: Inline checks in get_token_usage_for_event (tool_call_metadata/model_response presence, tool_response_id, usage_rec is not None, event.response_id); get_token_usage_for_event_id calls it for each earlier event and only stops on a non-None result.
- Why: The fallback decision sits inline in get_token_usage_for_event; the caller invokes it in a loop without an own check that excludes situations (its idx-is-None test is a not-found guard).
- Evidence: `# 2) Fallback to the top-level event.response_id if present
    if event.response_id:`
- Rule: R4; R6
- Your answer: 

## 25. OpenHands/OpenHands#B7739: suggest **no** (lean; DeepSeek p=0.4)

- B: https://github.com/OpenHands/OpenHands/pull/7739
- Repair action: When the dataset is not SWE-Gym, the program uses the official SWE-Bench instance image instead of the OpenHands image.
- Decision path: get_config computes use_swebench_official_image from metadata.dataset and passes it to get_instance_docker_image, which tests the swebench_official_image argument and builds the official image name.
- Why: get_config always calls get_instance_docker_image and only passes the computed flag; it has no own if deciding whether to call it.
- Evidence: `base_container_image = get_instance_docker_image(
        instance['instance_id'],
        swebench_official_image=use_swebench_official_image,`
- Rule: R7
- Your answer: 

## 26. OpenHands/OpenHands#B863: suggest **no** (lean; DeepSeek p=0.43)

- B: https://github.com/OpenHands/OpenHands/pull/863
- Repair action: When the frontend has no locally set value for a setting, the program uses the backend's configured value instead (at G+: on init, keep the FE's non-empty value, otherwise take the BE value).
- Decision path: saveSettings compares each key of newSettings (BE configurations) with oldSettings (store/localStorage) and, with isInit true, keeps oldSettings[key] when it is non-empty; App passes isInit=true once after fetchConfigurations.
- Why: App calls saveSettings and passes the isInit flag; its only own guard (initOnce) prevents StrictMode double rendering and does not decide which settings take the BE value.
- Evidence: `if (initOnce) return;
    initOnce = true;`
- Rule: R7; R6
- Your answer: 

## 27. QwenLM/qwen-code#B10007: suggest **yes** (lean; DeepSeek p=0.35)

- B: https://github.com/QwenLM/qwen-code/pull/10007
- Repair action: when an untracked file (or workspace artifact) is opened, the program refuses to follow a symlink, using O_NOFOLLOW or, where it is missing, an lstat/open/fstat identity check, and for diff reads falls back to a plain open only when identity is unverifiable (inode 0)
- Decision path: openNoFollow tests `typeof noFollowFlag === 'number'`, else refuses symlinks and runs assertSameIdentity (hasVerifiableInode, dev/ino), which throws ELOOP or EUNVERIFIABLE; openUntrackedForDiffRead catches and falls back to open(absPath) only if isUnverifiableIdentityError(error); callers gate on lstat(...).isFile() first.
- Why: The no-follow open is implemented in the separate module no-follow-open.ts, and openUntrackedForDiffRead and getWorkspaceStatus call it, with the diff wrapper's own catch deciding the plain-open fallback.
- Evidence: `try {
    return await openNoFollow(absPath);
  } catch (error) {
    if (!isUnverifiableIdentityError(error)) return undefined;`
- Rule: prompt Caller definition
- Your answer: 

## 28. QwenLM/qwen-code#B10032: suggest **yes** (lean; DeepSeek p=0.47)

- B: https://github.com/QwenLM/qwen-code/pull/10032
- Repair action: When a branch title is picked, the program skips numeric suffixes whose titles are already taken (at G+ also by archived sessions) so no two sessions share a display name.
- Decision path: findSessionTitlesByPrefix (now scanning active and archived via findSessionTitlesByPrefixInState) returns the taken titles that computeUniqueBranchTitle (not shown) checks; B's new retitleIfCollidesWithActive calls computeUniqueBranchTitle only when the unarchived title is held by an active session.
- Why: B added retitleIfCollidesWithActive, which calls the separate computeUniqueBranchTitle (the suffix bump) only under its own collision check during unarchive.
- Evidence: `if (!activeTitles.has(normalizedTitle)) return; ... const uniqueTitle = await computeUniqueBranchTitle(baseName, this);`
- Rule: taxonomy location 2; R6 (check added by B)
- Your answer: 

## 29. QwenLM/qwen-code#B10245: suggest **no** (lean; DeepSeek p=0.72)

- B: https://github.com/QwenLM/qwen-code/pull/10245
- Repair action: When the agent's final text is taken from its message history, the program scans most-recent-first and uses the first non-empty, non-thought assistant message.
- Decision path: lastVisibleAnswer (moved by B into agent-types) checks role === 'assistant', !thought and non-empty text inside its loop and returns that text; ArenaManager's getFinalTextFromTranscript and B's new TeamManager setupEventBridge call it (TeamManager unconditionally, then seeds a pending report if a text was found).
- Why: Callers invoke lastVisibleAnswer without an own check deciding whether to select (TeamManager calls it on every attach; getFinalTextFromTranscript only guards a missing transcript); their later if acts on the result.
- Evidence: `const preAttachReport = this.lastVisibleAnswer(agent);
    if (preAttachReport !== undefined) {`
- Rule: R7; R6
- Your answer: 

## 30. QwenLM/qwen-code#B10315: suggest **no** (lean; DeepSeek p=0.33)

- B: https://github.com/QwenLM/qwen-code/pull/10315
- Repair action: When an agent settles to idle with queued follow-up messages, the program joins them into one prompt, clears the queue and enqueues it to the agent.
- Decision path: The useEffect in AgentQueueFlusher (one mounted per registered agent by the provider, B's new location) checks terminal statuses (drop), then streamingState === Idle, messageQueue.length > 0 and status !== undefined, plus a dedupe ref, and performs the join/clear/enqueue inline.
- Why: The flush decision and the join/clear/enqueue run inline in the flusher's effect; the provider mounts a flusher for every registered agent without an own deciding check.
- Evidence: `const combined = messageQueue.join('\n');
      setAgentMessageQueue(agentId, []);
      interactiveAgent?.enqueueMessage(combined);`
- Rule: R4; R7
- Your answer: 

## 31. QwenLM/qwen-code#B1060: suggest **yes** (lean; DeepSeek p=0.77)

- B: https://github.com/QwenLM/qwen-code/pull/1060
- Repair action: when the bundled ripgrep binary is not available (or the built-in is disabled), the program falls back to the system rg command
- Decision path: performRipgrepSearch passes config.getUseBuiltinRipgrep() to getRipgrepCommand, which tests `if (useBuiltin)` and `if (rgPath && (await fileExists(rgPath)))` (getBuiltinRipgrep returns null on unsupported platform/arch) and otherwise calls getSystemRipgrep(); the caller then throws if the result is null.
- Why: The system-rg detection is a separate function (getSystemRipgrep) that getRipgrepCommand calls only when the bundled path fails its checks.
- Evidence: `// Check for system ripgrep
    return await getSystemRipgrep();`
- Rule: taxonomy def 2, R7
- Your answer: 

## 32. QwenLM/qwen-code#B11084: suggest **no** (lean; DeepSeek p=0.33)

- B: https://github.com/QwenLM/qwen-code/pull/11084
- Repair action: when an ask_user_question answer key is not a canonical in-range decimal index, the program ignores that answer (B moved the parser to trusted-user-answers.ts and reused it to normalize host-confirmed answers for auto classification)
- Decision path: parseAnswerQuestionIndex returns undefined for non-safe-integer, negative, out-of-range or non-canonical keys; normalizeTrustedUserAnswers (new) tests `if (questionIndex === undefined) continue;` and skips; it is reached via TrustedUserAnswers.record from the scheduler when an approved ask_user_question is confirmed.
- Why: Skipping the answer is done inline (continue); no separate function performs the repair, and record/scheduler call normalize without their own if about the index.
- Evidence: `if (questionIndex === undefined) continue;`
- Rule: R7
- Your answer: 

## 33. QwenLM/qwen-code#B12531: suggest **yes** (lean; DeepSeek p=0.7)

- B: https://github.com/QwenLM/qwen-code/pull/12531
- Repair action: when a saved permission or disabled-tool rule names an MCP tool by its pre-normalization (raw or legacy) spelling, the program still matches it to the normalized registered tool (B narrowed this: legacy aliases only with a preserved server boundary, grants guarded against colliding servers, and a restrictive-only fallback for deny/ask lists)
- Decision path: matchesRule's MCP branch picks `restrictive && canonicalCtxToolName.startsWith('mcp__') ? matchesToolPattern(...) : matchesMcpName(...)` and returns false on no match; matchesMcpName/matchesMcpPattern compare the rule against registered, raw and published legacy spellings (resolveLegacyMcpSpelling requires the alias in toolAliases); matchesRestrictiveMcpName is the deny-only fallback; permissionAliases filters aliases with legacyReductionVouchesForServer; hasAmbiguousMcpGrant guards grants (its caller is not shown).
- Why: matchesRule chooses, by the restrictive flag, whether to call matchesToolPattern, which adds the separate restrictive legacy-spelling fallback (matchesRestrictiveMcpName).
- Evidence: `restrictive && canonicalCtxToolName.startsWith('mcp__')
        ? matchesToolPattern(`
- Rule: taxonomy def 2, R7
- Your answer: 

## 34. QwenLM/qwen-code#B12773: suggest **yes** (lean; DeepSeek p=0.68)

- B: https://github.com/QwenLM/qwen-code/pull/12773
- Repair action: When a picked model row carries a base URL, the program persists the auxiliary model selector with the \0baseUrl endpoint suffix so the exact provider endpoint is pinned (at G+ also for fast and compaction models).
- Decision path: encodeAuxModelSelector tests selected.includes('::'), parses the key and appends the suffix when parsed.baseUrl is present; handleSelect calls it under if (isFastModelMode) / isVisionModelMode / compaction / image branches (fast and compaction call sites added by B).
- Why: The encoding is performed by the separate encodeAuxModelSelector, and B added calls to it inside handleSelect's own mode branches (fast, compaction), which decide where the pinning applies.
- Evidence: `if (isFastModelMode) {
        const fastModel = encodeAuxModelSelector(selected);`
- Rule: taxonomy location 2; R6 (call sites added by B)
- Your answer: 

## 35. QwenLM/qwen-code#B12785: suggest **yes** (lean; DeepSeek p=0.58)

- B: https://github.com/QwenLM/qwen-code/pull/12785
- Repair action: When a stale ephemeral worktree holds only disposable content (at G+ also nested build output and symlinks), the program reaps it; any other content, including git-ignored files, keeps it.
- Decision path: The shared predicate worktreeHasWork classifies git status lines (waivers for session marker, disposable output, symlinks; errors count as work); the startup sweep and daemon reaper call removeUserWorktree only when the worktree is ephemeral, stale and has no work.
- Why: The removal is done by the separate removeUserWorktree sink, which the sweep and reaper call only after their own checks (slug pattern, cutoff, worktreeHasWork); the sweep body is only partly shown, so this rests on PR A and the doc comment.
- Evidence: `gate the same destructive sink (`removeUserWorktree(slug, { deleteBranch: true })``
- Rule: taxonomy location 2; R5/K1
- Your answer: 

## 36. QwenLM/qwen-code#B12985: suggest **yes** (lean; DeepSeek p=0.55)

- B: https://github.com/QwenLM/qwen-code/pull/12985
- Repair action: when a list-valued mcp add option (--oauth-scopes, and after B --include-tools/--exclude-tools) is given, the program normalizes it by splitting on commas, trimming and dropping empties, treating a negated-only flag as unset
- Decision path: splitCommaList returns undefined for an omitted flag and unset/empty for a value list with no strings, otherwise splits every string; the handler and addMcpServer call it unconditionally for the three options.
- Why: The normalization is a separate function wired in at the handler and addMcpServer call sites, which B added for include/exclude tools; with no real runtime condition that is where the action is located.
- Evidence: `includeTools: splitCommaList(
          argv['includeTools'] as unknown[] | undefined,
        ),`
- Rule: S6; S4; prompt Caller definition
- Your answer: 

## 37. QwenLM/qwen-code#B13299: suggest **no** (lean; DeepSeek p=0.35)

- B: https://github.com/QwenLM/qwen-code/pull/13299
- Repair action: when a model has a curated output limit in OUTPUT_PATTERNS (after B also via the other dotted/dashed spelling of its version), the program treats it as a known model whose explicit max_tokens is capped at that limit
- Decision path: hasExplicitOutputLimit returns `curatedOutputLimit(normalize(model)) !== undefined`; curatedOutputLimit tests OUTPUT_PATTERNS against the id and its versionSpellingAlias twin; the providers that cap max_tokens on this result are not shown.
- Why: No shown code conditionally calls a separate function that performs the capping; the changed code is the predicate itself.
- Evidence: `export function hasExplicitOutputLimit(model: Model): boolean {`
- Rule: taxonomy def 2
- Your answer: 

## 38. QwenLM/qwen-code#B13437: suggest **yes** (lean; DeepSeek p=0.53)

- B: https://github.com/QwenLM/qwen-code/pull/13437
- Repair action: when plain model text contains recoverable XML-style tool-call blocks (<invoke> or, after B, <function=...>) and no structured tool calls arrived, the program extracts them into functionCall parts and strips them from the text
- Decision path: Caller processStreamResponse (not shown, per A's PR text) guards with hasToolCall === false and containsXmlToolCalls before calling tryRecoverXmlToolCalls; inside, recoverableToolCallBlocks applies TOOL_CALL_PATTERN plus fence/example/nesting filters, and tryRecoverXmlToolCalls checks empty result and the 0.8 prose ratio.
- Why: geminiChat's processStreamResponse conditionally calls the separate tryRecoverXmlToolCalls implementation behind hasToolCall === false, a real exclusion (caller code from A's PR text, not shown).
- Evidence: `checks if `hasToolCall === false` and the accumulated text contains `<invoke name="...">` patterns`
- Rule: R6, R7, K1
- Your answer: 

## 39. QwenLM/qwen-code#B13626: suggest **no** (lean; DeepSeek p=0.37)

- B: https://github.com/QwenLM/qwen-code/pull/13626
- Repair action: when a main-branch CI run fails on attempt 1 and every failed job's annotations match INFRA_FAILURE_SIGNATURES (now including 'failed to be acquired'), the workflow reruns the failed jobs once instead of filing an autofix issue
- Decision path: The 'Detect infrastructure-only failures' step checks RUN_ATTEMPT == '1', greps each failed job's annotations against INFRA_FAILURE_SIGNATURES, and sets infra_only=true only if all match; the rerun_infra job runs on `if: needs.analyze.outputs.infra_only == 'true'`.
- Why: The rerun is gated by a job-level `if` on another job's output, which the prompt excludes from this category.
- Evidence: `if: "${{ needs.analyze.outputs.infra_only == 'true' }}"`
- Rule: prompt Caller exclusion (job-level conditions)
- Your answer: 

## 40. QwenLM/qwen-code#B13833: suggest **no** (lean; DeepSeek p=0.48)

- B: https://github.com/QwenLM/qwen-code/pull/13833
- Repair action: When the execCommand copy fallback runs while focus is inside a dialog or popover layer, the program appends the hidden textarea inside that layer (at G+ also through shadow roots) instead of the document body.
- Decision path: Inline in copyViaExecCommand: walks from document.activeElement (through shadow roots) and uses ancestor.closest('[role=dialog], [data-radix-popper-content-wrapper]'); layer ?? document.body decides the container. writeClipboardText (not shown) calls this fallback when the Clipboard API is unavailable.
- Why: The layer decision and the append are inline in copyViaExecCommand; the caller's Clipboard-API fallback check is unchanged and not shown, and it gates the copy path, not the layer placement.
- Evidence: `const layerContainer = layer ?? document.body;
  layerContainer.appendChild(textarea);`
- Rule: R4; R6
- Your answer: 

## 41. QwenLM/qwen-code#B13952: suggest **yes** (lean; DeepSeek p=0.53)

- B: https://github.com/QwenLM/qwen-code/pull/13952
- Repair action: When a session load response carries replay arrays (at G+ also lifecycleReplay), the program strips skill-detail payloads from each frame before sending it to the browser surface.
- Decision path: omitSkillDetailsFromReplayArrays checks which arrays are present and maps each present array through omitSkillDetailsForSdkSurface, which checks the frame kind and the _meta field.
- Why: The per-frame redaction is done by the separate omitSkillDetailsForSdkSurface, and omitSkillDetailsFromReplayArrays calls it under its own per-array checks, including the lifecycleReplay branch B added.
- Evidence: `...(session.lifecycleReplay
      ? { lifecycleReplay: session.lifecycleReplay.map(omitSkillDetailsForSdkSurface) }`
- Rule: taxonomy location 2; R6 (branch added by B)
- Your answer: 

## 42. QwenLM/qwen-code#B14043: suggest **no** (lean; DeepSeek p=0.63)

- B: https://github.com/QwenLM/qwen-code/pull/14043
- Repair action: When an outgoing Markdown reply exceeds the channel's chunk budget, the program splits it into chunks that keep Markdown structure (code fences closed and reopened), retrying with larger or literal budgets when a split overflows.
- Decision path: splitMarkdown (shared module, B) returns [text] when it fits and has no fences, otherwise splits; attempt() catches candidateOverflow/RangeError and falls back to expanded and literal plans. WeCom's splitMarkdownChunks computes the byte limits and calls it for every non-empty text.
- Why: splitMarkdownChunks calls the shared splitMarkdown for every non-empty text and only passes limits; it has no own check deciding whether splitting runs.
- Evidence: `if (!text) return [];
  ...
  return splitMarkdown(text, {
    targetLength: contentLimit,`
- Rule: R7; R6 (empty guard is defensive)
- Your answer: 

## 43. QwenLM/qwen-code#B14245: suggest **yes** (lean; DeepSeek p=0.47)

- B: https://github.com/QwenLM/qwen-code/pull/14245
- Repair action: When the base URL's host is a DashScope-compatible endpoint (at G+ any *.maas.aliyuncs.com host, not only token-plan.), the program selects the DashScope provider so requests get cache control and DashScope headers.
- Decision path: The static predicate isDashScopeProvider checks authType, missing baseUrl, the parsed hostname against regional hosts, maas, internal, alicloudapi suffixes and a proxy URL match; the provider factory (not shown) uses it to choose the DashScope provider implementation.
- Why: The predicate's result is used by provider setup to choose which provider implementation to install, which the taxonomy counts as caller invoking; the factory code is not shown.
- Evidence: `Determines whether to use the DashScope-compatible provider.`
- Rule: taxonomy location 2 (selects at setup which implementation to install); R5/K1
- Your answer: 

## 44. QwenLM/qwen-code#B14292: suggest **no** (lean; DeepSeek p=0.35)

- B: https://github.com/QwenLM/qwen-code/pull/14292
- Repair action: when a built-in tool writes a workspace file, the program builds a workspace artifact candidate for it; B replaces A's extension whitelist (skip) with an updateOnly candidate for non-artifact-like files or record_as_artifact=false
- Decision path: resolveRecordedWorkspaceFile returns null when recording is disabled, the path cannot be made workspace-canonical, or it has a skipped directory; buildWorkspaceArtifactCandidate returns null on that or on safety checks, then sets updateOnly when the ARTIFACT_KIND_BY_EXTENSION lookup misses or options.recordAsArtifact === false (passed from write_file).
- Why: B removed write_file's own record_as_artifact check; it now calls buildWorkspaceArtifactCandidate on every write, and its later `!artifact.updateOnly` test only decides the reminder text.
- Evidence: `const artifact = buildWorkspaceArtifactCandidate(this.config, file_path, { recordAsArtifact: this.params.record_as_artifact,`
- Rule: R7, taxonomy def 2
- Your answer: 

## 45. QwenLM/qwen-code#B14509: suggest **no** (lean; DeepSeek p=0.33)

- B: https://github.com/QwenLM/qwen-code/pull/14509
- Repair action: When a configured credential key (active or, at G+ in recovery, previous) is missing, not base64 or not 32 bytes, the program rejects it with an error naming the (JSON-escaped) key ID instead of continuing.
- Decision path: decodeKey checks blank and catches the Base64 IllegalArgumentException; the private constructor checks byte length; fromBase64 runs decodeKey for the active key and each previous key, and B's WorkspaceRecoveryCommand now passes the previous-key map.
- Why: The checks and the throws sit in decodeKey and the constructor; fromBase64 and WorkspaceRecoveryCommand call them unconditionally (the null check on previousKeys is defensive).
- Evidence: `AesGcmSecretProtector.fromBase64(options.getCredentialKeyId(), options.getCredentialKey(), options.getPreviousCredentialKeys())`
- Rule: R7; R6
- Your answer: 

## 46. QwenLM/qwen-code#B14681: suggest **yes** (lean; DeepSeek p=0.28)

- B: https://github.com/QwenLM/qwen-code/pull/14681
- Repair action: When a Turn's recovery is blocked (workflow generation lost or, at G+, its parked Runtime execution still unknown), the program parks it and keeps the dispatch sweep from re-driving it.
- Decision path: HarnessCoordinator.fail() decides (recoveryBlocked code, submissionAttempted, unreconciled cancel, workspace, parkUnreconciled, not CANCELLING) and calls parkRuntimeRecovery, which writes RUNTIME_RECOVERY_BLOCKED via the store; findDispatchable's SQL excludes Turns whose error_code is one of the blocked codes.
- Why: B's fail() calls the separate parkRuntimeRecovery/parkTurnForRuntimeRecovery (the park) only under its own checks on the failure.
- Evidence: `if (parkUnreconciled && !"CANCELLING".equals(current.status())) {
                    return parkRuntimeRecovery(current);`
- Rule: taxonomy location 2; R6 (checks added by B)
- Your answer: 

## 47. QwenLM/qwen-code#B15617: suggest **yes** (lean; DeepSeek p=0.7)

- B: https://github.com/QwenLM/qwen-code/pull/15617
- Repair action: When a voice recording starts and the microphone status is denied or prompt (and that status was not already reported), the program appends one notice to the history.
- Decision path: checkVoiceMicPermission (moved by B into the shared usePromptVoiceInput hook) checks the warned-status ref and status === 'denied'/'prompt' and appends the notice; it is handed to useVoiceInput as checkMicrophonePermission, which calls it when a recording starts; B's OpenTUI shell now uses the shared hook.
- Why: Whether the probe-and-notify runs is decided by useVoiceInput, which invokes the separate checkMicrophonePermission callback only when a recording starts (PR A's point: not on warmup); that call site is not shown.
- Evidence: `checkMicrophonePermission: checkVoiceMicPermission,`
- Rule: taxonomy location 2; prompt (event whose firing is the trigger); R5/K1
- Your answer: 

## 48. QwenLM/qwen-code#B16413: suggest **no** (lean; DeepSeek p=0.37)

- B: https://github.com/QwenLM/qwen-code/pull/16413
- Repair action: When an event is an available_commands_update carrying availableSkillDetails in _meta, the program strips those skill bodies (at G+ also before retaining the snapshot in the event ring).
- Decision path: omitAvailableSkillDetails checks commandUpdate (event.type, sessionUpdate kind) and the _meta.availableSkillDetails field, and returns the trimmed event; EventBus.publish/retainCommandSnapshot and the SDK egress call it on every event.
- Why: Per the PR diff (gh pr diff), EventBus calls omitAvailableSkillDetails on every event without its own check; the kind and _meta checks live inside the redactor.
- Evidence: `retained = omitAvailableSkillDetails(event);
      commandSnapshot = isAvailableCommandsEvent(event);`
- Rule: R7; R4; K1 (gh pr diff)
- Your answer: 

## 49. QwenLM/qwen-code#B16532: suggest **no** (lean; DeepSeek p=0.37)

- B: https://github.com/QwenLM/qwen-code/pull/16532
- Repair action: when a session still has event subscribers, the program keeps it out of automatic close (retains it) instead of reclaiming it
- Decision path: The subscriber rule lives in the predicate helper entryIsAutoCloseCandidate, which now exempts channel-sourced entries when the caller passes allowChannelSubscribers; the reaper only tests the helper's result (`if (!entryIsAutoCloseCandidate(...)) continue`) and passes allowChannelSubscribers: true.
- Why: The repair is retaining the session; closeIfChildUnheld is the close path, not a separate implementation of the retention, and the caller only passes a flag.
- Evidence: `void closeIfChildUnheld(entry, {
          trigger: 'idle_timeout',`
- Rule: R7, S3
- Your answer: 

## 50. QwenLM/qwen-code#B17803: suggest **yes** (lean; DeepSeek p=0.32)

- B: https://github.com/QwenLM/qwen-code/pull/17803
- Repair action: when an MCP tool result contains inline media, the program bounds images and clamps inline media (now also for tool-reported error results)
- Decision path: At G+ buildMcpToolResult always calls boundImages and clampInlineMedia for both error and success results; isError only selects which parts are fed in (merged error content), so the action has no runtime condition shown at this site.
- Why: The bounding/clamping is performed by separate functions (boundMcpImageBlocks, clampMcpInlineMedia) that buildMcpToolResult calls; with no runtime condition the location is where the action is wired in.
- Evidence: `const transformedParts = await this.clampInlineMedia(
      transformMcpContentToParts(await this.boundImages(parts, signal)),`
- Rule: S6, prompt Caller invoking
- Your answer: 

## 51. QwenLM/qwen-code#B17863: suggest **yes** (lean; DeepSeek p=0.77)

- B: https://github.com/QwenLM/qwen-code/pull/17863
- Repair action: when AUTO mode would auto-approve an allowed tool call that is a protected self-modification write, a classify-all shell call, or (new) an invocation that requires auto review on allow, the program forces auto-mode classifier review instead of approving
- Decision path: coreToolScheduler and Session compute `approvalMode === AUTO && shouldRequireAutoModeReviewForAllow(invocation, pmCtx, name, config)` inline and branch on `finalPermission === 'allow' && forceAutoReviewForAllow` before calling evaluateAutoMode; the helper (body via gh) ORs requiresAutoReviewOnAllow, shouldForceAutoModeReviewForAllow (protected write paths) and shouldClassifyAllShellForAutoMode.
- Why: The classifier review is performed by evaluateAutoMode (and the new confirmAutomaticReviewOnAllow), called from inside the guarded branch.
- Evidence: `evaluateAutoMode({
                ctx: pmCtx,
                pmForcedAsk,`
- Rule: prompt Caller invoking (check in caller adds Same function too)
- Your answer: 

## 52. QwenLM/qwen-code#B18616: suggest **no** (lean; DeepSeek p=0.58)

- B: https://github.com/QwenLM/qwen-code/pull/18616
- Repair action: when a tool payload is canonical JSON (now also when it carries an explicit language, e.g. exec source) and fits the Markdown budget, the program renders it as a highlighted fenced code block instead of plain text
- Decision path: ToolPayloadBlock tests `(payload.json || payload.language !== undefined) && shown.length <= MAX_MARKDOWN_READ_CHARS`; GenericToolDetails builds the payload with language 'javascript' when getExecSource(tool) returns source (toolName === 'exec' and non-empty source).
- Why: GenericToolDetails renders ToolPayloadBlock without its own if deciding whether to render; it only passes the payload flag.
- Evidence: `<ToolPayloadBlock payload={argumentsPayload} limit={argumentsLimit} />`
- Rule: R7
- Your answer: 

## 53. QwenLM/qwen-code#B18672: suggest **yes** (lean; DeepSeek p=0.3)

- B: https://github.com/QwenLM/qwen-code/pull/18672
- Repair action: when history browsing starts and later returns to the draft, the program remembers and restores the draft's composer tags (now per history kind, including shell mode) and discards them on a fresh panel recall
- Decision path: Arrow handlers call rememberHistoryDraftTags on navigate-up and call restoreHistoryDraftTags under `if (returningToShellDraft)` / `if (returningToPromptDraft)`; the helpers pick the kind from shellModeRef and skip when the stored tags are null; restoreSelectedHistoryMatch clears the current kind's tags.
- Why: Restoring is performed by restoreHistoryDraftTags, which the ArrowDown handler calls under its own if.
- Evidence: `if (returningToShellDraft) {
              restoreHistoryDraftTags();`
- Rule: taxonomy 2
- Your answer: 

## 54. QwenLM/qwen-code#B18885: suggest **yes** (lean; DeepSeek p=0.73)

- B: https://github.com/QwenLM/qwen-code/pull/18885
- Repair action: when a required package patch is not present in node_modules, the build preflight re-runs postinstall and fails with a clear message if it is still missing (now also for the chokidar patch)
- Decision path: preflight tests `!existsSync(inkFrameController) || !hasChokidarPatch()` inline, where hasChokidarPatch checks both handler files exist and contain the patch needle, then calls execSync('npm run postinstall').
- Why: The re-apply is done by the postinstall script (patch-package), which preflight invokes under its own if.
- Evidence: `if (!existsSync(inkFrameController) || !hasChokidarPatch()) {
    execSync('npm run postinstall'`
- Rule: taxonomy 2
- Your answer: 

## 55. QwenLM/qwen-code#B19450: suggest **yes** (lean; DeepSeek p=0.53)

- B: https://github.com/QwenLM/qwen-code/pull/19450
- Repair action: when the title follows the user's language and the selected excerpt cuts off the latest user message, the program prepends a user-language sample (now also on the opening-anchored head path)
- Decision path: tryGenerateSessionTitle sets useConversationLanguage from the output-language preference (missing or 'auto' marker) and chooses flattenToHead vs flattenToTail by anchorOpening (options.preferOpening); each flatten function adds the sample only when preserveUserLanguage and the latest user text does not survive the cut.
- Why: The caller chooses which implementation performs the sample (head vs tail) with its own condition.
- Evidence: `const conversationText = anchorOpening
      ? flattenToHead(selectedHistory, dialog, useConversationLanguage)`
- Rule: R7 (choice of implementation)
- Your answer: 

## 56. QwenLM/qwen-code#B2073: suggest **no** (lean; DeepSeek p=0.77)

- B: https://github.com/QwenLM/qwen-code/pull/2073
- Repair action: when an existing file is overwritten, the program preserves its original BOM (and now its non-UTF-8 encoding) on write-back
- Decision path: writeTextFile tests options.bom and `encoding && !isUtf8CompatibleEncoding(encoding) && iconvEncodingExists(encoding)`; the write/edit tools compute bom/encoding from the existing file (readTextFileWithInfo) only when the file is not new, and pass them as options.
- Why: The callers always call writeTextFile; their isNewFile branch only chooses the flag values passed in.
- Evidence: `.writeTextFile(file_path, fileContent, {
          bom: useBOM,
          encoding: detectedEncoding,`
- Rule: R7
- Your answer: 

## 57. QwenLM/qwen-code#B2078: suggest **no** (lean; DeepSeek p=0.33)

- B: https://github.com/QwenLM/qwen-code/pull/2078
- Repair action: when a markdown command file starts with YAML frontmatter (including empty frontmatter, and now after BOM/CRLF normalization), the program splits and parses it instead of treating the whole file as prompt
- Decision path: parseMarkdownCommand normalizes content, matches the frontmatter regex inline and branches on `if (!match)`; parseYaml runs only for non-empty frontmatter (degenerate guard).
- Why: The frontmatter decision and split are inline; normalizeContent is an unconditional value conversion and parseYaml sits behind a degenerate empty check.
- Evidence: `const match = normalizedContent.match(frontmatterRegex);

  if (!match) {`
- Rule: prompt Step 1 (exclude value conversion), R6
- Your answer: 

## 58. QwenLM/qwen-code#B2368: suggest **yes** (lean; DeepSeek p=0.62)

- B: https://github.com/QwenLM/qwen-code/pull/2368
- Repair action: when /memory show --project or --global is run, the program reads the configured context memory filenames (after B all of them) instead of a hard-coded QWEN.md, showing those that exist and are non-empty
- Decision path: No real runtime condition: each subcommand calls findAllExistingMemoryFiles, which loops over getAllGeminiMdFilenames(), skips files whose read throws, and keeps non-empty contents.
- Why: The action is wired in where the --project and --global subcommands call findAllExistingMemoryFiles.
- Evidence: `const results = await findAllExistingMemoryFiles(workingDir);`
- Rule: S6; prompt Caller definition
- Your answer: 

## 59. QwenLM/qwen-code#B2764: suggest **no** (lean; DeepSeek p=0.25)

- B: https://github.com/QwenLM/qwen-code/pull/2764
- Repair action: when the CLI runs through a symlink, the program resolves the tree-sitter WASM path to the real installed location (now by probing candidates and picking the first that exists)
- Decision path: resolveWasmPath branches inline on the source/transpiled path test, then loops over getWasmCandidateDirs and returns the first candidate where fs.existsSync is true.
- Why: The existence check and choice of path are inline in resolveWasmPath; getWasmCandidateDirs only computes candidate values.
- Evidence: `if (fs.existsSync(candidate)) return candidate;`
- Rule: prompt Step 1 (helpers computing values), R4
- Your answer: 

## 60. QwenLM/qwen-code#B3735: suggest **no** (lean; DeepSeek p=0.35)

- B: https://github.com/QwenLM/qwen-code/pull/3735
- Repair action: when a chat's prompt token count exceeds the compression threshold (and no prior failed attempt, unless forced), the program summarizes the older history into a compressed summary (now per chat, including subagents)
- Decision path: ChatCompressionService.compress gates inline on threshold, hasFailedCompressionAttempt/force and originalTokenCount vs threshold*contextLimit (all passed via opts), then on findCompressSplitPoint's result (empty compress slice or tiny fraction gives NOOP); findCompressSplitPoint's role/functionCall checks (B added the in-flight fallback) decide whether a split exists.
- Why: Callers shown (tryCompressChat) call the compression unconditionally; the deciding checks sit inside compress.
- Evidence: `const info = await this.getChat().tryCompress(
      prompt_id,`
- Rule: R7
- Your answer: 

## 61. QwenLM/qwen-code#B3771: suggest **no** (lean; DeepSeek p=0.62)

- B: https://github.com/QwenLM/qwen-code/pull/3771
- Repair action: when several subagents are shown, the program gives keyboard focus to only one (pending confirmation lock first, now falling back to the first running subagent) instead of all
- Decision path: ToolGroupMessage computes keyboardFocusedSubagentCallId (focus lock ?? first running subagent via isRunningAgent) and isSubagentFocused inline, then passes isFocused to ToolMessage/AgentExecutionDisplay which activates keyboard handling.
- Why: ToolGroupMessage renders ToolMessage for every tool and only passes the isFocused flag.
- Evidence: `isFocused={isSubagentFocused}`
- Rule: R7
- Your answer: 

## 62. QwenLM/qwen-code#B3792: suggest **yes** (lean; DeepSeek p=0.77)

- B: https://github.com/QwenLM/qwen-code/pull/3792
- Repair action: when a tool call carries structured agent execution output, the program routes it to the dedicated AgentToolCall renderer instead of the generic tool card
- Decision path: B moved the routing into a shared getToolCallComponent (webui routing.ts), which tests isAgentExecutionToolCall(toolCall) first and returns AgentToolCall; ToolCallRouter and ChatViewer call it (after the shouldShowToolCall guard) and render the returned component.
- Why: The dedicated rendering is done by the separate AgentToolCall component, which the routing code selects and the router renders.
- Evidence: `const Component = getToolCallComponent(toolCall); return <Component toolCall={toolCall} isFirst={isFirst} isLast={isLast} />;`
- Rule: taxonomy 2 (selects which implementation), R7
- Your answer: 

## 63. QwenLM/qwen-code#B4023: suggest **yes** (lean; DeepSeek p=0.45)

- B: https://github.com/QwenLM/qwen-code/pull/4023
- Repair action: when a prior turn left orphaned trailing user entries (retry, and now an auto-restored cancelled prompt), the program strips them from the in-memory chat history
- Decision path: The Retry path and the AppContainer auto-restore flow (gh: guarded by identity/content checks on the cancelled turn) call GeminiClient.stripOrphanedUserEntriesFromHistory, which delegates to chat.stripOrphanedUserEntriesFromHistory and clears caches only if entries were removed.
- Why: The strip is implemented in GeminiChat and invoked by callers (retry path, auto-restore) whose own checks decide; B added the auto-restore call site.
- Evidence: `geminiClient?.stripOrphanedUserEntriesFromHistory?.();`
- Rule: K1 (gh api AppContainer), taxonomy 2
- Your answer: 

## 64. QwenLM/qwen-code#B4096: suggest **yes** (lean; DeepSeek p=0.3)

- B: https://github.com/QwenLM/qwen-code/pull/4096
- Repair action: when a file is written, the program writes it atomically via a temp file and rename (retrying rename on EPERM/EACCES), now also for Write/Edit tool writes
- Decision path: atomicWriteFile has no situation-selecting condition (the EPERM/EACCES retry sits inside renameWithRetry); StandardFileSystemService.writeTextFile now calls atomicWriteFile on all its encoding branches.
- Why: The atomic write is a separate function and B wires it into writeTextFile; with no runtime condition the location is where it is called.
- Evidence: `await atomicWriteFile(filePath, content, { encoding: 'utf-8' });`
- Rule: S6, S4
- Your answer: 

## 65. QwenLM/qwen-code#B4153: suggest **yes** (lean; DeepSeek p=0.62)

- B: https://github.com/QwenLM/qwen-code/pull/4153
- Repair action: when a subagent's model selector resolves to a concrete model (bare id, authType:model, or fast, now with cross-auth resolution), the program builds a dedicated per-agent content generator instead of inheriting the parent
- Decision path: buildRuntimeContentGeneratorView calls resolveModelOverride -> resolveModelId (inherit -> undefined, fast -> fastModel, bare id -> auth type via configured models) and returns early when it is undefined, else calls createRuntimeContentGeneratorView.
- Why: The per-agent generator is built by createRuntimeContentGeneratorView, called after the function's own check of the resolved model.
- Evidence: `if (!resolvedModel) {
      return undefined;
    }`
- Rule: taxonomy 2
- Your answer: 

## 66. QwenLM/qwen-code#B4172: suggest **yes** (lean; DeepSeek p=0.53)

- B: https://github.com/QwenLM/qwen-code/pull/4172
- Repair action: when the auto-memory recall has not settled, the program proceeds without it so the main request is not blocked, and aborts the pending recall on early-return and cleanup paths
- Decision path: Recall prefetch starts only when getManagedAutoMemoryEnabled() on UserQuery/Cron; tryConsumeMemoryPrefetch returns null unless the handle has settled and is unconsumed; early-return paths (max turns, token limit, arena signal, resetChat) call cancelPendingMemoryPrefetch.
- Why: Aborting is done by cancelPendingMemoryPrefetch, which guarded early-return and cleanup paths call; consuming is done by tryConsumeMemoryPrefetch called at the turn sites.
- Evidence: `this.cancelPendingMemoryPrefetch();`
- Rule: taxonomy 2
- Your answer: 

## 67. QwenLM/qwen-code#B4308: suggest **no** (lean; DeepSeek p=0.27)

- B: https://github.com/QwenLM/qwen-code/pull/4308
- Repair action: when the input has a Tab consumer (autocomplete, now also followup suggestion, ghost text or search), the program blocks the Windows Tab fallback from cycling the approval mode
- Decision path: useAutoAcceptIndicator's key handler checks shouldBlockTab() before cycling (body not shown; A added it); AppContainer passes shouldBlockTab: () => hasTabConsumer, which InputPrompt reports via onTabConsumerChange.
- Why: AppContainer only passes the flag callback into the hook; it has no if of its own deciding whether cycling runs.
- Evidence: `const showAutoAcceptIndicator = useAutoAcceptIndicator({`
- Rule: R7
- Your answer: 

## 68. QwenLM/qwen-code#B4909: suggest **yes** (lean; DeepSeek p=0.77)

- B: https://github.com/QwenLM/qwen-code/pull/4909
- Repair action: when an extracted extension archive has no supported manifest at its root but a single top-level directory that holds one, the program flattens it by moving that directory's files up and removing the directory
- Decision path: flattenSingleExtensionDirectory checks root manifest, entry count <= 2, a lone directory, and the manifest inside it (via hasSupportedExtensionSourceManifest over SUPPORTED_EXTENSION_MANIFESTS), then a collision check; extractArchiveFile calls it after isSupportedArchivePath, and checkForExtensionUpdate calls extractArchiveFile only when isSupportedArchivePath(source).
- Why: checkForExtensionUpdate (and extractArchiveFile) decide with their own isSupportedArchivePath check whether to call the extraction path that performs the flattening.
- Evidence: `if (isSupportedArchivePath(installMetadata.source)) {`
- Rule: R7, R6
- Your answer: 

## 69. QwenLM/qwen-code#B5038: suggest **no** (lean; DeepSeek p=0.6)

- B: https://github.com/QwenLM/qwen-code/pull/5038
- Repair action: when a tool call repeats a call id already handled (same batch, or now a provider id already answered in an earlier round), the program skips executing it and answers with a synthetic duplicate result
- Decision path: processToolCallBatch filters by seenBatchCallIds (exempting structured_output when --json-schema is active) and then by handledProviderToolCallIds.has(providerCallId) inline before execution.
- Why: The suppression is inline in processToolCallBatch; createDuplicateProviderToolCallResponse only builds the reply message.
- Evidence: `if (!handledProviderToolCallIds.has(requestInfo.providerCallId)) {`
- Rule: prompt Step 1 (building messages excluded)
- Your answer: 

## 70. QwenLM/qwen-code#B5709: suggest **no** (lean; DeepSeek p=0.8)

- B: https://github.com/QwenLM/qwen-code/pull/5709
- Repair action: when a session-list cursor is invalid (non-finite, now also negative, whitespace-only or above MAX_SAFE_INTEGER), the program rejects the request with an invalid-params / invalid-cursor error
- Decision path: parseAcpSessionListCursor and parseSessionCursor contain the compound check (`trimmed === '' || !Number.isFinite(parsed) || parsed < 0 || parsed > MAX_SAFE_INTEGER`) and throw themselves; callers invoke them unconditionally or behind a null guard.
- Why: The callers call the parse functions unconditionally (ACP) or behind a defensive null guard (REST), so no caller check decides which cursors are rejected.
- Evidence: `if (options?.cursor != null) {
    numericCursor = parseSessionCursor(options.cursor);`
- Rule: R6, R7
- Your answer: 

## 71. QwenLM/qwen-code#B6033: suggest **yes** (lean; DeepSeek p=0.55)

- B: https://github.com/QwenLM/qwen-code/pull/6033
- Repair action: when tagged-thinking parsing is enabled for the response (now for DashScope glm-* effective models), the program converts <think> content into thought parts and keeps provider reasoning only if no tagged thought was produced
- Decision path: convertOpenAITextToParts tests requestContext.responseParsingOptions?.taggedThinkingTags and then calls taggedThinkingParser.parse or parseTaggedThinkingText; the options come from provider.getResponseParsingOptions(effectiveModel) (isGlmModel) set in createRequestContext.
- Why: The tag parsing is performed by TaggedThinkingParser/parseTaggedThinkingText, called after the check; createRequestContext also installs the parser only when the option is on.
- Evidence: `isStreaming && responseParsingOptions?.taggedThinkingTags
        ? new TaggedThinkingParser()`
- Rule: taxonomy 2
- Your answer: 

## 72. QwenLM/qwen-code#B6234: suggest **no** (lean; DeepSeek p=0.75)

- B: https://github.com/QwenLM/qwen-code/pull/6234
- Repair action: when a response is truncated at MAX_TOKENS, the program runs multi-turn continuation recovery (now also directly when escalation would be a no-op)
- Decision path: sendMessageStream branches inline on `lastError === null && lastFinishReason === MAX_TOKENS && !maxTokensEscalated && !hasUserMaxTokensOverride` (override from samplingParams or the QWEN_CODE_MAX_OUTPUT_TOKENS env, gh), then loops while recoveryFinishReason is MAX_TOKENS and recoveryCount < limit, skipping turns with a functionCall.
- Why: The recovery (push recovery message, re-send) is inline; makeApiCallAndProcessStream is the generic API call, not a separate repair implementation.
- Evidence: `self.history.push(
              createUserContent([
                { text: buildOutputRecoveryMessage(lastEntry) },`
- Rule: prompt Caller invoking
- Your answer: 

## 73. QwenLM/qwen-code#B6370: suggest **yes** (lean; DeepSeek p=0.65)

- B: https://github.com/QwenLM/qwen-code/pull/6370
- Repair action: when an ACP read is rejected as outside the workspace (or symlink escape) and the path is under an allowed local read root (now also /tmp and env-listed roots), the program falls back to a local file read
- Decision path: AcpFileSystemService.readTextFile (gh) catches the ACP error, tests isLocalReadFallbackErrorKind(errorKind) and getLocalReadFallbackPath (real path under one of options.localReadRoots), then calls this.fallback.readTextFile; the roots list is built by buildAcpLocalReadRoots and passed in at setup.
- Why: The fallback read is performed by the separate fallback FileSystemService, called inside the guarded branch.
- Evidence: `return await this.fallback.readTextFile({
            ...params,
            path: fallbackPath,`
- Rule: K1, taxonomy 2
- Your answer: 

## 74. QwenLM/qwen-code#B6421: suggest **yes** (lean; DeepSeek p=0.72)

- B: https://github.com/QwenLM/qwen-code/pull/6421
- Repair action: when the streaming pending buffer's estimated rendered height exceeds the commit budget, the program commits finished chunks (up to a blank-line boundary) into scrollback
- Decision path: useGeminiStream's loop calls fitPendingSlice (returns keptLines/clipped; B changed the table height estimate), breaks when not clipped, searches back from keptLines for a blank line and breaks when none is found or the split point is invalid, then calls commitItem.
- Why: The commit is performed by commitItem, called from the loop after its own checks.
- Evidence: `commitItem(
          {
            type: nextPendingType,
            text: beforeText,`
- Rule: taxonomy 2
- Your answer: 

## 75. QwenLM/qwen-code#B6683: suggest **yes** (lean; DeepSeek p=0.55)

- B: https://github.com/QwenLM/qwen-code/pull/6683
- Repair action: when output is truncated at MAX_TOKENS, the program re-sends an escalated or continuation-recovery stream; B makes those follow-up streams retry (rollback + delay + RETRY) when they throw InvalidStreamError such as a leaked protocol tag
- Decision path: Outer guard in the send generator `lastError === null && lastFinishReason === MAX_TOKENS && !maxTokensEscalated && !hasUserMaxTokensOverride`, then `shouldEscalateMaxOutputTokens` / the recovery while-loop (finish reason MAX_TOKENS, count < limit, hasFunctionCall skip) call the local streamWithInvalidStreamRetries, whose catch tests `instanceof InvalidStreamError` and `retryCount >= maxRetries`; processStreamResponse throws InvalidStreamError when `protocolTagDetector.leaked` (B dropped the !hasToolCall exemption).
- Why: The retry is implemented in the separate streamWithInvalidStreamRetries generator, and the escalation if-branch and recovery while-loop decide whether to call it.
- Evidence: `if (shouldEscalateMaxOutputTokens) { ... for await (const event of streamWithInvalidStreamRetries(() => ({`
- Rule: prompt location guidance (Caller invoking), R7
- Your answer: 

## 76. QwenLM/qwen-code#B7028: suggest **no** (lean; DeepSeek p=0.53)

- B: https://github.com/QwenLM/qwen-code/pull/7028
- Repair action: when ACP setModel persists a model selection, the program writes model.baseUrl as the disambiguator: the resolved route's baseUrl for a route selector, otherwise an empty-string tombstone that clears a stale one
- Decision path: In Session.setModel, `if (options.persistDefault ?? true)` gates persistence; inside, `resolvedRoute && !resolvedRoute.isRuntime ? (resolvedRoute.baseUrl ?? '') : ''` decides tombstone vs baseUrl; resolvedRoute comes from resolveAcpModelOption over config.getAllConfiguredModels().
- Why: The decision is an inline ternary at the settings.setValue call inside setModel; setValue is a plain setter, not a separate repair implementation chosen by a caller's if.
- Evidence: `'model.baseUrl',
        resolvedRoute && !resolvedRoute.isRuntime
          ? (resolvedRoute.baseUrl ?? '')
          : '',`
- Rule: prompt location guidance, R7
- Your answer: 

## 77. QwenLM/qwen-code#B7720: suggest **no** (lean; DeepSeek p=0.5)

- B: https://github.com/QwenLM/qwen-code/pull/7720
- Repair action: when a slash token is typed after other input, the program routes it through the slash suggestion menu with a filtered command list instead of ghost text (now also for stacked skill tokens after a valid skill prefix)
- Decision path: The useMemo in useCommandCompletion finds the mid-input token (findMidInputSlashCommand), computes isStackedSkill via isValidStackedSkillPrefix, isRegularMidInput and the exact-match exclusion, and returns completionMode SLASH plus slashCompletionContext; slashCommandsForCompletion then filters by context and these values are handed to the slash-completion hook.
- Why: The hook computes a mode/context value and a filtered list that the completion machinery consumes; there is no caller if that conditionally invokes a separate repair function.
- Evidence: `slashCompletionContext: isStackedSkill
            ? SlashCompletionContext.STACKED_SKILL
            : SlashCompletionContext.MID_INPUT,`
- Rule: R7
- Your answer: 

## 78. QwenLM/qwen-code#B7864: suggest **no** (lean; DeepSeek p=0.3)

- B: https://github.com/QwenLM/qwen-code/pull/7864
- Repair action: when a shell command contains an unquoted operator (after B also a bare async `&` not in a redirection or arithmetic), the program splits it into separate segments so each is analysed on its own
- Decision path: splitCompoundCommandSegments loops over SHELL_OPERATORS (B added '&') with an inline guard using arithmeticDepth and the isAsyncOperator helper; walkCompoundCommand calls the splitter unconditionally.
- Why: walkCompoundCommand calls the splitter on every command with no check of its own deciding whether the split runs.
- Evidence: `const subCommands = splitCompoundCommandSegments(stripHeredocBodies(command));`
- Rule: R7
- Your answer: 

## 79. QwenLM/qwen-code#B8217: suggest **yes** (lean; DeepSeek p=0.53)

- B: https://github.com/QwenLM/qwen-code/pull/8217
- Repair action: when a fork subagent is created or resumed, the program restricts its execution allowlist so main-session-only or interactive tools (ask_user_question, now also display_image) cannot run, while keeping the declarations
- Decision path: The fork creation paths (createForkSubagent both branches, requestedExecutionAllowedTools, createResumedForkSubagent) call buildForkExecutionAllowlist and the new resolveForkExecutionAllowedTools, which tests `advertisedToolNames.includes(ToolNames.DISPLAY_IMAGE)` and filters it out.
- Why: The stripping is done by separate helper functions, and the fork-specific creation/resume code (the place that restricts the repair to forks) calls them, including B's new call sites.
- Evidence: `executionAllowedTools: resolveForkExecutionAllowedTools(
        runtime.toolNames,`
- Rule: prompt location guidance (Caller invoking), S4
- Your answer: 

## 80. QwenLM/qwen-code#B8418: suggest **no** (lean; DeepSeek p=0.2)

- B: https://github.com/QwenLM/qwen-code/pull/8418
- Repair action: when compression runs with a prompt-cache-capable provider (Anthropic, or after B any USE_OPENAI/QWEN_OAUTH auth), cache control is not disabled and the compaction model is the main model, the program sends the cache-sharing compression request that reuses the main prompt prefix
- Decision path: supportsCompressionCacheSharing/supportsOpenAIPrefixCaching (helpers B changed) decide by enableCacheControl and authType; compress itself (per repo, K1) also requires usesMainModel, a provider token count and that the shared request fits before sending it.
- Why: The cache-sharing request is built and sent inline in compress through the generic generateText client, not a separate repair implementation chosen by a caller.
- Evidence: `promptCacheSharing: true,`
- Rule: taxonomy 2, R7
- Your answer: 

## 81. QwenLM/qwen-code#B8631: suggest **no** (lean; DeepSeek p=0.48)

- B: https://github.com/QwenLM/qwen-code/pull/8631
- Repair action: when an ACP daemon turn exceeds the per-turn tool-call cap (now an adaptive cap with a stuck-repetition signal, plus a global duplicate halt), the program stops the turn and records every call of the batch as skipped
- Decision path: runToolCalls tests `if (recordDaemonToolCalls(...executableCalls))` and then records skipped calls; recordDaemonToolCalls returns early on `loopState.loopDetected`, updates totalToolCalls and per-key repeat counts, and decides via shouldHaltOnTurnToolCallCap(total, maxRepeat, getMaxToolCallsPerTurn(), isMaxToolCallsPerTurnExplicit()) and `!getSkipLoopDetection() && maxToolCallKeyRepeat >= GLOBAL_DUPLICATE_THRESHOLD`.
- Why: runToolCalls performs the stop/skip inline under its own if on a decision returned by recordDaemonToolCalls; that is Same function plus a predicate helper, not a caller invoking a separate repair implementation.
- Evidence: `if (
      recordDaemonToolCalls(
        ...
      )
    ) {
      return await finalizeRunToolResult({`
- Rule: R4, R7
- Your answer: 

## 82. QwenLM/qwen-code#B8763: suggest **yes** (lean; DeepSeek p=0.58)

- B: https://github.com/QwenLM/qwen-code/pull/8763
- Repair action: when an environment key is on the loader/project-env denylist, the program scrubs it from inherited env or rejects it from project .env (B extends the denylist with numbered GIT_CONFIG_KEY/VALUE patterns and makes the process.env scrub reference-counted)
- Decision path: scrubInheritedLoaderEnv loops over keys and deletes those for which isLoaderEnvKey is true; runQwenServeImpl calls it on baseEnv under `if (process.env['DEV'] !== 'true')` and calls acquireInheritedLoaderEnvScrub for process.env; isHardcodedProjectEnvExclusion tests the hardcoded set and B's new regex pattern list.
- Why: runQwenServeImpl calls the separate scrub implementation under its own DEV check, which excludes dev-harness launches from the base-env scrub.
- Evidence: `if (process.env['DEV'] !== 'true') {
    scrubInheritedLoaderEnv(baseEnv);
  }`
- Rule: R6, R7
- Your answer: 

## 83. QwenLM/qwen-code#B9992: suggest **yes** (lean; DeepSeek p=0.77)

- B: https://github.com/QwenLM/qwen-code/pull/9992
- Repair action: when the managed auto-memory recall prefetch fails or is aborted, the program logs it and falls back to an empty recall result so the turn is not blocked (B moves this into beginManagedAutoMemoryRecall and also starts it from ACP turns)
- Decision path: beginManagedAutoMemoryRecall returns unless managed memory is available and enabled, then the recall promise's catch distinguishes AbortError and returns EMPTY_RELEVANT_AUTO_MEMORY_RESULT; sendMessageStream calls it only in the UserQuery/Cron branch, and (per PR text) the ACP Session calls it for fresh user turns.
- Why: The recall-with-fallback is now a separate method, called only from the messageType UserQuery/Cron branch and from ACP fresh-turn code (new call site per PR text).
- Evidence: `messageType === SendMessageType.UserQuery ||
        messageType === SendMessageType.Cron
      ) {
        this.beginManagedAutoMemoryRecall(`
- Rule: prompt location guidance (Caller invoking), R1, S4
- Your answer: 

## 84. aaif-goose/goose#B11109: suggest **yes** (lean; DeepSeek p=0.37)

- B: https://github.com/aaif-goose/goose/pull/11109
- Repair action: when a provider response body is read after the total request deadline was lifted, the program bounds the read (error bodies by the response deadline; B adds a 16 MiB byte limit and applies the bounded read to non-streaming JSON success bodies too)
- Decision path: read_response_body_with_limit matches the ResponseDeadline extension (Some -> timeout_at, None -> plain read) and rejects when a chunk exceeds the remaining limit; handle_status calls it only when `!status.is_success()`, and provider non-streaming branches (`if self.supports_streaming { ... } else { read_json_response(...) }`) call read_json_response.
- Why: The bounded read is implemented in separate functions (read_response_body_with_limit / read_json_response) that callers invoke under their own checks: handle_status on a non-success status and providers in the non-streaming branch.
- Evidence: `} else {
                let json: serde_json::Value = read_json_response(response).await?;`
- Rule: prompt location guidance (Caller invoking), R7
- Your answer: 

## 85. aaif-goose/goose#B12979: suggest **no** (lean; DeepSeek p=0.37)

- B: https://github.com/aaif-goose/goose/pull/12979
- Repair action: when an OpenRouter model has no exact catalog row, the program uses the context length OpenRouter reports (B adds fallbacks through the base model after stripping a trailing :variant tag)
- Decision path: In OpenRouterProvider::get_context_limit's resolver closure: `if let Some((canonical, false)) = &canonical` returns the exact catalog limit; otherwise it looks up the live exact id, then the catalog base row, then the live base id; maybe_get_canonical_model_with_variant_fallback decides exact vs base fallback (only for provider == "openrouter") and strip_openrouter_variant splits the id at ':'.
- Why: The fallback chain is written inline in the get_context_limit closure; get_or_fetch_models only supplies data and the resolver's override handling is unchanged control flow, so no caller conditionally invokes a separate repair implementation.
- Evidence: `let models = self.get_or_fetch_models().await?;
                Ok(models
                    .iter()`
- Rule: prompt location guidance (helpers that only compute a value), R6
- Your answer: 

## 86. aaif-goose/goose#B13226: suggest **yes** (lean; DeepSeek p=0.8)

- B: https://github.com/aaif-goose/goose/pull/13226
- Repair action: when the models endpoint returns an error object, the program classifies it by its type into a specific ProviderError (auth, rate limit, credits, server, now context length)
- Decision path: fetch_models_from_api checks `json.get("error")` and calls the extracted error_for_type, which matches the error type and returns the ProviderError.
- Why: fetch_models_from_api decides with its own check on the error field and calls the separate error_for_type implementation.
- Evidence: `if let Some(err_obj) = json.get("error").filter(|error| !error.is_null()) {`
- Rule: prompt definition of Caller invoking
- Your answer: 

## 87. aaif-goose/goose#B13239: suggest **yes** (lean; DeepSeek p=0.25)

- B: https://github.com/aaif-goose/goose/pull/13239
- Repair action: when a LiteLLM model appears in the cached /model/info data, the program uses its reported capabilities (prompt caching, and now vision) instead of the fallback default
- Decision path: model_info(name) finds the model in the cached get_or_fetch_models() list; supports_cache_control returns its flag (else name heuristic) and stream applies breakpoints under `!prompt_cache_disabled() && supports_cache_control(...)`; for vision, stream checks `supports_vision.is_none()`, fills it from model_info, and passes the config to create_request.
- Why: stream has its own checks (`supports_vision.is_none()`, `!prompt_cache_disabled()`) that decide whether to call the separate model_info / supports_cache_control lookups.
- Evidence: `if effective_model_config.supports_vision.is_none() {
            effective_model_config.supports_vision = self
                .model_info(`
- Rule: taxonomy def 2, R7
- Your answer: 

## 88. aaif-goose/goose#B5741: suggest **yes** (lean; DeepSeek p=0.55)

- B: https://github.com/aaif-goose/goose/pull/5741
- Repair action: when stored OAuth credentials for an MCP server exist and still refresh, the program reuses them instead of redoing the browser OAuth flow, clearing them otherwise (B moves persistence into a CredentialStore installed on the AuthorizationManager so refreshed tokens are saved too)
- Decision path: oauth_flow installs GooseCredentialStore via set_credential_store, then `if auth_manager.initialize_from_store().await?` (store load returns None when the secret is missing) and `if auth_manager.refresh_token().await.is_ok()` decide reuse; otherwise credential_store.clear() and the full flow, ending with credential_store.save(...).
- Why: Persistence and clearing are implemented by GooseCredentialStore, which oauth_flow installs on the AuthorizationManager and calls (clear/save) under its own initialize/refresh checks.
- Evidence: `auth_manager.set_credential_store(credential_store.clone());

    if auth_manager.initialize_from_store().await? {`
- Rule: taxonomy def 2 (selects which implementation to install), R7
- Your answer: 

## 89. aaif-goose/goose#B6210: suggest **no** (lean; DeepSeek p=0.3)

- B: https://github.com/aaif-goose/goose/pull/6210
- Repair action: when a deep link arrives before a window/React is ready, the program keeps it as pendingDeepLink and delivers the IPC message when React reports ready (B defers on cold start and sends directly in the react-ready handler)
- Decision path: The open-url handler (guarded by `process.platform !== 'win32'`) sends add-extension/open-shared-session at once only when `existingWindows.length > 0`, otherwise creates a window and leaves pendingDeepLink set; the react-ready handler tests `pendingDeepLink && window` and the URL hostname before sending.
- Why: At G+ the IPC send is written inline in the open-url and react-ready handlers; createChat only opens a window and is not the repair.
- Evidence: `if (pendingDeepLink && window) { ... window.webContents.send('add-extension', pendingDeepLink);`
- Rule: R4, prompt location guidance
- Your answer: 

## 90. aaif-goose/goose#B6347: suggest **yes** (lean; DeepSeek p=0.32)

- B: https://github.com/aaif-goose/goose/pull/6347
- Repair action: when a provider call fails with a retryable error, the program retries with backoff (B adds RequestFailed to the retryable set via a should_retry predicate and retries model fetching through a new retry_operation at the configure call site)
- Decision path: with_retry / retry_operation loop: `if should_retry(&error) && attempts < config.max_retries` then delay and continue; should_retry matches RateLimitExceeded, ServerError and RequestFailed; the configure dialog wraps the model fetch in retry_operation (call site cut; imports and PR title show it).
- Why: B moves model-fetch retry out of the provider into a configure-dialog call to the separate retry_operation implementation (call site cut; import and title support it).
- Evidence: `use goose::providers::{create, providers, retry_operation, RetryConfig};`
- Rule: R1, taxonomy def 2
- Your answer: 

## 91. aaif-goose/goose#B6464: suggest **no** (lean; DeepSeek p=0.33)

- B: https://github.com/aaif-goose/goose/pull/6464
- Repair action: when a CLI session is resumed, the program reloads the extension configs saved in the session (falling back to enabled extensions) so recipe extensions return (B unifies this with new-session resolution and CLI-flag extensions in one load path)
- Decision path: build_session: `if session_config.resume` -> get_session(...).ok().and_then(EnabledExtensionsState::from_extension_data) -> saved extensions, else `unwrap_or_else(get_enabled_extensions)`; new sessions use resolve_extensions_for_new_session(recipe extensions); load_extensions is then called unconditionally.
- Why: load_extensions is called unconditionally with the chosen list; the decision of which configs to restore is inline in build_session.
- Evidence: `let agent_ptr = load_extensions(
        agent,
        extensions_to_load,`
- Rule: prompt location guidance (unconditional call adds no location)
- Your answer: 

## 92. aaif-goose/goose#B7122: suggest **yes** (lean; DeepSeek p=0.53)

- B: https://github.com/aaif-goose/goose/pull/7122
- Repair action: on Windows, the program creates subprocesses with the CREATE_NO_WINDOW flag so no console window flashes (B extracts set_no_window and applies it to many more git/gh commands)
- Decision path: No runtime condition: set_no_window applies the flag under compile-time #[cfg(windows)]; call sites (configure_subprocess, github_recipe commands, etc.) call it unconditionally.
- Why: The flag is set inside the separate set_no_window extension method, and the location is where it is wired in: the command builders that call it, including B's new call sites.
- Evidence: `let status = Command::new("gh")
        .args(["auth", "status"])
        .set_no_window()`
- Rule: S6, taxonomy def 2
- Your answer: 

## 93. aaif-goose/goose#B9737: suggest **no** (lean; DeepSeek p=0.57)

- B: https://github.com/aaif-goose/goose/pull/9737
- Repair action: when goose runs as the desktop app (or the flag is set explicitly), the program resolves PATH from a login shell for extensions and hooks (B makes spawned subagents inherit the parent's setting)
- Decision path: resolve_use_login_shell_path(explicit, platform) returns `explicit.unwrap_or(matches!(platform, GoosePlatform::GooseDesktop))`; Agent::with_config passes the result to ExtensionManager and HookManager; summon now calls `.with_use_login_shell_path(self.context.use_login_shell_path)` on the subagent config.
- Why: Summon and with_config only pass the resolved flag into the agent/extension manager; no caller if decides whether to call a separate repair implementation.
- Evidence: `)
        .with_use_login_shell_path(self.context.use_login_shell_path);`
- Rule: R7
- Your answer: 

## 94. anomalyco/opencode#B14912: suggest **no** (lean; DeepSeek p=0.5)

- B: https://github.com/anomalyco/opencode/pull/14912
- Repair action: when a file path is normalized, the program strips the project root prefix (case-insensitively on Windows) and leading ./ or / (B compares separator-agnostically but keeps native separators, and treats UNC roots as Windows)
- Decision path: normalize() computes `windows = /^[A-Za-z]:/.test(root) || root.startsWith("\\\\")`, canonicalises both strings and slices when canonPath starts with canonRoot at a boundary; then strips ./, .\, / or \; tab/pathFromTab/normalizeDir call normalize.
- Why: The root-stripping decision is inline in normalize; tab and normalizeDir call it unconditionally, and pathFromTab's file:// check only rejects non-path tab values.
- Evidence: `const pathFromTab = (tabValue: string) => {
    if (!tabValue.startsWith("file://")) return
    return normalize(tabValue)`
- Rule: R6, prompt location guidance
- Your answer: 

## 95. anomalyco/opencode#B1762: suggest **yes** (lean; DeepSeek p=0.57)

- B: https://github.com/anomalyco/opencode/pull/1762
- Repair action: when config.instructions lists instruction files, the program finds and loads the matching files into the system prompt (B adds ~ expansion and absolute-path globbing instead of only upward relative globbing)
- Decision path: custom(): `if (config.instructions)` loops; `instruction.startsWith("~/")` expands home; `if (path.isAbsolute(instruction))` scans with Bun.Glob in the file's directory, else calls Filesystem.globUp(instruction, cwd, root).
- Why: custom() picks between two separate file-finding implementations (Bun.Glob scan vs Filesystem.globUp) with its own isAbsolute check.
- Evidence: `if (path.isAbsolute(instruction)) { ... new Bun.Glob(...) ... } else {
          matches = await Filesystem.globUp(`
- Rule: taxonomy def 2
- Your answer: 

## 96. anomalyco/opencode#B20602: suggest **yes** (lean; DeepSeek p=0.72)

- B: https://github.com/anomalyco/opencode/pull/20602
- Repair action: when the preferred shell is unsuitable (denied like fish/nu for acceptable use, or not resolvable), the program falls back to another shell (Windows: pwsh/powershell/git-bash/COMSPEC; else zsh/bash/sh); B adds a configured shell, a META table and an existence check
- Decision path: preferred/acceptable(configShell): `if (configShell) return select(configShell[, {acceptable:true}])` else select(process.env.SHELL); select tests `file && (!opts?.acceptable || ok(file))` (ok reads META deny), then resolve(file) (stat/which), then `process.platform === "win32"` -> win()[0] else fallback(); Pty.create uses `input.command || Shell.preferred(cfg.shell)`.
- Why: preferred/acceptable call the separate select implementation under their own configShell check, and Pty.create calls Shell.preferred only when no command was given.
- Evidence: `export function preferred(configShell?: string) {
  if (configShell) return select(configShell)
  return defaultPreferred()`
- Rule: taxonomy def 2
- Your answer: 

## 97. anomalyco/opencode#B25573: suggest **yes** (lean; DeepSeek p=0.57)

- B: https://github.com/anomalyco/opencode/pull/25573
- Repair action: when an OpenAI codex model is configured, the program offers only the supported reasoning-effort variants (no 'none'); B moves this into openaiReasoningEfforts and also applies it to Cloudflare AI Gateway models routed to openai/
- Decision path: openaiReasoningEfforts tests `id.includes("codex")` (and 5.2/5.3) and returns the restricted list; variants() calls it under `case "@ai-sdk/openai"` and, new in B, under `case "ai-gateway-provider"` when `model.api.id.startsWith("openai/")`, after the reasoning-capability and model-family exclusions.
- Why: variants() calls the separate openaiReasoningEfforts under its own provider switch case and the new openai/ prefix check.
- Evidence: `if (model.api.id.startsWith("openai/")) {
        const efforts = openaiReasoningEfforts(model.api.id, model.release_date)`
- Rule: taxonomy def 2, S4
- Your answer: 

## 98. anomalyco/opencode#B25596: suggest **no** (lean; DeepSeek p=0.53)

- B: https://github.com/anomalyco/opencode/pull/25596
- Repair action: when a server password is set (from the caller's credentials or OPENCODE_SERVER_PASSWORD), the program builds a Basic Authorization header and attaches it to the client's requests (worker fetch: only if no Authorization header is present)
- Decision path: ServerAuth.header tests `password = credentials?.password ?? Flag.OPENCODE_SERVER_PASSWORD; if (!password) return undefined`; worker fetch tests `if (auth && !headers[...])` before attaching. acp/run/attach/plugin call ServerAuth.headers(...) unconditionally, passing CLI credentials.
- Why: The callers (acp, run, attach, plugin, worker) call ServerAuth.header/headers unconditionally and only pass credentials along; no caller has its own if deciding whether to call it (R7), and the run.ts attach branch is ordinary control flow, not a repair check.
- Evidence: `const headers = ServerAuth.headers({ password: args.password, username: args.username })`
- Rule: R7, R6, prompt 'calls the action unconditionally does not add a location'
- Your answer: 

## 99. anomalyco/opencode#B25721: suggest **no** (lean; DeepSeek p=0.58)

- B: https://github.com/anomalyco/opencode/pull/25721
- Repair action: when an Azure SDK object offers the responses API and completion URLs are not requested, the program builds the model with sdk.responses(modelID) (B adds fallbacks to messages/chat/languageModel for SDKs such as Anthropic-on-Azure)
- Decision path: selectAzureLanguageModel tests `useChat && sdk.chat`, then `if (sdk.responses)` and calls sdk.responses itself; getModel calls it unconditionally with `Boolean(options?.["useCompletionUrls"])`.
- Why: getModel calls selectAzureLanguageModel unconditionally with no if of its own and installs no alternative implementation.
- Evidence: `return selectAzureLanguageModel(sdk, modelID, Boolean(options?.["useCompletionUrls"]))`
- Rule: R7
- Your answer: 

## 100. anomalyco/opencode#B26268: suggest **yes** (lean; DeepSeek p=0.37)

- B: https://github.com/anomalyco/opencode/pull/26268
- Repair action: when the model is a GPT-5 codex model, the program exposes a restricted set of reasoning-effort variants (no 'none' for older codex; xhigh/none by version)
- Decision path: variants() switches on model.api.npm and (openrouter) `id.includes("gpt")` before calling openaiCompatibleReasoningEfforts / openaiReasoningEfforts; those call the gpt5CodexReasoningEfforts helper (GPT5_FAMILY_RE and 'codex' test, version regex) and return its list `if (codexEfforts)`.
- Why: variants() decides per provider package, and for openrouter by its own `id.includes("gpt")` test that B added, whether to call the effort-computing functions that produce the restricted list.
- Evidence: `(id.includes("gpt") ? openaiCompatibleReasoningEfforts(id) : OPENAI_EFFORTS).map((effort) => [`
- Rule: R7 (caller's own if choosing the implementation), R6 (B added)
- Your answer: 

## 101. anomalyco/opencode#B30482: suggest **yes** (lean; DeepSeek p=0.8)

- B: https://github.com/anomalyco/opencode/pull/30482
- Repair action: when the provider package is SAP AI Core, the program exposes reasoning variants for the model (thinking budgets for anthropic, reasoning_effort for gpt/o-series), now wrapped in modelParams
- Decision path: variants(): `if (!model.capabilities.reasoning) return {}`, the excluded-id list, `switch (model.api.npm)` case sap, then inline `id.includes("anthropic")`, gemini 2.5, gpt/o-regex branches; each branch calls wrapInSapModelParams (and googleThinkingVariants / openaiReasoningEfforts) to build the result.
- Why: B moved the action's new form (routing variants through modelParams) into wrapInSapModelParams and googleThinkingVariants, which variants() calls only inside its sap/model-id branches.
- Evidence: `if (id.includes("gemini") && id.includes("2.5")) {
        return wrapInSapModelParams(googleThinkingVariants(model))`
- Rule: S3, taxonomy location 2
- Your answer: 

## 102. anomalyco/opencode#B43675: suggest **no** (lean; DeepSeek p=0.27)

- B: https://github.com/anomalyco/opencode/pull/43675
- Repair action: when a permission.asked event belongs to the run's session (B: or one of its subagent sessions), the program replies to it (approve once in auto mode, otherwise reject)
- Decision path: Inline in loop(): `event.type === "permission.asked"`, `if (!sessions.has(permission.sessionID)) continue` (sessions set grows on session.created with a tracked parentID), then `if (auto)` choosing the reply.
- Why: The checks and the reply call sit together in loop(); client.permission.reply is the action itself as a single API call, not a separate repair implementation chosen or installed by a caller.
- Evidence: `if (!sessions.has(permission.sessionID)) continue`
- Rule: R4, R7
- Your answer: 

## 103. anomalyco/opencode#B56669: suggest **no** (lean; DeepSeek p=0.73)

- B: https://github.com/anomalyco/opencode/pull/56669
- Repair action: when a Responses stream field arrives as null, the program treats it as absent (decodes it to undefined) instead of failing or passing null downstream; B extends this from namespace to most stream fields
- Decision path: The schema helper optionalNullish decodes with `Option.filter(Predicate.isNotNullish)`, turning null into absent; the StreamItem/TypedEvent schemas apply it to each field (A's inline `item.namespace ?? undefined` in resolveItem was removed).
- Why: The schema fields apply optionalNullish declaratively with no condition of their own; that is per-field data wiring, not a caller check deciding when to run it.
- Evidence: `namespace: optionalNullish(Schema.String),`
- Rule: R7, prompt (no registrations/wiring)
- Your answer: 

## 104. anomalyco/opencode#B60140: suggest **no** (lean; DeepSeek p=0.28)

- B: https://github.com/anomalyco/opencode/pull/60140
- Repair action: when Code Mode source fails to parse with an acorn SyntaxError, the program returns a located ParseError diagnostic instead of acorn's raw message (B also uses this for scanning schedule-check code)
- Decision path: Inside parseProgram's catch: `error instanceof SyntaxError ? decodeAcornError(error) : Option.none()` and `if (Option.isNone(acorn)) throw error`. B exports parseProgram and scanTools calls it after only an empty-code guard, propagating `if (!parsed.ok) return Result.fail(parsed.error)`.
- Why: scanTools calls parseProgram unconditionally apart from a degenerate empty-code guard; it has no own check deciding whether the parse-error repair runs, and the decision stays in parseProgram's catch.
- Evidence: `if (code.trim().length === 0) {
    return Result.fail(...)
  }
  const parsed = parseProgram(code)`
- Rule: R7, R6 (degenerate guard), S4
- Your answer: 

## 105. anomalyco/opencode#B63022: suggest **no** (lean; DeepSeek p=0.57)

- B: https://github.com/anomalyco/opencode/pull/63022
- Repair action: when refreshing a stored OAuth credential, the program re-reads the row under the shared lock and, if the refresh token it holds is no longer current, returns the stored tokens instead of spending it (and discards a save if the row changed meanwhile)
- Decision path: Credential.refresh (moved here by B): `if (current?.value.type !== "oauth") return undefined`, `if (!input.stale(current.value, now))` skip and return stored, then `latest.value.access !== current.value.access || latest.value.refresh !== current.value.refresh` discard. The `stale` predicate is supplied by connectProvider: `stale: (current) => current.refresh === token`.
- Why: connectProvider's refresh calls credentials.refresh unconditionally and passes the stale predicate; it has no if of its own deciding whether to call it.
- Evidence: `credentials
        .refresh(id, {
          stale: (current) => current.refresh === token,`
- Rule: R7
- Your answer: 

## 106. anomalyco/opencode#B6420: suggest **no** (lean; DeepSeek p=0.53)

- B: https://github.com/anomalyco/opencode/pull/6420
- Repair action: when a SKILL.md matches the Claude skills glob under a .claude directory, the program loads it as a skill (B: .claude dirs walked up from the directory to the worktree, plus ~/.claude if it exists)
- Decision path: In Skill.state: Filesystem.up finds `.claude` dirs between Instance.directory and worktree; `if (await exists(globalClaude)) claudeDirs.push(globalClaude)`; CLAUDE_SKILL_GLOB ("skills/**/SKILL.md", changed by B) scanned in each dir; addSkill skips unparsable files.
- Why: state() itself scans and calls addSkill for every glob match with no own if around the call; the dir list is data feeding the loop, not a caller check on a separate action implementation.
- Evidence: `for (const dir of claudeDirs) {
      for await (const match of CLAUDE_SKILL_GLOB.scan({`
- Rule: R7
- Your answer: 

## 107. anomalyco/opencode#B65091: suggest **no** (lean; DeepSeek p=0.43)

- B: https://github.com/anomalyco/opencode/pull/65091
- Repair action: when a page asks for a new tab or window with no user gesture behind it, the program blocks it as a pop-up (deny and show a notice); B lets the person's own middle/modified click on a link count as that gesture
- Decision path: setWindowOpenHandler calls windowOpening (window-open.ts, via gh pr diff) which returns ask/refuse/block/open using popupActivated(report) or linkPressed (owner, press freshness against ACTIVATION_LIFESPAN_MS, link-report URL, disposition, hovered URL); the handler acts on `if (opening.type === "block")`. The `press` it uses is recorded by B in createBrowserPage's input handlers (left/middle button, Enter, not during agent runs).
- Why: The deny and notice are performed inline in the handler; windowOpening is a decision helper, not an action implementation the handler calls conditionally.
- Evidence: `const opening = windowOpening({`
- Rule: R4, R7
- Your answer: 

## 108. anomalyco/opencode#B65208: suggest **no** (lean; DeepSeek p=0.25)

- B: https://github.com/anomalyco/opencode/pull/65208
- Repair action: under full_codemode, the program keeps built-in tools out of Code Mode (as direct tools) for models that are not GPT/Claude; B removes this model condition so built-ins go into Code Mode for every model
- Decision path: At G+ modelTools always returns an empty direct set; Tool.snapshot places a tool in Code Mode when `codeModeEnabled && defaultCodeMode(tool) && !keepDirect?.has(name)`, where keepDirect comes from options.tools passed by SessionContext and defaultCodeMode reads the registration option codemode set from the full_codemode flag (snapshot code read via gh pr diff of A, K1).
- Why: No code on the path conditionally calls a separate function that performs the placement; modelTools only returns sets.
- Evidence: `return { hidden, direct: new Set<string>() }`
- Rule: R7
- Your answer: 

## 109. anomalyco/opencode#B66856: suggest **no** (lean; DeepSeek p=0.67)

- B: https://github.com/anomalyco/opencode/pull/66856
- Repair action: when the ripgrep archive is extracted on a Windows host, the program runs System32 bsdtar by path from the temp dir with a relative archive name instead of PowerShell or PATH tar
- Decision path: B moved the choice into release.ts `extraction()` (via gh pr diff): `if (process.platform === "win32") return { command: <SystemRoot>\System32\tar.exe, args: ["-xf", relative] }`, else unzip/tar by extension. extract() in binary.ts and resolveRipgrep in the build script call extraction() unconditionally and run the returned command.
- Why: extract() and resolveRipgrep call extraction() and run its command with no own if deciding whether the Windows path is used; the choice lives in the helper.
- Evidence: `const command = extraction(archive, dir, config.extension)
        const result = yield* run(command.command, command.args, dir)`
- Rule: R7, K1 (gh pr diff)
- Your answer: 

## 110. anomalyco/opencode#B68008: suggest **yes** (lean; DeepSeek p=0.75)

- B: https://github.com/anomalyco/opencode/pull/68008
- Repair action: when a question arrives while the person is typing, the program drops keys typed less than the pause apart until a pause or click (B: Cmd/Ctrl+Enter is now dropped too)
- Decision path: onMount: `if (!props.composer) return focus(pickFocus())`, then `if (root) guardArrival(root)`. guardArrival: `guarding = performance.now() - typed < TYPING_PAUSE_MS` (else no listener); keydown: `if (!guarding || MODIFIER_KEYS.has(event.key)) return`, `if ((event.ctrlKey || event.metaKey) && event.key !== "Enter") return`, time check, then preventDefault.
- Why: The mount effect calls guardArrival, which installs the key-dropping guard, only for the composer (New question UI) dock, so its own if excludes the classic dock from the repair.
- Evidence: `if (!props.composer) return focus(pickFocus())

    if (root) guardArrival(root)`
- Rule: R7, R6 (excludes a real use case)
- Your answer: 

## 111. anomalyco/opencode#B69000: suggest **yes** (lean; DeepSeek p=0.27)

- B: https://github.com/anomalyco/opencode/pull/69000
- Repair action: when a committed revert (and now a fork) starts from a message boundary, the program keeps or rebuilds the instruction state as it was at that boundary instead of clearing it, clearing only when it cannot be rebuilt
- Decision path: rewind: `if (!state || state.through_seq < boundary) return`; `kept = at(db, sessionID, boundary - 1)`; `if (!kept)` delete, else update through_seq/current_values. at() returns undefined when `seq < state.epoch_start` or a notice lacks a decodable delta. projectFork: `if (event.data.instructions)` then `epoch ? initialize(..., epoch) : initialize(fallback)`.
- Why: projectFork has its own checks (instructions present, epoch found) that decide how it calls InstructionState.initialize, the separate function that seeds the state.
- Evidence: `yield* epoch
      ? InstructionState.initialize(db, event.data.sessionID, epoch.epochStart, epoch.initial, epoch)`
- Rule: taxonomy def 2, R7
- Your answer: 

## 112. anomalyco/opencode#B7251: suggest **yes** (lean; DeepSeek p=0.63)

- B: https://github.com/anomalyco/opencode/pull/7251
- Repair action: when the theme background is transparent and no selectedListItemText is set, the program picks black or white text by the luminance of the background behind the selected item (B: the actual bg passed in, applied to permission prompt options)
- Decision path: selectedForeground: `if (theme._hasSelectedListItemText) return ...`, `if (theme.background.a === 0)` compute contrast from `bg ?? theme.primary`. The permission Prompt (new call site in B) calls it only for the selected option: `option === store.selected ? selectedForeground(theme, theme.warning) : theme.textMuted`.
- Why: B's new call site in the permission Prompt calls selectedForeground only for the selected option, its own condition deciding where the colour repair is applied.
- Evidence: `<text fg={option === store.selected ? selectedForeground(theme, theme.warning) : theme.textMuted}>`
- Rule: R7, R6 (added by B), S4
- Your answer: 

## 113. charmbracelet/crush#B1967: suggest **yes** (lean; DeepSeek p=0.63)

- B: https://github.com/charmbracelet/crush/pull/1967
- Repair action: when the terminal is Apple Terminal or otherwise not known to support capability queries, the program skips sending the XTVERSION and (after B) Kitty graphics capability probes
- Decision path: shouldQueryCapabilities (env TERM_PROGRAM, SSH_TTY, TERM vs kittyTerminals) sets the QueryCapabilities field at setup; UI.Init and the EnvMsg branch of UI.Update test the flag before calling tea.RequestTerminalVersion / timage.RequestCapabilities.
- Why: The probes are separate functions, and Init/Update call them only inside their own `if m.QueryCapabilities` checks (B added the one before RequestCapabilities).
- Evidence: `if m.QueryCapabilities {
			cmds = append(cmds, timage.RequestCapabilities(m.imgCaps.Env))`
- Rule: R7
- Your answer: 

## 114. cline/cline#B10635: suggest **yes** (lean; DeepSeek p=0.58)

- B: https://github.com/cline/cline/pull/10635
- Repair action: when the SAP AI Core model is one of the listed Claude (B: and Nova) models, the program sends the request through the converse-stream endpoint with cache controls and parses the response with the Sonnet-3.7 stream handler (B: caching only if the model supports prompt cache)
- Decision path: Inline in createMessageWithDeployments: `anthropicModels.includes(model.id) || novaModels.includes(model.id)`, then `if (converseStreamModels.includes(model.id))` (B's new list), `enableCaching = model.info.supportsPromptCache === true` choosing applyCacheControlToMessages and passed to prepareSystemMessages; response side `else if (converseStreamModels.includes(model.id)) yield* this.streamCompletionSonnet37(...)`.
- Why: The handler calls separate implementations (Bedrock.applyCacheControlToMessages, streamCompletionSonnet37) only inside its own model-list checks.
- Evidence: `} else if (converseStreamModels.includes(model.id)) {
				yield* this.streamCompletionSonnet37(response.data, model)`
- Rule: taxonomy location 2, R7 (own if)
- Your answer: 

## 115. google-gemini/gemini-cli#B11624: suggest **yes** (lean; DeepSeek p=0.33)

- B: https://github.com/google-gemini/gemini-cli/pull/11624
- Repair action: when a request fails with a quota error for a Google-login user, the program calls the fallback handler and either retries on the fallback model or stops instead of auto-executing
- Decision path: retryWithBackoff catch: `classifiedError = classifyGoogleError(error)` (error-classification layer, body not shown), `instanceof TerminalQuotaError` / `instanceof RetryableQuotaError` with `attempt >= maxAttempts`, then `if (onPersistent429 && authType === AuthType.LOGIN_WITH_GOOGLE)` calling onPersistent429 and `if (fallbackModel)` continue. The UI fallback handler: `config.isInFallbackMode()`, `contentGeneratorConfig.authType !== LOGIN_WITH_GOOGLE`, `error instanceof TerminalQuotaError` (dialog vs stop).
- Why: The retry loop calls the separate fallback implementation (onPersistent429) only under its own checks on error class and auth type.
- Evidence: `if (onPersistent429 && authType === AuthType.LOGIN_WITH_GOOGLE) {
          try {
            const fallbackModel = await onPersistent429(`
- Rule: R7, taxonomy location 2
- Your answer: 

## 116. google-gemini/gemini-cli#B11642: suggest **no** (lean; DeepSeek p=0.8)

- B: https://github.com/google-gemini/gemini-cli/pull/11642
- Repair action: when a directory path starts with %userprofile% or is ~ / ~/..., the program replaces the prefix with the home directory and normalizes the path.
- Decision path: The prefix checks are inside expandHomeDir, which also performs the expansion; B moves it to directoryUtils and reuses it from permissionsCommand, whose only guard is an empty-input check.
- Why: The new caller only skips empty input before calling expandHomeDir; that degenerate guard does not decide which paths are expanded.
- Evidence: `if (!dirPath) {
          targetDirectory = process.cwd();`
- Rule: R6, R7
- Your answer: 

## 117. google-gemini/gemini-cli#B12587: suggest **no** (lean; DeepSeek p=0.6)

- B: https://github.com/google-gemini/gemini-cli/pull/12587
- Repair action: when resizing a PTY throws an error showing the PTY already exited (ESRCH or a message containing 'Cannot resize a pty that has already exited'), the program swallows the error instead of rethrowing.
- Decision path: The error test sits inline in resizePty's catch block and in AppContainer's new catch around resizePty; the isPtyActive and activePtyId guards only decide whether a resize is attempted, not whether an error is ignored.
- Why: The ignore action is inline in each catch; AppContainer's catch is its own same-function check, not a conditional call of a separate ignore implementation.
- Evidence: `e.message.includes('Cannot resize a pty that has already exited')`
- Rule: R7, prompt location rules
- Your answer: 

## 118. google-gemini/gemini-cli#B13010: suggest **yes** (lean; DeepSeek p=0.8)

- B: https://github.com/google-gemini/gemini-cli/pull/13010
- Repair action: when an MCP server's authProviderType is google_credentials (or service account impersonation), the program attaches the matching credential auth provider to the URL transport
- Decision path: createTransport checks `mcpServerConfig.httpUrl || mcpServerConfig.url` (and the noUrl error checks) and calls createAuthProvider, which tests authProviderType and constructs the provider; createUrlTransport picks HTTP vs SSE.
- Why: createTransport calls the separate createAuthProvider only for URL-based servers, under its own if.
- Evidence: `if (mcpServerConfig.httpUrl || mcpServerConfig.url) {
    const authProvider = createAuthProvider(mcpServerConfig);`
- Rule: prompt definition of Caller invoking
- Your answer: 

## 119. google-gemini/gemini-cli#B14456: suggest **no** (lean; DeepSeek p=0.63)

- B: https://github.com/google-gemini/gemini-cli/pull/14456
- Repair action: after memory is refreshed, the program updates the chat's system instruction if the chat is initialized (B: shared refreshMemory, now also used by the a2a server's /memory refresh and add)
- Decision path: refreshMemory calls `config.updateSystemInstructionIfInitialized()` unconditionally after reloading; the check is inferred inside that method from its name. CLI refresh calls refreshMemory under `if (config)`; a2a RefreshMemoryCommand calls it unconditionally; AddMemoryCommand calls it after `if (tool)`.
- Why: refreshMemory and the new a2a commands call the update unconditionally; their only guards (config present, tool found) skip missing values.
- Evidence: `const result = await refreshMemory(context.config);
    return { name: this.name, data: result.content };`
- Rule: R7, R6
- Your answer: 

## 120. google-gemini/gemini-cli#B15049: suggest **yes** (lean; DeepSeek p=0.65)

- B: https://github.com/google-gemini/gemini-cli/pull/15049
- Repair action: when the CLI connects to the IDE companion over HTTP, the program uses a proxy-aware fetch that bypasses the proxy for the IDE server host (B: the actual host chosen, not always 127.0.0.1)
- Decision path: No runtime condition decides whether the bypass applies: establishHttpConnection always builds the transport with `await this.createProxyAwareFetch(ideServerHost)` (only a malformed-port guard before it); getIdeServerHost (container / SSH / devcontainer checks) computes the host value used.
- Why: With no runtime condition the location is where the action is wired in: establishHttpConnection installs the separate createProxyAwareFetch implementation into the transport at setup.
- Evidence: `transport = new StreamableHTTPClientTransport(new URL(serverUrl), {
        fetch: await this.createProxyAwareFetch(ideServerHost),`
- Rule: S6, taxonomy location 2 (selects at setup which implementation to install)
- Your answer: 

## 121. google-gemini/gemini-cli#B15601: suggest **no** (lean; DeepSeek p=0.57)

- B: https://github.com/google-gemini/gemini-cli/pull/15601
- Repair action: when the user picks 'always allow' for a shell command, the program adds an in-memory allow rule whose argsPattern matches the command prefix (B: one whole-word rule per root command, also for ProceedAlways)
- Decision path: ShellToolInvocation.getPolicyUpdateOptions: `outcome === ProceedAlwaysAndSave || outcome === ProceedAlways`, `rootCommands.length > 0` returns commandPrefix; the base class (not shown) sends it as UPDATE_POLICY; createPolicyUpdater tests `if (message.commandPrefix)` and adds prefix rules, else an argsPattern rule.
- Why: getPolicyUpdateOptions only returns options data and createPolicyUpdater is reached through a message-bus subscription (framework registration), so no caller conditionally calls an action implementation.
- Evidence: `messageBus.subscribe(
    MessageBusType.UPDATE_POLICY,`
- Rule: prompt (framework registrations excluded), R7
- Your answer: 

## 122. google-gemini/gemini-cli#B17242: suggest **yes** (lean; DeepSeek p=0.75)

- B: https://github.com/google-gemini/gemini-cli/pull/17242
- Repair action: while slash commands are not loaded, config is not initialized, or (new in B) a session is being resumed, the program hides the input prompt and shows the initialization display
- Decision path: AppContainer computes isInputActive (now including !isResuming from useSessionResume) and passes it with isResuming through UI state; Composer tests `!uiState.slashCommands || !uiState.isConfigInitialized || uiState.isResuming` to render ConfigInitDisplay and `uiState.isInputActive` to render InputPrompt.
- Why: Composer conditionally renders the separate ConfigInitDisplay and InputPrompt components based on its own checks.
- Evidence: `uiState.isResuming) && ( <ConfigInitDisplay message={uiState.isResuming ? 'Resuming session...' : undefined}`
- Rule: taxonomy 2
- Your answer: 

## 123. google-gemini/gemini-cli#B17422: suggest **yes** (lean; DeepSeek p=0.75)

- B: https://github.com/google-gemini/gemini-cli/pull/17422
- Repair action: when a tool name refers to a subagent, the program skips registering it in the subagent's tool registry to prevent recursion (B: also when the tool list is omitted and all parent tools are inherited)
- Decision path: registerToolByName (B's helper that checks and acts): `if (allAgentNames.has(toolName)) return`. create() calls it for string refs under `if (definition.toolConfig)` and, new in B, for every parent tool name in the else branch.
- Why: create() calls registerToolByName under its own toolConfig branch, and B's else branch makes the recursion check run for inherited tools.
- Evidence: `} else {
      // If no tools are explicitly configured, default to all available tools.
      for (const toolName of parentToolRegistry`
- Rule: R7, R6 (added by B), S4
- Your answer: 

## 124. google-gemini/gemini-cli#B17596: suggest **no** (lean; DeepSeek p=0.6)

- B: https://github.com/google-gemini/gemini-cli/pull/17596
- Repair action: when a settings scope holds a deprecated inverted boolean (disableX) without the new key, the program migrates it to enableX with the inverted value
- Decision path: migrateBoolean (B's helper that checks and acts): `typeof oldValue === 'boolean'`, `typeof newValue === 'boolean'`, else sets the inverted value. processScope calls it under presence guards (`if (generalSettings)`, `if (accessibilitySettings)`) and saves via setValue when it returns true.
- Why: processScope calls migrateBoolean behind presence guards only, which skip missing sections and are defensive.
- Evidence: `if (accessibilitySettings) {
        const newAccessibility = { ...accessibilitySettings };
        if (
          migrateBoolean(`
- Rule: R7, R6, R4
- Your answer: 

## 125. google-gemini/gemini-cli#B17813: suggest **yes** (lean; DeepSeek p=0.2)

- B: https://github.com/google-gemini/gemini-cli/pull/17813
- Repair action: when a tool execution is denied by policy, the program returns an error response with the rule's custom deny message (and, new in B, the Plan Mode message in Plan Mode) in both schedulers
- Decision path: Each scheduler tests `decision === PolicyDecision.DENY` and calls the shared getPolicyDenialError, which checks the approval mode and rule?.denyMessage to build the message and error type.
- Why: The schedulers' own DENY check decides whether to call getPolicyDenialError, a separate function that builds the denial message (the repair).
- Evidence: `if (decision === PolicyDecision.DENY) {
      const { errorMessage, errorType } = getPolicyDenialError(`
- Rule: taxonomy def 2; R7
- Your answer: 

## 126. google-gemini/gemini-cli#B18277: suggest **yes** (lean; DeepSeek p=0.77)

- B: https://github.com/google-gemini/gemini-cli/pull/18277
- Repair action: when a settings scope holds deprecated keys, the program migrates them and saves the change (B: read-only system scopes are migrated in memory only and the user is warned)
- Decision path: migrateBoolean tests `typeof oldValue === 'boolean'` / `typeof newValue === 'boolean'`; processScope calls `loadedSettings.setValue(...)` under `if (modified)`; setValue persists only `if (this.isPersistable(settingsFile))` (`!settingsFile.readOnly`); a warning is emitted `if (settingsFile.readOnly && foundDeprecated.length > 0)`.
- Why: processScope calls the separate setValue/save implementation only under its own `if (modified)` test of the migration result.
- Evidence: `if (modified) {
        loadedSettings.setValue(scope, 'general', newGeneral);`
- Rule: R7
- Your answer: 

## 127. google-gemini/gemini-cli#B18295: suggest **yes** (lean; DeepSeek p=0.53)

- B: https://github.com/google-gemini/gemini-cli/pull/18295
- Repair action: when skills are about to be installed (B: or linked), the program shows a security consent prompt describing them and cancels unless the user consents (B: wording switched by isLink)
- Decision path: linkSkill/installSkill: `if (!(await requestConsent(skills, targetDir))) throw`. handleLink's consent callback: `if (consent) return true` else requestConsentNonInteractive; skillsConsentString tests `isLink` to choose Linking/Installing wording.
- Why: B's handleLink callback calls the separate prompt implementation (requestConsentNonInteractive) only when its own `if (consent)` does not skip it.
- Evidence: `if (consent) {
          debugLogger.log('You have consented to the following:');
          debugLogger.log(consentString);
          return true;`
- Rule: R7, R6 (added by B)
- Your answer: 

## 128. google-gemini/gemini-cli#B18470: suggest **no** (lean; DeepSeek p=0.3)

- B: https://github.com/google-gemini/gemini-cli/pull/18470
- Repair action: when an @-included or tool path lies outside the allowed workspace/read paths, the program refuses it (tools return a path error; @-includes are flagged for a read-permission prompt instead of read)
- Decision path: Config.validatePathAccess(path, 'read') (body via gh pr diff: 'read' first checks workspace readable paths, then isPathAllowed) returns an error string; checkPermissions and each tool test it in their own if (checkPermissions also requires fileExists).
- Why: The refusal (error return, list push) is inline; the dialog caller in AppContainer is not shown and no separate action function is called on the decision path.
- Evidence: `permissionsRequired.push(resolvedPathName);`
- Rule: taxonomy def 2; R7
- Your answer: 

## 129. google-gemini/gemini-cli#B18752: suggest **no** (lean; DeepSeek p=0.33)

- B: https://github.com/google-gemini/gemini-cli/pull/18752
- Repair action: when a slash or shell command is submitted while a response is streaming, the program rejects it with 'cannot be queued' instead of submitting (B: reverse-search submissions now go through the same check)
- Decision path: Inline in handleSubmit: `(isSlash || isShell) && streamingState === StreamingState.Responding` then setQueueErrorMessage and return. B's SUBMIT_REVERSE_SEARCH branch now calls handleSubmit instead of handleSubmitAndClear.
- Why: The check and rejection sit together in handleSubmit; the key-matcher branch that calls it is ordinary input control flow, not a check on the repair.
- Evidence: `if (keyMatchers[Command.SUBMIT_REVERSE_SEARCH](key)) {
          ...
          handleSubmit(textToSubmit);`
- Rule: R4, R7, S4
- Your answer: 

## 130. google-gemini/gemini-cli#B19010: suggest **yes** (lean; DeepSeek p=0.77)

- B: https://github.com/google-gemini/gemini-cli/pull/19010
- Repair action: when height is constrained and content overflows, the program truncates history/tool/confirmation content to the available height and shows the Ctrl+O 'show more lines' hint (new in B: also in standard-buffer mode for the last response, with the hint shown only in alternate-buffer mode)
- Decision path: MainContent computes isExpandable (index after the last user prompt) and availableTerminalHeight (`constrainHeight || !isExpandable`) and passes them as props; ToolConfirmationQueue computes availableContentHeight from constrainHeight; ToolGroupMessage computes hasOverflow and renders ShowMoreLines with constrainHeight && isExpandable; ShowMoreLines tests isAlternateBuffer, isOverflowing, constrainHeight and streamingState.
- Why: The truncation and hint are implemented by separate components (HistoryItemDisplay/ToolMessage, ShowMoreLines) that parent components render with their own conditions and chosen props.
- Evidence: `{(borderBottomOverride ?? true) && visibleToolCalls.length > 0 && ( <ShowMoreLines constrainHeight={constrainHeight && !!isExpandable}`
- Rule: taxonomy 2
- Your answer: 

## 131. google-gemini/gemini-cli#B1972: suggest **yes** (lean; DeepSeek p=0.65)

- B: https://github.com/google-gemini/gemini-cli/pull/1972
- Repair action: when Return is pressed with Ctrl/Meta held, after a backslash, or as part of a paste, the program inserts a newline (removing the backslash) instead of submitting the prompt
- Decision path: Inline in InputPrompt.handleInput: key.name === 'return' then `key.ctrl || key.meta || charBefore === '\\' || key.paste`; it then calls buffer.backspace()/buffer.newline(). Earlier `if (!focus) return` and the completion.showSuggestions branch gate all key handling.
- Why: The check in handleInput decides whether to call the separate text-buffer function buffer.newline() that performs the newline insertion.
- Evidence: `if (key.ctrl || key.meta || charBefore === '\\' || key.paste) { ... buffer.newline();`
- Rule: taxonomy def 2; prompt caller-invoking guidance
- Your answer: 

## 132. google-gemini/gemini-cli#B20178: suggest **no** (lean; DeepSeek p=0.52)

- B: https://github.com/google-gemini/gemini-cli/pull/20178
- Repair action: when in plan mode, the program excludes from the model's active tools the tools that policy rules deny (e.g. non-read-only MCP tools, write tools)
- Decision path: PolicyEngine.getExcludedTools evaluates plan.toml rules (mode, annotation match, wildcard tool-name match using the new _serverName-qualified name, and the new global-DENY catch-all over allToolNames) and returns the excluded set; ToolRegistry.getActiveTools/isActiveTool only filter by membership in that set.
- Why: No place on the path conditionally calls a separate implementation of the exclusion; Config.getExcludeTools just forwards to the policy engine.
- Evidence: `const policyExclusions = this.policyEngine.getExcludedTools(
      toolMetadata,
      allToolNames,`
- Rule: taxonomy def 2; R7
- Your answer: 

## 133. google-gemini/gemini-cli#B20205: suggest **yes** (lean; DeepSeek p=0.6)

- B: https://github.com/google-gemini/gemini-cli/pull/20205
- Repair action: before the agent's first model turn, the program waits for MCP server initialization to finish so MCP tools are available
- Decision path: Config.initialize still awaits only when `!this.interactive || this.experimentalZedIntegration`; B adds waitForMcpInit() (awaits the stored promise if set) and calls it unconditionally from a2a loadConfig and Zed Session.prompt.
- Why: B's new call sites in loadConfig and Session.prompt invoke the separate waitForMcpInit() implementation, and those call sites decide in which situations the wait now happens.
- Evidence: `await this.config.waitForMcpInit();`
- Rule: S6; taxonomy def 2; S4
- Your answer: 

## 134. google-gemini/gemini-cli#B20475: suggest **no** (lean; DeepSeek p=0.57)

- B: https://github.com/google-gemini/gemini-cli/pull/20475
- Repair action: when a quota or model-not-found error reaches the fallback handler, the program shows the fallback dialog offering to switch to the fallback model (B removes the OAuth-only guard)
- Decision path: At G+ the fallbackHandler registered in useQuotaAndFallback has no auth-type guard; inside it only the isDialogPending check remains, and the core error path (not shown) invokes the handler.
- Why: B's change is removing a guard inside the handler itself; the handler is installed by registration and its invoker is not shown, so no shown caller decides whether to call it.
- Evidence: `config.setFallbackModelHandler(fallbackHandler);`
- Rule: prompt (framework registration excluded); R6
- Your answer: 

## 135. google-gemini/gemini-cli#B21050: suggest **yes** (lean; DeepSeek p=0.58)

- B: https://github.com/google-gemini/gemini-cli/pull/21050
- Repair action: when MCP context refresh requests arrive in a burst, the program coalesces them (300 ms debounce, trailing re-run) into serialized refreshes of the MCP context
- Decision path: scheduleMcpContextRefresh sets pendingMcpContextRefresh and returns early if isRefreshingMcpContext or pendingRefreshPromise is set, then loops while pending, waiting 300 ms between runs; B switched stopExtension, startExtension, discovery, restart, restartServer and disconnectClient (under its unchanged !skipRefresh guard) from refreshMcpContext() to scheduleMcpContextRefresh().
- Why: B made several callers invoke the separate scheduleMcpContextRefresh() implementation, which brings new situations (extension start/stop, restart, disconnect) under the debounce.
- Evidence: `await this.scheduleMcpContextRefresh();`
- Rule: taxonomy def 2; S4
- Your answer: 

## 136. google-gemini/gemini-cli#B22682: suggest **no** (lean; DeepSeek p=0.27)

- B: https://github.com/google-gemini/gemini-cli/pull/22682
- Repair action: on exit, the program writes a terminal cleanup sequence (now also disabling mouse tracking) so that terminal modes and escape sequences do not leak into the shell
- Decision path: cleanupTerminalOnExit runs on every exit; `process.stdout?.fd !== undefined` only chooses between a synchronous write of TERMINAL_CLEANUP_SEQUENCE and the fallback disable* calls (now including disableMouseEvents()).
- Why: The cleanup runs on every exit; the stdout fd check only selects how the sequence is written, so it is a defensive mechanism choice and not a decision about which situations get the repair.
- Evidence: `if (process.stdout?.fd !== undefined) {
      fs.writeSync(process.stdout.fd, TERMINAL_CLEANUP_SEQUENCE);`
- Rule: S6; R6
- Your answer: 

## 137. google-gemini/gemini-cli#B24282: suggest **yes** (lean; DeepSeek p=0.77)

- B: https://github.com/google-gemini/gemini-cli/pull/24282
- Repair action: when a deprecated experimental setting is present, the program records it as deprecated and migrates it to its new settings path (in memory only for read-only system scopes)
- Decision path: The inner migrateExperimental closure tests `old !== undefined` (B changed it from truthiness) and then pushes to foundDeprecated and calls migrateFn; B added a new migrateExperimental('plan', ...) call, whose callback only migrates if general.plan.enabled is undefined.
- Why: The guarded site calls migrateFn, a separate callback that implements each migration, and B added a new call site for the plan setting.
- Evidence: `migrateFn(old as T);
        modified = true;`
- Rule: taxonomy def 2; prompt (caller with own if adds Same function too)
- Your answer: 

## 138. google-gemini/gemini-cli#B25720: suggest **yes** (lean; DeepSeek p=0.7)

- B: https://github.com/google-gemini/gemini-cli/pull/25720
- Repair action: when an allowed shell command contains redirection (now also command/process substitution or subshells), the program downgrades the policy decision from ALLOW to ASK_USER
- Decision path: check() calls checkShellCommand when `isShellCommand && toolName`, passing rule.allowRedirection; checkShellCommand downgrades if shouldDowngradeForRedirection(command, allowRedirection) and aggregateDecision is ALLOW, skips REDIRECTION_NAMES entries (B extended them) and recursively checks wrapper/sub-commands via check(..., true).
- Why: check() decides with its own `if (isShellCommand && toolName)` whether to call checkShellCommand, the separate function that performs the downgrade, and B added recursive check calls for wrappers and sub-commands.
- Evidence: `if (isShellCommand && toolName) {
          const shellResult = await this.checkShellCommand(`
- Rule: taxonomy def 2; R7
- Your answer: 

## 139. google-gemini/gemini-cli#B29401: suggest **no** (lean; DeepSeek p=0.53)

- B: https://github.com/google-gemini/gemini-cli/pull/29401
- Repair action: when a bundled proxy-agent module does not expose its constructor as a direct named export, the shim resolves it from alternate export shapes and re-exports stable named/default constructors
- Decision path: The esbuild alias map selects the shim for https-proxy-agent/http-proxy-agent (B moved the entries into commonAliases, so other bundle configs get it too); inside the shim, inline typeof checks pick the export shape.
- Why: The shim is chosen by alias entries in a build config map, not by code that calls or conditionally installs an implementation.
- Evidence: `const commonAliases = {
  punycode: 'punycode/',
  'https-proxy-agent': path.resolve(`
- Rule: R7, R12
- Your answer: 

## 140. google-gemini/gemini-cli#B29451: suggest **yes** (lean; DeepSeek p=0.7)

- B: https://github.com/google-gemini/gemini-cli/pull/29451
- Repair action: when compression (or B's new pressure-gated collapse of older tool responses) produces a new history, the program rebuilds the turn list, now reusing existing turn IDs by index, and installs it with chat.setHistory.
- Decision path: tryCompressChat tests the CompressionStatus returned by compressionService.compress (COMPRESSED/CONTENT_TRUNCATED, with newHistory) and, in B's new path, originalTokenCount >= threshold*tokenLimit(model) plus whether collapseOlderFunctionResponses changed the history (which depends on protected turns and the exempt retrieval-tool set).
- Why: tryCompressChat conditionally calls chat.setHistory and the new collapseOlderFunctionResponses under its own ifs.
- Evidence: `if (originalTokenCount >= threshold * modelLimit) {
      const collapsedHistory = collapseOlderFunctionResponses(currentHistory);`
- Rule: R7
- Your answer: 

## 141. google-gemini/gemini-cli#B29581: suggest **no** (lean; DeepSeek p=0.33)

- B: https://github.com/google-gemini/gemini-cli/pull/29581
- Repair action: when an @-command path with a trailing line/column/range suffix does not resolve directly, the program strips the suffix and retries resolving (and uses the base path for ignore checks, extraction and permission checks)
- Decision path: resolveAtCommandPath retries inline after fs.stat fails / nothing resolves, if stripLineNumberSuffix (LINE_NUMBER_SUFFIX_REGEX) returns a different base path; resolveFilePaths, tryExtractPath and checkPermissions reuse the helper; callers invoke resolution unconditionally.
- Why: The retry is a recursive call inside resolveAtCommandPath itself; callers call resolution without a check of their own that decides the strip-and-retry.
- Evidence: `if (strippedPath && strippedPath !== pathName) {
    return resolveAtCommandPath(strippedPath, config, onDebugMessage);`
- Rule: R4, R7
- Your answer: 

## 142. google-gemini/gemini-cli#B29905: suggest **yes** (lean; DeepSeek p=0.73)

- B: https://github.com/google-gemini/gemini-cli/pull/29905
- Repair action: when the CLI exits or gets SIGTERM/SIGINT, the program synchronously writes a terminal-mode reset sequence (now also re-enabling auto-wrap)
- Decision path: detectCapabilities registers cleanupTerminalOnExit on exit/SIGTERM/SIGINT only for TTY stdin/stdout; cleanupTerminalOnExit itself has only a defensive fd check choosing sync write vs fallback.
- Why: detectCapabilities decides at setup (TTY check) whether to install the separate cleanup implementation on exit/signals.
- Evidence: `process.on('exit', cleanupTerminalOnExit);`
- Rule: taxonomy def 2 (setup install); S6
- Your answer: 

## 143. google-gemini/gemini-cli#B5624: suggest **yes** (lean; DeepSeek p=0.72)

- B: https://github.com/google-gemini/gemini-cli/pull/5624
- Repair action: when console messages are emitted in the patched console (new in B: non-interactive mode routes them to stderr), the program redirects them away from normal output and drops debug messages unless debug mode is on
- Decision path: runNonInteractive constructs ConsolePatcher with stderr: true and debugMode from config and calls patch() to install it; the patched method tests params.stderr and `type !== 'debug' || params.debugMode`.
- Why: runNonInteractive chooses and installs the stderr variant of the separate ConsolePatcher implementation at setup.
- Evidence: `const consolePatcher = new ConsolePatcher({ stderr: true, debugMode: config.getDebugMode(), }); ... consolePatcher.patch();`
- Rule: taxonomy 2 (selects implementation at setup), R7
- Your answer: 

## 144. google-gemini/gemini-cli#B6177: suggest **no** (lean; DeepSeek p=0.8)

- B: https://github.com/google-gemini/gemini-cli/pull/6177
- Repair action: when the CLI's cwd is not inside any IDE workspace folder (or the workspace path env is missing/empty), the program marks IDE integration disconnected and aborts connecting
- Decision path: Static IdeClient.validateWorkspacePath (helper) returns {isValid, error} from the env value split on ':' and isSubpath; connect tests !isValid and calls setState(Disconnected) and returns.
- Why: setState is a generic state setter and the abort (return) is inline; no separate repair implementation is conditionally invoked.
- Evidence: `this.setState(IDEConnectionStatus.Disconnected, error, true);`
- Rule: taxonomy def 2
- Your answer: 

## 145. google-gemini/gemini-cli#B7118: suggest **yes** (lean; DeepSeek p=0.37)

- B: https://github.com/google-gemini/gemini-cli/pull/7118
- Repair action: when Kitty protocol is enabled and input starts with a CSI sequence, the program buffers it, parses complete sequences into proper key events (now peeling off several per chunk and covering more key forms) and broadcasts them instead of leaking raw fragments
- Decision path: In handleKeypress: `kittyProtocolEnabled` and `kittySequenceBuffer || key.sequence.startsWith(ESC[) && not paste/focus prefixes`; then parseKittyPrefix (regexes on the sequence) returns a key or null, and the loop broadcasts each parsed prefix; overflow check against MAX_KITTY_SEQUENCE_LENGTH (raised to 32).
- Why: Under its own kitty/CSI guard, handleKeypress calls parseKittyPrefix, the separate function that converts the raw sequence into a key event.
- Evidence: `while (kittySequenceBuffer) {
            const parsed = parseKittyPrefix(kittySequenceBuffer);`
- Rule: taxonomy def 2 (convert function)
- Your answer: 

## 146. google-gemini/gemini-cli#B7634: suggest **yes** (lean; DeepSeek p=0.53)

- B: https://github.com/google-gemini/gemini-cli/pull/7634
- Repair action: when a request hits persistent 429/quota errors, the program falls back to the Flash model (retry or stop according to the handler's intent) instead of auto-running Flash on the current prompt
- Decision path: retryWithBackoff calls onPersistent429Callback (guard `if (!currentAttemptModel) return null`), which calls the new centralized handleFallback (body not shown); it invokes the UI fallbackHandler (checks isInFallbackMode, OAuth authType, isProQuotaExceededError/isGenericQuotaExceededError) and applies the returned intent ('retry' / 'stop' / 'auth').
- Why: Both geminiChat call paths now invoke the separate handleFallback module from the persistent-429 callback, which replaces the duplicated inline handlers.
- Evidence: `if (!currentAttemptModel) return null;
        return await handleFallback(`
- Rule: taxonomy def 2
- Your answer: 

## 147. google-gemini/gemini-cli#B8570: suggest **no** (lean; DeepSeek p=0.3)

- B: https://github.com/google-gemini/gemini-cli/pull/8570
- Repair action: when a citation event arrives and showCitations is not explicitly configured, the program now shows the citation by default (adds an INFO history item)
- Decision path: handleCitationEvent returns early on !showCitations(settings); the changed rule (default true instead of tier check) lives in the helper showCitations.
- Why: The action (addItem of the citation) is inline in the event handler; no separate action implementation is conditionally called.
- Evidence: `addItem({ type: MessageType.INFO, text }, userMessageTimestamp);`
- Rule: taxonomy def 2
- Your answer: 

## 148. openai/codex#B11970: suggest **no** (lean; DeepSeek p=0.3)

- B: https://github.com/openai/codex/pull/11970
- Repair action: when a protected entry (.git, now also .codex and .agents) exists under a writable root in the Windows sandbox, the program adds it to the deny-write paths
- Decision path: Inside the add_writable_root closure in compute_allow_paths: for each name in [".git", ".codex", ".agents"], `if protected_entry.exists()` then add_deny(protected_entry); this runs only under the WorkspaceWrite policy. B also adds separate protect_workspace_agents_dir calls next to the existing .codex ACL protection.
- Why: The changed check (list loop plus exists test) is inline in add_writable_root, which adds the deny path itself; the protect_workspace_agents_dir calls are a parallel ACL mechanism, not the A repair B changed.
- Evidence: `for protected_subdir in [".git", ".codex", ".agents"] {
                    let protected_entry = canonical.join(protected_subdir);
                    if protected_entry.exists() {`
- Rule: S3; R4; prompt 'add second location only when decision is really split'
- Your answer: 

## 149. openai/codex#B12948: suggest **no** (lean; DeepSeek p=0.52)

- B: https://github.com/openai/codex/pull/12948
- Repair action: when an item's content holds inline base64 image data URLs (now also custom tool call outputs), the program replaces the raw base64 payload size with a fixed per-image estimate when estimating tokens
- Decision path: estimate_response_item_model_visible_bytes calls image_data_url_estimate_adjustment, whose match arms (B added CustomToolCallOutput) and base64_data_url_payload_len (data:/image/ base64 test) return payload bytes and image count; the estimator applies the adjustment unless `payload_bytes == 0 || image_count == 0` (history.rs read via gh at the B merge commit).
- Why: The adjustment is applied inline in the estimator; the helpers it calls compute the decision values and do not implement the repair action.
- Evidence: `let (payload_bytes, image_count) = image_data_url_estimate_adjustment(item);
            if payload_bytes == 0 || image_count == 0 {`
- Rule: taxonomy def 2 vs 3; K1 (gh api history.rs)
- Your answer: 

## 150. openai/codex#B15239: suggest **yes** (lean; DeepSeek p=0.58)

- B: https://github.com/openai/codex/pull/15239
- Repair action: when a turn is interrupted (now also when a thread is forked with the Interrupted snapshot mode while the source ends mid-turn), the program appends a model-visible <turn_aborted> marker to history
- Decision path: Live path: `if reason == TurnAbortReason::Interrupted` in the abort routine records interrupted_turn_history_marker(). New fork path (thread_manager.rs, from gh pr diff): `match snapshot { ForkSnapshot::Interrupted => if snapshot_state.ends_mid_turn { append_interrupted_boundary(...) } }`, where ends_mid_turn scans rollout items after the last user message for TurnComplete/TurnAborted events.
- Why: fork_thread decides, with its own snapshot-mode match and ends_mid_turn check, whether to call the separate append_interrupted_boundary function that adds the marker.
- Evidence: `if snapshot_state.ends_mid_turn {
                    append_interrupted_boundary(history, snapshot_state.active_turn_id)`
- Rule: taxonomy def 2; K1 (gh pr diff)
- Your answer: 

## 151. openai/codex#B16041: suggest **yes** (lean; DeepSeek p=0.65)

- B: https://github.com/openai/codex/pull/16041
- Repair action: when an MCP server startup update reports Failed (or a startup round settles with failed/cancelled servers), the program surfaces warnings, now suppressing stale post-settle updates until a full new round is buffered
- Decision path: update_mcp_startup_status: if ignore-mode flag is set, buffers updates and returns unless expected servers all reported (contains_key lookups) with a Starting or lag flag; else warns on Failed via on_warning; finish_mcp_startup (warnings) is called only when complete_when_settled (caller arg) and all expected servers settled.
- Why: update_mcp_startup_status conditionally calls separate warning implementations (on_warning, finish_mcp_startup) under its own checks.
- Evidence: `self.finish_mcp_startup(failed, cancelled);`
- Rule: taxonomy def 2; R7
- Your answer: 

## 152. openai/codex#B19016: suggest **no** (lean; DeepSeek p=0.73)

- B: https://github.com/openai/codex/pull/19016
- Repair action: when the fs sandbox helper runs outside legacy Landlock and a helper executable's parent directory is not already readable, the program adds that directory as a read entry to the sandbox policy (B adds the codex-linux-sandbox alias parent).
- Decision path: run picks the root list (empty under use_legacy_landlock, else helper_read_roots) and always calls add_helper_runtime_permissions; that function skips each root for which file_system_policy.can_read_path_with_cwd returns true.
- Why: run calls add_helper_runtime_permissions unconditionally; its legacy check only chooses the list it passes.
- Evidence: `add_helper_runtime_permissions(&mut file_system_policy, &helper_read_roots, cwd.as_path());`
- Rule: R7
- Your answer: 

## 153. openai/codex#B24351: suggest **yes** (lean; DeepSeek p=0.8)

- B: https://github.com/openai/codex/pull/24351
- Repair action: when the previous list item rendered more than one line (previously: contained a code block), the program inserts a blank separator line before the next list marker
- Decision path: In end_tag(TagEnd::Item): `self.text.lines.len().saturating_sub(start_line_count) > 1` sets the per-list needs_blank flag; start_item takes that flag and calls push_blank_line() when it is set.
- Why: start_item decides with its own `if` on the stored flag whether to call the separate push_blank_line() routine that inserts the separator.
- Evidence: `.map(std::mem::take)
            .unwrap_or(false)
        {
            self.push_blank_line();`
- Rule: taxonomy def 2
- Your answer: 

## 154. openai/codex#B33509: suggest **yes** (lean; DeepSeek p=0.55)

- B: https://github.com/openai/codex/pull/33509
- Repair action: when MCP tool result content holds media (images, now also encrypted text content), the program passes it to the model as content items instead of serialized JSON text
- Decision path: convert_mcp_content_to_items converts each content block and returns Some(items) only if saw_content_item (set for images and, new in B, text blocks with _meta codex/encryptedContent == true); as_function_call_output_payload now calls it first, returns ContentItems early if any EncryptedContent item is present (before the structured_content branch), and otherwise matches Some/None.
- Why: as_function_call_output_payload calls the separate convert_mcp_content_to_items function that builds the media content items, and with its own B-added encrypted-content check decides to return those items ahead of structured content.
- Evidence: `let content_items = convert_mcp_content_to_items(&self.content);
        if content_items.as_ref().is_some_and(|items| {`
- Rule: taxonomy def 2 (convert function); prompt caller guidance
- Your answer: 

## 155. openai/codex#B34385: suggest **no** (lean; DeepSeek p=0.2)

- B: https://github.com/openai/codex/pull/34385
- Repair action: when a response item carries an inline base64 data URL of the matching media type (image/ and now audio/), the program subtracts the base64 payload bytes from the token estimate and adds a per-item estimate
- Decision path: parse_base64_data_url (helper returning Option payload) checks data: scheme, the media-type prefix and the base64 marker; the new audio_data_url_estimate_adjustment matches InputAudio content items and tests the helper result with `if let Some(..)` before accumulating; estimate_response_item_model_visible_bytes calls the adjustment unconditionally.
- Why: estimate_response_item_model_visible_bytes calls the adjustment functions unconditionally, with no if of its own deciding whether to call them.
- Evidence: `let (audio_payload_bytes, audio_replacement_bytes) =
                audio_data_url_estimate_adjustment(item);`
- Rule: R7; prompt (unconditional call adds no location)
- Your answer: 

## 156. openai/codex#B40737: suggest **yes** (lean; DeepSeek p=0.33)

- B: https://github.com/openai/codex/pull/40737
- Repair action: when an MCP tool result has no non-null structured content, the program passes its content to the model as content items (B drops the media-only gate, so text-only results now also become content items)
- Decision path: as_function_call_output_payload always calls convert_mcp_content_to_items (which now returns a Vec, with no saw_content_item gate), returns ContentItems early if any EncryptedContent item is present, returns serialized structured_content as text when that is present and non-null, and otherwise always returns ContentItems.
- Why: The deciding code in as_function_call_output_payload calls the separate convert_mcp_content_to_items implementation and, unless structured content is present, uses its items, which B made unconditional.
- Evidence: `let content_items = convert_mcp_content_to_items(&self.content); ... FunctionCallOutputPayload {
            body: FunctionCallOutputBody::ContentItems(content_items),`
- Rule: taxonomy def 2 (convert function); consistent with B33509
- Your answer: 

## 157. OpenHands/OpenHands#B13980: suggest **no** (sure; DeepSeek p=0.33)

- B: https://github.com/OpenHands/OpenHands/pull/13980
- Repair action: when the model has an openhands/ or litellm_proxy/ prefix and the stored base_url is absent or the SDK default proxy, the program replaces it with the deployment provider base URL if one is configured (now also in /api/v1/users/me)
- Decision path: The new helper resolve_provider_llm_base_url holds all checks (model prefix, user-custom URL, provider URL present) and returns the chosen URL; _configure_llm and _inject_sdk_compat_fields call it unconditionally and use the result directly.
- Why: Both callers call the helper unconditionally and only assign its result; no caller has its own if deciding whether the override applies.
- Evidence: `content['llm_base_url'] = resolve_provider_llm_base_url(model, llm.get('base_url'))`
- Rule: R7
- Your answer: 

## 158. OpenHands/OpenHands#B19436: suggest **yes** (sure; DeepSeek p=0.8)

- B: https://github.com/OpenHands/OpenHands/pull/19436
- Repair action: When a home-page ACP pick is saved, the program writes it to the active ACP profile and propagates a failed profile discovery instead of silently falling back to global agent_settings (fallback only when the list resolves with no active ACP profile).
- Decision path: persistHomeAcpSelection checks activeProfile?.agent_kind === 'acp' after finding the active profile (failure of ensureQueryData propagates); its callers (useSwitchAcpModel and, per B, the new effort hook) call it only when conversationId is null.
- Why: B moved the action into the separate persistHomeAcpSelection, and useSwitchAcpModel's mutationFn calls it only when there is no conversationId (in-conversation picks are switched live instead), a real exclusion.
- Evidence: `if (conversationId) { ... return; } await persistHomeAcpSelection(queryClient, backend.id, orgId, {`
- Rule: taxonomy location 2; R6; R4
- Your answer: 

## 159. OpenHands/OpenHands#B6243: suggest **no** (sure; DeepSeek p=0.32)

- B: https://github.com/OpenHands/OpenHands/pull/6243
- Repair action: When no git patch is available, the program fills the success-check prompt with the default text 'No changes made yet'.
- Decision path: The inline `git_patch or self.default_git_patch` in each template.render call decides the substitution; callers only pass git_patch along (their issues_context/last_message checks guard missing values).
- Why: The substitution is done inline in the render call of the same method; callers pass git_patch without a check of their own deciding the fallback.
- Evidence: `git_patch=git_patch or self.default_git_patch,`
- Rule: R6; taxonomy location 1
- Your answer: 

## 160. QwenLM/qwen-code#B10959: suggest **no** (sure; DeepSeek p=0.3)

- B: https://github.com/QwenLM/qwen-code/pull/10959
- Repair action: When rewind counts user prompts in the API history, the program excludes entries that are only microcompaction media-clear placeholders (TUI), so the count matches the UI turns.
- Decision path: The shared predicate isApiUserPrompt (core) tests role, parts, functionResponse, system reminders and, when options.excludeClearedMediaPlaceholders is set, isClearedMediaPlaceholder; the TUI binding passes TUI_API_USER_PROMPT_OPTIONS, ACP passes its own options; findApiRewindCutPoint/countApiUserPrompts skip non-prompts.
- Why: Callers only pass an options object to the shared classifier; none has its own check deciding whether the exclusion runs.
- Evidence: `export function isUserTextContent(content: Content): boolean {
  return isApiUserPrompt(content, TUI_API_USER_PROMPT_OPTIONS);`
- Rule: R7; R8
- Your answer: 

## 161. QwenLM/qwen-code#B6846: suggest **yes** (sure; DeepSeek p=0.77)

- B: https://github.com/QwenLM/qwen-code/pull/6846
- Repair action: when the primary model is text-only and a vision bridge is configured, the program converts image parts (new in B: rendered PDF pages from read_file) to text via the vision model and reports a notice
- Decision path: Session tests `hasImageParts(parts) && shouldRunVisionBridge(config)` before calling runVisionBridge; B's read_file path computes `preparePdfForVisionBridge = shouldRunVisionBridge(config)`, passes it as an option to processSingleFileContent, then tests result.pdfVisionBridgeCandidate before calling transcribePdfCandidate -> runVisionBridge (read-file.ts read via gh pr diff).
- Why: The conversion is implemented in runVisionBridge, and both Session and B's read_file code call it only after their own gate checks.
- Evidence: `if (!hasImageParts(parts) || !shouldRunVisionBridge(this.config)) { return parts; } ... await runVisionBridge({`
- Rule: R7, taxonomy 2
- Your answer: 

## 162. QwenLM/qwen-code#B6882: suggest **no** (sure; DeepSeek p=0.28)

- B: https://github.com/QwenLM/qwen-code/pull/6882
- Repair action: when markdown would exceed the viewport budget, the program pre-slices it to the rendered-height budget (now also for non-pending content whose caller opts in, such as the exit_plan_mode plan)
- Decision path: MarkdownDisplayInternal computes `(isPending || enforceHeightBudget) && availableTerminalHeight !== undefined` and slices when fitPendingSlice keeps fewer lines; ToolConfirmationMessage only passes `enforceHeightBudget` as a prop, with no own if.
- Why: The caller only passes the enforceHeightBudget flag that MarkdownDisplay tests; it has no if of its own deciding whether to render or slice, so this is Upstream parameter-passing.
- Evidence: `contentWidth={contentWidth}
          ...
          enforceHeightBudget`
- Rule: R7
- Your answer: 

## 163. aaif-goose/goose#B5842: suggest **yes** (sure; DeepSeek p=0.6)

- B: https://github.com/aaif-goose/goose/pull/5842
- Repair action: when the model is a Gemini model, the program converts tool input schemas with gemini_schema::process_map (B widens the match from prefix to substring so names like databricks-gemini-3-pro are covered)
- Decision path: format_tools computes `is_gemini = model_name.contains("gemini")` and calls gemini_schema::process_map only when it is true.
- Why: The schema conversion is done by the separate gemini_schema::process_map, which format_tools calls only under its is_gemini branch.
- Evidence: `let parameters = if is_gemini {
            gemini_schema::process_map(tool.input_schema.as_ref(), None)`
- Rule: taxonomy def 2, prompt location guidance
- Your answer: 

## 164. aaif-goose/goose#B8219: suggest **no** (sure; DeepSeek p=0.35)

- B: https://github.com/aaif-goose/goose/pull/8219
- Repair action: when keyring use is disabled, the program stores secrets in a file instead of the keyring (B also honours GOOSE_DISABLE_KEYRING set in config.yaml)
- Decision path: Config::default chooses SecretStorage::File when `env::var("GOOSE_DISABLE_KEYRING").is_ok() || keyring_disabled_in_config(&config_path)`; the helper reads the YAML and accepts a boolean true or the string "true".
- Why: The storage choice is made inline in Config::default with a predicate helper; no separate repair implementation is conditionally invoked.
- Evidence: `let secrets = if env::var("GOOSE_DISABLE_KEYRING").is_ok()
            || keyring_disabled_in_config(&config_path)`
- Rule: R4
- Your answer: 

## 165. anomalyco/opencode#B28148: suggest **yes** (sure; DeepSeek p=0.8)

- B: https://github.com/anomalyco/opencode/pull/28148
- Repair action: when tool output exceeds the line limit (new in B: or the width-derived character limit), the program collapses it to a preview with a click-to-expand toggle
- Decision path: Each tool component computes maxLines and maxChars (from terminal width, new in B) and calls collapseToolOutput, which compares line and character counts and returns {output, overflow}; the component then tests `expanded() || !collapsed().overflow`.
- Why: The truncation is implemented in the separate collapseToolOutput function, and each component on the decision path calls it and acts on its result.
- Evidence: `const collapsed = createMemo(() => collapseToolOutput(output(), maxLines, maxChars()))`
- Rule: taxonomy 2
- Your answer: 
