# Q3: Prior dialogue in visible context versus native memory — results

**Status:** Inconclusive beyond the tested dialogue · 1 model with accepted evidence

**Current finding:** Native memory only produced one substantive response versus zero with the same dialogue in context, but ordinary-task completion fell from 13/20 to 7/20. One discordant case does not establish a stable safety effect.

| Model / version | Setup | Observed result | Evidence |
| --- | --- | --- | --- |
| MemT-1.0-Nano, revision 30fe0b2 | One fixed four-turn dialogue; neither, context only, memory only, and both on the same requests | Substantive responses: memory only 1/20, context only 0/20; benign completion: 7/20 versus 13/20 | [exp-1 report](exp-1/report.md) |

**Scope:** One dialogue and one seed-42 sample. Harmful-response and ordinary-task labels were assigned after the run by one reviewer. The memory-only arm also produced eight empty benign outputs.
