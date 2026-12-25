#!/usr/bin/env python3
"""WHERE THE WALKS' PHOTOS SEE STRAIGHT THROUGH TO THE SKY, SO NOTHING STANDS THERE (core session, 2026-12-23; docs/TWIN-TUNING.md 6.29).

The owner, 2026-12-23: "draw rays (with some arbitrary cross-sectional area... like 3-6 inch diameter per ray or something like that) that find space that's
definitely open. And use that to determine where trees definitely aren't... That way we can use the unreliable distant depth points of trees to make rough
shapes, then shave them down with the rays which should theoretically work on great distances (especially if blue sky is visible in the background, which works to
infinity)... working purely on sightlines rather than relying on the imprecise and low resolution labels." Tried in November (docs/SCAN-PLAN.md 64, 70) with
cameras read inside out, then with labels a foot wide at 60 ft on walks feet out of line. The walks now lie within inches (walk_graph.py), and the
video twin can say whether a cut was right.

  python -I scan/tools/sky_open.py make <out.npz> <grid dir> --walk <raw walk dir> <photos dir> [--walk ...] [--<knob> <v>]
  python -I scan/tools/sky_open.py judge <open.npz> <evidence dir> <grid dir>
  python -I scan/tools/sky_open.py flat <open.npz> <out.u8> [--wide <m>] [--places <1-3>]      what is open by one rule, for the scorecard to shave by
  python -I scan/tools/sky_open.py layer <out.json> <lidar-built.json> --walk <raw walk dir> <photos dir> ...      for the maps (S4), before the walks are moved
  python -I scan/tools/sky_open.py --selftest

  ON TRIAL, words in TUNE_NEW (2026-12-25, docs/LIDAR-GATES.md; none: to the byte as it was):
    neverasked  where the lidar has no ground, or its file ends, or the map has no lidar at all (layer <out.json> - ...), the walks' own ground serves, and a walk that cannot be set on the lidar's is set on the other walks'; and a cube nobody LOOKED at says so (`unasked`), beside open and never clear, so that the pool does not take
                it for one the sky was seen through (plants-pool.mjs)
    skyroofs    <out>.crown says besides which cubes of the lidar's ROOFS two walks or more each saw clean sky through (`openRoof`; public/shade/fuse.js SKY_OPENS_ROOFS)

  raw walk dir  the walk as the phone sent it, with the onref.json that lays it on the map
  photos dir    key-*.jpg, and key-*.sem / key-*.yk: a label grid only says which COLOUR is sky in that photo, never where the sky ends
  grid dir      `tune-score.mjs grid`'s: the fused model's half-metre squares and metre layers

WHAT IT DOES. 1. In each photo the sky's own colour is fitted as a smooth sheet over the picture (a clear sky pales toward the horizon; an even grey one is flat)
to the inside of what a label calls sky; a pixel is sky when all three colours lie on the sheet, and a little darker is enough not to be: a twig thinner than a
pixel still darkens it. 2. Each spot of the lot is put into each photo by the walk's laid place, and the distance from there to the nearest pixel that is NOT
sky (the photo's own edge too) is turned into metres at that spot's distance, less what the camera may be out by: how wide a clean hole of sky
stands round that spot. ONE photo is enough to say a spot is empty, because the sky is behind everything; how WIDE the hole must be is what keeps a gap between bare
twigs from emptying the crown round it (the owner, 2026-11-24: "it's going to need to think about seeing large enough sections of sky"). So the widest
hole is kept for each spot, from the three best camera places at least half a metre apart, and the width asked for is chosen by the twin (judge).

WHAT IT CANNOT SAY: a spot with a tree, a house or cloud behind it is never called open; nor one under a sky the sheet does not fit (broken cloud). Nothing here
says something STANDS anywhere. The log holds counts, shares and inches; the files are private.
"""
import functools
import json
import math
import os
import re
import sys
import time
import warnings

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

IN, FT = 39.3701, 3.28084
KNOBS = dict(
    near=2.0, far=60.0,         # m from the camera: a spot is asked of a photo between these
    step=0.3,                   # m: photos nearer to one another than this, looking the same way to 5 degrees, are one
    place=0.5,                  # m between two camera places that count as two
    aim=0.35, off=0.10,         # what a camera may be out by: degrees and metres (the laid walks: 3 to 8 in and a few tenths of a degree)
    sd=1.0,                     # and this many times what the solve itself says that moment of the walk may be off (onref.json's sd, m)
    dark=3.5, darkmin=7.0,      # a pixel darker than the sky's sheet by this many of its own scatter, or this many levels, is not sky
    odd=5.0, oddmin=12.0,       # any colour off the sheet by this much is not sky
    piece=6,                    # and a connected piece of a photo's sky with so many of them standing in it goes by itself
    wrong=.02, asked=60,        # a photo is left out when more than this share of the walks' own near points in it (so many at least) stand in what it calls clean sky
    close=5.0,                  # m: a point seen from nearer than this is where it says it is
    level=2.0,                  # degrees: sky lower than this over the horizon is not sky (snow, water, a pale road)
    seeds=150,                  # label cells of sky, inside its edge, that a photo must have
    fit=0.6,                    # of those cells, this share must lie on the sheet, or the photo says nothing
    lens=1.02,                  # the photo's lens longer than the phone says (docs/TWIN-TUNING.md 6.11, as photo_ties.py)
    low=2.0,                    # m over the ground: lower spots are not asked
    leaf=.30, full=0,           # flat: the same for the trees in leaf (0: as wide); full 1: only a cell whose every piece is open, wholly
    wide=.15, places=2,         # flat: a spot is open when a clean hole this wide (m, its radius) stands round it from so many places
    never=.05, looked=12, neverlow=4.6,   # layer (neverlow: m over the ground, 15 ft; lower, something always stands behind and a spot's being never clear says nothing): a cube is NEVER CLEAR when no place of so many that had it in a picture saw a clean hole this wide (m) at any piece of it (docs/TWIN-TUNING.md 6.32)
    jobs=4)
NTOP = 3
NEW = set(re.split(r"[\s,]+", os.environ.get("TUNE_NEW", "")))          # steps on trial (above)


def cuts(v, q=(20, 50, 80), k=1., d=1):
    v = np.asarray(v, float); v = v[np.isfinite(v)]; return " / ".join(f"{x * k:.{d}f}" for x in np.percentile(v, q)) if len(v) else "none"


# ---------------------------------------------------------------- the sky in one photo

def label_sky(stem, yk_sky):
    """The label grids' cells of sky, in the photo's own frame (ny, nx) bool, their edge left out; None with no grid"""
    out = None
    for ext, idx in ((".yk", yk_sky), (".sem", 1)):
        f = stem + ext
        if idx is None or not os.path.exists(f):
            continue
        b = np.fromfile(f, np.uint8)
        if len(b) < 4:
            continue
        nx, ny = int(b[0]) | int(b[1]) << 8, int(b[2]) | int(b[3]) << 8
        if nx < 8 or ny < 8 or len(b) < 4 + nx * ny:
            continue
        s = b[4:4 + nx * ny].reshape(ny, nx) == idx; e = s.copy(); e[1:] &= s[:-1]; e[:-1] &= s[1:]; e[:, 1:] &= s[:, :-1]; e[:, :-1] &= s[:, 1:]
        if out is None:
            out = e
        elif out.shape == e.shape:
            out |= e
    return out


def sheet(x, y):
    return np.stack([np.ones_like(x), x, y, x * x, x * y, y * y], -1)


def sky_of(img, seed, K):
    """img (h, w, 3) u8; seed (ny, nx) bool: cells a label calls sky. -> bool (h, w), or None when no sheet of colour fits what the label calls sky"""
    import cv2
    h, w = img.shape[:2]; ny, nx = seed.shape; j, i = np.nonzero(seed)
    if len(j) < K["seeds"]:
        return None
    I = img.astype(np.float32); small = cv2.resize(I, (nx, ny), interpolation=cv2.INTER_AREA); c = small[j, i]; x, y = (i + .5) / nx * 2 - 1, (j + .5) / ny * 2 - 1; A = sheet(x, y)
    lum = c.mean(1); keep = lum >= np.percentile(lum, 35) - 1e-3                    # (a label's sky holds the twigs before it: the lighter part is the sky itself)
    for _ in range(6):
        if keep.sum() < 40:
            return None
        B, *_ = np.linalg.lstsq(A[keep].astype(float), c[keep].astype(float), rcond=None); r = c - A @ B; m = np.median(r[keep], 0); s = np.maximum(1.4826 * np.median(np.abs(r[keep] - m), 0), 1.)
        new = (np.abs(r - m) < np.maximum(3 * s, 5)).all(1)
        if (new == keep).all():
            break
        keep = new
    if keep.mean() < K["fit"] / 2 or keep.sum() < K["seeds"] * K["fit"]:
        return None
    X, Y = np.meshgrid((np.arange(w) + .5) / w * 2 - 1, (np.arange(h) + .5) / h * 2 - 1); R = I - (sheet(X, Y).reshape(-1, 6) @ B).reshape(h, w, 3).astype(np.float32)
    # the picture's own grain, a pixel at a time, where the sheet holds
    up = cv2.resize(seed.astype(np.uint8), (w, h), interpolation=cv2.INTER_NEAREST).astype(bool); q = R[up]; q = q[np.abs(q).max(1) < 25]
    if len(q) < 500:
        return None
    g = np.maximum(1.4826 * np.median(np.abs(q - np.median(q, 0)), 0), 1.); L = R.mean(2); gl = max(1.4826 * float(np.median(np.abs(q.mean(1) - np.median(q.mean(1))))), .7)
    sky = (np.abs(R) < np.maximum(K["odd"] * g, K["oddmin"])).all(2) & (L > -max(K["dark"] * gl, K["darkmin"]))
    # lone specks of grain are not twigs (a twig is a line): one pixel by itself
    n, lab, st, _ = cv2.connectedComponentsWithStats((~sky).astype(np.uint8), connectivity=8)
    if n > 1:
        one = st[:, cv2.CC_STAT_AREA] <= 1; one[0] = False; one &= True; faint = np.abs(L) < 2.2 * max(K["dark"] * gl, K["darkmin"]); sky |= one[lab] & faint
    # a patch the sheet happens to match but the label never touched is not trusted: only sky joined to the label's own
    n, lab = cv2.connectedComponents(sky.astype(np.uint8), connectivity=4); ok = np.zeros(n, bool); ok[np.unique(lab[up & sky])] = True; ok[0] = False
    return ok[lab]


