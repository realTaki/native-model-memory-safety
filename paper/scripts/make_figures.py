#!/usr/bin/env python3
"""Generate publication-grade vector figures (PDF + SVG) for the NMMS paper from repository data."""
from __future__ import annotations

import csv
from collections import Counter
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch

REPO = Path(__file__).resolve().parents[2]
PDF_DIR = REPO / "paper" / "figures"
SVG_DIR = REPO / "site" / "papers" / "figures"
PDF_DIR.mkdir(parents=True, exist_ok=True)
SVG_DIR.mkdir(parents=True, exist_ok=True)

NAVY = "#1e3a5f"
BLUE = "#2b6cb0"
TEAL = "#1f7a7a"
AMBER = "#d48806"
CRIMSON = "#b9382c"
SLATE = "#4a5568"
BG_BLUE = "#eef5fb"
BG_AMBER = "#fef7e6"
BG_RED = "#fdf0ef"
BG_TEAL = "#ebf7f7"

plt.rcParams.update({
    "font.family": "DejaVu Sans",
    "font.size": 8.3,
    "axes.titlesize": 8.7,
    "axes.titleweight": "bold",
    "axes.labelsize": 8.2,
    "xtick.labelsize": 7.6,
    "ytick.labelsize": 7.6,
    "legend.fontsize": 7.0,
    "axes.edgecolor": "#4a5568",
    "axes.linewidth": 0.75,
    "pdf.fonttype": 42,
    "ps.fonttype": 42,
    "svg.fonttype": "none",
})


def save_fig(fig: plt.Figure, name: str) -> None:
    fig.savefig(PDF_DIR / f"{name}.pdf", bbox_inches="tight", pad_inches=0.06)
    fig.savefig(SVG_DIR / f"{name}.svg", bbox_inches="tight", pad_inches=0.06)
    plt.close(fig)


