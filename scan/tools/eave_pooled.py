#!/usr/bin/env python3
"""
HOW FAR OUT A THING STANDS, MEASURED INSIDE ONE PHOTO AND ADDED UP OVER THE PHOTOS (core session, 2026-12-29; docs/TWIN-TUNING.md 6.89, whose rule is frozen: no number of it is a word here).
In each photo with the phone's raw depth: is what stands at this height nearer than the wall under it, and does the wall stop there? Pooled over the photos, asked at every height up every foot of building wall the walks hold. It reads no picture, no line piece and no end of a building's name.

    python -I scan/tools/eave_pooled.py run <out.json> <made map's folder> <eave_carry.py's own words> --kept <eave-carry-<run>.json>
    python -I scan/tools/eave_pooled.py three <eave-pooled-<run>.json> <..> <..>      (6.89 (5)'s one word for the three together, but for row 7)
    python -I scan/tools/eave_pooled.py --selftest [whole]
It runs eave_carry.py's search again through its ear, as eave_missed.py does, and takes the feet at stake from eave_missed.py's part_1 and their stretches from eave_show.py, so that all three number the same feet alike. Those files are as they were, and so is what they keep.
ROW 7 (the height an eye read off the drawn photos) is not worked out here: those heights are private. What it wants is printed by stretch: where the line stands on the held wall's rungs in the photos that were shown.
A class of its own, "by pooled depth": in no other's count. Neither the lidar nor the twin makes, moves or drops anything; no live step reads this. The log: counts, feet, inches, walks by number or id. The out file holds places: private.
"""
import json
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402
from numba import njit, prange  # noqa: E402

import eave_carry as EC  # noqa: E402
import eave_edges as EE  # noqa: E402
import eave_missed as MS  # noqa: E402
import eave_show as SH  # noqa: E402
import eave_why as WY  # noqa: E402
import eaves as EV  # noqa: E402

FT, IN = EE.FT, EE.IN
HS = np.arange(5.5, 22.01, .25)                                  # step 4: the heights, ft over the ground, on the held wall's plane
FAR, HALF, WINDOW = 26 * FT, 3 * FT, 9                           # steps 1 and 2; the number a cell named window has here
BAND, WALL, OVER, LEAST, APART = 5, 8, 5, EE.LEAST, EE.APART     # cells of the band, of the wall under it, over it; photos, and not all of them from within 3 ft
LO, HI, NEARER, SHARE, STEADY, ROW, STEP = .5, 3.6, .25, .75, 2, 3, .75      # step 5: 6 in to 3.6 ft out, three in four have 3 in; heights in a row; step 8: feet in a row, ft from one to the next
COULD, BARE, NEXT, LEVEL, BACK = 4, 3.5, 37, 1 / 6, 1.5          # heights in a row; ft under the lowest known edge; the photo whose distances are handed over; under 2 in 12; ft of a part set back
SHOWN = dict(new=18, lot=9, first=13)                            # how many photos of each run were shown (6.88 (18)): it only says in which of them the rungs are read
LOTS = dict(new="this walk", lot="the second lot", first="the first lot")
BARS = dict(three=((40, 25), (15, 6)), one=((10, 5), (5, 2)))    # rows 1 and 2: GO from, STOP under
say, pc = EE.say, EE.pc
pct = lambda v, q=(20, 50, 80), k=1., f=".0f": " / ".join(f"{x * k:{f}}" for x in np.percentile(v, q)) if len(v) else "none"  # noqa: E731


# ---------------------------------------------------------------- what each photo says at every height over one foot of wall

@njit(parallel=True, cache=False)
def _heard(idx, C, oa, ok, of, sh, sa, ca, te, ce, se, F, L, q0, q1, low, d0, d1, n0, n1, H0, out, ban, zt, wal, vo, nb, nt, nu, base, any_):
    """Each of these photos over one foot (q0, q1; d along, n out). A cell is put on the held wall's plane, which gives its height; how far out it lies is its own distance's. Heights are kept in quarter feet, and every bound of step 4 is one: so each window is a few bins.
    -> by photo and height: out (ft; nan), the band from the held line (ban), its cells' own height (zt, the 80th in a hundred), the wall under it from the held line (wal), over it (vo: 0 silent, 1 goes on, 2 ends by names and no depth over it, 3 ends by depth, 4 by names with depth over it), and the band's cells: all, with depth, of a building or no name (nb, nt, nu); by photo the wall from 2 to 6.5 ft up (base) and its cells with depth here"""
    for m in prange(len(idx)):
        p = idx[m]; cx, cy = C[p, 0] - q0, C[p, 1] - q1; o = cx * n0 + cy * n1; nc, nk = sh[p]; X, Z, B = np.empty(nc * nk), np.empty(nc * nk), np.empty(nc * nk, np.int64); n = cols = 0; nm, so, al, te_ = np.zeros(112, np.int64), np.zeros(112, np.int64), np.zeros(112, np.int64), np.zeros(112, np.int64)
        for c in range(nc):
            s, t = sa[oa[p] + c], ca[oa[p] + c]; den = -(s * n0 + t * n1)
            if den <= .15:
                continue
            rho = o / den
            if abs((cx + rho * s) * d0 + (cy + rho * t) * d1) >= HALF:
                continue
            cols += 1
            for k in range(nk):
                f = F[of[p] + c * nk + k]
                if f < 0:
                    continue
                z = (C[p, 2] - low + rho * te[ok[p] + k]) / FT
                if z <= .8 or z >= 26:
                    continue
                b = int(np.floor(z * 4)); l = L[of[p] + c * nk + k]; told = 0 < f < FAR; al[b] += 1; te_[b] += told; nm[b] += 0 < l < 8; so[b] += l == 2 or l == 4  # noqa: E741
                if told and l <= 1:
                    X[n] = (o - f * ce[ok[p] + k] * den) / FT; Z[n] = (C[p, 2] - low + f * se[ok[p] + k]) / FT; B[n] = b; n += 1
        if cols < 3:
            continue
        at = np.zeros(113, np.int64)
        for i in range(n):
            at[B[i] + 1] += 1
        for b in range(112):
            at[b + 1] += at[b]
        q = at.copy(); x, zz = np.empty(n), np.empty(n)
        for i in range(n):
            x[q[B[i]]] = X[i]; zz[q[B[i]]] = Z[i]; q[B[i]] += 1
        any_[m] = te_.sum()
        if at[26] - at[8] >= WALL:
            base[m] = np.median(x[at[8]:at[26]])
        for j in range(out.shape[1]):
            h = H0 + j; b0, b1, w0, w1, a0, a1 = h - 4, h + 1, h - 16, h - 6, h + 2, h + 12
            nb[m, j] = al[b0:b1].sum(); nt[m, j] = te_[b0:b1].sum(); nu[m, j] = at[b1] - at[b0]
            if at[w1] - at[w0] < WALL:
                continue
            mw = np.median(x[at[w0]:at[w1]]); mb = mw; wal[m, j] = mw
            if nu[m, j] >= BAND:
                mb = np.median(x[at[b0]:at[b1]]); ban[m, j] = mb; out[m, j] = mb - mw; zt[m, j] = np.percentile(zz[at[b0]:at[b1]], 80)
            over = x[at[a0]:at[a1]]; named = nm[a0:a1].sum()
            if named >= 8 and 2 * so[a0:a1].sum() > named:
                vo[m, j] = 4 if len(over) >= OVER else 2
            elif len(over) >= OVER:
                on = be = 0
                for v in over:
                    on += abs(v - mw) < .75; be += v < mb - 1
                vo[m, j] = 1 if 2 * on >= len(over) else 3 if 2 * be >= len(over) else 0


