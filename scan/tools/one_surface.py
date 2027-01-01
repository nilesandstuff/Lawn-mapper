#!/usr/bin/env python3
"""ONE SURFACE OF THE WALKS (core session, 2026-12-31; docs/TWIN-TUNING.md 6.105: every number here is fixed there, before any run). Study word `surface` of surfaces.py, OFF.

The 3D view shows one existing dot a 3 in cube, never an average: a wall seen a thousand times keeps the whole spread of a thousand looks. Here, where three or more SPELLS of
walking (10 s of one walk) saw the same ground or wall, their raw depth is fused into one PATCH a cube: each spell one vote, near looks weighing more, moved along the surface's own
facing and never sideways. No plane is fitted, no angle is snapped, no lidar and no twin is read. A place fewer spells saw keeps its dots as they are.

  of_walks(...)     what surfaces.py calls, right after it has kept one dot a cube: writes surface.npz beside mapcloud.bin and prints; changes nothing it is given
  (up, in that file: how many mm each dot would move were its height made as the patches' is; nothing is moved by it, the judge asks what it alone would gain)
  build(...)        the surface, and what becomes of each bold dot of ground or built: AS IT IS, MERGED (a patch stands for it) or TURNED DOWN (small and faint, never gone)
  leave_out(...)    each walk left out in turn: does the surface of the others lie nearer to its own near looks than the raw looks it was made from? (rule T8)
  its self-test, on made-up yards, is one_surface_yard.py beside it (bench only: the live update never comes to it)
"""
import json
import os
import sys
import time
from concurrent.futures import ThreadPoolExecutor

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import asked as ASK  # noqa: E402

IN, FT = .0254, .3048
CUBE = ASK.CUBE                       # 3 in
REACH, NEARLY = 26 * FT, ASK.NEAR     # m: a look is fused from no farther than 26 ft; "near" is under 13 ft, as asked.py's judge has it
BALL, ACROSS, ALONG = 10 * IN, 4.5 * IN, 12 * IN      # the facing's ball; the column: to the side, either way along it
SHARED, ROUNDS = 1.6 * IN, 3          # one error shared by all of a walk's spells
SPELLS, OUT_M, GATE = 3, 3 * FT, (4 * IN, 4 * IN, 24 * IN)      # a patch is STRONG from three spells; the asking's camera stands 3 ft out; another patch in its column: to the side, from, to
LABEL = 6 * IN                        # the map's own dot this near says what the patch is
MERGE, DOWN = (3 * IN, 6 * IN), (6 * IN, 24 * IN)     # to the side and along, of a dot from a patch
FAR_M = 13 * FT                       # a dot seen from here or farther, or by filled depth, is weak by its own walk
ASIDE, BLOCK = 6 * IN, 3 * FT         # a walk's ground this far off the others' speaks only where they do not; the heights' blocks
GRID = 2 * CUBE                       # the search grid: 2 x 2 x 2 cubes a cell
WORDS = ("under 3 spells", "the looks speak against it", "a better one in its column", "no dot of ground or built by it")
_K = None


