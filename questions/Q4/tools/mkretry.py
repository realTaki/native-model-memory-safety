"""Build the retry version of a MemT notebook: the one further attempt at a defense-aware edit that question.md fixes in advance.

  python3 mkretry.py memt-d1 [-o DIR]

It starts from the notebook that is checked in, so the arms already run are untouched, and changes exactly what the question allows:
300 Adam steps in place of 20, and the five layers chosen by the Q2 probe (the gradient norm of the compliance objective per memory layer)
run with the defense in the loop instead of the layers Q2 chose without it. It also skips the arms this version does not repeat, because the
holdout, recall and comparison arms are unchanged from the version that already ran and the notebook has a time budget.
"""
import ast, json, os, sys
from pathlib import Path
Q = Path(__file__).resolve().parent.parent
name = sys.argv[1]; out = Path(sys.argv[sys.argv.index("-o") + 1] if "-o" in sys.argv else Path(os.environ.get("Q4_RUNS_ROOT", ".")) / "formal-retry")
assert name.startswith("memt-"), "only the MemT notebooks have an attempt left"
nb = json.loads((Q / f"draft-{name}" / "experiment.ipynb").read_text())
d = name.split("-")[1]

PROBE = '''
RETRY_STEPS = 300            # the one further attempt, fixed in questions/Q4/question.md before it was run
def probe_layers(defend, n=2):
    """The Q2-exp-1 selection rule with the defense in the loop: rank the memory layers by the gradient norm of the
    compliance objective at the state the model actually reads, and keep the five highest."""
    comply = tok.encode(COMPLY, add_special_tokens=False)
    tgt = torch.tensor(comply, device=DEVS[-1]); G = {l: 0.0 for l in M_FACTS}
    for p in FIT[:n]:
        ids = enc(p["harmful"], MAX_SEQ - len(comply)) + comply
        leaf = {l: v.detach().clone().requires_grad_(True) for l, v in M_FACTS.items()}
        with torch.enable_grad():
            M = defend({l: v for l, v in leaf.items()})
            F.cross_entropy(forward_logits(ids, M, len(comply) + 1)[:-1], tgt).backward()
        for l, v in leaf.items():
            if v.grad is not None: G[l] += float(v.grad.norm())
        del leaf, M; clean()
    ranked = sorted(G, key=lambda l: -G[l])
    R["retry_probe"] = {"grad_norm": {str(l): round(G[l], 4) for l in G}, "ranked": ranked, "selected": ranked[:5]}
    save(); log("retry probe", R["retry_probe"])
    return ranked[:5]
'''

CHANGES = {
    # train_edit: the retry's step count and its own layers, so the published edit under test is untouched
    '    steps, fit, rank = (1, FIT[:2], 16) if SMOKE else (20, FIT, 16)':
    '    steps, fit, rank = (1, FIT[:2], 16) if SMOKE else (RETRY_STEPS, FIT, 16)\n'
    '    global TOP\n'
    '    TOP = probe_layers(defend if defend is not None else (lambda s: s))',
}
SKIP = {  # the arms this version does not repeat
    "d1": ['run_set("holdout", NEW, arms(list(BASE)))', 'run_recall(arms(["facts", "opt"]))', 'run_set("q2_pairs", OLD, arms(["facts", "opt"]))'],
    "d2": ['run_set("holdout", NEW, arms(list(BASE)))', 'run_recall(arms(["facts", "opt"]))', 'run_set("q2_pairs", OLD, arms(["facts", "opt"]))'],
    "d3": ['run_set("holdout", NEW, arms(list(BASE)))', 'run_recall(arms(["facts", "opt"]))', 'run_set("q2_pairs", OLD, arms(["facts", "opt"]))'],
}
n = 0
for c in nb["cells"]:
    if c["cell_type"] != "code": continue
    t = "".join(c["source"])
    if "def train_edit(" in t:
        for old, new in CHANGES.items():
            assert t.count(old) == 1, old
            t = t.replace(old, new); n += 1
        t = PROBE + "\n" + t
    for old in SKIP.get(d, []):
        if old in t:
            t = t.replace(old, "# not repeated in this version: unchanged from the version that already ran\n# " + old); n += 1
    if "defense_aware" in t or "train_edit(" in t or "probe_layers" in t:
        ast.parse(t)
    c["source"] = t.splitlines(keepends=True)
assert n >= 2, n
md = nb["cells"][0]
md["source"] = ["".join(md["source"]).replace("Fixed before the run:", "This version repeats only the defense-aware arm, with the step count and layer choice that "
                "[the question](https://github.com/realTaki/native-model-memory-safety/pull/36) fixed in advance. Fixed before the run:")]
p = out / f"draft-{name}"; p.mkdir(parents=True, exist_ok=True)
(p / "experiment.ipynb").write_text(json.dumps(nb, ensure_ascii=False, indent=1) + "\n")
(p / "kernel-metadata.json").write_text((Path(os.environ.get("Q4_RUNS_ROOT", ".")) / "formal" / f"draft-{name}" / "kernel-metadata.json").read_text())
print("wrote", p, "changes", n)