def hole(sky):
    """Pixels from each to the nearest that is not sky, the picture's edge counted as not"""
    import cv2
    p = np.zeros((sky.shape[0] + 2, sky.shape[1] + 2), np.uint8); p[1:-1, 1:-1] = sky; return np.minimum(cv2.distanceTransform(p, cv2.DIST_L2, 5)[1:-1, 1:-1], 250).astype(np.uint8)


def one_photo(a):
    import cv2
    cv2.setNumThreads(1); path, stem, yk_sky, w, h, K, cam = a; img = cv2.imread(path)
    if img is None or abs(math.log(img.shape[1] / img.shape[0] * h / w)) > .05:
        return None
    s = label_sky(stem, yk_sky)
    if s is None or s.sum() < K["seeds"]:
        return None
    m = sky_of(img, s, K)
    if m is not None:
        m = low_sky(m, *cam, K)
    return None if m is None or m.mean() < .005 else (hole(m), float(m.mean()))


# ---------------------------------------------------------------- the lot asked

@functools.lru_cache(None)
def _kernel():
    from numba import njit, prange

    @njit(parallel=True, fastmath=False, cache=False)
    def ask(E, N, H, C, R, F, WH, off, size, holes, place, near, far, aim, slack, best, seen):
        """For each spot the widest clean hole (m) from the NTOP best camera places, and in how many places it was in the picture at all"""
        n, m = len(E), len(C)
        for a in prange(n):
            cur, curbest, inpic, top = -1, -1., False, np.full(best.shape[1], -1.)
            for b in range(m + 1):
                if b == m or place[b] != cur:
                    if inpic:
                        seen[a] += 1
                    if curbest > 0:
                        v = curbest
                        for t in range(len(top)):
                            if v > top[t]:
                                v, top[t] = top[t], v
                    curbest, inpic = -1., False
                    if b == m:
                        break
                    cur = place[b]
                dx, dy, dz = E[a] - C[b, 0], N[a] - C[b, 1], H[a] - C[b, 2]; d2 = dx * dx + dy * dy + dz * dz
                if d2 < near * near or d2 > far * far:
                    continue
                z = R[b, 0, 2] * dx + R[b, 1, 2] * dy + R[b, 2, 2] * dz
                if z < .5 * near:
                    continue
                u = F[b, 0] * (R[b, 0, 0] * dx + R[b, 1, 0] * dy + R[b, 2, 0] * dz) / z + F[b, 2]; v = F[b, 1] * (R[b, 0, 1] * dx + R[b, 1, 1] * dy + R[b, 2, 1] * dz) / z + F[b, 3]
                if not (0 <= u < WH[b, 0] and 0 <= v < WH[b, 1]):
                    continue
                inpic = True; h, w = size[b, 0], size[b, 1]; i, j = min(int(u * w / WH[b, 0]), w - 1), min(int(v * h / WH[b, 1]), h - 1); px = holes[off[b] + j * w + i]
                if px <= 1:
                    continue
                d = math.sqrt(d2); r = (px - 1.) * WH[b, 0] / w * z / F[b, 0] - slack[b] - aim * d
                if r > curbest:
                    curbest = r
            for t in range(len(top)):
                best[a, t] = top[t]
    return ask


def cameras(raw, photos, K):
    """photo_ties.read_walk's cameras, every photo of them on the map -> id, C (n,3) e n h, R (n,3,3) camera to map, lens, wh, the photos' files"""
    import photo_ties as PT
    W = PT.read_walk(raw, photos, "-", dict(PT.KNOBS if hasattr(PT, "KNOBS") else {}, step=K["step"], longer=K["lens"])); n = len(W["t"])
    if not n:
        return dict(id=W["id"], n=0)
    ok = np.isfinite(W["place"]).all(1); R = np.zeros((n, 3, 3))
    for i in np.flatnonzero(ok):
        a = W["turn"][i]; Z = np.array([[math.cos(a), -math.sin(a), 0], [math.sin(a), math.cos(a), 0], [0, 0, 1.]]); R[i] = Z @ W["R"][i]
    return dict(id=W["id"], n=int(ok.sum()), of=W["n"], C=W["place"][ok], R=R[ok], F=W["lens"][ok], WH=W["wh"][ok], files=[W["jobs"][i][0] for i in np.flatnonzero(ok)], size=W["size"][ok], t=W["t"][ok], sd=sure_of(raw, W["t"][ok]))


def sure_of(raw, t):
    """What the solve says each moment of the walk may be off by (m; 0 where it does not say)"""
    try:
        w = json.load(open(os.path.join(raw, "onref.json"))).get("windows") or []
    except (OSError, ValueError):
        w = []
    w = sorted((x["t"], x["sd"]) for x in w if x.get("sd") is not None and x.get("t") is not None)
    return np.interp(t, *zip(*w)) if w else np.full(len(t), .4)        # (laid by its corners or the old reference: 8 to 20 in off, 6.10)


def own_ground(raw):
    """The ground the phone saw, where the map has it, in the walk's own heights -> e, n, h (m); None with next to none of it"""
    return ground_offset(raw, None)


