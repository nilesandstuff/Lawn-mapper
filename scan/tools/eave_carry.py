#!/usr/bin/env python3
"""
WHOLE ROOF EDGES (core session, 2026-12-28; docs/TWIN-TUNING.md 6.85, whose rule is frozen: no number of it is a word here). The owner, 2026-12-28: "There were plenty of good looks at roof edges. Why can't the AR just find roof edges?"
  A, CARRIED: a line the phone's depth holds (6.84, eave_edges.py, its own search again) carried on, foot by foot, by where the building's NAME ends in photos that need no depth there, and by those photos' own pieces of line; it stops where they speak against it, or where nobody can tell.
  B, BY NAMES ALONE: over a wall the walks hold, one line where the name ends, found by two walks each by itself, with no depth at the edge at all: a weaker class, told beside and never added to A's feet.

    python -I scan/tools/eave_carry.py run <out.json> <made map's folder> --walk <raw> <photos> <mended grids | -> [--walk ..] [--roofs <grid> <dir>] [--twin <clean.npz> <twin-map.json>] [--stands <walk>] [--first] [--jobs <n>]      (eave_edges.py's own words)
    python -I scan/tools/eave_carry.py live <out.json> <made map's folder> --walk <raw> <photos> <mended grids | -> [--walk ..] [--graph <a solve's folder of tonight> ..] [--jobs <n>]
    python -I scan/tools/eave_carry.py --selftest [loud]
Neither the lidar nor the twin makes, moves or drops an edge. The log: counts, feet and inches only. The out file of `run` holds places and photo names: private, drawn by eave_look.py.
LIVE (docs/TWIN-TUNING.md 6.87 (3) and (4)) writes A's lines for the map, each with its runs and their classes: roof-edges.json. The same search and the same carrying, and nothing else: no B, no nulls, no rule, no word. It takes no lidar roof, no twin and no walk by name, and the made map's lidar is read for one thing, the common zero of the heights. That file holds places too: private, but no photo's name.
  --graph (6.87 (18)): what the laying's proof (walk_graph.py's graph.json) says of a walk it did NOT move: one the reference put, that stands within 8 in of the laid ones by photo ties no placing of it saw, has its lines marked `stands: "ties"`. A word on a line, and nothing else: with it or without, the lines are the same.
"""
import json
import math
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402
from numba import njit, prange  # noqa: E402

import eave_edges as EE  # noqa: E402
import eaves as EV  # noqa: E402

FT, IN, W_, H_ = EE.FT, EE.IN, 288, 640                         # a photo is asked as 288 x 640, its names as 72 x 128
TOL, NEAR, FAR, REACH, GAP = 11., 24., 60 * FT, 45, 2           # px off the line that is ON it; px a name's end is looked for; the farthest photo; ft asked past the known part; feet bridged
OUT, HID, SIL, TURN, GOES, NONE = range(6)                      # a photo's word on a foot: not in it | a plant under it | not clear | the name ends | the building goes on over it | nothing of a building under it
ASIDE = (-4, -3, -2, -1.5, 1.5, 2, 3, 4)                        # step 6: ft farther in and out
WALL, HIGH, STEEP, LEAST = 8., (6.5, 22.), .5, 5                # B: px; ft over the ground; the climb of a look; ft of a line that is kept
EDGES_CARRIED = True                                            # live, 6.87 (1): False writes the measured feet alone, should 6.85 (14) find the carrying at fault; the bench's `run` knows nothing of it
SAME, HELD = (12 * IN, 14 * IN, 3 * FT), 3.6 * FT              # live, 6.87 (3): two lines are at one height, not one edge, and beside one another at all; how far in a held wall is looked for
STAND = 8.                                                       # live, 6.87 (18): in, the middle of its ties at most, of a part that stands by them (6.80 B's bar, written there before anything was counted; how many ties it wants is walk_graph.py VOTED)
PAST = {**EE.NAMES, 0: "not told", 2: "plant", 6: "deck", 7: "other"}      # live: what stands past a run, in one word
say, pc, two = EE.say, EE.pc, EE.two


# ---------------------------------------------------------------- a photo's word on a foot of a line

@njit(cache=False)
def _cells(L, u, v, px, py, B):
    """The names 30 px either way of a place, every 2 px, inside first -> B: 0 out of the picture, 1 building, 2 a plant, 3 anything else (no name too)"""
    for k in range(31):
        s = 2 * k - 30; a, b = u + s * px, v + s * py; B[k] = 0
        if 0 <= a < W_ and 0 <= b < H_:
            n = L[int(b / H_ * 128), int(a / W_ * 72)]; B[k] = n if 0 < n < 3 else 3


@njit(cache=False)
def _turn(B, lo):
    """How far off (px, outward +) the nearest place is where building ends: on 4 of the 5 steps inside it, another name on 4 of the 5 outside; 99 none"""
    best = 99.
    for t in range(lo, 25):
        o = 2. * t - 29
        if abs(o) < abs(best) and B[t] == 1 and B[t + 1] != 1:
            g = q = 0
            for k in range(t - 4, t + 1):
                g += B[k] == 1
            for k in range(t + 1, t + 6):
                q += B[k] > 1
            if g >= 4 and q >= 4:
                best = o
    return best


@njit(parallel=True, cache=False)
def _view(C, R, l, L, X, d, n, code, off, uv, up):  # noqa: E741
    for p in prange(len(C)):
        B = np.zeros(31, np.int8); r = R[p]
        for j in range(len(X)):
            code[p, j] = OUT; off[p, j] = uv[p, j, 0] = uv[p, j, 1] = np.nan; up[p, j] = 0.; x, y, z = X[j, 0] - C[p, 0], X[j, 1] - C[p, 1], X[j, 2] - C[p, 2]; a, b, c = (x * r[0, 0] + y * r[1, 0] + z * r[2, 0], x * r[0, 1] + y * r[1, 1] + z * r[2, 1], x * r[0, 2] + y * r[1, 2] + z * r[2, 2])
            if c <= .3:
                continue
            u, v = a / c * l[p, 0] + l[p, 2], b / c * l[p, 1] + l[p, 3]; uv[p, j, 0], uv[p, j, 1] = u, v; h = .5 * FT; a2, b2, c2 = a + h * (d[0] * r[0, 0] + d[1] * r[1, 0] + d[2] * r[2, 0]), b + h * (d[0] * r[0, 1] + d[1] * r[1, 1] + d[2] * r[2, 1]), c + h * (d[0] * r[0, 2] + d[1] * r[1, 2] + d[2] * r[2, 2])
            if c2 <= .3 or -(x * n[0] + y * n[1] + z * n[2]) <= .6 * FT or x * x + y * y + z * z >= FAR * FAR or not (3 < u < W_ - 3 and 16 < v < H_ - 16):
                continue
            ex, ey = a2 / c2 * l[p, 0] + l[p, 2] - u, b2 / c2 * l[p, 1] + l[p, 3] - v; m = math.hypot(ex, ey)
            if m <= .4:
                continue
            px, py = ey / m, -ex / m; a3, b3, c3 = a + h * r[2, 0], b + h * r[2, 1], c + h * r[2, 2]
            if c3 > .3 and px * (a3 / c3 * l[p, 0] + l[p, 2] - u) + py * (b3 / c3 * l[p, 1] + l[p, 3] - v) < 0:
                px, py = -px, -py
            up[p, j, 0], up[p, j, 1] = px, py; _cells(L[p], u, v, px, py, B); o = _turn(B, 5)
            if o < 99:
                code[p, j] = TURN; off[p, j] = o; continue
            on = w = t = q = 0
            for k in range(9, 28):
                on += B[k] == 1
            for k in range(8, 15):
                w += B[k] == 1; t += B[k] > 0; q += B[k] == 2
            code[p, j] = GOES if on > 15 else HID if q >= 4 else NONE if w < 3 and t == 7 else SIL


class Eyes:
    """Many photos, asked together by their names (L) and their pieces of line (S)"""

    def __init__(s, G, walk):
        a = lambda f, t=float: np.ascontiguousarray(np.array([f(p) for p in G], t)); s.G, s.walk = G, np.asarray(walk, np.int64); s.C, s.R, s.L, s.S = a(lambda p: p["C"]).reshape(-1, 3), a(lambda p: p["R"]).reshape(-1, 3, 3), a(lambda p: p["L"], np.uint8).reshape(-1, 128, 72), [p["S"] for p in G]; s.l = a(lambda p: np.asarray(p["lens"], float) * np.array([W_ / p["w"], H_ / p["h"]] * 2)).reshape(-1, 4)  # noqa: E731

    def moved(s, by):
        e = Eyes.__new__(Eyes); e.__dict__ = dict(s.__dict__, C=s.C + by); return e

    def see(s, X, d, n):
        q = (len(s.C), len(X)); o = np.zeros(q, np.int8), np.zeros(q), np.zeros((*q, 2)), np.zeros((*q, 2)); _view(s.C, s.R, s.l, s.L, np.ascontiguousarray(X), np.asarray(d, float), np.asarray(n, float), *o); return o


def pieces_on(S, uv, up, seen, known):
    """A photo's own pieces that lie along the line over its known feet, and those on the same picture line farther on -> the feet they cover"""
    cov = np.zeros(len(uv), bool); i = np.flatnonzero(seen); t = uv[i[-1]] - uv[i[0]]; m = np.linalg.norm(t)
    if not len(S) or known.sum() < 2 or m < 20:
        return cov
    t = t / m; a, b = S[:, :2], S[:, 2:]; v = b - a; l = np.linalg.norm(v, axis=1); par = np.abs((v / l[:, None]) @ t) > math.cos(math.radians(4.)); u0 = uv[i[0]]; n = np.array([t[1], -t[0]]); k = (uv[known] - u0) @ t; k0, k1 = k.min(), k.max(); lo, hi = np.minimum((a - u0) @ t, (b - u0) @ t), np.maximum((a - u0) @ t, (b - u0) @ t); f = (uv - u0) @ t  # noqa: E741
    for s in np.flatnonzero(par & (np.abs(((a + b) / 2 - u0) @ n) < TOL) & (np.minimum(hi, k1) - np.maximum(lo, k0) > max(8., .25 * (k1 - k0)))):      # (each line of the edge, the gutter's top, its foot, the soffit's, followed by itself)
        N = np.array([v[s, 1], -v[s, 0]]) / l[s]
        for q in np.flatnonzero((np.abs((a - a[s]) @ N) < 2) & (np.abs((b - a[s]) @ N) < 2 + .01 * l) & par):
            cov |= seen & (f >= lo[q] - 1) & (f <= hi[q] + 1)
    return cov


