# Singapore Sourcing — syllabuses + the national encyclopedia

> Scouted and URL-verified 2026-07-19 (all links live-fetched via curl+browser; "text OK" =
> pypdf-confirmed; every PDF byte-verified SHA-256-identical against a freshly re-downloaded copy
> from the live MOE/SEAB URL the same day). Singapore has no free official textbooks (tier B, like
> Japan) — classroom books are commercial (Marshall Cavendish, Star Publishing) — but unlike Japan,
> the CURRICULUM-STANDARD layer alone is unusually rich: Singapore's Ministry of Education (MOE)
> and exam board (SEAB) publish a genuinely dense set of separate syllabus documents (12 distinct
> PDFs used here, across 3 school levels x multiple streams x MOE-teaching/SEAB-exam pairs), and the
> National Library Board (NLB) runs a free official narrative encyclopedia — HistorySG — that is the
> closest Singapore analogue to Japan's NHK Kokokoza broadcast-course layer. Working copies of
> everything below: `data/sources/sg/`.

## The shape of the lane: standards + official-narrative, no textbook layer (yet)

Two free, legally clean layers triangulate to a lane that is honestly narrower than a
textbook-extraction lane but genuinely richer than "syllabus outlines only":

1. **Curriculum-standard** (12 PDFs, GREEN/YELLOW) — MOE's own "Teaching and Learning Syllabus"
   documents plus SEAB's co-published exam syllabuses. These are NOT bare outlines: each carries
   aims, "qualities of a history learner," historical concepts, full content tables (Key
   Knowledge / Learning Outcomes / Key Concepts columns), inquiry/guiding questions, and — for the
   O-Level exam syllabus — an "Amplification of Syllabus Details" section that reads close to a
   textbook table of contents with framing paragraphs per paper ("Focus" / "Making Connections").
2. **Official narrative encyclopedia** (HistorySG, 5 curated units, YELLOW) — the National Library
   Board's free online resource guide to Singapore's history, 1299-present: hundreds of short
   (150-2,500 word), footnoted, factually dense articles written in NLB's own institutional voice,
   organised into era/decade pages. This is real narrative prose about real events, not a syllabus
   outline — the strongest single find of this sourcing pass.

**What the lane can teach us, honestly:** the taught STRUCTURE (what units exist, what's compulsory
vs. elective, what's examined vs. non-examinable, how content is sequenced and weighted, what
inquiry questions frame each topic) plus a genuine, sourced NARRATIVE of Singapore's own history
(HistorySG) that maps closely onto what the syllabuses say should be taught. What it can't give us
is the textbook's own selected prose, images, and document excerpts as an actual classroom author
wrote them — that requires the commercial layer (see "Upgrade path" below). A standards+HistorySG
lane still shows real emphasis, framing, and omission: which streams get a full chronological
"road to independence" narrative and which get a thinner "exposure module"; which papers pair
Singapore's story with a regional lens (Malaya/Indonesia/Vietnam) vs. a strictly national one; and
where Singapore's own government becomes the central actor in its own telling.

## Layer 1 — MOE Teaching and Learning Syllabuses (curriculum-standard, GREEN)

Government-authored curriculum documents, one per level/stream, each carrying an **explicit
reproduction grant on its own cover page**: *"This publication is not for sale. Permission is
granted to reproduce this publication in its entirety for personal or non-commercial educational
use only. All other rights reserved."* (© Curriculum Planning and Development Division, MOE.)
Acquired from `moe.gov.sg/media/files/...` (a Next.js-served CDN path; the older `-/media/files/`
and `/api/media/` URL forms that search engines still index are stale and 404 live — the working
form was found by live-navigating MOE's actual subject-elective and A-Level-syllabus listing
pages with Playwright, not by trusting search-result URLs).

- **Lower Secondary History** (Express/NA, 2021, 37pp) → `moe_2021_history_lower_sec.pdf` — THE
  central document of the lane: four units taking Singapore from a 14th-19th-century trading-world
  node, through the port city under British rule to the 1942 fall, the Japanese Occupation, and the
  road to independent nation-state by the late 1970s.
