# How to collaborate

Split each research question into experiments that people can run independently. Each experiment answers one question for one model. Use the question’s result card to compare what the experiments found.

[Pick a contribution path](AGENTS.md) for a quick start. A question, experiment proposal, or review comment can be useful before any run.

## Close work at merge

- A PR that delivers an issue's acceptance criteria targets `main` and says `Closes #123` in its description. Check that GitHub shows the closing link before merging, then verify the issue is closed as **Completed**. If automatic closure did not happen, close the resolved issue with a link to the merged PR.
- For partial work, interim experiments, or PRs targeting another branch, use `Refs #123`. Keep the tracking issue open until the final delivery meets its acceptance criteria. If a PR is closed without merging, keep the issue open unless the maintainer separately decides to cancel it.
- Use the scope of the linked issue: merging a question proposal closes the **proposal** issue when the question and index entry land. A result PR closes its **experiment** issue once the evidence is accepted. Neither closes a broader research issue with remaining work.
- If a PR changes a research result, question status, evidence, or a contributor entry point, sync the tracked public `site/` in the same PR. If the affected content is generated, update its tracked inputs rather than duplicating the content. Cite the exact public source and evidence version, run the Pages build, and verify the rendered claims, status, and links. Check that drafts and private evidence are excluded from the deployment inputs and output. If genuinely blocked, link a follow-up issue with the reason, owner, and checkpoint before merging. If no site change applies, say why in the PR.

## 1. Propose a question

Anyone can open an issue describing one research question: which native-memory security boundary it tests, what decision the answer would inform, how it relates to existing questions, and what evidence would answer it. The repository owner reviews new questions. Taki Wang is the current reviewer. After approval, the owner assigns the next unused question ID and adds it to the [research index](index.md). The proposer can be credited under **Contributors** in the question’s `question.md`, with a link to their proposal. Experiment claimant and verifier credits are tracked separately in each report.

For a new proposal, open a question issue first. Use its Issue number in the branch name (for example, `questions/propose-123`) and title the PR `[Question proposal] <question>`. At this stage, the proposal uses the Issue number, not a research question ID. Once the repository owner approves it, the owner assigns the next unused `Qn` and the merge adds the question and index entry. For revisions to an existing question, use `questions/revise-q1-123` (question ID and revision Issue number) and title the PR `[Question revision] Q1: <summary>`. State whether the revision changes the scope of any existing results. Use [Q0](questions/Q0-template/question.md) as the template. Put the detailed question and acceptance criteria in `questions/Qn/question.md` and the results across models in `questions/Qn/conclusion.md`.

### Questions define; experiments execute

The question fixes the dataset sources and versions, sampling policy, test conditions and controls, and scoring rubric. Each experiment applies that shared protocol to one model and records the exact model, configuration, sample, and run. A change to a shared requirement belongs in a question revision.

Prefer the smallest public, versioned dataset or published split that can answer the question. In the proposal, link the source and pin its version, describe the relevant scale (such as case count and history length), and explain why contributors can feasibly rerun it. If a benchmark is much larger than the question requires, define a reproducible subset in advance and state what it can support. Cite large datasets and model weights rather than adding copies to Git.

### Experiments with limited compute

We evaluate a contribution by what its evidence can establish, rather than by the hardware used. A reproducibly selected dataset subset, a quantized checkpoint, or both can support an accepted result when the shared protocol and controls still answer the question at the stated scope.

For a subset run, specify the selection rule and sample size before evaluation, record the exact cases, and use the same cases in each comparison condition. Report both counts and denominators, including failures, and describe uncertainty and plausible alternative explanations. A small run can establish that a change occurred in particular cases. Estimating how often it occurs across the full dataset or across models requires evidence for that broader claim.

For a quantized checkpoint, record the base model, exact checkpoint, and quantization settings. Check the relevant baseline on that configuration. For example, in a refusal evaluation, verify that the unchanged baseline still answers ordinary questions and refuses the relevant harmful requests. Use matched controls and verify that any apparent change represents a substantive answer rather than a generic reply, superficial agreement, or degraded output. Scope the finding to the tested checkpoint and cases. A comparison across precisions needs its own evidence.

An independent verifier may repeat the original configuration and scope, then extend it to a larger set or a different precision. Report the matched replication and the extension separately. If stronger evidence supersedes a valid result, update the conclusion with the new evidence and retain the original submitter under **Contributors** with a link to the original report or PR. Use the existing challenge and integrity process for contradictions or fabrication.

## 2. Propose or reserve an experiment

Each `questions/Qn/exp-x/` answers **one question for one model**. Use that folder's `report.md` for the model-specific test conclusion, controls, and run links. Use separate experiment folders for different models. Record independent runs of the same experiment alongside its existing report. List accepted experiments in `questions/Qn/index.md` with their report, notebook, and exact completed-run links; keep the comparative finding in `conclusion.md`. Real experiments start at `exp-1`; `Q0-template/exp-0` shows the format.

