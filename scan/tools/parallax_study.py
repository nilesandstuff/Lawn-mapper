"""
HOW FAR IS A TREE THE DEPTH DID NOT REACH? THE SAME BRANCH MATCHED BETWEEN TWO PICTURES (core session, 2026-12-08)

The owner, 2026-12-08: "trees are extremely thin, despite many good views of trees from various distances, including
some large evergreens. And many of the sparse tree shapes don't appear to be well placed". docs/SCAN-PLAN.md 187: the
phone's depth is kept for a tree only within 13 ft, so no near tree point stands over 25 ft; 217,580 tree-named lines
on the second lot ran past the depth and place nothing, because a line says a tree is somewhere along it and not how
far (151). What 149 named as the way to know how far, and nobody built: "the same branch matched between two pictures
(parallax)". A picture taken three feet to the side of another sees a branch 40 ft off about 37 pixels over, which is
plenty to measure.

This measures whether that works on a walk's own pictures, BY THE WALK AGREEING WITH ITSELF (no lidar in it):

  For a cell of a picture, every distance from 5 ft to 200 ft along its line is tried: the spot that distance would be
  is looked up in up to four other pictures taken a little to the side, and the small patch round it compared with the
  cell's own (brightness with its mean and spread taken out). The distance where the patches match best, by a clear
  margin, is the answer; none when nothing matches clearly.

  1. WHERE THE PHONE'S DEPTH IS SURE AND NEAR (5-13 ft): does the matching say the same distance? This is the judge
     of the method, on the same walk.
  2. THE PHONE'S OWN FAR DEPTH (13-40 ft), by band: does the matching agree with it? (The depth past 13 ft was called
     mostly wrong for trees, 142; this asks again another way.)
  3. THE TREE CELLS WITH NO DEPTH OR A FAR ONE: how many get a distance, how far off and how high they are, and DO TWO
     SEPARATE SETS OF PICTURES GIVE THE SAME DISTANCE (the partners split in two, each matched alone).
  4. THE SKY: cells the phone calls sky should match nowhere. How many do is the method's false alarm.

    python scan/tools/parallax_study.py <twin dir> [pictures=120]

Reads keys-*.json, key-*.jpg, key-*.rdepth, key-*.sem, track-*.bin. Prints counts, shares and distances only: no places.
"""
import json
import os
import re
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

FT = 3.28084
Z_NEAR, Z_FAR, NZ = 1.5, 60.0, 128     # m: the distances tried, evenly spaced in 1/distance
HALF = 4                               # the patch is 9 x 9 picture pixels
MIN_SCORE, MIN_MARGIN = 0.6, 0.08      # the best match's likeness, and its lead over the best elsewhere
MIN_STD = 6.0                          # a patch flatter than this (brightness, of 255) has nothing to match
BASE_LO, BASE_HI = 0.3, 2.5            # m: a partner picture's camera stood this far to the side
TURN_MAX = 25.0                        # degrees between the two pictures' pointing
WINDOW = 60                            # pictures before and after looked through for partners
PER = {"near": 120, "far": 160, "tree": 320, "sky": 60}
SKY, BUILDING, TREE = 1, 2, 3          # the phone's own labels (key-NNNN.sem)


def rays(k, ii, jj, nx, ny):
    """The lines of depth cells (ii, jj) of a picture: camera (3,), directions (n, 3) in the walk's frame."""
    V = k["c2w"]
    Pi = np.linalg.inv(np.asarray(k["proj"], np.float64).reshape(4, 4).T)
    u, v = 2 * (ii + 0.5) / nx - 1, 1 - 2 * (jj + 0.5) / ny
    a4 = np.stack([u, v, -np.ones_like(u), np.ones_like(u)], 1) @ Pi.T
    b4 = np.stack([u, v, np.ones_like(u), np.ones_like(u)], 1) @ Pi.T
    dw = (b4[:, :3] / b4[:, 3:4] - a4[:, :3] / a4[:, 3:4]) @ V[:3, :3].T
    return V[:3, 3].astype(np.float64), dw / np.linalg.norm(dw, axis=1, keepdims=True)


def project(k, P, W, H):
    """Points (..., 3) of the walk's frame into a picture: pixel x, pixel y, in front of the camera."""
    V = k["c2w"]
    Pm = np.asarray(k["proj"], np.float64).reshape(4, 4).T
    cam = (P - V[:3, 3]) @ V[:3, :3]
    clip = cam @ Pm[:3, :3].T + Pm[:3, 3]
    w = cam @ Pm[3, :3] + Pm[3, 3]
    ok = w > 1e-6
    w = np.where(ok, w, 1.0)
    return (clip[..., 0] / w + 1) / 2 * W - 0.5, (1 - clip[..., 1] / w) / 2 * H - 0.5, ok


