# Methodology — how a textbook lane gets built

This is the how-to behind the dataset: the pipeline that turns an official
high-school textbook into verified event records, and the rules that keep the
record faithful. It is written for a contributor adding their own country's lane.

Companion docs:
- `CONTRIBUTING.md` — the posture rules you must follow, and how to open a PR.
- `docs/MODEL-REQUIREMENTS.md` — which model tier each step genuinely needs, and why.
- `docs/sources.md` — where each country's textbooks live.
- `docs/RIGHTS.md` and `LICENSE-DATA.md` — the legal posture and per-source terms.

---

## 1. The core insight

**Extraction quality is the whole project.** A timeline of slightly-wrong
tellings would be worse than useless — it would manufacture the very
misunderstanding the project exists to cure. So every decision below serves one
goal: *the record must faithfully report what the textbook teaches, grounded in
its own words.*

Three sub-insights everything else follows from:

1. **Facts are not copyrightable; expression is.** The dataset stores extracted
   facts + short cited quotes (≤2 sentences) + links, and never redistributes
   scans. This is what makes it publishable and legal. (See `LICENSE-DATA.md`.)
2. **Divergence is the product, not a bug.** When countries teach the same event
   differently — or omit it — that is first-class data. Show it; never adjudicate it.
3. **Cheap models fail in *mechanically detectable* ways.** A weak model's
   hallucinations are mostly fabricated quotes, invented theme keys, and bad
   dates — all catchable by code. So deterministic validation catches the
   detectable failures, and a strong model only judges what is left: meaning.
   This is why the tiered pipeline below works.

---

## 2. The pipeline in three tiers

```
TIER 1  budget LLM (any OpenAI-compatible endpoint)   drafts 3–6 events/chapter
TIER 2  scripts/extract_llm.py validator (no LLM)     rejects the mechanically-checkable
TIER 3  frontier-model audit + maintainer             judges MEANING, sets status: verified
```

**Tier 2 rejects** (and feeds each failure back to Tier 1, up to `--retries N`):
a quote not verbatim in the source · a theme not in the vocabulary · an invented
`global_key` · an id collision or bad id format · non-integer dates · missing
schema fields · emphasis outside 1–5 · any `status` other than `extracted`.

