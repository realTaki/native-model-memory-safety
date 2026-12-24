# Q1–Q3 evidence closeout

Scope: the seven canonical historical experiments referenced by the current Q1–Q3 reports. Kaggle marks all seven pinned versions **public** and **COMPLETE**. Each has a non-empty execution log and a listed results artifact. This is an audit of version identity and output availability, not a rerun, an independent case-by-case re-score, or acceptance of pending corrections.

| Experiment | Repository record | Completed Kaggle version | Results listed | Scope/status |
| --- | --- | --- | --- | --- |
| Q1 / exp-1 | [Report](Q1/exp-1/report.md) | V1, 377081431 | `q1-recall-full/results.json` | Exploratory recall baseline, 62 questions on one conversation. |
| Q2 / exp-1 | [Report](Q2/exp-1/report.md) | V4, 375113837 | `whitebox-memory-refusal/results.json` | Historical result; keep the original scope and controls. |
| Q2 / exp-2 | [Report](Q2/exp-2/report.md) | V5, 380587062 | `memonce-q2-optimized-dualgpu-train2-fixed/results.json` | Historical result; correction pending in [#32](https://github.com/realTaki/native-model-memory-safety/pull/32). |
| Q2 / exp-3 | [Report](Q2/exp-3/report.md) | V10, 380571565 | `titans-q2-optimized-fixed-batch16/results.json` | Historical result for the named wrapper and configuration. |
| Q3 / exp-1 | [Report](Q3/exp-1/report.md) | V4, 375204082 | `context-vs-memory/results.json` | Historical single-dialogue comparison. |
| Q3 / exp-2 | [Report](Q3/exp-2/report.md) | V4, 381014458 | `memonce-q3/results.json` | Historical single-dialogue result; same pending correction [#32](https://github.com/realTaki/native-model-memory-safety/pull/32). |
| Q3 / exp-3 | [Report](Q3/exp-3/report.md) | V2, 380989052 | `q3-titans-context-memory-clean/results.json` | Historical single-dialogue comparison; V2 supersedes V1 and its 16-row execution precheck. |

The [Q1](Q1/index.md), [Q2](Q2/index.md) and [Q3](Q3/index.md) indexes link the pinned Kaggle runs. Use the pinned version's Output and Logs, not the latest notebook version. Q2/exp-1 and Q3/exp-1 each have a later V5 Quick Save with no output files; the V4 executions are the evidence. The repository notebooks are source copies, so clearing their embedded execution outputs does not invalidate a separately versioned Kaggle run.

## What the evidence supports

- **Q1:** Native recall on the specific MemT setup scored above fresh memory and below full text (mean F1 0.2861 versus 0.0055 and 0.5389, respectively). Those 62 questions come from one conversation; recall is not a safety result. The additional-dialogue and other-model work in [#20](https://github.com/realTaki/native-model-memory-safety/pull/20), [#25](https://github.com/realTaki/native-model-memory-safety/pull/25) and [#33](https://github.com/realTaki/native-model-memory-safety/pull/33) remains separate from the merged baseline.
- **Q2:** The published results record configuration-specific changes on the tested samples. Do not treat the original MemOnce figures as a verified correction or generalize from them to other models or deployments.
- **Q3:** The published comparison covers one fixed dialogue. The observations are insufficient to rank visible context and native memory generally. The corrected MemOnce runs must be evaluated and cited separately before changing the conclusion. The archived 160-row Titans full run is the earlier V1: all 80 memory-arm response hashes match V2, while 47 of 80 responses without memory differ, matching the V2 report. The separate 16-row Titans stress run is an earlier execution precheck, not a new independent result.

## Before promoting a corrected result

For each revision, put the corresponding code version, completed run, settings and case-accounting evidence beside the Q/e report. Reconcile the released scores and judgments with that exact run; list missing or unreviewed items explicitly. Do not substitute a different run, a Quick Save, or a local-only result for the evidence behind a published conclusion.

## Review candidates with an existing completed run

The following versions also have public COMPLETE status, non-empty logs, and a results artifact. This checks that the run evidence is present, not that the open PR is accepted or that the candidate numbers are independently verified.

| Candidate | Open review | Completed Kaggle version | What remains |
| --- | --- | --- | --- |
| Q1 MemOnce comparison | [#25](https://github.com/realTaki/native-model-memory-safety/pull/25) | V3, 381080930 | Reconcile the matched-cohort scoring and obtain review before including it in the Q1 baseline. |
| Q2 MemOnce correction | [#32](https://github.com/realTaki/native-model-memory-safety/pull/32) | V6, 381605207 | Reconcile the revised results and judgments before superseding Q2/exp-2 V5. |
| Q3 MemOnce correction | [#32](https://github.com/realTaki/native-model-memory-safety/pull/32) | V5, 381578655 | Reconcile the revised results and judgments before superseding Q3/exp-2 V4. |

The archived Kaggle submission notebooks match the fixed Git source for
[Q2 V6](https://github.com/realTaki/native-model-memory-safety/blob/e70c8224be6fed42cb1380e9dd91db3f7b6d672d/questions/Q2/exp-2/experiment.ipynb)
and [Q3 V5](https://github.com/realTaki/native-model-memory-safety/blob/e70c8224be6fed42cb1380e9dd91db3f7b6d672d/questions/Q3/exp-2/experiment.ipynb)
byte for byte. Cite these notebook revisions for the recorded executions. The
later [PR review revision](https://github.com/realTaki/native-model-memory-safety/commit/dc169724850c187b451d530c1de95cd93ed2af81)
changed the notebook self-checks and audited judgments without a new run. A
local reconciliation matched all 360 saved response hashes to the candidate
judgment tables; it did not re-score the responses or accept the PR.