def patches(img, x, y):
    """9 x 9 patches round (x, y) (any shape), bilinear -> (..., 81) float32, and whether each lies inside."""
    from scipy.ndimage import map_coordinates
    H, W = img.shape
    o = np.arange(-HALF, HALF + 1, dtype=np.float32)
    oy, ox = np.meshgrid(o, o, indexing="ij")
    xs = x[..., None].astype(np.float32) + ox.ravel()
    ys = y[..., None].astype(np.float32) + oy.ravel()
    ins = (x >= HALF) & (y >= HALF) & (x <= W - 1 - HALF) & (y <= H - 1 - HALF)
    out = map_coordinates(img, [ys.ravel(), xs.ravel()], order=1, mode="nearest", output=np.float32).reshape(xs.shape)
    return out, ins


def znorm(p):
    p = p - p.mean(-1, keepdims=True)
    s = np.sqrt((p * p).mean(-1, keepdims=True))
    return p / np.maximum(s, 1e-6), s[..., 0]


def sweep(ref_img, k, C, D, px, py, partners, zs):
    """-> scores (partners, n, NZ): the likeness of each cell's patch with each partner's at each distance (NaN outside)."""
    rp, _ = patches(ref_img, px, py)
    rn, rstd = znorm(rp)
    P = C[None, None, :] + D[:, None, :] * zs[None, :, None]         # (n, NZ, 3)
    out = np.full((len(partners), len(D), len(zs)), np.nan, np.float32)
    for a, (kj, imj) in enumerate(partners):
        x, y, ok = project(kj, P, imj.shape[1], imj.shape[0])
        pp, ins = patches(imj, np.where(ok, x, -99.0), np.where(ok, y, -99.0))
        pn, _ = znorm(pp)
        sc = (pn * rn[:, None, :]).mean(-1)
        out[a] = np.where(ins & ok, sc, np.nan)
    return out, rstd


def pick(sc, zs):
    """From scores (partners, n, NZ): the distance where the partners' mean likeness is best by a clear margin.
    -> distance (n,), NaN where none."""
    import warnings
    with np.errstate(invalid="ignore"), warnings.catch_warnings():
        warnings.simplefilter("ignore", RuntimeWarning)
        cnt = np.isfinite(sc).sum(0)
        m = np.where(cnt >= max(1, min(2, sc.shape[0])), np.nanmean(np.where(np.isfinite(sc), sc, np.nan), 0), -1.0) if sc.shape[0] else np.full(sc.shape[1:], -1.0)
    m = np.where(np.isfinite(m), m, -1.0)
    n, nz = m.shape
    b = m.argmax(1)
    best = m[np.arange(n), b]
    far = np.abs(np.arange(nz)[None, :] - b[:, None]) > 3
    second = np.where(far, m, -1.0).max(1)
    ok = (best >= MIN_SCORE) & (best - second >= MIN_MARGIN) & (b > 0) & (b < nz - 1)
    bi = np.clip(b, 1, nz - 2)
    y0, y1, y2 = m[np.arange(n), bi - 1], m[np.arange(n), bi], m[np.arange(n), bi + 1]
    den = y0 - 2 * y1 + y2
    off = np.where(np.abs(den) > 1e-6, 0.5 * (y0 - y2) / np.where(np.abs(den) > 1e-6, den, 1.0), 0.0)
    inv = 1.0 / zs
    iz = inv[bi] + np.clip(off, -0.5, 0.5) * (inv[1] - inv[0])
    return np.where(ok, 1.0 / np.maximum(iz, 1e-6), np.nan)


MISS = np.arange(-60, 61, 2, dtype=np.float32)   # half-size px: how far round the foretold spot is looked (120 px of the picture)


