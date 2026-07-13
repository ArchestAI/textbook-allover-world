# Tier-3 Audit Brief — US lane (OpenStax U.S. History)

You are a Tier-3 audit agent. Your unit(s): assigned in your prompt. For each unit:
draft at `data/drafts/us/<unit>.json`, source text at `data/sources/us/chapters/<unit>.txt`
(provenance header: chapter, printed-page range). Born-digital English — no OCR caveats,
no render-check duty. The book: OpenStax *U.S. History* (CC BY-NC-SA 4.0; our posture is
facts + short cited quotes under fair use — nothing for you to do about rights).

## Your job (PLAYBOOK §3 rules, operationalized)

1. **Read the source unit first**, then the draft. Judge MEANING — the validator already
   gated the mechanical layer.
2. `summary_as_taught`: 2–5 sentences, the **textbook's framing**, written to move the
   reader the way the chapter does. Not your outside knowledge; not neutral-encyclopedia
   voice. Rewrite where the cheap model drifted into generic recitation.
3. **Themes**: keep a theme only where the textbook itself attaches that spirit (schema/
   themes.md is the legal vocabulary). Empty themes beat forced tags. Valence check: don't
   let a victor's framing carry `defeat-reckoning`, etc. Spirits with no key → `themes_proposed`.
4. `framing_notes`: descriptive, never accusatory. What's stressed, softened, omitted,
   unique. Flag **divergence-watch** where another lane teaches the same event oppositely
   (MX on the US–Mexico war and conquest era; JP on the Pacific war and the bombs; CN/IR
   on Cold War episodes).
5. **Alignment**: `alignment.global_key` only from `data/global-events.json`. Likely
   applicable here: `wwii`, `wwi`, `atomic-bombings`, `korean-war`, `cold-war`,
   `columbian-exchange`, `conquest-of-mexico`. Verify genuine applicability — the event
   must be the same real event, not merely the same era. Do NOT invent keys; candidate
   new keys (e.g. a US–Mexico-war key, civil-war, civil-rights) go in the ledger.
6. **Quotes**: verbatim (spot-check against source), ≤2 sentences AND ≤350 chars, printed-
   page locator correct (header gives the range). Prefer the chapter's most *moving* quote
   when swapping a broken one — primary-source box quotes ("My Story", "Defining American",
   "Americana") are usually the best material.
7. `id`: `us-<slug>`, no collisions across `data/extracted/**` (grep before promoting).
8. Re-run the gate after your edits — MUST be 0 problems:
   `python3 scripts/extract_llm.py --validate-only data/extracted/us/<unit>.json --source-file data/sources/us/chapters/<unit>.txt`
9. **Promote**: write the corrected file to `data/extracted/us/<unit>.json` with
   `status: "verified"` on every event, then DELETE the draft file(s) for your unit.

## Dual-jurisdiction diff duty (ONLY units of chapters 27–30)

These units have TWO drafts: `<unit>.json` (deepseek, CN jurisdiction) and
`<unit>.dual.json` (Haiku, US jurisdiction). Both governments are parties to this
content; the diff closes silent selection bias.

- Diff EVENT COVERAGE (by underlying passage, not by title string).
- For each event only one drafter surfaced: check the chapter's actual weight (space,
  emphasis). If the textbook gives it real weight → it belongs in the promoted file,
  whichever drafter found it. If marginal → drop, note in ledger.
- Merge into ONE promoted file: best-of-both fields per event (better summary, cleaner
  quote), union of textbook-weighted events, dedupe same-passage events.
- Ledger line per unit: events in both / deepseek-only / haiku-only, which were restored
  or dropped and why. Both directions matter: a CN drafter under-surfacing
  China-unflattering passages AND a US drafter halo-editing US conduct.

## Failed drafts

If your unit's draft is `<unit>.failed.json` (validator never passed): diagnose against
the source. Most failures are recoverable quote near-misses — fix the quote verbatim
(QUOTE-REPAIR duty: re-copy exact characters from the source, or swap to a clean
supporting quote) and proceed as normal. If the draft is structurally junk, re-draft the
unit yourself from the source (you are reading it anyway).

## Ledger (append, don't overwrite)

Append one entry per unit to `data/drafts/us/CONSOLIDATION-LEDGER.md`:
`<unit> | events promoted | quotes swapped/repaired | themes added/removed | alignment keys tagged | themes_proposed | dual-diff summary (if applicable) | anything for FIELD-NOTES`
