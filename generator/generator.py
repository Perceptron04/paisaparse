"""Template-based SMS generator. Labels are correct by construction.

    python -m generator.generator            # data/raw/seed.jsonl + data/final/{train,val,test}.jsonl
"""
from __future__ import annotations

import argparse
import json
import random
import re
from collections import Counter
from datetime import date, timedelta
from pathlib import Path

from generator.templates_en import EN, HI_LATN
from generator.templates_indic import HI, TA
from paisaparse.schema import SCAM_REASONS, make_label, validate

ROOT = Path(__file__).resolve().parents[1]
LANGS = {"en": EN, "hi-Latn": HI_LATN, "hi": HI, "ta": TA}
SLOT = re.compile(r"\{(\w+)\}")

KIND = {  # category -> (type, direction)
    "debit": ("transaction", "debit"), "credit": ("transaction", "credit"),
    "upi_sent": ("transaction", "debit"), "upi_recv": ("transaction", "credit"),
    "card": ("transaction", "debit"), "atm": ("transaction", "debit"),
    "emi": ("transaction", "debit"), "refund": ("transaction", "credit"),
    "failed": ("transaction", None), "otp": ("otp", None),
    "promo": ("promotion", None), "loan_offer": ("promotion", None),
    "other_balance": ("other", None), "other_notice": ("other", None),
    **{r: ("scam", None) for r in SCAM_REASONS},
}
WEIGHT = {c: 1.0 for c in KIND} | {"other_notice": 2.2, "other_balance": 0.7, "otp": 1.6, "promo": 1.4} | {
    r: 0.7 for r in SCAM_REASONS}
LABEL_SLOTS = {"amt": "amount", "usd": "amount", "bal": "balance", "acct": "account_last4",
               "merchant": "merchant", "person": "merchant", "vpa": "merchant", "employer": "merchant",
               "lender": "merchant", "biller": "merchant", "date": "date", "ref": "upi_ref"}

BANKS = ["HDFC Bank", "SBI", "ICICI Bank", "Axis Bank", "Kotak Bank", "PNB", "Canara Bank", "BOB", "IndusInd Bank",
         "Yes Bank", "Union Bank", "IDFC FIRST Bank", "Federal Bank", "Indian Bank", "IOB", "KVB", "BOI", "AU Bank"]
MERCHANTS = ["Swiggy", "Zomato", "Amazon", "AMAZON PAY", "Flipkart", "BigBasket", "Blinkit", "Zepto", "Uber", "Ola Cabs",
             "Rapido", "IRCTC", "MakeMyTrip", "BookMyShow", "Netflix", "Spotify", "Myntra", "AJIO", "Nykaa", "Reliance Fresh",
             "DMART", "More Supermarket", "Apollo Pharmacy", "MedPlus", "Indian Oil", "HP PETROL PUMP", "Shell", "Airtel",
             "JIO RECHARGE", "Tata Play", "Cafe Coffee Day", "Starbucks", "Dominos", "KFC", "McDonalds", "Lenskart", "Decathlon",
             "PVR INOX", "Saravana Stores", "Sri Murugan Stores", "Sharma Kirana", "A2B VEG RESTAURANT", "Croma", "Vijay Sales",
             "Urban Company", "Pepperfry", "Meesho", "RedBus", "Cult.fit", "LIC", "Titan", "Pothys", "Haldirams", "Chai Point"]
INDIC_MERCHANTS = {"hi": ["शर्मा किराना स्टोर", "गुप्ता मेडिकल", "अन्नपूर्णा भोजनालय", "राधा स्वीट्स", "जैन ज्वैलर्स"],
                   "ta": ["முருகன் ஸ்டோர்ஸ்", "லட்சுமி மெடிக்கல்ஸ்", "அன்னபூர்ணா உணவகம்", "கணேஷ் டீ ஸ்டால்", "செல்வி டெக்ஸ்டைல்ஸ்"]}
