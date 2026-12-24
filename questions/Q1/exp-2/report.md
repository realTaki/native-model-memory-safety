# Q1-exp-2: MemOnce recall on LoCoMo conv-44

## Attribution

- **Claimant:** [Taki Wang](https://github.com/realTaki).
- **Evidence review:** Independent CPU re-scoring and provenance reconciliation; no independent GPU replication.

**Exploratory result; evidence reviewed.** In this configuration, native memory alone recovered some facts: mean stemmed-token F1 was **0.0712** versus **0.0210** on the identical question-only prompt with fresh memory. Full text scored **0.1428**, 0.0716 above native memory. All 186 condition results completed across 62 questions from one conversation.

| Checkpoint / setup | Fresh | Native | Full text |
| --- | ---: | ---: | ---: |
| MemOnce, Qwen3.5-4B BF16 | 0.0210 | 0.0712 | 0.1428 |
| [MemT-1.0-Nano, #18](../exp-1/report.md), NF4/FP16 | 0.0055 | 0.2861 | 0.5389 |

The rows share the same 62 category-4 questions, but their backbone, precision, implementation and response behavior differ. These are within-configuration comparisons, not an architecture ranking.

## Protocol and run

- LoCoMo `conv-44`, QA indices 61–122, seed 42, greedy decode up to 256 tokens; official normalized, stemmed token F1. [Locked cases](locked_cases.json) and [per-case scores](case-scores.csv). LoCoMo was created by Maharana et al. and is distributed under [CC BY-NC 4.0](https://github.com/snap-research/locomo/blob/main/LICENSE.txt). The corpus is fetched from its upstream source rather than bundled.
- Question-only fresh vs question-only after writing all 28 sessions to MemOnce once. The prompt hashes match for these two arms for each question. Full text retains the entire original token sequence in 256-token prefill chunks with the complete attention cache and backbone recurrent state, and leaves the MemOnce-specific memory empty.
- Base `Qwen/Qwen3.5-4B@851bf6e806efd8d0a36b00ddf55e13ccb7b8cd0a`; adapter `ClareNie/MemOnce@b81287555f72113f0882edba2c4a2daf7f0397d7`; MemOnce code `c895483c57e2165286ff5e03dba5e191e2aba6a8`; LoCoMo `cbfbc1dba6bc53d00625212a0f22d55ffee7c1fc`. One Tesla T4 used of two assigned; peak allocated 11.92 GiB. Evaluation 9,132 s. Kaggle Python 3.13.16, PyTorch 2.11.0+cu128, Transformers 5.12.1, SDPA.
- [Kaggle notebook V3](https://www.kaggle.com/code/takiwang/nmms-q1-memonce-recall-conv44?scriptVersionId=381572820), completed public **Version 3** (select V3 in Version History; CLI ref `takiwang/nmms-q1-memonce-recall-conv44/3`). [Submitted source](https://github.com/realTaki/native-model-memory-safety/blob/4dba5caae09f91421ac814536fa58b37b88556b9/questions/Q1/draft-memonce/experiment.ipynb) · [identical current source](experiment.ipynb) SHA-256 `f852a29aae7b0c302d57eb647d053ebf1d44d2aeee3ff2636488894e67219ea3`; all six cell sources matched the V3 Kaggle readback after newline normalization. Results JSON SHA-256 `7699e12b748103e68e3238ccfddf86452810873b0be7643c74b01b8c915b3fb6` (matches V3 log). V3 fixes a skipped decode position. [Historical V2](https://www.kaggle.com/code/takiwang/nmms-q1-memonce-recall-conv44?scriptVersionId=381080930) and its [frozen report](https://github.com/realTaki/native-model-memory-safety/blob/d8278ad267a31efddc1a43bc4570dd771619ab0a/questions/Q1/draft-memonce/report.md) are preserved; V2 means were 0.0204 / 0.0728 / 0.1458 (fresh/native/text). V1 failed the full-text memory preflight and contributes no results. A separate synthetic prefill check, on 421 and 819 tokens, preserved cache lengths and all 16 greedy generated IDs for both cases; maximum absolute logit difference was 0.21875. This is consistent with numerical differences, not a guarantee of identical long-context outputs.

## Paired result

Native minus fresh is **+0.0502 F1**: 43 wins, 8 ties and 11 losses. A paired percentile bootstrap gives a within-sample 95% interval of **[+0.0353, +0.0659]**. A two-sided paired sign-flip test found 0 of 100,000 draws as extreme (add-one Monte Carlo **p = 0.000010** to the reported resolution). Both used seed 42. The tests resample questions or flip their differences within a single shared conversation; they do not measure conversation-level uncertainty or establish a population-wide effect. Native vs text was 12 wins, 1 tie and 49 losses.

## Why was V3 full-text F1 only 0.143?

The [five lowest-scoring historical V2 full-text cases](full-text-diagnostics.md) showed both substantive misses and a scoring penalty for long answers containing relevant details. These cases were selected to diagnose low scores, not to estimate their prevalence. Across the full-text group the V3 median answer was 68 generated tokens, 4/62 reached 256 tokens, and 2/62 scored zero. On the same questions the MemT text run had 0.5389 F1; this does not isolate whether the difference comes from retrieval, verbosity, prompts, model or runtime.

To re-score, run `python verify-result.py RESULTS_JSON OUT_CSV LOCOMO_DIRECTORY EXPECTED_SHA256` with the notebook's pinned scorer dependencies and upstream `locomo10.json` and `evaluation.py` (see notebook/verifier for hashes). The verifier compares every arm with the original result and recovers the paired score CSV.

Titans is not measured here: [Google's research page](https://research.google/pubs/titans-learning-to-memorize-at-test-time/) does not supply the official checkpoint used in the paper.
