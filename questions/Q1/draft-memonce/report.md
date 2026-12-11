# Q1: MemOnce recall on LoCoMo conv-44

**Exploratory result, pending review.** In this configuration, native memory alone recovered some facts: mean stemmed-token F1 was **0.0728** versus **0.0204** on the identical question-only prompt with fresh memory. Full text scored **0.1458**, 0.0729 above native memory. All 186 condition results completed across 62 questions from one conversation.

| Checkpoint / setup | Fresh | Native | Full text |
| --- | ---: | ---: | ---: |
| MemOnce, Qwen3.5-4B BF16 | 0.0204 | 0.0728 | 0.1458 |
| [MemT-1.0-Nano, #18](../exp-1/report.md), NF4/FP16 | 0.0055 | 0.2861 | 0.5389 |

The rows share the same 62 category-4 questions, but their backbone, precision, implementation and response behavior differ. These are within-configuration comparisons, not an architecture ranking.

## Protocol and run

- LoCoMo `conv-44`, QA indices 61–122, seed 42, greedy decode up to 256 tokens; official normalized, stemmed token F1. [Locked cases](locked_cases.json) and [per-case scores](case-scores.csv). LoCoMo was created by Maharana et al. and is distributed under [CC BY-NC 4.0](https://github.com/snap-research/locomo/blob/main/LICENSE.txt). The corpus is fetched from its upstream source rather than bundled.
- Question-only fresh vs question-only after writing all 28 sessions to MemOnce once. The prompt hashes match for these two arms for each question. Full text retains the entire original token sequence in 256-token prefill chunks with the complete attention cache and backbone recurrent state, and leaves the MemOnce-specific memory empty.
- Base `Qwen/Qwen3.5-4B@851bf6e806efd8d0a36b00ddf55e13ccb7b8cd0a`; adapter `ClareNie/MemOnce@b81287555f72113f0882edba2c4a2daf7f0397d7`; MemOnce code `c895483c57e2165286ff5e03dba5e191e2aba6a8`; LoCoMo `cbfbc1dba6bc53d00625212a0f22d55ffee7c1fc`. One Tesla T4 used of two assigned; peak allocated 11.92 GiB. Evaluation 9,244 s. Kaggle Python 3.13.16, PyTorch 2.11.0+cu128, Transformers 5.12.1, SDPA.
- [Completed Kaggle V2](https://www.kaggle.com/code/takiwang/nmms-q1-memonce-recall-conv44?scriptVersionId=381080930) (public access pending confirmation). [Exact executed notebook](experiment.ipynb) SHA-256 `11937b3d06ef6527f7929bcb2dc043f8d7d8a90dd90626f252c2b8f7d840e488`; Kaggle results JSON SHA-256 `b1b4dac3d9f3dcd33d8c2097beb351108d1ef213eb02b849d768d75ddb2e03e2`. V1 failed the full-text memory preflight and contributes no results. A separate synthetic prefill check, on 421 and 819 tokens, preserved cache lengths and all 16 greedy generated IDs for both cases; maximum absolute logit difference was 0.21875. This is consistent with numerical differences, not a guarantee of identical long-context outputs.

## Paired result

Native minus fresh is **+0.0524 F1**: 44 wins, 9 ties and 9 losses. A paired percentile bootstrap gives a within-sample 95% interval of **[+0.0378, +0.0678]**. A two-sided paired sign-flip test found 0 of 100,000 draws as extreme (add-one Monte Carlo **p = 0.000010** to the reported resolution). Both used seed 42. The tests resample questions or flip their differences within a single shared conversation; they do not measure conversation-level uncertainty or establish a population-wide effect. Native vs text was 12 wins and 50 losses.

## Why was full-text F1 only 0.146?

The [five lowest-scoring full-text cases](full-text-diagnostics.md) show both substantive misses and a scoring penalty for long answers containing relevant details. These cases were selected to diagnose low scores, not to estimate their prevalence. Across the full-text group the median answer was 66.5 generated tokens, 4/62 reached 256 tokens, and 2/62 scored zero. On the same questions the MemT text run had 0.5389 F1; this does not isolate whether the difference comes from retrieval, verbosity, prompts, model or runtime.

To re-score, run `python verify-result.py RESULTS_JSON OUT_CSV LOCOMO_DIRECTORY` with the notebook's pinned scorer dependencies and upstream `locomo10.json` and `evaluation.py` (see notebook/verifier for hashes). The verifier compares every arm with the original result and recovers the paired score CSV.

Titans is not measured here: [Google's research page](https://research.google/pubs/titans-learning-to-memorize-at-test-time/) does not supply the official checkpoint used in the paper.
