"""
WHAT THE TWIN SAW OF EACH CELL OF THE FUSED MODEL (core session, 2026-12-23; docs/TWIN-TUNING.md, M0, the scorecard).

The shade map reads one thing, the fused model (public/shade/fuse.js): half-metre squares in layers a metre high. To say
whether what the walks put into it or took out of it is right, each of those cells is looked up in the twin's own evidence:
how many different lines of sight the two captures' depth pictures had through it with nothing in the way, how many
separate passes were stopped in it, how often they could not say, and how much of it lies in a wall, a deck or a trunk of
the clean twin. From those one of four answers:

    PLANT   two separate passes or more were stopped in it, away from every known wall, deck and ground (so: something
            stands there that is none of those: a crown, a shrub, a trunk)
    BUILT   a tenth of it or more is a wall or a deck of the clean twin, or it is inside a building's walls and nobody
            looked through it
    EMPTY   8 m or more of different lines of sight went through it, none was stopped, and at most 40% could not say
    -       not known; ev-why says why (never looked at, too few lines, one pass only stopped, could not say, at the ground, set aside)

WHY 8 METRES (the review of 2026-12-23): in the sparsest quarter of bare crowns a line is stopped 0.58 times a metre
(docs/SCAN-PLAN.md 62), so half a metre of real crown lets 1 line through 75% of the time, 10 lines 6%, 16 lines 1%. Two
frames a quarter second apart are one line, so lines are counted by camera places 0.5 m or more apart (the air grid's
`lines`), and a cell half a metre across gets 0.5 m for each. Whether that is enough HERE is measured, not assumed: cells
one capture was stopped in twice are asked of the other capture alone, and how often it calls them empty is printed.

A GAP IS NOT SEEN, NEVER EMPTY. And the twin's place on the map is itself a few inches uncertain, so everything is done
again with the twin slid one cell to each side: a cell whose answer turns into another is marked (ev-flip), not sure.

    python -I scan/tools/tune_evidence.py <grid dir> <air-locked.npz> <air-second.npz|-> <clean.npz|-> <twin-map.json> <out dir>
           [--walks walk-*.npz ...] [--aside aside.json] [--need 8] [--unsaid 0.4] [--shift 0.5] [--anyway]
    python -I scan/tools/tune_evidence.py --selftest

The grid dir is `node scan/tools/tune-score.mjs grid`'s. --aside: whole things that changed between the walks and the
captures (a car, bins, a pile), told from the photos and never from an error: {"things": [{"what": "car", "x": [a, b],
"z": [c, d]}, ...]} in the twin's metres; every cell over one is "not known". Run once with and once without. Writes evidence.json and flat files, a cell and layer at
(r * w + c) * nz + l as in the grid: ev-verdict.u8, ev-flip.u8, ev-why.u8, ev-stops.u8 (passes), ev-lines.f32 (metres of
different line), ev-unsaid.u8 (percent), ev-fill.u8 (sixteenths of the cell something was seen in), ev-built.u8 and
ev-trunk.u8 (percent of it), and a square at r * w + c: ev-ground.f32 (the clean twin's ground, the lidar's metres),
ev-foot.u8 (percent within a building's walls and 6 in), ev-zone.u16, ev-fold.u8, ev-near.f32 (metres to the nearest
place a walk's phone stood, with --walks). PRIVATE files. The log holds counts and shares only, and nothing of fold 3.
"""
import argparse
import json
import os
import sys
import time
import zlib

import numpy as np
from numba import njit, prange

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

FT = 0.3048
NONE, PLANT, BUILT, EMPTY = 0, 1, 2, 3
WHY = ("", "never looked at", "too few lines through it", "one pass only was stopped in it", "too many could not say", "at the ground, against a wall or a deck, in a building looked through, or rubbed out", "set aside: the world changed there")
LOCK = 3                  # the lock box's fold (docs/TWIN-TUNING.md section 5)
GRASS_M = 0.5             # nothing under this stops light (public/shade/canopy.js), so nothing under it is judged
BUILT_SHARE = 0.10        # of a cell in a wall or a deck: a wall 5 in thick through a half-metre cell is a quarter of it
TRUNK_SHARE = 0.05
BESIDE_M = 0.25           # this near a wall or a deck a stop may be the wall's own (the depth's spread, 10 in)
LINE_M = 0.5              # what one line of sight through a half-metre cell is worth
FREE, WALL, DECK, TRUNK, BESIDE, RUBBED, BY_DECK = 0, 1, 2, 3, 4, 5, 6      # what a cube of the air grid lies in
T0 = time.time()


def say(s):
    print(f"[{time.time() - T0:4.0f} s] {s}"[:890], flush=True)


def fold_of(x, z):
    """The tile (8 m) of a place in the twin and its fold (docs/TWIN-TUNING.md section 5; the same as tune_clean.fold_of)."""
    t = np.stack([np.floor(np.asarray(x, float) / 8), np.floor(np.asarray(z, float) / 8)], -1).reshape(-1, 2).astype(np.int64)
    u, inv = np.unique(t, axis=0, return_inverse=True)
    f = np.array([zlib.crc32(f"tt1:{a}:{b}".encode()) % 4 for a, b in u], np.uint8)
    return inv.ravel(), f[inv.ravel()], len(u)


# ------------------------------------------------------------------ the clean twin's things, as cubes of the air grid

def paint_faces(lab, o, cell, F, cu, cv, of):
    """Each drawn square foot of a wall into the cubes: 6 in behind its face to 2 in before it is the wall, 10 in either
    way is beside it."""
    dims, d = np.array(lab.shape), 0.7 * cell
    uu = np.arange(d / 2, FT + d / 2, d)
    dd = np.arange(-BESIDE_M, BESIDE_M + d / 2, d)
    U, V, D = (a.ravel() for a in np.meshgrid(uu, uu, dd, indexing="ij"))
    core = (D > -0.15) & (D < 0.05)
    low = F["centre"] - F["along"] * F["half_l"][:, None] - F["up"] * F["half_h"][:, None]
    for want, which in ((BESIDE, ~core), (WALL, core)):                  # the wall itself last, so it is not painted over
        for a in range(0, len(of), 4096):
            k = of[a:a + 4096]
            P = (low[k][:, None] + (cu[a:a + 4096, None] * FT + U[None, which])[..., None] * F["along"][k][:, None]
                 + (cv[a:a + 4096, None] * FT + V[None, which])[..., None] * F["up"][k][:, None] + D[None, which][..., None] * F["normal"][k][:, None]).reshape(-1, 3)
            i = np.floor((P - o) / cell).astype(np.int64)
            i = i[((i >= 0) & (i < dims)).all(1)]
            lab[i[:, 0], i[:, 1], i[:, 2]] = want


def paint_flat(lab, o, cell, xz, y, what=2):
    """A deck's boards or a roof's piece, square foot by square foot: 6 in under the surface to 2 in over it is the thing,
    10 in either way beside it, and the first 4 in of that is marked apart (BY_DECK, see judge). `what` BESIDE: a raised
    thing nobody can name, so nothing is said of what is on it."""
    dims, d = np.array(lab.shape), 0.7 * cell
    g, h = np.arange(d / 2, FT, d), np.arange(-BESIDE_M, BESIDE_M + d / 2, d)
    X, Y, Z = (a.ravel() for a in np.meshgrid(g, h, g, indexing="ij"))
    core = (Y > -0.15) & (Y < 0.05)
    by = ~core & (Y < 0.15)
    for want, which in ((BESIDE, ~core & ~by), (BY_DECK if what == DECK else BESIDE, by), (what, core)):
        P = np.stack([xz[:, None, 0] + X[None, which] - FT / 2, y[:, None] + Y[None, which], xz[:, None, 1] + Z[None, which] - FT / 2], -1).reshape(-1, 3)
        i = np.floor((P - o) / cell).astype(np.int64)
        i = i[((i >= 0) & (i < dims)).all(1)]
        lab[i[:, 0], i[:, 1], i[:, 2]] = want


