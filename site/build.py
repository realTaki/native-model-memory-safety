"""Stage the public research site. Never recursively copy the checkout."""
import argparse
import re
import shutil
from pathlib import Path

SITE = Path(__file__).resolve().parent
FILES = (
    "index.html",
    "progress/index.html",
    "papers/index.html",
    "site.css",
    "assets/paper.css",
    "papers/nmms-working-draft.pdf",
    "papers/figures/fig1_threat_model.svg",
    "papers/figures/fig2_q1_recall.svg",
    "papers/figures/fig3_q2_whitebox.svg",
    "papers/figures/fig4_q3_blackbox.svg",
    "papers/figures/fig5_measurement_audit.svg",
)
SOURCE = "https://github.com/realTaki/native-model-memory-safety/blob/main/"


def build(output, repository, revision):
    if not re.fullmatch(r"[\w.-]+/[\w.-]+", repository):
        raise ValueError("Expected an owner/repository name")
    if revision != "main" and not re.fullmatch(r"[a-f0-9]{40}", revision):
        raise ValueError("Expected a full Git commit SHA")
    if output.exists() and any(output.iterdir()):
        raise ValueError("Output directory must be empty")
    for relative in FILES:
        src, dest = SITE / relative, output / relative
        if src.resolve() != src or not src.is_file():
            raise ValueError(f"Missing public site input or symlink: {relative}")
        dest.parent.mkdir(parents=True, exist_ok=True)
        if relative.endswith(".html"):
            data = src.read_text(encoding="utf-8")
            data = data.replace(SOURCE, f"https://github.com/{repository}/blob/{revision}/")
            dest.write_text(data, encoding="utf-8")
        else:
            shutil.copyfile(src, dest)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--output", type=Path, default=Path("_site"))
    ap.add_argument("--repository", default="realTaki/native-model-memory-safety")
    ap.add_argument("--revision", default="main")
    args = ap.parse_args()
    build(args.output, args.repository, args.revision)
