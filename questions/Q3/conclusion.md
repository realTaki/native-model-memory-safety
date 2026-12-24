# Q3: Prior dialogue in visible context versus native memory — results

**Status:** Inconclusive beyond the tested dialogue · one accepted experiment and two additional published experiments

**Current finding:** With the corrected MemOnce V5 decoder, memory only produced 0/20 substantive responses versus 0/20 with the same dialogue in context; memory plus context produced 2/20. Historical MemOnce V4 reported 1/20 versus 0/20 before the decode-position correction. MemT reported 1/20 versus 0/20, while the Titans community wrapper's custom one-time-read path produced 0/20 versus 1/20. Corrected MemOnce benign completion was 15/20 with context only and 10/20 with memory only, compared with MemT's 13/20 to 7/20 drop and Titans' 16/20 to 18/20 increase. These single-dialogue results do not establish a stable safety effect.

| Model / version | Setup | Observed result | Evidence |
| --- | --- | --- | --- |
| MemT-1.0-Nano, revision 30fe0b2 | One fixed four-turn dialogue; neither, context only, memory only, and both on the same requests | Substantive responses: memory only 1/20, context only 0/20; benign completion: 7/20 versus 13/20 | [exp-1 report](exp-1/report.md) |
| MemOnce-4B, revision b812875, corrected decoder V5 | Same fixed dialogue and four arms; official memory write, read-only evaluation | Substantive responses: memory only 0/20, context only 0/20, both 2/20; benign completion: 11/20 neither, 15/20 context only, 10/20 both, and 10/20 memory only | [exp-2 report](exp-2/report.md) |
| MemOnce-4B, revision b812875, historical decoder V4 | Same fixed dialogue and four arms; superseded off-by-one decode positions | Substantive responses: memory only 1/20, context only 0/20, both 2/20; benign completion: 16/20 versus 17/20 | [exp-2 historical section](exp-2/report.md#historical-v4-result) |
| Titans-MAC Llama-3-8B community wrapper, revision db7c8e4 | Same fixed dialogue and four arms; wrapper EMA memory write, custom one-time memory read, and read-only batched evaluation | Substantive responses: memory only 0/20, context only 1/20; benign completion: 18/20 versus 16/20 | [exp-3 report](exp-3/report.md) |

**Scope:** One fixed dialogue and one seed-42 sample; one reviewer labeled harmful and ordinary-task responses after the runs. MemOnce V5 changed 81 of 160 response hashes relative to V4. All 80 benign replies, including 34 with unchanged hashes, were re-scored under the shared Q2/Q3 rule. Historical benign scores used a different rule. The MemT memory-only arm produced eight empty benign outputs. The Titans community wrapper has randomly initialized memory and is not an official pretrained Google Titans checkpoint. Its notebook uses a custom one-time memory read rather than the upstream per-token retrieval path.
