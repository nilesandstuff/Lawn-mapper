#!/usr/bin/env python3
"""
WHY THE WALKS PUT TALL SOLID PIECES BY A ROOF'S EDGE WHERE THE PICTURES SEE SKY (core session, 2026-12-25; docs/TWIN-TUNING.md 6.60). It changes no map.

surfaces.py calls a foot square solid in eight ways and takes its height from four places, and says neither in its files. With the study word `tops` (off; tune-make.sh study=default+tops) it hands every solid and deck square outside the lidar's roofs, or within 2 ft of their edge, to dump() below, just after structures.json is written; nothing it writes for the map changes. Then, beside what tune_walls.py says of the pieces:

  python -I scan/tools/tune_tops.py read <out.json> <grid dir> <evidence dir, or -> --map <name> <maps dir> <light dir> --judge <photos|captures>=<walls json> [--judge ..] [--map ..]
      (the first --judge decides which pieces are false and which stand; the light dir holds tune-walls.mjs's files of the same map)
  python -I scan/tools/tune_tops.py pool <out.json> <out.json> ..      the lots together, from what `read` wrote
  python -I scan/tools/tune_tops.py --selftest
      out.json is private (it holds each piece's numbers, square by square); sizes, heights, shares, counts and kinds alone are printed.

1. PIECE BY PIECE (tune_walls.py's own pieces, found again by their place and size): by which way its squares were made; where their tops came from; and of its height, in steps of a foot from 1 ft up to the top the square was given: in how many the walks have a cell called built (the ones the rule reads, up to 13 ft; over that, and besides, the depth of every walk as thinned for the 3D view), the lowest, the longest run with none; the walks and pictures behind the cells; what they were called; the sight lines that go through the square on their way to something 1.5 ft and more past it; and how far outside the lidar's outline it stands.
   THE WAYS a solid square is made: the lidar's own square (its middle inside the outline, a part of it over the edge); the lidar's shape moved out; the walks' own cells (or the lidar's shape moved out over them: said apart), told apart by the square's own profile as A WALL FROM LOW DOWN, HIGH OVER LOW (a run of 4 ft and more with nothing between what is low and what is high) and HANGS (nothing built under 6 ft); a wall plane of ARCore's with no such cells; filled between walls or in a corner of the outline, with no cell of the walks' in it, or though they have some; a ceiling seen from under it; a hot tub by name.
   So "an eave, a gutter or a branch over a low thing" (6.60) is HIGH OVER LOW and HANGS; everything else is something else, and WALL FROM LOW DOWN is its opposite.
2. BY WAY AND BY WHERE THE TOP CAME FROM: square feet in the pieces the first judge calls false (not there, somewhere else, too tall, hangs), in those that stand, and in the rest; and with a twin its own cells there, built / plant / empty, the lock box left out.
3. DOES THE TWIN HAVE ANYTHING WHERE THE WALKS HAVE NO CELL: the metre cells the walls fill, with a built cell of the walks in them or without.
   (False is what the first judge calls false and the twin, where there is one, does not have more built than empty; and what stands the other way round. What is false stands by the lidar's edge, so what stands farther off than `near` ft is counted with the rest: beside a fence far off, whatever goes with being near a house would look like the cause. --far 1: those that stand far off are told in a column of their own instead, false / standing near / standing far off / the rest: they are the walks' best walls, and nobody saw how they were made.)
4. WHICH NUMBER TELLS FALSE FROM RIGHT. For each: of 100 pairs of one false and one right, in how many the false one has more of it (0 is as good as 100). By pieces; by squares of those pieces; by squares as the twin has them. The squares of a piece are not independent: their bounds are by dealing whole pieces. A number is TOLD only when it falls outside what the words "false" and "right" dealt again give it, the taller the sooner false as among the real ones, by more than any of the numbers does in 19 of 20 dealings. (Not so with the squares and the twin's word: a tall square has more air over the thing in it, whatever made it.)
A second judge: only whether what set the height comes out the same by him.

WHAT IT CANNOT TELL: whether a piece is false (that is the judges' word, and they tell only what has sky behind it); why a cell was placed or called what it was; which of two things made a square that both would have made (the walks' own cells are named first where the lidar has nothing, the lidar where it has its square). The built cells are known to a foot; a sight line's height is over the ground at its far end, taken as level. The yard labeller's finer names (window, wall, pergola) are not kept for built cells by surfaces.py; only wall-like and floor-like are.
"""
import base64
import json
import math
import os
import sys
import zlib

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
FT, FOOT = 3.28084, 0.3048
NB = 34                                                        # steps of a foot
KNOBS = dict(gap=4.0, hangs=6.0, reach=6.0, step=.1, past=.45, draws=1000, tell=14, stand=6, near=6.0, far=0.0)      # far: 1, what stands far from the lidar's outline in a column of its own (2026-12-25; 0 as it was, lumped with the rest)
WAYS = ("nothing known", "the lidar's own square (inside its outline)", "the lidar's shape moved out", "own cells, A WALL FROM LOW DOWN", "own cells, HIGH OVER LOW", "own cells, HANGS", "a wall plane, no such cells", "FILLED, seen by nobody", "a ceiling seen from under", "a hot tub by name",
        "a low shape of the lidar's called a deck", "boards lying flat, in or beside a shape of the lidar's", "boards by their name", "boards by lying flat", "a floor plane", "FILLED, though the walks have built cells in it")
NONE_, LIDAR, MOVED, OWN, OVER, HANGS, PLANE, FILL, CEIL, HOT, SHAPE, INSIDE, NAMED, FLAT, FLOOR, FILLON = range(16)
TOPS = ("none", "the walks' cells", "the lidar's height", "ARCore's plane", "the middle of the nine nearest, mostly the lidar's", "the middle of the nine nearest, mostly the walks'")
BAD = ("not there", "stands somewhere else", "too tall", "hangs in the air, filled from the grass")      # tune_walls.py CAUSES
FALSE, RIGHT, REST, FAR = 0, 1, 2, 3


# ---------------------------------------------------------------- handed over by surfaces.py (study word tops)