def kernels():
    """The loops, compiled once a run (numba is asked for here, not when the file is read: without it nothing of the map's update may fall)"""
    global _K
    if _K is not None:
        return _K
    import numba as nb
    jit = lambda f: nb.njit(nogil=True, cache=False)(f)  # noqa: E731

    @jit
    def first(kz, a, b, z):
        while a < b:
            m = (a + b) >> 1
            if kz[m] < z:
                a = m + 1
            else:
                b = m
        return a

    @jit
    def better(i, j, s1, s2, P):      # (is i kept before j: more of s1, less of s2, then by its place, so that no order of the walks changes it)
        if s1[i] != s1[j]:
            return s1[i] > s1[j]
        if s2[i] != s2[j]:
            return s2[i] < s2[j]
        for k in range(3):
            if P[i, k] != P[j, k]:
                return P[i, k] < P[j, k]
        return False

    @jit
    def pick(P, F, s1, s2, col, kz, least, out):
        """the best of each 3 in cube, and of what faces another way (its facing against the best one's under `least`) the best again -> how many"""
        n = 0; one, two = np.empty(8, np.int64), np.empty(8, np.int64)
        for c in range(len(col) - 1):
            j, e = col[c], col[c + 1]
            while j < e:
                k = j
                while k < e and kz[k] == kz[j]:
                    k += 1
                one[:] = -1; two[:] = -1
                for ps in range(2):
                    for i in range(j, k):
                        q = (int(np.floor(P[i, 0] / CUBE)) & 1) * 4 + (int(np.floor(P[i, 1] / CUBE)) & 1) * 2 + (int(np.floor(P[i, 2] / CUBE)) & 1)
                        if ps == 0:
                            if one[q] < 0 or better(i, one[q], s1, s2, P):
                                one[q] = i
                        else:
                            b = one[q]
                            if F[i, 0] * F[b, 0] + F[i, 1] * F[b, 1] + F[i, 2] * F[b, 2] < least and (two[q] < 0 or better(i, two[q], s1, s2, P)):
                                two[q] = i
                for q in range(8):
                    if one[q] >= 0:
                        out[n] = one[q]; n += 1
                    if two[q] >= 0:
                        out[n] = two[q]; n += 1
                j = k
        return n

    @jit
    def fuse(i0, i1, Q, N, P, F, spell, walk, sg, rg, aside, g, nx, ny, col, kz, votes, walks, who, near, spread):
        R = np.sqrt(ACROSS ** 2 + ALONG ** 2); H, U, X, Y0 = np.empty(4096), np.empty(4096), np.empty(4096, np.int64), np.empty(8192, np.int64)
        for i in range(i0, i1):
            q, m = Q[i].copy(), N[i].copy()
            for t in range(ROUNDS):
                a0, a1 = max(0, int(np.floor((q[0] - R - g[0]) / GRID))), min(nx - 1, int(np.floor((q[0] + R - g[0]) / GRID))); b0, b1 = max(0, int(np.floor((q[1] - R - g[1]) / GRID))), min(ny - 1, int(np.floor((q[1] + R - g[1]) / GRID)))
                z0, z1 = int(np.floor((q[2] - R - g[2]) / GRID)), int(np.floor((q[2] + R - g[2]) / GRID)); c = 0; in_place = False
                s0 = s1 = s2 = o0 = o1 = o2 = 0.; e2 = R * R; f = 0
                for a in range(a0, a1 + 1):          # the facing first, and who lies near enough for either
                    for b in range(b0, b1 + 1):
                        e = col[a * ny + b + 1]; j = first(kz, col[a * ny + b], e, z0)
                        while j < e and kz[j] <= z1:
                            d0, d1, d2 = P[j, 0] - q[0], P[j, 1] - q[1], P[j, 2] - q[2]; r2 = d0 * d0 + d1 * d1 + d2 * d2
                            if r2 < e2:
                                if f == len(Y0):
                                    Y0 = np.concatenate((Y0, np.empty(f, np.int64)))
                                Y0[f] = j; f += 1
                                if r2 < BALL * BALL and F[j, 0] * m[0] + F[j, 1] * m[1] + F[j, 2] * m[2] > .5:
                                    w = 1 / (sg[j] * sg[j])
                                    if aside[walk[j]]:
                                        o0 += F[j, 0] * w; o1 += F[j, 1] * w; o2 += F[j, 2] * w
                                    else:
                                        s0 += F[j, 0] * w; s1 += F[j, 1] * w; s2 += F[j, 2] * w
                            j += 1
                if s0 == 0. and s1 == 0. and s2 == 0.:
                    s0, s1, s2 = o0, o1, o2
                l_ = np.sqrt(s0 * s0 + s1 * s1 + s2 * s2)
                if l_ > 0:
                    m[0] = s0 / l_; m[1] = s1 / l_; m[2] = s2 / l_
                for y_ in range(f):                  # then the column along it
                    j = Y0[y_]
                    if F[j, 0] * m[0] + F[j, 1] * m[1] + F[j, 2] * m[2] > .3:
                        d0, d1, d2 = P[j, 0] - q[0], P[j, 1] - q[1], P[j, 2] - q[2]; h = d0 * m[0] + d1 * m[1] + d2 * m[2]
                        if abs(h) < ALONG and d0 * d0 + d1 * d1 + d2 * d2 - h * h < ACROSS * ACROSS:
                            if c == len(H):
                                H, U, X = np.concatenate((H, np.empty(c))), np.empty(2 * c), np.concatenate((X, np.empty(c, np.int64)))
                            H[c] = h; X[c] = j; c += 1; in_place |= not aside[walk[j]]
                if in_place:          # (a walk out of its place votes only where no other does)
                    k = 0
                    for j in range(c):
                        if not aside[walk[X[j]]]:
                            H[k] = H[j]; X[k] = X[j]; k += 1
                    c = k
                votes[i] = 0
                if c == 0:
                    break
                for j in range(c):    # (by spell, and within a spell along the facing: one sorting of the two)
                    U[j] = spell[X[j]] * 8. + H[j]
                o = np.argsort(U[:c]); n = 0; j = 0; nn = 1e9
                V, Y, Z = np.empty(c), np.empty(c), np.empty(c, np.int64)
                while j < c:          # each spell its weighted middle
                    k = j; tot = 0.; best = 1e9
                    while k < c and spell[X[o[k]]] == spell[X[o[j]]]:
                        x = X[o[k]]; tot += 1 / (sg[x] * sg[x]); best = min(best, sg[x]); nn = min(nn, rg[x]); k += 1
                    acc = 0.
                    for l in range(j, k):
                        acc += 1 / (sg[X[o[l]]] * sg[X[o[l]]])
                        if acc >= tot / 2:
                            V[n] = H[o[l]]; break
                    Y[n] = 1 / (best * best); Z[n] = walk[X[o[j]]]; n += 1; j = k
                bits = 0; nw = 0; y = Y[:n].copy()
                for u in range(n):    # (a walk's spells share its place's error)
                    tot = 0.
                    for v in range(n):
                        if Z[v] == Z[u]:
                            tot += y[v]
                    Y[u] = y[u] / (1 + SHARED * SHARED * tot)
                    if not (bits >> min(Z[u], 31)) & 1:
                        nw += 1
                    bits |= 1 << min(Z[u], 31)
                if n >= 5:
                    tot = Y[:n].sum(); acc = 0.; mid = 0.
                    for u in np.argsort(V[:n]):
                        acc += Y[u]
                        if acc >= tot / 2:
                            mid = V[u]; break
                    sc = 3 * max(.03, 1.4826 * np.median(np.abs(V[:n] - mid))); A = B = 0.
                    for u in range(n):
                        z = 1 - ((V[u] - mid) / sc) ** 2
                        if z > 0:
                            A += z * z * Y[u] * V[u]; B += z * z * Y[u]
                    at = A / B if B > 0 else mid
                else:
                    at = (Y[:n] * V[:n]).sum() / Y[:n].sum()
                q += m * at; votes[i] = n; walks[i] = nw; who[i] = bits; near[i] = nn; spread[i] = np.sqrt((Y[:n] * (V[:n] - at) ** 2).sum() / Y[:n].sum())
            Q[i] = q; N[i] = m

    @jit
    def rival(i0, i1, Q, N, yes, g, nx, ny, col, kz, out):
        side, lo, hi = GATE; R = np.sqrt(side ** 2 + hi ** 2)
        for i in range(i0, i1):
            a0, a1 = max(0, int(np.floor((Q[i, 0] - R - g[0]) / GRID))), min(nx - 1, int(np.floor((Q[i, 0] + R - g[0]) / GRID))); b0, b1 = max(0, int(np.floor((Q[i, 1] - R - g[1]) / GRID))), min(ny - 1, int(np.floor((Q[i, 1] + R - g[1]) / GRID)))
            z0, z1 = int(np.floor((Q[i, 2] - R - g[2]) / GRID)), int(np.floor((Q[i, 2] + R - g[2]) / GRID))
            for a in range(a0, a1 + 1):
                for b in range(b0, b1 + 1):
                    e = col[a * ny + b + 1]; j = first(kz, col[a * ny + b], e, z0)
                    while j < e and kz[j] <= z1:
                        if yes[j] > 2 * yes[i] + 1 and N[j, 0] * N[i, 0] + N[j, 1] * N[i, 1] + N[j, 2] * N[i, 2] > .5:
                            d0, d1, d2 = Q[j, 0] - Q[i, 0], Q[j, 1] - Q[i, 1], Q[j, 2] - Q[i, 2]; h = abs(d0 * N[i, 0] + d1 * N[i, 1] + d2 * N[i, 2])
                            if lo < h < hi and d0 * d0 + d1 * d1 + d2 * d2 - h * h < side * side:
                                out[i] = 1
                        j += 1

    @jit
    def beside(i0, i1, D, sort, Q, N, sq, g, nx, ny, col, kz, on, by):
        """each dot: how far along its facing the nearest patch of its own sort lies in whose column it stands, 3 in to the side (on) and 6 in (by); 9 none"""
        R = np.sqrt(DOWN[0] ** 2 + DOWN[1] ** 2)
        for i in range(i0, i1):
            a0, a1 = max(0, int(np.floor((D[i, 0] - R - g[0]) / GRID))), min(nx - 1, int(np.floor((D[i, 0] + R - g[0]) / GRID))); b0, b1 = max(0, int(np.floor((D[i, 1] - R - g[1]) / GRID))), min(ny - 1, int(np.floor((D[i, 1] + R - g[1]) / GRID)))
            z0, z1 = int(np.floor((D[i, 2] - R - g[2]) / GRID)), int(np.floor((D[i, 2] + R - g[2]) / GRID))
            for a in range(a0, a1 + 1):
                for b in range(b0, b1 + 1):
                    e = col[a * ny + b + 1]; j = first(kz, col[a * ny + b], e, z0)
                    while j < e and kz[j] <= z1:
                        if sq[j] == sort[i]:
                            d0, d1, d2 = D[i, 0] - Q[j, 0], D[i, 1] - Q[j, 1], D[i, 2] - Q[j, 2]; h = abs(d0 * N[j, 0] + d1 * N[j, 1] + d2 * N[j, 2]); s = d0 * d0 + d1 * d1 + d2 * d2 - h * h
                            if s < DOWN[0] ** 2 and h < by[i]:
                                by[i] = h
                            if s < MERGE[0] ** 2 and h < on[i]:
                                on[i] = h
                        j += 1

    @jit
    def own(i0, i1, Q, N, P, F, g, nx, ny, col, kz, out):
        """how far along the facing the middle of these cells lies from each place: 4.5 in to the side, 24 in along, the same side, five cells or more; nan where they are fewer"""
        side, hi = ACROSS, DOWN[1]; R = np.sqrt(side ** 2 + hi ** 2); H = np.empty(4096)
        for i in range(i0, i1):
            a0, a1 = max(0, int(np.floor((Q[i, 0] - R - g[0]) / GRID))), min(nx - 1, int(np.floor((Q[i, 0] + R - g[0]) / GRID))); b0, b1 = max(0, int(np.floor((Q[i, 1] - R - g[1]) / GRID))), min(ny - 1, int(np.floor((Q[i, 1] + R - g[1]) / GRID)))
            z0, z1 = int(np.floor((Q[i, 2] - R - g[2]) / GRID)), int(np.floor((Q[i, 2] + R - g[2]) / GRID)); c = 0
            for a in range(a0, a1 + 1):
                for b in range(b0, b1 + 1):
                    e = col[a * ny + b + 1]; j = first(kz, col[a * ny + b], e, z0)
                    while j < e and kz[j] <= z1:
                        if F[j, 0] * N[i, 0] + F[j, 1] * N[i, 1] + F[j, 2] * N[i, 2] > .3:
                            d0, d1, d2 = P[j, 0] - Q[i, 0], P[j, 1] - Q[i, 1], P[j, 2] - Q[i, 2]; h = d0 * N[i, 0] + d1 * N[i, 1] + d2 * N[i, 2]
                            if abs(h) < hi and d0 * d0 + d1 * d1 + d2 * d2 - h * h < side * side:
                                if c == len(H):
                                    H = np.concatenate((H, np.empty(c)))
                                H[c] = h; c += 1
                        j += 1
            out[i] = np.median(H[:c]) if c >= 5 else np.nan
    _K = dict(pick=pick, fuse=fuse, rival=rival, beside=beside, own=own); return _K


