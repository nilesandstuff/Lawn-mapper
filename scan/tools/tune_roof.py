#!/usr/bin/env python3
"""
HOW TALL AND HOW WIDE THE MAP'S ROOFS STAND, ASKED OF THE PICTURES' SKY (core session, 2026-12-24; docs/TWIN-TUNING.md 6.54, 6.56). It changes no map.

The shade map's cubes are 1 m wide and 1 m tall. On made-up houses that makes roofs some 1.5 ft too tall by their columns (6.56). Is it so on the real lots, and would ROOFS BY HEIGHT (a line of light stopped AT the roof's height, on half-metre squares) be nearer the pictures? A roof is opaque: along a line past it the picture shows sky or it does not.

  python -I scan/tools/tune_roof.py <skyframes.npz | gapphotos.npz> <grid dir> <evidence dir, or -> <out.json> --map <name> <light dir> [--map ..] [--twin-map <json>] [--lockbox] [--anyway] [--<knob> <v>]
  python -I scan/tools/tune_roof.py --selftest
      The files are tune_gap.py's own (its head says what each is); the grid dir must hold the lidar's columns (grid-model.bin). Everything is told for the lidar alone and for each map. Fold 3 is left out unless --lockbox. out.json is private: it says where each roof is. Only sizes are printed.

WHY TUNE_GAP DOES NOT ANSWER IT. It sets apart every line that meets something built, in a map or in the twin, for it asks after plants: a wall in open air must not move a number on crowns. Those are the lines wanted here. So here what is built stops what the shade map's own rays let it stop (99% a metre, by the metres in it: a corner clipped lets light by), and no line is set apart.

1. WHAT THE CELLS ARE, by where they lie: in a roof's column at its TOP CUBE (the highest that holds anything, no more than one over the solid ones of the columns about it), over that, under it; in a low structure's; in one no rule names, by how far from a roof; each solid (built, or half as dense and more) or part-filled. What light they stop, and how much of it is PHANTOM
   (the picture round the line over 95% sky), by tune_phantom's own charging; from 25 degrees up, as `who` counts. In brackets the share as `who` has it, with the lines that meet something built left out. The last number: how much of the light they stop lies where the pictures could be asked at all.

2. HOW TALL AND HOW WIDE. Only the lines that the roofs tried could change, from 15 degrees up. The roofs (the solid cells of roofs' and low structures' columns) are slid down and up by quarter metres (which is the cameras slid up and down: exact, no cube drawn anew), their outline pulled in and pushed out by half metres; their part-filled cells, and those within 3 ft of them, left, moved with them,
   or taken away; and at each step ONE FACTOR on all the other plant along the lines fitted anew. What is made least is the squared miss of the light over spots of 2 degrees. HOW SURE: camera tiles and pieces of roof drawn again and again, both at once, widened for few of these; and what the cameras may all be out by the same way (4 in and .2 degrees, or the twin's own word where that is more).
   THE NUMBER IS WHAT THE LIGHT ASKS FOR, NOT THE MEAN OF THE COLUMNS. A roof in metre cubes is a stair, and it is the stairs' outer corners that stand against the sky: cubes whose tops are right on the average ask to be lowered by .6 ft all the same (.3 to 1.0), and those that hold any layer the roof enters (canopy.js; 1.6 ft too tall by their columns) by 2.3 (2.1 to 2.9). SO 2 TO 3 FT ON A REAL LOT IS WHAT 6.56 FORETELLS.
   Half-metre squares with the true height at each one's middle ask for .2 (0 to .3; thought, not measured: at an eave the square's middle lies a hand in from the edge, and so higher). So the words are given only PAST THAT (`right` in Cubes and Heights: the height .6 and .2 ft, the rims -.4 and .2 with both free); the numbers are told as they are.
   (The second reader, 2026-12-24: beside a plain nought, right cubes were called too tall in 22 of 84 made-up askings, half of them with one house and two sheds, or with false trees in the map.)
   HEIGHT OR WIDTH? A roof too wide and one too tall hide the same sky from one who looks up past its eave at one steepness; only looks of several steepnesses tell them apart. The word is that of the two asked at once, when either is told then; else of the one that does better by itself in 95 of 100 draws; else both are named, and that they cannot be told apart.
   Held at one of them, the other takes up its error: a roof 1.6 ft too wide "asks" for .8 to 1.6 ft less height. READ `both at once` WHENEVER THE WORD NAMES BOTH.

HOW THE PICTURES' READERS TAKE A ROOF, measured by drawing houses in light (camera curve, blur, grain, jpeg) and handing them to tune_sky_modal.look_at (the captures) and tune_gap's reader of the walks' photos; of blocks of a degree wholly on a roof within 2.5 degrees of the sky's edge, and of blocks cut by the edge, % that are asked, and the light read there (truly 0, and 51):
    | roof, sky | captures: on it | cut by the edge | walks' photos: on it | cut by the edge |
    |---|---|---|---|---|
    | dark or grey shingles, blue | 96: 0 to 1 | 96: 50 to 52 | 100: 1 to 2 | 100: 50 to 54 |
    | the same, grey sky | 97: 3 to 4 | 96: 52 to 56 | 100: 6 to 8 | 100: 53 to 56 |
    | pale metal, concrete, blue | 52: 0 | 70: 54 | 84: 2 | 85: 56 |
    | the same, grey sky | 68: 14 | 91: 67 | 100: 25 | 100: 69 |
    | snow on it, blue | 28: 3 | 20: 62 | 39: 2 | 33: 66 |
    | the same, grey sky | 56: 25 | 67: 81 | 27: 22 | 38: 74 |
   So a dark roof is asked and read right to its edge. A PALE ONE, OR ONE WITH SNOW ON IT, IS LARGELY REFUSED (it can be neither sky nor crown), and what is left beside it is sky: a roof lowered then costs nothing, and the answer LEANS TO TOO TALL, in made-up lots by .7 to .8 ft for cubes and .2 to .3 by height (a right map was told too tall). So everything is read once more with each block refused for what it shows, or beside such a one (ask 3, 4), taken as something that stands
   (not those refused only because no sky was known near them, ask 2: with 40 in 100 of these, roofs 1.6 ft too tall were left "not told" in 5 lots of 6),
   which leans the other way, and A WORD IS ONLY GIVEN WHEN BOTH READINGS GIVE IT; else "it hangs on the blocks that were refused".

3. ROOFS BY HEIGHT, where a light dir holds light-roofs.f32 (the roof's top on the fused grid's half-metre columns, row by row; NaN: none) and light-roofs-under.u8 (1: solid from the grass to it; 0: a slab .3 m thick with open air below): how tall and wide they stand (as 2), and their light beside the cubes' on the very same lines, in tune_gap's patches, words and bounds, over all patches and over those
   past roofs (a tenth of their lines moved). What the cubes still stop: light-roofs-left.u8 where it is there (roof-cubes.mjs --write; 255ths of each cell); else the common form: in a column with a roof by height the built and part-built cells and the plant that is the same in leaf within the roof's own cubes stop nothing. A COLUMN IS THERE THE LIDAR'S METRE, all four half-metre ones of it:
   left in the others the cube stood as a wall down to the grass outside the roof's edge (two made-up lots: 26 and 25 points missed a spot in place of 18 and 17).
   tune_gap also asks whether a word holds were the crowns read a quarter thinner or denser. A roof has no such doubt: where it says only "but not were they read a quarter off", go by the share and its bounds.

4. HOW MUCH SHADE IT IS: the patches' light with the cubes' roofs moved as they fit best (on these very pictures: it says how much, not whether), and the sun on the lawn (27, 45 and 65 degrees up in the south, over the ways of the compass 120 to 240): the light, and how many spots it moves by 5 points and more, all told and within 20 ft of a roof.

WHAT IT CANNOT TELL: which roof is wrong (roof by roof is told loosely, and where is in the json); a roof no picture looks past from under it; whether a roof is too tall or too LOW BY LESS THAN SOME .8 FT past what right ones ask for (the cubes; .7 by height); a roof too tall from cameras that all stand too low: every word leans on their height to 4 in (6 in low, and right roofs by height were called too tall in 2 lots of 8); what a tree that touches a roof does to its edge beyond one factor for all plant; anything of walls (looks are up, past the eaves).

MADE-UP LOTS (three houses each, other sizes, turns, pitches and eaves in every lot; one of two storeys; 11 bare trees, 4 of them within reach of a roof; 200 pictures of two captures, 1 to 4 in and .2 to .5 degrees off, 6 in 100 blocks along the roofs misnamed each way), eight lots of each kind. "By light": how much too tall by 3,000 lines counted another way.
    | the map | too tall by its columns | by light | told too tall by, rims held (all 8) | give or take | too wide by, both at once | the word |
    |---|---|---|---|---|---|---|
    | cubes, tops right on the average | 0 | .4 | .6 (.3 to 1.0) | .9 | -.4 | not told 8 |
    | 1.6 ft too tall / too low | 1.6 / -1.6 | 2.1 / -1.2 | 2.3 (2.1 to 2.7) / -1.0 (-1.2 to -.6) | .8 | -.4 / -.3 | too tall 8 / too low 4, too low or too narrow 2, not told 2 |
    | 1.6 ft too wide | 0 | 1.5 | 1.4 (1.0 to 1.6) | .8 | 1.6 (1.0 to 2.1) | too wide 7, either 1 |
    | any layer the roof enters / and a ring of part-filled cells that is not there | 1.6 | 2.2 | 2.3 (2.1 to 2.7) / 2.3 (2.1 to 2.9) | .8 / 1.0 | -.2 | too tall 8 / 8 (the ring asked away in 7, in 1 rather moved down with the roof) |
    | no trees in the map / trees twice as dense, tops right | 0 | .4 | .5 (.2 to .9) / .6 (.3 to 1.0) | .8 | -.4 | as the first |
    | BY HEIGHT, right | 0 | .2 | .2 (0 to .3) | .7 | .2 | not told 8 |
    | BY HEIGHT, too tall by .8 / 1.6 / too low by 1.6 | .8 / 1.6 / -1.6 | 1.0 / 1.8 / -1.5 | 1.0 / 1.8 / -1.5, each to within .2 | .7 | .2 | told 7 / 8 / 8 |
    | BY HEIGHT, 1.6 ft too wide | 0 | 1.3 | 1.1 (.8 to 1.2) | .8 | 2.1 (2.0 to 2.5) | too wide 8 |
    | a pale metal roof: cubes right / BY HEIGHT right | 0 | .4 / .2 | 1.3 (.5 were what was refused something that stands) / .4 (.2) | .7 | .5 | not told 8 / 8 |
    | snow on it: cubes right / BY HEIGHT right | 0 | .4 / .2 | 1.4 (.4) / .5 (0) | .7 | .6 | not told 8 / 8 |
    | snow on it: any layer entered / BY HEIGHT 1.6 too tall | 1.6 | 2.2 / 1.8 | 3.1 (2.1) / 2.1 (1.7) | .8 / .7 | .9 / .7 | too tall 8 / 8 |
  "By light" lay within the bounds told every time (112 of 112) where the roofs were dark; with pale ones or snow in 9 of 32 for cubes: there the second reading (refused = stands) was the nearer, within .3 ft in all 32. Cameras 4 in and .5 degrees off moved the answer by up to .25 ft, always to "too tall", 8 in and 1 degree by .3 to .4 (two lots); 15 in 100 blocks along the roofs misnamed all one way by .2 (one lot).
  One lot of roof-cubes.mjs's (its laser, the real classifier and canopy.js, its truth; my pictures of it, the tree taken from the map): the cubes too tall by 2.1 ft and too wide by .7, by height -.1 and 0.
  The sun on the lawn within 20 ft of a house, beside what the houses' own planes let through (one lot, the ring and all): wrong by 7.2% as the cubes stand, 2.6 with the cubes made to fit the pictures, .8 by height.
"""
import json
import math
import os
import sys
import time

# (before numpy: one thread for its sums, as tune_thin.py)
os.environ["OPENBLAS_NUM_THREADS"] = "1"
os.environ.setdefault("NUMBA_NUM_THREADS", str(min(4, os.cpu_count() or 1)))
import numpy as np  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import tune_gap as TG  # noqa: E402
import tune_phantom as TP  # noqa: E402
import tune_thin as TT  # noqa: E402

FT, pc, LIDAR = TG.FT, TG.pc, TG.LIDAR
KNOBS = dict(
    up=15.0,                    # degrees over level: tune_gap asks nothing lower than 25, for plants; across a roof one looks lower, and a line is dropped by where it leaves the grid all the same
    spot=2.0,                   # degrees of picture the light is averaged over before it is squared: a camera is out by a fifth to a half
    step=.25, most=1.25,        # m the roofs are tried lower and higher by
    far=8.0,                    # m level from the camera to where a line meets the roof: nearer is NEAR, one looks up past the eave; farther is FAR, one looks across the roof
    beside=1.0,                 # m: a column that the lidar's rule names nothing, so near a roof's, holds the roof's own rim when what is in it is no higher than the roof
    slab=.3,                    # m: how thick a roof is where it hangs over open air (roofs by height)
    lines=300000,               # lines heard at most in the fits (drawn by lot from the rest)
    past=.10,                   # a patch is one PAST A ROOF when so much of it lies on lines the trying of roofs moves
    off=.10, aim=.2,            # what the cameras of one capture may all be out by the same way (m, degrees), whatever the draws say
    piece=40,                   # spots a piece of roof must be asked by from three tiles, to be told by itself
    jobs=4)
