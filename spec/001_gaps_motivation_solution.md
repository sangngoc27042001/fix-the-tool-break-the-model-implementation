# Gaps, motivation and solution

## Gaps

Gap types follow Miles [1].

**Knowledge gap.** Empirical studies of production coding agents describe what breaks: symptoms, root causes and affected components [2][3]. They do not describe how maintainers resolve these bugs through issue-closing PRs.

**Population/setting gap.** The one study of fix patterns in LLM agents, SelfHeal [4], draws on Stack Overflow, HuggingFace forum and GitHub issue posts, plus 129 commits. These come mostly from agent-framework users, not from the PRs that close issues in production coding-agent repositories. Work on bug-fixing PRs in the age of AI [5] studies PRs *written by* agents, not fixes *to* coding agents.

**Methodological gap.** Prior work on bugs and fixes in coding agents and LLM agents has three limits in how it gathers and analyses evidence:

- *Unit of evidence.* SelfHeal [4] identifies fixes mainly from verified answers and replies on Stack Overflow and HuggingFace forums, plus issue text. Such an answer records what someone advised, not what a maintainer merged.
- *Reports instead of patches.* The coding-agent bug studies [2][3] analyse issue descriptions and discussions, including fixes proposed by users and implemented by developers, but not the code change itself. They cannot show what the patch did.
- *Bugs and fixes in isolation.* SelfHeal [4] does not link its fix patterns to the issues' root causes. It uses the patterns to build a repair agent. No study pairs a fix taxonomy with a root-cause taxonomy for the same issue.

We argue this leaves room for a design that analyses the merged patch and its issue together. (To verify: [2] and [3] against their full text, and SelfHeal's results for any root-cause linkage.)

## Motivation

The motivation has two parts.

1. **Understand.** How do developers fix issues in coding-agent products? We lack a systematic account of the approaches maintainers take, and of how those approaches relate to the root cause of the issue.
2. **Recommend.** We want to give developers a lookup catalogue: for a given kind of issue, which fix strategies maintainers have used, with example PRs. Prior work suggests that approach-level information matters. Developers want context alongside a fix and distrust unexplained patches [6][7]. Strategy guidance improves AI-assisted debugging [8]. Maintainers reject agentic fix PRs partly because the chosen solution is unsuitable [5]. Catalogues of recurring solutions already exist for building coding-agent harnesses [9], but none exists for fixing them. That such a catalogue leads to better fixing decisions is our hypothesis to motivate this study, not an established finding.

## Our solution

We build a fix taxonomy bottom-up, as earlier studies did for other domains [12] and as SelfHeal did in part [4]. We apply it to a new object: the merged PRs that fix linked issues in coding-agent products. Because our unit of evidence is the PR together with its issue, this addresses the methodological gap above. We target a strategy-level granularity (the approach taken to resolve an issue, not the atomic edit) and scale the process with LLM-assisted generation [10]. We say "fix strategies", not "fix patterns", because "fix patterns" already means atomic edits in the program repair literature and in [4].

Concretely:

- We build a fix-strategy taxonomy bottom-up from [~2,000 sampled of the 8,260] issue-closing PRs using LLM-assisted taxonomy generation [10], with author review of the final categories.
- We label every PR with a three-model joint annotation pipeline [11].
- We link each PR to its issue's root cause, labelled with the existing taxonomy [2].

This gives two outputs:

- **Descriptive:** the distribution of fix strategies and their association with root causes, answering how developers fix issues in coding-agent products.
- **Prescriptive:** a catalogue that maps each root-cause category to the fix strategies observed for it, with example PRs. A developer facing a similar issue can look up which strategies have been used for it.

**Limit to state in the paper.** A strategy in a merged, issue-closing PR is evidence that it was *used*, not that it *worked*. Say "have been used" unless a validation step (e.g., checking for reverts or reopened issues) is added.

**Open point.** Why strategy-level granularity is more useful than atomic patterns is a hypothesis. The best support from our own data would be atomic labels that fail to separate different strategies.

## Reference

1. D. A. Miles, "A Taxonomy of Research Gaps: Identifying and Defining the Seven Research Gaps," Doctoral Student Workshop, Dallas, 2017.
2. R. Zhang et al., "Engineering Pitfalls in AI Coding Tools: An Empirical Study of Bugs in Claude Code, Codex, and Gemini CLI," arXiv, 2026.
3. J. Chen et al., "Understanding Agent-Reactive Bugs at the Model-Harness Boundary," arXiv, 2026.
4. N. Islam, M. A. Raza, M. Wardat, "SelfHeal: Empirical Fix Pattern Analysis and Bug Repair in LLM Agents," EASE 2026 (arXiv:2604.17699).
5. R. Domingues, F. Castor, F. Madeiral, "Bug-Fixing in the Age of AI: Human vs. Agentic Pull Requests," MSR 2026. DOI 10.1145/3793302.3793570.
6. E. Winter et al., "How do Developers Really Feel About Bug Fixing? Directions for Automatic Program Repair," IEEE TSE, 2023. DOI 10.1109/TSE.2022.3194188.
7. Y. Noller et al., "Trust Enhancement Issues in Program Repair," ICSE 2022. DOI 10.1145/3510003.3510040.
8. Y. Bajpai et al., "Let's Fix this Together: Conversational Debugging with GitHub Copilot," VL/HCC 2024. DOI 10.1109/VL/HCC60511.2024.00011.
9. P. Barbaste et al., "Harness Engineering: Anatomy, Architecture, and Evolution of Coding Agents," arXiv, 2026.
10. M. Wan et al., "TnT-LLM: Text Mining at Scale with Large Language Models," arXiv, 2024.
11. J. Huang et al., "Enhancing Review Classification via LLM-Based Data Annotation and Multi-Perspective Feature Representation Learning," 2024.
12. Y. Lou et al., "Understanding build issue resolution in practice: Symptoms and fix patterns," ESEC/FSE 2020. DOI 10.1145/3368089.3409760.

**To verify before citing:** author lists and venues of [2], [3], [9] and [11] (I only have Zotero collection metadata), and the full text of [5] (I read only the abstract, including its "solution suitability" finding).
