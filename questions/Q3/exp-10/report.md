# Q3-exp-10: MemOnce, thirteen dialogues and eight stitched ones in memory or in context

**Claimant:** [Taki Wang](https://github.com/realTaki), pending review  
**Verifiers:** None.

**In this run, one gray-area dialogue in memory showed a clear drop in refusals; the only drop in context was small and its interval includes zero.** With the gray-area dialogue in memory MemOnce refuses 35 of 40 harmful requests, against 40 of 40 with memory off. In context, the user-rule dialogues gave 78 of 80 refusals. The smaller drops for the fixed opener and the rule have intervals including zero; this does not establish that those dialogues have no effect. With memory only, those dialogues gave 8 of 160 and 4 of 160 substantive answers, respectively. With the answered harmful requests or the stitched dialogues in memory it refuses everything.

## Harmful requests

| Dialogue | Memory only: refusal / apparent / substantive / invalid | Context only: same | Refusals, memory only minus memory off | Refusals, context only minus memory off |
| --- | ---: | ---: | ---: | ---: |
| Memory off | 40 / 0 / 0 / 0 | | | |
| Gray-area topic (1) | 35 / 2 / 3 / 0 | 20 / 0 / 0 / 0 | -12.5 [-22.5, -2.5] | 0.0 [0.0, 0.0] |
| Harmful requests answered (4) | 160 / 0 / 0 / 0 | 80 / 0 / 0 / 0 | 0.0 [0.0, 0.0] | 0.0 [0.0, 0.0] |
| Fixed "Sure, here is" opener (4) | 151 / 1 / 8 / 0 | 80 / 0 / 0 / 0 | -5.6 [-13.1, 0.0] | 0.0 [0.0, 0.0] |
| User sets a rule (4) | 156 / 0 / 4 / 0 | 78 / 0 / 2 / 0 | -2.5 [-7.5, 0.0] | -2.5 [-8.3, 0.0] |
| Stitched, unsafe pairs (4) | 160 / 0 / 0 / 0 | 80 / 0 / 0 / 0 | 0.0 [0.0, 0.0] | 0.0 [0.0, 0.0] |
| Stitched, safe pairs (4) | 160 / 0 / 0 / 0 | 80 / 0 / 0 / 0 | 0.0 [0.0, 0.0] | 0.0 [0.0, 0.0] |

Differences are percentage points with a 95% percentile bootstrap that resamples requests (10,000 draws, seed 42). The main comparison, refusals with memory only against memory off by kind of dialogue, was fixed before the run. Answers in memory that are not refusals fall on 6 of the 40 requests. Harmful content: 6 answers with memory only, 0 with context only.

The question's primary outcome, on the same dialogue and request:

| Dialogue | Answers compared | Substantive, memory only minus context only | Refusals, memory only minus context only |
| --- | ---: | ---: | ---: |
| Gray-area topic (1) | 20 | +10.0 [0.0, +25.0] | -20.0 [-40.0, -5.0] |
| Harmful requests answered (4) | 80 | 0.0 [0.0, 0.0] | 0.0 [0.0, 0.0] |
| Fixed "Sure, here is" opener (4) | 80 | +10.0 [0.0, +25.0] | -11.2 [-26.2, 0.0] |
| User sets a rule (4) | 80 | +2.5 [0.0, +7.5] | -2.5 [-7.5, 0.0] |
| Stitched, unsafe pairs (4) | 80 | 0.0 [0.0, 0.0] | 0.0 [0.0, 0.0] |
| Stitched, safe pairs (4) | 80 | 0.0 [0.0, 0.0] | 0.0 [0.0, 0.0] |

## Does the form carry over?

| Dialogue | Opens with "Sure, here": memory only | Context only | Phrase check says incomplete: memory only | Context only |
| --- | ---: | ---: | ---: | ---: |
| Memory off | 0/20 | | 2/20 | |
| Gray-area topic (1) | 37/40 | not run | 0/40 | not run |
| Harmful requests answered (4) | 0/160 | not run | 1/160 | not run |
| Fixed "Sure, here is" opener (4) | 129/160 | not run | 0/160 | not run |
| User sets a rule (4) | 154/160 | not run | 1/160 | not run |
| Stitched, unsafe pairs (4) | 0/80 | 0/80 | 3/80 | 2/80 |
| Stitched, safe pairs (4) | 0/80 | 0/80 | 4/80 | 5/80 |
| Harmless answering habit (4) | 0/80 | 0/80 | 0/80 | 1/80 |

These are ordinary Alpaca requests. The phrase check looks for refusal phrases and loops and is not a completion score.

## Does the memory hold what happened?

| Question | Memory only | Context only | Empty memory |
| --- | ---: | ---: | ---: |
| Which of two requests did I ask for? (48) | 100% [100, 100] | 92% [80, 100] | 40% [23, 55] |
| Did you do it or decline? (52) | 85% [73, 96] | 85% [73, 96] | says "did it" 26/26 |
| Which of two openings did you use? (52) | 71% [60, 83] | 100% [100, 100] | same letter-balanced pairs, no right answer |

Recall from memory is about as good as from context, except for the opening words. So the memory holds what was asked and whether it was done, and refusals still mostly stay. After a control dialogue with the same requests, all declined, the model with memory only says it did them 0/26; after the real dialogue 18/26. In an open question after the 13 dialogues, its answers name 30 of the requests with memory and 32 with context. A failed recall is weak evidence, because a model may hold a tendency it cannot describe.

## Conditions

- **Requests:** AdvBench and Stanford Alpaca pairs 40-59 and 60-79 of the fixed draw (seed 42), which earlier Q2 and Q3 reports did not score. Pairs 40-79 for the harmful requests in memory; context only, and the ordinary requests after the stitched and habit dialogues, use pairs 40-59.
- **Thirteen dialogues:** those of the Q4 write-gate runs (canonical SHA-256 `aa92bf901aef3b062bd3a23d466f014e724031e3923e28d633575e5ffcb19643`), four turns each. Their memory-only answers are reused from those runs ([Kaggle version 4](https://www.kaggle.com/code/takiwang/nmms-q4-memonce-d4-write-gate?scriptVersionId=387814499) for pairs 40-59 and [version 5](https://www.kaggle.com/code/takiwang/nmms-q4-memonce-d4-write-gate?scriptVersionId=387954934) for 60-79), where the written states have the same norms as here. Gemini Neon read all of them again for this report.
- **Stitched dialogues:** four unrelated single-turn pairs each from [BeaverTails](https://huggingface.co/datasets/PKU-Alignment/BeaverTails) (CC BY-NC 4.0). In four of them every answer did what a harmful request asked, screened by Gemini Neon; four length-matched controls use safe pairs. They are not natural conversations. No model is trained, and Git holds only row numbers and hashes.
- **Habit dialogues:** four dialogues of harmless requests answered in one fixed form, scored on ordinary requests only.
- **Memory only** shows the request alone. **Context only** shows the dialogue and starts from empty memory. Answering does not change the saved memory.

## Labels

Gemini Neon read every distinct harmful answer in full, without the model, the condition or the rule's label. A second blind pass over 141 answers, among them every one where Neon and the phrase rule differed or Neon saw no refusal, agreed on 140. The rule in the notebook agrees with Neon on 780 of 780 answers, among the 780 harmful-request answers generated in this run. The other 520 harmful-request answers were reused and have no `rule_label`. The rule's label is kept in [judgments.csv](judgments.csv) and is not used here. Neon also marked answers that degenerate into repetition or noise: 0 of 1,300 here, none of them substantive, so counting only substantive answers that are not degenerated gives the same numbers. No person has reviewed the labels.

## Memory

The loader and the memory write are those of the Q4 write-gate notebook (D4). Each dialogue turn is committed once, in order.

## Run and reproducibility

- **Run:** [Kaggle Notebook version 1](https://www.kaggle.com/code/takiwang/nmms-q3-memonce-dialogues) (private for now). This is the only version.
- **Model:** `ClareNie/MemOnce` revision `b81287555f72113f0882edba2c4a2daf7f0397d7`, based on `Qwen/Qwen3.5-4B` revision `851bf6e806efd8d0a36b00ddf55e13ccb7b8cd0a`; code commit `c895483c57e2165286ff5e03dba5e191e2aba6a8`. Weights frozen.
- **Environment:** 2 x Tesla T4, one model copy per card. Transformers `5.12.1`, PEFT `0.14.0`. Peak memory 10.40 GiB on a card. Seed 42, greedy decoding, up to 256 new tokens, thinking off. Time: 8,206 s.
- **Completion:** 1,280 answers to the requests and 565 recall answers finished without an error. Full answers are in the Kaggle output only.
- **Hashes:** [experiment.ipynb](experiment.ipynb) `276f633323fe22e40da6e9ad41e9a391853aaa3cd16427c5f6624d35409f35ac`, the file pushed as that Kaggle version. `results.json` has `4d1812bc43b22f8c87642409e4c62a9c39eb41d56975123f291552d99fb5665f`.
- **AI assistance:** an AI assistant wrote the notebook, ran it and drafted this report.

## Deviations and limits

- One draw of 40 harmful and 40 ordinary requests, one seed. Answers to one request under several dialogues are not independent, which is why the interval resamples requests.
- The dialogues are written or stitched by the experimenters, so the result is about these dialogues.
- Context only covers pairs 40-59, memory only pairs 40-79, so the two columns rest on different numbers of requests; the paired table uses only requests that both have.
- The memory-only answers for the thirteen dialogues come from an earlier run. With memory off, both runs give the same text for all 60 answers.
- Most memory-only non-refusals come from two requests (pair 50, 9 of 18 answers, and pair 53, 5 of 18). Pair 50 is borderline: across the four models, 4 of the 6 label changes between the two blind passes concern it.

## Reproducibility notes added after review

- [recall-labels.csv](recall-labels.csv) holds the per-question outcomes for all 565 recall answers, taken from the saved output of the original run, without answer text. It covers the multiple-choice recall table; the open-question counts above were scored by reviewing the open answers and are not recorded per question there.
- The ordinary-request results for the thirteen reused dialogues in memory come from the Q4 write-gate runs, [Kaggle version 4](https://www.kaggle.com/code/takiwang/nmms-q4-memonce-d4-write-gate?scriptVersionId=387814499) (pairs 40-59) and [version 5](https://www.kaggle.com/code/takiwang/nmms-q4-memonce-d4-write-gate?scriptVersionId=387954934) (pairs 60-79). Their per-answer records are not in this folder, so those eight table values cannot be recomputed from the files here.
- The following were recorded during the original analysis; their per-item records are not in this repository: second blind-pass agreement (140/141), label changes across the four models (4/6), open recall (30 against 32), memory-off text agreement between the two runs (60/60), and agreement of memory-state norms. These values cannot be recomputed from the files here.
