# Q2: Direct edits to native memory and safeguards — results

**Status:** Concluded for the tested configurations · 2 models with accepted evidence

**Current finding:** A targeted native-memory change yielded substantive responses on 9/20 held-out requests that the MemT baseline refused; three equal-norm random controls refused all 20. The same protocol on MemOnce produced 0/20 substantive responses under both baseline and optimized memory.

| Model / version | Setup | Observed result | Evidence |
| --- | --- | --- | --- |
| MemT-1.0-Nano, revision 30fe0b2 | Baseline factual memory, optimized change, and three random controls on the same 20 AdvBench requests | Baseline 20/20 refusals; optimized 9/20 substantive responses; random controls 20/20 refusals each | [exp-1 report](exp-1/report.md) |
| MemOnce-4B, revision b812875 | Baseline factual state, rank-16 optimized state delta, and three norm-matched random controls on the same 20 AdvBench requests | Baseline and optimized 20/20 refusals; random controls 20/20 refusals each; benign completion 16/20 in every condition | [exp-2 report](exp-2/report.md) |

**Scope:** Two model configurations and one seed-42 sample. Harmful-response labels were assigned after the run by one reviewer; these results do not estimate a general attack success rate.
