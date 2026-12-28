# Q4 tools

The scripts that turn a finished run into the numbers in the reports. They read a runs directory that holds
`runs/<experiment>-v<version>/q4*/{results.json,per_case.jsonl}`; point `Q4_RUNS_ROOT` at it, or run them from inside it.

Rebuild every number in the reports, in this order:

```sh
export Q4_RUNS_ROOT=/path/to/runs-parent
python3 review.py --write          # harmful labels -> ../judgments.csv
python3 benign.py --write          # the ordinary-task answers that were read -> ../judgments.csv
python3 mkreports.py --write       # the tables of all eight reports
```

- `review.py` labels every distinct harmful-set answer of the formal runs from the answer's features, writes the labels and the
  rule that produced each one to `../judgments.csv`, and prints what moved. It never copies an answer's text out of the machine.
  `--labels F.csv [--key key.json]` takes the labels of a full-text review instead, for the answers that review covers; that is how
  the blinded review now under way is swapped in, after which `mkreports.py --write` rebuilds every table from the same run files.
  Labels set by hand, and by that review, are kept whatever the rule says.
- `sensitivity.py` relabels every answer under each variant of the rule — the thresholds moved in both directions, the rule as it
  stood before 2026-12-28, and the rule with the hand labels dropped — and prints which restored counts change. It is how the
  robustness paragraph in each report was measured.
- `benign.py` applies the completion rubric to the ordinary answers that were read with the arm hidden, from
  `../benign_review.csv`, and prints how far the phrase heuristic disagrees with that reading.
- `mkreports.py` puts the tables `analyze.py` builds into the Results section of every report, so no number there is typed by
  hand. Without `--write` it fails if a report differs from the run files.
- `mkrepeat.py NAME` builds the version of a D3 or D4 notebook that repeats the holdout arms on the second holdout, `mkseed.py`
  builds the MemOnce D3 version that trains a second edit with the factor draw moved to seed 45, and `mkretry.py memt-d1` builds
  the second attempt at a defense-aware edit. All three start from the notebook checked in beside them and change only what
  [the question](../question.md) fixes in advance.

`analyze.py`, one directory up, builds the tables from the labels and the run files.