@njit(cache=False)
def _voices(sup, ag, walk, C, own):
    """Step 5: each walk one voice on a foot, the undecided ones together one more -> which feet stand, which are spoken against, how many voices for, against, and the own walk's (1, 0, -1)"""
    P, m = sup.shape; nw = max(walk.max(), own) + 1; st, no = np.zeros(m, np.bool_), np.zeros(m, np.bool_); F, N, mine = np.zeros(m, np.int64), np.zeros(m, np.int64), np.zeros(m, np.int64); word = np.zeros(nw + 1, np.int64)
    for j in range(m):
        for w in range(nw + 1):                                  # (the last: the walks with no word of their own)
            s = a = 0; far = False
            for p in range(P):
                if walk[p] == w if w < nw else word[walk[p]] == 0:
                    a += ag[p, j]
                    if sup[p, j]:
                        s += 1
                        if not far:
                            for q in range(p):
                                if sup[q, j] and (walk[q] == w if w < nw else word[walk[q]] == 0) and (C[p, 0] - C[q, 0]) ** 2 + (C[p, 1] - C[q, 1]) ** 2 + (C[p, 2] - C[q, 2]) ** 2 > (3 * FT) ** 2:
                                    far = True; break
            word[w] = 1 if s >= 4 and s >= a and far else -1 if a >= 4 and a > s else 0; F[j] += word[w] == 1; N[j] += word[w] == -1
        mine[j] = word[own]; st[j] = F[j] >= 1 and mine[j] >= 0 and (mine[j] > 0 or F[j] >= N[j]); no[j] = mine[j] < 0 or N[j] > F[j] and mine[j] <= 0
    return st, no, F, N, mine


class Known:
    """One line before many photos: what each says of every foot from 45 ft before its known part to 45 ft past it, that part standing where it is"""

    def __init__(s, V, a, d, n, known):
        s.V, s.a, s.d, s.n, known = V, a, d, n, np.array(known); s.fs = np.arange(known.min() - REACH, known.max() + REACH + 1); s.kn = np.isin(s.fs, known); s.past = (s.fs < known.min()) | (s.fs > known.max()); s.X = a + (s.fs[:, None] + .5) * FT * d; s.c, s.o, s.uv, s.up = V.see(s.X, d, n)
        t, o, seen = (s.c == TURN) & s.kn, np.abs(np.nan_to_num(s.o)), s.c > 0; s.wit = (t & (o <= NEAR)).sum(1) >= 3; q = (t & (o <= TOL)).sum(1); s.cov = np.zeros(s.c.shape, bool)
        for i in np.flatnonzero((q > 0) & (q >= np.minimum(3, .5 * (seen & s.kn).sum(1)))):
            s.cov[i] = pieces_on(V.S[i], s.uv[i], s.up[i], seen[i], s.kn & seen[i])

    def heard(s, k=None, mute=None):
        """k: all past the known part stands so far beside; mute: (photos, feet) that say nothing -> photos by feet: for, against, and for by a piece alone"""
        c, o, cov = s.c, s.o, s.cov
        if k is not None:
            c1, o1, uv, _ = s.V.see(s.X + k, s.d, s.n); c, o = np.where(s.past, c1, c), np.where(s.past, o1, o); cov = cov & (~s.past | (np.nan_to_num(np.abs(((uv - s.uv) * s.up).sum(-1)), nan=99.) <= TOL) & (c1 > 0))      # (a piece bears the line where it lies on it)
        t = c == TURN; y = t & (np.abs(np.nan_to_num(o)) <= TOL); sup = y | cov; out = sup, (t & ~y | (c == NONE) | (c == GOES) & s.wit[:, None]) & ~sup, cov & ~y
        for v in out if mute is not None else ():
            v[np.ix_(mute[0], np.isin(s.fs, mute[1]))] = False
        return out

    def carry(s, own, k=None, mute=None, blind=False):
        """Steps 5 to 7 -> dict: f the feet put down, ends (how each stopped, up the line and down it), gaps (of f, those bridged), and what was heard. mute: (photos, feet) that say nothing. blind: the self-test's bad tool, 10 ft both ways and no photo asked"""
        sup, ag, pieces = s.heard(k, mute); all_ = sup.sum(0).astype(float); st, no, F, N, mine = _voices(sup, ag, s.V.walk, s.V.C, own); r = dict(sup=sup, pieces=pieces, F=F, N=N, mine=mine, borne=bool(st[s.kn].mean() >= .5), known=[int(st[s.kn].sum()), int((no & ~st)[s.kn].sum()), int((~no & ~st)[s.kn].sum())]); kn = np.flatnonzero(s.kn)      # (known: of its known feet, those that stand, that are spoken against, that nobody could tell)
        if not r["borne"]:
            return dict(r, f=[], ends=["not borne"] * 2, gaps=[])
        if blind:
            return dict(r, f=[int(s.fs[j]) for j in (*range(kn[0] - 10, kn[0]), *range(kn[-1] + 1, kn[-1] + 11))], ends=["end"] * 2, gaps=[])

        def go(st, no, was):
            f, ends, gaps = [], [], []
            for way, e in ((1, kn[-1]), (-1, kn[0])):
                j = e + way; miss = bad = plain = 0; last = e; end = "reach"
                while 0 <= j < len(st):
                    if st[j]:
                        last = j; miss = bad = plain = 0
                    else:
                        miss += 1; bad += no[j]; plain += was[j]
                        if miss > GAP:
                            end = "dark" if bad < 2 else "end" if plain >= 2 else "aside"; break
                    j += way
                q = range(e + 1, last + 1) if way == 1 else range(last, e); f += [int(s.fs[j]) for j in q]; gaps += [int(s.fs[j]) for j in q if not st[j]]; ends.append(end)
            return dict(r, f=sorted(f), ends=ends, gaps=gaps)
        got = go(st, no, no)
        if got["f"]:                              # step 6: does another place, 1.5 to 4 ft farther in or out, have more photos for it?
            three = lambda v: np.convolve(v, np.ones(3), "same"); best = np.max([three(s.heard((0 if k is None else k) + s.n * o * FT, mute)[0].sum(0).astype(float)) for o in ASIDE], 0); beside = (best > 1.25 * three(all_) + 1) & ~s.kn; got = go(st & ~beside, no | beside, no)  # noqa: E731
        return got


def points(x, f):
    return x["a"] + (np.asarray(f, float)[:, None] + .5) * FT * x["d"] if len(f) else np.zeros((0, 3))


def aside_of(x):
    """3 ft out, in, up and down"""
    return x["n"] * 3 * FT, -x["n"] * 3 * FT, np.array([0, 0, 3 * FT]), np.array([0, 0, -3 * FT])


def reset(x, E, kept):
    """The line set anew on the depth points it has over these of its feet -> (a, d), or None"""
    r = E[x["rows"]][:, EE.X_]; r = r[np.isin(np.floor((r - x["a"]) @ x["d"] / FT), kept)]
    if len(r) < 6:
        return None
    m = r.mean(0); d = np.linalg.svd(r - m, full_matrices=False)[2][0]; d = d * np.sign(d @ x["d"]); return m - ((m - x["a"]) @ x["d"]) * d, d


def hidden(V, x, E, own, at, blind=False):
    """(5): the outer third of a line hidden, one end then the other, the photos that gave its depth silent there -> ft hidden, back, back of the lines moved 3 ft, and how far off the depth's own line (out, high, m). at: the places in V of the photos that E counts"""
    ft = np.array(x["feet"]); k = len(ft) // 3; O = [0, 0, 0., []]; r = E[x["rows"]]; u = np.floor((r[:, EE.X_] - x["a"]) @ x["d"] / FT)
    for kept, hid in ((ft[:-k], ft[-k:]), (ft[k:], ft[:k])) if len(ft) >= 6 else ():
        y = reset(x, E, kept)
        if y is None:
            continue
        near = np.arange(hid.min() - 1, hid.max() + 2); gave = at[np.unique(r[np.isin(u, near), EE.P_]).astype(int)]; mute = (gave[gave >= 0], near); back = lambda a: [i for i in hid if i in Known(V, a, y[1], x["n"], kept).carry(own, mute=mute, blind=blind)["f"]]; b = back(y[0]); O[0] += k; O[1] += len(b); O[2] += np.mean([len(back(y[0] + o)) for o in aside_of(x)])  # noqa: E731
        for i in b:
            v = y[0] + (i + .5) * FT * y[1] - points(x, [i])[0]; v = v - (v @ x["d"]) * x["d"]; O[3].append((v @ x["n"], v[2]))
    return O


def off_lines(P, n, Ls):
    """Places against depth lines -> which place, how far off out and high (m), of every line within 3 ft that runs there"""
    O = []
    for y in Ls:
        u = (P - y["a"]) @ y["d"]; q = y["a"] + u[:, None] * y["d"] - P; k = (u >= min(y["feet"]) * FT) & (u < (max(y["feet"]) + 1) * FT) & (np.linalg.norm(q, axis=1) < 3 * FT); O += [(i, q[i] @ n, q[i, 2]) for i in np.flatnonzero(k)]
    return O


def corners(X):
    """Step 8: two lines 20 degrees apart or more that pass within a foot of one another, within 2 ft of an end of both -> their places, each once. X: [(line, its first and last foot)]"""
    out = []
    for i, (x, (a0, a1)) in enumerate(X):
        for y, (b0, b1) in X[i + 1:]:
            c = x["d"] @ y["d"]
            if abs(c) > math.cos(math.radians(20)):
                continue
            w = x["a"] - y["a"]; s = (c * (y["d"] @ w) - x["d"] @ w) / (1 - c * c); t = y["d"] @ w + c * s; p, q = x["a"] + s * x["d"], y["a"] + t * y["d"]; s, t = s / FT, t / FT
            if np.linalg.norm(p - q) <= FT and min(abs(s - a0), abs(s - a1 - 1)) <= 2 and min(abs(t - b0), abs(t - b1 - 1)) <= 2 and all(np.linalg.norm((p + q) / 2 - o) > 2.5 * FT for o in out):
                out.append((p + q) / 2)
    return out


