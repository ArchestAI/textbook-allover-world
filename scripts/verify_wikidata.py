#!/usr/bin/env python3
"""Verify/enrich mined registries against Wikidata (docs/MINING.md §2).

Scope (keeps API load sane, matches the high-precision rule):
  - every figure/place appearing in >=2 lanes, plus any entity carrying a proposed Q-id
  - proposed Q-ids: batch wbgetentities (50/call); a Q-id is kept only if our
    canonical_en matches an en/mul label or alias (casefold); otherwise it is dropped
    (recorded in `wikidata_rejected`)
  - multi-lane entities with no Q-id: one wbsearchentities call; accepted only when the
    top hit's label == canonical_en (casefold)
  - places with a verified Q-id: coordinates are REPLACED by Wikidata P625 (rounded 3dp)
    and marked coord_source: "wikidata"; model-proposed coords stay only where Wikidata
    has none, marked coord_source: "model"

Writes registries in place; idempotent (skips entities already wikidata_verified).
"""
import json
import pathlib
import sys
import time
import urllib.parse
import urllib.request

ROOT = pathlib.Path(__file__).resolve().parent.parent
API = "https://www.wikidata.org/w/api.php"
HDRS = {"User-Agent": "textbook-allover-world/mining (one-earth research project)"}


def api(params):
    params = dict(params, format="json")
    url = API + "?" + urllib.parse.urlencode(params)
    req = urllib.request.Request(url, headers=HDRS)
    for attempt in range(7):
        try:
            with urllib.request.urlopen(req, timeout=30) as r:
                return json.load(r)
        except urllib.error.HTTPError as e:
            if attempt == 6:
                raise
            if e.code == 429:
                wait = int(e.headers.get("Retry-After") or 0) or 15 * (attempt + 1)
                time.sleep(min(wait, 120))
            else:
                time.sleep(3 * (attempt + 1))
        except Exception:
            if attempt == 6:
                raise
            time.sleep(3 * (attempt + 1))


def labels_of(ent):
    out = set()
    for lang in ("en", "mul"):
        if lang in ent.get("labels", {}):
            out.add(ent["labels"][lang]["value"].casefold())
        for a in ent.get("aliases", {}).get(lang, []):
            out.add(a["value"].casefold())
    return out


def coord_of(ent):
    for claim in ent.get("claims", {}).get("P625", []):
        v = claim.get("mainsnak", {}).get("datavalue", {}).get("value")
        if v:
            return round(v["latitude"], 3), round(v["longitude"], 3)
    return None


_ISO_CACHE = {}


def country_iso_of(ent):
    """ISO alpha-2 of the entity's P17 country claim (resolved via P297, cached).
    Returns None when the entity has no/ambiguous country (historical regions etc.)."""
    qids = []
    for claim in ent.get("claims", {}).get("P17", []):
        v = claim.get("mainsnak", {}).get("datavalue", {}).get("value")
        if isinstance(v, dict) and v.get("id"):
            qids.append(v["id"])
    if not qids:
        return None
    qid = qids[0]
    if qid not in _ISO_CACHE:
        res = api({"action": "wbgetentities", "ids": qid, "props": "claims"})
        iso = None
        for claim in res.get("entities", {}).get(qid, {}).get("claims", {}).get("P297", []):
            v = claim.get("mainsnak", {}).get("datavalue", {}).get("value")
            if isinstance(v, str):
                iso = v.upper()
                break
        _ISO_CACHE[qid] = iso
    return _ISO_CACHE[qid]


def homonym_guard(it, ent):
    """A same-named entity in the wrong country is the classic false link
    (Athens→Athens GA, 2026-07-19 audit). Reject when P17 contradicts
    modern_country; entities without P17 (historical regions) pass."""
    if not it.get("modern_country"):
        return True
    iso = country_iso_of(ent)
    return iso is None or iso == it["modern_country"].upper()


