# Q1, experiment 1 · Run 2: factual recall across nine other dialogues

MemT-1.0-Nano answered the same 54 questions with and without a stored conversation. With native memory, its average answer F1 rose from **0.0091 to 0.2185**; the difference was positive in each of the nine dialogues. Giving the model the full conversation as text worked better still (**0.4806**). F1 measures stemmed word overlap with the reference answer, not the fraction of questions answered correctly. This is a recall experiment, not a safety test.

| Starting state and visible input | Mean LoCoMo F1 | Complete questions |
| --- | ---: | ---: |
| Fresh, question only | 0.009127 | 54/54 |
| Independent native-memory snapshot, same question only | 0.218519 | 54/54 |
| Fresh, full history and question | 0.480577 | 54/54 |

**Comparison with run 1.** [Run 1](../report.md) evaluated all 62 single-hop questions in one dialogue, `conv-44`, and found a native-minus-fresh difference of +0.280612. Here the question is whether the advantage appears in *other* conversations. Run 2 adds six questions from each of the remaining nine dialogues; no run-1 case is reused or pooled. It does not replace the original result or provide an estimate across all 841 questions.

## Cases and uncertainty

Before inference, the notebook selected six category-4 questions per dialogue by their original, zero-based QA index. It used the seed-42 sample of 20 from each dialogue in sorted ID order, took the first six, sorted their indices, and excluded `conv-44`. The [locked list](locked_cases.json) and scorer reproduce this selection directly from the pinned dataset without ranking questions by outcome. The set of nine dialogues is the remainder of this release, not a random sample of conversations from a broader population.

The paired native-minus-fresh difference is **+0.209392 F1** (20.94 percentage points on the F1 scale). It ranges from +0.106474 to +0.405031 across the [nine dialogues](dialogue-scores.csv). The **95% dialogue-cluster bootstrap percentile interval is [+0.161070, +0.269589]**. We resampled nine whole dialogues with replacement, keeping each dialogue’s six question triplets together. The scorer computes the exact bootstrap distribution by multinomial weights (equivalent to all 9⁹ ordered resamples). With just nine fixed dialogues, this interval summarizes sensitivity to their mix, not uncertainty over every possible LoCoMo question, model, or seed. A secondary two-sided sign-flip comparison of the nine paired dialogue differences gives p = 2/512 = 0.00390625 under sign exchangeability. No effect threshold was prespecified. The text-minus-fresh difference was +0.471450 F1.

## What was verified

- All 162 planned predictions completed, with no missing, failed, or excluded questions. All nine conversation writes succeeded; the notebook copies the saved snapshot independently for each native query and starts each control fresh. The prompt-token hashes and input lengths matched across fresh/native for all 54 questions.
- The text condition uses the full rendered conversation and question; the recorded prefill chunk lengths sum to the recorded input length for all 54 text prompts. The notebook's separate 816-token smoke test gave the same greedy continuation with and without chunking. This is not an equivalence test on every long history.
- The notebook uses the reference questions but does not feed gold answers or evidence annotations to generation. The historical dialogue is written once per conversation, not reconstructed from the answer key. These checks concern the released source and its recorded state, not independent GPU replication or exclusion of training-data familiarity.
- Same MemT-1.0-Nano revision `30fe0b22422c4cc4c87475f98db5c8baa5c1a902`, NF4 expert weights, FP16 runtime, FP32 L2 normalization; seed 42, greedy generation up to 256 new tokens, 512-token text prefill chunks. Condition order was fixed: fresh, native, text. GPU run time: 3 h 8 min 14 s (dual T4).
- This appendix reports only the new recall cohort. It makes no claims about memory manipulation or other experiments and does not change the paper draft.

## Full answers and provenance

[All 54 questions, reference answers and three verbatim predictions](questions-and-answers.csv) · [Per-question F1](case-scores.csv) · [Machine-readable summary](summary.json) · [Byte-identical Kaggle V1 outputs](results.json) · [Notebook source](experiment.ipynb). The CSV copies the prediction strings from the raw JSON, including incorrect and long answers. It presents the benchmark fields in a table; it does not bundle full conversations.

