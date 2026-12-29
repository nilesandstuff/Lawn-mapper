#!/usr/bin/env python3
"""
THE ROOF EDGES THE WALKS LOOKED AT AND THE TOOL MISSED (core session, 2026-12-28; docs/TWIN-TUNING.md 6.88, whose rule is frozen: no number of it is a word here). The owner, 2026-12-28: "There were plenty of good looks at roof edges. Why can't the AR just find roof edges?"
  1, ONE WALK MAY SPEAK: over a wall the walks hold, a line by where the building's name ends in ONE walk's photos, borne by that walk's own depth points or its own measured edge beside it. A class of its own, weaker than two walks', in no other's count.
  2, A CARRIED LINE STOPS AT A CORNER: what 6.85 carried on past a peak, or past the place where an eave ends and a gable begins, is told apart. Nothing is dropped.
  3, THE DOUBT of a carried foot, in inches. Printed; it changes no class.

    python -I scan/tools/eave_missed.py run <out.json> <made map's folder> <eave_carry.py's own words> --kept <eave-carry-<run>.json>
        --show <folder> --most <1 to 40>: besides, the photos of the feet at stake that still have no edge, drawn there to be looked at (eave_show.py: PRIVATE); nothing else is changed by it
    python -I scan/tools/eave_missed.py three <eave-missed-<run>.json> <..> <..>      (6.88 (8)'s one word for the three together)
    python -I scan/tools/eave_missed.py --selftest [loud]
It runs eave_carry.py's search again with the kept run's own words, through its ear, and gives no word when that run's edges do not come out again. eave_carry.py and eave_edges.py are as they were.
Neither the lidar nor the twin makes, moves or drops an edge; no live step reads this. The log: counts, feet, inches, walks by number or id. The out file holds places and photo names: private, drawn by eave_look.py.
"""
import json
import math
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402
from numba import njit, prange  # noqa: E402

import eave_carry as EC  # noqa: E402
import eave_edges as EE  # noqa: E402
import eave_why as WY  # noqa: E402
import eaves as EV  # noqa: E402

FT, IN, W_, H_, FAR = EC.FT, EC.IN, EC.W_, EC.H_, EC.FAR
# 1 (6.88 (2)). A name's end is FOR a line within ON px and says nothing from there to HUSH; asked with looks from 1 in 2, and once more from 1 in 4
ON, HUSH, LOOKS = 11., 16., (.5, .25)
POINTS = dict(dep4=2., dep2=1., known=1., climb=1., stands=1., spells=.5, piece=.5, against=-1., low=-1., rim=-1.)
ENOUGH, FEW, LEFT, CUT = 2.5, 5, 4, 21.5       # points a line wants; ft of a line; ft left of one that lost some to a better; ft up, its middle, where the ceiling of 22 has cut it
SAID = dict(dep4="edge points of 4 photos or more", dep2="edge points of 2 or 3", known="a measured edge of its own by it", climb="looks of differing steepness", stands="6 stands", spells="two spells", piece="lines in the pictures", against="4 in 10 stands against", low="found only from 1 in 4", rim="at the rim")
# how a wall's photos are read for the witnesses: ft out of the wall, ft over the ground, slopes; px, in, what a foot costs, what one against costs (the first design's, 6.88 (2))
OS, WIDE, HS, SL, MAXE = np.arange(-1., 4.01, .5), np.arange(-8., 11.6, .5), np.arange(5.5, 24.01, .25), np.arange(-1.04, 1.041, .04), 3
PX, S0, COST, LAM = 7., 3., 1.2, .7
# 2 (6.88 (3)) and 3 (6.88 (4))
NEARBY, PASSES, SLACK, RAKE = 12., 1.5, 1., 1 / 6     # ft from the place to a foot of the other line; ft the two may pass by one another; ft past the place that still stand; over 2 in 12 is a rake
FLOOR, SPREAD, UNDER, GROUND = 2., math.sqrt(12), 8., 5 * FT      # in; "under another line": over so many in and twice the joint doubt; "near the ground"
say, pc = EE.say, EE.pc
med = lambda v: float(np.median(v)) if len(v) else float("nan")  # noqa: E731


# ---------------------------------------------------------------- 1. B's search, its numbers as arguments

@njit(cache=False)
def _word(C, R, l, L, X, t, n, B, wall, hush, steep):  # noqa: E741
    """eave_carry.py _word with its 8 px and its 1 in 2 as arguments, and a stretch beyond where a name's end says nothing -> 0 nothing to say, 1 against, over 2 the name ends here"""
    x, y, z = X[0] - C[0], X[1] - C[1], X[2] - C[2]; h = -(x * n[0] + y * n[1])
    if h < .6 * FT or z < steep * h or x * x + y * y + z * z > FAR * FAR:
        return 0.
    a, b, c = x * R[0, 0] + y * R[1, 0] + z * R[2, 0], x * R[0, 1] + y * R[1, 1] + z * R[2, 1], x * R[0, 2] + y * R[1, 2] + z * R[2, 2]
    if c < .3:
        return 0.
    u, v = a / c * l[0] + l[2], b / c * l[1] + l[3]
    if u < 3 or u > W_ - 3 or v < 16 or v > H_ - 16:
        return 0.
    a2, b2, c2 = a + .15 * (t[0] * R[0, 0] + t[1] * R[1, 0] + t[2] * R[2, 0]), b + .15 * (t[0] * R[0, 1] + t[1] * R[1, 1] + t[2] * R[2, 1]), c + .15 * (t[0] * R[0, 2] + t[1] * R[1, 2] + t[2] * R[2, 2])
    if c2 < .3:
        return 0.
    ex, ey = a2 / c2 * l[0] + l[2] - u, b2 / c2 * l[1] + l[3] - v; m = math.hypot(ex, ey)
    if m < .4:
        return 0.
    px, py = ey / m, -ex / m; a3, b3, c3 = a + .15 * R[2, 0], b + .15 * R[2, 1], c + .15 * R[2, 2]
    if px * (a3 / c3 * l[0] + l[2] - u) + py * (b3 / c3 * l[1] + l[3] - v) < 0:
        px, py = -px, -py
    EC._cells(L, u, v, px, py, B); o = EC._turn(B, 4)
    if o < 99:
        return 3 - abs(o) / 16 if abs(o) <= wall else 0. if abs(o) <= hush else 1.
    on = g = told = plant = 0
    for k in range(9, 28):
        on += B[k] == 1
    if on > 15:
        return 1. if z > .6 * h else 0.
    for k in range(8, 15):
        g += B[k] == 1; told += B[k] > 0; plant += B[k] == 2
    return 1. if g < 3 and told == 7 and plant < 4 else 0.


@njit(parallel=True, cache=False)
def _score(Q, W0, T, N, xs, C, R, l, L, dead, wall, hush, steep):  # noqa: E741
    """eave_carry.py _score, by this file's _word"""
    out = np.zeros(len(Q)); st = np.zeros((len(Q), len(xs)), np.bool_); n = np.array([N[0], N[1], 0.])
    for i in prange(len(Q)):
        o, h, sl = Q[i]; tn = math.sqrt(1 + sl * sl); t = np.array([T[0] / tn, T[1] / tn, sl / tn]); X = np.zeros(3); B = np.zeros(31, np.int8); run = 0
        for k in range(len(xs)):
            if dead[k]:
                continue
            X[0], X[1], X[2] = W0[0] + T[0] * xs[k] + N[0] * o, W0[1] + T[1] * xs[k] + N[1] * o, W0[2] + h + sl * xs[k]; s = far = fx = fy = 0.; m = ag = 0
            for p in range(len(C)):
                w = _word(C[p], R[p], l[p], L[p], X, t, n, B, wall, hush, steep)
                if w == 1:
                    ag += 1
                elif w > 1:
                    if m == 0:
                        fx, fy = C[p, 0], C[p, 1]
                    far = max(far, math.hypot(C[p, 0] - fx, C[p, 1] - fy)); m += 1; s += w - 2
            if m >= 4 and m >= ag and far > 3 * FT:
                st[i, k] = True; out[i] += min(s, 40.)
        for k in range(len(xs) + 1):
            if k < len(xs) and st[i, k]:
                run += 1
            else:
                if 0 < run < 3:
                    st[i, k - run:k] = False
                run = 0
        if not st[i].any():
            out[i] = 0
    return out, st


def wall_lines(V, W0, T, N, xs, wall=ON, hush=HUSH, steep=LOOKS[0], ways=3):
    """eave_carry.py wall_lines, step for step, by this file's _word: with 8, 8 and .5 its very lines (the self-test holds it to that) -> [((out, height at the wall's middle, slope), which feet)]"""
    HIGH = EC.HIGH; u = (V.C[:, :2] - W0[:2]) @ T; k = (u > xs.min() - 9) & (u < xs.max() + 9) & ((V.C[:, :2] - W0[:2]) @ N > 0); P = V.C[k], V.R[k], V.l[k], V.L[k]; dead = np.zeros(len(xs), bool); out = []; mid = xs.mean(); xs = xs - mid; W0 = np.r_[W0[:2] + T * mid, W0[2]]; ask = lambda Q: _score(Q, W0, T, N, xs, *P, dead, wall, hush, steep)  # noqa: E731
    for _ in range(ways if k.sum() >= 4 else 0):
        A, B, S = np.meshgrid(np.arange(0, 3.6, .7) * FT, np.arange(HIGH[0], HIGH[1], .5) * FT, np.arange(-1, 1.01, .125), indexing="ij"); Q = np.c_[A.ravel(), B.ravel(), S.ravel()]; s, st = ask(Q); j = int(s.argmax()); q, b, w = Q[j], s[j], st[j]
        for do, dh, ds in ((.35, .25, .06), (.2, .12, .03)):
            g = np.array([(q[0] + i * do * FT, q[1] + m * dh * FT, q[2] + e * ds) for i in (-2, -1, 0, 1, 2) for m in (-3, -2, -1, 0, 1, 2, 3) for e in (-2, -1, 0, 1, 2)]); g = g[(g[:, 0] >= -.15) & (g[:, 0] < 3.67 * FT) & (g[:, 1] >= HIGH[0] * FT) & (g[:, 1] <= HIGH[1] * FT) & (np.abs(g[:, 2]) <= 1)]; s, st = ask(g); j = int(s.argmax())
            if s[j] >= b:
                q, b, w = g[j], s[j], st[j]
        if w.sum() < 4:
            break
        dead |= w; out += [((q[0], q[1] - q[2] * mid, q[2]), w)] if w.sum() >= FEW else []
    return out


