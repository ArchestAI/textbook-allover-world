# Prior Art — who has done this before, and what gap we fill

> Researched 2026-06-12. TL;DR: rich prior art exists in three separate corners —
> (a) manual scholarly textbook comparison, (b) world-timeline visualizations,
> (c) cross-lingual event alignment on Wikipedia — but **no project computationally
> aligns the same events across multiple countries' actual school textbooks and
> shows the divergent narratives on one shared timeline.** Adding literature
> textbooks (the values/canon side) widens the gap further. That's our spot.

## 1. Institutional & academic textbook comparison

- **Georg Eckert Institute (GEI), Braunschweig** — https://www.gei.de/en — the world's
  central institution for international textbook research since 1951; library of textbooks
  from ~170 countries. Their **International TextbookCat** is our corpus-discovery tool.
- **GEI WorldViews** — https://worldviews.gei.de/ — *closest existing artifact*: curated,
  translated, rights-cleared textbook **excerpts** from many countries on transnational
  topics, in TEI XML. Excerpt-based and essay-annotated — no timeline alignment, no
  computation. Possible partner/data source.
- **UNESCO Guidebook on Textbook Research and Textbook Revision** (Pingel, 2010) —
  https://www.ehu.eus/documents/3120344/3356415/Unesco+guidebook.pdf — canonical
  methodology: space allocated, framing, omissions, perspective → we operationalize these
  as schema fields (`emphasis`, `framing_notes`).
- **Bilateral joint textbooks** — Franco-German *Histoire/Geschichte* (2006), German-Polish
  *Europe, Our History*, Japan-China-Korea *A History to Open the Future* (2005). They spent
  decades *negotiating differences away* into one text. **We invert this: differences are
  the product, shown side by side.**
- **Lindaman & Ward, *History Lessons*** (2004) — translated textbook passages from ~10
  countries on the same US-related events. Exactly our concept, in book form: manual,
  one-shot, US-centric, not visualized.
- **Stanford "Divided Memories"** (Shin & Sneider) — systematic comparison of JP/CN/KR/TW/US
  textbooks on 1931–51. The strongest scholarly model for event-level methodology.
- **Lucy, Demszky, Bromley & Jurafsky 2020** — NLP content analysis of 15 Texas history
  textbooks (representation of gender/race). The methodological template for textbook NLP —
  single-country though.

## 2. Timeline datasets & visualizations

- **Wikidata Q-ids** — every notable event has one, with multilingual labels, dates,
  participants, part-of hierarchies. **Our canonical alignment keys.**
- **EventKG / EventKG+TL** — https://eventkg.l3s.uni-hannover.de/ — 690K events, multilingual,
  open RDF; +TL generates cross-lingual timelines showing which events each language
  community emphasizes. Best ready-made alignment backbone.
- **Pantheon (MIT)** — https://pantheon.world/ — 85K famous figures, cross-language fame
  scores. Reuse for the `actors` layer (whom each culture remembers).
- **Seshat / Cliopatria** — open geospatial dataset of 1,600+ polities 3400 BCE–2024.
  Background context layer.
- **Visualization prior art**: ChronoZoom (zoomable nested timelines), Histography.io
  (event-dot density), Running Reality, GeaCron, the 1931 Histomap (parallel streams!).
  Our novel element: **parallel national-narrative lanes joined at shared event anchors**,
  with per-country emphasis and "only taught in X" markers.
- **Wikipedia-edition studies** (Gildersleve & Yasseri 2017; Arab Spring memory 2024) —
  compared national-history timelines across 30 language editions; found recency bias and
  Eurocentrism. Proven analytical payoffs to replicate on textbooks.

## 3. Extraction & alignment methods

- LLM event extraction works but **temporal reasoning is the weak spot** (HistoBench,
  HiST-LLM): normalize dates with rules, don't trust the model alone.
- Treat alignment as **event linking to a canonical inventory (Wikidata)**, not open
  cross-document coreference — far more tractable. CDECR (ECB+/MCECR) only as fallback.
- **Extractor bias is real**: LLMs carry their own national framings. Mitigation: ground
  every extracted claim in a quoted span from the source; per-language prompts; the
  verify-loop in Phase 2 of PLAN.md.
- Emit TEI for excerpts → interoperable with the existing textbook-research community
  (GEI's format).

## 4. Copyright posture (practical, not legal advice)

- Facts, dates, events: **not copyrightable** (Feist; idea/expression dichotomy). Our
  events database is a facts layer — publishable openly.
- Expression IS protected; translation is derivative; EU adds database rights. So:
  **short quotes only (1–2 sentences per event per book), full citation, link don't host,
  never redistribute scans of commercial books.**
- State-published textbooks vary: NCERT (India) freely downloadable; "government = public
  domain" is a US-only rule that does NOT generalize. **License metadata is a first-class
  field per source.**
- Precedent: GEI WorldViews and Lindaman & Ward both published excerpt collections —
  the quotation-with-citation model is workable.

## What we uniquely contribute
1. First **open aligned dataset** of how N countries teach the same events (facts layer = uncopyrightable = publishable).
2. **Literature + history together** — the values/spirits dimension; prior art is history-only.
3. The **parallel-lanes visualization** where divergence and shared spirit are both visible.
4. Publishable in DH/NLP venues; GEI/EUROCLIO are natural allies.
