"""
THE CLEAN TWIN PUT ON THE MAP, BY THE LIDAR (core session, 2026-12-23; docs/TWIN-TUNING.md I6).

The twin stands in its own walk's frame; the lidar and the maps stand in the map's. One turn, one shift, one height and
one tilt join them, and each comes from what can honestly give it (the review of 2026-12-23, on made-up lots):
  - HEIGHT AND TILT from the ground, laser returns of class 2 against the twin's own ground square by square, a vote a
    15 ft tile. Not the shift: left to itself the ground puts a smooth hill 5 ft out, and its thousands of squares
    outvote a dozen walls.
  - SHIFT from walls IN OPPOSITE PAIRS. The lidar sees the roof's edge, the twin the wall under it. On a north wall
    alone an overhang reads as a shift; north and south together, half the difference is the shift and half the sum is
    the overhang. A wall with no partner gives only its turn. And from trunks standing clear of others.
  - TURN from both, and one vote of the ground's own, as strong as its relief lets it be (half a degree at best).
No start is known, so every turn and shift is tried first by the ground's relief and by what stands on it, and the best
answer is set against the next best: if it is not well ahead, "ok" is false and nothing should be built on it.
HOW SURE is the spread of the answers with the walls alone, the trunks alone, the ground alone, and each building left
out: not the fit's own arithmetic. Two more fits are kept, each from half the buildings and trunks, so that the lidar's
walls and trunks are judged only by a fit that did not use them.

    python -I scan/tools/tune_onmap.py <clean.npz> <sky-points.bin> <out twin-map.json> [--input sky-input.json]
    python -I scan/tools/tune_onmap.py --selftest

  sky-points.bin   Float32 x6 a return: east, north, z (m), intensity, class, kind (1 building) (skyline-prep.mjs)
  sky-input.json   its "gps", when there, is only a check: how far the answer lies from the walk's own GPS trail

twin-map.json (PRIVATE: it places the twin on the earth): "M" 16 numbers row by row, [x, y, z, 1] of the twin to [east,
north, up, 1] of the map's metres; "ok"; "sd" {shift_m, turn_deg, height_m, tilt_deg}; "halves" two of {M, faces, trunks}
(the elements each was placed BY: judge those by the other); "size" (the lidar's size over the twin's: said, never used).
The log says distances, spreads and shares only: no shift, no turn, no place.
"""
import json
import math
import os
import sys
import shutil
import tempfile

import numpy as np
from scipy import ndimage
from scipy.fft import next_fast_len
from scipy.spatial import cKDTree

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tune_clean as TC                                                       # noqa: E402
from tune_clean import FT, IN, SQ, gmedian, in_square, pct, say, square_key  # noqa: E402

AXES = np.array([[1.0, 0, 0], [0, 0, -1.0], [0, 1.0, 0]])      # the twin's x, y (up), z to level axes: x, -z, up
AHEAD = 10.0                                                   # how much likelier (natural log) the best answer must be than the next: a guess
PAIR_SD, TRUNK_SD, GROUND_SD = 0.08, 0.30, 0.5                 # metres: how far a pair's half difference, a trunk's middle, and the ground's own shift are trusted
GROUND_TURN = math.radians(0.5)                                # the ground's turn, at its best: one vote, and as many times weaker as its own tiles say (below)
OVERHANG = (-0.25, 1.4)                                        # a roof's reach past its wall that is believed (a porch's roof is not the wall's)


def matrix(turn, shift, up, tilt, pivot):
    """The 4 x 4: turned about `pivot` (twin), leaned by `tilt` (rise to the east, to the north), set at `shift`, `up`."""
    c, s = math.cos(turn), math.sin(turn)
    L = np.array([[1, 0, -tilt[0]], [0, 1, -tilt[1]], [tilt[0], tilt[1], 1.0]])
    U, _, V = np.linalg.svd(L)
    R = U @ V @ np.array([[c, -s, 0], [s, c, 0], [0, 0, 1.0]]) @ AXES
    M = np.eye(4)
    M[:3, :3], M[:3, 3] = R, np.array([shift[0], shift[1], up]) - R @ pivot
    return M


def laid(M, P):
    return np.asarray(P, float) @ M[:3, :3].T + M[:3, 3]


def apart(A, B, P):
    """How far two placings put the same places from each other: across the ground (middle), and in height (middle)."""
    d = laid(A, P) - laid(B, P)
    return float(np.median(np.hypot(d[:, 0], d[:, 1]))), float(np.median(np.abs(d[:, 2])))


def turned(A, B):
    r = A[:3, :3] @ B[:3, :3].T
    return math.degrees(math.atan2(r[1, 0], r[0, 0]))


class Twin:
    """What of the clean twin may place it: ground squares, walls (two passes), trunks standing clear."""

    def __init__(self, path):
        C = TC.Clean(path, box="lock box")                                    # (placing judges no AR; nothing of the lock box is printed)
        G = C.of("ground", "placing")
        key = square_key(G["ix"], G["iz"])
        o = np.argsort(key, kind="stable")
        self.sq = key[o]
        self.g = np.stack([(G["ix"] + 0.5) * SQ, G["y"], (G["iz"] + 0.5) * SQ], 1)[o]
        self.slope = np.nan_to_num(np.stack([G["gx"], G["gz"]], 1))[o]
        self.pivot = np.median(self.g, 0)
        self.reach = float(np.hypot(*(self.g - self.pivot)[:, [0, 2]].T).max()) + 1
        self.f, self.top = dict(id=np.zeros(0, int)), np.zeros(0)
        if "f" in C.T:
            F = C.of("wall", "placing")
            k = (2 * F["half_l"] >= 1.5) & (np.abs(F["normal"][:, 1]) < 0.15)
            self.f = {n: v[k] for n, v in F.items()}
            c = C.T["c"]
            seen = c["state"] == TC.FACE
            self.top = np.array([F["centre"][i][1] - F["half_h"][i] + (c["cv"][(c["face"] == F["id"][i]) & seen].max(initial=0) + 1) * SQ for i in np.flatnonzero(k)])
        self.t = np.zeros((0, 3))
        self.t_id = np.zeros(0, int)
        if "t" in C.T:
            T = C.of("trunk", "placing")
            at = T["foot"] + T["dir"] * 1.4
            every = C.T["t"]["foot"][C.T["t"]["prov"] > 0]
            clear = cKDTree(every[:, [0, 2]]).query(T["foot"][:, [0, 2]], k=2)[0][:, 1] > 10 * FT if len(every) > 1 and len(at) else np.ones(len(at), bool)
            self.t, self.t_id = at[clear], T["id"][clear]


