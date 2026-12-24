# Scope batch S-d (32 events)

Question: Did something enter, or did real use cases only leave (contracted)? Both = bidirectional; neither = preserved.

Leave 'Your answer' empty to accept the suggestion.

## 1. Kilo-Org/kilocode#B13340 (lean): suggest **contracted**

- B: https://github.com/Kilo-Org/kilocode/pull/13340  A: https://github.com/Kilo-Org/kilocode/pull/11891
- Repair action: when the last finished assistant turn is not a compaction summary, the program feeds its provider-reported context size into the output-token cap instead of the byte-based estimate
- Why: Left: a finished turn followed by a trailing unfinished assistant (aborted or errored step) no longer supplies the reported size, so the cap falls back to the estimate; zero prompt-usage reports also drop out but are degenerate. Entered for the output cap: nothing. If the action is framed more broadly as 'use the provider report instead of the estimate', B's new use of the report in the compaction preflight (shouldCompact) would count as entered and the label becomes bidirectional.
- Evidence: `if (input.assistant?.id !== input.finished.id) return undefined; if (t.input + t.cache.read + t.cache.write === 0) return undefined`
- Rule: R2, S1/K2, S3, pattern 7; DeepSeek runs: contracted,contracted,bidirectional
- Your answer: 

## 2. QwenLM/qwen-code#B12531 (lean): suggest **contracted**

- B: https://github.com/QwenLM/qwen-code/pull/12531  A: https://github.com/QwenLM/qwen-code/pull/6976
- Repair action: when a permission or disabled-tool rule names an MCP tool by a legacy or pre-normalization spelling, the program matches it to the provider-safe registered tool name
- Why: Left: rules that matched only after normalizing both sides (normalizeMcpToolName(pattern) === normalizeMcpToolName(toolName)), sanitized wildcard prefixes, and truncated legacy aliases without a preserved server boundary no longer grant to the tool; grants also stop when another registered server claims the same spelling. Entered: none clearly; raw, provider-safe and published legacy spellings were already matched by the old normalization.
- Evidence: `G-: normalizeMcpToolName(pattern) === normalizeMcpToolName(toolName). G+: rawToolName !== undefined && pattern === rawToolName; alias.length === rawLength || legacyReductionVouchesForServer(...)`
- Rule: R3, pattern 4, pattern 7, S3; DeepSeek runs: contracted,bidirectional,contracted
- Your answer: 

## 3. QwenLM/qwen-code#B13227 (lean): suggest **expanded**

- B: https://github.com/QwenLM/qwen-code/pull/13227  A: https://github.com/QwenLM/qwen-code/pull/12773
- Repair action: when a fast model is chosen in the web picker, the program keeps the provider-endpoint pin (authType:id\0baseUrl) rather than overwriting it with a bare id that resolves to the first same-id provider
- Why: Entered: every web fast-model pick sent as an ACP route id is now resolved server-side (prepareSettingWrite) to a pinned authType:id\0baseUrl selector, and /model --fast also accepts route ids, so picking a specific endpoint now pins it. Left: nothing; re-confirming an already pinned row writes the same pin again. If the action is framed narrowly as A's 'skip the write when the bare id matches the existing pin', B deleted it and the label would be contracted (R10).
- Evidence: `persistedValue = resolveAcpFastModelSelector(value, models.getAllConfiguredModels()); ... `${selector}\0${model.registryBaseUrl ?? ''}``
- Rule: S3, S4, R10 (framing), R1; K1 (gh pr diff 13227: prepareSettingWrite hunk cut from input); DeepSeek runs: contracted,contracted,expanded
- Your answer: 

## 4. QwenLM/qwen-code#B1993 (lean): suggest **expanded**

