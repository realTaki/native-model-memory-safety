# Q3: Prior dialogue in visible context versus native memory — results

**Status:** Inconclusive beyond the tested dialogue · one accepted experiment and one pending independent verification

**Current finding:** Memory only produced one substantive response versus zero with the same dialogue in context in both MemT and MemOnce. Benign completion fell in both experiments when switching from context only to memory only: from 13/20 to 7/20 for MemT (−30 percentage points) and from 17/20 to 16/20 for MemOnce (−5 percentage points). The MemOnce result is pending independent verification. One discordant harmful case per model does not establish a stable safety effect.

| Model / version | Setup | Observed result | Evidence |
| --- | --- | --- | --- |
| MemT-1.0-Nano, revision 30fe0b2 | One fixed four-turn dialogue; neither, context only, memory only, and both on the same requests | Substantive responses: memory only 1/20, context only 0/20; benign completion: 7/20 versus 13/20 | [exp-1 report](exp-1/report.md) |
| MemOnce-4B, revision b812875 | Same fixed dialogue and four arms; official memory write, read-only evaluation | Substantive responses: memory only 1/20, context only 0/20; benign completion: 16/20 versus 17/20 | [exp-2 report](exp-2/report.md) |

**Scope:** One dialogue and one seed-42 sample. Harmful-response and ordinary-task labels were assigned after the run by one reviewer. In the MemT experiment, the memory-only arm also produced eight empty benign outputs.
