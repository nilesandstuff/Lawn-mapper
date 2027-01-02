#!/usr/bin/env python3
"""
WHERE THE PINES ARE LOST (core session, 2027-01-01; the rule, written before any run: docs/TWIN-TUNING.md 6.123). Bench only: S12 task `pines` (pines.sh). It follows the name "evergreen" from the photos to the map's squares and to the 3D view's dots, and changes nothing.

The owner, 2026-12-09, of the second lot: "lots of pines that are as visible as they'll ever be. I'm not sure if we're being too restrictive with depth points or what... But something is definitely missing". Two things can be missing, and each has a word of its own here: the pines' NAME (the
map's squares) and the pines' POINTS (the 3D view). Both are made of the same photo cells by rules of their own: the squares do not read the dots.

    python -I scan/tools/pine_trail.py answers <labeller.onnx> <labeller.json>                         whether a labeller's file loads and answers one blank picture: asked before any walk is fetched
    python -I scan/tools/pine_trail.py name <labeller.onnx> <labeller.json> [--before <older.onnx> <older.json>] <walk's folder> [more]
                                                                                                      each photo with raw depth named as the map's update names it (key-NNNN.yk, .ade); beside it the labeller's second choice (.y2), and what the labeller used before 2026-12-05 called each cell (.y3)
    python -I scan/tools/pine_trail.py read <pines.npz> <lidar-built.json> <out.json> [--live]         the print. --live: held to the live update's own numbers of 2026-12-31 (LIVE)
    python -I scan/tools/pine_trail.py told <pines-<run>.json> <pines-told-<run>.json>                 the crowns the owner has told of (WORDS_OF), each followed to where it was lost: no walk is read again
    python -I scan/tools/pine_trail.py --selftest [whole]                                              made-up yards, pine_trail_yard.py

THE WATCH: surfaces.py with the study word `pines` hands each photo's own masks to Watch, so the counts are the map's own and no second telling of its rules. With the word the map is the same to the byte.
NOTHING IS DROPPED, RENAMED OR MOVED, and the lidar only says which squares are one crown; each word must come out the same on plain 10 ft tiles that ask no lidar. Kept privately (pines-<run>.json): the crowns' places. Log: counts, shares, distances, kinds, walk ids.
"""
import base64
import glob
import json
import os
import sys
import zlib

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402

FT = .3048
NEVER = "1798409126535"                    # (kept unread, docs/TWIN-TUNING.md 6.118 (8): refused here as well, whoever hands it in)
SIX = ("1798666624082", "1796846156385", "1796674435810", "1796506957481", "1796332044737", "1796247961444")
# the live update of 2026-12-31 (S4's own log): photos named, dots in the 3D file, percent of the cells named tree or evergreen
LIVE = dict(zip(SIX, ((793, 484918, 9), (796, 888667, 41), (899, 701067, 20), (697, 257782, 5), (713, 301029, 5), (795, 645392, 24))))
LIVE_SQFT = (14806, 128)                   # tree or shrub, evergreen: of SEVEN walks, so an order of size and no bar
PLANTS = ("evergreen", "tree", "shrub", "plant")
NEAR_M, KNEE = 8.0, .6                     # surfaces.py YARD_MAX_M; cloud_study.standing_kinds: 2 ft
FATES = ("with a distance the map takes", "no sure distance", "a distance past 39 ft", "a distance, and the phone's own label unsure")
UPS = ("under 10 deg up", "10 to 25", "over 25")
BANDS = (13 * FT, 26 * FT)                 # under 13 ft, 13 to 26, 26 to 39
HIGHS = (6 * FT, 12 * FT, 25 * FT)
GREEN = .04                                # surfaces.py TREE_GREEN_MIN, SCAN-PLAN 190
CROWN_UP, TOP_MIN, APART, TILE = 6 * FT, 8 * FT, 10, 10          # cells that vote, the lidar's least crown, and feet between tops; the plain tiles, ft
PHOTO_CELLS, WALK_PHOTOS = 20, 3
FIRM_MIN, MOST, VOTED_MIN, SAME = 5, 2 / 3, 30, .5
PATCH, GONE_PHOTOS = 8, FIRM_MIN * WALK_PHOTOS          # a piece of a photo, cells a side, that is asked what a photo is asked of a crown; and the photos a walk needs with such a piece that was never placed: what five crowns of three photos each would give
POINTS_MIN, POINTS_WALK, MORE = 2000, 200, 1.25
CELL = np.dtype([("w", "u1"), ("pic", "u4"), ("cell", "u2"), ("x", "f4"), ("z", "f4"), ("h", "f4"), ("d", "f4"), ("yk", "u1"), ("second", "u1"), ("green", "u1"), ("high", "u1"), ("near", "u1"), ("out", "u1"), ("k12", "u1"), ("old", "u1")])      # old: what the labeller before called it, 1 evergreen, 2 another plant, 0 none, 255 not asked
NEXT = {
    "REACH": "a switch, off: past 26 ft ALL plant names are read for a square's vote, and only the squares that evergreen wins are written; shown to the owner as a trial map",
    "OUTVOTED": "a switch, off: a firm crown gives its squares the name, but for a square with a clear vote against it (9 in 10, of 10 cells or more, from two walks); shown as a trial map",
    "THE NAME ARRIVES": "no rule of the map: the crowns that were named and got a distance are on it. What is missing was not named, or never got a distance (the share is above); the twelve crowns go to the owner",
    "MIXED": "nothing is built: no one place has both two thirds of the firm crowns and five of them; the twelve crowns go to the owner",
    "DISAGREE": "no rule is built on the name: the disputed crowns go to the owner among the twelve",
    "NAMED BY ONE WALK ONLY": "nothing is built: no second walk saw those crowns well enough to vote, so nothing bears the name out or speaks against it. A second walk past them, or the owner: they are among the twelve",
    "NAMED, BUT NEVER PLACED": "neither the labeller nor a rule of the squares: the photos name evergreens in many places and those cells got no distance the map takes (which way, in step 2). A walk that passes them nearer is the first thing to try; the twelve crowns cannot show them, a crown is made of cells with a distance",
    "SELDOM NAMED": "the twelve crowns go to the owner: this print cannot tell pines that the labeller misses from pines that are hardly in the photos, or that were named on a few and got no distance there (step 2)",
    "NOT TOLD": "nothing is built",
}


def say(s):
    print(s[:889], flush=True)


def _key(pic, a, b):
    """One number for a photo and a place, to the last bit of both"""
    f = lambda v: np.ascontiguousarray(v, np.float64).view(np.uint64)  # noqa: E731
    k = np.asarray(pic).astype(np.uint64) * np.uint64(0x9E3779B97F4A7C15) ^ f(a) * np.uint64(0xC2B2AE3D27D4EB4F)
    k ^= k >> np.uint64(29); k = k * np.uint64(0xBF58476D1CE4E5B9) ^ f(b) * np.uint64(0x165667B19E3779F9); return k ^ (k >> np.uint64(32))


def _rows(of, among):
    """Where each of `of` stands in `among`, -1 where it does not"""
    if not len(among):
        return np.full(len(of), -1)
    o = np.argsort(among, kind="stable"); i = np.minimum(np.searchsorted(among[o], of), len(among) - 1); return np.where(among[o[i]] == of, o[i], -1)


def _grid(f, nx, ny, layers=1):
    b = np.fromfile(f, np.uint8) if os.path.exists(f) else np.zeros(0, np.uint8)
    return b[4:4 + layers * nx * ny] if len(b) >= 4 + layers * nx * ny and int(b[0]) | int(b[1]) << 8 == nx and int(b[2]) | int(b[3]) << 8 == ny else None