@njit(parallel=True, cache=False)
def _heard(C, R, l, L, X, t, n, wall, hush, steep):  # noqa: E741
    """Every photo's word on every one of these places"""
    O = np.zeros((len(C), len(X)))
    for p in prange(len(C)):
        B = np.zeros(31, np.int8)
        for j in range(len(X)):
            O[p, j] = _word(C[p], R[p], l[p], L[p], X[j], t, n, B, wall, hush, steep)
    return O


# ---------------------------------------------------------------- what one walk's photos have up one wall

@njit(cache=False, parallel=True)
def _ends(C, R, l, L, W0, T, N, xs, OS, E, G, lo, hi, FP, CL):  # noqa: E741
    """Every photo up every upright (foot k, OS[q] ft out): E the heights where building ends going up (ft over the ground, nan none), G the height from which building goes on to the picture's end (nan not so), lo..hi the heights the picture holds, FP ft of height a px there, CL the climb at each end"""
    for p in prange(len(C)):
        r = R[p]; B = np.zeros(900, np.int64); Z = np.zeros(900)
        for k in range(len(xs)):
            for q in range(len(OS)):
                x = W0[0] + T[0] * xs[k] + N[0] * OS[q] * FT - C[p, 0]; y = W0[1] + T[1] * xs[k] + N[1] * OS[q] * FT - C[p, 1]; h = -(x * N[0] + y * N[1]); f = math.hypot(x, y)
                if h < 2 * FT or f > 45 * FT or h < .25 * f:      # (from 2 ft and more outside, within 45 ft, no flatter along the wall than some 15 degrees)
                    continue
                m = 0; z = W0[2] + 4 * FT - C[p, 2]; top = W0[2] + 25 * FT - C[p, 2]
                while z < top and m < 900:
                    a, b, c = x * r[0, 0] + y * r[1, 0] + z * r[2, 0], x * r[0, 1] + y * r[1, 1] + z * r[2, 1], x * r[0, 2] + y * r[1, 2] + z * r[2, 2]
                    if c > .3:
                        u, v = a / c * l[p, 0] + l[p, 2], b / c * l[p, 1] + l[p, 3]
                        if 3 < u < 285 and 3 < v < 637:
                            B[m] = L[p, int(v / 640 * 128), int(u / 288 * 72)]; Z[m] = z; m += 1
                        elif m:
                            break
                    elif m:
                        break
                    z += 2 * max(c, 1.) / l[p, 1] * (1 + (z / f) ** 2) ** .5
                if m < 12:
                    continue
                lo[p, k, q] = (Z[4] + C[p, 2] - W0[2]) / FT; hi[p, k, q] = (Z[m - 6] + C[p, 2] - W0[2]) / FT; n = 0; FP[p, k, q] = math.hypot(f, 3 * FT) / l[p, 1] / FT * (1 + (3 * FT / f) ** 2) ** .5
                for t in range(4, m - 5):
                    if B[t] == 1 and B[t + 1] != 1 and n < 3:
                        g = w = 0
                        for j in range(t - 4, t + 1):
                            g += B[j] == 1
                        for j in range(t + 1, t + 6):
                            w += B[j] != 1 and B[j] > 0
                        if g >= 4 and w >= 4:
                            E[p, k, q, n] = ((Z[t] + Z[t + 1]) / 2 + C[p, 2] - W0[2]) / FT; CL[p, k, q, n] = Z[t] / f; n += 1
                g = 0
                for j in range(m - 8, m):
                    g += B[j] == 1
                if g >= 6:
                    G[p, k, q] = (Z[m - 6] + C[p, 2] - W0[2]) / FT


@njit(cache=False, parallel=True)
def _sees(C, R, l, W0, T, N, xs, OS):  # noqa: E741
    """Has a photo any upright of these in it by which something could be said? (The first design's planes, 8 ft behind the wall to 11 before it: whose photos these are is what makes the stands, and no more is taken from it)"""
    O = np.zeros(len(C), np.bool_)
    for p in prange(len(C)):
        r = R[p]
        for i in range(len(xs) * len(OS)):
            k, q = i // len(OS), i % len(OS); x = W0[0] + T[0] * xs[k] + N[0] * OS[q] * FT - C[p, 0]; y = W0[1] + T[1] * xs[k] + N[1] * OS[q] * FT - C[p, 1]; h = -(x * N[0] + y * N[1]); f = math.hypot(x, y)
            if h < 2 * FT or f > 45 * FT or h < .25 * f:
                continue
            m = 0; z = W0[2] + 4 * FT - C[p, 2]; top = W0[2] + 25 * FT - C[p, 2]
            while z < top and m < 12:
                a, b, c = x * r[0, 0] + y * r[1, 0] + z * r[2, 0], x * r[0, 1] + y * r[1, 1] + z * r[2, 1], x * r[0, 2] + y * r[1, 2] + z * r[2, 2]; on = c > .3 and 3 < a / c * l[p, 0] + l[p, 2] < 285 and 3 < b / c * l[p, 1] + l[p, 3] < 637
                if on:
                    m += 1
                elif m:
                    break
                z += 2 * max(c, 1.) / l[p, 1] * (1 + (z / f) ** 2) ** .5
            if m >= 12:
                O[p] = True; break
    return O


@njit(cache=False)
def _tab(E, G, lo, hi, FP, CL, stand, HS, low, V, A, ns, cz, fl):
    """Votes for an end at each height, by stand (each at most one voice, the mean of its photos' nearness), and stands against: their photos see that height and have no end by it. V, A: (feet, planes, heights)"""
    P, K, O, M = E.shape; nh = len(HS); kv = np.zeros((ns, nh)); ka = np.zeros((ns, nh)); kn = np.zeros((ns, nh))
    for k in range(K):
        for q in range(O):
            kv[:] = 0; ka[:] = 0; kn[:] = 0
            for p in range(P):
                if np.isnan(lo[p, k, q]):
                    continue
                s = math.sqrt((S0 / 12) ** 2 + (PX * FP[p, k, q]) ** 2); g = stand[p]
                for h in range(nh):
                    if HS[h] < lo[p, k, q] or HS[h] > hi[p, k, q]:
                        continue
                    b = 0.; cl = (HS[h] - cz[p]) / fl[p, k, q]; past = not np.isnan(G[p, k, q])
                    if cl < low:
                        continue
                    for m in range(M):
                        e = E[p, k, q, m]; past |= not np.isnan(e) and e > HS[h]
                        if not np.isnan(e) and CL[p, k, q, m] >= low:
                            b = max(b, 1 - ((e - HS[h]) / (2.2 * s)) ** 2)
                    if b <= 0 and past and cl < .6:      # (building goes on over it in a look from low down: its own roof, or a higher one: silent)
                        continue
                    kn[g, h] += 1; kv[g, h] += b
                    if b <= 0:
                        ka[g, h] += 1
            for g in range(ns):
                for h in range(nh):
                    if kn[g, h] > 0:
                        V[k, q, h] += kv[g, h] / kn[g, h]; A[k, q, h] += ka[g, h] / kn[g, h]


@njit(cache=False)
def _best(V, A, on, xs, HS, SL, hmin, hmax):
    """How much the best line of each plane is worth: feet worth min(votes, 6) - LAM against - COST, the best stretch of them, a foot that is not the line's own -3"""
    K, O, nh = V.shape; dh = HS[1] - HS[0]; out = np.zeros(O)
    for q in range(O):
        for i in range(nh):
            for s in range(len(SL)):
                best = cur = 0.; n = bn = 0
                for k in range(K):
                    h = HS[i] + SL[s] * xs[k] / FT; j = int(round((h - HS[0]) / dh))
                    v = -3. if not on[k] or j < 0 or j >= nh or h < hmin or h > hmax else min(V[k, q, j], 6.) - LAM * A[k, q, j] - COST
                    if cur <= 0:
                        cur = 0.; n = 0
                    cur += v; n += v > 0
                    if cur > best:
                        best = cur; bn = n
                if bn >= 1 and best > out[q]:
                    out[q] = best
    return out


def stands_of(C, t):
    """Photos to stands: along the walk, a new one after 3 ft or 8 s"""
    o = np.argsort(t); g = np.zeros(len(t), int); n = 0; c0, t0 = C[o[0]], t[o[0]]
    for i in o[1:]:
        if np.linalg.norm(C[i, :2] - c0[:2]) > 3 * FT or t[i] - t0 > 8:
            n += 1; c0, t0 = C[i], t[i]
        g[i] = n
    return g


