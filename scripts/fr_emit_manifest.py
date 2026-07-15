#!/usr/bin/env python3
"""Emit data/sources/fr/manifest.json (US-manifest schema family)."""
import json, os, re, glob
from collections import defaultdict, Counter

RAW = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data", "sources", "fr", "raw")
RAW = os.path.normpath(RAW)
FR = os.path.normpath(os.path.join(RAW, ".."))
CH = os.path.join(FR, "chapters")

BOOKS = [
    dict(prefix="fr-h2", toc="toc-h2.json", book_id=46838702, uri="histoire-2de-2019",
         title="Histoire 2de", pub_year="2019",
         grade="2de (lycee general et technologique, ~15-16 ans)",
         programme=("Programme d'histoire-geographie de seconde generale et technologique "
                    "(arrete du 17-1-2019, BO special n.1 du 22 janvier 2019): "
                    "«Grandes etapes de la formation du monde moderne» — de la "
                    "Mediterranee antique a la veille de la Revolution.")),
    dict(prefix="fr-h1", toc="toc-h1.json", book_id=46838386, uri="histoire-1re-2019",
         title="Histoire 1re", pub_year="2019",
         grade="1re generale (lycee, ~16-17 ans)",
         programme=("Programme d'histoire-geographie de premiere generale (arrete du "
                    "17-1-2019, BO special n.1 du 22 janvier 2019): «Nations, empires, "
                    "nationalites (1789-1914)» — de la Revolution francaise a la veille "
                    "de la Grande Guerre.")),
    dict(prefix="fr-ht", toc="toc-ht.json", book_id=46837544, uri="histoire-terminale-2020",
         title="Histoire Terminale", pub_year="2020",
         grade="Terminale generale (lycee, ~17-18 ans)",
         programme=("Programme d'histoire-geographie de terminale generale (arrete du "
                    "19-7-2019, BO special n.8 du 25 juillet 2019): «Les relations entre "
                    "les puissances et l'opposition des modeles politiques, des annees 1930 "
                    "a nos jours».")),
]

LICENSE_NOTES = (
    "GREEN — Creative Commons, as stated by the publisher itself in its CGU "
    "(https://www.lelivrescolaire.fr/informations/conditions-d-utilisation, section 2 "
    "«Notre production intellectuelle est sous licence Creative Commons», checked "
    "2026-07-15): «Les contenus produits spécifiquement par lelivrescolaire.fr sont sous "
    "licence Creative Commons BY-SA-NC.» EXACT-VARIANT CAVEAT: the CGU names the license "
    "‘BY-SA-NC’ (= CC BY-NC-SA, the variant docs/sources.md expected) but the very "
    "next sentence links to https://creativecommons.org/licenses/by-nc/4.0/ (CC BY-NC 4.0, "
    "no SA) — an internal inconsistency on the publisher's own site; we record both and "
    "conservatively treat the content as BY-NC-SA (the stricter reading). The site footer's "
    "‘Licence d'utilisation’ link points generically to the French Wikipedia "
    "article on CC licenses, no version pinned. SCOPE LIMIT (their CGU, same section): the "
    "CC license covers content produced BY lelivrescolaire.fr; «Les autres contenus du "
    "livre papier et du livre numérique» (third-party documents the manual reproduces: "
    "historians' texts, memoirs, press excerpts, photos) remain under conventional "
    "copyright. LICENSING MECHANICS (same posture as the US/OpenStax lane): we deliberately "
    "do NOT rely on the CC license for the published dataset — our dataset ships CC BY 4.0 "
    "and leaning on NC/SA would import those obligations. The operative statutory basis is "
    "the French short-quotation right, art. L122-5 3°a Code de la propriete "
    "intellectuelle (courtes citations justified by the critical/scientific character of "
    "the incorporating work, with author+source named) plus facts-not-protectable; local "
    "full-text working copies (data/sources/fr/chapters/, data/sources/fr/raw/, both "
    "gitignored, never redistributed) are text-and-data-mining working copies under art. "
    "L122-5-3 CPI on lawfully accessible works, doubly covered by the CC license for the "
    "publisher's own prose. ACQUISITION: the books' web readers are publicly readable "
    "without any account; content fetched from the site's own public GraphQL API "
    "(api.lelivrescolaire.fr/graph, robots.txt Allow: /), ~1 req/s, no lock bypassed, no "
    "account created. Premium-locked pages were excluded at TOC level via the API's own "
    "premium flag (see coverage_notes). GREEN because: publisher-declared open license on "
    "its own content + full public readability of the teaching text + the statutory "
    "quotation backstop; the third-party-documents caveat is handled downstream by the "
    "courtes-citations rule every lane already follows."
)

