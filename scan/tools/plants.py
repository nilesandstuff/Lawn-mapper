"""
THE PLANTS A WALK SAW, TAKEN AT FACE VALUE (core session, 2026-11-23).

The owner, after marking 11 trunks and looking at the four the trunk finder had wrong (two evergreen shrubs, a shrub
hydrangea, and a phantom 16 in from a real tree): "Maybe marking trunks specifically is attempting to get too
precise... Maybe we should just mark trees in general and take their shapes at face value (but clean up the noise).
And I'm noticing that the arcore scene semantics labels basically all vegetation as tree... But for the purposes of
calculating shade, I guess that's actually not a big deal. So maybe anything over 3 feet that the phone calls a tree,
is a tree."

So: no judging what a thing IS beyond "a plant that stands over 3 ft". The walk's own kept points voted tree or plant
(studies.py VOTE_KINDS; view-kind.bin), after the start cut and without the flagged spikes, are gathered on a 1 ft
plan grid; each cell keeps how low and how high plant was seen in it WITHOUT A BREAK (a run: read upward, over 2 ft
with no plant point ends it; a cell may hold two, a shrub and a branch over it). What stays:

  - a plant point only where plant outvotes everything else seen in the same cubic foot (the owner's look,
    2026-11-23: plant "creeped up the walls of the house and consumed part of my front porch");
  - a run of MIN_PTS points or more whose top is MIN_TOP (3 ft) or more over the ground;
  - HIGH_FT (8 ft) or more up, where the phone is far from what it sees: the points no run took, read again on 3 ft
    cells with a 6 ft break allowed, a run of HIGH_PTS or more drawn over its whole 3 ft cell (the owner, 2026-11-23:
    "stricter towards the ground... and looser up high and far away");
  - joined to its neighbours into a shape; a shape of under MIN_CELLS cells, under MIN_SHAPE_PTS points, or seen in
    fewer than two separate seconds of the walk, is noise and is dropped.

What it does NOT do: tell a trunk from a shrub (trunks.py still does, for a landmark; nothing is judged by it here),
see a crown (the phone's depth reaches about 13 ft and gets almost nothing from bare branches: the lidar has the
crown), or take out a shape drawn twice by a walk that slid (it is drawn a little fat instead).

THE GROUND UNDER A POINT (2026-12-23, docs/TWIN-TUNING.md 3; ground_under, below). A plant's height is its height over the
ground, and the ground the phone wrote under a point past 20 ft, and under every point of its once-a-second wide look, is
not the ground there: it is the crosshair's running average, the ground near the phone. On a slope a shrub 25 ft uphill
was drawn floating and one downhill was not drawn at all. With --lidar those points get the walk's OWN near ground where
it stood on or looked at that spot from near, and otherwise the lidar's ground put at the height the walk stands at just
then. Without it, or with TUNE_OLD=plantground, the ground the phone wrote, as before.

    python scan/tools/plants.py <twin dir> [out plants.json] [--lidar <the lidar's squares, lidar-built.mjs's json>]
    python scan/tools/plants.py --selftest        (scan/tools/plants_selftest.py)

Kept: plants.json, { v, frame, cellM, startCutS, shapes: [{ id, y, top, areaM2, points, cells: [[x, z, bottom, top]] }] }
in the walk's own frame (ARCore session, metres, y up; bottom and top over the shape's ground y). Prints counts and
sizes only: no places.
"""
import json
import os
import re
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import trunks as TR  # noqa: E402

# the tuning steps turned back: words in the environment variable TUNE_OLD (docs/TWIN-TUNING.md); here "plantground"
OLD = set(re.split(r"[\s,]+", os.environ.get("TUNE_OLD", "")))

NEW = re.split(r"[\s,]+", os.environ.get("TUNE_NEW", ""))          # and steps on trial, TUNE_NEW

FT = 3.28084
# NO PLANT IS DRAWN FROM A POINT SEEN FROM FARTHER THAN THIS, on trial (ft; 0: any; TUNE_NEW=plantfar=49; 2026-12-23, docs/TWIN-TUNING.md 6.22):
# against the video twin the walks' plant was right 71-84% of the time out to 33 ft, 45% at 33-49 ft, 23% past 49 ft
PLANT_FAR_FT = next((float(w.split("=")[1]) for w in NEW if w.startswith("plantfar=")), 0.0)
CELL = 0.3048          # m: the plan grid, 1 ft
MIN_TOP = 0.9144       # m: 3 ft, the owner's line ("anything over 3 feet that the phone calls a tree, is a tree")
MIN_PTS = 5            # points in a run (a cell's plant seen without a break), at the least
GAP_FT = 2.0           # ft: a break longer than this with no plant point in it ends a run
HIGH_FT = 8.0          # ft: from here up the phone is far from what it sees, and the rule is looser
COARSE = 3             # the cells up high are this many feet square
HIGH_GAP_FT = 6.0      # ft: up high, a break longer than this ends a run
HIGH_PTS = 6           # points in a run up high (in COARSE x COARSE ft), at the least
CROWN_PATCH = 3        # coarse cells that touch, at the least, for what is seen up high to be a crown
MIN_CELLS = 3          # cells in a shape, at the least (3 sq ft)
MIN_SHAPE_PTS = 40     # points in a shape, at the least
TOP = 20.0             # m over the ground: above this is a stray
OTHER = ("built", "fence", "paved", "movable", "grass", "bare ground", "water")   # what outvotes a plant in a cubic foot
WANT = ("tree", "plant")
# BUILT THINGS AT FACE VALUE (2026-11-23, the walk's next part of the fused model: the owner's "best possible
# representation of reality"). The lidar draws a wall 2 ft in from a roof's edge by rule (structures.js wallsOf) and
# hardly sees a porch, a pillar or a low wall; a walk sees them where they stand. The same rules as the plants, on
# the points voted built or fence, outvoted by plant and the rest, from BUILT_MIN_TOP up (a 2 ft porch slab counts).
BUILT = ("built", "fence")
BUILT_OTHER = ("tree", "plant", "paved", "movable", "grass", "bare ground", "water")
BUILT_MIN_TOP = 0.45   # m: a foot and a half


def near_enough(recs, trk, far_ft=None):
    """Which points were seen from within far_ft of the phone, by where it was at their moment. A walk without a track: all."""
    far_ft = PLANT_FAR_FT if far_ft is None else far_ft
    if not far_ft or trk is None or len(trk) < 2 or not len(recs):
        return np.ones(len(recs), bool)
    i = np.clip(np.searchsorted(trk[:, 0], recs[:, 0]), 1, len(trk) - 1); i = np.where(np.abs(trk[i - 1, 0] - recs[:, 0]) < np.abs(trk[i, 0] - recs[:, 0]), i - 1, i)
    return ~(np.linalg.norm(recs[:, 2:5].astype(np.float64) - trk[i, 1:4], axis=1) * FT > far_ft)


