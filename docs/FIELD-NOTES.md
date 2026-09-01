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
- **2026-07-06 · both cheap providers died mid-lane — and the lane landed anyway.**
  Kimi's account was already suspended; deepseek went 402 (insufficient balance) partway
  through Egypt's Tier-1. What saved the lane: extract_llm.py KEEPS the last parseable
  draft on failure — 20 of 22 "failed" units held 4–6 good events with 1–4 fixable quote
  problems, and the Iran escalation path (promote drafts, Tier-3 quote-repair) ran at
  full-lane scale; 2 draft-less units were drafted by their audit agents (bounded 2/29
  frontier-drafting deviation). Lesson: failed drafts are the disaster-recovery asset —
  never delete them on failure, and never design a run that assumes a live fallback
  provider (billing can kill one silently mid-run).
- **2026-07-06 · the drafter has a celebrity bias.** Across G10's Greece-Rome units the
  cheap model consistently drafted famous-individual narratives (Solon, Pericles,
  Alexander, Cleopatra, Augustus) and skipped institutional/structural sections (Sparta's
  constitution, the Republic, the Library of Alexandria) — even where the chapter's own
  learning objectives named them. A selection-bias class distinct from the jurisdiction
  rule: audit rubrics should check drafted events against the chapter's own stated
  objectives. (Prompt now instructs institutional coverage; PLAYBOOK §2.)

- **2026-07-13 · haiku over-proposes Wikidata Q-ids — 91% rejected on verification.** In the
  figures-normalization fleet, haiku attached Q-ids to 1,366 canonical figures despite the spec
  saying "only if certain"; wbgetentities label-matching rejected 1,240 of them. The insight:
  cheap models treat "optional, only when sure" fields as "fill if plausible" — any optional
  identifier field needs a *mechanical verification pass, not a prompt instruction*. Fix lives in
  `scripts/verify_wikidata.py` (batch label-match + P625 coordinate replacement); rejected ids are
  dropped, never kept. Same pass fixed 138 place coordinates from Wikidata ground truth.

- **2026-07-14 · the jurisdiction rule's first confirmed catch (US world-history, Opium Wars).**
  Third full run of the dual-extraction protocol, first positive: the CN-jurisdiction
  drafter surfaced China's favorable Canton trade balance but omitted BOTH Opium Wars
  from a chapter whose own title weights them; the US-jurisdiction draft carried them;
  the Tier-3 coverage diff restored them with divergence-watch notes against China's
  own tellings (Lin Zexu, the era's central wound there, is never named in the US book).
  Exactly the silent selection-omission the rule was written for, in the predicted
  direction. Two prior clean runs were not evidence of safety — they were evidence the
  insurance hadn't been needed yet. Rule stands: PLAYBOOK §2.
- **2026-07-14 · cheap drafters do not respect unit seams.** When a chapter is split
  into -pt files, drafters of EVERY kind (deepseek, Haiku dual, Haiku gap) repeatedly
  filed real content under the wrong part — verbatim passages from the adjacent file,
  usually with missing quote fields, sometimes reading as "fabrication" until grep
  finds the text next door. Root cause: the sourcing split by PDF page count, so
  passages bleed across seams and drafters fill perceived gaps rather than report thin
  coverage. Countermeasures now standard: auditors judge drafts ONLY against their own
  unit's source (catches it reliably — ~8 instances caught, 0 missed that we know of),
  and future enumerate agents must split at section boundaries with paragraph
  integrity, never at raw page breaks. Sibling finding: single-draft units showed a
  strong first-section bias (one fleet's six units ALL covered only the opening
  section — the Mexican War of Independence, all of Brazil, Equiano's testimony were
  simply absent); the section-heading completeness check is the countermeasure and is
  now permanent audit-brief boilerplate.

- **2026-07-15 · minimax-m3 onboarded — and its reasoning budget is language-dependent.**
  Held-out lehs102: round-0 zero-problem pass against a stricter gate than the old
  baselines faced (first provider ever to one-shot it). French units: reasoning
  inflated ~30%, hitting the 32k output cap exactly (completion_tokens=32000,
  truncated mid-`<think>`) with 5–20 min rounds. Fix: 40k budget, fleet rebalanced
  22 deepseek / 11 minimax, cross-provider fallback (each provider rescued one unit
  the other failed). Quirks codified in extract_llm.py: `<think>` embedded in message
  content (stripped pre-parse), temperature pinned 1. Jurisdiction: CN (Shanghai) —
  adds nothing to the §2 diversity rule. Full comparison: docs/llm-extraction.md
  2026-07-15 addendum.
- **2026-07-15 · the jurisdiction rule's cleanest result yet — and its softer sibling.**
  France Terminale: BOTH CN-jurisdiction drafters chose ZERO China events in
  back-to-back units (deepseek on ht-04, minimax on ht-05 — the latter with a
  dedicated «Le rôle de la Chine» subsection); Tier-3 confirmed the passages genuinely
  taught and restored 9 events from chapter text. On ht-07/ht-09 the pattern is
  de-emphasis, not omission: Tiananmen folded quoteless into a composite, Belt-and-Road
  compressed to one clause under its own chapter heading. Matches the omission-class
  map from 2026-07-15 (contested modern-political China content drops). Honesty note:
  the haiku shadows were China-focused BY DESIGN, so the evidence is
  chapter-vs-primary adjudication, not shadow symmetry. Same lane, same day: both
  providers loop for whole retry budgets on long humane quotes they can't bear to trim
  (h1-06, h1-07 — the first both-provider FAIL; the Iran quote-repair path landed it).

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
- **2026-07-06 · the scan-lane artifact family, mapped in the wild (Egypt, 29 units).**
  Three classes beyond what the manifest predicted: (a) **ﷺ and رضي الله عنه honorific
  ligatures** — Vision OCR emits different garbage every occurrence (وا، ٤، لا، فود، غول،
  حف، له…); one such garble became a one-word "quote" that passed the verbatim gate
  trivially → the gate now rejects quotes under 3 words/12 chars. (b) **Two-column zigzag
  interleave** — the OCR sorter orders lines by page-Y only, so sidebar boxes (معلومة
  إثرائية، فكر وناقش) splice line-by-line into main text; hit ~20 times across the lane;
  auditors de-interleave the unit text against the page image (future fix: x-cluster
  before y-sort in ocr_vision.swift). (c) **ى/ي alef-maksura** — Egyptian print uses ى
  finally; `_norm` now unifies it. And the predicted circular-quote risk manifested
  exactly once measurably: a quote reading ولم where the page prints فلم passed the
  shingle gate at 0.83 and was caught ONLY by the render-check — the image check is a
  real gate, not ceremony.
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
- **2026-07-10 · a rule without a gate drifts.** The ≤2-sentence quote posture existed
  from day 1 in prose (prior-art §4, PLAYBOOK §1) but had no T0 gate — the first
  mechanical sweep (open-sourcing prep) found 22 events with empty `source.url` and
  ~1 in 14 quotes over the limit, across every lane. Meanwhile every rule the
  validator actually gates (verbatim quotes, theme vocabulary, dates) drifted zero
  times in 9 lanes. A posture rule is only as durable as its gate; the publication
  posture now has one (`scripts/check_quote_compliance.py`, run per release). Echo of
  the CJK lesson, second verse: the sweep's own sentence counter had to be taught
  every script in the corpus — Greek π.Χ., Turkish «II. Mehmed» ordinals,
  Arabic-Indic list numerals, CJK trailing 」 — 29 of its first 105 flags were the
  counter's own artifacts (a sonnet classification fleet caught all five artifact
  families in one pass). Regression-test every new gate against every script; the
  rule already existed and was still under-applied the first time.

- **2026-07-13 · the shingle gate has a blind-spot family (US lane).** Five independent
  Tier-3 auditors each caught quotes that had PASSED the 0.75-shingle verbatim gate
  without being verbatim: a pronoun swapped for its referent ("His"→"Reagan's"),
  fabricated quotation-mark wrappers around a real sentence, a truncated sentence
  closed with a false full stop, a mid-quote attribution clause ("she wrote") silently
  dropped, and a spaced ellipsis `. . . .` not recognized as an omission marker. The
  same tolerance that absorbs page-break artifacts forgives small fabrications near
  the threshold. Means: the gate bounds the damage but cannot certify verbatim-ness —
  only a Tier-3 re-copy check can. Rule lives: audit briefs now carry explicit
  verbatim spot-check duty (pattern: `data/drafts/us/AUDIT-BRIEF.md`); tightening
  `_norm`/threshold would re-break the page-break recovery it exists for, so the fix
  is procedural, not mechanical.
