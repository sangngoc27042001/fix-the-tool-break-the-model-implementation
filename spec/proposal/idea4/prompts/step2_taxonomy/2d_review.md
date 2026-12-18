# Instruction

## Context
- **Goal**: Your goal is to review the two given reference tables based on the requirements and the specified use case, then update the tables if needed.
  - You will be given two reference cluster tables, built on existing data. The tables will be used to classify new data points.
  - You will compare each reference table with the given requirements, output a rating score of its quality, suggest potential edits, and update the table if needed.
- **Reference cluster tables**: one table for **trigger_location** and one for **trigger_basis**, each a markdown table with each row as a category, with the following columns:
  - **id**: category index.
  - **name**: category name.
  - **description**: category description used to classify data points.
  - **count**: number of events from all batches that fit the category.
- **Use case**: {{use_case}}

## Requirements
Apply these requirements to **each** of the two tables.

{{requirements}}

# Reference cluster table: trigger_location
{{location_table}}

# Reference cluster table: trigger_basis
{{basis_table}}

# Questions

## Q1: Review the given reference tables and provide a rating score for **each table**. The rating score should be an integer between 0 and 100, higher rating score means better quality. You should consider the following factors when rating a reference cluster table:
- **Intrinsic quality**:
  - 1) if the cluster table meets the *Requirements* section, with clear and consistent category names and descriptions, and no overlap or contradiction among the categories;
  - 2) if the categories in the cluster table are relevant to the given use case;
  - 3) if the cluster table includes any vague categories such as "Other", "General", "Unclear", "Miscellaneous" or "Undefined";
  - 4) if a category has a very low `count`, so that it is probably not worth keeping as its own category.

## Q2: Explain your rating scores in Q1 **within {{explanation_length}} words**.

## Q3: Based on your review, decide if you need to edit each reference table to improve its quality. If yes, suggest potential edits **within {{suggestion_length}} words**. If no, please output "N/A".
Tips:
- You can edit the category name or description, or remove a category. You can also merge or add new categories if needed. Your edits should meet the *Requirements* section.
- Each table should be a **flat list** of categories. Sort them based on their semantic relatedness.
- You can have *fewer than {{max_num_clusters}} categories* in a table, but **do not exceed the limit.**
- Be **specific** about each category. **Do not include vague categories** such as "Other", "General", "Unclear", "Miscellaneous" or "Undefined" in the cluster tables.

## Q4: If you decide to edit a reference table, please provide your updated table. If you decide not to edit it, please output the original table. Keep the columns **id**, **name**, **description** and **count**. For a merged category, add the counts of the merged categories.

## Provide your answers between the tags: <rating>{"trigger_location": <0-100>, "trigger_basis": <0-100>}</rating>, <explanation>your answer to Q2</explanation>, <edits>your answer to Q3</edits>, <location_table>your table for trigger_location</location_table>, <basis_table>your table for trigger_basis</basis_table>.

# Output