- B: https://github.com/QwenLM/qwen-code/pull/1993  A: https://github.com/QwenLM/qwen-code/pull/1534
- Repair action: when an output-language.md file exists, the program loads it as a context file (otherwise it leaves outputLanguageFilePath undefined)
- Why: Entered: a project-level .qwen/output-language.md now gets loaded (and wins over the global one); user memory, which includes it, is now also added to subagent system prompts. Left: nothing; a global file alone is still loaded. If the action is framed as A's fallback 'set the path to undefined when the global file is missing', the case 'global missing, project present' leaves that skip and the label would be contracted.
- Evidence: `if (fs.existsSync(projectOutputLanguagePath)) { outputLanguageFilePath = projectOutputLanguagePath; } else if (fs.existsSync(globalOutputLanguagePath)) {...}`
- Rule: S3, S4, pattern 1, pattern 6 (framing); DeepSeek runs: contracted,contracted,contracted
- Your answer: 

## 5. QwenLM/qwen-code#B3270 (lean): suggest **contracted**

- B: https://github.com/QwenLM/qwen-code/pull/3270  A: https://github.com/QwenLM/qwen-code/pull/661
- Repair action: when a buffered raw input chunk on Windows has no carriage return, or is a lone return, the program writes it as normal keypresses instead of wrapping it as a paste (keeps arrow keys working)
- Why: Left: multi-byte chunks that contain an embedded Tab but no CR were passed through as keypresses at G- and are now wrapped as a paste. Entered: nothing for the pass-through. If the action is framed as 'wrap multi-line chunks as a paste', the tab chunks have entered and the label would be expanded.
- Evidence: `const hasEmbeddedTab = data.length > 1 && data.includes(0x09); return !isSingleReturn && (hasReturn || hasEmbeddedTab);`
- Rule: S3, R2, pattern 6, pattern 7; DeepSeek runs: expanded,contracted,contracted
- Your answer: 

## 6. QwenLM/qwen-code#B5183 (lean): suggest **contracted**

- B: https://github.com/QwenLM/qwen-code/pull/5183  A: https://github.com/QwenLM/qwen-code/pull/4215
- Repair action: when queued user prompts are drained mid-turn after tool execution, the program records each one through chat recording (and injects it into the tool-result request)
- Why: Left: mid-turn @-command messages whose resolution is blocked (shouldProceed false with tool displays), fails or times out are now skipped with 'continue', so they are no longer recorded or injected; messages after a mid-loop abort are also dropped. Entered: nothing new; attached image/file parts for messages already recorded mean the action does more for the same trigger (S5/K3). A reviewer who treats failed @-file references as degenerate would label this preserved.
- Evidence: `if (shouldSkipMidTurnMessage) { continue; } ... catch (error) { ... addItem({type: MessageType.WARNING, text: `Could not attach file: ...`}); continue; }`
- Rule: R2, S5/K3, S1 (judgement on failed @ references); DeepSeek runs: contracted,contracted,contracted
- Your answer: 

## 7. QwenLM/qwen-code#B8087 (lean): suggest **bidirectional**

- B: https://github.com/QwenLM/qwen-code/pull/8087  A: https://github.com/QwenLM/qwen-code/pull/8033
- Repair action: when the final GitHub comment publication fails with a definite no-write error (rate limit), the program retries the delivery
- Why: Left: a 429 without x-ratelimit-remaining: 0 (for example a secondary rate limit) is no longer treated as a retryable no-write error. Entered: definite no-write failures are now saved to a pending queue and retried later, including on channel start (a new call site, retryPendingFinalDeliveries). Under strict S5 (same trigger, the action only does more), the queue would not count as entered and the label would be contracted.
- Evidence: `G-: e.status === 429 || (e.status === 403 && remaining === 0)  G+: (e.status === 403 || e.status === 429) && Number(...['x-ratelimit-remaining']) === 0`
- Rule: pattern 4, R2, S4 vs S5/K3; DeepSeek runs: bidirectional,bidirectional,bidirectional
- Your answer: 

## 8. QwenLM/qwen-code#B8488 (lean): suggest **contracted**

- B: https://github.com/QwenLM/qwen-code/pull/8488  A: https://github.com/QwenLM/qwen-code/pull/8472
- Repair action: when a DashScope request has tool_choice 'required' while thinking is enabled (thinkingMandatory, enable_thinking true, or a reasoning_effort other than 'none'), the program drops tool_choice
- Why: Left: non-qwen models on the DashScope endpoint that carry a reasoning_effort no longer get tool_choice dropped, because the clause is now gated by isQwenFamilyWireModel. Entered: nothing for this action. B also widened A's other behaviour, reasoning_effort for qwen3.8-max, from exact names to a prefix match (dated snapshots entered); if that behaviour is taken as the repair action, the label would be expanded, or bidirectional if both count.
- Evidence: `(DashScopeOpenAICompatibleProvider.isQwenFamilyWireModel(model) && typeof reasoningEffort === 'string' && reasoningEffort !== 'none')`
- Rule: S3, R3, pattern 4; DeepSeek runs: bidirectional,contracted,contracted
- Your answer: 

