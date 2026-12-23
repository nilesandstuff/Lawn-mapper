"""
WHAT THE TWIN'S OWN DEPTH PICTURES SAY, PASS BY PASS, AND WHERE THEY SAW THE AIR EMPTY (core session, 2026-12-23;
docs/TWIN-TUNING.md I4 and "FLOORS").

The twin is to check the AR. Its fused cloud cannot say how sure it is of itself: the fusing draws one thin sheet
whether it is right or not, and stands behind the true wall where two passes disagree. The two captures' depth pictures
can: here every wall cell, square of ground and slice of trunk gets its place FROM EACH PASS APART (a pass ends when
nothing has looked at the thing for 30 s), and every 4 in of air gets how many passes looked through it, stopped in it,
or could not say. Each capture's depth is held only to its OWN solve's matched points, never to the twin, so the second
capture is a second opinion. Nothing of the app's is used, and no frame is chosen for agreeing with the twin (the one
exception, said below, is for the air alone).

    python -I tune_witness.py air    <locked|second> <store dir> <model dir> <out air-X.npz>  [--known x.ply] [--other <cap> <store dir> <model dir>]
    python -I tune_witness.py ground <locked|second> <store dir> <model dir> <out passes-ground-X.npz>
    python -I tune_witness.py faces  <locked|second> <store dir> <model dir> <faces.npz> <out passes-faces-X.npz>
    python -I tune_witness.py trunks <locked|second> <store dir> <model dir> <trunks.npz> <out passes-trunks-X.npz>
    python -I tune_witness.py floors <out.json> [--ground locked.npz second.npz] [--faces a b] [--trunks a b] [--sure sure.npz]
    python -I tune_witness.py --selftest
  each of the first four also takes  --fps 4  --erased <erased-reference-*.json> ...  --straight
  (--straight: the lens taken as having no bend, as everything before this did; to see what the bend does to the passes'
  agreement, docs/TWIN-TUNING.md 6.1. Never for a table something is judged by.)

  <store dir>  the Modal volume's out/store: depth_mm.npy K.npy c2w.npy sky.npy kept.npy go.npy, about.json if there
  <model dir>  that capture's COLMAP model: cameras.bin images.bin points3D.bin
  frames of the second capture that the solver gave no camera, or placed while it wandered (5:45 to 14:50), are not used
  a store whose frames cannot be told in the solve STOPS the run: nothing would hold its depth, nor say which second is which

THE AIR (air_grid). Boxes of 4 in. One frame a second looks at every box in its view: THROUGH when everything the depth
picture shows in a window round the box (3.5 in to each side, 2 cells at least) stands farther than the box's near side
by 10 in or 6%, whichever is more, or is sure sky; HIT when the depth stops in the box, 40 ft off at most; UNSAID when it
stops there from farther than that, or when a tenth of the box's own cells, or a quarter of the window's, were left
without a depth (the depth model's least sure cells were blanked, and those are the limbs). A pass is one answer however
many frames it has. AIR = `need` passes through, none stopped, and at most 40% of the passes unsaid (air_of).
THE NEARER LOOK IS THE BETTER WITNESS: where looks from within 16 ft settle a box (`need` passes through it, or 2 stopped
in it), they alone are counted. A depth 2% out is 2 in at 8 ft and 10 in at 40. On a made-up yard walked near and far
with depth 2% out, the far looks at a wall stopped a foot before it, in air the near ones had seen through: none of the
places a foot before it read empty, and 68% read as a thing standing. With this it is 77% and 1%.
Two things are tuned, the window and `need`, on things known to stand (they must not read as air: under 0.5% of flat
ones) and on points put 1 ft before known walls and looked past on 2 passes or more from within 13 ft (they must: 90%).
Known things come from the OTHER capture or from the locked cloud. A frame whose sight goes through more than 3% of the
known flat things in its view has a camera that stands wrong and is left out OF THE AIR ONLY (told by one half of the
known things, the test made on the other).

Everything is metres in the twin's frame (y up) unless a name says otherwise; what is printed is inches, feet, shares and
seconds, never a place.
"""
import base64
import gzip
import json
import mmap
import os
import re
import sys
import time
import zlib

import numpy as np

import numba as nb

IN, FT = 39.37, 0.3048
GAP = 30.0                 # s with nobody looking: a new pass
CELL_MID = 0.5             # a cell's middle in the lens' numbers (COLMAP's: the first cell runs from 0 to 1)
BAD_SECOND = (5 * 60 + 45.0, 14 * 60 + 50.0)      # the second capture's solver wandered here (SCAN-PLAN 212)
WEAK_LOCKED = (60.0, 180.0)                       # the locked walk's weakly tied stretch
AIR_CELL, AIR_NEAR, AIR_FAR, HIT_FAR = 0.10, 1.0, 25.0, 12.0          # past HIT_FAR a stop is good to a foot or two only: it says neither that a thing stands there nor that the place is empty
BY_NEAR = 5.0                                     # looks from nearer than this (16 ft) are heard before all others
AIR_FRONT, AIR_FRONT_SHARE = 10 / IN, 0.06        # what stands behind must stand this much behind the box's near side (half a box less from its middle)
FOOT_UNSAID, WIN_UNSAID = 0.10, 0.25
WINDOWS, NEEDS = (3.5 / IN, 5.0 / IN, 7.0 / IN), (2, 3, 4)
RADII = np.array([2, 3, 4, 5, 6, 7, 8, 10, 12, 14, 16, 19, 22, 26, 30, 35, 40, 48, 56, 64], np.int64)      # each at most twice the one before, less one: see _pyramid
ERASED_BOX = 2.4 / IN


def pct(a, q=(50, 80, 95)):
    a = np.asarray(a, np.float64)
    a = a[np.isfinite(a)]
    return [float(np.percentile(a, p)) for p in q] if len(a) else [float("nan")] * len(q)


def inches(a, q=(50, 80, 95), n=1):
    return " / ".join(f"{v * IN:.{n}f}" for v in pct(a, q))


def plain(x):
    """For a JSON file others than Python read: no NaN."""
    return {k: plain(v) for k, v in x.items()} if isinstance(x, dict) else [plain(v) for v in x] if isinstance(x, (list, tuple)) else None if isinstance(x, float) and not np.isfinite(x) else x


def fold_of(x, z):
    """The fold of the 8 m tile a place lies in (docs/TWIN-TUNING.md 5; tune_clean.fold_of). Fold 3 is the lock box."""
    t = np.floor(np.stack([np.asarray(x, float).ravel(), np.asarray(z, float).ravel()], 1) / 8).astype(np.int64)
    u, g = np.unique(t, axis=0, return_inverse=True)
    return np.array([zlib.crc32(f"tt1:{a}:{b}".encode()) % 4 for a, b in u], np.int8)[g.ravel()] if len(u) else np.zeros(0, np.int8)


class Tick:
    """Says how far a long job is, once a minute."""

    def __init__(self, what, n, say=print, every=60.0):
        self.what, self.n, self.say, self.every, self.t0, self.last = what, n, say, every, time.time(), time.time()

    def __call__(self, i, more=""):
        if time.time() - self.last > self.every:
            self.last = time.time()
            self.say(f"    {self.what}: {i:,} of {self.n:,}, {time.time() - self.t0:.0f} s{more}", flush=True)


# ------------------------------------------------------------------ COLMAP's model, read fast

@nb.njit(cache=True)
def _hop(b, o, n, head, each):
    """Where each record begins, in a file of records of `head` bytes, a u64 count at head - 8, and `each` bytes a count."""
    at = np.empty(n + 1, np.int64)
    for i in range(n):
        at[i] = o
        c = np.uint64(0)
        for k in range(8):
            c |= np.uint64(b[o + head - 8 + k]) << np.uint64(8 * k)
        o += head + each * np.int64(c)
    at[n] = o
    return at


class Model:
    """A COLMAP binary model: .names and .row {name: its row}; by row .R (world to camera), .c (centre), .cam; .lens by
    camera; .sightings(row)."""
    TWO = np.dtype([("x", "<f8"), ("y", "<f8"), ("id", "<i8")])

    def __init__(self, d, say=print):
        import struct
        t = time.time()
        with open(os.path.join(d, "cameras.bin"), "rb") as f:
            b = f.read()
        NP = {0: 3, 1: 4, 2: 4, 3: 5, 4: 8, 5: 8, 6: 12, 7: 5, 8: 4, 9: 5, 10: 12}
        self.lens, o = {}, 8
        for _ in range(struct.unpack_from("<Q", b, 0)[0]):
            cid, mid, w, h = struct.unpack_from("<iiQQ", b, o); o += 24
            p = struct.unpack_from(f"<{NP.get(mid, 4)}d", b, o); o += 8 * len(p)
            fx, fy, cx, cy = (p[0], p[0], p[1], p[2]) if mid in (0, 2, 3, 8, 9) else p[:4]
            k1, k2 = (p[3], p[4] if mid == 3 else 0.0) if mid in (2, 3) else (p[4], p[5]) if mid == 4 else (0.0, 0.0)
            self.lens[cid] = dict(w=int(w), h=int(h), fx=fx, fy=fy, cx=cx, cy=cy, k1=k1, k2=k2, kind=mid)
        self.f = open(os.path.join(d, "images.bin"), "rb")
        self.b = mmap.mmap(self.f.fileno(), 0, access=mmap.ACCESS_READ)
        n, o = struct.unpack_from("<Q", self.b, 0)[0], 8
        self.names, q, self.at, self.cam = [], [], [], []
        for _ in range(n):
            r = struct.unpack_from("<I4d3dI", self.b, o); o += 64
            e = self.b.find(b"\0", o); nm = self.b[o:e].decode(); o = e + 1
            self.names.append(nm if nm.startswith("new/") else os.path.basename(nm))      # another walk's frames keep their folder: their numbers are the first walk's too
            c = struct.unpack_from("<Q", self.b, o)[0]; o += 8
            self.at.append((o, c)); o += 24 * c
            q.append(r[1:8]); self.cam.append(r[8])
        q = np.array(q, np.float64).reshape(-1, 7)
        w, x, y, z = q[:, :4].T / np.linalg.norm(q[:, :4], axis=1)
        self.R = np.stack([1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w), 2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w),
                           2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)], 1).reshape(-1, 3, 3)
        self.tz = q[:, 6]
        self.c = -np.einsum("nji,nj->ni", self.R, q[:, 4:7])
        self.row = {nm: i for i, nm in enumerate(self.names)}
        p = np.memmap(os.path.join(d, "points3D.bin"), np.uint8, "r")
        m = int(np.frombuffer(p[:8].tobytes(), "<u8")[0])
        at = _hop(np.asarray(p), 8, m, 51, 8)
        P3 = np.dtype([("id", "<i8"), ("xyz", "<f8", 3), ("rgb", "u1", 3), ("err", "<f8"), ("n", "<u8")])
        got = []
        for a in range(0, m, 400000):
            got.append(np.frombuffer(np.asarray(p)[at[a:min(m, a + 400000)][:, None] + np.arange(51)].tobytes(), P3))
        P = np.concatenate(got) if got else np.zeros(0, P3)
        good = (P["err"] <= 1.5) & (P["n"] >= 3)                 # seen in 3 frames or more, within 1.5 px
        P = P[good]
        self.xyz = P["xyz"].astype(np.float64)
        self.look = np.full(int(P["id"].max()) + 2 if len(P) else 1, -1, np.int32)
        self.look[P["id"]] = np.arange(len(P))
        say(f"    the solve: {n:,} frames, {m:,} matched points ({len(P):,} worth holding to), read in {time.time() - t:.0f} s", flush=True)

    def sightings(self, i):
        """Frame i's matched points: x, y (its own pixels) and the depth along its axis in the SOLVE's units."""
        o, c = self.at[i]
        p = np.frombuffer(self.b, self.TWO, count=c, offset=o)
        k = np.where((p["id"] >= 0) & (p["id"] < len(self.look)), p["id"], len(self.look) - 1)
        j = self.look[k]
        ok = (j >= 0) & (p["id"] >= 0)
        return p["x"][ok], p["y"][ok], self.xyz[j[ok]] @ self.R[i, 2] + self.tz[i]


def similarity(A, B):
    """B ~ s R A + T (video_dense_modal.similarity)."""
    ma, mb = A.mean(0), B.mean(0)
    X, Y = A - ma, B - mb
    U, S, Vt = np.linalg.svd(Y.T @ X / len(A))
    D = np.diag([1, 1, np.sign(np.linalg.det(U @ Vt))])
    R = U @ D @ Vt
    s = float(np.trace(np.diag(S) @ D) / (X ** 2).sum() * len(A))
    return s, R, mb - s * R @ ma


