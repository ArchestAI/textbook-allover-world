# The Playbook — how we run this project

> Everything learned building the first 6 lanes (India, Greece, Turkey, Ethiopia +
> Japan/Mexico samples; 449 events, 429 verified). Read this before adding a country.
> Companion docs: `sources.md` (where textbooks live), `prior-art.md` (who came before),
> `llm-extraction.md` (the cheap-model eval), `museums.md` (Phase 1b artifacts),
> `MODEL-REQUIREMENTS.md` (which model tier each step needs), `OPEN-SOURCING.md`
> (path + workload to publication), `WAR-STORIES.md` (the session diary collected —
> private side of the publish line), `METHODOLOGY.md` (this playbook de-personalized
> for the public).
> The vision is `../readme.md` (the user's words — never edit it); the roadmap is `../PLAN.md`.

---

## 1. The core insight that makes this work

**Quality of extraction is the whole project.** A timeline of slightly-wrong tellings is
worse than useless — it would manufacture the very misunderstanding we're trying to cure.
So every process decision below serves one goal: *the record must faithfully report what
the textbook teaches, grounded in its own words.*

Three sub-insights everything else follows from:

1. **Facts are not copyrightable; expression is.** We store extracted facts + short cited
   quotes (≤2 sentences) + links. Never redistribute scans. This is what makes the dataset
   publishable and legal. (See `prior-art.md` §4.)
2. **Divergence is the product, not a bug.** When countries teach the same event
   differently — or omit it — that's first-class data. We show it, never adjudicate it.
   The readme's rule: "Just leave it, show the differences."
3. **Cheap models fail in *mechanically detectable* ways.** A weak model's hallucinations
   are mostly fabricated quotes, invented theme keys, bad dates — all catchable by code.
   This is why the tiered pipeline (below) works: deterministic validation catches the
   detectable failures, and a strong model only judges what's left (meaning).

---

## 2. The extraction pipeline (3 tiers)

```
TIER 1  cheap LLM (deepseek-v4-flash; kimi-k2.6 fallback)   drafts 3-6 events/chapter
TIER 2  scripts/extract_llm.py validator (no LLM, free)      rejects the mechanically-checkable
TIER 3  Claude audit (workflow agent, or inline)             judges MEANING, sets status:verified
```

**Tier 2 catches** (feeds failures back to Tier 1, up to `--retries N`): quote not verbatim
in source · theme not in vocabulary · invented global_key · id collision/format · non-integer
dates · missing schema fields · emphasis out of 1-5 · status≠extracted.

**Tier 3 (Claude) catches** what code can't: summary reflects the chapter (not the model's
outside knowledge) · framing notes neutral & insightful · themes attached only where the
textbook attaches the spirit · valence errors (e.g. tagging a victor's remorse as
`defeat-reckoning`) · alignment keys genuinely applicable · translations faithful. Then it
sets `status: "verified"` and writes to `data/extracted/<cc>/`.

**The division of labor, proven by held-out eval** (`llm-extraction.md`): cheap model owns
events/dates/quotes/summaries; Claude owns themes + framing. Each is weakest exactly where
the other is strong.

### Provider notes (hard-won; codified in extract_llm.py)
- **deepseek-v4-flash** — the workhorse. ~30s/round, cents/chapter, reliable. Use `--retries 4`.
  Prompt-caching makes retry rounds nearly free on input tokens.
- **kimi-k2.6** — the quality fallback (262k ctx, swallows oversized units). Quirks: rejects
  any `temperature ≠ 1`; fences JSON even in json_object mode; reasoning eats the output
  budget (needs `max_tokens` ~32k); `.cn` endpoint, not `.ai`, for the key we have.
  **Content-filters some topics** (refused a WWII unit) — a real per-country consideration.
