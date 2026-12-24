# exp02: which model codes scope, trigger location and trigger basis like the golden set?

Step 3 of the labelling plan (`../../spec/proposal/idea4/labelling-and-taxonomy-plan.md`). Compared against the Step 3 golden set: 267 events in `../../002_generalization_candidates/golden_step3/golden_step3_final.csv` (Claude Opus drafts + Sang's decisions S1-S6, reviewed and accepted by Sang).

## Layout
- `src/decide_gemini.py`: Gemini Decision 2, one request per event with 23 true/false questions (5 scope values, 6 location, 12 basis categories).
- `src/run_chat.py`: a chat model, two calls per event: `prompts/scope_prompt.md` and `prompts/trigger_prompt.md` (location + basis).
- `src/evaluate.py`: per-category and per-field Cohen's κ, scope κ, and the confidence threshold per field for target κ values.
- `prompts/`: the split Step 3 prompts (experiment versions; `spec/.../step3_coding/system_prompt_in_use.md` is unchanged).
- `runs/`: one folder per run (`raw.jsonl`, config, prompts or questions, `eval.json`).

## Runs
| Run | Model | Prompt | Location κ | Basis κ | Scope κ | Real cost |
|---|---|---|---|---|---|---|
| `2026-12-22_gemini-decision-2_combined-v1` | Gemini Decision 2 | 23 questions, one request | 0.549 | 0.679 | 0.297 | $0.39 |
| `2026-12-22_gemini-decision-2_combined-v2` | Gemini Decision 2 | 26 questions, one request (v1 + clarifications + 3 scope-part questions) | 0.517 | 0.692 | 0.317 direct / 0.325 derived | $0.54 |
| `2026-12-22_gemini-decision-2_split19-v2` | Gemini Decision 2 | v2 questions, 19 requests per event (one per location / basis category, one for scope) | 0.535 | 0.682 | 0.316 direct / 0.293 derived | $4.52 |
| `iter_gemini_v3` | Gemini Decision 2 | v3: per-label rules and true/false criteria, decision path (`prompts_gemini/questions_v3.json`) | 0.543 | 0.702 | 0.287 / 0.369 | $0.58 |
| `iter_gemini_v4` | Gemini Decision 2 | v4: v3 + fixes for v3 false positives, scope 'unseen' question | 0.539 | 0.695 | 0.302 / 0.352 | $0.59 |
| `2026-12-22_gemini-decision-2_combined-v5` | Gemini Decision 2 | **v5 (final)**: per label the best wording of v2-v4, v3 'settled' question | **0.553** | 0.695 | **0.345** / 0.350 | $0.59 |
| `iter_gemini_v6` | Gemini Decision 2 | v6: v5 + boundary patterns for scope and location | 0.547 | 0.693 | 0.367 / 0.348 | $0.67 |
| `iter_gemini_v7` | Gemini Decision 2 | v7: v6 scope patterns + polarity pattern, two location patterns | 0.576 | 0.693 | 0.366 / 0.315 | $0.66 |
| `2026-12-22_gemini-decision-2_combined-v8-final` | Gemini Decision 2 | v8: v5 location/basis + v7 scope (all 267; see the tune/test table) | 0.553 | 0.693 | 0.388 / 0.364 | $0.65 |
| `2026-12-22_gemini-decision-2_combined-v9` | Gemini Decision 2 | v9: v8 + codebook rules K2-K4 (polarity, degenerate input, strict S5) | 0.546 | 0.707 | 0.416 / – (old golden); 0.434 (golden with K2/K3) | $0.67 |
| `2026-12-22_haiku-5.5-medium_split-v2` | Claude Haiku 5.5 (medium reasoning) | split v2: scope prompt + trigger prompt (265 of 267 answered) | 0.426 | 0.565 | 0.403 | $1.32 |
| `2026-12-22_deepseek-v4.1-flash_split-v2` | DeepSeek V4.1 Flash 1214 | split v2 (258 of 267 answered) | 0.609 | 0.698 | 0.506 | $1.67 |

κ: location = mean over the 6 categories, basis = mean over the 11 categories with at least 20 golden positives (permission/trust, 13, is left out) in the comparison tables above; the final 3-run section below uses all 12 basis categories, as decided on 2026-12-23. Chat runs are scored on the events they answered; unanswered events would go to a human. Chat scores come in steps of 5, so their threshold search is coarse.

## Prompt v2 (split): clarifications from the v1 failure cases
Written after reading the cases where Gemini Decision 2 (v1) disagreed with the golden set. Clarifications only; no worked examples. Because they come from the same 267 events used for scoring, scores of v2 runs on this set are somewhat optimistic.
- Scope: name the repair action first; compare the two scenario lists item by item (`left`, `entered`); count situations, not condition text (a new call site of a moved helper adds a situation; a new caller that switches the action off adds nothing); check every narrowing for situations that leave; real use cases only (S1); direction of exceptions; same trigger, bigger action (S5); code not shown → unknown (S2).
- Location: the location is where the condition is evaluated (named helper → predicate helper even inside an `if`); caller vs same function; upstream parameter-passing when the action receives the deciding value; error-classification layer; declarative data.
- Basis: the kind of information, not the operation; patterns on model names → model identity, on error codes → errors; settings vs caller-supplied values by origin (any type); lookup outcome only for success/failure of finding or parsing; emptiness is not a count; object structure only when nothing more specific fits; no runtime condition → all low (S6).
- Scores: 35-65 only when torn between two categories, naming the other.

## Gemini Decision 2 question iteration (v3-v5)
One request per event. Questions built by `src/build_gemini_questions.py` (one file per version in `prompts_gemini/`): each label has its own rule in `instructions` and explicit true/false conditions in `criteria` (the Decisions API has no system prompt). Each round was run on all 267 events. v3 replaced v2's narrow "only the condition B changed" with the decision path (with a filter against defensive checks), v4 corrected v3's false positives (predicate bodies counted as the action's function, data arguments counted as caller flags, inline lists counted as declarative), and v5 kept per label the wording that scored best. The gains plateaued (location 0.52 -> 0.55, basis 0.69 -> 0.70, scope 0.32 -> 0.35); the remaining errors are mostly overlaps between neighbouring location categories and expanded/bidirectional/unknown judgements in scope. Because the wording was chosen on these 267 events, v3-v5 scores are optimistic.

## Boundary patterns and the tune/test split (v6-v8)
The golden set was split into a tune half (135 events) and a held-out test half (132), stratified by scope value (`iterations/tune_keys.txt`, `iterations/test_keys.txt`). Boundary patterns (general patterns of the cases that usually fail, written from tune-half failures only, no copied cases) were added to the scope questions (v6, v7) and the location questions (v6). Location patterns lowered 'Caller invoking action implementation', so v8 keeps v5's location and basis questions and v7's scope questions.

| Scope κ (direct / derived) | Tune half | Test half (held out) |
|---|---|---|
| v5 | 0.312 / 0.388 | 0.381 / 0.310 |
| v8 (final) | 0.440 / 0.452 | 0.332 / 0.271 |

The boundary patterns raised scope κ on the tune half but not on the held-out half, where it went down: they fit the tune cases and do not generalise. Location and basis are unchanged (same questions); small differences in basis κ between identical questions show that Gemini Decision 2 is not fully deterministic.

## Golden set after the convention review (K1-K4)
Sang revised the Step 3 golden scope labels with rules K1-K4 (`../../002_generalization_candidates/golden_step3/convention_conflicts.md`, `CHANGES_step3.md`). Location and basis labels are unchanged. Scope κ against the old golden / the golden with K2-K3 (4 labels changed) / plus the 13 K1 labels settled from git (not yet accepted):

| Run | Scope κ old | K2/K3 | +K1 |
|---|---|---|---|
| Gemini v5 | 0.345 | 0.383 | 0.368 |
| Gemini v8 | 0.388 | 0.408 | 0.395 |
| Gemini v9 | 0.416 | 0.434 | 0.443 |
| DeepSeek v2 | 0.506 | 0.546 | 0.539 |
| DeepSeek v8 | 0.516 | 0.536 | 0.523 |
| DeepSeek average of v2 and v8 | 0.541 | 0.583 | 0.598 |

The K rules were settled after comparing the golden labels with DeepSeek, so the agreement of every model with the revised golden set is somewhat optimistic.

## Final: DeepSeek V4.1 Flash, 3 runs averaged on all three fields (2026-12-23)

Run 1 = `scope-v10_run1` (its trigger answers are from `split-v8-final`; v8 and v10 trigger prompts are identical); runs 2 and 3 = `trigger-v10_run2/3`, which copy scope from `scope-v10_run2/3` (`--only-trigger-with`) and make new trigger calls. Average: `runs/_avg3_all-v10` (`iterations/run_trigger_3x.sh`, output `iterations/trigger_3x_summary.txt`). All 267 events have 3 runs. Real cost of the two new trigger runs: $0.96 + $1.03. 32 workers per run (64 parallel calls) gave no rate-limit errors.

Compared against `golden_step3_final.csv`. Field κ = mean over all categories (`evaluate.py --min-pos 1`).

| Field | κ, 3 runs averaged | κ of the single runs |
|---|---|---|
| scope | **0.566** (accuracy 0.831) | 0.584, 0.547, 0.550 |
| trigger_location | **0.612** (mean over 6 categories) | 0.598, 0.621, 0.589 |
| trigger_basis | **0.743** (mean over all 12 categories) | 0.693, 0.710, 0.690 |

Confidence thresholds (3-run average): threshold (events to human, of 267).

| Target κ | Scope | Location | Basis |
|---|---|---|---|
| 0.70 | 0.635 (29) | 0.620 (79) | none needed (0) |
| 0.81 | 0.870 (61) | 0.805 (166) | 0.635 (124) |
| 0.85 | 0.885 (73) | 0.870 (195) | 0.705 (161) |
| 0.90 | 0.915 (122) | 0.905 (235) | 0.800 (193) |
