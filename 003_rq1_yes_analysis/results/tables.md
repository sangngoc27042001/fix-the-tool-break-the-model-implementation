# RQ1 tables: 952 yes events with v2 coding


## Type of generalization (screen)

| value | n | % |
|---|---|---|
| new_input | 459 | 48% |
| new_site | 378 | 40% |
| consolidation | 115 | 12% |

## Scope change (v2)

| value | n | % |
|---|---|---|
| expanded | 654 | 69% |
| unknown | 140 | 15% |
| bidirectional | 113 | 12% |
| preserved | 37 | 4% |
| contracted | 8 | 1% |

## Trigger location

| value | n | % |
|---|---|---|
| inside_function | 613 | 64% |
| inside_function+shared_entry | 112 | 12% |
| caller+inside_function | 65 | 7% |
| shared_entry | 56 | 6% |
| caller | 31 | 3% |
| config_table | 27 | 3% |
| config_table+inside_function | 17 | 2% |
| caller+shared_entry | 14 | 1% |
| unknown | 10 | 1% |
| config_table+shared_entry | 4 | 0% |
| inside_function+unknown | 1 | 0% |
| config_table+inside_function+shared_entry | 1 | 0% |
| shared_entry+unknown | 1 | 0% |

## Trigger basis

| value | n | % |
|---|---|---|
| data_property | 323 | 34% |
| data_property+runtime_state | 196 | 21% |
| identity | 66 | 7% |
| runtime_state | 65 | 7% |
| data_property+identity | 55 | 6% |
| capability+data_property | 44 | 5% |
| unknown | 40 | 4% |
| capability | 31 | 3% |
| capability+runtime_state | 28 | 3% |
| data_property+identity+runtime_state | 21 | 2% |
| capability+data_property+runtime_state | 19 | 2% |
| capability+identity | 18 | 2% |
| identity+runtime_state | 14 | 1% |
| capability+data_property+identity | 11 | 1% |
| capability+data_property+identity+runtime_state | 6 | 1% |
| capability+identity+runtime_state | 6 | 1% |
| data_property+unknown | 5 | 1% |
| runtime_state+unknown | 2 | 0% |
| identity+unknown | 2 | 0% |

## Repo

| value | n | % |
|---|---|---|
| QwenLM/qwen-code | 319 | 34% |
| google-gemini/gemini-cli | 199 | 21% |
| anomalyco/opencode | 118 | 12% |
| OpenHands/OpenHands | 99 | 10% |
| aaif-goose/goose | 76 | 8% |
| openai/codex | 67 | 7% |
| Kilo-Org/kilocode | 61 | 6% |
| cline/cline | 8 | 1% |
| charmbracelet/crush | 5 | 1% |

## B inside the 8,260 population

| value | n | % |
|---|---|---|
| 0 | 620 | 65% |
| 1 | 332 | 35% |

## Coder confidence

| value | n | % |
|---|---|---|
| high | 537 | 56% |
| medium | 406 | 43% |
| low | 9 | 1% |

## Type x scope

| | bidirectional | contracted | expanded | preserved | unknown | total |
|---|---|---|---|---|---|---|
| consolidation | 12 | 2 | 32 | 27 | 42 | 115 |
| new_input | 53 | 2 | 372 | 1 | 31 | 459 |
| new_site | 48 | 4 | 250 | 9 | 67 | 378 |

## Location x basis

| | capability | capability+data_property | capability+data_property+identity | capability+data_property+identity+runtime_state | capability+data_property+runtime_state | capability+identity | capability+identity+runtime_state | capability+runtime_state | data_property | data_property+identity | data_property+identity+runtime_state | data_property+runtime_state | data_property+unknown | identity | identity+runtime_state | identity+unknown | runtime_state | runtime_state+unknown | unknown | total |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| caller | 0 | 0 | 0 | 1 | 0 | 1 | 1 | 1 | 5 | 1 | 1 | 8 | 0 | 2 | 1 | 0 | 6 | 1 | 2 | 31 |
| caller+inside_function | 5 | 3 | 1 | 0 | 5 | 0 | 0 | 4 | 16 | 3 | 1 | 18 | 1 | 0 | 0 | 0 | 6 | 0 | 2 | 65 |
| caller+shared_entry | 0 | 0 | 1 | 1 | 0 | 1 | 1 | 1 | 1 | 2 | 0 | 3 | 1 | 1 | 0 | 0 | 1 | 0 | 0 | 14 |
| config_table | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 10 | 0 | 0 | 3 | 0 | 13 | 1 | 0 | 0 | 0 | 0 | 27 |
| config_table+inside_function | 0 | 1 | 1 | 0 | 0 | 1 | 0 | 0 | 5 | 2 | 1 | 1 | 0 | 3 | 1 | 0 | 0 | 0 | 1 | 17 |
| config_table+inside_function+shared_entry | 0 | 0 | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 1 |
| config_table+shared_entry | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 1 | 2 | 0 | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 4 |
| inside_function | 20 | 31 | 5 | 3 | 13 | 14 | 2 | 20 | 228 | 36 | 13 | 128 | 1 | 36 | 9 | 1 | 39 | 0 | 14 | 613 |
| inside_function+shared_entry | 3 | 8 | 1 | 1 | 1 | 1 | 1 | 1 | 40 | 8 | 1 | 26 | 0 | 9 | 2 | 0 | 6 | 1 | 2 | 112 |
| inside_function+unknown | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 1 |
| shared_entry | 3 | 1 | 1 | 0 | 0 | 0 | 1 | 1 | 17 | 1 | 4 | 7 | 2 | 2 | 0 | 0 | 7 | 0 | 9 | 56 |
| shared_entry+unknown | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 1 | 0 | 0 | 0 | 1 |
| unknown | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 10 | 10 |

