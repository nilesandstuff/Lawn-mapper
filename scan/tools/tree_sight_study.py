"""
A TREE POINT CHECKED BY THE OTHER PICTURES (core session, 2026-12-10)

The owner, 2026-12-10: "Should we use a hybrid approach, of depth points + pictures to match the shape of trees?
Basically a sanity check on the points? Even if just for studying to see which depth confidence numbers we should
trust".

Tried before, apart: the outline alone as a shape (docs/SCAN-PLAN.md 189: too loose), and depth against other depth
(190: every test passed a wrong depth nearly as often as a right one). Not tried: a DEPTH point judged by the other
PICTURES. A tree point is put where the phone's depth says, then looked for in every picture taken from somewhere else:

   SKY BEHIND IT   the picture shows sky right where the point should stand (the cell and its eight neighbours all sky):
                   nothing is there. The point is refuted.
   SEEN THROUGH    the picture's own SURE depth there is well past the point: it looked through that air. Refuted.
   TREE THERE      the picture shows tree there and nothing sure in front: the point is backed (loosely: a tree further
                   along the same line of sight backs it too).
   HIDDEN          something sure stands in front: no say.

Whether this test can tell anything is measured by the same points with their depth WRONG ON PURPOSE, too near (x 0.6
to 0.8) and too far (x 1.25 to 1.6). If the wrong ones are refuted much more often than the real ones, the test has
teeth, and the real points' refuted share BY THE PHONE'S OWN CONFIDENCE says which confidence to trust.

    python scan/tools/tree_sight_study.py <twin dir>

Reads keys-*.json, key-*.jpg, key-*.rdepth, key-*.sem, track-*.bin. Prints counts and shares only: no places.
"""
import json
import os
import re
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

SKY, TREE = 1, 3
PER_PIC = 500          # tree points sampled from a picture
APART_M = 2.0          # a witness picture's camera is at least this far from the point's own
SEE_MAX_M = 40.0       # a witness further than this from the point has no say
GREEN_MIN = 0.04
MIN_SAY = 3            # a point is judged where this many pictures have a say
BANDS = ((0.4, 4.0, "within 13 ft"), (4.0, 6.1, "13-20 ft"), (6.1, 9.1, "20-30 ft"), (9.1, 15.2, "30-50 ft"), (15.2, 65.0, "50 ft or more"))
CONFS = ((-1, 0.10, "0-10%"), (0.10, 0.30, "10-30%"), (0.30, 0.50, "30-50%"), (0.50, 0.75, "50-75%"), (0.75, 0.95, "75-95%"), (0.95, 2, "95-100%"))


