# Instruction

## Context
- **Goal**: Your goal is to review the two reference tables against the input data for the specified use case, update the reference tables if needed, and assign each regression of the input data to one category of each field.
  - You will be given two reference cluster tables, built on the batches seen so far. The tables will be used to classify new data points.
  - You will compare the input data with each reference table, output a rating score of its quality, suggest potential edits, update the table if needed, and assign the regressions of the current batch.
- **Reference cluster tables**: one table for **what** and one for **why**, each a markdown table with each row as a category, with the following columns:
  - **id**: category index.
  - **name**: category name.
  - **description**: category description used to classify data points.
  - **count**: number of regressions from the earlier batches that fit the category.
- **Data**: The input data will be a markdown table with summaries for the regressions of the current batch, including the following columns:
  - **id**: regression id.
  - **what**: free-text summary of what users lose.
  - **why**: free-text summary of what B's change did that breaks the behaviour.
- **Batch**: this is batch {{batch_index}}. It has {{batch_size}} regressions. The earlier batches had {{samples_seen}} regressions in total.
- **Use case**: {{use_case}}

## Requirements
Apply these requirements to **each** of the two tables.

{{requirements}}

# Reference cluster table: what
{{what_table}}

# Reference cluster table: why
{{why_table}}

# Data
{{data_table}}

# Questions

## Q1: Review the given reference tables and the input data and provide a rating score for **each table**. The rating score should be an integer between 0 and 100, higher rating score means better quality. You should consider the following factors when rating a reference cluster table:
- **Intrinsic quality**:
  - 1) if the cluster table meets the *Requirements* section, with clear and consistent category names and descriptions, and no overlap or contradiction among the categories;
  - 2) if the categories in the cluster table are relevant to the given use case;
  - 3) if the cluster table includes any vague categories such as "Other", "General", "Unclear", "Miscellaneous" or "Undefined".
- **Extrinsic quality**:
  - 1) if the cluster table can accurately and consistently classify the input data without ambiguity, with exactly one category per regression;
  - 2) if there are missing categories in the cluster table but appear in the input data;
  - 3) if there are unnecessary categories in the cluster table that do not appear in the input data of this batch or in the earlier batches (use the `count` column for the earlier batches).

## Q2: Explain your rating scores in Q1 **within {{explanation_length}} words**.

## Q3: Based on your review, decide if you need to edit each reference table to improve its quality. If yes, suggest potential edits **within {{suggestion_length}} words**. If no, please output "N/A".
Tips:
- You can edit the category name or description, or remove a category. You can also merge, split or add new categories if needed. Your edits should meet the *Requirements* section.
- There is no fixed number of categories. Add a category only if it fits more than one regression or describes something clearly different from all other categories.
- A category that is supported by many regressions (a high `count`) needs a stronger reason to be removed or merged than a category that only one regression supports.
- Each table should be a **flat list** of categories. Sort them based on their semantic relatedness.
- Be **specific** about each category. **Do not include vague categories** such as "Other", "General", "Unclear", "Miscellaneous" or "Undefined" in the cluster tables.
- You can ignore low quality or ambiguous data points.

## Q4: If you decide to edit a reference table, please provide your updated table. If you decide not to edit it, please output the original table. Every output table has these columns:
- **id**, **name** and **description**, as in the reference table.
- **from_ids**: the ids of the reference categories that this row replaces, separated by commas. A category that you keep as it is has its own id. A category that merges two reference categories has both ids. A category split from a reference category has that category's id (so several rows can share it). A new category has an empty value.
- **batch_count**: the number of regressions in the **current batch** assigned to this category in Q5. Each regression has exactly one category per field, so the counts of one table plus the regressions marked `none` sum to {{batch_size}}.

## Q5: Assign **every** regression of the current batch to **exactly one** category of each of your output tables. Output one markdown table with the columns **id** (regression id), **what** (category id from your what table) and **why** (category id from your why table). If a regression fits no category of a field, write `none` for that field.

## Provide your answers between the tags: <rating>{"what": <0-100>, "why": <0-100>}</rating>, <explanation>your answer to Q2</explanation>, <edits>your answer to Q3</edits>, <what_table>your table for what</what_table>, <why_table>your table for why</why_table>, <assignment>your answer to Q5</assignment>.

# Output
