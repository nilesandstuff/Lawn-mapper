#!/usr/bin/env python3
"""
A ROOF'S EDGE FROM THE PHONE'S OWN DEPTH, SEEN FROM BELOW (core session, 2026-12-28; docs/TWIN-TUNING.md 6.84, whose rule is frozen: no number of it is a word here.)

The owner, 2026-12-28: "Why can't the AR just find roof edges?", and of eaves seen from underneath: "That's exactly what we need." Going up a picture past an eave, what is told lies nearer and nearer the phone (wall, underside, gutter), then jumps away, or the names
turn to sky, plant or roof. The last near cell is a place on the roof's edge, in 3D; that what stands under it lies farther BACK proves it is an eave and no wall's top. Many photos of a walk on one line, at any slope, make a line. It looks for edges first; there is no gate before that.

    python -I scan/tools/eave_edges.py run <out.json> <made map's folder> --walk <raw> <photos> <mended grids | -> [--walk ..] [--roofs <grid> <dir>] [--twin <clean.npz> <twin-map.json>] [--stands <walk>] [--first] [--jobs <n>]
    python -I scan/tools/eave_edges.py --selftest [table [from to]]      (table: the made-up houses of 6.84, line by line, or those lines of it; some 20 minutes)

  --walk     each walk by itself; its grids are the mend-<walk> folder of tune_lag.py, whose keys say which lie in their picture's own frame (or a new app's own grids beside its keys, which say so themselves). A walk without them is VOID: not asked, and never "not seen"
  --stands   a walk the reference put (docs/TWIN-TUNING.md 6.80 B): asked by name, and the word is then ITS word alone; the others only bear it out
  --first    the first lot, whose walks lie looser on one another: its own bars for the place
The made map: its lidar's ground sets the walks' heights on one zero, as in eaves.py, and its walls are told beside. No edge is made, moved, named or dropped by the lidar or the twin; no live step reads this. The log: counts, shares, feet and inches only. The out file holds places and photo names: private.
"""
import json
import math
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402
from numba import njit, prange  # noqa: E402

FT, IN, NX, NY = .3048, .0254, 72, 128
FAR, LO, HI = 26 * FT, 6.5 * FT, 40 * FT                       # asked so far along the ray; so high over the walk's own ground at the edge
STEP, FLAT, GAP, LOOK, HANG = 1.5 * FT, .5 * FT, 4, 8, 5 * IN  # step 4: the jump; as near as; cells to where it begins; cells looked at past it; what stands under it farther back
DRAWS = 3                                                      # the moved null: the mean of so many draws
RAD, LEAST, APART, RUN, SHARE = 6 * IN, 4, 3 * FT, 3, .5       # step 5: within 6 in of the line; photos; not all from within; feet in a row; half of those that could tell
NAMES = {0: "no name", 1: "building", 2: "plant or tree", 3: "fence", 4: "sky", 5: "ground", 6: "deck or pergola", 7: "other things"}
WHY = ("", "runs out of the picture", "edge told", "no depth on the building in that column", "too far", "low", "no depth at the edge", "a plant before it", "the depth goes on past the name's end", "the gap is wider than 4 cells", "fewer than 2 told cells under it", "something nearer over it", "what is told under it is nearer", "the names do not turn there", "no ground known there")
ASKED = [c for c in range(2, len(WHY)) if c not in (3, 4, 5, 14)]     # the columns that could have told an edge
P_, X_, RHO, HNG, BY, UND, PAST, COL, K_ = 0, slice(1, 4), 4, 5, 6, 7, 8, 9, 10      # an edge point's columns
pc = lambda a, b: f"{100 * a / b:.0f}%" if b else "-"  # noqa: E731
two = lambda v, k=1.: " / ".join(f"{x * k:.1f}" for x in np.percentile(np.abs(v), (50, 80))) if len(v) else "none"  # noqa: E731


def say(s):
    print(s, flush=True)


# ---------------------------------------------------------------- a photo turned upright, and the edge points in it

def photo(C, R, lens, w, h, F, L, t=0., name="", laid=True, smooth=False):
    """C, R (camera x right, y down, z ahead -> east, north, up) on the map; F (128, 72) m along each cell's ray, 0 none; L (128, 72) names. Turned upright: columns of one bearing, cells going up, so a tipped phone changes nothing. A cell named sky has no distance (a near thing's depth bleeds into the sky about it)"""
    f = R @ np.array([0, 0, 1.]); az0 = math.atan2(f[0], f[1]); el0 = math.asin(np.clip(f[2], -1, 1)); da, de = w / NX / lens[0], h / NY / lens[1]; top = min(math.radians(75), el0 + NY / 2 * de); els = np.arange(max(el0 - NY / 2 * de, math.radians(-60)), top, de)
    half = min(math.radians(70), NX / 2 * da / math.cos(min(math.radians(72), max(abs(el0), abs(top) * .8)))); az = az0 + np.arange(-half, half, da); A, E = np.meshgrid(az, els, indexing="ij"); q = np.stack([np.sin(A) * np.cos(E), np.cos(A) * np.cos(E), np.sin(E)], -1) @ R; z = np.maximum(q[..., 2], 1e-6)
    u, v = (q[..., 0] / z * lens[0] + lens[2]) / w * NX, (q[..., 1] / z * lens[1] + lens[3]) / h * NY; ok = (q[..., 2] > .05) & (u >= 0) & (v >= 0) & (u < NX) & (v < NY); i, j = (np.where(ok, x, 0).astype(np.int64) for x in (u, v)); l = np.where(ok, L[j, i], 255).astype(np.uint8)  # noqa: E741
    return dict(C=np.asarray(C, float), R=R, lens=lens, w=w, h=h, t=t, name=name, laid=laid, smooth=smooth, az=az, els=els, f=np.where(ok, np.where(l == 4, 0, F[j, i]), -1.).astype(np.float32), l=l, bled=(int(((L == 4) & (F > 0) & (F < FAR)).sum()), int((L == 4).sum())))


@njit(cache=False)
def _steps(F, L, els, out):
    """Every column -> rows: column, cell, flat distance, its tangent of height, hang, by (1 depth, 2 name, 3 both), name under it, name past it, cells of the gap"""
    n = 0; C, K = F.shape; ce, se = np.cos(els), np.sin(els); r = np.zeros(K); cnt = np.zeros(8); u = np.zeros(8); under = np.zeros(64)
    for c in range(C):
        for k in range(K):
            r[k] = F[c, k] * ce[k] if F[c, k] > 0 else F[c, k]
        for k in range(3, K - 2):
            if r[k] <= 0 or F[c, k] > FAR:
                continue
            rho = r[k]; m = b = 0
            for q in range(max(0, k - 4), k):
                if r[q] > 0:
                    m += 1; b += r[q] > rho - FLAT
            if b < 2 or b < m - 1:
                continue
            near = False; first = fst = seen = 0; cnt[:] = 0
            for q in range(k + 1, min(K, k + LOOK + 1)):
                if F[c, q] < 0:
                    break
                seen += 1
                if r[q] > 0:
                    near |= r[q] < rho + FLAT
                    if r[q] >= rho + STEP and first == 0:
                        first = q - k
                if L[c, q] < 8:
                    cnt[L[c, q]] += 1
                    if L[c, q] > 1 and fst == 0:
                        fst = q - k
            if near or seen < GAP:
                continue
            o = 0; bm = 0.
            for q in range(2, 8):
                if cnt[q] > bm:
                    bm = cnt[q]; o = q
            u[:] = 0
            for q in range(max(0, k - 4), k + 1):
                if L[c, q] < 8:
                    u[L[c, q]] += 1
            un = 0 if u[1:].max() == 0 else 1 + int(np.argmax(u[1:])); past = 0 < first <= GAP; told = bm > cnt[1] and 0 < fst <= GAP + 1 and o != un      # (no name is what it is only when nothing else is named there)
            if not past and not told:
                continue
            if bm <= cnt[1]:
                o = 1 if cnt[1] > 0 else 0
            m = 0                                                # (the middle of what is told from 6 in to 5 ft under it: one cell's noise makes a flat wall hang; under two told cells it is not known, and has no voice in its line)
            for q in range(max(0, k - 60), k - 1):
                if r[q] > 0 and L[c, q] <= 1 and -1.6 < F[c, q] * se[q] - F[c, k] * se[k] < -.15 and r[q] < rho + 1.5:
                    under[m] = r[q] - rho; m += 1
            hang = max(0., np.median(under[:m])) if m >= 2 else -1.
            v = out[n]; v[0] = c; v[1] = k; v[2] = rho; v[3] = se[k] / ce[k]; v[4] = hang; v[5] = past + 2 * told; v[6] = un; v[7] = o; v[8] = first if past else fst; n += 1
            if n >= len(out):
                return n
    return n


def edges_of(G, ground, lo=LO, hi=HI, cams=None):
    """-> an edge point a row (P_, X_ ..), and at how many no ground was known there: the camera's own stood in | none there either, so they are left out"""
    O, lost = [], np.zeros(2, int); buf = np.zeros((20000, 9))
    for i, p in enumerate(G):
        r = buf[:_steps(p["f"], p["l"], p["els"], buf)]; C = p["C"] if cams is None else cams[i]
        if not len(r):
            continue
        c, k = r[:, 0].astype(int), r[:, 1].astype(int); a = p["az"][c]; de = p["els"][1] - p["els"][0]; X = np.c_[C[0] + r[:, 2] * np.sin(a), C[1] + r[:, 2] * np.cos(a), C[2] + r[:, 2] * np.tan(p["els"][k] + .5 * r[:, 8] * de)]      # (halfway to where the farther, or the other name, begins)
        g = ground(X[:, :2]); no = ~np.isfinite(g); g[no] = ground(C[None, :2])[0] if no.any() else 0; y = X[:, 2] - g; ok = (y >= lo) & (y <= hi); lost += [(no & ok).sum(), (~np.isfinite(y)).sum()]; O.append(np.c_[np.full(len(r), i), X, r[:, 2], r[:, 4:8], c, k][ok])
    return (np.concatenate(O) if O else np.zeros((0, 11))), lost


# ---------------------------------------------------------------- lines: a walk by itself

@njit(parallel=True, cache=False)
def _score(A, D, X, ph):
    """Candidate lines (a point, a unit way) -> how much edge each holds: over its feet, the photos within RAD there or in the next foot, of feet with LEAST or more"""
    s = np.zeros(len(A))
    for i in prange(len(A)):
        nb = 200; best = np.zeros((nb, 24), np.int64) - 1; cnt = np.zeros(nb, np.int64); val = np.zeros(nb)
        for j in range(len(X)):
            v0, v1, v2 = X[j, 0] - A[i, 0], X[j, 1] - A[i, 1], X[j, 2] - A[i, 2]; u = v0 * D[i, 0] + v1 * D[i, 1] + v2 * D[i, 2]; q = v0 * v0 + v1 * v1 + v2 * v2 - u * u
            if q > RAD * RAD:
                continue
            b0 = int(math.floor(u / FT)) + 100
            for b in range(max(0, b0 - 1), min(nb, b0 + 2)):
                if cnt[b] >= 24:
                    continue
                new = True
                for m in range(cnt[b]):
                    if best[b, m] == ph[j]:
                        new = False; break
                if new:
                    best[b, cnt[b]] = ph[j]; cnt[b] += 1; val[b] += 1 - q / (RAD * RAD)
        for b in range(nb):
            if cnt[b] >= LEAST:
                s[i] += min(val[b], 8.)
    return s


