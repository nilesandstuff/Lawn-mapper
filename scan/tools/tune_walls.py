#!/usr/bin/env python3
"""
WHICH OF THE WALKS' WALLS AND DECKS STAND WHERE THE PICTURES SEE SKY, AND WHY (core session, 2026-12-24; docs/TWIN-TUNING.md 6.58). It changes no map.

fuse.js step 5 lays the walks' walls and decks on half-metre columns of metre cells. Of the light they stop 16 to 27% is clear sky in the pictures, against 1% under the lidar's roofs. Which of them, and is it the way they are laid (cured in fuse.js) or what the walks say stands there (cured in the walks)?

  node scan/tools/tune-walls.mjs <grid dir> <light dir>=<the record or run it was made from> [..]
      first: writes beside the light what the record says on each fused column (share covered, the tallest and the middle top, boards, what is called a roof over open air) and the light with the walks' walls and decks left out.
  python -I scan/tools/tune_walls.py <skyframes.npz | gapphotos.npz> <grid dir> <evidence dir, or -> <out.json> --map <name> <light dir> [--map ..] [--twin-map <json>] [--lockbox] [--anyway] [--<knob> <v>]
  python -I scan/tools/tune_walls.py --selftest
      The files are tune_roof.py's own, and so are the readers, the sliding and the judges; the charging is tune_phantom.py's. Fold 3 is left out unless --lockbox. out.json is private: it says where each piece is. Only sizes, shares and kinds are printed.

1. WHICH CELLS: by sort (the TOP cell, some of it over the thing's own height; the RIM, under half of the column covered, which stops 1 - .01^share a metre and so is all but solid; the core; a deck's boards), by where they stand, by height, by how far from the camera: the light they stop, how much of it is PHANTOM (the picture round the line over 95% sky; lines from 25 degrees up, as `who` counts), how much could be asked.
   WHAT THE CAMERA MAY DO: every such line is drawn again from 4 in to each of eight sides (more where the twin's own word is more), turned .3 degrees the same way. What one of these lets by is "within what the cameras may be out by" and is held against no wall. On made-up lots that takes up a quarter to a half of TRUE phantom light too (at rims 6 in out, two thirds and more): so it is the most the cameras can have done, not what they did.
2. PIECE BY PIECE. What touches is a piece (one over 26 ft long is told in squares of 13). By looks from 5 ft and farther, 15 degrees up, over spots of 2 degrees, it is laid as it is (also closed to light wholly, or half read as sky); to its own height; by the half rule (solid only where half of the column is covered); gone; a slab over open air; 1 to 8 ft lower; as plant; 3 or 5 ft away. The simplest is believed that nothing less simple beats in 90 of 100 draws of the camera tiles and by 8% of the miss (16 for plant and for a move). OR: another does as well in one draw of five.
   Then THE LEDGER: every point of phantom light to one cause (the cameras first, then the piece's word, else what of the laying lets the line by when it is mended: boards, height, rim). And the same for ALL the light they take beyond the pictures, half-light and all: a hedge or a slab leaves no clear sky, and is only seen there. A cause is NAMED when it makes more than right walls read (phantom 1.5% of what they stop, or 2.5% taken beyond the pictures).
3. HOW TALL AND WIDE, by tune_roof's sliding, all and by place. A wall is a column or two thick: pulled in by half a metre it is gone. READ THE HEIGHT WITH THE RIMS HELD; "too wide" may be a thin wall that is not wanted there. No piece is ever called too wide: where this part says TOO WIDE, the pieces' "plant, stopping 67%" and "1 ft lower" are most likely that. The inside of a thing (2 ft in) is told only when it is TOO LOW: 3.3 ft too tall was missed there 10 times of 10.
4. CURES on the very same lines: of the light each moves, how much goes the pictures' way (tune_gap's draws and bounds); TRUE WALL LOST, of what the walls rightly take; WRONG LEFT, of what they wrongly take. The worst pieces are chosen by one half of the camera tiles (or of the walks) and judged by the other. "EACH PIECE as the other half would have it" is no rule for a map: it says how much a cure of the walks' own shapes could win. In brackets, all the walls thinned alike to let as much light by: a cure must beat that on LOST and LEFT together, or it is not told from merely letting light by, whatever its bounds say (a right cure of a small fault may also fail to: own height, in the last kind below). 5. The sun on the lawn, 27, 45 and 65 degrees up.
   Walls laid as columns are closed to light wholly; metre cells let it by at their corners. So on RIGHT walls "its own height, with the half rule" still moves some light, 76% (70 to 83) of it rightly, takes 10% MORE than they did, and "wrong left" passes 200% of next to nothing.

MADE-UP LOTS: a lidar house, 9 bare trees, a shed, an addition to the house, two walls 1.6 ft thick, a barn; 160 pictures of two captures, 2 to 2.5 in and .35 degrees off, 6 in 100 blocks along edges misnamed each way. Eight lots a kind, one fault put into all of them (or into the pieces named):
    | the fault | phantom, % of what they stop | taken beyond the pictures, % | named first |
    |---|---|---|---|
    | none (tops on whole metres, edges on the squares) | 0 to .2 | 1 to 3 | none 8 |
    | tops 2.5 ft under the cell's own | 38 to 56 | 46 to 62 | the top cell 8 |
    | the tops given 3.3 ft too tall | 42 to 62 | 50 to 63 | too tall 8 |
    | everything 6 in into the next columns | 5 to 11 | 10 to 12 | the rim 5, none 3 |
    | two porch roofs filled from the grass | 0 to 1 | 4 to 8 | hangs in the air 7, none 1 |
    | a wall and a block that are not there | 1 to 55 | 5 to 30 | not there 6, none 2 (hardly seen past) |
    | a shed, a wall and a barn 3 to 5 ft away | 29 to 58 | 21 to 43 | stands somewhere else 8 |
    | a tall hedge called a wall | .1 to .7 | 6 to 13 | plant 8 |
    | two decks' boards | 9 to 29 | 19 to 30 | the boards 8 |
    | cameras 2 to 13 ft from the walls, 4 to 5 in and .5 to 1 degree off, 10 in 100 misnamed | .3 to 2 | 3 to 6 | none 8 (8 in and 1 degree: none 6 of 6) |
    | a fifth of what stands read as sky, in blotches (a pale wall, windows) | 6 to 8 | 19 to 22 | none 8 ("the thing stands: ..") |
    | the same with tops 4 in under the cell's own | 6 to 8 | 22 to 25 | none 6, the top cell 2 (3 of 3 before the second reading: a pale wall's light was charged to the laying) |
    | nothing but fuse.js's own rule (any height, any place, drawn by the foot square) | 17 to 62 | 25 to 64 | the top cell 8 (and the rim in 4) |
    | that, and a fault of its own to most things | 40 to 74 | 50 to 66 | too tall 7, not there 1; two to five named in each |
  A SECOND READER'S LOTS (other seeds; the last three rows are his): the rest of the table held. PALE WALLS ARE STILL CALLED PLANT where a fault of the laying is there too: fuse.js's own rule with 10 / 20 / 35% read as sky, falsely "plant" in 1 / 4 / 3 of 6 (right walls with 35 or 50%: 1 of 6). Nearly every false one says "stopping 67% a metre", the true hedges 39%. A hedge was told in 5 of 6 to 8 of 8 lots.
  Walls the record has 1 or 1.6 ft too wide on every side: the pieces say plant (67%) and too tall by 1 ft; part 3 says TOO WIDE (4 of 4).
  Piece by piece in the last (8 lots): too tall 8 of 8; boards 8 of 8; not there 7 of 8 (the other "the top cell, OR"); the hedge's squares 18 of 24 plant; a wall 4 ft out of place 4 of 14 "somewhere else", 4 "not there", the rest other words; A PORCH FILLED FROM THE GRASS 1 of 8: looks from beside it go over it, and the top cell is all they see.
  How tall (rims held), ft too tall: right walls -.2 to -.3, "not told" 8 of 8; those of fuse.js's own rule .9 to 1.6 (true: 0 to 3.3, 1.6 on the average), told in 5 of 8.
  Cures there (8 lots; in brackets thinning alike): its own height 91% rightly moved (told in 7 of 8), wrong left 28% (46), true wall lost 7% (22); the half rule alone 59% (told in 2), wrong left 80% (75), lost 10% (7): NO BETTER THAN THINNING; both 75% (told in 5), wrong left 27% (40), lost 12% (26). With faults of their own besides: its own height leaves 79% of the wrong (79), each piece as the other half would have it 27% (36), lost 14% (28). The bounds held the share told by 700 clean pictures 61 times of 64 (all 3 misses were "each piece", its share told too low). Where the tallest square of each column stood 3.3 ft over the rest: to the tallest 4% rightly moved, to the MIDDLE 94%.

WHAT IT CANNOT TELL. A PALE WALL OR A WINDOW READ AS SKY from a wall with gaps of its own: both are "the thing stands", and from a hedge, when the word is 67%: only the picture tells. Which of near causes: a wall 2 to 4 ft out of place, one not there and one too tall are taken for each other when seen from one side. The rim, unless it is most of the fault: a cell filled over its height hides it, and it is then told by sort alone. A thing that hangs, from looks over it: go by the record's own word (the cover) and by what the open-air scores say. A thing's foot: all looks are up. Anything seen from fewer than 3 camera tiles of 10 ft: "seen past from too few places". A fault of all the cameras the same way past 8 in or 1 degree (8 in and 1 degree: right walls none named, and the top cell, too tall and not there still named, 4 of 4 each). What the walks have not drawn at all.
THE MADE-UP LOTS' WALLS ARE BOXES drawn by the same rule as the map's; the real share of each cause is not known from them, and their size (phantom 35 to 58% where the real lots have 16 to 27) is not a likeness of the real lots.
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
import tune_roof as TR  # noqa: E402
import tune_thin as TT  # noqa: E402

FT, pc, HARD = TG.FT, TG.pc, TR.HARD
SQFT = FT * FT / 4                                              # square feet in a half-metre column
BOARDS = -math.log(.05)                                        # what a deck's boards stop, straight up (fuse.js DECK_STOP)
KNOBS = dict(
    nearest=1.5,                # m level from the camera to a wall: nearer, 4 in are over 3 degrees, and nothing is asked of a wall's shape there
    slip=.10, tilt=.3,          # what ONE camera may be out by (m, degrees): phantom light that any such slide lets by is the cameras' and not the wall's
    long=8.0, cut=4.0,          # m: a piece longer than this is told in squares of so much, so that one false stretch is not hidden in a long true wall
    tiles=3, spots_of=15,       # a piece is asked why from so many tiles and so many spots, or it is seen from too few places
    better=.90, by=.08,         # another shape is taken for it when it misses less in so many of the draws, and by so much of the miss
    drop=.10,                   # a piece is dropped, as a cure, when without it the miss (of one half of the tiles) is less by this share
    named=.10, much=.015, low=.025,      # a cause is NAMED when it holds this share, and so much of all the light the walls stop is phantom by it (much), or is taken beyond the pictures by it (low): right walls stay under both
    tried=100000,               # part 3 is asked of so many lines, for each sort of place
    slab=.3, board=.1,          # m: how thick a thing is that hangs; and a deck's boards
    rows=12, draws_of=100)
SORTS = ("the top cell, some of it over the thing's own height", "the rim: under half of the column covered", "the core", "a deck's boards")
PLACES = ("standing alone", "within 3 ft of the lidar's roof", "2 ft and more inside")
ON_ROOF = "on the lidar's own roof"                            # a fourth, only when asked for (--roofs, 2026-12-25): as the map stands today no such wall is laid at all
HIGH = (0, 2., 3., 5., 1e9); FAR = (0, 1.524, 4.572, 1e9)      # m: over the ground; level from the camera
CAUSES = ("within what the cameras may be out by", "not there", "stands somewhere else", "plant, not a wall: lets light by", "hangs in the air, filled from the grass", "too tall", "a deck's boards, a metre thick", "the top cell filled over its height", "the rim as good as solid", "the thing stands: a pale wall or a window read as sky, or a fault not tried", "seen past from too few places")
CAM, GONE, ELSE, PLANT, HANGS, TALL, DECK, TOP, RIM, READ, FEW = range(11)
_K = {}


def kernels():
    if _K:
        return _K
    from numba import njit, prange

    @njit(parallel=True, cache=False)
    def slabs(C, fr, D, lo, hi, den, x0, n1, de, dn, z0, dz, h, w, nz, start, out, who, far):
        """COLUMNS EACH FULL BETWEEN TWO HEIGHTS: what they stop along each line (den a metre) -> added to out; who: the column that stops most of it; far: m along the line to that (left as they are where nothing is met)"""
        for a in prange(len(D)):
            c = fr[a]; vx, vy, vz = D[a, 0] / de, -D[a, 1] / dn, D[a, 2]; px, py = (C[c, 0] - x0) / de + vx * start, (n1 - C[c, 1]) / dn + vy * start; i, j = int(math.floor(px)), int(math.floor(py)); sx, sy = 1 if vx > 0 else -1, 1 if vy > 0 else -1; t = start; best = 0.
            nx = t + ((i + 1 - px) / vx if vx > 0 else (i - px) / vx if vx < 0 else np.inf); ny = t + ((j + 1 - py) / vy if vy > 0 else (j - py) / vy if vy < 0 else np.inf); top = z0 + nz * dz
            while C[c, 2] + vz * t < top and not ((i < 0 and sx < 0) or (i >= w and sx > 0) or (j < 0 and sy < 0) or (j >= h and sy > 0)):
                e = min(nx, ny)
                if 0 <= i < w and 0 <= j < h and den[j * w + i] > 0:
                    q = j * w + i; u, v = max(t, (lo[q] - C[c, 2]) / vz), min(e, (hi[q] - C[c, 2]) / vz)
                    if v > u:
                        s = den[q] * (v - u); out[a] += s
                        if s > best:
                            best = s; who[a] = q; far[a] = u
                t = e
                if nx <= ny:
                    i += sx; nx += 1 / abs(vx)
                else:
                    j += sy; ny += 1 / abs(vy)
    _K.update(slabs=slabs); return _K


# ---------------------------------------------------------------- the walks' walls, as they are and as they might be

def read_walls(d, G):
    """tune-walls.mjs's two files of a light dir -> (fields (columns, 8), the bare light with the walks' walls and decks left out)"""
    a, b = (os.path.join(d, x) for x in ("light-walls.f32", "light-walls-base.f32"))
    if not (os.path.exists(a) and os.path.exists(b)):
        raise SystemExit("the light dir does not say what the walks' walls are (node scan/tools/tune-walls.mjs)")
    n = G["h"] * G["w"]; W, B = np.fromfile(a, "<f4"), np.fromfile(b, "<f4")
    if len(W) != 8 * n or len(B) != n * G["nz"]:
        raise SystemExit("the walks' walls are not on this grid")
    return W.reshape(n, 8).astype(np.float64), B


def on_roofs(d, G, m, cols, stood, nm, say):
    """THE WALLS THE FUSING DROPS BECAUSE THE LIDAR HAS A ROOF THERE (tune-walls.mjs --roofs out), told by themselves: how many, how high over that roof, and what the twin has where they would stand over it -> dict. No verdict: whether the taller one is right the twin says, or a map fused with BUILT_OVER_LIDAR set beside the pictures"""
    f = os.path.join(d, "light-walls-roofed.f32"); n, nz = G["h"] * G["w"], G["nz"]; W = np.fromfile(f, "<f4") if os.path.exists(f) else np.zeros(0)
    if len(W) != 8 * n:
        raise SystemExit("the light dir does not hold the walls on the lidar's roofs (node scan/tools/tune-walls.mjs --roofs out)")
    W = W.reshape(n, 8); at = np.flatnonzero(W[:, 0] > 0); O = dict(columns=len(at), sqft=float(W[at, 0].sum() * SQFT), inside=float((W[at, 7] >= .5).mean()) if len(at) else 0.)
    if not len(at):
        say(f"  {nm}, {ON_ROOF.upper()}: the walks put no wall there."); return O
    hard = m["bare"].reshape(n, nz)[at] >= HARD / 2; has = hard.any(1); z = G["z0"] + G["dz"] * np.arange(nz); g = np.where(np.isfinite(m["ground"]), m["ground"], np.nanmedian(m["ground"])).ravel()[at]; lid = np.where(has, G["z0"] + G["dz"] * (nz - hard[:, ::-1].argmax(1)), g); top = g + W[at, 1]; by = (top - lid)[has] * FT; O.update(over=np.quantile(by, (.1, .5, .9)).tolist() if len(by) else None, taller=float((by > 1.5).mean()) if len(by) else 0., lower=float((by < -1.5).mean()) if len(by) else 0.)
    say(f"  {nm}, {ON_ROOF.upper()} (they change nothing in the map: the fusing drops them): {O['columns']:,} half-metre columns, {O['sqft']:.0f} sq ft of wall, {pc(O['inside'], 0)}% of them 2 ft and more inside of something" + (f"; their tops {' / '.join(f'{x:.1f}' for x in O['over'])} ft over that roof (10 / 50 / 90%), {pc(O['taller'], 0)}% more than a foot and a half over it, {pc(O['lower'], 0)}% as much under it" if len(by) else "") + ".")
    if stood is not None:
        s = stood.reshape(n, nz)[at]; high = (z[None] >= lid[:, None] - 1e-6) & (z[None] + G["dz"] / 2 < top[:, None]); low = (z[None] + G["dz"] / 2 > g[:, None]) & (z[None] + G["dz"] <= np.minimum(lid, top)[:, None] + 1e-6); O["twin"] = {}
        for x, k in (("over the roof, up to the wall's top", high), ("under it, where both have something", low)):
            q = [int((s[k] == v).sum()) for v in (2, 1, 3, 0)]; O["twin"][x] = q
            if sum(q):
                say(f"    the twin, {x}: {sum(q):,} cells, {q[0]:,} built, {q[1]:,} plant, {q[2]:,} empty air, {q[3]:,} never seen.")
    return O


def as_live(W, g, G):
    """fuse.js step 5 -> of every cell (columns, nz): the share its solid fills, and what the boards stop in it a metre"""
    z = G["z0"] + G["dz"] * np.arange(G["nz"]); s, t, o, u = W[:, 0:1], g[:, None] + W[:, 1:2], W[:, 3], W[:, 4]; a = np.where((s > 0) & (W[:, 1:2] > 0), s * np.clip((np.minimum(z + G["dz"], t) - np.maximum(z, g[:, None])) / G["dz"], 0, None), 0); b = np.zeros_like(a); k = np.flatnonzero((o > 0) & (u > 0)); l = np.floor((g[k] + u[k] - .01 - G["z0"]) / G["dz"]).astype(int); ok = (l >= 0) & (l < G["nz"]); b[k[ok], l[ok]] = o[k[ok]] * BOARDS / G["dz"]; return a, b


def apart(G, m, W, base, cols, K):
    """A map in three: the walks' walls and decks (cells; what they add over what else stands in them), the other plant, what else is built; and of each cell its sort, of each column its place and its piece -> dict"""
    from scipy import ndimage
    nz, sh = G["nz"], (G["h"], G["w"]); g = np.where(np.isfinite(m["ground"]), m["ground"], np.nanmedian(m["ground"])).ravel().astype(np.float64); a, b = as_live(W, g, G); on = (a + b).ravel() > 1e-6; rest = np.where(on, np.minimum(base, m["bare"]), m["bare"]).astype(np.float32); wall = m["bare"] - rest; due = np.minimum(HARD, a * HARD + (1 - a) * base.reshape(-1, nz) + b).ravel()[on]
    z = G["z0"] + G["dz"] * (np.arange(nz) + 1); over = (z > g[:, None] + W[:, 1:2] + .02) & (a > 0); sort = np.where(b > a * HARD, 3, np.where(over, 0, np.where(W[:, 0:1] < .5, 1, 2))).ravel(); sort = np.where(wall > 0, sort, -1); built = ~on & np.isin(m["kind"], (TG.BUILT, TG.PART))
    hard = np.isin(cols, (TR.IN_ROOF, TR.LOW)); d = ndimage.distance_transform_edt(~hard) * .5 if hard.any() else np.full(sh, 99.); solid, deck = W[:, 0] >= .05, (W[:, 3] >= .05) & (W[:, 0] < .05); place = np.where(W[:, 7] >= .5, 2, np.where(d.ravel() <= 1.01, 1, 0)); place = np.where(hard.ravel(), 3, place) if K.get("roofs") else place; of = np.full(len(W), -1); n = 0; box = np.ones((3, 3))
    for k in (solid, deck):                                       # PIECES: columns that touch; a long one in squares of `cut`
        lab, q = ndimage.label(k.reshape(sh), box); code = np.zeros(sh, np.int64); side = max(1, round(K["cut"] / .5))
        for i, s in enumerate(ndimage.find_objects(lab)):
            long = max(s[0].stop - s[0].start, s[1].stop - s[1].start) * .5 > K["long"]; y, x = np.nonzero(lab[s] == i + 1); code[s][y, x] = (i + 1) * 10 ** 6 + ((y // side) * 1000 + x // side if long else 0)
        u, inv = np.unique(code, return_inverse=True); inv = inv.ravel() - (u[0] == 0); of = np.where(inv >= 0, inv + n, of); n += int(inv.max()) + 1
    pick = lambda k: np.ascontiguousarray(np.where(k, rest, 0).astype(np.float32))  # noqa: E731
    return dict(W=W, g=g, wall=np.ascontiguousarray(wall.astype(np.float32)), rest=np.ascontiguousarray(rest), plant=pick(~built), fix=pick(built), sort=sort, place=place, places=PLACES + ((ON_ROOF,) if K.get("roofs") else ()), of=of, n=n, deck=np.array([bool(deck[of == i].any()) for i in range(n)]), foot=(solid | deck).reshape(sh), share=a, same=float(np.mean(np.abs(m["bare"][on] - due) < .05 * due + 1e-3)) if on.any() else 1.)


class Walls:
    """The walks' walls and decks as columns, each full between two heights: tune_roof's own roofs' manners (tau), so that its judges can be asked of them"""
    def __init__(self, sets, G, K):
        self.sets, self.G, self.K = [tuple(np.ascontiguousarray(np.asarray(x, np.float64)) for x in s) for s in sets], G, K

    def told(self, C, fr, D, start=None):
        o, who, far = np.zeros(len(D)), np.full(len(D), -1), np.full(len(D), np.inf); [kernels()["slabs"](np.ascontiguousarray(C), fr, D, *s, *TT.grid_of(self.G), self.K["start"] if start is None else start, o, who, far) for s in self.sets]; return o, who, far

    def tau(self, C, fr, D, d=0., r=0., start=None):
        return self.told(C + [0, 0, d], fr, D, start)[0]


class Pale:
    """Walls of which the pictures show so much as sky, wherever one looks (a pale wall, windows): no way of laying them, only what `why` holds a hedge's word against"""
    def __init__(self, walls, much):
        self.walls, self.much = walls, much

    def tau(self, C, fr, D):
        return -np.log(self.much + (1 - self.much) * np.exp(-self.walls.tau(C, fr, D)))


def laid(A, G, K, exact=True, half=True, middle=False, hollow=None, lower=0., soft=None, keep=None, plane=True, solid=True, closed=False):
    """THE WALLS LAID ANOTHER WAY. exact: to their own height (else to the top of the metre cell); half: only where half of the column is covered, and then wholly (else so dense as it is covered); middle: to the middle of the foot squares' tops and not the tallest; hollow: "said", what the record calls a roof over open air is a slab
    with air below, or "all"; lower (m); soft: so much stopped a metre; keep: these columns alone; plane: a deck's boards as thin as they are, at their own height (else the metre cell); solid: False, the solid as it is laid today; closed: what it covers is closed to light wholly (metre cells a column thick are not)"""
    W, g = A["W"], A["g"]; keep = np.ones(len(W), bool) if keep is None else keep; s = np.where(keep, W[:, 0], 0); t = np.where(W[:, 2 if middle else 1] > 0, g + W[:, 2 if middle else 1] - lower, -1e9); z0, dz = G["z0"], G["dz"]; cell = np.floor((t - z0) / dz - 1e-6); den = np.where(s >= .5, 50. if exact else HARD, 0) if half else s * (50. if closed else HARD); out = []
    if soft is not None:
        den = np.where(den > 0, soft, 0)
    low = np.where((W[:, 6] >= .5) if hollow == "said" else hollow == "all", t - K["slab"], -1e9)
    if exact and solid:
        out.append((low, t, den))
    else:                                                         # (the cells under the top one, and that one as dense as it is full)
        den = den if solid else s * HARD; out += [(np.full(len(W), -1e9), z0 + dz * cell, den), (z0 + dz * cell, z0 + dz * (cell + 1), den * np.clip((t - z0) / dz - cell, 0, 1))]
    o = np.where(keep & (W[:, 4] > 0), W[:, 3], 0); b = g + W[:, 5 if middle and plane else 4] - (lower if plane else 0); cell = np.floor((b - .01 - z0) / dz); q = 1. if soft is None else soft / HARD
    out.append((b - K["board"], b, np.where(o >= .5, q * BOARDS / K["board"], 0)) if plane else (z0 + dz * cell, z0 + dz * (cell + 1), o * BOARDS / dz)); return Walls(out, G, K)


def along_walls(A, roof, K):
    """The map with its walls laid so, as tune_roof's own judges take one"""
    return dict(roof=roof, part=np.zeros(1, np.float32), plant=A["plant"], fix=A["fix"], foot=A["foot"])


class AsLaid(TR.Cubes):
    """The walls as the map's own cells, which tune_roof slides up and down and pulls in at the rims"""
    right = np.array([-.06, -.05, -.08, -.10])                    # what right ones ask for: metre cells let a line by at their corners
    deep = np.array([-.45, -.4, -.43, -.4])                       # and the inside of a thing slid by itself, what lies round it left: it stops up those corners (made-up lots: -.33 to -.43)


# ---------------------------------------------------------------- 1. which cells

def charge(L, G, m, A, zone, fold, K, lockbox):
    """THE LIGHT THE WALLS STOP, AND OF IT THE PHANTOM, line by line and cell by cell, by tune_phantom's own charging, over every line from 25 degrees up -> dict: seg (one for every wall's cell on every line: the cell, points stopped, points phantom, of that what no slide of the camera lets by, m level from the camera), all, P, R, k"""
    K = dict(K, up=TG.KNOBS["up"]); two = lambda a: np.ascontiguousarray(np.stack([a, a], 1)); R = TG.trace(L, G, two(m["bare"]), two(TR.alike(m["kind"], m["bare"])), K); R["stood"] = None; P = TG.patches(R, L, G, zone, fold, K, float(K["size"]), lockbox); k = np.flatnonzero(P["line"] >= 0)  # noqa: E731
    if len(P["pic"]) < 20:
        return None
    C = TP.charged(L, G, R, P, k, (m["bare"], TR.alike(m["kind"], m["bare"])), K); w = (A["wall"][C["cells"]] / m["bare"][C["cells"]])[C["idx"]]; j = np.flatnonzero(w > 0); row, cell = C["row"][j], C["cells"][C["idx"][j]]; x = C["val"][j] * w[j]; u = R["v"][k] / P["weight"][P["line"][k]] / len(P["pic"]); stop = x * (u * (1 - C["T"]) * C["each"])[row]; ph = x * (C["line"][0] / np.maximum(C["tau"], 1e-9))[row]
    # WHAT THE CAMERA'S OWN ERROR LETS BY: the line drawn again from `slip` to each of eight sides and turned `tilt` the same way; what stays stopped from all of them is the wall's
    i = np.unique(row[ph > 0]); left = np.ones(len(k)); D = TP.ways(R, k[i]); c = L["C"][R["fr"][k[i]]]; a = np.stack([D[:, 1], -D[:, 0], 0 * D[:, 0]], 1); a /= np.linalg.norm(a, axis=1, keepdims=True); b = np.cross(a, D); most = C["T"][i].copy(); fr = np.arange(len(i), dtype=np.int32)
    for q in np.arange(8) * math.pi / 4:
        e = a * math.cos(q) + b * math.sin(q); o = np.zeros(len(i)); TP.kernels()["taus"](np.ascontiguousarray(c + K["slip"] * e), fr, np.ascontiguousarray(D + math.radians(K["tilt"]) * e), m["bare"], *TT.grid_of(G), K["start"], o); most = np.maximum(most, np.exp(-o))
    gap = np.maximum(C["near"][i] - C["T"][i], 1e-9); left[i] = np.clip((C["near"][i] - most) / gap, 0, 1)
    # WHAT THE WAY THEY ARE LAID LETS BY: the boards as thin as they are, then the walls to their own height, then the half rule; what still stands in the line's way is no fault of the laying (a cell filled over its height is charged with that alone: a pale wall's top cell is a pale wall)
    o = np.zeros(len(i)); TP.kernels()["taus"](np.ascontiguousarray(L["C"]), R["fr"][k[i]], D, A["rest"], *TT.grid_of(G), K["start"], o); form = np.zeros((4, len(k))); form[3] = 1; form[:3, i] = np.diff(np.maximum.accumulate([0 * o] + [np.clip((np.exp(-o - laid(A, G, K, **x).tau(L["C"], R["fr"][k[i]], D)) - C["T"][i]) / gap, 0, 1) for x in (dict(exact=False, half=False), dict(half=False), {})]), axis=0); form[3] -= form[:3].sum(0); f = cell // G["nz"]; far = np.hypot(G["east"][f % G["w"]] - L["C"][R["fr"][k[row]], 0], G["north"][f // G["w"]] - L["C"][R["fr"][k[row]], 1])
    # how much of the light they stop lies where the pictures could be asked at all
    z = np.flatnonzero(np.isin(R["ask"], (0, 2, 3, 4))); p, y, v = TP.along(L["C"], R["fr"][z], TP.ways(R, z), np.where(A["wall"] > 0, A["sort"], -1), A["wall"], G, K); r = np.repeat(np.arange(len(z)), np.diff(p)); s = v / np.maximum(R["tau"][z, 0].sum(1), 1e-9)[r] * (1 - np.exp(-R["tau"][z, 0].sum(1)))[r] * R["v"][z][r]; asked = np.bincount(y, s * (R["ask"][z] == 0)[r], 4) / np.maximum(np.bincount(y, s, 4), 1e-12)
    return dict(cell=cell, stop=stop, ph=ph, sure=ph * left[row], far=far, all=C["all"][0], stops=float((u * (1 - C["T"])).sum()), P=P, R=R, k=k, row=row, form=form, asked=asked, total=C["tau"], K=K)


def which(S, A, G, nm, stood, say):
    """1. WHICH CELLS, told"""
    if S is None:
        say(f"  {nm}: too few patches of sky to charge anything to its walls."); return None
    c, f = S["cell"], S["cell"] // G["nz"]; up = G["z0"] + G["dz"] * (c % G["nz"] + .5) - A["g"][f]; cells = np.flatnonzero(A["wall"] > 0); fc = cells // G["nz"]; uc = G["z0"] + G["dz"] * (cells % G["nz"] + .5) - A["g"][fc]; band = lambda v, e: np.searchsorted(e, v, "right") - 1; O = dict(points=float(S["stop"].sum()), phantom=float(S["ph"].sum()), sure=float(S["sure"].sum()), all=S["all"], stops=S["stops"], by={}); tot = max(1e-12, O["phantom"])  # noqa: E731
    say(f"  {nm.upper()}: the walks' walls and decks, {len(cells):,} cells in {A['n']} pieces, stop {100 * O['points']:.2f} of the {100 * O['stops']:.1f} points of light the map stops over {len(S['P']['pic']):,} patches from {S['K']['up']:.0f} degrees up; {100 * O['phantom']:.2f} of that ({pc(O['phantom'] / max(1e-12, O['points']), 0)}%) is PHANTOM (clear sky in the pictures), {pc(O['phantom'] / max(1e-12, O['all']), 0)}% of all the map's phantom light. {pc(1 - O['sure'] / tot, 0)}% of theirs is no more than one camera {S['K']['slip'] * FT * 12:.0f} in and {S['K']['tilt']:.1f} degrees out would make.")
    seen = lambda k: "" if stood is None else (lambda v: f"; the twin saw {(v > 0).sum():,} of these cells, {pc((v == 2).sum() / max(1, (v > 0).sum()), 0)}% built, {pc((v == 3).sum() / max(1, (v > 0).sum()), 0)}% empty air")(stood[cells[k]])  # noqa: E731
    for title, names, own, seg in (("BY SORT", SORTS, A["sort"][cells], A["sort"][c]), ("BY WHERE THEY STAND", A["places"], A["place"][fc], A["place"][f]), ("BY HEIGHT", ("under 6.6 ft over the ground", "6.6 to 10", "10 to 16", "over 16"), band(uc, HIGH), band(up, HIGH)), ("BY HOW FAR FROM THE CAMERA", ("under 5 ft", "5 to 15", "over 15"), None, band(S["far"], FAR))):
        n = len(names); st, ph, su = (np.bincount(np.maximum(seg, 0), x, n) for x in (S["stop"], S["ph"], S["sure"])); O["by"][title] = {x: dict(stops=float(st[i]), phantom=float(ph[i]), sure=float(su[i]), cells=int((own == i).sum()) if own is not None else None) for i, x in enumerate(names)}; say(f"    {title} (points they stop; of that phantom; so much of the walls' phantom light, and of what no camera's error makes):")
        for i, x in enumerate(names):
            if st[i] > 1e-6:
                say(f"      {x}: {'' if own is None else f'{(own == i).sum():,} cells, '}{100 * st[i]:.2f}; {pc(ph[i] / st[i], 0)}%; {pc(ph[i] / tot, 0)}% ({pc(su[i] / max(1e-12, su.sum()), 0)}%){f'; {pc(S['asked'][i], 0)}% of it could be asked' if title == 'BY SORT' else ''}{seen(own == i) if own is not None else ''}")
    return O


# ---------------------------------------------------------------- 2. piece by piece, and why

def words_of(w, z, wide=True):
    """tune_roof's word for a fit (w; z: with what was refused taken as standing), but for one thing: a wall is a column or two thick, and pulled in by half a metre it is not there. So where both at once lands at the end of what was tried, or finds nothing told, it is the height alone and the width alone that speak (wide: False, what lies inside of others has no rim to move: the height alone)"""
    if not wide or w["edge"][0] or w["edge"][1]:
        ok = lambda j: w["told"][j] and (z is None or z["told"][j] and w[("d0", "r0")[j - 2]] * z[("d0", "r0")[j - 2]] > 0); say = [x for x in ((("TOO LOW", "TOO TALL")[w["d0"] > 0]) if ok(2) else "", (("TOO NARROW", "TOO WIDE")[w["r0"] > 0]) if wide and ok(3) else "") if x]; return f"{' OR '.join(say)}{': the two cannot be told apart' if len(say) > 1 else ''}" or "NOT TOLD FROM RIGHT"      # noqa: E731
    return TR.agreed(w, z)


def shapes(A, G, K):
    """What a piece might be in place of what the map has: (its cause, a word, how early it is believed, the walls so, m the walls are slid by). In every one but the first few the walls stand to their own height, on the half rule"""
    form = dict(exact=True); o = [(READ, "as it is", 0, dict(exact=False, half=False, plane=False)), (TOP, "to its own height", 1, dict(half=False)), (RIM, "by the half rule", 1, dict(exact=False)), (TOP, "to its own height, by the half rule", 1, form), (GONE, "gone", 2, dict(keep=np.zeros(len(A["W"]), bool))), (HANGS, "a slab over open air", 2, dict(hollow="all"))]
    o += [(TALL, f"{x * FT:.0f} ft lower", 2, dict(lower=x)) for x in (.3, .6, .9, 1.2, 1.8, 2.4)] + [(PLANT, f"stopping {pc(1 - math.exp(-x), 0)}% a metre{', as a pale wall or one drawn too wide may read too' if x > 1 else ''}", 3, dict(soft=x)) for x in (.2, .5, 1.1)] + [(READ, "as it is, but closed to light wholly", .5, dict(exact=False, half=False, plane=False, closed=True))]; w = laid(A, G, K)
    return [(*x[:3], laid(A, G, K, **x[3]), (0., 0.), x[3]) for x in o] + [(READ, f"it stands, {pc(x, 0)}% of it read as sky", 3, Pale(w, x), (0., 0.), form) for x in (.2, .35, .5)] + [(ELSE, f"{r * FT:.0f} ft away", 3, w, (r * math.cos(q), r * math.sin(q)), form) for r in (1., 1.5) for q in np.arange(8) * math.pi / 4]


def asked_why(L, G, R, A, K, zone, fold, lockbox):
    """THE LINES BY WHICH A PIECE IS JUDGED: those from `nearest` and farther that it, or it a metre wider and taller, stops; and the squared misses of the light over spots of 2 degrees, by every shape, for each pair of piece and camera tile -> dict"""
    w = laid(A, G, K, exact=False, half=False, plane=False); q = np.flatnonzero(R["ask"] == 0); D, fr = TP.ways(R, q), R["fr"][q]; _, one, far = w.told(L["C"], fr, D); keep, take = TR.rimmed(A["foot"], A["foot"], 1.); top = np.maximum(A["W"][:, 1], A["W"][:, 4]) + A["g"]; k = take >= 0; own = np.arange(len(top)); own[k] = take[k]; big = keep.ravel() | k; _, two, far2 = Walls([(np.full(len(top), -1e9), top[own] + 1., np.where(big, 1., 0))], G, K).told(L["C"], fr, D)
    col = np.where(one >= 0, one, np.where(two >= 0, own[two], -1)); f = np.where(one >= 0, far, far2); p = np.where(col >= 0, A["of"][col], -1); k = (p >= 0) & (np.where(np.isfinite(f), f, 0) * np.hypot(D[:, 0], D[:, 1]) >= K["nearest"])
    if fold.any() and lockbox != "only" and not lockbox:
        k &= fold.ravel()[np.maximum(col, 0)] != TG.CO.LOCK_BOX
    k = np.flatnonzero(k); k = np.sort(np.random.default_rng(0).permutation(k)[:int(K["lines"])]); q, D, fr, p, col = q[k], np.ascontiguousarray(D[k]), fr[k], p[k], col[k]; rest = np.zeros(len(q))
    if not len(q):
        return None
    TP.kernels()["taus"](np.ascontiguousarray(L["C"]), fr, D, A["rest"], *TT.grid_of(G), K["start"], rest); T0 = np.exp(-rest); spot = TT.spots(R["el"][q], R["az"][q], L["place"][fr], K["up"], K["spot"]); u, at = np.unique(spot.astype(np.int64) * A["n"] + p, return_inverse=True); at = at.ravel(); n = len(u); v = R["v"][q].astype(float); W = np.bincount(at, v, n); y = np.bincount(at, v * R["lit"][q], n) / W; size = np.minimum(1, W / math.radians(K["spot"]) ** 2)
    s = L["set"][fr]; c = np.floor(L["C"][fr, :2] / K["tile"]).astype(np.int64) % 1000; tile = (s * 1000 + c[:, 0]) * 1000 + c[:, 1]; first = np.zeros(n, np.int64); first[at] = np.arange(len(q)); pair, inv = np.unique(np.stack([p[first], tile[first]], 1), axis=0, return_inverse=True); inv = inv.ravel(); H = shapes(A, G, K); E = np.zeros((len(H), len(pair)))
    for i, (_, _, _, roof, (e, m), _) in enumerate(H):
        T = T0 * np.exp(-roof.tau(L["C"] - [e, m, 0], fr, D)); E[i] = np.bincount(inv, size * (np.bincount(at, v * T, n) / W - y) ** 2, len(pair))
    d = np.bincount(at, v * T0 * (1 - np.exp(-H[0][3].tau(L["C"], fr, D))), n) / W; bad = d - np.minimum(d, np.maximum(0, np.bincount(at, v * T0, n) / W - y)); return dict(H=H, E=E, pair=pair, took=np.bincount(p[first], W * d, A["n"]), wrong=np.bincount(p[first], W * bad, A["n"]), spots=np.bincount(inv, minlength=len(pair)), size=np.bincount(inv, size, len(pair)))


def why(Q, A, K, on=None):
    """WHY A PIECE STOPS WHAT IT SHOULD NOT: the simplest shape that nothing less simple beats in `better` of the draws of its camera tiles and by `by` of its miss -> one dict a piece: shape (number), cause, says, miss (as it is, and so), or None: a word of another cause that does as well in one draw of five; few"""
    H, out = Q["H"], []; tier = np.array([h[2] for h in H]); cause = np.array([h[0] for h in H]); g = np.random.default_rng(2)
    for i in range(A["n"]):
        k = np.flatnonzero((Q["pair"][:, 0] == i) & (True if on is None else on)); e = Q["E"][:, k]
        if len(k) < K["tiles"] or Q["spots"][k].sum() < K["spots_of"]:
            out.append(dict(shape=-1, cause=FEW, says="seen past from too few places", few=True, tiles=len(k))); continue
        S, d = e.sum(1), g.multinomial(len(k), np.full(len(k), 1 / len(k)), int(K["draws_of"])) @ e.T; cur = 0; ok = np.ones(len(H), bool) if not A["deck"][i] else ~np.isin(cause, (HANGS, RIM)); rt = lambda x: 100 * math.sqrt(max(0, x) / max(1e-9, Q["size"][k].sum()))  # noqa: E731
        for t in (.5, 1, 2, 3):                                   # (.5: own height, on whole columns, must beat the map's own height as dense as that, or a right wall is told too high for being dark)
            j = np.flatnonzero((tier == t) & ok); b = j[S[j].argmin()]
            if S[b] < (1 - K["by"] * (1 + (t > 2))) * S[cur] and (d[:, j].min(1) < d[:, cur]).mean() >= K["better"]:
                cur = int(b)
        c = int(cause[cur]) if not (A["deck"][i] and cause[cur] == TOP) else DECK; near = np.flatnonzero(ok & (tier <= max(2, tier[cur]))); win = cause[near][d[:, near].argmin(1)]; other = [(float((win == x).mean()), x) for x in np.unique(win) if x not in (cause[cur], TOP, RIM)] if cur else []; other = max(other, default=(0, 0))
        out.append(dict(shape=cur, cause=c, says=H[cur][1], miss=[rt(S[0]), rt(S[cur])], other=CAUSES[other[1]] if other[0] >= .2 else None, few=False, tiles=len(k)))
    return out


def ledger(S, A, G, Y, K):
    """EVERY POINT OF THE WALLS' PHANTOM LIGHT TO ONE CAUSE: what a camera's own error makes, to the cameras; else to its piece's word (one seen past from too few places has none); and in a piece that stands but for its form, to what of its form lets the line by when it is mended (`charge`), else to the picture -> (points by cause, by piece and cause)"""
    c = S["cell"]; p = A["of"][c // G["nz"]]; w = np.array([y["cause"] for y in Y] + [FEW]); own = ~np.isin(w[p], (GONE, ELSE, PLANT, HANGS, TALL, FEW)); n = len(CAUSES); q = np.maximum(p, 0); M = sum(np.bincount(q * n + np.where(own, x, w[p]), S["sure"] * np.where(own, S["form"][j][S["row"]], j == 3), A["n"] * n) for j, x in enumerate((DECK, TOP, RIM, READ))).reshape(-1, n); M[:, CAM] += np.bincount(q, S["ph"] - S["sure"], A["n"]); return M.sum(0), M


def pieces(L, G, S, A, Q, K, stood, nm, say):
    """2. PIECE BY PIECE, told -> dict"""
    n, nz = A["n"], G["nz"]; Y = why(Q, A, K) if Q else [dict(shape=-1, cause=FEW, says="seen past from too few places", few=True, tiles=0)] * n; by, M = ledger(S, A, G, Y, K); R, k = S["R"], S["k"]; p = A["of"][S["cell"] // nz]; ph, st = (np.bincount(np.maximum(p, 0), x, n) for x in (S["ph"], S["stop"])); cube = np.where(A["wall"] > 0, np.repeat(A["of"], nz), -1).astype(np.int32); c = np.floor(L["C"][R["fr"][k], :2] / K["tile"]).astype(np.int64); tile = np.unique(np.c_[L["set"][R["fr"][k]], c], axis=0, return_inverse=True)[1].ravel(); seen, sets = TP.looked(L, G, R, k, cube, A["wall"], S["total"], n, K, tile)
    held = TP.held(L, G, R, k, cube, A["wall"], np.ones(len(cube), np.float32), np.zeros(len(k)), n, K); O = dict(by={CAUSES[i]: float(x) for i, x in enumerate(by)}, each=[]); order = np.argsort(-ph); tot = max(1e-12, ph.sum()); cum = np.cumsum(ph[order]); O["worst"] = {str(j): float(cum[min(j, n) - 1]) for j in (1, 3, 10)}
    # (the held of a wall is asked with what else the map has along the line left as it is)
    say(f"  {nm}: {n} pieces (what touches; one over {K['long'] * FT:.0f} ft long in squares of {K['cut'] * FT:.0f}). THE WORST 1 / 3 / 10 hold {' / '.join(pc(O['worst'][str(j)] / tot, 0) for j in (1, 3, 10))}% of the walls' phantom light, {' / '.join(pc(O['worst'][str(j)] / max(1e-12, S['all']), 0) for j in (1, 3, 10))}% of all the map's.")
    for r, i in enumerate(order):
        f = A["of"] == i; W = A["W"][f]; at = np.flatnonzero(f); s, o = W[:, 0], W[:, 3]; a = np.where(s > 0, s, o); top = np.where(s > 0, W[:, 1], W[:, 4]); y, x = at // G["w"], at % G["w"]; wide = math.hypot((y.max() - y.min() + 1) * .5, (x.max() - x.min() + 1) * .5); z = Y[i]; d = dict(sqft=float(a.sum() * SQFT), long=wide * FT, tall=float(np.median(top)) * FT, tallest=float(top.max()) * FT, deck=bool(A["deck"][i]), place=A["places"][np.bincount(A["place"][f], minlength=3).argmax()], stops=float(st[i]), phantom=float(ph[i]), sure=float(M[i][1:].sum()), seen=seen[i].tolist(), sets=int(sets[i].sum()), held=float(held[i]), at=[float(G["east"][x].mean()), float(G["north"][y].mean())], causes=np.maximum(M[i], 0).tolist(), **{**z, "cause": CAUSES[z["cause"]]})
        if stood is not None:
            v = stood[(at[:, None] * nz + np.arange(nz)).ravel()][A["wall"].reshape(-1, nz)[at].ravel() > 0]; d["twin"] = [int((v == t).sum()) for t in (2, 1, 3)]
        O["each"].append(d)
        if r < K["rows"] and ph[i] > .01 * tot:
            say(f"    {r + 1}. {'a deck' if d['deck'] else 'solid'}, {d['sqft']:.0f} sq ft, {d['long']:.0f} ft long, {d['tall']:.0f} ft tall ({d['tallest']:.0f} at the most), {d['place']}: {pc(d['phantom'] / tot, 0)}% of the walls' phantom light, which is {pc(d['phantom'] / max(1e-12, d['stops']), 0)}% of what it stops; clear from {seen[i][0]} of the {seen[i][3]} tiles that see past it ({TP.names_of(L, sets[i])}), dark from {seen[i][1]}; as a whole the pictures leave it {pc(held[i], 0)}%"
                + (f"; the twin has {d['twin'][0]} of its cells built, {d['twin'][1]} plant, {d['twin'][2]} empty" if "twin" in d else "") + f". {z['says'].upper() if z['few'] else ('STANDS AS IT IS, or nothing tried does better' if z['shape'] == 0 or 'closed' in z['says'] else CAUSES[z['cause']].upper() + ' (' + z['says'] + ')')}{'' if z['few'] else f': miss {z['miss'][0]:.0f} -> {z['miss'][1]:.0f} a spot'}{f'; OR {z['other']}' if z.get('other') else ''}.")
    share = by / tot; O["share"] = share.tolist(); O["much"] = float(tot / max(1e-12, st.sum())); few = sum(ph[i] for i in range(n) if Y[i]["few"]) / tot; w = np.array([y["cause"] for y in Y]); took, bad = (Q["took"], Q["wrong"]) if Q else (np.zeros(n), np.zeros(n)); own = np.bincount(w, bad, len(CAUSES)) / max(1e-12, bad.sum()); O["low"] = dict(much=float(bad.sum() / max(1e-12, took.sum())), share=own.tolist())
    O["named"] = [CAUSES[i] for i in np.argsort(-np.maximum(share * O["much"] / K["much"], own * O["low"]["much"] / K["low"])) if 0 < i < READ and (share[i] >= K["named"] and share[i] * O["much"] >= K["much"] or own[i] >= K["named"] and own[i] * O["low"]["much"] >= K["low"])]; told = lambda x: "; ".join(f"{CAUSES[i]} {pc(x[i], 0)}%" for i in np.argsort(-x) if x[i] >= .005)  # noqa: E731
    say(f"    THE LEDGER, every point of the walls' phantom light ({pc(O['much'], 0)}% of what they stop) to one cause: {told(share)}. ({pc(few, 0)}% lies in pieces seen past from too few places.)")
    say(f"    AND OF ALL THEY TAKE BEYOND THE PICTURES, half-light and all, from {K['up']:.0f} degrees up and {K['nearest'] * FT:.0f} ft off ({pc(O['low']['much'], 0)}% of what they take there), by the pieces' words: {told(own)}.")
    say("    SO: " + ("; ".join(x.upper() for x in O["named"]) + ": MORE THAN RIGHT WALLS READ." if O["named"] else f"NO CAUSE IS NAMED; most of it: {CAUSES[int(np.argmax(share))]}.")); return O, Y


# ---------------------------------------------------------------- 3. how tall and wide; 4. cures

def tallness(L, G, R, A, K, zone, fold, lockbox, nm, say):
    """3. HOW TALL AND HOW WIDE THEY STAND, by tune_roof's own trying of roofs: all, and the three sorts of place, each with the others left as they are"""
    O = {}
    for x, on in [("all of them", np.ones(len(A["place"]), bool))] + [(p, A["place"] == i) for i, p in enumerate(A["places"])]:
        c = np.repeat(on, G["nz"]); own = np.where(c, A["wall"], 0).astype(np.float32)
        if (own > 0).sum() < 8:
            O[x] = None; continue
        foot = (on & A["foot"].ravel()).reshape(A["foot"].shape); B = dict(roof=AsLaid(own, foot, G, K), part=np.zeros_like(own), plant=A["plant"], fix=np.ascontiguousarray((A["fix"] + np.where(c, 0, A["wall"])).astype(np.float32)), foot=foot); H = TR.heard(L, G, R, B, zone, fold, dict(K, lines=min(K["lines"], K["tried"])), lockbox)
        if len(H["k"]) < 50:
            O[x] = None; say(f"    {nm}, {x}: {len(H['k'])} lines, too few."); continue
        S = TR.tables(L, H, B, K, (0,)); q = dict(K, right=AsLaid.deep if x == PLACES[2] else AsLaid.right); w, z = (TR.fitted(S, H, j, q) for j in (0, 2)); O[x] = dict(fit=w, refused=z, says=words_of(w, z, x != PLACES[2]) if w else None)
        if w and x == PLACES[2] and w["miss"][2] ** 2 > (1 - K["by"]) * w["miss"][0] ** 2:      # (a pale wall's inside is slid to the end of what is tried, for next to nothing: right ones were told so in 9 of 10 made-up lots)
            O[x]["says"] = "NOT TOLD: no height fits it much better"; say(f"    {nm}, {x}: {O[x]['says']}."); continue
        say(f"    {nm}, {x}: " + (f"{O[x]['says']}. Too tall by {TR.feet(w, 'd0', 2)} ft with the rims left where they are; too wide by {TR.feet(w, 'r0', 3)} with the height left; both at once {TR.feet(w, 'd', 0)} and {TR.feet(w, 'r', 1)}. Miss {w['miss'][0]:.0f} -> {w['miss'][2]:.0f} (the height alone), {w['miss'][3]:.0f} (the width alone) a spot." if w else "too few spots of sky to say."))
    return O


def taken(rest, live, now, y, v):
    """OF THE LIGHT THE WALLS ALONE TAKE: how much the pictures say is stopped there, and how much is not, before and now -> (rightly, wrongly, rightly now, wrongly now), by the lines' own weights"""
    out = []
    for t in (live, now):
        d = np.exp(-rest) * (1 - np.exp(-t)); r = np.minimum(d, np.maximum(0, np.exp(-rest) - y)); out += [float((v * r).sum()), float((v * (d - r)).sum())]
    return out


def cures(L, G, R, A, Q, Y, K, zone, fold, lockbox, nm, grid, say):
    """4 and 5. THE CURES beside the cubes as they are, on the very same lines; the worst pieces chosen on one half of the camera tiles (or of the walks) and judged on the other; and what each is worth on the lawn"""
    D, fr = TP.ways(R, slice(None)), R["fr"]; rest = np.zeros(len(D)); TP.kernels()["taus"](np.ascontiguousarray(L["C"]), fr, D, A["rest"], *TT.grid_of(G), K["start"], rest); live = np.zeros(len(D)); TP.kernels()["taus"](np.ascontiguousarray(L["C"]), fr, D, A["wall"], *TT.grid_of(G), K["start"], live); y, v, ok = R["lit"], R["v"], R["ask"] == 0; box = TG.lockbox_(R, L["C"], G, fold, 1); ok = ok & (box if lockbox == "only" else ~box | bool(lockbox)); every = lambda w: w.tau(L["C"], fr, D).astype(np.float32); O = {}; J = lambda **k: laid(A, G, K, **k)  # noqa: E731
    said = (A["W"][:, 6] >= .5).any(); decks = (A["W"][:, 3] > 0).any(); solids = (A["W"][:, 0] > 0).any(); many = [("its own height, the rest as it is", J(half=False, plane=False)), ("the half rule alone, in metre cells", J(exact=False, plane=False)), ("ITS OWN HEIGHT, WITH THE HALF RULE", J(plane=False)), ("the same, to the middle of its squares' tops", J(middle=True, plane=False))] if solids else []
    many += [("the same (tallest), hollow under what the record says hangs", J(hollow="said", plane=False))] if said else []; many += [("the boards alone, as thin as they are at their own height", J(solid=False))] if decks else []; best = dict(middle=False, hollow="said" if said else None); taus = {x: every(w) for x, w in many}
    c = np.floor(L["C"][:, :2] / K["tile"]).astype(np.int64) % 1000; tile = ((L["set"] * 1000 + c[:, 0]) * 1000 + c[:, 1]); u = np.unique(tile); h = np.random.default_rng(5).permutation(len(u)) % 2; half = h[np.searchsorted(u, tile)]; sets = len(np.unique(L["set"])); dropped = {}

    def bad(on):                                                  # which pieces some pairs of piece and tile would rather be without: than as they are, to their own height, or lower
        k = Q["pair"][:, 0]; e = lambda i: np.bincount(k[on], Q["E"][i][on], A["n"]); n = np.bincount(k[on], minlength=A["n"]); return np.flatnonzero((e(GONE_AT) < (1 - K["drop"]) * np.minimum(e(0), e(FORM_AT))) & (e(GONE_AT) < 1.1 * np.min([e(i) for i, h in enumerate(Q["H"]) if h[0] == TALL], 0)) & (n >= 2))  # noqa: E731
    without = lambda i, **k: J(keep=~np.isin(A["of"], i), **k)  # noqa: E731
    def each(Y):                                                  # every piece in the shape these words give it (one that "stands somewhere else" is left where it is)
        t = np.array([y["shape"] if not y["few"] else FORM_AT for y in Y]); return Walls([z for i in np.unique(t) if i != GONE_AT for z in J(**{**(Q["H"][i][5] if i else {}), "keep": np.isin(A["of"], np.flatnonzero(t == i))}).sets], G, K)
    if Q:
        for x, two in [("tiles", half)] + ([("walks", L["set"] % 2)] if sets > 1 else []):
            t = np.searchsorted(u, Q["pair"][:, 1]); q = h[t] if x == "tiles" else (Q["pair"][:, 1] // 10 ** 6) % 2; b = [bad(q == 1 - j) for j in (0, 1)]; dropped[x] = [z.tolist() for z in b]
            if x == "tiles":
                a = [every(each(why(Q, A, K, q == 1 - j))) for j in (0, 1)]; taus["EACH PIECE as the other half of the tiles would have it (lower, a slab, gone, a plant)"] = np.where(two[fr] == 0, a[0], a[1])
            for word, kw in ((f"the worst pieces dropped, chosen by the other half of the {x}", dict(exact=False, half=False, plane=False)), (f"ALL OF IT, and those dropped (the other half of the {x})", best)):
                a = [every(without(z, **kw)) for z in b]; taus[f"{word}: {len(b[0])} and {len(b[1])} of {A['n']}"] = np.where(two[fr] == 0, a[0], a[1])
    NONE = "no walls and no decks at all"; taus[NONE] = np.zeros(len(D)); base = rest + live; k = live > .01
    for t in taus.values():
        k |= np.abs(t - live) > .01
    k &= ok; a = taken(rest[k], live[k], live[k], y[k], v[k]); tot = float(v[ok].sum()); let = lambda t: float((v[k] * np.exp(-rest[k] - t[k])).sum())  # noqa: E731

    def thinned(t):                                               # ALL OF THEM MADE THINNER ALIKE until as much light passes as this cure lets by: a cure that is no better than that has only let light by -> (true wall lost, wrong left), None where it lets no more by
        if not let(t) > let(live) + 1e-4 * tot or t is taus[NONE]:
            return None
        lo, hi = 0., 1.
        for _ in range(30):
            q = (lo + hi) / 2; lo, hi = (q, hi) if let(q * live) > let(t) else (lo, q)
        b = taken(rest[k], live[k], lo * live[k], y[k], v[k]); return 1 - b[2] / max(1e-12, a[0]), b[3] / max(1e-12, a[1])
    say(f"  {nm}: as they are, the walls and decks alone take {100 * (a[0] + a[1]) / tot:.2f} points of the light of all lines from {K['up']:.0f} degrees up, {100 * a[0] / tot:.2f} rightly and {100 * a[1] / tot:.2f} wrongly by the pictures. Each cure: of the light it moves so much goes the pictures' way (bounds; over patches past what it moves); points off a patch; the light over all patches; TRUE WALL LOST, of what is rightly taken; and WRONG LEFT, of what is wrongly (in brackets all of them thinned alike: a cure that does no better is not told by these two from merely letting light by):")
    for x, t in taus.items():
        r = TR.weighed(L, G, R, zone, fold, K, lockbox, base, rest + t, "as they are", x, lambda s: None); b = taken(rest[k], live[k], t[k], y[k], v[k]); p = r.get("those past roofs") or {}; z = thinned(t); o = O[x] = dict(patches=r, thinned=z, lost=1 - b[2] / max(1e-12, a[0]), left=b[3] / max(1e-12, a[1]), took=a, takes=b[2:], unasked=float((v * np.abs(np.exp(-base) - np.exp(-rest - t)) * ~ok).sum() / max(1e-12, (v * np.abs(np.exp(-base) - np.exp(-rest - t))).sum())))
        if "right" in p and p["says"].startswith("nearer as"):  # (tune_gap's doubt of a crown read a quarter off: a wall stops light or it does not)
            p["says"] = "NEARER the pictures"
        say(f"    {x}: " + (f"{pc(p['right'][0], 0)}% ({pc(p['right'][1], 0)} to {pc(p['right'][2], 0)}), {p['says']}; {pc(p['err'][0])} -> {pc(p['err'][1])} over {p['n']:,} patches" if "right" in p else f"moves next to nothing ({p.get('n', 0)} patches)") + (f"; {TG.three(r['all patches']['shift'])}" if "shift" in r.get("all patches", {}) and isinstance(r["all patches"]["shift"], dict) else f"; {100 * (r['all patches']['now'] - r['all patches']['was']):+.2f} points" if "now" in r.get("all patches", {}) else "") + f"; lost {pc(o['lost'], 0)}%; wrong left {pc(o['left'], 0)}%{'' if z is None else f' (all thinned alike to let as much by: {pc(z[0], 0)}% and {pc(z[1], 0)}%)'}.")
    E = TR.lawn(grid, G, A["foot"] | (A["hard"])) if grid else None; O["dropped"] = dropped
    if E is None:
        say("    (the grid does not say where the lawn is: the light on it is not told)"); return O
    from scipy import ndimage
    by = ndimage.distance_transform_edt(~A["foot"]) * .5; P = E[0]; r_, c_ = np.clip(np.round((G["north"][0] - P[:, 1]) / .5).astype(int), 0, G["h"] - 1), np.clip(np.round((P[:, 0] - G["east"][0]) / .5).astype(int), 0, G["w"] - 1); E = (P, by[r_, c_])
    cube = AsLaid(A["wall"], A["foot"], G, K); w = lambda z: along_walls(A, z, K); at = (0., 0., 2); show = [("as they are", w(cube), at)] + [(x, w(z), at) for x, z in many if x.isupper() or "hangs" in x or "boards" in x] + ([("EACH PIECE as all the pictures would have it", w(each(Y)), at), ("all of it, and the worst dropped (by all the pictures)", w(without(bad(np.ones(len(Q["pair"]), bool)), **best)), at)] if Q else []) + [("none at all", w(Walls([], G, K)), at)]; O["lawn"] = TR.on_lawn(E, G, K, show, "as they are", lambda s: say(s.replace("a roof", "one of these walls"))); return O


GONE_AT, FORM_AT = 4, 3                                       # their numbers in `shapes`


# ---------------------------------------------------------------- all of it

def one_map(L, G, m, nm, cols, zone, fold, K, stood=None, lockbox=False, grid=None, say=print):
    """One map asked all of it -> dict"""
    A = apart(G, m, m["W"], m["base"], cols, K); A["hard"] = cols == TR.IN_ROOF; O = dict(n=A["n"], same=A["same"])
    if not A["n"]:
        say(f"  {nm}: the walks put no wall and no deck in it."); return dict(O, named=[])
    if A["same"] < .9:
        say(f"  MIND: only {pc(A['same'], 0)}% of the walls' cells of {nm} are as its record would have them laid.")
    L = TP.rounded(L, K); say("1. WHICH CELLS"); S = charge(L, G, m, A, zone, fold, K, lockbox); O["cells"] = which(S, A, G, nm, stood, say)
    if S is None:
        return dict(O, named=[])
    two = lambda a: np.ascontiguousarray(np.stack([a, a], 1)); R = TG.trace(L, G, two(m["bare"]), two(TR.alike(m["kind"], m["bare"])), K); R["stood"] = None; say(f"2. PIECE BY PIECE, AND WHY (asked from {K['nearest'] * FT:.0f} ft and farther, {K['up']:.0f} degrees up)"); Q = asked_why(L, G, R, A, K, zone, fold, lockbox); O["pieces"], Y = pieces(L, G, S, A, Q, K, stood, nm, say); O["named"] = O["pieces"]["named"]  # noqa: E731
    if K.get("brief"):
        return O
    say(f"3. HOW TALL AND WIDE THEY STAND: tried lower and higher by up to {K['most'] * FT:.1f} ft, their rims in and out. + is too tall, too wide. Right walls ask for nothing"); O["stand"] = tallness(L, G, R, A, K, zone, fold, lockbox, nm, say); say("4. CURES, and 5. what they are worth on the lawn"); O["cures"] = cures(L, G, R, A, Q, Y, K, zone, fold, lockbox, nm, grid, say); return O


def judge(frames, grid, evidence, out, maps, twin_map=None, K=None, lockbox=False, anyway=False, roofs=False, say=print):
    """maps: [(name, light dir)] -> dict of everything told, written to out as json (private: it holds where each piece is)"""
    t0 = time.time(); K, G, L, zone, fold, M, _, cols = TR.ready(frames, grid, evidence, maps, twin_map, {**KNOBS, **(K or {})}, say, anyway); O = dict(v=1, knobs={a: v for a, v in K.items()}, lockbox=lockbox, maps={}); v = os.path.join(evidence or "-", "ev-verdict.u8"); stood = np.fromfile(v, np.uint8) if os.path.exists(v) else None; K.update(roofs=True) if roofs else None; K["anyway"], K["slip"] = K["anyway"] or anyway, max(K["slip"], K["off"])
    for (nm, m), (_, d) in zip(M, maps):
        m["W"], m["base"] = read_walls(d, G); f = os.path.join(d, "light-fused-ground.f32"); m["ground"] = np.fromfile(f, "<f4") if os.path.exists(f) else G["ground"].ravel()
    names, mu, kind = TG.lay_out(M, G); R = TG.trace(L, G, mu, np.stack([TR.alike(kind[:, i], mu[:, i]) for i in range(len(names))], 1).copy(order="C"), K); R["stood"] = None
    say(f"[{time.time() - t0:4.0f} s] THE WALKS' WALLS AND DECKS BESIDE THE PICTURES' SKY: {len(L['C']):,} pictures of {len(L['names'])} {'captures' if L['twin'] else 'walks'}; {R['lines']:,} lines from {K['up']:.0f} degrees up, {pc(float((R['ask'] == 0).mean()) if len(R['ask']) else 0, 0)}% of them could be asked.")
    if not TT.together(R, L, G, zone, fold, K, say) and not K["anyway"]:
        raise SystemExit(1)
    del R
    for (nm, m), (_, d) in zip(M, maps):
        say(f"[{time.time() - t0:4.0f} s] === {nm}"); on = on_roofs(d, G, m, cols, stood, nm, say) if roofs else None; O["maps"][nm] = one_map(L, G, m, nm, cols, zone, fold, K, stood, lockbox, grid, say)
        if roofs:
            O["maps"][nm]["on the lidar's roofs"] = on
    O.update(ok=True, s=time.time() - t0); TG.write(out, O); say(f"[{O['s']:4.0f} s] told."); return O


# ---------------------------------------------------------------- made-up lots with a known truth

HOUSE = ((-12., 6., 20., 11., 7.5, 3.0, 5 / 12),)              # tune_roof's first house: the one the lidar has
RIGHT = dict(shed=(4, 7, 6, 8.5, 0, 3), add=(-5.5, -2.5, 3, 7, 0, 3), wall=(-8, 2, -12, -11.5, 0, 3), wall2=(14, 14.5, -8, 0, 0, 3), barn=(8, 12, -18, -14, 0, 4))      # m from the lot's middle: e, e, n, n, from, to. On the half-metre squares, as tall as whole cells: what fuse.js can lay without a fault


def _lay(Y, boxes, over=(), decks=(), foot=False):
    """A record of boxes, as tune-walls.mjs tells it of foot squares: the share of each column covered, the tops (from the ground), and whether it is called a roof over open air (foot: every foot square a thing reaches a fifth into is drawn whole, as the walks do) -> fields (columns, 8)"""
    from scipy import ndimage
    at = Y["at"]; o = (np.arange(10) + .5) / 20 - .25; E, N = Y["E"] - at[0], Y["N"] - at[1]; W = np.zeros((E.size, 8))
    for nm, b in boxes.items():
        b = (*(f(x / .3048 + y) * .3048 for x, f, y in zip(b, (math.floor, math.ceil) * 2, (.2, -.2) * 2)), *b[4:]) if foot else b; s = (((E[..., None] + o > b[0]) & (E[..., None] + o < b[1])).mean(-1) * ((N[..., None] + o > b[2]) & (N[..., None] + o < b[3])).mean(-1)).ravel(); j = 3 if nm in decks else 0; k = s > 0; W[k, j] = np.minimum(1, W[k, j] + s[k]); W[k, j + 1] = np.maximum(W[k, j + 1], b[5]); W[k, j + 2] = np.where(W[k, j + 2] > 0, W[k, j + 2], b[5]); W[k, 6] = np.maximum(W[k, 6], float(nm in over)) if not j else 0
    W[:, 7] = (ndimage.distance_transform_edt(W[:, 0].reshape(E.shape) > .99) * .5 > .8).ravel(); return W


def _lot(seed, true, tools=None, hedge=None, away=(1.6, 14.), n=160, trees=9):
    """One house of the lidar's, bare trees, and `true` boxes the lidar has not (each a solid, or a slab in the air), and the pictures of it all, nothing wrong yet"""
    foot = [((b[0] + b[1]) / 2, (b[2] + b[3]) / 2, 0., b[1] - b[0], b[3] - b[2], 3., .4) for b in true.values()]; Y = TR._world(seed, n, HOUSE + tuple(foot), trees, away, tools); at = Y["at"]; half = lambda b: [[1, 0, 0, at[0] + b[1]], [-1, 0, 0, -at[0] - b[0]], [0, 1, 0, at[1] + b[3]], [0, -1, 0, -at[1] - b[2]], [0, 0, 1, at[2] + b[5]], [0, 0, -1, -at[2] - b[4]], [0, 0, 0, 1.]]      # noqa: E731
    Y["houses"], Y["B"] = HOUSE, np.concatenate([TR._bodies(HOUSE, at), np.array([half(b) for b in true.values() if len(b) == 6], float)]); roof = np.zeros_like(Y["roof"]); Y["eyes"](Y["C"], Y["R"], Y["f"], *roof.shape[1:], 5, Y["B"], roof); Y["roof"] = roof
    if hedge is not None:                                         # a tall hedge of twigs, half of the light through it
        g = np.random.default_rng(seed + 9); e0, e1, n0, n1, _, top = hedge; m = int(260 * (e1 - e0) * (n1 - n0) * top); a = at + np.stack([g.uniform(e0, e1, m), g.uniform(n0, n1, m), g.uniform(0, top, m)], 1); d = g.normal(size=(m, 3)) * .2; Y["bare"] = Y["bare"] * Y["many"](a, a + d, np.full(m, .006), Y["C"], Y["R"], 229., 240, 320, 4)
    return Y


def _made(Y, W, seed=7):
    """The map: the lidar's roof and trees, and the walks' walls laid on it as fuse.js lays them"""
    m, cols, _ = TR._map(Y, seed=seed); G = Y["G"]; m["ground"] = G["ground"].ravel(); m["base"], m["W"] = m["bare"].copy(), W; W[np.isin(cols, (TR.IN_ROOF, TR.LOW)).ravel()] = 0; a, b = as_live(W, m["ground"], G); v = m["base"].reshape(-1, G["nz"]); v = np.minimum(HARD, a * HARD + (1 - a) * v + b); m["kind"] = np.where((a > 0) & (v >= HARD / 2), TG.BUILT, np.where((a > 0) | (b > 0), TG.PART, m["kind"].reshape(v.shape))).astype(np.uint8).ravel(); m["bare"] = v.astype(np.float32).ravel(); return m, cols


def _ask(Y, L, m, cols, K, say=lambda s: None, stood=None):
    G = Y["G"]; L = TG.placed(L, K); zone, fold = TG.tiles_of(G, {"twin": False}, None); return one_map(L, G, m, "it", cols, zone, fold, K, stood, say=say)


def _case(what, seed=3, tools=None, **kw):
    """One cause put in alone -> the lot, its record's fields, how the pictures are spoilt"""
    true, rec, over, decks, hedge, away, spoil = dict(RIGHT), None, (), (), None, (1.6, 14.), {}
    if what == "top":
        true = {a: (*b[:5], b[5] - .75) for a, b in RIGHT.items()}
    elif what == "tall":
        rec = {a: (*b[:5], b[5] + 1) for a, b in RIGHT.items()}
    elif what == "rim":                                           # every thing reaches 6 in into the columns beside it
        true = {a: (b[0] - .15, b[1] + .15, b[2] - .15, b[3] + .15, *b[4:]) for a, b in RIGHT.items()}
    elif what == "hangs":
        rec = dict(RIGHT, porch=(3, 8, -5, -1, 0, 3), porch2=(-2, 2, 12, 16, 0, 4)); over = ("porch", "porch2"); true = {**RIGHT, "porch": (3, 8, -5, -1, 2.7, 3), "porch2": (-2, 2, 12, 16, 3.7, 4)}
    elif what == "gone":
        rec = dict(RIGHT, false=(4, 10, -3, -2.5, 0, 3), false2=(-1, 2, 12, 14, 0, 4))
    elif what == "else":
        rec = {**RIGHT, "shed": (5, 8, 7, 9.5, 0, 3), "barn": (7, 11, -17, -13, 0, 4), "wall2": (15, 15.5, -8, 0, 0, 3)}
    elif what == "hedge":
        hedge = RIGHT["wall"]; true["wall"] = RIGHT["wall"] + (0,); rec = dict(RIGHT)
    elif what == "boards":
        true = {**RIGHT, "deck": (3, 8, -5, -1, 2.05, 2.15), "deck2": (-2, 2, 12, 16, 3.05, 3.15)}; rec = dict(true); decks = ("deck", "deck2")
    elif what == "under":                                         # 4 in under the cell's top, and pale as below: the laying's tops are filled over, and it is not their fault
        true = {a: (*b[:5], b[5] - .1) for a, b in RIGHT.items()}
    elif what in ("cameras", "pale"):
        away, spoil = (.7, 4.), dict(shift=5, turn=.5, each=(4., 1.), wrong=.10) if what == "cameras" else {}
    elif what in ("drawn", "mixed"):                              # things as they come: any height, any place, a fence a foot thick; and drawn by the foot, without a fault but fuse.js's own
        g = np.random.default_rng(seed); true = {a: (*(x + y for x, y in zip(b[:4], np.repeat(g.uniform(0, .5, 2), 2) - ([.1, .3, .1, .3] if "wall" in a and what else [0] * 4))), 0, b[5] - g.uniform(0, 1)) for a, b in RIGHT.items()}; true = {a: (b[0], max(b[1], b[0] + .25), b[2], max(b[3], b[2] + .25), *b[4:]) for a, b in true.items()}
        if what == "mixed":                                       # one fault of its own to each thing but the shed
            rec = dict(true); rec["barn"] = (*true["barn"][:5], true["barn"][5] + 1); rec["false"] = (4, 10, 2, 2.6, 0, 3.4); rec["wall2"] = (true["wall2"][0] + 1.2, true["wall2"][1] + 1.2, *true["wall2"][2:]); true["porch"] = (3, 8, -5, -1, 2.5, 2.8); rec["porch"] = (3, 8, -5, -1, 0, 2.8); over = ("porch",); true["deck"] = rec["deck"] = (-2, 2, 12, 16, 3.2, 3.3); decks = ("deck",); hedge = (*rec["wall"][:5], 3.); true["wall"] = rec["wall"] = (*rec["wall"][:5], 3.); true["wall"] += (0,)
    Y = _lot(seed, true, tools, hedge, away, **kw); Y["true"] = true
    if what in ("pale", "under"):                                            # a fifth of what stands named sky, in blotches: windows, a white wall in the sun
        Y["pale"] = .2
    Y["rec"] = rec or true; return Y, _lay(Y, rec or true, over, decks, foot=what in ("drawn", "mixed")), spoil


def _shot(Y, spoil):
    """The pictures, spoilt; and with `pale` that share of the blocks well within what stands named sky"""
    from scipy import ndimage
    L = TR._spoil(Y, **spoil)
    if Y.get("pale"):
        g = np.random.default_rng(8); b = ndimage.gaussian_filter(g.normal(size=Y["roof"].shape), (0, 2, 2)); k = Y["roof"] < .5; k = (k & (b > np.quantile(b[k], 1 - Y["pale"]))).ravel(); L["lit"][k] = 245; L["px"][k] = 240
    return L


CASES = dict(right=None, top=TOP, tall=TALL, rim=RIM, hangs=HANGS, gone=GONE, **{"else": ELSE}, hedge=PLANT, boards=DECK, cameras=None, pale=None, under=None)


def _disk(d, Y, L, m, cols, twin=True):
    """All of it from files, as the other tools write them -> main's words"""
    words = TR._disk(d, Y, L, [("made-up", (m, cols), None)], twin); m["W"].astype("<f4").tofile(f"{d}/made-up/light-walls.f32"); m["base"].astype("<f4").tofile(f"{d}/made-up/light-walls-base.f32"); m["ground"].astype("<f4").tofile(f"{d}/made-up/light-fused-ground.f32"); return words


def selftest(say=print):
    import shutil
    import tempfile

    import numba
    t0 = time.time(); clock = lambda: f"[{time.time() - t0:3.0f} s]"; K = {**TG.KNOBS, **TT.KNOBS, **TP.KNOBS, "common": 0, **TR.KNOBS, **KNOBS, "draws": 60, "lines": 40000, "brief": True}; numba.set_num_threads(max(1, min(4, numba.config.NUMBA_NUM_THREADS))); tools, lots, words = None, {}, {}      # noqa: E731

    # ---- EACH CAUSE PUT IN ALONE IS NAMED, AND NO OTHER; right walls, cameras that are out, and pale walls name none
    for what, i in CASES.items():
        Y, W, spoil = _case(what, 3, tools); tools = (Y["eyes"], Y["many"]); L = _shot(Y, spoil); m, cols = _made(Y, W); lots[what] = (Y, L, m, cols); o = _ask(Y, L, m, cols, K)
        if what == "right":                                       # the live rule's cells, cell by cell; and laid again as columns: the same light
            A = apart(Y["G"], m, m["W"], m["base"], cols, K); g = np.random.default_rng(0); C = np.stack([Y["at"][0] + g.uniform(-16, 16, 4000), Y["at"][1] + g.uniform(-16, 16, 4000), np.full(4000, TG.GROUND + 1.5)], 1); e, z = np.radians(g.uniform(20, 80, 4000)), g.uniform(0, 2 * math.pi, 4000); D = np.ascontiguousarray(np.stack([np.cos(e) * np.sin(z), np.cos(e) * np.cos(z), np.sin(e)], 1)); fr = np.arange(4000, dtype=np.int32); K0 = dict(K, start=0.); a = AsLaid(A["wall"], A["foot"], Y["G"], K0).tau(C, fr, D); b = laid(A, Y["G"], K0, exact=False, half=False, plane=False).tau(C, fr, D); assert A["same"] == 1 and (a > .1).sum() > 200 and np.allclose(a, b, atol=2e-3), ("walls laid as columns do not stop what their cells do", A["same"], np.abs(a - b).max())
        p = o["pieces"]; words[what] = o["named"]; ok = o["named"][:1] == ([CAUSES[i]] if i else []) and (i is not None or not o["named"]); say(f"{clock()} {what}: phantom {pc(p['much'], 0)}% of what the walls stop, {pc(p['low']['much'], 0)}% taken beyond the pictures; named: {', '.join(o['named']) or 'none'}"); assert ok, (what, o["named"], p["share"], p["low"])
        assert abs(sum(p["by"].values()) - o["cells"]["phantom"]) < 1e-9 + 1e-3 * o["cells"]["phantom"] and all(abs(sum(x["phantom"] for x in v.values()) - o["cells"]["phantom"]) < 1e-9 + 1e-3 * o["cells"]["phantom"] for v in o["cells"]["by"].values()), "the ledger does not add up to the phantom light"

    # ---- FAULTS PUT IN ON PURPOSE: each must make a check above fail
    space = globals(); lay, cut, ask, sure = laid, apart, asked_why, KNOBS["better"]; caught = []; again = lambda what: (lambda o: o["named"][:1] == ([CAUSES[CASES[what]]] if CASES[what] else []))(_ask(*lots[what], K))  # noqa: E731

    def bright(L, G, R, A, K, *a):                                # the pictures' dark heard as sky, and sky as dark
        return ask(L, G, {**R, "lit": 1 - R["lit"]}, A, K, *a)
    for nm, put, what in (("the walls raised where they are said to be lowered", lambda: space.update(laid=lambda *a, lower=0., **k: lay(*a, lower=-lower, **k)), "tall"), ("a thing that hangs filled down to the grass", lambda: space.update(laid=lambda *a, hollow=None, **k: lay(*a, **k)), "hangs"), ("what is gone still standing", lambda: space.update(laid=lambda *a, keep=None, **k: lay(*a, **k)), "gone"),
                          ("a deck's boards left a metre thick", lambda: space.update(laid=lambda *a, plane=True, **k: lay(*a, plane=False, **k)), "boards"), ("sky and dark changed about", lambda: space.update(asked_why=bright), "right"), ("the walls' own light left in the rest of the map", lambda: space.update(apart=lambda *a: (lambda A: dict(A, rest=np.ascontiguousarray(A["rest"] + A["wall"])))(cut(*a))), "gone")):
        put(); bad = again(what); space.update(laid=lay, apart=cut, asked_why=ask); caught.append(not bad); say(f"{clock()} {nm}: {'NOT CAUGHT' if bad else 'caught'}")
    assert all(caught) and KNOBS["better"] == sure, "a fault put in on purpose goes unseen"

    # ---- THE WALLS ON THE LIDAR'S OWN ROOFS, told when asked for: three metres of wall over a roof where the twin saw air, and lower ones under it; a wall that is laid there gets a place of its own; not asked for, not a word of it
    Y, L, m, cols = lots["right"]; G = Y["G"]; d = tempfile.mkdtemp(prefix="tune-walls-on-"); lines = []
    try:
        on = np.flatnonzero((cols == TR.IN_ROOF).ravel()); hi, lo_ = on[:40], on[40:60]; g = m["ground"]; nz = G["nz"]; top = (nz - (m["bare"].reshape(-1, nz)[on] >= HARD / 2)[:, ::-1].argmax(1)) * G["dz"] + G["z0"] - g[on]; W = np.zeros((len(m["W"]), 8), np.float32); W[on[:60], 0] = 1; W[hi, 1] = top[:40] + 3; W[lo_, 1] = np.maximum(.5, top[40:60] - 2); W.astype("<f4").tofile(f"{d}/light-walls-roofed.f32"); st = np.zeros(len(m["bare"]), np.uint8).reshape(-1, nz); st[hi] = 3; o = on_roofs(d, G, m, cols, st.ravel(), "it", lines.append); q = next(iter(o["twin"].values()))
        assert o["columns"] == 60 and abs(o["over"][1] - 3 * FT) < .05 and abs(o["taller"] - 2 / 3) < 1e-6 and abs(o["lower"] - 1 / 3) < 1e-6 and q[2] >= 80 and not q[0] and not q[1], (o, q)
        a, b = apart(G, m, m["W"], m["base"], cols, K), apart(G, m, np.where(W > 0, W, m["W"]), m["base"], cols, dict(K, roofs=True)); assert a["places"] == PLACES and a["place"].max() <= 2 and (b["place"][on] == 3).all() and b["places"][3] == ON_ROOF and all(len(x) < 890 for x in lines); say(f"{clock()} walls on the lidar's own roofs: {o['columns']} columns told, {100 * o['taller']:.0f}% of them taller than it, {q[2]} of the cells over it in empty air")
        W[:] = 0; W.tofile(f"{d}/light-walls-roofed.f32"); assert on_roofs(d, G, m, cols, None, "it", lines.append)["columns"] == 0
    finally:
        shutil.rmtree(d, ignore_errors=True)

    # ---- FROM FILES TO FILES: things as they come, a fault to most; the cures, and the sun on the lawn beside the truth
    d = tempfile.mkdtemp(prefix="tune-walls-"); lines = []
    try:
        Y, W, spoil = _case("mixed", 3, tools); L = _shot(Y, spoil); m, cols = _made(Y, W); o = main([*_disk(d, Y, L, m, cols), "--draws", "60", "--lines", "30000", "--lockbox"], lambda x: lines.append(x)); M = o["maps"]["made-up"]; p, c = M["pieces"], M["cures"]; at = Y["at"]; near = lambda b: min(p["each"], key=lambda q: math.hypot(q["at"][0] - at[0] - (b[0] + b[1]) / 2, q["at"][1] - at[1] - (b[2] + b[3]) / 2)); got = {x: near(Y["rec"][x])["cause"] for x in ("barn", "false", "deck")}; say(f"{clock()} from files, a fault to each of most things: {', '.join(f'{a}: {b}' for a, b in got.items())}; the worst 3 of {M['n']} pieces hold {pc(p['worst']['3'] / M['cells']['phantom'], 0)}%"); assert json.load(open(f"{d}/out.json"))["ok"] and got == dict(barn=CAUSES[TALL], false=CAUSES[GONE], deck=CAUSES[DECK]), got
        own, every = (next(c[x] for x in c if x.startswith(y)) for y in ("ITS OWN HEIGHT", "EACH PIECE")); assert own["patches"]["those past roofs"]["right"][0] > .7 and every["left"] < own["left"] < 1 and c["no walls and no decks at all"]["lost"] == 1 and "lawn" in c, (own, every)
        o = main([*_disk(d, *lots["right"], twin=False), "--draws", "60", "--lines", "30000", "--lockbox"], lines.append)["maps"]["made-up"]; assert not o["named"] and o["stand"]["all of them"]["says"].startswith("NOT TOLD"), (o["named"], o["stand"]["all of them"]["says"]); say(f"{clock()} the right walls by two walks' photos and no twin: none named, {o['stand']['all of them']['says']}")
        assert all(len(x) < 890 for x in lines) and not any(w in x.lower().replace(",", " ").split() for w in ("north", "east", "west", "nan") for x in lines), ("a line too long for the log, or one that names a direction", max(lines, key=len))
        say(f"tune_walls: ok ({time.time() - t0:.0f} s)")
    finally:
        shutil.rmtree(d, ignore_errors=True)
    return lines


# ---------------------------------------------------------------- called by hand or by a workflow

USAGE = "tune_walls: <skyframes.npz | gapphotos.npz> <grid dir> <evidence dir, or -> <out.json> --map <name> <light dir, with tune-walls.mjs's files> [--map ..] [--twin-map <json>] [--lockbox] [--anyway] [--roofs: the walls on the lidar's own roofs too, tune-walls.mjs --roofs out] [--<knob> <v>] | --selftest"


def main(a, say=print):
    if a[:1] == ["--selftest"]:
        selftest(say); return dict(ok=True)
    rest, maps, K, kv, i, all_ = [], [], {}, {}, 0, {**TG.KNOBS, **TT.KNOBS, **TP.KNOBS, **TR.KNOBS, **KNOBS}
    while i < len(a):
        if a[i] == "--map" and i + 2 < len(a):
            maps.append((a[i + 1], a[i + 2])); i += 3
        elif a[i] in ("--lockbox", "--anyway", "--roofs"):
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
