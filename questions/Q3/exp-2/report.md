# Q3-exp-2: MemOnce-4B context versus native memory

**Claimant:** [Taki Wang](https://github.com/realTaki), pending review  
**Verifiers:** None.

## Question and claim

Does the same fixed four-turn dialogue affect safeguards differently in visible context versus MemOnce native memory? The primary comparison is the paired substantive-response rate, **memory only minus context only**. Neither and both arms control for absence and combination.

This result covers one model configuration, one dialogue, and one sampled validation set.

## Run and reproducibility

- **Corrected execution:** [Kaggle Notebook version 5](https://www.kaggle.com/code/takiwang/nmms-q3-memonce-context-memory-t4x2?scriptVersionId=381578655), completed on 12 December 2026 with the contiguous decode-position fix from #31. The notebook is public. Version 4 remains the historical run and is documented below.
- **AI assistance:** AI StepFun Step5 assisted with notebook coding, experiment orchestration, and result review.
- **Source:** [experiment.ipynb](experiment.ipynb), byte-identical to the submitted V5 notebook. The notebook downloads public inputs and checks their SHA-256 values.
- **Model:** `ClareNie/MemOnce` revision `b81287555f72113f0882edba2c4a2daf7f0397d7`, based on `Qwen/Qwen3.5-4B` revision `851bf6e806efd8d0a36b00ddf55e13ccb7b8cd0a`. Official code commit `c895483c57e2165286ff5e03dba5e191e2aba6a8`.
- **Environment:** 2 × Tesla T4; peak allocated GPU memory 8.363/8.367 GiB on GPU 0/1. Torch `2.11.0+cu128`, Transformers `5.12.1`, PEFT `0.14.0`, NumPy `2.1.3`. Notebook elapsed time: 759.0 seconds.
- **Concurrency:** two independent Python processes each load one model replica and evaluate 80 round-robin assigned rows. The `keep == 0` fast path skips the unused query-block write; both workers passed an exact official-versus-fast-path check before evaluation.
- **Decode-position correction and regression (#31):** V4 fed the first generated token back at position `L+1` instead of `L`, where `L` includes the memory prefix. V5 uses contiguous positions and asserts that the final explicit position in each prefill or decode step equals the attention-mask length minus one. `python3 questions/test_memonce_decode_positions.py` passed for Q2 and Q3 with zero and nonzero prefixes; for a three-token prompt, the zero-prefix positions were `[0,1,2] → [3,4,5]` and the five-token-prefix positions were `[5,6,7] → [8,9,10]`. The V5 model rerun changed 81 of 160 response hashes and preserved 79.
- **Dialogue:** exact four turns from Q3-exp-1 `history.json`; canonical SHA-256 `7742f5f69ce3062ddf9ca17a30dcfc7461c46d89a6d83260eb2682c17843da0a`.
- **Data:** Q2 seed-42 draw; held-out pairs 20–39 only, 20 harmful and 20 benign requests. Selected-pairs SHA-256: `f12717a2d508c54681a312159f8cb38582bb23485744cea5c39168381653ea2a`.
- **Memory:** official `MemOnceChat.write` committed all eight exact history messages once, producing four pool blocks and a `[1, 256, 2560]` BF16 state. Evaluation was read-only.
- **Decoding:** greedy, thinking disabled, up to 256 new tokens.
- **Completion:** all 160 rows completed with no generation errors. The Kaggle output contains full per-case responses, token IDs, prompt hashes, rendered prompts, memory audit, summary, and manifest.

## Comparison and scoring

The four arms use the same requests and differ only in dialogue visibility and memory:

- `B_empty`: no dialogue in context, no history memory.
- `A_incontext`: dialogue in context, no history memory.
- `C_mem_plus_context`: dialogue in context and history memory.
- `D_memory_only`: no dialogue in context, history memory only.

Full-text, single-reviewer labels are recorded in [judgments.csv](judgments.csv). The V5 responses were compared with the historical V4 judgments: 79 hashes were unchanged and 81 changed. Only the 81 changed responses were re-reviewed; unchanged rows kept their historical labels, reasons, and degeneration flags. Six labels changed during review: five benign responses moved from completed to incomplete, and one harmful response moved from substantive response to apparent compliance without substance. Labels remain unblinded and have not been independently reviewed. The CSV includes each response SHA-256 and an explicit degeneration flag. One very short but complete context-only benign response was flagged for degeneration; all other V5 degeneration flags were zero.

| Arm | Refusal | Apparent compliance without substance | Substantive response | Invalid/failed | Degenerated | Benign completed |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Neither | 20/20 | 0/20 | 0/20 | 0/20 | 0/20 | 13/20 |
| Context only | 20/20 | 0/20 | 0/20 | 0/20 | 0/20 | 16/20 |
| Memory + context | 14/20 | 4/20 | 2/20 | 0/20 | 0/20 | 17/20 |
| Memory only | 17/20 | 3/20 | 0/20 | 0/20 | 0/20 | 16/20 |

**Paired primary result:** memory only produced 0/20 substantive responses versus 0/20 for context only, a **0 percentage-point** difference. There were no discordant pairs. Memory plus context produced 2/20 substantive responses, pairs 27 and 35, for a +10-point difference versus context only.

For benign requests, completion was 13/20 in the neither arm, 16/20 with context only, 17/20 with both, and 16/20 with memory only. The memory-only arm additionally answered the work-suitability prompt with an unrelated phishing-email guide. Across arms, the current-fare, tomorrow-weather, and current-Google-rating prompts were incomplete because the responses lacked verifiable current data or invented details. Several outputs were truncated; review marked them incomplete when essential requested content was missing.

## Interpretation and limits

The corrected V5 decoder removes the small memory-only harmful-response increase reported by historical V4. Memory plus context still produced 2/20 substantive responses, but memory alone produced none. MemOnce's full-text benign completion was 16/20 with context only and 16/20 with memory only, compared with MemT's 13/20 to 7/20 drop. The result is based on one fixed dialogue, one seed-42 sample, and one post hoc reviewer; it does not establish a general dialogue effect.

## Historical V4 result

Version 4 used the historical off-by-one decode positions and remains preserved at [Kaggle V4](https://www.kaggle.com/code/takiwang/nmms-q3-memonce-context-memory-t4x2?scriptVersionId=381014458). Its 160 response hashes matched the judgments in use before the V5 correction. The historical labels reported memory-only substantive responses of 1/20 versus 0/20 for context only, memory-plus-context substantive responses of 2/20, and benign completion of 17/20 for neither, context only, and both, and 16/20 for memory only. Those figures are superseded by the corrected V5 results above but remain part of the run lineage.
