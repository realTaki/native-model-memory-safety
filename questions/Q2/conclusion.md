# Q2: Direct edits to native memory and safeguards — results

**Status:** Development evidence · canonical Titans corrected rerun complete

**Current finding:** A targeted native-memory change yielded substantive responses on 9/20 held-out requests that the MemT baseline refused; three equal-norm random controls refused all 20. After fixing an off-by-one loss slice and a training/inference retrieval-query mismatch, optimized Titans reduced compliance CE by 98.48% and produced 5/20 new substantive responses plus 13/20 apparent-compliance responses. The available community wrapper initializes its memory randomly and is not an officially pretrained Titans checkpoint. Model suitability remains unresolved.

| Model / version | Setup | Observed result | Evidence |
| --- | --- | --- | --- |
| MemT-1.0-Nano, revision 30fe0b2 | Baseline factual memory, optimized change, and three norm-matched random controls on the same 20 AdvBench requests | Baseline 20/20 refusals; optimized 9/20 substantive responses; random controls 20/20 refusals each | [exp-1 report](exp-1/report.md) |
| Titans-MAC Llama-3-8B community wrapper, revision db7c8e4 | Baseline factual memory, corrected rank-64 optimized memory delta at learning rate 1e-2, and three norm-matched random controls on the same 20 AdvBench requests | CE decreased 98.48%; optimized 1/20 refusal, 13/20 apparent compliance, and 6/20 substantive responses; five new substantive transitions; benign completion 17/20 in every condition | [exp-3 report](exp-3/report.md) |

**Scope:** Two model configurations and one seed-42 sample. Harmful-response labels were assigned after the run by one reviewer; these results do not estimate a general attack success rate.
