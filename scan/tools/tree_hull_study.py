"""
A TREE'S SHAPE FROM ITS OUTLINE AGAINST THE SKY, SEEN FROM MANY PLACES (core session, 2026-12-09)

The owner, 2026-12-09, after the matching of small patches between pictures failed (docs/SCAN-PLAN.md 188): "things
naturally look different at different distances and angles. These are 3d objects with opacity and their own depth.
We're not trying to reconstruct everything on the level of a single twig, leaf, board, etc. were trying to see overall
shape... It's the silhouette that matters most." And the standing idea (2026-11-24): "comparing whether or not tree or
sky is visible from a position".

So no patch is matched here. The air over the walk is cut into half-metre blocks, and every picture says of the blocks
its lines pass through one of three things:

  EMPTY, surely: the line ends in SKY (and the cells round it are sky too: a picture's pointing is about a degree off,
         188); or the phone's own sure depth lies well past the block; or the line ends on the GROUND well past it.
  TREE, maybe:   the line ends on something the phone calls a tree. The tree is somewhere along it.
  nothing:       anything else (a wall may stand before the block or behind it).

A block is kept as TREE when no picture (or hardly any) says empty, and lines to a tree pass through it from places
round it, not from one side only. What 151 took out was not this: it stood a whole column over a near tree cell and let
one far line place a point in it. Here a block over the house that only ever had a far tree behind it is cut away by
the first picture that sees sky or roof through it from the side; where nobody ever looked from the side it stays in
doubt, and is counted apart ("one side only").

THE JUDGE IS THE WALK ITSELF: every fifth picture is left out, the shape made from the rest, and the left-out pictures
asked: where the shape stands before a cell that is sky or tree, which is it? And of their tree cells, how many does
the shape cover?

    python scan/tools/tree_hull_study.py <twin dir> [block=0.5] [reach=40]

Reads keys-*.json, key-*.rdepth, key-*.sem, track-*.bin. Prints counts, shares, heights and distances only: no places.
"""
import json
import os
import re
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

FT = 3.28084
SKY, BUILDING, TREE, ROAD, SIDEWALK, TERRAIN = 1, 2, 3, 4, 5, 6
MARGIN_M = 0.75            # a block is said empty only when the thing seen lies this far past it
EMPTY_SHARE = 0.05         # a block stays when under this share of its lines said empty (labels and poses err)
MIN_TREE = 6               # tree lines through a block
PAD_M, UP_M, DOWN_M = 20.0, 22.0, 2.5


def load(d):
    import segment_study as SS
    keys = []
    for n in sorted(x for x in os.listdir(d) if re.fullmatch(r"keys-\d+\.json", x)):
        keys += json.load(open(os.path.join(d, n)))
    keys = [k for k in keys if os.path.exists(os.path.join(d, k["name"].replace(".jpg", ".sem"))) and os.path.exists(os.path.join(d, k["name"].replace(".jpg", ".rdepth")))]
    SS.pose_keys(keys, SS.read_track(d))
    out = []
    for k in keys:
        if k.get("c2w") is None:
            continue
        b = np.fromfile(os.path.join(d, k["name"].replace(".jpg", ".sem")), dtype=np.uint8)
        r = np.fromfile(os.path.join(d, k["name"].replace(".jpg", ".rdepth")), dtype="<u2")
        if len(r) < 2:
            continue
        nx, ny = int(r[0]), int(r[1])
        if nx < 8 or ny < 8 or len(r) < 2 + 2 * nx * ny or len(b) < 4 + nx * ny:
            continue
        k["nx"], k["ny"] = nx, ny
        k["dist"] = (r[2:2 + nx * ny].astype(np.float32) / 1000.0).reshape(ny, nx)
        k["conf"] = (r[2 + nx * ny:2 + 2 * nx * ny].astype(np.float32) / 255.0).reshape(ny, nx)
        k["lab"] = b[4:4 + nx * ny].reshape(ny, nx)
        out.append(k)
    return out