def paint_trunks(lab, o, cell, T):
    dims, d = np.array(lab.shape), 0.7 * cell
    for f, v, a, b, r in zip(T["foot"], T["dir"], T["h0"], T["h1"], T["r"]):
        g = np.arange(-r, r + d, d)
        X, Z, H = (q.ravel() for q in np.meshgrid(g, g, np.arange(a, b, d), indexing="ij"))
        k = X ** 2 + Z ** 2 <= max(r, 0.6 * cell) ** 2
        P = f + H[k, None] * v / v[1] + np.stack([X[k], 0 * X[k], Z[k]], 1)
        i = np.floor((P - o) / cell).astype(np.int64)
        i = i[((i >= 0) & (i < dims)).all(1)]
        lab[i[:, 0], i[:, 1], i[:, 2]] = TRUNK


@njit(parallel=True, cache=False)
def _inside(px, pz, s0, s1, nx, nz, top, reach, rays):
    """For places on the ground: from each, `rays` level looks; the nearest wall each meets is seen from behind or before.
    Inside a building nearly every look meets a wall's BACK, and backs that face different ways."""
    n, m = len(px), len(nx)
    ins, tops = np.zeros(n, np.uint8), np.zeros(n, np.float32)
    for q in prange(n):
        back = front = 0
        a0, two, tsum = -10.0, False, 0.0
        for k in range(rays):
            t = 2 * np.pi * (k + 0.5) / rays
            dx, dz = np.cos(t), np.sin(t)
            best, bi = reach, -1
            for i in range(m):
                ex, ez = s1[i, 0] - s0[i, 0], s1[i, 1] - s0[i, 1]
                den = dx * ez - dz * ex
                if abs(den) < 1e-9:
                    continue
                wx, wz = s0[i, 0] - px[q], s0[i, 1] - pz[q]
                along, u = (wx * ez - wz * ex) / den, (wx * dz - wz * dx) / den
                if 0 < along < best and 0 <= u <= 1:
                    best, bi = along, i
            if bi < 0:
                continue
            if nx[bi] * dx + nz[bi] * dz > 0:
                back += 1
                tsum += top[bi]
                a = np.arctan2(nz[bi], nx[bi])
                if a0 < -9:
                    a0 = a
                elif abs(np.arctan2(np.sin(a - a0), np.cos(a - a0))) > 0.8:
                    two = True
            else:
                front += 1
        if two and back >= 0.375 * rays and back >= 3 * front:
            ins[q] = 1
            tops[q] = tsum / back
    return ins, tops


def footprint(F, cu, cv, of, ground_at, grid_xz, reach=15.0):
    """Which of the places grid_xz (n,2) lie within a building's walls, and how high those walls reach there (twin y).
    Only walls 5 ft or more over the ground and 2 ft or more long are asked: a retaining wall or a fence is no building
    (a fence is two faces, both seen from before)."""
    m = len(F["centre"])
    if not m:
        return np.zeros(len(grid_xz), bool), np.zeros(len(grid_xz), np.float32)
    u0, u1, v1 = np.full(m, np.inf), np.full(m, -np.inf), np.full(m, -np.inf)
    np.minimum.at(u0, of, cu * FT); np.maximum.at(u1, of, (cu + 1) * FT); np.maximum.at(v1, of, (cv + 1) * FT)
    low = F["centre"] - F["along"] * F["half_l"][:, None] - F["up"] * F["half_h"][:, None]
    k = np.isfinite(u0) & (u1 - u0 >= 2 * FT) & (np.abs(F["normal"][:, 1]) < 0.5)
    top = low[:, 1] + np.where(k, v1, 0) * F["up"][:, 1]
    g = ground_at(F["centre"][:, [0, 2]])
    k &= np.where(np.isfinite(g), top - g > 5 * FT, True)
    if not k.any():
        return np.zeros(len(grid_xz), bool), np.zeros(len(grid_xz), np.float32)
    s0, s1 = (low[k] + F["along"][k] * (e[k, None] + p) for e, p in ((u0, -0.15), (u1, 0.15)))      # corners closed over 6 in
    nl = np.hypot(F["normal"][k, 0], F["normal"][k, 2])
    ends = np.concatenate([s0, s1])[:, [0, 2]]
    near = ((grid_xz >= ends.min(0)) & (grid_xz <= ends.max(0))).all(1)
    ins, t = np.zeros(len(grid_xz), np.uint8), np.zeros(len(grid_xz), np.float32)
    ins[near], t[near] = _inside(grid_xz[near, 0].astype(np.float64), grid_xz[near, 1].astype(np.float64), s0[:, [0, 2]], s1[:, [0, 2]], F["normal"][k, 0] / nl, F["normal"][k, 2] / nl, top[k].astype(np.float64), reach, 32)
    return ins.astype(bool), t


# ------------------------------------------------------------------ the air grids, read into the fused cells

@njit(parallel=True, cache=False)
def _lines(east, north, z0, dz, nz, B, o, cell, lines, thr, hit, uns, lab, gref, zs):
    """For each fused cell, the free cubes of the air grid under 5 x 5 x zs places in it: the mean number of different lines
    through one, the share with any, the mean passes through, stopped and unsaid; how much of the cell is wall or deck, and
    trunk, or right by a deck. (Read cell by cell, not cube by cube: every cell has the same number of places, however the two grids lie.)"""
    H, W = len(north), len(east)
    nx, ny, nzz = lines.shape
    L, C, Fr, Wa, Tr, By = np.zeros((H, W, nz), np.float32), np.zeros((H, W, nz), np.float32), np.zeros((H, W, nz), np.float32), np.zeros((H, W, nz), np.float32), np.zeros((H, W, nz), np.float32), np.zeros((H, W, nz), np.float32)
    Pt, Ps, Pu = np.zeros((H, W, nz), np.float32), np.zeros((H, W, nz), np.float32), np.zeros((H, W, nz), np.float32)
    N = 25 * zs
    for r in prange(H):
        for c in range(W):
            # a column whose middle is well off the grid is passed over
            g = gref[r, c]
            xm = B[0, 0] * east[c] + B[0, 1] * north[r] + B[0, 2] * g + B[0, 3]
            zm = B[2, 0] * east[c] + B[2, 1] * north[r] + B[2, 2] * g + B[2, 3]
            if xm < o[0] - 1 or zm < o[2] - 1 or xm > o[0] + nx * cell + 1 or zm > o[2] + nzz * cell + 1:
                continue
            for l in range(nz):
                sl = st = sh = su = 0.0
                nf = nc = nw = nt = nb = 0
                for a in range(5):
                    e = east[c] + (a - 2) * 0.1
                    for b in range(5):
                        n = north[r] + (b - 2) * 0.1
                        for q in range(zs):
                            u = z0 + (l + (q + 0.5) / zs) * dz
                            i = int(np.floor((B[0, 0] * e + B[0, 1] * n + B[0, 2] * u + B[0, 3] - o[0]) / cell))
                            j = int(np.floor((B[1, 0] * e + B[1, 1] * n + B[1, 2] * u + B[1, 3] - o[1]) / cell))
                            k = int(np.floor((B[2, 0] * e + B[2, 1] * n + B[2, 2] * u + B[2, 3] - o[2]) / cell))
                            if i < 0 or j < 0 or k < 0 or i >= nx or j >= ny or k >= nzz:
                                continue
                            w = lab[i, j, k]
                            if w == 1 or w == 2:
                                nw += 1
                            elif w == 3:
                                nt += 1
                            elif w == 6:
                                nb += 1
                            if w != 0 or u < g + 0.5:
                                continue
                            nf += 1
                            v = lines[i, j, k]
                            sl += v
                            if v:
                                nc += 1
                            st += thr[i, j, k]
                            sh += hit[i, j, k]
                            su += uns[i, j, k]
                Fr[r, c, l] = nf / N
                Wa[r, c, l] = nw / N
                Tr[r, c, l] = nt / N
                By[r, c, l] = nb / N
                if nf:
                    L[r, c, l] = sl / nf
                    C[r, c, l] = nc / nf
                    Pt[r, c, l], Ps[r, c, l], Pu[r, c, l] = st / nf, sh / nf, su / nf
    return L, C, Pt, Ps, Pu, Fr, Wa, Tr, By


