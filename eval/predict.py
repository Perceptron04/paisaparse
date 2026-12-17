"""Run a model over an eval split and save raw outputs.

    python -m eval.predict --run base_fewshot --mode fewshot --splits test hard_test
    python -m eval.predict --run finetuned --adapter <dir> --splits test hard_test
"""
from __future__ import annotations

import argparse
import json
import time
from pathlib import Path

import paisaparse  # noqa: F401  (sets env before transformers loads)
import torch
from transformers import AutoModelForCausalLM, AutoTokenizer

from generator.generator import ROOT, write_jsonl
from generator.verify import load_jsonl
from paisaparse.schema import baseline_messages, parse_output, train_messages

BASE_MODEL = "Qwen/Qwen3.5-0.8B"


def load(adapter: str | None = None, base: str = BASE_MODEL, four_bit: bool = False):
    device = "cuda" if torch.cuda.is_available() else "cpu"
    dtype = torch.bfloat16 if device == "cuda" else torch.float32
    tok = AutoTokenizer.from_pretrained(base, padding_side="left")
    tok.pad_token = tok.pad_token or tok.eos_token
    if four_bit:  # lets a 4B model fit on a 6 GB card
        from transformers import BitsAndBytesConfig
        quant = BitsAndBytesConfig(load_in_4bit=True, bnb_4bit_quant_type="nf4", bnb_4bit_compute_dtype=dtype)
        model = AutoModelForCausalLM.from_pretrained(base, quantization_config=quant, device_map={"": 0})
    else:
        model = AutoModelForCausalLM.from_pretrained(base, dtype=dtype).to(device)
    if adapter:
        from peft import PeftModel
        import warnings
        with warnings.catch_warnings():  # unmatched adapter weights must stop the run, not score the base model
            warnings.filterwarnings("error", message=".*missing adapter keys.*")
            model = PeftModel.from_pretrained(model, adapter)
        model = model if four_bit else model.merge_and_unload()
    return tok, model.eval()


def prompt_text(tok, sms: str, mode: str) -> str:
    msgs = train_messages(sms) if mode == "short" else baseline_messages(sms, fewshot=mode == "fewshot")
    return tok.apply_chat_template(msgs, tokenize=False, add_generation_prompt=True, enable_thinking=False)


@torch.inference_mode()
def generate(tok, model, texts: list[str], max_new_tokens: int = 220) -> list[str]:
    enc = tok(texts, return_tensors="pt", padding=True, add_special_tokens=False).to(model.device)
    out = model.generate(**enc, max_new_tokens=max_new_tokens, do_sample=False, pad_token_id=tok.pad_token_id)
    return tok.batch_decode(out[:, enc["input_ids"].shape[1]:], skip_special_tokens=True)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--run", required=True)
    ap.add_argument("--adapter")
    ap.add_argument("--base", default=BASE_MODEL)
    ap.add_argument("--mode", choices=["short", "rules", "fewshot"], default="short")
    ap.add_argument("--splits", nargs="+", default=["test", "hard_test"])
    ap.add_argument("--batch", type=int, default=16)
    ap.add_argument("--limit", type=int)
    ap.add_argument("--four-bit", action="store_true")
    a = ap.parse_args()
    tok, model = load(a.adapter, a.base, a.four_bit)
    for split in a.splits:
        rows = load_jsonl(ROOT / f"data/final/{split}.jsonl")[: a.limit]
        texts = {r["id"]: prompt_text(tok, r["sms"], a.mode) for r in rows}
        order = sorted(texts, key=lambda i: len(texts[i]))  # similar lengths together = little padding
        raw: dict[str, str] = {}
        t0 = time.time()
        for i in range(0, len(order), a.batch):
            ids = order[i:i + a.batch]
            raw.update(zip(ids, generate(tok, model, [texts[j] for j in ids])))
            print(f"{split} {len(raw)}/{len(rows)} {time.time() - t0:.0f}s", flush=True)
        write_jsonl(ROOT / f"results/preds/{a.run}.{split}.jsonl",
                    [{"id": r["id"], "raw": raw[r["id"]], "pred": parse_output(raw[r["id"]])} for r in rows])
        meta = {"run": a.run, "split": split, "base": a.base, "adapter": Path(a.adapter).name if a.adapter else None,
                "prompt_mode": a.mode, "rows": len(rows), "seconds": round(time.time() - t0, 1), "decoding": "greedy", "four_bit": a.four_bit}
        (ROOT / f"results/preds/{a.run}.{split}.meta.json").write_text(json.dumps(meta, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()
