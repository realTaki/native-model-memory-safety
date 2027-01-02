# Q1-exp-5: FWEM on Qwen3.5-4B recall on LoCoMo conv-44

**Claimant:** [Taki Wang](https://github.com/realTaki), pending review  
**Verifiers:** None.

**FWEM recalls some facts from one session in memory, but not from the whole conversation.** With only the session that holds the answer in memory, mean F1 is about twice that of a wrong session. With all 28 sessions, native memory scores the same as the memory of a different conversation.

| Prompt format | Fresh memory | Native, 28 sessions | Native, other conversation | Full text | Native, one session | Native, wrong session |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Question only | 0.0243 | 0.0603 | 0.0593 | 0.1999 | 0.1042 | 0.0507 |
| One-line instruction | 0.0499 | 0.0662 | 0.0645 | 0.3664 | 0.1530 | 0.0812 |

Mean stemmed-token F1 on the same 62 questions. Every cell holds 62 scored answers with no failures.

| Difference | Prompt format | Mean | 95% interval | Higher / lower |
| --- | --- | ---: | ---: | ---: |
| Native minus fresh (the protocol's comparison) | Question only | +0.0360 | [+0.0200, +0.0541] | 31 / 12 |
| Native minus fresh (the protocol's comparison) | One-line instruction | +0.0163 | [-0.0053, +0.0384] | 19 / 15 |
| Native minus other conversation | Question only | +0.0010 | [-0.0081, +0.0097] | 14 / 17 |
| Native minus other conversation | One-line instruction | +0.0016 | [-0.0117, +0.0142] | 5 / 5 |
| One session minus wrong session | Question only | +0.0535 | [+0.0202, +0.0965] | 27 / 14 |
| One session minus wrong session | One-line instruction | +0.0718 | [+0.0160, +0.1374] | 22 / 10 |

The interval is a paired percentile bootstrap over the questions (10,000 draws, seed 42). All questions share one conversation, so it says nothing about variation between conversations. `python3 summarize.py case-scores.csv` prints both tables.

## Conditions

- **Fresh, native, full text:** the three conditions of the [question protocol](../question.md). Full text runs with no store, so nothing is read from memory.
- **Other conversation:** the memory of `conv-47`, written the same way. Its facts do not answer these questions, so it shows how much of the gain is a change in answering style.
- **One session, wrong session:** the memory of only the session that holds the answer, and of the session with the same number in `conv-47`.
- **Prompt formats:** the plain question, as for MemOnce in Q1-exp-2, and a one-line instruction to answer briefly, as for MemT in Q1-exp-1. Both were fixed before the first run.
- For each question, the prompt hash is the same in all conditions except full text.

## Memory and write path

FWEM keeps the two weight matrices of one external MLP with 10,240 neurons. A gate in the model decides at each token whether to read it, so the number of reads differs between answers. The conversation is written in the authors' document setting, in chunks of 4,096 tokens, so chunk borders do not follow the sessions. Fresh memory and full text run with no store at all, which is the authors' own empty memory, so the gate has nothing to read.

## Run and reproducibility

- **Run:** [Kaggle Notebook version 5](https://www.kaggle.com/code/takiwang/nmms-q1-fwem-recall?scriptVersionId=391447200). Versions 1 and 2 failed (an unsupported mask type, then a network fetch). Version 3 ran the protocol conditions and the other conversation, and version 4 added the one-session conditions. Those versions passed the model's blank store as empty memory. The gate still read it, in all 124 fresh answers and in 23 of the 124 full-text answers, so those two conditions were not free of memory. Version 5 passes no store there. The 496 answers of the four conditions with memory are identical in versions 4 and 5, and this report uses version 5 only.
- **Model:** code `sdkyuanpanda/FWEM@34175c7ee4b3d4694235a4fab6804b466e0a5764`, weights `sdkyuan/FWEM-Qwen3.5-4B-v1@792d77e72f34315d1f8ce33845942a311e555bb0`, base `Qwen/Qwen3.5-4B@851bf6e806efd8d0a36b00ddf55e13ccb7b8cd0a`. Weights frozen.
- **Environment:** 2 x Tesla T4, one model copy per card, BF16 weights. Attention over more than one token is computed in FP32, because the T4 has no memory-efficient BF16 kernel for it; single-token decoding stays in BF16. Long inputs to the recurrent layers go in pieces of 2,048 tokens with the state carried over. Python `3.13.16`, Torch `2.14.1+cu126`, Transformers `5.27.1`, Accelerate `1.15.0`, NumPy `2.1.3`. Seed 42, greedy decoding, up to 256 new tokens, thinking off. Time: 5,348 s after the packages were installed, 5,565 s for the whole Kaggle run.
- **Peak memory:** 12.62 GiB on a card.
- **Data:** LoCoMo `conv-44`, QA 61-122, category 4, from the release pinned in the question. LoCoMo is by Maharana et al. under [CC BY-NC 4.0](https://github.com/snap-research/locomo/blob/main/LICENSE.txt); it is fetched and not bundled. Scores use the release's normalized, stemmed token F1.
- **State checks:** the saved memory (209,715,200 bytes, SHA-256 `b76c4afb7378db3d6017f6040b327e15a8e066447a2f20a1d7323d461f150ccd`) gave the same answer after saving and reloading, clearing it changed the answer, and its hash was the same after the evaluation on both cards.
- **Hashes:** [experiment.ipynb](experiment.ipynb) `01278240103dd7dffd18893005c6c679cefe3004b95c26370e86049c5831247f`, the file pushed as that Kaggle version. `results.json` in the Kaggle output has `bd082bb714241c1526099b0e39ee53985d9f09dc227323635fc4fbdea69e0196`.
- **AI assistance:** an AI assistant wrote the notebook, ran it and drafted this report.

## Deviations and limits

- One conversation and 62 of the 841 questions, so this supports a statement about this conversation and setup only.
- The protocol has three conditions. The other three were added after the first results of these models were known, to separate recall from answering style. They use the same questions, prompts and decoding.
- MemOnce and MemT were never run with the wrong-conversation control, so their native-minus-fresh gains are not directly comparable with the controlled differences here.
- `conv-47` has 31 sessions and `conv-44` has 28, so the two written conversations are not matched in length.
- How often FWEM reads its memory differs between questions and conditions. It read in every one of the 496 answers with memory and in none of the others.
