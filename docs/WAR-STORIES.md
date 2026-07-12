# War Stories — the campaign diary

> The session stories that were deliberately **left out of the public `METHODOLOGY.md`**
> during the 2026-07-11 de-personalization pass. They still live in their original homes
> (`PLAYBOOK.md` §2/§6/§10 — unchanged — and the dated ledger `FIELD-NOTES.md`), but this
> file collects them *as stories*, in one place, in rough chronological order.
>
> **Publish note:** this file sits on the private side of the publish line, with PLAYBOOK
> and FIELD-NOTES — it names providers, accounts, and billing events. If the repo goes
> public as-is, either exclude it or scrub it first.
>
> Where a story taught a transferable rule, the rule's public home is noted in *(→ …)*.

---

## The founding claim (first 6 lanes)

The PLAYBOOK opened with the line that framed everything after it:

> Everything learned building the first 6 lanes (India, Greece, Turkey, Ethiopia +
> Japan/Mexico samples; 449 events, 429 verified). Read this before adding a country.

449 events then; 1,432 now. The playbook held.

---

## India — the omission that proved the method (first lane)

NCERT's "rationalisation" had deleted the *Understanding Partition* theme and the
Mughal-courts chapter from the very textbook we were extracting. Per principle 2
("whitewashing exists — don't fix it, **show it**"), the deletion was recorded in the
manifest as data, not silently worked around. The first lane immediately produced the
project's first first-class omission. *(→ the omissions-are-data rule, METHODOLOGY /
standing principles)*

---

## Turkey — finishing on fumes

