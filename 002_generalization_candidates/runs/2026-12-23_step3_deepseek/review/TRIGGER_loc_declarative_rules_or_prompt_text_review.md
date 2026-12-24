# Declarative rules or prompt text (44 items)

Question: does **Declarative rules or prompt text** apply to the trigger condition of this event?

## 1. Kilo-Org/kilocode#B11631: suggest **yes** (lean; DeepSeek p=0.5)

- B: https://github.com/Kilo-Org/kilocode/pull/11631
- Repair action: when the document is a notebook code cell in a supported language (previously Python only), the program enables autocomplete with whole-notebook context
- Decision path: supportsNotebook: non-notebook-cell URIs pass; otherwise `resolved?.cell.kind === Code && !!languageForId(document.languageId)`, a lookup in the new IDS table; getNotebookContext checks the scheme, supportsNotebook and resolveNotebook, then `if (!lang) return`.
- Why: B added the IDS language-id table, and membership in it now decides which notebook cell languages get autocomplete.
- Evidence: `const IDS: Record<string, AutocompleteLanguageInfo> = {
  typescript: Typescript, ... return !!languageForId(document.languageId)`
- Rule: R12
- Your answer: 

## 2. Kilo-Org/kilocode#B13683: suggest **yes** (lean; DeepSeek p=0.4)

- B: https://github.com/Kilo-Org/kilocode/pull/13683
- Repair action: when an image URL is not a base64 image data URL the host can decode, the program rejects it for host preview (parseImage returns null; the webview now keeps its modal fallback instead of posting previewImage)
- Decision path: parseImage calls B's new shared predicate imageMime (regex PATTERN) and tests `if (!mime) return null`, then rejects on parseBase64 failure; B's new webview onImageClick callback also tests `if (!imageMime(dataUrl)) return false` before posting previewImage, and UserMessageDisplay falls back to the modal when the callback returns false.
- Why: B added the named regex constant PATTERN, which lists the accepted base64 image data URL forms and is now the decision source for both parseImage and the new webview callback. [re-checked under R21]
- Evidence: `const PATTERN = /^data:(image\/[A-Za-z0-9.+-]+);base64,/`
- Rule: R21
- Your answer: 

## 3. OpenHands/OpenHands#B11877: suggest **yes** (lean; DeepSeek p=0.7)

- B: https://github.com/OpenHands/OpenHands/pull/11877
- Repair action: for providers that host the OpenHands config repo under a different name (gitlab, now also azure_devops), the program searches for and recognizes the `openhands-config` repository instead of `.openhands`
- Decision path: getOpenHandsQuery looks the provider up in the new providerRepositorySuffix map (default `.openhands`); hasOpenHandsSuffix tests `repo.full_name.endsWith('/' + getOpenHandsQuery(provider))`.
- Why: B replaced the if-branch with a provider-to-suffix map (adding azure_devops), and that map now lists which providers get the alternate repository name.
- Evidence: `const providerRepositorySuffix: Record<string, string> = {
    gitlab: "openhands-config",
    azure_devops: "openhands-config",`
- Rule: R12 (data B added and made the decision source)
- Your answer: 

## 4. OpenHands/OpenHands#B16955: suggest **yes** (lean; DeepSeek p=0.7)

- B: https://github.com/OpenHands/OpenHands/pull/16955
- Repair action: when an issue is a bug report or an enhancement, the program evaluates the matching type-specific readiness criteria (B infers the type from body sections instead of labels)
- Decision path: evaluate_readiness: `any(label in sections for label in BUG_SECTION_LABELS)` then check_bug, else `any(... ENHANCEMENT_SECTION_LABELS)` then check_enhancement, else not ready; the sections come from extract_sections(body), which parses ##/### headings.
- Why: B added the named BUG_SECTION_LABELS / ENHANCEMENT_SECTION_LABELS tuples, which list the headings that decide which criteria apply.
- Evidence: `BUG_SECTION_LABELS = (
    "actual behavior",
    "actual",
    "steps to reproduce",
    "reproduction",
)`
- Rule: R12
- Your answer: 

## 5. OpenHands/OpenHands#B18408: suggest **yes** (lean; DeepSeek p=0.5)

- B: https://github.com/OpenHands/OpenHands/pull/18408
- Repair action: when a user message is a client-tool result payload (child-conversation launch, now also request_secret), the program hides it from the chat
- Decision path: shouldRenderEvent: for isMessageEvent(event) it returns `!isGoalLoopReprompt(event) && !isClientToolResult(event)`; isClientToolResult takes userMessageText(event) and tests startsWith against the new CLIENT_TOOL_RESULT_PREFIXES list.
- Why: B added the named CLIENT_TOOL_RESULT_PREFIXES list, which lists which result payloads are hidden.
- Evidence: `const CLIENT_TOOL_RESULT_PREFIXES = [
  CHILD_CONVERSATION_RESULT_PREFIX,
  SECRET_REQUEST_RESULT_PREFIX,
];`
- Rule: R12
- Your answer: 

## 6. OpenHands/OpenHands#B18821: suggest **yes** (lean; DeepSeek p=0.55)

