#!/usr/bin/env python3
"""Split the corpus into what each page needs, when it needs it.

viz/data.json is 11 MB (3.3 MB gzipped) and 90% of it is prose that only the
event panel and the tellings page read. This step, run last in the build
(build_viz_data.py → build_split.py → build_i18n.py → build_chunks.py), emits:

  viz/data/skeleton.json          what every page needs to draw: lanes, threads,
                                  and one slim record per event (~250 KB gzipped)
  viz/data/detail/<cc>.json       the prose — summary, quote, framing, source,
                                  actors, places — per country, fetched on demand
  viz/data/mined/{figures,places,stance}.json
                                  the derived layers, each loaded only by its page
  viz/data/quiz.json              the quotation pool the quiz samples from
  viz/i18n/<lang>/skeleton.json   the same split for the translation overlays
  viz/i18n/<lang>/detail/<cc>.json
  viz/i18n/<lang>/stance.json · quiz.json

Every file gets a pre-compressed .gz twin (nginx: gzip_static on), and the
content hash is written into data-core.js as WORLD_CORE.build so the pages
fetch data/…?v=<hash> and the files can be cached as immutable:

  # the tiered corpus only — every one of these URLs carries ?v=<build hash>
  # (not i18n/ui-*.js, which is unhashed and must revalidate like the pages)
  location ~* "^/(data/|i18n/[a-z]{2}/).+\.json$" {
      gzip_static on;
      add_header Cache-Control "public, max-age=31536000, immutable";
  }

Run from anywhere:  python3 viz/tools/build_chunks.py
Nothing here is authored — everything is lifted verbatim from data.json and
the overlays; data.json itself stays (the download bundle and the fallback
loader still use it).
"""
import gzip
import hashlib
import json
import shutil
import sys
from pathlib import Path

VIZ = Path(__file__).resolve().parent.parent
SRC = VIZ / "data.json"
OUT = VIZ / "data"
I18N = VIZ / "i18n"
LANGS = ["zh", "ja", "fr", "es"]

SKELETON_FIELDS = ("id", "country", "subject", "emphasis", "alignment", "themes", "about")
EXEMPLARS_PER_CELL = 3      # stance entries that carry their own line, per value × lane
QUOTE_MIN, QUOTE_MAX = 40, 240


def dump(path, obj):
    path.parent.mkdir(parents=True, exist_ok=True)
    text = json.dumps(obj, ensure_ascii=False, separators=(",", ":"))
    path.write_text(text, encoding="utf-8")
    # mtime=0 and no filename in the gzip header: the twin is byte-identical across builds
    with open(str(path) + ".gz", "wb") as f, gzip.GzipFile(fileobj=f, mode="wb", compresslevel=9, mtime=0) as z:
        z.write(text.encode("utf-8"))
    return len(text.encode("utf-8"))


def trim(s, n):
    s = str(s or "")
    return s if len(s) <= n else s[: n - 1] + "…"


def keys_of(e):
    a = e.get("alignment") or {}
    return [k for k in [a.get("global_key"), *(a.get("also") or [])] if k]


def slim(e):
    out = {k: e[k] for k in SKELETON_FIELDS if k in e}
    out["title"] = {"en": (e.get("title") or {}).get("en")}
    d = e.get("date") or {}
    out["date"] = {"start": d.get("start"), "display": d.get("display")}
    q = e.get("quote") or {}
    if q.get("text") or q.get("translation_en"):
        out["q"] = True
    return out


def detail(e):
    out = {}
    for k in ("location", "actors", "summary_as_taught", "quote", "framing_notes",
              "source", "status", "themes_proposed"):
        if k in e:
            out[k] = e[k]
    t = e.get("title") or {}
    if t.get("local"):
        out["title"] = {"local": t["local"]}
    d = e.get("date") or {}
    if d.get("precision"):
        out["date"] = {"precision": d["precision"]}
    return out


def quote_line(e):
    """The quiz's own rule: the translation, or an ASCII-dominant original."""
    q = e.get("quote") or {}
    txt = q.get("translation_en") or ""
    if not txt and q.get("text"):
        t = q["text"]
        ascii_n = sum(1 for ch in t if ord(ch) < 128)
        if ascii_n / max(1, len(t)) > 0.9:
            txt = t
    return txt


def stance_with_lines(stance, by_id):
    """Add the exemplar line (quote or summary) to the entries the values page
    shows without opening an event — the top few per value × lane."""
    cells = {}
    for eid, s in stance.items():
        e = by_id.get(eid)
        if not e:
            continue
        for k in [*(s.get("u") or []), *(s.get("c") or [])]:
            cells.setdefault((k, e["country"]), []).append(eid)
    carry = set()
    for (k, cc), ids in cells.items():
        ids.sort(key=lambda i: ((1 if stance[i].get("a") else 0), by_id[i].get("emphasis") or 0), reverse=True)
        carry.update(ids[:EXEMPLARS_PER_CELL])
    out = {}
    for eid, s in stance.items():
        entry = dict(s)
        if eid in carry:
            e = by_id[eid]
            q = e.get("quote") or {}
            line = q.get("translation_en") or q.get("text")
            if line:
                entry["q"] = trim(line, QUOTE_MAX)
            if e.get("summary_as_taught"):
                entry["s"] = trim(e["summary_as_taught"], 170)
        out[eid] = entry
    return out, carry


