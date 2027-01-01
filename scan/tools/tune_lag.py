"""
THE LAG OF THE OLD WALKS' PICTURES, UNDONE EXACTLY WHERE IT CAN BE (core session, 2026-12-23; docs/TWIN-TUNING.md I1).

Before 2026-12-13 the depth and label grids kept with a picture came from another camera frame than the picture (4.8
degrees and 9 in apart in the middle; docs/SCAN-PLAN.md 193). A grid keeps only DISTANCES, measured from where the phone
was when the page kept the picture, along the rays of the DEPTH frame, and which way that frame looked was not kept. 193
says such grids cannot be mended. They can, wherever a batch of live points came from the same depth snapshot:

  1. a live point (cloud-*.bin) is, to the millimetre it was rounded to, on the middle ray of a KNOWN cell: of 16 x 28
     over the screen, or, for the wider look once a second, of every other cell each way of 48 x 84. So a batch of points
     (one moment's) is a printed target, and the camera that saw it is solved from it alone (solve_batch);
  2. a grid of the same snapshot then holds the same distances to 3 mm at those points' cells. The share of a batch's
     points that agree so has two separate humps, same snapshot and not: THAT IS THE PROOF, and it needs no twin;
  3. the page's own place is found with it (each point a sphere round it), and the distances turned back into points.

What each number of an old key is, read in the code of the commit before the mend (71a0df8^, scan/public/app.js keyDepth,
keyRaw, keySmooth, keySem): the cells are the screen of the DEPTH snapshot's frame; the number kept is the distance in mm
from f.pose.position, the PAGE frame's place, the same for .depth, .rdepth and .sdepth; .sem is .rdepth's snapshot; each
of the three may be of a newer snapshot than the one before, so no camera is carried from one to another untested.

    python -I scan/tools/tune_lag.py <raw walk dir> <grids dir> <out lag-<walk>.npz> [--mend <new folder>]
    python -I scan/tools/tune_lag.py --selftest

  raw walk dir   the parts as the phone sent them, in the walk's own session frame (never after twin-onref)
  grids dir      where its key-*.rdepth, .sdepth, .depth, .sem are (may be the same folder)
  --mend         also writes the grids once more, put into the PICTURE's frame as scan/lib/keyframe.js does for a walk of
                 today, with the keys' re, dms, dturn. A grid whose camera was not found stays as it was, and is counted.

The npz (load(), grid_points() below read it). A camera "gl" is camera to session, x right, y up, looking along -z, for
the upright screen; "lens" is fx, fy, cx, cy in units of the picture's width and height, so the ray of (u, v) is
((u - cx) / fx, (cy - v) / fy, -1).
  grids    name, kind, ok, gl (n,4,4) the DEPTH frame's camera, lens (n,4), page (n,3) where the distances were measured
           from, share, misfit_mm; how: 0 not found (gl is then the track's pose at the key's moment, a guess), 1 the same
           snapshot as a batch, 2 .sdepth chosen by its likeness to the raw depth (sure: how much better than the next; the
           same batch as its .rdepth's is all but certain, a later one less so),
           3 already in the picture's frame and a batch says so, 4 the same without a batch: by the page's own word (.depth of
           a key with re = 1, and an .rdepth of the same snapshot; .sdepth of a key with sre = 1), or by neighbouring batches' points;
           5 its camera found by its moment alone: the track's pose, tried every 0.02 s, that best lays the grid on the sure points
           round it (by_time; 2027-01-01, docs/TWIN-TUNING.md 6.117); 6 the same asking finds no moment better than the picture's own; batch: the row of the
           batch (-1); filled: every confidence 255, so it was the smoothed depth handed over for raw
  batches  b_t, b_gl, b_lens, b_ok, b_misfit_mm, b_wide, b_tau (s: the track passes nearest this camera at b_t + b_tau).
           Of a batch not ok, camera, b_z and b_uv are nan
  points   b_of (row of the batch), b_xyz, b_z (m along the camera's axis), b_conf, b_label (label + 1), b_flags, b_uv
Counts, degrees, inches and millimetres only are printed.
"""
import glob
import json
import os
import re
import sys
import time

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_v, "1")          # the work is shared out by process below
import numpy as np  # noqa: E402

NX, NY = 72, 128
IN = 39.3701
LIVE, WIDE = 0, 1                           # the two looks: 16 x 28, and every other cell of 48 x 84
GOOD_MM, GOOD90_MM = 0.7, 1.6               # misfits to the cells' rays that the points' rounding can explain (the bar itself: solve_batches)
SAME = 0.35                                 # a share agreeing to 3 mm that says the same snapshot on any walk (the bar itself: solve_grids)
PAGE_M = 0.12                               # the page's place found may stand this far from the track's
NEAR_S = 0.7
SURE = 0.4                                  # the depth's own confidence from which a cell is used to compare


# ---------------------------------------------------------------- small tools

def turn(w):
    """Rotation vector(s) (..., 3), radians -> matrices."""
    w = np.asarray(w, float); a = np.linalg.norm(w, axis=-1)[..., None, None]
    K = np.zeros(w.shape[:-1] + (3, 3))
    K[..., 0, 1], K[..., 0, 2], K[..., 1, 0], K[..., 1, 2], K[..., 2, 0], K[..., 2, 1] = -w[..., 2], w[..., 1], w[..., 2], -w[..., 0], -w[..., 1], w[..., 0]
    small = a < 1e-9; s = np.where(small, 1.0, a)
    return np.eye(3) + np.where(small, 1.0, np.sin(s) / s) * K + np.where(small, 0.5, (1 - np.cos(s)) / s ** 2) * K @ K


def unturn(R):
    """Matrices -> rotation vectors, radians (turns under a half turn)."""
    c = np.clip((np.trace(R, axis1=-2, axis2=-1) - 1) / 2, -1, 1); a = np.arccos(c)
    v = np.stack([R[..., 2, 1] - R[..., 1, 2], R[..., 0, 2] - R[..., 2, 0], R[..., 1, 0] - R[..., 0, 1]], -1)
    return v * (np.where(a < 1e-6, 0.5, a / np.where(a < 1e-6, 1, 2 * np.sin(a))))[..., None]


def degs(Ra, Rb):
    return np.degrees(np.linalg.norm(unturn(np.swapaxes(Ra, -1, -2) @ Rb), axis=-1))


def of_quat(q):
    x, y, z, w = np.moveaxis(np.asarray(q, float) / np.linalg.norm(q, axis=-1, keepdims=True), -1, 0)
    return np.stack([np.stack([1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)], -1),
                     np.stack([2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)], -1),
                     np.stack([2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)], -1)], -2)


def pcts(a, f="%.1f", q=(50, 80, 95)):
    a = np.asarray(a, float); a = a[np.isfinite(a)]
    return " / ".join(f % v for v in np.percentile(a, q)) if len(a) else "none"


def four(R, C):
    M = np.zeros(np.shape(C)[:-1] + (4, 4)); M[..., :3, :3] = R; M[..., :3, 3] = C; M[..., 3, 3] = 1
    return M


def rays(uv, L):
    return np.stack([(uv[..., 0] - L[2]) / L[0], (L[3] - uv[..., 1]) / L[1], -np.ones(uv.shape[:-1])], -1)


CELL_UV = np.stack(np.meshgrid((np.arange(NX) + .5) / NX, (np.arange(NY) + .5) / NY), -1).reshape(-1, 2)


def seen_at(P, R, C, L):
    """Session points in a camera: (u, v) of the picture, z along the axis."""
    q = (P - C) @ R; z = -q[..., 2]; zz = np.where(np.abs(z) < 1e-6, 1e-6, z)
    return np.stack([L[2] + L[0] * q[..., 0] / zz, L[3] - L[1] * q[..., 1] / zz], -1), z


def cell_of(uv, z):
    """The 72 x 128 cell a point falls in, -1 outside the picture or behind."""
    ij = np.floor(uv * [NX, NY]); ok = (z > .1) & (ij >= 0).all(-1) & (ij[..., 0] < NX) & (ij[..., 1] < NY)
    ij = np.where(ok[..., None], ij, 0).astype(int)
    return np.where(ok, ij[..., 1] * NX + ij[..., 0], -1)


# ---------------------------------------------------------------- the walk's parts

class Track:
    """The phone's path as the page kept it, five poses a second, and between them."""

    def __init__(self, t, C, R):
        o = np.argsort(t, kind="stable"); t, C, R = t[o], C[o], R[o]
        k = np.r_[True, np.diff(t) > 1e-6]
        self.t, self.C, self.R = t[k], C[k], R[k]

    def at(self, t):
        t = np.atleast_1d(np.asarray(t, float)); i = np.clip(np.searchsorted(self.t, t), 1, len(self.t) - 1)
        f = np.clip((t - self.t[i - 1]) / (self.t[i] - self.t[i - 1]), -.5, 1.5)
        return self.R[i - 1] @ turn(f[:, None] * unturn(np.swapaxes(self.R[i - 1], -1, -2) @ self.R[i])), self.C[i - 1] * (1 - f)[:, None] + self.C[i] * f[:, None]

    def gap(self, t):
        """Seconds from t to the nearest pose."""
        i = np.clip(np.searchsorted(self.t, t), 1, len(self.t) - 1)
        return np.minimum(np.abs(t - self.t[i - 1]), np.abs(self.t[i] - t))

    def with_(self, t, C, R):
        """The same path with solved cameras put in it, so the turn between two poses is known better."""
        return Track(np.r_[self.t, t], np.r_[self.C, C], np.r_[self.R, R])


def _parts(d, stem, ext):
    return sorted(p for p in glob.glob(os.path.join(d, f"{stem}-*.{ext}")) if re.fullmatch(rf"{stem}-\d+\.{ext}", os.path.basename(p)))


