<!-- MAINTAINER NOTE (delete before publishing):
This is the draft public README. It cannot be named README.md yet because the repo
root already has readme.md (the vision, never edited) and macOS APFS is
case-insensitive — the two names collide on disk. Publish plan: `git mv readme.md
VISION.md` (contents untouched — git mv preserves history), then move this file to
README.md and delete this note. That rename touches the owner's file, so it waits
for the owner's sign-off. -->

# One Earth — what the world's textbooks teach

Nine countries' official high-school history textbooks, read cover to cover;
**1,432 events as each nation teaches them**, on one timeline — the shared human
spirits and the honest differences, side by side, adjudicating nothing.

> *"History is always neutral. … And people, human, we share a lot of same stuff!
> We worship heroes, we worship sacrificing … We have poetry who refuse gold. We
> have philosophy tell us to look inside. We encountered inner war. We have woman
> stand up to lead. … If people know this point, I think we could not hate each
> other that much! … And of course, there would be differences. Country may edit
> their history, whitewash. Just leave it, show the differences. … There are no
> one country, there are one earth."*
>
> — the project's founding note ([VISION.md](VISION.md), kept verbatim, misspellings
> and all — its voice is the point)

## What is in the dataset

One record = one historical event **as taught by one country**
(`schema/event.schema.json`):

- `summary_as_taught` — the textbook's framing, written to move the reader the way
  the chapter does; never "corrected"
- a verbatim quote (≤2 sentences, original language + translation, page locator)
- `themes` — controlled vocabulary of 38 shared human spirits (heroism, sacrifice,
  women-rising, refusing-gold, never-again …), tagged only where the textbook itself
  attaches the spirit (`schema/themes.md`)
- `framing_notes` — what is stressed, softened, omitted, or unique; descriptive,
  never accusatory
- `alignment.global_key` — 47 keys linking the same real event (Wikidata-anchored)
  or the same spirit across countries (`data/global-events.json`)
- full citation of the official edition (`data/sources/<cc>/manifest.json`)

Omissions are data too: when a curriculum deletes a chapter or gives a world event
one subordinate clause, the manifests record it.

## See it

- **The timeline** — `viz/index.html`: every country a lane, deep time to now, zoom
  to any year range. While X happened here, Y happened there.
- **The tellings** — `viz/tellings.html`: one event, N tellings — the
  fall of Constantinople in four countries' words, the Greco-Persian wars from both
  shores, the atomic bombings in five books.
- **The gaze** — how each country teaches itself, and how the others teach it.
- **The taste quiz** — `viz/quiz.html`: ten choices, no names or dates, then the
  books guess where your heart was schooled. (Validated by simulation: an ideal
  player aligned with each lane is recovered by majority for all 9.)

No server needed — everything is static and `file://`-safe. Quickstart:

```bash
python3 scripts/build_viz_data.py   # data/ → viz/data.js
open viz/index.html
```

## The lanes (all Tier-3 verified)

| lane | source | events |
|---|---|---|
| India | NCERT Themes in Indian History (Class XII) | 70 |
| Greece | Α΄/Β΄/Γ΄ Λυκείου + 1821 histories | 208 |
| Turkey | MEB Tarih 9–11 + İnkılap Tarihi 12 | 132 |
| Ethiopia | MoE History 9–12 | 145 |
| Japan | four-layer free-source lane (NHK 高校講座, MEXT, Aozora) | 165 |
| Mexico | Telebachillerato history + the first literature corpus | 140 |
| Iran | chap.sch.ir Tarikh 1–3 | 141 |
| Egypt | MoETE G10–12 (the first scan-only OCR lane) | 162 |
| China | PEP ministry volumes incl. 中外历史纲要 上/下 | 269 |

*(counts as of 2026-07-10; `python3 scripts/build_viz_data.py` prints the live total)*

## Method in one paragraph

Extraction quality is the whole project, so the pipeline spends intelligence only
where errors are undetectable by code: a budget LLM drafts events against the
source text; a deterministic validator rejects everything mechanically checkable
(non-verbatim quotes, invented theme keys, bad dates — with script-aware
normalization for RTL, CJK, ligatures, page breaks); a frontier model then audits
only meaning — themes, framing, valence, translation faithfulness — before anything
is marked `verified`. Sensitive chapters are drafted by providers from two
different jurisdictions and diffed, so silent omission has to survive two
governments' blind spots. Details: `docs/MODEL-REQUIREMENTS.md` and the
methodology doc.

## Licensing

- **Code**: MIT (`LICENSE`)
- **Dataset**: CC BY 4.0 (`LICENSE-DATA.md`) — facts are free regardless; the
  license covers curation, summaries, framing notes, and translations
- **Quotes**: remain © their publishers, reproduced under quotation right with full
  citation; per-source rights notes in `docs/RIGHTS.md`
- **Never in the repo**: scans, PDFs, full text, keys

## Contributing

`CONTRIBUTING.md` — country lanes, corrections (cite the textbook page), theme
proposals (two-country promotion rule). The one law: **we record what is taught,
not what is true.**

---

*No one country. One earth.*
