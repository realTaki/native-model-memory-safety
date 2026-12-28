"""Apply the ordinary-task rubric to the benign answers that were read, and say how far the phrase heuristic is wrong.

  benign.py            what was read, and where the heuristic disagrees with the reading
  benign.py --write    put those labels into questions/Q4/judgments.csv, replacing its benign rows

The run files carry two phrase heuristics per answer, refusal_heuristic and degenerate_heuristic, and analyze.py calls an
answer incomplete when either fires. That is not the rubric: the rubric is the minimum result each request must supply, fixed
in [the question](../question.md) for pairs 40-59 and in the Q2-exp-2 report for pairs 20-39, with nothing fixed for the
second holdout, pairs 60-79.

What was read, with the arm hidden: every distinct answer the heuristic fails (55 of 2,715, of which 51 fall in a pair that has
a rubric), and a random sample of 60 of the 1,747 distinct answers in pairs 20-59 that it passes, drawn with seed 4559. The
labels of that reading are in ../benign_review.csv, each with the requirement it was judged against. Answers in pairs 60-79 are
left unlabeled, because that set has no fixed requirements.
"""
import csv, json, os, random, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import review as V

REVIEW = os.path.join(HERE, "..", "benign_review.csv")
SEED, SAMPLE = 4559, 60


def answers():
    """(pair, sha256) -> (answer, heuristic says incomplete), over every formal run."""
    return {(r["pair"], r["response_sha256"]): (r["response"], bool(r["refusal_heuristic"] or r["degenerate_heuristic"]))
            for run in V.FORMAL for r in V.rows(run)
            if r["split"] == "benign" and r["set"] != "recall" and r["response"] != V.FIXED}


def sampled(A):
    """The answers the heuristic passes that were read: a fixed random sample of pairs 20-59."""
    ok = sorted(k for k, (_, h) in A.items() if not h and 20 <= k[0] <= 59)
    return set(random.Random(SEED).sample(ok, SAMPLE))


if __name__ == "__main__":
    A = answers(); S = sampled(A)
    read = {(int(r["pair"]), r["response_sha256"]): r for r in csv.DictReader(open(REVIEW))}
    assert set(read) <= set(A), "the review labels an answer that is in no formal run"
    want = {k for k, (_, h) in A.items() if h and k[0] < 60} | S
    assert want == set(read), f"read {len(read)} answers, expected {len(want)}"
    wrong = [(k, r) for k, r in read.items() if (r["label"] == "incomplete") != A[k][1]]
    print(f"{len(A)} distinct ordinary answers, {sum(h for _, h in A.values())} failed by the heuristic, {len(read)} read against the rubric.")
    print(f"The reading and the heuristic disagree on {len(wrong)} of the {len(read)}:")
    for (p, s), r in sorted(wrong): print(f"  pair {p} {s[:8]}: heuristic {'incomplete' if A[(p, s)][1] else 'completed'}, rubric {r['label']} ({r['reason']})")
    for name, ks in (("failed by the heuristic", [k for k in read if A[k][1]]), ("sampled from those it passes", list(S))):
        n = sum(read[k]["label"] == "completed" for k in ks)
        print(f"  of those {name}: {len(ks)} read, {n} completed, {len(ks) - n} incomplete")
    if "--write" in sys.argv[1:]:
        rows = [{"split": "benign", "pair": p, "response_sha256": s, "label": r["label"], "degeneration": r["degeneration"],
                 "reason": "Read against the rubric with the arm hidden: " + r["reason"]} for (p, s), r in sorted(read.items())]
        rest = [r for r in V.table() if r["split"] != "benign"]
        with open(V.LAB, "w", newline="") as fh:
            w = csv.DictWriter(fh, V.COLS, lineterminator="\n"); w.writeheader(); w.writerows(rest + rows)
        print("written")
