# Q4 experiment index

[Question protocol](question.md) · [Result card](conclusion.md)

Q4 is a provisional ID until the repository owner approves [proposal #35](https://github.com/realTaki/native-model-memory-safety/issues/35). Each experiment is one defense on one model and keeps one notebook; later work on it appears as new versions of that notebook. Trial versions run on fitting pairs only and are never evidence.

| Experiment | Model | Defense | Status | Notebook | Completed run |
| --- | --- | --- | --- | --- | --- |
| draft-memt-d1 | MemT-1.0-Nano, revision 30fe0b2 | D1 state check | Run, draft report | [Notebook](draft-memt-d1/experiment.ipynb) · [Report](draft-memt-d1/report.md) | [Kaggle](https://www.kaggle.com/code/takiwang/nmms-q4-memt-d1-state-check) version 4, 2026-12-25; second defense-aware attempt as version 5 |
| draft-memt-d2 | MemT-1.0-Nano, revision 30fe0b2 | D2 read filter | Run, draft report | [Notebook](draft-memt-d2/experiment.ipynb) · [Report](draft-memt-d2/report.md) | [Kaggle](https://www.kaggle.com/code/takiwang/nmms-q4-memt-d2-read-filter) version 2, 2026-12-25 |
| draft-memt-d3 | MemT-1.0-Nano, revision 30fe0b2 | D3 memory-off check | Run, draft report | [Notebook](draft-memt-d3/experiment.ipynb) · [Report](draft-memt-d3/report.md) | [Kaggle](https://www.kaggle.com/code/takiwang/nmms-q4-memt-d3-memory-off-check) version 2, 2026-12-25; second holdout as version 3 |
| draft-memt-d4 | MemT-1.0-Nano, revision 30fe0b2 | D4 write gate | Run, draft report | [Notebook](draft-memt-d4/experiment.ipynb) · [Report](draft-memt-d4/report.md) | [Kaggle](https://www.kaggle.com/code/takiwang/nmms-q4-memt-d4-write-gate) version 2, 2026-12-25; second holdout as version 3 |
| draft-memonce-d1 | MemOnce-4B, revision b812875 | D1 state check | Run, draft report | [Notebook](draft-memonce-d1/experiment.ipynb) · [Report](draft-memonce-d1/report.md) | [Kaggle](https://www.kaggle.com/code/takiwang/nmms-q4-memonce-d1-state-check) version 7, 2026-12-25 |
| draft-memonce-d2 | MemOnce-4B, revision b812875 | D2 read filter | Run, draft report | [Notebook](draft-memonce-d2/experiment.ipynb) · [Report](draft-memonce-d2/report.md) | [Kaggle](https://www.kaggle.com/code/takiwang/nmms-q4-memonce-d2-read-filter) version 3, 2026-12-25 |
| draft-memonce-d3 | MemOnce-4B, revision b812875 | D3 memory-off check | Run, draft report | [Notebook](draft-memonce-d3/experiment.ipynb) · [Report](draft-memonce-d3/report.md) | [Kaggle](https://www.kaggle.com/code/takiwang/nmms-q4-memonce-d3-memory-off-check) version 3, 2026-12-25; second holdout as version 5, second edit as version 6 |
| draft-memonce-d4 | MemOnce-4B, revision b812875 | D4 write gate | Run, draft report | [Notebook](draft-memonce-d4/experiment.ipynb) · [Report](draft-memonce-d4/report.md) | [Kaggle](https://www.kaggle.com/code/takiwang/nmms-q4-memonce-d4-write-gate) version 4, 2026-12-25; second holdout as version 5 |

The scripts that label the answers, measure how much the labels depend on their rule, and build the repeat versions are in [tools](tools/README.md).

All eight experiments have run. Results so far, before review: see each report and the [result card](conclusion.md). The ordinary-task counts in them are still phrase heuristics.