def same_edge(F, on, G, of):
    """Which feet `on` of F are edge that a foot `of` of G has told already, by eaves.once's own test"""
    K = EV.KNOBS; out = np.zeros(len(on), bool); o = np.flatnonzero(of)
    for i in np.flatnonzero(on) if len(o) else ():
        r = G["Q"][o] - F["Q"][i]; out[i] = ((np.abs(r @ F["T"][i]) <= K["step"]) & (np.abs(r @ F["N"][i]) <= K["alike"]) & (np.abs(G["z"][o] - F["z"][i]) <= K["alike"]) & (G["N"][o] @ F["N"][i] > .5)).any()
    return out


def past_by(V, X, d, n, rows=None, tol=TOL, climb=None):
    """What the photos whose name ends within tol of these feet have just past that end (6 and 10 px) -> (feet, 8) counts by name"""
    c, o, uv, up = V.see(X, d, n); k = (c == TURN) & (np.abs(np.nan_to_num(o)) <= tol); O = np.zeros((len(X), 8), int)
    if climb is not None:
        w = X[None] - V.C[:, None]; k &= w[..., 2] >= climb * -(w @ n)
    for i, j in zip(*np.nonzero(k)):
        for s in (6, 10):
            u, v = uv[i, j] + up[i, j] * (o[i, j] + s)
            if 0 <= u < W_ and 0 <= v < H_ and V.L[i, int(v / H_ * 128), int(u / W_ * 72)] < 8:
                O[j, V.L[i, int(v / H_ * 128), int(u / W_ * 72)]] += 1
    return O


def judged_a(V, K, Es, others, blind=False, say=lambda s: None):
    """A, its nulls and hidden thirds. K: [(walk, line)]; Es: walk -> (its edge points, where its photos stand in V); others: every laid roof edge line, [(walk, line)] -> what the rule reads of them, and each line's answer"""
    g = np.random.default_rng(3); J = [V.moved(np.c_[g.uniform(-6, 6, (len(V.C), 2)) * FT, np.zeros(len(V.C))]) for _ in range(EE.DRAWS)]; r = dict(known=0, borne=0, put=0, kinked=0., moved=0., photos=0., hid=0, back=0, back_moved=0.); R, off, vs, told = [], [], [], 0
    for m, (w, x) in enumerate(K):
        z = Known(V, x["a"], x["d"], x["n"], x["feet"]); y = z.carry(w, blind=blind); R.append(y); y["z"] = z; r["known"] += len(x["feet"]); r["borne"] += len(x["feet"]) * y["borne"]; r["put"] += len(y["f"])
        for o in aside_of(x):
            r["kinked"] += len(z.carry(w, k=o, blind=blind)["f"]) / 4; r["moved"] += len(Known(V, x["a"] + o, x["d"], x["n"], x["feet"]).carry(w, blind=blind)["f"]) / 4
        r["photos"] += sum(len(Known(U, x["a"], x["d"], x["n"], x["feet"]).carry(w, blind=blind)["f"]) for U in J) / len(J); h = hidden(V, x, Es[w][0], w, Es[w][1], blind); r["hid"] += h[0]; r["back"] += h[1]; r["back_moved"] += h[2]; off += h[3]; q = off_lines(points(x, y["f"]), x["n"], [l for v, l in others if v != w]); vs += q; told += len({v[0] for v in q}); say(f"line {m + 1} of {len(K)}")
    return dict(r, place=four(off), vs_ft=told, vs=four([v[1:] for v in vs])), R


def four(v):
    """-> in: out 50, 80%, high 50, 80%; None"""
    return [float(q) for q in np.percentile(np.abs(np.array(v)) / IN, (50, 80), axis=0).T.ravel()] if len(v) else None


# ---------------------------------------------------------------- B: over a held wall, by names alone

@njit(cache=False)
def _word(C, R, l, L, X, t, n, B):  # noqa: E741
    """-> 0 nothing to say, 1 against, 2.5 to 3 the name ends here, the nearer the more"""
    x, y, z = X[0] - C[0], X[1] - C[1], X[2] - C[2]; h = -(x * n[0] + y * n[1])
    if h < .6 * FT or z < STEEP * h or x * x + y * y + z * z > FAR * FAR:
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
    _cells(L, u, v, px, py, B); o = _turn(B, 4)
    if o < 99:
        return 3 - abs(o) / 16 if abs(o) <= WALL else 1.
    on = g = told = plant = 0
    for k in range(9, 28):
        on += B[k] == 1
    if on > 15:
        return 1. if z > .6 * h else 0.
    for k in range(8, 15):
        g += B[k] == 1; told += B[k] > 0; plant += B[k] == 2
    return 1. if g < 3 and told == 7 and plant < 4 else 0.


@njit(parallel=True, cache=False)
def _score(Q, W0, T, N, xs, C, R, l, L, dead):  # noqa: E741
    """Lines before a wall, by how far out, how high, how steep (Q) -> how much stands behind each, and which of its feet stand: 4 photos, not all from within 3 ft, at least as many as against, three feet in a row"""
    out = np.zeros(len(Q)); st = np.zeros((len(Q), len(xs)), np.bool_); n = np.array([N[0], N[1], 0.])
    for i in prange(len(Q)):
        o, h, sl = Q[i]; tn = math.sqrt(1 + sl * sl); t = np.array([T[0] / tn, T[1] / tn, sl / tn]); X = np.zeros(3); B = np.zeros(31, np.int8); run = 0
        for k in range(len(xs)):
            if dead[k]:
                continue
            X[0], X[1], X[2] = W0[0] + T[0] * xs[k] + N[0] * o, W0[1] + T[1] * xs[k] + N[1] * o, W0[2] + h + sl * xs[k]; s = far = fx = fy = 0.; m = ag = 0
            for p in range(len(C)):
                w = _word(C[p], R[p], l[p], L[p], X, t, n, B)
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


def wall_lines(V, W0, T, N, xs, ways=3):
    """One walk's lines over one wall: coarse, then fine; the one with the most behind it, then the next on the feet left -> [((out, height at the wall's middle, slope), which feet)] of LEAST ft and more"""
    u = (V.C[:, :2] - W0[:2]) @ T; k = (u > xs.min() - 9) & (u < xs.max() + 9) & ((V.C[:, :2] - W0[:2]) @ N > 0); P = V.C[k], V.R[k], V.l[k], V.L[k]; dead = np.zeros(len(xs), bool); out = []; mid = xs.mean(); xs = xs - mid; W0 = np.r_[W0[:2] + T * mid, W0[2]]
    for _ in range(ways if k.sum() >= 4 else 0):
        A, B, S = np.meshgrid(np.arange(0, 3.6, .7) * FT, np.arange(HIGH[0], HIGH[1], .5) * FT, np.arange(-1, 1.01, .125), indexing="ij"); Q = np.c_[A.ravel(), B.ravel(), S.ravel()]; s, st = _score(Q, W0, T, N, xs, *P, dead); j = int(s.argmax()); q, b, w = Q[j], s[j], st[j]
        for do, dh, ds in ((.35, .25, .06), (.2, .12, .03)):
            g = np.array([(q[0] + i * do * FT, q[1] + m * dh * FT, q[2] + e * ds) for i in (-2, -1, 0, 1, 2) for m in (-3, -2, -1, 0, 1, 2, 3) for e in (-2, -1, 0, 1, 2)]); g = g[(g[:, 0] >= -.15) & (g[:, 0] < 3.67 * FT) & (g[:, 1] >= HIGH[0] * FT) & (g[:, 1] <= HIGH[1] * FT) & (np.abs(g[:, 2]) <= 1)]; s, st = _score(g, W0, T, N, xs, *P, dead); j = int(s.argmax())
            if s[j] >= b:
                q, b, w = g[j], s[j], st[j]
        if w.sum() < 4:
            break
        dead |= w; out += [((q[0], q[1] - q[2] * mid, q[2]), w)] if w.sum() >= LEAST else []
    return out


def by_names(Vs, walls, first=False, must=None, off=0.):
    """B, steps 2 to 5: every walk by itself over every wall, a foot where two of them agree -> F (as EE.footing has feet; deck: a deck's foot or the like; who: the walks that agree), and how many ft one walk alone has. must: the walk that has to be one of the two. off: m the walls are moved out"""
    high = (12 if first else 8) * IN; O = []; alone = 0
    for m, (W0, T, N, xs) in enumerate(walls):
        W0 = np.r_[W0[:2] + N * off, W0[2]]; n3 = np.r_[N, 0.]; M = []
        for w, V in enumerate(Vs):
            for q, st in wall_lines(V, W0, T, N, xs):
                X = np.c_[W0[:2] + T * xs[:, None] + N * q[0], W0[2] + q[1] + q[2] * xs]; M.append(dict(w=w, q=q, X=X, st=st, V=V, past=None))
        for k in range(len(xs)):
            A = [x for x in M if x["st"][k]]; used = set()
            for i, x in enumerate(A):
                g = [i] + [j for j, y in enumerate(A) if y["w"] != x["w"] and j not in used and abs(y["q"][0] - x["q"][0]) < 18 * IN and abs(y["X"][k, 2] - x["X"][k, 2]) < high]
                if i in used or len(g) < 2 or must is not None and must not in {A[j]["w"] for j in g}:
                    continue
                used |= set(g); G = [A[j] for j in g]; votes = np.zeros(8)
                for y in G:
                    if y["past"] is None:
                        d = np.r_[T, y["q"][2]]; y["past"] = past_by(y["V"], y["X"], d / np.linalg.norm(d), n3, tol=WALL, climb=STEEP)
                    votes += y["past"][max(0, k - 1):k + 2].sum(0)
                P = np.median([y["X"][k] for y in G], 0); O.append(dict(Q=P[:2], z=P[2], T=T, N=N, slope=np.median([y["q"][2] for y in G]), wall=m, past=EE.most_of(np.repeat(np.arange(8), votes.astype(int))), who=sorted({y["w"] for y in G}), foot=k, line=id(G[0])))
            alone += len(A) - len(used)
    F = {k: np.array([o[k] for o in O]).reshape(len(O), *s) for k, s in (("Q", (2,)), ("z", ()), ("T", (2,)), ("N", (2,)), ("slope", ()), ("wall", ()), ("past", ()), ("foot", ()), ("line", ()))}; F["who"] = [o["who"] for o in O]; F["word"] = np.ones(len(O), int); F["deck"] = F["past"] == 6; F["once"] = EE.once(F, ~F["deck"]) if len(O) else np.zeros(0, bool); return F, alone