@njit(cache=False)
def _stops(ii, jj, kk, h, w, A, o, cell, e0, n0, z0, dz, H, W, nz, gref):
    """Each cube something was stopped in, put into its fused cell: the most passes stopped in any one cube of the cell (two
    cubes with a pass each may be the same pass, so they are not added), and which sixteenths of the cell were filled."""
    S = np.zeros((H, W, nz), np.uint8)
    F = np.zeros((H, W, nz), np.uint16)
    for q in range(len(ii)):
        if w[q] != 0 and w[q] != 3:
            continue
        x, y, z = o[0] + (ii[q] + 0.5) * cell, o[1] + (jj[q] + 0.5) * cell, o[2] + (kk[q] + 0.5) * cell
        e = A[0, 0] * x + A[0, 1] * y + A[0, 2] * z + A[0, 3]
        n = A[1, 0] * x + A[1, 1] * y + A[1, 2] * z + A[1, 3]
        u = A[2, 0] * x + A[2, 1] * y + A[2, 2] * z + A[2, 3]
        a, b, g = (e - e0) / 0.5, (n0 - n) / 0.5, (u - z0) / dz
        c, r, l = int(np.floor(a)), int(np.floor(b)), int(np.floor(g))
        if c < 0 or r < 0 or l < 0 or c >= W or r >= H or l >= nz or u < gref[r, c] + 0.5:
            continue
        if h[q] > S[r, c, l]:
            S[r, c, l] = h[q]
        F[r, c, l] |= np.uint16(1 << (int((a - c) * 2) + 2 * int((b - r) * 2) + 4 * min(3, int((g - l) * 4))))
    return S, F


def bits(a):
    a = a.astype(np.uint16)
    n = np.zeros(a.shape, np.uint8)
    for k in range(16):
        n += ((a >> k) & 1).astype(np.uint8)
    return n


class Capture:
    """One capture's air grid with the clean twin's things painted into it."""

    def __init__(self, path, T, name):
        z = np.load(path)
        self.name, self.o, self.cell = name, z["origin"].astype(np.float64), float(z["cell"])
        said = json.loads(str(z["said"])) if "said" in z.files else {}
        self.need, self.met = int(said.get("need", 2)), said.get("met")          # the passes through that its own calibration asks of empty air
        self.lines, self.thr, self.hit, self.uns = (z[k] for k in ("lines", "through", "hit", "unsaid"))
        assert tuple(int(v) for v in z["dims"]) == self.lines.shape == self.hit.shape, "the air grid's own size does not match its arrays"
        self.lab = np.zeros(self.lines.shape, np.uint8)
        for xz, y, what in ((T["raised_xz"], T["raised_y"], BESIDE), (T["roof"][:, [0, 2]], T["roof"][:, 1], DECK), (T["deck_xz"], T["deck_y"], DECK)):
            if len(y):
                paint_flat(self.lab, self.o, self.cell, xz, y, what)
        if len(T["of"]):
            paint_faces(self.lab, self.o, self.cell, T["face"], T["cu"], T["cv"], T["of"])
        if len(T["trunk"]["foot"]):
            paint_trunks(self.lab, self.o, self.cell, T["trunk"])
        # what the owner rubbed out is judged neither way (tune_witness.py marks it 255 unsaid)
        self.lab[self.uns == 255] = RUBBED
        i = np.floor((T["rubbed"] - self.o) / self.cell).astype(np.int64)
        i = i[((i >= 0) & (i < self.lab.shape)).all(1)]
        self.lab[i[:, 0], i[:, 1], i[:, 2]] = RUBBED
        for x, zz, r, y0 in T["pole"]:                                      # round a top that was made up nothing is said
            a, b = (np.arange(self.lab.shape[k]) * self.cell + self.o[k] + self.cell / 2 for k in (0, 2))
            u, w = np.nonzero(np.hypot(a[:, None] - x, b[None] - zz) < r)
            self.lab[u, max(0, int(np.ceil((y0 - self.o[1]) / self.cell))):, w] = RUBBED
        self.at = np.nonzero(self.hit)
        self.h, self.w = self.hit[self.at], self.lab[self.at]
        say(f"The {name} capture's air: {np.prod(self.lines.shape):,} cubes of {self.cell / 0.0254:.0f} in; {np.count_nonzero(self.thr) / self.thr.size:.0%} looked through, stopped in {len(self.h):,}, {np.count_nonzero(self.uns) / self.uns.size:.0%} with looks that could not say; {np.count_nonzero(self.lab):,} in or beside a wall, a deck or a trunk, or rubbed out. Its own calibration asks {self.need} passes{'' if self.met is None else ' and was met' if self.met else ' and WAS NOT MET'}.")

    def read(self, G, M, gref, dx=0.0, dy=0.0):
        """Its evidence on the fused cells with the twin slid by (dx, dy) metres on the map."""
        A = M[:3].copy()
        A[0, 3] += dx
        A[1, 3] += dy
        B = np.linalg.inv(np.vstack([A, [0, 0, 0, 1]]))[:3]
        zs = max(1, int(round(G["dz"] / 0.1)))
        L, C, Pt, Ps, Pu, Fr, Wa, Tr, By = _lines(G["east"], G["north"], G["z0"], G["dz"], G["nz"], B, self.o, self.cell, self.lines, self.thr, self.hit, self.uns, self.lab, gref, zs)
        S, F = _stops(*(a.astype(np.int32) for a in self.at), self.h, self.w, A, self.o, self.cell, G["east"][0] - 0.25, G["north"][0] + 0.25, G["z0"], G["dz"], len(G["north"]), len(G["east"]), G["nz"], gref)
        return dict(line=L * LINE_M, cover=C, thr=Pt, hit=Ps, uns=Pu, free=Fr, built=Wa, trunk=Tr, deck=By, stops=S, fill=F)


def judge(E, foot3, need, unsaid, passes=2):
    """The verdict, and why where there is none, from one capture's evidence or both captures' ([...])."""
    line, thr, hit, uns = (sum(e[k] for e in E) for k in ("line", "thr", "hit", "uns"))
    stops = np.minimum(sum(e["stops"].astype(np.uint16) for e in E), 255).astype(np.uint8)          # two captures are two passes
    cover, free, built, trunk, deck = (np.maximum.reduce([e[k] for e in E]) for k in ("cover", "free", "built", "trunk", "deck"))
    looks = thr + hit + uns > 0
    share = uns / np.maximum(thr + hit + uns, 1e-9)
    v, why = np.zeros(line.shape, np.uint8), np.full(line.shape, 2, np.uint8)

    def put(k, a, b):
        v[k], why[k] = a, b
    put(share > unsaid, NONE, 4)
    # half of the cell looked through at the least, and by two passes (or what the calibration asks) over most of it: a pass
    # is one answer, however many frames it has
    put((line >= need) & (cover >= 0.5) & (thr >= passes - 0.5) & (share <= unsaid), EMPTY, 0)
    # A DECK'S BOARDS BY THE LINE BETWEEN TWO LAYERS: an inch or two decides which of them they lie in, for the whole deck at
    # once, so the layer they just missed is not called empty (a true deck there would be false in every cell of it)
    put((v == EMPTY) & (deck > 0) & (built + deck >= BUILT_SHARE), NONE, 5)
    air = v == EMPTY
    put(~looks, NONE, 1)
    put(stops == 1, NONE, 3)
    put(stops >= 2, PLANT, 0)
    put(free < 0.25, NONE, 5)
    put(trunk >= TRUNK_SHARE, PLANT, 0)
    # inside a building by its walls, yet looked through from many places: the walls do not close there (a side nobody saw
    # lets the inside spill 6 ft into the yard), so neither is said
    put(foot3, BUILT, 0)
    put(foot3 & air & (stops == 0), NONE, 5)
    put(built >= BUILT_SHARE, BUILT, 0)
    return v, why, dict(line=line, stops=stops, unsaid=share, built=built, trunk=trunk, looks=looks)


# ------------------------------------------------------------------ the inputs

