# Field Notes — the hard parts, the surprises, the things to watch

> The findings ledger. `PLAYBOOK.md` says *how to run the project*; this file records
> *what we learned the hard way* — war stories, surprises, risk classes. Operational
> fixes live in the playbook; each entry here is the **insight + pointer**, so the
> lesson survives even when the fix is skimmed.
>
> **Append protocol:** whenever a session surfaces a hard-won lesson, a surprising
> finding, or a new risk class → append a dated entry to the right section:
> *what happened → what it means → where the fix/rule lives.* One entry per finding.
> Never delete; supersede with a note. (Checklist hook: PLAYBOOK §4.)

## Provider behavior

- **2026-06 · kimi content-filtered a WWII unit.** Refused outright — once, in ~150+
  units across 7 countries. The insight is the *shape* of the failure: refusals are
  **loud** (no output, instantly re-routed to deepseek); the dangerous version would be
  **silent event-selection bias** — a drafter quietly not surfacing a paragraph its home
  jurisdiction dislikes. Rule: out-of-jurisdiction drafting for such chapters;
  dual-extract + coverage-diff for the China lane (PLAYBOOK §2). The project's thesis
  applies to its own tools: *every teller curates; check against the source; omissions
  are data.*
- **2026-06-12 · kimi was right nine rounds straight.** It insisted on quoting the
  chapter's namesake passage; the validator kept rejecting it. The bug was ours — the
  quote spans a PDF page break interrupted by running headers. Now codified: **when two
  different models fail the same quote, suspect the validator, not the models**
  (PLAYBOOK §6). Full story: `notes.txt`.
- **2026-06-12 · cheap models fail in opposite directions.** deepseek: paraphrases under
  pressure + valence errors — it tagged Ashoka's remorse over *his own victory* as
  `defeat-reckoning`, the single best argument for Tier-3 owning themes. kimi:
  conservatively under-tags (a *safe* failure) but is 10× slower. Division of labor
  proven by held-out eval (`llm-extraction.md`). Also learned: our first eval was
  accidentally an answer-key test (gold exemplar in the prompt WAS the eval chapter) —
  **always hold out.**
- **2026-07-06 · verbatim-but-misattributed.** From the Iran tarikh3 audit: a draft quote
  that IS in the source word-for-word — attached to the wrong event (Khomeini's 1964
  Capitulation speech pasted onto the 1963 15-Khordad uprising; the drafter
  pattern-matched "fiery speech → arrest" across two separate episodes). Passes every
  mechanical gate *by construction*; only meaning-level audit catches attribution.
  Tier-3 duty now explicitly includes: does this quote belong to THIS event's episode?
- **2026-07-06 · the BCE sign bug.** Solar-Hijri conversion made a cheap model emit
  `-1980` for CE 1980 — the Iran–Iraq war placed 3,960 years early, beside Hammurabi.
  Timeline poison, caught at audit. If it recurs: validator heuristic (a modern-history
  book should never yield negative years).

## The validator (Tier 2)

- **Empirical thresholds beat designed ones.** Shingle-coverage 0.75 was *measured*, not
  chosen: genuine page-break quotes score 0.79–0.81, paraphrase 0.00, stitched distant
  sentences 0.70. When a threshold must exist, derive it from real positives and real
  negatives (PLAYBOOK §6).
- **2026-07-02 · RTL is a whole artifact family, not a bug.** pypdf silently scrambles
  Persian word order (word-salad no normalizer can fix → use PyMuPDF); legacy fonts
  corrupt *some pages only* (inverted lam-alef: تحوالت for تحولات — measure per unit via
  Arabic-yeh ratio); kashida/diacritics/ZWNJ need stripping; poetry hemistichs quote as
  " / "-joined segments. Meta-lesson: **eyeball a body page before trusting any "text
  layer OK" check** (PLAYBOOK §6).
