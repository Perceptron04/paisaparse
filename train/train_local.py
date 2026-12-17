"""Local LoRA training on one small GPU. Used for the local reference run and ablations.

    python -m train.train_local --out C:/Users/me/.cache/paisaparse/local-lora --rows 6000 --epochs 2
"""
from __future__ import annotations

import argparse
import json
import math
import random
import time
from pathlib import Path

import paisaparse  # noqa: F401  (sets env before transformers loads)
import torch
from peft import LoraConfig, get_peft_model
from transformers import AutoModelForCausalLM, AutoTokenizer

from eval.predict import BASE_MODEL
from generator.generator import ROOT
from generator.verify import load_jsonl
from paisaparse.schema import dumps, train_messages


def encode(tok, row: dict) -> tuple[list[int], int]:
    """Token ids and prompt length; loss is computed on the answer only."""
    prompt = tok.apply_chat_template(train_messages(row["sms"]), tokenize=False, add_generation_prompt=True, enable_thinking=False)
    p = tok(prompt, add_special_tokens=False)["input_ids"]
    c = tok(dumps(row["label"]) + "<|im_end|>\n", add_special_tokens=False)["input_ids"]
    return p + c, len(p)


def collate(batch, pad: int, device):
    n = max(len(ids) for ids, _ in batch)
    ids = torch.full((len(batch), n), pad)
    mask = torch.zeros((len(batch), n), dtype=torch.long)
    labels = torch.full((len(batch), n), -100)
    for i, (x, p) in enumerate(batch):
        ids[i, :len(x)] = torch.tensor(x)
        mask[i, :len(x)] = 1
        labels[i, p:len(x)] = torch.tensor(x[p:])
    return dict(input_ids=ids.to(device), attention_mask=mask.to(device), labels=labels.to(device))


def answer_loss(model, batch) -> torch.Tensor:
    """Cross-entropy on answer tokens only. Skipping prompt logits saves gigabytes with a 248k vocabulary."""
    lm = model.get_base_model()
    hidden = lm.model(input_ids=batch["input_ids"], attention_mask=batch["attention_mask"], use_cache=False).last_hidden_state
    target = batch["labels"][:, 1:]
    keep = target != -100
    return torch.nn.functional.cross_entropy(lm.lm_head(hidden[:, :-1][keep]).float(), target[keep])


def batches(data, size: int, r: random.Random):
    """Shuffle, then bucket by length inside large chunks to limit padding."""
    idx = list(range(len(data)))
    r.shuffle(idx)
    out = []
    for i in range(0, len(idx), size * 32):
        chunk = sorted(idx[i:i + size * 32], key=lambda j: len(data[j][0]))
        out += [chunk[k:k + size] for k in range(0, len(chunk), size)]
    r.shuffle(out)
    return out


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--train-file", default="train.jsonl")
    ap.add_argument("--rows", type=int, default=6000)
    ap.add_argument("--langs", nargs="*")
    ap.add_argument("--epochs", type=float, default=2)
    ap.add_argument("--batch", type=int, default=4)
    ap.add_argument("--accum", type=int, default=2)
    ap.add_argument("--lr", type=float, default=2e-4)
    ap.add_argument("--rank", type=int, default=16)
    ap.add_argument("--max-steps", type=int)
    a = ap.parse_args()
    torch.manual_seed(0)
    r = random.Random(0)
    tok = AutoTokenizer.from_pretrained(BASE_MODEL)
    model = AutoModelForCausalLM.from_pretrained(BASE_MODEL, dtype=torch.bfloat16).to("cuda")
    model.config.use_cache = False
    model = get_peft_model(model, LoraConfig(r=a.rank, lora_alpha=2 * a.rank, lora_dropout=0.05,
                                             target_modules="all-linear", task_type="CAUSAL_LM"))
    for p in model.parameters():  # LoRA weights in fp32 for stable optimisation
        if p.requires_grad:
            p.data = p.data.float()
    model.print_trainable_parameters()

    rows = [x for x in load_jsonl(ROOT / "data/final" / a.train_file) if not a.langs or x["lang"] in a.langs][: a.rows]
    data = [encode(tok, x) for x in rows]
    val = [encode(tok, x) for x in load_jsonl(ROOT / "data/final/val.jsonl")[:200]]
    per_epoch = math.ceil(len(data) / a.batch)
    total = min(int(per_epoch * a.epochs) // a.accum, a.max_steps or 10**9)
    opt = torch.optim.AdamW([p for p in model.parameters() if p.requires_grad], lr=a.lr, weight_decay=0.01)
    warm = max(1, total // 20)
    sched = torch.optim.lr_scheduler.LambdaLR(
        opt, lambda s: min((s + 1) / warm, 0.5 * (1 + math.cos(math.pi * min(1, s / max(1, total)))) + 0.02))
    log, step, micro, t0, running, since = [], 0, 0, time.time(), 0.0, 0
    model.train()
    while step < total:
        for b in batches(data, a.batch, r):
            with torch.autocast("cuda", dtype=torch.bfloat16):
                loss = answer_loss(model, collate([data[j] for j in b], tok.pad_token_id, "cuda")) / a.accum
            loss.backward()
            running += loss.item()
            micro += 1
            if micro % a.accum:
                continue
            torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0)
            opt.step()
            sched.step()
            opt.zero_grad(set_to_none=True)
            step += 1
            since += 1
            if step % 20 == 0 or step == total:
                log.append({"step": step, "loss": round(running / since, 5), "seconds": round(time.time() - t0)})
                print(f"step {step}/{total} loss {log[-1]['loss']} {log[-1]['seconds']}s "
                      f"mem {torch.cuda.max_memory_allocated() / 1e9:.1f}GB", flush=True)
                running, since = 0.0, 0
            if step >= total:
                break
    model.eval()
    with torch.inference_mode(), torch.autocast("cuda", dtype=torch.bfloat16):
        losses = [answer_loss(model, collate(val[i:i + 8], tok.pad_token_id, "cuda")).item() for i in range(0, len(val), 8)]
    out = Path(a.out)
    model.save_pretrained(out)
    tok.save_pretrained(out)
    info = {"base": BASE_MODEL, "args": {**vars(a), "out": out.name}, "train_rows": len(rows), "optimizer_steps": step,
            "val_loss": round(sum(losses) / len(losses), 5), "seconds": round(time.time() - t0), "log": log}
    for path in (out / "training_log.json", ROOT / f"results/train_{out.name}.json"):
        path.write_text(json.dumps(info, indent=2), encoding="utf-8")
    print("val_loss", info["val_loss"], "saved", out)


if __name__ == "__main__":
    main()
