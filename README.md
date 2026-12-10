# Replication package: how developers fix issues in LLM agent harnesses

Replication package for our study of how developers fix issues in the harnesses of LLM coding agents (work in progress).

## The idea

Coding agents such as Codex CLI, Gemini CLI, Cline and Qwen Code combine a large language model (LLM) with a **harness**: the code that builds prompts, exposes tools, parses the model's output and runs the agent loop.

The study has two goals:

1. **Understand** how developers fix issues in LLM agent harnesses.
2. **Recommend** solutions to developers who face similar problems, in a design-pattern style: *"for this kind of issue, these fix strategies have worked."*

A testing-strategy part completes the picture.

## Contents

| Folder | What it contains |
|---|---|
| [`001_data_crawling/`](001_data_crawling/) | Scripts that crawl the 9 agents' GitHub repositories and build the study population: 8,260 merged PRs that close an issue, merged on or before 2026-12-09 23:59:59 UTC. See its [README](001_data_crawling/README.md). |
| [`spec/`](spec/) | Study plans, e.g. the [taxonomy creation and automated labelling plan](spec/taxonomy-creation-and-automated-labelling-plan.md). |

More steps (taxonomy, labelling, analysis) will be added as the study progresses.

## Data

The population list is in git: [`001_data_crawling/data/population_prs.csv`](001_data_crawling/data/population_prs.csv), with per-repository counts in [`summary_by_repo.csv`](001_data_crawling/data/summary_by_repo.csv).

The full crawl (about 7.7 GB: PR and issue details, full diffs, timelines, repository clones) is not in git. To re-create it:

```bash
cd 001_data_crawling
python3 scripts/01_crawl_pr_links.py      # then steps 02-06, see 001_data_crawling/README.md
```

Requirements: Python 3.9+, `git`, and the GitHub CLI (`gh`) logged in. GitHub content changes over time (edits, deleted PRs and issues), so a new crawl can differ slightly from ours.

## Agents studied

Qwen Code, Gemini CLI, OpenHands, opencode, Goose, Kilo Code, Codex CLI, Cline, Crush.