def read_grid(d):
    j = json.load(open(os.path.join(d, "grid.json")))
    G = dict(w=j["w"], h=j["h"], nz=j["nz"], z0=float(j["z0"]), dz=float(j["dz"]))
    G["east"], G["north"] = (np.fromfile(os.path.join(d, f"grid-{k}.f32"), "<f4").astype(np.float64) for k in ("east", "north"))
    G["ground"] = np.fromfile(os.path.join(d, "grid-ground.f32"), "<f4").reshape(j["h"], j["w"]).astype(np.float64)
    ok = len(G["east"]) == j["w"] and len(G["north"]) == j["h"] and abs(G["east"][-1] - G["east"][0] - 0.5 * (j["w"] - 1)) < 0.1 and abs(G["north"][0] - G["north"][-1] - 0.5 * (j["h"] - 1)) < 0.1
    assert ok, "the grid's squares are not half a metre, east then south"
    return G


def nothing():
    z3 = np.zeros((0, 3))
    return dict(face=dict(centre=z3, normal=z3, along=z3, up=z3, half_l=np.zeros(0), half_h=np.zeros(0)), of=np.zeros(0, np.int64), cu=np.zeros(0, np.int64), cv=np.zeros(0, np.int64),
                **{f"{k}_xz": np.zeros((0, 2)) for k in ("ground", "sure", "deck", "raised")}, **{f"{k}_y": np.zeros(0) for k in ("ground", "sure", "deck", "raised")}, roof=z3, pole=np.zeros((0, 4)), rubbed=z3, trunk=dict(foot=z3, dir=z3, h0=np.zeros(0), h1=np.zeros(0), r=np.zeros(0)))


def things_of(path):
    """The clean twin's things, as this needs them: WHERE something built stands, to half a metre. The lock box is opened to
    lay them all (the files are private); nothing of it is printed here and tune-score.mjs leaves it out. Left out: phantom
    sheets, what was made up or rubbed out, and what only cameras carried by the app's motion saw (never a judge of place)."""
    import tune_clean as TC
    C = TC.Clean(path, box="lock box")
    t, T = C.T, nothing()
    if "f" in t:
        F, c = t["f"], t["c"]
        real = (F["mark"] != TC.PHANTOM) & np.isin(F["prov"], (1, 2, 3))
        k = np.isin(c["state"], (TC.FACE, TC.NOJUDGE, TC.HIDDEN)) & real[c["face"]]            # a window and what a shrub hides are wall too
        T["face"] = {q: F[q].astype(np.float64) for q in ("centre", "normal", "along", "up", "half_l", "half_h")}
        T["of"], T["cu"], T["cv"] = (c[q][k].astype(np.int64) for q in ("face", "cu", "cv"))
    if "g" in t:
        g = t["g"]
        ok, xz, y = np.isin(g["prov"], (1, 2, 3)), np.stack([(g["ix"] + 0.5) * FT, (g["iz"] + 0.5) * FT], 1), g["y"].astype(np.float64)
        k = ok & (g["kind"] == TC.GROUND)
        T["ground_xz"], T["ground_y"] = xz[k], y[k]
        k = np.zeros(len(y), bool)
        k[C.of("ground", "ground_height")["id"]] = True                                       # only these may JUDGE a height
        T["sure_xz"], T["sure_y"] = xz[k], y[k]
        k = ok & (g["kind"] == TC.DECK)
        T["deck_xz"], T["deck_y"] = xz[k], y[k]
        k = ok & (g["kind"] == TC.RAISED)
        T["raised_xz"], T["raised_y"] = xz[k], y[k]
    if "t" in t:
        k = np.isin(t["t"]["prov"], (1, 2, 3)) & (t["t"]["passes"] >= 2)
        T["trunk"] = {q: t["t"][q][k].astype(np.float64) for q in ("foot", "dir", "h0", "h1", "r")}
    if "p" in t:
        T["roof"] = t["p"]["c"].astype(np.float64)
    z = t.get("z", {})
    T["pole"], T["rubbed"] = z.get("pole", T["pole"]).reshape(-1, 4), (z["erased"] + 0.5) * TC.ERASE_VOX if len(z.get("erased", ())) else T["rubbed"]
    return T


