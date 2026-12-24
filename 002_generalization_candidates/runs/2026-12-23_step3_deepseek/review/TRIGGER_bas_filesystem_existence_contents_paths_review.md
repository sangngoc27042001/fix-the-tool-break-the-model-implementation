# Filesystem existence, contents, paths (17 items)

Question: does **Filesystem existence, contents, paths** apply to the trigger condition of this event?

## 1. Kilo-Org/kilocode#B10278: suggest **no** (lean; DeepSeek p=0.42)

- B: https://github.com/Kilo-Org/kilocode/pull/10278
- Repair action: when a send or command arrives with a local agent-manager context or (new in B) an explicit context directory, the program creates/continues the session in the directory chosen by resolveNewSessionDirectory instead of the default selected worktree
- Decision path: resolveSession passes its arguments and session state to resolveNewSessionDirectory, whose body (read via gh api at B's merge commit) tests sessionID, then B's new `if (input.contextDirectory) return input.contextDirectory`, then forceWorkspaceRoot for agentManagerContext === 'local' or a sessionDirectories lookup on current/context session IDs; resolveSession creates the session with the returned dir. Message handlers pass msg.contextDirectory through without their own if.
- Why: Directories are only passed and returned as values; no file existence, contents or path-structure test decides the choice.
- Evidence: `workspaceDirectory: this.getRootDirectory(),`
- Rule: prompt boundary: argument carrying data
- Your answer: 

## 2. Kilo-Org/kilocode#B9746: suggest **yes** (lean; DeepSeek p=0.57)

- B: https://github.com/Kilo-Org/kilocode/pull/9746
- Repair action: when an 'always' approval is given (reply or saveAlwaysRules), the program auto-resolves other pending permission requests whose patterns are all allowed by the approved ruleset and not vetoed, now across sibling sessions
- Decision path: reply returns early for 'once'/'reject' and config-protected requests, then calls drainCovered unconditionally; drainCovered (src/kilocode/permission/drain.ts, read via gh api) skips `exclude` and ConfigProtection.isRequest entries, evaluates each pattern against entry.ruleset/approved and hardRuleset, and resolves only when all are allow.
- Why: ConfigProtection.isRequest (read via gh api) excludes requests whose patterns or filepath hit protected config paths or absolute directories, a path-based test that removes a real use case from the drain.
- Evidence: `if (ConfigProtection.isRequest(entry.info)) continue`
- Rule: R6; K1
- Your answer: 

## 3. OpenHands/OpenHands#B16666: suggest **no** (lean; DeepSeek p=0.38)

- B: https://github.com/OpenHands/OpenHands/pull/16666
- Repair action: When a conversation is created with a selected workspace (now also repository, branch, provider), the program stores these as server-side conversation tags in the create payload.
- Decision path: Inline in createConversation: buildWorkspaceTags yields a tag only for a non-empty workspace path, metadata fields are added when present, over-long values are dropped, and tags are written only if any remain.
- Why: The workspace path is only tested for presence (skip empty), not for existence, contents or path structure.
- Evidence: `const metadataTags = buildWorkspaceTags(workingDirOverride);`
- Rule: R6; boundary emptiness
- Your answer: 

## 4. OpenHands/OpenHands#B7691: suggest **no** (lean; DeepSeek p=0.37)

- B: https://github.com/OpenHands/OpenHands/pull/7691
- Repair action: When UID 1000 in the base image belongs to user pn (now also ubuntu), the Dockerfile deletes that user so the openhands user can be created.
- Decision path: Inline shell conditions in the Dockerfile RUN step: getent passwd 1000 piped to grep for the user name.
- Why: The check reads the image's user account database via getent (system/platform state of the base image), not file existence, contents or paths as such.
- Evidence: `(if getent passwd 1000 | grep -q ubuntu; then userdel ubuntu; fi)`
- Rule: taxonomy basis 4 vs 5
- Your answer: 

## 5. QwenLM/qwen-code#B11167: suggest **no** (lean; DeepSeek p=0.37)

- B: https://github.com/QwenLM/qwen-code/pull/11167
- Repair action: when the built document renderer bundle exceeds the byte cap, the build fails instead of emitting the oversized renderer
- Decision path: A's lines B changed are the byte-budget constants; the size comparison and throw live at top level of the same build.mjs script (comparison line not shown). The forbidden-input list is a separate guard not in A's changed lines.
- Why: The byte-cap check reads the bundle byte count (Counts), not file existence or paths; path patterns only apply to the forbidden-input guard.
- Evidence: `the build prints `Document export runtime is N bytes``
- Rule: S3
- Your answer: 

## 6. QwenLM/qwen-code#B14377: suggest **no** (lean; DeepSeek p=0.53)

- B: https://github.com/QwenLM/qwen-code/pull/14377
- Repair action: when a Turn whose submission was attempted is about to be terminally failed, the program cancels the admitted Turn through the Session's bound Harness first (B adds recovery-based cancellation after restarts and retries while it is not ready)
- Decision path: fail() re-reads the Turn, checks submissionAttempted, computes recoveryBlocked from the failure code and passes it to cancelAdmittedTurnBeforeTerminalFail, which checks harnessEventEpoch, workspace-files availability, `recoveryBlocked && workspace && RUNNING`, harnessBootId/bindHarness, and a caught 409 hosted_turn_recovery_required.
- Why: isWorkspaceFilesAvailable() reports whether the Harness's workspace-files service is up, and workspace() is a session field; no file existence, content or path is tested.
- Evidence: `if (session.workspace() != null && !harness.isWorkspaceFilesAvailable()) { return false; }`
- Rule: taxonomy basis 5
- Your answer: 

## 7. QwenLM/qwen-code#B1758: suggest **yes** (lean; DeepSeek p=0.38)

- B: https://github.com/QwenLM/qwen-code/pull/1758
- Repair action: When the first raw CLI argument is the CLI entry script path, the program removes it before yargs parsing.
- Decision path: Inline in parseArguments: rawArgv non-empty and rawArgv[0] ends with one of the entry-path suffixes (now including /dist/cli/cli.js).
- Why: The test examines the structure of a file path (the entry script path suffix), which the taxonomy lists under path structure and names.
- Evidence: `rawArgv[0].endsWith('/dist/cli/cli.js'))`
- Rule: boundary: score what the data is; taxonomy basis 5
- Your answer: 

## 8. QwenLM/qwen-code#B18726: suggest **yes** (lean; DeepSeek p=0.57)

- B: https://github.com/QwenLM/qwen-code/pull/18726
- Repair action: when a job runs on the self-hosted ECS pool, the workflow runs the pool-safe steps (restore ownership, sweep stale .qwen/.qwen.root-orig/trusted-ci-classifier entries, set up Maven); B reuses them via anchors in the Hosted Java E2E lanes it routes to ECS
- Decision path: Each step is guarded by `if: runner.environment == 'self-hosted'`; inside the sweep, each stale entry is removed only if it exists (`[ ! -e ] && [ ! -L ]` → continue). The runner environment is set by the job's runs-on routing (repository, kill-switch variable, trusted trigger).
- Why: The sweep removes an entry only when that stale path exists in the workspace, and that presence is the residue the repair targets.
- Evidence: `if [ ! -e "$stale_qwen" ] && [ ! -L "$stale_qwen" ]; then continue`
- Rule: taxonomy basis 5
- Your answer: 

## 9. QwenLM/qwen-code#B19512: suggest **yes** (lean; DeepSeek p=0.47)

- B: https://github.com/QwenLM/qwen-code/pull/19512
- Repair action: when microcompaction selects a compactable tool result or media part for clearing (after B also when replaying recorded edits on session resume), the program replaces it with a cleared placeholder or strips nested media
- Decision path: microcompactHistory fires on the time trigger (evaluateTimeBasedTrigger: settings minutes vs gap) or the size trigger (tool-result chars vs settings threshold), then per part checks clearMap kind, isAlreadyCleared, COMPACTABLE_TOOLS, isErrorResponse and the persisted-stub test before clearPart; replayMicrocompactionEdits applies recorded edits by source key and occurrence.
- Why: Read results for managed-memory file paths are preserved via a path test passed to microcompaction, excluding them from clearing.
- Evidence: `preserveReadFileResult: (filePath) =>
            isManagedMemoryPath(filePath, projectRoot, targetDir, owner),`
- Rule: R6
- Your answer: 

## 10. QwenLM/qwen-code#B3451: suggest **no** (lean; DeepSeek p=0.43)

- B: https://github.com/QwenLM/qwen-code/pull/3451
- Repair action: On Windows, the program merges PATH-like environment keys (Path, PATH, ...) into one canonical PATH before spawning a process; B extracts the helper and also applies it to MCP stdio servers.
- Decision path: normalizePathEnvForWindows checks process.platform === 'win32' and filters env keys by key.toLowerCase() === 'path'; the new call site in createTransport runs on the stdio branch (mcpServerConfig.command set, no SDK/auth-provider/httpUrl/url branch taken).
- Why: The existsSync(cwd) check only throws on a misconfigured cwd (defensive), and the repair tests env key names, not files or paths.
- Evidence: `if (mcpServerConfig.cwd && !existsSync(mcpServerConfig.cwd)) {`
- Rule: R6; Step 1 defensive exclusion
- Your answer: 

## 11. QwenLM/qwen-code#B9801: suggest **yes** (lean; DeepSeek p=0.52)

- B: https://github.com/QwenLM/qwen-code/pull/9801
- Repair action: When an existing review comment overlaps a new finding's location, the program classifies it as overlap so the duplicate finding is dropped.
- Decision path: Inline in classifyExistingComments: comment not stale or replied-to, then overlapsNewFinding (same file path and intersecting line ranges, start_line falling back to line).
- Why: Part of the overlap test is equality of the file path of the comment and the finding.
- Evidence: `if (finding.path !== (c.path ?? '')) return false;`
- Rule: taxonomy basis 5
- Your answer: 

## 12. anomalyco/opencode#B16422: suggest **yes** (lean; DeepSeek p=0.37)

- B: https://github.com/anomalyco/opencode/pull/16422
- Repair action: When on Windows a path uses a POSIX-style drive form (/c/, /cygdrive/c/, /mnt/c/, now also /c: and bare drive roots), the program rewrites it to a Windows drive path.
- Decision path: Inside windowsPath: process.platform === 'win32', then regex replacements on the path prefix; B newly routes git and project paths through Filesystem.resolve, which calls it.
- Why: The regexes test the structure of a file path (drive prefix forms), which is path structure rather than generic input text.
- Evidence: `.replace(/^\/cygdrive\/([a-zA-Z])(?:\/|$)/, (_, drive) => `${drive.toUpperCase()}:/`)`
- Rule: boundary: score what the data is; taxonomy basis 5
- Your answer: 

## 13. anomalyco/opencode#B64873: suggest **yes** (lean; DeepSeek p=0.57)

- B: https://github.com/anomalyco/opencode/pull/64873
- Repair action: When on Windows the chosen app is PowerShell (now also pwsh), the program launches it via cmd start with -NoExit in the target directory instead of passing the path as an argument.
- Decision path: Inline in openPath: application given, process.platform === 'win32' and a regex on path.basename(application).
- Why: The regex tests the file name (basename) of the resolved application executable path.
- Evidence: `/^(?:powershell|pwsh)(?:\.exe)?$/i.test(path.basename(application))`
- Rule: taxonomy basis 5 (path names)
- Your answer: 

## 14. google-gemini/gemini-cli#B15218: suggest **no** (lean; DeepSeek p=0.45)

- B: https://github.com/google-gemini/gemini-cli/pull/15218
- Repair action: when the clipboard contains an image on macOS or (after B) Windows, the program saves it to a temporary .gemini-clipboard file and returns its path
- Decision path: saveClipboardImage's inline platform gate (darwin or win32); the paste handler (not shown) is reached via the PASTE_CLIPBOARD key binding and checks clipboardHasImage, a predicate B also widened to Windows (PowerShell ContainsImage / macOS osascript regex).
- Why: The stat size check only verifies the saved file after the action; the deciding checks are platform and clipboard content.
- Evidence: `const stats = await fs.stat(tempFilePath);
          if (stats.size > 0) {`
- Rule: prompt Step 1
- Your answer: 

## 15. google-gemini/gemini-cli#B6910: suggest **no** (lean; DeepSeek p=0.52)

- B: https://github.com/google-gemini/gemini-cli/pull/6910
- Repair action: when GEMINI_SYSTEM_MD / GEMINI_WRITE_SYSTEM_MD holds a switch word in any letter case, the program treats it as an on/off switch rather than a path; otherwise it resolves the value (with ~ expansion) as the prompt file path.
- Decision path: resolvePathFromEnv lowercases the value, tests it against the switch words and returns {isSwitch, isDisabled, value}; getCoreSystemPrompt tests value/isDisabled/isSwitch to enable the override or write. existsSync only throws after the override is chosen.
- Why: The deciding input is the env-var text matched against switch words; the file-existence check only raises an error after the override is selected.
- Evidence: `if (['0', 'false', '1', 'true'].includes(lowerEnvVar)) {`
- Rule: Step 1 decision path
- Your answer: 

## 16. QwenLM/qwen-code#B17863: suggest **yes** (sure; DeepSeek p=0.57)

- B: https://github.com/QwenLM/qwen-code/pull/17863
- Repair action: when AUTO mode would auto-approve an allowed tool call that is a protected self-modification write, a classify-all shell call, or (new) an invocation that requires auto review on allow, the program forces auto-mode classifier review instead of approving
- Decision path: coreToolScheduler and Session compute `approvalMode === AUTO && shouldRequireAutoModeReviewForAllow(invocation, pmCtx, name, config)` inline and branch on `finalPermission === 'allow' && forceAutoReviewForAllow` before calling evaluateAutoMode; the helper (body via gh) ORs requiresAutoReviewOnAllow, shouldForceAutoModeReviewForAllow (protected write paths) and shouldClassifyAllShellForAutoMode.
- Why: The helper chain tests whether the write target is a protected path (gh autoMode.ts at merge commit).
- Evidence: `ctx.filePath &&
    isAutoModeProtectedWritePath(ctx.filePath)`
- Rule: K1 (gh api), R5
- Your answer: 

## 17. google-gemini/gemini-cli#B21487: suggest **yes** (sure; DeepSeek p=0.6)

- B: https://github.com/google-gemini/gemini-cli/pull/21487
- Repair action: When a tool path is inside the project temporary directory (or the workspace), the program allows the file operation instead of rejecting it as outside the workspace.
- Decision path: isPathAllowed (a predicate called by validatePathAccess) resolves real paths via resolveToRealPath (symlinks, non-existent children) and tests workspace containment and isSubpath of the temp dir.
- Why: The decision is path containment of resolved real paths, including symlink and existence handling.
- Evidence: `return isSubpath(resolvedTempDir, resolvedPath);`
- Rule: taxonomy basis 5
- Your answer: 
