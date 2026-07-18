#!/usr/bin/env python3
"""The "a lane is not landed until mined" gate (docs/MINING.md; PLAYBOOK §4). No LLM, free.

Checks the mined layer covers the verified corpus, per lane:
  stance   every event id in data/extracted/** has an entry in data/mined/stance/<cc>.json
  figures  every actor surface form appears in figures.json surface_forms[cc]
  places   every location surface form appears in places.json surface_forms[cc]
Also flags stale coverage (mined ids/surfaces the corpus no longer contains).

Exit 0 = parity (lane may be declared landed). Exit 1 = gaps. Exit 2 = mined layer absent.
"""
import json
import pathlib
import sys
from collections import defaultdict

ROOT = pathlib.Path(__file__).resolve().parent.parent
MINED = ROOT / "data" / "mined"


def corpus():
    ids, actors, locs = defaultdict(set), defaultdict(set), defaultdict(set)
    for f in sorted((ROOT / "data" / "extracted").rglob("*.json")):
        for e in json.loads(f.read_text(encoding="utf-8"))["events"]:
            cc = e["country"]
            ids[cc].add(e["id"])
            actors[cc].update(e.get("actors") or [])
            locs[cc].update(e.get("location") or [])
    return ids, actors, locs


def registry_surfaces(path, root_key):
    """(cc, surface) coverage from figures.json / places.json."""
    cov = defaultdict(set)
    if not path.exists():
        return None
    for entry in json.loads(path.read_text(encoding="utf-8"))[root_key]:
        for cc, forms in (entry.get("surface_forms") or {}).items():
            cov[cc].update(forms)
    return cov


def main():
    ids, actors, locs = corpus()
    if not MINED.exists():
        print("no data/mined/ layer at all")
        sys.exit(2)

    stance_cov = {}
    for f in sorted((MINED / "stance").glob("*.json")):
        stance_cov[f.stem.upper()] = set(
            json.loads(f.read_text(encoding="utf-8"))["events"].keys())
    fig_cov = registry_surfaces(MINED / "figures.json", "figures") or defaultdict(set)
    pl_cov = registry_surfaces(MINED / "places.json", "places") or defaultdict(set)

    gaps = 0
    print(f"{'lane':5s} {'events':>7s} {'stance-gap':>10s} {'actor-gap':>10s} {'place-gap':>10s}")
    for cc in sorted(ids):
        sg = ids[cc] - stance_cov.get(cc, set())
        ag = actors[cc] - fig_cov.get(cc, set())
        pg = locs[cc] - pl_cov.get(cc, set())
        gaps += bool(sg) + bool(ag) + bool(pg)
        mark = "" if not (sg or ag or pg) else "   ← UNMINED"
        print(f"{cc:5s} {len(ids[cc]):7d} {len(sg):10d} {len(ag):10d} {len(pg):10d}{mark}")

    stale = []
    for cc, tagged in stance_cov.items():
        extra = tagged - ids.get(cc, set())
        if extra:
            stale.append(f"stance/{cc.lower()}: {len(extra)} stale ids (e.g. {sorted(extra)[:3]})")
    for name, cov, live in (("figures", fig_cov, actors), ("places", pl_cov, locs)):
        for cc, forms in cov.items():
            extra = forms - live.get(cc, set())
            if extra:
                stale.append(f"{name}/{cc}: {len(extra)} stale surfaces (e.g. {sorted(extra)[:2]})")
    for s in stale:
        print(f"STALE  {s}")

    if gaps:
        print(f"\nNOT LANDED: {gaps} lane-dimension gaps — backfill path: docs/MINING.md §3½ "
              f"(mine_dump.py → mine_prep.py → fleets → mine_prep.py --merge → consolidate)")
        sys.exit(1)
    print("\nparity: every verified event stance-tagged, every surface resolved"
          + (" (stale coverage noted above — rebuild registries to clear)" if stale else ""))


if __name__ == "__main__":
    main()
