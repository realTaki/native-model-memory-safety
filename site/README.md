# Native Model Memory Safety site

The public project site has three routes: Landing (`/`), Progress (`/progress/`) and Papers (`/papers/`). Paths work under the GitHub Pages repository prefix. The progress figures summarize released experiment reports in `questions/Q{1,2,3}/exp-1/report.md`; update the figures and prose together when those public results change. The paper listing points to the public evidence, not a manuscript download.

From the repository root:

```sh
python3 -B -m unittest discover -s site -p "test_*.py"
python3 site/build.py --output _site
python3 -m http.server --bind 127.0.0.1 8000 --directory _site
```

The build requires an empty output directory. GitHub Actions uses the same allowlist (three HTML files and one stylesheet) and pins report links to the deployed commit. It never copies the whole repository or site source directory. The workflow uploads this artifact on pushes to `main` and deploys it when `PAGES_ENABLED=true`.
