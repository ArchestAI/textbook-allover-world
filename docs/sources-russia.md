# Russia Sourcing — the state's own companion portal, not the textbook itself

> Scouted and fetched 2026-07-21 (all links live-fetched via `curl`/pypdf; "text OK" = pypdf-confirmed
> for PDFs, plain-HTTP-fetchable + tag-stripped for HTML). Russia has no free, openly-downloadable copy
> of its own state-unified textbook (tier B, like Japan and Singapore) — but unlike Japan, the free layer
> that fills the gap is not a curriculum outline, it's a genuinely narrative, state-society-run portal
> whose paragraph structure was independently verified to track the real textbook 1:1. Working copies of
> everything below: `data/sources/ru/`.

## The shape of the lane: an RVIO narrative layer standing in for the textbook, plus the standard itself

Russia moved to a state-unified history-textbook line in 2023: Мединский & Торкунов (general editors),
**«История России»** in two era-volumes (10 класс: 1914–1945; 11 класс: 1945–present) and the paired
**«Всеобщая история»** (world history, same two-volume split, Мединский & Чубарьян), published by
Просвещение. A parallel unified **5–9 класс** line (pre-1914 Russian history + world history) has been
rolling out since 2023/24 and was reported complete for the 2025/26 school year. None of this is openly
published:

- **Просвещение's own digital platforms are login-gated end to end.** `catalog.prosv.ru` / `prosv.ru`
  product pages bounce every visitor — including a bare page view, not just a purchase — through an
  `id.prosv.ru` SSO redirect. `media.prosv.ru`'s Медиатека (media library) shows the book list but its
  "read" action requires `Войти` (log in) or `Активировать код` (activate a license code); no preview,
  demo fragment, or sample PDF was found anywhere in the retail chain. This extends the project's
  pre-existing note in `docs/sources.md` ("not openly published; digital behind Gosuslugi login") —
  even the publisher's own retail catalog, not just the ЭФУ (electronic-textbook-form) viewer, is gated.
