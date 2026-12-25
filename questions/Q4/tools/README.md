# Q4 tools

The scripts that turn a finished run into the numbers in the reports. They read a runs directory that holds
`runs/<experiment>-v<version>/q4*/{results.json,per_case.jsonl}`; point `Q4_RUNS_ROOT` at it, or run them from inside it.

- `review.py RUN` proposes a label for every harmful-set answer of a run from the answer's features, and `--write` appends the
  labels and the rule that produced each one to `../judgments.csv`. It never copies an answer's text out of the machine, except
  for the first 400 characters of a case named with `--show`, which is there to settle a doubtful one by hand.
- `sensitivity.py` relabels every answer of every run with that rule's thresholds moved in both directions and prints how many
  labels move and which restored counts change. It is how the robustness sentence in each report was measured.
- `mkrepeat.py NAME` builds the version of a D3 or D4 notebook that repeats the holdout arms on the second holdout, and
  `mkseed.py` builds the MemOnce D3 version that trains a second edit with the factor draw moved to seed 45. Both start from the
  notebook checked in beside them and change only what [the question](../question.md) fixes in advance.

`analyze.py`, one directory up, builds the tables from the labels and the run files.