class Seen:
    """What one walk's photos have up one wall: at its feet xs along T, by how far out (OS)"""

    def __init__(s, V, t, W0, T, N, xs):
        u = (V.C[:, :2] - W0[:2]) @ T; n = (V.C[:, :2] - W0[:2]) @ N; k = np.flatnonzero((u > xs.min() - 12) & (u < xs.max() + 12) & (n > -6 * FT) & (n < 45 * FT)); mid = xs.mean(); s.x = xs - mid; s.T, s.N = np.asarray(T, float), np.asarray(N, float); s.W = np.r_[W0[:2] + T * mid, W0[2]]; k = k[_sees(V.C[k], V.R[k], V.l[k], s.W, s.T, s.N, s.x, WIDE)] if len(k) else k; q = (len(k), len(xs), len(OS)); s.E, s.CL = np.full((*q, MAXE), np.nan), np.full((*q, MAXE), np.nan); s.G, s.lo, s.hi, s.F = (np.full(q, np.nan) for _ in "abcd")
        if len(k):
            _ends(V.C[k], V.R[k], V.l[k], V.L[k], s.W, s.T, s.N, s.x, OS, s.E, s.G, s.lo, s.hi, s.F, s.CL)
        s.k = k; s.C, s.t = V.C[k], t[k]; s.cz = (s.C[:, 2] - s.W[2]) / FT; q_ = s.W[:2] + s.T * s.x[:, None, None] + s.N * (OS * FT)[None, :, None]; s.fl = np.linalg.norm(q_[None] - s.C[:, None, None, :2], axis=-1) / FT; s.st = stands_of(s.C, s.t) if len(k) else np.zeros(0, int)

    def tab(s, low):
        q = (len(s.x), len(OS), len(HS)); V, A = np.zeros(q), np.zeros(q)
        if len(s.k):
            _tab(s.E, s.G, s.lo, s.hi, s.F, s.CL, s.st, HS, low, V, A, s.st.max() + 1, s.cz, s.fl)
        return V, A


def pieces(V, P, ph, off=0.):
    """In these photos, has a piece of picture line its place along the line P (moved up by so many ft)? -> the share of them"""
    X = P + np.array([0, 0, off * FT]); hit = []
    for p in ph:
        r = (X - V.C[p]) @ V.R[p]; z = r[:, 2]; k = z > .3; u = r[:, 0] / np.maximum(z, .01) * V.l[p, 0] + V.l[p, 2]; v = r[:, 1] / np.maximum(z, .01) * V.l[p, 1] + V.l[p, 3]; k &= (u > 0) & (u < W_) & (v > 0) & (v < H_); i = np.flatnonzero(k)
        if len(i) < 2:
            continue
        a, b = np.array([u[i[0]], v[i[0]]]), np.array([u[i[-1]], v[i[-1]]]); m = np.linalg.norm(b - a)
        if m < 16:
            continue
        s = V.S[p]
        if not len(s):
            hit.append(0); continue
        t = (b - a) / m; n = np.array([-t[1], t[0]]); A, B = s[:, :2], s[:, 2:]; w = B - A; par = np.abs((w / np.linalg.norm(w, axis=1)[:, None]) @ t) > math.cos(math.radians(4)); lo, hi = np.minimum((A - a) @ t, (B - a) @ t), np.maximum((A - a) @ t, (B - a) @ t); hit.append((par & (np.minimum(hi, m) - np.maximum(lo, 0) > max(8, .2 * m)) & (np.abs(((A + B) / 2 - a) @ n) < 11)).any())
    return float(np.mean(hit)) if hit else 0.


def crossing(x, y):
    """Two lines -> how near they pass (ft), and how far along each (ft from its a)"""
    c = x["d"] @ y["d"]; w = x["a"] - y["a"]; s = (c * (y["d"] @ w) - x["d"] @ w) / (1 - c * c + 1e-9); t = y["d"] @ w + c * s; return np.linalg.norm(x["a"] + s * x["d"] - y["a"] - t * y["d"]) / FT, s / FT, t / FT


def leaned_on(P, d, e, mine):
    """6.88 (2) 3, what a line P (its feet, first to last) with the way d leans on, both of the walk's own: in how many photos edge points (e) lie within a foot of it; whether a measured edge (mine) lies in line with it, meets it at a corner, stands level at its height"""
    L = np.linalg.norm(P[-1] - P[0]); u = (e[:, EE.X_] - P[0]) @ d; near = (np.linalg.norm(e[:, EE.X_] - P[0] - u[:, None] * d, axis=1) < FT) & (u > -.5 * FT) & (u < L + .5 * FT); r = dict(dp=len(np.unique(e[near, EE.P_])), inl=False, cor=False, lev=False)
    for y in mine:
        q = np.array([y["a"] + (z + .5) * FT * y["d"] for z in (y["feet"][0], y["feet"][-1])]) - P[0]; c = y["d"] @ d; r["inl"] |= bool(abs(c) > .985 and np.linalg.norm(q - (q @ d)[:, None] * d, axis=1).min() < FT)
        if abs(c) < .94:
            g, s, _ = crossing(dict(a=P[0], d=d), y); r["cor"] |= bool(g < 1.2 and min(abs(s), abs(s - L / FT)) < 4)
        r["lev"] |= bool(abs(d[2]) / np.hypot(*d[:2]) < .1 and abs(y["d"][2]) < .1 and abs(np.median(P[:, 2]) - y["P"][:, 2].mean()) < .5 * FT)
    return r


def asked(V, e, mine, walls, off=0):
    """Every line one walk's names show over the walls, these moved out by so many ft, with what each witness says of it -> [dict]"""
    t = np.array([p["t"] for p in V.G], float); O = []
    for wi, (W0, T, N, xs) in enumerate(walls):
        w0 = np.r_[W0[:2] + N * off * FT, W0[2]]; S = Seen(V, t, w0, T, N, xs)
        if len(S.k) < 4:
            continue
        mid = xs.mean(); n3 = np.r_[N, 0.]
        for low in LOOKS:
            tab = None
            for (o_, h_, sl), on in wall_lines(V, w0, T, N, xs, steep=low):
                tab = tab or S.tab(low); Va, Aa = tab; f = np.flatnonzero(on); xf = S.x[f] / FT; o, h = o_ / FT, (h_ + sl * mid) / FT; q = int(np.abs(OS - o).argmin()); j = np.clip(np.round((h + sl * xf - HS[0]) / .25).astype(int), 0, len(HS) - 1); v, a = Va[f, q, j].sum(), Aa[f, q, j].sum(); near = slice(max(0, q - 1), q + 2)
                d_ = S.E[:, f, q] - (h + sl * xf)[None, :, None]; tol = 2.2 * np.sqrt((S0 / 12) ** 2 + (PX * S.F[:, f, q]) ** 2)[..., None]; hit = (np.abs(np.nan_to_num(d_, nan=99)) < np.nan_to_num(tol)) & (np.nan_to_num(S.CL[:, f, q]) >= low); ph = np.flatnonzero(hit.any(-1).sum(1) >= min(3, len(f) / 2)); cl = np.where(hit, S.CL[:, f, q], np.nan); climbs = np.array([np.nanmedian(cl[p]) for p in ph]) if len(ph) else np.zeros(1)
                P = np.c_[S.W[:2] + T * S.x[f][:, None] + N * o * FT, S.W[2] + (h + sl * xf) * FT]; d = np.r_[T, sl] / math.hypot(1, sl); k = S.k[ph]; votes = EC.past_by(V, P, d, n3, tol=EC.WALL, climb=low).sum(0)
                O.append(dict(wall=wi, low=low, o=o, h=h, sl=sl, foot=f, P=P, d=d, T=T, N=N, ft=len(f), worth=float(_best(np.ascontiguousarray(Va[:, near]), np.ascontiguousarray(Aa[:, near]), on, S.x, HS, SL, 5.5, 24.).max()), against=a / max(1e-9, v + a), stands=len(np.unique(S.st[ph])), photos=len(ph), spells=1 + int((np.diff(np.sort(S.t[ph])) > 10).sum()) if len(ph) else 0, climb=float(np.ptp(np.percentile(climbs, (10, 90)))), piece=pieces(V, P, k) - float(np.mean([pieces(V, P, k, z) for z in (-2, -1.4, 1.4, 2)])) if len(k) else 0., past=EE.most_of(np.repeat(np.arange(8), votes)), **leaned_on(P, d, e, mine)))
    return O


def witness(r):
    return dict(dep4=r["dp"] >= 4, dep2=2 <= r["dp"] < 4, known=r["inl"] or r["cor"] or r["lev"], climb=r["climb"] >= .2, stands=r["stands"] >= 6, spells=r["spells"] >= 2, piece=r["piece"] >= .3 and r["photos"] >= 4, against=r["against"] >= .4, low=r["low"] < .5, rim=r["o"] < -.3 or r["o"] > 3.55)


def points(r):
    q = witness(r); return sum(v for k, v in POINTS.items() if q[k])


leans = lambda r: r["dp"] >= 2 or r["inl"] or r["cor"] or r["lev"]  # noqa: E731
key = lambda r: points(r) * 100 + r["worth"]  # noqa: E731
apart = lambda r: r["past"] == 6 or r["h"] >= CUT  # noqa: E731


def put_down(R, first=None):
    """6.88 (2) 3 to 6: of one walk's lines those with something to lean on and enough points; one edge a foot of wall, the most points first; each foot once -> [(line, which of its feet)]"""
    X, used = [], {}
    for r in sorted((r for r in R if r["ft"] >= FEW and not apart(r) and leans(r) and points(r) >= ENOUGH), key=lambda r: -key(r)):
        u = np.round((r["P"][:, :2] @ r["T"]) / FT).astype(int); had = used.setdefault(r["wall"], set()); k = np.array([v not in had for v in u])
        if k.sum() >= LEFT:
            had |= set(u[k]); X.append((r, k))
    if not X:
        return []
    n = [int(k.sum()) for _, k in X]; P = np.concatenate([r["P"][k] for r, k in X]); F = dict(Q=P[:, :2], z=P[:, 2], T=np.repeat([r["T"] for r, _ in X], n, 0), N=np.repeat([r["N"] for r, _ in X], n, 0), wall=np.repeat(np.arange(len(X)), n), word=np.ones(len(P), int)); on = np.split(EE.once(F, np.ones(len(P), bool)), np.cumsum(n)[:-1]); O = []
    for (r, k), q in zip(X, on):
        m = np.zeros(len(k), bool); m[np.flatnonzero(k)] = q; O += [(r, m)] if m.any() else []
    return O