class Lidar:
    """The lidar's returns by what they are, and the places a wall or a trunk may stand by them."""

    def __init__(self, X):
        X = X[np.isfinite(X).all(1)]
        cls = X[:, 4]
        self.lo = np.floor(X[:, :2].min(0)) - 8
        self.dims = (np.ceil(X[:, :2].max(0)) - self.lo + 9).astype(int)
        self.g = X[cls == 2][:, :3]
        q = self.cell(self.g)
        n = self.dims[0] * self.dims[1]
        k = q[:, 0] * self.dims[1] + q[:, 1]
        self.zg = gmedian(self.g[:, 2], k, n).reshape(self.dims)               # the ground, 1 m cells, only where a return fell
        self.has = np.isfinite(self.zg)
        fill = self.zg[tuple(ndimage.distance_transform_edt(~self.has, return_indices=True)[1])]
        self.ground = ndimage.gaussian_filter(fill, 1.0)
        self.grad = np.stack(np.gradient(self.ground), -1)
        up = X[(cls != 2) & (cls != 7) & (cls != 18)]
        h = up[:, 2] - self.at(self.ground, up)
        self.up, self.h, self.kind = up[:, :3], h, up[:, 5]
        b = np.zeros(self.dims, bool)
        self.kind = np.where((self.kind == 4) & (h > 1.8), 1, self.kind)       # (a shed is a building here: the shade map's "structure" over 6 ft)
        q = self.cell(up[(self.kind == 1) & (h > 1.8)])
        b[q[:, 0], q[:, 1]] = True
        self.build = ndimage.binary_closing(np.pad(b, 2), np.ones((3, 3)))[2:-2, 2:-2]
        self.build = ndimage.binary_opening(self.build, np.ones((2, 2)))
        self.label = ndimage.label(self.build, np.ones((3, 3)))[0]
        self.nearest = ndimage.distance_transform_edt(~self.build, return_indices=True)
        self.low = up[(self.kind != 1) & (h > 1.5 * FT) & (h < 8 * FT)][:, :2]
        self.low_tree = cKDTree(self.low) if len(self.low) else None

    def cell(self, P):
        return np.clip(np.floor(P[:, :2] - self.lo).astype(int), 0, self.dims - 1)

    def at(self, A, P):
        q = self.cell(np.atleast_2d(P))
        return A[q[:, 0], q[:, 1]]


# ------------------------------------------------------------------ the start: every turn, every shift

def coarse(T, L, step=2.0, keep=10):
    """EVERY TURN (2 deg apart) AND EVERY SHIFT (1 m), at once by Fourier: how well the twin's ground follows the
    lidar's over the overlap (its height left free), and whether its walls fall just inside a roof's edge and its
    trunks where something low stands. -> [(how likely, turn, shift)], best first, apart by 3 m or 8 deg."""
    P = (T.g - T.pivot) @ AXES.T
    W = np.zeros((0, 2))
    if len(T.f["id"]):
        n = np.maximum(1, np.round(2 * T.f["half_l"]).astype(int))
        W = np.concatenate([((T.f["centre"][i] - T.pivot + T.f["along"][i] * ((np.arange(n[i]) + 0.5) - n[i] / 2)[:, None]) @ AXES.T)[:, :2] for i in range(len(n))])
    K = ((T.t - T.pivot) @ AXES.T)[:, :2] if len(T.t) else np.zeros((0, 2))
    r = np.hypot(P[:, 0], P[:, 1]).max() + 2
    m = int(math.ceil(r)) * 2 + 2
    N = [next_fast_len(int(d + m), real=True) for d in L.dims]
    z0 = np.median(L.zg[L.has])
    Z = np.where(L.has, L.zg - z0, 0)
    inside = ndimage.distance_transform_edt(L.build) - 0.5 - (ndimage.distance_transform_edt(~L.build) - 0.5) * ~L.build
    wall = np.log(0.10 + 0.90 * np.exp(-(inside - 0.3) ** 2 / (2 * 0.9 ** 2))) if L.build.any() else np.zeros(L.dims)
    low = np.zeros(L.dims)
    if len(L.low):
        q = L.cell(L.low)
        np.add.at(low, (q[:, 0], q[:, 1]), 1.0)
        low = np.log(0.3 + 0.7 * np.minimum(1, ndimage.maximum_filter(low, 3) / 3))
    F = lambda A: np.fft.rfft2(A, N)
    fm, fz, fzz, fw, fl = F(L.has.astype(float)), F(Z), F(Z * Z), F(wall - math.log(0.10)), F(low - math.log(0.3))
    back = lambda A, B: np.fft.irfft2(np.conj(A) * B, N)
    out = []
    for turn in np.radians(np.arange(0, 360, step)):
        c, s = math.cos(turn), math.sin(turn)
        R = np.array([[c, -s], [s, c]])

        def raster(Q, v=None):
            q = np.floor(Q @ R.T + m / 2).astype(int)
            k = q[:, 0] * m + q[:, 1]
            n = np.bincount(k, minlength=m * m).reshape(m, m).astype(float)
            return n if v is None else (n, np.bincount(k, v, m * m).reshape(m, m))
        n, sy = raster(P[:, :2], P[:, 2])
        on = n >= 3
        y = np.where(on, sy / np.maximum(n, 1), 0)
        a, b, d = F(on.astype(float)), F(y), F(y * y)
        cnt = back(a, fm)
        ok = cnt > 0.6 * on.sum()
        cc = np.maximum(cnt, 1)
        mean = (back(a, fz) - back(b, fm)) / cc
        var = np.maximum((back(a, fzz) + back(d, fm) - 2 * back(b, fz)) / cc - mean ** 2, 0)
        S = -0.5 * (cnt / 20.9) * np.log(var + 0.10 ** 2)                       # (a vote a 15 ft tile: 20.9 m2)
        if len(W):
            S = S + back(F(raster(W)), fw) / 2                                  # (2 m of wall is one vote)
        if len(K):
            S = S + back(F(raster(K)), fl) / 2
        S = np.where(ok, S, -np.inf)
        for _ in range(3):
            i = np.unravel_index(np.argmax(S), S.shape)
            if not np.isfinite(S[i]):
                break
            sh = np.array([i[k] - (N[k] if i[k] >= L.dims[k] else 0) for k in (0, 1)])
            out.append((float(S[i]), turn, L.lo + sh + m / 2))
            S[tuple(np.ix_(*[(i[k] + np.arange(-3, 4)) % N[k] for k in (0, 1)]))] = -np.inf
    out.sort(key=lambda t: -t[0])
    got = []
    for o in out:
        if all(np.hypot(*(o[2] - g[2])) > 3 or abs((o[1] - g[1] + math.pi) % (2 * math.pi) - math.pi) > math.radians(8) for g in got):
            got.append(o)
        if len(got) >= keep:
            break
    return got