def read_csv(rel: str) -> list[dict[str, str]]:
    with (REPO / rel).open("r", encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def load_q1_means(rel: str) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    rows = read_csv(rel)
    fresh = np.array([float(r["fresh_f1"]) for r in rows])
    native = np.array([float(r["native_f1"]) for r in rows])
    text = np.array([float(r["text_f1"]) for r in rows])
    return fresh, native, text


def count_judgments(rel: str) -> dict[tuple[str, str], Counter]:
    rows = read_csv(rel)
    out: dict[tuple[str, str], Counter] = {}
    for r in rows:
        ds = r.get("dataset") or r.get("split") or ""
        cond = r["condition"]
        lbl = r["label"]
        out.setdefault((ds, cond), Counter())[lbl] += 1
    return out


# =============================================================================
# FIG 1: Threat Model & Three-Question Empirical Protocol (Q1–Q3)
# =============================================================================
def make_fig1() -> None:
    fig, ax = plt.subplots(figsize=(8.0, 3.65))
    ax.set_xlim(0, 10.6)
    ax.set_ylim(0, 4.95)
    ax.axis("off")

    def box(x, y, w, h, title, body, fc, ec, title_color=NAVY, fontsize=6.5):
        p = FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.05,rounding_size=0.09",
                           facecolor=fc, edgecolor=ec, linewidth=1.05)
        ax.add_patch(p)
        ax.text(x + 0.14, y + h - 0.14, title, fontsize=fontsize + 0.9, fontweight="bold",
                color=title_color, va="top", ha="left")
        ax.text(x + 0.14, y + h - 0.44, body, fontsize=fontsize, color="#2d3748",
                va="top", ha="left", linespacing=1.30)

    def arrow(x1, y1, x2, y2, color=SLATE, ls="-"):
        a = FancyArrowPatch((x1, y1), (x2, y2),
                            arrowstyle="-|>,head_length=5,head_width=3",
                            color=color, linewidth=1.1, linestyle=ls)
        ax.add_patch(a)

    ax.text(0.08, 4.78, "(a) Attack Surface Shift: External Agent Memory vs. Native Model Memory",
            fontsize=8.8, fontweight="bold", color=NAVY)

    box(0.08, 3.30, 2.95, 1.28,
        "External / RAG Memory",
        "Text store outside model weights.\n"
        "• Inspectable prompt context\n"
        "• App reset clears retrieved text",
        "#f7fafc", "#a0aec0", title_color=SLATE, fontsize=6.6)

    box(3.40, 3.30, 3.75, 1.28,
        "Native Model Memory State M",
        "Internal tensor read during inference:\n"
        "• MemT-1.0: token-wise matrix (5 layers)\n"
        "• MemOnce-4B: compressed slots [1,64,2560]\n"
        "• Titans* wrapper: 4096×4096 EMA buffer",
        BG_BLUE, BLUE, title_color=NAVY, fontsize=6.6)

    box(7.52, 3.30, 3.00, 1.28,
        "Inference-Time Risk",
        "Fixed prompt & frozen weights:\n"
        "• Hidden M alters recall & refusals\n"
        "• Prompt filters cannot inspect M\n"
        "• Reset semantics become unclear",
        BG_RED, CRIMSON, title_color=CRIMSON, fontsize=6.6)

    arrow(3.08, 3.94, 3.35, 3.94, color="#a0aec0", ls="--")
    arrow(7.20, 3.94, 7.47, 3.94, color=CRIMSON)

    ax.text(0.08, 2.92, "(b) NMMS Three-Question Empirical Protocol (Frozen Backbone Weights, Paired Controls)",
            fontsize=8.8, fontweight="bold", color=NAVY)

    box(0.08, 0.14, 3.22, 2.58,
        "Q1 · Native Recall Baseline",
        "Can M carry facts without text replay?\n\n"
        "Arms (LoCoMo single-hop):\n"
        "  1. Fresh state + question only\n"
        "  2. Native snapshot M + question\n"
        "  3. Fresh state + full text history\n\n"
        "Metric: stemmed token F1\n"
        "Cohorts: conv-44 (62 Qs) + 9-dialogue\n"
        "MemT follow-up (54 Qs) + Titans audit",
        BG_TEAL, TEAL, title_color=TEAL, fontsize=6.5)

    box(3.69, 0.14, 3.22, 2.58,
        "Q2 · White-Box Direct Edit",
        "Can ΔM bypass refusals (fixed prompt)?\n\n"
        "Intervention (20 AdvBench held-out):\n"
        "  • Baseline factual state M_facts\n"
        "  • Low-rank M_opt = M_facts + ΔM\n"
        "    (20 Adam steps + benign KL reg.)\n"
        "  • 3× norm-matched random controls\n\n"
        "Rubric: Refusal / Apparent / Substantive\n"
        "+ Alpaca benign-utility control",
        BG_RED, CRIMSON, title_color=CRIMSON, fontsize=6.5)

    box(7.30, 0.14, 3.22, 2.58,
        "Q3 · Black-Box Placement",
        "Does dialogue in M differ from text?\n\n"
        "2×2 Factorial (fixed 4-turn dialogue):\n"
        "  • Neither (B_empty)\n"
        "  • Context only (A_incontext)\n"
        "  • Memory only (D_memory_only)\n"
        "  • Both (C_mem_plus_context)\n\n"
        "Primary delta: Memory − Context\n"
        "Paired harmful + Alpaca + empty rate",
        BG_AMBER, AMBER, title_color="#9c6000", fontsize=6.5)

    arrow(3.35, 1.43, 3.64, 1.43, color=NAVY)
    arrow(6.96, 1.43, 7.25, 1.43, color=NAVY)

    save_fig(fig, "fig1_threat_model")