- **2026-07-13 · deepseek renders nested double-quotes as straight singles — all five
  failed US drafts, one root cause.** A quote containing the textbook's own quoted
  phrase (headline, epithet) came back with `'...'` where the source has curly
  doubles; `_PUNCT_MAP` folds quote *style* but rightly refuses to equate single with
  double, so these fail every retry. The validator was correct; the drafter tic was
  the bug. Also observed once: "quote-abandonment" — after repeated failures deepseek
  shipped events with quotes stripped to empty rather than repaired. Means: budget
  ~1 failed draft per 12 units on quote-heavy chapters and route them to Tier-3
  QUOTE-REPAIR (the Iran path) instead of buying more rounds.
- **2026-07-13 · the extract gate and the publication gate disagree.** Tier-2 caps
  quotes at ~600 chars and never counts sentences; the publication sweep
  (`check_quote_compliance.py`) enforces ≤2 sentences / ≤350 chars. Every US auditor
  spent edits re-trimming quotes that Tier-2 had blessed. Also found: the `precision`
  field's enum is never validated (an illegal value shipped in a passing draft), and
  the sweep's Roman-numeral abbreviation branch could match the empty string, eating
  ordinary sentence-ending periods (29 of the first sweep's 105 flags were this —
  fixed 2026-07-13, flags dropped 105→102 even as the corpus grew 25%). Means: when
  two gates guard the same rule at different strengths, the gap becomes silent audit
  labor. Rule: align Tier-2's quote caps with the publication gate before the next
  lane; add the enum check.

- **2026-07-14 · the quote near-miss family kept growing (US world-history audit).**
  New members beyond the 07-13 set: a false sentence-ending period fabricated exactly
  where the source runs into a "(Figure N.NN)" parenthetical (~6 instances); silent
  splices — non-adjacent sentences joined with no ellipsis marker; the spaced ellipsis
  ". . ." not recognized as an omission marker by either gate (now fixed in BOTH
  extract_llm.py and check_quote_compliance.py); and Vol-2 draft page locators being
  systematically wrong because the curated .txt units carry no inline page markers —
  auditors re-verified against the PDF itself. Also found unvalidated fields: `subject`
  (two "national-history" slips in world-history units) and `precision` (07-13 finding)
  — a schema-enum pass belongs in the validator before the next lane.

