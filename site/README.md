# Research map preview

From the repository root:

```sh
python3 site/build.py
python3 -m http.server --bind 127.0.0.1 8000
```

Open [localhost:8000/site/](http://localhost:8000/site/) on the machine serving the preview. When working remotely, use a private localhost port forward. Serve from the repository root so links to the protocol, reports, and evidence guide resolve. Stop the server after previewing.

The map reads the active question table in `index.md` and each question's `conclusion.md` and experiment reports. Rebuild the HTML when those records change. The preview has no external services. The hosted map is generated from the same records.

## GitHub Pages

The workflow in `.github/workflows/pages.yml` builds and stages the HTML and explicitly listed reviewed figures. Hosted links point to the exact Git commit used to build the page. Keep `PAGES_ENABLED` unset while reviewing a site that must stay private. For public launch, select **GitHub Actions** under Settings → Pages, set the repository variable `PAGES_ENABLED=true`, then run the workflow from `main`. A private GitHub repository does not by itself make a Pages deployment private.


## Result figures

In a question's `conclusion.md`, add an explicit line such as:

```md
**Figure:** [Exact recall by condition, with sample counts](figures/recall-by-condition.png)
```

Keep the caption meaningful on its own. Only list reviewed, publication-ready aggregate figures in this section: the builder includes them on the public map when it deploys. The map shows the finding, figure, and evidence together when someone selects the question. Unrun questions show their status only, with no placeholder results.
