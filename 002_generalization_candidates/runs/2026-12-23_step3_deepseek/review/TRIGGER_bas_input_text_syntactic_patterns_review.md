# Input text syntactic patterns (33 items)

Question: does **Input text syntactic patterns** apply to the trigger condition of this event?

## 1. OpenHands/OpenHands#B18228: suggest **no** (lean; DeepSeek p=0.63)

- B: https://github.com/OpenHands/OpenHands/pull/18228
- Repair action: when the tab boots with a URL that names a registered backend, or (new in B) only an org with the locked cloud backend registered, the program adopts and persists that selection instead of the stored backend
- Decision path: readInitialSelection calls readBackendSelectionFromUrl and B's new readLockedCloudOrgFromUrl (each parses the query string, checks param presence and registered-backend membership, and returns a selection or null); readInitialSelection tests each result in its own if and calls writeStoredActiveBackend.
- Why: The query string is parsed with URLSearchParams and the checks are presence lookups on named parameters (has/get), a parse or lookup outcome rather than a lexical pattern.
- Evidence: `if (params.has(BACKEND_QUERY_PARAM)) return null;
  const orgId = params.get(ORG_QUERY_PARAM);`
- Rule: R9, prompt Parse or lookup outcome definition
- Your answer: 

## 2. OpenHands/OpenHands#B18817: suggest **yes** (lean; DeepSeek p=0.38)

- B: https://github.com/OpenHands/OpenHands/pull/18817
- Repair action: when building a repository, branch or pull-request link (now for every provider, and for SSH-remote browse links), the program encodes each repository path segment once via encodePathSegment (decode then encode, raw-encode fallback on a malformed escape)
- Decision path: construct* functions call encodeRepositoryPath/encodePathSegment unconditionally on every provider branch; browseUrlFor (changed by B) reuses http(s) remotes as-is and only re-encodes the parsed repository for other schemes; inside encodePathSegment a try/catch on decodeURIComponent selects the fallback.
- Why: The caller-side decision in browseUrlFor is a regex test on the remote URL's scheme text.
- Evidence: `/^https?:\/\//i.test(parsed.url)`
- Rule: prompt basis guidance (lexical form of input text)
- Your answer: 

## 3. OpenHands/OpenHands#B18821: suggest **no** (lean; DeepSeek p=0.37)

