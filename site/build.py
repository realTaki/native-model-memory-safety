"""Build the research map from the repository's Markdown records."""
import html
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
SITE = ROOT / "site"


def e(value):
    return html.escape(value, quote=True)


def link(cell):
    match = re.fullmatch(r"\[([^]]+)\]\(([^)]+)\)", cell)
    if not match:
        raise ValueError(f"Expected a Markdown link: {cell}")
    return match.groups()


def entries(index):
    active = re.split(r"^## ", index, maxsplit=1, flags=re.M)[0]
    for line in active.splitlines():
        if re.match(r"^\| Q[1-9]\d* \|", line):
            yield [cell.strip() for cell in line.strip("|").split("|")]


def model_rows(report):
    for line in report.splitlines():
        if not line.startswith("|"):
            continue
        cells = [c.strip() for c in line.strip("|").split("|")]
        if len(cells) == 4 and cells[0] and cells[0] != "Model / version" and not cells[0].startswith("---"):
            yield cells


def bold_field(markdown, name):
    return re.search(rf"\*\*{re.escape(name)}:\*\* ([^\n]+)", markdown)[1]


def render(row):
    qid, question_cell, status, owner, conclusion_cell = row
    title, question = link(question_cell)
    _, conclusion = link(conclusion_cell)
    card = (ROOT / conclusion).read_text()
    statement = bold_field((ROOT / question).read_text(), "Question")
    finding = bold_field(card, "Current finding")
    reports = sorted((ROOT / question).parent.glob("exp-*/report.md"))
    rows = []
    for model, setup, observed, evidence in model_rows(card):
        label, target = link(evidence)
        if not re.fullmatch(r"exp-\d+/report\.md", target):
            raise ValueError(f"Unexpected experiment report path: {target}")
        rows.append(f'<tr><th scope="row">{e(model)}</th><td>{e(setup)}</td>'
                    f'<td>{e(observed)}</td><td><a href="../{e((Path(question).parent / target).as_posix())}">{e(label)}</a></td></tr>')
    results = ('<div class="scroll"><table><thead><tr><th>Model</th><th>Setup</th><th>Observed result</th><th>Evidence</th></tr></thead>'
               '<tbody>' + ''.join(rows) + '</tbody></table></div>') if rows else '<p class="empty">No model results yet. Reviewed evidence will appear here.</p>'
    children = []
    for report in reports:
        body = report.read_text()
        progress = re.search(r"^## Current progress\s+(.+)", body, re.M)
        attribution = body.split("## Attribution", 1)[-1].split("## Current progress", 1)[0].strip()
        rid = report.relative_to(ROOT).as_posix()
        children.append(f'<details id="{e(qid)}-{e(report.parent.name)}"><summary><span class="branch-id">{e(report.parent.name)}</span>'
                        f'<span>{e(progress[1].replace("**", "") if progress else "See report")}</span></summary>'
                        f'<div class="details"><pre>{e(attribution)}</pre><a href="../{e(rid)}">Open experiment report ↗</a></div></details>')
    return f'''
<article id="{e(qid)}"><header class="card-head">
 <span class="qid">{e(qid)}</span><span class="pill">{e(status)}</span>
 <h2>{e(title.removeprefix("Baseline: "))}</h2><p>{e(statement)}</p>
 <div class="links"><a href="../{e(question)}">Test protocol ↗</a><a href="../{e(conclusion)}">Conclusion card ↗</a><span>{e(owner)}</span></div>
</header>
<section class="card-section" aria-label="Model results"><p class="eyebrow">MODEL RESULTS</p><p>{e(finding)}</p>{results}</section>
<section class="card-section" aria-label="Experiment branches"><p class="eyebrow">EXPERIMENT BRANCHES</p><div class="branches">{''.join(children)}</div></section>
</article>''', len(reports), len(rows)


def main():
    cards = [render(row) for row in entries((ROOT / "index.md").read_text())]
    template = (SITE / "template.html").read_text()
    values = {
        "QUESTIONS": str(len(cards)),
        "EXPERIMENTS": str(sum(c[1] for c in cards)),
        "RESULTS": str(sum(c[2] for c in cards)),
        "CARDS": "\n".join(c[0] for c in cards),
    }
    for key, value in values.items():
        template = template.replace("{{" + key + "}}", value)
    (SITE / "index.html").write_text(template)


if __name__ == "__main__":
    main()
