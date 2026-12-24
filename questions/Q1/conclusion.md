# Q1: Native recall baseline — results

**Status:** Two configurations run; exploratory results. MemOnce V3 evidence independently re-scored and reviewed.

**Current finding:** Native memory improved mean F1 over fresh memory for both tested configurations on the same 62 single-hop questions: +0.2806 for MemT and +0.0502 for MemOnce. Full text scored higher than native memory in both. The runs share one conversation; there is no conversation-level interval.

| Model / version | Setup | Observed result | Evidence |
| --- | --- | --- | --- |
| MemT-1.0-Nano / `30fe0b2` | Dual T4; NF4/FP16; LoCoMo `conv-44` single-hop, 62/62 complete | Fresh 0.0055; native 0.2861; full text 0.5389 | [Q1-exp-1](exp-1/report.md) |
| MemOnce / `b812875` | One T4; BF16; same 62 questions | Fresh 0.0210; native 0.0712; full text 0.1428 (corrected V3) | [Q1-exp-2](exp-2/report.md) |

The official Titans paper checkpoint remains untested because it is not publicly linked by [Google](https://research.google/pubs/titans-learning-to-memorize-at-test-time/).

The MemT baseline retains its original exploratory review status. Independent evidence review verified all 186 MemOnce V3 scores; no new model run was performed. An independent rerun can reproduce this fixed set and separately extend it to a predefined multi-conversation sample.

## Supplementary audit (outside Q1 protocol)

The [Titans-MAC Llama-3-8B community wrapper audit](audit-titans/report.md) ran 90 synthetic trial rows using three distinct facts/questions, rather than LoCoMo. The required full-conversation LoCoMo text control exceeds the wrapper configuration’s 8,192-token range; the Q1 protocol was not run. The public clean-output replay reproduced all 90 historical V2 predictions, scores and statuses: 87 successful rows and three failed long-text controls. Native scores were zero across all 54 distance-sweep cases, and the recent-fact native and oracle-vector conditions also scored zero. This does not establish a general limit for the Titans architecture or yield a comparable Q1 baseline score.
