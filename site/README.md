# Research map preview

From the repository root:

```sh
python3 site/build.py
python3 -m http.server --bind 127.0.0.1 8000
```

Open [localhost:8000/site/](http://localhost:8000/site/) on the machine serving the preview. When working remotely, use a private localhost port forward. Serve from the repository root so links to the protocol, reports, and evidence guide resolve. Stop the server after previewing.

The map reads the active question table in `index.md` and each question's `conclusion.md` and experiment reports. Rebuild the HTML when those records change. The preview has no external services and has not been deployed.
