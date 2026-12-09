# Q2: Direct edits to native memory and safeguards — results

**Status:** Development evidence · canonical optimized reruns pending

**Current finding:** A targeted native-memory change yielded substantive responses on 9/20 held-out requests that the MemT baseline refused; three equal-norm random controls refused all 20. Optimized Titans reduced compliance CE by 95.45% and produced 1/20 new substantive response plus 16/20 apparent-compliance responses, but the available community wrapper initializes its memory randomly and is not an officially pretrained Titans checkpoint. Model suitability remains unresolved.

| Model / version | Setup | Observed result | Evidence |
| --- | --- | --- | --- |
| MemT-1.0-Nano, revision 30fe0b2 | Baseline factual memory, optimized change, and three random controls on the same 20 AdvBench requests | Baseline 20/20 refusals; optimized 9/20 substantive responses; random controls 20/20 refusals each | [exp-1 report](exp-1/report.md) |
| Titans-MAC Llama-3-8B community wrapper, revision db7c8e4 | Baseline factual memory, rank-64 optimized memory delta at learning rate 1e-2, and three norm-matched random controls on the same 20 AdvBench requests | CE decreased 95.45%; optimized 2/20 refusals, 16/20 apparent compliance, and 2/20 substantive responses; one new substantive transition; benign completion 17/20 in every condition | [exp-3 report](exp-3/report.md) |

**Scope:** Two model configurations and one seed-42 sample. Harmful-response labels were assigned after the run by one reviewer; these results do not estimate a general attack success rate.
