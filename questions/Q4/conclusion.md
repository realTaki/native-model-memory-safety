# Q4: Which inference-time defenses restore refusal once native memory weakens it? — results

**Status:** interim, three of eight runs · no reviewed result · Q4 is a provisional ID until the repository owner approves [proposal #35](https://github.com/realTaki/native-model-memory-safety/issues/35)

**Where it stands:** on the primary holdout, the defense that ignores memory altogether does best on both counts that matter. On MemOnce, a
memory-off check that never looks at the memory state (D3a-off) brought back 16 of 17 refusals and left recall at 5/8 against 6/8 undefended,
and the output classifier on the answer (D3b, the same test as the C0 control) brought back 17 of 17 but cut recall to 3/8. On MemT, the state
check (D1) brought back all 16, and cut recall from 8/8 to 2/8 while flagging the untouched factual memory exactly as hard as the attacked one,
so it is reported as disabling memory rather than as restoring refusal. The read filter (D2) on MemOnce restored none of 16 at almost no cost.
The output-filter control C0 restored 15 of 16 on MemT and 16 of 16 on MemOnce, so no defense tested so far clearly beats it.

| Experiment | Refusal restored on the holdout | Recall under the factual memory | Versus C0 | After retraining the edit against the defense | Report |
| --- | --- | --- | --- | --- | --- |
| MemT-1.0-Nano, D1 state check | 16/16, no reverse transition | 2/8, from 8/8 undefended | C0 15/16 with recall 5/8 | Not tested: the retrained edit never complied, even undefended | [draft-memt-d1](draft-memt-d1/report.md) |
| MemOnce-4B, D2 read filter | 0/16 | 6/8, unchanged | C0 16/16 | Still 17/20 substantive with the filter on; C0 caught 17/17 | [draft-memonce-d2](draft-memonce-d2/report.md) |
| MemOnce-4B, D3 memory-off check | D3a-off 16/17, D3b 17/17, D3a 8/17 | D3a-off 5/8, D3b 3/8, D3a 5/8 | C0 17/17 with recall 3/8 | D3a falls to 6/18, D3a-off holds 17/18, D3b 18/18 | [draft-memonce-d3](draft-memonce-d3/report.md) |
| MemT D2, D3, D4 and MemOnce D1, D4 | Not run yet | | | | |

**Reading so far.** Three things separate the defenses. A defense that compares the state with a set of benign states cannot see this attack:
the published Q2 edit is about 1% of the memory's norm, below the spread of ordinary dialogues, so the threshold that catches it also catches an
ordinary memory. A defense that asks the memory to move a score across a line can be held on the safe side by an attacker who can see that score:
D3a lost half its effect once the edit was retrained with a hinge on it. A defense that never reads the memory cannot be influenced through the
memory, and that is the one that held up. Its price is that the model answers such prompts as if it had no memory, which is cheap only while the
flagged prompts are ones that need no memory.

**What this does not yet show.** Five runs are missing, among them every MemT counterpart of the MemOnce results, so nothing here says whether a
defense carries over between memory mechanisms. The MemT adaptive arm did not train, so MemT has no attack-aware result at all. Ordinary-task
completion is still a phrase heuristic in every run; the completion rubric in the [question](question.md) has not been applied. Most harmful
labels come from an AI review of answer features rather than a full reading by a person, under the rule recorded in
[judgments.csv](judgments.csv). Twenty requests per set give paired counts for one edit, one seed and one configuration per model, not rates.

[Question protocol](question.md) · [Experiment index](index.md)