@njit(cache=False)
def _ask(P, cam, az0, da, el0, de, F, L, off, shape, out, over):
    """What each photo has at a place. out: 0 not in it, too far or no depth there, 1 it looks through it, 2 what is there goes on over it, 3 something nearer before it, 4 it stands there and ends. over: whether building goes on 2 to 7 ft over it, within a foot in or out of it: 0 cannot tell, 1 no, 2 yes"""
    for p in range(len(cam)):
        C, K = shape[p]
        for i in range(len(P)):
            x, y, z = P[i, 0] - cam[p, 0], P[i, 1] - cam[p, 1], P[i, 2] - cam[p, 2]; h = math.hypot(x, y)
            if h < .6 or math.sqrt(h * h + z * z) > FAR:
                continue
            a = math.atan2(x, y) - az0[p]; a = a - 2 * math.pi * math.floor(a / (2 * math.pi)); c = int(a / da[p] + .5); k = int((math.atan2(z, h) - el0[p]) / de[p] + .5)
            if c < 0 or c >= C:
                continue
            o = off[p] + c * K; n = on = 0
            for q in range(max(0, int((math.atan2(z + 2 * FT, h) - el0[p]) / de[p]) + 1), min(K, int((math.atan2(z + 7 * FT, h) - el0[p]) / de[p]) + 1)):
                if F[o + q] > 0:
                    n += 1; on += abs(F[o + q] * math.cos(el0[p] + q * de[p]) - h) < FT and L[o + q] <= 1
            over[i, p] = 0 if n < 3 else 2 if on >= 2 else 1
            if k < 5 or k >= K - 8:
                continue
            m = fa = ne = go = go_ = 0
            for q in range(k - 5, k):
                if F[o + q] > 0:
                    r = F[o + q] * math.cos(el0[p] + q * de[p]); m += 1; fa += r > h + STEP; ne += r < h - STEP
            if m < 2:
                continue
            for q in range(k + 2, k + 8):
                if F[o + q] > 0:
                    go_ += 1; go += F[o + q] * math.cos(el0[p] + q * de[p]) < h + FLAT
            out[i, p] = 3 if 2 * ne > m else 1 if 2 * fa > m else 2 if go >= 2 and 2 * go > go_ else 4


class Asker:
    """The photos of a part of a walk, asked together what they have at a place"""

    def __init__(s, G):
        a = lambda f, t=float: np.array([f(p) for p in G], t); n = np.array([p["f"].size for p in G]); s.cam = a(lambda p: p["C"]); s.a = [a(lambda p: p["az"][0]), a(lambda p: p["az"][1] - p["az"][0]), a(lambda p: p["els"][0]), a(lambda p: p["els"][1] - p["els"][0]), np.concatenate([p["f"].ravel() for p in G]), np.concatenate([p["l"].ravel() for p in G]), np.r_[0, np.cumsum(n)[:-1]], a(lambda p: p["f"].shape, np.int64)]  # noqa: E731

    def __call__(s, P, cam=None):
        P = np.asarray(P, float).reshape(-1, 3); out, over = (np.zeros((len(P), len(s.cam)), np.int8) for _ in "ab"); _ask(P, s.cam if cam is None else cam, *s.a, out, over); return out, over


def spread(c):
    return max(np.linalg.norm(c - x, axis=1).max() for x in c)


def strands(E):
    """Each photo's edge points that hang together -> the rows of each"""
    S = []
    for i in np.unique(E[:, P_]):
        k = np.flatnonzero(E[:, P_] == i); k = k[np.lexsort((E[k, 3], E[k, COL]))]; r = E[k]; used = np.zeros(len(r), bool)
        for a in range(len(r)):
            if used[a]:
                continue
            q = [a]; used[a] = True; last = a
            for b in range(a + 1, len(r)):
                if r[b, COL] - r[last, COL] > 4:
                    break
                if not used[b] and r[b, COL] > r[last, COL] and np.linalg.norm(r[b, X_] - r[last, X_]) < FT:
                    q.append(b); used[b] = True; last = b
            if len(q) >= 4:
                S.append(k[q])
    return S


def feet(a, d, X, ph, R):
    """The points within R of a line -> by foot along it: which photos, and the middle of each one's"""
    u = (X - a) @ d; k = np.flatnonzero(np.linalg.norm(X - a - u[:, None] * d, axis=1) < R); b = np.floor(u[k] / FT).astype(int); out = {}
    for q in np.unique(b):
        kk = k[b == q]; pp = np.unique(ph[kk]); out[int(q)] = dict(ph=pp, mid=[np.median(X[kk[ph[kk] == p]], 0) for p in pp])
    return out


def lines(E, cam, ask, both=True, most=80, bad=150, tries=4000):
    """The line most photos agree on, then the next: first of those that begin on points named building, then of the rest (limbs would use the tries up before the house is reached). -> [dict(a, d, feet, rows)], and whether a cap was reached"""
    if not len(E):
        return [], False
    rng = np.random.default_rng(0); S = strands(E); live = np.ones(len(E), bool); bld = E[:, UND] == 1; ph = E[:, P_].astype(np.int64); X = E[:, X_]; out, cap = [], False
    for house in (True, False) if both else (True,):
        fails, had = 0, len(out); S_ = [s for s in S if (bld[s].mean() > .5) == house]
        while True:
            q = [s[live[s]] for s in S_]; q = [s for s in q if len(s) >= 4 and np.linalg.norm(X[s[-1]] - X[s[0]]) > .8 * FT]
            if len(q) < LEAST:
                break
            if len(out) - had >= most or fails >= bad:
                cap = True; break
            c = np.array([X[s].mean(0) for s in q]); p = ph[[s[0] for s in q]]; w = np.array([np.linalg.norm(X[s[-1]] - X[s[0]]) for s in q]); i, j = rng.choice(len(q), tries, p=w / w.sum()), rng.integers(0, len(q), tries); v = c[j] - c[i]; m = np.linalg.norm(v, axis=1); ok = (p[i] != p[j]) & (m > 1.5 * FT) & (m < 25 * FT) & (np.abs(v[:, 2]) < 1.5 * np.hypot(v[:, 0], v[:, 1]) + .1)
            if ok.sum() < 10:
                break
            k = np.flatnonzero(live); A, D = c[i][ok], v[ok] / m[ok, None]; s = _score(A, D, X[k], ph[k]); b = int(s.argmax())
            if s[b] < LEAST * RUN * .4:
                break
            a, d = A[b], D[b]
            for R in (1.3 * RAD, RAD, RAD):                      # made better on its own points: a photo's middle in a foot is one voice
                y = np.array([z for r in feet(a, d, X[k], ph[k], R).values() for z in r["mid"]])
                if len(y) < 4:
                    break
                a = y.mean(0); d_ = np.linalg.svd(y - a, full_matrices=False)[2][0]; d = d_ * np.sign(d_ @ d)
            f = feet(a, d, X[k], ph[k], RAD); near = lambda b: np.unique(np.concatenate([f[q]["ph"] for q in (b - 1, b, b + 1) if q in f])); good = sorted(b for b in f if len(near(b)) >= LEAST and spread(cam[near(b)]) > APART); keep = []  # noqa: E731
            if good:                                             # against it: photos that look through the place, see it go on upward, or have an edge of any name elsewhere within 3 ft
                v = ask(a + (np.array(good)[:, None] + .5) * FT * d, cam)[0]; u = (X - a) @ d; near3 = np.linalg.norm(X - a - u[:, None] * d, axis=1) < 3 * FT; bb = np.floor(u / FT).astype(int)
                for n, b in enumerate(good):
                    y = set(near(b)); no = set(np.flatnonzero((v[n] == 1) | (v[n] == 2))) | set(ph[(abs(bb - b) <= 1) & near3].tolist())
                    if len(y) >= SHARE * len(y | no):
                        keep.append(b)
            runs = []
            for b in keep:
                runs[-1].append(b) if runs and b - runs[-1][-1] <= 2 else runs.append([b])
            runs = [r for r in runs if len(r) >= RUN]; u = (X - a) @ d; off = np.linalg.norm(X - a - u[:, None] * d, axis=1); bb = np.floor(u / FT).astype(int)
            if not runs:
                fails += 1; live[(off < RAD) & np.isin(bb, list(f))] = False; continue
            for r in runs:
                out.append(dict(a=a, d=d, feet=r, rows=np.flatnonzero(live & (off < RAD) & (bb >= r[0]) & (bb <= r[-1]))))
            live[(off < 1.7 * RAD) & np.isin(bb, [b + q for r in runs for b in r for q in (-1, 0, 1)])] = False
    return out, cap


def most_of(v):
    """The name most have; no name only when nothing is named"""
    n = np.bincount(np.asarray(v, int), minlength=8); return int(1 + n[1:].argmax()) if n[1:].any() else 0


def told_of(x, E, cam, t, ask):
    """Step 6: a line's name, whether it hangs, what is past it, over which of its feet building stands on, its doubt, its spells"""
    r = E[x["rows"]]; d = x["d"]; x["P"] = x["a"] + (np.array(x["feet"])[:, None] + .5) * FT * d; ph = np.unique(r[:, P_]).astype(int); x["photos"] = ph; n = np.array([d[1], -d[0], 0]) / math.hypot(d[0], d[1]); x["n"] = n = n * (np.sign(np.median((cam[ph] - x["a"]) @ n)) or 1)
    x["name"], x["past"], x["hang"] = most_of(r[:, UND]), most_of(r[:, PAST]), float(np.median(r[r[:, HNG] >= 0, HNG])) if (r[:, HNG] >= 0).sum() >= LEAST else 0.; v = ask(x["P"], cam)[1]; on = (v == 2).sum(1); x["on"] = (on >= 3) & (on > .3 * (v > 0).sum(1)); x["slope"] = abs(d[2]) / math.hypot(d[0], d[1])
    o = np.argsort(t[ph]); s = np.empty(len(ph), int); s[o] = np.r_[0, np.cumsum(np.diff(t[ph][o]) > 10)]; q = r[:, X_] - x["a"]; q = q - (q @ d)[:, None] * d; q = np.c_[q @ n, q[:, 2]]; of = s[np.searchsorted(ph, r[:, P_].astype(int))]; m = np.array([np.median(q[of == k], 0) for k in range(s.max() + 1)])
    x["spells"] = len(m); x["doubt"] = np.maximum(3 * IN, m.std(0, ddof=1) if len(m) > 1 else np.percentile(np.abs(q), 68, axis=0)); near = r[:, RHO] < 13 * FT; x["by_far"] = np.median(q[near], 0) - np.median(q[~near], 0) if min(len(np.unique(r[k, P_])) for k in (near, ~near)) >= 3 else None; return x


def searched(G, ground, ask, lo=LO, hi=HI, cams=None, both=True):
    """Steps 4 to 6 on one part of a walk -> edge points, lines, a cap reached, points whose ground was the camera's"""
    cam = np.array([p["C"] for p in G]) if cams is None else cams; t = np.array([p["t"] for p in G]); E, lost = edges_of(G, ground, lo, hi, cams); X, cap = lines(E, cam, ask, both); return E, [told_of(x, E, cam, t, ask) for x in X], cap, lost