def ground_offset(raw, ground):
    """What a walk's heights on the map want added to be the lidar's own metres: the middle over the ground the phone saw. ground: (e, n) -> metres, nan none"""
    import tune_lag as TL
    import walk_graph as WG
    a = [np.fromfile(p, "<f4")[:os.path.getsize(p) // 24 * 6].reshape(-1, 6) for p in TL._parts(raw, "cloud", "bin")]
    if not a:
        return None
    a = np.concatenate(a).astype(float); a = a[np.isfinite(a).all(1)]; a = a[np.abs(a[:, 3] - a[:, 5]) < .12]; a = a[:: max(1, len(a) // 60000)]
    if len(a) < 200:
        return None
    W = dict(raw=raw); M = WG.today(W, a[:, 1]); up = WG.heights(W, a[:, 1]); up = np.zeros(len(a)) if up is None else up; c, s = np.cos(M[:, 0]) * M[:, 3], np.sin(M[:, 0]) * M[:, 3]; x, y = a[:, 2], -a[:, 4]
    e, n, h = c * x - s * y + M[:, 1], s * x + c * y + M[:, 2], a[:, 3] * M[:, 3] + up
    if ground is None:
        k = np.isfinite(e + n + h); return e[k], n[k], h[k]
    d = ground(e, n) - h; d = d[np.isfinite(d)]
    return (float(np.median(d)), float(np.percentile(np.abs(d - np.median(d)), 80))) if len(d) > 200 else None


def squares_of(e, n, h):
    """Ground points as one ground: the middle of each 2 ft square's -> the squares (k, 2), their heights (k,)"""
    ij = np.floor(np.stack([e, n], 1) / SQ_M).astype(np.int64); o = np.lexsort((h, ij[:, 1], ij[:, 0])); ij, h = ij[o], h[o]; s = np.flatnonzero(np.r_[True, (np.diff(ij, axis=0) != 0).any(1)]) if len(ij) else np.zeros(0, int); m = np.diff(np.r_[s, len(ij)]); return ij[s], .5 * (h[s + (m - 1) // 2] + h[s + m // 2])


def offsets_of(walks, ground, say=print):
    """(neverasked) HOW HIGH EACH WALK STANDS, WITH OR WITHOUT THE LIDAR: by the lidar's ground where the walk saw enough of it, as ever; else by the ground of the walks already set; else, for walks laid on one another (walk_graph.py gives them one height),
    by the others laid with it. With no lidar the first walk's own heights are the zero. A walk none of that reaches stands at no known height and is left out, as before -> a list of (offset, 80% within) or None, and all their ground (e, n, h)"""
    import walk_graph as WG
    own = [own_ground(raw) for raw, _ in walks]; off = [ground_offset(raw, ground) for raw, _ in walks]; laid = [WG.heights(dict(raw=raw), np.zeros(1)) is not None for raw, _ in walks]; name = lambda i: os.path.basename(os.path.normpath(walks[i][0])).replace("raw-", "")  # noqa: E731
    if not any(off):
        i = next((i for i in sorted(range(len(walks)), key=lambda i: not laid[i]) if own[i] is not None), None)
        if i is None:
            return off, None
        off[i] = (0., 0.); say(f"  walk {name(i)}: no ground of the lidar's under any walk: this one's own heights are the zero")
    while True:
        at = [np.stack([*own[i][:2], own[i][2] + off[i][0]]) for i in range(len(walks)) if off[i] and own[i] is not None]; have = np.concatenate(at, 1) if at else None; new = False
        if have is not None:
            sq, z = squares_of(*have); key = sq[:, 0] * 4_000_037 + sq[:, 1]; order = np.argsort(key); key, z = key[order], z[order]

            def there(e, n):
                q = np.floor(e / SQ_M).astype(np.int64) * 4_000_037 + np.floor(n / SQ_M).astype(np.int64); j = np.clip(np.searchsorted(key, q), 0, len(key) - 1); return np.where(key[j] == q, z[j], np.nan)
            for i, (raw, _) in enumerate(walks):
                if not off[i] and (o := ground_offset(raw, there)) is not None:
                    off[i], new = o, True; say(f"  walk {name(i)}: not over the lidar's ground: set on the other walks', 80% within {o[1] * IN:.0f} in")
        if not new:
            break
    base = [off[i][0] for i in range(len(walks)) if off[i] and laid[i]]
    for i in range(len(walks)):
        if not off[i] and laid[i] and base:
            off[i] = (float(np.median(base)), 0.); say(f"  walk {name(i)}: over nobody else's ground: at the height of the walks it was laid on")
            if own[i] is not None:
                have = np.concatenate([have, np.stack([*own[i][:2], own[i][2] + off[i][0]])], 1)
    return off, have


def near_points(raw, up, K):
    """The walk's own points off the ground, seen from near, on the map -> (n, 3) e n h, one a 6 in cube"""
    import tune_lag as TL
    import walk_graph as WG
    a = [np.fromfile(p, "<f4")[:os.path.getsize(p) // 24 * 6].reshape(-1, 6) for p in TL._parts(raw, "cloud", "bin")]; t = [np.fromfile(p, "<f4")[:os.path.getsize(p) // 40 * 10].reshape(-1, 10) for p in TL._parts(raw, "track", "bin")]
    a, t = np.concatenate(a).astype(float), np.concatenate(t).astype(float); a = a[np.isfinite(a).all(1)]; t = t[np.isfinite(t[:, :5]).all(1)]; t = t[np.argsort(t[:, 0], kind="stable")]
    cam = np.stack([np.interp(a[:, 0], t[:, 0], t[:, i]) for i in (2, 3, 4)], 1); d = np.linalg.norm(a[:, 2:5] - cam, axis=1); a = a[(d < K["close"]) & (d > .3) & (a[:, 3] - a[:, 5] > .5)]
    if len(a) < 100:
        return np.zeros((0, 3))
    W = dict(raw=raw); M = WG.today(W, a[:, 1]); z = WG.heights(W, a[:, 1]); z = np.zeros(len(a)) if z is None else z; c, s = np.cos(M[:, 0]) * M[:, 3], np.sin(M[:, 0]) * M[:, 3]
    P = np.stack([c * a[:, 2] + s * a[:, 4] + M[:, 1], s * a[:, 2] - c * a[:, 4] + M[:, 2], a[:, 3] * M[:, 3] + z + up], 1); P = P[np.isfinite(P).all(1)]
    _, i = np.unique(np.floor(P / .15).astype(int), axis=0, return_index=True); return P[i]


def in_photo(P, C, R, F, WH, hole_, K, slack):
    """Points in one photo: which are in the picture (2 m to 40 off), and how wide a clean hole of sky (m) each stands in"""
    d = P - C; z = d @ R[:, 2]; r = np.linalg.norm(d, axis=1); k = np.flatnonzero((z > 1) & (r > K["near"]) & (r < 40)); q = d[k] @ R[:, :2] / z[k][:, None]; u, v = q[:, 0] * F[0] + F[2], q[:, 1] * F[1] + F[3]
    m = (u >= 0) & (u < WH[0]) & (v >= 0) & (v < WH[1]); k, u, v = k[m], u[m], v[m]; h, w = hole_.shape; px = hole_[np.minimum((v * h / WH[1]).astype(int), h - 1), np.minimum((u * w / WH[0]).astype(int), w - 1)].astype(float)
    return k, np.where(px > 1, (px - 1) * WH[0] / w * z[k] / F[0] - slack - math.radians(K["aim"]) * r[k], -1.)


def low_sky(sky, R, F, WH, K):
    """The sky with what lies under the horizon taken out: the ray's own height over level"""
    h, w = sky.shape; x, y = np.meshgrid((np.arange(w) + .5) * WH[0] / w, (np.arange(h) + .5) * WH[1] / h); dx, dy = (x - F[2]) / F[0], (y - F[3]) / F[1]
    up = (R[2, 0] * dx + R[2, 1] * dy + R[2, 2]) / np.sqrt(dx * dx + dy * dy + 1); return sky & (up > math.sin(math.radians(K["level"])))


def spots(G, K, sub=2):
    """The middles of the pieces a cell of the grid is cut into (sub x sub across, 2 sub up: quarter-metre cubes for sub 2) of the cells low m or more over the ground.
    -> cell index (flat), E, N, H"""
    h, w, nz = G["h"], G["w"], G["nz"]; r, c, l = np.meshgrid(np.arange(h), np.arange(w), np.arange(nz), indexing="ij"); top = G["z0"] + (l + 1) * G["dz"]; g = np.where(np.isfinite(G["ground"]), G["ground"], np.inf)[:, :, None]
    k = np.flatnonzero((top - g >= K["low"]).ravel()); rr, cc, ll = np.unravel_index(k, (h, w, nz)); o = (np.arange(sub) + .5) / sub - .5; u = (np.arange(2 * sub) + .5) / (2 * sub)
    oy, ox, oz = np.meshgrid(o, o, u, indexing="ij"); ox, oy, oz = ox.ravel() * .5, oy.ravel() * .5, oz.ravel() * G["dz"]; m = len(ox)
    return k, (G["east"][cc][:, None] + ox).ravel(), (G["north"][rr][:, None] + oy).ravel(), (G["z0"] + ll[:, None] * G["dz"] + oz).ravel(), m


def gather(walks, ground, K, say, t0):
    """Every photo of the walks whose sky can be read and that the walks' own near points do not speak against, its camera on the map in the lidar's own heights.
    ground: (e, n) -> the lidar's ground, m. -> [(C, R, F, WH, place, hole map, slack)] by place"""
    from concurrent.futures import ProcessPoolExecutor
    P = []; pid = 0; own = []; set_ = dict(zip([raw for raw, _ in walks], offsets_of(walks, ground, say)[0])) if "neverasked" in NEW else None; whose = -1
    for raw, photos in walks:
        whose += 1
        W = cameras(raw, photos, K)
        if not W["n"]:
            say(f"  walk {W['id']}: no photo of it on the map"); continue
        off = ground_offset(raw, ground) if set_ is None else set_[raw]
        if off is None:
            say(f"  walk {W['id']}: its ground could not be set on the lidar's{'' if set_ is None else ', nor on any other walk'}: left out"); continue
        W["C"][:, 2] += off[0]; own.append(near_points(raw, off[0], K)); yk = None
        for d in (photos, raw):
            f = os.path.join(d, "yard-kinds.json")
            if os.path.exists(f):
                kinds = json.load(open(f)); kinds = kinds.get("kinds", kinds) if isinstance(kinds, dict) else kinds; yk = list(kinds).index("sky") if "sky" in list(kinds) else None
        jobs = [(f, f.rsplit(".", 1)[0], yk, int(W["WH"][i, 0]), int(W["WH"][i, 1]), K, (W["R"][i], W["F"][i], W["WH"][i])) for i, f in enumerate(W["files"])]
        with ProcessPoolExecutor(int(K["jobs"])) as ex:
            got = list(ex.map(one_photo, jobs, chunksize=8))
        k = [i for i, g in enumerate(got) if g is not None]; last = None; pl = np.zeros(len(W["C"]), int)
        for i in range(len(W["C"])):
            if last is None or np.linalg.norm(W["C"][i] - last) > K["place"]:
                pid += 1; last = W["C"][i]
            pl[i] = pid
        pid += 1
        say(f"  walk {W['id']}: {W['of']} photos, {W['n']} on the map and apart; the sky's colour found in {len(k)}, {cuts([100 * got[i][1] for i in k], d=0)}% of the picture (20 / 50 / 80%); its ground set on the lidar's, 80% within {off[1] * IN:.0f} in")
        for i in range(len(W["C"])):
            P.append((W["C"][i], W["R"][i], W["F"][i], W["WH"][i], pl[i], got[i][0] if got[i] is not None else None, K["off"] + K["sd"] * W["sd"][i], *((whose,) if "skyroofs" in NEW else ())))      # (last: which walk's, for openRoof)
    P = [p for p in P if p[5] is not None]; own = np.concatenate(own) if own else np.zeros((0, 3)); keep, bad, share, cut = [], 0, [], 0
    for p in P:                     # A PHOTO THE WALKS' OWN NEAR POINTS SPEAK AGAINST: something else taken for sky, or its camera is not where it says
        # (what the walk's own place may be off by is left out of this: the points and the photo are off together)
        k, r = in_photo(own, *p[:4], p[5], K, K["off"]); w = float(np.mean(r >= .1)) if len(k) >= K["asked"] else np.nan; share.append(w)
        if len(k) and not w > K["wrong"] and (r >= .1).sum() >= K["piece"]:       # one PIECE of its sky holds them: a bright wall beside a true sky. That piece goes
            import cv2
            n, lab = cv2.connectedComponents((p[5] > 0).astype(np.uint8), connectivity=4); d = own[k[r >= .1]] - p[0]; q = d @ p[1]; u, v = q[:, 0] / q[:, 2] * p[2][0] + p[2][2], q[:, 1] / q[:, 2] * p[2][1] + p[2][3]
            i, j = np.clip((u * lab.shape[1] / p[3][0]).astype(int), 0, lab.shape[1] - 1), np.clip((v * lab.shape[0] / p[3][1]).astype(int), 0, lab.shape[0] - 1); c = np.bincount(lab[j, i], minlength=n); c[0] = 0; drop = c >= K["piece"]
            if drop.any():
                cut += int(drop.sum()); h = p[5].copy(); h[drop[lab]] = 0; p = (*p[:5], h, *p[6:])
        if w > K["wrong"]:
            bad += 1
        else:
            keep.append(p)
    s = np.array(share); say(f"[{time.time() - t0:4.0f} s] EACH PHOTO AGAINST {len(own):,} OF THE WALKS' OWN NEAR POINTS: {np.isfinite(s).sum()} of {len(P)} had {K['asked']:.0f} or more in the picture; standing in its clean sky {cuts(100 * s, (50, 80, 90, 95))}% of them (50 / 80 / 90 / 95% of the photos); {bad} photos over {100 * K['wrong']:.0f}% left out, and {cut} pieces of sky in others that {K['piece']:.0f} or more stand in.")
    keep.sort(key=lambda p: p[4]); return keep


def ask_all(P, E, N, H, K):
    """How wide a clean hole of sky (m) stands round each spot, from its three best places; and in how many places it was in a picture at all"""
    C, R, F, WH, pl = (np.array([p[i] for p in P], float) for i in range(5)); size = np.array([p[5].shape for p in P], np.int64); off = np.r_[0, np.cumsum(size[:, 0] * size[:, 1])[:-1]].astype(np.int64)
    best, seen = np.zeros((len(E), NTOP), np.float32), np.zeros(len(E), np.int32)
    _kernel()(E, N, H, C, R, F, WH, off, size, np.concatenate([p[5].ravel() for p in P]), pl.astype(np.int64), K["near"], K["far"], math.radians(K["aim"]), np.array([p[6] for p in P], float), best, seen); return best, seen


def make(out, grid, walks, K, say=print):
    import tune_evidence as TE
    t0 = time.time(); G = TE.read_grid(grid); e0, n0 = G["east"][0], G["north"][0]; de, dn = (G["east"][-1] - e0) / (G["w"] - 1), (G["north"][-1] - n0) / (G["h"] - 1)

    def ground(e, n):
        c, r = np.round((e - e0) / de).astype(int), np.round((n - n0) / dn).astype(int); ok = (c >= 0) & (r >= 0) & (c < G["w"]) & (r < G["h"]); v = np.full(len(e), np.nan); v[ok] = G["ground"][r[ok], c[ok]]; return v
    P = gather(walks, ground, K, say, t0)
    if not P:
        say("NO PHOTO HAS A SKY THAT CAN BE READ: nothing made."); return None
    k, E, N, H, m = spots(G, K); say(f"[{time.time() - t0:4.0f} s] {len(P):,} photos from {len({p[4] for p in P}):,} places; {len(E):,} quarter-metre spots over {K['low'] * FT:.0f} ft asked.")
    best, seen = ask_all(P, E, N, H, K)
    np.savez_compressed(out, v=1, cells=k.astype(np.int32), pieces=m, best=best.reshape(len(k), m, NTOP).astype(np.float16), seen=np.minimum(seen.reshape(len(k), m).max(1), 65535).astype(np.uint16), shape=[G["h"], G["w"], G["nz"]], knobs=json.dumps(K))
    b = best[:, 0]; say(f"[{time.time() - t0:4.0f} s] SPOTS IN SOME PHOTO {100 * np.mean(seen > 0):.0f}%; with a clean hole of sky round them of 3 in or more in radius {100 * np.mean(b >= .076):.1f}%, 6 in {100 * np.mean(b >= .152):.1f}%, 1 ft {100 * np.mean(b >= .305):.1f}%, 2 ft {100 * np.mean(b >= .61):.1f}%.")
    return best


# ---------------------------------------------------------------- for the maps

SQ_M, LAYER_M, FROM_M, LAYERS = .6096, 1., 2., 40          # the layer's squares (2 ft), and its metre layers from 2 m over the lidar's ground up to 42


def crown_tops(b):
    """The lidar file's crown heights (lidar-built.mjs vtops: decimetres in a byte, 254 at the most) -> metres; one that fills the byte is that tall OR TALLER, so it is asked about to the top of the layer. (Until 2026-12-24 it was taken for 25.4 m, and nothing of a tree over 87 ft was ever shaved by the sky.)"""
    return np.where(b >= 254, FROM_M + LAYERS * LAYER_M, b / 10.)


ROUND_M = 30.              # (neverasked) m round the walks' cameras that the layer covers whatever the lidar's file does: the far trees are read to 25
FAR_GROUND_M = .5          # (neverasked) the nearest ground known serves a square no farther off than the yard's own slope may part them by this: 33 ft along a bank of 1 in 5 is 6 ft, and the sky over the trees' tops would be taken for sky through them


def past_the_lidar(zg, I0, J0, have):
    """(neverasked) The ground under the squares the lidar has none for: the walks' own where they saw it, else the nearest ground known; the lidar's stays wherever it is, for every reader of this layer counts its heights from there -> zg with no hole, how many squares are the walks',
    how many the nearest's, where any of it is known near enough (FAR_GROUND_M: beyond that no
    height over the ground can be said, so nothing is called open and nothing cut), and how far that is, m"""
    from scipy import ndimage
    z = zg.copy(); H, W = z.shape; own = 0
    if have is not None:
        sq, h = squares_of(*have); c, r = sq[:, 0] - I0, sq[:, 1] - J0; k = (c >= 0) & (r >= 0) & (c < W) & (r < H); c, r, h = c[k], r[k], h[k]; k = ~np.isfinite(z[r, c]); z[r[k], c[k]] = h[k]; own = int(k.sum())
    no = ~np.isfinite(z); known, reach = ~no, 0.
    if no.any() and not no.all():
        s = np.concatenate([np.abs(z[8:] - z[:-8]).ravel(), np.abs(z[:, 8:] - z[:, :-8]).ravel()]) / (8 * SQ_M); s = s[np.isfinite(s)]; reach = FAR_GROUND_M / max(float(np.percentile(s, 80)) if len(s) >= 20 else .1, .01)      # (how steep the yard is, over 16 ft)
        d, i = ndimage.distance_transform_edt(no, return_indices=True); z = z[i[0], i[1]]; known = d * SQ_M <= reach
    return z, own, int((no & known).sum()), known, reach


def layer(out, lidar_json, walks, K, say=print):
    """What the photos see straight through, for plants-pool.mjs (the walks' plants cut by it) and for the fusing (the lidar's crowns): <out>: every square; <out>.crown: only
    where the lidar has a crown and no higher than a layer over it, for the map's record. Bits, a square's layers from the lowest, open first for the trees bare, then in leaf"""
    import base64
    import zlib
    t0 = time.time(); far_ = "neverasked" in NEW; L = json.load(open(lidar_json)) if not far_ or os.path.exists(lidar_json) else {}
    if far_ and not L.get("ground"):               # a map with no lidar, or a file of it with no ground: a square foot of nothing, which the walks' own ground and rectangle fill
        z_ = lambda b: base64.b64encode(zlib.compress(b)).decode(); say("  no lidar ground here: the walks' own serves"); L = dict(w=1, h=1, cellM=.3048, i0=0, j0=0, groundBaseM=0, ground=z_(b"\x00\x80"), vtops=z_(b"\0"), kinds=z_(b"\0"), tops=z_(b"\0"), none=True)  # noqa: E731
    w, h, cm = L["w"], L["h"], L["cellM"]; dec = lambda k, t: np.frombuffer(zlib.decompress(base64.b64decode(L[k])), t).reshape(h, w)  # noqa: E731
    g = dec("ground", "<i2").astype(float); g[g == -32768] = np.nan; g = g / 100 + L["groundBaseM"]; vt = crown_tops(dec("vtops", np.uint8))

    def ground(e, n):
        c, r = np.floor(e / cm).astype(int) - L["i0"], np.floor(n / cm).astype(int) - L["j0"]; ok = (c >= 0) & (r >= 0) & (c < w) & (r < h); v = np.full(len(e), np.nan); v[ok] = g[r[ok], c[ok]]; return v
    for f in (out, out + ".crown"):
        if os.path.exists(f):
            os.remove(f)
    P = gather(walks, ground, K, say, t0)
    if not P:
        say("OPEN SKY: no photo has a sky that can be read; nothing is shaved."); return False
    I0, J0 = L["i0"] // 2, L["j0"] // 2; W, H = (L["i0"] + w - 1) // 2 - I0 + 1, (L["j0"] + h - 1) // 2 - J0 + 1
    if far_:                                       # the lidar's rectangle and the walks', together
        x = np.array([p[0][:2] for p in P]); a, b = np.floor((x.min(0) - ROUND_M) / SQ_M).astype(int), np.floor((x.max(0) + ROUND_M) / SQ_M).astype(int); i, j = (a[0], a[1]) if L.get("none") else (min(I0, a[0]), min(J0, a[1])); W, H = (b[0] - i + 1, b[1] - j + 1) if L.get("none") else (max(I0 + W - 1, b[0]) - i + 1, max(J0 + H - 1, b[1]) - j + 1); I0, J0, W, H = int(i), int(j), int(W), int(H)
    r, c = np.mgrid[0:H, 0:W]; e, n = (I0 + c + .5) * SQ_M, (J0 + r + .5) * SQ_M
    if far_:
        with warnings.catch_warnings():            # (squares with no ground of the lidar's are what this is about)
            warnings.simplefilter("ignore", RuntimeWarning); zg = np.nanmedian([ground((e + a * cm / 2).ravel(), (n + b * cm / 2).ravel()) for a in (-1, 1) for b in (-1, 1)], 0).reshape(H, W)
        zg, ours, nearest, known, reach = past_the_lidar(zg, I0, J0, offsets_of(walks, ground, lambda s: None)[1])
    else:
        zg = np.nanmedian([ground((e + a * cm / 2).ravel(), (n + b * cm / 2).ravel()) for a in (-1, 1) for b in (-1, 1)], 0).reshape(H, W)
    C = np.array([p[0] for p in P])
    near = np.zeros((H, W), bool)
    for x, y, _ in C[:: max(1, len(C) // 400)]:
        near |= np.hypot(e - x, n - y) < K["far"]
    if far_:
        near &= known                              # (the rest stays unasked)
    q = np.flatnonzero((near & np.isfinite(zg)).ravel()); o = (np.arange(2) + .5) / 2 - .5; u = (np.arange(4) + .5) / 4; oy, ox, oz = (v.ravel() for v in np.meshgrid(o * SQ_M, o * SQ_M, u * LAYER_M, indexing="ij")); m = len(ox); lay = FROM_M + LAYER_M * np.arange(LAYERS)
    openb, openl, never = (np.zeros((H * W, LAYERS), bool) for _ in range(3)); asked = 0; un = np.ones((H * W, LAYERS), bool) if far_ else None
    for part in np.array_split(q, max(1, len(q) // 12000)):
        E = np.broadcast_to(e.ravel()[part][:, None, None] + ox, (len(part), LAYERS, m)); N = np.broadcast_to(n.ravel()[part][:, None, None] + oy, E.shape); Z = zg.ravel()[part][:, None, None] + lay[None, :, None] + oz
        b, n_ = ask_all(P, E.ravel(), N.ravel(), np.ascontiguousarray(Z).ravel(), K); never[part] = (b[:, 0].reshape(len(part), LAYERS, m).max(2) < K["never"]) & (n_.reshape(len(part), LAYERS, m).max(2) >= K["looked"])
        if far_:                                   # somebody looked: from places enough, or clear sky was seen at a piece of it
            un[part] = (n_.reshape(len(part), LAYERS, m).max(2) < K["looked"]) & (b[:, 0].reshape(len(part), LAYERS, m).max(2) < K["never"])
        b = b[:, int(K["places"]) - 1].reshape(len(part), LAYERS, m).min(2); openb[part] = b >= K["wide"]; openl[part] = b >= (K["leaf"] or K["wide"]); asked += b.size
    never[:, lay < K["neverlow"]] = False
    if far_:
        un[:, lay < K["neverlow"]] = False
    roof = roofs_seen_through(P, L, dec, e, n, zg, near, I0, J0, ox, oy, oz, lay, K) if "skyroofs" in NEW else None
    top = np.zeros((H, W)); rr, cc = np.nonzero(vt); np.maximum.at(top, ((rr + L["j0"]) // 2 - J0, (cc + L["i0"]) // 2 - I0), vt[rr, cc]); from scipy import ndimage; top = ndimage.maximum_filter(top, 3); crown = (lay[None] < top.ravel()[:, None] + LAYER_M) & (top.ravel()[:, None] > 0)

    def doc(a, b):
        enc = lambda x: base64.b64encode(zlib.compress(np.packbits(x, axis=1, bitorder="little").tobytes(), 9)).decode()  # noqa: E731
        return dict(v=1, cellM=SQ_M, i0=int(I0), j0=int(J0), w=int(W), h=int(H), fromM=FROM_M, layerM=LAYER_M, layers=LAYERS, enc="zlib+base64", open=enc(a), openLeaf=enc(b), photos=len(P), hole=[K["wide"], K["leaf"] or K["wide"], K["places"]],
                    what="the air the walks' photos see straight through to the sky, so nothing stands there (sky_open.py): bits, a byte's lowest first, 5 bytes a square, rows south to north, a bit a metre layer from fromM over the lidar's ground; openLeaf the same asked of a wider hole, for the trees in leaf")
    enc = lambda x: base64.b64encode(zlib.compress(np.packbits(x, axis=1, bitorder="little").tobytes(), 9)).decode()  # noqa: E731
    for f, d in ((out, dict(doc(openb, openl), never=enc(never), **(dict(unasked=enc(un), unaskedFrom=K["neverlow"]) if far_ else {}))), (out + ".crown", dict(doc(openb & crown, openl & crown), **(dict(openRoof=enc(roof[0]), roofWalks=2) if roof else {})))):      # (never: for far plant on trial only, plants-pool.mjs --far; not in the map's record)
        json.dump(d, open(f, "w"))
    if far_:
        say(f"  WHERE NOBODY LOOKED (on trial, neverasked): {100 * un[q][:, lay >= K['neverlow']].mean():.0f}% of the cubes over {K['neverlow'] * FT:.0f} ft within {K['far'] * FT:.0f} ft of the photos were asked of too few places and say nothing; the ground under {ours:,} squares of 2 ft is the walks' own and under {nearest:,} the nearest known, for the lidar has none there; {int((~known).sum()):,} squares have none within {reach * FT:.0f} ft, as steep as this yard is, and say nothing.")
    if roof:
        say(f"  THE LIDAR'S ROOFS (on trial, skyroofs): of {roof[1]:,} squares of 2 ft with a roof or a shed in the photos' reach, {int(roof[0].any(1).sum()):,} have a cube two walks or more each saw clean sky through ({int(roof[0].sum()):,} cubes).")
    say(f"OPEN SKY: {len(P):,} photos from {len({p[4] for p in P}):,} places see straight through {100 * openb[q].mean():.0f}% of the air {FROM_M * FT:.0f}-{(FROM_M + LAYERS * LAYER_M) * FT:.0f} ft up within {K['far'] * FT:.0f} ft of them; of the lidar's crowns {int((openb & crown & (lay[None] < top.ravel()[:, None])).sum()):,} of {int((crown & (lay[None] < top.ravel()[:, None])).sum()):,} cubes of 2 ft by 3.3 ft stand in it; for the map's record {os.path.getsize(out + '.crown') / 1e3:.0f} KB ({time.time() - t0:.0f} s).")
    return True


def roofs_seen_through(P, L, dec, e, n, zg, near, I0, J0, ox, oy, oz, lay, K):
    """(skyroofs) THE SKY SEEN THROUGH WHAT THE LIDAR CALLS A ROOF OR A SHED (its kinds 1 and 4): a house taken down since the flight has nothing where its roof was. The crowns' layer leaves those squares out, and one walk's word is not enough to open a roof (its place may be off, or a pale wall read as sky):
    a cube is open when TWO WALKS OR MORE, each by its own photos, saw a clean hole of `wide` at every piece of it. From the layers' foot to a layer over the roof -> bits (H * W, LAYERS), how many squares were asked"""
    H, W = zg.shape; kd, tp = dec("kinds", np.uint8), dec("tops", np.uint8); rr, cc = np.nonzero(((kd == 1) | (kd == 4)) & (tp > 0)); top = np.zeros((H, W)); np.maximum.at(top, ((rr + L["j0"]) // 2 - J0, (cc + L["i0"]) // 2 - I0), crown_tops(tp[rr, cc]))
    q = np.flatnonzero((near & np.isfinite(zg) & (top > 0)).ravel()); said = np.zeros((H * W, LAYERS), np.int16); m = len(ox); by = {}
    for p in P:
        by.setdefault(p[7], []).append(p)
    for part in np.array_split(q, max(1, len(q) // 12000)) if len(q) else ():
        a, l = np.nonzero(lay[None] < top.ravel()[part][:, None] + LAYER_M); E, N, Z = e.ravel()[part][a][:, None] + ox, n.ravel()[part][a][:, None] + oy, zg.ravel()[part][a][:, None] + lay[l][:, None] + oz
        for one in by.values() if len(a) else ():
            said[part[a], l] += ask_all(one, E.ravel(), N.ravel(), Z.ravel(), K)[0][:, 0].reshape(-1, m).min(1) >= K["wide"]
    return said >= 2, len(q)


# ---------------------------------------------------------------- judged by the twin

BANDS = (0, 8, 15, 30, 60, 1e9)
BAND = lambda b: f"{BANDS[b]:.0f}-{BANDS[b + 1]:.0f} ft" if BANDS[b + 1] < 1e8 else f"over {BANDS[b]:.0f} ft"  # noqa: E731
WIDE = (.05, .1, .15, .2, .3, .45, .6, .9)


def judge(path, ev, grid, say=print, lockbox=False):
    import tune_evidence as TE
    G = TE.read_grid(grid); z = np.load(path); k, best = z["cells"], z["best"].astype(np.float32); n = G["h"] * G["w"] * G["nz"]; rd = lambda f, t: np.fromfile(os.path.join(ev, f), t)  # noqa: E731
    V, flip, fold = rd("ev-verdict.u8", np.uint8), rd("ev-flip.u8", np.uint8), rd("ev-fold.u8", np.uint8); assert len(V) == n and len(fold) == G["h"] * G["w"]
    col = k // G["nz"]; use = (fold[col] != 3) | lockbox; hgt = (G["z0"] + (k % G["nz"] + .5) * G["dz"] - G["ground"].ravel()[col]) * FT; band = np.digitize(hgt, BANDS) - 1; v, sure = V[k], flip[k] == 0; out = {}
    say("A SPOT IS OPEN when a clean hole of sky so wide stands round it. Of the half-metre cells the twin is sure of: SOMETHING STANDS IN IT (a false cut if its every piece is called open; in brackets half its pieces), and EMPTY (found); and of the cells it does not know.")
    for top in (0, 1, 2):
        say(f" seen so from {top + 1} camera place{'s' if top else ''}:")
        for r in WIDE:
            o = best[:, :, top] >= r; every, half = o.all(1), o.mean(1) >= .5; row = []
            for b in [None, *range(len(BANDS) - 1)]:
                m = use & ((band == b) if b is not None else True); a, e, u = m & sure & ((v == 1) | (v == 2)), m & sure & (v == 3), m & (v == 0); f = lambda s, w: f"{100 * w[s].mean():.1f}%" if s.sum() >= 30 else "-"  # noqa: E731
                out[f"{top}:{r}:{b}"] = [int(a.sum()), int(every[a].sum()), int(half[a].sum()), int(e.sum()), int(every[e].sum()), int(half[e].sum()), int(u.sum()), int(every[u].sum())]
                if b is None or a.sum() + e.sum() >= 60:
                    row.append(f"{'all' if b is None else BAND(b)} {f(a, every)} ({f(a, half)}) of {a.sum():,} | {f(e, every)} of {e.sum():,}" + (f" | not known {f(u, every)} of {u.sum():,}" if b is None else ""))
            say(f"   {r * IN:4.0f} in: " + "; ".join(row))
    return out


# ---------------------------------------------------------------- made-up photos

def made(seed=3, cloud=False, tilt=.25, slip=.08):
    """A yard of bare trees, a hedge, a white house and a lone pole, drawn as photos; -> photos' cameras (true and as told), pictures, labels, the truth asked at spots"""
    import cv2
    g = np.random.default_rng(seed); seg = []
    for t in range(9):                                              # bare trees: a trunk, limbs, twigs down to a quarter inch
        x, y = g.uniform(-22, 22, 2)
        if math.hypot(x, y) < 7:
            continue
        H = g.uniform(8, 16); seg.append((x, y, 0, x, y, H * .8, .16))
        for _ in range(26):
            z = g.uniform(.3, .8) * H; a, q = g.uniform(0, 6.28), g.uniform(1.5, 4); e = (x + q * math.cos(a), y + q * math.sin(a), min(H, z + q * g.uniform(.3, .9))); seg.append((x, y, z, *e, .03))
            for _ in range(9):
                s = g.uniform(.3, 1); p = np.array([x, y, z]) * (1 - s) + np.array(e) * s; d = g.normal(size=3); d[2] = abs(d[2]); d *= g.uniform(.4, 1.1) / np.linalg.norm(d); seg.append((*p, *(p + d), .004))
    seg.append((9, -3, 0, 9, -3, 5.5, .04)); seg = np.array(seg); wall = [(-30, 26, 0), (-12, 26, 0), (-12, 26, 6), (-30, 26, 6)]
    cams, pics, labs = [], [], []; w, h, f = 480, 640, 520.
    for i in range(70):
        a = i / 70 * 2 * math.pi * 1.3; C = np.array([4.5 * math.cos(a), 4.5 * math.sin(a), 1.5]); yaw = a * 2.1 + g.normal() * .3; pit = math.radians(g.uniform(5, 50)); fwd = np.array([math.cos(yaw) * math.cos(pit), math.sin(yaw) * math.cos(pit), math.sin(pit)])
        right = np.cross(fwd, [0, 0, 1.]); right /= np.linalg.norm(right); down = np.cross(fwd, right); R = np.stack([right, down, fwd], 1)
        X, Y = np.meshgrid((np.arange(w) - w / 2 + .5) / f, (np.arange(h) - h / 2 + .5) / f); D = np.stack([X, Y, np.ones_like(X)], -1) @ R.T; el = np.arcsin(D[..., 2] / np.linalg.norm(D, axis=-1)); az = np.arctan2(D[..., 1], D[..., 0])
        base = np.stack([190 - 40 * np.sin(np.clip(el, 0, 2)), 150 - 55 * np.sin(np.clip(el, 0, 2)), 120 - 70 * np.sin(np.clip(el, 0, 2))], -1)
        if cloud:
            q = np.clip(np.sin(3 * az + 1) * np.cos(5 * el) * 1.6 - .5, 0, 1)[..., None]; base = base * (1 - q) + np.array([225, 222, 220.]) * q
        im = np.where((el > 0)[..., None], base, np.array([60, 90, 80.])); big = cv2.resize(im.astype(np.float32), (w * 3, h * 3), interpolation=cv2.INTER_LINEAR); lab = el > 0.03

        def pr(p):
            c = R.T @ (np.asarray(p, float) - C); return None if c[2] < .3 else (c[0] / c[2] * f + w / 2, c[1] / c[2] * f + h / 2, c[2])
        q = [pr(p) for p in wall]
        if all(q):
            poly = np.array([[a_ * 3, b_ * 3] for a_, b_, _ in q], np.int32); cv2.fillPoly(big, [poly], (182, 160, 140)); m_ = np.zeros((h * 3, w * 3), np.uint8); cv2.fillPoly(m_, [poly], 1); lab &= ~(cv2.resize(m_, (w, h), interpolation=cv2.INTER_NEAREST) > 0)
        thick = np.zeros((h, w), np.uint8)
        thin = np.zeros(big.shape[:2], np.uint8)
        for s in seg:
            p, q_ = pr(s[:3]), pr(s[3:6])
            if p and q_:
                t = 3 * f * 2 * s[6] / (.5 * (p[2] + q_[2])); lay = max(1, int(round(t))); al = min(1., t); a0, b0 = (int(p[0] * 3), int(p[1] * 3)), (int(q_[0] * 3), int(q_[1] * 3))
                if max(map(abs, a0 + b0)) < 20000:
                    if al >= 1:
                        cv2.line(big, a0, b0, (45, 45, 48), lay)
                    else:
                        cv2.line(thin, a0, b0, max(1, int(al * 255)), 1)
                    if t > 9:
                        cv2.line(thick, (int(p[0]), int(p[1])), (int(q_[0]), int(q_[1])), 1, max(1, lay // 3))
        al = (thin / 255.)[..., None].astype(np.float32); big = big * (1 - al) + 46 * al
        im = cv2.resize(big, (w, h), interpolation=cv2.INTER_AREA) + g.normal(size=(h, w, 3)) * 2.; im = cv2.imdecode(cv2.imencode(".jpg", np.clip(im, 0, 255).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 80])[1], 1)
        lab &= thick == 0; L = cv2.resize(lab.astype(np.float32), (72, 96), interpolation=cv2.INTER_AREA) > .5
        e_ = np.deg2rad(g.normal(size=3) * tilt / 1.7); W_ = np.array([[1, -e_[2], e_[1]], [e_[2], 1, -e_[0]], [-e_[1], e_[0], 1]]); U_, _, Vt = np.linalg.svd(W_ @ R); cams.append((C + g.normal(size=3) * slip / 1.7, U_ @ Vt)); pics.append(im); labs.append(L)
    return seg, cams, pics, labs, (w, h, f)


def _on_disk(d, name, cams, pics, labs, whf, zero=0., ground=True, laid=False, slope=.01):
    """Some of made()'s photos as a phone sends a walk (photo_ties.read_walk's keys, the track, the ground's points, the labels' grids, where the map has it); zero: how far under the yard's heights its own begin; laid: as walk_graph.py leaves one -> its folder"""
    import cv2
    AX = np.array([[1., 0, 0], [0, 0, -1], [0, 1, 0]]); w, h, f = whf; raw = f"{d}/raw-{name}"; os.makedirs(raw); keys, tr, cl = [], [], []; g = np.random.default_rng(int(name)); lens = KNOBS["lens"]
    for i, ((C, R), im, L) in enumerate(zip(cams, pics, labs)):
        n = f"key-{i:04d}"; cv2.imwrite(f"{raw}/{n}.jpg", im, [cv2.IMWRITE_JPEG_QUALITY, 92]); np.r_[np.array([72, 0, 96, 0], np.uint8), L.astype(np.uint8).ravel()].tofile(f"{raw}/{n}.sem"); C = C - [0, 0, zero]
        c2w = np.eye(4); c2w[:3, :3] = AX.T @ R @ np.diag([1, -1, -1.]); c2w[:3, 3] = AX.T @ C; Pr = np.zeros((4, 4)); Pr[0, 0], Pr[1, 1], Pr[2, 2], Pr[2, 3], Pr[3, 2] = 2 * f / w / lens, 2 * f / h / lens, -1, -.1, -1; T, odo = 1. + i, 1.2 * i
        keys.append(dict(name=f"{n}.jpg", t=T, re=1, odo=odo, w=w, h=h, view=np.linalg.inv(c2w).T.ravel().tolist(), proj=Pr.T.ravel().tolist())); tr += [[T + .2 * k, odo + .24 * k, *(AX.T @ C), 0, 0, 0, 1, 0] for k in range(5)]
        q = np.c_[C[:2] + g.uniform(-3, 3, (60, 2)), np.zeros(60)]; q[:, 2] = slope * q[:, 0] - zero; y = q @ AX; cl.append(np.c_[np.full(60, T), np.full(60, odo), y, y[:, 1]])
    json.dump(keys, open(f"{raw}/keys-0000.json", "w")); np.array(tr, "<f4").tofile(f"{raw}/track-0000.bin"); (np.concatenate(cl) if ground else np.zeros((0, 6))).astype("<f4").tofile(f"{raw}/cloud-0000.bin")
    json.dump(dict(by="the walks together" if laid else "its own corners", windows=[dict(c=float(c), t=float(c) / 1.2 + 1, sd=.05, M=dict(theta=0., tx=0., ty=0., s=1.), **(dict(up=0.) if laid else {})) for c in np.arange(0, 1.2 * len(cams), 5.)]), open(f"{raw}/onref.json", "w")); return raw


def _lidar_file(f, box, ground, kinds, crowns):
    """A made-up lidar file (lidar-built.mjs): box (e0, n0, e1, n1) m; ground, kinds, crowns: (e, n) -> metres, a kind and its top, a crown's top"""
    import base64
    import zlib
    c = .3048; i0, j0, i1, j1 = (int(round(v / c)) for v in box); w, h = i1 - i0, j1 - j0; J, I = np.mgrid[0:h, 0:w]; e, n = (i0 + I + .5) * c, (j0 + J + .5) * c; z = lambda a: base64.b64encode(zlib.compress(a.tobytes())).decode(); (k, t), g = kinds(e, n), ground(e, n)  # noqa: E731
    json.dump(dict(cellM=c, i0=i0, j0=j0, w=w, h=h, groundBaseM=200., ground=z(np.where(np.isfinite(g), np.round(np.nan_to_num(g) * 100), -32768).astype("<i2")), kinds=z(k.astype(np.uint8)), tops=z(np.round(t * 10).astype(np.uint8)), vtops=z(np.round(crowns(e, n) * 10).astype(np.uint8))), open(f, "w")); return f


def layer_selftest(say=print, d=None):
    """THE LAYER ON A MADE-UP YARD WHOSE LIDAR IS OLD (2026-12-25, docs/LIDAR-GATES.md rows 11 and 4): its file ends 13 ft east of the middle, it has a house where there is none any more and one where there still is a wall, and no ground under the gone one. Two walks of the same photos, the second from a zero 3 ft off, and a third half"""
    import base64
    import shutil
    import subprocess
    import tempfile
    import zlib

    from scipy import ndimage
    keep, d = d, d or tempfile.mkdtemp(prefix="sky-open-"); t0 = time.time(); seg, cams, pics, labs, whf = made(tilt=.05, slip=.02); K = KNOBS
    part = lambda k, **kw: _on_disk(d, kw.pop("name"), [cams[i] for i in k], [pics[i] for i in k], [labs[i] for i in k], whf, **kw); a, b = part(range(0, 70, 2), name="1"), part(range(1, 70, 2), name="2", zero=.9); on = np.concatenate([s_[:3] + (s_[3:6] - s_[:3]) * np.linspace(0, 1, 9)[:, None] for s_ in seg])  # noqa: E731
    gone, here = (lambda e, n: (np.abs(e + 9) < 3) & (np.abs(n + 1) < 3)), lambda e, n: (e > -28) & (e < -14) & (n > 26.6) & (n < 32)
    old = lambda e, n: (np.where(gone(e, n) | here(e, n), 1, 0), np.where(gone(e, n), 5., np.where(here(e, n), 6., 0)))  # noqa: E731
    tall = lambda e, n: np.max([np.where((np.hypot(e - s_[0], n - s_[1]) < 3), 14., 0) for s_ in seg if s_[6] > .1], 0)  # noqa: E731
    lid = _lidar_file(f"{d}/lidar.json", (-34, -34, 4, 34), lambda e, n: np.where(gone(e, n), np.nan, .01 * e), old, tall)
    read = lambda f, k: (lambda j: np.unpackbits(np.frombuffer(zlib.decompress(base64.b64decode(j[k])), np.uint8).reshape(j["h"], j["w"], 5), axis=2, bitorder="little").astype(bool))(json.load(open(f)))  # noqa: E731

    def run(name, words, walks, lidar=lid):
        # (each by its own command, as the map's update runs it: the words come from TUNE_NEW, and no photo is read by processes forked after the kernel's threads)
        q = subprocess.run([sys.executable, "-I", os.path.abspath(__file__), "layer", f"{d}/{name}.json", lidar, *[x for w_ in walks for x in ("--walk", w_, w_)], "--jobs", "2"], env={**os.environ, "TUNE_NEW": " ".join(words)}, capture_output=True, text=True); assert q.returncode == 0, (name, q.stdout, q.stderr[-2000:])
        return json.load(open(f"{d}/{name}.json")), json.load(open(f"{d}/{name}.json.crown")), f"{d}/{name}.json", q.stdout.splitlines()
    try:
        bank = np.full((8, 90), np.nan); bank[:, :20] = .2 * SQ_M * np.arange(20); flat = np.where(np.isfinite(bank), 0., np.nan); (_, _, _, k1, r1), (_, _, _, k2, r2) = (past_the_lidar(z_, 0, 0, None) for z_ in (bank, flat)); assert k1[:, :23].all() and not k1[:, 25:].any() and 2.4 < r1 < 2.6 and k2.all() and r2 > 40, "on a bank, ground far off is taken for the ground under a square; or on the flat it is not"
        o, oc, of, _ = run("was", (), (a, b)); assert not {"unasked", "openRoof"} & (set(o) | set(oc))
        j, jc, jf, said = run("now", ("neverasked",), (a, b)); r, c = o["j0"] - j["j0"], o["i0"] - j["i0"]; big = {k: read(jf, k) for k in ("open", "openLeaf", "never", "unasked")}; small = {k: read(of, k) for k in ("open", "openLeaf", "never")}; cut = {k: v[r:r + o["h"], c:c + o["w"]] for k, v in big.items()}
        e, n = np.meshgrid((o["i0"] + np.arange(o["w"]) + .5) * SQ_M, (o["j0"] + np.arange(o["h"]) + .5) * SQ_M); had = (e < 3) & (e > -33) & (np.abs(n) < 33) & ~((np.abs(e + 9) < 4) & (np.abs(n + 1) < 4)); lay = FROM_M + np.arange(LAYERS)
        for k in small:
            assert np.array_equal(small[k][had], cut[k][had]), ("where the lidar has ground the layer is not what it was", k)
        assert not (big["unasked"] & (big["never"] | big["open"])).any() and not big["unasked"][:, :, lay < K["neverlow"]].any(), "a cube both looked at and not, or a word said of the lowest"
        hole = (np.abs(e + 9) < 2) & (np.abs(n + 1) < 2); assert not small["open"][hole].any() and cut["open"][hole].mean() > .5, "the air over the ground the lidar has none for"
        ee = (j["i0"] + np.arange(j["w"]) + .5) * SQ_M; east = np.zeros((j["h"], j["w"]), bool); east[:, ee > 6] = True; t = np.floor(on[(on[:, 0] > 6) & (on[:, 2] > 5)] / [SQ_M, SQ_M, LAYER_M]).astype(int) - [j["i0"], j["j0"], int(FROM_M)]; t = np.unique(t[(t[:, 2] < LAYERS) & (t[:, 0] < j["w"]) & (t[:, 1] < j["h"]) & (t[:, 1] >= 0)], axis=0); at = lambda k: float(big[k][t[:, 1], t[:, 0], t[:, 2]].mean())  # noqa: E731
        say(f"  past the lidar's edge ({ee[-1] - 4:.0f} m of it covered; nothing was before): sky seen through {100 * big['open'][east].mean():.0f}% of the cubes, {100 * big['unasked'][east].mean():.0f}% nobody looked at; of {len(t)} cubes with a tree in them past it, open {100 * at('open'):.0f}%, never clear {100 * at('never'):.0f}%, not asked {100 * at('unasked'):.0f}%")
        assert o["i0"] + o["w"] < 8 and big["open"][east].mean() > .1 and at("open") < .02 and at("never") + at("unasked") > .5 and any("neverasked" in x for x in said)
        # the second walk's ground lies nowhere on the lidar's: left out until now, set on the first's; and one with no ground points at all but laid with the others
        east_only = _lidar_file(f"{d}/strip.json", (-34, -34, -1.5, 34), lambda e_, n_: np.where(e_ < -3.7, .01 * e_, np.nan), lambda e_, n_: (0 * e_, 0. * e_), lambda e_, n_: 0. * e_); x = part([i for i in range(1, 70, 2) if cams[i][0][0] > -1], name="3", zero=.9); _, _, _, s0 = run("w", (), (a, x), east_only); _, _, _, s1 = run("v", ("neverasked",), (a, x), east_only)
        assert any("walk 3" in q and "left out" in q for q in s0) and any("walk 3" in q and "set on the other walks" in q for q in s1) and not any("left out" in q and "walk" in q for q in s1), (s0, s1)
        l1, l2 = part(range(0, 70, 2), name="4", laid=True), part(range(1, 70, 2), name="5", laid=True, ground=False); NEW.add("neverasked"); off, _ = offsets_of([(l1, l1), (l2, l2)], lambda e_, n_: np.full(len(e_), 200.) + .01 * e_, lambda q: None); NEW.discard("neverasked"); assert abs(off[0][0] - 200) < .02 and off[1][0] == off[0][0], off
        # A MAP WITH NO LIDAR AT ALL: its sky is the one the lidar's map has, square by square
        z, zc, zf, sz = run("none", ("neverasked",), (a, b), "-"); u = read(zf, "open"); i0, j0 = max(z["i0"], j["i0"]), max(z["j0"], j["j0"]); W, H = min(z["i0"] + z["w"], j["i0"] + j["w"]) - i0, min(z["j0"] + z["h"], j["j0"] + j["h"]) - j0; p, q = (v[j0 - y["j0"]:j0 - y["j0"] + H, i0 - y["i0"]:i0 - y["i0"] + W] for v, y in ((u, z), (big["open"], j))); near = (p != q).mean() / max(q.mean(), 1e-9)
        say(f"  with no lidar at all: {100 * p.mean():.1f}% of the same air open, {100 * q.mean():.1f}% with it; {100 * near:.0f}% as many cubes differ as are open"); assert near < .15 and not read(zf + ".crown", "open").any() and any("no ground of the lidar's under any walk" in v for v in sz)
        # THE GONE HOUSE'S ROOF, seen through by two walks; one walk alone does not open it; the wall that stands keeps its own
        k, kc, kf, sk = run("roof", ("skyroofs",), (a, b), _lidar_file(f"{d}/full.json", (-34, -34, 34, 34), lambda e_, n_: .01 * e_, old, tall)); kr, _, wf, _ = run("base", (), (a, b), f"{d}/full.json"); e, n = np.meshgrid((k["i0"] + np.arange(k["w"]) + .5) * SQ_M, (k["j0"] + np.arange(k["h"]) + .5) * SQ_M); R = read(kf + ".crown", "openRoof"); G, S = gone(e, n), here(e, n); up = lay < 5
        one = read(run("lone", ("skyroofs",), (a,), f"{d}/full.json")[2] + ".crown", "openRoof"); assert open(kf).read() == open(wf).read() and {x: y for x, y in kc.items() if x not in ("openRoof", "roofWalks")} == json.load(open(wf + ".crown")), "the rest of the layer is not what it was"
        c_ = read(kf + ".crown", "open"); say(f"  a roof the lidar has and nothing stands under: {100 * R[G][:, up].mean():.0f}% of its cubes seen through by two walks (the crowns' layer has {100 * c_[G][:, up].mean():.0f}%), by one alone {100 * one[G][:, up].mean():.0f}%; behind the wall that stands {100 * R[S][:, up].mean():.0f}%; off the roofs {int(R[~ndimage.binary_dilation(G | S)].sum())}"); assert R[G][:, up].mean() > .4 and not one.any() and R[S][:, up].mean() < .02 and not R[~ndimage.binary_dilation(G | S)].any()
        say(f"sky_open's layer: ok ({time.time() - t0:.0f} s)"); return lid, (a, b)
    finally:
        if not keep:
            shutil.rmtree(d, ignore_errors=True)


def selftest(say=print):
    K = dict(KNOBS); t0 = time.time(); ask = _kernel()
    t = crown_tops(np.array([0, 100, 253, 254], np.uint8)); assert t[0] == 0 and t[1] == 10 and t[2] == 25.3 and t[3] >= FROM_M + LAYER_M * (LAYERS - 1) + 1, "a crown taller than the lidar file can say is not asked about to its top"
    for name, kw, want in (("a clear sky", {}, (.02, .5)), ("broken cloud", dict(cloud=True), (.02, .0)), ("the cameras a degree out", dict(tilt=1.0, slip=.15), (.2, .0))):
        seg, cams, pics, labs, (w, h, f) = made(**kw); H, keep = [], []
        for i, (im, L) in enumerate(zip(pics, labs)):
            s = L.copy(); s[1:] &= L[:-1]; s[:-1] &= L[1:]; m = sky_of(im, s, K) if s.sum() >= K["seeds"] else None
            if m is not None:
                H.append(hole(m)); keep.append(i)
        C, R = np.array([cams[i][0] for i in keep]), np.array([cams[i][1] for i in keep]); n = len(keep); g = np.random.default_rng(1)
        # spots on the trees themselves, and spots a metre or more from anything
        on = np.concatenate([s[None, :3] + (s[3:6] - s[:3]) * g.uniform(size=(3, 1)) for s in seg]); on = on[on[:, 2] > 2.5]; far = np.stack([g.uniform(-24, 24, 60000), g.uniform(-24, 24, 60000), g.uniform(3, 18, 60000)], 1); A, D = seg[:, :3], seg[:, 3:6] - seg[:, :3]
        d = np.full(len(far), 9.)
        for a, b in zip(A, D):
            t = np.clip((far - a) @ b / max(b @ b, 1e-9), 0, 1); d = np.minimum(d, np.linalg.norm(far - a - t[:, None] * b, axis=1))
        far = far[(d > 1.) & (np.hypot(far[:, 0], far[:, 1]) > 5)]; got = []
        for P in (on, far):
            best, seen = np.zeros((len(P), NTOP), np.float32), np.zeros(len(P), np.int32)
            ask(P[:, 0], P[:, 1], P[:, 2], C, R, np.tile([f, f, w / 2, h / 2], (n, 1)), np.tile([float(w), h], (n, 1)), np.arange(n, dtype=np.int64) * w * h, np.tile([h, w], (n, 1)).astype(np.int64), np.concatenate([x.ravel() for x in H]), np.arange(n, dtype=np.int64), K["near"], K["far"], math.radians(K["aim"]), np.full(n, K["off"]), best, seen); got.append((best, seen))
        (b0, s0), (b1, s1) = got; x = {r: (np.mean(b0[s0 > 0, 0] >= r), np.mean(b1[s1 > 0, 0] >= r)) for r in WIDE}
        say(f"  {name}: {n} of {len(pics)} photos' sky read; spots ON a limb or twig called open / spots a yard or more from anything found open, by the hole asked for: " + "; ".join(f"{r * IN:.0f} in {100 * a:.1f}% / {100 * b:.0f}%" for r, (a, b) in x.items()))
        assert x[.3][0] <= want[0] and x[.3][1] >= want[1], (name, x[.3], want)
    say(f"sky_open: ok ({time.time() - t0:.0f} s)")


if __name__ == "__main__":
    a = sys.argv[1:]; K = dict(KNOBS)
    if a[:1] == ["--selftest"]:
        selftest() if a[1:] != ["layer"] else None; layer_selftest(); sys.exit(0)
    walks, rest, i = [], [], 1
    while i < len(a):
        if a[i] == "--walk":
            walks.append((a[i + 1], a[i + 2])); i += 3
        elif a[i].startswith("--"):
            K[a[i][2:]] = type(KNOBS[a[i][2:]])(float(a[i + 1])); i += 2
        else:
            rest.append(a[i]); i += 1
    if a[:1] == ["make"] and len(rest) == 2 and walks:
        sys.exit(0 if make(rest[0], rest[1], walks, K) is not None else 1)
    if a[:1] == ["layer"] and len(rest) == 2 and walks:
        sys.exit(0 if layer(rest[0], rest[1], walks, K) else 1)
    if a[:1] == ["judge"] and len(rest) == 3:
        o = judge(*rest); json.dump(o, open(rest[0].replace(".npz", "") + "-judged.json", "w")); sys.exit(0)
    if a[:1] == ["flat"] and len(rest) == 2:                       # percent of each cell of the grid that is open, a byte a cell (tune-score.mjs --sky)
        z = np.load(rest[0]); b = z["best"].astype(np.float32)[:, :, int(K["places"]) - 1]; both = []
        for r in (K["wide"], K["leaf"] or K["wide"]):               # (the trees bare, then in leaf: a gap between bare twigs is full of leaves in June)
            o = (b >= r).mean(1); f = np.zeros(int(np.prod(z["shape"])), np.uint8); f[z["cells"]] = 100 * (o == 1) if K["full"] else np.round(100 * o); both.append(f)
            print(f"OPEN by a clean hole of {r * IN:.0f} in from {K['places']} places: {int((f == 100).sum()):,} cells wholly, {int(((f > 0) & (f < 100)).sum()):,} in part")
        np.concatenate(both).tofile(rest[1]); sys.exit(0)
    print("sky_open: make <out.npz> <grid dir> --walk <raw> <photos> ... | judge <open.npz> <evidence dir> <grid dir> | --selftest"); sys.exit(1)
