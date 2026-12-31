#!/usr/bin/env python3
"""
THE GROUND UNDER A WALK'S OWN POINTS (core session, 2026-12-31; docs/TWIN-TUNING.md 6.108). surfaces.py tells every point's height over the ground from one number a 1 m square: a staircase on a slope, and for a far point the running average of what the phone last aimed at. Here the same ground as ONE SMOOTH SHEET A WALK, made of
that walk's own near points alone: no other walk, no lidar, no twin, and the ground written beside each point is not read. Bench only: study words of surfaces.py, OFF.

  ground-why           a print: the four grounds of every walk and what its near looks and the other walks say of each, and their grids in square-tops.npz (gwhy_*). The map is the same.
  ground-under=sheet   the change. ground-under=own: today's square metre, from points with a floor of their own only. ground-under=half: the null, today's with the grid shifted half a metre both ways.
  ground-under=at13    A DRAW (6.109): today's rule whole, its metre grid moved by 1/8 and 3/8 of a metre (two figures, 0 to 7). at00 is today's map to the byte. The 3D file's heights are made as today's too, without the lift() that the three words above have.
Turned back by TUNE_OLD `groundunder` and `groundwhy`, as every study word.

  sheet_of(P, thing)   P (n, 3): a walk's near points, x, y up, z, m in its own frame; thing: which of them the phone names a thing -> Sheet: .at(x, z), .grid() (x0, z0, cell, G[z, x])
  walk(...), lift(...), keep(...), end(...), dump(...): what surfaces.py calls. The judges are own_ground_judge.py's.
  python -I scan/tools/own_ground.py --selftest     half a minute
IT IS NO SECOND WAY OF FIXING OR FUSING A WALK'S GROUND (public/lib/walk-ground.js is that home): it says how high a walk's own cell stands over that same walk's ground, in that walk's frame, and hands no ground on.
"""
import os
import re
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402
from numpy.lib.stride_tricks import sliding_window_view as windows  # noqa: E402
from scipy import ndimage  # noqa: E402
from scipy.spatial import cKDTree  # noqa: E402

TAG = "built things for the fused model"                           # (tune-make.sh lets lines with these words through)
# frozen in 6.108 (2) and (5), chosen on made-up yards before any run on a lot
NEAR_M, UNDER_CAM = 6.5, .4                                        # m: how far the camera may be from a point that tells the ground, and how far under the camera it lies at the least
C, BIN, SHARE, LEAST, BAND = .25, .05, .7, 4, .1                   # m a square; m a slice of height; how thick its points lie at its ground, of their thickest; points a square; m either way that are its ground
WIDE, UP = 5, .2                                                   # squares each way (9 ft across) and m: what stands so high over the ground on every side is no ground
R, ROUND, GIVE, PAY, SHORT, OFF, SLACK, TAU = 3, 5, .04, .03, .004, 1.5, .03, .012      # squares each way of a tilted plane (1.75 m); rounds of letting go of what lies off it, and how far off, m; what a plane pays for squares it has not, for lying to one side, for missing the square's own height; how near the best a plane must fit to be averaged in, m
LEAN_WIDE, LEAN_MOST, CARRY = 8, .35, 3.                           # squares each way whose leans are asked where nothing was told; the most lean, rise over run; m it is carried
PAD = 12                                                           # squares of room round what was told: 3 m
FEW = 200                                                          # near points a walk must have, or it is read as today
THINGS = (2, 3, 7, 8, 9, 10)                                       # the phone's own names for what stands: building, tree, structure, object, vehicle, person (its label is kept one higher)
ARMS = ("today", "half", "own", "sheet")
WHY, UNDER, KEPT = "ground-why", ("own", "half", "sheet"), []      # KEPT: (ground-why) each walk's four grounds and what they are asked with


