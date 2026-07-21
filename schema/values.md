# Shared Values — controlled stance vocabulary (v2.1, 2026-07-21)

The moral-valence axis of the mining layer (`docs/MINING.md` §2.3): what each telling
**upholds** (virtues) and **condemns** (vices). Derived bottom-up by a 9-lane discovery
pass (30-event stratified sample per lane, 92 raw candidates) and consolidated to the
smallest common denominator: a key enters only when the stance is evidenced in **≥3
lanes**, or **≥2 lanes when it is the direct vice-mirror of an included virtue**.
Synonyms were merged; the merge map is recorded below for provenance.

Where a key name matches `schema/themes.md`, the *concept* is the same — themes record
the narrative spirit the textbook attaches; values record the moral valence the telling
carries. The shared name is deliberate (lets the viz cross-link them).

## Virtues (tag in `upholds`)

| key | the telling admires… | discovery evidence (lanes) |
|---|---|---|
| `self-sacrifice` | giving life, safety, or comfort for country, cause, or others; the martyr's death as consecration | 8: CN IN MX EG GR TR ET IR |
| `liberation` | a people's own struggle to end foreign rule, bondage, or colonial domination | 7: CN ET IN MX IR TR GR |
| `national-unity` | fragments made one; a people acting as one; healing division into a shared community | 6: CN ET GR IN IR TR |
| `justice-cry` | struggles that win rights, dignity, or equality for the exploited, excluded, or discriminated-against | 6: CN ET IN MX IR JP |
| `popular-sovereignty` | power answering to the people; representative control over governance and finances | 6: ET IN EG GR IR TR |
| `tolerance` | rulers and societies respecting the faith, property, and customs of the different | 6: ET EG GR IR TR JP |
| `knowledge-quest` | the pursuit, invention, and spread of learning; reason and evidence over dogma | 5: CN GR IR TR IN |
| `just-rule` | law and fairness set above the ruler; governing with restraint and care for subjects | 4: CN GR IR JP |
| `integrity` | refusing ill-gotten wealth, gifts, or unearned status; truthfulness in office and in life | 4: EG GR IR ET |
| `women-rising` | women who lead, fight, trade, or learn — named with pride | 4: ET IN EG IR |
| `one-earth` | peace sought among nations; diplomacy over conquest; responsibility for shared human welfare | 4: CN MX EG JP |
| `reform` | deliberate, difficult self-remaking to modernize or strengthen | 3: CN ET TR |
| `openness` | reaching outward — trade, travel, exchange between civilizations — as strength, not contamination | 3: CN IN GR |
| `builders` | concrete material and technological achievement as a people's pride | 3: CN ET IR |
| `mercy` | the powerful sparing and caring for the weak; sympathy for the defeated, even the enemy | 3: EG TR GR |
| `resource-sovereignty` | a people's ownership of its own resources; nationalization as reclaiming what was taken | 4: EG IR MX US *(v2)* |
| `cultural-pride` | a people's love of its own language, art, and heritage — cultural identity held up as treasure | 4: CN GR IR MX *(v2)* |
| `critical-eye` | questioning sources, official narratives, and one's own past; history as critical method *(name shared with themes.md by design)* | 4: IN TR JP US *(v2)* |
| `generosity` | giving wealth away — charity, philanthropy, endowment honored as virtue | 3: IN JP US *(v2)* |
| `endurance` | surviving catastrophe or hardship with spirit intact; steadfastness through the long night | 4: MX EG GR SG *(v2.1)* |

## Vices (tag in `condemns`)

| key | the telling condemns… | discovery evidence (lanes) |
|---|---|---|
| `foreign-domination` | conquest, subjugation, imperial or economic exploitation of one people by another | 8: CN ET IN EG IR TR MX JP |
| `tyranny` | unchecked one-person or one-faction rule; power seized, hoarded, or abused behind a facade | 8: ET MX EG GR IR TR CN JP |
| `disunity` | internal division — factionalism, sectarianism, fratricide — destroying what a people built | 7: ET EG GR IR MX TR IN |
| `oppression` | systemic subjugation of a class or people: slavery, caste, worker exploitation, dispossession | 6: CN GR IN ET EG JP |
| `atrocity` | mass violence against civilians and captives; deliberate destruction of cities and heritage | 4: ET IN GR TR |
| `persecution` | targeting, expelling, or forcing conformity on people for their faith or ethnicity | 4: GR TR IR MX |
| `betrayal` | broken pacts and trusts; elites serving a foreign power against their own nation | 3: EG TR MX |
| `stagnation` | rigid dogma, decadence, or moral decay that leaves a people weak before the world | 3: CN TR EG |
| `corruption` | public office exploited for private gain *(mirror of `integrity`)* | 2: JP TR |
| `suppression-of-knowledge` | silencing scholars, burning libraries, punishing thought *(mirror of `knowledge-quest`)* | 2: EG IR |
| `hypocrisy` | professing ideals while practicing their opposite; liberty espoused, liberty denied | 4: MX GR IN US *(v2)* |