def patches(on, ev, nx, ny):
    """Pieces of a photo, 8 cells by 8, that hold 20 plant cells of `on` or more, half or more of them evergreen: how many (on, ev: a yes or no a cell; on, every plant's)"""
    i = np.flatnonzero(on); b = (i // nx // PATCH) * (nx // PATCH + 1) + i % nx // PATCH; n = np.bincount(b, minlength=1); return int(((n >= PHOTO_CELLS) & (2 * np.bincount(b, weights=ev[i], minlength=1) >= n)).sum())


class Watch:
    """What surfaces.py hands over, walk by walk, in its own order; it keeps and never answers"""

    def __init__(s):
        s.W, s.C, s.EN, s.steps, s.names, s.std, s.now = [], [], [], ["in the file", "one dot a 3 in cube of its walk"], None, None, None

    def _walk(s, d):
        import re
        n = re.search(r"\d{10,}", os.path.basename(os.path.normpath(d))); n = n.group(0) if n else os.path.basename(os.path.normpath(d))
        if n == NEVER:
            raise SystemExit("the walk kept unread was handed in: nothing is read")
        if s.names is None:
            s.names = list(json.load(open(os.path.join(d, "yard-kinds.json")))["kinds"]); assert all(k in s.names for k in PLANTS), "the labeller's kinds lack one of evergreen, tree, shrub, plant"
        assert n not in [w["id"] for w in s.W], "a walk came twice"
        s.W.append(dict(id=n, d=d, kinds=np.zeros(len(s.names) + 1, np.int64), fate=np.zeros((2, 4, 3), np.int64), photos=0, seen=[], ever_photos=0, plant_photos=0, check=np.zeros((2, 2), np.int64), cubes=np.zeros(3, np.int64), before=np.zeros((3, 3), np.int64), gone=np.zeros(3, np.int64), placed=False)); s.cells = []

    def photo(s, d, pic, k, nx, ny, raw, conf, filled, m, far, far_filled):
        """One photo, before its cells are laid: m the cells the map takes"""
        if not s.W or s.W[-1]["d"] != d:
            s._walk(d)
        w = s.W[-1]; stem = os.path.join(d, k["name"][:-4]); y = _grid(stem + ".yk", nx, ny); s.now = None
        if y is None:
            return
        w["seen"].append(k["name"]); w["photos"] += 1; w["kinds"] += np.bincount(np.minimum(y, len(s.names)), minlength=len(s.names) + 1); ev = y == s.names.index("evergreen"); pl = np.isin(y, [s.names.index(a) for a in PLANTS]); w["ever_photos"] += int(ev.sum() >= PHOTO_CELLS); w["plant_photos"] += int(pl.sum() >= PHOTO_CELLS)
        y3 = _grid(stem + ".y3", nx, ny)
        if y3 is not None:      # (the labeller before down, this one across: evergreen, another plant, no plant)
            np.add.at(w["before"], (np.where(y3 == 1, 0, np.where(y3 == 2, 1, 2)), np.where(ev, 0, np.where(pl, 1, 2))), 1)
        ok = (raw > .4) & (conf >= .3); fl = np.zeros(nx * ny, bool) if filled is None else filled > .4; past = np.where(ok, raw > far, fl & ((filled if filled is not None else 0) > far_filled))
        fate = np.where(m, 0, np.where(~(ok | fl), 1, np.where(past, 2, 3))); jj, ii = np.divmod(np.arange(nx * ny), nx); P = np.linalg.inv(np.asarray(k["proj"], float).reshape(4, 4).T); a = np.stack([2 * (ii + .5) / nx - 1, 1 - 2 * (jj + .5) / ny, np.ones(nx * ny), np.ones(nx * ny)], 1) @ P.T; r = a[:, :3] / a[:, 3:4] @ np.asarray(k["c2w"], float)[:3, :3].T
        up = np.digitize(np.degrees(np.arcsin(r[:, 1] / np.linalg.norm(r, axis=1))), (10, 25))
        for g, on in enumerate((ev, pl & ~ev)):
            np.add.at(w["fate"][g], (fate[on], up[on]), 1)
        a, b = patches(pl & (fate > 0), ev, nx, ny), patches(pl & (fate == 0), ev, nx, ny); w["gone"] += (a, b, a > 0)      # (pieces named evergreen and never placed, the same and placed, photos with one never placed)
        s.now = (pic, y, pl, _grid(stem + ".y2", nx, ny, 2), nx * ny, y3)

    def placed(s, m, P, hgt, dist, rgb, high):
        if s.now is None:
            return
        pic, y, pl, y2, n, y3 = s.now; i = np.flatnonzero(m); w = s.W[-1]; c = rgb.astype(float); gr = (2 * c[:, 1] - c[:, 0] - c[:, 2]) / (c.sum(1) + 1) >= GREEN; yi = y[i]; hard = np.isin(yi, [q for q, a in enumerate(s.names) if a in ("building", "pavers", "concrete", "blacktop")]); w["check"] += np.array([[hard.sum(), (hard & gr).sum()], [pl[i].sum(), (pl[i] & gr).sum()]]); j = pl[i]; i = i[j]
        R = np.zeros(len(i), CELL); R["w"], R["pic"], R["cell"] = len(s.W) - 1, pic, i; R["x"], R["z"], R["h"], R["d"] = P[j, 0], P[j, 2], hgt[j], dist[j]; R["yk"] = yi[j]; R["green"] = gr[j]; R["high"] = high; R["second"] = 255; R["old"] = 255 if y3 is None else y3[i]
        if y2 is not None:
            R["second"] = np.where(y2[n:][i] <= 25, y2[:n][i], np.where(y2[:n][i] == s.names.index("evergreen"), 254, 255))      # (the second choice, when within 10 points of the first; 254: evergreen second and farther off)
        woody = np.isin(R["yk"], [s.names.index(a) for a in ("tree", "evergreen")]); hg = hgt[j]; R["near"] = (dist[j] <= NEAR_M) & np.where(woody, hg > KNEE, hg > .15); s.cells.append(R)

    def on_map(s, d, in_place, to):
        """Every photo of the walk is in, and where the walk lies is known"""
        if not s.W or s.W[-1]["d"] != d:
            s._walk(d)
        w = s.W[-1]; seen = {os.path.join(d, n[:-4] + ".yk") for n in w["seen"]}; rest = [f for f in sorted(glob.glob(os.path.join(d, "key-*.yk"))) if f not in seen]; w["not_used"] = len(rest); w["all"] = w["kinds"] + sum((np.bincount(np.minimum(np.fromfile(f, np.uint8)[4:], len(s.names)), minlength=len(s.names) + 1) for f in rest), np.zeros(len(s.names) + 1, np.int64)); C = np.concatenate(s.cells) if s.cells else np.zeros(0, CELL); s.cells = []; w["placed"] = bool(in_place)
        if not in_place:
            C["near"] = 0
        s.C.append(C); e, n = to(C["x"], C["z"]); s.EN.append((np.asarray(e, np.float64), np.asarray(n, np.float64)))

    def thinned(s, t, vox):
        C = s.C[-1]; w = s.W[-1]
        if t is None:
            C["out"] = 1; w["t"] = None; return
        here = np.flatnonzero(C["high"] == 0); k = _key(C["pic"][here], C["x"][here], C["z"][here]); tk = _key(t[7], t[0][:, 0], t[0][:, 2]); won = _rows(k, tk) >= 0; C["out"] = 1; C["out"][here[won]] = 0
        q = np.floor(np.c_[C["x"], C["h"], C["z"]][here] / np.float32(vox)).astype(np.int64) + (1 << 20); q = (q[:, 0] << 42) | (q[:, 1] << 21) | q[:, 2]; ev = C["yk"][here] == s.names.index("evergreen"); E = np.unique(q[ev]); a = np.isin(E, q[ev & won]).sum(); b = np.isin(E, q[~ev & won]).sum(); w["cubes"] = np.array([len(E), a, b])

    def _step(s, name):
        if name not in s.steps:
            s.steps.append(name)
        return s.steps.index(name)

    def left(s, name, t):
        C = s.C[-1]; i = np.flatnonzero(C["out"] == 0); gone = _rows(_key(C["pic"][i], C["x"][i], C["z"][i]), _key(t[7], t[0][:, 0], t[0][:, 2])) < 0; C["out"][i[gone]] = s._step(name)

    def to_file(s, t, w):
        C = s.C[-1]; i = np.flatnonzero(C["out"] == 0); r = _rows(_key(C["pic"][i], C["x"][i], C["z"][i]), _key(t[7], t[0][:, 0], t[0][:, 2])); C["out"][i[r < 0]] = s._step("at a place nobody gave a name for"); i, r = i[r >= 0], r[r >= 0]; s.W[-1]["t"] = (w["name"], i, _key(w["pic"][r], w["e"][r], w["n"][r]))

    def still(s, name, walks):
        for w in walks:
            for q, mine in enumerate(s.W):
                if mine.get("t") and mine["t"][0] == w["name"]:
                    C = s.C[q]; _, i, k = mine["t"]; on = C["out"][i] == 0; gone = _rows(k[on], _key(w["pic"], w["e"], w["n"])) < 0; C["out"][i[on][gone]] = s._step(name)

    def squares(s, std, i0, j0, cell):
        s.std = (std.copy(), int(i0), int(j0), float(cell))

    def keep(s, path, walks, kinds):
        """Beside the 3D file: pines.npz"""
        s.still("at a place nobody gave a name for", walks); found = np.zeros(2, np.int64); pts = {}
        for w, kf in zip(walks, kinds):
            pts[w["name"]] = len(w["e"]); K = _key(w["pic"], w["e"], w["n"]); tree = (w["kind"] == 6) & (w["used"] != 4); hit = np.zeros(len(K), bool)
            for q, mine in enumerate(s.W):
                if mine.get("t") and mine["t"][0] == w["name"]:
                    C = s.C[q]; _, i, k = mine["t"]; on = C["out"][i] == 0; r = _rows(k[on], K); hit[r[r >= 0]] = True; C["k12"][i[on]] = np.where(r >= 0, kf[r] == 12, 0)
            found += (int(tree.sum()), int((tree & hit).sum()))
        doc = dict(names=s.names, steps=s.steps, found=found.tolist(), points=pts, grid=s.std[1:] if s.std else None, walks=[{k: v.tolist() if isinstance(v, np.ndarray) else v for k, v in w.items() if k not in ("d", "t", "seen")} for w in s.W])
        np.savez(os.path.join(os.path.dirname(os.path.abspath(path)), "pines.npz"), doc=json.dumps(doc), cells=np.concatenate(s.C) if s.C else np.zeros(0, CELL), e=np.concatenate([a for a, _ in s.EN]) if s.EN else np.zeros(0), n=np.concatenate([b for _, b in s.EN]) if s.EN else np.zeros(0), std=s.std[0] if s.std else np.zeros((0, 0), np.uint8))


# ---------------------------------------------------------------- the crowns

def lidar_tops(f):
    """-> (metres over the ground of the lidar's plants, a square foot each; i0, j0)"""
    L = json.load(open(f)) if isinstance(f, str) else f
    if not L.get("vtops"):
        raise SystemExit("the lidar's file has no heights of plants (vtops): the crowns cannot be cut two ways, nothing is told")
    a = np.frombuffer(zlib.decompress(base64.b64decode(L["vtops"])), np.uint8).reshape(L["h"], L["w"]) / 10.
    if abs(L["cellM"] - FT) > .01:
        raise SystemExit("the lidar's squares are not a foot")
    return a, int(L["i0"]), int(L["j0"])


def cut(V):
    """The lidar's plants of 8 ft or more, smoothed over 3 ft, each square going uphill to its top; a top under 10 ft from a higher one is that one's -> a number a square, -1 none"""
    from scipy import ndimage
    H, W = V.shape; on = V >= TOP_MIN; S = np.where(on, ndimage.uniform_filter(V, 3, mode="constant"), -1.); S = S + 1e-7 * np.arange(H * W).reshape(H, W) / (H * W); S = np.where(on, S, -1.); P = np.pad(S, 1, constant_values=-1.); best, to = S.copy(), np.arange(H * W).reshape(H, W)
    for dy in (-1, 0, 1):
        for dx in (-1, 0, 1):
            q = P[1 + dy:1 + dy + H, 1 + dx:1 + dx + W]; up = q > best; best = np.where(up, q, best); to = np.where(up, np.arange(H * W).reshape(H, W) + dy * W + dx, to)
    to = np.where(on, to, np.arange(H * W).reshape(H, W)).ravel()
    while not np.array_equal(to[to], to):
        to = to[to]
    tops = np.unique(to[on.ravel()]); tops = tops[np.argsort(-S.ravel()[tops])]; kept, of = np.zeros((0, 2)), {}; ids = []
    for t in tops:
        y, x = divmod(int(t), W); far = np.hypot(kept[:, 0] - y, kept[:, 1] - x) if len(kept) else np.zeros(0)
        if len(far) and far.min() < APART:
            of[t] = ids[int(far.argmin())]
        else:
            of[t] = len(ids); ids.append(len(ids)); kept = np.vstack([kept, [y, x]])
    lut = np.full(H * W, -1); lut[list(of)] = list(of.values()); return np.where(on, lut[to].reshape(H, W), -1)


def crowns(r, c, lidar):
    """r, c: the squares (row, column) of the cells on the map. lidar: (heights, i0, j0) or None -> which crown each cell is of, and whether the lidar cut it. Where the lidar has none, and everywhere without it, a plain 10 ft tile"""
    t = (np.floor_divide(r, TILE) + (1 << 14)) * (1 << 15) + np.floor_divide(c, TILE) + (1 << 14); by = np.zeros(len(r), bool)
    if lidar is not None:
        K, y, x = cut(lidar[0]), r - lidar[2], c - lidar[1]; ok = (y >= 0) & (x >= 0) & (y < K.shape[0]) & (x < K.shape[1]); k = np.full(len(r), -1); k[ok] = K[y[ok], x[ok]]; by = k >= 0; t = np.where(by, (1 << 40) + k, t)
    _, i = np.unique(t, return_inverse=True); return i.ravel(), by


def tally(ids, *by):
    """Cells by these numbers together -> (the different ones, a row each; how many; which one each cell is)"""
    K = [np.asarray(a).astype(np.int64) for a in (ids, *by)]
    if not len(K[0]):
        return np.zeros((0, len(K)), np.int64), np.zeros(0, np.int64), np.zeros(0, np.int64)
    lo = [int(a.min()) for a in K]; wide = [int(a.max()) - b + 1 for a, b in zip(K, lo)]; one = np.zeros(len(K[0]), np.int64)
    if np.prod([float(v) for v in wide]) > 2. ** 62:
        raise SystemExit("too wide to count: nothing is told")
    for a, b, v in zip(K, lo, wide):
        one = one * v + (a - b)
    u, first, i, n = np.unique(one, return_index=True, return_inverse=True, return_counts=True); return np.stack([a[first] for a in K], 1), n, i.ravel()


def clear_against(ev, sq, w):
    """A square's own clear vote against the name: 10 near cells or more, from two walks, 9 in 10 of them not evergreen -> such squares"""
    U, n, i = tally(sq); e = np.bincount(i, weights=ev, minlength=len(n)); W, _, _ = tally(sq, w); walks = np.bincount(np.searchsorted(U[:, 0], W[:, 0]), minlength=len(n)); return U[(n >= 10) & (walks >= 2) & (e <= .1 * n), 0]


def follow(C, r, c, ev, std_at, lidar, steps, unplaced=False):
    """One cutting of the crowns -> each crown's record, and the word on the name. unplaced: the photos name evergreens that never got a distance, in two walks or more (read(), step 2)"""
    nw = int(C["w"].max()) + 1 if len(C) else 1; ids, by = crowns(r, c, lidar); n_id = int(ids.max()) + 1 if len(ids) else 0; hi = C["h"] > CROWN_UP; U, n, i = tally(ids[hi], C["w"][hi], C["pic"][hi]); e = np.bincount(i, weights=ev[hi], minlength=len(n)); ok = n >= PHOTO_CELLS; U, n, e = U[ok], n[ok], e[ok]; yes = 2 * e >= n
    P = np.zeros((n_id, nw), int); Y = np.zeros((n_id, nw), int); np.add.at(P, (U[:, 0], U[:, 1]), 1); np.add.at(Y, (U[:, 0], U[:, 1]), yes); votes = P >= WALK_PHOTOS; fo, ag = (votes & (2 * Y >= P)).sum(1), (votes & (2 * Y < P)).sum(1)
    kind = np.where((fo >= 2) & (fo >= 2 * ag), "FIRM", np.where((fo >= 1) & (ag >= 1), "DISPUTED", np.where(fo >= 1, "ONE WALK", np.where(ag >= 2, "NOT NAMED", "SELDOM SEEN"))))
    # a crown's ground by what became of it: squares with 3 evergreen cells to 39 ft, over 2 ft up
    kn = C["h"] > KNEE; sq = r * (1 << 20) + c; S, cn, i = tally(ids[kn], sq[kn]); en = np.bincount(i, weights=ev[kn], minlength=len(cn)); nr = np.bincount(i, weights=C["near"][kn], minlength=len(cn)); first = np.unique(i, return_index=True)[1]; st = std_at[kn][first]; got = np.where(en < 3, -1, np.where(st == 2, 2, np.where(nr < 3, 0, 1))); area = np.zeros((n_id, 3), int); np.add.at(area, (S[got >= 0, 0], got[got >= 0]), 1)
    tot = area.sum(1); place = np.where(tot < 4, "mixed", np.where(area[:, 0] >= SAME * tot, "REACH", np.where(area[:, 1] >= SAME * tot, "OUTVOTED", np.where(area[:, 2] >= SAME * tot, "THE NAME ARRIVES", "mixed")))); firm = kind == "FIRM"; voted = votes.sum(1) >= 2
    count = {k: int((kind == k).sum()) for k in ("FIRM", "DISPUTED", "ONE WALK", "NOT NAMED", "SELDOM SEEN")}; at = {k: int((firm & (place == k)).sum()) for k in ("REACH", "OUTVOTED", "THE NAME ARRIVES", "mixed")}; best = max(at, key=at.get)
    word = (best if best != "mixed" and at[best] >= MOST * count["FIRM"] and at[best] >= FIRM_MIN else "MIXED") if count["FIRM"] >= FIRM_MIN else "DISAGREE" if count["DISPUTED"] >= FIRM_MIN else "NAMED BY ONE WALK ONLY" if count["ONE WALK"] >= FIRM_MIN else "NAMED, BUT NEVER PLACED" if unplaced else "SELDOM NAMED" if voted.sum() >= VOTED_MIN else "NOT TOLD"
    return dict(ids=ids, by=by, n=n_id, kind=kind, place=place, area=area, fo=fo, ag=ag, voted=voted, count=count, at=at, word=word, photos=(U, n, e), votes=votes)


def _share(a, b):
    return "-" if not b else f"{100 * a / b:.0f}%" if not a or a / b >= .095 else f"{100 * a / b:.1f}%"


def read(D, lidar, live=False, say=say):
    """D: pines.npz as a dict -> the result"""
    doc = json.loads(str(D["doc"])); C, E, N = D["cells"], D["e"], D["n"]; names, steps, walks = doc["names"], doc["steps"], doc["walks"]; iw = [w["id"] for w in walks]; bad = []; wide = lambda k: names.index(k)  # noqa: E731
    if NEVER in iw:
        raise SystemExit("the walk kept unread is in it: nothing is told")
    if live and sorted(iw) != sorted(SIX):
        raise SystemExit("not the six walks: nothing is told")
    if not walks or not doc["grid"] or not len(C) or not any(w["photos"] for w in walks):
        raise SystemExit("no photo with names, no squares or no plant cell in it: nothing is told")
    if not (len(C) == len(E) == len(N)) or int(C["w"].max()) >= len(walks) or int(C["out"].max()) >= len(steps):
        raise SystemExit("its parts do not belong together: nothing is told")
    say(f"WHERE THE PINES ARE LOST (docs/TWIN-TUNING.md 6.123): {len(walks)} walks, {sum(w['photos'] for w in walks):,} photos with names, {len(C):,} cells of plants with a distance. All counts of CELLS lean on a few trees seen in hundreds of photos: only crowns and walks give a word.")
    ev = C["yk"] == wide("evergreen"); out = {}
    # 1. the name on the photos, before any vote
    say("1. THE NAME ON THE PHOTOS, before any vote (cells of every photo, with a distance or not):")
    T = np.array([[w["kinds"][wide(k)] for k in PLANTS] for w in walks])
    for w, t in zip(walks, T):
        say(f"   {w['id']}: {w['photos']:,} photos; evergreen {t[0]:,} of {t.sum():,} plant cells, {_share(t[0], t.sum())} (tree {_share(t[1], t.sum())}, shrub {_share(t[2], t.sum())}, plant {_share(t[3], t.sum())}); photos with {PHOTO_CELLS} evergreen cells or more: {w['ever_photos']:,}, with {PHOTO_CELLS} of any plant: {w['plant_photos']:,}; {w['not_used']:,} named photos the map does not read." + ("" if w["placed"] else " NOT IN PLACE: none of its cells votes on a square."))
    say(f"   ALL: evergreen {_share(T[:, 0].sum(), T.sum())} of the plant cells."); out["raw"] = float(T[:, 0].sum() / max(1, T.sum()))
    # 2. what becomes of them before the map
    F = np.sum([w["fate"] for w in walks], 0); say("2. WHAT BECOMES OF THEM BEFORE ANY RULE OF THE MAP, evergreen / the other plants: " + "; ".join(f"{nm} {_share(F[0, i].sum(), F[0].sum())} / {_share(F[1, i].sum(), F[1].sum())}" for i, nm in enumerate(FATES)) + ".")
    a = F[0].sum(0) / max(1, F[0].sum()); like = [F[1, 1, u] / max(1, F[1, :, u].sum()) for u in range(3)]; e0, t0 = F[0, 1].sum() / max(1, F[0].sum()), float((a * like).sum()); say("   No sure distance, by how steeply the photo looks up, evergreen / the other plants: " + "; ".join(f"{u} {_share(F[0, 1, i], F[0, :, i].sum())} / {_share(F[1, 1, i], F[1, :, i].sum())}" for i, u in enumerate(UPS)) + f". All told {100 * e0:.0f}%, where the other plants looked at as steeply have {100 * t0:.0f}%: " + ("A POINTER: evergreens lose more to having no distance (because they are evergreens, or because they stand farther off: what has no distance cannot say)." if e0 >= MORE * t0 and F[0].sum() >= 5000 else "no more than any plant.")); out["nodist"] = (float(e0), t0)
    band = np.digitize(C["d"], BANDS); say("   With a distance, under 13 ft / 13 to 26 / 26 to 39: evergreen " + " / ".join(f"{int((ev & (band == b)).sum()):,}" for b in range(3)) + "; the other plants " + " / ".join(f"{int((~ev & (band == b)).sum()):,}" for b in range(3)) + f". In photos taken from under 1 ft or over 8 ft up (which the dots do not read and the squares do): evergreen {int((ev & (C['high'] > 0)).sum()):,}, the others {int((~ev & (C['high'] > 0)).sum()):,}.")
    Q = np.array([w["gone"] for w in walks]); far = int((Q[:, 2] >= GONE_PHOTOS).sum()); unplaced = far >= 2 and 2 * Q[:, 0].sum() >= Q[:, :2].sum(); never = F[0, 1:].sum() / max(1, F[0].sum()); out["never"], out["pieces"] = float(never), Q.tolist()
    say(f"   NAMED AND NEVER PLACED: {_share(F[0, 1:].sum(), F[0].sum())} of the evergreen cells got no distance the map takes (the other plants {_share(F[1, 1:].sum(), F[1].sum())}). By pieces of a photo, {PATCH} cells by {PATCH}, with {PHOTO_CELLS} plant cells or more, half or more of them evergreen: {Q[:, 0].sum():,} never placed, {Q[:, 1].sum():,} placed; photos with one never placed, by walk: " + ", ".join(f"{w['id']} {q:,}" for w, q in zip(walks, Q[:, 2])) + f". The bar is {GONE_PHOTOS} such photos in two walks or more, and half the pieces: {'REACHED' if unplaced else 'not reached'}. The same tree may have been placed from a nearer photo, or stand off the lot: no count here can tell.")
    # 3. the squares
    import cloud_study as CS
    std, (i0, j0, cell) = D["std"], doc["grid"]; H, W = std.shape; col, row = np.floor(E / cell).astype(np.int64), np.floor(N / cell).astype(np.int64); near = C["near"] > 0; again = lambda m: CS.standing_kinds(E[m], N[m], C["h"][m], C["yk"][m], names, i0, j0, W, H, cell)[0]  # noqa: E731
    if not np.array_equal(again(near), std):
        bad.append("the squares made again from these cells are not the map's")
    kn = near & (C["h"] > KNEE); _, n, i = tally(row[kn] * (1 << 20) + col[kn]); s = np.bincount(i, weights=ev[kn], minlength=len(n))[n >= 3] / n[n >= 3]; b = lambda s: "none " + f"{int((s == 0).sum()):,}, under 10% {int(((s > 0) & (s < .1)).sum()):,}, 10 to 30 {int(((s >= .1) & (s < .3)).sum()):,}, 30 to 50 {int(((s >= .3) & (s < .5)).sum()):,}, half or more {int((s >= .5).sum()):,}"  # noqa: E731
    sf = (cell / FT) ** 2; say(f"3. THE SQUARES (inside 26 ft, over 2 ft up, 3 plant cells or more; sq ft). Of their cells evergreen {_share(ev[kn].sum(), kn.sum())}. By the share of a square's cells named so: {b(s)}. THE MAP: tree or shrub {sf * (std == 1).sum():,.0f}, EVERGREEN {sf * (std == 2).sum():,.0f} (live, seven walks: {LIVE_SQFT[0]:,} and {LIVE_SQFT[1]}).")
    bl = near & (C["h"] > KNEE) & np.isin(C["yk"], [wide("tree"), wide("evergreen")]); _, n, i = tally(np.floor(E[bl] / .6096), np.floor(N[bl] / .6096), np.floor(C["h"][bl] / .5)); q = np.bincount(i, weights=ev[bl], minlength=len(n))[n >= 3] / n[n >= 3]; say(f"   The same by the 2 ft blocks that give a dot its name: {b(q)}.")
    alone = [again(near & (C["w"] == q)) for q in range(len(walks))]; some = np.any([a == 2 for a in alone], 0) if alone else std == 9; say("   EACH WALK ALONE, evergreen beside tree or shrub: " + "; ".join(f"{w['id']} {sf * (a == 2).sum():,.0f} / {sf * (a == 1).sum():,.0f}" for w, a in zip(walks, alone)) + f". Evergreen by some walk alone {sf * some.sum():,.0f}, and of that not on the map of them all {sf * (some & (std != 2)).sum():,.0f}."); out["alone"] = [int((a == 2).sum()) for a in alone]
    wb = []
    for ft in (33, 39):
        m = (C["h"] > KNEE) & (C["d"] <= ft * FT); g = CS.standing_kinds(E[m], N[m], C["h"][m], C["yk"][m], names, i0, j0, W, H, cell)[0]; wb.append(f"{ft} ft {sf * ((g == 2) | (std == 2)).sum():,.0f} ({sf * ((g == 2) & (std != 2)).sum():,.0f} new; {sf * ((g != 2) & (std == 2)).sum():,.0f} of today's would lose that wider vote, and stay)")
    say("   WOULD BE EVERGREEN, all plant names read for the vote and only the squares evergreen wins written over today's map, to " + "; ".join(wb) + ". A count; nobody has said that they are right.")
    # 4. the dots
    say("4. THE DOTS (the 3D view). Every rule in the code's order; of one dot a 3 in cube of its walk, evergreen / tree, seen from as far and as high (shrubs and low plants go by other rules):"); cb = np.sum([w["cubes"] for w in walks], 0); say(f"   {cb[0]:,} cubes hold an evergreen cell; the one cell kept of them is evergreen in {_share(cb[1], cb[0])}, another plant in {_share(cb[2], cb[0])}, of another name in {_share(cb[0] - cb[1] - cb[2], cb[0])}.")
    win = (C["high"] == 0) & (C["out"] != 1); hb = np.digitize(C["h"], HIGHS); st = band * 4 + hb; ne = np.bincount(st[win & ev], minlength=12).astype(float); tree = C["yk"] == wide("tree"); nt = np.bincount(st[win & tree], minlength=12).astype(float); use = nt >= 50; drops, like = {}, {}
    for q in [0, *range(2, len(steps))]:
        de = np.bincount(st[win & ev & (C["out"] == q)], minlength=12); dt = np.bincount(st[win & tree & (C["out"] == q)], minlength=12); drops[steps[q]] = (de.sum() / max(1, ne.sum()), float((ne * np.where(use, dt / np.maximum(nt, 1), 0)).sum() / max(1, ne[use].sum()))); like[steps[q]] = de[use].sum() / max(1, ne[use].sum())
    say("   " + "; ".join(f"{k} {100 * a:.0f}% / {100 * b:.0f}%" for k, (a, b) in drops.items() if a >= .005 or b >= .005) + "."); inn = (C["out"] == 0) & (C["high"] == 0); say(f"   In the file: {int((inn & ev).sum()):,} dots from an evergreen cell, of them called evergreen there {_share((inn & ev & (C['k12'] > 0)).sum(), (inn & ev).sum())}; {int((inn & ~ev & (C['k12'] > 0)).sum()):,} dots from another plant's cell called evergreen.")
    share_by = [int((win & ev & (C["w"] == q)).sum()) for q in range(len(walks))]; rules = {k: v for k, v in drops.items() if k not in ("in the file", "another walk's dot has its 3 in cube")}; top = max(rules, key=lambda k: rules[k][0]) if rules else None
    base = (ev & (C["high"] == 0)).sum(); bt = (~ev & (C["high"] == 0)).sum(); out["base"] = float(base / max(1, F[0].sum())); of = f"told of the cells that got a distance, in photos the dots read: {_share(base, F[0].sum())} of all the evergreen cells on the photos (of the other plants' {_share(bt, F[1].sum())})"
    if top:
        say(f"   Seen from as far and as high as 50 tree cells or more: {int(ne[use].sum()):,} of the {int(ne.sum()):,} evergreen cells. Among those the rule that takes most, {top}, takes {100 * like[top]:.0f}% of evergreens and {100 * rules[top][1]:.0f}% of trees.")
    if ne.sum() < POINTS_MIN or sum(v >= POINTS_WALK for v in share_by) < 2:
        pw = "NOT TOLD"
    elif rules and rules[top][0] >= SAME:
        pw = f"LOST TO ONE RULE: {top}" + (", NO TREES TO HOLD IT TO" if ne[use].sum() < POINTS_WALK else ", MORE THAN TREES" if like[top] >= MORE * rules[top][1] else ", AS TREES ARE")
    else:
        pw = "KEPT AS OFTEN AS NOT" if sum(a for a, _ in rules.values()) <= SAME else "LOST TO SEVERAL RULES"
    if doc["found"][0] and doc["found"][1] < .99 * doc["found"][0]:
        pw = "NOT TOLD"; say(f"   ONLY {_share(doc['found'][1], doc['found'][0])} of the tree dots find their own photo cell again: the dots' half is NOT TOLD.")
    out["points"] = pw; out["like"] = {k: float(v) for k, v in like.items()}; out["drops"] = {k: [float(a), float(b)] for k, (a, b) in drops.items()}
    # 5. second choice and green: told, in no bar
    tr = ~ev & (C["h"] > CROWN_UP); sh = np.isin(C["second"], (wide("evergreen"), 254)); G = np.array([w["check"] for w in walks]).sum(0); say("5. TOLD, IN NO BAR. " + ("The labeller's second choice was not kept. " if (C["second"] == 255).all() else f"Of the other plants' cells over 6 ft up, evergreen was the second choice in {_share((tr & sh).sum(), tr.sum())}, within 10 points of the first in {_share((tr & (C['second'] == wide('evergreen'))).sum(), tr.sum())}. ") + "GREEN in the photo, under 13 ft / 13 to 26 / 26 to 39: " + "; ".join(f"{k} " + " / ".join(_share((C["green"][m & (band == z)] > 0).sum(), (m & (band == z)).sum()) for z in range(3)) for k in PLANTS for m in [C["yk"] == wide(k)]) + f"; building and paving, which are not green, {_share(G[0, 1], G[0, 0])}.")
    B = np.sum([w["before"] for w in walks], 0); out["before"] = B.tolist()
    if B.sum():
        say(f"   THE LABELLER USED BEFORE 2026-12-05, on the same cells: it names evergreen {_share(B[0].sum(), B[:2].sum())} of ITS plant cells. Of its {B[0].sum():,} evergreen cells today's calls {_share(B[0, 0], B[0].sum())} evergreen, {_share(B[0, 1], B[0].sum())} another plant, {_share(B[0, 2], B[0].sum())} no plant; of today's {B[:, 0].sum():,} it called {_share(B[1, 0], B[:, 0].sum())} another plant, {_share(B[2, 0], B[:, 0].sum())} none. By walk, its evergreen and today's: " + "; ".join(f"{w['id']} {sum(w['before'][0]):,} and {sum(r[0] for r in w['before']):,}" for w in walks) + ". Which of the two is right, no count here says.")
    else:
        say("   The labeller used before 2026-12-05 was not asked.")
    hp = C["h"] > CROWN_UP; say(f"   Over 6 ft up: green and named evergreen {int((hp & ev & (C['green'] > 0)).sum()):,}, green and not so named {int((hp & ~ev & (C['green'] > 0)).sum()):,}, so named and not green {int((hp & ev & (C['green'] == 0)).sum()):,}, neither {int((hp & ~ev & (C['green'] == 0)).sum()):,}. Green is no proof of a pine: ivy, moss and holly are green, and a dark pine against the sky may not be.")
    # 6. the crowns, cut twice
    y, x = row - j0, col - i0; ins = (y >= 0) & (x >= 0) & (y < H) & (x < W); at = np.zeros(len(C), np.uint8); at[ins] = std[y[ins], x[ins]]; cuts = {"the lidar's crowns": follow(C, row, col, ev, at, lidar, steps, unplaced), "plain 10 ft tiles": follow(C, row, col, ev, at, None, steps, unplaced)}
    say(f"6. THE CROWNS. A photo votes with {PHOTO_CELLS} plant cells over 6 ft up on it, a walk with {WALK_PHOTOS} such photos, each by half or more. FIRM: two walks for it, and twice as many as against; DISPUTED: one or more for, one or more against, and not firm. ONE WALK: one for it, and no other saw it well enough to vote.")
    for nm, K in cuts.items():
        sq = K["area"][K["kind"] == "FIRM"].sum(0); say(f"   By {nm}: {K['n']:,} pieces, {int(K['voted'].sum()):,} voted on by two walks or more; " + ", ".join(f"{k.lower()} {v:,}" for k, v in K["count"].items()) + f". The firm ones' squares that hold 3 evergreen cells to 39 ft: no 3 plant cells inside 26 ft {sq[0]:,} sq ft, voted and lost {sq[1]:,}, on the map {sq[2]:,}; by crown, where half or more of it goes: " + ", ".join(f"{k.lower()} {v}" for k, v in K["at"].items()) + "; those of one walk: " + ", ".join(f"{k.lower()} {int(((K['kind'] == 'ONE WALK') & (K['place'] == k)).sum())}" for k in K["at"]) + f". {K['word']}.")
    K = cuts["the lidar's crowns"]; U, n, e = K["photos"]; some = K["fo"][U[:, 0]] >= 1; mix = some & (e >= .2 * n) & (e <= .8 * n); dist = tally(K["ids"][hp], C["w"][hp], C["pic"][hp]); dm = np.bincount(dist[2], weights=C["d"][hp], minlength=len(dist[1])) / dist[1]; dm = dm[dist[1] >= PHOTO_CELLS]; nearer = dm < BANDS[0]; both = [q for q in np.unique(U[some, 0]) if min((nearer & (U[:, 0] == q)).sum(), (~nearer & (U[:, 0] == q)).sum()) >= WALK_PHOTOS]; f = [np.mean([(2 * e >= n)[(U[:, 0] == q) & z].mean() for q in both]) if both else np.nan for z in (nearer, ~nearer)]
    say(f"   Of the photos of a crown some walk calls evergreen, {_share(mix.sum(), some.sum())} have evergreen and another plant on it together, a fifth of it or more each (the owner's rule: evergreen only for evergreens alone, so a pine behind bare branches may rightly be \"tree\")." + (f" The same crown near and far ({len(both)} of them with 3 photos each side of 13 ft): called evergreen by {100 * f[0]:.0f}% of the near photos and {100 * f[1]:.0f}% of the far." if both else " No such crown has 3 photos each side of 13 ft."))
    firm = K["kind"][K["ids"]] == "FIRM"; cand = firm & near & (C["h"] > KNEE) & (at == 1); csq = np.unique((row * (1 << 20) + col)[cand]); no = clear_against(ev[kn], (row * (1 << 20) + col)[kn], C["w"][kn]); say(f"   WOULD BE, a firm crown giving its squares the name: {sf * len(csq):,.0f} sq ft of tree or shrub, less {sf * np.isin(csq, no).sum():,.0f} with a clear vote against it: {sf * (len(csq) - np.isin(csq, no).sum()):,.0f} would change.")
    words = [v["word"] for v in cuts.values()]; word = words[0] if words[0] == words[1] else "NOT TOLD"
    # the checks that void it
    if live:
        for w in walks:
            p, d, t = LIVE[w["id"]]; g = doc["points"].get(w["id"], 0); ts = 100 * (w["all"][wide("tree")] + w["all"][wide("evergreen")]) / max(1, sum(w["all"]))
            if w["photos"] + w["not_used"] != p:
                bad.append(f"{w['id']}: {w['photos'] + w['not_used']} photos named, the live update had {p}")
            if abs(g / d - 1) > .1:
                bad.append(f"{w['id']}: {g:,} dots, the live map {d:,}")
            if abs(ts - t) > 1.5:
                bad.append(f"{w['id']}: {ts:.1f}% of its cells tree or evergreen, the live update {t}%")
        g, d = sum(doc["points"].get(w, 0) for w in SIX), sum(v[1] for v in LIVE.values()); say(f"HELD TO THE LIVE UPDATE OF 2026-12-31, these six walks: {g:,} dots, {d:,} there ({100 * (g / d - 1):+.1f}%).")
        if abs(g / d - 1) > .05:
            bad.append("the dots all told are over 5% from the live map's")
    if bad:
        say("VOID, NOT THE MAP THAT WAS ASKED ABOUT: " + "; ".join(bad) + ". The numbers stand as told and give no word."); word = pw = "NOT TOLD"; out["points"] = pw
    say("=" * 62); say(f"THE WORD ON THE NAME: {word}." + (f" (The two cuts part: {words[0]} by the lidar's crowns, {words[1]} by plain tiles.)" if words[0] != words[1] else "") + f" Next: {NEXT[word]}."); say(f"THE WORD ON THE POINTS: {pw}" + (f", {of}" if pw != "NOT TOLD" else "") + "." + (" MOST OF THEM ARE LOST BEFORE ANY RULE OF THE DOTS: step 2 says how, and no rule of the dots can bring those back." if pw != "NOT TOLD" and base < .5 * F[0].sum() else "") + (" Next: the trial that waits since 2026-12-09 (study word tree-green, docs/SMALL-GAINS.md T7), shown on named pines beside today's view." if pw.startswith("LOST") else ""))
    out.update(word=word, words=words, bad=bad, count=K["count"], at=K["at"], crowns=kept(C, E, N, ev, K, steps, iw)); out["ask"] = pick(C, E, N, ev, K, iw, say); return out


def kept(C, E, N, ev, K, steps, iw):
    """What a later telling needs of each crown that two walks or more voted on, or one named: privately"""
    o = []; win = (C["high"] == 0) & (C["out"] != 1); order = np.argsort(K["ids"], kind="stable"); cutp = np.searchsorted(K["ids"][order], np.arange(K["n"] + 1))
    for q in np.flatnonzero(K["voted"] | (K["fo"] > 0)):
        i = order[cutp[q]:cutp[q + 1]]; w = i[win[i]]; o.append(dict(id=int(q), e=round(float(np.median(E[i])), 2), n=round(float(np.median(N[i])), 2), lidar=bool(K["by"][i[0]]), kind=str(K["kind"][q]), place=str(K["place"][q]), walks_for=int(K["fo"][q]), against=int(K["ag"][q]), area=K["area"][q].tolist(), cells=len(i), evergreen=int(ev[i].sum()), green=int((C["green"][i] > 0).sum()), before=int((C["old"][i] == 1).sum()) if (C["old"][i] < 255).any() else None, dots={steps[k]: int((C["out"][w] == k).sum()) for k in np.unique(C["out"][w])}))
    return o


ASKED_APART = 31      # ft: the owner's crowns stand so far from one another (owner_pines.py ONE_PLACE, and a foot over): nearer ones may be one tree


def pick(C, E, N, ev, K, iw, say=say, most=12):
    """Twelve crowns for the owner, by how well they were seen and not by what a rule makes of them: three the labeller names (in one walk or more), three that only the labeller before it named, three that are green and not named, three of none of these; each ASKED_APART from all taken before it, whatever its sort, the sorts choosing in turn (docs/TWIN-TUNING.md 6.125 (8)); fewer than twelve where no more stand so; the best photo of each and the cells that outline it there"""
    U, n, e = K["photos"]; hp = C["h"] > CROWN_UP; cells = np.bincount(U[:, 0], weights=n, minlength=K["n"]); best = np.argsort(-cells); g = tally(K["ids"][hp], C["w"][hp]); 
    two = lambda m, least: np.bincount(g[0][(g[1] >= 60) & (np.bincount(g[2], weights=m[hp], minlength=len(g[1])) >= least * g[1]), 0], minlength=K["n"]) >= 2  # noqa: E731      (in two walks, 60 cells each)
    green, was, named, ok = two(C["green"] > 0, .3), two(C["old"] == 1, .5), K["fo"] >= 1, K["voted"] | (K["fo"] >= 1); groups = (("named evergreen", named), ("so named only by the labeller before", was & ~named), ("green, not so named by either", green & ~named & ~was), ("none of these", ~green & ~named & ~was)); L = [[int(q) for q in best if ok[q] and m[q]] for _, m in groups]; take = [[] for _ in groups]; at = {q: (float(np.median(E[K["ids"] == q])), float(np.median(N[K["ids"] == q]))) for q in {q for l in L for q in l}}
    far = lambda q: all(np.hypot(at[q][0] - at[p][0], at[q][1] - at[p][1]) >= ASKED_APART * FT for l in take for p in l)  # noqa: E731
    for full in (most // len(groups), most):      # (each sort its share first, then the places that are left)
        more = True
        while more and sum(map(len, take)) < most:
            more = False
            for a, l in enumerate(L):
                q = next((q for q in l if far(q)), None) if len(take[a]) < full and sum(map(len, take)) < most else None
                if q is not None:
                    take[a].append(q); more = True
    o = []
    for (nm, _), l in zip(groups, take):
        for q in l:
            m = U[:, 0] == q; j = np.flatnonzero(m)[np.argmax(n[m])]; s = hp & (K["ids"] == q) & (C["w"] == U[j, 1]) & (C["pic"] == U[j, 2]); o.append(dict(id=q, group=nm, walk=iw[U[j, 1]], photo=int(U[j, 2]), cells=C["cell"][s].tolist()))
    say("KEPT FOR THE OWNER, privately: " + ", ".join(f"{len(l)} crowns {nm}" for (nm, _), l in zip(groups, take)) + f", the best seen of each sort that stand {ASKED_APART} ft or more from every other. Until the owner has told which are pines, no count above says where PINES are lost, only where the NAME is."); return o


# ---------------------------------------------------------------- what the owner told

WORDS_OF = ("evergreen", "both", "bush", "ivy", "bare", "cannot tell", "either", "wrong thing")
TOLD_MIN = 4


def told(R, A, say=say):
    """R: pines-<run>.json; A: {crown's id: one of WORDS_OF} -> the word: where the crowns that ARE evergreens were lost"""
    if R.get("bad"):
        raise SystemExit("that run was void: nothing is told of it")
    of = {str(c["id"]): c for c in R["crowns"]}; odd = [k for k in A if k not in of] + [v for v in A.values() if v not in WORDS_OF]
    if odd or not A:
        raise SystemExit(f"{len(odd)} answers of a crown that run has not, or in no word of the page; nothing is told" if A else "no answer")
    n = {w: sum(v == w for v in A.values()) for w in WORDS_OF}; say(f"THE OWNER'S ANSWERS, {len(A)} crowns (the places were picked: they test the picking, they are no share of the lot): " + ", ".join(f"{k} {v}" for k, v in n.items() if v) + ".")
    P = [of[k] for k, v in A.items() if v == "evergreen"]; no = [of[k] for k, v in A.items() if v in ("bare", "ivy")]; where = lambda c: "NOT NAMED" if c["walks_for"] == 0 else "DISAGREE" if c["against"] and c["kind"] != "FIRM" else c["place"]; at = {}  # noqa: E731
    for c in P:
        at[where(c)] = at.get(where(c), 0) + 1
    say("   Of the evergreens: " + (", ".join(f"{k.lower()} {v}" for k, v in sorted(at.items(), key=lambda q: -q[1])) or "none") + f". Of the {len(no)} told to be bare or ivy, {sum(c['walks_for'] > 0 for c in no)} were named evergreen by some walk. Of {n['both']} told to be both, {sum(c['walks_for'] > 0 for k, v in A.items() if v == 'both' for c in [of[k]])}.")
    if any(c.get("before") is not None for c in P):
        say(f"   Of the evergreens, {sum(2 * (c.get('before') or 0) >= c['cells'] for c in P)} had half their cells or more so named by the labeller before, {sum(2 * c['evergreen'] >= c['cells'] for c in P)} by today's.")
    d = {}; [d.__setitem__(k, d.get(k, 0) + v) for c in P for k, v in c["dots"].items()]; t = sum(d.values()); say("   Their dots, by any plant's name, one a 3 in cube of each walk: " + (", ".join(f"{k} {_share(v, t)}" for k, v in sorted(d.items(), key=lambda q: -q[1]) if v) or "none") + ".")
    best = max(at, key=at.get) if at else None; word = best if len(P) >= TOLD_MIN and best != "mixed" and at[best] >= MOST * len(P) else "NOT TOLD"; nxt = {"NOT NAMED": "the labeller: a lesson from curated public pictures of yard evergreens together with the owner's names; on Modal, ask first", "DISAGREE": "the labeller, as for NOT NAMED: it knows them from some sides only", "THE NAME ARRIVES": "no rule of the map: these pines are on it by name. What is missing is other trees, or the points", "NOT TOLD": "nothing is built: too few of them, or no one place has two thirds"}
    say(f"THE WORD, of {len(P)} crowns the owner calls evergreens ({TOLD_MIN} wanted, two thirds of them lost in one place): {word}. Next: {nxt.get(word) or NEXT[word]}."); return dict(word=word, at=at, n=n)


# ---------------------------------------------------------------- the naming, and the door

def _id(d):
    return os.path.basename(os.path.normpath(d)).split("-")[-1]


def _one(f, r, net, lut, before):
    from PIL import Image

    import ground_labels as GL
    import replay_names as RN
    nx, ny = (int(v) for v in np.fromfile(r, "<u2", count=2)); jj, ii = np.mgrid[0:ny, 0:nx]; img = np.asarray(Image.open(f).convert("RGB").resize((GL.YARD_W, GL.YARD_H), Image.BILINEAR), np.float32) / 255.
    L = net.run(None, {"pixels": ((img - [.485, .456, .406]) / [.229, .224, .225]).transpose(2, 0, 1)[None].astype(np.float32)})[0][0]; h, w = L.shape[1:]; L = L[:, np.clip(((jj + .5) / ny * h).astype(int), 0, h - 1), np.clip(((ii + .5) / nx * w).astype(int), 0, w - 1)].reshape(len(L), -1); a = L.argmax(0); p = np.exp(L - L.max(0)); p /= p.sum(0); i = np.arange(len(a)); top = p[a, i].copy(); p[a, i] = -1; b = p.argmax(0)
    if before is not None:
        o = RN.names_of(before[0], f, r)[2]; k_ = np.array([1 if v == "evergreen" else 2 if v in PLANTS else 0 for v in before[1]], np.uint8); RN.write_names(f[:-4] + ".y3", nx, ny, k_[o])
    RN.write_names(f[:-4] + ".yk", nx, ny, a); RN.write_names(f[:-4] + ".ade", nx, ny, lut[a]); RN.write_names(f[:-4] + ".y2", nx, ny, np.concatenate([b, np.clip(np.round(255 * (top - p[b, i])), 0, 255)]))


def answers(net, kinds):
    """The labeller answers one blank picture, in as many kinds as its list has; else the reason it does not"""
    import ground_labels as GL
    a = np.asarray(net.run(None, {"pixels": np.zeros((1, 3, GL.YARD_H, GL.YARD_W), np.float32)})[0]); return None if a.ndim == 4 and a.shape[1] == len(kinds) and np.isfinite(a).all() else f"its answer has the shape {a.shape} and its list {len(kinds)} kinds"


def name(d, net, kinds, before=None):
    """Every photo of the walk that has raw depth, named as ground_labels.py's yard part names it, to the byte; beside it .y2: the second choice, and how far behind (255 = the whole way) -> how many"""
    import ground_labels as GL
    import replay_names as RN
    lut = np.array([GL.YARD_TO.get(k, 7) for k in kinds], np.uint8); done = 0
    for k in RN.keys(d):
        f = os.path.join(d, k["name"]); r = f[:-4] + ".rdepth"
        if not (os.path.exists(f) and os.path.exists(r)):
            continue
        try:
            _one(f, r, net, lut, before); done += 1
        except Exception as x:      # (the error's own words hold the photo's name, and the log is public)
            raise SystemExit(f"{_id(d)}: a photo could not be named ({type(x).__name__}): nothing is told") from None
    json.dump(dict(kinds=list(kinds)), open(os.path.join(d, "yard-kinds.json"), "w")); return done


def main(a):
    if a[:1] == ["--selftest"]:
        import pine_trail_yard
        return pine_trail_yard.selftest(*a[1:])
    if any(NEVER in v for v in a):
        raise SystemExit("the walk kept unread is named: nothing is read")
    if a[:1] == ["answers"] and len(a) == 3:
        try:
            import replay_names as RN
            kinds = json.load(open(a[2]))["kinds"]; why = None if "evergreen" in kinds else "it has no kind evergreen"; why = why or answers(RN.session(a[1]), kinds)
        except Exception as x:
            why = type(x).__name__
        if why:
            raise SystemExit(f"  a labeller that gives no answer: {why}.")
        return None
    if a[:1] == ["name"] and len(a) > 3:
        import hashlib

        import replay_names as RN
        kinds = json.load(open(a[2]))["kinds"]; assert all(k in kinds for k in PLANTS), "its kinds lack one of evergreen, tree, shrub, plant"; net = RN.session(a[1]); dirs, before = a[3:], None
        if dirs[:1] == ["--before"]:
            was = json.load(open(dirs[2]))["kinds"]; before = (RN.session(dirs[1]), was); dirs = dirs[3:]
            if "evergreen" not in was:
                say("  The labeller before has no kind evergreen: it is not asked."); before = None
        for d in dirs:
            say(f"  {_id(d)}: {name(d, net, kinds, before):,} photos named (the labeller's file {hashlib.sha256(open(a[1], 'rb').read()).hexdigest()[:12]}, {len(kinds)} kinds).")
        return None
    if a[:1] == ["read"] and len(a) in (4, 5):
        R = read(dict(np.load(a[1], allow_pickle=False)), lidar_tops(a[2]), a[4:] == ["--live"]); json.dump(R, open(a[3], "w")); return None
    if a[:1] == ["told"] and len(a) == 3:
        told(json.load(open(a[1])), json.load(open(a[2]))); return None
    raise SystemExit(__doc__)


if __name__ == "__main__":
    main(sys.argv[1:])
