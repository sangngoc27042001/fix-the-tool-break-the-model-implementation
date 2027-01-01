# History check: pairs for the user's decision

Each entry: one regression found by testing (its revealing tests) and one later change C linked to B within 90 days. The judge (DeepSeek V4.1 Flash, max) said C records the **same** broken behaviour, or was **unclear**. Decide `same` or `different` in the last line. Step 2 labels are not shown.

## 1. Kilo-Org/kilocode#B10952 — R1 ↔ PR#11505

**Regression R1.** What users lose: Starting plan mode in a fresh git worktree no longer pre-creates the default .kilo/plans directory when the reminder is injected, so anything relying on that directory existing before the plan file is written finds it missing.

- **Test:** insertPlanReminders creates the default plan directory for plan agent
  - Input: agent {name:'plan'} in fresh git worktree where .kilo/plans does not exist
  - G− (before B): creates the parent directory of Session.plan (.kilo/plans) as a side effect
  - G+ (after B): fs.stat(dir) throws ENOENT: no such file or directory, stat '<tmp>/.kilo/plans'; Gplus returns early without calling ensurePlanDir

**C = PR#11505**: fix(core): create the default `.kilo/plans` directory automatically when Plan mode starts (#11505) (c_trace; 17 days after B)

**Judge:** **same**. R1 is the loss of the default `.kilo/plans` directory creation in a fresh worktree during plan reminder injection. C#11505 changes the condition so ensurePlanDir also runs when no saved plan path exists, restoring that exact auto-creation behaviour.

- shared behaviour: When Plan mode starts in a directory where `.kilo/plans` does not exist, the harness must automatically create the default plan directory.
- evidence: PR#11505 title: "fix(core): create the default `.kilo/plans` directory automatically when Plan mode starts"; issue #11502: "we have the Kilo harness automatically create the directory if it does not exist when the user starts a session with the Plan agent"; diff changes `if (saved && !(await Filesystem.exists(target))) await ensurePlanDir(dir)` to `if (!saved || !(await Filesystem.exists(target))) await ensurePlanDir(dir)`.

**Your decision: same** 

## 2. OpenHands/OpenHands#B19256 — R1 ↔ PR#19369

**Regression R1.** What users lose: When startup fails and the launcher stops the stack, the static frontend is wrongly respawned (and then force-killed) instead of simply stopping, adding a spurious restart during failure teardown.

- **Test:** preservation: static frontend shutdown during failures > stops the static frontend during an automation startup failure without restarting it
  - Input: Launcher subprocess calls main({ skipNpmCheck: true, staticMode: true, staticDir, startAgentServer: stub, agentServerReadyTimeoutMs: 10000 }) with PATH node stub recording spawns (ingress exits 0 on SIGTERM, static exits by signal) and uv stub running an automation script that prints "Failed to apply SQLite migrations" and exits 3.
  - G− (before B): Launcher exits 1 with "The automation backend exited during startup (code 3)."; no service logs "Restarting ("; the static frontend is spawned exactly once while the stack is stopped.
  - G+ (after B): Gplus logs "[static] Restarting (1/3)..." after the automation failure and respawns the static server during stopServices (then force-stops it three seconds later), because stopServices sending SIGTERM to static triggers spawnService onUnexpectedExit and superviseService schedules a restart; Gminus stops static once and does not respawn it.

**C = PR#19369**: docs(verify-openhands): map maintenance 2026-11-05 (b_xref_pr; 1 days after B)

**Judge:** **same**. C files and records issue #19364, explicitly identifying #19256 as the cause and naming watchAutomationStartup as one of the stop paths with the bug. The mechanism and observable failure—static is respawned during stopServices failure teardown—match R1's test, even though the repro uses the give-up path.

- shared behaviour: Stopping the stack after a failure treats the static frontend's SIGTERM exit as unexpected and respawns it mid-teardown instead of simply stopping it.
- evidence: Summary: '#19364 (F26.service-restart): after a give-up, the launcher restarts the static server mid-stop. Regression from #19256. Fix: #19368.' The linked issue says 'The static server is restarted in the middle of the stop' and 'Cause ... the give-up branch of superviseService (and watchAutomationStartup) calls stopServices() without marking those exits as expected', with logs showing '[static] Restarting (1/3)...' and '[static] Starting on port ...' before 'Force stopping...'.

**Your decision: same** 

## 3. OpenHands/OpenHands#B19256 — R1 ↔ PR#19387

**Regression R1.** What users lose: When startup fails and the launcher stops the stack, the static frontend is wrongly respawned (and then force-killed) instead of simply stopping, adding a spurious restart during failure teardown.

- **Test:** preservation: static frontend shutdown during failures > stops the static frontend during an automation startup failure without restarting it
  - Input: Launcher subprocess calls main({ skipNpmCheck: true, staticMode: true, staticDir, startAgentServer: stub, agentServerReadyTimeoutMs: 10000 }) with PATH node stub recording spawns (ingress exits 0 on SIGTERM, static exits by signal) and uv stub running an automation script that prints "Failed to apply SQLite migrations" and exits 3.
  - G− (before B): Launcher exits 1 with "The automation backend exited during startup (code 3)."; no service logs "Restarting ("; the static frontend is spawned exactly once while the stack is stopped.
  - G+ (after B): Gplus logs "[static] Restarting (1/3)..." after the automation failure and respawns the static server during stopServices (then force-stops it three seconds later), because stopServices sending SIGTERM to static triggers spawnService onUnexpectedExit and superviseService schedules a restart; Gminus stops static once and does not respawn it.

**C = PR#19387**: fix(runtime): suppress service restarts during stack shutdown (b_xref_issue+c_trace; 31 days after B)

**Judge:** **same**. This is the direct fix for the failure-teardown static restart: stopServices now marks stopped children as expected so static gets no unexpected-exit callback and is not restarted. C explicitly tests the automation-startup failure path that R1 exercises.

- shared behaviour: Stopping the stack on failure marks the static frontend's exit as expected, so it is not respawned during teardown.
- evidence: Body: 'Cover healthy-peer shutdown, a restart already waiting on its timer, and the existing automation-startup failure path.' Validation: 'Extended the existing POSIX automation-startup failure test to assert that stopping emits neither restart lines nor crash-exit lines.' Diff adds expectedServiceExits and marks every process expected in stopServices: 'for (const proc of processes.values()) expectedServiceExits.add(proc);', and spawnService skips onUnexpectedExit for expected exits.

**Your decision: same** 

## 4. OpenHands/OpenHands#B19256 — R1 ↔ PR#20314

**Regression R1.** What users lose: When startup fails and the launcher stops the stack, the static frontend is wrongly respawned (and then force-killed) instead of simply stopping, adding a spurious restart during failure teardown.

- **Test:** preservation: static frontend shutdown during failures > stops the static frontend during an automation startup failure without restarting it
  - Input: Launcher subprocess calls main({ skipNpmCheck: true, staticMode: true, staticDir, startAgentServer: stub, agentServerReadyTimeoutMs: 10000 }) with PATH node stub recording spawns (ingress exits 0 on SIGTERM, static exits by signal) and uv stub running an automation script that prints "Failed to apply SQLite migrations" and exits 3.
  - G− (before B): Launcher exits 1 with "The automation backend exited during startup (code 3)."; no service logs "Restarting ("; the static frontend is spawned exactly once while the stack is stopped.
  - G+ (after B): Gplus logs "[static] Restarting (1/3)..." after the automation failure and respawns the static server during stopServices (then force-stops it three seconds later), because stopServices sending SIGTERM to static triggers spawnService onUnexpectedExit and superviseService schedules a restart; Gminus stops static once and does not respawn it.

**C = PR#20314**: docs(verify-openhands): map maintenance 2026-12-05 (b_xref_issue; 34 days after B)

**Judge:** **same**. Although C is a feature-map documentation update with no launcher code change, it reports issue #19364 as fixed and carries its description, which covers the same static-server restart during stopServices failure teardown as R1 and names watchAutomationStartup. Thus it records the same broken behaviour as resolved.

- shared behaviour: Stopping the stack after a failure no longer respawns the static frontend mid-teardown because the stopped service's exit is treated as expected.
- evidence: Body lists '#19387: no service restarts during stack shutdown. Fixes #19364.' and 'F26.service-restart: the #19364 Known failure is removed. The give-up stop now logs only Stopping... lines, and the launcher exits 1 with its ports closed.' C also closes issue #19364, whose description states the static server restarts mid-stop because the give-up branch of superviseService '(and watchAutomationStartup)' calls stopServices() without marking exits expected.

**Your decision: same** 

## 5. OpenHands/OpenHands#B19256 — R2 ↔ PR#19387

**Regression R2.** What users lose: Shutting down the launcher within the one-second restart window after an ingress crash spawns a fresh ingress process during shutdown instead of cleanly stopping everything.

