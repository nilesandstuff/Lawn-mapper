"""
IS THE PHONE'S DEPTH ON A PINE BETTER THAN ON A BARE TREE? (core session, 2026-12-09)

The owner, 2026-12-09: "the new lot has lots of pines that are as visible as they'll ever be. I'm not sure if we're
being too restrictive with depth points or what... But something is definitely missing."

What is restrictive, read from surfaces.py: a tree cell's depth is kept only within 13 ft (TREE_NEAR_M), and past it
only where four pictures put a tree in one 2 ft block, 6 ft up or more. That rule was measured on the FIRST lot's bare
trees (docs/SCAN-PLAN.md 138, 142: a far tree's depth confirmed 26% of the time at 13-20 ft). A bare crown is twigs
against sky; a pine is a green wall, the kind of thing a phone's depth is good at. Nobody measured them apart, and the
labeller hardly ever says "evergreen" (187: 101 sq ft against 11,291), so they could not be told apart by name.

Here they are told apart by what the picture shows, cell by cell:
   GREEN: the cell is green in the picture (a pine in December; a bare branch is grey or brown);
   SOLID: every cell round it (5 x 5) is tree too, no sky showing through.
And the depth is judged by THE WALK AGREEING WITH ITSELF: a tree point is CONFIRMED when two other ten-second stretches
of the walk, at other times, put a tree point in the same 2 ft block. A wrong depth seldom lands where another moment's
wrong depth does.

    python scan/tools/tree_depth_study.py <twin dir>

Reads keys-*.json, key-*.jpg, key-*.rdepth, key-*.sem, track-*.bin. Prints counts, shares and heights only: no places.
"""
import json
import os
import re
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

FT = 3.28084
SKY, TREE = 1, 3
BLOCK = 0.6            # m (2 ft)
STRETCH = 10           # pictures (about seconds) to a stretch
GREEN_MIN = 0.04       # (2G - R - B) / (R + G + B): over this a cell is green
BANDS = ((0.4, 4.0, "within 13 ft"), (4.0, 6.1, "13-20 ft"), (6.1, 9.1, "20-30 ft"), (9.1, 15.2, "30-50 ft"), (15.2, 65.0, "50 ft or more"))