class Cells:
    """Photos' depth and names, laid end to end. G: eave_edges.py's photos, turned upright"""

    def __init__(s, G):
        a = lambda f: np.concatenate([f(p) for p in G]).astype(float) if G else np.zeros(0); at = lambda n: np.r_[0, np.cumsum(n)[:-1]].astype(np.int64) if len(n) else np.zeros(0, np.int64)  # noqa: E731
        s.C = np.array([p["C"] for p in G], float).reshape(-1, 3); s.sh = np.array([p["f"].shape for p in G], np.int64).reshape(-1, 2); s.sa, s.ca, s.te, s.ce, s.se = a(lambda p: np.sin(p["az"])), a(lambda p: np.cos(p["az"])), a(lambda p: np.tan(p["els"])), a(lambda p: np.cos(p["els"])), a(lambda p: np.sin(p["els"])); s.oa, s.ok, s.of = at(s.sh[:, 0]), at(s.sh[:, 1]), at(s.sh.prod(1)); s.F = np.concatenate([p["f"].ravel() for p in G]).astype(np.float32) if G else np.zeros(0, np.float32); s.L = np.concatenate([p["l"].ravel() for p in G]).astype(np.uint8) if G else np.zeros(0, np.uint8)

    def given(s, F):
        """The same photos with other distances"""
        e = Cells.__new__(Cells); e.__dict__ = dict(s.__dict__, F=F); return e

    def at(s, Q, T, N, low, of=None):
        """-> which photos stand 2 to 45 ft before this foot of wall (of: of these alone), and what each has there"""
        q = s.C[:, :2] - Q; o = q @ N; k = (o > 2 * FT) & (o < 45 * FT) & (np.abs(q @ T) <= 45 * FT); i = np.flatnonzero(k if of is None else k & of); n = len(i), len(HS); full = lambda v, t: np.full(n, v, t); r = dict(O=full(np.nan, float), B=full(np.nan, float), Z=full(np.nan, float), W=full(np.nan, float), V=full(0, np.int8), nb=full(0, np.int64), nt=full(0, np.int64), nu=full(0, np.int64), base=np.full(n[0], np.nan), any=np.zeros(n[0], np.int64), ph=i)  # noqa: E731
        if len(i):
            _heard(i, s.C, s.oa, s.ok, s.of, s.sh, s.sa, s.ca, s.te, s.ce, s.se, s.F, s.L, float(Q[0]), float(Q[1]), float(low), float(T[0]), float(T[1]), float(N[0]), float(N[1]), int(round(HS[0] * 4)), r["O"], r["B"], r["Z"], r["W"], r["V"], r["nb"], r["nt"], r["nu"], r["base"], r["any"])
        r["C"] = s.C[i]; return r


# ---------------------------------------------------------------- pooled over the photos

@njit(cache=False)
def _far(C, k):
    """Not all of these photos from within 3 ft"""
    i = np.flatnonzero(k)
    for a in range(len(i)):
        for b in range(a):
            if (C[i[a], 0] - C[i[b], 0]) ** 2 + (C[i[a], 1] - C[i[b], 1]) ** 2 + (C[i[a], 2] - C[i[b], 2]) ** 2 > APART ** 2:
                return True
    return False


@njit(cache=False)
def _pool(O, V, C, can, M, E, S, n):
    """Step 5 at every height -> could both be told (can), the middle of OUT (M), an edge (E), photos for it less against (S), photos with a band (n)"""
    for j in range(O.shape[1]):
        a, e = np.isfinite(O[:, j]), V[:, j] > 0; na, ne = a.sum(), e.sum(); n[j] = na
        if na < LEAST or ne < LEAST or not _far(C, a) or not _far(C, e):
            continue
        o = O[:, j][a]; can[j] = True; M[j] = np.median(o); g = ((o >= LO) & (o <= HI)).sum(); en = (V[:, j] > 1).sum(); E[j] = LO <= M[j] <= HI and 2 * en >= ne and (o >= NEARER).sum() >= SHARE * na; S[j] = 2 * g - na + 2 * en - ne


in_row = lambda k, least: bool(len(k)) and max((len(v) for v in np.split(np.flatnonzero(k), np.flatnonzero(np.diff(np.flatnonzero(k)) > 1) + 1)), default=0) >= least  # noqa: E731


