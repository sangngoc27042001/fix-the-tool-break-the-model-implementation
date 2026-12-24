# Instruction

## Context
- **Goal**: Summarize the input text for the given use case.
- **Data**: Your input data is one patch-generalization event: the pull request B that generalizes a repair action, the earlier bug-fixing pull request A that introduced it, and the code of the function(s) where the repair action is decided, before B (G−) and after B (G+).
- **Use case**: The data is a patch-generalization event from an open-source LLM coding-agent project: a pull request B generalized a repair action that an earlier bug-fixing pull request A had introduced. The repair action is what the program does to recover (retry, filter, normalize, fall back, and so on). The trigger condition is the code rule that decides when the repair action runs.

We want to describe the trigger condition in the code after B (G+) along two fields:

1. **trigger_location**: where in the code the decision that makes the repair action run is made.
2. **trigger_basis**: which information that decision uses.

One event can have more than one location and more than one basis. The goal is a set of categories for each field that can be used to label new events.

# Data
{{input_text}}

# Questions
## Q1. Provide a summary of the input text **in 40 words or less for each of the two fields** for the use case.
Tips
- The summaries will represent the input data for clustering in the next step.
- Write a free-text description of each field in your own words. Do not choose from any list of categories.
- **trigger_location**: say where the decision that makes the repair action run is made, in the code after B (G+).
- **trigger_basis**: say which information that decision uses, in the code after B (G+).
- Quote the short piece of the trigger condition from the code (a few tokens in backticks) that supports each summary, and use your words for the rest. If one field has more than one answer, describe all of them.
- If the trigger condition is not in the code shown, write "not shown" for that field. Do not guess.
- Be concise and clear. Do not add phrases like "This is the summary of the data ..." or "Summarized text: ...".
- Within 40 words, include the relevant information for the use case in the summary as much as possible.
- Do not include any line breaks in a summary.
- Provide your answer in **English** only.

## Q2. Explain how you wrote the summaries **in 30 words or less**.

## Provide your answers between the tags: <trigger_location>your answer to Q1 for trigger_location</trigger_location>, <trigger_basis>your answer to Q1 for trigger_basis</trigger_basis>, <explanation>your answer to Q2</explanation>.

# Output
