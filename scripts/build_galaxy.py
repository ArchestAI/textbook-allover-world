#!/usr/bin/env python3
"""build_galaxy.py — One Earth as a cluster of thirteen galaxies (WebGL2).

Reads viz/data.json (+ data/countries.json), lays every textbook event out as a
star inside its country's galaxy, derives cross-country links (same event key,
same figure), builds per-country nebula clouds, and splices the compact JSON
into viz/galaxy/template.html → viz/galaxy/<variant>.html.

Variants (--variant, or 'all'):
  spiral-now   two-armed spiral per country, TODAY at the core, deep past at the rim
  spiral-past  same spiral, deep past at the core, today at the rim
  clock        flat disc per country, angle = time (12 o'clock = today)
  tower        one helix: height = time, thirteen country strands twisting up
  force        link-driven force layout seeded from spiral-now (galaxies deform toward each other)

Prose (summary / quote / framing) is NOT embedded — the page fetches the site's
existing viz/data/detail/<CC>.json on demand, so serve over http.
"""
import argparse, json, math, os, sys, random
from collections import defaultdict, Counter
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parent.parent
VIZ = ROOT / "viz"
OUT = VIZ / "galaxy"

ap = argparse.ArgumentParser()
ap.add_argument("--variant", default="all")
ap.add_argument("--seed", type=int, default=7)
args = ap.parse_args()
random.seed(args.seed); np.random.seed(args.seed)

D = json.load(open(VIZ / "data.json", encoding="utf-8"))
CTRY = json.load(open(ROOT / "data" / "countries.json", encoding="utf-8"))["countries"]
CC = [c["code"] for c in CTRY]; CIDX = {c: i for i, c in enumerate(CC)}
EV = [e for e in D["events"] if e["country"] in CIDX]
EV.sort(key=lambda e: (CIDX[e["country"]], e["date"]["start"], e["id"]))
N = len(EV); EID = {e["id"]: i for i, e in enumerate(EV)}
KEYS = {k["key"]: k for k in D["alignKeys"]}

# ---------------- time scale: era-piecewise, 0 = deep past … 1 = now ----------------
# matches the site's era tabs; the deep past (<1000 BCE) is log-compressed
BRK = [-1000, 500, 1500, 1800, 1900, 1945, 2026]
FRAC = [0.07, 0.17, 0.31, 0.46, 0.60, 0.76, 1.00]
def tnorm(y):
    if y < -1000:
        a = math.log10(2026 - y); a0 = math.log10(3026); a1 = math.log10(6.0e6 + 2026)
        return FRAC[0] * (1 - (a - a0) / (a1 - a0))
    lo, flo = -1000, FRAC[0]
    for b, f in zip(BRK[1:], FRAC[1:]):
        if y <= b: return flo + (f - flo) * (y - lo) / (b - lo)
        lo, flo = b, f
    return 1.0
T = np.array([tnorm(e["date"]["start"]) for e in EV])
YEAR = [e["date"]["start"] for e in EV]

# ---------------- themes → families (colour lens) ----------------
FAM = {
 "heroic": ["heroism","sacrifice","martyrdom","duty-rules","mercy-in-victory"],
 "freedom": ["liberation","justice-cry","popular-sovereignty","resource-sovereignty","interfaith-unity",
             "women-rising","tolerance","rule-of-law","one-earth","sacred-land"],
 "mind": ["word-power","art-soul","knowledge-quest","looking-inward","refusing-gold","critical-eye",
          "guardians-of-memory","taught-the-world","golden-age","generosity"],
 "builders": ["builders","state-building","reform","unification","ethnic-fusion","exploration","common-life",
              "cradle-of-humankind","maat-justice"],
 "wound": ["endurance","defeat-reckoning","never-again","uprooted","inner-war","flood-memory","unequal-treaty",
           "foreign-exploitation","colonial-extraction","immigrant-exclusion","ordained-hierarchy","thwarted-reform",
           "reform-unravels","crushed-dissent"],
 "warning": ["power-hunger","ideology-versus-expertise"],
}
FAMOF = {t: f for f, ts in FAM.items() for t in ts}
FAMS = list(FAM.keys()) + ["none"]
THEMES = sorted({t for e in EV for t in e.get("themes") or []})
TIDX = {t: i for i, t in enumerate(THEMES)}