def by_chance(H, ground, ask, w):
    """One walk's nulls by the same steps -> the lines of each draw of its photos moved by themselves up to 6 ft, the lines 2 to 5.5 ft up, and in how many of the searches a cap was reached"""
    rng = np.random.default_rng(w + 7); q = [searched(H, ground, ask, cams=ask.cam + np.c_[rng.uniform(-6, 6, (len(H), 2)) * FT, np.zeros(len(H))], both=False) for _ in range(DRAWS)] + [searched(H, ground, ask, 2 * FT, 5.5 * FT, both=False)]
    return [x[1] for x in q[:-1]], q[-1][1], sum(x[2] for x in q)


def alone(X):
    """Ft of roof edge in one search of one walk, each foot once"""
    F, _ = footing([(0, True, X)]); return int(once(F, F["roof"]).sum())


def beside(X, null):
    """A walk by itself -> its roof edge, the moved null (the mean of the draws), the low one, ft: held against each other walk by walk and then added up, for chance lines fall in other places in every walk and true ones on one another"""
    return np.array([alone(X), np.mean([alone(x) for x in null[0]]), alone(null[1])])


def footing(parts):
    """The lines of parts [(walk, laid, lines)] -> by foot, as eaves.py holds walls: Q, T, N, z, wall (which line), word (its name), walk, laid; hangs, on (building stands on over it), past"""
    L = [(w, laid, x) for w, laid, X in parts for x in X]; n = [len(x["P"]) for *_, x in L]; rep = lambda f, d=(): np.repeat(np.array([f(*q) for q in L]).reshape(len(L), *d), n, 0); P = np.concatenate([x["P"] for *_, x in L]) if L else np.zeros((0, 3)); h = lambda v: v[:2] / np.linalg.norm(v[:2])  # noqa: E731
    F = dict(Q=P[:, :2], z=P[:, 2], T=rep(lambda w, l, x: h(x["d"]), (2,)), N=rep(lambda w, l, x: x["n"][:2], (2,)), slope=rep(lambda w, l, x: x["d"][2] / math.hypot(*x["d"][:2])), wall=np.repeat(np.arange(len(L)), n), word=rep(lambda w, l, x: x["name"]), walk=rep(lambda w, l, x: w), laid=rep(lambda w, l, x: l).astype(bool), hangs=rep(lambda w, l, x: x["hang"] >= HANG).astype(bool), on=np.concatenate([x["on"] for *_, x in L]) if L else np.zeros(0, bool), past=rep(lambda w, l, x: x["past"]), spells=rep(lambda w, l, x: x["spells"]))
    F["roof"], F["flush"], F["deep"] = (F["word"] == 1) & F["hangs"] & ~F["on"], (F["word"] == 1) & ~F["hangs"] & ~F["on"], (F["word"] == 1) & F["on"]; return F, L


def once(F, on):
    """Step 8: each foot of edge once (eaves.py once, unchanged)"""
    import eaves as EV
    return EV.once(F, on, np.zeros(len(on)), F["z"]) if on.any() else np.zeros(len(on), bool)


# ---------------------------------------------------------------- why not

@njit(cache=False)
def _why(F, L, els, col, kay, code, top, rho):
    """Every column whose building ends in the picture by name -> why no edge (WHY's numbers; low is for the ground to say), the cell where the name ends, how far off the building is told under it"""
    C, K = F.shape; ce = np.cos(els)
    for c in range(C):
        last = -1; n = m = 0
        for k in range(K):
            if L[c, k] < 8:
                last = k; n += 1; m += L[c, k] == 1
        if n < 12 or m < 6:
            continue
        t = -1
        for k in range(K - 5, 2, -1):
            if L[c, k] != 1:
                continue
            a = b = 0
            for q in range(max(0, k - 3), k + 1):
                a += L[c, q] == 1
            for q in range(k + 1, k + 5):
                b += L[c, q] != 1 and L[c, q] < 8
            if a >= 3 and b >= 3:
                t = k; break
        if t < 0:
            a = 0
            for q in range(max(0, last - 3), last + 1):
                a += L[c, q] == 1
            code[c] = 1 if a >= 3 else 0; continue
        top[c] = t; far = False
        for q in range(t, -1, -1):
            if L[c, q] == 1 and F[c, q] > 0:
                if F[c, q] <= FAR:
                    rho[c] = F[c, q] * ce[q]; break
                far = True
        hit = False
        for q in range(len(col)):
            hit |= col[q] == c and abs(kay[q] - t) <= 6
        if hit:
            code[c] = 2; continue
        if rho[c] == 0:
            code[c] = 4 if far else 3; continue
        k = -1
        for q in range(min(K - 1, t + 2), max(-1, t - 7), -1):
            if F[c, q] > 0 and F[c, q] <= FAR:
                k = q; break
        if k < 0:
            code[c] = 6; continue
        r = F[c, k] * ce[k]; a = b = 0
        for q in range(max(0, k - 4), k):
            if F[c, q] > 0:
                a += 1; b += F[c, q] * ce[q] > r - FLAT
        nearer = on = plant = 0
        for q in range(k + 1, min(K, k + LOOK + 1)):
            if F[c, q] > 0 and F[c, q] * ce[q] < r + FLAT:
                if F[c, q] * ce[q] < r - FLAT:
                    nearer += 1; plant += L[c, q] == 2
                else:
                    on += 1
        code[c] = 10 if a < 2 else 7 if plant else 11 if nearer > on else 8 if on + nearer else 12 if b < a - 1 or b < 2 else 9 if t - k > 1 or k > t else 13


def why(G, E, ground):
    """-> how many columns of each reason, and where they are: photo, reason, the place where the building's name ends"""
    n, rows = np.zeros(len(WHY), int), []
    for i, p in enumerate(G):
        k = E[:, P_] == i; m = len(p["az"]); code, top, rho = np.zeros(m, np.int64), np.zeros(m, np.int64), np.zeros(m); _why(p["f"], p["l"], p["els"], E[k, COL].astype(np.int64), E[k, K_].astype(np.int64), code, top, rho); c = np.flatnonzero(rho > 0); X = np.c_[p["C"][0] + rho[c] * np.sin(p["az"][c]), p["C"][1] + rho[c] * np.cos(p["az"][c]), p["C"][2] + rho[c] * np.tan(p["els"][top[c]])]
        if len(c):
            g = ground(X[:, :2]); g = np.where(np.isfinite(g), g, ground(p["C"][None, :2])[0]); code[c[(X[:, 2] - g < LO) & (code[c] != 2)]] = 5; code[c[~np.isfinite(g)]] = 14
        n += np.bincount(code, minlength=len(WHY)); q = code > 5; rows += [(i, int(code[a]), p["az"][a], p["els"][top[a]]) for a in np.flatnonzero(q)]
    n[0] = 0; return n, rows


def funnel(E, X, cam, ask, most=3000):
    """The edge points named building that are in no standing line -> why (their places asked again, most of them at the most): shares of under 4 photos | all from one place | half do not agree: look through, goes on up, edge elsewhere | not three feet in a row"""
    from scipy.spatial import cKDTree
    b = E[:, UND] == 1; used = np.zeros(len(E), bool)
    for x in X:
        used[x["rows"]] = True
    free = np.flatnonzero(b & ~used); k = free if len(free) <= most else np.random.default_rng(0).choice(free, most, False); n = np.zeros(6)
    if len(k):
        T = cKDTree(E[:, X_]); v = ask(E[k][:, X_], cam)[0]; ph = E[:, P_].astype(int); far = T.query_ball_point(E[k][:, X_], 3 * FT)
        for i, y in enumerate(T.query_ball_point(E[k][:, X_], 1.5 * RAD)):
            y = set(ph[y].tolist())
            if len(y) < LEAST:
                n[0] += 1
            elif spread(cam[sorted(y)]) <= APART:
                n[1] += 1
            else:
                no = [set(np.flatnonzero(v[i] == 1)) - y, set(np.flatnonzero(v[i] == 2)) - y, set(ph[far[i]].tolist()) - y]; n[5 if len(y) >= SHARE * len(y | no[0] | no[1] | no[2]) else 2 + int(np.argmax([len(q) for q in no]))] += 1
        n *= len(free) / len(k)
    return np.r_[b.sum(), (b & used).sum(), n]


# ---------------------------------------------------------------- the walks beside one another, the rule

def again(F, one, asks, cams, E, first):
    """Each of these feet asked of every other laid walk. could: 4 photos of it, not all from within 3 ft, told an edge point named building within 3 ft of the place. again: it has a roof edge of its own within 18 in out and 8 in high (12 on the first lot). -> counts, how far off its nearest line lies within 3 ft (out, high), and the old way of asking who could tell"""
    from scipy.spatial import cKDTree
    high = (12 if first else 8) * IN; T = {}; n = dict(could=0, again=0, moved=0., could_old=0, again_old=0); off = []
    for w, e in E.items():
        e = e[e[:, UND] == 1]; T[w] = (cKDTree(e[:, X_]), e[:, P_].astype(int)) if len(e) else None
    P = np.c_[F["Q"], F["z"]]; old = {w: ((ask(P[one])[0] % 3 > 0).sum(1) >= LEAST) for w, ask in asks.items()}      # (looks through it, sees it go on, or sees it end)
    for m, i in enumerate(np.flatnonzero(one)):
        can, hit, near, mv, o_, h_ = False, False, None, np.zeros(4, bool), False, False
        for w, t in T.items():
            if w == F["walk"][i]:
                continue
            f = np.flatnonzero((F["walk"] == w) & F["laid"] & F["roof"]); q = F["Q"][f] - F["Q"][i]; al = q @ F["T"][i]; f, q, al = (x[np.abs(al) < FT] for x in (f, q, al)); o, u = q @ F["N"][i], F["z"][f] - F["z"][i] - al * F["slope"][i]; got = ((np.abs(o) < 18 * IN) & (np.abs(u) < high)).any()
            if old[w][m]:
                o_ = True; h_ |= got
            ph = np.unique(t[1][t[0].query_ball_point(P[i], 3 * FT)]) if t else []
            if len(ph) < LEAST or spread(cams[w][ph]) <= APART:
                continue
            can = True; hit |= got; mv |= [((np.abs(o + s * FT * (F["N"][f] @ F["N"][i])) < 18 * IN) & (np.abs(u) < high)).any() for s in (4.5, -4.5, 6, -6)]; z = np.hypot(o, u); k = int(z.argmin()) if len(z) else -1
            if k >= 0 and z[k] < 3 * FT and (near is None or z[k] < math.hypot(*near)):
                near = (o[k], u[k])
        n["could"] += can; n["again"] += hit; n["moved"] += mv.mean(); n["could_old"] += o_; n["again_old"] += h_; off += [near] if near else []
    return n, np.array(off).reshape(-1, 2)


