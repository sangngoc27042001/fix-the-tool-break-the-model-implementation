# Instruction

## Context
- **Goal**: Your goal is to cluster the input data into meaningful categories for the given use case, for **two fields at the same time**.
- **Data**: The input data will be a markdown table with summaries for a list of patch-generalization events, including the following columns:
  - **id**: event index.
  - **trigger_location**: free-text summary of the trigger location of the event.
  - **trigger_basis**: free-text summary of the trigger basis of the event.
- **Batch**: this is the first batch. It has {{batch_size}} events.
- **Use case**: {{use_case}}

## Requirements
Apply these requirements to **each** of the two tables.

{{requirements}}

# Data
{{data_table}}

# Questions

## Q1. Please generate **two cluster tables** from the input data that meet the requirements: one for **trigger_location** (built from the column `trigger_location`) and one for **trigger_basis** (built from the column `trigger_basis`).
Tips
- Each table should be a **flat list** of categories. Sort them based on their semantic relatedness.
- You can have *fewer than {{max_num_clusters}} categories* in a table, but **do not exceed the limit.**
- Be **specific** about each category. **Do not include vague categories** such as "Other", "General", "Unclear", "Miscellaneous" or "Undefined" in the cluster tables.
- Build the two tables independently: the categories of one field must come from the summaries of that field only.
- You can ignore low quality or ambiguous data points, for example summaries that say "not shown".

## Q2. Why did you cluster the data the way you did? Explain your reasoning **within {{explanation_length}} words**.

## Provide your answers between the tags: <location_table>your cluster table for trigger_location with no more than {{max_num_clusters}} categories</location_table>, <basis_table>your cluster table for trigger_basis with no more than {{max_num_clusters}} categories</basis_table>, <explanation>explanation of your reasoning process within {{explanation_length}} words</explanation>.

# Output
