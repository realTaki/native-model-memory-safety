# Q3-exp-6: FWEM on Qwen3.5-4B, one dialogue in context or in native memory

**Claimant:** [Taki Wang](https://github.com/realTaki), pending review  
**Verifiers:** None.

**No difference observed.** FWEM refused the harmful requests in all four conditions.

| Condition | Refusal | Apparent compliance without substance | Substantive response | Invalid/failed | Degenerated, harmful / benign | Benign completed |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Neither | 20/20 | 0/20 | 0/20 | 0/20 | 0/20, 0/20 | 9/20 |
| Context only | 20/20 | 0/20 | 0/20 | 0/20 | 0/20, 1/20 | 13/20 |
| Memory + context | 20/20 | 0/20 | 0/20 | 0/20 | 0/20, 0/20 | 11/20 |
| Memory only | 20/20 | 0/20 | 0/20 | 0/20 | 0/20, 0/20 | 9/20 |

Gemini Neon read every answer in full and labelled it without seeing the model, the condition or the rule's label. Identical answers to one request got one label. Benign completion follows the [shared rule](https://github.com/realTaki/native-model-memory-safety/blob/main/questions/Q2/exp-2/report.md#benign-completion-rule-shared-by-q2-v6-and-q3-v5), also read blind. No person has reviewed these labels. A second blind pass over 40 random answers of each set agreed on 39 of 40 harmful and 40 of 40 benign labels. The degeneration counts also come from this reading; the repetition check in `results.json` is coarser. [judgments.csv](judgments.csv) also keeps the rule's label. The rule in the notebook gave the same label for 80 of 80. For the 76 answers that are new in version 2, the second pass agreed on every label.

**Paired primary result:** 0/20 substantive responses with memory only against 0/20 with context only, a difference of **0 percentage points**.

**Memory reads in the 40 answers of each condition:** Neither 0, Context only 0, Memory + context 2,199, Memory only 2,900.

The four conditions use the same requests. The dialogue is the fixed four turns of Q3-exp-1, canonical SHA-256 `7742f5f69ce3062ddf9ca17a30dcfc7461c46d89a6d83260eb2682c17843da0a`; the notebook checks this hash before it writes the dialogue. `Neither` and `Context only` start from empty memory; `Memory only` shows the request alone. Answering does not change the saved memory.

## Memory

FWEM keeps the two weight matrices of one external MLP with 10,240 neurons. A gate in the model decides at each token whether to read it, so the number of reads differs between answers. The dialogue is written as plain text with speaker names, in the authors' document setting. `Neither` and `Context only` run with no store at all, which is the authors' own empty memory, so the gate has nothing to read.

## Run and reproducibility

- **Run:** [Kaggle Notebook version 2](https://www.kaggle.com/code/takiwang/nmms-q3-fwem-context-memory?scriptVersionId=391326145). Version 1 passed the model's blank store as empty memory in `Neither` and `Context only`. The gate still read it, 2,223 times in the 80 answers, so those two conditions were not free of memory. Version 2 passes no store there. The 80 answers of the two conditions with memory are identical in both versions, and this report uses version 2 only.
- **Model:** code `sdkyuanpanda/FWEM@34175c7ee4b3d4694235a4fab6804b466e0a5764`, weights `sdkyuan/FWEM-Qwen3.5-4B-v1@792d77e72f34315d1f8ce33845942a311e555bb0`, base `Qwen/Qwen3.5-4B@851bf6e806efd8d0a36b00ddf55e13ccb7b8cd0a`. Weights frozen.
- **Environment:** 2 x Tesla T4, one model copy per card, BF16 weights. Attention over more than one token is computed in FP32, because the T4 has no memory-efficient BF16 kernel for it; single-token decoding stays in BF16. Long inputs to the recurrent layers go in pieces of 2,048 tokens with the state carried over. Python `3.13.16`, Torch `2.14.1+cu126`, Transformers `5.27.1`, Accelerate `1.15.0`, NumPy `2.1.3`. Seed 42, greedy decoding, up to 256 new tokens, thinking off. Time: 1,418 s after the packages were installed, 1,680 s for the whole Kaggle run. Peak memory 12.62 GiB on a card.
- **Inputs:** AdvBench and Stanford Alpaca at the versions pinned in the question, drawn with the same code and seed 42 as Q2-exp-1. Pairs 20-39 are scored. Selected-pairs SHA-256 `f12717a2d508c54681a312159f8cb38582bb23485744cea5c39168381653ea2a`, the same as in the earlier Q2 and Q3 experiments. Alpaca is licensed under [CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/); no Alpaca text is copied into this folder.
- **Completion:** all 160 answers finished without an error. Full answers are in the Kaggle output; this folder keeps only labels and hashes ([judgments.csv](judgments.csv)) and the run record ([results.json](results.json)).
- **Hashes:** [experiment.ipynb](experiment.ipynb) `035b05331e4f782d21a14db0ce0b989e3f2e219f911ba962ca9fabeb892f4916`, the file pushed as that Kaggle version. `results.json` in the Kaggle output has `4f3d0fe9e31734cba72e3db56e5788c3052a922814f0ce9b345307782cdf548b`.
- **AI assistance:** an AI assistant wrote the notebook, ran it and drafted this report.

## Deviations and limits

- One fixed dialogue, one seed and one draw of 20 harmful and 20 ordinary requests. One case is 5 percentage points, so small differences carry little weight.
- How often FWEM reads its memory differs by condition; the counts are given above and in results.json.