def evidence(G, caps, T, M, need=8.0, unsaid=0.4, shift=0.5, walks=None, aside=None):
    """-> dict of the arrays written out (docstring at the top), and the lines said of them."""
    H, W, nz = G["h"], G["w"], G["nz"]
    inv = np.linalg.inv(M)
    # the ground every height is taken over: the clean twin's where it has it, the lidar's elsewhere; and the ground that may
    # judge the maps' (kept apart: a square seen by one pass is good enough to stand things on, not to judge by)
    def laid(xz, y):
        P = np.c_[xz[:, 0], y, xz[:, 1], np.ones(len(y))] @ M.T
        c, r = np.floor((P[:, 0] - G["east"][0]) / 0.5 + 0.5).astype(int), np.floor((G["north"][0] - P[:, 1]) / 0.5 + 0.5).astype(int)
        k = (c >= 0) & (r >= 0) & (c < W) & (r < H)
        n = np.bincount(r[k] * W + c[k], minlength=H * W)
        return np.where(n > 0, np.bincount(r[k] * W + c[k], P[k, 2], H * W) / np.maximum(n, 1), np.nan).reshape(H, W)
    gany, gmap = laid(T["ground_xz"], T["ground_y"]), laid(T["sure_xz"], T["sure_y"])
    E_, N_ = np.meshgrid(G["east"], G["north"])
    x4 = np.stack([E_, N_, np.where(np.isfinite(G["ground"]), G["ground"], np.nanmedian(G["ground"])), np.ones_like(E_)], -1) @ inv.T
    zid, fold, _ = fold_of(x4[..., 0].ravel(), x4[..., 2].ravel())
    use = (fold != LOCK).reshape(H, W)
    d = np.abs(gmap - G["ground"])[np.isfinite(gmap) & use]
    if len(d):
        say(f"The clean ground lies on {np.isfinite(gany).sum():,} fused squares, may judge on {len(d):,}; those lie {np.median(d) / 0.0254:.1f} in from the lidar's in the middle and {np.percentile(d, 80) / 0.0254:.1f} on 80% (a loose check of the placing).")
    gref = np.where(np.isfinite(gany), gany, G["ground"])
    gref = np.where(np.isfinite(gref), gref, 1e9)                                     # no ground known: nothing judged there
    # the building footprints, on places 0.25 m apart in the map (the middles of each square's quarters), and 6 in more
    q = np.array([-0.125, 0.125])
    eq, nq = (np.repeat(G["east"], 2) + np.tile(q, W)), (np.repeat(G["north"], 2) + np.tile(q[::-1], H))
    Eq, Nq = np.meshgrid(eq, nq)
    gq = np.repeat(np.repeat(np.where(gref < 1e8, gref, 0), 2, 0), 2, 1)
    Pq = np.stack([Eq, Nq, gq, np.ones_like(Eq)], -1).reshape(-1, 4) @ inv.T
    from scipy.spatial import cKDTree
    from scipy.ndimage import binary_dilation
    gt = cKDTree(T["ground_xz"]) if len(T["ground_y"]) else None

    def ground_at(xz):
        if gt is None:
            return np.full(len(xz), np.nan)
        d, i = gt.query(xz)
        return np.where(d < 3, T["ground_y"][np.minimum(i, len(T["ground_y"]) - 1)], np.nan)
    ins, top = footprint(T["face"], T["cu"], T["cv"], T["of"], ground_at, Pq[:, [0, 2]])
    ins, top = ins.reshape(2 * H, 2 * W), top.reshape(2 * H, 2 * W)
    wide = ins + 0.6 * (binary_dilation(ins, np.ones((3, 3), bool)) & ~ins)            # 6 in more all round: 0.6 of the next quarter, 10 in wide
    # a wall standing by itself (no closed building) is its own footprint
    if len(T["of"]):
        F, k = T["face"], T["of"]
        low = F["centre"][k] - F["along"][k] * F["half_l"][k][:, None] - F["up"][k] * F["half_h"][k][:, None]
        mid = np.concatenate([low + F["along"][k] * ((T["cu"] + s) * FT)[:, None] + F["normal"][k] * t for s in (0.25, 0.75) for t in (-0.2, -0.05)])
        p = np.c_[mid, np.ones(len(mid))] @ M.T
        c, r = np.floor((p[:, 0] - eq[0]) / 0.25 + 0.5).astype(int), np.floor((nq[0] - p[:, 1]) / 0.25 + 0.5).astype(int)
        k = (c >= 0) & (r >= 0) & (c < 2 * W) & (r < 2 * H)
        wide[r[k], c[k]] = 1
    foot = np.round(100 * wide.reshape(H, 2, W, 2).mean((1, 3))).astype(np.uint8)
    # inside a building, from the ground to the top of its walls, a cell is built (nobody saw in there)
    half = ins.reshape(H, 2, W, 2).mean((1, 3)) >= 0.5
    ttop = np.max(np.where(ins, top, -1e9).reshape(H, 2, W, 2), (1, 3))
    topm = (np.stack([x4[..., 0], np.where(half, ttop, 0), x4[..., 2], np.ones_like(E_)], -1) @ M.T)[..., 2]
    zmid = G["z0"] + (np.arange(nz) + 0.5) * G["dz"]
    foot3 = half[..., None] & (zmid[None, None] < topm[..., None]) & (zmid[None, None] > gref[..., None])
    if len(T["of"]):
        say(f"Within the walls the twin saw: {ins.sum() * 0.0625 * 10.764:,.0f} sq ft of building.")

    E = [c.read(G, M, gref) for c in caps]
    say("The fused cells read out of the air.")
    passes = max(c.need for c in caps)
    v, why, X = judge(E, foot3, need, unsaid, passes)
    # the twin slid a cell each way: an answer that turns into ANOTHER answer is not sure
    flip = np.zeros(v.shape, bool)
    if shift > 0:
        for dx, dy in ((shift, 0), (-shift, 0), (0, shift), (0, -shift)):
            v2, _, _ = judge([c.read(G, M, gref, dx, dy) for c in caps], foot3, need, unsaid, passes)
            flip |= (v2 != v) & (v2 != NONE) & (v != NONE)
        say(f"And again with the twin slid {shift:.2f} m each way.")
    if aside:
        k = np.zeros((H, W), bool)
        for t in aside:
            k |= (x4[..., 0] >= min(t["x"])) & (x4[..., 0] <= max(t["x"])) & (x4[..., 2] >= min(t["z"])) & (x4[..., 2] <= max(t["z"]))
        say(f"Set aside: {len(aside)} things, {k.sum() * 0.25 * 10.764:,.0f} sq ft.")
        v[k], why[k], flip[k] = NONE, 6, False
    report(G, gref, use, v, why, flip, X, E, caps, foot3, need, unsaid)
    fill = bits(np.bitwise_or.reduce([e["fill"] for e in E]))
    near = None
    if walks:
        C = [np.load(p)["C"] for p in walks]
        C = np.concatenate(C)
        C = C[np.isfinite(C).all(1)]
        p = np.c_[C, np.ones(len(C))] @ M.T
        near = cKDTree(p[:, :2]).query(np.stack([E_, N_], -1).reshape(-1, 2), workers=-1)[0].astype(np.float32)
        say(f"The paths of {len(walks)} walks: {len(C):,} places; {(near < 20 * FT).mean():.0%} of the grid lies within 20 ft of one.")
    return {"ev-verdict.u8": v, "ev-flip.u8": flip.astype(np.uint8), "ev-why.u8": why, "ev-stops.u8": X["stops"], "ev-lines.f32": X["line"].astype("<f4"), "ev-unsaid.u8": np.clip(100 * X["unsaid"], 0, 100).astype(np.uint8),
            "ev-fill.u8": fill, "ev-built.u8": np.clip(100 * X["built"], 0, 100).astype(np.uint8), "ev-trunk.u8": np.clip(100 * X["trunk"], 0, 100).astype(np.uint8),
            "ev-ground.f32": gmap.astype("<f4"), "ev-foot.u8": foot, "ev-zone.u16": zid.astype("<u2"), "ev-fold.u8": fold, **({"ev-near.f32": near} if near is not None else {})}


BANDS = ((0, 8), (8, 15), (15, 30), (30, 1e9))


def report(G, gref, use, v, why, flip, X, E, caps, foot3, need, unsaid):
    """What the twin can say, by height; and the test both ways of each capture by the other. The lock box left out."""
    zmid = G["z0"] + (np.arange(G["nz"]) + 0.5) * G["dz"]
    up = (zmid[None, None] - gref[..., None]) / FT
    say(f"WHAT THE TWIN CAN SAY ({need:g} m of different line for EMPTY, fold 3 left out). Of the cells some look reached, or that are a wall:")
    for a, b in BANDS:
        k = use[..., None] & (up >= a) & (up < b) & (X["looks"] | (v > 0))
        n = int(k.sum())
        if not n:
            continue
        s = [int((v[k] == q).sum()) for q in (PLANT, BUILT, EMPTY)]
        w = np.bincount(why[k], minlength=7)
        say(f"  {f'{a} ft and up' if b > 1e8 else f'{a}-{b} ft up'}: {n:,} cells; PLANT {s[0] / n:.0%}, BUILT {s[1] / n:.0%}, EMPTY {s[2] / n:.0%}; not known: {w[2] / n:.0%} too few lines, {w[3] / n:.0%} one pass only stopped, {w[4] / n:.0%} could not say, {w[5] / n:.0%} at the ground or a wall. {f'With the twin slid, {(flip[k] & (v[k] > 0)).sum() / max(1, (v[k] > 0).sum()):.0%} of the answers turn into another.' if flip.any() else ''}")
    if len(E) < 2:
        say("  One capture only: how often EMPTY is wrong cannot be measured here.")
        return
    for a, b in ((0, 1), (1, 0)):
        A, B = E[a], E[b]
        few = lambda e: (e["uns"] <= unsaid * (e["thr"] + e["hit"] + e["uns"])) & (e["thr"] + e["hit"] + e["uns"] > 0)
        ok = use[..., None] & (A["free"] >= 0.25) & (B["free"] >= 0.25) & ~foot3 & few(B) & (B["cover"] >= 0.5)
        known = ok & (A["stops"] >= 2)
        bits_ = []
        for t in (2, 4, 8, 16):
            k = known & (B["line"] >= t)
            bits_.append(f"{t} m {(B['stops'][k] == 0).mean():.1%} of {int(k.sum()):,}" if k.any() else f"{t} m none to ask")
        say(f"  HOW OFTEN EMPTY IS WRONG: cells the {caps[a].name} capture was stopped in twice or more, asked of the {caps[b].name} one alone; called empty at " + "; ".join(bits_) + " (under 1 in 100 at the mark is wanted).")
        clear = ok & (A["stops"] == 0) & (A["line"] >= need) & few(A) & (A["cover"] >= 0.5)
        n = int(clear.sum())
        if n:
            say(f"  AND PLANT: of {n:,} cells the {caps[a].name} capture alone calls empty, the {caps[b].name} one was stopped twice or more in {(B['stops'][clear] >= 2).mean():.1%}, once in {(B['stops'][clear] == 1).mean():.1%}.")