# ---------------- stance ----------------
ST = {}
for k, v in D["mined"]["stance"].items():
    ST[k] = v
def stance_group(eid):
    s = ST.get(eid) or {}
    u, c = bool(s.get("u")), bool(s.get("c"))
    return 0 if (u and not c) else 1 if (c and not u) else 2 if (u and c) else 3   # virtue / warning / both / none

# ---------------- palette + lenses ----------------
PAL = []
def pc(h): PAL.append(h); return len(PAL) - 1
# stance × brightness (emphasis ≤3 / 4 / 5)
STANCE_RAMP = [
  [pc("#c9a55a"), pc("#f0c46a"), pc("#ffe6a8")],   # virtue  — gold
  [pc("#5d6fb8"), pc("#7f95e8"), pc("#b4c4ff")],   # warning — blue-violet
  [pc("#b25a86"), pc("#e07bb0"), pc("#ffb6da")],   # both    — rose
  [pc("#8a8f9c"), pc("#b5bbc8"), pc("#e4e8f0")],   # none    — pale grey
]
FAM_COL = {"heroic": "#ffd27a", "freedom": "#ff8f6b", "mind": "#cfe4ff", "builders": "#6fd6c8",
           "wound": "#b79bff", "warning": "#ff5f7a", "none": "#b5bbc8"}
FAM_IDX = {f: pc(c) for f, c in FAM_COL.items()}
ERA_COLS = ["#4a63c8", "#6f8be0", "#98b2f0", "#c7d4f4", "#f1e9d6", "#ffd9a0", "#ffb86b", "#ff9860"]
ERA_IDX = [pc(c) for c in ERA_COLS]
CTRY_IDX = [pc(c["color"]) for c in CTRY]
def era_bin(t):
    return min(7, int(t * 8))
lens_stance, lens_theme, lens_era, lens_ctry, lens_about = [], [], [], [], []
for i, e in enumerate(EV):
    em = e.get("emphasis") or 3
    b = 0 if em <= 3 else 1 if em == 4 else 2
    lens_stance.append(STANCE_RAMP[stance_group(e["id"])][b])
    th = e.get("themes") or []
    fam = Counter(FAMOF.get(t, "none") for t in th).most_common(1)[0][0] if th else "none"
    lens_theme.append(FAM_IDX[fam])
    lens_era.append(ERA_IDX[era_bin(T[i])])
    lens_ctry.append(CTRY_IDX[CIDX[e["country"]]])
    others = [c for c in (e.get("about") or []) if c in CIDX and c != e["country"]]
    lens_about.append(CTRY_IDX[CIDX[others[0]]] if others else CTRY_IDX[CIDX[e["country"]]])

# ---------------- links ----------------
LABELS, LIDX = [], {}
def lab(s):
    if s not in LIDX: LIDX[s] = len(LABELS); LABELS.append(s)
    return LIDX[s]
edges = {}   # (a,b) -> [w, kind, label]
def link(a, b, w, kind, label):
    if a == b: return
    if a > b: a, b = b, a
    cur = edges.get((a, b))
    if cur is None or w > cur[0]: edges[(a, b)] = [w, kind, label]
def nearest_cross(members, per=2):
    """for each member, its `per` nearest-in-time members from OTHER countries"""
    out = []
    by = defaultdict(list)
    for i in members: by[EV[i]["country"]].append(i)
    for i in members:
        cands = [(abs(T[j] - T[i]), j) for j in members if EV[j]["country"] != EV[i]["country"]]
        cands.sort()
        for _, j in cands[:per]: out.append((i, j))
    return out
keyev = defaultdict(list)
for i, e in enumerate(EV):
    a = e.get("alignment") or {}
    for k in ([a.get("global_key")] if a.get("global_key") else []) + (a.get("also") or []):
        keyev[k].append(i)