- B: https://github.com/OpenHands/OpenHands/pull/18821
- Repair action: when the user's connected git provider is not one whose repositories automations can clone, the program marks the picker's repositories unsupported (disabled with a 'can't clone yet' note) instead of offering them
- Decision path: isRepositoryProviderUnsupported = `repositoryProvider !== null && !canListProvider(repositoryProvider)`; canListProvider = cloneProviders.includes(provider) (from the service's repoProviders capability, or DEFAULT_CLONE_PROVIDERS) && providerHostKnown (host reported, or provider not in HOST_REQUIRED_PROVIDERS). The separate shorthand-vs-URL provider rule in buildAutomationRepoSources (FULL_GIT_URL_PATTERN) is a second A behaviour that B also touched.
- Why: The unsupported-provider decision reads provider identity, capability lists and the reported host; the URL regex only applies to the other behaviour (choosing a provider for a typed address).
- Evidence: `const canListProvider = (provider: Provider) =>
    cloneProviders.includes(provider) &&
    providerHostKnown(provider, providerHosts[provider]);`
- Rule: S3; prompt basis
- Your answer: 

## 4. QwenLM/qwen-code#B14117: suggest **no** (lean; DeepSeek p=0.42)

- B: https://github.com/QwenLM/qwen-code/pull/14117
- Repair action: when a server's declared extensions provably do not cover the queried file's attributable extension, the program treats the server as irrelevant and excludes it from vetoing a clean diagnostics result
- Decision path: Predicate helper serverDeclaredIrrelevant (with isAttributableDiagnosticExtension and declaredOwnerExtensions) decides; requireReadyHandles, newlyReadyDiagnosticHandles and unreachableDiagnosticServers filter on its result. It reads the URI extension, the alias tables B extended, and server config (languages, extensionToLanguage), optionally restricted by serverName.
- Why: The tests are membership of a file extension (filesystem path) and of configured language ids (R15 Configured); the whitespace regex is on a configured value.
- Evidence: `!/\s/u.test(id) &&`
- Rule: R15
- Your answer: 

## 5. QwenLM/qwen-code#B14265: suggest **yes** (lean; DeepSeek p=0.5)

- B: https://github.com/QwenLM/qwen-code/pull/14265
- Repair action: when a tool call is glob in a Session whose profile declares glob (the /2 search profiles and, after B, the read profile), the program treats the call as pre-approved and does not ask the operator
- Decision path: In approve(): `refusals[index] || skill-catalog || hookPermission allow || !hostedApprovalAsks(approval.settings, request.call.name, globProfile)` then continue; globProfile = isHostedWorkspaceGlobProfile(this.profile), where this.profile is set from the constructor extras.
- Why: Whether a call is pre-approved depends on the tool name the model asked for matching the glob entry (SEARCH_PREAPPROVED_TOOLS); the helper body is cut, but the name is its input.
- Evidence: `const SEARCH_PREAPPROVED_TOOLS: readonly string[] = ['glob']; ... hostedApprovalAsks(approval.settings, request.call.name, globProfile)`
- Rule: prompt basis guidance (lexical form of tool text), R5
- Your answer: 

## 6. QwenLM/qwen-code#B14509: suggest **no** (lean; DeepSeek p=0.43)

- B: https://github.com/QwenLM/qwen-code/pull/14509
- Repair action: When a configured credential key (active or, at G+ in recovery, previous) is missing, not base64 or not 32 bytes, the program rejects it with an error naming the (JSON-escaped) key ID instead of continuing.
- Decision path: decodeKey checks blank and catches the Base64 IllegalArgumentException; the private constructor checks byte length; fromBase64 runs decodeKey for the active key and each previous key, and B's WorkspaceRecoveryCommand now passes the previous-key map.
- Why: The checks are blankness, base64 decode success and byte length of configured values, not lexical patterns of user or tool text.
- Evidence: `if (bytes == null || bytes.length != 32) {`
- Rule: R15
- Your answer: 

## 7. QwenLM/qwen-code#B15089: suggest **yes** (lean; DeepSeek p=0.4)

- B: https://github.com/QwenLM/qwen-code/pull/15089
- Repair action: When a hosted glob call fails (and, after B, when a todo_write call succeeds or fails), the program rewrites absolute runtime paths in the model-facing text to workspace-relative form.
- Decision path: Inline in the executor: the catch block (error path) with entry.toolName === GlobTool.Name / TodoWriteTool.Name picks the rewrite; inside relativizeRootedText the root-is-filesystem-root guard and token-boundary regexes decide which path tokens are stripped.
- Why: Token-boundary regexes on the tool output text decide where an absolute root prefix is stripped.
- Evidence: `const tokenPrefix = new RegExp(`(?<![\\w./\\\\-])${escape(prefix)}`, 'g');`
- Rule: taxonomy basis 6 (tool text lexical form)
- Your answer: 

## 8. QwenLM/qwen-code#B18885: suggest **no** (lean; DeepSeek p=0.58)

- B: https://github.com/QwenLM/qwen-code/pull/18885
- Repair action: when a required package patch is not present in node_modules, the build preflight re-runs postinstall and fails with a clear message if it is still missing (now also for the chokidar patch)
- Decision path: preflight tests `!existsSync(inkFrameController) || !hasChokidarPatch()` inline, where hasChokidarPatch checks both handler files exist and contain the patch needle, then calls execSync('npm run postinstall').
- Why: The needle test reads installed file contents, so the source (filesystem contents) wins over lexical form.
- Evidence: `readFileSync(handler, 'utf8').includes(chokidarPatchNeedle)`
- Rule: R15 analogue (source wins), taxonomy basis 5
- Your answer: 

## 9. QwenLM/qwen-code#B19450: suggest **no** (lean; DeepSeek p=0.6)

- B: https://github.com/QwenLM/qwen-code/pull/19450
- Repair action: when the title follows the user's language and the selected excerpt cuts off the latest user message, the program prepends a user-language sample (now also on the opening-anchored head path)
- Decision path: tryGenerateSessionTitle sets useConversationLanguage from the output-language preference (missing or 'auto' marker) and chooses flattenToHead vs flattenToTail by anchorOpening (options.preferOpening); each flatten function adds the sample only when preserveUserLanguage and the latest user text does not survive the cut.
- Why: The only lexical test is the 'auto' marker on the output-language preference, a configured value.
- Evidence: `parseOutputLanguageMarker(preference ?? '')?.toLowerCase() === 'auto';`
- Rule: R15
- Your answer: 

## 10. QwenLM/qwen-code#B3707: suggest **no** (lean; DeepSeek p=0.45)

- B: https://github.com/QwenLM/qwen-code/pull/3707
- Repair action: when a subagent's model selector is not 'inherit' (or an in-process spawn supplies authOverrides.authType), the program builds a dedicated per-agent ContentGenerator view so the subagent uses the selected model/provider without changing the parent Config
- Decision path: buildRuntimeContentGeneratorView calls parseSubagentModelSelection(config.model) and returns undefined `if (selection.inherits)`, otherwise creates the view; createPerAgentConfig builds it only `if (authOverrides?.authType)`.
- Why: Parsing the selector string is a test on a model/provider name, which the boundary rule assigns to model identity rather than input text patterns.
- Evidence: `const selection = parseSubagentModelSelection(config.model);`
- Rule: prompt basis boundary (model name)
- Your answer: 

## 11. QwenLM/qwen-code#B3723: suggest **no** (lean; DeepSeek p=0.47)

- B: https://github.com/QwenLM/qwen-code/pull/3723
- Repair action: when plan mode is active and the tool's confirmation details are of type 'info' (or the tool is exit_plan_mode/ask_user_question), the program does not block the tool and lets it continue through the normal approval flow
- Decision path: B moved the plan-mode condition into the helper isPlanModeBlocked(isPlanMode, isExitPlanModeTool, isAskUserQuestionTool, confirmationDetails); CoreToolScheduler and Session call it in a one-line if after needsConfirmation(...) and compute the boolean arguments (approval mode, tool-name equality) before the call.
- Why: The tool-name tests are exact identity comparisons on the tool call, not a lexical pattern on user, tool or command text.
- Evidence: `const isExitPlanModeTool = reqInfo.name === 'exit_plan_mode';`
- Rule: prompt basis rules (lexical form only)
- Your answer: 

## 12. QwenLM/qwen-code#B4124: suggest **no** (lean; DeepSeek p=0.45)

- B: https://github.com/QwenLM/qwen-code/pull/4124
- Repair action: when resolving the OpenAI log directory, the program resolves the default or a relative custom directory against the provided working directory instead of process.cwd(), falling back to process.cwd() when none is given
- Decision path: resolveOpenAILogDir (extracted by B and reused by the session paths command) uses `cwd || process.cwd()`, returns the default when !customLogDir, expands '~', and resolves relative paths against baseCwd.
- Why: The '~' prefix test is on a configured value, which R15 assigns to configured settings.
- Evidence: `if (customLogDir === '~' || customLogDir.startsWith('~/')) {`
- Rule: R15
- Your answer: 

## 13. QwenLM/qwen-code#B6250: suggest **no** (lean; DeepSeek p=0.37)

- B: https://github.com/QwenLM/qwen-code/pull/6250
- Repair action: when a streamed chunk replays an already completed tool call id, the parser ignores it instead of appending to the finished call (B extends this to completed no-argument calls with empty buffers)
- Decision path: addChunk tests isKnownId (id lookup in idToIndexMap) and currentDepth === 0; for a non-empty buffer JSON.parse success decides the drop; B's new branch drops when the buffer is empty, the slot already has a name, the incoming chunk carries a name and !chunk.trim().
- Why: The drop is decided by id lookup, buffer completion (parse success / balanced depth), name metadata presence and an emptiness test on the chunk; no lexical pattern on the chunk text selects the cases.
- Evidence: `} else if (this.toolCallMeta.get(actualIndex)?.name && name && !chunk.trim()) {`
- Rule: prompt boundary (emptiness), R9
- Your answer: 

## 14. QwenLM/qwen-code#B7425: suggest **no** (lean; DeepSeek p=0.5)

- B: https://github.com/QwenLM/qwen-code/pull/7425
- Repair action: when a session transcript is about to be deleted, the program salvages its usage summary into usage history first (now also for a co-existing archived copy, best-effort), so deletion still proceeds
- Decision path: removeSessionFiles checks the session-id pattern, whether readProjectSessionHead finds the active or archived transcript, and (B) fs.existsSync(archivedPath) before calling salvageUsageBestEffort and deleting.
- Why: The session-id regex only rejects malformed ids, a degenerate-input guard that does not select real use cases.
- Evidence: `if (!SESSION_FILE_PATTERN.test(`${sessionId}.jsonl`)) { return false; }`
- Rule: R6, K2
- Your answer: 

## 15. QwenLM/qwen-code#B8087: suggest **no** (lean; DeepSeek p=0.43)

- B: https://github.com/QwenLM/qwen-code/pull/8087
- Repair action: when a final GitHub comment write fails with a definite no-write error (403 or 429 with x-ratelimit-remaining 0), the program retries the write and (new in B) persists it as a pending delivery retried on the next connect
- Decision path: isDefiniteNoWriteGithubError (predicate, B changed it) is passed by publishFinalResponse/retryPendingFinalDeliveries as the shouldRetry argument through createIssueComment to githubApi, whose loop tests `attempt === retries || !shouldRetry(err)`; publishFinalResponse's catch also tests `threadId && isDefiniteNoWriteGithubError(err)` before enqueueing.
- Why: The retry decision reads HTTP status and rate-limit headers; the threadId regex only validates format and throws on malformed ids (defensive).
- Evidence: `(e.status === 403 || e.status === 429) &&
    Number(e.response?.headers?.['x-ratelimit-remaining']) === 0`
- Rule: R6 (defensive checks excluded); prompt boundary (error status is Errors)
- Your answer: 

## 16. QwenLM/qwen-code#B8148: suggest **no** (lean; DeepSeek p=0.37)

- B: https://github.com/QwenLM/qwen-code/pull/8148
- Repair action: When a write targets a Qwen self-modification path (settings, rules, commands, agents, skills, hooks, now also fork-profiles), the program routes it to Auto Mode classifier review instead of the fast path, and the classifier prompt lists it as a soft block.
- Decision path: Regex tests on the normalized file path in matchesQwenHomeSurface and the SELF_MODIFICATION_PATH_PATTERNS list, plus the soft-deny prompt text read by the classifier.
- Why: The regexes test file path structure, so the source category (Filesystem paths) applies rather than generic input text.
- Evidence: `/(^|\/)\.qwen\/fork-profiles(?:\/|$)/,`
- Rule: boundary: score what the data is (source wins, as R15)
- Your answer: 

## 17. QwenLM/qwen-code#B8661: suggest **no** (lean; DeepSeek p=0.63)

- B: https://github.com/QwenLM/qwen-code/pull/8661
- Repair action: when an extension directory has no Qwen manifest, the program converts a compatible format (Gemini, Claude, now Qoder) into a Qwen extension before installing or update-checking it
- Decision path: convertCompatibleExtension tests fs.existsSync of the Qwen manifest, isGeminiExtensionConfig, the caller-passed `pluginName`, then fs.existsSync of the Qoder and Claude manifests; checkForExtensionUpdate calls it only when `tempDir !== undefined || installMetadata.originSource === 'Qoder'`.
- Why: The conversion is chosen by manifest file existence, a caller argument and an install-metadata field; no lexical test on user/tool text decides it (the archive check is a path-name test, i.e. filesystem).
- Evidence: `} else if (fs.existsSync(path.join(extensionDir, QODER_PLUGIN_MANIFEST))) {`
- Rule: basis boundary (paths = filesystem)
- Your answer: 

## 18. anomalyco/opencode#B12601: suggest **no** (lean; DeepSeek p=0.58)

- B: https://github.com/anomalyco/opencode/pull/12601
- Repair action: When building a file:// URL from a file path, the program encodes each path segment (B also normalizes backslashes and prefixes Windows drive paths with '/').
- Decision path: encodeFilePath runs on every call with no runtime condition; the drive-letter regex B added only shapes how the path is encoded.
- Why: The encoding runs on every path (no runtime trigger, S6); the drive regex is part of the action's form, and it tests a path anyway.
- Evidence: `if (/^[A-Za-z]:/.test(normalized)) { normalized = "/" + normalized }`
- Rule: S6; S3; boundary source wins
- Your answer: 

## 19. anomalyco/opencode#B20602: suggest **no** (lean; DeepSeek p=0.62)

- B: https://github.com/anomalyco/opencode/pull/20602
- Repair action: when the preferred shell is unsuitable (denied like fish/nu for acceptable use, or not resolvable), the program falls back to another shell (Windows: pwsh/powershell/git-bash/COMSPEC; else zsh/bash/sh); B adds a configured shell, a META table and an existence check
- Decision path: preferred/acceptable(configShell): `if (configShell) return select(configShell[, {acceptable:true}])` else select(process.env.SHELL); select tests `file && (!opts?.acceptable || ok(file))` (ok reads META deny), then resolve(file) (stat/which), then `process.platform === "win32"` -> win()[0] else fallback(); Pty.create uses `input.command || Shell.preferred(cfg.shell)`.
- Why: The deny test looks up the shell executable's basename in the META table; that is a file-name / configured-value check, not the lexical form of user or tool text.
- Evidence: `function ok(file: string) {
  return meta(file)?.deny !== true
}`
- Rule: R15, basis guidance (file names under Filesystem)
- Your answer: 

## 20. anomalyco/opencode#B67748: suggest **no** (lean; DeepSeek p=0.5)

- B: https://github.com/anomalyco/opencode/pull/67748
- Repair action: when a title regeneration is already in flight for a session, the program does not start a second one (repeat triggers join it, and menus disable the action)
- Decision path: The shared regenerator's reducer transitionSessionTitleRegenerate skips with `if (state.regenerating[key] !== undefined) return { state, effects: NO_EFFECTS }` on regenerate.requested; menus and commands disable the trigger via the regenerating() predicate; the controller routes a bare (empty) title to regenerate (gh pr diff, K1).
- Why: The only text test is whether the trimmed /rename argument is empty, which routes to regeneration; that is an emptiness check, not a lexical pattern, and it is not the in-flight condition.
- Evidence: `if (!next) {
          titleRegenerator.regenerate({ server: server.key, sessionID })`
- Rule: prompt boundary (emptiness check)
- Your answer: 

## 21. google-gemini/gemini-cli#B12651: suggest **yes** (lean; DeepSeek p=0.57)

- B: https://github.com/google-gemini/gemini-cli/pull/12651
- Repair action: When memory is refreshed (the /memory refresh command; after B also on extension load/unload), the program reloads hierarchical GEMINI.md memory with the trusted-folder and file-filtering settings and updates the file count.
- Decision path: The refresh subcommand action calls refreshServerHierarchicalMemory unconditionally (config present); the trigger is the user's /memory refresh command, and B adds extension events (code not shown).
- Why: The refresh is triggered by the typed slash command word (/memory refresh), a command-word form of user input.
- Evidence: `name: 'refresh', description: 'Refresh the memory from the source',`
- Rule: taxonomy basis 6 (command words)
- Your answer: 

## 22. google-gemini/gemini-cli#B15006: suggest **yes** (lean; DeepSeek p=0.6)

- B: https://github.com/google-gemini/gemini-cli/pull/15006
- Repair action: when a shell command is chained, the program requires every sub-command to be allowed before auto-approving it (now also in the policy engine's ALLOW rules)
- Decision path: PolicyEngine.check now tests `SHELL_TOOL_NAMES.includes(toolCall.name) && rule.decision === PolicyDecision.ALLOW` and `if (command)`, then splits the command and checks each sub-command; isShellInvocationAllowlisted (moved) parses segments and matches each against allowlist patterns.
- Why: Whether the command is chained and whether each segment matches an allowlist prefix are tests on the lexical form of the command text.
- Evidence: `const subCommands = splitCommands(command);`
- Rule: prompt basis definition 6
- Your answer: 

## 23. google-gemini/gemini-cli#B15218: suggest **yes** (lean; DeepSeek p=0.47)

- B: https://github.com/google-gemini/gemini-cli/pull/15218
- Repair action: when the clipboard contains an image on macOS or (after B) Windows, the program saves it to a temporary .gemini-clipboard file and returns its path
- Decision path: saveClipboardImage's inline platform gate (darwin or win32); the paste handler (not shown) is reached via the PASTE_CLIPBOARD key binding and checks clipboardHasImage, a predicate B also widened to Windows (PowerShell ContainsImage / macOS osascript regex).
- Why: clipboardHasImage decides by a regex over osascript output text (and 'True' from PowerShell), and the key binding matches key codes.
- Evidence: `/«class PNGf»|TIFF picture|JPEG picture|GIF picture|«class JPEG»|«class TIFF»/`
- Rule: 
- Your answer: 

## 24. google-gemini/gemini-cli#B18470: suggest **no** (lean; DeepSeek p=0.57)

- B: https://github.com/google-gemini/gemini-cli/pull/18470
- Repair action: when an @-included or tool path lies outside the allowed workspace/read paths, the program refuses it (tools return a path error; @-includes are flagged for a read-permission prompt instead of read)
- Decision path: Config.validatePathAccess(path, 'read') (body via gh pr diff: 'read' first checks workspace readable paths, then isPathAllowed) returns an error string; checkPermissions and each tool test it in their own if (checkPermissions also requires fileExists).
- Why: The '@' prefix parsing only extracts file parts; whether repair runs depends on path containment, not lexical form.
- Evidence: `const pathName = part.content.substring(1);`
- Rule: prompt boundary; R6
- Your answer: 

## 25. google-gemini/gemini-cli#B20178: suggest **yes** (lean; DeepSeek p=0.58)

- B: https://github.com/google-gemini/gemini-cli/pull/20178
- Repair action: when in plan mode, the program excludes from the model's active tools the tools that policy rules deny (e.g. non-read-only MCP tools, write tools)
- Decision path: PolicyEngine.getExcludedTools evaluates plan.toml rules (mode, annotation match, wildcard tool-name match using the new _serverName-qualified name, and the new global-DENY catch-all over allToolNames) and returns the excluded set; ToolRegistry.getActiveTools/isActiveTool only filter by membership in that set.
- Why: The changed check matches rule wildcard patterns against the tool name and tests whether the name contains '__', a lexical test on tool-name text.
- Evidence: `serverName && !toolName.includes('__') ... if (!matchesWildcard(rule.toolName, qualifiedName, undefined))`
- Rule: prompt basis (lexical form of tool text)
- Your answer: 

## 26. google-gemini/gemini-cli#B20972: suggest **yes** (lean; DeepSeek p=0.57)

- B: https://github.com/google-gemini/gemini-cli/pull/20972
- Repair action: when in plan mode and the requested tool is in the plan allow list (now also codebase_investigator and cli_help), the policy engine allows it instead of the plan-mode deny
- Decision path: A TOML policy rule (plan.toml) matches the tool name against the toolName list and the active mode 'plan'; B only added entries to the list.
- Why: The rule matches the requested tool name, a command-word-like token, against listed names; the alternative is Object structure (tool name field).
- Evidence: `toolName = [ ... "codebase_investigator", "cli_help" ]`
- Rule: taxonomy basis 6
- Your answer: 

## 27. google-gemini/gemini-cli#B22890: suggest **no** (lean; DeepSeek p=0.38)

- B: https://github.com/google-gemini/gemini-cli/pull/22890
- Repair action: when automatic cleanup deletes a session, the program also purges the session directory (plans, tasks), logs and tool outputs, now for all files sharing the session's shortId except the current session.
- Decision path: identifySessionsToDelete selects expired/corrupt/over-limit sessions; cleanupExpiredSessions derives a shortId, filters matching filenames, parses each file's sessionId, skips the current session and calls deleteSessionArtifactsAsync only with a sessionId; that helper has path-containment guards.
- Why: The regex and prefix/suffix tests are on session file names, which is file-path information (Filesystem), not user/tool text.
- Evidence: `const SHORT_ID_REGEX = /-([a-zA-Z0-9]{8})\.json$/;`
- Rule: basis boundary, taxonomy Filesystem
- Your answer: 

## 28. google-gemini/gemini-cli#B23903: suggest **no** (lean; DeepSeek p=0.4)

- B: https://github.com/google-gemini/gemini-cli/pull/23903
- Repair action: when a session is deleted (manually or by expiry cleanup), the program removes its logs, tool outputs, session directory and now subagent session artifacts
- Decision path: No real condition on the cleanup itself: deleteSessionAndArtifacts calls deleteSessionArtifactsAsync and deleteSubagentSessionDirAndArtifactsAsync whenever a sessionId is read; remaining checks are degenerate/safety guards (empty/'.'/'..' ids, path escape, ENOENT).
- Why: Name tests like endsWith('.json') concern file names (filesystem paths) and are not the trigger; the cleanup has no real runtime condition.
- Evidence: `if (file.isFile() && file.name.endsWith('.json')) {`
- Rule: S6; prompt basis boundary
- Your answer: 

## 29. google-gemini/gemini-cli#B29451: suggest **yes** (lean; DeepSeek p=0.45)

- B: https://github.com/google-gemini/gemini-cli/pull/29451
- Repair action: when compression (or B's new pressure-gated collapse of older tool responses) produces a new history, the program rebuilds the turn list, now reusing existing turn IDs by index, and installs it with chat.setHistory.
- Decision path: tryCompressChat tests the CompressionStatus returned by compressionService.compress (COMPRESSED/CONTENT_TRUNCATED, with newHistory) and, in B's new path, originalTokenCount >= threshold*tokenLimit(model) plus whether collapseOlderFunctionResponses changed the history (which depends on protected turns and the exempt retrieval-tool set).
- Why: isExemptRetrievalTool tests tool-name suffixes lexically, which decides whether a response is collapsed.
- Evidence: `normalized.endsWith('read_file') ||`
- Rule: basis boundary
- Your answer: 

## 30. google-gemini/gemini-cli#B29968: suggest **no** (lean; DeepSeek p=0.57)

- B: https://github.com/google-gemini/gemini-cli/pull/29968
- Repair action: When an edited numeric setting value does not parse to a finite number (now also Infinity/overflow), the program rejects it (returns null) so the stored value is kept.
- Decision path: Inline in parseEditedValue: type === 'number', non-empty trimmed text, then !Number.isFinite(Number(text)).
- Why: The decision is whether numeric parsing of the text yields a finite number (a parse outcome), not a lexical pattern test.
- Evidence: `if (!Number.isFinite(numParsed)) { return null; }`
- Rule: prompt: Parse or lookup outcome excludes lexical tests
- Your answer: 

## 31. openai/codex#B44691: suggest **yes** (lean; DeepSeek p=0.6)

- B: https://github.com/openai/codex/pull/44691
- Repair action: when a warning is a startup config warning already recorded or a fallback model metadata warning whose slug was already shown, the program suppresses displaying it again
- Decision path: The predicate WarningDisplayState::should_display decides: B's new membership test in the in-memory startup_config_warnings set, and A's slug extraction from the message text (fallback_model_metadata_warning_slug) with insert into the seen-slug set; the display site acts on the bool.
- Why: fallback_model_metadata_warning_slug (body not shown, but named and paired with a SUFFIX constant) classifies the warning by the lexical form of its text, and that warning is not an error message.
- Evidence: `fallback_model_metadata_warning_slug(message)`
- Rule: R5
- Your answer: 

## 32. QwenLM/qwen-code#B14245: suggest **no** (sure; DeepSeek p=0.55)

- B: https://github.com/QwenLM/qwen-code/pull/14245
- Repair action: When the base URL's host is a DashScope-compatible endpoint (at G+ any *.maas.aliyuncs.com host, not only token-plan.), the program selects the DashScope provider so requests get cache control and DashScope headers.
- Decision path: The static predicate isDashScopeProvider checks authType, missing baseUrl, the parsed hostname against regional hosts, maas, internal, alicloudapi suffixes and a proxy URL match; the provider factory (not shown) uses it to choose the DashScope provider implementation.
- Why: The suffix tests run on the configured endpoint hostname, so the source category wins over a lexical one.
- Evidence: `hostname !== null && hostname.endsWith('.maas.aliyuncs.com');`
- Rule: R15
- Your answer: 

## 33. aaif-goose/goose#B12979: suggest **no** (sure; DeepSeek p=0.37)

- B: https://github.com/aaif-goose/goose/pull/12979
- Repair action: when an OpenRouter model has no exact catalog row, the program uses the context length OpenRouter reports (B adds fallbacks through the base model after stripping a trailing :variant tag)
- Decision path: In OpenRouterProvider::get_context_limit's resolver closure: `if let Some((canonical, false)) = &canonical` returns the exact catalog limit; otherwise it looks up the live exact id, then the catalog base row, then the live base id; maybe_get_canonical_model_with_variant_fallback decides exact vs base fallback (only for provider == "openrouter") and strip_openrouter_variant splits the id at ':'.
- Why: The only lexical test is splitting the model id at ':'; a pattern test on a model name counts as model identity, not input text.
- Evidence: `let (base, tag) = model.rsplit_once(':')?;`
- Rule: basis boundary (model name)
- Your answer: 
