# PaisaParse

**Try it:** [free Colab demo](https://colab.research.google.com/github/Perceptron04/paisaparse/blob/main/demo/PaisaParse_demo.ipynb) · **Models:** [2B](https://huggingface.co/Tokyo0412/paisaparse-2b) (main), [4B](https://huggingface.co/Tokyo0412/paisaparse-4b), [Kaggle](https://www.kaggle.com/models/sagarkchaudhary/paisaparse) · **Dataset:** [Hugging Face](https://huggingface.co/datasets/Tokyo0412/paisaparse-sms), [Kaggle](https://www.kaggle.com/datasets/sagarkchaudhary/paisaparse-sms)

A small open-weight model that turns Indian bank, card and UPI SMS into JSON and flags possible scams, in English, Hinglish, Hindi and Tamil.

```
आपके खाते XX2207 में 1 दिसंबर 2026 को ₹22,000 वेतन जमा हुआ। शेष ₹24,310.50
```
```json
{"type": "transaction", "direction": "credit", "amount": 22000.0, "currency": "INR", "merchant": null,
 "account_last4": "2207", "balance": 24310.5, "date": "2026-12-01", "upi_ref": null, "scam_flag": false, "scam_reason": null}
```

Expense trackers and lending apps read these messages with hand-written rules for each bank, and those rules break when the wording or language changes. A small model can read them on the user's own device, so private messages need not leave the phone.

## Results

<!-- RESULTS:START -->
PaisaParse 2B gets **every one of the 11 fields right on 85.5% of hard, unseen messages** (79.6% to 90.8%). The same base model, given the full rules and five worked examples, manages 22.4% (16.4% to 28.9%). PaisaParse alone was right on 97 messages and the base model alone on 1 (exact McNemar p = 6e-28).

![Every field right](results/charts/full_row.png)

Share of messages with every field right:

| | Model | Training data | Selection set (398) | Unseen templates (600) | Hard test (152) |
|---|---|---|---|---|---|
| Base, rules + 5 examples | 0.8B | none | - | 16.8% | 11.8% |
| Base, rules + 5 examples | 2B | none | - | 23.7% | 22.4% |
| Base, rules + 5 examples | 4B | none | - | 58.0% | 45.4% |
| Fine-tuned | 0.8B | 6,000 templates | 85.9% | 68.0% | 69.7% |
| Fine-tuned | 0.8B | + 1,982 rewrites | 98.0% | 82.0% | 80.9% |
| Fine-tuned | 0.8B | + 11,917 rewrites | 100.0% | 81.8% | 79.6% |
| Fine-tuned | 2B | 6,000 templates | 88.7% | 72.7% | 70.4% |
| Fine-tuned | 2B | + 1,982 rewrites | 91.7% | 75.8% | 71.7% |
| Fine-tuned (first choice) | 2B | + 11,917 rewrites | 99.8% | 85.7% | 84.9% |
| **PaisaParse** | **2B** | + 760 fraud-warning messages | 99.5% | **94.5%**\* | **85.5%** |
| Fine-tuned | 4B | + 1,982 rewrites | 93.2% | 80.2% | 71.0% |
| Fine-tuned | 4B | + 11,917 rewrites | 99.0% | 97.7% | 88.2% |
| Fine-tuned | 4B | + 760 fraud-warning messages | 99.2% | 97.3%\* | 93.4% |

\* Not a clean number. This test showed us the fault we then fixed (see below), so quote the hard test instead.

![What each step added, before the fraud-warning fix](results/charts/ladder.png)

Adding rewrites also meant more training steps, and the final 2B and 4B runs used more passes and a higher learning rate, so not all of each gain is due to the data.

The 0.8B models were trained on a 6 GB laptop GPU; the 2B and 4B on AutoScientist. The 4B runs are scored in 4-bit, because that is what fits on the same laptop.

**How the model was chosen.** The rule was fixed before any of the new test scores were opened: the AutoScientist model with the best score on the selection set, and the smaller one if it was close. That picked the 2B. The 4B then did better on both tests. Instead of switching after seeing the answers, we wrote a new rule, then 100 new messages, and scored both models once. The 2B stayed.

| Fresh test (100) | Every field right | Genuine messages flagged as scams | Scams caught |
|---|---|---|---|
| Base 2B, rules + 5 examples | 41 | 3 of 84 | 10 of 16 |
| Base 4B, rules + 5 examples | 51 | 2 of 84 | 16 of 16 |
| 2B, first choice | 100 | 0 of 84 | 16 of 16 |
| Fine-tuned 4B | 98 | 0 of 84 | 16 of 16 |

Read this as a tie. A two-message gap is not significant (McNemar p = 0.5). The messages were easier than the hard test, were written knowing the 2B's weak spot, and mostly repeat 25 situations in four languages. The final PaisaParse 2B also scores 100 here.

**The fault we found and fixed.** The first 2B flagged all 55 of the bank's own fraud warnings in `test` ("Beware of fraud! We never ask for your OTP") as scams. Our training data had none: the only wording per language had been held out for the test. We fixed a rule and a new 60-message test first, then added 520 genuine warnings and 240 scams that pose as warnings, in other wordings, and retrained once with the same settings. It passed all three conditions.

| | First 2B | PaisaParse 2B | 4B, without the fix | 4B, with the fix |
|---|---|---|---|---|
| `warning_test` (60), every field right | 28 | **57** | 33 | 60 |
| Genuine warnings flagged as scams, of 40 | 32 | **3** | 26 | 0 |
| Scams posing as warnings caught, of 20 | 20 | 20 | 20 | 20 |
| `hard_test` (152), every field right | 129 | **130** | 134 | 142 |
| `hard_test`, genuine messages flagged as scams, of 125 | 4 | **2** | 3 | 1 |

The same person wrote the new training messages and `warning_test`, so it shows the fault is much smaller, not how real warnings would score. The one-message gain on the hard test is not meaningful.

**The 4B with the same fix.** We then retrained the 4B on the same messages, with a rule written first: it would replace the 2B only if it also reached 98% on the 600 unseen-template messages. It got 584 (97.3%), four short, so the 2B stays the main model. The 4B is still the more accurate of the two on the hard test: 142 of 152 against 130 (McNemar p = 0.004). On the fresh test it got 96 of 100 against the 2B's 100, with 2 false alarms (p = 0.13). It is about twice the size. We release both.

**Scam flags.** On the hard test PaisaParse caught all 27 scams, and 93.1% of its flags were correct. Show the flag as a warning, and never use it to block a message.

More detail: [by language](results/charts/by_language.png), [by field](results/charts/by_field.png), [all numbers](results/metrics.json).
<!-- RESULTS:END -->

## How it works

```mermaid
flowchart LR
  A[Templates<br/>exact labels] --> B[Adaptive Data<br/>rewrites in 4 languages]
  B --> C[Checker<br/>drops changed facts]
  A --> D[Training set]
  C --> D
  D --> E[AutoScientist<br/>LoRA training]
  E --> F[Scored against the base model<br/>on unseen tests]
```

1. **Labels that are right by construction.** `generator/` fills 206 training templates. A field gets a value only if its slot is in the template.
2. **Variety from Adaptive Data.** Each message is rewritten in another style, and often in another language. The platform writes only the SMS; the label always stays ours.
3. **Every rewrite is checked.** `generator/verify.py` drops a rewrite if an amount, date, name or reference changed, or if a new number appeared. It kept 12,314 of 12,400.
4. **Training on AutoScientist**, plus a local run on a 6 GB laptop GPU for comparison.
5. **Honest scoring.** The baseline is the same base model with the full rules and five worked examples. Differences are tested with an exact McNemar test.

### What the first pilot taught us

Our first 200-row Adaptive Data pilot treated each SMS as a question. It turned messages into tasks such as "Analyze the following text" and replaced the JSON with essays. The checker passed 98.5% of those rows, because the original values were still in the text. We changed the request so the new SMS is the *answer*, and made the checker reject wrappers, overlong text and invented numbers.

### Two more mistakes we caught

- **A leaky selection set.** Our first set for choosing a model held rewrites of messages that also had rewrites in training, and a model scored 99.5% on it. We threw it away and built one from messages with no relative in the training data.
- **Too few training steps.** AutoScientist packs several hundred of these short messages into one step, so three passes over 7,982 rows were only 63 steps. Ten passes over the full data at a higher learning rate and LoRA rank made it 280, and took the 2B from 71.7% to 84.9% on the hard test. That run also had more data, so we cannot say how much each change contributed.

## Test sets

| Set | Rows | What it tests |
|---|---|---|
| `test` | 600 | 84 templates, shops and people never seen in training |
| `val_adapted` | 398 | Rewrites of validation messages, used only to choose a model. Same templates as training, so it is easier |
| `hard_test` | 152 | Individually written messages in other formats, with genuine messages that look like scams |
| `fresh_test` | 100 | Written after the other scores were known, only to decide between the 2B and 4B |
| `warning_test` | 60 | Real fraud warnings against scams posing as warnings, written before the final retrain |

The hard test was finished before any model was run, and no model was trained on it. The final retrain had to score no worse on it than the first 2B.

## Run it

```bash
pip install -r requirements.txt
python -m pytest -q tests
python -m generator.generator          # build the data
python -m eval.hard_test_source
python -m eval.fresh_test_source
python -m eval.warning_test_source
python -m generator.warnings_fix
python -m eval.predict --run base_fewshot --mode fewshot
python -m train.train_local --out <adapter dir> --batch 2 --accum 4
python -m eval.predict --run finetuned --adapter <adapter dir>
python -m eval.evaluate --runs base_fewshot finetuned

# the released 2B and 4B
python -m eval.predict --run ft2b_warn --base Qwen/Qwen3.5-2B --adapter <2B adapter dir> --batch 8
python -m eval.predict --run ft4b_warn --base Qwen/Qwen3.5-4B --adapter <4B adapter dir> --batch 8 --four-bit
PAISAPARSE_BASE=Qwen/Qwen3.5-2B PAISAPARSE_ADAPTER=<2B adapter dir> python -m demo.app
```

The Adaption steps need an API key. Copy `.env.example` to `.env`, then see `platform_adaption/pipeline.py`. Paid steps need `--go`.

## Limits

- All messages are synthetic. Accuracy on real inboxes has not been measured.
- The hard test was written with AI assistance and has not been reviewed by native Hindi or Tamil speakers.
- The 2B can still flag a bank's own fraud warning as a scam: 3 of 40 in our test.
- It knows seven scam patterns. A message that is not flagged may still be a scam.
- This is a research project, not a fraud-prevention guarantee.

## Licence

Data: CC BY 4.0. Model adapters: Apache 2.0, like the Qwen base models.
