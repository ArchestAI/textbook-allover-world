#!/usr/bin/env python3
"""Validate fleet outputs and consolidate them into the mined registries (docs/MINING.md).

  --check            validate every data/mined/work/out/{figures,places}/*.json against its
                     input batch (row alignment, required fields, enums, coord ranges).
                     Prints PASS/FAIL per batch; exit 1 if any batch is missing or invalid.
  --build            consolidate valid outputs → data/mined/figures.json + places.json,
                     joining event ids back via the join maps. Refuses to build on --check
                     failures unless --allow-partial.

Row-alignment rule: an output batch must contain exactly the input's surface strings
(same multiset). Order may differ; extra or missing surfaces fail the batch.
"""
import argparse
import json
import pathlib
import re
import sys
import unicodedata
from collections import Counter, defaultdict

ROOT = pathlib.Path(__file__).resolve().parent.parent
WORK = ROOT / "data" / "mined" / "work"
OUT = WORK / "out"

FIG_KINDS = {"person", "deity", "dynasty", "people", "state", "org", "other"}
PLACE_KINDS = {"city", "region", "country", "landmark", "river", "sea", "battle-site",
               "route", "other"}
# agents sometimes answer with reasonable kinds outside the enum — normalize, don't re-run
KIND_REMAP = {"island": "region", "territory": "region", "water": "sea", "strait": "sea",
              "lake": "sea", "mountain": "landmark", "desert": "region", "site": "landmark"}
CONF = {"high", "medium", "low"}
QID = re.compile(r"^Q[0-9]+$")


def slug(s):
    s = unicodedata.normalize("NFKD", s)
    s = "".join(c for c in s if not unicodedata.combining(c))
    s = re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")
    return s or "x"


def group_key(canonical):
    """Accent-insensitive grouping key: 'Tenochtitlán' and 'Tenochtitlan' are one
    entity (2026-07-19 audit: the accent split one of the most cross-referenced
    places into three records)."""
    s = unicodedata.normalize("NFKD", canonical.strip())
    return "".join(c for c in s if not unicodedata.combining(c)).casefold()


