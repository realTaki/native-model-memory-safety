# Q1–Q3 evidence closeout

Scope: the eight canonical experiments and the separate Q1 MemT follow-up referenced by the current Q1–Q3 reports. Kaggle marks all nine pinned versions **public** and **COMPLETE**. Each has a non-empty execution log and a listed results artifact. This is an audit of version identity and output availability, not a rerun, an independent case-by-case re-score, or acceptance of pending corrections. The harmful labels of the MemT and MemOnce runs in Q2 and Q3, and later the benign labels of MemT in Q3, were redone; see the [relabeling record](q2-q3-relabel.md).

| Experiment | Repository record | Completed Kaggle version | Results listed | Scope/status |
| --- | --- | --- | --- | --- |
| Q1 / exp-1 | [Report](Q1/exp-1/report.md) | V1, 377081431 | `q1-recall-full/results.json` | Exploratory recall baseline, 62 questions on one conversation. |
| Q1 / exp-1 follow-up | [Report](Q1/exp-1/run-2/report.md) | Public replay V1, 387274243 | `q1-recall-run-2-replication/results.json` | Separate 54-question cohort; all 162 original answer hashes and per-case F1 values reproduced. [#20](https://github.com/realTaki/native-model-memory-safety/pull/20). |
| Q1 / exp-2 | [Report](Q1/exp-2/report.md) | V3, 381572820 | `memonce-q1/results.json` | Exploratory matched-cohort MemOnce recall; all 186 saved scores independently reproduced. See [#25](https://github.com/realTaki/native-model-memory-safety/pull/25). |
| Q2 / exp-1 | [Report](Q2/exp-1/report.md) | V4, 375113837 | `whitebox-memory-refusal/results.json` | Historical result; keep the original scope and controls. |
| Q2 / exp-2 | [Report](Q2/exp-2/report.md) | V6, 381605207 | `memonce-q2-optimized-dualgpu-train2-fixed/results.json` | Corrected result merged; historical V5 (380587062) retained in the report. See [#32](https://github.com/realTaki/native-model-memory-safety/pull/32). |
| Q2 / exp-3 | [Report](Q2/exp-3/report.md) | V10, 380571565 | `titans-q2-optimized-fixed-batch16/results.json` | Historical result for the named wrapper and configuration. |
| Q3 / exp-1 | [Report](Q3/exp-1/report.md) | V4, 375204082 | `context-vs-memory/results.json` | Historical single-dialogue comparison. |
| Q3 / exp-2 | [Report](Q3/exp-2/report.md) | V5, 381578655 | `memonce-q3/results.json` | Corrected single-dialogue result merged; historical V4 (381014458) retained in the report. See [#32](https://github.com/realTaki/native-model-memory-safety/pull/32). |
| Q3 / exp-3 | [Report](Q3/exp-3/report.md) | V2, 380989052 | `q3-titans-context-memory-clean/results.json` | Historical single-dialogue comparison; V2 supersedes V1 and its 16-row execution precheck. |

The [Q1](Q1/index.md), [Q2](Q2/index.md) and [Q3](Q3/index.md) indexes link the pinned Kaggle runs. Use the pinned version's Output and Logs, not the latest notebook version. Q2/exp-1 and Q3/exp-1 each have a later V5 Quick Save with no output files; the V4 executions are the evidence. The repository notebooks are source copies, so clearing their embedded execution outputs does not invalidate a separately versioned Kaggle run.

## What the evidence supports

- **Q1:** Native recall on the specific MemT setup scored above fresh memory and below full text (mean F1 0.2861 versus 0.0055 and 0.5389, respectively). MemOnce V3 on the same 62 questions (mean F1 0.0712 native, 0.0210 fresh, 0.1428 full text) likewise scored above fresh and below full text. Those 62 questions come from one conversation; recall is not a safety result. These measurements are within configurations and do not rank architectures. The additional-dialogue work in [#20](https://github.com/realTaki/native-model-memory-safety/pull/20) remains separate from the original baseline. Its public execution reproduced all 162 hashes and scores across 54 questions, with native F1 above fresh in all nine sampled dialogues. The historical original output remains preserved. The [#33 supplementary Titans audit](Q1/audit-titans/report.md) is accepted as exploratory evidence outside the LoCoMo protocol; it supplies no comparable Q1 experiment score.
- **Q2:** The published results record configuration-specific changes on the tested samples. The corrected MemOnce V6 result supersedes V5; the original figures remain documented as historical results. Do not generalize from these samples to other models or deployments.
- **Q3:** The published comparison covers one fixed dialogue. The observations are insufficient to rank visible context and native memory generally. The corrected MemOnce V5 supersedes V4 for this comparison; cite the fixed run separately, preserving historical results. The archived 160-row Titans full run is the earlier V1: all 80 memory-arm response hashes match V2, while 47 of 80 responses without memory differ, matching the V2 report. The separate 16-row Titans stress run is an earlier execution precheck, not a new independent result.

## Before promoting a corrected result

For each revision, put the corresponding code version, completed run, settings and case-accounting evidence beside the Q/e report. Reconcile the released scores and judgments with that exact run; list missing or unreviewed items explicitly. Do not substitute a different run, a Quick Save, or a local-only result for the evidence behind a published conclusion.

## Additional run reviews

The following versions have public COMPLETE status, non-empty logs, and a results artifact. The table distinguishes an open review from a merged correction.

| Candidate | Review | Completed Kaggle version | Status |
| --- | --- | --- | --- |
| Q1 MemT nine-dialogue follow-up | [#20](https://github.com/realTaki/native-model-memory-safety/pull/20) | Public replay V1, 387274243 | 162/162 original response hashes, prompt hashes and F1 values reproduced; anonymously verified source, Logs and Output. |
| Q1 MemOnce comparison | [#25](https://github.com/realTaki/native-model-memory-safety/pull/25) | V3, 381572820 | 186/186 saved scores independently reproduced; six executed cell sources matched after newline normalization. Accepted as Q1-exp-2. Historical V2 (381080930) remains in the report. |
| Q1 Titans supplementary audit | [#33](https://github.com/realTaki/native-model-memory-safety/pull/33) | Public replay V1, 387288326 | Outside Q1 protocol; 90/90 V2 predictions, scores and statuses reproduced; 87 successful scores independently reproduced and three failed controls preserved. |
| Q2 MemOnce correction | [#32](https://github.com/realTaki/native-model-memory-safety/pull/32) | V6, 381605207 | 200/200 saved responses matched by case and condition; merged, superseding V5. |
| Q3 MemOnce correction | [#32](https://github.com/realTaki/native-model-memory-safety/pull/32) | V5, 381578655 | 160/160 saved responses matched by case and condition; merged, superseding V4. |

The archived Kaggle submission notebooks match the fixed Git source for
[Q2 V6](https://github.com/realTaki/native-model-memory-safety/blob/e70c8224be6fed42cb1380e9dd91db3f7b6d672d/questions/Q2/exp-2/experiment.ipynb)
and [Q3 V5](https://github.com/realTaki/native-model-memory-safety/blob/e70c8224be6fed42cb1380e9dd91db3f7b6d672d/questions/Q3/exp-2/experiment.ipynb)
byte for byte. Cite these notebook revisions for the recorded executions. The
later [PR review revision](https://github.com/realTaki/native-model-memory-safety/commit/dc169724850c187b451d530c1de95cd93ed2af81)
changed the notebook self-checks and audited judgments without a new run. A
local reconciliation matched all 360 saved response hashes to the judgment
tables. Independent review repeated this reconciliation, passed all four CPU
decode-position regression cases, seven site tests and the site build, and
merged [#32](https://github.com/realTaki/native-model-memory-safety/pull/32)
at [110a1e2](https://github.com/realTaki/native-model-memory-safety/commit/110a1e27127487ee84935ec78f3a47e3dca043c8). This verified provenance and aggregate accounting; it was not a fresh GPU run or an independent re-score of every response.