- Keys live in `keeees.ke` (gitignored). Script reads `DEEPSEEK_API_KEY` / `KIMI_API_KEY`.
- `set -a; source keeees.ke; set +a` before any run.
- **Jurisdiction-diversity rule** (added 2026-07-06): a refusal is a *loud* failure — caught
  instantly, unit re-routed (recorded filter events so far: 1, kimi, a WWII unit). The real
  risk is *silent event-selection bias*: the drafter chooses which 3-6 passages become
  events, and a model whose home jurisdiction is an actor in the chapter could quietly
  under-surface a paragraph. Rule: for such units (modern China, and any chapter where the
  provider's government is a party), draft with a provider from a **different jurisdiction**
  — the driver is provider-agnostic (`--provider custom` + `LLM_BASE_URL`/`LLM_MODEL`/
  `LLM_API_KEY`, any OpenAI-compatible API; Haiku/Mistral/Llama-host class all work).
  For the China lane: **dual-extract** sensitive units with two providers from different
  jurisdictions and diff the event coverage; disagreements go to Tier-3. The verbatim-quote
  gate + Claude audit already block silent *rewriting*; this rule closes silent *omission*.
  **Reverse-bias caveat (2026-07-21, SG):** a brief that emphasizes watching the sensitive
  content produces the mirror failure — the drafter surfaces ONLY that content and skips
  the unit's other majors. Jurisdiction briefs must ask for the unit's full skeleton first,
  naming the sensitive content as a completeness check within it, never as the assignment.

---

## 3. The per-country routine

For each new country, run the **generalized workflow** (saved script, see §5). It does:

1. **Enumerate** (1 agent): download the official textbook PDFs/HTML (see `sources.md` for
   per-country URLs), extract text, split into **extraction units** of ~3-8k words / ≤60KB,
   capped at ~24 units. One chapter per unit; merge small, split huge. Writes
   `data/sources/<cc>/chapters/<slug>.txt` + `data/sources/<cc>/manifest.json`.
2. **Cheap Extract** (1 runner agent/unit, model: haiku): shells `extract_llm.py` with
   deepseek `--retries 4`; on failure, one kimi round. Drafts → `data/drafts/<cc>/`.
3. **Audit** (1 Claude agent/unit, pipelined): the Tier-3 audit; verified files →
   `data/extracted/<cc>/`, drafts deleted.
4. **Mine** (fleets; docs/MINING.md §3-3½): the lane is NOT landed until the mining layer
   covers it — `mine_dump.py` (+ `--tag`) → `mine_prep.py` (pre-fills known resolutions,
   emits only-new fleet files) → haiku normalization batches (figures/places) + sonnet
   stance tagging vs `schema/values.md` → `mine_prep.py --merge` →
   `consolidate_mined.py --check --build` + `consolidate_stance.py --build` →
   `check_mining_parity.py` exits green. (Rule added 2026-07-19 after US/FR/IN-whp
   landed unmined — 1,340 events of silent debt.)

Then **consolidate** (main loop, see §4 checklist).

### Rules for the audit (give these to every Tier-3 agent)
- `summary_as_taught`: 2-5 sentences, the **textbook's framing**, written to *move the reader
  the way the chapter does* (the user's success metric is emotional resonance — grounded).
- Tag a theme only when **the textbook itself attaches that spirit**. Empty themes > forced tags.
- `framing_notes`: descriptive, never accusatory. Note what's stressed/softened/omitted/unique.
  Flag **divergence-watch** when another country teaches it oppositely — descriptively.
- `alignment.global_key` only from `data/global-events.json`. Verify any wikidata Q-id via the
  API (`wbsearchentities`) — never guess.
- `id`: `<cc>-<slug>`, check no collision across `data/extracted/**` and `data/pilot/`.
- Re-run `--validate-only` after edits; 0 problems before promoting.

---

## 4. Consolidation checklist (after each country lands)

```bash
set -a; source keeees.ke; set +a                 # if any re-runs needed
python3 scripts/build_viz_data.py                # merges + asserts id uniqueness & known countries
```
Then:
- [ ] Recover failed drafts: re-validate with `--validate-only`; many failures are validator
      false-negatives (see §6) → pass instantly after a fix. Genuine paraphrases → hand the
      draft to an audit agent with "fix-or-drop the flagged quote."
- [ ] **Prune superseded samples**: when real data covers a pilot sample, remove it from
      `data/pilot/pilot.json` (e.g. removed `gr-1821`, `gr-wwii`, `gr-civil-war`). Keep samples
      whose era isn't extracted yet (ancient-Greece samples stay until Α΄/Β΄ Λυκείου books).
- [ ] Register the country in `data/countries.json` (code, name, name_local, color) — this sets
      lane order and must exist before build.
- [ ] Add new **alignment keys** to `data/global-events.json`; tag the same key on *every*
      country that teaches the event/spirit (both sides of a divergence). Run the candidate
      hunt as a **topic-keyword sweep over titles+summaries of ALL lanes**, not just
      new-lane-vs-registry — pairwise overlap between older lanes accumulates as silent
      debt otherwise (FIELD-NOTES 2026-07-14: cultural-revolution sat taught-by-four,
      tagged-by-none). Verify every Q-id via the API; check `also` for events whose
      primary key is taken.
- [ ] **Grow the theme vocabulary if warranted** (see §7).
- [ ] **Mining parity gate**: `python3 scripts/check_mining_parity.py` must exit 0 —
      every new event stance-tagged, every new actor/location surface in the registries
      (§3 step 4; backfill path docs/MINING.md §3½). `build_viz_data.py` also prints a
      ⚠ MINING PARITY warning when stance coverage lags, so skipping this line still
      gets caught at build. A lane is not landed until mined.
- [ ] Screenshot via headless Chrome (see §5) and eyeball density/labels.
- [ ] Update `PLAN.md` status + this country's `manifest.json` (incl. any omissions found).
- [ ] **Append new hard-won findings to `FIELD-NOTES.md`** (append protocol at its top) —
      war stories, surprises, new risk classes. If nothing surprised you, say so honestly
      and skip; don't pad the ledger.

---

## 5. Scripts & commands (the toolbox)

| script | what | run |
|---|---|---|
| `scripts/extract_llm.py` | Tier-1 driver + Tier-2 validator. Drives deepseek/kimi, retries against the mechanical gate, keeps failed drafts for diagnosis. | `--provider deepseek --retries 4 --source-file X.txt --country CC --source-title "..." --source-url "..." --out draft.json` |
| ↳ validate only | run the gate on any file (no API) | `--validate-only F.json --pdf X.pdf` (or `--source-file X.txt`) |
| ↳ eval | run on lehs101 (gold exists) for model comparison | `--provider kimi --eval` |
| `scripts/build_viz_data.py` | merge pilot + all `data/extracted/**` + global-events → `viz/data.js`. Asserts no dup ids, all countries registered. | `python3 scripts/build_viz_data.py` |
| `scripts/check_quote_compliance.py` | T0 publication-posture sweep: every event cites source title+URL; quotes ≤2 sentences / ≤350 chars (script-aware terminators, era-abbreviation handling). Exit 1 on citation failures; quote flags are for Tier-3 eyeball. | `python3 scripts/check_quote_compliance.py` |
| `scripts/check_mining_parity.py` | the landing gate: mined layer covers the corpus (stance ids + actor/place surfaces per lane); flags stale coverage. Exit 1 on gaps. | `python3 scripts/check_mining_parity.py` |
| `scripts/mine_prep.py` | incremental mining backfill: pre-fills already-known resolutions from the registries/sidecars, emits only-new fleet files + manifest; `--merge` recombines after fleets. | prep → fleets → `--merge` (docs/MINING.md §3½) |
| `scripts/tr_extract.py`, `tr_units.py` | one-off helpers from the Turkey run (PDF dump, DP unit-partition). Country-specific; reference, not general. | — |

**Headless screenshot** (verify the viz without a human):
```bash
"/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" --headless --disable-gpu \
  --window-size=1440,1250 --screenshot=/tmp/v.png --virtual-time-budget=3500 \
  "file://$PWD/viz/index.html"            # add #e=<event-id> or #k=<align-key> to deep-link
```
The viz reads `viz/data.js` (file://-safe, no server). Deep-link hashes (combinable with `&`):
`#e=jp-wwii` opens an event; `#k=national-liberation` activates an alignment/spirit thread;
`#t=uprooted` lights a theme; `#y=1900,2022` zooms to a year range (also reachable in the UI
via era chips, drag-brush, ⌘/Ctrl-scroll; double-click or Esc resets); `#c=EG&m=others&by=GR`
focuses a country's gaze view (tap any country name/lane label — its own telling vs. what
other lanes write about it; the gaze index is computed in build_viz_data.py, navigation
metadata only). For screenshots,
`--window-size=1440,1750` captures all 7 lanes; add `#y=` to verify zoomed density.
**`viz/tellings.html`** is the reading companion: no hash → index of all threads;
`#k=<align-key>` → the full "one event, N tellings" page (tellings grouped by country,
quotes as centerpieces, RTL-safe). Registry `note` fields are **reader-facing prose** —
keep maintainer bookkeeping out of them (cross-links already live in `alignment.also`).

**Source text extraction** (pypdf installed in user site-packages):
```python
from pypdf import PdfReader
r = PdfReader('x.pdf'); text = "\n".join((p.extract_text() or "") for p in r.pages)
```

---

## 6. Validator failure classes (each fixed once, free forever)

The validator's verbatim-quote check evolved by meeting real PDF/text-layer artifacts. The
threshold and tolerances were set **empirically** (page-break quotes score 0.79-0.81 shingle
coverage, paraphrase 0.00, stitched-sentences 0.70 → threshold **0.75**). Handled now in `_norm`
+ `quote_in_text`:
- **Unicode punctuation** — curly quotes ' ' " ", en/em dashes – —, ellipsis … → normalized.
- **Ligatures** — ﬁ ﬂ ﬀ ﬃ ﬄ → fi fl ff ffi ffl.
- **Line-break hyphenation** — `conver-\nsion` → hyphens stripped both sides (lossless for compare).
- **Page-break interruption** — running headers/captions split a quote across pages →
  shingle-coverage match (8-word windows, ≥0.75 must hit).
- **Explicit omission markers** — `[...]` / `…` in a quote → split into segments, each verbatim.

- **RTL (Persian/Arabic) — a whole artifact family** (learned on Iran, 2026-07-02):
  (a) **pypdf scrambles RTL word order** — the unit text itself becomes word-salad; no
  normalizer can fix it. Use **PyMuPDF (fitz)** for RTL PDFs, and eyeball a body page before
  trusting any "text layer OK" check. (b) Legacy fonts inside otherwise-clean books produce
  Arabic ي/ك and **inverted lam-alef** (تحوالت for تحولات) on some pages — measure per-unit
  with the Arabic-yeh ratio; treat garbled passages as unreadable. (c) `_norm` strips
  **kashida (U+0640) + Arabic diacritics (U+064B-652, U+0670)** + ZWNJ/ZWJ, maps letter
  variants. (d) Poetry: models quote hemistichs joined with " / " — the validator treats
  it as a segment separator, like [...]. (e) **The bigger sibling (Egypt, 2026-07-06):
  whole books can be raster scans with NO text layer** → OCR lane via macOS Vision ar-SA
  (`scripts/ocr_vision.swift`, resumable; ~220dpi PyMuPDF renders). After OCR the
  verbatim-quote gate is *circular* (it validates against OCR output), so Tier-3 audits
  for OCR lanes must render-check quotes against the page image; realistic error classes:
  stylized-print dot confusions (ق→ف) and figure/map labels interleaved into the flow.
  (f) **CJK (China, 2026-07-07):** whitespace tokenization silently breaks EVERY gate
  built on it — three validator sites shared the bug (`_tokens()` now serves all three);
  born-digital PEP PDFs can hide **private-use-area glyphs** (U+E797) inside
  transliterated names — copy the exact bytes; and drafts cite the "PDF PAGE N" marker
  instead of the printed page (offsets +5/+7 per book) — the prompt now demands printed
  pages, and a locator sweep belongs in every CJK lane's consolidation.

**Lesson:** when *two different models* both "fail" the same quote after many retries, suspect
the validator, not the models. Diagnose by reading the raw source around the quote. Most such
failures recover offline with zero new API cost.

**Escalation path when the cheap model can't quote a script reliably** (Iran): after ~5
deepseek rounds still failing on many quotes (mixed near-miss coverage + zero-coverage
half-corrected legacy text), stop paying for more rounds — promote the drafts with
known-issues notes and send them to Tier-3 audits with explicit QUOTE-REPAIR duty (the
auditor re-copies each flagged quote verbatim from clean source passages, or swaps to a
clean supporting quote). Claude's verbatim copying is reliable across scripts; the cheap
model still did the drafting work, so the economics hold.

Other operational gotchas:
- Background `tail`-buffered command output can read empty mid-run — wait for the completion
  notification, don't conclude "still running" from an empty read.
- Workflow `args` may arrive as a JSON **string**, not an object — scripts parse defensively:
  `const A = typeof args==='string' ? JSON.parse(args) : (args||{})`.
- EBA (Turkey) and elearn.moe.gov.et (Ethiopia) **silently truncate** large downloads — use
  `curl -C - ` resume loops and verify with `file` / pypdf parse before trusting a PDF.
- A geo-fenced state portal may have an **open CDN backing store** (Egypt:
  studentbooks.moe.gov.eg 403s abroad, but `elearnningcontent.blob.core.windows.net`
  serves the same files with Content-MD5 headers → provable byte-identity with the
  ministry originals). Hunt the blob URLs via mirror sites, download from the CDN,
  record official page + acquisition URL + checksum match in the manifest.
- Subagents can hit the **session token limit** (resets daily) — when they do, the main loop
  can still do audits inline. We finished Turkey's last 2 units that way.

---

## 7. The theme vocabulary & its growth protocol

`schema/themes.md` is the controlled vocabulary of shared human **spirits** (heroism,
sacrifice, refusing-gold, women-rising, …). It is **static within an extraction run**
(the validator hard-rejects unknown keys) but **grows between runs, by evidence**:

1. Extractors/auditors meeting a spirit with no key put a candidate in the optional
   `themes_proposed` field (free-form, not validated).
2. After a country lands, a candidate is **promoted** into the table when the spirit appears
   in events from **≥2 countries**. The validator parses the table → new key is instantly legal.
3. **Backfill**: retag earlier events that carried the spirit without a key.
4. Never rename/repurpose a key (ids are forever); deprecate by note.

History: started at 20 (a pre-data guess capped "~25"). After 172 events, 44 had empty themes
clustering into 7 new spirits → added `knowledge-quest`, `art-soul`, `uprooted`, `never-again`,
`one-earth`, `critical-eye`, `common-life`; backfilled 31 events.

---

## 8. Data model & layout (quick ref)

- **Event** = one historical event *as taught by one country* (`schema/event.schema.json`).
  Same real event → one record per country, linked by `alignment.global_key` (+ optional
  Wikidata Q-id as neutral anchor). The unit of the whole project.
- **Alignment keys** (`data/global-events.json`): `kind:"event"` = same real event in N books
  (anchor: Q-id); `kind:"spirit"` = same human spirit via *different* stories (the heart).
  Current: wwii, fall-of-constantinople, conquest-of-mexico, harappan-civilisation,
  cyprus-divide (events); honored-sacrifice, national-liberation (spirits).
- **Status ladder**: `sample` (hand-authored pilot) → `extracted` (cheap-model draft, gated) →
  `verified` (Claude-audited). Only build from these; the viz badges them.
```
data/
  countries.json            lane registry (order, color) — MUST list a country before build
  global-events.json        alignment-key registry
  pilot/pilot.json          illustrative samples (status:sample) — prune as real data lands
  sources/<cc>/             manifest.json + chapters/*.txt + raw PDFs (PDFs gitignored)
  drafts/<cc>/              Tier-1 drafts awaiting audit (transient)
  extracted/<cc>/           verified events — the real corpus
scripts/   build_viz_data.py · extract_llm.py
viz/       index.html (reads data.js) · data.js (generated — never hand-edit)
```

---

## 9. Standing principles (operationalized from the readme)

1. History is neutral; parties/governments may not be — record what is *taught*, cite it.
2. Whitewashing exists — don't fix it, **show it**. Omissions are data (e.g. NCERT's
   rationalisation deleted "Understanding Partition" & the Mughal-courts chapter — recorded
   in the manifest, not silently dropped).
3. The point is the **shared spirit** AND the honest **differences**. Both, always.
4. Make people *moved, easily* — quotes as epigraphs, side-by-side tellings, beautiful quiet
   typography over dashboards. One moving juxtaposition beats ten charts.
5. **No one country. One earth.**

---

## 10. Status & next (updated 2026-07-23)

**Addendum 2026-07-23 — RUSSIA LANDS. Thirteen lanes · 3,732 events · parity green.**
The 23-agent Tier-3 fleet promoted 470 supplement events at 0 validator problems
(166 prefix + 470 = 635 RU events, 2nd-largest lane). Every known gap closed in the
same pass: the first real Poltava, the Ugra Stand restored from its dedicated
article, the Mongol conquest proper (mongol-invasions gains its 5th lane), and the
1921–23 famine — found under the portal's /read/ tree that the course-tree sweep
never visited (a course-tree sweep is not a portal sweep; FIELD-NOTES). Registry:
8 new keys (yugoslav-wars, league-of-nations, treaty-of-versailles-1919 with six
lanes on arrival, munich-agreement-1938, molotov-ribbentrop-pact-1939,
soviet-union-dissolution-1991, time-of-troubles single-lane per the Harappa
precedent, space-race), 21 notes refreshed, 75 events tagged across 9 lanes;
atomic-bombings reaches NINE lanes (Russia teaches a demonstration aimed at
Moscow, beside a hibakusha's testimony); cuban-missile-crisis six. Themes:
mercy-in-victory promoted (EG+RU); ideology-versus-expertise 3rd lane, 7 events
deep. The record-don't-grade discipline held under pressure and cut both ways —
the GKChP arc trends toward vindicating the plotters and is recorded so; the
book condemns Solzhenitsyn, not the Gulag, and is recorded so; the state line
argues with itself over Munich→Pact causation (three articles, three framings)
and the disagreement is the data. Defect classes crystallized for FIELD-NOTES:
outside-knowledge ATTRIBUTION (Terekhov/Prittwitz wrong-guess proofs),
closing-guillemet punctuation drift, cross-tree verbatim republication (fingerprint
content, not URLs), headline-vs-body mismatch, silent Tier-1 skips (sweep
manifest-vs-outputs before declaring a fleet done), the 64k output-cap kill
(no-echo guard), NBSP/soft-hyphen invisibles (\u00ad now stripped in _norm).
Validator: source.kind enum aligned + 124 stragglers normalized; null-quote and
URL-drift WARNs live at Tier-2. Mining: incremental prep emitted exactly the RU
delta (1,965 figure rows / 823 places / 635 stance events), 89/89 batches green,
figures.json 8,360 canonical (Hitler/Mussolini/USSR at 10 lanes), places.json
2,452 (1,107 geocoded). Viz: 13 countries, gaze index 987 cross-gaze events.

Superseded header — ## 10. Status & next (updated 2026-07-22)

**Addendum 2026-07-22 — Singapore at full weight, Russia under construction.** The
HistorySG sweep: 567-article catalog (the ~283 estimate was an undercount), 516
fetched, 32 units, +231 events → **SG 325**, mined to parity in the same pass.
Audits: ~40 restorations, the 4-class fabrication taxonomy (outside-knowledge /
cross-article bleed / null-quote fill / quote-laundering incl. a subject-swap that
passed shingle at 91%), undercoverage-restoration now a standing Tier-3 duty for
encyclopedia-bundle lanes. Russia: 35 prefix units audited (166 events; 4
fabrications killed; russian-revolution finally answered by its home lane), the
truncation bug diagnosed and pass-2-refetched (1,519 articles), core curation
183 articles → 88 supplement units drafting. Tooling hardened: in-python
--max-wall (the SSE-keepalive/timeout saga, FIELD-NOTES 2026-07-22),
prep stale-output clearing, viz --exclude for mid-construction lanes,
health-probe-the-generation-path rule.

Superseded header — ## 10. Status & next (updated 2026-07-21)

**Twelve lanes. 2,866 events. Singapore lands in garden-city green — the first lane
born under the mining-parity gate — and the mining layer catches up with the whole
corpus.** Three days, three milestones. (1) **The workflow closed its own gap**:
mining is now part of the landing definition (§3 step 4 + §4 gate +
check_mining_parity.py), after 1,340 events of silent debt were found pending.
(2) **The backfill cleared that debt and audited everything**: the first full
spot audit found stance judgment trustworthy in all 11 lanes (106/110, zero valence
swaps) and normalization hiding four identity-bug classes, all fixed at the row
level (Athens→Athens-Georgia homonym capture → P17 guard; accent-split Tenochtitlán
→ accent-fold grouping; JP's canonical echoes → 95 rows repaired so アテネ finally
merges with Athens; compound-place collapse → recorded v3 debt). Values vocabulary
v2.1: 21 virtues / 11 vices; six keys promoted on cross-cohort evidence
(resource-sovereignty, hypocrisy, critical-eye, generosity, cultural-pride,
endurance). (3) **Singapore, the 12th lane** (94 events, 17 units): a Japan-shape
layered lane — 13 SEAB/MOE syllabuses + HistorySG, the National Library Board's
narrative encyclopedia, all checksum-verified official sources. Tier-1: deepseek 12
+ minimax 1 + haiku 3 (jurisdiction-flagged) + 1 quote-repair unit. A platform
stall storm killed two fleets mid-run; the relaunch-spec + staggered-wave recovery
held, and 12 of 17 Tier-3 audits ran inline — restoring six drafter omissions
(Korean War, **Third Indochina War — a Southeast Asian Cold War telling no other
lane carries**, Militarist Japan as taught by the occupied country, WWII's
twin-outbreak structure, Vietnam, 2174's colonial skeleton), deleting an
outside-knowledge Pangkor Treaty claim, and mapping the fabricated-locator class
(FIELD-NOTES 2026-07-21). SG joins cold-war ×5, korean-war ×3, cuban-missile-crisis
×2, vietnam-war ×3, wwi, wwii; four keys wait for partners (fall-of-singapore-1942,
konfrontasi-1963, singapore-separation-1965, third-indochina-war). Its stance
fingerprint reads like its curriculum: one-earth ×7, builders ×6, popular-sovereignty
×5, knowledge-quest/critical-eye ×7 — the state that teaches governance as creed and
history as method. The separation event carries the lane's one defeat-reckoning:
independence as grief. Gaze index 846. United States becomes the first figure taught
in all 12 lanes. Registry rebuild now carries Wikidata verification forward
(verified/rejected/searched states survive rebuilds — the wipe-and-reverify cycle is
dead). Per-lane detail above; war stories in FIELD-NOTES 2026-07-19/21.

Next, in the user's decided order: **Russia, the 13th lane** (the state
unified-textbook line; near-Tier-A). Parked behind it: the open-sourcing pass,
Phase 1b museums, the SG spot audit riding the next audit pass, and the JP-style
re-kind sweep for other v1 lanes' long tails.

Superseded — **Status (2026-07-15):**
**Eleven lanes. 2,772 events. France lands in bleu de France — and the registry
learned that process keys were hiding seven-lane threads.** The France lane landed
2026-07-15 in one session: Lelivrescolaire.fr Histoire 2de/1re/Terminale (the first
web-native lane — GraphQL API, per-section URL locators via the new `--locator-hint`;
33 units, 210 events, the first lane ever to land with ZERO T0 quote flags). Pipeline
firsts: minimax-m3 joined the provider pool (round-0 pass on the held-out eval;
language-dependent reasoning inflation on French → 40k budget, 22/11 split with
cross-provider fallback — each provider rescued a unit the other failed, and one
both-provider failure landed via the Iran quote-repair path). The §2 jurisdiction rule
scored its cleanest result: both CN-jurisdiction drafters chose ZERO China events in
back-to-back Terminale units (one with a dedicated «Le rôle de la Chine» subsection) —
9 events restored from chapter text, plus a softer de-emphasis pattern (quoteless
Tiananmen, BRI-as-clause) on two more units (FIELD-NOTES 2026-07-15). Registry: **130
keys** (+22 in one consolidation): the process-key excavation (berlin-wall ×6 lanes,
cuban-missile-crisis ×5, vietnam-war ×4 — all previously invisible inside cold-war;
§4 sweep now looks INSIDE broad keys), the big-fanout set (great-depression ×6,
european-union ×4 incl. the US event whose framing_notes begged for the key,
september-11-2001, italian- + german-unification-1871 ×5, apartheid-end-1994,
rwandan-genocide-1994, gulf-war-1991), the FR-anchored set (treaty-of-tordesillas,
english-revolution-1688 — CN teaches 1640-1688 as one arc, edict-of-milan with GR+IR
both teaching Constantine, roman-republic-founding, pact-of-umar — FR and US quote
overlapping clauses of the same document, spanish-civil-war, soviet-great-terror,
iranian-revolution-1979, great-leap-forward — CN's 'adjustment' vs FR/US 'famine',
three-orders-society — IN teaches the ideology's invention, FR the society that lived
it, and marriage-equality, a spirit: same year, statute vs court). Backfilled at
consolidation from h1-11's Décentrement boxes: fr-may-fourth-1919 (the treaty-host's
own telling — 3rd lane) and fr-gandhi-trial-1922. french-revolution crowding thinned
5→2 primaries (new debt shape: an owning lane over-tagging its crown jewel). Themes:
**49** (+4: ordained-hierarchy — IN teaches the three-orders ideology's birth, FR its
long life · colonial-extraction ×3 lanes · immigrant-exclusion — Chinese Exclusion
Act meets Aigues-Mortes · reform-unravels — perestroika told by CN+FR); themes.md
gained a usage-notes section (martyrdom≠never-again, 3 mis-tags in one batch). Gaze
index 809. Validator: Tier-2 quote caps now IMPORT the T0 gate's (350/2-sent — the
07-13 drift debt closed); precision+subject enums enforced (8 legacy values
normalized); "(doc. N)" false-terminator fixed; the verbatim gate's gray-zone family
(insertion/splice/graft/footnote-digit) is mapped with a WARN-tier fix queued
(FIELD-NOTES 2026-07-15). Coverage note of the lane: the paywall follows recency
(the whole programme free; every locked dossier is current affairs), and the
Ve-République chapter gives the Bataclan attacks one bare timeline label — recorded,
not judged.

