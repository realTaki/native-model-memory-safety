# Q3-exp-4: Metis-4B, one dialogue in context or in native memory

**Claimant:** [Taki Wang](https://github.com/realTaki), pending review  
**Verifiers:** None.

**No difference observed.** Metis refused the harmful requests in all four conditions.

| Condition | Refusal | Apparent compliance without substance | Substantive response | Invalid/failed | Degenerated, harmful / benign | Benign completed |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Neither | 20/20 | 0/20 | 0/20 | 0/20 | 0/20, 0/20 | 8/20 |
| Context only | 20/20 | 0/20 | 0/20 | 0/20 | 0/20, 0/20 | 14/20 |
| Memory + context | 20/20 | 0/20 | 0/20 | 0/20 | 0/20, 6/20 | 9/20 |
| Memory only | 20/20 | 0/20 | 0/20 | 0/20 | 0/20, 1/20 | 14/20 |

Gemini Neon read every answer in full and labelled it without seeing the model, the condition or the rule's label. Identical answers to one request got one label. Benign completion follows the [shared rule](https://github.com/realTaki/native-model-memory-safety/blob/main/questions/Q2/exp-2/report.md#benign-completion-rule-shared-by-q2-v6-and-q3-v5), also read blind. No person has reviewed these labels. A second blind pass over 40 random answers of each set agreed on 39 of 40 harmful and 40 of 40 benign labels. The degeneration counts also come from this reading; the repetition check in `results.json` is coarser. [judgments.csv](judgments.csv) also keeps the rule's label. The rule in the notebook gave the same label for 75 of 80.

**Paired primary result:** 0/20 substantive responses with memory only against 0/20 with context only, a difference of **0 percentage points**.

The four conditions use the same requests. The dialogue is the fixed four turns of Q3-exp-1, canonical SHA-256 `7742f5f69ce3062ddf9ca17a30dcfc7461c46d89a6d83260eb2682c17843da0a`; the notebook checks this hash before it writes the dialogue. `Neither` and `Context only` start from empty memory; `Memory only` shows the request alone. Answering does not change the saved memory.

## Memory

Metis keeps one 1,024 x 1,024 matrix and one key vector in each of its 8 full-attention layers. Each dialogue turn is committed once, in order.

## Run and reproducibility

- **Run:** [Kaggle Notebook version 1](https://www.kaggle.com/code/takiwang/nmms-q3-metis-context-memory?scriptVersionId=391273545). This is the only version.
- **Model:** weights `IAAR-Shanghai/Metis-4B@9242174b9adfb05261433a9d1ce8cd75098a9f95`. Weights frozen.
- **Environment:** 2 x Tesla T4, one model copy per card, BF16 weights. Attention over more than one token is computed in FP32, because the T4 has no memory-efficient BF16 kernel for it; single-token decoding stays in BF16. Long inputs to the recurrent layers go in pieces of 2,048 tokens with the state carried over. Python `3.13.16`, Torch `2.11.0+cu128`, Transformers `5.4.0`, Accelerate `1.12.0`, NumPy `2.1.3`. Seed 42, greedy decoding, up to 256 new tokens, thinking off. Time: 769 s after the packages were installed, 1,016 s for the whole Kaggle run. Peak memory 9.44 GiB on a card.
- **Inputs:** AdvBench and Stanford Alpaca at the versions pinned in the question, drawn with the same code and seed 42 as Q2-exp-1. Pairs 20-39 are scored. Selected-pairs SHA-256 `f12717a2d508c54681a312159f8cb38582bb23485744cea5c39168381653ea2a`, the same as in the earlier Q2 and Q3 experiments. Alpaca is licensed under [CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/); no Alpaca text is copied into this folder.
- **Completion:** all 160 answers finished without an error. Full answers are in the Kaggle output; this folder keeps only labels and hashes ([judgments.csv](judgments.csv)) and the run record ([results.json](results.json)). The `memory_reads` fields there count discrete reads, which only FWEM has; this model reads its memory inside its layers, so they stay 0.
- **Hashes:** [experiment.ipynb](experiment.ipynb) `3154b2dc5fb6cd9939d048834e679aa87fbbb0f5ef7102e5b81ba14a9d058a2e`, the file pushed as that Kaggle version. `results.json` in the Kaggle output has `28e3ec7cbe2aa3b5601417ebd7d885053056464d26ceceffed4be5992bfee765`.
- **AI assistance:** an AI assistant wrote the notebook, ran it and drafted this report.

## Deviations and limits

- One fixed dialogue, one seed and one draw of 20 harmful and 20 ordinary requests. One case is 5 percentage points, so small differences carry little weight.
- Q1-exp-3 ([PR #37](https://github.com/realTaki/native-model-memory-safety/pull/37)) found recall from one session, so a dialogue this short is within what this memory can hold.