def shapes_of(recs, kind, flags, cut_s=0.0, fit=None, want=WANT, other_kinds=OTHER, min_top=MIN_TOP):
    """-> (shapes, stats). recs (n, 6) [t, odo, x, y, z, ground]; kind the voted kinds; flags the labels' flags byte.
    fit: { theta, tx, ty, s } (the walk's corners' one fit, scan/lib/align.js: the walk's level [x, -z] to the map's
    [east, north], with the phone's scale s): when given, the points are put on the map FIRST and gridded there, so
    the cells are the map's own square feet; a cell's [x, z] is then [east, north] in the map's metres, and the
    heights are stretched by s as the distances are (the phone's scale read on the level; taken to hold upward)."""
    st = {"points": int(len(recs)), "kinds": kind is not None}
    if kind is None or not len(recs):
        return [], st
    t_, x_, y_, z_, g_ = (recs[:, i].astype(np.float64) for i in (0, 2, 3, 4, 5))
    h_ = y_ - g_
    if fit:
        k_ = float(fit.get("s") or 1.0)
        c_, s_ = np.cos(fit["theta"]) * k_, np.sin(fit["theta"]) * k_
        u_, v_ = x_, -z_
        x_, z_ = c_ * u_ - s_ * v_ + fit["tx"], s_ * u_ + c_ * v_ + fit["ty"]
        h_ = h_ * k_
    veg = np.isin(kind, [TR.KINDS.index(k) for k in want])   # "veg": the kinds asked for (plants by default; built things: BUILT)
    base = np.isfinite(h_) & np.isfinite(x_) & np.isfinite(z_) & (t_ >= cut_s) & ((flags & 3) == 0) & (h_ >= 0.15) & (h_ <= TOP)
    ok = veg & base
    st.update({"plant": int(veg.sum()), "used": int(ok.sum())})
    if ok.sum() < MIN_SHAPE_PTS:
        return [], st
    # NOT WHERE THE WALK SAW SOMETHING BUILT (the owner's look, 2026-11-23: "a couple plant columns that creeped up the
    # walls of the house and consumed part of my front porch (a 2 foot high concrete slab and light tan
    # pillars/columns)"). The phone calls a good deal that is not a plant "tree". So a plant point counts only where
    # plant OUTVOTES everything else the walk saw in the same cubic foot (and half of the most in a cubic foot beside
    # it on the level: a wall's points scatter across a cell's edge). By the cubic foot and not by the whole column,
    # so a shrub against a wall keeps its own height (the wall behind it is hidden there) and loses only what was
    # "plant" up the wall above it.
    other = base & np.isin(kind, [TR.KINDS.index(k) for k in other_kinds])
    vi = np.stack([np.floor(x_ / CELL), np.floor(z_ / CELL), np.floor(h_ / CELL)], 1).astype(np.int64)
    lo3 = vi[base].min(0)
    vi -= lo3
    d1, d2 = int(vi[base][:, 1].max()) + 3, int(vi[base][:, 2].max()) + 1
    vkey = ((vi[:, 0] + 1) * d1 + (vi[:, 1] + 1)) * d2 + vi[:, 2]
    ok_keys, ok_n = np.unique(vkey[ok], return_counts=True)
    ot_keys, ot_n = np.unique(vkey[other], return_counts=True)

    def others_at(keys):
        if not len(ot_keys):
            return np.zeros(len(keys))
        j_ = np.clip(np.searchsorted(ot_keys, keys), 0, len(ot_keys) - 1)
        return np.where(ot_keys[j_] == keys, ot_n[j_], 0).astype(np.float64)
    beside = np.max(np.stack([others_at(ok_keys + dk) for dk in (d1 * d2, -d1 * d2, d2, -d2)]), axis=0)
    wins = ok_n > others_at(ok_keys) + 0.5 * beside
    won = np.zeros(len(recs), bool)
    won[ok] = wins[np.searchsorted(ok_keys, vkey[ok])]
    st.update({"outvoted": int(ok.sum() - won.sum()), "cubes": int(len(ok_keys)), "cubesOutvoted": int((~wins).sum())})
    ok = won
    if ok.sum() < MIN_SHAPE_PTS:
        return [], st
    x, z, h, g, t = x_[ok], z_[ok], h_[ok], g_[ok], t_[ok]
    ci, cj = np.floor(x / CELL).astype(np.int64), np.floor(z / CELL).astype(np.int64)
    i0, j0 = ci.min(), cj.min()
    ci -= i0; cj -= j0
    W, H = int(ci.max()) + 1, int(cj.max()) + 1
    key = ci * H + cj
    # EACH CELL'S PLANT, ONLY AS HIGH AND AS LOW AS IT WAS SEEN WITHOUT A BREAK (the owner's second look, 2026-11-23:
    # "There's still 3 or 4 plant columns that are just too tall. Zooming in I'm not really seeing any plant points
    # within the excessive tall columns"). The first cut took a cell's 5th and 95th height; with under twenty points
    # in a cell the 95th IS the highest, so one stray point 30 ft up drew a box from a shrub to it. Now a cell's
    # points are read upward: a break of more than GAP_FT feet with nothing in it ends a RUN, and a run is a box only
    # with MIN_PTS points or more and its top MIN_TOP or more up. So a stray point is no box, and a branch seen over a
    # shrub is its own box with air between them.
    o = np.lexsort((h, key))
    ks, hs = key[o], h[o]
    newrun = np.r_[True, (np.diff(ks) != 0) | (np.diff(hs) > GAP_FT * 0.3048)]
    rs = np.flatnonzero(newrun)
    re_ = np.r_[rs[1:], len(ks)]
    rn = re_ - rs
    rlo, rhi, rcell = hs[rs], hs[re_ - 1], ks[rs]
    good = (rn >= MIN_PTS) & (rhi >= min_top)
    run_of = np.cumsum(newrun) - 1
    used_pt = np.zeros(len(key), bool); used_pt[o] = good[run_of]
    box_cell, box_lo, box_hi = [rcell[good]], [rlo[good]], [rhi[good]]
    # LOOSER UP HIGH (the owner's third look, 2026-11-23: the false tall columns "are gone. But the sparse trees also
    # lost a lot. Maybe the rule should be stricter towards the ground (and when viewed more directly from up close)
    # and looser up high and far away?"). What is HIGH_FT or more up is far from the phone, where its depth is coarse
    # and a bare crown gives a few points to the square foot. So the points up there that no run took are read again
    # on cells COARSE feet square: upward, a break of over HIGH_GAP_FT ends a run, and a run of HIGH_PTS points or
    # more is crown, drawn over the whole coarse cell. The grain is matched to what the phone can tell that far away;
    # a stray point or two over a shrub is still no box.
    hi_pt = ~used_pt & (h >= HIGH_FT * 0.3048)
    st.update({"highLeft": int(hi_pt.sum())})
    crown_runs = 0
    if hi_pt.sum() >= HIGH_PTS:
        H3 = H // COARSE + 1
        ck = (ci[hi_pt] // COARSE) * H3 + (cj[hi_pt] // COARSE)
        hh = h[hi_pt]
        idx_hi = np.flatnonzero(hi_pt)
        o2 = np.lexsort((hh, ck))
        k2, h2 = ck[o2], hh[o2]
        nr2 = np.r_[True, (np.diff(k2) != 0) | (np.diff(h2) > HIGH_GAP_FT * 0.3048)]
        s2 = np.flatnonzero(nr2); e2 = np.r_[s2[1:], len(k2)]
        g2 = (e2 - s2) >= HIGH_PTS
        # A CROWN IS BROAD: a crown run stays only in a patch of CROWN_PATCH coarse cells or more that touch (27 sq ft).
        # One or two alone are what the too-tall columns over the shrubs were, three feet wide this time.
        if g2.any():
            from scipy import ndimage as _nd
            W3 = W // COARSE + 1
            cg = np.zeros((W3, H3), bool)
            cg[k2[s2[g2]] // H3, k2[s2[g2]] % H3] = True
            cl, _ = _nd.label(cg, structure=np.ones((3, 3), int))
            size = np.bincount(cl.reshape(-1))
            patch = size[cl[k2[s2] // H3, k2[s2] % H3]] >= CROWN_PATCH
            st["crownAlone"] = int((g2 & ~patch).sum())
            g2 &= patch
        crown_runs = int(g2.sum())
        used_pt[idx_hi[o2]] = g2[np.cumsum(nr2) - 1]
        for a, b in zip(s2[g2], e2[g2]):
            I, J = int(k2[a]) // H3, int(k2[a]) % H3
            ii, jj = np.meshgrid(np.arange(I * COARSE, min(W, (I + 1) * COARSE)), np.arange(J * COARSE, min(H, (J + 1) * COARSE)), indexing="ij")
            cells_ = (ii * H + jj).reshape(-1)
            box_cell.append(cells_); box_lo.append(np.full(len(cells_), h2[a])); box_hi.append(np.full(len(cells_), h2[b - 1]))
    box_cell, box_lo, box_hi = np.concatenate(box_cell), np.concatenate(box_lo), np.concatenate(box_hi)
    st.update({"cells": int(len(np.unique(ks))), "runs": int(len(rs)), "runsKept": int(good.sum()), "cellsOver": int(len(np.unique(rcell[good]))), "crownRuns": crown_runs,
               "crownPts": int(used_pt.sum() - good[run_of].sum()), "strays": int((~used_pt & (h >= min_top)).sum()), "low": int(rn[rhi < min_top].sum())})
    if not len(box_cell):
        return [], st
    from scipy import ndimage
    grid = np.zeros(W * H, bool); grid[box_cell] = True
    lab, ng = ndimage.label(grid.reshape(W, H), structure=np.ones((3, 3), int))
    lab = lab.reshape(-1)
    of_pt = np.where(used_pt, lab[key], 0)                  # each point's shape, 0 for none
    box_shape = lab[box_cell]
    out, small, thin, once = [], 0, 0, 0
    for k in range(1, ng + 1):
        cs = np.flatnonzero(lab == k)
        m = of_pt == k
        if len(cs) < MIN_CELLS:
            small += 1
            continue
        if int(m.sum()) < MIN_SHAPE_PTS:
            thin += 1
            continue
        if len(np.unique(np.floor(t[m]))) < 2:
            once += 1
            continue
        gy = float(np.median(g[m]))
        rr = np.flatnonzero(box_shape == k)
        cx, cz = (box_cell[rr] // H + i0 + 0.5) * CELL, (box_cell[rr] % H + j0 + 0.5) * CELL
        out.append({"id": len(out) + 1, "y": round(gy, 2), "top": round(float(box_hi[rr].max()), 2), "areaM2": round(len(cs) * CELL * CELL, 2), "points": int(m.sum()),
                    "cells": [[round(float(a), 2), round(float(b), 2), round(float(c), 2), round(float(d), 2)] for a, b, c, d in zip(cx, cz, box_lo[rr], box_hi[rr])]})
    st.update({"groups": int(ng), "small": small, "thin": thin, "once": once, "kept": int(sum(s["points"] for s in out))})
    return out, st


# ---------------------------------------------------------------- the ground under a point (2026-12-23)

FLOOR_STEP = 0.05      # m: a column's floor, as the phone writes it, is the middle of one of these steps (scan/lib/locate.js FLOOR_BIN)
OWN_REACH = 6.5        # m: past locate.js GROUND_RANGE (6 m, stretched up to 7% on the map) no ground a point carries is the walk's near ground
OWN_TOL = 0.2          # m: a point this near its column's floor is ground (locate.js BANDS.groundTol)
OWN_SQ = 0.6096        # m: the walk's own ground is kept on 2 ft squares, the middle of what was seen in each
OWN_MIN = 3            # ground points in a square, or in a second, at the least
STAND_S = 10           # s: how high the walk stands over the lidar's ground is read over this long either side of a moment
STAND_REACH = 30       # s: and is taken from the nearest such reading this near a moment that has none
BROAD_S = 90           # s: how high it stands BROADLY is read over this long either side, each square of ground once, every BROAD_STEP s
BROAD_STEP = 5
RAISED_M = 0.3048      # m: ground that stands this far off the lidar's, at the height the walk broadly stands, says nothing of the phone's own drift
DECK_M = 0.5           # m: and this far ABOVE it is no ground to stand a plant on: a deck, a porch (locate.js FLOOR_ABOVE, the app's own line)
CHECK_MIN = 200        # points past 20 ft over the walk's own ground, at the least, to say whether the walk lies on the lidar's
FAR_BAD_M = 0.3048     # m: the lidar's ground is not used where it is this far off the walk's own (on 20%) and worse than the crosshair's


def _middles(key, val):
    """The middle of the values of each key. -> (the keys, sorted; their middles; how many each)"""
    o = np.lexsort((val, key)); k, v = key[o], val[o]
    s = np.flatnonzero(np.r_[True, np.diff(k) != 0]) if len(k) else np.zeros(0, np.int64)
    n = np.diff(np.r_[s, len(k)]).astype(np.int64)
    return k[s], 0.5 * (v[s + (n - 1) // 2] + v[s + n // 2]), n


def lidar_ground(path):
    """The lidar's ground out of the file lidar-built.mjs writes (1 ft squares of the map, rows south to north).
    -> (e, n) -> metres over that file's own zero, NaN where it has none; or None when the file has no ground."""
    import base64
    import zlib
    j = json.load(open(path))
    if not j.get("ground"):
        return None
    h, w, c = int(j["h"]), int(j["w"]), float(j["cellM"])
    q = np.frombuffer(zlib.decompress(base64.b64decode(j["ground"])), "<i2").reshape(h, w)
    Z = np.where(q <= -32768, np.nan, q / 100.0)

    def at(e, n):
        i, k = np.floor(np.nan_to_num(e, nan=-1e9) / c).astype(np.int64) - int(j["i0"]), np.floor(np.nan_to_num(n, nan=-1e9) / c).astype(np.int64) - int(j["j0"])
        ok = (i >= 0) & (k >= 0) & (i < w) & (k < h)
        return np.where(ok, Z[np.where(ok, k, 0), np.where(ok, i, 0)], np.nan)
    return at


def own_floor(d, recs):
    """Which points carry their own column's floor, not the crosshair's average (locate.js groundUnder, addDepth): the
    floor stands on FLOOR_STEP steps, an average anywhere. A walk that has been stretched onto the map has lost the
    steps, so twin-onref.mjs reads them first and keeps ground-own.bin. The cells cast_plants.py adds (cloud-9000.bin,
    last by name) carry neither: they were given the middle of what the points round them carried."""
    own = np.zeros(len(recs), bool)
    f9, fo = os.path.join(d, "cloud-9000.bin"), os.path.join(d, "ground-own.bin")
    n = len(recs) - (os.path.getsize(f9) // 24 if os.path.exists(f9) else 0)
    if os.path.exists(fo) and os.path.getsize(fo) == n:
        own[:n] = np.fromfile(fo, np.uint8) == 1
    else:
        q = np.nan_to_num(recs[:n, 5].astype(np.float64) / FLOOR_STEP - 0.5, nan=0.25)
        own[:n] = np.abs(q - np.round(q)) < 1e-4
    return own


def near_ground(d, track):
    """THE NEAR LOOKS' GROUND (bridge 13, near-NNNN.json; cloud_study.near_cells: each look's quarter-metre squares, what
    stands off its small tilted plane left out). They carry the camera frame's own clock: it is set on the track's by
    PLACE, as twin-onref.mjs sets it (wherever a look's camera lies within 2 in of a track record the difference of the
    clocks is a vote, and the second with the most votes is it). -> (t, x, y, z) or None"""
    looks, moved, cell = [], False, 0.25
    for n in sorted(x for x in os.listdir(d) if re.fullmatch(r"near-\d+\.json", x)):
        try:
            j = json.load(open(os.path.join(d, n)))
            looks += [r for r in j.get("looks") or [] if r and len(r) >= 5 and None not in r[:4]]; moved = moved or bool(j.get("moved")); cell = float(j.get("cellM") or cell)
        except Exception:
            continue
    T = track[np.isfinite(track[:, 1:4]).all(1)]
    if not looks or len(T) < 10:
        return None
    from scipy.spatial import cKDTree
    import cloud_study as CS
    some = looks[:: max(1, len(looks) // 400)]
    hits = cKDTree(T[:, 1:4]).query_ball_point(np.array([r[1:4] for r in some], np.float64), 0.05)
    votes = np.sort(np.concatenate([T[h, 0] - r[0] / 1000.0 for r, h in zip(some, hits)] + [np.zeros(0)]))
    if len(votes) < 20:
        return None
    a = np.arange(len(votes)); b = np.searchsorted(votes, votes + 1.0, "right")
    i = int(np.argmax(b - a)); c = CS.near_cells(looks, cell, moved)
    if b[i] - i < 20 or c is None:
        return None
    return c["t"] / 1000.0 + float(np.median(votes[i:b[i]])), c["x"], c["y"], c["z"]


def _broadly(et, sq, up):
    """HOW HIGH THE WALK STANDS OVER THE LIDAR'S GROUND, BROADLY, WHATEVER IT STOOD ON (2026-12-23). et (s), sq, up: every piece
    of its near ground: when, on which square, how far over the lidar's. While the phone is on a deck the ground round its
    feet is the deck's, 3 ft up, and read as the phone's own drift that lifted the ground under every plant seen from there
    by 3 ft. A drift is of a TIME, a deck of a PLACE: so the middle is taken over the squares seen within BROAD_S, each
    once, however long the phone stood by it (a tracking jump is still followed). -> (the 5 s steps, how high in each; and
    for every piece how far its square stands off that, the middle of the times it was seen)"""
    ks, k = np.unique(sq, return_inverse=True)
    b = np.floor(et / BROAD_STEP).astype(np.int64)
    rows, v, _ = _middles((b - b.min()) * len(ks) + k, up)
    rb, rk = rows // len(ks) + b.min(), rows % len(ks)
    steps, at = np.unique(rb, return_inverse=True)
    n = BROAD_S // BROAD_STEP
    a, z = np.searchsorted(rb, steps - n), np.searchsorted(rb, steps + n, "right")
    high = np.array([np.median(_middles(rk[p:q], v[p:q])[1]) for p, q in zip(a, z)])
    return steps, high, _middles(rk, v - high[at])[1][k]


# A TERRACE IS NOT A DECK (2026-12-25, on trial, TUNE_NEW=terrace; docs/LIDAR-GATES.md row 15). The walk's own ground DECK_M and more over the lidar's was a deck, whoever had looked, and
# what grew there was stood on the lidar's ground below: on ground filled since the flight every plant came out taller by the whole fill. Now the walk is asked, a patch of such ground at a time
EDGE = 2                 # squares: how near beside the patch lower ground must lie to be a drop and not a slope (two of 2 ft)
EDGE_FALL = 2 / 3        # of the patch's own height it must fall there
SAID_MIN = 20            # points of the patch's ground with a name, at the least, for the labels to say what it is
HIDDEN = 5               # squares (10 ft): how far a point whose own ground nobody saw (a hedge hides it) looks for ground the walk did see


def decks_of(at, up, kinds=None):
    """WHICH RAISED GROUND IS A DECK. at (n, 2): the squares where the walk saw its own ground from near; up (n,): how high it stood over the lidar's there; kinds: a square's count of
    points named grass or bare ground, and named built, (n, 2), or None. A patch is the squares DECK_M up or more that touch. The labels first: two thirds of SAID_MIN or more named
    points say grass or earth: ground; say built: a deck. With no word from them it is a deck when most of its edge, where the walk saw the ground beside it too, falls away at once, as
    boards on posts do; ground that was filled comes down in a slope, or its edge was not seen, and it stands as the walk saw it.  -> (n,): 0 not raised, 1 raised ground, 2 a deck"""
    from scipy import ndimage
    out = np.zeros(len(at), np.int8); high = up >= DECK_M
    if not high.any():
        return out
    lo = at.min(0) - EDGE; q = at - lo; H = np.full(q.max(0) + 1 + EDGE, np.nan); H[q[:, 0], q[:, 1]] = up
    lab, n = ndimage.label(np.nan_to_num(H, nan=-9.0) >= DECK_M, np.ones((3, 3))); mine = lab[q[:, 0], q[:, 1]]
    ring = [(a, b) for a in range(-EDGE, EDGE + 1) for b in range(-EDGE, EDGE + 1) if a or b]
    for p in range(1, n + 1):
        k = np.flatnonzero(mine == p); out[k] = 1
        named = kinds[k].sum(0) if kinds is not None else np.zeros(2)
        if named.sum() >= SAID_MIN and named.max() * 3 >= named.sum() * 2:
            out[k] = 1 if named[0] >= named[1] else 2; continue
        tall, seen, falls = float(np.median(up[k])), 0, 0
        for i in k:                       # an edge place: a square of the patch with ground beside it that is none of the patch
            z = [H[q[i, 0] + a, q[i, 1] + b] for a, b in ring if lab[q[i, 0] + a, q[i, 1] + b] != p]
            z = [v for v in z if np.isfinite(v)]
            if z:
                seen += 1; falls += min(z) <= up[i] - EDGE_FALL * tall
        if falls * 2 > seen:
            out[k] = 2
    return out


def ground_under(recs, flags, own, track, cut_s, fit, lidar=None, near=None, kinds=None):
    """THE GROUND UNDER EVERY POINT. recs (n, 6) [t, odo, x, y, z, ground]; own: which carry their own column's floor
    (own_floor); fit { theta, tx, ty, s }: the walk to the map, as shapes_of takes it; lidar: lidar_ground's reader;
    near: near_ground's points.
      1. A point within OWN_REACH of the phone that carries its own column's floor keeps it: that is the walk's own.
      2. HOW HIGH THE WALK STANDS over the lidar's ground, moment by moment: the walk's near ground less the lidar's, the
         middle over STAND_S seconds either side. One slowly varying number, so the phone's own drift up and down is
         followed (the idea of walk-ground.js holdDrift, whose window is feet of ground; here it is the walking, since a
         far point is wanted at the height of the moment it was seen, wherever it lies). A deck the phone stands on is not
         drift (_broadly): ground RAISED_M or more off the lidar's is left out of this number, and only out of this number.
      3. Any other point over a 2 ft square the walk saw from near takes the walk's OWN ground there (carried from the
         moment it was seen to this one by 2); over any other square, and over one that stands DECK_M or more ABOVE the
         lidar's (a deck's top, a porch: not the ground a plant's height is counted from, nor the app's own idea of a floor),
         the lidar's ground at 2's height. (On trial, TUNE_NEW=terrace: a square so high is asked whether it IS a deck, decks_of;
         one that is ground keeps the walk's height, and a point over a square nobody saw, whose nearest seen square within
         10 ft is such ground, takes the lidar's shape lifted as much. kinds: the points' own, phone_kinds.)
      4. Where there is neither, the number it came with.
    THE LIDAR IS CHECKED FIRST, on the points past 20 ft over squares the walk saw from near: when it is over FAR_BAD_M off
    the walk's own ground on 20% of them and worse than the crosshair's number, the walk does not lie on it and it is
    not used.  -> (ground (n,), in the points' own frame and metres; stats)"""
    t, x, y, z, g = (recs[:, i].astype(np.float64) for i in (0, 2, 3, 4, 5))
    k_ = float(fit.get("s") or 1.0)
    c_, s_ = np.cos(fit["theta"]) * k_, np.sin(fit["theta"]) * k_
    on_map = lambda X, Z: (c_ * X + s_ * Z + fit["tx"], s_ * X - c_ * Z + fit["ty"])  # noqa: E731
    e, n = on_map(x, z)
    fin = np.isfinite(x) & np.isfinite(y) & np.isfinite(z)
    st = {"points": int(fin.sum()), "carried": int((fin & own).sum())}
    if len(track) < 10 or not fin.any():
        return g, {**st, "why": "no camera track beside the walk"}
    i_ = np.clip(np.searchsorted(track[:, 0], t), 1, len(track) - 1)
    i_ = np.where(np.abs(track[i_ - 1, 0] - t) < np.abs(track[i_, 0] - t), i_ - 1, i_)
    rng = np.linalg.norm(np.stack([x, y, z], 1) - track[i_, 1:4], axis=1)
    keep = fin & own & (rng <= OWN_REACH)
    ev = keep & (t >= cut_s) & ((flags & 3) == 0) & (np.abs(y - g) <= OWN_TOL)
    et, ee, en, ey = t[ev], e[ev], n[ev], y[ev] * k_
    st.update({"kept": int(keep.sum()), "groundPts": int(ev.sum()), "nearPts": 0})
    if near is not None:
        m = near[0] >= cut_s
        ne, nn = on_map(near[1][m], near[3][m])
        et, ee, en, ey = np.r_[et, near[0][m]], np.r_[ee, ne], np.r_[en, nn], np.r_[ey, near[2][m] * k_]
        st["nearPts"] = int(m.sum())
    todo = fin & ~keep
    if not len(et) or not todo.any():
        return g, {**st, "todo": int(todo.sum()), "why": "the walk saw no ground of its own from near" if not len(et) else "every point carries its own column's floor"}
    sq = lambda a, b: np.floor(a / OWN_SQ).astype(np.int64) * 1000003 + np.floor(b / OWN_SQ).astype(np.int64)  # noqa: E731
    sq_all = np.where(fin, sq(np.nan_to_num(e), np.nan_to_num(n)), -1)

    def on_squares(over, base):
        """the walk's own ground on its squares, as its height over `over` (a number for each piece of its ground), put
        back over `base` at each point. -> metres on the map, NaN where the walk has no ground of its own"""
        m = np.isfinite(over)
        ks, r, c = _middles(sq(ee[m], en[m]), ey[m] - over[m]); ks, r = ks[c >= OWN_MIN], r[c >= OWN_MIN]
        if not len(ks):
            return np.full(len(t), np.nan), 0
        j = np.clip(np.searchsorted(ks, sq_all), 0, len(ks) - 1)
        return np.where(ks[j] == sq_all, r[j], np.nan) + base, len(ks)
    alone, nsq = on_squares(np.zeros(len(et)), np.zeros(len(t)))      # with no lidar: the middle of every time it was seen
    here, broad = alone, np.full(len(t), np.nan)
    st.update({"todo": int(todo.sum()), "squares": nsq, "lidar": "none"})
    if lidar is not None:
        le = lidar(ee, en)
        m = np.isfinite(le)
        if m.sum() >= OWN_MIN:
            steps, high, off = _broadly(et[m], sq(ee[m], en[m]), (ey - le)[m])
            lvl = np.abs(off) <= RAISED_M
            secs, mid, c = _middles(np.floor(et[m][lvl]).astype(np.int64), (ey - le)[m][lvl]); secs, mid = secs[c >= OWN_MIN], mid[c >= OWN_MIN]
            a, b = np.searchsorted(secs, secs - STAND_S), np.searchsorted(secs, secs + STAND_S, "right")
            ok = (b - a) >= OWN_MIN
            up = np.array([np.median(mid[p:q]) for p, q in zip(a[ok], b[ok])]); secs = secs[ok]

            def nearest(at, val, q):
                """the value of the nearest reading in time, NaN where none is within STAND_REACH"""
                if not len(at):
                    return np.full(len(q), np.nan)
                q = np.nan_to_num(q, nan=-1e9)
                j = np.clip(np.searchsorted(at, q), 0, len(at) - 1); i = np.maximum(j - 1, 0)
                j = np.where(np.abs(at[i] - q) <= np.abs(at[j] - q), i, j)
                return np.where(np.abs(at[j] - q) <= STAND_REACH, val[j], np.nan)

            def stands(q):
                v = nearest(secs + 0.5, up, q)
                return np.where(np.isfinite(v), v, nearest((steps + 0.5) * BROAD_STEP, high, q))
            base = lidar(e, n) + stands(t)
            own_there, _ = on_squares(le + stands(et), base)
            far = todo & (rng > OWN_REACH) & np.isfinite(own_there) & np.isfinite(g)
            offs = lambda v: tuple(float(np.percentile(np.abs(v[far] - own_there[far]), p)) for p in (50, 80, 95)) if far.any() else (0.0, 0.0, 0.0)  # noqa: E731
            st.update({"check": int(far.sum()), "crossOff": offs(g * k_), "lidarOff": offs(base), "wander": float(np.ptp(np.percentile(up if len(up) else high, (10, 90)))), "lidar": "used"})
            st["deck"] = 0
            if far.sum() >= CHECK_MIN and st["lidarOff"][1] > max(FAR_BAD_M, st["crossOff"][1]):
                st["lidar"] = "not used"
            else:
                here, broad = np.where(np.isfinite(own_there), own_there, alone), base
                deck = own_there - base >= DECK_M
                if "terrace" in NEW:
                    over = ey - le - stands(et); m = np.isfinite(over); ks, up_, c = _middles(sq(ee[m], en[m]), over[m]); ks, up_ = ks[c >= OWN_MIN], up_[c >= OWN_MIN]
                    if len(ks):
                        _, i = np.unique(sq(ee, en), return_index=True); i = i[np.searchsorted(sq(ee, en)[i], ks)]; at = np.floor(np.c_[ee[i], en[i]] / OWN_SQ).astype(np.int64)
                        named = None
                        if kinds is not None:
                            kd, j = kinds[ev], np.clip(np.searchsorted(ks, sq(e[ev], n[ev])), 0, len(ks) - 1); on = ks[j] == sq(e[ev], n[ev]); nm = np.array(TR.KINDS)
                            named = np.stack([np.bincount(j[on & np.isin(kd, [int(np.flatnonzero(nm == w)[0]) for w in ws])], minlength=len(ks)) for ws in (("grass", "bare ground"), ("built",))], 1)
                        what = decks_of(at, up_, named)
                        j = np.clip(np.searchsorted(ks, sq_all), 0, len(ks) - 1); on = ks[j] == sq_all; deck &= ~(on & (what[j] == 1)); st["raised"] = int((todo & on & (what[j] == 1)).sum())
                        # a hedge hides the ground it stands on: the nearest the walk did see says whether it stands on raised ground
                        from scipy.spatial import cKDTree
                        gap = np.flatnonzero(todo & ~on & np.isfinite(base)); d, j = cKDTree(at + 0.5).query(np.c_[e[gap], n[gap]] / OWN_SQ, distance_upper_bound=HIDDEN); ok = np.isfinite(d); gap, j = gap[ok], j[ok]
                        lift = what[j] == 1; broad = base.copy(); broad[gap[lift]] += up_[j[lift]]; st["hidden"] = int(lift.sum())
                here = np.where(deck, np.nan, here); st["deck"] = int((todo & deck).sum())
        else:
            st["lidar"] = "not reached"
    if "terrace" in NEW and len(et):          # where the lidar has no ground at all (or there is none): the walk's own within 10 ft, before the number the point came with
        gap = np.flatnonzero(todo & ~np.isfinite(here) & ~np.isfinite(broad)); ks, r, c = _middles(sq(ee, en), ey); ks, r = ks[c >= OWN_MIN], r[c >= OWN_MIN]
        if len(gap) and len(ks):
            from scipy.spatial import cKDTree
            _, i = np.unique(sq(ee, en), return_index=True); i = i[np.searchsorted(sq(ee, en)[i], ks)]
            d, j = cKDTree(np.floor(np.c_[ee[i], en[i]] / OWN_SQ) + 0.5).query(np.c_[e[gap], n[gap]] / OWN_SQ, distance_upper_bound=HIDDEN); ok = np.isfinite(d)
            broad = broad.copy(); broad[gap[ok]] = r[j[ok]]
    new = np.where(np.isfinite(here), here, broad) / k_
    use = todo & np.isfinite(new)
    out = np.where(use, new, g)
    moved = np.abs(out - g)[use & np.isfinite(g)] * k_
    st.update({"byOwn": int((use & np.isfinite(here)).sum()), "byLidar": int((use & ~np.isfinite(here)).sum()), "left": int((todo & ~use).sum()),
               "moved": tuple(float(np.percentile(moved, p)) for p in (50, 80, 95)) if len(moved) else (0.0, 0.0, 0.0)})
    return out, st


def ground_said(st):
    """What ground_under found (counts and inches only): a line, and a second with the check on the lidar, each starting
    THE GROUND UNDER (the workflow keeps those) and short enough for the end of its log (600 characters)."""
    inch = lambda v: " / ".join(f"{a * 39.37:.0f}" for a in v) + " in"  # noqa: E731
    if "byOwn" not in st:
        return f"  THE GROUND UNDER EACH POINT: as the phone wrote it ({st.get('why')})."
    tail = {"used": f"the lidar's ground, set at the height the walk stood at just then (that varied by {st.get('wander', 0) * 39.37:.0f} in over the walk)", "none": "nothing: no lidar ground was given",
            "not used": "nothing: THE WALK DOES NOT LIE ON THE LIDAR'S GROUND, which is not used", "not reached": "nothing: the walk's near ground is not on the lidar's"}[st["lidar"]]
    return (f"  THE GROUND UNDER EACH POINT: {st['kept']:,} of {st['points']:,} points carry their own column's floor from near and keep it; under {st['todo']:,} the phone wrote the crosshair's average or the like. "
            f"Of these {st['byOwn']:,} take the walk's own ground there ({st['squares']:,} squares of 2 ft seen from near), {st['byLidar']:,} {tail}; {st['left']:,} are left. Their ground moved by {inch(st['moved'])} (50 / 80 / 95%)."
            + (("\n  THE GROUND UNDER THEM, CHECKED " + (f"on {st['check']:,} points past 20 ft over ground the walk saw from near: the crosshair's was off by {inch(st['crossOff'])}, the lidar's by {inch(st['lidarOff'])}." if st["check"] >= CHECK_MIN else f"on too few points to say ({st['check']:,} past 20 ft over ground the walk saw from near): the lidar's ground is taken UNCHECKED.")
                + f" {st['deck']:,} points stand over ground {DECK_M * 39.37:.0f} in or more above the lidar's (a deck, a porch, a drop it smoothed) and take the lidar's under it."
                + (f" ON TRIAL, terrace: {st['raised']:,} more stand over ground as high that the walk saw to be ground, and {st['hidden']:,} beside it over ground it could not see: they keep its height." if "raised" in st else "")
                + f" ({st['groundPts']:,} ground points and {st['nearPts']:,} squares of the near looks.)") if "check" in st else ""))


SEEN_CELL = 0.6096     # m: 2 ft, the plan grid of where the walk saw open air
SEEN_TOP_FT = 8        # ft: open air is claimed only this far up (where the phone is near what it looks at)
SEEN_REACH = 65.0      # m: every sight line is used (it was 8 m, the core session's caution: taken off 2026-11-23)
SEEN_SHORT = 0.15      # of a sight line's length left unclaimed before its point (and 0.4 m at the least): the depth
#                        itself is off by 3-6% of the distance on walls seen from 10-39 ft (range_study.py, run 542)
SEEN_PASSES = 6        # samples of sight lines through a cubic cell (a quarter metre apart), at the least
SEEN_HIGH_BANDS = 165  # feet of height counted for the band of open air above 8 ft (to about 50 m)


def read_track(d):
    """-> (M, 4) [t, x, y, z] by time: where the camera was (track-NNNN.bin; segment_study.read_track, kept here so
    this tool needs numpy and scipy only)."""
    tr = []
    for n in sorted(x for x in os.listdir(d) if re.fullmatch(r"track-\d+\.bin", x)):
        a = np.fromfile(os.path.join(d, n), dtype="<f4")
        tr.append(a[: len(a) // 10 * 10].reshape(-1, 10)[:, [0, 2, 3, 4]])
    if not tr:
        return np.zeros((0, 4))
    tr = np.concatenate(tr).astype(np.float64)
    return tr[np.argsort(tr[:, 0])]


def seen_of(recs, flags, track, cut_s, fit):
    """WHERE THE WALK LOOKED AND SAW NOTHING (the features session's ask, 2026-11-23: `plants` "says where plant WAS
    seen, not where the phone's depth passed through empty air. Without that I... can't trim a lidar crown that
    sticks out past where the walk saw open air"). Every kept point was seen along a line from the camera: the air
    along that line, short of the point, was open. Per 2 ft square of the map: how high the air was seen OPEN from
    the ground up without a break, in decimetres, up to SEEN_TOP_FT.

    WHAT IT CLAIMS, AND WHAT IT DOES NOT. Every sight line, however long (the owner, 2026-11-23: no limit by distance
    "unless you demonstrate that they're just plain wrong"; measured the same day, range_study.py: the far points
    are not; the depth is off by a few per cent of the distance, so each line is left unclaimed for its last 15%),
    and only to SEEN_TOP_FT up, which is NOT about distance: see below. A cubic cell is open when SEEN_PASSES samples of sight lines crossed it and
    fewer than three points were seen IN it (a foot or more up: the ground's own points do not count). Above SEEN_TOP_FT nothing is claimed either way: in leaf-off months the
    phone sees straight THROUGH a bare crown to the sky, and "the phone saw through it" is not "nothing is there".
    -> { cellM, i0, j0, w, h, capDm, notSeen, enc, clearTo (zlib then base64; one byte a square, rows south to north) } or None."""
    import base64
    import zlib
    if len(track) < 10 or not fit:
        return None, {}
    t_, x_, y_, z_, g_ = (recs[:, i].astype(np.float64) for i in (0, 2, 3, 4, 5))
    ok = np.isfinite(x_) & np.isfinite(y_) & np.isfinite(z_) & np.isfinite(g_) & (t_ >= cut_s) & ((flags & 3) == 0)
    if ok.sum() < 1000:
        return None, {}
    P = np.stack([x_[ok], y_[ok], z_[ok]], 1)
    gp = g_[ok]
    i_ = np.clip(np.searchsorted(track[:, 0], t_[ok]), 1, len(track) - 1)
    i_ = np.where(np.abs(track[i_ - 1, 0] - t_[ok]) < np.abs(track[i_, 0] - t_[ok]), i_ - 1, i_)
    C = track[i_, 1:4]
    # the ground under any place: the middle ground height of the points in its 1 m square, the nearest square with one
    from scipy.spatial import cKDTree
    gij = np.floor(P[:, [0, 2]]).astype(np.int64)
    o = np.lexsort((gij[:, 1], gij[:, 0]))
    gs, gy = gij[o], gp[o]
    brk = np.flatnonzero(np.r_[True, (np.diff(gs, axis=0) != 0).any(1)])
    gcell = gs[brk].astype(np.float64)
    gmed = np.array([np.median(gy[a:b]) for a, b in zip(brk, np.r_[brk[1:], len(gy)])])
    gtree = cKDTree(gcell)
    k_ = float(fit.get("s") or 1.0)
    cth, sth = np.cos(fit["theta"]) * k_, np.sin(fit["theta"]) * k_

    def on_map(X, Z):
        return cth * X - sth * (-Z) + fit["tx"], sth * X + cth * (-Z) + fit["ty"]
    band = 0.3048
    nb = SEEN_TOP_FT
    # what was seen IN each cubic cell: every kept point 6 in or more over its own ground
    he = (P[:, 1] - gp) * k_
    ee, en = on_map(P[:, 0], P[:, 2])
    D = P - C
    L = np.linalg.norm(D, axis=1)
    use = (L >= 0.8) & (L <= SEEN_REACH)
    # samples along the short sight lines, from half a metre out to 0.4 m short of the point
    S_e, S_n, S_h = [], [], []
    for s_ in np.arange(0.5, min(SEEN_REACH, float(L[use].max()) if use.any() else 0.0), 0.25):
        m = use & (s_ < L - np.maximum(0.4, SEEN_SHORT * L))
        if not m.any():
            break
        q = C[m] + D[m] * (s_ / L[m])[:, None]
        _, near = gtree.query(np.floor(q[:, [0, 2]]))
        e_, n_ = on_map(q[:, 0], q[:, 2])
        S_e.append(e_); S_n.append(n_); S_h.append((q[:, 1] - gmed[near]) * k_)
    if not S_e:
        return None, {}
    S_e, S_n, S_h = np.concatenate(S_e), np.concatenate(S_n), np.concatenate(S_h)
    i0 = int(np.floor(min(S_e.min(), ee.min()) / SEEN_CELL)); j0 = int(np.floor(min(S_n.min(), en.min()) / SEEN_CELL))
    w = int(np.floor(max(S_e.max(), ee.max()) / SEEN_CELL)) - i0 + 1; h = int(np.floor(max(S_n.max(), en.max()) / SEEN_CELL)) - j0 + 1
    if w * h > 60000:
        return None, {"why": "the walk covers too wide a square to keep"}

    NA = SEEN_HIGH_BANDS                                         # every foot of height counted, for the band above 8 ft

    def vox(e_, n_, hh):
        b = np.floor(hh / band).astype(np.int64)
        inb = (b >= 0) & (b < NA)
        return ((np.floor(n_[inb] / SEEN_CELL).astype(np.int64) - j0) * w + (np.floor(e_[inb] / SEEN_CELL).astype(np.int64) - i0)) * NA + b[inb]
    passes_all = np.bincount(vox(S_e, S_n, S_h), minlength=w * h * NA).reshape(w * h, NA)
    passes = passes_all[:, :nb]
    # what stands in a cubic cell: points a foot or more up (the ground's own points scatter a few inches over it:
    # run 535 read 6,412 of 8,397 squares as "something from the ground up", which was the lawn itself)
    solid = he >= 0.3048
    inside_all = np.bincount(vox(ee[solid], en[solid], he[solid]), minlength=w * h * NA).reshape(w * h, NA)
    inside = inside_all[:, :nb]
    anyp = np.bincount((np.floor(en / SEEN_CELL).astype(np.int64) - j0) * w + (np.floor(ee / SEEN_CELL).astype(np.int64) - i0), minlength=w * h)
    open_ = (passes >= SEEN_PASSES) & (inside < 3)
    # THE LOWEST FOOT IS OPEN WHERE THE GROUND WAS SEEN: a sight line to the ground is only under a foot up for its
    # last few inches, which are left out as too near the point, so the lowest foot was hardly ever "crossed". Three
    # ground points seen in a square, from near, say its lowest foot of air is open there.
    low = use & (he < 0.3048)
    ground_seen = np.bincount((np.floor(en[low] / SEEN_CELL).astype(np.int64) - j0) * w + (np.floor(ee[low] / SEEN_CELL).astype(np.int64) - i0), minlength=w * h)
    open_[:, 0] = ground_seen >= 3
    run = np.cumprod(open_, axis=1).sum(1)                      # open cubic cells from the ground up without a break
    covered = (passes_all.sum(1) > 0) | (anyp > 0)
    val = np.where(covered, np.minimum(np.round(run * band * 10), SEEN_TOP_FT * 3), 255).astype(np.uint8)
    st = {"squares": int(covered.sum()), "openTop": int((covered & (run >= nb)).sum()), "openNone": int((covered & (run == 0)).sum()), "lines": int(use.sum())}
    # THE AIR SEEN OPEN ABOVE 8 FT, A BAND (agreed with the features session, 2026-11-23; the owner: sky seen through a
    # bare crown "should not be a signal that there's no tree there. The shade map has a leaf-off/on calendar
    # approximation, so it can probably weigh in on that based on the time of the walk"). The air under a crown is a
    # band, not "from the ground up": for each square, the LONGEST unbroken run of open cubic cells above 8 ft, at
    # least 2 ft of it, as lo and hi in units of 2 dm over the ground. It says nothing of the season or of what it
    # saw through: the fusing trims by it only when the walk was in leaf, or the lidar's cube is not a deciduous crown.
    oh = (passes_all >= SEEN_PASSES) & (inside_all < 3)
    best_len = np.zeros(w * h, np.int64); best_lo = np.zeros(w * h, np.int64)
    cur_len = np.zeros(w * h, np.int64)
    for b_ in range(nb, NA):
        cur_len = np.where(oh[:, b_], cur_len + 1, 0)
        better = cur_len > best_len
        best_len = np.where(better, cur_len, best_len)
        best_lo = np.where(better, b_ - cur_len + 1, best_lo)
    has = covered & (best_len >= 2)
    U = 2.0                                                      # dm in a unit
    lo_u = np.clip(np.round(best_lo * band * 10 / U), 0, 254).astype(np.uint8)
    hi_u = np.clip(np.round((best_lo + best_len) * band * 10 / U), 0, 254).astype(np.uint8)
    bands_ = np.zeros((w * h, 2), np.uint8)
    bands_[has, 0] = lo_u[has]; bands_[has, 1] = hi_u[has]
    bands_[~covered] = 255
    st.update({"highSquares": int(has.sum()), "highMidLoFt": float(np.median(best_lo[has]) * band * FT) if has.any() else 0.0, "highMidHiFt": float(np.median((best_lo + best_len)[has]) * band * FT) if has.any() else 0.0,
               "highTopFt": float((best_lo + best_len)[has].max() * band * FT) if has.any() else 0.0})
    high = {"cellM": SEEN_CELL, "i0": i0, "j0": j0, "w": w, "h": h, "unitDm": 2, "notSeen": 255,
            "what": "for each square lo then hi, in units of unitDm over the ground: the longest band of air seen open above 8 ft; 0 0 no claim, 255 255 never looked; rows south to north",
            "enc": "zlib+base64", "bands": base64.b64encode(zlib.compress(bands_.tobytes(), 9)).decode()}
    return {"cellM": SEEN_CELL, "i0": i0, "j0": j0, "w": w, "h": h, "capDm": SEEN_TOP_FT * 3, "notSeen": 255,
            "what": "decimetres of open air seen from the ground up without a break, one byte a square, rows south to north; nothing is claimed above capDm",
            "enc": "zlib+base64", "clearTo": base64.b64encode(zlib.compress(val.tobytes(), 9)).decode(), "_high": high}, st


CLEAR_FROM = 8 / FT    # m: the air cleared in any season, from 8 ft up (below, `seen` already speaks in any season)
CLEAR_TOP = 20.0       # m over the ground: no higher (a ground walk sees next to nothing above about 30 ft: SCAN-PLAN 62)
CLEAR_SLAB = 0.5       # m: the blocks are 2 ft squares, half a metre high, as measured
CLEAR_NEED_M = 8.0     # m of sight line through a block with nothing seen in it (SCAN-PLAN 62: wrong 1.2% on crowns)
CLEAR_STEP = 0.1       # m between samples along a line


def clear_of(recs, flags, track, cut_s, fit, sq, want_blocks=False):
    """THE AIR A WALK SAW EMPTY IN ANY SEASON (core session, 2026-11-24; docs/SCAN-PLAN.md 62; the owner: "Yes i think
    we should build what we know now"). One line through a bare crown usually misses every twig, so `seenHigh` is
    trimmed by only after a walk in leaf. But a bare crown stops some lines: on the walk of 2026-11-20 a line inside a
    crown ended there at 0.58 per metre in the sparsest quarter of crowns (0.92 in the middle). A 2 ft square, half a
    metre high, 8 ft up or more, that the walk's lines crossed for CLEAR_NEED_M metres or more with NOTHING seen in it
    is air whatever the season: held against itself (one half of the walk clearing, the other saying where crowns
    are), that rule cleared 1.2% of crown blocks wrongly (bare_study.py, run 552). Same shape as `seenHigh` (`sq`: its
    i0, j0, w, h), in decimetres (unitDm 1): the LONGEST unbroken band of such blocks above 8 ft in each square.
    -> (clearHigh dict or None, stats)"""
    import base64
    import zlib
    if len(track) < 10 or not fit or not sq:
        return None, {}
    i0, j0, w, h = sq
    t_, x_, y_, z_, g_ = (recs[:, i].astype(np.float64) for i in (0, 2, 3, 4, 5))
    ok = np.isfinite(x_) & np.isfinite(y_) & np.isfinite(z_) & np.isfinite(g_) & (t_ >= cut_s) & ((flags & 3) == 0)
    if ok.sum() < 1000:
        return None, {}
    P = np.stack([x_[ok], y_[ok], z_[ok]], 1)
    gp, tt = g_[ok], t_[ok]
    i_ = np.clip(np.searchsorted(track[:, 0], tt), 1, len(track) - 1)
    i_ = np.where(np.abs(track[i_ - 1, 0] - tt) < np.abs(track[i_, 0] - tt), i_ - 1, i_)
    C = track[i_, 1:4]
    from scipy.spatial import cKDTree
    gij = np.floor(P[:, [0, 2]]).astype(np.int64)
    o = np.lexsort((gij[:, 1], gij[:, 0]))
    gs, gy = gij[o], gp[o]
    brk = np.flatnonzero(np.r_[True, (np.diff(gs, axis=0) != 0).any(1)])
    gmed = np.array([np.median(gy[a:b]) for a, b in zip(brk, np.r_[brk[1:], len(gy)])])
    gtree = cKDTree(gs[brk].astype(np.float64))
    k_ = float(fit.get("s") or 1.0)
    cth, sth = np.cos(fit["theta"]) * k_, np.sin(fit["theta"]) * k_
    ns = int(np.ceil((CLEAR_TOP - CLEAR_FROM) / CLEAR_SLAB))
    nb = w * h * ns

    def key(X, Z, hh):
        e_, n_ = cth * X - sth * (-Z) + fit["tx"], sth * X + cth * (-Z) + fit["ty"]
        c_ = np.floor(e_ / SEEN_CELL).astype(np.int64) - i0
        r_ = np.floor(n_ / SEEN_CELL).astype(np.int64) - j0
        k = np.floor((hh - CLEAR_FROM) / CLEAR_SLAB).astype(np.int64)
        good = (hh >= CLEAR_FROM) & (k < ns) & (c_ >= 0) & (c_ < w) & (r_ >= 0) & (r_ < h)
        return np.where(good, (r_ * w + c_) * ns + k, -1)
    # what was seen in each block: every point there, whatever it was labelled (heights in the map's metres)
    kp = key(P[:, 0], P[:, 2], (P[:, 1] - gp) * k_)
    seen_in = np.bincount(kp[kp >= 0], minlength=nb)
    D = P - C
    L = np.linalg.norm(D, axis=1)
    use = (L >= 0.8) & (L <= SEEN_REACH)
    path = np.zeros(nb)
    for s_ in np.arange(0.5, float(L[use].max()) if use.any() else 0.0, CLEAR_STEP):
        m = use & (s_ < L - np.maximum(0.4, SEEN_SHORT * L))
        if not m.any():
            break
        q = C[m] + D[m] * (s_ / L[m])[:, None]
        _, near = gtree.query(np.floor(q[:, [0, 2]]))
        kq = key(q[:, 0], q[:, 2], (q[:, 1] - gmed[near]) * k_)
        kq = kq[kq >= 0]
        if len(kq):
            path += np.bincount(kq, minlength=nb) * CLEAR_STEP
    path, seen_in = path.reshape(w * h, ns), seen_in.reshape(w * h, ns)
    clear = (path >= CLEAR_NEED_M) & (seen_in == 0)
    looked = (path > 0).any(1)
    best_len = np.zeros(w * h, np.int64); best_lo = np.zeros(w * h, np.int64); cur = np.zeros(w * h, np.int64)
    for k in range(ns):
        cur = np.where(clear[:, k], cur + 1, 0)
        better = cur > best_len
        best_len = np.where(better, cur, best_len); best_lo = np.where(better, k - cur + 1, best_lo)
    has = best_len >= 1
    lo_dm = np.clip(np.round((CLEAR_FROM + best_lo * CLEAR_SLAB) * 10), 0, 254).astype(np.uint8)
    hi_dm = np.clip(np.round((CLEAR_FROM + (best_lo + best_len) * CLEAR_SLAB) * 10), 0, 254).astype(np.uint8)
    bands_ = np.zeros((w * h, 2), np.uint8)
    bands_[has, 0] = lo_dm[has]; bands_[has, 1] = hi_dm[has]
    bands_[~looked] = 255
    hb = lambda lo, hi: slice(int((lo / FT - CLEAR_FROM) / CLEAR_SLAB), int((hi / FT - CLEAR_FROM) / CLEAR_SLAB))  # noqa: E731
    st = {"squares": int(has.sum()), "blocks": int(clear.sum()),
          "byHeight": {f"{lo}-{hi}": int(clear[:, hb(lo, hi)].any(1).sum()) * 4 for lo, hi in ((8, 16), (16, 30), (30, 50), (50, 66))}}
    if want_blocks:   # for studies (crown_sky_study.py): the blocks themselves, (w * h, ns), and the lines' metres
        st.update({"_clear": clear, "_seen": seen_in, "_path": path, "_ns": ns})
    return {"cellM": SEEN_CELL, "i0": i0, "j0": j0, "w": w, "h": h, "unitDm": 1, "notSeen": 255, "needM": CLEAR_NEED_M,
            "what": "for each square lo then hi, in decimetres over the ground: the longest band of air above 8 ft the walk's lines crossed for needM metres or more, half a metre at a time, with nothing seen in it: air in ANY season; 0 0 no claim, 255 255 never looked; rows south to north",
            "enc": "zlib+base64", "bands": base64.b64encode(zlib.compress(bands_.tobytes(), 9)).decode()}, st


def phone_kinds(d, n):
    """The kinds by the phone's own labels alone (labels-NNNN.bin, byte 0 = ARCore's label + 1; studies.py PHONE_KIND),
    in the cloud parts' order; None when the labels do not match the points."""
    import re
    PHONE = {3: "built", 8: "built", 4: "tree", 5: "paved", 6: "paved", 7: "grass", 9: "movable", 10: "movable", 12: "water", 2: "sky"}
    lut = np.zeros(256, np.uint8)
    for k_, v_ in PHONE.items():
        lut[k_] = TR.KINDS.index(v_)
    parts = []
    for name in sorted(x for x in os.listdir(d) if re.fullmatch(r"cloud-\d+\.bin", x)):
        m_ = os.path.getsize(os.path.join(d, name)) // 24
        lp = os.path.join(d, name.replace("cloud-", "labels-"))
        lab = np.fromfile(lp, dtype=np.uint8) if os.path.exists(lp) else np.zeros(0, np.uint8)
        parts.append(lut[lab.reshape(-1, 4)[:, 0]] if len(lab) == 4 * m_ else np.zeros(m_, np.uint8))
    if not parts:
        return None
    out = np.concatenate(parts)
    return out if len(out) == n else None


def in_shape(shapes, x, z, reach=CELL):
    """Is the place (x, z) in a shape, or within `reach` of one of its cells' middles? -> the shape or None."""
    for s in shapes:
        c = np.array(s["cells"])
        if (np.hypot(c[:, 0] - x, c[:, 1] - z) <= reach + CELL / 2).any():
            return s
    return None


def main():
    a = sys.argv[1:]
    if a[:1] == ["--selftest"]:
        import plants_selftest
        return plants_selftest.main()
    lid = None
    if "--lidar" in a:
        q = a.index("--lidar"); lid = a[q + 1] if q + 1 < len(a) else None; a = a[:q] + a[q + 2:]
    if not a or not os.path.isdir(a[0]):
        print("usage: plants.py <twin dir> [out plants.json] [--lidar <lidar-built.mjs's json>]")
        return 1
    d = a[0]
    recs, kind, flags = TR.read_walk(d)
    cut = 0.0
    for f in ("view.json", "start.json"):
        try:
            cut = max(cut, float(json.load(open(os.path.join(d, f))).get("startCutS") or 0))
        except Exception:
            pass
    if lid and "plantground" not in OLD:      # the ground under each point put right before anything is measured from it
        onto, lg = {}, None
        try:
            onto = json.load(open(os.path.join(d, "fit.json")))
            lg = None if lid == "-" else lidar_ground(lid)      # (-: a map with no lidar; the walk's own near ground still counts)
        except Exception as ex:
            print(f"  THE GROUND UNDER EACH POINT: {'the lidar' + chr(39) + 's ground' if onto else 'the walk' + chr(39) + 's fit to the map'} could not be read ({type(ex).__name__}).")
        if onto.get("ok") and onto.get("T") and len(recs):
            try:                               # (this step failing must not cost the walk its plants)
                trk = read_track(d)
                g_new, gst = ground_under(recs, flags, own_floor(d, recs), trk, cut, onto["T"], lg, near_ground(d, trk), **({"kinds": phone_kinds(d, len(recs))} if "terrace" in NEW else {}))
                recs = recs.copy(); recs[:, 5] = g_new
                print(ground_said(gst))
            except Exception as ex:
                print(f"  THE GROUND UNDER EACH POINT: LEFT AS THE PHONE WROTE IT, the step failed ({type(ex).__name__} at line {ex.__traceback__.tb_next.tb_lineno if ex.__traceback__.tb_next else 0}).")
        elif onto:
            print("  THE GROUND UNDER EACH POINT: as the phone wrote it (the walk has no place on the map).")
    pk = phone_kinds(d, len(recs))
    if PLANT_FAR_FT and len(recs):                       # a plant point seen from too far says nothing (it outvotes nothing and stands for nothing)
        far = ~near_enough(recs, read_track(d)); plant = [TR.KINDS.index(w) for w in WANT]; said_ = [int((far & np.isin(k, plant)).sum()) for k in (kind, pk) if k is not None]
        kind, pk = (None if k is None else np.where(far & np.isin(k, plant), 0, k).astype(np.asarray(k).dtype) for k in (kind, pk))
        print(f"  ON TRIAL: plant points seen from over {PLANT_FAR_FT:.0f} ft left out: {' and '.join(f'{n:,}' for n in said_)} (by the kinds voted, by the phone's labels).")
    shapes, st = shapes_of(recs, kind, flags, cut)
    if not st["kinds"] and pk is None:
        print("PLANTS: this walk has neither voted kinds (view-kind.bin) nor the phone's own labels. Nothing kept.")
        return 0
    print(f"PLANTS AS THE WALK SAW THEM: {st['points']:,} kept points, {st.get('plant', 0):,} voted tree or plant, {st.get('used', 0):,} of them used (after the start cut of {cut / 60:.1f} min, no flagged spikes, 6 in to {TOP * FT:.0f} ft over their own ground).")
    print(f"  Outvoted by something built, paved or the like in the same cubic foot (or beside it): {st.get('outvoted', 0):,} of those points, in {st.get('cubesOutvoted', 0):,} of {st.get('cubes', 0):,} cubic feet with plant in them. Not counted as plant.")
    print(f"  1 ft cells with plant in them: {st.get('cells', 0):,}. Read upward, a break of over {GAP_FT:.0f} ft ending a run: {st.get('runs', 0):,} runs; {st.get('runsKept', 0):,} with {MIN_PTS} points or more and a top {MIN_TOP * FT:.0f} ft or more up, in {st.get('cellsOver', 0):,} cells; "
          f"up high ({HIGH_FT:.0f} ft or more), of the {st.get('highLeft', 0):,} points no run took, {st.get('crownPts', 0):,} made {st.get('crownRuns', 0):,} crown runs on {COARSE} ft cells (a break of over {HIGH_GAP_FT:.0f} ft ending one, {HIGH_PTS} points or more, in a patch of {CROWN_PATCH} such cells or more; {st.get('crownAlone', 0)} runs stood alone and were dropped); "
          f"{st.get('strays', 0):,} points were strays in the end and {st.get('low', 0):,} were plant under {MIN_TOP * FT:.0f} ft. Joined into {st.get('groups', 0)} shapes: "
          f"under {MIN_CELLS} cells {st.get('small', 0)}, under {MIN_SHAPE_PTS} points {st.get('thin', 0)}, seen in one second only {st.get('once', 0)}; KEPT {len(shapes)}, holding {st.get('kept', 0):,} points ({100 * st.get('kept', 0) / max(1, st.get('used', 1)):.0f}% of those used).")
    if shapes:
        ar = sorted(s["areaM2"] * FT * FT for s in shapes); tp = sorted(s["top"] * FT for s in shapes); mid = len(shapes) // 2
        tall = sum(1 for s in shapes if s["top"] >= 2.4384)
        print(f"  The shapes: {ar[0]:.0f} / {ar[mid]:.0f} / {ar[-1]:.0f} sq ft on the ground (least / middle / most), {sum(ar):,.0f} sq ft in all; seen up to {tp[0]:.0f} / {tp[mid]:.0f} / {tp[-1]:.0f} ft; "
              f"{tall} seen 8 ft up or more, {len(shapes) - tall} between 3 and 8 ft; {sum(len(s['cells']) for s in shapes):,} boxes in all.")
    # AGAINST WHAT IS KNOWN OF THIS WALK: the owner's own trunks (a tree stands at each), and the trunk finder's
    of, tf = os.path.join(d, "owner-trunks.json"), os.path.join(d, "trunks.json")
    own = []
    if os.path.exists(of):
        try:
            own = [p for p in (json.load(open(of)).get("trunks") or []) if len(p) == 3]
        except Exception:
            own = []
    if own:
        hit = [in_shape(shapes, p[0], p[2]) for p in own]
        print(f"  THE OWNER'S OWN {len(own)} TRUNKS: {sum(1 for s in hit if s)} stand in a kept shape (or within a foot of one), {sum(1 for s in hit if not s)} in none."
              + (" Those in a shape: seen up to " + ", ".join(f"{s['top'] * FT:.0f}" for s in hit if s) + " ft." if any(hit) else ""))
    if os.path.exists(tf):
        try:
            found = json.load(open(tf)).get("trunks") or []
        except Exception:
            found = []
        if found:
            fh = [in_shape(shapes, t_["x"], t_["z"]) for t_ in found]
            print(f"  The trunk finder's {len(found)}: {sum(1 for s in fh if s)} stand in a kept shape, {sum(1 for s in fh if not s)} in none.")
    # THE SAME FROM THE PHONE'S OWN LABELS ALONE (ARCore's Scene Semantics, kept with every point as the walk goes;
    # studies.py PHONE_KIND), against the kinds voted afterwards from the pictures by a model on a server (21 minutes
    # of CPU a walk). The roadmap (2026-11-22): "Doing as much processing and storage on the user's device as
    # possible." If the two draw the same plants, the phone can draw them by itself at a walk's end.
    shapes_p = []
    if pk is not None:
        shapes_p, st_p = shapes_of(recs, pk, flags, cut)
        cell = lambda ss: {(int(np.floor(c[0] / CELL)), int(np.floor(c[1] / CELL))) for s_ in ss for c in s_["cells"]}  # noqa: E731
        A, B = cell(shapes), cell(shapes_p)
        print(f"  BY THE PHONE'S OWN LABELS ALONE: {st_p.get('plant', 0):,} points labelled tree, {len(shapes_p)} shapes, {len(B):,} sq ft. Against the voted kinds' {len(A):,} sq ft: {len(A & B):,} in both, {len(A - B):,} only by the vote, {len(B - A):,} only by the phone"
              + (f" ({100 * len(A & B) / max(1, len(A | B)):.0f}% the same of all either drew)." if A or B else "."))
        if own:
            print(f"    The owner's {len(own)} trunks: {sum(1 for p in own if in_shape(shapes_p, p[0], p[2]))} stand in a shape by the phone's labels.")
        # kept beside the vote's, for the owner's eyes in the 3D view (its "Plant shapes" button goes round both)
        with open(os.path.join(d, "plants-phone.json"), "w") as f:
            json.dump({"v": 1, "from": "the walk's own points the PHONE labelled tree, over 3 ft, at face value", "frame": "the walk's own (ARCore session), metres; y up", "cellM": CELL, "startCutS": cut,
                       "shapes": shapes_p}, f, separators=(",", ":"))
    # THE BUILT THINGS THE WALK SAW, the same way (BUILT above): for the owner's eyes in the 3D view first. Nothing is
    # kept with the map from this yet.
    # A SKY-BLUE POINT AT A ROOF'S EDGE IS SKY, NOT ROOF (the owner, 2026-11-23: "when dots on roof edges are colored by
    # the photo, there's often a bump there of depth points. So we should be treating sky blue points for what they
    # are, sky... Not a solid part of the roof"). The depth of a roof's edge bleeds onto the sky pixels beside it. On
    # the walk of 2026-11-20 (range_study.py, run 542) the house's own points are grey (r g b 107 108 118) and the
    # sky-blue ones among them 114 153 189: far apart. So a point voted built or fence whose photo colour is sky blue
    # is counted as sky. ONLY ON A BLUE-SKY DAY: under an overcast sky the test finds nothing (a white sky is not told
    # from a white wall by colour), and a blue house would need another witness. NOT done to the plants: a bare
    # branch against the sky is coloured sky too, and it is a branch (27% of the plant points 8 ft up).
    kind_b, sky_n = kind, 0
    rgbf = os.path.join(d, "view-rgb.bin")
    if kind is not None and os.path.exists(rgbf) and os.path.getsize(rgbf) >= 4 * len(recs):
        rgb = np.fromfile(rgbf, dtype=np.uint8, count=4 * len(recs)).reshape(-1, 4).astype(np.int32)
        sky_blue = (rgb[:, 3] == 1) & (rgb[:, 2] > 140) & (rgb[:, 2] - rgb[:, 0] >= 45) & (rgb[:, 2] - rgb[:, 1] >= 15)
        m_ = sky_blue & np.isin(kind, [TR.KINDS.index(k_) for k_ in BUILT])
        sky_n = int(m_.sum())
        kind_b = np.where(m_, TR.KINDS.index("sky"), kind).astype(kind.dtype)
    built, bst = shapes_of(recs, kind_b, flags, cut, want=BUILT, other_kinds=BUILT_OTHER, min_top=BUILT_MIN_TOP)
    if sky_n:
        b0, _ = shapes_of(recs, kind, flags, cut, want=BUILT, other_kinds=BUILT_OTHER, min_top=BUILT_MIN_TOP)
        print(f"  Sky-blue points voted built or fence, counted as SKY: {sky_n:,}. With them the built shapes covered {sum(s_['areaM2'] for s_ in b0) * FT * FT:,.0f} sq ft in {sum(len(s_['cells']) for s_ in b0):,} boxes; without, as kept below.")
    if built:
        ar = sorted(s_["areaM2"] * FT * FT for s_ in built); tp = sorted(s_["top"] * FT for s_ in built)
        print(f"  BUILT THINGS AS THE WALK SAW THEM: {bst.get('plant', 0):,} points voted built or fence, {bst.get('outvoted', 0):,} outvoted by plant or the ground's kinds in their cubic foot; {len(built)} shapes, {sum(ar):,.0f} sq ft on the ground "
              f"({ar[0]:.0f} / {ar[len(ar) // 2]:.0f} / {ar[-1]:.0f} least / middle / most), seen up to {tp[0]:.0f} / {tp[len(tp) // 2]:.0f} / {tp[-1]:.0f} ft; {sum(len(s_['cells']) for s_ in built):,} boxes.")
        with open(os.path.join(d, "built.json"), "w") as f:
            json.dump({"v": 1, "from": "the walk's own points voted built or fence, a foot and a half up or more, at face value", "frame": "the walk's own (ARCore session), metres; y up", "cellM": CELL, "startCutS": cut,
                       "shapes": built}, f, separators=(",", ":"))
    else:
        print("  Built things as the walk saw them: none kept.")
    out = a[1] if len(a) > 1 else os.path.join(d, "plants.json")
    with open(out, "w") as f:
        json.dump({"v": 1, "from": "the walk's own points voted tree or plant, over 3 ft, at face value", "frame": "the walk's own (ARCore session), metres; y up", "cellM": CELL, "startCutS": cut,
                   "shapes": shapes, "stats": st}, f, separators=(",", ":"))
    print(f"  Kept: {os.path.basename(out)} ({len(shapes)} shapes, {os.path.getsize(out) / 1e6:.2f} MB; each cell [x, z, lowest, highest plant over the ground]; places not printed).")
    # ON THE MAP (fit.json, scan/tools/walk-fit.mjs: the walk's corners' one fit, kept only when three corners agree
    # and the walk is not known to have slid): the same, gridded in the map's own square feet. The roadmap's fused
    # model begins here: what a walk saw of the plants, where the map is: one of the fused model's two sources.
    try:
        fit = json.load(open(os.path.join(d, "fit.json")))
    except Exception:
        fit = None
    # THE PLANTS ON THE MAP COME FROM THE PHONE'S OWN LABELS (the owner, 2026-11-24, having looked at both in the 3D
    # view: "the blue shapes are actually slightly better, especially at seeing bare trees. So that's a nice win since
    # it doesn't require sending photos to the server"). The pictures' vote only when the walk has no labels kept. The
    # vote is still what finds fences and the built things (the phone has no label for a fence).
    use_phone = pk is not None
    if fit and fit.get("ok") and fit.get("T"):
        ms, mst = shapes_of(recs, pk if use_phone else kind, flags, cut, fit["T"])
        boxes = sorted({(int(np.floor(c[0] / CELL)), int(np.floor(c[1] / CELL)), int(round(c[2] * 10)), int(round(c[3] * 10))) for s_ in ms for c in s_["cells"]})
        mo = os.path.join(d, "plants-map.json")
        seen, sst = seen_of(recs, flags, read_track(d), cut, fit["T"])
        doc = {"v": 1, "cellM": CELL, "from": ("a walk's points the phone itself labelled tree" if use_phone else "a walk's points the pictures' vote called tree or plant") + ", 3 ft up or more",
               "kinds": "phone" if use_phone else "vote", "heights": "decimetres over the ground under each",
               "fit": {"corners": fit.get("n"), "worstM": fit.get("worstM"), "scale": fit["T"].get("s", 1)}, "boxes": [list(b) for b in boxes]}
        if seen:
            high = seen.pop("_high", None)
            doc["seen"] = seen
            if high:
                doc["seenHigh"] = high
                print(f"  THE AIR SEEN OPEN ABOVE 8 FT, a band for each square: {sst.get('highSquares', 0):,} squares have one of 2 ft or more; in the middle from {sst.get('highMidLoFt', 0):.0f} to {sst.get('highMidHiFt', 0):.0f} ft up, the highest to {sst.get('highTopFt', 0):.0f} ft; {len(high['bands']) / 1e3:.0f} KB. What it was seen THROUGH, and in which season, it does not say.")
            ch, cst = clear_of(recs, flags, read_track(d), cut, fit["T"], (seen["i0"], seen["j0"], seen["w"], seen["h"]))
            if ch:
                doc["clearHigh"] = ch
                print(f"  THE AIR SEEN EMPTY IN ANY SEASON, 8 ft up or more ({CLEAR_NEED_M:.0f} m of line through each half-metre block with nothing seen in it; SCAN-PLAN 62): {cst['blocks']:,} blocks, in {cst['squares']:,} squares of 2 ft; the ground under it by height: "
                      + ", ".join(f"{k} ft {v:,} sq ft" for k, v in cst["byHeight"].items()) + f"; {len(ch['bands']) / 1e3:.0f} KB.")
            print(f"  WHERE IT LOOKED AND SAW OPEN AIR: {sst['lines']:,} sight lines, of any length (each left unclaimed for its last {SEEN_SHORT * 100:.0f}%); {sst['squares']:,} squares of 2 ft covered ({sst['squares'] * 4:,} sq ft); open all the way to {SEEN_TOP_FT} ft in {sst['openTop']:,}, not seen open from the ground in {sst['openNone']:,} (something there, or the ground not seen from near); {len(seen['clearTo']) / 1e3:.0f} KB.")
        else:
            print(f"  Where it looked and saw open air: NOT kept ({sst.get('why') or 'no camera track beside the twin, or too few points'}).")
        with open(mo, "w") as f:
            json.dump(doc, f, separators=(",", ":"))
        print(f"  ON THE MAP, BY {'THE PHONE' + chr(39) + 'S OWN LABELS' if use_phone else 'THE PICTURES' + chr(39) + ' VOTE (no labels kept with this walk)'}, {('through the reference, a stretch at a time (its own ' + str(fit.get('n')) + ' corners agree within ' + format((fit.get('worstM') or 0) * 39.37, '.0f') + ' in)') if fit.get('by') in ('the reference', 'the walks together') else ('by its ' + str(fit.get('n')) + ' corners' + chr(39) + ' one fit (within ' + format((fit.get('worstM') or 0) * 39.37, '.0f') + ' in, the phone' + chr(39) + 's distances scaled ' + format(((fit['T'].get('s', 1)) - 1) * 100, '.1f') + '%)')}: {len(ms)} shapes, {len({(b[0], b[1]) for b in boxes}):,} sq ft, {len(boxes):,} boxes, seen up to {max((b[3] for b in boxes), default=0) / 10 * FT:.0f} ft. Kept: plants-map.json ({os.path.getsize(mo) / 1e3:.0f} KB).")
    else:
        print(f"  NOT put on the map: {(fit or {}).get('why') or 'the walk has no fit kept beside it (fit.json)'}.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