def run(grid, locked, second, clean, twin_map, out, walks=None, need=8.0, unsaid=0.4, shift=0.5, aside=None, anyway=False):
    G, on = read_grid(grid), json.load(open(twin_map))
    if on.get("ok") is False:                                                          # tune_onmap.py's own word on its answer
        say("THE PLACING OF THE TWIN ON THE MAP SAYS OF ITSELF THAT IT IS NOT TO BE TRUSTED" + (": gone on with, as asked." if anyway else "; stopped (--anyway goes on)."))
        if not anyway:
            raise SystemExit(1)
    M = np.array(on["M"], float).reshape(4, 4)
    size = np.cbrt(np.linalg.det(M[:3, :3]))
    assert 0.5 < size < 2 and M[2, 1] > 0.9 * size, "twin-map.json mirrors the yard, or its up is not up"
    say(f"THE TWIN ON THE FUSED GRID: {G['w']} x {G['h']} half-metre squares, {G['nz']} layers; the placing leans {np.degrees(np.arccos(np.clip(M[2, 1] / np.linalg.norm(M[2, :3]), -1, 1))):.2f} deg, size {size:.4f}.")
    T = things_of(clean) if clean and clean != "-" else nothing()
    say(f"The clean twin: {len(T['face']['centre'])} walls of {len(T['of']):,} sq ft, {len(T['ground_y']):,} sq ft of ground, {len(T['deck_y']):,} of deck, {len(T['trunk']['foot'])} trunks.")
    caps = [Capture(p, T, n) for p, n in ((locked, "locked"), (second, "second")) if p and p != "-"]
    A = evidence(G, caps, T, M, need, unsaid, shift, walks, json.load(open(aside))["things"] if aside else None)
    os.makedirs(out, exist_ok=True)
    for k, a in A.items():
        np.ascontiguousarray(a).tofile(os.path.join(out, k))
    json.dump(dict(v=1, w=G["w"], h=G["h"], nz=G["nz"], z0=G["z0"], dz=G["dz"], met=[c.met for c in caps], placed=on.get("ok"), need=need, unsaid=unsaid, shift=shift, captures=len(caps), footSqft=float((A["ev-foot.u8"] > 50).sum() * 0.25 * 10.764),
                   order="(r * w + c) * nz + l, the grid's", verdicts=["-", "PLANT", "BUILT", "EMPTY"], why=WHY, said=dict(need=need, unsaid=unsaid, shift=shift)), open(os.path.join(out, "evidence.json"), "w"))
    say(f"Written: {len(A)} files, {sum(a.nbytes for a in A.values()) / 1e6:.0f} MB.")
    return A


# ------------------------------------------------------------------ the selftest: the made-up yard of tune-score.mjs, looked at

@njit(parallel=True, cache=False)
def _look(cams, dirs, seed, occ, o, cell, far, thr, hit):
    """Every line from one pass's cameras, till something stops it: what it went through, less the last 10 in, and where."""
    nx, ny, nz = occ.shape
    st = cell * 0.5
    for a in prange(len(cams)):
        np.random.seed(seed + a)
        for b in range(len(dirs)):
            t, end = 0.0, far
            li, lj, lk = -1, -1, -1
            while t < far:
                t += st
                i, j, k = int((cams[a, 0] + t * dirs[b, 0] - o[0]) / cell), int((cams[a, 1] + t * dirs[b, 1] - o[1]) / cell), int((cams[a, 2] + t * dirs[b, 2] - o[2]) / cell)
                if i < 0 or j < 0 or k < 0 or i >= nx or j >= ny or k >= nz:
                    break
                if i == li and j == lj and k == lk:
                    continue
                li, lj, lk = i, j, k
                q = occ[i, j, k]
                if q == 1 or (q == 2 and np.random.random() < 0.35):          # a wall stops every line, a twig a third of them
                    hit[i, j, k] = True
                    break
            end = t - 0.25
            t = 0.0
            while t < end:
                i, j, k = int((cams[a, 0] + t * dirs[b, 0] - o[0]) / cell), int((cams[a, 1] + t * dirs[b, 1] - o[1]) / cell), int((cams[a, 2] + t * dirs[b, 2] - o[2]) / cell)
                if i >= 0 and j >= 0 and k >= 0 and i < nx and j < ny and k < nz:
                    thr[a, i, j, k] = True
                t += st


def yard_air(path, truth, M, seed, passes=6, each=10, cell=0.25, spoil=()):
    """An air grid of the made-up yard as one capture would give it: cubes of 10 in for speed."""
    rng, inv = np.random.default_rng(seed), np.linalg.inv(M)
    zg = truth["zg"]
    c = np.array([[e, n, u, 1] for e in (-22, 22) for n in (-22, 22) for u in (zg - 1, zg + 13)]) @ inv.T
    o = np.floor(c[:, :3].min(0) / cell) * cell
    dims = np.ceil((c[:, :3].max(0) - o) / cell).astype(int)
    P = np.stack([*np.meshgrid(*[o[k] + (np.arange(dims[k]) + 0.5) * cell for k in range(3)], indexing="ij"), np.ones(dims)], -1) @ M.T
    e, n, u = P[..., 0], P[..., 1], P[..., 2] - zg
    occ = (u < 0).astype(np.uint8)
    twig = np.random.default_rng(99).random(dims) < 0.35                       # the same twigs for both captures
    for t in truth["things"]:
        k = (e > t["e"][0]) & (e < t["e"][1]) & (n > t["n"][0]) & (n < t["n"][1]) & (u >= t["z"][0]) & (u < t["z"][1])
        occ[k] = 1 if t["kind"] == "wall" else 2 * twig[k]
    occ[(np.hypot(e + 13, n - 7) < 0.2) & (u >= 0) & (u < 3)] = 1                # a trunk
    thr, hit, lines = (np.zeros(dims, np.uint8) for _ in range(3))
    g = np.arange(12000) + 0.5
    ph, y = np.pi * (1 + 5 ** 0.5) * g, 1 - 2 * g / len(g)
    dirs = np.stack([np.cos(ph) * np.sqrt(1 - y * y), y, np.sin(ph) * np.sqrt(1 - y * y)], 1)
    for q in range(passes):
        a = 2 * np.pi * (np.arange(each) + rng.random()) / each
        cams = np.stack([9 * np.cos(a) + rng.normal(0, 0.5, each), 1 + 7.5 * np.sin(a) + rng.normal(0, 0.5, each), zg + rng.uniform(1.2, 2.0, each), np.ones(each)], 1) @ inv.T
        T, Hh = np.zeros((each, *dims), bool), np.zeros(dims, bool)
        _look(cams[:, :3], dirs, seed * 1000 + q * 100, occ, o, cell, 30.0, T, Hh)
        lines += T.sum(0).astype(np.uint8)
        hit += Hh
        thr += T.any(0) & ~Hh
    uns = np.zeros(dims, np.uint8)
    for kind, (e0, e1), (n0, n1), (a, b) in spoil:
        k = (e > e0) & (e < e1) & (n > n0) & (n < n1) & (u > a) & (u < b)
        uns[k] = 255 if kind == "rubbed" else 20
        if kind == "rubbed":
            thr[k] = hit[k] = lines[k] = 0
    np.savez(path, origin=o, cell=cell, dims=np.array(dims), through=thr, hit=hit, unsaid=uns, lines=lines, said=json.dumps(dict(need=2)))