**Tier 3 catches** what code cannot: whether the summary reflects the chapter
(not the model's outside knowledge) · framing notes that stay neutral and
insightful · themes attached only where the textbook attaches the spirit ·
valence errors (e.g. tagging a victor's remorse as a defeat-reckoning) ·
alignment keys that are genuinely applicable · faithful translations. Only then
does it set `status: "verified"`.

**The division of labor**, established by a held-out eval (see
`docs/MODEL-REQUIREMENTS.md`): the cheap model owns events, dates, quotes, and
summaries; the frontier model owns themes and framing. Each is weakest exactly
where the other is strong — which is the reason the whole thing is affordable.

---

## 3. Sourcing and legal posture

Start from the official source: the education ministry or its authorized
publisher. Record every acquisition in `data/sources/<cc>/manifest.json` — exact
edition, grade, book code / ISBN, the official page, the URL the bytes came from,
and how you verified them. **The books themselves are never committed**; the
manifest and links are the record. Per-country research is in `docs/sources.md`;
per-source rights in `docs/RIGHTS.md`.

Legal posture, non-negotiable:
- Store facts + quotes of ≤2 sentences with a page locator and a link. Never host
  scans, PDFs, or full text.
- **"State-published = public domain" is a US-only rule** — never assume it
  generalizes. Check each source's terms; worst case, keep the facts and shorten
  or drop that source's quotes — the schema survives that gracefully.
- `scripts/check_quote_compliance.py` sweeps every event for a source citation
  and quote length; run it before publishing a lane.

Verify bytes before trusting a download:
- Some state portals **silently truncate** large downloads. Use `curl -C -`
  resume loops and confirm with `file` plus a pypdf / PyMuPDF parse before
  trusting a PDF.
- A geo-fenced portal may have an **open CDN backing store** that serves the same
  files with `Content-MD5` headers — download from the CDN and record the
  official page, the acquisition URL, and the checksum match in the manifest as
  proof of byte-identity with the ministry originals.

Then split the source text into **extraction units** of ~3–8k words (≤~60KB),
one chapter per unit — merge small chapters, split huge ones, and cap at roughly
24 units per lane. Write each unit to `data/sources/<cc>/chapters/<slug>.txt`
alongside the manifest.

To pull text from a PDF:

```python
from pypdf import PdfReader                       # or PyMuPDF (fitz) for RTL — see §5
r = PdfReader("x.pdf"); text = "\n".join((p.extract_text() or "") for p in r.pages)
```

---

## 4. Tier-1 drafting — anyone can run this

Tier 1 is the open door: **any contributor with any OpenAI-compatible chat
endpoint can produce `extracted` drafts.** The driver is provider-agnostic.

```bash
# export your key(s) from a gitignored file — never commit keys
export LLM_API_KEY=...   LLM_BASE_URL=...   LLM_MODEL=...

python3 scripts/extract_llm.py \
  --provider custom \
  --source-file data/sources/<cc>/chapters/<slug>.txt \
  --country <cc> --source-title "..." --source-url "..." \
  --retries 4 --out data/drafts/<cc>/<slug>.json
```

The driver reads API keys from standard environment variables and keeps failed
drafts on disk for diagnosis. `--retries N` runs the Tier-2 gate after each round
and feeds the failures back to the model; prompt caching makes retry rounds
nearly free on input tokens. Budget models typically converge within ~4 rounds at
roughly cents and ~30 seconds per chapter. Which tier suffices for this step, and
why a budget model is safe here *only inside the validator loop*, is argued in
`docs/MODEL-REQUIREMENTS.md`.

Notes that transfer across providers:
- Endpoints have quirks the driver already absorbs per provider profile — some
  pin `temperature` to a fixed value, some fence JSON even in `json_object` mode,
  some let reasoning eat the output budget (set a generous `max_tokens`). If you
  wire up a new provider, expect to handle its one quirk once.
- **Some models content-filter certain topics** (a WWII unit has been refused
  outright). A refusal is a *loud* failure — you see it immediately and re-route
  the unit to a different provider.

### The jurisdiction-diversity rule (for contested chapters)

A refusal is loud and safe. The subtler risk is **silent event-selection bias**:
the drafter chooses which 3–6 passages become events, and a model whose home
jurisdiction is a party to the chapter could quietly under-surface a paragraph.
The verbatim-quote gate and the Tier-3 audit already block silent *rewriting*;
this rule closes silent *omission*:

> For any unit where the drafting provider's government is a party to the events
> (for example, a modern-history chapter about that same country), **draft with a
> provider from a different jurisdiction.** For the most sensitive units,
> **dual-extract** with two providers from different jurisdictions and diff their
> event coverage; every disagreement goes to Tier-3.

Because the driver is provider-agnostic (`--provider custom` plus the `LLM_*`
environment variables), swapping jurisdictions is a configuration change, not a
code change. Drafts land in `data/drafts/<cc>/` awaiting audit.

---

## 5. The mechanical validator (Tier 2)

Tier 2 is pure, free, deterministic code — run it yourself with no API:

```bash
python3 scripts/extract_llm.py --validate-only draft.json --source-file unit.txt
# or validate against the PDF directly:  --validate-only draft.json --pdf unit.pdf
```

Its hardest job is the **verbatim-quote check**: does the quoted sentence
actually appear in the source? Real PDFs make this deceptively hard, and each
artifact family below was diagnosed once and turned into a permanent, free
normalization rule — the project's ratchet. The match threshold was set
empirically (page-break quotes score 0.79–0.81 shingle coverage, paraphrases
0.00, stitched sentences ~0.70 → threshold **0.75**):

- **Unicode punctuation** — curly quotes, en/em dashes, ellipsis → normalized.
- **Ligatures** — ﬁ ﬂ ﬀ etc. → fi fl ff.
- **Line-break hyphenation** — `conver-\nsion` → hyphens stripped for the compare.
- **Page-break interruption** — running headers split a quote across pages →
  matched by 8-word shingle coverage (≥0.75 must hit).
- **Explicit omission markers** — `[...]` or `…` inside a quote → split into
  segments, each checked verbatim.

Script-specific families the validator now handles (each a real contributor
concern, not just a history detail):

- **RTL (Persian / Arabic).** pypdf **scrambles RTL word order** into word-salad —
  use **PyMuPDF (fitz)** for RTL PDFs, and eyeball a body page before trusting any
  "text layer OK" check. Legacy fonts produce letter-variant and inverted
  lam-alef artifacts on some pages; the normalizer strips kashida, Arabic
  diacritics, and ZWNJ / ZWJ, and maps letter variants. Poetry hemistichs joined
  with `" / "` are treated as segment separators, like `[...]`.
- **Scan-only books with no text layer** (whole raster-scanned curricula) require
  an **OCR lane** — the reference implementation is `scripts/ocr_vision.swift`
  (macOS Vision, resumable, rendering pages at ~220 dpi); any OCR with the right
  language model works. After OCR the verbatim gate becomes **circular** — it
  validates against the OCR output — so Tier-3 must render-check quotes against
  the page image. Expect stylized-print character confusions and figure / map
  labels interleaved into the reading flow.
- **CJK.** Whitespace tokenization silently breaks *every* gate built on it
  (length, coverage) because CJK has no spaces — the validator now shares one
  script-aware tokenizer across all sites. Born-digital PDFs can hide
  **private-use-area glyphs** inside transliterated names — copy the exact bytes.
  And drafts may cite the PDF's page number rather than the printed one (fixed
  offsets per book) — require printed-page locators and sweep for them in
  consolidation.

**The lesson:** when *two different models* both fail the same quote after many
retries, suspect the validator, not the models. Diagnose by reading the raw
source around the quote; most such "failures" recover offline at zero API cost.

**When a cheap model genuinely can't quote a hard script:** after ~5 rounds still
failing on many quotes, stop paying for more. Promote the drafts with
known-issues notes and send them to Tier-3 with an explicit **quote-repair**
duty — the auditor re-copies each flagged quote verbatim from a clean source
passage, or swaps in a clean supporting quote. Frontier verbatim copying is
reliable across scripts, and the cheap model still did the drafting, so the
economics hold.

---

## 6. Tier-3 audit and the status ladder

The **status ladder is the trust model**, and it maps directly to who does what:

```
sample     hand-authored illustrative pilot                       (maintainers, seeded the viz)
extracted  cheap-LLM draft that passed the Tier-2 validator       ← any contributor can produce
verified   audited for meaning by a frontier model + maintainer   ← maintainers only
```

Anyone can open a PR of `extracted` drafts. **Do not set `status: "verified"`
yourself** — Tier-3 is where a maintainer, with a frontier model, judges the
things code cannot, then promotes the file into `data/extracted/<cc>/`.

Audit rules (applied to every unit):
- `summary_as_taught`: 2–5 sentences in the **textbook's own framing**, written
  to move the reader the way the chapter does — grounded in the text, never invented.
- Tag a theme only when **the textbook itself attaches that spirit.** An empty
  `themes` list beats a forced tag.
- `framing_notes`: descriptive, never accusatory — note what is stressed,
  softened, omitted, or unique, in the register of a careful reader, not a judge.
  Flag **divergence-watch** when another country teaches it oppositely — descriptively.
- `alignment.global_key` only from `data/global-events.json`. Verify any Wikidata
  Q-id via the API (`wbsearchentities`) — never guess.
- `id` is `<cc>-<slug>`; check for no collision across `data/extracted/**` and
  `data/pilot/`.
- Re-run `--validate-only` after any edit; require 0 problems before promoting.

---

## 7. Alignment keys and the theme vocabulary

Two registries connect one country's events to the rest of the world.

**Alignment keys** (`data/global-events.json`) are the only legal source for
`alignment.global_key`. Two kinds:
- `kind: "event"` — the same real event taught in N books, anchored by a Wikidata
  Q-id as a neutral, language-independent identifier. Q-id existence is a code
  check (the API); Q-id *applicability* is a human judgment.
- `kind: "spirit"` — the same human spirit reached through *different* stories.
  This is the heart of the project: kinship without sameness.

When a country lands, tag the same key on **every** country that teaches the
event or spirit — both sides of a divergence.

**The theme vocabulary** (`schema/themes.md`) is a controlled list of shared
human spirits (heroism, sacrifice, refusing-gold, women-rising, …). It is
**static within an extraction run** — the validator hard-rejects unknown keys —
but **grows between runs, by evidence:**

1. When an extractor or auditor meets a spirit with no key, they put a candidate
   in the optional, unvalidated `themes_proposed` field.
2. A candidate is **promoted** to a real key only when the spirit appears in
   events from **≥2 countries.** (The vocabulary began as a small pre-data guess;
   after the first ~170 events, dozens of unthemed events clustered into new
   spirits that were promoted exactly this way, then backfilled.)
3. **Backfill**: retag earlier events that carried the spirit without a key.
4. **Never rename or repurpose a key** — ids are forever. Deprecate by note only.

---

## 8. Consolidation checklist (after a lane lands)

```bash
python3 scripts/build_viz_data.py   # merges pilot + data/extracted/** + global-events → viz/data.js
                                    # asserts id uniqueness and that every country is registered
```

Then:
- [ ] **Recover failed drafts.** Re-run `--validate-only`; many failures are
      validator false-negatives (§5) that pass instantly after a fix. Genuine
      paraphrases go to an audit agent with a "fix-or-drop the flagged quote" brief.
- [ ] **Prune superseded samples.** When real data covers a pilot sample, remove
      it from `data/pilot/pilot.json`. Keep samples whose era isn't extracted yet.
- [ ] **Register the country** in `data/countries.json` (code, name, name_local,
      color) — this sets lane order and must exist before the build.
- [ ] **Add new alignment keys** to `data/global-events.json` and tag them on
      every country that teaches the event or spirit.
- [ ] **Grow the theme vocabulary** if a proposed spirit now has ≥2-country
      evidence (§7).
- [ ] **Eyeball the viz** — screenshot it headless (below) and check density and labels.
- [ ] **Update project status** and the lane's `manifest.json`, recording any
      omissions you found — an omission is data, never a silent drop.

Headless screenshot (no human needed; macOS Chrome path shown — adapt to your OS):

```bash
"/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" --headless --disable-gpu \
  --window-size=1440,1750 --screenshot=out.png --virtual-time-budget=3500 \
  "file://$(pwd)/viz/index.html"      # append #e=<id>, #k=<key>, or #y=<from>,<to> to deep-link
```

The viz reads `viz/data.js` and is `file://`-safe (no server).
`viz/tellings.html` is the reading companion (one event, N tellings); the gaze
view is reachable from any lane label. Registry `note` fields are reader-facing
prose — keep maintainer bookkeeping out of them.

---

## 9. Known gotchas

The **data-artifact** gotchas each have their own treatment above: silent
download truncation and open-CDN backing stores (§3); pypdf scrambling RTL word
order, scan-only books with no text layer, CJK whitespace tokenization, and "two
models fail the same quote → suspect the harness, not the models" (§5). A few
purely **operational** ones:

- **Quota / session limits mid-run** — Tier-3 audits can be run inline in the main
  loop when audit subagents are unavailable; the pipeline degrades gracefully.
- **Background command output** can read empty mid-run — wait for the completion
  signal; don't conclude "still running" from an empty buffer.
- **Workflow `args` may arrive as a JSON string**, not an object — parse
  defensively: `typeof args === 'string' ? JSON.parse(args) : (args || {})`.

---

## Appendix — data model & layout

**Event** = one historical event *as taught by one country*
(`schema/event.schema.json`). The same real event yields one record per country,
linked by `alignment.global_key` (plus an optional Wikidata Q-id). This is the
unit of the whole project.

```
data/
  countries.json      lane registry (order, color) — must list a country before build
  global-events.json  alignment-key registry
  pilot/pilot.json    illustrative samples (status: sample) — pruned as real data lands
  sources/<cc>/       manifest.json + chapters/*.txt   (raw PDFs are gitignored, never committed)
  drafts/<cc>/        Tier-1 drafts awaiting audit (transient)
  extracted/<cc>/     verified events — the real corpus
scripts/  extract_llm.py (Tier-1 driver + Tier-2 validator) · build_viz_data.py (merge + assert)
viz/      index.html (reads data.js) · data.js (generated — never hand-edit)
```

The standing values behind all of these rules — record what is *taught*, not what
is *true*; show whitewashing rather than fix it; treat omissions as data; aim to
move the reader — are set out as the non-negotiables in `CONTRIBUTING.md`.