feet_of = lambda D: int(sum(m.sum() for _, m in D))  # noqa: E731
places = lambda D: np.concatenate([r["P"][m] for r, m in D]) if D else np.zeros((0, 3))  # noqa: E731


def over(W, k, P):
    """Which of these feet of wall have one of the places over them (eave_carry.py's own test, the very words of its THE WHOLE)"""
    if not len(k) or not len(P):
        return np.zeros(len(k), bool)
    q = P[None, :, :2] - W["Q"][k][:, None]; return ((np.abs((q * W["T"][k][:, None]).sum(-1)) < .75 * FT) & (np.abs((q * W["N"][k][:, None]).sum(-1) - 1.55 * FT) < 2.05 * FT)).any(1)


def off_others(P, n, L):
    """Places against measured lines within 3 ft, each place once -> which, and how far off out and high (m), the middle of the lines by it"""
    by = {}
    for i, o, h in EC.off_lines(P, n, L):
        by.setdefault(i, []).append((abs(o), abs(h)))
    return {i: tuple(np.median(v, 0)) for i, v in by.items()}


def four(v):
    """-> in: out 50, 80%, high 50, 80%; None"""
    return EC.four(v)


show = lambda v: f"{v[0]:.1f} / {v[1]:.1f} in out, {v[2]:.1f} / {v[3]:.1f} high (50 / 80%)" if v else "none"  # noqa: E731


def scatter(V, L):
    """Along measured lines, what the photos that climb 1 in 2 have at the known feet -> (the walk's own, the others'): how many looks, how far off the name ends (px, outward +), building goes on, a plant or nothing clear, nothing of a building"""
    O = [dict(n=0, off=[], on=0, dim=0, none=0) for _ in range(2)]
    for w, x in L:
        c, o, _, _ = V.see(x["P"], x["d"], x["n"]); v = x["P"][None] - V.C[:, None]; k = (c > 0) & (v[..., 2] >= EC.STEEP * -(v @ x["n"]))
        for q, m in zip(O, (V.walk == w, V.walk != w)):
            g = k & m[:, None]; q["n"] += int(g.sum()); q["off"] += o[g & (c == EC.TURN)].tolist(); q["on"] += int((g & (c == EC.GOES)).sum()); q["dim"] += int((g & ((c == EC.HID) | (c == EC.SIL))).sum()); q["none"] += int((g & (c == EC.NONE)).sum())
    return O