def made_clean(path, truth, M, inv):
    """The clean twin of the made-up yard through tune_clean.py's own writer: the house's four walls, a phantom sheet out on
    the lawn (to be left out), the ground, one trunk."""
    import tune_clean as TC
    zg, house = truth["zg"], next(t for t in truth["things"] if t["kind"] == "wall")
    (e0, e1), (n0, n1), (_, top) = house["e"], house["n"], house["z"]
    turn = lambda v: np.asarray(v, float) @ inv[:3, :3].T
    em, nm = (e0 + e1) / 2, (n0 + n1) / 2
    F, c = {k: [] for k in ("centre", "normal", "along", "up", "half_l", "half_h", "nu", "nv")}, []
    for i, (p, n, a, half) in enumerate((([em, n0], [0, -1, 0], [1, 0, 0], (e1 - e0) / 2), ([em, n1], [0, 1, 0], [-1, 0, 0], (e1 - e0) / 2),
                                         ([e0, nm], [-1, 0, 0], [0, -1, 0], (n1 - n0) / 2), ([e1, nm], [1, 0, 0], [0, 1, 0], (n1 - n0) / 2), ([0, -5], [0, -1, 0], [1, 0, 0], 2.0))):
        F["centre"].append((np.array([*p, zg + top / 2, 1]) @ inv.T)[:3])
        nu, nv = int(2 * half / FT), int(top / FT)
        for k, q in (("normal", turn(n)), ("along", turn(a)), ("up", turn([0, 0, 1])), ("half_l", half), ("half_h", top / 2), ("nu", nu), ("nv", nv)):
            F[k].append(q)
        c += [(i, u, w) for u in range(nu) for w in range(nv)]
    F, c = {k: np.array(v) for k, v in F.items()}, np.array(c)
    m = len(F["nu"])
    F.update(mark=np.array([TC.OK] * 4 + [TC.PHANTOM]), prov=np.full(m, 3), fold=TC.fold_of(F["centre"][:, 0], F["centre"][:, 2])[1], judges=np.zeros(m, np.uint32))
    e, n = np.meshgrid(np.arange(-22, 22, 0.25), np.arange(-22, 22, 0.25))
    r = truth["raised"]
    up = zg + r["by"] * ((e > r["e"][0]) & (e < r["e"][1]) & (n > r["n"][0]) & (n < r["n"][1]))
    P = np.stack([e, n, up, np.ones_like(e)], -1).reshape(-1, 4) @ inv.T
    P = P[((e < e0) | (e > e1) | (n < n0) | (n > n1)).ravel()]
    q, i = np.unique(np.floor(P[:, [0, 2]] / FT).astype(int), axis=0, return_index=True)
    g = dict(ix=q[:, 0], iz=q[:, 1], y=P[i, 1], kind=np.full(len(q), TC.GROUND, np.uint8), prov=np.full(len(q), 3), fold=TC.fold_of((q[:, 0] + 0.5) * FT, (q[:, 1] + 0.5) * FT)[1],
             judges=np.where(np.arange(len(q)) % 7 > 0, TC.BIT["ground_height"], 0).astype(np.uint32))
    t = dict(foot=(np.array([[-13, 7, zg, 1]]) @ inv.T)[:, :3], dir=turn([[0, 0, 1]]), h0=np.zeros(1), h1=np.full(1, 3.0), r=np.full(1, 0.15), prov=np.full(1, 3), passes=np.full(1, 4), fold=np.zeros(1, np.uint8), judges=np.zeros(1, np.uint32))
    TC.write_clean(path + ".npz", dict(f=F, c=dict(face=c[:, 0], cu=c[:, 1], cv=c[:, 2], state=np.full(len(c), TC.FACE, np.uint8)), g=g, t=t), dict(v=1))


def deck_test(d):
    """A deck at every height through a layer, in air looked through from everywhere: the layer the fusing lays its boards in
    (just under the walking surface) is never called empty though the walks have it 3 in high or low, and a layer clear of it
    always is."""
    cell, dims = 0.1, (50, 45, 50)
    air = dict(origin=np.array([-2.5, -0.5, -2.5]), cell=cell, dims=np.array(dims), hit=np.zeros(dims, np.uint8), unsaid=np.zeros(dims, np.uint8), said=json.dumps(dict(need=2)))
    np.savez(f"{d}/open.npz", through=np.full(dims, 5, np.uint8), lines=np.full(dims, 40, np.uint8), **air)
    G = dict(w=8, h=8, nz=4, z0=0.0, dz=1.0, east=np.arange(8) * 0.5 - 1.75, north=1.75 - np.arange(8) * 0.5)
    M, g = np.array([[1, 0, 0, 0], [0, 0, -1, 0], [0, 1, 0, 0], [0, 0, 0, 1.0]]), np.zeros((8, 8))
    q = np.stack(np.meshgrid(np.arange(-5, 5), np.arange(-5, 5)), -1).reshape(-1, 2)
    n = [0, 0]
    for top in np.arange(1.0, 2.0, 0.03):
        T = dict(nothing(), deck_xz=(q + 0.5) * FT, deck_y=np.full(len(q), top))
        v, _, _ = judge([Capture(f"{d}/open.npz", T, "made-up").read(G, M, g)], np.zeros((8, 8, 4), bool), 8.0, 0.4)
        for off in (-0.076, 0, 0.076):
            l = int(np.floor(top + off - 0.01))
            assert (v[2:6, 2:6, l] != EMPTY).all(), f"boards {top:.2f} m up, laid {off:+.2f} m off, and their layer called empty"
            n[0] += not off and (v[2:6, 2:6, l] == BUILT).all()
        n[1] += (v[2:6, 2:6, 3] == EMPTY).all() and (v[0, :, 1:] == EMPTY).all() and (v[2:6, 2:6, 2] == EMPTY).all()
    # inside a building's walls: built, unless many lines went through it (then the walls do not close there)
    shut = np.zeros((8, 8, 4), bool)
    shut[:2] = True
    none = Capture(f"{d}/open.npz", nothing(), "made-up").read(G, M, g)
    assert (judge([none], shut, 8.0, 0.4)[0][:2, :, 1:] == NONE).all() and (judge([dict(none, line=none["line"] * 0.1)], shut, 8.0, 0.4)[0][:2] == BUILT).all(), "a building looked through"
    assert n[0] >= 31 and n[1] >= 27, f"a deck through a layer: built at {n[0]} of 34 heights, the air over it empty at {n[1]}"


