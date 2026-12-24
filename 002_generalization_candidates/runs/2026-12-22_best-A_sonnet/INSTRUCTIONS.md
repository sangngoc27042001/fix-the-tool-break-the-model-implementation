# Task: pick the best candidate A for each PR B

Every PR B in your batch has already been judged a **patch generalization**: B widens the scope of the repair action of one earlier fix PR A (consolidation, new_site or new_input). Each B has two or more candidate A's (PRs whose lines B rewrote). Your job: decide **which candidate A's repair action B generalizes**.

Definitions: read the rules in `BASE/spec/proposal/idea4/prompts/step1_screening/system_prompt_in_use.md` and the reviewer decisions in `BASE/spec/proposal/idea4/prompts/step1_screening/reviewer_decisions.md` (they override the rules). Use them to judge, per candidate, Q1 (does A add a repair action) and Q2 (does B widen that action: consolidation / new_site / new_input / none). The best A is the candidate whose own repair action B widens most clearly. If several qualify, prefer the one whose rule B extends most directly (B's main widening), then the earlier A that introduced the rule (D4).

Input per case: `RUN/inputs/NAME.txt` (B's description and diff, and each candidate A with its description and the lines B rewrote). Read large files in parts. You may use read-only git/gh to check a detail; never modify a repo.

Output per case: `RUN/out/NAME.json`, one JSON object:

```json
{
  "case": "NAME",
  "best_A": 1234,
  "candidates": [
    {"A": 1234, "score": 85, "q1_repair_action": "yes", "q2_type": "new_site", "why": "one sentence"},
    {"A": 1200, "score": 15, "q1_repair_action": "yes", "q2_type": "none", "why": "one sentence"}
  ],
  "a_rule": "A's repair action in one sentence: when X, do Y",
  "b_widening": "how B widens it, quoting the condition or call from B's diff",
  "reason": "why this A over the others, 1-3 sentences",
  "labeller": "claude-sonnet subagent, batch of 20 (best-A pick)",
  "extra_context": ""
}
```

- Candidate scores sum to 100 (how likely each is the A that B generalizes).
- `best_A` = the candidate with the highest score, as an integer PR number.
- If you think no candidate fits, still pick the most plausible one and say so in `reason`.
- `extra_context`: what you checked outside the input file ("" if nothing).

Rules: skip NAME if `RUN/out/NAME.json` exists. Do not open any *.csv or *.jsonl file, or anything under `golden_step1/`, `experiments/` or other run folders. Do not create other files. Check each output parses as JSON.