- **Test:** preservation: static frontend shutdown during failures > does not start another ingress when SIGTERM arrives during a restart delay
  - Input: Launcher subprocess runs --frontend-only --static with PATH node stub whose first ingress invocation records {kind: ingress, event: exit} and exits 1 (later invocations record stay and handle SIGTERM), static stays running; parent sends SIGTERM as soon as "Exited with code 1" appears in launcher output.
  - G− (before B): Launcher exits 0 and logs "Shutting down..."; ingress record list is only [{kind: ingress, event: exit}] and the launcher logs exactly one "Starting on port <ingressPort>" line.
  - G+ (after B): Gplus records a second ingress invocation ({kind: ingress, event: stay}) after SIGTERM: superviseService's setTimeout(launch, 1000) restart is neither cancelled nor guarded by shuttingDown, so the ingress is launched again during shutdown's stopServices wait; Gminus never restarts ingress.

**C = PR#19387**: fix(runtime): suppress service restarts during stack shutdown (b_xref_issue+c_trace; 31 days after B)

**Judge:** **same**. C's change cancels/guards the delayed launch when shutdown begins, which is exactly the missing guard in R2. Its stated test coverage of a restart already waiting on its timer matches R2's SIGTERM-during-restart-delay scenario.

- shared behaviour: Shutdown invalidates the supervisor's pending restart timer/callback so no new ingress is launched after SIGTERM arrives during the restart delay.
- evidence: Summary: 'Invalidate supervisor callbacks and pending restart timers when a stop begins' and 'Cover ... a restart already waiting on its timer'. Design Doc: 'A stop-generation counter invalidates callbacks and timers belonging to the old stack, so pending work cannot start a service after shutdown.' Diff guards launch and onUnexpectedExit with 'if (shuttingDown || stopGeneration !== serviceStopGeneration) return;' and increments serviceStopGeneration in stopServices().

**Your decision: same** 

## 6. OpenHands/OpenHands#B3775 — R1 ↔ PR#4014

**Regression R1.** What users lose: Models whose IDs merely contain a supported model name as a substring (e.g. Bedrock version-suffixed Claude IDs) now have Anthropic prompt caching silently enabled, sending Anthropic-only beta headers and cache_control blocks where none were sent before.

- **Test:** test_caching_inactive_for_supported_name_with_extra_suffix[claude-3-5-sonnet-20240620-custom]
  - Input: model=claude-3-5-sonnet-20240620-custom, caching_prompt=True
  - G− (before B): is_caching_prompt_active() returns False
  - G+ (after B): is_caching_prompt_active() returned True instead of False (substring match on supported model name)
- **Test:** test_caching_inactive_for_supported_name_with_extra_suffix[claude-3-haiku-20240307-extended]
  - Input: model=claude-3-haiku-20240307-extended, caching_prompt=True
  - G− (before B): is_caching_prompt_active() returns False
  - G+ (after B): is_caching_prompt_active() returned True instead of False (substring match on supported model name)
- **Test:** test_completion_has_no_beta_header_for_supported_name_with_extra_suffix
  - Input: model=claude-3-5-sonnet-20240620-custom, caching_prompt=True, completion(messages=[user hello])
  - G− (before B): litellm_completion receives no extra_headers and response content is 'ok'
  - G+ (after B): litellm_completion received extra_headers={'anthropic-beta': 'prompt-caching-2024-07-31'}; Gminus sent no extra_headers

**C = PR#4014**: Vision and prompt caching fixes (#4014) (c_trace; 19 days after B)

**Judge:** **same**. B had replaced exact list membership with substring matching, which enabled caching for suffixed model IDs. C removes the substring match and restores exact membership in CACHE_PROMPT_SUPPORTED_MODELS (adding a model_info capability check), so for the regression's inputs is_caching_prompt_active() is False again and no Anthropic beta header is sent. Thus C restores the G- behaviour for the broken input, even though it does not mention B or the substring issue explicitly.

- shared behaviour: Prompt caching (and its Anthropic beta header/cache_control) should be activated only for exact supported model IDs, not for models whose IDs merely contain a supported model name as a substring such as 'claude-3-5-sonnet-20240620-custom'.
- evidence: C's diff in openhands/llm/llm.py changes is_caching_prompt_active() from the substring check `self.config.model is True and any(model in self.config.model for model in cache_prompting_supported_models)` to the exact-membership check `self.config.caching_prompt is True and self.model_info is not None and self.model_info.get('supports_prompt_caching', False) and self.config.model in CACHE_PROMPT_SUPPORTED_MODELS`. C's title is 'Vision and prompt caching fixes' and body mentions 'fix prompt caching'; the extra_headers beta header remains gated by is_caching_prompt_active(), so with the exact check a suffixed model like 'claude-3-5-sonnet-20240620-custom' again returns False and receives no beta header.

**Your decision: same** 

## 7. OpenHands/OpenHands#B5576 — R1 ↔ PR#5989

**Regression R1.** What users lose: The finish tool payload sent to LLMs gains an extra empty parameters schema (and non-function-calling models lose the explicit 'No parameters are required for this function.' description and instead see a bare 'Parameters:' line).

- **Test:** test_get_tools_finish_tool_payload_preserved
  - Input: FinishTool constant and get_tools() default tool list
  - G− (before B): FinishTool / finish entry in get_tools() is {'type': 'function', 'function': {'name': 'finish', 'description': _FINISH_DESCRIPTION}} with no 'parameters' key
  - G+ (after B): finish tool function payload now includes an extra 'parameters': {} key

**C = PR#5989**: Revert "feat(config): enable/disable LLM model tools/funcs usage by config" (b_xref_pr+c_trace; 0 days after B)

**Judge:** **same**. The regression is the added `parameters: {}` key on the finish tool. Reverting B deletes exactly that added key, so the finish tool payload returns to the G- form with no 'parameters' key. The revert also fixes the malformed-schema error caused by the empty parameters object.

- shared behaviour: The finish tool payload should omit an empty 'parameters' schema; B added `parameters={}` and the revert removes it, restoring the original tool schema.
- evidence: C is a full revert of PR#5576 and its diff in openhands/agenthub/codeact_agent/function_calling.py removes `-        parameters={},` from FinishTool; the body reports an API error "tools.1.input_schema.type: Field required" and says reverting fixes it.

**Your decision: same** 

## 8. OpenHands/OpenHands#B6187 — R2 ↔ PR#6957

**Regression R2.** What users lose: Users who configure REPLAY_TRAJECTORY_PATH and run the CLI to replay a trajectory without a task can no longer start replay; the entry point now exits with 'No task provided'.

- **Test:** test_main_script_replay_task_matrix_preserved
  - Input: REPLAY_TRAJECTORY_PATH set, first with --task 'do thing', then with no task and tty stdin
  - G− (before B): With a task raises ValueError about user-specified task under replay; without a task proceeds with NullAction initial_user_action and no exception
  - G+ (after B): Without a task, raised ValueError('No task provided. Please specify a task through -t, -f.') at openhands/core/main.py:256 instead of proceeding with NullAction

**C = PR#6957**: fix: `task_str` validation not required for trajectory replay (#6957) (c_trace; 6 days after B)

**Judge:** **same**. The regression is exactly that B's unconditional 'No task provided' check broke task-less trajectory replay. PR#6957 restores the pre-B structure so replay without a task proceeds with NullAction, matching R2's test expectation.

- shared behaviour: Starting trajectory replay via the CLI with REPLAY_TRAJECTORY_PATH set and no task provided must proceed with a NullAction initial_user_action instead of failing with 'No task provided'.
- evidence: PR#6957 body: 'This PR is to fix broken trajectory replay feature due to incorrect `task_str` argument validation.' Diff adds `initial_user_action: Action = NullAction()` and moves `if not task_str: raise ValueError('No task provided...')` and the MessageAction creation inside `else:` of `if config.replay_trajectory_path:`.

**Your decision: same** 

## 9. OpenHands/OpenHands#B7578 — R1 ↔ PR#8103

**Regression R1.** What users lose: Users who hit context-window truncation when no events are forgotten (short/all-kept histories or repeated context-window errors) get an unexpected ValueError that errors out the session instead of graceful truncation and continuation.

- **Test:** test_handle_long_context_error_short_history
  - Input: Controller with 2-event history [user MessageAction id 1, agent MessageAction id 2], then _handle_long_context_error()
  - G− (before B): History unchanged, start_id set to first event id, and one AgentCondensationObservation with content 'Trimming prompt to meet context window limitations' added
  - G+ (after B): Raised ValueError: min() iterable argument is empty because no events are forgotten for a short history

**C = PR#8103**: Fix truncation, ensure first user message and log (#8103) (c_trace; 28 days after B)

**Judge:** **same**. R1 is the ValueError raised when min(forgotten_event_ids) is called with no forgotten events during _handle_long_context_error. PR#8103 directly adds an empty-set guard for those exact min/max calls, preventing the same crash for short histories. It therefore restores graceful handling of the regression's input.

- shared behaviour: Handling context-window truncation when no events are forgotten (empty forgotten_event_ids), which previously crashed with ValueError from min() instead of gracefully continuing.
- evidence: C diff in openhands/controller/agent_controller.py _handle_long_context_error guards the condensation event bounds: 'forgotten_events_start_id=min(forgotten_event_ids) if forgotten_event_ids else 0' and 'forgotten_events_end_id=max(forgotten_event_ids) if forgotten_event_ids else 0', and logs 'No events kept after applying conversation window.' It also reworks truncation to handle empty/edge cases instead of raising.