def rule(r, first=False, alone=False):
    """6.84 (5): no number of it moves. r: photos, columns, roof, all (flush, unlaid and wall-over ones in), own, moved, low (each walk by itself, added up), could, again, again_moved, out, high (50 / 80%, in, or None), twin (gutters, ft, place, height at 50%, in, or None) -> the word, and why"""
    if r["photos"] < (100 if alone else 300) or r["columns"] < 2000:
        return "NOT TOLD", ["too few looks: under " + ("100" if alone else "300") + " photos asked, or 2,000 columns that could have told an edge"]
    if r["all"] < 15:
        return "STOP", ["under 15 ft of edge, flush ones and those under a wall counted in, where enough was asked"]
    if r["roof"] >= 15 and r["moved"] >= r["own"] * 2 / 3:
        return "STOP", ["the moved photos find two thirds of it"]
    seen, place = [], []
    seen += ["under 40 ft"] * int(r["roof"] < 40) + ["the moved photos find over a third of it"] * int(r["moved"] > r["own"] / 3) + ["low down over a third of it: chance, or real things that overhang there (a deck's rim)"] * int(r["low"] > r["own"] / 3); bars = ((12, 20), (10, 15)) if first else ((8, 14), (6, 12))
    if r["could"] < 20:
        place.append("another walk could tell under 20 ft of it")
    else:
        place += ["found again on under half"] * int(r["again"] < r["could"] / 2) + ["found again under 3 times the moved lines"] * int(r["again"] < 3 * r["again_moved"]) + [f"walks part in how {w}" for w, v, b in zip(("far out", "high"), (r["out"], r["high"]), bars) if v is None or v[0] > b[0] or v[1] > b[1]]
    t = r["twin"]; t = t if t and t[0] >= 3 and t[1] >= 20 else None; place += ["off the twin's gutters"] * bool(t and max(t[2:]) > 12)
    return ("GO", [] if t else ["place not proved against an error all photos share: the twin's gutters NOT TOLD"]) if not seen + place else ("BETWEEN", (["the edge is seen, its place not proved"] if not seen else []) + seen + place)


# ---------------------------------------------------------------- the files

def group_of(kinds):
    """The yard labeller's kinds as eaves.OVER has them, but a deck or a pergola apart, and every named thing it leaves out as `other things`"""
    import eaves as EV
    return {k: 6 if k in ("deck", "pergola") else EV.OVER.get(k, 7) for k in kinds or [] if k != "other"}


def read(raw, photos, grids, up, every=False):
    """A walk's photos whose raw depth lies in the picture's own frame, on the map -> [photo], what is to be said of them; or why it is VOID. every (eave_carry.py's word, 6.85): those without depth too, with none in them; and of each its names as kept (L; named: it has some), whether it has depth (deep), and its file (path)"""
    import eaves as EV
    import photo_ties as PT
    W = PT.read_walk(raw, photos, grids if grids != "-" and os.path.isdir(grids) else "-", dict(PT.KNOBS, step=0., longer=1., jobs=1)); n = len(W["t"])
    if not n or not W["grids"] and not every:
        return [], "none of its photos is here" if not n else "no grid of its is in its picture's own frame"
    kinds = next((json.load(open(f)) for f in (os.path.join(d, "yard-kinds.json") for d in (photos, raw)) if os.path.exists(f)), None); kinds = kinds.get("kinds") if isinstance(kinds, dict) else kinds; laid = EV.laid_at(raw, W["t"]); G = []; got = off = own = full = bare = 0; said = []; phone = {**EV.OVER_PHONE, **dict.fromkeys(range(8, 12), 7)}
    for i, (path, stem, left, w, h, _) in enumerate(W["jobs"]):
        deep = bool(stem) and "rdepth" not in left and os.path.exists(f"{stem}.rdepth")
        if not deep and not every:
            continue
        got += deep
        if not np.isfinite(W["place"][i]).all():
            off += deep; continue
        F, c, smooth = np.zeros((NY, NX), np.float32), (), False
        if deep:
            F = PT.depth_at(stem, left, np.zeros((1, 2)), w, h)[1]; c = np.fromfile(f"{stem}.rdepth", "<u2")[2 + NX * NY:]; F = F if F.any() else np.zeros((NY, NX), np.float32); smooth = bool(len(c)) and bool(F.any()) and bool((c[F.ravel() > 0] == 255).all()); full += smooth; said.append((F > 0).mean())
        s = path.rsplit(".", 1)[0]; yk = EV.names_in(s, kinds, group_of(kinds), None) if kinds and os.path.exists(f"{s}.yk") else None; L = yk if yk is not None else EV.names_in(stem, None, {}, phone) if stem and "sem" not in left else None; own += yk is not None; bare += L is None      # (never the pack's phone names of an old walk: they lie degrees off the picture)
        named = L is not None; L = np.zeros((NY, NX), np.uint8) if L is None else L[((np.arange(NY) + .5) / NY * L.shape[0]).astype(int)][:, ((np.arange(NX) + .5) / NX * L.shape[1]).astype(int)]
        a = W["turn"][i]; Z = np.array([[math.cos(a), -math.sin(a), 0], [math.sin(a), math.cos(a), 0], [0, 0, 1.]]); R = Z @ W["R"][i]; assert np.abs(R[:, 2] - W["way"][i]).max() < 1e-6, "the photo's way on the map is not its own turned by the walk's turn"
        G.append(photo(W["place"][i] + [0, 0, up], R, W["lens"][i], w, h, F * W["size"][i], L, float(W["t"][i]), os.path.basename(path), bool(laid[i]), smooth))
        if every:
            G[-1].update(L=L, named=named, deep=deep, path=path)
    D = [p for p in G if p.get("deep", True)]; b = np.sum([p["bled"] for p in G], 0) if G else (0, 0); return G, f"{n} photos, {got} with a raw grid in their own frame, {off} of those with no place on the map; asked {len(D) - full}, {sum(p['laid'] and not p['smooth'] for p in D)} of them laid; {100 * np.mean(said or [0]):.0f}% of their cells told; names by the yard labeller in {own}, none in {bare}; of cells named sky {pc(*b)} hold depth within 26 ft (bleeding), left out; {full} hold the smoothed depth for the raw, told apart" + (f"; {len(G) - len(D)} more with no depth, asked for their names alone" if every else "")


def lent(got, lend):
    """held's own answer (edges.py), made without the walks `lend` (docs/TWIN-TUNING.md 6.92 (5) 2: the replays make no wall and no ground), with how much each of these is to be raised added to it, as sky_open.gather has it of every walk: by its own ground, on the one zero"""
    import sky_open as SO
    for raw in lend if got else ():
        o = SO.ground_offset(raw, got[3])
        if o is not None:
            got[1][raw] = o[0]
    return got


