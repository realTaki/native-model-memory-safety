"""Build the research map from the repository's Markdown records."""
import argparse
import html
from pathlib import Path
import re
import shutil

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


def render(row, source, output, hosted):
    qid, question_cell, status, owner, experiments_cell, conclusion_cell = row
    title, question = link(question_cell)
    _, experiment_index = link(experiments_cell)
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
                    f'<td>{e(observed)}</td><td><a href="{e(source((Path(question).parent / target).as_posix()))}">{e(label)}</a></td></tr>')
    results = ('<div class="scroll"><table><thead><tr><th>Model</th><th>Setup</th><th>Observed result</th><th>Evidence</th></tr></thead>'
               '<tbody>' + ''.join(rows) + '</tbody></table></div>') if rows else '<p class="empty">No model results yet. Reviewed evidence will appear here.</p>'
    figures = []
    for caption, rel in re.findall(r"^\*\*Figure:\*\* \[([^]]+)\]\(([^)]+)\)$", card, re.M):
        if not re.fullmatch(r"figures/[A-Za-z0-9_-]+\.(?:png|webp|jpg|jpeg)", rel):
            raise ValueError(f"Unexpected figure path: {rel}")
        asset = Path(question).parent / rel
        figure_path = ROOT / asset
        if figure_path.resolve() != figure_path or not figure_path.is_file():
            raise ValueError(f"Missing figure or symlink: {asset}")
        url = f"../{asset.as_posix()}"
        if hosted:
            target = Path("figures") / qid / figure_path.name
            dest = output.parent / target
            dest.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(figure_path, dest)
            url = target.as_posix()
        figures.append(f'<figure><img loading="lazy" src="{e(url)}" alt="{e(caption)}"><figcaption>{e(caption)}</figcaption></figure>')
    nodes, panels = [], []
    for idx, report in enumerate(reports):
        body = report.read_text()
        progress = re.search(r"^## Current progress\s+(.+)", body, re.M)
        if "## Attribution" in body:
            attribution = body.split("## Attribution", 1)[1].split("## Current progress", 1)[0].strip()
        else:
            claimant = re.search(r"^\*\*Claimant:\*\* (.+)", body, re.M)
            attribution = re.sub(r"\[([^]]+)\]\([^)]+\)", r"\1", claimant[1]) if claimant else "See report"
        rid = report.relative_to(ROOT).as_posix()
        eid = f"{qid}-{report.parent.name}"
        plan_path = report.with_name("README.md")
        plan = plan_path.read_text() if plan_path.is_file() else ""
        comparison = re.search(r"^## Comparison\s+([^\n]+)", plan, re.M)
        phase_text = progress[1].replace("**", "") if progress else "Result available"
        phase = phase_text.split(".")[0].split(",")[0].strip()
        nodes.append(f'<li><button class="node branch" data-panel="{e(eid)}" aria-controls="{e(eid)}" aria-expanded="false">'
                     f'<span class="node-code">EXP / {idx+1:02d}</span><span class="node-name">{e(report.parent.name)}</span>'
                     f'<span class="state">{e(phase)}</span></button></li>')
        panels.append(f'<section id="{e(eid)}" class="panel" hidden><h3>{e(eid)}</h3>'
                      f'<p>{e(comparison[1] if comparison else phase_text)}</p>'
                      f'<pre>{e(attribution)}</pre><a href="{e(source(rid))}">Experiment report ↗</a></section>')
    return f"""
<section class="tree" aria-label="{e(qid)} experiment map">
  <button class="node root" data-panel="{e(qid)}" aria-controls="{e(qid)}" aria-expanded="false">
    <span class="node-code">{e(qid)} / {"BASELINE" if qid == "Q1" else "QUESTION"}</span>
    <span class="node-name">{e(title.removeprefix('Baseline: '))}</span>
    <span class="state">{e(status)}</span>
  </button>
  {f'<ul class="children">{"".join(nodes)}</ul>' if nodes else ''}
</section>
<section id="{e(qid)}" class="panel" hidden><h3>{e(qid)} · {e(title.removeprefix('Baseline: '))}</h3>
  <p>{e(finding)}</p>{"".join(figures)}{results}<p class="question-text">{e(statement)}</p>
  <div class="links"><a href="{e(source(question))}">Test protocol ↗</a><a href="{e(source(experiment_index))}">Experiment index ↗</a><a href="{e(source(conclusion))}">Conclusion card ↗</a></div>
</section>
{"".join(panels)}""", len(reports), len(rows)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--repository", help="GitHub owner/repository for hosted document links")
    parser.add_argument("--revision", help="Full Git commit SHA")
    parser.add_argument("--output", type=Path, default=SITE / "index.html")
    args = parser.parse_args()
    if bool(args.repository) != bool(args.revision):
        parser.error("--repository and --revision must be used together")
    if args.repository and (not re.fullmatch(r"[\w.-]+/[\w.-]+", args.repository)
                            or not re.fullmatch(r"[a-f0-9]{40}", args.revision)):
        parser.error("expected owner/repository and a full commit SHA")
    prefix = f"https://github.com/{args.repository}/blob/{args.revision}/" if args.repository else "../"
    def source(path):
        return prefix + path
    cards = [render(row, source, args.output, bool(args.repository)) for row in entries((ROOT / "index.md").read_text())]
    template = (SITE / "template.html").read_text()
    values = {
        "QUESTIONS": str(len(cards)),
        "EXPERIMENTS": str(sum(c[1] for c in cards)),
        "RESULTS": str(sum(c[2] for c in cards)),
        "SOURCE": e(prefix),
        "BRIEF": e(
            "Help me contribute to Native Model Memory Safety.\n"
            f"Start with the contribution map ({source('AGENTS.md')}) and "
            f"research index ({source('index.md')}). Choose the route that matches my goal:\n"
            "1. Propose a new question: draft a research question issue.\n"
            "2. Propose a new experiment: check the approved question and model coverage, "
            "then draft a research task issue.\n"
            "3. Revise an existing question: link it and draft a question revision issue.\n"
            "4. Review or improve an existing experiment: find its report or result PR. "
            "For code or evidence feedback, use the existing PR or a feedback issue; "
            "for independent runs, follow the verification or challenge workflow.\n"
            f"Check open issues and PRs before starting. Read the contribution guide "
            f"({source('CONTRIBUTING.md')}) and evidence standard ({source('EVIDENCE.md')}) "
            "for the selected route. No GPU is needed to propose or review. For a measured "
            "run, state the model, expected hardware, runtime, cost and evidence method. "
            "If my goal is unclear, show the four options and suggest a first step."
        ),
        "CARDS": "\n".join(c[0] for c in cards),
    }
    for key, value in values.items():
        template = template.replace("{{" + key + "}}", value)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text("\n".join(line.rstrip() for line in template.splitlines()) + "\n")


if __name__ == "__main__":
    main()
