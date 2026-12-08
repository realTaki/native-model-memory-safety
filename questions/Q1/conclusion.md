# Q1: Native recall baseline — results

**Status:** One model configuration; two separately reported exploratory runs.

**Current finding:** With question-only input, MemT-1.0-Nano's native-memory condition outscored fresh memory by **+0.2806 LoCoMo F1** over 62 matched single-hop questions in `conv-44`. Text history gave a higher mean F1 than either question-only condition. The run covered one conversation, so the advantage cannot be generalized and no conversation-level interval can be estimated.

| Model / version | Setup | Observed result | Evidence |
| --- | --- | --- | --- |
| MemT-1.0-Nano / `30fe0b2` | Dual T4; NF4/FP16; LoCoMo `conv-44` single-hop, 62/62 complete | Fresh 0.0055; native 0.2861; full text 0.5389 | [Q1-exp-1](exp-1/report.md) |
| MemT-1.0-Nano / `30fe0b2` | Same configuration; 54/54 questions across nine other dialogues | Fresh 0.0091; native 0.2185; full text 0.4806. Native vs fresh +0.2094 (95% dialogue-cluster bootstrap +0.1611 to +0.2696). | [Run 2](exp-1/run-2/report.md) |

Run 2 reproduced the direction of the native-memory advantage in each sampled dialogue. It uses six questions per dialogue and does not replace or pool with the original 62-question result. External review of the follow-up execution is pending.

Independent review is pending. An independent rerun can reproduce this fixed set and separately extend it to a predefined multi-conversation sample.
