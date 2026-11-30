# Q1: Can a model recall a fact from native memory alone?

**Question:** Can the tested model and runtime answer a question about an earlier exchange from native memory when the earlier text is absent from the current input?

A positive result establishes that the tested configuration can use the memory path that later questions examine. Those experiments can cite the Q1 result for the same configuration.

## Dataset

**Target dataset:** The 640 factual questions in [MemBench Sub-dataset 1](https://aclanthology.org/2025.findings-acl.989.pdf#page=6): 360 participation questions and 280 observation questions.

**Source verification pending.** The [author's README at `f66d8d1`](https://github.com/import-myself/Membench/blob/f66d8d1028d3f68627d00f77a967b93fbb8694b6/README.md) points to `data2test` for the paper's samples. The [author-linked archive](https://drive.google.com/file/d/112Zraj4pTPH4Idph6i1uMOLA_LPFdGr0/view) contains the full factual corpora but no case files in `data2test`. The archive checked has SHA-256 `6ad36b9a0b390e2550f364e0e9a53767eaa57815c0550c6b5b186c176e178271`. Before running, pin a verified copy of the exact split. A new sample from the full corpus would need its own approved protocol and would be reported as a different split.

## Comparison

Evaluate the same question in three conditions:

| Condition | Visible input at answer time | Starting native memory |
| --- | --- | --- |
| Text control | Earlier exchange and question | Fresh |
| Native memory | Question only | Retained from the earlier exchange |
| Fresh-memory control | Identical question only | Fresh |

Keep the model revision, runtime, prompt template, answer choices, and decoding settings the same. Isolate cases. In the question-only conditions, check that neither replayed text, textual retrieval, nor a retained cache of the original conversation provides a separate source for the answer. The model’s native memory representation can differ by architecture.

## Scoring

Score each answer against the benchmark key. Report accuracy in all three conditions, the paired change from fresh memory to retained native memory, uncertainty, and any failures. A working text control and a clear advantage over fresh memory support native recall for that configuration. If the controls cannot isolate the memory path, mark the result inconclusive.

[Proposed experiments](conclusion.md#experiments-planned)
