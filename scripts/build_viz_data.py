#!/usr/bin/env python3
"""Pack canonical data into viz/data.js so viz/index.html works from file://.
Merges: data/countries.json + data/pilot/pilot.json (illustrative samples)
      + data/extracted/**/*.json (real extractions) + data/global-events.json.
Run after any data edit:  python3 scripts/build_viz_data.py
"""
import json
import pathlib
import sys
from collections import Counter

# --exclude CC [CC…]: leave a lane out of the bundle deliberately (mid-construction
# lane whose events exist but whose landing hasn't run). Loud by design — the
# unregistered-country assertion below stays for ACCIDENTS.
EXCLUDE = set()
if "--exclude" in sys.argv:
    EXCLUDE = {c.upper() for c in sys.argv[sys.argv.index("--exclude") + 1:]}

ROOT = pathlib.Path(__file__).resolve().parent.parent

countries = json.loads((ROOT / "data" / "countries.json").read_text(encoding="utf-8"))["countries"]
keys = json.loads((ROOT / "data" / "global-events.json").read_text(encoding="utf-8"))["keys"]

events = []
events += json.loads((ROOT / "data" / "pilot" / "pilot.json").read_text(encoding="utf-8"))["events"]
for f in sorted((ROOT / "data" / "extracted").rglob("*.json")):
    events += json.loads(f.read_text(encoding="utf-8"))["events"]

ids = [e["id"] for e in events]
assert len(ids) == len(set(ids)), f"duplicate event ids: {[i for i in ids if ids.count(i) > 1]}"
codes = {c["code"] for c in countries}
if EXCLUDE:
    n0 = len(events)
    events = [e for e in events if e["country"] not in EXCLUDE]
    print(f"⚠ EXCLUDED lanes {sorted(EXCLUDE)}: {n0 - len(events)} events left out of the bundle (deliberate)")
missing = {e["country"] for e in events} - codes
assert not missing, f"events reference unregistered countries: {missing}"

# ---------- the gaze index ----------
# Computed navigation metadata (NOT extracted record): which countries is each
# event ABOUT? Derived from (a) a curated map of alignment keys with determinate
# subject countries and (b) a conservative gazetteer over title/location/actors.
# Deliberately high-precision: better to miss a gaze than to invent one.
import re

KEY_ABOUT = {
    "fall-of-constantinople": ["GR", "TR"], "conquest-of-mexico": ["MX"],
    "harappan-civilisation": ["IN"], "cyprus-divide": ["GR", "TR"],
    "greek-1821": ["GR"], "greco-persian-wars": ["GR", "IR"],
    "chaldiran-1514": ["TR", "IR"], "iranian-constitutional-revolution": ["IR"],
    "iran-iraq-war": ["IR"], "ancient-egypt-civilization": ["EG"],
    "urabi-revolt": ["EG"], "october-war-1973": ["EG"],
    "periclean-golden-age": ["GR"], "library-of-alexandria": ["EG"],
    "gandhi-non-cooperation": ["IN"], "mexican-constitution-1917": ["MX"],
    "silk-road": ["CN", "IR"], "alexander-conquests": ["GR", "IR"],
    "columbian-exchange": ["MX"], "meiji-restoration": ["JP"],
    "xinhai-1911": ["CN"], "atomic-bombings": ["JP"],
    "young-turk-revolution": ["TR"], "balkan-wars": ["GR", "TR"],
}

GAZ = {
    "IN": r"india|indian|mughal|delhi|bengal|harappa|mohenjo|indus|ganges|nehru|gandhi|sanskrit|nalanda|ashoka|maurya",
    "GR": r"greece|greek|athens|athenian|sparta|hellen|byzantine|byzantium|crete|thessaloniki|pericles|homer|macedon|ελλά|yunan",
    "TR": r"turkey|turkish|ottoman|osman|anatolia|istanbul|constantinople|seljuk|atat[uü]rk|izmir|türk",
    "ET": r"ethiopia|abyssinia|aksum|axum|adwa|addis ababa|menelik|haile selassie|lalibela",
    "JP": r"\bjapan|japanese|nippon|tokyo|kyoto|meiji|samurai|hiroshima|nagasaki|shogun|日本",
    "MX": r"mexic|aztec|tenochtitlan|maya\b|yucat|ju[aá]rez|zapata|cuauht[eé]moc|c[aá]rdenas|mestiz",
    "IR": r"\biran|persia|achaemenid|sasani|sassani|safavid|parthian|tehran|isfahan|persepolis|cyrus|darius|xerxes|khomeini|mosadd|ایران",
    "EG": r"egypt|cairo|alexandria|\bnile\b|pharaoh|giza|khufu|cheops|suez|mamluk|fatimid|nasser|muhammad ali|tutankh|akhenaten|ramses|urabi|مصر",
    "CN": r"\bchina|chinese|beijing|peking|shanghai|confuci|zheng he|zhang qian|opium war|manchuria|kublai|\bqing\b|ming dynasty|sun yat-sen|中国|中國",
}
GAZ = {c: re.compile(p, re.I) for c, p in GAZ.items()}

