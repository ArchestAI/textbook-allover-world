# Tier-3 Audit Brief — US lane, world-history extension (OpenStax World History Vol. 1 & 2)

Everything in `AUDIT-BRIEF.md` (same directory) applies — read it first: judge meaning,
themes only where the textbook attaches the spirit, framing_notes descriptive, quotes
verbatim ≤2 sentences ≤350 chars with printed page, ids `us-<slug>` collision-checked,
promote to `data/extracted/us/<unit>.json` with `status:"verified"` and 0 validator
problems, delete your unit's drafts, append to `CONSOLIDATION-LEDGER.md`.

This brief adds what is DIFFERENT for the world-history units.

## 1. Draft situations — check which applies to each of your units

The cheap provider died mid-run (402), so units arrive in four states:

- **(a) deepseek + dual** — both `<unit>.json` and `<unit>.dual.json` exist → full
  dual-jurisdiction diff duty per AUDIT-BRIEF.md (diff coverage by passage, restore
  textbook-weighted misses, merge best-of-both into ONE promoted file).
- **(b) dual-only** — only `<unit>.dual.json` (flagged unit, deepseek never ran) →
  promote from the single draft, BUT ledger line must record: `single-jurisdiction
  (US-only) — CN cross-draft pending deepseek recharge`. Audit extra-carefully for
  selection bias: check drafted events against the chapter's own section headings and
  stated objectives; restore any section-weighted omission yourself.
- **(c) deepseek-only** — only `<unit>.json` (unflagged, drafted before the 402) →
  standard audit.
- **(d) haiku-primary** — `<unit>.json` written by a gap-draft agent (unflagged) →
  standard audit; these drafts tend to be schema-clean but check quotes verbatim with
  extra care and check selection against section headings (same drafter-attention risk
  as any single draft).

## 2. Framing discipline — the drafters editorialized; you must not

Several drafters returned broad interpretive theses ("the textbook frames non-Western
societies as agency-bereft", "reluctantly imperial"). Do not import these into
`framing_notes`. Every framing_note must be anchored in what THIS passage stresses,
softens, omits, or uniquely words — quotable evidence, not thesis. Where a drafter's
note editorializes, rewrite it descriptive or delete it.

## 3. Intra-lane duplicates across the three US books — reconcile, don't merge

The US lane now has three books (national history + WH vol 1 + vol 2). Some real events
are taught in more than one book (1453 in wh1-17 and wh2-04; Zheng He in wh1-17 and
wh2-02; Spanish-American War in us-hist-22 and wh2-09; Columbus/conquest in us-hist-02
and wh2-05). Rule: **separate books = separate tellings = separate events are allowed**,
tagged to the same `global_key`, with distinct ids and framing_notes that cross-reference
the sibling (`also taught in <book> as <id>`). But WITHIN one book/unit-pair, a
duplicated passage is redundancy — keep the fuller one (the Nat-Turner precedent).

## 4. Alignment — this extension is the corpus's biggest key harvest

Registered keys likely genuinely applicable (verify SAME event, not same era, in
`data/global-events.json` — ids exact): `fall-of-constantinople`, the Mongol-invasions
key, `silk-road`, `crusades`, `greco-persian-wars` (check exact id), `alexander-conquests`,
`chaldiran-1514`, `conquest-of-mexico`, `columbian-exchange`, `american-revolution`,
`mexican-american-war` era partners, `spanish-american-war-1898`, `boxer-rebellion-1900`,
`meiji-restoration`, `xinhai-1911`, `wwi`, `wwii`, `atomic-bombings`, `korean-war`,
`cold-war`, `bandung-non-aligned`, `iran-hostage-crisis-1979`, `industrial-revolution`,
the French-Revolution key, the Protestant-Reformation key, `zheng-he-voyages` if the
registry now carries it (check — it was a candidate), `conquest-of-mecca`,
`constitution-of-medina`, `saqifa-632`-class keys, the fall-of-western-rome key,
`ancient-egypt-civilization`, `harappan-civilisation`, `code-of-hammurabi`.

Candidate NEW keys — ledger them with the exact event ids on each side, do NOT mint:
`russian-revolution` (CN + MX + US now all teach it), `battle-of-manzikert-1071`
(tr-malazgirt-battle + the US wh1-13 event), `battle-of-adwa-1896` (ET lane pair),
`balfour-declaration-1917` (candidate since the Egypt lane), `communist-manifesto`/Marx
(CN pair), `opium-wars` (CN lane's unequal-treaty era), `haitian-revolution`,
`stalingrad`/eastern-front, `armenian-genocide-1915`, `protestant-reformation` partners
if the key lacks them.

## 5. The gaze — this is the point of the extension

These units are the US classroom teaching OTHER countries' pasts. Where the same event
is taught from inside by another lane (IR: Cyrus, Baghdad 1258, Chaldiran; TR: Manzikert,
1453, Suleiman, millet/devshirme; CN: Opium Wars, Boxer, Talas, Yuan/Ming; JP: sakoku,
Meiji, kamikaze storms; MX: conquest, Hidalgo; ET: Adwa, Aksum; EG: Mamluks, Suez,
Camp David; GR: Marathon, Alexander; IN: Ashoka, Gupta, 1857), add divergence-watch
cross-references by event id where you can find the sibling quickly (grep the lane), and
note what the US telling includes/omits versus the inside telling — descriptively.
The Opium-War units matter most: China's lane treats the era as its central wound; note
precisely what the US book's framing does and does not carry.