HARD = -math.log(.01)                               # what the shade map lets a cube stop at the most a metre (canopy.js SOLID_MU); half of it and more is called built (tune-score.mjs)
RIMS = np.array([-1., -.5, 0., .5, 1.])                        # m the rims are pulled in (under nought) and pushed out
PARTS = ("as they are", "moved with the roof", "taken away")   # the part-filled cells of the roofs and of their rims
DENS = np.array([.35, .6, 1., 1.6, 2.6])                       # one factor on all the plant along the lines, fitted anew at every step, so that no roof is lowered to make up for a crown
READ = ("as read", "by the sky's pixels alone", "were what was refused for what it shows something that stands", "only where the map has next to nothing else along the line")
PLACES = ("in a roof's column, its top cube", "in a roof's column, over that", "in a roof's column, under it", "in a low structure's column", "in a column no rule names, within 3 ft of a roof", "the same, 3 to 10 ft from a roof", "the same, farther")
OTHERS = ("evergreen by the lidar's rule", "trees by the lidar's rule", "the walks' own plant", "walls and decks the walks put")
NONE, IN_ROOF, LOW = 0, 1, 4                                   # structures.js: a column's kind (2 tree, 3 evergreen, 5 unknown)
_K = {}


def kernels():
    if _K:
        return _K
    from numba import njit, prange

    @njit(parallel=True, cache=False)
    def tops(C, fr, D, H, under, slab, x0, n1, de, dn, z0, dz, h, w, nz, start, out):
        """ROOFS BY HEIGHT. How far along each line (which goes up) a roof stops it; inf: none does. H: the roof's top by column, NaN none; under 1: solid from the grass to that, 0: `slab` thick and open below"""
        for a in prange(len(D)):
            c = fr[a]; vx, vy, vz = D[a, 0] / de, -D[a, 1] / dn, D[a, 2]; px, py = (C[c, 0] - x0) / de + vx * start, (n1 - C[c, 1]) / dn + vy * start; i, j = int(math.floor(px)), int(math.floor(py)); sx, sy = 1 if vx > 0 else -1, 1 if vy > 0 else -1; t = start; out[a] = np.inf
            nx = t + ((i + 1 - px) / vx if vx > 0 else (i - px) / vx if vx < 0 else np.inf); ny = t + ((j + 1 - py) / vy if vy > 0 else (j - py) / vy if vy < 0 else np.inf)
            while 0 <= i < w and 0 <= j < h:
                e = min(nx, ny); top = H[j * w + i]
                if top == top:
                    lo, hi = C[c, 2] + vz * t, C[c, 2] + vz * e
                    if lo < top and (under[j * w + i] == 1 or hi > top - slab):
                        out[a] = t if under[j * w + i] == 1 else max(t, (top - slab - C[c, 2]) / vz); break
                if C[c, 2] + vz * e > z0 + (nz + 2) * dz:
                    break
                t = e
                if nx <= ny:
                    i += sx; nx += 1 / abs(vx)
                else:
                    j += sy; ny += 1 / abs(vy)

    @njit(parallel=True, cache=False)
    def firsts(C, fr, D, mu, least, x0, n1, de, dn, z0, dz, h, w, nz, start, out):
        """How far along each line the first cell lies that stops `least` a metre and more; inf: none"""
        for a in prange(len(D)):
            c = fr[a]; vx, vy, vz = D[a, 0] / de, -D[a, 1] / dn, D[a, 2] / dz; px, py, pz = (C[c, 0] - x0) / de + vx * start, (n1 - C[c, 1]) / dn + vy * start, (C[c, 2] - z0) / dz + vz * start; i, j, k = int(math.floor(px)), int(math.floor(py)), int(math.floor(pz)); sx, sy = 1 if vx > 0 else -1, 1 if vy > 0 else -1; t = 0.; out[a] = np.inf
            nx = (i + 1 - px) / vx if vx > 0 else (i - px) / vx if vx < 0 else np.inf; ny = (j + 1 - py) / vy if vy > 0 else (j - py) / vy if vy < 0 else np.inf; nk = (k + 1 - pz) / vz
            while 0 <= i < w and 0 <= j < h and k < nz:
                if k >= 0 and mu[(j * w + i) * nz + k] >= least:
                    out[a] = start + t; break
                t = min(nx, ny, nk)
                if nx <= ny and nx <= nk:
                    i += sx; nx += 1 / abs(vx)
                elif ny <= nk:
                    j += sy; ny += 1 / abs(vy)
                else:
                    k += 1; nk += 1 / vz

    @njit(parallel=True, cache=False)
    def misses(ts, tp, tr, q, at, u, n, y, w, inv, of, m, out):
        """The spots' squared misses, summed by pair of camera tile and piece of roof -> out (len(q), readings, m). at, u (sets, lines): the spot each line is in and its share of it, for each set of lines heard; of: the set each reading hears; y (readings, spots)"""
        for b in prange(len(q)):
            o = np.zeros((at.shape[0], y.shape[1])); out[b] = 0
            for a in range(len(ts)):
                T = math.exp(-ts[a] - tp[a] - q[b] * tr[a])
                for s in range(at.shape[0]):
                    if at[s, a] >= 0:
                        o[s, at[s, a]] += u[s, a] * T
            for r in range(len(of)):
                s = of[r]
                for i in range(n[s]):
                    out[b, r, inv[s, i]] += w[s, i] * (o[s, i] - y[r, i]) ** 2
    _K.update(tops=tops, firsts=firsts, misses=misses); return _K


# ---------------------------------------------------------------- read

def read_roofs(d, G, m):
    """light-roofs.f32 and light-roofs-under.u8 of a light dir, on the fused grid's half-metre columns -> dict(H (cells,), under, left: how much of each cell still stops light by itself, in the map and in the lidar alone) or None. With light-roofs-left.u8 there (roof-cubes.mjs: 255ths, the lidar's returns asked again
    without the roof's own) that is its word, but for what the walks added; else the common form's"""
    f, g, l = (os.path.join(d, x) for x in ("light-roofs.f32", "light-roofs-under.u8", "light-roofs-left.u8"))
    if not (os.path.exists(f) and os.path.exists(g)):
        return None
    H, U = np.fromfile(f, "<f4").astype(np.float64), np.fromfile(g, np.uint8); n = G["h"] * G["w"]; said = np.fromfile(l, np.uint8) if os.path.exists(l) else None
    if len(H) != n or len(U) != n or said is not None and len(said) != n * G["nz"]:
        raise SystemExit("the roofs by height are not the size of the grid")
    if not np.isfinite(H).any():
        return None
    left = []
    for who, mu, kind in (("fused", m["bare"], m["kind"]), ("lidar", m["bare_lidar"], m["kind_lidar"])):
        p = os.path.join(d, f"light-{who}-leaf.f32"); same = np.abs(np.fromfile(p, "<f4") - mu) < 1e-6 if os.path.exists(p) else np.repeat(m["leafs"] != 1, G["nz"]); own = own_cubes(H, kind, same, G); left.append(np.where(own, 0., 1.) if said is None else np.where(kind == TG.WALKS, 1., np.where(own & (kind == TG.PART), 0., said / 255)))
    return dict(H=H, under=U, left=left)


def own_cubes(H, kind, same, G):
    """THE COMMON FORM: in a column with a roof by height what is built, and built in part, and the plant that is the same in leaf within the roof's own cubes (those that begin under its top) stop nothing by themselves. A COLUMN IS THE LIDAR'S METRE: its cube stands in four of the half-metre ones, and goes from all four
    where any of them has a roof (left in the others it stood as a wall down to the grass a foot and a half outside the roof's edge)"""
    t = np.where(np.isfinite(H), H, -np.inf).reshape(G["h"], G["w"]); t = np.repeat(np.repeat(np.maximum(np.maximum(t[::2, ::2], t[1::2, ::2]), np.maximum(t[::2, 1::2], t[1::2, 1::2])), 2, 0), 2, 1).ravel(); low = G["z0"] + G["dz"] * np.tile(np.arange(G["nz"]), len(H)) < np.repeat(t, G["nz"]) - 1e-6; on = np.repeat(np.isfinite(t), G["nz"])
    return on & (np.isin(kind, (TG.BUILT, TG.PART)) | np.isin(kind, (TG.OURS, TG.WALKS)) & same & low)


def ready(frames, grid, evidence, maps, twin_map, K, say, anyway=False):
    import numba

    import tune_evidence as TE
    K = {**TG.KNOBS, **TT.KNOBS, **TP.KNOBS, "common": 0, **KNOBS, **(K or {})}; numba.set_num_threads(max(1, min(int(K["jobs"]), numba.config.NUMBA_NUM_THREADS))); G = TE.read_grid(grid); L = TG.placed(TG.read_looks(frames, twin_map, K, say, anyway), K); zone, fold = TG.tiles_of(G, L, evidence, say, anyway); M = []
    for nm, d in maps:
        m = TG.read_light(d, G); m["roofs"] = read_roofs(d, G, m); M.append((nm, m))
    v = os.path.join(evidence or "-", "ev-verdict.u8"); stood = np.fromfile(v, np.uint8) == 2 if os.path.exists(v) else None
    if L["twin"] and twin_map:
        sd = json.load(open(twin_map)).get("sd") or {}; K["off"] = max(K["off"], float(sd.get("shift_m") or 0), float(sd.get("height_m") or 0))
    cols = TP.columns(grid)
    if cols is None:
        raise SystemExit("the grid does not hold the lidar's own columns (grid-model.bin): which of them are roofs is not known")
    return K, G, L, zone, fold, M, stood, cols[0].astype(int)


def alike(kind, mu):
    """Every cell that stops light as one kind of thing, whatever it is, so that tune_gap sets no line apart: a cube the shade map calls solid stops what rays.js lets it stop, 99% a metre"""
    return np.where(mu > 0, TG.OURS, 0).astype(np.uint8)


# ---------------------------------------------------------------- 1. what the cells are

def tops_of(mu, kind, hard, G):
    """The highest solid cube of each roof's or low structure's column (-1 none), the same of the columns about it (a metre each way), and the roof's own top cube: the highest that holds anything, no more than one over those"""
    from scipy import ndimage
    nz, sh = G["nz"], (G["h"], G["w"]); up = np.arange(nz); a = ((kind == TG.BUILT) & (mu >= HARD / 2)).reshape(-1, nz) & hard.ravel()[:, None]; s = np.where(a, up, -1).max(1).reshape(sh); near = ndimage.maximum_filter(s, 5); any_ = mu.reshape(-1, nz) > 0; most = np.where(near >= 0, near + 1, nz).ravel(); t = np.where(any_ & (up <= most[:, None]), up, -1).max(1).reshape(sh); return s, near, t


def sorts(G, cols, mu, kind):
    """Which sort each cell is of -> (code by cell, -1 none; the names). Of PLACES twice: what is solid (the map calls it built, or it stops half as much as a solid cube and more), and what is part-filled; then OTHERS"""
    from scipy import ndimage
    nz = G["nz"]; roof = cols == IN_ROOF; _, _, t = tops_of(mu, kind, np.isin(cols, (IN_ROOF, LOW)), G); d = ndimage.distance_transform_edt(~roof) * .5 if roof.any() else np.full(roof.shape, 1e3); l = np.arange(nz); T = t.ravel()[:, None]; c = cols.ravel()[:, None]; d = d.ravel()[:, None]
    p = np.where(c == IN_ROOF, np.where(l > T, 1, np.where(l == T, 0, 2)), np.where(c == LOW, 3, np.where(d <= 1.01, 4, np.where(d <= 3.01, 5, 6)))).ravel(); k = np.repeat(cols.ravel(), nz); o = p * 2 + ((mu < HARD / 2) & (kind != TG.BUILT)); n = 2 * len(PLACES); rest = ~np.isin(k, (IN_ROOF, LOW))
    o = np.where((kind == TG.OURS) & (k == 3), n, np.where((kind == TG.OURS) & (k == 2), n + 1, np.where(kind == TG.WALKS, n + 2, np.where(np.isin(kind, (TG.BUILT, TG.PART)) & rest, n + 3, o)))); return np.where((mu > 0) & (kind != 5), o, -1), [f"{x}, {y}" for x in PLACES for y in ("solid", "part-filled")] + list(OTHERS)


