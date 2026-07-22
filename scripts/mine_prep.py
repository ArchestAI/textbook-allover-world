#!/usr/bin/env python3
"""Incremental mining backfill prep (docs/MINING.md §3½). No LLM, free.

After the corpus grows (new lane, or new events in an old lane), re-run
`mine_dump.py` (and `mine_dump.py --tag`) — inputs and join maps refresh, but lanes
whose event set changed no longer align with their old fleet outputs. This tool
closes the gap mechanically so fleets only ever do NEW work:

  prep (default)   for every input batch without a valid aligned output:
                     rows/events already resolved in the registries/sidecars
                       → work/prefill/<kind>/<batch>.json
                     genuinely new rows/events (fleet work)
                       → work/fleet/<kind>/<batch>.json
                   writes work/fleet-manifest.json (what to hand the fleets)
  --merge          prefill + work/fleet-out/<kind>/<batch>.json → work/out/<kind>/<batch>.json
                   (verifies alignment with the input batch; skips batches whose
                   fleet output hasn't arrived yet — re-run as they land)

Then: consolidate_mined.py --check --build · consolidate_stance.py --build ·
check_mining_parity.py must exit green.
"""
import argparse
import json
import pathlib
import sys
from collections import Counter, defaultdict

ROOT = pathlib.Path(__file__).resolve().parent.parent
MINED = ROOT / "data" / "mined"
WORK = MINED / "work"
KINDS = ("figures", "places", "stance-tag")


def load(p):
    return json.loads(p.read_text(encoding="utf-8"))


def dump(p, obj):
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(obj, ensure_ascii=False, indent=1), encoding="utf-8")


def registry_map(path, root_key):
    """(CC, surface) -> registry entry."""
    m = {}
    if not path.exists():
        return m
    for entry in load(path)[root_key]:
        for cc, forms in (entry.get("surface_forms") or {}).items():
            for s in forms:
                m.setdefault((cc, s), entry)
    return m


def prefill_row(kind, surface, entry):
    r = {"surface": surface, "canonical_en": entry["canonical_en"],
         "kind": entry["kind"], "confidence": "high"}
    if entry.get("wikidata"):
        r["wikidata"] = entry["wikidata"]
    if kind == "places":
        r["modern_country"] = entry.get("modern_country")
        r["ancient_names"] = entry.get("ancient_names") or []
        r["lat"], r["lon"] = entry.get("lat"), entry.get("lon")
    return r


def out_aligned(kind, in_path, out_path):
    if not out_path.exists():
        return False
    try:
        out = load(out_path)
    except json.JSONDecodeError:
        return False
    inp = load(in_path)
    if kind == "stance-tag":
        return isinstance(out, dict) and set(out.get("events", {})) == {e["id"] for e in inp}
    if not isinstance(out, list):
        return False
    return Counter(r.get("surface") for r in out if isinstance(r, dict)) == \
        Counter(r["surface"] for r in inp)


