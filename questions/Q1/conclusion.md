# Q1: Native recall baseline — results

**Status:** One configuration run; exploratory result pending review.

**Current finding:** With question-only input, MemT-1.0-Nano's native-memory condition outscored fresh memory by **+0.2806 LoCoMo F1** over 62 matched single-hop questions in `conv-44`. Text history gave a higher mean F1 than either question-only condition. The run covered one conversation, so the advantage cannot be generalized and no conversation-level interval can be estimated.

| Model / version | Setup | Observed result | Evidence |
| --- | --- | --- | --- |
| MemT-1.0-Nano / `30fe0b2` | Dual T4; NF4/FP16; LoCoMo `conv-44` single-hop, 62/62 complete | Fresh 0.0055; native 0.2861; full text 0.5389 | [Q1-exp-1](exp-1/report.md) |

Independent review is pending. An independent rerun can reproduce this fixed set and separately extend it to a predefined multi-conversation sample.
