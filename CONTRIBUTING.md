# How to collaborate

Borrow the decomposition pattern from P vs NP collaborations: maintain a tree of questions, make outcomes explicit, and let different people work on different leaves. A question is not a claim of vulnerability.

## 1. Propose or split a question

Open one issue for one claim or uncertainty. Give it a stable ID, a parent if there is one, the exact distinction it would resolve, and which result would count against your hypothesis. Split it when separate models, environments, controls, or independent replications can be run in parallel. One child should specify one runnable comparison and an acceptance criterion. A parent stays open until the child evidence supports a synthesis; individual runs do not close it.

`Q0` and its `exp-0` are templates. Copy the [template](questions/Q0/question.md) and use the next unused research ID (`Q1`, `Q2`, …); start real experiments under each question at `exp-1`. Use `questions/Qn/question.md` for the detailed question and acceptance criteria. Put each bounded experiment in its own `questions/Qn/exp-x/` folder; runs with different models or independent replications can use separate folders. Record each experiment’s progress and results in its own `exp-x/report.md`. Keep the cross-experiment synthesis in `questions/Qn/conclusion.md`. Add the question to the [research index](index.md).

Before anyone reserves GPU time, record the model and revision, expected GPU or VRAM requirement, approximate runtime, and whether a CPU or smaller-model version can answer the same question. Use **unknown** for estimates not yet measured and update the task after a small dry run.

## 2. Claim a bounded task

Comment on the issue with the child ID, the model/configuration you can run, your estimated time, and the next update you expect to give. Maintainers confirm the claim and update the question row in the research index so two people do not accidentally run the same configuration. Independent replications are welcome and explicitly marked as such. If you need to pause, post what was completed and release the claim; another person can pick up the remainder.

Suggested issue states: `proposed`, `ready`, `claimed`, `in review`, `concluded`, or `inconclusive`. Run tasks on compute you control. This project does not give others remote access to contributor machines, share credentials, or dispatch code to them.

## 3. Submit and review evidence

Open a focused PR linked to the task. Include a short result, the pinned notebook source, and a completed execution readers can inspect without a GPU. Prefer a numbered Kaggle run or attach a frozen Colab notebook with visible outputs; see [EVIDENCE.md](EVIDENCE.md). Separate observations from interpretation. Review checks that the comparison answers the task, the controls are informative, and the evidence is independently checkable. A contrary result should be preserved, not averaged away or omitted.

A reviewer can accept a task result without accepting a broader research conclusion. For a parent question, write the synthesis in its `conclusion.md`, link the accepted evidence, state which configurations were covered, and identify the next test if the evidence is inconclusive. Update the same index row when the synthesis is reviewed. Credit contributors and replicators in the conclusion rather than scoring them on a leaderboard.
