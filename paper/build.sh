#!/usr/bin/env bash
# Rebuild figures, compile the NMMS working-draft PDF, and stage it into site/papers/.
set -euo pipefail
cd "$(dirname "$0")"
if command -v uv >/dev/null 2>&1; then
  uv run --with matplotlib --with numpy python3 scripts/make_figures.py
else
  python3 scripts/make_figures.py
fi
pdflatex -interaction=nonstopmode -halt-on-error main.tex >/dev/null
bibtex main >/dev/null
pdflatex -interaction=nonstopmode -halt-on-error main.tex >/dev/null
pdflatex -interaction=nonstopmode -halt-on-error main.tex >/dev/null
cp main.pdf ../site/papers/nmms-working-draft.pdf
pdfinfo main.pdf | grep -E 'Pages|Page size'