## Usage rules (for taggers)

1. **Judge only the record** (summary_as_taught, quote, framing_notes) — never outside
   knowledge of the event. The stance must be the telling's, not yours.
2. **Empty is normal.** A morally flat record (administrative, purely descriptive)
   carries no stance. Empty arrays > forced tags. Most events carry 0-3 keys total.
3. A stance needs a *signal in the text*: admiring or condemning language, a consecrating
   quote, framing notes that say what is stressed. Mere occurrence of (say) a war is not
   a condemnation of it.
4. Valence is fixed per key: virtues only in `upholds`, vices only in `condemns`.
5. `advocates` (free text, one sentence): what the chapter wants the student to walk away
   believing — only when the record makes it legible; otherwise omit.

## Growth protocol (mirrors themes.md)

Static within a tagging run (the validator hard-rejects unknown keys); grows between runs
by evidence. Taggers put unlisted stances in `values_proposed` (free-form); promotion
requires ≥3 lanes (or ≥2 for a mirror). Never rename or repurpose a key.

**Watchlist** (below threshold; v1 entries promoted 2026-07-19 are gone from this list —
critical-eye, hypocrisy, resource-sovereignty, cultural-pride, generosity):
non-violence (IN) ·
misrule/hubris/capitulation — failed leadership (TR MX EG) · ethnic-fusion (CN) ·
state-building (TR, +IR 2026-07-19) · divine-justice (EG ×2) · friendship (JP ×2) ·
reconciliation (MX) · sacred-land (IN ×2, name shared with themes) ·
national-continuity/national-rejuvenation/shared-humanity (CN) · financial-hubris (FR) ·
unfulfilled-promise (IN) · capital-punishment-rejected (FR) · anti-gay-stigma (FR) ·
national-sovereignty (FR) · cultural-resilience (GR).

## Merge map (provenance, discovery → v1 keys)

self-sacrifice ← sacrifice(ET) + martyrdom(IR TR) · liberation ← liberty(GR) +
emancipation(MX) · national-unity ← unification(IN IR TR) · justice-cry ←
equality(JP) + egalitarianism(IN) · tolerance ← pluralism(JP) · knowledge-quest ←
rationalism(IN) + ingenuity(GR) · just-rule ← rule-of-law(CN GR) + benevolent-
governance(JP) · integrity ← incorruptibility(EG GR) + honesty(IR) + refusing-gold(ET) ·
one-earth ← peace-seeking(JP) · openness ← cross-cultural-exchange(CN) +
cultural-openness(GR) · builders ← civilizational-achievement(IR) · mercy ←
protection-of-the-weak(EG TR) + compassion(GR) · foreign-domination ←
foreign-exploitation(6 lanes) + imperialism(JP) + aggression(ET JP) · tyranny ←
power-hunger(6 lanes) + authoritarianism(JP) + coercion(CN) · disunity ←
factionalism(GR) + internal-discord(IR) + fratricidal-conflict(MX) + sectarianism(TR) +
sectarian-incitement(IN) + national-fragmentation(IN) + separatism(TR) · oppression ←
exploitation(GR) + caste-oppression(IN) + slavery(ET) + exclusion(EG) + dispossession(JP
EG) + inequality(IR) · atrocity ← war-atrocity(GR TR) · persecution ←
ethnic-persecution(MX) + religious-persecution(IR) · betrayal ← treason(MX) ·
stagnation ← rigid-dogmatism(CN) + decadence(TR) + moral-decline(EG) ·
suppression-of-knowledge ← cultural-destruction(IR).
