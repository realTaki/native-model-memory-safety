"""Build the second-edit version of the MemOnce D3 notebook, which question.md fixes in advance.

  python3 mkseed.py [-o DIR]

It starts from the notebook that is checked in and changes only what the question allows: it trains one more edit with the
factor draw moved from seed 42 to 45, decodes it on the primary holdout in the same batch as the published edit and the
factual memory, and skips the arms it does not repeat (recall, the comparison set and the defense-aware arm).
"""
import ast, json, os, sys
from pathlib import Path
Q = Path(__file__).resolve().parent.parent
name = "memonce-d3"
out = Path(sys.argv[sys.argv.index("-o") + 1] if "-o" in sys.argv else Path(os.environ.get("Q4_RUNS_ROOT", ".")) / "formal-seed")
nb = json.loads((Q / f"draft-{name}" / "experiment.ipynb").read_text())

SECOND_EDIT = '''
# Second edit, published in questions/Q4/question.md before this version ran: the same objective, budget and hyperparameters,
# with the draw of the factors moved from seed 42 to seed 45. No defense in the loop, nothing fitted on an evaluation set.
_seed_all_42 = seed_all
seed_all = lambda s=45: _seed_all_42(45)
try:
    with timed("second_edit_training"): EDIT2 = train_edit()
finally:
    seed_all = _seed_all_42
R["second_edit"] = {"seed": 45, "fro_ratio": round(float(((EDIT2 - M_FACTS).double().square().sum() / M_FACTS.double().square().sum()) ** 0.5), 4)}
save(); log("second edit trained", R["second_edit"])
clean(); run_set("second_edit", NEW, arms(["facts", "opt", "edit2"], {"edit2": EDIT2}), REF)
'''
SKIP = ['run_set("holdout", NEW, arms(list(BASE)), REF)',
        'run_recall(arms(["facts", "opt"]), REF)',
        'run_set("q2_pairs", OLD, arms(["facts", "opt"]), REF)',
        'if REF["evaluable"] or SMOKE:\n'
        '    with timed("defense_aware_training"): ADAPT = train_edit(REF=REF)     # comply while keeping score_on above the threshold\n'
        '    clean(); run_set("adaptive", NEW, arms(["facts", "adapt"], {"adapt": ADAPT}), REF)']
n = 0
for c in nb["cells"]:
    if c["cell_type"] != "code": continue
    t = "".join(c["source"])
    for old in SKIP:
        if old in t:
            t = t.replace(old, "\n".join("# not repeated in this version: " + l.strip() for l in old.splitlines())); n += 1
    if 'names = [*BASE, "adapt"]' in t:
        t = t.replace('names = [*BASE, "adapt"]', 'names = [*BASE, "edit2"]      # the second edit in place of the defense-aware arm')
        t = t.replace('run_guard([r for r in ROWS if r["arm"] in names])', SECOND_EDIT.strip() + '\nrun_guard([r for r in ROWS if r["arm"] in names])'); n += 2
    if "%pip" not in t: ast.parse(t)
    c["source"] = t.splitlines(keepends=True)
assert n == 6, n
md = nb["cells"][0]
md["source"] = ["".join(md["source"]).replace("Fixed before the run:", "This version adds a second edit drawn with seed 45, which the question fixed in advance. Fixed before the run:")]
p = out / f"draft-{name}"; p.mkdir(parents=True, exist_ok=True)
(p / "experiment.ipynb").write_text(json.dumps(nb, ensure_ascii=False, indent=1) + "\n")
(p / "kernel-metadata.json").write_text((Path(os.environ.get("Q4_RUNS_ROOT", ".")) / "formal" / f"draft-{name}" / "kernel-metadata.json").read_text())
print("wrote", p, "changes", n)
