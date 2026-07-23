#!/usr/bin/env python3
"""Drive a budget LLM (DeepSeek, Kimi/Moonshot, or any OpenAI-compatible API)
to do textbook event extraction, with deterministic validation + retry.

Design: the cheap model only drafts; a mechanical validator enforces the rules
that matter (quotes verbatim in source, themes from vocabulary, schema fields,
date sanity, no id collisions). Failures are fed back for up to --retries
rounds. Claude then audits semantics and upgrades status to 'verified'.

Usage:
  export DEEPSEEK_API_KEY=...        # or MOONSHOT_API_KEY=...
  python3 scripts/extract_llm.py --provider deepseek --pdf data/sources/in/lehs101.pdf \
      --country IN --source-title "Themes in Indian History Part I, Theme 1" \
      --source-url https://ncert.nic.in/textbook/pdf/lehs101.pdf
  python3 scripts/extract_llm.py --validate-only data/extracted/in/lehs1-ch1.json \
      --pdf data/sources/in/lehs101.pdf            # smoke-test the validator
  python3 scripts/extract_llm.py --provider kimi --eval   # run lehs101 + diff vs gold
"""
import argparse, http.client, json, os, pathlib, re, sys, time, urllib.request

ROOT = pathlib.Path(__file__).resolve().parent.parent

# Tier-2 quote caps come from the T0 publication gate so the two can never drift
# again (FIELD-NOTES 2026-07-13: 600-char Tier-2 vs 350-char T0 turned the gap
# into silent audit labor — auditors re-trimmed quotes Tier-2 had blessed).
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from check_quote_compliance import count_sentences, MAX_SENTENCES, MAX_CHARS

PRECISION_ENUM = {"day", "month", "year", "decade", "century", "era", "legendary"}
SUBJECT_ENUM = {"national-history", "world-history", "literature"}  # schema/event.schema.json

PROVIDERS = {
    # stream=True: SSE keeps bytes flowing during long generations — the plain request
    # died with IncompleteRead ~20KB in when the connection idled (first seen Egypt 2026-07-06)
    # max_tokens 16k: Arabic JSON drafts run 6-9k completion tokens — the old 8k default
    # length-truncated them into "JSON parse failed" rounds (Egypt 2026-07-06)
    "deepseek": {"base": "https://api.deepseek.com/v1", "key_env": "DEEPSEEK_API_KEY", "model": "deepseek-v4-flash", "temperature": 0.2, "stream": True, "max_tokens": 16000},
    "kimi":     {"base": "https://api.moonshot.cn/v1",  "key_env": "KIMI_API_KEY", "model": "kimi-k2.6", "temperature": 1, "max_tokens": 32000},  # k2.6: temperature must be 1; reasoning eats the output budget
    "custom":   {"base": os.environ.get("LLM_BASE_URL", ""), "key_env": "LLM_API_KEY", "model": os.environ.get("LLM_MODEL", ""), "temperature": 0.2},
    # minimax-m3 via the CLIProxyAPI JP relay (flat-rate MiniMax coding plan; see
    # ~/cc/fand/API_USAGE.md). Quirks: embeds <think>...</think> inside message content
    # (stripped in run_extraction) and spends tokens thinking first → 32k budget like kimi.
    # Jurisdiction: CN (Shanghai) — same class as deepseek for the §2 diversity rule.
    # max_tokens 40k: French units drove reasoning to exactly the 32k cap (fr-h1-01
    # round-0 truncated mid-<think>, completion_tokens=32000; round-1 passed at 31,259)
    "minimax":  {"base": "https://studyhuyu.com/llm/v1", "key_env": "MINIMAX_PROXY_KEY", "model": "minimax-m3", "temperature": 1, "stream": False, "max_tokens": 48000},
}

# ---------------- source text ----------------
def pdf_text(pdf_path):
    from pypdf import PdfReader
    r = PdfReader(str(pdf_path))
    return "\n".join(f"\n===== PAGE {i+1} =====\n" + (p.extract_text() or "") for i, p in enumerate(r.pages))

