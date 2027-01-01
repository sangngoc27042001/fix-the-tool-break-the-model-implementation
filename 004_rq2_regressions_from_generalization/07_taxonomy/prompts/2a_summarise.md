# Instruction

## Context
- **Goal**: Summarize the input text for the given use case.
- **Data**: Your input data is one regression. It contains the pull request B that generalizes a repair action, the earlier bug-fixing pull request A that introduced it, and B's diff (the code B changed). It also contains the regression: a short description of what users lose, and the preservation tests that show it, each with its input, the result before B (G−) and the result after B (G+).
- **Use case**: {{use_case}}

# Data
{{input_text}}

# Questions
## Q1. Provide a summary of the input text **in {{summary_length}} words or less for each of the two fields** for the use case.
Tips
- The summaries will represent the input data for clustering in the next step.
- Write a free-text description of each field in your own words. Do not choose from any list of categories.
- **what**: say in which situation the program now behaves differently, what it did before B (G−) and what it does after B (G+). Describe the situation in general terms (the kind of input, request, event or environment), not only the test's literal values. Say what kind of change it is to the outside: what is no longer done, done wrongly, done differently or done in addition. Take this from the tests' inputs and G− and G+ results.
- **why**: say which part of B's change causes the difference and how. Name the code B added, removed or changed that the regression's situation now reaches (the function, condition, default, helper or data), what B did to it, and why that change also applies to the regression's situation although B did not mean to change it. Take this from B's diff and the G+ results.
- Quote a short piece of the evidence (a few tokens in backticks) for each summary: for **what**, from a test's input or result; for **why**, from B's diff. Use your own words for the rest.
- Keep the two fields apart: **what** describes the effect seen from outside the changed code, **why** describes the code change. Do not repeat the effect in **why** or the code change in **what**.
- If several tests are given, they show the same regression: describe what they have in common.
- If B's diff does not show which part of B causes the difference, write "not shown" for **why**. Do not guess.
- Be concise and clear. Do not add phrases like "This is the summary of the data ..." or "Summarized text: ...".
- Within {{summary_length}} words, include the relevant information for the use case in the summary as much as possible.
- Do not include any line breaks in a summary.
- Provide your answer in **English** only.

## Q2. Do the tests show one broken behaviour? Answer `yes` or `no`. If `no`, say in one sentence which tests show a different behaviour.

## Q3. Explain how you wrote the summaries **in {{explanation_length}} words or less**.

## Provide your answers between the tags: <what>your answer to Q1 for what</what>, <why>your answer to Q1 for why</why>, <one_behaviour>your answer to Q2</one_behaviour>, <explanation>your answer to Q3</explanation>.

# Output