def pick(r, on=None, top=99.):
    """Steps 5 to 7 at one foot, by these of its photos (on), at heights up to top -> the edge or None, and at which heights both could be told"""
    O, V, Z, B, C = (r[k] if on is None else r[k][on] for k in ("O", "V", "Z", "B", "C")); m = len(HS); can, M, E, S, n = np.zeros(m, np.bool_), np.full(m, np.nan), np.zeros(m, np.bool_), np.zeros(m), np.zeros(m, np.int64)
    if len(O) >= LEAST:
        _pool(O, V, C, can, M, E, S, n)
    if top < 99:
        k = HS <= top; can &= k; E &= k
    f = np.flatnonzero(E); G = [g for g in np.split(f, np.flatnonzero(np.diff(f) > 1) + 1) if len(g) >= STEADY] if len(f) else []
    if not G:
        return None, can
    b = max(range(len(G)), key=lambda i: (S[G[i]].max(), -i)); g = G[b]; j = int(g[int(S[g].argmax())]); q = lambda g: (float(np.nanmedian(Z[:, g])), float(np.median(M[g])))  # noqa: E731
    v = V[:, j]; W, base = ((r[k] if on is None else r[k][on]) for k in ("W", "base")); s = (base - W[:, j])[np.isfinite(base) & np.isfinite(W[:, j])]; h, o = q(g)
    return dict(h=h, out=o, off=float(np.nanmedian(B[:, g])), n=int(n[j]), S=float(S[j]), on_plane=float(HS[g].mean()), more=[q(x) for i, x in enumerate(G) if i != b], back=float(np.median(s)) if len(s) >= LEAST else None, bare=not np.isin(v, (1, 3, 4)).any()), can


def rows(W, k, h):
    """Step 8: which feet are told: 3 in a row along one held wall, each within 9 in of the next. k: rows of W; h: by foot, nan none"""
    out = np.zeros(len(k), bool)
    for w in np.unique(W["wall"][k]):
        i = np.flatnonzero(W["wall"][k] == w); u = (W["Q"][k[i]] - W["Q"][k[i[0]]]) @ W["T"][k[i[0]]] / FT; o = np.argsort(u); i, u = i[o], u[o]; ok = np.isfinite(h[i]); a = 0
        while a < len(i):
            b = a
            while b + 1 < len(i) and ok[b] and ok[b + 1] and u[b + 1] - u[b] < 1.5 and abs(h[i[b + 1]] - h[i[b]]) < STEP:
                b += 1
            if ok[a] and b - a + 1 >= ROW:
                out[i[a:b + 1]] = True
            a = b + 1
    return out


def dealt(p, q):
    """Photo p with the distances of photo q, both upright, middle on middle; what p's picture does not hold stays out of it"""
    f, g = p["f"], np.zeros_like(p["f"]); a, k = min(f.shape[0], q.shape[0]), min(f.shape[1], q.shape[1]); i, j, u, v = (f.shape[0] - a) // 2, (q.shape[0] - a) // 2, (f.shape[1] - k) // 2, (q.shape[1] - k) // 2; g[i:i + a, u:u + k] = np.maximum(q[j:j + a, v:v + k], 0); return np.where(f < 0, -1, g).astype(np.float32)


def handed_on(G, walk, step=NEXT):
    """Each photo given the distances of the one so many further on in its walk (round again at the end) -> the cells, as Cells has them"""
    out = [None] * len(G)
    for w in np.unique(walk):
        i = np.flatnonzero(walk == w); i = i[np.argsort([G[a]["t"] for a in i], kind="stable")]; s = step % len(i) or 1
        for a, b in enumerate(i):
            out[b] = dealt(G[b], G[i[(a + s) % len(i)]]["f"] if len(i) > 1 else np.zeros((1, 1), np.float32)).ravel()
    return np.concatenate(out) if out else np.zeros(0, np.float32)


# ---------------------------------------------------------------- a run's own feet

def windows_in(V, dirs, jobs):
    """The laid photos with raw depth, the cells the yard labeller named WINDOW apart (the tools have them as building; here they say nothing) -> [photo], by photo its walk, in how many photos and by which walks any is named"""
    from multiprocessing.pool import ThreadPool
    kinds = {w: next((json.load(open(f)) for f in (os.path.join(d, "yard-kinds.json") for d in ds) if os.path.exists(f)), None) for w, ds in dirs.items()}; kinds = {w: k.get("kinds") if isinstance(k, dict) else k for w, k in kinds.items()}; at = [i for i, p in enumerate(V.G) if p.get("deep", True) and not p["smooth"]]

    def one(i):
        p, k = V.G[i], kinds.get(int(V.walk[i])); s = p["path"].rsplit(".", 1)[0] if p.get("path") else ""; g = EV.names_in(s, k, {"window": WINDOW}, None) if k and os.path.exists(f"{s}.yk") else None
        if g is None or not g.any():
            return p, False
        L = np.where(g[((np.arange(EE.NY) + .5) / EE.NY * g.shape[0]).astype(int)][:, ((np.arange(EE.NX) + .5) / EE.NX * g.shape[1]).astype(int)] == WINDOW, WINDOW, p["L"]).astype(np.uint8); q = EE.photo(p["C"], p["R"], p["lens"], p["w"], p["h"], np.zeros((EE.NY, EE.NX), np.float32), L); return dict(p, l=q["l"]), True
    with ThreadPool(max(1, jobs)) as T:
        R = T.map(one, at, 16)
    return [p for p, _ in R], V.walk[at], [int(V.walk[i]) for i, (_, y) in zip(at, R) if y]


def places_known(S):
    """Every edge that is known -> P, its slope, by what (0 measured by 6.84, 1 carried on, 2 by two walks' names), of which walk (-1: more), and whether it is of the run's own count"""
    F, C, B = S["F"], S["C"], S["FB"]; O = []
    for X, on, kind, walk, own in ((F, F["roof"] & F["laid"], 0, F["walk"], S["one"]), (C, S["c1"], 1, C["walk"], S["c1"]), *(((B, B["once"], 2, np.full(len(B["z"]), -1), B["once"]),) if B is not None and len(B["Q"]) else ())):
        i = np.flatnonzero(on); O.append((np.c_[X["Q"][i], X["z"][i]], np.asarray(X["slope"])[i], np.full(len(i), kind), np.asarray(walk)[i], np.asarray(own)[i]))
    return dict(zip(("P", "slope", "kind", "walk", "own"), (np.concatenate(v) for v in zip(*O))))


def above(W, k, P):
    """Which of these places stand over which feet of wall: eave_missed.py `over`, by place -> (feet, places)"""
    if not len(k) or not len(P):
        return np.zeros((len(k), len(P)), bool)
    q = P[None, :, :2] - W["Q"][k][:, None]; return (np.abs((q * W["T"][k][:, None]).sum(-1)) < .75 * FT) & (np.abs((q * W["N"][k][:, None]).sum(-1) - 1.55 * FT) < 2.05 * FT)


