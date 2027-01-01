# DeepSeek V4.1 Flash pilot: the same 20 PRs (2026-12-28)

## Setup

- **Agent setup.** The same pipeline, prompts (blind v2 and verify) and sandbox as the Qwen4 runs. Model: `deepseek/deepseek-v4.1-flash-1214` via OpenRouter in opencode (`RQ2_MODEL=openrouter/...`); 6 agents in parallel.
- **Sample.** The same 20 PRs: 10 known regressions and 10 normal PRs (`keys_blind20.txt`).
- **Cost measurement.** The change in the OpenRouter key's `usage` before and after the run. The key was readable inside the sandbox only during the pilot, and was removed from the sandbox afterwards.

## Cost and time

| | DeepSeek pilot | Qwen4 v2 (same 20 PRs) |
|---|---|---|
| **Real cost** | **$0.698** ($0.035 per PR) | GPU time on Arrhenius |
| Tokens | 3.1 M input + 41.9 M served from cache; 0.79 M output | 82 M input; 1.5 M output |
| Wall time (6 in parallel) | **25 min** | about 35 min |
| Median per PR | 4.5 min | about 8 min |
| Resumes needed | 0 | 2 |

**Projection for all 866 PRs: about $30 and about 18 hours.** Prompt caching served 93% of the input tokens, which is why the cost is far below the uncached estimate of about $77.

## Known regressions (10 PRs): mechanism found and verified?

| PR | Qwen4 v1 | Qwen4 v2 | **DeepSeek** |
|---|---|---|---|
| Gemini CLI #17311 | – | found | **found** (explicit MCP env vars dropped) |
| Gemini CLI #21487 | found | found | **found** |
| OpenCode #10109 | found | found | **found** |
| OpenHands #5576 | – | found | **found** (`FinishTool` `parameters={}`) |
| Qwen Code #6751 | – | found | **found** (Qwen3 tags parsed via inherited providers) |
| Qwen Code #8472 | – | area reached, judged intended | **found** (non-Qwen glm-4.6 + effort + forced tools) |
| OpenCode #13659 | found | found | judged intended (B presents slash normalization as its goal) |
| OpenHands #14316 | found (verifier: intended) | missed | judged intended |
| Kilo Code #10952 | – | missed | missed (judged intended) |
| Goose #10366 | – | missed | missed (judged intended) |
| **Found** | 4 | 6 | **6** |

- DeepSeek and Qwen4 v2 both find 6 of 10, but **not the same 6**: DeepSeek adds Qwen Code #8472 and loses OpenCode #13659.
- Across the three runs, 8 of 10 known regressions are found at least once. Kilo Code #10952 (prompt text) and Goose #10366 (message ordering) were never found.

## Normal PRs (10): regressions verified by the DeepSeek verifier

| PR | DeepSeek | Qwen4 v1 | Qwen4 v2 |
|---|---|---|---|
| Goose #4160 | 2 | 2 | 2 |
| Qwen Code #1284 | 7 | 2 | 1 |
| Kilo Code #11249 | 3 | 1 | 1 |
| OpenHands #1740 | 3 | 2 | 0 |
| OpenHands #6318 | 4 | 0 | 1 |
| Qwen Code #10032 | 1 | 0 | 0 |
| OpenCode #29991 | 1 | 0 | 0 |
| Gemini CLI #26339 | 0 (8 intended) | 1 | 0 (re-verified: intended) |
| Gemini CLI #18965 | 0 (4 intended) | 1 | 0 |
| OpenCode #7847 | 0 | 0 | 0 |

- **PRs with at least one verified regression:** DeepSeek 7 of 10, Qwen4 v1 6, Qwen4 v2 4.
- **Found in all three runs:** Goose #4160, Qwen Code #1284, Kilo Code #11249.
- DeepSeek reports more transitions and confirms more of them. This may be better coverage or a more lenient verifier. Only the second review (Sonnet, then the user) can separate the two.

## Takeaways for the 866 run

1. **Detection is equal to the best Qwen4 run** (6 of 10 known regressions), with a partly different set of hits.
2. **It costs about $30 and takes about 18 hours,** with no GPU, tunnel or watchdog, and no malformed-tool-call resumes.
3. **The verifier's intent judgement remains the main error source,** for both models. The planned Sonnet-then-user review of every counted regression stays necessary.
4. **Key exposure.** For the 866 run, the OpenRouter key would again be readable inside the sandbox for about 18 hours. A dedicated key with a credit limit is advisable.
