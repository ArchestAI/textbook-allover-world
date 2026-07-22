#!/usr/bin/env python3
"""Validate stance-tag fleet outputs and consolidate → data/mined/stance/<cc>.json.

Gate (mechanical, no LLM):
  - every event id of the input batch present in the output, no invented ids
  - upholds ⊆ virtue keys, condemns ⊆ vice keys (parsed live from schema/values.md)
  - advocates, when present, is a non-empty string
Prints PASS/FAIL per batch; --build writes per-lane sidecars and a corpus summary.
"""
import argparse
import datetime
import json
import pathlib
import re
import sys
from collections import Counter, defaultdict

ROOT = pathlib.Path(__file__).resolve().parent.parent
WORK = ROOT / "data" / "mined" / "work"
VOCAB_VERSION = 2


def load_vocab():
    """Parse the two tables of schema/values.md → (virtues, vices)."""
    text = (ROOT / "schema" / "values.md").read_text(encoding="utf-8")
    virtues, vices = [], []
    section = None
    for line in text.splitlines():
        if line.startswith("## Virtues"):
            section = virtues
        elif line.startswith("## Vices"):
            section = vices
        elif line.startswith("## "):
            section = None
        elif section is not None:
            m = re.match(r"\|\s*`([a-z0-9-]+)`\s*\|", line)
            if m:
                section.append(m.group(1))
    assert virtues and vices, "failed to parse schema/values.md tables"
    return set(virtues), set(vices)


def check_all(virtues, vices):
    ok, failed = {}, []
    for in_path in sorted((WORK / "stance-tag").glob("*.json")):
        out_path = WORK / "out" / "stance-tag" / in_path.name
        problems = []
        if not out_path.exists():
            failed.append((in_path.name, ["output missing"]))
            continue
        try:
            out = json.loads(out_path.read_text(encoding="utf-8"))
            events = out["events"]
        except Exception as e:
            failed.append((in_path.name, [f"invalid JSON/shape: {e}"]))
            continue
        want = {e["id"] for e in json.loads(in_path.read_text(encoding="utf-8"))}
        got = set(events)
        if want - got:
            problems.append(f"missing ids: {sorted(want - got)[:5]}")
        if got - want:
            problems.append(f"invented ids: {sorted(got - want)[:5]}")
        for eid, s in events.items():
            bad_u = [k for k in s.get("upholds", []) if k not in virtues]
            bad_c = [k for k in s.get("condemns", []) if k not in vices]
            if bad_u:
                problems.append(f"{eid}: unknown/misplaced upholds {bad_u}")
            if bad_c:
                problems.append(f"{eid}: unknown/misplaced condemns {bad_c}")
            adv = s.get("advocates")
            if adv is not None and (not isinstance(adv, str) or not adv.strip()):
                problems.append(f"{eid}: empty advocates")
        if problems:
            failed.append((in_path.name, problems[:6]))
        else:
            ok[in_path.name] = events
    return ok, failed


def build(ok):
    by_cc = defaultdict(dict)
    for name, events in ok.items():
        cc = name.split("-")[0].upper()
        by_cc[cc].update(events)
    outdir = ROOT / "data" / "mined" / "stance"
    outdir.mkdir(parents=True, exist_ok=True)
    total = Counter()
    key_counts = defaultdict(Counter)
    for cc, events in sorted(by_cc.items()):
        clean = {}
        for eid, s in sorted(events.items()):
            rec = {"upholds": s.get("upholds", []), "condemns": s.get("condemns", [])}
            if s.get("advocates"):
                rec["advocates"] = s["advocates"].strip()
            if s.get("values_proposed"):
                rec["values_proposed"] = s["values_proposed"]
            clean[eid] = rec
            total["events"] += 1
            total["with_upholds"] += bool(rec["upholds"])
            total["with_condemns"] += bool(rec["condemns"])
            total["with_advocates"] += "advocates" in rec
            for k in rec["upholds"]:
                key_counts[k][cc] += 1
            for k in rec["condemns"]:
                key_counts[k][cc] += 1
        (outdir / f"{cc.lower()}.json").write_text(json.dumps({
            "meta": {"generated": datetime.date.today().isoformat(),
                     "model": "sonnet fleet + gate",
                     "vocab_version": VOCAB_VERSION, "status": "tagged"},
            "events": clean,
        }, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"stance sidecars written for {len(by_cc)} lanes: "
          f"{total['events']} events, {total['with_upholds']} uphold, "
          f"{total['with_condemns']} condemn, {total['with_advocates']} advocate")
    print("\nkey coverage (events tagged, lanes):")
    for k, c in sorted(key_counts.items(), key=lambda kv: -sum(kv[1].values())):
        print(f"  {k:26s} {sum(c.values()):4d} events in {len(c)} lanes")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--build", action="store_true")
    ap.add_argument("--allow-partial", action="store_true")
    args = ap.parse_args()
    virtues, vices = load_vocab()
    ok, failed = check_all(virtues, vices)
    for name, problems in failed:
        print(f"FAIL  {name}")
        for p in problems:
            print(f"      - {p}")
    print(f"{len(ok)} batches valid, {len(failed)} invalid/missing")
    if failed and not args.build:
        sys.exit(1)
    if args.build:
        if failed and not args.allow_partial:
            sys.exit("refusing to build with invalid batches")
        build(ok)