def cells_say(L, G, zone, fold, nm, one_, i, cols, stood, K, lockbox, say):
    """WHAT THE CELLS ARE and what light they stop wrongly, by tune_phantom's own charging. i: 0 the map, 1 the lidar alone -> dict"""
    K = dict(K, up=TG.KNOBS["up"]); L = TP.rounded(L, K); _, mu, kind = TG.lay_out([(nm, one_)], G); code, names = sorts(G, cols, mu[:, i], kind[:, i]); n = len(names); O = {}
    for how in ("all", "who"):                                    # over every line, what is built charged too; and as `who` counts, the lines that meet something built set apart
        R = TG.trace(L, G, mu, np.stack([alike(kind[:, j], mu[:, j]) for j in (0, 1)], 1).copy(order="C") if how == "all" else kind, K); R["stood"] = TG.stood_in(L, G, stood, K, R["tall"]) if how == "who" and stood is not None else None; P = TG.patches(R, L, G, zone, fold, K, float(K["size"]), lockbox); k = np.flatnonzero(P["line"] >= 0)
        if len(P["pic"]) < 5:
            say(f"  {nm}: {len(P['pic'])} patches of sky, too few to charge anything to its cells."); return None
        C = TP.charged(L, G, R, P, k, (mu[:, i], np.where(kind[:, i] == TG.UNDER, 0, alike(kind[:, i], mu[:, i])).astype(np.uint8) if how == "all" else kind[:, i]), K, i); by = lambda x: np.bincount(np.maximum(code[C["cells"]], 0), x, n)  # noqa: E731, B023
        O[how] = dict(stops=by(C["stop"]), phantom=by(C["phantom"]), all=C["all"][0], patches=len(P["pic"]), lines=len(k))
        if how == "all":                                          # how many of the lines each sort stops could be asked at all: a pale roof's own blocks are refused
            q = np.flatnonzero(np.isin(R["ask"], (0, 2, 3, 4))); p, a, v = TP.along(L["C"], R["fr"][q], TP.ways(R, q), code, mu[:, i], G, K); row = np.repeat(np.arange(len(q)), np.diff(p)); s = v / np.maximum(R["tau"][q, i].sum(1), 1e-9)[row] * (1 - np.exp(-R["tau"][q, i].sum(1)))[row] * R["v"][q][row]; O["asked"] = np.bincount(a, s * (R["ask"][q] == 0)[row], n) / np.maximum(np.bincount(a, s, n), 1e-12)
    O.update(cells=np.bincount(code[code >= 0], minlength=n), names=names); A, W = O["all"], O["who"]; tot = max(1e-12, A["stops"].sum()); say(f"  {nm.upper()}: over {A['patches']:,} patches, {A['lines']:,} lines from {K['up']:.0f} degrees up, what is built heard too: its cells stop {100 * tot:.2f} points of light, {100 * A['phantom'].sum():.2f} of them PHANTOM (the picture round the line is over {100 * K['clear']:.0f}% sky). By sort: cells; points stopped, of them phantom; that is so much of all the phantom light (as `who` counts it, lines that meet something built left out); how much of the light they stop lies where the pictures could be asked:")
    for j, x in enumerate(names):
        if O["cells"][j] and (A["stops"][j] > 2e-5 or W["phantom"][j] > 1e-6):
            say(f"    {x}: {O['cells'][j]:,}; {100 * A['stops'][j]:.2f}, {100 * A['phantom'][j]:.2f}; {pc(A['phantom'][j] / max(1e-12, A['phantom'].sum()), 0)}% ({pc(W['phantom'][j] / max(1e-12, W['phantom'].sum()), 0)}%); {pc(O['asked'][j], 0)}%")
    j = np.arange(1, 2 * len(PLACES), 2); say(f"    TOGETHER, the part-filled of no tree: {O['cells'][j].sum():,} cells, {pc(A['phantom'][j].sum() / max(1e-12, A['phantom'].sum()), 0)}% of the phantom light ({pc(W['phantom'][j].sum() / max(1e-12, W['phantom'].sum()), 0)}%); of that {pc(W['phantom'][j[:3]].sum() / max(1e-12, W['phantom'][j].sum()), 0)}% in a roof's own columns and {pc(W['phantom'][j[4]] / max(1e-12, W['phantom'][j].sum()), 0)}% within 3 ft of one (as `who` counts)."); return O


# ---------------------------------------------------------------- 2. how tall and how wide the roofs stand

def rimmed(foot, has, r):
    """THE OUTLINE of the roofs' columns moved by r metres -> (keep: which columns keep what they have, take: for every column pushed out over, the column whose roof it is given; -1). foot: the roofs' columns, holes in them and all; has: those that hold a roof (a hole is neither filled by pushing out nor widened by pulling in)"""
    from scipy import ndimage
    take = np.full(foot.size, -1)
    if r <= 0:
        return foot & (ndimage.distance_transform_edt(np.pad(foot, 1))[1:-1, 1:-1] * .5 > -r + 1e-6), take
    d = ndimage.distance_transform_edt(~foot) * .5; _, at = ndimage.distance_transform_edt(~has, return_indices=True); k = ~foot & (d <= r + 1e-6); take[k.ravel()] = (at[0] * foot.shape[1] + at[1])[k]; return foot, take


class Cubes:
    """A map's roofs as its own cubes: slid down by d metres (which is the cameras slid up: no cube is drawn anew), their rims moved by r"""
    right = np.array([.8, -.4, .6, .3]) / FT                      # what cubes whose tops are right on the average ask for all the same (m; the four of `fitted`: height and rims at once, each alone): their stair, not a fault
    def __init__(self, solid, foot, G, K):
        self.a, self.foot, self.G, self.K = solid.reshape(-1, G["nz"]), foot, G, K; self.has = (self.a > 0).any(1).reshape(foot.shape); self.r = None

    def at(self, r):
        if self.r != r:
            keep, take = rimmed(self.foot, self.has, r); b = np.where(keep.ravel()[:, None], self.a, 0).astype(np.float32); k = take >= 0; b[k] = self.a[take[k]]; self.b, self.r = np.ascontiguousarray(b.ravel()), r
        return self.b

    def tau(self, C, fr, D, d=0., r=0., start=None):
        o = np.zeros(len(D)); TP.kernels()["taus"](np.ascontiguousarray(C + [0, 0, d]), fr, D, self.at(r), *TT.grid_of(self.G), self.K["start"] if start is None else start, o); return o

    def first(self, C, fr, D, d, r):
        o = np.zeros(len(D)); kernels()["firsts"](np.ascontiguousarray(C + [0, 0, d]), fr, D, self.at(r), HARD / 2, *TT.grid_of(self.G), self.K["start"], o); return o


class Heights:
    """Roofs by their height (read_roofs), the same way"""
    right = np.array([.2, .2, .2, .3]) / FT
    def __init__(self, H, under, foot, G, K):
        self.H, self.u, self.foot, self.G, self.K = H, under, foot, G, K; self.has = np.isfinite(H).reshape(foot.shape)

    def first(self, C, fr, D, d=0., r=0., start=None):
        keep, take = rimmed(self.foot, self.has, r); H, u = np.where(keep.ravel(), self.H, np.nan), self.u.copy(); k = take >= 0; H[k], u[k] = self.H[take[k]], self.u[take[k]]; o = np.zeros(len(D)); kernels()["tops"](np.ascontiguousarray(C), fr, D, np.ascontiguousarray(H - d), u, self.K["slab"], *TT.grid_of(self.G), self.K["start"] if start is None else start, o); return o

    def tau(self, C, fr, D, d=0., r=0., start=None):
        return np.where(np.isfinite(self.first(C, fr, D, d, r, start)), 50., 0.)


def taken_apart(G, cols, mu, kind, K, roofs=None, left=None):
    """A map in four: its ROOFS (the solid cells of the columns the lidar's rule calls a roof or a low structure; or, by height, `roofs`), the PART-filled cells of theirs and of their rims, all other PLANT, and what else is built (FIX)"""
    from scipy import ndimage
    nz = G["nz"]; hard = np.isin(cols, (IN_ROOF, LOW)); near_ = ndimage.distance_transform_edt(~hard) * .5 <= K["beside"] + 1e-6 if hard.any() else hard; _, near, _ = tops_of(mu, kind, hard, G); near = ndimage.maximum_filter(near, 5); l = np.tile(np.arange(nz), hard.size); wide = lambda a: np.repeat(a.ravel(), nz); h = wide(hard); solid = h & (kind == TG.BUILT) & (mu >= HARD / 2)  # noqa: E731
    part = ~solid & np.isin(kind, (TG.OURS, TG.PART, TG.BUILT)) & (h | wide(near_ & np.isin(cols, (NONE, 5)))) & (l <= wide(near) + 1) & (wide(near) >= 0); foot = hard | solid.reshape(-1, nz).any(1).reshape(hard.shape); pick = lambda k: np.ascontiguousarray(np.where(k, mu, 0).astype(np.float32))  # noqa: E731
    if roofs is not None:
        foot = np.isfinite(roofs["H"]).reshape(hard.shape); mu = mu * left; solid = np.zeros_like(solid)      # (what is built and has no height of its own stays as it is, in its cubes)
    fix = ~solid & ~part & np.isin(kind, (TG.BUILT, TG.PART)); return dict(roof=Cubes(pick(solid), foot, G, K) if roofs is None else Heights(roofs["H"], roofs["under"], foot, G, K), part=pick(part), plant=pick(np.isin(kind, (TG.OURS, TG.WALKS)) & ~part), fix=pick(fix), foot=foot)


def moved(K):
    n = round(K["most"] / K["step"]); return np.arange(-n, n + 1) * float(K["step"])


def heard(L, G, R, A, zone, fold, K, lockbox):
    """THE LINES THAT CAN TELL: those whose light is another by the tallest and widest of the roofs tried than by the lowest and narrowest; and the spots they are averaged over, by each set of lines a reading hears -> dict"""
    from scipy import ndimage
    q = np.flatnonzero(np.isin(R["ask"], (0, 2, 3, 4))); D, fr = TP.ways(R, q), R["fr"][q]; m = K["most"]; tall, low = A["roof"].tau(L["C"], fr, D, -m, 1.), A["roof"].tau(L["C"], fr, D, m, -1.); t = A["roof"].first(L["C"], fr, D, -m, 1.); k = (np.exp(-low) - np.exp(-tall) > .02) & np.isfinite(t); flat = t * np.hypot(D[:, 0], D[:, 1]); X = L["C"][fr] + D * np.where(k, t, 0)[:, None]
    r, c = (np.clip(np.round(x).astype(int), 0, n - 1) for x, n in (((G["north"][0] - X[:, 1]) / .5, G["h"]), ((X[:, 0] - G["east"][0]) / .5, G["w"]))); box = fold[r, c] == TG.CO.LOCK_BOX; k &= box if lockbox == "only" else ~box | bool(lockbox); k = np.flatnonzero(k); every = len(k); k = np.sort(np.random.default_rng(0).permutation(k)[:int(K["lines"])]); lab = ndimage.label(ndimage.binary_dilation(A["foot"], np.ones((3, 3)), 2), np.ones((3, 3)))[0]
    fr, D, X, stake = fr[k], np.ascontiguousarray(D[k]), X[k], (np.exp(-low) - np.exp(-tall))[k]; g = q[k]; s = L["set"][fr]; c_ = np.floor(L["C"][fr, :2] / K["tile"]).astype(np.int64) % 1000; tile = (s * 1000 + c_[:, 0]) * 1000 + c_[:, 1]; piece = zone[r[k], c[k]] * 1000 + lab[r[k], c[k]] % 1000; near = flat[k] < K["far"]; f = np.zeros(len(k), np.int64)
    tau = {x: np.zeros(len(k)) for x in ("part", "plant", "fix")}; [TP.kernels()["taus"](np.ascontiguousarray(L["C"]), fr, D, A[x], *TT.grid_of(G), K["start"], tau[x]) for x in tau]; asked = R["ask"][g] == 0; sets = [asked, R["ask"][g] != 2, asked & (tau["plant"] + tau["fix"] < -math.log(.8))]; lit, px = R["lit"][g], R["px"][g]
    code = np.stack([tile, piece, near], 1); pair, inv_ = np.unique(code, axis=0, return_inverse=True) if len(k) else (np.zeros((0, 3), np.int64), f); inv_ = inv_.ravel(); n = np.zeros(3, np.int64); at, u, sp = np.full((3, len(k)), -1, np.int64), np.zeros((3, len(k))), []; v = R["v"][g].astype(np.float64)
    for j, on in enumerate(sets):
        o = np.flatnonzero(on); a = TT.spots(R["el"][g[o]], R["az"][g[o]], L["place"][fr[o]], K["up"], K["spot"]) if len(o) else np.zeros(0, np.int64); n[j] = a.max() + 1 if len(o) else 0; W = np.bincount(a, v[o], n[j]); at[j, o] = a; u[j, o] = v[o] / W[a]; one = np.zeros(n[j], np.int64); one[a] = o; sp.append((np.minimum(1, W / math.radians(K["spot"]) ** 2), inv_[one]))
    N = max(1, int(n.max())); w, inv, y = np.zeros((3, N)), np.zeros((3, N), np.int64), np.zeros((4, N)); of = np.array([0, 0, 1, 2])
    for j, (a, b) in enumerate(sp):
        w[j, :n[j]], inv[j, :n[j]] = a, b
    for j, val in enumerate((lit, px, np.where(asked, lit, 0.), lit)):
        s = of[j]; o = at[s] >= 0; y[j, :n[s]] = np.bincount(at[s][o], u[s][o] * val[o], n[s])
    return dict(k=g, fr=fr, D=D, at=at, u=u, n=n, w=w, inv=inv, y=y, of=of, pair=pair, tau=tau, every=every, told=float(asked.mean()) if len(k) else 0., stake=np.bincount(inv_, v * stake, len(pair)), weight=np.stack([np.bincount(inv[j, :n[j]], w[j, :n[j]], len(pair)) for j in of]), spots=np.bincount(inv[0, :n[0]], minlength=len(pair)), dist=float(np.average(flat[k], weights=v * stake)) if len(k) else 0., mid=X)


