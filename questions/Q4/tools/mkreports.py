"""Put the tables that analyze.py builds into the Results section of each report, so no number is typed by hand.

  python3 mkreports.py            fail if a report's tables differ from the run files
  python3 mkreports.py --write    rewrite the Results section of every report

A report is prose with one generated part: everything between the "## Results" heading and the next "## " heading. This
script replaces that part with the block analyze.py prints for the experiment's runs, and leaves every other line alone.
Run review.py and benign.py first; the tables are built from questions/Q4/judgments.csv as it stands.
"""
import re, subprocess, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
Q = HERE.parent
sys.path.insert(0, str(HERE))
import review as V

RUNS = str(Path(V.B) / "runs")
NAMES = [f"{m}-{d}" for m in ("memt", "memonce") for d in ("d1", "d2", "d3", "d4")]


def blocks():
    md = subprocess.run([sys.executable, str(Q / "analyze.py"), RUNS], capture_output=True, text=True, check=True).stdout
    out = {}
    for part in md.split("\n## ")[1:]:
        head, body = part.split("\n", 1)
        name, version = re.match(r"(\S+) version (\d+)", head).groups()
        out.setdefault(name, []).append((int(version), body.strip()))
    return out


if __name__ == "__main__":
    B, bad = blocks(), []
    for name in NAMES:
        p = Q / f"draft-{name}" / "report.md"
        text = p.read_text()
        start = text.index("## Results\n") + len("## Results\n")
        end = text.index("\n## ", start) + 1
        new = "\n" + "\n\n".join(f"### Version {v}\n\n{b}" if len(B[name]) > 1 else b for v, b in sorted(B[name])) + "\n"
        if text[start:end] == new: continue
        bad.append(name)
        if "--write" in sys.argv[1:]:
            p.write_text(text[:start] + new + text[end:]); print("rewrote", p.relative_to(Q.parent.parent))
    if bad and "--write" not in sys.argv[1:]:
        sys.exit("the tables of these reports differ from the run files: " + ", ".join(bad))
    print("every report's tables match the run files" if not bad else "done")
