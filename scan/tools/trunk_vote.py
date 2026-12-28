"""
UPRIGHT STRIPES OF PHOTOS, AND THE PLACES WHERE THEY MEET (core session, 2026-12-28; docs/TWIN-TUNING.md 6.86 (2), steps 2 to 5): the finder of trunk_stripes.py, which has the walks, the names, the rule and the self-test. Nothing here says what is judged.

A photo here is a dict: c its place, ft on the map; r rows, the camera's right, down and forward there; spell, its number; and im (grey, 640 tall) with L its lens in those pixels, or file, lens and wh to read it from.

  read_one   one photo: a band about the horizon turned upright, its EDGES, its STRIPES
  look       all the finding there is: with every walk and with each left out, the nulls the same way
  seek       places where stripes of one thickness meet, strongest first, each stripe spoken for once
  Asker      a walk asked of a place it had no part in finding
No depth, no lidar and no twin is read here; a photo's names are only carried along.
"""
import heapq
import math

import cv2
import numpy as np
from numba import njit
from scipy.ndimage import gaussian_filter1d, maximum_filter
import eaves as EV
import edges as ED
import trunk_probe as T

FT, IN, D2R, wrap = T.FT, 12., math.pi / 180, T.wrap
SPELL, GAP = 12, 5.                                      # step 1: photos a spell; s
DA, AZ = .1 * D2R, np.arange(-230, 231) * .1 * D2R       # step 2: a column a tenth of a degree
ROW = .0035; SL, MID, FOLLOW, STEEP = -.21 + (np.arange(96) + .5) * ROW, slice(50, 70), .8, .3      # its rows, rise by run from the middle line; the rows that must be in the picture
AHEAD, ASIDE, CELL = (5., 30.), .5, 2.                   # the ground ahead: ft; ft aside for each ft ahead; one height a 2 ft square and walk
ROWS, TILT, MOST = 8, np.arange(-.24, .241, .03), 24     # step 3
WIDE = (.35 * D2R, 16 * D2R)                             # step 4
FAR, TOLD, NEAR = 45., 20., 2.                           # step 5: ft
RB = np.exp(np.arange(math.log(1.3 / IN), math.log(14 / IN), .2)); LB = np.log(RB)      # half the thicknesses, ft
TB, TI, SLIDE, STEP, FLOOR, LOW, CAP = .3 * D2R, 2 / IN, .75, .3, -2.5, 8., 400
ROOM = 3e9                                               # bytes of maps held at once
AXIS, LEAST, BARS = 5., 4, (15, 20, 25, 30, 35, 40, 50, 60, 80, 100)
NULLS, DRAWS = ("turned", "dealt"), 5                    # DRAWS: how many times each null is drawn; its count is their mean (five, set before any real photo was read: 6.86 (9))
_G = {}                                                  # what the processes share: ground, kinds, S the spells and what each gives by chance, M their maps, lat the lattice