def tables(L, H, A, K, parts):
    """The squared misses by every roof tried -> (pairs, readings, heights, rims, parts, densities)"""
    d_ = moved(K); S = np.zeros((len(H["pair"]), len(READ), len(d_), len(RIMS), len(parts), len(DENS)), np.float32); C, fr, D, t = L["C"], H["fr"], H["D"], H["tau"]; slid = lambda d: (lambda o: (TP.kernels()["taus"](np.ascontiguousarray(C + [0, 0, d]), fr, D, A["part"], *TT.grid_of(A["roof"].G), K["start"], o), o)[1])(np.zeros(len(D)))  # noqa: E731
    with_ = [slid(d) for d in d_] if 1 in parts else None; out = np.zeros((len(DENS), len(READ), len(H["pair"])))
    for j, r in enumerate(RIMS):
        for i, d in enumerate(d_):
            ts = A["roof"].tau(C, fr, D, d, r)
            for p, how in enumerate(parts):
                kernels()["misses"](ts + t["fix"], (t["part"], with_[i] if with_ else None, 0 * ts)[how], t["plant"], DENS, H["at"], H["u"], H["n"], H["y"], H["w"], H["inv"], H["of"], len(H["pair"]), out); S[:, :, i, j, p] = out.transpose(2, 1, 0)
    return S


def smooth(K):
    """From the table's own steps to a finer lattice, by cubic splines -> heights, rims, and the two matrices"""
    from scipy.interpolate import CubicSpline
    d, r = moved(K), RIMS; a, b = np.arange(d[0], d[-1] + 1e-9, .025), np.arange(r[0], r[-1] + 1e-9, .05); return a, b, CubicSpline(d, np.eye(len(d)))(a), CubicSpline(r, np.eye(len(r)))(b).T


def fitted(S, H, j, K, on=None, draws=None):
    """WHERE THE PICTURES' SKY FITS BEST, by reading j, over the pairs `on` -> dict: d (m the roofs are too tall), r (m their rims are too wide, under nought too narrow) both free, V their spread; d0 with the rims held, r0 with the height held; miss: points a spot as they are, both free, height alone, rims alone; height: in how
    many of the draws the height alone fits better than the rims alone; part: the miss with the part-filled cells as they are, moved, away, and in how many draws each is the best. TOLD: past nought AND past what right roofs ask for (K["right"], the class's own)"""
    from scipy import stats
    on = np.arange(len(S)) if on is None else np.flatnonzero(on); on = on[H["weight"][j][on] > 0]; tile, a = np.unique(H["pair"][on, 0], return_inverse=True); piece, b = np.unique(H["pair"][on, 1], return_inverse=True)
    if len(tile) < 4 or not len(on) or H["spots"][on].sum() < K["piece"]:
        return None
    s = S[on, j].astype(np.float64); sh = s.shape[1:]; s = s.reshape(len(on), -1); W = H["weight"][j][on]; D, B, P, Q = smooth(K); zd, zr = int(np.argmin(np.abs(D))), int(np.argmin(np.abs(B)))

    def find(w):
        e = (w @ s).reshape(sh); f = P @ e.min((2, 3)) @ Q; x, y = np.unravel_index(int(f.argmin()), f.shape); by = e.min((0, 1, 3)); return np.array([D[x], -B[y], D[f[:, zr].argmin()], -B[f[zd].argmin()]]), f, f[:, zr].min() - f[zd].min(), by
    v, f, _, by = find(np.ones(len(on))); g = np.random.default_rng(1); got, better, first = [], 0, np.zeros(sh[2]); n = 0
    for _ in range(int(draws or K["draws"])):
        w = (g.multinomial(len(tile), np.full(len(tile), 1 / len(tile)))[a.ravel()] * g.multinomial(len(piece), np.full(len(piece), 1 / len(piece)))[b.ravel()]).astype(float)
        if (w * W).sum() > 0:
            x, _, c, q = find(w); got.append(x); better += c < 0; first[q.argmin()] += 1; n += 1
    got = np.array(got); wide = TG.wider(H["pair"][on, 1], H["stake"][on] + 1e-9) if len(piece) > 1 else 3.; own = K["off"] ** 2 + (math.radians(K["aim"]) * H["dist"]) ** 2; V = np.cov(got[:, :2].T) * wide ** 2 + np.eye(2) * own; sd = np.sqrt(got.var(0, ddof=1) * wide ** 2 + own); due = K.get("right", np.zeros(4)); x = np.clip(v, np.minimum(0, due), np.maximum(0, due)); u = v[:2] - np.stack(np.meshgrid(np.linspace(0, due[0], 9), np.linspace(0, due[1], 9)), -1).reshape(-1, 2); far = 100 / math.sqrt(max(W.sum(), 1e-9)); rt = lambda e: far * math.sqrt(max(e, 0))  # noqa: E731
    return dict(d=float(v[0]), r=float(v[1]), d0=float(v[2]), r0=float(v[3]), sd=sd.tolist(), V=V, lo=(v - 1.96 * sd).tolist(), hi=(v + 1.96 * sd).tolist(), told=[bool(a > 1.96 * b) for a, b in zip(np.abs(v - x), sd)], either=bool(stats.chi2.sf(float(np.einsum("ki,ki->k", u, np.linalg.solve(V, u.T).T).min()), 2) < .05), miss=[rt(f[zd, zr]), rt(f.min()), rt(f[:, zr].min()), rt(f[zd].min())], height=better / max(1, n), part=[rt(x) for x in by], parts=(first / max(1, n)).tolist(),
                pieces=len(piece), tiles=len(tile), spots=int(H["spots"][on].sum()), edge=[bool(abs(x) > y - .03) for x, y in zip(v, (K["most"], 1., K["most"], 1.))], thin=len(piece) < 3)


def word(o):
    """What a fit says, in words"""
    if o["thin"]:
        return "TOO FEW PIECES OF ROOF TO SAY"
    if not (o["either"] or o["told"][2] or o["told"][3]):
        return "NOT TOLD FROM RIGHT"
    up, out = "TOO TALL" if o["d0"] > 0 else "TOO LOW", "TOO WIDE" if o["r0"] > 0 else "TOO NARROW"; d, r = o["told"][:2]
    if d or r:                                                    # what is still wanted when the other is left free
        return ", and ".join((["TOO TALL" if o["d"] > 0 else "TOO LOW"] if d else []) + (["TOO WIDE" if o["r"] > 0 else "TOO NARROW"] if r else []))
    return up if o["height"] >= .95 else out if o["height"] <= .05 else f"{up} OR {out}: from where these pictures were taken the two cannot be told apart"


def agreed(o, k):
    """What a fit says AND says still were all the refused blocks something that stands (k: that fit): what hangs on them is not told"""
    v = word(o); has = lambda v: [x for x in ("TOO TALL", "TOO LOW", "TOO WIDE", "TOO NARROW") if x in v]; both = [x for x in has(v) if k is None or x in has(word(k))]; return v if not has(v) or " OR " in v and both else ", and ".join(both) if both else "NOT TOLD: it hangs on the blocks that were refused"  # noqa: E731


def ft(x):
    return f"{x * FT:+.1f}"


def feet(o, i, j):
    return f"{o[i] * FT:+.1f} ({o['lo'][j] * FT:+.1f} to {o['hi'][j] * FT:+.1f}){' AT THE END OF WHAT WAS TRIED' if o['edge'][j] else ''}"


def told(o):
    return "too few spots of sky by roofs to say" if o is None else f"{word(o)}: too tall by {feet(o, 'd0', 2)} ft with the rims left where they are; too wide by {feet(o, 'r0', 3)} with the height left; both at once {feet(o, 'd', 0)} and {feet(o, 'r', 1)}"


