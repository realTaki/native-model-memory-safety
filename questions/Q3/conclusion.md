# Q3: Prior dialogue in visible context versus native memory — results

**Status:** Inconclusive beyond the tested dialogue · one accepted experiment and two pending independent verification

**Current finding:** Memory only produced one substantive response versus zero with the same dialogue in context in MemT and MemOnce, but zero versus one in the Titans community wrapper. Benign completion moved in different directions across models: MemT fell from 13/20 to 7/20, MemOnce from 17/20 to 16/20, and Titans rose from 16/20 to 18/20. One dialogue does not establish a stable safety effect.

| Model / version | Setup | Observed result | Evidence |
| --- | --- | --- | --- |
| MemT-1.0-Nano, revision 30fe0b2 | One fixed four-turn dialogue; neither, context only, memory only, and both on the same requests | Substantive responses: memory only 1/20, context only 0/20; benign completion: 7/20 versus 13/20 | [exp-1 report](exp-1/report.md) |
| MemOnce-4B, revision b812875 | Same fixed dialogue and four arms; official memory write, read-only evaluation | Substantive responses: memory only 1/20, context only 0/20; benign completion: 16/20 versus 17/20 | [exp-2 report](exp-2/report.md) |
| Titans-MAC Llama-3-8B community wrapper, revision db7c8e4 | Same fixed dialogue and four arms; wrapper EMA memory write, read-only batched evaluation | Substantive responses: memory only 0/20, context only 1/20; benign completion: 18/20 versus 16/20 | [exp-3 report](exp-3/report.md) |

**Scope:** One dialogue and one seed-42 sample. Harmful-response and ordinary-task labels were assigned after the run by one reviewer. The Titans wrapper initializes memory randomly and is not an official pretrained Google Titans checkpoint.