def many(f, jobs, n):
    """f of each job, in order; by n processes that have what this one has"""
    if n <= 1 or len(jobs) < 2:
        return [f(j) for j in jobs]
    import multiprocessing as mp
    with mp.get_context("fork").Pool(min(n, len(jobs))) as p:
        return p.map(f, jobs, chunksize=max(1, len(jobs) // (8 * n)))


def ground_cells(E):
    """Each walk's own ground (x, y, z ft; None: it has none) -> one middle height a 2 ft square and walk: (x, y, z, walk)"""
    out = [np.zeros((0, 4))]
    for w, e in enumerate(E):
        if e is not None and len(e):
            u, j, n = np.unique(np.floor(e[:, :2] / CELL).astype(int), axis=0, return_inverse=True, return_counts=True); j = j.ravel(); o = np.lexsort((e[:, 2], j)); s = np.r_[0, np.cumsum(n)]; q = (n >= 3).nonzero()[0]; out.append(np.c_[(u[q] + .5) * CELL, e[o[s[q] + n[q] // 2], 2], np.full(len(q), w)])
    return np.concatenate(out)


def slope_of(c, m, G):
    """How the ground rises the way a photo at c looks (bearing m): a plane through what the walks have 5 to 30 ft ahead, each walk's heights by themselves -> rise by run; None: too little of it"""
    v = G[:, :2] - c[:2]; a = v @ [math.sin(m), math.cos(m)]; b = v @ [math.cos(m), -math.sin(m)]; k = np.flatnonzero((a > AHEAD[0]) & (a < AHEAD[1]) & (np.abs(b) < ASIDE * a)); X = np.c_[a[k], b[k], G[k, 2]]; w = G[k, 3].astype(int); x = None
    for _ in range(3):
        if len(X) < 15:
            return None
        n = np.maximum(np.bincount(w), 1); Y = X - np.stack([np.bincount(w, X[:, j]) / n for j in range(3)], 1)[w]
        if Y[:, 0].std() < 4:
            return None
        x = np.linalg.solve(Y[:, :2].T @ Y[:, :2] + np.diag([1., 100.]), Y[:, :2].T @ Y[:, 2]); e = np.abs(Y[:, 2] - Y[:, :2] @ x); q = e <= max(.5, 4 * np.median(e)); X, w = X[q], w[q]
    return float(x[0])


def foot_of(u, G):
    """The walks' own ground at a place, ft; None: none within 8 ft"""
    d = np.hypot(*(G[:, :2] - u).T); return next((float(np.median(G[d < r, 2])) for r in (3., 8.) if (d < r).any()), None)


# ---------------------------------------------------------------- steps 2 to 4: one photo

def onto(p, X):
    """Places (.., 3) ft on the map -> px of the photo as it is read, by the lens' bend; nan behind it"""
    q = (X - p["c"]) @ p["r"].T; z = np.where(q[..., 2:] > .1, q[..., 2:], np.nan); u = q[..., :2] / z; return u * (1 + ED.LENS["bend"][1] * np.minimum((u * u).sum(-1, keepdims=True), 4)) * p["L"][:2] + p["L"][2:]


def band(im, p, k):
    """The photo turned upright: rows of one slope about the middle line k, columns of one bearing from its own middle -> that, which of it is in the picture"""
    a = AZ + p["m"]; n = len(AZ); X = np.stack([np.broadcast_to(np.sin(a), (len(SL), n)), np.broadcast_to(np.cos(a), (len(SL), n)), np.broadcast_to((SL + k)[:, None], (len(SL), n))], -1); q = onto(p, X + p["c"]); h, w = im.shape; ok = (q > 1).all(-1) & (q[..., 0] < w - 1) & (q[..., 1] < h - 1); q = np.where(ok[..., None], q, 0).astype(np.float32) - np.float32(.5)
    return cv2.remap(im, q[..., 0], q[..., 1], cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE).astype(np.float32), ok


def edges_of(S, ok):
    """-> [(bearing from the middle, lean, how strongly, share of its height)], the 24 strongest"""
    g = gaussian_filter1d(np.log(S + 12), 1.3, axis=1, order=1); g[~ok] = 0; g[:, :-1][~ok[:, 1:]] = 0; g[:, 1:][~ok[:, :-1]] = 0; n, nb = len(AZ), len(SL) // ROWS; x = np.arange(n, dtype=np.float32); my = np.repeat(np.arange(len(SL), dtype=np.float32)[:, None], n, 1); o_ = ok.astype(np.float32); B = []
    for t in TILT:
        mx = (x[None] + t * SL[:, None] / DA).astype(np.float32); q, o = cv2.remap(g, mx, my, cv2.INTER_LINEAR), cv2.remap(o_, mx, my, cv2.INTER_LINEAR); B.append((np.abs(q.reshape(nb, ROWS, n).sum(1)) / np.maximum(o.reshape(nb, ROWS, n).sum(1), 1), o.reshape(nb, ROWS, n).mean(1) > .7))
    b, h = (np.stack(v) for v in zip(*B)); mid = (np.median(b[h]) if h.any() else 1.) + 1e-6; c = h.sum(1); E = np.where(c >= 6, (np.minimum(b / mid, 6) * h).sum(1) / np.maximum(c, 1), 0); Q = np.where(c >= 6, ((b > 2 * mid) & h).sum(1) / np.maximum(c, 1), 0)
    k, i = np.nonzero((E == maximum_filter(E, (5, 5))) & (E > 2.6) & (Q >= .5)); o = np.argsort(-E[k, i])[:MOST]; return np.stack([AZ[i[o]], TILT[k[o]], E[k[o], i[o]], Q[k[o], i[o]]], 1).reshape(-1, 4)


def stripes_of(e):
    """Pairs of edges of one lean with none stronger between them -> [(bearing, width, lean, strength)]"""
    e = e[np.argsort(e[:, 0])]; out = []
    for i in range(len(e)):
        top = 0.
        for j in range(i + 1, len(e)):
            w, lo = e[j, 0] - e[i, 0], min(e[i, 2], e[j, 2])
            if w > WIDE[1]:
                break
            if w >= WIDE[0] and abs(e[i, 1] - e[j, 1]) <= .061 and top <= 1.15 * lo:
                out.append(((e[i, 0] + e[j, 0]) / 2, w, (e[i, 1] + e[j, 1]) / 2, lo))
            top = max(top, e[j, 2])
            if top > 1.6 * e[i, 2]:
                break
    return np.array(out, float).reshape(-1, 4)


def read_one(p):
    """A photo with what is asked of it -> it, without its picture; None: its picture cannot be read. m its bearing, k its band's middle line, to a row (else the last figure of a ground's height would turn stripes on and off; bare: no ground ahead), s stripes, span the bearings it was asked over (none: it does not hold the band)"""
    im = p.get("im"); p = {k: v for k, v in p.items() if k not in ("im", "jpg")}
    if im is None:
        got = ED.small((p["file"], False)); im = None if got is None else got[0]
        if im is None or abs(math.log(im.shape[1] / im.shape[0] * p["wh"][1] / p["wh"][0])) > .05:
            return None
        p["L"] = np.asarray(p["lens"]) * np.tile([im.shape[1], im.shape[0]] / p["wh"], 2)
        if _G.get("kinds"):
            p["lab"] = EV.names_in(p["file"].rsplit(".", 1)[0], _G["kinds"], {k: i + 1 for i, k in enumerate(_G["kinds"])}, None)
    p["m"] = math.atan2(p["r"][2, 0], p["r"][2, 1]); k = slope_of(p["c"], p["m"], _G["ground"]); p.update(bare=k is None, k=round(FOLLOW * float(np.clip(k or 0., -STEEP, STEEP)) / ROW) * ROW, size=im.shape[::-1])
    S, ok = band(im, p, p["k"]); f = AZ[ok[MID].mean(0) > .9]; e = edges_of(S, ok) if len(f) else np.zeros((0, 4)); p.update(s=stripes_of(e), edges=len(e), span=(f[0], f[-1]) if len(f) else None); return p


# ---------------------------------------------------------------- step 5: the vote

@njit(cache=False)
def score(x, y, cx, cy, m, lo, hi, SS, SP, used, RB, FAR, TB, TI, WLO, WHI, sc, ph):
    """How much likelier than chance something so thick stands at (x, y), a thickness each: every photo of a spell that holds the place speaks, by whether it has a stripe there, against how often its own stripes would give one at any bearing.
    used: stripes spoken for. -> how many photos hold it"""
    K = len(RB); sc[:] = 0; ph[:] = 0; held = 0
    for p in range(len(cx)):
        dx, dy = x - cx[p], y - cy[p]; d = math.hypot(dx, dy)
        if d > FAR or d < 2.:
            continue
        b = (math.atan2(dx, dy) - m[p] + math.pi) % (2 * math.pi) - math.pi
        if b < lo[p] + .02 or b > hi[p] - .02:
            continue
        held += 1; tol = TB + TI / d; Pd = min(.7, max(.2, .7 - .018 * (d - 12)))
        for k in range(K):
            w = 2 * RB[k] / d
            if w < WLO or w > WHI:
                continue
            g = .16 + .002 * d / RB[k]; a, c = w * math.exp(-g), w * math.exp(g); n = 0; hit = False
            for s in range(SP[p], SP[p + 1]):
                if a < SS[s, 1] < c:
                    n += 1; hit = hit or (not used[s] and abs(SS[s, 0] - b) < tol)
            p0 = max(min(.75, 1 - math.exp(-n * 2 * tol / (hi[p] - lo[p]))), .02)
            if hit:
                sc[k] += math.log((Pd + (1 - Pd) * p0) / p0); ph[k] += 1
            else:
                sc[k] += math.log(1 - Pd)
    return held


@njit(cache=False)
def _maps(x0, y0, step, cx, cy, m, lo, hi, SS, SP, used, RB, FAR, TB, TI, WLO, WHI, out, held):
    ph = np.zeros(len(RB))
    for i in range(out.shape[0]):
        for j in range(out.shape[1]):
            held[i, j] = score(x0 + i * step, y0 + j * step, cx, cy, m, lo, hi, SS, SP, used, RB, FAR, TB, TI, WLO, WHI, out[i, j], ph)


@njit(cache=False)
def _best(x, y, slide, st, cx, cy, m, lo, hi, SS, SP, used, RB, FAR, TB, TI, WLO, WHI, res):
    """A spell's best within the slide of a place, for each thickness or one either way -> res (thicknesses, 6): score, x, y, photos with its stripe, photos that hold it, which thickness"""
    K = len(RB); sc = np.zeros(K); ph = np.zeros(K); res[:, 0] = -99; res[:, 4] = 0; n = int(slide / st + .01)
    for i in range(-n, n + 1):
        for j in range(-n, n + 1):
            if i * i + j * j > (n + .3) ** 2:
                continue
            h = score(x + i * st, y + j * st, cx, cy, m, lo, hi, SS, SP, used, RB, FAR, TB, TI, WLO, WHI, sc, ph)
            if h == 0:
                continue
            for q in range(K):
                v = sc[q] - .02 * (i * i + j * j) ** .5
                for k in range(max(0, q - 1), min(K, q + 2)):
                    if v > res[k, 0]:
                        res[k, 0] = v; res[k, 1] = x + i * st; res[k, 2] = y + j * st; res[k, 3] = ph[q]; res[k, 4] = h; res[k, 5] = q


class Spell:
    """A spell's photos that hold the band, for the arithmetic; walk: which, and of it which photos"""
    def __init__(s, P, walk):
        s.P, s.walk = P, walk; C = np.array([p["c"] for p in P]); s.C = C[:, :2]; s.SP = np.r_[0, np.cumsum([len(p["s"]) for p in P])].astype(np.int64); SS = np.concatenate([p["s"] for p in P]).reshape(-1, 4)
        s.lo, s.hi = s.C.min(0) - FAR, s.C.max(0) + FAR; s.arg = (C[:, 0].copy(), C[:, 1].copy(), np.array([p["m"] for p in P]), np.array([p["span"][0] for p in P]), np.array([p["span"][1] for p in P]), SS, s.SP); s.SS = SS; s.free = np.zeros(len(SS), bool)

    def best(s, x, y, res, slide=SLIDE, st=STEP / 2, used=None):
        _best(float(x), float(y), float(slide), float(st), *s.arg, s.free if used is None else used, RB, FAR, TB, TI, *WIDE, res); return res

    def near(s, u):
        return s.lo[0] < u[0] < s.hi[0] and s.lo[1] < u[1] < s.hi[1]


def grouped(P, walk):
    by = {}
    for p in P:
        by.setdefault(p["spell"], []).append(p)
    return [Spell(q, walk) for q in ([p for p in g if p["span"]] for g in by.values()) if len(q) > 1]


def null(P, how, g):
    """A walk's photos with their stripes put wrong: TURNED, each photo by itself; DEALT, each given the stripes of another of its spell; SPELL, each spell as one piece about its own middle (told beside, no part of the bar)"""
    by, out = {}, []
    for p in P:
        by.setdefault(p["spell"], []).append(p)
    for L in by.values():
        n = len(L); z = g.uniform(20, 60) * g.choice([-1, 1]) * D2R; c0 = np.mean([p["c"][:2] for p in L], 0); R = np.array([[math.cos(z), math.sin(z)], [-math.sin(z), math.cos(z)]]); j = np.roll(np.arange(n), int(g.integers(2, max(3, n - 2))) if n > 2 else 1)
        for i, p in enumerate(L):
            out.append(dict(p, m=p["m"] + g.uniform(6, 14) * g.choice([-1, 1]) * D2R) if how == "turned" else dict(p, s=L[j[i]]["s"], span=L[j[i]]["span"]) if how == "dealt" else dict(p, m=p["m"] + z, c=np.r_[R @ (p["c"][:2] - c0) + c0, p["c"][2]]))
    return out


def thrown(j):
    """What a spell gives by chance: its best within the slide at 100 places within 32 ft of its photos -> by how many of its photos hold the place, the sum and how many places"""
    s, seed, slide = j; g = np.random.default_rng(seed); c = np.zeros((SPELL + 1, 2)); res = np.zeros((len(RB), 6))
    for _ in range(100):
        k = int(g.integers(len(RB))); u = s.C[g.integers(len(s.C))] + g.uniform(-32, 32, 2); s.best(*u, res, slide); h = int(res[k, 4]); c[h] += (max(res[k, 0], FLOOR), 1) if h else 0
    return c


def chance(S, n=1, slide=SLIDE):
    """Of each spell of the lot, drawn to the lot's own mean as by 20 places more"""
    U = np.array(many(thrown, [(s, i, slide) for i, s in enumerate(S)], n)).reshape(-1, SPELL + 1, 2); A = U.sum(0); mean = A[:, 0] / np.maximum(A[:, 1], 1); return [(c[:, 0] + 20 * mean) / (c[:, 1] + 20) for c in U]


def laid_map(j):
    """One walk's spells summed over the lattice, each place's best within the slide less what the spell gives by chance"""
    S, E = _G["S"][j]; at, shape = _G["lat"]; M = np.zeros((*shape, len(RB)), np.float32); n = int(round(SLIDE / STEP)); f = np.hypot(*np.mgrid[-n:n + 1, -n:n + 1]) <= n + .3
    for s, e in zip(S, E):
        i, k = (np.clip(((v - at) / STEP).astype(int) + a, 0, shape) for v, a in ((s.lo, 0), (s.hi, 1))); o = np.zeros((*(k - i), len(RB))); h = np.zeros(o.shape[:2], np.int64); _maps(*(at + i * STEP), STEP, *s.arg, s.free, RB, FAR, TB, TI, *WIDE, o, h); on = h > 0; ee = e[h]
        for q in range(len(RB)):
            M[i[0]:k[0], i[1]:k[1], q] += np.where(on, np.maximum(maximum_filter(o[:, :, q], footprint=f), FLOOR) - ee, 0)
    return M


def sure(I):
    """The bearings' own say -> how well the place is known in its poorest direction, in"""
    return 12 / math.sqrt(max(np.linalg.eigvalsh(I)[0], 1e-6))


def seek(j):
    """The places of a set of walks, strongest first, all out to 45 ft -> [dict(at, r, score, photos, held, spells, walks, axis in, hits: (spell, x, y, score), use: (spell, photo, stripe))], and which place each stripe is spoken for by (by spell). No spell goes back with it: each has its photos and their names, some 40 MB a vote at a real size"""
    how, walks = j; S, E, wh = [], [], []
    for w in walks:
        a, b = _G["S"][how, w]; S += a; E += b; wh += [w] * len(a)
    claim = [np.full(len(s.SS), -1) for s in S]; used = [np.zeros(len(s.SS), bool) for s in S]; F = []
    if not S:
        return F, claim
    M = sum(_G["M"][how, w] for w in walks); at = _G["lat"][0]; top = M.max(2); pk = np.argwhere((top == maximum_filter(top, 3)) & (top > LOW - 3)); heap = [(-float(top[a, b]), at[0] + a * STEP, at[1] + b * STEP, int(M[a, b].argmax())) for a, b in pk]; heapq.heapify(heap); res = np.zeros((len(RB), 6))
    while heap and len(F) < CAP:
        v0, x, y, k = heapq.heappop(heap); tot = 0.; ph = cd = 0; hit = []
        for q, s in enumerate(S):
            if s.near((x, y)):
                v = s.best(x, y, res, used=used[q])[k]
                if v[4] > 0:
                    tot += max(v[0], FLOOR) - E[q][int(v[4])]; ph += int(v[3]); cd += int(v[4])
                    if v[0] > 0:
                        hit.append((q, *(float(z) for z in v)))
        if tot < LOW or ph < LEAST or not hit:
            continue
        if tot < -v0 - .3 and heap and tot < -heap[0][0]:
            heapq.heappush(heap, (-tot, x, y, k)); continue
        use, wd, I = [], [], np.zeros((2, 2))
        for q, sc, x1, y1, _, _, k1 in hit:              # whose stripes: each photo its nearest, and what overlaps it
            s = S[q]
            for p in range(len(s.P)):
                dx, dy = x1 - s.C[p, 0], y1 - s.C[p, 1]; d = math.hypot(dx, dy); i = np.arange(s.SP[p], s.SP[p + 1])
                if d > FAR or not len(i):
                    continue
                az = math.atan2(dx, dy); b = wrap(az - s.P[p]["m"]); g = (np.abs(s.SS[i, 0] - b) < TB + TI / d) & (np.abs(np.log(s.SS[i, 1] * d / 2) - LB[int(k1)]) < .3) & ~used[q][i]
                if g.any():
                    z = i[g][np.abs(s.SS[i[g], 0] - b).argmin()]; use.append((q, p, int(z))); wd.append(s.SS[z, 1] * d / 2); v = np.array([math.cos(az), -math.sin(az)]) / ((TB + TI / d) * d); I += np.outer(v, v)
        for q, p, z in use:
            s, i = S[q], np.arange(S[q].SP[p], S[q].SP[p + 1]); a, b = s.SS[i, 0], s.SS[i, 1]; o = np.minimum(a + b / 2, a[z - i[0]] + b[z - i[0]] / 2) - np.maximum(a - b / 2, a[z - i[0]] - b[z - i[0]] / 2); g = i[o > .15 * np.minimum(b, b[z - i[0]])]; claim[q][g[~used[q][g]]] = len(F); used[q][g] = True
        H = np.array([h[1:4] for h in hit]); F.append(dict(at=np.average(H[:, 1:], axis=0, weights=H[:, 0] + .1), r=float(np.median(wd)) if wd else float(RB[k]), score=float(tot), photos=ph, held=cd, spells=len(hit), walks=len({wh[h[0]] for h in hit}), axis=sure(I), hits=[(h[0], h[2], h[3], h[1]) for h in hit], use=use))
    return F, claim


def told(F, C):
    """Of the places found, those within 20 ft of a photo: that cross, that lie along the walk"""
    F = [f for f in F if np.hypot(*(C - f["at"]).T).min() < TOLD]; return [f for f in F if f["axis"] <= AXIS], [f for f in F if f["axis"] > AXIS]


def over(L, t):
    return sum(f["score"] >= t for f in L)


def by_chance(N, t):
    """How many finds each null gives at a score, the mean of its draws. N: NULLS by DRAWS lists of finds"""
    return [sum(over(L, t) for L in d) / len(d) for d in N]


def bar_of(F, N):
    """The lowest score with 4 finds or more of which the larger of the nulls gives a tenth at most; None: no such"""
    return next((t for t in BARS if over(F, t) >= 4 and max(by_chance(N, t)) <= .1 * over(F, t)), None)


class Asker:
    """Places asked of spells: the best each gives within the leeway, less its own chance at that leeway. used: which stripes are spoken for, by spell"""
    def __init__(s, S, E, slide=SLIDE):
        s.S, s.E, s.slide, s.res = S, E, slide, np.zeros((len(RB), 6))

    def ask(s, u, r=None, used=None):
        """r: half its thickness, none: any -> score, photos that hold it, how sure it would be were each to show it (in), photos with its stripe, half thickness"""
        A, I = np.zeros((len(RB), 3)), np.zeros((2, 2))
        for q, (S, e) in enumerate(zip(s.S, s.E)):
            v = u - S.C; d = np.hypot(*v.T)
            if d.min() > FAR:
                continue
            z = S.best(*u, s.res, s.slide, used=None if used is None else used[q]); h = z[:, 4].astype(int); A += np.c_[np.where(h > 0, np.maximum(z[:, 0], FLOOR) - e[h], 0), h, np.where(h > 0, z[:, 3], 0)]
            if h.any():
                a = np.arctan2(v[:, 0], v[:, 1]); b = wrap(a - S.arg[2]); g = (b > S.arg[3] + .02) & (b < S.arg[4] - .02) & (d < FAR) & (d > NEAR); y = np.stack([np.cos(a[g]), -np.sin(a[g])], 1) / ((TB + TI / d[g]) * d[g])[:, None]; I += y.T @ y
        k = int(A[:, 0].argmax()) if r is None else int(np.abs(LB - math.log(r)).argmin()); return float(A[k, 0]), int(A[k, 1]), sure(I), int(A[k, 2]), float(RB[k])


def spells_in(how, walks):
    """-> the spells of these walks and what each gives by chance, in the order seek has them"""
    return [s for w in walks for s in _G["S"][how, w][0]], [e for w in walks for e in _G["S"][how, w][1]]


def warm():
    """The arithmetic made ready once, before the processes part: each would make it for itself"""
    s = Spell([dict(c=np.zeros(3), m=0., span=(-.3, .3), s=np.zeros((1, 4)))] * 2, 0); s.best(9., 9., np.zeros((len(RB), 6))); _maps(0., 0., STEP, *s.arg, s.free, RB, FAR, TB, TI, *WIDE, np.zeros((1, 1, len(RB))), np.zeros((1, 1), np.int64))


def look(R, G, n):
    """All the finding there is: with all walks and with each left out, the nulls the same way. R: walks with P read; G: ground_cells. -> dict((how, walks): what seek has)"""
    warm(); every = tuple(range(len(R))); _G.update(S={}, M={}, ground=G); wrong = [(h, d) for h in NULLS for d in range(DRAWS)]
    for how in ("true", *wrong, "spell"):
        k, d = how if how in wrong else (how, 0); a = ("true", *NULLS, "spell").index(k); S = [grouped(r["P"] if k == "true" else null(r["P"], k, np.random.default_rng((7, a, w, d) if d else (7, a, w))), w) for w, r in enumerate(R)]; E = chance([s for L in S for s in L], n); k = np.cumsum([0] + [len(L) for L in S]); _G["S"].update({(how, w): (S[w], E[k[w]:k[w + 1]]) for w in every})
    C = np.concatenate([p["c"][None, :2] for r in R for p in r["P"]]); lo, hi = C.min(0) - FAR, C.max(0) + FAR; _G["lat"] = lo, np.ceil((hi - lo) / STEP).astype(int) + 1; hows, out = ("true", *wrong, "spell"), {}; some = max(1, int(ROOM // (4. * _G["lat"][1].prod() * len(RB) * len(R))))
    for i in range(0, len(hows), some):                  # (as many of them at once as there is room for: a wide lot's maps are big)
        part = hows[i:i + some]; keys = [(h, w) for h in part for w in every]; _G["M"] = {}; _G["M"] = dict(zip(keys, many(laid_map, keys, n))); sets = [(h, every) for h in part] + [(h, tuple(w for w in every if w != o)) for o in every for h in part if h != "spell"]; out.update(zip(sets, many(seek, sets, n)))
    _G["M"] = {}; return out
