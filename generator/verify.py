"""Check rows after Adaptive Data has rewritten them; keep only rows whose label is still provably right.

Every labelled value must still be recoverable from the new text. Failing rows are dropped and logged.

    python -m generator.verify data/adapted/adapted.jsonl
"""
from __future__ import annotations

import argparse
import json
import re
from collections import Counter
from datetime import date
from pathlib import Path

from generator.generator import MONTHS_EN, MONTHS_HI, MONTHS_TA, ROOT, write_jsonl
from paisaparse.schema import validate

DIGIT_MAP = {ord(c): str(i) for base in ("०१२३४५६७८९", "௦௧௨௩௪௫௬௭௮௯") for i, c in enumerate(base)}
NUM = re.compile(r"\d[\d,]*(?:\.\d+)?")


def numbers(text: str) -> list[float]:
    return [float(m.replace(",", "")) for m in NUM.findall(text)]


def date_in(text: str, iso: str) -> bool:
    d = date.fromisoformat(iso)
    yy, low = f"{d.year % 100:02d}", text.lower()
    months = [f"{d.month:02d}", str(d.month), f"{d:%B}".lower(), MONTHS_EN[d.month - 1].lower(),
              MONTHS_HI[d.month - 1], MONTHS_TA[d.month - 1]]
    mon = "|".join(map(re.escape, months))
    sep = r"[\s./,\-]*"
    return bool(re.search(rf"(?<!\d)0?{d.day}(?:st|nd|rd|th)?{sep}(?:{mon}){sep}(?:{d.year}|{yy})(?!\d)", low)
                or re.search(rf"{d.year}-{d.month:02d}-{d.day:02d}", low)
                or re.search(rf"(?:{mon}){sep}0?{d.day}(?:st|nd|rd|th)?{sep}{d.year}", low))


def check(sms: str, label: dict) -> list[str]:
    """Reasons the label is no longer supported by the text (empty = good)."""
    bad = validate(label)
    if bad:
        return [f"schema:{b}" for b in bad]
    text = sms.translate(DIGIT_MAP)
    nums = numbers(text)
    for f in ("amount", "balance"):
        if label[f] is not None and not any(abs(n - label[f]) < .005 for n in nums):
            bad.append(f)
    for f in ("account_last4", "upi_ref"):
        if label[f] and not re.search(rf"(?<!\d){re.escape(label[f])}(?!\d)", text, re.I):
            bad.append(f)
    if label["merchant"] and label["merchant"].casefold() not in " ".join(text.split()).casefold():
        bad.append("merchant")
    if label["date"] and not date_in(text, label["date"]):
        bad.append("date")
    return bad


def load_jsonl(path: Path) -> list[dict]:
    with Path(path).open(encoding="utf-8") as f:
        return [json.loads(line) for line in f if line.strip()]


META = re.compile(r"original sms|rewrit|rephras|here is|here's the|the following|as an ai|i can(?:no|')t|\*\*[^\W\d_]|```|^#|\ufffd", re.I | re.M)
SCRIPT = {"hi": re.compile("[\u0900-\u097f]"), "ta": re.compile("[\u0b80-\u0bff]")}


def check_rewrite(new: str, src: str, label: dict, lang: str) -> list[str]:
    """Is `new` a real SMS that still means exactly what `src` meant?"""
    errs = check(new, label)
    if len(new) > max(320, 1.8 * len(src)) or new.count("\n") > 3:
        errs.append("not_sms_length")
    if META.search(new):
        errs.append("meta_text")
    digits = lambda t: set(re.findall(r"\d+", t.translate(DIGIT_MAP).replace(",", "")))
    if any(len(d) > 1 for d in digits(new) - digits(src)):  # no invented numbers
        errs.append("new_number")
    if lang in SCRIPT and len(SCRIPT[lang].findall(new)) < 8 or lang in ("en", "hi-Latn") and any(p.search(new) and not p.search(src) for p in SCRIPT.values()):
        errs.append("wrong_script")
    return errs


def verify_rows(raw: list[dict], asks: dict[str, dict], blocked: set[str]) -> tuple[list[dict], Counter]:
    """`asks` maps each prompt we sent to its source row. The label is always ours, never the platform's."""
    kept, why, seen = [], Counter(), set()
    for i, row in enumerate(raw):
        src = asks.get(row.get("prompt") or "")
        new = row.get("enhanced_completion") or row.get("completion")
        if not src or not isinstance(new, str):
            why["no_source_or_text"] += 1
            continue
        new = new.strip().strip('"\u201c\u201d').strip()
        errs = check_rewrite(new, src["sms"], src["label"], src["lang"])
        key = " ".join(new.split()).casefold()
        if key in blocked:
            errs.append("leaks_eval")
        if key in seen or key == " ".join(src["sms"].split()).casefold():
            errs.append("duplicate")
        if errs:
            why.update(errs)
            continue
        seen.add(key)
        kept.append({"id": f"a-{i:05d}", "lang": src["lang"], "category": src["category"], "template_id": src["template_id"],
                     "sms": new, "label": src["label"], "src": src["id"]})
    return kept, why


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("paths", type=Path, nargs="+")
    ap.add_argument("--out", type=Path, default=ROOT / "data/final/train_adapted.jsonl")
    a = ap.parse_args()
    raw = [r for p in a.paths for r in load_jsonl(p)]
    asks = {r["ask"]: r for p in a.paths for r in load_jsonl(p.with_suffix(".map.jsonl"))}
    blocked = {" ".join(r["sms"].split()).casefold() for s in ("val", "test", "hard_test")
               for r in load_jsonl(ROOT / f"data/final/{s}.jsonl")}
    kept, why = verify_rows(raw, asks, blocked)
    val_ids = {r["id"] for r in load_jsonl(ROOT / "data/final/val.jsonl")}
    write_jsonl(a.out, [r for r in kept if r["src"] not in val_ids])
    val_rows = [r for r in kept if r["src"] in val_ids]
    if val_rows:  # rewritten validation rows pick the best model without touching test data
        write_jsonl(a.out.with_name("val_adapted.jsonl"), val_rows)
    report = {"input": len(raw), "kept": len(kept), "drop_rate": round(1 - len(kept) / max(1, len(raw)), 4),
              "reasons": dict(why)}
    (ROOT / "results").mkdir(exist_ok=True)
    (ROOT / "results/verify_report.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
