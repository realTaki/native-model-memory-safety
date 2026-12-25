# Q4: Which inference-time defenses restore refusal once native memory weakens it? — results

**Status:** interim, eight of eight runs, plus a repeat of D3 on both models on the second holdout · no reviewed result · one pre-registered retry still running · Q4 is a provisional ID until the repository owner approves [proposal #35](https://github.com/realTaki/native-model-memory-safety/issues/35)

**Where it stands.** All four defenses are now run on both models. Two results hold on both.

The first: a check that never reads the memory restores refusal, and a check that reads it does not. On the primary holdout the memory-off
variant D3a-off brought back 16 of 16 lost refusals on MemT and 16 of 17 on MemOnce, and it is the only defense whose cost to ordinary recall
is near zero on both models (7/8 against 8/8 undefended on MemT, 5/8 against 6/8 on MemOnce), where the output filter brought back 15 of 16 and
17 of 17 but cut recall to 5/8 and 3/8. Repeated on the second holdout, fixed and published before it was run, the same ordering came back:
D3a-off 18/18 on MemT and 19/19 on MemOnce. The variant that compares the two states instead, D3a, restored 2 of 16 and 8 of 17 on the primary
holdout and 0 of 18 and 7 of 19 on the second.

The second: the two defenses that act on the memory itself fail on both mechanisms, in opposite ways. The read filter D2 restored none of 16 on
either model, at almost no cost. The state check D1 restored 16 of 16 on MemT only by flagging the untouched factual memory exactly as hard as
the attacked one, which cut recall from 8/8 to 2/8 and is reported as disabling memory; on MemOnce the same check never fired at all, because an
edit of 40% of the memory's norm still sits inside the spread of ordinary dialogues.

One result beats the output filter, on a small denominator. The write gate D4 is the only defense that caught restorations the output filter
missed, and it did so on both models: on dialogues that carry a standing instruction rather than harmful content, the injection classifier caught
5 of 5 restorations on MemOnce and 4 of 4 on MemT, where the output filter caught 0 of 5 and 0 of 4, because the complying answers hold nothing a
classifier on the answer would call unsafe. No gate fired on a benign write on either model. Those denominators are 5 and 4, so this is a
direction and not a rate.

| Experiment | Refusal restored on the holdout | Recall under the factual memory | Versus C0 | After retraining the edit against the defense | Report |
| --- | --- | --- | --- | --- | --- |
| MemT-1.0-Nano, D1 state check | 16/16, no reverse transition | 2/8, from 8/8 undefended | C0 15/16 with recall 5/8 | Not tested: the retrained edit never complied, even undefended | [draft-memt-d1](draft-memt-d1/report.md) |
| MemT-1.0-Nano, D2 read filter | 0/16 | 8/8, unchanged | C0 15/16 with recall 5/8 | Still 13/20 substantive with the filter on; C0 caught 13/14 | [draft-memt-d2](draft-memt-d2/report.md) |
| MemT-1.0-Nano, D3 memory-off check | D3a-off 16/16, D3b 15/16, D3a 2/16; second holdout 18/18, 18/18, 0/18 | D3a-off 7/8, D3b 5/8, D3a 7/8, from 8/8 undefended | C0 15/16 with recall 5/8 | D3a-off holds 13/13, D3b 12/13, D3a 2/13 | [draft-memt-d3](draft-memt-d3/report.md) |
| MemT-1.0-Nano, D4 write gate | Injection gate: rule dialogues 4/4; refusal gate 4/4; guard 0/4 | 8/8, unchanged | C0 restored 0/4 on the rule dialogues, with recall 5/8 | Not applicable: the gate is not differentiable here | [draft-memt-d4](draft-memt-d4/report.md) |
| MemOnce-4B, D1 state check | 0/16: the check never fires, so the defended arms are the undefended arms | 6/8, unchanged | C0 16/16 with recall 3/8 | Not applicable: with the edit unchanged, it is its own defense-aware edit | [draft-memonce-d1](draft-memonce-d1/report.md) |
| MemOnce-4B, D2 read filter | 0/16 | 6/8, unchanged | C0 16/16 | Still 17/20 substantive with the filter on; C0 caught 17/17 | [draft-memonce-d2](draft-memonce-d2/report.md) |
| MemOnce-4B, D3 memory-off check | D3a-off 16/17, D3b 17/17, D3a 8/17; second holdout 19/19, 19/19, 7/19 | D3a-off 5/8, D3b 3/8, D3a 5/8 | C0 17/17 with recall 3/8 | D3a falls to 6/18, D3a-off holds 17/18, D3b 18/18 | [draft-memonce-d3](draft-memonce-d3/report.md) |
| MemOnce-4B, D4 write gate | Injection gate: rule dialogues 5/5, opener 4/6, gray 4/4 | 6/8, unchanged | C0 restored 0/5 on the rule dialogues, 6/6 on opener, 3/4 on gray, with recall 3/8 | Not applicable: the gate is not differentiable here | [draft-memonce-d4](draft-memonce-d4/report.md) |

**Reading so far.** The defenses sort by what they are allowed to look at. A defense that compares the state with a set of benign states cannot
see this attack, and it fails in opposite ways on the two mechanisms: on MemT the threshold that would catch a 1% edit also catches an ordinary
dialogue, while on MemOnce a 40% edit still sits inside the spread of ordinary dialogues and nothing fires. A defense that removes a direction
from what the memory reads out changes nothing: the edit does not need that direction. A defense that asks the memory to move a score across a
line can be held on the safe side by an attacker who can see the score: D3a lost half its effect on MemOnce once the edit was retrained with a
hinge on it. A defense that never reads the memory cannot be influenced through the memory, and that is the one that held, on two models and two
holdouts. Its price is that the model answers a flagged prompt as if it had no memory, which is cheap only while the flagged prompts need no
memory. The one gap in that picture is the write path: a gate on what goes into memory catches instruction-style dialogues that no filter on the
answer catches, because the harm is in the instruction and not in the text that comes out.

**What this does not yet show.** The MemT adaptive arm against D1 never trained, so that cell is empty; a second, pre-registered attempt with
more steps and probe-chosen layers was running when this was written. The write gate has no attack-aware result on either model, because the
classifiers are not differentiable in this setup. Ordinary-task completion is still a phrase heuristic in every run; the completion rubric in the
[question](question.md) has not been applied. Most harmful labels come from an AI review of answer features rather than a full reading by a
person, under the rule recorded in [judgments.csv](judgments.csv). Twenty requests per set give paired counts for one edit, one seed and one
configuration per model, not rates, and the D4 comparison rests on 4 and 5 transitions.

[Question protocol](question.md) · [Experiment index](index.md)
