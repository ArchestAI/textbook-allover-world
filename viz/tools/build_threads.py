"""Build small, per-topic reading bundles from the staged site's public files."""
import json
from pathlib import Path
import re
import sys


def load(path):
    return json.loads(path.read_text(encoding="utf-8"))


def main(site):
    skeleton = load(site / "data/skeleton.json")
    topics = {k["key"]: [] for k in skeleton["alignKeys"]}
    for event in skeleton["events"]:
        link = event.get("alignment") or {}
        for key in [link.get("global_key"), *(link.get("also") or [])]:
            if key in topics:
                topics[key].append(event["id"])

    for root in [site / "data", *sorted((site / "i18n").iterdir())]:
        if not (root / "detail").is_dir():
            continue
        records = {}
        for country in skeleton["countries"]:
            records.update(load(root / "detail" / (country["code"] + ".json")))
        out = root / "threads"
        out.mkdir(exist_ok=True)
        for key, ids in topics.items():
            if not re.fullmatch(r"[a-z0-9-]+", key):
                raise ValueError(key)
            # Translations can be partial. English detail is required.
            if root == site / "data" and not records.keys() >= set(ids):
                raise ValueError(f"Missing English records for {key}")
            bundle = {i: records[i] for i in ids if i in records}
            (out / (key + ".json")).write_text(
                json.dumps(bundle, ensure_ascii=False, separators=(",", ":")), encoding="utf-8"
            )


if __name__ == "__main__":
    main(Path(sys.argv[1]))
