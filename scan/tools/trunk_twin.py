"""
WHAT THE FINDS OF THE TAUGHT OUTLINE ARE, BY THE TWIN (core session, 2026-12-30; docs/TWIN-TUNING.md 6.98 (13), whose numbers are frozen: none of them is a word here). A print: it changes no word of 6.98 (12), and nothing of it goes back to the finder.

A run of trunk_find.py kept its finds. The twin, a cloud of points made of the videos of the same lot, is asked at each: does a trunk stand here? The twin JUDGES the walks and is never an input to them. What it did not see is NOT KNOWN, never false. No lidar is read. No photo is read, and no net.

    python -I scan/tools/trunk_twin.py run <out.json> --told <trunkoutline.json> --graph <run> --cloud <cloud.npz> --seeds <trunks.npz> --clean <clean.npz> --air <air.npz>.. --tie <twin-map.json> --walk <raw> <walk-placed.npz> [--walk ..] [--jobs <n>]
    python -I scan/tools/trunk_twin.py --selftest [--jobs <n>]                 (made-up places and one made-up lot, whole; about a minute)

IN THIS ORDER:
  1. THE TELLER (Twin.word) is tried: on made-up things, on the twin's own seeds, on places by lot, at the ends of its walls. One bar missed: VOID, and the file of finds is not opened
  2. each find is given ONE place (by_photos, or as it was found): what does that is handed no cloud
  3. each find and its moved places, 5 and 8 ft off, are asked alike, and the words of (13) told
  4. beside, in no word: more and less reach, thickness, and how many of the twin's own trunks the walks could have found
THE TELLER: slices of 10 in over the twin's ground, five low (1.5 to 5.7 ft) and five high (to 9.8). A COLUMN is a straight line, leaning to 14 degrees, about which the points lie on a RING in 3 low slices: a third of the half round drawn, hollow inside, clear outside, five of eight sides open. Goes it on in 2 high slices, it is a TRUNK (or a pole). A shrub is a column at the most, and no trunk.
WHAT FOOLS IT: an evergreen column 9 ft high, a tall shrub of many stems, a flat scrap of wall as wide as a trunk. TRUNK is never "tree".
Places inside are inches over the ground of the twin's own frame. The log: counts, shares, inches. The out file holds places and is private.
"""
import argparse
import hashlib
import json
import math
import os
import sys
import tempfile
import time

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMBA_NUM_THREADS"):
    os.environ.setdefault(_v, "1")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402
from numba import njit  # noqa: E402
from scipy.spatial import cKDTree  # noqa: E402
import trunk_probe as T  # noqa: E402
import trunk_stripes as TS  # noqa: E402
import trunk_vote as TV  # noqa: E402
import tune_clean as TC  # noqa: E402

IN, FT, cut = .0254, .3048, TS.cut
PROOF, PROOF_GRAPH = T.PROOF, "ln1"
# ---- 6.98 (13), as written before it was built. No number here moves after the first real run
LO, TALL, LOW, HIGH = 18., 10., 5, 5                      # the slices: from 1.5 ft up, 10 in each
MID = 45.                                                 # where a line's place is told, in up
STEP, REACH = 2., 12.                                     # the lines tried: every 2 in, within 12
LEAN = np.array([(0., 0.)] + [(math.tan(math.radians(t)) * math.cos(a), math.tan(math.radians(t)) * math.sin(a)) for t in (7, 14) for a in np.arange(8) * math.pi / 4])
RR = np.array([2.5, 3.5, 5., 7., 9.5])                    # half the thicknesses: 5 to 19 in
RING, OUT, NEED = 2., 10., math.pi * TALL / 1.44 / 3      # on the ring; how far outside it is looked; points (one each 1.2 in) of a third of the half round, for each inch of half thickness
ENOUGH, GOES_ON = 3, 2                                    # low slices of a column; high slices of a trunk
WALL_BY, WALL_ON, WALL_RUN = 36., 12., 24.                # a wall mark by a column; at a place; how much of it
MANY = 40                                                 # points of a mass
SQUARE, SHARE, TOP = 8., .9, 24.                          # EMPTY: a column of 8 in, nine tenths of the disc; what is seen over a top
AWAY, CLEAR = (60., 96.), 24.                             # the moved places; none within 2 ft of another find
PHOTOS, AGREE, WITHIN = 5, 8., 3.                         # one place by the photos: so many and half of them; in; s
NEAR = 20.                                                # ft of a photo
BARS = dict(stem=.85, fool=.10, seeds=.60, lot=.15, ends=.10, empty=.05); LEAST_SEEDS, LOTS, ENDS = 8, 200, 100
TOLD, TRUNKS, TIMES, OVER, HARD = 8, 6, 2.5, .20, 6       # the words
THICK = (("under 8 in", 0, 8), ("8 to 14 in", 8, 14.01), ("over 14 in", 14.01, 99))
YES, LOW_, WALL, MASS, EMPTY, BY, TOPLESS, UNSEEN = "TRUNK", "LOW", "WALL", "MASS", "EMPTY", "BY A WALL", "TOP NOT SEEN", "NOT SEEN"
WORDS, NO = (YES, LOW_, WALL, MASS, EMPTY, BY, TOPLESS, UNSEEN), (LOW_, WALL, MASS, EMPTY)
CELL = 5.                                                 # of the look-up, in


def say(s):
    print(s[:889], flush=True)


# ---------------------------------------------------------------- the teller's arithmetic

