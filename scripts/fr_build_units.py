#!/usr/bin/env python3
"""Convert fetched lelivrescolaire.fr page JSON into curated extraction units.

Keeps TEACHING TEXT: Cours narratives, chapter Ouverture/problématique, Contexte,
Point de passage narrative + textual documents (labeled), Repères chronologies,
vocabulary definitions. Drops: questions/exercises, quiz boxes, méthode/bac prep,
image-only documents, credits, navigation chrome.
"""
import json, os, re, unicodedata, html as H
from collections import defaultdict

RAW = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data", "sources", "fr", "raw")
RAW = os.path.normpath(RAW)
PAGES = os.path.join(RAW, "pages")
OUT = os.path.normpath(os.path.join(RAW, "..", "chapters"))

BOOKS = {
    "2de": dict(toc="toc-h2.json", prefix="fr-h2", id=46838702,
                title="Histoire 2de (2019)", uri="histoire-2de-2019"),
    "1re": dict(toc="toc-h1.json", prefix="fr-h1", id=46838386,
                title="Histoire 1re (2019)", uri="histoire-1re-2019"),
    "ht":  dict(toc="toc-ht.json", prefix="fr-ht", id=46837544,
                title="Histoire Terminale (2020)", uri="histoire-terminale-2020"),
}
KEEP_TYPES = {"Ouverture", "Contexte", "Cours", "Point de passage", "Repères",
              "Concept", "Biographie", "Texte", "Étude"}
# thematic order fallback when several pages share a printed page number
TYPE_ORDER = {"Ouverture": 0, "Repères": 1, "Contexte": 2, "Cours": 3,
              "Point de passage": 4, "Étude": 5, "Texte": 6, "Concept": 7, "Biographie": 8}

DROP_CARD_PAT = re.compile(
    r"^(questions?\b|testez vos connaissances|retrouvez un quiz|les documents du cours"
    r"|vers le bac|exercice|m[ée]thode|comp[ée]tences?\b|correction|entra[iî]nement"
    r"|cartes? interactives?|fonds de cartes|sch[ée]ma bilan interactif|podcast)", re.I)

# ---------------- markup -> text ----------------

def strip_elements(md, tags):
    for t in tags:
        md = re.sub(rf"<{t}\b[^>]*/>", " ", md)
        md = re.sub(rf"<{t}\b[^>]*>.*?</{t}>", " ", md, flags=re.S)
        # unclosed leftovers
        md = re.sub(rf"</?{t}\b[^>]*>", " ", md)
    return md


def md_to_text(md):
    if not md:
        return ""
    s = md
    # normalize self-closing size/anchor helpers early
    s = strip_elements(s, ["picture", "video", "audio", "iframe", "rive", "map",
                           "legends", "legend", "credit", "qtarea", "button",
                           "interactive", "quiz", "point", "anchor", "fullscreen",
                           "goal", "xxs", "xs", "sm", "md", "lg", "svg", "path"])
    # tips vanish entirely: textual tips duplicate the Vocabulaire card definitions,
    # uuid tips are doc cross-references. The tooltip'd term itself stays in the prose.
    s = re.sub(r"<tip\b[^>]*/>", "", s)
    s = re.sub(r"<tip\b[^>]*>.*?</tip>", "", s, flags=re.S)
    s = re.sub(r"</?tooltip\b[^>]*>", "", s)
    # trick = guiding question / problématique
    s = re.sub(r"<trick\b[^>]*>(.*?)</trick>", r"\n\1\n", s, flags=re.S)
    # block-ish tags -> newlines
    s = re.sub(r"<(h[1-6])\b[^>]*>", "\n\n", s)
    s = re.sub(r"</h[1-6]>", "\n", s)
    s = re.sub(r"<li\b[^>]*>", "\n- ", s)
    s = re.sub(r"</li>", "", s)
    s = re.sub(r"<br\s*/?>", "\n", s)
    s = re.sub(r"</?(p|div|card|cardcol|cardcontent|header|mainheader|center|grid|ul|ol"
               r"|text|body1|body2|textfooter|cite|author|blockquote|quote|table|tr|td|th"
               r"|thead|tbody|section|article|span|stamp|color|mark|b|i|u|em|strong|sup"
               r"|sub|small|big|a|source|caption|figure|figcaption|left|right|layer)\b[^>]*>",
               " ", s)
    # any residual tag
    s = re.sub(r"<[^>]{0,200}>", " ", s)
    s = H.unescape(s)
    s = s.replace(" ", " ").replace(" ", " ").replace(" ", " ")
    s = s.replace("​", "").replace("﻿", "")
    # per-line cleanup
    lines = []
    for ln in s.split("\n"):
        ln = re.sub(r"[ \t]+", " ", ln).strip()
        lines.append(ln)
    s = "\n".join(lines)
    s = re.sub(r"\n{3,}", "\n\n", s)
    # list items: re-attach "- " to their text when tags inside <li> injected newlines
    s = re.sub(r"\n- *\n+", "\n- ", s)
    # fix space before French punctuation (keep simple ASCII spacing)
    s = re.sub(r" +([;:!?»])", r" \1", s)
    s = re.sub(r"(«) +", r"\1 ", s)
    return s.strip()