## Type x location

| | caller | caller+inside_function | caller+shared_entry | config_table | config_table+inside_function | config_table+inside_function+shared_entry | config_table+shared_entry | inside_function | inside_function+shared_entry | inside_function+unknown | shared_entry | shared_entry+unknown | unknown | total |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| consolidation | 1 | 6 | 5 | 2 | 4 | 0 | 0 | 45 | 24 | 0 | 26 | 1 | 1 | 115 |
| new_input | 13 | 18 | 4 | 23 | 11 | 1 | 3 | 346 | 29 | 1 | 8 | 0 | 2 | 459 |
| new_site | 17 | 41 | 5 | 2 | 2 | 0 | 1 | 222 | 59 | 0 | 22 | 0 | 7 | 378 |

## Type x basis

| | capability | capability+data_property | capability+data_property+identity | capability+data_property+identity+runtime_state | capability+data_property+runtime_state | capability+identity | capability+identity+runtime_state | capability+runtime_state | data_property | data_property+identity | data_property+identity+runtime_state | data_property+runtime_state | data_property+unknown | identity | identity+runtime_state | identity+unknown | runtime_state | runtime_state+unknown | unknown | total |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| consolidation | 4 | 5 | 0 | 0 | 2 | 1 | 2 | 3 | 36 | 5 | 4 | 16 | 3 | 9 | 1 | 1 | 12 | 1 | 10 | 115 |
| new_input | 14 | 20 | 7 | 5 | 4 | 12 | 2 | 11 | 184 | 32 | 6 | 81 | 1 | 47 | 6 | 1 | 17 | 0 | 9 | 459 |
| new_site | 13 | 19 | 4 | 1 | 13 | 5 | 2 | 14 | 103 | 18 | 11 | 99 | 1 | 10 | 7 | 0 | 36 | 1 | 21 | 378 |

## Repo x scope

| | bidirectional | contracted | expanded | preserved | unknown | total |
|---|---|---|---|---|---|---|
| Kilo-Org/kilocode | 5 | 1 | 41 | 2 | 12 | 61 |
| OpenHands/OpenHands | 18 | 2 | 65 | 3 | 11 | 99 |
| QwenLM/qwen-code | 31 | 1 | 231 | 14 | 42 | 319 |
| aaif-goose/goose | 8 | 1 | 47 | 5 | 15 | 76 |
| anomalyco/opencode | 12 | 1 | 81 | 2 | 22 | 118 |
| charmbracelet/crush | 0 | 0 | 3 | 0 | 2 | 5 |
| cline/cline | 2 | 0 | 4 | 0 | 2 | 8 |
| google-gemini/gemini-cli | 31 | 2 | 132 | 8 | 26 | 199 |
| openai/codex | 6 | 0 | 50 | 3 | 8 | 67 |

## Confidence x scope

| | bidirectional | contracted | expanded | preserved | unknown | total |
|---|---|---|---|---|---|---|
| high | 49 | 2 | 463 | 15 | 8 | 537 |
| low | 0 | 0 | 0 | 0 | 9 | 9 |
| medium | 64 | 6 | 191 | 22 | 123 | 406 |

## Number of A's per B

| value | n | % |
|---|---|---|
| 1 | 523 | 55% |
| 2 | 221 | 23% |
| 3 | 108 | 11% |
| 4 | 100 | 11% |

## A rewrite lines (best A)

| value | n | % |
|---|---|---|
| 2-4 | 350 | 37% |
| 5+ | 340 | 36% |
| 1 | 262 | 28% |
