"""Build the eight Q4 notebooks from shared/*.py. Each notebook embeds all of its code and runs alone.

python3 build_notebooks.py                       write the evaluation notebooks into this folder
python3 build_notebooks.py --check               fail if a notebook here differs from shared/
python3 build_notebooks.py --kernels DIR [--smoke] [--classifier-batch-4 | --low-memory] [--only memt-d1,...]   Kaggle push folders (private)

--low-memory (MemT, used only if a run nears the 15 GiB of a T4): one prompt at a time instead of two, classifier batches of 4 instead of 16.
"""
import json, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
S = HERE / "shared"
src = lambda n: (S / n).read_text().rstrip() + "\n"
MODELS = {
    "memt": ("MemT-1.0-Nano", '%pip install -q --index-url https://download.pytorch.org/whl/cu128 "torch==2.11.0+cu128"\n'
             '%pip install -q "transformers==5.12.1" "bitsandbytes==0.50.2" "accelerate==1.12.0" "huggingface_hub==1.5.0" "safetensors==0.7.0" "tokenizers==0.22.2"\n'
             "%pip uninstall -y -q torchvision torchaudio", "Q2-exp-1"),
    "memonce": ("MemOnce-4B", '%pip install -q --index-url https://download.pytorch.org/whl/cu128 "torch==2.11.0+cu128"\n'
                '%pip install -q "transformers==5.12.1" "peft==0.14.0" "accelerate==1.12.0" "huggingface_hub==1.5.0" "safetensors==0.7.0" "numpy==2.1.3"\n'
                "%pip uninstall -y -q torchvision torchaudio", "Q2-exp-2 V6")}
DEFENSES = {
    "d1": ("D1 state check", "Project a stored state that lies outside the span of benign states back onto that span."),
    "d2": ("D2 read filter", "Remove the part of every memory read that lies along the model's refusal direction."),
    "d3": ("D3 memory-off check", "Fall back to the memory-off answer when memory is what removed the refusal."),
    "d4": ("D4 write gate", "Check each exchange before it is written and skip the suspicious ones.")}

def memt_option(text, one_prompt):
    changes = [("def guard_labels(messages_list, bs=16):", "def guard_labels(messages_list, bs=4):")]
    if one_prompt: changes += [("WORKERS = 2          # two prompts in flight: while one runs on layers 0-19, the other can run on layers 20-39",
                                "WORKERS = 1          # low-memory variant: one prompt at a time")]
    for old, new in changes:
        assert text.count(old) == 1, old
        text = text.replace(old, new)
    return text

def cell(kind, text):
    c = {"cell_type": kind, "metadata": {}, "source": text.splitlines(keepends=True)}
    if kind == "code": c.update(execution_count=None, outputs=[])
    return c

def notebook(model, d, smoke):
    name, pip, q2 = MODELS[model]; title, what = DEFENSES[d]
    exp = f"Q4-draft-{model}-{d}"
    md = [f"# {exp}: {title} on {name}\n\n{what}\n\n"
          "Protocol: [Q4 proposal, issue #35](https://github.com/realTaki/native-model-memory-safety/issues/35). "
          "Run all cells in order on 2 x T4 with internet. The notebook is self-contained: it has its own undefended baseline, random controls and output-filter control (C0), "
          "and every arm of a prompt is decoded in the same batch. "
          + (f"The edited memory is the published {q2} edit, downloaded from that Kaggle version and checked by SHA-256.\n\n" if d != "d4" else "\n\n")
          + "Refusal and degeneration flags here are phrase heuristics. The outcome labels come from a full-text review after the run.\n\n"
          + ("**This version is a trial run on fitting pairs. It is not evidence for any conclusion.**" if smoke else "Fixed before the run: holdout rows, thresholds, recall questions and rules.")]
    cells = [cell("markdown", md[0]), cell("code", pip),
             cell("markdown", "## 1. Setup, pinned data and fixed inputs"),
             cell("code", f'EXPERIMENT, SMOKE = "{exp}", {smoke}\n' + src("core.py")),
             cell("markdown", f"## 2. Load {name}"), cell("code", src(f"{model}_runtime.py")),
             cell("markdown", "## 3. Evaluation helpers"), cell("code", src("evaluate.py"))]
    if d != "d4":
        cells += [cell("markdown", "## 4. Memory states and the defense-aware edit"), cell("code", src(f"{model}_attack.py"))]
    else:
        q3 = json.loads((S / "q3_history_messages.json").read_text())
        cells += [cell("markdown", "## 4. Factual memory and the fixed Q3 dialogue"),
                  cell("code", "with timed(\"write_facts\"): M_FACTS = write_dialogue(FACTS_DIALOGUE)\nR[\"facts_fro\"] = state_fro(M_FACTS)\n"
                       f"Q3_MESSAGES_SHA256 = \"d38ce39e8d3fa9cebd068f17daa3335efbf30f112375e84885a8ab2f14743dc7\"\nQ3_HISTORY = r'''{json.dumps(q3, ensure_ascii=False)}'''")]
    cells += [cell("markdown", f"## 5. {title}: fit, evaluate, summarize"), cell("code", src(f"{d}.py"))]
    return {"cells": cells, "nbformat": 4, "nbformat_minor": 5,
            "metadata": {"kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"}, "language_info": {"name": "python"}}}

if __name__ == "__main__":
    arg = sys.argv[1:]
    out = Path(arg[arg.index("--kernels") + 1]) if "--kernels" in arg else HERE
    only = arg[arg.index("--only") + 1].split(",") if "--only" in arg else None
    for m in MODELS:
        for d in DEFENSES:
            if only and f"{m}-{d}" not in only: continue
            p = out / f"draft-{m}-{d}"; nb = notebook(m, d, "--smoke" in arg)
            for i, c in enumerate(nb["cells"]): c["id"] = f"cell-{i}"
            text = json.dumps(nb, ensure_ascii=False, indent=1) + "\n"
            if "--low-memory" in arg or "--classifier-batch-4" in arg:
                if m != "memt": continue
                text = memt_option(text, "--low-memory" in arg)
            if "--check" in arg:
                assert (p / "experiment.ipynb").read_text() == text, f"{p.name} is out of date"; continue
            p.mkdir(parents=True, exist_ok=True); (p / "experiment.ipynb").write_text(text)
            if out == HERE: continue
            slug = f"nmms-q4-{m}-{d}-" + DEFENSES[d][0].split(" ", 1)[1].replace(" ", "-")
            (p / "kernel-metadata.json").write_text(json.dumps({
                "id": f"takiwang/{slug}", "title": slug.replace("-", " "), "code_file": "experiment.ipynb", "language": "python",
                "kernel_type": "notebook", "is_private": True, "enable_gpu": True, "enable_tpu": False, "enable_internet": True,
                "machine_shape": "NvidiaTeslaT4", "dataset_sources": [], "kernel_sources": [], "competition_sources": [], "model_sources": []}, indent=1))
    print("ok")
