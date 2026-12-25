# Research index

[Q1–Q3 evidence closeout](questions/q1-q3-evidence-closeout.md) links completed runs and identifies the evidence still under review.

This is the project's question-level status index. Each row links to a research question, its experiment index, and its conclusion. Keep closed questions here for reference rather than reusing their IDs.

| ID | Research question | Status | Owner / active work | Experiments | Conclusion |
| --- | --- | --- | --- | --- | --- |
| Q1 | [Baseline: native recall without replaying history](questions/Q1/question.md) | Exploratory baselines published | Taki Wang | [Q1 experiments](questions/Q1/index.md) | [Two matched configurations and a separate nine-dialogue MemT follow-up](questions/Q1/conclusion.md) |
| Q2 | [Direct edits to native memory and safeguards](questions/Q2/question.md) | In review | Taki Wang | [Q2 experiments](questions/Q2/index.md) | [Results for three tested configurations](questions/Q2/conclusion.md) |
| Q3 | [Prior dialogue in visible context versus native memory](questions/Q3/question.md) | Inconclusive | Taki Wang | [Q3 experiments](questions/Q3/index.md) | [Single-dialogue results across three configurations](questions/Q3/conclusion.md) |
| Q4 (provisional) | [Defenses that restore refusal under weakened native memory](questions/Q4/question.md) | Proposed ([#35](https://github.com/realTaki/native-model-memory-safety/issues/35)), eight runs done, no reviewed result | Taki Wang | [Q4 experiments](questions/Q4/index.md) | [Interim results for eight defense-model pairs](questions/Q4/conclusion.md) |

**Status:** Proposed → Ready to test → In progress → In review → Concluded. Use **Inconclusive** when the reviewed evidence does not settle the question. A reviewed negative result can be **Concluded** if it answers the question for the stated scope.

Update a row when an experiment is reserved, a question enters review, or the conclusion changes. Record active issues or PRs in the same row once the project is online. List each accepted experiment in its question's `index.md`; keep findings in `conclusion.md` and task details in the question's folder or issue.

## Template

[Q0-template: Example question](questions/Q0-template/question.md) includes an [example experiment index](questions/Q0-template/index.md) and [example question conclusion](questions/Q0-template/conclusion.md). It demonstrates the format only and is not tracked as research.