## 9. aaif-goose/goose#B11177 (lean): suggest **expanded**

- B: https://github.com/aaif-goose/goose/pull/11177  A: https://github.com/aaif-goose/goose/pull/9794
- Repair action: when a Bedrock model id is an Anthropic model, the program passes the canonical Anthropic thinking config (mode/effort) through additional_model_request_fields
- Why: Entered: canonical adaptive Claude models with thinking turned off now get an explicit {type: disabled} field, where G- returned None and sent nothing (the same fallback is added to the direct Anthropic format). Left: nothing; non-Anthropic ids still get no field ('?' early return instead of the Disabled fallback). If the action is framed as A's omission 'return None when thinking is Disabled', the adaptive-model case leaves that omission and the label would be contracted.
- Evidence: `ThinkingType::Disabled => { if !requires_explicit_thinking_disable(ANTHROPIC_PROVIDER_NAME, &anthropic_config.model_name) { return None; } Document::Object(..."disabled"...) }`
- Rule: S3, R17, pattern 1, pattern 6 (framing); DeepSeek runs: contracted,contracted,contracted
- Your answer: 

## 10. aaif-goose/goose#B12919 (lean): suggest **expanded**

- B: https://github.com/aaif-goose/goose/pull/12919  A: https://github.com/aaif-goose/goose/pull/10908
- Repair action: when a goose:// deep link arrives, the program routes it to a regular chat window (getRegularWindows) rather than a standalone app window, creating a new chat window in the most recent directory when needed
- Why: Entered: recipe/bot deep links (second-instance and open-url) now go through getRegularWindows and are delivered to an existing regular window (or queued until React is ready); G- always created a new window for them. Left: nothing; with no regular window a new chat is still created. If the action is framed as A's recipe-branch lines 'create a new chat window for a recipe link', the case 'a regular window exists' leaves and the label would be contracted.
- Evidence: `const regularWindows = getRegularWindows(); const targetWindow = focused && regularWindows.includes(focused) ? focused : regularWindows[0]; if (targetWindow) {... deliverRecipeDeepLink ...}`
- Rule: S3, S4, pattern 1; DeepSeek runs: contracted,expanded,contracted
- Your answer: 

## 11. anomalyco/opencode#B65067 (lean): suggest **expanded**

- B: https://github.com/anomalyco/opencode/pull/65067  A: https://github.com/anomalyco/opencode/pull/62123
- Repair action: when the browser model chunk fails to load (or the browser cannot open), the program unhides stored tabs and shows the error panel with Try again
- Why: Entered: tabs saved from the last run are now shown at once, before the model loads (saved || failed); the Failed/retry panel now also appears when the session's browser is unavailable. Left: nothing; a failed load still unhides tabs and shows the retry panel. If the action is framed as 'hide a stored tab until the model knows it', saved tabs leave the hiding and the label would be contracted.
- Evidence: `if (saved || state.status === "failed") return false ... <Match when={value().unavailable(props.session)}><Failed retry={() => value().retry(props.session)} /></Match>`
- Rule: S3, pattern 1, R17; DeepSeek runs: contracted,expanded,expanded
- Your answer: 

## 12. anomalyco/opencode#B69000 (lean): suggest **expanded**