def run(out, made, walks, roofs=None, twin=None, stands=None, first=False, jobs=4, say=say, lend=()):
    import eaves as EV
    import edges as ED
    import sky_open as SO
    t0 = time.time(); clock = lambda: f"[{time.time() - t0:4.0f} s]"; ids = [os.path.basename(os.path.normpath(w[0])).replace("raw-", "") for w in walks]; cut = lambda s: say(s if len(s) < 890 else s[:885] + " ...")  # noqa: E731
    cut("A ROOF'S EDGE BY THE PHONE'S DEPTH, SEEN FROM BELOW (docs/TWIN-TUNING.md 6.84). Edges first, the word last; no lidar and no twin makes, moves or drops one.")
    if stands:
        assert stands in ids, "the walk asked by name is not among the walks"; EV.STANDS.add(stands); cut("THE WORD BELOW IS ONE WALK'S, stands=, where the reference has it; the others only bear it out.")
    got = lent(ED.held(made, [(raw, photos) for raw, photos, _ in walks if raw not in lend], dict(EV.KNOBS, jobs=jobs), lambda s: cut("   " + s), t0), lend); up, W, lidar = (got[1], got[2], got[3]) if got else ({}, None, None); mine = [stands is None or i == stands for i in ids]
    own = {raw: SO.own_ground(raw) for raw, *_ in walks}; own = {r: np.stack([g[0], g[1], g[2] + (up.get(r) or 0.)]) for r, g in own.items() if g is not None}; every = [g for r, g in own.items() if up.get(r) is not None and r not in lend]; every = EV.grounds(*np.concatenate(every, 1)) if every else None; parts, nul, void, O = [], {}, [], []; E_, asks, cams = {}, {}, {}; N, fun = np.zeros(len(WHY), int), np.zeros(8); asked = 0; lost = np.zeros(2, int); smooth = []; cap = False; caps = 0
    for w, (raw, photos, grids) in enumerate(walks):
        G, s = read(raw, photos, grids, up.get(raw) or 0.)
        if not G:
            void.append(ids[w]); cut(f"  walk {ids[w]}: VOID, not asked: {s}."); continue
        for p in G:                               # (a walk whose heights stand on no common zero is held against nobody's)
            p["laid"] &= up.get(raw) is not None
        a, b = (EV.grounds(*own[raw]) if raw in own else None), every if up.get(raw) is not None else None

        def ground(q, a=a, b=b):                  # (the walk's own ground; where it saw none, the other walks' on the same zero; nan: nobody's)
            v = a(q) if a else np.full(len(q), np.nan); return np.where(np.isfinite(v), v, b(q)) if b and not np.isfinite(v).all() else v
        if a is None and not np.isfinite(ground(np.array([p["C"][:2] for p in G]))).any():
            void.append(ids[w]); cut(f"  walk {ids[w]}: VOID, not asked: no ground of its own, and no other walk's under it."); continue
        cut(f"{clock()} walk {ids[w]}: {s}" + ("" if up.get(raw) is not None else "; its heights could not be set on the others'") + ".")
        for smo, laid in ((False, True), (False, False), (True, True), (True, False)):      # (a walk's part that was not laid stands elsewhere: searched by itself)
            H = [p for p in G if p["laid"] == laid and p["smooth"] == smo]
            if len(H) < LEAST:
                continue
            ask = Asker(H); cam = ask.cam; E, X, c, l_ = searched(H, ground, ask)
            if smo:
                smooth += [(w, laid, X)] if mine[w] else []; continue
            parts.append((w, laid, X)); cap |= c; lost += l_; n, tops = why(H, E, ground)
            if laid:
                E_[w], asks[w], cams[w] = E, ask, cam
            if mine[w]:
                asked += len(H); N += n; fun += funnel(E, X, cam, ask)
                if laid:                          # (of what is counted, and no more)
                    q = by_chance(H, ground, ask, w); nul[w] = beside(X, q); caps += q[2]
            O.append((w, H, E, X, tops))
    S = footing(smooth)[0]; S = int(once(S, S["word"] == 1).sum())
    if not any(mine[w] for w, *_ in parts):
        json.dump(dict(v=1, word="VOID", void=void, walks=ids), open(out, "w")); cut("THE RULE: VOID. No photo of what is asked could be read; nothing is said of the depth." + (f" (Photos that hold the smoothed depth for the raw were: {S} ft of building's edge in them, in no count, for that depth puts an edge a foot too far in.)" if smooth else "")); return "VOID"
    F, L = footing(parts); my = np.array([mine[w] for w in F["walk"]], bool); laid = F["laid"] & my; one = once(F, F["roof"] & laid); far = once(F, (F["word"] == 1) & my); own_, moved, low = np.sum(list(nul.values()), 0) if nul else (0, 0., 0)
    keep(out, dict(v=1, word="NOT JUDGED: the run ended before its word", void=void, walks=ids), F, L, one, O)      # (what was found outlives a judge that fails)
    words = {v: int(once(F, my & (F["word"] == k)).sum()) for k, v in NAMES.items() if k != 1}; bare = lambda k: int(once(F, F[k] & my).sum()); by = lambda k, d: ", ".join(f"{v} {n}" for q, v in d.items() if (n := int((one & (k == q)).sum()))) or "none"  # noqa: E731
    cut(f"{clock()} EDGES FOUND, ft, each foot once. ROOF EDGE (named building, hangs, no wall standing on over it): {one.sum()}" + (f", and {int(once(F, F['roof'] & my & ~F['laid']).sum())} by photos not laid on the others, or of a walk with no height" if (my & ~F["laid"]).any() else "") + f". TOLD APART: flush, a wall's top or an eave whose underside gave no depth {bare('flush')}; a wall stands on over it (window glass, or a roof before a higher wall) {bare('deep')}; lines named otherwise: " + (", ".join(f"{k} {v}" for k, v in words.items() if v) or "none") + f". By the photos holding the smoothed depth, in no count: {S}." + (" A CAP ON LINES WAS REACHED: there may be more." if cap else ""))
    if one.any():
        g = F["z"][one] - (every(F["Q"][one]) if every else np.nan); tall = " / ".join(f"{v / FT:.0f}" for v in np.percentile(g[np.isfinite(g)], (20, 50, 80))) + " ft (20 / 50 / 80%)" if np.isfinite(g).any() else "not known"
        Y = [L[i][2] for i in np.unique(F["wall"][one])]; q = np.array([x["by_far"] for x in Y if x["by_far"] is not None]).reshape(-1, 2) / IN; cut(f"OF THE ROOF EDGE, ft: past it {by(F['past'], {**NAMES, 1: 'building (its own roof or one behind)'})}; sloping over 1 in 6 (a rake) {int((one & (np.abs(F['slope']) > 1 / 6)).sum())}; over the walks' ground {tall}; held by two spells or more {int((one & (F['spells'] > 1)).sum())}. Its lines' photos {np.percentile([len(x['photos']) for x in Y], (20, 50, 80)).round().astype(int).tolist()} (20 / 50 / 80%); doubt {two([x['doubt'][0] / IN for x in Y])} in out, {two([x['doubt'][1] / IN for x in Y])} high (50 / 80%).")
        cut("NEAR AND FAR LOOKS AT THE SAME LINE (under 13 ft less 13 to 26 ft): " + (f"out {np.median(q[:, 0]):+.1f} in the middle, {two(q[:, 0])} (50 / 80%); high {np.median(q[:, 1]):+.1f}, {two(q[:, 1])}; {len(q)} lines. An error that grows with distance shows here; one all photos share does not." if len(q) else "no line has both."))
    z = np.concatenate([q[2] for q in O]); b = z[z[:, UND] == 1]; cut(f"EDGE POINTS NAMED BUILDING, all walks: {len(b):,}; standing by the depth's jump {pc((b[:, BY] == 1).sum(), len(b))}, by the turn of the name {pc((b[:, BY] == 2).sum(), len(b))}, by both {pc((b[:, BY] == 3).sum(), len(b))}. At {lost[0]:,} edge points nobody saw the ground: the ground at the camera stood in; {lost[1]:,} more had none there either and are left out.")
    cut(f"THE FUNNEL: of {fun[0]:,.0f} edge points named building, {pc(fun[1], fun[0])} are in a line that stands. The rest: " + ", ".join(f"{k} {pc(v, fun[0])}" for k, v in zip(("under 4 photos", "all from one place", "most look through it", "most see it go on up", "most have their edge elsewhere", "not three feet in a row, or beside a line"), fun[2:])) + ".")
    e = N[2:].sum(); cols = int(N[ASKED].sum()); cut(f"WHY NOT. {e:,} columns whose building ends in the picture by name: " + ", ".join(f"{WHY[i]} {pc(N[i], e)}" for i in range(2, len(WHY)) if N[i]) + f". {cols:,} of them could have told an edge (the building told within 26 ft in the column, high enough over a ground that is known). Beside them {N[1]:,} where the building runs out of the picture.")
    cut(f"THE NULLS, by the same steps, laid photos, each walk by itself: its roof edge / each photo moved by itself up to 6 ft, the mean of {DRAWS} draws / the search 2 to 5.5 ft up, ft: " + (", ".join(" / ".join(f"{v:.0f}" for v in nul[w]) for w in nul) or "none") + f"; added up {own_:.0f} / {moved:.0f} / {low:.0f}: moved {pc(moved, own_)}, low {pc(low, own_)} (chance, or real things that overhang low down, a deck's rim)." + (f" A CAP ON LINES WAS REACHED in {caps} of the {len(nul) * (DRAWS + 1)} searches: the nulls may be larger." if caps else " No cap was reached.") + " They say `not by chance`, not `no false edge`.")
    n, off = again(F, one, asks, cams, E_, first); r = dict(photos=asked, columns=cols, roof=int(one.sum()), all=int(far.sum()), own=float(own_), moved=float(moved), low=float(low), could=n["could"], again=n["again"], again_moved=n["moved"], out=None, high=None, twin=None)
    if len(off):
        r["out"], r["high"] = ([float(v) for v in np.percentile(np.abs(off[:, k]) / IN, (50, 80))] for k in (0, 1))
    cut(f"ANOTHER LAID WALK could tell {n['could']} ft of it and found {n['again']} again (moved 4.5 and 6 ft: {n['moved']:.1f}); its nearest line within 3 ft, at {len(off)} ft, is {two(off[:, 0], 1 / IN)} in off out, {two(off[:, 1], 1 / IN)} high (50 / 80%){f', the nearest of up to {len(E_) - 1} walks, which flatters a lot with many' if len(E_) > 2 else ''}. Asked the loose way (any photos with depth near the place): {n['again_old']} of {n['could_old']}.")
    zero = np.zeros(len(F["Q"]))
    if W is not None:
        on = EV.once(W, W["word"] == 1); q = F["Q"][one][None] - W["Q"][on][:, None] if on.any() else np.zeros((0, 0, 2)); a, o = (np.abs((q * W[k][on][:, None]).sum(-1)) if k == "T" else (q * W[k][on][:, None]).sum(-1) for k in "TN"); hit = (a < .75 * FT) & (o > -.5 * FT) & (o < 3.6 * FT); up_ = [float(np.min(np.abs(F["z"][one][h] - t))) * np.sign((F["z"][one][h] - t)[np.argmin(np.abs(F["z"][one][h] - t))]) / FT for h, t in zip(hit, W["top"][on]) if h.any()]
        cut(f"BESIDE THE WALLS THE WALKS HOLD: {on.sum()} ft of building wall, {int(hit.any(1).sum()) if hit.size else 0} ft of it with a roof edge from 6 in behind to 3.6 ft before it" + (f", {np.median(up_):+.1f} ft from the wall's known top (the middle)" if up_ else "") + ".")
    if twin:
        g = EV.gutters(*twin); X = [dict(feet=np.flatnonzero(one & (F["wall"] == i)), d=0., h=float(np.median(F["z"][one & (F["wall"] == i)]))) for i in np.unique(F["wall"][one])]; t = EV.by_twin(F, X, g, None, None, lambda s: None); r["twin"] = (t["gutters"], t["feet"], t["place"][0], t["height"][0]) if t["place"] else None
        cut(f"THE TWIN'S GUTTERS, which only judge: {len(g)}, a line at {t['gutters']} of them over {t['feet']} ft" + (": out {:.1f} / {:.1f} in, high {:.1f} / {:.1f} (50 / 80%)".format(*t["place"], *t["height"]) if t["place"] else "") + ("." if t["gutters"] >= 3 and t["feet"] >= 20 else ": under 3 gutters or 20 ft, NOT TOLD."))
    if roofs and one.any():
        import tune_evidence as TE
        q = TE.read_grid(roofs[0]); a, b = np.meshgrid(q["east"][::4], q["north"][::4]); o = lidar(a.ravel(), b.ravel()) - q["ground"][::4, ::4].ravel() if lidar else np.zeros(0); c = ED.beside_roof(F, one, zero, F["z"], EV.roof_at(*roofs)); ok = np.isfinite(o).sum() >= 50 and abs(np.nanmedian(o)) < .3
        cut(f"THE LIDAR'S ROOF EDGE, a loose check, its own 4 in and 1 m squares beside it: none within 5 ft at {c['none']} of {one.sum()} ft; else the roof edge found lies " + (" / ".join(f"{v:.0f}" for v in c["out"]) if c["out"] else "-") + " in off it out" + (", " + " / ".join(f"{v:.0f}" for v in c["high"]) + " high" if c["high"] and ok else ", heights not from one zero" if not ok else "") + " (50 / 80%). In no rule.")
    word, tail = rule(r, first, bool(stands)); say("--------------------------------------------------------------")
    cut(f"THE RULE, {'this walk alone' if stands else 'the first lot' if first else 'the second lot'}: {word}" + (f" ({'; '.join(tail)})" if tail else "") + f". Roof edge {r['roof']} ft; the walks' own added up {own_:.0f}, moved {moved:.0f}, low {low:.0f}; found again {r['again']} of {r['could']}; {asked:,} photos asked, {cols:,} columns; {len(walks) - len(void)} walks asked, {len(void)} VOID" + (f" ({', '.join(void)})" if void else "") + "." + (" It closes this depth for what WHY NOT names, not the AR; and nothing is closed before all three runs are read." if word == "STOP" else ""))
    keep(out, dict(v=1, word=word, why=tail, numbers=r, void=void, walks=ids), F, L, one, O); cut(f"{clock()} done."); return word


def keep(out, head, F, L, one, O):
    """PRIVATE: the lines, and by photo what is to be drawn on it, in its 0-1 coordinates: edge points [u, v, line (-1 none), name, hang in (none: not known), by], the lines it told [line, u, v, u, v], the building's tops with no edge [u, v, reason]; and its time and camera (place, turn by rows, lens, width and height). Drawn by eave_look.py"""
    def uv(p, X):
        q = (np.asarray(X) - p["C"]) @ p["R"]; z = np.where(q[:, 2] > .05, q[:, 2], np.nan); return np.c_[(q[:, 0] / z * p["lens"][0] + p["lens"][2]) / p["w"], (q[:, 1] / z * p["lens"][1] + p["lens"][3]) / p["h"]]
    num = {id(x): i for i, (*_, x) in enumerate(L)}; J = []; r4 = lambda v: [round(float(a), 4) if math.isfinite(a) else None for a in v]  # noqa: E731
    for w, H, E, X, tops in O:
        of = np.full(len(E), -1); told = [[] for _ in H]; bare = [[] for _ in H]
        for x in X:
            of[x["rows"]] = num[id(x)]
            for p in x["photos"]:
                told[p].append(num[id(x)])
        for i, c, a, e in tops:
            bare[i].append((c, a, e))
        for i, p in enumerate(H):
            k = E[:, P_] == i; e = [[*r4(q), int(n), int(r[UND]), round(float(r[HNG]) / IN) if r[HNG] >= 0 else None, int(r[BY])] for q, n, r in zip(uv(p, E[k][:, X_]), of[k], E[k])]; ends = [[n, *r4(uv(p, L[n][2]["P"][[0, -1]]).ravel())] for n in told[i]]; d = [(c, p["C"] + [math.sin(a) * math.cos(v), math.cos(a) * math.cos(v), math.sin(v)]) for c, a, v in bare[i]]
            J.append(dict(walk=w, photo=p["name"], laid=p["laid"], t=round(float(p["t"]), 1), cam=[round(float(v), 5) for v in (*p["C"], *np.ravel(p["R"]), *p["lens"], p["w"], p["h"])], edge=e, lines=ends, bare=[[*r4(uv(p, x[None])[0]), c] for c, x in d if c != 2]))
    json.dump(dict(head, names=NAMES, reasons=WHY, lines=[dict(walk=int(w), laid=bool(l), name=x["name"], hangs=x["hang"] >= HANG, hang_in=round(x["hang"] / IN, 1), past=x["past"], photos=len(x["photos"]), spells=x["spells"], doubt_in=(x["doubt"] / IN).round(1).tolist(), slope=round(x["slope"], 3), ends=x["P"][[0, -1]].round(3).tolist(), at=[int(q - x["feet"][0]) for q in x["feet"]], n=x["n"][:2].round(4).tolist(), feet=[dict(roof=bool(F["roof"][i]), counted=bool(one[i]), wall_on=bool(F["on"][i])) for i in np.flatnonzero(F["wall"] == n)]) for n, (w, l, x) in enumerate(L)], photos=J), open(out + ".part", "w"), default=lambda v: v.item()); os.replace(out + ".part", out)


