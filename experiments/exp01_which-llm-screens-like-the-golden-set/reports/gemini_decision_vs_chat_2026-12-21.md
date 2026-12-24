# Gemini Decision 2 compared with the best chat models

*exp01, 2026-12-21. No new runs: the saved answers were rescored against the current golden labels.*

- **Compared against:** golden-set labels v2 (Claude Opus drafts, revised under prompt v2 and the accepted review flips; not human-verified): 368 cases, 47 yes, 321 no.
- **Runs:** Gemini Decision 2 from `runs/2026-12-21_decision-368-cases` (question built from prompt v2); chat models from `runs/2026-12-21_llm-368-cases` (prompt v2). Every model answered 366 of the 368 cases; the 2 inputs over 300,000 characters were not sent.
- **Representatives:** the chat model with the highest F1 (Claude Haiku 5.5), the most precise one (Gemini 3.8 Flash) and the cheapest with good ranking (DeepSeek V4.1 Flash 1214).

## Results (yes = yes score above 50; 366 answered cases)

| Model | Type | Accuracy | Precision | Recall | F1 | Specificity | κ | TP | FP | FN | TN | Cost, 368 cases | $ / case |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| **Gemini Decision 2** | decision | **0.945** | 0.814 | 0.745 | **0.778** | 0.975 | **0.747** | 35 | 8 | 12 | 311 | **$0.47** | **0.0013** |
| Claude Haiku 5.5 | chat | 0.893 | 0.553 | 0.894 | 0.683 | 0.893 | 0.623 | 42 | 34 | 5 | 285 | $1.03 | 0.0028 |
| Gemini 3.8 Flash | chat | 0.926 | **0.885** | 0.489 | 0.630 | **0.991** | 0.593 | 23 | 3 | 24 | 316 | $5.67 | 0.0155 |
| DeepSeek V4.1 Flash 1214 | chat | 0.839 | 0.442 | **0.979** | 0.609 | 0.818 | 0.525 | 46 | 58 | 1 | 261 | $0.69 | 0.0019 |

TP = golden yes and model yes; FP = golden no, model yes; FN = golden yes, model no; TN = golden no, model no. Specificity = TN / (TN + FP).

## Tokens

| Model | Input tokens | Output tokens |
|---|---|---|
| Gemini Decision 2 | 4,693,714 | 0 (decision models return a probability, not text) |
| Claude Haiku 5.5 | 6,789,719 | 477,765 |
| Gemini 3.8 Flash | 4,877,160 | 535,677 |
| DeepSeek V4.1 Flash 1214 | 4,568,986 | 1,133,428 |

## Findings

1. **Gemini Decision 2 has the best accuracy, F1 and κ, and is also the cheapest.** Gemini 3.8 Flash has higher precision and specificity, and DeepSeek V4.1 Flash higher recall, but each pays for it on the other side. It is the only model above the plan's κ 0.7 bar without tuning, and it costs half of Claude Haiku 5.5 and a twelfth of Gemini 3.8 Flash.
2. **The chat models trade precision for recall.** Claude Haiku 5.5 and DeepSeek V4.1 Flash find almost all 47 yes cases but say yes 76 and 104 times. Gemini 3.8 Flash is the opposite: precise but it finds only 23 of 47.
3. **Gemini Decision 2 is deterministic** (a repeat run gave identical scores), so one run per case is enough. Its prompt is sensitive: adding the v3 or v4 rules lowered F1 to 0.75 and 0.73.

## Caveats

- The golden labels come from Claude Opus, not from a human. Review 4 re-checked only the cases where Gemini Decision 2 said yes and the golden set said no, and 5 of those flips were accepted, which favours Gemini Decision 2. Its 12 misses (golden yes, Gemini no) were not re-checked in that round.
- With 47 yes cases, differences of a few F1 points are within noise.
