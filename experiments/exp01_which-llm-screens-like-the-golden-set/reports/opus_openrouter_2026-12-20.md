# Claude Opus 5.5 through OpenRouter against the Claude Code labels

*exp01, 2026-12-20.*

## What is compared

| | Reference (golden-set drafts) | This run |
|---|---|---|
| Model | Claude Opus 5.5 | Claude Opus 5.5 (`anthropic/claude-opus-5.5`) |
| Where | Claude Code subagents | OpenRouter, chat completions |
| Prompt | the Step 1 prompt plus labelling instructions | the Step 1 prompt only, as system prompt |
| Context | the case input, plus file reading and read-only `git` and `gh` | the case input only |

Same model and task, different setup. The agreement shows how much the agentic setup changes the label; it does not measure accuracy. The labels are compared on the 100-case subset (28 reference-`yes`, 72 reference-`no`), weighted to the full 368.

## Result

| Model | Acc | Prec | Rec | F1 | Spec | κ vs drafts | Says yes (est.) | In tokens | Out tokens | Cost (100 cases) | $/case |
|---|---|---|---|---|---|---|---|---|---|---|---|
| **Claude Opus 5.5 (OpenRouter)** | 0.97 | 0.73 | 0.89 | **0.80** | 0.97 | **0.78** | 9% | 1,989,080 | 67,403 | $9.30 | 0.093 |
| Gemini 3.8 Flash (next best) | 0.96 | 1.00 | 0.50 | 0.67 | 1.00 | 0.65 | 4% | 1,430,144 | 156,127 | $1.66 | 0.016 |
| Claude Haiku 5.5 (third) | 0.87 | 0.34 | 0.79 | 0.48 | 0.88 | 0.41 | 18% | 1,989,080 | 142,475 | $0.27 | 0.003 |

The full 10-model table is in `runs/2026-12-20_llm-group/results/metrics_subset_opus.md`. Of the models tested, only OpenRouter Opus passes the plan's κ ≥ 0.7 bar against the drafts. Its best cut-off is the default (above 40 or above 50: F1 0.80). A stricter cut-off loses recall quickly (above 70: F1 0.63).

**Cost.** $9.30 for 100 cases (100 calls, no failures or retries), or $0.093 per case. That is about 6 times Gemini 3.8 Flash and 35 to 50 times the cheap models. Input was 1.99M tokens, the same count as Haiku (same tokenizer), and cost $7.96 of the total. Output was short (67k tokens, about 670 per case). All 368 cases would cost about $34; the remaining 266 would cost about $25.

## The 5 disagreements (of 100)

| Case | Drafts | OpenRouter Opus (yes score) | Note on the draft |
|---|---|---|---|
| 058 OpenHands #9589 | yes (58) | no (35) | borderline, partial read |
| 300 gemini-cli #21315 | yes (58) | no (8) | borderline |
| 331 gemini-cli #29833 | yes (58) | no (35) | borderline |
| 123 qwen-code #7978 | no (15) | yes (62) | |
| 240 cline #14395 | no (22) | yes (57) | listed earlier as an unsure `no` |

All three draft-`yes` cases that OpenRouter Opus rejects were weak drafts (yes score 58, flagged `borderline`), and two of the five appeared in the earlier review notes. The disagreements are on the cases that were already uncertain, which is where Sang's review matters most.

## Agreement with the other models

OpenRouter Opus joins the strict camp (see `agreement_2026-12-20.md`). Its kappa is 0.78 with the drafts, 0.55 with Gemini 3.8 Flash, 0.52 with Gemini Decision 2 and 0.48 with Claude Haiku 5.5. With the lenient chat models it is 0.18 to 0.40, and with the other decision models 0.13 to 0.37.

## Caveat

Agreement between two Opus 5.5 setups is partly self-agreement, so it overstates how good either is. Only human labels (`--ref human`) can say which camp is right.