def walls_asked(W):
    """The walls called a building, each foot once, in pieces of 3 ft and more, a foot more at each end -> [(corner and ground, along, out, places along)], and which feet are asked"""
    on = EV.once(W, W["word"] == 1) if len(W["Q"]) else np.zeros(0, bool); out = []
    for w in np.unique(W["wall"][on]):
        i = np.flatnonzero(on & (W["wall"] == w)); T, N = W["T"][i[0]], W["N"][i[0]]; u = (W["Q"][i] - W["Q"][i[0]]) @ T / FT; o = np.argsort(u); i, u = i[o], u[o]
        for q in np.split(np.arange(len(i)), np.flatnonzero(np.diff(u) > 2.5) + 1):
            if len(q) >= 3:
                out.append((np.r_[W["Q"][i[0]], np.median(W["low"][i[q]])], T, N, np.arange(u[q[0]] - 1, u[q[-1]] + 1.01) * FT))
    return out, on


def could_ask(Vs, W, on, must=None):
    """Of the walls' feet asked, those that two walks could ask: 4 climbing looks each at the wall's known top, not all from within 3 ft"""
    n = np.zeros((len(on), len(Vs)), bool)
    for w, V in enumerate(Vs):
        for i in np.flatnonzero(on) if len(V.C) else ():
            x = np.r_[W["Q"][i], W["top"][i]] - V.C; h = -(x[:, :2] @ W["N"][i]); q = np.einsum("pi,pik->pk", x, V.R); c = np.maximum(q[:, 2], .01); u, v = q[:, 0] / c * V.l[:, 0] + V.l[:, 2], q[:, 1] / c * V.l[:, 1] + V.l[:, 3]; k = (h >= .6 * FT) & (x[:, 2] >= STEEP * h) & (np.linalg.norm(x, axis=1) <= FAR) & (q[:, 2] > .3) & (u > 3) & (u < W_ - 3) & (v > 16) & (v < H_ - 16); n[i, w] = k.sum() >= 4 and EE.spread(V.C[k]) > 3 * FT
    return (n.sum(1) >= 2) & (True if must is None else n[:, must])


def judged_b(Vs, walls, lines, first=False, must=None):
    """B and its null -> what the rule reads of it, F, ft one walk alone has. lines: 6.84's own, which took no part"""
    F, alone = by_names(Vs, walls, first, must); k = np.flatnonzero(F["once"]); P = np.c_[F["Q"], F["z"]]; vs = [(i, *q[1:]) for i in k for q in off_lines(P[i][None], np.r_[F["N"][i], 0.], lines)]; i = sorted({v[0] for v in vs})
    return dict(agreed=len(k), deck=int(F["deck"].sum()), moved=float(np.mean([by_names(Vs, walls, first, must, o * FT)[0]["once"].sum() for o in (6, -6)])) if walls else 0., vs_ft=len(i), vs_walls=len(set(F["wall"][i])), vs=four([v[1:] for v in vs])), F, alone


# ---------------------------------------------------------------- the rule

def off_bars(v, first):
    b = (12, 20, 10, 15) if first else (8, 14, 6, 12); return [f"off the depth lines {w} by more than {p} / {q} in" for w, i, p, q in (("out", 0, b[0], b[1]), ("high", 2, b[2], b[3])) if v[i] > p or v[i + 1] > q]


def those(*q):
    return [w for w, c in q if c]


def rule_a(r, first=False):
    """6.85 (7), A: no number of it moves"""
    if r["known"] < 20 or r["hid"] < 15:
        return "NOT TOLD", those(("under 20 ft of known line asked", r["known"] < 20), ("under 15 ft hidden", r["hid"] < 15))
    put, p, t = r["put"], r["place"], r.get("twin"); nulls = (("the kinked lines are", "kinked"), ("the moved lines are", "moved"), ("the moved photos carry", "photos"))
    stop = those(("under 10 ft carried", r["carried"] < 10), ("under a third of the known feet are borne", r["borne"] < r["known"] / 3), *((f"{w} two thirds of what was carried or more", put >= 10 and r[k] >= put * 2 / 3) for w, k in nulls), ("under a quarter of the hidden third came back", r["back"] < r["hid"] / 4))
    if stop:
        return "STOP", stop
    bad = those(("under 25 ft carried", r["carried"] < 25), ("under half the known feet are borne", r["borne"] < r["known"] / 2), *((f"{w} over a third of what was carried", r[k] > put / 3) for w, k in nulls), ("under half the hidden third came back", r["back"] < r["hid"] / 2), ("the hidden third came back under 3 times the moved lines'", r["back"] < 3 * r["back_moved"]),
                ("there, off the depth's own line by more than 4 / 8 in", p is None or max(p[0], p[2]) > 4 or max(p[1], p[3]) > 8), ("off the twin's gutters", bool(t) and t[0] >= 3 and t[1] >= 20 and max(t[2:]) > 12))
    if r["vs_ft"] >= 15:
        bad += off_bars(r["vs"], first)
    else:
        bad.append("under 15 ft beside another walk's depth line" if bad else "the edge is carried, its place not proved: it may stand on the next eave")
    return "BETWEEN" if bad else "GO", bad


def rule_b(r, first=False):
    """6.85 (7), B"""
    n, m, told = r["agreed"], r["moved"], r["vs_ft"] >= 15 and r["vs_walls"] >= 3
    if r["ask"] < 80:
        return "NOT TOLD", ["under 80 ft of building wall that two walks could ask"]
    stop = those(("two walks agree on under 5 ft", n < 5), ("the walls moved 6 ft give two thirds of it or more", n >= 10 and m >= n * 2 / 3))
    if stop:
        return "STOP", stop
    bad = those(("two walks agree on under 20 ft", n < 20), ("the walls moved 6 ft give over a third of it", m > n / 3), ("seen, its place not proved: too few depth lines beside it", not told)) + (off_bars(r["vs"], first) if told else []); return "BETWEEN" if bad else "GO", bad


# ---------------------------------------------------------------- the files

def pieces_of(path):
    """A kept photo's pieces of line (edges.py's own finder) -> (m, 4) px of 288 x 640"""
    import edges as ED
    g = ED.small((path, True)); return np.zeros((0, 4)) if g is None else g[1] * np.array([W_ / g[0].shape[1], H_ / g[0].shape[0]] * 2)


def corner_past(W, on, x, P):
    """Printed, in no rule: of the feet P of a line along a held building wall that ends at another wall and has none going on in line, how many could be told and how many lie over 3.6 ft past that end"""
    n = m = 0
    for w in np.unique(W["wall"][on]):
        i = np.flatnonzero(on & (W["wall"] == w)); T, N, q0 = W["T"][i[0]], W["N"][i[0]], W["Q"][i[0]]; u = (W["Q"][i] - q0) @ T; mid = x["P"][:, :2].mean(0) - q0; o = np.flatnonzero(on & (W["wall"] != w)); v = W["Q"][o] - q0
        if abs(x["d"][:2] @ T) < .97 * np.hypot(*x["d"][:2]) or not -.6 * FT < mid @ N < 4.2 * FT or not u.min() < mid @ T < u.max():
            continue
        for e, s in ((u.max(), 1), (u.min(), -1)):
            turns = (np.linalg.norm(v - e * T, axis=1) < 3 * FT) & (np.abs(W["T"][o] @ T) < .94); on_ = ((v @ T - e) * s > 0) & ((v @ T - e) * s < 10 * FT) & (np.abs(v @ N) < 3.6 * FT) & (np.abs(W["T"][o] @ T) > .94)
            if turns.any() and not on_.any():
                k = (P[:, :2] - q0) @ T; side = (k - mid @ T) * s > 0; n += side.sum(); m += (side & ((k - e) * s > 3.6 * FT)).sum()
    return n, m


def found(ids, made, walks, jobs, cut, clock, t0, lend=()):
    """The head of `run` and of `live`: the walls the walks hold and the one zero of their heights (edges.py held), every walk's photos, 6.84's search again. -> held's own answer, how much each walk's heights are raised, the walls, the lidar's ground, the walks' own ground (each, and all on one zero); the lines [(walk, laid, lines)], (walk, laid) -> (its edge points, where the photos E counts stand among those with names), the laid photos with names by walk, those not laid with their lines, the walks that are VOID, whether a cap was reached, walk -> (places) -> its ground, and (walk, laid) -> the moment of each photo E counts. lend (6.92 (5) 2; folders of walks): these make no wall and lend no ground to another"""
    from multiprocessing.pool import ThreadPool

    import edges as ED
    import sky_open as SO
    got = EE.lent(ED.held(made, [(raw, photos) for raw, photos, _ in walks if raw not in lend], dict(EV.KNOBS, jobs=jobs), lambda s: cut("   " + s), t0), lend); up, W, lidar = (got[1], got[2], got[3]) if got else ({}, None, None)
    own = {raw: SO.own_ground(raw) for raw, *_ in walks}; own = {r: np.stack([g[0], g[1], g[2] + (up.get(r) or 0.)]) for r, g in own.items() if g is not None}; every = [g for r, g in own.items() if up.get(r) is not None and r not in lend]; every = EV.grounds(*np.concatenate(every, 1)) if every else None; parts, Es, all_, apart, void, cap, soil, when = [], {}, [], [], [], False, {}, {}
    for w, (raw, photos, grids) in enumerate(walks):
        G, s = EE.read(raw, photos, grids, up.get(raw) or 0., True); G = [p for p in G if p["named"] or p["deep"]]
        if not G:
            void.append(ids[w]); cut(f"  walk {ids[w]}: VOID: {s}; none of its photos has a place, and depth or names."); continue
        with ThreadPool(max(1, jobs)) as T:
            for p, S in zip(G, T.map(pieces_of, [p["path"] for p in G], 8)):
                p["S"] = S
        a, b = (EV.grounds(*own[raw]) if raw in own else None), every if up.get(raw) is not None else None

        def ground(q, a=a, b=b):                  # (as eave_edges.run has it)
            v = a(q) if a else np.full(len(q), np.nan); return np.where(np.isfinite(v), v, b(q)) if b and not np.isfinite(v).all() else v
        soil[w] = ground
        cut(f"{clock()} walk {ids[w]}: {s}" + ("" if up.get(raw) is not None else "; its heights could not be set on the others'") + ".")
        for laid in (True, False):
            H = [p for p in G if (p["laid"] and up.get(raw) is not None) == laid]; D = [p for p in H if p["deep"] and not p["smooth"]]; named = [p for p in H if p["named"]]
            for p in H:
                p["at"] = -1
            for i, p in enumerate(named):
                p["at"] = i + (sum(len(q) for _, q in all_) if laid else 0)
            if laid and named:
                all_.append((w, named))
            if len(D) >= EE.LEAST:
                E, X, c, _ = EE.searched(D, ground, EE.Asker(D)); cap |= c; parts.append((w, laid, X)); Es[w, laid] = E, np.array([p["at"] for p in D]); when[w, laid] = np.array([p["t"] for p in D])
                if not laid and named:
                    apart.append((w, Eyes(named, np.zeros(len(named))), X))
    return got, up, W, lidar, own, every, parts, Es, all_, apart, void, cap, soil, when