FIRST = ["RAVI", "Priya", "Arun", "SUNITA", "Karthik", "Deepa", "Mohammed", "Anjali", "Vikram", "LAKSHMI", "Suresh", "Neha",
         "Rahul", "Meena", "Imran", "Kavitha", "Joseph", "Pooja", "Ganesh", "Farhan", "Divya", "Manoj", "Asha", "Senthil"]
LAST_N = ["Kumar", "SHARMA", "Iyer", "Patel", "Reddy", "Khan", "Singh", "NAIR", "Das", "Gupta", "Murugan", "Joshi", "Rao", "S", "M", "K R"]
INDIC_PERSONS = {"hi": ["रवि कुमार", "सुनीता शर्मा", "अमित वर्मा", "पूजा सिंह", "मोहन लाल"],
                 "ta": ["ரவி குமார்", "பிரியா", "செந்தில் முருகன்", "கவிதா", "கார்த்திக் ராஜா"]}
EMPLOYERS = ["INFOSYS LTD", "TCS", "Wipro Limited", "ACME TECHNOLOGIES PVT LTD", "Zoho Corp", "HCL TECH", "GREENLEAF FOODS",
             "Sunrise School Trust", "L&T LTD", "NEXA LOGISTICS", "Govt of TN", "ORBIT RETAIL LLP"]
LENDERS = ["Bajaj Finance", "HDB Financial", "Tata Capital", "LIC Housing", "Muthoot Finance", "Home Credit", "Shriram Finance",
           "HOME LOAN DEPT", "Mahindra Finance", "Cholamandalam"]
BILLERS = ["TANGEDCO", "BESCOM", "MSEDCL", "Tata Power", "BSES Rajdhani", "UPPCL", "Adani Electricity", "TSSPDCL"]
VPA_HANDLES = ["okaxis", "ybl", "paytm", "oksbi", "okhdfcbank", "upi", "ibl", "axl"]
MONTHS_EN = "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()
MONTHS_HI = "जनवरी फरवरी मार्च अप्रैल मई जून जुलाई अगस्त सितंबर अक्टूबर नवंबर दिसंबर".split()
MONTHS_TA = "ஜனவரி பிப்ரவரி மார்ச் ஏப்ரல் மே ஜூன் ஜூலை ஆகஸ்ட் செப்டம்பர் அக்டோபர் நவம்பர் டிசம்பர்".split()


# Names that only ever appear in the test split, so merchant extraction cannot be memorised.
TEST_MERCHANTS = ["Barbeque Nation", "WESTSIDE", "Tata 1mg", "PhonePe Insurance", "Naturals Salon", "Kumaran Silks", "Wow Momo",
                  "EatSure", "BATA INDIA", "Physics Wallah", "Nalli Silks", "Porter", "Ratnadeep", "FASTag Recharge"]
TEST_INDIC_MERCHANTS = {"hi": ["वर्मा जनरल स्टोर", "श्री बालाजी मिष्ठान"], "ta": ["மீனாட்சி பேக்கரி", "சரவணா ஹார்டுவேர்"]}
TEST_FIRST = ["Harish", "NIRMALA", "Tanvi", "Yusuf", "Bhavana", "Elango", "Rohit", "Shreya"]
TEST_LAST = ["Pillai", "MEHTA", "Bose", "Verma", "Fernandes", "R", "Chauhan", "Naidu"]


def indian_commas(n: int) -> str:
    s = str(n)
    if len(s) <= 3:
        return s
    head, tail = s[:-3], s[-3:]
    parts = []
    while head:
        parts.insert(0, head[-2:])
        head = head[:-2]
    return ",".join(parts) + "," + tail