def erased_points(j):
    """What the owner rubbed out of a view (scan/public/reference-erased.js; copied from video_ref.erased_cm) -> (n,3) metres."""
    if isinstance(j, dict) and isinstance(j.get("z"), str):
        d = np.frombuffer(gzip.decompress(base64.b64decode(j["z"])), "<i4")
        return np.cumsum(d[: len(d) // 3 * 3].reshape(-1, 3).astype(np.int64), axis=0) / 100.0
    if isinstance(j, dict) and isinstance(j.get("cm"), str):
        d = np.frombuffer(base64.b64decode(j["cm"]), "<i4")
        return d[: len(d) // 3 * 3].reshape(-1, 3) / 100.0
    raise SystemExit("    STOPPED: a file of what was rubbed out is in no form known here")


def held_locally(depth, Kp, K, obs, cells=(7, 12), most=0.10, edge=0.05, lean=0.75):
    """A frame's depth held, place by place, to its OWN solve's matched points. Copied from video_dense_modal.held_locally,
    so the depth here is the depth the locked twin was drawn from, but for one thing: a matched point goes to the cell it
    falls in, as the rays below take it (there both were half a cell the other way, which comes to the same). The picture in
    7 x 12 places; in each the middle of log(matched depth / the model's depth) over points that lie on one surface (the
    cells round them within 5%) and within 10% already; smoothed with the neighbours, leaning to no change where points
    are few; spread back and multiplied in. -> (the depth corrected, how many matched points spoke)."""
    if obs is None or not len(obs[0]):
        return depth, 0
    H, W = depth.shape
    u = np.floor((obs[0] - K[0, 2]) / K[0, 0] * Kp[0, 0] + Kp[0, 2]).astype(np.int64)
    v = np.floor((obs[1] - K[1, 2]) / K[1, 1] * Kp[1, 1] + Kp[1, 2]).astype(np.int64)
    ok = (u >= 1) & (u < W - 1) & (v >= 1) & (v < H - 1) & (obs[2] > 0.25)
    u, v, z = u[ok], v[ok], obs[2][ok]
    if len(u) < 8:
        return depth, 0
    nb_ = np.stack([depth[v + a, u + b] for a in (-1, 0, 1) for b in (-1, 0, 1)])
    d = nb_[4]
    ok = (nb_.min(0) > 0.25) & (nb_.max(0) - nb_.min(0) < edge * d)
    if ok.sum() < 8:
        return depth, 0
    lr = np.log(z[ok] / d[ok])
    m = np.abs(lr) < most
    if m.sum() < 8:
        return depth, 0
    lr = lr[m]
    gh, gw = cells
    G = gh * gw
    ci = np.minimum(v[ok][m] * gh // H, gh - 1) * gw + np.minimum(u[ok][m] * gw // W, gw - 1)
    o = np.lexsort((lr, ci)); cs, ls = ci[o], lr[o]
    a0 = np.searchsorted(cs, np.arange(G)); a1 = np.searchsorted(cs, np.arange(G), side="right")
    Nc = (a1 - a0).astype(np.float64)
    med = np.where(Nc > 0, ls[np.minimum(a0 + (a1 - a0) // 2, len(ls) - 1)], 0.0)
    S = (med * Nc).reshape(gh, gw); Nc = Nc.reshape(gh, gw)

    def blur(A):
        B = np.pad(A, 1)
        return (4 * B[1:-1, 1:-1] + 2 * (B[:-2, 1:-1] + B[2:, 1:-1] + B[1:-1, :-2] + B[1:-1, 2:]) + B[:-2, :-2] + B[:-2, 2:] + B[2:, :-2] + B[2:, 2:]) / 16.0
    Fg = blur(S) / (blur(Nc) + lean)
    yy = np.clip((np.arange(H) + 0.5) * gh / H - 0.5, 0, gh - 1); xx = np.clip((np.arange(W) + 0.5) * gw / W - 0.5, 0, gw - 1)
    y0 = np.minimum(yy.astype(int), gh - 2); x0 = np.minimum(xx.astype(int), gw - 2)
    fy = (yy - y0)[:, None]; fx = (xx - x0)[None, :]
    Ff = (Fg[y0][:, x0] * (1 - fy) + Fg[y0 + 1][:, x0] * fy) * (1 - fx) + (Fg[y0][:, x0 + 1] * (1 - fy) + Fg[y0 + 1][:, x0 + 1] * fy) * fx
    return (depth * np.exp(Ff)).astype(np.float32), int(m.sum())


def well_inside(mask, r=3):
    """A mask with its edge taken off (video_dense_modal.well_inside)."""
    c = np.pad(np.cumsum(np.cumsum(mask.astype(np.int32), 0), 1), ((1, 0), (1, 0)))
    H, W = mask.shape
    y0 = np.clip(np.arange(H) - r, 0, H); y1 = np.clip(np.arange(H) + r + 1, 0, H)
    x0 = np.clip(np.arange(W) - r, 0, W); x1 = np.clip(np.arange(W) + r + 1, 0, W)
    n = c[y1][:, x1] - c[y0][:, x1] - c[y1][:, x0] + c[y0][:, x0]
    return mask & (n == (y1 - y0)[:, None] * (x1 - x0)[None, :])


def pass_numbers(t, gap=GAP):
    """Times in order -> each one's pass: a new one where nothing looked for `gap` seconds."""
    t = np.asarray(t, np.float64)
    return np.r_[0, np.cumsum(np.diff(t) > gap)].astype(np.int64) if len(t) else np.zeros(0, np.int64)


# ------------------------------------------------------------------ a frame's cells as points

@nb.njit(cache=True)
def _rays(H, W, fx, fy, cx, cy, k1, k2):
    """Each cell's middle as x/z, y/z, the lens' bend taken out."""
    out = np.empty((H, W, 2))
    for v in range(H):
        for u in range(W):
            xd, yd = (u + CELL_MID - cx) / fx, (v + CELL_MID - cy) / fy
            x, y = xd, yd
            if k1 != 0.0 or k2 != 0.0:
                for _ in range(8):
                    r2 = x * x + y * y
                    g = 1 + k1 * r2 + k2 * r2 * r2
                    x, y = xd / g, yd / g
            out[v, u, 0], out[v, u, 1] = x, y
    return out


@nb.njit(cache=True)
def _smooth(z, v, u):
    """No step of 5% between neighbouring cells within 2 cells of this one."""
    H, W = z.shape
    for a in range(max(0, v - 2), min(H, v + 3)):
        for b in range(max(0, u - 2), min(W, u + 3)):
            p = z[a, b]
            if p <= 0:
                continue
            if b + 1 < min(W, u + 3):
                q = z[a, b + 1]
                if q > 0 and abs(p - q) > 0.05 * min(p, q):
                    return False
            if a + 1 < min(H, v + 3):
                q = z[a + 1, b]
                if q > 0 and abs(p - q) > 0.05 * min(p, q):
                    return False
    return True


@nb.njit(cache=True)
def _surface(z, rays, R, C, step, zmax, cosmin):
    """Every step-th cell: its point, its normal from the depth's own slope (over 2 cells each way, toward the camera)
    and whether it is good for a surface."""
    H, W = z.shape
    vs, us = np.arange(step // 2, H, step), np.arange(step // 2, W, step)
    P = np.zeros((len(vs), len(us), 3)); N = np.zeros((len(vs), len(us), 3)); good = np.zeros((len(vs), len(us)), np.bool_)
    a = np.zeros(3); b = np.zeros(3); n = np.zeros(3)
    for i in range(len(vs)):
        for j in range(len(us)):
            v, u = vs[i], us[j]
            d = z[v, u]
            if d <= 0:
                continue
            x, y = rays[v, u, 0], rays[v, u, 1]
            for k in range(3):
                P[i, j, k] = C[k] + d * (R[k, 0] * x + R[k, 1] * y + R[k, 2])
            if v < 2 or v >= H - 2 or u < 2 or u >= W - 2 or d > zmax:
                continue
            l, r, t, w = z[v, u - 2], z[v, u + 2], z[v - 2, u], z[v + 2, u]
            if l <= 0 or r <= 0 or t <= 0 or w <= 0 or not _smooth(z, v, u):
                continue
            a[0] = r * rays[v, u + 2, 0] - l * rays[v, u - 2, 0]; a[1] = r * rays[v, u + 2, 1] - l * rays[v, u - 2, 1]; a[2] = r - l
            b[0] = w * rays[v + 2, u, 0] - t * rays[v - 2, u, 0]; b[1] = w * rays[v + 2, u, 1] - t * rays[v - 2, u, 1]; b[2] = w - t
            n[0] = b[1] * a[2] - b[2] * a[1]; n[1] = b[2] * a[0] - b[0] * a[2]; n[2] = b[0] * a[1] - b[1] * a[0]
            s = (n[0] ** 2 + n[1] ** 2 + n[2] ** 2) ** 0.5
            if s < 1e-12:
                continue
            c = -(n[0] * x + n[1] * y + n[2]) / s / (x * x + y * y + 1) ** 0.5
            if c < 0:
                s, c = -s, -c
            for k in range(3):
                N[i, j, k] = (R[k, 0] * n[0] + R[k, 1] * n[1] + R[k, 2] * n[2]) / s
            good[i, j] = c >= cosmin
    return P, N, good


class Store:
    """ONE CAPTURE'S DEPTH PICTURES, each held to its own solve. .n .H .W; .t (n,) s; .use (n,) bool; .weak (n,) bool;
    .carried (n,) bool; .K (n,3,3) of the depth picture; .c2w (n,4,4) camera (x right, y down, z forward) to twin;
    .names; .unit metres to one of the solve's units; .bend (k1, k2) as used, (0, 0) when too small to matter (or when
    `straight`, a trial: the lens taken as having none); .spoke {frame: the matched points its depth was held to}."""

    def __init__(self, dir, model_dir, cap, erased=None, fps=4.0, say=print, straight=False):
        assert cap in ("locked", "second"), "cap is locked or second"
        self.cap, self.say = cap, say
        self.mm = np.load(os.path.join(dir, "depth_mm.npy"), mmap_mode="r")
        self.n, self.H, self.W = self.mm.shape
        self.K, self.c2w = np.load(os.path.join(dir, "K.npy")).astype(np.float64), np.load(os.path.join(dir, "c2w.npy")).astype(np.float64)
        self._sky = np.load(os.path.join(dir, "sky.npy"), mmap_mode="r")
        opt = lambda x: np.load(os.path.join(dir, x), mmap_mode="r") if os.path.exists(os.path.join(dir, x)) else None
        self._kept, self.go = opt("kept.npy"), opt("go.npy")
        assert len(self.K) == len(self.c2w) == len(self._sky) == self.n, "the store's parts do not hold the same frames"
        say(f"  THE {cap.upper()} CAPTURE'S DEPTH PICTURES: {self.n:,} of {self.W} x {self.H}", flush=True)
        self.model = M = Model(model_dir, say)
        names = []
        if os.path.exists(os.path.join(dir, "about.json")):
            names = json.load(open(os.path.join(dir, "about.json"))).get("names") or []
        mine = np.array([nm.startswith("new/") for nm in M.names]) == (cap == "second")
        if not mine.any():
            raise SystemExit(f"    the model holds no frame of the {cap} capture")
        C = self.c2w[:, :3, 3]
        if len(names) != self.n:
            names, said = self._which(C, np.flatnonzero(mine))
            say(f"    the store does not say which frame is which: {said}", flush=True)
        self.names = names
        row = np.array([M.row.get(nm if nm.startswith("new/") else os.path.basename(nm), -1) if nm else -1 for nm in names])
        self.row = row
        num = [re.search(r"(\d+)\.\w+$", nm or "") for nm in names]
        self.t = np.array([(int(m.group(1)) - 1) / fps if m else np.nan for m in num])
        if np.isnan(self.t).any():
            ok = np.flatnonzero(~np.isnan(self.t))
            say(f"    {self.n - len(ok):,} frames have no number: their second is read off their place between the others'", flush=True)
            self.t = np.interp(np.arange(self.n), ok, self.t[ok]) if len(ok) > 1 else np.arange(self.n) / fps
        # one turn, shift and size between the solve and the twin's frame; and does each camera stand where the solve has it?
        self.carried = row < 0
        self.use = np.zeros(self.n, bool)
        k = np.flatnonzero(~self.carried)
        if len(k) < max(10, 0.5 * self.n):
            raise SystemExit(f"    STOPPED: only {len(k):,} of the store's {self.n:,} frames could be told in the solve. Is this the model its cameras came from?")
        s, R, T = similarity(M.c[row[k]], C[k])
        off = np.linalg.norm(s * (M.c[row[k]] @ R.T) + T - C[k], axis=1)
        q = off < max(0.05, 3 * np.median(off))
        s, R, T = similarity(M.c[row[k[q]]], C[k[q]])
        off = np.linalg.norm(s * (M.c[row[k]] @ R.T) + T - C[k], axis=1)
        tr = np.einsum("nij,nij->n", np.einsum("ij,nkj->nik", R, M.R[row[k]]), self.c2w[k][:, :3, :3])
        deg = np.degrees(np.arccos(np.clip((tr - 1) / 2, -1, 1)))
        self.use[k] = (off < 1 / IN) & (deg < 0.5)
        self.unit = s
        say(f"    the store's cameras against the solve's (one turn, shift and size, {s:.4f} m to its unit): {np.median(off) * IN:.2f} in and {np.median(deg):.3f} deg apart in the middle; {int((~self.use[k]).sum()):,} over 1 in or half a degree, not used", flush=True)
        self.weak = np.zeros(self.n, bool)
        if cap == "second":
            bad = (self.t >= BAD_SECOND[0]) & (self.t <= BAD_SECOND[1])
            say(f"    not used: {int(self.carried.sum()):,} frames the solver gave no camera (carried by the app's motion), {int((bad & ~self.carried).sum()):,} more from 5:45 to 14:50 (the solver wandered)", flush=True)
            self.use &= ~bad
        else:
            self.weak = (self.t >= WEAK_LOCKED[0]) & (self.t <= WEAK_LOCKED[1])
            if self.carried.any():
                say(f"    not used: {int(self.carried.sum()):,} frames that could not be told in the solve", flush=True)
        say(f"    USED: {int(self.use.sum()):,} frames{f', {int((self.weak & self.use).sum()):,} of them in the weakly tied stretch 1:00 to 3:00' if cap == 'locked' else ''}; at {fps:g} frames a second the capture runs to {self.t.max() / 60:.1f} min", flush=True)
        if not self.use.any():
            raise SystemExit("    STOPPED: no frame of it may be used")
        # the lens' bend: the depth pictures were drawn as if there were none
        cams, many = np.unique(np.array(M.cam)[row[k]], return_counts=True)
        L = self.lens = M.lens[int(cams[many.argmax()])]
        if len(cams) > 1:
            say(f"    MIND: the solve gave its frames {len(cams)} lenses; the one most of them have ({100 * many.max() / many.sum():.0f}%) is taken for all", flush=True)
        # which way a cell looks is the solve's lens' to say, whatever length the depth model was told
        q = L["fx"] * self.W / L["w"] / float(np.median(self.K[:, 0, 0]))
        if abs(q - 1) > 0.002:
            say(f"    THE DEPTH MODEL WAS GIVEN A LENS {100 * (1 / q - 1):+.1f}% FROM THE SOLVE'S: the solve's is used", flush=True)
            self.K[:, 0, 0] *= q; self.K[:, 1, 1] *= q
        big = (abs(L["k1"]) > 0.01 or abs(L["k2"]) > 0.01) and not straight
        self.bend = (L["k1"], L["k2"]) if big else (0.0, 0.0)
        c = np.array([self.W / 2 / self.K[0, 0, 0], self.H / 2 / self.K[0, 1, 1]]); r2 = float((c ** 2).sum())
        say(f"    the lens: {L['fx']:.1f} px at {L['w']} across, bend {L['k1']:+.4f}" + (f", {L['k2']:+.4f}" if L["k2"] else "") + f": {'TAKEN OUT of every ray' if big else 'LEFT IN, as asked: a trial, no table to judge by' if straight else 'too small to matter, left alone'} (at a picture's corner it turns a ray {np.degrees(np.sqrt(r2) * abs(L['k1']) * r2 / (1 + r2)):.2f} deg)"
            + ("" if L["kind"] in (0, 1, 2, 3, 4) else "; A LENS OF A KIND NOT HANDLED: taken as having no bend"), flush=True)
        self.K0 = np.array([[L["fx"], 0, L["cx"]], [0, L["fy"], L["cy"]], [0, 0, 1.0]])
        self._obs, self._last, self._ray, self.size, self.spoke = {}, (-1, None, None, None), {}, None, {}
        self._check()
        E = [np.asarray(e, np.float64).reshape(-1, 3) if isinstance(e, np.ndarray) else erased_points(json.load(open(e))) for e in ([] if erased is None else [erased] if isinstance(erased, (str, np.ndarray)) else erased)]
        self.erased = np.concatenate(E) if E else np.zeros((0, 3))
        self._rub = np.unique(self._box(self.erased)) if len(self.erased) else np.zeros(0, np.int64)
        if E:
            say(f"    rubbed out by the owner: {len(self.erased):,} points, {len(self._rub):,} boxes of 2.4 in; judged neither way", flush=True)

    def _which(self, C, rows):
        """THE FRAMES NAMED BY THEIR CAMERAS: the store keeps the solve's cameras but for one turn, shift and size. How one
        camera is turned against another is the same in both, so one frame of the store is laid on every camera of the
        solve in turn; it is the right one when frames from all over the walk then each find a camera turned as they are.
        That gives the turn, the cameras so found the shift and size, and each frame is then the one it stands on."""
        from scipy.spatial import cKDTree
        M = self.model
        A, RA, RB = M.c[rows], M.R[rows].transpose(0, 2, 1), self.c2w[:, :3, :3]
        tree, k, same = cKDTree(RA.reshape(-1, 9)), np.unique(np.linspace(0, self.n - 1, 41).astype(int)), 0.003      # 0.12 degrees
        off, j = np.full(self.n, np.inf), np.zeros(self.n, int)
        for a in k[len(k) // 2:]:                                # (a frame the solve does not hold finds nothing: the next is tried)
            d = tree.query(np.einsum("rij,njk->rnik", RA, np.einsum("ji,njk->nik", RB[a], RB[k])).reshape(-1, 9), distance_upper_bound=same, workers=-1)[0].reshape(len(rows), -1)
            r = int(np.isfinite(d).sum(1).argmax())
            if np.isfinite(d[r]).sum() < 0.5 * len(k):
                continue
            d, j = tree.query(np.einsum("ji,njk->nik", RB[a] @ RA[r].T, RB).reshape(-1, 9), distance_upper_bound=same, workers=-1)
            q = np.isfinite(d)
            for _ in range(3):                                   # (two frames of one stand turned alike: the place parts them)
                s, R, T = similarity(A[j[q]], C[q])
                off, j = cKDTree(np.c_[s * (A @ R.T) + T, np.einsum("ij,njk->nik", R, RA).reshape(-1, 9)]).query(np.c_[C, RB.reshape(-1, 9)])
                q = off <= max(0.002, 3 * np.median(off))
            break
        ok = off < 0.005
        names = [M.names[rows[j[i]]] if ok[i] else "" for i in range(self.n)]
        if ok.mean() < 0.5:
            return [""] * self.n, f"and they could not be told by their cameras either (only {100 * ok.mean():.0f}% fell on one)"
        return names, f"told by their cameras, {int(ok.sum()):,} of {self.n:,} within {off[ok].max() * IN:.2f} in"

    def _box(self, P):
        q = np.floor(np.asarray(P) / ERASED_BOX).astype(np.int64) + (1 << 19)
        return (q[..., 0] << 40) | (q[..., 1] << 20) | q[..., 2]

    def rubbed(self, P):
        """Which points lie in a 2.4 in box the owner rubbed out."""
        if not len(self._rub):
            return np.zeros(np.asarray(P).shape[:-1], bool)
        k = self._box(P)
        return self._rub[np.minimum(np.searchsorted(self._rub, k), len(self._rub) - 1)] == k

    def obs(self, i):
        """Frame i's matched points: x, y in the full frame's pixels, depth in metres; None where it has none."""
        if self.row[i] < 0:
            return None
        if i not in self._obs:
            x, y, z = self.model.sightings(self.row[i])
            self._obs[i] = (x.astype(np.float64), y.astype(np.float64), z * self.unit)
        return self._obs[i]

    def _raw(self, i):
        d = np.asarray(self.mm[i], np.float32) / 1000.0
        return d if self.size is None else (d * self.size[i]).astype(np.float32)

    def _check(self):
        """Is the one number a frame (its depth to its matched points' middle) in the store already? And what does
        holding place by place do, told on matched points left out of it?"""
        f = np.flatnonzero(self.use & (self.row >= 0))
        if not len(f):
            return
        r, sizes, a, b, rng = f[np.unique(np.linspace(0, len(f) - 1, 120).astype(int))], [], [], [], np.random.default_rng(1)

        def ratio(d, i, o):
            u = np.floor((o[0] - self.K0[0, 2]) / self.K0[0, 0] * self.K[i, 0, 0] + self.K[i, 0, 2]).astype(int); v = np.floor((o[1] - self.K0[1, 2]) / self.K0[1, 1] * self.K[i, 1, 1] + self.K[i, 1, 2]).astype(int)
            ok = (u >= 0) & (u < self.W) & (v >= 0) & (v < self.H) & (o[2] > 0.25)
            q = d[v[ok], u[ok]]
            return (o[2][ok][q > 0.25] / q[q > 0.25])
        for i in r:
            o, d = self.obs(i), self._raw(i)
            q = ratio(d, i, o)
            if len(q) < 25:
                continue
            sizes.append(np.median(q))
            h = rng.random(len(o[0])) < 0.5
            d2, n = held_locally(d, self.K[i], self.K0, tuple(x[h] for x in o))
            z = o[2][~h]
            if n and len(z):
                a.append(np.abs(np.log(ratio(d, i, tuple(x[~h] for x in o))))); b.append(np.abs(np.log(ratio(d2, i, tuple(x[~h] for x in o)))))
        if len(sizes) < 10:
            self.say("    too few matched points to check the depth by", flush=True)
            return
        off = np.median(np.abs(np.log(sizes)))
        if off > 0.02:
            self.say(f"    ITS ONE NUMBER A FRAME IS NOT IN THE STORE (matched depth over the store's {np.percentile(sizes, 5):.3f} / {np.median(sizes):.3f} / {np.percentile(sizes, 95):.3f}): it is put in here, for every frame with 25 matched points; the others take the middle", flush=True)
            s = np.full(self.n, np.nan)
            for i in np.flatnonzero(self.row >= 0):
                q = ratio(np.asarray(self.mm[i], np.float32) / 1000.0, i, self.obs(i))
                s[i] = np.median(q) if len(q) >= 25 else np.nan
            self.size = np.where(np.isfinite(s), s, np.nanmedian(s)).astype(np.float32)
            return self._check()
        self.say(f"    each frame's one number is in the store (matched depth over the store's: {np.percentile(sizes, 5):.3f} / {np.median(sizes):.3f} / {np.percentile(sizes, 95):.3f} of {len(sizes)} frames)", flush=True)
        if a:
            a, b = 100 * np.concatenate(a), 100 * np.concatenate(b)
            self.say(f"    held place by place to half its matched points, the depth against the OTHER half: {' / '.join(f'{v:.1f}' for v in pct(b))}% off (50 / 80 / 95%); as kept {' / '.join(f'{v:.1f}' for v in pct(a))}%", flush=True)

    def _load(self, i):
        if self._last[0] != i:
            d, self.spoke[i] = held_locally(self._raw(i), self.K[i], self.K0, self.obs(i))
            sky = np.unpackbits(np.asarray(self._sky[i]), axis=-1)[..., :self.W].astype(bool)
            s = (d > 0).astype(np.uint8)
            if sky.any():
                s[well_inside(sky) & (d <= 0)] = 2
            self._last = (i, np.ascontiguousarray(d, np.float32), s, sky)
        return self._last

    def say_held(self):
        """How many of the frames looked at so far had matched points to be held to."""
        n = np.array(list(self.spoke.values()))
        if len(n):
            self.say(f"    of {len(n):,} frames looked at, {int((n > 0).sum()):,} were held place by place ({int(np.median(n[n > 0])) if (n > 0).any() else 0} matched points a frame in the middle); {int((n == 0).sum()):,} had under 8 on one surface and keep their one number", flush=True)

    def depth(self, i):
        """Metres along the camera's axis (H,W), 0 = none; held place by place to its own solve's matched points."""
        return self._load(i)[1]

    def said(self, i):
        """0 unsaid, 1 a depth, 2 sure sky with 3 cells of its edge taken off."""
        return self._load(i)[2]

    def seen(self, i, whole=False):
        """The two in one: metres; 0 unsaid; -1 sure sky (whole: with its edge left on, for where a trunk ends)."""
        _, d, s, sky = self._load(i)
        return np.where(sky & (d <= 0) if whole else s == 2, np.float32(-1), d)

    def kept(self, i):
        """The cells the first fusing kept (two other frames agreed)."""
        return np.unpackbits(np.asarray(self._kept[i]), axis=-1)[..., :self.W].astype(bool)

    def flat(self, i):
        """The depth picture's lens: (fx, fy, cx, cy, k1, k2)."""
        K = self.K[i]
        return (float(K[0, 0]), float(K[1, 1]), float(K[0, 2]), float(K[1, 2]), float(self.bend[0]), float(self.bend[1]))

    def rays(self, i):
        """(H,W,2): each cell's x/z and y/z in the camera, the bend taken out where it matters."""
        k = self.flat(i)
        if k not in self._ray:
            if len(self._ray) > 40:
                self._ray.clear()
            self._ray[k] = _rays(self.H, self.W, *k)
        return self._ray[k]

    def points(self, i, step=2, zmax=12.0, cosmin=0.35):
        """-> P (h,w,3) twin metres, N (h,w,3) unit normals toward the camera, good (h,w): every step-th cell; good = not
        within 2 cells of a 5% step in depth, met at a cosine of 0.35 or more, within zmax along the axis."""
        return _surface(self.depth(i), self.rays(i), self.c2w[i, :3, :3], self.c2w[i, :3, 3], step, zmax, cosmin)

    def frames(self, dt):
        """The used frames in order of time, at least dt seconds apart."""
        o = np.flatnonzero(self.use)
        o = o[np.argsort(self.t[o], kind="stable")]
        out, last = [], -1e9
        for i in o:
            if self.t[i] - last >= dt - 1e-6:
                out.append(i); last = self.t[i]
        return np.array(out, np.int64)

    def passes(self, idx, gap=GAP):
        """Frames in order of time (those that see one thing) -> each one's pass."""
        return pass_numbers(self.t[idx], gap)


# ------------------------------------------------------------------ the air

@nb.njit(cache=True)
def _pyramid(S, radii):
    """The nearest thing said within each radius of each cell (inf where nothing nearer is said; sky says nothing near):
    a window of radius r is four windows of the radius before it, moved r - r' each way. And the unsaid cells summed up,
    and the cells that hang between something nearer and something farther beside them (no thing stands there)."""
    H, W = S.shape
    M = np.empty((len(radii), H, W), np.float32)
    A = np.empty((H, W), np.float32)
    UI = np.zeros((H + 1, W + 1), np.int32)
    fly = np.zeros((H, W), np.bool_)
    for v in range(H):
        run = 0
        for u in range(W):
            A[v, u] = S[v, u] if S[v, u] > 0 else np.inf
            run += S[v, u] == 0
            UI[v + 1, u + 1] = UI[v, u + 1] + run
    B = np.empty((H, W), np.float32)
    for v in range(H):                                          # radius 1
        for u in range(W):
            m = np.float32(np.inf)
            for a in range(max(0, v - 1), min(H, v + 2)):
                for b in range(max(0, u - 1), min(W, u + 2)):
                    if A[a, b] < m:
                        m = A[a, b]
            B[v, u] = m
    was, r0 = B, 1
    for l in range(len(radii)):
        d = radii[l] - r0
        for v in range(H):
            a, b = max(0, v - d), min(H - 1, v + d)
            for u in range(W):
                c, e = max(0, u - d), min(W - 1, u + d)
                M[l, v, u] = min(min(was[a, c], was[a, e]), min(was[b, c], was[b, e]))
        was, r0 = M[l], radii[l]
    for v in range(2, H - 2):
        for u in range(2, W - 2):
            z = S[v, u]
            if z > 0 and M[0, v, u] < 0.95 * z:
                far = False
                for a in range(v - 2, v + 3):
                    for b in range(u - 2, u + 3):
                        if S[a, b] < 0 or S[a, b] > 1.05 * z:
                            far = True
                fly[v, u] = far
    return M, UI, fly


@nb.njit(cache=True, forceinline=True)
def _judge(x, y, z, lens, S, M, radii, UI, fly, win):
    """What one frame says of a box whose middle stands at x, y, z in its camera: 1 looked through (a depth behind it),
    4 looked through (sky), 2 stopped in it, 3 unsaid, 0 nothing (out of view, hidden, or something too near to tell)."""
    if z < AIR_NEAR or z > AIR_FAR:
        return 0
    X, Y = x / z, y / z
    r2 = X * X + Y * Y
    g = 1 + lens[4] * r2 + lens[5] * r2 * r2
    H, W = S.shape
    fu, fv = lens[0] * X * g + lens[2], lens[1] * Y * g + lens[3]
    if fu < 2 or fv < 2 or fu >= W - 2 or fv >= H - 2:
        return 0
    u, v = int(fu), int(fv)
    c = S[v, u]
    if c > 0 and abs(c - z) <= max(0.0866 * (AIR_CELL / 0.1), 0.015 * z) and not fly[v, u]:
        return 2 if c <= HIT_FAR else 3
    must = z + max(AIR_FRONT, AIR_FRONT_SHARE * z) - 0.5 * AIR_CELL
    if 0 < c < must:                                              # most boxes: behind what this very cell shows
        return 0
    w = win * lens[0] / z
    l = 0
    while l < len(radii) - 1 and radii[l] < w:
        l += 1
    r = radii[l]
    if u - r < 0 or v - r < 0 or u + r >= W or v + r >= H:
        return 0
    if min(M[l, v, u], AIR_FAR) < must and M[l, v, u] < 1e9:
        return 0
    if UI[v + r + 1, u + r + 1] - UI[v - r, u + r + 1] - UI[v + r + 1, u - r] + UI[v - r, u - r] > WIN_UNSAID * (2 * r + 1) ** 2:
        return 3
    r = max(1, int(0.5 * AIR_CELL * lens[0] / z + 0.5))
    a, b, c0, d = max(0, v - r), min(H, v + r + 1), max(0, u - r), min(W, u + r + 1)
    if UI[b, d] - UI[a, d] - UI[b, c0] + UI[a, c0] > FOOT_UNSAID * (b - a) * (d - c0):
        return 3
    return 4 if c < 0 else 1


@nb.njit(cache=True, forceinline=True)
def _close(i, j, k, through, hit, unsaid, nt, nh, nu):
    """A pass over a box is one answer: stopped, when a fifth of its frames stopped there; else unsaid, when more of them
    could not say than looked through; else through."""
    a, b, c = int(nt[i, j, k]), int(nh[i, j, k]), int(nu[i, j, k])
    if a + b + c == 0:
        return
    if b * 5 >= a + b + c:
        if hit[i, j, k] < 254:
            hit[i, j, k] += 1
    elif c > a:
        if unsaid[i, j, k] < 254:
            unsaid[i, j, k] += 1
    elif through[i, j, k] < 254:
        through[i, j, k] += 1
    nt[i, j, k] = nh[i, j, k] = nu[i, j, k] = 0


@nb.njit(cache=True, forceinline=True)
def _tell(vote, sec, i, j, k, through, hit, unsaid, nt, nh, nu, last):
    if last[i, j, k] and sec - last[i, j, k] > GAP:
        _close(i, j, k, through, hit, unsaid, nt, nh, nu)
    last[i, j, k] = sec
    if vote == 2:
        if nh[i, j, k] < 250:
            nh[i, j, k] += 1
    elif vote == 3:
        if nu[i, j, k] < 250:
            nu[i, j, k] += 1
    elif nt[i, j, k] < 250:
        nt[i, j, k] += 1


@nb.njit(cache=True, nogil=True)
def _sweep(sec, cid, R, C, lens, span, S, M, radii, UI, fly, win, org, cell, box, through, hit, unsaid, nt, nh, nu, last, nosky, far):
    """One frame over every box in its view out to `far` (a slab of them: see _slabs). cid = 0: the passes' votes; cid > 0: lines, `through` then counts the
    different camera places (their number is cid) that looked through, `last` holding the one before."""
    for ix in range(box[0], box[1]):
        X = org[0] + (ix + 0.5) * cell - C[0]
        Z0 = org[2] + 0.5 * cell - C[2]
        for iy in range(box[2], box[3]):
            Y = org[1] + (iy + 0.5) * cell - C[1]
            x0, y0, z0 = R[0, 0] * X + R[1, 0] * Y + R[2, 0] * Z0, R[0, 1] * X + R[1, 1] * Y + R[2, 1] * Z0, R[0, 2] * X + R[1, 2] * Y + R[2, 2] * Z0
            dx, dy, dz = R[2, 0] * cell, R[2, 1] * cell, R[2, 2] * cell
            lo, hi = float(box[4]), float(box[5] - 1)
            for c in range(6):                                 # the run of boxes along this row that lie in the view
                if c == 0:
                    p, q = z0 - AIR_NEAR, dz
                elif c == 1:
                    p, q = far - z0, -dz
                elif c == 2:
                    p, q = x0 - span[0] * z0, dx - span[0] * dz
                elif c == 3:
                    p, q = span[1] * z0 - x0, span[1] * dz - dx
                elif c == 4:
                    p, q = y0 - span[2] * z0, dy - span[2] * dz
                else:
                    p, q = span[3] * z0 - y0, span[3] * dz - dy
                if abs(q) < 1e-12:
                    if p < 0:
                        hi = -1.0
                elif q > 0:
                    lo = max(lo, -p / q)
                else:
                    hi = min(hi, -p / q)
            for iz in range(int(np.ceil(lo)), int(np.floor(hi)) + 1):
                vote = _judge(x0 + iz * dx, y0 + iz * dy, z0 + iz * dz, lens, S, M, radii, UI, fly, win)
                if vote == 0:
                    continue
                if vote == 4 and nosky[ix >> 2, iy >> 2, iz >> 2]:
                    continue
                if cid == 0:
                    _tell(vote, sec, ix, iy, iz, through, hit, unsaid, nt, nh, nu, last)
                elif (vote == 1 or vote == 4) and last[ix, iy, iz] != cid:
                    last[ix, iy, iz] = cid
                    if through[ix, iy, iz] < 254:
                        through[ix, iy, iz] += 1


@nb.njit(cache=True, nogil=True)
def _finish(i0, i1, through, hit, unsaid, nt, nh, nu):
    for i in range(i0, i1):
        for j in range(through.shape[1]):
            for k in range(through.shape[2]):
                _close(i, j, k, through, hit, unsaid, nt, nh, nu)


@nb.njit(cache=True)
def _votes(P, R, C, lens, S, M, radii, UI, fly, wins):
    """(n, windows): what one frame says of points, taken as the middles of boxes."""
    out = np.zeros((len(P), len(wins)), np.uint8)
    for i in range(len(P)):
        X, Y, Z = P[i, 0] - C[0], P[i, 1] - C[1], P[i, 2] - C[2]
        x, y, z = R[0, 0] * X + R[1, 0] * Y + R[2, 0] * Z, R[0, 1] * X + R[1, 1] * Y + R[2, 1] * Z, R[0, 2] * X + R[1, 2] * Y + R[2, 2] * Z
        for w in range(len(wins)):
            out[i, w] = _judge(x, y, z, lens, S, M, radii, UI, fly, wins[w])
    return out


@nb.njit(cache=True)
def _behind(P, R, C, lens, S, far):
    """How much farther than each point its own cell's depth lies (m; sky 99); nan out of view, unsaid, or over `far` off."""
    out = np.full(len(P), np.nan)
    for i in range(len(P)):
        X, Y, Z = P[i, 0] - C[0], P[i, 1] - C[1], P[i, 2] - C[2]
        x, y, z = R[0, 0] * X + R[1, 0] * Y + R[2, 0] * Z, R[0, 1] * X + R[1, 1] * Y + R[2, 1] * Z, R[0, 2] * X + R[1, 2] * Y + R[2, 2] * Z
        if z < AIR_NEAR or X * X + Y * Y + Z * Z > far * far:
            continue
        x, y = x / z, y / z
        g = 1 + lens[4] * (x * x + y * y) + lens[5] * (x * x + y * y) ** 2
        u, v = int(np.floor(lens[0] * x * g + lens[2])), int(np.floor(lens[1] * y * g + lens[3]))
        if 0 <= u < S.shape[1] and 0 <= v < S.shape[0] and S[v, u] != 0:
            out[i] = S[v, u] - z if S[v, u] > 0 else 99.0
    return out


@nb.njit(cache=True)
def _tell_all(V, sec, through, hit, unsaid, nt, nh, nu, last):
    for i in range(V.shape[0]):
        for j in range(V.shape[1]):
            if V[i, j]:
                _tell(V[i, j], sec, i, j, 0, through, hit, unsaid, nt, nh, nu, last)


def air_of(through, hit, unsaid, need=2, most_unsaid=40):
    """THE ONE RULE for empty air: `need` passes or more looked through, none stopped, 40% of the passes unsaid at most."""
    t, h, u = (np.asarray(a).astype(np.uint16) for a in (through, hit, unsaid))      # 4 x 10^8 boxes: small numbers on purpose
    ok = (t >= need) & (h == 0)
    t += h; t += u; t *= most_unsaid; u *= 100
    return ok & (u <= t)


def nearer(all_, near, need):
    """Passes through, stopped, unsaid by every look (all_) and by looks from within 16 ft (near), written into all_: where
    the near ones settled the place (`need` passes through it, or 2 stopped in it), theirs alone. -> (all_, how many)."""
    n = 0
    for i in range(len(all_[0])):                                 # a slab at a time: 4 x 10^8 boxes
        k = (near[0][i] >= need) | (near[1][i] >= 2); n += int(k.sum())
        for a, b in zip(all_, near):
            a[i][k] = b[i][k]
    return all_, n


def read_air(path):
    """An air-*.npz -> dict with "said" as a dict and "air" (bool, dims) by the rule it was calibrated to."""
    A = dict(np.load(path))
    A["said"] = json.loads(str(A["said"]))
    A["air"] = air_of(A["through"], A["hit"], A["unsaid"], A["said"]["need"])
    return A


def air_at(A, P):
    """Points (n,3) twin metres -> 1 empty air, 2 something stands (stopped 2 passes or more), 0 cannot say (never seen,
    seen too little, rubbed out, or outside the grid)."""
    q = np.floor((np.asarray(P, np.float64) - A["origin"]) / float(A["cell"])).astype(np.int64)
    ok = ((q >= 0) & (q < np.asarray(A["dims"]))).all(-1)
    out = np.zeros(len(q), np.uint8)
    a, b, c = q[ok].T
    out[ok] = np.where(A["air"][a, b, c], 1, np.where(A["hit"][a, b, c] >= 2, 2, 0))
    return out


def read_ply(path):
    """A binary little-endian PLY of points: xyz (n,3), and its other numbers by name (after video_ref.read_ply)."""
    with open(path, "rb") as f:
        head = b""
        while not head.endswith(b"end_header\n"):
            c = f.read(1)
            if not c:
                raise ValueError("not a PLY")
            head += c
        h = head.decode("ascii", "replace")
        n = int(re.search(r"element vertex (\d+)", h).group(1))
        tp = {"float": "<f4", "float32": "<f4", "double": "<f8", "uchar": "u1", "uint8": "u1", "int": "<i4", "uint": "<u4", "short": "<i2", "ushort": "<u2", "char": "i1"}
        dt = np.dtype([(nm, tp[t]) for t, nm in re.findall(r"property (\w+) (\w+)", h.split("element vertex")[1].split("element")[0])])
        a = np.frombuffer(f.read(n * dt.itemsize), dtype=dt, count=n)
    return np.stack([a["x"], a["y"], a["z"]], 1).astype(np.float64), {k: np.array(a[k]) for k in dt.names if k not in "xyz"}


def _first_of(P, box):
    """One point a box (the first), and the box's number."""
    q = np.floor(P / box).astype(np.int64) + (1 << 19)
    k = (q[:, 0] << 40) | (q[:, 1] << 20) | q[:, 2]
    return np.unique(k, return_index=True)


def known_from_store(store, dt=1.0, zmax=5.0, box=0.03):
    """THINGS KNOWN TO STAND, from a capture's own near looks (16 ft): boxes of 1.2 in that two passes or more stopped
    in. -> points (n,3)."""
    K, T, tick = [], [], Tick("things known to stand", 0, store.say)
    F = store.frames(dt); tick.n = len(F)
    for a, i in enumerate(F):
        P, _, g = store.points(i, 2, zmax)
        k, _ = _first_of(P[g], box)
        K.append(k); T.append(np.full(len(k), store.t[i], np.float32)); tick(a)
    if not K:
        return np.zeros((0, 3))
    K, T = np.concatenate(K), np.concatenate(T)
    o = np.lexsort((T, K)); K, T = K[o], T[o]
    new = np.r_[True, K[1:] != K[:-1]]
    more = np.r_[False, (K[1:] == K[:-1]) & (np.diff(T) > GAP)]
    k = np.unique(K[more])
    P = (np.stack([k >> 40, (k >> 20) & 0xFFFFF, k & 0xFFFFF], 1) - (1 << 19) + 0.5) * box
    store.say(f"    things known to stand: {len(P):,} boxes of {box * IN:.1f} in stopped in on 2 passes or more, of {int(new.sum()):,} stopped in at all", flush=True)
    return P


KINDS = ("ground", "wall", "slanted", "thin under 3 in", "thin 3 to 6 in", "thin 6 to 12 in", "other")


def kinds_of(P, most=30000, seed=0):
    """Some of a cloud's points, each with what it stands on: P (m,3), normal (m,3), kind (index in KINDS). By the shape
    of what lies within 18 in: a sheet lying, standing or slanted; a line, by its thickness; or neither. A point of a sheet
    is moved onto the sheet's middle: one capture's near looks alone put a wall 2 in to either side of itself, and a place
    'a foot before it' is to be a foot before the wall."""
    from scipy.spatial import cKDTree
    P = P[_first_of(P, 0.04)[1]]
    p = P[np.random.default_rng(seed).permutation(len(P))[:most]]
    N, kind, keep = np.zeros((len(p), 3)), np.full(len(p), 6), np.zeros(len(p), bool)
    if len(P) < 50:
        return p[:0], N[:0], kind[:0]
    # 300 neighbours at most; where a wall is drawn thick they would fill a ball of a few inches and show no wall, so a
    # third, a tenth and a thirtieth of the cloud are asked till the neighbours reach out over 16 in
    some = [P[np.random.default_rng(seed + 1).permutation(len(P))[:max(50, len(P) // d)]] for d in (1, 3, 10, 30)]
    trees = [cKDTree(q) for q in some]
    for a in range(0, len(p), 4000):
        q = p[a:a + 4000]; X, w, left = np.zeros((len(q), 300, 3)), np.zeros((len(q), 300)), np.arange(len(q))
        for Ps, tree in zip(some, trees):
            d, j = tree.query(q[left], k=min(300, len(Ps)), distance_upper_bound=0.45, workers=-1)
            X[left] = w[left] = 0
            X[left, :j.shape[1]] = np.concatenate([Ps, np.zeros((1, 3))])[j]; w[left, :j.shape[1]] = j < len(Ps)
            left = left[d[:, -1] < 0.40]                         # the 300th still near: too thick here for this many
            if not len(left):
                break
        n = w.sum(1)
        mid = (X * w[..., None]).sum(1) / np.maximum(n, 1)[:, None]
        X = X - mid[:, None]
        l, V = np.linalg.eigh(np.einsum("nki,nkj,nk->nij", X, X, w) / np.maximum(n, 1)[:, None, None])
        s = np.sqrt(np.maximum(l, 0)); up = np.abs(V[:, 1, 0])
        sheet, line = (s[:, 0] <= 0.06) & (s[:, 0] <= 0.25 * s[:, 1]) & (s[:, 1] >= 0.10), (s[:, 1] <= 0.35 * s[:, 2]) & (s[:, 1] <= 0.12)
        thick = 2 * np.sqrt(2) * s[:, 1] * IN                   # a round thing's own width from how its near side spreads
        k = np.where(sheet, np.where(up >= 0.85, 0, np.where(up <= 0.35, 1, 2)), np.where(line, np.where(thick < 3, 3, np.where(thick < 6, 4, 5)), 6))
        N[a:a + 4000], kind[a:a + 4000], keep[a:a + 4000] = V[:, :, 0], k, n >= 12
        p[a:a + 4000] -= np.where(sheet & (n >= 12), ((p[a:a + 4000] - mid) * V[:, :, 0]).sum(1), 0)[:, None] * V[:, :, 0]
    return p[keep], N[keep], kind[keep]


def _look(store, i):
    """A frame made ready for _judge."""
    S = store.seen(i)
    M, UI, fly = _pyramid(S, RADII)
    return store.c2w[i, :3, :3].copy(), store.c2w[i, :3, 3].copy(), store.flat(i), S, M, RADII, UI, fly


def _slabs(work, a, b, pool=[]):
    """work(from, to) over a..b, cut in twelve, on every core (the sums let go of Python's lock)."""
    from concurrent.futures import ThreadPoolExecutor
    if not pool:
        pool.append(ThreadPoolExecutor(os.cpu_count() or 4))
    c = np.unique(np.linspace(a, b, 13).astype(int))
    list(pool[0].map(lambda q: work(int(q[0]), int(q[1])), zip(c[:-1], c[1:])))


def _empty_state(shape):
    return [np.zeros(shape, np.uint8) for _ in range(6)] + [np.zeros(shape, np.uint16)]


def calibrate(store, frames, cloud, org):
    """THE AIR TEST HELD TO THINGS KNOWN TO STAND (`cloud`, (n,3)), both ways, before it judges anything: -> (the frames
    fit for it, the window m, the passes needed, what was found (dict), wall points near which sky may not speak)."""
    say = store.say
    P, N, kind = kinds_of(cloud)
    rub = store.rubbed(P); P, N, kind = P[~rub], N[~rub], kind[~rub]
    flat = kind <= 1
    out = {"known_points": {KINDS[k]: int((kind == k).sum()) for k in range(len(KINDS))}, "window_in": WINDOWS[0] * IN, "need": 2, "met": False}
    say(f"    known things to try the air on: {', '.join(f'{KINDS[k]} {int((kind == k).sum()):,}' for k in range(len(KINDS)))}", flush=True)
    if flat.sum() < 300:
        say("    TOO FEW KNOWN FLAT THINGS: THE AIR IS NOT CALIBRATED (window 3.5 in, 2 passes); say so wherever it is used", flush=True)
        return frames, WINDOWS[0], 2, out, np.zeros((0, 3))
    half = (np.floor(P[:, 0] / 2).astype(int) + np.floor(P[:, 2] / 2).astype(int)) % 2 == 0      # squares of 6.6 ft, every other
    # 1. the frames whose sight goes through what stands; which side of a flat thing was looked at from near; sky over walls
    Pf, Nf, hf, wf = P[flat], N[flat], half[flat], kind[flat] == 1
    side, near, last = np.zeros(len(Pf)), np.zeros(len(Pf), int), np.full(len(Pf), -1e9)
    fit, share, sky = np.ones(len(frames), bool), np.full(len(frames), np.nan), np.zeros((3, 2))
    tick = Tick("the frames tried on known flat things", len(frames), say)
    for a, i in enumerate(frames):
        L = _look(store, i)
        v = _votes(Pf, *L, np.array(WINDOWS[:1]))[:, 0]
        seen = (v > 0) & (v != 3) & ((Pf - L[1]) @ L[0][:, 2] <= HIT_FAR)      # (past that only 'through' could speak, never 'stopped')
        q = seen & hf
        if q.sum() >= 50:
            share[a] = (v[q] != 2).mean()
            fit[a] = share[a] <= 0.03
        d = L[1] - Pf; r = np.linalg.norm(d, axis=1); c = (d * Nf).sum(1) / r
        q = (v == 2) & (r <= 13 * FT) & (np.abs(c) >= 0.35)
        side[q] += np.sign(c[q]); near[q & (store.t[i] - last > GAP)] += 1; last[q] = store.t[i]
        if fit[a]:
            up = Pf[:, 1] - L[1][1]
            for b, m in enumerate((up < 1.0, (up >= 1.0) & (up < 3.0), up >= 3.0)):
                m = m & seen & wf
                sky[b] += [int((v[m] == 4).sum()), int(m.sum())]
        tick(a)
    told = np.isfinite(share)
    say(f"    frames whose sight goes through over 3% of the known flat things in view: {int((~fit).sum()):,} of {int(told.sum()):,} that could be told, left out OF THE AIR ONLY ({int((~fit & store.weak[frames]).sum()):,} of them in the weak stretch); a frame goes through {' / '.join(f'{100 * v:.1f}' for v in pct(share[told & fit]))}% of them otherwise (50 / 80 / 95%)", flush=True)
    lost = bool(told.any() and fit[told].mean() < 0.5)
    if lost:
        say("    MORE THAN HALF OF THEM: the known things and this capture do not stand in one place. Its air is not to be used", flush=True)
    s = np.where(sky[:, 1] >= 100, 100 * sky[:, 0] / np.maximum(sky[:, 1], 1), np.nan)
    over = bool((s > 0.5).any())
    say("    sure sky across known walls: " + ", ".join(f"{nm} {'too few looks to say' if np.isnan(v) else f'{v:.2f}% of {n:,.0f} looks'}" for nm, v, n in zip(("under 3 ft over the camera", "3 to 10 ft", "higher"), s, sky[:, 1])) + (": OVER 0.5%, so this capture's sky empties nothing within 3 ft of a known wall" if over else ""), flush=True)
    walls = Pf[wf] if over else np.zeros((0, 3))
    frames = frames[fit]
    # 2. the known things themselves (the other half), and points put 1 ft before the flat ones on the side looked at
    from scipy.spatial import cKDTree
    q = (near >= 2) & (np.abs(side) > 0) & ~hf
    Q = Pf[q] + 0.3048 * np.sign(side[q])[:, None] * Nf[q]
    clear = cKDTree(cloud).query(Q, distance_upper_bound=8 / IN)[0] > 8 / IN if len(Q) else np.zeros(0, bool)      # nothing else known to stand there
    clear &= ~store.rubbed(Q) if len(Q) else clear
    Q, Qw = Q[clear], wf[q][clear]
    T = np.concatenate([P[~half], Q]); nk = int((~half).sum()); tk = kind[~half]
    T = (np.floor((T - org) / AIR_CELL) + 0.5) * AIR_CELL + org                      # as the grid will ask: at its boxes' middles
    hush = cKDTree(walls).query(T, distance_upper_bound=3 * FT)[0] < 3 * FT if len(walls) else np.zeros(len(T), bool)
    st, sn = (_empty_state((len(T), len(WINDOWS), 1)) for _ in range(2)); t0 = store.t[frames].min() if len(frames) else 0      # every look; the near ones
    tick = Tick("the air tried on known things", len(frames), say)
    looked, last = np.zeros(len(Q), int), np.full(len(Q), -1e9)          # the passes that looked past each planted place from within 13 ft
    for a, i in enumerate(frames):
        L = _look(store, i)
        V = _votes(T, *L, np.array(WINDOWS))
        V[hush[:, None] & (V == 4)] = 0
        _tell_all(V, int(store.t[i] - t0) + 1, *st)
        V[(T - L[1]) @ L[0][:, 2] > BY_NEAR] = 0
        _tell_all(V, int(store.t[i] - t0) + 1, *sn)
        q = _behind(T[nk:], *L[:4], 13 * FT) > 4 / IN
        looked[q & (store.t[i] - last > GAP)] += 1; last[q] = store.t[i]
        tick(a)
    _finish(0, len(T), *st[:6]); _finish(0, len(T), *sn[:6])
    by = {need: [a[..., 0] for a in nearer([a.copy() for a in st[:3]], sn[:3], need)[0]] for need in NEEDS}
    rows = []
    for w in range(len(WINDOWS)):
        for need in NEEDS:
            th, hi, un = by[need]
            e = air_of(th[:, w], hi[:, w], un[:, w], need)
            could = th[:, w].astype(int) + hi[:, w] >= need                       # passes enough to say it
            f = [100 * e[:nk][could[:nk] & (tk == k)].mean() if (could[:nk] & (tk == k)).sum() >= 30 else np.nan for k in range(len(KINDS))]
            m = could[:nk] & (tk <= 1)
            g = [100 * e[nk:][z].mean() if z.sum() >= 30 else np.nan for z in (looked >= 2, Qw & (looked >= 2), ~Qw & (looked >= 2))]
            rows.append(dict(window_in=round(WINDOWS[w] * IN, 1), need=need, false_flat=100 * e[:nk][m].mean() if m.any() else np.nan, false=f, planted=g[0], planted_wall=g[1], planted_ground=g[2], w=w))
    for r in rows:
        say(f"      window {r['window_in']} in, {r['need']} passes: known flat things called empty {r['false_flat']:.2f}%; by kind " + ", ".join(f"{KINDS[k]} {v:.1f}%" for k, v in enumerate(r["false"]) if np.isfinite(v)) + f"; points 1 ft before them called empty {r['planted']:.0f}% (walls {r['planted_wall']:.0f}%, ground {r['planted_ground']:.0f}%)", flush=True)
    ok = [r for r in rows if r["false_flat"] < 0.5]
    for r in rows:                                                # the mark is on walls; where too few are known, on the ground with them
        r["mark"] = r["planted_wall"] if np.isfinite(rows[0]["planted_wall"]) else r["planted"]
    met = [r for r in ok if r["mark"] >= 90 and not lost]
    thin_false = lambda r: float(np.nan_to_num(np.nanmean([*r["false"][3:], r["false_flat"]])))
    # both marks met more than one way: the one that calls fewest thin and leafy things empty; else the one that speaks most
    best = min(met, key=lambda r: (round(thin_false(r), 1), -r["mark"])) if met else max(ok, key=lambda r: np.nan_to_num(r["mark"])) if ok else min(rows, key=lambda r: np.nan_to_num(r["false_flat"], nan=99))
    out.update(met=bool(met), window_in=best["window_in"], need=best["need"], false_empty_flat_pct=round(best["false_flat"], 3), false_empty_pct={KINDS[k]: round(v, 2) for k, v in enumerate(best["false"]) if np.isfinite(v)},
               planted_empty_pct={"all": round(best["planted"], 1), "wall": round(best["planted_wall"], 1), "ground": round(best["planted_ground"], 1)}, known_judged=int((tk <= 1).sum()), planted_points=int((looked >= 2).sum()), planted_wall_points=int((Qw & (looked >= 2)).sum()), sky_over_walls_pct=[round(v, 3) for v in s], sky_kept_off_walls=bool(len(walls)))
    over, why = 12, "too few known things 6 to 12 in thick to say"
    for k, inch in ((5, 6), (4, 3), (3, 0)):                      # from thick to thin, while under one in ten is called empty
        v = best["false"][k]
        if not v <= 10:
            why = f"{'too few' if np.isnan(v) else f'{v:.0f}% called empty of the'} known things {KINDS[k][5:]} thick"; break
        over, why = inch, ""
    out["judges_things_over_in"] = over
    z, w = (Qw if np.isfinite(rows[0]["planted_wall"]) else np.ones(len(Q), bool)) & (looked >= 2), best["w"]
    t_, h_, u_ = (x[nk:, w][z].astype(int) for x in by[best["need"]]); no = ~air_of(t_, h_, u_, best["need"])
    miss = [100 * v.mean() if len(v) else 0.0 for v in (no & (h_ > 0), no & (h_ == 0) & (10 * u_ > 4 * (t_ + u_)), no & (h_ == 0) & (10 * u_ <= 4 * (t_ + u_)))]
    out["frames_left_out"], out["frames_told"] = int((~fit).sum()), int(told.sum())
    out["planted_missed_pct"] = dict(zip(("stopped", "unsaid", "too_few_through"), (round(v, 1) for v in miss)))
    say(f"    THE AIR'S RULE: window {best['window_in']} in, {best['need']} passes through, none stopped, 40% unsaid at most. {'BOTH MARKS MET' if out['met'] else 'THE MARKS ARE NOT BOTH MET (under 0.5% of known flat things empty; 90% of points 1 ft before known walls)'}: {best['false_flat']:.2f}% and {best['mark']:.0f}% ({out['planted_wall_points']:,} such points; the rest: something stopped a look {miss[0]:.0f}%, too much unsaid {miss[1]:.0f}%, too few passes through {miss[2]:.0f}%). It may judge {'things of any thickness' if not over else f'only things over {over} in thick'}{' (' + why + ')' if why else ''}.", flush=True)
    return frames, best["window_in"] / IN, best["need"], out, walls


def air_grid(store, clouds=None, out=None, dt=1.0, margin=15.0, above=14.0, below=5.0, most_boxes=4.0e8):
    """THE AIR OF ONE CAPTURE. clouds: known things (n,3) to calibrate on. -> the dict saved in `out` (air-<cap>.npz)."""
    say, t00 = store.say, time.time()
    F = store.frames(dt)
    if not len(F):
        raise SystemExit("    no frame to look with")
    C = store.c2w[F, :3, 3]
    while True:
        lo = np.floor((C.min(0) - [margin, below, margin]) / AIR_CELL).astype(np.int64); hi = np.ceil((C.max(0) + [margin, above, margin]) / AIR_CELL).astype(np.int64)
        lo -= lo % 4; dims = hi - lo + (-(hi - lo)) % 4
        if np.prod(dims.astype(float)) <= most_boxes or margin < 3:
            break
        margin *= 0.9; above *= 0.95
    org = lo * AIR_CELL
    say(f"  THE AIR: {len(F):,} frames {dt:.0f} s apart or more; {dims[0]} x {dims[1]} x {dims[2]} boxes of 4 in ({np.prod(dims.astype(float)) / 1e6:.0f} million), {margin / FT:.0f} ft round the path and {above / FT:.0f} ft over it", flush=True)
    said, win, need, walls = {"met": False, "note": "not calibrated: no known things were given"}, WINDOWS[0], 2, np.zeros((0, 3))
    if clouds is not None and len(clouds):
        F, win, need, said, walls = calibrate(store, F, clouds, org)
        if not len(F):
            raise SystemExit("    STOPPED: every frame sees through the known things: they and this capture do not stand in one place")
    nosky = np.zeros(tuple(dims // 4), np.uint8)
    if len(walls):
        from scipy.ndimage import binary_dilation
        q = np.floor((walls - org) / (4 * AIR_CELL)).astype(int); q = q[((q >= 0) & (q < dims // 4)).all(1)]
        nosky[tuple(q.T)] = 1
        nosky = binary_dilation(nosky, np.ones((5, 5, 5))).astype(np.uint8)
    t1 = time.time()
    st = _empty_state(tuple(dims))
    t0 = store.t[F].min()

    def sweep(F, cids, st, what, far=AIR_FAR):
        tick = Tick(what, len(F), say)
        for a, (i, cid) in enumerate(zip(F, cids)):
            R, c, lens, S, M, radii, UI, fly = _look(store, i)
            r = store.rays(i)
            span = np.array([r[..., 0].min(), r[..., 0].max(), r[..., 1].min(), r[..., 1].max()])
            e = np.array([[x, y, 1.0] for x in span[:2] for y in span[2:]]) * far @ R.T
            e = np.concatenate([e, np.zeros((1, 3))]) + c
            b0 = np.clip(np.floor((e.min(0) - org) / AIR_CELL).astype(np.int64), 0, dims); b1 = np.clip(np.ceil((e.max(0) - org) / AIR_CELL).astype(np.int64), 0, dims)
            sec = int(store.t[i] - t0) + 1
            _slabs(lambda x0, x1: _sweep(sec, int(cid), R, c, lens, span, S, M, radii, UI, fly, win, org, AIR_CELL, np.array([x0, x1, b0[1], b1[1], b0[2], b1[2]]), *st, nosky, far), b0[0], b1[0])
            tick(a)
    near = [np.zeros(tuple(dims), np.uint8) for _ in range(3)]
    for to, what, far in ((near, "the air, passes from within 16 ft", BY_NEAR), (st[:3], "the air, passes", AIR_FAR)):
        sweep(F, np.zeros(len(F), int), [*to, *st[3:]], what, far)
        _slabs(lambda x0, x1: _finish(x0, x1, *to, *st[3:6]), 0, dims[0])
        st[6][:] = 0
    (through, hit, unsaid), by_near = nearer(st[:3], near, need); del near
    # the different lines: cameras gathered to places 0.5 m or more apart, one place after another
    at, cid = [], []
    for c in store.c2w[F, :3, 3]:
        d = np.linalg.norm(np.array(at) - c, axis=1) if at else np.array([9.0])
        if d.min() >= 0.5:
            at.append(c); cid.append(len(at))
        else:
            cid.append(int(d.argmin()) + 1)
    lines, last = st[3], st[6]
    lines[:] = 0
    o = np.argsort(cid, kind="stable")
    sweep(F[o], np.array(cid)[o], [lines, st[4], st[5], st[4], st[4], st[4], last], "the air, different lines")
    # what the owner rubbed out: judged neither way (unsaid = 255)
    n_rub = 0
    if len(store.erased):
        q = np.floor((store.erased - org) / AIR_CELL).astype(int); q = np.unique(q[((q >= 0) & (q < dims)).all(1)], axis=0)
        through[tuple(q.T)] = hit[tuple(q.T)] = lines[tuple(q.T)] = 0; unsaid[tuple(q.T)] = 255; n_rub = len(q)
    store.say_held()
    air = air_of(through, hit, unsaid, need)
    looked = int(((through > 0) | (hit > 0) | ((unsaid > 0) & (unsaid < 255))).sum())
    said.update(cap=store.cap, bend_taken_out=[round(v, 4) for v in store.bend], need=int(need), window_in=round(win * IN, 1), frames=int(len(F)), camera_places=len(at), boxes_looked_at=looked, boxes_empty=int(air.sum()), boxes_stopped=int((hit > 0).sum()), boxes_stopped_2=int((hit > 1).sum()), boxes_rubbed_out=n_rub, boxes_settled_near=by_near,
                rule="empty = through >= need, hit == 0, unsaid <= 40% of the passes; where looks from within 16 ft settled a box (`need` passes through, or 2 stopped) only those are in the counts; unsaid 255 = rubbed out, judge neither way", seconds=round(time.time() - t00))
    say(f"    THE AIR of the {store.cap} capture: {looked / 1e6:.1f} million boxes looked at from {len(at):,} places 20 in or more apart; {100 * by_near / max(looked, 1):.0f}% settled by looks from within 16 ft alone; EMPTY {100 * said['boxes_empty'] / max(looked, 1):.0f}%; something stopped a look in {100 * said['boxes_stopped'] / max(looked, 1):.0f}% (on 2 passes {100 * said['boxes_stopped_2'] / max(looked, 1):.0f}%); rubbed out {n_rub:,} boxes. {time.time() - t1:.0f} s the grid, {time.time() - t00:.0f} s all.", flush=True)
    A = dict(origin=org, cell=np.float64(AIR_CELL), dims=dims, through=through, hit=hit, unsaid=unsaid, lines=lines, said=np.array(json.dumps(plain(said))))
    if out:
        np.savez_compressed(out, **A)
        say(f"    kept: {os.path.getsize(out) / 1e6:.0f} MB, {time.time() - t00:.0f} s", flush=True)
    return A


# ------------------------------------------------------------------ passes: the shared sums

def _groups(*keys):
    """Rows sorted already: where each run of equal keys begins, and the end."""
    n = len(keys[0])
    if not n:
        return np.zeros(1, np.int64)
    new = np.zeros(n, bool); new[0] = True
    for k in keys:
        new[1:] |= k[1:] != k[:-1]
    return np.r_[np.flatnonzero(new), n]


def _at_share(v, b, q):
    """In each run of v (sorted within the run), the value at share q, between neighbours a straight line."""
    n = np.diff(b); x = b[:-1] + q * (n - 1); i = np.floor(x).astype(np.int64)
    return v[i] + (x - i) * (v[np.minimum(i + 1, b[1:] - 1)] - v[i])


def together(T, keys, col):
    """What the passes of each thing say of it, put together: a dict of the keys, Y the passes' middle, e how unsure it is,
    n the passes. e = s / sqrt(n) and half an inch on top (root of the squares), s = 1.48 times the passes' middle distance
    from their middle (two passes: their difference / 1.13; one: 3 in, a guess)."""
    T = _take(T, np.isfinite(T[col]))
    if not len(T["pas"]):
        return dict({k: T[k] for k in keys}, Y=np.zeros(0), e=np.zeros(0), n=np.zeros(0, int))
    v = np.asarray(T[col], np.float64)
    o = np.lexsort((v,) + tuple(T[k] for k in keys[::-1])); v = v[o]
    b = _groups(*(T[k][o] for k in keys)); n = np.diff(b); g = np.repeat(np.arange(len(n)), n)
    Y = _at_share(v, b, 0.5)
    d = np.abs(v - Y[g])
    s = np.where(n == 1, 3 / IN, np.where(n == 2, (v[b[1:] - 1] - v[b[:-1]]) / 1.13, 1.4826 * _at_share(d[np.lexsort((d, g))], b, 0.5)))
    return dict({k: T[k][o[b[:-1]]] for k in keys}, Y=Y, e=np.hypot(s / np.sqrt(n), 0.5 / IN), n=n)


def _take(T, m):
    """The same rows of every column of a table (its other arrays, the tiles', left as they are)."""
    n = len(T["pas"])
    return {k: (v[m] if isinstance(v, np.ndarray) and v.ndim and len(v) == n and not k.startswith("tile_") else v) for k, v in T.items()}


# ------------------------------------------------------------------ ground

TILE = 15 * FT


def ground_passes(store, dt=0.5, step=3, reach=13 * FT, least=8):
    """THE GROUND, SQUARE FOOT BY SQUARE FOOT, FROM EACH PASS APART. Cells that lie facing up, within 13 ft across the
    ground of the camera; in a square and a pass their heights in LEVELS (a gap of 4 in or more starts another: a deck
    and the lawn under its edge). One row a square, pass and level: ix, iz; pas; level (0 the lowest, told across the
    passes the same way); y the middle height at the square's own middle (each cell's height moved there by the
    square's slope); n cells; iqr; rng the middle distance from the camera; and beside what was asked: ys (y with the
    pass's one offset and lean over its 15 ft tile taken out: what is left is SHAPE, what was taken is PLACE), lo, hi
    (the 5th and 95th of the heights as they are), sx, sz (slope), t (s), weak, both (some pass saw two levels here at
    once: they are two things), surf (level where `both`, else 0: levels never seen together are one surface at two
    heights). tile_*: that offset and lean, a row a tile and pass. Levels over 10% rubbed out are left out."""
    say, t0 = store.say, time.time()
    F = store.frames(dt)
    tick = Tick("the ground", len(F), say)
    X = []
    for a, i in enumerate(F):
        P, N, g = store.points(i, step)
        c = store.c2w[i, :3, 3]
        g = g & (N[..., 1] >= 0.7) & (np.hypot(P[..., 0] - c[0], P[..., 2] - c[2]) <= reach)
        p, n = P[g], N[g]
        ix, iz = np.floor(p[:, 0] / FT).astype(np.int32), np.floor(p[:, 2] / FT).astype(np.int32)
        X.append((ix, iz, np.full(len(p), a, np.int32), p[:, 1].astype(np.float32), (p[:, 0] - (ix + 0.5) * FT).astype(np.float32), (p[:, 2] - (iz + 0.5) * FT).astype(np.float32),
                  (-n[:, 0] / n[:, 1]).astype(np.float32), (-n[:, 2] / n[:, 1]).astype(np.float32), np.linalg.norm(p - c, axis=1).astype(np.float32), store.rubbed(p)))
        tick(a)
    ix, iz, fr, y, ox, oz, sx, sz, rng, rub = (np.concatenate(x) for x in zip(*X)); del X
    n_cells = len(y)
    if not n_cells:
        say("    THE GROUND: no cell of it was seen near enough", flush=True)
    key = ((ix.astype(np.int64) + (1 << 20)) << 21) | (iz.astype(np.int64) + (1 << 20))
    tt = store.t[F].astype(np.float32)
    o = np.lexsort((fr, key)); key, fr = key[o], fr[o]
    new = np.r_[True, key[1:] != key[:-1]] if n_cells else np.zeros(0, bool)
    late = np.r_[False, np.diff(tt[fr]) > GAP] if n_cells else new
    pid = np.cumsum(new | late)                                  # square and pass, one number
    y, ox, oz, sx, sz, rng, rub = (v[o] for v in (y, ox, oz, sx, sz, rng, rub))
    o = np.lexsort((y, pid)); pid, key, fr, y, ox, oz, sx, sz, rng, rub = (v[o] for v in (pid, key, fr, y, ox, oz, sx, sz, rng, rub))
    lid = np.cumsum(np.r_[True, (pid[1:] != pid[:-1]) | (np.diff(y) > 4 / IN)]) if n_cells else pid      # and level within the pass
    b = _groups(lid); s, n = b[:-1], np.diff(b)
    mean = lambda v: np.add.reduceat(v.astype(np.float64), s) / n if len(s) else np.zeros(0)
    mx, mz = mean(sx), mean(sz)
    lo, hi = (_at_share(y, b, 0.05), _at_share(y, b, 0.95)) if len(s) else (mean(y), mean(y))
    yc = y - (np.repeat(mx, n) * ox + np.repeat(mz, n) * oz)
    o = np.lexsort((yc, lid)); yc = yc[o]
    o2 = np.lexsort((rng, lid))
    T = dict(ix=(key[s] >> 21).astype(np.int32) - (1 << 20), iz=(key[s] & ((1 << 21) - 1)).astype(np.int32) - (1 << 20), pas=pid[s], y=_at_share(yc, b, 0.5), n=n.astype(np.int32), iqr=_at_share(yc, b, 0.75) - _at_share(yc, b, 0.25),
             rng=_at_share(rng[o2], b, 0.5), lo=lo, hi=hi, sx=mx, sz=mz, t=mean(tt[fr]), weak=mean(store.weak[F][fr]) > 0.5) if len(s) else {k: np.zeros(0) for k in ("ix", "iz", "pas", "y", "n", "iqr", "rng", "lo", "hi", "sx", "sz", "t", "weak")}
    T["rub"] = mean(rub)
    few = T["n"] < least
    T = _take(T, ~few)
    sq = ((T["ix"].astype(np.int64) + (1 << 20)) << 21) | (T["iz"].astype(np.int64) + (1 << 20)); n_rub = 0
    # levels told across the passes: the passes' heights in a square, a gap of 4 in or more starts another
    o = np.lexsort((T["y"], sq)); T = _take(T, o); sq = sq[o]
    if len(sq):
        step_ = np.r_[False, np.diff(T["y"]) > 4 / IN]; first = np.r_[True, sq[1:] != sq[:-1]]
        c = np.cumsum(step_ & ~first)
        T["level"] = (c - np.maximum.accumulate(np.where(first, c, 0))).astype(np.int16)
        # a level a tenth rubbed out by what ANY pass saw of it goes whole (another pass may stand 3 in off what was rubbed out)
        g = np.cumsum(first | step_) - 1; keep = np.bincount(g, T["rub"] > 0.10)[g] == 0
        n_rub = int((~keep).sum()); T = _take(T, keep); sq = sq[keep]
    if len(sq):
        # the same pass twice in one level (another pass lies between its two heights): the fuller one is kept
        o = np.lexsort((-T["n"], T["pas"], T["level"], sq)); T = _take(T, o); sq = sq[o]
        T = _take(T, k := np.r_[True, (sq[1:] != sq[:-1]) | (T["level"][1:] != T["level"][:-1]) | (T["pas"][1:] != T["pas"][:-1])]); sq = sq[k]
        # passes numbered from 0 in each square; two rows of one pass = two things seen at once
        o = np.lexsort((T["level"], T["pas"], sq)); T = _take(T, o); sq = sq[o]
        first = np.r_[True, sq[1:] != sq[:-1]]; c = np.cumsum(np.r_[False, T["pas"][1:] != T["pas"][:-1]] & ~first)
        twice = np.r_[False, (T["pas"][1:] == T["pas"][:-1]) & ~first[1:]]
        T["pas"] = (c - np.maximum.accumulate(np.where(first, c, 0))).astype(np.int16)
        g = np.cumsum(first) - 1
        T["both"] = np.bincount(g, twice)[g] > 0
    else:
        T["level"], T["both"] = np.zeros(0, np.int16), np.zeros(0, bool)
    T["surf"] = np.where(T["both"], T["level"], 0).astype(np.int16)
    T["fold"] = fold_of((T["ix"] + 0.5) * FT, (T["iz"] + 0.5) * FT)
    _tiles(T, sq)
    u, c = np.unique(sq[np.r_[True, (sq[1:] != sq[:-1]) | (T["pas"][1:] != T["pas"][:-1])]] if len(sq) else sq, return_counts=True)
    store.say_held()
    say(f"  THE GROUND of the {store.cap} capture: {len(F):,} frames {dt} s apart, {n_cells / 1e6:.1f} million cells; {len(u):,} squares of 1 ft, {int((c >= 2).sum()):,} seen on 2 passes or more, {int((c >= 3).sum()):,} on 3; {len(sq):,} rows (a pass's own cells spread {inches(T['iqr'])} in, 25th to 75th: 50 / 80 / 95% of rows)", flush=True)
    lv = np.unique(sq[(T["level"] > 0) & ~T["both"]])
    say(f"    left out: {n_rub:,} rows of levels a tenth or more rubbed out, {int(few.sum()):,} of under {least} cells. Two levels seen at once in {len(np.unique(sq[T['both']])):,} squares; heights over 4 in apart but never seen together (one surface put at two heights, or two things) in {len(lv):,}. {time.time() - t0:.0f} s", flush=True)
    return T


def _tiles(T, sq):
    """PLACE AND SHAPE APART. In each 15 ft tile, each pass's heights against what the passes together say: one offset
    and (where its squares reach over half the tile) one lean, fitted turn about on the squares two passes or more saw;
    ys = the height with those taken out (a pass with no such squares in a tile is left as it is, and has no row)."""
    n = len(sq)
    ys, X = T["y"].astype(np.float64).copy(), []
    tx, tz = np.floor((T["ix"] + 0.5) * FT / TILE).astype(np.int64), np.floor((T["iz"] + 0.5) * FT / TILE).astype(np.int64)
    dx, dz = (T["ix"] + 0.5) * FT - (tx + 0.5) * TILE, (T["iz"] + 0.5) * FT - (tz + 0.5) * TILE
    o = np.lexsort((T["t"], tz, tx)); b = _groups(tx[o], tz[o]) if n else np.zeros(1, int)
    for a, e in zip(b[:-1], b[1:]):
        r = o[a:e]
        p = pass_numbers(T["t"][r])
        _, s = np.unique(sq[r] * 64 + T["surf"][r], return_inverse=True)
        two = np.bincount(s)[s] >= 2                             # only a square two passes saw says anything of either
        has = np.array([(two & (p == k)).sum() >= 4 for k in range(p.max() + 1)])
        if not has.any():
            continue
        y = T["y"][r].astype(np.float64); fit = np.zeros(len(r)); co = np.zeros((p.max() + 1, 3))
        for _ in range(8):
            q = np.lexsort((y - fit, s)); ref = _at_share((y - fit)[q], _groups(s[q]), 0.5)
            d = y - ref[s]
            for k in np.flatnonzero(has):
                m = two & (p == k)
                A = np.stack([np.ones(m.sum()), dx[r][m], dz[r][m]], 1)
                w = np.ones(len(A))
                full = len(A) >= 12 and min(np.ptp(A[:, 1]), np.ptp(A[:, 2])) >= TILE / 2 - FT
                for _ in range(4):                               # a few squares on something else do not carry it
                    if full:
                        co[k] = np.linalg.lstsq(A * w[:, None], d[m] * w, rcond=None)[0]
                    else:
                        co[k] = [np.median(d[m]), 0, 0]; break
                    q = np.abs(d[m] - A @ co[k]); w = np.sqrt(1 / np.maximum(1, q / max(1.5 * 1.4826 * np.median(q), 1e-3)))
            co[has] -= np.median(co[has], 0)                     # nothing says which pass is right: their middle stays
            fit = (co[p] * np.stack([np.ones(len(r)), dx[r], dz[r]], 1)).sum(1)
        ys[r] = y - fit
        for k in np.flatnonzero(has):
            m = p == k
            X.append((tx[r[0]], tz[r[0]], k, T["t"][r][m].mean(), co[k, 0], co[k, 1], co[k, 2], m.sum()))
    T["ys"] = ys
    X = np.array(X, np.float64).reshape(-1, 8)
    for i, k in enumerate(("ix", "iz", "pas", "t", "off", "leanx", "leanz", "n")):
        T["tile_" + k] = X[:, i].astype(np.int32) if k in ("ix", "iz", "pas", "n") else X[:, i]


def by_square(T, col="y"):
    """The passes of each square and surface put together: ix, iz, surf, Y, e, n (together)."""
    return together(T, ("ix", "iz", "surf"), col)


# ------------------------------------------------------------------ faces

BIN, REACH_FACE = 0.005, 0.6


@nb.njit(cache=True)
def _face_frame(S, rays, lens, R, C, c, n, a, up, na, nu, HI, cnt, inc, rg, zmax):
    """One frame over one face: every 3 in of it asked where the sight that meets it there came to rest."""
    H, W = S.shape
    side = (C[0] - c[0]) * n[0] + (C[1] - c[1]) * n[1] + (C[2] - c[2]) * n[2]
    if side <= 0.3:
        return
    bins = HI.shape[1]
    for i in range(4 * na):
        for j in range(4 * nu):
            s, t = ((i + 0.5) / 4 - na / 2) * FT, ((j + 0.5) / 4 - nu / 2) * FT
            X, Y, Z = c[0] + s * a[0] + t * up[0] - C[0], c[1] + s * a[1] + t * up[1] - C[1], c[2] + s * a[2] + t * up[2] - C[2]
            z = R[0, 2] * X + R[1, 2] * Y + R[2, 2] * Z
            if z < 0.5 or z > zmax:
                continue
            x, y = (R[0, 0] * X + R[1, 0] * Y + R[2, 0] * Z) / z, (R[0, 1] * X + R[1, 1] * Y + R[2, 1] * Z) / z
            r2 = x * x + y * y; g = 1 + lens[4] * r2 + lens[5] * r2 * r2
            fu, fv = lens[0] * x * g + lens[2], lens[1] * y * g + lens[3]
            if fu < 2 or fv < 2 or fu >= W - 2 or fv >= H - 2 or g <= 0:
                continue
            u, v = int(fu), int(fv)
            r = (X * X + Y * Y + Z * Z) ** 0.5
            co = side / r
            if co < 0.35:
                continue
            q = (i >> 2) * nu + (j >> 2)
            d = S[v, u]
            inc[q] += co; rg[q] += r; cnt[q, 0] += 1
            if d == 0:
                cnt[q, 1] += 1                                  # unsaid
                continue
            if d < 0:
                cnt[q, 3] += 1                                  # sky: beyond
                continue
            x, y = rays[v, u, 0], rays[v, u, 1]
            o = side + d * ((R[0, 0] * x + R[0, 1] * y + R[0, 2]) * n[0] + (R[1, 0] * x + R[1, 1] * y + R[1, 2]) * n[1] + (R[2, 0] * x + R[2, 1] * y + R[2, 2]) * n[2])
            if o > REACH_FACE:
                cnt[q, 2] += 1                                  # something stands before it
            elif o < -REACH_FACE:
                cnt[q, 3] += 1                                  # looked through it
            elif _smooth(S, v, u):
                HI[q, min(bins - 1, int((o + REACH_FACE) / BIN))] += 1
                cnt[q, 4] += 1


def _of_bins(h, q):
    """The value at share q of counts in bins of BIN from -REACH_FACE."""
    c = np.cumsum(h); x = q * c[-1]
    i = int(np.searchsorted(c, x)); i = min(i, len(h) - 1)
    return -REACH_FACE + BIN * (i + (x - (c[i] - h[i])) / max(h[i], 1))


def face_passes(store, faces, dt=0.25, zmax=12.0, least=6):
    """WALLS, FOOT BY FOOT, FROM EACH PASS APART. faces: arrays centre, normal (outward: the side looked at), along, up
    (unit, in the face), half (half its length along, half its height), metres. One row a face, 1 ft x 1 ft cell and pass:
    face, ia, iu (cells along and up from the face's -along, -up corner; na = ceil(2 half / 1 ft) of them, centred), pas,
    off (the middle, along the normal and + outward, of where the sights THROUGH the cell came to rest, within 2 ft of
    the face), n of those, iqr, rng, inc (cosine), before (share of looks stopped over 2 ft before it), beyond (over 2 ft
    behind, or sky: a window, a gap, or the face is not there), unsaid, t, weak, rub (the share of the cell the owner
    rubbed out: over 0.1 it judges nothing). off is nan where fewer than `least` came
    to rest near it. A sight is given to a face because it MEETS it, never because its point lies near."""
    say, t0 = store.say, time.time()
    G = {k: np.asarray(faces[k], np.float64) for k in ("centre", "normal", "along", "up", "half")}
    m = len(G["centre"])
    na, nu = (np.maximum(1, np.ceil(2 * G["half"][:, k] / FT - 0.05).astype(int)) for k in (0, 1))
    st = [dict(HI=np.zeros((a * b, int(round(2 * REACH_FACE / BIN))), np.int32), cnt=np.zeros((a * b, 5), np.int64), inc=np.zeros(a * b), rg=np.zeros(a * b), last=np.full(a * b, -1e9), t=np.zeros(a * b), tn=np.zeros(a * b, int), pas=np.zeros(a * b, int), wk=np.zeros(a * b)) for a, b in zip(na, nu)]
    rows, F = [], store.frames(dt)
    rub = []                                                      # the share of each cell the owner rubbed out: 16 places of it, on the face or 2 in off it
    for f in range(m):
        q = np.stack(np.meshgrid((np.arange(4 * na[f]) + 0.5) / 4 - na[f] / 2, (np.arange(4 * nu[f]) + 0.5) / 4 - nu[f] / 2, indexing="ij"), -1) * FT
        P = G["centre"][f] + q[..., :1] * G["along"][f] + q[..., 1:] * G["up"][f]
        x = np.any([store.rubbed(P + o * G["normal"][f]) for o in (-0.05, 0.0, 0.05)], 0)
        rub.append(x.reshape(na[f], 4, nu[f], 4).mean((1, 3)).ravel())
    tick = Tick("the faces", len(F), say)

    def end(f, q):
        s = st[f]
        for c in q:
            N = s["cnt"][c]
            if N[0] >= least:
                h, k = s["HI"][c], N[4] >= least
                rows.append((f, c // nu[f], c % nu[f], s["pas"][c], _of_bins(h, 0.5) if k else np.nan, N[4], _of_bins(h, 0.75) - _of_bins(h, 0.25) if k else np.nan, s["rg"][c] / N[0], s["inc"][c] / N[0], N[2] / N[0], N[3] / N[0], N[1] / N[0], s["t"][c] / s["tn"][c], s["wk"][c] / s["tn"][c] > 0.5, rub[f][c]))
                s["pas"][c] += 1
        for k in ("HI", "cnt", "inc", "rg", "t", "tn", "wk"):
            s[k][q] = 0
    rad = np.hypot(G["half"][:, 0], G["half"][:, 1])
    for a, i in enumerate(F):
        R, C = store.c2w[i, :3, :3], store.c2w[i, :3, 3]
        d = G["centre"] - C
        z = d @ R[:, 2]
        S = None
        for f in np.flatnonzero((np.linalg.norm(d, axis=1) < zmax * 1.4 + rad) & (z > -rad) & (z < zmax + rad)):
            if S is None:
                S, rays, lens = store.seen(i), store.rays(i), store.flat(i)
            s = st[f]
            end(f, np.flatnonzero((s["cnt"][:, 0] > 0) & (store.t[i] - s["last"] > GAP)))      # nobody has looked there for 30 s: that pass is over
            was = s["cnt"][:, 0].copy()
            _face_frame(S, rays, lens, R, C, G["centre"][f], G["normal"][f], G["along"][f], G["up"][f], int(na[f]), int(nu[f]), s["HI"], s["cnt"], s["inc"], s["rg"], zmax)
            got = s["cnt"][:, 0] > was
            s["last"][got] = store.t[i]; s["t"][got] += store.t[i]; s["tn"][got] += 1; s["wk"][got] += store.weak[i]
        tick(a)
    for f in range(m):
        end(f, np.flatnonzero(st[f]["cnt"][:, 0] > 0))
    X = np.array(rows, np.float64).reshape(-1, 15)
    T = {k: X[:, i].astype(np.int32) if k in ("face", "ia", "iu", "pas", "n") else X[:, i] > 0.5 if k == "weak" else X[:, i] for i, k in enumerate(("face", "ia", "iu", "pas", "off", "n", "iqr", "rng", "inc", "before", "beyond", "unsaid", "t", "weak", "rub"))}
    T["fold"] = fold_of(G["centre"][:, 0], G["centre"][:, 2])[T["face"]]
    k = np.isfinite(T["off"])
    u, c = np.unique(T["face"][k].astype(np.int64) << 40 | T["ia"][k].astype(np.int64) << 20 | T["iu"][k], return_counts=True)
    store.say_held()
    say(f"  THE FACES by the {store.cap} capture: {m:,} faces, {int((na * nu).sum()):,} cells of 1 ft; seen on a pass or more {len(u):,}, on 2 or more {int((c >= 2).sum()):,}; {len(X):,} rows; a cell's pass stands {inches(np.abs(T['off']))} in from the face given (50 / 80 / 95%), its own cells spread {inches(T['iqr'])}; rows mostly hidden {int((T['before'] > 0.5).sum()):,}, mostly looked through {int((T['beyond'] > 0.5).sum()):,}, over a tenth rubbed out {int((T['rub'] > 0.1).sum()):,}. {time.time() - t0:.0f} s", flush=True)
    return T


# ------------------------------------------------------------------ trunks

@nb.njit(cache=True)
def _trunk_line(S, rays, lens, R, C, Q, ax, r0):
    """One line across a trunk at the point Q of its middle: the run of cells on it between two steps to something
    farther -> (ok, the first cell's sight, the last's, the middle third's depth, cells across)."""
    H, W = S.shape
    q = np.zeros(3); w = np.zeros(3)
    for k in range(3):
        q[k] = R[0, k] * (Q[0] - C[0]) + R[1, k] * (Q[1] - C[1]) + R[2, k] * (Q[2] - C[2])
        w[k] = R[0, k] * ax[0] + R[1, k] * ax[1] + R[2, k] * ax[2]
    e = np.zeros((2, 2))
    if q[2] < 1.0 or q[2] > 9.0:
        return 0, e, 0.0, 0.0, e[0]
    f = lens[0]
    x, y = q[0] / q[2], q[1] / q[2]
    g = 1 + lens[4] * (x * x + y * y) + lens[5] * (x * x + y * y) ** 2
    u0, v0 = f * x * g + lens[2], lens[1] * y * g + lens[3]
    du, dv = w[0] - x * w[2], w[1] - y * w[2]                    # which way the trunk runs in the picture
    s = (du * du + dv * dv) ** 0.5
    if s < 0.3:
        return 0, e, 0.0, 0.0, e[0]
    pu, pv = -dv / s, du / s                                      # across it
    front = q[2] - r0
    L = int((r0 + 0.35) * f / q[2]) + 6
    D = np.zeros(2 * L + 1)
    for k in range(-L, L + 1):
        u, v = int(np.floor(u0 + k * pu)), int(np.floor(v0 + k * pv))
        D[k + L] = S[v, u] if 0 <= u < W and 0 <= v < H else -9.0
    st = -1
    for k in range(int((r0 + 0.10) * f / q[2]) + 1):             # the cell nearest the middle that stands where the trunk should
        for j in (L - k, L + k):
            if D[j] > 0 and abs(D[j] - front) < 0.35:
                st = j; break
        if st >= 0:
            break
    if st < 0:
        return 0, e, 0.0, 0.0, e[0]
    end = np.zeros(2)
    for h in range(2):
        d, j = (-1, 1)[h], st
        while True:
            n = j + d
            if n < 0 or n > 2 * L or D[n] == -9.0:
                return 0, e, 0.0, 0.0, e[0]
            if D[n] > 0 and abs(D[n] - D[j]) <= 0.05 * D[j]:
                j = n; continue
            m = n                                                 # over cells left unsaid, up to 4 of them
            while 0 <= m <= 2 * L and D[m] == 0 and abs(m - j) <= 5:
                m += d
            if m < 0 or m > 2 * L or D[m] == 0 or D[m] == -9.0:
                return 0, e, 0.0, 0.0, e[0]
            if D[m] > 0 and D[m] < 1.05 * D[j]:                   # nearer, or the same thing going on: its side is not seen
                return 0, e, 0.0, 0.0, e[0]
            end[h] = 0.5 * (j + m)
            break
    a, b = end[0], end[1]
    if b - a < 3:
        return 0, e, 0.0, 0.0, e[0]
    for h in range(2):                                            # the two edges' sights, the bend out of them by the nearest cell's
        k = end[h] - L
        fu, fv = u0 + k * pu, v0 + k * pv
        u, v = min(W - 1, max(0, int(np.floor(fu)))), min(H - 1, max(0, int(np.floor(fv))))
        e[h, 0], e[h, 1] = rays[v, u, 0] + (fu - u - 0.5) / f, rays[v, u, 1] + (fv - v - 0.5) / lens[1]
    lo, hi = int(np.ceil(a + (b - a) / 3)), int(np.floor(b - (b - a) / 3))
    t = np.sort(D[lo:hi + 1][D[lo:hi + 1] > 0])
    if not len(t):
        return 0, e, 0.0, 0.0, e[0]
    return 1, e, t[len(t) // 2], b - a, 0.5 * (e[0] + e[1])


def trunk_passes(store, trunks, dt=0.25, least=2):
    """TRUNKS, 10 IN AT A TIME, FROM EACH PASS APART. trunks: arrays foot (m,3), axis (m,3) unit and upward, r (m,) about
    how thick (half), lo, hi (m,) the stretch along the axis from the foot, metres. One row a trunk, slice and pass: trunk,
    slice (its middle stands lo + (slice + 0.5) x 10 in up the axis), pas, x, y, z (the middle: the front surface and the
    radius behind it along the sight), r (from how wide it stands between two steps to what is behind), fx, fy, fz (the
    front surface), w (cells across), n (frames), rng, az (deg: which way the sight went, atan2(dx, dz)), t, weak, rub (the share of its round the owner rubbed out). A side
    hidden by something nearer, or running on into something at its own depth, says nothing."""
    say, t0 = store.say, time.time()
    G = {k: np.asarray(trunks[k], np.float64) for k in ("foot", "axis", "r", "lo", "hi")}
    G["axis"] = G["axis"] / np.linalg.norm(G["axis"], axis=1, keepdims=True)
    m, SL = len(G["foot"]), 10 / IN
    ns = np.maximum(1, np.floor((G["hi"] - G["lo"]) / SL + 0.05).astype(int))
    rows, F = [], store.frames(dt)
    tick = Tick("the trunks", len(F), say)
    mid = G["foot"] + G["axis"] * (0.5 * (G["lo"] + G["hi"]))[:, None]
    for a, i in enumerate(F):
        R, C = store.c2w[i, :3, :3], store.c2w[i, :3, 3]
        d = mid - C; ln = 0.5 * (G["hi"] - G["lo"])
        S = None
        for k in np.flatnonzero((np.linalg.norm(d, axis=1) < 9 + ln) & (d @ R[:, 2] > -ln)):
            ax = G["axis"][k]
            for s in range(ns[k]):
                Q = G["foot"][k] + ax * (G["lo"][k] + (s + 0.5) * SL)
                if (Q - C) @ R[:, 2] < 1.0:
                    continue
                if S is None:
                    S, rays, lens = store.seen(i, whole=True), store.rays(i), store.flat(i)
                got = []
                for h in (-0.08, -0.04, 0.0, 0.04, 0.08):
                    ok, e, z, w, c = _trunk_line(S, rays, lens, R, C, Q + h * ax, ax, float(G["r"][k]))
                    if not ok:
                        continue
                    E = np.concatenate([e, np.ones((2, 1))], 1) @ R.T            # the two edges' sights, across the trunk only
                    E -= (E @ ax)[:, None] * ax; E /= np.linalg.norm(E, axis=1, keepdims=True)
                    sn = np.sqrt(max(0.0, (1 - E[0] @ E[1]) / 2))                 # sine of half the angle it fills
                    front = C + z * (R @ np.array([c[0], c[1], 1.0]))
                    v = front - C; p = v - (v @ ax) * ax; dist = np.linalg.norm(p)
                    r = dist * sn / (1 - sn)
                    b = E[0] + E[1]; b /= np.linalg.norm(b)
                    X = front + r * b - h * ax
                    got.append((*X, r, *(front - h * ax), w, np.linalg.norm(v), np.degrees(np.arctan2(v[0], v[2]))))
                if len(got) >= 3:
                    rows.append((k, s, store.t[i], store.weak[i], *np.median(np.array(got), 0)))
        tick(a)
    X = np.array(rows, np.float64).reshape(-1, 14)
    o = np.lexsort((X[:, 2], X[:, 1], X[:, 0])); X = X[o]
    out = []
    b = _groups(X[:, 0], X[:, 1])
    for a, e in zip(b[:-1], b[1:]):
        p = pass_numbers(X[a:e, 2]); q = 0
        for k in range(p.max() + 1):
            Y = X[a:e][p == k]
            if len(Y) >= least:
                md = np.median(Y[:, 4:], 0)
                w = np.radians(Y[:, 13])
                out.append((*Y[0, :2], q, *md[:9], len(Y), np.degrees(np.arctan2(np.sin(w).mean(), np.cos(w).mean())), Y[:, 2].mean(), Y[:, 3].mean() > 0.5)); q += 1
    X = np.array(out, np.float64).reshape(-1, 16)
    a_ = np.linspace(0, 2 * np.pi, 12, endpoint=False)
    ring = np.stack([np.cos(a_), 0 * a_, np.sin(a_)], 1)
    P = X[:, None, 3:6] + ring[None] * X[:, None, 6:7]
    T = {k: X[:, i].astype(np.int32) if k in ("trunk", "slice", "pas", "n") else X[:, i] > 0.5 if k == "weak" else X[:, i] for i, k in enumerate(("trunk", "slice", "pas", "x", "y", "z", "r", "fx", "fy", "fz", "w", "rng", "n", "az", "t", "weak"))}
    T["rub"] = store.rubbed(P).mean(1)
    T["fold"] = fold_of(G["foot"][:, 0], G["foot"][:, 2])[T["trunk"]]
    store.say_held()
    say(f"  THE TRUNKS by the {store.cap} capture: {m:,} trunks, {int(ns.sum()):,} slices of 10 in; {len(X):,} rows, {len(np.unique(T['trunk'])):,} trunks seen; thick (whole) {inches(2 * T['r'])} in (50 / 80 / 95%). {time.time() - t0:.0f} s", flush=True)
    return T


# ------------------------------------------------------------------ the floors: how far the twin's own witnesses stand apart

def _pairs(keys, val, pas):
    """For each thing (keys, sorted here) seen on 2 passes or more, one pass and the next: their values' difference, and
    the two rows it is of."""
    o = np.lexsort((pas,) + tuple(keys[::-1])); v = val[o]
    same = np.ones(max(len(o) - 1, 0), bool)
    for k in keys:
        same &= k[o][1:] == k[o][:-1]
    i = np.flatnonzero(same & (pas[o][1:] != pas[o][:-1]))
    return v[i + 1] - v[i], o[i], o[i + 1]


def _sd(d):
    """One witness's own spread from the differences of two: the middle of their sizes, x 1.4826, over root 2."""
    d = np.asarray(d); d = d[np.isfinite(d)]
    return float(1.4826 * np.median(np.abs(d)) / np.sqrt(2)) if len(d) else np.nan


def _whole(T, keys, val, least=5):
    """A face's cells, or a trunk's slices, seen on one pass share that pass's camera: what a whole pass stands off the
    next by (the middle over 5 cells or more) is PLACE, and does not average away over the cells; what a cell keeps when
    that is taken out is SHAPE. -> (shape m, place m, the pairs of whole passes it is told by)."""
    o = np.lexsort((T["t"], T[keys[0]])); k, t = T[keys[0]][o], T["t"][o]
    p = np.empty(len(o), np.int64); p[o] = np.cumsum(np.r_[True, (np.diff(k) != 0) | (np.diff(t) > GAP)])      # the whole thing's own passes, by the clock
    d, i, j = _pairs([T[q] for q in keys], T[val], p)
    if not len(d):
        return np.nan, np.nan, 0
    _, g, n = np.unique(np.stack([p[i], p[j]], 1), axis=0, return_inverse=True, return_counts=True); g = g.ravel()
    q = np.lexsort((d, g)); mid = _at_share(d[q], _groups(g[q]), 0.5)
    m = n >= least
    return _sd((d - mid[g])[m[g]]), _sd(mid[m]), int(m.sum())


def _shared(D, block, say, what):
    """The part of the captures' difference D that does not average away: the middle of D in each block (10 ft of
    ground, a face, a trunk), the spread of those middles less what the squares' own scatter would give them."""
    u, g = np.unique(block, axis=0, return_inverse=True); g = g.ravel()
    B, own = [], []
    for k in range(len(u)):
        d = D[g == k]
        if len(d) >= 5:
            B.append(np.median(d)); own.append(1.4826 * np.median(np.abs(d - np.median(d))) * 1.2533 / np.sqrt(len(d)))
    if len(B) < 4:
        say(f"    {what}: too few of them seen by both captures ({len(B)}) to tell what they share", flush=True)
        return dict(blocks=len(B), steady_in=None, shared_in=None)
    B = np.array(B); steady = float(np.median(B)); s = 1.4826 * float(np.median(np.abs(B - steady))); own = float(np.median(own))
    return dict(blocks=len(B), steady_in=round(steady * IN, 2), shared_in=round(float(np.sqrt(max(0.0, s * s - own * own))) * IN, 2), blocks_80_in=round(pct(np.abs(B - steady), [80])[0] * IN, 2))


def _match_squares(a, b):
    """Two captures' squares (by_square) put together: the same square, and of two surfaces in it the nearest, both ways."""
    ka, kb = ({} for _ in range(2))
    for A, k in ((a, ka), (b, kb)):
        for i, q in enumerate(zip(A["ix"].tolist(), A["iz"].tolist())):
            k.setdefault(q, []).append(i)
    I, J = [], []
    for q, x in ka.items():
        y = kb.get(q)
        if not y:
            continue
        if len(x) == 1 and len(y) == 1:
            I.append(x[0]); J.append(y[0]); continue
        d = np.abs(a["Y"][x][:, None] - b["Y"][y][None])
        for i in range(len(x)):
            j = int(d[i].argmin())
            if int(d[:, j].argmin()) == i:
                I.append(x[i]); J.append(y[j])
    return np.array(I, int), np.array(J, int)


def sure_ground(a, b, say=print):
    """THE SQUARES THE GROUND'S RULES MAY BE TUNED ON: 2 passes or more of the locked capture (table a), the second (b)
    within 1 in after one offset a 15 ft tile (the snow). -> dict ix, iz, surf, Y (the locked height), e (how unsure, 0.7
    in at most), and the number of tiles they lie in."""
    A, B = by_square(a), by_square(b)
    i, j = _match_squares(A, B)
    D = B["Y"][j] - A["Y"][i]
    tx, tz = (np.floor((A[k][i] + 0.5) * FT / TILE).astype(int) for k in ("ix", "iz"))
    _, g = np.unique(np.stack([tx, tz], 1), axis=0, return_inverse=True); g = g.ravel()
    off = np.array([np.median(D[g == k]) for k in range(g.max() + 1)]) if len(g) else np.zeros(0)
    ok = (A["n"][i] >= 2) & (np.abs(D - off[g]) <= 1 / IN) & (A["e"][i] <= 0.7 / IN) if len(g) else np.zeros(0, bool)
    k = i[ok]; tiles = len(np.unique(g[ok]))
    say(f"    SURE squares (2 locked passes or more, unsure by 0.7 in at most, the second capture within 1 in after one offset a tile): {len(k):,} of {len(i):,} seen by both, in {tiles} tiles of 15 ft{'' if len(k) >= 500 and tiles >= 5 else ': UNDER 500, OR UNDER 5 TILES: they may rank rules, not set a mark'}", flush=True)
    return dict(ix=A["ix"][k], iz=A["iz"][k], surf=A["surf"][k], Y=A["Y"][k], e=A["e"][k], tiles=tiles)


def floors(ground=None, faces=None, trunks=None, say=print):
    """HOW FAR THE TWIN'S OWN WITNESSES STAND APART, before any AR number. Each of ground, faces, trunks: (the locked
    capture's table, the second's or None). RANDOM = one pass against the next (falls as passes are added), in two parts:
    SHAPE (a cell's own, falls over cells too) and PLACE (one pass's camera, the same over a 15 ft tile, a face or a trunk:
    falls over passes only). SHARED = the captures' difference a block at a time (does not fall). An error of the AR under
    these is not an error. Things in the lock box (fold 3) are left out of every number. -> dict, inches."""
    out = {}
    ground, faces, trunks = (None if X is None else tuple(_take(T, T["fold"] != 3) if T is not None and "fold" in T else T for T in X) for X in (ground, faces, trunks))
    say("  THE FLOORS (inches; random = one pass's own, from a pass against the next; shared = what stays however many passes: the captures' difference is its least, the five tapes' 4.9 in rms, 3.5 in an end, its most; the lock box left out)", flush=True)

    def both(what, tabs, val, keys, comb, place=None):
        r = {}
        for cap, T in zip(("locked", "second"), tabs):
            if T is None or not len(T["pas"]):
                continue
            ok = np.isfinite(T[val])
            T = _take(T, ok)
            d = _pairs([T[k] for k in keys], T[val], T["pas"])[0]
            r[cap] = dict(pairs=len(d), apart_in=[round(v * IN, 2) for v in pct(np.abs(d))], random_in=round(_sd(d) * IN, 2))
            line = f"    {what}, {cap}: a pass against the next {inches(d := np.abs(d))} in apart (50 / 80 / 95%, {len(d):,} pairs), so one pass is good to {r[cap]['random_in']:.1f}"
            if place:
                s = _pairs([T[k] for k in keys], T[place], T["pas"])[0]
                sh, al = _sd(s), _sd(_pairs([T[k] for k in keys], T[val], T["pas"])[0])
                r[cap].update(shape_in=round(sh * IN, 2), place_in=round(float(np.sqrt(max(0, al * al - sh * sh))) * IN, 2))
                line += f": {r[cap]['shape_in']:.1f} of it SHAPE, {r[cap]['place_in']:.1f} PLACE (one offset and lean a pass over 15 ft)"
            else:
                sh, pl, n = _whole(T, keys, val)
                r[cap].update(shape_in=round(sh * IN, 2) if n >= 4 else None, place_in=round(pl * IN, 2) if n >= 4 else None, whole_pairs=n)
                line += f": {r[cap]['shape_in']:.1f} of it SHAPE (a cell's own), {r[cap]['place_in']:.1f} PLACE (a whole {keys[0]} by one pass against the next, {n:,} such pairs: more cells do not lessen it, more passes do)" if n >= 4 else "; too few whole passes to part shape from place"
            say(line, flush=True)
        if tabs[1] is not None and tabs[0] is not None:
            D, e, bl = comb(*tabs)
            if len(D) >= 20:
                sh = _shared(D, bl, say, what)
                st = np.median(D)
                q = float(np.percentile(np.abs(D - st) / e, 68))
                r.update(captures=dict(n=len(D), apart_in=[round(v * IN, 2) for v in pct(np.abs(D))], **sh), stretch=round(q, 2))
                say(f"    {what}, CAPTURE AGAINST CAPTURE: {inches(np.abs(D))} in apart ({len(D):,}); one steady difference of {st * IN:+.2f} (the second less the locked); past that, " + (f"SHARED {sh['shared_in']} over {sh['blocks']} blocks. " if sh["shared_in"] is not None else "the shared part cannot be told. ")
                    + f"What a place says of its own sureness is to be multiplied by {q:.2f}{' (it is sure enough as it is)' if q <= 1 else ''} for two in three to hold", flush=True)
            else:
                say(f"    {what}: only {len(D)} places seen by both captures", flush=True)
        out[what] = r

    if ground is not None:
        def comb(a, b):
            A, B = by_square(a), by_square(b)
            i, j = _match_squares(A, B)
            return B["Y"][j] - A["Y"][i], np.hypot(A["e"][i], B["e"][j]), np.stack([(A["ix"][i] // 10), (A["iz"][i] // 10)], 1)
        both("ground", ground, "y", ("ix", "iz", "surf"), comb, "ys")
        if ground[1] is not None:
            s = sure_ground(ground[0], ground[1], say)
            out["ground"]["sure_squares"], out["ground"]["sure_tiles"] = len(s["ix"]), s["tiles"]

    def same(a, b, keys, col):
        """The things both captures saw: the second's middle less the locked's, how unsure, and the first key (the block)."""
        A, B = together(a, keys, col), together(b, keys, col)
        code = lambda X: (X[keys[0]].astype(np.int64) << 40) | (X[keys[1]].astype(np.int64) << 20) | (X[keys[2]] if len(keys) > 2 else 0)
        _, i, j = np.intersect1d(code(A), code(B), return_indices=True)
        return B["Y"][j] - A["Y"][i], np.hypot(A["e"][i], B["e"][j]), A[keys[0]][i][:, None]
    if faces is not None:
        k = ("face", "ia", "iu")
        both("faces", faces, "off", k, lambda a, b: same(a, b, k, "off"))
    if trunks is not None:
        k = ("trunk", "slice")
        for v, nm in (("x", "trunks' middles, one way across"), ("z", "trunks' middles, the other way"), ("r", "trunks' half thickness")):
            both(nm, trunks, v, k, lambda a, b, v=v: same(a, b, k, v))
    return out


# ------------------------------------------------------------------ the self-test: a made-up yard with known answers

@nb.njit(cache=True, nogil=True)
def _draw(rays, R, C, slope, rects, cyls, far=60.0):
    """A made-up yard as one camera sees it: z along its axis, -1 = sky. The ground y = slope x; rects (centre, normal,
    along, half, half up; what is up in them follows); cyls (a point, axis, half thick, half long)."""
    H, W = rays.shape[:2]
    out = np.empty((H, W), np.float32)
    for v in range(H):
        for u in range(W):
            x, y = rays[v, u, 0], rays[v, u, 1]
            d0, d1, d2 = R[0, 0] * x + R[0, 1] * y + R[0, 2], R[1, 0] * x + R[1, 1] * y + R[1, 2], R[2, 0] * x + R[2, 1] * y + R[2, 2]
            z = 1e9
            q = d1 - slope * d0
            if abs(q) > 1e-9:
                t = (slope * C[0] - C[1]) / q
                if t > 0:
                    z = t
            for i in range(len(rects)):
                r = rects[i]
                q = d0 * r[3] + d1 * r[4] + d2 * r[5]
                if abs(q) < 1e-9:
                    continue
                t = ((r[0] - C[0]) * r[3] + (r[1] - C[1]) * r[4] + (r[2] - C[2]) * r[5]) / q
                if t <= 0 or t >= z:
                    continue
                a, b, c = C[0] + t * d0 - r[0], C[1] + t * d1 - r[1], C[2] + t * d2 - r[2]
                if abs(a * r[6] + b * r[7] + c * r[8]) <= r[9]:
                    e, f, g = r[4] * r[8] - r[5] * r[7], r[5] * r[6] - r[3] * r[8], r[3] * r[7] - r[4] * r[6]
                    if abs(a * e + b * f + c * g) <= r[10]:
                        z = t
            for i in range(len(cyls)):
                k = cyls[i]
                w0, w1, w2 = C[0] - k[0], C[1] - k[1], C[2] - k[2]
                da, wa = d0 * k[3] + d1 * k[4] + d2 * k[5], w0 * k[3] + w1 * k[4] + w2 * k[5]
                p0, p1, p2 = d0 - da * k[3], d1 - da * k[4], d2 - da * k[5]
                o0, o1, o2 = w0 - wa * k[3], w1 - wa * k[4], w2 - wa * k[5]
                A, B, D = p0 * p0 + p1 * p1 + p2 * p2, p0 * o0 + p1 * o1 + p2 * o2, o0 * o0 + o1 * o1 + o2 * o2 - k[6] * k[6]
                h = B * B - A * D
                if h < 0 or A < 1e-12:
                    continue
                t = (-B - h ** 0.5) / A
                if 0 < t < z and abs(wa + t * da) <= k[7]:
                    z = t
            out[v, u] = z if z < far else -1.0
    return out


def _yard():
    """8 m of wall at z = 0 looking to +z (a hole 1 m wide in it, a room 3 m deep behind), 2.5 m more turned back by 5
    degrees, a deck 1.5 ft up, two trunks (one leaning), limbs 2 and 4 in thick, a wall behind the walker."""
    sl = 0.04
    a5 = np.radians(5)
    X = np.array([1.0, 0, 0])
    rect = lambda c, n, a, h, k: [*c, *n, *a, h, k]
    R = [rect((-2.5, 1.5, 0), (0, 0, 1), X, 2.5, 1.6), rect((3.0, 1.5, 0), (0, 0, 1), X, 2.0, 1.6), rect((0.5, 0.6, 0), (0, 0, 1), X, 0.5, 0.7), rect((0.5, 2.7, 0), (0, 0, 1), X, 0.5, 0.4),
         rect((0.5, 1.5, -3), (0, 0, 1), X, 4.0, 3.0),
         rect((5 + 1.25 * np.cos(a5), 1.6, -1.25 * np.sin(a5)), (np.sin(a5), 0, np.cos(a5)), (np.cos(a5), 0, -np.sin(a5)), 1.25, 1.6),
         rect((-7.0, 0.30, 1.7), (0, 1, 0), X, 1.0, 1.5), rect((-7.0, 0.0, 3.2), (0, 0, 1), X, 1.0, 0.30), rect((-6.0, 0.0, 1.7), (1, 0, 0), (0, 0, 1.0), 1.5, 0.30),
         rect((0, 2, 13.0), (0, 0, -1), X, 14.0, 3.0)]
    lean = np.array([np.sin(np.radians(6)), np.cos(np.radians(6)), 0])
    K = [[-3.5, 1.5, 1.2, 0, 1, 0, 5 / IN, 3.5], [2.6, 1.5, 1.3, *lean, 4 / IN, 3.5], [-3.0, 3.1, 1.5, 1, 0, 0, 1 / IN, 1.6], [2.0, 2.9, 1.5, 1, 0, 0, 2 / IN, 1.6]]
    return sl, np.array(R, np.float64), np.array(K, np.float64)


def _walk(rng, passes, each):
    """Cameras (n,4,4) and the second each stands there: passes along the wall 0.4 m a second, looking at it, the ground
    and up in turn; 40 s and more between passes. The phone is upright, so its picture lies on its side."""
    M, t = [], []
    for p in range(passes):
        for j in range(each):
            s = j / each
            x, zz = (-7.5 + 14 * s) * (1 if p % 2 == 0 else -1) - (0.5 if p % 2 else 0), 3.3 + 0.3 * p + 0.1 * rng.normal()
            c = np.array([x, 0.04 * x + 1.5 + 0.03 * rng.normal(), zz])
            yaw, pitch = np.radians(12 * np.sin(5 * s + p) + 8 * (p - 1)), np.radians((-14, 4, -24)[j % 3] + 4 * rng.normal())
            f = np.array([np.sin(yaw) * np.cos(pitch), np.sin(pitch), -np.cos(yaw) * np.cos(pitch)])
            right = np.cross(f, [0, 1, 0]); right /= np.linalg.norm(right); down = np.cross(f, right)
            R = np.stack([down, -right, f], 1)                    # the picture's x runs down the yard, its y to the left
            m = np.eye(4); m[:3, :3] = R; m[:3, 3] = c
            M.append(m); t.append(p * (each * 0.75 + 40) + 0.75 * j)
    return np.array(M), np.array(t)


def _sight(x, y, K, k1):
    """The sights of places in the depth picture (cells, whole numbers at their edges), the bend taken out: (n,2)."""
    a = np.stack([(x - K[0, 2]) / K[0, 0], (y - K[1, 2]) / K[1, 1]], 1); q = a.copy()
    for _ in range(8):
        q = a / (1 + k1 * (q ** 2).sum(1, keepdims=True))
    return q


def _write(d, cap, M, t, off, seed, k1=0.0, number=True, about=True, lose=(), wander=()):
    """A made-up capture in the store's and COLMAP's own files. off (n,3): how far each camera is believed to stand from
    where it stood (the solve's error, in its points as well). lose: frames the solver gave no camera. wander: frames it
    placed 0.7 m off."""
    import struct
    rng = np.random.default_rng(seed)
    sd, md = os.path.join(d, cap), os.path.join(d, cap + "-model")
    os.makedirs(sd); os.makedirs(md)
    H, W, f, F = 280, 504, 349.4, 887.4
    K = np.array([[f, 0, W / 2], [0, F * 280 / 720, H / 2], [0, 0, 1.0]])
    rays = _rays(H, W, K[0, 0], K[1, 1], K[0, 2], K[1, 2], k1, 0.0)
    n = len(M); sl, rects, cyls = _yard()
    Mb = M.copy(); Mb[:, :3, 3] += off
    for i in wander:
        Mb[i, :3, 3] += [0.2, 0.1, -0.7]
    name = lambda i: ("new/" if cap == "second" else "") + f"f{int(round(t[i] * 4)) + 1:06d}.jpg"
    s, A = 5.07, _exp([0.3, 1.1, -0.4]); T = np.array([3.0, -1.0, 7.0])      # twin = s A solve + T
    dep, sky, img, pts = np.zeros((n, H, W), np.uint16), np.zeros((n, H, W), bool), [], []
    vv, uu = np.mgrid[0:H, 0:W]
    pid = 7
    from concurrent.futures import ThreadPoolExecutor
    with ThreadPoolExecutor(os.cpu_count() or 4) as pool:
        Z = list(pool.map(lambda m: _draw(rays, m[:3, :3].copy(), m[:3, 3].copy(), sl, rects, cyls), M))
    for i in range(n):
        z = Z[i]
        sky[i] = z < 0
        ph = rng.uniform(0, 6.28, 4)
        warp = 0.03 * np.sin(uu / W * 5 + ph[0]) + 0.025 * np.sin(vv / H * 4 + ph[1])
        # matched points: on the true surfaces, seen from the camera where the solve believes it
        x2, y2 = rng.uniform(3, W - 3, 700), rng.uniform(3, H - 3, 700)
        q = _sight(x2, y2, K, k1)
        zz = _draw(q[None], M[i, :3, :3], M[i, :3, 3], sl, rects, cyls)[0]
        k = (zz > 0) & (zz < 30); x2, y2, q, zz = x2[k], y2[k], q[k], zz[k]
        u, v = x2.astype(int), y2.astype(int)
        warp -= np.median(warp[v, u])
        if not number:
            warp += rng.normal(0, 0.1) + 0.15
        dd = np.where(z > 0, z * np.exp(warp), 0)
        near = np.zeros((H, W), bool)                            # the least sure cells are blank: beside steps in depth, here and there
        j = np.abs(np.diff(np.where(z > 0, z, 60), axis=0, append=z[-1:])) > 0.3 * np.where(z > 0, z, 60)
        near[j & (rng.random((H, W)) < 0.6)] = True
        dep[i] = np.where(near, 0, np.clip(np.round(dd * 1000), 0, 65535)).astype(np.uint16)
        P = Mb[i, :3, 3] + (np.stack([q[:, 0], q[:, 1], np.ones(len(u))], 1) * (zz * np.exp(rng.normal(0, 0.004, len(u))))[:, None]) @ Mb[i, :3, :3].T
        ids = np.arange(pid, pid + 3 * len(P), 3); pid += 3 * len(P) + 5
        if i in lose:
            continue
        for q, X in zip(ids, (P - T) @ A / s):
            pts.append(struct.pack("<Q3d3BdQ", q, *X, 9, 9, 9, 0.6, 3) + struct.pack("<6I", 1, 2, 3, 4, 5, 6))
        Rw = (A.T @ Mb[i, :3, :3]).T; c = A.T @ (Mb[i, :3, 3] - T) / s
        two = np.zeros(len(u) + 40, Model.TWO); two["id"] = -1; two["x"][:len(u)], two["y"][:len(u)], two["id"][:len(u)] = x2 * 1280 / W, y2 * 720 / H, ids
        img.append((name(i), struct.pack("<I4d3dI", i + 1, *_quat(Rw), *(-Rw @ c), 1) + name(i).encode() + b"\0" + struct.pack("<Q", len(two)) + two.tobytes()))
    other = [struct.pack("<I4d3dI", 9000 + j, 1, 0, 0, 0, *rng.normal(0, 3, 3), 2) + (f"f{j + 1:06d}.jpg" if cap == "second" else f"new/f{j + 1:06d}.jpg").encode() + b"\0" + struct.pack("<Q", 0) for j in range(30)]
    im = other + [x[1] for x in sorted(img, key=lambda x: x[0][-6:-4] + x[0])]       # in no order that helps
    open(os.path.join(md, "images.bin"), "wb").write(struct.pack("<Q", len(im)) + b"".join(im))
    open(os.path.join(md, "points3D.bin"), "wb").write(struct.pack("<Q", len(pts)) + b"".join(pts))
    open(os.path.join(md, "cameras.bin"), "wb").write(struct.pack("<Q", 2) + b"".join(struct.pack("<iiQQ4d", c, 2, 1280, 720, F, 640, 360, k1) for c in (1, 2)))
    np.save(os.path.join(sd, "depth_mm.npy"), dep); np.save(os.path.join(sd, "sky.npy"), np.packbits(sky, axis=-1)); np.save(os.path.join(sd, "kept.npy"), np.packbits(dep > 0, axis=-1))
    np.save(os.path.join(sd, "K.npy"), np.repeat(K[None], n, 0)); np.save(os.path.join(sd, "c2w.npy"), np.round(Mb, 6)); np.save(os.path.join(sd, "go.npy"), np.arange(n) // 10)
    if about:
        json.dump({"names": [name(i) for i in range(n)], "K": np.diag([F, F, 1]).tolist(), "unit": s}, open(os.path.join(sd, "about.json"), "w"))
    return sd, md


def _exp(w):
    from scipy.spatial.transform import Rotation
    return Rotation.from_rotvec(w).as_matrix()


def _quat(R):
    from scipy.spatial.transform import Rotation
    q = Rotation.from_matrix(R).as_quat()
    return q[3], q[0], q[1], q[2]


def selftest():
    import tempfile
    t00, d = time.time(), tempfile.mkdtemp()
    ok = lambda c, *m: (_ for _ in ()).throw(AssertionError(" ".join(map(str, m)))) if not c else None
    sl, rects, cyls = _yard()
    rng = np.random.default_rng(3)
    near = lambda a, b, tol, m: ok(abs(a - b) <= tol, m, "reads", round(float(a), 4), "for", round(float(b), 4))

    # ---- one capture of four passes. The solve put each pass's cameras off: up 0, 2, -1, 0 in; toward the wall 0, 0, 3, 0 in
    M, t = _walk(rng, 4, 36)
    p = np.repeat(np.arange(4), 36)
    up, fw = np.array([0, 2, -1, 0])[p] / IN, np.array([0, 0, 3, 0])[p] / IN
    off = np.stack([0 * up, up, -fw], 1)
    g_ = np.arange(0, 0.6, 0.05)
    rubbed = np.array([[2.0 + a, sl * (2.0 + a), 2.0 + b] for a in g_ for b in g_] + [[-2.0 + a, 1.2 + b, 0] for a in g_ for b in g_])
    S = Store(*_write(d, "locked", M, t, off, 1, about=False), "locked", erased=rubbed)
    ok(S.use.all() and (S.row >= 0).all() and np.allclose(S.t, t, atol=0.13), "the frames were not told by their cameras")
    near(S.unit, 5.07, 1e-3, "the solve's unit")
    k = np.r_[3:60:2, 95:144:2]                                   # a store of every other frame, and none for a while: still told
    H = object.__new__(Store); H.model, H.n, H.c2w = S.model, len(k), S.c2w[k]
    ok(H._which(H.c2w[:, :3, 3], np.array([S.model.row[nm] for nm in S.names]))[0] == [S.names[i] for i in k], "frames of a store with gaps were told wrongly")
    ok((S.weak == ((S.t >= 60) & (S.t <= 180))).all(), "the weak stretch")
    e0, e1 = [], []
    for i in range(0, S.n, 11):
        z = _draw(S.rays(i), M[i, :3, :3], M[i, :3, 3], sl, rects, cyls); k = (S.depth(i) > 0) & (z < 12)
        e0.append(np.abs(np.log(S._raw(i)[k] / z[k]))); e1.append(np.abs(np.log(S.depth(i)[k] / z[k])))
    a, b = np.median(np.concatenate(e0)), np.median(np.concatenate(e1))
    print(f"    [test] the depth's warp: {100 * a:.1f}% off as kept, {100 * b:.1f}% held to the solve's own points", flush=True)
    ok(b < 0.4 * a and b < 0.008, "holding did not take the warp out", a, b)
    P, N, g = S.points(5, 4)
    ok(g.mean() > 0.3 and np.allclose(np.linalg.norm(N[g], axis=1), 1), "normals")

    # ---- the ground: each pass's height, place apart from shape, the deck over the lawn
    G = ground_passes(S, dt=0.7)
    lawn = ~G["both"] & (G["n"] >= 20) & (np.abs((G["iz"] + 0.5) * FT - 2.2) < 0.8) & (np.abs((G["ix"] + 0.5) * FT) < 5)
    err = (G["y"] - sl * (G["ix"] + 0.5) * FT) * IN
    for k, w in enumerate((0, 2, -1, 0)):
        m = lawn & (np.abs(G["t"] - t[p == k].mean()) < 25)
        near(np.median(err[m]), w, 0.25, f"the lawn's height by pass {k}, in")
    shape = G["ys"][lawn] - sl * (G["ix"][lawn] + 0.5) * FT
    ok(1.4826 * np.median(np.abs(shape - np.median(shape))) * IN < 0.4 < np.std(err[lawn]), "place was not told from shape")
    ok(not ((np.abs((G["ix"] + 0.5) * FT - 2.3) < 0.15) & (np.abs((G["iz"] + 0.5) * FT - 2.3) < 0.15)).any() and lawn.sum() > 300, "lawn that was rubbed out was given")
    deck = (np.abs((G["ix"] + 0.5) * FT + 7) < 0.7) & (np.abs((G["iz"] + 0.5) * FT - 1.7) < 1.1)
    near(np.median(G["y"][deck]) * IN, 0.30 * IN, 1.0, "the deck's height")
    f0 = floors(ground=(G, None))
    near(f0["ground"]["locked"]["random_in"], 1.5, 0.9, "passes 0, 2, -1, 0 in off: one pass's own"); ok(f0["ground"]["locked"]["shape_in"] < 0.5, "shape")

    # ---- the walls: the pass 3 in off shows, the turned piece is no part of the plane, the window is looked through
    ang = np.radians(5)
    faces = dict(centre=np.array([[0.0, 1.5, 0], [6.245, 1.5, -0.109]]), normal=np.array([[0, 0, 1.0], [np.sin(ang), 0, np.cos(ang)]]), along=np.array([[1.0, 0, 0], [np.cos(ang), 0, -np.sin(ang)]]), up=np.array([[0, 1.0, 0]] * 2), half=np.array([[4.8, 1.2], [1.1, 1.2]]))
    W = face_passes(S, faces, dt=0.7)
    sees = (W["face"] == 0) & (W["n"] >= 20) & (W["before"] < 0.1) & (W["beyond"] < 0.05)
    for k, w in enumerate((0, 0, -3, 0)):                         # the solve holds the third pass 3 in nearer the wall, so what it saw stands 3 in behind
        near(np.median(W["off"][sees & (np.abs(W["t"] - t[p == k].mean()) < 25)]) * IN, w, 0.6, f"the wall by pass {k}, in")
    near(np.nanmedian(W["off"][(W["face"] == 1) & (np.abs(W["t"] - t[p == 0].mean()) < 25)]) * IN, 0, 0.8, "the turned piece")
    na = int(np.ceil(9.6 / FT - 0.05)); xs = (W["ia"] + 0.5 - na / 2) * FT; hs = 1.5 + (W["iu"] - 3.5) * FT
    ok((W["rub"] > 0.1)[(W["face"] == 0) & (np.abs(xs + 1.7) < 0.15) & (np.abs(hs - 1.5) < 0.15)].all() and (W["rub"] > 0.1).mean() < 0.05, "the rubbed-out piece of the wall")
    hole = (W["face"] == 0) & (np.abs(xs - 0.5) < 0.2) & (np.abs(hs - 1.8) < 0.2)
    ok(hole.sum() and np.median(W["beyond"][hole]) > 0.9, "the window was not looked through")

    # ---- the trunks: middle and thickness, one leaning
    lean = cyls[1, 3:6]
    foot = np.array([[-3.5, sl * -3.5, 1.2], cyls[1, :3] - lean * 1.4])
    X = trunk_passes(S, dict(foot=foot, axis=np.array([[0, 1.0, 0], lean]), r=np.array([0.16, 0.08]), lo=np.full(2, 0.45), hi=np.full(2, 2.4)), dt=0.7)
    for k, rad in ((0, 5), (1, 4)):
        m = (X["trunk"] == k) & (np.abs(X["t"] - t[p == 2].mean()) > 25)
        A = foot[k] + (X["slice"][m] + 0.5)[:, None] * 10 / IN * (np.array([0, 1.0, 0]) if k == 0 else lean) + 0.45 * (np.array([0, 1.0, 0]) if k == 0 else lean)
        ok(m.sum() >= 8, "too few slices of trunk", k, m.sum())
        near(np.median(X["r"][m]) * IN, rad, 0.5, f"trunk {k}'s half thickness, in")
        ok(np.median(np.hypot(X["x"][m] - A[:, 0], X["z"][m] - A[:, 2])) * IN < 0.8, "trunk", k, "stands off")

    # ---- the second capture: frames with no camera and the wandering minutes are not used; the lens bends; the number is not in
    M2, t2 = _walk(rng, 4, 32)
    lose, wild = (3, 4, 5), np.flatnonzero((t2 + 200 >= 345) & (t2 + 200 <= 890))[:12]
    off2 = np.zeros((len(M2), 3)); off2[:, 1] = -0.6 / IN
    B = Store(*_write(d, "second", M2, t2 + 200, off2, 2, k1=0.05, number=False, lose=lose, wander=wild), "second")
    ok(not B.use[list(lose)].any() and not B.use[wild].any() and B.use.sum() > 40, "frames used that should not be", B.use.sum())
    ok(B.bend[0] == 0.05 and B.size is not None and S.bend[0] == 0 and S.size is None, "the bend or the number")
    i = int(np.flatnonzero(B.use)[7]); z = _draw(B.rays(i), M2[i, :3, :3], M2[i, :3, 3], sl, rects, cyls); k = (B.depth(i) > 0) & (z < 12) & (z > 0)
    ok(np.median(np.abs(np.log(B.depth(i)[k] / z[k]))) < 0.008, "the second capture's depth")
    G2 = ground_passes(B, dt=0.7)
    f1 = floors(ground=(G, G2))["ground"]
    near(f1["captures"]["steady_in"], -0.6 - 0.2, 0.5, "the second capture's ground against the first's, in")

    # ---- the air: known things from the other capture; the marks met; a wall is never empty, a place before it is; frames
    # whose camera stands wrong are found and left out (and spoil it when they are let in)
    n_bad = np.arange(8, 14)
    off3 = off.copy(); off3[n_bad] += [0.1, 0.0, -0.8]
    os.makedirs(os.path.join(d, "x")); B.use[:] = True; B.use[wild] = False; B.use[list(lose)] = False
    A1 = Store(*_write(os.path.join(d, "x"), "locked", M, t, off3, 1), "locked", erased=np.array([[x, y, 1.0] for x in np.arange(-1.2, -0.8, 0.05) for y in np.arange(1.0, 1.4, 0.05)]))
    cloud = known_from_store(B, dt=0.7)
    A = air_grid(A1, cloud, os.path.join(d, "air.npz"), dt=0.7, margin=6, above=4, below=2)
    A = read_air(os.path.join(d, "air.npz"))
    said = A["said"]
    ok(said["met"], "the two marks were not met", said)
    ok(len(A1.frames(0.7)) - said["frames"] >= len(n_bad) and said["frames"] > 110, "the frames whose cameras stand wrong", len(A1.frames(0.7)), said["frames"])
    x = np.arange(-4.5, -0.4, 0.1)
    wall, before, behind = (np.array([[a, y, z] for a in x for y in np.arange(0.6, 1.9, 0.1)]) for z in (0.0, 1 * FT, -0.6))
    s0, s1, s2 = (air_at(A, q) for q in (wall, before, behind))
    print(f"    [test] the wall called empty {100 * (s0 == 1).mean():.1f}%, a foot before it {100 * (s1 == 1).mean():.0f}%, 2 ft behind it {100 * (s2 == 1).mean():.1f}%", flush=True)
    ok((s0 == 1).mean() < 0.005 and (s0 == 2).mean() > 0.5 and (s1 == 1).mean() > 0.85 and (s2 == 1).mean() < 0.005, "the air at the wall")
    # a stop 49 ft off could not say, one 33 ft off stands; and near looks are heard before far ones
    for far, says in ((10.0, 2), (15.0, 3)):
        Z = np.full((A1.H, A1.W), far, np.float32)
        ok(_votes(np.array([[0, 0, far]]), np.eye(3), np.zeros(3), A1.flat(0), Z, *_pyramid(Z, RADII)[:1], RADII, *_pyramid(Z, RADII)[1:], np.array(WINDOWS[:1]))[0, 0] == says, "a stop", far, "m off")
    q = nearer([np.array([[v]], np.uint8) for v in (3, 2, 1)], [np.array([[v]], np.uint8) for v in (2, 0, 0)], 2)[0]
    ok([int(v[0, 0]) for v in q] == [2, 0, 0] and [int(v[0, 0]) for v in nearer(q, [np.array([[1]], np.uint8)] * 2 + [np.array([[9]], np.uint8)], 2)[0]] == [2, 0, 0], "near looks against far ones")
    ok((air_at(A, A1.erased) == 0).all() and (air_at(A, [[0, 1.0, 900.0]]) == 0).all(), "a place rubbed out, or outside, was judged")
    limb = np.array([[a, 3.1, 1.5] for a in np.arange(-4.3, -1.8, 0.1)])
    ok((air_at(A, limb) == 1).mean() < 0.15, "a 2 in limb was called empty")
    ok(A["lines"][A["air"]].min() >= 1 and A["lines"].max() > 5, "lines")
    # counting frames and letting every frame in, as was first meant, goes wrong here: the test is not blind
    F = A1.frames(0.7); org = A["origin"]
    q = (np.floor((wall - org) / AIR_CELL) + 0.5) * AIR_CELL + org
    seen = np.zeros(len(wall), int)
    for i in F:
        v = _votes(q, *_look(A1, i), np.array([3.5 / IN]))[:, 0]; seen += (v == 1) | (v == 4)
    ok((seen >= 3).mean() > 0.2, "the wrong cameras should see through the wall when nobody checks", (seen >= 3).mean())

    # ---- the floors on tables with a known answer: 1.0 in a pass, 0.8 in shared by 10 ft blocks, -0.6 steady; and none of it
    def tables(shared, rand, seed):
        r = np.random.default_rng(seed); out = []
        ix, iz = (v.ravel() for v in np.mgrid[0:120, 0:90])
        bl = r.normal(0, shared, (12, 9))[ix // 10, iz // 10]
        for cap in range(2):
            k, P_ = np.tile(np.arange(len(ix)), 3), np.repeat(np.arange(3), len(ix))
            out.append(dict(ix=ix[k], iz=iz[k], surf=0 * k, pas=P_, y=(r.normal(0, rand, len(k)) + (bl[k] - 0.6 if cap else 0)) / IN, ys=r.normal(0, rand, len(k)) / IN))
        return out
    f = floors(ground=tables(0.8, 1.0, 5))["ground"]
    near(f["locked"]["random_in"], 1.0, 0.05, "random"); near(f["captures"]["shared_in"], 0.8, 0.25, "shared"); near(f["captures"]["steady_in"], -0.6, 0.35, "steady")
    f = floors(ground=tables(0.0, 1.0, 6))["ground"]
    ok(f["captures"]["shared_in"] < 0.15 and f["sure_squares"] > 1000, "a shared part found where there is none", f)
    # faces of 60 cells: each pass puts the whole face 1.5 in off, each cell 0.4 in of its own; then the cells alone
    r = np.random.default_rng(7); f_, c_, p_ = (v.ravel() for v in np.mgrid[0:40, 0:60, 0:3])
    for pl in (1.5, 0.0):
        y = (r.normal(0, pl, (40, 3))[f_, p_] + r.normal(0, 0.4, len(f_))) / IN
        g = floors(faces=(dict(face=f_, ia=c_ // 6, iu=c_ % 6, pas=p_, off=y, t=100.0 * p_ + c_ / 4), None))["faces"]["locked"]
        near(g["shape_in"], 0.4, 0.05, "a face's cells' own error"); near(g["place_in"], pl, 0.4 if pl else 0.12, "a whole face's error by one pass")

    # ---- a depth model given a lens 2% long is told and the solve's put in; a store that is not this model's stops the run
    sd, md = os.path.join(d, "locked"), os.path.join(d, "locked-model"); hush = lambda *x, **k: None
    K, C = np.load(os.path.join(sd, "K.npy")), np.load(os.path.join(sd, "c2w.npy"))
    K2 = K.copy(); K2[:, 0, 0] *= 1.02; K2[:, 1, 1] *= 1.02; np.save(os.path.join(sd, "K.npy"), K2)
    ok(np.allclose(Store(sd, md, "locked", say=hush).K, K, rtol=1e-3), "the wrong lens was believed")
    np.save(os.path.join(sd, "c2w.npy"), C + np.pad(rng.normal(0, 0.05, (len(C), 3, 1)), ((0, 0), (0, 1), (3, 0))))
    try:
        Store(sd, md, "locked", say=hush); ok(False, "a store that is not the model's was taken")
    except SystemExit:
        pass
    __import__("shutil").rmtree(d)
    print(f"  {time.time() - t00:.0f} s\ntune_witness: ok", flush=True)


# ------------------------------------------------------------------ the command

def main(a):
    def opt(name, n, many=False):
        got = []
        while name in a:
            i = a.index(name); k = i + 1
            while k < len(a) and not a[k].startswith("--") and (n is None or k - i <= n):
                k += 1
            got.append(a[i + 1:k]); del a[i:k]
        return got if many else (got[0] if got else None)
    if "--selftest" in a:
        return selftest()
    if len(a) < 2 or a[0] not in ("air", "ground", "faces", "trunks", "floors"):
        raise SystemExit(__doc__)
    task, t0 = a.pop(0), time.time()
    straight = "--straight" in a
    a[:] = [x for x in a if x != "--straight"]
    if task == "floors":
        T = {k: opt("--" + k, 2) for k in ("ground", "faces", "trunks")}
        sure = opt("--sure", 1)
        if len(a) != 1:
            raise SystemExit(f"floors: not the words it takes (options go last)\n{__doc__}")
        T = {k: None if v is None else tuple(dict(np.load(p)) for p in v) + (None,) * (2 - len(v)) for k, v in T.items()}
        json.dump(plain(floors(**T)), open(a[0], "w"), indent=1)
        if sure and T["ground"] and T["ground"][1] is not None:
            np.savez_compressed(sure[0], **sure_ground(*T["ground"], say=lambda *x, **k: None))
        return
    fps, rub = float((opt("--fps", 1) or [4])[0]), opt("--erased", None) or []
    known, other = opt("--known", None) or [], opt("--other", 3)
    if len(a) != (4 if task in ("air", "ground") else 5) or (other is not None and len(other) != 3):
        raise SystemExit(f"{task}: not the words it takes (options go last)\n{__doc__}")
    st = Store(a[1], a[2], a[0], erased=rub, fps=fps, straight=straight)
    if task == "air":
        clouds = []
        for p in known:
            P, more = read_ply(p)
            q = more["seen"] >= 20 if "seen" in more else np.ones(len(P), bool)      # a weight of 2: seen well
            print(f"    known things from a cloud: {int(q.sum()):,} of {len(P):,} points seen well", flush=True)
            clouds.append(P[q])
        if other:
            clouds.append(known_from_store(Store(other[1], other[2], other[0], erased=rub, fps=fps, straight=straight)))
        if not clouds:
            print("    NO KNOWN THINGS GIVEN: the capture's own are used. A thing it stopped at on two passes cannot read as empty by the rule, so what it calls empty of them says little; the points 1 ft before them still speak", flush=True)
            clouds.append(known_from_store(st))
        air_grid(st, np.concatenate(clouds), a[3])
    else:
        T = ground_passes(st) if task == "ground" else (face_passes if task == "faces" else trunk_passes)(st, dict(np.load(a[3])))
        np.savez_compressed(a[3] if task == "ground" else a[4], **T)
    print(f"  done in {time.time() - t0:.0f} s", flush=True)


if __name__ == "__main__":
    # run as the module others import, so that what numba keeps compiled beside this file is the same for both
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import tune_witness
    tune_witness.main(sys.argv[1:])
