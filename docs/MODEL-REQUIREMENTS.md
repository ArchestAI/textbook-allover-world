# Model Requirements — what level of intelligence each workflow step actually needs

> Written 2026-07-06, after 7 lanes (~930 verified events, 6 languages, 4 scripts).
> Grounded in the held-out eval (`llm-extraction.md`) and the operational history in
> `PLAYBOOK.md`. The governing principle:
>
> **Spend intelligence only where errors are undetectable by code.**
> Everything mechanically checkable is pushed down-tier; frontier attention is
> reserved for meaning, taste, and diagnosis.

## The tier ladder

| tier | what | in this project | cost profile |
|---|---|---|---|
| **T0** | no LLM — deterministic code | Tier-2 validator, `build_viz_data.py`, Wikidata API checks | free, instant, infinitely repeatable |
| **T1** | budget LLM | deepseek-v4-flash (workhorse), kimi-k2.6 (quality fallback) | ~$0.01–0.03 + ~30 s per chapter |
| **T2** | mid agentic model | Haiku/Sonnet-class subagents driving codified procedures | cheap; reliable when the playbook already covers the case |
| **T3** | frontier model | Opus/Fable-class, high effort | expensive; the scarce resource — deploy deliberately |

## Step-by-step evaluation

### A. Method capital (one-time; T3-heavy — this is where frontier pays)

| # | step | tier | why this tier — what breaks with less |
|---|---|---|---|
| 1 | Vision & standing principles | **Human** | The readme is the owner's words (never edited). "Divergence is data, not a bug" is a values choice no model should make. |
| 2 | Pipeline & posture design (3-tier split, facts-not-expression copyright stance, Q-id anchors) | **T3** | One design insight — "cheap models fail in mechanically detectable ways" — cut per-book cost ~10–100× vs. frontier-only extraction (~1.5M tokens/book series) while *raising* reliability. Wrong architecture here poisons everything downstream. |
| 3 | Validator evolution (new failure family → normalization rule + empirical threshold) | **T3 → T0** | Diagnosis is frontier work: "two different models fail the same quote → suspect the validator, not the models" (page-break shingle threshold 0.75; RTL artifact family; ligatures). Each diagnosis becomes free code forever — the project's ratchet. |
| 4 | Theme vocabulary growth (cluster unthemed events → name new spirits; ≥2-country promotion; backfill) | **T3** | Naming shared human spirits across cultures IS the intellectual product (44 unthemed events → 7 new keys). A weak model would flatten or stereotype; errors here corrupt the thesis itself. |
| 5 | Playbook / methodology distillation | **T3** | Compressing 7 lanes of experience into transferable method. Quality of this doc sets the tier every *future* step needs. |

### B. Per-country production (recurring; T1/T2-heavy by design)

| # | step | tier | why this tier — what breaks with less |
|---|---|---|---|
| 6 | Source discovery & lane architecture | **T2**, T3 for hard lanes | Tier-A countries (official portals in `sources.md`): procedural. Japan's four-layer free-source lane (NHK/Wayback + MEXT + publisher + Aozora) was genuine T3 invention; authenticity judgment ("is this the real national curriculum?") poisons the lane if wrong. |
| 7 | Acquisition & text extraction | **T2** | Curl resume-loops, pypdf/PyMuPDF, verify a body page. Escalate to T3 only when a *new* artifact family appears (RTL word-salad → switch libraries was T3 once; now it's a playbook rule). |
| 8 | Unit splitting (3–8k words, chapter boundaries) | **T2** | Light judgment (merge small / split huge); partially automated (`tr_units.py` DP). |
| 9 | Tier-1 event drafting (events, dates, quotes, summaries) | **T1** | Proven by held-out eval: cheap models match gold on events/dates/quotes (deepseek converges ≤4 retry rounds; kimi found the chapter's "emotional center" unaided). Safe ONLY inside the validator loop — without Tier-2, paraphrased quotes and invented keys leak through. |
| 10 | Tier-2 validation | **T0** | Pure code. The reason T1 is safe at all. Never an LLM job. |
| 11 | Tier-3 audit (themes, framing, valence, translation faithfulness, quote repair) | **T3 — non-negotiable** | Exactly where both cheap models fail, in opposite directions: deepseek injects outside knowledge & makes valence errors (tagged Ashoka's victory-remorse as `defeat-reckoning`); kimi under-tags. Cross-script verbatim quote repair (Iran) needs frontier copying reliability. This step defines product quality; ~10–20% of chapter cost. |
| 12 | Alignment & divergence registry (global keys, divergence-watch) | **T3** + T0 | "Same event? same spirit? both sides tagged?" is cross-corpus judgment. A false equivalence manufactures the exact misunderstanding the project exists to cure. Q-id existence is T0 (API), applicability is T3. |
| 13 | Consolidation & build | **T0 + T2** | Build script asserts ids/countries (T0); screenshot eyeballing, false-negative draft recovery, registry bookkeeping (T2). |

### C. Presentation

| # | step | tier | why |
|---|---|---|---|
| 14 | Viz implementation (features, filters, density) | **T2** | Codified frontend work once the design exists. |
| 15 | Viz design & editorial juxtaposition ("moved, easily"; one-event-N-tellings pages; quiz design) | **T3** | The success metric is emotional resonance with zero distortion — taste + restraint. A mediocre juxtaposition is merely dull; a manipulative one betrays the readme. |

## The economics (measured, not guessed)

- Frontier-only extraction: ~1.5M strong-model tokens per book series (the first India+Greece run).
- Tiered pipeline: cents per chapter (T1) + free gate (T0) + a thin T3 audit at ~10–20% of the old cost.
- **Frontier intelligence is capital expenditure; cheap tokens are operating expenditure.**
  Every T3 hour spent on steps 2–5 (design, validator rules, vocabulary, playbook)
  permanently lowers the tier required for steps 6–13. That conversion — recurring T3
  cost → one-time T3 investment → T0/T1 operations — is the project's entire economic
  engine, and the reason a solo effort can afford a 16-country corpus.

## Decision rule for any new step

1. Can code check the output? → write the check (T0), generate with **T1**.
2. Is it a codified procedure with known recovery paths? → **T2**.
3. Does it require judging meaning, naming a concept, taste, or diagnosing a novel
   failure? → **T3**, and afterwards ask: *what artifact (rule, script, playbook
   section) would make the next occurrence T2 or cheaper?*

When two different models fail the same way, suspect the harness before the models
(PLAYBOOK §6).
