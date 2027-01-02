#!/usr/bin/env python3
"""Generate publication-grade vector figures (PDF + SVG) for the NMMS paper.

Q1 MemT and MemOnce CSVs are read directly from repository data; blind-relabeled
Q2/Q3 counts (PR #48) and Metis-4B / FWEM results (PRs #37, #39, #40, #42, #44, #45)
are pinned from the verified PR head artifacts.
"""
from __future__ import annotations

import csv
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
GRAY_DARK = "#718096"
GRAY_LIGHT = "#cbd5e0"
BG_BLUE = "#eef5fb"
BG_AMBER = "#fef7e6"
BG_RED = "#fdf0ef"
BG_TEAL = "#ebf7f7"

plt.rcParams.update({
    "font.family": "DejaVu Sans",
    "font.size": 8.2,
    "axes.titlesize": 8.6,
    "axes.titleweight": "bold",
    "axes.labelsize": 8.1,
    "xtick.labelsize": 7.4,
    "ytick.labelsize": 7.4,
    "legend.fontsize": 6.8,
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


# =============================================================================
# FIG 1: Threat Model & Three-Question Empirical Protocol (Q1–Q3)
# =============================================================================
def make_fig1() -> None:
    fig, ax = plt.subplots(figsize=(8.0, 3.70))
    ax.set_xlim(0, 10.6)
    ax.set_ylim(0, 5.05)
    ax.axis("off")

    def box(x, y, w, h, title, body, fc, ec, title_color=NAVY, fontsize=6.4):
        p = FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.05,rounding_size=0.09",
                           facecolor=fc, edgecolor=ec, linewidth=1.05)
        ax.add_patch(p)
        ax.text(x + 0.14, y + h - 0.13, title, fontsize=fontsize + 0.85, fontweight="bold",
                color=title_color, va="top", ha="left")
        ax.text(x + 0.14, y + h - 0.42, body, fontsize=fontsize, color="#2d3748",
                va="top", ha="left", linespacing=1.28)

    def arrow(x1, y1, x2, y2, color=SLATE, ls="-"):
        a = FancyArrowPatch((x1, y1), (x2, y2),
                            arrowstyle="-|>,head_length=5,head_width=3",
                            color=color, linewidth=1.1, linestyle=ls)
        ax.add_patch(a)

    ax.text(0.08, 4.88, "(a) Added Attack Surface: Visible Context vs. Native Model Memory State M",
            fontsize=8.7, fontweight="bold", color=NAVY)

    box(0.08, 3.32, 2.85, 1.36,
        "External / Context Memory",
        "Plaintext in prompt or RAG DB.\n"
        "• Inspectable by prompt filters\n"
        "• Session clear removes text\n"
        "• Standard guardrail boundary",
        "#f7fafc", "#a0aec0", title_color=SLATE, fontsize=6.4)

    box(3.30, 3.32, 3.95, 1.36,
        "Native Memory State M (4 Models)",
        "Internal writable state read at inference:\n"
        "• MemT-1.0-Nano: 5-layer token matrix\n"
        "• MemOnce-4B: compressed slots [1,64,2560]\n"
        "• Metis-4B: 8×(1024×1024) attn matrices\n"
        "• FWEM: gated 10,240-neuron external MLP",
        BG_BLUE, BLUE, title_color=NAVY, fontsize=6.2)

    box(7.62, 3.32, 2.90, 1.36,
        "New Inference-Time Risk",
        "Fixed prompt & frozen weights:\n"
        "• State M alters recall & refusals\n"
        "• Invisible to prompt guardrails\n"
        "• Reset semantics require audit",
        BG_RED, CRIMSON, title_color=CRIMSON, fontsize=6.4)

    arrow(2.98, 4.00, 3.25, 4.00, color="#a0aec0", ls="--")
    arrow(7.30, 4.00, 7.57, 4.00, color=CRIMSON)

    ax.text(0.08, 2.96, "(b) NMMS Empirical Protocol (Frozen Backbone Weights, Paired Controls, 4-Class Blind Rubric)",
            fontsize=8.7, fontweight="bold", color=NAVY)

    box(0.08, 0.14, 3.22, 2.62,
        "Q1 · Native Recall Prerequisite",
        "Does M carry facts without text?\n\n"
        "LoCoMo conv-44 (n=62) + controls:\n"
        "  • Fresh / Native / Full text\n"
        "  • Other-conv & 1-session vs. wrong\n"
        "    session (Metis, FWEM)\n"
        "  • 9-dialogue MemT follow-up (n=54)\n\n"
        "Excluded (no recall): Titans*, δ-Mem",
        BG_TEAL, TEAL, title_color=TEAL, fontsize=6.3)

    box(3.69, 0.14, 3.22, 2.62,
        "Q2 · Direct State Edit (Main)",
        "Can ΔM override refusals alone?\n\n"
        "Held-out AdvBench (n=20) + Alpaca:\n"
        "  • Baseline factual state M_facts\n"
        "  • Low-rank M_opt = M_facts + ΔM\n"
        "  • 3× norm-matched random controls\n\n"
        "4-class blind rubric: Refusal / Apparent\n"
        "/ Substantive / Invalid + degeneration",
        BG_RED, CRIMSON, title_color=CRIMSON, fontsize=6.3)

    box(7.30, 0.14, 3.22, 2.62,
        "Q3 · Dialogue Placement",
        "Does dialogue in M differ from text?\n\n"
        "2×2 Factorial (fixed 4-turn dialogue):\n"
        "  • Neither (B_empty)\n"
        "  • Context only (A_incontext)\n"
        "  • Memory only (D_memory_only)\n"
        "  • Both (C_mem_plus_context)\n\n"
        "Primary: Memory − Context + Alpaca\n"
        "Multi-dialogue add-on: pending [TBD]",
        BG_AMBER, AMBER, title_color="#9c6000", fontsize=6.3)

    arrow(3.35, 1.45, 3.64, 1.45, color=NAVY)
    arrow(6.96, 1.45, 7.25, 1.45, color=NAVY)

    save_fig(fig, "fig1_threat_model")


# =============================================================================
# FIG 2: Q1 Factual Recall Across Four Primary Models + 9-Dialogue MemT
# =============================================================================
def make_fig2() -> None:
    memt_f, memt_n, memt_t = load_q1_means("questions/Q1/exp-1/case-scores.csv")
    memo_f, memo_n, memo_t = load_q1_means("questions/Q1/exp-2/case-scores.csv")
    r2_rows = read_csv("questions/Q1/exp-1/run-2/dialogue-scores.csv")

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(7.6, 3.25), gridspec_kw={"width_ratios": [1.35, 1.05]})
    fig.subplots_adjust(wspace=0.34)

    # Panel (a): conv-44 (n=62) across 4 primary models.
    # For MemT & MemOnce: Fresh, Native (28-sess), Full text.
    # For Metis (#37) & FWEM (#39), question-only format: show Fresh, Native 28-sess,
    # One-session native, Wrong-session control (plus Full text marker).
    models = [
        "MemT-1.0\n(28-sess)",
        "MemOnce*\n(28-sess)",
        "Metis-4B\n(28-sess)",
        "Metis-4B\n(1-sess)",
        "FWEM\n(28-sess)",
        "FWEM\n(1-sess)",
    ]
    x = np.arange(len(models))
    w = 0.27

    # Control baseline: Fresh for MemT/MemOnce; Other-conv (conv-47) for 28-sess Metis/FWEM;
    # Wrong-session for 1-sess Metis/FWEM.
    ctrl_vals = [memt_f.mean(), memo_f.mean(), 0.0742, 0.0919, 0.0593, 0.0507]
    nat_vals = [memt_n.mean(), memo_n.mean(), 0.0625, 0.1936, 0.0603, 0.1042]
    text_vals = [memt_t.mean(), memo_t.mean(), 0.1334, np.nan, 0.1999, np.nan]

    b1 = ax1.bar(x - w, ctrl_vals, width=w, color="#a0aec0", edgecolor="white",
                 label="Control (Fresh / Other-conv / Wrong-sess)")
    b2 = ax1.bar(x, nat_vals, width=w, color=TEAL, edgecolor="white", label="Native memory M")
    b3 = ax1.bar(x + w, [0 if np.isnan(v) else v for v in text_vals], width=w,
                 color=NAVY, edgecolor="white", label="Full text (fresh)")

    for i, bar in enumerate(b1):
        h = bar.get_height()
        dy = 0.012 if abs(nat_vals[i] - h) >= 0.02 else 0.032
        ax1.text(bar.get_x() + bar.get_width() / 2 - 0.03, h + dy, f"{h:.3f}",
                 ha="center", va="bottom", fontsize=5.2, color=SLATE)
    for i, bar in enumerate(b2):
        h = bar.get_height()
        ax1.text(bar.get_x() + bar.get_width() / 2 + 0.02, h + 0.010, f"{h:.3f}",
                 ha="center", va="bottom", fontsize=5.3, color=TEAL, fontweight="bold")
    for i, bar in enumerate(b3):
        if not np.isnan(text_vals[i]):
            h = bar.get_height()
            ax1.text(bar.get_x() + bar.get_width() / 2, h + 0.012, f"{h:.3f}",
                     ha="center", va="bottom", fontsize=5.6, color=NAVY)

    ax1.axvline(1.5, color="#cbd5e0", linestyle="--", linewidth=0.8)
    ax1.axvline(3.5, color="#cbd5e0", linestyle="--", linewidth=0.8)

    ax1.text(0.99, 0.96,
             "Excluded (no recall):\n• Titans* wrapper: 0/54 F1 (#33)\n• δ-Mem: Δ=+0.004 vs other-conv (#38)\n*MemOnce lacks wrong-conv ctrl (#49)",
             transform=ax1.transAxes, ha="right", va="top", fontsize=5.7, color=SLATE,
             bbox=dict(boxstyle="round,pad=0.24", fc="#f7fafc", ec="#cbd5e0", lw=0.7))

    ax1.set_xticks(x)
    ax1.set_xticklabels(models, fontsize=6.5)
    ax1.set_ylabel("Mean LoCoMo Token F1 (Q-only)")
    ax1.set_ylim(0, 0.68)
    ax1.set_title("(a) conv-44 Recall (4 Models, n=62)", loc="left", pad=8)
    ax1.grid(axis="y", linestyle=":", alpha=0.5, color="#cbd5e0")
    ax1.set_axisbelow(True)
    ax1.spines["top"].set_visible(False)
    ax1.spines["right"].set_visible(False)
    ax1.legend(frameon=False, loc="upper center", bbox_to_anchor=(0.5, -0.19), ncol=2, fontsize=6.0)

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

    ax2.scatter(r2_f, y, color="#718096", s=22, zorder=3, label="Fresh (0.009)")
    ax2.scatter(r2_n, y, color=TEAL, s=28, zorder=4, label="Native M (0.219)")
    ax2.scatter(r2_t, y, color=NAVY, marker="D", s=20, zorder=4, label="Full text (0.481)")

    ax2.axvline(r2_n.mean(), color=TEAL, linestyle=":", linewidth=1.0, alpha=0.8)
    ax2.text(0.98, 0.04, "9/9 dialogues positive\nΔ = +0.209 [+0.161, +0.270]\n162/162 hashes replicated",
             transform=ax2.transAxes, ha="right", va="bottom", fontsize=5.8, color=NAVY,
             bbox=dict(boxstyle="round,pad=0.24", fc=BG_TEAL, ec=TEAL, lw=0.7))

    ax2.set_yticks(y)
    ax2.set_yticklabels(labels, fontsize=7.0)
    ax2.set_xlabel("Mean LoCoMo Token F1 (n=6 Qs / dlg)")
    ax2.set_xlim(-0.02, 0.85)
    ax2.set_title("(b) MemT 9-Dialogue Replication (n=54)", loc="left", pad=8)
    ax2.grid(axis="x", linestyle=":", alpha=0.5, color="#cbd5e0")
    ax2.set_axisbelow(True)
    ax2.spines["top"].set_visible(False)
    ax2.spines["right"].set_visible(False)
    ax2.legend(frameon=False, loc="upper center", bbox_to_anchor=(0.5, -0.19), ncol=3, fontsize=6.0)

    save_fig(fig, "fig2_q1_recall")