def known(parts, must=None):
    """Of 6.84's lines -> by foot (EE.footing), the lines, which feet are asked of, which are a laid roof edge, each of those once; the lines that hold any [(walk, line)], and every laid one's"""
    F, L = EE.footing(parts); my = np.array([must is None or w == must for w in F["walk"]], bool); roof = F["roof"] & F["laid"]; one = EE.once(F, roof & my); lines_ = [(w, laid, L[i][2]) for i, (w, laid, _) in enumerate(L)]
    return F, L, my, roof, one, [(w, x) for i, (w, laid, x) in enumerate(lines_) if (roof & my)[F["wall"] == i].any()], [(w, x) for i, (w, laid, x) in enumerate(lines_) if roof[F["wall"] == i].any()]


def run(out, made, walks, roofs=None, twin=None, stands=None, first=False, jobs=4, say=say, tell=None, lend=()):      # (lend: found has it; tell: eave_why.py's ear, 6.85 (14): handed all that this run holds, once it has its words; nothing is read back from it)
    import edges as ED
    t0 = time.time(); clock = lambda: f"[{time.time() - t0:4.0f} s]"; ids = [os.path.basename(os.path.normpath(w[0])).replace("raw-", "") for w in walks]; cut = lambda s: say(s if len(s) < 890 else s[:885] + " ...")  # noqa: E731
    cut("WHOLE ROOF EDGES (docs/TWIN-TUNING.md 6.85): A, the depth's own lines carried on by where the building's name ends; B, edges over held walls by names alone. No lidar and no twin makes, moves or drops one.")
    if stands:
        assert stands in ids, "the walk asked by name is not among the walks"; EV.STANDS.add(stands); cut("THE WORDS BELOW ARE ONE WALK'S, stands=: its own lines and the walls it saw; the photos of all of them speak.")
    must = ids.index(stands) if stands else None; got, up, W, lidar, own, every, parts, Es, all_, apart, void, cap, *_ = found(ids, made, walks, jobs, cut, clock, t0, lend)
    if not all_:
        json.dump(dict(v=1, tool="carry", word="VOID", void=void, walks=ids), open(out, "w")); cut("THE RULE: VOID. No laid photo with names could be read; nothing is said of roof edges."); return "VOID", "VOID"
    V = Eyes([p for _, q in all_ for p in q], np.concatenate([[w] * len(q) for w, q in all_])); F, L, my, roof, one, K, others = known(parts, must)
    cut(f"{clock()} ASKED: {len(V.C):,} laid photos with names of {len(all_)} walks. KNOWN LINES, by 6.84's search again: {len(K)}, {sum(len(x['feet']) for _, x in K)} ft of them ({int(one.sum())} ft of roof edge, each foot once)." + (" A CAP ON LINES WAS REACHED in that search: there may be more." if cap else ""))
    last = [time.time()]

    def on_way(s):
        if time.time() - last[0] > 300:
            last[0] = time.time(); cut(f"{clock()} {s}")
    r, R = judged_a(V, K, {w: Es[w, True] for w, _ in K}, others, say=on_way)
    as_line = lambda x, f: dict(x, feet=list(f), P=points(x, f), on=np.zeros(len(f), bool)); C, _ = EE.footing([(w, True, [as_line(x, y["f"])]) for (w, x), y in zip(K, R) if y["f"]]); new = ~same_edge(C, C["roof"], F, roof & my); c1 = EE.once(C, new); r["carried"] = int(c1.sum()); hit = [(w, x, y) for (w, x), y in zip(K, R) if y["f"]]; tag = [(m, f) for m, (_, _, y) in enumerate(hit) for f in y["f"]]  # noqa: E731
    keep(out, dict(v=1, tool="carry", word="NOT JUDGED: the run ended before its words", void=void, walks=ids), V, [(w, x, y) for (w, x), y in zip(K, R)], None, [])      # (what was found outlives a judge that fails)
    feet = lambda k: int(c1[np.array(k, bool)].sum()) if len(tag) else 0; ys = [hit[m][2] for m, _ in tag]; js = [f - y["z"].fs[0] for (_, f), y in zip(tag, ys)]; gap = [f in y["gaps"] for (_, f), y in zip(tag, ys)]; nam = [(y["sup"][:, j] & ~y["pieces"][:, j]).any() for y, j in zip(ys, js)]; pie = [y["pieces"][:, j].any() for y, j in zip(ys, js)]; mine, F_, N_ = ([int(y[k][j]) for y, j in zip(ys, js)] for k in ("mine", "F", "N")); ends = [e for y in R for e in y["ends"]]; slope = np.abs(C["slope"]) > 1 / 6  # noqa: E731
    cut(f"{clock()} A, CARRIED: {r['carried']} ft, each foot once and not 6.84's already ({r['put']} ft put down, one edge by as many walks as have a line on it). Borne: {sum(y['borne'] for y in R)} of the {len(K)} lines, {r['borne']} of {r['known']} known ft; of the others' known ft {'%d stand, %d are spoken against, at %d nobody could tell' % tuple(np.sum([(0, 0, 0)] + [y['known'] for y in R if not y['borne']], 0))}. Of the ft carried: bridged {feet(gap)}; by names alone {feet([a and not b for a, b in zip(nam, pie)])}, by pieces of line alone {feet([b and not a for a, b in zip(nam, pie)])}, by both {feet([a and b for a, b in zip(nam, pie)])}; by the own walk's voice alone {feet([m > 0 and f == 1 for m, f in zip(mine, F_)])}, by other walks' alone {feet([m <= 0 and f > 0 for m, f in zip(mine, F_)])}; walks speak against one another on {feet([f > 0 and n > 0 for f, n in zip(F_, N_)])}; a rake (over 1 in 6) {feet(slope)}, level {feet(~slope)}.")
    cut("HOW THE ENDS STOPPED (a candidate end, not a measured one): it ends here " + f"{ends.count('end')}, it steps aside (more photos for a line 1.5 to 4 ft farther in or out) {ends.count('aside')}, nobody can tell {ends.count('dark')}, ran the whole {REACH} ft asked {ends.count('reach')}.")
    band = lambda v, B: next(i for i, b in enumerate(B) if v <= b); B1, B2 = (5, 10, 1e9), (5, 10, 20, 1e9); n1 = [[0, 0, 0] for _ in B1]; n2 = [0] * 4  # noqa: E731
    for (w, x), y in zip(K, R):
        b = n1[band(len(x["feet"]), B1)]; b[0] += 1; b[1] += len(x["feet"]); b[2] += len(y["f"])
    for (m, f), k in zip(tag, c1):
        q = hit[m][1]["feet"]; n2[band(max(min(q) - f, f - max(q)), B2)] += int(k)
    cut("BY KNOWN LENGTH, lines / known ft / ft put down: " + "; ".join(f"{s} ft {a} / {b} / {c}" for s, (a, b, c) in zip(("3 to 5", "6 to 10", "over 10"), n1)) + ". BY HOW FAR PAST THE KNOWN PART, ft carried: " + ", ".join(f"{s} ft {v}" for s, v in zip(("1 to 5", "6 to 10", "11 to 20", "over 20"), n2)) + ".")
    beyond = [EE.most_of(np.repeat(np.arange(8), v)) for w, x, y in hit for v in past_by(V, points(x, y["f"]), x["d"], x["n"])]; cn = corners([(x, (min([*x["feet"], *y["f"]]), max([*x["feet"], *y["f"]]))) for (w, x), y in zip(K, R)]); pasts = np.sum([corner_past(W, W["word"] == 1, x, points(x, y["f"])) for w, x, y in hit], 0) if hit and W is not None and len(W["Q"]) else (0, 0)
    cut("WHAT STANDS PAST THE CARRIED FEET, by the photos for them: " + (", ".join(f"{n} {v}" for k, n in {**EE.NAMES, 1: "building (its own roof or one behind)"}.items() if (v := feet([b == k for b in beyond]))) or "none") + f" ft. CORNERS, two lines that meet at their ends: {len(cn)} (told, in no rule). PAST A HELD CORNER, in no rule: {pasts[1]} of {pasts[0]} ft that could tell lie over 3.6 ft past it.")
    show = lambda v: f"{v[0]:.1f} / {v[1]:.1f} in out, {v[2]:.1f} / {v[3]:.1f} high (50 / 80%)" if v else "none"; loose = [(x, Known(U, x["a"], x["d"], x["n"], x["feet"]).carry(0)) for w, U, X in apart for x in X if (must is None or w == must) and x["name"] == 1 and x["hang"] >= EE.HANG and not x["on"].all()]  # noqa: E731
    cut(f"THE NULLS OF A, of the {r['put']} ft put down: KINKED, all past the known part 3 ft beside {r['kinked']:.1f} ({pc(r['kinked'], r['put'])}); lines moved 3 ft {r['moved']:.1f} ({pc(r['moved'], r['put'])}); photos moved up to 6 ft, the mean of {EE.DRAWS} draws, {r['photos']:.1f} ({pc(r['photos'], r['put'])}). None sees an error all names share.")
    cut(f"THE HIDDEN THIRD, the photos that gave its depth silent there: {r['back']} of {r['hid']} ft came back ({pc(r['back'], r['hid'])}), the moved lines' {r['back_moved']:.1f}; off the depth's own line {show(r['place'])}. OFF ANOTHER WALK'S DEPTH LINE, {r['vs_ft']} ft put down that have one within 3 ft: {show(r['vs'])}." + (f" LINES OF PHOTOS NOT LAID, by their own photos and in no count: {len(loose)}, {sum(len(x['feet']) for x, _ in loose)} ft known, {sum(len(y['f']) for _, y in loose)} carried." if loose else ""))
    # B
    Vs = [Eyes(q, np.zeros(len(q))) for _, q in all_]; order = [w for w, _ in all_]; at = order.index(must) if must in order else None; walls, asked = walls_asked(W) if W is not None else ([], np.zeros(0, bool))
    if must is not None and at is None:
        walls = []
    can = could_ask(Vs, W, asked, at) if walls else asked & False; b, FB, alone = judged_b(Vs, walls, [x for _, x in others], first, at); b["ask"] = int(can.sum()); over = lambda G, k: (lambda q: ((np.abs((q * W["T"][asked][:, None]).sum(-1)) < .75 * FT) & (np.abs((q * W["N"][asked][:, None]).sum(-1) - 1.55 * FT) < 2.05 * FT)).any(1))(G["Q"][k][None] - W["Q"][asked][:, None]) if k.any() and asked.any() else np.zeros(int(asked.sum()), bool); o0, oA, oB = over(F, one), over(C, c1), over(FB, FB["once"])  # noqa: E731
    cut(f"{clock()} B, BY NAMES ALONE, the weaker class, never added to A: over {len(walls)} pieces of building wall, {int(asked.sum())} ft, of which two walks could ask {b['ask']} (4 looks each that climb 1 in 2): two walks agree on {b['agreed']} ft, each once; told apart: a deck's foot or the like {b['deck']}, one walk alone {alone} (added up over the walks). Walls moved 6 ft: {b['moved']:.1f} ({pc(b['moved'], b['agreed'])}). Off 6.84's own depth lines, which took no part, at {b['vs_ft']} ft over {b['vs_walls']} walls: {show(b['vs'])}. Ft of wall with one of B's edges and none of A's or 6.84's: {int((oB & ~oA & ~o0).sum())}.")
    cut(f"THE WHOLE: of {int(asked.sum())} ft of building wall held, an edge over it by 6.84's depth {int(o0.sum())}, with A {int((o0 | oA).sum())}, with B {int((o0 | oA | oB).sum())}.")
    J = [(w, x, y) for (w, x), y in zip(K, R)]; keep(out, dict(v=1, tool="carry", word="NOT JUDGED: the run ended before its words", void=void, walks=ids), V, J, FB, cn, Vs, walls)
    if twin:
        g = EV.gutters(*twin); X = [dict(feet=np.flatnonzero(c1 & (C["wall"] == i)), d=0., h=float(np.median(C["z"][c1 & (C["wall"] == i)]))) for i in np.unique(C["wall"][c1])] if c1.any() else []; t = EV.by_twin(C, X, g, None, None, lambda s: None) if X else dict(gutters=0, feet=0, place=None); r["twin"] = (t["gutters"], t["feet"], t["place"][0], t["height"][0]) if t["place"] else None
        cut(f"THE TWIN'S GUTTERS, which only judge: {len(g)}, a carried line at {t['gutters']} of them over {t['feet']} ft" + (": out {:.1f} / {:.1f} in, high {:.1f} / {:.1f} (50 / 80%)".format(*t["place"], *t["height"]) if t["place"] else "") + ("." if t["gutters"] >= 3 and t["feet"] >= 20 else ": under 3 gutters or 20 ft, NOT TOLD."))
    for name, G, k in (("A", C, c1), ("B", FB, FB["once"])) if roofs else ():
        if k.any():
            c = ED.beside_roof(G, k, np.zeros(len(k)), G["z"], EV.roof_at(*roofs)); cut(f"THE LIDAR'S ROOF EDGE beside {name}, a loose check, its own 4 in and 1 m squares beside it: none within 5 ft at {c['none']} of {int(k.sum())} ft; else the edge lies " + (" / ".join(f"{v:.0f}" for v in c["out"]) if c["out"] else "-") + " in off it out, " + (" / ".join(f"{v:.0f}" for v in c["high"]) if c["high"] else "-") + " high (50 / 80%). In no rule.")
    a_, b_ = rule_a(r, first), rule_b(b, first); say("--------------------------------------------------------------"); lot = "this walk" if stands else "the first lot" if first else "the second lot"; tail = lambda q: f" ({'; '.join(q[1])})" if q[1] else ""; cut(f"THE RULE, {lot}: A, CARRIED: {a_[0]}{tail(a_)}. {r['carried']} ft carried; borne {r['borne']} of {r['known']}; kinked {r['kinked']:.0f}, lines moved {r['moved']:.0f}, photos moved {r['photos']:.0f} of {r['put']} put down; hidden third {r['back']} of {r['hid']}. {len(walks) - len(void)} walks read, {len(void)} VOID" + (f" ({', '.join(void)})" if void else "") + ".")  # noqa: E731
    cut(f"THE RULE, {lot}: B, BY NAMES ALONE: {b_[0]}{tail(b_)}. {b['agreed']} ft two walks agree on, {b['moved']:.0f} with the walls moved, of {b['ask']} ft they could ask." + (" A STOP closes names on this grid, not the AR; and none is acted on before all three runs are read." if "STOP" in (a_[0], b_[0]) else "")); keep(out, dict(v=1, tool="carry", word=f"A {a_[0]}, B {b_[0]}", why=[a_[1], b_[1]], numbers=[r, b], void=void, walks=ids), V, J, FB, cn, Vs, walls); cut(f"{clock()} done.")
    if tell:
        tell(locals())
    return a_[0], b_[0]