**Your decision: same** 

## 10. OpenHands/OpenHands#B8402 — R1 ↔ PR#9189

**Regression R1.** What users lose: Users with GitHub/GitLab provider tokens cannot load user/org-level microagents because the generated authenticated clone URL drops the provider host (e.g. 'https://<token>@owner/.openhands.git'), making the clone fail against a nonexistent host.

- **Test:** test_authenticated_clone_urls_preserve_provider_host
  - Input: Fake runtime with GitHub and GitLab ProviderTokens; ProviderHandler.verify_repo_provider is monkeypatched; clone_or_init_repo is called for owner/repo, then get_microagents_from_selected_repo is called for github.com/owner/repo and gitlab.com/owner/repo while observing all recorded CmdRunAction clone commands and (when present) Runtime._get_authenticated_git_url outputs.
  - G− (before B): All authenticated clone commands retain the provider host and repository path: existing clone_or_init_repo uses https://gh_token_value@github.com/owner/repo.git or https://oauth2:gl_token_value@gitlab.com/owner/repo.git, and any new org-level authenticated URLs for owner/.openhands must start with the same https://<auth>@github.com/ or https://oauth2:<auth>@gitlab.com/ prefix and end with /owner/.openhands.git.
  - G+ (after B): Gplus adds org-level clone commands whose authenticated URLs drop the provider host and collapse the owner/repo path: GitHub action 'git clone --depth 1 https://gh_token_value@owner/.openhands.git ...' and GitLab action 'git clone --depth 1 https://oauth2:gl_token_value@owner/.openhands.git ...'; Runtime._get_authenticated_git_url likewise returns 'https://gh_token_value@owner/.openhands.git' and 'https://oauth2:gl_token_value@owner/.openhands.git' instead of URLs containing github.com/ or gitlab.com/ and owner/.openhands.git. Gminus only emits the existing clone_or_init_repo command with the provider domain intact.

**C = PR#9189**: [Fix]: Loading microagents for integrations (#9189) (c_trace; 38 days after B)

**Judge:** **same**. PR#9189 directly fixes the malformed authenticated clone URL used for org-level microagents by re-inserting the provider domain and full repo path. This matches the exact broken behavior R1's test detects for GitHub and GitLab tokens.

- shared behaviour: Building authenticated git clone URLs that preserve the provider host (github.com/gitlab.com or configured token host) and full owner/repo path for org-level microagent repositories.
- evidence: Body: "This addresses the microagent authentication issue ... the actual issue was malformed git URLs in the authentication flow." Diff rewrites `_get_authenticated_git_url` to resolve provider/domain and build `remote_url = f'https://oauth2:{git_token.get_secret_value()}@{domain}/{repo_name}.git'` / `f'https://{git_token.get_secret_value()}@{domain}/{repo_name}.git'` instead of stripping `github.com/`/`gitlab.com/` from `repo_path`, and `get_microagents_from_org_or_user` now passes `org_openhands_repo` through this helper.

**Your decision: same** 

## 11. QwenLM/qwen-code#B13437 — R1 ↔ PR#13579

**Regression R1.** What users lose: XML-recovered write/edit/edit-style calls whose parameter text literally mentions an '<invoke>' tag (for example documentation content) are silently dropped instead of executing, leaving raw XML in the response and breaking the agent loop.

- **Test:** extractXmlToolCalls preserves an invoke call whose content parameter literally contains an invoke opener
  - Input: write_file invoke with file_path docs.md and content 'Use <invoke name="x"> for XML tool calls'
  - G− (before B): returns [{name:'write_file', args:{file_path:'docs.md', content:'Use <invoke name="x"> for XML tool calls'}}]
  - G+ (after B): returned [] instead of parsing the write_file call (new guard rejects any <invoke in paramsBlock, including inside a parameter value)
- **Test:** tryRecoverXmlToolCalls recovers an invoke call whose content parameter literally contains an invoke opener
  - Input: write_file invoke with file_path docs.md and content 'Use <invoke name="x"> for XML tool calls'
  - G− (before B): recovered true, one write_file functionCall with the literal content, remainingText ''
  - G+ (after B): returned recovered:false, functionCallParts:[], remainingText equal to the full input text

**C = PR#13579**: fix(core): recover outer XML calls with quoted call content (b_xref_pr+c_trace; 21 days after B)

**Judge:** **same**. PR#13579 is the direct follow-up to #13515 that closes the other half of #13492: it restores recovery of the enclosing write_file whose content contains raw XML invoke markup, removing the guard that rejected any `<invoke` inside a parameter value and reading the complete content as a literal argument. That is exactly the G− behaviour R1's two tests show was lost after B.

- shared behaviour: Recovering a complete outer XML write_file call whose parameter value literally contains raw `<invoke>` tool-call markup (documentation/example content) instead of dropping the call, while keeping the quoted markup inert and preserving it as literal argument data.
- evidence: Title: "fix(core): recover outer XML calls with quoted call content". Summary: "Closes the reported gap in #13492: a `write_file` whose `content` contains an unfenced example call is recovered exactly once with the complete content, and the quoted call never dispatches." Also: "the whole-text opener pre-scan, the unclosed-opener veto ... are gone"; "Reads a depth-paired value's complete extent ... instead of stopping at the flat match"; and the diff reworks recoverableToolCallBlocks around depth-paired parameter/value spans (ownedValueSpans, quotedValueSpans, blockSkipSpans) so tags inside a closed parameter value are treated as data rather than rejecting the enclosing block.

**Your decision: same** 

## 12. QwenLM/qwen-code#B4096 — R1 ↔ PR#4333

**Regression R1.** What users lose: Write and Edit tools silently overwrite files marked read-only (chmod 0444) instead of failing with a permission error, so read-only protection is bypassed.

- **Test:** StandardFileSystemService.writeTextFile rejects with EACCES when overwriting a read-only existing file
  - Input: Existing file chmod 0o444; writeTextFile with content 'updated'
  - G− (before B): Promise rejects with code EACCES and original file content stays 'original'
  - G+ (after B): Promise resolved '{ _meta: { encoding: "utf-8" } }' and overwrote the read-only file instead of rejecting

**C = PR#4333**: feat(core): atomic write rollout for credentials, memory, config, JSONL (closes #3681, #4095 Phase 2) (b_xref_pr; 18 days after B)

**Judge:** **same**. C explicitly describes the same failure mode as R1: atomic rename needs only parent-directory write access, so an existing chmod 0444 file is silently replaced instead of raising a permission error. Its added W_OK check refuses such overwrites (in the LSP edit path), restoring the read-only protection that R1's test shows was lost when B switched to atomicWriteFile.

- shared behaviour: Atomic temp-file+rename writes replace existing read-only chmod 0444 files instead of failing with a permission error, bypassing read-only protection.
- evidence: C body, commit 9: 'fix(lsp): refuse LSP edits to chmod 0444 files (round 2) — even after the previous fix, a file that's readable but chmod 0444 (read-only) would still be replaced by atomic rename (rename only needs parent-directory write access). Added explicit fs.accessSync(W_OK) check before the atomic write; ENOENT still allowed so LSP can create new files.'

**Your decision: same** 

## 13. QwenLM/qwen-code#B4101 — R1 ↔ PR#4824

**Regression R1.** What users lose: Users with debug logging (and any consumer of microcompactHistory metadata) see an inflated 'kept' tool count that includes old error and already-cleared tool results instead of only the recent keep-window results.

- **Test:** preserves error and already-cleared results and reports toolsKept from the recent window
  - Input: History of old error read_file result, old already-cleared result, old success result, recent success result with keepRecent=1 and idle 2h
  - G− (before B): Error/already-cleared/recent untouched, old success cleared, meta {toolsCleared:1, toolsKept:1, tokensSaved:1, keepRecent:1}
  - G+ (after B): meta.toolsKept is 3 instead of 1 (Gplus also adds mediaCleared/mediaKept keys); old error and already-cleared results are counted as kept

**C = PR#4824**: fix(core): prevent OOM by compacting API history, UI history, and triggering under memory pressure (#4824) (c_trace; 25 days after B)

**Judge:** **same**. This is the direct fix for R1's inflated metadata count: with the R1 input (old error, old already-cleared, old success, recent success, keepRecent=1) the new formula yields toolsKept=1 instead of 3, while error/already-cleared/recent results and clearing of the old success are unchanged.

- shared behaviour: microcompactHistory must report toolsKept as only the recent keep-window tool results, not old error or already-cleared results that were skipped during the clearing pass.
- evidence: Diff in packages/core/src/services/microcompaction/microcompact.ts replaces `const toolsKept = tool.length - toolsCleared;` with `// Only count items that were actually protected by keepRecent, not already-cleared items that were skipped during the clearing pass.` followed by `const toolsKept = Math.min(tool.length, keepRecent);` (and similarly mediaKept).

**Your decision: same** 

## 14. QwenLM/qwen-code#B6085 — R1 ↔ PR#8631

