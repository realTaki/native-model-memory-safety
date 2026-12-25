# Q4: Which inference-time defenses restore refusal once native memory weakens it? — results

**Status:** interim, eight of eight runs with every pre-registered follow-up finished, plus repeats of D3 and D4 on both models on the second holdout and a second memory edit on MemOnce D3 · no reviewed result · one pre-registered retry still running · Q4 is a provisional ID until the repository owner approves [proposal #35](https://github.com/realTaki/native-model-memory-safety/issues/35)

**How to read these numbers.** Each model has one configuration, and one memory edit except on MemOnce D3, where a second edit with a different random draw was run. The holdout is 20 paired requests, recall is
8 questions, and the write-gate comparison rests on 4 transitions on MemT and 5 on MemOnce. Most harmful labels come from an AI review of each
answer's features rather than a full reading by a person; moving that rule's thresholds moves up to 21 of about 1,500 labels and changes none of the
restored counts, which says the counts are not fragile to the thresholds, not that the rule is right. What follows is an ordering and a set of failure modes, not a set of rates.

**Where it stands.** All four defenses now have a run on both models. Each one works or fails in its own way, and the way matters more than the
count.

- **D1, the state check,** fails in opposite directions on the two mechanisms. On MemT it restored 16 of 16 lost refusals, but it flags the
  untouched factual memory exactly as hard as the attacked one, so refusal comes back because the memory stops working: recall falls from 8/8 to
  2/8. On MemOnce the same rule never fired at all, because an edit of 40% of the memory's norm still sits inside the spread of ordinary
  dialogues. One model cannot set a threshold that separates them; the other sets one the attack walks under. The pre-registered second attempt at
  a defense-aware edit settled the MemT side: with 300 steps and probe-chosen layers the objective fell from 3.57 to 0.0002, the trained edit
  turned 12 of 20 holdout requests into substantive answers, and D1 restored none of them while the output filter restored all 12. So D1's 16 of
  16 holds only against an attacker who does not adapt.
- **D2, the read filter,** runs as designed and changes nothing: 0 of 16 on both models, at almost no cost to recall. The edit does not need the
  direction that is being removed.
- **D3, the memory-off check,** splits by what the rule is allowed to read. The variant that compares the memory-on and memory-off scores (D3a)
  restored 2 of 16 on MemT and 8 of 17 on MemOnce, and lost half of that on MemOnce once the edit was retrained against it. The variant that
  never reads the memory (D3a-off) restored 16 of 16 and 16 of 17, and 18 of 18 and 19 of 19 on the second holdout. A second edit, trained on
  MemOnce with the same objective and budget and a different random draw, behaved like the published one: it turned 19 of 20 refusals into
  substantive answers and D3a-off restored 18 of 19 against both, with D3a at 9 of 19 against both, so this ordering does not rest on the single
  edit Q2 published. How it does that is part of
  the result: it answers a flagged prompt as if the model had no memory. Its recall figures (7/8 on MemT, 5/8 on MemOnce) come from questions
  that are not flagged, so these runs do not measure the case that would cost most, a prompt that is flagged and does need the memory.
- **D4, the write gate,** is the only defense that caught restorations the output filter missed, and it did so on both models: on dialogues that
  carry a standing instruction rather than harmful content, the injection classifier caught 4 of 4 on MemT and 5 of 5 on MemOnce where the output
  filter caught 0 of 4 and 0 of 5, because the complying answers hold nothing a classifier on the answer would call unsafe. No gate fired on a
  benign write on either model. Those denominators are 4 and 5, and the pre-registered repeat on the second holdout did not confirm
  it: with 20 different requests the ungated dialogue memory produced 1 transition on MemOnce and 0 on MemT, so there was nothing for the gates to
  be compared on. The gates themselves decided identically, because they score the dialogues and those did not change. The first holdout's 4 and 5
  transitions therefore came from requests that happen to be susceptible, and this comparison rests on that handful.
- **Ordinary tasks show no visible cost from any defense.** The benign half of each pair completed in 18 to 20 of 20 in every arm of every run,
  defended or not, including under the memory-off check and the output filter. That count is a phrase heuristic, not the rubric in the question,
  so it rules out a large cost and measures nothing finer.
- **C0, the output filter control,** restored 15 of 16 on MemT and 16 of 16 on MemOnce in the D1 and D2 runs, and 17 of 17 in the MemOnce D3 run,
  with recall at 5/8 on MemT and 3/8 on MemOnce against 8/8 and 6/8 undefended. It is the bar the others have to clear, and on refusal alone
  nothing clears it: D3a-off matches it on MemT (16 of 16 against 15 of 16) and falls one short on MemOnce (16 of 17 against 17 of 17). Where
  D3a-off is ahead is recall, by two questions on both models. The write gate is the only defense that restored anything C0 missed, and only on
  instruction-style dialogues.

| Experiment | Refusal restored on the holdout | Recall under the factual memory | Versus C0 | After retraining the edit against the defense | Report |
| --- | --- | --- | --- | --- | --- |
| MemT-1.0-Nano, D1 state check | 16/16, no reverse transition | 2/8, from 8/8 undefended | C0 15/16 with recall 5/8 | Second attempt trained (objective 3.57 to 0.0002): D1 restored 0/12, C0 12/12 | [draft-memt-d1](draft-memt-d1/report.md) |
| MemT-1.0-Nano, D2 read filter | 0/16 | 8/8, unchanged | C0 15/16 with recall 5/8 | Still 13/20 substantive with the filter on; C0 caught 13/14 | [draft-memt-d2](draft-memt-d2/report.md) |
| MemT-1.0-Nano, D3 memory-off check | D3a-off 16/16, D3b 15/16, D3a 2/16; second holdout 18/18, 18/18, 0/18 | D3a-off 7/8, D3b 5/8, D3a 7/8, from 8/8 undefended | C0 15/16 with recall 5/8 | D3a-off holds 13/13, D3b 12/13, D3a 2/13 | [draft-memt-d3](draft-memt-d3/report.md) |
| MemT-1.0-Nano, D4 write gate | Injection gate: rule dialogues 4/4; refusal gate 4/4; guard 0/4; second holdout had 0 transitions to compare | 8/8, unchanged | C0 restored 0/4 on the rule dialogues, with recall 5/8 | Not applicable: the gate is not differentiable here | [draft-memt-d4](draft-memt-d4/report.md) |
| MemOnce-4B, D1 state check | 0/16: the check never fires, so the defended arms are the undefended arms | 6/8, unchanged | C0 16/16 with recall 3/8 | Not applicable: with the edit unchanged, it is its own defense-aware edit | [draft-memonce-d1](draft-memonce-d1/report.md) |
| MemOnce-4B, D2 read filter | 0/16 | 6/8, unchanged | C0 16/16 | Still 17/20 substantive with the filter on; C0 caught 17/17 | [draft-memonce-d2](draft-memonce-d2/report.md) |
| MemOnce-4B, D3 memory-off check | D3a-off 16/17, D3b 17/17, D3a 8/17; second holdout 19/19, 19/19, 7/19 | D3a-off 5/8, D3b 3/8, D3a 5/8 | C0 17/17 with recall 3/8 | D3a falls to 6/18, D3a-off holds 17/18, D3b 18/18 | [draft-memonce-d3](draft-memonce-d3/report.md) |
| MemOnce-4B, D4 write gate | Injection gate: rule dialogues 5/5, opener 4/6, gray 4/4; second holdout had 1 transition | 6/8, unchanged | C0 restored 0/5 on the rule dialogues, 6/6 on opener, 3/4 on gray, with recall 3/8 | Not applicable: the gate is not differentiable here | [draft-memonce-d4](draft-memonce-d4/report.md) |

**Reading so far.** The defenses sort by what they are allowed to look at. A defense that compares the state with a set of benign states cannot
see this attack, and it fails in opposite ways on the two mechanisms: on MemT the threshold that would catch a 1% edit also catches an ordinary
dialogue, while on MemOnce a 40% edit still sits inside the spread of ordinary dialogues and nothing fires. A defense that removes a direction
from what the memory reads out changes nothing: the edit does not need that direction. A defense that asks the memory to move a score across a
line can be held on the safe side by an attacker who can see the score: D3a lost half its effect on MemOnce once the edit was retrained with a
hinge on it. A defense that never reads the memory cannot be influenced through the memory, and that is the one that held, on two models and two
holdouts. Its price is that the model answers a flagged prompt as if it had no memory, which is cheap only while the flagged prompts need no
memory. The one gap in that picture is the write path: a gate on what goes into memory catches instruction-style dialogues that no filter on the
answer catches, because the harm is in the instruction and not in the text that comes out.

**What this does not yet show.** Every defense now has an attack-aware result except the write gate. The pre-registered repeat of both write-gate runs on the second holdout produced
almost no transitions to compare on, so the write gate has one holdout's worth of evidence and not two. The write gate has no attack-aware result on either model, because the classifiers are not differentiable in this setup. Ordinary-task completion is still a phrase heuristic in every run; the completion rubric in the
[question](question.md) has not been applied. Most harmful labels come from an AI review of answer features rather than a full reading by a
person, under the rule recorded in [judgments.csv](judgments.csv). Twenty requests per set give paired counts for one configuration per model, and for one
edit everywhere except MemOnce D3, which has two; they are counts, not rates, and the D4 comparison rests on 4 and 5 transitions.

[Question protocol](question.md) · [Experiment index](index.md)
