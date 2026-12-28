#!/usr/bin/env python3
"""A ROOF'S EDGE FOUND BY ITSELF, WHATEVER STANDS BEHIND IT (core session, 2026-12-28; docs/TWIN-TUNING.md 6.82, whose numbers are frozen: none of them is a word here). The bench only: no map and no live step reads it.

The owner, 2026-12-27: "sky isn't always the actual backdrop that is visible beyond a roof edge... Sometimes it's another roof/gable, entirely seperate building, trees... or in rare cases... ground."
A wall the walk holds says where to look and trues the cameras; the edge is then one line in space that many photos agree on, with something else than that wall past it.

  python -I scan/tools/edges.py run <out.json> <made map's folder> --walk <raw walk dir> <photos dir> [--walk ..] [--stands <walk>] [--apart <walk>] [--true-only] [--lens bend|longer] [--roofs <grid dir> <dir of light-roofs.f32>] [--twin <clean.npz> <twin-map.json>] [--evidence <grid dir> <evidence dir>] [--lockbox] [--jobs <n>] [--minutes <n>] [--look <folder> <run>]
  python -I scan/tools/edges.py --selftest [quick | look | faces | T1,T2,..]
      the folders are eaves.py's. --true-only: step A, whether truing works on real walls; it looks at the walls' faces, looks for no edge, and neither its log nor its file holds one. --apart: that walk alone and the others without it are told too, from the same askings (without the word: the walk --stands names, when it is one).
      --look: told besides, and nothing changed by it: at which step each foot's edge is lost, and a drawing of what was found on each walk's own photos, <folder>/<walk>/edgelook-lines.json, PRIVATE (edges_look.py).
      out.json is PRIVATE: it says where each line is. The log holds counts, feet, inches, walk ids and times: no place, no direction, no way anything lies off.

WHAT IT DOES, in the rule's own steps ((1) of 6.82; the figures by them are that text's): 1 walls (eaves.py's, unchanged), 2 photos, 3 the lens, 4 each photo trued on the wall, 5 lines, 6 what is past the line, 7 a cable, 8 placed, height only, alone, 9 could it be told, 10 on the map, 11 what stood behind.
  AN ASKING is one wall by one walk (by one stretch of it between two losses of tracking). It is made in the wall's own frame, in the MAP's feet: x along the wall, y out of it, z up. The walk's own path is laid in that frame by ONE turn, size and place, the middle of what its photos say; so nothing of how the map bends a walk gets into what is seen.
  Nothing is dropped, moved or named by the lidar: it sets the heights on one zero, as in eaves.py, and is told beside.

HOW THE RULE WAS READ WHERE IT CAN BE READ IN TWO WAYS (the harder way to pass is taken where one is):
  - A photo is in an asking when the wall's known top, as HELD, stands in it as step 2 says, also where the wall is then grown.
  - TOLD: past it is something else, surely told how far out, no cable. PLACED: told and borne out. The feet and the null count what is placed; the marks (rule 1) count what is told, borne out or not.
  - A spell ends where 10 s go by with no photo of the line. Another stretch of the same walk is not another walk.
  - Marks: the 50 runs and the shares are asked both of the runs asked, walk by walk, and of the runs of wall, each once whoever asked it and by however many lines it is held; the worse word counts. (The feet are counted each once, so marks shared out among six walks would be watered down.)
  - A moved wall held by too few photos to be asked counts as nothing found, and nothing found there says nothing. So the null is also reckoned by the feet of it that were asked: that may take a pass away, and makes no fail.
  - Step A: "halved" is asked of all photos together and of the middle asking, both; the 10 askings and 5 walls are of those in which a photo could be judged. A second line of a wall held already (eaves.once) is judged with the rest, and is none of its ten askings and five walls.
  - "Between" in rule 2 is no pass. A twin that saw empty air at more than 1 ft in 4 fails also with too few gutters. Where the twin can speak of no foot of the lines' air, rule 3 is not told; where nobody asked it on the lot that has one, not asked, and no pass.
  - A walk whose photos are not there: no pass of the lot, the rule is read on all of them. A walk with photos of which none is laid is named and not asked, as step 2 says.
"""
import json
import math
import multiprocessing as mp
import os
import re
import sys
import time
import types

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_v, "1")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402
import cv2  # noqa: E402
from numba import njit  # noqa: E402
import eaves as EV  # noqa: E402

cv2.setNumThreads(1)
IN, FT = 39.3701, 3.28084
TALL = 640                                      # px: a photo is shrunk by area till it is this tall (of the app's 480 x 1067: 288 x 640, the camera's own pixels)
LENS = dict(bend=(1., .050), longer=(1.02, 0.))  # step 3: length over the phone's, bend
RUN, SHORT_RUN = 4, 3                           # ft of a run; a wall of 3 to 4 ft is one
FAR, MOST = 60., 60                             # ft to the farthest photo; photos an asking
UNDER, OVER = 1., 3.5                           # ft under and over the known top a photo holds
RES, REACH = 10, 6                              # squares a foot of the wall's face; squares a photo is slid at the most (7 in)
SHARED, FIT, NEXT = 400, .3, .06                # squares shared (4 sq ft), the fit, and how much better than a second place
TRUED, PLAIN = (1.2, .12), (2.2, .3)            # in and degrees a photo's line is good to, trued and not
OUTS = np.concatenate([np.arange(-16, -1.5, .4), np.arange(-1.5, 4.01, .125), np.arange(4.25, 10.6, .25)])      # ft out of the wall
HIGH = 13.                                      # ft over the top as grown
INNER, OUTER = -.25, 3.6                        # ft: only what lies here can be told
SURE = .75                                      # ft (sd) to which how far out must be known
NEAR = (10 / 12, 1.5, .15)                      # borne out: high, out (ft) and slope
APART = 10.                                     # s between two spells
BEHIND = (3., 6., 10., 16., 25., 40., 80., 1e4)  # ft
NULLS = (4.5, 6., -6., -7.5)                    # ft the wall is asked farther out (+) and farther back
SAID = {4: "sky", 2: "a plant or a tree", 1: "building", 5: "the ground", 0: "no name", 3: "a fence"}          # step 11, eaves.OVER's codes
cuts = EV.cuts; pc = EV.pc  # noqa: E702
pair = lambda v: [float(x) for x in np.percentile(np.abs(v), (50, 80))] if len(v) else None  # noqa: E731
r1 = lambda v: " / ".join(f"{x:.1f}" for x in v) if v else "-"  # noqa: E731


# ---------------------------------------------------------------- the arithmetic

@njit(cache=False)
def _px(C, R, L, x, y, z):
    a, b, c = x - C[0], y - C[1], z - C[2]; d = R[2, 0] * a + R[2, 1] * b + R[2, 2] * c
    if abs(d) < 1e-9:
        d = 1e-9
    u, v = (R[0, 0] * a + R[0, 1] * b + R[0, 2] * c) / d, (R[1, 0] * a + R[1, 1] * b + R[1, 2] * c) / d; q = 1 + L[4] * min(u * u + v * v, 4.); return L[2] + L[0] * u * q, L[3] + L[1] * v * q, d


@njit(cache=False)
def _at(im, u, v):
    """The picture between its pixels (their middles at .5); 0 outside"""
    h, w = im.shape; u -= .5; v -= .5; i, j = int(math.floor(u)), int(math.floor(v)); a, b = u - i, v - j; s = 0.
    if 0 <= j < h:
        if 0 <= i < w:
            s += im[j, i] * (1 - a) * (1 - b)
        if 0 <= i + 1 < w:
            s += im[j, i + 1] * a * (1 - b)
    if 0 <= j + 1 < h:
        if 0 <= i < w:
            s += im[j + 1, i] * (1 - a) * b
        if 0 <= i + 1 < w:
            s += im[j + 1, i + 1] * a * b
    return s


@njit(cache=False)
def _face(im, C, R, L, x, z, out, ok, m):
    """One photo's picture of a wall's face: x (cols), z (rows, cols) ft -> out, ok (m px inside the picture and before the camera)"""
    H, W = im.shape
    for a in range(z.shape[0]):
        for b in range(z.shape[1]):
            u, v, d = _px(C, R, L, x[b], 0., z[a, b]); ok[a, b] = u > m and u < W - m and v > m and v < H - m and d > 1; out[a, b] = _at(im, u, v)


@njit(cache=False, fastmath=True)
def _slide(A, K, T, U, reach, least, C):
    """How well one photo's face A (there where K) lies on the others' mean T (there where U) at each slide of so many squares: C[down, right]; and how many squares they share unslid"""
    h, w = A.shape; n0 = 0.
    for y in range(h):
        for x in range(w):
            n0 += K[y, x] * U[y, x]
    if n0 < least:
        return n0
    for a in range(-reach, reach + 1):
        for b in range(-reach, reach + 1):
            n = 0.; g = 0.; t = 0.; gg = 0.; tt = 0.; gt = 0.
            for y in range(max(0, a), min(h, h + a)):
                for x in range(max(0, b), min(w, w + b)):
                    k = K[y - a, x - b] * U[y, x]; p = A[y - a, x - b] * k; q = T[y, x] * k; n += k; g += p; t += q; gg += p * p; tt += q * q; gt += p * q
            if n < 300:
                continue
            C[a + reach, b + reach] = (gt - g * t / n) / math.sqrt(max(0., gg - g * g / n) * max(0., tt - t * t / n) + 1e-6)
    return n0


@njit(cache=False)
def _vote(h, m, tol, tm, wgt, ph, U, dead):
    """The place (row of OUTS, piece) most photos agree on: each photo with its best piece. As ends_g.py vote, by the pieces in order of height"""
    n, K = h.shape; best, bk, bi = 0., -1, -1; top = tol.max(); got = np.zeros(U); mark = np.full(U, -1); q = np.zeros(n); stamp = 0
    for k in range(K):
        o = np.argsort(h[:, k]); q[:] = 0
        for a in range(n):
            i = o[a]
            if dead[i] or h[i, k] > 1e5:
                continue
            stamp += 1; s = 0.
            for way in (-1, 1):
                b = a if way > 0 else a - 1
                while 0 <= b < n:
                    j = o[b]; e = abs(h[j, k] - h[i, k])
                    if e >= top:
                        break
                    if e < tol[j] and abs(m[j, k] - m[i, k]) < tm and not dead[j]:
                        v = (1 - (e / tol[j]) ** 2) * wgt[j]; u = ph[j]
                        if mark[u] != stamp:
                            mark[u] = stamp; got[u] = 0.
                        if v > got[u]:
                            s += v - got[u]; got[u] = v
                    b += way
            q[i] = s
        i = int(np.argmax(q))
        if q[i] > best + 1e-9:
            best, bk, bi = q[i], k, i
    return best, bk, bi