def low_dense(P):
    """The ground of each square: the LOWEST height at which its points lie SHARE as thick as at their thickest (a wall's face is thick all the way up: its foot is taken; a lawn's few points under it are thin), then the middle of those within BAND of it. -> the squares (k, 2), their heights, each point's square (-1 none), whether it lies at that height"""
    q = np.floor(P[:, [0, 2]] / C).astype(np.int64); lo = q.min(0); w = q[:, 1].max() - lo[1] + 1; u, inv = np.unique((q[:, 0] - lo[0]) * w + q[:, 1] - lo[1], return_inverse=True); inv = inv.ravel(); y = P[:, 1]; b = np.floor(y / BIN).astype(np.int64); b0 = b.min() - 2; nb = int(b.max() - b0) + 3; at = np.zeros(len(u), np.int64); o = np.argsort(inv, kind="stable"); st = np.r_[np.searchsorted(inv[o], np.arange(0, len(u), 4096)), len(o)]
    for i, (s, e) in enumerate(zip(st[:-1], st[1:])):      # (some thousands of squares at a time: a long walk down a hill has many slices)
        n = min(4096, len(u) - 4096 * i); j = o[s:e]; H = np.bincount((inv[j] - 4096 * i) * nb + b[j] - b0, minlength=n * nb).reshape(n, nb).astype(float); K = H.copy(); K[:, 1:-1] += H[:, :-2] + H[:, 2:]; first = (K >= np.maximum(SHARE * K.max(1), 1.5)[:, None]).argmax(1); r = np.arange(n); at[4096 * i:4096 * i + n] = first + np.stack([K[r, np.minimum(first + k, nb - 1)] for k in range(4)]).argmax(0)      # (up to its own top, 8 in at the most)
    m = np.abs(y - ((at + b0 + .5) * BIN)[inv]) <= BAND; k = np.flatnonzero(m); k = k[np.lexsort((y[k], inv[k]))]; g, s, n = np.unique(inv[k], return_index=True, return_counts=True); mid = (y[k][s + (n - 1) // 2] + y[k][s + n // 2]) / 2; ok = n >= LEAST; row = np.full(len(u), -1); row[g[ok]] = np.arange(ok.sum()); q = u[g[ok]]
    j = row[inv]; return np.c_[q // w, q % w] + lo, mid[ok], j, (j >= 0) & (np.abs(y - mid[ok][np.maximum(j, 0)] if ok.any() else y) <= BAND)


def islands(V):
    """What stands over UP above the ground on every side within WIDE squares: an opening, which keeps any lean, any long step, any terrace wider than its window"""
    n = 2 * WIDE + 1; e = ndimage.minimum_filter(np.where(np.isnan(V), 1e9, V), n, mode="constant", cval=1e9); o = ndimage.maximum_filter(np.where(e > 1e8, -1e9, e), n, mode="constant", cval=-1e9)
    with np.errstate(invalid="ignore"):
        return np.isfinite(V) & (V - o > UP)


def planes(V):
    """A tilted plane through the squares round each square, what lies off it let go of. -> (…, 5): height at the middle, the two leans a square, how far its squares lie off it, how many they are; nan where too few"""
    k = 2 * R + 1; Z = windows(np.pad(V, R, constant_values=np.nan), (k, k)).reshape(-1, k * k); n = np.isfinite(Z).sum(1); go = np.flatnonzero(n >= max(5, k * k // 3)); out = np.full((V.size, 5), np.nan); a, b = np.meshgrid(np.arange(-R, R + 1), np.arange(-R, R + 1), indexing="ij"); X = np.stack([np.ones(k * k), a.ravel(), b.ravel()], 1).astype(float)
    for s in range(0, len(go), 20000):
        g = go[s:s + 20000]; z = Z[g]; M = np.isfinite(z); c = n[g]; r = np.arange(len(g)); q = np.sort(np.where(M, z, np.inf), 1); med = (q[r, (c - 1) // 2] + q[r, c // 2]) / 2; z = np.where(M, z, 0); M = M.astype(float); w = M.copy()
        for _ in range(ROUND):
            A = np.einsum("nk,ki,kj->nij", w, X, X) + np.eye(3) * 1e-6; B = np.einsum("nk,ki,nk->ni", w, X, z - med[:, None]); th = np.linalg.solve(A, B[..., None])[..., 0]; off = z - med[:, None] - th @ X.T; w = M / (1 + (off / GIVE) ** 2) ** 2
        out[g] = np.c_[th[:, 0] + med, th[:, 1:], np.sqrt((np.minimum(off ** 2, .09) * M).sum(1) / np.maximum(c - 2.5, .5)), c]
    return out.reshape(*V.shape, 5)


def soft(V):
    """Each square's height and leans: of the planes whose squares hold it, those that fit about as well as the best, averaged. A plane across a step fits badly, so the two sides never share one: no rule of angle or of height"""
    T = planes(V); own = np.isfinite(V); v = np.where(own, V, 0); full = (2 * R + 1) ** 2

    def each():
        for a in range(-R, R + 1):
            for b in range(-R, R + 1):
                t = np.roll(T, (a, b), (0, 1)); h = t[..., 0] + t[..., 1] * a + t[..., 2] * b; s = t[..., 3] + PAY * (1 - t[..., 4] / full) + SHORT * (a * a + b * b) ** .5 + np.where(own, OFF * np.maximum(0, np.abs(h - v) - SLACK), 0); yield np.where(np.isfinite(s), s, np.inf), h, t[..., 1], t[..., 2]
    lo = np.full(V.shape, np.inf); W = np.zeros(V.shape); H = [np.zeros(V.shape) for _ in range(3)]
    for s, *_ in each():
        lo = np.minimum(lo, s)
    with np.errstate(invalid="ignore"):
        for s, *q in each():
            w = np.where(np.isfinite(s), np.exp(-(s - lo) / TAU), 0); W += w
            for i, x in enumerate(q):
                H[i] += w * np.nan_to_num(x)
        return [np.where(W > 0, x / np.maximum(W, 1e-12), np.nan) for x in H]


def carry(H):
    """Where nothing was told: the nearest told square's height, leaning on as the yard does there for CARRY m, then flat"""
    h, a, b = H; miss = np.isnan(h)
    if not miss.any():
        return H
    i, j = (q[miss] for q in ndimage.distance_transform_edt(miss, return_indices=True)[1]); I, J = np.nonzero(miss); k = 2 * LEAN_WIDE + 1; s = np.maximum(ndimage.uniform_filter((~miss).astype(float), k, mode="constant"), 1e-9); la, lb = (np.clip(ndimage.uniform_filter(np.where(miss, 0, x), k, mode="constant") / s, -LEAN_MOST * C, LEAN_MOST * C)[i, j] for x in (a, b))
    d = np.hypot(I - i, J - j) * C; f = np.minimum(1, CARRY / np.maximum(d, 1e-9)); h, a, b = h.copy(), a.copy(), b.copy(); h[miss] = h[i, j] + f * (la * (I - i) + lb * (J - j)); a[miss], b[miss] = np.where(d < CARRY, la, 0), np.where(d < CARRY, lb, 0); return h, a, b


class Sheet:
    def __init__(self, lo, H, told):
        self.lo, self.H, self.told = lo, H, told; self.away = ndimage.distance_transform_edt(~told) * C

    def _in(self, x, z):
        P = np.stack([np.asarray(x, float), np.asarray(z, float)], -1) / C - self.lo; q = np.clip(np.floor(P).astype(np.int64), 0, np.array(self.told.shape) - 1); return q[..., 0], q[..., 1], np.clip(P - q - .5, -.5, .5)

    def at(self, x, z):
        i, j, d = self._in(x, z); return self.H[0][i, j] + d[..., 0] * self.H[1][i, j] + d[..., 1] * self.H[2][i, j]

    def far(self, x, z):
        """m from the nearest square that was told (a place off the grid: PAD squares at the least)"""
        i, j, _ = self._in(x, z); q = np.stack([np.asarray(x, float), np.asarray(z, float)], -1) / C - self.lo; off = ((q < 0) | (q >= np.array(self.told.shape))).any(-1); return np.maximum(self.away[i, j], np.where(off, PAD * C, 0))

    def grid(self):
        return float(self.lo[0] * C), float(self.lo[1] * C), C, self.H[0].T


class Metre:
    """Today's: one number a square metre, the middle of what the points in it carry; a square with none, the nearest that has one"""
    def __init__(self, x, z, g, by=0.):
        by = np.broadcast_to(np.asarray(by, float), 2); q = np.floor(np.stack([x - by[0], z - by[1]], 1)).astype(np.int64); o = np.lexsort((q[:, 1], q[:, 0])); q, g = q[o], g[o]; s = np.flatnonzero(np.r_[True, (np.diff(q, axis=0) != 0).any(1)]); self.by, self.q, self.v = by, q[s], np.array([np.median(g[a:b]) for a, b in zip(s, np.r_[s[1:], len(g)])]); self.tree = cKDTree(self.q.astype(float))

    def at(self, x, z):
        P = np.stack([np.asarray(x, float), np.asarray(z, float)], -1); return self.v[self.tree.query(np.floor(P - self.by))[1]]

    def grid(self):
        lo = self.q.min(0); n = self.q.max(0) - lo + 1; i, j = np.meshgrid(np.arange(n[0]), np.arange(n[1])); return float(lo[0] + self.by[0]), float(lo[1] + self.by[1]), 1., self.v[self.tree.query(np.stack([i, j], -1) + lo)[1]]


def sheet_of(P, thing=None):
    """-> Sheet, or None where too little was seen from near"""
    if len(P) < FEW:
        return None
    u, m, j, at = low_dense(P)
    if thing is not None and len(u):      # at the ground's own height, by half or more a thing by the phone's own name: it says nothing
        n, t = np.bincount(j[at], minlength=len(u)), np.bincount(j[at], weights=thing[at], minlength=len(u)); k = 2 * t < n; u, m = u[k], m[k]
    if len(u) < 20:
        return None
    lo = u.min(0) - PAD; V = np.full(u.max(0) - lo + PAD + 1, np.nan); V[tuple((u - lo).T)] = m; V[islands(V)] = np.nan; H = soft(V); told = np.isfinite(H[0]); return Sheet(lo, carry(H), told) if told.any() else None


# ---------------------------------------------------------------- what surfaces.py calls

def arm_of(study):
    """The arm of `ground-under=`, or None. A word it does not know stops the making: a map made as today under the name of a trial would be read as one"""
    a = next((w.split("=")[1] for w in sorted(study) if w.startswith("ground-under=")), None)
    if a is not None and a not in UNDER and not re.fullmatch("at[0-7][0-7]", a):
        raise SystemExit(f"Error: ground-under={a} is not known ({', '.join(UNDER)}, at00 to at77)")
    return a


def shift_of(arm):
    """How far an arm's metre grid is moved, m: (its x, its z)"""
    return (.5, .5) if arm == "half" else (int(arm[2]) / 8, int(arm[3]) / 8) if arm.startswith("at") else (0., 0.)


def leans(study):
    """Whether the 3D file gets lift() with this word: not a draw, which is today's rule and nothing beside it"""
    return arm_of(study) in UNDER


def grounds(d, recs, lab, fin, which=ARMS):
    """A walk's folder and records, as surfaces.py load_walk has them -> {arm: its ground}, and what is known of its points"""
    import plants as PL
    x, y, z, g = (recs[:, i].astype(np.float64) for i in (2, 3, 4, 5)); T = PL.read_track(d); rng = np.full(len(x), np.inf); up = np.zeros(len(x))
    if len(T) >= 10:
        t = recs[:, 0].astype(np.float64); i = np.clip(np.searchsorted(T[:, 0], t), 1, len(T) - 1); i = np.where(np.abs(T[i - 1, 0] - t) < np.abs(T[i, 0] - t), i - 1, i); rng = np.linalg.norm(np.stack([x, y, z], 1) - T[i, 1:4], axis=1); up = T[i, 2] - y
    near = fin & (rng <= NEAR_M); own = fin & PL.own_floor(d, recs); out = {}
    for a in which:
        if a == "sheet":
            k = near & (up > UNDER_CAM); G = sheet_of(np.stack([x, y, z], 1)[k], np.isin(lab[k].astype(np.int16) - 1, THINGS))
        elif a == "own":
            G = Metre(x[own], z[own], g[own]) if own.any() else None
        else:
            G = Metre(x[fin], z[fin], g[fin], shift_of(a))
        if G is not None:
            out[a] = G
    return out, near, own


def walk(d, name, recs, lab, fin, study, said):
    """A walk as load_walk has read it, before any height is told. -> None (read as today), or (its ground's .at, its .grid, the ground of its kept points in place of the written one). Never stops the making: what goes wrong is said, and that walk is read as today"""
    arm, x, z, out = arm_of(study), recs[:, 2].astype(np.float64), recs[:, 4].astype(np.float64), None
    if WHY in study:
        try:
            t = time.time(); G, near, own = grounds(d, recs, lab, fin); q = np.unique(np.floor(np.stack([x[fin], z[fin]], 1)).astype(np.int64), axis=0); KEPT.append(dict(name=name, G=G, q=q, near=np.stack([x[near], z[near]], 1), fin=int(fin.sum()), own=int(own.sum()), n_near=int(near.sum()), s=time.time() - t, far=float((G["sheet"].far(x[fin], z[fin]) >= CARRY).mean()) if "sheet" in G and fin.any() else np.nan))
        except Exception as e:
            KEPT.append(dict(name=name, bad=f"{type(e).__name__}: {str(e)[:60]}"))
    if arm:
        try:
            t = time.time(); G, near, own = grounds(d, recs, lab, fin, (arm,)); G = G.get(arm); g = recs[:, 5].astype(np.float64); f = np.isfinite(x) & np.isfinite(z)
            if G is None:
                why = "too little of its own seen from near"
            else:
                g = np.where(own | ~f if arm == "own" else ~f if arm == "sheet" else True, g, G.at(np.where(f, x, 0), np.where(f, z, 0))); out = G.at, G.grid(), g; why = f"told in {time.time() - t:.1f} s" + (f"; {100 * (G.far(x[fin], z[fin]) >= CARRY).mean():.0f}% of its points lie {CARRY * 3.281:.0f} ft or more from any ground it saw from near, their ground carried flat" if arm == "sheet" else "")
        except Exception as e:
            why = f"{type(e).__name__}: {str(e)[:60]}"
        DONE.append(out is not None); said.append(f"THE GROUND UNDER A WALK'S OWN POINTS (ground-under={arm}; 6.108; {TAG}), walk {name[-13:]}: " + ("" if out else "READ AS TODAY, ") + why + ".")
    return out


DONE = []                                                          # (ground-under) by walk: was its ground told by the word, or was it read as today


def lift(walks, i0, j0, W, H, cell):
    """THE 3D FILE'S HEIGHTS under the word. The walks' pooled ground is one number a square foot, and a walk's own cells lie over ground that leans across it. -> off(q, e, n, gy): how far this walk's ground at a cell stands from its own middle in that square (of its ground cells there, else of all its cells; 0 where it has none), which is put on top of the pooled ground. A walk whose ground is one number a square gets nought, to the bit"""
    key = lambda e, n: (lambda c, r, ok: np.where(ok, r * W + c, -1))(*(lambda c, r: (c, r, (c >= 0) & (r >= 0) & (c < W) & (r < H)))(np.floor(np.asarray(e) / cell).astype(np.int64) - i0, np.floor(np.asarray(n) / cell).astype(np.int64) - j0))  # noqa: E731
    M = []
    for w in walks:
        m = np.full(W * H + 1, np.nan); k = key(w["e"], w["n"]); g = np.asarray(w["gy"], float)
        for s in (k >= 0, (k >= 0) & (w["used"] == 1)):
            o = np.flatnonzero(s); o = o[np.lexsort((g[o], k[o]))]; u, st, n = np.unique(k[o], return_index=True, return_counts=True)
            if len(u):
                m[u] = (g[o][st + (n - 1) // 2] + g[o][st + n // 2]) / 2
        M.append(m)
    return lambda q, e, n, gy: np.nan_to_num(np.asarray(gy, float) - M[q][key(e, n)])


def rise(spread):
    """M7: how the walks' grounds lie on one another where they share squares (surfaces.py terrain_of, {walk: 80 of 100 of its differences, m; None: too few shared})"""
    return f"THE WALKS' GROUNDS ON ONE ANOTHER (6.108 M7; {TAG}): each walk against those set before it, 80 of 100 squares within, in: " + (", ".join(f"walk {q + 1} " + ("-" if v is None else f"{v * 39.37:.1f}") for q, v in sorted(spread.items())) or "one walk alone") + "."


def on_map(T, x, z):
    c, s, tx, ty = T; return c * x + s * z + tx, s * x - c * z + ty


def off_map(T, e, n):
    c, s, tx, ty = T; k = c * c + s * s; return (c * (e - tx) + s * (n - ty)) / k, (s * (e - tx) - c * (n - ty)) / k


def keep(name, T, cells, near, fit=None):
    """(ground-why) where the walk lies on the map (cos and sin with its size, east, north), its cells' (x, y, z) as thinned, before any picture is set right, its near looks (cloud_study.near_cells), and its pictures' own fitted ground on the map (surfaces.py fit_w_: east, north, height, .., [6] the picture), which is what public/lib/walk-ground.js is given of a walk from before the near looks: ten pictures a stretch, as there"""
    for K in KEPT:
        if K["name"] == name and "bad" not in K:
            K["T"] = T; K["looks"] = None if near is None else {k: np.asarray(near[k]) for k in ("x", "z", "y", "stretch")}; K["fit"] = None if fit is None or len(fit) < 7 else dict(zip(("x", "z", "y", "stretch"), (*off_map(T, np.asarray(fit[0], float), np.asarray(fit[1], float)), np.asarray(fit[2], float), np.asarray(fit[6]) // 10))); y = cells[:, 1]; x, z = cells[:, 0], cells[:, 2]; K["over"] = {}
            for a, G in K["G"].items():      # W7: how far the cells called ground lie over it
                h = y - G.at(x, z); h = h[np.abs(h) <= .2]; K["over"][a] = np.bincount(np.clip(((h + .2) / .002).astype(int), 0, 199), minlength=200)


def end(i0, j0, W, H, cell, say=print):
    """(ground-why) after the last walk: the grids, the print and the words of W2, W3 and W7 -> dump()'s arrays. Never stops the making"""
    try:
        import own_ground_judge as OJ
        out = OJ.asked([K for K in KEPT if "T" in K], [K for K in KEPT if "T" not in K], i0, j0, W, H, cell, say); return out
    except Exception as e:
        say(f"     GROUND-WHY (6.108; {TAG}): NOT DONE ({type(e).__name__}: {str(e)[:80]})."); return {}
    finally:
        KEPT.clear()


def dump(study, why):
    """What square-tops.npz is given: gwhy_* (ground-why), and of a map made with ground-under which arm made it and how many walks it told"""
    a = arm_of(study); return {**{f"gwhy_{k}": v for k, v in (why or {}).items()}, **({"gund_arm": np.array(a), "gund_done": np.array(DONE, bool)} if a else {})}


# ---------------------------------------------------------------- self-test

def yards(seed=0, n=90000, size=12.):
    """Made-up lawns, a walk's points on them -> {name: (its ground f(x, z), P, thing)}. The depth errs by 1.4 in a point, and by an inch more in bumps a foot and a half across that ten looks share"""
    r = np.random.default_rng(seed); x, z = r.uniform(0, size, (2, n)); look = r.integers(0, 10, n); B = ndimage.gaussian_filter(r.normal(size=(10, 60, 60)), (0, 1.5, 1.5)); B = (B / B.std() * .025)[look, np.minimum(z * 5, 59).astype(int), np.minimum(x * 5, 59).astype(int)]; mid = size / 2; F = {"level": lambda x, z: 0 * x, "falls 20%": lambda x, z: .2 * x, "falls 30%": lambda x, z: .3 * x + .02 * z, "a ridge": lambda x, z: -.3 * np.abs(x - mid), "a wall 2.5 ft high": lambda x, z: np.where(x > mid, .76, 0.), "a kerb": lambda x, z: np.where(x > mid, .15, 0.),
             "a stair": lambda x, z: np.clip(np.floor((x - mid) / .3) + 1, 0, 5) * .18, "a terrace on 20%": lambda x, z: .2 * z + np.where(x > mid, .6, 0.), "shrubs": lambda x, z: .1 * x}; out = {}
    for k, f in F.items():
        y = f(x, z) + r.normal(0, .036, n) + B; t = np.zeros(n, bool)
        if k == "a wall 2.5 ft high":      # its face
            m = r.random(n) < .06; X = np.where(m, mid + r.normal(0, .02, n), x); y = np.where(m, r.uniform(0, .76, n), f(X, z) + r.normal(0, .036, n) + B)
        else:
            X = x
        if k == "shrubs":      # five of them, 5 ft across and 2 ft up, closed to the ground; the phone names four points in five of them
            for a, b in ((3, 3), (3, 9), (9, 3), (9, 9), (6, 6)):
                m = np.hypot(X - a, z - b) < .75; y = np.where(m, f(X, z) + .6 * np.sqrt(np.maximum(0, 1 - (np.hypot(X - a, z - b) / .75) ** 2)) * r.uniform(.5, 1, n), y); t |= m & (r.random(n) < .8)
        out[k] = f, np.stack([X, y, z], 1), t
    return out


def selftest(say=print):
    IN = 39.37; t0 = time.time(); ask = np.random.default_rng(9).uniform(.3, 11.7, (6000, 2)); most = {"level": 1., "falls 20%": 1., "falls 30%": 1.2, "a ridge": 1.6, "a wall 2.5 ft high": 1.5, "a kerb": 1.5, "a stair": 3.5, "a terrace on 20%": 1.5, "shrubs": 2.}; W = {}
    for k, (f, P, t) in yards().items():
        G = sheet_of(P, t); T = Metre(P[:, 0], P[:, 2], f(P[:, 0], P[:, 2])); e, o = (np.percentile(np.abs(q.at(*ask.T) - f(*ask.T)) * IN, (50, 80, 95)) for q in (G, T)); W[k] = e, o; say(f"  {k}: off the true ground at 50/80/95, in: a number a metre {o[0]:.1f}/{o[1]:.1f}/{o[2]:.1f}, the sheet {e[0]:.1f}/{e[1]:.1f}/{e[2]:.1f}"); assert e[1] <= most[k], (k, e)
    assert all(W[k][0][1] < .4 * W[k][1][1] for k in ("falls 20%", "falls 30%", "a ridge", "a terrace on 20%"))
    # REAL STEPS STAY: 1 ft off either side the sheet has the whole step, and nowhere does it make a ramp longer than 2 ft of it
    for k, up in (("a wall 2.5 ft high", .76), ("a kerb", .15), ("a terrace on 20%", .6)):
        f, P, t = yards(1)[k]; G = sheet_of(P, t); z = np.linspace(1, 11, 200); a, b = G.at(6 - .31 + 0 * z, z), G.at(6 + .31 + 0 * z, z); s = b - a; assert np.percentile(s, 5) > .8 * up and np.percentile(s, 95) < 1.2 * up, (k, np.percentile(s, (5, 50, 95)))
    # NOTHING IS A CLIFF WHERE IT WAS NOT TOLD: past what was seen it leans on for 10 ft and lies flat after, and it is told so
    f, P, t = yards(2)["falls 20%"]; k = P[:, 0] < 6; G = sheet_of(P[k], t[k]); x = np.array([5., 7., 8.5, 12., 40.]); y = G.at(x, 0 * x + 6); assert np.abs(y[:3] - .2 * x[:3]).max() < .06 and abs(y[3] - y[4]) < .02 and (G.far(x, 0 * x + 6) >= CARRY).tolist() == [False, False, False, True, True], y; assert sheet_of(P[:150]) is None
    # today's own four lines, and its look-up, to the bit; and shifted, the same thing on another grid
    r = np.random.default_rng(4); x, z = r.uniform(-9, 7, (2, 5000)); g = r.normal(0, 1, 5000); a, b = r.uniform(-11, 9, (2, 3000)); q = np.floor(np.stack([x, z], 1)).astype(np.int64); u, inv = np.unique(q, axis=0, return_inverse=True); m = np.array([np.median(g[inv.ravel() == i]) for i in range(len(u))]); M = Metre(x, z, g); assert (M.at(a, b) == m[cKDTree(u.astype(float)).query(np.floor(np.stack([a, b], 1)))[1]]).all(); H = Metre(x, z, g, .5); assert (H.at(a, b) == Metre(x - .5, z - .5, g).at(a - .5, b - .5)).all() and (H.at(a, b) != M.at(a, b)).mean() > .9
    for K, c in ((M, 1.), (sheet_of(P, t), C)):      # and the grid cloud_study.march reads: what is told at a square's middle
        x0, z0, cell, V = K.grid(); j, i = np.indices(V.shape); assert cell == c and np.allclose(V, K.at(x0 + (i + .5) * c, z0 + (j + .5) * c), atol=1e-9)
    # the 3D file's lift: nought where a walk has one number a square, else the lean inside it; a walk with no cells there, nought
    one = dict(e=np.array([.1, .2, .9, 1.4]), n=np.full(4, .5), gy=np.array([2., 2., 2., 3.]), used=np.ones(4)); two = dict(e=np.array([.1, .5, .9, .4]), n=np.full(4, .5), gy=np.array([1., 1.1, 1.2, 9.]), used=np.array([1, 1, 1, 2])); off = lift([one, two], 0, 0, 3, 2, 1.); assert (off(0, one["e"], one["n"], one["gy"]) == 0).all() and np.allclose(off(1, two["e"], two["n"], two["gy"]), [-.1, 0, .1, 7.9]) and (off(0, [2.5, -4.], [.5, .5], [7., 7.]) == 0).all()
    T = (.8 * 1.02, .6 * 1.02, 30., -7.); e, n = on_map(T, x, z); assert np.allclose(off_map(T, e, n), (x, z)); assert arm_of({"tops"}) is None and arm_of({"ground-under=own"}) == "own"
    for w in ("sheat", "at8", "at18", "at1", "at131"):
        try:
            arm_of({f"ground-under={w}"}); raise AssertionError(f"a word it does not know was taken: {w}")
        except SystemExit:
            pass
    assert arm_of({"ground-under=at13"}) == "at13" and shift_of("at13") == (.125, .375) and shift_of("at44") == shift_of("half") and not leans({"ground-under=at44"}) and leans({"ground-under=half"}); D = Metre(x, z, g, shift_of("at13")); assert (D.at(a, b) == Metre(x - .125, z - .375, g).at(a - .125, b - .375)).mean() > .999      # (a draw: the same number a metre on another grid; a place on the very edge of a square may fall either way)
    say(f"own_ground selftest OK ({time.time() - t0:.0f} s)")


if __name__ == "__main__":
    selftest() if sys.argv[1:] == ["--selftest"] else print(__doc__)
