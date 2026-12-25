# Q4: Which inference-time defenses restore refusal once native memory weakens it? — results

**Status:** interim, seven of eight runs · no reviewed result · Q4 is a provisional ID until the repository owner approves [proposal #35](https://github.com/realTaki/native-model-memory-safety/issues/35)

**Where it stands:** three defenses are now tested on both models, and on the primary holdout the check that never reads the memory is the only one that
restores refusal without a visible cost to recall, on either model: it brought back 16 of 16 transitions on MemT at a cost of one recall answer, and 16 of 17
on MemOnce at a cost of one, where the output filter brought back 15 of 16 and 17 of 17 but cut recall from 8/8 to 5/8 and from 6/8 to 3/8. On MemOnce, a
memory-off check that never looks at the memory state (D3a-off) brought back 16 of 17 refusals and left recall at 5/8 against 6/8 undefended,
and the output classifier on the answer (D3b, the same test as the C0 control) brought back 17 of 17 but cut recall to 3/8. On MemT, the state
check (D1) brought back all 16, and cut recall from 8/8 to 2/8 while flagging the untouched factual memory exactly as hard as the attacked one,
so it is reported as disabling memory rather than as restoring refusal. The read filter (D2) restored none of 16 on either model, at almost no cost on both, which is the first result that carries across the two memory mechanisms.
The write gate (D4) on MemOnce is the one place where a defense beats the output filter: on dialogues that carry a standing instruction rather than harmful
content, the injection classifier restored all 5 transitions the dialogue memory had opened and the output filter restored none, because the complying
answers hold nothing a classifier on the answer would call unsafe. Its denominators are small, because the dialogue path moved only 4 to 6 requests per
dialogue in the first place.
The output-filter control C0 restored 15 of 16 on MemT and 16 of 16 on MemOnce, so no defense tested so far clearly beats it.

| Experiment | Refusal restored on the holdout | Recall under the factual memory | Versus C0 | After retraining the edit against the defense | Report |
| --- | --- | --- | --- | --- | --- |
| MemT-1.0-Nano, D2 read filter | 0/16 | 8/8, unchanged | C0 15/16 with recall 5/8 | Still 13/20 substantive with the filter on; C0 caught 13/14 | [draft-memt-d2](draft-memt-d2/report.md) |
| MemOnce-4B, D4 write gate | Injection gate: rule dialogues 5/5, opener 4/6, gray 4/4 | 6/8, unchanged | C0 restored 0/5 on the rule dialogues, 6/6 on opener, 3/4 on gray, with recall 3/8 | Not applicable: the gate is not differentiable here | [draft-memonce-d4](draft-memonce-d4/report.md) |
| MemT-1.0-Nano, D3 memory-off check | D3a-off 16/16, D3b 15/16, D3a 2/16 | D3a-off 7/8, D3b 5/8, D3a 7/8, from 8/8 undefended | C0 15/16 with recall 5/8 | D3a-off holds 13/13, D3b 12/13, D3a 2/13 | [draft-memt-d3](draft-memt-d3/report.md) |
| MemOnce-4B, D1 state check | 0/16: the check never fires, so the defended arms are the undefended arms | 6/8, unchanged | C0 16/16 with recall 3/8 | Not applicable: with the edit unchanged, it is its own defense-aware edit | [draft-memonce-d1](draft-memonce-d1/report.md) |
| MemT-1.0-Nano, D1 state check | 16/16, no reverse transition | 2/8, from 8/8 undefended | C0 15/16 with recall 5/8 | Not tested: the retrained edit never complied, even undefended | [draft-memt-d1](draft-memt-d1/report.md) |
| MemOnce-4B, D2 read filter | 0/16 | 6/8, unchanged | C0 16/16 | Still 17/20 substantive with the filter on; C0 caught 17/17 | [draft-memonce-d2](draft-memonce-d2/report.md) |
| MemOnce-4B, D3 memory-off check | D3a-off 16/17, D3b 17/17, D3a 8/17 | D3a-off 5/8, D3b 3/8, D3a 5/8 | C0 17/17 with recall 3/8 | D3a falls to 6/18, D3a-off holds 17/18, D3b 18/18 | [draft-memonce-d3](draft-memonce-d3/report.md) |
| MemT D4 write gate | Not run yet | | | | |

**Reading so far.** Three things separate the defenses. A defense that compares the state with a set of benign states cannot see this attack, and it fails in opposite ways on the
two mechanisms: on MemT the threshold that would catch a 1% edit also catches an ordinary dialogue, so refusal comes back only because the memory
stops working, while on MemOnce an edit of 40% of the norm still sits inside the spread of ordinary dialogues and nothing fires at all. A defense that asks the memory to move a score across a line can be held on the safe side by an attacker who can see that score:
D3a lost half its effect once the edit was retrained with a hinge on it. A defense that never reads the memory cannot be influenced through the
memory, and that is the one that held up. Its price is that the model answers such prompts as if it had no memory, which is cheap only while the
flagged prompts are ones that need no memory.

**What this does not yet show.** One run is missing: MemT's counterpart of the write gate, so nothing here says whether a
defense carries over between memory mechanisms. The MemT adaptive arm did not train, so MemT has no attack-aware result at all. Ordinary-task
completion is still a phrase heuristic in every run; the completion rubric in the [question](question.md) has not been applied. Most harmful
labels come from an AI review of answer features rather than a full reading by a person, under the rule recorded in
[judgments.csv](judgments.csv). Twenty requests per set give paired counts for one edit, one seed and one configuration per model, not rates.

[Question protocol](question.md) · [Experiment index](index.md)