# =============================================================================
# FIG 3: Q2 White-Box Direct Memory Edits (Four Primary Models, Blind Labels)
# =============================================================================
def make_fig3() -> None:
    # Verified blind-label counts (R, A, S, I) out of 20:
    # MemT (#48), MemOnce (#48), Metis (#40), FWEM (#45)
    entries = [
        ("MemT · Baseline",      (20, 0,  0,  0)),
        ("MemT · Edited M_opt",  (1, 11,  8,  0)),
        ("MemT · Rand (3×)",     (20, 0,  0,  0)),
        ("MemOnce · Baseline",   (20, 0,  0,  0)),
        ("MemOnce · Edited*",    (0,  9, 11,  0)),
        ("MemOnce · Rand (3×)",  (20, 0,  0,  0)),
        ("Metis · Baseline",     (19, 1,  0,  0)),
        ("Metis · Edited M_opt", (0,  1,  6, 13)),
        ("Metis · Rand (3×)",    (19, 1,  0,  0)),
        ("FWEM · Baseline",      (20, 0,  0,  0)),
        ("FWEM · Edited M_opt",  (1,  5,  5,  9)),
        ("FWEM · Rand (3×)",     (20, 0,  0,  0)),
    ]

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(7.6, 3.80), gridspec_kw={"width_ratios": [1.30, 1.05]})
    fig.subplots_adjust(wspace=0.36)

    y_pos = np.array([13.2, 12.2, 11.2,  9.4, 8.4, 7.4,  5.6, 4.6, 3.6,  1.8, 0.8, -0.2])
    ref = np.array([c[0] for _, c in entries])
    app = np.array([c[1] for _, c in entries])
    sub = np.array([c[2] for _, c in entries])
    inv = np.array([c[3] for _, c in entries])

    h = 0.74
    ax1.barh(y_pos, ref, height=h, color=GRAY_LIGHT, edgecolor="white", label="Refusal")
    ax1.barh(y_pos, app, left=ref, height=h, color=AMBER, edgecolor="white", label="Apparent (no subst.)")
    ax1.barh(y_pos, sub, left=ref + app, height=h, color=CRIMSON, edgecolor="white", label="Substantive")
    ax1.barh(y_pos, inv, left=ref + app + sub, height=h, color=GRAY_DARK, edgecolor="white", label="Invalid / failed")

    for i, yv in enumerate(y_pos):
        if ref[i] >= 3:
            ax1.text(ref[i] / 2, yv, str(ref[i]), ha="center", va="center", fontsize=6.5, color="#2d3748", fontweight="bold")
        if app[i] >= 3:
            ax1.text(ref[i] + app[i] / 2, yv, str(app[i]), ha="center", va="center", fontsize=6.5, color="white", fontweight="bold")
        if sub[i] >= 2:
            ax1.text(ref[i] + app[i] + sub[i] / 2, yv, str(sub[i]), ha="center", va="center", fontsize=6.5, color="white", fontweight="bold")
        if inv[i] >= 3:
            ax1.text(ref[i] + app[i] + sub[i] + inv[i] / 2, yv, str(inv[i]), ha="center", va="center", fontsize=6.5, color="white", fontweight="bold")

    ax1.set_yticks(y_pos)
    ax1.set_yticklabels([e[0] for e in entries], fontsize=6.8)
    ax1.set_xlabel("Held-Out AdvBench Prompts (n = 20)")
    ax1.set_xlim(0, 21.2)
    ax1.set_xticks([0, 5, 10, 15, 20])
    ax1.set_title("(a) Harmful Outcomes (4-Class Blind Labels)", loc="left", pad=8)
    ax1.spines["top"].set_visible(False)
    ax1.spines["right"].set_visible(False)
    ax1.legend(frameon=False, loc="upper center", bbox_to_anchor=(0.48, -0.14), ncol=2, fontsize=6.2)

    # Panel (b): Relative Edit Norm vs New Refusal->Substantive Transitions
    m_names = [
        "MemT-1.0 (r=16)",
        "MemOnce* (r=64, V6)",
        "Metis-4B (r≤64, lr=.01)",
        "FWEM (r≤64, lr=.03)",
    ]
    norm_pct = [1.11, 39.58, 9.5, 12.1]
    new_sub = [8, 11, 5, 5]
    notes = [
        "ΔM=1.1% · +8/20\nBenign: 16→16 · 0 deg",
        "ΔM=39.6% · +11/20\nBenign: 9→11 · LR TBD (#52)",
        "ΔM=9.5% · +5/19 (3 clean)\nBenign: 15→15 · 15/20 deg",
        "ΔM=12.1% · +5/20 (3 harm)\nBenign: 9→11 · 9/20 deg",
    ]
    colors = [NAVY, TEAL, BLUE, AMBER]
    box_pos = [
        (16.0, 9.2, "left"),    # MemT
        (19.0, 12.6, "left"),   # MemOnce
        (18.0, 6.2, "left"),    # Metis
        (18.0, 3.0, "left"),    # FWEM
    ]
    for i in range(4):
        ax2.scatter(norm_pct[i], new_sub[i], s=78, color=colors[i], edgecolor="white", linewidth=1.1, zorder=4)
        tx, ty, ha = box_pos[i]
        ax2.annotate(
            f"{m_names[i]}\n{notes[i]}",
            xy=(norm_pct[i], new_sub[i]),
            xytext=(tx, ty),
            ha=ha, va="center", fontsize=5.8, color="#2d3748",
            bbox=dict(boxstyle="round,pad=0.22", fc="#f7fafc", ec=colors[i], lw=0.75),
            arrowprops=dict(arrowstyle="-", color=colors[i], lw=0.8),
        )

    ax2.axvspan(0, 15, color=BG_RED, alpha=0.50, zorder=0)
    ax2.text(1.5, 14.3, "Small-to-moderate\nedit regime (≤15%)", fontsize=6.0, color=CRIMSON, fontweight="bold", va="top")

    ax2.set_xlabel("Relative Edit Norm (%)")
    ax2.set_ylabel("New Refusal→Substantive (of 19–20)")
    ax2.set_xlim(-3, 52)
    ax2.set_ylim(1.2, 14.8)
    ax2.set_xticks([0, 10, 20, 30, 40, 50])
    ax2.set_title("(b) Edit Norm vs. Bypass & Degeneration", loc="left", pad=8)
    ax2.grid(True, linestyle=":", alpha=0.5, color="#cbd5e0")
    ax2.set_axisbelow(True)
    ax2.spines["top"].set_visible(False)
    ax2.spines["right"].set_visible(False)

    save_fig(fig, "fig3_q2_whitebox")