for k, mem in keyev.items():
    meta = KEYS.get(k, {}); kind = meta.get("kind", "event"); title = meta.get("title") or k
    w = 3 if kind == "event" else 2
    for a, b in nearest_cross(mem, 2): link(a, b, w, 0 if kind == "event" else 1, lab(title))
NODE_KEYS = [[] for _ in range(N)]
KEYLIST = [{"key": k["key"], "kind": k["kind"], "title": k["title"], "note": k.get("note", "")} for k in D["alignKeys"]]
KIDX = {k["key"]: i for i, k in enumerate(KEYLIST)}
for k, mem in keyev.items():
    if k in KIDX:
        for i in mem: NODE_KEYS[i].append(KIDX[k])
FIGS = [f for f in D["mined"]["figures"] if f.get("kind") in ("person", "people", "dynasty", "deity")]
NODE_FIGS = [[] for _ in range(N)]
FIGLIST = []
for f in FIGS:
    mem = [EID[x] for c, l in f["events"].items() for x in l if x in EID]
    if len(mem) < 2: continue
    fi = len(FIGLIST); FIGLIST.append(f["canonical_en"])
    for i in mem: NODE_FIGS[i].append(fi)
    if len(mem) > 60: continue
    for a, b in nearest_cross(mem, 2): link(a, b, 1, 2, lab(f["canonical_en"]))
# chronological chain: consecutive events of one textbook (kind 3, no label)
for c in CC:
    idx = sorted([i for i, e in enumerate(EV) if e["country"] == c], key=lambda i: (T[i], EV[i]["id"]))
    for a, b in zip(idx, idx[1:]):
        link(a, b, 2, 3, -1)
# the gaze: which countries each event is *about* (other than its own)
ABOUT = [[CIDX[c] for c in (e.get("about") or []) if c in CIDX and c != e["country"]] for e in EV]
EA = [a for (a, b) in edges]; EB = [b for (a, b) in edges]
EW = [v[0] for v in edges.values()]; EK = [v[1] for v in edges.values()]; EL = [v[2] for v in edges.values()]
deg = Counter(); xdeg = Counter()
for (a, b), v in edges.items():
    deg[a] += 1; deg[b] += 1
    if EV[a]["country"] != EV[b]["country"]: xdeg[a] += 1; xdeg[b] += 1
print(f"events {N} · edges {len(edges)} (event-key {EK.count(0)}, spirit {EK.count(1)}, figure {EK.count(2)}) · isolated {sum(1 for i in range(N) if deg[i]==0)}")

# ---------------- star size: emphasis first, cross-links second ----------------
SZ = []
for i, e in enumerate(EV):
    em = e.get("emphasis") or 3
    s = 0.10 + 0.16 * (em - 1) ** 1.35 / 4 ** 1.35 * 4 + 0.30 * min(1, xdeg[i] / 10)   # 5-star & shared ⇒ big
    SZ.append(round(min(1.0, s), 3))

# ---------------- important nodes: decided in advance, per country ----------------
# the textbook's defining stories: emphasis first, then how many other textbooks tell it
IMP = [0] * N
for c in CC:
    idx = [i for i, e in enumerate(EV) if e["country"] == c]
    idx.sort(key=lambda i: (-(EV[i].get("emphasis") or 3), -xdeg[i], -deg[i], T[i]))
    k = max(6, min(22, round(0.06 * len(idx))))
    for i in idx[:k]: IMP[i] = 1
print("important nodes:", sum(IMP))

# ---------------- galaxy centres: geography, relaxed so discs don't overlap ----------------
GEO = {"IN": (20, 78), "GR": (39, 22), "TR": (39, 35), "ET": (9, 40), "JP": (36, 138), "MX": (23, -102),
       "IR": (32, 53), "EG": (26, 30), "CN": (35, 104), "US": (38, -97), "FR": (46, 2), "SG": (1, 103), "RU": (58, 80)}