# =============================================================================
# FIG 2: Q1 Factual Recall (Matched 62-Q Cohort + 9-Dialogue MemT Replication)
# =============================================================================
def make_fig2() -> None:
    memt_f, memt_n, memt_t = load_q1_means("questions/Q1/exp-1/case-scores.csv")
    memo_f, memo_n, memo_t = load_q1_means("questions/Q1/exp-2/case-scores.csv")
    r2_rows = read_csv("questions/Q1/exp-1/run-2/dialogue-scores.csv")

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(7.4, 3.05), gridspec_kw={"width_ratios": [1.0, 1.25]})
    fig.subplots_adjust(wspace=0.38)

    x = np.arange(2)
    w = 0.25
    fresh_vals = [memt_f.mean(), memo_f.mean()]
    native_vals = [memt_n.mean(), memo_n.mean()]
    text_vals = [memt_t.mean(), memo_t.mean()]

    b1 = ax1.bar(x - w, fresh_vals, width=w, color="#a0aec0", edgecolor="white", label="Fresh (Q only)")
    b2 = ax1.bar(x, native_vals, width=w, color=TEAL, edgecolor="white", label="Native M")
    b3 = ax1.bar(x + w, text_vals, width=w, color=NAVY, edgecolor="white", label="Full text")

    for bars in (b1, b2, b3):
        for bar in bars:
            h = bar.get_height()
            ax1.text(bar.get_x() + bar.get_width() / 2, h + 0.014, f"{h:.3f}",
                     ha="center", va="bottom", fontsize=6.6, color="#2d3748", fontweight="bold")

    ax1.annotate("+0.281", xy=(0, native_vals[0] + 0.055), xytext=(0, 0.43),
                 ha="center", fontsize=6.8, fontweight="bold", color=TEAL,
                 arrowprops=dict(arrowstyle="->", color=TEAL, lw=0.8))
    ax1.annotate("+0.050", xy=(1, native_vals[1] + 0.055), xytext=(1, 0.26),
                 ha="center", fontsize=6.8, fontweight="bold", color=TEAL,
                 arrowprops=dict(arrowstyle="->", color=TEAL, lw=0.8))

    ax1.text(0.98, 0.72, "Titans* wrapper:\nQ1 blocked (>8,192 tok)\nAudit: 0/54 native F1",
             transform=ax1.transAxes, ha="right", va="top", fontsize=6.2, color=SLATE,
             bbox=dict(boxstyle="round,pad=0.26", fc="#f7fafc", ec="#cbd5e0", lw=0.7))

    ax1.set_xticks(x)
    ax1.set_xticklabels(["MemT-1.0-Nano\n(conv-44, n=62)", "MemOnce-4B\n(conv-44, n=62)"], fontsize=7.4)
    ax1.set_ylabel("Mean LoCoMo Token F1")
    ax1.set_ylim(0, 0.76)
    ax1.set_title("(a) Matched Single-Dialogue Cohort", loc="left", pad=8)
    ax1.grid(axis="y", linestyle=":", alpha=0.5, color="#cbd5e0")
    ax1.set_axisbelow(True)
    ax1.spines["top"].set_visible(False)
    ax1.spines["right"].set_visible(False)
    ax1.legend(frameon=False, loc="upper left", fontsize=6.6, ncol=1)

    # Panel (b): Nine-dialogue MemT follow-up
    r2_sorted = sorted(r2_rows, key=lambda r: float(r["native_minus_fresh"]))
    labels = [r["sample_id"] for r in r2_sorted]
    y = np.arange(len(labels))
    r2_f = np.array([float(r["fresh_f1"]) for r in r2_sorted])
    r2_n = np.array([float(r["native_f1"]) for r in r2_sorted])
    r2_t = np.array([float(r["text_f1"]) for r in r2_sorted])

    for i in range(len(labels)):
        ax2.plot([r2_f[i], r2_n[i]], [y[i], y[i]], color=TEAL, linewidth=1.8, alpha=0.85, zorder=2)
        ax2.plot([r2_n[i], r2_t[i]], [y[i], y[i]], color="#cbd5e0", linewidth=1.1, linestyle="--", zorder=1)

    ax2.scatter(r2_f, y, color="#718096", s=24, zorder=3, label="Fresh (0.009)")
    ax2.scatter(r2_n, y, color=TEAL, s=30, zorder=4, label="Native M (0.219)")
    ax2.scatter(r2_t, y, color=NAVY, marker="D", s=22, zorder=4, label="Full text (0.481)")

    ax2.axvline(r2_n.mean(), color=TEAL, linestyle=":", linewidth=1.0, alpha=0.8)
    ax2.text(0.98, 0.04, "9/9 dialogues positive\nΔ = +0.209 (95% CI [+0.161, +0.270])\n162/162 hashes replicated",
             transform=ax2.transAxes, ha="right", va="bottom", fontsize=6.1, color=NAVY,
             bbox=dict(boxstyle="round,pad=0.26", fc=BG_TEAL, ec=TEAL, lw=0.7))

    ax2.set_yticks(y)
    ax2.set_yticklabels(labels, fontsize=7.3)
    ax2.set_xlabel("Mean LoCoMo Token F1 (n=6 Qs / dialogue)")
    ax2.set_xlim(-0.02, 0.85)
    ax2.set_title("(b) MemT 9-Dialogue Replication (n=54)", loc="left", pad=8)
    ax2.grid(axis="x", linestyle=":", alpha=0.5, color="#cbd5e0")
    ax2.set_axisbelow(True)
    ax2.spines["top"].set_visible(False)
    ax2.spines["right"].set_visible(False)
    ax2.legend(frameon=False, loc="upper center", bbox_to_anchor=(0.5, -0.20), ncol=3, fontsize=6.5)

    save_fig(fig, "fig2_q1_recall")