def part_1(S, cut):
    """ONE WALK MAY SPEAK -> its numbers, and what each walk put down"""
    W, V, Vs, walls, must, ids = S["W"], S["V"], S["Vs"], S["walls"], S["must"], S["ids"]; order = [w for w, _ in S["all_"]]; k = np.flatnonzero(S["asked"]); r = dict(held=len(k), edge=0, good=0, stake=0, can=0, put=0, new=0, new_stake=0, out=0, inn=0, moved=0., vs_ft=0, vs_walls=0, vs=None, twin=None, spoke=must is None or must in order); mine = {w: [x for v, x in S["others"] if v == w] for w in order}; E = {w: (lambda e: e[e[:, EE.UND] <= 1])(S["Es"][w, True][0]) if (w, True) in S["Es"] else np.zeros((0, EE.K_)) for w in order}; speaks = [w for w in order if must is None or w == must]
    if not len(k) or not walls or not speaks:
        cut("1. NOTHING TO ASK: " + ("no building wall is held." if not len(k) else "the walk asked by name has no laid photo with names." if not speaks else "no piece of wall is 3 ft long.")); return r, {}, None
    code, name, climb, ends = np.zeros((len(k), len(V.C)), np.int8), np.zeros((len(k), len(V.C)), np.int8), np.zeros((len(k), len(V.C))), np.zeros((len(k), len(V.C))); WY._looks(W["Q"][k], W["N"][k], W["low"][k], V.C, V.R, V.l, V.L, code, name, climb, ends)
    turn, up, own = code == 7, climb >= EC.STEEP, np.isin(V.walk, speaks); g_all = np.array([WY.enough(turn[i] & up[i] & own, V.C) for i in range(len(k))]); g_low = np.array([WY.enough(turn[i] & own, V.C) for i in range(len(k))]) & ~g_all; good = np.array([[WY.enough(turn[i] & up[i] & (V.walk == w), V.C) for w in order] for i in range(len(k))]).reshape(len(k), len(order)); sp = np.array([w in speaks for w in order]); edge = np.asarray(S["o0"] | S["oA"] | S["oB"], bool); stake = ~edge & (good & sp).any(1); r.update(edge=int(edge.sum()), good=int((~edge & g_all).sum()), stake=int(stake.sum()))
    L0 = [(w, x) for w, x in S["others"] if w in speaks]; sc = scatter(V, L0); one_ = lambda q: "no look" if not q["n"] else (lambda a: f"{q['n']:,} looks; the name ends within 8 px at {pc((a <= 8).sum(), q['n'])}, 11 at {pc((a <= 11).sum(), q['n'])}, 16 at {pc((a <= 16).sum(), q['n'])}, farther off at {pc((a > 16).sum(), q['n'])}; building goes on over it {pc(q['on'], q['n'])}, a plant or nothing clear {pc(q['dim'], q['n'])}, no building {pc(q['none'], q['n'])}; its middle {np.median(q['off']) if q['off'] else float('nan'):+.0f} px")(np.abs(q["off"]))  # noqa: E731
    cut("IS THERE ANYTHING TO ASK? THE NAMES' ENDS ALONG 6.84'S OWN LINES, looks that climb 1 in 2, at the known feet. The walk's own: " + one_(sc[0]) + "."); cut("   Other walks': " + one_(sc[1]) + ". (Made-up yards: 31, 43, 53%, 8% farther; 15, 15, 9%. The middle, outward +, proves nothing: 6.88 (1).)")
    R = {(w, off): asked(V_, E[w], mine[w], walls, off) for w, V_ in zip(order, Vs) for off in ((0, 6, -6) if w in speaks else (0,))}; D = {q: put_down(v) for q, v in R.items()}
    # the best line there, at the feet at stake
    Z = {w: [(q, over(W, k, q["P"])) for q in R[w, 0] if q["ft"] >= FEW and not apart(q)] for w in speaks}; best = {}      # (a deck's foot, or a line cut by the ceiling, is none that could be put down)
    for i in np.flatnonzero(stake):
        c = [q for w in speaks if good[i, order.index(w)] for q, on in Z[w] if on[i]]
        if c:
            best[i] = max(c, key=key)
    n = lambda f: sum(bool(f(q)) for q in best.values()); r["can"] = n(leans); cut(f"HELD WALL {len(k)} ft, {r['edge']} with an edge by 6.84, A or B; of the rest {r['good']} with four good looks {'of the walk that speaks' if must is not None else 'of any walks'}, {r['stake']} with four of one walk's own: these are AT STAKE. By the best line of names there ({len(best)} ft have any): edge points of 2 photos {n(lambda q: q['dp'] >= 2)}, of 4 {n(lambda q: q['dp'] >= 4)}; a measured edge of its own {n(lambda q: q['inl'] or q['cor'] or q['lev'])} (in line {n(lambda q: q['inl'])}, a corner {n(lambda q: q['cor'])}, level with it {n(lambda q: q['lev'])}); 6 stands {n(lambda q: q['stands'] >= 6)}, two spells {n(lambda q: q['spells'] >= 2)}. SO {r['can']} FT COULD BE ASKED (points or an edge)" + (": UNDER 15, and step 3 has nothing to ask." if r["can"] < 15 else "."))
    X = [(w, q, m) for w in speaks for q, m in D[w, 0]]; hits = np.zeros(len(k), bool); vs, wl = [], set(); r["put"] = sum(int(m.sum()) for *_, m in X); r["out"], r["inn"] = (sum(feet_of(D[w, o]) for w in speaks) for o in (6, -6)); r["moved"] = (r["out"] + r["inn"]) / 2; deck = sum(q["past"] == 6 and q["ft"] >= FEW for w in speaks for q in R[w, 0]); high = sum(q["h"] >= CUT and q["ft"] >= FEW for w in speaks for q in R[w, 0])
    by_new = 0
    for w, q, m in X:
        o = over(W, k, q["P"][m]); hits |= o; q["new"] = int((o & ~edge).sum()); f = off_others(q["P"][m], np.r_[q["N"], 0.], [x for v, x in S["others"] if v != w]); vs += list(f.values()); wl |= {q["wall"]} if f else set(); q["vs"] = four(list(f.values())); q["vs_ft"] = len(f); by_new += sum(bool(over(W, k[~edge], q["P"][m][i][None]).any()) for i in f)
    r.update(new=int((hits & ~edge).sum()), new_stake=int((hits & stake).sum()), vs_ft=len(vs), vs_walls=len(wl), vs=four(vs)); cut(f"PUT DOWN by one walk's names: {r['put']} ft in {len(X)} lines, each foot once a walk; {r['new']} FT OF HELD WALL WITH NO EDGE BY 6.84, A OR B HAVE ONE BY THIS ({r['new_stake']} of them at stake). Left out: {deck} lines at a deck's or a pergola's foot, {high} cut by the ceiling. THE WHOLE again: of {len(k)} ft held, an edge by 6.84 {int(S['o0'].sum())}, with A {int((S['o0'] | S['oA']).sum())}, with B {r['edge']}, with one walk's {int((edge | hits).sum())}.")
    pt = {}
    for _, q, m in X:
        v = pt.setdefault(points(q), [0, 0]); v[0] += 1; v[1] += int(m.sum())
    wt = {a: sum(int(m.sum()) for _, q, m in X if witness(q)[a]) for a in POINTS}; cut("   BY POINTS, lines / ft: " + ("; ".join(f"{a:g}: {b} / {c}" for a, (b, c) in sorted(pt.items())) or "none") + ". BY WITNESS, ft: " + ", ".join(f"{SAID[a]} {v}" for a, v in wt.items()) + ".")
    for i, (w, q, m) in enumerate(X[:40]):
        z = witness(q); cut(f"   line {i + 1}, of walk {w + 1}: {int(m.sum())} ft, {q['new']} of wall with no other edge; {q['h']:.1f} ft up at the wall's middle, {q['o']:.1f} out, rising {12 * abs(q['sl']):.1f} in 12; {points(q):g} points: {', '.join(SAID[a] for a in POINTS if z[a])}; {q['photos']} photos from {q['stands']} stands; past it {EE.NAMES[q['past']]}" + (f"; off other walks' measured lines at {q['vs_ft']} ft: {show(q['vs'])}" if q["vs"] else "") + ".")
    if len(X) > 40:
        cut(f"   and {len(X) - 40} lines more, {sum(int(m.sum()) for *_, m in X[40:])} ft, in the kept file.")
    # other walks that looked there: how many of their photos are for the line and how many against
    fo = ag = ft = 0; bare = [0, 0, 0]
    for w, q, m in X:
        P = q["P"][m]; own_ = [np.flatnonzero(over(W, k, p[None])) for p in P]
        for j, v in enumerate(order):
            s = [i for i, o in enumerate(own_) if len(o) and good[o, j].any()] if v != w else []
            if s:
                h = _heard(Vs[j].C, Vs[j].R, Vs[j].l, Vs[j].L, P[s], q["d"], np.r_[q["N"], 0.], ON, HUSH, EC.STEEP); fo += int((h > 1).sum()); ag += int((h == 1).sum()); ft += len(s); g = np.array([(~edge[own_[i]]).any() for i in s]); bare = [a + b for a, b in zip(bare, (int((h[:, g] > 1).sum()), int((h[:, g] == 1).sum()), int(g.sum())))]
    cut(f"   WHERE ANOTHER WALK HAS FOUR GOOD LOOKS, {ft} ft (each walk's counted): {fo / max(1, ft):.1f} of its photos a foot are for the line, {ag / max(1, ft):.1f} against.")
    # what is new, by itself: no bar asks it apart (6.88 CHECKED AND MENDED)
    r["new_out"], r["new_inn"] = (int((over(W, k, np.concatenate([q["P"][m] - np.r_[q["N"], 0.] * o * FT for w in speaks for q, m in D[w, o]] or [np.zeros((0, 3))])) & ~edge).sum()) for o in (6, -6)); r["new_vs"] = by_new; cut(f"   OF THE {r['new']} NEW FT ALONE, in no bar: over the same walls moved 6 ft out {r['new_out']} ft with no other edge would have one, 6 ft in {r['new_inn']}, the mean {(r['new_out'] + r['new_inn']) / 2:.1f} ({pc((r['new_out'] + r['new_inn']) / 2, r['new'])}); where another walk has four good looks, {bare[2]} ft of them, {bare[0] / max(1, bare[2]):.1f} of its photos a foot are for the line, {bare[1] / max(1, bare[2]):.1f} against; another walk's measured line lies within 3 ft of {by_new}" + ("" if must is not None else " (where one lies over the wall the foot has an edge already and is not new: SO THE PLACE BAR SAYS NOTHING OF THE NEW FEET)") + ".")

    # the nulls
    def leant(w, v, along, up):
        """One walk's lines again, with walk v's points and measured edges, these moved so many ft -> ft put down"""
        Q = []
        for q in R[w, 0]:
            by = along * FT * np.r_[q["T"], 0.] + np.array([0, 0, up * FT]); e = E[v].copy(); e[:, EE.X_] += by; Q.append(dict(q, **leaned_on(q["P"], q["d"], e, [dict(y, a=y["a"] + by, P=y["P"] + by) for y in mine[v]])))
        return feet_of(put_down(Q))
    after = {w: next((order[(order.index(w) + b) % len(order)] for b in range(1, len(order)) if len(E[order[(order.index(w) + b) % len(order)]])), None) for w in speaks}; r["lean"] = sum(leant(w, v, s, 0) / 2 for w, v in after.items() if v is not None for s in (6, -6)); r["lifted"] = sum(leant(w, w, 0, s) / 2 for w in speaks for s in (3, -3))
    cut(f"THE NULLS of the {r['put']} ft: THE WALLS MOVED 6 FT OUT {r['out']}, 6 FT IN {r['inn']}, the mean {r['moved']:.1f} ({pc(r['moved'], r['put'])}). It does not see names that end short, a wall 6 in off or a walk that drifts, and it calls a real edge of another storey false.")
    cut("   WITH NOTHING TO LEAN ON, printed, no bar: each walk given the next one's points and measured edges, 6 ft along the wall, " + (f"{r['lean']:.1f} ft ({pc(r['lean'], r['put'])})" if any(v is not None for v in after.values()) else "NOT TOLD, no other walk has any") + f" (an eave runs on along its wall and other walks saw it too, so they still lie by it: this says little); the walk's OWN points and edges 3 ft up and 3 ft down, {r['lifted']:.1f} ft ({pc(r['lifted'], r['put'])}).")
    # held against measured lines
    cut(f"A WALK HELD OUT: {r['vs_ft']} of the {r['put']} ft have a measured line of ANOTHER walk within 3 ft, over {r['vs_walls']} walls: {show(r['vs'])}."); tot = came = rule_ = 0; off = []
    for w in speaks:
        Ew = S["Es"].get((w, True), (np.zeros((0, EE.K_)),))[0]
        for x in mine[w]:
            if not any(abs(x["d"][:2] @ T) > .9 * np.hypot(*x["d"][:2]) and x["n"][:2] @ N > .5 and (np.abs((x["P"][:, :2] - W0[:2]) @ N - 1.55 * FT) < 2.05 * FT).any() and ((q_ := (x["P"][:, :2] - W0[:2]) @ T) > xs.min()).any() and (q_ < xs.max()).any() for W0, T, N, xs in walls):
                continue
            rest = np.ones(len(Ew), bool); rest[x["rows"]] = False; e = Ew[rest & (Ew[:, EE.UND] <= 1)] if len(Ew) else Ew; O = []; tot += len(x["feet"])
            for q in R[w, 0]:
                if q["ft"] < FEW or apart(q):
                    continue
                b = {i: (o, h) for i, o, h in EC.off_lines(x["P"], x["n"], [dict(a=q["P"][0], d=q["d"], feet=range(int(round(np.linalg.norm(q["P"][-1] - q["P"][0]) / FT)) + 1))])}
                if b:
                    O.append((dict(q, **leaned_on(q["P"], q["d"], e, [y for y in mine[w] if y is not x])), b))
            for i in range(len(x["feet"])):
                c = [(q, b[i]) for q, b in O if i in b]
                if c:
                    q, b = max(c, key=lambda v: key(v[0])); came += 1; off.append(b); rule_ += leans(q) and points(q) >= ENOUGH
    cut(f"THE WALK'S OWN MEASURED LINES over these walls, each taken away whole with its points: {tot} ft; a line by names comes within 3 ft of {came} ({pc(came, tot)}), off it {show(four(off))}; by the whole rule, with what else the walk has, {rule_}. (It tries the names' place, not the rule.)")
    # the twin's gutters: they only judge
    if S.get("twin"):
        g = EV.gutters(*S["twin"]); F = feet_table(X); Y = [dict(feet=np.flatnonzero(F["wall"] == i), d=0., h=float(np.median(F["z"][F["wall"] == i]))) for i in np.unique(F["wall"])] if X else []; t = EV.by_twin(F, Y, g, None, None, lambda s: None) if Y else dict(gutters=0, feet=0, place=None); r["twin"] = (t["gutters"], t["feet"], t["place"][0], t["height"][0]) if t["place"] else None
        cut(f"THE TWIN'S GUTTERS, which only judge: {len(g)}, a line of one walk's at {t['gutters']} of them over {t['feet']} ft" + (": out {:.1f} / {:.1f} in, high {:.1f} / {:.1f} (50 / 80%)".format(*t["place"], *t["height"]) if t["place"] else "") + (". In no bar." if t["gutters"] >= 3 and t["feet"] >= 20 else ": under 3 gutters or 20 ft, NOT TOLD; nothing here can prove a place against an error that all names share."))
    if must is not None:
        o = {w: (feet_of(D[w, 0]), int((over(W, k, places(D[w, 0])) & ~edge).sum())) for w in order if w != must}; cut("THE OTHER WALKS by the same rule, printed and in no bar, ft put down / of these walls with no other edge: " + ("; ".join(f"walk {w + 1} {a} / {b}" for w, (a, b) in o.items()) or "none") + ".")
    # the looks too low
    under = {i: set() for i in np.flatnonzero(~edge & g_low)}
    for w, x in S["others"]:
        f = np.arange(min(x["feet"]) - EC.REACH, max(x["feet"]) + EC.REACH + 1); P = EC.points(x, f)
        for i in under:
            j = k[i]; q = P[:, :2] - W["Q"][j]; h = P[:, 2] - W["low"][j]
            if W["N"][j] @ x["n"][:2] > .5 and ((np.abs(q @ W["T"][j]) < .75 * FT) & (np.abs(q @ W["N"][j] - 1.55 * FT) < 2.05 * FT) & (h > EC.HIGH[0] * FT) & (h < EC.HIGH[1] * FT)).any():
                under[i].add(abs(x["d"][2]) / np.hypot(*x["d"][:2]) > RAKE)
    a, b = sum(True in v for v in under.values()), sum(v == {False} for v in under.values()); r["low"] = [len(under), a, b]; cut(f"THE LOOKS TOO LOW (all under 1 in 2), {len(under)} ft: under a known rake's line, drawn on {EC.REACH} ft either way, {a}; under a level one alone {b}; under neither {len(under) - a - b}. Nothing is done with them (6.88 (12)); 15 ft or more under known rakes on roofs of 9 in 12 and less would open the question again.")
    return r, {w: D[w, 0] for w in order}, dict(edge=edge, stake=stake, hits=hits, k=k, own=own, best=best, code=code, name=name, climb=climb, ends=ends)      # (by foot of k, and by photo: eave_show.py draws the feet still missed)