def html_to_text(s):
    import html as htmlmod
    s = re.sub(r"<(script|style)[^>]*>.*?</\1>", " ", s, flags=re.S | re.I)
    s = re.sub(r"<br\s*/?>|</p>|</div>|</h[1-6]>", "\n", s, flags=re.I)
    s = re.sub(r"<[^>]+>", " ", s)
    return htmlmod.unescape(s)

def load_source_text(args):
    if getattr(args, "pdf", None):
        return pdf_text(args.pdf)
    p = pathlib.Path(args.source_file)
    raw = p.read_text(encoding="utf-8", errors="replace")
    return html_to_text(raw) if p.suffix.lower() in (".html", ".htm") else raw

# ---------------- mechanical validation ----------------
_PUNCT_MAP = str.maketrans({"‘": "'", "’": "'", "“": '"', "”": '"',
                            "–": "-", "—": "-", "…": "...", "\ufb01": "fi", "\ufb02": "fl", "\ufb00": "ff", "\ufb03": "ffi", "\ufb04": "ffl", " ": " "})

def _quote_too_short(text):
    """Script-aware minimum-quote gate. CJK counts characters (no word spaces);
    spaced scripts count words. 6 han/kana chars ≈ a short clause; 3 spaced words
    ≈ a maxim. Both thresholds set by real corpus examples, see FIELD-NOTES."""
    cjk = sum(1 for ch in text if "぀" <= ch <= "ヿ" or "一" <= ch <= "鿿")
    if cjk >= 6:
        return False
    return len(text.split()) < 3 or len(text) < 12

def _norm(s):
    s = s.translate(_PUNCT_MAP).lower()
    # Persian/Arabic script: strip ZWNJ/ZWJ (usage varies between text layers) and
    # normalize Arabic-vs-Persian letter variants (ي/ی, ك/ک) and alef forms
    s = re.sub(r"[\u200c\u200d]", "", s)
    # alef maksura \u0649 \u2194 yeh (Egyptian print uses \u0649 finally where models write \u064a; Egypt 2026-07-06)
    s = s.replace("\u0649", "\u064a")
    s = s.replace("\u064a", "\u06cc").replace("\u0643", "\u06a9").replace("\u0622", "\u0627").replace("\u0623", "\u0627").replace("\u0625", "\u0627")
    # lam-alef inversion (Iran, 2026-07-06): legacy fonts render \u0644\u0627 (la) as
    # \u0627\u0644 (al); ligature forms FEF5-FEFC decompose the same way. Collapsing
    # both orders to alef+lam on BOTH sides is lossless for comparison (the definite
    # article is already alef+lam and maps to itself).
    s = re.sub("[\ufef5-\ufefc]", "\u0627\u0644", s)
    s = s.replace("\u0644\u0627", "\u0627\u0644")
    # kashida (tatweel) and Arabic vowel diacritics: present in justified/annotated
    # source text, legitimately omitted by models quoting it
    s = re.sub(r"[\u0640\u064b-\u0652\u0670]", "", s)
    # drop hyphens entirely: PDF line-break hyphenation ('conver-\nsion') makes them
    # unmatchable otherwise; removing them on BOTH sides is lossless for comparison.
    # \u00ad soft hyphen: history.ru embeds it invisibly mid-word (RU 2026-07-23) \u2014
    # not whitespace, so the final \s+ strip never sees it
    s = re.sub(r"[-\u2010\u2011\u2012\u00ad]", "", s)
    return re.sub(r"\s+", "", s)

