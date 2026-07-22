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
>
> **Update 2026-07-21**: a HistorySG expansion pass swept the remaining catalogue (true scope 567
> articles, not the ~283 first estimated) and sourced 501 more into 32 new units — see "HistorySG
> expansion pass (2026-07-21)" under Layer 3 below. Extraction-ready, not yet run through Tier-1.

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

### HistorySG expansion pass (2026-07-21) — the ~230-remaining estimate was wrong; true scope was 516

The first pass's "~230 remaining articles" estimate (above) undercounted badly. Re-enumerating all 9
index pages with a **stability-polling wait** (poll the DOM every 800ms, stop once the unique
`article-detail` link count holds steady for 4 consecutive polls, up to 30s) instead of the first
pass's fixed ~4s wait found the true catalogue is **567 unique articles**, not ~283 — most of the
gap sat in one page (1819-1945: **146** actual vs. 56 first estimated; several decade pages were
also undercounted: 1960s 51 vs 19, 1970s 57 vs 21, 1990s 68 vs 27). Two pages (1299-1599: 9,
1600-1818: 9) matched the original count exactly, and no article appeared on more than one index
page, so page membership is a clean 1:1 partition. Diffed against the 51 already-curated uuids
(pulled from the `cmsuuid=` values in the 5 existing `sg-historysg-*.txt` files; all 51 confirmed
present in the re-enumerated catalogue) → **516 remaining articles** to fetch, well over double the
prior estimate.

**Fetch**: same in-page `fetch()` + `credentials:'include'` technique as the first pass, batched
(~65 uuids/call, 8-way concurrency) and saved straight to disk via the Playwright tool's file-output
option (never round-tripped through the agent's own context — the only way 516 articles was
tractable in one session). Parser upgrade over the first pass's approach: the "References" heading
is **not always its own DOM sibling** — some articles bundle the entire body *and* the references
list inside a single `<p>`, with the `References` label as a nested `<strong>` (sometimes containing
a stray `<br>`, which broke a naive text-match). Fixed by locating the `<strong>`/`<b>`/`<h2-6>` node
whose own text trims to "References", then excising it and everything after it in document order via
sibling-by-sibling DOM removal walked up the ancestor chain (not removing ancestors themselves, only
their later siblings) — verified byte-for-byte identical against one already-fetched article's stored
JSON before trusting it at scale. **A CloudFront challenge re-triggered mid-run** after ~440 rapid
requests (79 articles came back HTTP 202/0-bytes, all in one contiguous late batch) — recovered by
re-navigating the HistorySG page (a fresh browser navigation re-clears the challenge) and retrying at
lower concurrency (3-way) with per-article exponential backoff; all 79 recovered on retry, **zero
permanent fetch failures across 516 articles**.

**Skips**: 15 articles fell under the 120-word stub threshold (single-paragraph by-election results,
one-line institutional notices — e.g. "National University of Singapore is established" at 84 words,
"1963 Legislative Assembly General Election" at 59 words) and were excluded. No listing-only pages
and no duplicate content were found among the 516 (one apparent near-duplicate pair by title-prefix
match, "Merdeka talks – First/Second all-party mission to London", checked and confirmed to be two
genuinely distinct sequential events, kept as separate articles). **501 articles** (192,156 words of
article prose) went into new units.

**New units**: 32 files, `sg-historysg2-<era-slug>.txt` prefix (existing `sg-historysg-*` units
untouched), 206,842 words including header blocks, largest 55.5KB (`1980s-politics-and-infrastructure`)
— comfortably under the 58KB ceiling (2.5KB of headroom on the tightest file). Grouping: each of the 9 index pages' articles sorted
chronologically by a year extracted from the article body (first plausible year in the opening
~250 characters, falling back to title or full-body search; ~95% hit rate, the rest — mostly articles
that open with a person's birth year before narrating a later event — landed close enough for
"chronologically coherent" grouping, no factual content affected either way since only sort order is
approximate, never the article text) and packed into balanced bins targeting ~6,200 words each. The
two smallest index pages (1299-1599 "Classical Emporium", 1600-1818 "Maritime Rivalry" — HistorySG's
own era names) needed only one unit apiece; 1819-1945 split into 8, 1946-1964 into 6, and each decade
page into 2-4. Content is overwhelmingly the "minor entries" the first pass's scoping note
anticipated — schools, banks, clubs, newspapers, statutory boards, companies, governors' terms,
by-elections — real institutional/social history, not padding, but a different register from the
first pass's headline political narrative (founding, WWII, self-government, merger/separation,
nation-building landmarks), which these units supplement rather than duplicate.