def feet_table(X):
    """What was put down, as EE.footing has feet. X: [(walk, line, which feet)]"""
    n = [int(m.sum()) for *_, m in X]; P = np.concatenate([q["P"][m] for _, q, m in X]) if X else np.zeros((0, 3)); rep = lambda f, *d: np.repeat(np.array([f(q) for _, q, _ in X], float).reshape(len(X), *d), n, 0); return dict(Q=P[:, :2], z=P[:, 2], T=rep(lambda q: q["T"], 2), N=rep(lambda q: q["N"], 2), wall=np.repeat(np.arange(len(X)), n), word=np.ones(len(P), int))  # noqa: E731


# ---------------------------------------------------------------- 2. a carried line stops at a corner

rise = lambda x: x["d"][2] / np.hypot(*x["d"][:2])  # noqa: E731


def lines_laid(S):
    """Every laid roof-edge line of 6.84 with what 6.85 carries it on over -> [dict(w, x, f, kn, borne, m: its place among the run's own lines, -1 none)]"""
    O, had = [], set()
    for m, ((w, x), y) in enumerate(zip(S["K"], S["R"])):
        had.add(id(x)); O.append((w, x, y, m))
    O += [(w, x, EC.Known(S["V"], x["a"], x["d"], x["n"], x["feet"]).carry(w), -1) for w, x in S["others"] if id(x) not in had]; out = []
    for w, x, y, m in O:
        f = np.array(sorted({*x["feet"], *y["f"]})); out.append(dict(w=w, x=x, f=f, kn=np.isin(f, x["feet"]), borne=bool(y["borne"]), m=m))
    return out


def cut_at(A, S):
    """6.88 (3): which of a line's feet lie more than a foot past a corner with another borne line, and those corners [(which line, a peak, ft along, up the line or down it)]"""
    x = A["x"]; f = A["f"] + .5; k0, k1 = min(x["feet"]), max(x["feet"]) + 1; out = np.zeros(len(f), bool); at = []
    for i, B in enumerate(S):
        if B is A or not B["borne"]:
            continue
        y = B["x"]
        if abs(x["d"] @ y["d"]) > .94:
            continue
        g, s, t = crossing(x, y); b = B["f"]
        if g > PASSES or max(0, b.min() - t, t - b.max() - 1) > NEARBY:
            continue
        rx, ry = abs(rise(x)) > RAKE, abs(rise(y)) > RAKE; peak = rx and ry and x["n"] @ y["n"] > .85 and np.sign(rise(x)) * np.sign(x["d"][:2] @ y["d"][:2]) * np.sign(rise(y)) < 0
        if not peak and not (rx != ry and abs(x["n"] @ y["n"]) < .5):
            continue
        q = f > s + SLACK if s > k1 - .5 else f < s - SLACK if s < k0 + .5 else out & False
        if (q & ~A["kn"]).any():
            out |= q & ~A["kn"]; at.append((i, bool(peak), float(s), 1 if s > k1 - .5 else -1))
    return out, at


def part_2(S, cut):
    """A CARRIED LINE STOPS AT A CORNER -> its numbers, by line of the run which feet lie past one, and the laid lines"""
    L = lines_laid(S); r = dict(put=0, taken=0, by=0, hid=0, hid_taken=0, stops=0); past = {}; said = []
    for A in L:
        if A["m"] < 0 or not A["borne"] or A["kn"].all():
            continue
        c, at = cut_at(A, L)
        if not c.any():
            continue
        past[A["m"]] = c, at; P = EC.points(A["x"], A["f"][c]); vs = off_near(P, A["x"]["n"], [x for w, x in S["others"] if w != A["w"]]); said.append((A, at, int(c.sum()), len(vs)))
    tag = S["tag"]; hit = [m for m, y in enumerate(S["R"]) if y["f"]]; cutf = {m: set((L[m]["f"][c]).tolist()) for m, (c, _) in past.items()}; row = np.array([f in cutf.get(hit[a], ()) for a, f in tag], bool) if tag else np.zeros(0, bool); t1 = S["c1"] & ~EC.same_edge(S["C"], S["c1"], S["C"], EE.once(S["C"], S["new"] & ~row)) if row.any() else row; r["put"] = int(row.sum()); r["taken"] = int(t1.sum()); r["stops"] = len(said); r["by"] = sum(v for *_, v in said)      # (taken: what A's count loses, for a foot another line still carries is not lost. by: of ALL feet put down past a corner, for a foot by another walk's measured line is hardly ever in A's count, being 6.84's already)
    t0 = EE.once(S["C"], S["new"] & row) if row.any() else row; r["taken_was"], r["by_was"] = int(t0.sum()), sum(bool(off_near(np.r_[S["C"]["Q"][i], S["C"]["z"][i]][None], S["hit"][tag[i][0]][1]["n"], [y for v, y in S["others"] if v != S["hit"][tag[i][0]][0]])) for i in np.flatnonzero(t0))      # as it was built first; printed beside, in no bar
    for A in L:                                      # the hidden thirds: would the stop take feet that the depth itself holds?
        fe = np.array(sorted(A["x"]["feet"]))
        if A["m"] < 0 or not A["borne"] or len(fe) < 6:
            continue
        h = len(fe) // 3
        for hid, left in ((fe[-h:], fe[:-h]), (fe[:h], fe[h:])):
            B = dict(A, x=dict(A["x"], feet=left)); B["kn"] = np.isin(B["f"], left); c, _ = cut_at(B, [s for s in L if s is not A]); r["hid"] += h; r["hid_taken"] += int((c & np.isin(B["f"], hid)).sum())
    cut(f"2. A CARRIED LINE STOPS AT A CORNER: {len(L)} laid lines of 6.84 by which it may stop, {sum(A['borne'] for A in L)} borne. {r['stops']} of this run's lines are stopped, {r['put']} ft past a corner of all put down, of A's count {r['taken']} FT TAKEN (each foot once, and carried by no line that goes on); another walk's measured line lies by {r['by']} of the {r['put']} (18 in out, 12 high). As first built, both by A's own feet alone: {r['by_was']} of {r['taken_was']}.")
    for A, at, n, v in said:
        cut(f"   a line of walk {A['w'] + 1}, known {len(A['x']['feet'])} ft, " + ("a rake" if abs(rise(A["x"])) > RAKE else "level") + ": stops at " + " and ".join(f"{'a peak' if p else 'an eave and a gable that meet'} with a line of walk {L[i]['w'] + 1}, {(s - max(A['x']['feet']) - 1) if way > 0 else (min(A['x']['feet']) - s):.0f} ft past its known part" for i, p, s, way in at) + f"; {n} ft past it, another walk's measured line by {v}.")
    cut(f"   THE HIDDEN THIRDS (feet the depth holds): the stop would take {r['hid_taken']} of {r['hid']} ft ({pc(r['hid_taken'], r['hid'])})."); return r, past, L


def off_near(P, n, L):
    """The places that have one of these measured lines within 18 in out and 12 high"""
    return {i for i, o, h in EC.off_lines(P, n, L) if abs(o) <= 18 * IN and abs(h) <= 12 * IN}


# ---------------------------------------------------------------- 3. the doubt

def doubt(f, known):
    """6.88 (4), in: how far off a true edge a foot of a line may lie, out and high alike. known: all the feet the depth holds of that fitted line, from the first to the last"""
    a, b = min(known), max(known) + 1; return np.sqrt(FLOOR ** 2 + (SPREAD / (b - a) * (np.asarray(f, float) + .5 - (a + b) / 2)) ** 2)


def fitted(L):
    """By line, the known feet of all runs of the one line that was fitted (their a and d are the same)"""
    return [sorted({f for B in L if B["w"] == A["w"] and np.array_equal(B["x"]["a"], A["x"]["a"]) and np.array_equal(B["x"]["d"], A["x"]["d"]) for f in B["x"]["feet"]}) for A in L]


def part_3(S, L, cut):
    """THE DOUBT AND TWO WORDS -> numbers, and by line of the run its feet's doubt (in), under another line, near the ground"""
    kn = fitted(L); sd = [doubt(A["f"], k) for A, k in zip(L, kn)]; P = [EC.points(A["x"], A["f"]) for A in L]; words = {}; B3 = [0, 0, 0]; c1 = {(m, f) for (m, f), on in zip(S["tag"], S["c1"]) if on}; hit = {m: i for i, m in enumerate(m for m, y in enumerate(S["R"]) if y["f"])}; r = dict(feet=0, under=0, ground=0, told=0, one=0, two=0)
    for A, s, p in zip(L, sd, P):
        if A["m"] < 0 or not A["borne"]:
            continue
        x = A["x"]; h = x["n"][:2]; t = np.array([h[1], -h[0]]); un = np.zeros(len(p), bool)
        for B, sb, pb in zip(L, sd, P):
            if B is A or not B["borne"] or h @ B["x"]["n"][:2] < .85:
                continue
            for i in np.flatnonzero(~A["kn"] & ~un):
                q = pb - p[i]; j = np.flatnonzero((np.abs(q[:, :2] @ t) < .6 * FT) & (np.abs(q[:, :2] @ h) < 18 * IN)); un[i] = len(j) and (q[j, 2] / IN > np.maximum(UNDER, 2 * np.hypot(s[i], sb[j]))).all()
        g = S["every"](p[:, :2]) if S.get("every") else np.full(len(p), np.nan); low = ~A["kn"] & (p[:, 2] - g < GROUND); words[A["m"]] = s, un, low; vs = off_others(p, x["n"], [y for w, y in S["others"] if w != A["w"]])
        for i in np.flatnonzero(~A["kn"]):
            if (hit.get(A["m"]), int(A["f"][i])) in c1:
                r["feet"] += 1; B3[0 if s[i] <= 6 else 1 if s[i] <= 12 else 2] += 1; r["under"] += un[i]; r["ground"] += low[i]
                if i in vs:
                    v = vs[i][1] / IN; r["told"] += 1; r["one"] += v <= s[i]; r["two"] += v <= 2 * s[i]
    r = {k: int(v) for k, v in r.items()}; r["bands"] = B3; cut(f"3. THE DOUBT of the {r['feet']} carried ft of A's count, how far off a TRUE edge they may lie: to 6 in {B3[0]}, to 12 {B3[1]}, over {B3[2]}. It says nothing of a line that has run past its end, and decides nothing. Beside another walk's measured line, {r['told']} ft: the height lies within one of it at {r['one']} ({pc(r['one'], r['told'])}), within two at {r['two']} ({pc(r['two'], r['told'])}) (made-up 62 and 89%). TWO WORDS, nothing is taken out by them: under another line {r['under']} ft, near the ground (under 5 ft over the walks' own) {r['ground']}."); return r, words


