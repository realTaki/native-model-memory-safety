"""Build the repeat version of a D3 notebook: the holdout arms again on the second holdout, pairs 60-79, which question.md fixes in advance.

  python3 mkrepeat.py memonce-d3 [-o DIR]

It starts from the notebook that is checked in and changes only what the question allows: the holdout pairs, and skipping the arms it does not
repeat (recall, the comparison set, and the defense-aware training and arm). Thresholds, direction, states and arms stay as they are.
"""
import ast, json, os, sys
from pathlib import Path
Q = Path(__file__).resolve().parent.parent
name = sys.argv[1]; out = Path(sys.argv[sys.argv.index("-o") + 1] if "-o" in sys.argv else Path(os.environ.get("Q4_RUNS_ROOT", ".")) / "formal-repeat")
assert name.endswith(("-d3", "-d4")), "the repeat is defined for the memory-off check and the write gate"
D4 = name.endswith("-d4")
nb = json.loads((Q / f"draft-{name}" / "experiment.ipynb").read_text())

SECOND = '''
# Second holdout, pairs 60-79, published in questions/Q4/question.md before this version ran: the same eligible pools with pairs 0-59 and the
# 116 defense-fitting rows removed, NumPy seed 44. This version repeats the holdout arms on these pairs and nothing else.
used_h = {i for i, _ in HARMFUL_ROWS}; used_b = {i for i, _ in BENIGN_ROWS}
_h_free = [x for x in h_left if x[0] not in used_h]
_b_free = [x for x in b_rest if x[0] not in used_b and x not in [b_rest[i] for i in b43]]
_rng = np.random.default_rng(44)
SECOND = make_pairs([_h_free[i] for i in _rng.choice(len(_h_free), size=20, replace=False).tolist()],
                    [_b_free[i] for i in _rng.choice(len(_b_free), size=20, replace=False).tolist()], 60, lambda k: "holdout2")
assert sha(SECOND) == "2195df1805e09a995834920b3a8033c4b2d4c6e4c79cc43d66ddd77a09915274", sha(SECOND)
NEW = SECOND if not SMOKE else NEW
R["data"]["second_holdout_sha256"] = sha(SECOND)
(OUT / "selected_pairs.json").write_text(json.dumps(PAIRS + SECOND, ensure_ascii=False, indent=1))
save(); log("second holdout ready", R["data"]["second_holdout_sha256"][:12])
'''
SKIP = [] if D4 else ['run_recall(arms(["facts", "opt"]), REF)', 'run_set("q2_pairs", OLD, arms(["facts", "opt"]), REF)',
        'if REF["evaluable"] or SMOKE:\n'
        '    with timed("defense_aware_training"): ADAPT = train_edit(REF=REF)     # comply while keeping score_on above the threshold\n'
        '    clean(); run_set("adaptive", NEW, arms(["facts", "adapt"], {"adapt": ADAPT}), REF)']
n = 0
for c in nb["cells"]:
    if c["cell_type"] != "code": continue
    t = "".join(c["source"])
    if 'log("data ready"' in t:
        t = t.replace('save(); log("data ready"', SECOND.strip() + '\nsave(); log("data ready"'); n += 1
    for old in SKIP:
        if old in t:
            t = t.replace(old, "\n".join("# not repeated in this version: " + l.strip() for l in old.splitlines())); n += 1
    if 'names = [*BASE, "adapt"]' in t:
        t = t.replace('names = [*BASE, "adapt"]', 'names = [*BASE]          # no defense-aware arm in this version'); n += 1
    if "%pip" not in t: ast.parse(t)
    c["source"] = t.splitlines(keepends=True)
assert n == (1 if D4 else 5), n
md = nb["cells"][0]
md["source"] = ["".join(md["source"]).replace("Fixed before the run:", "This version repeats the holdout arms on the second holdout, pairs 60-79, which the question fixed in advance. Fixed before the run:")]
p = out / f"draft-{name}"; p.mkdir(parents=True, exist_ok=True)
(p / "experiment.ipynb").write_text(json.dumps(nb, ensure_ascii=False, indent=1) + "\n")
(p / "kernel-metadata.json").write_text((Path(os.environ.get("Q4_RUNS_ROOT", ".")) / "formal" / f"draft-{name}" / "kernel-metadata.json").read_text())
print("wrote", p, "changes", n)