- **Lower Secondary History, G2/G3 (Full Subject-Based Banding)** (2021, 37pp) →
  `moe_2021_history_lowersec_g2g3_fsbb.pdf` — downloaded and checksummed, but a full-text diff
  against the Express/NA edition above found only a 6-line difference after whitespace
  normalization (cosmetic cover-title only). **Not built as a separate unit** — it would duplicate
  near-100%-identical content in the corpus.
- **Lower Secondary Humanities, General 1 stream** (2024, 48pp) →
  `moe_2024_humanities_lowersec_g1.pdf` — G1 is Singapore's most support-needs-oriented stream; its
  "Humanities" subject bundles Social Studies with three short "Exposure Modules" (Geography /
  History / Literature). Only the History module (source pp.29-33) was extracted: a genuinely
  different register from the Express/NA syllabus — social history of "ordinary people" (housing
  types, occupations, the Hock Lee Bus Riots and 1964 race riots as lived experience) rather than
  political-institutional narrative.
- **Upper Secondary History** (Express/NA, 2023, 36pp) → `moe_2023_history_upper_sec.pdf` — the
  world-history counterpart: WWI aftermath, authoritarian regimes, WWII, the Cold War,
  decolonisation across Southeast Asia.
- **Upper Secondary Social Studies** (Express/NA, 2023, 34pp) →
  `moe_2023_social_studies_upper_sec.pdf` — issues-based, not chronological (identity/diversity,
  governance, globalisation); this is where Singapore's own government-as-actor content is most
  concentrated.
- **Pre-University H1 / H2 / H3 History** (2023/2023/2024) → `moe_2023_history_h1_preu.pdf`,
  `moe_2023_history_h2_preu_revised2026.pdf`, `moe_2024_history_h3_preu.pdf` — MOE's own teaching
  syllabuses paired with SEAB's exam syllabuses below (H3 is independent-research methodology, not
  period content).

**Provenance gotcha worth recording plainly:** two of these PDFs (`moe_2021_history_lower_sec.pdf`
pp.30-37, and the whole of `moe_2023_social_studies_upper_sec.pdf`) carry internal Singapore
government document-classification footers — `OFFICIAL (CLOSED) \ NON-SENSITIVE` and
`RESTRICTED/NON-SENSITIVE` respectively — despite being MOE's own unauthenticated public downloads,
linked prominently from public curriculum pages, carrying the same cover reproduction-permission
grant as every other document in this layer. Content under those footers is a teacher bibliography
and an assessment-methodology section (History) and the entire issues-based Social Studies syllabus
— nothing resembling exam-security material. Read as a template/versioning artifact (an internal
classification stamp that survived into the public release), not a live access restriction; used
accordingly. Flagged here so a future auditor doesn't need to re-investigate it.

## Layer 2 — SEAB exam syllabuses (exam-syllabus, YELLOW)

Singapore-Cambridge GCE syllabuses, co-published by MOE and Cambridge University Press &
Assessment — no explicit reuse-permission statement (unlike Layer 1), standard copyright; content
outlines are uncopyrightable curriculum fact, used accordingly. Acquired from
`isomer-user-content.by.gov.sg` — SEAB's actual file-hosting CDN (GovTech's Isomer government-site
platform), found the same way as the Egypt lane's blob-storage discovery (PLAYBOOK §6): direct
`curl` of `seab.gov.sg` itself 403s (CloudFront blocks non-browser User-Agents), but the CDN URLs
surfaced by live-navigating SEAB's own 2026 O-Level/A-Level syllabus-listing pages are open, no
bot-check.

- **O-Level History (2174)**, 2026 exam, 19pp — the compulsory elective: European control in SEA
  (British Malaya compulsory case study, +Dutch Indonesia or French Vietnam), rise of authoritarian
  regimes (Nazi Germany + Militarist Japan case studies), WWII, the Cold War (Korean War + Vietnam
  War case studies), decolonisation.