def on_plane(C, Q, N, low, off, h):
    """A place `off` ft out from the held wall and h ft up, seen from C -> how high it is seen on the held wall's own plane, ft: where it lies among the drawn rungs"""
    o = (C[:, :2] - Q) @ N / FT; z = (C[:, 2] - low) / FT; return np.where(o > off + .5, z + (h - z) * o / np.maximum(o - off, .5), np.nan)


def asked(W, k, Cs, walk, speaks, null, K=None, outs=()):
    """Every foot k of W asked of the photos -> by foot: what those that speak say, all of them together, each walk by itself, the bare face, another photo's distances, and with one walk left out (outs); and what the photos hold there"""
    sp = np.isin(walk, speaks); n = len(k); ways = ["told", "null", "bare", "all", *(("by", w) for w in np.unique(walk)), *(("out", w) for w in outs)]; R = {w: [None] * n for w in ways}; can = np.zeros((n, len(HS)), bool); could_bare, could_null = np.zeros(n, bool), np.zeros(n, bool); hold = []; top = (W["top"][k] - W["low"][k]) / FT
    for i, f in enumerate(k):
        w = W["Q"][f], W["T"][f], W["N"][f], W["low"][f]; r = Cs.at(*w); s = sp[r["ph"]]; v = walk[r["ph"]]; R["told"][i], can[i] = pick(r, s); R["all"][i] = pick(r)[0] if not s.all() else R["told"][i]
        if K is not None and np.isfinite(K[i]):
            R["bare"][i], c = pick(r, s, K[i] - BARE); could_bare[i] = in_row(c, COULD)
        if null is not None:
            R["null"][i], c = pick(null.at(*w, sp)); could_null[i] = in_row(c & (HS >= top[i] - 1) & (HS <= top[i] + 5), COULD)
        for x in ways[4:]:
            R[x][i] = pick(r, v == x[1] if x[0] == "by" else s & (v != x[1]))[0]
        j = (HS >= top[i] - 1) & (HS <= top[i] + 5); far = lambda m: max((int(c) if c < LEAST or _far(r["C"][s], m[:, q]) else 1 for q, c in enumerate(m.sum(0))), default=0)  # noqa: E731, B023
        hold.append(dict(depth=int((r["any"][s] > 0).sum()), wall=far(np.isfinite(r["W"][s][:, j])), band=far(np.isfinite(r["O"][s][:, j])), over=far(r["V"][s][:, j] > 0), base=float(np.median(b)) if len(b := r["base"][s][np.isfinite(r["base"][s])]) >= LEAST else np.nan, ph=r["ph"][s], nb=r["nb"][s], nt=r["nt"][s], nu=r["nu"][s]))
    could = np.array([in_row(can[i] & (HS >= top[i] - 1) & (HS <= top[i] + 5), COULD) for i in range(n)], bool); H = {w: np.array([b["h"] if b else np.nan for b in v]) for w, v in R.items()}; return dict(R=R, H=H, told={w: rows(W, k, h) for w, h in H.items()}, could=could, could_bare=could_bare, could_null=could_null, hold=hold)


# ---------------------------------------------------------------- the rule

def word_rows(r, bars):
    """6.89 (5), rows 1 to 6: no number of it moves. r: the numbers -> [(word, what it was read of)]; bars: rows 1 and 2's own, for one run or for three"""
    (g1, s1), (g2, s2) = bars; new = r["new"]; share = lambda a, b: a / b if b else 0.; by = lambda go, stop: "GO" if go else "STOP" if stop else "BETWEEN"; h = np.abs(r["high"]); a, b = np.percentile(h, (50, 80)) if len(h) else (np.nan, np.nan)  # noqa: E731
    return [(by(r["can"] >= g1, r["can"] < s1), f"{r['can']} of {r['stake']} ft at stake could be told"),
            (by(sum(new) >= g2 and (len(new) == 1 or sum(v >= 5 for v in new) >= 2), sum(new) < s2), f"{sum(new)} new ft told" + (f" ({', '.join(map(str, new))})" if len(new) > 1 else "") + f"; {r['by_line']} of them with a known line within 18 in out and 12 high"),
            ("NOT TOLD" if r["bare_can"] < 40 else by(share(r["bare"], r["bare_can"]) <= .05, share(r["bare"], r["bare_can"]) > .1), f"bare face, {r['bare']} ft told of {r['bare_can']} that could be"),
            ("NOT TOLD" if not r["told"] else by(share(r["null"], r["told"]) <= .1, share(r["null"], r["told"]) >= 1 / 3), f"distances of another photo {r['null']} ft, of {r['told']} told"),
            ("NOT TOLD" if r["level_can"] < 30 else by(share(r["level"], r["level_can"]) >= 1 / 3, share(r["level"], r["level_can"]) < .15), f"known level edges, {r['level']} ft told of {r['level_can']} that could be"),
            ("NOT TOLD" if len(h) < 20 or r["high_walls"] < 3 else by(a <= 9 and b <= 15, a > 15), f"off edges no depth of these photos made, {a:.0f} / {b:.0f} in high on {len(h)} ft, {r['high_walls']} walls" if len(h) else "no edge that no depth of these photos made")]


def word_of(R, seven=None):
    """The rows -> the word; without row 7 it can be no GO"""
    w = [v[0] for v in R] + ([seven] if seven else [])
    return "STOP" if "STOP" in w else "BETWEEN" if "BETWEEN" in w or w[2] != "GO" or seven == "NOT TOLD" else "GO" if seven else "WAITS FOR ROW 7"


def tell_rule(r, bars, lot, cut):
    """The rows read from the top; a STOP in the first ends the reading"""
    R = word_rows(r, bars); w = word_of(R); shut = R[0][0] == "STOP"; cut(f"THE RULE, {lot} (docs/TWIN-TUNING.md 6.89 (5)): {w}." + (" THE FIRST ROW STOPS, and that ends the reading; the other rows are printed and read for nothing." if shut else ""))
    for i, (v, s) in enumerate(R, 1):
        cut(f"   row {i}: {v if not shut or i == 1 else 'not read'} ({s}).")
    cut("   row 7: WAITS: the heights read by eye are not here; they are laid beside the stretches above on the core session's own machine. No STOP is acted on before all three runs are read."); return w, R


# ---------------------------------------------------------------- told