- **resh.edu.ru** (Российская электронная школа — Russian Electronic School), the Ministry of
  Education's own free video-lesson platform, would have been the strongest possible official narrative
  layer (a close analogue to Singapore's HistorySG). It could not be reached from this research
  environment at all: DNS resolves `resh.edu.ru` to `198.18.0.203`, an address inside the IANA
  benchmark-testing block (RFC 2544, `198.18.0.0/15`) rather than a real routable server — both a direct
  `curl` and the agent's own WebFetch tool time out identically. This is consistent with (not proof of)
  geo-fencing from outside Russia — the same access-denial *class* the PLAYBOOK already documents for
  `chap.sch.ir` (Iran) and `moe.gov.eg` (Egypt) — but unlike those two, **no open CDN or mirror backing
  store was found** for resh.edu.ru in this pass, so there is no equivalent to Egypt's blob-storage
  workaround. Flagged as the single best upgrade target for a future session with Russian-IP access.

**What fills the gap, and what makes this lane workable anyway:** the Russian Military-Historical Society
(**РВИО / RVIO**, a state-chartered society established by presidential decree in 2012 — Vladimir
Мединский, the textbook line's own lead author, chaired RVIO 2020–2024) runs a free public portal,
**history.ru** ("История.РФ", formerly `histrf.ru`, 301-redirected in 2026), that is organized as a
teaching companion to the exact same textbook: 16 `/teacher/<book>` catalogs, one per grade+subject
book, each broken into "Глава" (chapter) → numbered "§" (paragraph) sections. This is not a coincidence
worth hedging about — **the paragraph numbering and titles match a full-text mirror of the actual 2023
Мединский/Торкунов Grade-10 textbook (trojden.com, see below) exactly**, section for section (both list
"§ 4. Великая российская революция: Февраль 1917 г." as the 4th paragraph of Chapter 1). Each paragraph
page links out to a tabbed content library — Статьи (articles), Аудио, Видео, Тесты, Энциклопедии,
Документы, Книги, Даты, Презентации — and this lane draws only on Статьи: RVIO-commissioned narrative
essays, typically 800–3,000 words, many bylined to named historians (a Russian Academy of Sciences
scholar, an RVIO Scientific Council member) or journalists, frequently built around a reproduced
primary-source document or an anniversary news-hook. Fetched with a plain HTTPS GET and a browser
User-Agent — no login, no cookie/session requirement, no bot-check encountered (a smoother pull than
Singapore's HistorySG, which needed an authenticated in-page `fetch()` to clear a CloudFront challenge).

**What the lane can teach us, honestly:** a genuine, richly narrative, state-society-authored telling of
Russian and world history that tracks the assigned textbook's own structure and — importantly — does
**not** visibly soften its most contested modern content. The flagship modern_russia unit's RVIO essays
describe 2014 Crimea as a "воссоединение" (reunification) via "референдум," analyze the post-2014
trajectory in explicitly geopolitical terms ("торгово-экономическая война" with the West), and the
Всеобщая история 11 класс programme's own chapter title for 1990s–2023 international relations is
"Кризис глобального доминирования Запада" (the crisis of Western global dominance) — this is exactly the
whitewashing-*is*-data material the project exists to capture, not filter out. What the lane can't give
us is the textbook's own page-numbered prose as the classroom author actually wrote it (RVIO's essays are
a companion library, not the book) — that upgrade path is trojden.com or a physical/scanned copy (see
below).

## Layer 1 — history.ru / История.РФ (government-encyclopedia, YELLOW, the lane's backbone)

`history.ru/teacher` — RVIO's own portal. 16 book catalogs found; 3 (all labelled "СПО" for the
vocational/college-prep track) were confirmed to be exact paragraph-slug-for-paragraph-slug duplicates of
the school-line catalogs and withheld (same move as Singapore's G2/G3 syllabus withholding). The
remaining 13 span the full curriculum:

- **Grades 10–11** (the modern/contested capstone course, 1914–present): История России 10 кл
  (1914–1945, 3 chapters/39 §), История России 11 кл (1945–present, 2 chapters/38 §), Всеобщая история
  10 кл (1914–1945, 3/20), Всеобщая история 11 кл (1945–present, 4/19).
- **Grades 6–9** (the pre-1914 Russian-history arc + parallel world history): История России IX —
  первой трети XVI в. (6 кл), История России в 1533 — конце XVII в. (7 кл), История России конца XVII —
  первой четверти XIX в. (8 кл), История России XIX — начала XX вв. (9 кл), plus their Всеобщая история
  counterparts (История Древнего мира 5 кл, История Средних веков 6 кл, and the three Новое время
  volumes for 7–9 кл).

**License posture**: all-rights-reserved RVIO content; the site's own reuse policy (site-wide footer) is
citation-only — *"При цитировании и копировании материалов с портала «История.РФ» активная гиперссылка
обязательна"* (an active hyperlink is mandatory when citing or copying). No further restriction is
stated. The project's standing posture — facts + short cited quotes + links, never bulk redistribution —
is already stricter than that policy asks.

**A real extraction bug, found and fixed**: each paragraph page's server-rendered payload (Nuxt SSR)
inlines several *sibling* paragraphs' one-line RVIO teaching-summary blurbs alongside the current
paragraph's own (prefetch data for client-side tab switching). A first-pass extractor naively grabbed the
first such blurb string in the raw HTML — caught when the "beginning of the Great Patriotic War"
paragraph showed the February-1917-revolution paragraph's summary instead. A stricter re-anchor (matching
summary text to its own slug via the payload's tuple shape) only reliably recovered ~25 of 146 paragraphs
— the JSON is Nuxt's index-referenced ("devalue") serialization, not flat, so full correctness would need
a real deserializer, not regex. Rather than ship a field that's right roughly one time in six, **the RVIO
summary blurb was dropped from all 35 units lane-wide**; every unit still carries its paragraph's correct
title (sourced separately, from the reliable book-index page) and its articles (independently and
correctly scoped via their own distinct `/article/` URLs — this bug never touched article selection or
body text, both spot-verified clean). Recorded in the manifest's `known_issues` for any future session
that touches history.ru again.

## Layer 2 — the standards layer (curriculum-standard, GREEN, always free)

Two federal-level documents, both directly downloadable with no login, from the issuing bodies' own
domains:

- **ФРП История** (Федеральная рабочая программа — Federal Work Programme), `edsoo.ru` (the Institute
  for the Strategy of Education Development, under the Ministry of Education): История 10–11 классы
  (базовый уровень) — both the 2023 edition (103pp) and the 2025 revision (150pp, kept side by side to
  preserve the visible programme growth); История 10–11 классы (углублённый уровень), 2023, 186pp;
  История 5–9 классы, 2025, 228pp. All four verified born-digital PDFs, clean Cyrillic text layers,
  authentic title pages ("ФЕДЕРАЛЬНАЯ РАБОЧАЯ ПРОГРАММА... Москва – 2023/2025").
- **ИКС** (Историко-культурный стандарт — Historical-Cultural Standard), full title "Концепция нового
  учебно-методического комплекса по отечественной истории," `historyrussia.org` (the Russian Historical
  Society's own site). This is the 2013–2014 founding document behind the entire unified-textbook
  programme — still its canonical statement of periodization and principles, and the source of the
  now-famous **20-item "Примерный перечень «трудных вопросов истории России»"** (Approximate List of
  Difficult Questions of Russian History): the state's own naming of its most contested topics, from
  "the existence of an Old Rus nationality and the perception of Kievan Rus's legacy as the shared
  foundation of Russian, Ukrainian, and Belarusian history" (#2) and "the annexation of Ukraine to
  Russia" (#6, referring to 1654) through Stalin's purges (#12), the cost of victory in the Great
  Patriotic War (#14), Khrushchev/Brezhnev (#16–17), perestroika and the USSR's collapse (#18), and
  Yeltsin-era shock therapy (#19). 80pp, verified born-digital.

All four ФРП PDFs and the ИКС PDF are registered in the manifest with sha256 checksums. Only the ИКС
document was chaptered into extraction units this pass (see below); the ФРП documents' own
"тематическое планирование" (thematic-planning) tables were cross-checked structurally against a handful
of history.ru paragraph titles during sourcing and matched — a future pass could extract additional
ФРП-based standards units the same way, if deeper standards-layer coverage is wanted alongside the
narrative layer.

## Found but not extracted — trojden.com (private mirror, reference-only)

`trojden.com/books/russian-history/` hosts what reads as a genuine, complete, paragraph-by-paragraph
HTML transcription of **both** the pre-2023 ИКС-era textbook line (Андреев/Арсентьев et al., 2016
editions, grades 6–9) **and** the live 2023–2025 Мединский-authored unified line (Grade 10, 1914–1945,
confirmed; a 2025 Grade-7 edition is also listed, suggesting the 5–9 rollout is being mirrored as it
publishes). This is almost certainly the richest single body of textbook-identical prose available
online for this lane — and it is **not extracted as corpus**, per the PLAYBOOK's authenticity bar (mirror
copies need provable identity with an official source — a checksum or a ministry catalog — or get
recorded as reference-only). No such checksum exists for Russian textbook PDFs the way China's smartedu
`ti_md5` catalog let the CN lane prove mirror fidelity byte-for-byte.

The evidence is strong but circumstantial, not conclusive: trojden's table of contents for the 2023
Grade-10 book matches history.ru's independently-run RVIO paragraph structure exactly, section-for-section
and title-for-title; a sampled paragraph (the February 1917 revolution) reads as coherent, internally
consistent narrative prose with correctly quoted, verifiable primary sources (V. Shulgin's Duma-deputy
quote, Nicholas II's actual 25 February 1917 telegram). Recorded in the manifest as a distinct
`ru-trojden-mirror-note` source entry with the full reasoning, so a future session doesn't need to
re-investigate it. **Upgrade path**: if an official checksum surfaces (a Просвещение ЭФУ catalog with
published hashes, or a physical/scanned copy the user can byte-compare — the same move that unlocked the
Japan lane's pending upgrade), trojden's fuller text — the entire 5–11 curriculum, in the publisher's own
prose rather than RVIO's companion essays — could promote this lane from "RVIO-narrative-layer" to true
textbook-text extraction.

## Extraction plan (v1, RVIO-narrative + standards lane)

**35 units, ~120,300 words.** 33 units built from history.ru (16 modern-focus units from grades 10–11
across both История России and Всеобщая история, plus 10 broad-strokes pre-1914 Russian-history units
spanning Kievan Rus through 1905, plus 7 world-history units for the WWI-to-2023 arc); 2 units built from
the ИКС standards document (the principles + difficult-questions list; and a full excerpt of Section IX,
"The Russian Federation, 1991–2012," showing the standard's granular per-period content-specification
format — narrative text plus required Персоналии/Основные даты/Понятия и термины lists). Deliberately
skewed toward modern content per the brief: 16 of 35 units sit in grades 10–11's История России alone,
with 7 more in the paired Всеобщая история — against 10 units giving lighter coverage to the seven
centuries before 1914.

**A Cyrillic-specific sizing note**: this corpus runs close to 13 bytes/word in UTF-8 (Cyrillic is 2
bytes/character), roughly 1.6× the rate the project's 3–8k-word target was implicitly calibrated against
for Latin-script lanes. Unit word counts here cluster at 2,000–4,200 words rather than pushing toward 8k
— all comfortably under the 58KB/unit byte cap, which is the binding constraint for this lane, not the
word count. Individual RVIO articles longer than 2,200 words were truncated at insertion with a
`[...article continues at source URL...]` marker (source URL preserved, nothing silently lost — a later
agent needing the full text can re-fetch it).

**Jurisdiction/actor flags** (`data/sources/ru/manifest.json`, per the §2 rule and the brief's explicit
Russia-specific instruction):
- `state_actor: true` on 32 of 35 units — the Russian/Soviet state is essentially always the centered
  actor in a national-history-heavy lane; the 3 exceptions are pure world-history units where Russia
  appears only as one belligerent/actor among many in a global framing (WWI's outbreak, interwar
  Europe's fascism, and the road to WWII through 1930s Nazi Germany specifically).
- `modern_russia: true` (2014+/Ukraine content, or explicit 1991–present Russian-Federation-era content
  the brief singled out) on 4 units: **`ru-crimea-donbas-svo-2012-present`** (the flagship — Crimea 2014,
  Donbas, and the "special military operation," told in RVIO's own geopolitical register),
  `ru-whp-post-cold-war-world-and-western-crisis` (whose own source paragraph is literally titled "the
  crisis of Western global dominance, 1990s–2023"), and both ИКС units (`ru-iks-concept-and-
  difficult-questions` and `ru-iks-section-ix-russian-federation-1991-2012`, since the difficult-questions
  list and Section IX both explicitly reach into the 1990s–2012 Russian Federation period the brief asked
  to be flagged).

**A jurisdiction-diversity note for the extraction stage** (not resolved in this sourcing pass, flagged
for whoever runs Tier-1): the project's default cheap-model providers (deepseek, kimi) are China-jurisdiction,
not Russia-jurisdiction — the §2 rule's literal trigger ("the provider's government is a party") doesn't
fire the way it did for the China or US lanes. But China and Russia are diplomatically aligned on several
of this lane's most sensitive threads (Ukraine, NATO, "Western hegemony" framing), so a China-jurisdiction
drafter's plausible bias direction on `modern_russia` units is a real methodological question, not a
solved one — worth a deliberate look (a second-jurisdiction dual-draft, the same tool the CN and US lanes
used) when those 4 units reach Tier-1, rather than assuming the rule doesn't apply just because the
provider isn't literally Russian.

## Decisions for the main loop

1. **resh.edu.ru is the single highest-value upgrade** if Russian-IP access (or a mirror/CDN) ever
   becomes available — a free, official, Ministry-run video-lesson layer, unreached in this pass purely
   for network-access reasons, not a licensing or authenticity problem.
2. **trojden.com is the second upgrade path**, gated on an authenticity proof (an official checksum
   catalog, or a physical/scanned copy) rather than an access problem — the content itself is already
   sitting there, section-matched to the real textbook.
3. No blocking questions for what's already sourced — the 35-unit RVIO-narrative + ИКС-standards lane is
   ready for Tier-1 extraction as sourced, with the jurisdiction-diversity note above worth a decision
   before the 4 `modern_russia` units run.

## Pass 2 (2026-07-22): the running-budget truncation bug, and a full refetch

**Diagnosis.** A targeted fetch of one flagged unit (the `chingishan-i-ego-imperiya` /
`natisk-s-vostoka` / `russkie-zemli-i-zolotaya-orda` paragraphs of `ru-rus-fragmentation-mongol-
conquest`, plus the Ivan III paragraph of `ru-rise-of-moscow-end-of-mongol-yoke` and the SVO
paragraph of `ru-crimea-donbas-svo-2012-present`) turned up real articles on all five "empty"
paragraphs — none were genuinely blank on the site. That result prompted a full sweep: every
`### §` paragraph section across all 33 history.ru-sourced narrative units was measured for a
body under the header. **86 of 146 sections (59%) were header-only** (a `### §` / `PARAGRAPH URL:`
line with no article text) across **32 of the 33** narrative units — only
`ru-brezhnev-foreign-policy-eve-of-reform` (2 paragraphs, both short) escaped untouched. Root
cause: the original 2026-07-21 pass applied a **running per-unit word/byte budget** (~4200
words / 58KB) across each unit's paragraphs in file order, but never resumed once that budget
was spent — a long early article silently consumed the rest of a unit's allowance, and every
paragraph after it in file order was left as a bare header with no error, marker, or note
surfaced anywhere. This is the same failure *shape* the lane's known_issues already record for
the SSR-payload paragraph-summary bug (content silently missing with nothing visibly wrong) —
this time the cause was a budget counter, not a JSON-parsing shortcut.

**The fetch.** All 86 empty paragraphs were re-fetched (paragraph landing page +
`?content=article`, plain HTTPS GET, browser User-Agent — identical method to the original pass),
every one of their Статьи-tab articles enumerated from the page's own rendered article list (not
the Nuxt SSR payload, to sidestep the cross-paragraph contamination class of bug entirely), and
every internal article fetched in full. This surfaced a real scale surprise: these 86 paragraphs
collectively carry **1,519 internal articles** — average ~17.7 per paragraph, far above the
handful the original budget had let through per unit, ranging from 3 (an ordinary paragraph) up
to **79** (`rossiyskaya-armiya-na-frontah-pervoy-mirovoy-voyny-2`, the WWI-frontline paragraph)
and **76** (`bitva-za-moskvu-i-blokada-leningrada`, the Battle of Moscow). Of 1,519 fetch attempts,
3 initially failed (2 hit the filesystem's 255-byte filename limit on very long transliterated
article slugs, fixed with a hashed-filename fallback; 1 was a transient TLS handshake timeout,
fixed with a retry) — **0 failures after retry, 1,519/1,519 articles fetched.**

**Genuinely site-empty paragraphs — confirmed by direct refetch, not inferred:** exactly **2** of
the 86, and both are the *same two* already on record in this document's known_issues as
external-link paragraphs — `predposylki-i-razrabotka-reform-v-rossii` and
`socialno-ekonomicheskie-reformy-p-a-stolypina` (both grade-9 `istoriya-rossii-xix-nachala-xx-vv`)
serve **zero** internal Статьи; their tab points only to историк.рф and hrono.ru. This pass
confirms that finding directly rather than by inference. **A new, smaller instance of the same
external-link pattern** turned up incidentally: `chingishan-i-ego-imperiya` lists 5 Статьи total,
2 of which are external (историк.рф's "Два завоевателя"; topwar.ru's "Великие полководцы.
Чингисхан") — left unfetched per the same established policy, while its 3 internal articles were
fetched normally. Every other one of the 86 previously-empty paragraphs had real, wholly-internal
content the running budget had simply never reached.

**The rebuild.** No per-article truncation and no running cross-paragraph budget this time —
every article is kept in full, however long, and files split instead of content being cut. This
produced **565 new companion units**, named `ru-supp-<original-unit-slug-minus-ru->-N.txt`
(N = 1, 2, … per original unit, only as many as needed to keep each file at or under the 58KB
cap), together totalling **2,177,197 words / 28,633,715 bytes (~27.3MB)** — against the original
35-unit lane's 120,313 words / ~1.6MB, this pass alone is roughly **18× the size of the entire
original sourcing pass**, all of it content history.ru already had and the original pass never
reached. Each supplement carries the same `UNIT` / `SOURCE BOOK` / `HOST` header as its parent
unit (with `(part N of M)` appended once M>1), and any paragraph whose articles span more than
one file repeats its `### §` header with a `(continued)` tag in each subsequent file, so no
individual file misrepresents a paragraph as emptier than it is. **49 of the 565 files (8.7%)
exceed 58KB** — every one of them holds exactly one article whose own length exceeds the cap
(the largest, a "Методические материалы" teaching-resource compilation on the liberation of
Europe, is 19,518 words / 260KB by itself) — kept whole rather than truncated, per this pass's
explicit no-truncation rule. All 565 are registered in `data/sources/ru/manifest.json`'s `units`
array with a `note` field pointing back to this diagnosis; `extraction_status.summary` and
`known_issues` were also updated with the full account, and the manifest's `state_actor_count`
(now 575/600) and `modern_russia_count` (now 28/600) were recomputed across all units.

**Standing implication for the lane and for the wider project:** a running cross-paragraph/
cross-unit word or byte budget is a fragile pattern for this kind of per-unit, many-paragraph
extraction — it fails *silently*, produces no error, and (as here) can hide the majority of a
lane's readily-available source content behind what looks like a normal, deliberately-scoped
unit file. Prefer a per-paragraph or per-file budget that either fails loudly or leaves an
explicit truncation marker, over a cumulative counter carried silently across a whole unit.
