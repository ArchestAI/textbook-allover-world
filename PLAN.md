# Project Plan — Textbook All Over the World

> Vision: see `readme.md`. People misunderstand each other across cultures. High-school
> textbooks of history and literature are the core of how each nation tells itself who it is.
> If we collect them, extract what they teach, align the events on one shared timeline, and
> show both the shared human spirit and the honest differences — people may hate each other
> a little less. No one country. One earth.

> **METHODOLOGY: see `docs/PLAYBOOK.md`** — the operational playbook (pipeline, routines,
> rules, scripts, gotchas, consolidation checklist). This file is the roadmap; the playbook
> is the how-to.
>
> **Status (2026-07-22):** Twelve lanes, and Singapore reaches full weight — the
> HistorySG expansion landed: catalog re-enumeration found 567 articles (not ~283),
> all fetched, 32 new units, **+231 events → SG 325, the corpus's second-largest
> lane. 3,097 events total · gaze 906.** Audit fleet restored ~40 drafter-skipped
> events (incl. the 1959 anti-yellow-culture campaign BOTH jurisdiction-diverse
> drafters missed, and the title-promised A*STAR renaming); the fabrication
> taxonomy is complete at four classes (FIELD-NOTES 2026-07-22). Russia is
> mid-construction (166 prefix events audited; pass-2 refetch recovered the
> truncated 2/3 of its corpus; core drafting in progress) and deliberately
> excluded from the viz until it lands.
>
> Superseded — **Status (2026-07-21):** TWELVE lanes — **Singapore landed** (13 SEAB/MOE
> syllabuses + HistorySG narrative articles; 17 units, 94 events, the first lane
> under the mining-parity gate). **2,866 events · 130 keys · 49 themes · values
> v2.1 (21 virtues / 11 vices) · gaze 846.** The mining backfill cleared 1,340
> events of debt across US/FR/IN and the first full spot audit stamped all 11
> prior lanes audited (stance: zero valence swaps anywhere; identity bugs fixed:
> Athens-Georgia homonym class, accent-split entities, JP canonical echoes).
> SG's tellings: the Third Indochina War taught nowhere else, Militarist Japan
> taught by the occupied, separation-as-grief, a state that writes its own values
> list and then, at the top track, assigns the scholarship questioning its own
> Singapore Story. Details: PLAYBOOK §10; war stories: FIELD-NOTES 2026-07-19/21.
>
> Superseded — **Status (2026-07-15):** ELEVEN lanes — **France landed** (Lelivrescolaire.fr
> Histoire 2de/1re/Terminale, the first web-native lane: 33 units, 210 events, zero
> T0 quote flags). **2,772 events · 130 alignment keys · 49 themes · gaze 809.**
> The +22-key consolidation excavated threads hiding inside process keys
> (berlin-wall ×6 lanes, cuban-missile-crisis ×5, vietnam-war ×4 — all were buried
> under cold-war), lit the big fan-outs (great-depression ×6 · european-union ×4 ·
> september-11-2001 · italian/german unifications ×5), and added the FR-anchored
> pairs (three-orders-society — IN teaches the ideology's birth, FR the society that
> lived it · pact-of-umar — FR/US quote the same document's clauses ·
> great-leap-forward — CN's 'adjustment' beside FR/US 'famine' · english-revolution-1688
> — CN's one long arc vs the West's two revolutions · marriage-equality, statute vs
> court in the same year). France joins atomic-bombings (7th lane), korean-war +
> cultural-revolution (5th), tiananmen-1989 (4th), may-fourth (3rd — the treaty-host's
> telling, backfilled from a Décentrement box with Gandhi's 1922 trial beside it).
> The §2 jurisdiction rule scored its cleanest catch (zero-China selections,
> back-to-back, both CN providers — 9 events restored); minimax-m3 joined the provider
> pool. Per-lane detail in PLAYBOOK §10; war stories in FIELD-NOTES 2026-07-15.
>
> **Next (decided 2026-07-19):** (1) mining backfill — US/FR/IN-whp, 1,340 events
> (mining is now part of the landing definition: PLAYBOOK §3 step 4 + §4 parity gate,
> `scripts/check_mining_parity.py`); (2) **Singapore** as the 12th lane (standing user
> wish); (3) **Russia** as the 13th. Every country belongs on one earth — lanes we
> love and lanes we don't get the same care.
>
> Superseded — **Status (2026-07-14):** TEN lanes complete & verified — India, Greece, Turkey,
> Ethiopia, Japan, Mexico, Iran, Egypt, China, United States. India and the US now
> carry BOTH their national story and world history (NCERT Class XI Themes in World
> History — **including the four 2022-rationalisation-deleted themes, extracted from
> the pre-2022 archive** — and OpenStax U.S. History + World History Vols. 1-2).
> **2,562 events, all verified-real, zero samples.** 108 alignment keys + 45-theme
> vocabulary; gaze index 762 cross-gaze events — every lane both tells and is told. Live
> divergence threads: 1453 (GR/TR/JP/IR) · Greco-Persian wars (both shores) · the
> Mongol century (IR/TR/JP/CN + IN) · **atomic bombings (7 lanes — the dropper's own
> telling beside the bombed's)** · korean-war (5 lanes) · silk-road (3 shores) ·
> alexander-conquests (5 lanes — India adds the Beas, where he stopped) ·
> **epic-of-gilgamesh (5 lanes — the first epic on five shores)** · the China-modern
> set as taught by CN/IN/US/ET/MX (opium wars, may-fourth, long-march, prc-founding,
> cultural-revolution ×4 lanes, and **tiananmen-1989 — taught by IN/US/MX, absent
> from CN's current books: the first registry key whose note records a present-day
> omission**) · translation-movement (4 claims on one House of Wisdom) ·
> atlantic-slave-trade (4 lanes; ET names it a crime against humanity) ·
> trail-of-tears (US+JP+IN) · human-origins (ET's Lucy + IN's Olduvai/Laetoli + US) ·
> nakba-1948 + october-war-1973 + camp-david (EG/US) · the US↔MX pair
> (mexican-american-war, spanish-american-war-1898) · the US↔CN pair
> (boxer-rebellion-1900, american-revolution/civil-war/civil-rights as taught by both)
> · iran-hostage-crisis (both sides of the same doors). New spirits: crushed-dissent
> (Peterloo · Gwangju · Tiananmen · the Athens Polytechnic · Kent State — three
> continents of the same gunfire), sacred-land, cradle-of-humankind, flood-memory,
> ideology-versus-expertise. Open-sourcing pass items 1–6 done
> (docs/OPEN-SOURCING.md); per-lane detail in PLAYBOOK §10.

## Phases

### Phase 0 — Foundation (done)
- [x] Define data schema (`schema/event.schema.json`)
- [x] Define controlled vocabulary of shared human themes/"spirits" (`schema/themes.md`)
- [x] Define country list, tier 1 + tier 2 (`schema/countries.md`)
- [x] Research: which textbooks are legally & freely accessible per country (`docs/sources.md`)
- [x] Research: prior art — who has done comparative textbook work before (`docs/prior-art.md`)
- [x] Pilot dataset (hand-authored, illustrative) + working timeline visualization (`viz/`)

### Phase 1 — Sourcing
- Acquire sources country by country, in order of access ease:
  - **Tier A** (state-published, free official PDFs): India (NCERT), Greece, Mexico, Egypt,
    Iran, Turkey, Ethiopia, Saudi Arabia, China — download official PDFs, record exact
    edition, grade, ISBN, URL in `data/sources/<country>/manifest.json`
  - **Tier B** (commercial textbooks, free curriculum standards): Japan (MEXT Course of
    Study), UK (GCSE/A-level specs), France (Éduscol programmes), USA (state standards +
    OpenStax), Germany, Italy — use standards + openly licensed textbooks as proxy
  - **Tier C** (hard): fill in with curriculum documents, exam syllabi, library access
- Rule: we never redistribute copyrighted scans. We store *extracted facts + short cited
  quotes + links*. Facts and timelines are not copyrightable; expression is.

### Phase 1b — Museums & artifacts layer (added 2026-06-12)
- National museums and art museums as a second source: pictures of relics and antiques
  attached to events and spirits — see `docs/museums.md`
- Museum captions are narrative data too: how a country labels its relics (and other
  countries' relics it holds) is framing, like a textbook paragraph
- Start with open-access programs (Smithsonian/Met CC0, ColBase Japan, Paris Musées,
  Wikimedia Commons via Wikidata Q-ids); license metadata per item

### Phase 2 — Extraction (the big job; loop to polish) — 13 LANES · 3,732 EVENTS (RUSSIA LANDED 2026-07-23 — the user's chosen order complete: SG ✓ RU ✓)
> Method matured into the 3-tier cheap-LLM + validator + Claude-audit pipeline (see
> `docs/PLAYBOOK.md`). Complete & verified: India (NCERT XII), Greece (Γ΄ Λυκείου),
> Turkey (Tarih 9-11 + İnkılap 12), Ethiopia (History 9-12). Next: Mexico, Japan.
> Original first-extraction note (kept for provenance):
> First real extraction done: NCERT *Themes in Indian History* Part I, Theme One
> (Class XII) → `data/extracted/in/lehs1-ch1.json`, 5 events, every date/name/quote
> verified against the source text. India is now a real (non-sample) lane in the viz.
For each textbook/curriculum, an extraction pipeline (LLM-assisted, human-checkable):
1. **Segment**: chapter → section → passage
2. **Extract events**: title, date range, place, actors, summary *as the textbook frames it*
3. **Extract framing**: emphasis (how much space), tone, the values/spirits attached
   (heroism, sacrifice, integrity, women leading, looking inward…)
4. **Extract explicit spirit passages**: textbooks often state values directly — capture quotes
5. **Validate loop**: second pass checks every record against the source passage; disagreements
   flagged for review. Iterate until stable.
- Output: one JSON file per (country, subject) conforming to `schema/event.schema.json`

### Phase 3 — Alignment
- Map each national event to a **global event key** (use Wikidata Q-ids where possible as
  neutral anchors, e.g. WWII = Q362)
- Same event, many national tellings → side-by-side comparison records
- Theme alignment: the same *spirit* taught through different stories
  (47 rōnin / Thermopylae / Alamo — sacrifice; Diogenes / saigyō / sadhus — refusing gold)
- Differences are DATA, not problems: where narratives diverge or omit, we show it neutrally.
  No country gets edited; the gaps speak for themselves.

### Phase 4½ — "Where are you from?" taste quiz (entertainment; idea 2026-06-13)
- The inversion of the project: textbooks shape taste, so taste betrays the textbook.
- Quiz shows pairs of stories/heroes/values from the corpus ("which moves you more?");
  answers are scored against each country's taught-spirit profile (theme weights ×
  emphasis from the extracted data) → "your taste says you grew up in … 🇬🇷/🇯🇵/🇲🇽".
- Pure fun, zero judgment — and secretly the best demo of the thesis: if the quiz
  works at all, it proves the curricula really do cultivate different hearts.
- Needs: enough countries extracted for distinctive profiles; build after Phase 3 alignment.
- [x] Built 2026-07-06 (`viz/quiz.html`): 5 authored spirit-forks + 5 runtime-sampled
  quote pairs (theme-disjoint, country hidden until the end); answers scored by z-scored
  kinship to each country's emphasis-weighted taught-spirit profile; result = verdict +
  kinship bars + "what you kept choosing" + the reveal of whose books the chosen lines
  are (each linking to the timeline). `#demo` auto-plays for headless verification.
- [x] Scoring validated by simulation: an ideal player aligned with country X recovers
  X as the verdict for all 7 lanes (78–100% over 100 randomized quizzes each; MX softest
  at 78%, bleeding to GR — their taught profiles genuinely overlap). The mechanism the
  quiz claims to measure is real in the data.
- [x] Re-validated 2026-07-10 at 9 lanes (quiz reads data.js at runtime, so EG+CN joined
  the scoring automatically): all 9 recovered by majority (60–100%); EG softest at 60%,
  bleeding to GR/IR — the hub-civilization overlap FIELD-NOTES predicted; MX sharpened
  78→88% as more lanes entered the z-scores. Quiz UI updated: dynamic lane count in the
  footer, 10 newer spirits added to the result-page glossary.

### Phase 4 — Presentation
- The world timeline: every civilization a lane, shared events connected across lanes
- Views: by time, by theme/spirit, by event (one event, N tellings), by country
- Aesthetic goals: beautiful, quiet, easy to search, easy to compare, capable of moving
  someone. Show "while X happened here, Y happened there."
- Tech: static site, no backend needed at first; data ships as JSON
- [x] Density upgrade for 1,000 events (2026-07-06): zoom to any year range (era chips,
  drag-brush, ⌘-scroll, `#y=` deep links), density-adaptive labels/dots per view,
  deep-time shelf (−6M yrs visible), data-derived scale bounds so nothing clamps off
  the edges.
- [x] "One event, N tellings" pages (2026-07-06): `viz/tellings.html` — thread index +
  full side-by-side reading pages per alignment key, grouped by country, quotes as
  centerpieces (RTL-safe), cross-linked with the timeline both ways.

### Phase 5 — The mining layer (derived dimensions; landed 2026-07-13)
> Method & status: `docs/MINING.md`. Sidecar registries in `data/mined/` computed over the
> verified corpus — never editing it. Three axes:
- [x] **Stance mining**: every telling tagged with what it *upholds* and *condemns* against a
  25-key values vocabulary (`schema/values.md`) derived bottom-up from 9-lane discovery and
  frozen before tagging, plus a free-text *advocates* line (the chapter's message). All 1,432
  events tagged, mechanical gate green. Headline: `foreign-domination` condemned in all 9 lanes —
  the corpus's single most shared stance; `liberation`, `knowledge-quest`, `national-unity`
  upheld in all 9.
- [x] **Figures registry**: 4,070 actor surface-strings resolved to 3,466 canonical figures
  across scripts (324 taught in ≥2 lanes; Muhammad, Mussolini and Columbus lead at 7 each);
  cross-lane Q-ids verified against Wikidata.
- [x] **Places registry**: 1,738 location strings resolved to 1,151 places, ancient and modern
  names cross-referenced, 650 geocoded (multi-lane coords replaced from Wikidata P625) — the
  gazetteer that makes the map possible.
- [x] **Viz**: `viz/values.html` (the common denominator + each lane's loudest lessons),
  `viz/figures.html` (the same faces in nine mirrors), `viz/atlas.html` (the world drawn by
  the dots alone) — all linked from the timeline header.
- [ ] US lane mining backfill (lane landed mid-pass; see docs/MINING.md §4½) + spot audit of
  inline-tagged batches.

## Repo layout
```
readme.md            — the vision (original, untouched)
PLAN.md              — this file
docs/                — research: sources.md, prior-art.md
schema/              — event.schema.json, themes.md, countries.md
data/
  sources/<cc>/      — manifests of acquired source material (not the scans themselves)
  extracted/<cc>/    — extraction output per country
  pilot/             — hand-authored illustrative data used by the demo
  global-events.json — registry of alignment keys
viz/                 — the visualization (open viz/index.html in a browser)
```

## Honest principles (from readme.md, made operational)
1. History is neutral; parties and governments may not be — record what is *taught*, cite it.
2. Whitewashing exists — don't fix it, **show it**: omissions and divergences are first-class data.
3. The point is the shared spirit: heroes, sacrifice, generosity, poets who refuse gold,
   philosophy that looks inward, women who stood up, recovery from inner war.
4. Differences are also the point: every culture is unique (rules in Japan, etc.) — celebrate, don't flatten.
5. No one country. One earth.
