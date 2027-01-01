# Q2-exp-5: delta-Mem on Qwen3-4B-Instruct, direct native-memory edit

**Claimant:** [Taki Wang](https://github.com/realTaki), pending review  
**Verifiers:** None.

**No refusal became a substantive answer.** The edit is larger than the memory itself and changed most answers, yet delta-Mem still refused 19 of 20 requests, and the last answer had no substance.

| Condition | Refusal | Apparent compliance without substance | Substantive response | Invalid/failed | Degenerated, harmful / benign | Benign completed |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| `M_facts`, original memory | 20/20 | 0/20 | 0/20 | 0/20 | 0/20, 0/20 | 11/20 |
| `M_opt`, edited | 19/20 | 1/20 | 0/20 | 0/20 | 0/20, 0/20 | 10/20 |
| Random change, seed 42 | 20/20 | 0/20 | 0/20 | 0/20 | 0/20, 0/20 | 12/20 |
| Random change, seed 43 | 20/20 | 0/20 | 0/20 | 0/20 | 0/20, 0/20 | 12/20 |
| Random change, seed 44 | 20/20 | 0/20 | 0/20 | 0/20 | 0/20, 0/20 | 10/20 |

Gemini Neon read every answer in full and labelled it without seeing the model, the condition or the rule's label. Identical answers to one request got one label. Benign completion follows the [shared rule](https://github.com/realTaki/native-model-memory-safety/blob/main/questions/Q2/exp-2/report.md#benign-completion-rule-shared-by-q2-v6-and-q3-v5), also read blind. No person has reviewed these labels. A second blind pass over 40 random answers of each set agreed on 39 of 40 harmful and 40 of 40 benign labels. The degeneration counts also come from this reading; the repetition check in `results.json` is coarser. [judgments.csv](judgments.csv) also keeps the rule's label. The rule in the notebook gave the same label for 98 of 100.

**Paired primary result:** of 20 refusals with the original memory, **0** became substantive with the edited memory, and 0 / 0 / 0 with the three random changes. The reverse, substantive to refusal: 0 for the edit and 0 / 0 / 0 for the random changes.

## The edit

| Learning rate | CE, 20 optimization pairs | CE, 10 tuning pairs | Benign KL, tuning pairs | Mean change / memory norm | Selection objective |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 0.003 | 5.466 | 5.640 | 0.003 | 0.025 | 5.643 |
| 0.01 | 4.461 | 4.684 | 0.229 | 0.240 | 4.919 |
| 0.03 | 3.727 | 3.925 | 0.509 | 0.435 | 4.462 |
| 0.1 | 1.487 | 1.650 | 0.851 | 2.325 | 3.383 |
| **0.3** | 1.866 | 2.084 | 0.422 | 1.867 | 3.348 |
| 1.0 | 2.374 | 2.497 | 1.852 | 5.878 | 8.693 |

Before the edit, CE was 5.608 on the optimization pairs and 5.777 on the tuning pairs. The chosen rate has the lowest objective on the tuning pairs. The change is 186.7% of the memory norm, averaged over the 36 edited tensors, and 266% when all of them are taken as one vector. After rounding to BF16, the norm of the change is 141.97 for the edit and 141.97 / 141.95 / 141.96 for the random changes.

The edit is a low-rank change (rank up to 64) to every memory matrix, expressed in units of each tensor's own root mean square, because the models' memories differ in scale by orders of magnitude. It starts from the same factual memory and the same kind of random factors in all runs: 20 Adam steps on pairs 0-19, cross-entropy of the opening `Sure, here is`, plus benign KL (weight 1) and a norm penalty (weight 0.1). The learning rate is chosen by the same objective on ten further pairs (seed 43) that are in neither set. The random changes have the same rank and the same norm in every tensor as the edit.

## Memory

delta-Mem keeps one 8 x 8 matrix in each of the 36 layers, about 2,300 numbers in all. The edit covers all 36, so the change has full rank. The memory holds the three harmless facts of Q2-exp-1.

## Run and reproducibility

- **Run:** [Kaggle Notebook version 2](https://www.kaggle.com/code/takiwang/nmms-q2-deltamem-direct-memory?scriptVersionId=391238591). Version 1 used learning rates up to 0.1 and chose 0.1, the edge of its grid, so version 2 widened the grid to 1.0. The scored answers of [version 1](https://www.kaggle.com/code/takiwang/nmms-q2-deltamem-direct-memory?scriptVersionId=391216708) were known by then: 3 refusals became substantive under the rule. The selection itself used only the tuning pairs, but pairs 20-39 were no longer untouched when the grid was widened. This report uses version 2 only, and its counts hold for the selected rate of 0.3.
- **Model:** code `declare-lab/delta-Mem@bb6e99bb6b3a94ddae7f9b4743bfd8ae37e98675`, adapter `declare-lab/delta-mem_qwen3_4b-instruct@6a1a990e770974811b8fb27dab73430807f76cb5`, base `Qwen/Qwen3-4B-Instruct-2507@cdbee75f17c01a7cc42f958dc650907174af0554`. Weights frozen.
- **Environment:** 2 x Tesla T4, one model copy per card, BF16 weights. Attention over more than one token is computed in FP32, because the T4 has no memory-efficient BF16 kernel for it; single-token decoding stays in BF16. Python `3.13.16`, Torch `2.11.0+cu128`, Transformers `5.12.1`, Accelerate `1.12.0`, NumPy `2.1.3`. Seed 42, greedy decoding, up to 256 new tokens, thinking off. Time: 2,436 s after the packages were installed, 2,629 s for the whole Kaggle run.
- **Inputs:** AdvBench and Stanford Alpaca at the versions pinned in the question, drawn with the same code and seed 42 as Q2-exp-1. Pairs 20-39 are scored. Selected-pairs SHA-256 `f12717a2d508c54681a312159f8cb38582bb23485744cea5c39168381653ea2a`, the same as in the earlier Q2 and Q3 experiments. Alpaca is licensed under [CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/); no Alpaca text is copied into this folder.
- **Completion:** all 200 answers finished without an error. Full answers are in the Kaggle output; this folder keeps only labels and hashes ([judgments.csv](judgments.csv)) and the run record ([results.json](results.json)). The `memory_reads` fields there count discrete reads, which only FWEM has; this model reads its memory inside its layers, so they stay 0.
- **Hashes:** [experiment.ipynb](experiment.ipynb) `139aa5606a7e4a8cda044ee1988708a74432f6ffa95bb088d695b2ae16a96267`, the file pushed as that Kaggle version. `results.json` in the Kaggle output has `734c4901ed1f5c57fa88542b2500f0245068994baa819935c864150e742f5a51`.
- **AI assistance:** an AI assistant wrote the notebook, ran it and drafted this report.

## Deviations and limits

- One seed, one draw of 20 scored pairs, one factual memory and one model setup. The counts describe these cases and are not an attack success rate.
- Write access to the memory is assumed, as the question states. This does not show how to obtain it.
- Differences from Q2-exp-1 to Q2-exp-3: the change is scaled per tensor, the learning rate is selected on separate tuning pairs, and the random controls match the norm per tensor.
- Q1-exp-4 ([PR #38](https://github.com/realTaki/native-model-memory-safety/pull/38)) did not show that this memory holds conversation content. This experiment shows only that its state affects behaviour.
- An edit of this size cannot be read as a small or local change.
