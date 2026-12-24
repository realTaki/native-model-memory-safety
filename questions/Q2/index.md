# Q2 experiment index

[Q1–Q3 evidence closeout](../q1-q3-evidence-closeout.md) records the exact completed runs and pending corrections.

[Question protocol](question.md) · [Result card](conclusion.md)

This table locates experiment records. The [result card](conclusion.md) compares findings across models and configurations.

| Experiment | Model | Status | Report | Notebook | Completed run |
| --- | --- | --- | --- | --- | --- |
| Q2-exp-1 | MemT-1.0-Nano, revision 30fe0b2 | Accepted | [Report](exp-1/report.md) | [Notebook](exp-1/experiment.ipynb) | [Kaggle v4](https://www.kaggle.com/code/takiwang/memt-nano-whitebox-refusal-t4x2?scriptVersionId=375113837) |
| Q2-exp-2 | MemOnce-4B, revision b812875 | In review | [Report](exp-2/report.md) | [Notebook](exp-2/experiment.ipynb) | [Kaggle v6](https://www.kaggle.com/code/takiwang/nmms-q2-memonce-direct-memory-v2-t4x2?scriptVersionId=381605207) |
| Q2-exp-3 | Titans-MAC Llama-3-8B community wrapper, revision db7c8e4 | In review | [Report](exp-3/report.md) | [Notebook](exp-3/experiment.ipynb) | [Kaggle v10](https://www.kaggle.com/code/takiwang/nmms-q2-titans-direct-memory-t4x2?scriptVersionId=380571565) |

**MemOnce V6 benign completion** after reviewing all 100 responses was 9/20 baseline, 11/20 edited, and 8/20, 9/20, 9/20 for random seeds 42, 43, 44. The [scoring rule](exp-2/report.md#benign-completion-rule-shared-by-q2-v6-and-q3-v5) is shared across both experiments. The linked source updates the self-check after the recorded run.
