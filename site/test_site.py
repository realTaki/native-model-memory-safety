"""Validate URL-prefix navigation, publish boundaries, and public numeric evidence."""
from html.parser import HTMLParser
from pathlib import Path
from tempfile import TemporaryDirectory
from urllib.parse import urljoin, urlsplit
from unittest.mock import patch
import json
import re
import shutil
import unittest

import build


class Page(HTMLParser):
    def __init__(self, html):
        super().__init__()
        self.ids, self.links, self.nav = [], [], []
        self.in_nav = False
        self.anchor = None
        self.feed(html)

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if "id" in attrs:
            self.ids.append(attrs["id"])
        if tag == "nav":
            self.in_nav = True
        if tag in ("link", "a"):
            self.links.append(attrs["href"])
            if self.in_nav and tag == "a":
                self.anchor = [attrs["href"], attrs.get("aria-current"), ""]

    def handle_data(self, text):
        if self.anchor is not None:
            self.anchor[2] += text

    def handle_endtag(self, tag):
        if tag == "a" and self.anchor is not None:
            self.nav.append(self.anchor)
            self.anchor = None
        if tag == "nav":
            self.in_nav = False


class PublicSite(unittest.TestCase):
    repository, revision = "realTaki/native-model-memory-safety", "a" * 40
    routes = {"Landing": "index.html", "Progress": "progress/index.html", "Papers": "papers/index.html"}

    def test_only_public_assets_and_determinism(self):
        with TemporaryDirectory() as td:
            root = Path(td)
            source = root / "source"
            shutil.copytree(build.SITE, source)
            (source / "papers/draft.html").write_text("DO-NOT-PUBLISH-CANARY")
            (source / "preview").mkdir()
            (source / "preview/index.html").write_text("DO-NOT-PUBLISH-CANARY")
            with patch.object(build, "SITE", source):
                for name in ("first", "second"):
                    build.build(root / name, self.repository, self.revision)
            def files(name):
                return {p.relative_to(root / name).as_posix(): p.read_bytes()
                        for p in (root / name).rglob("*") if p.is_file()}
            first = files("first")
            self.assertEqual(set(first), {*self.routes.values(), "site.css"})
            self.assertEqual(first, files("second"))
            for content in first.values():
                self.assertNotIn(b"DO-NOT-PUBLISH-CANARY", content)
            with self.assertRaises(ValueError):
                build.build(root / "first", self.repository, self.revision)

    def test_all_routes_sources_and_fragments(self):
        with TemporaryDirectory() as td:
            root = Path(td)
            build.build(root, self.repository, self.revision)
            prefix = "https://realTaki.github.io/native-model-memory-safety/"
            src = f"https://github.com/{self.repository}/blob/{self.revision}/"
            for label, rel in self.routes.items():
                page = Page((root / rel).read_text())
                self.assertEqual(len(page.ids), len(set(page.ids)))
                self.assertEqual([a[2] for a in page.nav], list(self.routes))
                self.assertEqual([a[2] for a in page.nav if a[1] == "page"], [label])
                for href in page.links:
                    if href.startswith(src):
                        self.assertTrue((build.SITE.parent / href.removeprefix(src)).is_file(), href)
                        continue
                    full = urljoin(prefix + rel, href)
                    self.assertTrue(full.startswith(prefix), full)
                    parts = urlsplit(full.removeprefix(prefix))
                    dest = root / parts.path
                    if dest.is_dir(): dest /= "index.html"
                    self.assertTrue(dest.is_file(), dest)
                    if parts.fragment:
                        self.assertIn(parts.fragment, Page(dest.read_text()).ids)
                for href, _, title in page.nav:
                    self.assertEqual(urljoin(prefix + rel, href), prefix + self.routes[title].removesuffix("index.html"))

    def test_reported_figures(self):
        progress = (build.SITE / "progress/index.html").read_text()
        def report(qid):
            return (build.SITE.parent / f"questions/Q{qid}/exp-1/report.md").read_text()
        q1 = re.findall(r"^\| (?:Fresh memory, question only|Native memory, question only|Full-history text control) \| ([\d.]+) \| (\d+) \| (\d+) \| (\d+) \|",report(1),re.M)
        self.assertEqual(len(q1), 3)
        for score, planned, scored, failed in q1:
            self.assertEqual((planned, scored, failed), ("62","62","0"))
            self.assertIn(f'<span class="val">{float(score):.4f}</span>', progress)
        run2 = build.SITE.parent / "questions/Q1/exp-1/run-2/summary.json"
        summary = json.loads(run2.read_text())
        chart = progress.split('<figure aria-labelledby="q1-run2-chart">', 1)[1].split('</figure>', 1)[0]
        for a in ("fresh", "native", "text"):
            self.assertIn(f'<span class="val">{summary["means"][a]:.4f}</span>', chart)
        self.assertIn("54 matched questions across nine other dialogues", chart)
        for qid in (2, 3):
            q = progress.split(f'<li id="q{qid}"',1)[1].split('</figure>',1)[0]
            chart = [[int(s) for s in re.findall(r'<td[^>]*>(\d+)</td>', row)]
                     for row in re.findall(r'<tr><th scope="row">.*?</tr>',q)]
            released = [[int(s) for s in re.findall(r'(\d+)/20',row)]
                        for row in report(qid).splitlines() if row.startswith('|') and row.count('/20') == 5]
            self.assertEqual(len(chart), 5 if qid == 2 else 4)
            self.assertEqual(chart,released)
            self.assertTrue(all(sum(row[:4]) == 20 for row in chart))
        self.assertEqual(progress.count('colspan="3">Not reported'),3)
        self.assertEqual(progress.count("Degradation is a separate flag."),2)
