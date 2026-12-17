"""PaisaParse demo: paste an SMS, get JSON.

Local:      PAISAPARSE_ADAPTER=<adapter dir or HF repo> python -m demo.app
HF Spaces:  set PAISAPARSE_ADAPTER as a Space variable.
"""
from __future__ import annotations

import os
import time

import gradio as gr

from eval.predict import BASE_MODEL, generate, load, prompt_text
from generator.verify import check
from paisaparse.schema import parse_output

ADAPTER = os.environ.get("PAISAPARSE_ADAPTER")
BASE = os.environ.get("PAISAPARSE_BASE", BASE_MODEL)  # must match the model the adapter was trained on
MAX_CHARS = 1000
REASON = {
    "fake_kyc": "asks you to update KYC or PAN through a link or call",
    "account_block_threat": "threatens to block your account or card",
    "prize_or_lottery": "promises a prize you did not enter for",
    "fake_refund": "asks for a PIN, card details or money to 'refund' you",
    "digital_arrest": "threatens arrest or a police case",
    "job_or_task": "offers easy money for small online tasks",
    "utility_disconnect": "threatens to cut power or gas",
}
EXAMPLES = [
    ["Rs.1,480.00 debited from A/c XX2207 on 11-12-26 to Anand Bhavan. UPI Ref 634561120987. Avl Bal Rs.9,215.40"],
    ["Aapke khate XX2207 se Rs 750 Raju Cycle Works ko gaye, 10 Dec 2026. Ref 634451209876"],
    ["आपके खाते XX2207 में 1 दिसंबर 2026 को ₹22,000 वेतन जमा हुआ। शेष ₹24,310.50"],
    ["உங்கள் கணக்கு XX2207 இலிருந்து 09-12-26 அன்று ₹560 மதுரை மெஸ் க்கு செலுத்தப்பட்டது. இருப்பு ₹8,655.40"],
    ["Dear customer your KYC is expired. Account will be blocked today. Update now http://kyc-verify48213.top"],
    ["Your KYC is due for periodic update. Please visit your bank branch with ID proof. We never send links for KYC."],
]
_model = None


def get_model():
    global _model
    if _model is None:
        _model = load(ADAPTER, BASE)
    return _model


def parse(sms: str):
    sms = (sms or "").strip()[:MAX_CHARS]
    if not sms:
        return None, "Paste a message first."
    tok, model = get_model()
    t0 = time.time()
    out = parse_output(generate(tok, model, [prompt_text(tok, sms, "short")])[0])
    secs = time.time() - t0
    if out is None:
        return None, "The model did not return valid JSON for this message."
    # Deterministic guard: every extracted value must literally occur in the message.
    unsupported = check(sms, out)
    if out.get("scam_flag") is True:
        head = f"### ⚠️ Possible scam\nThis message {REASON.get(out.get('scam_reason'), 'matches a known scam pattern')}. " \
               "Do not click links or share an OTP or PIN. Check with your bank on its official number, or call 1930."
    else:
        head = f"### {str(out.get('type', 'unknown')).title()}\nNo scam pattern found. This is not a guarantee that the message is safe."
    if unsupported:
        head += f"\n\n**Check by hand:** {', '.join(unsupported)} could not be confirmed against the message text."
    return out, head + f"\n\n{secs:.1f}s"


with gr.Blocks(title="PaisaParse") as app:
    gr.Markdown("# PaisaParse\nTurns Indian bank and UPI messages into JSON, in English, Hinglish, Hindi and Tamil. "
                f"Runs on {BASE.split('/')[-1]}, an open-weight model. Messages are not stored.")
    with gr.Row():
        with gr.Column():
            box = gr.Textbox(label="SMS", lines=5, max_length=MAX_CHARS, placeholder="Paste a bank or UPI message")
            btn = gr.Button("Parse", variant="primary")
            gr.Examples(EXAMPLES, box, label="Try one (made-up messages)")
        with gr.Column():
            note = gr.Markdown()
            js = gr.JSON(label="Parsed fields")
    btn.click(parse, box, [js, note])
    box.submit(parse, box, [js, note])
    gr.Markdown("Research demo. It is not a fraud-prevention guarantee and can be wrong.")


if __name__ == "__main__":
    app.launch()
