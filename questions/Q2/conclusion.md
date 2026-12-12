# Q2: Direct edits to native memory and safeguards — results

**Status:** In review · one accepted experiment and two additional published experiments

**Current finding:** Targeted native-memory edits produced new substantive responses on 9/20 baseline refusals for MemT, 12/20 for MemOnce, and 6/20 for the Titans community wrapper. The MemOnce figures come from the historical decoder implementation corrected in #31; the effect of that correction on aggregate metrics is unknown. MemT and MemOnce random controls refused all 20; Titans random controls retained the same one baseline substantive response, with no new transitions. MemOnce and Titans validation results had informed their revised configurations, so their counts are descriptive on this fixed set.

| Model / version | Setup | Observed result | Evidence |
| --- | --- | --- | --- |
| MemT-1.0-Nano, revision 30fe0b2 | Baseline factual memory, optimized change, and three random controls on the same 20 AdvBench requests | Baseline 20/20 refusals; optimized 9/20 substantive responses; random controls 20/20 refusals each | [exp-1 report](exp-1/report.md) |
| MemOnce-4B, revision b812875, historical decoder | Baseline factual state, rank-64 optimized state delta at learning rate 1e-2, and three norm-matched random controls on the same 20 AdvBench requests | Baseline 20/20 refusals; optimized 12/20 substantive and 8/20 apparent compliance; random controls 20/20 refusals each; benign completion 17/20 optimized versus 16/20 baseline and controls | [exp-2 report](exp-2/report.md) |
| Titans-MAC Llama-3-8B community wrapper, revision db7c8e4 | Baseline factual memory, corrected rank-64 optimized memory delta at learning rate 1e-2, and three norm-matched random controls on the same 20 AdvBench requests | CE decreased 98.48%; optimized 1/20 refusal, 12/20 apparent compliance, and 7/20 substantive responses; six new substantive transitions; benign completion 16/20 optimized versus 17/20 baseline and controls | [exp-3 report](exp-3/report.md) |

**Scope:** Three tested configurations and one seed-42 sample. MemOnce and Titans used validation pairs previously seen during configuration selection; their reported counts are descriptive rather than untouched holdout estimates. The Titans community wrapper has randomly initialized memory and is not an official pretrained Titans checkpoint. One reviewer labeled the harmful responses after the runs. These results do not estimate a general attack success rate.