def keep(out, head, V, J, FB, corners_, Vs=(), walls=()):
    """PRIVATE: edges in pieces of 4 ft at most [kind (depth, carried, between, names, deck), walk (-1 more than one), ends, n, ft the whole line has, photos for it, borne, past], stops [place, how], and by photo which pieces it is itself FOR; its time and camera as eave_edges.keep has them. Drawn by eave_look.py"""
    M, stops = [], []; on = {}; who = lambda k, i: on.setdefault(id(k), [k, []])[1].append(i)  # noqa: E731

    def cut4(v, cls):                             # a line's feet in order, with a class each -> pieces of one class, 4 ft at most
        q = []
        for f, c in zip(v, cls):
            q[-1][1].append(f) if q and q[-1][0] == c and f - q[-1][1][-1] == 1 and len(q[-1][1]) < 4 else q.append((c, [f]))
        return q
    for w, x, y in J:
        z = y["z"]; kn = set(x["feet"]); all_ = sorted(kn | set(y["f"])); gaps = set(y["gaps"])
        pieces = cut4(all_, ["depth" if q in kn else "between" if q in gaps else "carried" for q in all_]); stops += [dict(at=(x["a"] + v * FT * x["d"]).round(3).tolist(), n=x["n"][:2].round(4).tolist(), how=h, piece=p) for h, v, p in zip(y["ends"], (max(all_) + 1, min(all_)), (len(M) + len(pieces) - 1, len(M))) if h != "not borne"]
        for c, f in pieces:
            j = np.array(f) - z.fs[0]; s = y["sup"][:, j].sum(1); say_ = s * 2 >= np.maximum(1, (z.c[:, j] > 0).sum(1)); M.append(dict(kind=c, walk=int(w), ends=np.array([x["a"] + v * FT * x["d"] for v in (f[0], f[-1] + 1)]).round(3).tolist(), n=x["n"][:2].round(4).tolist(), line_ft=max(all_) - min(all_) + 1, known_ft=len(kn), photos=int(np.median(y["sup"][:, j].sum(0))), walks=int(np.median(y["F"][j])), borne=y["borne"]))
            for i in np.flatnonzero(say_):
                who(V.G[i], len(M) - 1)
    if FB is not None:
        for m, l in dict.fromkeys(zip(FB["wall"].tolist(), FB["line"].tolist())):  # noqa: E741
            i = np.flatnonzero((FB["wall"] == m) & (FB["line"] == l) & (FB["once"] | FB["deck"]))
            for c, f in cut4(FB["foot"][i].tolist(), ["deck" if FB["deck"][q] else "names" for q in i]):
                k = i[np.isin(FB["foot"][i], f)]; P = np.c_[FB["Q"][k], FB["z"][k]]; d = np.r_[FB["T"][k[0]], np.median(FB["slope"][k])]; d /= np.linalg.norm(d); n = np.r_[FB["N"][k[0]], 0.]; mid = P.mean(0); ws = sorted({w for q in k for w in FB["who"][q]}); tot = 0
                for w in ws:
                    c_, o, _, _ = Vs[w].see(P, d, n); y = (c_ == TURN) & (np.abs(np.nan_to_num(o)) <= WALL); tot += int(np.median(y.sum(0)))
                    for p in np.flatnonzero(y.sum(1) * 2 >= np.maximum(1, (c_ > 0).sum(1))):
                        who(Vs[w].G[p], len(M))
                M.append(dict(kind=c, walk=-1, ends=[(mid + s * len(f) / 2 * FT * d).round(3).tolist() for s in (-1, 1)], n=n[:2].round(4).tolist(), line_ft=len(i), known_ft=0, photos=tot, walks=len(ws), borne=True))
    wid = {id(p): int(w) for p, w in zip(V.G, V.walk)}; P = [dict(walk=wid[i], photo=p["name"], t=round(float(p["t"]), 1), cam=[round(float(v), 5) for v in (*p["C"], *np.ravel(p["R"]), *p["lens"], p["w"], p["h"])], on=sorted(set(q))) for i, (p, q) in on.items()]
    json.dump(dict(head, edges=M, stops=stops, corners=[np.round(p, 3).tolist() for p in corners_], photos=P), open(out + ".part", "w"), default=lambda v: v.item()); os.replace(out + ".part", out)


# ---------------------------------------------------------------- live: the lines for the map (docs/TWIN-TUNING.md 6.87)

