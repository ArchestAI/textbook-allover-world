#!/usr/bin/env python3
"""Merge i18n/out/<lang>/ batch translations into one overlay per language:

  viz/i18n/<lang>.json  — fetched lazily by site.js when the viewer picks a
                          language; patched over window.WORLD in place.

Overlay shape (short keys to keep the payload lean):
  events: { id: {title, date, loc, act, sum, fra, q} }   (absent fields → keep EN)
  stance: { id: analysis-text }
  align:  { key: {title, note} }
  vocab:  { countries: {code: name}, values: {key: def} }

Not covered (stays English by design, v1): theme/subject chips, the index hero
(renders from data-core.js before any fetch), and the mined figures/places layer
(never part of the translation prep).

Run from anywhere:  python3 viz/tools/build_i18n.py [lang ...]   (default: all)
Re-run after any i18n/out update. Refuses a language whose batch set is
incomplete vs i18n/work/manifest.json — partial overlays would silently mix
languages on the page.
"""
import json
import sys
from pathlib import Path

VIZ = Path(__file__).resolve().parent.parent
ROOT = VIZ.parent
BATCHES = ROOT / "i18n" / "work" / "batches"
OUT = ROOT / "i18n" / "out"
DEST = VIZ / "i18n"

manifest = {b["file"] for b in json.loads((ROOT / "i18n" / "work" / "manifest.json").read_text())["batches"]}
corpus_ids = {e["id"] for e in json.loads((VIZ / "data.json").read_text())["events"]}

langs = sys.argv[1:] or sorted(p.name for p in OUT.iterdir() if p.is_dir())

for lang in langs:
    src = OUT / lang
    have = {p.name for p in src.glob("*.json")}
    missing = manifest - have
    if missing:
        sys.exit(f"ABORT {lang}: {len(missing)} batch(es) missing vs manifest: {sorted(missing)[:5]}…")

    ov = {"events": {}, "stance": {}, "align": {}, "vocab": {}}
    unknown = []
    for f in sorted(have):
        d = json.loads((src / f).read_text())
        if "events" in d:
            for e in d["events"]:
                if e["id"] not in corpus_ids:
                    unknown.append(e["id"])
                    continue
                t = {}
                if e.get("title_en"):
                    t["title"] = e["title_en"]
                if e.get("date_display"):
                    t["date"] = e["date_display"]
                if e.get("location"):
                    t["loc"] = e["location"]
                if e.get("actors"):
                    t["act"] = e["actors"]
                if e.get("summary"):
                    t["sum"] = e["summary"]
                if e.get("framing"):
                    t["fra"] = e["framing"]
                q = e.get("quote_en") or e.get("quote_text")
                if q:
                    t["q"] = q
                ov["events"][e["id"]] = t
        elif "analyses" in d:
            ov["stance"].update(d["analyses"])
        elif "keys" in d:
            for k in d["keys"]:
                ov["align"][k["key"]] = {"title": k["title"], "note": k.get("note", "")}
        elif "countries" in d:  # vocab
            ov["vocab"] = {"countries": d["countries"], "values": d.get("values", {})}

    DEST.mkdir(exist_ok=True)
    path = DEST / f"{lang}.json"
    path.write_text(json.dumps(ov, ensure_ascii=False, separators=(",", ":")))
    note = f" ({len(unknown)} ids not in corpus, dropped: {unknown[:3]}…)" if unknown else ""
    print(f"{lang}: {len(ov['events'])} events, {len(ov['stance'])} stance, "
          f"{len(ov['align'])} align → {path.stat().st_size/1e6:.1f} MB{note}")