def read_track(d):
    a = [np.fromfile(p, "<f4") for p in _parts(d, "track", "bin")]
    a = np.concatenate([x[:len(x) // 10 * 10].reshape(-1, 10) for x in a]).astype(float) if a else np.zeros((0, 10))
    a = a[(a[:, 9] < 2) & np.isfinite(a).all(1)]
    return Track(a[:, 0], np.round(a[:, 2:5], 3), of_quat(a[:, 5:9])) if len(a) > 1 else None


def read_points(d):
    """Every live and weak point: t, xyz, label + 1, depth confidence, flags. Google's street shapes (flag 2) left out."""
    out = []
    for stem, lab, weak in (("cloud", "labels", 0), ("weak", "weaklabels", 4)):
        for p in _parts(d, stem, "bin"):
            a = np.fromfile(p, "<f4"); a = a[:len(a) // 6 * 6].reshape(-1, 6)
            q = p.replace(f"{stem}-", f"{lab}-"); L = np.zeros((len(a), 4), np.uint8)
            if os.path.exists(q):
                u = np.fromfile(q, "u1")
                if len(u) == 4 * len(a):
                    L = u.reshape(-1, 4).copy()
            L[:, 3] |= weak
            out.append((a, L))
    if not out:
        return None
    a = np.concatenate([o[0] for o in out]); L = np.concatenate([o[1] for o in out])
    k = np.isfinite(a[:, :5]).all(1) & (L[:, 3] & 2 == 0); a, L = a[k], L[k]
    o = np.argsort(a[:, 0], kind="stable"); a, L = a[o], L[o]
    return dict(t=a[:, 0].astype(float), xyz=np.round(a[:, 2:5].astype(float), 3), label=L[:, 0], conf=L[:, 2], flags=L[:, 3])


def read_keys(d):
    ks = []
    for p in _parts(d, "keys", "json"):
        ks += json.load(open(p))
    good = []
    for k in ks:
        try:
            V, P = (np.array(k[n], float).reshape(4, 4).T for n in ("view", "proj"))
        except Exception:
            continue
        if not (np.isfinite(V).all() and np.isfinite(P).all()):
            continue
        k["_V"], k["_P"] = V, P
        R = V[:3, :3].T; k["_R"], k["_C"] = R, -R @ V[:3, 3]        # the app's `view` takes the session to the camera
        k["_L"] = np.array([P[0, 0] / 2, P[1, 1] / 2, (1 - P[0, 2]) / 2, (1 + P[1, 2]) / 2])
        good.append(k)
    return sorted(good, key=lambda k: k["name"]), len(ks) - len(good)


def read_grid(p):
    """A kept grid: metres (0 none) and confidence 0..1 (nan where the file has none), or None."""
    if os.path.exists(os.path.join(os.path.dirname(p), "grids-mended.json")):
        raise RuntimeError("these grids were put right already (a study pack kept since the walks are laid together); the page's own are wanted")
    try:
        a = np.fromfile(p, "<u2")
    except OSError:
        return None
    n = NX * NY
    if len(a) not in (2 + n, 2 + 2 * n) or a[0] != NX or a[1] != NY:
        return None
    return a[2:2 + n] / 1000., (a[2 + n:] / 255. if len(a) > 2 + n else np.full(n, np.nan))


# ---------------------------------------------------------------- 1. a batch's own camera

LATTICE = {LIVE: [(1 / 16, .5 / 16, 16, 1 / 28, .5 / 28, 28)],
           WIDE: [(1 / 24, (i + .5) / 48, 24, 1 / 42, (j + .5) / 84, 42) for j in (0, 1) for i in (0, 1)]}


def to_cells(P, R, C, L, lat, cells, rounds=10, free=0.):
    """The camera that puts each point on its cell's middle ray: Gauss-Newton on the points' misses in mm (they were
    rounded to one), each point's nearest cell taken again as the camera settles. free > 0: the lens' length may move by
    that share. -> R, C, L, miss mm (n,), cells (n, 2), the normal matrix (1/mm^2; turn, place)"""
    pu, u0, nu, pv, v0, nv = lat; f = 1.
    for it in range(rounds + 1):
        q = (P - C) @ R; z = -q[:, 2]
        rx, ry = (u0 + pu * cells[:, 0] - L[2]) / (L[0] * f), (L[3] - v0 - pv * cells[:, 1]) / (L[1] * f)
        ex, ey = 1000 * (q[:, 0] - z * rx), 1000 * (q[:, 1] - z * ry)
        m = np.hypot(ex, ey)
        if it == rounds:
            break
        w = 1 / (1 + (m / (3 * max(.4, np.median(m)))) ** 2) ** 2
        D = np.zeros((len(P), 7, 3))
        D[:, 0, 1], D[:, 0, 2] = q[:, 2], -q[:, 1]                  # the points turn against the camera: q x e
        D[:, 1, 0], D[:, 1, 2] = -q[:, 2], q[:, 0]
        D[:, 2, 0], D[:, 2, 1] = q[:, 1], -q[:, 0]
        D[:, 3:6] = -R                                             # and slide against it
        Jx = 1000 * (D[:, :, 0] + rx[:, None] * D[:, :, 2]); Jy = 1000 * (D[:, :, 1] + ry[:, None] * D[:, :, 2])
        Jx[:, 6], Jy[:, 6] = 1000 * z * rx, 1000 * z * ry
        k = 7 if free else 6
        A = (Jx[:, :k] * w[:, None]).T @ Jx[:, :k] + (Jy[:, :k] * w[:, None]).T @ Jy[:, :k]
        g = -(Jx[:, :k] * w[:, None]).T @ ex - (Jy[:, :k] * w[:, None]).T @ ey
        if free:
            A[6, 6] += (.3 / free) ** 2; g[6] -= (.3 / free) ** 2 * np.log(f)
        s = np.linalg.solve(A + 1e-9 * np.trace(A) * np.eye(k), g)
        R = R @ turn(s[:3]); C = C + s[3:6]
        if free:
            f *= np.exp(np.clip(s[6], -.01, .01))
        if it >= 1:                                                # the first step only settles on the cells it was given
            uv, zz = seen_at(P, R, C, [L[0] * f, L[1] * f, L[2], L[3]])
            new = np.clip(np.round((uv - [u0, v0]) / [pu, pv]), 0, [nu - 1, nv - 1])
            if (zz < .1).any() or not np.isfinite(new).all():
                return None
            if np.linalg.norm(s[:3]) < 1e-7 and np.linalg.norm(s[3:6]) < 1e-6 and (new == cells).all():
                rounds = it + 1
            cells = new
    # R was moved after the last normal matrix by next to nothing
    return R, C, np.array([L[0] * f, L[1] * f, L[2], L[3]]), m, cells, A[:6, :6]


def in_order(cells, lat, wide, strong):
    """The share of points kept in the order the page went over the cells, each cell once: a camera that is wrong breaks it."""
    pu, _, nu, pv, _, nv = lat
    k = cells[:, 1] * nu + cells[:, 0] if wide else cells[:, 0] * nv + cells[:, 1]
    d = np.concatenate([np.diff(k[strong]), np.diff(k[~strong])])
    return 1. if not len(d) else float((d > 0).mean())


TAUS = np.arange(-.42, .10, .03)


def solve_batch(P, t, strong, tr, L, kinds=(LIVE, WIDE), free=0., bar=(GOOD_MM, GOOD90_MM), deep=False):
    """One batch's camera. -> dict or None (nothing fits); "ok" when its points sit on their cells' rays to the bar (median,
    90%, mm), in the page's order, near the phone's path, and no other camera serves as well ("rival" when one came near)."""
    taus = np.arange(-.42, .10, .015) if deep else TAUS
    Rt, Ct = tr.at(t + taus)
    q = np.einsum("nti,tij->tnj", P[:, None] - Ct[None], Rt); z = -q[..., 2]; fit = (z > .1).all(1)
    if not fit.any():
        return None
    z = np.where(z > .1, z, 1.); u, v = L[2] + L[0] * q[..., 0] / z, L[3] - L[1] * q[..., 1] / z
    # few points scatter more about the walk's usual misfit
    b50, b90 = (x * (1 + 1.2 / np.sqrt(len(P))) for x in bar)

    def judged(o, kind, li, lat):
        if o is None:
            return None
        R, C, Lb, m, cells, A = o; off = degs(Rt, R) / 1.5 + np.linalg.norm(Ct - C, axis=1) / .05; j = int(np.argmin(off)); md, p9 = float(np.median(m)), float(np.percentile(m, 90))
        r = dict(R=R, C=C, L=Lb, mm=md, mm90=p9, kind=kind, cells=cells, lat=lat, li=li, A=A, tau=taus[j], off=off[j], off_deg=float(degs(Rt[j], R)), off_m=float(np.linalg.norm(Ct[j] - C)), rival=False)
        r["ok"] = bool(md < b50 and p9 < b90 and in_order(cells, lat, kind == WIDE, strong) > .97 and r["off_deg"] < 4 and r["off_m"] < .15)
        return r
    # THE PHASE: whatever small turn is left between the path's pose and the camera moves all points alike over the cells,
    # so how alike they sit in their cells tells a good moment, and where they sit tells the turn that is left
    tries = []
    for kind in kinds:
        pu, u0, _, pv, v0, _ = LATTICE[kind][0]; a, b = np.exp(2j * np.pi * (u - u0) / pu).mean(1), np.exp(2j * np.pi * (v - v0) / pv).mean(1); s = np.where(fit, np.abs(a) + np.abs(b), 0)
        tries += [(-s[i], kind, i, np.angle(a[i]) / (2 * np.pi), np.angle(b[i]) / (2 * np.pi)) for i in np.argsort(-s)[:(8 if deep else 4)]]
    best = r = None
    for sc, kind, i, au, av in sorted(tries, key=lambda x: x[0]):
        opts = []                                                  # which quarter, and how many cells over: the smallest turn first
        for li, (pu, u0, nu, pv, v0, nv) in enumerate(LATTICE[kind]):
            hu, hv = au - (li & 1) / 2, av - (li >> 1) / 2
            opts += [(np.hypot((hu - np.round(hu) + a) * pu / L[0], (hv - np.round(hv) + b) * pv / L[1]), li, hu - np.round(hu) + a, hv - np.round(hv) + b) for a in (-1, 0, 1) for b in (-1, 0, 1)]
        for far, li, du, dv in sorted(opts)[:(14 if deep else 5)]:
            if far > np.radians(3.6 if deep else 2.6):
                break
            lat = LATTICE[kind][li]; pu, u0, nu, pv, v0, nv = lat; c = np.round(np.stack([u[i] - u0, v[i] - v0], 1) / [pu, pv] - [du, dv])
            if ((c < 0) | (c > [nu - 1, nv - 1])).mean() > .1:
                continue
            o = judged(to_cells(P, Rt[i], Ct[i], L, lat, np.clip(c, 0, [nu - 1, nv - 1]), free=free), kind, li, lat)
            if o and (best is None or o["mm"] < best["mm"]):
                best = o
            if o and o["ok"]:
                r = o; break
        if r:
            break
    if not r:
        return best
    # COULD THE SAME POINTS SIT A CELL OVER? The wider look's quarters are half a cell of its own apart, and few points in a
    # small part of the picture fit both ways. The better fit is taken when clearly better, else the one clearly nearer the
    # phone's path, else neither
    if kind == WIDE or len(P) < 60 or np.ptp(r["cells"][:, 1]) * r["lat"][3] < .35:
        st = 1 + (kind == WIDE); first = r; others = []
        for a in range(-st, st + 1):
            for b in range(-st, st + 1):
                i, j = (first["li"] & 1) + a, (first["li"] >> 1) + b
                li, sh = ((i & 1) + 2 * (j & 1), [i >> 1, j >> 1]) if kind == WIDE else (0, [a, b])
                lat = LATTICE[kind][li]; c = first["cells"] + sh
                if not (a or b) or ((c < 0) | (c > [lat[2] - 1, lat[5] - 1])).mean() > .1:
                    continue
                o = judged(to_cells(P, first["R"], first["C"], L, lat, np.clip(c, 0, [lat[2] - 1, lat[5] - 1]), rounds=6, free=free), kind, li, lat)
                if o and o["mm"] < 1.6 * b50 and degs(o["R"], first["R"]) > .05:
                    others.append(o)
        if others:
            al = sorted([first] + others, key=lambda o: o["mm"] + .3 * o["mm90"]); r = al[0]; q = lambda o: o["mm"] + .3 * o["mm90"]
            close = [o for o in al[1:] if q(o) < 1.25 * q(r)]
            if close:
                al = sorted([r] + close, key=lambda o: o["off"]); r = al[0]; r["ok"] = r["ok"] and al[1]["off"] > 2 * r["off"] and r["off"] < .8
            r["rival"] = bool(close)
    return r


_G = {}


def _work(i):
    G = _G; a, b = G["at"][i], G["at"][i + 1]
    try:
        return i, solve_batch(G["xyz"][a:b], G["t"][i], G["strong"][a:b], G["track"], G["lens"][i], kinds=G["kinds"][i], free=G["free"], bar=G["bar"], deep=G["deep"])
    except np.linalg.LinAlgError:
        return i, None


def _all(idx, note, workers):
    """The batches solved side by side; says how far it is every half minute."""
    out = {}; t0 = last = time.time()
    import multiprocessing as mp
    if workers > 1 and len(idx) > 60:
        pool = mp.get_context("fork").Pool(workers); it = pool.imap_unordered(_work, idx, chunksize=16)
    else:
        pool, it = None, map(_work, idx)
    for i, r in it:
        out[i] = r
        if time.time() - last > 30:
            last = time.time(); print(f"    {note}: {len(out):,} of {len(idx):,}, {last - t0:.0f} s", flush=True)
    if pool:
        pool.close(); pool.join()
    return out


def one_lens(sol, xyz, at, L0, rounds=4):
    """One lens for all the solved batches together (its length each way and its middle, as shares of L0), each batch's own
    camera freed with it. -> lens changes (dln fx, dln fy, dcx, dcy), and each batch's own ln length with its sureness."""
    d = np.zeros(4); keep = {i: dict(R=r["R"], C=r["C"], cells=r["cells"], lat=r["lat"]) for i, r in sol.items()}
    for it in range(rounds):
        S, h, own = np.zeros((4, 4)), np.zeros(4), []
        for i, r in keep.items():
            P = xyz[at[i]:at[i + 1]]; L = L0[i]; L = np.array([L[0] * np.exp(d[0]), L[1] * np.exp(d[1]), L[2] + d[2], L[3] + d[3]])
            o = to_cells(P, r["R"], r["C"], L, r["lat"], r["cells"], rounds=5)
            if o is None:
                continue
            r["R"], r["C"], _, m, r["cells"], _ = o; pu, u0, nu, pv, v0, nv = r["lat"]
            q = (P - r["C"]) @ r["R"]; z = -q[:, 2]; rx, ry = (u0 + pu * r["cells"][:, 0] - L[2]) / L[0], (L[3] - v0 - pv * r["cells"][:, 1]) / L[1]
            e = 1000 * np.r_[q[:, 0] - z * rx, q[:, 1] - z * ry]; w = np.tile(1 / (1 + (m / (3 * max(.4, np.median(m)))) ** 2) ** 2, 2); O = np.zeros(len(P))
            c = [np.cross(q, np.eye(3)[a]) for a in range(3)] + [np.tile(-r["R"][a], (len(P), 1)) for a in range(3)]
            J = 1000 * np.stack([np.r_[x[:, 0] + rx * x[:, 2], x[:, 1] + ry * x[:, 2]] for x in c], 1)
            K = 1000 * np.stack([np.r_[z * rx, O], np.r_[O, z * ry], np.r_[z / L[0], O], np.r_[O, -z / L[1]]], 1)
            A = np.linalg.inv((J * w[:, None]).T @ J + 1e-9 * np.eye(6)); JK = (J * w[:, None]).T @ K; Je = (J * w[:, None]).T @ e
            Sb = (K * w[:, None]).T @ K - JK.T @ A @ JK; hb = -(K * w[:, None]).T @ e + JK.T @ A @ Je
            S += Sb; h += hb
            one = np.array([1., 1., 0, 0]); v = one @ Sb @ one; own.append((i, one @ hb / v, .3 / np.sqrt(v)))
        s = np.linalg.solve(S + 1e-9 * np.trace(S) * np.eye(4), h); d += s
        if np.abs(s).max() < 1e-6:
            break
    return d, np.array(own)


def solve_batches(raw, workers=4, said=print):
    """Every batch of live points and its camera. -> dict(track, keys, t, at, pts, sol {batch: ...}, good (the batches solved), lens) or a reason (str)."""
    meta = {}
    try:
        meta = json.load(open(os.path.join(raw, "meta.json")))
    except Exception:
        pass
    keys, bad = read_keys(raw); tr = read_track(raw); pts = read_points(raw)
    if not str(meta.get("engine") or "native").startswith("native"):
        return "a walk of the web page, not of the app: its points were not taken this way and its pictures have no such grids"
    if tr is None or pts is None or not keys:
        return "no track, no points or no pictures"
    t, first = np.unique(pts["t"], return_index=True); at = np.r_[first, len(pts["t"])]; n = np.diff(at)
    weak = pts["flags"] & 4 > 0; has_weak = np.add.reduceat(weak, first) > 0
    # which look a batch is: weak points are the wider look's only, and it follows a live look within a moment
    kinds = []
    for i in range(len(t)):
        w = has_weak[i] or n[i] > 448
        kinds.append((WIDE,) if w else (WIDE, LIVE) if i and t[i] - t[i - 1] < .12 else (LIVE, WIDE))
    kt = np.array([k["t"] for k in keys]); KL = np.array([k["_L"] for k in keys]); o = np.argsort(kt); kt, KL = kt[o], KL[o]
    lens = np.stack([np.interp(t, kt, KL[:, a]) for a in range(4)], 1)      # the picture's own lens moves a little with its focus
    go = np.flatnonzero((n >= 10) & (tr.gap(t) < 1.0))
    said(f"  live points: {len(pts['t']):,} in {len(t):,} batches, {len(go):,} with 10 or more and a pose near ({pcts(n[go], '%.0f')} points; 50/80/95%); {has_weak.sum():,} wider looks; pictures {len(keys):,}" + (f" and {bad} with no pose" if bad else "")
         + f"; the lens' length by the pictures {np.median(KL[:, 0]):.4f} of the width, moves by {100 * np.ptp(np.percentile(KL[:, 0], [2.5, 97.5])) / np.median(KL[:, 0]):.2f}% over the walk")
    if len(go) < 5:
        return "too few batches of points"
    _G.update(xyz=pts["xyz"], t=t, at=at, strong=~weak, track=tr, lens=lens, kinds=kinds, free=0., bar=(8 * GOOD_MM, 8 * GOOD90_MM), deep=False)
    # THE LENS FIRST, on the fullest batches spread over the walk: half a per cent of its length blurs every misfit
    best = go[np.argsort(-n[go])][:max(200, len(go) // 4)]; best = np.sort(best); best = best[np.linspace(0, len(best) - 1, min(200, len(best))).astype(int)]
    full = {i: r for i, r in _all(best, "the lens", workers).items() if r and r["ok"]}; own_sd = 0.
    if len(full) >= 12:
        d, own = one_lens(full, pts["xyz"], at, lens)
        lens = np.stack([lens[:, 0] * np.exp(d[0]), lens[:, 1] * np.exp(d[1]), lens[:, 2] + d[2], lens[:, 3] + d[3]], 1); _G["lens"] = lens
        own_sd = np.sqrt(max(0., (1.4826 * np.median(np.abs(own[:, 1] - np.median(own[:, 1])))) ** 2 - np.median(own[:, 2]) ** 2))
        said(f"  the depth's lens against the pictures', by {len(full)} full batches: length {100 * d[0]:+.2f}% across, {100 * d[1]:+.2f}% down; middle {100 * d[2]:+.2f}, {100 * d[3]:+.2f}% of the picture; a batch's own length varies by {100 * own_sd:.3f}% beyond its error")
        if own_sd > 2e-4:
            _G["free"] = float(own_sd)                               # it does move: each batch may have its own, held to about that
    else:
        said(f"  THE DEPTH'S LENS COULD NOT BE CHECKED: only {len(full)} full batches settled; the pictures' own is used")
    # THE BAR is the walk's own usual misfit, a third over it: rounding to a mm explains 0.4 in the middle, 0.6 on 90%
    again = {i: r for i, r in _all(best, "the usual misfit", workers).items() if r and r["ok"]}
    use = [(np.median([r[n] for r in again.values()]) if len(again) >= 5 else g / 1.4) for n, g in (("mm", GOOD_MM), ("mm90", GOOD90_MM))]
    _G["bar"] = (float(np.clip(1.35 * use[0], .55, 4)), float(np.clip(1.5 * use[1], .95, 9)))
    said(f"  the usual misfit of a full batch: {use[0]:.2f} mm in the middle, {use[1]:.2f} on 90% (the points' rounding explains 0.4 and 0.6)" + ("" if use[0] < GOOD_MM else ". MORE THAN ROUNDING EXPLAINS: something of how these points were made is not understood; the bar is set by the walk's own"))
    sol = _all(go, "batches' cameras", workers)
    good = [i for i in go if sol[i] and sol[i]["ok"]]; first_n = len(good)
    # AGAIN, those not found, from a path with the solved cameras put in it
    if len(good) > 5:
        _G["track"] = tr.with_(t[good] + [sol[i]["tau"] for i in good], np.array([sol[i]["C"] for i in good]), np.array([sol[i]["R"] for i in good])); _G["deep"] = True
        left = [i for i in go if not (sol[i] and sol[i]["ok"])]
        for i, r in _all(left, "those left", workers).items():
            if r and (r["ok"] or not sol[i]):
                sol[i] = r
    good = [i for i in go if sol[i] and sol[i]["ok"]]
    mm = [sol[i]["mm"] for i in good]; all_mm = [sol[i]["mm"] for i in go if sol[i]]
    said(f"  BATCHES SOLVED: {len(good):,} of {len(go):,} ({100 * len(good) / len(go):.0f}%; {first_n:,} at the first go); their points {pcts(mm, '%.2f')} mm from their cells' rays (50/80/95%; all batches {pcts(all_mm, '%.2f')}); "
         f"could sit a cell over: {sum(bool(sol[i] and sol[i].get('rival')) for i in go):,}; from the track's own pose {pcts([sol[i]['off_deg'] for i in good], '%.2f')} deg, {pcts([IN * sol[i]['off_m'] for i in good])} in")
    # HOW SURE A CAMERA IS by its own points (rounded to a mm: 0.29 mm an axis)
    cov = [np.linalg.inv(sol[i]["A"] + 1e-12 * np.eye(6)) * .29 ** 2 for i in good]
    if good:
        said(f"  a batch's camera by its own points: {pcts([np.degrees(np.sqrt(np.trace(c[:3, :3]))) for c in cov], '%.3f')} deg, {pcts([1000 * np.sqrt(np.trace(c[3:, 3:])) for c in cov], '%.1f')} mm")
    return dict(track=tr, keys=keys, t=t, at=at, n=n, pts=pts, sol=sol, good=good, lens=lens, workers=workers)


# ---------------------------------------------------------------- 2. a grid's snapshot, and the page's place

def page_place(P, d, z, c0, rounds=14):
    """Where a set of distances d to the points P was measured from: spheres, from c0. -> c, each point's miss (m)."""
    c = c0.copy(); wz = 1 / np.maximum(z, .5)
    for _ in range(rounds):
        v = c - P; r = np.linalg.norm(v, axis=1); e = (r - d) * wz; s = max(.0008, np.median(np.abs(e))); w = wz / (1 + (e / (2 * s)) ** 2)
        st = np.linalg.lstsq((v / r[:, None]) * w[:, None], -(r - d) * w, rcond=None)[0]; c = c + st
        if np.linalg.norm(st) < 1e-5:
            break
    return c, np.linalg.norm(c - P, axis=1) - d


def z_of(gl, lens, page, dist, uv=CELL_UV):
    """The kept distances back as depths along the camera's axis (nan where none): |C + z R ray - page| = distance."""
    r = rays(uv, lens) @ gl[:3, :3].T; D = gl[:3, 3] - page
    a, b, g = (r * r).sum(1), r @ D, D @ D - dist ** 2; q = b * b - a * g
    return np.where((dist > 0) & (q > 0), (-b + np.sqrt(np.maximum(q, 0))) / a, np.nan)


def off_by(gl, lens, page, dist, Pw):
    """How far a grid read this way is from known session points, |ln(depth / depth)| in the middle, and how many told."""
    uv, z = seen_at(Pw, gl[:3, :3], gl[:3, 3], lens); k = cell_of(uv, z); m = k >= 0
    if m.sum() < 15:
        return np.nan, 0
    zg = z_of(gl, lens, page, dist)[k[m]]; ok = zg > .05; e = np.abs(np.log(zg[ok] / z[m][ok]))
    return (float(np.median(e)), len(e)) if len(e) >= 15 else (np.nan, len(e))


def solve_grids(B, grids, said=print):
    """Each kept grid's own camera. -> rows (list of dicts), and what was found on the way (dict of lists)."""
    t, at, pts, sol, tr = B["t"], B["at"], B["pts"], B["sol"], B["track"]; good = np.array(B["good"], int); gt = t[good] if len(good) else np.zeros(0)
    if len(good):
        R_, C_ = np.array([sol[i]["R"] for i in good]), np.array([sol[i]["C"] for i in good]); gl_, td = four(R_, C_), gt + np.array([sol[i]["tau"] for i in good])
    pre = {}

    def known(i):
        """A batch's points by the 72 x 128 cell they fall in, the point the grid would hold there."""
        if i not in pre:
            r = sol[i]; P = pts["xyz"][at[i]:at[i + 1]]; pu, u0, _, pv, v0, _ = r["lat"]
            uv = np.stack([u0 + pu * r["cells"][:, 0], v0 + pv * r["cells"][:, 1]], 1); z = -((P - r["C"]) @ r["R"])[:, 2]
            k = cell_of(uv, z); pre[i] = (k, z, r["C"] + (rays(CELL_UV[k], r["L"]) * z[:, None]) @ r["R"].T)
        return pre[i]

    def around(tk, but=None):
        """The sure points of the batches near a moment, without those of one camera's own snapshot."""
        j = np.flatnonzero(np.abs(gt - tk) < NEAR_S)
        if but is not None:
            j = [a for a in j if np.linalg.norm(C_[a] - but[:3, 3]) > .012 or degs(R_[a], but[:3, :3]) > .15]
        P = [pts["xyz"][at[i]:at[i + 1]][(pts["conf"][at[i]:at[i + 1]] >= 255 * SURE) | (pts["conf"][at[i]:at[i + 1]] == 0)] for i in good[j]]
        return np.concatenate(P) if len(P) else np.zeros((0, 3))
    apart = lambda a, b: np.linalg.norm(C_[a] - C_[b]) > .012 or degs(R_[a], R_[b]) > .15      # not one snapshot's camera

    apart_ = lambda g, h: np.linalg.norm(g[:3, 3] - h[:3, 3]) > .03 or degs(g[:3, :3], h[:3, :3]) > .5

    def likeliest(d, page, Pw, cand):
        """Which of the batches' cameras makes a grid most like the session points Pw. -> (unlikeness, batch, the next best's) or None"""
        q = [(off_by(gl_[a], sol[good[a]]["L"], page, d, Pw)[0], a) for a in cand]; q = [x for x in q if np.isfinite(x[0])]
        if not q:
            return None
        e, a = min(q); e = max(e, 1e-3); return e, a, min([x for x, b in q if apart(a, b)], default=9 * e)

    def by_time(tk, page, d, Pw):
        """The moment of the track from which a grid, its distances measured from page, lies best on sure points: coarse, then fine.
        -> (unlikeness, camera, lens) or None. A flat lawn alone tells no turn: then many moments are alike, and any of them does"""
        best = None
        for s in (np.arange(tk - .35, tk + 1.25, .06), None):
            if s is None:
                if best is None:
                    break
                s = best[3] + np.arange(-.05, .051, .02)
            for a, q, c in zip(s, *tr.at(s)):
                g = four(q, c); L = np.array([np.interp(a, t, B["lens"][:, b]) for b in range(4)]); e = off_by(g, L, page, d, Pw)[0]
                if np.isfinite(e) and (best is None or e < best[0]):
                    best = e, g, L, a
        return best

    def ask_time(row, raw_row):
        """The moment a grid without a camera lies best from, and how the picture's own frame does beside it: put on the row"""
        k = B["keys"][row["key"]]; kind, tk = row["kind"], k["t"]; stem = os.path.join(grids, k["name"].rsplit(".", 1)[0]); d, conf = read_grid(f"{stem}.{kind}"); Pw = [around(tk)]; use = np.where(conf >= SURE, d, 0) if kind == "rdepth" else d
        if kind == "sdepth" and raw_row is not None and raw_row["ok"]:
            Pr, _, cr, _ = grid_points(raw_row, f"{stem}.rdepth"); Pw.append(Pr[cr >= SURE])
        Pw = np.concatenate(Pw); page = raw_row["page"] if raw_row is not None and raw_row["how"] == 1 else tr.at(tk)[1][0]; q = by_time(tk, page, use, Pw) if len(Pw) >= 15 else None; row["why"] = "no sure points round it" if len(Pw) < 15 else "no moment seen over them"
        if q:
            own = off_by(four(k["_R"], k["_C"]), k["_L"], k["_C"], use, Pw)[0] if k.get("re") is not None else np.nan; row.update(how=5, when=q[3] - tk, like=q[0], mine=own, at5=(q[1].copy(), q[2], page.copy()))

    # TODAY'S PAGE (a key with "re") writes each grid in the picture's frame when it still holds the frame the depth came
    # from, and says how it went with the FIRST grid only, .depth (app.js inPicture). So a .depth is what its key says, and so
    # is an .rdepth that holds the same millimetres (the same snapshot). Of a NEWER snapshot, .rdepth and .sdepth may well be
    # the old way behind the key's back: the page was busy when it was taken, and the app hands a busy page no frames
    def alike(d, d0):
        m = (d > 0) & (d0 > 0) if d0 is not None else np.zeros(1, bool)
        return m.sum() >= 50 and (np.abs(d[m] - d0[m]) < .0015).mean() > .6
    # FIRST, every grid of the camera's own depth against every batch near it in time: which share of the points agrees to 3 mm
    rows, tried, null = [], [], {1: [], 3: []}
    S = {k: [] for k in ("share", "turn", "step", "page", "was", "now", "guess", "twice_deg", "twice_mm", "exact", "try", "when")}; last = time.time()
    for ki, k in enumerate(B["keys"]):
        if time.time() - last > 30:
            last = time.time(); print(f"    pictures: {ki:,} of {len(B['keys']):,}", flush=True)
        tk = k["t"]; Rk, Ck = (x[0] for x in tr.at(tk)); cand = np.flatnonzero(np.abs(gt - tk) < NEAR_S); re_ = k.get("re"); D0 = read_grid(os.path.join(grids, k["name"].rsplit(".", 1)[0] + ".depth")) if re_ == 1 else None
        for kind in ("rdepth", "depth", "sdepth"):
            G = read_grid(os.path.join(grids, k["name"].rsplit(".", 1)[0] + "." + kind))
            if G is None:
                continue
            d, conf = G; found = []; told = k.get("sre") == 1 if kind == "sdepth" else re_ == 1 and (kind == "depth" or alike(d, D0[0] if D0 else None))
            for a in cand if kind != "sdepth" else ():
                c, z, P = known(good[a]); m = d[c] > 0
                if m.sum() >= 8 and not told:
                    # the old way: cells of the depth frame, distances from the page's place
                    c1, e = page_place(P[m], d[c][m], z[m], Ck); ok = np.abs(e) < .003
                    found.append((float(ok.mean()), 1, a, c1, 1000 * float(np.median(np.abs(e[ok]))) if ok.any() else np.nan, int(ok.sum())))
                if re_ == 1 or (re_ == 0 and kind != "depth"):
                    # today's way: a point put in the picture's cell it is seen in, its distance from the picture's camera
                    uv, zp = seen_at(P, k["_R"], k["_C"], k["_L"]); cp = cell_of(uv, zp); m = cp >= 0; m[m] = d[cp[m]] > 0
                    if m.sum() >= 8:
                        e = np.linalg.norm(P[m] - k["_C"], axis=1) - d[cp[m]]; ok = np.abs(e) < .003
                        found.append((float(ok.mean()), 3, a, k["_C"], 1000 * float(np.median(np.abs(e[ok]))) if ok.any() else np.nan, int(ok.sum())))
            far = [f for f in found if np.linalg.norm(f[3] - Ck) >= PAGE_M and f[1] == 1]        # no place of the page's own fits: another snapshot's
            found = sorted([f for f in found if not any(f is x for x in far)], key=lambda x: -x[0])
            second = max([f[0] for f in found[1:] + far if f[1] == found[0][1] and apart(f[2], found[0][2])], default=np.nan) if found else np.nan
            if np.isfinite(second):
                null[found[0][1]].append(second)
            rows.append(dict(name=k["name"], kind=kind, ok=False, gl=four(Rk, Ck), lens=np.array([np.interp(tk, t, B["lens"][:, a]) for a in range(4)]), page=Ck.copy(), share=found[0][0] if found else np.nan, misfit_mm=np.nan, how=0, sure=0., batch=-1,
                             filled=bool(kind == "rdepth" and (d > 0).any() and (conf[d > 0] >= .999).all()), key=ki, told=told))
            tried.append((found, second)); S["share"] += [found[0][0]] if found else []
    # WHAT SHARE SAYS THE SAME SNAPSHOT: well over what batches of OTHER snapshots reach (each grid's next best is one such),
    # for how many cells hold the very same depth pixel turns on the size of the phone's depth picture, which is not kept
    S["bar"] = {w: float(min(SAME, max(.05, 1.3 * np.percentile(v, 99)))) if len(v) >= 10 else SAME for w, v in null.items()}; S["null"] = null
    raw_row = None
    for row, (found, second) in zip(rows, tried):
        k = B["keys"][row["key"]]; kind, tk = row["kind"], k["t"]; stem = os.path.join(grids, k["name"].rsplit(".", 1)[0]); pic = four(k["_R"], k["_C"]); Rk, Ck = (x[0] for x in tr.at(tk))
        if kind == "rdepth":
            raw_row = row
        elif raw_row is not None and raw_row["key"] != row["key"]:
            raw_row = None
        if found:
            sh, how, a, c1, mm, n = found[0]; i = good[a]; row["sure"] = sh / max(.02, second if np.isfinite(second) else np.median(null[how] or [.02]))
            if sh > S["bar"][how] and n >= 8 and row["sure"] > 1.6:
                row.update(ok=True, how=how, page=np.array(c1), misfit_mm=mm, batch=int(i))
                row.update(gl=gl_[a].copy(), lens=sol[i]["L"].copy()) if how == 1 else row.update(gl=pic.copy(), lens=k["_L"].copy())
                j = int(np.argmin(np.abs(tr.t - tk)))
                if how == 1 and abs(tr.t[j] - tk) < 6e-4:
                    S["exact"].append(1000 * np.linalg.norm(c1 - tr.C[j]))              # the page kept its place at that very moment
                for f in found[1:]:                                                   # a second batch of the same snapshot (the wider look): solved apart
                    if f[1] == how and f[0] > S["bar"][how] and not apart(f[2], a):
                        S["twice_deg"].append(degs(R_[f[2]], R_[a])); S["twice_mm"].append(1000 * np.linalg.norm(C_[f[2]] - C_[a])); break
        d, conf = read_grid(f"{stem}.{kind}")
        if row["ok"] and row["how"] == 1 and k.get("re") is not None and degs(k["_R"], row["gl"][:3, :3]) < .3 and np.linalg.norm(k["_C"] - row["gl"][:3, 3]) < .02:
            row.update(how=3, gl=pic.copy(), lens=k["_L"].copy(), page=k["_C"].copy())      # its depth is of the picture's own frame: the two ways are one
        if not row["ok"] and (k.get("re") == 1 or row["told"]):
            Pw = np.zeros((0, 3)) if row["told"] else around(tk); D0 = None if row["told"] or not len(Pw) else read_grid(f"{stem}.depth")
            if D0:                                                                    # and the picture's own .depth, which is what the key says
                zz = z_of(pic, k["_L"], k["_C"], D0[0]); m = np.isfinite(zz); Pw = np.r_[Pw, k["_C"] + (rays(CELL_UV[m], k["_L"]) * zz[m, None]) @ k["_R"].T]
            # is it in the picture's frame, or as one of the batches' other cameras would have it? Over a flat lawn a turn
            # hardly shows in the distances: then nothing is said, and it stays out
            e_new = off_by(pic, k["_L"], k["_C"], d, Pw)[0]; q = likeliest(d, Ck, Pw, [a for a in np.flatnonzero(np.abs(gt - tk) < NEAR_S) if apart_(gl_[a], pic)]) if len(Pw) else None
            e_old = min(q[0] if q else np.inf, off_by(row["gl"], row["lens"], Ck, d, Pw)[0] if apart_(row["gl"], pic) else np.inf)
            if row["told"] or (e_new < .1 and np.isfinite(e_old) and e_old > 1.25 * e_new):
                row.update(ok=True, how=4, gl=pic.copy(), lens=k["_L"].copy(), page=k["_C"].copy(), sure=9. if row["told"] else e_old / max(e_new, 1e-3))
        if kind == "sdepth" and not row["told"] and k.get("re") != 1 and raw_row is not None and raw_row["how"] == 1:
            # ARCORE'S SMOOTHED DEPTH has no batch to match by value. Its snapshot is .rdepth's or a later one; where the
            # camera was sure the two depths are nearly alike, so each later camera is tried against the sure points
            a0 = int(np.flatnonzero(good == raw_row["batch"])[0]); Pr, _, cr, _ = grid_points(raw_row, f"{stem}.rdepth"); near = np.flatnonzero(np.abs(gt - tk) < NEAR_S)
            q = likeliest(d, raw_row["page"], np.concatenate([Pr[cr >= SURE], around(tk)]), [a for a in near if td[a0] - .03 <= td[a] < td[a0] + .6 or a == a0])
            if q:
                e, a, nxt = q; row.update(gl=gl_[a].copy(), lens=sol[good[a]]["L"].copy(), page=raw_row["page"].copy(), batch=int(good[a]), sure=float(nxt / e), how=2, like=e, own=bool(not apart(a, a0)))
        if not row["ok"] and row["how"] == 0 and not row["filled"]:
            ask_time(row, raw_row)                                 # NO CAMERA BY A SNAPSHOT'S OWN POINTS: by the moment alone (told apart below, once all are asked)
        if row["ok"] and row["how"] == 1 and kind == "rdepth":
            # AND THE MOMENT ALONE, where the camera is known: how far off is it?
            Pt = around(tk, but=row["gl"]); q = by_time(tk, row["page"], np.where(conf >= SURE, d, 0), Pt) if len(Pt) >= 15 and len(S["when"]) < 150 else None
            if q:
                S["when"].append((q[0], degs(q[1][:3, :3], row["gl"][:3, :3]), IN * np.linalg.norm(q[1][:3, 3] - row["gl"][:3, 3]), degs(pic[:3, :3], row["gl"][:3, :3])))
            S["turn"].append(degs(k["_R"], row["gl"][:3, :3])); S["step"].append(IN * np.linalg.norm(k["_C"] - row["gl"][:3, 3])); S["page"].append(1000 * np.linalg.norm(row["page"] - Ck))
            # A PROOF APART: the grid against the clean points of OTHER moments, as written and as put right
            Pw = around(tk, but=row["gl"]); sure = np.where(conf >= SURE, d, 0)
            e = [off_by(pic, k["_L"], k["_C"], sure, Pw)[0], off_by(row["gl"], row["lens"], row["page"], sure, Pw)[0], off_by(four(Rk, Ck), row["lens"], Ck, sure, Pw)[0]]
            if np.isfinite(e).all():
                S["was"].append(e[0]); S["now"].append(e[1]); S["guess"].append(e[2])
            # AND LIKENESS TRIED WHERE THE ANSWER IS KNOWN, without the grid's own snapshot's points
            a0 = int(np.flatnonzero(good == row["batch"])[0]); q = likeliest(sure, Ck, Pw, np.flatnonzero(np.abs(td - td[a0]) < .6))
            if q:
                S["try"].append((q[0], q[2] / q[0], not apart(q[1], a0), degs(R_[q[1]], R_[a0])))
    # a smoothed grid is taken when it is as like as the walk's own best are and its camera clearly the likeliest. Told
    # apart: the raw grid's own snapshot is compared cell for cell; a later one over a cell's width, and has to be surer
    again = []
    for same in (True, False):
        G = [r for r in rows if r["how"] == 2 and r["own"] == same]; bar = 1.6 * np.median([r["like"] for r in G]) if G else 0
        for r in G:
            r["ok"] = bool(r["like"] < bar and r["sure"] > (1.12 if same else 1.5))
            if not r["ok"]:
                r["how"] = 0; again.append(r)
    raws = {r["key"]: r for r in rows if r["kind"] == "rdepth"}
    for r in again:                                                # (no batch's camera was clearly the likeliest: any moment of the track is asked, as of the others)
        ask_time(r, raws.get(r["key"]))
    # by its moment: as like as such grids are in the middle of this walk, 1.6 times; and the picture's own frame either clearly worse
    # (then it is moved), or as good (then it is there already, or stands where no moment can be told from another). Between: left
    for kind in ("rdepth", "depth", "sdepth"):
        G = [r for r in rows if r["how"] == 5 and r["kind"] == kind]; bar = .03 if len(G) < 10 else min(.08, 1.6 * np.median([r["like"] for r in G]))      # (a few say nothing of their own middle: what it came to on seven walks, 2027-01-01)
        for r in G:
            g, L, page = r.pop("at5"); own = r["mine"]
            if r["like"] < bar and (not np.isfinite(own) or own > 1.25 * r["like"]):
                r.update(ok=True, gl=g, lens=L, page=page, sure=own / r["like"] if np.isfinite(own) else 1.)
            elif min(r["like"], own) < bar and own <= 1.1 * r["like"]:
                k = B["keys"][r["key"]]; r.update(ok=True, how=6, gl=four(k["_R"], k["_C"]), lens=k["_L"].copy(), page=k["_C"].copy(), sure=1.)
            else:
                r.update(how=0, try5=(g, L, page), why="unlike every moment" if r["like"] >= bar else "its own frame nearly as good")
    return rows, S


def _near_looks(raw):
    """The phone's own word for where a depth frame's camera stood (near-*.json, app of 5 December on): places, m."""
    out = []
    for p in _parts(raw, "near", "json"):
        try:
            out += [r[1:4] for r in json.load(open(p)).get("looks", []) if isinstance(r, list) and len(r) >= 5]
        except Exception:
            pass
    return np.array(out, float).reshape(-1, 3)


# ---------------------------------------------------------------- what others call

def load(path):
    """The npz as a dict of arrays."""
    with np.load(path, allow_pickle=False) as z:
        return {k: z[k] for k in z.files}


def row_of(z, name, kind="rdepth"):
    """The row of one picture's grid ("key-0012.jpg", "rdepth"), or -1."""
    i = np.flatnonzero((z["name"] == name) & (z["kind"] == kind))
    return int(i[0]) if len(i) else -1


def grid_points(row, grid):
    """A kept grid as points. row: a dict with gl, lens, page (or (npz, row number)); grid: the file's path, or read_grid()'s
    answer. -> session points (k,3) m, z (k,) m along the DEPTH frame's axis (the PICTURE's for a grid already put in it),
    confidence (k,) 0..1 (nan: not kept in that file), cell (k,) = j * 72 + i."""
    if isinstance(row, tuple):
        z, i = row; row = {n: z[n][i] for n in ("gl", "lens", "page")}
    G = read_grid(grid) if isinstance(grid, (str, os.PathLike)) else grid
    if G is None:
        return np.zeros((0, 3)), np.zeros(0), np.zeros(0), np.zeros(0, int)
    zz = z_of(row["gl"], row["lens"], row["page"], G[0]); k = np.flatnonzero(np.isfinite(zz))
    return row["gl"][:3, 3] + (rays(CELL_UV[k], row["lens"]) * zz[k, None]) @ row["gl"][:3, :3].T, zz[k], G[1][k], k


def batch_of(z, i):
    """The points of batch i of the npz: a dict of xyz, z, conf (0..1), label (ARCore's + 1), flags, uv."""
    k = slice(*np.searchsorted(z["b_of"], [i, i + 1]))
    return dict(xyz=z["b_xyz"][k], z=z["b_z"][k], conf=z["b_conf"][k] / 255., label=z["b_label"][k], flags=z["b_flags"][k], uv=z["b_uv"][k])


def proj_of(L, near=.05, far=300.):
    """The projection (maths matrix) of a lens in picture units."""
    P = np.zeros((4, 4)); P[0, 0], P[0, 2], P[1, 1], P[1, 2], P[2, 2], P[2, 3], P[3, 2] = 2 * L[0], 1 - 2 * L[2], 2 * L[1], 2 * L[3] - 1, (far + near) / (near - far), 2 * far * near / (near - far), -1
    return P


def view_of(gl):
    V = np.eye(4); V[:3, :3] = gl[:3, :3].T; V[:3, 3] = -gl[:3, :3].T @ gl[:3, 3]
    return V


def into_picture(P, V0, P0, V1, P1, conf=None, label=None, lconf=None, nx=NX, ny=NY, far=65., near=0.):
    """scan/lib/keyframe.js intoPicture, for a source of the same cells. P (nx*ny, 3) the DEPTH frame's cells as session
    points, nan where none; V0, P0 its view and projection, V1, P1 the picture's (maths matrices); conf, label (255 none),
    lconf by the source's cells. -> dist (float32 m, 0 none), conf, label, lconf (None where not given)"""
    N = nx * ny; iP, iV = np.linalg.inv(P1), np.linalg.inv(V1); C = -V1[:3, :3].T @ V1[:3, 3]
    h = lambda M, p, w: np.c_[p, np.full(len(p), float(w))] @ M.T
    i, j = np.tile(np.arange(nx), ny), np.repeat(np.arange(ny), nx); u, v = 2 * (i + .5) / nx - 1, 1 - 2 * (j + .5) / ny
    # 1. the directions: labels (the sky has no depth), and where to look when no point lands in a cell
    a, b = h(iP, np.c_[u, v, -np.ones(N)], 1), h(iP, np.c_[u, v, np.ones(N)], 1)
    dw = h(iV, b[:, :3] / b[:, 3:] - a[:, :3] / a[:, 3:], 0); q = h(P0, h(V0, dw[:, :3], 0)[:, :3], 0)
    front = q[:, 3] > 1e-6; w = np.where(front, q[:, 3], 1.); x, y = (q[:, 0] / w + 1) / 2, (1 - q[:, 1] / w) / 2
    back = front & (x >= 0) & (y >= 0) & (x < 1) & (y < 1)
    cell = lambda x, y: np.clip(np.floor(y * ny), 0, ny - 1).astype(int) * nx + np.clip(np.floor(x * nx), 0, nx - 1).astype(int)
    sx = np.where(back, x, 0).astype(np.float32).astype(float); sy = np.where(back, y, 0).astype(np.float32).astype(float)
    out = [np.zeros(N, np.float32)] + [None if s is None else np.full(N, 255 if s is label else 0, np.float32) for s in (conf, label, lconf)]
    src0 = cell(np.where(back, x, 0), np.where(back, y, 0))
    for o, s in ((out[2], label), (out[3], lconf)):
        if o is not None:
            o[back] = s[src0[back]]

    def put(k, d, s):
        out[0][k] = d
        for o, v_ in zip(out[1:], (conf, label, lconf)):
            if o is not None:
                o[k] = v_[s]
    # 2. the points, each to the picture's cell it is seen in; the nearest wins
    has = np.isfinite(P).all(1); p = np.where(has[:, None], P, 0.); c = h(P1, h(V1, p, 1)[:, :3], 1); fr = c[:, 3] > 1e-6; w = np.where(fr, c[:, 3], 1.)
    U, W = (c[:, 0] / w + 1) / 2, (1 - c[:, 1] / w) / 2; d = np.linalg.norm(p - C, axis=1); far_ok = has & fr & (d > near) & (d < far)
    m = np.flatnonzero(far_ok & (U >= 0) & (W >= 0) & (U < 1) & (W < 1)); k = np.floor(W[m] * ny).astype(int) * nx + np.floor(U[m] * nx).astype(int)
    o = np.lexsort((m, d[m], k)); f = np.r_[True, np.diff(k[o]) > 0] if len(o) else np.zeros(0, bool); put(k[o][f], d[m][o][f], m[o][f])
    # 3. the gaps a turn leaves: what the cell's own direction looks at, if it is seen within a cell of there
    k = np.flatnonzero((out[0] == 0) & back); s = cell(sx[k], sy[k]); ok = far_ok[s] & (np.abs(U[s] * nx - (i[k] + .5)) <= 1) & (np.abs(W[s] * ny - (j[k] + .5)) <= 1)
    put(k[ok], d[s[ok]], s[ok])
    return out


def tries(raw, grids, rows, out, beside=False):
    """Each grid's way written beside the mended keys (ways.json; "unlike every moment": it does not lie on the walk's own sure points from any moment near its own). beside, for the marks alone (docs/TWIN-TUNING.md 6.117 (7)): and a left grid laid by its likeliest moment all the same (key-NNNN.<kind>.try). No map reads either"""
    by = {k["name"]: k for k in read_keys(raw)[0]}; W = {}
    for r in rows:
        k = by[r["name"]]; stem = r["name"].rsplit(".", 1)[0]; W.setdefault(r["name"], {})[r["kind"]] = r.get("why", "left") if not r["ok"] else {1: "its snapshot's points", 2: "likeness", 3: "there already, by points", 4: "there already, by the key or points", 5: "moved by its moment", 6: "no moment better than its own"}[r["how"]]
        if beside and "try5" in r:
            g, L, page = r["try5"]; d, conf = read_grid(os.path.join(grids, f"{stem}.{r['kind']}")); zz = z_of(g, L, page, d); P = g[:3, 3] + (rays(CELL_UV, L) * zz[:, None]) @ g[:3, :3].T
            o = into_picture(P, view_of(g), proj_of(L), view_of(four(k["_R"], k["_C"])), proj_of(k["_L"]), conf=conf if r["kind"] == "rdepth" else None)
            np.concatenate([[NX, NY], np.floor(o[0].astype(float) * 1000 + .5)] + ([np.floor(255 * o[1].astype(float) + .5)] if r["kind"] == "rdepth" else [])).astype("<u2").tofile(os.path.join(out, f"{stem}.{r['kind']}.try"))
    json.dump(W, open(os.path.join(out, "ways.json"), "w"))


def hush(out):
    """In a mended folder, every grid that is "unlike every moment" written EMPTY (no depth anywhere), a raw one with all of its picture's, a smoothed one alone: a weak look by the walk's own numbers (docs/TWIN-TUNING.md 6.117 (9), (11)).
    Empty and not taken away: what lays a mended folder on a walk copies what it finds there, and the old grid would stand. -> pictures without any depth, pictures without their smoothed depth"""
    NO = "unlike every moment"; a = b = 0
    for name, k in json.load(open(os.path.join(out, "ways.json"))).items():
        raw = k.get("rdepth") == NO; kinds = ("rdepth", "depth", "sdepth", "sem") if raw else ("sdepth",) if k.get("sdepth") == NO else ()
        a += raw; b += bool(kinds) and not raw
        for kind in kinds:
            p = os.path.join(out, f"{name.rsplit('.', 1)[0]}.{kind}")
            if os.path.exists(p):
                d = np.fromfile(p, "u1"); d[4:] = 0; d.tofile(p)               # (both kinds of file: four bytes of head, then the cells)
    return a, b


def mend(raw, grids, z, out):
    """A walk's old grids written once more as today's page writes them: put into the PICTURE's frame (as intoPicture does),
    the keys saying re = 1 (its .rdepth, or its .depth when it has no other, was moved), dms (the depth's frame after the
    picture's, ms, by where each stands on the track: about), dturn (degrees between them) and "left": the kinds that stay
    the old way because their camera was not found. INTO A NEW FOLDER `out`: the grids and the keys-*.json only; the
    walk's other parts are as they were. -> counts"""
    if os.path.exists(out) and os.listdir(out):
        raise SystemExit("mend: the folder for the mended grids must be new or empty")
    os.makedirs(out, exist_ok=True); tr = read_track(raw); by = {k["name"]: k for k in read_keys(raw)[0]}
    N = dict(moved=0, left=0, asis=0, empty=0, keys=0, pictures=len(by)); did = {}; n = NX * NY
    whole = lambda a: np.floor(np.asarray(a, float) + .5)              # as JavaScript rounds
    for name, k in by.items():
        stem = name.rsplit(".", 1)[0]; did[name] = {}
        for kind in ("rdepth", "depth", "sdepth", "sem"):
            src, to = (os.path.join(x, f"{stem}.{kind}") for x in (grids, out)); of = "rdepth" if kind == "sem" else kind
            if not os.path.exists(src):
                continue
            i = row_of(z, name, of); how = int(z["how"][i]) if i >= 0 and z["ok"][i] else 0
            G = read_grid(os.path.join(grids, f"{stem}.{of}")) if how in (1, 2, 5) else None; sem = np.fromfile(src, "u1") if kind == "sem" else None
            if G is None or (kind == "sem" and len(sem) != 4 + 2 * n):    # its camera not found, or already the picture's (3, 4)
                with open(src, "rb") as f, open(to, "wb") as g:
                    g.write(f.read())
                did[name][kind] = ("asis" if how >= 3 else "left", i); N[did[name][kind][0]] += 1; continue
            row = {q: z[q][i] for q in ("gl", "lens", "page")}; P, _, _, c = grid_points(row, G); W = np.full((n, 3), np.nan); W[c] = P
            args = (W, view_of(row["gl"]), proj_of(row["lens"]), k["_V"], k["_P"])
            if kind == "sem":
                o = into_picture(*args, label=sem[4:4 + n].astype(float), lconf=sem[4 + n:] / 255.); np.r_[sem[:4], o[2].astype("u1"), whole(255 * o[3].astype(float)).astype("u1")].astype("u1").tofile(to)
            else:
                o = into_picture(*args, conf=G[1] if kind == "rdepth" else None)
                if not (o[0] > 0).any():
                    N["empty"] += 1      # (all of it seen past the picture's edge: no depth is the true answer and is written, or the old grid would stand)
                np.concatenate([[NX, NY], whole(o[0].astype(float) * 1000)] + ([whole(255 * o[1].astype(float))] if kind == "rdepth" else [])).astype("<u2").tofile(to)
            did[name][kind] = ("moved", i); N["moved"] += 1

    def when(R, C, t):
        ts = np.arange(t - 1.2, t + .3, .01); Rt, Ct = tr.at(ts); return ts[int(np.argmin(degs(Rt, R) / 1.5 + np.linalg.norm(Ct - C, axis=1) / .05))]
    for p in _parts(raw, "keys", "json"):
        ks = json.load(open(p))
        for k in ks:
            d = did.get(k.get("name"), {}); what, i = d.get("rdepth") or d.get("depth") or (None, -1)
            if what == "moved":
                q = by[k["name"]]; gl = z["gl"][i]; k["re"] = 1; k["dms"] = int(round(1000 * (when(gl[:3, :3], gl[:3, 3], k["t"]) - when(q["_R"], q["_C"], k["t"])))); k["dturn"] = round(float(degs(q["_R"], gl[:3, :3])), 2); N["keys"] += 1
            elif what == "asis" and k.get("re") == 0:                        # its .depth was not put right, its .rdepth was
                k["re"] = 1
            left = [q for q, v in d.items() if v[0] == "left"]
            if left:
                k["left"] = left
        json.dump(ks, open(os.path.join(out, os.path.basename(p)), "w"))
    return N


# ---------------------------------------------------------------- the run

def write(B, rows, path):
    """The npz of the docstring."""
    t, at, pts = B["t"], B["at"], B["pts"]; sol = {i: B["sol"][i] for i in B["good"]}; m = len(t); s = lambda n, f, e: np.array([f(sol[i]) if sol.get(i) else e for i in range(m)])
    uv = np.full((len(pts["t"]), 2), np.nan, np.float32); z = np.full(len(pts["t"]), np.nan, np.float32)
    for i in range(m):
        r = sol.get(i)
        if r:
            a, b = at[i], at[i + 1]; q = (pts["xyz"][a:b] - r["C"]) @ r["R"]; z[a:b] = -q[:, 2]; pu, u0, _, pv, v0, _ = r["lat"]
            uv[a:b] = np.stack([u0 + pu * r["cells"][:, 0], v0 + pv * r["cells"][:, 1]], 1)
    g = lambda n, dt=None: np.array([r[n] for r in rows], dt)
    np.savez_compressed(path, name=g("name"), kind=g("kind"), ok=g("ok", bool), gl=g("gl", float).reshape(-1, 4, 4), lens=g("lens", float).reshape(-1, 4), page=g("page", float).reshape(-1, 3), share=g("share", np.float32), misfit_mm=g("misfit_mm", np.float32),
                        how=g("how", np.uint8), sure=g("sure", np.float32), batch=g("batch", np.int32), filled=g("filled", bool),
                        b_t=t, b_gl=s("gl", lambda r: four(r["R"], r["C"]), np.full((4, 4), np.nan)), b_lens=s("L", lambda r: r["L"], np.full(4, np.nan)), b_ok=s("ok", lambda r: r["ok"], False).astype(bool),
                        b_misfit_mm=s("mm", lambda r: r["mm"], np.nan).astype(np.float32), b_wide=s("k", lambda r: r["kind"] == WIDE, False).astype(bool), b_tau=s("tau", lambda r: r["tau"], np.nan).astype(np.float32),
                        b_of=np.repeat(np.arange(m, dtype=np.int32), np.diff(at)), b_xyz=pts["xyz"], b_z=z, b_conf=pts["conf"], b_label=pts["label"], b_flags=pts["flags"], b_uv=uv)


def report(B, rows, S, raw, say=print):
    P = lambda c, n: f"{100 * c / max(n, 1):.0f}%"
    for kind in ("rdepth", "depth", "sdepth"):
        r = [x for x in rows if x["kind"] == kind]
        if r:
            h = np.bincount([x["how"] for x in r], minlength=7); ok = sum(x["ok"] for x in r)
            say(f"  .{kind}: {len(r):,} grids, {ok:,} with their camera ({P(ok, len(r))}): the same snapshot as a batch {h[1]:,}; " + (f"chosen by likeness to the raw depth {sum(x['ok'] for x in r if x['how'] == 2):,} kept, {sum(x['how'] == 2 and x['ok'] and not x['own'] for x in r):,} of them a later snapshot's ({pcts([x['like'] * 100 for x in r if x['how'] == 2])}% unlike, {pcts([x['sure'] for x in r if x['how'] == 2], '%.2f', (20, 50, 80))} times better than the next); " if h[2] else "")
                + f"already in the picture's frame, said by a batch {h[3]:,}, by the page's own key or the neighbours' points {h[4]:,}; by its moment on the track alone {h[5]:,} moved, {h[6]:,} no moment better than the picture's own; not found {len(r) - ok:,}" + (f"; the smoothed depth handed over for raw: {sum(x['filled'] for x in r):,}" if kind == "rdepth" else ""))
    sh = np.array(S["share"])
    if len(sh):
        H = np.histogram(sh, np.linspace(0, 1, 21))[0]
        say("  THE PROOF, the best batch's share of points on a grid to 3 mm, by twentieths from 0 to 1: " + " ".join(str(v) for v in H))
        for w, l in ((1, "written the old way"), (3, "in the picture's frame")):
            v = S["null"][w]
            if len(v):
                hi = np.array([r["share"] for r in rows if r["how"] == w]); lo = np.array([r["share"] for r in rows if r["how"] in (0, 4) and np.isfinite(r["share"])])
                say(f"    {l}: batches of OTHER snapshots reach {pcts(v, '%.2f', (50, 95, 99))} (50/95/99%); the bar {S['bar'][w]:.2f}; taken as the same snapshot {len(hi):,}, their share {pcts(hi, '%.2f', (5, 50, 95))} (5/50/95%); not taken {len(lo):,}, {pcts(lo, '%.2f', (5, 50, 95))}")
    re1 = [k for k in B["keys"] if k.get("re") == 1]; re0 = sum(k.get("re") == 0 for k in B["keys"])
    if re1 or re0:
        old = [r for r in rows if r["how"] == 1 and B["keys"][r["key"]].get("re") == 1]
        say(f"  pictures whose key says their grids are in the picture's frame: {len(re1):,} (that they are not: {re0:,}); of their grids, found written the OLD way all the same: {len(old):,} of {sum(1 for r in rows if B['keys'][r['key']].get('re') == 1):,}; by the keys the depth's frame was {pcts([k['dturn'] for k in re1 if k.get('dturn') is not None])} deg and {pcts([k['dms'] for k in re1 if k.get('dms') is not None], '%.0f')} ms from the picture's before they were put together")
    if S["turn"]:
        say(f"  BETWEEN A PICTURE AND ITS DEPTH'S FRAME (the lag, {len(S['turn']):,} pictures): {pcts(S['turn'])} deg, {pcts(S['step'])} in (50/80/95%); taken out where found")
        say(f"  THE GRIDS AGAINST THE CLEAN POINTS OF OTHER MOMENTS ({len(S['was']):,} pictures, sure cells, how unlike in depth): as written {pcts(100 * np.array(S['was']))}%; from the track's pose at the key's moment {pcts(100 * np.array(S['guess']))}%; put right {pcts(100 * np.array(S['now']))}%")
        T = np.array(S["try"], float).reshape(-1, 4)
        if len(T):
            w = T[:, 1] > 1.12
            say(f"  choosing a camera by LIKENESS alone, tried on {len(T):,} raw grids whose camera is known: right for {P(T[:, 2].sum(), len(T))}; when 1.12 times better than the next ({w.sum():,}) {P(T[w, 2].sum(), w.sum())}, 1.5 times ({(T[:, 1] > 1.5).sum():,}) {P(T[T[:, 1] > 1.5, 2].sum(), (T[:, 1] > 1.5).sum())}; wrong ones off by {pcts(T[(T[:, 2] < 1), 3])} deg; unlike by {pcts(100 * T[T[:, 2] > 0, 0])}% when right")
        V = np.array(S["when"], float).reshape(-1, 4)
        if len(V):
            say(f"  a camera by its MOMENT alone, tried on {len(V):,} raw grids whose camera is known: {pcts(V[:, 1])} deg and {pcts(V[:, 2])} in off it (the picture's own frame: {pcts(V[:, 3])} deg); unlike by {pcts(100 * V[:, 0])}%")
        for kind in ("rdepth", "sdepth"):
            R = [r for r in rows if r["kind"] == kind]; w = {}
            for r in R:
                if not r["ok"]:
                    w[r.get("why", "not told")] = w.get(r.get("why", "not told"), 0) + 1
            for l, G in (("moved", [r for r in R if r["how"] == 5]), ("no moment better", [r for r in R if r["how"] == 6]), ("left", [r for r in R if "try5" in r])):
                if G:
                    say(f"    .{kind} by its moment, {l} ({len(G):,}): unlike by {pcts(100 * np.array([r['like'] for r in G]))}%, the picture's own frame {pcts(100 * np.array([r['mine'] for r in G if np.isfinite(r['mine'])]))}%; its moment after the picture's {pcts(1000 * np.array([r['when'] for r in G]), '%.0f', (5, 20, 50, 80, 95))} ms")
            if w:
                say(f"    .{kind} left: " + ", ".join(f"{a} {b:,}" for a, b in sorted(w.items())))
        say(f"  checks: the page's place found stands {pcts(S['page'])} mm from the track's between poses" + (f", {pcts(S['exact'])} mm from it where the page kept both at one moment ({len(S['exact']):,})" if S["exact"] else "")
            + (f"; two batches of one snapshot, solved apart ({len(S['twice_deg']):,}): {pcts(S['twice_deg'], '%.3f')} deg, {pcts(S['twice_mm'])} mm" if S["twice_deg"] else ""))
    N = _near_looks(raw)
    if len(N) and B["good"]:
        from scipy.spatial import cKDTree
        d = 1000 * cKDTree(np.array([B["sol"][i]["C"] for i in B["good"]])).query(N)[0]; wrong = 1000 * cKDTree(np.array([B["sol"][i]["C"] for i in B["good"]]) + [0, .03, 0]).query(N)[0]
        say(f"  the phone's own word for {len(N):,} depth frames' places (near looks): a solved camera within 3 mm of {P((d < 3).sum(), len(N))} (by chance, cameras 30 mm off: {P((wrong < 3).sum(), len(N))}); those {pcts(d[d < 10])} mm")


def run(raw, grids, out, mended=None, workers=None, say=print, beside=False):
    if mended and os.path.exists(mended) and os.listdir(mended):
        raise SystemExit("the folder for the mended grids must be new or empty")
    t0 = time.time(); B = solve_batches(raw, workers or min(4, os.cpu_count() or 1), say)
    if isinstance(B, str):
        say(f"  NOTHING TO PUT RIGHT HERE: {B}."); return None
    rows, S = solve_grids(B, grids, say)
    if not rows:
        say("  no grids kept with the pictures here (.rdepth, .depth, .sdepth): the batches' cameras only")
    write(B, rows, out); report(B, rows, S, raw, say)
    if mended:
        N = mend(raw, grids, load(out), mended)
        tries(raw, grids, rows, mended, beside)
        say(f"  grids written again in their picture's frame: {N['moved']:,}; left the old way {N['left']:,}, already so {N['asis']:,}, nothing left in the picture {N['empty']:,}; keys that now say so {N['keys']:,} of {N['pictures']:,}")
    say(f"  kept: {os.path.getsize(out) / 1e6:.1f} MB, {time.time() - t0:.0f} s"); return B, rows, S


# ---------------------------------------------------------------- the selftest: made-up walks written as the phone writes them

def _made_up(d, seed=0, dur=40., way="old", blur=0., nw=(72, 160)):
    """A phone carried round a sloping lawn with walls on it, and the page's own loop (the engine's frames, a depth snapshot
    every 0.2 s, a picture every 0.7, the page a frame or more behind), its parts written into d. way "old": the grids as
    before 2026-12-13; "today": in the picture's frame, but for every eighth picture's .rdepth and .sdepth, written the old
    way though its key says otherwise (the key speaks of its .depth). blur: metres of noise on the live points (then no camera can be solved). -> the truth"""
    from scipy.ndimage import gaussian_filter, zoom
    from scipy.signal import lfilter
    from scipy.spatial.transform import Rotation
    rng = np.random.default_rng(seed); os.makedirs(d, exist_ok=True); dt = .005; n = int((dur + 5) / dt); T = np.arange(n) * dt
    ou = lambda tau, sig: lfilter([1], [1, -np.exp(-dt / tau)], sig * np.sqrt(1 - np.exp(-2 * dt / tau)) * rng.normal(size=n))

    def sm(x, w):
        k = np.hanning(int(w / dt)); return np.convolve(x, k / k.sum(), "same")
    burst = np.exp(sm(ou(2., .5), .3)); yaw = np.cumsum(sm(ou(.8, 21), .15) * burst) * dt; pit = lfilter([dt], [1, -(1 - .5 * dt)], sm(ou(.5, 11), .15) * burst - 6); rol = sm(ou(1., 2.5), .2)
    way_ = np.radians(yaw) + np.radians(sm(ou(6, 35), 1.)); sp = .75 + sm(ou(3, .25), .5)
    pos = np.stack([np.cumsum(-np.sin(way_) * sp) * dt, .02 * np.sin(11.3 * T) + sm(ou(4, .05), .5), np.cumsum(-np.cos(way_) * sp) * dt], 1)
    at = lambda t: (turn(np.array([0, np.radians(np.interp(t, T, yaw)), 0])) @ turn(np.array([np.radians(np.interp(t, T, pit)), 0, 0])) @ turn(np.array([0, 0, np.radians(np.interp(t, T, rol))])), np.array([np.interp(t, T, pos[:, a]) for a in range(3)]))
    Lp = np.array([447 / 290, 447 / 640, .503, .497]); Ld = Lp * [1.003, 1.003, 1, 1] + [0, 0, .001, -.001]     # the depth's own lens is a little off the pictures'
    nat = lambda uv: np.floor(uv[:, 1] * nw[1]).astype(int) * nw[0] + np.floor(uv[:, 0] * nw[0]).astype(int); mid = lambda a, b: np.stack(np.meshgrid((np.arange(a) + .5) / a, (np.arange(b) + .5) / b), -1).reshape(-1, 2)
    U48, UN = mid(48, 84), mid(*nw); N48, N72 = nat(U48), nat(CELL_UV); walls = []
    for _ in range(int(.4 * dur) + 12):
        a, b = rng.uniform(0, 2 * np.pi), rng.uniform(0, np.pi); walls.append((pos[rng.integers(0, n)] + np.array([np.sin(a), 0, np.cos(a)]) * rng.uniform(3, 14), np.array([np.sin(b), 0, np.cos(b)]), rng.uniform(.3, 4), rng.uniform(1, 5)))
    low = lambda: zoom(rng.normal(size=(nw[1] // 10 + 2, nw[0] // 10 + 2)), (nw[1] / (nw[1] // 10 + 2) + .02, nw[0] / (nw[0] // 10 + 2) + .02), order=1)[:nw[1], :nw[0]].ravel()

    def snap(t):
        R, C = at(t); D = rays(UN, Ld) @ R.T
        with np.errstate(all="ignore"):
            z = (-1.5 - C[1] - .08 * C[0] - .05 * C[2]) / (D @ [.08, 1, .05]); z = np.where(z > .4, z, np.inf)
            for p, nn, h, top in walls:
                if np.linalg.norm(p - C) < 22:
                    w = ((p - C) @ nn) / (D @ nn); X = C + D * w[:, None]; y = X[:, 1] + 1.5 + .08 * X[:, 0] + .05 * X[:, 2]; z = np.where((w > .4) & (np.abs((X - p) @ [nn[2], 0, -nn[0]]) < h) & (y > -.1) & (y < top) & (w < z), w, z)
        sky = ~np.isfinite(z); z = np.where(sky, 60, z) * (1 + .03 * low() + .01 * rng.normal(size=len(z))); mm = np.where(~sky & (z < 30), np.round(z * 1000), 0)
        smooth = np.exp(gaussian_filter(np.log(z).reshape(nw[1], nw[0]), 1.2).ravel() + .012 * low())
        return dict(t=t, R=R, C=C, mm=mm, cf=np.where(mm > 0, np.clip(np.round(255 * (.2 + .35 * low())), 0, 255), 0), sm=np.round(np.clip(smooth, 0, 64) * 1000), sky=sky, av=0)
    snaps, pics, frames, lD, lP, busy = [], [], [], -9, -9, -9
    for i in range(int((dur + 1) * 30)):
        tf = i / 30; e = tf + .09 + rng.uniform(0, .006); frames.append((tf, e))
        if e - lD >= .2:
            lD = e; snaps.append({**snap(tf), "av": e + .012})
        if e - lP >= .7 and e > busy:
            lP = e; busy = e + rng.uniform(.05, .12); pics.append(dict(t=tf, av=busy))
    cur = lambda L, now: next((s for s in reversed(L) if s["av"] <= now), None); world = lambda s, uv, z: np.round(s["C"] + (rays(uv, Ld) * z[:, None]) @ s["R"].T, 3)
    vox, live, weak, track, keys, G, B = {}, [], [], [], [], [], []

    def add(now, C, s, ix, wide):
        cc = tuple(np.floor(C / 1.5).astype(int)); cf = s["cf"][N48[ix]]; P = world(s, U48[ix], s["mm"][N48[ix]] / 1000) + (rng.normal(0, blur, (len(ix), 3)) if blur else 0); any_ = False
        for p, c in zip(P, cf):
            w = wide and c < 51; k = (w,) + tuple(np.floor(p / .05).astype(int)); v = vox.get(k)
            if v and (v[1] == cc or v[0] >= 3):
                continue                                             # one point a 5 cm cube, again only from another place
            vox[k] = (v[0] + 1 if v else 1, cc); (weak if w else live).append((now, 0., *p, np.nan, 7, 200, c, 4 if w else 0)); any_ = True
        if any_:
            B.append((now, s["R"], s["C"]))
    free, ld, lpose, wat, shot, last, wn = 0., -9, -9, -9, None, None, 0
    for tf, e in frames:
        if tf > dur or e + .015 < free:
            continue
        Rf, Cf = at(tf); Cf = np.round(Cf, 3); now = e + .02 + rng.uniform(.004, .012); s = cur(snaps, now)
        if s is None:
            continue
        if now - ld > .25 and s is not shot:
            ld, shot = now, s; now = round(now + rng.uniform(.008, .02), 3); j, i = np.mgrid[0:28, 0:16]; ix = ((3 * j + 1) * 48 + 3 * i + 1).T.ravel(); add(now, Cf, s, ix[s["cf"][N48[ix]] >= 51], False); now += rng.uniform(.005, .015)
            if now - wat >= 1:
                wat = now; wn += 1; o = wn & 3; s = cur(snaps, now); now = round(now + rng.uniform(.01, .03), 3); j, i = np.mgrid[o >> 1:84:2, o & 1:48:2]; ix = (j * 48 + i).ravel(); add(now, Cf, s, ix[s["cf"][N48[ix]] >= 13], True)
        want = last is None or (now - last[0] >= 1 and (np.linalg.norm(Cf - last[1]) >= .3 or degs(Rf, last[2]) >= 10)); now = round(now + (rng.uniform(.015, .05) if want else 0), 3); tk = now
        if now - lpose >= .2:
            lpose = now; track.append((now, 0., *Cf, *Rotation.from_matrix(Rf).as_quat(), 0))
        p = cur(pics, now) if want else None
        if p is not None:
            last = (tk, Cf, Rf); g = {}; now += rng.uniform(.002, .006); g["depth"] = cur(snaps, now); now += rng.uniform(.02, .05); free = now; now += rng.uniform(.004, .05); g["rdepth"] = cur(snaps, now); now += rng.uniform(.03, .1); g["sdepth"] = cur(snaps, now)
            Rv, Cv = at(p["t"]); V, Pm = np.round(view_of(four(Rv, Cv)), 6), np.round(proj_of(Lp), 6); nm = f"key-{len(keys):04d}"; old = way == "old" or len(keys) % 8 == 5
            keys.append(dict(name=nm + ".jpg", t=tk, odo=0., w=480, h=1059, proj=list(Pm.T.ravel()), view=list(V.T.ravel()), **(dict(re=1) if way != "old" else {}))); G.append(dict(old=old, page=Cf, pic=(Rv, Cv), **{k: (s["R"], s["C"]) for k, s in g.items()}))
            for kd, s in g.items():
                mm = s["sm" if kd == "sdepth" else "mm"][N72]; cf = s["cf"][N72] if kd != "sdepth" else np.zeros(NX * NY); use = (mm >= 400) & ((cf >= 51) & (mm <= 30000) if kd == "depth" else mm < 65000); P = world(s, CELL_UV, mm / 1000); lab = np.where(s["sky"][N72], 1., 6.)
                D, lc = np.where(use, np.linalg.norm(P - Cf, axis=1), 0), np.full(NX * NY, .8); im = into_picture(np.where(use[:, None], P, np.nan), view_of(four(s["R"], s["C"])), proj_of(Ld), V, Pm, conf=cf / 255, label=lab, lconf=lc)
                G[-1][kd + "_want"] = im[0]
                if way != "old" and not (old and kd != "depth"):
                    D, cf, lab, lc = im[0].astype(float), 255 * im[1].astype(float), im[2], im[3].astype(float)
                np.concatenate([[NX, NY], np.round(D * 1000)] + ([np.where(D > 0, np.round(cf), 0)] if kd == "rdepth" else [])).astype("<u2").tofile(f"{d}/{nm}.{kd}")
                if kd == "rdepth":
                    np.r_[[NX, 0, NY, 0], lab, np.round(255 * lc)].astype("u1").tofile(f"{d}/{nm}.sem")
        free = max(free, now + rng.uniform(.005, .02)) if p is None else free + rng.uniform(.005, .02)
    for a, b, x in (("cloud", "labels", live), ("weak", "weaklabels", weak)):
        np.array([q[:6] for q in x], "<f4").tofile(f"{d}/{a}-0000.bin"); np.array([q[6:] for q in x], "u1").tofile(f"{d}/{b}-0000.bin")
    np.array(track, "<f4").tofile(f"{d}/track-0000.bin"); json.dump(keys, open(f"{d}/keys-0000.json", "w")); json.dump(dict(engine="native", walk="made up"), open(f"{d}/meta.json", "w"))
    return dict(keys=G, batches=B, names=[k["name"] for k in keys])


def _against_js(cases=24):
    """into_picture against scan/lib/keyframe.js itself, on random cameras, depths, holes and labels."""
    import subprocess
    import tempfile
    rng = np.random.default_rng(3); C, mine = [], []
    for c in range(cases):
        nx, ny = (72, 128) if c < 4 else (int(rng.integers(8, 30)), int(rng.integers(10, 40))); L = np.array([1.54, .7, .5, .5]) * rng.uniform(.9, 1.1, 4); L2 = L * rng.uniform(.98, 1.02, 4)
        g0, g1 = four(turn(rng.normal(0, .3, 3)), rng.normal(0, .2, 3)), None; g1 = g0 @ four(turn(rng.normal(0, .15, 3)), rng.normal(0, .15, 3)); uv = np.stack(np.meshgrid((np.arange(nx) + .5) / nx, (np.arange(ny) + .5) / ny), -1).reshape(-1, 2)
        z = np.exp(rng.normal(1.2, .5) + .3 * np.sin(4 * uv[:, 0] * rng.uniform(.5, 2)) + .4 * (uv[:, 1] > rng.uniform(.3, .7))); P = g0[:3, 3] + (rays(uv, L) * z[:, None]) @ g0[:3, :3].T; P = np.round(P, 3); P[rng.uniform(size=len(P)) < .25] = np.nan
        cf, lab, lc = rng.integers(0, 256, len(P)) / 255, rng.integers(0, 12, len(P)).astype(float), rng.integers(0, 256, len(P)) / 255; M = [np.round(m, 6) for m in (view_of(g0), proj_of(L), view_of(g1), proj_of(L2))]
        mine.append(into_picture(P, *M, conf=cf, label=lab, lconf=lc, nx=nx, ny=ny)); C.append(dict(nx=nx, ny=ny, P=[None if not np.isfinite(p[0]) else [float(x) for x in p] for p in P], c=cf.tolist(), l=lab.tolist(), lc=lc.tolist(), m=[m.T.ravel().tolist() for m in M]))
    js = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lib", "keyframe.js"))
    with tempfile.TemporaryDirectory() as t:
        json.dump(C, open(f"{t}/in.json", "w"))
        open(f"{t}/go.mjs", "w").write("""import { readFileSync, writeFileSync } from 'node:fs'; import { pathToFileURL } from 'node:url';
const { intoPicture } = await import(pathToFileURL(process.argv[2])); const T = process.argv[3];
writeFileSync(T + '/out.json', JSON.stringify(JSON.parse(readFileSync(T + '/in.json')).map((c) => {
  const cell = (x, y) => Math.min(c.ny - 1, Math.max(0, Math.floor(y * c.ny))) * c.nx + Math.min(c.nx - 1, Math.max(0, Math.floor(x * c.nx)));
  const o = intoPicture({ at: (x, y) => { const p = c.P[cell(x, y)]; return p ? { x: p[0], y: p[1], z: p[2] } : null; }, conf: (x, y) => c.c[cell(x, y)], label: (x, y) => c.l[cell(x, y)], labelConf: (x, y) => c.lc[cell(x, y)] },
    { view: c.m[0], proj: c.m[1] }, { view: c.m[2], proj: c.m[3] }, c.nx, c.ny, { far: 65 });
  return [Array.from(o.dist), Array.from(o.conf), o.label.map((v) => v ?? 255), Array.from(o.labelConf)]; })));""")
        subprocess.run(["node", f"{t}/go.mjs", js, t], check=True); theirs = json.load(open(f"{t}/out.json"))
    n = off = 0
    for a, b in zip(mine, theirs):
        a, b = np.array(a, float), np.array(b, float); n += a.shape[1]; off += int((np.abs(a - b) > 1e-6 * np.maximum(1, np.abs(b))).any(0).sum())
    print(f"  into_picture against keyframe.js: {n:,} cells of {cases} made-up pictures, {off} not the same")
    assert n > 20000 and off <= 2, "the port is not keyframe.js"                    # a point on a cell's very edge may fall either way


def hushed(out):
    """(the self-test's: on a copy, a raw grid and a smoothed one called unlike are empty afterwards, with what goes with them, and nothing else has moved)"""
    import shutil
    import tempfile
    with tempfile.TemporaryDirectory() as t:
        t = shutil.copytree(out, f"{t}/m"); p = f"{t}/ways.json"; W = json.load(open(p)); q = [n for n, k in W.items() if "rdepth" in k and "sdepth" in k][:2]; W = {n: {} for n in W}; W[q[0]]["rdepth"] = W[q[1]]["sdepth"] = "unlike every moment"; json.dump(W, open(p, "w")); was = {f: open(f"{t}/{f}", "rb").read() for f in os.listdir(t)}
        assert hush(t) == (1, 1); stems = [n.rsplit(".", 1)[0] for n in q]; gone = {f"{stems[0]}.{k}" for k in ("rdepth", "depth", "sdepth", "sem")} | {f"{stems[1]}.sdepth"}
        for f, b in was.items():
            n = open(f"{t}/{f}", "rb").read(); assert len(n) == len(b) and n[:4] == b[:4] and (not any(n[4:]) if f in gone else n == b), f
        d, c = read_grid(f"{t}/{stems[0]}.rdepth"); assert not (d > 0).any()


def selftest():
    import tempfile
    t0 = time.time(); quiet = lambda *a, **k: None; _against_js()
    with tempfile.TemporaryDirectory() as t:
        # 1. THE LAG PLANTED: found, and undone
        d = f"{t}/old"; W = _made_up(d, 4); B, rows, S = run(d, d, f"{t}/old.npz", f"{t}/mended", beside=True); assert os.path.exists(f"{t}/mended/ways.json"); hushed(f"{t}/mended"); z = load(f"{t}/old.npz"); bt = np.array([b[0] for b in W["batches"]]); wrong = 0
        for i in B["good"]:
            b = W["batches"][int(np.argmin(np.abs(bt - B["t"][i])))]; wrong += degs(b[1], z["b_gl"][i][:3, :3]) > .1 or np.linalg.norm(b[2] - z["b_gl"][i][:3, 3]) > .006
        by = dict(zip(W["names"], W["keys"])); right = {}; off, back, n, late = [], [], 0, []
        for i, (nm, kd) in enumerate(zip(z["name"], z["kind"])):
            T = by[nm]; e = degs(T[kd][0], z["gl"][i][:3, :3])
            if z["how"][i] >= 5:
                late.append((e, degs(T[kd][0], T["pic"][0]))); continue            # (by its moment alone: near, and not exact)
            r = right.setdefault(kd, [0, 0, 0]); r[0] += 1
            if z["ok"][i]:
                r[1] += 1; r[2] += e > .1 or np.linalg.norm(z["page"][i] - T["page"]) > .02
                m, _ = read_grid(f"{t}/mended/{nm[:-4]}.{kd}"); w = T[kd + "_want"]; k = (m > 0) & (w > 0); off += list(np.abs(m - w)[k][:200]); back.append(((m > 0) == (w > 0)).mean())
        said = "; ".join(f"{q} {r[0]}, {r[1]}, {r[2]}" for q, r in right.items())
        print(f"  made up: {len(B['good'])} cameras of {len(W['batches'])} batches, {wrong} wrong; grids kept, found, wrong: {said}; the mended grids against today's page's: {pcts(1000 * np.array(off))} mm, {100 * np.mean(back):.1f}% of cells alike")
        late = np.array(late).reshape(-1, 2); print(f"  by their moment alone: {len(late)} more, {pcts(late[:, 0])} deg off (left the old way: {pcts(late[:, 1])})"); assert len(late) >= 5 and np.percentile(late[:, 0], 80) < 4 and np.median(late[:, 0]) < .25 * np.median(late[:, 1]), "the moment alone does not find the camera"
        assert len(B["good"]) > .9 * len(W["batches"]) and wrong == 0 and all(r[1] > .5 * r[0] and r[2] <= (0 if q != "sdepth" else .06 * r[0]) for q, r in right.items()), "the cameras were not got back"
        assert np.median(S["turn"]) > 2.5 and np.median(S["now"]) < .5 * np.median(S["was"]), "the planted lag was not seen"
        assert np.percentile(off, 80) < .004 and np.mean(back) > .96               # (a point on a cell's edge may fall either side of it: whole feet where a wall ends)
        i = int(np.flatnonzero(z["ok"] & (z["kind"] == "rdepth"))[0]); P, zz, cf, c = grid_points((z, i), f"{d}/{z['name'][i][:-4]}.rdepth"); assert len(P) > 2000 and np.allclose(np.linalg.norm(P - z["page"][i], axis=1), read_grid(f"{d}/{z['name'][i][:-4]}.rdepth")[0][c], atol=1e-6)
        k = [q for q in json.load(open(f"{t}/mended/keys-0000.json")) if q.get("re") == 1]; b = batch_of(z, B["good"][0]); assert len(k) > .5 * len(W["names"]) and np.median([q["dturn"] for q in k]) > 2.5 and np.median([q["dms"] for q in k]) > 100 and len(b["xyz"]) >= 10
        # 2. NO LAG: a walk of today's page is left alone, but for the pictures written the old way behind its back
        d = f"{t}/new"; W = _made_up(d, 5, 30., "today"); _, rows, S = run(d, d, f"{t}/new.npz", say=quiet); by = dict(zip(W["names"], W["keys"])); r = [(x["how"] if x["ok"] else 0, by[x["name"]]["old"] and x["kind"] != "depth", x["kind"]) for x in rows]
        new, had, caught, missed, lie = sum(not o for _, o, _ in r), sum(o for _, o, _ in r), sum(o and h in (1, 5) for h, o, _ in r), sum(o and h in (3, 4, 6) for h, o, _ in r), sum(h in (1, 2, 5) and not o for h, o, _ in r)
        print(f"  today's page: of {new} grids in the picture's frame {sum(h in (3, 4, 6) and not o for h, o, _ in r)} said to be, called old {lie}; of {had} written the old way behind its back found {caught}, passed as good {missed}")
        assert sum(h in (3, 4, 6) and not o for h, o, _ in r) > .9 * new and lie == 0 and caught >= .6 * had and missed == 0
        # 3. NOTHING TO FIND: points with an inch of noise on them lie on no cell's ray, and no camera is claimed
        d = f"{t}/noise"; W = _made_up(d, 6, 15., blur=.025); r = run(d, d, f"{t}/noise.npz", say=quiet); ok = int(load(f"{t}/noise.npz")["b_ok"].sum()) if r else 0; gr = int(load(f"{t}/noise.npz")["ok"].sum()) if r else 0
        print(f"  points with an inch of noise: {ok} cameras claimed of {len(W['batches'])}, {gr} grids"); assert ok <= .02 * len(W["batches"]) and gr == 0
        json.dump(dict(engine="webxr"), open(f"{d}/meta.json", "w")); assert run(d, d, f"{t}/web.npz", say=quiet) is None and not os.path.exists(f"{t}/web.npz")
    print(f"tune_lag: ok ({time.time() - t0:.0f} s)")


def main():
    a = sys.argv[1:]
    if "--selftest" in a:
        return selftest()
    if a[:1] == ["--hush"]:
        x, y = hush(a[1]); return print(f"    unlike every moment: {x} pictures whose depth is written empty, {y} more their smoothed depth alone")
    mended = a[a.index("--mend") + 1] if "--mend" in a else None
    a = [x for x in a if not x.startswith("--") and x != mended]
    if len(a) != 3:
        raise SystemExit("tune_lag.py <raw walk dir> <grids dir> <out npz> [--mend <new folder>]  |  --selftest")
    run(a[0], a[1], a[2], mended, beside="--tries" in sys.argv)


if __name__ == "__main__":
    main()