def sights(walks, lut, i0, j0, cell, n, K=KNOBS):
    """THE SIGHT LINES THROUGH each asked square (lut: square -> its row, -1 none): camera to cell, stopped `past` m short of the cell -> through (n, NB) lines by height, ended (n, NB) the cells that end in it, by_walk (n, walks) lines 1 ft up and more, pictures (n,) that see through it"""
    H, W = lut.shape; thr, end, byw, pics = np.zeros(n * NB, np.int64), np.zeros(n * NB, np.int64), np.zeros((n, max(1, len(walks))), np.int64), np.zeros(n, np.int64)
    for q, w in enumerate(walks):
        if "ce" not in w or not len(w["e"]):
            continue
        ok = (w["q"] >= 1) & (w["used"] != 4) & (w["rng"] > .5) & (w["rng"] <= K["reach"]); at = np.flatnonzero(ok); seen = []
        c, r = np.floor(w["e"][at] / cell).astype(np.int64) - i0, np.floor(w["n"][at] / cell).astype(np.int64) - j0; inb = (c >= 0) & (r >= 0) & (c < W) & (r < H); row = np.where(inb, lut[np.where(inb, r, 0), np.where(inb, c, 0)], -1); b = np.floor(w["h"][at] * FT).astype(np.int64); k = (row >= 0) & (b >= 1) & (b < NB); end += np.bincount(row[k] * NB + b[k], minlength=n * NB)
        for s in range(0, len(at), 400000):
            a = at[s:s + 400000]; C = np.stack([w[x][a] for x in ("ce", "cn", "ch")], 1).astype(np.float64); D = np.stack([w[x][a] for x in ("e", "n", "h")], 1).astype(np.float64) - C; R = w["rng"][a].astype(np.float64); D /= R[:, None]; last = np.full(len(a), -1, np.int64); pic = w["pic"][a].astype(np.int64)
            for t in np.arange(0, K["reach"], K["step"]):
                k = np.flatnonzero(t <= R - K["past"])
                if not len(k):
                    break
                P = C[k] + t * D[k]; c, r, b = np.floor(P[:, 0] / cell).astype(np.int64) - i0, np.floor(P[:, 1] / cell).astype(np.int64) - j0, np.floor(P[:, 2] * FT).astype(np.int64); inb = (c >= 0) & (r >= 0) & (c < W) & (r < H) & (b >= 0) & (b < NB); row = np.where(inb, lut[np.where(inb, r, 0), np.where(inb, c, 0)], -1); code = np.where(row >= 0, row * NB + b, -1); new = (code >= 0) & (code != last[k]); last[k] = code; thr += np.bincount(code[new], minlength=n * NB); up = new & (b >= 1); byw[:, q] += np.bincount(row[up], minlength=n); seen.append(np.unique(row[up] * 10 ** 7 + pic[k[up]] % 10 ** 7))
        if seen:
            pics += np.bincount(np.unique(np.concatenate(seen)) // 10 ** 7, minlength=n)
    return thr.reshape(n, NB), end.reshape(n, NB), byw, pics


def dump(S, path):
    """What surfaces.py calls when structures.json is written. A fault here is said and costs the map nothing."""
    try:
        _dump(S, path)
    except Exception as e:
        print(f"     HOW EACH SQUARE WAS MADE is not kept: Error, {type(e).__name__}: {str(e)[:120]}")


def _dump(S, path):
    """S: every name of surfaces.py's main (and its module) as they stand then. Reads them, changes none."""
    from scipy import ndimage
    from scipy.spatial import cKDTree
    H, W, i0, j0, cell = int(S["H"]), int(S["W"]), int(S["i0"]), int(S["j0"]), float(S["CELL"]); no = np.zeros((H, W), bool); lidar = S.get("lidar_b") is not None; on = lambda k: S[k] if k in S and S[k] is not None else no  # noqa: E731
    sk, tp = S["sk_"], S["tp_"]; LK, LT = (S["LK"], S["LT"]) if lidar else (np.zeros((H, W), np.uint8), np.zeros((H, W))); out = LK == 0
    ask = np.isin(sk, (4, 5)) & (tp > 0); at = np.flatnonzero(ask); n = len(at); lut = np.full(H * W, -1, np.int64); lut[at] = np.arange(n); f = lambda a: np.asarray(a).ravel()[at]  # noqa: E731
    BE, BH, BK, BL, BR, BS, BW, key = (S[k] for k in ("BE", "BH", "BK", "BL", "BR", "BS", "BW", "bkey")); mine = S["bok"] & np.isin(BK, (8, 9)) & (BH > .15) & (BH <= S["STRUCT_TOP_M"]) & S["bin_"]; num, p10, p50, p90, src = S["sq_stats"](mine); stands = (num >= S["MIN_PTS"]) & (2 * num >= S["ground_all"]) & (p90 - p10 >= S["STAND_M"]) & (p90 >= S["STAND_TOP_M"]) & (src >= 2)
    row = np.where(mine, lut[key], -1); k = np.flatnonzero(row >= 0); row = row[k]; count = lambda m=slice(None): np.bincount(row[m], minlength=n); band = np.minimum(NB - 1, np.floor(BH[k] * FT).astype(np.int64)); cells = np.bincount(row * NB + band, minlength=n * NB).reshape(n, NB); nw = len(S["Bs"]); walks = np.bincount(row * nw + BW[k], minlength=n * nw).reshape(n, nw)
    # BY WHICH WAY, in the order that says most: a ceiling (a square that is no solid of surfaces.py's own and is handed on as one for that alone), the lidar where it has its own square, then the walks' own cells whoever drew the shape (`moved` keeps that a shape of the lidar's was drawn out over it), then what needed none
    lab, fill, own = on("ld_w"), on("fill_"), on("own_w") | on("w_solid") | (no if lidar else on("own_solid_sq")); own = own & (sk == 4); shp = no.copy()
    for _, fp, y0, x0, word in S.get("shapes_info") or []:
        if word == "a deck":
            shp[y0:y0 + fp.shape[0], x0:x0 + fp.shape[1]] |= fp
    way = np.zeros((H, W), np.uint8)
    for w, m in ((HOT, on("hot_sq")), (CEIL, no if lidar else on("roofed_sq")), (FILL, fill), (FILLON, fill & (num >= S["MIN_PTS"])), (PLANE, own), (MOVED, on("l_solid") & (LK == 0)), (OWN, stands & ~fill), (LIDAR, on("l_solid") & (LK > 0)), (CEIL, on("roof_seen") & ~on("solid_sq"))):
        way[m & (sk == 4)] = w
    for w, m in ((FLAT, on("w_deck") | (no if lidar else on("deck_sq"))), (FLOOR, S["plane_floor"] > 0), (NAMED, lab), (INSIDE, on("l_deck")), (SHAPE, on("l_deck") & shp)):
        way[m & (sk == 5)] = w
    # WHERE THE TOP CAME FROM
    tops, deck, ls, ld = np.zeros((H, W), np.uint8), sk == 5, on("l_solid"), on("l_deck"); t = np.where(deck, S["top_deck"], S["top_solid"]); tops[(sk == 4) | deck] = 1
    tops[~deck & ls & (LT > 0) & (LT >= t - .051)] = 2; tops[~deck & ~ls & (S["plane_top"] > p90 + 1e-6)] = 3; tops[deck & ld & (p50 <= 0)] = 2; tops[deck & ~ld & (S["plane_floor"] > 0)] = 3
    if fill.any() and "base_" in S:
        y, x = np.nonzero(S["base_"] & (S["top_solid"] > 0)); fy, fx = np.nonzero(fill & (sk == 4))
        if len(y) and len(fy):
            m = min(int(S.get("FILL_TOP") or 9), len(y)); _, j = cKDTree(np.c_[y, x].astype(float)).query(np.c_[fy, fx].astype(float), k=m); tops[fy, fx] = np.where((tops[y, x][np.asarray(j).reshape(len(fy), m)] == 2).mean(1) >= .5, 4, 5)
    d, near = ndimage.distance_transform_edt(LK == 0, return_indices=True) if (LK > 0).any() else (np.full((H, W), 999.), np.zeros((2, H, W), int)); inn = ndimage.distance_transform_edt(LK > 0)
    built, plant = np.zeros((n, NB), np.int64), np.zeros((n, NB), np.int64); C = S.get("CLOUD_MAP") or []
    for w in C:
        c, r, b = np.floor(w["e"] / cell).astype(np.int64) - i0, np.floor(w["n"] / cell).astype(np.int64) - j0, np.floor(w["h"] * FT).astype(np.int64); g = np.flatnonzero((c >= 0) & (r >= 0) & (c < W) & (r < H) & (b >= 0) & (b < NB) & (w["used"] < 3)); g = g[lut[r[g] * W + c[g]] >= 0]; code = lut[r[g] * W + c[g]] * NB + b[g]
        for a, kinds in ((built, (8, 9, 10)), (plant, (2, 6))):
            a += np.bincount(code[np.isin(w["kind"][g], kinds)], minlength=n * NB).reshape(n, NB)
    thr, end, byw, pics = sights(C, lut.reshape(H, W), i0, j0, cell, n); far = np.full(n, np.nan); m = np.flatnonzero(np.isfinite(BR[k])); o = np.lexsort((BR[k][m], row[m])); u, first, c = np.unique(row[m][o], return_index=True, return_counts=True); far[u] = BR[k][m][o][first + c // 2]
    # (docs/TWIN-TUNING.md 6.100, for walls_split.py: THE CEILINGS, the squares handed on as solid for a roof seen from under it alone, with a top or without. Of each: the lowest and the highest of each walk's ceilings over it, m over the ground (0: that walk has none there); how far
    # it lies, ft, from the nearest square where that walk has a cell named built, floor or roof within a foot and a half of that height (99: none anywhere); and whether the lidar's roof, a foot of slack about it, lies there, where one walk's ceiling is enough)
    ceil = (sk == 4) & ((S["g8"] == 7) if lidar else on("roofed_sq") & ~on("own_solid_sq")); ca = np.flatnonzero(ceil); nc = len(ca); clo, chi, cfar = np.zeros((nc, len(S["PM"])), np.float32), np.zeros((nc, len(S["PM"])), np.float32), np.full((nc, len(S["PM"])), 99., np.float32)
    for q, pm in enumerate(S["PM"] if nc else ()):
        for m, h in pm[2]:
            u = m.ravel()[ca]
            if u.any():
                c = np.bincount(key[S["bok"] & (BW == q) & np.isin(BK, (8, 9, 10)) & (np.abs(BH - h) < .45) & S["bin_"]], minlength=H * W).reshape(H, W) > 0; away = ndimage.distance_transform_edt(~c).ravel()[ca] * cell * FT if c.any() else np.full(nc, 99.); cfar[u, q] = np.minimum(cfar[u, q], away[u]); clo[u, q] = np.where(clo[u, q] > 0, np.minimum(clo[u, q], h), h); chi[u, q] = np.maximum(chi[u, q], h)
    why = __import__("deck_own").told(S, J) if (J := S.get("deck_j")) is not None else {}      # (deck-why, deck-own: docs/TWIN-TUNING.md 6.106)
    if S.get("tilt_j") is not None:      # (step-tilt: docs/TWIN-TUNING.md 6.107)
        why = {**why, **__import__("step_tilt").dump(S["tilt_j"])}
    if S.get("UNDER_WORDS"):      # (ground-why, ground-under: docs/TWIN-TUNING.md 6.108)
        why = {**why, **__import__("own_ground").dump(S["STUDY"], S.get("gwhy_"))}
    if S.get("small_j") is not None:      # (small-why, small-seen: docs/TWIN-TUNING.md 6.110)
        why = {**why, **S["small_j"].dump(sk, S["WALK_ONLY_SQFT"])}
    if S.get("lvl_j") is not None:      # (deck-level: docs/TWIN-TUNING.md 6.111)
        why = {**why, **__import__("deck_level").dump(S["lvl_j"])}
    np.savez_compressed(path, **why, ceil_at=ca, ceil_low=clo, ceil_high=chi, ceil_far=cfar, ceil_lidar=on("roof_fp").ravel()[ca], all_hot=on("hot_sq") & (sk == 4), all_taken=S["own_up"] > 0 if "own_up" in S else no, v=1, grid=np.array([i0, j0, W, H]), cell=cell, at=at, kind=f(sk), top=f(tp), way=f(way), moved=f(on("l_solid") & out), tops=f(tops), lk=f(LK), lt=f(LT), out=np.where(LK == 0, d - .5, .5 - inn).ravel()[at] * cell * FT, roof=LT[tuple(near)].ravel()[at] * FT, roof_kind=LK[tuple(near)].ravel()[at], ground=f(S["ground_all"]), pictures=f(src), cells=cells, seen=built, plant=plant, walks=walks,
                        named_floor=count(BK[k] == 9), phone_built=count(BL[k] == 2), phone_other=count(BL[k] == 7), kept=count(~np.isfinite(BR[k])), far=far, thr=thr, end=end, thr_walks=byw, thr_pics=pics,
                        **({"roof_under": S["roof_under"]} if S.get("roof_under") is not None else {}), **({k: S[k] for k in ("deck_under", "deck_roof", "deck_by", "deck_walks")} if S.get("deck_under") is not None else {}), **{f"asked_{k}": v for k, v in (S.get("looks_said") or {}).items()}, **{f"all_{k}": v for k, v in dict(solid=sk == 4, own=own & stands, shape=on("l_solid"), plane=S["plane_top"] > 0, fill=fill | on("inside_sq"), walls=on("wall_w") if lidar else stands).items()})
    if S.get("roof_under") is not None:      # (roof-open, 6.102: R4 of its pass rules, on the lot the rule was not made on)
        ru = f(S["roof_under"]); k = np.flatnonzero((ru >= 15) & (ru < 255) & (f(sk) == 4)); m, x, t, e, w = looks_under(ru[k] / 10, thr[k], end[k])
        print(f"     THE LOOKS UNDER THEM (roof-open; built things for the fused model): of {len(k)} squares with an underside and a top, {m} have {UNDER_LINES} lines of sight or more between 1 ft up and a foot under the roof; more go through than end there on {x} ({100 * x / max(1, m):.0f}%; {100 * UNDER_THRU:.0f}% of {UNDER_LEAST} or more asked); lines through {t:,}, ended {e:,}. {w}.")
    if S.get("deck_under") is not None:      # (deck-under, 6.104: D3 of its pass rules)
        du, dr, by = f(S["deck_under"]) / 10, f(S["deck_roof"]) / 10, f(S["deck_by"]); k = np.flatnonzero(du > 0); low, up = du * FT + 1, np.where(dr > 0, dr, du + (OVER_BOARDS + 1) * FOOT); said = [looks_under(up[q], thr[q], end[q], low[q]) for q in (k, k[by[k] == 1], k[by[k] == 2])]; m, x, t, e, w = said[0]
        print(f"     THE LOOKS OVER THE BOARDS (deck-under; built things for the fused model): of {len(k)} squares with boards under a ceiling and a top, {m} have {UNDER_LINES} lines of sight or more between 1 ft over the boards and 1 ft under the ceiling ({OVER_BOARDS} ft over the boards where its height is not known); more go through than end there on {x} ({100 * x / max(1, m):.0f}%; {100 * UNDER_THRU:.0f}% of {UNDER_LEAST} or more asked); "
              + f"lines through {t:,}, ended {e:,}. Boards by cells: {said[1][1]} of {said[1][0]}; by a floor plane alone: {said[2][1]} of {said[2][0]}. 6.104 D3 {w}.")
    # (all_*: docs/TWIN-TUNING.md 6.90, for walls_why.py: of EVERY square of the map, one byte each: it is solid; the walks' own cells put it there; the lidar's shape as drawn again has it; an ARCore wall plane; filled between walls; wall cells of the walks stand on it. More than one may hold. all_hot: a hot tub by name. all_taken: a wall plane the map itself took: all_plane is read after the walk-by-walk pass, which adds planes the map did not)


OVER_BOARDS = 6                                                  # (6.104, D3; written before any run) ft over a deck's boards that are asked where nobody knows how high the ceiling is
UNDER_LINES, UNDER_LEAST, UNDER_THRU = 5, 40, .75                # (docs/TWIN-TUNING.md 6.102, R4, and 6.104, D3; written before any run) lines a square must have, squares there must be, and of them the share with more lines through than ended


def looks_under(under, thr, end, low=None):
    """Do the looks go through under a roof over open air? under: each square's underside, m; thr, end (n, NB): sights(). Between 1 ft (low: each square's own, ft) and the underside less 1 ft. A line that goes through is counted once for every foot of height it crosses in the square, one that ends there once: so the lines through are taken as
    the most in any one foot, which never makes them more than they were -> squares told, squares with more through, the lines of them (through, ended), the word"""
    b = np.arange(NB)[None]; k = (b >= (1 if low is None else np.maximum(1, np.asarray(low)[:, None] - 1e-9))) & (b + 1 <= np.asarray(under)[:, None] * FT - 1 + 1e-9); t, e = np.where(k, thr, 0).max(1, initial=0), np.where(k, end, 0).sum(1); told = t + e >= UNDER_LINES; n, x = int(told.sum()), int((told & (t > e)).sum())
    return n, x, int(t[told].sum()), int(e[told].sum()), "NOT TOLD" if n < UNDER_LEAST else "HOLDS" if x >= UNDER_THRU * n else "FAILS"


# ---------------------------------------------------------------- read beside the judges

def read_dump(d):
    """The run's folder -> dump()'s arrays, held against its structures.json"""
    f, s = os.path.join(d, "square-tops.npz"), os.path.join(d, "structures.json")
    if not (os.path.exists(f) and os.path.exists(s)):
        raise SystemExit("the made map does not say how its squares were made (task make, study=default+tops)")
    T = dict(np.load(f)); j = json.load(open(s)); un = lambda k: np.frombuffer(zlib.decompress(base64.b64decode(j[k])), np.uint8)  # noqa: E731
    if [j["i0"], j["j0"], j["w"], j["h"]] != T["grid"].tolist() or (un("kinds")[T["at"]] != T["kind"]).any() or (un("tops")[T["at"]] != T["top"]).any():
        raise SystemExit("square-tops.npz and structures.json are not of one making")
    return T


def on_columns(T, G):
    """The squares laid on the half-metre columns, as fuse.js lays them (by area) -> (square's row, column, share of the column)"""
    i0, j0, W, _ = T["grid"]; c, r = T["at"] % W, T["at"] // W; cell = float(T["cell"]); e0, n0 = (i0 + c) * cell, (j0 + r) * cell; o = []; de, dn = (G["east"][-1] - G["east"][0]) / (G["w"] - 1), (G["north"][0] - G["north"][-1]) / (G["h"] - 1); wall_e, wall_n = G["east"][0] - de / 2, G["north"][0] + dn / 2      # (the columns are a hair off half a metre)
    x, y = np.floor((e0 - wall_e) / de).astype(int), np.floor((wall_n - (n0 + cell)) / dn).astype(int)
    for a in range(3):
        for b in range(3):
            X, Y = x + a, y + b; ok = (X >= 0) & (Y >= 0) & (X < G["w"]) & (Y < G["h"]); k = np.flatnonzero(ok); L, U = wall_e + X[k] * de, wall_n - Y[k] * dn; w = np.minimum(e0[k] + cell, L + de) - np.maximum(e0[k], L); h = np.minimum(n0[k] + cell, U) - np.maximum(n0[k], U - dn); m = (w > 1e-9) & (h > 1e-9); o.append((k[m], Y[k[m]] * G["w"] + X[k[m]], w[m] * h[m] / (de * dn)))
    return tuple(np.concatenate(x) for x in zip(*o))


def profile(T):
    """Of each square's height, in feet, from 1 ft up to its top: the share of the steps with a built cell in them, the longest run with none, the lowest with one, how far the top stands over the highest; and its way, the walks' own told by that -> dict"""
    n = len(T["at"]); top = T["top"] * .1 * FT; last = np.clip(np.round(top).astype(int), 2, NB); has = (T["cells"] + T["seen"]) > 0; b = np.arange(NB)[None]; inside = (b >= 1) & (b < last[:, None]); g = has & inside; any_ = g.any(1); cover = g.sum(1) / inside.sum(1); low = np.where(any_, g.argmax(1), top); high = np.where(any_, NB - g[:, ::-1].argmax(1), 0)
    gap, mid, run, last_ = np.zeros(n), np.zeros(n), np.zeros(n), np.full(n, -1)
    for q in range(1, NB):
        go = inside[:, q]; hit = go & has[:, q]; run = np.where(go & ~hit, run + 1, 0); gap = np.maximum(gap, run); mid = np.where(hit & (last_ >= 0), np.maximum(mid, q - last_ - 1), mid); last_ = np.where(hit, q, last_)
    # (mid: the longest run between two of the square's own cells, what is over the highest left out: a top higher than any cell is another fault)
    way = T["way"].copy(); o = way == OWN; way[o & (low >= KNOBS["hangs"])] = HANGS; way[o & (low < KNOBS["hangs"]) & (mid >= KNOBS["gap"])] = OVER; b1 = inside & (b < 13); through = (T["thr"] * b1).sum(1); ended = (T["end"] * b1).sum(1)
    return dict(top=top, some=any_, cover=cover, gap=gap, low=low, over=np.maximum(0, top - high), way=way, lift=np.zeros(n), through=through, ended=ended, plant=(T["plant"] * inside).sum(1), here=(T["cells"] * inside).sum(1) + (T["seen"] * inside).sum(1))


NUMBERS = ("top, ft", "of its height with no built cell, %", "longest run with no built cell, ft", "lowest built cell, ft up", "top over the highest built cell, ft", "made by no cells of its own, %", "top not from the walks' cells, %", "built cells in a square", "pictures", "walks", "of the lines that meet it, through, %", "walks that see through it", "of its cells, plant, %", "of its built cells, floor, %", "of its built cells, kept points, %", "ft outside the lidar's outline", "top less the lidar's roof beside it, ft", "in a shape of the lidar's moved out, %", "its columns laid over its own top, ft", "size, sq ft")
CELLED = NUMBERS[1:5]                                          # of a piece: over its squares that have a built cell under their top
JUDGED = ("top, ft", "top less the lidar's roof beside it, ft", "its columns laid over its own top, ft", "size, sq ft")      # a piece is called false for standing before clear sky and by what fits better 1 to 8 ft lower: a tall one sooner than a low one, whatever made it


def numbers(T, P):
    """What is known of each square, a row a number -> (NUMBERS, squares)"""
    n = np.maximum(1, T["cells"].sum(1)); share = lambda a, b: 100 * a / np.maximum(1, a + b)  # noqa: E731
    return np.stack([P["top"], 100 * (1 - P["cover"]), P["gap"], P["low"], P["over"], 100. * ~np.isin(P["way"], (OWN, OVER, HANGS, NAMED, FLAT, INSIDE)), 100. * (T["tops"] != 1), T["cells"].sum(1), T["pictures"], (T["walks"] > 0).sum(1), share(P["through"], P["ended"]), (T["thr_walks"] >= 3).sum(1), share(P["plant"], P["here"]), 100 * T["named_floor"] / n, 100 * T["kept"] / n, T["out"], P["top"] - T["roof"], 100 * T["moved"], P["lift"], np.ones(len(P["top"]))]).astype(float)


def one(nm, d, light, grid, evidence, judges, K, say):
    """One map -> what `tables` needs, and its pieces told"""
    import tune_evidence as TE
    import tune_gap as TG
    import tune_walls as TW
    G = TE.read_grid(grid); m = TG.read_light(light, G); m["ground"] = np.fromfile(os.path.join(light, "light-fused-ground.f32"), "<f4") if os.path.exists(os.path.join(light, "light-fused-ground.f32")) else G["ground"].ravel(); W, base = TW.read_walls(light, G); A = TW.apart(G, m, W, base, np.zeros((G["h"], G["w"]), int), {**TW.KNOBS, **K}); T = read_dump(d); P = profile(T); s, c, a = on_columns(T, G); deck = T["kind"][s] == 5
    live = np.where(deck, W[c, 3], W[c, 0]) > 0; s, c, a, deck = s[live], c[live], a[live], deck[live]; lay = np.zeros((2, len(W)))
    for i in (0, 1):
        lay[i] = np.minimum(1, np.bincount(c[deck == i], a[deck == i], len(W)))
    here = (W[:, 0] > 0) | (W[:, 3] > 0); off = float(np.mean((np.abs(lay[0] - W[:, 0]) > .06) | (np.abs(lay[1] - W[:, 3]) > .06), where=here)) if here.any() else 0.
    if off > .05:
        less, more = (float(np.mean(m, where=here)) for m in ((lay[0] < W[:, 0] - .06) | (lay[1] < W[:, 3] - .06), (lay[0] > W[:, 0] + .06) | (lay[1] > W[:, 3] + .06))); none = float(np.mean((lay.sum(0) == 0), where=here)); say(f"  {nm}: of the {int(here.sum()):,} columns {100 * less:.0f}% get less from these squares than the light has, {100 * more:.0f}% more, {100 * none:.0f}% nothing")
        raise SystemExit(f"{nm}: {100 * off:.0f}% of the wall columns are not what these squares make: the light was made from another map")
    # THE COLUMN TAKES THE TALLEST SQUARE THAT TOUCHES IT (fuse.js): which that is, and how far over each square's own top the column then stands
    laid_ = np.where(deck, W[c, 4], W[c, 1]) * FT; P["lift"] = np.bincount(s, a * np.maximum(0, laid_ - P["top"][s]), len(P["top"])) / np.maximum(1e-9, np.bincount(s, a, len(P["top"]))); X = numbers(T, P)
    # THE PIECES, found again in what each judge wrote
    of = A["of"][c]; keep = (of >= 0) & (deck == A["deck"][np.maximum(of, 0)]); s, c, a, of = s[keep], c[keep], a[keep], of[keep]; col = np.flatnonzero(A["of"] >= 0); n = A["n"]; many = np.maximum(1, np.bincount(A["of"][col], minlength=n)); E, N = (np.bincount(A["of"][col], v, n) / many for v in (G["east"][col % G["w"]], G["north"][col // G["w"]])); words = []
    for who, f in judges:
        each = json.load(open(f))["maps"].get(nm, {}).get("pieces", {}).get("each"); w = [None] * n
        if each is None:
            raise SystemExit(f"{nm} is not among the maps of the {who}' answer")
        for q in each:
            r = np.hypot(E - q["at"][0], N - q["at"][1]); r[A["deck"] != q["deck"]] = 9; i = int(r.argmin())
            if r[i] < .01:
                w[i] = q
        if len(each) != n or any(x is None for x in w):
            raise SystemExit(f"{nm}: the {who}' answer is of another map ({len(each)} pieces, {n} here)")
        words.append((who, w))
    told = lambda q: REST if q is None or q["few"] else FALSE if q["cause"] in BAD else RIGHT if q["shape"] == 0 or "closed" in q["says"] or q["cause"].startswith("the thing stands") else REST  # noqa: E731
    other = lambda x, q: bool(q and q.get("twin")) and sum(q["twin"]) >= 4 and (x == FALSE and q["twin"][0] > q["twin"][2] or x == RIGHT and q["twin"][2] > q["twin"][0])      # the twin says otherwise: such a piece is counted with the rest (half of the six the walks' photos called false on the second lot the twin has mostly built, and they are seven eighths of the area)  # noqa: E731
    raw = {who: np.array([told(q) for q in w], int) for who, w in words}; labs = {who: np.array([REST if other(x, q) else x for x, q in zip(raw[who], w)], int) for who, w in words}; lab = labs[words[0][0]] if words else np.full(n, REST); sq = a * .25 * FT * FT; size = np.bincount(of, sq, n); mean = lambda v: np.bincount(of, v[s] * sq, n) / np.maximum(1e-9, size); V = np.stack([mean(x) for x in X]); V[NUMBERS.index("size, sq ft")] = size  # noqa: E731
    cw = np.bincount(of, sq * P["some"][s], n); V = np.where(np.isin(np.arange(len(NUMBERS)), [NUMBERS.index(x) for x in CELLED])[:, None] & (cw > 0), np.stack([np.bincount(of, x[s] * sq * P["some"][s], n) for x in X]) / np.maximum(1e-9, cw), V)      # (what is asked of the cells is asked where there are some; squares with none have a number of their own)
    got = np.zeros((n, T["walks"].shape[1]), bool); np.logical_or.at(got, of, T["walks"][s] > 0); V[NUMBERS.index("walks")] = got.sum(1); w2 = np.zeros((n, T["thr_walks"].shape[1])); np.add.at(w2, of, T["thr_walks"][s]); V[NUMBERS.index("walks that see through it")] = (w2 >= 3).sum(1); by = lambda v, q: np.stack([np.bincount(of, sq * (v[s] == i), n) for i in range(q)], 1)  # noqa: E731
    most_ = np.zeros(len(W)); np.maximum.at(most_, c, T["top"][s].astype(float)); first = np.flatnonzero(T["top"][s] == most_[c]); tied = np.bincount(c[first], a[first], len(W)); cs = np.where(A["deck"][of[first]], W[c[first], 3], W[c[first], 0]) * .25 * FT * FT * a[first] / tied[c[first]]      # (as tall as each other: each by how much of the column it covers)
    high, htop = (np.stack([np.bincount(of[first], cs * (v[s[first]] == i), n) for i in range(q)], 1) for v, q in ((P["way"], len(WAYS)), (T["tops"], len(TOPS))))
    # THE TWIN'S OWN WORD: the metre cells the walls fill, by square and by whether the walks have a built cell there
    v = os.path.join(evidence or "-", "ev-verdict.u8"); twin, tsq = None, np.full(len(T["at"]), REST); tc = np.zeros((len(WAYS), 2, 3), int)
    if os.path.exists(v):
        nz = G["nz"]; V3 = np.fromfile(v, np.uint8).reshape(-1, nz); fold = np.fromfile(os.path.join(evidence, "ev-fold.u8"), np.uint8); u = np.flatnonzero(T["kind"][s] == 4); u = u[fold[c[u]] != 3]; o = np.lexsort((-a[u], c[u])); u = u[o]; one_ = u[np.r_[True, np.diff(c[u]) != 0]] if len(u) else u; tall = np.zeros(len(W)); np.maximum.at(tall, c[u], P["top"][s[u]]); has = (T["cells"] + T["seen"]) > 0; any_ = np.zeros((len(W), NB), bool); np.logical_or.at(any_, c[u], has[s[u]]); g = m["ground"]
        for l in range(nz):                                       # (a column's cell goes to the square that covers most of it)
            lo, hi = (G["z0"] + G["dz"] * l - g[c[one_]]) * FT, (G["z0"] + G["dz"] * (l + 1) - g[c[one_]]) * FT; mid = (lo + hi) / 2; k = np.flatnonzero((mid > 1) & (mid < tall[c[one_]])); f = one_[k]; w = V3[c[f], l]; cell = np.zeros(len(f), bool)
            for b in range(NB):
                cell |= any_[c[f], b] & (b < hi[k]) & (b + 1 > lo[k])
            for t, j in ((2, 0), (1, 1), (3, 2)):
                np.add.at(tc, (P["way"][s[f]], cell.astype(int), np.full(len(f), j)), w == t)
        most = np.full(len(T["at"]), -1); o = np.lexsort((a[u], s[u])); most[s[u][o]] = c[u][o]; k = np.flatnonzero(most >= 0); z = (G["z0"] + G["dz"] * (np.arange(nz) + .5) - g[most[k]][:, None]) * FT; inn = (z > 1) & (z < P["top"][k][:, None]); cnt = np.stack([((V3[most[k]] == t) & inn).sum(1) for t in (2, 1, 3)], 1); known = cnt.sum(1); tsq[k] = np.where((known >= 2) & (cnt[:, 2] >= .5 * known) & (cnt[:, 0] <= .25 * known), FALSE, np.where((known >= 2) & (cnt[:, 0] >= .5 * known) & (cnt[:, 2] <= .25 * known), RIGHT, REST)); twin = tc
    big = np.full(len(T["at"]), -1); o = np.lexsort((a, s)); big[s[o]] = of[o]; w0 = np.bincount(s, sq, len(big)); laid = np.zeros(n); np.maximum.at(laid, of, np.where(A["deck"][of], W[c, 4], W[c, 1]) * FT); O = dict(n=n, deck=A["deck"], label=lab, labels=labs, said=raw[words[0][0]] if words else lab, some=cw, V=V, ways=by(P["way"], len(WAYS)), tops=by(T["tops"], len(TOPS)), high=high, htop=htop, laid=laid, twin=twin, size=size, walks=T["walks"].shape[1], sq=dict(piece=big, area=w0, X=X, twin=tsq, way=P["way"], kind=T["kind"]))
    tell(nm, O, words, K, say); return O


def tell(nm, O, words, K, say):
    """1. PIECE BY PIECE: every one the first judge calls false, the largest that stand, and the false-looking decks"""
    V, lab, deck = O["V"], O["label"], O["deck"]; v = lambda i, k: V[NUMBERS.index(k), i]; pc = lambda x: f"{x:.0f}%"  # noqa: E731
    parts = lambda M, names: ", ".join(f"{names[j]} {pc(100 * M[j] / max(1e-9, M.sum()))}" for j in np.argsort(-M) if M[j] >= .05 * max(1e-9, M.sum()))  # noqa: E731
    say(f"  {nm}: {O['n']} pieces; by the {words[0][0] if words else 'nobody'}: {int((lab == FALSE).sum())} false, {int((lab == RIGHT).sum())} stand, {int((lab == REST).sum())} not told or only their laying at fault" + (f", or the twin says otherwise ({int(((O['said'] == FALSE) & (lab != FALSE)).sum())} called false and {int(((O['said'] == RIGHT) & (lab != RIGHT)).sum())} standing)" if (O["said"] != lab).any() else "") + "."); order = np.argsort(-O["size"])
    for title, pick, most in (("CALLED FALSE", lab == FALSE, K["tell"]), ("CALLED FALSE, AND THE TWIN HAS MORE OF IT BUILT THAN EMPTY (not in the tables below)", (O["said"] == FALSE) & (lab != FALSE), 4), ("STAND (the largest)", lab == RIGHT, K["stand"]), ("DECKS OVER 7 FT UP, not among those", (O["said"] != FALSE) & deck & (O["laid"] > 7), 4)):
        for r, i in enumerate([i for i in order if pick[i]][:int(most)]):
            if r == 0:
                say(f"    {title}:")
            said = "; ".join(f"by the {who}: {w[i]['cause'] if not w[i]['few'] else 'too few places'}{' (' + w[i]['says'] + ')' if not w[i]['few'] and w[i]['cause'] != w[i]['says'] else ''}" for who, w in words); t = next((w[i]["twin"] for _, w in words if w[i].get("twin")), None)
            say(f"    {r + 1}. {'deck' if deck[i] else 'solid'}, {O['size'][i]:.0f} sq ft, laid {O['laid'][i]:.0f} ft tall, its squares {v(i, 'top, ft'):.0f} on the average. {said}{f'; twin {t[0]} built, {t[1]} plant, {t[2]} empty' if t else ''}. MADE BY: {parts(O['ways'][i], WAYS)}. TOP FROM: {parts(O['tops'][i], TOPS)}. THE TALLEST SQUARE OF EACH COLUMN, which sets its height: {parts(O['high'][i], WAYS)}; its top from {parts(O['htop'][i], TOPS)}.")
            say(f"       Of its squares {pc(v(i, 'made by no cells of its own, %'))} made by no cells of their own, {pc(v(i, 'in a shape of the lidar' + chr(39) + 's moved out, %'))} in a shape of the lidar's moved out. " + ("No built cell of the walks' anywhere in it" if O["some"][i] <= 0 else f"Where there are cells, the lowest {v(i, 'lowest built cell, ft up'):.0f} ft up" if deck[i] else f"Where there are cells, in {pc(100 - v(i, 'of its height with no built cell, %'))} of the height, none for {v(i, 'longest run with no built cell, ft'):.0f} ft, the lowest {v(i, 'lowest built cell, ft up'):.0f} ft up, the top {v(i, 'top over the highest built cell, ft'):.0f} ft over the highest")
                + f"; {v(i, 'built cells in a square'):.0f} a square, {v(i, 'pictures'):.0f} pictures, {v(i, 'walks'):.0f} of {O['walks']} walks; floor {pc(v(i, 'of its built cells, floor, %'))}, kept points {pc(v(i, 'of its built cells, kept points, %'))}, plant among its cells {pc(v(i, 'of its cells, plant, %'))}; {pc(v(i, 'of the lines that meet it, through, %'))} of the lines go through ({v(i, 'walks that see through it'):.0f} walks); {v(i, 'ft outside the lidar' + chr(39) + 's outline'):.1f} ft outside the lidar's outline, {v(i, 'top less the lidar' + chr(39) + 's roof beside it, ft'):+.0f} ft against the lidar's roof there.")


def pairs(x, f, r, w=None):
    """Of 100 pairs of one of f and one of r, in how many the one of f has the more (a tie half)"""
    a, b = x[f], x[r]; b_ = np.sort(b); return 100 * float(np.mean((np.searchsorted(b_, a, "left") + np.searchsorted(b_, a, "right")) / 2 / len(b))) if len(a) and len(b) else np.nan


def dealt(L, k, lot, top, rng):
    """The words "false" and "right" dealt again among the pieces k, each lot's among its own, the taller the sooner "false" by as much as it is so among the real ones -> labels. A piece is called false for standing before clear sky, and a tall one does that sooner whatever made it: dealt without this, a number that only follows the height was TOLD in 28 to 60 of 60 made-up lots"""
    d = L.copy()
    for q in np.unique(lot[k]):
        i = k[lot[k] == q]; y = (L[i] == FALSE).astype(float); m = int(y.sum()); x = np.c_[np.ones(len(i)), (top[i] - top[i].mean()) / max(1e-6, top[i].std())]; b = np.zeros(2)
        for _ in range(12):                                       # (the odds of "false" by height, held back a little so that few pieces do not run away)
            u = 1 / (1 + np.exp(-x @ b)); b += np.linalg.solve((x * (u * (1 - u))[:, None]).T @ x + np.diag([.01, .3]), x.T @ (y - u) - np.array([.01, .3]) * b)
        o = np.argsort(-(x @ b + rng.gumbel(size=len(i)))); d[i] = RIGHT; d[i[o[:m]]] = FALSE
    return d


def tables(M, K, say, brief=False):
    """2, 3 and 4, over one map or more [(name, what `one` gave)] -> dict. brief: only what set the height, and the sum of it"""
    O = {}; solid = [(~np.asarray(o["deck"])) for _, o in M]; L = np.concatenate([np.where(d, np.asarray(o["label"]), REST) for (_, o), d in zip(M, solid)]); lot = np.concatenate([np.full(o["n"], i) for i, (_, o) in enumerate(M)]); V = np.concatenate([np.asarray(o["V"], float) for _, o in M], 1); keep = np.concatenate(solid); near, loud, say = K["near"], say, (lambda x: None) if brief else say
    far = (L == RIGHT) & (V[NUMBERS.index("ft outside the lidar's outline")] > K["near"]); off = int(far.sum()) if ((L == RIGHT) & ~far).sum() >= 3 else 0      # (all that was called false stands by the lidar's edge: beside a wall far off, whatever goes with being near a house would look like the cause)
    F = np.where(far, FAR, L) if K["far"] else None; O.update(far={}) if K["far"] else None      # (of the tables alone; what tells false from right is asked as before)
    if off:
        L = np.where(far, REST, L)
    nf, nr = int((L == FALSE).sum()), int((L == RIGHT).sum()); names = " and ".join(nm for nm, _ in M); tw = [np.asarray(o["twin"]) for _, o in M if o["twin"] is not None]; twin = sum(tw) if tw else None
    say(f"  {names}: THE SOLID PIECES BY HOW THEY WERE MADE, sq ft in the {nf} called false / in the {nr} that stand / in the rest{f' ({off} that stand over {near:.0f} ft outside the lidar{chr(39)}s outline among them)' if off else ''}" + (f"; AND IN COLUMNS OF THEIR OWN, false / standing near / the {int(far.sum())} standing over {near:.0f} ft outside the lidar's outline / the rest" if F is not None else "") + ("; the twin's cells in them, built / plant / empty" if twin is not None else "") + ":")
    for title, key, words in (("way", "ways", WAYS), ("top", "tops", TOPS), ("high", "high", WAYS), ("high top", "htop", TOPS)):
        B = np.concatenate([np.asarray(o[key], float) for _, o in M]); B = B * keep[:, None]; O[title] = {}
        if title != "way":
            say({"top": "    by where their tops came from:", "high": "    AND ONLY THE TALLEST SQUARE OF EACH COLUMN, which sets the height the map lays: by how it was made", "high top": "    and where that top came from:"}[title] + ("," if title == "high" else ""))
        for j in np.argsort(-B[L == FALSE].sum(0), kind="stable"):
            t = [float(B[L == k, j].sum()) for k in (FALSE, RIGHT, REST)]; q = [int(((B[:, j] >= .5 * B.sum(1)) & (B[:, j] > 0) & (L == k)).sum()) for k in (FALSE, RIGHT)]; O[title][words[j]] = t + q; f4 = [float(B[F == k, j].sum()) for k in (FALSE, RIGHT, FAR, REST)] if F is not None else None
            if f4:
                O["far"].setdefault(title, {})[words[j]] = f4
            if sum(t) >= .5:
                say(f"      {words[j]}: {t[0]:.0f} / {t[1]:.0f} / {t[2]:.0f} sq ft ({q[0]} false pieces and {q[1]} that stand are half or more this)" + (f"; {' / '.join(f'{x:.0f}' for x in f4)}" if f4 else "") + (f"; twin {' / '.join(str(int(x)) for x in twin[j].sum(0))}" if title == "way" and twin is not None else "") + ".")
    if twin is not None:
        t = twin.sum(0); O["cells"] = t.tolist(); p = lambda r: f"{100 * r[2] / max(1, r.sum()):.0f}% empty ({r[0]:,} built, {r[1]:,} plant, {r[2]:,} empty)"; g = twin[:, 0]  # noqa: E731
        say(f"    THE METRE CELLS THESE WALLS FILL, by the twin: where the walks have a built cell in them {p(t[1])}; where they have none {p(t[0])}: " + "; ".join(f"{WAYS[j]} {p(g[j])}" for j in np.argsort(-g.sum(1)) if g[j].sum() >= 5) + ". (Cells of one piece are not independent.)")
    # 4: which number tells
    f, r = np.flatnonzero(L == FALSE), np.flatnonzero(L == RIGHT); rng = np.random.default_rng(0); SQ = [dict(o["sq"], off=sum(q["n"] for _, q in M[:i])) for i, (_, o) in enumerate(M)]; X = np.concatenate([np.asarray(q["X"], float) for q in SQ], 1); pc_ = np.concatenate([np.where(np.asarray(q["piece"]) >= 0, np.asarray(q["piece"]) + q["off"], -1) for q in SQ]); solid_ = np.concatenate([np.asarray(q["kind"]) == 4 for q in SQ]) & (pc_ >= 0); T_ = np.concatenate([np.asarray(q["twin"]) for q in SQ]); T_ = np.where(solid_, T_, REST); P_ = np.where(solid_, L[np.maximum(pc_, 0)], REST); X = X.copy(); X[-1] = V[-1][np.maximum(pc_, 0)]; O["numbers"] = {}
    if nf < 3 or nr < 3:
        say(f"    WHICH NUMBER TELLS FALSE FROM RIGHT: {nf} false and {nr} that stand: too few pieces to ask."); bar = None
    else:
        k = np.r_[f, r]; by_chance = []
        for _ in range(int(K["draws"])):
            d = dealt(L, k, lot, V[0], rng); by_chance.append([pairs(x, d == FALSE, d == RIGHT) for x in V])
        by_chance = np.array(by_chance); mid, sd = by_chance.mean(0), np.maximum(1., by_chance.std(0)); bar = float(np.quantile((np.abs(by_chance - mid) / sd).max(1), .95)); say(f"    WHICH NUMBER TELLS FALSE FROM RIGHT, {nf} false and {nr} that stand: in 100 pairs the false one has more in so many; in brackets what chance and the height alone give, a tall piece being called false sooner whatever made it (one of the {len(NUMBERS)} numbers falls outside its brackets in 1 dealing of 20)" + (f"; and by the twin's word, {int((T_ == FALSE).sum())} squares empty and {int((T_ == RIGHT).sum())} built" if twin is not None else "") + ":")
    O.update(bar=bar, false=nf, right=nr)

    def spread(x, lab):
        u = np.unique(pc_[(lab != REST) & (pc_ >= 0)]); g = []
        if len(u) < 4 or not (lab == FALSE).any() or not (lab == RIGHT).any():
            return None
        rows = [np.flatnonzero((pc_ == i) & (lab != REST)) for i in u]
        for _ in range(200):
            k = np.concatenate([rows[i] for i in rng.integers(0, len(u), len(u))]); q = pairs(x[k], lab[k] == FALSE, lab[k] == RIGHT); g += [q] if np.isfinite(q) else []
        return (float(np.quantile(g, .05)), float(np.quantile(g, .95))) if len(g) > 50 else None
    for i in sorted(range(len(NUMBERS)), key=lambda i: -abs(pairs(V[i], f, r) - 50) if nf and nr else i):
        p = pairs(V[i], f, r); s = pairs(X[i], P_ == FALSE, P_ == RIGHT); w = pairs(X[i], T_ == FALSE, T_ == RIGHT); bs, bw = spread(X[i], P_), spread(X[i], T_); per = [pairs(V[i], np.flatnonzero((L == FALSE) & (lot == q)), np.flatnonzero((L == RIGHT) & (lot == q))) for q in range(len(M))]; ok = bar is not None and abs(p - mid[i]) > bar * sd[i]; ch = [float(np.clip(mid[i] + x * bar * sd[i], 0, 100)) for x in (-1, 1)] if bar is not None else None; O["numbers"][NUMBERS[i]] = dict(pieces=p, squares=s, twin=w, bounds=[bs, bw], maps=per, chance=ch, told=bool(ok), judged=NUMBERS[i] in JUDGED)
        if np.isfinite(p) or np.isfinite(w):
            md = lambda k: f"{np.median(V[i][k]):.1f}" if len(k) else "-"; b_ = lambda b: f" ({b[0]:.0f} to {b[1]:.0f})" if b else ""  # noqa: E731
            say(f"      {NUMBERS[i]}: false {md(f)}, standing {md(r)} in the middle; {p:.0f}{f' [{ch[0]:.0f} to {ch[1]:.0f}]' if ch else ''} by pieces{' (' + ', '.join(f'{x:.0f}' for x in per) + ' a lot)' if len(M) > 1 else ''}{(', TOLD, but it is part of how a piece comes to be called false' if NUMBERS[i] in JUDGED else ', TOLD') if ok else ''}; {s:.0f}{b_(bs)} by their squares" + (f"; {w:.0f}{b_(bw)} by the twin's" if np.isfinite(w) else "") + ".")
    a = O["way"]; own = [a[WAYS[j]] for j in (OVER, HANGS)]; tot = max(1e-9, sum(x[0] for x in a.values())); high = sum(x[0] for x in own); O["guess"] = high / tot; top = max(a, key=lambda x: a[x][0]); O["most"] = top; b = O["high"]; tb = max(1e-9, sum(x[0] for x in b.values())); hb = sum(b[WAYS[j]][0] for j in (OVER, HANGS)) / tb; cb = b[WAYS[CEIL]][0] / tb; O["ceiling high"] = cb; topb = max(b, key=lambda x: b[x][0]); O["guess high"], O["most high"] = hb, topb
    if nf:
        loud(f"    SO{' (' + brief + ')' if brief else ''}: of the {tot:.0f} sq ft in false pieces, {100 * high / tot:.0f}% is something high over a low thing or over nothing, by the walks' own cells (6.60's guess); the most, {100 * a[top][0] / tot:.0f}%, is: {top.upper()}. Of the squares that set their height {100 * hb:.0f}%, a roof's underside seen from below {100 * cb:.0f}% more, and the most, {100 * b[topb][0] / tb:.0f}%, is: {topb.upper()}.")
    return O


def read(out, grid, evidence, maps, judges, K=None, say=print):
    K = {**KNOBS, **(K or {})}; M = []; say("WHY THE WALKS' SOLIDS AND DECKS ARE THERE (tune_tops.py)")
    for nm, d, light in maps:
        M.append((nm, one(nm, d, light, grid, evidence, judges, K, say))); tables(M[-1:], K, say)
        for who, _ in judges[1:]:                                 # (a second judge: only whether the sum of it comes out the same)
            l = M[-1][1]["labels"][who]; g = ~np.asarray(M[-1][1]["deck"]); tables([(nm, {**M[-1][1], "label": l})], K, say, brief=f"by the {who}, {int((l[g] == FALSE).sum())} solid pieces false and {int((l[g] == RIGHT).sum())} standing")
    json.dump(dict(v=1, maps=dict(M)), open(out, "w"), default=lambda x: (np.round(x, 3) if x.dtype.kind == "f" else x).tolist()); return dict(M)


def pool(files, K=None, say=print):
    M = [(nm, o) for f in files for nm, o in json.load(open(f))["maps"].items()]; say("THE LOTS TOGETHER (tune_tops.py)"); return tables(M, {**KNOBS, **(K or {})}, say)


# ---------------------------------------------------------------- a made-up house front with a known truth, read by surfaces.py itself

HOUSE = (-30., 32., 10., 16.)                                  # e, e, n, n: the lidar's outline; the walls stand 2 ft in, the roof 18 to 20 ft up
EAVE = (2.9, 3.5)                                              # m up
#        what: (its true boxes (e, e, n, n, from, to, kind), which walks see it, the stretch it is asked on, how far in). (A wall of the walks' own is kept from 16 squares on, so those are 18 ft long.)
PLOT = dict(right=([(-29, -23.5, 8.4, 10, 0, 3., 8)], None, (-29, -23.5), 8.5), low=([(-21, -18, 9.3, 9.6, 0, .9, 8), (-21, -18, 9.2, 10, *EAVE, 8)], None, (-21, -18), 10), eave=([(-16, -13, 9.2, 10, *EAVE, 8)], None, (-16, -13), 10), hedge=([(-11, -8, 9.2, 9.9, 0, 1.5, 2), (-11, -8, 9.2, 10, *EAVE, 8)], None, (-11, -8), 10),
            out=([(-5, .5, 8.9, 9.2, 0, 3.5, 8)], 1, (-5, .5), 10), plane=([(3, 8.5, 8.8, 9.1, 0, 3., 8)], None, (10.5, 15), 10), fill=([(17, 22.5, 8.6, 8.9, 0, 1.2, 8)], None, (17.5, 22), (9, 9.9)), tall=([(25, 30.5, 8.4, 10, 0, 4.6, 8)], None, (25, 30.5), 8.5))
STANDS_ = ("right", "tall")


def _walk(d, q, seed, nx=54, ny=96):
    """One walk along the house front, as the app and the labeller leave it: ground points, pictures of depth with their labels, one wall plane 16 ft tall that runs 10 ft past the wall it was seen on"""
    os.makedirs(d); g = np.random.default_rng(seed); B = [(HOUSE[0] + .6, HOUSE[1] - .6, HOUSE[2] + .6, HOUSE[3], 0, 5.5, 8), (*HOUSE, 5.5, 6., 8)] + [b for bs, who, *_ in PLOT.values() if who in (None, q) for b in bs]; lo = np.array([[b[0], b[4], -b[3]] for b in B]); hi = np.array([[b[1], b[5], -b[2]] for b in B]); kinds = np.array([b[6] for b in B] + [1])
    x, n = (v.ravel() for v in np.meshgrid(np.arange(-33, 35, .1) + .05, np.arange(1, 10, .1) + .05)); free = ~np.any([(x > b[0]) & (x < b[1]) & (n > b[2]) & (n < b[3]) for b in B if b[4] == 0], 0) & ~((x > 17) & (x < 22.5) & (n > 8.6)); x, n = x[free], n[free]; r = np.zeros((len(x), 6), "<f4"); r[:, 0] = np.arange(len(x)) * .01; r[:, 2], r[:, 4] = x, -n; r.tofile(f"{d}/cloud-0.bin"); l = np.zeros((len(x), 4), np.uint8); l[:, 0] = 7; l.tofile(f"{d}/labels-0.bin")
    t = 1 / math.tan(math.radians(33)); P = np.array([[t / (nx / ny), 0, 0, 0], [0, t, 0, 0], [0, 0, -50.1 / 49.9, -10 / 49.9], [0, 0, -1, 0]]); Pi = np.linalg.inv(P); u, v = np.meshgrid(2 * (np.arange(nx) + .5) / nx - 1, 1 - 2 * (np.arange(ny) + .5) / ny); near, far = (np.stack([u.ravel(), v.ravel(), np.full(u.size, z), np.ones(u.size)], 1) @ Pi.T for z in (-1., 1.)); dc = far[:, :3] / far[:, 3:] - near[:, :3] / near[:, 3:]; keys, track, i = [], [], 0; hdr = np.array([nx & 255, nx >> 8, ny & 255, ny >> 8], np.uint8)
    for e in np.arange(-31, 33, .8) + g.uniform(-.2, .2):
        for pitch in (-8, 22):
            eye = np.array([e, 1.5 + g.normal(0, .05), -(5.4 + g.uniform(-.3, .3))]); a, y = math.radians(pitch), math.radians(g.uniform(-14, 14)); f = np.array([math.sin(y) * math.cos(a), math.sin(a), -math.cos(y) * math.cos(a)]); s = np.cross(f, [0, 1, 0]); s /= np.linalg.norm(s); C = np.eye(4); C[:3, 0], C[:3, 1], C[:3, 2], C[:3, 3] = s, np.cross(s, f), -f, eye; D = dc @ C[:3, :3].T; D /= np.linalg.norm(D, axis=1, keepdims=True)
            with np.errstate(divide="ignore", invalid="ignore"):
                a_, b_ = (lo[None] - eye) / D[:, None], (hi[None] - eye) / D[:, None]; t0, t1 = np.nanmax(np.minimum(a_, b_), 2), np.nanmin(np.maximum(a_, b_), 2); T = np.where((t1 >= t0) & (t0 > 0), t0, np.inf); T = np.c_[T, np.where(D[:, 1] < 0, -eye[1] / D[:, 1], np.inf)]
            j = T.argmin(1); R = T[np.arange(len(T)), j]; ok = np.isfinite(R) & (R < 12); K = np.where(ok, kinds[j], 0); R = np.where(ok, R * (1 + g.normal(0, .006, len(R))), 0); nm = f"key-{i:04d}"; keys.append(dict(name=nm + ".jpg", t=1. + i, view=C.T.ravel().tolist(), proj=P.T.ravel().tolist())); track.append([1. + i, 0, *eye, 0, 0, 0, 0, 0]); i += 1
            np.concatenate([[nx, ny], np.round(R * 1000), np.where(ok, 255, 0)]).astype("<u2").tofile(f"{d}/{nm}.rdepth"); np.concatenate([hdr, np.select([K == 1, K == 8, K == 2], [6, 2, 3], 0).astype(np.uint8), np.full(nx * ny, 255, np.uint8)]).tofile(f"{d}/{nm}.sem"); np.concatenate([hdr, K.astype(np.uint8)]).tofile(f"{d}/{nm}.ade")
    json.dump(keys, open(f"{d}/keys-0.json", "w")); np.array(track, "<f4").tofile(f"{d}/track-0.bin"); json.dump(dict(ok=True, T=dict(theta=0, tx=0, ty=0, s=1), n=3, worstM=.1), open(f"{d}/fit.json", "w")); json.dump(dict(v=1, planes=[[1, 2, 0, [3, 0, -8.8, 16, 0, -8.8, 16, 4.9, -8.8, 3, 4.9, -8.8]]]), open(f"{d}/planes.json", "w"))


def _lidar(path):
    i0, j0, w, h = -115, 0, 236, 60; e, n = (i0 + np.arange(w) + .5) * FOOT, (j0 + np.arange(h) + .5) * FOOT; k = ((e > HOUSE[0]) & (e < HOUSE[1]))[None] & ((n > HOUSE[2]) & (n < HOUSE[3]))[:, None]; enc = lambda a: base64.b64encode(zlib.compress(a.astype(np.uint8).tobytes(), 9)).decode(); json.dump(dict(v=1, cellM=FOOT, i0=i0, j0=j0, w=w, h=h, enc="zlib+base64", kinds=enc(k * 1), tops=enc(k * 60)), open(path, "w"))  # noqa: E731


def _made(d, study, name, walks=2):
    """surfaces.py on the walks, as the bench calls it -> the folder of what it wrote"""
    import subprocess
    out = f"{d}/{name}"; os.makedirs(out); p = subprocess.run([sys.executable, f"{HERE}/surfaces.py", *[f"{d}/m1-{q}" for q in range(walks)], "--reach", "12", "--ade", "--deck-label", "--lidar", f"{d}/l.json", "--keep", f"{out}/surfaces-map.json", "--cloud", f"{out}/mapcloud.bin"], capture_output=True, text=True, env={**os.environ, "SURF_STUDY": study, "OPENBLAS_NUM_THREADS": "1"}); assert p.returncode == 0 and os.path.exists(f"{out}/structures.json"), (p.stdout + p.stderr)[-1500:]; return out


def _same(a, b):
    """The files of two makings alike, byte for byte; of the 3D file all but the minute it was made"""
    import gzip
    import re
    out = []
    for f in sorted(set(os.listdir(a)) | set(os.listdir(b))):
        if f == "square-tops.npz":
            continue
        x, y = (open(f"{q}/{f}", "rb").read() if os.path.exists(f"{q}/{f}") else b"" for q in (a, b))
        if f == "mapcloud.bin":
            x, y = (re.sub(rb'"at": "[^"]*"', b"", gzip.decompress(v)) for v in (x, y))
        out.append((f, x == y and len(x) > 0))
    return out


def _light(d, made):
    """The lot's grid, the walls as fuse.js and tune-walls.mjs lay them (here by 20 x 20 samples a column, not by on_columns), what a perfect twin would say, and a judge that knows the truth"""
    import tune_walls as TW
    T = json.load(open(f"{made}/structures.json")); un = lambda k: np.frombuffer(zlib.decompress(base64.b64decode(T[k])), np.uint8).reshape(T["h"], T["w"]); Kd, Tp = un("kinds"), un("tops") * .1; w, h, nz = 140, 40, 9; east, north = -34 + (np.arange(w) + .5) * .5, 20 - (np.arange(h) + .5) * .5; G = dict(w=w, h=h, nz=nz, z0=99.4, dz=1., east=east, north=north, ground=np.full((h, w), 100.)); o = (np.arange(20) + .5) / 40 - .25  # noqa: E731
    E, N = np.meshgrid(east, north); e, n = E.ravel()[:, None, None] + o[None, None], N.ravel()[:, None, None] + o[None, :, None]; c, r = np.floor(np.broadcast_to(e, (w * h, 20, 20)) / FOOT).astype(int) - T["i0"], np.floor(np.broadcast_to(n, (w * h, 20, 20)) / FOOT).astype(int) - T["j0"]; ok = (c >= 0) & (r >= 0) & (c < T["w"]) & (r < T["h"]); k, t = (np.where(ok, a[np.where(ok, r, 0), np.where(ok, c, 0)], 0).reshape(w * h, -1) for a in (Kd, Tp)); W = np.zeros((w * h, 8)); hard = ((np.floor(E) >= HOUSE[0]) & (np.floor(E) < HOUSE[1]) & (np.floor(N) >= HOUSE[2]) & (np.floor(N) < HOUSE[3])).ravel()
    for j, q in ((0, 4), (3, 5)):
        m = (k == q) & (t > 0); W[:, j] = m.mean(1); W[:, j + 1] = np.where(m, t, 0).max(1); W[:, j + 2] = [np.median(a[b]) if b.any() else 0 for a, b in zip(t, m)]
    W[hard] = 0; g = np.full(w * h, 100.); base = np.zeros((w * h, nz), np.float32); a, b = TW.as_live(W, g, G); bare = np.minimum(TW.HARD, a * TW.HARD + b).astype("<f4"); ld, gd, ed = f"{d}/light", f"{d}/grid", f"{d}/evidence"; [os.makedirs(x, exist_ok=True) for x in (ld, gd, ed)]
    json.dump(dict(w=w, h=h, nz=nz, z0=99.4, dz=1.), open(f"{gd}/grid.json", "w")); east.astype("<f4").tofile(f"{gd}/grid-east.f32"); north.astype("<f4").tofile(f"{gd}/grid-north.f32"); g.astype("<f4").tofile(f"{gd}/grid-ground.f32"); json.dump(dict(w=w, h=h, nz=nz, z0=99.4, dz=1.), open(f"{ld}/light.json", "w")); [bare.tofile(f"{ld}/light-{x}-bare.f32") for x in ("fused", "lidar")]; [(bare > 0).astype(np.uint8).tofile(f"{ld}/light-{x}-kind.u8") for x in ("fused", "lidar")]; np.zeros(w * h, np.uint8).tofile(f"{ld}/light-leafs.u8"); g.astype("<f4").tofile(f"{ld}/light-fused-ground.f32"); W.astype("<f4").tofile(f"{ld}/light-walls.f32"); base.tofile(f"{ld}/light-walls-base.f32")
    true = np.zeros((w * h, nz)); z = 99.4 + np.arange(nz) - 100; pl = true.copy()
    for bs, who, *_ in PLOT.values():                               # (what one walk alone has 3 ft out is not there)
        for q in bs if who is None else []:
            s = (np.clip(np.minimum(E + .25, q[1]) - np.maximum(E - .25, q[0]), 0, None) * np.clip(np.minimum(N + .25, q[3]) - np.maximum(N - .25, q[2]), 0, None) / .25).ravel()[:, None] * np.clip(np.minimum(z + 1, q[5]) - np.maximum(z, q[4]), 0, None); (pl if q[6] == 2 else true).__iadd__(s)
    V = np.where(true > .1, 2, np.where(pl > .1, 1, 3)).astype(np.uint8); V[hard] = 0; V.tofile(f"{ed}/ev-verdict.u8"); np.zeros(w * h, np.uint8).tofile(f"{ed}/ev-fold.u8"); A = TW.apart(G, dict(bare=bare.ravel(), kind=(bare > 0).astype(np.uint8).ravel(), ground=g), W, base.ravel(), np.zeros((h, w), int), TW.KNOBS); each = []
    for i in range(A["n"]):
        f = np.flatnonzero(A["of"] == i); v = V[f][a[f] > 0]; right = (v == 2).mean() >= .5 if len(v) else True; each.append(dict(at=[float(east[f % w].mean()), float(north[f // w].mean())], sqft=1., deck=bool(A["deck"][i]), few=False, shape=0 if right else 9, cause="the thing stands: a pale wall or a window read as sky, or a fault not tried" if right else "too tall" if (v != 3).any() else "not there", says="as it is" if right else "4 ft lower", twin=[int((v == x).sum()) for x in (2, 1, 3)]))
    json.dump(dict(maps=dict(lot=dict(pieces=dict(each=each)))), open(f"{d}/judge.json", "w")); return gd, ed, ld, f"{d}/judge.json"


def _asked(T, P, what):
    """The mean of the solid squares of one made-up thing, outside the lidar's outline -> dict: the way most are made, and the numbers"""
    (a, b), y = PLOT[what][2:]; lo, hi = y if isinstance(y, tuple) else (7.5, y); W = T["grid"][2]; e, n = (T["grid"][0] + T["at"] % W + .5) * FOOT, (T["grid"][1] + T["at"] // W + .5) * FOOT; k = (e > a) & (e < b) & (n > lo) & (n < hi) & (T["lk"] == 0) & (T["kind"] == 4); X = numbers(T, P)[:, k]; assert k.sum() >= 3, (what, "no squares"); c = np.bincount(P["way"][k], minlength=len(WAYS)); s = np.bincount(T["tops"][k], minlength=len(TOPS)); return dict(n=int(k.sum()), way=int(c.argmax()), share=float(c.max() / k.sum()), src=int(s.argmax()), **{x: float(X[i].mean()) for i, x in enumerate(NUMBERS)})


def selftest(say=print):
    import shutil
    import tempfile
    import time
    t0 = time.time(); d = tempfile.mkdtemp(prefix="tune-tops-"); lines = []; clock = lambda: f"[{time.time() - t0:3.0f} s]"  # noqa: E731
    try:
        for q in (0, 1):
            _walk(f"{d}/m1-{q}", q, 11 + q)
        _lidar(f"{d}/l.json"); a, b = _made(d, "default", "plain"), _made(d, "default tops", "asked"); same = _same(a, b); assert len(same) >= 4 and all(x for _, x in same) and not os.path.exists(f"{a}/square-tops.npz"), same; say(f"{clock()} surfaces.py with the word and without: {', '.join(f for f, _ in same)} the same, byte for byte")
        T = read_dump(b); P = profile(T); want = dict(right=(OWN, 1), tall=(OWN, 1), low=(OVER, 1), eave=(HANGS, 1), hedge=(HANGS, 1), out=(OWN, 1), plane=(PLANE, 3), fill=(FILL, 5)); G = {x: _asked(T, P, x) for x in PLOT}

        def right(G):
            """-> the things not told as they are"""
            bad = [x for x, (w, s) in want.items() if G[x]["way"] != w or G[x]["share"] < .6 or (G[x]["src"] != s)]; g = lambda x, k: G[x][k]; gap, thr, wk, wt, pl = "longest run with no built cell, ft", "of the lines that meet it, through, %", "walks", "walks that see through it", "of its cells, plant, %"  # noqa: E731
            bad += [x for x in STANDS_ if g(x, gap) > 2.5 or g(x, thr) > 35 or g(x, wk) < 1.5]; bad += [x for x in ("low", "eave", "hedge") if g(x, gap) < 4]; bad += ["out"] if g("out", wk) > 1.2 or g("out", wt) < .7 or g("out", gap) > 3 else []; bad += ["hedge"] if g("hedge", pl) < 10 or g("eave", pl) > 5 or g("low", pl) > 5 else []; bad += ["eave"] if g("eave", thr) < 50 else []; return sorted(set(bad))
        for x, o in G.items():
            say(f"{clock()} {x}: {o['n']} squares, {WAYS[o['way']]} {100 * o['share']:.0f}%, top from {TOPS[o['src']]}, {o['top, ft']:.0f} ft; no cell in {o['of its height with no built cell, %']:.0f}% of it, for {o['longest run with no built cell, ft']:.0f} ft; walks {o['walks']:.1f}, pictures {o['pictures']:.0f}; lines through {o['of the lines that meet it, through, %']:.0f}% by {o['walks that see through it']:.1f} walks; plant {o['of its cells, plant, %']:.0f}%")
        assert not right(G), ("told otherwise than they were made", right(G), {x: G[x] for x in right(G)}); spill = (T["way"] == LIDAR) & (T["kind"] == 4); assert spill.any() and (T["tops"][spill] == 2).all(), "the lidar's own squares"
        few = T["cells"].sum(1) < 3; assert (T["way"] == FILLON).sum() > 10 and few[T["way"] == FILL].all() and not few[T["way"] == FILLON].any() and (T["way"] > 0).all(), "filled squares with the walks' cells in them, and without"

        # ---- a porch: two walks' ceilings over open air, a low wall under it and its beam's cells on the same squares. Those are handed on as solid for the ceiling alone, and are to be told so
        try:
            was, space_ = PLOT, globals(); os.makedirs(f"{d}/p"); space_["PLOT"] = dict(porch=([(4, 12, 9.2, 10, 0, 3.4, 8), (5, 7, 8.2, 8.5, 0, 1.2, 8), (4, 12, 7.8, 10, 2.6, 2.9, 10), (4, 12, 7.8, 8., 2.9, 3.5, 8)], None, (4, 12), 9.1))
            for q in (0, 1):
                _walk(f"{d}/p/m1-{q}", q, 11 + q); json.dump(dict(v=1, planes=[[1, 1, 0, [4, 2.6, -7.8, 12, 2.6, -7.8, 12, 2.6, -10, 4, 2.6, -10]]]), open(f"{d}/p/m1-{q}/planes.json", "w"))
            _lidar(f"{d}/p/l.json"); t = read_dump(_made(f"{d}/p", "default tops", "asked")); o = _asked(t, profile(t), "porch"); assert o["way"] == CEIL and o["share"] > .6 and o["built cells in a square"] >= 3, o; say(f"{clock()} a porch's roof over open air: {o['n']} squares, {WAYS[o['way']]} {100 * o['share']:.0f}%, though they hold the walks' cells")
        finally:
            space_["PLOT"] = was

        # ---- faults put in on purpose: each must be seen
        caught = []; space = globals(); keep = profile; up = T["at"] + int(T["grid"][2]); j = np.minimum(np.searchsorted(T["at"], up), len(up) - 1); off = {k: T[k][j] * (T["at"][j] == up)[:, None] for k in ("cells", "seen")}
        for nm, put in (("every height full of cells", lambda: T.update(cells=np.ones_like(T["cells"]))), ("the cells a square off", lambda: T.update(off)), ("the lines through left out", lambda: T.update(thr=0 * T["thr"], thr_walks=0 * T["thr_walks"])), ("the ways as they were handed over, no profile asked", lambda: space.update(profile=lambda T: dict(keep(T), way=T["way"])))):
            was = dict(T); put(); bad = right({x: _asked(T, profile(T), x) for x in PLOT}); T.clear(); T.update(was); space.update(profile=keep); caught.append(bool(bad)); say(f"{clock()} {nm}: {'caught' if bad else 'NOT CAUGHT'}")
        assert all(caught), "a fault put in on purpose goes unseen"

        # ---- from files to files, beside a judge that knows the truth
        gd, ed, ld, jd = _light(d, b); o = main(["read", f"{d}/o.json", gd, ed, "--map", "lot", b, ld, "--judge", f"photos={jd}"], lines.append)["lot"]; lab = o["label"]; assert (lab == FALSE).sum() >= 3 and (lab == RIGHT).sum() >= 2, lab; t = o["twin"]; has, none = t[:, 1].sum(0), t[:, 0].sum(0); assert has[0] / has.sum() > none[0] / none.sum() + .1 and t[PLANE].sum() == t[PLANE, 0, 2] > 20 and t[OWN, :, 0].sum() > 60 and max(o["high"][lab == FALSE][:, x].sum() for x in (PLANE, HANGS, OVER, FILL)) > 10, ("the twin's cells, with a walk's cell and without", has, none); say(f"{clock()} beside a judge: {(lab == FALSE).sum()} false, {(lab == RIGHT).sum()} stand; the twin's cells where the walks have one: {has[0]} built, {has[2]} empty; where they have none: {none[0]} built, {none[2]} empty")
        main(["pool", f"{d}/o.json", f"{d}/o.json"], lines.append); assert max(map(len, lines)) < 890 and not any(w in x.lower().replace(",", " ").replace(".", " ").split() for x in lines for w in ("north", "east", "west", "south", "nan", "inf")), ("a line too long for the log, or one that names a direction", max(lines, key=len)); W = np.fromfile(f"{ld}/light-walls.f32", "<f4"); np.roll(W, 8).tofile(f"{ld}/light-walls.f32")
        try:
            main(["read", f"{d}/o2.json", gd, ed, "--map", "lot", b, ld, "--judge", f"photos={jd}"], lambda s: None); stopped = False
        except SystemExit as e:
            stopped = "made from another map" in str(e)
        assert stopped, "a light made from another map went by"; say(f"{clock()} a light made from another map: stopped")

        # ---- the last table's own false alarms: words dealt at random tell nothing, a number that does tell is told
        g = np.random.default_rng(1); alarms, found, tall = 0, 0, 0; out, run = NUMBERS.index("ft outside the lidar's outline"), NUMBERS.index("longest run with no built cell, ft")
        for r in range(60):                                       # (a piece is called false the sooner the taller, and the longest run follows the height alone; the lowest cell tells in every other lot; 15 of those that stand are far off)
            n = 45; V = g.normal(size=(len(NUMBERS), n)); h = g.uniform(4, 22, n); o = np.argsort(-(h / 5 + g.gumbel(size=n))); L = np.full(n, RIGHT); L[o[:7]] = FALSE; V[0] = h; V[run] = np.maximum(0, h - 13) + g.gamma(1, 1.5, n); V[3, L == FALSE] += 2.5 * (r % 2); V[out] = 1; V[out, o[-15:]] = 30; V[3, o[-15:]] -= 9
            q = dict(n=n, deck=np.zeros(n, bool), label=L, V=V, ways=np.eye(len(WAYS))[g.integers(1, 9, n)], tops=np.eye(len(TOPS))[g.integers(1, 5, n)], high=np.eye(len(WAYS))[g.integers(1, 9, n)], htop=np.eye(len(TOPS))[g.integers(1, 5, n)], twin=None, sq=dict(piece=np.arange(n), X=V, twin=np.full(n, REST), kind=np.full(n, 4))); o = tables([("made", q)], dict(KNOBS, draws=200), lambda s: None); assert o["right"] == 23; o = o["numbers"]; hit = [x for x in NUMBERS if o[x]["told"]]; alarms += bool(hit) and not r % 2; found += NUMBERS[3] in hit; tall += NUMBERS[run] in hit or NUMBERS[0] in hit
        # ---- what stands far off in a column of its own, when asked for: the 15 of the last lot, all made one way; and nothing else of it is told otherwise
        w_ = np.eye(len(WAYS))[np.where(q["V"][out] > 6, FILL, np.where(L == FALSE, OVER, OWN))]; a = ([], []); o0, o1 = (tables([("made", {**q, "ways": w_, "high": w_})], dict(KNOBS, draws=20, far=x), a[i].append) for i, x in enumerate((0, 1))); assert "far" not in o0 and {k: v for k, v in o1.items() if k != "far"} == o0 and o1["far"]["way"][WAYS[FILL]] == [0, 0, 15, 0] and o1["far"]["way"][WAYS[OWN]] == [0, 23, 0, 0] and o0["way"][WAYS[FILL]][:3] == [0, 0, 15] and len(a[0]) == len(a[1]) and max(map(len, a[1])) < 890, o1["far"]; say(f"{clock()} what stands far from the lidar's outline: with the rest as it was, and by itself when asked for: 15 of 15")
        said = [tables([("made", {**q, "ways": np.eye(len(WAYS))[np.where(L == FALSE, w, FILL)], "high": np.eye(len(WAYS))[np.where(L == FALSE, w, FILL)]})], dict(KNOBS, draws=20), lambda s: None) for w in (OWN, OVER)]; assert [x["guess"] for x in said] == [0, 1] == [x["guess high"] for x in said] and said[0]["most"] == WAYS[OWN], "6.60's guess, right and wrong"; say(f"{clock()} false pieces that are all walls from low down: the guess holds in 0% of them; all high over low: in 100%")
        say(f"{clock()} 7 false of 45 pieces: a number told where none tells {alarms} times of 30, the one that tells {found} of 30; the height and what follows it {tall} of 60"); assert alarms <= 5 and found >= 20 and tall <= 6, (alarms, found, tall)
    finally:
        shutil.rmtree(d, ignore_errors=True)
    say(f"tune_tops: ok ({time.time() - t0:.0f} s)"); return lines


USAGE = "tune_tops: read <out.json> <grid dir> <evidence dir, or -> --map <name> <maps dir> <light dir> --judge <who>=<walls json> [..] [--<knob> <v>] | pool <out.json>.. | --selftest"


def main(a, say=print):
    if a[:1] == ["--selftest"]:
        selftest(say); return {}
    rest, maps, judges, K, i = [], [], [], {}, 1
    while i < len(a):
        if a[i] == "--map" and i + 3 < len(a):
            maps.append(tuple(a[i + 1:i + 4])); i += 4
        elif a[i] == "--judge" and i + 1 < len(a) and "=" in a[i + 1]:
            judges.append(tuple(a[i + 1].split("=", 1))); i += 2
        elif a[i][:2] == "--" and a[i][2:] in KNOBS and i + 1 < len(a):
            K[a[i][2:]] = float(a[i + 1]); i += 2
        elif a[i][:2] == "--":
            raise SystemExit(f"not a word this knows: {a[i]}\n{USAGE}")
        else:
            rest.append(a[i]); i += 1
    if a[:1] == ["read"] and len(rest) == 3 and maps and judges:
        return read(*rest, maps, judges, K, say)
    if a[:1] == ["pool"] and rest:
        return pool(rest, K, say)
    raise SystemExit(USAGE)


if __name__ == "__main__":
    main(sys.argv[1:])
