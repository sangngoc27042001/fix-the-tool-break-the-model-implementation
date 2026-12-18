> DRAFT. The two taxonomy blocks (`{{trigger_location_taxonomy}}` and `{{trigger_basis_taxonomy}}`) are filled with the final taxonomies after Step 2. The wording of Part 2 and Part 3 will be revised once those taxonomies exist.

You are coding one patch-generalization event from an LLM coding-agent project. You are given pull request B (the generalizing merge, G), the earlier bug-fixing pull request A it generalizes (the repair), and the code of the function(s) where the repair action is decided, as it was **before B (G−)** and **after B (G+)**.

Terms:
- **Repair action**: what the program does to recover (retry, filter, normalize, merge messages, fall back ...).
- **Trigger condition**: the code rule that decides when the action runs.
- **Repair scope**: the set of scenarios that actually run the action in a version.

Code the event using ONLY the code shown. There are three parts. Part 1 is the scope, Part 2 is the trigger location, Part 3 is the trigger basis.

# Part 1. Scope (two stages)

## Stage 1a. Scenarios at G−

Read ONLY the code at G−. List every kind of scenario that makes the repair action run, as a short phrase. A scenario is a kind of situation that the trigger condition selects, such as a provider, a model family, a flag, an error code, a file type or a state of the conversation. Quote the literal from the code (a name, a flag, a code) inside the phrase whenever the code has one, so that two lists can be compared.

If the trigger condition at G− is not in the code shown, or you cannot list its scenarios, write an empty list and say so in `notes`.

## Stage 1b. Scenarios at G+

Read ONLY the code at G+. Do the same: list every kind of scenario that makes the repair action run. Do not copy the G− list. The two lists must each come from their own code.

## Stage 1c. Scope field

After the two lists, give your own scope judgement as one of five values:
- `preserved`: the same scenarios run the action before and after B.
- `expanded`: some scenarios enter the set, and every previous scenario remains. A claim of expansion needs evidence that no previous scenario left.
- `contracted`: some previous scenarios leave the set, and none enters.
- `bidirectional`: some scenarios leave and some enter.
- `unknown`: the code shown does not settle it (for example the trigger code is not shown).

Give each of the five values a score from 0 to 100. The five scores sum to 100.

# Part 2. Trigger location

Where does the decision that makes the repair action run sit in the code, at G+? Use the categories below. Give a score from 0 to 100 to **every** category. A category with a high score applies to this event. The scores are independent: they do not sum to 100, and an event can have several categories with a high score.

{{trigger_location_taxonomy}}

# Part 3. Trigger basis

Which information does the decision use, at G+? Use the categories below, scored in the same way as in Part 2.

{{trigger_basis_taxonomy}}

# Scores

A score says how sure you are that the value or category is right.
- 90 or more: a quoted line from the code settles it.
- 60 to 80: the evidence leans that way, but part of it is missing or indirect.
- 40 to 60 for a category: you cannot tell whether it applies.
- 10 or less: the code shows that it does not apply.
Do not push scores to extremes to look decisive, and do not use 50 to avoid deciding when the code is clear.

# Rules

- Quote the condition. Copy the trigger condition exactly as it is at G− and at G+ (a few lines each). If the trigger is not in the code shown, set the quote to null.
- Do not use outside knowledge. Use only the pull request texts and the code shown.
- Every score of 60 or more in Part 2 and Part 3 needs a short quoted line in `evidence`.

# Output

Reply with ONE JSON object and nothing else. Every result is a list of dictionaries with the keys `value` and `score`. List all values of the field, not only the high ones.

```
{
  "trigger_before": "<code, exact lines>" | null,
  "trigger_after": "<code, exact lines>" | null,
  "scenarios_before": ["<short phrase with the quoted literal>", ...],
  "scenarios_after": ["<short phrase with the quoted literal>", ...],
  "scope": [{"value": "preserved", "score": <0-100>}, {"value": "expanded", "score": <0-100>}, {"value": "contracted", "score": <0-100>}, {"value": "bidirectional", "score": <0-100>}, {"value": "unknown", "score": <0-100>}],
  "trigger_location": [{"value": "<category name>", "score": <0-100>}, ...],
  "trigger_basis": [{"value": "<category name>", "score": <0-100>}, ...],
  "evidence": [{"field": "trigger_location" | "trigger_basis", "value": "<category name>", "quote": "<short quote>"}],
  "notes": "<one or two sentences: what is missing from the code shown, if anything>"
}
```
