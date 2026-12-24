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
import sys
import time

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
    e, n, h = c * x - s * y + M[:, 1], s * x + c * y + M[:, 2], a[:, 3] * M[:, 3] + up; d = ground(e, n) - h; d = d[np.isfinite(d)]
    return (float(np.median(d)), float(np.percentile(np.abs(d - np.median(d)), 80))) if len(d) > 200 else None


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
    P = []; pid = 0; own = []
    for raw, photos in walks:
        W = cameras(raw, photos, K)
        if not W["n"]:
            say(f"  walk {W['id']}: no photo of it on the map"); continue
        off = ground_offset(raw, ground)
        if off is None:
            say(f"  walk {W['id']}: its ground could not be set on the lidar's: left out"); continue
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
            P.append((W["C"][i], W["R"][i], W["F"][i], W["WH"][i], pl[i], got[i][0] if got[i] is not None else None, K["off"] + K["sd"] * W["sd"][i]))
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


def layer(out, lidar_json, walks, K, say=print):
    """What the photos see straight through, for plants-pool.mjs (the walks' plants cut by it) and for the fusing (the lidar's crowns): <out>: every square; <out>.crown: only
    where the lidar has a crown and no higher than a layer over it, for the map's record. Bits, a square's layers from the lowest, open first for the trees bare, then in leaf"""
    import base64
    import zlib
    t0 = time.time(); L = json.load(open(lidar_json)); w, h, cm = L["w"], L["h"], L["cellM"]; dec = lambda k, t: np.frombuffer(zlib.decompress(base64.b64decode(L[k])), t).reshape(h, w)  # noqa: E731
    g = dec("ground", "<i2").astype(float); g[g == -32768] = np.nan; g = g / 100 + L["groundBaseM"]; vt = crown_tops(dec("vtops", np.uint8))

    def ground(e, n):
        c, r = np.floor(e / cm).astype(int) - L["i0"], np.floor(n / cm).astype(int) - L["j0"]; ok = (c >= 0) & (r >= 0) & (c < w) & (r < h); v = np.full(len(e), np.nan); v[ok] = g[r[ok], c[ok]]; return v
    for f in (out, out + ".crown"):
        if os.path.exists(f):
            os.remove(f)
    P = gather(walks, ground, K, say, t0)
    if not P:
        say("OPEN SKY: no photo has a sky that can be read; nothing is shaved."); return False
    I0, J0 = L["i0"] // 2, L["j0"] // 2; W, H = (L["i0"] + w - 1) // 2 - I0 + 1, (L["j0"] + h - 1) // 2 - J0 + 1; r, c = np.mgrid[0:H, 0:W]; e, n = (I0 + c + .5) * SQ_M, (J0 + r + .5) * SQ_M
    zg = np.nanmedian([ground((e + a * cm / 2).ravel(), (n + b * cm / 2).ravel()) for a in (-1, 1) for b in (-1, 1)], 0).reshape(H, W); C = np.array([p[0] for p in P])
    near = np.zeros((H, W), bool)
    for x, y, _ in C[:: max(1, len(C) // 400)]:
        near |= np.hypot(e - x, n - y) < K["far"]
    q = np.flatnonzero((near & np.isfinite(zg)).ravel()); o = (np.arange(2) + .5) / 2 - .5; u = (np.arange(4) + .5) / 4; oy, ox, oz = (v.ravel() for v in np.meshgrid(o * SQ_M, o * SQ_M, u * LAYER_M, indexing="ij")); m = len(ox); lay = FROM_M + LAYER_M * np.arange(LAYERS)
    openb, openl, never = (np.zeros((H * W, LAYERS), bool) for _ in range(3)); asked = 0
    for part in np.array_split(q, max(1, len(q) // 12000)):
        E = np.broadcast_to(e.ravel()[part][:, None, None] + ox, (len(part), LAYERS, m)); N = np.broadcast_to(n.ravel()[part][:, None, None] + oy, E.shape); Z = zg.ravel()[part][:, None, None] + lay[None, :, None] + oz
        b, n_ = ask_all(P, E.ravel(), N.ravel(), np.ascontiguousarray(Z).ravel(), K); never[part] = (b[:, 0].reshape(len(part), LAYERS, m).max(2) < K["never"]) & (n_.reshape(len(part), LAYERS, m).max(2) >= K["looked"]); b = b[:, int(K["places"]) - 1].reshape(len(part), LAYERS, m).min(2); openb[part] = b >= K["wide"]; openl[part] = b >= (K["leaf"] or K["wide"]); asked += b.size
    never[:, lay < K["neverlow"]] = False
    top = np.zeros((H, W)); rr, cc = np.nonzero(vt); np.maximum.at(top, ((rr + L["j0"]) // 2 - J0, (cc + L["i0"]) // 2 - I0), vt[rr, cc]); from scipy import ndimage; top = ndimage.maximum_filter(top, 3); crown = (lay[None] < top.ravel()[:, None] + LAYER_M) & (top.ravel()[:, None] > 0)

    def doc(a, b):
        enc = lambda x: base64.b64encode(zlib.compress(np.packbits(x, axis=1, bitorder="little").tobytes(), 9)).decode()  # noqa: E731
        return dict(v=1, cellM=SQ_M, i0=int(I0), j0=int(J0), w=int(W), h=int(H), fromM=FROM_M, layerM=LAYER_M, layers=LAYERS, enc="zlib+base64", open=enc(a), openLeaf=enc(b), photos=len(P), hole=[K["wide"], K["leaf"] or K["wide"], K["places"]],
                    what="the air the walks' photos see straight through to the sky, so nothing stands there (sky_open.py): bits, a byte's lowest first, 5 bytes a square, rows south to north, a bit a metre layer from fromM over the lidar's ground; openLeaf the same asked of a wider hole, for the trees in leaf")
    enc = lambda x: base64.b64encode(zlib.compress(np.packbits(x, axis=1, bitorder="little").tobytes(), 9)).decode()  # noqa: E731
    for f, d in ((out, dict(doc(openb, openl), never=enc(never))), (out + ".crown", doc(openb & crown, openl & crown))):      # (never: for far plant on trial only, plants-pool.mjs --far; not in the map's record)
        json.dump(d, open(f, "w"))
    say(f"OPEN SKY: {len(P):,} photos from {len({p[4] for p in P}):,} places see straight through {100 * openb[q].mean():.0f}% of the air {FROM_M * FT:.0f}-{(FROM_M + LAYERS * LAYER_M) * FT:.0f} ft up within {K['far'] * FT:.0f} ft of them; of the lidar's crowns {int((openb & crown & (lay[None] < top.ravel()[:, None])).sum()):,} of {int((crown & (lay[None] < top.ravel()[:, None])).sum()):,} cubes of 2 ft by 3.3 ft stand in it; for the map's record {os.path.getsize(out + '.crown') / 1e3:.0f} KB ({time.time() - t0:.0f} s).")
    return True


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
        selftest(); sys.exit(0)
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