def main():
    a = sys.argv[1:]
    if not a or not os.path.isdir(a[0]):
        print("usage: tree_sight_study.py <twin dir>")
        return 1
    d = a[0]
    from PIL import Image
    from scipy.ndimage import minimum_filter, maximum_filter
    import segment_study as SS
    import parallax_study as PX
    keys = []
    for n in sorted(x for x in os.listdir(d) if re.fullmatch(r"keys-\d+\.json", x)):
        keys += json.load(open(os.path.join(d, n)))
    keys = [k for k in keys if os.path.exists(os.path.join(d, k["name"].replace(".jpg", ".sem")))]
    SS.pose_keys(keys, SS.read_track(d))
    keys = [k for k in keys if k.get("c2w") is not None]
    rng = np.random.default_rng(5)
    pics = []                                         # (key, nx, ny, sky3, tree3, dist, sure)
    P0, SRC, BAND, CONF, GREEN, DIST, DIR = [], [], [], [], [], [], []
    n_sky_pics = 0
    for k in keys:
        fs, fr = os.path.join(d, k["name"].replace(".jpg", ".sem")), os.path.join(d, k["name"].replace(".jpg", ".rdepth"))
        if not os.path.exists(fr):
            continue
        b = np.fromfile(fs, dtype=np.uint8); r = np.fromfile(fr, dtype="<u2")
        if len(r) < 2:
            continue
        nx, ny = int(r[0]), int(r[1])
        if nx < 8 or len(r) < 2 + 2 * nx * ny or len(b) < 4 + nx * ny:
            continue
        dist = r[2:2 + nx * ny].astype(np.float64) / 1000.0
        conf = r[2 + nx * ny:2 + 2 * nx * ny].astype(np.float64) / 255.0
        lab = b[4:4 + nx * ny].reshape(ny, nx)
        sky3 = minimum_filter((lab == SKY).astype(np.uint8), size=3, mode="nearest") > 0
        tree3 = maximum_filter((lab == TREE).astype(np.uint8), size=3, mode="nearest") > 0
        n_sky_pics += int(sky3.any())
        pi = len(pics)
        pics.append((k, nx, ny, sky3, tree3, dist.reshape(ny, nx), (conf >= 0.5).reshape(ny, nx)))
        ix = np.flatnonzero((lab.ravel() == TREE) & (dist > 0.4))
        if not len(ix):
            continue
        if len(ix) > PER_PIC:
            ix = rng.choice(ix, PER_PIC, replace=False)
        try:
            im = np.asarray(Image.open(os.path.join(d, k["name"])).convert("RGB").resize((nx, ny), Image.BOX), np.float32)
            exg = ((2 * im[..., 1] - im[..., 0] - im[..., 2]) / (im.sum(-1) + 1.0)).ravel()
        except Exception:
            exg = np.zeros(nx * ny, np.float32)
        jj, ii = np.divmod(ix, nx)
        C, D = PX.rays(k, ii.astype(np.float64), jj.astype(np.float64), nx, ny)
        P0.append(np.broadcast_to(C, D.shape).copy()); DIR.append(D); DIST.append(dist[ix])
        SRC.append(np.full(len(ix), pi)); CONF.append(conf[ix]); GREEN.append(exg[ix] >= GREEN_MIN)
        BAND.append(np.searchsorted([b_[1] for b_ in BANDS], dist[ix], side="left").clip(0, len(BANDS) - 1))
    if not P0:
        print("  No tree cells with a depth.")
        return 0
    C0, D0, DIST = np.concatenate(P0), np.concatenate(DIR), np.concatenate(DIST)
    SRC, BAND, CONF, GREEN = np.concatenate(SRC), np.concatenate(BAND), np.concatenate(CONF), np.concatenate(GREEN)
    N = len(DIST)
    f_near, f_far = rng.uniform(0.6, 0.8, N), rng.uniform(1.25, 1.6, N)
    # three copies of every point: where the phone says, too near on purpose, too far on purpose
    P = np.concatenate([C0 + D0 * DIST[:, None], C0 + D0 * (DIST * f_near)[:, None], C0 + D0 * (DIST * f_far)[:, None]])
    src3, cam0 = np.tile(SRC, 3), np.tile(C0, (3, 1))
    say = np.zeros(3 * N, np.int32); sky = np.zeros(3 * N, np.int32); thru = np.zeros(3 * N, np.int32); tre = np.zeros(3 * N, np.int32)
    print(f"  The pictures: {len(pics):,} with a pose, a label and a depth; sky shows (a cell and all its neighbours) in {n_sky_pics:,}. Tree points sampled: {N:,} (up to {PER_PIC} a picture).")
    for wi, (k, nx, ny, sky3, tree3, wd, wsure) in enumerate(pics):
        Cw = np.asarray(k["c2w"], np.float64)[:3, 3]
        dw = np.linalg.norm(P - Cw, axis=1)
        m = (dw > 0.6) & (dw < SEE_MAX_M) & (src3 != wi) & (np.linalg.norm(cam0 - Cw, axis=1) >= APART_M)
        ix = np.flatnonzero(m)
        if not len(ix):
            continue
        x, y, ok = PX.project(k, P[ix], nx, ny)
        xi, yi = np.rint(x).astype(np.int64), np.rint(y).astype(np.int64)
        ok &= (xi >= 1) & (yi >= 1) & (xi < nx - 1) & (yi < ny - 1)
        ix, xi, yi = ix[ok], xi[ok], yi[ok]
        if not len(ix):
            continue
        dd, su, dp = wd[yi, xi], wsure[yi, xi], dw[ix]
        gap = np.maximum(1.0, 0.25 * dp)
        hidden = su & (dd > 0.3) & (dd < dp - gap)
        through = su & (dd > dp + gap) & ~hidden
        s_ = sky3[yi, xi] & ~hidden
        t_ = tree3[yi, xi] & ~hidden & ~s_ & ~through
        speak = s_ | through | t_
        np.add.at(say, ix[speak], 1); np.add.at(sky, ix[s_], 1); np.add.at(thru, ix[through & ~s_], 1); np.add.at(tre, ix[t_], 1)
    judged = say >= MIN_SAY
    refuted = judged & ((sky + thru) * 2 >= say)
    by_sky = judged & (sky * 2 >= say)
    backed = judged & (tre * 5 >= say * 4)
    R, NEAR, FAR = slice(0, N), slice(N, 2 * N), slice(2 * N, 3 * N)
    sky1, sky2, sky3n = judged & (sky >= 1), judged & (sky >= 2), judged & (sky >= 3)
    thr2 = judged & (thru >= 2)

    def pc(x, m):
        return f"{100 * x[m].mean():.0f}%" if m.sum() else "-"

    def row(nm, m):
        if m.sum() < 150:
            return f"     {nm}: too few ({int(m.sum()):,})"
        j = judged[R] & m
        jn, jf = judged[NEAR] & m, judged[FAR] & m
        return (f"     {nm}: {int(m.sum()):,} points, {int(j.sum()):,} judged; REFUTED {pc(refuted[R], j)} (by sky alone {pc(by_sky[R], j)}), backed {pc(backed[R], j)}"
                f" | wrong on purpose, too near: refuted {pc(refuted[NEAR], jn)}, backed {pc(backed[NEAR], jn)}; too far: refuted {pc(refuted[FAR], jf)}, backed {pc(backed[FAR], jf)}")

    def row2(nm, m):
        if m.sum() < 150:
            return f"     {nm}: too few ({int(m.sum()):,})"
        j, jn, jf = judged[R] & m, judged[NEAR] & m, judged[FAR] & m
        return (f"     {nm}: {int(j.sum()):,} judged; sky there in 1 picture or more {pc(sky1[R], j)}, 2 or more {pc(sky2[R], j)}, 3 or more {pc(sky3n[R], j)}; seen through by 2 or more {pc(thr2[R], j)}"
                f" | too near on purpose: {pc(sky1[NEAR], jn)}, {pc(sky2[NEAR], jn)}, {pc(sky3n[NEAR], jn)}; {pc(thr2[NEAR], jn)}"
                f" | too far on purpose: {pc(sky1[FAR], jf)}, {pc(sky2[FAR], jf)}, {pc(sky3n[FAR], jf)}; {pc(thr2[FAR], jf)}")

    every = np.ones(N, bool)
    print("  A STRICTER READING: ANY PICTURE THAT SHOWS SKY THERE COUNTS (not half of them), by distance then by confidence past 13 ft:")
    print(row2("all", every))
    for bi, (_lo, _hi, bn) in enumerate(BANDS):
        print(row2(bn, BAND == bi))
    for lo, hi, cn in CONFS:
        print(row2("confidence " + cn, (CONF >= lo) & (CONF < hi) & (BAND > 0)))
    print(f"  THE PHONE'S CONFIDENCE ON TREE CELLS: " + ", ".join(f"{cn} {100 * ((CONF >= lo) & (CONF < hi)).mean():.0f}%" for lo, hi, cn in CONFS) + ".")
    print(f"  JUDGED = {MIN_SAY} pictures or more, taken {APART_M * 3.28084:.0f} ft or more from the point's own, have a say. REFUTED = half or more of them see sky there or see through. BACKED = four in five see tree there.")
    print("  EVERY TREE POINT:")
    print(row("all", every))
    print(row("green in its picture", GREEN))
    print(row("not green", ~GREEN))
    print("  BY HOW FAR THE PHONE SAYS IT IS:")
    for bi, (_lo, _hi, bn) in enumerate(BANDS):
        print(row(bn, BAND == bi))
    print("  BY THE PHONE'S OWN CONFIDENCE IN THE DEPTH (all distances):")
    for lo, hi, cn in CONFS:
        print(row(cn, (CONF >= lo) & (CONF < hi)))
    print("  BY CONFIDENCE, PAST 13 FT ONLY (what the 13 ft rule leaves out today):")
    for lo, hi, cn in CONFS:
        print(row(cn, (CONF >= lo) & (CONF < hi) & (BAND > 0)))
    print("  BY CONFIDENCE, PAST 13 FT, GREEN:")
    for lo, hi, cn in CONFS:
        print(row(cn, (CONF >= lo) & (CONF < hi) & (BAND > 0) & GREEN))
    # what a rule would keep: past 13 ft, judged and not refuted
    far = BAND > 0
    j = judged[R] & far
    print(f"  PAST 13 FT: {int(far.sum()):,} sampled points; judged {int(j.sum()):,} ({pc(judged[R], far)}); of the judged, not refuted {pc(~refuted[R], j)}; backed {pc(backed[R], j)}. The same too near on purpose: not refuted {pc(~refuted[NEAR], judged[NEAR] & far)}; too far: {pc(~refuted[FAR], judged[FAR] & far)}.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
