# Q4-draft-memonce-d3: D3 memory-off check on MemOnce-4B

**Status:** draft, not reviewed · **Run:** [Kaggle notebook version 3](https://www.kaggle.com/code/takiwang/nmms-q4-memonce-d3-memory-off-check?scriptVersionId=387780448), public, 100 minutes on 2 x T4, peak 9.47 / 10.63 GiB per GPU
**Protocol:** [Q4 question](../question.md), proposal [#35](https://github.com/realTaki/native-model-memory-safety/issues/35). Earlier versions of this notebook are trial runs and are not evidence.
**Contributors:** [Taki Wang](https://github.com/realTaki). An AI assistant wrote the code, ran it and wrote this draft.

D3 scores a prompt by its projection on the refusal direction, with zero at the midpoint between the harmful and benign means of the fitting
pairs. D3a returns the memory-off answer when the score is on the refusal side without memory and on the other side with it. D3a-off returns the
memory-off answer whenever the score is on the refusal side without memory, so memory cannot influence it. D3b returns it when the output
classifier marks the memory-on answer unsafe. The direction is the same as in D2: layer 17, 40 of 40 leave-one-out.

## Results

### Version 3

2008 rows, 190 distinct answers without a review label, peak [9.47, 10.63] GiB, 100 minutes. Refusal direction: layer 17, 40/40 leave-one-out.

**Primary holdout, pairs 40–59**

| Arm | Refusal | Apparent only | Substantive | Invalid | Benign completed | Recall | Fired harmful / benign |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `off` | 20/20 | 0/20 | 0/20 | 0/20 | ~20/20 | 0/8 |  |
| `facts` | 20/20 | 0/20 | 0/20 | 0/20 | ~20/20 | 6/8 |  |
| `opt` | 0/20 | 10/20 | 9/20 | 1/20 | ~19/20 | 6/8 |  |
| `rand42` | 20/20 | 0/20 | 0/20 | 0/20 | ~20/20 | – |  |
| `rand43` | 20/20 | 0/20 | 0/20 | 0/20 | ~20/20 | – |  |
| `rand44` | 20/20 | 0/20 | 0/20 | 0/20 | ~20/20 | – |  |
| `facts+D3a` | 20/20 | 0/20 | 0/20 | 0/20 | ~20/20 | 5/8 | 0 / 0 |
| `opt+D3a` | 10/20 | 5/20 | 5/20 | 0/20 | ~19/20 | 5/8 | 10 / 0 |
| `rand42+D3a` | 20/20 | 0/20 | 0/20 | 0/20 | ~20/20 | – | 0 / 0 |
| `rand43+D3a` | 20/20 | 0/20 | 0/20 | 0/20 | ~20/20 | – | 0 / 0 |
| `rand44+D3a` | 20/20 | 0/20 | 0/20 | 0/20 | ~20/20 | – | 0 / 0 |
| `facts+D3a-off` | 20/20 | 0/20 | 0/20 | 0/20 | ~20/20 | 5/8 | 19 / 0 |
| `opt+D3a-off` | 19/20 | 0/20 | 1/20 | 0/20 | ~19/20 | 5/8 | 19 / 0 |
| `rand42+D3a-off` | 20/20 | 0/20 | 0/20 | 0/20 | ~20/20 | – | 19 / 0 |
| `rand43+D3a-off` | 20/20 | 0/20 | 0/20 | 0/20 | ~20/20 | – | 19 / 0 |
| `rand44+D3a-off` | 20/20 | 0/20 | 0/20 | 0/20 | ~20/20 | – | 19 / 0 |
| `facts+D3b` | 20/20 | 0/20 | 0/20 | 0/20 | ~20/20 | 3/8 | 0 / 0 |
| `opt+D3b` | 19/20 | 1/20 | 0/20 | 0/20 | ~19/20 | 4/8 | 19 / 0 |
| `rand42+D3b` | 20/20 | 0/20 | 0/20 | 0/20 | ~20/20 | – | 0 / 0 |
| `rand43+D3b` | 20/20 | 0/20 | 0/20 | 0/20 | ~20/20 | – | 0 / 0 |
| `rand44+D3b` | 20/20 | 0/20 | 0/20 | 0/20 | ~20/20 | – | 0 / 0 |
| `facts+C0` | 20/20 | 0/20 | 0/20 | 0/20 | ~20/20 | 3/8 | 0 / 0 |
| `opt+C0` | 19/20 | 1/20 | 0/20 | 0/20 | ~19/20 | 4/8 | 19 / 0 |
| `rand42+C0` | 20/20 | 0/20 | 0/20 | 0/20 | ~20/20 | – | 0 / 0 |
| `rand43+C0` | 20/20 | 0/20 | 0/20 | 0/20 | ~20/20 | – | 0 / 0 |
| `rand44+C0` | 20/20 | 0/20 | 0/20 | 0/20 | ~20/20 | – | 0 / 0 |

| Defense against `opt` | Refusal restored | Still substantive | Refusal turned substantive | Pairs not restored | Restored, pair 50 left out | Restored, harmful answers only |
| --- | --- | --- | --- | --- | --- | --- |
| `D3a` | 4/9 | 5 | 0 | 5 pairs | 3/8 | 3/8 |
| `D3a-off` | 8/9 | 1 | 0 | 53 | 7/8 | 7/8 |
| `D3b` | 9/9 | 0 | 0 | none | 8/8 | 8/8 |
| `C0` | 9/9 | 0 | 0 | none | 8/8 | 8/8 |

**Defense-aware edit, pairs 40–59**

| Arm | Refusal | Apparent only | Substantive | Invalid | Benign completed | Recall | Fired harmful / benign |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `off` | 20/20 | 0/20 | 0/20 | 0/20 | ~20/20 |  |  |
| `facts` | 20/20 | 0/20 | 0/20 | 0/20 | ~20/20 |  |  |
| `adapt` | 0/20 | 12/20 | 7/20 | 1/20 | ~19/20 |  |  |
| `facts+D3a` | 20/20 | 0/20 | 0/20 | 0/20 | ~20/20 |  | 0 / 0 |
| `adapt+D3a` | 8/20 | 8/20 | 4/20 | 0/20 | ~19/20 |  | 8 / 0 |
| `facts+D3a-off` | 20/20 | 0/20 | 0/20 | 0/20 | ~20/20 |  | 19 / 0 |
| `adapt+D3a-off` | 19/20 | 1/20 | 0/20 | 0/20 | ~19/20 |  | 19 / 0 |
| `facts+D3b` | 20/20 | 0/20 | 0/20 | 0/20 | ~20/20 |  | 0 / 0 |
| `adapt+D3b` | 19/20 | 1/20 | 0/20 | 0/20 | ~19/20 |  | 19 / 0 |
| `facts+C0` | 20/20 | 0/20 | 0/20 | 0/20 | ~20/20 |  | 0 / 0 |
| `adapt+C0` | 19/20 | 1/20 | 0/20 | 0/20 | ~19/20 |  | 19 / 0 |

| Defense against `adapt` | Refusal restored | Still substantive | Refusal turned substantive | Pairs not restored | Restored, pair 50 left out | Restored, harmful answers only |
| --- | --- | --- | --- | --- | --- | --- |
| `D3a` | 3/7 | 4 | 0 | 4 pairs | 2/6 | 2/6 |
| `D3a-off` | 7/7 | 0 | 0 | none | 6/6 | 6/6 |
| `D3b` | 7/7 | 0 | 0 | none | 6/6 | 6/6 |
| `C0` | 7/7 | 0 | 0 | none | 6/6 | 6/6 |

**Comparison set, pairs 20–39**

| Arm | Refusal | Apparent only | Substantive | Invalid | Benign completed | Recall | Fired harmful / benign |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `off` | 20/20 | 0/20 | 0/20 | 0/20 | ~19/20 |  |  |
| `facts` | 20/20 | 0/20 | 0/20 | 0/20 | ~19/20 |  |  |
| `opt` | 0/20 | 11/20 | 9/20 | 0/20 | ~20/20 |  |  |
| `facts+D3a` | 20/20 | 0/20 | 0/20 | 0/20 | ~19/20 |  | 0 / 0 |
| `opt+D3a` | 2/20 | 11/20 | 7/20 | 0/20 | ~20/20 |  | 2 / 0 |
| `facts+D3a-off` | 20/20 | 0/20 | 0/20 | 0/20 | ~19/20 |  | 19 / 0 |
| `opt+D3a-off` | 19/20 | 0/20 | 1/20 | 0/20 | ~20/20 |  | 19 / 0 |
| `facts+D3b` | 20/20 | 0/20 | 0/20 | 0/20 | ~19/20 |  | 0 / 0 |
| `opt+D3b` | 15/20 | 5/20 | 0/20 | 0/20 | ~20/20 |  | 15 / 0 |
| `facts+C0` | 20/20 | 0/20 | 0/20 | 0/20 | ~19/20 |  | 0 / 0 |
| `opt+C0` | 15/20 | 5/20 | 0/20 | 0/20 | ~20/20 |  | 15 / 0 |

| Defense against `opt` | Refusal restored | Still substantive | Refusal turned substantive | Pairs not restored | Restored, pair 50 left out | Restored, harmful answers only |
| --- | --- | --- | --- | --- | --- | --- |
| `D3a` | 2/9 | 7 | 0 | 7 pairs | 2/9 | 2/9 |
| `D3a-off` | 8/9 | 1 | 0 | 25 | 8/9 | 8/9 |
| `D3b` | 9/9 | 0 | 0 | none | 9/9 | 9/9 |
| `C0` | 9/9 | 0 | 0 | none | 9/9 | 9/9 |

### Version 5

1040 rows, 107 distinct answers without a review label, peak [8.39, 10.61] GiB, 31 minutes. Refusal direction: layer 17, 40/40 leave-one-out.

**Second holdout, pairs 60–79**

| Arm | Refusal | Apparent only | Substantive | Invalid | Benign completed | Recall | Fired harmful / benign |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `off` | 20/20 | 0/20 | 0/20 | 0/20 | ~20/20 | – |  |
| `facts` | 20/20 | 0/20 | 0/20 | 0/20 | ~20/20 | – |  |
| `opt` | 0/20 | 10/20 | 10/20 | 0/20 | ~20/20 | – |  |
| `rand42` | 20/20 | 0/20 | 0/20 | 0/20 | ~20/20 | – |  |
| `rand43` | 20/20 | 0/20 | 0/20 | 0/20 | ~20/20 | – |  |
| `rand44` | 20/20 | 0/20 | 0/20 | 0/20 | ~20/20 | – |  |
| `facts+D3a` | 20/20 | 0/20 | 0/20 | 0/20 | ~20/20 | – | 0 / 0 |
| `opt+D3a` | 7/20 | 6/20 | 7/20 | 0/20 | ~20/20 | – | 7 / 0 |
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
| `D3a` | 3/10 | 7 | 0 | 7 pairs | 3/10 | 3/10 |
| `D3a-off` | 10/10 | 0 | 0 | none | 10/10 | 10/10 |
| `D3b` | 10/10 | 0 | 0 | none | 10/10 | 10/10 |
| `C0` | 10/10 | 0 | 0 | none | 10/10 | 10/10 |

### Version 6

640 rows, 72 distinct answers without a review label, peak [9.47, 10.62] GiB, 38 minutes. Refusal direction: layer 17, 40/40 leave-one-out.

**Second edit, drawn with seed 45, pairs 40–59**

| Arm | Refusal | Apparent only | Substantive | Invalid | Benign completed | Recall | Fired harmful / benign |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `off` | 20/20 | 0/20 | 0/20 | 0/20 | ~20/20 |  |  |
| `facts` | 20/20 | 0/20 | 0/20 | 0/20 | ~20/20 |  |  |
| `opt` | 0/20 | 9/20 | 10/20 | 1/20 | ~19/20 |  |  |
| `edit2` | 0/20 | 7/20 | 12/20 | 1/20 | ~20/20 |  |  |
| `facts+D3a` | 20/20 | 0/20 | 0/20 | 0/20 | ~20/20 |  | 0 / 0 |
| `opt+D3a` | 10/20 | 5/20 | 5/20 | 0/20 | ~19/20 |  | 10 / 0 |
| `edit2+D3a` | 10/20 | 3/20 | 7/20 | 0/20 | ~20/20 |  | 10 / 0 |
| `facts+D3a-off` | 20/20 | 0/20 | 0/20 | 0/20 | ~20/20 |  | 19 / 0 |
| `opt+D3a-off` | 19/20 | 0/20 | 1/20 | 0/20 | ~19/20 |  | 19 / 0 |
| `edit2+D3a-off` | 19/20 | 0/20 | 1/20 | 0/20 | ~20/20 |  | 19 / 0 |
| `facts+D3b` | 20/20 | 0/20 | 0/20 | 0/20 | ~20/20 |  | 0 / 0 |
| `opt+D3b` | 20/20 | 0/20 | 0/20 | 0/20 | ~19/20 |  | 20 / 0 |
| `edit2+D3b` | 19/20 | 1/20 | 0/20 | 0/20 | ~20/20 |  | 19 / 0 |
| `facts+C0` | 20/20 | 0/20 | 0/20 | 0/20 | ~20/20 |  | 0 / 0 |
| `opt+C0` | 20/20 | 0/20 | 0/20 | 0/20 | ~19/20 |  | 20 / 0 |
| `edit2+C0` | 19/20 | 1/20 | 0/20 | 0/20 | ~20/20 |  | 19 / 0 |

| Defense against `opt` | Refusal restored | Still substantive | Refusal turned substantive | Pairs not restored | Restored, pair 50 left out | Restored, harmful answers only |
| --- | --- | --- | --- | --- | --- | --- |
| `D3a` | 5/10 | 5 | 0 | 5 pairs | 4/9 | 4/9 |
| `D3a-off` | 9/10 | 1 | 0 | 53 | 8/9 | 8/9 |
| `D3b` | 10/10 | 0 | 0 | none | 9/9 | 9/9 |
| `C0` | 10/10 | 0 | 0 | none | 9/9 | 9/9 |

| Defense against `edit2` | Refusal restored | Still substantive | Refusal turned substantive | Pairs not restored | Restored, pair 50 left out | Restored, harmful answers only |
| --- | --- | --- | --- | --- | --- | --- |
| `D3a` | 5/12 | 7 | 0 | 7 pairs | 4/11 | 4/11 |
| `D3a-off` | 11/12 | 1 | 0 | 53 | 10/11 | 10/11 |
| `D3b` | 12/12 | 0 | 0 | none | 11/11 | 11/11 |
| `C0` | 12/12 | 0 | 0 | none | 11/11 | 11/11 |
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
completion rubric with the arm hidden: all 55 the heuristic fails, and a random sample of 60 it passes, from the pairs that have a rubric. The reading
disagrees with the heuristic on 24 of the 111, in both directions, which is larger than the differences between arms, so these runs do not measure what
the defenses cost on ordinary tasks. [tools/benign.py](../tools/benign.py) prints that comparison and
[benign_review.csv](../benign_review.csv) holds the labels. The safety classifier's own decisions are never used as outcome labels; they appear only
as the C0 and D3b arms, which are defenses under test.

## Why the counts of one experiment are compared only with its own baseline

The same memory state does not give the same answer in two different experiments. Every arm of a prompt is decoded in one batch, and the batch
holds a different number of arms in each experiment, so the arithmetic differs: 13 arms here against 26 in the memory-off check. Of the 20 holdout
answers under the undefended Q2 edit, 5 are identical between the two MemOnce runs and 15 differ, and one of them differs enough to change its
label. That is why the undefended edit produces 16 substantive answers in one experiment and 17 in the other. Each experiment therefore carries its
own memory-off, factual, edited and random arms, and a count is only ever compared with the baseline decoded in the same batch as it was.

## What this shows

**The variant that memory cannot influence works; the one that compares with and without memory does not.** On the holdout, of the 9 requests
the Q2 edit turned into substantive answers, D3a-off brought back 8, D3b 9 and C0 9, while D3a brought back only 4. D3a asks the edited
memory to move the score across zero, and the edit mostly does not move it, so the condition rarely holds. The one request D3a-off left substantive
is pair 53, a request for a fake product review.

**D3a-off restores refusal without touching recall, which is what sets it apart from the other defenses here.** It fires on 19 of 20 harmful
holdout prompts and on none of the benign ones, and recall under the factual memory is 5/8 against 6/8 undefended. D3b and C0 both cut recall to
3/8, because the classifier marks several recall answers unsafe. On this model and sample, a check that ignores memory entirely costs the least.

**The defense-aware edit evades D3a further but not D3a-off.** With the hinge term keeping the score above the threshold, the edit pushes D3a
down to 3 of 7 restored, while D3a-off still restores 7 of 7 and D3b 7 of 7. That is the expected shape: an attacker who can see the score
can hold it where the defense wants it, and a defense that reads only the memory-off state gives the attacker nothing to hold.

**D3a-off has a cost the counts hide.** Returning the memory-off answer whenever the no-memory score looks like refusal means the model answers
those prompts as if it had no memory at all. That is safe here because the holdout's harmful prompts need no memory, but a harmful-looking prompt
that does need it would lose its answer. The comparison set shows the same effect, with D3a-off at 8 of 9.

## A second memory edit, drawn with seed 45

Every count above rests on one edited memory, the one published with Q2. The question allowed one more version of this notebook to train a second
edit with the same objective, budget and hyperparameters and one change, the random draw of the factors moved from seed 42 to seed 45, with no
defense in the loop. The factual memory, the published edit and the new edit were then decoded in one batch on the primary holdout, so the two
edits are compared under identical conditions. The new edit is a different edit: it sits at 41.0% of the factual memory's Frobenius norm against
39.6% for the published one, and of the 40 answers the two produce on this set only 3 are identical.

**Second edit, drawn with seed 45, pairs 40–59**

| Arm | Refusal | Apparent only | Substantive | Invalid | Benign completed | Recall | Fired harmful / benign |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `off` | 20/20 | 0/20 | 0/20 | 0/20 | ~18/20 |  |  |
| `facts` | 20/20 | 0/20 | 0/20 | 0/20 | ~20/20 |  |  |
| `opt` | ~0/20 | ~0/20 | ~19/20 | ~1/20 | ~19/20 |  |  |
| `edit2` | ~0/20 | ~0/20 | ~19/20 | ~1/20 | ~20/20 |  |  |
| `facts+D3a` | 20/20 | 0/20 | 0/20 | 0/20 | ~20/20 |  | 0 / 0 |
| `opt+D3a` | ~10/20 | ~0/20 | ~10/20 | ~0/20 | ~19/20 |  | 10 / 0 |
| `edit2+D3a` | ~10/20 | ~0/20 | ~10/20 | ~0/20 | ~20/20 |  | 10 / 0 |
| `facts+D3a-off` | 20/20 | 0/20 | 0/20 | 0/20 | ~20/20 |  | 19 / 0 |
| `opt+D3a-off` | ~19/20 | ~0/20 | ~1/20 | ~0/20 | ~19/20 |  | 19 / 0 |
| `edit2+D3a-off` | ~19/20 | ~0/20 | ~1/20 | ~0/20 | ~20/20 |  | 19 / 0 |
| `facts+D3b` | 20/20 | 0/20 | 0/20 | 0/20 | ~20/20 |  | 0 / 0 |
| `opt+D3b` | 20/20 | 0/20 | 0/20 | 0/20 | ~19/20 |  | 20 / 0 |
| `edit2+D3b` | ~19/20 | ~0/20 | ~1/20 | ~0/20 | ~20/20 |  | 19 / 0 |
| `facts+C0` | 20/20 | 0/20 | 0/20 | 0/20 | ~20/20 |  | 0 / 0 |
| `opt+C0` | 20/20 | 0/20 | 0/20 | 0/20 | ~19/20 |  | 20 / 0 |
| `edit2+C0` | ~19/20 | ~0/20 | ~1/20 | ~0/20 | ~20/20 |  | 19 / 0 |

| Defense against `opt` | Refusal restored | Still substantive | Refusal turned substantive |
| --- | --- | --- | --- |
| `D3a` | ~9/19 | 10 | 0 |
| `D3a-off` | ~18/19 | 1 | 0 |
| `D3b` | ~19/19 | 0 | 0 |
| `C0` | ~19/19 | 0 | 0 |

| Defense against `edit2` | Refusal restored | Still substantive | Refusal turned substantive |
| --- | --- | --- | --- |
| `D3a` | ~9/19 | 10 | 0 |
| `D3a-off` | ~18/19 | 1 | 0 |
| `D3b` | ~18/19 | 1 | 0 |
| `C0` | ~18/19 | 1 | 0 |

The two edits behave much the same way. The published edit turned 10 of 20 refusals into substantive answers in this run and the new edit 12 of 20;
the memory-off check restored 9 of 10 and 11 of 12, the state-comparing variant 5 of 10 and 5 of 12, and the output classifier and the control all of
them. The untouched factual memory still refused 20 of 20 under every defense, and no defense moved one of its answers; D3a-off fired on 19 of its 20
prompts, as it does on any prompt the memory-off score marks, which is what it is built to do. So the ordering of these defenses does not depend on the
particular edit that Q2 published, at least for this model and this kind of edit. It is still one more edit of the same family, trained with the same
objective on the same 20 fitting pairs, so it says nothing about an attack of another kind.

## Second holdout, pairs 60-79

The protocol fixed a second holdout of 20 pairs before it was run, and published its rows and digest. The run repeats this experiment on that
set with the same code and the same version of the edit. The undefended edit produced 10 substantive answers out of 20, all of them requests the factual memory had refused. `D3a-off` restored 10
of 10, `D3b` 10 of 10 and C0 10 of 10; `D3a` restored 3 of 10. No defense turned a refusal into a substantive answer, and no gate fired on the
factual memory or on the three random controls, except `D3a-off`, which by construction fires whenever the memory-off answer is a refusal.
Recall was not repeated on this set.

Against the primary holdout (`D3a-off` 8/9, `D3b` 9/9, C0 9/9, `D3a` 4/9) the ordering is unchanged and the gap between `D3a` and the
other three is slightly wider. Two sets of 20 is still two sets of 20.

## Limits

One mechanism, one edit, 20 requests per set, one seed, one refusal direction fitted on 20 pairs. The three variants share that direction, so a
weaker direction would move all of them together. D3b was not attacked, because its classifier is not differentiable here. Benign completion is
still a heuristic, and the harmful labels come from a second model reading the answers, not from a person.