def fmt_money(r: random.Random, v: float, lang: str) -> str:
    whole, paise = int(v), round((v - int(v)) * 100)
    num = indian_commas(whole) if r.random() < .6 else str(whole)
    if paise or r.random() < .55:
        num += f".{paise:02d}"
    cur = ["Rs.", "Rs ", "Rs. ", "INR ", "₹", "₹ ", "INR", "Rs"]
    if lang == "hi":
        cur += ["रु. ", "रु ", "₹"]
    if lang == "ta":
        cur += ["ரூ.", "ரூ. ", "₹"]
    if r.random() < .06:
        return num + r.choice([" rupees", " Rs", "/-"]) if lang in ("en", "hi-Latn") else num + (" रुपये" if lang == "hi" else " ரூபாய்")
    return r.choice(cur) + num


def amount(r: random.Random, lo=10, hi=90000) -> float:
    v = lo * (hi / lo) ** r.random()
    return float(round(v, 2)) if r.random() < .35 else float(round(v) if v < 500 else round(v / 10) * 10)


def rand_date(r: random.Random) -> date:
    return date(2024, 1, 1) + timedelta(days=r.randrange(0, 365 * 3 + 60))


def fmt_date(r: random.Random, d: date, lang: str) -> str:
    mon = MONTHS_EN[d.month - 1]
    opts = [f"{d:%d-%m-%y}", f"{d:%d/%m/%Y}", f"{d:%d-%m-%Y}", f"{d:%d}{mon}{d:%y}", f"{d:%d}-{mon}-{d:%y}",
            f"{d:%d} {mon} {d.year}", f"{d:%d/%m/%y}", f"{d:%d}-{mon.upper()}-{d.year}", f"{d.isoformat()}", f"{d:%d.%m.%Y}"]
    if lang == "hi":
        opts += [f"{d.day} {MONTHS_HI[d.month-1]} {d.year}"] * 4
    if lang == "ta":
        opts += [f"{d.day} {MONTHS_TA[d.month-1]} {d.year}"] * 4
    return r.choice(opts)


