#!/usr/bin/env python3
"""Dump work files for the mining-layer fleets (docs/MINING.md §3-4).

Reads the verified corpus (data/extracted/**), never modifies it. Writes:
  data/mined/work/figures/<cc>-<n>.json   actor surface forms to normalize (batched)
  data/mined/work/places/<cc>-<n>.json    location surface forms to normalize (batched)
  data/mined/work/stance-discovery/<cc>.json  stratified event sample per lane
  data/mined/work/stance-tag/<cc>-<n>.json    full event batches for stance tagging
                                              (--tag mode, run after schema/values.md exists)
Also writes surface→event-id join maps the consolidator uses:
  data/mined/work/join-actors.json, join-locations.json
"""
import json
import pathlib
import sys
from collections import defaultdict

ROOT = pathlib.Path(__file__).resolve().parent.parent
WORK = ROOT / "data" / "mined" / "work"
BATCH = 200          # normalization rows per agent (haiku-sized)
TAG_BATCH = 40       # events per stance-tagging agent (sonnet-sized)
DISCOVERY_PER_LANE = 30


def load_corpus():
    events = []
    for f in sorted((ROOT / "data" / "extracted").rglob("*.json")):
        events += json.loads(f.read_text(encoding="utf-8"))["events"]
    return events


def dump_batched(kind, rows_by_cc):
    outdir = WORK / kind
    outdir.mkdir(parents=True, exist_ok=True)
    files = []
    for cc, rows in sorted(rows_by_cc.items()):
        rows = sorted(rows, key=lambda r: r["surface"])
        for i in range(0, len(rows), BATCH):
            p = outdir / f"{cc.lower()}-{i // BATCH + 1}.json"
            p.write_text(json.dumps(rows[i:i + BATCH], ensure_ascii=False, indent=1),
                         encoding="utf-8")
            files.append((str(p.relative_to(ROOT)), len(rows[i:i + BATCH])))
    return files


def event_brief(e, for_tagging=False):
    b = {
        "id": e["id"],
        "title": e["title"].get("en", ""),
        "date": (e.get("date") or {}).get("display") or str((e.get("date") or {}).get("start", "")),
        "summary_as_taught": e.get("summary_as_taught", ""),
        "framing_notes": e.get("framing_notes", ""),
        "themes": e.get("themes", []),
        "emphasis": e.get("emphasis"),
    }
    q = e.get("quote") or {}
    b["quote"] = q.get("translation_en") or q.get("text") or ""
    if for_tagging:
        b["subject"] = e.get("subject", "")
    return b


def main():
    tag_mode = "--tag" in sys.argv
    events = load_corpus()
    by_cc = defaultdict(list)
    for e in events:
        by_cc[e["country"]].append(e)

    if tag_mode:
        outdir = WORK / "stance-tag"
        outdir.mkdir(parents=True, exist_ok=True)
        files = []
        for cc, evs in sorted(by_cc.items()):
            evs = sorted(evs, key=lambda e: (e.get("date") or {}).get("start", 0))
            for i in range(0, len(evs), TAG_BATCH):
                p = outdir / f"{cc.lower()}-{i // TAG_BATCH + 1}.json"
                p.write_text(json.dumps([event_brief(e, True) for e in evs[i:i + TAG_BATCH]],
                                        ensure_ascii=False, indent=1), encoding="utf-8")
                files.append((str(p.relative_to(ROOT)), len(evs[i:i + TAG_BATCH])))
        print(f"stance-tag: {len(files)} batches / {sum(n for _, n in files)} events")
        for f, n in files:
            print(f"  {f}  ({n})")
        return

    # --- normalization work files: unique surface forms + disambiguation hints ---
    actor_rows, loc_rows = defaultdict(dict), defaultdict(dict)
    join_actors, join_locs = defaultdict(list), defaultdict(list)
    for e in events:
        cc = e["country"]
        title = e["title"].get("en", "")
        for a in e.get("actors") or []:
            r = actor_rows[cc].setdefault(a, {"surface": a, "country": cc, "hints": []})
            if len(r["hints"]) < 2 and title not in r["hints"]:
                r["hints"].append(title)
            join_actors[f"{cc}|{a}"].append(e["id"])
        for l in e.get("location") or []:
            r = loc_rows[cc].setdefault(l, {"surface": l, "country": cc, "hints": []})
            if len(r["hints"]) < 2 and title not in r["hints"]:
                r["hints"].append(title)
            join_locs[f"{cc}|{l}"].append(e["id"])

    WORK.mkdir(parents=True, exist_ok=True)
    (WORK / "join-actors.json").write_text(
        json.dumps(join_actors, ensure_ascii=False), encoding="utf-8")
    (WORK / "join-locations.json").write_text(
        json.dumps(join_locs, ensure_ascii=False), encoding="utf-8")

    fig_files = dump_batched("figures", {c: list(v.values()) for c, v in actor_rows.items()})
    pl_files = dump_batched("places", {c: list(v.values()) for c, v in loc_rows.items()})

    # --- stance discovery: stratified sample, evenly spaced over each lane's timeline ---
    outdir = WORK / "stance-discovery"
    outdir.mkdir(parents=True, exist_ok=True)
    for cc, evs in sorted(by_cc.items()):
        evs = sorted(evs, key=lambda e: (e.get("date") or {}).get("start", 0))
        n = min(DISCOVERY_PER_LANE, len(evs))
        step = len(evs) / n
        sample = [evs[int(i * step)] for i in range(n)]
        (outdir / f"{cc.lower()}.json").write_text(
            json.dumps([event_brief(e) for e in sample], ensure_ascii=False, indent=1),
            encoding="utf-8")

    print(f"figures: {len(fig_files)} batches / {sum(n for _, n in fig_files)} rows")
    print(f"places:  {len(pl_files)} batches / {sum(n for _, n in pl_files)} rows")
    print(f"discovery: {len(by_cc)} lanes × ≤{DISCOVERY_PER_LANE} events")
    for f, n in fig_files + pl_files:
        print(f"  {f}  ({n})")


if __name__ == "__main__":
    main()
