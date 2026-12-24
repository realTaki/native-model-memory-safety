# Q1: Native recall baseline — results

**Status:** Two configurations run; exploratory results. MemOnce V3 evidence independently re-scored and reviewed.

**Current finding:** Native memory improved mean F1 over fresh memory for both tested configurations on the same 62 single-hop questions: +0.2806 for MemT and +0.0502 for MemOnce. Full text scored higher than native memory in both. The runs share one conversation; there is no conversation-level interval.

| Model / version | Setup | Observed result | Evidence |
| --- | --- | --- | --- |
| MemT-1.0-Nano / `30fe0b2` | Dual T4; NF4/FP16; LoCoMo `conv-44` single-hop, 62/62 complete | Fresh 0.0055; native 0.2861; full text 0.5389 | [Q1-exp-1](exp-1/report.md) |
| MemOnce / `b812875` | One T4; BF16; same 62 questions | Fresh 0.0210; native 0.0712; full text 0.1428 (corrected V3) | [Q1-exp-2](exp-2/report.md) |

Titans remains untested because the official paper checkpoint is not publicly linked by [Google](https://research.google/pubs/titans-learning-to-memorize-at-test-time/).

The MemT baseline retains its original exploratory review status. Independent evidence review verified all 186 MemOnce V3 scores; no new model run was performed. An independent rerun can reproduce this fixed set and separately extend it to a predefined multi-conversation sample.
