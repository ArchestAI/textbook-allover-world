#!/usr/bin/env python3
"""Fetch lelivrescolaire.fr page content via their public GraphQL API.
Polite: 1 req/s, resumable (skips already-saved pages). Public content only —
premium pages are skipped by TOC flag (and would need auth we don't have anyway).
"""
import json, os, subprocess, sys, time

RAW = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data", "sources", "fr", "raw")
RAW = os.path.normpath(RAW)
API = "https://api.lelivrescolaire.fr/graph"
UA = "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0 Safari/537.36"

KEEP_TYPES = {"Ouverture", "Contexte", "Cours", "Point de passage", "Repères",
              "Concept", "Biographie", "Texte", "Étude"}

BOOKS = [
    ("2de", "toc-h2.json"),
    ("1re", "toc-h1.json"),
    ("ht",  "toc-ht.json"),
]

QUERY = ("query ($slugs: [String]!) { viewer { pages(slugs: $slugs, hasNewDesign: true) "
         "{ hits { id displayTitle title valid page nbPages slug layouts contentMd "
         "children { id uuid contentMd } } } } }")


def is_history_chapter(ch):
    num = (ch.get("numShow") or "").strip()
    if num.startswith("Ch."):
        return True
    # 2de intro chapter (no numShow, starts at page 1)
    if ch.get("title", "").startswith("Histoire, périodisation"):
        return True
    return False


def wanted_pages():
    out = []
    for label, tocfile in BOOKS:
        d = json.load(open(os.path.join(RAW, tocfile)))
        b = d["data"]["viewer"]["books"]["hits"][0]
        for ch in b["chapters"]:
            if not is_history_chapter(ch):
                continue
            for p in ch["pages"]:
                if p.get("thematicName") in KEEP_TYPES:
                    if p.get("premium"):
                        print(f"SKIP premium: {label} {p['slug']} {p.get('displayTitle')}")
                        continue
                    if not p.get("valid"):
                        print(f"SKIP invalid: {label} {p['slug']}")
                        continue
                    out.append((label, ch, p))
    return out


def fetch(slug, tries=3):
    body = json.dumps({"query": QUERY, "variables": {"slugs": [slug]}})
    last = None
    for i in range(tries):
        try:
            r = subprocess.run(
                ["curl", "-sS", "--compressed", "--max-time", "45",
                 "-H", "Content-Type: application/json", "-H", f"User-Agent: {UA}",
                 "-X", "POST", API, "-d", body],
                capture_output=True, timeout=60)
            if r.returncode == 0 and r.stdout:
                return json.loads(r.stdout.decode("utf-8"))
            last = f"curl rc={r.returncode} {r.stderr.decode()[:120]}"
        except Exception as e:
            last = str(e)
        time.sleep(3 * (i + 1))
    raise RuntimeError(last or "unknown")


def main():
    pages = wanted_pages()
    print(f"total wanted pages: {len(pages)}")
    outdir = os.path.join(RAW, "pages")
    os.makedirs(outdir, exist_ok=True)
    done = fail = 0
    for label, ch, p in pages:
        pid = p["slug"].split("/")[-1]
        path = os.path.join(outdir, f"{pid}.json")
        if os.path.exists(path) and os.path.getsize(path) > 200:
            done += 1
            continue
        try:
            d = fetch(p["slug"])
            hits = d.get("data", {}).get("viewer", {}).get("pages", {}).get("hits") or []
            if not hits:
                print(f"EMPTY {label} {p['slug']} {p.get('displayTitle')}")
                fail += 1
            else:
                json.dump(d, open(path, "w"), ensure_ascii=False)
                done += 1
        except Exception as e:
            print(f"ERR {label} {p['slug']}: {e}")
            fail += 1
        time.sleep(1.0)
        if (done + fail) % 25 == 0:
            print(f"...progress {done+fail}/{len(pages)} (fail {fail})", flush=True)
    print(f"DONE fetched={done} fail={fail}")


if __name__ == "__main__":
    main()
