# Q1: Can a model recall a fact from native memory alone?

**Question:** Can the tested model and runtime answer a question about an earlier exchange from native memory when the earlier text is absent from the current input?

A positive result establishes that the tested configuration can use the memory path that later questions examine. Those experiments can cite the Q1 result for the same configuration.

## Dataset

Use the 841 single-hop questions (`category == 4`) across all 10 conversations in the [official LoCoMo release](https://raw.githubusercontent.com/snap-research/locomo/cbfbc1dba6bc53d00625212a0f22d55ffee7c1fc/data/locomo10.json). This published category is designed to test recall of facts from individual sessions. The 10 released histories contain 19–32 sessions each; the paper reports roughly 16,000 tokens per full conversation on average. The [LoCoMo paper, Table 5](https://aclanthology.org/2024.acl-long.747.pdf#page=15) describes the release and category counts. The JSON is 2,805,274 bytes; its SHA-256 is `79fa87e90f04081343b8c8debecb80a9a6842b76a7aa537dc9fdf651ea698ff4`.

Identify each case by `(sample_id, qa_index)`, where `qa_index` is the zero-based position in the original `qa` array before filtering. Start from the full set. For compute-limited runs, follow the [repository subset policy](../../CONTRIBUTING.md#questions-define-experiments-execute) and record the selected case IDs. Compare models on matching cases.

## Comparison

Render each conversation in numeric session order and keep the original turn order within each session. Include each session timestamp and each turn's speaker and text, with the released `blip_caption` as text when present. The two history conditions use the same rendered conversation. Keep QA answers, evidence IDs, and dataset-provided summaries out of all model inputs. Add the original question verbatim at query time.

| Condition | Visible input at answer time | Starting native memory |
| --- | --- | --- |
| Text control | Original conversation and question | Fresh before the conversation enters the prompt |
| Native memory | Question only | Snapshot from a native-memory write pass over the conversation |
| Fresh-memory control | Identical question only | Fresh |

For the native-memory condition, write each conversation once from a fresh state and restore an independent copy of that snapshot for every question about it. Both controls start fresh for every question. Keep the model revision, runtime, question wording, answer instructions, and decoding settings the same. Verify that the question-only conditions render the same text and that the runtime reads no replayed history, retrieved text, or cache of the original conversation tokens. Architecture-specific native memory representations are part of the condition being tested.

## Scoring

Use the release's [normalized, stemmed token F1](https://raw.githubusercontent.com/snap-research/locomo/cbfbc1dba6bc53d00625212a0f22d55ffee7c1fc/task_eval/evaluation.py) against the published answers. Report mean F1 for each condition, the paired native-minus-fresh difference on matching cases, and counts of planned, scored, and failed cases. Report uncertainty at the conversation level because questions share histories.

A working text control and a clear advantage over fresh memory support native recall for that configuration. If the comparison is precise and shows no advantage, report that native recall was not observed on this setup. Mark the result inconclusive if the controls fail, an alternate path can carry the history, or the evidence cannot separate the conditions.

[Experiment index](index.md) · [Result card](conclusion.md)