def miss(ref_img, k, C, D, dist, px, py, partners, sides):
    """Where the phone's depth is sure: the points it gives are put into each partner picture, and ONE shift of the
    whole picture looked for (within 120 px) that makes the patches alike together, on the pictures at half size (a
    patch is then 18 px of the picture: more to hold on to, and less hurt by the view changing). A pose a little off
    in its pointing shifts every point alike; a method that cannot match shifts nothing into place.
    -> a row a pair: (side m, shift px, points, share alike at the foretold spot, share alike at the one shift)."""
    half = lambda im: im[:im.shape[0] // 2 * 2, :im.shape[1] // 2 * 2].reshape(im.shape[0] // 2, 2, im.shape[1] // 2, 2).mean((1, 3))
    rh = half(ref_img)
    if len(dist) > 60:
        dist, px, py, D = dist[:60], px[:60], py[:60], D[:60]
    hx, hy = (px - 0.5) / 2, (py - 0.5) / 2
    rp, rin = patches(rh, hx, hy)
    rn, rstd = znorm(rp)
    P = C[None, :] + D * dist[:, None]
    oy, ox = np.meshgrid(MISS, MISS, indexing="ij")
    ox, oy = ox.ravel(), oy.ravel()
    mid = len(ox) // 2
    rows = []
    for (kj, imj), side in zip(partners, sides):
        x, y, ok = project(kj, P, imj.shape[1], imj.shape[0])
        jh = half(imj)
        x, y = (x - 0.5) / 2, (y - 0.5) / 2
        g = ok & rin & (rstd >= MIN_STD / 2) & (x >= HALF) & (y >= HALF) & (x <= jh.shape[1] - 1 - HALF) & (y <= jh.shape[0] - 1 - HALF)
        if g.sum() < 12:
            continue
        pp, ins = patches(jh, x[g, None] + ox[None, :], y[g, None] + oy[None, :])
        pn, _ = znorm(pp)
        sc = np.where(ins, (pn * rn[g][:, None, :]).mean(-1), 0.0)
        b = int(sc.mean(0).argmax())
        rows.append((side, 2 * float(np.hypot(ox[b], oy[b])), int(g.sum()), float((sc[:, mid] >= MIN_SCORE).mean()), float((sc[:, b] >= MIN_SCORE).mean())))
    return rows


def main():
    a = sys.argv[1:]
    if not a or not os.path.isdir(a[0]):
        print("usage: parallax_study.py <twin dir> [pictures=120]")
        return 1
    d = a[0]
    n_ref = next((int(x.split("=")[1]) for x in a[1:] if x.startswith("pictures=")), 120)
    from PIL import Image
    import segment_study as SS
    keys = []
    for n in sorted(x for x in os.listdir(d) if re.fullmatch(r"keys-\d+\.json", x)):
        keys += json.load(open(os.path.join(d, n)))
    keys = [k for k in keys if os.path.exists(os.path.join(d, k["name"]))]
    way = SS.pose_keys(keys, SS.read_track(d))
    keys = [k for k in keys if k.get("c2w") is not None]
    print(f"  The pictures: {len(keys):,} with a pose ({way}).")
    if len(keys) < 20:
        print("  Too few pictures to match between.")
        return 0
    cams = np.array([np.asarray(k["c2w"], np.float64)[:3, 3] for k in keys])
    look = np.array([-np.asarray(k["c2w"], np.float64)[:3, 2] for k in keys])
    imgs = {}

    def img(i):
        if i not in imgs:
            if len(imgs) > 260:
                for j in sorted(imgs)[:80]:
                    del imgs[j]
            try:
                imgs[i] = np.asarray(Image.open(os.path.join(d, keys[i]["name"])).convert("L"))
            except Exception:
                imgs[i] = None
        return imgs[i]

    zs = 1.0 / np.linspace(1.0 / Z_NEAR, 1.0 / Z_FAR, NZ)
    rng = np.random.default_rng(7)
    refs = np.unique(np.linspace(0, len(keys) - 1, min(n_ref, len(keys))).astype(int))
    R = {s: {"n": 0, "flat": 0, "got": 0, "z": [], "phone": [], "up": [], "two": 0, "za": [], "zb": []} for s in PER}
    used, nopart, bases = 0, 0, []
    M, size = [], None
    for i in refs:
        k = keys[i]
        fs, fr = os.path.join(d, k["name"].replace(".jpg", ".sem")), os.path.join(d, k["name"].replace(".jpg", ".rdepth"))
        im = img(i)
        if im is None or not (os.path.exists(fs) and os.path.exists(fr)):
            continue
        b = np.fromfile(fs, dtype=np.uint8); r = np.fromfile(fr, dtype="<u2")
        nx, ny = int(r[0]), int(r[1])
        if len(r) < 2 + 2 * nx * ny or len(b) < 4 + nx * ny:
            continue
        dist = r[2:2 + nx * ny].astype(np.float64) / 1000.0
        conf = r[2 + nx * ny:2 + 2 * nx * ny].astype(np.float64) / 255.0
        lab = b[4:4 + nx * ny].astype(np.int64)
        # the partners: pictures near in time whose cameras stood to the side, pointing much the same way
        lo, hi = max(0, i - WINDOW), min(len(keys), i + WINDOW + 1)
        cand = []
        for j in range(lo, hi):
            if j == i:
                continue
            bv = cams[j] - cams[i]
            side = np.linalg.norm(bv - look[i] * (bv @ look[i]))
            turn = np.degrees(np.arccos(np.clip(look[i] @ look[j], -1, 1)))
            if BASE_LO <= side <= BASE_HI and turn <= TURN_MAX:
                cand.append((side, j))
        cand.sort(reverse=True)
        part = []
        for side, j in cand:
            if len(part) >= 4:
                break
            if all(np.linalg.norm(cams[j] - cams[p]) > 0.15 for _, p in part) and img(j) is not None and img(j).shape == im.shape:
                part.append((side, j))
        if len(part) < 2:
            nopart += 1
            continue
        used += 1
        bases += [s_ for s_, _ in part]
        partners = [(keys[j], img(j)) for _, j in part]
        sure = conf >= 0.5
        sets = {"near": sure & (dist >= 1.5) & (dist <= 4.0) & (lab != SKY),
                "far": sure & (dist > 4.0) & (dist <= 12.0) & (lab != SKY),
                "tree": (lab == TREE) & ~(sure & (dist > 0.4) & (dist <= 4.0)),
                "sky": lab == SKY}
        H, W = im.shape
        for s, msk in sets.items():
            ix = np.flatnonzero(msk)
            if not len(ix):
                continue
            ix = rng.choice(ix, min(len(ix), PER[s]), replace=False)
            jj, ii = np.divmod(ix, nx)
            C, D = rays(k, ii, jj, nx, ny)
            px, py = (ii + 0.5) / nx * W - 0.5, (jj + 0.5) / ny * H - 0.5
            inb = (px >= HALF) & (py >= HALF) & (px <= W - 1 - HALF) & (py <= H - 1 - HALF)
            ix, ii, jj, D, px, py = ix[inb], ii[inb], jj[inb], D[inb], px[inb], py[inb]
            if not len(ix):
                continue
            if s == "near":
                size = (W, H, nx, ny)
                M += miss(im.astype(np.float32), k, C, D, dist[ix], px, py, [(kj, imj.astype(np.float32)) for kj, imj in partners], [s_ for s_, _ in part])
                nb = [j for j in (i - 1, i + 1) if 0 <= j < len(keys) and img(j) is not None and img(j).shape == im.shape]
                M += miss(im.astype(np.float32), k, C, D, dist[ix], px, py, [(keys[j], img(j).astype(np.float32)) for j in nb], [-float(np.linalg.norm(cams[j] - cams[i])) for j in nb])
            sc, rstd = sweep(im.astype(np.float32), k, C, D, px, py, [(kj, imj.astype(np.float32)) for kj, imj in partners], zs)
            tex = rstd >= MIN_STD
            z = np.where(tex, pick(sc, zs), np.nan)
            za = np.where(tex, pick(sc[0::2], zs), np.nan); zb = np.where(tex, pick(sc[1::2], zs), np.nan)
            q = R[s]
            q["n"] += len(ix); q["flat"] += int((~tex).sum())
            g = np.isfinite(z)
            q["got"] += int(g.sum())
            q["z"] += z[g].tolist(); q["phone"] += np.where(sure[ix] & (dist[ix] > 0.4), dist[ix], np.nan)[g].tolist()
            q["up"] += (D[g, 1] * z[g]).tolist()
            t2 = np.isfinite(za) & np.isfinite(zb)
            q["two"] += int(t2.sum()); q["za"] += za[t2].tolist(); q["zb"] += zb[t2].tolist()
    print(f"  Pictures matched from: {used:,} of {len(refs):,} tried ({nopart:,} had fewer than two partners to the side); "
          f"the partners stood {np.median(bases) * FT if bases else 0:.1f} ft to the side in the middle"
          + (f" ({np.percentile(bases, 10) * FT:.1f} to {np.percentile(bases, 90) * FT:.1f})" if bases else "") + ".")

    def pct(x, n):
        return f"{100 * x / max(1, n):.0f}%"

    def agree(z, ref, tol):
        z, ref = np.asarray(z), np.asarray(ref)
        ok = np.isfinite(z) & np.isfinite(ref)
        if not ok.any():
            return "none to compare"
        e = np.abs(z[ok] - ref[ok]) / ref[ok]
        return (f"{int(ok.sum()):,} compared, apart {100 * np.median(e):.0f}% of the distance in the middle, {100 * np.percentile(e, 80):.0f}% on 80%, "
                f"within {int(tol * 100)}%: {pct(int((e <= tol).sum()), int(ok.sum()))}; the matched over the other in the middle {np.median(z[ok] / ref[ok]):.2f}")

    q = R["near"]
    print(f"  1. THE JUDGE, WHERE THE PHONE'S DEPTH IS SURE AND 5-13 FT: {q['n']:,} cells, {pct(q['flat'], q['n'])} too flat to match, "
          f"{pct(q['got'], q['n'])} given a distance by matching; against the phone's depth: {agree(q['z'], q['phone'], 0.10)}.")
    q = R["far"]
    z, ph = np.asarray(q["z"]), np.asarray(q["phone"])
    print(f"  2. THE PHONE'S OWN FAR DEPTH (sure, 13-40 ft): {q['n']:,} cells, {pct(q['got'], q['n'])} given a distance by matching; "
          + "; ".join(f"the phone's {lo_ * FT:.0f}-{hi_ * FT:.0f} ft: " + agree(z[(ph > lo_) & (ph <= hi_)], ph[(ph > lo_) & (ph <= hi_)], 0.15) for lo_, hi_ in ((4, 6), (6, 9), (9, 12))) + ".")
    q = R["tree"]
    z, up = np.asarray(q["z"]), np.asarray(q["up"])
    bands = ((0, 4), (4, 7.6), (7.6, 15.2), (15.2, 30.5), (30.5, 1e9))
    print(f"  3. THE TREE CELLS WITH NO DEPTH WITHIN 13 FT: {q['n']:,} cells, {pct(q['flat'], q['n'])} too flat to match, {pct(q['got'], q['n'])} GIVEN A DISTANCE; how far: "
          + ", ".join(f"{'under 13 ft' if lo_ == 0 else (f'{lo_ * FT:.0f} ft or more' if hi_ > 1e8 else f'{lo_ * FT:.0f}-{hi_ * FT:.0f} ft')} {int(((z >= lo_) & (z < hi_)).sum()):,}" for lo_, hi_ in bands)
          + "; how high over the camera: " + ", ".join(f"{nm_} {int(((up >= lo_) & (up < hi_)).sum()):,}" for nm_, lo_, hi_ in (("below it", -1e9, 0), ("0-6 ft", 0, 1.83), ("6-20 ft", 1.83, 6.1), ("20-40 ft", 6.1, 12.2), ("40 ft or more", 12.2, 1e9)))
          + f"; TWO SEPARATE SETS OF PICTURES, each matched alone: {agree(q['za'], q['zb'], 0.10)}"
          + f"; against the phone's far depth where it had one: {agree(q['z'], q['phone'], 0.15)}.")
    q = R["sky"]
    print(f"  4. THE SKY (should match nowhere): {q['n']:,} cells, {pct(q['flat'], q['n'])} too flat to match, {pct(q['got'], q['n'])} given a distance all the same"
          + (f" (in the middle {np.median(q['z']) * FT:.0f} ft)" if q["z"] else "") + ".")
    if M:
        m = np.array(M)
        print(f"  5. WHY: THE PHONE'S OWN SURE POINTS (5-13 FT) PUT INTO ANOTHER PICTURE, and one shift of the whole picture looked for (within 120 px) that sets them right together"
              f" (pictures {size[0]} x {size[1]}, depth {size[2]} x {size[3]}; matched at half size):")
        for nm_, q in (("the partners to the side", m[m[:, 0] > 0]), ("THE VERY NEXT OR LAST PICTURE", m[m[:, 0] <= 0])):
            if not len(q):
                continue
            print(f"     {nm_}: {len(q):,} pairs of pictures, {int(q[:, 2].sum()):,} points, the cameras {np.median(np.abs(q[:, 0])) * FT:.1f} ft apart in the middle; "
                  f"points alike (0.6 or more) where foretold {100 * np.average(q[:, 3], weights=q[:, 2]):.0f}%, after the pair's one shift {100 * np.average(q[:, 4], weights=q[:, 2]):.0f}%; "
                  f"the shift: {np.median(q[:, 1]):.0f} px in the middle, {np.percentile(q[:, 1], 20):.0f} on the best fifth, {np.percentile(q[:, 1], 80):.0f} on 80%; "
                  f"pairs where the shift sets half the points or more right: {pct(int((q[:, 4] >= 0.5).sum()), len(q))}, a quarter or more: {pct(int((q[:, 4] >= 0.25).sum()), len(q))}"
                  + (f"; in those, the shift {np.median(q[q[:, 4] >= 0.25, 1]):.0f} px in the middle" if (q[:, 4] >= 0.25).any() else "") + ".")
    return 0


if __name__ == "__main__":
    sys.exit(main())
