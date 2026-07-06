# Museums & Artifacts Layer — national museums and art museums as a data source

> Idea (2026-06-12): textbooks tell the story; museums hold the *things*. Pictures of
> relics and antiques attached to events and spirits make the timeline tangible and
> emotionally moving — you don't just read about the Mexica, you see the Sun Stone.
> Bonus insight: **museum captions are themselves national narrative data** — how a
> country labels its own relics (and other countries' relics it holds…) is framing,
> same as a textbook paragraph.
>
> Status: drafted from general knowledge; each entry needs URL/license verification
> (same treatment docs/sources.md got) before Phase 1b acquisition.

## Open-access goldmines (confirmed-famous open programs; verify current terms)

| Country | Institution | What | License |
|---|---|---|---|
| JP | **ColBase** (colbase.nich.go.jp) — Tokyo/Kyoto/Nara/Kyushu National Museums | unified collection database, good images | CC BY-equivalent (verify) |
| US | **Smithsonian Open Access** | millions of images + API | CC0 |
| US | **The Met Open Access** | ~500k images + API | CC0 |
| NL | Rijksmuseum API | high-res, well-documented API | open |
| FR | **Paris Musées Open Content** | ~100k images | CC0 |
| FR | POP (pop.culture.gouv.fr) | national heritage database | mixed |
| US | Art Institute of Chicago, Cleveland MoA, NGA | images + APIs | CC0 |
| — | **Wikimedia Commons / Wikidata P18** | images for most famous artifacts, already linked to Q-ids | free licenses |
| — | **Europeana** | EU aggregator, license metadata per item | mixed |
| — | Google Arts & Culture | huge coverage incl. MX/IN/GR partners | view-only (no reuse) — use as discovery |

## Per-country national museums (tier-1 countries; to verify)

- **Japan** — ColBase + e-Museum (national treasures). Excellent digital access.
- **Greece** — National Archaeological Museum, Acropolis Museum; thin official digital
  collections → Europeana + Commons fallback.
- **Mexico** — Museo Nacional de Antropología; INAH **Mediateca** (mediateca.inah.gob.mx)
  is the official digital repository; Lugares INAH. Verify reuse terms.
- **India** — National Museum Delhi via **museumsofindia.gov.in** (national portal of
  museum collections). Promising.
- **China** — Palace Museum digital collection (digicol.dpm.org.cn): superb images,
  rights reserved → link + thumbnail-only posture.
- **Egypt** — Egyptian Museum / Grand Egyptian Museum: weak official digital presence;
  Global Egyptian Museum database + Commons fallback.
- **UK** — British Museum collection online (CC BY-NC-SA), V&A API. NB: BM holding
  other nations' relics (Parthenon Marbles, Rosetta Stone…) is itself a divergence
  story our caption-comparison can show.
- **France** — Louvre collections.louvre.fr (browse free; reuse restricted) + Paris Musées CC0.
- **Italy** — Uffizi/national digital portals; note Italian cultural-heritage law
  restricts commercial reuse even of old works — license metadata essential.
- **Ethiopia** — National Museum of Ethiopia (Lucy/Dinkinesh): minimal digital → Commons,
  plus EU-funded digitization projects to check.
- **Turkey, Iran, Russia, Nigeria, Brazil, etc.** — to research properly (Hermitage has
  a digital collection; Iran National Museum limited; Nigeria: Benin Bronzes digital
  initiatives — also a restitution/divergence story).

## How it plugs into the data model

- New record type: `schema/artifact.schema.json` — an artifact links to event(s)
  (`event_ids`), themes, a Wikidata Q-id, an image URL + **license**, and
  `caption_as_displayed` (the museum's own words → framing data, like `summary_as_taught`).
- Viz: artifact thumbnails appear in the event detail panel; a theme view can show
  "the same spirit in objects" — a rōnin's armor, a Spartan helmet, a Mexica shield.
- Acquisition rule, same as textbooks: prefer CC0/CC-BY sources; link/thumbnail-only for
  restricted ones; record license per item.

## Next steps (Phase 1b)
1. Verification research pass on the table above (one web agent, like docs/sources.md).
2. Add `artifact.schema.json` + extend build script + detail panel.
3. Pilot: 2–3 artifacts per pilot event from CC0/Commons sources (Sun Stone, hoplite
   helmet from the Met, Edo armor from ColBase…).
