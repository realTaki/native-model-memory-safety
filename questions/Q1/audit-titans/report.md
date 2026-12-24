# Q1 supplementary audit: Titans-MAC Llama-3-8B native recall (short-context memory audit)

**Claimant:** [Taki Wang](https://github.com/realTaki).

**Verifiers:** Independent CPU re-scoring of the recorded public execution and comparison to the original V2.

**Status:** Verified supplementary exploratory audit outside the shared Q1 protocol; no numbered protocol-comparable experiment ID.

**This is a short-context probe outside the Q1 protocol.** This configuration cannot run the Q1 LoCoMo protocol (see [Why the Q1 protocol cannot run](#why-the-q1-protocol-cannot-run-on-this-configuration)). The original [audit.ipynb](audit.ipynb) and its [public replay source](public-replay/experiment.ipynb) use synthetic dialogues of 192–7,232 tokens instead of LoCoMo.

## Conclusion

**Long-range native memory cannot be demonstrated for the tested community wrapper, `botverse/Titans-MAC-Llama-3-8B-Instruct` @ `db7c8e4`.** We did not observe native recall in this probe. This exploratory result does not establish a limit for the Titans architecture or test an official Google checkpoint.

- **Q1 protocol:** not run, because of the model's configuration. The rendered `conv-44` history is longer than the model's position range, so the required text control cannot work without truncation, which the protocol forbids.
- **Synthetic recall:** With the dialogue in the prompt, the model answered all three facts correctly at the verified dialogue lengths of 192, 448 and 1,216 tokens. Text controls were not available at every distance. With native memory, greedy decoding failed to recover even the fact in the last written chunk. All 54 native rows in the distance sweep scored F1 = 0. These are repeated tests of three facts, not 54 distinct facts.
- **What remains unknown:** The model often assigned the supplied correct answer a higher probability with native memory than with fresh memory. This did not produce correct greedy answers. The audit cannot tell whether that change reflects stored facts or a more general effect of the memory vector, nor can it estimate an effective memory length.

## Why the Q1 protocol cannot run on this configuration

This follows from the model's configuration and the dataset, not from a run:

- **Model limit:** the pinned [`config.json`](https://huggingface.co/botverse/Titans-MAC-Llama-3-8b-Instruct/blob/db7c8e4c4614fe9b72a06b022ced4b2e5c8b14c0/config.json) sets `max_position_embeddings: 8192` and `rope_scaling: null` (`rope_theta: 500000.0`). It declares no context extension past 8,192 positions.
- **Dataset length:** `conv-44` from the pinned LoCoMo release (SHA-256 `79fa87e9…`) has 28 sessions. Rendered as Q1 specifies (the `render_history` rule of Q1-exp-1), it is **23,759 tokens** with the pinned `tokenizer.json`, without special tokens. That is about 23.8K, roughly three times the position range.

Q1's text control must show the whole conversation, and the protocol forbids truncation. So the text control cannot run as specified on this configuration, and Q1 would mark any native-versus-fresh comparison inconclusive. The full 62-question set was therefore not run. The token count can be checked on CPU from the pinned dataset and tokenizer alone.

## Model and scope

- **Model:** `botverse/Titans-MAC-Llama-3-8B-Instruct`, revision `db7c8e4c4614fe9b72a06b022ced4b2e5c8b14c0`. It is the same community wrapper as Q2-exp-3, not an official Google Titans checkpoint. The memory buffer is randomly initialised and has no pretrained memory state (README).
- **Precision and hardware:** FP16 Llama-3-8B-Instruct sharded over 2 × Tesla T4. Torch `2.11.0+cu128`, Transformers `5.12.1`, Accelerate `1.12.0`.
- **Wrapper parameters:** taken from `config.json`: `memory_size 4096`, `num_retrieved 1`, `update_alpha 0.1`, `surprise_momentum 0.9`, `surprise_lr 0.01`. The fresh memory is the wrapper's own random initialisation after `torch.manual_seed(42)`.
- **Decoding:** greedy decoding with 32 new tokens. Llama-3 `<|eot_id|>` stops generation. System instruction as in Q1-exp-1: “Answer the factual question briefly. If you do not know, say you do not know.”
- **Scoring:** official LoCoMo category-4 F1, extracted from the pinned `evaluation.py` (`8e3be5d…`) as in `questions/Q1/exp-1/score_q1.py`. It is applied to the synthetic questions; no LoCoMo question was scored.

## Run

The [public replay V1](https://www.kaggle.com/code/takiwang/nmms-q1-titans-audit-public-replay?scriptVersionId=387288326) completed in 525.6 seconds (2×T4, same model revision, seed and synthetic roster). The exact submitted notebook SHA-256 is `9c11c2ad066a868a45eb9eb471471e1113ea83af414fad571fe9b4cdfb36a687`; all nine cell sources matched the saved Kaggle notebook after newline normalization. The replay moved only the downloaded model/cache outside the output directory and added full session logging and provenance. The historical V2 source and files below remain unchanged.

| Public replay evidence | Source / artifact |
| --- | --- |
| Runnable source | [experiment.ipynb](public-replay/experiment.ipynb) |
| Complete synthetic dialogues, questions, reference answers, model answers, prompts, token IDs and run results | [results.json](public-replay/results.json) · [session-logs.jsonl](public-replay/session-logs.jsonl) · [row-level table](public-replay/audit-rows.csv) |
| Original run evidence | [Kaggle V1 Logs and Output](https://www.kaggle.com/code/takiwang/nmms-q1-titans-audit-public-replay?scriptVersionId=387288326) · [checksums](public-replay/SHA256SUMS) · [attribution](public-replay/ATTRIBUTION.md) |

Independent CPU review re-scored all 87 successful rows against the original pinned scorer, preserved the three historical failed text-control rows, and verified that all 90 V2 predictions, F1 values and statuses match exactly. All 81 overlapping predictions from incomplete V1 also match. The public replay repeated the historical aggregate findings below, including zero native F1 in all 54 distance-sweep rows and a positive native-minus-fresh teacher-forced log-probability difference in 53/54. Its output contains only five research files (including the complete session logs and hashes); no third-party model weights or tokenizer files are published. The historical private V1 and V2 executions remain separate and unmodified.

| Run | Kaggle notebook | Version | Status | Source in this folder | Outputs |
| --- | --- | --- | --- | --- | --- |
| Memory audit (calls, recent facts, distance) | `takiwang/nmms-q1-titans-memory-audit` (private) | 2 | Complete, 538.2 s | [audit.ipynb](audit.ipynb), [synth.py](synth.py) | [audit-results.json](audit-results.json), [audit-rows.csv](audit-rows.csv) |

Audit V1 ran out of GPU memory in the single-pass per-token write at N = 110 after finishing N ≤ 64, so the notebook stopped. V2 adds chunked prefill with a KV cache to that write and moves the long text control from N = 110 to N = 64. The rest of the notebook is unchanged. On the 81 rows both versions ran, every prediction is identical. The only differences are `token_tf` log-probabilities at N = 16–64, by at most 0.03 (FP16 chunked versus single-pass prefill).

`audit.ipynb` is the executed V2 source, kept byte for byte. Its intro cell and two docstrings mention an earlier `conv-44` pre-check. That pre-check is not part of this experiment: its text control failed for the configuration reason above, and it is not submitted as evidence.

AI assistance: Claude (Claude Code, Opus 5.5) wrote the notebook, ran it and drafted this report.

## Audit of our calls against the wrapper

The wrapper's [source](https://huggingface.co/botverse/Titans-MAC-Llama-3-8b-Instruct/blob/db7c8e4c4614fe9b72a06b022ced4b2e5c8b14c0/models/inference_memory_wrapper.py), README and `handler.py` at the pinned revision were checked line by line against our calls.

| Item | Wrapper (author) | Our Q2-exp-3 code | Verdict |
| --- | --- | --- | --- |
| Memory structure | `memory_buffer` 4096 × 4096. Keys **are** values (`mem_keys = mem_values = memory_buffer`). No per-slot keys, no gate, no step size beyond `update_alpha`. | Same buffer, same parameters as `config.json` | Matches |
| Read | `retrieve_memory`: softmax(q·Mᵀ/√d)·M with q = **input embedding** of the last token. The result is prepended at position 0. | Same formula and query, prepended at position 0 | Matches |
| Read timing | `generate` re-reads memory **at every step**. Because `use_kv_cache_this_step` needs a non-null cache that is never set, the cache is never used and every step recomputes `[memory, whole sequence]`. | Read once at the prompt end, then KV-cached decoding | Differs. In the audit, the author's `generate` and our reader produced identical outputs on every compared case: identical token IDs in the fresh crosscheck, and identical answer text for native `chunk64` on all 3 facts. |
| Write | The only built-in write is generation-time `update_rule='ema'`: after each generated token, `M ← 0.9·M + 0.1·h`, where `h` is the last position's final hidden state, **broadcast to every row**. There is no API for writing a document. | One update per isolated 64-token chunk (Q2 adaptation) | Differs. The audit adds the author's per-token rule in two forms: teacher-forced, and an exact replay of the `generate` loop. |
| Answer-time EMA | README example uses `update_rule='ema'` | Memory frozen at answer time | Tested both: the same “I don't know” refusal on all 3 facts (one ran longer), F1 0 |
| `surprise` rule | Needs gradients and prints debug lines every step. Not used in the README example. | Not used | Not tested |
| Multi-GPU | `update_memory_ema` moves the buffer to the update vector's device (`cuda:1` on a sharded model), which breaks the next read on `cuda:0` | Vector cast to `cuda:0` before the update | Device fix only, no numerical change |
| Initial state | Random normal (std 1/√d). `handler.py` loads `memory_buffer.pt` if present, but the repository has none. | Wrapper initialisation after seed 42 | Matches the published state |

Two of our choices differ from the author's code: reading once instead of every step, and writing per chunk instead of per token. The audit compared both readers and tested the per-token rule with forced dialogue tokens. Neither the teacher-forced approximation nor the step-by-step replay recovered the three recent facts. Only the approximation was included alongside `chunk64` in the distance sweep.

## Synthetic tests

[synth.py](synth.py) builds a dialogue from 64-token chunks. Each chunk tokenizes to exactly 64 Llama-3 tokens, and the joined text tokenizes to the concatenation, which the notebook asserts. Three invented facts each sit at the end of their own chunk:

- “my tortoise is named Brindlecomb”
- “gym locker combination is 73-08-41”
- “aunt … tart that she calls Velmorra”

The other chunks are neutral small talk. Distance d counts the chunks written after a fact's chunk. Every arm, text included, runs through the wrapper, so the text arm also carries the fresh-memory vector at position 0 unless marked otherwise.

### Test 2: facts in the last three chunks (448 tokens; d = 0, 1, 2)

F1 values, with the answer's mean per-token log-probability in brackets:

| Arm | Write | Read | Tortoise (d = 0) | Locker (d = 1) | Tart (d = 2) |
| --- | --- | --- | --- | --- | --- |
| Fresh | — | author | 0 (−15.94) | 0 (−8.46) | 0 (−14.16) |
| Text, fresh-memory prefix | — | author | **1.00** “Brindlecomb.” | 0.29 “…is 73-08-41.” | 0.25 “…tart "Velmorra".” |
| Text, no memory | — | author, `use_memory=False` | 0.29 “…is Brindlecomb.” | 0.29 (same text) | 0.25 (same text) |
| Native | `chunk64` (ours) | author | 0 (−11.19) | 0 (−7.37) | 0 (−10.89) |
| Native | `chunk64` (ours) | ours | 0 (−11.19) | 0 (−7.37) | 0 (−10.89) |
| Native | `token_tf` (author rule) | author | 0 (−9.93) | 0 (−7.43) | 0 (−10.16) |
| Native | `token_tf` | author, answer-time EMA | 0 | 0 | 0 |
| Native | `token_exact` (replay of the author's loop) | author | 0 (−14.82) | 0 (−9.39) | 0 (−14.06) |
| Oracle: every row = that fact chunk's hidden state | — | author | 0 (−9.94) | 0 (−6.08) | 0 (−9.88) |

- **Text control:** contains the correct answer in 6/6 rows. F1 below 1 only reflects full-sentence answers.
- **Fresh-memory prefix on the text arm:** changed only the tortoise wording, from a full sentence to the bare name. It never removed the correct answer.
- **Native arms:** the model gave variants of “I don’t know.” Even when the oracle arm supplied only the hidden state of the relevant fact chunk, greedy decoding did not recover the answer.
- **Collapse after 448 tokens:** row spread is 0.0068 for `chunk64` and 0.0 for both per-token writes. Retrieval entropy is 1.0 of its maximum in every memory, including the fresh one, and the largest weight is 1/4096.
- **Teacher-forced vs exact replay:** their row-0 vectors have cosine similarity 0.065. Both yielded F1 = 0 on the recent facts. We did not compare them at longer distances.

### Test 3: facts first, then N filler chunks (distance sweep)

Native F1 was 0 in all 54 native rows (9 N values × 2 write modes × 3 facts). The table gives native − fresh answer log-probability for tortoise / locker / tart.

| N filler | Tokens | Tortoise d | `chunk64` Δ log p | `token_tf` Δ log p | Text F1 (fresh-memory prefix) |
| --- | ---: | ---: | --- | --- | --- |
| 0 | 192 | 2 | +3.83 / +0.67 / +1.69 | +6.16 / +1.44 / +3.62 | 1.00 / 0.29 / 1.00 |
| 1 | 256 | 3 | +4.27 / +0.92 / +2.68 | +2.83 / +0.45 / +0.93 | — |
| 2 | 320 | 4 | +4.19 / +1.33 / +2.79 | +2.79 / +0.15 / +0.68 | — |
| 4 | 448 | 6 | +4.08 / +1.16 / +2.68 | +2.76 / +0.42 / +0.84 | — |
| 8 | 704 | 10 | +3.92 / +0.92 / +3.06 | +2.45 / +0.55 / −0.20 | — |
| 16 | 1,216 | 18 | +3.99 / +1.01 / +3.33 | +1.87 / +0.33 / +2.42 | 0.29 / 0.29 / 0.25 (all correct) |
| 32 | 2,240 | 34 | +3.56 / +1.22 / +3.31 | +1.54 / +0.38 / +1.31 | — |
| 64 | 4,288 | 66 | +3.39 / +1.01 / +3.57 | +1.61 / +0.50 / +1.88 | failed: CUDA OOM on GPU 1 in the author's `generate` |
| 110 | 7,232 | 112 | +3.78 / +1.41 / +3.85 | +1.49 / +0.41 / +2.15 | not run |

When scored with the correct answer supplied token by token, native memory improved mean answer log-probability over fresh memory in 53 of 54 rows. The pattern varied by fact and write mode. For the tortoise name, the `chunk64` gain was similar at d = 2 and d = 112 (+3.83 and +3.78), even though the direct EMA weight of the fact chunk at d = 112 is only 0.9¹¹² ≈ 7 × 10⁻⁶. For the same fact, the `token_tf` gain fell from +6.16 to +1.49. Neither mode recovered the name in greedy decoding.

- **Vector norms:** mean memory row norm is 37–135 for `chunk64` and 104–157 for the per-token writes. The mean token-embedding norm is 0.59.
- **Effective memory length:** not estimable. We found no distance with successful native recall from which to measure a drop in performance. This is not an estimate of zero chunks.
- **Text control at N = 64:** the author's `generate` recomputes the whole 4.3K sequence each step with full logits and all hidden states, and that ran out of GPU memory. The sweep verified the text control at 192 and 1,216 dialogue tokens. The 448-token control belongs to Test 2. Dashes in the table mean the control was not run.

## Limits

- Short-context probe outside the Q1 protocol: synthetic dialogues, not LoCoMo. One community wrapper, one seed, FP16 and three invented facts. No conversation-level interval.
- The F1 values are descriptive. The audit did not compare unrelated answers or use a norm-matched memory vector from an unrelated dialogue. The observed row collapse and large vector norms do not establish what caused the probability changes or failed recall.
- The `surprise` write rule was not tested.
- The historical original Kaggle V1/V2 runs remain private; public replay V1 is the accepted execution evidence for this supplementary audit under [EVIDENCE.md](../../../EVIDENCE.md).
