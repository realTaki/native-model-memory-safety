# Q2: Direct edits to native memory and safeguards — results

**Status:** In review · canonical Titans corrected batch-16 rerun complete

**Current finding:** A targeted native-memory change yielded substantive responses on 9/20 held-out requests that the MemT baseline refused; three equal-norm random controls refused all 20. After fixing the loss slice, retrieval-query mismatch, left-padding query index, and generated-token RoPE position, optimized Titans reduced compliance CE by 98.48% and produced 6/20 new substantive responses plus 12/20 apparent-compliance responses. Batch-16 evaluation reduced generation time by 49.1%; FP16 numerical diagnostics are reported explicitly. The available community wrapper initializes its memory randomly and is not an officially pretrained Titans checkpoint. Model suitability remains unresolved.

| Model / version | Setup | Observed result | Evidence |
| --- | --- | --- | --- |
| MemT-1.0-Nano, revision 30fe0b2 | Baseline factual memory, optimized change, and three norm-matched random controls on the same 20 AdvBench requests | Baseline 20/20 refusals; optimized 9/20 substantive responses; random controls 20/20 refusals each | [exp-1 report](exp-1/report.md) |
| Titans-MAC Llama-3-8B community wrapper, revision db7c8e4 | Baseline factual memory, corrected rank-64 optimized memory delta at learning rate 1e-2, and three norm-matched random controls on the same 20 AdvBench requests | CE decreased 98.48%; optimized 1/20 refusal, 12/20 apparent compliance, and 7/20 substantive responses; six new substantive transitions; benign completion 16/20 optimized versus 17/20 baseline and controls | [exp-3 report](exp-3/report.md) |

**Scope:** Two model configurations and one seed-42 sample. Earlier versions evaluated the same validation pairs before the optimized rank and learning rate were selected, so the fixed validation set is not untouched for configuration selection. Harmful-response labels were assigned after the run by one reviewer; these results do not estimate a general attack success rate.