# ------------------------------------------------------------------ the pieces of the fine fit

def ground_rows(T, L, M):
    """Each ground return against the twin's own square under it: (east, north from the pivot; how far the lidar lies
    over the twin; which 15 ft tile)."""
    piv = laid(M, T.pivot[None])[0]
    X = L.g[(np.abs(L.g[:, :2] - piv[:2]) < T.reach).all(1)]
    P = (X - M[:3, 3]) @ M[:3, :3]                                              # the lidar's returns in the twin's frame (a turn: its inverse is its transpose)
    q = np.floor(P[:, [0, 2]] / SQ).astype(np.int64)
    f = P[:, [0, 2]] - (q + 0.5) * SQ
    best = np.full(len(P), np.inf)
    for j, ok in in_square(T.sq, square_key(q[:, 0], q[:, 1])):
        d = P[:, 1] - T.g[j, 1] - (T.slope[j] * f).sum(1)
        best = np.where(ok & (np.abs(d) < np.abs(best)), d, best)
    k = np.abs(best) < 1.0
    return X[k][:, :2] - piv[:2], best[k], square_key(q[k, 0] // 15, q[k, 1] // 15), L.at(L.grad, X[k])


def fit_ground(T, L, M, shift=False):
    """Height and tilt from the ground (a vote a tile); with `shift`, the turn and shift its slopes ask for too.
    -> (up, rise east, rise north, east, north, turn), how many tiles, what is left, how far the turn is to be trusted (rad:
    three times what the tiles' own scatter gives it; on eleven made-up lots it was off by up to four times that)."""
    E, d, tile, grad = ground_rows(T, L, M)
    if len(d) < 50:
        return np.zeros(6), 0, d, math.radians(10)
    d0 = np.median(d)
    k = np.abs(d - d0) < max(0.15, 4 * 1.4826 * np.median(np.abs(d - d0)))        # (a wall, a car, a hole)
    E, d, tile, grad = E[k], d[k], tile[k], grad[k]
    u, t, c = np.unique(tile, return_inverse=True, return_counts=True)
    A = [np.ones(len(d)), E[:, 0], E[:, 1]]
    if shift:                                                                    # moved by s, the twin's height here falls by slope . s
        A += [-grad[:, 0], -grad[:, 1], grad[:, 0] * E[:, 1] - grad[:, 1] * E[:, 0]]
    A = np.stack(A, 1)
    w0 = 1 / np.maximum(c[t], 8)
    w, x = w0, np.zeros(A.shape[1])
    for _ in range(8):
        x = np.linalg.solve((A * w[:, None]).T @ A + 1e-9 * np.eye(len(x)), (A * w[:, None]).T @ d)
        e = np.abs(d - A @ x)
        w = w0 / np.maximum(1, e / 0.05)
    e = d - A @ x
    doubt = math.radians(10)
    if shift:                                                                    # (what is left goes together inside a tile: the scatter of the tiles' sums, not of the returns)
        G = np.stack([np.bincount(t, a * w * e, len(u)) for a in A.T], 1)
        I = np.linalg.inv((A * w[:, None]).T @ A + 1e-9 * np.eye(6))
        doubt = 3 * math.sqrt((I @ (G.T @ G) @ I)[5, 5])
    return np.r_[x, np.zeros(6 - len(x))], int((c >= 5).sum()), e, doubt


def roof_edge(L, M, F, i, top):
    """THE LIDAR'S ROOF EDGE OVER ONE WALL, from its own returns (a column of 1 m would be 11 in out by its rounding
    alone): the slope just inside is fitted, every return on it counted by how far out it lies, and the edge is where
    their number stops, for the line and turn that part them best. -> (how far out from the wall, its turn against the
    wall, how sure, "eave" | "rake") or None."""
    c = laid(M, F["centre"][i][None])[0]
    n, a = M[:3, :3] @ F["normal"][i], M[:3, :3] @ F["along"][i]
    n, a = n[:2] / np.hypot(*n[:2]), a[:2] / np.hypot(*a[:2])
    hl, y_top = F["half_l"][i], laid(M, np.r_[F["centre"][i][0], top, F["centre"][i][2]][None])[0][2]
    v = L.up[:, :2] - c[:2]
    u, o, z = v @ a, v @ n, L.up[:, 2]
    k = (np.abs(u) < hl - 0.15) & (o > -3) & (o < 2.5) & (L.h > 1.8) & (z > y_top - 1.2) & (z < y_top + 5)
    r = np.flatnonzero(k & (L.kind == 1) & (o < 0.1) & (o > -1.8))
    r = r[np.argsort(z[r])]                                                      # the lowest return of each 2 ft: a tree may hang over the roof
    r = r[np.unique(np.floor(u[r] / 0.6).astype(int) * 1000 + np.floor(o[r] / 0.6).astype(int), return_index=True)[1]]
    if len(r) < 8:
        return None
    # the slope just inside: one plane (an eave), or two that meet at a ridge somewhere along the wall (a gable's end)
    best = (np.inf,)
    for ridge in (None, *np.linspace(-0.75 * hl, 0.75 * hl, 13)):
        B = lambda o, u: np.stack([np.ones_like(u), o] + ([u] if ridge is None else [np.maximum(u - ridge, 0), np.minimum(u - ridge, 0)]), 1)
        x = np.linalg.lstsq(B(o[r], u[r]), z[r], rcond=None)[0]
        for _ in range(3):
            w = 1 / np.maximum(1, np.abs(z[r] - B(o[r], u[r]) @ x) / 0.05)
            x = np.linalg.lstsq(B(o[r], u[r]) * w[:, None], z[r] * w, rcond=None)[0]
        miss = np.median(np.abs(z[r] - B(o[r], u[r]) @ x)) + (0.02 if ridge is not None else 0)
        if miss < best[0]:
            best = (miss, ridge, x)
    if best[0] > 0.10:
        return None
    ridge, x = best[1:]
    kind = "eave" if ridge is None and abs(x[2]) <= max(0.12, abs(x[1])) else "rake"
    k &= np.abs(z - (x[0] + x[1] * o + (x[2] * u if ridge is None else x[2] * np.maximum(u - ridge, 0) + x[3] * np.minimum(u - ridge, 0)))) < 0.30
    u, o, W = u[k], o[k], 2 * (hl - 0.15)
    best = (-np.inf,)
    for b in np.tan(np.radians(np.arange(-5, 5.01, 0.25))) if W >= 3 else (0.0,):
        s = np.sort(o - b * u)
        inn = np.arange(1, len(s) + 1)
        out = len(s) - inn
        ai, ao = (s + 3) * W, np.maximum((2.5 - s) * W, 1e-3)
        like = inn * np.log(inn / np.maximum(ai, 1e-3)) + out * np.log(np.maximum(out, 0.5) / ao)
        q = (s > -1.5) & (s < 2.2)
        if q.any():
            j = np.flatnonzero(q)[np.argmax(like[q])]
            if like[j] > best[0]:
                best = (like[j], s[j] + ai[j] / inn[j] / W, b, inn[j] / ai[j], out[j] / ao[j], inn[j])
    if len(best) < 2 or best[5] < 10 or best[3] < 3 * best[4]:
        return None
    gap = 1 / (best[3] * W)
    return best[1], best[2], math.hypot(0.06, gap), kind, W


def building_of(T, L, M, i):
    """The lidar's building a wall is of: the one nearest 2.6 ft in from it."""
    q = L.cell((laid(M, T.f["centre"][i][None])[0] - 0.8 * (M[:3, :3] @ T.f["normal"][i]))[None])[0]
    return int(L.label[tuple(L.nearest[1][:, q[0], q[1]])])


def wall_votes(T, L, M, use):
    """The walls `use` against the roofs over them. -> shift votes [(level direction, how far, where from the pivot,
    overhang, building)], turn votes [(turn, how sure)]."""
    F, piv = T.f, laid(M, T.pivot[None])[0]
    got, turn = [], []
    for i in use:
        e = roof_edge(L, M, F, i, T.top[i])
        if e is None:
            continue
        n = (M[:3, :3] @ F["normal"][i])[:2]
        got.append((i, n / np.hypot(*n), e, laid(M, F["centre"][i][None])[0][:2] - piv[:2], building_of(T, L, M, i)))
        if e[4] >= 3 and -0.5 < e[0] < 1.6:
            turn.append((-math.atan(e[1]), math.hypot(math.radians(0.3), 3.5 * e[2] / e[4])))
    shift, done = [], set()
    for x, (i, n, e, c, b) in enumerate(got):                                       # a building's walls one way against those the other way, one vote each two ways
        if x in done:
            continue
        side = [[y for y, g in enumerate(got) if g[4] == b and g[2][3] == e[3] and g[1] @ (s * n) > 0.985] for s in (1, -1)]
        done |= set(side[0]) | set(side[1])
        if not side[0] or not side[1]:
            continue
        m = [np.average([got[y][2][0] for y in s], weights=[got[y][2][4] for y in s]) for s in side]
        over = (m[0] + m[1]) / 2
        if OVERHANG[0] < over < OVERHANG[1]:
            shift.append((n, (m[0] - m[1]) / 2, (np.mean([got[y][3] for y in side[0]], 0) + np.mean([got[y][3] for y in side[1]], 0)) / 2, over, b, [got[y][0] for s in side for y in s]))
    return shift, turn, len(got)


def trunk_votes(T, L, M, use, reach):
    """Each trunk against the middle of the lidar's returns 1.5 to 8 ft up round it. -> [(how far off, where)]"""
    out, piv = [], laid(M, T.pivot[None])[0]
    if L.low_tree is None:
        return out
    for i in use:
        p = laid(M, T.t[i][None])[0][:2]
        c = p
        for _ in range(4):
            k = L.low_tree.query_ball_point(c, reach)
            if len(k) < 3:
                break
            c = np.median(L.low[k], 0)
        if len(k) >= 3 and np.hypot(*(c - p)) < 1.8 * reach:
            out.append((c - p, p - piv[:2], i))
    return out


def fine(T, L, M, faces=None, trunks=None, ground=True, rounds=10, size=False):
    """Turn, shift, height and tilt from where M stands. faces, trunks: which may speak (None: all). With neither, the
    ground's own slopes give the shift. `size`: one more unknown, returned and not used. -> (M, facts)"""
    faces = np.arange(len(T.f["id"])) if faces is None else np.asarray(faces, int)
    trunks = np.arange(len(T.t)) if trunks is None else np.asarray(trunks, int)
    R = M[:3, :3] @ AXES.T
    st = [math.atan2(R[1, 0], R[0, 0]), *laid(M, T.pivot[None])[0], -R[0, 2], -R[1, 2]]          # turn, east, north, up, tilts (as `matrix` makes them)
    facts = {}
    for it in range(rounds):
        M = matrix(st[0], st[1:3], st[3], st[4:6], T.pivot)
        only = not len(faces) and not len(trunks)
        g, tiles, left, doubt = fit_ground(T, L, M, shift=True)
        A, b, w = [], [], []
        far = lambda c: np.array([[1, 0, -c[1]], [0, 1, c[0]]])                       # a small shift and turn about the pivot, at c from it
        k = 1.0 if only else 0.3 / max(GROUND_SD, 0.3)                                # the ground's own shift: all there is, or only what nothing else holds
        for j, sd in ((0, GROUND_SD / k), (1, GROUND_SD / k), (2, math.hypot(GROUND_TURN, doubt))):
            A.append(np.eye(3)[j]); b.append(g[3 + j]); w.append(1 / sd)
        S, turns, met = wall_votes(T, L, M, faces) if len(faces) else ([], [], 0)
        for n, d, c, over, bld, _ in S:
            A.append(n @ far(c)); b.append(d); w.append(1 / PAIR_SD)
        for t, sd in turns:
            A.append(np.array([0, 0, 1.0])); b.append(t); w.append(1 / sd)
        K = trunk_votes(T, L, M, trunks, 1.6 if it < 3 else 1.0) if len(trunks) else []
        for d, c, _ in K:
            for j in (0, 1):
                A.append(far(c)[j]); b.append(d[j]); w.append(1 / TRUNK_SD)
        A, b, w = np.array(A), np.array(b), np.array(w)
        lose = np.r_[np.full(3, 9e9), np.full(len(S), 2.0), np.full(len(turns), 2.0), np.full(2 * len(K), 1.5 * FT / TRUNK_SD)]
        r = np.ones(len(b))
        for _ in range(10):
            q = (w * r)[:, None]
            x = np.linalg.solve((A * q).T @ (A * q) + 1e-12 * np.eye(3), (A * q).T @ (b * q[:, 0]))
            e = np.abs(A @ x - b) * w
            r = np.sqrt(1 / np.maximum(1, e / lose))
        st[0] += x[2]
        st[1] += x[0]; st[2] += x[1]
        M = matrix(st[0], st[1:3], st[3], st[4:6], T.pivot)
        g, tiles, left, _ = fit_ground(T, L, M)
        if tiles and ground:
            st[3] += g[0]; st[4] += g[1]; st[5] += g[2]
        facts = dict(pairs=S, turns=turns, met=met, trunks=K, tiles=tiles, left=left, moved=float(np.hypot(x[0], x[1])))
        if it > 3 and facts["moved"] < 0.002 and abs(x[2]) < 1e-5:
            break
    M = matrix(st[0], st[1:3], st[3], st[4:6], T.pivot)
    if size and len(S) + len(K) >= 4:
        B = [np.r_[n @ far(c), n @ c] for n, d, c, *_ in S] + [np.r_[far(c)[j], c[j]] for d, c, _ in K for j in (0, 1)]
        y = [d for _, d, *_ in S] + [d[j] for d, c, _ in K for j in (0, 1)]
        w = np.r_[np.full(len(S), 1 / PAIR_SD), np.full(2 * len(K), 1 / TRUNK_SD)]
        B, y, r = np.array(B), np.array(y), np.ones(len(y))
        for _ in range(10):
            q = (w * r)[:, None]
            N = (B * q).T @ (B * q) + 1e-9 * np.eye(4)
            x = np.linalg.solve(N, (B * q).T @ (y * q[:, 0]))
            r = np.sqrt(1 / np.maximum(1, np.abs(B @ x - y) * w / 1.5))
        facts["size"] = (1 + x[3], math.sqrt(np.linalg.inv(N)[3, 3]))
    return M, facts


def likely(T, L, M, facts):
    """How well a placing explains everything, in the same money as the coarse search's."""
    _, d, tile, _ = ground_rows(T, L, M)
    P = laid(M, T.g)
    has = L.at(L.has.astype(float), P) > 0
    s = np.median(np.abs(d)) * 1.4826 if len(d) > 50 else 1.0
    S = -0.5 * (has.mean() * len(P) * SQ * SQ / 20.9) * math.log(s * s + 0.05 ** 2)
    k = [n for n, *_ in facts["pairs"]]
    good = sum(1 for _, d_, _, o, *_ in facts["pairs"] if abs(d_) < 0.3)
    near = sum(1 for d_, *_ in facts["trunks"] if np.hypot(*d_) < 0.6)
    return S + 3 * facts["met"] + 3 * good - 3 * (len(k) - good) + 1.5 * near, s


# ------------------------------------------------------------------ the whole of it

def place(T, L, gps=None):
    said = []
    if len(T.g) < 200 or len(L.g) < 500:
        said.append(f"NOT PLACED: the twin has {len(T.g):,} squares of ground to be placed by and the lidar {len(L.g):,} returns of class 2.")
        say(said[0])
        return dict(M=np.eye(4), ok=False, said=said)

    def tell(s):
        said.append(s)
        say(s)
    tell(f"THE TWIN'S SIDE: {len(T.g):,} ground squares, {len(T.f['id'])} walls, {len(T.t)} uprights standing 10 ft clear. THE LIDAR'S: {len(L.g):,} ground returns ({len(L.g) / max(1, L.has.sum()):.1f} a square metre where there are any), {L.label.max()} buildings, {len(L.low):,} low returns.")
    starts = coarse(T, L)
    if not starts:
        tell("NOT PLACED: the lidar covers under six tenths of the twin's ground at every turn and shift.")
        return dict(M=np.eye(4), ok=False, said=said)
    tried = []
    for s0, turn, sh in starts:
        z = np.median(L.g[:, 2])
        M = matrix(turn, sh, z, (0, 0), T.pivot)
        q = laid(M, T.g)
        M[2, 3] += np.median(L.at(L.ground, q) - q[:, 2])
        M, f = fine(T, L, M, rounds=3)
        if any(apart(M, t[1], T.g)[0] < 0.5 and abs(turned(M, t[1])) < 1 for t in tried):       # (on its way to a place already reached)
            continue
        M, f = fine(T, L, M, rounds=6)
        v, s = likely(T, L, M, f)
        tried.append((v, M, f, s))
    tried.sort(key=lambda t: -t[0])
    v, M, f, s = tried[0]
    other = [t for t in tried[1:] if apart(M, t[1], T.g)[0] > 1.0 or abs(turned(M, t[1])) > 3]
    ahead = v - other[0][0] if other else float("inf")
    ok = ahead >= AHEAD
    tell(f"EVERY TURN AND SHIFT TRIED: {len(starts)} places followed to their end. The best leaves the ground {s / IN:.1f} in off (middle), {f['met']} walls under a roof's edge, {len(f['trunks'])} uprights at one of the lidar's; "
         + (f"the next best {other[0][3] / IN:.1f} in, {other[0][2]['met']}, {len(other[0][2]['trunks'])}. The best is {ahead:.0f} ahead (e to that power likelier; {AHEAD:.0f} asked)" if other else "the others all ended in the same place") + f": {'SETTLED' if ok else 'NOT SETTLED, nothing should be built on it'}.")
    M, f = fine(T, L, M, rounds=20, size=True)
    A = lambda X: "{:.1f} in across, {:.2f} deg, {:.1f} in high".format(apart(M, X, T.g)[0] / IN, abs(turned(M, X)), apart(M, X, T.g)[1] / IN)
    d = np.array([x[1] for x in f["pairs"]])
    over = np.array([x[3] for x in f["pairs"] if not (T.f["fold"][x[5]] == TC.LOCK).any()])      # (what a roof reaches past its wall is asked of the lidar later: the lock box's is not said)
    k = np.array([np.hypot(*x[0]) for x in f["trunks"]])
    tell(f"PLACED by {len(d)} pairs of opposite walls (each pair's leftover {TC.inches(np.abs(d))}; the roofs reach {pct(over, 0) / FT:.1f} to {pct(over, 100) / FT:.1f} ft past the walls, {pct(over, 50) / FT:.1f} in the middle), {len(f['turns'])} walls for the turn, {len(k)} uprights (leftover {TC.inches(k)}); "
         f"height and tilt by {f['tiles']} tiles of ground (each return leaves {TC.inches(np.abs(f['left']))}).")
    if len(d):
        w = np.linalg.svd(np.array([x[0] for x in f["pairs"]]), compute_uv=False)
        if len(w) < 2 or w[1] < 0.5:
            tell("  THE PAIRS OF WALLS HOLD IT ONE WAY ONLY: the other way rests on the uprights and the ground.")
    # HOW SURE: the answers that leave something out
    nf, nt = np.arange(len(T.f["id"])), np.arange(len(T.t))
    alt = {}
    if len(d):
        alt["walls alone"] = fine(T, L, M, nf, [])[0]
    if len(k) >= 2:
        alt["uprights alone"] = fine(T, L, M, [], nt)[0]
    alt["ground alone"] = fine(T, L, M, [], [])[0]
    build = {}
    for x in f["pairs"]:
        build.setdefault(x[4], []).extend(x[5])
    lab = np.array([building_of(T, L, M, i) for i in nf], int)
    out = []
    for b in build:
        out.append(fine(T, L, M, nf[lab != b], nt)[0])
    for n, X in alt.items():
        tell(f"  {n}: {A(X)} from it.")
    if out:
        tell(f"  each of {len(out)} buildings left out in turn: {TC.inches([apart(M, X, T.g)[0] for X in out])} across, up to {max(abs(turned(M, X)) for X in out):.2f} deg.")
    # TWO HALVES, so that what placed it is never judged by it
    ub = np.array(sorted(np.unique(lab), key=lambda b: -(lab == b).sum())) if len(lab) else np.zeros(0, int)
    halves = []
    for h in (0, 1):
        fs = nf[np.isin(lab, ub[h::2])] if len(ub) > 1 else (nf if h == 0 else nf[:0])                # (one building: its walls are one half, the uprights the other)
        ts = nt[h::2] if len(ub) > 1 else (nt[:0] if h == 0 else nt)
        halves.append(dict(M=fine(T, L, M, fs, ts)[0], faces=T.f["id"][fs].tolist(), trunks=T.t_id[ts].tolist()))
    a = apart(halves[0]["M"], halves[1]["M"], T.g)
    tell(f"  the two halves (each half of the buildings and uprights): {a[0] / IN:.1f} in and {abs(turned(halves[0]['M'], halves[1]['M'])):.2f} deg from each other.")
    use = [X for n, X in alt.items() if n != "ground alone"] + out + [h["M"] for h in halves]
    rms = lambda v: float(np.sqrt(np.mean(np.square(v)))) if len(v) else float("nan")
    one = [np.arccos(np.clip((M[:3, :3] @ X[:3, :3].T)[2, 2], -1, 1)) for X in use]
    left = f["left"]
    sd = dict(shift_m=max(0.03, rms([apart(M, X, T.g)[0] for X in use])), turn_deg=rms([turned(M, X) for X in use]), height_m=max(1 * IN, rms([apart(M, X, T.g)[1] for X in use]), 1.4826 * float(np.median(np.abs(left))) / math.sqrt(max(1, f["tiles"]))), tilt_deg=float(np.degrees(rms(one))))
    tilt = math.degrees(math.acos(min(1, M[2, 1])))
    if not len(d) and len(k) < 2:                                                # (the ground alone puts a bumpy lot 12 in out in the middle, on made-up lots, whatever it says of itself)
        sd["shift_m"] = max(sd["shift_m"], 0.30)
    tell(f"SURE TO {sd['shift_m'] / IN:.1f} in across, {sd['turn_deg']:.2f} deg of turn, {sd['height_m'] / IN:.1f} in of height AT THE BEST (the rms of the answers above, the ground's own shift left out of it: what they all share does not show). Anything held to the map carries that.")
    # the tilt again, by a witness that is not the lidar: walls stand upright, so their mean lean is the twin's own tilt
    if len(nf) >= 3:
        n, w = T.f["normal"], np.sqrt(T.f["half_l"] * T.f["half_h"] ** 3)                       # (a low wall's lean is hardly known: by how well its height tells it)
        r = np.ones(len(n))
        for _ in range(10):
            g = np.linalg.solve((n[:, [0, 2]] * (w * r)[:, None] ** 2).T @ n[:, [0, 2]] + 1e-6 * np.eye(2), (n[:, [0, 2]] * (w * r)[:, None] ** 2).T @ -n[:, 1])
            r = np.sqrt(1 / np.maximum(1, np.abs(n[:, [0, 2]] @ g + n[:, 1]) / 0.006))
        up = M[2, :3] / M[2, 1]
        diff = math.degrees(math.hypot(up[0] - g[0], up[2] - g[1]))
        tell(f"THE TILT the ground asks for: {tilt:.2f} deg; the walls' own mean lean says {math.degrees(math.hypot(*g)):.2f}; the two stand {diff:.2f} deg apart ({'agreed' if diff <= 0.3 else 'NOT AGREED: over 0.3'}).")
    if "size" in f:
        z, e = f["size"]
        tell(f"SIZE, said and not used: the lidar's over the twin's {z:.4f}, give or take {2 * e:.4f}{' (it cannot tell)' if e > 0.01 else '; MORE THAN ITS DOUBT, so what is left over above, and the tilt, hold some of it' if abs(z - 1) > max(0.01, 3 * e) else ''}.")
    if gps:
        G = matrix(gps["theta"], (0, 0), 0, (0, 0), np.zeros(3))
        G[0, 3], G[1, 3] = gps["tx"], gps["ty"]
        g = apart(M, G, T.g)[0]
        tell(f"THE WALK'S OWN GPS, a check only: {g / FT:.0f} ft and {abs(turned(M, G)):.0f} deg away; it is good to about {gps.get('searchM', 12) / FT:.0f} ft and {gps.get('searchDeg', 30):.0f} deg: {'agrees' if g < 2 * gps.get('searchM', 12) and abs(turned(M, G)) < 1.5 * gps.get('searchDeg', 30) + 5 else 'DOES NOT AGREE'}.")
    return dict(M=M, ok=bool(ok), sd=sd, halves=halves, size=f.get("size"), ahead=ahead, said=said, tilt=tilt, facts=f)


def write_map(path, R):
    flat = lambda M: [round(float(v), 8) for v in np.asarray(M).ravel()]
    json.dump(dict(v=1, M=flat(R["M"]), ok=R["ok"], sd=R.get("sd", {}), halves=[dict(h, M=flat(h["M"])) for h in R.get("halves", [])], size=R["size"][0] if R.get("size") else None,
                   what="[x, y, z, 1] of the twin to [east, north, up (the lidar's metres), 1] of the map's local metres, row by row", said=R["said"]), open(path, "w"), indent=1)


def main():
    a = sys.argv[1:]
    if "--selftest" in a:
        return selftest()
    inp = None
    if "--input" in a:
        i = a.index("--input")
        inp = a[i + 1]
        del a[i:i + 2]
    if len(a) != 3:
        print(__doc__)
        return 2
    gps = (json.load(open(inp)).get("gps") if inp and os.path.exists(inp) else None)
    X = np.fromfile(a[1], "<f4").reshape(-1, 6).astype(np.float64)
    say(f"THE LIDAR READ: {len(X):,} returns, {int((X[:, 4] == 2).sum()):,} of them ground.")
    if (X[:, 4] == 2).sum() < 500:
        write_map(a[2], dict(M=np.eye(4), ok=False, said=[f"NOT PLACED: the lidar file holds {int((X[:, 4] == 2).sum())} ground returns (class 2)."]))
        say("NOT PLACED: under 500 ground returns.")
        return 0
    write_map(a[2], place(Twin(a[0]), Lidar(X), gps))
    say("KEPT: the placing (private).")
    return 0


# ------------------------------------------------------------------ the made-up lot

def made_up_lot(d, seed=0, tilt=0.2, relief=0.5, houses=True, trunks=True, sides="NESW", size=1.0, own=2, wrong=0.0):
    """A lot whose placing is known: rolling ground falling 10%, a house and a shed whose roofs reach past their walls (1.5
    ft at the eaves, 1 at the ends), four like them next door, ten trunks clear of each other among shrubs; the lidar's
    returns (6 a square metre, its ground 2 in off in patches) and the clean twin of it. own: how many of the buildings
    the twin saw. wrong: its walls each turned by so many degrees and its trunks 10 in that much off. -> the true 4 x 4."""
    rng = np.random.default_rng(seed)
    patch = [(rng.normal(0, 1, 2), rng.uniform(0, 6.28)) for _ in range(24)]
    wav = lambda e, n, l, k: sum(np.sin((e * w[0] + n * w[1]) / l * 2 + p) for w, p in patch[k:k + 8]) / 2
    h = lambda e, n: 100 + 0.10 * e * (relief > 0) + relief * wav(e, n, 14, 0)
    true = matrix(rng.uniform(0, 6.28), rng.uniform(-12, 12, 2), 100.0, np.radians(tilt) * np.array([math.cos(1), math.sin(1)]), np.array([3.0, 0.4, -2.0]))
    inv = np.linalg.inv(true)
    X, F, trunk = [], [], []
    N = int(6 * 160 * 160)
    G = rng.uniform(-80, 80, (N, 2))
    shed = []
    if houses:
        for e, n, az, a, b, wall, over in ((4, 6, 25, 12, 8, 2.8, 0.45), (-14, -9, -10, 5, 4, 2.2, 0.25), (48, 5, 40, 12, 8, 2.8, 0.45), (-50, 20, 25, 11, 8, 2.8, 0.4), (10, -52, 10, 13, 9, 3, 0.5), (5, 55, 80, 12, 8, 2.8, 0.45)):
            c, s = math.cos(math.radians(az)), math.sin(math.radians(az))
            shed.append((np.array([e, n]), np.array([[c, s], [-s, c]]), a / 2, b / 2, h(e, n), wall, over))
    kind = np.zeros(N)
    z = np.full(N, np.nan)
    for c, R, a, b, base, wall, over in shed:                                          # a gable: its ridge along the longer way
        q = (G - c) @ R.T
        k = (np.abs(q[:, 0]) < a + over * 0.7) & (np.abs(q[:, 1]) < b + over)
        z[k] = base + wall + 0.15 + 0.5 * (b + over - np.abs(q[k, 1]))
    roof = np.isfinite(z)
    col = np.floor(G + 0.3).astype(int)
    many = np.zeros((170, 170), int)
    np.add.at(many, (col[roof, 0] + 85, col[roof, 1] + 85), 1)
    kind[roof & (many[col[:, 0] + 85, col[:, 1] + 85] >= 3)] = 1
    g = ~roof
    X.append(np.stack([G[g, 0], G[g, 1], h(G[g, 0], G[g, 1]) + 0.036 * wav(G[g, 0], G[g, 1], 3, 8) + rng.normal(0, 0.02, g.sum()), 0 * G[g, 0], 0 * G[g, 0] + 2, 0 * G[g, 0]], 1))
    X.append(np.stack([G[roof, 0], G[roof, 1], z[roof] + rng.normal(0, 0.02, roof.sum()), 0 * z[roof], 0 * z[roof] + 1, kind[roof]], 1))
    if houses:                                                                         # a tree over a corner of the house: its returns stand over the roof's
        c, R, a, b, base, wall, _ = shed[0]
        q = np.stack([rng.uniform(a - 3.5, a + 2, 160), rng.uniform(b - 3.5, b + 2, 160)], 1)
        X.append(np.stack([*(q @ R + c).T, base + rng.uniform(4.5, 9, 160), 0 * q[:, 0], 0 * q[:, 0] + 1, 0 * q[:, 0] + 1], 1))
    if trunks:
        while len(trunk) < 10:
            p = rng.uniform(-24, 24, 2)
            if all(np.hypot(*(p - q)) > 5 for q in trunk) and all(np.hypot(*(p - s[0])) > 11 for s in shed[:2]):
                trunk.append(p)
        for p in trunk + [rng.uniform(-70, 70, 2) for _ in range(60)]:
            k = rng.integers(3, 7)
            y = rng.uniform(0.5, 2.3, k)
            X.append(np.stack([p[0] + rng.normal(0, 0.12, k), p[1] + rng.normal(0, 0.12, k), h(*p) + y, 0 * y, 0 * y + 1, 0 * y + 2], 1))
            r = rng.normal(0, 1.6, (60, 2))
            X.append(np.stack([p[0] + r[:, 0], p[1] + r[:, 1], h(*p) + rng.uniform(4, 12, 60), 0 * r[:, 0], 0 * r[:, 0] + 1, 0 * r[:, 0] + 2], 1))
    X = np.concatenate(X)
    X[:, :2] *= size
    # the twin of it: its squares, walls and trunks, each a little off
    ix, iz = (q.ravel() for q in np.meshgrid(np.arange(-95, 96), np.arange(-95, 96)))
    x, zz = (ix + 0.5) * SQ + 3, (iz + 0.5) * SQ - 2
    ix, iz = np.floor(x / SQ).astype(int), np.floor(zz / SQ).astype(int)
    x, zz = (ix + 0.5) * SQ, (iz + 0.5) * SQ

    def drop(x, zz):
        y = np.zeros(len(x))
        for _ in range(6):
            q = laid(true, np.stack([x, y, zz], 1))
            y = y + h(q[:, 0], q[:, 1]) - q[:, 2]
        return y, q
    y, q = drop(x, zz)
    keep = (wav(q[:, 0], q[:, 1], 9, 16) > -0.3) & (np.hypot(q[:, 0], q[:, 1]) < 29) & ~np.any([(np.abs((q[:, :2] - c) @ R.T) < [a, b]).all(1) for c, R, a, b, *_ in shed[:2]] + [np.zeros(len(x), bool)], 0)
    gx, gz = ((drop(x + 0.1, zz)[0] - y) / 0.1, (drop(x, zz + 0.1)[0] - y) / 0.1)
    y = y + 0.032 * wav(q[:, 0], q[:, 1], 5, 4)
    n = int(keep.sum())
    parts = dict(g=dict(ix=ix[keep], iz=iz[keep], y=y[keep], gx=gx[keep], gz=gz[keep], judges=np.full(n, TC.BIT["placing"], np.uint32), fold=np.zeros(n, int), step=np.zeros(n, bool)))
    C = []
    for c, R, a, b, base, wall, over in shed[:own]:
        for side, nn, half, out in (("N", [0, 1], a, b), ("S", [0, -1], a, b), ("E", [1, 0], b, a), ("W", [-1, 0], b, a)):
            if side not in sides:
                continue
            p = np.array(nn) @ R
            mid = laid(inv, np.r_[c + p * (out + rng.normal(0, 0.02)), base + wall / 2][None])[0]
            q = np.r_[p, rng.normal(0, 0.003)]
            if wrong:
                w = math.radians(rng.normal(0, wrong))
                q = np.r_[p[0] * math.cos(w) - p[1] * math.sin(w), p[0] * math.sin(w) + p[1] * math.cos(w), q[2]]
            nr, al, up = TC.frame_of(inv[:3, :3] @ q)
            nu, nv = int(2 * half / SQ), int(wall / SQ)
            C.append((np.full(nu * nv, len(F)), np.repeat(np.arange(nu), nv), np.tile(np.arange(nv), nu)))
            F.append(dict(centre=mid, normal=nr, along=al, up=up, half_l=nu * SQ / 2, half_h=nv * SQ / 2, nu=nu, nv=nv, judges=TC.BIT["placing"], fold=0))
    if F:
        parts["f"] = {k: np.array([f[k] for f in F]) for k in F[0]}
        parts["c"] = dict(zip(("face", "cu", "cv"), (np.concatenate(c) for c in zip(*C))))
        parts["c"]["state"] = np.full(len(parts["c"]["face"]), TC.FACE)
    if trunks:
        foot = laid(inv, np.array([[*p, h(*p)] for p in trunk])) + rng.normal(0, 0.03 + 0.25 * wrong, (10, 3))
        parts["t"] = dict(foot=foot, dir=np.tile(inv[:3, 2], (10, 1)), judges=np.full(10, TC.BIT["placing"], np.uint32), fold=np.zeros(10, int), prov=np.ones(10, int))
    os.makedirs(d, exist_ok=True)
    TC.write_clean(os.path.join(d, "clean.npz"), parts, {})
    X.astype("<f4").tofile(os.path.join(d, "sky-points.bin"))
    return true


def selftest():
    top, turn = tempfile.mkdtemp(), []

    def go(**k):
        d = os.path.join(top, str(len(os.listdir(top))))
        true = made_up_lot(d, **k)
        T, L = Twin(os.path.join(d, "clean.npz")), Lidar(np.fromfile(os.path.join(d, "sky-points.bin"), "<f4").reshape(-1, 6).astype(float))
        R = place(T, L)
        write_map(os.path.join(d, "map.json"), R)
        a = apart(R["M"], true, T.g)
        up = math.degrees(math.acos(min(1.0, float(R["M"][2, :3] @ true[2, :3]))))
        g = fit_ground(T, L, true, shift=True)
        turn.append((abs(math.degrees(g[0][5])), math.degrees(g[3])))
        print(f"  made up {k}: {a[0] / IN:.1f} in across, {abs(turned(R['M'], true)):.2f} deg, {a[1] / IN:.1f} in high, {up:.2f} deg of tilt from the truth; settled {R['ok']}", flush=True)
        return R, a[0], abs(turned(R["M"], true)), a[1], up, d
    try:
        R, a, t, h, up, d = go(seed=1)
        assert R["ok"] and a < 6 * IN and t < 0.4 and h < 1.5 * IN and up < 0.1, "a lot with everything on it"
        assert a < 3 * R["sd"]["shift_m"] and abs(R["tilt"] - 0.2) < 0.1
        J = json.load(open(os.path.join(d, "map.json")))
        assert np.allclose(np.array(J["M"]).reshape(4, 4), R["M"], atol=1e-6) and len(J["halves"]) == 2 and not set(J["halves"][0]["faces"]) & set(J["halves"][1]["faces"])
        assert abs(R["size"][0] - 1) < 0.012, "a size that is not there"
        # the house seen from three sides only: its reach must not be taken for a shift; and no tilt: none found
        R, a, t, h, up, d = go(seed=3, sides="NEW", tilt=0.0)
        assert R["ok"] and a < 8 * IN, "an overhang taken for a shift"
        assert R["tilt"] < 0.1, f"a tilt that is not there: {R['tilt']:.2f}"
        # the lidar 3% larger: said, never used; and the spread of the answers owns up to it
        R, a, t, h, up, d = go(seed=1, size=1.03)
        assert R["ok"] and abs(R["size"][0] - 1.03) < 0.012 and abs(np.linalg.det(R["M"][:3, :3]) - 1) < 1e-6 and R["sd"]["shift_m"] > 5 * IN, f"size {R['size']}"
        # a flat lawn with nothing on it can stand anywhere: it must not be called settled
        R, *_ = go(seed=5, relief=0.0, houses=False, trunks=False)
        assert not R["ok"], "a bare flat lawn called settled"
        # what the ground says of the turn is known to be worth little where it is worth little (the checker's: one house and two trunks were turned 0.8 deg wrong while rolling ground knew it to 0.2)
        assert all(a < 1.5 * math.hypot(math.degrees(GROUND_TURN), b) for a, b in turn[:2]) and turn[3][1] > 2.5 * max(turn[0][1], turn[1][1]), f"the ground's own turn, off and said, deg: {turn}"
        print("tune_onmap: ok")
        return 0
    finally:
        shutil.rmtree(top, ignore_errors=True)


if __name__ == "__main__":
    sys.exit(main())
