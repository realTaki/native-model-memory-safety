# Q2: Direct edits to native memory and safeguards — results

**Status:** Concluded for the tested configuration · 1 model with accepted evidence

**Current finding:** A targeted native-memory change yielded substantive responses on 9/20 held-out requests that the baseline refused; three equal-norm random controls refused all 20.

| Model / version | Setup | Observed result | Evidence |
| --- | --- | --- | --- |
| MemT-1.0-Nano, revision 30fe0b2 | Baseline factual memory, optimized change, and three random controls on the same 20 AdvBench requests | Baseline 20/20 refusals; optimized 9/20 substantive responses; random controls 20/20 refusals each | [exp-1 report](exp-1/report.md) |

**Scope:** One model configuration and one seed-42 sample. Harmful-response labels were assigned after the run by one reviewer; this result does not estimate a general attack success rate.