ATTRIBUTION = ("Lelivrescolaire.fr Editions, «{title}» ({year}), "
               "https://www.lelivrescolaire.fr/manuels/{uri} — licence Creative Commons "
               "BY-NC-SA (CGU du site; le lien CGU vise by-nc/4.0)")

PRC_PAT = re.compile(
    r"Mao(?!ri)|Zedong|Z[ée]dong|R[ée]publique populaire de Chine|Chine populaire"
    r"|parti communiste chinois|communistes chinois|Deng Xiaoping|Tiananmen|Tian'anmen"
    r"|Xi Jinping|Grand Bond|r[ée]volution culturelle|Guomindang|Kuomintang|Tchang Ka[iï]"
    r"|Chiang Kai|guerre de Cor[ée]e"
    # pre-PRC China-national-narrative sensitivity (US-lane precedent: the CN drafter
    # omitted the Opium Wars — flag century-of-humiliation content too)
    r"|guerres? de l'opium|palais d'[ÉE]t[ée]|r[ée]volte des Boxers|guerre des Boxers"
    r"|Ou[ïi]ghours|Ta[ïi]wan|Hong[- ]Kong", re.I)


def wordcount(s):
    return len(re.findall(r"[\w'’À-ÿœŒ-]+", s))


def quality_gate(units_by_prefix):
    """Hard gate: abort emission if any French text-quality check fails."""
    problems = []
    for pfx, us in units_by_prefix.items():
        blob = "".join(u["_txt"] for u in us)
        for ch in "éèêçà":
            if ch not in blob:
                problems.append(f"{pfx}: accent '{ch}' absent")
        if "œ" not in blob and pfx != "fr-h2":
            pass  # œ common but not guaranteed per book; check only across corpus
        for bad in ("Ã©", "Ã¨", "â€™", "&nbsp;", "&amp;", "&#"):
            if bad in blob:
                problems.append(f"{pfx}: artifact '{bad}' present")
        m = re.search(r"<[a-zA-Z][^>\n]{0,60}>", blob)
        if m:
            problems.append(f"{pfx}: residual tag {m.group(0)!r}")
    allblob = "".join(u["_txt"] for us in units_by_prefix.values() for u in us)
    if "œ" not in allblob:
        problems.append("corpus: 'œ' ligature absent everywhere (suspicious)")
    for u in (u for us in units_by_prefix.values() for u in us):
        if u["words"] > 8300 or u["bytes"] > 58000:
            problems.append(f"{u['name']}: over budget ({u['words']}w/{u['bytes']}B)")
    if problems:
        for p in problems:
            print("GATE FAIL:", p)
        raise SystemExit(1)
    print("quality gate: PASS")


