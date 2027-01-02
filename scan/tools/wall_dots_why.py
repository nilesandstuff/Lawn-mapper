#!/usr/bin/env python3
"""
WHY THE 3D VIEW'S WALL DOTS STAND OFF THE TWIN'S WALLS: A PRINT, NO MEND (core session, 2026-12-31; docs/TWIN-TUNING.md 6.114: every number here is fixed there, before any run on a lot). Bench only, second lot only. The twin judges and is no input to any map; no lidar is read;
nothing is dropped, moved or drawn otherwise.

  why(maps, T, M)            what tune_dots.py calls after its usual print (task `dots`, no word of its own): lines W0 to W9 a map, then THE WORDS. If it fails, it says so in one line and the usual print stands
  why(.., A=, looks=)        the same from `surface=yes`, where both captures' air is there (W2 then tells empty air too) and, in a map made since this was written, each dot's own look (W7: range, filled depth, spell, the camera's place)
  python -I scan/tools/wall_dots_why.py --selftest      made-up yards with one cause planted in each, what it cannot tell, and mixtures (55 seconds)
  python -I scan/tools/wall_dots_why.py big [dots]      how long and how much memory at a lot's size

d: how far a dot stands off the twin's wall along the wall's normal, inches, + toward where the cameras stood; within the wall's own relief it is 0 (tune_dots.held()). PEAK: the middle of the densest 6 in, then twice the median within 12 in of it: where a wall is drawn, whatever haze lies about it.
"""
import os
import re
import sys
import time
import warnings

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402

FT, IN = .3048, .0254
FAR, OLD, ON = 60., 36., 4.                                        # in: how far this print looks; how far tune_dots.held() does; on a thing
WIDE, WITHIN, SET = 6., 12., 30                                    # in, in, dots: PEAK
WALL, PAIR, SQUARE, PLACES = 200, 50, 5, 20                        # dots: a wall is told; a walk on a wall; a square foot of wall. Walks-on-walls W3 needs
WALLS, DRAWS, SECONDS = 10, 400, 100                               # walls that must be told; walls drawn anew; the most this print takes, all maps together
R1, R2, R3, R3_OTHERS, R3_NULL, R3_SQ, R3_FIELD = 1.30, (.15, .40), .85, .90, .97, .90, .75
R4_FAR, R4_FILL, R4_N, R4_LEAN, R4_WANDER, R4_APART = 1.5, 1.4, 1000, 3., 4., 2.
R5_MID, R5_THICK, R5_HALF, R5_FULL, R6_SHIFT, R6_LEFT, R6_KNOWN, R7, BILL, FINE = 4., 18., .70, .80, 3., .5, 1.3, 25., 15., 4.
NEAR2, PLACE, TWICE, SHEET, ADDS, HALVES, SHORT = 15, (.5, .7), .5, .10, (.8, 1.25), 12, 24.      # walks-on-walls seen from under 10 ft that must be told; how far those stand off beside all: the depth's, a place; the part of the dots on walls two walks saw; a second sheet; what the bill's parts must add to; halves of the walls it is told on again; in: the shorter reach
THINGS = ("a rubbed-out place", "ON THE WALL", "labelled a floor or a roof from under", "on another thing of the twin", "at the wall's foot, top or end", "something unnamed stands there", "seen empty", "behind the wall", "before it")
WALL_S, WALK_S, SPELL_S, STRETCH_S, ALIKE_S, DEPTH_S, HAZE_S, OTHER_S = "a wall's middle", "a walk on that wall", "a spell of walking", "a stretch by one walk", "a stretch by all walks alike", "range and filled depth", "haze and strays", "other things than the wall"
OTHERS = ("a wall", "ground, deck or step", "an eave", "a trunk")
HAZIER = "FAR OR FILLED LOOKS ARE HAZIER (the depth's scatter, or only more looks), their middles not shown to stand apart"
BANDS = ("under 10 ft", "10-20", "past 20")
p3 = lambda v: " / ".join(f"{x:.1f}" for x in np.percentile(v, (50, 80, 95))) if len(v) >= 50 else "too few"  # noqa: E731
at80 = lambda v: float(np.percentile(v, 80)) if len(v) else np.nan  # noqa: E731
pc = lambda a, b: f"{100 * a / b:.0f}%" if b else "none"  # noqa: E731


# ---------------------------------------------------------------- the middle of a drawn wall

