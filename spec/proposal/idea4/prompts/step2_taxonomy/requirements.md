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
- Each table has **no more than {{max_num_clusters}}** categories.
- Output tables in **English** only.

### Quality
- **No overlap or contradiction** among the categories of one field. Two categories must not describe the same thing.
- A field is **multi-label**: one event can fit several categories of the same field. The categories describe different things, but an event may belong to more than one of them.
- **Name** is a concise and clear label for the category. Use only phrases that are specific to each category and avoid those that are common to all categories.
- **Description** differentiates one category from another.
- **Name** and **description** can **accurately** and **consistently** classify new data points **without ambiguity**.
- **Name** and **description** are *consistent with each other*.
- Output categories match the data as closely as possible, without missing important categories or adding unnecessary ones.
- Output categories serve the given use case well.
- Output categories should be specific and meaningful. Do not invent categories that are not in the data.
- The categories come from the data only. Do not use any list of categories from outside this prompt.