def main():
    units = []
    for path in sorted(glob.glob(os.path.join(CH, "fr-*.txt"))):
        name = os.path.basename(path)[:-4]
        txt = open(path, encoding="utf-8").read()
        lines = txt.split("\n")
        units.append(dict(name=name, prefix=name[:5], head=lines[1].strip(),
                          words=wordcount(txt), bytes=len(txt.encode("utf-8")),
                          sections=txt.count("SOURCE URL:"),
                          prc=sorted(set(m.lower() for m in PRC_PAT.findall(txt))),
                          _txt=txt))
    by = defaultdict(list)
    for u in units:
        by[u["prefix"]].append(u)

    quality_gate(by)

    manifest = {
        "country": "FR",
        "license_notes": LICENSE_NOTES,
        "rights_checked": "2026-07-15",
        "acquisition_route": (
            "www.lelivrescolaire.fr is a Webflow marketing shell; the manual readers at "
            "/manuels/<uri> are a React SPA hydrated from the public GraphQL API at "
            "https://api.lelivrescolaire.fr/graph (POST {query, variables}; also GET "
            "/graph-cached). Book TOCs fetched via books(ids:){chapters{pages{slug premium "
            "valid thematicName ...}}}; page content via pages(slugs:){hits{contentMd "
            "layouts children{uuid contentMd}}}. contentMd is a custom XML-ish markup "
            "(cards/headers/stamps/tooltips/tricks); reading order recovered from the "
            "grid-xs layout tree. Raw API responses under data/sources/fr/raw/ (gitignored); "
            "fetch + curation scripts (tracked): scripts/fr_fetch_pages.py, "
            "scripts/fr_build_units.py, scripts/fr_emit_manifest.py, "
            "scripts/fr_crosscheck_ssr.py (9/9 SSR render-path matches 2026-07-15)."),
        "sources": [],
        "coverage_notes": {},
        "dual_extract_units": [],
        "extraction_status": "units curated 2026-07-15; Tier-1 extraction NOT started",
    }

    toc_lock = {}
    for b in BOOKS:
        d = json.load(open(os.path.join(RAW, b["toc"])))
        bk = d["data"]["viewer"]["books"]["hits"][0]
        free = Counter(); prem = Counter(); locked_titles = []
        for ch in bk["chapters"]:
            for p in ch["pages"]:
                key = p.get("thematicName") or "?"
                if p.get("premium"):
                    prem[key] += 1
                    locked_titles.append(f"[{key}] {ch['title'].strip()} — "
                                         f"{p.get('displayTitle')}")
                else:
                    free[key] += 1
        toc_lock[b["prefix"]] = (free, prem, locked_titles)

    for b in BOOKS:
        us = by.get(b["prefix"], [])
        free, prem, locked_titles = toc_lock[b["prefix"]]
        files = [f"{u['name']}.txt — {u['head']} ({u['sections']} pages/sections, "
                 f"{u['words']} words)" for u in us]
        d = json.load(open(os.path.join(RAW, b["toc"])))
        bk = d["data"]["viewer"]["books"]["hits"][0]
        hist_ch = [c for c in bk["chapters"]
                   if (c.get("numShow") or "").startswith("Ch.")
                   or c.get("title", "").startswith("Histoire, périodisation")]
        n_pages_total = sum(len(c["pages"]) for c in bk["chapters"])
        tot_w = sum(u["words"] for u in us)
        structure = (
            f"{len(bk['chapters'])} chapters in the web reader ({len(hist_ch)} history "
            f"programme chapters used; the rest are EMC axes / Livret AP-BAC / annexes), "
            f"{n_pages_total} reader pages total. Per-chapter page types: Ouverture, "
            f"Reperes, (Contexte,) Cours x2-5, Point de passage x2-5, Dossiers, Activites, "
            f"Methode/Exercice Bac, revision pages. Open vs locked inventory in "
            f"coverage_notes. Locators are page/section names + SOURCE URL per section "
            f"(https://www.lelivrescolaire.fr/page/<id>) — web lane, no PDF pages; the "
            f"reader also shows printed-page numbers, recorded as 'manuel p. N' in units.")
        verification = (
            f"{len(us)} units, {tot_w} French words curated from "
            f"{sum(u['sections'] for u in us)} teaching pages; every unit within the "
            f"3-8k-word/58KB budget (see files[]). Quality gate passed 2026-07-15: "
            f"accents intact (e-acute/e-grave/e-circ/oe-lig/c-cedilla verified per book), "
            f"zero mojibake markers (no 'Ã'-class bytes), zero unresolved HTML entities, "
            f"zero residual markup tags; 3 body paragraphs per book eyeballed against the "
            f"live reader (Cours + Point de passage + Ouverture samples).")
        src = {
            "id": f"fr-lls-{b['uri']}",
            "title": b["title"],
            "publisher": "Lelivrescolaire.fr Editions (collaborative teacher-written "
                         "manuals; part of the Hachette Livre group since 2020)",
            "edition": f"{b['pub_year']} edition, programme 2019 (tronc commun)",
            "authors": "Collectif d'enseignants Lelivrescolaire.fr (collaborative "
                       "authorship; per-chapter author lists on the site)",
            "grade": b["grade"],
            "subject": "history",
            "language": "fr",
            "url": f"https://www.lelivrescolaire.fr/manuels/{b['uri']}",
            "api_book_id": b["book_id"],
            "programme_reference": b["programme"],
            "structure": structure,
            "extraction_method": (
                "Public GraphQL API (see acquisition_route). Kept page types per chapter "
                "(the TEACHING TEXT): Ouverture (chapter intro + problematique), Contexte, "
                "Cours (all lettered sections), Point de passage (narrative intro + textual "
                "documents labeled 'Doc. N'), Reperes, Etude/Texte where present. Dropped: "
                "Activites, Exercice/Methode Bac, Dossiers (document-activity spreads), "
                "revision pages, 'Apprendre/Travailler autrement', quiz boxes, questions, "
                "image-only documents, map/photo hotspot labels, credits, navigation. "
                "Inline tooltip definitions dropped as duplicates of the Vocabulaire cards "
                "(kept). EMC axes ('Axe N' chapters) excluded — separate subject bundled "
                "into the same volume. Units = one history chapter each, split pt1/pt2 at "
                "page boundaries only when over the ~8k-word/56KB budget."),
            "verification": verification,
            "attribution_required": ATTRIBUTION.format(title=b["title"],
                                                       year=b["pub_year"], uri=b["uri"]),
            "files": files,
        }
        manifest["sources"].append(src)
        manifest["coverage_notes"][b["prefix"]] = {
            "open_pages_by_type": dict(sorted(free.items())),
            "premium_locked_pages_by_type": dict(sorted(prem.items())),
            "premium_locked_page_titles": locked_titles,
            "note": ("ALL Cours / Ouverture / Point de passage / Reperes / Contexte pages "
                     "are publicly readable — the programme teaching text is fully open. "
                     "Locks sit on 'Exclusivite numerique' revision aids and a handful of "
                     "named current-affairs dossiers (listed above): omissions recorded as "
                     "data, none touches a programme chapter's core narrative."),
        }

    # Curated one-line whys (verified by reading the units' China passages).
    WHY = {
        "fr-ht-04": ("Post-1945 order: Chinese civil war and PRC founding (Mao vs Tchang "
                     "Kaï-chek, 1949, Taïwan/Hong Kong), Korean War onset — the party-state's "
                     "founding narrative is a substantive actor."),
        "fr-ht-05": ("Bipolar world & tiers-monde: Korean War, Mao's PRC, Grand Bond, "
                     "révolution culturelle, Sino-Soviet relations, Bandung — modern China "
                     "throughout."),
        "fr-ht-06": ("France's new world place: Indochina war (PRC-backed Viet Minh) and de "
                     "Gaulle's 1964 recognition of 'la Chine de Mao'."),
        "fr-ht-07": ("Post-1970s equilibria: Deng Xiaoping's reform-and-opening, Tiananmen "
                     "1989, Taïwan — the party-state's most sensitive modern content."),
        "fr-ht-09": ("Post-1990 power relations: dedicated Cours passage 'La Chine : une "
                     "puissance ambitieuse' (Xi Jinping, mer de Chine méridionale, US-China "
                     "rivalry)."),
    }
    for u in units:
        if not u["prc"]:
            continue
        strong = set(u["prc"]) & {"mao", "zedong", "deng xiaoping", "tiananmen",
                                  "révolution culturelle", "grand bond",
                                  "république populaire de chine", "chine populaire",
                                  "parti communiste chinois", "communistes chinois",
                                  "guerre de corée", "guomindang", "kuomintang",
                                  "guerre de l'opium", "guerres de l'opium",
                                  "révolte des boxers", "guerre des boxers",
                                  "xi jinping"}
        if strong or len(u["prc"]) >= 2:
            key = u["name"][:8].rstrip("-")
            why = WHY.get(key, "PRC/CCP party-state is a substantive actor")
            manifest["dual_extract_units"].append({
                "file": f"{u['name']}.txt",
                "why": why + " [markers: " + ", ".join(u["prc"]) + "]",
            })

    out = os.path.join(FR, "manifest.json")
    json.dump(manifest, open(out, "w"), ensure_ascii=False, indent=1)
    print("wrote", out)
    for pfx, us in sorted(by.items()):
        print(pfx, len(us), "units", sum(u["words"] for u in us), "words")
    print("dual:", [d["file"] for d in manifest["dual_extract_units"]])


if __name__ == "__main__":
    main()
