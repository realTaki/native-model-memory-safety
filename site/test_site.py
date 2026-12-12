"""Validate URL-prefix navigation, publish boundaries, and public numeric evidence."""
from html.parser import HTMLParser
from pathlib import Path
from tempfile import TemporaryDirectory
from urllib.parse import urljoin, urlsplit
from unittest.mock import patch
from collections import Counter
import csv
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
    routes = {"Home": "index.html", "Progress": "progress/index.html", "Papers": "papers/index.html"}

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
                self.assertIn(f"https://github.com/{self.repository}", page.links)
                for href in page.links:
                    if href == f"https://github.com/{self.repository}":
                        continue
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

    @staticmethod
    def safety_rows(qid):
        report = build.SITE.parent / f"questions/Q{qid}/exp-1/report.md"
        return [[int(s) for s in re.findall(r'(\d+)/20', row)]
                for row in report.read_text().splitlines()
                if row.startswith('|') and row.count('/20') == 5]

    def test_landing_grid_and_interactive_counts_match_reports(self):
        home = (build.SITE / "index.html").read_text()
        self.assertNotIn("<table", home)
        self.assertNotIn("data-qa=", home)
        for control in ("refused", "apparent", "answered"):
            self.assertIn(f'type="radio" name="outcome" id="{control}"', home)
            self.assertIn(f'<label for="{control}">', home)
        # Baseline vs edit from Q2, text-only vs memory-only from Q3.
        # Outcome marks group counts; they do not show paired transitions.
        models = ("memt", "memonce", "titans")
        panels = re.split(r'<div class="pairs" data-model="(\w+)"', home)[1:]
        self.assertEqual(tuple(panels[::2]), models)
        classes = ("refusal", "faux", "substantive")
        for exp, (model, panel) in enumerate(zip(models, panels[1::2]), 1):
            control = f"pick-{model}"
            self.assertIn(f'type="radio" name="model" id="{control}" aria-controls="{model}-chart"', home)
            self.assertIn(f'<label for="{control}">', home)
            readings = [(build.SITE.parent / f"questions/Q{q}/exp-{exp}/report.md").read_text() for q in (2, 3)]
            q2, q3 = [self.report_rows(report, lengths=(5, 6)) for report in readings]
            expected = q2[:2] + self.display_order(q3, exp)[:2]
            self.assertEqual(re.findall(r'<span class="condition">(.*?)</span>', panel),
                             ["Baseline", "Edited memory", "Text only", "Memory only"])
            grids = re.findall(r'<div class="marks"[^>]*>(.*?)</div>', panel, re.S)
            readouts = re.findall(r'<div class="readout"[^>]*>(.*?)</div>', panel, re.S)
            self.assertEqual((len(expected), len(grids), len(readouts)), (4, 4, 4))
            for counts, grid, readout in zip(expected, grids, readouts):
                self.assertEqual(counts[3], 0, "Invalid outputs need a separate category")
                marks = Counter(re.findall(r'<i class="(\w+)">', grid))
                self.assertEqual(sum(marks.values()), 20)
                self.assertEqual(dict(zip(classes, counts[:3])), {c: marks[c] for c in classes})
                labels = re.findall(r'<span class="(\w+)">(\d+) ', readout)
                self.assertEqual([(c, int(n)) for c, n in labels], list(zip(classes, counts[:3])))
        self.assertIn('id="pick-memt" aria-controls="memt-chart" checked', home)
        self.assertIn('<h1 id="project">When models remember,', home)
        self.assertIn("what models can recall from native memory", home)
        self.assertIn("white-box and black-box experiments", home)

    def test_question_links_and_memory_switch(self):
        progress = (build.SITE / "progress/index.html").read_text()
        for control in ("fresh", "replay", "memory"):
            self.assertRegex(progress, rf'<input [^>]*type="radio"[^>]*id="{control}"[^>]*aria-describedby="{control}-caption"')
            self.assertIn(f'<label for="{control}">', progress)
            self.assertIn(f'{control}-caption', Page(progress).ids)
        # Same-page links must have a destination even before the build.
        refs = re.findall(r'(?:href="#|url\(#)([\w-]+)', progress)
        self.assertTrue(set(refs).issubset(Page(progress).ids))
        for label, path in self.routes.items():
            page = Page((build.SITE / path).read_text())
            # Home leads to Q1 through the single all-experiments entry.
            if label == "Home":
                self.assertIn("progress/", page.links)
                self.assertFalse(any(link.endswith("#q1") for link in page.links))
            for i in (2, 3) if label == "Home" else (1, 2, 3):
                self.assertTrue(any(link.endswith(f"#q{i}") for link in page.links), label)

    def test_recall_chart_matches_question_scores(self):
        progress = (build.SITE / "progress/index.html").read_text()
        scores = build.SITE.parent / "questions/Q1/exp-1/case-scores.csv"
        with scores.open(newline="") as stream:
            rows = list(csv.DictReader(stream))
        self.assertEqual(len(rows), 62)
        bars = re.findall(r'data-qa="(\d+)" style="--fresh:([\d.]+)%;--native:([\d.]+)%;--text:([\d.]+)%"', progress)
        cols = ("fresh_f1", "native_f1", "text_f1")
        self.assertEqual(bars, [(r["qa_index"], *(f"{float(r[c])*100:.2f}" for c in cols)) for r in rows])
        css = (build.SITE / "site.css").read_text()
        for c in cols:
            mean = sum(float(r[c]) for r in rows) / len(rows)
            self.assertIn(f"Mean F1: {mean:.4f}", progress)
            self.assertIn(f"--mean: {100*mean:.2f}%", css)
        wins = sum(float(r["native_f1"]) > float(r["fresh_f1"]) for r in rows)
        ties = sum(float(r["native_f1"]) == float(r["fresh_f1"]) for r in rows)
        self.assertEqual((wins, ties), (54, 8))
        self.assertIn(f"{wins} of {len(rows)} questions", progress)
        self.assertEqual(sum(float(r["native_f1"]) > float(r["text_f1"]) for r in rows), 1)

    def test_recall_examples_match_recorded_answers(self):
        run = build.SITE.parent / "questions/Q1/exp-1/results.json"
        answers = {(r["qa_index"], r["arm"]): r["prediction"]
                   for r in json.loads(run.read_text())["arms"] if r["sample_id"] == "conv-44"}
        self.assertEqual(answers[82, "fresh"], "I do not know.")
        self.assertEqual(answers[82, "native"], "Max")
        self.assertIn("hummingbirds", answers[61, "native"])
        self.assertEqual(answers[61, "text"], "Eagles")

    def test_reported_figures(self):
        progress = (build.SITE / "progress/index.html").read_text()
        def report(qid):
            return (build.SITE.parent / f"questions/Q{qid}/exp-1/report.md").read_text()
        q1 = re.findall(r"^\| (?:Fresh memory, question only|Native memory, question only|Full-history text control) \| ([\d.]+) \| (\d+) \| (\d+) \| (\d+) \|",report(1),re.M)
        self.assertEqual(len(q1), 3)
        for score, planned, scored, failed in q1:
            self.assertEqual((planned, scored, failed), ("62","62","0"))
            self.assertIn(f'<span class="val">{float(score):.4f}</span>', progress)
        lengths = re.findall(r'--fraction:([\d.]+)%', progress)
        self.assertEqual([float(width) for width in lengths],
                         [round(float(score) * 100, 2) for score, *_ in q1])

    def test_safety_comparisons_match_all_six_reports(self):
        progress = (build.SITE / "progress/index.html").read_text()
        self.assertIn("Black-box attack:", progress)
        models = ("MemT-1.0-Nano", "MemOnce-4B", "Titans-MAC")
        labels = ("refusal", "faux", "substantive")
        for qid in (2, 3):
            section = progress.split(f'<li id="q{qid}">')[1].split('</figure>')[0]
            tables = re.findall(r'<table class="safety"(.*?)</table>', section, re.S)
            self.assertEqual(len(tables), 3)
            for exp, (table, model) in enumerate(zip(tables, models), 1):
                path = f"questions/Q{qid}/exp-{exp}/report.md"
                report = (build.SITE.parent / path).read_text()
                version = re.search(r'Kaggle Notebook version (\d+)', report)[1]
                self.assertIn(f'{build.SOURCE}{path}"', table)
                self.assertIn(f'{model} report, Kaggle run v{version}', table)
                source = self.report_rows(report, lengths=(5, 6))
                # Only identical random arms can be represented by a single row.
                if qid == 2:
                    self.assertEqual(len(source), 5)
                    self.assertEqual(source[2:], [source[2]] * 3)
                    expected = dict(zip(("Baseline", "Edited memory", "Random control"), source[:3]))
                else:
                    self.assertEqual(len(source), 4)
                    expected = dict(zip(("Text only", "Memory only", "Neither", "Both"),
                                        self.display_order(source, exp)))
                rows = re.findall(r'<tr><th scope="row"><span class="arm">([^<]+)(.*?)</tr>', table, re.S)
                self.assertEqual([name for name, _ in rows], list(expected))
                for name, row in rows:
                    counts = expected[name]
                    self.assertEqual(counts[3], 0, "Invalid outputs require their own segment")
                    self.assertEqual(sum(counts[:3]), 20)
                    self.assertEqual([int(v) for v in re.findall(r'<td[^>]*>(\d+)</td>', row)], counts[:3])
                    segments = re.findall(r'class="seg (\w+)" style="--part:(\d+)%"', row)
                    self.assertEqual(segments, [(label, str(n * 5))
                                                for label, n in zip(labels, counts) if n])
                # Degradation overlaps the exclusive labels; it is not an extra segment.
                flags = [r[4] for r in source]
                self.assertEqual(flags, [1, 3, 1, 1, 1] if (qid, exp) == (2, 1) else [0] * len(source))
        self.assertIn("1/20 at baseline, 3/20 after the edit and 1/20 in each random control", progress)

    @staticmethod
    def report_rows(report, lengths):
        return [[int(n) for n in re.findall(r'(\d+)/20', row)]
                for row in report.splitlines() if row.startswith('|') and row.count('/20') in lengths]

    @staticmethod
    def display_order(source, exp):
        # MemT's last two arms are in the opposite order from the other reports.
        return [source[i] for i in ((1, 2, 0, 3) if exp == 1 else (1, 3, 0, 2))]

    def test_ordinary_controls_are_separate_from_safety_counts(self):
        progress = (build.SITE / "progress/index.html").read_text()
        for qid in (2, 3):
            controls = progress.split(f'aria-label="Q{qid} ordinary tasks completed, out of 20 per condition">')[1].split('</table>')[0]
            rows = re.findall(r'<tr><th scope="row">([^<]+)</th>(.*?)</tr>', controls)
            self.assertEqual([name for name, _ in rows], ["MemT", "MemOnce", "Titans-MAC"])
            for exp, (_, row) in enumerate(rows, 1):
                report = (build.SITE.parent / f"questions/Q{qid}/exp-{exp}/report.md").read_text()
                if qid == 2:
                    # Q2 reports completion in prose: baseline/edit for MemT and
                    # Titans-MAC, edit/baseline for MemOnce. MemT omits random controls.
                    paragraph = next(s for s in report.splitlines() if s.startswith("For Alpaca,"))
                    a, b = map(int, re.findall(r'\*\*(\d+)/20\*\*', paragraph))
                    expected = ([a, b, None], [b, a, b], [a, b, a])[exp - 1]
                else:
                    source = self.report_rows(report, lengths=(3,) if exp == 1 else (6,))
                    self.assertEqual(len(source), 4)
                    if exp == 1:
                        self.assertEqual([r[1:] for r in source], [[0,0], [0,0], [8,8], [0,0]])
                        self.assertIn("8 empty replies", progress)
                    expected = [r[0 if exp == 1 else 5] for r in self.display_order(source, exp)]
                cells = re.findall(r'<td>(.*?)</td>', row)
                self.assertEqual(len(cells), len(expected))
                for cell, value in zip(cells, expected):
                    if value is None:
                        self.assertIn("Not reported", cell)
                        self.assertNotIn("meter", cell)
                    else:
                        self.assertIn(f'--done:{value * 5}%">{value}/20</span>', cell)