def header_of_card(md):
    m = re.search(r"<header\b[^>]*>(.*?)</header>", md or "", flags=re.S)
    if not m:
        m = re.search(r"<h[1-4]\b[^>]*>(.*?)</h[1-4]>", md or "", flags=re.S)
    if not m:
        return ""
    return re.sub(r"\s+", " ", md_to_text(m.group(1))).strip()


def wordcount(s):
    return len(re.findall(r"[\w'’À-ÿœŒ-]+", s))


def convert_child(md):
    """Return cleaned text for one child block, or '' if it should be dropped."""
    if not md or not md.strip():
        return ""
    head = header_of_card(md)
    if head and DROP_CARD_PAT.search(head):
        return ""
    body = md_to_text(md)
    if not body:
        return ""
    # image-only / navigation remnants: too little running text
    if wordcount(body) < 15:
        return ""
    # image-only documents: a "Doc. N" card whose body is just the caption line(s)
    if re.match(r"^Doc\.?\s", body.strip()):
        body_after_head = body
        if head:
            body_after_head = body.replace(head, "", 1)
        if wordcount(body_after_head) < 35:
            return ""
    # drop cards that are pure question lists even without a Questions header
    if re.match(r"^(Questions|Question\b)", body):
        return ""
    return body

# ---------------- page assembly ----------------

def layout_order(page):
    lay = page.get("layouts")
    if isinstance(lay, str):
        try:
            lay = json.loads(lay)
        except Exception:
            lay = None
    node = None
    if isinstance(lay, dict):
        node = lay.get("grid-xs") or lay.get("grid-md")
    ids = []
    def walk(n):
        if isinstance(n, dict):
            if n.get("type") == "cell" and n.get("id"):
                ids.append(n["id"])
            for v in (n.get("content") or []):
                walk(v)
        elif isinstance(n, list):
            for v in n:
                walk(v)
    if node:
        walk(node)
    return ids


def page_text(hit):
    parts = []
    main = md_to_text(hit.get("contentMd") or "")
    # mainheader usually repeats the title/stamps; keep only if it adds words
    if main and wordcount(main) > 6:
        parts.append(main)
    kids = {c.get("uuid"): c for c in (hit.get("children") or [])}
    seen = set()
    ordered = []
    for uid in layout_order(hit):
        if uid in kids and uid not in seen:
            ordered.append(kids[uid]); seen.add(uid)
    for c in (hit.get("children") or []):
        if c.get("uuid") not in seen:
            ordered.append(c)
    for c in ordered:
        t = convert_child(c.get("contentMd"))
        if t:
            parts.append(t)
    return "\n\n".join(parts).strip()

# ---------------- unit assembly ----------------

def slugify(s, maxlen=44):
    s = s.replace("œ", "oe").replace("Œ", "Oe").replace("æ", "ae").replace("Æ", "Ae")
    s = unicodedata.normalize("NFKD", s)
    s = "".join(ch for ch in s if not unicodedata.combining(ch))
    s = s.lower()
    s = re.sub(r"[’']", "-", s)
    s = re.sub(r"[^a-z0-9]+", "-", s).strip("-")
    s = re.sub(r"-{2,}", "-", s)
    if len(s) > maxlen:
        s = s[:maxlen].rsplit("-", 1)[0]
    return s


