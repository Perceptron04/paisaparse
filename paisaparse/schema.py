"""Single source of truth for the output schema, labelling rules and prompts."""
from __future__ import annotations

import json
import re
from typing import Any

TYPES = ("transaction", "otp", "promotion", "scam", "other")
DIRECTIONS = ("debit", "credit")
SCAM_REASONS = (
    "fake_kyc",
    "account_block_threat",
    "prize_or_lottery",
    "fake_refund",
    "digital_arrest",
    "job_or_task",
    "utility_disconnect",
)
FIELDS = (
    "type", "direction", "amount", "currency", "merchant", "account_last4",
    "balance", "date", "upi_ref", "scam_flag", "scam_reason",
)
NUMERIC = ("amount", "balance")

# Short instruction used for training and for the fine-tuned model.
INSTRUCTION = (
    "Extract this Indian bank/UPI SMS into JSON with keys type, direction, amount, currency, "
    "merchant, account_last4, balance, date, upi_ref, scam_flag, scam_reason. "
    "Use null for anything not stated. Reply with JSON only.\n\nSMS: "
)

# Full rules. Used for the *base* model, so the baseline is a strong prompt and not a strawman.
RULES = """You convert one Indian bank, card or UPI SMS into a single JSON object. The SMS may be English, Hinglish, Hindi or Tamil.

Keys, in this order:
- type: "transaction" (money moved, or an attempt failed), "otp", "promotion" (offers, loan ads), "scam" (possible scam), or "other" (balance info, reminders, service notices).
- direction: "debit" or "credit" for completed transactions. null for failed transactions and every other type.
- amount: number. The money moved, attempted, or being authorised by an OTP. null for promotion, scam and other.
- currency: ISO code ("INR", "USD") when amount or balance is present, otherwise null.
- merchant: the counterparty (shop, person, employer, lender, biller) exactly as written. If only a UPI ID is given, use the UPI ID. null if not stated, and for promotion, scam and other.
- account_last4: last digits of the user's own account or card, as a string. null for promotion and scam.
- balance: number. The available account balance after the transaction. An available credit LIMIT is not a balance.
- date: YYYY-MM-DD, the transaction date or the as-of date of the balance. null if the year is missing. Due dates and expiry dates are not transaction dates.
- upi_ref: UPI/IMPS/NEFT reference number as a string.
- scam_flag: true only when type is "scam".
- scam_reason: one of "fake_kyc", "account_block_threat", "prize_or_lottery", "fake_refund", "digital_arrest", "job_or_task", "utility_disconnect"; null unless scam.

Never guess: use null for anything not stated. Reply with the JSON object only, no markdown."""

FEWSHOT = [
    ("Rs.1,250.00 debited from A/c XX4521 on 14-12-26 to Swiggy. UPI Ref 634512889012. Avl Bal Rs.8,432.10",
     dict(type="transaction", direction="debit", amount=1250.0, currency="INR", merchant="Swiggy",
          account_last4="4521", balance=8432.1, date="2026-12-14", upi_ref="634512889012")),
    ("482913 is your OTP for a purchase of INR 2,499 at Croma on card ending 7781. Do not share it with anyone.",
     dict(type="otp", amount=2499.0, currency="INR", merchant="Croma", account_last4="7781")),
    ("प्रिय ग्राहक, आपका KYC समाप्त हो गया है। खाता चालू रखने के लिए तुरंत http://kyc-upd.example पर क्लिक करें।",
     dict(type="scam", scam_flag=True, scam_reason="fake_kyc")),
    ("Aapka Rs 300 ka payment Uber ko fail ho gaya. Paisa kata hai to 3 din me wapas aa jayega.",
     dict(type="transaction", amount=300.0, currency="INR", merchant="Uber")),
    ("ரூ.5,00,000 வரை தனிநபர் கடன்! இன்றே விண்ணப்பிக்கவும். நிபந்தனைகள் பொருந்தும்.",
     dict(type="promotion")),
]