- **O-Level Humanities (2261)**, 2026 exam, 27pp, **History component only extracted** (Paper 2,
  source pp.16-27) — a second, compulsory-combined-with-Social-Studies route to nearly the same
  History content as 2174, taken by a different cohort.
- **A-Level H1 (8838)** and **H2 (9174) History**, 2026 exam, 20pp/29pp — the two A-Level content
  tracks (H2 the deeper of the two): Cold War & Southeast Asia, economic change after independence,
  the post-Cold-War order.
- **A-Level H3 (9823) History**, 2026 exam, 16pp — independent-research methodology, not period
  content; found only via live navigation of SEAB's A-Level listing page (not indexed by the search
  queries that found the other four).

## Layer 3 — HistorySG (government-encyclopedia, YELLOW, the lane's best find)

`nlb.gov.sg/main/site/HistorySG` — National Library Board's free official narrative resource,
organised into 4 era pages (1299-1599, 1600-1818, 1819-1945, 1946-1964) and 5 decade pages
(1960s-2000s), each listing short (150-2,500 word) footnoted articles: real prose, real citations
(Straits Times archives via NewspaperSG, National Archives records, published scholarship — Turnbull,
NUS Press monographs, even Lee Kuan Yew's own memoirs), no login wall.

- **License posture**: no explicit reuse license found (the site's Terms of Use page is
  client-rendered and its Intellectual Property clause text did not resolve via automated fetch;
  treated as a standard government all-rights-reserved default). Each article instead carries a
  factual-accuracy "Rights Statement" ("valid as at [year]... not intended to be an exhaustive or
  complete history"), which is not a copyright grant. Handled exactly like the Japan lane's NHK
  Kokokoza layer: facts + short cited quotes only downstream, working text is a local curation tool
  (gitignored), never bulk-redistributed.
- **Acquisition gotcha** (a new pattern for this project — a bot-check that a *browser session*
  clears but a bare `curl` cannot): plain `curl` of an article-detail URL returns HTTP 202 with 0
  bytes (a CloudFront/WAF challenge page). But a `fetch()` call made from *within* an
  already-navigated Playwright page, with `credentials:'include'`, returns the full server-rendered
  HTML at 200 — the session cookie set during normal browser navigation clears the check. This let
  one browser session fetch 51 full articles via batched in-page `fetch()` calls (far faster than
  navigating to each one), parsed client-side with `DOMParser` (strip `<script>`/`<style>`, slice
  the text between the `Article Content` and `References` markers).
- **Scale found vs. scale extracted**: the full catalogue across all 9 index pages is roughly **283
  titled articles** (1299-1599: 2 · 1600-1818: 9 · 1819-1945: 56 · 1946-1964: 118 · 1960s: 19 ·
  1970s: 21 · 1980s: 16 · 1990s: 27 · 2000-present: 15). This pass curated and fully fetched **51**
  of them — selected for alignment with what the syllabus documents themselves name as content
  (founding/colonial economy, WWII/Occupation, self-government, merger/Konfrontasi/separation,
  nation-building policy landmarks) rather than the many minor entries that pad the full count
  (a given bank, school, or sports club founded in a given year). **A fuller lane could extract the
  remaining ~230 articles** — this is a real, cheap, legal expansion opportunity flagged for a
  future session, distinct from the commercial-textbook upgrade below.
- Index pages are themselves client-rendered with an async per-article data-fetch; a page evaluated
  immediately after navigation returns mostly blank card teasers — a ~4s wait before reading
  `document.body` was needed to let the article titles/teasers populate. Worth remembering for any
  future HistorySG expansion.

## Commercial layer — confirmed NOT free, NOT extracted

Singapore's actual classroom textbooks are commercial, sold directly to schools/students, no
lawful free full text online:

- **Marshall Cavendish Education** — "All About History" and related series; MCE's own catalogue
  (`mceducation.com`) and reseller sites (OpenSchoolbag, JSIM Education, Singapore Curriculum
  Supplies) sell them with no preview beyond marketing samples. MCE brands itself an official
  Cambridge International endorsement partner, which is exactly why its books aren't free — they're
  premium commercial product, the same posture as Japan's Yamakawa/Tokyo Shoseki.
- **Star Publishing** and other MOE-approved assessment-book/textbook houses — same commercial
  posture, not investigated further once the pattern was confirmed with Marshall Cavendish.
- We never pirate or scan-redistribute these. If the user later buys/scans them (as already planned
  for the Japan lane's 詳説日本史/歴史総合/言語文化 upgrade), that becomes a new OCR/text-extraction
  pass on top of this manifest, superseding the curriculum-standard units it's closest to
  (`sg-moe-lower-sec-history` most directly, then the upper-secondary and H1/H2 units).

## Extraction plan (v1, standards + official-narrative lane)

**17 units, 91,649 words, 12 syllabus PDFs + 1 web-native encyclopedia (51 curated articles).**
Units: SEAB exam syllabuses (5, one per syllabus code, 2261 trimmed to its History component) + MOE
teaching syllabuses (7, covering Lower Sec Express/NA, Lower Sec G1 History module, Upper Sec
History, Upper Sec Social Studies, Pre-U H1/H2/H3 — the G2/G3 duplicate withheld) + HistorySG (5,
grouped by era: founding/colonial, WWII/Occupation, self-government, merger/separation,
nation-building — the same "group primary-source essays into era units" move the Japan lane used
for its NHK Kokokoza layer). Honest manifest: this is standards+official-narrative extraction, NOT
textbook extraction — `source_kind` is `exam-syllabus` / `curriculum-standard` /
`government-encyclopedia` throughout, never `commercial-textbook`; upgrade when/if the user acquires
physical textbooks.

**Jurisdiction/actor flags** (`data/sources/sg/manifest.json`, per the §2 rule and the
Singapore-government-as-actor variant the brief asked for):
- `modern_china: true` — `sg-seab-2174-o-level-history`, `sg-seab-2261-o-level-humanities-history`
  (both name "emergence of Communist China" and the Sino-Soviet Alliance as explicit, examinable
  Korean War context — "Assess the impact of the emergence of communist China on Cold War tensions"
  is a stated learning outcome), `sg-moe-lower-sec-history` (two amplification-table mentions of
  "the emergence of Communist China" as context for post-war British decolonisation planning). Not
  flagged: `sg-seab-8838-h1-history` / `sg-seab-9174-h2-history` (China/Mao appear only in the
  teacher reading-list bibliography, not the content outline itself — checked and excluded
  deliberately).
- `state_actor: true` (Singapore's own government prominent as the actor, not a background context)
  — `sg-moe-lower-sec-history`, `sg-moe-upper-sec-social-studies`, and three of the five HistorySG
  units (`sg-historysg-road-to-self-government`, `sg-historysg-merger-confrontation-separation`,
  `sg-historysg-nation-building-global-city`). Not flagged: the colonial-era and WWII HistorySG
  units (the colonial administration / Japanese occupiers are the actors, not Singapore's own
  government, which did not yet exist in self-governing form) and the regional SEA-focused exam
  syllabuses (British Malaya/Indonesia/Vietnam are the case studies, not Singapore specifically).

## Decisions for the main loop

1. **HistorySG expansion**: ~230 more legitimately-free NLB articles exist uncurated. Worth a
   dedicated follow-up pass if the lane's Tier-3 audit finds the current 51-article selection too
   thin in any era (the 1980s/1990s/2000s units are the currency-est and shortest at ~6,000 words
   each covering 14 events; nothing is critically missing but there's real headroom).
2. **Commercial-textbook upgrade**: parked behind the same decision as Japan's pending 詳説日本史
   scan — if/when the user is buying physical books for that upgrade, Marshall Cavendish "All About
   History" could be added to the same shopping pass.
3. No blocking questions — the lane is ready for Tier-1 extraction as sourced.