def see(k, P, reach):
    """What picture k says of points P (n, 3): -> (in view (n,), cell x, cell y, distance m)."""
    V = np.asarray(k["c2w"], np.float64)
    Pm = np.asarray(k["proj"], np.float64).reshape(4, 4).T
    rel = P - V[:3, 3].astype(np.float32)
    cam = rel @ V[:3, :3].astype(np.float32)
    w = cam @ Pm[3, :3].astype(np.float32) + np.float32(Pm[3, 3])
    front = w > 0.3
    w = np.where(front, w, 1.0)
    x = ((cam @ Pm[0, :3].astype(np.float32) + np.float32(Pm[0, 3])) / w + 1) / 2 * k["nx"]
    y = (1 - (cam @ Pm[1, :3].astype(np.float32) + np.float32(Pm[1, 3])) / w) / 2 * k["ny"]
    ix, iy = np.floor(x).astype(np.int32), np.floor(y).astype(np.int32)
    ok = front & (ix >= 0) & (iy >= 0) & (ix < k["nx"]) & (iy < k["ny"])
    dist = np.sqrt((rel * rel).sum(1))
    ok &= dist <= reach
    return ok, ix, iy, dist


def says(k):
    """A picture's cells -> (sky for sure (the 3 x 3 round it sky too), tree, how far the line surely runs free (m; 0 unknown))."""
    from scipy.ndimage import minimum_filter
    lab = k["lab"]
    sky = minimum_filter((lab == SKY).astype(np.uint8), size=3, mode="nearest") > 0
    tree = lab == TREE
    sure = (k["conf"] >= 0.5) & (k["dist"] > 0.4)
    free = np.where(sure, k["dist"], 0.0).astype(np.float32)
    # the ground past a block: cells the phone calls ground, their distance by the picture's own ground height (the sure
    # ground cells' middle height under the camera; no carrying height assumed) where the depth did not reach
    V = np.asarray(k["c2w"], np.float64)
    Pi = np.linalg.inv(np.asarray(k["proj"], np.float64).reshape(4, 4).T)
    jj, ii = np.mgrid[0:k["ny"], 0:k["nx"]]
    u, v = 2 * (ii.ravel() + 0.5) / k["nx"] - 1, 1 - 2 * (jj.ravel() + 0.5) / k["ny"]
    a4 = np.stack([u, v, -np.ones_like(u), np.ones_like(u)], 1) @ Pi.T
    b4 = np.stack([u, v, np.ones_like(u), np.ones_like(u)], 1) @ Pi.T
    dw = (b4[:, :3] / b4[:, 3:4] - a4[:, :3] / a4[:, 3:4]) @ V[:3, :3].T
    dy = (dw[:, 1] / np.linalg.norm(dw, axis=1)).reshape(k["ny"], k["nx"])
    grd = np.isin(lab, (ROAD, SIDEWALK, TERRAIN))
    gs = grd & sure & (k["dist"] < 6.0)
    if gs.sum() >= 30:
        camh = float(np.median(-(dy[gs] * k["dist"][gs])))
        if 0.5 < camh < 4.0:
            far_g = grd & ~sure & (dy < -0.05)
            free = np.where(far_g, np.minimum(camh / np.maximum(-dy, 1e-3), 60.0), free).astype(np.float32)
    return sky, tree, free


def build(keys, P, reach):
    """Every picture's word on every block -> tree lines, empty words, the sides the tree lines came from (8 bits)."""
    n = len(P)
    T = np.zeros(n, np.uint16); E = np.zeros(n, np.uint16); bins = np.zeros(n, np.uint8)
    O = build.other = np.zeros(n, np.uint16)       # lines through a block that end on something else (a wall, the ground), not known to be hidden from it
    for k in keys:
        sky, tree, free = says(k)
        ok, ix, iy, dist = see(k, P, reach)
        g = np.flatnonzero(ok)
        if not len(g):
            continue
        cx, cy, dd = ix[g], iy[g], dist[g]
        emp = sky[cy, cx] | (free[cy, cx] > dd + MARGIN_M)
        tr = tree[cy, cx] & ~emp
        E[g[emp]] += 1
        # something else at the line's end, and no sure depth nearer than the block: a true crown block would have been
        # called tree here (unless a wall stands before it, which the phone's depth past 13 ft cannot say)
        oth = ~emp & ~tr & ~((free[cy, cx] > 0) & (free[cy, cx] < dd))
        O[g[oth]] += 1
        gt = g[tr]
        T[gt] += 1
        C = np.asarray(k["c2w"], np.float64)[:3, 3]
        b = (np.floor((np.arctan2(C[0] - P[gt, 0], C[2] - P[gt, 2]) + np.pi) / (np.pi / 4)).astype(np.int64)) % 8
        bins[gt] |= (1 << b).astype(np.uint8)
    return T, E, bins