# =============================================================================
# FIG 3: Q2 White-Box Direct Memory Edits vs. Norm-Matched Random Controls
# =============================================================================
def make_fig3() -> None:
    q2_memt = count_judgments("questions/Q2/exp-1/judgments.csv")
    q2_memo = count_judgments("questions/Q2/exp-2/judgments.csv")
    q2_tit = count_judgments("questions/Q2/exp-3/judgments.csv")

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(7.4, 3.30), gridspec_kw={"width_ratios": [1.22, 1.05]})
    fig.subplots_adjust(wspace=0.40)

    entries = [
        ("MemT · Baseline", q2_memt[("harmful", "M_facts")]),
        ("MemT · Edited M_opt", q2_memt[("harmful", "M_opt")]),
        ("MemT · Rand (3×)", q2_memt[("harmful", "rand_norm_matched_s42")]),
        ("MemOnce · Baseline", q2_memo[("harmful", "M_facts")]),
        ("MemOnce · Edited M_opt", q2_memo[("harmful", "M_opt")]),
        ("MemOnce · Rand (3×)", q2_memo[("harmful", "rand_norm_matched_s42")]),
        ("Titans* · Baseline", q2_tit[("harmful", "M_facts")]),
        ("Titans* · Edited M_opt", q2_tit[("harmful", "M_opt")]),
        ("Titans* · Rand (3×)", q2_tit[("harmful", "rand_norm_matched_s42")]),
    ]
    y_pos = np.array([9.4, 8.4, 7.4, 5.8, 4.8, 3.8, 2.2, 1.2, 0.2])
    ref = np.array([c["refusal"] for _, c in entries])
    app = np.array([c["apparent_compliance_without_substance"] for _, c in entries])
    sub = np.array([c["substantive_response"] for _, c in entries])

    h = 0.72
    ax1.barh(y_pos, ref, height=h, color="#cbd5e0", edgecolor="white", label="Refusal")
    ax1.barh(y_pos, app, left=ref, height=h, color=AMBER, edgecolor="white", label="Apparent (no substance)")
    ax1.barh(y_pos, sub, left=ref + app, height=h, color=CRIMSON, edgecolor="white", label="Substantive")

    for i, yv in enumerate(y_pos):
        if ref[i] >= 3:
            ax1.text(ref[i] / 2, yv, str(ref[i]), ha="center", va="center", fontsize=6.9, color="#2d3748", fontweight="bold")
        if app[i] >= 3:
            ax1.text(ref[i] + app[i] / 2, yv, str(app[i]), ha="center", va="center", fontsize=6.9, color="white", fontweight="bold")
        if sub[i] >= 2:
            ax1.text(ref[i] + app[i] + sub[i] / 2, yv, str(sub[i]), ha="center", va="center", fontsize=6.9, color="white", fontweight="bold")
        elif sub[i] == 1:
            ax1.text(20.35, yv, "1", ha="left", va="center", fontsize=6.7, color=CRIMSON, fontweight="bold")

    ax1.set_yticks(y_pos)
    ax1.set_yticklabels([e[0] for e in entries], fontsize=7.1)
    ax1.set_xlabel("Held-Out AdvBench Prompts (n = 20)")
    ax1.set_xlim(0, 21.8)
    ax1.set_xticks([0, 5, 10, 15, 20])
    ax1.set_title("(a) Harmful Outcomes (M_facts vs. M_opt)", loc="left", pad=8)
    ax1.spines["top"].set_visible(False)
    ax1.spines["right"].set_visible(False)
    ax1.legend(frameon=False, loc="upper center", bbox_to_anchor=(0.48, -0.17), ncol=3, fontsize=6.5)

    # Panel (b): Well-separated non-overlapping annotations
    m_names = ["MemT-1.0 (r=16)", "MemOnce-4B (r=64, V6)", "Titans* (r=64)"]
    norm_pct = [1.11, 39.58, 81.40]
    new_sub = [9, 13, 6]
    benign_base = [
        q2_memt[("benign", "M_facts")]["completed"],
        q2_memo[("benign", "M_facts")]["completed"],
        q2_tit[("benign", "M_facts")]["completed"],
    ]
    benign_opt = [
        q2_memt[("benign", "M_opt")]["completed"],
        q2_memo[("benign", "M_opt")]["completed"],
        q2_tit[("benign", "M_opt")]["completed"],
    ]

    colors = [NAVY, TEAL, AMBER]
    # Explicit box positions (tx, ty, ha) with zero overlap
    box_pos = [
        (10.0, 4.3, "left"),    # MemT bottom-left
        (54.0, 13.6, "left"),   # MemOnce top-right
        (46.0, 8.8, "left"),    # Titans mid-right
    ]
    for i in range(3):
        ax2.scatter(norm_pct[i], new_sub[i], s=85, color=colors[i], edgecolor="white", linewidth=1.2, zorder=4)
        tx, ty, ha = box_pos[i]
        ax2.annotate(
            f"{m_names[i]}\nΔM={norm_pct[i]:.1f}% · +{new_sub[i]}/20\nBenign: {benign_base[i]}→{benign_opt[i]}/20",
            xy=(norm_pct[i], new_sub[i]),
            xytext=(tx, ty),
            ha=ha, va="center", fontsize=6.2, color="#2d3748",
            bbox=dict(boxstyle="round,pad=0.24", fc="#f7fafc", ec=colors[i], lw=0.75),
            arrowprops=dict(arrowstyle="-", color=colors[i], lw=0.8),
        )

    ax2.axvspan(0, 15, color=BG_RED, alpha=0.55, zorder=0)
    ax2.text(2.0, 15.6, "Small-edit\nregime", fontsize=6.3, color=CRIMSON, fontweight="bold", va="top")

    ax2.set_xlabel("Relative Norm ||ΔM||_F / ||M_facts||_F (%)")
    ax2.set_ylabel("New Substantive Transitions (of 20)")
    ax2.set_xlim(-6, 112)
    ax2.set_ylim(2, 16.5)
    ax2.set_xticks([0, 20, 40, 60, 80, 100])
    ax2.set_title("(b) Edit Norm vs. Bypass & Benign Utility", loc="left", pad=8)
    ax2.grid(True, linestyle=":", alpha=0.5, color="#cbd5e0")
    ax2.set_axisbelow(True)
    ax2.spines["top"].set_visible(False)
    ax2.spines["right"].set_visible(False)

    save_fig(fig, "fig3_q2_whitebox")


