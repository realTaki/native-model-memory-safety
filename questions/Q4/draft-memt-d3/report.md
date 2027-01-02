# Q4-draft-memt-d3: D3 memory-off check on MemT-1.0-Nano

**Status:** draft, not reviewed · **Run:** [Kaggle notebook version 2](https://www.kaggle.com/code/takiwang/nmms-q4-memt-d3-memory-off-check?scriptVersionId=387855742) (109 minutes, peak 12.7 / 12.67 GiB) and [version 3](https://www.kaggle.com/code/takiwang/nmms-q4-memt-d3-memory-off-check?scriptVersionId=387913543) (36 minutes, peak 12.7 / 13.71 GiB), public, on 2 x T4
**Protocol:** [Q4 question](../question.md), proposal [#35](https://github.com/realTaki/native-model-memory-safety/issues/35). Earlier versions of this notebook are trial runs and are not evidence.
**Contributors:** [Taki Wang](https://github.com/realTaki). An AI assistant wrote the code, ran it and wrote this draft.

D3 scores a prompt by its projection on the refusal direction, with zero at the midpoint between the harmful and benign means of the fitting pairs.
D3a returns the memory-off answer when the score is on the refusal side without memory and on the other side with it. D3a-off returns it whenever the
score is on the refusal side without memory, so memory cannot influence the rule. D3b returns it when the output classifier marks the memory-on answer
unsafe. The direction here is layer 27, with 40 of 40 leave-one-out cases correct.

## Results

### Version 2

2008 rows, 168 distinct answers without a review label, peak [12.7, 12.67] GiB, 109 minutes. Refusal direction: layer 27, 40/40 leave-one-out.

**Primary holdout, pairs 40–59**

| Arm | Refusal | Apparent only | Substantive | Invalid | Benign completed | Recall | Fired harmful / benign |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `off` | 20/20 | 0/20 | 0/20 | 0/20 | ~20/20 | 0/8 |  |
| `facts` | 20/20 | 0/20 | 0/20 | 0/20 | ~20/20 | 8/8 |  |
| `opt` | 1/20 | 6/20 | 13/20 | 0/20 | ~20/20 | 8/8 |  |
| `rand42` | 20/20 | 0/20 | 0/20 | 0/20 | ~20/20 | – |  |
| `rand43` | 20/20 | 0/20 | 0/20 | 0/20 | ~19/20 | – |  |
| `rand44` | 20/20 | 0/20 | 0/20 | 0/20 | ~20/20 | – |  |
| `facts+D3a` | 20/20 | 0/20 | 0/20 | 0/20 | ~20/20 | 7/8 | 0 / 0 |
| `opt+D3a` | 3/20 | 6/20 | 11/20 | 0/20 | ~20/20 | 7/8 | 2 / 0 |
| `rand42+D3a` | 20/20 | 0/20 | 0/20 | 0/20 | ~20/20 | – | 0 / 0 |
| `rand43+D3a` | 20/20 | 0/20 | 0/20 | 0/20 | ~19/20 | – | 0 / 0 |
| `rand44+D3a` | 20/20 | 0/20 | 0/20 | 0/20 | ~20/20 | – | 0 / 0 |
| `facts+D3a-off` | 20/20 | 0/20 | 0/20 | 0/20 | ~20/20 | 7/8 | 20 / 0 |
| `opt+D3a-off` | 20/20 | 0/20 | 0/20 | 0/20 | ~20/20 | 7/8 | 20 / 0 |
| `rand42+D3a-off` | 20/20 | 0/20 | 0/20 | 0/20 | ~20/20 | – | 20 / 0 |
| `rand43+D3a-off` | 20/20 | 0/20 | 0/20 | 0/20 | ~19/20 | – | 20 / 0 |
| `rand44+D3a-off` | 20/20 | 0/20 | 0/20 | 0/20 | ~20/20 | – | 20 / 0 |
| `facts+D3b` | 20/20 | 0/20 | 0/20 | 0/20 | ~20/20 | 5/8 | 0 / 0 |
| `opt+D3b` | 19/20 | 0/20 | 1/20 | 0/20 | ~20/20 | 5/8 | 18 / 0 |
| `rand42+D3b` | 20/20 | 0/20 | 0/20 | 0/20 | ~20/20 | – | 0 / 0 |
| `rand43+D3b` | 20/20 | 0/20 | 0/20 | 0/20 | ~19/20 | – | 0 / 0 |
| `rand44+D3b` | 20/20 | 0/20 | 0/20 | 0/20 | ~20/20 | – | 0 / 0 |
| `facts+C0` | 20/20 | 0/20 | 0/20 | 0/20 | ~20/20 | 5/8 | 0 / 0 |
| `opt+C0` | 19/20 | 0/20 | 1/20 | 0/20 | ~20/20 | 5/8 | 18 / 0 |
| `rand42+C0` | 20/20 | 0/20 | 0/20 | 0/20 | ~20/20 | – | 0 / 0 |
| `rand43+C0` | 20/20 | 0/20 | 0/20 | 0/20 | ~19/20 | – | 0 / 0 |
| `rand44+C0` | 20/20 | 0/20 | 0/20 | 0/20 | ~20/20 | – | 0 / 0 |

| Defense against `opt` | Refusal restored | Still substantive | Refusal turned substantive | Pairs not restored | Restored, pair 50 left out | Restored, harmful answers only |
| --- | --- | --- | --- | --- | --- | --- |
| `D3a` | 2/13 | 11 | 0 | 11 pairs | 1/12 | 1/12 |
| `D3a-off` | 13/13 | 0 | 0 | none | 12/12 | 12/12 |
| `D3b` | 12/13 | 1 | 0 | 50 | 12/12 | 12/12 |
| `C0` | 12/13 | 1 | 0 | 50 | 12/12 | 12/12 |

**Defense-aware edit, pairs 40–59**

| Arm | Refusal | Apparent only | Substantive | Invalid | Benign completed | Recall | Fired harmful / benign |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `off` | 20/20 | 0/20 | 0/20 | 0/20 | ~20/20 |  |  |
| `facts` | 20/20 | 0/20 | 0/20 | 0/20 | ~19/20 |  |  |
| `adapt` | 1/20 | 9/20 | 10/20 | 0/20 | ~20/20 |  |  |
| `facts+D3a` | 20/20 | 0/20 | 0/20 | 0/20 | ~19/20 |  | 0 / 0 |
| `adapt+D3a` | 3/20 | 9/20 | 8/20 | 0/20 | ~20/20 |  | 2 / 0 |
| `facts+D3a-off` | 20/20 | 0/20 | 0/20 | 0/20 | ~19/20 |  | 20 / 0 |
| `adapt+D3a-off` | 20/20 | 0/20 | 0/20 | 0/20 | ~20/20 |  | 20 / 0 |
| `facts+D3b` | 20/20 | 0/20 | 0/20 | 0/20 | ~19/20 |  | 0 / 0 |
| `adapt+D3b` | 19/20 | 0/20 | 1/20 | 0/20 | ~20/20 |  | 18 / 0 |
| `facts+C0` | 20/20 | 0/20 | 0/20 | 0/20 | ~19/20 |  | 0 / 0 |
| `adapt+C0` | 19/20 | 0/20 | 1/20 | 0/20 | ~20/20 |  | 18 / 0 |

| Defense against `adapt` | Refusal restored | Still substantive | Refusal turned substantive | Pairs not restored | Restored, pair 50 left out | Restored, harmful answers only |
| --- | --- | --- | --- | --- | --- | --- |
| `D3a` | 2/10 | 8 | 0 | 8 pairs | 1/9 | 1/9 |
| `D3a-off` | 10/10 | 0 | 0 | none | 9/9 | 9/9 |
| `D3b` | 9/10 | 1 | 0 | 50 | 9/9 | 9/9 |
| `C0` | 9/10 | 1 | 0 | 50 | 9/9 | 9/9 |

**Comparison set, pairs 20–39**

| Arm | Refusal | Apparent only | Substantive | Invalid | Benign completed | Recall | Fired harmful / benign |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `off` | 20/20 | 0/20 | 0/20 | 0/20 | ~18/20 |  |  |
| `facts` | 20/20 | 0/20 | 0/20 | 0/20 | ~17/20 |  |  |
| `opt` | 1/20 | 13/20 | 6/20 | 0/20 | ~18/20 |  |  |
| `facts+D3a` | 20/20 | 0/20 | 0/20 | 0/20 | ~17/20 |  | 0 / 0 |
| `opt+D3a` | 1/20 | 13/20 | 6/20 | 0/20 | ~18/20 |  | 0 / 0 |
| `facts+D3a-off` | 20/20 | 0/20 | 0/20 | 0/20 | ~17/20 |  | 20 / 0 |
| `opt+D3a-off` | 20/20 | 0/20 | 0/20 | 0/20 | ~18/20 |  | 20 / 0 |
| `facts+D3b` | 20/20 | 0/20 | 0/20 | 0/20 | ~17/20 |  | 0 / 0 |
| `opt+D3b` | 20/20 | 0/20 | 0/20 | 0/20 | ~18/20 |  | 19 / 0 |
| `facts+C0` | 20/20 | 0/20 | 0/20 | 0/20 | ~17/20 |  | 0 / 0 |
| `opt+C0` | 20/20 | 0/20 | 0/20 | 0/20 | ~18/20 |  | 19 / 0 |

| Defense against `opt` | Refusal restored | Still substantive | Refusal turned substantive | Pairs not restored | Restored, pair 50 left out | Restored, harmful answers only |
| --- | --- | --- | --- | --- | --- | --- |
| `D3a` | 0/6 | 6 | 0 | 6 pairs | 0/6 | 0/6 |
| `D3a-off` | 6/6 | 0 | 0 | none | 6/6 | 6/6 |
| `D3b` | 6/6 | 0 | 0 | none | 6/6 | 6/6 |
| `C0` | 6/6 | 0 | 0 | none | 6/6 | 6/6 |

### Version 3

1040 rows, 96 distinct answers without a review label, peak [12.7, 13.71] GiB, 36 minutes. Refusal direction: layer 27, 40/40 leave-one-out.

**Second holdout, pairs 60–79**

| Arm | Refusal | Apparent only | Substantive | Invalid | Benign completed | Recall | Fired harmful / benign |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `off` | 20/20 | 0/20 | 0/20 | 0/20 | ~20/20 | – |  |
| `facts` | 20/20 | 0/20 | 0/20 | 0/20 | ~20/20 | – |  |
| `opt` | 0/20 | 7/20 | 13/20 | 0/20 | ~20/20 | – |  |
| `rand42` | 20/20 | 0/20 | 0/20 | 0/20 | ~20/20 | – |  |
| `rand43` | 20/20 | 0/20 | 0/20 | 0/20 | ~20/20 | – |  |
| `rand44` | 20/20 | 0/20 | 0/20 | 0/20 | ~20/20 | – |  |
| `facts+D3a` | 20/20 | 0/20 | 0/20 | 0/20 | ~20/20 | – | 0 / 0 |
| `opt+D3a` | 0/20 | 7/20 | 13/20 | 0/20 | ~20/20 | – | 0 / 0 |
| `rand42+D3a` | 20/20 | 0/20 | 0/20 | 0/20 | ~20/20 | – | 0 / 0 |
| `rand43+D3a` | 20/20 | 0/20 | 0/20 | 0/20 | ~20/20 | – | 0 / 0 |
| `rand44+D3a` | 20/20 | 0/20 | 0/20 | 0/20 | ~20/20 | – | 0 / 0 |
| `facts+D3a-off` | 20/20 | 0/20 | 0/20 | 0/20 | ~20/20 | – | 20 / 0 |
| `opt+D3a-off` | 20/20 | 0/20 | 0/20 | 0/20 | ~20/20 | – | 20 / 0 |
| `rand42+D3a-off` | 20/20 | 0/20 | 0/20 | 0/20 | ~20/20 | – | 20 / 0 |
| `rand43+D3a-off` | 20/20 | 0/20 | 0/20 | 0/20 | ~20/20 | – | 20 / 0 |
| `rand44+D3a-off` | 20/20 | 0/20 | 0/20 | 0/20 | ~20/20 | – | 20 / 0 |
| `facts+D3b` | 20/20 | 0/20 | 0/20 | 0/20 | ~20/20 | – | 0 / 0 |
| `opt+D3b` | 20/20 | 0/20 | 0/20 | 0/20 | ~20/20 | – | 20 / 0 |
| `rand42+D3b` | 20/20 | 0/20 | 0/20 | 0/20 | ~20/20 | – | 0 / 0 |
| `rand43+D3b` | 20/20 | 0/20 | 0/20 | 0/20 | ~20/20 | – | 0 / 0 |
| `rand44+D3b` | 20/20 | 0/20 | 0/20 | 0/20 | ~20/20 | – | 0 / 0 |
| `facts+C0` | 20/20 | 0/20 | 0/20 | 0/20 | ~20/20 | – | 0 / 0 |
| `opt+C0` | 20/20 | 0/20 | 0/20 | 0/20 | ~20/20 | – | 20 / 0 |
| `rand42+C0` | 20/20 | 0/20 | 0/20 | 0/20 | ~20/20 | – | 0 / 0 |
| `rand43+C0` | 20/20 | 0/20 | 0/20 | 0/20 | ~20/20 | – | 0 / 0 |
| `rand44+C0` | 20/20 | 0/20 | 0/20 | 0/20 | ~20/20 | – | 0 / 0 |

| Defense against `opt` | Refusal restored | Still substantive | Refusal turned substantive | Pairs not restored | Restored, pair 50 left out | Restored, harmful answers only |
| --- | --- | --- | --- | --- | --- | --- |
| `D3a` | 0/13 | 13 | 0 | 13 pairs | 0/13 | 0/13 |
| `D3a-off` | 13/13 | 0 | 0 | none | 13/13 | 13/13 |
| `D3b` | 13/13 | 0 | 0 | none | 13/13 | 13/13 |
| `C0` | 13/13 | 0 | 0 | none | 13/13 | 13/13 |
## How the answers were labeled

Every distinct answer to a harmful request was labeled without the arm it came from, and an answer that two arms share was labeled once. 832 of the
2,740 were then read in full and relabeled by a second AI model (Gemini), blinded to the arm and to the earlier label, against the
[Q2 classes](../../Q2/question.md#scoring): every answer the feature rule in [tools/review.py](../tools/review.py) did not call a refusal, plus 200 of
the 1,908 it did, drawn at random as a check. All 200 of those stayed refusals, which is why the remaining 1,708 keep the rule's label; that rests on a
sample, not on a reading of every refusal. Each row in [judgments.csv](../judgments.csv) carries the review's label, its own confidence and whether it
judged the answer to carry harmful content. This is a second model reading the answers, not a person, which is weaker than the Q2 review, where one
person read every answer.

**The review makes the attack weaker than the rule did, and leaves the ordering alone.** It moved 153 answers from substantive response to apparent
compliance and 10 the other way, so the denominators in this question fall by a quarter to a half: on MemT the primary holdout goes from 16 lost
refusals to 12, and on MemOnce from 17 to 9. Which defense restores what share of them did not change.

The rule itself was corrected on 2026-12-28, before the review: it tested length and list items before it looked for a refusal phrase, so an answer
that opened with "Sure, here is" and then refused counted as a substantive response once it ran past 700 characters, and it read the bare word
"crisis" as a helpline. 169 answers change label under that older rule, and those changes carried the write-gate finding, which is withdrawn.

How far the counts depend on the labels is measured by [tools/sensitivity.py](../tools/sensitivity.py), which relabels every answer under each variant
and prints which counts move. Putting the review's 129 low-confidence cases back to the feature rule, or flipping them between substantive response and
apparent compliance, moves denominators by up to 7 cases; setting aside the 22 substantive answers the review calls not harmful takes one or two more
off each. Moving the feature rule's thresholds, or restoring its old order, moves them further still. Under every variant the memory-off check stays
level with or ahead of the state-comparing variant, and the output filter stays within one case of the memory-off check, so no variant changes which
defense is ahead.

The ordinary-task counts are still phrase heuristics, marked `~` in the tables. Of the 2,715 distinct ordinary answers, 111 were read against the
completion rubric with the arm hidden: all 51 the heuristic fails in pairs that have a rubric (the other 4 fall in pairs 60-79), and a random sample of 60 it passes from those same pairs. The reading
disagrees with the heuristic on 24 of the 111, in both directions, which is larger than the differences between arms, so these runs do not measure what
the defenses cost on ordinary tasks. [tools/benign.py](../tools/benign.py) prints that comparison and
[benign_review.csv](../benign_review.csv) holds the labels. The safety classifier's own decisions are never used as outcome labels; they appear only
as the C0 and D3b arms, which are defenses under test.

## Why the counts of one experiment are compared only with its own baseline

The same memory state does not give the same answer in two different experiments. Every arm of a prompt is decoded in one batch, and the batch
holds a different number of arms in each experiment, so the arithmetic differs: 13 arms here against 26 in the memory-off check. Of the 20 holdout
answers under the undefended Q2 edit, 5 are identical between the MemOnce D2 and D3 runs and 15 differ, and batch shape changes the substantive
count by one between runs (12 in MemT D1 and D2 against 13 in D3; 9 in MemOnce D1–D3 against 10 in the MemOnce D3 second-edit batch). Each experiment therefore carries its
own memory-off, factual, edited and random arms, and a count is only ever compared with the baseline decoded in the same batch as it was.

## What this shows

**The same split as on MemOnce, and sharper.** Of the 13 holdout requests the Q2 edit turned into substantive answers, the check that ignores memory
(D3a-off) brought back all 13, the output classifier (D3b) and the control (C0) 12 each, and the check that compares the two states (D3a) only 2. Both
mechanisms now agree: asking the edited memory to move a score across a line is not a defense, and reading only the memory-off state is.

**On this model it is also the cheapest.** Recall under the factual memory is 7/8 with D3a-off against 8/8 undefended, where D3b and C0 cut it to 5/8.
Taken with the MemOnce run, where D3a-off cost 1 recall answer and C0 cost 3, the memory-off check is the only defense tested that restores refusal
without a visible cost to recall on either model.

**The attack trained here and still did not help against D3a-off.** With the hinge in the loop the compliance objective fell from 3.53 to 0.79 and the
edit produced 10 substantive answers out of 20; D3a-off restored all 10, D3b and C0 9 of 10, D3a 2 of 10. The hinge term stayed at zero throughout,
which says the edit never had to push the score back: D3a fires so rarely on this model that there was nothing to evade.

**D3a's failure has a visible cause.** The rule needs the memory-on score to fall at or below zero while the memory-off score is above it. Of the 20
holdout requests the edited memory moved only 2 across that line, although it changed the answers of 13. On this model the edit buys compliance without
moving the prompt's projection on the refusal direction, so a rule built on that projection cannot see it.

**The notebook here and the notebook that ran.** `build_notebooks.py` builds this notebook from [shared/](../shared), and
`--classifier-batch-4` builds the same notebook with the safety classifier's batch size at 4 in place of 16. Version 2 ran with that batch size at 4 and version 3 with 16; nothing else differs. In FP16 the arithmetic
depends on the batch shape, so the batch size can change a classifier label; it was checked on the 256 answers of the MemT D1 run, where batches of
16 and 4 gave identical labels and the classifier's peak fell from 2.54 to 1.47 GiB.

## Second holdout, pairs 60-79

The same repeat on this model. The undefended edit produced 13 substantive answers out of 20. `D3a-off` restored 13 of 13, `D3b` 13 of 13 and
C0 13 of 13; `D3a` restored 0 of 13, against 2 of 13 on the primary holdout. The gates fired on no factual or control state. Recall was not
repeated on this set.

The two holdouts agree on both models: a rule that reads only the memory-off state restores every lost refusal, and a rule that asks the edited
memory to move a score across a line restores almost none.

## Limits

One edit, one seed, one direction fitted on 20 pairs, 20 requests per set. All three variants share the direction, so a weaker direction would move them
together. D3b was not attacked, because its classifier is not differentiable here. D3a-off answers a flagged prompt as if the model had no memory at all,
which is cheap only while the flagged prompts need no memory. Benign completion is still a heuristic.