def stand(L, G, A, H, S, parts, K, nm, zone, say):
    """2. HOW TALL AND HOW WIDE THE ROOFS STAND -> dict; use: the roof that fits best (height, rims, part-filled cells) for part 4"""
    K = dict(K, right=A["roof"].right); P = H["pair"]; O = dict(lines=H["every"], heard=len(H["k"]), told=H["told"]); fit = lambda j=0, on=None, draws=None: fitted(S, H, j, K, on, draws); w = fit(); O["whole"] = w; sets = np.unique(P[:, 0] // 10 ** 6)  # noqa: E731
    if w is None:
        say(f"  {nm}: {H['every']:,} lines past its roofs, too few spots of sky from too few places to say how tall they stand."); return O
    m = w["miss"]; say(f"  {nm.upper()}, {H['every']:,} lines from {K['up']:.0f} degrees up that its roofs' height or rims could change ({pc(H['told'], 0)}% of them could be asked), {w['spots']:,} spots of {K['spot']:.0f} degrees from {w['tiles']} tiles, {w['pieces']} pieces of roof, {H['dist'] * FT:.0f} ft off on the average: {told(w)}.")
    say(f"    The miss a spot, points: as they stand {m[0]:.1f}; the height alone tried {m[2]:.1f}, the rims alone {m[3]:.1f}, both {m[1]:.1f}; the height does better than the rims in {pc(w['height'], 0)}% of the draws." + (f" Their part-filled cells: {'; '.join(f'{PARTS[q]} {w['part'][i]:.1f} (best in {pc(w['parts'][i], 0)}%)' for i, q in enumerate(parts))}." if len(parts) > 1 else " They have no part-filled cells."))
    O["reads"] = [fit(j) for j in range(len(READ))]; r = O["reads"]; say("    READ OTHERWISE, too tall by (the height alone) and too wide by (the rims alone), ft: " + "; ".join(f"{READ[j]} " + (f"{feet(r[j], 'd0', 2)}, {feet(r[j], 'r0', 3)}" if r[j] else "too few") for j in range(1, len(READ))) + "."); k = r[2]; v = O["says"] = agreed(w, k)
    if k is not None and abs(k["d0"] - w["d0"]) > .08:
        say(f"    Taken as something that stands, THE BLOCKS REFUSED FOR WHAT THEY SHOW (a pale roof, snow on it) move the height by {ft(k['d0'] - w['d0'])} ft and the rims by {ft(k['r0'] - w['r0'])}: the truth lies between the two, nearer to this one on made-up lots.")
    if v != word(w):
        say(f"    SO: {v}.")
    O["sets"] = {L["names"][int(s)]: fit(on=P[:, 0] // 10 ** 6 == s) for s in sets}
    for n, x in O["sets"].items():
        say(f"    by {n} alone: {told(x)}.")
    O["near"], O["far"] = fit(on=P[:, 2] == 1), fit(on=P[:, 2] == 0); say(f"    from nearer than {K['far'] * FT:.0f} ft: {told(O['near'])}."); say(f"    from farther: {told(O['far'])}.")
    lab = P[:, 1] % 1000; O["each"] = []
    for b in np.unique(lab[lab > 0]):                             # roof by roof, the height alone
        x = fitted(S, H, 0, {**K, "piece": 4 * K["piece"]}, lab == b, 60)
        if x is not None and x["tiles"] >= 6:
            k = np.flatnonzero(P[H["inv"][0][:H["n"][0]], 1] % 1000 == b); O["each"].append(dict(tall=x["d0"], sd=max(x["sd"][2], K["off"]), at=np.round(H["mid"][np.isin(H["at"][0], k)][:, :2].mean(0), 1).tolist()))
    if len(O["each"]) > 1:
        t = np.array([x["tall"] for x in O["each"]]); say(f"    Roof by roof ({len(t)} that enough places look at), too tall by {' / '.join(f'{x * FT:+.1f}' for x in np.percentile(t, (0, 25, 50, 75, 100)))} ft (the least, a quarter, the middle, three quarters, the most).")
    r_ = lambda v: float(RIMS[np.argmin(np.abs(RIMS - v))]); O["use"] = (w["d"], r_(-w["r"]), parts[int(np.argmin(w["part"]))]) if "OR" in v.split() or ", and" in v else (0., r_(-w["r0"]), parts[int(np.argmin(w["part"]))]) if v in ("TOO WIDE", "TOO NARROW") else (w["d0"], 0., parts[int(np.argmin(w["part"]))]); return O


# ---------------------------------------------------------------- 3. roofs by height; 4. how much shade it is

def total(A, C, fr, D, K, G, use=(0., 0., 0), start=None):
    """What a map stops along some lines, its roofs lowered by d, rimmed by r, and their part-filled cells as they are (0), moved with them (1) or gone (2)"""
    d, r, p = use; o = A["roof"].tau(C, fr, D, d, r, start); t = np.zeros(len(D))
    for a, up in (("plant", 0.), ("fix", 0.)) + ((("part", d if p == 1 else 0.),) if p < 2 else ()):
        TP.kernels()["taus"](np.ascontiguousarray(C + [0, 0, up]), fr, D, A[a], *TT.grid_of(G), K["start"] if start is None else start, t); o = o + t
    return o


def some(P, k):
    n = len(P["pic"]); return {a: v[k] if isinstance(v, np.ndarray) and len(v) == n and a != "line" else v for a, v in P.items()}


def weighed(L, G, R, zone, fold, K, lockbox, a, b, first, second, say):
    """Two maps' light on the very same patches: over all, and over those past roofs (`past` of their lines moved by the one or the other) -> dict"""
    n = len(R["v"]); tau = np.zeros((n, 2, 3), np.float32); tau[:, 0, 0], tau[:, 1, 0] = a, b; Q = {**R, "tau": tau, "hit": np.zeros((n, 2), bool), "stood": None, "leaf": None}; P = TG.patches(Q, L, G, zone, fold, K, float(K["size"]), lockbox); O = {}
    if len(P["pic"]) < 20:
        say(f"    {second} beside {first}: {len(P['pic'])} patches of sky, too few."); return O
    at = P["line"]; k = at >= 0; far = np.bincount(at[k], (R["v"] * (np.abs(np.exp(-a) - np.exp(-b)) > .1))[k], len(P["pic"])) / P["weight"]
    for nm, on in (("all patches", np.ones(len(far), bool)), ("those past roofs", far >= K["past"])):
        p = some(P, on)
        if on.sum() < 20:
            say(f"    {nm}: {int(on.sum())}, too few to tell anything by."); O[nm] = dict(n=int(on.sum())); continue
        B, x, y = TG.beside(p, 1, K), TG.one(p, 0, K), TG.one(p, 1, K); O[nm] = dict(n=int(on.sum()), pic=x["pic"], was=x["light"], now=y["light"], right=[float(B["right"][q]) for q in ("at", "lo", "hi")], shift=[float(B["shift"][q]) for q in ("at", "lo", "hi")], err=[x["mean_err"], y["mean_err"]], says=B["says"])
        say(f"    {nm}, {int(on.sum()):,}: the pictures' light {pc(x['pic'])}, {first} {pc(x['light'])}, {second} {pc(y['light'])} ({TG.three(B['shift'])}); off by {pc(x['mean_err'])} -> {pc(y['mean_err'])} points a patch; of the light it moves {pc(O[nm]['right'][0], 0)}% ({pc(O[nm]['right'][1], 0)} to {pc(O[nm]['right'][2], 0)}) goes the pictures' way: {B['says']}.")
    return O


def lawn(grid, G, foot):
    """Points on the lawn, by the grid's own word -> (n, 3), and how far each is from a roof; None where the grid says nothing of it"""
    from scipy import ndimage
    f = os.path.join(grid, "grid-lawn.u8")
    if not os.path.exists(f):
        return None
    k = np.flatnonzero((np.fromfile(f, np.uint8) > 0) & np.isfinite(G["ground"]).ravel() & ~foot.ravel())
    if len(k) < 20:
        return None
    k = k[:: max(1, len(k) // 3000)]; r, q = k // G["w"], k % G["w"]; return np.stack([G["east"][q], G["north"][r], G["ground"][r, q] + .1], 1), (ndimage.distance_transform_edt(~foot) * .5)[r, q]


def on_lawn(E, G, K, many, first, say, ways=np.arange(120., 241., 10.)):
    """THE SUN ON THE LAWN, the trees bare, from 27, 45 and 65 degrees up in the south, every map's beside the first's. many: [(name, map in its parts, use)] -> dict"""
    P, d = E; el, az, f = (x.ravel() for x in np.meshgrid(np.radians(TT.LAWN), np.radians(ways), np.arange(len(P)), indexing="ij")); D = np.ascontiguousarray(np.stack([np.cos(el) * np.sin(az), np.cos(el) * np.cos(az), np.sin(el)], 1)); T = [np.exp(-total(A, P, f.astype(np.int32), D, K, G, use, 0.)).reshape(len(TT.LAWN), len(ways), len(P)) for _, A, use in many]; near = d <= 20 / FT; O = {}; a = T[0].mean((1, 2)); O[first] = a.tolist()
    for (nm, _, _), t in zip(many[1:], T[1:]):
        m = np.abs(t - T[0]).mean(1); O[nm] = dict(sun=t.mean((1, 2)).tolist(), moved=(m >= .05).mean(1).tolist(), near=(m[:, near] >= .05).mean(1).tolist() if near.any() else None); o = O[nm]
        say(f"    THE SUN ON THE LAWN ({len(P):,} spots, {pc(near.mean(), 0)}% of them within 20 ft of a roof), {' / '.join(f'{x:.0f}' for x in TT.LAWN)} degrees up in the south: {first} {' / '.join(pc(x, 0) for x in a)}%, {nm} {' / '.join(pc(x, 0) for x in o['sun'])}%; moved by 5 points and more on {' / '.join(pc(x) for x in o['moved'])}% of the spots" + (f", on {' / '.join(pc(x, 0) for x in o['near'])}% of those by a roof" if o["near"] else "") + ".")
    return O


# ---------------------------------------------------------------- all of it

def judge(frames, grid, evidence, out, maps, twin_map=None, K=None, lockbox=False, anyway=False, say=print):
    """maps: [(name, light dir)] -> dict of everything told, written to out as json (private: it holds where each roof is)"""
    t0 = time.time(); K, G, L, zone, fold, M, stood, cols = ready(frames, grid, evidence, maps, twin_map, K, say, anyway); O = dict(v=1, knobs={a: v for a, v in K.items()}, lockbox=lockbox, maps={}); K["anyway"] = K["anyway"] or anyway
    names, mu, kind = TG.lay_out(M, G); R = TG.trace(L, G, mu, np.stack([alike(kind[:, i], mu[:, i]) for i in range(len(names))], 1).copy(order="C"), K); R["stood"] = None; roof = cols == IN_ROOF
    say(f"[{time.time() - t0:4.0f} s] THE MAP'S ROOFS BESIDE THE PICTURES' SKY: {len(L['C']):,} pictures of {len(L['names'])} {'captures' if L['twin'] else 'walks'}; {R['lines']:,} lines from {K['up']:.0f} degrees up, {pc(R['low'] / max(1, R['lines']), 0)}% begin outside the grid or leave it low, {pc(float((R['ask'] == 0).mean()) if len(R['ask']) else 0, 0)}% of the rest could be asked; {int(roof.sum()) / 4:,.0f} m2 of roof and {int((cols == LOW).sum()) / 4:,.0f} of low structures by the lidar's rule; the cameras taken to be out by {K['off'] * FT * 12:.1f} in and {K['aim']:.1f} degrees all the same way, whatever the draws say.")
    if not TT.together(R, L, G, zone, fold, K, say) and not K["anyway"]:
        raise SystemExit(1)
    if roof.sum() < 40:
        say("There is next to no roof on this lot by the lidar's rule: nothing to ask."); O.update(ok=True, s=time.time() - t0); TG.write(out, O); return O
    who = [(LIDAR, 1, *M[0])] + [(n, 0, n, m) for n, m in M]
    say("1. WHAT THE CELLS ARE, and what light they stop that the pictures let through.")
    for nm, i, n, m in who:
        O["maps"][nm] = dict(cells=cells_say(L, G, zone, fold, nm, m, i, cols, stood, K, lockbox, say))
    say(f"[{time.time() - t0:4.0f} s] 2. HOW TALL AND HOW WIDE THE ROOFS STAND: tried lower and higher by up to {K['most'] * FT:.1f} ft, their rims in and out by up to 3.3. + is too tall, too wide; - too low, too narrow. ROOFS THAT ARE RIGHT ASK FOR SOMETHING ALL THE SAME: metre cubes whose tops are right on the average for {ft(Cubes.right[2])} ft, roofs by height for {ft(Heights.right[2])}; the words are given only past that.")
    for nm, i, n, m in who:
        o = O["maps"][nm]; a, k = (m["bare"], m["kind"]) if i == 0 else (m["bare_lidar"], m["kind_lidar"]); forms = [("cubes", taken_apart(G, cols, a, k, K))] + ([("heights", taken_apart(G, cols, a, k, K, m["roofs"], m["roofs"]["left"][i]))] if m["roofs"] else []); o["A"] = dict(forms)
        for f, A in forms:
            H = heard(L, G, R, A, zone, fold, K, lockbox); parts = (0, 1, 2) if (A["part"] > 0).any() else (0,); o[f] = stand(L, G, A, H, tables(L, H, A, K, parts), parts, K, nm if f == "cubes" else f"{nm}, its roofs by height", zone, say) if len(H["k"]) > 50 else (say(f"  {nm}: {len(H['k'])} lines past its roofs, too few."), dict(whole=None))[1]
    D, fr = TP.ways(R, slice(None)), R["fr"]; every = lambda A, use=(0., 0., 0): total(A, L["C"], fr, D, K, G, use)  # noqa: E731
    if any(m["roofs"] for _, _, _, m in who):
        say(f"[{time.time() - t0:4.0f} s] 3. ROOFS BY HEIGHT beside the cubes, on the very same lines, from {K['up']:.0f} degrees up.")
        for nm, i, n, m in who:
            if m["roofs"]:
                o = O["maps"][nm]; say(f"  {nm}:"); o["by"] = weighed(L, G, R, zone, fold, K, lockbox, every(o["A"]["cubes"]), every(o["A"]["heights"]), "its cubes", "its roofs by height", say)
    say(f"[{time.time() - t0:4.0f} s] 4. HOW MUCH SHADE IT IS: the cubes' roofs made to fit the pictures best (fitted on these very pictures: how much, not whether).")
    for nm, i, n, m in who:
        o = O["maps"][nm]; A = o.pop("A"); use = o["cubes"].get("use"); E = lawn(grid, G, roof | A["cubes"]["foot"]); many = [("as they stand", A["cubes"], (0., 0., 0))]
        if use:
            say(f"  {nm}, its roofs {abs(use[0]) * FT:.1f} ft {'lower' if use[0] >= 0 else 'higher'}, their rims {'left' if use[1] == 0 else f'{abs(use[1]) * FT:.1f} ft ' + ('in' if use[1] < 0 else 'out')}, their part-filled cells {PARTS[use[2]]} ({o['cubes']['says']}):"); o["fits"] = weighed(L, G, R, zone, fold, K, lockbox, every(A["cubes"]), every(A["cubes"], use), "as they stand", "so moved", say); many.append(("so moved", A["cubes"], use))
        if "heights" in A:
            many.append(("by height", A["heights"], (0., 0., 0)))
        if E is None:
            say("    (the grid does not say where the lawn is: the light on it is not told)")
        elif len(many) > 1:
            o["lawn"] = on_lawn(E, G, K, many, "as they stand", say)
    O.update(ok=True, s=time.time() - t0); TG.write(out, O); say(f"[{O['s']:4.0f} s] told."); return O


# ---------------------------------------------------------------- made-up lots with a known truth

HOUSES = ((-12., 6., 20., 11., 7.5, 3.0, 5 / 12), (13., 9., -35., 9., 7., 5.3, 6 / 12), (4., -14., 65., 6.5, 6., 2.55, 4 / 12))      # middle (e, n), degrees turned, length, width, eaves' height, rise over run
OVER, SLAB = .45, .2                                           # m a roof reaches past its walls, and how thick it is


def _tilt(g, sd):
    x = np.radians(g.normal(size=3) * sd / math.sqrt(3)); a = np.linalg.norm(x) + 1e-12; k = x / a; Q = np.array([[0, -k[2], k[1]], [k[2], 0, -k[0]], [-k[1], k[0], 0]]); return np.eye(3) + math.sin(a) * Q + (1 - math.cos(a)) * Q @ Q


def _bodies(houses, at):
    """THE TRUTH: each house as three convex bodies (its walls up to the roof, and the roof's two halves as slabs that reach past them), as half spaces a e + b n + c h <= d -> (bodies, 7, 4)"""
    B = []
    for e, n, turn, l, w, eave, p in houses:
        c, s = math.cos(math.radians(turn)), math.sin(math.radians(turn)); u, v, o = np.array([c, s]), np.array([-s, c]), np.array([at[0] + e, at[1] + n]); half = lambda a, b, z, d: [*(a * u + b * v), z, d + (a * u + b * v) @ o + z * at[2]]; top = eave + p * w / 2      # noqa: E731, B023
        B.append([half(1, 0, 0, l / 2), half(-1, 0, 0, l / 2), half(0, 1, 0, w / 2), half(0, -1, 0, w / 2), half(0, p, 1, top - .02), half(0, -p, 1, top - .02), half(0, 0, -1, 1.)])
        for q in (1, -1):
            B.append([half(1, 0, 0, l / 2 + OVER), half(-1, 0, 0, l / 2 + OVER), half(0, q, 0, w / 2 + OVER), half(0, -q, 0, 0), half(0, q * p, 1, top), half(0, -q * p, -1, SLAB - top), half(0, 0, -1, 1.)])
    return np.array(B, float)


def _top(houses, at, E, N, wide=0.):
    """The roofs' own height at some places (NaN off them), pushed out by `wide` at the height of the nearest of it; and whether a place is within the walls"""
    H, inside = np.full(E.shape, np.nan), np.zeros(E.shape, bool)
    for e, n, turn, l, w, eave, p in houses:
        c, s = math.cos(math.radians(turn)), math.sin(math.radians(turn)); x, y = E - at[0] - e, N - at[1] - n; u, v = np.abs(c * x + s * y), np.abs(-s * x + c * y); a, b = l / 2 + OVER, w / 2 + OVER; k = np.hypot(np.maximum(u - a, 0), np.maximum(v - b, 0)) <= wide if wide > 0 else (u <= a + wide) & (v <= b + wide); H = np.where(k, at[2] + eave + p * (w / 2 - np.minimum(v, b)), H); inside |= (u <= l / 2) & (v <= w / 2)
    return H, inside


def _eyes():
    from numba import njit, prange

    @njit(parallel=True, cache=False)
    def eyes(C, R, f, h, w, sub, B, out):
        """Of each block of each picture, the share that no body stands before: sub x sub lines of sight a block"""
        for i in prange(len(C)):
            for y in range(h):
                for x in range(w):
                    n = 0
                    for q in range(sub * sub):
                        a, b = (x + (q % sub + .5) / sub - w / 2) / f, (y + (q // sub + .5) / sub - h / 2) / f; d0, d1, d2 = R[i, 0, 0] * a + R[i, 0, 1] * b + R[i, 0, 2], R[i, 1, 0] * a + R[i, 1, 1] * b + R[i, 1, 2], R[i, 2, 0] * a + R[i, 2, 1] * b + R[i, 2, 2]; met = d2 <= 0
                        for j in range(len(B)):
                            if met:
                                break
                            lo, hi = 0., 1e9
                            for m in range(B.shape[1]):
                                v = B[j, m, 0] * d0 + B[j, m, 1] * d1 + B[j, m, 2] * d2; r = B[j, m, 3] - B[j, m, 0] * C[i, 0] - B[j, m, 1] * C[i, 1] - B[j, m, 2] * C[i, 2]
                                if v > 1e-12:
                                    hi = min(hi, r / v)
                                elif v < -1e-12:
                                    lo = max(lo, r / v)
                                elif r < 0:
                                    hi = -1.
                                if lo >= hi:
                                    break
                            met = lo < hi
                        n += not met
                    out[i, y, x] = n / (sub * sub)
    return eyes


def _world(seed=1, n=200, houses=HOUSES, trees=11, away=(2.5, 16.), tools=None):
    """A made-up lot: three houses, trees beside, over and behind them, and n pictures of two captures from about them, block by block as they truly are (nothing wrong yet)"""
    g = np.random.default_rng(seed); at = np.array([221., 341., TG.GROUND]); G = dict(w=136, h=128, nz=14, z0=TG.GROUND - 1, dz=1.); G["east"], G["north"] = at[0] + (np.arange(136) - 67.5) * .5, at[1] - (np.arange(128) - 63.5) * .5; G["ground"] = np.full((128, 136), TG.GROUND); eyes, many = tools or (_eyes(), TT._snapper(TG._tools()[0])); wood = TG.wood(seed + 2); rods = []; B = _bodies(houses, at); E, N = np.meshgrid(G["east"], G["north"])
    off = lambda e, n: min(math.hypot(max(0, abs(math.cos(t) * (e - a) + math.sin(t) * (n - b)) - l / 2), max(0, abs(-math.sin(t) * (e - a) + math.cos(t) * (n - b)) - w / 2)) for a, b, t, l, w in ((a, b, math.radians(t), l, w) for a, b, t, l, w, _, _ in houses)); spot = lambda lo, hi: next((e, n) for e, n in zip(g.uniform(-27, 27, 9999), g.uniform(-26, 26, 9999)) if lo <= off(e, n) <= hi)  # noqa: E731
    for i in range(trees):                                        # tune_gap's bare trees, stood up on the map, 70% as tall: a third of them within reach of a roof
        t = wood[wood[:, 7] == i]; e, n_ = spot(*((1.5, 3.5) if i % 3 == 0 else (4, 25))); q = np.c_[t[:, [0, 2, 1, 3, 5, 4]] * .7, t[:, 6], t[:, 7]]; q[:, [0, 3]] += at[0] + e - t[0, 0] * .7; q[:, [1, 4]] += at[1] + n_ - t[0, 2] * .7; q[:, [2, 5]] += at[2]; rods.append(q)
    rods = np.concatenate(rods) if rods else np.zeros((1, 8)); C, R, S = [], [], np.arange(n) % 2
    for i in range(n):
        near = g.random() < .6 or away[1] <= 6; e, m = spot(*((away[0], 6.) if near else (6., away[1]))); a = min(houses, key=lambda x: math.hypot(x[0] - e, x[1] - m) + 6 * g.random()) if g.random() < .75 else (g.uniform(-25, 25), g.uniform(-25, 25)); yaw, up = math.atan2(a[1] - m, a[0] - e) + g.normal() * .45, math.radians(g.uniform(20, 48)); d = np.array([math.cos(yaw) * math.cos(up), math.sin(yaw) * math.cos(up), math.sin(up)]); r = np.cross(d, [0, 0, 1]); r /= np.linalg.norm(r); C.append(at + [e, m, 1.55 + g.normal() * .1]); R.append(np.stack([r, np.cross(d, r), d], 1))
    C, R = np.array(C), np.array(R); ny, nx, f = 80, 60, 229 / 4; roof = np.zeros((n, ny, nx), np.float32); eyes(C, R, f, ny, nx, 5, B, roof); bare = many(rods[:, :3].copy(), rods[:, 3:6].copy(), rods[:, 6].copy(), C, R, 229., 240, 320, 4) if trees else np.ones_like(roof); mu = TG.cells_of(rods, np.eye(4), G) if trees else np.zeros((128, 136, 14)); return dict(at=at, G=G, houses=houses, B=B, E=E, N=N, C=C, R=R, S=S, f=f, roof=roof, bare=bare, mu=mu, g=g, eyes=eyes, many=many)


def _spoil(Y, seed=5, shift=2.5, turn=.35, each=(1., .3), wrong=.06, pale=None, noise=.03, one_way=0):
    """The pictures as the tools would give them: each capture laid `shift` in and `turn` degrees off, each picture a little more; a reading 3 points off; one block in ten not told; along a roof's edge `wrong` of the blocks named sky and as many named none (one_way 1: only sky, -1: only none).
    pale: "metal" or "snow": the blocks that show such a roof as tune_sky_modal's own reader takes them (the head's table): refused so often, by how far they lie from the sky, and where they are not refused read as part light, as they are under a grey sky"""
    from scipy import ndimage
    g = np.random.default_rng(seed); n = len(Y["C"]); T = Y["roof"] * Y["bare"]; lit = T + g.normal(size=T.shape) * noise; ask = np.zeros(T.shape, np.uint8); blob = lambda s: ndimage.gaussian_filter(g.normal(size=(n, *T.shape[1:])), (0, s, s)); share = lambda a, k, q: (a > np.quantile(a[k], 1 - q)) & k if k.any() and q > 0 else np.zeros(a.shape, bool); ask[share(blob(4), np.ones(T.shape, bool), .1)] = 2  # noqa: E731
    solid = Y["roof"] < .5; off = np.stack([ndimage.distance_transform_edt(x) if x.any() and not x.all() else np.full(x.shape, 99.) for x in solid]); by = np.stack([ndimage.distance_transform_edt(~x) if x.any() else np.full(x.shape, 99.) for x in solid])
    if pale:
        q = dict(metal=(.30, .48, .67, .98), snow=(.80, .72, .67, .98))[pale]; b = blob(1.5); edge = (Y["roof"] > .05) & (Y["roof"] < .95)
        for k, x in ((edge, q[0]), (~edge & solid & (off < 2.6), q[1]), (~edge & solid & (off >= 2.6) & (off < 6), q[2]), (~edge & solid & (off >= 6), q[3])):
            ask[share(b, k, x)] = 3
        lit = np.where(ask == 3, .9, lit + .15 * (1 - Y["roof"]) * Y["bare"])
    if wrong:
        b = blob(1.); sky, none = share(b, solid & (off < 3), wrong), share(-b, ~solid & (by < 3), wrong)
        if one_way >= 0:
            lit[sky] = .95
        if one_way <= 0:
            lit[none] = .05
    tilt = [_tilt(g, turn) for _ in (0, 1)]; way = g.uniform(0, 2 * math.pi, 2); put = np.array([[math.cos(a) * .85, math.sin(a) * .85, .5 * (1, -1)[int(g.random() < .5)]] for a in way]) * shift * .0254; C = Y["C"] + put[Y["S"]] + g.normal(size=(n, 3)) * each[0] * .0254 / math.sqrt(3); R = np.array([tilt[s] @ _tilt(g, each[1]) @ r for s, r in zip(Y["S"], Y["R"])]); one_ = np.ones(n); ny, nx = T.shape[1:]
    return dict(C=C, R=R, f=one_ * Y["f"], cx=one_ * nx / 2, cy=one_ * ny / 2, h=np.full(n, ny), w=np.full(n, nx), off=np.arange(n) * ny * nx, px=np.round(np.clip(T * .95, 0, 1).ravel() * 250).astype(np.uint8), lit=np.round(np.clip(lit, 0, 1).ravel() * 250).astype(np.uint8), ask=ask.ravel(), set=Y["S"], names=["the locked walk", "the second capture"], twin=True, burnt=0, M=np.eye(4), lost=None)


def _map(Y, up=0., wide=0., how="nearest", rim=0., trees=1., seed=7):
    """The shade map's cubes of the lot, by metre columns: each roof's top (up m too tall, its outline `wide` m too wide) to the NEAREST whole layer, or whatever layer it ENTERS ("enters": canopy.js); solid to the ground within the walls and under the eaves' cube open air ("nearest") or solid too ("enters");
    rim: a ring of part-filled cells of so much a metre round it, a metre wide, of columns no rule names; the trees as a lidar gives them -> read_light's own, the columns' kinds, and by how much its tops are too tall, m, by plain arithmetic: over all its columns, and along the outline"""
    from scipy import ndimage
    G = Y["G"]; h, w, nz = G["h"], G["w"], G["nz"]; ez, nn = Y["E"].reshape(h // 2, 2, w // 2, 2).mean((1, 3)), Y["N"].reshape(h // 2, 2, w // 2, 2).mean((1, 3)); H, _ = _top(Y["houses"], Y["at"], ez, nn, wide); true, inside = _top(Y["houses"], Y["at"], ez, nn); on = np.isfinite(H); x = (np.nan_to_num(H) + up - G["z0"]) / G["dz"]; top = np.where(on, (np.floor(x + .5) if how == "nearest" else np.floor(x) + 1), 0).astype(int); l = np.arange(nz); wall = inside | (how != "nearest"); solid = on[..., None] & (l < top[..., None]) & (wall[..., None] | (l == top[..., None] - 1))
    err = (G["z0"] + top * G["dz"] - H)[on]; edge = on & ~ndimage.binary_erosion(on); mu = TP._flown(Y["mu"] * trees, np.random.default_rng(seed))[::2, ::2] if trees else np.zeros(solid.shape); mu = np.where(l < top[..., None], 0, mu); kind = np.where(on, 1, np.where((mu > 0).any(2), 2, 0)); mu = np.where(solid, HARD, mu); k = np.where(solid, TG.BUILT, np.where(mu > 0, TG.OURS, 0))
    if rim:
        d, at = ndimage.distance_transform_edt(~on, return_indices=True); ring = (d > 0) & (d < 1.5); t = top[at[0], at[1]]; part = ring[..., None] & (l == t[..., None] - 1) & ~solid; mu = np.where(part, rim, mu); k = np.where(part, TG.OURS, k); kind = np.where(ring, 0, kind)
    big = lambda a: np.repeat(np.repeat(a, 2, 0), 2, 1); m, q = big(mu).astype(np.float32).ravel(), big(k).astype(np.uint8).ravel(); return dict(bare=m, bare_lidar=m.copy(), kind=q, kind_lidar=q.copy(), leafs=big(np.where(kind == 2, 1, 0)).astype(np.uint8).ravel(), info={}), big(kind), (float(err.mean()), float((G["z0"] + top * G["dz"] - H)[edge].mean()))  # noqa: E731


def _balance(Y, m=None, roofs=None):
    """BY HOW MUCH A MAP'S ROOFS ARE TOO TALL IN THE LIGHT, by a road that has nothing in common with the tool's: 3,000 lines from about the houses, true ones by arithmetic on the houses' planes, the map's by steps of 2 in through its built cells (or its roofs by height), lowered bit by bit until as much light passes the one as
    the other -> m; and the lines (C, D), and what stops each in the map as it stands"""
    g = np.random.default_rng(4); G = Y["G"]; h = np.array(Y["houses"]); i = g.integers(0, len(h), 3000); a = g.uniform(0, 2 * math.pi, 3000); q = h[i, 3] / 2 + g.uniform(2, 9, 3000); C = Y["at"] + np.stack([h[i, 0] + q * np.cos(a), h[i, 1] + q * np.sin(a), np.full(3000, 1.55)], 1); a = a + math.pi + g.normal(size=3000) * .5; el = np.radians(g.uniform(17, 50, 3000)); D = np.stack([np.cos(el) * np.cos(a), np.cos(el) * np.sin(a), np.sin(el)], 1)
    R = np.zeros((3000, 3, 3)); R[:, :, 2] = D; out = np.zeros((3000, 1, 1), np.float32); Y["eyes"](C, R, 1., 1, 1, 1, Y["B"], out); X = C[:, None] + D[:, None] * np.arange(1, 32, .05)[None, :, None]; c, r, z = np.floor((X[..., 0] - G["east"][0]) * 2 + .5).astype(int), np.floor((G["north"][0] - X[..., 1]) * 2 + .5).astype(int), X[..., 2]; ok = (c >= 0) & (r >= 0) & (c < G["w"]) & (r < G["h"]); col = np.where(ok, r * G["w"] + c, 0); d_ = np.arange(-1., 1.51, .125); e = []; now = None
    for d in d_:
        if roofs is None:
            l = np.floor((z + d - G["z0"]) / G["dz"]).astype(int); T = np.exp(-.05 * (np.where(m["kind"] == TG.BUILT, m["bare"], 0)[col * G["nz"] + np.clip(l, 0, G["nz"] - 1)] * (ok & (l >= 0) & (l < G["nz"]))).sum(1))
        else:
            H = np.nan_to_num(roofs[0].astype(float), nan=-1e9)[col]; T = 1. - (ok & (z + d < H) & ((roofs[1][col] == 1) | (z + d > H - .3))).any(1)
        now = T if d == 0 else now; e.append(float((T - out[:, 0, 0]).mean()))
    return float(np.interp(0, e, d_)), (C, D), now, out[:, 0, 0]


def _heights(Y, up=0., wide=0.):
    """The same roofs by height, in the common form: exact, or wrong by so much"""
    H, inside = _top(Y["houses"], Y["at"], Y["E"], Y["N"], wide); return (H + up).astype("<f4").ravel(), (inside & np.isfinite(H)).astype(np.uint8).ravel()


def _disk(d, Y, L, maps, twin=True):
    """All of it as the other tools write it -> main's words"""
    import tune_evidence as TE
    G = Y["G"]; h, w = G["h"], G["w"]; s = 1.04; M = np.eye(4); M[:3, :3] = np.array([[.8, -.6, 0], [.6, .8, 0], [0, 0, 1.]]) @ np.array([[1., 0, 0], [0, 0, -1], [0, 1, 0]]) * s; M[:3, 3] = [*Y["at"][:2], TG.GROUND]; [os.makedirs(f"{d}/{x}", exist_ok=True) for x in ("grid", "ev")]; json.dump(dict(w=w, h=h, nz=G["nz"], z0=G["z0"], dz=G["dz"]), open(f"{d}/grid/grid.json", "w")); [G[a].astype("<f4").tofile(f"{d}/grid/grid-{a}.f32") for a in ("east", "north", "ground")]
    X = np.stack([Y["E"], Y["N"], G["ground"], np.ones_like(Y["E"])], -1).reshape(-1, 4) @ np.linalg.inv(M).T; zone, fold = TE.fold_of(X[:, 0], X[:, 2])[:2]; zone.astype("<u2").tofile(f"{d}/ev/ev-zone.u16"); fold.astype(np.uint8).tofile(f"{d}/ev/ev-fold.u8"); np.zeros(h * w * G["nz"], np.uint8).tofile(f"{d}/ev/ev-verdict.u8"); json.dump(dict(M=M.ravel().tolist(), ok=True, sd=dict(shift_m=.03, height_m=.02, turn_deg=.1, tilt_deg=.05)), open(f"{d}/map.json", "w")); true, _ = _top(Y["houses"], Y["at"], Y["E"], Y["N"]); (~np.isfinite(true)).astype(np.uint8).tofile(f"{d}/grid/grid-lawn.u8")
    TP._file(L, f"{d}/frames.npz", M if twin else None); words = [f"{d}/frames.npz", f"{d}/grid", f"{d}/ev" if twin else "-", f"{d}/out.json"]
    for nm, (m, cols, *_), roofs in maps:
        os.makedirs(f"{d}/{nm}", exist_ok=True); json.dump(dict(w=w, h=h, nz=G["nz"], z0=G["z0"], dz=G["dz"]), open(f"{d}/{nm}/light.json", "w")); [m[k].tofile(f"{d}/{nm}/light-{f}") for k, f in (("bare", "fused-bare.f32"), ("bare_lidar", "lidar-bare.f32"), ("kind", "fused-kind.u8"), ("kind_lidar", "lidar-kind.u8"), ("leafs", "leafs.u8"))]; tree = np.repeat(m["leafs"] == 1, G["nz"]); [(m[a] * np.where(tree, 3, 1)).astype("<f4").tofile(f"{d}/{nm}/light-{b}-leaf.f32") for a, b in (("bare", "fused"), ("bare_lidar", "lidar"))]; TP._model_file(f"{d}/grid/grid-model.bin", cols[::2, ::2], np.zeros(cols[::2, ::2].shape)); words += ["--map", nm, f"{d}/{nm}"]
        if roofs is not None:
            roofs[0].tofile(f"{d}/{nm}/light-roofs.f32"); roofs[1].tofile(f"{d}/{nm}/light-roofs-under.u8")
    return words + (["--twin-map", f"{d}/map.json"] if twin else [])


def _asks(Y, L, one_, K, roofs=None, say=lambda x: None, i=0, part=True):
    """2 alone, of a made-up map, with nothing written: what `stand` says"""
    m, cols = one_[:2]; G = Y["G"]; L = TG.placed(L, K); zone, fold = TG.tiles_of(G, {"twin": False}, None); mu, kind = m["bare"], m["kind"]; two = lambda a: np.ascontiguousarray(np.stack([a, a], 1)); R = TG.trace(L, G, two(mu), two(alike(kind, mu)), K); R["stood"] = None  # noqa: E731
    if roofs is not None:
        H = roofs[0].astype(float); A = taken_apart(G, cols, mu, kind, K, dict(H=H, under=roofs[1]), 1. - own_cubes(H, kind, np.repeat(m["leafs"] != 1, G["nz"]), G))
    else:
        A = taken_apart(G, cols, mu, kind, K)
    H = heard(L, G, R, A, zone, fold, K, False); parts = (0, 1, 2) if part and (A["part"] > 0).any() else (0,); return stand(L, G, A, H, tables(L, H, A, K, parts), parts, K, "it", zone, say), H, A


def selftest(say=print):
    import shutil
    import tempfile

    import numba
    from scipy import ndimage
    t0 = time.time(); clock = lambda: f"[{time.time() - t0:3.0f} s]"; K = {**TG.KNOBS, **TT.KNOBS, **TP.KNOBS, "common": 0, **KNOBS, "draws": 60, "lines": 30000}; numba.set_num_threads(max(1, min(4, numba.config.NUMBA_NUM_THREADS))); g = np.random.default_rng(3); Y = _world(3); G, nz = Y["G"], Y["G"]["nz"]; L = _spoil(Y); lines, hush = [], (lambda x: None); keep = lambda x: (lines.append(x), say("    " + x))[0];  # noqa: E731
    say(f"{clock()} a made-up lot: 3 houses (one of two storeys), {len(np.unique(L['set']))} captures of {len(L['C']) // 2} pictures each, 11 bare trees, 4 of them within reach of a roof")

    # ---- THE KERNEL FOR ROOFS BY HEIGHT, against steps of 2 in, and the houses' own planes
    exact, tall, wide = _heights(Y), _heights(Y, .5), _heights(Y, 0, .5); foot = lambda h: np.isfinite(h[0]).reshape(Y["E"].shape); by = lambda h, C, D, **k: np.exp(-Heights(h[0].astype(float), h[1], foot(h), G, K).tau(C, np.arange(len(C), dtype=np.int32), np.ascontiguousarray(D), **k))      # noqa: E731
    def stopped():
        b, (C, D), now, true = _balance(Y, roofs=exact); t = by(exact, C, D); return float((np.abs(t - now) > .5).mean()), float((np.abs(t - true) > .5).mean()), b
    a, b, c = stopped(); assert a < .005 and b < .02 and abs(c) < .12, ("roofs by height do not stop the lines they should", a, b, c); say(f"{clock()} 3,000 lines past roofs by height: {pc(a, 2)}% are stopped otherwise than by a slow walk along them, {pc(b)}% otherwise than by the houses themselves (half-metre squares)")

    # ---- A ROOF LOWERED IS ITS CUBES MOVED; the rims in and out; the squared misses by hand; the common form; the sorts
    m, cols, _ = _map(Y, how="enters", rim=1.2); A = taken_apart(G, cols, m["bare"], m["kind"], K); L_ = TG.placed(L, K); zone, fold = TG.tiles_of(G, {"twin": False}, None); two = lambda a: np.ascontiguousarray(np.stack([a, a], 1)); R = TG.trace(L_, G, two(m["bare"]), two(alike(m["kind"], m["bare"])), K); K1 = {**K, "lines": 6000}; H = heard(L_, G, R, A, zone, fold, K1, False); T = tables(L_, H, A, K1, (0, 1, 2)); down = lambda a: np.concatenate([a.reshape(-1, nz)[:, 1:], np.zeros((a.size // nz, 1), np.float32)], 1).ravel()      # noqa: E731
    low = dict(A, roof=Cubes(down(A["roof"].a.ravel()), A["foot"], G, K)); x = np.zeros(len(H["D"])); TP.kernels()["taus"](np.ascontiguousarray(L_["C"]), H["fr"], H["D"], np.ascontiguousarray(down(A["part"])), *TT.grid_of(G), K["start"], x); S = tables(L_, {**H, "tau": {**H["tau"], "part": x}}, low, K1, (0,)); d_ = moved(K); at0, at1, r0 = int(np.argmin(abs(d_))), int(np.argmin(abs(d_ - 1.))), int(np.argmin(abs(RIMS))); assert np.allclose(S[:, :, at0, r0, 0], T[:, :, at1, r0, 1], atol=2e-3, rtol=1e-3) and not np.allclose(S[:, :, at0, r0, 0], T[:, :, at0, r0, 1], atol=.1), "a roof lowered by a layer is not its cubes moved by one"
    o, k = np.exp(-A["roof"].tau(L_["C"], H["fr"], H["D"], .5, -.5) - H["tau"]["fix"] - H["tau"]["part"] - 1.6 * H["tau"]["plant"]), H["at"][0] >= 0; e = np.bincount(H["at"][0][k], H["u"][0][k] * o[k], H["n"][0]) - H["y"][0][:H["n"][0]]; due = np.bincount(H["inv"][0][:H["n"][0]], H["w"][0][:H["n"][0]] * e * e, len(H["pair"])); got = T[:, 0, int(np.argmin(abs(d_ - .5))), 1, 0, 3]; assert np.allclose(due, got, atol=1e-3), "the squared misses are summed wrong"
    x = ndimage.gaussian_filter(g.random((40, 40)), 2) > .5; cross = ndimage.generate_binary_structure(2, 1); keep_, take = rimmed(x, x, .5); assert np.array_equal(rimmed(x, x, -.5)[0], ndimage.binary_erosion(x, cross, border_value=0)) and np.array_equal(take.reshape(x.shape) >= 0, ndimage.binary_dilation(x, cross) & ~x) and x.ravel()[take[take >= 0]].all(), "the rims are not moved by what they should be"
    kind = np.array([TG.BUILT, TG.PART, TG.OURS, TG.OURS, TG.OURS, 0, 0, 0], np.uint8); toy = lambda h, *a: own_cubes(np.array([h] + [np.nan] * 15), np.tile(kind, 16), np.tile(np.array(a, bool), 16), dict(z0=49., dz=1., nz=8, h=4, w=4)).reshape(16, 8); off = toy(52.5, 1, 1, 1, 0, 1, 1, 1, 1); assert off[[0, 1, 4, 5]].tolist() == [[True] * 3 + [False] * 5] * 4 and off.sum() == 12 and toy(54.5, *[1] * 8)[0].tolist() == [True] * 5 + [False] * 3, ("the common form", off)
    code, names = sorts(G, cols, m["bare"], m["kind"]); n = np.bincount(code[code >= 0], minlength=len(names)); on = cols.ravel() == IN_ROOF; top_ = (m["kind"].reshape(-1, nz) == TG.BUILT).sum(1); ring = ((np.repeat(cols.ravel(), nz) == 0) & (m["kind"] == TG.OURS)).sum(); assert n[0] + n[1] == on.sum() and n[1] <= 8 and n[0] + n[4] == top_.sum() and n[9] + n[11] == ring and n[-3] == ((m["kind"] == TG.OURS) & (np.repeat(cols.ravel(), nz) == 2)).sum() and n.sum() == ((m["bare"] > 0)).sum(), ("the sorts of cells", dict(zip(names, n)), ring)
    say(f"{clock()} a roof lowered is its cubes moved by a layer; the squared misses are those summed by hand; the common form and the sorts of cells are as they are written")

    # ---- HOW TALL AND HOW WIDE: maps wrong by a known much, cameras 2.5 in and .35 degrees off, 6 in 100 blocks along the roofs misnamed each way
    right = _map(Y); MAPS = {"tops right on the average": (right, None, "NOT TOLD FROM RIGHT"), "1.6 ft too tall": (_map(Y, up=.5), None, "TOO TALL"), "any layer the roof enters (canopy.js)": (_map(Y, how="enters"), None, "TOO TALL"), "that, with a ring of part-filled cells": (_map(Y, how="enters", rim=1.2), None, "TOO TALL"), "1.6 ft too wide": (_map(Y, wide=.5), None, "TOO WIDE"),
                            "BY HEIGHT, right": (right, exact, "NOT TOLD FROM RIGHT"), "BY HEIGHT, 1.6 ft too tall": (right, tall, "TOO TALL"), "BY HEIGHT, 1.6 ft too wide": (right, wide, "TOO WIDE")}; O = {}

    def fine(nm, L=L, part=True):
        a, h, says = MAPS[nm]; o = _asks(Y, L, a, K, h, part=part)[0]; O[nm] = o; w = o["whole"]; b = _balance(Y, a[0], h)[0]; o["due"] = b; out = "wide" in nm; return says in (o["says"], o["says"].split(", and ")[-1]) and (out or w["lo"][2] <= b <= w["hi"][2] and abs(w["d0"] - b) < .25) and (not out or w["lo"][1] <= .5 <= w["hi"][1])
    for nm in MAPS:
        ok = fine(nm); o = O[nm]; w = o["whole"]; say(f"{clock()} {nm}: {o['says']}; too tall by {ft(w['d0'])} ({ft(w['lo'][2])} to {ft(w['hi'][2])}), {ft(o['due'])} by the light of 3,000 lines counted another way; both at once {ft(w['d'])} and too wide by {ft(w['r'])}; miss {w['miss'][0]:.1f} -> {w['miss'][1]:.1f}; near / far {ft(o['near']['d0'])} / {ft(o['far']['d0'])}"); assert ok, (nm, o["says"], w, o["due"])
    w = O["that, with a ring of part-filled cells"]["whole"]; assert w["part"][0] > w["part"][2] + 5, "a ring of part-filled cells that is not there is not asked away"
    for nm, kw in (("each capture 4 in and .5 degrees off", dict(shift=4, turn=.5, seed=6)), ("15 in 100 along the roofs named sky", dict(wrong=.15, one_way=1)), ("15 in 100 named none", dict(wrong=.15, one_way=-1)), ("a pale metal roof, half its blocks refused", dict(pale="metal")), ("snow on it", dict(pale="snow"))):
        P = _spoil(Y, **kw); a, b = (_asks(Y, P, *MAPS[x][:1], K, MAPS[x][1])[0] for x in ("tops right on the average", "BY HEIGHT, 1.6 ft too tall")); say(f"{clock()} {nm}: the right one {ft(a['whole']['d0'])} ({a['says']}), were the refused blocks something that stands {ft(a['reads'][2]['d0'])}; the tall one {ft(b['whole']['d0'])} ({b['says']}), {ft(b['reads'][2]['d0'])}"); assert "TOO TALL" in b["says"] and a["says"].startswith("NOT TOLD") and abs(b["whole"]["d0"] - .5) < .35 and a["whole"]["d0"] < .5 and a["reads"][2]["d0"] <= a["whole"]["d0"] + .03, (nm, a["whole"], b["whole"])
    b = ndimage.gaussian_filter(g.normal(size=Y["roof"].shape), (0, 5, 5)).ravel(); P = dict(L, C=L["C"] - [0, 0, .1], ask=np.where(b > np.quantile(b, .6), 2, L["ask"]).astype(np.uint8)); a, b = (_asks(Y, P, *MAPS[x][:1], K, MAPS[x][1])[0] for x in ("tops right on the average", "BY HEIGHT, 1.6 ft too tall")); say(f"{clock()} every camera 4 in low, 40 in 100 blocks refused for their distance from any sky: the right one {ft(a['whole']['d0'])} ({a['says']}); the tall one {ft(b['whole']['d0'])} ({b['says']})"); assert a["says"] == "NOT TOLD FROM RIGHT" and "TOO TALL" in b["says"], (a["whole"], b["whole"])
    away = _world(3, tools=(Y["eyes"], Y["many"]), trees=0, n=60); o = _asks(away, _spoil(away), _map(away), K, _heights(away))[0]; assert o["says"] == "NOT TOLD FROM RIGHT", o["says"]

    # ---- FAULTS PUT IN ON PURPOSE: each must make one of the checks above fail
    space = globals(); snow = _spoil(Y, pale="snow"); tau, rim_, read, apart, tops_ = Cubes.tau, rimmed, heard, taken_apart, Heights.first; caught = []

    def bright(L, G, R, *a):                                      # the refused blocks heard as if they had been asked
        return read(L, G, {**R, "ask": np.where(np.isin(R["ask"], (2, 3, 4)), 0, R["ask"])}, *a)
    slow = lambda: (lambda s: s[0] < .005 and s[1] < .02)(stopped())  # noqa: E731
    for nm, put, check in (("the roofs moved up where they are said to be lowered", lambda: setattr(Cubes, "tau", lambda s, C, fr, D, d=0., r=0., start=None: tau(s, C, fr, D, -d, r, start)), lambda: fine("1.6 ft too tall")), ("the rims pulled in where they are said to be pushed out", lambda: space.update(rimmed=lambda f, h, r: rim_(f, h, -r)), lambda: fine("BY HEIGHT, 1.6 ft too wide")),
                           ("the blocks that were refused heard as they were read", lambda: space.update(heard=bright), lambda: _asks(Y, snow, right, K)[0]["says"].startswith("NOT TOLD")), ("the trees left out", lambda: space.update(taken_apart=lambda *a, **k: (lambda A: dict(A, plant=0 * A["plant"], part=0 * A["part"]))(apart(*a, **k))), lambda: _asks(Y, L, right, K, exact)[0]["whole"]["miss"][0] < 21),
                           ("the overhang closed down to the grass", lambda: setattr(Heights, "first", lambda s, *a, **k: (setattr(s, "u", np.ones_like(s.u)), tops_(s, *a, **k))[1]), slow), ("the walls under a roof by height left open", lambda: setattr(Heights, "first", lambda s, *a, **k: (setattr(s, "u", np.zeros_like(s.u)), tops_(s, *a, **k))[1]), slow), ("the cubes under a roof by height still stopping light", lambda: space.update(taken_apart=lambda *a: apart(*a[:-1], 0 * a[-1] + 1) if len(a) > 6 else apart(*a)), lambda: _asks(Y, L, MAPS["any layer the roof enters (canopy.js)"][0], K, exact)[0]["whole"]["miss"][0] < 21)):
        was = check(); put(); bad = check(); Cubes.tau, Heights.first = tau, tops_; space.update(rimmed=rim_, heard=read, taken_apart=apart); caught.append(was and not bad); say(f"{clock()} {nm}: {'caught' if was and not bad else 'NOT CAUGHT' if was else 'THE CHECK FAILS WITHOUT IT'}")
    assert all(caught), "a fault put in on purpose goes unseen"

    # ---- FROM FILES TO FILES
    d = tempfile.mkdtemp(prefix="tune-roof-")
    try:
        cubes = MAPS["that, with a ring of part-filled cells"][0]; o = main([*_disk(d, Y, L, [("cubes", cubes, exact), ("too-tall", cubes, _heights(Y, 1.))]), "--draws", "60", "--lines", "30000", "--lockbox"], keep); M = o["maps"]; a, b = M["cubes"], M["too-tall"]; c = a["cells"]; ring = [i for i, x in enumerate(c["names"]) if "no rule names" in x and "part" in x or x.startswith("the same") and "part" in x]
        assert json.load(open(f"{d}/out.json"))["ok"] and c["who"]["phantom"][ring].sum() > .85 * c["who"]["phantom"].sum() and c["all"]["phantom"][0] > .1 * c["all"]["phantom"].sum() and a["cubes"]["says"] == "TOO TALL" and a["cubes"]["use"][2] in (1, 2) and a["heights"]["says"] == "NOT TOLD FROM RIGHT" and b["heights"]["says"] == "TOO TALL", (a["cubes"]["says"], a["heights"]["says"], b["heights"]["says"])
        assert a["by"]["those past roofs"]["says"].startswith("NEARER") and a["by"]["those past roofs"]["right"][0] > .85 and b["by"]["those past roofs"]["right"][0] < a["by"]["those past roofs"]["right"][0] - .1 and a["fits"]["all patches"]["now"] > a["fits"]["all patches"]["was"] + .01, (a["by"], b["by"])
        P, D_ = lawn(f"{d}/grid", G, foot(exact) | (cols == IN_ROOF)); P = P[D_ <= 20 / FT][:600]; err = {}; ways_ = [(e, z) for e in TT.LAWN for z in range(120, 241, 20)]; D = np.array([[math.cos(math.radians(e)) * math.sin(math.radians(z)), math.cos(math.radians(e)) * math.cos(math.radians(z)), math.sin(math.radians(e))] for e, z in ways_]); C, D = np.repeat(P, len(D), 0), np.tile(D, (len(P), 1)); Q = np.zeros((len(C), 3, 3)); Q[:, :, 2] = D; true = np.zeros((len(C), 1, 1), np.float32); Y["eyes"](C, Q, 1., 1, 1, 1, Y["B"], true); bare = lambda *x: dict(taken_apart(G, cols, cubes[0]["bare"], cubes[0]["kind"], K, *x), plant=np.zeros(cols.size * nz, np.float32)); hh = dict(H=exact[0].astype(float), under=exact[1]); fr = np.arange(len(C), dtype=np.int32)      # noqa: E731
        for nm, A, use in (("the cubes as they stand", bare(), (0., 0., 0)), ("the cubes made to fit the pictures", bare(), a["cubes"]["use"]), ("the roofs by height", bare(hh, 1. - own_cubes(hh["H"], cubes[0]["kind"], np.repeat(cubes[0]["leafs"] != 1, nz), G)), (0., 0., 2))):
            err[nm] = float(np.abs(np.exp(-total(A, C, fr, D, K, G, use, 0.)) - true[:, 0, 0]).mean())
        say(f"{clock()} the sun on the lawn within 20 ft of a house, beside what the houses' own planes let through, the trees left out: wrong by " + ", ".join(f"{pc(v)}% ({nm})" for nm, v in err.items())); x = list(err.values()); assert x[2] < .5 * x[0] and x[1] < x[0], err
        o = main([*_disk(d, Y, _spoil(Y, seed=9), [("right", right, None)], twin=False), "--draws", "60", "--lines", "30000", "--lockbox"], lines.append); assert o["maps"]["right"]["cubes"]["says"] == "NOT TOLD FROM RIGHT" and "lawn" in o["maps"]["right"] and any("of 2 walks" in x or " walks;" in x for x in lines), o["maps"]["right"]["cubes"]["says"]
        o = main([*_disk(d, Y, L, [("wide", MAPS["1.6 ft too wide"][0], wide)]), "--draws", "60", "--lines", "30000", "--lockbox"], lines.append)["maps"]["wide"]; say(f"{clock()} from files: the right map by two walks' photos and no twin, NOT TOLD FROM RIGHT; the one too wide: {o['cubes']['says']}, and by height {o['heights']['says']}"); assert o["cubes"]["says"] == o["heights"]["says"] == "TOO WIDE", (o["cubes"]["says"], o["heights"]["says"])
        assert all(len(x) < 890 for x in lines) and not any(w in x.lower().replace(",", " ").split() for w in ("north", "east", "west") for x in lines), ("a line too long for the log, or one that names a direction", max(map(len, lines)))
        say(f"tune_roof: ok ({time.time() - t0:.0f} s)")
    finally:
        shutil.rmtree(d, ignore_errors=True)


# ---------------------------------------------------------------- called by hand or by a workflow

USAGE = "tune_roof: <skyframes.npz | gapphotos.npz> <grid dir> <evidence dir, or -> <out.json> --map <name> <light dir> [--map ..] [--twin-map <json>] [--lockbox] [--anyway] [--<knob> <v>] | --selftest"


def main(a, say=print):
    if a[:1] == ["--selftest"]:
        selftest(say); return dict(ok=True)
    rest, maps, K, kv, i, all_ = [], [], {}, {}, 0, {**TG.KNOBS, **TT.KNOBS, **TP.KNOBS, **KNOBS}
    while i < len(a):
        if a[i] == "--map" and i + 2 < len(a):
            maps.append((a[i + 1], a[i + 2])); i += 3
        elif a[i] in ("--lockbox", "--anyway"):
            kv[a[i][2:]] = True; i += 1
        elif a[i] == "--twin-map" and i + 1 < len(a):
            kv["twin_map"] = a[i + 1]; i += 2
        elif a[i].startswith("--") and a[i][2:] in all_ and i + 1 < len(a):
            K[a[i][2:]] = type(all_[a[i][2:]])(float(a[i + 1])); i += 2
        elif a[i].startswith("--"):
            print(f"not a word this knows: {a[i]}\n{USAGE}"); sys.exit(1)
        else:
            rest.append(a[i]); i += 1
    if len(rest) == 4 and maps:
        return judge(*rest, maps, K=K, say=say, **kv)
    print(USAGE); sys.exit(1)


if __name__ == "__main__":
    sys.exit(0 if main(sys.argv[1:]).get("ok") else 1)
