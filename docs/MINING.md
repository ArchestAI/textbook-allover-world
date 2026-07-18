# The Mining Layer — derived dimensions over the verified corpus

> Added 2026-07-13. The corpus (1,432 verified events, 9 lanes) is the *extracted record*:
> what each textbook teaches, in its own words. The mining layer is everything we *compute
> over* that record — normalized entities, stance dimensions, country profiles. It answers:
> "what are the attributes of each country across shared dimensions?" and "which people and
> places appear in everyone's books?"

## 1. First principles

1. **The mined layer is a sidecar, never an edit.** Verified event files in
   `data/extracted/` are pristine and stay that way — mining outputs live in `data/mined/`,
   keyed by event id. They are regenerable, re-auditable, and deletable without touching
   the corpus. (Precedent: the gaze index in `build_viz_data.py` — computed navigation
   metadata, not extracted record.)
2. **Mine the tellings, not the truth.** A stance tag records what *this telling* upholds
   or condemns — never our judgment of the event. Same neutrality rule as `themes`.
3. **High precision over coverage** (the gaze-index rule): better to leave an event
   untagged, a place ungeocoded, a figure unmerged, than to invent. Empty > forced.
4. **Dimensions are the smallest common denominator.** A value key enters the shared
   vocabulary only when the discovery pass evidences it in **≥ 3 of 9 lanes** — the point
   is axes on which every country can be read, not a thesaurus.
5. **Cheapest adequate model, mechanical validation between tiers** — same economics as
   extraction (PLAYBOOK §2): haiku for normalization, sonnet with a rubric for stance
   judgment, deterministic validators in between, main-loop consolidation.

## 2. The three registries

