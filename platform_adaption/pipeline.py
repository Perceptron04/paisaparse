"""Adaption platform pipeline: Adaptive Data -> verify -> AutoScientist -> adapter download.

Needs ADAPTION_API_KEY in the environment. Paid steps only print an estimate unless --go is given.

    python -m platform_adaption.pipeline models
    python -m platform_adaption.pipeline adapt --rows 2000            # estimate only
    python -m platform_adaption.pipeline adapt --rows 2000 --go       # run and download
    python -m generator.verify data/adapted/adapted.jsonl
    python -m platform_adaption.pipeline upload
    python -m platform_adaption.pipeline train --model Qwen/Qwen3.5-2B --tag qwen2b --go
    python -m platform_adaption.pipeline wait --tag qwen2b
    python -m platform_adaption.pipeline download --tag qwen2b --out <dir>
"""
from __future__ import annotations

import argparse
import json
import random
import tarfile
from pathlib import Path

from generator.generator import ROOT, write_jsonl
from generator.verify import load_jsonl
from paisaparse.schema import INSTRUCTION, dumps

STATE = ROOT / "results/adaption_runs.json"
COLUMNS = {"prompt": "prompt", "completion": "completion"}
# A raw dataset is stored with these names, and training must refer to them.
RAW_COLUMNS = {"prompt": "original_prompt", "completion": "original_completion"}
BLUEPRINT = """You write realistic Indian bank, card and UPI SMS used to train a parser and a fraud filter.
Reply with the text of one SMS and nothing else: no quotes, no markdown, no heading, no comment, no warning of your own.
Keep it short, under 300 characters, like a real SMS.
Never add, remove or change an amount, date, account digits, reference number, phone number, link or OTP.
Never add a balance, date, name or number that the original does not have.
Keep merchant and person names letter for letter, in the same script.
Keep the meaning: a failed payment stays failed, a debit stays a debit, a credit limit stays a credit limit, a suspicious message stays suspicious, a genuine notice stays genuine."""
LANG_NAME = {"en": "English", "hi-Latn": "Hinglish (Hindi in Latin letters, mixed with English)", "hi": "Hindi in Devanagari script", "ta": "Tamil script"}
STYLES = ["the terse, abbreviated style of a large private bank", "the formal style of a public sector bank", "the casual, friendly style of a payment app",
          "a different sentence order, with the account mentioned first", "a different sentence order, with the amount mentioned last",
          "very few words, almost no punctuation", "everyday spoken language a customer would use", "the style of a small co-operative bank"]


def rewrite_prompt(row: dict, r) -> tuple[str, str]:
    """Ask for a new SMS as the *completion*. Returns (prompt, target language)."""
    lang = row["lang"] if r.random() < .6 else r.choice([k for k in LANG_NAME if k != row["lang"]])
    return (f"Rewrite this SMS in {LANG_NAME[lang]}, using {r.choice(STYLES)}. Use clearly different wording from the original, "
            f"but keep every fact, number and name exactly.\n\nOriginal SMS: {row['sms']}"), lang


def state() -> dict:
    return json.loads(STATE.read_text(encoding="utf-8")) if STATE.exists() else {}


def save(**kw) -> None:
    STATE.parent.mkdir(exist_ok=True)
    STATE.write_text(json.dumps({**state(), **kw}, indent=2, default=str), encoding="utf-8")


def save_job(tag: str, info: dict) -> None:
    """One file per adaptation job, so parallel jobs cannot overwrite each other."""
    path = ROOT / f"results/adapt_jobs/{tag}.json"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(info, indent=2), encoding="utf-8")


def balanced(rows: list[dict], n: int) -> list[dict]:
    """First n rows, kept even across languages (the generator interleaves them)."""
    return rows[: n - n % 4]


def wait_for_rows(client, dataset_id: str, timeout: int = 3600):
    """Wait for an import. 'awaiting_input' is a normal resting state, not a failure."""
    import time
    end = time.time() + timeout
    while time.time() < end:
        s = client.datasets.get_status(dataset_id)
        if s.status == "failed":
            raise RuntimeError(f"dataset {dataset_id} failed: {s.error_data}")
        if s.row_count:
            return s
        time.sleep(5)
    raise TimeoutError(dataset_id)


def cmd_models(client, a) -> None:
    for m in client.autoscientist.list_models().models:
        print(f"{m.id:55} {m.training_types} {m.methods}")