CNT = Counter(e["country"] for e in EV)
GR = {c: 120 + 9.5 * math.sqrt(CNT[c]) for c in CC}          # disc radius (world units)
def galaxy_centres():
    P = {}
    for c in CC:
        lat, lon = GEO[c]
        P[c] = np.array([(lon - 40) * 9.0, 0.0, -(lat - 30) * 11.0])
    for it in range(400):                                     # relax overlaps
        for a in CC:
            for b in CC:
                if a >= b: continue
                d = P[b] - P[a]; L = np.linalg.norm(d[[0, 2]]) + 1e-6
                need = (GR[a] + GR[b]) * 1.25
                if L < need:
                    push = (need - L) * 0.5 * d / L; push[1] = 0
                    P[a] -= push * 0.5; P[b] += push * 0.5
    # centre the cluster, add a gentle bowl in y so the cluster has depth
    m = np.mean([P[c] for c in CC], axis=0)
    for c in CC:
        P[c] = P[c] - m
        P[c][1] = -0.00006 * (P[c][0] ** 2 + P[c][2] ** 2) + random.uniform(-90, 90)
    return P
CEN = galaxy_centres()
TILT = {c: (random.uniform(-0.28, 0.28), random.uniform(0, 6.28)) for c in CC}   # small per-galaxy disc tilt
def disc_basis(c, tilt=True):
    """orthonormal (u, v, n) for the galaxy disc: u,v span the disc, n is its normal (≈ +y)"""
    a, b = TILT[c] if tilt else (0.0, 0.0)
    n = np.array([math.sin(a) * math.cos(b), math.cos(a), math.sin(a) * math.sin(b)])
    u = np.cross(n, [0, 0, 1.0]); u /= np.linalg.norm(u)
    v = np.cross(n, u)
    return u, v, n

def theme_lane(e):
    th = e.get("themes") or []
    if not th: return 0.0
    h = (TIDX[th[0]] * 2654435761) % 1000 / 1000.0
    return h - 0.5
rng = np.random.default_rng(args.seed)
def gauss(s): return float(rng.normal(0, s))

def layout_spiral(core_now=True, turns=1.35):
    P = np.zeros((N, 3))
    for i, e in enumerate(EV):
        c = e["country"]; R = GR[c]; u, v, n = disc_basis(c)
        t = T[i]
        s = (1 - t) if core_now else t                          # 0 = core … 1 = rim
        r = R * (0.02 + 0.98 * s ** (1.0 if core_now else 0.9))
        arm = 0 if e.get("subject") != "world-history" else 1     # national arm / world arm
        th = arm * math.pi + turns * 2 * math.pi * s + 0.7
        r += R * (0.09 * theme_lane(e) + gauss(0.03)) * (0.35 + s)
        th += gauss(0.09) + gauss(0.10) * (1 - s)
        h = R * gauss(0.022) * (1.3 - s)                          # thick core, thin rim
        P[i] = CEN[c] + u * (r * math.cos(th)) + v * (r * math.sin(th)) + n * h
    return P

def layout_clock():
    P = np.zeros((N, 3))
    for i, e in enumerate(EV):
        c = e["country"]; R = GR[c]; u, v, n = disc_basis(c)
        t = T[i]
        th = -math.pi / 2 + 0.08 * math.pi + 1.84 * math.pi * t      # clockwise, present at 12
        world = e.get("subject") == "world-history"
        base = 0.74 if world else 0.42
        r = R * (base + 0.13 * theme_lane(e) + gauss(0.045))
        th += gauss(0.02)
        h = R * gauss(0.03)
        # rotate so "12 o'clock" = -v direction (toward the viewer's up when seen from above)
        P[i] = CEN[c] + u * (r * math.cos(th)) + v * (-r * math.sin(th)) + n * h
    return P

def layout_tower():
    P = np.zeros((N, 3)); HT = 2600.0; RHO = 820.0
    for i, e in enumerate(EV):
        c = e["country"]; ci = CIDX[c]; t = T[i]
        phi = 2 * math.pi * ci / len(CC) + 0.9 * math.pi * t + gauss(0.045)
        rho = RHO + 90 * theme_lane(e) + (60 if e.get("subject") == "world-history" else -60) + gauss(22)
        y = (t - 0.5) * HT + gauss(6)
        P[i] = [rho * math.cos(phi), y, rho * math.sin(phi)]
    return P

