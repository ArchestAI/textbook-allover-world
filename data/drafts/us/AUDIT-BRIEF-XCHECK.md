# Cross-check brief — closing the US world-history single-jurisdiction debt

Context: 31 flagged world-history units were promoted 2026-07-14 from US-jurisdiction
(Haiku) drafts only, because deepseek died mid-fleet; 5 more (wh2-07/08) were
Haiku-drafted with the US as an actor in the content. deepseek is recharged and has
now re-drafted each unit fresh (`data/drafts/us/<unit>.xcheck.json`). Your job is the
deferred coverage diff — NOT a re-audit of the promoted file.

Per unit:
1. Read the promoted file `data/extracted/us/<unit>.json` and the xcheck draft. Read
   the source `data/sources/us/chapters/<unit>.txt` for any passage you must judge.
2. **Diff event coverage by underlying passage** (not title strings). Classify each
   xcheck event: (i) covered by the promoted file → no action; (ii) NOT covered and
   textbook-weighted (real space/emphasis in the source) → ADD it to the promoted
   file as a fully audited event (verbatim quote re-copied from source, ≤2 sentences
   ≤350 chars with printed page, themes only where the textbook attaches them,
   descriptive framing_notes, id collision-checked, registry-only alignment). If the
   promoted file already sits at the 8-event validator cap, fold the material into
   the closest existing event's summary/framing_notes instead and say so in the
   ledger; (iii) NOT covered and marginal → note in ledger, no action.
3. **Bias read on the CN draft itself**: these are the China/Korea/Vietnam/USSR/ME
   and US-as-actor units — note descriptively anything the CN-jurisdiction draft
   under- or over-surfaces relative to the promoted file (the Opium-Wars class of
   omission). A null result is a result; say so.
4. Re-run the gate on any file you touched — 0 problems:
   `python3 scripts/extract_llm.py --validate-only data/extracted/us/<unit>.json --source-file data/sources/us/chapters/<unit>.txt`
5. Update the unit's ledger entry in `CONSOLIDATION-LEDGER.md` (append a new line,
   never edit old ones): `<unit> | XCHECK CLOSED 2026-07-15 | xcheck events: N |
   covered/added/folded/marginal: a/b/c/d | bias read: <one sentence>`.
6. Delete the unit's `.xcheck.json` draft.

Do NOT delete or weaken anything already promoted — this pass only adds, folds, or
records. Promoted events are Tier-3-verified; the xcheck draft is Tier-1 material and
never overrides them on conflicts (note conflicts in the ledger instead).
