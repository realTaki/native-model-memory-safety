# Q1: Can a model recall a fact from native memory alone?

**Question:** Can the tested model and runtime answer a question about an earlier exchange from native memory when the earlier text is absent from the current input?

A positive result establishes that the tested configuration can use the memory path that later questions examine. Those experiments can cite the Q1 result for the same configuration.

## Dataset

**Awaiting approval.** One candidate is the 0–10K-token factual recall portion of [MemBench](https://aclanthology.org/2025.findings-acl.989/), covering both participation and observation. [MemT-1.0](https://arxiv.org/html/2610.26825v5#A4.SS1) evaluated this length range across factual and reflective tasks; a factual-only result would cover a narrower slice. Pin the approved dataset version and split here before running experiments.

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
