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

Open a focused PR linked to the task. Include a short result, the pinned notebook source, and a completed execution readers can inspect without a GPU. At launch, only completed, numbered Kaggle runs count as execution evidence; see [EVIDENCE.md](EVIDENCE.md). Separate observations from interpretation. Review checks that the comparison answers the task, the controls are informative, and the evidence is independently checkable. A contrary result should be preserved, not averaged away or omitted.

A reviewer can accept a task result without accepting a broader research conclusion. For a parent question, write the synthesis in its `conclusion.md`, link the accepted evidence, state which configurations were covered, and identify the next test if the evidence is inconclusive. Update the same index row when the synthesis is reviewed. Credit contributors and replicators in the conclusion rather than scoring them on a leaderboard.


## Claims, independent verification, and corrections

**Claimant.** Every experiment conclusion must have exactly one named claimant who takes responsibility for the exact claim and run. Credit a public handle or display name with a link to a GitHub, X, or LinkedIn profile. The claimant must be the person making or explicitly endorsing the claim; do not assign claims or add profile links on another person's behalf without their agreement. Drafts with no conclusion can remain unclaimed.

**Independent verification.** Anyone can replicate an accepted report and open a PR with their own completed, numbered Kaggle run. Show the run's source revision, controls, model/settings, and whether the evidence supports the same claim. When the result independently agrees for the claimed scope, list the verifier’s public profile and a direct link to the exact completed Kaggle Notebook version they ran together under **Verifiers**. A link to the notebook’s latest version, a PR alone, or the claimant’s notebook is not a substitute. An ordinary code or evidence review is not replication. The active report lists **at most two verifiers**; additional accepted replications still belong in linked evidence and PR history.

**Conflicting evidence and replacement.** Open a PR with the conflicting Kaggle run and a short explanation of what changed or why the previous conclusion no longer follows. Include proposed updates to `report.md` and the related notebook/code if needed. Maintainers distinguish a real contradiction from a different configuration or an inconclusive run. If a conflicting result overturns the conclusion, merge the corrected report and code together and make the successful challenger the new **Claimant**. Remove the previous claimant from that role. For an honest oversight, move the previous claimant to **Contributors**; for confirmed fabrication, remove all of their attribution from the affected report and record the decision in the integrity log. Remove all **Verifiers** of the overturned conclusion from the active report without moving them to Contributors. The verifier list starts empty for the replacement claim; any verifier credit requires a new, independent run supporting that claim. Preserve the prior record in Git history and cite the correction PR. If the evidence remains mixed, preserve both runs and narrow the claim or mark it inconclusive.

**Research integrity.** A discrepancy, bug, or failed replication is not fabrication. When maintainers confirm fabrication, they remove the affected attribution from the active report and record the finding and correction in the [integrity log](INTEGRITY.md). Maintainers review the evidence, give the affected person a chance to respond, and record the decision; do not publish unverified allegations.
