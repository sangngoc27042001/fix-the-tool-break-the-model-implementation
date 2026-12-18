# 002 generalization candidates: pipeline (run in order)
1. `01_find_inside_pairs.py`: A->B pairs among the 8,260 PRs by rewritten lines -> `data/inside_rewrite_pairs.csv`
2. `02_find_outside_pairs.py`: B PRs outside the 8,260, from git first-parent history -> `data/outside_rewrite_pairs.csv`
3. `03_build_b_rows.py [MAXLINES=1000]`: one row per B with its candidate A's -> `data/b_rows.json` (copy it to `runs/<run>/input/`)
4. `04_screen_b_rows.py --run runs/<run>`: LLM screening -> `screen/`
5. `05_code_scope.py --run runs/<run>`: LLM scope coding on yes/maybe -> `coding/`
`status.py <progress.json> [--watch]`: progress bar. `lib_prs.py`: shared helpers. Needs `OPENAI_API_KEY` and the vLLM tunnel on localhost:8000.
