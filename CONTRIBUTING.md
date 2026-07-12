# Contributing

This project records **what national textbooks teach** — events, framings, and the
shared human spirits attached to them — and shows the kinship and the divergences
side by side, without adjudicating either. Contributions are welcome; the posture
rules below are what make the dataset trustworthy and publishable, so they are
non-negotiable.

## The non-negotiables

1. **We record what is taught, not what is true.** An event record documents a
   textbook's telling. Corrections must cite the textbook (edition + page), never
   "what actually happened." Disputes about history itself are out of scope by design.
2. **Divergence is data.** When two countries teach the same event differently — or
   one omits it — that is first-class content. We show it; we never fix it.
3. **Facts + short quotes only.** Never commit scans, PDFs, or full text. Quotes are
   ≤2 sentences, verbatim in the original language, with page locator and link to the
   official source. (See `LICENSE-DATA.md` for the legal posture.)
4. **Themes only where the textbook attaches the spirit.** Empty `themes` beats a
   forced tag. The vocabulary (`schema/themes.md`) is fixed within a run; propose new
   spirits via `themes_proposed` — promotion requires the spirit to appear in **two or
   more countries' books**. Keys are never renamed or repurposed.
5. **Framing notes are descriptive, never accusatory.** Note what is stressed,
   softened, omitted, or unique — in the register of a careful reader, not a judge.

## How the pipeline works (and where you fit)

The status ladder is the trust model:

```
extracted   cheap-LLM draft that passed the mechanical validator   ← contributors
verified    audited for meaning by a frontier model + maintainer   ← maintainers
```

- **Tier 1 (drafting)** needs any OpenAI-compatible API key — the driver is
  provider-agnostic (`scripts/extract_llm.py --provider custom` +
  `LLM_BASE_URL`/`LLM_MODEL`/`LLM_API_KEY`).
- **Tier 2 (validation)** is free, deterministic code: verbatim-quote gate, theme
  vocabulary, date/schema checks. Run it yourself:
  `python3 scripts/extract_llm.py --validate-only your-draft.json --source-file unit.txt`
- **Tier 3 (audit)** — meaning, valence, framing, translation faithfulness — stays
  with maintainers before anything is marked `verified`. PRs of `extracted` drafts
  are welcome; do not set `status: "verified"` yourself.

Which model tier each step genuinely needs (and why) is documented in
`docs/MODEL-REQUIREMENTS.md`. Sensitive chapters follow the jurisdiction-diversity
rule (draft with a provider from a different jurisdiction than the chapter's actors;
dual-extract and diff) — see `docs/METHODOLOGY.md`.

## Proposing a country lane

1. Open an issue first: which official textbooks, where they are published, what the
   access legally looks like (`docs/sources.md` has per-country research; "state-
   published = public domain" is US-only — never assume it generalizes).
2. Acquisition is recorded in `data/sources/<cc>/manifest.json` — exact edition,
   grade, ISBN/book-code, official URL, and how bytes were verified. The books
   themselves are never committed.
3. Units of ~3–8k words, one chapter per unit; then Tier 1 → Tier 2 → PR.

## Reporting an extraction error

Open an issue with the event `id`, the textbook edition + page, and what the passage
actually says. The fastest-merged corrections quote the source.

## Dev quickstart

```bash
python3 scripts/build_viz_data.py        # merge data → viz/data.js (asserts id uniqueness)
open viz/index.html                      # the timeline (file://-safe, no server)
python3 scripts/check_quote_compliance.py  # citation + quote-length sweep
```

`viz/tellings.html` is the reading companion (one event, N tellings);
`viz/quiz.html` is the taste quiz; the gaze view is reachable from any lane label.