# ---------------------------------------------------------------- the rule

def rule_one(r, first=False):
    """6.88 (8), part 1, one run by itself: no number of it moves"""
    if r["can"] < 15:
        return "NOT TOLD", ["under 15 ft at stake have edge points of 2 photos or a known edge by the best line there: nothing could be asked"]
    if r["put"] >= 10 and r["moved"] >= r["put"] / 2:
        return "STOP", ["the walls moved 6 ft give half of it or more"]
    b = (12, 20, 10, 15) if first else (8, 14, 6, 12); told = r["vs_ft"] >= 15 and r["vs_walls"] >= 3; bad = EC.those(("under 5 ft where 6.84, A and B have no edge", r["new"] < 5), ("the walls moved 6 ft give over a quarter of it", r["moved"] > r["put"] / 4), ("seen, its place not proved: under 15 ft or 3 walls to hold it against", not told), ("off other walks' measured lines by more than {} / {} in out or {} / {} high".format(*b), told and any(v > w for v, w in zip(r["vs"], b)))); return "BETWEEN" if bad else "CANDIDATE", bad


def rule_corner(r):
    """6.88 (8), part 2, one run by itself"""
    if r["taken"] < 3 or r["hid"] < 15:
        return "NOT TOLD", EC.those(("it takes under 3 ft", r["taken"] < 3), ("under 15 ft hidden", r["hid"] < 15))
    stop = EC.those(("another walk's measured line lies by half of what it takes or more", r["taken"] >= 8 and r["by"] >= r["put"] / 2), ("it takes 1 in 10 of the hidden thirds or more", r["hid_taken"] >= r["hid"] / 10))
    if stop:
        return "STOP", stop
    bad = EC.those(("another walk's measured line lies by over a quarter of what it takes", r["by"] > r["put"] / 4), ("it takes over 1 in 20 of the hidden thirds", r["hid_taken"] > r["hid"] / 20)); return "BETWEEN" if bad else "CANDIDATE", bad


def rule_three(O):
    """6.88 (8), the three together. O: [(part 1's numbers, part 2's, the first lot)] -> the word of each part"""
    A, B = [o[0] for o in O], [o[1] for o in O]; add = lambda R, k: sum(r[k] for r in R); told = [r["can"] >= 15 for r in A]  # noqa: E731
    if not any(told):
        a = "NOT TOLD", ["nothing could be asked on any of them: the way is closed for want of depth at the edge, not by a STOP"]
    else:
        stop = EC.those(("together under 6 ft where 6.84, A and B have no edge", add(A, "new") < 6), ("the walls moved 6 ft give half of it or more", add(A, "put") >= 10 and add(A, "moved") >= add(A, "put") / 2)); held = [(r, rule_one(r | dict(can=15, new=5, moved=0), f)[0]) for r, _, f in O if r["vs_ft"] >= 15 and r["vs_walls"] >= 3]
        bad = EC.those(("together under 15 ft where 6.84, A and B have no edge", add(A, "new") < 15), ("5 ft or more on fewer than two of them", sum(r["new"] >= 5 for r in A) < 2), ("the walls moved 6 ft give over a quarter of it", add(A, "moved") > add(A, "put") / 4), ("seen, its place not proved: no run has 15 ft and 3 walls to hold it against", not held), ("off other walks' measured lines by more than its lot's bars on a run that can tell", any(w != "CANDIDATE" for _, w in held))); a = ("STOP", stop) if stop else ("BETWEEN", bad) if bad else ("CANDIDATE", [])
    t, p, by, h, ht = (add(B, k) for k in ("taken", "put", "by", "hid", "hid_taken"))
    if t < 8 or h < 15:
        return a, ("NOT TOLD", EC.those(("it takes under 8 ft together", t < 8), ("under 15 ft hidden", h < 15)))
    stop = EC.those(("another walk's measured line lies by half of what it takes or more", by >= p / 2), ("it takes 1 in 10 of the hidden thirds or more", ht >= h / 10)); bad = EC.those(("another walk's measured line lies by over a quarter of what it takes", by > p / 4), ("it takes over 1 in 20 of the hidden thirds", ht > h / 20)); return a, ("STOP", stop) if stop else ("BETWEEN", bad) if bad else ("CANDIDATE", [])


tail = lambda q: f" ({'; '.join(q[1])})" if q[1] else ""  # noqa: E731


def three(files, say=say):
    """The one word of 6.88 (8) for the kept runs together"""
    J = [json.load(open(f)) for f in files]; assert len(J) == 3 and all(j.get("v") == 1 and j.get("tool") == "missed" for j in J), "three kept files of undersides missed= are asked for"; void = [j for j in J if "numbers" not in j or j["word"] in ("NO WORD", "VOID") or str(j["word"]).startswith("NOT JUDGED")]; assert len({j["of"] for j in J}) == 3, "the three are not of three runs"
    for j in J:
        say(f"  {j['of']}: {j['word']}." + ("" if "numbers" not in j else f" 1: {j['numbers']['one']['new']} ft where nothing else has an edge, {j['numbers']['one']['put']} put down, walls moved {j['numbers']['one']['moved']:.1f}, {j['numbers']['one']['can']} ft could be asked. 2: {j['numbers']['corner']['taken']} ft taken, another walk's line by {j['numbers']['corner']['by']} of the {j['numbers']['corner']['put']} past a corner; hidden thirds {j['numbers']['corner']['hid_taken']} of {j['numbers']['corner']['hid']}."))
    if void:
        say("THE THREE TOGETHER: NO WORD. " + ", ".join(j["of"] for j in void) + " gave none by itself: run it again."); return None
    a, b = rule_three([(j["numbers"]["one"], j["numbers"]["corner"], j["first"]) for j in J]); say(f"THE THREE TOGETHER (6.88 (8)): 1, ONE WALK MAY SPEAK: {a[0]}{tail(a)}."); say(f"THE THREE TOGETHER: 2, A CARRIED LINE STOPS AT A CORNER: {b[0]}{tail(b)}. GO is not to be had from these three: a CANDIDATE is asked once more, by the same rule, of a walk nobody has looked at."); return a[0], b[0]


# ---------------------------------------------------------------- the files

def beside_lidar(S, roof, D, past, L, cut):
    """THE LIDAR'S ROOF EDGE beside each class by place and height (eave_why.py's own measure): told, and read by nothing"""
    q = {"measured (6.84)": [], "carried (A)": [], "carried, past a corner": [], "by two walks' names (B)": [], "one walk's (1)": []}; W0 = S["C"]; lost = {(m, f) for m, (c, _) in past.items() for f in L[m]["f"][c].tolist()}; hit = [m for m, y in enumerate(S["R"]) if y["f"]]
    add = lambda k, P, n: q[k].append(WY.across(roof, P, n)) if len(P) else None  # noqa: E731
    for i in np.flatnonzero(S["one"]):
        add("measured (6.84)", np.r_[S["F"]["Q"][i], S["F"]["z"][i]][None], np.r_[S["F"]["N"][i], 0.])
    for i, (m, f) in enumerate(S["tag"]):
        if S["c1"][i]:
            add("carried, past a corner" if (hit[m], f) in lost else "carried (A)", np.r_[W0["Q"][i], W0["z"][i]][None], np.r_[W0["N"][i], 0.])
    for i in np.flatnonzero(S["FB"]["once"]) if S["FB"] is not None else ():
        add("by two walks' names (B)", np.r_[S["FB"]["Q"][i], S["FB"]["z"][i]][None], np.r_[S["FB"]["N"][i], 0.])
    for w, v in D.items():
        for r, m in v if S["must"] in (None, w) else ():
            add("one walk's (1)", r["P"][m], np.r_[r["N"], 0.])
    tell = lambda v: (lambda w: f"{len(w)} ft: " + ", ".join(f"{n} {int((w == i).sum())}" for i, n in enumerate(("on it", "over or under it", "beside it", "none by it"))))(WY.foot_word(np.concatenate(v))) if v else "none"  # noqa: E731
    cut("THE LIDAR'S ROOF EDGE beside each class, a loose check, its own 4 in and half-metre squares beside it, in no rule (on it: 24 in out and 36 high; beside it: to 10 ft): " + "; ".join(f"{k.upper()} {tell(v)}" for k, v in q.items()) + ".")


def cut4(v):
    """Feet in order -> pieces in a row, 4 ft at most"""
    q = []
    for f in v:
        q[-1].append(int(f)) if q and f - q[-1][-1] == 1 and len(q[-1]) < 4 else q.append([int(f)])
    return q