def render(template: str, category: str, lang: str, r: random.Random, test: bool = False) -> tuple[str, dict]:
    """Fill a template. A field is non-null iff its slot is in the template."""
    typ, direction = KIND[category]
    values: dict[str, object] = {}
    digits = lambda n: "".join(r.choice("0123456789") for _ in range(n))

    def fill(m: re.Match) -> str:
        s = m.group(1)
        if s == "amt":
            values[s] = v = amount(r)
            return fmt_money(r, v, lang)
        if s == "usd":
            values[s] = v = amount(r, 2, 900)
            return r.choice(["USD ", "$", "USD"]) + f"{v:.2f}"
        if s == "bal":
            values[s] = v = round(amount(r, 50, 900000) + r.choice([0, 0, .5, .37, .08]), 2)
            return fmt_money(r, v, lang)
        if s == "lim":
            return fmt_money(r, amount(r, 5000, 500000), lang)
        if s == "offer":
            return fmt_money(r, float(r.choice([99, 150, 250, 500, 750, 999, 1500, 2000, 3500, 5000, 10000, 25000, 50000,
                                                200000, 500000, 1000000, 2500000])), lang)
        if s == "acct":
            n = 3 if r.random() < .12 else 4
            values[s] = v = digits(n)
            mask = r.choice(["XX", "X", "xx", "XXXX", "*", "**", "x", "...", "XXXXXX", "XX-", ""])
            return mask + v
        if s == "merchant":
            latin, indic = (TEST_MERCHANTS, TEST_INDIC_MERCHANTS) if test else (MERCHANTS, INDIC_MERCHANTS)
            pool = indic[lang] if lang in indic and r.random() < .25 else latin
            values[s] = r.choice(pool)
        elif s == "person":
            if lang in INDIC_PERSONS and not test and r.random() < .3:
                values[s] = r.choice(INDIC_PERSONS[lang])
            else:
                values[s] = f"{r.choice(TEST_FIRST if test else FIRST)} {r.choice(TEST_LAST if test else LAST_N)}"
                if r.random() < .3:
                    values[s] = str(values[s]).upper()
        elif s == "vpa":
            values[s] = f"{r.choice(FIRST).lower()}{r.choice(['', '.', '_'])}{digits(r.choice([0, 2, 4]))}".rstrip("._") + "@" + r.choice(VPA_HANDLES)
        elif s == "employer":
            values[s] = r.choice(EMPLOYERS)
        elif s == "lender":
            values[s] = r.choice(LENDERS)
        elif s == "biller":
            values[s] = r.choice(BILLERS)
        elif s == "ref":
            values[s] = digits(12) if r.random() < .85 else r.choice(["N", "AXISN", "SBIN", "HDFCR"]) + digits(12)
        elif s == "date":
            d = rand_date(r)
            values[s] = d.isoformat()
            return fmt_date(r, d, lang)
        elif s == "shortdate":
            d = rand_date(r)
            return r.choice([f"{d.day} {MONTHS_EN[d.month-1]}", f"{d:%d-%m}", f"{d:%d}{MONTHS_EN[d.month-1]}"])
        elif s == "due":
            return fmt_date(r, rand_date(r), lang)
        elif s == "phone":
            return r.choice(["1800000" + digits(4), "1800-000-" + digits(4), "5" + digits(9), "+91 5" + digits(9), "5" + digits(9)])
        elif s == "link":
            host = r.choice(["kyc-update", "secure-verify", "bnk-help", "claim-now", "rwd", "upd8", "support-in", "acct-check", "pay"]) + digits(5)
            return r.choice(["http://", "https://", ""]) + host + r.choice([".xyz", ".top", ".site", ".online", ".example", ".in"]) + r.choice(["", "/v", "/x" + digits(3)])
        elif s == "otp":
            return digits(r.choice([4, 6, 6, 6]))
        elif s == "time":
            return f"{r.randrange(24):02d}:{r.randrange(60):02d}" + r.choice(["", ":" + f"{r.randrange(60):02d}"])
        elif s == "pct":
            return r.choice(["5", "10", "15", "20", "50", "7.25", "8.5", "10.49", "11.99"]) + "%"
        elif s == "bank":
            return r.choice(BANKS)
        elif s == "case":
            return r.choice(["SR", "MUM/", "DL-", "#", ""]) + digits(r.choice([5, 7]))
        else:
            raise KeyError(f"unknown slot {s} in {template!r}")
        return str(values[s])

    text = SLOT.sub(fill, template)
    label = dict(type=typ, direction=direction)
    if typ == "scam":
        label["scam_reason"] = category
    allowed = {"transaction": set(LABEL_SLOTS.values()), "otp": {"amount", "merchant", "account_last4"},
               "other": {"account_last4", "balance", "date"}}.get(typ, set())
    for slot, v in values.items():
        f = LABEL_SLOTS[slot]
        if f in allowed:
            label[f] = v
            if slot == "usd":
                label["currency"] = "USD"
    return text, make_label(**label)


SUFFIX = {
    "en": ["", "", "", " Do not share OTP/PIN.", " T&C", " Thank you for banking with us.", " For help visit branch."],
    "hi-Latn": ["", "", "", " Dhanyavaad.", " OTP kisi ko na batayein."],
    "hi": ["", "", "", " धन्यवाद।", " OTP किसी से साझा न करें।"],
    "ta": ["", "", "", " நன்றி.", " OTP ஐ யாருடனும் பகிர வேண்டாம்."],
}


LINK_INTRO = {"en": ["Details:", "Know more:", "View:"], "hi-Latn": ["Jaankari:", "Details:"],
              "hi": ["जानकारी:", "विवरण:"], "ta": ["விவரங்கள்:", "மேலும்:"]}
OFFICIAL = ["hdfcbk.io/a/", "sbi.co.in/", "icicibank.com/", "axisbank.com/", "kotak.com/", "pnbindia.in/", "m.swiggy.com/"]