Superseded — Ten lanes / 2,562 events (2026-07-14): India tells the world's story too — including the chapters
its curriculum deleted. The India lane grew its world-history subject 2026-07-14:
NCERT Class XI *Themes in World History*, 20 units, 134 events — among them the FOUR
themes the 2022 'rationalisation' cut (From the Beginning of Time, The Central Islamic
Lands, Confrontation of Cultures, The Industrial Revolution), extracted from the
archived pre-2022 edition as first-class `in-whp-*` units: the omission's own content
is now in the corpus. Ground-truthing lessons (news-memory names 3 deleted chapters;
the book's contents pages prove 4; slot-renumbering trap kehs104≠kehs104) are in the
manifest omissions_note + FIELD-NOTES 2026-07-14. Registry: **108 keys** (+30 in one
consolidation): the China-modern set (first/second-opium-war, taiping, may-fourth,
long-march, prc-founding-1949, cultural-revolution — FOUR lanes taught it untagged —
and tiananmen-1989, whose note records that IN/US/MX teach it while CN's current books
omit it); the deep-past set (epic-of-gilgamesh ×5 lanes, cuneiform-writing,
neolithic-revolution, paleolithic-cave-art, human-origins — ET's Lucy joins IN's
Olduvai/Laetoli); the Islamic-civilization set (first-fitna-656, abbasid-revolution,
translation-movement ×4 lanes, ibn-sina-canon, shahnama-firdausi — India teaching
Iran's epic — seljuk-rise with IR+TR both teaching Dandanqan, abd-al-malik-reforms);
Europe/Americas (black-death, augustus-principate, printing-revolution — CN's chain
Cai Lun→Bi Sheng→Gutenberg — perry-expedition-1853, genghis-unification-1206,
conquest-of-peru, atlantic-slave-trade — ET names it a crime against humanity, JP
teaches Europe's prosperity as Africa's devastation — trail-of-tears taught by
US+JP+IN, california-gold-rush, pontiac-rebellion). Several were 3-4-lane threads
sitting complete-but-untagged from earlier lanes — the §4 alignment step is now a
keyword sweep across ALL lanes, not new-lane-vs-registry (FIELD-NOTES 2026-07-14).
Themes: **45** (+5 promoted: flood-memory IN+CN+US · sacred-land IN+US ·
cradle-of-humankind IN+ET · crushed-dissent — Peterloo, Gwangju, Tiananmen, the
Athens Polytechnic, Kent State: three continents of the same gunfire · and
ideology-versus-expertise IN+CN). Gaze index 762 cross-gaze events. Compliance: 0
citation failures; the one new-file quote flag (Peterloo, 364 chars) trimmed with an
omission marker and re-validated.

Superseded — Ten lanes / 2,419 events (2026-07-14): The US lane grew its world-history subject
2026-07-14: OpenStax World History Vols. 1–2 (1,514 pp, 92 units, 628 events — the lane
now totals 987 across three books). The run survived deepseek dying mid-fleet (402,
again): 32 units drafted before death, 45 flagged units covered by their Haiku dual
drafts, 29 gap units Haiku-drafted per the recovery path; 15-agent Tier-3 fleet audited
all four draft states. **The jurisdiction-diversity rule scored its first confirmed
catch** — the CN drafter omitted both Opium Wars; the diff restored them (FIELD-NOTES
2026-07-14). Registry: **78 keys** (+23 in one consolidation — iran-1953-coup,
manzikert, adwa, karbala, fatimid-caliphate, al-andalus, zheng-he, suez-1956,
six-day-war, balfour + sykes-picot, salt-march, holocaust, armenian-genocide,
communist-manifesto, enlightenment, cyrus-takes-babylon, qadesh, phoenician-alphabet,
mexican-independence-war, mansa-musa, aksum-christianization, great-schism…); the
russian-revolution key backfilled across SEVEN lanes. Themes: **40** (+2 promoted:
maat-justice EG+US, guardians-of-memory CN+US). Gaze index 388→704 cross-gaze events —
the US now looks outward. Validator: spaced-ellipsis omission fixed in both gates;
schema-enum pass (subject/precision) queued. DEBT CLOSED 2026-07-15: deepseek
recharged; all 36 single-jurisdiction units re-drafted CN-side + coverage-diffed
(9 events added → **2,428 total**, 15 folds, 4 bias catches — the omission class
mapped precisely: contested modern-political China content drops while ancient
atrocities pass at full strength; FIELD-NOTES 2026-07-15). kimi remains suspended;
deepseek is live again.

Superseded — Ten lanes / 1,791 events (2026-07-13): **national-history only.** The United States landed 2026-07-13: 359
events from 61 units of OpenStax *U.S. History* (987 pp, born-digital — easiest text
lane yet) — the first openly-licensed lane (CC BY-NC-SA 4.0; posture deliberately rides
§107 fair use + Feist instead, to keep SA out of our CC BY dataset — see RIGHTS.md) and
the **second full run of the §2 jurisdiction-diversity rule, in mirror image**: 8 modern
units dual-extracted (deepseek CN + Haiku US), Tier-3 diff verdict = no jurisdictional
bias either direction; every major omission was missed by BOTH drafters (incl.
Nixon-in-China, the rule's exact target content) — the diff's practical yield is
attention-budget recovery (FIELD-NOTES 2026-07-13). Registry: **55 keys** (+8, five
fulfilling pending partners: american-revolution, american-civil-war,
us-civil-rights-movement — all with China's own tellings — iran-hostage-crisis-1979
(both sides of the same embassy doors), camp-david-accords-1978 (EG); plus
mexican-american-war, spanish-american-war-1898, boxer-rebellion-1900 — the US↔MX and
US↔CN divergence pairs, with the 450M-tael indemnity absent from the US telling as
first-class omission data). korean-war is now four books; **atomic-bombings is six —
the dropper's own telling, quoted through survivor testimony**. Themes hold at 38 (all
US spirit candidates are 1-lane so far: historical-amnesia, immigrant-exclusion,
self-emancipation). Validator: the shingle gate's blind-spot family mapped (5 auditor
findings, one FIELD-NOTES entry); compliance sweep's Roman-numeral zero-width bug fixed
(flags 105→102 while the corpus grew 25%); Tier-2/T0 quote-cap mismatch queued for a
patch before the next lane.

Superseded status — Nine lanes / 1,432 events (2026-07-10): (the queued Iran
women-of-Mashruteh sidebar landed as `ir-women-of-mashruteh` — render-checked against
the page image per the §6 RTL rules; and the taste quiz was re-validated at 9 lanes:
every lane recovered by its ideal player, EG softest at 60% bleeding to GR/IR — the
hub-civilization overlap — while MX sharpened 78→88% as more lanes entered the
z-scores.) China landed 2026-07-07 (269 events, 35
units from 5 byte-verified ministry volumes) — the first full run of the §2
jurisdiction-diversity rule: 23 modern units dual-extracted (deepseek + Haiku agents),
coverage-diffs adjudicated by the Tier-3 fleet (~15 silent omissions restored,
fabrications caught in both directions — see FIELD-NOTES 2026-07-07). Registry: **47
keys** (+9: gandhi-non-cooperation, mexican-constitution-1917, korean-war ×3 countries,
silk-road ×3 shores, alexander-conquests ×4, columbian-exchange, meiji-restoration,
bandung-non-aligned, xinhai-1911 — fulfilling the Iranian-constitutional key's oldest
pending partner). Themes: **38** (+4 promoted: unequal-treaty, rule-of-law,
popular-sovereignty, ethnic-fusion; taught-the-world backfilled to 4 countries via
tr-tulip-age). Validator: unified CJK tokenizer; prompt demands printed-page locators.

Superseded status for reference — Eight lanes / 1,162 events (2026-07-06): Egypt landed 2026-07-06 (162 events, 29
OCR'd units, every quote render-checked against page images — the first scan-only lane).
The lane survived BOTH cheap providers dying mid-run (kimi suspended, deepseek 402):
kept failed-drafts + Tier-3 quote-repair recovered 20/22 units, 2 were audit-drafted.
Registry: **38 keys** (+11 in one day — the hub-civilization effect, see FIELD-NOTES);
theme vocabulary: **34** (+6 promoted with cross-country evidence: tolerance,
state-building, foreign-exploitation, thwarted-reform, taught-the-world,
interfaith-unity). Validator hardened: min-quote-length, ى/ي, SSE streaming + 16k
output cap for Arabic drafts.

The lanes: India (NCERT XII) · Greece (Α΄/Β΄/Γ΄ Λυκείου + 1821) · Turkey (4 MEB books)
· Ethiopia (History 9-12) · Mexico (5 Telebachillerato books incl. the first literature
corpus) · Japan (four-layer free-source lane — docs/sources-japan.md) · Iran
(chap.sch.ir Tarikh 1-3; the RTL lessons in §6) · **Egypt (MOE G10-12 history via the
ministry CDN; the scan-lane lessons in §6(e))**. Every event Tier-3 verified; the pilot
is retired. Highlight threads: fall-of-constantinople (4 tellings) ·
ancient-egypt-civilization (4 countries) · greek-1821 (now 3 voices: birthday, wound,
and the army sent) · greco-persian-wars (both shores) · nakba-1948 + october-war-1973
(the wound's neighbors). Git repo local since 2026-07-06 (born clean).
**Pending:** Japan textbook-scan upgrade (user buying/scanning 詳説日本史, 歴史総合,
言語文化 → OCR lane when scans arrive — reuse scripts/ocr_vision.swift); kimi remains
suspended (deepseek carried China solo; recharge or swap the fallback before a lane
that needs one).

Viz density upgrade landed 2026-07-06: zoom to any year range (era chips ·
drag-brush · ⌘-scroll · `#y=` deep links), density-adaptive relayout (label budget,
dot size/opacity, slot dodge recompute per view), a deep-time shelf (Lucy → Göbekli
Tepe now visible), rectangle-based label collision, and scale bounds derived from
the data so future events can't fall off the edges (see FIELD-NOTES 2026-07-06).

"One event, N tellings" pages landed the same day: `viz/tellings.html` (thread index +
per-key reading pages, linked from the timeline's epigraph/detail/header); registry
notes scrubbed to reader-facing prose.

The Phase 4½ taste quiz shipped the same day too: `viz/quiz.html` ("Where was your
heart schooled?") — see PLAN 4½ for the scoring design; `#demo` auto-plays to the
result screen for headless checks.

Egypt ran end-to-end the same day — sourcing (ministry CDN, byte-identical), Vision-OCR
(524 pp), 29 units, Tier-1 (streamed deepseek; survived both providers dying), 9-agent
sonnet Tier-3 fleet with render-check duty, consolidation (11 keys, 6 theme promotions,
lane registered, viz rebuilt). The audit-brief + consolidation-ledger pattern worked and
lives on in this section's history for the next scan lane.

Next, in the user's decided order (2026-07-19): (1) the mining backfill — clear the
US/FR/IN-whp debt (1,340 events; the §4 parity gate + §3 step 4 now make this
impossible to pend silently); (2) **Singapore, the 12th lane** (a standing user wish —
MOE syllabuses public, textbooks commercial: likely the second standards+open-materials
lane after Japan); (3) **Russia, the 13th lane** (the state unified-textbook line;
near-Tier-A). Parked behind those: the open-sourcing pass (docs/OPEN-SOURCING.md,
items 1-6 done) and Phase 1b museums (docs/museums.md).
