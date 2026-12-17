"""Score saved predictions and compare runs against the first one.

    python -m eval.evaluate --runs base_fewshot finetuned --splits test hard_test
"""
from __future__ import annotations

import argparse
import json
import random
from collections import defaultdict

from statsmodels.stats.contingency_tables import mcnemar

from generator.generator import ROOT
from generator.verify import load_jsonl
from paisaparse.schema import FIELDS, field_equal, validate


def row_hits(label: dict, pred: dict | None) -> dict[str, bool]:
    """Per-field correctness. A missing key counts as wrong, even when the gold value is null."""
    return {f: pred is not None and f in pred and field_equal(f, label[f], pred[f]) for f in FIELDS}


def ci95(flags: list[bool], n: int = 2000) -> list[float]:
    r = random.Random(0)
    k = len(flags)
    means = sorted(sum(r.choices(flags, k=k)) / k for _ in range(n))
    return [round(means[int(.025 * n)], 4), round(means[int(.975 * n) - 1], 4)]


def mean(xs) -> float | None:
    xs = list(xs)
    return round(sum(xs) / len(xs), 4) if xs else None


def is_scam(pred: dict | None) -> bool:
    return bool(pred) and (str(pred.get("scam_flag")).lower() == "true" or pred.get("type") == "scam")


def score(rows: list[dict], preds: dict[str, dict]) -> tuple[dict, list[bool]]:
    hits = [row_hits(r["label"], preds[r["id"]]["pred"]) for r in rows]
    full = [all(h.values()) for h in hits]
    by_lang, by_type = defaultdict(list), defaultdict(list)
    for r, ok in zip(rows, full):
        by_lang[r["lang"]].append(ok)
        by_type[r["label"]["type"]].append(ok)
    flags = [(r["label"]["scam_flag"], is_scam(preds[r["id"]]["pred"])) for r in rows]
    tp, fp, fn = (sum(g == a and p == b for g, p in flags) for a, b in ((True, True), (False, True), (True, False)))
    hallucinated = [bool(p) and p.get(f) not in (None, "", "null", "None")
                    for r in rows for p in [preds[r["id"]]["pred"]] for f in FIELDS
                    if f != "scam_flag" and r["label"][f] is None]
    m = {
        "rows": len(rows),
        "full_row_accuracy": mean(full), "full_row_ci95": ci95(full),
        "mean_field_accuracy": mean(v for h in hits for v in h.values()),
        "field_accuracy": {f: mean(h[f] for h in hits) for f in FIELDS},
        "field_accuracy_when_present": {f: mean(h[f] for r, h in zip(rows, hits) if r["label"][f] is not None) for f in FIELDS},
        "null_field_hallucination_rate": mean(hallucinated),
        "invalid_json_rate": mean(preds[r["id"]]["pred"] is None for r in rows),
        "schema_violation_rate": mean(bool(validate(preds[r["id"]]["pred"])) for r in rows),
        "full_row_by_language": {k: mean(v) for k, v in sorted(by_lang.items())},
        "full_row_by_type": {k: mean(v) for k, v in sorted(by_type.items())},
        "scam_precision": round(tp / (tp + fp), 4) if tp + fp else None,
        "scam_recall": round(tp / (tp + fn), 4) if tp + fn else None,
    }
    return m, full


def compare(a: list[bool], b: list[bool]) -> dict:
    """Exact McNemar test on paired full-row correctness."""
    only_a = sum(x and not y for x, y in zip(a, b))
    only_b = sum(y and not x for x, y in zip(a, b))
    both = sum(x and y for x, y in zip(a, b))
    res = mcnemar([[both, only_a], [only_b, len(a) - both - only_a - only_b]], exact=True)
    return {"first_only_correct": only_a, "second_only_correct": only_b, "both_correct": both, "mcnemar_exact_p": float(res.pvalue)}


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--runs", nargs="+", required=True, help="first run is the baseline")
    ap.add_argument("--splits", nargs="+", default=["test", "hard_test"])
    ap.add_argument("--out", default="metrics.json")
    a = ap.parse_args()
    report: dict = {}
    for split in a.splits:
        rows = load_jsonl(ROOT / f"data/final/{split}.jsonl")
        report[split], full = {}, {}
        for run in a.runs:
            preds = {p["id"]: p for p in load_jsonl(ROOT / f"results/preds/{run}.{split}.jsonl")}
            report[split][run], full[run] = score(rows, preds)
            m = report[split][run]
            print(f"{split:10} {run:22} full={m['full_row_accuracy']:.3f} {m['full_row_ci95']} field={m['mean_field_accuracy']:.3f} "
                  f"badjson={m['invalid_json_rate']:.3f} scamP/R={m['scam_precision']}/{m['scam_recall']} {m['full_row_by_language']}")
        report[split]["vs_" + a.runs[0]] = {r: compare(full[a.runs[0]], full[r]) for r in a.runs[1:]}
    (ROOT / "results" / a.out).write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")


if __name__ == "__main__":
    main()