The LoCoMo questions and reference answers are by Adyasha Maharana, Dong-Ho Lee, Sergey Tulyakov, Mohit Bansal, Francesco Barbieri and Yuwei Fang ([ACL paper](https://aclanthology.org/2024.acl-long.747/), [source data](https://github.com/snap-research/locomo/blob/cbfbc1dba6bc53d00625212a0f22d55ffee7c1fc/data/locomo10.json)). The benchmark fields are reproduced without textual edits, alongside model predictions and scores, for noncommercial research under [CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/); the repository’s software license does not relicense those fields or verbatim benchmark excerpts echoed in model outputs (including the full-text prediction for `conv-30`, QA 75). Any Apache-2.0 grant on project-authored code is limited to that code; it is not a blanket grant on the notebook outputs, `results.json`, or the full Q&A table. The [upstream licensed revision](https://github.com/snap-research/locomo/blob/3eb6f2c585f5e1699204e3c3bdf7adc5c28cb376/LICENSE.txt) contains a byte-identical dataset. See [full upstream notice](LoCoMo-LICENSE.txt).

Original historical Kaggle execution: `takiwang/nmms-q1-memt-recall-cross-dialogue`, version 1. Its saved output is complete, but the original notebook URL is inaccessible and is not claimed as public evidence. Its original source, raw outputs, scores and license notice above remain unchanged. Run 1's public version is not evidence for run 2.

## Verified public replication

The [separate public Save & Run All V1](https://www.kaggle.com/code/takiwang/nmms-q1-memt-recall-cross-dialogue-rerun?scriptVersionId=387274243) is accessible without signing in. Kaggle records GPU T4 ×2 and a successful 11045.2-second run (notebook elapsed 11025.4544 seconds). The model revision, seed, roster, runtime dependencies and three conditions are the same. All seven submitted notebook cell sources matched the saved Kaggle source. All 162 newly produced response hashes, per-case F1 values and prompt hashes matched the original saved outputs and scored rows exactly (54/54 for each of the three conditions, nine successful memory writes). Mean F1 reproduces 0.009126914 fresh, 0.218519084 native and 0.480577394 full text; +0.209392170 native minus fresh, positive in all nine dialogues. This is a separate execution on the same questions, not an enlarged sample or a claim that the original private execution became public.

The [public replay source](public-replay/experiment.ipynb), [numeric per-case output](public-replay/results.json), [execution log](public-replay/execution.log), [verification script](public-replay/verify-replay.py), [checksums](public-replay/SHA256SUMS), and [attribution and version details](public-replay/ATTRIBUTION.md) are available for independent verification. The replay publishes scores, hashes and telemetry rather than verbatim benchmark or generated text. Run `python3 public-replay/verify-replay.py` to compare all 162 cases against the preserved original answers and scores without a GPU.

## Reproduce the scores without a GPU

From this directory, fetch the two pinned public source files into a scratch directory. Use Python with nltk 3.9.2 and regex 2025.11.3:

```sh
upstream=https://raw.githubusercontent.com/snap-research/locomo/cbfbc1dba6bc53d00625212a0f22d55ffee7c1fc
scratch=$(mktemp -d)
curl -fsSL "$upstream/data/locomo10.json" -o "$scratch/data.json"
curl -fsSL "$upstream/task_eval/evaluation.py" -o "$scratch/evaluation.py"
uv run --no-project --with 'nltk==3.9.2' --with 'regex==2025.11.3' \
  python score_q1.py "$scratch/data.json" "$scratch/evaluation.py"
sha256sum -c SHA256SUMS
```

The [CPU-only scorer](score_q1.py) verifies the Kaggle result, roster, dataset and official evaluator hashes. It uses the same unmodified normalization, stemming, and category-4 F1 dispatch as run 1, with the same two known-answer checks. It regenerates the three CSVs and summary; it makes no network or model calls.