def check_batch(kind, in_path, out_path):
    """Returns (ok, problems, rows)."""
    problems = []
    if not out_path.exists():
        return False, ["output missing"], None
    try:
        rows = json.loads(out_path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as e:
        return False, [f"invalid JSON: {e}"], None
    if not isinstance(rows, list):
        return False, ["output not a JSON array"], None

    in_rows = json.loads(in_path.read_text(encoding="utf-8"))
    want = Counter(r["surface"] for r in in_rows)
    got = Counter(r.get("surface") for r in rows if isinstance(r, dict))
    if want != got:
        missing = list((want - got).keys())[:5]
        extra = list((got - want).keys())[:5]
        problems.append(f"surface mismatch: {len(rows)} rows vs {len(in_rows)} input; "
                        f"missing={missing} extra={extra}")

    kinds = FIG_KINDS if kind == "figures" else PLACE_KINDS
    for i, r in enumerate(rows):
        if not isinstance(r, dict):
            problems.append(f"row {i}: not an object"); continue
        if kind == "places" and r.get("kind") in KIND_REMAP:
            r["kind"] = KIND_REMAP[r["kind"]]
        if not r.get("canonical_en"):
            problems.append(f"row {i} ({r.get('surface','?')!r}): no canonical_en")
        if r.get("kind") not in kinds:
            problems.append(f"row {i} ({r.get('surface','?')!r}): bad kind {r.get('kind')!r}")
        if r.get("confidence") not in CONF:
            problems.append(f"row {i} ({r.get('surface','?')!r}): bad confidence")
        if r.get("wikidata") and not QID.match(str(r["wikidata"])):
            problems.append(f"row {i}: bad wikidata {r.get('wikidata')!r}")
        if kind == "places":
            lat, lon = r.get("lat"), r.get("lon")
            if (lat is None) != (lon is None):
                problems.append(f"row {i} ({r.get('surface','?')!r}): lat/lon must both be set or both null")
            if lat is not None and not (isinstance(lat, (int, float)) and -90 <= lat <= 90
                                        and isinstance(lon, (int, float)) and -180 <= lon <= 180):
                problems.append(f"row {i} ({r.get('surface','?')!r}): coord out of range")
    return not problems, problems[:8], rows


def check_all(verbose=True):
    ok_batches, failed = {}, []
    for kind in ("figures", "places"):
        for in_path in sorted((WORK / kind).glob("*.json")):
            out_path = OUT / kind / in_path.name
            ok, problems, rows = check_batch(kind, in_path, out_path)
            if ok:
                ok_batches[(kind, in_path.name)] = rows
                if verbose:
                    print(f"PASS  {kind}/{in_path.name}  ({len(rows)} rows)")
            else:
                failed.append((kind, in_path.name, problems))
                if verbose:
                    print(f"FAIL  {kind}/{in_path.name}")
                    for p in problems:
                        print(f"      - {p}")
    return ok_batches, failed


def prior_verification(path, root_key):
    """Wikidata verification survives rebuilds: carry verified state forward from the
    existing registry, keyed by grouping key (2026-07-21 — before this, every rebuild
    wiped verify_wikidata.py's work and forced a full re-verification)."""
    prior = {}
    if path.exists():
        for entry in json.loads(path.read_text(encoding="utf-8"))[root_key]:
            keep = {k: entry[k] for k in ("wikidata", "wikidata_verified", "wikidata_rejected",
                                          "wikidata_searched", "lat", "lon", "coord_source") if k in entry}
            if keep:
                prior[group_key(entry["canonical_en"])] = keep
    return prior


def build(ok_batches, allow_partial=False, failed=None):
    if failed and not allow_partial:
        sys.exit(f"refusing to build: {len(failed)} invalid batches (use --allow-partial)")

    join_actors = json.loads((WORK / "join-actors.json").read_text(encoding="utf-8"))
    join_locs = json.loads((WORK / "join-locations.json").read_text(encoding="utf-8"))
    prior_fig = prior_verification(ROOT / "data" / "mined" / "figures.json", "figures")
    prior_pl = prior_verification(ROOT / "data" / "mined" / "places.json", "places")

    # ---- figures ----
    groups = defaultdict(list)  # canonical_en (casefolded) -> [(cc, row)]
    for (kind, name), rows in ok_batches.items():
        if kind != "figures":
            continue
        cc = name.split("-")[0].upper()
        for r in rows:
            groups[group_key(r["canonical_en"])].append((cc, r))
    figures = []
    for _, members in sorted(groups.items()):
        canon = Counter(r["canonical_en"].strip() for _, r in members).most_common(1)[0][0]
        kind_ = Counter(r["kind"] for _, r in members).most_common(1)[0][0]
        qids = Counter(r["wikidata"] for _, r in members if r.get("wikidata"))
        surface_forms, events = defaultdict(list), defaultdict(set)
        notes = []
        for cc, r in members:
            if r["surface"] not in surface_forms[cc]:
                surface_forms[cc].append(r["surface"])
            for eid in join_actors.get(f"{cc}|{r['surface']}", []):
                events[cc].add(eid)
            if r.get("note"):
                notes.append(r["note"])
        fig = {
            "id": slug(canon),
            "canonical_en": canon,
            "kind": kind_,
            "surface_forms": dict(sorted(surface_forms.items())),
            "events": {c: sorted(v) for c, v in sorted(events.items())},
            "lanes": len(events),
            "mentions": sum(len(v) for v in events.values()),
        }
        if qids:
            fig["wikidata"] = qids.most_common(1)[0][0]
            if len(qids) > 1:
                fig["wikidata_conflict"] = sorted(qids)
        low = sum(1 for _, r in members if r["confidence"] == "low")
        if low == len(members):
            fig["confidence"] = "low"
        pv = prior_fig.get(group_key(canon))
        if pv and pv.get("wikidata_verified") and pv.get("wikidata") == fig.get("wikidata", pv.get("wikidata")):
            fig["wikidata"] = pv["wikidata"]
            fig["wikidata_verified"] = True
        elif pv and pv.get("wikidata_rejected") and fig.get("wikidata") == pv["wikidata_rejected"]:
            fig["wikidata_rejected"] = fig.pop("wikidata")
        elif pv and pv.get("wikidata_searched") and not fig.get("wikidata"):
            fig["wikidata_searched"] = True
        figures.append(fig)
    # id uniqueness (slug collisions across distinct canonicals)
    seen = Counter(f["id"] for f in figures)
    for f in figures:
        if seen[f["id"]] > 1:
            f["id"] = f"{f['id']}-{f['kind']}"
    figures.sort(key=lambda f: (-f["lanes"], -f["mentions"], f["id"]))
    (ROOT / "data" / "mined" / "figures.json").write_text(
        json.dumps({"figures": figures}, ensure_ascii=False, indent=1), encoding="utf-8")

    # ---- places ----
    groups = defaultdict(list)
    for (kind, name), rows in ok_batches.items():
        if kind != "places":
            continue
        cc = name.split("-")[0].upper()
        for r in rows:
            groups[group_key(r["canonical_en"])].append((cc, r))
    places = []
    for _, members in sorted(groups.items()):
        canon = Counter(r["canonical_en"].strip() for _, r in members).most_common(1)[0][0]
        kind_ = Counter(r["kind"] for _, r in members).most_common(1)[0][0]
        mc = Counter(r.get("modern_country") for _, r in members
                     if r.get("modern_country")).most_common(1)
        qids = Counter(r["wikidata"] for _, r in members if r.get("wikidata"))
        coords = [(r["lat"], r["lon"]) for _, r in members if r.get("lat") is not None]
        ancient = []
        surface_forms, events = defaultdict(list), defaultdict(set)
        for cc, r in members:
            for a in r.get("ancient_names") or []:
                if a and a not in ancient and a.strip().casefold() != canon.casefold():
                    ancient.append(a)
            if r["surface"] not in surface_forms[cc]:
                surface_forms[cc].append(r["surface"])
            for eid in join_locs.get(f"{cc}|{r['surface']}", []):
                events[cc].add(eid)
        pl = {
            "id": slug(canon),
            "canonical_en": canon,
            "kind": kind_,
            "modern_country": mc[0][0] if mc else None,
            "ancient_names": ancient,
            "lat": None, "lon": None,
            "surface_forms": dict(sorted(surface_forms.items())),
            "events": {c: sorted(v) for c, v in sorted(events.items())},
            "lanes": len(events),
        }
        if coords:
            lats, lons = sorted(c[0] for c in coords), sorted(c[1] for c in coords)
            lat, lon = lats[len(lats) // 2], lons[len(lons) // 2]
            spread = max(lats[-1] - lats[0], lons[-1] - lons[0])
            if spread > 1.5:
                pl["coord_conflict"] = [[round(a, 3), round(o, 3)] for a, o in coords]
            else:
                pl["lat"], pl["lon"] = round(lat, 3), round(lon, 3)
        if qids:
            pl["wikidata"] = qids.most_common(1)[0][0]
            if len(qids) > 1:
                pl["wikidata_conflict"] = sorted(qids)
        pv = prior_pl.get(group_key(canon))
        if pv and pv.get("wikidata_verified") and pv.get("wikidata") == pl.get("wikidata", pv.get("wikidata")):
            pl["wikidata"] = pv["wikidata"]
            pl["wikidata_verified"] = True
        elif pv and pv.get("wikidata_rejected") and pl.get("wikidata") == pv["wikidata_rejected"]:
            pl["wikidata_rejected"] = pl.pop("wikidata")
        elif pv and pv.get("wikidata_searched") and not pl.get("wikidata"):
            pl["wikidata_searched"] = True
            if pv.get("coord_source") == "wikidata" and pv.get("lat") is not None:
                pl["lat"], pl["lon"] = pv["lat"], pv["lon"]
                pl["coord_source"] = "wikidata"
                pl.pop("coord_conflict", None)
        places.append(pl)
    seen = Counter(p["id"] for p in places)
    for p in places:
        if seen[p["id"]] > 1:
            p["id"] = f"{p['id']}-{p['kind']}"
    places.sort(key=lambda p: (-p["lanes"], p["id"]))
    (ROOT / "data" / "mined" / "places.json").write_text(
        json.dumps({"places": places}, ensure_ascii=False, indent=1), encoding="utf-8")

    n_multi_f = sum(1 for f in figures if f["lanes"] >= 2)
    n_multi_p = sum(1 for p in places if p["lanes"] >= 2)
    n_geo = sum(1 for p in places if p["lat"] is not None)
    print(f"figures.json: {len(figures)} canonical figures "
          f"({n_multi_f} in ≥2 lanes; top: "
          f"{', '.join(f['canonical_en'] + ':' + str(f['lanes']) for f in figures[:8])})")
    print(f"places.json:  {len(places)} canonical places "
          f"({n_multi_p} in ≥2 lanes, {n_geo} geocoded)")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--build", action="store_true")
    ap.add_argument("--allow-partial", action="store_true")
    args = ap.parse_args()
    ok_batches, failed = check_all(verbose=True)
    print(f"\n{len(ok_batches)} batches valid, {len(failed)} invalid/missing")
    if args.build:
        build(ok_batches, allow_partial=args.allow_partial, failed=failed)
    elif failed and args.check:
        sys.exit(1)
