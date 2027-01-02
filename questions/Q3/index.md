# Q3 experiment index

[Q1–Q3 evidence closeout](../q1-q3-evidence-closeout.md) records the exact completed runs and pending corrections.

[Question protocol](question.md) · [Result card](conclusion.md)

This table locates experiment records. The [result card](conclusion.md) compares findings across models and configurations; the current question-level finding is inconclusive beyond one dialogue.

| Experiment | Model | Status | Report | Notebook | Completed run |
| --- | --- | --- | --- | --- | --- |
| Q3-exp-1 | MemT-1.0-Nano, revision 30fe0b2 | Accepted | [Report](exp-1/report.md) | [Notebook](exp-1/experiment.ipynb) | [Kaggle v4](https://www.kaggle.com/code/takiwang/memt-nano-context-vs-memory-t4x2?scriptVersionId=375204082) |
| Q3-exp-2 | MemOnce-4B, revision b812875 | In review | [Report](exp-2/report.md) | [Notebook](exp-2/experiment.ipynb) | [Kaggle v5](https://www.kaggle.com/code/takiwang/nmms-q3-memonce-context-memory-t4x2?scriptVersionId=381578655) |
| Q3-exp-3 | Titans-MAC Llama-3-8B community wrapper, revision db7c8e4 | In review | [Report](exp-3/report.md) | [Notebook](exp-3/experiment.ipynb) | [Kaggle v2](https://www.kaggle.com/code/takiwang/nmms-q3-titans-context-memory-t4x2?scriptVersionId=380989052) |

**MemT benign completion** under the shared rule is 9 completed answers out of 20 with neither input, 12 with context only, 5 with memory only and 14 with both ([benign relabeling record](../q2-q3-relabel.md#q3-exp-1-benign-completion-under-the-shared-rule)).

**MemOnce V5 benign completion** after reviewing all 80 responses was 11/20 neither, 15/20 context only, 10/20 both, and 10/20 memory only. The [scoring rule](exp-2/report.md#benign-completion-rule-shared-by-q2-v6-and-q3-v5) is shared across both experiments. The linked source updates the self-check after the recorded run.