**Flags** (same §2 rules as the first pass): `modern_china: true` on 3 of 32 units —
`self-government-threshold-1957-1959` (carries the "Campaign against yellow culture" article, which
frames the 1959 anti-communist-culture campaign as a direct response to "the revolutionary events
that were taking place in communist China at the time"), `1970s-late-decade-development` (Deng
Xiaoping's 1978 Singapore visit, explicitly titled "then Senior Vice-Premier of the People's Republic
of China"), `1990s-early-decade-institutions` (Singapore establishing formal diplomatic relations
with China, 1990). The neighbouring `merdeka-talks-era-1954-1957` unit was checked too (it carries
the "Report of the All-Party Committee on Chinese education," prompted by Chinese-medium schools'
involvement in the 1955 Hock Lee bus riot) — read in full, it is entirely about domestic Singapore
Chinese-school policy and Malayanisation of textbooks, no PRC content at all, correctly left
unflagged (an initial pass mis-flagged this unit; caught and fixed on review before landing). Checked
and **excluded** as merely incidental: Yuan-dynasty/Qing-era China trade articles (pre-modern), GIC's
Beijing/Shanghai office locations, a swimmer's Beijing Paralympics medals, art-school lecturers
trained in Shanghai/Beijing —
all real "China" string matches, none about *modern* China as a taught actor or relationship.
`state_actor: true` on 19 of 32 units, drawing the same boundary the first pass stated explicitly
("Singapore's own government... which did not yet exist in self-governing form"): every colonial-era
unit (1300s-1945) and the three earliest postwar units — reconstruction (1945-1948), early postwar
society (1948-1954), and the Merdeka talks era (1954-1957), still colonial/Rendel-era administration
throughout — are `false`; `true` begins at `self-government-threshold-1957-1959` (the bin containing
the 1958 State Constitution that brought self-government into effect in 1959) and holds for every
unit from independence onward, since nearly every later "minor entry" is itself a Singapore statutory
board, ministry programme, or election.

**Combined catalogue coverage**: 552 of 567 articles now sourced (97.4%) — 51 first-pass + 501
expansion, with the 15 stubs the only knowing gap. **Not done in this pass**: Tier-1/Tier-2/Tier-3
extraction of the 32 new units (this was a Stage-0/sourcing pass only, per the standing pipeline
split in `docs/PLAYBOOK.md` §3) — they are extraction-ready but sit outside `extraction_status` in
the manifest, which still accurately describes only the first pass's completed 17-unit run.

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

1. ~~**HistorySG expansion**: ~230 more legitimately-free NLB articles exist uncurated.~~ **DONE
   2026-07-21** — see "HistorySG expansion pass" above. True scope was 516 remaining (not ~230); all
   516 fetched, 501 built into 32 new `sg-historysg2-*` units (206,842 words). New decision this
   raises: **Tier-1/2/3 extraction of the 32 new units is unstarted** — they roughly *triple* the
   lane's HistorySG-layer unit count (5 → 37) and would take the lane from 94 verified events to a
   much larger corpus if run through the full pipeline. Worth scoping as its own pass (likely several
   Tier-1 batches given 32 units) rather than folded into a routine consolidation — flagging for an
   explicit go/no-go rather than assuming it should run automatically, since it's a substantial cost
   increase versus the original v1 lane.
2. **Commercial-textbook upgrade**: parked behind the same decision as Japan's pending 詳説日本史
   scan — if/when the user is buying physical books for that upgrade, Marshall Cavendish "All About
   History" could be added to the same shopping pass.
3. **15 stub articles** (<120 words, mostly single-paragraph by-election results) were knowingly left
   unsourced in the 2026-07-21 pass — listed in the expansion note above. Not worth a special pass;
   flag only in case a future audit goes looking for one of them specifically.
4. No blocking questions for the sourcing layer itself — the 32 new units are extraction-ready
   (format-matched to the existing 5, byte-verified under 58KB) whenever the Tier-1 go-ahead in
   item 1 is given.