def cmd_adapt(client, a) -> None:
    load = lambda name: load_jsonl(ROOT / f"data/final/{name}.jsonl")
    rows = load("train") + load("val") if a.source == "all" else balanced(load(a.source)[a.start:], a.rows)
    up = ROOT / f"data/adapted/{a.tag}.upload.jsonl"  # one file per job: parallel jobs must not share it
    r = random.Random(a.seed)
    asks = [(*rewrite_prompt(x, r), x) for x in rows]
    write_jsonl(up, [{"prompt": p} for p, _, _ in asks])
    write_jsonl(ROOT / f"data/adapted/{a.tag}.map.jsonl", [{**x, "ask": p, "lang": lang} for p, lang, x in asks])
    ds = client.datasets.upload_file(str(up), name=f"paisaparse-{a.tag}")
    got = wait_for_rows(client, ds.dataset_id).row_count
    if got != len(rows):
        raise SystemExit(f"platform has {got} rows but {len(rows)} were sent; not started")
    # Rephrasing would turn the SMS into some other task (seen in a pilot), so prompts stay as they are.
    kw = dict(column_mapping={"prompt": "prompt"},
              recipe_specification={"recipes": {"prompt_rephrase": False, "deduplication": False, "reasoning_traces": False}},
              brand_controls={"length": "minimal", "blueprint": BLUEPRINT, "hallucination_mitigation": False})
    if a.no_estimate:  # an estimate counts against the hourly launch limit; text rows cost 1 credit per 100
        credits = len(rows) / 100
    else:
        credits = client.datasets.adapt(ds.dataset_id, estimate=True, **kw).estimated_credits_consumed
    print(f"dataset {ds.dataset_id}: {len(rows)} rows, about {credits} credits", flush=True)
    info = {"dataset_id": ds.dataset_id, "rows": len(rows), "estimated_credits": credits}
    save_job(a.tag, info)
    if not a.go:
        return print("estimate only; add --go to run")
    if credits > a.max_credits:
        raise SystemExit(f"estimate is above --max-credits {a.max_credits}; not started")
    run = client.datasets.adapt(ds.dataset_id, **kw)
    out_id = run.dataset_id or ds.dataset_id
    info.update(run_id=run.run_id, output_dataset_id=out_id)
    save_job(a.tag, info)
    print("started; it now runs on Adaption's servers, so this computer may be switched off", flush=True)
    cmd_fetch(client, a)


def cmd_fetch(client, a) -> None:
    """Wait for a started adaptation job and download it. Safe to run again after a shutdown."""
    out_id = json.loads((ROOT / f"results/adapt_jobs/{a.tag}.json").read_text(encoding="utf-8"))["output_dataset_id"]
    done = client.datasets.wait_for_completion(out_id, timeout=8 * 3600)
    if done.status != "succeeded":
        raise SystemExit(f"adaptation ended as {done.status}")
    out = ROOT / f"data/adapted/{a.tag}.jsonl"
    client.datasets.download(out_id, file_format="jsonl").write_to_file(str(out))
    print("columns:", list(load_jsonl(out)[0]), "\nnext: python -m generator.verify", out)


def training_rows() -> list[dict]:
    """Seed rows plus every adapted row that passed verification."""
    rows = load_jsonl(ROOT / "data/final/train.jsonl")
    extra = ROOT / "data/final/train_adapted.jsonl"
    if extra.exists():
        have = {r["sms"] for r in rows}
        rows += [r for r in load_jsonl(extra) if r["sms"] not in have]
    warnings = ROOT / "data/final/train_warnings.jsonl"  # fraud warnings the first training set lacked
    if warnings.exists():
        rows += load_jsonl(warnings)
    return rows


def cmd_upload(client, a) -> None:
    """Upload the verified training rows once; every model trains on the same dataset."""
    rows = training_rows()
    up = ROOT / "data/adapted/autoscientist_train.jsonl"
    write_jsonl(up, [{"prompt": INSTRUCTION + r["sms"], "completion": dumps(r["label"])} for r in rows])
    # Raw mode: our labels reach training exactly as verified.
    ds = client.datasets.upload_file(str(up), name="paisaparse-train", processing_mode="raw", column_mapping=COLUMNS)
    wait_for_rows(client, ds.dataset_id)
    save(train_dataset_id=ds.dataset_id, train_rows=len(rows))
    print("dataset", ds.dataset_id, len(rows), "rows")


def run_path(tag: str) -> Path:
    return ROOT / f"results/autoscientist/{tag}.json"


def save_run(tag: str, **kw) -> None:
    path = run_path(tag)
    path.parent.mkdir(parents=True, exist_ok=True)
    old = json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}
    path.write_text(json.dumps({**old, **kw}, indent=2, default=str), encoding="utf-8")


def cmd_train(client, a) -> None:
    ds = state()["train_dataset_id"]
    rec = client.autoscientist.recommend_hyperparams(dataset_id=ds, model=a.model)
    print(rec.model_dump_json(indent=2, exclude_none=True))
    # The derived defaults (1 epoch, lr 1e-5) are tuned for general chat; strict JSON output needs more training.
    hp = {k: v for k, v in {"n_epochs": a.epochs, "learning_rate": a.lr, "batch_size": a.batch, "lora_r": a.rank,
                            "lora_alpha": a.rank and 2 * a.rank}.items() if v}
    if hp:
        hp["train_on_inputs"] = False
    print("overrides", hp)
    if not a.go:
        return print("not started; add --go to train (uses credits)")
    if run_path(a.tag).exists():
        raise SystemExit(f"{a.tag} was already started; use 'wait', or pick another --tag")
    run = client.autoscientist.create(dataset_id=ds, model=a.model, data_format="chat", column_mapping=RAW_COLUMNS, hyperparams=hp,
                                      max_iterations=a.iterations, target_win_rate=a.target,
                                      idempotency_key=f"paisaparse-{a.tag}")
    save_run(a.tag, run_id=run.id, model=run.model, rows=state().get("train_rows"), hyperparams={**rec.hyperparams.model_dump(exclude_none=True), **hp})
    print("started", run.id)