def _tokens(s):
    """Script-aware tokens: CJK has no word spaces, so whitespace-split silently
    breaks every mechanism built on it (found three times on the CN lane,
    2026-07-07). CJK-heavy text tokenizes per character; else whitespace words."""
    cjk = sum(1 for ch in s if "぀" <= ch <= "ヿ" or "一" <= ch <= "鿿")
    if cjk >= max(4, len(s) // 4):
        return [ch for ch in s if not ch.isspace()]
    return s.split()

def _segment_match(seg, nt):
    if _norm(seg) in nt:
        return True
    # shingle coverage: a page-break interruption (running header/caption between pages)
    # kills only the windows that cross it; a paraphrase kills nearly all of them.
    # Measured on real data: page-break quotes 0.79-0.81, paraphrase 0.00, stitched 0.70.
    # CJK: tokens are characters, so windows are 12 chars (~2 clauses) instead of 8 words.
    words = _tokens(seg)
    K = 12 if words and len(words[0]) == 1 and not words[0].isascii() else 8
    if len(words) < K:
        return False
    shingles = ["".join(words[i:i + K]) if K == 12 else " ".join(words[i:i + K])
                for i in range(len(words) - K + 1)]
    return sum(1 for s in shingles if _norm(s) in nt) / len(shingles) >= 0.75

def quote_in_text(quote, text):
    """Verbatim check tolerant of PDF spacing artifacts, page-break interruptions,
    and explicit omission markers ([...], …) splitting a quote into segments —
    every segment must itself be verbatim."""
    nt = _norm(text)
    if _norm(quote) in nt:
        return True
    # split on omission markers AND on " / " (poetry hemistich/verse-line separator)
    segs = [s for s in re.split(r"\[\s*(?:\.\.\.|…)\s*\]|…|\.\.\.|\.\s+\.\s+\.(?:\s*\.)?|\s/+\s", quote) if len(_tokens(s)) >= 3]
    if not segs:
        return False
    return all(_segment_match(s, nt) for s in segs)

def load_vocab():
    themes = set(re.findall(r"^\| `([a-z-]+)`", (ROOT / "schema" / "themes.md").read_text(), re.M))
    keys = {k["key"] for k in json.loads((ROOT / "data" / "global-events.json").read_text())["keys"]}
    existing_ids = set()
    for f in list((ROOT / "data" / "extracted").rglob("*.json")) + [ROOT / "data" / "pilot" / "pilot.json"]:
        try:
            existing_ids |= {e["id"] for e in json.loads(f.read_text()).get("events", [])}
        except Exception:
            pass
    return themes, keys, existing_ids

REQUIRED = ["id", "country", "title", "date", "summary_as_taught", "themes", "source"]

def validate(events, source_text, country, ignore_ids=()):
    """Returns list of problem strings. Empty list = pass."""
    themes_vocab, key_vocab, existing = load_vocab()
    existing -= set(ignore_ids)
    probs, seen = [], set()
    if not isinstance(events, list) or not events:
        return ["output must contain a non-empty 'events' array"]
    if not (3 <= len(events) <= 8):
        probs.append(f"expected 3-8 events, got {len(events)}")
    for e in events:
        eid = e.get("id", "<missing id>")
        for f in REQUIRED:
            if f not in e:
                probs.append(f"{eid}: missing required field '{f}'")
        if not re.match(r"^[a-z]{2}-[a-z0-9-]+$", str(eid)):
            probs.append(f"{eid}: id must match xx-slug-format")
        elif not str(eid).startswith(country.lower() + "-"):
            probs.append(f"{eid}: id must start with '{country.lower()}-'")
        if eid in existing:
            probs.append(f"{eid}: id already exists in the corpus — pick another slug")
        if eid in seen:
            probs.append(f"{eid}: duplicate id within this output")
        seen.add(eid)
        if e.get("country") != country:
            probs.append(f"{eid}: country must be '{country}'")
        d = e.get("date", {})
        if not isinstance(d.get("start"), int):
            probs.append(f"{eid}: date.start must be an integer (astronomical year, 480 BCE = -480)")
        if "end" in d and not isinstance(d["end"], int):
            probs.append(f"{eid}: date.end must be an integer")
        if d.get("precision") is not None and d["precision"] not in PRECISION_ENUM:
            probs.append(f"{eid}: date.precision '{d['precision']}' invalid — use one of {'|'.join(sorted(PRECISION_ENUM))}")
        if e.get("subject") is not None and e["subject"] not in SUBJECT_ENUM:
            probs.append(f"{eid}: subject '{e['subject']}' invalid — use one of {'|'.join(sorted(SUBJECT_ENUM))}")
        for t in e.get("themes", []):
            if t not in themes_vocab:
                probs.append(f"{eid}: theme '{t}' is not in schema/themes.md vocabulary")
        align = e.get("alignment") or {}
        gk = align.get("global_key")
        if gk and gk not in key_vocab:
            probs.append(f"{eid}: alignment.global_key '{gk}' not in data/global-events.json — omit it")
        for ak in align.get("also", []):
            if ak not in key_vocab:
                probs.append(f"{eid}: alignment.also key '{ak}' not in data/global-events.json — omit it")
        q = e.get("quote")
        if not q:
            # WARN only, never blocks: quotes are optional by design, but null-quote
            # events were the shared trait of dropped fabrications (RU 2026-07-22 —
            # over-eager gap-filling doesn't bother inventing verbatim text). Tier-3
            # should audit these events' grounding first.
            print(f"  WARN {eid}: no quote — null-quote fabrication tell, audit grounding first", file=sys.stderr)
        if q:
            loc = str(q.get("locator", ""))
            m_loc = re.search(r"https?://\S+", loc)
            if m_loc and "ARTICLE URL:" in source_text:
                # web-native unit: locator URLs should be ones the unit text itself
                # carries — drafters reconstruct URLs from patterns and drift
                # (RU 2026-07-22). WARN only; Tier-3 rebuilds are legitimate.
                art_urls = set(re.findall(r"^ARTICLE URL:\s*(\S+)", source_text, re.M))
                if m_loc.group(0).rstrip(".,;)") not in art_urls:
                    print(f"  WARN {eid}: locator URL not among the unit's ARTICLE URL lines — check for URL drift", file=sys.stderr)
            if not q.get("text"):
                probs.append(f"{eid}: quote present but quote.text empty")
            elif _quote_too_short(q["text"]):
                # a 1-2 word "quote" (often an OCR-garbled ﷺ glyph like لا) matches
                # trivially anywhere — too short to verify or to mean anything.
                # 3-word maxims stay legal (اذهبوا فأنتم الطلقاء · العدل أساس الملك).
                # CJK has no spaces: measure by han/kana chars, not .split() —
                # the word-count version silently rejected EVERY Chinese quote (2026-07-07)
                probs.append(f"{eid}: quote too short to verify — use a full clause or drop the quote")
            elif not quote_in_text(q["text"], source_text):
                probs.append(f"{eid}: quote.text is NOT verbatim in the source — copy it exactly or drop the quote")
            if q.get("text"):
                ns = count_sentences(q["text"])
                if ns > MAX_SENTENCES:
                    probs.append(f"{eid}: quote is {ns} sentences (max {MAX_SENTENCES}) — keep the most striking {MAX_SENTENCES}, or bridge with an omission marker [...]")
                if len(q["text"]) > MAX_CHARS:
                    probs.append(f"{eid}: quote too long ({len(q['text'])} chars, max {MAX_CHARS}) — trim it")
        s = e.get("summary_as_taught", "")
        if s and len(s) < 80:
            probs.append(f"{eid}: summary_as_taught too short to carry the textbook's framing")
        if not isinstance(e.get("emphasis", 3), int) or not (1 <= e.get("emphasis", 3) <= 5):
            probs.append(f"{eid}: emphasis must be integer 1-5")
        if e.get("status") not in (None, "extracted"):
            probs.append(f"{eid}: status must be 'extracted' (verification is a separate step)")
    return probs

# ---------------- prompting ----------------
def build_prompt(chapter_text, country, source_title, source_url, source_kind="official-textbook", locator_hint=None):
    themes_md = (ROOT / "schema" / "themes.md").read_text()
    gold = (ROOT / "data" / "extracted" / "in" / "lehs1-ch1.json").read_text()
    locator_rule = locator_hint or 'the PRINTED page number that appears in the page\'s own header/footer text — NOT the "PDF PAGE N" marker number'
    system = f"""You are an extraction engine for a project comparing how countries teach history.
From ONE textbook chapter you produce 3-6 event records as JSON. You report the TEXTBOOK'S framing, neutrally — not your own knowledge, not your own opinions.

HARD RULES (mechanically checked; violations are returned to you to fix):
- Output: a single JSON object {{"events": [...]}}. No prose, no markdown fences.
- Each event: id ("{country.lower()}-<slug>", new/unique), country "{country}", subject ("national-history" if the event is the country's own story, "world-history" if the wider world's, "literature" for literary corpora), title {{en, local}}, date {{start: int astronomical year (480 BCE = -480), end?: int, precision: day|month|year|decade|century|era|legendary, display: string}}, location [], actors [], summary_as_taught (2-5 sentences, the chapter's own framing, written to move the reader the way the chapter does), quote {{text: VERBATIM passage from the chapter, max 2 sentences, the most human/striking one; translation_en if not English; locator: {locator_rule}}}, themes [only keys from the vocabulary below, only when the textbook itself attaches that spirit; may be empty], emphasis 1-5, framing_notes (what is stressed/softened/omitted/unique — descriptive, never accusatory), source {{title: "{source_title} (pp. x-y)", publisher, year, grade, url: "{source_url}", kind: "{source_kind}"}}, status "extracted".
- Quotes MUST appear verbatim in the chapter text (whitespace differences are tolerated, wording is not). Copy quotation marks exactly as printed («» or " " — never substitute '). A quote must be a full clause (4+ words). If you cannot reproduce a passage exactly, OMIT the quote field — a missing quote is fine, an altered one is not.
- WRITE IN ENGLISH: summary_as_taught, framing_notes, actors, location and title.en are ALWAYS English (transliterate names), whatever the source language. Native script belongs ONLY in title.local, quote.text and quote.locator; quote.translation_en is REQUIRED whenever the source is not English.
- Cover what the chapter itself emphasizes — including institutions, systems and structures (a constitution, a library, an economic order), not only famous individuals. If the chapter's own objectives name a topic, it deserves an event.
- Do NOT invent alignment.global_key or wikidata ids; omit alignment unless instructed.
- Choose NARRATIVE MOMENTS a nation wants remembered — not topical section summaries. Span the chapter's full time range where possible (discovery and historiography stories count as events). One event should be the chapter's emotional peak.
- If the chapter teaches a clear spirit that has NO key in the vocabulary, leave themes sparse and put a candidate (free-form kebab-case) in an optional "themes_proposed" array — it is reviewed by humans, not validated.

THEME VOCABULARY (the only allowed theme keys):
{themes_md}

GOLD EXEMPLAR (match this style, density and tone):
{gold}"""
    user = f"Extract the events from this chapter now. Chapter text follows.\n\n{chapter_text}"
    return system, user

def call_llm(provider_cfg, model, system, user, feedback=None):
    key = os.environ.get(provider_cfg["key_env"], "")
    if not key:
        sys.exit(f"ERROR: set {provider_cfg['key_env']} in the environment")
    messages = [{"role": "system", "content": system}, {"role": "user", "content": user}]
    if feedback:
        messages.append({"role": "user", "content": "Your previous output had these problems — return the FULL corrected JSON:\n- " + "\n- ".join(feedback)})
    stream = provider_cfg.get("stream", False)
    payload = {"model": model, "messages": messages, "temperature": provider_cfg.get("temperature", 0.2),
               "response_format": {"type": "json_object"}, "max_tokens": provider_cfg.get("max_tokens", 8000)}
    if stream:
        payload["stream"] = True
        payload["stream_options"] = {"include_usage": True}
    body = json.dumps(payload).encode()
    req = urllib.request.Request(provider_cfg["base"].rstrip("/") + "/chat/completions", data=body,
                                 headers={"Content-Type": "application/json", "Authorization": f"Bearer {key}"})
    t0 = time.time()
    for attempt in (1, 2, 3, 4, 5, 6):
        try:
            with urllib.request.urlopen(req, timeout=1200) as resp:
                if stream:
                    content, usage = read_sse(resp)
                else:
                    out = json.loads(resp.read())
                    usage = out.get("usage", {})
                    content = out["choices"][0]["message"]["content"]
            break
        except urllib.error.HTTPError as e:
            body = e.read().decode(errors="replace")[:800]
            if e.code in (429, 500, 502, 503) and attempt < 6:
                print(f"API {e.code}; backing off {12 * attempt}s...")
                time.sleep(12 * attempt)
                continue
            sys.exit(f"API error {e.code} from {provider_cfg['base']}: {body}")
        except (TimeoutError, OSError, http.client.HTTPException) as e:
            if attempt == 6:
                raise
            print(f"network error ({e}); retrying in {8 * attempt}s...")
            time.sleep(8 * attempt)
    return content, usage, time.time() - t0

def read_sse(resp):
    """Accumulate an OpenAI-style SSE stream into (content, usage).
    A stream that ends without [DONE] (server closed early under load) is a
    TRANSPORT failure — raise so the caller's retry loop takes it, instead of
    returning truncated JSON that burns a validation round."""
    parts, usage, done = [], {}, False
    for raw in resp:
        line = raw.decode("utf-8", errors="replace").strip()
        if not line.startswith("data:"):
            continue
        data = line[5:].strip()
        if data == "[DONE]":
            done = True
            break
        try:
            chunk = json.loads(data)
        except json.JSONDecodeError:
            continue
        if chunk.get("usage"):
            usage = chunk["usage"]
        choices = chunk.get("choices") or []
        if choices:
            piece = (choices[0].get("delta") or {}).get("content")
            if piece:
                parts.append(piece)
    content = "".join(parts)
    if not done or not content.strip():
        raise http.client.IncompleteRead(content.encode()[:64])
    return content, usage

# ---------------- main flows ----------------
def run_extraction(args):
    cfg = PROVIDERS[args.provider]
    model = args.model or cfg["model"]
    text = load_source_text(args)
    system, user = build_prompt(text, args.country, args.source_title, args.source_url, args.source_kind, args.locator_hint)
    feedback, attempts = None, []
    for round_n in range(args.retries + 1):
        content, usage, dt = call_llm(cfg, model, system, user, feedback)
        try:
            cleaned = re.sub(r"<think>.*?</think>", "", content, flags=re.S)  # minimax-m3 embeds reasoning in content
            cleaned = re.sub(r"^```(?:json)?\s*|\s*```$", "", cleaned.strip())  # some models fence even in JSON mode
            events = json.loads(cleaned).get("events", [])
        except json.JSONDecodeError as ex:
            feedback = [f"output was not valid JSON: {ex}"]
            attempts.append({"round": round_n, "usage": usage, "secs": round(dt, 1), "problems": feedback})
            print(f"round {round_n}: JSON parse failed ({ex}); content starts: {content[:160]!r}")
            continue
        probs = validate(events, text, args.country)
        attempts.append({"round": round_n, "usage": usage, "secs": round(dt, 1), "problems": probs})
        print(f"round {round_n}: {len(events)} events, {len(probs)} problems, {usage.get('total_tokens','?')} tok, {dt:.0f}s")
        for p in probs[:12]:
            print("   -", p)
        if not probs:
            out = pathlib.Path(args.out or ROOT / "data" / "extracted" / args.country.lower() / (pathlib.Path(args.pdf).stem + f".llm-{args.provider}.json"))
            out.parent.mkdir(parents=True, exist_ok=True)
            out.write_text(json.dumps({
                "_note": f"LLM-DRAFT extraction by {args.provider}/{model}; mechanically validated (quotes verbatim, vocab, schema). PENDING semantic audit before status 'verified'.",
                "extractor": {"provider": args.provider, "model": model, "attempts": attempts},
                "events": events}, ensure_ascii=False, indent=1))
            print(f"PASS → {out}")
            return 0
        feedback = probs
        last_events = events
    print("FAILED after retries; problems above.")
    if 'last_events' in dir():
        dump = pathlib.Path(args.out or "/tmp/extract_llm_failed.json").with_suffix(".failed.json")
        dump.parent.mkdir(parents=True, exist_ok=True)
        dump.write_text(json.dumps({"_note": "FAILED draft kept for diagnosis", "attempts": attempts, "events": last_events}, ensure_ascii=False, indent=1))
        print(f"last draft kept at {dump}")
    return 1

def run_validate_only(args):
    data = json.loads(pathlib.Path(args.validate_only).read_text())
    text = load_source_text(args)
    ids = [e["id"] for e in data["events"]]
    probs = validate(data["events"], text, data["events"][0]["country"], ignore_ids=ids)
    probs = [p for p in probs if "status must be" not in p]  # allow verified files here
    # the 3-8 range is a Tier-1 DRAFT-shape heuristic; audited files legitimately
    # exceed it when dual-unit folds add verified events (fr-ht-04/05/09, 2026-07-15)
    probs = [p for p in probs if "expected 3-8 events" not in p]
    print(f"{args.validate_only}: {len(data['events'])} events, {len(probs)} problems")
    for p in probs:
        print("   -", p)
    return 0 if not probs else 1

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--provider", choices=list(PROVIDERS), default="deepseek")
    ap.add_argument("--model")
    ap.add_argument("--pdf")
    ap.add_argument("--source-file", help="plain-text or HTML source file instead of --pdf")
    ap.add_argument("--country", default="IN")
    ap.add_argument("--source-title", default="")
    ap.add_argument("--source-url", default="")
    ap.add_argument("--source-kind", default="official-textbook", help="source.kind enum value for extracted events")
    ap.add_argument("--locator-hint", help="override the quote.locator instruction (web lanes: section title + URL instead of printed page)")
    ap.add_argument("--max-wall", type=int, default=0, help="hard wall-clock limit in seconds; exits 124 via SIGALRM (2026-07-22: SSE keepalive hangs defeat socket timeouts and shell guards proved unreliable)")
    ap.add_argument("--out")
    ap.add_argument("--retries", type=int, default=2)
    ap.add_argument("--validate-only", help="validate an existing extraction json against --pdf and exit")
    ap.add_argument("--eval", action="store_true", help="run on lehs101 and compare with the gold file")
    args = ap.parse_args()
    if args.max_wall:
        # daemon-thread + os._exit: signal-based alarms proved unreliable mid-SSL-read
        # on macOS (fired at 5s tests, silently lost at 1500s in production, 2026-07-22)
        import threading, os as _os
        def _walltime_exit():
            print(f"MAX-WALL {args.max_wall}s exceeded — self-terminating", flush=True)
            _os._exit(124)
        _t = threading.Timer(args.max_wall, _walltime_exit)
        _t.daemon = True
        _t.start()
    if args.validate_only:
        sys.exit(run_validate_only(args))
    if args.eval:
        args.pdf = str(ROOT / "data" / "sources" / "in" / "lehs101.pdf")
        args.country = "IN"
        args.source_title = "Themes in Indian History Part I, Theme One: Bricks, Beads and Bones"
        args.source_url = "https://ncert.nic.in/textbook/pdf/lehs101.pdf"
        args.out = str(ROOT / "data" / "eval" / f"lehs101.llm-{args.provider}.json")
        rc = run_extraction(args)
        if rc == 0:
            print("\nNow compare against gold: data/extracted/in/lehs1-ch1.json (semantic audit is Claude's job).")
        sys.exit(rc)
    if not args.pdf and not args.source_file:
        ap.error("--pdf or --source-file required (or use --eval / --validate-only)")
    sys.exit(run_extraction(args))

if __name__ == "__main__":
    main()