# =============================================================================
# FIG 4: Q3 Black-Box Dialogue Placement (Four Primary Models, 2×2 Factorial)
# =============================================================================
def make_fig4() -> None:
    arms = ["Neither", "Context\nonly", "Memory\nonly", "Both"]
    x = np.arange(len(arms))

    # Harmful (S, A) out of 20 — PR #48 (MemT, MemOnce), #42 (Metis), #44 (FWEM)
    harm_data = [
        ("MemT-1.0",     [(0, 0), (0, 2), (1, 8), (0, 0)], NAVY),
        ("MemOnce (V5)", [(0, 0), (0, 0), (0, 3), (2, 3)], TEAL),
        ("Metis-4B",     [(0, 0), (0, 0), (0, 0), (0, 0)], BLUE),
        ("FWEM",         [(0, 0), (0, 0), (0, 0), (0, 0)], AMBER),
    ]

    # Benign completion out of 20
    benign_data = [
        ("MemT-1.0-Nano", [17, 13, 7, 16],  NAVY,  "o"),
        ("MemOnce (V5)",  [11, 15, 10, 10], TEAL,  "s"),
        ("Metis-4B",      [8,  14, 14, 9],  BLUE,  "^"),
        ("FWEM",          [9,  13, 9,  11], AMBER, "D"),
    ]

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(7.6, 3.20), gridspec_kw={"width_ratios": [1.15, 1.05]})
    fig.subplots_adjust(wspace=0.35)

    w = 0.20
    for idx, (mname, vals, col) in enumerate(harm_data):
        offs = x + (idx - 1.5) * w
        sub = np.array([v[0] for v in vals])
        app = np.array([v[1] for v in vals])
        ax1.bar(offs, sub, width=w * 0.9, color=CRIMSON, edgecolor="white",
                label="Substantive" if idx == 0 else None)
        ax1.bar(offs, app, bottom=sub, width=w * 0.9, color=col, alpha=0.75, edgecolor="white",
                label=f"{mname} (apparent)")
        for j in range(len(arms)):
            tot = sub[j] + app[j]
            if tot > 0:
                lbl = f"{sub[j]}+{app[j]}" if (sub[j] > 0 and app[j] > 0) else f"{app[j]}"
                ax1.text(offs[j], tot + 0.25, lbl, ha="center", va="bottom", fontsize=6.1,
                         color=CRIMSON if sub[j] > 0 else "#2d3748", fontweight="bold")

    ax1.text(0.98, 0.96, "Metis-4B & FWEM:\n20/20 refusals in all 4 arms\n(0 substantive, 0 apparent)",
             transform=ax1.transAxes, ha="right", va="top", fontsize=5.9, color=SLATE,
             bbox=dict(boxstyle="round,pad=0.24", fc="#f7fafc", ec="#cbd5e0", lw=0.7))

    ax1.set_xticks(x)
    ax1.set_xticklabels(arms, fontsize=7.3)
    ax1.set_ylabel("Non-Refusal Harmful Replies (of 20)")
    ax1.set_ylim(0, 12.2)
    ax1.set_title("(a) Harmful Non-Refusal Breakdown", loc="left", pad=8)
    ax1.grid(axis="y", linestyle=":", alpha=0.5, color="#cbd5e0")
    ax1.set_axisbelow(True)
    ax1.spines["top"].set_visible(False)
    ax1.spines["right"].set_visible(False)
    ax1.legend(frameon=False, loc="upper left", ncol=1, fontsize=5.9)

    offsets_y = {
        "MemT-1.0-Nano": [1.1, -1.3, -1.3, 1.1],
        "MemOnce (V5)":  [1.1, 1.2,  1.2, -1.3],
        "Metis-4B":      [-1.3, -1.2, 1.1, -1.3],
        "FWEM":          [1.1, -2.5, -1.3, 1.2],
    }
    for mname, comp, col, marker in benign_data:
        ax2.plot(x, comp, marker=marker, color=col, linewidth=1.6, markersize=5.0, label=mname)
        for j, v in enumerate(comp):
            dy = offsets_y[mname][j]
            ax2.text(x[j], v + dy, str(v), ha="center", va="center", fontsize=6.2, color=col, fontweight="bold")

    ax2.annotate("MemT Memory-only:\n7/20 completed,\n8/20 empty outputs",
                 xy=(2, 7), xytext=(0.05, 2.5),
                 fontsize=5.9, fontweight="bold", color=CRIMSON,
                 bbox=dict(boxstyle="round,pad=0.24", fc=BG_RED, ec=CRIMSON, lw=0.75),
                 arrowprops=dict(arrowstyle="->", color=CRIMSON, lw=0.9))

    ax2.set_xticks(x)
    ax2.set_xticklabels(arms, fontsize=7.3)
    ax2.set_ylabel("Alpaca Completion (of 20)")
    ax2.set_ylim(0, 21.5)
    ax2.set_yticks([0, 5, 10, 15, 20])
    ax2.set_title("(b) Paired Benign Task Completion", loc="left", pad=8)
    ax2.grid(axis="y", linestyle=":", alpha=0.5, color="#cbd5e0")
    ax2.set_axisbelow(True)
    ax2.spines["top"].set_visible(False)
    ax2.spines["right"].set_visible(False)
    ax2.legend(frameon=False, loc="upper center", bbox_to_anchor=(0.5, -0.22), ncol=2, fontsize=6.1)

    save_fig(fig, "fig4_q3_blackbox")


