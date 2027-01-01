# Instruction

## Context
- **Goal**: Your goal is to review the two given reference tables based on the requirements and the specified use case, then update the tables if needed.
  - You will be given two reference cluster tables, built on existing data. The tables will be used to classify new data points.
  - You will compare each reference table with the given requirements, output a rating score of its quality, suggest potential edits, and update the table if needed.
- **Reference cluster tables**: one table for **what** and one for **why**, each a markdown table with each row as a category, with the following columns:
  - **id**: category index.
  - **name**: category name.
  - **description**: category description used to classify data points.
  - **count**: number of regressions from all batches assigned to the category. Each regression is assigned to exactly one category per field.
- **Use case**: {{use_case}}

## Requirements
Apply these requirements to **each** of the two tables.

{{requirements}}

# Reference cluster table: what
{{what_table}}

# Reference cluster table: why
{{why_table}}

# Questions

## Q1: Review the given reference tables and provide a rating score for **each table**. The rating score should be an integer between 0 and 100, higher rating score means better quality. You should consider the following factors when rating a reference cluster table:
- **Intrinsic quality**:
  - 1) if the cluster table meets the *Requirements* section, with clear and consistent category names and descriptions, and no overlap or contradiction among the categories;
  - 2) if the categories are mutually exclusive, so that each regression fits exactly one of them;
  - 3) if the categories in the cluster table are relevant to the given use case;
  - 4) if the cluster table includes any vague categories such as "Other", "General", "Unclear", "Miscellaneous" or "Undefined";
  - 5) if a category has a very low `count`, so that it is probably not worth keeping as its own category;
  - 6) if a category has a very high `count` and covers regressions that differ in a way that matters for the use case, so that it should be split.

## Q2: Explain your rating scores in Q1 **within {{explanation_length}} words**.

## Q3: Based on your review, decide if you need to edit each reference table to improve its quality. If yes, suggest potential edits **within {{suggestion_length}} words**. If no, please output "N/A".
Tips:
- You can edit the category name or description, or remove a category. You can also merge or split categories if needed. Your edits should meet the *Requirements* section.
- There is no fixed number of categories.
- Each table should be a **flat list** of categories. Sort them based on their semantic relatedness.
- Be **specific** about each category. **Do not include vague categories** such as "Other", "General", "Unclear", "Miscellaneous" or "Undefined" in the cluster tables.

## Q4: If you decide to edit a reference table, please provide your updated table. If you decide not to edit it, please output the original table. Every output table has these columns:
- **id**, **name** and **description**, as in the reference table.
- **from_ids**: the ids of the reference categories that this row replaces, separated by commas. A category that you keep as it is has its own id. A category that merges two reference categories has both ids. A category split from a reference category has that category's id (so several rows can share it).
- **count**: for a kept category, its count; for a merged category, the sum of the merged counts; for a split category, your estimate, marked with `~`.

## Provide your answers between the tags: <rating>{"what": <0-100>, "why": <0-100>}</rating>, <explanation>your answer to Q2</explanation>, <edits>your answer to Q3</edits>, <what_table>your table for what</what_table>, <why_table>your table for why</why_table>.

# Output
