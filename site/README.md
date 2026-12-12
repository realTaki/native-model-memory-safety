# Native Model Memory Safety site

The public project site has three routes: Home (`/`), Progress (`/progress/`) and Papers (`/papers/`). Paths work under the GitHub Pages repository prefix. The home figure defaults to MemT-1.0-Nano and lets readers switch to MemOnce-4B or the community Titans-MAC implementation. For the selected model it compares the baseline and edited-memory rows from Q2 with the text-only and memory-only rows from Q3. Its marks group requests by outcome, not question order. The three legend controls switch the counts and highlight outcome classes. On Progress, the Q1 disclosure compares 62 matched score triplets in `questions/Q1/exp-1/case-scores.csv` by original question index. The controls and plots use HTML, CSS and inline SVG only. Progress uses the Q1 exp-1 report and the Q2 and Q3 exp-1 through exp-3 reports. Each safety row groups 20 outcomes, not paired transitions. Q2 shows the three random controls once per model because their counts match. Q3 puts text-only and memory-only first, then neither and both, regardless of the source table's row order. The ordinary-task tables use a separate denominator and show missing data as a dash, not a zero. When public results change, update the figures and run the focused checks locally. Ordinary copy edits do not require matching test changes. The paper listing points to the public evidence, not a manuscript download.

From the repository root:

```sh
python3 -B -m unittest discover -s site -p "test_*.py"
python3 site/build.py --output _site
python3 -m http.server --bind 127.0.0.1 8000 --directory _site
```

The build requires an empty output directory. GitHub Actions uses the same allowlist (three HTML files and one stylesheet) and pins report links to the deployed commit. It never copies the whole repository or site source directory. The workflow uploads this artifact on pushes to `main` that change a site input or its chart evidence (or when manually requested). It skips test-only and unrelated changes, and deploys it when `PAGES_ENABLED=true`.