# ---------------------------------------------------------------- the self-test: made-up houses (the design's yards)

PW, PH = 480, 1067
LENS = np.array([443 * PW / 288, 443 * PH / 640, PW / 2, PH / 2])          # the app's own picture and lens (as edges_yard.py has it)
B, P, SKY, GND = 1, 2, 4, 5


def quad(a, b, c, d):
    return [np.array(p, float) * FT for p in (a, b, c, d)]


def house(x0, y0, w, l, eave, out, rake, pitch, gut=5 / 12):  # noqa: E741
    """Eaves along x at y0 and y0 + l, gables at x0 and x0 + w; feet -> pieces [(corners, name, kind)], true edges [(a, b, what, outward)]"""
    x1, y1, ym, top, Q, E = x0 + w, y0 + l, y0 + l / 2, eave + .6, [], []; r = top + pitch * (l / 2 + out)
    for y, s in ((y0, -1), (y1, 1)):
        o = y + s * out; g = o + s * gut; a, b = x0 - rake, x1 + rake; Q.append((quad((x0, y, 0), (x1, y, 0), (x1, y, eave + .6), (x0, y, eave + .6)), B, 1)); Q.append((quad((a, y, eave), (b, y, eave), (b, o, eave), (a, o, eave)), B, 2)); Q.append((quad((a, o, eave), (b, o, eave), (b, o, top), (a, o, top)), B, 3))
        Q.append((quad((a, o, top - gut), (b, o, top - gut), (b, g, top - gut), (a, g, top - gut)), B, 3)); Q.append((quad((a, g, top - gut), (b, g, top - gut), (b, g, top), (a, g, top)), B, 3)); Q.append((quad((a, o, top), (b, o, top), (b, ym, r), (a, ym, r)), B, 4)); E.append((np.array((a, g, top)) * FT, np.array((b, g, top)) * FT, "eave", np.array([0, s])))
    for x, s in ((x0, -1), (x1, 1)):
        o = x + s * rake; Q.append((quad((x, y0, 0), (x, y1, 0), (x, y1, top), (x, y0, top)), B, 1)); Q.append(([*quad((x, y0, top - .3), (x, y1, top - .3), (x, ym, r - .3), (x, ym, r - .3))], B, 1))
        for y in (y0 - out, y1 + out):
            Q.append((quad((x, y, top - .4), (o, y, top - .4), (o, ym, r - .4), (x, ym, r - .4)), B, 2)); Q.append((quad((o, y, top - .4), (o, ym, r - .4), (o, ym, r + .1), (o, y, top + .1)), B, 3)); E.append((np.array((o, y, top + .1)) * FT, np.array((o, ym, r + .1)) * FT, "rake", np.array([s, 0])))
    return Q, E


def yard(seed, stor=1, what="house", glass=False, trees=26, pitch=None):
    """what: house | box (walls and a flat top, nothing hangs) | none (hedges). glass: windows whose depth reads 5 ft too deep. pitch: that roof with nothing behind it"""
    g = np.random.default_rng(seed); U = g.uniform; e = 8.4 if stor == 1 else 17.6; Q, E = house(-20, 0, 40, 28, e, U(1, 2), U(.5, 1.2), pitch or U(.33, .6)) if what == "house" else ([], [])
    box = lambda x, y, w, l, h, lab: [(quad((*a, 0), (*b, 0), (*b, h), (*a, h)), lab, 5) for a, b in zip(((x, y), (x + w, y), (x + w, y + l), (x, y + l)), ((x + w, y), (x + w, y + l), (x, y + l), (x, y)))] + [(quad((x, y, h), (x + w, y, h), (x + w, y + l, h), (x, y + l, h)), lab, 5)]  # noqa: E731, E741
    if what == "box":
        Q = box(-20, 0, 40, 28, 9, B)
    if what == "house" and stor == 1 and not pitch:
        q, e2 = house(-8, 9, 14, 12, 17.5, 1.2, 1., .5); Q, E = Q + q, E + e2                          # an upper storey set back
    if glass:
        Q += [(quad((x, y, a), (x + 5, y, a), (x + 5, y, b), (x, y, b)), B, 7) for a, b in ((2.5, 6.6), (11.5, 15.5))[:stor] for x in (-17, -9, 3, 11) for y in (-.05, 28.05)]
    for _ in range(3):
        x = U(-19, 14); Q += box(x, g.choice([-4.2, 28.7]), U(3, 7), 3.2, U(2.5, 6), P)               # shrubs by the wall
    if what == "none":
        Q += box(-20, 0, 40, 3, U(7, 9), P) + box(-20, 28, 40, 3, U(7, 9), P)
    T = []
    for _ in range(trees):                                                                            # trunks, and limbs as thin uprights
        a, d = U(0, 2 * math.pi), U(1.2, 2.2); x, y = 33 * d * math.cos(a), 14 + 26 * d * math.sin(a); T.append((x, y, U(.3, .8), 0, U(25, 50)))
        for _ in range(7):
            b, q = U(0, 6.28), U(0, 9); T.append((x + q * math.cos(b), y + q * math.sin(b), U(.05, .3), U(9, 16), U(18, 45)))
    return dict(Q=Q, E=E, T=np.array(T).reshape(-1, 5) * FT)


def cast(Y, C, R):
    """-> ranges, names, kinds (1 wall, 2 underside, 3 gutter or fascia, 4 roof, 6 trunk, 7 glass), all (128, 72)"""
    i, j = np.meshgrid((np.arange(NX) + .5) / NX * PW, (np.arange(NY) + .5) / NY * PH); D = np.stack([(i - LENS[2]) / LENS[0], (j - LENS[3]) / LENS[1], np.ones_like(i)], -1); D = (D / np.linalg.norm(D, axis=-1, keepdims=True) @ R.T).reshape(-1, 3); r = np.where(D[:, 2] < -1e-4, -C[2] / np.minimum(D[:, 2], -1e-4), 1e3); lab = np.where(r < 1e3, GND, SKY).astype(np.uint8); kd = np.zeros(len(D), np.uint8)
    for q, l, kind in Y["Q"]:  # noqa: E741
        a = q[0]; n = np.cross(q[1] - a, q[2] - a); n /= np.linalg.norm(n); den = D @ n; den = np.where(np.abs(den) > 1e-9, den, 1e9); t = ((a - C) @ n) / den; ok = np.flatnonzero((t > .05) & (t < r) & (np.abs(den) < 1e8)); X = C + t[ok, None] * D[ok]; ins = np.ones(len(X), bool)
        for m in range(4):
            e = q[(m + 1) % 4] - q[m]
            if np.linalg.norm(e) > 1e-9:
                ins &= np.cross(e, X - q[m]) @ n * np.sign(np.cross(e, sum(q) / 4 - q[m]) @ n) >= -1e-9
        o = ok[ins]; r[o] = t[o]; lab[o] = l; kd[o] = kind
    a = (D[:, :2] ** 2).sum(1)
    for x, y, rad, z0, z1 in Y["T"]:
        w = np.array([x, y]) - C[:2]
        if abs(np.hypot(*w)) < rad + .05:
            continue
        b = D[:, :2] @ w; q = b * b - a * (w @ w - rad * rad); k = q > 0; t = np.where(k, (b - np.sqrt(np.maximum(q, 0))) / np.maximum(a, 1e-9), 1e3); z = C[2] + t * D[:, 2]; k &= (t > 0) & (t < r) & (z > z0) & (z < z1); r[k] = t[k]; lab[k] = P; kd[k] = 6
    return tuple(v.reshape(NY, NX) for v in (np.where(kd == 7, r + 5 * FT, r), lab, kd))


WORST = dict(holes=.6, smear=1, bare=.6, wrong=.2, lab_off=2., pose=3.)


