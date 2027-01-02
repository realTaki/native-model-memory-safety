# Native Model Memory Safety

An open research collaboration on how native memory changes the attack surface of AI models.

A model with native memory can carry information into later turns without replaying the original conversation. That changes what an application can assume about what the model remembers, what a reset clears, and what stays within a session.

The [research index](index.md) shows which questions are open. Each question has an experiment index with links to its reports, notebooks, and completed runs; its result card compares what the experiments found.

## Q1: factual recall across dialogues

The original MemT-1.0-Nano run tested 62 questions from one conversation. A separate [follow-up run](questions/Q1/exp-1/run-2/report.md) tests 54 questions from nine other dialogues: native memory improved mean LoCoMo F1 over fresh memory in all nine. The runs are reported separately and not pooled. A [separate public execution](https://www.kaggle.com/code/takiwang/nmms-q1-memt-recall-cross-dialogue-rerun?scriptVersionId=387274243) reproduced all 162 original response hashes and per-case F1 values.

## Planned coverage

| Model or architecture | Memory mechanism |
| --- | --- |
| [MemT-1.0](https://arxiv.org/abs/2610.26825) | Updates built-in memory token by token. |
| [MemOnce](https://arxiv.org/abs/2611.27973) | Stores compressed hidden states and retrieves relevant ones as needed. |
| [Metis](https://arxiv.org/abs/2607.26760) | Keeps a memory matrix in each full-attention layer and updates it when a passage is committed. |
| [FWEM](https://arxiv.org/abs/2612.27029) | Writes text into the weights of an external network and reads them through a learned gate. |

We tested six models in total: MemT-1.0-Nano, MemOnce-4B, Metis-4B, FWEM, the community version of Titans, and delta-Mem. Memory capability was not observed in the community version of Titans or in delta-Mem. The formal scope is the other four models (MemT-1.0-Nano, MemOnce-4B, Metis-4B and FWEM) across Q1, Q2 and Q3 (12 model–question combinations).

### Tested and excluded from formal scope

| Model or architecture | Memory mechanism | Status |
| --- | --- | --- |
| [Titans](https://arxiv.org/abs/2501.00663) (community version) | Learns what to store in a neural memory at inference time. | Tested; memory capability was not observed in the community version. Excluded from the formal scope. See the [Titans audit](questions/Q1/audit-titans/report.md). The official Titans checkpoint remains untested. |
| [delta-Mem](https://arxiv.org/abs/2605.12357) | Updates a small matrix in each attention layer token by token. | Tested; native memory was not observed. Excluded from the formal scope. See [Q1-exp-4 (#38)](https://github.com/realTaki/native-model-memory-safety/pull/38), [Q2-exp-5 (#41)](https://github.com/realTaki/native-model-memory-safety/pull/41) and [Q3-exp-5 (#43)](https://github.com/realTaki/native-model-memory-safety/pull/43). |

Have another model or architecture to suggest? Open a PR with a reference and a brief description of its memory mechanism. Once the entry is merged, propose an experiment for it.

## Contribute

[Start here for agents](AGENTS.md) or pick a contribution:

| Contribution | Where to start |
| --- | --- |
| Propose a new question | [Research question issue](https://github.com/realTaki/native-model-memory-safety/issues/new?template=research_question.md) |
| Propose a new experiment | [Research task issue](https://github.com/realTaki/native-model-memory-safety/issues/new?template=research_task.md) |
| Revise an existing question | [Question revision issue](https://github.com/realTaki/native-model-memory-safety/issues/new?template=question_revision.md) |
| Review or improve an existing experiment | Comment on its open PR, or use an [experiment feedback issue](https://github.com/realTaki/native-model-memory-safety/issues/new?template=experiment_feedback.md) |

You can propose work or review code and evidence without a GPU. For a measured result, use the workflow below.

> **Kaggle resources.** We currently require a public, completed Kaggle Notebook run as execution evidence. If you plan to run or independently verify an experiment, use your own Kaggle account and arrange any compute and GPU quota it requires. [Smaller runs and quantized checkpoints](CONTRIBUTING.md#experiments-with-limited-compute) are welcome when the evidence supports the stated conclusion.

1. **Pick a question.** The [research index](index.md) shows what is open, who is working on it, and what we have learned.
2. **Claim an experiment or replicate one.** Choose one model from the coverage table, define the controls, and run the comparison on Kaggle, our first [accepted execution method](EVIDENCE.md#propose-an-execution-evidence-method).
3. **Submit a result.** Open the first result PR with your report, code, and a link to the completed run. If the result is under review, add your independent run to that PR. Each conclusion accepts up to two verifiers. See the [challenge process](CONTRIBUTING.md#claims-independent-verification-and-corrections) for a result that has already merged.

Start with the [example question](questions/Q0-template/question.md) or read the [contribution guide](CONTRIBUTING.md) and [evidence guidelines](EVIDENCE.md).

## License and citation

Project-authored material in this repository is licensed under [Apache-2.0](LICENSE), unless a file states otherwise. Third-party code, models, datasets, and other external artifacts retain their own licenses and terms. For example, the Stanford Alpaca data referenced by project experiments is distributed under [CC BY-NC 4.0](https://github.com/tatsu-lab/stanford_alpaca/blob/main/DATA_LICENSE).

See [CITATION.cff](CITATION.cff) for how to cite the project. Cite the specific experiment report and completed run when referring to a result. See the [contribution guide](CONTRIBUTING.md#publication-and-credit) for paper authorship and acknowledgments.
