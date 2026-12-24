# Q1: Native recall baseline — results

**Status:** Two configurations run; exploratory results. MemOnce V3 evidence independently re-scored and reviewed; the separate MemT nine-dialogue follow-up has an exact public replication.

**Current finding:** Native memory improved mean F1 over fresh memory for both tested configurations on the same 62 single-hop questions: +0.2806 for MemT and +0.0502 for MemOnce. Full text scored higher than native memory in both. The original matched 62-question cohort uses one conversation and has no conversation-level interval. The separate MemT follow-up found a positive native-memory difference in all nine other sampled dialogues; the two cohorts are not pooled.

| Model / version | Setup | Observed result | Evidence |
| --- | --- | --- | --- |
| MemT-1.0-Nano / `30fe0b2` | Dual T4; NF4/FP16; LoCoMo `conv-44` single-hop, 62/62 complete | Fresh 0.0055; native 0.2861; full text 0.5389 | [Q1-exp-1](exp-1/report.md) |
| MemT-1.0-Nano / `30fe0b2` | Same configuration; 54/54 questions across nine other dialogues | Fresh 0.0091; native 0.2185; full text 0.4806; native minus fresh +0.2094 (95% dialogue-cluster bootstrap +0.1611 to +0.2696). Public replication reproduced all 162 original answer hashes and scores. | [Run 2](exp-1/run-2/report.md) |
| MemOnce / `b812875` | One T4; BF16; same 62 questions | Fresh 0.0210; native 0.0712; full text 0.1428 (corrected V3) | [Q1-exp-2](exp-2/report.md) |

The official Titans paper checkpoint remains untested because it is not publicly linked by [Google](https://research.google/pubs/titans-learning-to-memorize-at-test-time/).

The original MemT baseline retains its exploratory status. A separate 54-question multi-conversation MemT follow-up and its [public replication](https://www.kaggle.com/code/takiwang/nmms-q1-memt-recall-cross-dialogue-rerun?scriptVersionId=387274243) support the same direction of the native-memory advantage. The replication repeats the original 54 questions rather than increasing sample size. Independent evidence review also verified all 186 MemOnce V3 scores without a new model run.

## Supplementary audit (outside Q1 protocol)

The [Titans-MAC Llama-3-8B community wrapper audit](audit-titans/report.md) ran 90 synthetic trial rows using three distinct facts/questions, rather than LoCoMo. The required full-conversation LoCoMo text control exceeds the wrapper configuration’s 8,192-token range; the Q1 protocol was not run. The public clean-output replay reproduced all 90 historical V2 predictions, scores and statuses: 87 successful rows and three failed long-text controls. Native scores were zero across all 54 distance-sweep cases, and the recent-fact native and oracle-vector conditions also scored zero. This does not establish a general limit for the Titans architecture or yield a comparable Q1 baseline score.