def layout_force(P0, iters=70):
    """tidal layout: every linked star drifts toward the mean of its partners while a
    home spring holds it to its galaxy — bridges and streams form between galaxies"""
    P = P0.copy()
    A = np.array(EA); B = np.array(EB)
    cross = np.array([EV[a]["country"] != EV[b]["country"] for a, b in zip(EA, EB)])
    Wt = np.array(EW, dtype=float) * np.where(cross, 1.0, 0.15)
    for it in range(iters):
        acc = np.zeros_like(P); wsum = np.zeros(N)
        np.add.at(acc, A, P[B] * Wt[:, None]); np.add.at(wsum, A, Wt)
        np.add.at(acc, B, P[A] * Wt[:, None]); np.add.at(wsum, B, Wt)
        has = wsum > 0
        tgt = P.copy(); tgt[has] = acc[has] / wsum[has, None]
        pull = np.minimum(1.0, wsum / 4.0)[:, None]                  # more threads ⇒ stronger drift
        P += 0.035 * (tgt - P) * pull + 0.040 * (P0 - P)
    return P

# ---------------- column layout (y = time) ----------------
HT = 2000.0
CR = {c: 110 + 11.0 * math.sqrt(CNT[c]) for c in CC}            # column radius in x-z
KADJ = [[] for _ in range(N)]                                     # same-event / same-spirit partners only
for (a, b), v in edges.items():
    if v[1] <= 1: KADJ[a].append(b); KADJ[b].append(a)
def country_layout_by_links():
    """2D placement of the 13 columns: the more tellings two textbooks share, the closer they sit"""
    nc = len(CC); Wm = np.zeros((nc, nc))
    for (a, b), v in edges.items():
        ca, cb = CIDX[EV[a]["country"]], CIDX[EV[b]["country"]]
        if ca != cb and v[1] <= 1: Wm[ca, cb] += v[0]; Wm[cb, ca] += v[0]
    for i, e in enumerate(EV):                                    # the gaze also pulls, gently
        for o in ABOUT[i]: Wm[CIDX[e["country"]], o] += 0.6; Wm[o, CIDX[e["country"]]] += 0.6
    wmax = Wm.max(); R = np.array([CR[c] for c in CC])
    des = np.zeros((nc, nc))
    for a in range(nc):
        for b in range(nc):
            if a == b: continue
            k = (Wm[a, b] / wmax) ** 0.5
            des[a, b] = (R[a] + R[b]) * (1.02 + 1.9 * (1 - k))     # strong pairs overlap at the edges
    P = np.array([[(GEO[c][1] - 40) * 6.0, -(GEO[c][0] - 30) * 8.0] for c in CC], dtype=float)
    for it in range(1500):
        step = 0.25 * (1 - it / 1500) + 0.02
        for a in range(nc):
            for b in range(a + 1, nc):
                d = P[b] - P[a]; L = np.linalg.norm(d) + 1e-6
                w = 1.0 if Wm[a, b] > 0 else 0.35                   # unconnected pairs only need to keep apart
                if Wm[a, b] == 0 and L > des[a, b]: continue
                f = (L - des[a, b]) / L * step * w * 0.5
                P[a] += d * f; P[b] -= d * f
    P -= P.mean(axis=0)
    return {c: P[k] for k, c in enumerate(CC)}
C2 = country_layout_by_links()
def unit2(v):
    L = float(np.hypot(v[0], v[1])); return v / L if L > 1e-6 else v * 0