@njit(cache=False)
def lines(U, P, st, x0, y0, nx, ny, LEAN, RR, floor, out):
    """The best line at each place U (in): P (x, y, up) sorted by slice and 5 in cell, st where each cell begins. floor: a line that cannot come to so many low slices is let go.
    out: worth, low slices, high ones, half thickness, how clean the ring is, which slices (bits), lean x, lean y"""
    K = len(RR); on, inn, far, sec = np.zeros(K), np.zeros(K), np.zeros(K), np.zeros((K, 8)); lo, hi, fit = np.zeros(K), np.zeros(K), np.zeros(K); bit = np.zeros(K, np.int64); reach = RR[-1] + OUT + 1.25; least = NEED * RR[0]; far2 = (RR[-1] + OUT) ** 2
    for u in range(len(U)):
        out[u] = 0; best = 0.
        some = 0                                         # (is there enough about the place at all? the widest lean's own room with it)
        for s in range(LOW):
            w = RR[-1] + RING + abs(LO + TALL * (s + .5) - MID) * .25 + 1.25; n = 0
            for i in range(max(0, int((U[u, 0] - w - x0) // CELL)), min(nx, int((U[u, 0] + w - x0) // CELL) + 1)):
                a, b = max(0, int((U[u, 1] - w - y0) // CELL)), min(ny, int((U[u, 1] + w - y0) // CELL) + 1)
                if b > a: n += st[(s * nx + i) * ny + b] - st[(s * nx + i) * ny + a]
            some += n >= least
        if some < floor: continue
        for l in range(len(LEAN)):
            lo[:] = 0; hi[:] = 0; fit[:] = 0; bit[:] = 0
            for s in range(LOW + HIGH):
                if s < LOW:
                    if lo.max() + LOW - s < floor: break
                elif lo.max() < ENOUGH: break
                z = LO + TALL * (s + .5) - MID; cx, cy = U[u, 0] + LEAN[l, 0] * z, U[u, 1] + LEAN[l, 1] * z; on[:] = 0; inn[:] = 0; far[:] = 0; sec[:] = 0
                a, b = max(0, int((cy - reach - y0) // CELL)), min(ny, int((cy + reach - y0) // CELL) + 1)
                if b <= a: continue
                n = 0; w = RR[-1] + RING + 1.25; a1, b1 = max(0, int((cy - w - y0) // CELL)), min(ny, int((cy + w - y0) // CELL) + 1)      # (a third of the thinnest ring is not even there: this slice does not hold)
                if b1 > a1:
                    for i in range(max(0, int((cx - w - x0) // CELL)), min(nx, int((cx + w - x0) // CELL) + 1)): n += st[(s * nx + i) * ny + b1] - st[(s * nx + i) * ny + a1]
                if n < least: continue
                for i in range(max(0, int((cx - reach - x0) // CELL)), min(nx, int((cx + reach - x0) // CELL) + 1)):
                    for p in range(st[(s * nx + i) * ny + a], st[(s * nx + i) * ny + b]):
                        h = P[p, 2] - MID; dx, dy = P[p, 0] - U[u, 0] - LEAN[l, 0] * h, P[p, 1] - U[u, 1] - LEAN[l, 1] * h; d2 = dx * dx + dy * dy
                        if d2 > far2: continue
                        d = math.sqrt(d2); q = -1
                        for k in range(K):
                            e = d - RR[k]
                            if abs(e) <= RING: on[k] += 1
                            elif e < 0: inn[k] += 1
                            elif e <= OUT:
                                far[k] += 1
                                if q < 0: q = int((math.atan2(dy, dx) + math.pi) / (math.pi / 4)) % 8
                                sec[k, q] += 1
                for k in range(K):
                    need = NEED * RR[k]
                    if on[k] < need or inn[k] > .5 * on[k] or far[k] > .6 * on[k]: continue
                    c = 0
                    for q in range(8): c += sec[k, q] <= .24 * need
                    if c < 5: continue
                    bit[k] |= 1 << s; fit[k] += on[k] / (on[k] + inn[k] + far[k])
                    if s < LOW: lo[k] += 1
                    else: hi[k] += 1
            for k in range(K):
                if lo[k] == 0: continue
                f = fit[k] / (lo[k] + hi[k]); v = lo[k] + ((hi[k] + (5 if hi[k] >= GOES_ON else 0)) if lo[k] >= ENOUGH else 0) + .9 * f      # (of lines that hold as many slices, the one with the cleanest ring)
                if v > best: best = v; out[u, 0] = v; out[u, 1] = lo[k]; out[u, 2] = hi[k]; out[u, 3] = RR[k]; out[u, 4] = f; out[u, 5] = bit[k]; out[u, 6] = LEAN[l, 0]; out[u, 7] = LEAN[l, 1]


class Points:
    """One layer's points (x, y, up; in), sorted as `lines` wants them"""

    def __init__(s, P):
        P = P[(P[:, 2] >= LO) & (P[:, 2] < LO + TALL * (LOW + HIGH))].astype(np.float32); s.n = len(P); s.x0, s.y0 = (np.floor(P[:, :2].min(0) / CELL) * CELL).astype(float).tolist() if s.n else (0., 0.)
        i = np.floor((P[:, :2] - [s.x0, s.y0]) / CELL).astype(np.int64); s.nx, s.ny = (i.max(0) + 1).tolist() if s.n else (1, 1); k = (((P[:, 2] - LO) // TALL).astype(np.int64) * s.nx + i[:, 0]) * s.ny + i[:, 1]
        o = np.argsort(k, kind="stable"); s.P = P[o]; s.st = np.r_[0, np.cumsum(np.bincount(k, minlength=(LOW + HIGH) * s.nx * s.ny))].astype(np.int64)

    def lines(s, U, floor):
        out = np.zeros((len(U), 8))
        if s.n and len(U):
            lines(np.asarray(U, float), s.P, s.st, s.x0, s.y0, s.nx, s.ny, LEAN, RR, floor, out)
        return out


def lattice(reach, step=STEP):
    a = np.arange(-math.floor(reach / step), math.floor(reach / step) + 1) * step; g = np.stack(np.meshgrid(a, a, indexing="ij"), -1).reshape(-1, 2); return g[np.hypot(*g.T) <= reach + 1e-9]


# ---------------------------------------------------------------- the twin, asked

_X = {}


def _word(j):
    return _X["twin"].word(*j)


def _field(j):
    k, U = j; return _X["layers"][k].lines(U, ENOUGH)


class Twin:
    """P: points (x, z, up over the ground; in) no wall's and no ground's; src: each one's layer; W: the walls' points; rub: the middles of the cubes the owner rubbed out; pole: (x, z, reach, from what height) where a thing's top is made up;
    air(x, z, up) -> seen to be empty; ground(xz) -> has the twin ground there?"""

    def __init__(s, P, src, W, rub=None, pole=(), air=None, ground=None):
        for x, z, r, h in pole:                          # (nothing there is judged from that height up)
            k = (np.hypot(P[:, 0] - x, P[:, 1] - z) < r) & (P[:, 2] > h); P, src = P[~k], src[~k]
        s.pole, s.air, s.ground = [tuple(q) for q in pole], air, ground; top = LO + TALL * (LOW + HIGH); band = lambda Q: Q[(Q[:, 2] >= LO) & (Q[:, 2] < top)]  # noqa: E731
        s.layers = [Points(P)] + ([Points(P[src == k]) for k in np.unique(src)] if len(np.unique(src)) > 1 else []); s.low = P[(P[:, 2] >= LO) & (P[:, 2] < LO + TALL * LOW)]; s.W = band(W); s.rub = np.zeros((0, 3)) if rub is None else rub[rub[:, 2] >= 0]
        s.t = {k: cKDTree(v[:, :2]) if len(v) else None for k, v in (("low", s.low), ("W", s.W), ("rub", s.rub))}

    def near(s, what, u, r):
        t = s.t[what]; return getattr(s, what)[t.query_ball_point(np.asarray(u, float), r)] if t is not None else np.zeros((0, 3))

    def wall(s, u, r):
        """Is there a wall mark within r in, 2 ft of it? (Its run is counted in pieces of 4 in along itself, within 3 ft)"""
        Q = s.near("W", u, WALL_BY)[:, :2]
        if len(Q) < 6 or np.hypot(*(Q - u).T).min() > r:
            return False
        q = Q - Q.mean(0); a = np.linalg.svd(q.T @ q)[0][:, 0]; n = np.unique(np.floor(q @ a / 4), return_counts=True)[1]; return 4 * (n >= 2).sum() >= WALL_RUN

    def best(s, u, reach=REACH, floor=2):
        """The best line within reach that holds in 2 low slices or more: of all layers together, and of each alone -> dict or None"""
        U = np.asarray(u, float) + lattice(reach); g = [(L.lines(U, floor)) for L in s.layers]; k, i = max(((k, int(q[:, 0].argmax())) for k, q in enumerate(g)), key=lambda z: g[z[0]][z[1], 0]); q = g[k][i]
        return s.line(U[i], q) if q[0] > 0 else None

    @staticmethod
    def line(at, q):
        return dict(at=np.array(at, float), low=int(q[1]), high=int(q[2]), r=float(q[3]), clean=float(q[4]), top=LO + TALL * int(q[5]).bit_length(), lean=np.array(q[6:8]))

    def over(s, c):
        """Are the 2 ft over a column's top seen empty? Its 8 in square, in 4 of the 6 cubes' heights, nothing rubbed out there"""
        if s.air is None or any(np.hypot(*(c["at"] - (x, z))) < r and c["top"] + TOP > h for x, z, r, h in s.pole):
            return False
        h = c["top"] + np.arange(2., TOP, 4.); m = c["at"] + c["lean"] * (h - MID)[:, None]; q = s.near("rub", m.mean(0), SQUARE)
        if len(q) and ((q[:, 2] > c["top"]) & (q[:, 2] < c["top"] + TOP)).any():
            return False
        d = np.array([(a, b) for a in (-2., 2.) for b in (-2., 2.)]); X = m[:, None] + d; return bool(s.air(X[..., 0], X[..., 1], np.repeat(h[:, None], 4, 1)).all(1).sum() >= 4)

    def nothing(s, u, reach=REACH):
        """EMPTY, by the air alone: over nine tenths of the disc a square of 8 in is seen through whole, at some height of 3 low slices of 5 (what stands there stands at every height)"""
        if s.air is None:
            return False
        n = int(reach // STEP) + 1; a = np.arange(-n, n + 1) * STEP; h = np.array([LO + TALL * i + d for i in range(LOW) for d in (5 / 3, 5., 25 / 3)]); X, Y, H = np.meshgrid(u[0] + a, u[1] + a, h, indexing="ij"); E = s.air(X, Y, H)
        q = E[:-2, :-2] & E[2:, :-2] & E[:-2, 2:] & E[2:, 2:]; q = q.reshape(*q.shape[:2], LOW, 3).any(3).sum(2) >= 3; c = np.stack(np.meshgrid(a[1:-1], a[1:-1], indexing="ij"), -1); return bool(q[np.hypot(c[..., 0], c[..., 1]) <= reach + 1e-9].mean() >= SHARE)

    def rubbed(s, u):
        q = s.near("rub", u, REACH)[:, 2]; q = (q[(q >= LO) & (q < LO + TALL * LOW)] - LO) // TALL; return len(np.unique(q)) >= 2

    def word(s, u, reach=REACH):
        """(13)'s one word of a place -> dict(word, of the column: at, r, low, high, top)"""
        u = np.asarray(u, float); c = s.best(u, reach); D = dict(place=u, word=UNSEEN) | ({} if c is None else c)
        if s.ground is not None and not s.ground(u):
            return D
        if c and c["low"] >= ENOUGH:
            D["word"] = BY if s.wall(c["at"], WALL_BY) else YES if c["high"] >= GOES_ON else LOW_ if s.over(c) else TOPLESS; return D
        if s.rubbed(u):                                  # (where the owner's rubber was, no word is told for want of a column)
            return D
        if s.wall(u, WALL_ON):
            D["word"] = WALL; return D
        n = np.bincount(((s.near("low", u, REACH)[:, 2] - LO) // TALL).astype(int), minlength=LOW)
        if (n > 0).sum() >= 3 and n.sum() >= MANY and (c is None or c["low"] < 2):
            D["word"] = MASS; return D
        if s.nothing(u, reach):
            D["word"] = EMPTY
        return D

    def words(s, U, reach=REACH, n=1):
        """`word` of each place, by n processes"""
        warm(); _X["twin"] = s; R = TV.many(_word, [(u, reach) for u in U], n); _X.clear(); return R

    def columns(s, U, n=1):
        """Every column over the ground that U (places each 2 in) covers, each once -> [line]"""
        warm(); _X["layers"] = s.layers; m = max(1, len(U) // (32 * n)); J = [(k, U[i:i + m]) for k in range(len(s.layers)) for i in range(0, len(U), m)]; G = TV.many(_field, J, n); at = np.concatenate([u for _, u in J]) if J else np.zeros((0, 2)); q = np.concatenate(G) if G else np.zeros((0, 8)); _X.clear()
        k = q[:, 1] >= ENOUGH; at, q = at[k], q[k]; o = np.argsort(-q[:, 0], kind="stable"); at, q = at[o], q[o]; gone = np.zeros(len(at), bool); t = cKDTree(at) if len(at) else None; out = []
        for i in range(len(at)):
            if not gone[i]:
                gone[t.query_ball_point(at[i], REACH)] = True; out.append(s.line(at[i], q[i]))
        return out


# ---------------------------------------------------------------- made-up things, asked first of all

def cyl(g, r, x, y, arc, lo=0., hi=150., lean=(0., 0.), noise=.7, keep=1.):
    n = int(arc * r * (hi - lo) / 1.44 * keep); a = g.uniform(0, 6.28) + g.uniform(0, arc, n); h = g.uniform(lo, hi, n); q = r + g.normal(0, noise, n); return np.c_[x + q * np.cos(a) + lean[0] * (h - MID), y + q * np.sin(a) + lean[1] * (h - MID), h]


def twigs(g, x, y, R, H, n):
    out = []
    for _ in range(n):
        c = np.r_[x, y, 0] + np.r_[g.normal(0, R / 2, 2), g.uniform(0, H)]; d = g.normal(0, 1, 3); L = g.uniform(6, 20); m = int(L / 1.2); out.append(c + np.outer(np.linspace(0, L, m), d / np.linalg.norm(d)) + g.normal(0, .5, (m, 3)))
    return np.concatenate(out)


def flat(g, x, y, a, L, H=120.):
    n = int(L * H / 1.44); s = g.uniform(0, L, n); return np.c_[x + s * math.cos(a) + g.normal(0, .7, n), y + s * math.sin(a) + g.normal(0, .7, n), g.uniform(0, H, n)]


def shell(g, x, y, z, a, b, arc=3.6, keep=.9):
    """A shrub as the twin draws one: a lumpy shell"""
    n = int(4 * math.pi * ((a * a * 2 + 2 * a * b) / 3) * arc / 6.28 / 1.44 * keep); t = g.uniform(0, arc, n) + g.uniform(0, 6.28); u = g.uniform(-1, 1, n); k = g.normal(0, 1, 6); w = 1 + .12 * (k[0] * np.sin(3 * t) + k[1] * np.cos(5 * t) + k[2] * np.sin(4 * u + 2 * t)); r = a * np.sqrt(1 - u * u) * w; return np.c_[x + r * np.cos(t), y + r * np.sin(t), z + b * u]


THINGS = {  # name: (which bar, how it is made of a chance maker and a place)
    "a whole stem": ("stem", lambda g, x, y: cyl(g, g.uniform(3, 9), x, y, g.uniform(1.6, 4.5), lean=LEAN[g.integers(9)] * g.random())),
    "a shrub 2 ft wide, 5 ft high": ("fool", lambda g, x, y: shell(g, x, y, 30, g.uniform(9, 13), g.uniform(28, 38))),
    "a shrub 4 ft wide, 6 ft high": ("fool", lambda g, x, y: shell(g, x, y, 36, g.uniform(18, 28), g.uniform(34, 42))),
    "dense twigs, 6 ft": ("fool", lambda g, x, y: twigs(g, x, y, g.uniform(10, 24), 70, 300)),
    "dense twigs, 11 ft": ("fool", lambda g, x, y: twigs(g, x, y, g.uniform(10, 24), 130, 550)),
    "a post 6 ft high": ("fool", lambda g, x, y: cyl(g, 2.5, x, y, 4, 0, 72)),
    "a house corner with no wall mark": ("fool", lambda g, x, y: (lambda a: np.r_[flat(g, x, y, a, 80), flat(g, x, y, a + math.pi / 2, 80)])(g.uniform(0, 6.28))),
    "an evergreen column 9 ft high": ("", lambda g, x, y: shell(g, x, y, 54, g.uniform(8, 12), 56)),
    "a shrub of nine stems, 7 ft": ("", lambda g, x, y: np.concatenate([cyl(g, g.uniform(.6, 1.4), x + g.normal(0, 7), y + g.normal(0, 7), 6.28, 0, 84, g.normal(0, .12, 2), keep=.7) for _ in range(9)])),
    "a flat scrap of wall 14 in wide": ("", lambda g, x, y: flat(g, x, y, g.uniform(0, 6.28), 14))}


def _made(j):
    k, n, seed = j; bar, make = list(THINGS.values())[k]; g = np.random.default_rng((seed, k)); at = 240. * np.stack(np.divmod(np.arange(n), 10), 1)
    P = np.concatenate([np.r_[make(g, *(u + np.clip(g.normal(0, 5.5, 2), -8, 8))), twigs(g, *(u + g.uniform(-60, 60, 2)), 20, 50, 25)] for u in at]); w = Twin(P, np.zeros(len(P), int), np.zeros((0, 3))); R = [w.word(u) for u in at]; return bar, float(np.mean([r["word"] == YES for r in R])), float(np.mean([r.get("low", 0) >= ENOUGH for r in R]))


def made_up(n=60, jobs=1, seed=13):
    """Each made-up thing n times, 20 ft apart, with a few loose twigs, each asked at a place some 6 in off it and never over 12 (farther is the find's error, not the teller's) -> {name: (bar's name, share TRUNK, share a low column)}"""
    warm(); return dict(zip(THINGS, TV.many(_made, [(k, n, seed) for k in range(len(THINGS))], jobs)))


def warm():
    """The arithmetic made ready once, before the processes part"""
    Points(np.array([[0., 0, 30], [1, 1, 40]])).lines(np.zeros((1, 2)), 1)


# ---------------------------------------------------------------- one place a find: no cloud is handed to any of this

def turned_to(v, th):
    """A way on the map (east, north) -> the twin's (x, z), by the turn from the twin to the map there (tune_tie.moments)"""
    c, s = math.cos(th), math.sin(th); return np.array([c * v[0] + s * v[1], s * v[0] - c * v[1]])


def by_photos(at, shows, Z):
    """A find (m on the map: east, north) laid in the twin by each photo that showed it, by that photo's own placing there, turn and all. shows: [(walk, photo)]; Z: {walk: ({photo: s}, moments)} -> its place (x, z) m or None, how many photos could, of how many, how many of those agree"""
    L = []
    for w, f in shows:
        t, m = Z.get(w, ({}, None)); q = t.get(f)
        if q is None or m is None or not len(m):
            continue
        i = int(np.abs(m[:, 0] - q).argmin())
        if abs(m[i, 0] - q) <= WITHIN:
            L.append(m[i, [1, 3]] + turned_to(np.asarray(at, float)[:2] - m[i, 4:6], m[i, 7]))
    L = np.array(L).reshape(-1, 2); n = len(L)
    if n < PHOTOS or 2 * n < len(shows):
        return None, n, len(shows), 0
    k = np.hypot(*(L - np.median(L, 0)).T) <= AGREE * IN; return (np.median(L[k], 0) if 2 * k.sum() >= n else None), n, len(shows), int(k.sum())


class Tie:
    """The twin on the map (twin-map.json): a place there and back, at the height MID over the twin's ground"""

    def __init__(s, path, ground):
        j = json.load(open(path)); s.M = np.array(j["M"], float).reshape(4, 4); s.ok = j.get("ok") is not False; s.g = ground; s.size = float(np.cbrt(np.linalg.det(s.M[:3, :3])))

    def on_map(s, X):
        X = np.asarray(X, float).reshape(-1, 2); y = (np.nan_to_num(s.g(X), nan=0.) if len(X) else np.zeros(0)) + MID * IN; return (np.c_[X[:, 0], y, X[:, 1]] @ s.M[:3, :3].T + s.M[:3, 3])[:, :2]

    def in_twin(s, Q):
        Q = np.asarray(Q, float).reshape(-1, 2); I = np.linalg.inv(s.M[:3, :3]); X = np.zeros((len(Q), 2)); up = np.full(len(Q), np.nanmedian(s.g(X)) if np.isfinite(s.g(X)).any() else 0.)
        for _ in range(4):                               # (the map's height of the place hangs on where it is: the tilt is a degree or so)
            h = X @ s.M[2, [0, 2]] + s.M[2, 1] * up + s.M[2, 3]; X = ((np.c_[Q, h] - s.M[:3, 3]) @ I.T)[:, [0, 2]]; y = s.g(X); up = np.where(np.isfinite(y), y, up - MID * IN) + MID * IN
        return X


def around(u, others):
    """A place's moved ones: 5 and 8 ft off, eight ways each, less those within 2 ft of another find (in)"""
    O = np.asarray(others, float).reshape(-1, 2); return [v for far in AWAY for k in range(8) for v in [u + far * np.array([math.cos(k * math.pi / 4), math.sin(k * math.pi / 4)])] if not len(O) or np.hypot(*(O - v).T).min() >= CLEAR]


# ---------------------------------------------------------------- the words

def bars(k, n):
    """k of n -> the 95% bars of the share (Wilson's)"""
    if not n:
        return 0., 1.
    z, p = 1.96, k / n; m, h = (p + z * z / 2 / n) / (1 + z * z / n), z * math.sqrt(p * (1 - p) / n + z * z / 4 / n / n) / (1 + z * z / n); return max(0., m - h), min(1., m + h)


def of(k, n):
    a, b = bars(k, n); return f"{k} of {n}" + (f" ({100 * k / n:.0f}%, 95% bars {100 * a:.0f} to {100 * b:.0f})" if n else "")


def tally(L):
    """Words -> counts: told, trunk, mass, low, every (all but those by a wall, which are in no share)"""
    n = {w: sum(x == w for x in L) for w in WORDS}; return dict(n=n, trunk=n[YES], told=n[YES] + sum(n[w] for w in NO), mass=n[MASS], low=n[LOW_], every=len(L) - n[BY])


def rule(F, M):
    """(13): the finds' words and all their moved places' -> the word, why"""
    a, b = tally(F), tally(M); e = 1e-9; t, q = a["told"], a["trunk"]; hard = t - a["mass"]; p, r = q / max(1, a["every"]), b["trunk"] / max(1, b["every"]); more = " POSTS OR SHRUBS: half of what is told, or more, ends low." if t >= TOLD and 2 * a["low"] >= t else ""
    if t < TOLD:
        return "NOT TOLD", f"{t} finds told, {TOLD} wanted"
    if q >= TRUNKS and q >= .6 * t - e and b["every"] and p >= TIMES * r - e:
        return "WORTH IT", f"{q} of {t} told stand on a trunk, and of all finds {100 * p:.0f}% do beside {100 * r:.0f}% of all moved places" + more
    if hard >= HARD and q <= .4 * hard + e and p <= r + OVER + e:
        return "CLOSE IT", f"{q} of {hard} told (masses left out) stand on a trunk, and of all finds {100 * p:.0f}% beside {100 * r:.0f}% of all moved places" + more
    return "BETWEEN", f"{q} trunks of {t} told ({hard} without the masses); of all finds {100 * p:.0f}%, of all moved places {100 * r:.0f}%" + more


MEANS = {"WORTH IT": "a new walk is asked for by (14); a net of our own is DESIGNED only after a GO there.", "CLOSE IT": "(14) is not run; closed: this net's finds on these photos.", "BETWEEN": "no walk is asked for; (14) may still run on one that comes.", "NOT TOLD": "no walk is asked for; (14) may still run on one that comes.", "VOID": "nothing is told of the finds; it is no CLOSE IT."}


def counts(L):
    n = tally(L)["n"]; return ", ".join(f"{w} {n[w]}" for w in WORDS)


# ---------------------------------------------------------------- the files

class Void(Exception):
    """Nothing may be told, and why"""


def refuse(names, graph=""):
    if any(PROOF in str(x) for x in names):
        raise SystemExit(f"walk {PROOF} is kept for the one proof (6.98 (7) 7): refused, nothing read")
    if str(graph).lower() == PROOF_GRAPH:
        raise SystemExit(f"the graph {PROOF_GRAPH} holds the walk kept for the one proof (6.98 (7) 7): refused, nothing read")


def read_twin(cloud, clean, air):
    """-> Twin, ground (metres in, metres out), the walls' ends (in)"""
    C = TC.Clean(clean).T; g = C["g"]; k = g["kind"] == TC.GROUND; ground = TC.ground_lookup(np.stack([(g["ix"][k] + .5) * TC.SQ, (g["iz"][k] + .5) * TC.SQ], 1), g["y"][k]); cl = np.load(cloud); flag = cl["flag"]
    up = lambda P: np.c_[P[:, [0, 2]], P[:, 1] - ground(P[:, [0, 2]])] / IN if len(P) else np.zeros((0, 3))  # noqa: E731
    fit = lambda P: P[np.isfinite(P[:, 2])]  # noqa: E731
    k = flag == 0; P = up(cl["P"][k].astype(float)); q = np.isfinite(P[:, 2]) & (P[:, 2] >= LO) & (P[:, 2] < LO + TALL * (LOW + HIGH)); src = cl["src"][k][q]; P = P[q]; W = fit(up(cl["P"][flag == 2].astype(float))); rub = fit(up((cl["erased"].reshape(-1, 3) + .5) * TC.ERASE_VOX))
    pole = [(x / IN, z / IN, r / IN, h) for x, z, r, y in cl["pole"].reshape(-1, 4) for h in [(y - ground(np.array([[x, z]]))[0]) / IN] if np.isfinite(h)]; A = TC.Air(air)
    def seen(x, z, h):
        y = ground(np.stack([x, z], -1).reshape(-1, 2) * IN).reshape(np.shape(x)); return A.empty(np.stack([x * IN, np.nan_to_num(y) + h * IN, z * IN], -1)) & np.isfinite(y)
    w = Twin(P, src, W, rub, pole, seen if len(A) else None, lambda u: np.isfinite(ground(np.asarray(u, float).reshape(1, 2) * IN)[0])); say(f"THE TWIN: {len(P):,} points from 1.5 to 9.8 ft up that are no wall's and no ground's, in {len(np.unique(src))} layers; {len(w.W):,} of walls; {len(rub):,} cubes rubbed out; air by {len(A)} captures.")
    F, E = C.get("f"), []
    for f in range(len(F["nu"]) if F else 0):
        if F["mark"][f] == TC.PHANTOM:
            continue
        c = np.flatnonzero((C["c"]["face"] == f) & (C["c"]["state"] == TC.FACE)); j = c - np.searchsorted(C["c"]["face"], f); a, b = j // F["nv"][f], j % F["nv"][f]; X = TC.place_of(F, f, (a + .5) * TC.SQ, (b + .5) * TC.SQ); h = (X[:, 1] - ground(X[:, [0, 2]])) / IN; k = (h > LO) & (h < LO + TALL * (LOW + HIGH))
        if k.any():
            E += [TC.place_of(F, f, u * TC.SQ, (b[k].mean() + .5) * TC.SQ).reshape(3)[[0, 2]] / IN for u in (a[k].min(), a[k].max() + 1)]
    return w, ground, np.array(E).reshape(-1, 2)


def named(raw):
    """A walk's photos by name -> s"""
    return {os.path.basename(k["name"]): float(k["t"]) for k in TS.PT.keys_of(raw)[0]}


def laid(walks):
    """The walks' laid photos that hold the band, by the frozen reader and with no picture opened (trunk_vote.read_one is handed a blank one of the size it reads at: which bearings a photo holds hangs on its lens and pose alone) -> [spells of each walk], places ft"""
    import sky_open
    R, E = [], []
    with tempfile.TemporaryDirectory() as d:
        for i, raw in enumerate(walks):
            p = f"{d}/{i}"; os.makedirs(p)
            for n in named(raw):                         # (stand-ins: the reader takes only photos that are there, and looks at no more than their size)
                with open(os.path.join(p, n), "wb") as f:
                    f.truncate(2000)
            r = TS.photos_of(raw, p); e = sky_open.own_ground(raw); R.append(r); E.append(None if e is None else np.stack(e, 1) / FT)
    TV._G.update(ground=TV.ground_cells(E), kinds=None); S = []
    for i, r in enumerate(R):
        P = []
        for p in r["P"]:
            w = int(round(p["wh"][0] * TS.ED.TALL / p["wh"][1])); im = np.zeros((TS.ED.TALL, w), np.uint8); q = TV.read_one(dict(p, im=im, L=np.asarray(p["lens"]) * np.tile([w, TS.ED.TALL] / p["wh"], 2)))
            if q and q["span"] is not None:
                P.append(q)
        S.append(TV.grouped(P, i))
    return S, np.concatenate([s.C for L in S for s in L]) if any(S) else np.zeros((0, 2))


def held(u, S):
    """Do 8 photos of a walk hold a place (ft on the map), crossing to 5 in? As trunk_cross.B.ask counts them -> the most photos of a walk that does, or 0"""
    n_ = 0; tb, ti = (.2 + .05 * 3) * TV.D2R, 2 / 12
    for L in S:
        n, I = 0, np.zeros((2, 2))
        for q in L:
            v = u - q.C; d = np.hypot(*v.T); az = np.arctan2(v[:, 0], v[:, 1]); a = TV.wrap(az - q.arg[2]); g = (a > q.arg[3] + .02) & (a < q.arg[4] - .02) & (d < 45) & (d > 2); y = np.stack([np.cos(az[g]), -np.sin(az[g])], 1) / ((tb + ti / d[g]) * d[g])[:, None]; I += y.T @ y; n += int(g.sum())
        if n >= TS.ASKED and TV.sure(I) <= TV.AXIS:
            n_ = max(n_, n)
    return n_


# ---------------------------------------------------------------- one run

def tried(w, seeds, E, U, g, cols, n_made=60, jobs=1):
    """THE TELLER TRIED -> what came, the first bar missed or None, whether EMPTY is struck. U: the ground near the photos, places each 2 in; cols: every column there"""
    D = dict(made={k: v for k, v in made_up(n_made, jobs).items()}); miss = []; pct_ = lambda x: f"{100 * x:.0f}%"  # noqa: E731
    for k, (b, t, _) in D["made"].items():
        if (b == "stem" and t < BARS["stem"] - 1e-9) or (b == "fool" and t > BARS["fool"] + 1e-9):
            miss.append(f"{k}, made up, reads TRUNK {pct_(t)}")
    say("THE TELLER ON MADE-UP THINGS, TRUNK / a low column: " + "; ".join(f"{k} {pct_(t)} / {pct_(c)}" for k, (b, t, c) in D["made"].items() if b) + ". (Bars: the stems 85%, the rest 10% at most.) What fools it, in no bar: " + "; ".join(f"{k} {pct_(t)}" for k, (b, t, _) in D["made"].items() if not b) + ".")
    up = [q["word"] for q in w.words(seeds, n=jobs)]; t = tally(up); D["seeds"] = up; few = t["every"] < LEAST_SEEDS; say(f"ON THE TWIN'S OWN SEEDS, 19 in thick at the most, drawn from under 2 ft to over 8: {len(up)}: {counts(up)}. TRUNK {of(t['trunk'], t['every'])}" + (f": under {LEAST_SEEDS} of them, so told and no bar." if few else "; 60% wanted."))
    if not few and t["trunk"] < BARS["seeds"] * t["every"] - 1e-9:
        miss.append(f"the twin's own seeds read TRUNK {pct_(t['trunk'] / t['every'])}")
    for key, name, Q, n, b in (("lot", f"BY LOT, within {NEAR:.0f} ft of the walks' photos", U, LOTS, BARS["lot"]), ("ends", "AT THE ENDS OF THE TWIN'S WALLS", E, ENDS, BARS["ends"])):
        Q = Q[g.choice(len(Q), min(n, len(Q)), replace=False)] if len(Q) else Q; L = [q["word"] for q in w.words(Q, n=jobs)]; t = tally(L); D[key] = L; say(f"{name}: {len(L)} places: {counts(L)}. TRUNK {of(t['trunk'], t['every'])}; {pct_(b)} at most." + ("" if len(L) >= n else f" ({n} were wanted, there are no more.)"))
        if t["every"] and t["trunk"] > b * t["every"] + 1e-9:
            miss.append(f"places {'by lot' if key == 'lot' else 'at the ends of walls'} read TRUNK {pct_(t['trunk'] / t['every'])}")
    if not len(D["lot"]):
        miss.append("no place could be drawn by lot near the walks' photos")
    e = sum(w.nothing(c["at"]) for c in cols); struck = not cols or e > BARS["empty"] * len(cols); D.update(columns=len(cols), columns_empty=e, struck=struck); say(f"EMPTY, by the air alone, at the places near the photos where the points have a column: {of(e, len(cols))}; over 1 in 20 strikes it: " + ("EMPTY IS STRUCK for this run, and reads NOT SEEN." if struck else "it stands."))
    return D, miss, struck


def ground_near(C, tie, w, ground):
    """Places each 2 in of the twin's plane that have ground and lie within 20 ft of a photo (in)"""
    if not len(C):
        return np.zeros((0, 2))
    X = tie.in_twin(C * FT) / IN; X = np.unique(np.round(X / 6) * 6, axis=0); lo, hi = np.floor((X.min(0) - NEAR * 12) / 24) * 24, X.max(0) + NEAR * 12; a, b = (np.arange(lo[i], hi[i] + 24, 24.) + 12 for i in (0, 1)); S = np.stack(np.meshgrid(a, b, indexing="ij"), -1).reshape(-1, 2); t = cKDTree(X); S = S[t.query(S)[0] < NEAR * 12 + 17]; S = S[np.isfinite(ground(S * IN))]
    d = np.stack(np.meshgrid(np.arange(-11., 12, STEP), np.arange(-11., 12, STEP), indexing="ij"), -1).reshape(-1, 2); U = (S[:, None] + d).reshape(-1, 2); return U[t.query(U)[0] <= NEAR * 12]


def _clean(x):
    return {str(k): _clean(v) for k, v in x.items()} if isinstance(x, dict) else [_clean(v) for v in x] if isinstance(x, (list, tuple)) else _clean(x.tolist()) if isinstance(x, (np.ndarray, np.generic)) else None if isinstance(x, float) and not math.isfinite(x) else x


def run(out, told, graph, cloud, seeds, clean, air, tie, walks, n=1, n_made=60):
    refuse([x for w in walks for x in w], graph); t0 = time.time(); ids = [os.path.basename(os.path.normpath(r)).replace("raw-", "") for r, _ in walks]
    D = dict(v=1, tool="trunk_twin", word="VOID", why="", code=hashlib.sha256(open(os.path.abspath(__file__), "rb").read()).hexdigest(), graph=graph, ids=ids); keep = lambda: json.dump(_clean(D), open(out, "w"))  # noqa: E731
    say(f"WHAT THE FINDS ARE, BY THE TWIN (docs/TWIN-TUNING.md 6.98 (13)), the code {D['code'][:12]}. A print: (12)'s word stands whatever comes. The twin judges and is no input; what it did not see is NOT KNOWN. No lidar, no photo, no net.")
    try:
        for f in (told, cloud, seeds, clean, clean[:-4] + ".json", tie, *air, *(z for _, z in walks)):
            if not os.path.isfile(f):
                raise Void(f"a file is wanting ({os.path.basename(f)}), and no other is read in its place")
        _run(D, told, graph, cloud, seeds, clean, air, tie, walks, ids, n, n_made)
    except Void as e:
        D.update(word="VOID", why=str(e))
    say("--------------------------------------------------------------"); say(f"THE WORD: {D['word']}: {D['why']}."); say(f"WHAT IT MEANS: {MEANS[D['word']]} {time.time() - t0:.0f} s."); keep(); return D


def _run(D, told, graph, cloud, seeds, clean, air, tie_, walks, ids, n, n_made):
    import tune_place as P
    import tune_tie as TI_
    w, ground, E = read_twin(cloud, clean, air); tie = Tie(tie_, ground); g = np.random.default_rng(6981)
    if not tie.ok:
        raise Void("the placing of the twin on the map says of itself that it is not to be trusted")
    if w.air is None:
        raise Void("neither capture's air may be used")
    S, C = laid([r for r, _ in walks])
    if not len(C):
        raise Void("no walk has laid photos that hold the band")
    U = ground_near(C, tie, w, ground); cols = w.columns(U, n); say(f"THE GROUND within {NEAR:.0f} ft of the {len(C)} photos that hold the band: {len(U) * STEP ** 2 / 144:,.0f} sq ft that the twin has a ground for; {len(cols)} columns on it.")
    s = dict(np.load(seeds)); d = s["axis"] / s["axis"][:, 1:2]; q = (s["foot"] + d * MID * IN)[:, [0, 2]] / IN; k = (2 * s["r"] / IN <= 19) & (s["lo"] < 2 * FT) & (s["hi"] > 8 * FT)      # (`lo` is where a seed was looked for from, 1.5 ft for all: whether it is drawn there is read off the points)
    low = w.low[w.low[:, 2] < LO + TALL]; t = cKDTree(low[:, :2]) if len(low) else None; foot = (s["foot"] + d * (LO + TALL / 2) * IN)[:, [0, 2]] / IN; k = [i for i in np.flatnonzero(k) if t is not None and len(t.query_ball_point(foot[i], s["r"][i] / IN + RING)) >= 6]
    D["tried"], miss, struck = tried(w, q[k], E, U, g, cols, n_made, n)
    if miss:
        raise Void("THE TELLER DOES NOT HOLD (" + "; ".join(miss) + "): the finds were not read")
    say("THE TELLER HOLDS. Now the finds.")
    # one place a find: this is handed the tie, the walks' own paths and nothing of the cloud
    J = json.load(open(told)); refuse(J.get("ids") or [], J.get("graph") or "")
    if J.get("tool") != "trunk_find" or J.get("word") != "JUDGED":
        raise Void("the run named never judged its lot")
    if J.get("graph") != graph or sorted(J["ids"]) != sorted(ids):
        raise Void("the run named was of another graph, or of other walks")
    F = [f for f in J["finds"] if not f["apart"]]
    if not F:
        raise Void("the run named has no finds")
    Z = {i: (named(r), TI_.moments(r, P.load(z))) for i, (r, z) in zip(ids, walks)}; at = np.array([f["at"] for f in F], float); was = tie.in_twin(at) / IN; now, how = was.copy(), []
    for i, f in enumerate(F):
        u, *c = by_photos(at[i], [x[:2] for x in f["shows"]], Z); how.append(c); now[i] = was[i] if u is None else u / IN; f["placed"] = u is not None
    m = np.array([f["placed"] for f in F]); c = J.get("photos") or {}; c = c["laid"] - c["unread"] - c["no_band"] if c else None; say(f"THE RUN had {c} photos that hold the band; this reading of the same walks, {len(C)}." if c is not None else "The run does not say how many photos it had."); say(f"ONE PLACE A FIND: {len(F)} finds; {m.sum()} by their own photos ({cut([c[2] for c, k in zip(how, m) if k])} of {cut([c[1] for c, k in zip(how, m) if k])} photos agree, 20/50/80%), moved {cut(np.hypot(*(now - was).T)[m])} in from where the tie alone has them; {(~m).sum()} as found (too few photos placed near them {sum(c[0] < PHOTOS or 2 * c[0] < c[1] for c, k in zip(how, m) if not k)}, or the photos do not agree {sum(c[0] >= PHOTOS and 2 * c[0] >= c[1] for c, k in zip(how, m) if not k)}).")
    # asked
    mend = lambda q: dict(q, word=UNSEEN) if struck and q["word"] == EMPTY else q  # noqa: E731
    def asked(X, reach=REACH):
        B = [around(u, np.delete(X, i, 0)) for i, u in enumerate(X)]; R = [mend(q) for q in w.words([*X, *(v for b_ in B for v in b_)], reach, n)]; at_ = np.r_[len(X), len(X) + np.cumsum([len(b_) for b_ in B])]; return R[:len(X)], [R[i:j] for i, j in zip(at_, at_[1:])]
    A, M = asked(now); a, b = [q["word"] for q in A], [q["word"] for L in M for q in L]; ta, tb, tl = tally(a), tally(b), tally([UNSEEN if struck and x == EMPTY else x for x in D["tried"]["lot"]])
    say(f"THE {len(a)} FINDS: {counts(a)}."); say(f"THE {len(b)} MOVED PLACES, 5 and 8 ft off: {counts(b)}.")
    say(f"ON A TRUNK: of the {ta['told']} finds told {of(ta['trunk'], ta['told'])}, masses left out {of(ta['trunk'], ta['told'] - ta['mass'])}; of all finds {of(ta['trunk'], ta['every'])}, of all moved places {of(tb['trunk'], tb['every'])}; the lot's own rate {of(tl['trunk'], tl['every'])}, of what is told there {of(tl['trunk'], tl['told'])}.")
    D["word"], D["why"] = rule(a, b)
    # beside, in no word
    line = lambda X, r=REACH: (lambda q: (lambda x, y: f"finds {of(x['trunk'], x['every'])}, moved {of(y['trunk'], y['every'])}")(tally([z["word"] for z in q[0]]), tally([z["word"] for L in q[1] for z in L])))(asked(X, r))  # noqa: E731
    say(f"BESIDE, IN NO WORD: on a trunk, within 8 in: {line(now, 8.)}; within 24 in: {line(now, 24.)}; the finds as found, by the tie alone: {line(was)}.")
    y = [(2 * q["r"], 24 * f["half_ft"]) for q, f in zip(A, F) if q["word"] == YES]; say(f"  THICK, where a find stands on a trunk: the twin's {cut([p[0] for p in y])} in, the find's own {cut([p[1] for p in y])}; apart {cut([abs(p[0] - p[1]) for p in y])} (20/50/80%). Off the find's place {cut([np.hypot(*(q['at'] - q['place'])) for q in A if q['word'] == YES])} in.")
    lock = TC.fold_of(*(now * IN).T)[1] == TC.LOCK; H = [q for p in J.get("places") or [] for q in p["asked"]]; shown = np.array([v for q in H for v, z in q["moved"] if z >= TS.SHOWN], float).reshape(-1, 2); sw = [mend(q)["word"] for q in w.words(tie.in_twin(shown) / IN if len(shown) else [], n=n)]
    say(f"  {lock.sum()} of the finds stand in the lock box's tiles (6.42 spent it). A left-out walk's photos that held each place asked: {cut([q['held'] for q in H])} (20/50/80%, {len(H)} askings). Of the {len(sw)} moved places that a walk SHOWED, {sum(x == YES for x in sw)} stand on a trunk ({counts(sw)}).")
    st = [c for c in cols if c["high"] >= GOES_ON]; by = [w.wall(c["at"], WALL_BY) for c in st]; st = [c for c, k in zip(st, by) if not k]; X = tie.on_map(np.array([c["at"] for c in st]).reshape(-1, 2) * IN) / FT; hold = np.array([held(x, S) > 0 for x in X], bool); has = np.array([np.hypot(*(now - c["at"]).T).min() <= REACH for c in st], bool); r = np.array([2 * c["r"] for c in st])
    say(f"  REACH, the other way round: {len(st)} TRUNKS (or poles) stand near the photos ({sum(by)} more by a wall, left out). By thickness, how many / 8 photos of a walk held them, crossing / a find within 12 in / of those held: " + "; ".join(f"{t_} {k.sum()} / {(k & hold).sum()} / {(k & has).sum()} / {(k & hold & has).sum()}" for t_, lo, hi in (*THICK, ("all", 0, 99)) for k in [(r >= lo) & (r < hi)]) + ". One with no find is a miss of the finder's; a find where the twin did not see is nothing.")
    D.update(struck=struck, finds=[dict(place=now[i] * IN, was=was[i] * IN, placed=bool(m[i]), photos=how[i], lock=bool(lock[i]), half_ft=f["half_ft"], score=f["score"], word=A[i]["word"], column={k: A[i][k] for k in ("at", "r", "low", "high", "top") if k in A[i]}, moved=[dict(place=q["place"] * IN, word=q["word"]) for q in M[i]]) for i, f in enumerate(F)], trunks=[dict(at=c["at"] * IN, thick=2 * c["r"], held=bool(h), found=bool(k)) for c, h, k in zip(st, hold, has)])


# ---------------------------------------------------------------- the self-test

QM, SH = .6, np.array([12., 3., -7.])                    # the made-up lot: how its map lies to its twin (a turn, a shift; x east, y up, z south)


def _lot(d, seed=1):
    """One made-up lot, whole, in the files a run reads: two walks as the phone sent them (tune_place._made_up), laid on a map; their placing in the twin; the twin's cloud, seeds, clean twin and air; the tie -> what `run` is given, where its things stand; and a maker of finds"""
    import tune_place as P
    g = np.random.default_rng(seed); ground = lambda x: .05 * x - .05; c, s = math.cos(QM), math.sin(QM); R = np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]]); walks = []; os.makedirs(d, exist_ok=True)  # noqa: E731
    for j in (1, 2):
        w = f"170000000000{j}"; raw = f"{d}/raw-{w}"; _, true = P._made_up(raw, j, 4., jumps=0, stray=0.); W = []; tr = np.fromfile(f"{raw}/track-0000.bin", "<f4").reshape(-1, 10); ks = json.load(open(f"{raw}/keys-0000.json")); json.dump([dict(k, odo=float(np.interp(k["t"], tr[:, 0], tr[:, 1]))) for k in ks], open(f"{raw}/keys-0000.json", "w"))
        i = np.arange(0, len(true["T"]), 10); m = len(i); np.savez(f"{d}/walk-{w}-pp.npz", t=true["T"][i], C=true["C"][i] + g.normal(0, .01, (m, 3)), R=true["M"][i], cs=true["cs"][i], broken=np.zeros(m, bool), near_s=np.zeros(m), sd_m=np.full(m, .02), sd_deg=np.full(m, .1), size=1.012)      # (as tune_place.run writes one)
        i = np.sort(g.integers(0, len(true["T"]), 9000)); v = true["cs"][i] + np.c_[g.uniform(-3, 3, 9000), np.full(9000, -1.45), g.uniform(-3, 3, 9000)]; np.c_[true["T"][i], np.interp(true["T"][i], tr[:, 0], tr[:, 1]), v, v[:, 1]].astype("<f4").tofile(f"{raw}/cloud-0000.bin")
        for q in tr[::120]:                              # (each stretch of the walk laid where it truly was, to an inch or two)
            i = min(len(true["T"]) - 1, int(np.searchsorted(true["T"], q[0]))); A = R @ true["M"][i]; th = math.atan2(A[0, 2] - A[2, 0], A[0, 0] + A[2, 2]); B = 1.012 * np.array([[math.cos(th), 0, math.sin(th)], [0, 1, 0], [-math.sin(th), 0, math.cos(th)]]); t = R @ true["C"][i] + SH - B @ true["cs"][i] + g.normal(0, .02, 3); W.append(dict(c=float(q[1]), t=float(q[0]), sd=.03, up=float(t[1]), M=dict(theta=th, tx=float(t[0]), ty=-float(t[2]), s=1.012)))
        json.dump(dict(by="the walks together", windows=W), open(f"{raw}/onref.json", "w")); walks.append((raw, f"{d}/walk-{w}-pp.npz"))
    # what stands there: 6 ft apart or more, in inches of the twin's plane
    at = []
    while len(at) < 46:
        u = g.uniform(-560, 560, 2)
        if u[1] < 470 and all(np.hypot(*(u - v)) > 84 for v in at):
            at.append(u)
    make = lambda k, u: cyl(g, g.uniform(3, 8), *u, 4., 0, 144) if k < 22 else shell(g, *u, 30, g.uniform(9, 13), 34) if k < 34 else cyl(g, 2.5, *u, 4.5, 0, 66) if k < 40 else twigs(g, *u, 20, 70, 250)  # noqa: E731
    Q = [make(k, u) for k, u in enumerate(at)]; wall = flat(g, -300, 540, 0., 360, 130.); X = np.concatenate(Q); up = lambda Z: np.c_[Z[:, 0] * IN, ground(Z[:, 0] * IN) + Z[:, 2] * IN, Z[:, 1] * IN]  # noqa: E731
    e = np.stack(np.meshgrid(np.arange(-60, 60), np.arange(-60, 60), indexing="ij"), -1).reshape(-1, 2); lawn = (np.repeat(e, 6, 0) + g.random((6 * len(e), 2))) * FT / IN; Y = np.r_[up(X), up(np.c_[lawn, np.zeros(len(lawn))]), up(wall)]; flag = np.repeat([0, 1, 2], [len(X), len(lawn), len(wall)]).astype(np.uint8); src = np.where(g.random(len(Y)) < .5, 1, 2).astype(np.uint8)
    np.savez(f"{d}/cloud.npz", P=Y.astype(np.float32), src=src, flag=flag, erased=np.zeros((0, 3), np.int32), pole=np.zeros((0, 4))); gy = TC.ground_lookup((e + .5) * FT, ground((e[:, 0] + .5) * FT)); np.savez(f"{d}/trunks.npz", **TC.trunk_seeds(up(X), gy))
    nu, nv = 30, 11; TC.write_clean(f"{d}/clean.npz", dict(g=dict(ix=e[:, 0], iz=e[:, 1], y=ground((e[:, 0] + .5) * FT), kind=np.zeros(len(e), int)), f=dict(centre=np.array([[-120 * IN, ground(-120 * IN) + 5.5 * FT, 540 * IN]]), normal=np.array([[0., 0, -1]]), along=np.array([[1., 0, 0]]), up=np.array([[0., 1, 0]]), half_l=np.array([15 * FT]), half_h=np.array([5.5 * FT]), nu=np.array([nu]), nv=np.array([nv]), mark=np.array([0])), c=dict(face=np.zeros(nu * nv, int), state=np.ones(nu * nv, np.uint8))), {})
    cell = .1; o = np.array([-18., -1.5, -18.]); dims = np.array([360, 60, 360]); hit = np.zeros(dims, np.uint8); i = np.floor((Y - o) / cell).astype(int); k = ((i >= 0) & (i < dims)).all(1); hit[tuple(i[k].T)] = 3; through = np.full(dims, 5, np.uint8); through[hit > 0] = 0
    for n in ("locked", "second"):
        np.savez_compressed(f"{d}/x-air-{n}.npz", origin=o, cell=np.float64(cell), through=through, hit=hit, unsaid=np.zeros(dims, np.uint8), said=json.dumps(dict(need=2)))
    M = np.eye(4); M[:3, :3] = np.array([[1., 0, 0], [0, 0, -1], [0, 1, 0]]) @ R; M[:3, 3] = SH[0], -SH[2], SH[1]; json.dump(dict(ok=True, M=M.ravel().tolist()), open(f"{d}/twin-map.json", "w"))
    K = dict(told=f"{d}/told.json", graph="gg", cloud=f"{d}/cloud.npz", seeds=f"{d}/trunks.npz", clean=f"{d}/clean.npz", air=[f"{d}/x-air-locked.npz", f"{d}/x-air-second.npz"], tie=f"{d}/twin-map.json", walks=walks); names = [sorted(named(r)) for r, _ in walks]

    def finds(pick):
        """14 finds, each 2 in or so off a thing of the lot: twelve shown by ten photos each, two by three"""
        F = []
        for j, k in enumerate(pick):
            p = np.r_[at[k][0] * IN, 0, at[k][1] * IN]; m = (R @ p + SH)[[0, 2]] * [1, -1] + g.normal(0, 2 * IN, 2); w = j % 2; F.append(dict(at=m, half_ft=.4, score=30., apart=None, shows=[[walks[w][0][-13:], f, 0, 0, 0, 0] for f in (names[w][5 + 3 * j:15 + 3 * j] if j < 12 else names[w][:3])]))
        json.dump(_clean(dict(tool="trunk_find", word="JUDGED", graph="gg", ids=[r[-13:] for r, _ in walks], finds=F, photos=dict(laid=400, unread=0, no_band=26), places=[dict(asked=[dict(at=F[0]["at"], held=12, moved=[(F[1]["at"], 9.), (F[2]["at"], 1.)])])])), open(K["told"], "w"))
    return K, np.array(at), finds


def selftest(n=1):
    global say
    t0 = time.time(); bad = []

    def ok(what, k):
        print(f"  {'ok  ' if k else 'BAD '} {what}", flush=True); bad.extend([] if k else [what])
    R = made_up(30, abs(n))
    for name, (bar, t, c) in R.items():
        ok(f"{name}: TRUNK {100 * t:.0f}%, a low column {100 * c:.0f}%" + ({"stem": " (85% wanted)", "fool": " (10% at most)"}.get(bar, " (it fools the teller: told, and in no bar)")), t >= .85 if bar == "stem" else t <= .10 if bar == "fool" else True)
    # each word of the table on a place made for it
    g = np.random.default_rng(4); air = lambda x, z, h: np.full(np.shape(x), True); none = np.zeros((0, 3)); stem = cyl(g, 5, 0, 0, 4); half = stem[stem[:, 2] < 70]; wall = flat(g, -40, 20, 0., 80)  # noqa: E731
    say_ = lambda P, W=none, **k: Twin(P, np.zeros(len(P), int), W, **k).word((3., -2.))["word"]; box = lambda x0, x1, n=300: np.c_[g.uniform(x0, x1, n), g.uniform(-8, 8, n), g.uniform(20, 66, n)]; rub = np.array([[2., 2, 25], [2, 2, 45], [2, 2, 55]])  # noqa: E731
    W = dict(trunk=say_(stem), by=say_(stem, wall), low=say_(half, air=lambda x, z, h: h > 71), topless=say_(half), topless_too=say_(half, air=lambda x, z, h: h > 85), wall=say_(none, flat(g, -40, 5, 0., 80)), scrap=say_(none, flat(g, -5, 5, 0., 10)), mass=say_(box(-8, 8)), few=say_(box(-8, 8, 30)), empty=say_(none, air=air), unseen=say_(none), rubbed=say_(none, air=air, rub=rub), rubbed_mass=say_(box(-8, 8), rub=rub),
             top_rubbed=say_(half, air=lambda x, z, h: h > 71, rub=np.array([[0., 0, 80]])), no_ground=say_(stem, ground=lambda u: False), pole=say_(stem, pole=[(0., 0., 24., 60.)]), one_layer=Twin(np.r_[stem, box(-14, 14, 4000)], np.repeat([1, 2], [len(stem), 4000]), none).word((3., -2.))["word"])
    ok(f"each word on a place made for it: {W}", list(W.values()) == [YES, BY, LOW_, TOPLESS, TOPLESS, WALL, UNSEEN, MASS, UNSEEN, EMPTY, UNSEEN, UNSEEN, UNSEEN, TOPLESS, UNSEEN, TOPLESS, YES])
    thin = cyl(g, 2.5, 0, 0, 6); hole = lambda x, z, h: np.min([np.hypot(x - a, z - b) for a in (-2, 0, 2) for b in (-2, 0, 2)], 0) > 2.5  # noqa: E731
    ok("the air alone does not call a place EMPTY where a 5 in stem stops the looks", not Twin(thin, np.zeros(len(thin), int), none, air=hole).nothing(np.zeros(2)) and Twin(none, np.zeros(0, int), none, air=air).nothing(np.zeros(2)))
    # the words of the rule
    f = lambda t=0, low=0, w=0, m=0, e=0, by=0, un=0: [YES] * t + [LOW_] * low + [WALL] * w + [MASS] * m + [EMPTY] * e + [BY] * by + [UNSEEN] * un; Q = [(f(8, 2, un=4), f(4, un=60)), (f(8, 2, un=4), f(20, un=44)), (f(5, 1, e=2, un=6), f(1, un=60)), (f(3, 3, e=3, un=5), f(4, e=50)), (f(3, 5, un=6), f(4, e=50)), (f(3, 1, m=5, un=5), f(4, e=50)), (f(1, 5, un=8), f(4, e=50)), (f(6, 2, w=2, un=4), f(0, un=60)), (f(5, 5, un=0), f(0, un=60))]; V = [rule(*q) for q in Q]  # noqa: E731
    ok(f"the words: {[v[0] for v in V]}", [v[0] for v in V] == ["WORTH IT", "BETWEEN", "BETWEEN", "CLOSE IT", "CLOSE IT", "BETWEEN", "NOT TOLD", "WORTH IT", "BETWEEN"] and ["POSTS" in v[1] for v in V] == [False] * 4 + [True] + [False] * 3 + [True])
    a, b = bars(6, 8); ok(f"6 of 8 is {100 * a:.0f} to {100 * b:.0f}%", round(100 * a) == 41 and round(100 * b) == 93)
    for w_, gr in (([(PROOF, "x")], "g"), ([("1", "x")], "ln1")):
        try:
            refuse([x for q in w_ for x in q], gr); ok("the proof walk or its graph is refused", False)
        except SystemExit:
            ok("the proof walk or its graph is refused", True)
    print(f"  {time.time() - t0:.0f} s"); real = say
    with tempfile.TemporaryDirectory() as d:
        K, at, finds = _lot(f"{d}/lot"); print(f"  a made-up lot in files: {time.time() - t0:.0f} s", flush=True)
        for kind, want, pick in (("trunks", "WORTH IT", [*range(10), 24, 25, 36, 42]), ("no trunks", "CLOSE IT", [0, 1, 22, 23, 24, 25, 26, 27, 28, 34, 35, 36, 40, 41])):
            finds(pick); L = []; say = lambda s: (L.append(s), real("    " + s) if n < 0 or kind == "trunks" else None)  # noqa: E731
            r = run(f"{d}/o.json", **K, n=abs(n), n_made=20); D = json.load(open(f"{d}/o.json")); say = real; ok(f"a lot from its files, {kind} at most finds: {r['word']}: {r['why']}", r["word"] == want and D["word"] == want)
            if "finds" not in D:
                continue
            u = np.array([f["place"] for f in D["finds"]]) / IN; e = np.hypot(*(u - at[pick]).T); ok(f"the finds stand in the twin where they were made to: {cut(e, 1)} in off (20/50/80%), {sum(f['placed'] for f in D['finds'])} of {len(e)} by their photos", np.median(e) < 5 and sum(f["placed"] for f in D["finds"]) == 12)
            tr = np.array([t["at"] for t in D["trunks"]]) / IN; t = cKDTree(at[:22]).query(tr)[0]; ok(f"the twin's own trunks near the photos: {len(tr)}, {(t < 6).sum()} of them on one of the 22 that stand there", len(tr) >= 14 and (t < 6).mean() >= .9)
            txt = " ".join(L); ok("the log holds no photo's name and no walk", "key-" not in txt and "17000000" not in txt and "nan" not in txt)
            if kind == "trunks":
                J = json.load(open(K["told"])); J["graph"] = "other"; json.dump(J, open(f"{d}/t2.json", "w")); c = dict(np.load(K["cloud"])); np.savez(f"{d}/c2.npz", **dict(c, P=c["P"] + (g.normal(0, 3.5 * IN, c["P"].shape) * (c["flag"] == 0)[:, None]).astype(np.float32))); V = []; say = V.append
                x = [run(f"{d}/o2.json", **dict(K, **k), n=abs(n), n_made=20) for k in (dict(told=f"{d}/t2.json"), dict(told=f"{d}/none.json"), dict(cloud=f"{d}/c2.npz"))]; say = real
                ok(f"VOID: the finds of another graph; a file wanting; a cloud smeared by 3.5 in, and there no find is read: {[z['why'][:60] for z in x]}", all(z["word"] == "VOID" for z in x) and "another graph" in x[0]["why"] and "wanting" in x[1]["why"] and "TELLER" in x[2]["why"] and "finds" not in x[2])
            print(f"  {time.time() - t0:.0f} s", flush=True)
    if bad:
        print("trunk_twin: " + "; ".join(bad)); return 1
    print(f"trunk_twin: ok ({time.time() - t0:.0f} s)"); return 0


def main(a):
    if a[:1] == ["--selftest"]:
        return selftest(int(a[a.index("--jobs") + 1]) if "--jobs" in a else 1)
    p = argparse.ArgumentParser(prog="trunk_twin.py", description="see the head of this file"); r = p.add_subparsers(dest="do", required=True).add_parser("run"); r.add_argument("out")
    for k in ("told", "graph", "cloud", "seeds", "clean", "tie"):
        r.add_argument("--" + k, required=True)
    r.add_argument("--air", nargs="+", required=True); r.add_argument("--walk", nargs=2, action="append", required=True); r.add_argument("--jobs", type=int, default=os.cpu_count() or 1); o = p.parse_args(a)
    run(o.out, o.told, o.graph, o.cloud, o.seeds, o.clean, o.air, o.tie, o.walk, o.jobs)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]) or 0)
