# Merge map: variant 2 → merged scheme
Each variant-2 category goes to exactly one merged category. No model was rerun.

## What (17 → 11)

|merged|name|from v2|count|
|-|-|-|-|
|W1|Error or warning text changed|1 Message wording changed; 2 Error details dropped|20|
|W2|Failure reported wrongly or hidden|3 Failure misclassified; 4 Failure silently hidden|21|
|W3|Operation now crashes|5 Operation crashes unexpectedly|13|
|W4|Valid input rejected or misread|6 Valid input rejected or misread; 7 Key or paste input mishandled|29|
|W5|Permission or safety decision changed|8 Permission or safety outcome changed|20|
|W6|User setting ignored|9 Configuration not honored|13|
|W7|Different request sent to the model|10 Model request settings changed; 11 Model context content changed|29|
|W8|Wrong output or saved data|12 Output or stored data altered; 17 Telemetry or estimates altered|28|
|W9|Search or listing returns different items|13 Search or discovery results changed|8|
|W10|Screen shows something different|14 UI rendering changed|12|
|W11|Action added or skipped|15 Unwanted extra action; 16 Expected step skipped|19|

## Why (14 → 8)

|merged|name|from v2|count|
|-|-|-|-|
|Y1|Condition now matches too much|1 Matcher widened too far; 3 Branch condition broadened|37|
|Y2|Condition now matches too little|2 Matcher narrowed too far; 5 New guard too strict|20|
|Y3|Code runs without a needed check|4 Existing guard removed; 6 New step runs unconditionally|33|
|Y4|Steps run in a different order|7 Order or precedence changed|14|
|Y5|Error handling changed|8 Error handling rewritten|19|
|Y6|Existing code path rewritten|9 Delegated to shared helper; 10 Path reimplemented differently; 11 Argument or setting dropped; 36 regressions left uncoded by the v2 split|44|
|Y7|Fixed value or table changed|12 Literal or format changed; 13 Lookup table incomplete|21|
|Y8|Bug in the new code|14 Defect in new code|24|