def cmd_status(client, a) -> None:
    for path in sorted((ROOT / "results/autoscientist").glob("*.json")):
        run = client.autoscientist.get(json.loads(path.read_text(encoding="utf-8"))["run_id"])
        save_run(path.stem, result=run.model_dump(mode="json", exclude_none=True))
        print(path.stem, run.status, "win rate", run.best_win_rate, f"iterations {run.iterations_completed:g}/{run.max_iterations:g}", run.error or "")


def cmd_wait(client, a) -> None:
    run = client.autoscientist.wait_for_completion(json.loads(run_path(a.tag).read_text(encoding="utf-8"))["run_id"], timeout=12 * 3600)
    save_run(a.tag, result=run.model_dump(mode="json", exclude_none=True))
    print(a.tag, run.status, "win rate", run.best_win_rate, "iterations", run.iterations_completed, run.error or "")


def to_text_model(folder: Path, base: str) -> None:
    """Rename adapter weights from the vision-language layout to the text-only one.

    The platform trains the full Qwen3.5 (text under `language_model.`). AutoModelForCausalLM has no such
    prefix, and PEFT only warns about unmatched weights, so the adapter would silently do nothing.
    """
    from safetensors.torch import load_file, save_file
    weights = folder / "adapter_model.safetensors"
    save_file({k.replace(".language_model.", "."): v for k, v in load_file(weights).items()}, weights, metadata={"format": "pt"})
    path = folder / "adapter_config.json"
    cfg = json.loads(path.read_text(encoding="utf-8"))
    cfg.update(base_model_name_or_path=base, exclude_modules=None)
    path.write_text(json.dumps(cfg, indent=2), encoding="utf-8")


def cmd_download(client, a) -> None:
    run = client.autoscientist.get(json.loads(run_path(a.tag).read_text(encoding="utf-8"))["run_id"])
    if run.status != "succeeded" or not run.download_available:
        raise SystemExit(f"not downloadable yet: {run.status}")
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    tgz = out / "best-checkpoint.tgz"
    with client.autoscientist.with_streaming_response.download(run.id) as response:
        response.stream_to_file(str(tgz))
    with open(tgz, "rb") as f:  # the platform sends zstd or gzip, whatever the file name says
        zstd = f.read(4) == b"\x28\xb5\x2f\xfd"
        f.seek(0)
        if zstd:
            import zstandard
            f = zstandard.ZstdDecompressor().stream_reader(f)
        with tarfile.open(fileobj=f, mode="r|" if zstd else "r:*") as t:
            t.extractall(out, filter="data")
    tgz.unlink()
    found = [str(p.parent) for p in out.rglob("adapter_config.json")]
    for folder in found:
        to_text_model(Path(folder), run.model)
    print("adapter:", found or f"none found, full weights in {out}")


def main() -> None:
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("models")
    p = sub.add_parser("adapt")
    p.add_argument("--rows", type=int, default=2000)
    p.add_argument("--start", type=int, default=0)
    p.add_argument("--seed", type=int, default=0)
    p.add_argument("--tag", default="adapted")
    p.add_argument("--source", default="train", choices=["train", "val", "all"])
    p.add_argument("--no-estimate", action="store_true")
    p.add_argument("--max-credits", type=float, default=400)
    p.add_argument("--go", action="store_true")
    p = sub.add_parser("train")
    p.add_argument("--model", required=True)
    p.add_argument("--tag", required=True)
    p.add_argument("--iterations", type=int, default=1)
    p.add_argument("--epochs", type=float)
    p.add_argument("--lr", type=float)
    p.add_argument("--batch", type=int, help="the platform accepts only 8 for Qwen3.5 and packs several hundred SMS per step; raise --epochs for more steps")
    p.add_argument("--rank", type=int)
    p.add_argument("--target", type=float, default=0.95)
    p.add_argument("--go", action="store_true")
    p = sub.add_parser("fetch")
    p.add_argument("--tag", default="adapted")
    sub.add_parser("upload")
    sub.add_parser("status")
    p = sub.add_parser("wait")
    p.add_argument("--tag", required=True)
    p = sub.add_parser("download")
    p.add_argument("--tag", required=True)
    p.add_argument("--out", required=True)
    a = ap.parse_args()
    from adaption import Adaption
    globals()[f"cmd_{a.cmd}"](Adaption(), a)


if __name__ == "__main__":
    main()