- B: https://github.com/OpenHands/OpenHands/pull/18821
- Repair action: when the user's connected git provider is not one whose repositories automations can clone, the program marks the picker's repositories unsupported (disabled with a 'can't clone yet' note) instead of offering them
- Decision path: isRepositoryProviderUnsupported = `repositoryProvider !== null && !canListProvider(repositoryProvider)`; canListProvider = cloneProviders.includes(provider) (from the service's repoProviders capability, or DEFAULT_CLONE_PROVIDERS) && providerHostKnown (host reported, or provider not in HOST_REQUIRED_PROVIDERS). The separate shorthand-vs-URL provider rule in buildAutomationRepoSources (FULL_GIT_URL_PATTERN) is a second A behaviour that B also touched.
- Why: B made the provider lists (DEFAULT_CLONE_PROVIDERS, HOST_REQUIRED_PROVIDERS, the service's repoProviders data) the source that decides which providers are supported, replacing the hard-coded github constant.
- Evidence: `export const DEFAULT_CLONE_PROVIDERS: Provider[] = [
  "github",
  "gitlab",
  "bitbucket",
];`
- Rule: R12; S3 (chose the unsupported-provider gate)
- Your answer: 

## 7. OpenHands/OpenHands#B19300: suggest **no** (lean; DeepSeek p=0.22)

- B: https://github.com/OpenHands/OpenHands/pull/19300
- Repair action: when an Enterprise instance clearly uses something else for an integration a template needs (another git provider, or Jira DC instead of Jira Cloud) and the user has not connected it, the program marks the template unlikely so it is ranked last instead of hidden
- Decision path: getAutomationAvailability checks knownSelfHosted (deploymentMode === "self_hosted") and `missing.length > 0` before unlikely.set; the predicate helper getMissingIntegrations computes missing from builtIns, reportsGitProvider/reportsJira, the template's required/integration ids and the user's connected set.
- Why: B's new sets (BUILT_IN_GIT_PROVIDER_IDS, JIRA_BUILT_IN_IDS) only define integration kinds read by code branches; the situations are decided by the code in getMissingIntegrations.
- Evidence: `const JIRA_BUILT_IN_IDS: ReadonlySet<string> = new Set(["jira", "jira_dc"]);`
- Rule: R12
- Your answer: 

## 8. OpenHands/OpenHands#B2621: suggest **yes** (lean; DeepSeek p=0.4)

- B: https://github.com/OpenHands/OpenHands/pull/2621
- Repair action: when listing workspace files, the program hides excluded paths (B: patterns from the directory's .gitignore, otherwise the default special-folder list as gitwildmatch patterns)
- Decision path: list_files: `if os.path.exists(gitignore_path)` builds a PathSpec from .gitignore, else from default_exclude; entries are kept `if not spec.match_file(os.path.relpath(entry, full_path))`.
- Why: B made a pattern file (.gitignore, read through PathSpec) the decision source, and turned the exclude list into gitwildmatch patterns, so the hidden situations are listed in data.
- Evidence: `spec = PathSpec.from_lines(GitWildMatchPattern, f.readlines()) ... if not spec.match_file(os.path.relpath(entry, full_path))`
- Rule: R12 (rule/pattern file newly made the decision source)
- Your answer: 

## 9. OpenHands/OpenHands#B2998: suggest **yes** (lean; DeepSeek p=0.77)

- B: https://github.com/OpenHands/OpenHands/pull/2998
- Repair action: when an LLMConfig field is one of the sensitive fields, the program masks its value as '******' (or None) when stringifying the config or building a safe dict
- Decision path: Inline membership test `attr_name in LLM_SENSITIVE_FIELDS` in __str__ and the new to_safe_dict; the field list is a module-level constant B introduced and now reuses at both sites.
- Why: B added the named list LLM_SENSITIVE_FIELDS and made it the decision source for both masking sites (R12 'added or newly made the decision source'), though its entries are unchanged.
- Evidence: `LLM_SENSITIVE_FIELDS = ['api_key', 'aws_access_key_id', 'aws_secret_access_key']`
- Rule: R12
- Your answer: 

## 10. QwenLM/qwen-code#B11167: suggest **no** (lean; DeepSeek p=0.37)

- B: https://github.com/QwenLM/qwen-code/pull/11167
- Repair action: when the built document renderer bundle exceeds the byte cap, the build fails instead of emitting the oversized renderer
- Decision path: A's lines B changed are the byte-budget constants; the size comparison and throw live at top level of the same build.mjs script (comparison line not shown). The forbidden-input list is a separate guard not in A's changed lines.
- Why: The repair chosen (S3) is the byte cap, a numeric limit, not a data list of situations; the FORBIDDEN_DOCUMENT_INPUTS entry B added belongs to a different behaviour.
- Evidence: `const DOCUMENT_RUNTIME_WARNING_BYTES = 4_100_000;`
- Rule: S3, R12
- Your answer: 

## 11. QwenLM/qwen-code#B13437: suggest **yes** (lean; DeepSeek p=0.5)

- B: https://github.com/QwenLM/qwen-code/pull/13437
- Repair action: when plain model text contains recoverable XML-style tool-call blocks (<invoke> or, after B, <function=...>) and no structured tool calls arrived, the program extracts them into functionCall parts and strips them from the text
- Decision path: Caller processStreamResponse (not shown, per A's PR text) guards with hasToolCall === false and containsXmlToolCalls before calling tryRecoverXmlToolCalls; inside, recoverableToolCallBlocks applies TOOL_CALL_PATTERN plus fence/example/nesting filters, and tryRecoverXmlToolCalls checks empty result and the 0.8 prose ratio.
- Why: B widened the named pattern string TOOL_CALL_PATTERN with the <function=...> alternative, which lists the recognised call syntaxes; the rest of the decision is code.
- Evidence: `<invoke\s+name=["']([^"']+)["']>([\s\S]*?)<\/invoke>|<function=([^\s<>]+)>`
- Rule: R12
- Your answer: 

## 12. QwenLM/qwen-code#B14292: suggest **yes** (lean; DeepSeek p=0.6)

- B: https://github.com/QwenLM/qwen-code/pull/14292
- Repair action: when a built-in tool writes a workspace file, the program builds a workspace artifact candidate for it; B replaces A's extension whitelist (skip) with an updateOnly candidate for non-artifact-like files or record_as_artifact=false
- Decision path: resolveRecordedWorkspaceFile returns null when recording is disabled, the path cannot be made workspace-canonical, or it has a skipped directory; buildWorkspaceArtifactCandidate returns null on that or on safety checks, then sets updateOnly when the ARTIFACT_KIND_BY_EXTENSION lookup misses or options.recordAsArtifact === false (passed from write_file).
- Why: B added entries (.json, .md, .py, .sql) to ARTIFACT_KIND_BY_EXTENSION, and that table now decides which written files become full versus updateOnly candidates.
- Evidence: `['.json', 'file'], ['.md', 'file'], ... ['.py', 'file'], ['.sql', 'file'],`
- Rule: R12
- Your answer: 

## 13. QwenLM/qwen-code#B14397: suggest **no** (lean; DeepSeek p=0.65)

- B: https://github.com/QwenLM/qwen-code/pull/14397
- Repair action: when a workflow trigger is trusted (this repo, ECS runner not disabled, non-PR/review event or same-repo/maintainer PR), the program routes the job to the self-hosted ecs-qwen pool instead of the hosted queue
- Decision path: The whole decision is the inline runs-on expression of each job (scope, gate, flyway-migrations, mysql-integration); B added the pull_request_review exclusion to it.
- Why: The rule is a boolean expression branch, not a named list or rule file; the association list is a short list written inside the condition.
- Evidence: `contains(fromJSON(''["OWNER","MEMBER","COLLABORATOR"]''), github.event.pull_request.author_association)`
- Rule: R12, prompt (short list inside condition is not declarative)
- Your answer: 

## 14. QwenLM/qwen-code#B16060: suggest **yes** (lean; DeepSeek p=0.43)

- B: https://github.com/QwenLM/qwen-code/pull/16060
- Repair action: when the Linux installer smoke test runs for a required installer kind (AppImage/deb by default, rpm when requested), the program extracts that installer and verifies its bundled runtime (and the rpm dependency/glibc contract)
- Decision path: The workflow step adds `--require rpm --expect-glibc` when `matrix.rpm == 'true'`; parseInstallerArgs builds the required list (default appImage,deb); findLinuxInstallers resolves exactly one file per required kind; main calls smokeInstaller only `if (installer)`, and smokeInstaller branches on type (rpm adds verifyRpmDependencies).
- Why: B added matrix entries (rpm: 'true', glibc_floor) in the workflow data that list which legs require the rpm smoke path.
- Evidence: `glibc_floor: '2.43'
            rpm: 'true'`
- Rule: R12
- Your answer: 

## 15. QwenLM/qwen-code#B16445: suggest **no** (lean; DeepSeek p=0.4)

- B: https://github.com/QwenLM/qwen-code/pull/16445
- Repair action: when a Session's saved hosted-workspace profile is one of the search profiles (after B also hosted-workspace-files/1), the turn advertises the glob tool
- Decision path: HostedWorkspaceToolTurn's declaration method returns early for residentWorkspace and the read profile, then calls the predicate isHostedWorkspaceSearchProfile (which B widened) and includes HOSTED_GLOB_TOOL via `search ? [...] : []`. Repair action choice uncertain: A's changed line is a schema `additionalProperties: false`.
- Why: The profiles are an === chain inside a predicate function, code branches rather than a data table.
- Evidence: `export function isHostedWorkspaceSearchProfile(profile: unknown): boolean {`
- Rule: R12
- Your answer: 

## 16. QwenLM/qwen-code#B18317: suggest **yes** (lean; DeepSeek p=0.67)

- B: https://github.com/QwenLM/qwen-code/pull/18317
- Repair action: when an API error message is already in final user-facing form ([API Error: ...] or followed by a known guidance suffix), the program returns it unchanged instead of re-wrapping it
- Decision path: parseAndFormatApiError calls isAlreadyFormatted (predicate helper) in a one-line if; the helper checks prefixes and the KNOWN_GUIDANCE_SUFFIXES list, to which B added REPETITIVE_TOOL_CALLS_HINT.
- Why: B's change is a new entry in the named suffix list that lists the already-formatted forms.
- Evidence: `const KNOWN_GUIDANCE_SUFFIXES = [ ...Object.values(RATE_LIMIT_MESSAGE_BY_AUTH), REPETITIVE_TOOL_CALLS_HINT, ];`
- Rule: R12
- Your answer: 

## 17. QwenLM/qwen-code#B4909: suggest **yes** (lean; DeepSeek p=0.7)

- B: https://github.com/QwenLM/qwen-code/pull/4909
- Repair action: when an extracted extension archive has no supported manifest at its root but a single top-level directory that holds one, the program flattens it by moving that directory's files up and removing the directory
- Decision path: flattenSingleExtensionDirectory checks root manifest, entry count <= 2, a lone directory, and the manifest inside it (via hasSupportedExtensionSourceManifest over SUPPORTED_EXTENSION_MANIFESTS), then a collision check; extractArchiveFile calls it after isSupportedArchivePath, and checkForExtensionUpdate calls extractArchiveFile only when isSupportedArchivePath(source).
- Why: B added the named SUPPORTED_EXTENSION_MANIFESTS list and made it the source of which manifests qualify a directory for flattening.
- Evidence: `export const SUPPORTED_EXTENSION_MANIFESTS = [`
- Rule: R12
- Your answer: 

## 18. QwenLM/qwen-code#B6370: suggest **yes** (lean; DeepSeek p=0.23)

- B: https://github.com/QwenLM/qwen-code/pull/6370
- Repair action: when an ACP read is rejected as outside the workspace (or symlink escape) and the path is under an allowed local read root (now also /tmp and env-listed roots), the program falls back to a local file read
- Decision path: AcpFileSystemService.readTextFile (gh) catches the ACP error, tests isLocalReadFallbackErrorKind(errorKind) and getLocalReadFallbackPath (real path under one of options.localReadRoots), then calls this.fallback.readTextFile; the roots list is built by buildAcpLocalReadRoots and passed in at setup.
- Why: B's change adds entries to the list of allowed fallback roots, which is where the situations are listed.
- Evidence: `...defaultAcpOnlyLocalReadRoots(),
    ...parseAcpLocalReadRootsEnv(),`
- Rule: R12
- Your answer: 

## 19. QwenLM/qwen-code#B7397: suggest **no** (lean; DeepSeek p=0.23)

- B: https://github.com/QwenLM/qwen-code/pull/7397
- Repair action: when the key buffer matches the CSI-u/tilde prefix (after B also the xterm modifyOtherKeys ESC[27;mods;key~ form), the program parses it into a key event, decoding the third parameter as the key code
- Decision path: parseKittyPrefix matches the local csiUPrefix regex and reassigns keyCode when keyCode is 27 with '~' and a third parameter; the keypress handler buffers and calls it when kittyProtocolEnabled, a pending buffer, or (B) an ESC[27 prefix.
- Why: The pattern is a regex built inline inside the parsing function and the new case is a code branch, not a named data table.
- Evidence: `if (keyCode === CHAR_CODE_ESC && terminator === '~' && m[3]) {`
- Rule: R12
- Your answer: 

## 20. QwenLM/qwen-code#B7864: suggest **yes** (lean; DeepSeek p=0.52)

- B: https://github.com/QwenLM/qwen-code/pull/7864
- Repair action: when a shell command contains an unquoted operator (after B also a bare async `&` not in a redirection or arithmetic), the program splits it into separate segments so each is analysed on its own
- Decision path: splitCompoundCommandSegments loops over SHELL_OPERATORS (B added '&') with an inline guard using arithmeticDepth and the isAsyncOperator helper; walkCompoundCommand calls the splitter unconditionally.
- Why: B added '&' to the named SHELL_OPERATORS list that enumerates the boundary tokens, though the async-vs-redirection test is code.
- Evidence: `const SHELL_OPERATORS = ['&&', '||', ';;', '|&', '|', ';', '&', '\n'];`
- Rule: R12
- Your answer: 

## 21. QwenLM/qwen-code#B8749: suggest **yes** (lean; DeepSeek p=0.78)

- B: https://github.com/QwenLM/qwen-code/pull/8749
- Repair action: when the status line already shows context usage, the footer hides its built-in context usage indicator
- Decision path: Footer skips the indicator with `!hideContextIndicator`; the flag is computed in useStatusLine by the new helper resolveHideContextIndicator (explicit setting, over-limit / keepAutomatic args, preset items in CONTEXT_PRESET_ITEM_IDS); Footer passes isNarrow and measured width into useStatusLine.
- Why: B added the named set CONTEXT_PRESET_ITEM_IDS that lists which preset items count as showing context, and it is now the decision source.
- Evidence: `const CONTEXT_PRESET_ITEM_IDS = new Set<StatusLinePresetItemId>([
  'context-used',
  'context-remaining',`
- Rule: R12
- Your answer: 

## 22. QwenLM/qwen-code#B8763: suggest **yes** (lean; DeepSeek p=0.37)

- B: https://github.com/QwenLM/qwen-code/pull/8763
- Repair action: when an environment key is on the loader/project-env denylist, the program scrubs it from inherited env or rejects it from project .env (B extends the denylist with numbered GIT_CONFIG_KEY/VALUE patterns and makes the process.env scrub reference-counted)
- Decision path: scrubInheritedLoaderEnv loops over keys and deletes those for which isLoaderEnvKey is true; runQwenServeImpl calls it on baseEnv under `if (process.env['DEV'] !== 'true')` and calls acquireInheritedLoaderEnvScrub for process.env; isHardcodedProjectEnvExclusion tests the hardcoded set and B's new regex pattern list.
- Why: B extends the denylist by adding a named pattern list that is where the newly covered keys are listed.
- Evidence: `const HARDCODED_PROJECT_ENV_EXCLUSION_PATTERNS = [
  /^git_config_key_\d+$/u,
  /^git_config_value_\d+$/u,
] as const;`
- Rule: R12
- Your answer: 

## 23. QwenLM/qwen-code#B9272: suggest **yes** (lean; DeepSeek p=0.6)

- B: https://github.com/QwenLM/qwen-code/pull/9272
- Repair action: when an auditor's return fails a certification bar (lead contradicts, clause restates the all-clear, clause contradicts, names no walk, too thin, findings unread), the program classifies it unknown instead of dry so the chunk stays under audit
- Decision path: classifyReturn checks rec.returned, a filed finding, tool-call counts, territory read, receipt match and standalone form, then B's split polarity bars (NEGATION_MARKER_RE, CLAUSE_CORE_RE) inline, namesTheWalk/substantiveClause helpers, and the findingsRead argument.
- Why: B added `examined` to the named NEGATION_MARKER_RE vocabulary pattern that lists the hedge markers refusing certification.
- Evidence: `\bun(?:checked|tested|verified|read|opened|examined)\b`
- Rule: R12
- Your answer: 

## 24. QwenLM/qwen-code#B9930: suggest **no** (lean; DeepSeek p=0.23)

- B: https://github.com/QwenLM/qwen-code/pull/9930
- Repair action: when a session-scoped ext method is called with a session id (a live session, or now any well-formed id), the program runs it inside that session's async logging context so debug logs go to the right session file
- Decision path: Inline in extMethod: `typeof sessionId === 'string' && sessionId.length > 0 && this.isSessionScopedExtMethod(method) && (session !== undefined || SESSION_ID_RE.test(sessionId))` then sessionIdContext.run(...); session = this.sessions.get(sessionId).
- Why: SESSION_ID_RE is only an id-shape pattern hoisted to module scope, not a data table listing which situations get the repair.
- Evidence: `const SESSION_ID_RE = /^[0-9a-fA-F-]{32,36}$/;`
- Rule: R12
- Your answer: 

## 25. aaif-goose/goose#B166: suggest **no** (lean; DeepSeek p=0.57)

- B: https://github.com/aaif-goose/goose/pull/166
- Repair action: when a running shell command's output matches an interactive-prompt pattern or, after a quiet period, the accelerator model says it is stuck, the program terminates it and raises an error asking the user to run it themselves
- Decision path: Inline in the shared utils.shell.shell loop: compiled interaction_patterns on each line, a no-output cutoff, and an ask_an_ai prompt; B moved this unchanged from Developer.shell and reuses it from the synopsis toolkit.
- Why: The pattern list and AI prompt were moved verbatim into the shared helper; B did not change their entries or newly make them the decision source.
- Evidence: `" return [Yes] if stuck, [No] otherwise."`
- Rule: R12
- Your answer: 

## 26. anomalyco/opencode#B31005: suggest **yes** (lean; DeepSeek p=0.42)

- B: https://github.com/anomalyco/opencode/pull/31005
- Repair action: when a provider error message matches a context-overflow pattern (or status 413 / code context_length_exceeded), the program classifies the error as context_overflow
- Decision path: parseAPICallError tests isContextOverflow(m) || statusCode === 413 || body code; B removed the local OVERFLOW_PATTERNS/isOverflow and imports isContextOverflow from the shared llm package, whose new provider-error.ts holds the pattern list (seen via gh pr diff) and is also used by the new v2 protocol paths.
- Why: The overflow situations are listed in a pattern table that B moved into a shared module and made the decision source for the v2 protocol paths as well (entries unchanged; checked with gh pr diff).
- Evidence: `+const patterns = [ ... +  /exceeded model token limit/i,`
- Rule: R12, K1
- Your answer: 

## 27. anomalyco/opencode#B50841: suggest **yes** (lean; DeepSeek p=0.58)

- B: https://github.com/anomalyco/opencode/pull/50841
- Repair action: when the model is a non-legacy Gemini model (OpenRouter/LLM Gateway, or Google/Vertex with reasoning), the program defaults reasoning effort / thinking level to high
- Decision path: Inline checks in options() on provider npm package, the model id containing 'gemini', capabilities.reasoning, and the isLegacyGemini predicate, which tests the new GEMINI_LEGACY_RE constant (replacing A's includes('gemini-3')).
- Why: B added the named pattern GEMINI_LEGACY_RE that lists which Gemini ids are excluded, and the decision now reads it; it is a single regex, so borderline.
- Evidence: `const GEMINI_LEGACY_RE = /gemini-(?:(?:flash|pro)-)?[12](?:[.-]|$)/i`
- Rule: R12
- Your answer: 

## 28. anomalyco/opencode#B6420: suggest **yes** (lean; DeepSeek p=0.57)

- B: https://github.com/anomalyco/opencode/pull/6420
- Repair action: when a SKILL.md matches the Claude skills glob under a .claude directory, the program loads it as a skill (B: .claude dirs walked up from the directory to the worktree, plus ~/.claude if it exists)
- Decision path: In Skill.state: Filesystem.up finds `.claude` dirs between Instance.directory and worktree; `if (await exists(globalClaude)) claudeDirs.push(globalClaude)`; CLAUDE_SKILL_GLOB ("skills/**/SKILL.md", changed by B) scanned in each dir; addSkill skips unparsable files.
- Why: B changed the named glob pattern constant that lists which files count as Claude skills; the reviewer may judge it a re-rooting rather than a change of the situations.
- Evidence: `const CLAUDE_SKILL_GLOB = new Bun.Glob("skills/**/SKILL.md")`
- Rule: R12, prompt declarative rule
- Your answer: 

## 29. charmbracelet/crush#B1967: suggest **no** (lean; DeepSeek p=0.47)

- B: https://github.com/charmbracelet/crush/pull/1967
- Repair action: when the terminal is Apple Terminal or otherwise not known to support capability queries, the program skips sending the XTVERSION and (after B) Kitty graphics capability probes
- Decision path: shouldQueryCapabilities (env TERM_PROGRAM, SSH_TTY, TERM vs kittyTerminals) sets the QueryCapabilities field at setup; UI.Init and the EnvMsg branch of UI.Update test the flag before calling tea.RequestTerminalVersion / timage.RequestCapabilities.
- Why: kittyTerminals only extracts the same five names from the inline call into a named var with no entry change and no new consumer.
- Evidence: `var kittyTerminals = []string{"alacritty", "ghostty", "kitty", "rio", "wezterm"}`
- Rule: R12
- Your answer: 

## 30. charmbracelet/crush#B3535: suggest **no** (lean; DeepSeek p=0.23)

- B: https://github.com/charmbracelet/crush/pull/3535
- Repair action: when the chat's follow flag is set and new (or child-session) messages arrive, the program scrolls the chat to the bottom, selects the last item and restarts paused animations (B moves this into ScrollToBottomAndSelectLast).
- Decision path: The inline `if m.chat.Follow()` in updateSessionMessage and handleChildSessionMessage decides whether ScrollToBottomAndSelectLast is called; Follow() is a plain getter of the follow flag. B also adds a ctrl+end key case and a follow re-anchor in Draw.
- Why: The new EndFollow key binding is a UI command entry, not a data list of the follow-scroll situations; the follow rule is code.
- Evidence: `EndFollow      key.Binding`
- Rule: R12
- Your answer: 

## 31. google-gemini/gemini-cli#B15218: suggest **yes** (lean; DeepSeek p=0.53)

- B: https://github.com/google-gemini/gemini-cli/pull/15218
- Repair action: when the clipboard contains an image on macOS or (after B) Windows, the program saves it to a temporary .gemini-clipboard file and returns its path
- Decision path: saveClipboardImage's inline platform gate (darwin or win32); the paste handler (not shown) is reached via the PASTE_CLIPBOARD key binding and checks clipboardHasImage, a predicate B also widened to Windows (PowerShell ContainsImage / macOS osascript regex).
- Why: B added Alt/Cmd+V to the defaultKeyBindings data table that lists which keys trigger the clipboard paste path; it decides when the flow runs but is far from the save itself.
- Evidence: `[Command.PASTE_CLIPBOARD]: [
    { key: 'v', ctrl: true },
    { key: 'v', command: true },`
- Rule: R12
- Your answer: 

## 32. google-gemini/gemini-cli#B18147: suggest **yes** (lean; DeepSeek p=0.33)

- B: https://github.com/google-gemini/gemini-cli/pull/18147
- Repair action: when keybindings.json already has a binding on one of our target keys that is not our exact binding, the program refuses to modify the file and reports a conflict
- Decision path: Inline in configureVSCodeStyle: for each entry of the local targetBindings list (B added cmd+z, alt+z, shift+cmd+z, shift+alt+z) it finds an existing binding with the same key and compares command/args; any conflict returns failure.
- Why: B added four entries to the targetBindings data table, and each entry defines a key the conflict check refuses on; it is a function-local list, so borderline.
- Evidence: `key: 'alt+z',
        command: 'workbench.action.terminal.sendSequence',`
- Rule: R12
- Your answer: 

## 33. google-gemini/gemini-cli#B21972: suggest **yes** (lean; DeepSeek p=0.55)

- B: https://github.com/google-gemini/gemini-cli/pull/21972
- Repair action: when a CSI-u or tilde key code is not in KEY_INFO_MAP or NUMPAD_MAP, the program maps it to a key name (printable ASCII 33-126 as a character, else via KITTY_CODE_MAP) instead of leaving it 'undefined'
- Decision path: Inline in emitKeys: map misses, a u/~ suffix test (B dropped the modifier requirement), the 33-126 range, else a KITTY_CODE_MAP lookup that B added.
- Why: B added the KITTY_CODE_MAP table, which lists the non-printable codes that now get a key name; the printable range itself is code.
- Evidence: `const mapped = KITTY_CODE_MAP[codeNumber];
              if (mapped) {`
- Rule: R12
- Your answer: 

## 34. google-gemini/gemini-cli#B29401: suggest **yes** (lean; DeepSeek p=0.5)

- B: https://github.com/google-gemini/gemini-cli/pull/29401
- Repair action: when a bundled proxy-agent module does not expose its constructor as a direct named export, the shim resolves it from alternate export shapes and re-exports stable named/default constructors
- Decision path: The esbuild alias map selects the shim for https-proxy-agent/http-proxy-agent (B moved the entries into commonAliases, so other bundle configs get it too); inside the shim, inline typeof checks pick the export shape.
- Why: B moved the two alias entries into commonAliases, changing the data that decides which bundles substitute the shim.
- Evidence: `'http-proxy-agent': path.resolve(
    __dirname,
    'packages/cli/src/patches/http-proxy-agent.ts',`
- Rule: R12
- Your answer: 

## 35. google-gemini/gemini-cli#B29451: suggest **yes** (lean; DeepSeek p=0.53)

- B: https://github.com/google-gemini/gemini-cli/pull/29451
- Repair action: when compression (or B's new pressure-gated collapse of older tool responses) produces a new history, the program rebuilds the turn list, now reusing existing turn IDs by index, and installs it with chat.setHistory.
- Decision path: tryCompressChat tests the CompressionStatus returned by compressionService.compress (COMPRESSED/CONTENT_TRUNCATED, with newHistory) and, in B's new path, originalTokenCount >= threshold*tokenLimit(model) plus whether collapseOlderFunctionResponses changed the history (which depends on protected turns and the exempt retrieval-tool set).
- Why: B adds a named exemption set listing tools whose outputs are never collapsed, which decides whether the collapse path replaces history.
- Evidence: `export const RETRIEVAL_TOOL_NAMES_EXEMPT_FROM_COLLAPSE: ReadonlySet<string> =`
- Rule: R12
- Your answer: 

## 36. google-gemini/gemini-cli#B29581: suggest **yes** (lean; DeepSeek p=0.47)

- B: https://github.com/google-gemini/gemini-cli/pull/29581
- Repair action: when an @-command path with a trailing line/column/range suffix does not resolve directly, the program strips the suffix and retries resolving (and uses the base path for ignore checks, extraction and permission checks)
- Decision path: resolveAtCommandPath retries inline after fs.stat fails / nothing resolves, if stripLineNumberSuffix (LINE_NUMBER_SUFFIX_REGEX) returns a different base path; resolveFilePaths, tryExtractPath and checkPermissions reuse the helper; callers invoke resolution unconditionally.
- Why: B added the named LINE_NUMBER_SUFFIX_REGEX pattern listing the suffix forms (:10, :10-20, #L10-L25) that trigger the strip.
- Evidence: `const LINE_NUMBER_SUFFIX_REGEX =
  /^(.+?)(?::\d+(?::\d+)?(?:-\d+(?::\d+)?)?:?|#L?\d+`
- Rule: R12
- Your answer: 

## 37. google-gemini/gemini-cli#B29833: suggest **yes** (lean; DeepSeek p=0.75)

- B: https://github.com/google-gemini/gemini-cli/pull/29833
- Repair action: when a shell command uses flags or high-risk arguments that appear in untrusted context, the program flags them and asks for confirmation (new in B: unknown flags only match external content, workspace-local paths are exempt, approved flags are remembered)
- Decision path: findUntrustedFlags tests each token against untrustedTokens/externalTokens (built by extractUntrustedContext from tool-output provenance), SAFE/HIGH_RISK flag sets, isHighRiskPatternToken and isWorkspaceLocalPath(token, options) with cwd and isPathWithinWorkspace passed by the caller; remote provenance comes from isRemoteContentCommand using the new REMOTE_CONTENT_COMMAND_ROOTS and COMMAND_WRAPPER_ROOTS sets.
- Why: B adds named sets (REMOTE_CONTENT_COMMAND_ROOTS, COMMAND_WRAPPER_ROOTS) that list which commands give output external provenance and so decide which tokens are checked.
- Evidence: `const REMOTE_CONTENT_COMMAND_ROOTS: ReadonlySet<string> = new Set([ 'curl', 'wget', 'gh', 'ssh', ]);`
- Rule: R12
- Your answer: 

## 38. google-gemini/gemini-cli#B29883: suggest **yes** (lean; DeepSeek p=0.77)

- B: https://github.com/google-gemini/gemini-cli/pull/29883
- Repair action: when measuring a string's display width, the program replaces Thai/Lao SARA AM characters with an ASCII space before calling stringWidth
- Decision path: getCachedStringWidth applies SARA_AM_REGEX unconditionally on the measured path; only the single-ASCII-char fast path and a cache hit return earlier.
- Why: B added the named SARA_AM_REGEX listing the two code points that are rewritten.
- Evidence: `const SARA_AM_REGEX = /[\u0E33\u0EB3]/g;`
- Rule: R12
- Your answer: 

## 39. google-gemini/gemini-cli#B29989: suggest **yes** (lean; DeepSeek p=0.23)

- B: https://github.com/google-gemini/gemini-cli/pull/29989
- Repair action: when text holds escaped newline sequences (\n, \r\n), the program converts them to real newlines, now sparing double-escaped backslashes, code spans, quoted escape tokens and Windows drive paths.
- Decision path: normalizeEscapedNewlines checks for \n and backticks, finds matching backtick runs (map lookup of the last run per length) to skip code spans, and normalizeNonCodeSegment's replace callback skips preserved tokens and matches for which the predicate isWindowsDrivePathSegment returns true; callers invoke it unconditionally.
- Why: NON_CODE_ESCAPED_NEWLINE_REGEX is a named regex constant that B added and that lists which escape sequences are preserved and which are converted, so R21 makes it Declarative rules or prompt text. [re-checked under R21]
- Evidence: `const NON_CODE_ESCAPED_NEWLINE_REGEX =`
- Rule: R21
- Your answer: 

## 40. Kilo-Org/kilocode#B10952: suggest **yes** (sure; DeepSeek p=0.75)

- B: https://github.com/Kilo-Org/kilocode/pull/10952
- Repair action: when the agent is a restricted mode (ask, plan, now also architect, case-insensitive), the program merges the agent's permission ruleset and deny rules over saved session permissions and supplies it as hard rules so edits cannot be re-enabled
- Decision path: guardPermissions and hardPermissions each test `modes.includes(mode(input.agent.name))` and then build the merged/hard ruleset; askPermission calls both unconditionally. B added 'architect' to the modes list and also added .plans/*.md to the planEditRules permission map.
- Why: B changed the named modes list that enumerates the restricted modes (and the planEditRules permission map), so the situations are listed in data B changed.
- Evidence: `const modes = ["ask", "plan", "architect"]`
- Rule: R12
- Your answer: 

## 41. OpenHands/OpenHands#B10414: suggest **yes** (sure; DeepSeek p=0.27)

- B: https://github.com/OpenHands/OpenHands/pull/10414
- Repair action: when the model is a listed Claude 3.7 Sonnet (or other supported) model, the program enables prompt caching and native function calling for it
- Decision path: B moved the model lists into pattern tables in model_features.py (get_features/model_matches, fetched with gh pr diff); init_model_info sets `_function_calling_active = features.supports_function_calling` unless config.native_tool_calling is set, and is_caching_prompt_active returns False unless config.caching_prompt, then get_features(...).supports_prompt_cache.
- Why: B moved the model entries (incl. A's claude-3-7-sonnet line) into new pattern tables (FUNCTION_CALLING_PATTERNS, PROMPT_CACHE_PATTERNS) that are now the decision source (checked via gh pr diff).
- Evidence: `PROMPT_CACHE_PATTERNS: list[str] = [
    'claude-3-7-sonnet*',`
- Rule: R12, K1
- Your answer: 

## 42. QwenLM/qwen-code#B14117: suggest **yes** (sure; DeepSeek p=0.75)

- B: https://github.com/QwenLM/qwen-code/pull/14117
- Repair action: when a server's declared extensions provably do not cover the queried file's attributable extension, the program treats the server as irrelevant and excludes it from vetoing a clean diagnostics result
- Decision path: Predicate helper serverDeclaredIrrelevant (with isAttributableDiagnosticExtension and declaredOwnerExtensions) decides; requireReadyHandles, newlyReadyDiagnosticHandles and unreachableDiagnosticServers filter on its result. It reads the URI extension, the alias tables B extended, and server config (languages, extensionToLanguage), optionally restricted by serverName.
- Why: B added rows to the DIAGNOSTIC_LANGUAGE_ALIASES table (mts, cts, h, pyi, ...), which lists which extensions a language owns.
- Evidence: `typescript: ['mts', 'cts'],
  javascript: ['mjs', 'cjs'],`
- Rule: R12
- Your answer: 

## 43. QwenLM/qwen-code#B7428: suggest **yes** (sure; DeepSeek p=0.67)

- B: https://github.com/QwenLM/qwen-code/pull/7428
- Repair action: when an update-check failure (or after B its direct error.cause) carries a network error code or message, the program classifies it as 'offline' so the UI reports 'registry unreachable'
- Decision path: classifyUpdateCheckError tests the error and its cause against NETWORK_ERROR_CODES (after timeout checks); callers act on the returned reason (not shown).
- Why: B changed the entries of the named NETWORK_ERROR_CODES list (ETIMEDOUT removed), which lists the codes that count as offline.
- Evidence: `const NETWORK_ERROR_CODES = [
  'ENOTFOUND',
  'ECONNREFUSED',
  'EAI_AGAIN',
  'ENETUNREACH',`
- Rule: R12
- Your answer: 

## 44. aaif-goose/goose#B13805: suggest **yes** (sure; DeepSeek p=0.6)

- B: https://github.com/aaif-goose/goose/pull/13805
- Repair action: when a reasoning model's configured thinking effort is not a level the model supports, the program maps it to the closest supported level (falling back to the configured value)
- Decision path: current_thinking_effort_value and always_on_reasoning_effort return early for non-reasoning models, then call closest_thinking_effort(provider, configured) (body not shown), which reads the model's catalog levels (canonical_models.json reasoning_efforts / new reasoning_toggle) instead of A's GLM/Kimi name checks.
- Why: B replaced the hardcoded model-name mapping with the catalog's effort levels and added the reasoning_toggle entry, newly making catalog data the decision source.
- Evidence: `"reasoning_toggle": true,`
- Rule: R12
- Your answer: 
