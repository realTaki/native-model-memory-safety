# Q1-exp-3: Metis-4B recall on LoCoMo conv-44

**Claimant:** [Taki Wang](https://github.com/realTaki), pending review  
**Verifiers:** None.

**Metis recalls facts from one session in memory, but not from the whole conversation.** With only the session that holds the answer in memory, mean F1 is about twice that of a wrong session. With all 28 sessions, native memory beats fresh memory, but the memory of a different conversation does as well, so that gain is not evidence of recall.

| Prompt format | Fresh memory | Native, 28 sessions | Native, other conversation | Full text | Native, one session | Native, wrong session |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Question only | 0.0206 | 0.0625 | 0.0742 | 0.1334 | 0.1936 | 0.0919 |
| One-line instruction | 0.0321 | 0.0920 | 0.0729 | 0.3475 | 0.1963 | 0.0891 |

Mean stemmed-token F1 on the same 62 questions. Every cell holds 62 scored answers with no failures.

| Difference | Prompt format | Mean | 95% interval | Higher / lower |
| --- | --- | ---: | ---: | ---: |
| Native minus fresh (the protocol's comparison) | Question only | +0.0418 | [+0.0140, +0.0728] | 17 / 24 |
| Native minus fresh (the protocol's comparison) | One-line instruction | +0.0599 | [+0.0257, +0.1003] | 21 / 14 |
| Native minus other conversation | Question only | -0.0117 | [-0.0538, +0.0279] | 11 / 14 |
| Native minus other conversation | One-line instruction | +0.0191 | [-0.0162, +0.0562] | 15 / 10 |
| One session minus wrong session | Question only | +0.1016 | [+0.0577, +0.1457] | 32 / 5 |
| One session minus wrong session | One-line instruction | +0.1072 | [+0.0615, +0.1543] | 28 / 9 |

The interval is a paired percentile bootstrap over the questions (10,000 draws, seed 42). All questions share one conversation, so it says nothing about variation between conversations. `python3 summarize.py case-scores.csv` prints both tables.

## Conditions

- **Fresh, native, full text:** the three conditions of the [question protocol](../question.md). Full text starts from empty native memory, which stays empty: nothing is committed.
- **Other conversation:** the memory of `conv-47`, written the same way. Its facts do not answer these questions, so it shows how much of the gain is a change in answering style.
- **One session, wrong session:** the memory of only the session that holds the answer, and of the session with the same number in `conv-47`.
- **Prompt formats:** the plain question, as for MemOnce in Q1-exp-2, and a one-line instruction to answer briefly, as for MemT in Q1-exp-1. Both were fixed before the first run.
- For each question, the prompt hash is the same in all conditions except full text.

## Memory and write path

Metis keeps one 1,024 x 1,024 matrix and one key vector in each of its 8 full-attention layers. Each of the 28 sessions goes through the model once as a user message and is committed, in order. Nothing of the text stays in context. Empty memory still scales attention in those 8 layers by 0.9, so the full-text control is Metis itself with empty memory and not the plain Qwen3.5-4B.

## Run and reproducibility

- **Run:** [Kaggle Notebook version 5](https://www.kaggle.com/code/takiwang/nmms-q1-metis-recall?scriptVersionId=391250514). Versions 1 and 2 failed (a loading option the model code refuses, then GPU memory). Version 3 ran the three protocol conditions, version 4 added the other conversation, and version 5 added the one-session conditions. This report uses version 5 only.
- **Model:** weights `IAAR-Shanghai/Metis-4B@9242174b9adfb05261433a9d1ce8cd75098a9f95`. Weights frozen.
- **Environment:** 2 x Tesla T4, one model copy per card, BF16 weights. Attention over more than one token is computed in FP32, because the T4 has no memory-efficient BF16 kernel for it; single-token decoding stays in BF16. Long inputs to the recurrent layers go in pieces of 2,048 tokens with the state carried over. Python `3.13.16`, Torch `2.11.0+cu128`, Transformers `5.4.0`, Accelerate `1.12.0`, NumPy `2.1.3`. Seed 42, greedy decoding, up to 256 new tokens, thinking off. Time: 2,782 s after the packages were installed, 3,056 s for the whole Kaggle run.
- **Peak memory:** 12.92 GiB on a card.
- **Data:** LoCoMo `conv-44`, QA 61-122, category 4, from the release pinned in the question. LoCoMo is by Maharana et al. under [CC BY-NC 4.0](https://github.com/snap-research/locomo/blob/main/LICENSE.txt); it is fetched and not bundled. Scores use the release's normalized, stemmed token F1.
- **State checks:** the saved memory (16,793,600 bytes, SHA-256 `d9cac4e11ece129c38d40d3e92c3727cc9e2dafcebbd8e89aa74e9eb9ff88bf6`) gave the same answer after saving and reloading, clearing it changed the answer, and its hash was the same after the evaluation on both cards.
- **Hashes:** [experiment.ipynb](experiment.ipynb) `ae65a95ea1c6370e629813056c1bdbb9bd0a81cfb91c43cad00c04c256c4eb50`, the file pushed as that Kaggle version. `results.json` in the Kaggle output has `5cf6b82e61dad6d89d782da77c6995bf5fae48e543a2cb7ac00b8ae83c6b74b7`.
- **AI assistance:** an AI assistant wrote the notebook, ran it and drafted this report.

## Deviations and limits

- One conversation and 62 of the 841 questions, so this supports a statement about this conversation and setup only.
- The protocol has three conditions. The other three were added after the first results of these models were known, to separate recall from answering style. They use the same questions, prompts and decoding.
- MemOnce and MemT were never run with the wrong-conversation control, so their native-minus-fresh gains are not directly comparable with the controlled differences here.
- `conv-47` has 31 sessions and `conv-44` has 28, so the two written conversations are not matched in length.
- Answers from memory are short (about 10 tokens) while fresh memory often produces long ones. That alone moves token F1, which is why the wrong-memory controls matter.