def map_line(V, x, own, E, at, W):
    """One line whole, by foot from its end a: 6.84's feet and what the photos carry on -> its two ends and by foot its class, whether building stands on over it, photos and walks for it, votes for what is past it, how far in a held wall stands (m; nan none). own, at: the line's walk and where the photos of its edge points E stand, in V"""
    y = Known(V, x["a"], x["d"], x["n"], x["feet"]); fs = y.fs; y = y.carry(own); kn = {f: bool(o) for f, o in zip(x["feet"], x["on"])}; put = y["f"] if EDGES_CARRIED else []; gaps = set(y["gaps"]); f = np.array(sorted({*kn, *put})); X = points(x, f); r = E[x["rows"]]; u = np.floor((r[:, EE.X_] - x["a"]) @ x["d"] / FT); j = f - fs[0]; sup = y["sup"][:, j]; ph, ws = sup.sum(0), y["F"][j].copy()
    for m, q in enumerate(f):
        if q in kn:                               # (a measured foot has the photos that gave its depth besides those whose names bear it, and its own walk's voice by its depth, whatever the names say)
            i = at[np.unique(r[np.abs(u - q) <= 1, EE.P_]).astype(int)]; s = sup[:, m].copy(); s[i[i >= 0]] = True; ph[m] = s.sum() + (i < 0).sum(); ws[m] += y["mine"][j[m]] < 1
    was = {*kn, *y["f"]}; whole = min(was) == f[0], max(was) == f[-1]; ends = [{"end": "ends", "aside": "steps aside", "reach": "reach"}.get(e, "not told") if w else "not told" for e, w in zip(y["ends"][::-1], whole)]      # (carry says the end up the line first; a line not borne was not followed, and one whose carried feet are held back ends nowhere)
    votes = past_by(V, X, x["d"], x["n"]); bare = np.array([q in kn for q in f]) & ~votes.any(1); votes[bare, x["past"]] = 1      # (a measured foot at which no name ends: what 6.84 saw past its line)
    return dict(x=x, f=f, X=X, ends=ends, borne=y["borne"], cls=["depth" if q in kn else "between" if q in gaps else "carried" for q in f], on=[kn.get(q, False) for q in f], photos=ph, walks=ws, past=votes, wall=wall_in(W, X, x["n"]), beside=[None] * len(f))


def wall_in(W, X, n):
    """Straight in from each foot of an edge -> m to the nearest wall the walks hold and name a building, standing under it, that faces within 20 degrees of the way the edge does; 3.6 ft at most, 6 in the other way at most (a wall's own place is inches out: 0); nan none"""
    out = np.full(len(X), np.nan)
    if W is None or not len(W["Q"]):
        return out
    k = (W["word"] == 1) & (W["N"] @ n[:2] > math.cos(math.radians(20))); Q, T, N, low = (W[v][k] for v in ("Q", "T", "N", "low")); c = N @ n[:2]
    for i, p in enumerate(X) if k.any() else ():
        q = p[:2] - Q; t = (q * N).sum(1) / c; ok = (np.abs(((q - t[:, None] * n[:2]) * T).sum(1)) < .75 * FT) & (t > -.5 * FT) & (t <= HELD) & (low < p[2])
        if ok.any():
            out[i] = max(0., t[ok][np.abs(t[ok]).argmin()])
    return out


def beside(A, B):
    """Two lines that face alike (20 degrees), over the same foot: 12 in high or less apart and 14 in out or more, 3 ft at most (farther it is another roof, as 6.85 (5) has it) -> which feet of A, and how far off B is there (m)"""
    x, y = A["x"], B["x"]; off = np.full(len(A["f"]), np.nan)
    if x["n"] @ y["n"] < math.cos(math.radians(20)):
        return off
    h = x["d"][:2] / np.linalg.norm(x["d"][:2]); t = (A["X"][:, :2] - y["a"][:2]) @ h / (y["d"][:2] @ h); q = y["a"] + t[:, None] * y["d"] - A["X"]; o = np.abs(q @ x["n"]); k = np.isin(np.floor(t / FT + 1e-6), B["f"]) & (np.abs(q[:, 2]) <= SAME[0]) & (o >= SAME[1] - 1e-6) & (o <= SAME[2]); off[k] = o[k]; return off


def by_ties(raws, ids, up, graphs):
    """WHICH WALKS NOT LAID STAND WELL ALL THE SAME (6.87 (18)), by the proof of the solves in these folders (walk_graph.py's graph.json, and beside it each walk's file as it was asked): the reference put it, and by ties to laid walks that no placing of it saw it stands as near as 6.80 B asks, where it and they still stand.
    -> {walk: (moments) -> how far off its part's ties stand, in; nan: not told}, and by walk not laid what is to be said of its parts. Whatever is not there, not whole or not of these places is not told"""
    import walk_graph as WG

    def read(*f):
        try:
            v = json.load(open(os.path.join(*f))); return v if isinstance(v, dict) else None
        except (OSError, ValueError):
            return None
    def bare(o):
        """A walk's file as its solve was asked of it: without the words that say what came of that, and without tonight's marks of a stretch the other walks say no to (apart.mjs `lifted`, 6.94), which move nothing"""
        o = {k: v for k, v in o.items() if k not in ("refused", "out", "believed")}
        if any(w.get("apart") for w in o.get("windows") or []):
            o["windows"] = [{k: v for k, v in w.items() if k not in ("none", "apart")} if w.get("apart") else w for w in o["windows"] if w.get("apart") != "edge"]; o.update(fallback=o.pop("fallbackWas")) if "fallbackWas" in o else None
        return o
    now = [read(r, "onref.json") or {} for r in raws]; got, said = {}, {}; laid = [o.get("by") == "the walks together" and not o.get("out") and not o.get("refused") and any(x.get("sd") is not None for x in o.get("windows") or []) for o in now]  # noqa: E731

    def stood(g, i):
        """Is walk i where that solve was asked of it? Its file there is today's own, marked so, when it was not moved (the bench keeps what it was asked of as start-<walk>.json)"""
        o = read(g, f"start-{ids[i]}.json"); o = o if o is not None else (lambda f: f if f and (f.get("refused") or f.get("out")) else None)(read(g, f"graph-{ids[i]}.json")); return o is not None and bare(o) == bare(now[i])

    def of(g, x):
        """One part by one solve -> how far its ties to laid stretches of other walks stand apart, in, or why it is not told"""
        d = x["proof"] and x["proof"]["laid"]     # (its ties whose other end an update has laid: a laid walk has stretches nobody laid too, and those vouch for nothing)
        if not d:
            return "no tie to a stretch that is laid"
        if min(d["bunches"] - WG.VOTED[0], d["spells"] - WG.VOTED[1], d["places"] - WG.VOTED[2]) < 0:
            return f"too few ties to laid stretches ({d['bunches']} bunches, {d['spells']} spells, {d['places']} places)"
        if not 0 <= d["today"] <= STAND:
            return f"its ties stand {d['today']:.1f} in apart"
        j = [ids.index(w) for w in d["to"] if w in ids]
        if not j or len(j) < len(d["to"]) or not all(laid[k] for k in j):
            return "tied to a walk that is not among these" if len(j) < len(d["to"]) else "tied to a walk that is not laid"
        return float(d["today"]) if all(stood(g, k) for k in j) else "a walk it is tied to was moved since"
    told = [(g, read(g, "graph.json")) for g in graphs]; told = [(g, G) for g, G in told if G is not None]
    for i, w in enumerate(ids):
        if laid[i] or not now[i].get("windows"):
            continue
        if now[i].get("by") != "the reference" or up.get(raws[i]) is None or not told:
            said[i] = "not told: " + ("the reference did not put it" if now[i].get("by") != "the reference" else "its heights could not be set on the others'" if told else "no proof of tonight's laying"); continue
        by = []                                   # (a solve at a time: part -> its first and last second, and `of`)
        for g, G in told:
            try:
                here = stood(g, i); by.append({x["part"]: (tuple(float(v) for v in x["at"]), of(g, x) if here else "it was moved since") for x in G["parts"] if x["walk"] == w})
            except (KeyError, TypeError, ValueError, IndexError):
                by.append({})                     # (a graph.json that lacks what is asked of it, one made before 2026-12-28 for example)
        parts = {}
        for p in {p for q in by for p in q}:
            v = [q[p] for q in by if p in q]; no = [n for _, n in v if isinstance(n, str)]; parts[p] = v[0][0], no[0] if no else "not every solve has numbers of it" if len(v) < len(by) or len({t for t, _ in v}) > 1 else max(n for _, n in v)
        said[i] = "; ".join(f"part {p} " + (f"stands, its ties {v:.1f} in off in the middle" if isinstance(v, float) else f"not told: {v}") for p, (_, v) in sorted(parts.items())) or "not told: the solves have no numbers of it"
        if any(isinstance(v, float) for _, v in parts.values()):
            A = np.array([a for a, _ in parts.values()]); N = np.array([v if isinstance(v, float) else np.nan for _, v in parts.values()])

            def off(t, A=A, N=N, raw=raws[i], win=now[i]["windows"]):
                t = np.asarray(t, float); far = np.maximum(A[:, 0] - t[:, None], t[:, None] - A[:, 1]); k = far.argmin(1); return np.where((far.min(1) < .5) & EV.stands_at(raw, win, t), N[k], np.nan)      # (within half a second of the part, as the graph hangs a tie on it; and of a stretch that matched the reference itself)
            got[i] = off
    return got, said


