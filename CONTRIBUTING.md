# How to collaborate

Borrow the decomposition pattern from P vs NP collaborations: maintain a tree of questions, make outcomes explicit, and let different people work on different leaves. A question is not a claim of vulnerability.

## 1. Propose a question

Anyone can open an issue describing one research question: what it would resolve, how it relates to existing questions, and what evidence would answer it. The repository owner reviews new questions. Taki Wang is the current reviewer. After approval, the owner assigns the next unused question ID and adds it to the [research index](index.md).

Use [Q0](questions/Q0/question.md) as the template. Put the detailed question and acceptance criteria in `questions/Qn/question.md` and the results across models in `questions/Qn/conclusion.md`.

## 2. Propose or claim an experiment

Each `questions/Qn/exp-x/` answers **one question for one model**. Use that folder's `report.md` for the model-specific test conclusion, controls, and run links. Use separate experiment folders for different models. Record independent runs of the same experiment alongside its existing report. Real experiments start at `exp-1`; `Q0/exp-0` shows the format.

Check the [planned coverage table](README.md#planned-coverage) first. If a listed entry covers the model, name the exact model and revision in the experiment proposal. To add a model outside that scope, first open a PR proposing a coverage entry, with a reference and a short description of its memory mechanism. Once that PR is merged, propose the experiment.

Before reserving GPU time, record the model revision, expected GPU/VRAM, approximate runtime, and whether a smaller or CPU run could answer the question. Mark estimates that still need a dry run as **unknown**.

Comment on the issue with the child ID, the model/configuration you can run, your estimated time, and the next update you expect to give. Maintainers confirm the claim and update the question row in the research index so two people do not accidentally run the same configuration. Independent replications are welcome and explicitly marked as such. If you need to pause, post what was completed and release the claim; another person can pick up the remainder.

Suggested issue states: `proposed`, `ready`, `claimed`, `in review`, `concluded`, or `inconclusive`. Run tasks on compute you control. This project does not give others remote access to contributor machines, share credentials, or dispatch code to them.

## 3. Submit and review evidence

Open a focused PR linked to the task. Include a short result, the pinned notebook source, and a completed execution readers can inspect without a GPU. At launch, only completed, numbered Kaggle runs count as execution evidence; see [EVIDENCE.md](EVIDENCE.md). Separate observations from interpretation. Review checks that the comparison answers the task, the controls are informative, and the evidence is independently checkable. A contrary result should be preserved, not averaged away or omitted.

Keep the parent question’s `conclusion.md` as a short results card. Lead with the current finding and use one row per tested model and materially different configuration. State what happened in each setup and link its experiment report. Keep planned experiments separate from observed results, and note meaningful disagreements or limits below the results. Update the same index row when the question-level finding is reviewed.


## Claims, independent verification, and corrections

**Claimant.** Every experiment conclusion must have exactly one named claimant who takes responsibility for the exact claim and run. Credit a public handle or display name with a link to a GitHub, X, or LinkedIn profile. The claimant must be the person making or explicitly endorsing the claim; do not assign claims or add profile links on another person's behalf without their agreement. Drafts with no conclusion can remain unclaimed.

**Independent verification.** Anyone can replicate an accepted report and open a PR with their own completed, numbered Kaggle run. Show the run's source revision, controls, model/settings, and whether the evidence supports the same claim. When the result independently agrees for the claimed scope, list the verifier’s public profile and a direct link to the exact completed Kaggle Notebook version they ran together under **Verifiers**. A link to the notebook’s latest version, a PR alone, or the claimant’s notebook is not a substitute. An ordinary code or evidence review is not replication. The active report lists **at most two verifiers**; additional accepted replications still belong in linked evidence and PR history.

**Raise or join a challenge.** Search open PRs for the experiment ID first, for example `Q2-exp-1`. If a challenge is already open, add your independent finding to that PR. Include your public profile, a direct link to your own completed, numbered Kaggle Notebook version, and a short note explaining which conclusion your run supports. If no challenge is open, create one titled `[Challenge] Q2-exp-1: <short finding>`. Include the conflicting run, explain why it changes the existing conclusion, and propose updates to `report.md` and its code as needed. The current report stays in place while the challenge is reviewed.

**Resolve the challenge.** Maintainers distinguish a contradiction from a different configuration or an inconclusive run. If the challenge overturns the conclusion, merge the corrected report and code together and make the successful challenger the new **Claimant**. For an honest oversight, move the previous claimant to **Contributors**; for confirmed fabrication, remove their attribution from the affected report and record the decision in the integrity log. Clear verifier credits for the overturned conclusion. Independent runs posted in the challenge PR can earn **Verifier** credit for the replacement conclusion if they support it, up to two; list each verifier’s profile and exact Kaggle run in the updated report. Preserve the prior report in Git history and cite the challenge PR. If evidence stays mixed, link both runs and narrow the claim or mark it inconclusive.

**Research integrity.** A discrepancy, bug, or failed replication is not fabrication. When maintainers confirm fabrication, they remove the affected attribution from the active report and record the finding and correction in the [integrity log](INTEGRITY.md). Maintainers review the evidence, give the affected person a chance to respond, and record the decision; do not publish unverified allegations.