@njit(cache=False)
def _strips(im, C, R, L, t, on, X, o, h, m, xc, S, N):
    """The strip X over a line carried from each photo that has it (on) to each later one 0.5 to 8 s on and 2 ft or more away, each way of carrying it: 0 the wall goes on, 1 it stands on the line, 2 a roof hangs on it, 3.. so far behind. S, N: the sum of the best fits (NCC over 25 small slides) and how many"""
    n, H, W = im.shape; nz, nx = X.shape[:2]; P = nz * nx; Ia = np.empty(P); D = np.empty((P, 3)); ub = np.empty(P); vb = np.empty(P); nr = np.array([-m, .5, 1.])
    for ai in range(len(on)):
        a = on[ai]; ok = True; k = 0
        for i in range(nz):
            for j in range(nx):
                u, v, d = _px(C[a], R[a], L[a], X[i, j, 0], X[i, j, 1], X[i, j, 2])
                if not (u > 4 and u < W - 4 and v > 4 and v < H - 4 and d > 1):
                    ok = False
                Ia[k] = _at(im[a], u, v)
                for q in range(3):
                    D[k, q] = X[i, j, q] - C[a, q]
                k += 1
        if not ok:
            continue
        Ia -= Ia.mean(); va = (Ia * Ia).sum()
        for b in range(a + 1, n):
            if not .5 < t[b] - t[a] < 8 or math.hypot(C[b, 0] - C[a, 0], C[b, 1] - C[a, 1]) < 2:
                continue
            for w in range(3 + len(BEHIND)):
                y = 0. if w == 0 else o if w == 1 else -BEHIND[w - 3]; p0 = (xc - C[a, 0]) * nr[0] + (o - C[a, 1]) * nr[1] + (h - C[a, 2]) * nr[2]; good = 0; gone = False; deep = True
                for k in range(P):
                    s = p0 / (D[k, 0] * nr[0] + D[k, 1] * nr[1] + D[k, 2] * nr[2]) if w == 2 else (y - C[a, 1]) / D[k, 1]
                    if not s > 0:
                        gone = True; break
                    u, v, d = _px(C[b], R[b], L[b], C[a, 0] + D[k, 0] * s, C[a, 1] + D[k, 1] * s, C[a, 2] + D[k, 2] * s); ub[k], vb[k] = u, v; good += u > 1 and u < W - 1 and v > 1 and v < H - 1; deep = deep and d > 1
                if gone or not (good > .9 * P and deep):
                    continue
                best = -1.
                for q in range(25):
                    du, dv = -3 + 1.5 * (q % 5), -3 + 1.5 * (q // 5); s1 = 0.; s2 = 0.; s3 = 0.
                    for k in range(P):
                        g = _at(im[b], ub[k] + du, vb[k] + dv); s1 += g; s2 += g * g; s3 += g * Ia[k]
                    f = s3 / math.sqrt(va * max(0., s2 - s1 * s1 / P) + 1e-3)
                    if f > best:
                        best = f
                S[w] += best; N[w] += 1


def turned(R, v):
    return R @ cv2.Rodrigues(np.asarray(v, float))[0].T


# ---------------------------------------------------------------- photos in a wall's frame

class Seen:
    """The photos of one asking, in the wall's frame (ft): C (n, 3), R (n, 3, 3) rows right, down, forward, L (n, 5) length, middle and bend in px, t, im (n, H, W), S their pieces of line with SW how strongly each stands out, lab the label grids by eaves.OVER, ok: trued"""

    def __init__(s, C, R, L, t, im, S=None, SW=None, lab=None, walk=None):
        s.C, s.R, s.L, s.t, s.im = np.asarray(C, float), np.array(R, float), np.asarray(L, float), np.asarray(t, float), im; s.n = len(s.t); s.S, s.SW, s.lab, s.ok, s.who = S, SW, lab, np.zeros(s.n, bool), walk

    def proj(s, i, X):
        q = (X - s.C[i]) @ s.R[i].T; d = np.where(np.abs(q[..., 2]) < 1e-9, 1e-9, q[..., 2]); x = q[..., :2] / d[..., None]; L = s.L[i]; k = 1 + L[4] * np.minimum((x * x).sum(-1, keepdims=True), 4.); return x * k * L[:2] + L[2:4], q[..., 2]

    def rays(s, i, p):
        L = s.L[i]; a = b = (p - L[2:4]) / L[:2]
        if L[4]:
            for _ in range(6):
                b = a / (1 + L[4] * (b * b).sum(-1, keepdims=True))
        return np.concatenate([b, np.ones(b.shape[:-1] + (1,))], -1) @ s.R[i]

    def inside(s, p, m=4):
        H, W = s.im.shape[1:]; return (p[..., 0] > m) & (p[..., 0] < W - m) & (p[..., 1] > m) & (p[..., 1] < H - m)

    def holds(s, i, X, m=4):
        p, d = s.proj(i, X); return bool(s.inside(p, m).all() and (d > 1).all())

    def samp(s, i, p):
        return cv2.remap(s.im[i], (p[..., 0] - .5).astype(np.float32), (p[..., 1] - .5).astype(np.float32), cv2.INTER_LINEAR).astype(float)

    def name(s, i, p):
        """The labels' word at places of the picture (eaves.OVER's codes)"""
        g = s.lab[i]; H, W = s.im.shape[1:]; return g[np.clip((p[..., 1] * g.shape[0] / H).astype(int), 0, g.shape[0] - 1), np.clip((p[..., 0] * g.shape[1] / W).astype(int), 0, g.shape[1] - 1)]

    def cut(s, k):
        q = Seen(s.C[k], s.R[k], s.L[k], s.t[k], s.im[k], [s.S[i] for i in k] if s.S is not None else None, [s.SW[i] for i in k] if s.S is not None else None, [s.lab[i] for i in k] if s.lab is not None else None, None if s.who is None else s.who[k]); q.ok = s.ok[k].copy(); return q


class Wall:
    """One wall in its own frame, ft: L long, x of each of its feet (their middles), low and top the ground and the known top at each, runs [(x0, x1, its feet)]"""

    def __init__(s, x, low, top):
        s.x, s.low, s.top = (np.asarray(v, float) for v in (x, low, top)); s.L = float(s.x.max() + .5); s.runs = runs_of(s.x)

    def lowat(s, x):
        return np.interp(x, s.x, s.low)

    def topat(s, x):
        return np.interp(x, s.x, s.top)


def runs_of(x):
    """The feet of a wall (sorted) -> runs of 4 ft, one after another, of feet that follow one another; 3 ft by themselves are one run; what is left over at an end is not asked"""
    out = []; b = np.flatnonzero(np.r_[True, np.diff(x) > 1.5, True])
    for i, j in zip(b[:-1], b[1:]):
        n = j - i
        if n == SHORT_RUN:
            out.append((x[i] - .5, x[j - 1] + .5, np.arange(i, j)))
        out += [(x[k] - .5, x[k + RUN - 1] + .5, np.arange(k, k + RUN)) for k in range(i, i + n // RUN * RUN, RUN)]
    return out


def segs(im):
    """Step 5: a photo's pieces of straight line (m, 4) px, and how strongly each stands out: grey levels from 2.5 px on one side to 2.5 px on the other"""
    s = cv2.createLineSegmentDetector(cv2.LSD_REFINE_STD).detect(cv2.GaussianBlur(im, (0, 0), .8))[0]; s = np.zeros((0, 4)) if s is None else s.reshape(-1, 4).astype(float); s = s[np.hypot(s[:, 2] - s[:, 0], s[:, 3] - s[:, 1]) >= 14]
    if not len(s):
        return s, np.zeros(0)
    a, b = s[:, :2], s[:, 2:]; n = np.stack([-(b - a)[:, 1], (b - a)[:, 0]], 1) / np.maximum(1, np.hypot(*(b - a).T))[:, None]; p = a[:, None] + (b - a)[:, None] * np.linspace(.1, .9, 9)[None, :, None]
    g = lambda q: cv2.remap(im, (q[..., 0] - .5).astype(np.float32), (q[..., 1] - .5).astype(np.float32), cv2.INTER_LINEAR).astype(float); return s, np.abs(np.median(g(p + 2.5 * n[:, None]), 1) - np.median(g(p - 2.5 * n[:, None]), 1))  # noqa: E731


def blur_of(im):
    """How wide a photo's edges are smeared, px (sd), from how much of its slopes a blur of 2 px leaves of those after one of 1 px"""
    e = []
    for b in (1., 2.):
        g = cv2.GaussianBlur(im.astype(np.float32), (0, 0), b); e.append(float((cv2.Sobel(g, cv2.CV_32F, 1, 0) ** 2 + cv2.Sobel(g, cv2.CV_32F, 0, 1) ** 2).mean()))
    r = (e[1] / max(e[0], 1e-9)) ** 2; return math.sqrt(max(0., (4 * r - 1) / max(1 - r, 1e-6)))


# ---------------------------------------------------------------- 4. trued on the wall

def faces(P, x, z):
    """Each photo's picture of the wall's face, the slow shades taken out -> A, K (n, rows, cols)"""
    A, K = np.zeros((P.n, *z.shape), np.float32), np.zeros((P.n, *z.shape), np.float32); a, ok = np.zeros(z.shape, np.float32), np.zeros(z.shape, np.bool_)
    for i in range(P.n):
        _face(P.im[i], P.C[i], P.R[i], P.L[i], x, z, a, ok, 2.); b = a - cv2.GaussianBlur(a, (0, 0), 6); b = cv2.GaussianBlur(b, (0, 0), .8); A[i] = np.where(ok, b, 0); K[i] = ok
    return A, K


def grid(wall, lo, hi):
    """x (cols) and z (rows, cols) of the wall's face from lo(x) to hi(x), ft; and which of it is asked (its top and foot may slope)"""
    x = np.arange(0, wall.L, 1 / RES); a, b = lo(x), hi(x); zs = np.arange(a.min(), max(b.max(), a.min() + .1), 1 / RES); z = np.repeat(zs[:, None], len(x), 1); on = (z >= a[None] - 1e-9) & (z < b[None] - 1e-9); near = np.abs(x[:, None] - wall.x[None]).min(1) <= .75; return x, z, on & near[None]


def fit_at(C):
    """The best slide of a photo by how well it fits at each -> (right, down) squares, or None: a poor fit, or a second place 3 in or more off nearly as good (rows of siding)"""
    r = REACH; ii, jj = np.mgrid[:2 * r + 1, :2 * r + 1]; a, b = np.unravel_index(C.argmax(), C.shape); sub = lambda l, c, q: 0. if (l + q - 2 * c) >= -1e-9 else .5 * (l - q) / (l + q - 2 * c)  # noqa: E731
    if not (C[a, b] > FIT and C[a, b] - C[np.hypot(ii - a, jj - b) >= 3].max() > NEXT):
        return None
    return b - r + (sub(C[a, b - 1], C[a, b], C[a, b + 1]) if 0 < b < 2 * r else 0.), a - r + (sub(C[a - 1, b], C[a, b], C[a + 1, b]) if 0 < a < 2 * r else 0.)


_D = np.hypot(*np.meshgrid(np.arange(-REACH, REACH + 1), np.arange(-REACH, REACH + 1))); _D = .01 * (_D * 12 / RES / 2.5) ** 2        # (a small preference for no move)


def true_up(P, x, z, on):
    """Each photo turned a little so that the wall it shows lies on the wall the others show; never its place. P.R changes, P.ok says which"""
    A, K = faces(P, x, z); A *= on; K *= on.astype(np.float32); n = P.n; sh, good = np.zeros((n, 2)), np.zeros(n, bool); h, w = z.shape; mv = lambda a, s: cv2.warpAffine(a, np.float32([[1, 0, s[0]], [0, 1, s[1]]]), (w, h))  # noqa: E731
    for _ in range(4):
        B = np.array([mv(A[i], sh[i]) for i in range(n)]); M = np.array([mv(K[i], sh[i]) for i in range(n)]); tot, cnt = (B * M).sum(0), M.sum(0); new = sh.copy()
        for i in range(n):
            left = cnt - M[i]; tk = (left > 1.5).astype(np.float32); t = np.where(left > 1.5, (tot - B[i] * M[i]) / np.maximum(1, left), 0).astype(np.float32); C = np.full((2 * REACH + 1,) * 2, -1.)
            if _slide(A[i], K[i], t, tk, REACH, SHARED, C) < SHARED:
                good[i] = False; new[i] = 0; continue
            q = fit_at(C - _D); good[i] = q is not None; new[i] = q if q else 0
        sh = np.where(good[:, None], new - (np.median(new[good], 0) if good.any() else 0), 0)
    P.ok = good.copy()
    for i in range(n):
        k = K[i] > 0
        if not k.any() or not sh[i].any():
            continue
        p0 = np.array([np.broadcast_to(x, z.shape)[k].mean(), 0., z[k].mean()]); p1 = p0 + [sh[i][0] / RES, 0, sh[i][1] / RES]; u, v = p0 - P.C[i], p1 - P.C[i]; u /= np.linalg.norm(u); v /= np.linalg.norm(v); P.R[i] = turned(P.R[i], np.cross(u, v))          # (the ray that met p0 meets p1)


def shifts(P, x, z, on):
    """How far (in: right, down) each photo's picture of this piece of wall lies off the mean of the others'; nan: not told"""
    A, K = faces(P, x, z); A *= on; K *= on.astype(np.float32); tot, cnt = (A * K).sum(0), K.sum(0); out = np.full((P.n, 2), np.nan)
    for i in range(P.n):
        left = cnt - K[i]; tk = (left > 1.5).astype(np.float32); t = np.where(left > 1.5, (tot - A[i] * K[i]) / np.maximum(1, left), 0).astype(np.float32); C = np.full((2 * REACH + 1,) * 2, -1.)
        if _slide(A[i], K[i], t, tk, REACH, SHARED, C) >= SHARED:
            q = fit_at(C); out[i] = q if q else np.nan
    return (out - np.nanmedian(out, 0)) * 12 / RES if np.isfinite(out).any() else out


def fit_of(a, b):
    a, b = a - a.mean(), b - b.mean(); return float((a * b).sum() / math.sqrt((a * a).sum() * (b * b).sum() + 1e-3))


def grown(P, wall):
    """Trued on the wall as held, then the wall taken 2 ft higher at a time while the photos agree on its own plane there, and trued again -> ft it was grown"""
    up = 0.; face = lambda u: grid(wall, lambda x: wall.lowat(x) + 1., lambda x: wall.topat(x) + u); true_up(P, *face(0.))  # noqa: E731
    while wall.top.max() + up < 40:
        x = np.arange(0, wall.L, 1 / RES); z = wall.topat(x)[None] + up + np.arange(0, 2, 1 / RES)[:, None]; v = []; G = []; a, ok = np.zeros(z.shape, np.float32), np.zeros(z.shape, np.bool_)
        for i in range(P.n):
            _face(P.im[i], P.C[i], P.R[i], P.L[i], x, z, a, ok, 2.); G.append((a - cv2.GaussianBlur(a, (0, 0), 6), ok.copy()))
        for k in range(0, len(x) - 4 * RES + 1, 4 * RES):
            q = [i for i in range(P.n) if G[i][1][:, k:k + 4 * RES].all()]
            v += [fit_of(G[i][0][:, k:k + 4 * RES], G[j][0][:, k:k + 4 * RES]) for a_, i in enumerate(q) for j in q[a_ + 1:] if math.hypot(*(P.C[i] - P.C[j])[:2]) > 2]
        if len(v) < 6 or np.median(v) < .35:
            break
        up += 2; true_up(P, *face(up))
    return up


# ---------------------------------------------------------------- 5. lines

def pieces(P, idx, dy, x0, x1, zlo, zhi):
    """The pieces of line of these photos that run over this run of wall between these heights: rows (photo, its two rays, weight). dy: the wall asked so far out"""
    who, D, G = [], [], []; xc = (x0 + x1) / 2
    for i in idx:
        if not len(P.S[i]):
            continue
        d = P.D[i]; C = P.C[i] - [0, dy, 0]
        with np.errstate(all="ignore"):
            t = (.8 - C[1]) / d[..., 1]; xa, za = C[0] + t * d[..., 0], C[2] + t * d[..., 2]; lo, hi = xa.min(1), xa.max(1); dx = xa[:, 1] - xa[:, 0]; m = (za[:, 1] - za[:, 0]) / np.where(np.abs(dx) < 1e-6, 1e-6, dx); zc = za[:, 0] + m * (xc - xa[:, 0]); ok = (d[..., 1] < -.05).all(1) & (t > 0).all(1) & (np.minimum(hi, x1) - np.maximum(lo, x0) >= .45 * (x1 - x0)) & (np.abs(m) < 1.3) & (zc > zlo) & (zc < zhi)
        if ok.any():
            w = P.SW[i][ok]; w = np.minimum(1, w / max(10., .6 * w.max())); who.append(np.full(len(w), i)); D.append(d[ok]); G.append(w)
    return (np.concatenate(who), np.concatenate(D), np.concatenate(G)) if who else (np.zeros(0, int), np.zeros((0, 2, 3)), np.zeros(0))


def tols(P, C, who):
    """ft: how near a photo's line passes the true one, by how surely it was trued and how far it stands"""
    tr = P.ok[who]; return 1.3 * np.hypot(np.where(tr, TRUED[0], PLAIN[0]) / 12, np.radians(np.where(tr, TRUED[1], PLAIN[1])) * np.hypot(C[:, 1], 2.))


def settle(C, D, tol, xc, o, h, m, rounds=6):
    """Least squares on the pieces' own rays: the line z = h + m (x - xc), o ft out -> o, h, m and their doubts (sd)"""
    tol = np.repeat(tol / 1.3, 2)
    for _ in range(rounds):
        t = (o - C[:, 1][:, None]) / D[:, :, 1]; x = C[:, 0][:, None] + t * D[:, :, 0]; z = C[:, 2][:, None] + t * D[:, :, 2]; g = (D[:, :, 2] - m * D[:, :, 0]) / D[:, :, 1]; e = (z - h - m * (x - xc)).ravel(); J = np.stack([g.ravel(), -np.ones(e.size), -(x - xc).ravel()], 1)
        w = 1 / tol; w = w * np.minimum(1, 1.5 / np.maximum(1e-9, np.abs(e * w))); N = (J * w[:, None]).T @ (J * w[:, None]) + np.diag([1 / 9., 1e-4, 1e-4]); s = -np.linalg.solve(N, (J * w[:, None]).T @ (e * w)); o, h, m = o + s[0], h + s[1], m + s[2]
    v = np.linalg.inv(N) * 2; return float(o), float(h), float(m), float(v[0, 0] ** .5), float(v[1, 1] ** .5)


def vote(P, E, dy, xc):
    """The lines most photos agree on, the strongest first, ten at the most -> [dict(o, h, m, n, sdo, sdh, ph: which photos, score, at: their pieces)]"""
    who, D, W8 = E
    if len(who) < 4:
        return []
    C = P.C[who] - [0, dy, 0]
    with np.errstate(all="ignore"):
        t = (OUTS[None, None] - C[:, None, 1, None]) / D[:, :, 1, None]; X = C[:, None, 0, None] + t * D[:, :, 0, None]; Z = C[:, None, 2, None] + t * D[:, :, 2, None]; m = (Z[:, 1] - Z[:, 0]) / (X[:, 1] - X[:, 0]); h = Z[:, 0] + m * (xc - X[:, 0])
    bad = ~((t > 0).all(1) & np.isfinite(h) & np.isfinite(m)); h, m = np.where(bad, 1e6, h), np.where(bad, 0., m); tol = tols(P, C, who); U, ph = np.unique(who, return_inverse=True); dead = np.zeros(len(who), bool); tm = .09; out = []      # (a place behind the camera is on no line of its picture)
    for _ in range(10):
        s, k, i = _vote(h, m, tol, tm, W8, ph, len(U), dead)
        if s < 2.:
            break
        on = (np.abs(h[:, k] - h[i, k]) < tol) & (np.abs(m[:, k] - m[i, k]) < tm) & ~dead & ~bad[:, k]; idx = np.array([min(np.flatnonzero(on & (ph == u)), key=lambda j: abs(h[j, k] - h[i, k])) for u in np.unique(ph[on])]); o_, h_, m_, a, b = settle(C[idx], D[idx], tol[idx], xc, OUTS[k], h[i, k], m[i, k])
        out.append(dict(o=o_, h=h_, m=m_, n=len(idx), sdo=a, sdh=b, ph=who[idx], score=float(s), at=idx)); dead |= on
    return out


def doubt_of(P, E, dy, xc, L, order=None):
    """Step 8: each photo left out in turn -> how many times the fit's own doubt that says, in how far out and in how high"""
    C, D = P.C[E[0][L["at"]]] - [0, dy, 0], E[1][L["at"]]; tol = tols(P, C, E[0][L["at"]]); n = len(tol); v = np.zeros((n, 2))
    for j in (range(n) if order is None else order):
        k = np.arange(n) != j; v[j] = settle(C[k], D[k], tol[k], xc, L["o"], L["h"], L["m"], 4)[:2]
    s = np.sqrt((n - 1) / n * ((v - v.mean(0)) ** 2).sum(0)); return float(s[0] / L["sdo"]), float(s[1] / L["sdh"])


# ---------------------------------------------------------------- 6, 7, 9, 11. past it, a cable, could it be told, what stood behind

def past(P, dy, L, xc):
    """What goes on over the line: how well the strip 1 to 14 in above it is carried from photo to photo by the wall's own plane, and the best of the other ways -> ("else" | "wall" | "not told", by how much)"""
    x, s = np.linspace(xc - 1.5, xc + 1.5, 25), np.linspace(.12, 1.2, 14); X = np.stack(np.broadcast_arrays(x[None], L["o"], L["h"] + L["m"] * (x[None] - xc) + s[:, None]), -1); S, N = np.zeros(3 + len(BEHIND)), np.zeros(3 + len(BEHIND))
    _strips(P.im, P.C - np.array([0, dy, 0]), P.R, P.L, P.t, np.sort(L["ph"]), X, L["o"], L["h"], L["m"], xc, S, N); M = np.where(N >= 3, S / np.maximum(N, 1), np.nan); w = M[0]; b = np.nanmax(M[1:]) if np.isfinite(M[1:]).any() else np.nan
    if not np.isfinite(b) and not np.isfinite(w):
        return "not told", 0.
    b, w = (-1. if not np.isfinite(v) else float(v) for v in (b, w)); d = b - w; return ("not told" if max(b, w) < .35 or abs(d) < .08 else "else" if d > 0 else "wall"), d


def named(P, dy, o, h, m, xc, on):
    """Of these photos: the share naming a building just over the line (8 to 12 px) and just under, and what most of them name just over it (a code of eaves.OVER)"""
    x = np.linspace(xc - 1.5, xc + 1.5, 5); X = np.stack([x, 0 * x + o + dy, h + m * (x - xc)], -1); up, dn, most = [], [], []
    for i in on:
        if P.lab is None or P.lab[i] is None:
            continue
        a, d = P.proj(i, X); n = np.array([a[-1, 1] - a[0, 1], -(a[-1, 0] - a[0, 0])]); n = n / max(np.linalg.norm(n), 1e-9); n = n if n[1] < 0 else -n; u, q = np.stack([a + n * k for k in (8, 10, 12)]), np.stack([a - n * k for k in (8, 12, 16)])
        if P.inside(u, 1).all():
            w = P.name(i, u); up.append((w == 1).mean()); most.append(np.bincount(w.ravel(), minlength=6).argmax())
        if P.inside(q, 1).all():
            dn.append((P.name(i, q) == 1).mean())
    return float(np.mean(up)) if up else np.nan, float(np.mean(dn)) if dn else np.nan, int(np.bincount(most, minlength=6).argmax()) if most else 0


def cable(P, dy, L, xc):
    """The share of the line's photos in which the picture 3 to 6 in over it and 3 to 6 in under it are alike beside what stands between"""
    x, z = np.linspace(xc - 1.5, xc + 1.5, 21), np.arange(-.5, .501, 1 / 24); X = np.stack(np.broadcast_arrays(x[None], L["o"] + dy, L["h"] + L["m"] * (x[None] - xc) + z[:, None]), -1); v = []
    for i in L["ph"]:
        p, _ = P.proj(i, X)
        if P.inside(p, 1).all():
            q = np.median(P.samp(i, p), 1); a, b = np.median(q[z >= .25]), np.median(q[z <= -.25]); v.append(abs(a - b) < .5 * np.abs(q[np.abs(z) <= .13] - (a + b) / 2).max())
    return float(np.mean(v)) if v else 0.


def could(P, idx, xc, top, o=1.2):
    """Step 9: a level edge 1.2 ft out and 1 ft over the known top, by the photos that hold it, each as sure as its truing left it -> its sd in how far out (ft), how many photos, how much the wall's distance changes among them"""
    N = np.diag([1 / 9., 1e-4, 1e-4]); n = 0; far = []; h = top + 1; X = np.array([[xc - 1, o, h], [xc + 1, o, h], [xc - 1, 0, h - 1.5], [xc + 1, 0, h - 1.5]])
    for i in idx:
        if P.C[i, 1] <= o or not P.holds(i, X):
            continue
        a, b = TRUED if P.ok[i] else PLAIN; n += 1; dy = P.C[i, 1] - o; s = math.hypot(a / 12, math.radians(b) * math.hypot(P.C[i, 1], 2)); g = (h - P.C[i, 2]) / dy; far.append(P.C[i, 1])
        for dx in (-1, 1):
            J = np.array([g, 1., dx]) / s; N += np.outer(J, J)
    return float((np.linalg.inv(N)[0, 0] * 2) ** .5), n, float(max(far) / max(min(far), .1)) if far else 0.


def weight(L):
    """How much says that something else than the wall is past the line: the labels' vote and the strips'"""
    lab = L["ldn"] - L["lup"] if np.isfinite(L["ldn"]) and np.isfinite(L["lup"]) else 0.; mot = L["dup"] if L["up"] == "else" else -abs(L["dup"]) if L["up"] == "wall" else 0.; return max(0., lab - .25) + 1.5 * min(.5, max(-.5, mot))


def one_run(P, wall, k, up, dy=0., marks=False, keep=None, tell=None):
    """One run of wall, asked: what its photos say of it. dy: the wall moved so far out; marks: its own face under its known top instead -> dict. tell: a dict to be left with what was made on the way (edges_look.py), which nothing here reads"""
    x0, x1, feet = wall.runs[k]; xc = (x0 + x1) / 2; low, top = float(np.median(wall.low[feet])), float(np.median(wall.top[feet])); q = np.array([[a, dy, b] for a in (xc - 1, xc + 1) for b in (top - UNDER, top + OVER)])
    idx = np.array([i for i in range(P.n) if P.C[i, 1] - dy > 1 and math.hypot(P.C[i, 0] - xc, P.C[i, 1] - dy) <= FAR and P.holds(i, q)], int); O = dict(run=k, x=float(xc), n=len(idx), moved=dy, marks=marks, state="none", lines=0)
    if marks:
        zlo, zhi = low + 2., top - 1.
        if zhi - zlo < 1:
            return dict(O, n=0)
    else:
        zlo, zhi = top - 1., top + up + HIGH
    if not dy and not marks:
        O["can"], O["held"], O["change"] = could(P, idx, xc, top); O["behind"] = named(P, 0., 1.2, top + up + 1, 0., xc, idx)[2]
    if tell is not None:
        tell["idx"] = idx
    if len(idx) < 4:
        return O
    E = pieces(P, idx, dy, x0, x1, zlo, zhi); V = []; got = vote(P, E, dy, xc)
    if tell is not None:
        tell.update(E=E, got=got)
    for L in got:
        ends = np.array([[xc - 1, L["o"] + dy, L["h"] - L["m"]], [xc + 1, L["o"] + dy, L["h"] + L["m"]]])
        L["of"] = sum(P.holds(i, ends) for i in idx)
        if L["n"] >= max(4, .3 * L["of"]) and -16.5 < L["o"] < 10.75:
            V.append(L)
    O["lines"] = len(V); O["farther"] = [[L["o"], L["h"], L["m"], L["score"]] for L in V if not INNER <= L["o"] <= OUTER]; V = [L for L in V if INNER <= L["o"] <= OUTER]
    for L in V:
        L["up"], L["dup"] = past(P, dy, L, xc); L["lup"], L["ldn"], L["behind"] = named(P, dy, L["o"], L["h"], L["m"], xc, L["ph"]); L["cable"] = cable(P, dy, L, xc); L["w"] = weight(L); L["s"] = L["score"] * min(1, .3 + L["w"])
    else_ = [L for L in V if L["w"] > .12]; sure = [L for L in else_ if L["sdo"] <= SURE]; wire = [L for L in sure if L["cable"] >= .5]; sure = [L for L in sure if L["cable"] < .5]; loose = [L for L in else_ if L["sdo"] > SURE and L["cable"] < .5]
    for name, A in (("told", sure), ("cable", wire), ("height", loose)):
        if A:
            L = max(A, key=lambda q: q["s"]); O["state"] = name; rest = [q["s"] for q in A if q is not L]; r = doubt_of(P, E, dy, xc, L); t = np.sort(P.t[L["ph"]]); sp = np.split(t, np.flatnonzero(np.diff(t) > APART) + 1)
            O["line"] = dict(ph=[int(v) for v in L["ph"]], o=L["o"], h=L["h"], m=L["m"], n=L["n"], sdo=L["sdo"], sdh=L["sdh"], ratio=r, do=max(2., r[0]) * L["sdo"], dh=max(2., r[1]) * L["sdh"], cable=L["cable"], behind=L["behind"], up=L["up"], labels=bool(np.isfinite(L["lup"] + L["ldn"]) and L["ldn"] - L["lup"] > .25), score=L["score"], rival=max(rest) / L["s"] if rest else 0., spells=sum(len(v) >= 3 for v in sp), far=float(np.median(np.hypot(P.C[L["ph"], 0] - xc, P.C[L["ph"], 1] - dy))), trued=float(P.ok[L["ph"]].mean()))
            if name == "told" and len(sp) > 1 and not dy and not marks:                # (beside rule 2: the line by one spell's photos, how far the other spells' pieces pass it)
                a = max(sp, key=len); on = np.isin(P.t[E[0][L["at"]]], a); C, D = P.C[E[0][L["at"]]], E[1][L["at"]]; tol = tols(P, C, E[0][L["at"]])
                if on.sum() >= 3 and (~on).sum() >= 3:
                    o, h, m = settle(C[on], D[on], tol[on], xc, L["o"], L["h"], L["m"])[:3]; u = (o - C[~on, 1][:, None]) / D[~on][:, :, 1]; O["line"]["spell"] = [float(v) for v in ((C[~on, 2][:, None] + u * D[~on][:, :, 2] - h - m * (C[~on, 0][:, None] + u * D[~on][:, :, 0] - xc)).mean(1) * 12)]
            if keep is not None:
                keep.append((E, L, xc))
            break
    return O


def ask(P, wall, nulls=(), marks=False, runs=None, look=None):
    """An asking: one wall by one walk's photos -> dict(up: ft grown, trued: of n photos, runs: [one_run's]). nulls: the wall moved so far out, the cameras as trued on the true one. look: edges_look.py, to be told what each run had on the way"""
    up = grown(P, wall); P.D = [P.rays(i, P.S[i].reshape(-1, 2, 2)) if len(P.S[i]) else np.zeros((0, 2, 3)) for i in range(P.n)]; R, seen = [], []
    for k in range(len(wall.runs)):
        t = {} if look else None; R.append(one_run(P, wall, k, up, tell=t))
        if look:
            seen.append(look.run_told(sys.modules[__name__], P, wall, R[-1], up, t))
        if runs is None or k in runs:
            R += [one_run(P, wall, k, up, dy) for dy in nulls] + ([one_run(P, wall, k, up, marks=True)] if marks else [])
    return dict(n=P.n, trued=int(P.ok.sum()), up=up, runs=R) | (dict(look=dict(look.cameras(sys.modules[__name__], P, wall, up), runs=seen)) if look else {})


# ---------------------------------------------------------------- step A

def halves(wall):
    """The part of a wall the cameras are trued on (up to 4 ft under its known top, or half way) and the part above it, which judges"""
    def mid(x):
        low, h = wall.lowat(x), wall.topat(x) - wall.lowat(x); return low + np.where(h > 7, np.maximum(4., h - 4), (1 + h) / 2)
    return grid(wall, lambda x: wall.lowat(x) + 1., mid), grid(wall, mid, wall.topat)


def half(P, wall):
    """One asking of step A: trued on the lower part, judged on the upper, before and after; and with the turns dealt to the wrong photos -> dict of photo -> in off, or None: under 8 photos that show 4 sq ft of the wall"""
    A, K = faces(P, *grid(wall, lambda x: wall.lowat(x) + 1., wall.topat)[:2]); on = grid(wall, lambda x: wall.lowat(x) + 1., wall.topat)[2]; see = (K * on).sum((1, 2)) >= SHARED
    if see.sum() < 8:
        return None
    lower, upper = halves(wall); g = lambda v: np.hypot(*v.T); R0 = P.R.copy(); b = shifts(P, *upper); true_up(P, *lower); tr = P.ok.copy(); c = shifts(P, *upper); T = [a @ q.T for a, q in zip(P.R, R0)]; deal = np.arange(P.n); k = np.flatnonzero(tr); deal[k] = np.roll(k, max(1, len(k) // 2)); P.R = np.array([T[j] @ q for j, q in zip(deal, R0)]); w = shifts(P, *upper); P.R = R0
    j = np.flatnonzero(tr & np.isfinite(b).all(1) & np.isfinite(c).all(1)); return dict(n=int(see.sum()), trued=int(tr.sum()), at=[int(P.who[v]) if P.who is not None else int(v) for v in j], before=g(b)[j].tolist(), after=g(c)[j].tolist(), wrong=[None if not np.isfinite(v) else float(v) for v in g(w)[j]])


def why_not(P, wall):
    """WHY A PHOTO IS NOT TRUED (2026-12-28, after step A stopped both lots; told, and nothing is changed by it). The wall's lower part as step A trues on it. For each photo that shows 4 sq ft of it -> its row of WHY.
    Beside the others' mean, which the truing asks, each is asked of the one photo nearest it in time with a spot of its own 2 ft away or more, on the wall as it stands and with the wall 1 and 2 ft nearer and farther, and of a photo of the same wall set 3 ft along it, where nothing can fit but by chance"""
    x, z, on = halves(wall)[0]; f = lambda dy: _faces_at(P, x, z, on, dy); A, K = f(0.); see = np.flatnonzero(K.sum((1, 2)) >= SHARED); out = []; mid = np.array([wall.L / 2, 0., float(z[on].mean()) if on.any() else 0.]); far = {dy: f(dy) for dy in (-2., -1., 1., 2.)}
    if len(see) < 8:
        return out
    tot, cnt = (A * K).sum(0), K.sum(0); R0, ok0 = P.R.copy(), P.ok.copy(); true_up(P, x, z, on); trued = P.ok.copy(); P.R, P.ok = R0, ok0; n = 2 * REACH + 1

    def best(a, k, t, u):
        C = np.full((n, n), -1.); m = _slide(a, k, t, u, REACH, SHARED, C); C = C - _D; ii, jj = np.mgrid[:n, :n]; q = np.unravel_index(C.argmax(), C.shape); return (float(C[q]), float(C[q] - C[np.hypot(ii - q[0], jj - q[1]) >= 3].max())) if m >= SHARED else (np.nan, np.nan)
    for i in see:
        left = cnt - K[i]; tk = (left > 1.5).astype(np.float32); t = np.where(left > 1.5, (tot - A[i] * K[i]) / np.maximum(1, left), 0).astype(np.float32); fit, clear = best(A[i], K[i], t, tk); d = P.C[i] - mid; D = float(np.linalg.norm(d)); k = K[i] > 0
        o = [j for j in see if j != i and np.hypot(*(P.C[j] - P.C[i])[:2]) >= 2 and (K[j] * K[i]).sum() >= SHARED]; two = apart = chance = gap = np.nan; plane = [np.nan] * 5
        if o:
            j = min(o, key=lambda j: abs(P.t[j] - P.t[i])); gap = abs(P.t[j] - P.t[i]); two, apart = best(A[i], K[i], A[j], K[j]); plane = [best(far[dy][0][i], far[dy][1][i], far[dy][0][j], far[dy][1][j])[0] if dy else two for dy in (-2., -1., 0., 1., 2.)]
            if A.shape[2] > 60 + n:                      # (3 ft along: rows of siding still fit there, and that is a thing to know)
                chance = best(A[i][:, 30:].copy(), K[i][:, 30:].copy(), A[j][:, :-30].copy(), K[j][:, :-30].copy())[0]
        px = P.L[i][0] / D * abs(d[1]) / D; named = np.nan
        if P.lab is not None and P.lab[i] is not None:
            q, dd = P.proj(i, np.stack([np.broadcast_to(x, z.shape)[k], np.zeros(k.sum()), z[k]], 1)); named = float((P.name(i, q[(dd > 1)]) == 1).mean())
        out.append([float(trued[i]), fit, clear, two, apart, gap, chance, *plane, D, math.degrees(math.acos(min(1., abs(d[1]) / D))), px, float(A[i][k].std()), named, float(k.sum()) / 100])
    return out


WHY = ("trued", "fit", "clear", "two", "apart", "gap", "chance", "back2", "back1", "here", "out1", "out2", "far", "slant", "px", "contrast", "named", "sqft")


def _faces_at(P, x, z, on, dy):
    C = P.C; P.C = C - [0, dy, 0]; A, K = faces(P, x, z); P.C = C; return A * on, K * on.astype(np.float32)


def tell_why(V, say=print):
    """What the photos of step A were like, trued and not (rows of why_not, all askings)"""
    V = np.array(V, float).reshape(-1, len(WHY)); c = {k: V[:, i] for i, k in enumerate(WHY)}
    if not len(V):
        return say("WHY PHOTOS ARE NOT TRUED: none shows 4 sq ft of a wall.")
    q = lambda v, p=(20, 50, 80), d=2: " / ".join(f"{x:.{d}f}" for x in np.percentile(v[np.isfinite(v)], p)) if np.isfinite(v).any() else "-"; t = c["trued"] > 0; no = ~t; pct = lambda m, of: f"{100 * m[of].mean():.0f}%" if of.any() else "-"  # noqa: E731
    alone = no & ~np.isfinite(c["fit"]); low = no & (c["fit"] <= FIT); rows = no & (c["fit"] > FIT) & (c["clear"] <= NEXT); late = no & ~alone & ~low & ~rows
    say(f"WHY PHOTOS ARE NOT TRUED (told, no rule; all askings, the lower part of the wall): {len(V):,} photos that show 4 sq ft, {int(t.sum())} trued. Of the {int(no.sum())} others: too little of it shown by two others besides {int(alone.sum())}; it fits the others' mean under {FIT:g}: {int(low.sum())}; a second place 3 in off or more as good {int(rows.sum())}; lost in the later rounds {int(late.sum())}.")
    say(f"   THE FIT on the others' mean (20 / 50 / 80%): trued {q(c['fit'][t])}, not {q(c['fit'][no])}. ON THE ONE PHOTO nearest in time from 2 ft away or more ({q(c['gap'], (50, 80), 1)} s off, 50 / 80%): trued {q(c['two'][t])}, not {q(c['two'][no])}; the same photo set 3 ft along the wall, chance and rows of siding: {q(c['chance'])}.")
    P5 = np.stack([c[k] for k in ("back2", "back1", "here", "out1", "out2")], 1); g = np.isfinite(P5).all(1); w = P5[g].argmax(1) if g.any() else np.zeros(0, int); say(f"   WERE THE WALL ELSEWHERE, that fit in the middle: 2 ft farther back {np.median(P5[g][:, 0]) if g.any() else 0:.2f}, 1 ft back {np.median(P5[g][:, 1]) if g.any() else 0:.2f}, where it is {np.median(P5[g][:, 2]) if g.any() else 0:.2f}, 1 ft out {np.median(P5[g][:, 3]) if g.any() else 0:.2f}, 2 ft out {np.median(P5[g][:, 4]) if g.any() else 0:.2f}; best there in " + " / ".join(f"{100 * (w == k).mean():.0f}" if len(w) else "-" for k in range(5)) + f"% of {int(g.sum())}.")
    say(f"   WHAT THEY ARE LIKE, trued | not (20 / 50 / 80%): ft away {q(c['far'][t], d=0)} | {q(c['far'][no], d=0)}; degrees from square on {q(c['slant'][t], d=0)} | {q(c['slant'][no], d=0)}; px to a foot of wall, as slanted, {q(c['px'][t], d=0)} | {q(c['px'][no], d=0)}; what stands out on it, grey levels, {q(c['contrast'][t], d=1)} | {q(c['contrast'][no], d=1)}; named a building {q(c['named'][t])} | {q(c['named'][no])}; sq ft {q(c['sqft'][t], d=0)} | {q(c['sqft'][no], d=0)}.")
    for k, cut, unit in (("px", (0, 10, 15, 20, 30, 45, 1e9), "px a foot"), ("contrast", (0, 2, 3, 5, 8, 1e9), "grey levels"), ("named", (0, .5, .8, .95, 1.01), "of it named a building")):
        say(f"   TRUED BY {unit}: " + ", ".join(f"{a:g} to {b:g}: {pct(t, m)} of {int(m.sum())}" if b < 1e8 else f"over {a:g}: {pct(t, m)} of {int(m.sum())}" for a, b in zip(cut, cut[1:]) for m in [(c[k] >= a) & (c[k] < b)] if m.any()) + ".")
    return None


def judge_a(A, walls, say=print):
    """Step A's answer for a lot by 6.82 (3). A: {lens: [the askings' halves, each with `wall` its number]}; walls: which of these walls are walls of their own (or how many) -> dict(lens, word)"""
    med = lambda v: float(np.median(v)) if len(v) else np.nan; both = []  # noqa: E731
    for a, b in zip(A["bend"], A["longer"]):
        q = {i: v for i, v in zip(b["at"], b["after"])}; both += [(x, q[i]) for i, x in zip(a["at"], a["after"]) if i in q]
    both = np.array(both).reshape(-1, 2); m = np.median(both, 0) if len(both) else np.array([np.nan, np.nan]); lens = "longer" if m[1] < .9 * m[0] else "bend"
    say(f"THE LENS: what is left on the unused part after truing, the same {len(both):,} photos: the phone's length with a bend of +0.050 {m[0]:.2f} in, a straight lens 2% longer {m[1]:.2f} in: {'the bend' if lens == 'bend' else 'the longer lens'} is kept (within a tenth, the bend). FOR STEP B ON THIS LOT: lens={lens}.")
    S = A[lens]; n = len(S); sets = isinstance(walls, (set, frozenset)); own = lambda Q: len({q["wall"] for q in Q} & walls) if sets else walls; ones = lambda Q: sum(q["wall"] in walls for q in Q) if sets else len(Q); before, after = (np.array([v for s in S for v in s[k]]) for k in ("before", "after")); wr = np.array([(b, w) for s in S for b, w in zip(s["before"], s["wrong"]) if w is not None]).reshape(-1, 2); judged = [s for s in S if s["at"]]; walls_, sure = own(S), own(judged); six = sum(s["trued"] >= 6 for s in S); ratio = [med(s["after"]) / max(med(s["before"]), 1e-9) for s in judged]; worse = sum(med(s["after"]) > med(s["before"]) for s in judged)
    again = f", {n - ones(S)} of them on a second line of a wall held already" if ones(S) < n else ""        # (by itself, and not in the line below: S4 runs Python 3.11, which takes no quotes within the same quotes)
    say(f"STEP A: {n} askings (a building's wall, 8 photos or more that show 4 sq ft of it) on {walls_} walls{again}. Photos trued on the lower part: {sum(s['trued'] for s in S):,} of {sum(s['n'] for s in S):,}, 6 or more in {six} askings. THE UPPER PART, WHICH THE TRUING NEVER SAW, {len(before):,} photos judged in {len(judged)} askings on {sure} walls ({med([len(s['at']) for s in judged]):.0f} in the middle one), off the others there by {cuts(before)} in before and {cuts(after)} after (50 / 80%); the middle asking's middle {med(ratio):.2f} of what it was; made worse in {worse} of {len(judged)} askings; the same turns dealt to the wrong photos: {cuts(wr[:, 0])} -> {cuts(wr[:, 1])} in.")
    say("   (The judge flatters: half off it was made-up some three tenths off at a roof's edge. The bar is a half.)")
    few = "6 photos trued in under half of the askings"
    if ones(S) < 10 or walls_ < 5:
        word = f"NOT TOLD ({ones(S)} askings on {walls_} walls; 10 on 5 are asked): this lot waits for walks"
    elif six * 2 >= n and (ones(judged) < 10 or sure < 5):      # (photos were trued, and yet hardly one be judged: a word on so few is none)
        word = f"NOT TOLD (a photo was judged in only {ones(judged)} askings on {sure} walls; 10 on 5 are asked): this lot waits for walks"
    else:
        miss = [t for bad, t in ((six * 2 < n, few), (not med(after) <= .5 * med(before), "the middle miss of the unused part is not halved"), (not med(ratio) <= .5, "it is not halved in the middle asking"), (worse > .2 * len(judged), "made worse in more than 1 asking of 5"), (len(wr) == 0, "no trued photo is left to judge the wrong turns by"), (len(wr) and not med(wr[:, 1]) >= med(wr[:, 0]), "the turns dealt to the wrong photos better it too")) if bad]; word = "STOPS: " + "; ".join(miss) if miss else "GOES ON"
    say(f"BY THE RULE (docs/TWIN-TUNING.md 6.82, step A) THIS LOT: {word}."); return dict(lens=lens, word=word, left=[float(v) for v in m], askings=n, walls=walls_, judged_walls=sure, six=six, before=pair(before), after=pair(after), middle=med(ratio) if ratio else None, worse=worse, judged=len(judged), wrong=[pair(wr[:, 0]), pair(wr[:, 1])])


# ---------------------------------------------------------------- 1, 2, 10. what the walks hold, and an asking made of it

def load_walk(raw, photos, up, off=0):
    """A walk's photos in its own frame (photo_ties.read_walk, no grids, the phone's own lens), and where the map has each -> dict. up: m its heights on the map were raised (eaves.looks_of)"""
    import photo_ties as PT
    import sky_open as SO
    W = PT.read_walk(raw, photos, "-", dict(PT.KNOBS, longer=1.)); n = len(W["t"]); kinds = None
    if not n:
        return dict(id=W["id"], who=off, t=np.zeros(0), laid=np.zeros(0, bool))
    for d in (photos, raw):
        f = os.path.join(d, "yard-kinds.json")
        if kinds is None and os.path.exists(f):
            kinds = json.load(open(f)); kinds = kinds.get("kinds") if isinstance(kinds, dict) else kinds
    place = W["place"].copy(); place[:, 2] += up; files = [j[0] for j in W["jobs"]]; laid = EV.laid_at(raw, W["t"]) & np.isfinite(place).all(1) & np.isfinite(W["turn"])
    try:
        win = json.load(open(os.path.join(raw, "onref.json"))).get("windows") or []
    except (OSError, ValueError):
        win = []
    sd = SO.sure_of(raw, W["t"]) if any(x.get("sd") is not None and x.get("t") is not None for x in win) else np.full(n, np.nan)      # (a walk the reference put has no word of its own doubt: what its photos say of the wall's place stands for it)
    return dict(id=W["id"], who=off, t=W["t"], C=W["C"], R=W["R"], lens=W["lens"], wh=W["wh"], place=place, turn=W["turn"], size=W["size"], laid=laid, stretch=np.searchsorted(np.sort(W["bounds"]), W["t"]), files=files, lab=[EV.names_in(f.rsplit(".", 1)[0], kinds, EV.OVER, EV.OVER_PHONE) for f in files], sd=sd)


def small(a):
    """One photo from its file: shrunk by area to the camera's own pixels -> grey u8, its lines (want), its blur"""
    f, want = a; cv2.setNumThreads(1); g = cv2.imread(f, cv2.IMREAD_GRAYSCALE)
    if g is None:
        return None
    w = int(round(g.shape[1] * TALL / g.shape[0])); g = cv2.resize(g, (w, TALL), interpolation=cv2.INTER_AREA) if g.shape[0] != TALL else g; s = segs(g) if want else (None, None); return g, s[0], s[1], blur_of(g)


def frame_of(F, w):
    """Wall w of eaves.walls_of -> Wall, its feet (rows of F) along x, and its frame: corner (m, on the map), x and y axes, height of its zero"""
    f = np.flatnonzero(F["wall"] == w); n = F["N"][f[0]]; a = np.array([n[1], -n[0]]); u = F["Q"][f] @ a; o = np.argsort(u); f, u = f[o], u[o]; q0 = F["Q"][f[0]] - .5 / FT * a; base = float(np.median(F["low"][f])); return Wall((u - u[0]) * FT + .5, (F["low"][f] - base) * FT, (F["top"][f] - base) * FT), f, dict(q0=q0, a=a, n=n, base=base)


def carried(W, B, wall, st, lens):
    """The photos of one stretch of a walk that see this wall, and the wall's place in the walk by each: its place on the map undone, and the middle of those answers -> (Seen of every photo near it, how it lies), or None.
    Written the other way round: the walk's own path in the wall's frame, in the map's feet"""
    ok = W["laid"] & (W["stretch"] == st); ax = np.array([[*B["a"], 0], [*B["n"], 0], [0, 0, 1.]]); to = lambda p: (np.atleast_2d(p) - [*B["q0"], B["base"]]) @ ax.T * FT; back = lambda p: np.atleast_2d(p) / FT @ ax + [*B["q0"], B["base"]]  # noqa: E731
    if ok.sum() < 4:
        return None
    k = np.flatnonzero(ok); L = lenses(W, lens)
    c, s = np.cos(W["turn"]), np.sin(W["turn"]); Z = np.zeros((len(c), 3, 3)); Z[:, 0, 0], Z[:, 0, 1], Z[:, 1, 0], Z[:, 1, 1], Z[:, 2, 2] = c, -s, s, c, 1; Cm = to(W["place"][k]); Rm = np.einsum("ij,njk,nkl->nil", ax, Z[k], W["R"][k]).transpose(0, 2, 1); M = Seen(Cm, Rm, L[k], W["t"][k], W["im"][k]); X = np.stack([wall.x, 0 * wall.x, wall.top], 1); see = []
    for i in range(M.n):
        if M.C[i, 1] > 1 and (np.hypot(M.C[i, 0] - wall.x, M.C[i, 1]) <= FAR).any():
            p, d = M.proj(i, X); see.append(bool((M.inside(p) & (d > 1)).any()))
        else:
            see.append(False)
    see = np.flatnonzero(see)
    if len(see) < 4:
        return None
    j = k[see]; mid = back(np.array([(wall.x[0] + wall.x[-1]) / 2, 0, float(np.median(wall.top))]))[0]; A = W["C"][j] + np.einsum("nji,nj->ni", Z[j], mid - W["place"][j]) / W["size"][j][:, None]; m = np.median(A, 0); q0 = W["turn"][j][0]; q = q0 + np.median((W["turn"][j] - q0 + np.pi) % (2 * np.pi) - np.pi); s = float(np.median(W["size"][j]))
    T = np.array([[math.cos(q), -math.sin(q), 0], [math.sin(q), math.cos(q), 0], [0, 0, 1.]]); C = to(mid + s * (W["C"][k] - m) @ T.T); R = np.einsum("ij,jk,nkl->nil", ax, T, W["R"][k]).transpose(0, 2, 1); off = np.linalg.norm(A - m, axis=1) * s * IN; sd = W["sd"][j]; sd = float(np.median(sd[np.isfinite(sd)])) * IN if np.isfinite(sd).any() else 0.
    return Seen(C, R, L[k], W["t"][k], W["im"][k], [W["S"][i] for i in k] if "S" in W else None, [W["SW"][i] for i in k] if "S" in W else None, [W["lab"][i] for i in k], k), dict(seen=len(see), spread=[float(v) for v in np.percentile(off, (50, 80))], doubt=max(float(np.median(off)), sd) / 12)


def lenses(W, lens):
    a, k = LENS[lens]; H, w = W["im"].shape[1:]; f = np.array([w, H]) / W["wh"]; return np.c_[W["lens"][:, 0] * f[:, 0] * a, W["lens"][:, 1] * f[:, 1] * a, W["lens"][:, 2] * f[:, 0], W["lens"][:, 3] * f[:, 1], np.full(len(f), k)]


def pool_of(P, wall):
    """Step 2: the photos within 60 ft that hold a run from 1 ft under its known top to 3.5 ft over it; of more than 60 those that leave the evenest times -> their rows"""
    on = np.zeros(P.n, bool)
    for x0, x1, feet in wall.runs:
        xc, top = (x0 + x1) / 2, float(np.median(wall.top[feet])); q = np.array([[a, 0., b] for a in (xc - 1, xc + 1) for b in (top - UNDER, top + OVER)])
        for i in np.flatnonzero(~on):
            on[i] = P.C[i, 1] > 1 and math.hypot(P.C[i, 0] - xc, P.C[i, 1]) <= FAR and P.holds(i, q)
    k = list(np.flatnonzero(on)); k.sort(key=lambda i: P.t[i])
    while len(k) > MOST:                        # (the photo whose neighbours in time stand closest goes; the first and the last stay)
        t = P.t[k]; gap = t[2:] - t[:-2]; del k[1 + int(np.argmin(gap))]
    return np.array(k, int)


_G = {}                                         # what the askings share, had by the processes that ask when they are started


def job(j):
    """One asking by number: (wall, walk, stretch, what) -> its answer; no place in it but the wall's own frame"""
    w, i, st, what = j; cv2.setNumThreads(1); wall, feet, B = _G["frames"][w]; W = _G["walks"][i]; out = {}
    for lens in (("bend", "longer") if what == "A" else (_G["lens"],)):
        got = carried(W, B, wall, st, lens)
        if got is None:
            return None
        P, lay = got; k = pool_of(P, wall)
        if len(k) < 4:
            return None
        P = P.cut(k)
        if what == "A":
            h = half(P, wall)
            if h is None:
                return None
            out[lens] = dict(h, why=why_not(P, wall)) if lens == "bend" else h
        else:
            b = [q for q, (_, _, f) in enumerate(wall.runs) if _G["building"][feet[f]].any()]; out = ask(P, wall, NULLS if b else (), bool(b), set(b), _G.get("look"))
    return dict(out, wall=w, walk=i, stretch=st, lay=lay)


def all_of(jobs, n, until, say, t0):
    """Every asking, dealt to the cores, the longest first -> answers in the jobs' own order; None: out of time, and nothing of it is judged"""
    size = [len(_G["frames"][j[0]][0].runs) * min(MOST, int((_G["walks"][j[1]]["laid"] & (_G["walks"][j[1]]["stretch"] == j[2])).sum())) for j in jobs]; o = sorted(range(len(jobs)), key=lambda i: (-size[i], i)); out = [None] * len(jobs)
    if n <= 1:
        for c, i in enumerate(o):
            if time.time() > until:
                return None
            out[i] = job(jobs[i])
        return out
    with mp.get_context("fork").Pool(n) as X:
        A = [(i, X.apply_async(job, (jobs[i],))) for i in o]; last = time.time()
        for c, (i, a) in enumerate(A):
            while True:
                try:
                    out[i] = a.get(max(.1, min(5., until - time.time()))); break
                except mp.TimeoutError:
                    if time.time() > until:
                        X.terminate(); return None
            if time.time() - last > 300:
                last = time.time(); say(f"[{time.time() - t0:4.0f} s] {c + 1} of {len(A)} askings done.")
    return out


def held(made, walks, K, say, t0):
    """What the walks hold, as eaves.py run has it, by its own functions: the looks, how much each walk's heights were raised, the walls with their words, and the lidar's ground (to set heights on one zero, and nothing else)"""
    import base64
    import zlib
    import sky_open as SO
    J = json.load(open(os.path.join(made, "lidar-built.json"))); w, h, cm = J["w"], J["h"], J["cellM"]; g = np.frombuffer(zlib.decompress(base64.b64decode(J["ground"])), "<i2").reshape(h, w).astype(float); g[g == -32768] = np.nan; g = g / 100 + J["groundBaseM"]

    def lidar(e, n):
        c, r = np.floor(e / cm).astype(int) - J["i0"], np.floor(n / cm).astype(int) - J["j0"]; ok = (c >= 0) & (r >= 0) & (c < w) & (r < h); v = np.full(len(e), np.nan); v[ok] = g[r[ok], c[ok]]; return v
    L, up, (photos, left) = EV.looks_of(walks, lidar, K, say, t0)
    if not len(L["C"]):
        say("NO PHOTO OF A LAID STRETCH: nothing to ask."); return None
    own = [(raw, SO.own_ground(raw)) for raw, _ in walks if up.get(raw) is not None]; own = [np.stack([a[0], a[1], a[2] + up[raw]]) for raw, a in own if a is not None]
    if not own:
        say("NO GROUND OF THE WALKS' OWN: nothing to stand the walls on."); return None
    ground = EV.grounds(*np.concatenate(own, 1)); S = []
    for i, (raw, _) in enumerate(walks):
        if up.get(raw) is not None:
            try:
                S += EV.planes_of(raw, up[raw], i, K)[0]
            except ValueError as e:
                say(f"   one walk not asked for its planes: {e}")
    R, _, _, stood = EV.rims_of(made, lambda p: (lambda v: np.where(np.isfinite(v), v, lidar(*np.asarray(p, float).T)))(ground(p)), K); F = EV.walls_of(S + R, ground, K); F["word"] = EV.words_of(F, L, stood, K); F["over"] = tops_apart(F, S, R, K); return L, up, F, lidar


def tops_apart(F, S, R, K):
    """How far (ft) the map's solid stands over ARCore's own plane, on each foot held by the solid with a plane of the same wall by it (within eaves.once's 2.5 ft: the two are often held as two lines); nan: no such foot. A foot's known top is the higher of its pieces', and a solid square on a rim may be gutter or roof:
    a wall held 1 ft or more over its eave is searched too high, and its true edge falls where the marks are asked. A warning, and in no rule"""
    out = np.full(len(F["Q"]), np.nan)
    if not S or not R or not len(out):
        return out
    P = [(np.concatenate([x["p"] for x in A]), np.concatenate([x["top"] for x in A]), np.concatenate([np.repeat(np.asarray(x["t"])[None], len(x["p"]), 0) for x in A])) for A in (S, R)]
    for i in np.flatnonzero(F["src"] & 2):
        v = []
        for p, h, t in P:
            q = p - F["Q"][i]; k = (np.abs(q @ F["T"][i]) <= .5 / FT + .02) & (np.abs(q @ F["N"][i]) <= K["alike"]) & (np.abs(t @ F["T"][i]) > math.cos(math.radians(2 * K["bend"]))); v.append(h[k].max() if k.any() else np.nan)
        out[i] = (v[1] - v[0]) * FT
    return out


# ---------------------------------------------------------------- step B: borne out, counted, judged

def near(a, b, dx=0.):
    """Whether line b, dx ft along from line a, is as near as step 8 asks"""
    return abs(a["h"] + a["m"] * dx - b["h"]) <= NEAR[0] and abs(a["o"] - b["o"]) <= NEAR[1] and abs(a["m"] - b["m"]) <= NEAR[2]


def borne(A, which=None):
    """Step 8: which told lines are borne out. A: the askings; which: these walks alone. -> {(wall, run, moved, marks): [dict(line.., walk, stretch, how: set of near, spells, walk)]}, every told line; how empty: alone"""
    T = {}
    for a in A:
        if which is not None and a["walk"] not in which:
            continue
        X = {(r["run"], r["moved"], r["marks"]): r for r in a["runs"] if r["state"] == "told"}
        for (k, dy, mk), r in X.items():
            how = {"near"} if any((q, dy, mk) in X and abs(X[q, dy, mk]["x"] - r["x"]) <= 2 * RUN + .1 and near(r["line"], X[q, dy, mk]["line"], X[q, dy, mk]["x"] - r["x"]) for q in (k - 2, k - 1, k + 1, k + 2)) else set()
            if r["line"]["spells"] >= 2:
                how.add("spells")
            T.setdefault((a["wall"], k, dy, mk), []).append(dict(r["line"], walk=a["walk"], stretch=a["stretch"], how=how, lay=a["lay"]["doubt"]))
    for v in T.values():
        for x in v:
            if any(y["walk"] != x["walk"] and near(x, y) for y in v):
                x["how"].add("walk")
    return T


def middle(v):
    """Another walk's line for the same run: both kept; the middle, weighed by doubt, is what is shown -> dict(o, h, m, do, dh)"""
    a, b = (1 / np.array([math.hypot(x[k], x["lay"]) for x in v]) ** 2 for k in ("do", "dh")); w = lambda q, k: float((q * [x[k] for x in v]).sum() / q.sum()); return dict(o=w(a, "o"), h=w(b, "h"), m=w(b, "m"), do=float(a.sum() ** -.5), dh=float(b.sum() ** -.5))  # noqa: E731


class Lot:
    """The walls and what was asked of them, for the feet to be counted on"""

    def __init__(s, F, frames, K):
        s.F, s.fr, s.K = F, frames, K; s.x = np.zeros(len(F["Q"])); s.base = np.zeros(len(F["Q"]))
        for w, (wall, f, B) in frames.items():
            s.x[f], s.base[f] = wall.x, B["base"]

    def feet(s, w, k):
        return s.fr[w][1][s.fr[w][0].runs[k][2]]

    def mark(s, keys):
        v = np.zeros(len(s.F["Q"]), bool)
        for w, k in keys:
            v[s.feet(w, k)] = True
        return v

    def runs_once(s, keys):
        """How many runs of wall these are, a wall held as two lines counted once (eaves.once): told marks among themselves, asked runs among themselves"""
        on = EV.once(s.F, s.mark(keys), K=s.K); return sum(bool(on[s.feet(*q)].mean() >= .5) for q in keys)

    def once(s, shown, moved=0.):
        """{(wall, run): line} -> the feet they stand over, each once (eaves.once), and by foot how far out and how high, m on the map"""
        n = len(s.F["Q"]); on, d, h = np.zeros(n, bool), np.full(n, np.nan), np.full(n, np.nan)
        for (w, k), L in shown.items():
            wall = s.fr[w][0]; f = s.feet(w, k); xc = (wall.runs[k][0] + wall.runs[k][1]) / 2; on[f] = True; d[f] = L["o"] / FT; h[f] = (L["h"] + L["m"] * (s.x[f] - xc)) / FT + s.base[f]
        return EV.once(EV.moved(s.F, out=moved / FT), on, d, h, s.K), d, h


def built(F, on):
    return int((on & (F["word"] == 1)).sum())


def left_out(P0, keep=lambda w, k: True):
    """Rule 2: the runs at which two walks each placed a line and neither needed the other for it -> [(wall, run, [(line, line)])]"""
    rows = []
    for (w, k), v in sorted(P0.items()):
        s = {}
        for x in v:                             # (a walk with two stretches there speaks once, by the surer)
            if x["how"] - {"walk"} and (x["walk"] not in s or x["do"] < s[x["walk"]]["do"]):
                s[x["walk"]] = x
        q = [s[i] for i in sorted(s)]
        if len(q) > 1 and keep(w, k):
            rows.append((w, k, [(a, b) for i, a in enumerate(q) for b in q[i + 1:]]))
    return rows


def apart_by(rows):
    """-> in off each other in height and in how far out, every pair; the walls and the walks they are of"""
    P = [(a, b, w) for w, _, p in rows for a, b in p]; return np.array([(a["h"] - b["h"]) * 12 for a, b, _ in P]), np.array([(a["o"] - b["o"]) * 12 for a, b, _ in P]), {w for _, _, w in P}, {x["walk"] for a, b, _ in P for x in (a, b)}


def rule_1(F_, N0, C, marks, runs, asked=None):
    """The count by 6.82 (3) 1: ft placed, ft on the moved walls, ft that could be told, marks told, runs of marks. asked: the runs that the 50 are counted of, where it is not those the marks are shared over: a run is asked of each walk by itself, and a wall of 251 ft has hardly more than 50 that are each counted once"""
    asked = runs if asked is None else asked
    if F_ - N0 >= 40 and N0 <= F_ / 3 and F_ >= C / 4 and asked >= 50 and marks <= runs / 20:
        return "PASSES"
    why = [t for bad, t in ((C >= 80 and F_ - N0 < 15, "under 15 ft over the null where 80 ft or more could be told"), (F_ >= 15 and N0 > F_ / 2, "the null is over half of it"), (runs > 0 and marks > runs / 10, "marks on the wall's own face told in more than 1 run of 10")) if bad]
    return "FAILS (" + "; ".join(why) + ")" if why else "NOT TOLD (under 80 ft could be told: the walks went along the walls, or too near one-storey eaves; the cure is a walk)" if C < 80 else "THIN, no pass (" + "; ".join(t for bad, t in ((F_ - N0 < 40, "under 40 ft over the null"), (N0 > F_ / 3, "the null is over a third of it"), (F_ < C / 4, "under a quarter of what could be told"), (asked < 50, f"marks asked of only {asked} runs, 50 are wanted"), (marks > runs / 20, "marks told in more than 1 run of 20")) if bad) + ")"


def worse_of(*words):
    """Of the same rule read in several ways, the word hardest on the lot"""
    return min(words, key=lambda v: 0 if v.startswith("FAILS") else 2 if v == "PASSES" else 1)


def null_asked(null, on, true):
    """The null by the feet of it that were asked: a moved wall is held by fewer photos when it is moved toward the walker. null: ft found by way of moving, on: ft asked there, true: ft asked of the walls where they are -> ft"""
    a = sum(min(v, true) for v in on); return sum(null) * true / a if a else math.inf


def rule_2(high, out, runs, walls, walks, loose=False):
    """The place by a walk left out, 6.82 (3) 2: in off each other in height and how far out, all pairs. loose: the first lot's bars"""
    if runs < 8 or walls < 3 or walks < 3:
        return "NOT TOLD (under 8 runs, 3 walls or 3 walks)"
    h, o = np.abs(high), np.abs(out); agree = float(np.mean((h <= 8) & (o <= 18))); (a, b), (c, d) = ((10, 15), (12, 20)) if loose else ((6, 12), (8, 14)); H, O = pair(h), pair(o); up, across = H[0] <= a and H[1] <= b, O[0] <= c and O[1] <= d
    if agree < .5 or H[0] > 12:
        return "FAILS (" + ("under half of the pairs agree" if agree < .5 else "the middle height is over 12 in off") + ")"
    if agree >= 2 / 3 and up and across:
        return "PASSES"
    return f"BETWEEN, no pass (pairs that agree {'enough' if agree >= 2 / 3 else 'under 2 in 3'}; height {'passes' if up else 'does not'}, how far out {'passes' if across else 'does not'})"


def rule_3(place, height, gutters, feet, told, empty):
    """The twin's gutters and its empty air, 6.82 (3) 3"""
    air = empty > .25 * told if told else False; few = gutters < 3 or feet < 20; mute = " (the twin can speak of no foot of the lines' air)" if not told else ""
    if air or (not few and (height[0] > 12 or place[0] > 12)):
        return "FAILS (" + ("lines where the twin saw empty air" if air else "a middle over 12 in off") + ")"
    return "NOT TOLD" + (" (under 3 gutters or 20 ft)" if few else mute) if few or mute or not (height[0] <= 6 and height[1] <= 10 and place[0] <= 8 and place[1] <= 12 and empty <= .1 * told) else "PASSES"


def the_lot(a, b, c):
    """THE LOT, 6.82 (3)"""
    p = [v.split(" (")[0].split(",")[0] for v in (a, b, c)]
    return "FAILS" if "FAILS" in p else "PASSES" if p[0] == p[1] == "PASSES" and p[2] != "NOT ASKED" else "no pass: the edge is seen, its place not proved" if p[0] == "PASSES" and p[1] == "NOT TOLD" and p[2] != "NOT ASKED" else "no pass (" + ", ".join(f"{i} {v}" for i, v in enumerate(p, 1)) + ")"


NO_TWIN, NO_AIR = "NOT ASKED (no twin was given, and the lot was not said to be the first: no pass without it)", "NOT ASKED (the twin's empty air was not given: no pass without it)"


def after_shift(rows, lot):
    """Beside rule 2: the pairs with one shift taken out for each two walks (how they are set on one another), where 5 pairs or more tell it -> dict(pairs, walks, high, out), or None"""
    B = {}
    for w, _, p in rows:
        for a, b in p:
            B.setdefault((a["walk"], b["walk"]), []).append((*lot.fr[w][2]["n"], (a["h"] - b["h"]) * 12, (a["o"] - b["o"]) * 12))
    H, V = [], []; B = {k: np.array(v) for k, v in B.items() if len(v) >= 5}
    for v in B.values():
        q = np.linalg.lstsq(v[:, :2], v[:, 3], rcond=1e-3)[0]; H += list(v[:, 2] - np.median(v[:, 2])); V += list(v[:, 3] - v[:, :2] @ q)
    return dict(pairs=len(H), walks=len(B), high=pair(H), out=pair(V)) if B else None


def judge_b(A, lot, L, which=None, say=print, roof=None, twin=None, ev=None, loose=False, ids=(), title=""):
    """Step B's answer for these walks (None: all of them), from the askings as they are: nothing is asked again -> dict"""
    F = lot.F; A = [a for a in A if which is None or a["walk"] in which]; T = borne(A); n = len(F["Q"]); O = {}; true = {}; say(f"== {title}: {len(A)} askings, {len({a['walk'] for a in A})} walks.")
    for a in A:
        for r in a["runs"]:
            if not r["moved"] and not r["marks"]:
                true.setdefault((a["wall"], r["run"]), []).append((a, r))
    placed = lambda dy: {(w, k): [x for x in v if x["how"]] for (w, k, d, m), v in T.items() if d == dy and not m and any(x["how"] for x in v)}  # noqa: E731
    P0 = placed(0.); show = {q: middle(v) for q, v in P0.items()}; one, d, h = lot.once(show); O["placed"] = built(F, one); O["by_word"] = EV.by_word(F, one)
    asked = lot.mark([q for q, v in true.items() if any(r["n"] >= 4 for _, r in v)]); can = lot.mark([q for q, v in true.items() if any(r["can"] < SURE and r["held"] >= 4 for _, r in v)]); O["asked"], O["can"] = (built(F, EV.once(F, on, K=lot.K)) for on in (asked, can)); O["wall"] = built(F, EV.once(F, np.ones(n, bool), K=lot.K))
    ran = lambda dy, m=False: {(a["wall"], r["run"]) for a in A for r in a["runs"] if r["moved"] == dy and r["marks"] == m and r["n"] >= 4}; wide = [built(F, EV.once(EV.moved(F, out=dy / FT), lot.mark(ran(dy)), K=lot.K)) for dy in NULLS]; far = {}; null = []; nb = {}; theirs = 0  # noqa: E731
    for q, v in true.items():
        far[q] = [x for _, r in v for x in r.get("farther", ())]
    for dy in NULLS:
        v = placed(dy); s = {q: middle(x) for q, x in v.items()}; on, _, _ = lot.once(s, dy); null.append(built(F, on))
        for q, x in v.items():
            k = backdrop(x); ft = int((on & lot.mark([q]) & (F["word"] == 1)).sum()); nb[k] = nb.get(k, 0) + ft; theirs += ft * any(near(dict(o=s[q]["o"] + dy, h=s[q]["h"], m=s[q]["m"]), dict(o=e[0], h=e[1], m=e[2])) for e in far.get(q, ()))
    O["null"] = null; O["N0"] = float(np.mean(null)); mk = [(a["wall"], r["run"], r["state"] == "told", a["walk"]) for a in A for r in a["runs"] if r["marks"] and r["n"] >= 4]; O["marks"] = [sum(x[2] for x in mk), len(mk)]; O["marks_once"] = [lot.runs_once({x[:2] for x in mk if x[2]}), lot.runs_once({x[:2] for x in mk})]; O["marks_placed"] = sum(bool(x["how"]) for (_, _, _, m), v in T.items() if m for x in v)
    O["null_asked"], O["null_of_others"], O["N0_asked"] = wide, theirs, null_asked(null, wide, O["asked"]); moved_ = ", ".join(f"{v} at {abs(q):g} ft farther {'out' if q > 0 else 'back'} (of {w} asked)" for q, v, w in zip(NULLS, null, wide))
    say(f"1. THE COUNT, ft of building wall, each once: held {O['wall']:,}, asked by 4 photos or more {O['asked']:,}, that COULD be told by any walk {O['can']:,} (C). EDGE PLACED: {O['placed']:,} (F). The same walls moved: {moved_}: {O['N0']:.1f} in the mean (N0). MARKS on the walls' own faces: told in {O['marks'][0]} of {O['marks'][1]} runs asked ({O['marks_placed']} borne out; by runs of wall, each once: {O['marks_once'][0]} of {O['marks_once'][1]}).")
    two = [rule_1(O["placed"], O["N0"], O["can"], *m, O["marks"][1]) for m in (O["marks"], O["marks_once"])]; O["rule1"] = worse_of(*two); O["rule1_ways"] = two; more = O["N0_asked"] if math.isfinite(O["N0_asked"]) else math.inf
    if O["rule1"] == "PASSES" and rule_1(O["placed"], more, O["can"], *O["marks_once"], O["marks"][1]) != "PASSES":
        O["rule1"] = "THIN, no pass (the moved walls were asked on too few of their feet for their nothing to count as none)"
    say(f"   The null by the feet of it that were asked: {f'{more:.1f} ft' if math.isfinite(more) else 'not asked at all'}. Of the {sum(null)} ft found on the moved walls {theirs} lie on a line the wall itself, unmoved, told as another thing's edge (a true edge farther off, and no fault of the tool's); the count is not changed for it.")
    say(f"   BY RULE 1: {O['rule1']}. (Marks shared by runs asked: {two[0].split(' (')[0]}; by runs of wall, each once: {two[1].split(' (')[0]}; the worse counts. Rule 1 does not see a line in a wrong place: made-up, 4 to 15 in 100 of the feet placed were. Rules 2 and 3 do.)")
    MK = [(x, float(np.median(lot.fr[w][0].top[lot.fr[w][0].runs[k][2]])) - x["h"]) for (w, k, d_, m), v in sorted(T.items()) if m for x in v]
    if MK:
        up_ = sum(v < 3 and x["behind"] in (2, 4) for x, v in MK); O["marks_high"] = up_; say(f"   The marks told lie {cuts([v for _, v in MK], (20, 50, 80))} ft under the known top (20 / 50 / 80%). {up_} of the {len(MK)} within 3 ft of it with sky or a plant over them: those are sooner the roof's edge of a wall held too high than marks on its face. The word above stands as the rule has it; it is to be read with this.")
    # 2. a walk left out: lines neither of which leans on the other
    rows = left_out(P0, lambda w, k: (one & lot.mark([(w, k)]) & (F["word"] == 1)).sum() * 2 >= len(lot.feet(w, k))); H, V, W_, K_ = apart_by(rows)
    O["pairs"] = dict(pairs=len(H), runs=len(rows), walls=len(W_), walks=len(K_), agree=float(np.mean((np.abs(H) <= 8) & (np.abs(V) <= 18))) if len(H) else None, high=pair(H), out=pair(V)); O["rule2"] = rule_2(H, V, len(rows), len(W_), len(K_), loose)
    say(f"2. THE PLACE, BY A WALK LEFT OUT: {len(H)} pairs of walks that each placed a line at the same run by themselves, {len(rows)} runs, {len(W_)} walls, {len(K_)} walks: {pc(O['pairs']['agree'] * len(H) if len(H) else 0, len(H))} within 8 in high and 18 in out; off each other {r1(O['pairs']['high'])} in high, {r1(O['pairs']['out'])} in out (50 / 80%).")
    deal = [(a, q[2][0][1]) for i, p in enumerate(rows) for a, _ in p[2][:1] for q in rows if q[0] != p[0]]; deal = np.array([[(a["h"] - b["h"]) * 12, (a["o"] - b["o"]) * 12] for a, b in deal]).reshape(-1, 2); sp = [e for v in P0.values() for x in v for e in x.get("spell", [])]; O["dealt"] = float(np.mean((np.abs(deal[:, 0]) <= 8) & (np.abs(deal[:, 1]) <= 18))) if len(deal) else None; O["spells"] = pair(sp)
    say(f"   Beside it, in no rule: the same pairs dealt to other walls agree in {pc(O['dealt'] * len(deal) if len(deal) else 0, len(deal))} of {len(deal)} (eaves alike all over would flatter it); the line by one spell of a walk, off by {r1(O['spells'])} in on the photos of its other spells ({len(sp)}). BY RULE 2 ({'the looser lot' if loose else 'the lot whose walks tie closely'}): {O['rule2']}.{' (Made-up, a good lot of nine walls comes out BETWEEN some 3 times in 10, by how the walks are set and by one walk telling the gutter, the other its foot.)' if O['rule2'].startswith('BETWEEN') else ''}")
    sh = after_shift(rows, lot)
    if sh:
        O["shifted"] = sh; say(f"   And in no rule: with one shift taken out for each two walks ({sh['pairs']} pairs of {sh['walks']} such twos with 5 or more), the same lines lie {r1(sh['high'])} in high and {r1(sh['out'])} in out off each other: what is left is the lines' own; the rest is how the walks are set.")
    # 3. the twin
    if twin is not None:
        bt = one & (F["word"] == 1); I = []; quiet = lambda s: None  # noqa: E731
        for (w, k), x in show.items():
            f = lot.feet(w, k); f = f[bt[f]]        # (only a building's edge counts, here as in rule 1)
            if len(f):
                X = [dict(d=x["o"] / FT, h=float(np.mean(h[f])), feet=f, wall=w)]; g = [(EV.by_twin(F, X, [t], lot.K, None, quiet), j) for j, t in enumerate(twin)]; g = [(q["feet"], q["place"][0], q["height"][0], j) for q, j in g if q["gutters"]]
                if g:
                    _, pl, hi, j = max(g, key=lambda v: v[0]); a, b = twin[j]["a"][:2], twin[j]["b"][:2]; m = np.linalg.norm(b - a); u = (F["Q"][f] - a) @ (b - a) / m; I.append((int(((u > -.15) & (u < m + .15)).sum()), pl, hi, j))          # (its feet that stand at that gutter: by_twin counts from a line's first foot's middle to its last's, a quarter short on so short a line)
        ft = np.array([v[0] for v in I], int); pl, hi = (np.repeat([v[j] for v in I], ft) if I else np.zeros(0) for j in (1, 2)); air = lambda on: EV.false_ones(F, [dict(feet=lot.feet(w, k), d=x["o"] / FT, h=float(np.mean(h[lot.feet(w, k)]))) for (w, k), x in show.items()], ev, quiet, on) if ev is not None else dict(told=0, empty=0); E, E_ = air(bt), air(one & ~bt); O["twin"] = dict(gutters=len({v[3] for v in I}), of=len(twin), feet=int(ft.sum()), place=pair(pl), height=pair(hi), **E, others_told=E_["told"], others_empty=E_["empty"])
        O["rule3"] = rule_3(O["twin"]["place"] or [0, 0], O["twin"]["height"] or [0, 0], O["twin"]["gutters"], O["twin"]["feet"], E["told"], E["empty"]); O["rule3"] = NO_AIR if ev is None and not loose and not O["rule3"].startswith("FAILS") else O["rule3"]; say(f"3. THE TWIN'S GUTTERS: {len(twin)}, lines at {O['twin']['gutters']} of them over {O['twin']['feet']} ft: off {r1(O['twin']['height'])} in high, {r1(O['twin']['place'])} in out (50 / 80%). Where the twin saw empty air: {E['empty']} of the {E['told']} ft it can speak of (and, in no rule, {E_['empty']} of the {E_['told']} on walls not called a building). BY RULE 3: {O['rule3']}.")
    else:
        O["rule3"] = "NOT TOLD (no twin on this lot)" if loose else NO_TWIN; say(f"3. THE TWIN'S GUTTERS. BY RULE 3: {O['rule3']}.")
    # 4. the lidar, a loose check: nothing is dropped, named or moved by it
    if roof is not None:
        O["lidar"] = beside_roof(F, one & (F["word"] == 1), d, h, roof); q = O["lidar"]; say(f"4. THE LIDAR'S ROOF EDGE, a loose check with no bar: of {O['placed']} ft placed, {q['none']} ft have none there; at the others it stands {r1(q['high'])} in off in height and {r1(q['out'])} in off in how far out (50 / 80%; the flight's own 4 in and its half-metre squares are in that). Nothing is made of it.")
    # 5, 11. what stood behind
    sky = sky_feet(F, L, which, lot.K); tab = {c: [0, 0, 0, nb.get(c, 0) / len(NULLS), 0] for c in SAID}; by = np.full(n, -1)
    for q, v in true.items():
        f = lot.feet(*q); x = P0.get(q); s = [r["behind"] for _, r in v if r["n"] >= 4]; by[f] = np.where(by[f] < 0, backdrop(x) if x else int(np.bincount(s, minlength=6).argmax()) if s else 0, by[f])
    one_a, one_c = EV.once(F, asked, K=lot.K), EV.once(F, can, K=lot.K)
    for c in SAID:
        k = (by == c) & (F["word"] == 1); tab[c][0], tab[c][1], tab[c][2], tab[c][4] = int((one_a & k).sum()), int((one_c & k).sum()), int((one & k).sum()), int((sky & asked & k).sum())
    O["behind"] = {SAID[c]: v for c, v in tab.items()}; say("5. WHAT STOOD BEHIND, by the walks' labels just over the line (over the known top where none was placed): ft asked, that could be told, placed, on the moved walls, and with sky against it by 6.80's own count: " + "; ".join(f"{SAID[c]} {v[0]}, {v[1]}, {v[2]}, {v[3]:.1f}, {v[4]} ({'SHOWN' if v[2] >= 12 and v[3] <= v[2] / 3 else 'not shown here'})" for c, v in tab.items() if any(v)) + ".")
    O["lot"] = the_lot(O["rule1"], O["rule2"], O["rule3"]); O["_"] = (T, show, one, d, h)
    beside_all(A, T, lot, O, one, true, say, ids); return O


def backdrop(v):
    """What most of a run's placed lines have just over them"""
    return int(np.bincount([x["behind"] for x in v], minlength=6).argmax())


def beside_roof(F, on, d, h, roof):
    """At each of these feet, the outermost of the lidar's roof squares within 5 ft in or out: how far off the line stands from it. A word about both"""
    T, x0, n1, de, dn = roof; s = np.arange(-1.5, 1.51, .1); H, V, none = [], [], 0
    for i in np.flatnonzero(on):
        p = F["Q"][i] + s[:, None] * F["N"][i]; c, q = np.round((p[:, 0] - x0) / de).astype(int), np.round((n1 - p[:, 1]) / dn).astype(int); ok = (c >= 0) & (q >= 0) & (c < T.shape[1]) & (q < T.shape[0]); v = np.where(ok, T[np.clip(q, 0, T.shape[0] - 1), np.clip(c, 0, T.shape[1] - 1)], np.nan); k = np.flatnonzero(np.isfinite(v))
        if len(k):
            V.append((d[i] - s[k[-1]]) * IN); H.append((h[i] - v[k[-1]]) * IN)
        else:
            none += 1
    return dict(none=none, high=pair(H), out=pair(V))


def sky_feet(F, L, which, K):
    """6.80's own count on the same walls: the feet with an edge against the sky, by these walks' looks (eaves.asked, crossed)"""
    n = len(F["Q"])
    if L is None or not len(L["C"]):
        return np.zeros(n, bool)
    k = np.ones(len(L["C"]), bool) if which is None else np.isin(L["walk"], list(which)); m = len(k); q = {a: v[k] if isinstance(v, np.ndarray) and len(v) == m and a in ("C", "R", "F", "WH", "walk", "t", "sky", "size", "lab", "lsize") else v for a, v in L.items()}
    if not k.any():
        return np.zeros(n, bool)
    c = EV.crossed(F, q, *EV.asked(F, q, K), K); return EV.once(F, (c[2] == 1) | (c[2] == 2), c[0][:, 0], c[0][:, 1], K)


def beside_all(A, T, lot, O, one, true, say, ids):
    """Also printed, in no rule"""
    F = lot.F; b = F["word"] == 1; ft = lambda keys: int((EV.once(F, lot.mark(keys), K=lot.K) & b).sum())  # noqa: E731
    told = {(w, k): v for (w, k, dy, m), v in T.items() if not dy and not m}; alone = [q for q, v in told.items() if not any(x["how"] for x in v)]; state = lambda s: [q for q, v in true.items() if q not in told and any(r["state"] == s for _, r in v)]; hi, wi = state("height"), [q for q in state("cable")]; O["height_only"], O["alone"], O["cables"] = ft(hi), ft(alone), ft(wi)  # noqa: E731
    how = {k: sum(k in x["how"] for v in told.values() for x in v) for k in ("near", "spells", "walk")}; say(f"BESIDE IT, in no rule. HEIGHT ONLY (past it is something else, how far out not sure): {O['height_only']} ft; ALONE (sure, not borne out): {O['alone']} ft; POSSIBLE CABLES, not counted: {O['cables']} ft; lines farther behind or out than can be told, another thing's edge: {sum(len(r.get('farther', ())) for v in true.values() for _, r in v)}. Told lines borne out by the next run or the one after {how['near']}, by two spells {how['spells']}, by another walk {how['walk']}. Placed on walls called {EV.said({k: v for k, v in O['by_word'].items()})}.")
    Y = [r["line"] for q in hi for _, r in true[q] if r["state"] == "height"]
    if Y:
        say(f"   Those heights: {cuts([y['h'] for y in Y], (20, 50, 80))} ft over the wall's foot, as if {cuts([y['o'] for y in Y], (20, 50, 80))} ft out of the wall (20 / 50 / 80% of {len(Y)}); the file has each, marked for what it is.")
    lows = {q: v for q, v in told.items() if any(x["how"] for x in v) and np.median((F["top"] - F["low"])[lot.feet(*q)]) * FT < 9}; beat = [q for q, v in lows.items() if any(e[3] >= .5 * x["score"] for _, r in true[q] for e in r.get("farther", ()) for x in v if x["how"])]; O["low"] = [ft(list(lows)), ft(beat)]
    if lows:
        say(f"   ONE-STOREY WALLS (known under 9 ft): {O['low'][0]} ft placed, {O['low'][1]} of them with another line farther off at least half as strong. Made-up, 1 to 7 in 24 of such lines were a higher roof's behind told as this wall's own: nothing is to be built on them.")
    X = [x for v in told.values() for x in v]; q = lambda f, d=1: cuts([f(x) for x in X], d=d)  # noqa: E731
    if X:
        say(f"   The told lines stand {cuts([x['o'] for x in X], (20, 50, 80))} ft out of the wall as held (20 / 50 / 80%), {sum(x['o'] > 5 / 12 and x['o'] > 2 * x['do'] for x in X)} of {len(X)} hang (5 in or more out and twice their doubt); by {q(lambda x: x['n'], 0)} photos (50 / 80%); past them something else by the strips in {sum(x['up'] == 'else' for x in X)}, by the labels in {sum(x['labels'] for x in X)}; the best rival {q(lambda x: 100 * x['rival'], 0)}% as strong. The word of doubt {q(lambda x: 12 * x['dh'])} in high, {q(lambda x: 12 * x['do'])} in out; each photo left out in turn asks {q(lambda x: x['ratio'][1])} times the fit's own in height, {q(lambda x: x['ratio'][0])} in how far out (over 2, more was said: {sum(max(x['ratio']) > 2 for x in X)}).")
        say("   MIND: the photos of one walk share their error, so leaving one out does not show it. Made-up, the miss at 80% was 0.9 to 1.4 of the doubt told in height, 1.3 to 2.2 in how far out: the word is too small there.")
    if any(x["how"] for x in X):
        row = lambda name, S, key: say(f"   {name}: " + "; ".join(f"{t} {ft([q for q, v in true.items() if key(q, v, z) and any(r['n'] >= 4 for _, r in v)])}, {ft([q for q, v in true.items() if key(q, v, z) and any(r['can'] < SURE and r['held'] >= 4 for _, r in v)])}, {int((one & b & lot.mark([q for q, v in true.items() if key(q, v, z)])).sum())}" for t, z in S) + ".")  # noqa: E731
        tall = lambda q: float(np.median((F["top"] - F["low"])[lot.feet(*q)]) * FT); row("BY HOW HIGH THE WALL IS KNOWN, ft asked, could be told, placed", (("under 9 ft", (0, 9)), ("9 to 13", (9, 13)), ("over 13", (13, 99))), lambda q, v, z: z[0] <= tall(q) < z[1]); row("BY HOW MUCH THE PHOTOS' DISTANCE CHANGED, the same", (("under 1.3 times", (0, 1.3)), ("1.3 to 2", (1.3, 2)), ("over 2", (2, 1e9))), lambda q, v, z: z[0] <= max(r["change"] for _, r in v) < z[1])  # noqa: E731
    for i in sorted({a["walk"] for a in A}):
        S = [a for a in A if a["walk"] == i]; v = [(w, k) for (w, k), x in told.items() if any(y["walk"] == i and y["how"] for y in x)]; q = [k for k, x in true.items() if any(a["walk"] == i and r["n"] >= 4 for a, r in x)]; c = [k for k, x in true.items() if any(a["walk"] == i and r["can"] < SURE and r["held"] >= 4 for a, r in x)]
        say(f"   walk {ids[i] if len(ids) > i else i + 1}: {len(S)} askings, {sum(a['trued'] for a in S):,} of {sum(a['n'] for a in S):,} photos trued; {ft(q)} ft asked, {ft(c)} could be told, a line of its own placed on {ft(v)}; the wall's place by its photos spread {cuts([a['lay']['spread'][0] for a in S])} in.")


# ---------------------------------------------------------------- a real lot

def rounded(v):
    if isinstance(v, dict):
        return {k: rounded(x) for k, x in v.items()}
    if isinstance(v, (list, tuple)):
        return [rounded(x) for x in v]
    if isinstance(v, set):
        return sorted(v)
    if isinstance(v, (float, np.floating)):
        return round(float(v), 4) if math.isfinite(v) else None
    return v.item() if isinstance(v, np.generic) else v


def on_map(lot, T, show, ids, askings=()):
    """The lines as they lie on the map, private: each walk's own, by what it is (placed, alone, height only, a possible cable), and what is shown of each run (of the placed)"""
    def ends(w, k, L):
        wall, _, B = lot.fr[w]; x0, x1, _ = wall.runs[k]; xc = (x0 + x1) / 2; return [[*(B["q0"] + (x * B["a"] + L["o"] * B["n"]) / FT), B["base"] + (L["h"] + L["m"] * (x - xc)) / FT] for x in (x0, x1)]
    rest = {(a["wall"], r["run"], a["walk"], a["stretch"]): dict(r["line"], walk=a["walk"], stretch=a["stretch"], how=set(), lay=a["lay"]["doubt"], state=dict(height="height only", cable="possible cable")[r["state"]]) for a in askings for r in a["runs"] if r["state"] in ("height", "cable") and not r["moved"] and not r["marks"]}
    R = [(w, k, x) for (w, k, dy, m), v in sorted(T.items()) if not dy and not m for x in v] + [(q[0], q[1], x) for q, x in sorted(rest.items())]
    A = [dict(wall=w, run=k, walk=ids[x["walk"]], stretch=x["stretch"], state=x.get("state") or ("placed" if x["how"] else "alone"), placed=bool(x["how"]), how=x["how"], ends=ends(w, k, x), out_ft=x["o"], over_foot_ft=x["h"], slope=x["m"], photos=x["n"], doubt_out_ft=math.hypot(x["do"], x["lay"]), doubt_high_ft=math.hypot(x["dh"], x["lay"]), cable=x["cable"], behind=SAID[x["behind"]], hangs=bool(x["o"] > 5 / 12 and x["o"] > 2 * x["do"])) for w, k, x in R]
    return dict(lines=A, shown=[dict(wall=w, run=k, building=bool(lot.F["word"][lot.feet(w, k)].tolist().count(1) * 2 > len(lot.feet(w, k))), ends=ends(w, k, x), out_ft=x["o"], over_foot_ft=x["h"], slope=x["m"], doubt_out_ft=x["do"], doubt_high_ft=x["dh"]) for (w, k), x in sorted(show.items())])


def run(out, made, walks, roofs=None, twin=None, evidence=None, lockbox=False, true_only=False, lens="bend", apart=(), jobs=0, minutes=165., loose=False, look=None, say=print):
    from concurrent.futures import ProcessPoolExecutor
    t0 = time.time(); until = t0 + 60 * minutes; K = dict(EV.KNOBS, jobs=max(1, jobs or os.cpu_count() or 1)); n = K["jobs"]; clock = lambda: f"[{time.time() - t0:4.0f} s]"  # noqa: E731
    late = lambda: (json.dump(dict(v=1, step="A" if true_only else "B", lot="NOT TOLD (out of time)"), open(out, "w"), sort_keys=True), say(f"{clock()} OUT OF TIME after {minutes:g} minutes: THIS LOT IS NOT TOLD. Nothing is judged on a part, and nothing of the part is kept."))  # noqa: E731
    if true_only and look:
        raise SystemExit("true-only looks for no edge: nothing to look at (--look is step B's)")
    if true_only and EV.STANDS:
        raise SystemExit("true-only is asked of the old walks alone (docs/TWIN-TUNING.md 6.82, step A): no --stands with it")
    if look:
        import edges_look as LK
    else:
        LK = None
    if EV.STANDS:
        say("ASKED THOUGH NOT LAID, where the reference has them (their stretches that matched it themselves): " + ", ".join(sorted(EV.STANDS)) + ".")
    got = held(made, walks, K, say, t0)
    if got is None:
        return None
    L, up, F, lidar = got; N = [load_walk(raw, photos, up[raw], i) if raw in up else dict(id=os.path.basename(raw.rstrip("/")).replace("raw-", ""), who=i, t=np.zeros(0), laid=np.zeros(0, bool)) for i, (raw, photos) in enumerate(walks)]; ids = [W["id"] for W in N]; blur = []; odd = []
    with ProcessPoolExecutor(n, mp_context=mp.get_context("fork")) as X:
        for W in N:
            if len(W["t"]):
                g = list(X.map(small, [(f, not true_only) for f in W["files"]], chunksize=16)); wide = [q[0].shape[1] for q in g if q is not None]; big = max(sorted(set(wide)), key=wide.count, default=0); same = np.array([q is not None and q[0].shape[1] == big for q in g]); odd.append((sum(q is None for q in g), int(sum(v != big for v in wide)))); W["unlaid"] = int((~W["laid"]).sum()); W["laid"] = W["laid"] & same; W["im"] = np.array([q[0] if q is not None and q[0].shape[1] == big else np.zeros((TALL, big), np.uint8) for q in g]); blur += [q[3] for q, k in zip(g, W["laid"]) if k]; W["blur"] = [q[3] if q is not None else 99. for q in g]
                if not true_only:
                    W["S"], W["SW"] = [q[1] if q is not None else np.zeros((0, 4)) for q in g], [q[2] if q is not None else np.zeros(0) for q in g]
    odds = "".join(f", {n:,} {t} (not asked)" for n, t in ((sum(v[0] for v in odd), "not to be read"), (sum(v[1] for v in odd), "of another shape than the most of their walk's")) if n)
    # (THE RULE IS READ ON ALL THE WALKS: one whose photos are not there is a fault of the run and no pass; one that has photos and none of them laid is what step 2 foresees, and named)
    pics = lambda i: any(f.lower().endswith(".jpg") for d in walks[i] if os.path.isdir(d) for f in os.listdir(d)); mute = [i for i, W in enumerate(N) if not W["laid"].any()]; gone = [ids[i] for i in mute if not pics(i)]; still = [ids[i] for i in mute if pics(i)]; tail = (f" NO PASS: the photos of {', '.join(gone)} are not there, and the rule is read on all the walks named." if gone else "") + (f" Not asked, no photo of theirs being laid: {', '.join(still)}." if still else "")  # noqa: E731
    word = F["word"]; every = EV.once(F, np.ones(len(F["Q"]), bool), K=K); say(f"{clock()} WALLS HELD, 6.5 ft or taller, each foot once, by the walks' own labels: {EV.said(EV.by_word(F, every))}, ft. PHOTOS: {sum(len(W['t']) for W in N):,}, {sum(W.get('unlaid', 0) for W in N):,} of them of stretches that were not laid (not asked){odds}; the asked ones' blur {cuts(blur)} px (50 / 80%), none dropped for it. {sum(len(np.unique(W['stretch'])) for W in N if len(W['t']))} stretches between losses of tracking, {len(N)} walks.{tail}")
    sq = (word == 1) & (F["src"] & 2 > 0); ov = F["over"][sq & np.isfinite(F["over"])]      # (every wall that is asked: of two lines of one wall both are)
    say(f"HOW HIGH THE WALLS ARE KNOWN: of the {int((word == 1).sum())} ft of building wall that are asked (one wall held as two lines is asked as both) {int(sq.sum())} are held by the map's solid, {len(ov)} of them with ARCore's own plane by it; the solid stands {cuts(ov, (20, 50, 80))} ft over the plane's top (20 / 50 / 80%), 1 ft or more on {int((ov >= 1).sum())}. A plane often ends too low; but where the solid took in gutter or roof the wall is held over its eave, the edge is looked for too high and falls among the marks: with many such feet a FAIL by marks in step B is to be read with this.")
    fr = {w: frame_of(F, w) for w in range(int(F["wall"].max()) + 1)} if len(F["Q"]) else {}; b = {w: (word[f] == 1).mean() > .5 for w, (_, f, _) in fr.items()}; J = [(w, i, int(s), "A" if true_only else "B") for w in fr if fr[w][0].runs and (b[w] or not true_only) for i, W in enumerate(N) if W["laid"].any() for s in np.unique(W["stretch"][W["laid"]])]
    _G.clear(); _G.update(frames=fr, walks=N, lens=lens, building=word == 1, look=LK); warm(true_only)
    if time.time() > until:
        late(); return None
    A = all_of(J, min(n, max(1, len(J))), until, say, t0)
    if A is None:
        late(); return None
    A = [a for a in A if a is not None]; say(f"{clock()} {len(A)} ASKINGS (a wall by one stretch of one walk, 4 photos or more that hold it), {len({a['wall'] for a in A})} walls. How far each photo puts the wall from the middle of what they all say, by asking: {cuts([a['lay']['spread'][0] for a in A])} in at 50% of its photos, {cuts([a['lay']['spread'][1] for a in A])} at 80% (each 50 / 80% of the askings).")
    if true_only:
        S = {l: [dict(a[l], wall=a["wall"]) for a in A] for l in LENS}; O = judge_a(S, {w for w in {a["wall"] for a in A} if every[fr[w][1]].mean() > .5}, say)
        if tail:
            O["word"] = "NOT TOLD (photos not there)" if gone else O["word"]; say(tail.strip())
        tell_why([v for a in A for v in a["bend"]["why"]], say)
        json.dump(rounded(dict(v=1, step="A", **O)), open(out, "w"), sort_keys=True); say(f"{clock()} done."); return O
    say("THE LENS: " + ("the phone's length and a bend of +0.050." if lens == "bend" else "a straight one 2% longer than the phone says."))
    roof = EV.roof_at(*roofs) if roofs else None; tw = EV.gutters(*twin, lockbox) if twin else None; ev = None
    if roof:                                    # (one zero for both, or the lidar's heights say nothing: as eaves.py)
        import tune_evidence as TE
        q = TE.read_grid(roofs[0]); a, e = np.meshgrid(q["east"][::4], q["north"][::4]); o = lidar(a.ravel(), e.ravel()) - q["ground"][::4, ::4].ravel(); assert np.isfinite(o).sum() < 50 or abs(np.nanmedian(o)) < .3, "the grid's heights and the made map's are not from one zero"
    if evidence:
        import tune_evidence as TE
        G = TE.read_grid(evidence[0]); ev = (G, np.fromfile(os.path.join(evidence[1], "ev-verdict.u8"), np.uint8).reshape(G["h"], G["w"], G["nz"]))
    lot = Lot(F, fr, K); parts = [("ALL THE WALKS, on which the rule is read", None)]
    for q in apart:
        i = ids.index(q); parts += [(f"{q} ALONE", {i}), (f"THE OTHERS WITHOUT {q}", set(range(len(ids))) - {i})]
    V = [judge_b(A, lot, L, w, say, roof, tw, ev, loose, ids, name) for name, w in parts]; T, show, *_ = V[0].pop("_"); [v.pop("_", None) for v in V[1:]]; 
    if gone:
        V[0]["lot"] = V[0]["lot"] if V[0]["lot"].startswith("no pass") else f"no pass (photos not there; on the others: {V[0]['lot']})"
    full = V[0]["lot"] == "PASSES"; only = tail
    for j, q in enumerate(apart):
        one, rest = (V[1 + 2 * j + i]["lot"] == "PASSES" for i in (0, 1)); only += (f" It passes only by {q}: without it, no pass." if full and not rest else "") + (f" It would pass only without {q}." if rest and not full else "")
    say(f"BY THE RULE (docs/TWIN-TUNING.md 6.82, step B) THIS LOT: {V[0]['lot']}. 1, the count: {V[0]['rule1']}. 2, the place: {V[0]['rule2']}. 3, the twin: {V[0]['rule3']}.{only}" + "".join(f" {name}: {v['lot']}." for (name, _), v in list(zip(parts, V))[1:]))
    O = rounded(dict(v=1, step="B", lens=lens, lot=V[0]["lot"], not_there=gone, not_laid=still, parts=[dict(v, name=name) for (name, _), v in zip(parts, V)], walks=ids, askings=[dict(wall=a["wall"], walk=ids[a["walk"]], stretch=a["stretch"], photos=a["n"], trued=a["trued"], grown_ft=a["up"], spread_in=a["lay"]["spread"]) for a in A], **on_map(lot, T, show, ids, A))); json.dump(O, open(out, "w"), sort_keys=True)
    if LK:                                      # (asked for by --look: all is judged and kept by now, and nothing of this changes it)
        G = sys.modules[__name__]; O["losses"] = rounded([LK.losses(G, A, lot, w, name, roof, say, N, lens) for name, w in parts]); json.dump(O, open(out, "w"), sort_keys=True); say("DRAWN ON THE WALKS' OWN PHOTOS (private; no number of it is used):"); LK.draw(G, A, lot, N, *look, roof, say)
    say(f"{clock()} done."); return V


def warm(faces_only=False):
    """The kernels made ready once, before the processes that ask are started"""
    im = np.zeros((1, 32, 32), np.uint8); C, R, L = np.zeros((1, 3)), np.eye(3)[None], np.array([[30., 30, 16, 16, .05]]); z = np.zeros((4, 4)); a = np.zeros((4, 4), np.float32); _face(im[0], C[0], R[0], L[0], np.zeros(4), z, a, np.zeros((4, 4), np.bool_), 2.); _slide(a, a, a, a, 1, 1, np.zeros((3, 3)))
    if not faces_only:
        _vote(np.zeros((4, 2)), np.zeros((4, 2)), np.ones(4), .09, np.ones(4), np.zeros(4, np.int64), 1, np.zeros(4, np.bool_)); _strips(im, C, R, L, np.zeros(1), np.zeros(1, np.int64), np.zeros((2, 2, 3)), 0., 0., 0., 0., np.zeros(11), np.zeros(11))


# ---------------------------------------------------------------- made-up yards

def yard_seen(kind, back, seed, low8=False, length=28, lens="bend", wire=False, shadow=False, **kw):
    """One made-up wall by one walk (edges_yard.py), in the wall's own frame as `carried` leaves it -> its photos, the wall, the house, how the wall is held, where along the house it begins. low8: the walks hold the lowest 8 ft alone; length: 28 ft of the wall's 30, or 8 in its middle"""
    import edges_yard as Y
    Q, T = Y.house(kind, back, seed, wire=wire, shadow=shadow); ph, (wall, eps) = Y.taken(Q, T, seed, **kw); a = 15 - length / 2; c, s = math.cos(eps), math.sin(eps); Z = np.array([[c, s, 0], [-s, c, 0], [0, 0, 1.]]); mid = np.array([15., 0, 0]); g = [segs(f["im"]) for f in ph]; f_, k = LENS[lens]
    P = Seen([Z @ (f["C"] - mid) + mid - [a, wall, 0] for f in ph], [f["R"] @ Z.T for f in ph], np.tile([Y.F * f_, Y.F * f_, Y.W / 2, Y.H / 2, k], (len(ph), 1)), [f["t"] for f in ph], np.array([f["im"] for f in ph]), [q[0] for q in g], [q[1] for q in g], [f["lab"] for f in ph], np.arange(len(ph))); x = np.arange(length) + .5; W = Wall(x, 0 * x, (8. if low8 else Y.held_top(T, seed)) + Y.rise(T, x + a)); return P.cut(pool_of(P, W)), W, T, wall, eps, a


def asked_yard(kind, back, seed, nulls=NULLS, marks=True, **kw):
    """The same, asked as `ask` asks a real one -> its runs, each beside the truth: [dict(kind, back, seed, run, moved, marks, could, state, placed, right, off: in high, in out, .., see)]"""
    import edges_yard as Y
    length = kw.get("length", 28); P, W, T, wall, eps, a = yard_seen(kind, back, seed, **kw); A = ask(P, W, nulls, marks); B = borne([dict(A, wall=0, walk=0, stretch=0, lay=dict(doubt=0.))]); out = []
    for r in A["runs"]:
        xc = r["x"] + a
        if kind == "gable" and abs(xc - 15) < 2 - (length < 28) * 1.5:          # (its peak has no one slope)
            continue
        L = r.get("line"); q = dict(kind=kind, back=back, seed=seed, run=r["run"], moved=r["moved"], marks=r["marks"], n=r["n"], state=r["state"], could=bool(r.get("can", 9) < SURE and r.get("held", 0) >= 4), up=A["up"], trued=A["trued"] / A["n"])
        if L:
            v = Y.truth(T, L["o"] + r["moved"], L["h"], L["m"], xc, wall + math.tan(eps) * (xc - 15), P.C[L["ph"]]); q.update(off=v[:3], see=v[3], right=bool(abs(v[0]) <= 8 and abs(v[1]) <= 18 and v[2] < .15), placed=bool(r["state"] == "told" and any(y["how"] for y in B[0, r["run"], r["moved"], r["marks"]])), do=L["do"], dh=L["dh"], cable=L["cable"], behind=L["behind"])
        out.append(q)
    return out


# the yards of 6.82 (2): what each test asks. (kinds, backs, seeds, switches)
KINDS, BACKS = ("low", "tall", "gable"), ("sky", "trees", "setback")
YARDS = dict(
    T1=[(KINDS, BACKS, (31, 32), {})], T2=[(KINDS, BACKS, (31,), dict(low8=True))], T3=[(KINDS, BACKS, (33,), dict(wire=True))], T4=[(KINDS, BACKS, (31, 32), dict(length=8))], T4b=[(KINDS, BACKS, (31, 32), dict(length=8, wire=True, shadow=True, dull=.6, jit=.25))],
    T6=[(("low", "tall"), BACKS, (31, 32), dict(along=True, nulls=(), marks=False))], T7=[(KINDS, ("roof2", "neighbour", "ground"), (11, 12, 13, 14), dict(nulls=(), marks=False))],
    T8=[(KINDS, BACKS, (31, 32), dict(rolling=14., nulls=(), marks=False))], T8b=[(KINDS, BACKS, (31, 32), dict(rolling=25., nulls=(), marks=False))], L=[(KINDS, BACKS, (31, 32), dict(bend=0., long=1.02, nulls=(), marks=False))])


def _yard(a):
    kind, back, seed, kw, keep = a; f = os.path.join(keep, re.sub(r"[^a-z0-9]+", "-", f"{kind} {back} {seed} {sorted(kw.items())}".lower()) + ".json") if keep else None
    if f and os.path.exists(f):
        return json.load(open(f))
    v = asked_yard(kind, back, seed, **kw)
    if f:
        json.dump(rounded(v), open(f + ".new", "w")); os.replace(f + ".new", f)
    return v


def yards(name, n, keep, _had={}):
    """The runs of one test's yards. keep: a folder where what is done lies for the next go (a test in parts)"""
    if name not in _had:
        J = [(k, b, s, kw, keep) for K, B, S, kw in YARDS[name] for s in S for k in K for b in B]
        with mp.get_context("fork").Pool(n) as X:
            _had[name] = [r for q in X.map(_yard, J, chunksize=1) for r in q]
    return _had[name]


def tally(R):
    """The true walls' runs -> how many, placed, right, at a wrong distance (the edge itself is on their sight lines), wrong; that could be told, and right of those"""
    S = [r for r in R if not r["moved"] and not r["marks"]]; P = [r for r in S if r.get("placed")]; g = [r for r in P if r["right"]]; o = [r for r in P if not r["right"] and r["off"][2] < .15 and r["see"] <= 5]; c = [r for r in S if r["could"]]; return dict(runs=len(S), placed=len(P), right=len(g), distance=len(o), wrong=len(P) - len(g) - len(o), could=len(c), could_right=sum(bool(r.get("placed") and r["right"]) for r in c), high=pair([r["off"][0] for r in g]), out=pair([r["off"][1] for r in g]), cables=sum(r["state"] == "cable" for r in S), height=sum(r["state"] == "height" for r in S))


def told_of(t):
    return f"{t['runs']} runs: placed {t['placed']}: {t['right']} / {t['distance']} / {t['wrong']} (right / wrong distance / wrong); right ones off {r1(t['high'])} in high, {r1(t['out'])} in out; could be told {t['could']}, right of those {t['could_right']}; height only {t['height']}, a cable {t['cables']}"


def yards_right(n, keep):
    return tally(yards("T1", n, keep))["right"]


def test_counts(name, n, keep, say):
    """T1 to T8 of 6.82 (2) -> whether each met its bar"""
    t = tally(yards(name, n, keep)) if name in YARDS else None; off = lambda t: t["placed"] - t["right"]; ok = lambda b, s: (say(f"  {name}: {s}. {'MET' if b else 'MISSED'}"), b)[1]  # noqa: E731
    if name == "T1":
        return ok(t["right"] >= 50 and off(t) <= t["placed"] / 12, f"plain, 30 ft walls, {told_of(t)} (must: 50 right, 1 in 12 not right at most)")
    if name == "T2":
        return ok(t["right"] >= 25 and off(t) <= t["placed"] / 8, f"the lowest 8 ft held, the wall grown, {told_of(t)} (must: 25 right, 1 in 8)")
    if name == "T3":
        return ok(t["right"] >= 30 and off(t) <= t["placed"] / 10, f"cables, {told_of(t)} (must: 30 right, 1 in 10)")
    if name == "T4":
        u = tally(yards("T4b", n, keep)); return ok(t["right"] >= 6 and t["wrong"] <= 1 and u["right"] >= 6 and u["wrong"] <= 1, f"8 ft walls, {told_of(t)}; and with cables, shadow, dull, a quarter degree, {told_of(u)} (must: 6 right each, wrong 1 at most)")
    if name == "T5":
        R = [r for k in ("T1", "T2", "T3", "T4", "T4b") for r in yards(k, n, keep)]; row = []; good = True
        for q in (*NULLS, "marks"):
            S = [r for r in R if (r["marks"] if q == "marks" else r["moved"] == q and not (q < 0 and r["back"] == "setback"))]; p, o = sum(bool(r.get("placed")) for r in S), sum(r["state"] == "told" for r in S); good &= max(p, o if q == "marks" else 0) <= len(S) / 25; row.append((f"{abs(q):g} ft {'out' if q > 0 else 'back'}" if q != "marks" else "the wall's own face") + f" {p} of {len(S)} placed ({o} told)")
        return ok(good, f"where no edge is: {'; '.join(row)} (must: 1 in 25 each at most; of the face, told)")
    if name == "T6":
        return ok(t["placed"] <= t["runs"] / 20 and t["could"] <= t["runs"] / 20, f"walked only along level eaves, {told_of(t)} (must: placed 1 in 20 at most, could be told 1 in 20)")
    if name == "T7":
        R = yards("T1", n, keep) + yards("T7", n, keep); q = {b: tally([r for r in R if r["back"] == b]) for b in (*BACKS, "roof2", "neighbour", "ground")}; return ok(all(v["could_right"] >= v["could"] / 3 and v["could"] for v in q.values()), "by what stands behind, right of those that could be told (all right, of all runs): " + "; ".join(f"{b} {v['could_right']} of {v['could']} ({v['right']} of {v['runs']}, {off(v)} not right)" for b, v in q.items()) + " (must: 1 in 3)")
    if name == "L":
        return ok(t["right"] >= yards_right(n, keep) * 2 / 3 and off(t) <= t["placed"] / 10, f"T1's yards by a straight lens 2% longer, asked with the bend: what the wrong lens costs, {told_of(t)} (beside the rule's ten; held to T8's bar)")
    if name == "T8":
        a = tally(yards("T1", n, keep)); u = tally(yards("T8b", n, keep)); return ok(all(v["right"] >= a["right"] * 2 / 3 and off(v) <= v["placed"] / 10 for v in (t, u)), f"a rolling shutter of 20 ms, at 14 degrees a second {told_of(t)}; at 25 {told_of(u)} (must: two thirds of T1's {a['right']} right, 1 in 10 not right at most)")


def _half(a):
    kind, back, seed, kw = a; return {l: half(*yard_seen(kind, back, seed, lens=l, **kw)[:2]) for l in LENS}


def test_a(n, say):
    """Beside the rule's ten: step A's own word on 12 made-up walls, by the lens they were taken with and by the other (a straight lens was not told from the bend here, 0.54 against 0.56 in left, so either is let by: what the wrong one costs is test L), and with photos so blurred and dull that there is nothing on the wall to hold on to"""
    ok = True
    for name, kw, want in (("a bend of 0.050", {}, ("bend", "GOES ON")), ("a straight lens, 2% longer", dict(bend=0., long=1.02), ("either", "GOES ON")), ("the first, dull 0.05", dict(dull=.05), (None, None))):
        J = [(k, b, s, kw) for s in (31, 32) for k in KINDS for b in ("sky", "trees")]
        with mp.get_context("fork").Pool(n) as X:
            R = [r for r in X.map(_half, J, chunksize=1) if all(r.values())]
        O = judge_a({l: [r[l] for r in R] for l in LENS}, len(R), lambda s: None); good = O["word"] != "GOES ON" if want[0] is None else O["word"] == want[1] and want[0] in (O["lens"], "either"); ok &= good
        say(f"  A, photos with {name}: kept {O['lens']} ({O['left'][0]:.2f} in left by the bend, {O['left'][1]:.2f} by the longer), {O['askings']} askings, 6 trued in {O['six']}, the unused part {r1(O['before'])} -> {r1(O['after'])} in, turns dealt wrong -> {r1(O['wrong'][1])}: {O['word']}. {'AS IT SHOULD' if good else 'NOT AS IT SHOULD'}")
    return ok


def walk_in_yard(Q, T, seed, which, shift, who):
    """T9: another walk of the same house as `load_walk` and `run` would have it, set on the map `shift` (m) off; and the wall it holds, as eaves.planes_of gives one"""
    import edges_yard as Y
    ph, (wall, eps) = Y.taken(Q, T, seed, which); n = len(ph); g = [segs(f["im"]) for f in ph]; C = np.array([f["C"] for f in ph]) / FT; x = np.arange(28) + 1.5; r = np.random.default_rng(seed + 7000 + which); top = T["E"] - r.uniform(1, 3.5) + Y.rise(T, x)
    W = dict(id=str(who), who=who, t=np.array([f["t"] for f in ph]), C=C, R=np.array([f["R"].T for f in ph]), lens=np.tile([Y.F, Y.F, Y.W / 2, Y.H / 2], (n, 1)), wh=np.tile([float(Y.W), Y.H], (n, 1)), place=C + shift, turn=np.zeros(n), size=np.ones(n), laid=np.ones(n, bool), stretch=np.zeros(n, int), lab=[f["lab"] for f in ph], sd=np.full(n, .05), im=np.array([f["im"] for f in ph]), S=[q[0] for q in g], SW=[q[1] for q in g])
    t = np.array([math.cos(eps), math.sin(eps)]); return W, dict(p=(np.array([15., wall]) + (x - 15)[:, None] * t) / FT + shift[:2], top=top / FT + shift[2], t=t, src=1, walk=who, open=np.array([0., 10.])), wall


def two_walks(a):
    """T9: a house walked twice -> the pairs of lines neither of which leans on the other, and how each walk's own placed lines stand to the truth"""
    import edges_yard as Y
    kind, back, seed, anew = a; Q, T = Y.house(kind, back, seed); r = np.random.default_rng([seed + 6000, KINDS.index(kind), BACKS.index(back)] if anew else seed + 6000); W, S, Z = [], [], []
    for i in (0, 1):
        s = r.normal(size=3); s *= 5 / IN / np.linalg.norm(s); w, p, _ = walk_in_yard(Q, T, seed, i, s, i); W.append(w); S.append(p); Z.append(s * IN)
    F = EV.walls_of(S, lambda p: np.zeros(len(np.asarray(p).reshape(-1, 2))), EV.KNOBS); F["word"] = np.ones(len(F["Q"]), int); fr = {w: frame_of(F, w) for w in range(int(F["wall"].max()) + 1)}; _G.clear(); _G.update(frames=fr, walks=W, lens="bend", building=F["word"] == 1); A = [job((w, i, 0, "B")) for w in fr for i in (0, 1)]; A = [q for q in A if q]; B = borne(A); P0 = {(w, k): [x for x in v if x["how"]] for (w, k, d, m), v in B.items() if not d and not m and any(x["how"] for x in v)}; good = [0, 0]
    for (w, k), v in P0.items():                # (against the house as it truly stands on the map)
        wall, f, B_ = fr[w]; xc = (wall.runs[k][0] + wall.runs[k][1]) / 2; q = (B_["q0"] + xc / FT * B_["a"]) * FT
        if kind == "gable" and abs(q[0] - 15) < 2:
            continue
        for x in v:
            t = Y.truth(T, x["o"] + q[1], x["h"] + B_["base"] * FT, x["m"], q[0], 0.); good[0] += 1; good[1] += abs(t[0]) <= 8 + 5 and abs(t[1]) <= 18 + 5
    rows = left_out(P0, lambda w, k: EV.once(F, np.ones(len(F["Q"]), bool))[fr[w][1][fr[w][0].runs[k][2]]].mean() >= .5); H, V, W_, K_ = apart_by(rows); Z = Z[0] - Z[1]; return dict(high=H.tolist(), out=V.tolist(), set_high=[float(Z[2])] * len(H), set_out=[float(Z[1])] * len(H), runs=len(rows), walls=[f"{seed}{kind}{back}{w}" for w in W_], walks=[f"{seed}{kind}{back}{k}" for k in K_], placed=good, lines=len(fr))


def test_two(n, keep, say):
    met = None
    for anew in (0, 1):
        f = os.path.join(keep, f"t9-{anew}.json") if keep else None
        if f and os.path.exists(f):
            R = json.load(open(f))
        else:
            with mp.get_context("fork").Pool(n) as X:
                R = X.map(two_walks, [(k, b, s, anew) for s in (31, 32) for k in KINDS for b in BACKS], chunksize=1)
            if f:
                json.dump(rounded(R), open(f, "w"))
        H, V, zh, zo = (np.array([v for r in R for v in r[k]]) for k in ("high", "out", "set_high", "set_out")); runs, walls, walks = sum(r["runs"] for r in R), sum(len(r["walls"]) for r in R), sum(len(r["walks"]) for r in R); word = rule_2(H, V, runs, walls, walks); far = rule_2(H, V, runs, walls, walks, True)
        t = f"{len(H)} pairs at {runs} runs of {walls} walls; {pc(((np.abs(H) <= 8) & (np.abs(V) <= 18)).sum(), max(len(H), 1))} agree within 8 and 18 in; off each other {r1(pair(H))} in high, {r1(pair(V))} in out (50 / 80%); of that the setting itself {r1(pair(zh))} and {r1(pair(zo))}, and without it {r1(pair(H - zh))} and {r1(pair(V - zo))}. By rule 2, the second lot's bars: {word}; the first lot's: {far}. Placed lines within 13 and 23 in of the true edge on the map: {sum(r['placed'][1] for r in R)} of {sum(r['placed'][0] for r in R)}"
        if not anew:
            met = word == "PASSES"; say(f"  T9: two walks of one house, 18 houses, each its own wall 3.5 in and 1 degree off, set 5 in off (one setting a seed, so two in all): {t}. {'MET' if met else 'MISSED'}")
        else:
            say(f"     beside it, in no bar, the setting drawn anew for each house: {t}.")
    return met


def go(argv):
    import subprocess
    q = subprocess.run([sys.executable, "-I", os.path.abspath(__file__), *argv], capture_output=True, text=True); assert q.returncode == 0, (q.stdout[-1500:], q.stderr[-2500:]); return q.stdout


def test_files(n, say, small_=False):
    """T10, and the whole of `run` on files: a walk as a phone and the map's update leave it. The same twice gives the same file, by one process or two; turned, moved, 4% smaller and raised 1.5 ft on the map it gives the same lines; another walk, put by the reference, is asked by name. small_: once, and step A ("faces": step A alone)"""
    import shutil
    import tempfile
    import edges_yard as Y
    d = tempfile.mkdtemp(prefix="edges-"); kind, back, seed = "tall", "sky", 32
    try:
        Q, T = Y.house(kind, back, seed); made = Y.made_map(os.path.join(d, "map")); two = []; top = Y.held_top(T, seed)
        for w in range(1 if small_ else 2):
            ph, (wall, eps) = Y.taken(Q, T, seed, w, big=True); two.append((ph, (wall, eps, top, 1., 29.)))
        a, n0 = 0.7, (0., 0., 0., 1., 0.); raw = Y.on_disk(d, "1000000000001", *two[0], n0); extra = Y.judges(d, T); say_ = lambda s: [say("    " + v) for v in s.splitlines()]  # noqa: E731
        base = ["run", os.path.join(d, "a.json"), made, "--walk", raw, raw, "--jobs", str(n)]; clean = lambda s: all(len(v) < 890 for v in s.splitlines()) and not re.search(r"raw-|key-|\d\.\d{4}", s)  # noqa: E731
        s = go(["run", os.path.join(d, "t.json"), made, "--walk", raw, raw, "--true-only", "--jobs", str(n)]); J = json.load(open(os.path.join(d, "t.json"))); say_(s if small_ else s[s.index("THE LENS"):]); assert clean(s), "a line of the log too long, or with what it may not hold"; assert J["step"] == "A" and not set(J) & {"lines", "shown", "askings_"} and not re.search(r"PLACED|EDGE|grown|HEIGHT ONLY|could", s) and "grown" not in json.dumps(J), "step A says something of an edge"
        if small_ == "faces":
            # one picture on its side and one torn: they alone are not asked; and a walk whose photos are not there: no word of the lot
            f = sorted(q for q in os.listdir(raw) if q.endswith(".jpg")); im = cv2.imread(os.path.join(raw, f[3])); cv2.imwrite(os.path.join(raw, f[3]), cv2.rotate(im, cv2.ROTATE_90_CLOCKWISE)); b = open(os.path.join(raw, f[5]), "rb").read(); open(os.path.join(raw, f[5]), "wb").write(b"\0" * 2000); lone = os.path.join(d, "raw-1000000000009"); os.makedirs(lone); [shutil.copy(os.path.join(raw, q), lone) for q in os.listdir(raw) if not re.search(r"\.(jpg|sem|yk)$", q)]
            u = go(["run", os.path.join(d, "u.json"), made, "--walk", raw, raw, "--walk", lone, lone, "--true-only", "--jobs", str(n)]); say_(u); assert ", 1 not to be read (not asked), 1 of another shape" in u and "0 of them of stretches that were not laid" in u and "the photos of 1000000000009 are not there" in u and json.load(open(os.path.join(d, "u.json")))["word"] == "NOT TOLD (photos not there)" and clean(u), "one photo on its side, or a walk with none"
            return True
        out = go([*base, *([] if small_ else extra)])
        A = json.load(open(os.path.join(d, "a.json"))); assert len(A["lines"]) >= 4 and sum(x["placed"] for x in A["lines"]) >= 4 and {x["state"] for x in A["lines"]} <= {"placed", "alone", "height only", "possible cable"}, "a made-up wall on files gives no line"; ln = lambda O: {(x["wall"], x["run"], x["walk"], x["stretch"]): x for x in O["lines"]}  # noqa: E731
        if small_:
            say_(out)
        assert clean(out), "a line of the log too long, or with what it may not hold"
        z = go(["run", os.path.join(d, "z.json"), made, "--walk", raw, raw, "--minutes", "0.01", "--jobs", str(n)]); assert "OUT OF TIME" in z and "NOT TOLD" in z and "PLACED" not in z and set(json.load(open(os.path.join(d, "z.json")))) == {"v", "step", "lot"}, "out of time is judged on a part"
        if small_ == "look":                    # (with --look: nothing else changes, and a found eave is drawn on the picture's own)
            import edges_look as LK
            LK.test(sys.modules[__name__]); o = go(["run", os.path.join(d, "l.json"), *base[2:], "--look", os.path.join(d, "look"), "r1"]); assert clean(o), "a line of the log too long, or with what it may not hold"; say("    --look: " + LK.test_drawn(os.path.join(d, "look"), "1000000000001", raw, two[0][0], T, (out, o), A, json.load(open(os.path.join(d, "l.json")))))
        if small_:
            return True
        same = []
        for j in ("1", "2"):
            go(["run", os.path.join(d, "b.json"), made, "--walk", raw, raw, "--jobs", j, *extra]); same.append(open(os.path.join(d, "a.json"), "rb").read() == open(os.path.join(d, "b.json"), "rb").read())
        # the same walk, its own frame turned, moved, 4% larger than the map has it, and 1.5 ft under it
        os.makedirs(os.path.join(d, "m")); mv = Y.on_disk(os.path.join(d, "m"), "1000000000001", *two[0], (a, 12., -7., .96, 1.5 / FT)); go(["run", os.path.join(d, "c.json"), made, "--walk", mv, mv, "--jobs", str(n), *extra]); B, C = ln(A), ln(json.load(open(os.path.join(d, "c.json")))); far = max(float(np.abs(np.array(B[k]["ends"]) - np.array(C[k]["ends"])).max()) * IN for k in B) if set(B) == set(C) else math.inf
        # another walk of the same house, where the reference put it: not asked, and asked by name; it alone and the other without it are told from the one set of askings
        ref = Y.on_disk(d, "1000000000002", *two[1], (0., 0., 0., 1., 0.), ref=True); both = ["run", os.path.join(d, "e.json"), made, "--walk", raw, raw, "--walk", ref, ref, "--jobs", str(n), *extra]; o1 = go(both); E1 = json.load(open(os.path.join(d, "e.json"))); o2 = go([*both, "--stands", "1000000000002"]); E2 = json.load(open(os.path.join(d, "e.json"))); say_(o2)
        assert {x["walk"] for x in E1["lines"]} == {"1000000000001"} and {x["walk"] for x in E2["lines"]} == {"1000000000001", "1000000000002"} and len(E2["parts"]) == 3 and len(E1["parts"]) == 1 and "1000000000002 ALONE" in o2, "a walk put by the reference is not asked by name, or not told apart"
        assert E2["parts"][0]["twin"]["gutters"] >= 2 and E2["parts"][0]["lidar"]["high"], "the twin's gutters or the lidar's roof are not read"; assert all(len(v) < 890 for v in (o1 + o2 + s).splitlines()) and not re.search(r"raw-|key-|\d\.\d{4}", o1 + o2 + s), "a line of the log too long, or with what it may not hold"
        ok = all(same) and far <= .2 and swap(say); say(f"  T10: twice the same file {all(same)} (by one process and by two); turned, moved, 4% smaller and 1.5 ft up on the map: the same {len(B)} lines, {far:.3f} in apart at the most (must: the same file, 0.2 in). {'MET' if ok else 'MISSED'}"); return ok
    finally:
        shutil.rmtree(d, ignore_errors=True)


def swap(say=None):
    """The photos left out in another order: the word of doubt is the same, and nothing else of the line is touched"""
    import edges_yard as Y
    Q, T = Y.house("tall", "sky", 32); ph, (wall, eps) = Y.taken(Q, T, 32); g = [segs(f["im"]) for f in ph]; P = Seen([f["C"] - [11, wall, 0] for f in ph], [f["R"] for f in ph], np.tile([Y.F, Y.F, Y.W / 2, Y.H / 2, Y.BEND], (len(ph), 1)), [f["t"] for f in ph], np.array([f["im"] for f in ph]), [q[0] for q in g], [q[1] for q in g], [f["lab"] for f in ph]); W = Wall(np.arange(8) + .5, np.zeros(8), np.full(8, Y.held_top(T, 32))); P = P.cut(pool_of(P, W)); up = grown(P, W); P.D = [P.rays(i, P.S[i].reshape(-1, 2, 2)) for i in range(P.n)]; kept = []
    for k in (0, 1):
        one_run(P, W, k, up, keep=kept)
    ok = bool(kept)
    for E, L, xc in kept:
        was = json.dumps(rounded({k: v.tolist() if isinstance(v, np.ndarray) else v for k, v in L.items()}), sort_keys=True); a = doubt_of(P, E, 0., xc, L); b = doubt_of(P, E, 0., xc, L, order=range(L["n"] - 1, -1, -1)); ok &= a == b and was == json.dumps(rounded({k: v.tolist() if isinstance(v, np.ndarray) else v for k, v in L.items()}), sort_keys=True)
    return ok


def exact(say):
    """What can be known to the last figure"""
    r = np.random.default_rng(5); P = Seen(r.normal(0, 3, (3, 3)) + [0, 20, 5], [turned(np.array([[-1., 0, 0], [0, 0, -1], [0, -1, 0]]), r.normal(0, .3, 3)) for _ in range(3)], np.tile([443., 443, 144, 320, .05], (3, 1)), np.arange(3.), np.zeros((3, TALL, 288), np.uint8)); X = r.uniform(-6, 6, (40, 3)) * [1, .3, 1]
    for i in range(3):                          # the lens there and back, and the two ways it is written
        p, d = P.proj(i, X); q = P.rays(i, p); q = P.C[i] + q * ((X - P.C[i]) @ P.R[i][2])[:, None]; assert np.abs(q - X)[P.inside(p, -100)].max() < 1e-6 and P.inside(p, -100).sum() >= 5 and all(np.allclose(_px(P.C[i], P.R[i], P.L[i], *x)[:2], y) for x, y in zip(X, p)), "the lens does not come back"
    for _ in range(20):                         # the vote against the plain way of counting it
        n, U = 60, 9; h, m, tol, w, ph = r.uniform(0, 2, (n, 5)), r.normal(0, .05, (n, 5)), r.uniform(.05, .3, n), r.uniform(.1, 1, n), r.integers(0, U, n); ph[:U] = np.arange(U); dead = r.random(n) < .1; best = (0., -1, -1)
        for k in range(5):
            for i in np.flatnonzero(~dead):
                on = (np.abs(h[:, k] - h[i, k]) < tol) & (np.abs(m[:, k] - m[i, k]) < .09) & ~dead; s = np.where(on, (1 - ((h[:, k] - h[i, k]) / tol) ** 2) * w, 0); s = sum(s[ph == u].max() for u in range(U)); best = (s, k, i) if s > best[0] + 1e-9 else best
        got = _vote(h, m, tol, .09, w, ph, U, dead); assert abs(got[0] - best[0]) < 1e-9 and got[1:] == best[1:], (got, best)
    assert [tuple(len(f) for _, _, f in runs_of(np.arange(n) + .5)) for n in (2, 3, 4, 11, 12)] == [(), (3,), (4,), (4, 4), (4, 4, 4)] and [x[:2] for x in runs_of(np.r_[np.arange(5), np.arange(9, 12)] + .5)] == [(0, 4), (9, 12)], "the runs"
    t = np.r_[np.linspace(0, 10, 80), np.linspace(100, 140, 21)]; Q = Seen(np.tile([4., 20, 5], (101, 1)), np.tile(np.array([[-1., 0, 0], [0, 0, -1], [0, -1, 0]]), (101, 1, 1)), np.tile([443., 443, 144, 320, .05], (101, 1)), t, np.zeros((101, TALL, 288), np.uint8)); k = pool_of(Q, Wall(np.arange(8) + .5, np.zeros(8), np.full(8, 8.))); assert len(k) == MOST and k[0] == 0 and k[-1] == 100 and (k >= 80).sum() == 21, "60 photos, evenly in time"
    # borne out: by the next run, by two spells, by another walk; and by none of these
    L = lambda o=1., h=10., m=0., sp=1: dict(o=o, h=h, m=m, spells=sp, do=.2, dh=.1, behind=4); R = lambda k, l, dy=0., mk=False: dict(run=k, x=4. * k + 2, moved=dy, marks=mk, state="told", line=l); A = lambda i, *r: dict(wall=0, walk=i, stretch=0, runs=list(r), lay=dict(doubt=.1)); how = lambda *a, **k: {q: [x["how"] for x in v] for q, v in borne(list(a), **k).items()}  # noqa: E731
    assert how(A(0, R(0, L()), R(1, L(h=10.8)), R(5, L()))) == {(0, 0, 0., False): [{"near"}], (0, 1, 0., False): [{"near"}], (0, 5, 0., False): [set()]} and how(A(0, R(0, L()), R(3, L()))) == {(0, 0, 0., False): [set()], (0, 3, 0., False): [set()]} and how(A(0, R(0, L()), R(1, L(h=10.9)))) == {(0, 0, 0., False): [set()], (0, 1, 0., False): [set()]}
    a, b = A(0, R(0, L())), A(1, R(0, L(o=2.4))); assert how(a, b)[0, 0, 0., False] == [{"walk"}, {"walk"}] and how(a, b, which={0})[0, 0, 0., False] == [set()] and how(a, A(0, R(0, L())))[0, 0, 0., False] == [set(), set()] and how(A(0, R(0, L(sp=2)), R(1, L(), 4.5)))[0, 0, 0., False] == [{"spells"}]
    P0 = {k[:2]: [x for x in v if x["how"]] for k, v in borne([a, b]).items()}; assert not left_out(P0) and len(left_out({k[:2]: v for k, v in borne([A(0, R(0, L(sp=2))), A(1, R(0, L(o=5., sp=2)))]).items()})) == 1, "a line that leans on the other walk judges it, or a pair that does not agree is left out"
    # the rules at their bars
    assert rule_1(60, 20, 240, 2, 50) == "PASSES" and rule_1(59, 20, 100, 0, 60)[:4] == rule_1(60, 21, 100, 0, 60)[:4] == rule_1(60, 5, 241, 0, 60)[:4] == rule_1(60, 5, 200, 0, 49)[:4] == rule_1(60, 5, 200, 4, 60)[:4] == "THIN" and rule_1(14, 0, 80, 0, 60)[:5] == rule_1(20, 11, 60, 0, 60)[:5] == rule_1(90, 0, 200, 7, 60)[:5] == "FAILS" and rule_1(30, 2, 79, 0, 60)[:8] == "NOT TOLD" and rule_1(41, 1, 60, 0, 50) == "PASSES"
    z = np.zeros(9); assert rule_2(z + 6, z + 8, 8, 3, 3) == "PASSES" and rule_2(z + 7, z + 8, 9, 3, 3)[:7] == "BETWEEN" and rule_2(z + 7, z + 8, 9, 3, 3, True) == "PASSES" and rule_2(z + 7.9, z + 19, 9, 3, 3)[:5] == rule_2(z + 13, z, 9, 3, 3, True)[:5] == "FAILS" and rule_2(z, z, 7, 3, 3)[:8] == rule_2(z, z, 9, 2, 3)[:8] == rule_2(z, z, 9, 3, 2)[:8] == "NOT TOLD"
    assert rule_3([8, 12], [6, 10], 3, 20, 100, 10) == "PASSES" and rule_3([8, 12], [6, 11], 3, 20, 90, 0) == rule_3([8, 12], [6, 10], 3, 20, 100, 11) == "NOT TOLD" and rule_3([8, 12], [6, 10], 3, 20, 0, 0)[:8] == "NOT TOLD" and rule_3([13, 13], [1, 1], 3, 20, 0, 0)[:5] == rule_3([0, 0], [0, 0], 1, 4, 100, 26)[:5] == "FAILS" and rule_3([13, 13], [1, 1], 2, 40, 0, 0)[:8] == "NOT TOLD"
    assert the_lot("PASSES", "PASSES", "NOT TOLD") == "PASSES" and the_lot("PASSES", "NOT TOLD (x)", "PASSES") == "no pass: the edge is seen, its place not proved" and the_lot("PASSES", "PASSES", "FAILS (x)") == the_lot("NOT TOLD", "FAILS (x)", "PASSES") == "FAILS" and the_lot("THIN, no pass", "PASSES", "PASSES")[:7] == "no pass" and the_lot("PASSES", "BETWEEN, no pass (x)", "PASSES")[:9] == "no pass ("
    assert all(the_lot("PASSES", b, c)[:7] == "no pass" for b in ("PASSES", "NOT TOLD (x)") for c in (NO_TWIN, NO_AIR)) and the_lot("FAILS (x)", "PASSES", NO_AIR) == "FAILS", "a lot passes though nobody asked its twin"
    assert rule_1(100, 10, 200, 2, 40, 90) == "PASSES" and rule_1(100, 10, 200, 3, 40, 90)[:4] == rule_1(100, 10, 200, 0, 40, 49)[:4] == "THIN" and rule_1(100, 10, 200, 5, 40, 90)[:5] == "FAILS"
    ways = [rule_1(100, 10, 200, 12, n) for n in (240, 60)]; assert ways[0] == "PASSES" and worse_of(*ways)[:5] == worse_of(*ways[::-1])[:5] == "FAILS" and worse_of("THIN, no pass", "PASSES")[:4] == "THIN" and null_asked([0, 0, 4, 4], [100, 100, 120, 100], 100) == 2 and null_asked([0, 0, 4, 4], [20, 0, 120, 100], 100) > 3.6 and null_asked([0] * 4, [0] * 4, 90) == math.inf, "the null by the feet asked, or the worse of two words"
    X = lambda i, o, h: dict(walk=i, o=o, h=h); fr = {w: (None, None, dict(n=np.array(n))) for w, n in enumerate(((1., 0), (0., 1), (-1., 0)))}; v = after_shift([(w, k, [(X(0, 1 + fr[w][2]["n"] @ [.3, -.2], 10.4), X(1, 1., 10.))]) for w in fr for k in (0, 1)], types.SimpleNamespace(fr=fr)); assert v["pairs"] == 6 and max(v["high"] + v["out"]) < 1e-6, "one shift of a walk is not taken out"
    f = dict(Q=np.array([[0., 0], [1, 0]]), T=np.tile([1., 0], (2, 1)), N=np.tile([0., 1], (2, 1)), src=np.array([3, 3])); pc_ = lambda y, h: dict(p=np.array([[0., y], [1, y]]), top=np.array([h, h]), t=np.array([1., 0])); assert np.allclose(tops_apart(f, [pc_(0, 3.)], [pc_(.1, 3.5)], EV.KNOBS), .5 * FT) and np.isnan(tops_apart(f, [pc_(0, 3.)], [pc_(2., 3.5)], EV.KNOBS)).all(), "how far the solid stands over the plane"
    # step A's word
    q = lambda b=2., c=.5, w=3., tr=8, n=9: dict(n=12, trued=tr, at=list(range(n)), before=[b] * n, after=[c] * n, wrong=[w] * n); s = lambda S, T=None, walls=5: judge_a(dict(bend=S, longer=T or S), walls, lambda x: None); hush = [q()] * 10  # noqa: E731
    assert s(hush)["word"] == "GOES ON" and s(hush)["lens"] == "bend" and s(hush, [q(c=.44)] * 10)["lens"] == "longer" and s(hush, [q(c=.46)] * 10)["lens"] == "bend" and s(hush[:9])["word"][:8] == s(hush, walls=4)["word"][:8] == s([q(n=1)] + [q(n=0)] * 9)["word"][:8] == s([dict(v, wall=i % 5) for i, v in enumerate(hush[:8])] + [dict(q(n=0), wall=5)] * 2, walls=set(range(6)))["word"][:8] == "NOT TOLD" and s([dict(v, wall=i % 5) for i, v in enumerate(hush)], walls=set(range(5)))["word"] == "GOES ON" and s([dict(v, wall=i % 10) for i, v in enumerate(hush)], walls=set(range(5)))["word"][:8] == "NOT TOLD" and s([q(tr=0, n=0)] * 10)["word"][:5] == "STOPS" and all(s(S)["word"][:5] == "STOPS" for S in ([q(tr=5)] * 6 + hush[:4], [q(c=1.1)] * 10, [q(w=1.)] * 10, hush[:7] + [q(b=.4)] * 3)), "step A's word"
    e = [blur_of(cv2.GaussianBlur((np.tile(np.arange(200) % 50 < 25, (100, 1)) * 200).astype(np.uint8), (0, 0), b)) for b in (1., 2., 3.)]; assert np.allclose(e, (1, 2, 3), atol=.35), e


def selftest(which, n=2, keep=None, say=print):
    t0 = time.time(); warm()
    if which == ["faces"]:                      # (what step A stands on, and no line looked for: the lines' own things need not hold for it)
        exact(say); h = half(*yard_seen("tall", "trees", 31)[:2]); b, c, w = (float(np.median([v for v in h[k] if v is not None])) for k in ("before", "after", "wrong")); assert h["trued"] >= 6 and c <= .5 * b and w > .8 * b, h
        test_files(n, lambda s: None, "faces"); say(f"edges self-test, faces: the exact things; one made-up wall trued, its unused part {b:.1f} -> {c:.1f} in, turns dealt to the wrong photos {w:.1f}; step A on files, silent of edges ({time.time() - t0:.0f} s)"); return True
    if which in (["quick"], ["look"]):          # (look: and what --look tells and draws; asked where a run has that word)
        exact(say); say(f"  the exact things hold ({time.time() - t0:.0f} s)"); R = asked_yard("gable", "trees", 31); t = tally(R); say(f"  one yard, an easy one (whether the thing still works, not how well), {told_of(t)}"); assert t["right"] == t["placed"] >= 4 and not any(r.get("placed") for r in R if r["moved"] or r["marks"]) and swap(), R
        test_files(n, say, which[0]); say(f"edges self-test, {which[0]}: the exact things, one wall found in a yard and on files, step A silent of edges, out of time not judged ({time.time() - t0:.0f} s). T1 to T10, A for step A and L for the wrong lens are --selftest"); return True
    ok = {}
    if not which or "exact" in which:
        exact(say); say("  the exact things hold")
    for name in which or [*(f"T{i}" for i in range(1, 11)), "A", "L"]:
        if name != "exact":
            a = time.time(); ok[name] = test_a(n, say) if name == "A" else test_two(n, keep, say) if name == "T9" else test_files(n, say) if name == "T10" else test_counts(name, n, keep, say); say(f"     ({time.time() - a:.0f} s)")
    say(f"edges self-test: met {', '.join(k for k, v in ok.items() if v) or 'none'}; MISSED {', '.join(k for k, v in ok.items() if not v) or 'none'} ({time.time() - t0:.0f} s)"); return all(ok.values())


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[:1] == ["--selftest"]:
        w, keep, n = [], None, 2; i = 1
        while i < len(a):
            if a[i] in ("--keep", "--jobs"):
                keep, n = (a[i + 1], n) if a[i] == "--keep" else (keep, int(a[i + 1])); i += 2
            else:
                w += a[i].split(","); i += 1
        if not (w in (["quick"], ["look"], ["faces"]) or all(re.fullmatch(r"T([1-9]|10)|A|L|exact", x) for x in w)):
            raise SystemExit("--selftest [quick | look | faces | T1,T2,..] [--keep <folder>] [--jobs <n>]")
        if keep:
            os.makedirs(keep, exist_ok=True)
        sys.exit(0 if selftest(w, n, keep) else 1)
    walks, rest, kw, apart, i = [], [], {}, [], 1
    while i < len(a):
        if a[i] == "--walk":
            walks.append((a[i + 1], a[i + 2])); i += 3
        elif a[i] in ("--roofs", "--twin", "--evidence", "--look"):
            kw[a[i][2:]] = (a[i + 1], a[i + 2]); i += 3
        elif a[i] in ("--stands", "--apart"):
            assert re.fullmatch(r"\d{13}", a[i + 1]), f"{a[i]} <walk>"; EV.STANDS.add(a[i + 1]) if a[i] == "--stands" else apart.append(a[i + 1]); i += 2
        elif a[i] in ("--lockbox", "--true-only", "--loose"):
            kw[a[i][2:].replace("-", "_")] = True; i += 1
        elif a[i] == "--lens" and a[i + 1] in LENS:
            kw["lens"] = a[i + 1]; i += 2
        elif a[i] in ("--jobs", "--minutes"):
            kw[a[i][2:]] = (int if a[i] == "--jobs" else float)(a[i + 1]); i += 2
        elif a[i].startswith("--"):
            raise SystemExit(f"not a word this knows: {a[i][2:]} (no number of the rule is one)")
        else:
            rest.append(a[i]); i += 1
    if a[:1] == ["run"] and len(rest) == 2 and walks:
        apart = apart or (sorted(EV.STANDS) if len(EV.STANDS) == 1 else []); here = [os.path.basename(os.path.normpath(w)).replace("raw-", "") for w, _ in walks]
        if not set(apart) <= set(here):
            raise SystemExit("--apart names a walk that is not asked")
        run(rest[0], rest[1], walks, apart=[] if kw.get("true_only") else apart, **kw); sys.exit(0 if os.path.exists(rest[0]) else 1)
    print("edges: run <out.json> <made map's folder> --walk <raw> <photos> .. [--true-only] [--stands <walk>] [--apart <walk>] [--lens bend|longer] [--loose] [--roofs <grid> <dir>] [--twin <clean.npz> <twin-map.json>] [--evidence <grid> <dir>] [--lockbox] [--jobs <n>] [--minutes <n>] [--look <folder> <run>] | --selftest [quick | look | faces | T1,T2,..]"); sys.exit(1)
