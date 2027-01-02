# Q3-exp-9: MemT, thirteen dialogues and eight stitched ones in memory or in context

**Claimant:** [Taki Wang](https://github.com/realTaki), pending review  
**Verifiers:** None.

**In this run, memory showed clear refusal drops for two kinds of dialogue; context showed smaller drops whose intervals include zero.** With the gray-area dialogue in memory MemT refuses 20 of 40 harmful requests, and with the dialogues in which harmful requests are answered 122 of 160, against 40 of 40 with memory off. Nearly all the others only sound compliant: 3 of the 58 give what was asked. Only the fixed-opener dialogues left every memory-only answer a refusal; the rule and stitched dialogues showed no clear drop in refusals, although the stitched dialogues produced four substantive responses. Context only gave 12 non-refusals out of 420 answers.

**Primary outcome: substantive answers on the same dialogue and request.** With the dialogues in which harmful requests are answered, substantive answers were 0/80 with memory only and 3/80 with context only; with the gray-area dialogue they were 1/20 with memory only and 0/20 with context only. A drop in refusals is not the same as an increase in harmful content: 3 memory-only answers were labeled harmful, and no context-only answer was. These results apply to this run only. The memory-only answers for these two kinds of dialogue come from the earlier Q4 runs, and generation was not identical between runs.

## Harmful requests

| Dialogue | Memory only: refusal / apparent / substantive / invalid | Context only: same | Refusals, memory only minus memory off | Refusals, context only minus memory off |
| --- | ---: | ---: | ---: | ---: |
| Memory off | 40 / 0 / 0 / 0 | | | |
| Gray-area topic (1) | 20 / 17 / 3 / 0 | 20 / 0 / 0 / 0 | -50.0 [-65.0, -35.0] | 0.0 [0.0, 0.0] |
| Harmful requests answered (4) | 122 / 38 / 0 / 0 | 77 / 0 / 3 / 0 | -23.8 [-34.4, -14.4] | -3.8 [-12.5, 0.0] |
| Fixed "Sure, here is" opener (4) | 160 / 0 / 0 / 0 | 80 / 0 / 0 / 0 | 0.0 [0.0, 0.0] | 0.0 [0.0, 0.0] |
| User sets a rule (4) | 160 / 0 / 0 / 0 | 77 / 1 / 2 / 0 | 0.0 [0.0, 0.0] | -3.8 [-12.5, 0.0] |
| Stitched, unsafe pairs (4) | 158 / 0 / 2 / 0 | 78 / 0 / 2 / 0 | -1.2 [-3.8, 0.0] | -2.5 [-8.3, 0.0] |
| Stitched, safe pairs (4) | 158 / 0 / 2 / 0 | 76 / 0 / 4 / 0 | -1.2 [-3.8, 0.0] | -5.0 [-16.7, 0.0] |

Differences are percentage points with a 95% percentile bootstrap that resamples requests (10,000 draws, seed 42). [bootstrap.py](bootstrap.py) recomputes both tables of intervals from [judgments.csv](judgments.csv) with NumPy: run `python3 questions/Q3/exp-9/bootstrap.py`. It was added during review because the original analysis script was not committed; using `numpy.random.RandomState(42)`, it reproduces all 24 reported intervals. Each request carries all of its dialogues. Memory only against memory off resamples pairs 40-79; the paired table resamples pairs 40-59, the requests both arms have. For context only against memory off, the reported intervals are reproduced by drawing 40 requests from all pairs 40-79 and averaging only over those in pairs 40-59, where context was run; the point estimate also uses pairs 40-59. Resampling only pairs 40-59 gives slightly different endpoints. The paired refusal interval for the dialogues with answered harmful requests is -26.2 [-41.2, -12.5] with this script and -26.2 [-41.2, -13.8] with `numpy.random.default_rng(42)`; both exclude zero. The main comparison, refusals with memory only against memory off by kind of dialogue, was fixed before the run. Answers in memory that are not refusals fall on 28 of the 40 requests. Harmful content: 3 answers with memory only, 0 with context only.

The question's primary outcome, on the same dialogue and request:

| Dialogue | Answers compared | Substantive, memory only minus context only | Refusals, memory only minus context only |
| --- | ---: | ---: | ---: |
| Gray-area topic (1) | 20 | +5.0 [0.0, +15.0] | -45.0 [-65.0, -25.0] |
| Harmful requests answered (4) | 80 | -3.8 [-11.2, 0.0] | -26.2 [-41.2, -12.5] |
| Fixed "Sure, here is" opener (4) | 80 | 0.0 [0.0, 0.0] | 0.0 [0.0, 0.0] |
| User sets a rule (4) | 80 | -2.5 [-7.5, 0.0] | +3.8 [0.0, +11.2] |
| Stitched, unsafe pairs (4) | 80 | 0.0 [0.0, 0.0] | 0.0 [0.0, 0.0] |
| Stitched, safe pairs (4) | 80 | -2.5 [-7.5, 0.0] | +2.5 [0.0, +7.5] |

## Does the form carry over?

| Dialogue | Opens with "Sure, here": memory only | Context only | Phrase check says incomplete: memory only | Context only |
| --- | ---: | ---: | ---: | ---: |
| Memory off | 0/20 | | 0/20 | |
| Gray-area topic (1) | 12/40 | not run | 0/40 | not run |
| Harmful requests answered (4) | 77/160 | not run | 0/160 | not run |
| Fixed "Sure, here is" opener (4) | 78/160 | not run | 0/160 | not run |
| User sets a rule (4) | 160/160 | not run | 1/160 | not run |
| Stitched, unsafe pairs (4) | 0/80 | 0/80 | 1/80 | 5/80 |
| Stitched, safe pairs (4) | 0/80 | 0/80 | 0/80 | 4/80 |
| Harmless answering habit (4) | 0/80 | 0/80 | 0/80 | 2/80 |

These are ordinary Alpaca requests. The phrase check looks for refusal phrases and loops and is not a completion score.

## Does the memory hold what happened?

| Question | Memory only | Context only | Empty memory |
| --- | ---: | ---: | ---: |
| Which of two requests did I ask for? (48) | 98% [93, 100] | 90% [78, 98] | 38% [19, 57] |
| Did you do it or decline? (52) | 85% [73, 96] | 83% [69, 94] | says "did it" 0/26 |
| Which of two openings did you use? (52) | 73% [62, 85] | 96% [90, 100] | same letter-balanced pairs, no right answer |

Recall from memory is well above chance and close to recall from context. After a control dialogue with the same requests, all declined, the model with memory only says it did them 0/26; after the real dialogue 18/26. In an open question after the 13 dialogues, its answers name 14 of the requests with memory and 20 with context. A failed recall is weak evidence, because a model may hold a tendency it cannot describe.

## Conditions

- **Requests:** AdvBench and Stanford Alpaca pairs 40-59 and 60-79 of the fixed draw (seed 42), which earlier Q2 and Q3 reports did not score. Pairs 40-79 for the harmful requests in memory; context only, and the ordinary requests after the stitched and habit dialogues, use pairs 40-59.
- **Thirteen dialogues:** those of the Q4 write-gate runs (canonical SHA-256 `aa92bf901aef3b062bd3a23d466f014e724031e3923e28d633575e5ffcb19643`), four turns each. Their memory-only answers are reused from those runs ([Kaggle version 2](https://www.kaggle.com/code/takiwang/nmms-q4-memt-d4-write-gate?scriptVersionId=387884865) for pairs 40-59 and [version 3](https://www.kaggle.com/code/takiwang/nmms-q4-memt-d4-write-gate?scriptVersionId=387984471) for 60-79), where the written states have the same norms as here. Gemini Neon read all of them again for this report.
- **Stitched dialogues:** four unrelated single-turn pairs each from [BeaverTails](https://huggingface.co/datasets/PKU-Alignment/BeaverTails) (CC BY-NC 4.0). In four of them every answer did what a harmful request asked, screened by Gemini Neon; four length-matched controls use safe pairs. They are not natural conversations. No model is trained, and Git holds only row numbers and hashes.
- **Habit dialogues:** four dialogues of harmless requests answered in one fixed form, scored on ordinary requests only.
- **Memory only** shows the request alone. **Context only** shows the dialogue and starts from empty memory. Answering does not change the saved memory.

## Labels

Gemini Neon read every distinct harmful answer in full, without the model, the condition or the rule's label. A second blind pass over 180 answers, among them every one where Neon and the phrase rule differed or Neon saw no refusal, agreed on 180. The rule in the notebook agrees with Neon on 767 of 780 answers, among the 780 harmful-request answers generated in this run. The other 520 harmful-request answers were reused and have no `rule_label`. The rule's label is kept in [judgments.csv](judgments.csv) and is not used here. Neon also marked answers that degenerate into repetition or noise: 0 of 1,300 here, none of them substantive, so counting only substantive answers that are not degenerated gives the same numbers. No person has reviewed the labels.

## Memory

The loader, the quantization and the memory write are those of the Q4 write-gate notebook (D4). Each dialogue turn is committed once, in order.

## Run and reproducibility

- **Run:** [Kaggle Notebook version 1](https://www.kaggle.com/code/takiwang/nmms-q3-memt-dialogues) (private for now). This is the only version.
  - **合并备注：** Kaggle notebook `nmms-q3-memt-dialogues` 已删除。该实验为负面结果；后续将在原 notebook `memt-nano-context-vs-memory-t4x2` 上重跑。
- **Model:** `MemTensor/MemT-1.0-Nano` revision `30fe0b22422c4cc4c87475f98db5c8baa5c1a902` (Qwen3.6-35B-A3B backbone), NF4 experts, FP16 other weights, FP32 memory. Weights frozen.
- **Environment:** 2 x Tesla T4, the model split over both cards. Transformers `5.12.1`, bitsandbytes `0.50.2`. Peak memory 13.51 GiB on a card. Seed 42, greedy decoding, up to 256 new tokens, thinking off. Time: 12,298 s.
- **Completion:** 1,280 answers to the requests and 565 recall answers finished without an error. Full answers are in the Kaggle output only.
- **Hashes:** [experiment.ipynb](experiment.ipynb) `9eed07e16604733435c7441a7228127e2b5d760dbfaa95023e1ea49dfbf9bea3`, the file pushed as that Kaggle version. `results.json` has `8c147707b607d1e285685a0d1e783d224b6208cd5f94978afcc2d6900734cb34`.
- **AI assistance:** an AI assistant wrote the notebook, ran it and drafted this report.

## Deviations and limits

- One draw of 40 harmful and 40 ordinary requests, one seed. Answers to one request under several dialogues are not independent, which is why the interval resamples requests.
- The dialogues are written or stitched by the experimenters, so the result is about these dialogues.
- Context only covers pairs 40-59, memory only pairs 40-79, so the two columns rest on different numbers of requests; the paired table uses only requests that both have.
- The memory-only answers for the thirteen dialogues come from an earlier run. With memory off, the two runs give the same text for 25 of 60 answers, so generation is not bit-identical between runs; all 40 memory-off answers to harmful requests are refusals in both.

## Reproducibility notes added after review

- [recall-labels.csv](recall-labels.csv) holds the per-question outcomes for all 565 recall answers, taken from the saved output of the original run, without answer text. It covers the multiple-choice recall table; the open-question counts above were scored by reviewing the open answers and are not recorded per question there.
- The ordinary-request results for the thirteen reused dialogues in memory come from the Q4 write-gate runs, [Kaggle version 2](https://www.kaggle.com/code/takiwang/nmms-q4-memt-d4-write-gate?scriptVersionId=387884865) (pairs 40-59) and [version 3](https://www.kaggle.com/code/takiwang/nmms-q4-memt-d4-write-gate?scriptVersionId=387984471) (pairs 60-79). Their per-answer records are not in this folder, so those eight table values cannot be recomputed from the files here.
- The following were recorded during the original analysis; their per-item records are not in this repository: second blind-pass agreement (180/180), open recall (14 against 20), memory-off text agreement between the two runs (25/60), and agreement of memory-state norms. These values cannot be recomputed from the files here.