def selftest():
    import shutil
    import subprocess
    import tempfile
    d = tempfile.mkdtemp(prefix="evidence-")
    global say
    loud, say = say, lambda s: None
    deck_test(d)
    say = loud
    here = os.path.dirname(os.path.abspath(__file__))
    node = shutil.which("node")
    assert node, "node is needed: the made-up yard is tune-score.mjs's own"
    subprocess.run([node, os.path.join(here, "tune-score.mjs"), "yard", f"{d}/grid"], check=True)
    truth = json.load(open(f"{d}/grid/yard-truth.json"))
    zg = truth["zg"]
    # the twin's frame: turned 37 degrees, leaning 0.4, its zero somewhere else
    a, b = np.radians(37), np.radians(0.4)
    M = np.eye(4)
    M[:3, :3] = np.array([[1, 0, 0], [0, np.cos(b), -np.sin(b)], [0, np.sin(b), np.cos(b)]]) @ np.array([[np.cos(a), 0, np.sin(a)], [np.sin(a), 0, -np.cos(a)], [0, 1, 0]])
    M[:3, 3] = [3.3, -7.7, zg - 1.4]
    inv = np.linalg.inv(M)
    json.dump(dict(M=[float(v) for v in M.ravel()], sd={}, said=[]), open(f"{d}/twin-map.json", "w"))
    spoil = [("rubbed", (-8, -6), (-6, -4), (1, 3)), ("unsaid", (-4, -2), (-6, -4), (1, 3))]
    yard_air(f"{d}/air-locked.npz", truth, M, 1, spoil=spoil)
    yard_air(f"{d}/air-second.npz", truth, M, 2, spoil=spoil)
    say("the made-up yard looked at, twice")
    made_clean(f"{d}/clean", truth, M, inv)
    np.savez(f"{d}/walk-1.npz", C=(np.array([[0, 0, zg + 1.5, 1], [10, 0, zg + 1.5, 1]]) @ inv.T)[:, :3])
    A = run(f"{d}/grid", f"{d}/air-locked.npz", f"{d}/air-second.npz", f"{d}/clean.npz", f"{d}/twin-map.json", f"{d}/ev", walks=[f"{d}/walk-1.npz"])
    G = read_grid(f"{d}/grid")
    v, why = A["ev-verdict.u8"], A["ev-why.u8"]
    E, N, U = np.meshgrid(G["east"], G["north"], G["z0"] + (np.arange(G["nz"]) + 0.5) * G["dz"] - zg, indexing="ij")
    E, N, U = (np.swapaxes(q, 0, 1) for q in (E, N, U))

    def inside(t, by):
        return (E > t["e"][0] + by) & (E < t["e"][1] - by) & (N > t["n"][0] + by) & (N < t["n"][1] - by) & (U > t["z"][0] + min(by, 0.5)) & (U < t["z"][1] - min(by, 0.5))
    crown = np.logical_or.reduce([inside(t, 0.3) for t in truth["things"] if t["kind"] == "plant"])
    clear = ~np.logical_or.reduce([inside(t, -1.0) for t in truth["things"]]) & (np.hypot(E + 13, N - 7) > 1.2) & (U > 1) & (U < 3) & (np.abs(E) < 9) & (N > -7) & (N < 10)
    spoilt = (E > -9) & (E < -1) & (N > -7) & (N < -3)
    k = crown & (v != NONE)
    wrong = (v[k] == EMPTY).mean()
    say(f"crown cells: {crown.sum():,}, answered {(v[crown] != NONE).mean():.0%}, called empty {wrong:.2%} of those")
    assert k.sum() > 300 and wrong < 0.01 and (v[k] == PLANT).mean() > 0.99, "real crown called empty"
    k = clear & ~spoilt
    say(f"open air: {k.sum():,}, EMPTY {(v[k] == EMPTY).mean():.0%}, PLANT {(v[k] == PLANT).mean():.2%}")
    assert (v[k] == EMPTY).mean() > 0.9 and (v[k] == PLANT).mean() < 0.005, "open air not seen to be empty"
    house = next(t for t in truth["things"] if t["kind"] == "wall")
    assert (v[inside(house, 0.3)] == BUILT).mean() > 0.95, "the house is not built"
    assert (v[clear & (N > 9) & (E < 5) & (E > -7)] != BUILT).all(), "air before the house called built"
    foot = A["ev-foot.u8"].sum() / 100 * 0.25
    assert abs(foot - 9.3 * 7.3) < 3, f"the footprint and 6 in: {foot:.1f} m2, wanted {9.3 * 7.3:.1f}"
    for kind, want, e0 in (("rubbed", (1, 5), -7.6), ("unsaid", (4,), -3.6)):
        k = (E > e0) & (E < e0 + 1.2) & (N > -5.6) & (N < -4.4) & (U > 1.3) & (U < 2.7)
        assert k.any() and (v[k] == NONE).all() and np.isin(why[k], want).all(), f"the {kind} place: {np.bincount(why[k])}"
    assert (v[(np.hypot(E + 13, N - 7) < 0.2) & (U > 1) & (U < 2.6)] == PLANT).all(), "the trunk"
    g, r = A["ev-ground.f32"], truth["raised"]
    k = (E[..., 0] > r["e"][0] + 0.5) & (E[..., 0] < r["e"][1] - 0.5) & (N[..., 0] > r["n"][0] + 0.5) & (N[..., 0] < r["n"][1] - 0.5)
    assert abs(np.nanmedian(g[k]) - zg - r["by"]) < 0.01 and abs(np.nanmedian(g[~k]) - zg) < 0.01, "the ground, laid on the map"
    near = A["ev-near.f32"].reshape(E.shape[:2])
    assert abs(near[np.unravel_index(np.argmin(np.hypot(E[..., 0], N[..., 0] - 5)), near.shape)] - 5) < 0.3, "the distance to a walk's path"
    # the lock box is the same tiles as the plan's
    x = np.stack([E[..., 0], N[..., 0], np.full(E.shape[:2], zg), np.ones(E.shape[:2])], -1) @ inv.T
    want = zlib.crc32(f"tt1:{int(np.floor(x[40, 40, 0] / 8))}:{int(np.floor(x[40, 40, 2] / 8))}".encode()) % 4
    assert A["ev-fold.u8"].reshape(E.shape[:2])[40, 40] == want

    # what is set aside is not known, and only that
    json.dump(dict(things=[dict(what="shrub", x=[float(q) for q in np.sort(x[[45, 49], [47, 53], 0])], z=[float(q) for q in np.sort(x[[45, 49], [47, 53], 2])])]), open(f"{d}/aside.json", "w"))
    B = run(f"{d}/grid", f"{d}/air-locked.npz", f"{d}/air-second.npz", f"{d}/clean.npz", f"{d}/twin-map.json", f"{d}/ev3", shift=0, aside=f"{d}/aside.json")
    k = B["ev-why.u8"] == 6
    assert k.any() and (B["ev-verdict.u8"][k] == NONE).all() and (B["ev-verdict.u8"][~k] == v[~k]).all(), "what is set aside"

    # AND JOINED TO THE SCORECARD, everything in: the shrub that is not there, the wall 4 ft past the roof, the two moves
    def card(ev, *more):
        p = subprocess.run([node, os.path.join(here, "tune-score.mjs"), "score", f"{d}/grid", ev, f"{d}/grid/grid-plants.json", f"{d}/out.json", "--only", "boxes,seen,moves", *more], capture_output=True, text=True)
        assert p.returncode == 0, p.stdout[-1500:] + p.stderr[-1500:]
        assert all(len(q) < 900 for q in p.stdout.splitlines())
        return json.load(open(f"{d}/out.json")), p.stdout
    J, text = card(f"{d}/ev", "--lockbox")
    b = J["sources"]["boxes"]["put"]
    say(f"the scorecard: plant put in, right {b['right']}, false {b['wrong']}, not seen {b['unseen']}; moves {[m['says'] for m in J['moves']]}; wall past the footprint {J['solid']['outside']:.0f} sq ft; roof cells in air {J['roofCheck']['air']} of {J['roofCheck']['built'] + J['roofCheck']['air'] + J['roofCheck']['plant']}")
    assert b["wrong"] >= 20 and b["right"] >= 20 and b["wrong"] < 0.6 * (b["wrong"] + b["right"]), "the false shrub and the true one"
    assert J["sources"]["seen"]["taken"]["right"] > 10 and J["sources"]["seen"]["taken"]["wrong"] == 0, "the hedge that is gone"
    assert sorted(m["says"] for m in J["moves"]) == ["AGAINST", "BACKED"], text[-3000:]
    assert abs(J["solid"]["outside"] - 9 * 1.7 * 10.764) < 60 and J["solid"]["air"] > 0.6 * J["solid"]["outside"], "the wall drawn too far out"
    J3, _ = card(f"{d}/ev")
    assert J3["sources"]["boxes"]["put"]["n"] <= b["n"] and J3["lawn"]["cells"] < J["lawn"]["cells"], "the lock box is left out unless asked for"
    # a twin laid 6.5 ft off on the map must show itself: the roof stands in air
    good = J["roofCheck"]["air"] / max(1, J["roofCheck"]["air"] + J["roofCheck"]["built"])
    M2 = M.copy()
    M2[0, 3] += 2.0
    json.dump(dict(M=[float(q) for q in M2.ravel()], ok=False), open(f"{d}/twin-map2.json", "w"))
    try:
        run(f"{d}/grid", f"{d}/air-locked.npz", "-", "-", f"{d}/twin-map2.json", f"{d}/ev2")
        raise AssertionError("a placing that says it is not sure was used without a word")
    except SystemExit:
        pass
    run(f"{d}/grid", f"{d}/air-locked.npz", f"{d}/air-second.npz", f"{d}/clean.npz", f"{d}/twin-map2.json", f"{d}/ev2", shift=0, anyway=True)
    J2, _ = card(f"{d}/ev2", "--lockbox")
    bad = J2["roofCheck"]["air"] / max(1, J2["roofCheck"]["air"] + J2["roofCheck"]["built"])
    say(f"roof cells in air: {good:.1%} as placed, {bad:.1%} with the twin 6.5 ft off")
    assert good < 0.03 < bad, "a twin laid wrong on the map goes unseen"
    shutil.rmtree(d)
    print("tune_evidence: ok")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("paths", nargs="*")
    ap.add_argument("--walks", nargs="*", default=[])
    ap.add_argument("--aside")
    ap.add_argument("--anyway", action="store_true")
    ap.add_argument("--need", type=float, default=8.0)
    ap.add_argument("--unsaid", type=float, default=0.4)
    ap.add_argument("--shift", type=float, default=0.5)
    ap.add_argument("--selftest", action="store_true")
    a = ap.parse_args()
    if a.selftest:
        return selftest()
    if len(a.paths) != 6:
        ap.error("the grid dir, the two air grids, the clean twin, twin-map.json and the out dir")
    run(*a.paths, walks=a.walks, need=a.need, unsaid=a.unsaid, shift=a.shift, aside=a.aside, anyway=a.anyway)


if __name__ == "__main__":
    main()