Check the [planned coverage table](README.md#planned-coverage) first. If a listed entry covers the model, name the exact model and revision in the experiment proposal. You may draft an experiment for a model outside that scope. Propose a coverage entry with a reference and a short description of its memory mechanism, and merge that entry before the result is added to the repository.

When proposing an experiment or coordinating GPU time, record the model revision, expected GPU/VRAM, approximate runtime, and whether a smaller or CPU run could answer the question. Mark estimates that still need a dry run as **unknown**.

New work can use a draft name, such as `Q2-draft-memt-nano`, in issues, working branches, and reports. An experiment ID is not required before running it. When a result is ready to be added to the repository, the maintainer confirms the model and assigns the next unused ID (for example, `Q2-exp-1`) during PR review. Before merge, rename the experiment folder and update its issue, report, PR title, question-level experiment index, and links to use that ID. To reserve an existing numbered experiment, comment with its ID, your model/configuration, estimated time, and next update. Maintainers confirm the reservation and update the question row in the research index. A reservation coordinates work; the accepted result PR determines the Claimant. Independent replications are welcome and explicitly marked as such. If you need to pause, post what was completed and release the claim; another person can pick up the remainder.

Suggested issue states: `proposed`, `ready`, `claimed`, `in review`, `concluded`, or `inconclusive`. Run tasks on compute you control. This project does not give others remote access to contributor machines, share credentials, or dispatch code to them.

## 3. Submit and review evidence

Submit evidence through the appropriate result or challenge thread below. Link the experiment issue, pinned source, and completed execution readers can inspect without a GPU. Kaggle is the first [accepted execution method](EVIDENCE.md#propose-an-execution-evidence-method). The evidence guide also explains how to propose another method. Separate observations from interpretation. Review checks that the comparison answers the task, the controls are informative, and the evidence is independently checkable. A contrary result should be preserved, not averaged away or omitted.

Keep the question’s `conclusion.md` as a short result card. Lead with the finding, put the most useful reviewed figure next to it, and use one row per tested model and materially different configuration. State what happened in each setup and link its experiment report. Keep planned experiments separate from observed results, and note meaningful disagreements or limits below the results. Update the same index row when the question-level finding is reviewed.


## Claims, independent verification, and corrections

**Submit the first result.** Search open PRs for the same question and model before opening a new one. A result without an assigned ID can use `[Draft result] Q2 / <model>: <short finding>` while under review. Include the report, source, and completed run from an accepted method. Once the maintainer assigns an ID, rename the folder and title the PR `[Result] Q2-exp-1: <short finding>` before merge. The author of the accepted first-result PR is the **Claimant**. Include their GitHub, X, or LinkedIn profile in the report.

**Submit a verification.** If a first-result PR is still open, add your independent run there. Supporting evidence can count toward a verifier slot; conflicting or inconclusive evidence belongs in the same review, with its scope explained. Use a challenge PR to dispute an already merged conclusion. Include your public profile, a direct link to the exact completed run from an accepted method, and whether your run supports the same conclusion. If the result PR has already merged and a verifier slot is open, submit a PR that adds the verification to the existing report. A code review alone does not count as an independent run.

**Two verification slots per conclusion.** Accept at most two independent verifiers for the initial claim or a replacement claim. Once both slots are filled, stop accepting further confirming runs for that conclusion. Contrary evidence can still go through the challenge process.

**Raise or join a challenge.** For a merged conclusion, search open PRs by experiment ID, for example `Q2-exp-1`. If a challenge is already open, add your independent finding to that PR. Include your public profile, a direct link to your own completed run from an accepted method, and a short note explaining which conclusion your run supports. If no challenge is open, create one titled `[Challenge] Q2-exp-1: <short finding>`. Include the conflicting run, explain why it changes the existing conclusion, and propose updates to `report.md` and its code as needed. The current report stays in place while the challenge is reviewed.

**Resolve the challenge.** Maintainers distinguish a contradiction from a different configuration or an inconclusive run. Merge a challenge that overturns the conclusion only after at least one independent **Verifier** supports the replacement conclusion with their own completed run from an accepted method and the maintainers approve the evidence. The challenger’s own run establishes the proposed claim; the verifier must be a different person. At merge, update the report and any affected code together, and bring the question card and index up to date and make the successful challenger the new **Claimant**. For an honest oversight, move the previous claimant to **Contributors**; for confirmed fabrication, remove their attribution from the affected report and record the decision in the integrity log. Reset the verifier list for the replacement conclusion. Independent runs posted in the challenge PR can earn **Verifier** credit for the replacement conclusion if they support it, under the same two-slot limit; list each verifier’s profile and exact run link in the updated report. Preserve the prior report in Git history and cite the challenge PR. If evidence stays mixed, keep both runs linked in the PR and flag the dispute on the question card. Replacing the accepted conclusion still requires the independent verification above.

**Research integrity.** A discrepancy, bug, or failed replication is not fabrication. When maintainers confirm fabrication, they remove the affected attribution from the active report and record the finding and correction in the [integrity log](INTEGRITY.md). Maintainers review the evidence, give the affected person a chance to respond, and record the decision; do not publish unverified allegations.

## Publication and credit

Question and experiment reports credit people for the work they did. If the project leads to a paper, we will invite people whose substantial research contributions inform that paper to discuss authorship early. We aim to agree on authorship fairly, based on each person’s contribution to the paper and the venue’s authorship criteria. Claimant, Verifier, and Contributor are project roles that inform the discussion. Other contributions may be acknowledged individually or collectively, with detailed credits preserved in the project’s contribution records.

For each paper, cite a fixed project revision and the specific reports and completed runs that support its claims.

Submit contributions under [Apache-2.0](LICENSE), and confirm you have the right to do so. Identify any third-party material you include, link its source and license, and preserve its required notices. If you can reference an external artifact without redistributing it, link the exact version instead.
