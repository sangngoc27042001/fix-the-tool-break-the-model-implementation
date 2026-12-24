# Task: draft golden labels for Step 3 (scope, trigger_location, trigger_basis)

BASE = /Users/ngocsang/Documents/Research/Fix the tool break the model/implementation_v2
GOLD = BASE/002_generalization_candidates/golden_step3

1. Read the coding rules: `BASE/spec/proposal/idea4/prompts/step3_coding/system_prompt_in_use.md`. Follow them exactly (Parts 1–3, the score scale, the rules). The category names and descriptions there are the only categories.
2. For each NAME in your batch file, read `GOLD/inputs/NAME.txt`: PR B (the generalization), PR A (the earlier fix whose repair action B generalizes), the lines of A that B changed, and the code of the functions B changed before B (G−) and after B (G+). Read large files in parts. You may use read-only git/gh on the local clones to see code that the input leaves out (for example a helper B calls but did not change); never modify a repo, and say what you checked in `extra_context`.
3. Write `GOLD/opus/NAME.json`: the JSON object the rules ask for, plus these fields:
   - `"case": "NAME"`
   - `"labeller": "claude-opus medium-effort subagent, batch of 10 (Step 3 prompt in use)"`
   - `"uncertain": true | false`: true when you are not sure of at least one label, i.e. any location or basis category scored 35–65, the top scope value scored below 60, or the trigger condition is not in the code you saw.
   - `"uncertain_reason"`: one or two sentences on what makes it uncertain ("" if not uncertain).
   - `"extra_context"`: what you checked outside the input file ("" if nothing).
4. Every location and basis category must appear in its list with a score, using the exact category names. Scope scores sum to 100. Check that the file parses as JSON.

Rules: skip NAME if `GOLD/opus/NAME.json` exists. Blind labelling: do not open any *.csv or *.jsonl file, anything under `golden_step1/`, `experiments/` or any `runs/` folder, or other files in `GOLD/opus/`. Do not create any other file (no scratch scripts in shared places such as /tmp).
