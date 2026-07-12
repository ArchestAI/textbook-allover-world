# Open-Sourcing Assessment — how big is the job?

> **Progress 2026-07-10:** pass begun. Item 1 drafted (`LICENSE` MIT — swap to
> Apache-2.0 is a 1-file change if preferred — + `LICENSE-DATA.md` CC BY 4.0 with the
> quotes notice). Item 2 done mechanically (`scripts/check_quote_compliance.py`; 22
> missing source-URLs found & fixed; 105 quote-length flags classified for a policy
> decision — see the session report). Item 3 done 2026-07-11: `CONTRIBUTING.md` drafted
> and `docs/METHODOLOGY.md` written (PLAYBOOK de-personalized, leak-checked; session
> diary preserved in `docs/WAR-STORIES.md` — private side). Item 4 drafted at
> `docs/README-public-draft.md` (blocked on the readme.md→VISION.md rename decision —
> APFS case-insensitivity). Item 5 researched for all 9 lanes → `docs/RIGHTS.md`.
> Item 6 done (content secret-scan clean; `news/` untracked; `notes.txt` prune-or-keep
> decision open). Items 7–8 not started.
>
> Written 2026-07-06, at repo initialization. Verdict up front:
>
> **The workload is moderate — NOT large. Roughly 2–4 focused sessions.**
>
> Reason: the two things that usually make open-sourcing painful were designed out on
> day 1 — (a) copyright posture (facts + ≤2-sentence cited quotes, link-don't-host,
> never redistribute scans; `prior-art.md` §4) and (b) secret hygiene (keys in a
> gitignored file, env-only in scripts). The repo was **born clean** (2026-07-06 init
> excludes all source texts and keys), so no git-history rewrite will ever be needed.

## Work items

Size key: **S** = ≤ half a session · **M** = 1–2 sessions.

| # | task | size | notes |
|---|---|---|---|
| 1 | Licensing | **S** | Code: MIT or Apache-2.0. Data: CC BY 4.0 (the facts layer is uncopyrightable per Feist; the license covers curation/compilation). Explicit notice: quotes remain © their publishers, used under quotation right with full citation. |
| 2 | Quote-compliance sweep | **S–M** | Script (T0): flag any quote > 2 sentences or > length threshold across ~930 events + drafts; verify every event has source title/URL citation. Spot-audit outliers. The rule existed from day 1, so violations should be rare. |
| 3 | De-personalize the docs | **M** | The single biggest item. `PLAYBOOK.md` → public `METHODOLOGY.md` (strip key-file names, local paths, personal purchase notes; keep the method and empirics). Write `CONTRIBUTING.md`: how to add a country; which steps need which model tier (`MODEL-REQUIREMENTS.md` is the source); "drafts PRs welcome, maintainers run Tier-3 audit". |
| 4 | Public README | **S–M** | Vision manifesto = `readme.md` verbatim (never edited — its voice is the point). Add: what the dataset is, schema overview, demo screenshot/link, quickstart (`build_viz_data.py`, open `viz/index.html`). |
| 5 | Per-source rights pass | **M** | The one real diligence item. For each of 7 manifests, record the source's license/terms: NCERT (openly downloadable), MEB, Greek IEP/Kallipos, Mexico Telebachillerato, Iran chap.sch.ir, NHK+Wayback (quotes posture), Aozora (public domain). Remember: "state-published = public domain" is US-only and does NOT generalize. Framework already exists (license metadata is a planned per-source field). |
| 6 | Publish-time hygiene | **S** | gitleaks/trufflehog over history (trivial — born clean), final `git ls-files` sweep, prune `news/` experiment or promote it to a documented component. |
| 7 | Demo hosting | **S** | GitHub Pages serves `viz/` as-is (already file://-safe, no backend). Optional: CI job to rebuild `data.js` on data changes. |
| 8 | Community scaffolding | **S** | Issue templates ("propose a country lane", "report an extraction error — must cite the textbook"); corrections policy: *we record what is taught, not what is true* — disputes about history itself are out of scope by design. |
| 9 | Later / optional | — | TEI export for GEI-community interop (M) · Zenodo DOI for dataset citation (S) · dual history+literature paper for a DH/NLP venue (L, separate effort). |

## What does NOT need doing (already paid for)

- **No history rewrite** — sources/keys were never committed (gitignore hardened before init).
- **No takedown risk from hosting scans** — never hosted; manifests + URLs are the record.
- **No schema redesign** — citation, license-metadata, and status fields were first-class from the start.
- **No re-extraction** — the corpus ships as-is; `status` badges (sample/extracted/verified) already communicate confidence honestly.

## Residual risks (and their closers)

1. **Quote length/citation drift** in ~930 events → closed by item 2 (mechanical sweep).
2. **Per-source terms variance** (some ministries restrict reuse beyond facts) → closed by
   item 5; worst case for any single source: keep its events (facts), shorten/drop its
   quotes — the schema survives that gracefully.
3. **Contributor quality** without frontier-model access → closed by item 3's contribution
   model: anyone can run T1 drafting (any OpenAI-compatible key); Tier-3 verification
   stays with maintainers. The status ladder already encodes this.

## Bottom line

| | |
|---|---|
| Total effort | **2–4 focused sessions** (items 1–8) |
| Hard blocker count | **0** |
| Biggest item | de-personalizing PLAYBOOK → METHODOLOGY + CONTRIBUTING (M) |
| Biggest risk | per-source rights variance — mitigated by the facts-layer posture, closeable per-source |

The project was architected to be publishable; open-sourcing is a documentation-and-
diligence pass, not an engineering effort.