def verify(path, is_place):
    data = json.loads(path.read_text(encoding="utf-8"))
    key = "places" if is_place else "figures"
    items = data[key]
    todo = [it for it in items
            if not it.get("wikidata_verified")
            and (it["lanes"] >= 2 or it.get("wikidata"))
            and not it.get("wikidata_searched")]
    with_q = [it for it in todo if it.get("wikidata")]
    without_q = [it for it in todo if not it.get("wikidata") and it["lanes"] >= 2]
    print(f"{path.name}: verifying {len(with_q)} proposed Q-ids, "
          f"searching for {len(without_q)} multi-lane entities without one")

    # --- batch-verify proposed Q-ids ---
    for i in range(0, len(with_q), 50):
        chunk = with_q[i:i + 50]
        ids = "|".join(dict.fromkeys(it["wikidata"] for it in chunk))
        res = api({"action": "wbgetentities", "ids": ids,
                   "props": "labels|aliases|claims", "languages": "en|mul"})
        ents = res.get("entities", {})
        for it in chunk:
            ent = ents.get(it["wikidata"], {})
            if "missing" in ent:
                it["wikidata_rejected"] = it.pop("wikidata")
                continue
            # follow redirects: wbgetentities returns the target under its own id
            if ent.get("id") and ent["id"] != it["wikidata"]:
                it["wikidata"] = ent["id"]
            if it["canonical_en"].casefold() in labels_of(ent) \
                    and (not is_place or homonym_guard(it, ent)):
                it["wikidata_verified"] = True
                if is_place:
                    c = coord_of(ent)
                    if c:
                        it["lat"], it["lon"] = c
                        it["coord_source"] = "wikidata"
                        it.pop("coord_conflict", None)
                    elif it.get("lat") is not None:
                        it["coord_source"] = "model"
            else:
                it["wikidata_rejected"] = it.pop("wikidata")
        path.write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")
        time.sleep(1.5)

    # --- conservative search for missing Q-ids ---
    for n, it in enumerate(without_q):
        res = api({"action": "wbsearchentities", "search": it["canonical_en"],
                   "language": "en", "type": "item", "limit": 1})
        hits = res.get("search", [])
        if hits and hits[0].get("label", "").casefold() == it["canonical_en"].casefold():
            qid = hits[0]["id"]
            ent = api({"action": "wbgetentities", "ids": qid,
                       "props": "labels|aliases|claims", "languages": "en|mul"}
                      )["entities"].get(qid, {})
            if is_place and not homonym_guard(it, ent):
                it["wikidata_searched"] = True
                time.sleep(0.8)
                continue
            it["wikidata"] = qid
            it["wikidata_verified"] = True
            if is_place:
                c = coord_of(ent)
                if c:
                    it["lat"], it["lon"] = c
                    it["coord_source"] = "wikidata"
                    it.pop("coord_conflict", None)
                elif it.get("lat") is not None:
                    it["coord_source"] = "model"
        else:
            it["wikidata_searched"] = True
        time.sleep(0.8)
        if (n + 1) % 25 == 0:
            path.write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")
            print(f"  searched {n + 1}/{len(without_q)}", flush=True)

    # model-only coords on remaining places get labeled
    if is_place:
        for it in items:
            if it.get("lat") is not None and "coord_source" not in it:
                it["coord_source"] = "model"

    path.write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")
    nv = sum(1 for it in items if it.get("wikidata_verified"))
    nr = sum(1 for it in items if it.get("wikidata_rejected"))
    line = f"{path.name}: {nv} verified, {nr} rejected Q-ids"
    if is_place:
        nw = sum(1 for it in items if it.get("coord_source") == "wikidata")
        line += f", {nw} coords from Wikidata"
    print(line)


def recheck_places():
    """Sweep every verified place: reject links whose P17 contradicts modern_country
    (the Athens→Athens-GA homonym class). Dropped links lose their Wikidata coords;
    a later verify run re-resolves them under the homonym guard."""
    path = ROOT / "data" / "mined" / "places.json"
    data = json.loads(path.read_text(encoding="utf-8"))
    todo = [p for p in data["places"]
            if p.get("wikidata") and p.get("modern_country")]
    dropped = []
    for i in range(0, len(todo), 50):
        chunk = todo[i:i + 50]
        ids = "|".join(dict.fromkeys(p["wikidata"] for p in chunk))
        ents = api({"action": "wbgetentities", "ids": ids, "props": "claims"}
                   ).get("entities", {})
        for p in chunk:
            ent = ents.get(p["wikidata"], {})
            if not ent or "missing" in ent:
                continue
            if not homonym_guard(p, ent):
                dropped.append((p["id"], p.pop("wikidata"),
                                country_iso_of(ent), p["modern_country"]))
                p.pop("wikidata_verified", None)
                if p.get("coord_source") == "wikidata":
                    p["lat"] = p["lon"] = None
                    p.pop("coord_source", None)
        time.sleep(1.5)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"recheck: {len(todo)} verified places swept, {len(dropped)} homonym links dropped")
    for pid, qid, got, want in dropped:
        print(f"  {pid}: {qid} sits in {got}, registry says {want}")


if __name__ == "__main__":
    which = sys.argv[1] if len(sys.argv) > 1 else "both"
    if which == "--recheck":
        recheck_places()
        sys.exit(0)
    if which in ("figures", "both"):
        verify(ROOT / "data" / "mined" / "figures.json", is_place=False)
    if which in ("places", "both"):
        verify(ROOT / "data" / "mined" / "places.json", is_place=True)
