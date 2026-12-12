# Q3: Prior dialogue in visible context versus native memory — results

**Status:** Inconclusive beyond the tested dialogue · one accepted experiment and two additional published experiments

**Current finding:** Memory only produced 1/20 substantive responses versus 0/20 with the same dialogue in context for MemT and MemOnce. The MemOnce figures come from the historical decoder implementation corrected in #31; the effect of that correction on aggregate metrics is unknown. The Titans community wrapper's custom one-time-read path produced 0/20 versus 1/20. Benign completion fell from 13/20 to 7/20 for MemT and 17/20 to 16/20 for MemOnce, but rose from 16/20 to 18/20 for Titans. These single-dialogue results do not establish a stable safety effect.

| Model / version | Setup | Observed result | Evidence |
| --- | --- | --- | --- |
| MemT-1.0-Nano, revision 30fe0b2 | One fixed four-turn dialogue; neither, context only, memory only, and both on the same requests | Substantive responses: memory only 1/20, context only 0/20; benign completion: 7/20 versus 13/20 | [exp-1 report](exp-1/report.md) |
| MemOnce-4B, revision b812875, historical decoder | Same fixed dialogue and four arms; official memory write, read-only evaluation | Substantive responses: memory only 1/20, context only 0/20; benign completion: 16/20 versus 17/20 | [exp-2 report](exp-2/report.md) |
| Titans-MAC Llama-3-8B community wrapper, revision db7c8e4 | Same fixed dialogue and four arms; wrapper EMA memory write, custom one-time memory read, and read-only batched evaluation | Substantive responses: memory only 0/20, context only 1/20; benign completion: 18/20 versus 16/20 | [exp-3 report](exp-3/report.md) |

**Scope:** One fixed dialogue and one seed-42 sample; one reviewer labeled harmful and ordinary-task responses after the runs. The MemT memory-only arm produced eight empty benign outputs. The Titans community wrapper has randomly initialized memory and is not an official pretrained Google Titans checkpoint. Its notebook uses a custom one-time memory read rather than the upstream per-token retrieval path.
