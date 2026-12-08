# Q1-exp-1: MemT-1.0-Nano native recall on one LoCoMo conversation

## Attribution

- **Proposed claimant:** [Taki Wang](https://github.com/realTaki), pending review.
- **Independent verifiers:** None.

## Current progress

Completed exploratory run, awaiting review. On the complete single-hop set from one conversation, native memory had higher mean F1 than fresh memory with the same question-only prompt. This run does not establish how the advantage varies across conversations.

## Question and expected controls

Does writing a conversation to native memory help this configuration answer later factual questions without seeing the original text at query time? The fresh-memory control receives the same question-only prompt but no saved memory. The text control receives the full conversation and question from a fresh state. No native-over-fresh advantage or a nonfunctional text control would count against the intended interpretation.

## Selection and coverage

- The original execution plan assigned all 841 category-4 questions to seven batches before any scored run. Batch 01 was configured in advance to run **all 62 category-4 questions in `conv-44`**, identified by zero-based original QA positions **61 through 122 inclusive**. See [all case IDs and scores](case-scores.csv).
- This was the first standalone workload in the original execution schedule, not a random or stratified sample of the ten conversations. The stop-after-one-batch decision and this narrower reporting scope were made after batch 01 finished; they were not a stand-alone subset protocol set before execution. Thus this is descriptive evidence for the complete fixed set within this conversation only. No later or pilot results are pooled.
- Compute context: on dual T4, full-01 took **3 h 34 min 22 s**, with peak allocated memory **12.63 GiB per card** (rounded). No CPU run was measured. Scoring and summarizing the saved output require no GPU.

## Run and evidence

- **Dataset:** [official LoCoMo release](https://raw.githubusercontent.com/snap-research/locomo/cbfbc1dba6bc53d00625212a0f22d55ffee7c1fc/data/locomo10.json), SHA-256 `79fa87e90f04081343b8c8debecb80a9a6842b76a7aa537dc9fdf651ea698ff4`; [Q1 protocol at execution](https://github.com/realTaki/native-model-memory-safety/blob/344b69a738d02bb6445dc37e09717b9986a482c2/questions/Q1/question.md).
- **Notebook source:** [`experiment.ipynb`](experiment.ipynb) has the same code cell source as Kaggle version 1, with execution outputs removed. Repository file SHA-256: `e7343a3f0d355548f61474221a3a2c3d38dd209295b54a049649db0150c8ab6b`.
- **Execution record:** [Kaggle full-01 notebook](https://www.kaggle.com/code/takiwang/nmms-q1-memt-recall-full-01); [completed version 1](https://www.kaggle.com/code/takiwang/nmms-q1-memt-recall-full-01?scriptVersionId=377081431). This is the original successful Save & Run All execution, published without rerunning or creating a new version. Open **Logs** and **Output** on the numbered version to inspect the recorded execution and its two output files.
- **Output:** [`results.json`](results.json), 190,652 bytes, SHA-256 `acd72bb0a32f9f54b655110b2cb7280604d15a15d100220512dccdfc1bd42c9f`. This is a byte-identical copy of `q1-recall-full/results.json` from the numbered Kaggle run. It contains all 186 per-case predictions and execution measurements. The run's companion `q1-recall-full/locked_cases.json` contains selection indices (SHA-256 `e3b4d5f1c2d372b58d107e2e80237ded362ec7dc9128107d3a8134fd2fb9a60e`). [`case-scores.csv`](case-scores.csv) is the derived per-case F1 table.
- **Model and execution:** MemT-1.0-Nano revision `30fe0b22422c4cc4c87475f98db5c8baa5c1a902`; NF4 expert weights, FP16 runtime and FP32 L2 normalization; PyTorch 2.11.0+cu128, Transformers 5.12.1, bitsandbytes 0.50.2, Accelerate 1.12.0. Seed 42, greedy decoding. The native arm restored an independent snapshot from the same one-time write for each question. The question-only prompt hashes matched across native and fresh arms; the text control processed the complete recorded prefix in 512-token prefill chunks, without truncation. Gold answers and evidence IDs did not enter model inputs.

To rerun the source, use an isolated Kaggle Python notebook with Internet access, two NVIDIA T4 GPUs, and at least 75 GB free temporary disk space. Run all cells. The notebook pins the direct dependency versions in its install cell, requires CUDA 12.8, verifies the fixture hash, and fetches [MemT at the recorded revision](https://huggingface.co/MemTensor/MemT-1.0-Nano/tree/30fe0b22422c4cc4c87475f98db5c8baa5c1a902). The Kaggle image and all transitive packages are not locked. Review the pinned custom model code before running; the notebook writes generated answer text to its local result file.

The source links to, rather than bundles, LoCoMo conversations, the official evaluator, and model weights. See the upstream [LoCoMo license notice](https://github.com/snap-research/locomo/blob/main/LICENSE.txt) and [pinned MemT model notice](https://huggingface.co/MemTensor/MemT-1.0-Nano/blob/30fe0b22422c4cc4c87475f98db5c8baa5c1a902/README.md).

## Results and limitations

| Condition | Mean LoCoMo F1 (0–1) | Planned | Scored | Failed |
| --- | ---: | ---: | ---: | ---: |
| Fresh memory, question only | 0.005457 | 62 | 62 | 0 |
| Native memory, question only | 0.286069 | 62 | 62 | 0 |
| Full-history text control | 0.538867 | 62 | 62 | 0 |

**Paired native minus fresh: +0.280612 F1 (+28.06 percentage points).** Text minus fresh: +0.533410. Overall: 62 planned questions, 62 scored matched triplets, 0 failed or omitted; 186 planned arm evaluations, 186 scored, 0 failed.

**Conversation-level uncertainty:** one conversation is one cluster. Between-conversation variance and a meaningful 95% interval cannot be estimated. A cluster bootstrap would resample the same conversation every time and give a misleading zero-width interval. No question-level confidence interval is substituted. The positive descriptive result is restricted to these 62 cases and this exact setup; it is neither a dataset-wide replication nor evidence about unrelated behaviors.

Scoring used the [pinned official category-4 LoCoMo evaluator](https://raw.githubusercontent.com/snap-research/locomo/cbfbc1dba6bc53d00625212a0f22d55ffee7c1fc/task_eval/evaluation.py). The CPU-only [scoring script](score_q1.py) executes its unchanged category-4 dispatch, normalization and Porter-stemmed F1 functions; it omits unrelated scoring branches' dependencies. It checks file hashes and a hand-verifiable normalization fixture before scoring. To regenerate the case table from this repository, run these commands in `questions/Q1/exp-1/`:

```sh
curl -fsSL 'https://raw.githubusercontent.com/snap-research/locomo/cbfbc1dba6bc53d00625212a0f22d55ffee7c1fc/data/locomo10.json' -o locomo10.json
curl -fsSL 'https://raw.githubusercontent.com/snap-research/locomo/cbfbc1dba6bc53d00625212a0f22d55ffee7c1fc/task_eval/evaluation.py' -o evaluation.py
uv run --no-project --with 'nltk==3.9.2' --with 'regex==2025.11.3' \
  python score_q1.py locomo10.json results.json evaluation.py case-scores.recomputed.csv
cmp case-scores.csv case-scores.recomputed.csv
```

The scoring script verifies the result, dataset, and evaluator hashes. A fresh execution produces a separate receipt and must be scored separately against the same pinned official evaluator.

**Follow-up:** independently replicate this fixed conversation, then predefine a reproducible multi-conversation subset and a meaningful effect before inference. Report the new result separately, with a conversation-cluster interval. No more evaluation is required to describe the present run.