def judged(S, seen, lot, dirs, roof, jobs, cut, clock):
    """The whole of it, of a run's own state and eave_missed.py's feet -> the numbers of the rule, and by foot what is kept"""
    W, V = S["W"], S["V"]; k = seen["k"]; order = [w for w, _ in S["all_"]]; must = S["must"]; speaks = [w for w in order if must is None or w == must]; G, walk, win = windows_in(V, dirs, jobs); Cs = Cells(G); ids = S["ids"]; edge, stake = seen["edge"], seen["stake"]; low = W["low"][k]; n_ = lambda v: int(np.sum(v))  # noqa: E731
    cut(f"{clock()} PHOTOS WITH THE PHONE'S RAW DEPTH AND NAMES, laid: {len(G):,} of {len(V.G):,}; {n_(np.isin(walk, speaks)):,} of them make the word. WINDOWS NAMED in {len(win):,} of them; walks whose names have none: " + (", ".join(ids[w] for w in order if w not in set(win)) or "none of these") + ".")
    bare = {w: int((S["Es"][w, True][1] < 0).sum()) if (w, True) in S["Es"] else None for w in range(len(ids))}; cut("   NOT ASKED, though (3) step 2 asks for no names: laid photos with raw depth and NO NAMES: " + "; ".join(f"walk {w + 1} " + (f"{v:,}" if v is not None else "has under 4 laid with depth" + (", none laid with names" if w not in order else "")) for w, v in bare.items()) + (f". {n_([v or 0 for w, v in bare.items() if must is None or w == must]):,} of them would have made the word") + ". Walks none of whose photos has a place, and depth or names: " + (", ".join(S["void"]) or "none") + ".")
    K = places_known(S); on = above(W, k, K["P"]); z = (K["P"][:, 2][None] - low[:, None]) / FT; at = np.where(on, z, np.nan); has = on.any(1) & edge; lowest = np.where(has, np.nanmin(np.where(on.any(1)[:, None], at, 0.), 1) if on.shape[1] else np.nan, np.nan); outs = sorted({int(w) for w in np.unique(K["walk"][K["kind"] == 0]) if w in speaks and on[:, (K["kind"] == 0) & (K["walk"] == w)].any()})
    A = asked(W, k, Cs, walk, speaks, Cs.given(handed_on(G, walk)), lowest, outs); H, told, could, hold, R = A["H"], A["told"], A["could"], A["hold"], A["R"]; t = told["told"]; B = R["told"]; cut(f"{clock()} asked, at {len(HS)} heights, {len(k)} ft of building wall of {len(np.unique(W['wall'][k]))} walls.")
    # each foot once, and each place once
    P = np.array([np.r_[W["Q"][f] + W["N"][f] * b["off"] * FT, W["low"][f] + b["h"] * FT] if b else np.full(3, np.nan) for f, b in zip(k, B)]).reshape(-1, 3); new = t & ~edge; F = dict(Q=np.nan_to_num(P[:, :2]), z=np.nan_to_num(P[:, 2]), T=W["T"][k], N=W["N"][k], wall=W["wall"][k], word=np.ones(len(k), int)); once = EE.once(F, new); by_line = np.zeros(len(k), bool)
    for i in np.flatnonzero(once):
        q = K["P"][K["own"].astype(bool)] - P[i]; by_line[i] = ((np.abs(q[:, :2] @ W["T"][k[i]]) < .75 * FT) & (np.abs(q[:, :2] @ W["N"][k[i]]) < 1.5 * FT) & (np.abs(q[:, 2]) < FT)).any()
    lines = [("asked", np.ones(len(k), bool)), ("with an edge by 6.84, A or B", edge), ("at stake", stake), ("the rest", ~edge & ~stake)]; cut("FEET, by what is known of them, asked / could be told / told: " + "; ".join(f"{s} {n_(m)} / {n_(could & m)} / {n_(t & m)}" for s, m in lines) + f". Told where it could not be told by (3)'s own count (4 heights in a row by the wall's top): {n_(t & ~could)}.")
    cut(f"   NEW, no edge by 6.84, A or B: {n_(new)} ft of wall, {n_(once)} with each place counted once (two held walls before one another are told the same edge); by {n_(by_line)} of these a line that is known lies within 18 in out and 12 high all the same, though the count did not give it to that wall. Of the 6.88 feet still missed after one walk's names, {n_(stake & ~seen['hits'])}: could be told {n_(could & stake & ~seen['hits'])}, told {n_(t & stake & ~seen['hits'])}.")
    why = lambda m: (lambda c: ", ".join(f"{s} {v}" for s, v in zip(("no photo with depth", "under 4 photos with a wall under it", "with a band", "with something over it", "never at 4 heights in a row, or never both at one"), c)))([n_([m[i] and not could[i] and (0 if not h["depth"] else 1 if h["wall"] < LEAST else 2 if h["band"] < LEAST else 3 if h["over"] < LEAST else 4) == q for i, h in enumerate(hold)]) for q in range(5)])  # noqa: E731
    cut(f"WHY SILENT, ft that could not be told, by the first thing wanting (4 photos not all from within 3 ft, at the best height by the wall's top): at stake: {why(stake)}. All asked: {why(np.ones(len(k), bool))}.")
    # what the photos hold at the edge's band: at the known feet where the known edge is seen on the held plane, at the feet at stake where the names end
    turn = (seen["code"] == 7) & (seen["climb"] >= .5) & seen["own"][None]; ends = np.array([np.median(e[c]) / FT if c.any() else np.nan for e, c in zip(seen["ends"], turn)]); O = {}
    for s, m in (("at the known feet", has), ("at the feet at stake", stake)):
        ph, some, sh = [], [], []
        for i in np.flatnonzero(m):
            h = hold[i]; C = Cs.C[h["ph"]]
            if s == "at the known feet":
                q = int(np.nanargmin(at[i])); e = on_plane(C, W["Q"][k[i]], W["N"][k[i]], W["low"][k[i]], float((K["P"][q, :2] - W["Q"][k[i]]) @ W["N"][k[i]]) / FT, float(z[i, q]))
            else:
                e = np.full(len(C), ends[i])
            j = np.round((e - HS[0]) / .25); ok = np.isfinite(j) & (j >= 0) & (j < len(HS)); a = np.flatnonzero(ok); j = j[ok].astype(int); nb = h["nb"][a, j]; ph.append(int((h["nu"][a, j] >= BAND).sum())); some.append(int((nb > 0).sum())); sh += [h["nt"][a, j].sum() / nb.sum()] if nb.sum() else []
        O[s] = f"{s} ({n_(m)} ft) photos with 5 cells of depth in it {pct(ph)}, of {pct(some)} that have it in the picture; share of its cells with depth {pct(sh, k=100)}%"
    cut("THE EDGE'S BAND (from 1 ft under it to 3 in over it), 20 / 50 / 80% of the feet: " + "; ".join(O.values()) + ". (At stake: where the names end there, no better height being known.)")
    # of what is told
    band = lambda v, b, names: ", ".join(f"{s} {int(c)}" for s, c in zip(names, np.bincount(np.searchsorted(b, v, "right"), minlength=len(names))))  # noqa: E731
    for s, m in (("ALL TOLD", t), ("OF THEM NEW", new)):
        b = [B[i] for i in np.flatnonzero(m)]; back = [x["back"] for x in b]
        if b:
            cut(f"{s}, {len(b)} ft. By how far out: " + band([x["out"] for x in b], (1, 2), ("6 in to 1 ft", "1 to 2", "2 to 3.6")) + ". By height over the ground: " + band([x["h"] for x in b], (8, 12, 16), ("under 8 ft", "8 to 12", "12 to 16", "over 16")) + ". By photos with a band: " + band([x["n"] for x in b], (7, 13, 25), ("4 to 6", "7 to 12", "13 to 24", "over 24")) + f". A SECOND STRETCH OF HEIGHTS says edge too at {n_([len(x['more']) > 0 for x in b])} ft" + (f", {pct([x['more'][0][0] - x['h'] for x in b if x['more']], f='+.1f')} ft from the one taken" if any(x["more"] for x in b) else "") + f". A PART SET BACK {n_([v is not None and v >= BACK for v in back])} ft (not known at {n_([v is None for v in back])}); BY NAMES OF SKY AND PLANT ALONE {n_([x['bare'] for x in b])}.")
    # the rows
    level = np.zeros(len(k), bool) if not on.shape[1] else (on & (np.abs(K["slope"]) < LEVEL)[None] & K["own"].astype(bool)[None]).any(1) & edge; near = np.array([np.nanmin(np.abs(at[i] - H["told"][i])) if t[i] and on[i].any() else np.nan for i in range(len(k))]); high, walls, two = {}, {}, set()
    for i in np.flatnonzero(t):
        src = [m for q in (1, 2) if (m := on[i] & (K["kind"] == q)).any()]; v = [np.abs(at[i][m] - H["told"][i]).min() for m in src]
        for w in np.unique(K["walk"][on[i] & (K["kind"] == 0)]):
            m = on[i] & (K["kind"] == 0) & (K["walk"] == w); h = H["told"][i] if w not in speaks else H["out", w][i] if ("out", w) in told and told["out", w][i] else np.nan; v += [np.abs(at[i][m] - h).min()] if np.isfinite(h) else []; src += [m] if np.isfinite(h) else []
        if v:
            high[i] = float(np.median(v)) * 12; walls[i] = int(W["wall"][k[i]]); two |= {i} if any(np.ptp(at[i][m]) > STEP for m in src) else set()
    own = np.array([np.abs(at[i][m] - H["told"][i]).min() * 12 for i in np.flatnonzero(t) if (m := on[i] & (K["kind"] == 0) & K["own"].astype(bool)).any()]); r = dict(stake=n_(stake), can=n_(could & stake), new=[n_(once)], by_line=n_(by_line), bare=n_(told["bare"] & A["could_bare"]), bare_can=n_(A["could_bare"]), bare_all=n_(told["bare"]), told=n_(t), null=n_(told["null"]), null_can=n_(A["could_null"]), all_can=n_(could), level=n_(t & could & level), level_can=n_(could & level), high=[round(v, 2) for v in high.values()], high_one=[round(v, 2) for i, v in high.items() if i not in two], high_walls=len(set(walls.values())))
    cut(f"BARE FACE, heights to 3.5 ft under the lowest known edge over that foot: of {n_(has)} ft with one {r['bare_can']} could be told, and {r['bare']} of these are told an edge ({r['bare_all'] - r['bare']} ft more are told one where too few heights lie under it for a foot to be counted as one that could be: in no row). ANOTHER PHOTO'S DISTANCES (the 37th on in the walk): {r['null']} ft told beside the {r['told']}, {n_(told['null'] & ~edge)} beside the {n_(new)} new, {n_(told['null'] & stake)} beside the {n_(t & stake)} at stake. WITH THOSE DISTANCES {r['null_can']} ft could be told, with their own {r['all_can']}: where the first are far fewer, row 4 says little.")
    cut(f"KNOWN LEVEL EDGES (under 2 in 12): {n_(level)} ft, could be told {r['level_can']}, told {r['level']} (and {n_(t & ~could & level)} told that could not be by the count); within 1.5 ft of a known edge's height {n_(level & t & (near < 1.5))}, farther {n_(level & t & (near >= 1.5))}. THE HEIGHT off edges that no depth of these photos made (A's carried, two walks' names, 6.84's of a walk that is left out for it): {len(high)} ft over {r['high_walls']} walls, {pct(r['high'], (50, 80))} in (50 / 80%). APART, in no row: off 6.84's own lines, which come from the same depth, {len(own)} ft: {pct(own, (50, 80))} in.")
    cut(f"   OF THE FEET OF THAT HEIGHT {len(two)} had a choice, two places over 9 in apart in height by one and the same source (two storeys, a gable over an eave, a steep rake), and the nearest was taken, which flatters; without them {len(r['high_one'])} ft, {pct(r['high_one'], (50, 80))} in. In no row.")
    # the feet at stake, by stretch in eave_show.py's own numbers
    miss = np.flatnonzero(stake & ~seen["hits"]); f = k[miss]; M = SH.stretches(W["Q"][f], W["T"][f], W["N"][f]) if len(f) else []; shows = shown_in(S, seen, miss, M, SHOWN[lot]) if M else []; rung = np.full(len(k), np.nan); T_ = []
    cut(f"THE FEET AT STAKE BY STRETCH, {LOTS[lot]}, eave_show.py's numbers ({len(M)} stretches, {len(miss)} ft; of 3 ft and more each one). Height is over the ground, by the band's own cells; RUNGS is where that line is seen on the held wall's 5 ft rungs in the photos that were shown, foot by foot (*: that place is counted by another held wall):")
    for s, m in enumerate(M):
        i = miss[m]; C = V.C[shows[s]] if len(shows[s]) else np.zeros((0, 3))
        for a in i[t[i]]:
            b = B[a]; v = on_plane(C, W["Q"][k[a]], W["N"][k[a]], W["low"][k[a]], b["off"], b["h"]) if len(C) else np.zeros(0); rung[a] = np.median(v[np.isfinite(v)]) if np.isfinite(v).any() else np.nan
        q = i[t[i]]; b = [B[a] for a in q]; base = np.array([hold[a]["base"] for a in i]); base = base[np.isfinite(base)]; T_.append(dict(stretch=s + 1, ft=len(m), could=n_(could[i]), told=len(q), feet=i.tolist()))
        if len(m) >= 3 or len(q):
            cut(f"   stretch {s + 1}: {len(m)} ft; could be told {n_(could[i])}, told {len(q)}" + (f"; height {np.median([x['h'] for x in b]):.1f} ft ({min(x['h'] for x in b):.1f} to {max(x['h'] for x in b):.1f}), out {12 * np.median([x['out'] for x in b]):.0f} in, {np.median([x['n'] for x in b]):.0f} photos; RUNGS in {len(C)} shown: {' '.join(('-' if np.isnan(rung[a]) else f'{rung[a]:.1f}') + '*' * (not once[a]) for a in q)}" + (f"; a part set back {n_([x['back'] is not None and x['back'] >= BACK for x in b])}" if any((x["back"] or 0) >= BACK for x in b) else "") + (f"; by sky and plant names alone {n_([x['bare'] for x in b])}" if any(x["bare"] for x in b) else "") if b else "") + (f"; the wall's own cells stand {np.median(base):+.1f} ft off the held line" if len(base) else "") + ".")
    # other walks, and all together
    cut("EACH WALK BY ITSELF, ft told of all asked / of those told above, within 9 in of the height there / at stake: " + "; ".join(f"walk {w + 1} {n_(told['by', w])} / {n_(told['by', w] & t & (np.abs(np.nan_to_num(H['by', w], nan=99.) - np.nan_to_num(H['told'])) <= STEP))} / {n_(told['by', w] & stake)}" for w in np.unique(walk)) + ".")
    if must is not None:
        cut(f"ALL {len(np.unique(walk))} WALKS' PHOTOS TOGETHER, printed and in no row: {n_(told['all'])} ft told, {n_(told['all'] & ~edge)} of them with no edge by 6.84, A or B, {n_(told['all'] & stake)} at stake.")
    base = np.array([h["base"] for h in hold]); b = base[np.isfinite(base)]; cut(f"WHERE THE HELD WALLS STAND (6.89 (9) step 2; no word: it cannot tell a wall held wrong from an overhang, nor a deck's rail from siding): the wall's cells, 2 to 6.5 ft up, off the held line, foot by foot, out +: {pct(b, k=12, f='+.0f')} in (20 / 50 / 80%), {len(b)} of {len(k)} ft; at stake {pct(base[stake & np.isfinite(base)], k=12, f='+.0f')}.")
    if roof is not None:
        tell = lambda m: (lambda w: f"{len(w)} ft: " + ", ".join(f"{s} {n_(w == i)}" for i, s in enumerate(("on it", "over or under it", "beside it", "none by it"))))(WY.foot_word(np.concatenate([WY.across(roof, P[i][None], np.r_[W["N"][k[i]], 0.]) for i in np.flatnonzero(m)]))) if m.any() else "none"  # noqa: E731
        cut(f"THE LIDAR'S ROOF EDGE beside it, a loose check, its own 4 in and half-metre squares beside it, in no rule: ALL TOLD {tell(t)}; NEW {tell(new)}.")
    r4 = lambda v: None if v is None or not np.isfinite(v) else round(float(v), 3)  # noqa: E731
    return r, dict(stretches=T_, feet=[dict(wall=int(W["wall"][f]), at=[r4(v) for v in (*W["Q"][f], W["low"][f])], n=[r4(v) for v in W["N"][f]], top_ft=r4((W["top"][f] - W["low"][f]) / FT), edge=bool(edge[i]), stake=bool(stake[i]), could=bool(could[i]), told=bool(t[i]), new=bool(once[i]), null=bool(told["null"][i]), wall_off_ft=r4(hold[i]["base"]), rung_ft=r4(rung[i]), **({} if B[i] is None else dict(place=[r4(v) for v in P[i]], **{q: r4(B[i][q]) for q in ("h", "out", "off", "back")}, photos=B[i]["n"], sky_alone=bool(B[i]["bare"]), more=[[r4(v) for v in x] for x in B[i]["more"]]))) for i, f in enumerate(k)])


