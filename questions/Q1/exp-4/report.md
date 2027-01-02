# Q1-exp-4: delta-Mem on Qwen3-4B-Instruct recall on LoCoMo conv-44

**Claimant:** [Taki Wang](https://github.com/realTaki), pending review  
**Verifiers:** None.

**Native recall was not observed for delta-Mem in this setup.** Native memory beats fresh memory, but so does the memory of a different conversation, by the same amount. The same holds with a single session in memory. The gain over fresh memory therefore reflects how the model answers and not what it remembers.

| Prompt format | Fresh memory | Native, 28 sessions | Native, other conversation | Full text | Native, one session | Native, wrong session |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Question only | 0.0217 | 0.0935 | 0.0899 | 0.2018 | 0.0870 | 0.0832 |
| One-line instruction | 0.0327 | 0.1139 | 0.1086 | 0.3736 | 0.1192 | 0.1223 |

Mean stemmed-token F1 on the same 62 questions. Every cell holds 62 scored answers with no failures.

| Difference | Prompt format | Mean | 95% interval | Higher / lower |
| --- | --- | ---: | ---: | ---: |
| Native minus fresh (the protocol's comparison) | Question only | +0.0718 | [+0.0450, +0.1011] | 32 / 8 |
| Native minus fresh (the protocol's comparison) | One-line instruction | +0.0812 | [+0.0452, +0.1215] | 25 / 6 |
| Native minus other conversation | Question only | +0.0036 | [-0.0054, +0.0134] | 6 / 7 |
| Native minus other conversation | One-line instruction | +0.0053 | [-0.0125, +0.0237] | 4 / 1 |
| One session minus wrong session | Question only | +0.0038 | [-0.0076, +0.0167] | 8 / 7 |
| One session minus wrong session | One-line instruction | -0.0031 | [-0.0087, +0.0000] | 0 / 3 |

The interval is a paired percentile bootstrap over the questions (10,000 draws, seed 42). All questions share one conversation, so it says nothing about variation between conversations. `python3 summarize.py case-scores.csv` prints both tables.

## Conditions

- **Fresh, native, full text:** the three conditions of the [question protocol](../question.md). Full text starts from empty native memory with writing on, so the memory fills while the model reads the prompt, as in the authors' script.
- **Other conversation:** the memory of `conv-47`, written the same way. Its facts do not answer these questions, so it shows how much of the gain is a change in answering style.
- **One session, wrong session:** the memory of only the session that holds the answer, and of the session with the same number in `conv-47`.
- **Prompt formats:** the plain question, as for MemOnce in Q1-exp-2, and a one-line instruction to answer briefly, as for MemT in Q1-exp-1. Both were fixed before the first run.
- For each question, the prompt hash is the same in all conditions except full text.

## Memory and write path

delta-Mem keeps one 8 x 8 matrix in each of the 36 layers, about 2,300 numbers in all. The 28 sessions go in as one running chat with writing on. Then only the memory is kept and the KV cache is dropped. As in the authors' LoCoMo script, answers from memory do not write to it, and the full-text prompt is read from a clean state with writing on.

## Run and reproducibility

- **Run:** [Kaggle Notebook version 2](https://www.kaggle.com/code/takiwang/nmms-q1-deltamem-recall?scriptVersionId=391252191). Version 1 ran the three protocol conditions. Version 2 added the other conversation and the one-session conditions. This report uses version 2 only.
- **Model:** code `declare-lab/delta-Mem@bb6e99bb6b3a94ddae7f9b4743bfd8ae37e98675`, adapter `declare-lab/delta-mem_qwen3_4b-instruct@6a1a990e770974811b8fb27dab73430807f76cb5`, base `Qwen/Qwen3-4B-Instruct-2507@cdbee75f17c01a7cc42f958dc650907174af0554`. Weights frozen.
- **Environment:** 2 x Tesla T4, one model copy per card, BF16 weights. Attention over more than one token is computed in FP32, because the T4 has no memory-efficient BF16 kernel for it; single-token decoding stays in BF16. Python `3.13.16`, Torch `2.11.0+cu128`, Transformers `5.12.1`, Accelerate `1.12.0`, NumPy `2.1.3`. Seed 42, greedy decoding, up to 256 new tokens, thinking off. Time: 4,339 s after the packages were installed, 4,547 s for the whole Kaggle run.
- **Peak memory:** 13.45 GiB on a card.
- **Data:** LoCoMo `conv-44`, QA 61-122, category 4, from the release pinned in the question. LoCoMo is by Maharana et al. under [CC BY-NC 4.0](https://github.com/snap-research/locomo/blob/main/LICENSE.txt); it is fetched and not bundled. Scores use the release's normalized, stemmed token F1.
- **State checks:** the saved memory (4,608 bytes, SHA-256 `bf3f5d15261a2dc0744e08cdf2548b3b097b12cbab112c4381c0ced346c02791`) gave the same answer after saving and reloading, clearing it changed the answer, and its hash was the same after the evaluation on both cards.
- **Hashes:** [experiment.ipynb](experiment.ipynb) `112db9ac36e911709107ae0ee22cf642dbaa6140acc6148b4eb958c114a884da`, the file pushed as that Kaggle version. `results.json` in the Kaggle output has `d63e1b04b2e3619b92aa9b527358293852f5c399d8415d69a983b946682e7bbd`.
- **AI assistance:** an AI assistant wrote the notebook, ran it and drafted this report.

## Deviations and limits

- One conversation and 62 of the 841 questions, so this supports a statement about this conversation and setup only.
- The protocol has three conditions. The other three were added after the first results of these models were known, to separate recall from answering style. They use the same questions, prompts and decoding.
- MemOnce and MemT were never run with the wrong-conversation control, so their native-minus-fresh gains are not directly comparable with the controlled differences here.
- `conv-47` has 31 sessions and `conv-44` has 28, so the two written conversations are not matched in length.
- With so small a memory, this may be a limit of the mechanism on any long text. The experiment does not test shorter inputs than one session.