- EBA (Turkey's portal) **silently truncated** large downloads — PDFs that parsed as
  garbage until we switched to `curl -C -` resume loops and verified with `file` + a
  pypdf parse before trusting anything. Ethiopia's elearn.moe.gov.et later did the exact
  same thing. *(→ the "some state portals silently truncate" gotcha)*
- The subagents hit the **session token limit** (resets daily) before the lane was done:

  > Subagents can hit the session token limit — when they do, the main loop can still do
  > audits inline. **We finished Turkey's last 2 units that way.**

---

## The kimi WWII refusal → the jurisdiction-diversity rule

kimi-k2.6 **content-filtered a WWII unit** — flat refusal. A refusal is a *loud* failure
(caught instantly, unit re-routed; recorded filter events: 1). But it forced the scarier
thought: the real risk is *silent event-selection bias* — a drafter whose home
jurisdiction is an actor in the chapter could quietly under-surface a paragraph. That
became the rule (2026-07-06): for such units, draft with a provider from a **different
jurisdiction**; for the China lane, dual-extract and diff. *(→ jurisdiction-diversity
rule, METHODOLOGY)*

---

## Iran (2026-07-02) — the RTL campaign

- **pypdf scrambled RTL word order** — the unit text itself became word-salad; no
  normalizer could fix it. Switched to PyMuPDF, and learned to eyeball a body page before
  trusting any "text layer OK" check.
- Legacy fonts inside otherwise-clean books produced Arabic ي/ك and **inverted lam-alef**
  (تحوالت for تحولات) on some pages — measured per-unit with the Arabic-yeh ratio.
- After **~5 deepseek rounds** still failing on many quotes, we stopped paying for more
  rounds and invented the escalation path: promote drafts with known-issues notes and give
  Tier-3 auditors explicit **QUOTE-REPAIR duty** — Claude's verbatim copying is reliable
  across scripts; the cheap model still did the drafting, so the economics held.
  *(→ escalation path, METHODOLOGY / validator section)*
- Coda (2026-07-10): the queued **women-of-Mashruteh sidebar** finally landed as
  `ir-women-of-mashruteh`, render-checked against the page image per the RTL rules.

---

## Egypt (2026-07-06) — the lane that refused to die

The best single day of the project, and the worst.

- **Sourcing:** studentbooks.moe.gov.eg 403'd from abroad — geo-fenced. But the ministry
  portal had an **open CDN backing store** (`elearnningcontent.blob.core.windows.net`)
  serving the same files with Content-MD5 headers → provable byte-identity with the
  ministry originals. Hunted the blob URLs via mirror sites, recorded official page +
  acquisition URL + checksum match in the manifest.
- **The scans:** whole books were raster scans with **no text layer** → built the OCR lane
  (macOS Vision ar-SA, `scripts/ocr_vision.swift`, resumable, ~220dpi renders, 524 pages).
  Realized the verbatim-quote gate is *circular* after OCR (it validates against OCR
  output), so Tier-3 got render-check duty: every quote checked against the page image.
- **Both providers died mid-run.** kimi: account suspended. deepseek: HTTP 402, balance
  gone. The lane survived on kept failed-drafts + Tier-3 quote-repair: **20 of 22 units
  recovered offline with zero new API cost; 2 were audit-drafted.**
- Ran **end-to-end in one day**: sourcing → OCR → 29 units → Tier-1 (streamed deepseek,
  through the provider deaths) → 9-agent sonnet Tier-3 fleet with render-check duty →
  consolidation (11 new alignment keys, 6 theme promotions, lane registered, viz rebuilt).
- The registry grew **+11 keys in one day** — the hub-civilization effect (Egypt touches
  everyone). Theme vocabulary hit 34 (+6 promoted with cross-country evidence: tolerance,
  state-building, foreign-exploitation, thwarted-reform, taught-the-world, interfaith-unity).

---

## China (2026-07-07) — the first dual-jurisdiction lane

- **Whitespace tokenization silently broke EVERY gate built on it** — three validator
  sites shared the same bug; a space-less CJK quote could never pass the word-count guard.
  Unified into one `_tokens()` serving all three. *(→ the CJK tokenizer lesson)*
- Born-digital PEP PDFs hid **private-use-area glyphs** (U+E797) inside transliterated
  names — the fix was to copy the exact bytes.
- Drafts cited the "PDF PAGE N" marker instead of the printed page (offsets +5/+7 per
  book) — the prompt now demands printed pages, and a locator sweep joined every CJK
  lane's consolidation checklist.
- The jurisdiction-diversity rule ran for real: **23 modern units dual-extracted**
  (deepseek + Haiku agents, different jurisdictions), coverage-diffs adjudicated by the
  Tier-3 fleet — **~15 silent omissions restored, fabrications caught in both
  directions.** The rule earned its keep on its first outing.
- deepseek carried the lane **solo** — kimi was still suspended from the Egypt-day
  collapse. (Standing note: recharge or swap the fallback before any lane that needs one.)
- Registry: 47 keys (+9), including korean-war ×3 countries, silk-road ×3 shores,
  alexander-conquests ×4, and xinhai-1911 — finally fulfilling the Iranian-constitutional
  key's **oldest pending partner**.

---

## The theme vocabulary's origin story

Started at 20 spirits — a pre-data guess, capped "~25". After 172 events, 44 of them had
empty themes that clustered into 7 new spirits → added `knowledge-quest`, `art-soul`,
`uprooted`, `never-again`, `one-earth`, `critical-eye`, `common-life`; backfilled 31
events. The vocabulary now stands at 38 — grown only by evidence, never by taste.
*(→ growth protocol, METHODOLOGY)*

---

## The quiz that proved the thesis

The Phase 4½ taste quiz ("Where was your heart schooled?") was validated by simulation:
an ideal player aligned with country X recovers X as the verdict for all lanes. At 7
lanes: 78–100% over 100 randomized quizzes each, **MX softest at 78%, bleeding to GR** —
their taught profiles genuinely overlap. Re-validated 2026-07-10 at 9 lanes: all 9
recovered by majority (60–100%); **EG softest at 60%, bleeding to GR/IR** — exactly the
hub-civilization overlap FIELD-NOTES predicted — while **MX sharpened 78→88%** as more
lanes entered the z-scores. The mechanism the quiz claims to measure is real in the data:
the curricula really do cultivate different hearts.

---

## Standing loose ends (as of 2026-07-10)

- Japan textbook-scan upgrade: user buying/scanning 詳説日本史, 歴史総合, 言語文化 →
  OCR lane when scans arrive (reuse `scripts/ocr_vision.swift`).
- kimi remains suspended; deepseek carried China solo — recharge or swap the fallback
  before a lane that needs one.