def walked(Y, seed, n=260, holes=.35, smear=0, bare=0., wrong=.08, lab_off=1.2, pose=1., bleed=0, handed=False, k0=0, tour=1.6, rough=0.):
    """A walk round it, a photo a second, what raw depth and a labeller do to each. holes: share of cells missing; bare: of plain trim; bleed: cells near depth runs into the sky; rough: more noise beside the 1.2% -> [photo]"""
    from scipy.ndimage import gaussian_filter as gf, minimum_filter
    g = np.random.default_rng(seed); G = []; dr = np.zeros(3); s = g.uniform(0, 1); blob = lambda k: gf(g.standard_normal((NY, NX)), k)  # noqa: E731
    for i in range(n):
        a = 2 * math.pi * (s + i / n * tour); d = 14.5 + 7.5 * math.sin(i / 23. + s * 9); x, y = math.cos(a), math.sin(a); k = max(abs(x) / (20 + d), abs(y) / (14 + d)); C = np.array([x / k, 14 + y / k, 4.8 + .5 * math.sin(i / 17)]) * FT; v = np.array([np.clip(C[0] / FT, -20, 20), np.clip(C[1] / FT, 0, 28)]) * FT - C[:2]
        yaw = math.atan2(*v) + math.radians(45 * math.sin(i / 11.) + g.normal(0, 8)); p = math.radians(g.uniform(15, 38) if i // 12 % 4 == 0 else g.uniform(-22, 8)); f = np.array([math.sin(yaw) * math.cos(p), math.cos(yaw) * math.cos(p), math.sin(p)]); r = np.array([math.cos(yaw), -math.sin(yaw), 0]); R = np.stack([r, np.cross(f, r), f], 1); z, l, kd = cast(Y, C, R)  # noqa: E741
        z0 = z = np.where(l == SKY, minimum_filter(z, 2 * bleed + 1), z) if bleed else z; z = np.minimum(z, 60.)
        if smear:
            z = gf(minimum_filter(z, 3), smear * .8)
        q = blob(2.); m = blob(1.8); z = z * (1 + .012 * q / q.std()); F = np.where((z < 20) & (m > np.quantile(m, holes)), z, 0); m = blob(3.); F = np.where(np.isin(kd, (2, 3)) & (m < np.quantile(m, bare)), 0, F) if bare else F
        if handed:                               # the smoothed depth in the raw one's place: no holes, every step a ramp
            q = blob(3.); F = np.exp(gf(np.log(np.where(z0 > 60, 18., np.minimum(z0, 25.))), 2.5)) * (1 + .015 * q / q.std())
        if rough:
            q = gf(np.random.default_rng([seed, i]).standard_normal((NY, NX)), 2.); F = F * (1 + rough * q / q.std())
        a, b = blob(4.), blob(4.); a, b = a * lab_off / a.std(), b * lab_off / b.std(); jj, ii = np.meshgrid(np.arange(NY), np.arange(NX), indexing="ij"); L = l[np.clip(np.round(jj + a), 0, NY - 1).astype(int), np.clip(np.round(ii + b), 0, NX - 1).astype(int)].copy(); m = blob(6.); L[m > np.quantile(m, 1 - wrong)] = g.choice([0, B, P, SKY])
        dr = .97 * dr + g.normal(0, pose * .25 * IN, 3); G.append(photo(C + dr, R, LENS, PW, PH, F.astype(np.float32), L, float(i + k0), f"key-{i:04d}.jpg")); G[-1].update(F=F, L=L)
    return G


def judged(Y, Ls):
    """The lines of a made-up walk against its true edges -> ft of each kind, wrong ones (1.5 ft or more off), and of the roof edge how far off out and high, in"""
    F, _ = footing([(0, True, Ls)]); P_all = np.c_[F["Q"], F["z"]]; m = np.full(len(P_all), 9.); V = np.zeros((len(m), 2)); rake = np.zeros(len(m), bool)
    for a, b, what, nn in Y["E"]:
        L = np.linalg.norm(b - a); d = (b - a) / L; v = P_all - a; v = v - np.clip(v @ d, 0, L)[:, None] * d; r = np.linalg.norm(v, axis=1); k = r < m; m[k] = r[k]; V[k] = np.c_[v[:, :2] @ nn, v[:, 2]][k]; rake[k] = what == "rake"
    ok = m < 1.5 * FT; R = F["roof"]; return dict(roof=int((R & ok).sum()), wrong=int((R & ~ok).sum()), rake=int((R & ok & rake).sum()), flush=int(F["flush"].sum()), deep=int(F["deep"].sum()), deep_wrong=int((F["deep"] & ~ok).sum()), other=int((F["word"] != 1).sum())), V[R & ok] / IN


def one_yard(seed, nulls=False, second=False, stor=1, what="house", glass=False, pitch=None, shift=(4., -3., 2.), **kw):
    flat = lambda q: np.zeros(len(q)); Y = yard(seed, stor, what, glass, pitch=pitch); G = walked(Y, seed + 100, **kw); ask = Asker(G); E, X, _, _ = searched(G, flat, ask); O, V = judged(Y, X); n, _ = why(G, E, flat); O.update(true=sum(np.linalg.norm(b - a) / FT for a, b, *_ in Y["E"]), why=n, columns=int(n[ASKED].sum()))  # noqa: E731
    if nulls:
        q = by_chance(G, flat, ask, seed); O["own"], O["moved"], O["low"] = beside(X, q); O["draws"] = [alone(x) for x in q[0]]; O["caps"] = q[2]
    if second:                                   # another walk of it, laid some 5 in and half a degree off
        H = walked(Y, seed + 500, **kw); a = math.radians(.5); Z = np.array([[math.cos(a), -math.sin(a), 0], [math.sin(a), math.cos(a), 0], [0, 0, 1.]])
        for p in H:
            p["C"] = Z @ p["C"] + np.array(shift) * IN; p["R"] = Z @ p["R"]; p["az"] = p["az"] - a
        k2 = Asker(H); E2, X2, _, _ = searched(H, flat, k2); F, _ = footing([(0, True, X), (1, True, X2)]); O["again"], O["off"] = again(F, F["roof"] & (F["walk"] == 0), {1: k2}, {0: ask.cam, 1: k2.cam}, {0: E, 1: E2}, False)
    return O, V


def several(seed, walks, what="house", **kw):
    """Walks of one house, each laid some 4 in and a third of a degree off, through the steps, the nulls and the count `run` has -> the numbers the rule reads, and each walk's roof edge / moved / low"""
    flat = lambda q: np.zeros(len(q)); Y = yard(seed, what=what); g = np.random.default_rng(9); P, N, E, asks, cams, cols, photos, caps = [], [], {}, {}, {}, 0, 0, 0  # noqa: E731
    for w in range(walks):
        G = walked(Y, seed + 100 + 37 * w, **kw); a = math.radians(g.normal(0, .35)); Z = np.array([[math.cos(a), -math.sin(a), 0], [math.sin(a), math.cos(a), 0], [0, 0, 1.]]); d = np.r_[g.normal(0, 3.5, 2), g.normal(0, 2)] * IN
        for p in G:
            p["C"] = Z @ p["C"] + d; p["R"] = Z @ p["R"]; p["az"] = p["az"] - a
        ask = Asker(G); e, X, _, _ = searched(G, flat, ask); q = by_chance(G, flat, ask, w); P.append((w, True, X)); N.append(beside(X, q)); caps += q[2]; E[w], asks[w], cams[w] = e, ask, ask.cam; cols += int(why(G, e, flat)[0][ASKED].sum()); photos += len(G)
    F, _ = footing(P); one = once(F, F["roof"]); n, off = again(F, one, asks, cams, E, False); q = lambda k: [float(v) for v in np.percentile(np.abs(off[:, k]) / IN, (50, 80))] if len(off) else None; s = np.sum(N, 0)  # noqa: E731
    return dict(photos=photos, columns=cols, roof=int(one.sum()), all=int(once(F, F["word"] == 1).sum()), own=s[0], moved=s[1], low=s[2], could=n["could"], again=int(n["again"]), again_moved=float(n["moved"]), out=q(0), high=q(1), twin=None), N, caps


def table(say=say, a=0, b=99):
    for name, kw in (("a third of the cells missing", dict(nulls=True, second=True)), ("8 in 10 missing", dict(holes=.8)), ("WORST: 6 in 10 missing, smeared, 6 in 10 of the trim bare, a fifth misnamed, photos 3 in out", dict(WORST, nulls=True, second=True)), ("WORST, 8 in 10 missing", dict(WORST, holes=.8)), ("WORST, two storeys", dict(WORST, stor=2)), ("two storeys, window glass 5 ft too deep", dict(stor=2, glass=True, nulls=True)), ("a roof of 12 in 12, nothing behind it", dict(pitch=1.)), ("near depth bleeds 3 cells into the sky", dict(bleed=3)), ("trim that never has depth", dict(bare=1.)), ("the same, 2% more noise", dict(bare=1., rough=.02)), ("a third missing, 2% more noise", dict(rough=.02)), ("walls with a flat top, nothing hangs, 2% more noise", dict(what="box", rough=.02)), ("the smoothed depth handed over", dict(handed=True)), ("no house, WORST", dict(WORST, what="none")))[int(a):int(b)]:
        t0 = time.time(); R = [one_yard(s, **kw) for s in (5, 6, 7)]; V = np.concatenate([v for _, v in R]); m = lambda k: f"{np.mean([o[k] for o, _ in R]):.0f}"; w = sum(o["why"] for o, _ in R); e = w[2:].sum()  # noqa: E731
        say(f"  {name}: true {m('true')} ft; roof edge {m('roof')} right (rakes {m('rake')}), {m('wrong')} wrong; off out {two(V[:, 0])} (middle {np.median(V[:, 0]) if len(V) else 0:+.1f}), high {two(V[:, 1])} ({np.median(V[:, 1]) if len(V) else 0:+.1f}) in; flush {m('flush')}, wall on over it {m('deep')} ({m('deep_wrong')} wrong), other names {m('other')}" + (f"; of {m('own')} moved {m('moved')} (draws {[o['draws'] for o, _ in R]}, capped {sum(o['caps'] for o, _ in R)}), low {m('low')}" if "moved" in R[0][0] else "") + "".join(f"; again {o['again']['again']} of {o['again']['could']} (moved {o['again']['moved']:.0f}; the loose way {o['again']['again_old']} of {o['again']['could_old']})" for o, _ in R if "again" in o))
        say(f"     why not: " + ", ".join(f"{WHY[i]} {pc(w[i], e)}" for i in range(2, len(WHY)) if w[i]) + f"; {m('columns')} columns could have told ({time.time() - t0:.0f} s)")


def on_files(d, say):
    """The whole of `run` on files as the store leaves them: one walk laid and one the reference put, each with a turn, a shift, a size and a height of its own (the reference gives none: the lidar's ground does); the mended grids, the labeller's names and the phone's; a clean twin and a lidar roof"""
    import shutil

    import edges_yard as EY
    Y = yard(5); up = 200.; made = EY.made_map(os.path.join(d, "map"), ground=up); W = []
    for n, (name, at, ref, zero) in enumerate((("1000000000001", (.8, 4., -9., 1.03, 1.7), False, 0.), ("1000000000002", (-2.1, -6., 3., .97, 0.), True, .9))):
        G = walked(Y, 105 + 400 * n, n=150, tour=.95); g = np.random.default_rng(3); im = [np.clip(np.select([p["L"] == 4, p["L"] == 1], [225, 150], 70).repeat(5, 0).repeat(4, 1) + g.normal(0, 6, (640, 288)), 0, 255).astype(np.uint8) for p in G]
        raw = EY.on_disk(d, name, [dict(im=i, lab=p["L"], C=(p["C"] + [0, 0, up]) / FT, R=p["R"].T, t=p["t"]) for i, p in zip(im, G)], (0., 0., 7.6 + up / FT, -20., 20.), at, zero, ref, up); mend = os.path.join(d, f"mend-{name}"); os.makedirs(mend); ks = json.load(open(f"{raw}/keys-0000.json"))
        for i, (k, p) in enumerate(zip(ks, G)):
            s = k["name"][:-4]; mm = np.where(p["F"] > 0, p["F"] / at[3], g.uniform(.5, 4, p["F"].shape)); lost = i % 9 == 4; mm = g.uniform(.5, 4, mm.shape) if lost else mm; np.r_[NX, NY, np.round(1000 * mm).ravel(), np.where((p["F"] > 0) | lost, 200, 60).ravel()].astype("<u2").tofile(f"{mend}/{s}.rdepth")      # (unsure cells hold wild numbers, and so does a grid that could not be put back)
            shutil.copy(f"{raw}/{s}.sem", mend); k.pop("re"); k.update(dict(re=0, left=["rdepth", "sem"]) if lost else dict(re=1))
            if n == 0:                           # (what the pack has of an old walk's names lies off the picture; the labeller's are its own)
                np.r_[np.array([72, 0, 128, 0], np.uint8), np.where(p["L"] == 1, 4, np.where(p["L"] == 4, 1, 0)).astype(np.uint8).ravel()].tofile(f"{raw}/{s}.sem"); np.r_[np.array([72, 0, 128, 0], np.uint8), np.array([0, 3, 1, 0, 2, 4], np.uint8)[p["L"]].ravel()].tofile(f"{raw}/{s}.yk") if i % 2 else None
        json.dump(ks, open(f"{mend}/keys-0000.json", "w")); [k.pop(q, None) for k in ks for q in ("re", "left")]; json.dump(ks, open(f"{raw}/keys-0000.json", "w")); json.dump(dict(kinds=["other", "tree", "sky", "building", "grass", "deck"]), open(f"{raw}/yard-kinds.json", "w")); W.append((raw, raw, mend))
    # the twin's gutters where the house's eaves truly are, in a frame of its own; the lidar's roof squares over them
    import tune_clean as TC
    e = [x for x in Y["E"] if x[2] == "eave"]; M = np.array([[.8, 0, -.6, 3.], [-.6, 0, -.8, -2.], [0, 1., 0, 197.], [0, 0, 0, 1]]); I = np.linalg.inv(M); at = lambda p: (np.array(p) + [0, 0, up]) @ I[:3, :3].T + I[:3, 3]; TC.write_clean(f"{d}/clean.npz", dict(e=dict(a=at([x[0] for x in e]), b=at([x[1] for x in e]), normal=np.array([[*x[3], 0] for x in e]) @ I[:3, :3].T, judges=np.full(len(e), TC.BIT["eave_place"] | TC.BIT["eave_height"], np.uint32), fold=np.full(len(e), TC.LOCK - 1))), dict(v=1)); json.dump(dict(M=M.ravel().tolist(), ok=True), open(f"{d}/twin-map.json", "w"))  # noqa: E731
    g = f"{d}/grid"; os.makedirs(g); x = np.arange(200) * .5 - 49.75; E, N = np.meshgrid(x, x[::-1]); (a, b), t = (min(e[0][0][0], e[0][1][0]), max(e[0][0][0], e[0][1][0])), e[0][0]; Z = np.where((E > a) & (E < b) & (N > t[1]) & (N < e[1][0][1]), up + t[2] + .4 * np.minimum(N - t[1], e[1][0][1] - N), np.nan); json.dump(dict(w=200, h=200, nz=4, z0=0., dz=1.), open(f"{g}/grid.json", "w"))
    x.astype("<f4").tofile(f"{g}/grid-east.f32"); x[::-1].astype("<f4").tofile(f"{g}/grid-north.f32"); np.full((200, 200), up, "<f4").tofile(f"{g}/grid-ground.f32"); Z.astype("<f4").tofile(f"{g}/light-roofs.f32"); log = []

    def go(*a, w=W):
        import eaves as EV
        log.clear(); EV.STANDS.clear(); main(["run", f"{d}/o.json", made, *[x for q in w for x in ("--walk", *q)], *a, "--jobs", "2"], lambda s: (log.append(s), say("    " + s))); return json.load(open(f"{d}/o.json")), "\n".join(log)
    def drawn(walks):                            # (the file as the run leaves it is what the page's drawing reads: eave_look.py)
        import eave_look as EL
        shutil.copy(f"{d}/o.json", f"{d}/undersides-t1.json"); shutil.rmtree(f"{d}/look", ignore_errors=True); q = []; EL.main(["draw", f"{d}/undersides-t1.json", f"{d}/look"], q.append); D = {w: json.load(open(f"{d}/look/{w}/edgelook-undersides.json"))["photos"] for w in os.listdir(f"{d}/look")} if walks else {}; assert set(D) == set(walks) and not any("key-" in v for v in q), q; return D
    J, s = go("--stands", "1000000000002", "--twin", f"{d}/clean.npz", f"{d}/twin-map.json", "--roofs", g, g); r = J["numbers"]; assert r["roof"] >= 30 and r["could"] >= 10 and r["again"] >= .5 * r["could"] and max(r["out"][0], r["high"][0]) < 4, r
    assert r["twin"] and max(r["twin"][2:]) < 4, ("the twin's gutters", r["twin"]); end = [np.array(x["ends"]) - [0, 0, up] for x in J["lines"] if x["name"] == 1 and any(f["roof"] for f in x["feet"])]; far = [min(np.linalg.norm(p - a - np.clip((p - a) @ (b - a) / ((b - a) @ (b - a)), 0, 1) * (b - a)) for a, b, *_ in Y["E"]) / IN for q in end for p in q]; assert np.median(far) < 6 and np.percentile(far, 80) < 15, ("not where the edges truly are on the map", np.round(far))
    p = [q for q in J["photos"] if q["lines"]]; u = np.array([x[:2] for q in p for x in q["edge"]]); assert len(p) > 40 and ((u >= -.02) & (u <= 1.02)).mean() > .99 and all(x[2] > 5 for q in p for x in q["bare"]), "what is to be drawn is not on the photos"      # (an edge point lies on its line's drawn stroke)
    miss = [abs((x[0] - n[1]) * (n[4] - n[2]) - (x[1] - n[2]) * (n[3] - n[1])) / max(1e-6, math.hypot(n[3] - n[1], n[4] - n[2])) for q in p for n in q["lines"] if None not in n for x in q["edge"] if x[2] == n[0] and math.hypot(n[3] - n[1], n[4] - n[2]) > .1]; assert len(miss) > 200 and np.median(miss) < .02, "the lines drawn do not pass the edge points"
    assert all(len(v) < 890 for v in s.splitlines()) and not __import__("re").search(r"key-|\d\.\d{4}|raw-", s), "a line of the log too long, or with what it may not hold"
    D = drawn([w[0][-13:] for w in W]); k = {w: [x for p in D[w] for x in p["shapes"]] for w in D}; assert all(8 <= len(D[w]) <= 40 for w in D) and any(x["kind"] == "placed" for x in k["1000000000002"]) and not any(x["kind"] == "placed" and "another look" not in x["say"] for x in k["1000000000001"]) and all(os.path.exists(f"{d}/raw-{w}/{p['key']}") for w in D for p in D[w]), "what is drawn is not what is counted, or on photos that are not there"
    # one walk without its mended grids is VOID and the other is asked; none at all is VOID, and no STOP
    J, s = go(w=[(W[0][0], W[0][1], "-"), W[1]], *("--stands", "1000000000002")); assert J["void"] == ["1000000000001"] and J["word"] != "VOID" and J["numbers"]["roof"] >= 30; drawn(["1000000000002"]); J, s = go(w=[(q[0], q[1], "-") for q in W]); assert J["word"] == "VOID" and "STOP" not in s; drawn([])
    # a twin that says it is not to be trusted ends the run, and what was found is kept; the smoothed depth handed over in every photo is VOID, and what it held is told
    json.dump(dict(M=M.ravel().tolist(), ok=False), open(f"{d}/twin-map.json", "w"))
    try:
        go("--stands", "1000000000002", "--twin", f"{d}/clean.npz", f"{d}/twin-map.json"); raise AssertionError("a twin not to be trusted was read")
    except SystemExit:
        J = json.load(open(f"{d}/o.json")); assert J["word"].startswith("NOT JUDGED") and len(J["lines"]) > 3 and any(q["edge"] for q in J["photos"]) and not os.path.exists(f"{d}/o.json.part"); drawn([w[0][-13:] for w in W])
    for _, _, mend in W:
        for q in __import__("glob").glob(f"{mend}/*.rdepth"):
            c = np.fromfile(q, "<u2"); c[2 + NX * NY:][c[2 + NX * NY:] >= 200] = 255; c.tofile(q)
    J, s = go("--stands", "1000000000002"); assert J["word"] == "VOID" and __import__("re").search(r"were: [1-9]\d* ft", s), s


def selftest(which="", *some, say=say):
    import tempfile
    t0 = time.time()
    if which == "table":
        return table(say, *some)
    good = dict(photos=300, columns=2000, roof=40, all=40, own=60, moved=20, low=20, could=20, again=10, again_moved=3, out=(8, 14), high=(6, 12), twin=(3, 20, 12, 12))
    for ch, w in (({}, "GO"), (dict(photos=299), "NOT TOLD"), (dict(columns=1999), "NOT TOLD"), (dict(roof=39, all=39), "BETWEEN"), (dict(roof=0, all=14, moved=0, low=0), "STOP"), (dict(roof=0, all=15, moved=0, low=0), "BETWEEN"), (dict(moved=20.1), "BETWEEN"), (dict(moved=39.9), "BETWEEN"), (dict(moved=40), "STOP"), (dict(low=20.1), "BETWEEN"), (dict(low=60), "BETWEEN"), (dict(roof=14, own=14, moved=14), "BETWEEN"), (dict(could=19), "BETWEEN"), (dict(again=9), "BETWEEN"), (dict(again_moved=4), "BETWEEN"), (dict(out=(8.1, 14)), "BETWEEN"), (dict(high=(20, 40), again=0), "BETWEEN"), (dict(twin=(3, 20, 13, 1)), "BETWEEN"), (dict(twin=(2, 50, 40, 1)), "GO"), (dict(twin=None), "GO")):
        assert rule(good | ch)[0] == w, (ch, rule(good | ch))
    assert rule(good | dict(photos=100), alone=True)[0] == "GO" and rule(good | dict(out=(12, 20), high=(10, 15)), first=True)[0] == "GO" and "place not proved" in rule(good | dict(again=0))[1][0] and rule(good | dict(twin=None))[1]
    A, V = one_yard(5, nulls=True); C, U = one_yard(5, **WORST); D, _ = one_yard(5, bare=1.); X, _ = one_yard(5, what="box", rough=.02); Z, _ = one_yard(6, what="none", **WORST); say(f"  made-up, roof edge ft right / wrong: plain {A['roof']} / {A['wrong']} (rakes {A['rake']}, off {two(V[:, 0])} in out, {two(V[:, 1])} high, moved {A['moved']:.0f}, low {A['low']:.0f}); WORST {C['roof']} / {C['wrong']}; trim with no depth {D['roof'] + D['wrong']}, flush {D['flush']}; walls with nothing hanging, 2% more noise {X['roof'] + X['wrong']}, flush {X['flush']}; hedges {Z['roof'] + Z['wrong']} ({time.time() - t0:.0f} s)")
    assert A["roof"] >= 60 and A["wrong"] <= .05 * A["roof"] and A["rake"] >= 10 and np.percentile(np.abs(V), 80) < 4 and A["low"] <= A["roof"] / 3 and A["moved"] <= A["roof"] / 3, A
    assert C["roof"] >= 15 and C["wrong"] <= .1 * C["roof"] and D["roof"] + D["wrong"] <= 5 and X["roof"] + X["wrong"] <= 5 and X["flush"] >= 15 and Z["roof"] + Z["wrong"] <= 5, (C, D, X, Z)
    G = walked(yard(5), 105, n=60, tour=.4); nobody = lambda q: np.full(len(q), np.nan); e, x, _, l_ = searched(G, nobody, Asker(G)); n = why(G, e, nobody)[0]; assert not len(e) and not x and l_[0] == 0 and l_[1] > 100 and n[ASKED].sum() == 0 and n[14] > 100, ("a walk with no ground at all", l_, n)  # noqa: E731
    r, N, caps = several(5, 5, n=150, tour=.95); say(f"  five walks of one house: roof edge {r['roof']} ft; by walk, its own / moved / low: " + ", ".join(" / ".join(f"{v:.0f}" for v in q) for q in N) + f"; caps {caps}; the rule: {rule(r)} ({time.time() - t0:.0f} s)")
    assert r["roof"] > 60 and r["moved"] <= r["own"] / 3 and rule(r)[0] != "STOP", ("five walks of one house", r)
    with tempfile.TemporaryDirectory(prefix="under-") as d:
        on_files(d, say if which == "loud" else lambda s: None)
    say(f"eave_edges: ok ({time.time() - t0:.0f} s)")


def main(a, say=say):
    import argparse
    if a[:1] == ["--selftest"]:
        return selftest(*a[1:])
    p = argparse.ArgumentParser(prog="eave_edges.py", description="see the head of this file"); p.add_argument("run", choices=["run"]); p.add_argument("out"); p.add_argument("made"); p.add_argument("--walk", nargs=3, action="append", required=True); p.add_argument("--roofs", nargs=2); p.add_argument("--twin", nargs=2); p.add_argument("--stands"); p.add_argument("--first", action="store_true"); p.add_argument("--jobs", type=int, default=4); o = p.parse_args(a)
    run(o.out, o.made, o.walk, o.roofs, o.twin, o.stands, o.first, o.jobs, say)


if __name__ == "__main__":
    main(sys.argv[1:])
