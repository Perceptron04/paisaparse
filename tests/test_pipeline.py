import re

import pytest

from eval.hard_test_source import build
from generator.generator import generate, indian_commas, pools
from generator.verify import check, date_in, verify_rows
from paisaparse.schema import FEWSHOT, dumps, field_equal, make_label, parse_output, validate

SEEN, UNSEEN = pools()


@pytest.mark.parametrize("pool,test", [(SEEN, False), (UNSEEN, True)])
def test_generated_labels_are_recoverable_from_text(pool, test):
    for row in generate(3000, pool, seed=7, test=test):
        assert check(row["sms"], row["label"]) == [], row


def test_hard_test_labels_are_recoverable_from_text():
    rows = build()
    assert len(rows) == 152 and len({r["sms"] for r in rows}) == 152
    for row in rows:
        assert check(row["sms"], row["label"]) == [], row


def test_train_and_test_templates_are_disjoint():
    assert not {t for *_, t in SEEN} & {t for *_, t in UNSEEN}


def test_links_do_not_imply_scam():
    rows = generate(3000, SEEN, seed=5)
    link = [r for r in rows if re.search(r"\.(io|com|in|xyz|top|site|online|example)\b", r["sms"], re.I)]
    share = sum(r["label"]["type"] == "scam" for r in link) / len(link)
    assert .3 < share < .85


def test_verify_rejects_changed_values():
    sms = "Rs.1,250.00 debited from A/c XX4521 on 14-12-26 to Swiggy. Ref 634512889012"
    lab = make_label(type="transaction", direction="debit", amount=1250.0, merchant="Swiggy", account_last4="4521",
                     date="2026-12-14", upi_ref="634512889012")
    assert check(sms, lab) == []
    assert check(sms.replace("1,250", "1,520"), lab) == ["amount"]
    assert check(sms.replace("Swiggy", "a shop"), lab) == ["merchant"]
    assert check(sms.replace("14-12-26", "15-12-26"), lab) == ["date"]
    assert check(sms.replace("4521", "14521"), lab) == ["account_last4"]


def test_verify_rows_keeps_only_faithful_rewrites():
    lab = make_label(type="transaction", direction="debit", amount=500.0, merchant="Swiggy", account_last4="4521")
    src = {"sms": "Rs.500 debited from A/c XX4521 to Swiggy", "label": lab, "lang": "en", "category": "debit", "template_id": "t", "id": "s1"}
    out = {"good": "A/c XX4521: Rs.500 paid to Swiggy", "dup": "A/c XX4521:  Rs.500 paid to Swiggy", "same": src["sms"],
           "leak": "Swiggy got Rs.500 from XX4521", "invented": "Rs.500 paid to Swiggy from XX4521. Bal Rs.900",
           "wrapper": 'Analyze the following SMS: "Rs.500 debited from A/c XX4521 to Swiggy"', "changed": "Rs.50 paid to Swiggy from XX4521"}
    kept, why = verify_rows([{"prompt": k, "enhanced_completion": v} for k, v in out.items()], {k: src for k in out},
                            {"swiggy got rs.500 from xx4521"})
    assert [(k["sms"], k["label"]) for k in kept] == [(out["good"], lab)]
    assert why == {"duplicate": 2, "leaks_eval": 1, "new_number": 2, "meta_text": 1, "amount": 1}


def test_dates():
    for t in ("14Dec26", "14-12-2026", "2026-12-14", "14 दिसंबर 2026", "14 டிசம்பர் 2026", "14-DEC-26", "December 14, 2026"):
        assert date_in(t, "2026-12-14"), t
    assert not date_in("14-12", "2026-12-14")


def test_parse_output_and_equality():
    lab = make_label(type="promotion")
    assert parse_output("<think>\n{}\n</think>\n```json\n" + dumps(lab) + "\n```") == lab
    assert parse_output("no json") is None
    assert field_equal("amount", 1250.0, "1,250.00") and not field_equal("amount", None, 0)
    assert field_equal("merchant", "Swiggy", " SWIGGY ") and field_equal("merchant", None, "null")
    assert not field_equal("amount", 1.0, True)


def test_schema():
    assert all(not validate(make_label(**lab)) for _, lab in FEWSHOT)
    assert validate({**make_label(type="scam", scam_reason="fake_kyc"), "scam_flag": False})
    assert validate([]) == ["not an object"]
    assert indian_commas(1234567) == "12,34,567"


def test_fewshot_examples_not_in_hard_test():
    assert not {t for t, _ in FEWSHOT} & {r["sms"] for r in build()}