### 2.1 `data/mined/figures.json` — who the books teach
Actor strings in the corpus are free text (4,070 unique forms, 5,099 mentions — "Napoleon
Bonaparte" / "Napoléon" / 「ナポレオン」 / "ناپلئون" are four strings). The registry resolves
them:

```jsonc
{
  "figures": [{
    "id": "napoleon-bonaparte",          // kebab slug of canonical_en
    "canonical_en": "Napoleon Bonaparte",
    "kind": "person",                    // person | ruler-house | people | state | org | deity-prophet
    "wikidata": "Q517",                  // only when verified (multi-lane figures verified via API)
    "surface_forms": { "TR": ["Napolyon Bonapart"], "EG": ["نابليون بونابرت"], ... },
    "events": { "TR": ["tr-..."], "EG": ["eg-..."], ... },
    "lanes": 5                           // convenience count
  }]
}
```
The headline artifact: **the cross-country figure matrix** — who appears in N lanes, and
under what name each country teaches them. States/orgs are kept but flagged (`kind`), so
"people consistently referenced across all countries" filters to `person`.

### 2.2 `data/mined/places.json` — where it happened
Location strings are also free text (1,738 unique forms), mixing ancient and modern names
(Constantinople ≈ 10 surface forms across 4 scripts). The registry is the cross-reference
table that makes a map possible:

```jsonc
{
  "places": [{
    "id": "istanbul",
    "canonical_en": "Istanbul",
    "names": { "ancient": ["Byzantium", "Constantinople"], "modern": "Istanbul" },
    "modern_country": "TR",
    "lat": 41.01, "lon": 28.95,          // null when not confidently known — never invented
    "kind": "city",                      // city | region | country | landmark | river | sea | battlefield
    "wikidata": "Q406",
    "surface_forms": { "GR": ["Κωνσταντινούπολη (Constantinople)"], ... },
    "events": { "GR": ["gr-1453"], "TR": ["tr-istanbul-fethi"], ... }
  }]
}
```
Coordinates policy: normalization agents propose lat/lon only when confident; every place
appearing in ≥2 lanes (and a random 10% sample of the rest) is verified against Wikidata
(P625). Unverifiable → `lat: null` and the place still cross-references by name.
Broad strings ("Europe", "Silk Road routes") get `kind: "region"` and a representative
centroid or null — the map view renders cities as dots, regions not at all.

### 2.3 `data/mined/stance/<cc>.json` — what the telling upholds, condemns, advocates
The new dimensions the themes vocabulary doesn't carry. `themes` = the *spirit the textbook
attaches* (38 keys, positive framings mostly). Stance adds **moral valence** and
**communicative intent**:

```jsonc
{
  "meta": { "generated": "2026-07-13", "model": "...", "vocab_version": 1, "status": "tagged" },
  "events": {
    "mx-plan-de-san-luis": {
      "upholds":  ["popular-will", "last-resort-arms"],   // virtue keys from schema/values.md
      "condemns": ["electoral-fraud", "tyranny"],          // vice keys from schema/values.md
      "advocates": "Democratic change must first be sought peacefully; arms are the people's final recourse against a stolen vote.",
      "confidence": "high"
    }
  }
}
```
- `upholds` / `condemns`: keys from the controlled vocabulary `schema/values.md`
  (derived bottom-up by the discovery pass — see §3; same growth-by-evidence protocol as
  themes). Tag only what the telling itself carries (its summary, quote, framing) —
  **empty arrays are normal**; a dry administrative event carries no stance.
- `advocates`: one free-text sentence — *what the chapter wants the student to walk away
  believing*. Not aggregated (free text); used in the viz as juxtaposition material.
- Source of judgment: `summary_as_taught` + `quote` + `framing_notes` + `themes` of the
  event record only. Taggers never bring outside knowledge of the event.

## 3. The stance pipeline

```
DISCOVER   9 sonnet agents (one per lane, stratified sample ~30 events)
           propose (value, valence, evidence event-ids) candidates
CONSOLIDATE main loop merges candidates → schema/values.md
           keep: evidenced in ≥3 lanes; merge synonyms; target ≈ 20-25 keys
TAG        sonnet fleet, ~40 events/agent, fixed vocabulary + rubric
VALIDATE   consolidate_stance.py / consolidate_mined.py --check — unknown keys,
           unknown ids, row alignment, schema (free, no LLM)
AUDIT      spot audit (1 agent/lane, 10 random events each) before status: audited
AGGREGATE  build_viz_data.py packs per-country profiles:
           emphasis-weighted upheld/condemned distributions (z-scored across lanes,
           same math as the quiz's taught-spirit profiles)
```

## 3½. Incremental backfill (after the corpus grows)

The work batches are whole-corpus dumps: when a lane lands or grows, re-running
`mine_dump.py` / `mine_dump.py --tag` refreshes inputs + join maps, but any lane whose
event set changed no longer aligns with its old `work/out/` batches. **Never re-run
fleets over already-resolved work.** The path (PLAYBOOK §3 step 4):

```
python3 scripts/mine_dump.py && python3 scripts/mine_dump.py --tag
python3 scripts/mine_prep.py        # pre-fills known (cc,surface)/(event-id) resolutions
                                    # from figures/places.json + stance sidecars;
                                    # writes work/fleet/** (ONLY new rows/events)
                                    # + work/fleet-manifest.json
<fleets over work/fleet/**>         # haiku: figures/places (SPEC-figures/places.md)
                                    # sonnet: stance-tag (SPEC-tagging.md)
                                    # outputs → work/fleet-out/**
python3 scripts/mine_prep.py --merge
python3 scripts/consolidate_mined.py --check --build
python3 scripts/consolidate_stance.py --build
python3 scripts/verify_wikidata.py  # new multi-lane Q-ids / coords
python3 scripts/check_mining_parity.py   # the landing gate — must exit 0
```

Unchanged lanes re-dump byte-identically, stay aligned, and cost nothing. The registry
rebuild re-joins event lists from the fresh join maps, so already-known figures/places
automatically absorb a grown lane's new events.

## 4. Layout

```
data/mined/
  figures.json        canonical figure registry (cross-country matrix)
  places.json         canonical place registry (the map's gazetteer)
  stance/<cc>.json    per-lane stance tags, sidecar keyed by event id
schema/values.md      controlled values vocabulary (virtues + vices), growth protocol
scripts/
  mine_dump.py        dumps normalization/tagging work files from the corpus (--tag mode)
  mine_prep.py        incremental backfill: pre-fill known resolutions, emit only-new
                      fleet files; --merge recombines (see §3½)
  consolidate_mined.py --check (mechanical gate: row alignment, enums, coords)
                      --build (merge outputs → figures.json/places.json via join maps)
  consolidate_stance.py gate (ids, vocabulary keys) + --build → stance/<cc>.json
  check_mining_parity.py the landing gate: mined layer covers the corpus, per lane
  verify_wikidata.py  batch-verifies proposed Q-ids / coordinates via wbgetentities
```

## 4½. Status (v1, 2026-07-13) & pending

v1 landed 2026-07-13 covering the nine lanes as of that morning (1,432 events):
`figures.json` (3,466 canonical figures, 324 cross-lane; Q-ids verified via Wikidata,
1,240 unverifiable haiku proposals dropped), `places.json` (1,151 places, 650 geocoded,
138 coords replaced from Wikidata P625), `stance/*.json` (all 1,432 events tagged against
vocabulary v1 — 863 uphold, 501 condemn, 906 advocate; every batch passed the mechanical
gate). Viz: `viz/values.html`, `viz/figures.html`, `viz/atlas.html`, linked from the
timeline header; `build_viz_data.py` packs the layer into `data.js`.

**Pending:** the US lane (359 events, landed mid-pass by a concurrent session) needs the
full mining backfill — actor/location normalization batches plus stance tagging against
vocabulary v1 (`mine_dump.py` regenerates work files; the gate scripts are lane-agnostic).
A spot-audit pass over the inline-tagged batches (see FIELD-NOTES 2026-07-13) is also
worth scheduling before `status: audited`.

## 5. What the viz gets

- **Country × values profile** — each lane's upheld/condemned fingerprint, but rendered
  the project's way: not a radar chart first, but *the sentences* — for each value, the
  quote from each lane that carries it, side by side (charts support, quotes lead).
- **The shared-figures wall** — people taught in ≥4 lanes, each shown under all their
  taught names (the same face through nine mirrors).
- **The map** (once places.json lands) — events as dots on one earth, colored by lane;
  the point is visual: nine curricula, one geography.
