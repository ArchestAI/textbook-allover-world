#!/usr/bin/env python3
"""Quote-compliance sweep (T0, no LLM) — OPEN-SOURCING.md item 2.

The project's copyright posture (docs/prior-art.md §4): we publish extracted facts +
short cited quotes (≤2 sentences) + links, never scans. This script mechanically
verifies that posture across the whole corpus:

  1. every event carries a citation: source.title and source.url non-empty;
  2. every quote (event.quote.text) is ≤2 sentences and under a hard length ceiling.

Sentence counting is script-aware (the CJK lesson, FIELD-NOTES 2026-07-07: never
assume whitespace/Latin conventions): terminators cover Latin/Greek/Cyrillic (. ! ?),
Arabic/Persian (؟ ۔ ٫), Devanagari (। ॥), CJK (。 ！ ？), Amharic (። ፧). Explicit
omission markers ([...] / …) separate verbatim segments and do not count as sentence
ends. Runs of terminators (e.g. ?!) count once. A trailing terminator is normal.

Report-only: prints per-event flags + a summary. Exit 1 only on citation failures
(hard rule); quote-length flags are for eyeball review — trimming a real quote is a
Tier-3 judgment, not a mechanical edit.
"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MAX_SENTENCES = 2
MAX_CHARS = 350  # generous ceiling; 2 sentences should sit well under this in any script

# one omission-marker class, then terminators; ellipsis is an omission, not a terminator
OMISSION = re.compile(r"\[\s*(?:\.\.\.|…)\s*\]|…|\.\.\.|\.\s+\.\s+\.(?:\s*\.)?")  # incl. spaced ellipsis ". . ." (FIELD-NOTES 2026-07-14)
TERMINATORS = re.compile(r"[.!?؟۔।॥。！？։።፧]+")
# periods that are abbreviation/number artifacts, not sentence ends
FALSE_ENDS = re.compile(r"(?<=\b[A-Za-z])\.(?=[A-Za-z]\b)|(?<=[\d٠-٩۰-۹])\.(?=[\d٠-٩۰-۹])")
# era/title abbreviations met in the corpus (Greek π.Χ./μ.Χ./αι., Arabic ق.م,
# Persian هـ.ق, Latin-script titles, Turkish Hz./vb., regnal r.); stripped before counting
ABBREVS = re.compile(
    r"\b[πμ]\.\s?Χ\.|\bαι\.|\bق\.\s?م\.?|\bهـ?\.\s?ق\.?|"
    r"\b(?:St|Mr|Mrs|Dr|Prof|Hz|ca|cf|e\.g|i\.e|etc|vs|vb|bkz|σ|σσ|pp?)\.|"
    r"\b[Dd]ocs?\.(?=\s*\d)|"                  # the textbooks' own inline citation "(doc. 3)" — not a sentence end (FR lane, FIELD-NOTES 2026-07-15)
    r"\b(?:a|d)\.\s?C\.|"                      # Spanish a.C./d.C. eras
    r"\b[A-Za-z]\.(?=\s+\S|[\d٠-٩۰-۹])|"       # single-letter initials/abbrevs: Harry S. Truman, r.1451, b. Ubey
    r"\bт\.\s?н\.?|"                           # Russian «т.н.» (so-called) — Cyrillic abbreviation (RU lane, FIELD-NOTES 2026-07-23)
    r"\bгг?\.|"                                # Russian «г./гг.» (year/years: "1960 г.", "1953–1964 гг.") — RU lane, FIELD-NOTES 2026-07-23
    r"\b[А-ЯЁ]\.(?=\s?[А-ЯЁ])|"                # Cyrillic initials, chained or bare-surname: Г.К.Жуков, И.В. Сталин, А.Власов
    r"\b(?=[IVXLC])(?:XC|XL|L?X{0,3})(?:IX|IV|V?I{0,3})\.(?=\s*[A-ZÇĞİÖŞÜ])|"  # Turkish ordinal rulers: II. Mehmed (lookahead keeps the numeral non-empty, else a bare period before any capital is eaten)
    r"(?:^|\s)[‎‏]?[\d٠-٩۰-۹]{1,2}[‎‏]?\.(?=\s)"  # numbered-list markers: 1. / ٢. / ۳.
)
# closing quotes/brackets that may trail the final terminator (」』«»”’）…)
TRAIL_CLOSERS = "」』»«\"'”’）)]｝}〉》›‹"


def count_sentences(text: str) -> int:
    t = OMISSION.sub(" ", text)
    t = ABBREVS.sub(" ", t)
    t = FALSE_ENDS.sub("", t)
    t = t.strip()
    if not t:
        return 0
    ends = len(TERMINATORS.findall(t))
    # text after the last terminator is a final, unterminated sentence —
    # but closing quotes/brackets alone are not a sentence
    tail = TERMINATORS.split(t)[-1].strip().strip(TRAIL_CLOSERS).strip()
    return ends + (1 if tail else 0)


def iter_event_files():
    yield from sorted((ROOT / "data" / "extracted").glob("*/*.json"))
    pilot = ROOT / "data" / "pilot" / "pilot.json"
    if pilot.exists():
        yield pilot


def main() -> int:
    events = 0
    quoted = 0
    citation_fails = []
    quote_flags = []

    for path in iter_event_files():
        with open(path) as f:
            doc = json.load(f)
        for e in doc.get("events", []):
            events += 1
            src = e.get("source") or {}
            if not (src.get("title") and str(src.get("title")).strip()):
                citation_fails.append((path, e.get("id"), "missing source.title"))
            if not (src.get("url") and str(src.get("url")).strip()):
                citation_fails.append((path, e.get("id"), "missing source.url"))

            q = e.get("quote") or {}
            text = (q.get("text") or "").strip()
            if not text:
                continue
            quoted += 1
            n = count_sentences(text)
            reasons = []
            if n > MAX_SENTENCES:
                reasons.append(f"{n} sentences")
            if len(text) > MAX_CHARS:
                reasons.append(f"{len(text)} chars")
            if reasons:
                quote_flags.append((path, e.get("id"), "; ".join(reasons), text))

    rel = lambda p: p.relative_to(ROOT)
    for path, eid, why in citation_fails:
        print(f"CITATION  {rel(path)} :: {eid} :: {why}")
    for path, eid, why, text in quote_flags:
        print(f"QUOTE     {rel(path)} :: {eid} :: {why}")
        print(f"          “{text[:140]}{'…' if len(text) > 140 else ''}”")

    print(
        f"\n{events} events · {quoted} carry quotes · "
        f"{len(citation_fails)} citation failures · {len(quote_flags)} quote flags "
        f"(> {MAX_SENTENCES} sentences or > {MAX_CHARS} chars)"
    )
    return 1 if citation_fails else 0


if __name__ == "__main__":
    sys.exit(main())