- **2026-07-15 · the verbatim gate's gray zone is now a family portrait — a WARN tier is the fix.**
  New members caught by FR auditors, all passing the shingle gate: word-INSERTION
  ("liberté de" added mid-quote), semicolon→period conversion, silent mid-quote splice
  with no omission marker, footnote-reference digits breaking/passing matches by
  position, and the grafted-quote class — Gandhi's 1922 testimony verbatim-in-UNIT
  attached to a Russian-civil-war event (the gate checks the whole unit, not the
  locator's section). Proposed fix, queued: exact-substring pass = OK; shingle-only
  pass = WARN recorded for Tier-3; locality check of quote position against the
  locator's section markers. Same tier should flag a file whose drafter deleted EVERY
  quote to dodge one failure — legal per schema today, observed on fr-h1-05.
- **2026-07-15 · the gate's abbreviation whitelist met the textbook's own apparatus.**
  "(doc. 3)" inline citations counted as sentence terminators → false 3-sentence
  rejections that fueled Tier-1 cap-fighting retry loops. Fixed in
  check_quote_compliance ABBREVS (digit-lookahead), regression-checked corpus-wide.
  The caps themselves proved their worth the same day: aligning Tier-2 with T0
  (350 chars / 2 sentences) moved the failure from silent audit labor to visible
  draft-time retries — FR is the first lane to land with ZERO T0 quote flags.
- **2026-07-15 · fabrication via the chapter's own wrong answers.** Drafters harvested
  real-world-true facts from MCQ DISTRACTORS ("which of these is NOT...") into
  actors/location — Voltaire placed at Cirey, La Rochelle as a slave port, all real,
  all explicitly false-in-chapter. Invisible to the quote gate by construction
  (non-quote fields). Tier-3-only catch; audit rule now: verify actors/location
  against the chapter's narrative, not against the world.

- **2026-07-21 · fabricated locators: the gate that doesn't exist.** The verbatim gate
  checks quote TEXT but nothing checks quote LOCATORS — and haiku drafters invented
  plausible-looking printed pages wholesale ("p. 458–459" in a 27-page syllabus,
  "p. 632–736" in a short MOE PDF) whenever the unit text carried no page markers.
  Two independent auditors flagged it on two different units. Rule now: units whose
  text has no printed-page markers (all standards-lane PDFs after boilerplate
  stripping) get SECTION-NAME locators, and Tier-3 must sanity-check any numeric
  locator against the document's real size. A Tier-2 locator plausibility check
  (page number ≤ doc pages when known) is a cheap validator upgrade for the next lane.

- **2026-07-19 · "byte-for-byte" does not survive a model's typography reflexes.** Three
  haiku normalization agents silently straightened curly apostrophes (U+2019 → ') in
  join-key surfaces, and one dropped a row outright (199 of 200), despite the brief
  saying *copied EXACTLY, byte-for-byte* in bold. The multiset row-alignment gate
  (consolidate_mined --check / mine_prep --merge) caught all four instantly; repair was
  surgical (restore input bytes by fold-matching, reinsert the dropped row). Lesson:
  never trust prose instructions to preserve bytes — the join key must always be
  re-checkable mechanically, and it was. The repair pattern lives in the 2026-07-19
  session's apply-fixes scripts; the gate is permanent.

- **2026-07-23 · invisible characters defeat the exact-match gate.** History.ru's
  rendered text embeds NBSP (U+00A0) mid-phrase and SOFT HYPHEN (U+00AD) mid-word;
  `_norm()` strips neither, so a quote that looks identical on screen silently fails
  verbatim matching. A human diffing by eye cannot see the difference — that's the
  point. Fix queued: fold U+00A0 into the whitespace class, strip U+00AD. Until then:
  when a clean-looking quote fails, hexdump the source span before blaming the model.
- **2026-07-23 · closing-guillemet terminal-punctuation drift.** When the source reads
  `«quote».` — true terminal mark OUTSIDE the guillemet, attached to the wrapping
  sentence — drafters append their own period inside the quote to make it look
  finished. Four instances, three files, two different providers in one batch; it
  reads correctly at a glance and only byte-exact tails catch it. Tier-3 checklist:
  whenever a quote ends at a closing quote-mark, check which side of it the source
  puts the punctuation.
- **2026-07-22/23 · the Cyrillic abbreviation list is a hydra.** Three heads so far:
  initials (Г.Н., И.В.), «т.н.», and year-abbreviations («1960 г.», «гг.») — each
  produced phantom "quote is N sentences" failures until patched into
  check_quote_compliance. Rule of thumb now proven twice: **a Russian quote flagged
  for "too many sentences" is an abbreviation-list bug until shown otherwise** (the
  §6 "suspect the validator" lesson, Cyrillic edition).
- **2026-07-22 · quote:null is a fabrication tell.** Both fabricated events dropped
  from one audit batch carried null quotes — over-eager gap-filling doesn't bother
  inventing verbatim text. Cheap heuristic queued: Tier-2 WARN (not fail) on
  null-quote events so Tier-3 reads those first. Caveat from the same fleet: the
  framing_notes flavor of fabrication (see Pavlov entry) carries a real quote and
  hides its inventions in prose — the null tell catches only the lazy variant.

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
- **2026-07-10 · official portals rot and gate fast.** Eight days after acquisition,
  ALL five CONALITEG manifest URLs 404'd — the portal silently dropped its year-prefix
  paths (books live on at bare paths; 145 URLs re-pointed corpus-wide the same day).
  The same day's checks found NHK Kokokoza newly behind a login (our content predates
  the gate via Wayback) and smartedu detail pages 403 to anonymous fetch. A lane's
  link set starts decaying the day it lands; the manifest's record of *what* was
  published is the durable citation — URLs are perishable pointers to it. Rule: link
  sweep before every release (first one recorded in docs/RIGHTS.md); the Egypt
  pattern (official page + acquisition URL + checksum) is the gold standard because
  identity survives dead links.

- **2026-07-13 · the session limit killed a 41-agent fleet mid-run — and the main loop finished the
  job inline.** The stance-tagging fleet (41 sonnet agents over 1,432 events) hit the subscription
  session limit with 8 batches done; 33 died mid-flight, reset ~21h away. The PLAYBOOK §6 precedent
  (Turkey's last units audited inline) scaled all the way up: the main loop read and tagged the
  remaining 20 batches (~790 events) itself, writing outputs in the fleet's exact format so the
  same gate (`consolidate_stance.py`) validated human- and fleet-tagged batches identically.
  Insight: design fleet output formats so the main loop can *impersonate a worker* — recovery is
  then a change of executor, not of pipeline.

- **2026-07-13 · a concurrent session landed the US lane (359 events) mid-mining.** `data/extracted/us/`
  and a countries.json edit appeared while the mining fleets ran; the build jumped from 1,432/9 to
  1,791/10 between two invocations of build_viz_data.py. No corruption — the mined layer keys by
  event id and degrades gracefully — but the insight is a new risk class: **long-running derived-data
  passes must treat the corpus as a moving target.** Rule: registries record which lanes they cover
  (vocab_version/meta), and a lane landing later gets its own backfill pass rather than invalidating
  the layer. US mining backfill is the pending item in docs/MINING.md.

- **2026-07-15 · brief-drift: agents invent their own filenames.** Two independent
  haiku agents saved shadow drafts under SHORT slugs (fr-ht-04.haiku.json) where the
  brief said <unit-slug>, and minted junk id prefixes (cn-*); the probe draft made the
  same short-slug choice — which silently defeated the driver's SKIP check (one unit
  re-drafted; resumability keys on the exact filename). Rule: briefs pin EXACT output
  filenames and id prefixes; drivers derive skip-keys from the same pinned string.
  Same lane's ops wins: the Tier-1 fleet master was killed mid-run by the harness and
  relaunched with zero loss (SKIP-resumable driver, third confirmation), and Stage-0's
  Python urllib died 187× with IncompleteRead where `curl --compressed` sailed through
  identical requests — the fetcher's curl backend + resume loop recovered 268/268
  pages (scripts/fr_fetch_pages.py).

- **2026-07-22 · three ways a driver hangs, three fixes.** One overnight of Tier-1
  drafting surfaced three distinct hang mechanisms: (1) SSE keepalives defeat socket
  timeouts — a stalled server generation holds the connection warm forever
  (fix: wall-clock guard OUTSIDE the process); (2) the perl alarm-exec guard tested
  clean standalone but the production processes outlived it anyway — never trust a
  guard you haven't seen fire in situ; (3) the bash watchdog's `"$@" & local c=$!`
  captured an EMPTY pid in the stream/eval context, so `kill -0 ""` failed instantly
  and the loop never armed — silent unguarded calls. Fix: capture `c=$!` on its own
  line. Meta-rule: a watchdog that has never fired in production is unverified code
  on the critical path — force-test it (short deadline, long sleep) in the exact
  execution context before relying on it. Also: a waiting parent shell legitimately
  shows 0:00 CPU — verify what a PID *is* before killing it (one driver was killed
  as a "zombie" by its own operator; resumability absorbed the mistake).

- **2026-07-22 · stale fleet outputs make phantom gate failures.** mine_prep re-emits
  fleet files per batch name but didn't clear old fleet-OUTPUTS; a mid-flight merge
  then compared fresh inputs against a previous pass's outputs and reported dramatic
  mismatches (old event ids as "extra", new ones as "missing") that looked like agent
  misbehavior but were pure staleness. Two hours of false diagnosis risk. Fix in
  mine_prep: unlink the stale out-file whenever a fleet file is emitted. Rule: any
  re-batching machinery must clear its downstream artifacts, or gates compare across
  generations.

- **2026-07-19 · the concurrency ceiling is ~15-20 Claude agents, and it kills by
  rate-limit, not by queue.** Launching 33 fleet agents in one burst (14 haiku + 19
  sonnet) ran fine for ~10 minutes, then a server-side "temporarily limiting requests"
  wave killed 17 of the 19 sonnet stance agents mid-read — while two long-running
  agents launched EARLY sailed through untouched (33 and 35 minutes each). The
  throttle punishes *concurrent stream count*, not work volume. Recovery that worked:
  wait for the wave to fully settle, then respawn as FEWER, BIGGER sequential agents
  (5 batches per agent, write-after-each-batch) in waves of ≤3 — 30/30 batches landed
  with zero further deaths, and the per-batch writes meant even a mid-run death would
  have lost only one batch. Standing rule: fleets over ~12 concurrent agents should be
  waved from the start; sequential-within-agent is the cheap insurance. The relaunch
  spec (persisted BEFORE launch, per the China-run lesson) is what made recovery a
  10-minute mechanical exercise instead of an archaeology dig.

- **2026-07-19 · a stalled agent's last words can be a confident hallucination.** The
  haiku drafter for Singapore's flagged units stalled at the watchdog, and its final
  note claimed "the validator requires the full country name 'singapore-'" — pure
  invention (the rule is `sg-`, and the validator says so plainly). It had already
  written 4 events with wrong ids under that belief. Respawn-with-disk-state-note
  (the standing pattern) fixed it in one pass; the lesson is narrower: when an agent
  dies mid-task, audit its *beliefs* in the relaunch brief, not just its files — state
  the disputed rule explicitly so the successor doesn't inherit the error.

- **2026-07-22 · the timeout saga: a guard is only proven at the timescale and
  blocking-state it must fire in.** Five mechanisms to one lesson. SSE keepalives
  defeat socket timeouts (the 8-hour silent hang); perl alarm-exec passed isolation,
  failed production; a bash watchdog captured an empty PID (`"$@" & local c=$!` —
  local's assignment swallowed `$!`; split the lines); in-python signal.alarm passed
  a 5-second end-to-end test then was silently lost during long SSL reads on macOS.
  Final, reliable: daemon threading.Timer → os._exit(124) inside the worker, plus an
  external ps-etime reaper in the monitor. 5s tests validate wiring, not delivery
  under load.
- **2026-07-22 · health-probe the generation path.** The minimax relay's /models
  returned 200 while /chat/completions hung indefinitely. A listing endpoint proves
  the process is up, not that the expensive path works. All provider probes now send
  a 1-token generation request. (Same shape as "the driver looked alive" — a waiting
  parent with 0 CPU is not a zombie; verify what a PID is before killing it.)
- **2026-07-23 · resumable drivers can mask never-produced output.** Three units in
  an 88-unit fleet had NO draft and NO .failed file — Tier-1 was SIGKILL'd before
  first write, and the driver's SKIP-if-drafted logic marched on; the gap only
  surfaced when an auditor went looking for its assigned draft. Rule: before
  declaring a drafting fleet done, sweep manifest slugs against actual output files
  (extracted ∪ drafts ∪ failed) — "the driver finished" is not "every unit produced
  output." Recovery precedent: auditors hand-draft the missing units at Tier-3
  quality (SG/EG war-stories path).
- **2026-07-23 · check the namespace before minting a sibling slug.** Coordinator
  wrote a new unit to `<family>-3.txt` without checking whether -3 existed; it did —
  a landed, audited unit — and the write clobbered the source file its quotes
  validate against. Recovery: rebuilt byte-faithfully from the fetch cache (the
  landed JSON revalidating at 0 problems is the proof of faithful reconstruction);
  the new unit re-registered under a descriptive, collision-proof slug. The fetch
  cache is a first-class recovery asset — keep it through consolidation.
- **2026-07-23 · concurrent Tier-3 promotion needs post-write re-sweeps and a live
  coordinator.** Three real races in one fleet: two agents independently minted the
  same id for different events (pre-write checks both passed; the collision existed
  only after both wrote); two agents landed the same 1480 standoff from different
  units (content twin, no id collision — caught by coordinator cross-check, resolved
  by merge); two agents landed opposite-framing Munich events (resolved as
  keep-both + cross-refs, the RIGHT call — the framings disagree, which is data).
  Pattern: pre-write id checks are necessary, not sufficient; re-sweep after writing,
  and give mid-flight agents dedup warnings the moment a sibling lands overlapping
  content.
- **2026-08-01 · a new fleet-death class: session auth expiry (403 mid-run).** During
  the i18n translation fleet (~24 concurrent Sonnet agents across 4 workflow pools),
  the Claude Code session token expired mid-flight: first "connection closed
  mid-response" on streaming agents, then every subsequent spawn 403'd ("Please run
  /login") — ~90 agents died across 4 pools in minutes. Distinct from provider-side
  deaths (PLAYBOOK recovery paths): nothing is wrong with the provider, and NO agent
  can succeed until a human re-authenticates — retries inside the workflow are pure
  waste. Two rules proved out: (1) **make batch agents idempotent** (skip-if-output-
  exists-and-validates) so relaunching after /login costs nothing; (2) **overlapping
  pool coverage is accidental insurance** — four pools with overlapping file ranges
  each died at different points, and their union still covered all 103 zh batches.
  Deliberate version of the rule: after any fleet death, census the *output files on
  disk*, not the workflows' failure reports — the reports said 33 failed; the disk
  said 0 missing.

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
- **2026-07-07 · the jurisdiction rule earned its keep (China lane).** First full run of
  §2's dual-extraction: 23 modern-China units drafted independently by a CN-jurisdiction
  provider and a US-jurisdiction one, then diffed. The verdict: ~15 genuine silent
  omissions restored from the second jurisdiction's mirror — but they were mostly
  *institutional* chapters (an entire WWII section, regime-consolidation pillars, library
  development), not the political scandals the rule anticipated; the real drafter
  signature is **quotable-drama bias, not censorship** — and it cut BOTH ways (one unit
  skipped famous liberators for administrative documents). Fabrications were caught in
  both directions too: the CN drafter injected plausible-but-unattested actors and dates;
  the US drafter invented a Long March casualty figure and leaked one unit's content into
  another. Meanwhile kimi content-filtered 2 of 3 CN fallback calls — including a
  PRE-MODERN Ming–Qing chapter (lifetime filter tally: 3, all kimi) — while deepseek
  drafted every sensitive unit clean. Both risk classes are real; they just live in
  different places than the rule guessed. And the books themselves keep arguing the
  project's premise: this lane's texts *stage* a Hippocratic-Oath↔大医精诚 comparison and
  a Herodotus↔Sima Qian one, ask students what's shared — then omit Hungary 1956 entirely
  and give 1989 exactly one subordinate clause. Divergence and kinship, same shelf.
- **2026-07-07 · a gate is a teacher: the CJK tokenization saga.** A min-quote guard
  tuned on Arabic counted whitespace words; Chinese has none. Every CJK quote read as
  "one word — too short," and the retry feedback then *taught both drafters to strip
  quotes entirely* (first run: 124 events, zero quotes) — a miscalibrated gate doesn't
  just reject output, it reshapes it. Fixing it surfaced the same root cause in two more
  validator sites (omission-segment filter, page-break shingles), found independently by
  two auditors. One `_tokens()` helper now serves all three. Rules: regression-test every
  gate against every script in the corpus before deploying; and when a run goes quiet,
  remember a FAIL-only monitor cannot distinguish disaster from progress — watch OK
  events whenever a new gate is live.
- **2026-07-06 · a hub civilization is an alignment engine.** Egypt landed and the
  registry grew by ELEVEN keys in one day (27→38) — every one with verified events on
  both sides already in the corpus: Saqifa taught as constitutional founding (EG) vs
  Shia-inflected open question (IR); Hammurabi and Sargon claimed as lessons by both
  Cairo and Tehran; Periclean Athens taught by Greece as its peak and by Egypt with the
  exclusions bulleted; Egypt's army in the Morea joining greek-1821 as the third voice.
  Best of all: Greece's pyramids framing note had *predicted* "an Egyptian telling would
  likely not narrate them through a Greek historian's account of tyranny" — Egypt's own
  telling landed months later and the prediction is now checkable on one tellings page.
  Lesson: lanes that sat at civilizational crossroads (Egypt; next: China) pay alignment
  dividends far above their event count — sequence them early.
- **2026-07-06 · our own viz was silently omitting 27 events.** The timeline's
  hard-coded scale (−2700→2012) clamped everything outside it into invisible edge
  stacks: Lucy at −6M yrs, Göbekli Tepe, Jōmon — and six 2013–2019 events (15 Temmuz,
  Naia, Meskel-UNESCO…). The project's own principle (*omissions are data; check the
  teller*) applies to the renderer too: any fixed domain becomes a silent-omission
  machine as the corpus grows past it. Fix: scale bounds now derive from the data at
  load + a compressed deep-time shelf so prehistory is *visible*, and the zoom rebuild
  reports "N of 1,000 events in view" so nothing hides (viz/index.html).
- **2026-07-10 · the copyright risk lives in what textbooks quote, not in the
  textbooks.** The 9-lane rights pass (docs/RIGHTS.md) found zero RED sources: every
  jurisdiction's own statute carries a quotation right that covers the facts +
  short-cited-quotes posture (Iran 1970 Act §7, Egypt 82/2002 §171, PRC §24(2),
  India §52, Greece §19, Turkey iktibas §35, Ethiopia §10-11, Mexico LFDA §148,
  Japan §32) — the day-1 posture design held up in five legal traditions. The real
  exposure is third-party content *embedded in* the books: Turkey's paid stock
  photos (never redistribute images), and the Mexican literature corpus quoting
  living/recent authors (a Bradbury story reproduced whole by the textbook; Kundera,
  Rulfo, Monterroso) — a ministry's own prose is the *safest* thing we quote. The
  quote-length flags cluster the same way: 59 of 105 were the textbooks themselves
  quoting primary sources, 42 of those public-domain. Posture consequence: length
  discipline matters most exactly where the underlying author is modern.
- **2026-07-13 · dual-jurisdiction, second run: the bias net caught attention loss
  instead (US lane).** Mirror image of the China run — 8 US units (WWII, Korea,
  Vietnam, Nixon/China, hostage crisis) dual-drafted by deepseek (CN) + Haiku (US),
  Tier-3 coverage diff. Verdict: NO jurisdiction-correlated selection in either
  direction. The significant omissions were missed by BOTH drafters identically —
  including Nixon's 1972 China visit (the exact content the rule targets), the
  entire Black Power section, the women's movement, and Emmett Till. One directional
  signal only: the US-jurisdiction drafter twice dropped whole named subsections —
  attention-budget behavior, not sensitivity. Means: in practice the dual-draft diff
  is chiefly a *coverage-completeness* net for any single cheap drafter, and its
  bias-catching value is the insurance, not the routine yield. Two clean runs ≠ the
  risk is gone (a provider whose government is a party in a LIVE dispute remains the
  danger case); the protocol stays. Rule lives: PLAYBOOK §2; diff-duty pattern in
  data/drafts/us/AUDIT-BRIEF.md.

- **2026-07-13 · the smallest common denominator is real — and it is anti-imperial.** First full
  stance-mining pass (docs/MINING.md): every telling asked what it upholds/condemns against a
  25-key vocabulary derived bottom-up from 9-lane discovery. `foreign-domination` is condemned in
  **all nine lanes** (202 events) — the most shared moral stance in the corpus — with `liberation`,
  `knowledge-quest`, `reform`, `national-unity`, `builders` and `justice-cry` upheld in all nine.
  63% of events carry an `advocates` one-liner (what the chapter wants the student to believe).
  The figures registry gave a twin finding: the people taught in the most lanes are **Muhammad,
  Mussolini and Columbus (7 each)** — one prophet, one warning, one hinge. Nine curricula that
  agree on almost nothing agree on this: empire done *to us* is the world's shared villain.
- **2026-07-14 · the first divergence of taught FACT, not framing (Aryan invasion).**
  The US world-history book teaches the "Aryan invasion" of the Indus Valley as settled
  fact; India's own current NCERT teaches that theory's dismantling — Dales refuting
  Wheeler, the Rakhigarhi DNA work. Same harappan-civilisation thread, contradictory
  factual claims, both recorded descriptively. Until now divergences were of emphasis,
  valence, or omission; this is two classrooms teaching incompatible statements about
  the same evidence. No adjudication — the juxtaposition IS the record; the reader sees
  the gap. Watch for more of this class as lanes multiply (candidate second instance:
  Tlaxcalan troop counts, US 200,000 vs MX 80,000, logged 07-13).
- **2026-07-14 · the gaze went symmetric.** Before the world-history extension the
  corpus was lopsided: nine lanes wrote about America, America wrote only about itself.
  After: 704 cross-gaze events (from 388), the US lane carries tellings of 1453, the
  Mongol century, Cyrus, Adwa, Karbala, the conquest — and the registry's dividend was
  23 keys promoted in one consolidation, most fulfilling partners that had waited
  months (iran-1953-coup was the _candidates list's oldest entry). Lesson for lane
  selection: a lane's value is less its own story than how many waiting threads it
  completes — count pending partners before choosing the next country.
- **2026-07-15 · the deferred cross-check closed the debt and mapped the bias class
  precisely.** deepseek recharged; all 36 single-jurisdiction world-history units were
  re-drafted CN-side and diffed against the promoted files (procedure:
  data/drafts/us/AUDIT-BRIEF-XCHECK.md — additive only, Tier-1 never overrides Tier-3).
  Corpus yield: 9 events added (Diamond Sutra printing, Goguryeo, Borobudur, the
  Ottoman founding narrative, the papal Great Western Schism…) + 15 fold-ins — all
  single-draft attention losses, none bias. Bias verdict across 36 units: the
  CN-jurisdiction omission class is narrower and stranger than "China-unflattering."
  Ancient atrocities pass at full strength, sometimes amplified (Shang human
  sacrifice, the Jingkang sack, the Trung Sisters' anti-Han rebellion, Tiananmen
  itself). What drops is contested MODERN-political China content — the Belt-and-Road
  callout carrying the Uyghur criticism (omitted whole), Tibet's annexation (twice),
  the Sino-Indian war, Yalta's without-Chinese-consent concessions and China's 16M
  dead — plus a celebratory THEME lean on founding narratives (Hongwu's repression
  narrated but power-hunger untagged). And one reversal keeping us honest: on the
  Tumu Crisis the human audit softened away from defeat-reckoning more than deepseek
  did; in one unit deepseek OVER-selected China content. Means: bias is passage-level
  political sensitivity, not blanket direction; no single drafter or auditor is
  neutral; the dual-jurisdiction diff + Tier-3 remain jointly necessary — each catches
  what the other misses. The protocol's cost (~cents + one audit pass) bought 4 clear
  catches and 9 recovered events across one lane.
- **2026-07-14 · extracting the deletion itself: the pre-2022 archive as a source.**
  India's world-history subject (NCERT Class XI) covered the 2022 rationalisation cuts
  by downloading the archived pre-2022 whole-book edition and extracting the four
  deleted themes as first-class `in-whp-*` units — the omission is no longer only a
  manifest note; its content is in the corpus, marked as deleted curriculum. Two traps
  met on the way: (a) **news-memory undercounts** — coverage names three deleted
  chapters; the book's own prelims revealed a fourth (*From the Beginning of Time*,
  the human-origins chapter — the current edition now opens at Mesopotamia with no
  deep-time chapter at all). Ground truth came from diffing the two editions' printed
  contents pages, never from reports. (b) **slot-renumbering** — today's kehs104.pdf
  holds a surviving theme while pre-2022 kehs104.pdf held a deleted one; every file
  was matched to its theme by reading its own page 1, never by URL slot. Means: any
  "rationalised"/revised curriculum is extractable at both states, and the diff is the
  data. Rules live: `data/sources/in/manifest.json` omissions_note; PLAYBOOK §9.2.
- **2026-07-14 · alignment debt compounds silently between consolidations.** The IN
  world-history consolidation minted 30 keys — but several were 3-4-lane threads
  complete and untagged *before* India arrived: cultural-revolution (CN+US+ET all
  taught it, zero tags), black-death (US ×3 + GR), epic-of-gilgamesh (GR+MX+CN+US),
  augustus-principate (US+GR+CN), first-fitna (US+IR), trail-of-tears (US+JP).
  Each consolidation had checked the NEW lane against the registry; nobody re-swept
  the old lanes against each other, so pairwise overlap among existing lanes
  accumulated as invisible debt. Fix is now habit: the §4 alignment step runs a
  topic-keyword sweep over titles+summaries of ALL lanes, not new-lane-vs-registry
  only. Same sweep let tiananmen-1989 enter as a key whose registry note records a
  present-day omission as part of the thread (IN/US/MX teach it; CN's current books
  do not — the readme's whitewashing principle, now legible in the registry itself).

- **2026-07-15 · the paywall follows recency, not the programme.** Lelivrescolaire
  serves the entire lycée history programme free; every locked dossier is current
  affairs — Ukraine (×2), Covid, 9/11-at-20, dénazification, «Le soulèvement des
  femmes en Iran». The recent past is the monetized product; the deep past is a
  loss-leader. Bonus rights find: the CGU names «licence Creative Commons BY-SA-NC»
  while linking creativecommons.org/licenses/by-nc/4.0/ — an on-site
  self-contradiction, recorded verbatim in the FR manifest (our posture rides
  art. L122-5 3°a courtes citations either way). And the quietest omission of the
  lane: the Ve-République chapter reduces the 13 November 2015 Paris attacks to a
  bare chronology label, zero narrative — omission-as-data extends to a curriculum's
  own most recent wound.
- **2026-07-15 · broad process keys were hiding seven-lane threads.** berlin-wall sat
  inside cold-war in six lanes; cuban-missile-crisis in five; vietnam-war in four —
  complete-but-invisible because a PROCESS key held the specific moments. Refines the
  2026-07-14 sweep rule: the §4 alignment sweep must also look INSIDE broad keys
  (cold-war, wwii, wwi) for specific-moment clusters that deserve their own key
  (fixed by making the moment primary and the process an `also`). The inverse debt
  appeared the same day: alignment-key CROWDING — five FR events carried
  french-revolution as primary across three agents' independent work; thinned to two
  primaries (the full telling + the historiography case-study) with the rest demoted
  to `also`. Both are now consolidation checks.

- **2026-07-19 · the first full mining audit: stance judgment is trustworthy; entity
  identity is where the bodies were.** 11 auditors, 110 stance events + 110 sampled
  resolutions: stance came back 106/110 with ZERO valence swaps and zero projection —
  every miss was the same shape, an evidenced vice left untagged beside its tagged
  virtue-mirror (liberation without foreign-domination, national-unity without
  disunity; spans v1 AND fresh cohorts — added to SPEC-tagging as a named check for
  the next pass). Normalization instead hid four distinct identity bugs, all in
  places: (1) **wikidata homonym capture** — Athens linked to Athens, *Georgia* by a
  label-equality search gate (Rome/Memphis/Cairo/Troy all carry the same risk; fix:
  P17-vs-modern_country guard + `--recheck` sweep in verify_wikidata.py); (2)
  **accent-split entities** — "Tenochtitlán" vs "Tenochtitlan" consolidated as three
  disconnected records of the dataset's most cross-referenced city (fix: accent-
  insensitive group_key in consolidate_mined.py); (3) **canonical echoes** — JP's v1
  pass left ~30 Japanese-script canonicals (アテネ, コンスタンティノープル, 地球全域)
  that could never merge with Athens/Istanbul/World, plus ~60 non-cities kinded
  "city" (95 rows hand-repaired; re-kind sweep now an audit follow-up class); (4)
  **compound-place collapse** — "Merta and Mewar" keeps only Merta by SPEC design;
  the second polity silently loses its event links (recorded as a known v2 design
  debt: rows want an `also:` field). Meta-lesson: the stance layer's quality control
  (vocabulary gate + judgment-only-from-record) worked as designed; the entity layer's
  weakest link is anything that *looks* resolved — a plausible Q-id, an echoed
  canonical — because nothing downstream forces it to collide with its twin.

- **2026-07-22 · the fabrication taxonomy, complete after two lanes' audits.** Four
  distinct classes, each needing its own defense: (1) **outside-knowledge inflation**
  — real-world-true specifics never in the source (worst case: reputationally
  serious claims about a named person — Pavlov — removed by the Voltaire rule);
  (2) **cross-article bleed** — actors/stats leaked from sibling articles bundled in
  the same unit file (MAS, Bank of Thailand, a paralympic stat from the wrong
  games); (3) **null-quote gap-filling** — confident events over empty source
  sections, invisible to the verbatim gate because there is no quote to check
  (V-E Day, October Revolution; the null quote IS the tell); (4) **quote-laundering**
  — a real verbatim string attached to a fabricated or wrong event, including the
  subtle subject-swap variant that passed the shingle gate at ~91% ("The
  Environmental Public Health Act was modelled…" → "The act was modelled…").
  Classes 1-2 live in summaries/actors/framing_notes and only close prose-vs-source
  reading catches them; class 3 wants a Tier-2 WARN on quoteless events; class 4 is
  the queued WARN-tier shingle patch. And the selection-side finding: encyclopedia-
  bundle drafters under-cover 30-55% of articles per unit — restoration is now a
  standing Tier-3 duty for such lanes, with the drafter's own retry logs marking
  where to look.

- **2026-07-21 · the jurisdiction rule can bias in REVERSE: a watch-this brief becomes
  a see-only-this brief.** Singapore's three modern-China-flagged units were routed to
  a non-CN drafter with instructions emphasizing faithful China coverage — and the
  drafter returned ONLY China events for 2174, skipping the unit's own European-control
  and decolonisation majors entirely. The §2 rule's threat model (a drafter
  under-surfacing content about its home jurisdiction) has a mirror image: an auditor
  or drafter told to watch for X will over-surface X and under-surface everything
  else. Fix shape: jurisdiction briefs must ask for the unit's FULL skeleton first,
  with the sensitive content named as a completeness check inside it, never as the
  assignment itself. Tier-3 restored 2174's skeleton; PLAYBOOK §2 note updated.

- **2026-07-19 · vocabulary growth by evidence works across cohort boundaries.** Five
  values keys crossed the ≥3-lane bar only when discovery-pass proposals (v1
  watchlist) and fresh values_proposed tags were counted TOGETHER — resource-
  sovereignty (EG IR + MX US), hypocrisy (MX GR + IN US), critical-eye (IN TR + JP
  US), generosity, cultural-pride. Taggers in different months, different fleets,
  independently reached for the same missing words — strong evidence the concepts are
  real axes, not one model's idiom. values.md is v2 (20 virtues / 11 vices); 25 tags
  backfilled from proposals.

- **2026-07-22 · running budgets truncate silently (THE sourcing bug).** All 33
  history.ru units were fetched with a running per-unit word budget: a long early
  article exhausted it and every later paragraph was skipped with no warning —
  ~145 of ~215 paragraph sections empty, and the missing tail held Stalingrad, the
  Leningrad blockade, collectivization, Poltava, the 1861 emancipation. The prefix
  looked plausible, which is what made it dangerous: **truncation that preserves a
  coherent prefix is invisible to spot-reads.** Fixes now standing: per-paragraph
  budgets, loud skip warnings, and an emptiness census (grep for header-only
  sections) before any lane is declared sourced.
- **2026-07-22 · quote-laundering.** A fabricated event carrying a REAL verbatim
  quote lifted from an unrelated passage — the shingle gate proves the string
  exists, not that the event does. Subject-swap variants passed at ~91% similarity.
  Only meaning-level audit catches it: Tier-3's question is "does this quote belong
  to THIS event's episode?", never "is this quote in the file?"
- **2026-07-22 · the Pavlov save: framing_notes are where the worst fabrications
  hide.** A draft asserted "late-life anti-Semitic statements," "vicious attacks on
  Soviet psychiatrists," and "a Cheka file on the family" about Pavlov — none of it
  in the source. Serious unverified claims about real, named people ride in prose
  fields no quote gate ever touches. Heuristic adopted: any framing_notes clause
  asserting a specific dated fact that the quote+summary don't support gets checked
  against the source line-by-line.
- **2026-07-23 · outside-knowledge ATTRIBUTION, the fleet's #1 defect class.** A
  real, historically-plausible proper name inserted for a role the text leaves
  anonymous: Tikhonov as Stirlitz's actor, Kościuszko for "the 1794 uprising,"
  Voroshilov for "советское командование," Jodl/Keitel at Nuremberg. The proof it's
  guessing, not knowledge: two expansions of bare initials were WRONG ("В. Терехов"
  → draft said Viktor, real man Stanislav; "генерал П." → draft said Hermann von
  Prittwitz, real man Maximilian). Distinct from fact-insertion — every instance is
  "true trivia" that the cited article does not say. Tier-3 duty: verify EVERY named
  actor appears in the unit text; treat bare-initial expansions as fabrications.
- **2026-07-23 · the bleed family, refined.** Cross-ARTICLE bleed (actors/details
  pulled across article boundaries inside one unit) gets deleted; same-article
  cross-PARAGRAPH bleed (a real stat grafted onto the wrong sidebar's event) gets
  MOVED to its correct home, not deleted. And the corroboration line: dates/facts
  about the same underlying event corroborate across a unit's sibling articles;
  ACTORS do not transfer — a person named only in article A is a fabrication when
  listed on article B's event.
- **2026-07-23 · URL dedup misses cross-tree republication.** History.ru publishes
  at least one article verbatim under both its national-history and world-history
  course paths — different URLs, identical text; an audited unit nearly landed twice
  (6 events, exact id collision). URL-level checks provably cannot catch this
  (0 shared URLs corpus-wide); a paragraph-hash Jaccard sweep found the one true
  duplicate in 259 articles in seconds. Fingerprint content, not addresses.
- **2026-07-23 · a course-tree sweep is not a portal sweep.** The 1921–22 famine —
  a 5-million-death event — was absent from the entire /teacher/ fetch because its
  articles live only under /read/articles/, a tree the course sweep never links
  into. When a major topic is missing from a portal-sourced lane, search the portal's
  OTHER trees before recording "the curriculum omits it." (The omission finding
  survives either way — the famine is still absent from the taught course tree —
  but the lane can carry the portal's own telling alongside that fact.)
- **2026-07-23 · headline-vs-body mismatch.** Lumumba's "We are no longer your
  monkeys!" is really in the source — only in the article's own TITLE; the body
  never returns to it. A quote can be verbatim, on-topic, and still misrepresent
  what the text teaches. Record it as the source's framing choice and say where it
  lives.
- **2026-07-23 · feature articles date themselves — use it.** "78 years ago…" /
  "80 years ago…" in-text lines caught two wrong source.year metadata values that
  no schema check could see (2025→2016, 2026→2019). Free, textually-grounded
  metadata validation on any anniversary-style source.
- **2026-07-23 · record-the-telling extends to spellings, names, and maps.** Kept
  as taught, flagged factually, never silently corrected: "Амьин" for Mao Anying;
  "José" Toro Ruilova (historically David); "Pristina, Serbia" per the text's own
  «Приштина (Сербия)»; a photo caption dating Munich to "30 October 1938." The
  correction impulse is itself an outside-knowledge insertion — note the variance
  in framing_notes and let the source be wrong in its own voice.
- **2026-07-23 · verbose agents die at the output cap; the work was never the
  problem.** Three stance-tagging agents on the RU fleet failed identically at the
  64k output-token ceiling — not on the judgments (sibling agents finished the same
  task with ~8KB outputs) but on process verbosity: tabulating ~70KB input files in
  their own responses while "working through" them. The guard that fixed it: an
  explicit no-echo instruction (never reproduce input rows/summaries/quotes in your
  own text; hold judgments mentally; the only large output is the final compact
  file). Same family as the timeout lesson — the failure mode lives in the harness
  budget, not the task, and the fix is stated discipline, not smaller batches.

- **2026-08-01 · translators "improve" the corpus — helpful additions are the quiet
  fidelity killer.** The zh translation fleet (Sonnet, 103 batches) passed its
  naturalness audits (4.6–5.0), yet a second independent audit round caught one entry
  with a *fabricated* date+battle cross-contaminated from a neighboring entry — and a
  mechanical sweep then found ~25 more entries where translators had **added accurate
  calendar conversions** (Hijri↔CE in Iran/Egypt Islamic-history entries) or
  "corrected" facts (478→477 BC). None of it is mistranslation; all of it violates the
  project's core rule — *the corpus records what textbooks say, not what is true*.
  Insight: fluency audits sample for **voice**, so they structurally miss low-rate
  **content drift**; the cheap complement is a deterministic diff of typed tokens
  (numbers, and later: proper nouns) between source and translation, with
  target-language typography whitelisted (year-range expansion 1861–65→1865, 万/亿
  unit conversion, comma-thousands). Tool: `i18n/tools/fidelity-numbers.mjs` — run it
  per language before merge; expect ~3× shrink after teaching it the language's
  number conventions. The project's thesis applies to its own translators: *every
  teller curates — including ours.*

- **2026-08-01 · addendum to the fidelity-sweep entry: the final numbers, and a twist.**
  343 raw flags → 40 after zh typography (year-ranges, 万/亿, comma-thousands) → **8**
  after normalizing Arabic-Indic ٠-٩/Persian ۰-۹ numerals in the *source* (31 "additions"
  in Iran/Egypt entries were the sweep failing to read the source's own native-script
  dates — the translators had been faithful) → **3 real fixes** (translator-computed
  years: a derived "1996", a glossed "2005", Gregorian years glossing the Ottoman "93
  War") + 2 audit-caught defects (cross-contaminated date; tense shift turning a warning
  into a fact). Lesson on the lesson: **most of what a fidelity diff flags is the diff's
  own illiteracy** — teach it both languages' number scripts before believing it; the
  true violation rate was 5 in ~4,400 entries, all quiet "improvements," zero random
  errors. Sweep now source-script-aware: `i18n/tools/fidelity-numbers.mjs`.

- **2026-08-01 · the fr fleet found the conversion class the zh fleet only hinted at:
  wholesale imperial→metric.** French translators converted *every* imperial measure
  to metric — "363 miles"→"584 kilomètres", "481 feet"→"146 mètres", "1,700
  acres"→"700 hectares", 15 entries, 18 spots — even upgrading Eratosthenes'
  circumference estimate to the modern "40 075 km", and substituting "1914-1918"
  where the source says "the WWI lesson". Same family as zh's Hijri↔CE glosses:
  accurate, idiomatic, *helpful* — and every one replaces what the textbook said with
  what a French editor would print. Metric-culture targets (es, ja next) should be
  presumed to do this; the sweep catches it deterministically once its typography is
  taught. Second lesson repeated with new detail: ~94% of raw flags (475→31) were the
  diff's own illiteracy — fr thousands-spaces and decimal *commas* ("26,6 millions"
  fused by the English comma-joiner into a fake "266"), source scale-words rendered
  as digits ("90 trillion"→"90 000 milliards", "9–12 thousand km"→"9 000 à 12 000"),
  and 3-decimal fusions ("4.887"→"4,887"). All whitelists now live in
  `i18n/tools/fidelity-numbers.mjs` (separator joined only before exactly-3-digit
  groups; scale-word expansion; fused-decimal forms); zh re-sweeps CLEAN under the
  new rules. Accepted residue class, kept flagging on purpose: conventional-name
  year glosses («système de 1955», "chercheurs d'or de 1849" for forty-niners) —
  translating a name's *meaning* is not adding a fact.

- **2026-08-01 · each language has its own violation signature — and ja's is the one
  zh/fr said didn't exist.** Completing the four-language sweep: **fr/es "improve"**
  (wholesale imperial→metric, 15+15 entries — es even converted inside prose: "300
  pounds some 15-18 miles" → "135 kilos … veinticuatro a veintinueve kilómetros");
  **ja preserved units faithfully** (フィート/マイル kept — no metric class at all) but
  produced the corpus's first **random corruption errors**: 1525→1325 (digit flip),
  2004→1826 (contaminated by the neighboring "1827 architect" fact), 120,000→12,000
  (dropped zero) — 3 in ~4,400 entries, exactly the error class the zh audit
  concluded was absent. Moral: don't generalize a fleet's error profile across
  languages; the *sweep* is the invariant, the failure mode is not. Sweep literacy
  now covers: spelled-out English numbers ("sixteen thousand"→1万6000, parser in
  `fidelity-numbers.mjs`), duration words (century/millennia→100年/2000年), ordinals
  ("four hundredth"→400), fractions ("two and a half centuries"→250年), CJK
  万-boundary chunking of computed values (4.887 million→488万7000), "$14 bn"
  abbreviations, Persian هزار. Raw→accepted per language: zh 343→0, fr 475→3,
  es 16→1, ja 84→1 (the 180度転換 idiom). Second confirmation of the auth-death
  census rule: the ja pools' failure reports claimed 46 batches lost (rate-limit →
  weekly-limit cascade); the disk had 103/103 valid — every agent wrote its file
  before dying on the final report call.
- **2026-08-01 · the untranslated translation: input-as-output passes every gate.** The
  i18n fleet's vocab batch (50 theme labels + 3 subjects) came back *verbatim English*
  for ja/fr/es — only zh actually translated it. merge.mjs counted the file present,
  the length matched, JSON parsed: a no-op is indistinguishable from a completion to
  every mechanical check we had. Sat unnoticed in `dist/` because nothing on the pages
  consumed `vocab.themes` yet — a silent gap behind a silent gap. Caught only when
  wiring the theme chips. Rule now in `build_ui_i18n.py`: warn when translation ==
  source slug (with a false-positive allowance for genuine cognates — fr *endurance*,
  *sacrifice*). General class: **for translate/transform fleets, "output identical to
  input" needs its own detector**; presence and well-formedness prove nothing.

- **2026-08-02 · The registry note promised members that never existed.**
  honored-sacrifice's note listed the 47 rōnin (JP) and the Niños Héroes (MX) as
  members; the stamps never existed, the JP corpus holds *no rōnin event at all*,
  and the Niños Héroes story lives only in the **US** lane's telling of the
  Mexican-American War. Meanwhile the actual membership had silently grown
  3×-CN-heavy (Korean War, Paris Commune added as `also` without the note keeping
  up). What it means: **registry notes are prose, stamps are data, and nothing
  enforces their agreement** — a note drifts the moment anyone tags or prunes
  events without re-reading it. The 2026-08-02 spirit expansion rewrote the note
  from live membership; rule now in PLAYBOOK §4's alignment step: when stamping or
  pruning a spirit key, regenerate its note's exemplar list from the stamps, never
  trust the old note's promises.
- **2026-08-02 · Independent curators converge on the same jewels (cross-card
  duplicate class).** 13 parallel spirit-curation agents, each with a clean
  per-card no-same-moment rule, produced 4 cross-card collisions — Mirabai picked
  by both refusing-gold and women-rising, the Cyrus Cylinder by both
  mercy-in-victory and tolerance, eg-first-social-revolution headlining both
  justice-cry and endurance, the US Armenian-genocide telling in both uprooted
  and never-again. Per-agent rubrics cannot see the fleet's other picks; the
  strongest events attract *every* adjacent spirit. What it means: **any fan-out
  that curates from overlapping pools needs a global arbitration pass** — dedup
  by event id across all returns, resolve by which card's essence the event
  serves, swap the loser to its agent's own named alternate (agents that list
  alternates make arbitration nearly free). Same class as the mining fleet's
  dedup-vs-seen lesson, one level up: dedup across *outputs*, not within them.

## Serving & distribution

- **2026-08-29 · the download bundle nearly shipped gitignored full texts.** The
  first cut of the supporter bundles (server/oneearth_server.py) walked
  `data/sources/` with a "text/data suffixes only" whitelist that included `.txt`
  — and pulled in 1,166 `.txt` files: OCR'd chapter text and page dumps that live
  on disk beside the committed manifests but are gitignored precisely because they
  are copyrighted full text. Nothing shipped (caught in the zip audit before any
  download existed), but the class is the point: **on a working checkout, "what is
  in the repository" and "what is on disk" differ exactly where copyright bites.**
  Rule now in the server: a file may enter a bundle only if `git ls-files` tracks
  it (suffix whitelist as the fallback outside a checkout, `.txt` removed from it),
  and every bundle build is followed by a suffix census. Same posture as
  `LICENSE-DATA.md` §3, enforced by the tool rather than by memory.
- **2026-08-29 · a content hash that changed on every build.** `build_chunks.py`
  stamps a build hash into data-core.js so the tiered corpus can be cached as
  immutable — and two of its outputs (the per-language quiz and stance overlays)
  were serialised straight from Python `set`s, so their key order followed hash
  randomisation and the stamp churned on every run with identical data: each
  deploy would have busted every visitor's cache, and eight files showed as
  modified after every rebuild. Class: **a hash over non-deterministic
  serialisation is no hash at all** — whatever feeds a content hash must iterate
  in a defined order (sorted, or corpus order), and the check costs nothing:
  build twice, compare. Same session, same family: the nginx rule that cached all
  of `/i18n/` as immutable would have frozen the *unhashed* `ui-<lang>.js`
  strings for a year. A cache rule is a promise about URLs; only hashed URLs may
  make it (`server/README.md`, the build script's docstring).
- **2026-08-30 · the live site had no address in the repo.** Asked "is the server on
  the freshest code?", a session swept both VPSes for `one-earth`/`textbook`, found
  nothing, and answered "not deployed anywhere" — while https://tellings.archest.io/
  had been live since Aug 2 in `~/tellings-site/site/` on `wh-deploy` (docker
  nginx behind the shared gateway), four weeks behind HEAD, carrying an Aug 12
  server-side hotfix (`site.js`/`site.css`, mobile welcome guide) that reached git
  only on Aug 29 (`be66c1c`). Two lessons. **A deployment whose location lives only
  in a session transcript is invisible to every later session** — the repo must name
  its own production target and recipe. And **a search keyed on the repo's name
  cannot find a deployment keyed on the product's domain**; absence of evidence was
  read as evidence of absence. Rule: verify freshness from the outside in — resolve
  the domain with a public resolver (the local proxy fakes `198.18.x.x`), read
  `Last-Modified`/build stamps, checksum the live files against a git commit, then
  inspect the host. Recipe and host: project memory (`project-site-serving-layer`);
  belongs in `server/README.md` next to the nginx/systemd recipe.
- **2026-08-30 · the documented nginx recipe had never been run through `nginx -t`.**
  Deploying HEAD to tellings.archest.io, the tier-cache `location` copied from
  `server/README.md` failed to parse: nginx reads an unquoted `{2}` inside a
  regex as a block brace. The files were already live, the reload failed, and
  the on-disk config was invalid for about a minute — a container restart in
  that window would have taken the site down. Rule: quote every `location ~`
  regex that contains `{}`, and no config snippet enters the docs without a
  `nginx -t` round-trip on the real image. Fixed in `server/README.md` and the
  `build_chunks.py` docstring; the deploy recipe now lives in the README.
- **2026-08-30 · a request-body cache that outlived its request.** The accounts
  server cached the parsed POST body on the handler object (`self._body`) so it
  could be drained once and read once. But `BaseHTTPRequestHandler` keeps one
  handler per keep-alive *connection*, not per request: the second POST a browser
  sent on the same socket was served with the first POST's body (a name change
  silently "saved" the previous name) and its own body stayed unread — parsed as
  the next request line, hence a `501 Unsupported method ('{"name":…}GET')`.
  Every curl test had passed because curl opens a fresh connection per call.
  Class: **per-request state stored on a per-connection object**; the check is
  two POSTs on one connection (`curl … --next …`), which is now in the README.
  Fix: `route()` forgets the cache at the start of every request.
- **2026-08-30 · the hover guide ate the click it was pointing at.** On the
  timeline, hovering a dot moves a vertical guide line to the dot's own x. The
  line is drawn above the dots and had no `pointer-events: none`, so a click
  aimed at a dot's centre landed on the line — neither the event panel nor the
  admin menu opened, with no error anywhere. Found only because a scripted
  click aims at the exact centre every time; a human misses the 1-px line most
  of the time and reads the rest as "clicks are flaky". Class: **a decorative
  element that follows the cursor must be click-transparent**; the diagnostic is
  a capture-phase listener logging `event.target`, not `elementFromPoint`
  (which was queried before the hover moved the line).
- **2026-08-30 · translating while coding produces translationese.** Twenty-four
  new UI strings were translated inline, by the same session that wrote the
  code, as a side task — and came out word-for-word (挖掘层 for "mined layers",
  …的一切 chains). The owner rejected them on sight. Re-done by one Sonnet
  agent per language given a copywriter's brief ("clear, precise, local,
  web-savvy, a little humour — sentences, not words"), the site's register
  anchors from `ui-strings/<lang>.json`, per-string context (page, element)
  and hard constraints (verbatim keys, placeholders, typography), the same
  strings read like native copy (你的名字，你说了算 / お名前は、お好きなかたちで).
  Class: **translation is a writing task, not a mapping task** — give it its
  own agent, its own brief and its own validator; the coding session only
  integrates. Recipe: memory `feedback-translation-quality`.
- **2026-08-31 · axis ticks for a non-linear time scale.** Browse Mode's bottom
  axis reuses the timeline's band scale (deep time compressed into a twelfth of
  the width). A tick generator that chose one year-step for the whole window
  stacked a dozen "million years ago" labels on the first inch and left the
  rest bare. Placing ticks every ~80 px of *axis* and rounding each to a step
  that suits the years under it gives even labels at every zoom. Class:
  **on a non-uniform scale, sample the pixels, not the units.** Same session,
  same page: a hover tooltip and a click both need the pointer-down target,
  not `elementFromPoint` — the hover itself can move what is under the cursor.