- **Escalation economics (Iran).** After ~5 failed cheap rounds on a hard script, stop
  paying for retries: promote drafts with known-issues notes and give Tier-3 explicit
  QUOTE-REPAIR duty. Frontier verbatim copying is reliable across scripts; the drafting
  work is already paid for, so the tier split still holds (PLAYBOOK §6).
- **2026-07-06 · the RTL family grew two members.** (a) *lam-alef inversion*: legacy
  fonts render لا as ال corpus-wide (انقلاب→انقالب) — cosmetic and mappable → now
  normalized in `_norm` (both orders collapse to alef+lam; regression 24 IR files +
  gold, 0 problems). (b) *ZWNJ chunk-transposition*: text runs at half-space/footnote
  boundaries emitted locally out of order — NOT mappable; route around garbled spans.
  Three audit agents converged on the same diagnosis independently; one imported
  `quote_in_text()` and tested every candidate quote programmatically instead of
  eyeballing bidi text — **adopt that trick** for all future RTL quote repair.
- **2026-07-06 · re-extraction after drafting = silent drift.** Several quotes failed
  that the drafts' own `_note` never flagged: the source .txt was re-extracted (the
  RTL-correct pass) AFTER drafting, changing the artifact landscape underneath the
  flags. Rule: a source re-extraction invalidates draft-time flags — re-run
  `--validate-only` against CURRENT source before auditing.

## Ops & harness

- **Downloads lie.** EBA (Turkey) and elearn.moe.gov.et (Ethiopia) silently truncate
  large files — resume with `curl -C -` loops and verify with `file`/pypdf parse before
  trusting any PDF (PLAYBOOK §6).
- **Buffered output reads empty mid-run.** A background command's tail can look empty
  while it's fine — wait for the completion notification; don't diagnose from silence.