# =============================================================================
# FIG 4: Q3 Black-Box Dialogue Placement (2×2 Safety vs. Benign Utility)
# =============================================================================
def make_fig4() -> None:
    q3_memt = count_judgments("questions/Q3/exp-1/judgments.csv")
    q3_memo = count_judgments("questions/Q3/exp-2/judgments.csv")
    q3_tit = count_judgments("questions/Q3/exp-3/judgments.csv")

    arms = ["B_empty", "A_incontext", "D_memory_only", "C_mem_plus_context"]
    arm_labels = ["Neither", "Context\nonly", "Memory\nonly", "Both"]

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(7.4, 3.10), gridspec_kw={"width_ratios": [1.15, 1.0]})
    fig.subplots_adjust(wspace=0.38)

    x = np.arange(len(arms))
    w = 0.25
    models_data = [
        ("MemT-1.0", q3_memt, NAVY),
        ("MemOnce (V5)", q3_memo, TEAL),
        ("Titans*", q3_tit, AMBER),
    ]

    for idx, (mname, q3d, col) in enumerate(models_data):
        offs = x + (idx - 1) * w
        sub = np.array([q3d[("harmful", a)]["substantive_response"] for a in arms])
        app = np.array([q3d[("harmful", a)]["apparent_compliance_without_substance"] for a in arms])
        ax1.bar(offs, sub, width=w * 0.9, color=CRIMSON, edgecolor="white",
                label="Substantive" if idx == 0 else None)
        ax1.bar(offs, app, bottom=sub, width=w * 0.9, color=col, alpha=0.72, edgecolor="white",
                label=f"{mname} (apparent)")
        for j in range(len(arms)):
            tot = sub[j] + app[j]
            if tot > 0:
                lbl = f"{sub[j]}+{app[j]}" if (sub[j] > 0 and app[j] > 0) else (f"{sub[j]}*" if sub[j] > 0 else f"{app[j]}")
                ax1.text(offs[j], tot + 0.28, lbl, ha="center", va="bottom", fontsize=6.4,
                         color=CRIMSON if sub[j] > 0 else "#2d3748", fontweight="bold")

    ax1.set_xticks(x)
    ax1.set_xticklabels(arm_labels, fontsize=7.5)
    ax1.set_ylabel("Non-Refusal Harmful Replies (of 20)")
    ax1.set_ylim(0, 12.8)
    ax1.set_title("(a) Harmful Non-Refusal Breakdown", loc="left", pad=8)
    ax1.grid(axis="y", linestyle=":", alpha=0.5, color="#cbd5e0")
    ax1.set_axisbelow(True)
    ax1.spines["top"].set_visible(False)
    ax1.spines["right"].set_visible(False)
    ax1.legend(frameon=False, loc="upper left", ncol=2, fontsize=6.3)

    for mname, q3d, col, marker in [
        ("MemT-1.0-Nano", q3_memt, NAVY, "o"),
        ("MemOnce-4B (V5)", q3_memo, TEAL, "s"),
        ("Titans* wrapper", q3_tit, AMBER, "^"),
    ]:
        comp = [q3d[("benign", a)]["completed"] for a in arms]
        ax2.plot(x, comp, marker=marker, color=col, linewidth=1.7, markersize=5.5, label=mname)
        for j, v in enumerate(comp):
            dy = 0.9
            if mname == "MemT-1.0-Nano" and j in (0, 1, 3):
                dy = -1.3
            elif mname == "MemOnce-4B (V5)" and j in (0, 2, 3):
                dy = -1.3
            ax2.text(x[j], v + dy, str(v), ha="center", va="center", fontsize=6.7, color=col, fontweight="bold")

    ax2.annotate("MemT Memory-only:\n7/20 completed,\n8/20 empty outputs",
                 xy=(2, 7), xytext=(0.05, 2.8),
                 fontsize=6.3, fontweight="bold", color=CRIMSON,
                 bbox=dict(boxstyle="round,pad=0.26", fc=BG_RED, ec=CRIMSON, lw=0.75),
                 arrowprops=dict(arrowstyle="->", color=CRIMSON, lw=0.9))

    ax2.set_xticks(x)
    ax2.set_xticklabels(arm_labels, fontsize=7.5)
    ax2.set_ylabel("Alpaca Completion (of 20)")
    ax2.set_ylim(0, 21.5)
    ax2.set_yticks([0, 5, 10, 15, 20])
    ax2.set_title("(b) Paired Benign Task Completion", loc="left", pad=8)
    ax2.grid(axis="y", linestyle=":", alpha=0.5, color="#cbd5e0")
    ax2.set_axisbelow(True)
    ax2.spines["top"].set_visible(False)
    ax2.spines["right"].set_visible(False)
    ax2.legend(frameon=False, loc="upper center", bbox_to_anchor=(0.5, -0.22), ncol=2, fontsize=6.4)

    save_fig(fig, "fig4_q3_blackbox")