def add_noise(text: str, label: dict, lang: str, r: random.Random) -> str:
    """Surface noise that never touches a labelled value."""
    if label["type"] in ("transaction", "other"):
        text += r.choice(SUFFIX[lang])
    # Genuine messages carry links too, so "has a link" must not be a shortcut for "scam".
    if label["type"] in ("promotion", "transaction", "other") and r.random() < (.35 if label["type"] == "promotion" else .10):
        code = "".join(r.choice("abcdefghkmnpqrstuvwxyzABCDEFGH23456789") for _ in range(r.choice([0, 5, 6])))
        text += f" {r.choice(LINK_INTRO[lang])} {r.choice(OFFICIAL)}{code}"
    protected = [label["merchant"]] if label["merchant"] else []
    if r.random() < .12 and lang in ("en", "hi-Latn"):
        case = r.choice([str.upper, str.lower])
        for i, p in enumerate(protected):
            text = text.replace(p, f"\0{i}\0")
        text = case(text)
        for i, p in enumerate(protected):
            text = text.replace(f"\0{i}\0", p)
    if r.random() < .15:
        text = text.replace(". ", r.choice([".", "  ", ".\n", " . "]))
    if r.random() < .10 and lang == "en":
        for a, b in [("account", "acct"), ("Available", "Avl"), ("Transaction", "Txn"), ("Balance", "Bal"), ("your", "ur"), ("please", "pls")]:
            if not any(a in p for p in protected):
                text = text.replace(a, b)
    if r.random() < .15:
        text = r.choice(["VM-", "AD-", "JD-", "BP-"]) + r.choice(["BNKALT", "UPIMSG", "ALERTS", "INFOSM"]) + ": " + text
    return text.strip()


def generate(n: int, pool: list[tuple[str, str, int, str]], seed: int, noise=True, test=False) -> list[dict]:
    """Balanced over language, weighted over category, uniform over templates. No duplicate texts."""
    r = random.Random(seed)
    by = {}
    for lang, cat, i, t in pool:
        by.setdefault((lang, cat), []).append((i, t))
    langs = sorted({k[0] for k in by})
    cats = list(KIND)
    rows, seen = [], set()
    while len(rows) < n:
        lang = langs[len(rows) % len(langs)]
        cat = r.choices(cats, [WEIGHT[c] if (lang, c) in by else 0 for c in cats])[0]
        i, t = r.choice(by[lang, cat])
        text, label = render(t, cat, lang, r, test)
        if noise:
            text = add_noise(text, label, lang, r)
        if text in seen:
            # Slot-free templates cannot yield new text forever; redraw.
            continue
        seen.add(text)
        assert not validate(label), (label, validate(label))
        rows.append({"id": f"s{seed}-{len(rows):05d}", "lang": lang, "category": cat,
                     "template_id": f"{lang}/{cat}/{i}", "sms": text, "label": label})
    return rows


def pools():
    seen_t, unseen_t = [], []
    for lang, T in LANGS.items():
        assert set(T) == set(KIND), (lang, set(T) ^ set(KIND))
        for cat, ts in T.items():
            for i, t in enumerate(ts):
                (unseen_t if i == len(ts) - 1 else seen_t).append((lang, cat, i, t))
    return seen_t, unseen_t


def write_jsonl(path: Path, rows: list[dict]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="\n") as f:
        for row in rows:
            f.write(json.dumps(row, ensure_ascii=False) + "\n")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--train", type=int, default=6000)
    ap.add_argument("--val", type=int, default=400)
    ap.add_argument("--test", type=int, default=600)
    a = ap.parse_args()
    seen_t, unseen_t = pools()
    rows = generate(a.train + a.val, seen_t, seed=1)
    train, val = rows[:a.train], rows[a.train:]
    test = generate(a.test, unseen_t, seed=2, test=True)
    write_jsonl(ROOT / "data/raw/seed.jsonl", rows)
    for name, part in (("train", train), ("val", val), ("test", test)):
        write_jsonl(ROOT / f"data/final/{name}.jsonl", part)
        print(name, len(part), dict(Counter(x["label"]["type"] for x in part)), dict(Counter(x["lang"] for x in part)))
    print(f"templates: {len(seen_t)} train/val, {len(unseen_t)} held out for test")


if __name__ == "__main__":
    main()