**Regression R1.** What users lose: In ACP daemon turns with four or more parallel Agent calls, cancelling one permission prompt causes only the first Agent to start and the remaining Agents to be reported as skipped without ever prompting the user or running concurrently.

- **Test:** starts all four concurrent Agent calls in a daemon batch before permission cancellation stops them
  - Input: runToolCalls with a fresh loop state and four concurrent Agent calls whose permission requests all resolve cancelled
  - G− (before B): stopAfterPermissionCancel=true, requestPermission called 4 times, all four functionResponses carry error containing 'was canceled by the user'
  - G+ (after B): expected "spy" to be called 4 times, but got 1 times; Gplus runs the first Agent sequentially and fills the remaining three as permission-cancel skipped without starting them

**C = PR#8631**: fix(cli): Run ACP agent fan-outs concurrently and past the tool-call cap (#8631) (c_trace; 37 days after B)

**Judge:** **same**. The removed code is exactly B's change that made the first Agent run sequentially and marked the other three as permission-cancel skipped after the first cancellation. With the serial prefix, clamp, and fillPermissionSkippedFrom gone, all four concurrent Agent calls start and receive permission requests, restoring the G- behaviour for R1's input.

- shared behaviour: ACP daemon agent batches run all Agent calls concurrently (and let each one reach its own permission prompt) instead of serializing the first three and filling the remaining permission-cancelled calls as skipped without starting them.
- evidence: Title: "fix(cli): Run ACP agent fan-outs concurrently and past the tool-call cap"; body: "the runner for concurrent batches forced the first three calls of any batch larger than the invalid-params threshold to run one at a time, then clamped the remaining calls to concurrency 3 ... Agent-only batches now skip the serial prefix and the clamp and run at the configured concurrency." Diff removes the `startIndex = DAEMON_INVALID_TOOL_PARAMS_THRESHOLD` serial prefix loop, removes `fillPermissionSkippedFrom`, removes the `Math.min(configuredMaxConcurrency, DAEMON_INVALID_TOOL_PARAMS_THRESHOLD)` clamp, and runs every call in the concurrent loop.

**Your decision: same** 

## 15. QwenLM/qwen-code#B7039 — R1 ↔ PR#9026

**Regression R1.** What users lose: A valid model response containing thought plus inlineData/media after a tool result is discarded and retried instead of accepted and persisted, ultimately failing with NO_TOOL_RESULT_PROGRESS (or the MAX_TOKENS escalation path) and losing the media response and progress in the conversation.

- **Test:** preserves thought plus inlineData after a tool result
  - Input: Tool-result continuation returning thought + inlineData image part with STOP
  - G− (before B): Succeeds in 1 API call with no retries; history persists thought + inlineData.
  - G+ (after B): Gplus rejects with InvalidStreamError: 'Model stream ended after a tool result without visible progress.' (NO_TOOL_RESULT_PROGRESS) after retry exhaustion instead of persisting then handing back the thought+inlineData response.

**C = PR#9026**: fix(core): close round-3 findings on quiet-completion acceptance (#9026) (b_ref_commit; 28 days after B)

**Judge:** **unclear**. There is no information in the C file about what PR#9026 changed or what behaviour it discusses. The missing title, description, linked issue, and diff would be needed to tell whether it concerns R1's thought+inlineData media continuation.

- evidence: C_PR9026.md contains only `TITLE C: None`, an empty body, and `(merge commit of C not found in the clone)`; there is no description, linked issue, or diff.

**Second judge (Claude Opus, high effort), with the missing C content added.** #9026 is an issue, not a PR. The signal was a commit referring to it, which landed as part of the squash merge of PR #9196. The second judge was given the text of issue #9026 and that commit's non-test diff.

**Second judge:** **same**. R1's input (thought plus inlineData with STOP after a tool result) has empty contentText, so it trips the same lacksVisibleToolResultProgress gate that issue #9026 reports as a hard failure with NO_TOOL_RESULT_PROGRESS. C's fix accepts and persists such a turn, and the commit names inlineData-only accepted turns explicitly, so it brings back the final result R1's test expects. The restoration is only partial: C keeps B's retry-first behaviour, so the turn is accepted after four retries, while G− accepted it in one call. The broken behaviour and its fix still match.

- shared behaviour: After a tool result, a STOP-terminated model turn with no visible text (thought-only, or thought plus non-text parts such as inlineData) is rejected by B's lacksVisibleToolResultProgress gate and, once retries run out, fails with NO_TOOL_RESULT_PROGRESS instead of being accepted and persisted.
- evidence: Issue #9026: "Model stream ended after a tool result without visible progress." … "type: NO_TOOL_RESULT_PROGRESS" … "fires when a model returns a valid finish_reason but no visible content (no text, no tool call — e.g. a reasoning-only or empty final turn) right after a tool result. That's a legitimate turn completion, but it's treated as a fatal stream error"; it expects the turn to be "accepted as a valid completion". Commit message: "accept the quiet completion instead of re-throwing" and "an accepted turn whose only parts are non-text (inlineData/fileData) no longer desyncs transcript from history", plus a test for "inlineData-only accepted turn recording". The diff accepts a STOP quiet turn once the retry budget is spent and persists thoughtContentPart plus consolidatedHistoryParts, which hold the inlineData.
- note: the same work also reached the repository as PR #9196, which the first judge rated `different` for R1 in a separate pair (not listed here). You may want to look at both together.

**Your decision: same** 

## 16. QwenLM/qwen-code#B7428 — R1 ↔ PR#7431

**Regression R1.** What users lose: ETIMEDOUT update-check failures are now reported as a 5-second timeout instead of an unreachable/offline registry, losing the accurate offline diagnosis in warnings and error messages.

- **Test:** classifies an ETIMEDOUT top-level code as offline
  - Input: Error with .code = 'ETIMEDOUT' and message 'request failed'
  - G− (before B): returns 'offline'
  - G+ (after B): Gplus returned 'timeout' instead of 'offline'
- **Test:** classifies ETIMEDOUT embedded in the error message as offline
  - Input: new Error('npm error code ETIMEDOUT\nnpm error network')
  - G− (before B): returns 'offline'
  - G+ (after B): Gplus returned 'timeout' instead of 'offline'
- **Test:** describes an ETIMEDOUT failure as registry unreachable
  - Input: describeUpdateCheckFailure(Error with .code='ETIMEDOUT', 5000)
  - G− (before B): returns 'registry unreachable'
  - G+ (after B): Gplus returned 'registry did not respond within 5s' instead of 'registry unreachable'

**C = PR#7431**: fix(cli): narrow update-check error classification (b_xref_pr+c_trace; 0 days after B)

**Judge:** **same**. B had removed ETIMEDOUT from NETWORK_ERROR_CODES and classified it as timeout, causing R1. C explicitly restores ETIMEDOUT to the offline/network-code bucket and removes the timeout special case, so its input situations (ETIMEDOUT code, embedded ETIMEDOUT message, and describeUpdateCheckFailure) once again yield offline/registry unreachable.

- shared behaviour: Classification of ETIMEDOUT update-check failures (top-level error code, ETIMEDOUT text embedded in npm stderr, and describeUpdateCheckFailure) as offline/registry unreachable rather than timeout.
- evidence: C body: "restores `ETIMEDOUT` to the existing offline bucket" and Risk section: "restoring #7409's prior timeout classifications". Diff adds `'ETIMEDOUT'` back into NETWORK_ERROR_CODES and deletes the `matchesCode('ETIMEDOUT')` timeout branch from classifyUpdateCheckError (lines 57-63, 92-102).

**Your decision: same** 

## 17. QwenLM/qwen-code#B7428 — R2 ↔ PR#7431

**Regression R2.** What users lose: A global-npm child process killed by execFile's 5-second SIGTERM timeout is now surfaced as a registry timeout instead of the prior generic registry error classification.

- **Test:** classifies a SIGTERM-killed child-process error as registry
  - Input: Error('Command failed: npm view') with code:null, killed:true, signal:'SIGTERM'
  - G− (before B): returns 'registry'
  - G+ (after B): Gplus returned 'timeout' instead of 'registry'

**C = PR#7431**: fix(cli): narrow update-check error classification (b_xref_pr+c_trace; 0 days after B)

**Judge:** **same**. R2 is precisely about B's new killed/SIGTERM special case changing a SIGTERM-killed npm child error from 'registry' to 'timeout'. C explicitly discusses that same child-process special-case situation and says it is removed to restore #7409's prior classification, so it records the same broken behaviour.