- **2026-08-31 · every check failed from one machine; the site was fine.** After
  a deploy, all HTTPS verification from the working Mac died mid-handshake and
  SSH connections were "closed by remote host" — reading exactly like a broken
  server. The server was healthy: this Mac routes that hostname through a
  fake-IP proxy (dig returns 198.18.x), and the proxy's path was flapping,
  taking ports 22 and 443 down together while google.com still answered.
  Verified instead from the *other* VPS (`ssh huyu-jp 'curl …'`): 200 with the
  new Last-Modified. Class: **a dead check shares every network hop with the
  checker — before blaming the server, change vantage point**; the deploy
  recipe's verification now names a second vantage. Related: the 2026-08-30
  note on the same proxy faking DNS.
- **2026-08-31 · locked out of the VPS by my own parallel sessions, then misled
  by my own tooling.** Deploying the accounts server, two SSH sessions to
  `wh-deploy` opened in the same instant were both "closed by remote host" and
  the Mac's address was refused for a few minutes (raw TCP to :22 got no
  banner; from `huyu-jp` the banner came at once). Every retry loop then
  "failed" for reasons that were not the server at all: in zsh an unquoted
  `$OPTS` is *one* argument (ssh dies on "keyword controlmaster extra
  arguments"), and a ControlPath under the scratch directory exceeds the
  104-byte socket-path limit — both silent under `2>/dev/null`. The jump host
  was no escape either (`AllowTcpForwarding no`). Class: **a lockout you caused
  is indistinguishable from an outage, and the recovery tooling can fail in
  ways that look like the same outage — surface stderr before concluding
  anything about the network.** Rule: one ControlMaster connection per deploy
  (`~/.ssh/cm-%C`, options in an array), never parallel sessions; recipe in
  `server/README.md` → "The accounts server". A bonus confirmation from the
  same deploy: the bundle zips built on the VPS carry the same content hashes
  as the local build — the deterministic build holds across machines.

- **2026-09-01 · "Navigate mode shows fewer events" — the owner read a curation rule as
  data loss.** Browse/Navigate mode picked at most 14 emphasis-ranked events per lane and
  kept them 30px apart (`viz/browse.js`, by design, "density is not adjustable here"). Two
  things were wrong with that. The visible one: the owner wanted every event and saw a
  timeline that had quietly lost most of them. The hidden one: ties among equally
  emphasised events broke by *earliest x*, so a crowded lane (US, 452 events in view)
  spent its 14 slots before 1950 and showed nothing after — a whole era gone without a
  sign. Class: **a rule that drops data silently reads as data loss, and a tie-break that
  correlates with time is a bias.** Rules: every event stays on screen by default (rows
  above/below the lane line, smaller dots when crowded, the timeline's own tier idea) with
  an explicit *Highlights* toggle, and picks spread before they fill. Two smaller finds
  from the same session: dates are year-precise, so a lane's same-year events (RU 1945 has
  26) share one x and no zoom can part them — fan them out inside the year's pixel span
  once it is wider than a few dots; and a grid column that spans the stage *and* the axis
  row distributes its 13 country buttons over both, drifting 50px off their lanes by the
  last one — pad the axis row out. Test gotcha: `page.goto` to a URL that differs only in
  its hash is a same-document navigation — the edited script never reloads; change a
  query parameter to force a real load.

- **2026-09-01 · The donation worked and the owner still reported two bugs.** Codex's
  Stripe integration was correct end to end (signed webhook, single-use account reference,
  role upgrade, redirect back to the account page) — and the owner's test still ended in
  "my name is not on the support page" and "it never let me write a sentence". The
  acknowledgments page was a static placeholder and the account page offered a bare name
  field, so the flow's last step led nowhere. Class: **a transaction is only finished where
  the person expects to arrive; a correct backend with no landing step reads as broken.**
  Rule: every flow that changes someone's standing (a payment, a role, a publish) must end
  on the page that shows the change and offers the next action — here `/api/thanks` +
  `/api/supporters`, the "How we thank you" panel that appears the moment support is
  confirmed, and the sponsors page that writes itself from the list (nobody is listed
  until they have chosen how).