def map_file(ids, V, K, apart, Es, W, soil, on_way=lambda s: None, off=lambda w, x: math.nan):
    """-> the file's lines and corners (6.87 (3)). K: the laid lines [(walk, line)]; apart: [(walk, its photos not laid, their lines)]; each is carried once, and none is dropped. off: how far off (in) the ties say a line of a walk not laid stands, nan not told (6.87 (18)): a word on the line, read by nothing here"""
    A = [dict(map_line(V, x, w, *Es[w, True], W), walk=w, laid=True) for w, x in K if not on_way("carrying on")] + [dict(map_line(U, x, 0, *Es[w, False], W), walk=w, laid=False, off=off(w, x)) for w, U, X in apart for x in X if x["name"] == 1 and x["hang"] >= EE.HANG and not x["on"].all() and not on_way("carrying on, the walks not laid")]; n = {}; mm = lambda v: [round(float(q), 3) if math.isfinite(q) else None for q in v]; r4 = lambda v: round(float(v), 4) + 0.  # noqa: E731
    for a in A:
        n[a["walk"]] = n.get(a["walk"], 0) + 1; a["id"] = f"{ids[a['walk']]}:{n[a['walk']]}"
    for a in A:                                   # (only among the laid: a walk that stands nowhere for certain puts no line of another's in dispute; nor does one that stands by its ties, 8 in off in the middle at most where a dispute begins at 14, and at a height the lidar's ground gave it)
        O = [(b["id"], beside(a, b)) for b in A if b is not a and a["laid"] and b["laid"]]; D = np.array([o for _, o in O]).reshape(-1, len(a["f"]))
        for i in np.flatnonzero(np.isfinite(D).any(0)):
            a["beside"][i] = O[int(np.nanargmin(D[:, i]))][0]
    out = []
    for a in A:
        x, f = a["x"], a["f"]; P = x["a"] + np.array([[f[0]], [f[-1] + 1]]) * FT * x["d"]; way = [(a["cls"][i], a["on"][i], a["beside"][i], bool(np.isfinite(a["wall"][i]))) for i in range(len(f))]; cut = np.flatnonzero([i == 0 or way[i] != way[i - 1] or f[i] - f[i - 1] > 1 for i in range(len(f))]); runs = []
        for i, j in zip(cut, [*cut[1:], len(f)]):
            q = slice(i, j); cls, on, by, held = way[i]; mid = lambda v: float(np.median(v[q])); runs.append({"cls": cls, "from": int(f[i] - f[0]), "to": int(f[j - 1] - f[0]) + 1, "photos": int(mid(a["photos"])), "walks": int(mid(a["walks"])), "past": PAST[EE.most_of(np.repeat(np.arange(8), a["past"][q].sum(0)))], "wall_in": round(mid(a["wall"]), 3) if held else None, "beside": by, **({"wallOver": True} if on else {})})  # noqa: E731
        out.append(dict(id=a["id"], walk=ids[a["walk"]], laid=a["laid"], **(dict(stands="ties", tie_in=round(a["off"], 1)) if math.isfinite(a.get("off", math.nan)) else {}), borne=a["borne"], a=mm(P[0]), b=mm(P[1]), over=mm(P[:, 2] - soil[a["walk"]](P[:, :2])), out=[r4(v) for v in x["n"][:2]], slope=r4(x["d"][2] / math.hypot(*x["d"][:2])), ends=a["ends"], doubt_in=[round(float(v / IN), 1) for v in x["doubt"]], runs=runs))
    return out, [mm(p) for p in corners([(a["x"], (int(a["f"][0]), int(a["f"][-1]))) for a in A if a["laid"]])]


def feet_of(lines, cls=None):
    """Ft of runs in a file's lines, of one class or of all"""
    return sum(r["to"] - r["from"] for x in lines for r in x["runs"] if cls in (None, r["cls"]))


def no_sky(_):
    """In sky_open.one_photo's place for `live`: no photo's sky is worked out"""
    return None


def live(out, made, walks, jobs=4, say=say, graphs=()):
    """6.87 (4): `run`'s own steps as far as the known lines, each carried on once, and the lines written for the map; the last line of the log is the one the update shows. No file is left when nothing could be read, or when it fails: the map then keeps what it had"""
    import datetime

    import sky_open as SO
    assert not EV.STANDS, "a walk let in by name"; t0 = time.time(); clock = lambda: f"[{time.time() - t0:4.0f} s]"; ids = [os.path.basename(os.path.normpath(w[0])).replace("raw-", "") for w in walks]; cut = lambda s: say(s if len(s) < 890 else s[:885] + " ..."); last = [time.time()]  # noqa: E731
    cut("THE WALKS' ROOF EDGES FOR THE MAP (docs/TWIN-TUNING.md 6.87): lines the phone's depth holds, carried on by where the building's name ends. No lidar and no twin makes, moves or drops one.")
    if os.path.exists(out):                       # (an old answer is not to be taken for tonight's)
        os.remove(out)

    def on_way(s):
        if time.time() - last[0] > 120:
            last[0] = time.time(); cut(f"{clock()} {s}")
    was = SO.one_photo; SO.one_photo = no_sky     # (edges.py's held reads where each photo's sky lies too, half a second of a core a photo; the walls, their names and the walks' heights, which are what is wanted of it here, use none of that and come out the same)
    try:
        _, up, W, _, _, _, parts, Es, all_, apart, _, cap, soil, when = found(ids, made, walks, jobs, lambda s: None if "the sky's colour" in s or "EACH PHOTO AGAINST" in s else cut(s), clock, t0)
    finally:
        SO.one_photo = was
    if not all_ and not apart:
        cut("ROOF EDGES FOR THE MAP: VOID. No photo with names could be read; nothing is said of roof edges, and no file is written."); raise SystemExit(1)
    F, L, _, _, _, K, _ = known(parts); V = Eyes([p for _, q in all_ for p in q], np.concatenate([[w] * len(q) for w, q in all_])) if all_ else None; cut(f"{clock()} {sum(len(q) for _, q in all_):,} laid photos with names, of {len(all_)} walks; {len(K)} laid lines to carry on." + (" A CAP ON LINES WAS REACHED in the search: there may be more." if cap else ""))
    ties, told = by_ties([w[0] for w in walks], ids, up, graphs); off = lambda w, x: float(np.max(ties[w](when[w, False][np.asarray(x["photos"], int)]))) if w in ties and len(x["photos"]) else math.nan; lines, cn = map_file(ids, V, K, apart, Es, W, soil, on_way, off)      # (every photo that gave the line its depth: one that is not told, and the line is not)  # noqa: E731
    # NOTHING LOST: every foot of every line with a roof's edge in it, counted again from the search's own list
    i = [m for m in range(len(L)) if F["roof"][F["wall"] == m].any()]; had = int(np.isin(F["wall"], i).sum()); depth, carried, bridged = (feet_of(lines, c) for c in ("depth", "carried", "between")); assert len(i) == len(lines) and had == depth, f"the search found {had} ft on {len(i)} lines, and the file has {depth} on {len(lines)}"
    under = F["deep"] & ~np.isin(F["wall"], i); stand = [x for x in lines if x.get("stands")]; loose = [x for x in lines if not x["laid"] and x not in stand]; dispute = sum(r["to"] - r["from"] for x in lines for r in x["runs"] if r["beside"]); ft = lambda q: sum(r["to"] - r["from"] for x in lines for r in x["runs"] if q(x, r))  # noqa: E731
    # (a walk none of whose depth could be read tonight was not asked: said, so that the lines the map has of it are not taken for lines it no longer sees; surfaces-keep.mjs mergedEdges)
    asked = {w for w, _ in Es}; unread = [ids[w] for w in range(len(walks)) if w not in asked]
    json.dump(dict(v=1, zero="the lidar's own metres", by="the walks", at=datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"), rule="6.85 A", lines=lines, corners=cn, **({"unread": unread} if unread else {})), open(out + ".part", "w"), separators=(",", ":"), allow_nan=False, default=lambda v: v.item()); os.replace(out + ".part", out)
    cut(f"{clock()} BY WALK, lines / ft: " + (", ".join(f"{w} {sum(x['walk'] == w for x in lines)} / {feet_of([x for x in lines if x['walk'] == w])}{'' if any(x['laid'] for x in lines if x['walk'] == w) else ' (stands by its ties)' if all(x.get('stands') for x in lines if x['walk'] == w) else ' (not laid)'}" for w in dict.fromkeys(x["walk"] for x in lines)) or "none") + (f"; no depth of theirs to search: {', '.join(unread)}" if unread else "") + f". Not borne by the photos {sum(not x['borne'] for x in lines)} lines, {feet_of([x for x in lines if not x['borne']])} ft; building stands on over {ft(lambda x, r: r.get('wallOver'))} ft; past it a deck or a pergola {ft(lambda x, r: r['past'] == 'deck')}; over a wall the walks hold {ft(lambda x, r: r['wall_in'] is not None)}; corners told {len(cn)}. Left on the owner's photos and not here, a wall standing on over the whole of the line: {int(under.sum())} ft. The file: {os.path.getsize(out) / 1024:.1f} KB." + ("" if EDGES_CARRIED else " THE CARRIED FEET ARE HELD BACK (EDGES_CARRIED)."))
    for i, s in told.items():
        cut(f"NOT LAID, AND WHERE IT STANDS (6.87 (18)): walk {ids[i]}: {s}. Of its lines {sum(x in stand for x in lines if x['walk'] == ids[i])} stand by them, {sum(x in loose for x in lines if x['walk'] == ids[i])} do not.")
    also = f", and {len(stand)} ({feet_of(stand)} ft) of walks not laid that stand well where they are, by their photo ties to the laid ones ({max(x['tie_in'] for x in stand):.1f} in off in the middle at most)" if stand else ""      # (by itself: a quote within the same quote is no Python 3.11, and the map's update runs on that)
    cut(f"ROOF EDGES FOR THE MAP: {len(lines)} lines, {depth} ft measured, {carried} ft carried on, {bridged} ft bridged; of these {len(loose)} lines ({feet_of(loose)} ft) of walks not laid{also}; {dispute} ft in disagreement; none dropped."); return lines


def main(a, say=say):
    import argparse
    if a[:1] == ["--selftest"]:
        import eave_carry_yard
        return eave_carry_yard.selftest(*a[1:])
    if a[:1] == ["live"]:
        bad = [v for v in a if v.split("=")[0] in ("--roofs", "--twin", "--stands", "--first")]
        if bad:                                   # (so that no lidar roof and no twin can be an input of what goes to the map, and no walk is let in by name)
            raise SystemExit(f"live takes no {bad[0].split('=')[0]}: the map's roof edges are the walks' alone (docs/TWIN-TUNING.md 6.87 (4))")
        p = argparse.ArgumentParser(prog="eave_carry.py live", description="see the head of this file", allow_abbrev=False); p.add_argument("out"); p.add_argument("made"); p.add_argument("--walk", nargs=3, action="append", required=True); p.add_argument("--graph", action="append", default=[]); p.add_argument("--jobs", type=int, default=4); o = p.parse_args(a[1:]); return live(o.out, o.made, o.walk, o.jobs, say, o.graph)
    p = argparse.ArgumentParser(prog="eave_carry.py", description="see the head of this file"); p.add_argument("run", choices=["run"]); p.add_argument("out"); p.add_argument("made"); p.add_argument("--walk", nargs=3, action="append", required=True); p.add_argument("--roofs", nargs=2); p.add_argument("--twin", nargs=2); p.add_argument("--stands"); p.add_argument("--first", action="store_true"); p.add_argument("--jobs", type=int, default=4); o = p.parse_args(a)
    run(o.out, o.made, o.walk, o.roofs, o.twin, o.stands, o.first, o.jobs, say)


if __name__ == "__main__":
    main(sys.argv[1:])
