# Instruction

## Context
- **Goal**: Your goal is to cluster the input data into meaningful categories for the given use case, for **two fields at the same time**, and to assign each regression to one category of each field.
- **Data**: The input data will be a markdown table with summaries for **all** {{n_regressions}} regressions of the study, including the following columns:
  - **id**: regression id.
  - **what**: free-text summary of what users lose.
  - **why**: free-text summary of what B's change did that breaks the behaviour.
- **Use case**: {{use_case}}

## Requirements
Apply these requirements to **each** of the two tables.

{{requirements}}

# Data
{{data_table}}

# Questions

## Q1. Read all the summaries first. Then generate **two cluster tables** that meet the requirements: one for **what** (built from the column `what`) and one for **why** (built from the column `why`).
Tips
- Each table should be a **flat list** of categories. Sort them based on their semantic relatedness.
- There is no fixed number of categories. Create a category only if it fits more than one regression or describes something clearly different from all other categories.
- Be **specific** about each category. **Do not include vague categories** such as "Other", "General", "Unclear", "Miscellaneous" or "Undefined" in the cluster tables.
- Build the two tables independently: the categories of one field must come from the summaries of that field only.
- You can ignore low quality or ambiguous data points, for example summaries that say "not shown".
- Every table has the columns **id**, **name**, **description** and **count** (the number of regressions you assign to the category in Q2).

## Q2. Assign **every** regression to **exactly one** category of each table. Output one markdown table with the columns **id** (regression id), **what** (category id from your what table) and **why** (category id from your why table). If a regression fits no category of a field, write `none` for that field. The table has {{n_regressions}} rows, and the counts of each cluster table plus the regressions marked `none` sum to {{n_regressions}}.

## Q3. Review your two tables against the requirements before you answer: check that the categories of each field are mutually exclusive, that no category is vague, that very small categories are worth keeping, and that very large categories do not hide differences that matter for the use case. Revise the tables and the assignment if needed. Then explain your clustering **within {{explanation_length}} words**.

## Provide your answers between the tags: <what_table>your cluster table for what</what_table>, <why_table>your cluster table for why</why_table>, <assignment>your answer to Q2</assignment>, <explanation>your answer to Q3</explanation>.

# Output