def peak_of(x):
    """x sorted"""
    mid = lambda a, b: (x[(a + b - 1) // 2] + x[(a + b) // 2]) / 2; j = np.searchsorted(x, x + WIDE, "right"); n = j - np.arange(len(x)); i = np.flatnonzero(n == n.max()); i = i[len(i) // 2]; m = mid(i, j[i])  # noqa: E731
    for _ in range(2):
        m = mid(*np.searchsorted(x, (m - WITHIN, m + WITHIN)))
    return float(m)


def peaks(key, x, least=SET):
    """-> the keys, the PEAK of each (nan under `least` rows), each row's place among the keys, how many rows each has"""
    u, i, n = np.unique(key, return_inverse=True, return_counts=True); i = i.ravel(); s = x[np.lexsort((x, i))]; st = np.cumsum(n) - n; return u, np.array([peak_of(s[a:a + b]) if b >= least else np.nan for a, b in zip(st, n)]), i, n


def even(d):
    """How much of what lies within 36 in is spread evenly before and behind the wall, by the level 24 to 36 in off, carried through under it -> before, behind, together, shares"""
    n = max(1, (np.abs(d) < OLD).sum()); a, b = (((k * d >= 24) & (k * d < 36)).sum() * 3 / n for k in (1, -1)); return a, b, a + b


# ---------------------------------------------------------------- what stands where

def walls_of(T):
    from tune_clean import PHANTOM
    return np.flatnonzero(T.may("wall", "wall_place") & (T.T["f"]["mark"] != PHANTOM))


def foot(T, f, Y, reach):
    """Of the places Y those that stand before or behind a seen cell of face f, within `reach` metres -> rows, u, v (m), cell, d (m, the cell's own relief taken off)"""
    from tune_clean import FACE, SQ, on_face
    F, C = T.T["f"], T.T["c"]; k = np.flatnonzero(((Y - F["centre"][f]) ** 2).sum(1) < (np.hypot(F["half_l"][f], F["half_h"][f]) + reach) ** 2); u, v, d = on_face(F, f, Y[k]); a, b = np.floor(u / SQ).astype(int), np.floor(v / SQ).astype(int); q = (a >= 0) & (a < F["nu"][f]) & (b >= 0) & (b < F["nv"][f]); k, u, v, d = k[q], u[q], v[q], d[q]; c = T._cells[f] + a[q] * F["nv"][f] + b[q]
    d = d - np.clip(d, C["lo"][c], C["hi"][c]); q = (C["state"][c] == FACE) & (np.abs(d) < reach); return k[q], u[q], v[q], c[q], d[q]


def near_walls(T, Y, reach):
    """tune_dots.held()'s own way of giving a dot to a wall, its reach as asked for -> dict(who: the face or -1, d: in, u, v: m)"""
    n = len(Y); R = dict(who=np.full(n, -1), d=np.full(n, np.inf), u=np.zeros(n), v=np.zeros(n))
    for f in walls_of(T):
        k, u, v, _, d = foot(T, f, Y, reach); w = np.abs(d) / IN < np.abs(R["d"][k]); k = k[w]; R["who"][k], R["d"][k], R["u"][k], R["v"][k] = f, d[w] / IN, u[w], v[w]
    return R


def edge(T, who, u, v):
    """The outer foot of a wall's rectangle: its foot, its top, its ends. A wall under 5 ft one way has no such edge that way, or nothing of it would be left"""
    from tune_clean import SQ
    F = T.T["f"]; nu, nv = F["nu"][who], F["nv"][who]; return (nu >= 5) & ((u < SQ) | (u > (nu - 1) * SQ)) | (nv >= 5) & ((v < SQ) | (v > (nv - 1) * SQ))


def other_thing(T, Y, who):
    """Whether a place lies within 4 in of another thing of the clean twin than its own wall: 0 none, else 1 + its kind in OTHERS. The lock box's things are not asked"""
    from tune_clean import LOCK, PHANTOM
    out = np.zeros(len(Y), np.uint8); F, G = T.T["f"], T.T["g"]; r = ON * IN; t = T.T.get("t"); e = T.T.get("e")
    for i in range(len(t["r"]) if t else 0):
        if t["fold"][i] != LOCK:
            y = Y - t["foot"][i]; h = y @ t["dir"][i]; out[(h > 0) & (h < t["h1"][i] + r) & (((y - h[:, None] * t["dir"][i]) ** 2).sum(1) < (t["r"][i] + r) ** 2)] = 4
    for i in range(len(e["a"]) if e else 0):      # (the gutter's strip, 1 ft high, and back from it to the wall it hangs over: the soffit)
        if e["fold"][i] != LOCK:
            al = e["b"][i] - e["a"][i]; L = np.linalg.norm(al); y = Y - e["a"][i]; s, d = y @ (al / L), y @ e["normal"][i]; out[(s > -r) & (s < L + r) & (np.abs(y[:, 1]) < .5 * FT + r) & (d < r) & (d > -np.clip(np.nan_to_num(float(e["over"][i])), 0, 3 * FT) - r)] = 3
    g = T.ground_at(Y); k = np.abs(np.nan_to_num(g["err"], nan=9.)) <= r; k[k] = G["fold"][g["id"][k]] != LOCK; out[k] = 2
    for f in np.flatnonzero((F["mark"] != PHANTOM) & (F["fold"] != LOCK)):
        k = foot(T, f, Y, r)[0]; out[k[who[k] != f]] = 1
    return out


def thing_of(T, Y, R, mid, kind, A):
    """W2: each place's class in THINGS, the first that fits, and which other thing"""
    d, who = R["d"], R["who"]; on = np.abs(d - mid[who]) <= ON; o = other_thing(T, Y, who); c = np.where(d < 0, 7, 8)
    if A is not None:      # (within 10 in of the wall's own plane the boxes that stand are the wall's: nothing is asked there)
        import tune_dots as TD
        k = np.flatnonzero(np.abs(d) > 10); s = TD.stand(Y[k], A, ON * IN); c[k[TD.stand(Y[k], A, 0.) == 2]] = 6; c[k[s == 1]] = 5
    c[edge(T, who, R["u"], R["v"]) & (np.abs(d - mid[who]) > 10)] = 4; c[o > 0] = 3      # (nearer than 10 in it is as like to be the wall itself, turned or bowed)
    if kind is not None:
        c[np.isin(kind, (9, 10))] = 2
    c[on] = 1; c[T.silent(Y)] = 0; return c, o


def spread_even(T, who, n=100000, seed=1):
    """Places strewn evenly before and behind the seen feet of each wall, as many a wall as it has dots: what haze alone would give the classes"""
    from tune_clean import FACE, SQ, place_of
    r = np.random.default_rng(seed); F, C = T.T["f"], T.T["c"]; Y = []
    for f, m in zip(*np.unique(who, return_counts=True)):
        a, b = T._cells[f], T._cells[f + 1]; c = np.flatnonzero(C["state"][a:b] == FACE); k = int(np.ceil(n * m / len(who))); c = c[r.integers(0, len(c), k)]; nv = F["nv"][f]; Y.append(place_of(F, f, (c // nv + r.random(k)) * SQ, (c % nv + r.random(k)) * SQ, r.uniform(-OLD, OLD, k) * IN))
    return np.concatenate(Y)


def beyond_even(c, d, c0, d0):
    """How many dots of the classes 3, 4 and 5 there are beyond what haze of the same depth, strewn evenly over the wall, would put there: in each 6 in step of d the dots in the open tell how thick it lies -> their number, and the sum of their d squared"""
    s, s0 = (np.clip(np.floor((x + OLD) / 6), 0, 11).astype(int) for x in (d, d0)); at = lambda c, s, *k: np.bincount(s[np.isin(c, k)], minlength=12).astype(float)  # noqa: E731
    n, m = at(c, s, 6, 7, 8), at(c0, s0, 6, 7, 8); rho = np.where(m >= 20, n / np.maximum(m, 1), n.sum() / max(1, m.sum())); out = np.zeros(2)
    for k in (3, 4, 5):      # (each by itself: fewer dots than haze would give at the wall's edge make up for none on another thing)
        more = at(c, s, k) - rho * at(c0, s0, k); out += [max(0., more.sum()), max(0., (more * np.bincount(s[c == k], d[c == k] ** 2, 12) / np.maximum(1, at(c, s, k))).sum())]
    return float(out[0]), float(out[1])


# ---------------------------------------------------------------- the walks

def one_shift(N, y):
    """The one shift that best explains walls standing y off along their normals N, a wall of its own fault counting little"""
    w = np.ones(len(y)); s = np.zeros(N.shape[1])
    for _ in range(10):
        s = np.linalg.solve((N * w[:, None]).T @ N + .1 * np.eye(N.shape[1]), (N * w[:, None]).T @ y); r = np.abs(y - N @ s); w = 1 / np.maximum(1, r / max(2.2 * np.median(r), .2))
    return s


def table(q, f, x, W, F, least=SET):
    """The PEAK of each walk on each wall, nan where it has under `least` dots"""
    out = np.full(W * F, np.nan); u, p, _, _ = peaks(q * F + f, x, least); out[u] = p; return out.reshape(W, F)


def middle(P):
    """The middle of the walks' PEAKs, one vote a walk"""
    ok = np.isfinite(P).any(0); m = np.full(P.shape[1:], np.nan); m[ok] = np.nanmedian(P[:, ok], 0); return m


def numbers(d, q, f, st, half, W, F, NM, from_twin):
    """What is to be taken off each dot, told on the other half of the squares: {one shift a walk, one number a walk a wall, one a walk a 6 ft stretch}. from_twin: as the twin has it (a ceiling: no map may do it); else less the middle of all the walks on that wall (what a cure would have)"""
    out = {k: np.zeros(len(d)) for k in ("shift", "wall", "stretch")}; S = int(st.max(initial=0)) + 1; raw = {}
    for h in (0, 1):
        L, t = half == h, half != h; P = table(q[L], f[L], d[L], W, F); Z = table(q[L], f[L] * S + st[L], d[L], W, F * S); wall = np.full(F, np.nan); u, p, _, _ = peaks(f[L], d[L]); wall[u] = p; a, b = (0., 0.) if from_twin else (middle(P), middle(Z)); C, D = P - a, Z - b; raw[h] = C
        c = C[q[t], f[t]]; miss = np.nan_to_num(wall)[f[t]] if from_twin else 0.; out["wall"][t] = np.where(np.isfinite(c), c, miss); z = D[q[t], f[t] * S + st[t]]; z = z if from_twin else np.where(np.isfinite(b[f[t] * S + st[t]]) & (np.isfinite(Z).sum(0) > 1)[f[t] * S + st[t]], z, np.nan); out["stretch"][t] = np.where(np.isfinite(z), z, out["wall"][t]); sh = np.zeros((W, F))
        for w in range(W):
            k = np.flatnonzero(np.isfinite(C[w]))
            for x in k if len(k) > 3 else ():      # (learnt on the walk's other walls, three at the least: two numbers a walk fit any few walls they are learnt from)
                o = k[k != x]; sh[w, x] = one_shift(NM[o], C[w, o]) @ NM[x]
        out["shift"][t] = sh[q[t], f[t]]
    return out, raw


def left(d, c, f, half, F):
    """How far each dot stands off its wall's PEAK once c is taken off it, the PEAK told on the other half of the squares"""
    x = d - c; e = np.zeros(len(d))
    for h in (0, 1):
        L, t = half == h, half != h; m = np.full(F, np.nan); u, p, _, _ = peaks(f[L], x[L]); m[u] = p; u, p, _, _ = peaks(f, x, 1); g = np.zeros(F); g[u] = p; m = np.where(np.isfinite(m), m, g); e[t] = np.abs(x[t] - m[f[t]])
    return e


def sure(z):
    """The middle of one number a wall, and whether it is more than chance: 8 walls, and three times its own error (five groups are asked at once)"""
    return (float(np.median(z)), len(z) >= 8 and abs(np.median(z)) >= 3 * 1.86 * np.median(np.abs(z - np.median(z))) / np.sqrt(len(z))) if len(z) else (np.nan, False)


def foretold(P, NM, where, half_l):
    """W3 (iv): each walk's number on a wall (less the middle of the walks there) foretold by one shift a walk, all of them told together on the other walls within 20 ft of which one at least faces its way or the other, each wall's own middle left free -> the numbers, and what is left of them"""
    a, b, ok = [], [], np.isfinite(P); C = P - middle(P)
    for f in np.flatnonzero(ok.sum(0) > 1):
        g = np.flatnonzero((np.hypot(*(where - where[f]).T) - half_l - half_l[f] < 20 * FT) & (ok.sum(0) > 1)); g = g[g != f]; q, o = np.nonzero(ok[:, g]); W = len(P); A = np.zeros((len(q), 2 * W + len(g))); r = np.arange(len(q))
        if not len(q):
            continue
        A[r, 2 * q], A[r, 2 * q + 1], A[r, 2 * W + o] = NM[g[o], 0], NM[g[o], 1], 1; s = np.linalg.solve(A.T @ A + np.diag(np.r_[np.full(2 * W, .1), np.full(len(g), 1e-6)]), A.T @ P[q, g[o]])[: 2 * W].reshape(W, 2) @ NM[f]; on = np.flatnonzero(ok[:, f]); s = s - np.median(s[on])
        for w in on[ok[on][:, g] @ (NM[g] @ NM[f]) ** 2 >= .5]:      # (a wall round the corner says nothing of a shift across this one)
            a.append(abs(C[w, f])); b.append(abs(C[w, f] - s[w]))
    return np.array(a), np.array(b)


def apart(outer, inner, x, squared=False):
    """How far the PEAKs of the inner groups stand from one another inside one outer group: the mean over the pairs, and how many pairs. squared: half the mean square of how far their plain means do"""
    n = int(inner.max(initial=0)) + 1; u, p, i, c = peaks(outer * n + inner, x)
    if squared:
        p = np.where(c >= SET, np.bincount(i, x) / c, np.nan)
    k = np.isfinite(p); o, p = u[k] // n, p[k]; v = [np.abs(np.subtract.outer(p[o == g], p[o == g]))[np.triu_indices(int((o == g).sum()), 1)] for g in np.unique(o)]; v = np.concatenate(v) if v else np.zeros(0); return float((v ** 2 / 2 if squared else v).mean()) if len(v) else np.nan, len(v)


def known_low(e, f, worse):
    """The low end (5 in 100) of how many times as far the dots of the walls marked worse stand at 80, the walls of either half drawn anew"""
    r = np.random.default_rng(1); B = np.minimum((e * 20).astype(int), 1499); R = []
    for k in (worse, ~worse):
        u, i = np.unique(f[k], return_inverse=True); h = np.bincount(i.ravel() * 1500 + B[k], minlength=len(u) * 1500).reshape(len(u), 1500); c = np.cumsum(r.multinomial(len(u), np.full(len(u), 1 / len(u)), DRAWS) @ h, 1); R.append((c < .8 * c[:, -1:]).sum(1) + .5)
    return float(np.percentile(R[0] / R[1], 5))


def better_there(sq, order):
    """Whether a better look (a lower order) stands in the same square foot. The file keeps the best dot a cube (surfaces.py thin: the near and raw first), so where a near look stood the far ones keep only what it did not fill: they read bad there whatever they are (made up, strays alike at any range: 27 in against 1.6)"""
    o = np.lexsort((order, sq)); first = np.r_[True, np.diff(sq[o]) != 0]; low = order[o][np.flatnonzero(first)][np.cumsum(first) - 1]; out = np.zeros(len(sq), bool); out[o] = order[o] > low; return out


def its_place(d, f, q, band, W, F, NM):
    """IS A WALK'S NUMBER ON A WALL ITS PLACE, OR ITS DEPTH? A place error is as large in looks from under 10 ft as in all; depth's is not. How far the walks' middles stand apart there beside how far by all looks, by pairs on one wall or, where too few, off the twin with the lot's shift taken out (then the twin's own error makes it read as a place) -> that part, how many, which way, both in inches"""
    a, b = apart(f[band == 0], q[band == 0], d[band == 0], True), apart(f, q, d, True)
    if a[1] >= NEAR2:
        return float(np.sqrt(a[0] / max(b[0], 1e-9))), a[1], "pairs of walks on one wall", float(np.sqrt(a[0])), float(np.sqrt(b[0]))
    A, B_ = table(q[band == 0], f[band == 0], d[band == 0], W, F), table(q, f, d, W, F); g = np.nonzero(np.isfinite(B_)); s = one_shift(NM[g[1]], B_[g]) if len(g[0]) else np.zeros(2); rms = lambda P: float(np.sqrt(np.nanmean((P - NM @ s) ** 2)))  # noqa: E731
    return (rms(A) / max(rms(B_), 1e-9), int(np.isfinite(A).sum()), "walks on walls, off the twin,", rms(A), rms(B_)) if np.isfinite(A).sum() >= NEAR2 else (np.nan, max(a[1], int(np.isfinite(A).sum())), "walks on walls", np.nan, np.nan)


def second_sheet(x, f, told):
    """A second sheet 12 to 30 in before or behind a wall's own: 6 in that hold a tenth of its dots and twice what the 6 in on either side do. Haze has no such place. x: off each walk's own PEAK -> the walls, and the part of all dots in them"""
    got, n = [], 0
    for w in told:
        h = np.histogram(x[f == w], np.arange(-42, 43))[0]; c = np.r_[0, np.cumsum(h)]; at = lambda i: c[i + 3] - c[i - 3]; i = np.r_[12:31, 54:73]; m, side = at(i), np.maximum(at(i - 6), at(i + 6)) if len(h) else 0; k = np.flatnonzero((m >= SHEET * h.sum()) & (m >= 2 * side))  # noqa: E731
        if len(k):
            k = k[np.argmax((m - side)[k])]; got.append(int(i[k]) - 42); n += int((m - side)[k])
    return got, n / max(1, len(x))


def alike(d, f, q, st, W, F):
    """Of how far the 6 ft stretches of a wall stand off that wall's middle, a walk at a time: the part that ALL the walks there have alike. It is the twin's own wall turned or bent, or what every look shares; no walk's place and no spell's -> that part, and how many pairs of walks told it"""
    S = int(st.max(initial=0)) + 1; n = np.bincount((q * F + f) * S + st, minlength=W * F * S).reshape(W, F, S); m = np.bincount((q * F + f) * S + st, d, W * F * S).reshape(W, F, S) / np.maximum(n, 1); m[n < SET] = np.nan; n = n.sum(2); z = m - np.nanmean(m, 2, keepdims=True); own, both, pairs = [], [], 0
    for x in range(F):
        v = z[np.isfinite(z[:, x]).sum(1) > 1, x]
        if len(v) > 1:
            own.append(np.nanmean(v ** 2)); a, b = np.triu_indices(len(v), 1); both.append(np.nanmean(v[a] * v[b])); pairs += len(a)
    return (float(np.clip(np.nanmean(both) / max(np.nanmean(own), 1e-9), 0, 1)), pairs) if pairs else (np.nan, 0)


# ---------------------------------------------------------------- the bill

def bill(d, f, q, st, NM, looks=None, same=np.nan):
    """The mean of d squared that the usual number has (one shift of the lot and each wall's own middle taken out first, as it does) split among what makes it: a walk on a wall, (a spell of that walk,) a stretch of 6 ft, the rest. Each step is given what IT adds and not what the steps under it bring up by chance (a walk of three spells, each out by itself, has a middle that is out too, and that is the spells'):
    the nested steps' own variances by the method of moments, from the smallest up. looks: (spell, band, filled, a better look in that square foot, the part of a walk's number that near looks have too); same: alike()'s part -> {name: part}, adding to 1; what they added to before they were made to, in parts of what is split; the middles taken out, in"""
    def key(*k):
        x = k[0].astype(np.int64)
        for y in k[1:]:
            x = x * (int(y.max(initial=0)) + 1) + y
        return np.unique(x, return_inverse=True)[1].ravel()
    m, g = np.bincount(f, d, len(NM)), np.bincount(f, minlength=len(NM)); k = g > 0; lot = NM[f] @ np.linalg.solve((NM[k] * g[k, None]).T @ NM[k] + 1e-6 * g.sum() * np.eye(2), NM[k].T @ m[k]); r = d - lot
    names, L = [WALL_S, WALK_S], [key(f), key(f, q)]
    if looks is not None:
        names.append(SPELL_S); L.append(key(f, q, looks[0]))
    names.append("st"); L.append(key(*([f, q] + ([looks[0]] if looks is not None else []) + [st]))); n = [np.bincount(x) for x in L]; fit = [0 * r] + [(np.bincount(x, r) / c)[x] for x, c in zip(L, n)]
    ss = [float(((b - a) ** 2).sum()) for a, b in zip(fit, fit[1:])]; res = r - fit[-1]; v = {len(L): float((res ** 2).sum()) / max(1, len(d) - len(n[-1]))}; own = []
    for i in range(len(L) - 1, -1, -1):
        def many(j):      # how much of step i's sum of squares one unit of step j's variance makes
            w = n[j][L[j]].astype(float) if j < len(L) else np.ones(len(d)); return float((w * (1 / n[i][L[i]] - (1 / n[i - 1][L[i - 1]] if i else 0.))).sum())
        v[i] = max(0., (ss[i] - sum(v[j] * many(j) for j in range(i + 1, len(L) + 1))) / max(many(i), 1e-9))
    gf = n[0][L[0]].astype(float)
    for j in range(1, len(L) + 1):      # (what of it the usual number has: on a wall one walk saw, that walk's number IS the wall's middle and is out already)
        w = np.ones(len(d)) if j == len(L) else n[j][L[j]].astype(float); v[j] *= float((1 - (np.bincount(L[0], w) / n[0])[L[0]] / gf).mean())
        if j == len(L) - 1 and same > 0:      # (alike in all the walks: as many numbers as the wall has stretches, not as all its walks have)
            c = key(f, st); w = np.bincount(c)[c].astype(float); w0 = float((1 - (np.bincount(L[0], w) / n[0])[L[0]] / gf).mean()); w1 = n[j][L[j]].astype(float); w1 = float((1 - (np.bincount(L[0], w1) / n[0])[L[0]] / gf).mean()); v[j] *= same * w0 / max(w1, 1e-9) + 1 - same; same = same * w0 / max(same * w0 + (1 - same) * w1, 1e-9)
    out = {nm: v[i] for i, nm in enumerate(names)}; rest = v[len(L)]; most = 0.; out.pop(WALL_S); x = out.pop("st"); out[ALIKE_S] = x * np.nan_to_num(same); out[STRETCH_S] = x - out[ALIKE_S]
    if looks is not None:      # what far and filled looks have beyond the near raw ones is the depth's: their haze, how far apart their spells stand, and a walk's number where its near looks do not have it
        sp, band, fl, met, place = looks; bf = band * 2 + fl; c = np.bincount(bf, minlength=6); ms = np.bincount(bf, res ** 2, 6) / np.maximum(1, c); c1 = np.bincount(bf[~met], minlength=6); free = np.where(c1 >= WALL, np.bincount(bf[~met], res[~met] ** 2, 6) / np.maximum(1, c1), 0.); free = np.maximum.accumulate(free.reshape(3, 2), 0); free[:, 1] = np.maximum(free[:, 0], free[:, 1]); free = free.ravel(); depth = 0.; on = f * (int(q.max(initial=0)) + 1) + q
        if c[0] >= WALL:      # (by the square feet where no better look stood: in the others the far dots are what the near ones left over. A band never told so is given the nearer band's, so mostly too small. most: by all of them)
            x = rest * min(1., float((c * np.maximum(0, np.minimum(free, ms) - ms[0])).sum() / max(1e-9, (c * ms).sum()))); most = rest * min(1., float((c * np.maximum(0, ms - ms[0])).sum() / max(1e-9, (c * ms).sum()))) - x; depth += x; rest -= x
        a = [apart(on[j], sp[j], d[j], True) for b in range(3) for j in [(band == b) & ~met]]; w = np.array([(band == b).sum() if a[b][1] >= 5 else 0 for b in range(3)], float); y = np.array([z[0] if z[1] >= 5 else 0. for z in a])
        if w[0]:
            x = out[SPELL_S] * float((w * np.maximum(0, y - y[0])).sum() / max(1e-9, (w * y).sum())); depth += x; out[SPELL_S] -= x
        if np.isfinite(place):
            x = out[WALK_S] * (0. if place >= PLACE[1] else max(0., 1 - place ** 2)); depth += x; out[WALK_S] -= x
        out[DEPTH_S] = depth
    out[HAZE_S] = rest; tot = max(1e-9, sum(out.values())); return {k: x / tot for k, x in out.items()}, tot / max(1e-9, float(((r - fit[1]) ** 2).mean())), float(np.sqrt(((d - r + fit[1]) ** 2).mean())), max(0., most) / tot


# ---------------------------------------------------------------- one map

def in_lines(head, v, most=860):
    """No line over `most` letters, whatever the number of walks and walls: the rest goes on in a line of its own that says so"""
    out = []
    while len(head) + len(v) > most:
        i = max(v.rfind(z, 200, most - len(head)) for z in ("; ", ", ", ". ")); i = i if i > 0 else most - len(head) - 2; out.append(head + v[: i + 1]); v = v[i + 2:]; head = head.replace(", ", " (on), ", 1) if "(on)" not in head else head
    return out + [head + v]


def full_of(T, M, faces, vox, seed=1):
    """How many of the 16 boxes of 3 in that a square foot of wall has in one 3 in layer hold a dot where EVERY cube of the file holds one: the file's cubes lie aslant to the wall, so it is never all"""
    from tune_clean import FACE, SQ
    r = np.random.default_rng(seed); got = many = 0; F = T.T["f"]; B = np.linalg.inv(M)
    for f in faces[np.argsort(-F["nu"][faces] * F["nv"][faces])][:6]:      # (six walls tell it)
        h = np.array([[a * F["half_l"][f], b * F["half_h"][f]] for a in (-1, 1) for b in (-1, 1)]); Q = (F["centre"][f] + h @ np.stack([F["along"][f], F["up"][f]])) @ M[:3, :3].T + M[:3, 3]; a, b = np.floor(Q.min(0) / vox).astype(int) - 3, np.floor(Q.max(0) / vox).astype(int) + 4; n = b - a
        if np.prod(n.astype(float)) > 4e6:
            continue
        g = (np.stack(np.meshgrid(*(np.arange(*v) for v in zip(a, b)), indexing="ij"), -1).reshape(-1, 3) + r.random((int(np.prod(n)), 3))) * vox; Y = g @ B[:3, :3].T + B[:3, 3]; from_ = Y - F["centre"][f]; k = np.abs(from_ @ F["normal"][f]) < 1.5 * IN; u, v = (from_[k] @ F["along"][f] + F["half_l"][f]) / (3 * IN), (from_[k] @ F["up"][f] + F["half_h"][f]) / (3 * IN); u, v = np.floor(u).astype(int), np.floor(v).astype(int); nu, nv = int(F["nu"][f]) * 4, int(F["nv"][f]) * 4; k = (u >= 0) & (u < nu) & (v >= 0) & (v < nv)
        s = np.zeros((nu, nv), bool); s[u[k], v[k]] = True; c = T.T["c"]["state"][T._cells[f]:T._cells[f + 1]].reshape(nu // 4, nv // 4) == FACE; s &= np.repeat(np.repeat(c, 4, 0), 4, 1); got += int(s.sum()); many += int(c.sum()) * 16
    return got / many if many else np.nan


def one(name, D, H, T, M, A=None, looks=None, say=print):
    """All the lines of one map -> {rule: word}, and the numbers"""
    import tune_dots as TD
    from tune_clean import SQ
    O, N = {}, {}; tell = lambda k, v: [say(x) for x in in_lines(f"  {name}: {k}, ", re.sub(r"[+-]?\bnan\b\??", "not told", v))]; FC = T.T["f"]; who = np.repeat(np.arange(len(D["walks"])), [n for _, n in D["walks"]]); W = max(1, len(D["walks"]))
    if len(who) != len(D["P"]):
        who = np.zeros(len(D["P"]), int); W = 1
    B = np.linalg.inv(M); r = np.flatnonzero((D["used"] == 2) | (D["used"] == 3)); Y = D["P"][r] @ B[:3, :3].T + B[:3, 3] - H["at"]["zero"] * H["at"]["up"]; R = near_walls(T, Y, FAR * IN); k = R["who"] >= 0; r, Y, R = r[k], Y[k], {a: v[k] for a, v in R.items()}; d_all, f_all = R["d"], R["who"]
    # W0: the same number again
    k = np.abs(d_all) < OLD; f, d = f_all[k], d_all[k]; m, _, _ = TD.middles(f, d) if k.any() else (d, 0, 0); e = np.abs(d - m); old = H["walls"][1]; n = np.bincount(f, minlength=len(FC["nu"])); by = n[np.argsort(-n)]; same = len(e) == len(old) and (not len(e) or np.abs(np.percentile(e, (50, 80, 95)) - np.percentile(old, (50, 80, 95))).max() <= .1); O["R0"] = "THE SAME" if same else "VOID"
    if not same or len(e) < 1000:
        tell("W0", f"the usual print has {len(old):,} wall dots, this one {len(e):,}: {'NOT THE SAME, and all the rest is VOID' if not same else 'too few to say anything'}."); O["R0"] = O["R0"] if not same else "NOT TOLD"; return O, N
    o = np.argsort(e); w = np.cumsum((1 / n[f])[o]); loose = D["used"][r[k]] == 3
    tell("W0", f"the usual number again, 50 / 80 / 95 of 100, in: {p3(e)} of {len(e):,} dots: THE SAME. The largest wall has {pc(by[0], len(e))} of them, the largest three {pc(by[:3].sum(), len(e))}; every wall weighing the same, at 80 {e[o][np.searchsorted(w, .8 * w[-1])]:.1f}. Of walks the map laid loosely (built things left out of it) {pc(loose.sum(), len(e))}" + (f", at 80 {at80(e[loose]):.1f}, the rest {at80(e[~loose]):.1f}" if loose.sum() >= 50 else "") + ".")
    # W1: the reach
    h = np.histogram(d_all, np.arange(-60, 61, 6))[0]; reach = {}
    for x in (12, 24, 36, 48, 60):
        j = np.abs(d_all) < x; reach[x] = np.percentile(np.abs(d_all[j] - TD.middles(f_all[j], d_all[j])[0]), (50, 80, 95))
    a, b, both = even(d); grow = reach[60][1] / reach[36][1]; O["R1"] = "HOLDS" if grow >= R1 else "NO"; N.update(grow=grow, even=both)
    tell("W1", "THE REACH. Dots in 6 in steps from 60 in behind to 60 before, in thousands: " + " ".join(f"{x / 1e3:.1f}" for x in h) + ". At 50 / 80 / 95 with a reach of 12, 24, 36, 48, 60 in: " + "; ".join(" / ".join(f"{v:.1f}" for v in reach[x]) for x in reach) + f" (an even spread: half, 0.80 and 0.95 of the reach). The 80 at 60 in is {grow:.2f} times that at 36 ({R1:.2f} says it is the reach; all even 1.67, a wall of dots with a bell of 9 in and little else 1.1 to 1.2). THE EVEN PART, by the level 24 to 36 in off: {100 * both:.0f}% of the dots within 36 in ({100 * a:.0f}% by the level before the wall, {100 * b:.0f}% by that behind)" + (": one side only, so NOT an even spread but something that lies there, or depth that leans" if max(a, b) > 3 * min(a, b) and both > .05 else "") + ".")
    # W2: what is the dot
    r, Y, R = r[k], Y[k], {a: v[k] for a, v in R.items()}; F = len(FC["nu"]); mid = np.zeros(F); u, p, _, _ = peaks(f, d); mid[u] = np.where(np.abs(np.nan_to_num(p, nan=99.)) < 12, p, 0.); c, o = thing_of(T, Y, R, mid, D["kind"][r], A); Y0 = spread_even(T, f); S = near_walls(T, Y0, OLD * IN); j = S["who"] >= 0; S = {a: v[j] for a, v in S.items()}; c0, _ = thing_of(T, Y0[j], S, mid, None, A)
    z = d - mid[f]; more, more2 = beyond_even(c, z, c0, S["d"]); known = np.isin(c, (0, 2)); other = (known.sum() + more) / len(d); far = c != 1; N["other"] = other; N["things"] = np.bincount(c, minlength=9) / len(c); O["R2"] = "MEND THE JUDGE FIRST" if other >= R2[1] else "TELL BOTH NUMBERS" if other >= R2[0] else "THEY ARE BAD WALL DOTS" if A is not None else "FEW THAT THE TWIN NAMES"
    row = lambda i: f"{THINGS[i]} {pc((c == i).sum(), len(d))}" + (f" (middle {np.median(d[c == i]):+.0f} in; even haze {100 * (c0 == i).sum() / max(1, (c0 != 1).sum()) * far.mean():.0f}%)" if i > 2 and (c == i).any() else "")  # noqa: E731
    tell("W2", "WHAT IS THE DOT, the first that fits: " + "; ".join(row(i) for i in range(9) if A is not None or i not in (5, 6)) + ". Of the other things: " + ", ".join(f"{nm} {pc(((c == 3) & (o == i + 1)).sum(), len(d))}" for i, nm in enumerate(OTHERS)) + ("" if A is not None else ". Whether the twin saw those places empty: NOT TOLD here (no air on this path)") + f". OTHER THINGS THAN THE WALL, what even haze would put there taken off: {100 * other:.0f}% of the dots ({100 * R2[0]:.0f} and {100 * R2[1]:.0f} are the marks).")
    # THE WALL'S OWN: the rest, and the wall's outer foot left out whole, on the wall and off it alike
    own = ~known & (c != 3) & (c != 5) & ~edge(T, f, R["u"], R["v"]) & ~np.isin(D["kind"][r], (9, 10)); all_d, all_f, all_z2 = d, f, z ** 2; k = np.isin(c, (3, 4, 5)); thing = np.where(known, all_z2, np.where(k, all_z2 * more2 / max(1e-9, float(all_z2[k].sum())), 0.)); d, f, r, u_, v_ = d[own], f[own], r[own], R["u"][own], R["v"][own]; q = who[r]; n = np.bincount(f, minlength=F); told = np.flatnonzero(n >= WALL); size = {int(x): i + 1 for i, x in enumerate(np.argsort(-n))}
    if len(d) < 1000:
        tell("W2", "of the wall's own under 1,000 dots are left: nothing more is told."); O.update(R3="NOT TOLD", R4="NOT TOLD", R5="NOT TOLD", R6="NOT TOLD", R7="NOT TOLD"); return O, N
    mid = np.zeros(F); u, p, i, _ = peaks(f, d, 1); mid[u] = p; e = np.abs(d - mid[f]); N["own"] = np.percentile(e, (50, 80, 95)); enough = len(told) >= WALLS; NM = FC["normal"][:, [0, 2]] / np.maximum(np.linalg.norm(FC["normal"][:, [0, 2]], axis=1, keepdims=True), 1e-9)
    tell("THE WALL'S OWN", f"those things and the wall's outer foot left out, off the wall's PEAK, 50 / 80 / 95: {p3(e)} of {len(d):,} dots; walls with {WALL} of them {len(told)} ({WALLS} needed). By wall, the largest first, dots and the 80: " + ", ".join(f"{i_ + 1}: {n[x] / 1e3:.1f}k {at80(e[f == x]):.0f}" for i_, x in enumerate(np.argsort(-n)[:min(30, len(told))])) + ".")
    # W3: the walks
    half = ((np.floor(u_ / (2 * SQ)) + np.floor(v_ / (2 * SQ))) % 2).astype(int); st = np.floor(u_ / (6 * SQ)).astype(int); P = table(q, f, d, W, F, PAIR); pairs = int(np.isfinite(P).sum()); say_ = lambda v: f"{v[0]:.2f} / {v[1]:.2f} / {v[2]:.2f}"  # noqa: E731
    e0 = left(d, 0., f, half, F); base = np.percentile(e0, (50, 80, 95)); ratio, off = {}, {}; g = np.r_[f, f]; ka = np.arange(2 * len(f)) < len(f)
    for from_ in ("twin", "walks"):
        cs, raw = numbers(d, q, f, st, half, W, F, NM, from_ == "twin")
        for a, v in cs.items():
            off[from_, a] = v; x = left(d, v, f, half, F); ratio[from_, a] = np.percentile(x, (50, 80, 95)) / np.maximum(base, 1e-9)
            if (from_, a) == ("walks", "wall"):
                e1 = x; end = TD.nearer(np.r_[e0, x], np.unique(g, return_inverse=True)[1].ravel(), ka, ~ka, DRAWS)[2]
    null = []
    for turn in range(1, 9):      # the wrong walk's numbers: on each wall the walks change numbers with one another
        v = np.zeros(len(d))
        for h_ in (0, 1):
            C = raw[h_].copy()
            for x in range(F):
                z = np.flatnonzero(np.isfinite(C[:, x]))
                if len(z) > 1:
                    C[z, x] = C[np.roll(z, 1 + (turn - 1) % (len(z) - 1)), x]
            t = half != h_; v[t] = np.nan_to_num(C[q[t], f[t]])
        null.append(at80(left(d, v, f, half, F)) / base[1])
    null = float(np.mean(null)); saw = np.isfinite(P).sum(0); pairs_on = told[saw[told] > 1]; two = float((saw[f] > 1).mean()); better = sum(at80(e1[f == x]) < at80(e0[f == x]) for x in pairs_on); a, b = foretold(P, NM, FC["centre"][:, [0, 2]], FC["half_l"]); field = at80(b) / max(at80(a), 1e-9) if len(a) >= PLACES else np.nan
    sq = f * 10 ** 6 + np.floor(u_ / SQ).astype(int) * 1000 + np.floor(v_ / SQ).astype(int); _, s0, si, sn = peaks(sq, d - mid[f], SQUARE); x = d - off["walks", "wall"]; m1 = np.zeros(F); u, p, _, _ = peaks(f, x, 1); m1[u] = p; s1 = peaks(sq, x - m1[f], SQUARE)[1]; k = np.isfinite(s0); sq80 = at80(np.abs(s1[k])) / max(at80(np.abs(s0[k])), 1e-9) if k.any() else np.nan
    ceil, cure = ratio["twin", "wall"], ratio["walks", "wall"]; good = cure[1] <= R3_OTHERS and cure[0] <= 1 and cure[2] <= 1 and end < 1 and better >= max(WALLS, 2 * len(pairs_on) / 3) and null >= R3_NULL and sq80 <= R3_SQ; O["R3"] = "NOT TOLD" if not enough or pairs < PLACES else "CLOSED" + ("" if two >= TWICE else ", AS A CURE ONLY: one walk alone saw most of the walls, and no walk's place shows there") if ceil[1] > R3 else "NOT FROM THE WALKS" if not good else "THE LAYING'S, one shift a walk" if max(ratio["walks", "shift"][1], ratio["twin", "shift"][1]) <= R3_OTHERS and max(*ratio["walks", "shift"]) <= 1 and 1 - ratio["walks", "shift"][1] >= (1 - cure[1]) / 2 else "WORTH BUILDING, " + ("a smooth field" if field <= R3_FIELD else "a number a walk a wall"); N.update(ratio=ratio, null=null, field=field)
    v = np.abs(P[np.isfinite(P)]); tell("W3", f"THE WALKS: a walk's PEAK on a wall off the twin's, 50 / 80, in: {' / '.join(f'{z:.1f}' for z in np.percentile(v, (50, 80))) if len(v) else 'none'} ({pairs} walks on walls with {PAIR} dots; {PLACES} needed). Of the wall's own dots {100 * (saw[f] < 2).mean():.0f}% are on walls one walk saw (nothing there tells a walk's place from the wall's), {100 * (saw[f] == 2).mean():.0f}% on two walks', {100 * (saw[f] > 2).mean():.0f}% on more. Each walk's middle over its walls, and how it spreads from wall to wall (16th to 84th, halved): " + ", ".join(f"{i_ + 1}: {np.nanmedian(P[i_]):+.0f}, {(np.nanpercentile(P[i_], 84) - np.nanpercentile(P[i_], 16)) / 2:.0f} ({int(np.isfinite(P[i_]).sum())})" for i_ in range(W) if np.isfinite(P[i_]).any()) + ".")
    tell("W3", "what is left of the wall's own 50 / 80 / 95 (" + " / ".join(f"{z:.1f}" for z in base) + ", told on squares not learnt from) with taken off, learnt FROM THE TWIN (the ceiling, no map may do it): one shift a walk " + say_(ratio["twin", "shift"]) + "; one number a walk a wall " + say_(ceil) + "; one a 6 ft stretch " + say_(ratio["twin", "stretch"]) + ". Learnt FROM THE WALKS ALONE (less the middle of the walks there, which a cure could do): " + say_(ratio["walks", "shift"]) + "; " + say_(cure) + "; " + say_(ratio["walks", "stretch"]) + f". Of the number a walk a wall: bad end {end:.2f}, nearer on {better} of the {len(pairs_on)} walls two walks saw, another walk's numbers {null:.2f}, the middle a square foot at 80 {sq80:.2f}. SMOOTH: a walk's number foretold from its other walls within 20 ft leaves " + (f"{field:.2f} of it at 80 ({len(a)} told)." if np.isfinite(field) else f"NOT TOLD ({len(a)}, {PLACES} needed)."))
    # W4: before or behind
    x = d - mid[f]; L = 2 * FC["half_l"][f]; long_ = L >= 8 * SQ; end_ = (u_ < L / 3) | (u_ > 2 * L / 3); hi = D["over"][r] > 15; diff = lambda k, b: (lambda z: (np.median(z), len(z)) if len(z) else (np.nan, 0))((lambda t: (t[1] - t[0])[np.isfinite(t[1] - t[0])])(table(b[k].astype(int), f[k], d[k], 2, F)))  # noqa: E731
    bow, high = diff(long_, ~end_), diff(np.ones(len(d), bool), hi); N["bow"] = bow[0]; tell("W4", f"BEFORE OR BEHIND (the wall's own): over 4 in before its wall's PEAK {pc((x > 4).sum(), len(x))}, behind {pc((x < -4).sum(), len(x))}; the dots' middle off the twin {np.median(d):+.1f} in. A wall's middle third stands {bow[0]:+.1f} in before its ends ({bow[1]} walls of 8 ft and longer; + is a bow outward), over 5 ft up {high[0]:+.1f} in before what is under ({high[1]} walls).")
    # W5: place or haze
    o = np.lexsort((d, si)); st_ = np.cumsum(sn) - sn; z = d[o]; thick = (z[st_ + np.round(.9 * (sn - 1)).astype(int)] - z[st_ + np.round(.1 * (sn - 1)).astype(int)])[sn >= SQUARE]; big = sn >= SET; raw_ = peaks(sq, d, SQUARE)[1]; mids = np.abs(s0[k]); z = P[q, f]; sheets, sheet = second_sheet(d - np.where(np.isfinite(z), z, mid[f]), f, told); N.update(mid80=at80(mids), thick=float(np.median(thick)) if len(thick) else np.nan, sheet=sheet); O["R2"] += ", AND A SECOND SHEET the twin has no name for" if sheet >= SHEET else ""
    tell("W5", f"PLACE OR HAZE, a square foot of wall with {SQUARE} dots or more ({int(k.sum()):,}): how far its PEAK stands off its own wall's, 50 / 80 / 95, in: {p3(mids)} (where it has {SET} dots {p3(np.abs(s0[big]))}), off the twin's own plane {p3(np.abs(raw_[k]))}; how thick its dots lie, 10th to 90th, the middle square {N['thick']:.1f}. A SECOND SHEET 12 to 30 in off, once each walk is set on its own PEAK: beside {len(sheets)} of {len(told)} walls" + (f" ({sum(x_ > 0 for x_ in sheets)} before, {sum(x_ < 0 for x_ in sheets)} behind), {100 * sheet:.0f}% of the dots" if sheets else "") + " (something the twin has no name for, a fault of its own, or depth of two minds; haze makes none).")
    # W6: the drawing
    s = D["share"][r]; seen = D["seen"][r]; bold = np.isnan(s) | (np.nan_to_num(s) >= .5); hf = np.nan_to_num(s) >= .5; halves = at80(e[hf]) / max(N["own"][1], 1e-9) if hf.sum() >= 1000 else np.nan; x = d - mid[f] - s0[si]; b16 = (np.floor(u_ / (3 * IN)).astype(int) % 4) * 4 + np.floor(v_ / (3 * IN)).astype(int) % 4; ref = full_of(T, M, told, float(D.get("vox") or .0762)) if len(told) else np.nan
    fill = lambda at: (lambda j: len(np.unique(si[j] * 16 + b16[j])) / max(1, k.sum()) / 16)(np.isfinite(x) & (np.abs(x - at) <= 1.5))  # noqa: E731
    lay = [fill(0)] + [(fill(z) + fill(-z)) / 2 for z in (6, 12, 18, 24)]; N.update(full=lay[0] / ref, half=halves)
    tell("W6", "THE DRAWING, the wall's own at 50 / 80 / 95: " + "; ".join(f"{nm} {p3(e[j])} ({int(j.sum()):,})" for nm, j in (("half or more of the others agree", hf), ("a quarter to a half", (s >= .25) & (s < .5)), ("under a quarter", s < .25), ("nobody else looked", np.isnan(s)), ("the bold alone", bold))) + "; by how many pictures saw the block: " + ", ".join(f"{nm} {at80(e[j]):.1f}" if (j := (seen >= a) & (seen <= b)).sum() >= 50 else f"{nm} too few" for nm, a, b in (("1", 1, 1), ("2", 2, 2), ("3-4", 3, 4), ("5-9", 5, 9), ("10 or more", 10, 255))) + f" at 80. HOW FULL a square foot's 3 in layer is, of what it can hold ({100 * ref:.0f}% of its boxes, the file's cubes lying aslant): at its PEAK {min(100, 100 * lay[0] / ref):.0f}%, 6 in off {100 * lay[1] / ref:.0f}%, 12 {100 * lay[2] / ref:.0f}%, 18 {100 * lay[3] / ref:.0f}%, 24 {100 * lay[4] / ref:.0f}%.")
    O["R5"] = "NOT TOLD" if not enough or not np.isfinite(halves) else ("HAZE" if sheet < SHEET and N["mid80"] <= R5_MID and N["thick"] >= R5_THICK and halves <= R5_HALF else "NO") + (", THE WALL'S LAYER IS FULL" if lay[0] / ref >= R5_FULL else "")
    # W7: the depth
    extra = None; O["R4"] = "NOT TOLD"; place = (np.nan, 0, "", np.nan, np.nan)
    if looks is None:
        tell("W7", "THE DEPTH: NOT TOLD. The 3D file holds no dot's range, filling, spell or camera; a map made with the study word surface keeps them, and the task with surface=yes reads them.")
    else:
        rg, fl, sp = looks["range"][r] / 10 / FT, looks["fill"][r] > 0, looks["spell"][r].astype(int) + 1; band = np.digitize(rg, (10, 20)); cam = looks["cam"][r] @ B[:3, :3].T; cos = np.abs((cam * FC["normal"][f]).sum(1)) / np.maximum(np.linalg.norm(cam, axis=1), 1e-9); ang = np.digitize(np.degrees(np.arccos(np.clip(cos, 0, 1))), (30, 60)); near = (band == 0) & ~fl; met = better_there(sq, band + fl); z = P[q, f]; e = np.abs(d - np.where(np.isfinite(z), z, mid[f])); by_ = lambda j, k, m: (lambda c: np.where(c >= SET, np.bincount(k[j], d[j], m) / np.maximum(c, 1), np.nan))(np.bincount(k[j], minlength=m)); g = q * F + f      # (plain means: of a far look the file keeps the dots before and behind the layer nearer looks have filled, and a PEAK of those is one side or the other by lot)
        told_ = lambda t: t[np.isfinite(t)]; lean = lambda j: sure(z if len(z := told_(by_(j, g, W * F) - by_(near, g, W * F))) >= 8 else told_(by_(j, f, F) - by_(near, f, F)))  # noqa: E731      (in one walk on one wall where eight say it, so that no walk's place leans; else on the wall)
        got = {(b, z): (int(j.sum()), at80(e[j]), lean(j), int((j & ~met).sum()), at80(e[j & ~met])) for b in range(3) for z in (0, 1) if (j := (band == b) & (fl == z)).any()}; nb = [int(((band == b) & ~met).sum()) for b in range(3)]; b80 = [at80(e[(band == b) & ~met]) for b in range(3)]; place = its_place(d, f, q, band, W, F, NM); ranges = apart((g * (sp.max() + 1) + sp)[~met], band[~met], d[~met]); spells = [apart(g[j], sp[j], d[j]) for b in range(3) for j in [(band == b) & ~met]]; floor = apart((g * 3 + band) * (sp.max() + 1) + sp, np.random.default_rng(1).integers(0, 2, len(d)), d); m_ = sum(x_[1] for x_ in spells); all_ = sum(x_[0] * x_[1] for x_ in spells if x_[1]) / max(1, m_)
        fb = 2 if nb[2] >= R4_N else 1; grows = min(nb[0], nb[fb]) >= R4_N and b80[fb] >= R4_FAR * b80[0]; n_ = lambda b, z: got[b, z][3] if (b, z) in got else 0; filled = any(min(n_(b, 0), n_(b, 1)) >= R4_N and got[b, 1][4] >= R4_FILL * got[b, 0][4] for b in range(3)); by_range = ranges[1] >= PLACES and ranges[0] >= max(R4_APART, 1.001 * all_) or any(min(spells[0][1], spells[b][1]) >= PLACES and spells[b][0] >= max(R4_APART, R4_FAR * spells[0][0]) for b in (1, 2)); wander = spells[0][1] >= PLACES and spells[0][0] >= max(R4_WANDER, 1.5 * np.nan_to_num(floor[0]))
        leans = [v[2][0] for z, v in got.items() if z != (0, 0) and v[0] >= R4_N and v[2][1]]; lean_ = max(leans, key=abs) if leans else np.nan; able = enough and (min(nb[0], nb[fb]) >= R4_N or any(min(n_(b, 0), n_(b, 1)) >= R4_N for b in range(3))) and m_ + ranges[1] >= PLACES; leaned = abs(np.nan_to_num(lean_)) >= R4_LEAN and near.sum() >= R4_N; able = able or enough and leaned; deep = able and ((grows or filled) and by_range or leaned)      # (a lean toward the cameras on walls that face every way is no walk's place)
        O["R4"] = "NOT TOLD" if not enough else "DEPTH" + (" AND THE WALK'S WANDER" if wander else "") if deep else "THE WALK'S WANDER" + ("" if able else ", the depth NOT TOLD") if wander else "NOT TOLD" if not able else HAZIER if grows or filled else "NO" if fb == 2 or (band == 2).sum() < R4_N else "NOT SHOWN under 20 ft, past it NOT TOLD"; O["R4"] += f", IT LEANS {lean_:+.0f} in" if leaned and enough else ""; O["R4"] += ", the wander NOT TOLD" if enough and spells[0][1] < PLACES and O["R4"] != "NOT TOLD" else ""; N.update(b80=b80, spells=spells, ranges=ranges); extra = (sp, band, fl.astype(int), met, place[0]); N["place"] = place
        tell("W7", "THE DEPTH, the wall's own off its own walk's PEAK on that wall, by how far the camera stood, raw then filled: dots, the 80, in brackets the 80 where no better look stood in that square foot (elsewhere the file keeps of a poor look only what a better one left over), and how far their mean stands before that of the near raw ones on the same walls (?: no more than chance): " + "; ".join(f"{BANDS[b]} " + ", ".join(f"{'filled' if z else 'raw'} {got[b, z][0]:,} {got[b, z][1]:.1f} ({got[b, z][4]:.1f}, {got[b, z][3]:,}) {got[b, z][2][0]:+.1f}{'' if got[b, z][2][1] or (b, z) == (0, 0) else '?'}" for z in (0, 1) if (b, z) in got) for b in range(3)) + "; by the angle to the wall's normal, under 30 / 30-60 / over 60 deg: " + " / ".join(f"{at80(e[ang == a]):.1f}" if (ang == a).sum() >= 50 else "too few" for a in range(3)) + ". Where no better look stood, PEAKs apart in one walk on one wall, in (pairs): " + "spells at one range " + ", ".join(f"{BANDS[b]} {spells[b][0]:.1f} ({spells[b][1]})" for b in range(3)) + f"; ranges inside one spell {ranges[0]:.1f} ({ranges[1]}); two halves of the same look, the floor, {floor[0]:.1f}.")
        tell("W7", "PLACE OR DEPTH: a walk's place is as far off in its looks from under 10 ft as in all of them, its depth is not. " + (f"By {place[1]} {place[2]} the near looks' middles stand {place[3]:.1f} in off and all looks' {place[4]:.1f}: {place[0]:.2f} of it ({PLACE[1]:.2f} and over a place, {PLACE[0]:.2f} and under the depth's, between them both)." if np.isfinite(place[0]) else f"NOT TOLD: {place[1]} {place[2]} seen from under 10 ft ({NEAR2} needed)."))
    if O["R3"].startswith(("WORTH", "THE LAYING'S")):      # (a walk that looked at a wall from one distance has one depth there, and that passes every rule above as its place)
        O["R3"] = "WOULD HELP, BUT PLACE OR DEPTH IS NOT TOLD APART" if not np.isfinite(place[0]) else "NOT A PLACE: it goes with range, so it is the depth's" if place[0] <= PLACE[0] else O["R3"] + (", with depth in it too" if place[0] < PLACE[1] else "")
    # W8: the twin and the laying
    import tune_shapes as TS
    e = np.abs(d - mid[f])
    z = TS.shift_or_bulge(np.repeat(told, 100), np.repeat(mid[told] * IN, 100), np.ones(100 * len(told), bool), told, NM) if len(told) else None; es = FC["e_shared"][f] if "e_shared" in FC else np.zeros(len(f)); cut = np.median(FC["e_shared"][told]) if "e_shared" in FC and len(told) else 0.; a, b = e[es <= cut], e[es > cut]; known_ = at80(b) / max(at80(a), 1e-9) if min(len(a), len(b)) >= 1000 else np.nan; low = known_low(e, f, es > cut) if np.isfinite(known_) else np.nan
    aside = z is not None and z[1] / IN >= R6_SHIFT and z[2] <= R6_LEFT * z[4]; same, sn_ = alike(d, f, q, st, W, F)
    tell("W8", "THE TWIN AND THE LAYING: " + (f"one shift of the whole lot, {z[1] / IN:.1f} in, with all walls out by {z[0] / IN:+.1f}, leaves {z[2] / IN:.1f} of the {z[4] / IN:.1f} in by which {z[3]} walls' PEAKs stand off the twin's" if z is not None else "too few walls, or none that face three ways, to tell one shift") + (f"; at 80 the walls the twin knows least stand {known_:.2f} times as far as those it knows best (walls drawn anew, the low end {low:.2f})." if np.isfinite(known_) else "; its best and least known walls: not told.") + " (The usual number has each wall's own middle taken out: of a shift it holds nothing.)")
    # W9: the bill
    def shares(k0, k1):      # of these dots, and of these of the wall's own
        part = float(thing[k0].sum()) / max(1e-9, float(all_z2[k0].sum())); al_ = alike(d[k1], f[k1], q[k1], st[k1], W, F)[0]; G, adds, mids, most = bill(d[k1], f[k1], q[k1], st[k1], NM, tuple(v_[k1] for v_ in extra[:4]) + extra[4:] if extra else None, al_); return {OTHER_S: part, **{a_: v_ * (1 - part) for a_, v_ in G.items()}}, adds, mids, most * (1 - part)
    G, adds, mids, most = shares(slice(None), slice(None)); near_, *_ = shares(np.abs(all_d) < SHORT, np.abs(d) < SHORT); first, first24 = max(G, key=G.get), max(near_, key=near_.get); rr = np.random.default_rng(1); H_ = []
    for _ in range(HALVES // 2 if len(told) >= 2 else 0):      # (each half of the walls by itself: how far the lines move tells what chance does)
        o = rr.permutation(told); z = np.zeros(F, bool); z[o[: len(o) // 2]] = True; y = np.zeros(F, bool); y[o[len(o) // 2:]] = True; H_ += [shares(w_[all_f], w_[f])[0] for w_ in (z, y)]
    led = [max(h_, key=h_.get) for h_ in H_]; beside_ = [a_ for a_ in G if a_ != first and (100 * (G[first] - G[a_]) < BILL or led.count(a_) >= 2 or a_ == first24 or a_ == DEPTH_S and first == HAZE_S and 100 * (G[HAZE_S] - G[DEPTH_S] - 2 * most) < BILL)]; N.update(most=most); N.update(bill=G, first=first, adds=adds, halves=H_)
    alike_ = G[ALIKE_S] * 100 >= BILL and sn_ >= NEAR2; O["R6"] = "NOT TOLD" if not enough else " AND ".join(["THE WHOLE LOT ASIDE"] * bool(aside) + ["THE TWIN'S LEAST KNOWN WALLS"] * bool(known_ >= R6_KNOWN and low > 1) + ["WHAT ALL THE WALKS HAVE ALIKE along a wall (the twin's wall turned or bent, or every look's bow)"] * bool(alike_)) or "NO SIGN OF EITHER"
    O["R2"] = re.sub("^(THEY ARE BAD WALL DOTS|FEW THAT THE TWIN NAMES)", "TELL BOTH NUMBERS, for few dots bring much of the distance", O["R2"]) if 100 * G[OTHER_S] >= R7 else O["R2"]
    holds = {OTHER_S: O["R2"].startswith(("MEND", "TELL")), WALK_S: O["R3"].startswith(("WORTH", "THE LAYING'S")), SPELL_S: "WANDER" in O["R4"], DEPTH_S: O["R4"].startswith("DEPTH"), HAZE_S: O["R5"].startswith("HAZE"), ALIKE_S: bool(alike_)}; line = lambda a_: a_.upper() + ("" if holds.get(a_) else " (its own rule does not say so: nothing is built on it)")  # noqa: E731
    O["R7"] = "NOT TOLD" if not enough else "NOTHING TO MEND" if N["own"][1] <= FINE and 100 * G[OTHER_S] < R7 else f"NOT TOLD, the bill adds up to {adds:.2f}" if not ADDS[0] <= adds <= ADDS[1] else "NO SINGLE CAUSE" if 100 * G[first] < R7 else line(first) + "".join(f", OR {line(a_)}" for a_ in beside_)
    low_, high_ = ({a_: fn(h_[a_] for h_ in H_) if H_ else G[a_] for a_ in G} for fn in (min, max)); tell("W9", f"THE BILL, of the mean of d squared within 36 in that the usual number has (each wall's own middle taken out, {mids:.1f} in of it), in 100, and in brackets the least and most by {len(H_)} halves of the walls: " + ", ".join(f"{a_} {100 * v_:.0f} ({100 * low_[a_]:.0f}-{100 * high_[a_]:.0f})" for a_, v_ in G.items()) + f". " + (f"Of the haze's line {100 * most:.0f} more may be the depth's: those far or filled looks stand beside better ones, and there the file cannot say. " if most > .005 else "") + f"Before they were made to, the parts added up to {adds:.2f} of it. With a reach of {SHORT:.0f} in: " + ", ".join(f"{a_} {100 * v_:.0f}" for a_, v_ in near_.items()) + "." + ("" if extra else " WITHOUT THE LOOKS a walk's line is its place AND its depth, and the haze's holds the rest of the depth."))
    says(name, O, say); return O, N


def line_of(e_):
    """Where a fault arose, a number alone: its own words may quote a value, and the log is public"""
    t = e_.__traceback__
    while t is not None and t.tb_next is not None:
        t = t.tb_next
    return t.tb_lineno if t is not None else 0


def says(name, O, say):
    say(f"  {name}: THE WORDS (6.114 (5)): R1 the reach: {O['R1']}. R2 other things: {O['R2']}. R3 a walk's place: {O['R3']}. R4 depth: {O['R4']}. R5 haze: {O['R5']}. R6 the twin and the laying: {O['R6']}. R7 to work on first: {O['R7']}.")


def looks_of(S):
    """The looks one_surface.py keeps beside its patches, or None where the map was made before it did"""
    return {a: S["look_" + a] for a in ("range", "fill", "spell", "cam")} if "look_cam" in S and len(S["look_cam"]) == len(S["dots"]) else None


def why(maps, T, M, A=None, looks=None, say=print):
    """maps: [(name, read()'s dots, held()'s, ...)] -> {name: {rule: word}}. It never raises: the print before it stands whatever happens here"""
    t0 = time.time(); out = {}
    try:
        say("WHY THE WALL DOTS STAND OFF THE TWIN'S WALLS (docs/TWIN-TUNING.md 6.114; a print: the twin judges, no map reads it; inches, + is before the wall):"); took = 0.
        for m in maps:
            t = time.time()
            if t - t0 + took > SECONDS:
                say(f"  {m[0]}: NOT ASKED, the time was up."); continue
            try:
                with warnings.catch_warnings(), np.errstate(all="ignore"):      # (a middle of nothing is told as "not told"; no warning with a path in it goes to a log)
                    warnings.simplefilter("ignore"); out[m[0]] = one(*m[:3], T, M, A, looks, say)[0]
            except Exception as e_:  # noqa: BLE001
                say(f"  {m[0]}: not done ({type(e_).__name__}, line {line_of(e_)}). NOT TOLD")
            took = max(took, time.time() - t)
        say(f"  6.114: {len(out)} of {len(maps)} maps gone through in {time.time() - t0:.0f} s.")
    except Exception as e_:  # noqa: BLE001
        print(f"  6.114: not done ({type(e_).__name__}, line {line_of(e_)}). NOT TOLD")
    return out


# ---------------------------------------------------------------- made-up yards

def yard(d, seed=1, side=0., deck=0., bush=0., lot=0., off=None, wall=0., field=0., depth=0., short=0., wander=0., strays=0., rough=.6, dense=1., walls=24, walks=6, few=(3, 6), fixed=False, near=False, afar=0., tilted=0., sheet=0., sheet_at=14., close=False):
    """Walls of 14 by 10 ft that face four ways, each seen by three to five of six walks, each walk two to four times from one distance or another; every look is drawn as the file is: one dot a 3 in cube a walk, then one a cube over the walks, the best borne out kept. Planted, inches or shares of a look's dots:
    side: a wall round the corner that the twin has and does not trust; deck: a deck's boards before the wall, labelled a floor; bush: a thing before the wall the twin has no name for; lot: everything aside, east and north each; off: {walk: aside, both ways}; wall: each walk its own number a wall; field: each walk its own slowly turning shift;
    depth: a picture's depth out by so much at 25 ft and more, half that at 15, an eighth at 7, and filled in the more often the farther; short: every look past 10 ft stands so much before the wall; wander: each spell its own number at any range; strays: that share of each look evenly anywhere within 5 ft
    few: from how many walks on a wall to one under how many; fixed: a walk keeps one distance on a wall; afar: that share of the walls nobody looked at from under 10 ft; near: the nearer look keeps the cube, as surfaces.py's better depth does, else a stray gives way; tilted: the true walls stand so much off the twin's at either end, one way at one and the other at the other (the twin's own fault, every walk sees the same); sheet: a wall sheet_at in behind, that share of a look's dots, which the twin has no word for"""
    import tune_clean as TC
    import tune_dots as TD
    r = np.random.default_rng(seed); SQ = TC.SQ; n = walls; u = r.uniform; turn = np.arange(n) // 2 % 4; az = turn * np.pi / 2 + .02 * (np.arange(n) % 3); nn = np.c_[np.sin(az), 0 * az, np.cos(az)]; al = np.stack([TC.frame_of(v)[1] for v in nn]); o = np.ones(n); at = np.c_[(np.arange(n) % 5) * 8.5 - 17, 5.5 * SQ * o, (np.arange(n) // 5) * 8.5 - 17]; ret = []
    F = dict(centre=at, along=al, up=np.c_[0 * o, o, 0 * o], normal=nn, half_l=7 * SQ * o, half_h=5 * SQ * o)
    if side:      # (its edge at the wall's left end, going out before it)
        ret = list(range(n)); F = {k: np.r_[v, w] for (k, v), w in zip(F.items(), (at - al * 6.9 * SQ + nn * 2.5 * SQ, nn, F["up"], al, 2.5 * SQ * o, 5 * SQ * o))}
    m = len(F["centre"]); F |= dict(nu=np.round(2 * F["half_l"] / SQ).astype(int), nv=np.full(m, 10), mark=np.zeros(m, "u1"), fold=np.zeros(m, "u1"), e_shared=np.tile([.01, .02], m)[:m], judges=np.where(np.arange(m) < n, TC.BIT["wall_place"], 0).astype(np.uint32)); face = np.repeat(np.arange(m), F["nu"] * 10); C = dict(face=face, state=np.full(len(face), TC.FACE, "u1"), lo=np.zeros(len(face)), hi=np.zeros(len(face)))
    g = np.arange(-100, 100); G = dict(ix=np.repeat(g, 200), iz=np.tile(g, 200)); k = len(G["ix"]); z = np.zeros(k); TC.write_clean(f"{d}/clean.npz", dict(g=dict(G, y=z, gx=z, gz=z, lo=z, hi=z, step=np.zeros(k, bool), kind=np.zeros(k, "u1"), e_rand=z, e_shared=z, judges=np.full(k, TC.BIT["ground_height"], np.uint32), fold=np.zeros(k, "u1")), f=F, c=C), dict(v=1)); T = TC.Clean(f"{d}/clean.npz")
    a = .5; M = np.eye(4); M[:3, :3] = [[np.cos(a), 0, np.sin(a)], [np.sin(a), 0, -np.cos(a)], [0, 1, 0]]; M[:3, 3] = 4, 7, 50; ph = u(0, 6.3, (walks, 4)); R = {k: [] for k in ("X", "f", "q", "sp", "rg", "fl", "cam", "what", "plan")}; spell = 0
    for f in range(n):
        far_wall = afar and r.random() < afar; who = r.permutation(walks)[: r.integers(*few)]; tilt = tilted * (1 if f % 2 else -1)
        for q in who:
            own = r.normal(0, wall) if wall else 0.; own += field * np.dot(nn[f, [0, 2]], [np.sin(at[f, 0] / 12 + ph[q, 0]) + np.sin(at[f, 2] / 12 + ph[q, 1]), np.cos(at[f, 0] / 12 + ph[q, 2]) + np.cos(at[f, 2] / 12 + ph[q, 3])]) if field else 0.; own += (off or {}).get(int(q), 0) * nn[f, [0, 2]].sum()
            one_far = r.choice([7., 15., 26.], p=[.35, .35, .3]) if fixed else None
            for _ in range(r.integers(2, 5)):
                spell += 1; far = one_far or (r.choice([7., 15., 26.], p=[.35, .35, .3]) if not close else 7.); far = max(far, 15.) if far_wall else far; w_ = r.normal(0, wander) if wander else 0.
                for _ in range(5):      # pictures, each of a part of the wall
                    k = int(900 * dense); rg = far * u(.9, 1.1); cu, cw = u(-3, 3), u(2.5, 14 - 2.5); p = np.c_[np.clip(cw + u(-4, 4, k), 0, 14), u(0, 10, k)]; fl = r.random(k) < np.clip((rg - 5) / 40, 0, .6) * (depth > 0); s = depth * min(1., (rg / 25) ** 1.6); e = short * min(1., rg / 25) * (rg > 10) + r.normal(0, s) + r.normal(0, rough + .7 * s, k) * np.where(fl, 1.6, 1.)
                    dep = e; e = e + own + w_ + tilt * (p[:, 0] - 7) / 7; st = r.random(k) < strays; e = np.where(st, u(-60, 60, k), e); plan = np.c_[np.where(st, 0, own), np.where(st, 0, w_), np.where(st, 0, dep), np.where(st, e, 0)]; X = F["centre"][f] + al[f] * ((p[:, :1] - 7) * SQ) + [0, 1, 0] * ((p[:, 1:] - 5) * SQ) + nn[f] * (e[:, None] * IN); what = np.where(st, 1, 0); eye = F["centre"][f] + al[f] * cu * SQ + nn[f] * rg * FT
                    for nm, share in ((2, side), (3, deck), (4, bush), (5, sheet)):      # other things, each so many of the look's own dots
                        j = int(k * share)
                        if j:
                            b = {2: lambda: F["centre"][n + f] + F["along"][n + f] * u(-2.5 * SQ, 2.5 * SQ, (j, 1)) + [0, 1, 0] * u(-5 * SQ, 5 * SQ, (j, 1)), 3: lambda: F["centre"][f] + al[f] * u(-6 * SQ, 6 * SQ, (j, 1)) + nn[f] * u(.5, 3, (j, 1)) * SQ + [0, 1, 0] * u(-2.1, -2, (j, 1)) * SQ, 4: lambda: F["centre"][f] + al[f] * u(-6.9, -6.1, (j, 1)) * SQ + nn[f] * u(1, 3, (j, 1)) * SQ + [0, 1, 0] * u(-4, 4, (j, 1)) * SQ, 5: lambda: F["centre"][f] + al[f] * u(-6.9, 6.9, (j, 1)) * SQ - nn[f] * sheet_at * IN + [0, 1, 0] * u(-4.9, 4.9, (j, 1)) * SQ}[nm](); X = np.r_[X, b + r.normal(0, rough * IN, (j, 3))]; what = np.r_[what, np.full(j, nm)]; fl = np.r_[fl, np.zeros(j, bool)]; plan = np.r_[plan, np.zeros((j, 4))]
                    j = len(X); [R[a_].append(v) for a_, v in dict(X=X, f=np.full(j, f), q=np.full(j, q), sp=np.full(j, spell), rg=np.full(j, rg), fl=fl, cam=eye - X, what=what, plan=plan).items()]
    R = {k: np.concatenate(v) for k, v in R.items()}; X = R["X"] + np.array([lot, 0, lot]) * IN; P = X @ M[:3, :3].T + M[:3, 3] + [0, 0, .4]; bad = R["what"] == 1; share = np.where(bad, .05, .95); share[r.random(len(X)) < .3] = np.nan
    v = np.floor(P / .0762).astype(np.int64) + (1 << 20); key = (v[:, 0] << 42) | (v[:, 1] << 21) | v[:, 2]; o = np.lexsort((r.random(len(key)), R["fl"], R["rg"]) if near else (r.random(len(key)), -np.nan_to_num(share, nan=.5))); keep = o[np.unique(key[o], return_index=True)[1]]; L = np.c_[u(-30, 30, 9000), r.normal(0, .02, 9000), u(-30, 30, 9000)] @ M[:3, :3].T + M[:3, 3] + [0, 0, .4]; lk = r.integers(0, walks, 9000); keep = keep[np.lexsort((keep, R["q"][keep]))]; q = np.r_[R["q"][keep], lk]; s_ = np.argsort(q, kind="stable"); j, g = len(keep), 9000; j_ = lambda a, b: np.r_[a[keep], np.full((g,) + a.shape[1:], b, a.dtype)][s_]  # noqa: E731
    D = dict(P=np.round(np.r_[P[keep], L][s_], 2), kind=np.r_[np.where(R["what"][keep] == 3, 9, 8), np.ones(g, int)][s_], used=np.r_[np.full(j, 2), np.ones(g, int)][s_], share=j_(share, np.nan), over=np.r_[np.clip(np.round(X[keep, 1] * 10), 0, 255), np.zeros(g)][s_], seen=np.full(j + g, 12), walks=[(str(i), int((q == i).sum())) for i in range(walks)])
    looks = dict(range=j_(np.round(R["rg"] * FT * 10), 30.), fill=j_(R["fl"] + 0, 0), spell=j_(R["sp"], 0), cam=j_(R["cam"] @ M[:3, :3].T, 1.)); return T, M, D, TD.held(T, M, D), looks, dict(what=j_(R["what"], 9), plan=j_(R["plan"], 0.))


CAUSES = dict(R2=("MEND THE JUDGE FIRST",), R3=("THE LAYING'S", "WORTH BUILDING"), R4=("DEPTH", "THE WALK'S WANDER"), R5=("HAZE",), R6=("THE WHOLE LOT ASIDE", "THE TWIN'S", "WHAT ALL"))


def named(O):
    return {k: O[k] for k, v in CAUSES.items() if O[k].startswith(v)}


def selftest(say=print):
    import tempfile
    import tune_dots as TD
    from tune_clean import Clean
    t0 = time.time(); r = np.random.default_rng(0); x = np.sort(np.r_[r.normal(3, 1, 300), r.uniform(-36, 36, 700)]); assert abs(peak_of(x) - 3) < .8 and abs(np.median(x)) < 3.1 and abs(even(r.uniform(-36, 36, 9000))[2] - 1) < .05 and even(r.normal(0, 5, 9000))[2] < .02
    with tempfile.TemporaryDirectory() as d, warnings.catch_warnings(), np.errstate(all="ignore"):
        warnings.simplefilter("ignore")

        def go(nm, look=True, say_all=False, **k):      # (drawn as surfaces.py draws: the near raw look keeps the cube; and half the walls nobody saw from under 10 ft)
            T, M, D, H, L, W = yard(d, **{"dense": .15, "near": True, "afar": .5, **k}); log = []; O, N = one(nm, D, H, T, M, None, L if look else None, log.append); assert all(len(v) < 890 for v in log) and O["R0"] == "THE SAME", (nm, max(map(len, log)), O["R0"]); [say(v) for v in (log if say_all else log[-1:])]
            R = near_walls(T, (B := np.linalg.inv(M), D["P"][k_ := D["used"] == 2] @ B[:3, :3].T + B[:3, 3] - H["at"]["zero"] * H["at"]["up"])[1], OLD * IN); j = R["who"] >= 0; w, q, f = W["what"][k_][j], W["plan"][k_][j], R["who"][j]; off = lambda x: x - (np.bincount(f, x) / np.maximum(1, np.bincount(f)))[f]; z = off(R["d"][j]) ** 2; part = z[w > 1].sum() / z.sum(); v = np.array([(off(q[:, i]) ** 2)[w < 2].sum() for i in range(4)]); N["put"] = dict(others=(w > 1).mean(), bill=np.r_[part, v / v.sum() * (1 - part)]); return O, N, log, (T, M, D, H, L)
        # one cause in each yard: the words name it, and no other
        for nm, k, want, first in (("all of it good", {}, {}, "NOTHING TO MEND"),
                                   ("43% other things", dict(side=.6, deck=.35, bush=.25), {"R2": "MEND THE JUDGE FIRST"}, "OTHER THINGS"),
                                   ("two walks 8 in aside everywhere", dict(off={0: 8, 3: -8}), {"R3": "THE LAYING'S, one shift a walk"}, "A WALK ON"),
                                   ("each walk its own number a wall", dict(wall=7), {"R3": "WORTH BUILDING, a number a walk a wall"}, "A WALK ON"),
                                   ("each walk its own slow field", dict(field=5), {"R3": "WORTH BUILDING, a smooth field"}, "A WALK ON"),
                                   ("depth that worsens with range", dict(depth=9, few=(1, 3), fixed=True, afar=0.), {"R4": "DEPTH"}, "RANGE AND"),
                                   ("the same, and short of the wall", dict(depth=5, short=9), {"R4": "DEPTH, IT LEANS"}, ("RANGE AND", "HAZE AND STRAYS (its own rule")),
                                   ("each walk one distance a wall, its depth short by it", dict(depth=4, short=10, fixed=True, afar=0.), {"R4": "DEPTH"}, "RANGE AND"),
                                   ("each spell its own number", dict(wander=7, afar=0.), {"R4": "THE WALK'S WANDER"}, "A SPELL"),
                                   ("strays, one dot a cube of 10%, alike at every range", dict(strays=.1, dense=1.), {"R5": "HAZE"}, "HAZE AND STRAYS"),
                                   ("the whole lot 3 in aside", dict(lot=3), {"R6": "THE WHOLE LOT ASIDE"}, "NOTHING TO MEND"),
                                   ("the twin's own walls turned, 8 in at the ends", dict(tilted=8.), {"R6": "WHAT ALL THE WALKS HAVE ALIKE"}, "A STRETCH BY ALL")):
            O, N, log, Y = go(nm, **k); G = named(O); assert set(G) == set(want) and all(G[a].startswith(b) for a, b in want.items()) and O["R7"].startswith(first) and (O["R1"] == "HOLDS") == nm.startswith("strays") and ADDS[0] < N["adds"] < ADDS[1], (nm, O, N["bill"], N["adds"])
            if nm.startswith("43%"):
                assert abs(N["other"] - N["put"]["others"]) < .05, (N["other"], N["put"])
        # what it cannot tell, it says it cannot: a walk's place without the looks; walls one walk saw; a second wall the twin has not got
        O, *_ = go("without the looks", look=False, wall=7); assert O["R3"].startswith("WOULD HELP, BUT PLACE OR DEPTH") and O["R4"] == "NOT TOLD" and "nothing is built" in O["R7"], O
        O, *_ = go("one walk a wall", few=(1, 2), wall=7); assert O["R3"].startswith("CLOSED, AS A CURE ONLY"), O
        O, N, *_ = go("a wall 14 in behind that the twin has not got", sheet=.5); assert "A SECOND SHEET" in O["R2"] and not O["R5"].startswith("HAZE") and not named(O) and N["sheet"] > .3, O
        # every wall dot strewn evenly: no other thing is made of haze that lies at a wall's foot and ends
        O, N, *_ = go("half of it strays", strays=.5); assert N["other"] < .03 and O["R1"] == "HOLDS" and N["sheet"] < .02, N["other"]
        # a mixture: the shares near what was put in, the depth's too small and never more; without the looks the depth is not told, and is said not to be
        for seed in (1, 2):
            O, N, log, Y = go("a mixture", say_all=seed == 1, seed=seed, side=.3, deck=.15, wall=6, depth=6, strays=.05); a, b = N["put"]["bill"], N["bill"]; got = np.array([b[x] for x in (OTHER_S, WALK_S, SPELL_S, DEPTH_S, HAZE_S)]); say(f"  put in (other things, walks, spells, depth, strays): {np.round(100 * a).astype(int)}, told {np.round(100 * got).astype(int)}, {100 * N['most']:.0f} more of the haze may be depth; other things {100 * N['put']['others']:.0f}% of the dots, told {100 * N['other']:.0f}%"); assert np.abs(a - got)[:3].max() < .12 and got[3] < a[3] + .05 and got[3] + got[4] > a[3] + a[4] - .1 and abs(N["put"]["others"] - N["other"]) < .06, (a, got, N["other"], N["put"])
        # as many walks and walls as a lot may ever have: no line too long
        O, N, log, _ = go("fourteen walks, thirty walls", walks=14, walls=30, few=(5, 10), wall=5, depth=6, strays=.05, side=.1)
        T, M, D, H, L = Y; log = []; out = why([("m", D, H, None), ("n", D, H, None)], T, M, say=log.append); assert set(out) == {"m", "n"} and all("NOT TOLD" in v["R4"] for v in out.values()) and "2 of 2 maps" in log[-1] and any("THE DEPTH: NOT TOLD" in v for v in log)
        # it never raises, a number that is not the usual one is VOID, too few walls say nothing, and a file of one walk is told
        h = dict(H, walls=(H["walls"][0], H["walls"][1] + 1., H["walls"][2])); assert one("x", D, h, T, M, say=log.append)[0] == {"R0": "VOID"} and "VOID" in log[-1]; assert why([("bad", {}, {}, None)], T, M, say=log.append) == {} and "not done" in log[-2]; assert why([("w", dict(D, walks=[("1", len(D["P"]))]), H, None)], T, M, say=log.append)["w"]["R3"].startswith(("CLOSED", "NOT TOLD"))
        global SECONDS
        was, SECONDS, log[:] = SECONDS, -1, []; out = why([("late", D, H, None)], T, M, say=log.append); SECONDS = was; assert out == {} and "NOT ASKED" in log[1] and not any("nan" in v for v in log)
        O, *_ = go("six walls", walls=6, wall=7); assert O["R3"] == O["R5"] == O["R6"] == O["R7"] == O["R4"] == "NOT TOLD", O
        # with the air: what hangs off a wall where the twin saw nothing is seen empty
        what, _, M = TD._hang_yard(d, aside=(0,) * 6, wire=0, thick=.3); T = Clean(f"{d}/clean.npz"); D = TD.read(f"{d}/made.bin"); O, N = one("with the air", D, TD.held(T, M, D), T, M, TD.airs([f"{d}/locked.npz", f"{d}/second.npz"], lambda *_: None), None, log.append); assert N["things"][6] > .1 > .02 > N["things"][5] and all(len(v) < 890 for v in log), N["things"]
    say(f"wall_dots_why selftest OK ({time.time() - t0:.0f} s)")


def big(n=3_500_000, maps=6, say=print):
    """How long, and how much memory: a made-up file of a lot's size, six maps of it held at once as tune_dots.py holds them"""
    import resource
    import tempfile
    import tune_dots as TD
    with tempfile.TemporaryDirectory() as d:
        T, M, D, H, L, _ = yard(d, wall=5, depth=7, strays=.05, dense=.215); r = np.random.default_rng(1); k = len(D["P"]); m = n - k; w = np.sort(r.integers(0, 6, m)); own = np.repeat(np.arange(6), [c for _, c in D["walks"]]); o = np.argsort(np.r_[own, w], kind="stable"); used = r.choice([0, 1, 2], m, p=[.45, .25, .3]); X = np.c_[r.uniform(-60, 60, (m, 2)) + D["P"][:, :2].mean(0), np.median(D["P"][D["used"] == 1, 2]) + np.where(used == 1, r.normal(0, .05, m), r.uniform(0, 8, m))]
        far = np.hypot(X[:, 0] - D["P"][:, 0].mean(), X[:, 1] - D["P"][:, 1].mean()) < 32; X[far & (used == 2), :2] += 200; j = lambda a, b: np.concatenate([a, b])[o]  # noqa: E731
        E = dict(P=j(D["P"], X), kind=j(D["kind"], np.where(used == 2, 8, used)), used=j(D["used"], used), share=j(D["share"], r.choice([.05, .9, np.nan], m)), over=j(D["over"], np.full(m, 9.)), seen=j(D["seen"], r.integers(1, 30, m)), walks=[(str(i), int((np.r_[own, w] == i).sum())) for i in range(6)])
        L = [(f"m{i}", {a: (v.copy() if isinstance(v, np.ndarray) else v) for a, v in E.items()}, TD.held(T, M, E), None) for i in range(maps)]; a = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1e6; t = time.time(); why(L, T, M, say=say); say(f"  {maps} maps of {n:,} dots, {len(L[0][2]['walls'][0]):,} of them wall dots: {time.time() - t:.0f} s; at the most {resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1e6:.1f} GB, {a:.1f} of it before this print began")


if __name__ == "__main__":
    if sys.argv[1:2] == ["--selftest"]:
        selftest()
    elif sys.argv[1:2] == ["big"]:
        big(*(int(v) for v in sys.argv[2:3]))
    else:
        raise SystemExit(__doc__)
