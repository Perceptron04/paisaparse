"""Exercise the paid platform steps against a fake client, so bugs never cost credits."""
from types import SimpleNamespace as NS
from unittest.mock import MagicMock

import pytest

from generator.generator import generate, pools, write_jsonl
from platform_adaption import pipeline


@pytest.fixture
def client(tmp_path, monkeypatch):
    monkeypatch.setattr(pipeline, "ROOT", tmp_path)
    monkeypatch.setattr(pipeline, "STATE", tmp_path / "results/state.json")
    write_jsonl(tmp_path / "data/final/train.jsonl", generate(40, pools()[0], seed=3))
    c = MagicMock()
    c.datasets.upload_file.return_value = NS(dataset_id="d1")
    c.datasets.get_status.return_value = NS(status="awaiting_input", row_count=40, error_data=None)
    c.datasets.adapt.return_value = NS(estimated_credits_consumed=50, estimated_minutes=3, run_id="r1", dataset_id="d1")
    c.datasets.wait_for_completion.return_value = NS(status="succeeded")
    c.datasets.get_evaluation.return_value = NS(quality=None)
    c.datasets.download.return_value.write_to_file.side_effect = lambda p: write_jsonl(pipeline.Path(p), [{"prompt": "x"}])
    return c


def args(**kw):
    return NS(**{"epochs": None, "lr": None, "rank": None, "batch": None, "rows": 40, "start": 0, "seed": 0, "tag": "t", "source": "train", "no_estimate": False, "go": False, "max_credits": 100, "model": "m", "iterations": 1, "target": .9, **kw})


def test_adapt_without_go_only_estimates(client):
    pipeline.cmd_adapt(client, args())
    assert [c.kwargs.get("estimate") for c in client.datasets.adapt.call_args_list] == [True]


def test_adapt_stops_above_credit_cap(client):
    with pytest.raises(SystemExit):
        pipeline.cmd_adapt(client, args(go=True, max_credits=10))
    assert client.datasets.adapt.call_count == 1


def test_adapt_go_runs_and_downloads(client):
    pipeline.cmd_adapt(client, args(go=True))
    assert client.datasets.adapt.call_count == 2
    assert '"run_id": "r1"' in (pipeline.ROOT / "results/adapt_jobs/t.json").read_text()


def test_train_needs_go_and_never_starts_twice(client):
    rec = client.autoscientist.recommend_hyperparams.return_value
    rec.model_dump_json.return_value, rec.hyperparams.model_dump.return_value = "{}", {}
    pipeline.cmd_upload(client, args())
    assert client.datasets.upload_file.call_args.kwargs["processing_mode"] == "raw"
    pipeline.cmd_train(client, args())
    client.autoscientist.create.assert_not_called()
    run = client.autoscientist.create.return_value
    run.id, run.model = "a1", "m"
    pipeline.cmd_train(client, args(go=True, epochs=3, lr=1e-4))
    sent = client.autoscientist.create.call_args.kwargs
    assert sent["dataset_id"] == "d1"
    assert sent["column_mapping"] == {"prompt": "original_prompt", "completion": "original_completion"}
    assert sent["hyperparams"] == {"n_epochs": 3, "learning_rate": 1e-4, "train_on_inputs": False}
    with pytest.raises(SystemExit):
        pipeline.cmd_train(client, args(go=True))
    assert client.autoscientist.create.call_count == 1


def test_adapter_is_renamed_for_the_text_only_model(tmp_path):
    import json

    import torch
    from safetensors.torch import load_file, save_file
    save_file({"base_model.model.model.language_model.layers.0.mlp.up_proj.lora_A.weight": torch.ones(2, 2)},
              tmp_path / "adapter_model.safetensors")
    (tmp_path / "adapter_config.json").write_text(json.dumps({"base_model_name_or_path": "x", "exclude_modules": ["model.visual"]}))
    pipeline.to_text_model(tmp_path, "Qwen/Qwen3.5-2B")
    assert list(load_file(tmp_path / "adapter_model.safetensors")) == ["base_model.model.model.layers.0.mlp.up_proj.lora_A.weight"]
    assert json.loads((tmp_path / "adapter_config.json").read_text())["base_model_name_or_path"] == "Qwen/Qwen3.5-2B"
