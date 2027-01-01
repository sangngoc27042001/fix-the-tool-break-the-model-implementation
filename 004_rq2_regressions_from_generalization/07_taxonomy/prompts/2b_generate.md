# Instruction

## Context
- **Goal**: Your goal is to cluster the input data into meaningful categories for the given use case, for **two fields at the same time**, and to assign each regression of the input data to one category of each field.
- **Data**: The input data will be a markdown table with summaries for a list of regressions, including the following columns:
  - **id**: regression id.
  - **what**: free-text summary of what users lose.
  - **why**: free-text summary of what B's change did that breaks the behaviour.
- **Batch**: this is the first batch. It has {{batch_size}} regressions.
- **Use case**: {{use_case}}

## Requirements
Apply these requirements to **each** of the two tables.

{{requirements}}

# Data
{{data_table}}

# Questions

## Q1. Please generate **two cluster tables** from the input data that meet the requirements: one for **what** (built from the column `what`) and one for **why** (built from the column `why`).
Tips
- Each table should be a **flat list** of categories. Sort them based on their semantic relatedness.
- There is no fixed number of categories. Create a category only if it fits more than one regression or describes something clearly different from all other categories.
- Be **specific** about each category. **Do not include vague categories** such as "Other", "General", "Unclear", "Miscellaneous" or "Undefined" in the cluster tables.
- Build the two tables independently: the categories of one field must come from the summaries of that field only.
- You can ignore low quality or ambiguous data points, for example summaries that say "not shown".

## Q2. Assign **every** regression of the input data to **exactly one** category of each table. Output one markdown table with the columns **id** (regression id), **what** (category id from your what table) and **why** (category id from your why table). If a regression fits no category of a field, write `none` for that field.

## Q3. Why did you cluster the data the way you did? Explain your reasoning **within {{explanation_length}} words**.

## Provide your answers between the tags: <what_table>your cluster table for what</what_table>, <why_table>your cluster table for why</why_table>, <assignment>your answer to Q2</assignment>, <explanation>explanation of your reasoning process within {{explanation_length}} words</explanation>.

# Output