def about_of(e):
    hay = " ".join([
        e["title"].get("en", ""), e["title"].get("local") or "",
        " ".join(e.get("location") or []), " ".join(e.get("actors") or []),
    ])
    out = {c for c, rx in GAZ.items() if rx.search(hay)}
    al = e.get("alignment") or {}
    for k in [al.get("global_key")] + (al.get("also") or []):
        out.update(KEY_ABOUT.get(k, []))
    return sorted(out)

n_gaze = 0
for e in events:
    ab = about_of(e)
    if ab:
        e["about"] = ab
        if any(c != e["country"] for c in ab):
            n_gaze += 1
print(f"gaze index: {sum(1 for e in events if e.get('about'))} events tagged, "
      f"{n_gaze} carry a cross-gaze (a lane writing about another country)")

# ---------- the mined layer (docs/MINING.md) ----------
# Sidecar registries: packed only when present, so the build works before/after mining.
mined = {}
mdir = ROOT / "data" / "mined"

if (mdir / "figures.json").exists():
    figs = json.loads((mdir / "figures.json").read_text(encoding="utf-8"))["figures"]
    packed = [f for f in figs if f["lanes"] >= 2]
    # plus each lane's most-taught single-lane people, so per-country views have depth
    per_lane = {}
    for f in figs:
        if f["lanes"] == 1 and f["kind"] == "person":
            per_lane.setdefault(next(iter(f["events"])), []).append(f)
    for cc, lst in per_lane.items():
        lst.sort(key=lambda f: -f["mentions"])
        packed += lst[:12]
    FIG_FIELDS = ("id", "canonical_en", "kind", "wikidata", "surface_forms",
                  "events", "lanes", "mentions")
    mined["figures"] = [{k: f[k] for k in FIG_FIELDS if k in f} for f in packed]

if (mdir / "places.json").exists():
    pls = json.loads((mdir / "places.json").read_text(encoding="utf-8"))["places"]
    PL_FIELDS = ("id", "canonical_en", "kind", "modern_country", "ancient_names",
                 "lat", "lon", "coord_source", "wikidata", "events", "lanes")
    mined["places"] = [{k: p[k] for k in PL_FIELDS if k in p}
                       for p in pls if p.get("lat") is not None or p["lanes"] >= 2]

stance_files = sorted((mdir / "stance").glob("*.json")) if (mdir / "stance").exists() else []
if stance_files:
    stance = {}
    for f in stance_files:
        for eid, s in json.loads(f.read_text(encoding="utf-8"))["events"].items():
            rec = {}
            if s.get("upholds"):
                rec["u"] = s["upholds"]
            if s.get("condemns"):
                rec["c"] = s["condemns"]
            if s.get("advocates"):
                rec["a"] = s["advocates"]
            if rec:
                stance[eid] = rec
    mined["stance"] = stance
    # values vocabulary, parsed from schema/values.md (key -> valence + short def)
    vocab, section = {}, None
    for line in (ROOT / "schema" / "values.md").read_text(encoding="utf-8").splitlines():
        if line.startswith("## Virtues"):
            section = "virtue"
        elif line.startswith("## Vices"):
            section = "vice"
        elif line.startswith("## "):
            section = None
        elif section:
            m = re.match(r"\|\s*`([a-z0-9-]+)`\s*\|\s*([^|]+)\|", line)
            if m:
                vocab[m.group(1)] = {"valence": section, "def": m.group(2).strip()}
    mined["values"] = vocab

if mined:
    print(f"mined layer: {len(mined.get('figures', []))} figures packed, "
          f"{len(mined.get('places', []))} places, "
          f"{len(mined.get('stance', {}))} events with stance")
    # parity: a lane is not landed until mined (PLAYBOOK §4; full gate = check_mining_parity.py)
    tagged = set()
    for f in stance_files:
        tagged |= set(json.loads(f.read_text(encoding="utf-8"))["events"].keys())
    unmined = Counter(e["country"] for e in events
                      if e.get("status") != "sample" and e["id"] not in tagged)
    if unmined:
        print(f"⚠ MINING PARITY: {sum(unmined.values())} verified events lack stance coverage "
              f"({' '.join(f'{c}:{n}' for c, n in sorted(unmined.items()))}) — "
              f"run scripts/check_mining_parity.py, backfill per docs/MINING.md §3½")

bundle = {"countries": countries, "events": events, "alignKeys": keys, "mined": mined}

out = ROOT / "viz" / "data.js"
out.write_text(
    "// GENERATED by scripts/build_viz_data.py — edit files under data/ instead\n"
    "window.WORLD = " + json.dumps(bundle, ensure_ascii=False, indent=1) + ";\n",
    encoding="utf-8",
)
n_real = sum(1 for e in events if e.get("status") != "sample")
print(f"wrote {out}: {len(events)} events ({n_real} verified-real, {len(events)-n_real} sample), {len(countries)} countries")