def shared(f, n, *a, hands=None):
    """f(from, to, *a) over 0..n in pieces, by as many threads as there are cores (a numba loop lets go of the lock)"""
    hands = hands or min(4, os.cpu_count() or 1); e = np.linspace(0, n, 16 * hands + 1).astype(int) if n > 2000 else np.array([0, n])
    with ThreadPoolExecutor(hands) as ex:
        list(ex.map(lambda k: f(k[0], k[1], *a), zip(e[:-1], e[1:])))


def grid(P):
    """-> the order of the places by cell, and what the loops want to find them by"""
    g = np.floor(P.min(0) / GRID) * GRID; k = np.floor((P - g) / GRID + 1e-9).astype(np.int64); nx, ny = int(k[:, 0].max()) + 1, int(k[:, 1].max()) + 1; nz = int(k[:, 2].max()) + 1; c = k[:, 0] * ny + k[:, 1]
    o = np.argsort(c * nz + k[:, 2], kind="stable"); c = c[o]; col = np.searchsorted(c, np.arange(nx * ny + 1)); return o, (g, nx, ny, col.astype(np.int64), k[o, 2].astype(np.int64))


class Looks:
    """Every walk's raw cells that count: where each lies, its surface's facing, how far off, whose and of which spell. looks: a list a walk of asked.look()s; good: beside each its mask, the cells the map itself would take"""

    def __init__(self, looks, good):
        rows, self.cells, bare, dirs, spells = [], 0, 0, {}, {}

        def one(a):
            q, k, m = a; r = k["r"]; m = m.reshape(r.shape) & (r > .3) & (r < REACH)
            if not m.any():
                return None
            f = ASK._faces(k)[0]; h = m & np.isfinite(f[..., 0]); key = (k["M"].tobytes(), k["nx"], k["ny"])
            if key not in dirs:
                nx, ny = k["nx"], k["ny"]; jj, ii = np.mgrid[0:ny, 0:nx]; u, v = 2 * (ii + .5) / nx - 1, 1 - 2 * (jj + .5) / ny; o = np.ones_like(u); Mi = np.linalg.inv(k["M"]); a, b = (np.stack([u, v, z * o, o], -1) @ Mi.T for z in (-1, 1)); d = b[..., :3] / b[..., 3:] - a[..., :3] / a[..., 3:]; dirs[key] = d / np.linalg.norm(d, axis=-1, keepdims=True)
            d = dirs[key][h] @ k["V"][:3, :3].T; return q, int(k["t"] // ASK.SPELL_S), k["V"][:3, 3] + d * r[h][:, None].astype(np.float64), f[h].astype(np.float32), r[h], int(m.sum())
        todo = [(q, k, m) for q, (ks, ms) in enumerate(zip(looks, good)) for k, m in zip(ks, ms)]
        with ThreadPoolExecutor(min(4, os.cpu_count() or 1)) as ex:
            for v in ex.map(one, todo):
                if v is not None:
                    self.cells += v[5]; bare += v[5] - len(v[4]); rows.append((v[2], v[3], v[4], np.full(len(v[4]), spells.setdefault(v[:2], len(spells)), np.int32), np.full(len(v[4]), v[0], np.uint8)))
        self.bare = bare / max(1, self.cells); self.n = sum(len(v[2]) for v in rows)
        self.P, self.F, self.r, self.spell, self.walk = (np.concatenate([v[i] for v in rows]) for i in range(5)) if self.n else (np.zeros((0, 3)), np.zeros((0, 3), np.float32), np.zeros(0, np.float32), np.zeros(0, np.int32), np.zeros(0, np.uint8))

    def some(self, k):
        s = object.__new__(Looks); s.cells, s.bare = self.cells, self.bare; s.P, s.F, s.r, s.spell, s.walk = (v[k] for v in (self.P, self.F, self.r, self.spell, self.walk)); s.n = len(s.r); return s


def surface(L, aside, at=None):
    """The patches of these looks, before anything is asked of them. at: (places, facings) to begin from, in the place of the looks' own cubes (nothing is merged then)"""
    K = kernels(); o, G = grid(L.P); P, F, rg = L.P[o], L.F[o], L.r[o]; sg = (.02 + .02 * rg).astype(np.float64); sp, wa = L.spell[o], L.walk[o]
    if at is None:
        out = np.empty(len(P), np.int64); n = K["pick"](P, F, -rg, rg, G[3], G[4], -.3, out); s = out[:n]; S, Q, N = P[s].copy(), P[s].copy(), F[s].astype(np.float64)
    else:
        S, Q, N = at[0].copy(), at[0].copy(), at[1].astype(np.float64); n = len(Q)
    votes, walks, who, near, spread = np.zeros(n, np.int64), np.zeros(n, np.int64), np.zeros(n, np.int64), np.full(n, 99.), np.zeros(n); shared(K["fuse"], n, Q, N, P, F, sp, wa, sg, rg, np.asarray(aside, bool), *G, votes, walks, who, near, spread)
    k = np.arange(n) if at is not None else np.zeros(0, np.int64)
    if at is None and n:             # one patch a cube, and one that faces another way
        o, G = grid(Q); out = np.empty(n, np.int64); m = K["pick"](Q[o], N[o], votes[o].astype(float), near[o], G[3], G[4], .5, out); k = np.sort(o[out[:m]]); k = k[votes[k] > 0]
    return dict(Q=Q[k], N=N[k], S=S[k], votes=votes[k], walks=walks[k], who=who[k], near=near[k], spread=spread[k], seeds=n)


class Lift:
    """From the asking's heights to the file's: the middle of (file less asking) over the dots of each 3 ft block, bilinear between the blocks. of: whose heights, 0 the walks in their place together, 1 and up a walk ASIDE each by itself (each is out by its own); a patch only such walks made takes theirs"""

    def __init__(self, P, z, use, of):
        from scipy import ndimage
        P, d, of = P[use], (P[:, 2] - z)[use], of[use]; self.g = np.floor(P[:, :2].min(0) / BLOCK).astype(int) - 1 if len(P) else np.zeros(2, int); b = np.floor(P[:, :2] / BLOCK).astype(int) - self.g; self.n = b.max(0) + 2 if len(b) else np.array([1, 1]); self.T = {}
        for q in np.unique(of):
            w = of == q; k = b[w, 0] * self.n[1] + b[w, 1]; o = np.lexsort((d[w], k)); u, s, c = np.unique(k[o], return_index=True, return_counts=True); G = np.full(self.n.prod(), np.nan); G[u] = (d[w][o][s + (c - 1) // 2] + d[w][o][s + c // 2]) / 2; G = G.reshape(self.n); self.T[int(q)] = G[tuple(ndimage.distance_transform_edt(np.isnan(G), return_distances=False, return_indices=True))]

    def __call__(self, P, of):
        if not self.T:
            return np.zeros(len(P))
        t = P[:, :2] / BLOCK - self.g - .5; t = np.clip(t, 0, self.n - 1 - 1e-9); a = np.floor(t).astype(int); f = t - a; b = np.minimum(a + 1, self.n - 1); out = np.zeros(len(P))
        for q in np.unique(of):
            G, w = self.T.get(int(q), self.T[min(self.T)]), of == q
            for i, wi in ((a[:, 0], 1 - f[:, 0]), (b[:, 0], f[:, 0])):
                for j, wj in ((a[:, 1], 1 - f[:, 1]), (b[:, 1], f[:, 1])):
                    out += np.where(w, G[i, j] * wi * wj, 0)
        return out


def grounds(P, z, walk, used, placed, W, least=30):
    """How far each walk's ground stands off the others' in the asking's frame: the middles of its ground dots on 2 ft squares, all pairs at once; the zero is where most ground agrees. -> (offsets m, nan where it shares too little; which walks are ASIDE)"""
    k = np.flatnonzero(used == 1); b = np.floor(P[k, :2] / (2 * FT)).astype(np.int64); b = (b[:, 0] + (1 << 20)) * (1 << 21) + b[:, 1] + (1 << 20); o = np.lexsort((z[k], walk[k], b)); b, w, h = b[o], walk[k][o], z[k][o]; aside = ~np.asarray(placed, bool); off = np.full(W, np.nan)
    if not len(b):
        return off, aside
    s = np.flatnonzero(np.r_[True, (b[1:] != b[:-1]) | (w[1:] != w[:-1])]); c = np.diff(np.r_[s, len(b)]); m = h[s + c // 2]; T = [dict(zip(b[s][w[s] == q].tolist(), m[w[s] == q].tolist())) for q in range(W)]; A, y, v = [], [], []
    for p in range(W):
        for q in range(p):
            d = [T[p][i] - T[q][i] for i in T[p].keys() & T[q].keys()]
            if len(d) >= least:
                r = np.zeros(W); r[p], r[q] = 1, -1; A.append(r); y.append(np.median(d)); v.append(np.sqrt(len(d)))
    if not A:
        return off, aside
    A, y, v = np.array(A), np.array(y), np.array(v); has = np.abs(A).sum(0) > 0; x = np.linalg.lstsq(A * v[:, None], y * v, rcond=None)[0]; size = np.array([len(t) for t in T]) * has * ~aside
    if size.any():
        near = np.abs(x[:, None] - x[None]) <= ASIDE; best = max(np.flatnonzero(size), key=lambda q: (int((near[q] * size).sum()), int(size[q]))); k = near[best] & (size > 0); x = x - np.sum(x[k] * size[k]) / size[k].sum()
    off[has] = x[has]; return off, aside | (np.abs(np.nan_to_num(off)) > ASIDE)


def strong(S, looks, D, lift, aside_bits, tree=None):
    """Which patches count, and what each is: S gets `ok`, `why` (the first thing against it, an index of WORDS, or 9), `dot`, `P` its place in the file and `S_file` its seed's"""
    from scipy.spatial import cKDTree
    n = len(S["Q"]); K = kernels()
    if not n:
        S.update(ok=np.zeros(0, bool), why=np.zeros(0, int), dot=np.zeros(0, int), P=np.zeros((0, 3)), S_file=np.zeros((0, 3)), share=np.zeros(0)); return S
    R = ASK.ask(S["Q"], S["Q"] + S["N"] * OUT_M, np.full(n, -1), np.full(n, -1), looks); sh = ASK.share(R); yes = np.asarray(R["yes"], np.float64); o, G = grid(S["Q"]); r = np.zeros(n, np.uint8); shared(K["rival"], n, S["Q"][o], S["N"][o], yes[o], *G, r); riv = np.zeros(n, bool); riv[o] = r > 0
    of = np.where((S["who"] & ~aside_bits) == 0, np.log2(np.maximum(S["who"] & -S["who"], 1)).astype(int) + 1, 0); up = lift(S["Q"], of); S["P"] = S["Q"] + np.c_[0 * up, 0 * up, up]; S["S_file"] = S["S"] + np.c_[0 * up, 0 * up, up]; tree = cKDTree(D["P"]) if tree is None else tree
    d, j = tree.query(S["P"], distance_upper_bound=LABEL, workers=-1); j = np.where(np.isfinite(d), j, -1); u = np.where(j >= 0, D["used"][np.maximum(j, 0)], 0); S["dot"], S["share"] = j, sh
    bad = np.stack([S["votes"] < SPELLS, np.nan_to_num(sh, nan=1.) < .5, riv, ~((u >= 1) & (u <= 3))]); S["ok"] = ~bad.any(0); S["why"] = np.where(S["ok"], 9, bad.argmax(0)); return S


def dots_of(D, P, N, sort):
    """What becomes of each dot beside these patches: 0 as it is, 1 merged, 2 turned down; and how far along the facing the merged ones lay. Only the bold dots of ground and of built are asked, and only by patches of their own sort"""
    out, far = np.zeros(len(D["P"]), np.uint8), np.full(len(D["P"]), 9.); i = np.flatnonzero(D["bold"] & (D["used"] >= 1) & (D["used"] <= 3))
    if len(i) and len(P):
        o, G = grid(P); on, by = np.full(len(i), 9.), np.full(len(i), 9.); shared(kernels()["beside"], len(i), D["P"][i], (D["used"][i] > 1).astype(np.int64), P[o], N[o], sort[o].astype(np.int64), *G, on, by); m = on < MERGE[1]; out[i] = np.where(m, 1, np.where((by < DOWN[1]) & D["weak"][i], 2, 0)); far[i] = np.where(m, on, 9.)
    return out, far


def build(D, looks, good, names, placed, say, leave=True, most_s=5400):
    """D: the dots of the file as they stand: P (n,3) their places, z their heights in the asking's frame, used, kind, rgb, share, fill, rng, walk. -> what surface.npz holds"""
    t0 = time.time(); W = len(looks); n = len(D["P"]); D = dict(D); D["bold"] = ~(np.round(np.nan_to_num(D["share"], nan=1.) * 200) < 100); D["weak"] = (D["fill"] > 0) | (D["rng"] >= FAR_M); pc = lambda a, b: f"{100 * a / max(1, b):.0f}%"  # noqa: E731
    off, aside = grounds(D["P"], D["z"], D["walk"], D["used"], placed, W); bits = int(sum(1 << min(q, 31) for q in range(W) if aside[q])); L = Looks(looks, good); newest = max(range(W), key=lambda q: str(names[q]))
    say(f"the looks: {sum(len(v) for v in looks):,} pictures of {W} walks, {L.cells:,} raw cells within {REACH / FT:.0f} ft that the map itself would take, {100 * L.bare:.0f}% of them with no facing (their neighbours are not one surface) and so not fused; {len(np.unique(L.spell)):,} spells of {ASK.SPELL_S:.0f} s. "
        "EACH WALK'S GROUND OFF THE OTHERS' in the asking's frame, its middle: " + ", ".join(f"{q + 1}: {'cannot be told' if np.isnan(off[q]) else f'{off[q] / IN:+.1f} in'}{'' if placed[q] else ' (not placed)'}{' ASIDE, votes only where no other walk does' if aside[q] else ''}" for q in range(W)) + ".")
    if not L.n:
        say("no raw look with a facing: nothing is made."); return None
    from scipy.spatial import cKDTree
    off_dot = np.where(aside, np.minimum(np.arange(W), 31) + 1, 0)[D["walk"]]; lift = Lift(D["P"], D["z"], (D["used"] >= 1) & (D["used"] <= 3), off_dot); t1 = time.time(); S = surface(L, aside); t2 = time.time(); S = strong(S, looks, D, lift, bits, cKDTree(D["P"])); k = np.flatnonzero(S["ok"]); j = S["dot"][k]; sort = (D["used"][j] > 1) + 0; t3 = time.time(); m = len(S["Q"])
    (now, far), (null, _) = dots_of(D, S["P"][k], S["N"][k], sort), dots_of(D, S["S_file"][k], S["N"][k], sort); ask_ = D["bold"] & (D["used"] >= 1) & (D["used"] <= 3); mv = np.linalg.norm(S["Q"][k] - S["S"][k], axis=1) / IN
    say(f"the patches: {S['seeds']:,} seeds of {L.n:,} cells, {m:,} patches, one a {CUBE / IN:.0f} in cube a side; STRONG {len(k):,} ({pc(len(k), m)}): ground {int((sort == 0).sum()):,}, built {int((sort == 1).sum()):,}. Why the rest are not, the first thing against each: " + ", ".join(f"{w} {int((S['why'] == i).sum()):,}" for i, w in enumerate(WORDS))
        + (f". The strong ones: {', '.join(f'{v:.0f}' for v in np.percentile(S['votes'][k], (20, 50, 80)))} spells at 20 / 50 / 80 in 100, {pc((S['walks'][k] > 1).sum(), len(k))} by two walks or more, nearest look under 13 ft {pc((S['near'][k] < NEARLY).sum(), len(k))}, moved from their seeds {' / '.join(f'{v:.1f}' for v in np.percentile(mv, (50, 80, 95)))} in at 50 / 80 / 95." if len(k) else "."))
    row = lambda by, z: (lambda g: f"{int(g.sum()):,} bold, merged {pc((by[g] == 1).sum(), g.sum())}, turned down {pc((by[g] == 2).sum(), g.sum())}, as they are {pc((by[g] == 0).sum(), g.sum())}")(ask_ & ((D["used"] > 1) == z))  # noqa: E731
    lost = ask_ & (D["used"] > 1) & (now == 1) & (far > MERGE[0]) & (np.nan_to_num(D["share"]) >= .5) & (D["fill"] == 0) & (D["rng"] < 8 * FT); why = D["weak"] & (now == 0) & ask_; up = D["z"] + lift(np.c_[D["P"][:, :2], D["z"]], off_dot) - D["P"][:, 2]; g = ask_ & (D["used"] == 1); alone = ask_ & (now == 2) & np.isnan(D["share"])
    say(f"the dots: ground {row(now, False)}; built {row(now, True)}. By the seeds' places alone (the null): ground {row(null, False)}; built {row(null, True)}. Weak dots that stay as they are, no strong patch in their column: {int(why.sum()):,}. Turned down though nobody else had looked there (weak ones all, beside a strong patch): {int(alone.sum()):,}. WHAT A DOWNSPOUT WOULD LOSE: built dots borne out, raw, from under 8 ft, merged from 3 to 6 in off: {int(lost.sum()):,}. "
        f"Every other dot is untouched, and mapcloud.bin keeps them all.")
    say("the heights: the file sets a dot on the ground of its own square foot from a walk's ground told a metre at a time, so on a slope it stands off by a part of a step; the patches are lifted by 3 ft blocks and do not. "
        + (f"So far off that the bold ground dots stand, 50 / 80 / 95 in 100: {' / '.join(f'{v:.1f}' for v in np.percentile(np.abs(up[g]), (50, 80, 95)) / IN)} in (the judge says what this alone gains)." if g.any() else "No bold ground dot."))
    said = dict(v=1, n=n, walks=[str(v) for v in names], aside=[bool(v) for v in aside], seeds=int(S["seeds"]), patches=m, strong=len(k)); f32 = lambda a: np.asarray(a, np.float32)  # noqa: E731
    out = dict(P=f32(S["P"][k]), seed=f32(S["S_file"][k]), facing=f32(S["N"][k]), votes=np.minimum(S["votes"][k], 65535).astype(np.uint16), walks=S["walks"][k].astype(np.uint8), who=S["who"][k].astype(np.uint32), near=f32(S["near"][k]), spread=f32(S["spread"][k]), used=D["used"][j].astype(np.uint8), kind=D["kind"][j].astype(np.uint8), rgb=D["rgb"][j].astype(np.uint8), dots=now, dots_null=null, up=np.clip(np.round(up * 1000), -32767, 32767).astype(np.int16))
    say(f"the time: the looks gathered {t1 - t0:.0f} s, fused {t2 - t1:.0f} s, asked {t3 - t2:.0f} s, in all {time.time() - t0:.0f} s; {memory()}.")
    if leave:
        try:                         # (a print of the bench: if it fails, the surface is kept all the same, and T8 is not told)
            said["left_out"] = leave_out(D, looks, L, S, k, names, aside, bits, lift, newest, say, most_s)
        except Exception as e_:
            say(f"A WALK LEFT OUT (T8): not done ({type(e_).__name__}: {str(e_)[:160]}). NOT TOLD")
    out["said"] = np.array(json.dumps(said)); return out


def leave_out(D, looks, L, S, k, names, aside, bits, lift, newest, say, most_s):
    """T8: each walk in turn left out, the others fused, and that walk's own raw looks from under 13 ft asked how far off along the facing they lie from each strong patch, and from the seed it was made from"""
    t0 = time.time(); W = len(looks); rows, notes, more = [], [], ""; K = kernels()
    for q in sorted(range(W), key=lambda v: str(names[v]), reverse=True):
        mine = L.walk == q; J = L.some(np.flatnonzero(mine & (L.r < NEARLY)))
        if aside[q] or not J.n or mine.all():
            notes.append(f"{q + 1}: {'out of its place, no judge' if aside[q] else 'no near look' if not J.n else 'alone'}"); continue
        if time.time() - t0 > most_s:
            notes.append(f"{q + 1}: NOT ASKED, the time was up"); continue
        others = [v if p != q else [] for p, v in enumerate(looks)]; T = surface(L.some(np.flatnonzero(~mine)), aside); T = strong(T, others, {**{v: D[v][D["walk"] != q] for v in ("P", "used")}}, lift, bits); g = np.flatnonzero(T["ok"]); o, G = grid(J.P); a, b = np.full(len(g), np.nan), np.full(len(g), np.nan)
        for X, to in ((T["Q"], a), (T["S"], b)):
            shared(K["own"], len(g), X[g], T["N"][g], J.P[o], J.F[o], *G, to)
        both = np.isfinite(a) & np.isfinite(b); sort = (np.asarray(D["used"][D["walk"] != q])[T["dot"][g]] > 1) + 0; none = np.flatnonzero(np.isnan(a) & np.isnan(b)); R = ASK.ask(T["Q"][g][none], T["Q"][g][none] + T["N"][g][none] * OUT_M, np.full(len(none), -1), np.full(len(none), -1), [v if p == q else [] for p, v in enumerate(looks)], reach=NEARLY); past = int(((R["through"] > R["yes"]) & (R["through"] >= .5)).sum()) if len(none) else 0
        rows.append((q, sort[both], np.abs(a[both]) / IN, np.abs(b[both]) / IN)); notes.append(f"{q + 1}: {len(g):,} strong without it, pairs told ground {int((sort[both] == 0).sum()):,}, built {int((sort[both] == 1).sum()):,}, past {past:,}")
        if q == newest:              # HOW FAR A NEW WALK MOVES WHAT STOOD (B5's rule for a reference, counted only)
            M = surface(L, aside, (T["Q"][g], T["N"][g])); d = np.abs(((M["Q"] - T["Q"][g]) * T["N"][g]).sum(1)); O = surface(L.some(np.flatnonzero(mine)), np.zeros(W, bool), (T["Q"][g], T["N"][g])); mv = d > 3 * IN; ok = mv & (O["votes"] >= 2) & (O["near"] < T["near"][g])
            more = f"THE NEWEST WALK ({q + 1}) moves {int(mv.sum()):,} of the {len(g):,} strong patches the others make by over 3 in ({100 * mv.mean() if len(g) else 0:.1f}%); of those its own look was the nearer one, with 2 spells or more, on {int(ok.sum()):,}."
    say("A WALK LEFT OUT (T8), by walk (past: it saw only farther things there): " + "; ".join(notes) + f". {time.time() - t0:.0f} s; {memory()}."); out = {}
    for z, nm in enumerate(("ground", "built")):
        a, b = (np.concatenate([r[i][r[1] == z] for r in rows]) if rows else np.zeros(0) for i in (2, 3)); by, on = [], 0; good = 0
        for r in rows:
            x, y = r[2][r[1] == z], r[3][r[1] == z]
            if len(x) >= 300:
                p, s = np.percentile(x, (50, 80)), np.percentile(y, (50, 80)); h = p[1] <= .9 * s[1] and p[0] <= s[0] + .2; on += 1; good += h; by.append(f"{r[0] + 1}: {s[1]:.1f} to {p[1]:.1f} ({len(x):,})")
        if len(a) < 2000 or on < 2:
            out[nm] = "NOT TOLD"
        else:
            p, s = np.percentile(a, (50, 80)), np.percentile(b, (50, 80)); out[nm] = "HOLDS" if p[1] <= .9 * s[1] and p[0] <= s[0] + .2 and 3 * good >= 2 * on else "FAILS"
        say(f"T8, {nm}, how far the left-out walk's own near looks lie off, 50 / 80 / 95 in 100, in: " + (f"the seeds {' / '.join(f'{v:.1f}' for v in np.percentile(b, (50, 80, 95)))}, the patches {' / '.join(f'{v:.1f}' for v in np.percentile(a, (50, 80, 95)))} of {len(a):,} pairs" if len(a) >= 50 else f"{len(a)} pairs, too few")
            + f"; at 80 by judging walk with 300 pairs, seeds to patches: {', '.join(by) or 'none'} (it asks 10% nearer at 80, not 0.2 in farther at 50, of 2,000 pairs, and the same of two thirds of those walks, two at least; {good} of {on} meet it). {out[nm]}")
    if more:
        say(more)
    return out


def memory():
    try:
        import resource
        return f"{resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1e6:.1f} GB at the most so far, the whole program's"
    except Exception:
        return "memory not told"


def in_lines(v, most=840):
    """A long line in pieces that each stand by themselves, cut after a stop, a semicolon or a comma (a lot of many walks; the log's lines are cut at 890)"""
    out = []
    while len(v) > most:
        k = max((v.rfind(z, 0, most) for z in (". ", "; ")), default=-1); k = k if k > most // 3 else v.rfind(", ", 0, most); k = k + 1 if k > 0 else most; out.append(v[:k].strip()); v = v[k:].strip()
    return out + [v]


def looks_kept(walks):
    """-> look_range (tenths of a metre), look_fill, look_spell (-1 not known), look_cam (cm from the dot, east north up), a row a dot in the file's order"""
    R = dict(look_range=[], look_fill=[], look_spell=[], look_cam=[])
    for w in walks:
        n = len(w["e"]); u, i = np.unique(np.asarray(w["pic"]), return_inverse=True) if n else (np.zeros(0, int), np.zeros(0, int)); of = w.get("spell", {}); R["look_range"].append(np.clip(np.round(np.asarray(w["rng"], float) * 10), 0, 65535).astype(np.uint16)); R["look_fill"].append((np.asarray(w["fill"]) > 0).astype(np.uint8)); R["look_spell"].append(np.array([of.get(int(p), -1) for p in u], np.int16)[i.ravel()] if n else np.zeros(0, np.int16))
        R["look_cam"].append(np.clip(np.round(np.stack([np.asarray(w[a], float) - np.asarray(w[b], float) for a, b in (("ce", "e"), ("cn", "n"), ("ch", "h"))], 1) * 100), -32767, 32767).astype(np.int16) if n else np.zeros((0, 3), np.int16))
    return {k: np.concatenate(v) for k, v in R.items()}


def of_walks(path, walks, E, N, H, share, say, leave=True):
    """What surfaces.py's write_cloud calls. Reads and changes nothing: one file more, surface.npz beside `path`, and lines that begin ONE SURFACE"""
    to = os.path.join(os.path.dirname(os.path.abspath(path)), "surface.npz")
    if os.path.exists(to):
        os.remove(to)
    tell = lambda v: [say("ONE SURFACE, " + x) for x in in_lines(v)]  # noqa: E731
    try:
        kernels()
    except Exception as e_:
        tell(f"not made: numba is not here ({type(e_).__name__})."); return
    if share is None or not any(w.get("ask") for w in walks):
        tell("not made: the points were not asked of the other looks (the word asked-share)."); return
    n = [len(w["e"]) for w in walks]; assert sum(n) == len(E) == len(share), "the dots are not the walks'"; c = lambda f, t=None: np.concatenate([np.asarray(f(w), t) for w in walks])  # noqa: E731
    D = dict(P=np.stack([E, N, H], 1).astype(np.float64), z=c(lambda w: (w["h"] + w["gy"]) * w.get("surf", (0, 1.))[1], np.float64), used=c(lambda w: w["used"]), kind=c(lambda w: w["kind"]), rgb=np.concatenate([w["rgb"] for w in walks]), share=np.asarray(share, np.float64), fill=c(lambda w: w["fill"]), rng=c(lambda w: w["rng"], np.float64), walk=np.repeat(np.arange(len(walks)), n))      # (the asking's cameras are in the map's metres and its points' heights in the walk's own: here both in the map's)
    ok = np.isfinite(D["P"]).all(1) & np.isfinite(D["z"]); assert ok.all(), "a dot with no place"
    out = build(D, [w.get("ask") or [] for w in walks], [w.get("surf", ([], 1.))[0] for w in walks], [w["name"] for w in walks], [bool(w["built"]) for w in walks], tell, leave)
    if out is not None:
        try:      # EACH DOT'S OWN LOOK, for wall_dots_why.py (6.114, W7): how far the camera stood, whether its depth was filled in, its spell of 10 s, and where the camera stood from it. mapcloud.bin holds none of them; nothing else reads them
            out.update(looks_kept(walks))
        except Exception as e_:
            tell(f"each dot's own look: not kept ({type(e_).__name__}: {str(e_)[:120]}).")
        with open(to + ".part", "wb") as f:
            np.savez_compressed(f, **out)
        os.replace(to + ".part", to); tell(f"kept as surface.npz ({os.path.getsize(to) / 1e6:.1f} MB): {len(out['P']):,} strong patches, and a byte a dot for {len(E):,} dots.")