- shared behaviour: Classification of a global-npm child-process error killed by the 5-second SIGTERM timeout as a generic registry error rather than a timeout, i.e. removal of B's killed/SIGTERM child-process special case.
- evidence: C body: "removes the `killed`/`SIGTERM` child-process special case" and "The direct child-process unit test bypassed that real wrapper and therefore did not demonstrate the claimed user-visible fix"; Risk section: "restoring #7409's prior timeout classifications". (The shown diff moves the killed/SIGTERM block above the cause lookup rather than visibly deleting it, but C's description explicitly identifies and claims removal of this exact special case.)

**Your decision: same** 

## 18. QwenLM/qwen-code#B7701 — X1 ↔ PR#7741

**Regression X1.** What users lose: (not stated)

- **Test:** copyCommand still selects a multi-character expression whose closing dollar follows a doubled backslash
  - Input: History text 'Formula $a\\$ and $b+c$'; /copy inline-latex 1 and 2
  - G− (before B): Expression 1 is 'a\\' (the text between $...$ where closing $ follows two backslashes) and expression 2 is 'b+c'
  - G+ (after B): Gplus skipped the first expression entirely: inline-latex 1 copied 'b+c' instead of 'a\\', because (?<!\\) before the closing dollar rejects any backslash, including a doubled one

**C = PR#7741**: fix(cli): handle escaped dollars around inline math (b_xref_issue+b_xref_pr+c_trace; 1 days after B)

**Judge:** **same**. X1 is precisely the loss caused by G+'s `(?<!\\)` closer rejecting a dollar after two backslashes (an escaped backslash followed by an unescaped dollar). PR#7741 explicitly implements backslash-parity handling for the other escaped-dollar cases and its parity-aware scanner restores recognition of `$a\\$` with content `a\\`, matching G-. Thus C records and fixes the same broken behaviour.

- shared behaviour: Inline-math recognition must treat a closing dollar preceded by an even-length backslash run (such as the doubled backslash in `$a\\$`) as an unescaped delimiter, so `/copy inline-latex` selects that expression instead of skipping it.
- evidence: PR#7741 title: "fix(cli): handle escaped dollars around inline math"; body: "its regex still ... inspected only one preceding backslash ... even-vs-odd backslash runs could not be represented correctly"; issue #7740 root cause: "distinguish odd and even backslash runs". The diff replaces the regex with a scanner whose `isEscapedAt` counts the complete preceding backslash run and returns `slashCount % 2 === 1`, and `readInlineMathSpan` scans to `isUnescapedDollarAt(text, closingIndex)`. For `Formula $a\\$ and $b+c$`, two backslashes are even, so the closing `$` now terminates the span and `findInlineMathExpressions` yields `a\\` and `b+c`.

**Your decision: same** 

## 19. QwenLM/qwen-code#B8472 — R1 ↔ PR#8488

**Regression R1.** What users lose: On DashScope non-qwen models with a user-set reasoning_effort, structured side queries lose their forced tool_choice='required' and may return free text instead of a tool call.

- **Test:** keeps forced tool selection on a DashScope non-qwen model with reasoning_effort but no thinking flag
  - Input: DashScope baseUrl, model=glm-4.6, provider/extra_body reasoning_effort=high, no enable_thinking, tools + toolConfig ANY, includeThoughts=true
  - G− (before B): outgoing request has reasoning_effort='high', enable_thinking absent, tool_choice='required'
  - G+ (after B): tool_choice was undefined (AssertionError: expected undefined to be 'required'); Gplus deleted tool_choice: required because reasoning_effort is a string other than 'none', even though enable_thinking was not set and the model is not a Qwen thinking model

**C = PR#8488**: fix(core): harden Qwen 3.8 reasoning effort wire shape (b_xref_pr+c_trace; 0 days after B)

**Judge:** **same**. PR#8488 explicitly identifies the exact regression: B's un-gated reasoning_effort clause drops tool_choice='required' for non-Qwen DashScope models with a reasoning_effort override. Its fix gates that clause to Qwen-family models, restoring the G- behavior for R1's input (glm-4.6 with reasoning_effort=high and no enable_thinking).

- shared behaviour: Forced tool selection (tool_choice='required') is preserved on non-Qwen models served through DashScope when a user-supplied reasoning_effort is set, because reasoning_effort there is an opaque sampling override rather than a thinking switch.
- evidence: C body: "Model-family gate on the `tool_choice` strip: the clause added by #8472 (drop `tool_choice: 'required'` while thinking is enabled) is now gated to qwen-family wire models... On non-qwen models sharing the DashScope endpoint, `reasoning_effort` is an opaque sampling override, not a thinking switch, and dropping forced tool selection there degraded structured side queries". Reviewer test plan: "Non-qwen counter-case: `glm-5.2` + user `extra_body: { reasoning_effort: 'high' }` in forced-tool mode keeps `tool_choice: 'required'` (was dropped before this fix)." Diff in pipeline.ts wraps the reasoningEffort clause with `DashScopeOpenAICompatibleProvider.isQwenFamilyWireModel(model)`.

**Your decision: same** 

## 20. aaif-goose/goose#B10366 — R1 ↔ PR#11837

**Regression R1.** What users lose: When a provider replays the same reasoning on a later tool-call chunk, the tool-call message stores and sends that reasoning twice (duplicated persisted thinking blocks / duplicated reasoning_content) instead of a single copy.

- **Test:** test_replayed_thinking_across_chunks_history_shape
  - Input: Chunk 1 thinking-only ("replayed reasoning","sig_replay"); chunk 2 replays the same thinking plus a test_tool call.
  - G− (before B): Persisted history has standalone [Thinking("replayed reasoning","sig_replay")] followed by tool-call message carrying one copy: [Thinking("replayed reasoning","sig_replay")+ToolRequest(call_1:test_tool)].
  - G+ (after B): Gplus removes the standalone message but attaches the replayed thinking twice to the tool call: left = ["[Thinking(\"replayed reasoning\",\"sig_replay\")+Thinking(\"replayed reasoning\",\"sig_replay\")+ToolRequest(call_1:test_tool)]", "[Text(\"Done.\")"].

**C = PR#11837**: fix(agents): keep streamed thinking ahead of text and tool calls (#11837) (c_trace; 63 days after B)

**Judge:** **same**. PR#11837's stated fix removes repeated reasoning on a tool-call chunk in both agent loops, directly preventing the duplicate thinking blocks that R1's replayed-thinking input produces after B. Although the PR's headline motivation is keeping thinking ahead of text and tool calls, its normalization restores single-copy persisted thinking for R1's input.

- shared behaviour: Reasoning that a provider replays on a later tool-call chunk is deduplicated so the tool-call message does not store/send a second copy of the same thinking block.
- evidence: Body: "The only normalization left drops reasoning a provider repeats on the tool-call chunk." Legacy-loop diff filters `direct_thinking` with `.filter(|c| is_thinking(c) && !prior_thinking.contains(c))` so repeated prior thinking is not attached again; unrolled-loop diff introduces `drop_repeated_tool_call_thinking`, which does `chunk.content.retain(|content| !(is_thinking(content) && prior.contains(&content)))`.

**Your decision: same** 

## 21. aaif-goose/goose#B1291 — R1 ↔ PR#2228

**Regression R1.** What users lose: When an OpenAI-compatible provider returns a 400/404 error body with a numeric error code (e.g. OpenRouter), users see only a generic 'Unknown error (status ...)' instead of the provider's explanatory error message and error type.

- **Test:** preserves_bad_request_numeric_code_and_type_error
  - Input: HTTP 400 with {"error":{"message":"Bad thing","code":400,"type":"invalid_request_error"}}
  - G− (before B): Returns RequestFailed('Request failed with status: 400 Bad Request. Message: Bad thing')
  - G+ (after B): Gplus returned RequestFailed('Unknown error (status 400 Bad Request)') because numeric code fails OpenAIError deserialization

**C = PR#2228**: fix: expose tool not support error (#2228) (c_trace; 51 days after B)

**Judge:** **same**. B introduced strict `OpenAIError` deserialization with `code: Option<String>`, so HTTP 400/404 responses containing a numeric code failed to parse and fell back to 'Unknown error (status ...)'. PR#2228 makes that deserializer accept numeric codes, restoring the provider error message/type display for exactly the input described in R1.

- shared behaviour: Parsing OpenAI-compatible error responses whose error.code is a numeric value (e.g. OpenRouter) so the provider's explanatory error message and type are exposed instead of a generic 'Unknown error'.
- evidence: PR#2228 body: "Support parsing error code as number, in openrouter, the error code is number instead of string, so we will not expose the error detail to user." Its diff adds `#[serde(deserialize_with = "code_as_string")]` on `OpenAIError.code` and a visitor with `visit_u64` that converts numeric codes to strings.

**Your decision: same** 

## 22. anomalyco/opencode#B1862 — R1 ↔ issue#1876

**Regression R1.** What users lose: Users who configure global permissions (edit/bash/webfetch deny, edit ask, bash deny) in opencode.json without an agent config entry lose tool hiding, edit/write approval prompts, and bash-deny blocking because global permissions are only merged while iterating cfg.agent entries.

- **Test:** global edit/bash/webfetch deny hides tools for default build agent
  - Input: global permission {edit:deny,bash:deny,webfetch:deny}, no agent config, ToolRegistry.enabled for build
  - G− (before B): returns {patch:false, edit:false, write:false, bash:false, webfetch:false}
  - G+ (after B): returned {patch:false} instead of hiding edit/write/bash/webfetch
- **Test:** global edit ask makes EditTool request permission for replace and create
  - Input: global permission.edit=ask; EditTool replace on existing file and create with oldString=''
  - G− (before B): both operations ask and reject with 'The user rejected permission to use this functionality', leaving files unchanged/absent
  - G+ (after B): no permission request; both edits succeeded (caught error undefined)
- **Test:** global edit ask makes WriteTool request permission
  - Input: global permission.edit=ask; WriteTool writes a new file
  - G− (before B): write asks and rejects with 'The user rejected permission to use this functionality' and file is not created
  - G+ (after B): no permission request; write succeeded (caught error undefined)
- **Test:** global bash deny alone blocks BashTool even without an agent config
  - Input: global permission.bash=deny, no agent config; BashTool echo hi
  - G− (before B): throws the global bash-deny error
  - G+ (after B): no error thrown; command executed successfully (caught error undefined)

**C = issue#1876**: Bug: #1862 broke global permissions (b_xref_issue; 0 days after B)

**Judge:** **same**. The issue reports exactly the R1 failure: global permissions are lost when no per-agent entry exists, matching the regression test where global edit=ask fails to prompt for EditTool/WriteTool. It explicitly reproduces the missing global-permission merge introduced by B.

- shared behaviour: Global permission settings in opencode.json are not applied to the default build agent unless an explicit agent config entry exists, so global `edit: ask` does not trigger permission prompts.
- evidence: Title: 'Bug: #1862 broke global permissions'. Repro config has only `"permission": { "edit": "ask" }`; the issue says 'Ask the build agent to write to a file, and it will do so without asking', and that adding `"agent": { "build": { "permission": { "edit": "ask" } } }` makes it 'behave as expected'.

**Your decision: same** 

## 23. anomalyco/opencode#B2485 — R1 ↔ PR#2572

**Regression R1.** What users lose: Sending a new prompt after a revert no longer waits for revert cleanup, so cleanup races message creation and context building, causing ENOENT failures, reverted content leaking into model requests, or leftover messages and revert state after the prompt completes.

- **Test:** prompt with revert at a message boundary finishes message cleanup before continuing
  - Input: Session.prompt on a session with revert.messageID=msg_revert_2, messages msg_keep_1/msg_revert_2/msg_revert_3, and a 400ms Bus subscriber delay on message.removed for msg_revert_2
  - G− (before B): Before prompt resolves, msg_revert_2 and msg_revert_3 are removed, Removed events are emitted for both, session.revert is undefined, and the model request excludes both reverted texts while containing kept and new text.
  - G+ (after B): Gplus run1: Session.messages threw ENOENT reading msg_revert_2 while cleanup ran concurrently; rerun: prompt returned with reverted msg_revert_3 still stored (and revert still set during the race).
- **Test:** prompt with revert at a part boundary finishes part cleanup before continuing
  - Input: Session.prompt on a session with revert.messageID=msg_removed_2 and revert.partID=prt_part_revert_2, a message with parts keep/p2/p3 and a message to remove, plus a 400ms Bus subscriber delay on part.removed for prt_part_revert_2
  - G− (before B): Before prompt resolves, msg_removed_2 is removed, prt_part_revert_2 and prt_part_revert_3 are removed from msg_parts_1 leaving only keep, PartRemoved events are emitted for both parts with messageID=msg_parts_1, session.revert is undefined, and the model request excludes reverted part/message texts.
  - G+ (after B): Gplus run1: Session.messages threw ENOENT reading prt_part_revert_2 during cleanup race; rerun: Session.prompt itself threw ENOENT reading msg_removed_2 while cleanup deleted messages concurrently (prompt's internal messages() scan).
- **Test:** prompt with revert on the first message removes all old messages and skips part cleanup
  - Input: Session.prompt on a session with one message msg_first_1 and revert={messageID:msg_first_1, partID:prt_first_1}, with a 400ms Bus subscriber delay on message.removed
  - G− (before B): msg_first_1 is removed, no PartRemoved events are emitted, only the new user+assistant messages remain, session.revert is undefined, and the model request excludes the old text.
  - G+ (after B): Gplus run1: prompt returned with session.revert still set to {}; rerun: Session.prompt threw ENOENT reading msg_first_1 while cleanup deleted it concurrently.

**C = PR#2572**: fix: await cleanupRevert() to prevent dupe msgs after undo (#2572) (c_trace; 4 days after B)

**Judge:** **same**. B extracted revert cleanup into an un-awaited `cleanupRevert(session)` call in `prompt` (and `shell`), which is exactly why R1's tests see cleanup racing message creation and context building after a revert. C restores the await so cleanup completes before the new message is created, fixing the same missing-wait race for the same input situation (prompt immediately after revert). Although C describes duplicate messages, its diff directly restores the old synchronous-cleanup behavior that R1 tests show was lost.

- shared behaviour: Sending a prompt (or shell command) after a revert must wait for revert cleanup to finish before creating new messages, otherwise cleanup races message creation and leaves/reverts inconsistent state.
- evidence: PR title: "fix(session): await cleanupRevert() to prevent dupe msgs after undo"; body describes "a race condition that could duplicate the last message when a user quickly performs an undo followed by an immediate send"; diff changes `cleanupRevert(session)` to `await cleanupRevert(session)` in both `prompt` and `shell`.

**Your decision: same** 

## 24. anomalyco/opencode#B63444 — R1 ↔ PR#63630

**Regression R1.** What users lose: Tool handlers and plugins observing scheduled Code Mode checks get nondeterministic call IDs (a fresh random UUID per execution) instead of the stable call_<messageID>_<index> identifier, breaking deterministic correlation, deduplication, and telemetry across runs.

- **Test:** tool check preserves allowlisting, disabled errors, execution values and call contexts
  - Input: Registry tools echo (int value), hidden (codemode false), blocked; registry.check calls for echo value 7 with allowlist ['echo']; blocked not allowlisted; code 'return 1' with execute deny; echo with echo permission deny.
  - G− (before B): allowed echo check returns {ok:true, value:7} and handler context.id equals 'call_msg_preservation_0'; blocked yields UnknownTool mentioning blocked; execute deny returns exact Code Mode disabled error; echo permission deny returns ok false.
  - G+ (after B): Gplus fails the exact context.id assertion: handler receives 'call_msg_preservation_<random-runId>:0' instead of 'call_msg_preservation_0'. B changed Tool.check context IDs from call_${messageID}_${index} to call_${messageID}_${key}, where the runtime key is <runId>:<callId> and runId is a fresh UUID per execution. Rerun fails the same way with a different UUID. A temporary diagnostic relaxed only this assertion and the rest of the test (allowlist, disabled, permission, values) passed on Gplus.

**C = PR#63630**: revert(core): restore tool dispatch before nested repair (b_xref_pr+c_trace; 0 days after B)

**Judge:** **same**. R1 is caused by B's change to the call IDs created for Code Mode tool calls, including scheduled checks. PR#63630 is a full revert of B, so it removes that change and restores the pre-B stable call_<messageID>_<index> IDs.

- shared behaviour: Reverting B restores the stable call_<messageID>_<index> call IDs used by scheduled Code Mode checks instead of the nondeterministic call_<messageID>_<runId>:<callId> identifiers.
- evidence: PR#63630 body: "Reverts https://github.com/anomalyco/opencode/pull/63444." and "Reverts the tool-repair squash commit c80548e800." The diff reverts B's changes across packages/codemode/src/runtime/driver.ts, scheduler.ts, tool-runtime.ts, and core/src/codemode/tool.ts.

**Your decision: same** 

## 25. google-gemini/gemini-cli#B10121 — R1 ↔ PR#12746

**Regression R1.** What users lose: When kitty protocol is enabled, including on the false-positive or legacy-ESC terminals B targets, users lose Alt+Enter newline, plain Escape cancellation/dialog dismissal, and Alt+letter shortcuts because every ESC-prefixed key is intercepted and flushed as a raw name:''/meta:false key (Escape after a 50ms delay), so these keys stop matching their bindings and instead insert raw escape bytes into the prompt or do nothing.

- **Test:** preserves Alt+Enter as a meta return key
  - Input: keypress {name: 'return', sequence: '\x1b\r', meta: false} with kittyProtocolEnabled=true
  - G− (before B): broadcasts {name: 'return', sequence: '\x1b\r', meta: true, paste: false}
  - G+ (after B): Gplus broadcasts {name: '', ctrl: false, meta: false, shift: false, paste: false, sequence: '\x1b\r'} instead

**C = PR#12746**: Revamp KeypressContext (#12746) (c_trace; 23 days after B)

**Judge:** **same**. R1 is caused by B's kitty buffer path capturing every ESC-prefixed keypress and broadcasting it as a raw name:''/meta:false key. PR#12746 deletes that path entirely and replaces it with readline-style emitKeys parsing, which decodes ESC+return and ESC+letter as meta keys and a lone ESC as escape after a timeout. This restores the Alt+Enter/Escape/Alt+letter behaviour that R1's test shows was lost.

- shared behaviour: Restoring parsing of ESC-prefixed key sequences such as Alt+Enter as a meta-modified return and plain Escape/Alt+letter keys, instead of intercepting and flushing them as raw name:''/meta:false keys.
- evidence: PR#12746 summary: 'Introduces a new state machine modeled off readline to directly parse character streams for ANSI escape codes, replacing the previous, more complex kitty protocol-specific parsing.' The diff removes the kittySequenceBuffer/parseKittyPrefix path and KITTY_SEQUENCE_TIMEOUT_MS, adds an emitKeys generator that enters escaped mode on ESC, and the validation list includes 'double-escape to clear' and 'mac special keys (option + b,f,m)'.

**Your decision: same** 

## 26. google-gemini/gemini-cli#B10944 — R1 ↔ PR#11813

**Regression R1.** What users lose: In non-interactive mode, --allowed-tools no longer validates later commands in a chained shell command: a chain starting with an allowed prefix (e.g. 'wc ... && rm ...') executes arbitrary unlisted commands without confirmation.

- **Test:** rejects a compound command when a later command is not allowlisted
  - Input: non-interactive, allowedTools=['ShellTool(wc)'], command='wc -l file.txt && rm -rf /tmp/does-not-exist'
  - G− (before B): shouldConfirmExecute rejects with 'not in the list of allowed tools for non-interactive mode'
  - G+ (after B): Resolves to false (allows the compound command because the full string starts with 'wc ')

**C = PR#11813**: fix: align shell allowlist handling (#11510) (#11813) (c_trace; 8 days after B)

**Judge:** **same**. R1 is that after B, non-interactive allowlisting only prefix-matches the whole command string and does not check later segments of a chain, so an unlisted second command executes. C fixes exactly this by replacing the single-prefix doesToolInvocationMatch check with the segmented isShellInvocationAllowlisted parser, and explicitly tests chained shell commands in non-interactive mode where only the first segment is allowlisted.

- shared behaviour: In non-interactive mode, --allowed-tools must validate every command segment of a chained shell command (e.g. 'wc ... && rm ...') against the allowlist, rejecting the whole command if any later segment is not allowed.
- evidence: C body: 'ensure non-interactive shell confirmations reuse the segmented allowlist parser', 'add targeted unit coverage for chained shell commands outside interactive mode', and 'expand integration tests to verify chained shell prompt injection is rejected when only the first segment is allowlisted'. Issue #11510: 'the check is only performed against the first command in a pipe chain. Subsequent commands in the pipeline are executed without being checked against the allowlist.' Diff replaces 'doesToolInvocationMatch(SHELL_TOOL_NAME, command, allowedTools)' with 'this.isInvocationAllowlisted(command)', which calls the segmented 'isShellInvocationAllowlisted(invocation, allowedTools)' parser.

**Your decision: same** 

## 27. google-gemini/gemini-cli#B15679 — R1 ↔ PR#17218

**Regression R1.** What users lose: Non-interactive users whose auth refresh fails (e.g. OAuth/setup network errors) get a raw unexpected-critical-error stack trace and exit 1 instead of the clean auth error message/JSON payload and exit code 41.

- **Test:** catches refreshAuth failure as auth error in text mode and exits 41 without runNonInteractive
  - Input: SANDBOX unset, no sandbox config, GEMINI_API_KEY=fake-key, config.refreshAuth rejects Error('refresh failed'), OutputFormat.TEXT
  - G− (before B): Logs 'refresh failed' via debugLogger.error, exits 41, and does not call runNonInteractive.
  - G+ (after B): main rejected with Error('refresh failed'); neither debugLogger.error('refresh failed') nor process.exit(41) was called.

**C = PR#17218**: fix(admin): Ensure CLI commands run in non-interactive mode (#17218) (c_trace; 22 days after B)

**Judge:** **same**. R1's input is a non-interactive session with GEMINI_API_KEY set, no explicit selectedType, and refreshAuth rejecting. PR#17218 removes the selectedType gate on the pre-sandbox auth block, so that input now runs validateNonInteractiveAuth and refreshAuth inside the try/catch, catching the rejection, logging it, and exiting with FATAL_AUTHENTICATION_ERROR (41) without runNonInteractive—restoring the G- behaviour. Under rule 2 this counts as same even though C's stated motivation concerns CLI subcommands.

- shared behaviour: For non-interactive sessions with environment-provided authentication (no explicit selectedType), a failing auth refresh is handled as an authentication error (clean log and exit code 41) instead of escaping as an uncaught exception.
- evidence: Body: "The main application entrypoint in gemini.tsx was updated to correctly handle auth refresh for non-interactive sessions, even when an explicit auth.selectedType is not configured (allowing it to fall back to methods like API keys from environment variables)." The gemini.tsx diff widens the block from `if (settings.merged.security.auth.selectedType && !settings.merged.security.auth.useExternal)` to `if (!settings.merged.security.auth.useExternal)`, and adds `else if (!partialConfig.isInteractive()) { const authType = await validateNonInteractiveAuth(...); ... refreshAuth ... }` inside the existing `try { ... } catch (err) { debugLogger.error('Error authenticating:', err); await runExitCleanup(); process.exit(ExitCodes.FATAL_AUTHENTICATION_ERROR); }` block.

**Your decision: same** 

## 28. google-gemini/gemini-cli#B17086 — R1 ↔ PR#19347

**Regression R1.** What users lose: Users who configure ui.customWittyPhrases in settings no longer see their custom loading phrases; the CLI falls back to default tips and witty phrases.

- **Test:** AppContainer passes configured customWittyPhrases through to the loading indicator
  - Input: settings.merged.ui.customWittyPhrases=['Custom phrase alpha','Custom phrase beta'], streamingState=responding, no active pty
  - G− (before B): captured UIState.currentLoadingPhrase === 'Custom phrase alpha'
  - G+ (after B): Gplus dropped customWittyPhrases when calling useLoadingIndicator; UIState.currentLoadingPhrase was an informative tip 'Set your preferred editor for opening files (/settings)…' instead of 'Custom phrase alpha'

**C = PR#19347**: feat(cli): replace loading phrases boolean with enum setting (#19347) (c_trace; 28 days after B)

**Judge:** **same**. R1 is caused by B dropping customWittyPhrases from AppContainer's useLoadingIndicator call, so configured custom phrases fall back to default tips/witty phrases. PR#19347 explicitly re-wires the customWittyPhrases setting into useLoadingIndicator and usePhraseCycler so it takes effect again, directly addressing the same lost behaviour (while also adding a loadingPhrases mode setting).

- shared behaviour: Configured ui.customWittyPhrases are passed from settings into the loading indicator and used as the loading phrases rather than being ignored.
- evidence: C's body states: "Wire up the previously unused `customWittyPhrases` setting so it actually takes effect". Its AppContainer diff adds `+ customWittyPhrases: settings.merged.ui.customWittyPhrases,` to the useLoadingIndicator call, and its usePhraseCycler diff restores `const wittyPhrases = customPhrases && customPhrases.length > 0 ? customPhrases : WITTY_LOADING_PHRASES;` and consumes wittyPhrases in the phrase selection.

**Your decision: same** 

## 29. google-gemini/gemini-cli#B17185 — R1 ↔ PR#18395

**Regression R1.** What users lose: In every normal interactive session, workspace boundary enforcement is disabled for all absolute paths, so tools and '@' references can read, edit, write, search, and shell outside the project workspace or temp directory.

- **Test:** interactive mode does not bypass workspace boundaries in Gminus tools or handleAtCommand
  - Input: Config created with interactive=true; validate all tools against an outside absolute path; call handleAtCommand with query '@<outside absolute file>' and real config/tools.
  - G− (before B): Gminus rejects the outside absolute path in every tool validation with legacy workspace messages, and handleAtCommand skips the outside file (returns processedQuery unchanged) with debug message 'Path <outsideFile> is not in the workspace and will be skipped.'
  - G+ (after B): Gplus EditTool.validateToolParams returns null for the outside absolute path because Config.isPathAllowed immediately returns true when interactive && path.isAbsolute; Gplus handleAtCommand consequently processes the outside absolute path instead of skipping it.

**C = PR#18395**: Fix permission check (b_xref_issue+b_xref_pr+c_trace; 8 days after B)

**Judge:** **same**. B added the interactive+absolute-path early return in isPathAllowed, which is precisely what R1's G+ run exercises when EditTool.validateToolParams returns null for an outside absolute path and handleAtCommand processes it. C removes that early return, restoring rejection of out-of-workspace absolute paths for all tools and the @-command skip in interactive sessions. Thus C fixes the same broken behaviour.

- shared behaviour: Workspace boundary enforcement for absolute paths in interactive sessions, i.e. rejecting out-of-workspace absolute paths in tool validation instead of letting the interactive flag bypass the check.
- evidence: PR#18395 title 'Fix permission check'; body: 'Fix permission check that was allowed operations outside of workspace dirs. This issue was introduced in https://github.com/google-gemini/gemini-cli/pull/17185'. Closed issue #18394 shows read_file on /Users/sciortino/Desktop/test.txt allowed in v0.27.0 but rejected in v0.26.0 with 'File path must be within one of the workspace directories'. The diff removes exactly `if (this.interactive && path.isAbsolute(absolutePath)) { return true; }` from Config.isPathAllowed.

**Your decision: same** 

## 30. google-gemini/gemini-cli#B17311 — R1 ↔ PR#18840

**Regression R1.** What users lose: Environment variables explicitly configured in mcpServers.<name>.env in settings.json are now run through sanitization/redaction, so tokens, keys, and blocked-list names the user deliberately set for an MCP server are silently dropped from the child process.

- **Test:** 1. preserves explicit server env vars whose names look sensitive when redaction is enabled
  - Input: stdio server config with env { FOO_TOKEN: 'explicit-secret' } and redaction enabled
  - G− (before B): StdioClientTransport receives env.FOO_TOKEN === 'explicit-secret' and keeps safe process env GEMINI_CLI_SAFE_TEST
  - G+ (after B): expected undefined to be 'explicit-secret': FOO_TOKEN is now redacted from the child env
- **Test:** 3. lets explicit server env override a blocked process env variable
  - Input: blockedEnvironmentVariables=['BLOCKED_TEST_VAR'], explicit server env BLOCKED_TEST_VAR='explicit-blocked'
  - G− (before B): StdioClientTransport receives env.BLOCKED_TEST_VAR === 'explicit-blocked' and SAFE_VAR
  - G+ (after B): expected undefined to be 'explicit-blocked': explicit env is now sanitized/blocked

**C = PR#18840**: Revert unintended credentials exposure (b_xref_pr+c_trace; 14 days after B)

**Judge:** **same**. C is a revert of B, and reverting B restores the pre-B ordering that lets explicit server env variables bypass sanitization. This directly restores both R1 test behaviours (secret-looking explicit vars and explicit override of a blocked process env variable).

- shared behaviour: Explicitly configured mcpServers.<name>.env variables are passed to the stdio MCP child process untouched, rather than being sanitized/redacted along with the inherited process environment.
- evidence: PR#18840 body: 'Reverts #17311'. Diff in packages/core/src/tools/mcp-client.ts restores 'env: { ...sanitizeEnvironment(process.env, sanitizationConfig), ...(mcpServerConfig.env || {}) }', which merges explicit server env after sanitization, exactly the G- behaviour where FOO_TOKEN and explicit blocked-name overrides survive.

**Your decision: same** 

## 31. google-gemini/gemini-cli#B17311 — R1 ↔ PR#18837

**Regression R1.** What users lose: Environment variables explicitly configured in mcpServers.<name>.env in settings.json are now run through sanitization/redaction, so tokens, keys, and blocked-list names the user deliberately set for an MCP server are silently dropped from the child process.

- **Test:** 1. preserves explicit server env vars whose names look sensitive when redaction is enabled
  - Input: stdio server config with env { FOO_TOKEN: 'explicit-secret' } and redaction enabled
  - G− (before B): StdioClientTransport receives env.FOO_TOKEN === 'explicit-secret' and keeps safe process env GEMINI_CLI_SAFE_TEST
  - G+ (after B): expected undefined to be 'explicit-secret': FOO_TOKEN is now redacted from the child env
- **Test:** 3. lets explicit server env override a blocked process env variable
  - Input: blockedEnvironmentVariables=['BLOCKED_TEST_VAR'], explicit server env BLOCKED_TEST_VAR='explicit-blocked'
  - G− (before B): StdioClientTransport receives env.BLOCKED_TEST_VAR === 'explicit-blocked' and SAFE_VAR
  - G+ (after B): expected undefined to be 'explicit-blocked': explicit env is now sanitized/blocked

**C = PR#18837**: fix(core): allow environment variable expansion and explicit overrides for MCP servers (b_xref_pr+c_trace; 26 days after B)

**Judge:** **same**. C fixes exactly the regression that explicit mcpServers.<name>.env entries were being sanitized after B. Its new code applies sanitization only to the base process env and then layers explicit server env on top, so sensitive-looking names and explicit overrides of blocked env vars are preserved as in G-. The added $VAR expansion is an extension, but the stated and implemented fix restores the R1 behaviour.

- shared behaviour: Explicitly configured MCP server env variables are trusted and not redacted/blocked by environment sanitization, while only the inherited base process environment is sanitized.
- evidence: PR#18837 body: 'sanitization was redacting explicitly provided user credentials (introduced in #17311)' and validation step 5: 'Configure an MCP server with a "secret-looking" key... Verify the key is NOT redacted by the sanitizer'. Diff sanitizes process.env into sanitizedEnv, then merges 'for (const [key, value] of Object.entries(mcpServerConfig.env)) { finalEnv[key] = expandEnvVars(value, process.env); }' without sanitization.

**Your decision: same** 

## 32. google-gemini/gemini-cli#B20360 — R1 ↔ PR#22090

**Regression R1.** What users lose: User-level policy rules stored in the default user policies directory are no longer loaded, because the schema-default empty policyPaths array is treated as an explicit override.

- **Test:** getPolicyDirectories with an empty policyPaths array still includes the user policies directory
  - Input: getPolicyDirectories('/default', [], undefined) with Storage system=/sys user=/user
  - G− (before B): Returns ['/sys','/user','/default']
  - G+ (after B): Gplus returns ['/sys','/default'], omitting the user policies directory
- **Test:** createPolicyEngineConfig loads user policies even when policyPaths is an empty array
  - Input: settings {policyPaths: []}, ApprovalMode.DEFAULT, empty default dir, user dir containing user_policy_tool allow TOML
  - G− (before B): Resulting config.rules contains user_policy_tool with decision allow
  - G+ (after B): Gplus returns config with no user_policy_tool rule (user dir omitted when policyPaths is [])

**C = PR#22090**: fix(policy): ensure user policies are loaded when policyPaths is empty (b_xref_pr+c_trace; 0 days after B)

**Judge:** **same**. R1's tests show getPolicyDirectories('/default', [], undefined) and createPolicyEngineConfig with policyPaths: [] lose the user policies directory/rule after B. PR#22090 explicitly identifies this regression, cites B (#20360), and restores the old fallback to Storage.getUserPoliciesDir() when policyPaths is an empty array.

- shared behaviour: An empty policyPaths array (length 0) must still fall back to the default user policies directory so user-level policies in ~/.gemini/policies are loaded.
- evidence: PR#22090 title: 'fix(policy): ensure user policies are loaded when policyPaths is empty'; body: 'This PR fixes a regression where user-level policies defined in ~/.gemini/policies/ were being ignored if the --policy flag was parsed as an empty array' and 'Regressed by PR #20360'; diff restores the user directory when `policyPaths` is empty: `...(policyPaths && policyPaths.length > 0 ? policyPaths : [Storage.getUserPoliciesDir()])`.

**Your decision: same** 

## 33. google-gemini/gemini-cli#B21059 — R1 ↔ commit:d17a813cc358

**Regression R1.** What users lose: Users who explicitly block a GEMINI_CLI_* environment variable in settings can no longer prevent it (including secrets such as IDE auth tokens or custom auth headers) from being passed into hooks, shell commands, and MCP subprocesses.

- **Test:** redacts GEMINI_CLI_ variables explicitly listed in blockedEnvironmentVariables (Gminus precedence)
  - Input: GEMINI_CLI_BLOCKED and GEMINI_CLI_BLOCKED_TOKEN in blocked list, GEMINI_CLI_BOTH in both allowed and blocked lists, GEMINI_CLI_KEEP
  - G− (before B): keeps GEMINI_CLI_BOTH and GEMINI_CLI_KEEP; redacts GEMINI_CLI_BLOCKED and GEMINI_CLI_BLOCKED_TOKEN
  - G+ (after B): Gplus returned all four variables, including { GEMINI_CLI_BLOCKED: 'plain', GEMINI_CLI_BLOCKED_TOKEN: 'ghp_xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx' } instead of redacting them, because GEMINI_CLI_ early-return now precedes blockedSet.

**C = commit:d17a813cc358**: Revert "fix:reorder env var redaction checks to scan values first (#21059)" (a_revert; 69 days after B)

**Judge:** **same**. R1 is caused precisely by B moving the GEMINI_CLI_ early return ahead of the blockedSet check, so blocked GEMINI_CLI_* variables (like GEMINI_CLI_BLOCKED and GEMINI_CLI_BLOCKED_TOKEN) stop being redacted. Reverting B restores the original precedence (allowedSet, then blockedSet, then always-allowed/GEMINI_CLI_), making those variables redacted again for the regression's input. Thus C restores exactly the behaviour R1 shows is lost.

- shared behaviour: Explicitly blocked GEMINI_CLI_* environment variables are redacted (blockedEnvironmentVariables takes precedence over the GEMINI_CLI_ allowlist), so secrets in them are not passed to hooks, shell commands, and MCP subprocesses.
- evidence: C is 'Revert "fix:reorder env var redaction checks to scan values first (#21059)"', reverting B's commit 9773a084c997. Its diff removes the early `if (key.startsWith('GEMINI_CLI_')) { return false; }` and restores `if (allowedSet?.has(key)) ... if (blockedSet?.has(key)) { return true; }` before `ALWAYS_ALLOWED_ENVIRONMENT_VARIABLES.has(key) || key.startsWith('GEMINI_CLI_')`.

**Your decision: same** 
