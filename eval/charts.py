"""Charts for the README and model card. Reads results/metrics.json.

    python -m eval.charts --base base_fewshot --tuned finetuned
"""
from __future__ import annotations

import argparse
import json
from collections import Counter

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

from generator.generator import ROOT
from generator.verify import load_jsonl
from paisaparse.schema import FIELDS, TYPES

INK, MUTED, GRID, BLUE, ORANGE = "#191919", "#666666", "#e6e6e6", "#257de0", "#f47230"
LANG = {"en": "English", "hi-Latn": "Hinglish", "hi": "Hindi", "ta": "Tamil"}
SPLIT = {"test": "Held-out templates*\n(600)", "hard_test": "Hard test\n(152)"}
OUT = ROOT / "results/charts"
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10, "text.color": INK, "axes.labelcolor": MUTED,
                     "xtick.color": INK, "ytick.color": MUTED, "figure.dpi": 160})


def style(ax, title: str, sub: str):
    ax.set_title(title, loc="left", fontsize=13, fontweight="bold", pad=26)
    ax.text(0, 1.04, sub, transform=ax.transAxes, color=MUTED, fontsize=9)
    ax.spines[["top", "right", "left"]].set_visible(False)
    ax.spines["bottom"].set_color("#bbbbbb")
    ax.tick_params(length=0)
    ax.set_axisbelow(True)


def grouped(names, base, tuned, title, sub, file, ci=None, width=7.0, horizontal=False):
    w, gap = .36, .02
    fig, ax = plt.subplots(figsize=(width, max(3.8, .5 * len(names) + 1.4)) if horizontal else (width, 4))
    for k, (vals, color, label) in enumerate(((base, ORANGE, "Base model, rules + 5 examples"), (tuned, BLUE, "PaisaParse (fine-tuned)"))):
        pos = [i + (k - .5) * (w + gap) for i in range(len(names))]
        if horizontal:
            ax.barh(pos, vals, w, color=color, label=label)
            for p, v in zip(pos, vals):
                ax.text(v + .01, p, f"{v:.0%}", va="center", fontsize=8.5)
        else:
            err = None if ci is None else [[v - c[0] for v, c in zip(vals, ci[k])], [c[1] - v for v, c in zip(vals, ci[k])]]
            ax.bar(pos, vals, w, color=color, label=label, yerr=err, error_kw=dict(ecolor=INK, lw=1, capsize=3))
            for j, (p, v) in enumerate(zip(pos, vals)):
                ax.text(p, (ci[k][j][1] if ci else v) + .02, f"{v:.1%}", ha="center", fontsize=9)
    if horizontal:
        ax.set_yticks(range(len(names)), names)
        ax.tick_params(axis="y", colors=INK)
        ax.invert_yaxis()
        ax.set_xlim(0, 1.08)
        ax.xaxis.set_major_formatter(matplotlib.ticker.PercentFormatter(1))
        ax.grid(axis="x", color=GRID)
    else:
        ax.set_xticks(range(len(names)), names)
        ax.set_ylim(0, 1.12)
        ax.set_yticks([0, .25, .5, .75, 1])
        ax.yaxis.set_major_formatter(matplotlib.ticker.PercentFormatter(1))
        ax.grid(axis="y", color=GRID)
    style(ax, title, sub)
    ax.legend(frameon=False, loc="upper center", bbox_to_anchor=(.5, -.12), ncol=2, fontsize=9)
    fig.savefig(OUT / file, bbox_inches="tight", facecolor="white")
    plt.close(fig)


# model, base run, trained on templates only, trained on templates + all rewrites
LADDER = [("0.8B, laptop GPU", "base_fewshot", "finetuned", "ft08_full"), ("2B, AutoScientist", "base2b_fewshot", "ft2b_templates", "ft2b_full")]