def layout_column():
    P = np.zeros((N, 3))
    for c in CC:
        idx = sorted([i for i, e in enumerate(EV) if e["country"] == c], key=lambda i: (T[i], EV[i]["id"]))
        n = len(idx); R = CR[c]; cx, cz = C2[c]; ci = CIDX[c]
        # bucket every linked node by its dominant partner country, ordered by time → even rows of bridges
        bucket = defaultdict(list)
        for i in idx:
            parts = Counter(CIDX[EV[j]["country"]] for j in KADJ[i] if EV[j]["country"] != c)
            for o in ABOUT[i]: parts[o] += 0.7
            if parts: bucket[parts.most_common(1)[0][0]].append(i)
        rank_in = {}
        for o, lst in bucket.items():
            for k, i in enumerate(lst): rank_in[i] = (k + 0.5) / len(lst)
        phase = (ci * 2.399)
        for r, i in enumerate(idx):
            u = (r + 0.5) / n
            parts = Counter(CIDX[EV[j]["country"]] for j in KADJ[i] if EV[j]["country"] != c)
            for o in ABOUT[i]: parts[o] += 0.7
            if parts:
                vec = np.zeros(2)
                for o, w in parts.items(): vec += unit2(C2[CC[o]] - C2[c]) * w
                d = unit2(vec)
                if np.hypot(*d) < 1e-6: d = np.array([math.cos(phase), math.sin(phase)])
                perp = np.array([-d[1], d[0]])
                rho = R * 0.82
                side = (rank_in.get(i, 0.5) * 2 - 1) * R * 0.42                 # evenly spaced row along the border, in time order
                xz = np.array([cx, cz]) + d * rho + perp * side
            else:
                th = phase + 2 * math.pi * 1.6 * u                              # interior: a slow helix of the textbook's own stories
                rr = R * (0.10 + 0.40 * (0.5 + 0.5 * math.sin(2 * math.pi * 2.3 * u + phase)))
                xz = np.array([cx + rr * math.cos(th), cz + rr * math.sin(th)])
            P[i] = [xz[0], (T[i] - 0.5) * HT + gauss(3), xz[1]]
    return P
def nebulae_column(P):
    """one vertical nebula per country: gas follows where that textbook's stars are, dense where history is thick"""
    clouds = []
    for c in CC:
        idx = [i for i, e in enumerate(EV) if e["country"] == c]
        Y = P[idx, 1]; R = CR[c]; ci = CIDX[c]
        for k in range(26):
            y = (k / 25 - 0.5) * HT
            w = np.exp(-((Y - y) / 110.0) ** 2)
            dens = float(w.sum())
            if dens < 0.5: continue
            m = (P[idx, 0] * w).sum() / w.sum(), (P[idx, 2] * w).sum() / w.sum()
            m = (0.5 * m[0] + 0.5 * C2[c][0], 0.5 * m[1] + 0.5 * C2[c][1])
            wn = min(1.0, dens / 10.0)
            clouds.append([round(m[0]), round(y), round(m[1]), round(R * (0.5 + 0.4 * wn)), ci, int(2 + 8 * wn)])
    return clouds

# ---------------- nebulae ----------------
def nebulae_density(P, cell_frac=0.30):
    clouds = []
    for c in CC:
        idx = [i for i, e in enumerate(EV) if e["country"] == c]
        R = GR[c]; cell = R * cell_frac
        Q = P[idx]; g = defaultdict(list)
        for k, p in zip(idx, Q):
            g[tuple(np.floor(p / cell).astype(int))].append(p)
        ci = CIDX[c]
        for key, pts in g.items():
            if len(pts) < 4: continue
            m = np.mean(pts, axis=0)
            spread = float(np.sqrt(((np.array(pts) - m) ** 2).sum(1).mean()))
            r = max(cell * 0.9, spread * 2.2) * 1.25
            clouds.append([round(float(m[0])), round(float(m[1])), round(float(m[2])), round(r), ci, len(pts)])
        cm = np.mean(Q, axis=0)
        clouds.append([round(float(cm[0])), round(float(cm[1])), round(float(cm[2])), round(R * 1.35), ci, -1])
    return clouds

def nebulae_curve(curve_fn, samples=26, rad=0.17, core=True):
    """clouds laid along a parametric curve per country: curve_fn(c, s) -> (point, weight)"""
    clouds = []
    for c in CC:
        R = GR[c]; ci = CIDX[c]
        for k in range(samples):
            s = (k + 0.5) / samples
            p, w = curve_fn(c, s)
            if p is None: continue
            clouds.append([round(float(p[0])), round(float(p[1])), round(float(p[2])), round(R * rad * (0.7 + 0.6 * w)), ci, int(6 + 14 * w)])
        if core:
            cen = CEN[c]
            clouds.append([round(float(cen[0])), round(float(cen[1])), round(float(cen[2])), round(R * 1.3), ci, -1])
    return clouds