- **Workflow args may arrive as a JSON string,** not an object — parse defensively.
- **Subagents can hit the daily session-token limit.** The main loop can finish their
  audits inline (how Turkey's last 2 units landed).
- **2026-07-06 · the near-leak on git day one.** Project lived 3.5 weeks with no git at
  all; when initializing, a stray `keeees.ke copy` (macOS duplicate of the API-key file)
  would have sailed past the exact-match ignore and been committed. Rules: glob-ignore
  secrets (`keeees.ke*`), audit `git ls-files` for keys/bulk/copyright BEFORE the first
  commit. Payoff: a **born-clean history** means open-sourcing never needs a rewrite
  (`OPEN-SOURCING.md`).
- **2026-07-06 · a lane can be verified yet invisible.** Iran had 72 verified events on
  disk but was never registered in `countries.json`, never built into the viz —
  "extraction finished" ≠ "lane landed." The §4 consolidation checklist is the landing
  gear; run **all** of it, every time.
- **2026-07-06 · the geo-fence with an open back door.** Egypt's textbook portal
  (studentbooks.moe.gov.eg) 403s abroad — for curl AND a real browser. But the portal's
  own backing store, `elearnningcontent.blob.core.windows.net` (Azure), serves the same
  files unfenced; ad-mirrors leak the exact blob URLs. Better than any mirror: the CDN's
  Content-MD5 header proves our files are **byte-identical ministry originals**, which no
  mirror re-upload can prove. Rule: when a state portal blocks, hunt its CDN/blob backing
  store (via mirror-leaked URLs) before settling for re-uploads; record official page +
  acquisition URL + checksum match in the manifest. Bonus find: the ministry's "Term 2"
  folder held a byte-identical copy of the Term 1 file — Egyptian secondary history books
  are whole-year volumes; the folder structure lies.
- **2026-07-06 · a whole lane can be scans — and OCR makes quote-validation circular.**
  Every 2025/26 Egyptian secondary book is a state-press raster scan: NO text layer at
  all, a first across 8 countries and a new lane-gate class (the RTL family's bigger
  sibling). Remediation proven same-day: macOS Vision OCR (ar-SA) reads body prose
  near-verbatim (`scripts/ocr_vision.swift`; tesseract isn't installed). The subtle new
  risk: after OCR, the Tier-2 verbatim-quote gate validates quotes against *OCR output*,
  so OCR misreads self-validate. Mitigation: Egypt Tier-3 audits must render-check quotes
  against the page image; the realistic error classes are dot-confusions from stylized
  print (ق→ف: الفاهرة for القاهرة, G12 p.16) and figure/map labels interleaving into the
  text flow.
- **2026-07-06 · layout constants rot as the corpus grows; row bookkeeping ≠ collision
  detection.** Two viz lessons from the 449→1,000 density rewrite. (a) Every tuned
  constant (14-label budget, one fixed scale, 0.72 dot shrink) was correct at 449
  events and silently wrong at 1,000 — replaced by *density-adaptive tiers* computed
  per lane per view, so the next 500 events can't rot them again. (b) The label
  placer tracked collisions per "dodge level," but labels anchor to dots that carry
  slot offsets — levels were never actual rows, so level-clean layouts overlapped
  on screen (latent at 449, visible at 1,000). When placement is 2-D, collide
  rectangles, not row abstractions (viz/index.html rebuildLabels).

## Data & meaning

- **Omissions are data — at every layer.** NCERT's rationalisation deleted whole
  chapters → recorded in the manifest, never silently dropped. The same principle now
  covers extractor models (selection bias) and, later, museum captions. What's missing
  tells as much as what's there.
- **The theme vocabulary grows by evidence, never by invention.** 20 pre-data guesses;
  +7 keys only after 44 unthemed events *clustered* (`knowledge-quest`, `art-soul`,
  `uprooted`, `never-again`, `one-earth`, `critical-eye`, `common-life`); promotion
  needs ≥2 countries; backfill after; never rename a key (PLAYBOOK §7).
- **The atomic-bombings thread is the proof-of-concept.** Five countries at five
  distances, Japan at the center — the first complete "one event, N tellings" object,
  and the clearest instance of the success metric: *moved, easily*, with zero editorial
  thumb on the scale.
- **Frontier intelligence is capex; cheap tokens are opex** (`MODEL-REQUIREMENTS.md`).
  Every T3 diagnosis becomes free T0 code forever; that one-way conversion is why a
  solo project can afford a 16-country corpus.
- **2026-07-06 · the parallel that refused to align.** Iran's 2026 textbook teaches the
  Tabas sandstorm as divine intervention; Japan's 2026 NHK course *never says 神風* —
  its Mongol-invasion storms are plain 暴風雨 inside a pan-Asian story crediting Korean
  and Vietnamese resistance. One curriculum sacralizes weather while the other quietly
  de-sacralizes its own founding storm-myth. `providential-deliverance` stays a
  one-country proposal — and the refusal is better data than the rhyme would have been.
  (Corollary: the ≥2-country promotion rule works. It just said no.)
- **2026-07-06 · convergent suggestions are a strong prior.** Two audit agents, unable
  to see each other, both proposed `chaldiran-1514`. When isolated agents surface the
  same key, register it. (Corpus milestone the same day: exactly **1,000 events**,
  7 lanes, zero samples left.)
- **2026-07-06 · our own viz was silently omitting 27 events.** The timeline's
  hard-coded scale (−2700→2012) clamped everything outside it into invisible edge
  stacks: Lucy at −6M yrs, Göbekli Tepe, Jōmon — and six 2013–2019 events (15 Temmuz,
  Naia, Meskel-UNESCO…). The project's own principle (*omissions are data; check the
  teller*) applies to the renderer too: any fixed domain becomes a silent-omission
  machine as the corpus grows past it. Fix: scale bounds now derive from the data at
  load + a compressed deep-time shelf so prehistory is *visible*, and the zoom rebuild
  reports "N of 1,000 events in view" so nothing hides (viz/index.html).