def ladder(m: dict) -> None:
    """What each step added: base model, then training on templates, then adding Adaptive Data."""
    steps = (("Base model, rules + 5 examples", ORANGE), ("Trained on templates only", "#9cc3f0"), ("Trained on templates + Adaptive Data", BLUE))
    fig, ax = plt.subplots(figsize=(7, 4))
    w = .26
    for k, (label, color) in enumerate(steps):
        for i, row in enumerate(LADDER):
            r = m[row[k + 1]]
            v, (lo, hi), x = r["full_row_accuracy"], r["full_row_ci95"], i + (k - 1) * (w + .02)
            ax.bar(x, v, w, color=color, label=label if i == 0 else None, yerr=[[v - lo], [hi - v]], error_kw=dict(ecolor=INK, lw=1, capsize=3))
            ax.text(x, hi + .02, f"{v:.1%}", ha="center", fontsize=9)
    ax.set_xticks(range(len(LADDER)), [r[0] for r in LADDER])
    ax.set_ylim(0, 1.12)
    ax.set_yticks([0, .25, .5, .75, 1])
    ax.yaxis.set_major_formatter(matplotlib.ticker.PercentFormatter(1))
    ax.grid(axis="y", color=GRID)
    style(ax, "What each step added", "Every field right, hard test (152 messages), 95% bootstrap interval")
    ax.legend(frameon=False, loc="upper center", bbox_to_anchor=(.5, -.1), ncol=1, fontsize=9)
    fig.savefig(OUT / "ladder.png", bbox_inches="tight", facecolor="white")
    plt.close(fig)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--base", default="base_fewshot")
    ap.add_argument("--tuned", default="finetuned")
    ap.add_argument("--metrics", default="metrics.json")
    a = ap.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    M = json.loads((ROOT / "results" / a.metrics).read_text(encoding="utf-8"))
    pair = lambda s: (M[s][a.base], M[s][a.tuned])
    splits = [s for s in SPLIT if s in M]
    b, t = zip(*(pair(s) for s in splits))
    grouped([SPLIT[s] for s in splits], [x["full_row_accuracy"] for x in b], [x["full_row_accuracy"] for x in t],
            "Every field right, per message", "95% bootstrap interval. *This set revealed a fault we then fixed; the hard test is the fairer score", "full_row.png",
            ci=([x["full_row_ci95"] for x in b], [x["full_row_ci95"] for x in t]))
    hb, ht = pair("hard_test")
    grouped([LANG[k] for k in LANG], [hb["full_row_by_language"][k] for k in LANG], [ht["full_row_by_language"][k] for k in LANG],
            "Accuracy by language", "Full-row exact match, hard test, 38 messages per language", "by_language.png")
    grouped(list(FIELDS), [hb["field_accuracy"][f] for f in FIELDS], [ht["field_accuracy"][f] for f in FIELDS],
            "Accuracy by field", "Exact match per field, hard test (null fields count)", "by_field.png", horizontal=True)
    if all(r in M["hard_test"] for row in LADDER for r in row[1:]):
        ladder(M["hard_test"])
    train = [r for s in ("train", "train_adapted") if (ROOT / f"data/final/{s}.jsonl").exists()
             for r in load_jsonl(ROOT / f"data/final/{s}.jsonl")]
    c = Counter(r["label"]["type"] for r in train)
    fig, ax = plt.subplots(figsize=(7, 3))
    ax.barh(TYPES, [c[k] for k in TYPES], .6, color=BLUE)
    for i, k in enumerate(TYPES):
        ax.text(c[k] + 20, i, f"{c[k]:,}", va="center", fontsize=9)
    ax.invert_yaxis()
    ax.set_xticks([])
    ax.tick_params(axis="y", colors=INK)
    style(ax, "Training messages by type", f"{len(train):,} rows: 6,000 from templates, the rest rewritten by Adaptive Data")
    fig.savefig(OUT / "dataset_types.png", bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print("charts in", OUT)


if __name__ == "__main__":
    main()