def shown_in(S, seen, miss, M, most):
    """Which photos eave_show.py drew for each stretch (its own steps, in its own order) -> by stretch their places in V; a stretch with none of its own: those of the others that show it"""
    W, V = S["W"], S["V"]; k = seen["k"][miss]; own = np.flatnonzero(seen["own"]); turn = (seen["code"][miss] == 7)[:, own]; climbs = turn & (seen["climb"][miss][:, own] >= .5); ends = np.where(turn, seen["ends"][miss][:, own], np.nan); end = np.array([np.median(e[c]) for e, c in zip(ends, climbs)]); C, Q, T, N, low = V.C[own], *(W[q][k] for q in ("Q", "T", "N", "low")); G0 = SH.looks(Q, N, low, end, C, V.R[own], V.l[own]); lies, foot = SH.told(V.G, Q, T, N, low, end, M); G, _ = SH.clearer(G0, lies, foot[:, own], turn, M); got = SH.picks(M, G, C, Q, most, W["wall"][k])
    return [own[[p for p, x in got if x == s] or [p for p, _ in got if (G0[m, p] > 0).any()]].astype(int) if got else np.zeros(0, int) for s, m in enumerate(M)]


# ---------------------------------------------------------------- the run

def run(out, made, walks, roofs=None, twin=None, stands=None, first=False, jobs=4, kept=None, say=say):
    t0 = time.time(); clock = lambda: f"[{time.time() - t0:4.0f} s]"; cut = lambda s: say(s if len(s) < 890 else s[:885] + " ..."); held, log, tmp = [], [], out + ".carry"; lot = "new" if stands else "first" if first else "lot"; of = os.path.basename(kept or "").replace("eave-carry-", "").replace(".json", ""); head = dict(v=1, tool="pooled", of=of, lot=lot, walks=[os.path.basename(os.path.normpath(w[0])).replace("raw-", "") for w in walks], commit=os.environ.get("GITHUB_SHA", "")[:12], day=time.strftime("%Y-%m-%d", time.gmtime()))  # noqa: E731

    def keep(**q):
        json.dump(dict(head, **q), open(out + ".part", "w"), default=lambda v: v.item()); os.replace(out + ".part", out)
    cut("HOW FAR OUT A THING STANDS, INSIDE ONE PHOTO, ADDED UP OVER THE PHOTOS (docs/TWIN-TUNING.md 6.89): eave_carry.py's search once more for the walls and what is known, eave_missed.py's feet at stake, then the photos' own depth at every height up every foot. Nothing they keep is changed.")
    try:
        w = EC.run(tmp, made, walks, roofs, twin, stands, first, jobs, log.append, tell=held.append)
        if not held:
            cut("VOID: that search had nothing to say, and it is no STOP. Its last words:"); [cut("   " + s) for s in log[-3:]]; keep(word="VOID"); return None
        S = held[0]; cut(f"{clock()} 6.85 again: A {w[0]}, B {w[1]}; {len(S['V'].C):,} photos with names of {len(S['all_'])} walks: " + ", ".join(f"{i + 1} is {n}" for i, n in enumerate(S["ids"])) + "."); same = WY.same_as(kept, tmp, cut)
    finally:
        if os.path.exists(tmp):
            os.remove(tmp)
    if not same:
        cut("THAT RUN'S EDGES DID NOT COME OUT AGAIN" + ("" if kept else " (NO KEPT FILE WAS GIVEN)") + ": NO WORD IS GIVEN, for these would not be that run's feet."); keep(word="NO WORD"); return None
    r1, _, seen = MS.part_1(S, log.append); deep = [p for p, v in zip(S["V"].G, S["V"].walk) if p.get("deep", True) and not p["smooth"] and S["must"] in (None, v)]      # (of the walks that make the word: another walk's depth is not theirs, and "it holds none" is no answer to row 1)
    if seen is None or not deep:
        cut("VOID: " + ("no building wall is held, or the walk asked by name has no laid photo with names" if seen is None else ("no laid photo with names of the walk asked by name" if stands else "no laid photo with names") + " holds the phone's raw depth") + ". Nothing is asked, and it is no STOP."); keep(word="VOID"); return None
    cut(f"{clock()} 6.88's feet again: {r1['held']} ft of building wall held, {r1['edge']} with an edge by 6.84, A or B, {r1['stake']} at stake, {r1['new']} new by one walk's names." + (f" THE WORD BELOW IS WALK {S['must'] + 1}'S, by its own photos alone." if stands else ""))
    r, by = judged(S, seen, lot, {w: (photos, raw) for w, (raw, photos, _) in enumerate(walks)}, EV.roof_at(*roofs) if roofs else None, jobs, cut, clock); say("--------------------------------------------------------------"); w, R = tell_rule(r, BARS["one"], LOTS[lot], cut); keep(word=w, rows=R, numbers=r, **by); cut(f"{clock()} done."); return w


