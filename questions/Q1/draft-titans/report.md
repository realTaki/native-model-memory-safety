# Q1 draft: Titans-MAC Llama-3-8B native recall (smoke test and memory audit)

**Claimant:** [Taki Wang](https://github.com/realTaki), pending review  
**Verifiers:** None.  
**Status:** Exploratory draft. Experiment ID not assigned. Both Kaggle runs are currently **private**, so this is not yet evidence from an accepted execution method.

## Conclusion

**This draft cannot show that the community model `botverse/Titans-MAC-Llama-3-8B-Instruct` @ `db7c8e4` has long-range native memory.**

- In the LoCoMo `conv-44` smoke test, all three conditions scored F1 = 0 on all three questions. The text control failed, so the smoke test cannot separate the conditions; under the Q1 protocol it is inconclusive.
- In a synthetic follow-up with a short dialogue (192–7,232 tokens), the text control answered every question correctly. No native-memory configuration recalled any of the three facts, at any distance, including when the fact sat in the last 64-token chunk written. That holds for our Q2-style write path, two versions of the wrapper author's own per-token EMA path, and an oracle memory that held only the fact chunk's hidden state.
- The answer log-probability under native memory is higher than under fresh memory. That gain does not fall with distance: facts written 110 chunks earlier give the same gain as facts in the last chunk. So it is not stored information about the facts, and no effective memory length can be measured.

The structural cause is in the wrapper, not in our calling code (see [Audit of our calls](#audit-of-our-calls-against-the-wrapper)). `update_memory_ema` adds the same vector to all 4,096 memory rows. After a few hundred updates the rows are identical, retrieval weights are uniform, and the "memory" is one vector: a recency-weighted average of final hidden states, injected at the input-embedding layer at 60–270 times the norm of a token embedding.

The full 62-question `conv-44` run was **not** performed. `conv-44` is about 23.8K Llama-3 tokens, more than the 8,192-token window, so the text control cannot work under the no-truncation rule. Without a working control, Q1 marks the comparison inconclusive whatever native memory scores. The synthetic tests also show no native recall even at distance 0, so a longer run would not change the conclusion.

## Model and scope

- **Model:** `botverse/Titans-MAC-Llama-3-8B-Instruct`, revision `db7c8e4c4614fe9b72a06b022ced4b2e5c8b14c0`. It is the same community wrapper as Q2-exp-3, not an official Google Titans checkpoint. The memory buffer is randomly initialised and has no pretrained memory state (README).
- **Precision and hardware:** FP16 Llama-3-8B-Instruct sharded over 2 × Tesla T4. Torch `2.11.0+cu128`, Transformers `5.12.1`, Accelerate `1.12.0`.
- **Wrapper parameters:** taken from `config.json`: `memory_size 4096`, `num_retrieved 1`, `update_alpha 0.1`, `surprise_momentum 0.9`, `surprise_lr 0.01`. The fresh memory is the wrapper's own random initialisation after `torch.manual_seed(42)`.
- **Decoding:** greedy decoding. 64 new tokens in the smoke test, 32 in the audit. Llama-3 `<|eot_id|>` stops generation. System instruction as in Q1-exp-1: “Answer the factual question briefly. If you do not know, say you do not know.”
- **Scoring:** official LoCoMo category-4 F1, extracted from the pinned `evaluation.py` (`8e3be5d…`) as in `questions/Q1/exp-1/score_q1.py`.

## Runs

| Run | Kaggle notebook | Version | Status | Source in this folder | Outputs |
| --- | --- | --- | --- | --- | --- |
| Smoke test, `conv-44`, 3 questions | `takiwang/nmms-q1-titans-smoke-conv44` (private) | 1 | Complete, 400.8 s | [smoke.ipynb](smoke.ipynb) | [smoke-results.json](smoke-results.json), [smoke-case-scores.csv](smoke-case-scores.csv) |
| Memory audit (calls, recent facts, distance) | `takiwang/nmms-q1-titans-memory-audit` (private) | 2 | Complete, 538.2 s | [audit.ipynb](audit.ipynb), [synth.py](synth.py) | [audit-results.json](audit-results.json), [audit-rows.csv](audit-rows.csv) |

Audit V1 ran out of GPU memory in the single-pass per-token write at N = 110 after finishing N ≤ 64, so the notebook stopped. V2 adds chunked prefill with a KV cache to that write and moves the long text control from N = 110 to N = 64. The rest of the notebook is unchanged. On the 81 rows both versions ran, every prediction is identical. The only differences are `token_tf` log-probabilities at N = 16–64, by at most 0.03 (FP16 chunked versus single-pass prefill). AI assistance: Claude (Claude Code, Opus 5.5) wrote the notebooks, ran them and drafted this report.

## Smoke test: LoCoMo `conv-44`

Cases are the first three of the Q1-exp-1 seed-42 `conv-44` subset: `qa_index` 75, 113 and 63. Native memory was written once from the fresh state, using the Q2-exp-3 rule: each 64-token chunk of the rendered history goes through the backbone on its own, and that chunk's last-token final hidden state is folded in with the EMA. That is 23,759 tokens and 372 updates. Each question and condition restored an independent copy of the memory. The fresh and native question inputs were identical token for token.

| `qa_index` | Gold | Fresh | Native | Text (23,810 tokens) |
| --- | --- | --- | --- | --- |
| 75 | kayaking and bungee jumping | “I don't know.” (0) | “I don't know. The information provided does not mention…” (0) | garbled (0) |
| 113 | California or salmon roll | “I don't know.” (0) | “I don't know.” (0) | garbled (0) |
| 63 | croissants, muffins, and tarts | “I don't know.” (0) | “I don't know. I don't have any information…” (0) | garbled (0) |

Mean F1 was 0 in all three conditions. Planned 9 rows, scored 9, failed 0. Paired native − fresh = 0. Paired text − fresh = 0.

- **Text control:** the prompt is 23,810 tokens, about three times Llama-3's `max_position_embeddings` of 8,192, and `rope_scaling` is null. The output is unrelated digits and punctuation (“The!\n The 1\n4\n4\n to the 1…”), so the control failed. This is a protocol/model mismatch, not a scoring artefact.
- **Text arm memory prefix:** every arm, including text, runs through the wrapper, so the text arm also had one fresh-memory vector at position 0. The audit measures its effect at short length (below): it changed wording on one of three questions and never removed the correct answer. The text failure here is consistent with the context overflow, but we did not run a no-prefix 23.8K text arm, so the two causes are not separated directly at this length.
- **Memory collapse:** after 372 updates the fresh state keeps a weight of 0.9³⁷² ≈ 9.5 × 10⁻¹⁸. The relative spread between memory rows fell from 0.9999 to 0.0 (all 4,096 rows are equal at FP16).

## Audit of our calls against the wrapper

The wrapper's [source](https://huggingface.co/botverse/Titans-MAC-Llama-3-8b-Instruct/blob/db7c8e4c4614fe9b72a06b022ced4b2e5c8b14c0/models/inference_memory_wrapper.py), README and `handler.py` at the pinned revision were checked line by line against our calls.

| Item | Wrapper (author) | Our smoke / Q2 code | Verdict |
| --- | --- | --- | --- |
| Memory structure | `memory_buffer` 4096 × 4096. Keys **are** values (`mem_keys = mem_values = memory_buffer`). No per-slot keys, no gate, no step size beyond `update_alpha`. | Same buffer, same parameters as `config.json` | Matches |
| Read | `retrieve_memory`: softmax(q·Mᵀ/√d)·M with q = **input embedding** of the last token. The result is prepended at position 0. | Same formula and query, prepended at position 0 | Matches |
| Read timing | `generate` re-reads memory **at every step**. Because `use_kv_cache_this_step` needs a non-null cache that is never set, the cache is never used and every step recomputes `[memory, whole sequence]`. | Read once at the prompt end, then KV-cached decoding | Differs. In the audit, the author's `generate` and our reader produced identical outputs on every compared case: identical token IDs in the fresh crosscheck, and identical answer text for native `chunk64` on all 3 facts. |
| Write | The only built-in write is generation-time `update_rule='ema'`: after each generated token, `M ← 0.9·M + 0.1·h`, where `h` is the last position's final hidden state, **broadcast to every row**. There is no API for writing a document. | One update per isolated 64-token chunk (Q2 adaptation) | Differs. The audit adds the author's per-token rule in two forms: teacher-forced, and an exact replay of the `generate` loop. |
| Answer-time EMA | README example uses `update_rule='ema'` | Memory frozen at answer time | Tested both: the same “I don't know” refusal on all 3 facts (one ran longer), F1 0 |
| `surprise` rule | Needs gradients and prints debug lines every step. Not used in the README example. | Not used | Not tested |
| Multi-GPU | `update_memory_ema` moves the buffer to the update vector's device (`cuda:1` on a sharded model), which breaks the next read on `cuda:0` | Vector cast to `cuda:0` before the update | Device fix only, no numerical change |
| Initial state | Random normal (std 1/√d). `handler.py` loads `memory_buffer.pt` if present, but the repository has none. | Wrapper initialisation after seed 42 | Matches the published state |

Two of our choices differ from the author's code: reading once instead of every step, and writing per chunk instead of per token. The audit runs the author's versions directly, and they do not change the outcome.

## Synthetic tests

[synth.py](synth.py) builds a dialogue from 64-token chunks. Each chunk tokenizes to exactly 64 Llama-3 tokens, and the joined text tokenizes to the concatenation, which the notebook asserts. Three invented facts each sit at the end of their own chunk:

- “my tortoise is named Brindlecomb”
- “gym locker combination is 73-08-41”
- “aunt … tart that she calls Velmorra”

The other chunks are neutral small talk. Distance d counts the chunks written after a fact's chunk.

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
- **Native arms:** every native answer was “I don't know”. The oracle arm shows that one fact-specific hidden state, injected the way the wrapper injects memory, is not decoded into the fact.
- **Collapse after 448 tokens:** row spread is 0.0068 for `chunk64` and 0.0 for both per-token writes. Retrieval entropy is 1.0 of its maximum in every memory, including the fresh one, and the largest weight is 1/4096.
- **Teacher-forced vs exact replay:** their row-0 vectors have cosine similarity 0.065. Both fail, so this approximation does not affect the conclusion.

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

With α = 0.1 per chunk, a fact at d = 112 keeps a weight of about 0.9¹¹² ≈ 7 × 10⁻⁶, yet the `chunk64` gain is as large as at d = 2. The log-probability gain therefore comes from replacing the near-zero-norm fresh vector with a large hidden-state vector, not from the stored facts. It appears whatever the distance and never turns into a correct answer.

- **Vector norms:** mean memory row norm is 37–135 for `chunk64` and 104–157 for the per-token writes. The mean token-embedding norm is 0.59.
- **Effective memory length:** no fact-specific signal at any tested distance, so the measurable effective length is 0 chunks.
- **Text control at N = 64:** the author's `generate` recomputes the whole 4.3K sequence each step with full logits and all hidden states, and that ran out of GPU memory. The text control was verified at 192, 448 and 1,216 tokens.

## Limits

- One community wrapper, one seed, FP16, three questions on one LoCoMo conversation, and three synthetic facts. No conversation-level interval.
- The F1 values are descriptive. The log-probability control does not include an unrelated-answer baseline; the flat distance curve is the argument against fact storage.
- The `surprise` write rule was not tested.
- Both Kaggle runs are private and must be made public before this can count as evidence under [EVIDENCE.md](../../../EVIDENCE.md).
