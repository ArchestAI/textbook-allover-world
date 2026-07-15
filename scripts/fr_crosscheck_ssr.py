#!/usr/bin/env python3
"""Independent render-path verification: for N sample pages per book, fetch the
public reader URL (www.lelivrescolaire.fr/page/<id>), extract the SSR
__PRELOADED_STATE__ hydrated page entity, and diff its children contentMd against
what the GraphQL API returned. Confirms our curated text matches what a reader sees."""
import json, os, re, subprocess, sys, time

RAW = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data", "sources", "fr", "raw")
RAW = os.path.normpath(RAW)
UA = ("Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/126.0 Safari/537.36")

SAMPLES = {}  # filled in __main__ from TOCs: book -> [(type, slug_id, title)...]


def fetch_ssr_page(pid):
    r = subprocess.run(["curl", "-sS", "--compressed", "-L", "--max-time", "40",
                        "-A", UA, f"https://www.lelivrescolaire.fr/page/{pid}"],
                       capture_output=True, timeout=60)
    html = r.stdout.decode("utf-8", errors="replace")
    m = re.search(r"window\.__PRELOADED_STATE__\s*=\s*", html)
    if not m:
        return None
    s = html[m.end():]
    blob = s[:s.find("</script>")].strip().rstrip(";")
    d = json.loads(blob)
    pages = d.get("entities", {}).get("pages", {})
    rich = [v for v in pages.values()
            if isinstance(v, dict) and v.get("children")]
    return rich[0] if rich else None


def norm(md):
    return re.sub(r"\s+", " ", md or "").strip()


def main():
    picks = []
    for label, toc in [("2de", "toc-h2.json"), ("1re", "toc-h1.json"), ("ht", "toc-ht.json")]:
        d = json.load(open(os.path.join(RAW, toc)))
        b = d["data"]["viewer"]["books"]["hits"][0]
        got = {}
        for ch in b["chapters"]:
            if not ((ch.get("numShow") or "").startswith("Ch.")):
                continue
            for p in ch["pages"]:
                t = p.get("thematicName")
                if t in ("Cours", "Point de passage", "Ouverture") and t not in got \
                        and not p.get("premium"):
                    pid = p["slug"].split("/")[-1]
                    if os.path.exists(os.path.join(RAW, "pages", f"{pid}.json")):
                        got[t] = (pid, p.get("displayTitle"))
            if len(got) == 3:
                break
        for t, (pid, title) in got.items():
            picks.append((label, t, pid, title))

    ok = bad = 0
    for label, t, pid, title in picks:
        api = json.load(open(os.path.join(RAW, "pages", f"{pid}.json")))
        hit = api["data"]["viewer"]["pages"]["hits"][0]
        api_kids = {norm(c.get("contentMd")) for c in (hit.get("children") or [])}
        ssr = fetch_ssr_page(pid)
        time.sleep(1.2)
        if not ssr:
            print(f"MISS {label} {t} page/{pid} — no SSR state")
            bad += 1
            continue
        ssr_kids = {norm(c.get("contentMd")) for c in (ssr.get("children") or [])}
        inter = api_kids & ssr_kids
        verdict = "MATCH" if (len(inter) >= max(1, min(len(api_kids), len(ssr_kids)) - 1)) else "DIFF"
        if verdict == "MATCH":
            ok += 1
        else:
            bad += 1
        print(f"{verdict} {label:>3} {t:<16} page/{pid} «{(title or '')[:46]}» "
              f"api_children={len(api_kids)} ssr_children={len(ssr_kids)} common={len(inter)}")
    print(f"\ncross-check: {ok} match, {bad} problem")
    return 0 if bad == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