def make_label(**kw: Any) -> dict:
    """Build a complete label in canonical key order, filling defaults."""
    unknown = set(kw) - set(FIELDS)
    if unknown:
        raise KeyError(f"unknown fields: {unknown}")
    label = {f: kw.get(f) for f in FIELDS}
    label["scam_flag"] = bool(kw.get("scam_flag", label["type"] == "scam"))
    if label["currency"] is None and (label["amount"] is not None or label["balance"] is not None):
        label["currency"] = "INR"
    return label


def dumps(label: dict) -> str:
    return json.dumps({f: label[f] for f in FIELDS}, ensure_ascii=False)


def validate(label: Any) -> list[str]:
    """Return schema violations (empty list = valid)."""
    if not isinstance(label, dict):
        return ["not an object"]
    errs = []
    if set(label) != set(FIELDS):
        errs.append(f"keys differ: {sorted(set(label) ^ set(FIELDS))}")
        return errs
    if label["type"] not in TYPES:
        errs.append("type")
    if label["direction"] not in (None, *DIRECTIONS):
        errs.append("direction")
    for f in NUMERIC:
        v = label[f]
        if v is not None and (isinstance(v, bool) or not isinstance(v, (int, float))):
            errs.append(f)
    for f in ("currency", "merchant", "account_last4", "date", "upi_ref"):
        if label[f] is not None and not isinstance(label[f], str):
            errs.append(f)
    if isinstance(label["account_last4"], str) and not re.fullmatch(r"\d{3,4}", label["account_last4"]):
        errs.append("account_last4")
    if isinstance(label["date"], str) and not re.fullmatch(r"\d{4}-\d{2}-\d{2}", label["date"]):
        errs.append("date")
    if not isinstance(label["scam_flag"], bool):
        errs.append("scam_flag")
    elif label["scam_flag"] != (label["type"] == "scam"):
        errs.append("scam_flag/type mismatch")
    if (label["scam_reason"] in SCAM_REASONS) != (label["type"] == "scam"):
        errs.append("scam_reason")
    return errs


def parse_output(text: str) -> dict | None:
    """Parse a model reply. Tolerates think tags, code fences and surrounding prose.

    Deliberately lenient: it helps the base model at least as much as the fine-tuned one.
    Returns None if there is no JSON object.
    """
    text = re.sub(r"<think>.*?</think>", "", text, flags=re.S)
    dec = json.JSONDecoder()
    for m in re.finditer(r"\{", text):
        try:
            obj, _ = dec.raw_decode(text[m.start():])
        except ValueError:
            continue
        if isinstance(obj, dict):
            return obj
    return None


def field_equal(field: str, gold: Any, pred: Any) -> bool:
    """Exact match with harmless normalisation (case, whitespace, 1250 == "1250.00")."""
    if pred in ("", "null", "None"):
        pred = None
    if gold is None or pred is None:
        return gold is None and pred is None
    if field in NUMERIC:
        if isinstance(pred, bool):
            return False
        try:
            return abs(float(str(pred).replace(",", "")) - float(gold)) < 0.005
        except ValueError:
            return False
    if field == "scam_flag":
        return pred is gold or str(pred).lower() == str(gold).lower()
    return " ".join(str(pred).split()).casefold() == " ".join(str(gold).split()).casefold()


def train_messages(sms: str, label: dict | None = None) -> list[dict]:
    msgs = [{"role": "user", "content": INSTRUCTION + sms}]
    if label is not None:
        msgs.append({"role": "assistant", "content": dumps(label)})
    return msgs


def baseline_messages(sms: str, fewshot: bool = True) -> list[dict]:
    msgs = [{"role": "system", "content": RULES}]
    if fewshot:
        for text, lab in FEWSHOT:
            msgs += [{"role": "user", "content": "SMS: " + text},
                     {"role": "assistant", "content": dumps(make_label(**lab))}]
    msgs.append({"role": "user", "content": "SMS: " + sms})
    return msgs