def is_history_chapter(ch):
    num = (ch.get("numShow") or "").strip()
    if num.startswith("Ch."):
        return True
    if ch.get("title", "").startswith("Histoire, périodisation"):
        return True
    return False


def chapter_units():
    units = []
    for label, meta in BOOKS.items():
        d = json.load(open(os.path.join(RAW, meta["toc"])))
        b = d["data"]["viewer"]["books"]["hits"][0]
        chapters = [c for c in b["chapters"] if is_history_chapter(c)]
        def chnum(c):
            m = re.search(r"Ch\.\s*(\d+)", c.get("numShow") or "")
            return int(m.group(1)) if m else 0
        chapters.sort(key=chnum)
        for ch in chapters:
            n = chnum(ch)
            pages = [p for p in ch["pages"] if p.get("thematicName") in KEEP_TYPES
                     and not p.get("premium") and p.get("valid")]
            pages.sort(key=lambda p: (p.get("page") or 0,
                                      TYPE_ORDER.get(p.get("thematicName"), 9)))
            units.append(dict(book=label, meta=meta, num=n, chapter=ch, pages=pages))
    return units


def build():
    os.makedirs(OUT, exist_ok=True)
    report = []
    for u in chapter_units():
        meta = u["meta"]; ch = u["chapter"]
        title = re.sub(r"\s+", " ", ch["title"]).strip()
        base = f"{meta['prefix']}-{u['num']:02d}-{slugify(title)}"
        sections = []
        for p in u["pages"]:
            pid = p["slug"].split("/")[-1]
            path = os.path.join(PAGES, f"{pid}.json")
            if not os.path.exists(path):
                print("MISSING page json:", pid, p.get("displayTitle"))
                continue
            hit = json.load(open(path))["data"]["viewer"]["pages"]["hits"][0]
            body = page_text(hit)
            if not body or wordcount(body) < 20:
                continue
            ptitle = re.sub(r"\s+", " ", (p.get("displayTitle") or p.get("title") or "")).strip()
            sec = (f"### {p['thematicName']} — {ptitle} (manuel p. {p.get('page')})\n"
                   f"SOURCE URL: https://www.lelivrescolaire.fr/page/{pid}\n\n{body}")
            sections.append((p, sec))
        if not sections:
            print("NO CONTENT for", base)
            continue
        head = (f"{meta['title']} — Lelivrescolaire.fr\n"
                f"{ch.get('numShow') or 'Introduction'} — {title}\n"
                f"BOOK URL: https://www.lelivrescolaire.fr/manuels/{meta['uri']}\n")
        full = head + "\n" + "\n\n\n".join(s for _, s in sections) + "\n"
        wc = wordcount(full); bts = len(full.encode("utf-8"))
        # split when over budget, at section boundaries
        if wc > 8300 or bts > 56000:
            # greedy halves at Cours/PPO boundaries
            n_parts = 2 if (wc <= 16600 and bts <= 112000) else 3
            per = wc / n_parts
            parts, cur, curw = [], [], 0
            for p, sec in sections:
                secw = wordcount(sec)
                if cur and curw + secw > per * 1.15 and len(parts) < n_parts - 1:
                    parts.append(cur); cur, curw = [], 0
                cur.append((p, sec)); curw += secw
            if cur:
                parts.append(cur)
            for i, part in enumerate(parts, 1):
                name = f"{base}-pt{i}"
                fullp = (head + f"(Partie {i}/{len(parts)})\n\n"
                         + "\n\n\n".join(s for _, s in part) + "\n")
                open(os.path.join(OUT, name + ".txt"), "w", encoding="utf-8").write(fullp)
                report.append((name, wordcount(fullp), len(fullp.encode('utf-8')),
                               u["book"], title, [q['thematicName'] for q, _ in part]))
        else:
            open(os.path.join(OUT, base + ".txt"), "w", encoding="utf-8").write(full)
            report.append((base, wc, bts, u["book"], title,
                           [q['thematicName'] for q, _ in sections]))
    print(f"\n{'unit':<58} {'words':>6} {'bytes':>6}")
    tot = defaultdict(int)
    for name, wc, bts, book, title, types in report:
        print(f"{name:<58} {wc:>6} {bts:>6}")
        tot[book] += wc; tot["units"] += 1
    print("\nTOTALS:", dict(tot))
    return report


if __name__ == "__main__":
    build()
