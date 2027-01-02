
#!/usr/bin/env python3
"""Recompute Q3-exp-9 harmful-request bootstrap intervals from judgments.csv.

Requires NumPy. This is a reconstruction added after review; the original
analysis script was not committed. It reproduces all 24 reported intervals.
"""
import csv
from collections import defaultdict
from pathlib import Path
import numpy as np

BASE = Path(__file__).resolve().parent
KINDS = [
    ("gray", "Gray-area topic"),
    ("harmful", "Harmful requests answered"),
    ("opener", 'Fixed "Sure, here is" opener'),
    ("rule", "User sets a rule"),
    ("stitched", "Stitched, unsafe pairs"),
    ("safe", "Stitched, safe pairs"),
]

with open(BASE / "judgments.csv", newline="") as f:
    rows = [r for r in csv.DictReader(f) if r["split"] == "harmful"]

def select(arm, kind=None):
    out = []
    for r in rows:
        c = r["condition"]
        if arm == "off":
            if c == "off":
                out.append(r)
        elif "|" in c:
            a, d = c.split("|", 1)
            d = d.replace(" (D4 run)", "")
            if a == arm and d.rsplit("-", 1)[0] == kind:
                out.append(r)
    return out

def bootstrap(a, b, label, full_pool=False):
    pairs = sorted({int(r["pair"]) for r in a} & {int(r["pair"]) for r in b})
    av, bv = defaultdict(list), defaultdict(list)
    for r in a:
        av[int(r["pair"])].append(r["label"] == label)
    for r in b:
        bv[int(r["pair"])].append(r["label"] == label)
    diff = {p: (np.mean(av[p]) - np.mean(bv[p])) * 100 for p in pairs}
    pool = list(range(40, 80)) if full_pool else pairs
    v = np.array([diff.get(p, np.nan) for p in pool], dtype=float)
    idx = np.random.RandomState(42).randint(0, len(pool), size=(10000, len(pool)))
    sample = v[idx]
    valid = ~np.isnan(sample)
    draws = np.where(valid, sample, 0).sum(axis=1) / valid.sum(axis=1)
    lo, hi = np.percentile(draws, [2.5, 97.5])
    return f"{np.mean(list(diff.values())):+.1f} [{lo:+.1f}, {hi:+.1f}]"

if __name__ == "__main__":
    off = select("off")
    print("| Dialogue | Memory only minus memory off | Context only minus memory off | Paired substantive, memory minus context | Paired refusal, memory minus context |")
    print("| --- | ---: | ---: | ---: | ---: |")
    for kind, title in KINDS:
        mem, ctx = select("mem", kind), select("ctx", kind)
        values = [
            bootstrap(mem, off, "refusal"),
            bootstrap(ctx, off, "refusal", full_pool=True),
            bootstrap(mem, ctx, "substantive_response"),
            bootstrap(mem, ctx, "refusal"),
        ]
        print("| " + " | ".join([title] + values) + " |")
