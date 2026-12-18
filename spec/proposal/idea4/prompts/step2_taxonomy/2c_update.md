# Instruction

## Context
- **Goal**: Your goal is to review the two reference tables against the input data for the specified use case, then update the reference tables if needed.
  - You will be given two reference cluster tables, built on the batches seen so far. The tables will be used to classify new data points.
  - You will compare the input data with each reference table, output a rating score of its quality, suggest potential edits, and update the table if needed.
- **Reference cluster tables**: one table for **trigger_location** and one for **trigger_basis**, each a markdown table with each row as a category, with the following columns:
  - **id**: category index.
  - **name**: category name.
  - **description**: category description used to classify data points.
  - **count**: number of events from the earlier batches that fit the category.
- **Data**: The input data will be a markdown table with summaries for the events of the current batch, including the following columns:
  - **id**: event index.
  - **trigger_location**: free-text summary of the trigger location of the event.
  - **trigger_basis**: free-text summary of the trigger basis of the event.
- **Batch**: this is batch {{batch_index}}. It has {{batch_size}} events. The earlier batches had {{samples_seen}} events in total.
- **Use case**: {{use_case}}

## Requirements
Apply these requirements to **each** of the two tables.

{{requirements}}

# Reference cluster table: trigger_location
{{location_table}}

# Reference cluster table: trigger_basis
{{basis_table}}

# Data
{{data_table}}

# Questions

## Q1: Review the given reference tables and the input data and provide a rating score for **each table**. The rating score should be an integer between 0 and 100, higher rating score means better quality. You should consider the following factors when rating a reference cluster table:
- **Intrinsic quality**:
  - 1) if the cluster table meets the *Requirements* section, with clear and consistent category names and descriptions, and no overlap or contradiction among the categories;
  - 2) if the categories in the cluster table are relevant to the given use case;
  - 3) if the cluster table includes any vague categories such as "Other", "General", "Unclear", "Miscellaneous" or "Undefined".
- **Extrinsic quality**:
  - 1) if the cluster table can accurately and consistently classify the input data without ambiguity;
  - 2) if there are missing categories in the cluster table but appear in the input data;
  - 3) if there are unnecessary categories in the cluster table that do not appear in the input data of this batch or in the earlier batches (use the `count` column for the earlier batches).

## Q2: Explain your rating scores in Q1 **within {{explanation_length}} words**.

## Q3: Based on your review, decide if you need to edit each reference table to improve its quality. If yes, suggest potential edits **within {{suggestion_length}} words**. If no, please output "N/A".
Tips:
- You can edit the category name or description, or remove a category. You can also merge or add new categories if needed. Your edits should meet the *Requirements* section.
- A category that is supported by many events (a high `count`) needs a stronger reason to be removed or merged than a category that only one event supports.
- Each table should be a **flat list** of categories. Sort them based on their semantic relatedness.
- You can have *fewer than {{max_num_clusters}} categories* in a table, but **do not exceed the limit.**
- Be **specific** about each category. **Do not include vague categories** such as "Other", "General", "Unclear", "Miscellaneous" or "Undefined" in the cluster tables.
- You can ignore low quality or ambiguous data points.

## Q4: If you decide to edit a reference table, please provide your updated table. If you decide not to edit it, please output the original table. Every output table has these columns:
- **id**, **name** and **description**, as in the reference table.
- **from_ids**: the ids of the reference categories that this row replaces, separated by commas. A category that you keep as it is has its own id. A category that merges two reference categories has both ids. A new category has an empty value.
- **batch_count**: the number of events in the **current batch** that fit this category. One event can fit several categories of the same field, so the counts of one table can sum to more than {{batch_size}}.

## Q5: For each field, give the number of events in the current batch that fit **none** of the categories of your output table.

## Provide your answers between the tags: <rating>{"trigger_location": <0-100>, "trigger_basis": <0-100>}</rating>, <explanation>your answer to Q2</explanation>, <edits>your answer to Q3</edits>, <location_table>your table for trigger_location</location_table>, <basis_table>your table for trigger_basis</basis_table>, <uncovered>{"trigger_location": <number>, "trigger_basis": <number>}</uncovered>.

# Output