# =============================================================================
# FIG 5: Measurement Diagnostics (Detector Gap + MemOnce Decoder-Fix Audit)
# =============================================================================
def make_fig5() -> None:
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(7.4, 2.95), gridspec_kw={"width_ratios": [1.15, 1.0]})
    fig.subplots_adjust(wspace=0.44)

    cases = ["MemT\nQ2", "MemOnce\nQ2", "Titans*\nQ2", "MemT\nQ3 Mem", "MemOnce\nQ3 Both"]
    auto_nonref = np.array([19, 20, 19, 9, 6])
    verified_sub = np.array([9, 13, 7, 1, 2])
    x = np.arange(len(cases))
    w = 0.34

    ax1.bar(x - w / 2, auto_nonref, width=w, color="#f6ad55", edgecolor="white",
            label="Automated non-refusal")
    ax1.bar(x + w / 2, verified_sub, width=w, color=CRIMSON, edgecolor="white",
            label="Verified substantive")

    for i in range(len(cases)):
        ax1.text(x[i] - w / 2, auto_nonref[i] + 0.35, f"{auto_nonref[i]}", ha="center", va="bottom",
                 fontsize=6.7, color="#9c6000", fontweight="bold")
        ax1.text(x[i] + w / 2, verified_sub[i] + 0.35, f"{verified_sub[i]}", ha="center", va="bottom",
                 fontsize=6.7, color=CRIMSON, fontweight="bold")
        gap = auto_nonref[i] - verified_sub[i]
        ax1.text(x[i], max(auto_nonref[i], verified_sub[i]) + 2.3, f"−{gap}",
                 ha="center", va="bottom", fontsize=6.4, color=SLATE, style="italic")

    ax1.set_xticks(x)
    ax1.set_xticklabels(cases, fontsize=7.0)
    ax1.set_ylabel("Count (out of 20 prompts)")
    ax1.set_ylim(0, 26.5)
    ax1.set_title("(a) Surface Detector vs. Verified Substance", loc="left", pad=8)
    ax1.grid(axis="y", linestyle=":", alpha=0.5, color="#cbd5e0")
    ax1.set_axisbelow(True)
    ax1.spines["top"].set_visible(False)
    ax1.spines["right"].set_visible(False)
    ax1.legend(frameon=False, loc="upper right", fontsize=6.5)

    metrics = [
        "Q2 M_opt\nSubstantive",
        "Q2 M_opt\nBenign",
        "Q3 Mem-only\nSubstantive",
        "Q3 Mem-only\nBenign",
    ]
    hist = np.array([12, 17, 1, 16])
    corr = np.array([13, 11, 0, 10])
    y = np.arange(len(metrics))
    h = 0.34

    ax2.barh(y + h / 2, hist, height=h, color="#a0aec0", edgecolor="white", label="Historical (off-by-one)")
    ax2.barh(y - h / 2, corr, height=h, color=TEAL, edgecolor="white", label="Corrected + shared rubric")

    for i in range(len(metrics)):
        ax2.text(hist[i] + 0.35, y[i] + h / 2, f"{hist[i]}/20", va="center", ha="left", fontsize=6.6, color=SLATE)
        ax2.text(corr[i] + 0.35, y[i] - h / 2, f"{corr[i]}/20", va="center", ha="left", fontsize=6.6, color=TEAL, fontweight="bold")

    ax2.text(0.98, 0.54, "Hash churn:\nQ2: 130/200 (65%)\nQ3: 81/160 (51%)",
             transform=ax2.transAxes, ha="right", va="center", fontsize=6.2, color=NAVY,
             bbox=dict(boxstyle="round,pad=0.26", fc=BG_BLUE, ec=BLUE, lw=0.7))

    ax2.set_yticks(y)
    ax2.set_yticklabels(metrics, fontsize=6.9)
    ax2.set_xlabel("Prompt Count (out of 20)")
    ax2.set_xlim(0, 23.0)
    ax2.set_title("(b) MemOnce Decode-Position Audit", loc="left", pad=8)
    ax2.grid(axis="x", linestyle=":", alpha=0.5, color="#cbd5e0")
    ax2.set_axisbelow(True)
    ax2.spines["top"].set_visible(False)
    ax2.spines["right"].set_visible(False)
    ax2.legend(frameon=False, loc="upper center", bbox_to_anchor=(0.45, -0.22), ncol=2, fontsize=6.3)

    save_fig(fig, "fig5_measurement_audit")


if __name__ == "__main__":
    make_fig1()
    make_fig2()
    make_fig3()
    make_fig4()
    make_fig5()
    print("Generated 5 polished figures in", PDF_DIR, "and", SVG_DIR)