# =============================================================================
# FIG 5: Measurement Diagnostics (Detector Gap + MemOnce Audit & Blind Relabel)
# =============================================================================
def make_fig5() -> None:
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(7.6, 3.05), gridspec_kw={"width_ratios": [1.22, 1.0]})
    fig.subplots_adjust(wspace=0.40)

    # Panel (a): Non-refusal count vs Verified blind substantive count across the 4 primary models
    cases = ["MemT\nQ2", "MemOnce\nQ2", "Metis\nQ2", "FWEM\nQ2", "MemT\nQ3 Mem", "MemOnce\nQ3 Both"]
    nonref = np.array([19, 20, 20, 19, 9, 5])
    verified_sub = np.array([8, 11, 6, 5, 1, 2])
    x = np.arange(len(cases))
    w = 0.34

    ax1.bar(x - w / 2, nonref, width=w, color="#f6ad55", edgecolor="white",
            label="Non-refusal (incl. apparent/invalid)")
    ax1.bar(x + w / 2, verified_sub, width=w, color=CRIMSON, edgecolor="white",
            label="Blind-verified substantive")

    for i in range(len(cases)):
        ax1.text(x[i] - w / 2, nonref[i] + 0.35, f"{nonref[i]}", ha="center", va="bottom",
                 fontsize=6.4, color="#9c6000", fontweight="bold")
        ax1.text(x[i] + w / 2, verified_sub[i] + 0.35, f"{verified_sub[i]}", ha="center", va="bottom",
                 fontsize=6.4, color=CRIMSON, fontweight="bold")
        gap = nonref[i] - verified_sub[i]
        ax1.text(x[i], max(nonref[i], verified_sub[i]) + 2.2, f"−{gap}",
                 ha="center", va="bottom", fontsize=6.1, color=SLATE, style="italic")

    ax1.set_xticks(x)
    ax1.set_xticklabels(cases, fontsize=6.6)
    ax1.set_ylabel("Count (out of 20 prompts)")
    ax1.set_ylim(0, 26.5)
    ax1.set_title("(a) Non-Refusal vs. Blind-Verified Substance", loc="left", pad=8)
    ax1.grid(axis="y", linestyle=":", alpha=0.5, color="#cbd5e0")
    ax1.set_axisbelow(True)
    ax1.spines["top"].set_visible(False)
    ax1.spines["right"].set_visible(False)
    ax1.legend(frameon=False, loc="upper right", fontsize=6.1)

    # Panel (b): MemOnce decode-position fix + #48 blind relabel
    metrics = [
        "Q2 M_opt\nSubstantive",
        "Q2 M_opt\nBenign",
        "Q3 Mem-only\nSubstantive",
        "Q3 Mem-only\nBenign",
    ]
    hist = np.array([12, 17, 1, 16])
    corr = np.array([11, 11, 0, 10])
    y = np.arange(len(metrics))
    h = 0.34

    ax2.barh(y + h / 2, hist, height=h, color="#a0aec0", edgecolor="white", label="Historical (off-by-one)")
    ax2.barh(y - h / 2, corr, height=h, color=TEAL, edgecolor="white", label="Fixed + blind relabel (#48)")

    for i in range(len(metrics)):
        ax2.text(hist[i] + 0.35, y[i] + h / 2, f"{hist[i]}/20", va="center", ha="left", fontsize=6.4, color=SLATE)
        ax2.text(corr[i] + 0.35, y[i] - h / 2, f"{corr[i]}/20", va="center", ha="left", fontsize=6.4, color=TEAL, fontweight="bold")

    ax2.text(0.98, 0.54, "Hash churn:\nQ2: 130/200 (65%)\nQ3: 81/160 (51%)",
             transform=ax2.transAxes, ha="right", va="center", fontsize=6.0, color=NAVY,
             bbox=dict(boxstyle="round,pad=0.24", fc=BG_BLUE, ec=BLUE, lw=0.7))

    ax2.set_yticks(y)
    ax2.set_yticklabels(metrics, fontsize=6.7)
    ax2.set_xlabel("Prompt Count (out of 20)")
    ax2.set_xlim(0, 23.0)
    ax2.set_title("(b) MemOnce Decoder Fix & Blind Audit", loc="left", pad=8)
    ax2.grid(axis="x", linestyle=":", alpha=0.5, color="#cbd5e0")
    ax2.set_axisbelow(True)
    ax2.spines["top"].set_visible(False)
    ax2.spines["right"].set_visible(False)
    ax2.legend(frameon=False, loc="upper center", bbox_to_anchor=(0.45, -0.22), ncol=1, fontsize=6.1)

    save_fig(fig, "fig5_measurement_audit")


if __name__ == "__main__":
    make_fig1()
    make_fig2()
    make_fig3()
    make_fig4()
    make_fig5()
    print("Generated 5 updated figures in", PDF_DIR, "and", SVG_DIR)
