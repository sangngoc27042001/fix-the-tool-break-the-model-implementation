### Format
- Output one **markdown table per field**, with each row as a category, with the following columns:
  - **id**: category index starting from 1 in an incremental manner.
  - **name**: category name, **within {{cluster_name_length}} words**. It can be either a *verb phrase* or a *noun phrase*, whichever is more appropriate.
  - **description**: category description, **within {{cluster_description_length}} words**.
  Example of one table:
  ```markdown
  |id|name|description|
  |-|-|-|
  |category id|category name|category description|
  ```
- There is **no fixed limit** on the number of categories. Use as many as the data needs, and no more: merge categories that cannot be told apart reliably, and split a category only when its parts differ in a way that matters for the use case.
- Output tables in **English** only.

### Quality
- **No overlap or contradiction** among the categories of one field. Two categories must not describe the same thing.
- A field is **single-label**: each regression belongs to **exactly one** category of each field. The categories of one field must therefore be mutually exclusive, and together they should cover the data.
- **Name** is a concise and clear label for the category. Use only phrases that are specific to each category and avoid those that are common to all categories.
- **Description** differentiates one category from another, and says what decides membership when a regression could seem to fit two categories.
- **Name** and **description** can **accurately** and **consistently** classify new data points **without ambiguity**.
- **Name** and **description** are *consistent with each other*.
- Output categories match the data as closely as possible, without missing important categories or adding unnecessary ones.
- Output categories serve the given use case well.
- Output categories should be specific and meaningful. Do not invent categories that are not in the data.
- The categories come from the data only. Do not use any list of categories from outside this prompt.
- Keep the two fields apart: categories of **what** describe effects users observe, never code changes; categories of **why** describe what B's change did in the code, never the effects on users.
