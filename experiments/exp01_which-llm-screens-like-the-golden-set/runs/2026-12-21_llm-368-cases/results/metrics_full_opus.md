# exp01 results (full): Step 1 screening vs the golden set

**Compared against:** golden-set labels v2 (Claude Opus drafts, revised under prompt v2 after review; not human-verified). Reference cases: 368 (42 yes, 326 no). Positive class: `yes`.



Accuracy, precision, recall, F1 and kappa use the cases the model labelled (`answered`); `acc_strict` counts a missing label as wrong.

| Model | answered | acc | prec | rec | F1 | spec | κ | acc_strict | in tok | out tok | cost $ | $/case |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| anthropic/claude-haiku-5.5 | 366/368 | 0.88 | 0.487 | 0.881 | 0.627 | 0.88 | 0.562 | 0.875 | 6,789,719 | 477,765 | 1.03 | 0.0028 |
| google/gemini-3.8-flash | 366/368 | 0.929 | 0.808 | 0.5 | 0.618 | 0.985 | 0.581 | 0.924 | 4,877,160 | 535,677 | 5.67 | 0.0155 |
| deepseek/deepseek-v4.1-flash-1214 | 366/368 | 0.825 | 0.394 | 0.976 | 0.562 | 0.806 | 0.476 | 0.821 | 4,568,986 | 1,133,428 | 0.69 | 0.0019 |
| z-ai/glm-5.3-flashx | 365/368 | 0.778 | 0.341 | 1.0 | 0.509 | 0.749 | 0.407 | 0.772 | 4,285,538 | 1,979,764 | 3.84 | 0.0101 |
| deepseek/deepseek-v4-flash-0731 | 366/368 | 0.773 | 0.331 | 0.952 | 0.491 | 0.75 | 0.386 | 0.769 | 4,746,101 | 1,871,402 | 0.71 | 0.0018 |
| deepseek/deepseek-v4-pro-0813 | 366/368 | 0.713 | 0.273 | 0.905 | 0.42 | 0.688 | 0.296 | 0.709 | 4,404,772 | 1,048,544 | 7.90 | 0.0215 |
| openai/gpt-6-luna-pro | 366/368 | 0.697 | 0.268 | 0.952 | 0.419 | 0.664 | 0.292 | 0.693 | 14,189,974 | 1,172,830 | 1.50 | 0.0041 |
| openai/gpt-6-luna | 366/368 | 0.683 | 0.263 | 0.976 | 0.414 | 0.645 | 0.285 | 0.679 | 4,259,330 | 481,270 | 0.67 | 0.0018 |
| minimax/minimax-m3.1-flash | 366/368 | 0.631 | 0.237 | 1.0 | 0.384 | 0.583 | 0.243 | 0.628 | 4,340,883 | 1,363,800 | 0.92 | 0.0025 |

Total spent in this run: $22.93, counting every attempt (failed and retried calls included). Costs come from OpenRouter's usage accounting; cases where OpenRouter returned no cost are estimated from list prices (0 cases).
