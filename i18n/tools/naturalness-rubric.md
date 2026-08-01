# Translation naturalness rubric

The bar: a native reader must never suspect the text was translated. It should read
as if a bilingual historian-essayist wrote it directly in the target language —
professional yet humane.

Score each sampled passage 1–5:

- **5 — Native.** Rhythm, idiom, and information order are fully natural; a reader
  would assume original authorship. Proper nouns in the standard target-language forms.
- **4 — Fluent.** Reads smoothly; at most one slightly bookish phrase per paragraph.
- **3 — Competent but foreign.** Grammatical, yet source-language sentence order or
  calqued idioms show through ("translationese"); register drifts stiff.
- **2 — Stilted.** Word-for-word feel, awkward collocations, mechanical connectives.
- **1 — Broken.** Errors of grammar or meaning; unusable.

Automatic deductions (−1 each, applied after the base score):
- Meaning added, dropped, or shifted vs the English source.
- Numbers, dates, or names altered.
- Register mismatch: casual/chatty, or bureaucratically frozen, where the source is
  a warm expository voice.
- Untranslated English left behind (outside proper nouns that legitimately stay).

Acceptance: a batch passes if sampled passages average ≥ 4 and nothing scores ≤ 2.