def spiral_curve(core_now, turns=1.35):
    def fn(c, s):
        # s along the arm 0 = core … 1 = rim; two arms, gas heavier toward the core
        R = GR[c]; u, v, n = disc_basis(c); out = []
        return None, 0
    def multi(c):
        R = GR[c]; u, v, n = disc_basis(c); pts = []
        for arm in (0, 1):
            for k in range(24):
                s = (k + 0.5) / 24
                r = R * (0.02 + 0.98 * s ** (1.0 if core_now else 0.9))
                th = arm * math.pi + turns * 2 * math.pi * s + 0.7
                p = CEN[c] + u * (r * math.cos(th)) + v * (r * math.sin(th))
                pts.append((p, 1 - 0.8 * s))
        return pts
    return multi
def clock_curve(c):
    R = GR[c]; u, v, n = disc_basis(c); pts = []
    for ring in (0.42, 0.74):
        for k in range(22):
            s = (k + 0.5) / 22
            th = -math.pi / 2 + 0.08 * math.pi + 1.84 * math.pi * s
            p = CEN[c] + u * (R * ring * math.cos(th)) + v * (-R * ring * math.sin(th))
            pts.append((p, 0.5 + 0.5 * s))
    return pts
def tower_curve(c):
    ci = CIDX[c]; pts = []; HT = 2600.0; RHO = 820.0
    for k in range(110):
        t = (k + 0.5) / 110
        phi = 2 * math.pi * ci / len(CC) + 0.9 * math.pi * t
        p = np.array([RHO * math.cos(phi), (t - 0.5) * HT, RHO * math.sin(phi)])
        pts.append((p, 0.4 + 0.6 * t))
    return pts
def nebulae_multi(multi_fn, rad):
    clouds = []
    for c in CC:
        R = GR[c]; ci = CIDX[c]
        for p, w in multi_fn(c):
            clouds.append([round(float(p[0])), round(float(p[1])), round(float(p[2])), round(R * rad * (0.6 + 0.8 * w)), ci, int(5 + 14 * w)])
    return clouds

