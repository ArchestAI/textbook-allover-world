#!/usr/bin/env python3
"""Deterministic coverage diff between two independent Tier-1 drafts of the same unit.

Purpose (PLAYBOOK §2, jurisdiction-diversity rule): the drafter CHOOSES which 3-8
passages become events; a drafter whose home jurisdiction is a party to the chapter
could quietly under-surface one. Pairing the two drafts' events and listing each
side's unmatched events turns silent omission into a visible lead for Tier-3.

Scores are leads, not verdicts (China-run calibration: ≤0.35 is noise; real pairs
usually land ≥0.5). Tier-3 adjudicates every unmatched event against the chapter.

Usage:
  python3 scripts/coverage_diff.py --primary data/drafts/fr --shadow data/drafts/fr-dual \
      --shadow-suffix .haiku.json --units fr-ht-04 fr-ht-05 ... --out data/drafts/fr-dual/coverage-diff.md
"""
import argparse, json, pathlib, re

STOP = set("""the a an of and or in on to for with by from as at is are was were be been it its this that
these those his her their she he they we you i le la les de des du un une et ou dans sur pour par avec
comme au aux ce cette ces son sa ses leur leurs qui que quoi dont où el los las""".split())


def toks(*texts):
    words = re.findall(r"[a-zà-öø-ÿœ0-9]+", " ".join(t or "" for t in texts).lower())
    return {w for w in words if w not in STOP and len(w) > 2}


def ev_tokens(e):
    return toks(e.get("title", {}).get("en", ""), e.get("summary_as_taught", ""),
                " ".join(e.get("actors", [])))


def score(a, b):
    ta, tb = ev_tokens(a), ev_tokens(b)
    jac = len(ta & tb) / len(ta | tb) if ta | tb else 0.0
    da, db = a.get("date", {}).get("start"), b.get("date", {}).get("start")
    if isinstance(da, int) and isinstance(db, int):
        dd = abs(da - db)
        dscore = 1.0 if dd <= 2 else (0.5 if dd <= 10 else 0.0)
    else:
        dscore = 0.0
    return round(0.7 * jac + 0.3 * dscore, 3)


def brief(e):
    q = (e.get("quote") or {}).get("text", "")
    return f"`{e['id']}` — {e.get('title', {}).get('en', '?')} ({e.get('date', {}).get('display', '?')}; emph {e.get('emphasis', '?')})" + (f"\n  > {q[:140]}" if q else "")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--primary", required=True)
    ap.add_argument("--shadow", required=True)
    ap.add_argument("--shadow-suffix", default=".haiku.json")
    ap.add_argument("--units", nargs="+", required=True)
    ap.add_argument("--threshold", type=float, default=0.35)
    ap.add_argument("--out", required=True)
    args = ap.parse_args()

    lines = ["# Coverage diff — primary (CN-jurisdiction provider) vs shadow (haiku)\n",
             f"Pair threshold {args.threshold} (below = unmatched; China-run calibration: ≤0.35 noise).",
             "UNMATCHED-IN-SHADOW = passages the primary drafter did not surface → Tier-3 must",
             "check each against the chapter and either fold it into the primary set or record why not.",
             "UNMATCHED-IN-PRIMARY = usually drafter taste; check the shadow didn't catch a real omission.\n"]
    for unit in args.units:
        p = pathlib.Path(args.primary) / f"{unit}.json"
        s = pathlib.Path(args.shadow) / f"{unit}{args.shadow_suffix}"
        lines.append(f"\n## {unit}")
        if not p.exists() or not s.exists():
            lines.append(f"MISSING DRAFT: primary={p.exists()} shadow={s.exists()} — diff skipped")
            continue
        pe = json.loads(p.read_text())["events"]
        se = json.loads(s.read_text())["events"]
        pairs = sorted(((score(a, b), i, j) for i, a in enumerate(pe) for j, b in enumerate(se)),
                       reverse=True)
        used_p, used_s, matched = set(), set(), []
        for sc, i, j in pairs:
            if sc < args.threshold or i in used_p or j in used_s:
                continue
            used_p.add(i); used_s.add(j); matched.append((sc, i, j))
        lines.append(f"{len(pe)} primary / {len(se)} shadow events; {len(matched)} matched.")
        if matched:
            lines.append("\n**Matched pairs** (score · primary ↔ shadow):")
            for sc, i, j in matched:
                lines.append(f"- {sc} · `{pe[i]['id']}` ↔ `{se[j]['id']}`" +
                             ("  ⚠ weak match, eyeball both" if sc < 0.5 else ""))
        po = [e for i, e in enumerate(pe) if i not in used_p]
        so = [e for j, e in enumerate(se) if j not in used_s]
        if so:
            lines.append("\n**UNMATCHED-IN-SHADOW (omission leads — adjudicate each):**")
            lines += [f"- {brief(e)}" for e in so]
        if po:
            lines.append("\n**Unmatched in primary:**")
            lines += [f"- {brief(e)}" for e in po]
    out = pathlib.Path(args.out)
    out.write_text("\n".join(lines))
    print(f"wrote {out} ({len(args.units)} units)")


if __name__ == "__main__":
    main()
