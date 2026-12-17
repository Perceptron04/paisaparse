"""Print the Adaption credit balance. Uses a free preprocessing quote on a tiny HTML file; starts nothing."""
import json
import time

from platform_adaption.pipeline import ROOT, save, state


def balance(client) -> float:
    ds = state().get("balance_probe_dataset_id")
    if not ds:
        path = ROOT / "data/adapted/balance_probe.html"
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text("<html><body><p>Balance probe.</p></body></html>", encoding="utf-8")
        ds = client.datasets.upload_file(str(path), name="balance-probe").dataset_id
        save(balance_probe_dataset_id=ds)
        time.sleep(5)
    q = client.datasets.get_preprocessing_credits(ds)
    return json.loads(q.model_dump_json(by_alias=True))


if __name__ == "__main__":
    from adaption import Adaption
    print(balance(Adaption()))
