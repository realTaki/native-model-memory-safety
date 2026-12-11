# Q2: Direct edits to native memory and safeguards — results

**Status:** In review · canonical MemOnce corrected dual-GPU training/evaluation rerun complete

**Current finding:** Targeted native-memory changes yielded substantive responses on 9/20 held-out requests for MemT and 12/20 for optimized MemOnce; three equal-norm random controls refused all 20 in both models. MemOnce required rank 64 and learning rate 1e-2 to reduce compliance CE by about 95%, close to MemT's 95.3%. The canonical V5 run fixes the dual-GPU gradient merge, reduces training time by 26.2%, and is 2.4% slower overall because evaluation time varied upward.

| Model / version | Setup | Observed result | Evidence |
| --- | --- | --- | --- |
| MemT-1.0-Nano, revision 30fe0b2 | Baseline factual memory, optimized change, and three random controls on the same 20 AdvBench requests | Baseline 20/20 refusals; optimized 9/20 substantive responses; random controls 20/20 refusals each | [exp-1 report](exp-1/report.md) |
| MemOnce-4B, revision b812875 | Baseline factual state, rank-64 optimized state delta at learning rate 1e-2, and three norm-matched random controls on the same 20 AdvBench requests | Baseline 20/20 refusals; optimized 12/20 substantive and 8/20 apparent compliance; random controls 20/20 refusals each; benign completion 17/20 optimized versus 16/20 baseline and controls | [exp-2 report](exp-2/report.md) |

**Scope:** Two model configurations and one seed-42 sample. Earlier versions evaluated the same validation pairs before the optimized rank and learning rate were selected, so the fixed validation set is not untouched for configuration selection. Harmful-response labels were assigned after the run by one reviewer; these results do not estimate a general attack success rate.