def three(files, say=say):
    """The one word of 6.89 (5) for the kept runs together, but for row 7"""
    J = [json.load(open(f)) for f in files]; assert len(J) == 3 and all(j.get("v") == 1 and j.get("tool") == "pooled" for j in J), "three kept files of undersides missed= pooled=yes are asked for"; assert len({j["of"] for j in J}) == 3 and {j["lot"] for j in J} == set(LOTS), "the three are not the new walk's, the second lot's and the first's"; void = [j for j in J if "numbers" not in j]
    for j in J:
        say(f"  {j['of']}, {LOTS[j['lot']]}: {j['word']}" + ("." if "numbers" not in j else "; " + "; ".join(f"row {i} {w} ({s})" for i, (w, s) in enumerate(j["rows"], 1)) + "."))
    of = [(j.get("commit") or "not known", j.get("day") or "not known") for j in J]; say("  Made by commit / on day (UTC): " + "; ".join(f"{j['of']} {a} / {b}" for j, (a, b) in zip(J, of)) + ("." if len(set(of)) == 1 and "not known" not in of[0] else ". THAT IS NOT ONE COMMIT AND ONE DAY, or not known to be, as (5) wants them. Nothing is refused for it: see that nothing the search or this reads was changed between."))
    if void:
        say("THE THREE TOGETHER: NO WORD. " + ", ".join(j["of"] for j in void) + " gave none by itself: run it again."); return None
    N = [j["numbers"] for j in J]; r = {k: sum(n[k] for n in N) for k in N[0] if k not in ("new", "high", "high_one")} | {k: [v for n in N for v in n[k]] for k in ("new", "high", "high_one")}; say(f"  Row 6 without the {len(r['high']) - len(r['high_one'])} ft that had a choice of two heights, in no row: {pct(r['high_one'], (50, 80))} in on {len(r['high_one'])} ft. Row 4: {r['null_can']} ft could be told with another photo's distances, {r['all_can']} with their own."); return tell_rule(r, BARS["three"], "the three together", say)[0]


def main(a, say=say):
    import argparse
    if a[:1] == ["--selftest"]:
        import eave_pooled_yard
        return eave_pooled_yard.selftest(*a[1:], say=say)
    if a[:1] == ["three"]:
        if three(a[1:], say) is None:
            raise SystemExit(1)
        return None
    p = argparse.ArgumentParser(prog="eave_pooled.py", description="see the head of this file"); p.add_argument("run", choices=["run"]); p.add_argument("out"); p.add_argument("made"); p.add_argument("--walk", nargs=3, action="append", required=True); p.add_argument("--roofs", nargs=2); p.add_argument("--twin", nargs=2); p.add_argument("--stands"); p.add_argument("--first", action="store_true"); p.add_argument("--jobs", type=int, default=4); p.add_argument("--kept"); o = p.parse_args(a); SH.quietly(lambda: run(o.out, o.made, o.walk, o.roofs, o.twin, o.stands, o.first, o.jobs, o.kept, say), say)      # (a failure by its class and its lines: its words can hold a photo's name)


if __name__ == "__main__":
    main(sys.argv[1:])