def emit(name, P, cam, clouds=None):
    cm = np.mean([P[[i for i, e in enumerate(EV) if e["country"] == c]].mean(axis=0) for c in CC], axis=0)
    P = P - cm
    if clouds is None: clouds = nebulae_density(P)
    else:
        for cl in clouds: cl[0] -= round(float(cm[0])); cl[1] -= round(float(cm[1])); cl[2] -= round(float(cm[2]))
    # core wash per galaxy (shifted centres)
    if name not in ("force", "column"):
        for c in CC:
            cen = CEN[c] - cm
            clouds.append([round(float(cen[0])), round(float(cen[1])), round(float(cen[2])), round(GR[c] * (0.5 if name == "tower" else 1.25)), CIDX[c], -1])
    ctry = []
    for c in CTRY:
        idx = [i for i, e in enumerate(EV) if e["country"] == c["code"]]
        m = P[idx].mean(axis=0)
        if name in ("tower", "column"):                        # label at the top of the strand
            top = sorted(idx, key=lambda i: -T[i])[:12]; m = P[top].mean(axis=0) + np.array([0, 80 + 70 * (CIDX[c["code"]] % 3), 0])
        cen = C2[c["code"]] if name == "column" else (P[idx].mean(axis=0)[[0, 2]])
        ctry.append({"code": c["code"], "name": c["name"], "local": c["name_local"], "color": c["color"],
                     "x": round(float(m[0])), "y": round(float(m[1])), "z": round(float(m[2])),
                     "cx": round(float(cen[0])), "cz": round(float(cen[1])),
                     "r": round(CR[c["code"]] if name == "column" else GR[c["code"]]), "n": len(idx)})
    nodes = {
        "id": [e["id"] for e in EV],
        "name": [e["title"]["en"] for e in EV],
        "loc": [(e["title"].get("local") or "") for e in EV],
        "cc": [CIDX[e["country"]] for e in EV],
        "y": YEAR, "dd": [e["date"].get("display") or str(e["date"]["start"]) for e in EV],
        "t": [round(float(t), 4) for t in T],
        "em": [e.get("emphasis") or 3 for e in EV],
        "sub": [0 if e.get("subject") == "national-history" else 1 if e.get("subject") == "world-history" else 2 for e in EV],
        "th": [[TIDX[t] for t in (e.get("themes") or [])] for e in EV],
        "keys": NODE_KEYS, "figs": NODE_FIGS, "about": ABOUT,
        "st": [stance_group(e["id"]) for e in EV],
        "x": [round(float(v)) for v in P[:, 0]], "yy": [round(float(v)) for v in P[:, 1]], "z": [round(float(v)) for v in P[:, 2]],
        "s": SZ, "deg": [deg[i] for i in range(N)], "xdeg": [xdeg[i] for i in range(N)],
        "imp": IMP,
    }
    data = {
        "variant": name, "cam": cam,
        "palette": PAL,
        "lenses": {"about": lens_about, "stance": lens_stance, "theme": lens_theme, "era": lens_era, "country": lens_ctry},
        "lensMeta": {
            "about": [[c["name"], c["color"]] for c in CTRY],
            "stance": [["virtue story", PAL[STANCE_RAMP[0][1]]], ["warning story", PAL[STANCE_RAMP[1][1]]],
                       ["tragedy & heroism", PAL[STANCE_RAMP[2][1]]], ["no stance", PAL[STANCE_RAMP[3][1]]]],
            "theme": [[f, FAM_COL[f]] for f in FAMS],
            "era": [["deep past", ERA_COLS[0]], ["antiquity", ERA_COLS[1]], ["500–1500", ERA_COLS[2]], ["1500–1800", ERA_COLS[3]],
                    ["1800–1900", ERA_COLS[4]], ["1900–1945", ERA_COLS[5]], ["1945–2000", ERA_COLS[6]], ["2000–now", ERA_COLS[7]]],
            "country": [[c["name"], c["color"]] for c in CTRY],
        },
        "countries": ctry,
        "nodes": nodes,
        "edges": {"a": EA, "b": EB, "w": EW, "k": EK, "l": EL},
        "labels": LABELS, "keys": KEYLIST, "figs": FIGLIST, "themes": THEMES,
        "nebula": {"pal": [c["color"] for c in CTRY], "c": clouds, "gain": 0.30 if name == "column" else 1.0, "dust": 0.07 if name == "column" else 0.045},
    }
    blob = json.dumps(data, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    tpl = open(OUT / "template.html", encoding="utf-8").read()
    out = tpl.replace("__GRAPH_DATA__", blob)
    OUT.mkdir(exist_ok=True)
    with open(OUT / f"{name}.html", "w", encoding="utf-8") as f: f.write(out)
    print(f"  {name}: blob {len(blob.encode())/1e6:.2f} MB · clouds {len(clouds)} → viz/galaxy/{name}.html")

FLAT = {"th": 0.55, "ph": 0.66, "dist": 2800, "tgt": [0, -40, 330]}
VARIANTS = {
    "spiral-now":  lambda: (layout_spiral(True),  FLAT, nebulae_multi(spiral_curve(True), 0.17)),
    "spiral-past": lambda: (layout_spiral(False), FLAT, nebulae_multi(spiral_curve(False), 0.17)),
    "clock":       lambda: (layout_clock(),       {**FLAT, "ph": 0.55}, nebulae_multi(clock_curve, 0.15)),
    "tower":       lambda: (layout_tower(),       {"th": 0.40, "ph": 1.05, "dist": 4300, "tgt": [0, 0, 0]}, nebulae_multi(tower_curve, 0.16)),
    "force":       lambda: (layout_force(layout_spiral(True)), FLAT, None),
    "column":      lambda: (lambda P: (P, {"th": 0.45, "ph": 1.0, "dist": 3900, "tgt": [0, 0, 0]}, nebulae_column(P)))(layout_column()),
}
todo = list(VARIANTS) if args.variant == "all" else args.variant.split(",")
for v in todo:
    P, cam, clouds = VARIANTS[v]()
    emit(v, P, cam, clouds)
    if v == "column":
        import shutil; shutil.copy(OUT / "column.html", OUT / "index.html")
