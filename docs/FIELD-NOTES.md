# Field Notes — the hard parts, the surprises, the things to watch

> The findings ledger. `PLAYBOOK.md` says *how to run the project*; this file records
> *what we learned the hard way* — war stories, surprises, risk classes. Operational
> fixes live in the playbook; each entry here is the **insight + pointer**, so the
> lesson survives even when the fix is skimmed.
>
> **Append protocol:** whenever a session surfaces a hard-won lesson, a surprising
> finding, or a new risk class → append a dated entry to the right section:
> *what happened → what it means → where the fix/rule lives.* One entry per finding.
> Never delete; supersede with a note. (Checklist hook: PLAYBOOK §4.)

## Provider behavior

- **2026-06 · kimi content-filtered a WWII unit.** Refused outright — once, in ~150+
  units across 7 countries. The insight is the *shape* of the failure: refusals are
  **loud** (no output, instantly re-routed to deepseek); the dangerous version would be
  **silent event-selection bias** — a drafter quietly not surfacing a paragraph its home
  jurisdiction dislikes. Rule: out-of-jurisdiction drafting for such chapters;
  dual-extract + coverage-diff for the China lane (PLAYBOOK §2). The project's thesis
  applies to its own tools: *every teller curates; check against the source; omissions
  are data.*
- **2026-06-12 · kimi was right nine rounds straight.** It insisted on quoting the
  chapter's namesake passage; the validator kept rejecting it. The bug was ours — the
  quote spans a PDF page break interrupted by running headers. Now codified: **when two
  different models fail the same quote, suspect the validator, not the models**
  (PLAYBOOK §6). Full story: `notes.txt`.
- **2026-06-12 · cheap models fail in opposite directions.** deepseek: paraphrases under
  pressure + valence errors — it tagged Ashoka's remorse over *his own victory* as
  `defeat-reckoning`, the single best argument for Tier-3 owning themes. kimi:
  conservatively under-tags (a *safe* failure) but is 10× slower. Division of labor
  proven by held-out eval (`llm-extraction.md`). Also learned: our first eval was
  accidentally an answer-key test (gold exemplar in the prompt WAS the eval chapter) —
  **always hold out.**

## The validator (Tier 2)

- **Empirical thresholds beat designed ones.** Shingle-coverage 0.75 was *measured*, not
  chosen: genuine page-break quotes score 0.79–0.81, paraphrase 0.00, stitched distant
  sentences 0.70. When a threshold must exist, derive it from real positives and real
  negatives (PLAYBOOK §6).
- **2026-07-02 · RTL is a whole artifact family, not a bug.** pypdf silently scrambles
  Persian word order (word-salad no normalizer can fix → use PyMuPDF); legacy fonts
  corrupt *some pages only* (inverted lam-alef: تحوالت for تحولات — measure per unit via
  Arabic-yeh ratio); kashida/diacritics/ZWNJ need stripping; poetry hemistichs quote as
  " / "-joined segments. Meta-lesson: **eyeball a body page before trusting any "text
  layer OK" check** (PLAYBOOK §6).
- **Escalation economics (Iran).** After ~5 failed cheap rounds on a hard script, stop
  paying for retries: promote drafts with known-issues notes and give Tier-3 explicit
  QUOTE-REPAIR duty. Frontier verbatim copying is reliable across scripts; the drafting
  work is already paid for, so the tier split still holds (PLAYBOOK §6).

## Ops & harness

- **Downloads lie.** EBA (Turkey) and elearn.moe.gov.et (Ethiopia) silently truncate
  large files — resume with `curl -C -` loops and verify with `file`/pypdf parse before
  trusting any PDF (PLAYBOOK §6).
- **Buffered output reads empty mid-run.** A background command's tail can look empty
  while it's fine — wait for the completion notification; don't diagnose from silence.
- **Workflow args may arrive as a JSON string,** not an object — parse defensively.
- **Subagents can hit the daily session-token limit.** The main loop can finish their
  audits inline (how Turkey's last 2 units landed).
- **2026-07-06 · the near-leak on git day one.** Project lived 3.5 weeks with no git at
  all; when initializing, a stray `keeees.ke copy` (macOS duplicate of the API-key file)
  would have sailed past the exact-match ignore and been committed. Rules: glob-ignore
  secrets (`keeees.ke*`), audit `git ls-files` for keys/bulk/copyright BEFORE the first
  commit. Payoff: a **born-clean history** means open-sourcing never needs a rewrite
  (`OPEN-SOURCING.md`).
- **2026-07-06 · a lane can be verified yet invisible.** Iran had 72 verified events on
  disk but was never registered in `countries.json`, never built into the viz —
  "extraction finished" ≠ "lane landed." The §4 consolidation checklist is the landing
  gear; run **all** of it, every time.

## Data & meaning

- **Omissions are data — at every layer.** NCERT's rationalisation deleted whole
  chapters → recorded in the manifest, never silently dropped. The same principle now
  covers extractor models (selection bias) and, later, museum captions. What's missing
  tells as much as what's there.
- **The theme vocabulary grows by evidence, never by invention.** 20 pre-data guesses;
  +7 keys only after 44 unthemed events *clustered* (`knowledge-quest`, `art-soul`,
  `uprooted`, `never-again`, `one-earth`, `critical-eye`, `common-life`); promotion
  needs ≥2 countries; backfill after; never rename a key (PLAYBOOK §7).
- **The atomic-bombings thread is the proof-of-concept.** Five countries at five
  distances, Japan at the center — the first complete "one event, N tellings" object,
  and the clearest instance of the success metric: *moved, easily*, with zero editorial
  thumb on the scale.
- **Frontier intelligence is capex; cheap tokens are opex** (`MODEL-REQUIREMENTS.md`).
  Every T3 diagnosis becomes free T0 code forever; that one-way conversion is why a
  solo project can afford a 16-country corpus.