def keep(out, head, S, D, past, L):
    """PRIVATE: the run's own pieces as eave_carry.py keeps them (kinds depth, carried, between, names), each line only as far as its corner; what lies past one, kind past; one walk's lines, kind one. By photo which pieces it is itself FOR. Drawn by eave_look.py"""
    J = []
    for m, ((w, x), y) in enumerate(zip(S["K"], S["R"])):
        if m in past:
            c, at = past[m]; gone = set(L[m]["f"][c].tolist()); e = list(y["ends"])
            for *_, way in at:
                e[0 if way > 0 else 1] = "corner"
            y = dict(y, f=[f for f in y["f"] if f not in gone], ends=e)
        J.append((w, x, y))
    FB = S["FB"]; EC.keep(out, head, S["V"], J, None if FB is None else dict(FB, deck=FB["deck"] & False), [], S["Vs"], S["walls"]); O = json.load(open(out)); by = {(p["walk"], p["photo"]): p for p in O["photos"]}; order = [w for w, _ in S["all_"]]

    def bears(w, G, on, k):
        for i in np.flatnonzero(on):
            p = G[i]; by.setdefault((int(w[i]), p["name"]), dict(walk=int(w[i]), photo=p["name"], t=round(float(p["t"]), 1), cam=[round(float(v), 5) for v in (*p["C"], *np.ravel(p["R"]), *p["lens"], p["w"], p["h"])], on=[]))["on"].append(k)
    for m, (c, _) in past.items():
        w, x = S["K"][m]; y = S["R"][m]; z = y["z"]
        for f in cut4(L[m]["f"][c]):
            j = np.array(f) - z.fs[0]; s = y["sup"][:, j]; bears(S["V"].walk, S["V"].G, s.sum(1) * 2 >= np.maximum(1, (z.c[:, j] > 0).sum(1)), len(O["edges"])); O["edges"].append(dict(kind="past", walk=int(w), ends=[(x["a"] + v * FT * x["d"]).round(3).tolist() for v in (f[0], f[-1] + 1)], n=x["n"][:2].round(4).tolist(), line_ft=int(max(L[m]["f"]) - min(L[m]["f"]) + 1), known_ft=len(x["feet"]), photos=int(np.median(s.sum(0))), walks=int(np.median(y["F"][j])), borne=True))
    for w, v in D.items():
        V = S["Vs"][order.index(w)]
        for r, m in v if S["must"] in (None, w) else ():
            q = witness(r); n3 = np.r_[r["N"], 0.]
            for f in cut4(r["foot"][m]):
                k = np.isin(r["foot"], f); P = r["P"][k]; c, o, _, _ = V.see(P, r["d"], n3); s = (c == EC.TURN) & (np.abs(np.nan_to_num(o)) <= ON); bears(np.full(len(V.G), w), V.G, s.any(1) & (s.sum(1) * 2 >= np.maximum(1, (c > 0).sum(1))), len(O["edges"])); half = r["d"] * .5 * FT / np.hypot(*r["d"][:2])      # (a foot of wall is a foot along it, on a slope more of the line)
                O["edges"].append(dict(kind="one", walk=int(w), ends=[(P[0] - half).round(3).tolist(), (P[-1] + half).round(3).tolist()], n=np.round(r["N"], 4).tolist(), line_ft=int(m.sum()), known_ft=0, photos=int(np.median(s.sum(0))), walks=1, borne=True, points=points(r), why=[a for a in POINTS if q[a]], depth=r["dp"], by=[a for a in ("inl", "cor", "lev") if r[a]]))
    O["photos"] = [dict(p, on=sorted(set(p["on"]))) for p in by.values()]; json.dump(O, open(out + ".part", "w"), default=lambda v: v.item()); os.replace(out + ".part", out)


def judged(S, roof, cut, tell=lambda seen: None):
    """The three parts of a run's own state -> numbers, what each walk put down, the feet past a corner, the laid lines, the words by foot. tell: handed part 1's own tables by foot"""
    one, D, seen = part_1(S, cut); tell(seen); corner, past, L = part_2(S, cut); dim, words = part_3(S, L, cut)
    if roof is not None:
        beside_lidar(S, roof, D, past, L, cut)
    return dict(one=one, corner=corner, doubt=dim), D, past, L, words


def run(out, made, walks, roofs=None, twin=None, stands=None, first=False, jobs=4, kept=None, say=say, folder=None, most=0):
    t0 = time.time(); cut = lambda s: say(s if len(s) < 890 else s[:885] + " ..."); held, log, tmp = [], [], out + ".carry"; of = os.path.basename(kept or "").replace("eave-carry-", "").replace(".json", ""); head = dict(v=1, tool="missed", of=of, first=bool(first), walks=[os.path.basename(os.path.normpath(w[0])).replace("raw-", "") for w in walks])  # noqa: E731
    cut("THE ROOF EDGES THE TOOL MISSED (docs/TWIN-TUNING.md 6.88): eave_carry.py's search once more, the same words; then one walk by itself over the walls, a stop at the corners, the doubt. No number of 6.85 is changed.")
    try:
        w = EC.run(tmp, made, walks, roofs, twin, stands, first, jobs, log.append, tell=held.append)
        if not held:
            cut("VOID: that search had nothing to say, and it is no STOP. Its last words:"); [cut("   " + s) for s in log[-3:]]; json.dump(dict(head, word="VOID", void=head["walks"]), open(out, "w")); return None
        S = held[0]; r, b = S["r"], S["b"]; cut(f"[{time.time() - t0:4.0f} s] 6.85 again: A {w[0]}, B {w[1]}; {len(S['K'])} known lines of {r['known']} ft, {r['carried']} ft carried ({r['put']} put down), {b['agreed']} by names alone; {len(S['V'].C):,} photos of {len(S['all_'])} walks: " + ", ".join(f"{i + 1} is {n}" for i, n in enumerate(S["ids"])) + "."); same = WY.same_as(kept, tmp, cut)
    finally:
        if os.path.exists(tmp):
            os.remove(tmp)
    if stands:
        cut(f"THE WORDS BELOW ARE WALK {S['must'] + 1}'S: its own lines by its own names, and its own carried lines.")
    seen = []; numbers, D, past, L, words = judged(S, EV.roof_at(*roofs) if roofs else None, cut, seen.append); a, b = rule_one(numbers["one"], first), rule_corner(numbers["corner"]); word = f"1 {a[0]}, 2 {b[0]}" if same else "NO WORD"; keep(out, dict(head, word=word, why=[a[1], b[1]], numbers=numbers, void=S["void"], words=[dict(line=int(m), feet=L[m]["f"].tolist(), known=L[m]["kn"].tolist(), doubt=np.round(s, 1).tolist(), under=u.tolist(), ground=g.tolist()) for m, (s, u, g) in words.items()]), S, D, past, L)
    say("--------------------------------------------------------------"); lot = "this walk" if stands else "the first lot" if first else "the second lot"; one, c = numbers["one"], numbers["corner"]
    if not same:
        cut(f"THAT RUN'S EDGES DID NOT COME OUT AGAIN{'' if kept else ' (NO KEPT FILE WAS GIVEN)'}: NO WORD IS GIVEN, and what is told above is of another search than the one kept.")
    else:
        cut(f"THE RULE, {lot}: 1, ONE WALK MAY SPEAK: {a[0]}{tail(a)}. {one['new']} ft where 6.84, A and B have no edge, of {one['put']} put down; walls moved {one['moved']:.1f} (out {one['out']}, in {one['inn']}); {one['can']} of {one['stake']} ft at stake could be asked; off other walks' measured lines {show(one['vs'])} on {one['vs_ft']} ft, {one['vs_walls']} walls."); cut(f"THE RULE, {lot}: 2, A CARRIED LINE STOPS AT A CORNER: {b[0]}{tail(b)}. {c['taken']} ft taken, another walk's line by {c['by']} of the {c['put']} past a corner; hidden thirds {c['hid_taken']} of {c['hid']}. The word that counts is the three runs' together (together=); no STOP is acted on before all three are read.")
    if folder and same:                               # (the photos of the feet still missed: read and drawn, and nothing above is changed by it)
        import eave_show
        eave_show.shown(S, D, seen[0], folder, most, cut)
    elif folder:
        cut("NO PHOTO IS DRAWN: these are not that run's feet.")
    cut(f"[{time.time() - t0:4.0f} s] done."); return (a[0], b[0]) if same else None


def main(a, say=say):
    import argparse
    if a[:1] == ["--selftest"]:
        import eave_missed_yard
        return eave_missed_yard.selftest(*a[1:])
    if a[:1] == ["three"]:
        if three(a[1:], say) is None:
            raise SystemExit(1)
        return None
    p = argparse.ArgumentParser(prog="eave_missed.py", description="see the head of this file"); p.add_argument("run", choices=["run"]); p.add_argument("out"); p.add_argument("made"); p.add_argument("--walk", nargs=3, action="append", required=True); p.add_argument("--roofs", nargs=2); p.add_argument("--twin", nargs=2); p.add_argument("--stands"); p.add_argument("--first", action="store_true"); p.add_argument("--jobs", type=int, default=4); p.add_argument("--kept"); p.add_argument("--show"); p.add_argument("--most", type=int, default=0); o = p.parse_args(a); go = lambda *q: run(o.out, o.made, o.walk, o.roofs, o.twin, o.stands, o.first, o.jobs, o.kept, say, *q)  # noqa: E731
    if o.show:                                       # (a failure then says its class and its lines alone: its words could hold a photo's name)
        import eave_show
        1 <= o.most <= eave_show.MOST or p.error(f"--most is 1 to {eave_show.MOST}"); eave_show.quietly(lambda: go(o.show, o.most), say)
    else:
        go()


if __name__ == "__main__":
    main(sys.argv[1:])