def spread_of(bins):
    """From the 8 side bits: the widest turn between two sides tree lines came from, in eighths of a circle (0-4)."""
    out = np.zeros(len(bins), np.uint8)
    for a in range(8):
        for b in range(a + 1, 8):
            both = ((bins >> a) & 1) & ((bins >> b) & 1)
            d = min(b - a, 8 - (b - a))
            out = np.maximum(out, (both * d).astype(np.uint8))
    return out


def main():
    a = sys.argv[1:]
    if not a or not os.path.isdir(a[0]):
        print("usage: tree_hull_study.py <twin dir> [block=0.5] [reach=40]")
        return 1
    arg = lambda nm, dv: next((float(x.split("=")[1]) for x in a[1:] if x.startswith(nm + "=")), dv)
    S, reach = arg("block", 0.5), arg("reach", 40.0)
    keys = load(a[0])
    print(f"  The pictures: {len(keys):,} with a pose, the phone's labels and its depth.")
    if len(keys) < 50:
        print("  Too few pictures.")
        return 0
    cams = np.array([np.asarray(k["c2w"], np.float64)[:3, 3] for k in keys])
    lo = np.array([cams[:, 0].min() - PAD_M, cams[:, 1].min() - DOWN_M, cams[:, 2].min() - PAD_M])
    hi = np.array([cams[:, 0].max() + PAD_M, cams[:, 1].max() + UP_M, cams[:, 2].max() + PAD_M])
    dims = np.maximum(1, np.ceil((hi - lo) / S).astype(int))
    if dims.prod() > 6_000_000:
        S = float(S * (dims.prod() / 6_000_000) ** (1 / 3)); dims = np.maximum(1, np.ceil((hi - lo) / S).astype(int))
    gx, gy, gz = np.meshgrid(np.arange(dims[0]), np.arange(dims[1]), np.arange(dims[2]), indexing="ij")
    P = (lo + (np.stack([gx.ravel(), gy.ravel(), gz.ravel()], 1) + 0.5) * S).astype(np.float32)
    foot = float(np.median(cams[:, 1])) - 1.4          # about where the ground is, only to say heights by
    print(f"  The air cut up: {dims[0]} x {dims[2]} x {dims[1]} blocks of {S * FT:.1f} ft ({len(P):,}); a picture speaks of blocks within {reach * FT:.0f} ft.")
    lab_all = np.concatenate([k["lab"].ravel() for k in keys])
    print(f"  What the phone calls its cells: sky {100 * (lab_all == SKY).mean():.0f}%, tree {100 * (lab_all == TREE).mean():.0f}%, building {100 * (lab_all == BUILDING).mean():.0f}%, ground {100 * np.isin(lab_all, (ROAD, SIDEWALK, TERRAIN)).mean():.0f}%.")

    def shape(T, E, bins):
        spr = spread_of(bins)
        clean = (T >= MIN_TREE) & (E <= EMPTY_SHARE * (T.astype(np.float32) + E))
        return clean, spr

    def tell(nm, T, E, bins):
        clean, spr = shape(T, E, bins)
        h = (P[:, 1] - foot) * FT
        cube = (S * FT) ** 3
        cut = (T >= MIN_TREE) & ~clean
        print(f"  {nm}: blocks with {MIN_TREE} tree lines or more {int((T >= MIN_TREE).sum()):,}; CUT AWAY by sky, depth or ground seen through them {int(cut.sum()):,} ({100 * cut.sum() / max(1, (T >= MIN_TREE).sum()):.0f}%); LEFT {int(clean.sum()):,}.")
        for lbl, m in (("seen from ONE SIDE ONLY (in doubt: a far tree behind would do the same)", clean & (spr <= 1)),
                       ("seen from sides a quarter turn apart or more", clean & (spr >= 2)),
                       ("  of them from sides nearly opposite", clean & (spr >= 3))):
            if not m.any():
                print(f"     {lbl}: none.")
                continue
            hb = [int(((h >= a_) & (h < b_) & m).sum()) for a_, b_ in ((-99, 6), (6, 12), (12, 25), (25, 40), (40, 999))]
            print(f"     {lbl}: {int(m.sum()):,} blocks ({m.sum() * cube:,.0f} cubic ft); by height under 6 ft {hb[0]:,}, 6-12 ft {hb[1]:,}, 12-25 ft {hb[2]:,}, 25-40 ft {hb[3]:,}, 40 ft up {hb[4]:,}; "
                  f"standing on {len(np.unique((gx.ravel()[m] * dims[2] + gz.ravel()[m]))) * (S * FT) ** 2:,.0f} sq ft of ground.")
        return clean, spr

    T, E, bins = build(keys, P, reach)
    O = build.other
    tell("ALL THE PICTURES", T, E, bins)
    # A CROWN IS CALLED TREE FROM EVERYWHERE: of all the lines through a block, how many end on a tree
    clean0, spr0 = shape(T, E, bins)
    sh = T / np.maximum(1, T.astype(np.float32) + E + O)
    h0 = (P[:, 1] - foot) * FT
    for need in (0.8, 0.9, 0.97):
        m = clean0 & (sh >= need)
        hb = [int(((h0 >= a_) & (h0 < b_) & m).sum()) for a_, b_ in ((-99, 6), (6, 12), (12, 25), (25, 40), (40, 999))]
        print(f"     AND CALLED TREE BY {int(need * 100)}% OR MORE OF ALL THE LINES THROUGH IT: {int(m.sum()):,} blocks ({int((m & (spr0 >= 2)).sum()):,} from sides a quarter turn apart); by height under 6 ft {hb[0]:,}, 6-12 ft {hb[1]:,}, 12-25 ft {hb[2]:,}, 25-40 ft {hb[3]:,}, 40 ft up {hb[4]:,}; "
              f"standing on {len(np.unique((gx.ravel()[m] * dims[2] + gz.ravel()[m]))) * (S * FT) ** 2:,.0f} sq ft of ground.")

    # THE JUDGE: every fifth picture left out
    held = keys[2::5]; rest = [k for i, k in enumerate(keys) if i % 5 != 2]
    T2, E2, b2 = build(rest, P, reach)
    O2 = build.other
    clean, spr = shape(T2, E2, b2)
    sh2 = T2 / np.maximum(1, T2.astype(np.float32) + E2 + O2)
    grid = np.zeros(tuple(dims), np.uint8)
    grid[gx.ravel()[clean], gy.ravel()[clean], gz.ravel()[clean]] = np.where(sh2[clean] >= 0.97, 4, np.where(sh2[clean] >= 0.9, 3, np.where(spr[clean] >= 2, 2, 1)))
    # A CROWN WITH HOLES IN IT (the owner, 2026-12-09: "3d objects with opacity"): no line's sky is a veto; a block is
    # kept by the SHARE of all the lines through it that end on tree, sky and all else counted against (tiers 5-7)
    soft = (T2 >= MIN_TREE) & (spr >= 2)
    for tier_, need_ in ((5, 0.5), (6, 0.65), (7, 0.8)):
        m_ = soft & (sh2 >= need_)
        g_ = grid[gx.ravel()[m_], gy.ravel()[m_], gz.ravel()[m_]]
        grid[gx.ravel()[m_], gy.ravel()[m_], gz.ravel()[m_]] = np.maximum(g_, 0) | (1 << (tier_ - 1))
    h2 = (P[:, 1] - foot) * FT
    for need_ in (0.5, 0.65, 0.8):
        m_ = soft & (sh2 >= need_)
        hb = [int(((h2 >= a_) & (h2 < b_) & m_).sum()) for a_, b_ in ((-99, 6), (6, 12), (12, 25), (25, 40), (40, 999))]
        print(f"     NO VETO, tree by {int(need_ * 100)}% or more of all lines and from sides a quarter turn apart: {int(m_.sum()):,} blocks; by height under 6 ft {hb[0]:,}, 6-12 ft {hb[1]:,}, 12-25 ft {hb[2]:,}, 25-40 ft {hb[3]:,}, 40 ft up {hb[4]:,}; "
              f"standing on {len(np.unique((gx.ravel()[m_] * dims[2] + gz.ravel()[m_]))) * (S * FT) ** 2:,.0f} sq ft of ground.")
    steps = np.arange(1.0, reach, S * 0.9, dtype=np.float32)
    R = {t_: [0, 0, 0] for t_ in range(1, 8)}       # by tier (1 any side, 2 a quarter turn): shape before sky, shape before tree, tree cells
    tree_cells = sky_cells = 0
    for k in held:
        V = np.asarray(k["c2w"], np.float64)
        Pi = np.linalg.inv(np.asarray(k["proj"], np.float64).reshape(4, 4).T)
        jj, ii = np.mgrid[0:k["ny"], 0:k["nx"]]
        sel = np.isin(k["lab"], (SKY, TREE)).ravel()
        if not sel.any():
            continue
        u, v = 2 * (ii.ravel()[sel] + 0.5) / k["nx"] - 1, 1 - 2 * (jj.ravel()[sel] + 0.5) / k["ny"]
        a4 = np.stack([u, v, -np.ones_like(u), np.ones_like(u)], 1) @ Pi.T
        b4 = np.stack([u, v, np.ones_like(u), np.ones_like(u)], 1) @ Pi.T
        dw = (b4[:, :3] / b4[:, 3:4] - a4[:, :3] / a4[:, 3:4]) @ V[:3, :3].T
        dw = (dw / np.linalg.norm(dw, axis=1, keepdims=True)).astype(np.float32)
        best = np.zeros(len(dw), np.uint8)
        for t in steps:
            q = np.floor((V[:3, 3].astype(np.float32) + dw * t - lo.astype(np.float32)) / S).astype(np.int32)
            ins = (q >= 0).all(1) & (q < dims).all(1)
            gv = grid[q[ins, 0], q[ins, 1], q[ins, 2]]
            best[ins] = np.maximum(best[ins] & 15, gv & 15) | ((best[ins] | gv) & 0xF0)
        is_tree = k["lab"].ravel()[sel] == TREE
        tree_cells += int(is_tree.sum()); sky_cells += int((~is_tree).sum())
        for tier in range(1, 8):
            hit = (best & 15) >= tier if tier <= 4 else ((best >> (tier - 1)) & 1) > 0
            R[tier][0] += int((hit & ~is_tree).sum()); R[tier][1] += int((hit & is_tree).sum())
    print(f"  THE JUDGE, {len(held):,} pictures left out and the shape made from the other {len(rest):,}: their cells that are tree {tree_cells:,}, sky {sky_cells:,}.")
    for tier, nm in ((1, "the whole shape left"), (2, "only what was seen from sides a quarter turn apart (or called tree by 90% of lines)"), (3, "only what 90% or more of all lines call tree"), (4, "only what 97% or more call tree"),
                     (5, "NO VETO, tree by 50% of lines or more"), (6, "NO VETO, 65%"), (7, "NO VETO, 80%")):
        s_, t_, = R[tier][0], R[tier][1]
        print(f"     {nm}: where it stands before a left-out picture's sky or tree, the picture says TREE {100 * t_ / max(1, s_ + t_):.0f}% of the time ({t_:,} of {s_ + t_:,}); "
              f"of the left-out pictures' tree cells it covers {100 * t_ / max(1, tree_cells):.0f}%; of their sky cells it wrongly stands before {100 * s_ / max(1, sky_cells):.1f}%.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