def main():
    a = sys.argv[1:]
    if not a or not os.path.isdir(a[0]):
        print("usage: tree_depth_study.py <twin dir>")
        return 1
    d = a[0]
    from PIL import Image
    from scipy.ndimage import minimum_filter
    import segment_study as SS
    import parallax_study as PX
    keys = []
    for n in sorted(x for x in os.listdir(d) if re.fullmatch(r"keys-\d+\.json", x)):
        keys += json.load(open(os.path.join(d, n)))
    keys = [k for k in keys if os.path.exists(os.path.join(d, k["name"]))]
    SS.pose_keys(keys, SS.read_track(d))
    keys = [k for k in keys if k.get("c2w") is not None]
    print(f"  The pictures: {len(keys):,} with a pose.")
    cams_y = np.array([np.asarray(k["c2w"], np.float64)[1, 3] for k in keys])
    foot = float(np.median(cams_y)) - 1.4            # about where the ground is, only to say heights by
    rows = []                                        # per tree point: block key, stretch, band, green, solid, sure, height
    n_tree = n_green = n_solid = n_gs = 0
    for pi, k in enumerate(keys):
        fs, fr = os.path.join(d, k["name"].replace(".jpg", ".sem")), os.path.join(d, k["name"].replace(".jpg", ".rdepth"))
        if not (os.path.exists(fs) and os.path.exists(fr)):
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
        try:
            im = np.asarray(Image.open(os.path.join(d, k["name"])).convert("RGB").resize((nx, ny), Image.BOX), np.float32)
        except Exception:
            continue
        exg = ((2 * im[..., 1] - im[..., 0] - im[..., 2]) / (im.sum(-1) + 1.0)).ravel()
        tree = lab == TREE
        solid = (minimum_filter(tree.astype(np.uint8), size=5, mode="nearest") > 0).ravel()
        tree = tree.ravel()
        green = exg >= GREEN_MIN
        n_tree += int(tree.sum()); n_green += int((tree & green).sum()); n_solid += int((tree & solid).sum()); n_gs += int((tree & green & solid).sum())
        ix = np.flatnonzero(tree & (dist > 0.4))
        if not len(ix):
            continue
        jj, ii = np.divmod(ix, nx)
        C, D = PX.rays(k, ii.astype(np.float64), jj.astype(np.float64), nx, ny)
        P = C[None, :] + D * dist[ix][:, None]
        q = np.floor(P / BLOCK).astype(np.int64)
        key = (q[:, 0] + 100000) * 400000 * 400000 + (q[:, 1] + 100000) * 400000 + (q[:, 2] + 100000)
        band = np.searchsorted([b_[1] for b_ in BANDS], dist[ix], side="left").clip(0, len(BANDS) - 1)
        rows.append(np.stack([key, np.full(len(ix), pi // STRETCH), band, green[ix], solid[ix], conf[ix] >= 0.5, np.round((P[:, 1] - foot) * 100)], 1).astype(np.int64))
    if not rows:
        print("  No tree cells with a depth.")
        return 0
    R = np.concatenate(rows)
    R[:, 0] = np.unique(R[:, 0], return_inverse=True)[1].ravel()          # the blocks numbered from 0
    print(f"  The phone's tree cells: {n_tree:,}; GREEN in the picture {100 * n_green / max(1, n_tree):.0f}%; SOLID (tree all round, no sky through) {100 * n_solid / max(1, n_tree):.0f}%; both {100 * n_gs / max(1, n_tree):.0f}%. With a depth: {len(R):,}.")
    # how many separate stretches put a tree point in each block
    ks = np.unique(R[:, 0] * 100000 + R[:, 1])
    blk, cnt = np.unique(ks // 100000, return_counts=True)
    per = cnt[np.searchsorted(blk, R[:, 0])]
    conf3 = per >= 3                      # its own stretch and two others
    h = R[:, 6] / 100.0 * FT

    def line(nm, m):
        if m.sum() < 200:
            return f"{nm}: too few ({int(m.sum()):,})"
        return f"{nm}: {int(m.sum()):,} points, the phone sure of {100 * R[m, 5].mean():.0f}%, CONFIRMED {100 * conf3[m].mean():.0f}%"

    kinds = (("GREEN AND SOLID (a pine's face)", (R[:, 3] == 1) & (R[:, 4] == 1)), ("green, sky showing near", (R[:, 3] == 1) & (R[:, 4] == 0)),
             ("not green, solid", (R[:, 3] == 0) & (R[:, 4] == 1)), ("NOT GREEN, SKY SHOWING NEAR (a bare crown)", (R[:, 3] == 0) & (R[:, 4] == 0)))
    print("  A TREE POINT CONFIRMED = two other ten-second stretches of the walk put a tree point in its 2 ft block. By how far the phone says it is:")
    for bi, (_lo, _hi, bn) in enumerate(BANDS):
        mb = R[:, 2] == bi
        print(f"     {bn}: " + "; ".join(line(nm, mb & mk) for nm, mk in kinds) + ".")
    print("  AND ONLY WHERE THE PHONE IS SURE OF ITS DEPTH:")
    for bi, (_lo, _hi, bn) in enumerate(BANDS):
        mb = (R[:, 2] == bi) & (R[:, 5] == 1)
        print(f"     {bn}: " + "; ".join(line(nm, mb & mk) for nm, mk in kinds) + ".")
    # what keeping them would add: blocks, by height, against what the 13 ft rule keeps
    hb = ((-99, 6, "under 6 ft"), (6, 12, "6-12 ft"), (12, 25, "12-25 ft"), (25, 40, "25-40 ft"), (40, 999, "40 ft up"))

    def blocks(m):
        u, i = np.unique(R[m, 0], return_index=True)
        hh = h[m][i]
        return f"{len(u):,} blocks (" + ", ".join(f"{n_} {int(((hh >= a_) & (hh < b_)).sum()):,}" for a_, b_, n_ in hb) + ")"

    near = R[:, 2] == 0
    print(f"  WHAT IS KEPT TODAY from this walk's tree depth (within 13 ft): {blocks(near)}.")
    for nm, m in (("PAST 13 FT, green and solid, confirmed", ~near & (R[:, 3] == 1) & (R[:, 4] == 1) & conf3),
                  ("past 13 ft, green (solid or not), confirmed", ~near & (R[:, 3] == 1) & conf3),
                  ("past 13 ft, any tree point, confirmed", ~near & conf3),
                  ("past 13 ft, confirmed by FOUR other stretches, any tree point", ~near & (per >= 5))):
        print(f"     {nm}: {blocks(m)}.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
