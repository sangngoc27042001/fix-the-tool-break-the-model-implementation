# Instruction

## Context
- **Goal**: Summarize the input text for the given use case.
- **Data**: Your input data is one patch-generalization event: the pull request B that generalizes a repair action, the earlier bug-fixing pull request A that introduced it, and the code of the function(s) where the repair action is decided, before B (G−) and after B (G+).
- **Use case**: {{use_case}}

# Data
{{input_text}}

# Questions
## Q1. Provide a summary of the input text **in {{summary_length}} words or less for each of the two fields** for the use case.
Tips
- The summaries will represent the input data for clustering in the next step.
- Write a free-text description of each field in your own words. Do not choose from any list of categories.
- **trigger_location**: say where the decision that makes the repair action run is made, in the code after B (G+), relative to the code that performs the repair action: name the function or piece of code that holds the decision and the one that performs the action, and how they relate.
- **trigger_basis**: say which information that decision uses, in the code after B (G+).
- Quote the short piece of the trigger condition from the code (a few tokens in backticks) that supports each summary, and use your words for the rest. If one field has more than one answer, describe all of them.
- If the trigger condition is not in the code shown, write "not shown" for that field. Do not guess.
- Be concise and clear. Do not add phrases like "This is the summary of the data ..." or "Summarized text: ...".
- Within {{summary_length}} words, include the relevant information for the use case in the summary as much as possible.
- Do not include any line breaks in a summary.
- Provide your answer in **English** only.

## Q2. Explain how you wrote the summaries **in {{explanation_length}} words or less**.

## Provide your answers between the tags: <trigger_location>your answer to Q1 for trigger_location</trigger_location>, <trigger_basis>your answer to Q1 for trigger_basis</trigger_basis>, <explanation>your answer to Q2</explanation>.

# Output