def main():
    data = json.loads(SRC.read_text(encoding="utf-8"))
    events = data["events"]
    by_id = {e["id"]: e for e in events}
    mined = data.get("mined") or {}
    sizes = {}

    if OUT.exists():
        shutil.rmtree(OUT)

    # ---- skeleton ----
    skeleton = {
        "countries": data["countries"],
        "alignKeys": data["alignKeys"],
        "events": [slim(e) for e in events],
        "mined": {"values": mined.get("values") or {}},
    }
    sizes["skeleton"] = dump(OUT / "skeleton.json", skeleton)

    # ---- detail per country ----
    per_cc = {}
    for e in events:
        per_cc.setdefault(e["country"], {})[e["id"]] = detail(e)
    for cc, chunk in per_cc.items():
        sizes["detail/" + cc] = dump(OUT / "detail" / (cc + ".json"), chunk)

    # ---- mined layers ----
    stance, carry = stance_with_lines(mined.get("stance") or {}, by_id)
    sizes["mined/stance"] = dump(OUT / "mined" / "stance.json", stance)
    sizes["mined/figures"] = dump(OUT / "mined" / "figures.json", mined.get("figures") or [])
    sizes["mined/places"] = dump(OUT / "mined" / "places.json", mined.get("places") or [])

    # ---- quiz pool ----
    pool = []
    for e in events:
        txt = quote_line(e)
        if not txt or len(txt) < QUOTE_MIN or len(txt) > QUOTE_MAX or not e.get("themes"):
            continue
        pool.append({"id": e["id"], "country": e["country"], "text": txt, "themes": e["themes"],
                     "title": (e.get("title") or {}).get("en"), "src": (e.get("source") or {}).get("title") or ""})
    sizes["quiz"] = dump(OUT / "quiz.json", pool)

    # ---- the overlays, split the same way ----
    for lang in LANGS:
        src = I18N / (lang + ".json")
        if not src.exists():
            continue
        ov = json.loads(src.read_text(encoding="utf-8"))
        ev = ov.get("events") or {}
        lang_dir = I18N / lang
        if lang_dir.exists():
            shutil.rmtree(lang_dir)
        sk = {"events": {}, "align": ov.get("align") or {}, "vocab": ov.get("vocab") or {}}
        det = {}
        for eid, t in ev.items():
            e = by_id.get(eid)
            if not e:
                continue
            head = {k: t[k] for k in ("title", "date") if k in t}
            if head:
                sk["events"][eid] = head
            rest = {k: t[k] for k in ("loc", "act", "sum", "fra", "q") if k in t}
            if rest:
                det.setdefault(e["country"], {})[eid] = rest
        sizes[lang + "/skeleton"] = dump(lang_dir / "skeleton.json", sk)
        for cc, chunk in det.items():
            sizes[lang + "/detail/" + cc] = dump(lang_dir / "detail" / (cc + ".json"), chunk)
        st = {}
        for eid, a in (ov.get("stance") or {}).items():
            st[eid] = {"a": a}
        for eid in sorted(carry):          # sets iterate in hash order: sort, or the build hash churns
            t = ev.get(eid) or {}
            entry = st.setdefault(eid, {})
            if t.get("q"):
                entry["q"] = trim(t["q"], QUOTE_MAX)
            if t.get("sum"):
                entry["s"] = trim(t["sum"], 170)
        sizes[lang + "/stance"] = dump(lang_dir / "stance.json", st)
        qz = {p["id"]: ev[p["id"]]["q"] for p in pool if ev.get(p["id"], {}).get("q")}
        sizes[lang + "/quiz"] = dump(lang_dir / "quiz.json", qz)

    # ---- the build hash, into data-core.js ----
    h = hashlib.sha256()
    for p in sorted(OUT.rglob("*.json")) + sorted(I18N.glob("*/**/*.json")):
        h.update(p.read_bytes())
    build = h.hexdigest()[:12]
    core_path = VIZ / "data-core.js"
    raw = core_path.read_text(encoding="utf-8")
    head, body = raw[: raw.index("{")], raw[raw.index("{"):].rstrip().rstrip(";")
    core = json.loads(body)
    core["build"] = build
    core_path.write_text(head + json.dumps(core, ensure_ascii=False, indent=1) + ";\n", encoding="utf-8")

    total = sum(sizes.values())
    gz = lambda p: (p.with_name(p.name + ".gz")).stat().st_size
    print(f"build {build}")
    print(f"skeleton        {sizes['skeleton']/1e6:5.2f} MB  ({gz(OUT/'skeleton.json')/1e3:.0f} KB gz)")
    dets = [v for k, v in sizes.items() if k.startswith('detail/')]
    print(f"detail ×{len(dets):<2}      {sum(dets)/1e6:5.2f} MB  ({min(dets)/1e6:.2f}–{max(dets)/1e6:.2f} each)")
    for k in ("mined/stance", "mined/figures", "mined/places", "quiz"):
        print(f"{k:15} {sizes[k]/1e6:5.2f} MB  ({gz(OUT/(k+'.json'))/1e3:.0f} KB gz)")
    for lang in LANGS:
        if lang + "/skeleton" in sizes:
            print(f"{lang}: skeleton {sizes[lang+'/skeleton']/1e6:.2f} MB · detail {sum(v for k, v in sizes.items() if k.startswith(lang+'/detail/'))/1e6:.2f} MB · stance {sizes[lang+'/stance']/1e6:.2f} MB")
    print(f"total emitted   {total/1e6:5.2f} MB across {len(sizes)} files")


if __name__ == "__main__":
    sys.exit(main())
