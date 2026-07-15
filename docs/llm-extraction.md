# Budget-LLM Extraction — driving cheap models (DeepSeek / Kimi) for the bulk work

> Why: Claude-grade agents produced excellent extractions (see workflow run
> wf_0dad2d9a-b0d: 12 chapters + Greece, all verified) but at real cost
> (~1.5M tokens for one book series). The corpus is dozens of books × many
> countries. Solution: a tiered pipeline where a cheap model drafts and
> deterministic code + a strong model audit.

## The architecture (3 tiers)

```
TIER 1 — cheap LLM (deepseek-chat / kimi)         drafts 3-6 events per chapter
TIER 2 — deterministic validator (no LLM, free)    rejects what can be checked by code
TIER 3 — strong model (Claude)                     audits semantics, upgrades to 'verified'
```

The key insight: the failure mode of weak models is *confident fabrication* —
and most fabrications here are mechanically detectable:

| rule | checked by code? |
|---|---|
| quote appears VERBATIM in the chapter text | ✅ string match (whitespace-tolerant) |
| themes only from schema/themes.md | ✅ set membership |
| global_key exists in registry / no invented keys | ✅ set membership |
| id format, uniqueness across corpus | ✅ regex + set |
| date.start integer, schema required fields, emphasis 1-5 | ✅ |
| summary actually reflects the chapter (not model's outside knowledge) | ❌ → Tier 3 |
| framing_notes neutral and insightful | ❌ → Tier 3 |
| themes attached only where the textbook attaches the spirit | ❌ → Tier 3 |

Validation failures are fed back to the cheap model verbatim (up to 2 retry
rounds). What survives is structurally sound; Tier 3 only judges meaning —
a much smaller job than extraction (Claude reads the draft + skims the source,
instead of doing the whole extraction).

## The driver: `scripts/extract_llm.py`

- Works with any OpenAI-compatible API. Built-in: `--provider deepseek`
  (api.deepseek.com, deepseek-chat) and `--provider kimi` (api.moonshot.ai);
  `--provider custom` + `LLM_BASE_URL`/`LLM_MODEL`/`LLM_API_KEY` for anything else.
  Override model with `--model` (e.g. deepseek-reasoner, kimi-k2-*).
- Keys via env: `DEEPSEEK_API_KEY` / `MOONSHOT_API_KEY`. Never stored in the repo.
- Prompt = condensed rules + full themes vocabulary + the gold exemplar
  (data/extracted/in/lehs1-ch1.json) + full chapter text; `response_format: json_object`.
- Output: `data/extracted/<cc>/<chapter>.llm-<provider>.json` with an `extractor`
  block recording provider/model/attempts/token usage — **drafts are labelled as
  drafts** and never count as verified.
- `--validate-only <json> --pdf <pdf>`: run the Tier-2 validator on any existing
  file (smoke-tested: the gold file passes with 0 problems).
- `--eval`: runs the model on lehs101 (whose gold answer exists) into `data/eval/`
  for side-by-side comparison.

## Test protocol (when API keys arrive)

1. `python3 scripts/extract_llm.py --provider deepseek --eval` (and same for kimi)
2. Score each model:
   - **Mechanical pass rate**: problems at round 0, rounds needed to pass (target: pass by round 2)
   - **Quote quality**: did it pick striking quotes or boilerplate?
   - **Semantic audit vs gold** (Claude judges): events chosen (coverage of the
     chapter's real emphases), summary grounding, framing-note insight, theme discipline
   - **Cost + latency** per chapter (the `extractor.attempts` block records usage)
3. Decide split: if a model passes mechanically but audits weak on framing_notes,
   have the cheap model do events/dates/quotes only and let Tier 3 write framing notes.
4. Re-test on a non-English chapter (Greek HTML, then Persian/Arabic PDFs) before
   trusting it beyond English sources.

## Cost sketch

A chapter ≈ 25k input + 3k output tokens. DeepSeek/Kimi class pricing makes a
whole book series ≈ cents-to-a-few-dollars; the same series at strong-model agent
prices is orders of magnitude more. Tier 3 audit ≈ 10-20% of original cost.
Net: strong model spends only where judgment lives.

## Eval results (2026-06-12, held-out test on lehs102 "Kings, Farmers and Towns")

The fair test: extract a chapter whose verified gold exists but is NOT in the prompt.
(First eval on lehs101 was contaminated — the gold exemplar in the prompt IS that
chapter's answer key. Both models aced it; ignore.)

| | deepseek-v4-flash | kimi-k2.6 |
|---|---|---|
| rounds to pass validator | 4 (retries=4 needed) | 1-2 after validator fixes* |
| latency / round | ~30 s | 3.5–7 min (reasoning model) |
| tokens / round | ~22k | ~34k |
| quote discipline | paraphrases under pressure; converges with retry feedback | excellent — its "failures" were validator bugs |
| event selection | good (5/6 of gold, got the emotional peak) | excellent (full gold structure, explicitly identified the emotional peak) |
| date precision | good | excellent (regnal years, narrow ranges) |
| framing notes | serviceable; occasionally injects outside knowledge ("postcolonial historiography") | near-gold ("the decipherer is as central as the king") |
| theme tagging | valence errors (defeat-reckoning for Asoka's victory remorse) | conservatively under-tags (safe failure mode) |

\* Kimi exposed three validator/harness bugs that are now fixed and regression-checked:
unicode punctuation (curly quotes / en-dashes) in `_norm`; quotes spanning page breaks
(running headers/captions interrupt the text layer → now shingle-coverage matching,
threshold 0.75: measured 0.79–0.81 for genuine page-break quotes, 0.00 paraphrase,
0.70 stitched-sentences control); reasoning models need 32k output budget + 20-min
socket timeout + markdown-fence stripping even in JSON mode.

**Recommendation:** DeepSeek v4-flash is the bulk workhorse (`--retries 4`): ~10×
faster, cheapest, converges reliably. Kimi-k2.6 is the quality option — use it for
chapters where DeepSeek's draft audits poorly, for non-English sources (test pending),
or as a second independent extractor when we want cross-model agreement. Tier 3
(Claude) owns themes + framing-note audit for BOTH: that's where each model is
weakest, in opposite directions.

API quirks learned (codified in the script): kimi-k2.6 rejects any temperature ≠ 1;
k2.6 fences JSON even with response_format; reasoning eats max_tokens; the .ai vs .cn
Moonshot endpoints take different keys; DeepSeek prompt-caching makes retry rounds
nearly free on input.

## Eval addendum (2026-07-15): minimax-m3 on the same held-out lehs102

Third provider wired: `--provider minimax` = MiniMax M3 behind the user's CLIProxyAPI
JP relay (flat-rate MiniMax coding plan → marginal cost ≈ 0; see ~/cc/fand/API_USAGE.md).
Same held-out test, run against the 2026-07-15 STRICTER validator (T0-aligned
350-char/2-sentence quote caps + precision/subject enums — deepseek/kimi baselines
predate these gates).

| | minimax-m3 |
|---|---|
| rounds to pass validator | **1 (round 0, zero problems)** |
| latency / round | ~4 min (reasoning model) |
| tokens / round | ~43k |
| quote discipline | excellent — chose the chapter's most human line (Kalinga casualties) one-shot |
| event selection | 5/6 of gold + 1 legitimate extra (Samudragupta prashasti, the source-criticism lesson); missed gold's standalone "Mauryan Empire weighed" historiographic event |
| framing notes | near-kimi ("a chapter about ancient India begins in 1838 with a colonial officer's discovery"); no outside-knowledge injection |
| theme tagging | mild over-tagging (opposite of kimi's under-tagging); used themes_proposed correctly |

Quirks (codified in the script): embeds `<think>...</think>` INSIDE message content —
run_extraction strips it before JSON parse; needs 32k max_tokens (thinking spends
first); temperature pinned 1. Jurisdiction: **CN (Shanghai) — same class as deepseek**,
so it contributes nothing to the §2 jurisdiction-diversity rule; flagged units still
need a non-CN drafter (haiku).

**Updated recommendation:** minimax-m3 is kimi-class quality at ~2× kimi's speed and
~zero marginal cost — it replaces the suspended kimi as the quality option, and can
take bulk Tier-1 work alongside deepseek (deepseek stays the latency workhorse:
30s vs 4min per round).

**French outcome (same day, full lane):** quality held in French (probe fr-h1-01: all
three Points de passage incl. Madame Roland, correct valence on 1812; ht-11 audited
with zero fabrications) — but reasoning inflated ~30%, hitting the 32k cap exactly
(round-0 truncated mid-`<think>`) with 5–20 min rounds. Fixes: max_tokens 40k, fleet
share rebalanced to 11/33 units, cross-provider fallback both directions (minimax
rescued fr-h1-06 after deepseek burned 5 rounds; deepseek rescued fr-ht-02; both
failed fr-h1-07 → Tier-3 quote-repair). Verdict stands: bulk-capable in any language
tested, budget latency for it.

## Status

- [x] Driver + validator implemented and battle-tested on real API runs
- [x] Eval complete: both providers pass the held-out test; drafts in `data/eval/`
- [ ] Next: Claude-audit pass on the two lehs102 drafts to calibrate the Tier-3 prompt,
      then wire into a Workflow (Bash cheap-extract → Claude audit per file) for the
      next country (Greece: 3 state textbooks, or Turkey/Ethiopia from tier A)
- [ ] Test both models on a Greek-language chapter before trusting beyond English