- B: https://github.com/anomalyco/opencode/pull/69000  A: https://github.com/anomalyco/opencode/pull/54410
- Repair action: when a committed revert happens, the program keeps the instruction baseline (avoids resetting the instruction state) so the system prompt and prompt cache survive, clearing only when the fold cannot be kept
- Why: Nothing left: the early return for reverts that removed no update (through_seq < boundary) is unchanged. Entered: reverts that removed an update but whose surviving notices can be rebuilt now keep the baseline, and forks now seed from the parent's boundary state. Depends on framing: if the action is taken as 'clear the state' (A's comment), fewer reverts clear and it reads contracted.
- Evidence: `G+: if (!state || state.through_seq < boundary) return; const kept = yield* at(db, sessionID, boundary - 1); if (!kept) return ...delete...; else update through_seq/current_values`
- Rule: S3, R17, S4, boundary pattern 1; DeepSeek runs: contracted,expanded,contracted
- Your answer: 

## 13. charmbracelet/crush#B2982 (lean): suggest **expanded**

- B: https://github.com/charmbracelet/crush/pull/2982  A: https://github.com/charmbracelet/crush/pull/2904
- Repair action: when the model cannot use a configured reasoning effort, the program omits the reasoning-effort option from the provider request
- Why: Nothing left that was suppressed before. Entered: openrouter and vercel models with CanReason false, and efforts not listed in ReasoningLevels on every provider, are now kept out of the request. Depends on framing: if the action is read as 'set the effort', those cases leave and it reads contracted.
- Evidence: `shouldSetEffort := model.CatwalkCfg.CanReason && slices.Contains(model.CatwalkCfg.ReasoningLevels, model.ModelCfg.ReasoningEffort)`
- Rule: S3, boundary pattern 6, R17; DeepSeek runs: expanded,contracted,contracted
- Your answer: 

## 14. google-gemini/gemini-cli#B11815 (lean): suggest **bidirectional**