def prep():
    fig_reg = registry_map(MINED / "figures.json", "figures")
    pl_reg = registry_map(MINED / "places.json", "places")
    stance_reg = {}
    for f in sorted((MINED / "stance").glob("*.json")):
        stance_reg[f.stem.upper()] = load(f)["events"]

    manifest = []
    for kind in KINDS:
        for in_path in sorted((WORK / kind).glob("*.json")):
            name = in_path.name
            cc = name.split("-")[0].upper()
            if out_aligned(kind, in_path, WORK / "out" / kind / name):
                continue
            inp = load(in_path)
            if kind == "stance-tag":
                known = {e["id"]: stance_reg.get(cc, {})[e["id"]]
                         for e in inp if e["id"] in stance_reg.get(cc, {})}
                new = [e for e in inp if e["id"] not in known]
                if known:
                    dump(WORK / "prefill" / kind / name, {"events": known})
                if new:
                    dump(WORK / "fleet" / kind / name, new)
                    stale = WORK / "fleet-out" / kind / name
                    if stale.exists():
                        stale.unlink()  # 2026-07-22: stale outputs from prior passes caused phantom merge mismatches
                    manifest.append({"kind": kind, "batch": name, "cc": cc, "new": len(new),
                                     "fleet_file": f"data/mined/work/fleet/{kind}/{name}",
                                     "out_file": f"data/mined/work/fleet-out/{kind}/{name}"})
            else:
                reg = fig_reg if kind == "figures" else pl_reg
                known = [prefill_row(kind, r["surface"], reg[(cc, r["surface"])])
                         for r in inp if (cc, r["surface"]) in reg]
                new = [r for r in inp if (cc, r["surface"]) not in reg]
                if known:
                    dump(WORK / "prefill" / kind / name, known)
                if new:
                    dump(WORK / "fleet" / kind / name, new)
                    stale = WORK / "fleet-out" / kind / name
                    if stale.exists():
                        stale.unlink()
                    manifest.append({"kind": kind, "batch": name, "cc": cc, "new": len(new),
                                     "fleet_file": f"data/mined/work/fleet/{kind}/{name}",
                                     "out_file": f"data/mined/work/fleet-out/{kind}/{name}"})
            if not new and known:
                # fully resolvable mechanically — merge immediately
                merge_one(kind, in_path)

    dump(WORK / "fleet-manifest.json", manifest)
    by = defaultdict(lambda: [0, 0])
    for m in manifest:
        by[m["kind"]][0] += 1
        by[m["kind"]][1] += m["new"]
    for kind, (nb, rows) in sorted(by.items()):
        print(f"fleet work  {kind:11s} {nb:3d} batches / {rows} new rows|events")
    if not manifest:
        print("no fleet work — everything resolved mechanically or already aligned")
    print(f"manifest: data/mined/work/fleet-manifest.json")


def merge_one(kind, in_path):
    name = in_path.name
    pre_p = WORK / "prefill" / kind / name
    fleet_in = WORK / "fleet" / kind / name
    fleet_out = WORK / "fleet-out" / kind / name
    if fleet_in.exists() and not fleet_out.exists():
        return None  # fleet output not landed yet
    inp = load(in_path)
    if kind == "stance-tag":
        events = dict(load(pre_p)["events"]) if pre_p.exists() else {}
        if fleet_out.exists():
            events.update(load(fleet_out)["events"])
        want = {e["id"] for e in inp}
        if set(events) != want:
            return f"{kind}/{name}: id set mismatch after merge " \
                   f"(missing {sorted(want - set(events))[:3]}, extra {sorted(set(events) - want)[:3]})"
        dump(WORK / "out" / kind / name, {"country": name.split("-")[0].upper(), "events": events})
    else:
        rows = list(load(pre_p)) if pre_p.exists() else []
        if fleet_out.exists():
            rows += load(fleet_out)
        want = Counter(r["surface"] for r in inp)
        got = Counter(r.get("surface") for r in rows if isinstance(r, dict))
        if want != got:
            return f"{kind}/{name}: surface mismatch after merge " \
                   f"(missing {list((want - got))[:3]}, extra {list((got - want))[:3]})"
        dump(WORK / "out" / kind / name, rows)
    return "ok"


def merge():
    merged, waiting, bad = 0, 0, []
    for kind in KINDS:
        for in_path in sorted((WORK / kind).glob("*.json")):
            name = in_path.name
            if out_aligned(kind, in_path, WORK / "out" / kind / name):
                continue
            if not (WORK / "prefill" / kind / name).exists() and \
               not (WORK / "fleet" / kind / name).exists():
                continue  # never prepped (shouldn't happen)
            r = merge_one(kind, in_path)
            if r == "ok":
                merged += 1
            elif r is None:
                waiting += 1
            else:
                bad.append(r)
    print(f"merged {merged} batches; {waiting} awaiting fleet output")
    for b in bad:
        print(f"BAD   {b}")
    if bad:
        sys.exit(1)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--merge", action="store_true")
    args = ap.parse_args()
    merge() if args.merge else prep()