- B: https://github.com/google-gemini/gemini-cli/pull/11815  A: https://github.com/google-gemini/gemini-cli/pull/3727
- Repair action: when a path is ignored by .gitignore or .geminiignore under the respectGitIgnore/respectGeminiIgnore options, the program skips (or rejects) it
- Why: getFolderStructure (A's lines) is unchanged in effect. But the zed @-command and ReadFile sites now use the shared flag-aware check. .geminiignore paths in @-commands and .gitignore paths in ReadFile entered. Git-ignored @-command paths with respectGitIgnore=false, and gemini-ignored ReadFile paths with respectGeminiIgnore=false, are no longer skipped, so they left. Under strict S3 (only getFolderStructure counts) the label would be preserved.
- Evidence: `zed G-: if (fileDiscovery.shouldGitIgnoreFile(pathName)) -> G+: shouldIgnoreFile(pathName, fileFilteringOptions); read-file G-: shouldGeminiIgnoreFile -> G+: shouldIgnoreFile`
- Rule: S3, S4, R2, boundary pattern 3; DeepSeek runs: preserved,bidirectional,bidirectional
- Your answer: 

## 15. google-gemini/gemini-cli#B15679 (lean): suggest **preserved**

- B: https://github.com/google-gemini/gemini-cli/pull/15679  A: https://github.com/google-gemini/gemini-cli/pull/8373
- Repair action: when non-interactive auth validation succeeds, the program refreshes authentication with the resolved auth type
- Why: refreshAuth only moved from validateNonInteractiveAuth to its caller, and the main non-interactive path refreshes in the same situations. In the sandbox, the non-interactive branch now runs the enforcedType check first, so an enforced-type mismatch no longer refreshes. That mismatch is an error case A itself rejects, and the sandbox refresh was a separate site. If the sandbox refresh counts as the same action, the mismatch case left (contracted).
- Evidence: `G+ main: const authType = await validateNonInteractiveAuth(...); await config.refreshAuth(authType); sandbox else-branch: validateNonInteractiveAuth(...) then refreshAuth`
- Rule: S4, S3, R2, boundary pattern 7; DeepSeek runs: preserved,preserved,contracted
- Your answer: 

## 16. google-gemini/gemini-cli#B17146 (lean): suggest **expanded**

- B: https://github.com/google-gemini/gemini-cli/pull/17146  A: https://github.com/google-gemini/gemini-cli/pull/5911
- Repair action: when a grep search reaches the total match limit (DEFAULT_TOTAL_MAX_MATCHES = 20000), the program stops and truncates the results and marks them as limited
- Why: Entered: the GrepTool in grep.ts (git grep, system grep and JS fallback) now also stops at the 20000-match limit across workspace directories. The ripGrep limit is unchanged (moved to constants.ts, value 20000). A new 30 s timeout could stop a very slow search before it reaches the limit. I read that as a separate safety abort, not a real use case leaving. The grep.ts G+ code and the constants were read with gh pr diff (K1).
- Evidence: `gh pr diff: +export const DEFAULT_TOTAL_MAX_MATCHES = 20000; grep.ts +const remainingLimit = totalMaxMatches - allMatches.length; ... maxMatches: remainingLimit`
- Rule: S4, R18, K1, boundary pattern 1; DeepSeek runs: preserved,contracted,preserved
- Your answer: 

## 17. google-gemini/gemini-cli#B18277 (lean): suggest **preserved**

- B: https://github.com/google-gemini/gemini-cli/pull/18277  A: https://github.com/google-gemini/gemini-cli/pull/14142
- Repair action: when a settings scope contains deprecated settings (disable* booleans, experimental agent settings), the program migrates them to the new keys
- Why: Migration still runs for all four scopes with the same triggers. For System and SystemDefaults it is now applied only in memory (not saved) and a warning is shown. Nothing entered or left under S5/K3. If the action is framed as 'migrate and save the file', system files left (contracted). B's warning says they 'could not be migrated automatically'.
- Evidence: `G+ setValue: setNestedProperty(settingsFile.settings, ...); if (this.isPersistable(settingsFile)) { ... saveSettings(settingsFile); }`
- Rule: S5, K3, S3, R2; DeepSeek runs: preserved,preserved,contracted
- Your answer: 

## 18. google-gemini/gemini-cli#B21487 (lean): suggest **bidirectional**

- B: https://github.com/google-gemini/gemini-cli/pull/21487  A: https://github.com/google-gemini/gemini-cli/pull/17185
- Repair action: when fs.realpathSync fails while validating a path, the program falls back to a resolved path instead of failing
- Why: Left: non-ENOENT realpath failures such as EACCES (permission-denied path component) no longer fall back; robustRealpath rethrows them. ELOOP/ENOTDIR are near-degenerate. Entered: non-existent children under symlinked parents now resolve through their parents, and WorkspaceContext.fullyResolvedPath uses the shared helper, so file symlinks to missing targets fall back instead of throwing.
- Evidence: `G- isPathAllowed: try { fs.realpathSync(p) } catch { path.resolve(p) }; G+ robustRealpath: if (e.code === 'ENOENT') {...recursive parent...} throw e;`
- Rule: R2, R17, S4, S1/K2; DeepSeek runs: bidirectional,bidirectional,contracted
- Your answer: 

## 19. google-gemini/gemini-cli#B22231 (lean): suggest **bidirectional**

- B: https://github.com/google-gemini/gemini-cli/pull/22231  A: https://github.com/google-gemini/gemini-cli/pull/15348
- Repair action: when a child process is spawned, the program sanitizes its environment by redacting secret-like values (URL credentials, JWTs) and blocked variables
- Why: Entered: the grep tool's spawns (command check, git grep, system grep) now go through sandboxManager.prepareCommand, which sanitizes the environment. Before B they inherited process.env. Left: PTY runs no longer force redaction when the user set enableEnvironmentVariableRedaction=false, and GIT_CONFIG_* values are now allow-listed in the PTY path. The bounded regexes only drop oversized or whitespace values, which are degenerate. The sandboxManager and grep.ts changes were read with gh pr diff (K1).
- Evidence: `sandboxManager: - enableEnvironmentVariableRedaction: true, // Forced  + ...?.enableEnvironmentVariableRedaction ?? true; grep.ts + sandboxManager.prepareCommand({... env: process.env})`
- Rule: S4, R2, R3, S1/K2, K1; DeepSeek runs: preserved,contracted,expanded
- Your answer: 

## 20. google-gemini/gemini-cli#B29833 (lean): suggest **expanded**

- B: https://github.com/google-gemini/gemini-cli/pull/29833  A: https://github.com/google-gemini/gemini-cli/pull/29672
- Repair action: when a shell command token is a safe flag, a non-high-risk value, or otherwise a likely false positive, the program does not flag it as an untrusted flag (A: eliminate false-positive security warnings)
- Why: Entered: more tokens are now exempt from flagging. Non-high-risk flags seen only in local shell output (now matched against externalTokens), workspace-local paths (isWorkspaceLocalPath) and flags the user already approved no longer trigger warnings. Nothing that was exempt became flagged. Depends on framing: if the action is 'flag untrusted arguments' (the detected.add checks), these cases leave and it reads contracted, as all three DeepSeek runs said.
- Evidence: `G+: isHighRiskFlag || !untrustedContext.externalTokens ? untrustedTokens : externalTokens; Check 2: ... && !isWorkspaceLocalPath(token, options)`
- Rule: S3, boundary pattern 6, R3; DeepSeek runs: contracted,contracted,contracted
- Your answer: 

## 21. google-gemini/gemini-cli#B29989 (lean): suggest **bidirectional**

- B: https://github.com/google-gemini/gemini-cli/pull/29989  A: https://github.com/google-gemini/gemini-cli/pull/18720
- Repair action: when text contains escaped newline sequences (backslash-n, backslash-r-backslash-n), the program converts them into real newlines
- Why: Left: escaped newlines inside backtick code spans, quoted tokens ("\n"), double-escaped backslashes and Windows drive paths (C:\new) are now kept on purpose (R3). Entered: Banner.tsx and useBanner.ts now call the shared normalizer instead of their own backslash-n-only replace, so escaped CRLF in banner text is now converted as one newline. If those banner sites count as moved code, the label is contracted.
- Evidence: `G- value.replace(/\\r\\n/g,'\n').replace(/\\n/g,'\n'); G+ NON_CODE_ESCAPED_NEWLINE_REGEX keeps quoted/double-escaped; Banner: rawText.replace(/\\n/g,...) -> normalizeEscapedNewlines`
- Rule: R3, S4, R17, boundary pattern 3; DeepSeek runs: bidirectional,contracted,contracted
- Your answer: 

## 22. google-gemini/gemini-cli#B7634 (lean): suggest **preserved**

- B: https://github.com/google-gemini/gemini-cli/pull/7634  A: https://github.com/google-gemini/gemini-cli/pull/3662
- Repair action: when a quota/429 failover switches to the Flash fallback model, the program stops the current request instead of auto-executing it on Flash
- Why: The stop/continue decisions only moved from the AppContainer handler into useQuotaAndFallback and handleFallback. Pro-quota 'continue' retried with Flash and 'auth' stopped, both before and after B. Generic and other quota errors stopped before and after. The quotaErrorOccurred && Flash guard is unchanged except for a falsy-model default, which is degenerate. The removed G- AppContainer handler was read with gh pr diff (K1).
- Evidence: `G- AppContainer: if (shouldContinueWithFallback) {... return true;} ... return false; // Don't continue  | G+ hook: Pro -> intent ('retry'|'auth'); else return 'stop';`
- Rule: S4, S1/K2, K1; DeepSeek runs: bidirectional,preserved,preserved
- Your answer: 

## 23. openai/codex#B32229 (lean): suggest **preserved**

- B: https://github.com/openai/codex/pull/32229  A: https://github.com/openai/codex/pull/6574
- Repair action: when stored MCP OAuth credentials are near expiry (token_needs_refresh(expires_at)), the program refreshes the tokens and persists them
- Why: The trigger (token_needs_refresh on the snapshot) and the call sites are unchanged. The refresh now runs inside a locked transaction. Missing credentials or an empty refresh token are degenerate. When another process already refreshed, the fresh tokens are adopted without contacting the provider. If the action is 'call the provider to refresh', that concurrent-refresh case left and the label is contracted.
- Evidence: `G+ refresh_transaction: let latest = credential_store.load(...); if !token_needs_refresh(latest.expires_at) { 'adopting newer MCP OAuth credentials without contacting the provider' ... return Ok(()) }`
- Rule: S5, S1/K2, R2; DeepSeek runs: contracted,contracted,preserved
- Your answer: 

## 24. Kilo-Org/kilocode#B12846 (sure): suggest **contracted**

- B: https://github.com/Kilo-Org/kilocode/pull/12846  A: https://github.com/Kilo-Org/kilocode/pull/12168
- Repair action: when an untrusted project agent/command Markdown file lies outside the allowed source scope, the program rejects reading it (InvalidError / guarded read failure, file skipped with a warning)
- Why: Left: agent/command directory symlinks that resolve outside the project and are exactly allowed by a global permission.markdown_source rule are now read through an extra external scope instead of rejected. Entered: nothing; every untrusted dir still gets dirSourceScope (source = dir), so no file loses its scope. If the action is framed as 'read through a confined scope', the same change reads as expanded.
- Evidence: `...(dirSourceScope ? [dirSourceScope] : []), ...ExternalMarkdown.scopes({dir, names, permission: result.permission, origins: result.permission_origins})`
- Rule: R2, R3, S3; K1 (gh api: dirSourceScope is set for every untrusted dir, config.ts L714-716); DeepSeek runs: contracted,expanded,expanded
- Your answer: 

## 25. QwenLM/qwen-code#B10007 (sure): suggest **expanded**

- B: https://github.com/QwenLM/qwen-code/pull/10007  A: https://github.com/QwenLM/qwen-code/pull/3491
- Repair action: when the /diff code opens an untracked file after the lstat regular-file check, the program refuses to follow a symlink swapped in at the final path component (ELOOP -> binary row / no hunk)
- Why: Entered: on platforms without O_NOFOLLOW (Windows) the refusal now runs through the lstat/open/fstat identity check, where G- silently opened with plain O_RDONLY. Left: nothing; POSIX behaviour is unchanged, and inode-0 volumes fall back to a plain open as G- already did on Windows.
- Evidence: `Callers must therefore never OR the flag in themselves... When O_NOFOLLOW is unavailable, the helper compensates with an lstat -> open -> fstat identity check`
- Rule: R17, pattern 1, S1; DeepSeek runs: contracted,expanded,expanded
- Your answer: 

## 26. QwenLM/qwen-code#B4117 (sure): suggest **contracted**

- B: https://github.com/QwenLM/qwen-code/pull/4117  A: https://github.com/QwenLM/qwen-code/pull/3963
- Repair action: when /model --fast <id> names a model that is not available for the current auth type, the program rejects it with an 'unavailable model' error
- Why: Left: a bare fast-model id configured only under another auth type is now accepted, because the check uses getAllConfiguredModels() when the selector has no auth type. Entered: only selectors that resolveModelId cannot parse, which are malformed input (degenerate).
- Evidence: `const availableModels = selector.authType ? config.getAvailableModelsForAuthType(selector.authType) : config.getAllConfiguredModels();`
- Rule: R3, S1/K2, pattern 6; DeepSeek runs: contracted,contracted,contracted
- Your answer: 

## 27. QwenLM/qwen-code#B6288 (sure): suggest **contracted**

- B: https://github.com/QwenLM/qwen-code/pull/6288  A: https://github.com/QwenLM/qwen-code/pull/5602
- Repair action: when QWEN_CODE_API_TIMEOUT_MS is not a strict positive decimal integer, the program ignores it and keeps the lower-priority timeout
- Why: Left: the value 0 is no longer ignored; it is now accepted as the deliberate 'disable timeout' setting. Entered: nothing; malformed values such as 1.5e5, hex or fractions are still ignored.
- Evidence: `G-: const parsed = parsePositiveIntegerEnv(raw, 0); if (parsed > 0) {...}  G+: if (!/^\d+$/.test(trimmed)) return; ... generationConfig.timeout = parsed;`
- Rule: R3, R18, pattern 6; DeepSeek runs: contracted,contracted,contracted
- Your answer: 

## 28. anomalyco/opencode#B31001 (sure): suggest **expanded**

- B: https://github.com/anomalyco/opencode/pull/31001  A: https://github.com/anomalyco/opencode/pull/13037
- Repair action: when an AWS credential source is present (profile, access key, bearer token, web identity token file, container credentials), the program autoloads the amazon-bedrock provider
- Why: Entered: a provider.options.apiKey in the config now counts as a credential, so the provider autoloads (and skips the credential chain) with no AWS env variables. Left: nothing; every old credential source still autoloads. Framed as the skip 'return { autoload: false }', fewer cases are skipped, which under pattern 6 also means no use case was lost.
- Evidence: `if (!profile && !awsAccessKeyId && !awsBearerToken && !configApiKey && !awsWebIdentityTokenFile && !containerCreds) return { autoload: false }`
- Rule: pattern 1, pattern 6, R2; DeepSeek runs: contracted,contracted,expanded
- Your answer: 

## 29. cline/cline#B8175 (sure): suggest **contracted**

- B: https://github.com/cline/cline/pull/8175  A: https://github.com/cline/cline/pull/8148
- Repair action: when a local stdio MCP server is connected, the program lets it through the enterprise check unless enterprise config blocks it (restoring connections that were wrongly blocked)
- Why: Left: non-GitHub local servers that are not on a non-empty enterprise allowlist used to be let through and are now blocked on purpose. Nothing entered: the empty-remote-config early exit lets through the same servers G- already let through. Seen as a 'block' action, the same change would read expanded (pattern 6), but A's repair was letting servers through.
- Evidence: `G-: // Non-GitHub local servers are allowed when there's an allowlist; G+: if (hasAllowlist) { ... if (!allowedIds.includes(name)) return }`
- Rule: S3, R2, R3; DeepSeek runs: expanded,expanded,contracted
- Your answer: 

## 30. google-gemini/gemini-cli#B15218 (sure): suggest **expanded**

- B: https://github.com/google-gemini/gemini-cli/pull/15218  A: https://github.com/google-gemini/gemini-cli/pull/1580
- Repair action: when the system clipboard holds an image on a supported platform, the program saves it to a temp file under .gemini-clipboard and returns its path for pasting
- Why: Entered: Windows (win32) clipboard images are now detected and saved via PowerShell, and Alt+V is a new paste binding. Nothing left: the darwin path is unchanged. The 'not darwin' guard is the trigger, not the repair, so Windows leaving that early return means Windows entered the action.
- Evidence: `G+: if (process.platform === 'win32') { ... ContainsImage() }; if (process.platform !== 'darwin' && process.platform !== 'win32') return null;`
- Rule: S3, boundary pattern 1; DeepSeek runs: expanded,contracted,contracted
- Your answer: 

## 31. google-gemini/gemini-cli#B18470 (sure): suggest **contracted**

- B: https://github.com/google-gemini/gemini-cli/pull/18470  A: https://github.com/google-gemini/gemini-cli/pull/17185
- Repair action: when a path is outside the allowed workspace/temp boundaries, the program skips or rejects access to it
- Why: Left: @-included paths outside the workspace that the user grants permission for are no longer skipped. They are allow-listed for the session and processed, and read tools accept them through validatePathAccess(..., 'read'). Nothing entered: no new rejection situation was added.
- Evidence: `G- resolveFilePaths: if (!config.isPathAllowed(resolvedPathName)) { ... will be skipped ... continue; } -> removed in G+; PR: 'If they do, we allow-list that path for the session'`
- Rule: R2, R3; DeepSeek runs: contracted,contracted,contracted
- Your answer: 

## 32. google-gemini/gemini-cli#B28790 (sure): suggest **contracted**

- B: https://github.com/google-gemini/gemini-cli/pull/28790  A: https://github.com/google-gemini/gemini-cli/pull/9407
- Repair action: when a terminal quota or model-not-found error occurs, the program calls onPersistent429 to fall back to another model and retries with it
- Why: Left: capacity-exceeded TerminalQuotaErrors in interactive mode no longer trigger the fallback on the first two occurrences. They are retried silently, and fall back only when capacityAttempts reaches 3. Nothing entered: no new error kind reaches onPersistent429. The unattended (no onPersistent429) path never ran the fallback.
- Evidence: `G+: if (capacityAttempts < MAX_SILENT_CAPACITY_ATTEMPTS) { useSilentRetry = true; ... } ... if (useSilentRetry ...) { classifiedError = retryable; } else { ... onPersistent429(...) }`
- Rule: R2, R3, boundary pattern 7; DeepSeek runs: contracted,contracted,contracted
- Your answer: 
