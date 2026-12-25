#!/usr/bin/env python3
"""
THE WALKS' PHOTOS AS A SCANNER: HOW DENSE EACH PIECE OF A BARE CROWN IS, SOLVED FOR FROM ALL THE LINES THAT CROSS IT (core session, 2026-12-24; docs/TWIN-TUNING.md).

The shade map reads too dark, and tune_gap.py says where: the lidar's shade is smeared, too much where the pictures show clear sky and too little where they show little. One number for all plant cannot mend that. But a photo that looks up through a bare tree
measures, block by block of about a degree, the share of the light that comes along that line, and hundreds of such lines from many places cross each crown. So each piece of it can be solved for, as a scanner does it: where every line through a piece is lighter than
the model says it thins or goes, where they are darker it thickens. It begins from the cells there are, the lidar's and the walks' own, and moves them no farther than the pictures push.

  python -I scan/tools/tune_thin.py fit <photos.npz> <grid dir> <evidence dir, or -> <light dir in> <light dir out> [--leave <i,j>] [--<knob> <v>]
  python -I scan/tools/tune_thin.py cross <photos.npz> <grid dir> <evidence dir, or -> <light dir in> <out.json> [--<knob> <v>]
  python -I scan/tools/tune_thin.py --selftest

  photos.npz     tune_gap.py photos' (the AR walks' own photos). NEVER the twin's frames: those are the judge.
  light dir      tune-score.mjs light's. Out comes another: light-fused-bare.f32 changed in the plant cells (kinds 1 and 2), all else copied, what was done in light.json (`thin`). So tune_gap.py judge takes it as one more --map.
  INTO THE MAP   scan/tools/plants-solved.mjs makes the words for a map's record of the light dir that came in and the one that came out (S4, SOLVE_ON); a light dir made with such words is refused here: a solve begins from the cells as the lidar and the walks have them.
  evidence dir   the score run's (its tiles and folds; "-" on a lot with no twin). What the twin itself has as built is left out of what is TOLD, as tune_gap does; the fit does not hear of it (--twin 1 lets it), for that word comes from the judge's own captures.
  --leave        the walks, by their numbers in the file (0, 1 ..), whose photos the fit does not hear; how it does on them is told.
  cross          each walk (or, with --folds n, each n-th part of them) left out in turn, fitted on the rest, asked of the one left out; all together through tune_gap's own patches, bounds and `beside`, so the words mean the same.

THE SOLVE. Light along a line is exp(-sum of mu x metres). Unknown: one factor for each block of cells (`block` m a side, the lidar's plant and the walks' own apart), never under nothing nor over `most`. Sought: the least of
    the model's light less the picture's, squared, over spots of `spot` degrees seen from one place (a place that saw a spot in ten photos counts it once), and `steady` times the same over `broad` degrees,
    + `hold` x (factor - 1) squared, + `smooth` x (its difference to its neighbours') squared.
  WHY NOT LINE BY LINE: the walks stand 3 to 8 inches off, the cameras half a degree, and a twig is not where a cell is.
  WHY THE WIDE ASKING: a crown a foot out of its place is wrong twice in the small, once too dark and once too light, and the least error in the small is then had by making it thinner than it is. Over 30 degrees the two cancel, and what is left is how much light there is.
    With few photos it matters most: on 60 of them a made-up wood with everything wrong at once came out 5.7 points off a patch with it and 7.0 without, a spot of its lawn 4.0 to 4.8 off and 4.4 to 5.8 (the self-test's own rows).
  STOPPED, unless --anyway 1, where the photos and the map have nothing to do with each other (`together`): photos of another lot would be followed gladly, and `cross` would call that NEARER.
  FIRST ONE NUMBER A LOT for the lidar's plant and one for the walks' own (by the wide asking alone, held a little to 1): the factors begin from there, and a block seen from fewer than `places` tiles of 3 m stays there, for nothing is known of it but its kind.
    (Not the walks' own low plant, under 6.6 ft: fuse.js gives it a hedge's density, no picture looks through it against the sky, and a number asked of crowns says nothing of it. It stays as it was.)
    THAT NUMBER BY ITSELF IS NOT TO BE TAKEN FOR THE CURE: phantom crowns pull it down, and all that truly stands is then made too thin with them (three phantom crowns: the lawn 5 points off a spot before, 7 with the number alone, 2 solved). --rounds 0 writes the map with it and nothing more, to be set beside the solved one: what is left between the two is no thinning.
  A block "not asked" (tune_gap's word: past the picture's edge, too far from a believed sky, beside a piece refused) says nothing. Lines that meet something built, or that leave the grid low, are left out as tune_gap leaves them out, by its own code.
THE LOCK BOX (evidence given): fold 3 is in no error told here, by tune_gap's rule. But the fit hears it, and it is in the number a lot, the counts of cells and the light on the lawn, which are of the whole lot. --box 1 leaves it out of the fit too: its lines are not heard and its cells get the one number a lot and nothing more.
--add 1 MAY PUT PLANT WHERE THE MODEL HAS NONE: only into empty cells 6.6 ft up and more that lie on lines from 3 or more tiles of 3 m along which the picture is much darker than the solved model (by 15 points and three tenths), and that next to no place saw the
  clear sky through (one tile in ten). In the copy in leaf such a cell gets what it got bare, for no more is known; it is called the walks' own plant. On made-up woods it gave back most of a crown that was missing (a patch 11.0 off and 3.9, a spot of the lawn 3.0 and
  1.2, in the wood where it told most) and cost nothing to a sixth of a point a spot where none was. Off by default: it has not been asked of a real lot.
--leaf 1 EMPTIES IN LEAF what the solve empties bare: only a block of which under a tenth is left and under .03 a metre (as thin as bare plant was ever measured, 6.39: .03 to .17), crossed by 40 lines and more from 4 tiles and more, THREE IN TEN OF WHICH SEE CLEAR SKY.
  A crown that is not there bare is not there in June. Off by default: the copy in leaf is otherwise not touched, thinned or not.
  AND NOTHING THAT STANDS WITHIN A METRE OF THE CELL (`twig`, `stands`): a crown's last twigs let nearly all of the light through bare and read as clear sky, and in June they carry leaves. On the first lot the rule without it took 1.6% of the cells in reach, but 6.2% of what those stop in leaf (2026-12-24); with it, in the wood below, every cell it empties
  is still a phantom's and 37% of the phantoms' cells go, not 61. THE MAP'S UPDATE RUNS WITHOUT --leaf ALL THE SAME (docs/TWIN-TUNING.md 6.52): no photo here was taken in leaf, and June is not to be changed by bare ones until something in leaf has judged it.
  (The tenth and the lines alone would not do. A third of the lidar's shade is in cubes called solid (6.48): a twentieth of a solid cube is a bare crown as it should be; and beside such cubes, which the solve can thin only so far, it takes a true crown down to nothing to make up for them. On the second reader's two lots
  with such cubes 53 and 77% of the cells so emptied truly held plant, 7 and 3% of all the summer's crowns within the photos' reach, and in the wood below, one cell in ten called solid, 8.5% of all that stands. Asked for clear sky through it as well: none on either, and a thousandth of the wood; and nine tenths of the phantoms' cells it took before still go. No picture in leaf can
  judge this, so it is held to what was seen: nothing is there means that the sky was seen there.)

HOW THE NUMBERS WERE CHOSEN: on made-up woods (every way of being wrong in the self-test's table, two seeds, cameras as real ones, 1 degree and 6 in out, 2 degrees and 12 in out), by photos NOT fitted on and by the light on the lawn, never by the fit's own error.
  It is flat about them: hold and smooth .1 / .3 / 1 / 3 gave 4.9 / 5.0 / 5.3 / 5.8 points off a patch and 2.70 / 2.67 / 2.73 / 2.88 off a spot of lawn, blocks of .5 / 1 / 2 m 5.2 / 5.0 / 5.1, spots of 2 / 3 / 5 degrees 4.9 / 5.0 / 5.2. Taken: what does least to a map that is right
  when the cameras are bad (held at .1 it is made 1.7 points a spot worse by cameras 2 degrees out, at .3 1.4). `steady` 0 and 100 are both worse, 3 to 30 alike; 10 rounds do what 60 do.

WHAT IT DOES, by the table --selftest prints (photos of two other walks; the lawn between the trees against the true cells), and by three more woods that no number was chosen on:
  - crowns out of place, smeared, phantom, too dense: a patch is off by a third to three quarters less and a spot of the lawn by a quarter to nine tenths; the lawn as a whole comes to within a point of the truth where it was 3 to 12 too dark (crowns 1 to 3 ft out of place alone: right before, a point too light after);
  - A MAP ALREADY RIGHT is as near the photos as it was (3.0 and 2.9; 3.3 with cameras a degree out), but its lawn is moved by 1 point a spot, half a point too light: the price of asking (against its own cells; against the light itself it gains, as said below);
  - A CROWN THAT IS MISSING is not mended without --add, and the lawn about it comes out a little worse (a spot 1.3 to 2.2 off, 2.2 to 3.0 after);
  - 60 photos do most of it, 200 more, 600 a little more. What counts is from how many places they were taken: how much of a real lot's plant is seen from two at all is not known yet, and `fit` says it.

READ AGAIN BY A SECOND READER ON LOTS OF HIS OWN (2026-12-24: six of them, 200 ft square; the truth in cubes of 5 in, bunched as twigs are; two trees felled and one grown since the flight, two evergreens, a house; a laser of 3 pulses a square metre through the shade map's own rule; 240 photos of 5 walks; judged on two
  other walks and by the sun's own rays to 200 spots of ground). Such a map is too dark by itself, with nothing put in on purpose:
    | the map | error a patch, other photos | their light | the ground less the truth, sun 27 / 45 / 65 | a spot of ground off by |
    | as it was | 8.7 | -2.1 | -2.9 / -2.7 / -2.0 | 6.2 / 6.3 / 5.7 |
    | the one number a lot alone | 7.9 | +1.0 | 0.0 / +0.1 / +0.4 | 5.4 / 5.6 / 5.3 |
    | solved | 5.9 | +1.3 | +0.1 / +0.2 / +0.4 | 5.0 / 4.8 / 4.3 |
    | --add 1 | 5.4 | +0.9 | -0.2 / -0.2 / +0.2 | 4.9 / 4.6 / 4.1 |
    | --add 1 --block 2 | 5.0 | +0.9 | -0.2 / -0.1 / +0.2 | 4.7 / 4.4 / 3.9 |
    | the same, photos of two walks only | 6.4 | +0.8 | -0.3 / -0.2 / +0.2 | 5.3 / 5.1 / 4.6 |
    | cells that are right | 3.0 | -0.4 | -2.7 / -2.4 / -1.6 | 4.0 / 3.1 / 2.0 |
  So the gain is there and is not only thinning, but it is SMALLER ON THE GROUND than on the wood above: about half of what such cells could give at all. --add 1 and --add 1 --block 2 were better than the plain solve on all six, the last by tune_gap's own word (`beside`) NEARER than the map as it was on six of six, the plain solve on four.
  AND A RIGHT MAP IS NOT MADE WORSE when it is held against the light and not against its own cells: they are 2 points too dark by themselves, for twigs stand in bunches, and the photos mend that (a spot 3.0 off and 2.5 after).
  THE ONE NUMBER A LOT IS HARD ON TREES NOBODY SAW: felled ones pull it down, and what the trees that do stand stop came out 58% off a tree with it, 49 as it was, 48 with --common 0; on the ground about the walks the two were alike. Where `fit` says that few cells are seen from places enough, ask --common 0 too.

WHAT IT CANNOT SAY
  - how dense a crown is where no photo looks through it, or all from one side. A line says how much stands along it, never where: a phantom crown seen from one end stays as a streak;
  - how it is in leaf;
  - what stands where the model has nothing (without --add): the blocks beside a missing crown are made denser to answer for it, and its own place stays light;
  - whether the pictures' own reading is right: every number leans on tune_gap's reading of how much sky a pixel holds, a quarter off as may be;
  - THAT ALL THE WALKS ARE WRONG ALIKE. Every walk 2 ft off the same way: the solve pulls the crowns after them, `cross` calls that NEARER, and the lawn is 2 to 3 points a spot worse. `cross` tells whether other photos of the same crowns are followed better, no more. The judge is
    tune_gap.py on the twin's frames, whose cameras are placed by another road, or another lot.
The files are PRIVATE. The log holds counts, shares, inches, degrees and seconds only.
"""
import json
import math
import os
import shutil
import sys
import time

# (before numpy: one thread for its sums, for they are small and the solver's come out the same everywhere)
os.environ["OPENBLAS_NUM_THREADS"] = "1"
os.environ.setdefault("NUMBA_NUM_THREADS", str(min(4, os.cpu_count() or 1)))
import numpy as np  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import tune_gap as TG  # noqa: E402

FT, pc = TG.FT, TG.pc
OURS, WALKS, NEW = TG.OURS, TG.WALKS, 6                 # tune_gap's kinds; and plant put where the model has none (never written so)
KNOBS = dict(
    block=1.0,                  # m a side: the cells of one such block thin and thicken together (.5, 1 or 2)
    spot=3.0,                   # degrees of sky the picture and the model are held to each other over
    broad=30.0, steady=10.0,    # and once more over this many degrees, weighing so much more (not tune_gap's `wide`, which is of the judging)
    hold=.3, smooth=.3,         # how hard a block is held to the one number a lot, and to its neighbours
    places=2,                   # tiles of 3 m a block must be seen from, or it gets the one number a lot
    most=4.0, cap=2.3,          # a block is thickened so many times at most, and no cell of it past so much a metre
    rounds=25,                  # of the solver: past 10 nothing moves that a photo left out would notice
    common=1, sure=.05,         # 1: the one number a lot first; how hard it is held to 1
    low=2.0,                    # m over the ground: the walks' own plant under it keeps its density, whatever number a lot the rest of it gets
    twin=0, anyway=0,           # 1: the twin's word on what is built says which lines are heard too; 1: goes on where the pictures and the map have nothing to do with each other
    still=0,                    # 1: that low plant is not solved for either, cell by cell (still_): it stops what it stops, as what is built in part does. For the map's update, whose record says nothing of it and whose fusing never changes it
    add=0, leaf=0, box=0, folds=0, jobs=4)
ADD = dict(up=2.0, tiles=3, by=.15, of=.7, clear=.95, see=.1, mu=.1, hold=.2)      # --add's rule; mu: the unit its blocks are counted in
GONE = dict(left=.1, rest=.03, tiles=4, lines=40, clear=.3, sky=.95, twig=1., stands=.06)      # --leaf's rule: under a tenth of it left, and under so much a metre; seen so often; three in ten of those lines see clear sky; and no plant that still stands (over `stands` a metre) within `twig` metres of the cell
LAWN = (27., 45., 65.)                                                             # how high the sun stands where the light on the ground is asked: a winter noon, a spring one, a summer one
_K = {}


def kernels():
    if _K:
        return _K
    from numba import njit, prange

    @njit(parallel=True, cache=False)
    def segs(C, fr, D, of, m, x0, n1, de, dn, z0, dz, h, w, nz, start, ptr, idx, val, write):
        """The blocks each line runs through and what they stop of it (the steps of tune_gap's `walk`): once to count (ptr[a + 1]), once to write"""
        for a in prange(len(D)):
            c = fr[a]; vx, vy, vz = D[a, 0] / de, -D[a, 1] / dn, D[a, 2] / dz; px, py, pz = (C[c, 0] - x0) / de + vx * start, (n1 - C[c, 1]) / dn + vy * start, (C[c, 2] - z0) / dz + vz * start; i, j, k = int(math.floor(px)), int(math.floor(py)), int(math.floor(pz)); sx, sy = 1 if vx > 0 else -1, 1 if vy > 0 else -1; t = 0.
            nx = (i + 1 - px) / vx if vx > 0 else (i - px) / vx if vx < 0 else np.inf; ny = (j + 1 - py) / vy if vy > 0 else (j - py) / vy if vy < 0 else np.inf; nk = (k + 1 - pz) / vz; last = -1; o = ptr[a] - 1 if write else 0
            while 0 <= i < w and 0 <= j < h and k < nz:
                e = min(nx, ny, nk)
                if k >= 0:
                    q = (j * w + i) * nz + k; b = of[q]
                    if b >= 0:
                        if b != last:
                            o += 1; last = b
                            if write:
                                idx[o] = b; val[o] = 0
                        if write:
                            val[o] += m[q] * (e - t)
                t = e
                if nx <= ny and nx <= nk:
                    i += sx; nx += 1 / abs(vx)
                elif ny <= nk:
                    j += sy; ny += 1 / abs(vy)
                else:
                    k += 1; nk += 1 / vz
            if not write:
                ptr[a + 1] = o

    @njit(parallel=True, cache=False)
    def stops(ptr, idx, val, f):
        """What each line is stopped by, were the blocks so many times as dense"""
        o = np.zeros(len(ptr) - 1)
        for a in prange(len(o)):
            s = 0.
            for i in range(ptr[a], ptr[a + 1]):
                s += val[i] * f[idx[i]]
            o[a] = s
        return o

    @njit(parallel=True, cache=False)
    def back(ptr, idx, val, g, n):
        """What each line asks of the blocks it runs through, added up (in 8 parts whatever the machine, so that the sums come out the same everywhere)"""
        o = np.zeros((8, n)); N = len(ptr) - 1
        for p in prange(8):
            for a in range(N * p // 8, N * (p + 1) // 8):
                if g[a] != 0:
                    for i in range(ptr[a], ptr[a + 1]):
                        o[p, idx[i]] += val[i] * g[a]
        return o.sum(0)

    @njit(cache=False)
    def seen(ptr, idx, val, order, tile, n):
        """From how many tiles each block is seen, and by how many lines (order: the lines, tile by tile)"""
        last, o, k = np.full(n, -1), np.zeros(n, np.int64), np.zeros(n, np.int64)
        for a in order:
            for i in range(ptr[a], ptr[a + 1]):
                b = idx[i]; k[b] += 1
                if last[b] != tile[a]:
                    last[b] = tile[a]; o[b] += 1
        return o, k

    @njit(cache=False)
    def looks(C, fr, D, x0, n1, de, dn, z0, dz, h, w, nz, start, order, tile, what, last, out):
        """Of every cell: from how many tiles a line of each sort (what: 0 dark, 1 clear, 2 the rest) crosses it, and from how many any does -> out (cells, 3)"""
        for a in order:
            c = fr[a]; vx, vy, vz = D[a, 0] / de, -D[a, 1] / dn, D[a, 2] / dz; px, py, pz = (C[c, 0] - x0) / de + vx * start, (n1 - C[c, 1]) / dn + vy * start, (C[c, 2] - z0) / dz + vz * start; i, j, k = int(math.floor(px)), int(math.floor(py)), int(math.floor(pz)); sx, sy = 1 if vx > 0 else -1, 1 if vy > 0 else -1
            nx = (i + 1 - px) / vx if vx > 0 else (i - px) / vx if vx < 0 else np.inf; ny = (j + 1 - py) / vy if vy > 0 else (j - py) / vy if vy < 0 else np.inf; nk = (k + 1 - pz) / vz
            while 0 <= i < w and 0 <= j < h and k < nz:
                if k >= 0:
                    q = (j * w + i) * nz + k
                    if last[q, 2] != tile[a]:
                        last[q, 2] = tile[a]; out[q, 2] += 1
                    if what[a] < 2 and last[q, what[a]] != tile[a]:
                        last[q, what[a]] = tile[a]; out[q, what[a]] += 1
                if nx <= ny and nx <= nk:
                    i += sx; nx += 1 / abs(vx)
                elif ny <= nk:
                    j += sy; ny += 1 / abs(vy)
                else:
                    k += 1; nk += 1 / vz
    _K.update(segs=segs, stops=stops, back=back, seen=seen, looks=looks); return _K


def grid_of(G):
    """The grid as the kernels want it"""
    de, dn = (G["east"][-1] - G["east"][0]) / (G["w"] - 1), (G["north"][0] - G["north"][-1]) / (G["h"] - 1); return G["east"][0] - de / 2, G["north"][0] + dn / 2, de, dn, G["z0"], G["dz"], G["h"], G["w"], G["nz"]


# ---------------------------------------------------------------- what is solved for, and what is heard

def blocks(bare, kind, G, K):
    """The plant cells in blocks -> dict: of (cell -> block, -1 none), cells, inv, n, what (0 the lidar's, 1 the walks' own, 2 put there), edges (pairs of neighbours), top (its densest cell), low (the walks' own, all of it under `low` m up: fuse.js gives it a hedge's density, and no picture looks through it against the sky: no number asked of crowns is any of its business)"""
    c = np.flatnonzero(((kind == OURS) | (kind == WALKS) | (kind == NEW)) & (bare > 0)); nz, w = G["nz"], G["w"]; r, q, l = c // nz // w, c // nz % w, c % nz; s, sl = max(1, round(K["block"] / .5)), max(1, round(K["block"] / G["dz"])); A, B = w // s + 3, nz // sl + 3
    what = np.where(kind[c] == OURS, 0, np.where(kind[c] == WALKS, 1, 2)).astype(np.int64); u, inv = np.unique((((r // s + 1) * A + q // s + 1) * B + l // sl + 1) * 3 + what, return_inverse=True); inv = inv.ravel(); of = np.full(len(bare), -1, np.int32); of[c] = inv; e = []; mine, at = u % 3, u - u % 3
    for d in (0, 3, 3 * B, 3 * B * A):                            # (in the block itself, over it, east, south of it: the lidar's and the walks' own hold to each other too; what is put there only to itself, for its factor is no factor)
        for o in (0, 1, 2):
            j = np.minimum(np.searchsorted(u, at + d + o), max(0, len(u) - 1)); k = (u[j] == at + d + o) & ((mine < 2) if o < 2 else (mine == 2)) & ((d > 0) | (o > mine)) if len(u) else np.zeros(0, bool); e.append(np.stack([np.flatnonzero(k), j[k]], 1))
    top = np.zeros(len(u)); np.maximum.at(top, inv, bare[c]); up = np.full(len(u), -np.inf); g = np.where(np.isfinite(G["ground"]), G["ground"], np.nanmedian(G["ground"])); np.maximum.at(up, inv, G["z0"] + G["dz"] * (l + .5) - g[r, q]); return dict(of=of, cells=c, inv=inv, n=len(u), what=mine, edges=np.concatenate(e), top=top, low=(mine == 1) & (up < K["low"]))


def spots(el, az, place, up, size):
    """Which spot of `size` degrees, seen from which place, each line is of"""
    b = np.floor((el - up) / size).astype(np.int64); n = np.maximum(1, np.round(360 * np.cos(np.radians(np.minimum(89, up + (b + .5) * size))) / size)).astype(np.int64); return np.unique((place * 200 + b) * 1000 + np.minimum((az / 360 * n).astype(np.int64), n - 1), return_inverse=True)[1].ravel()


def set_apart(R, K):
    """The lines not heard, for they meet something built: in the finished map or in the lidar alone (TG.set_apart, as it was); --apart map (2026-12-25, docs/LIDAR-GATES.md row 16): in the finished map only. A shed the lidar has and the map has not
    any more was looked for by the walks and is gone; behind it the photos see the trees that stand there, and until this was asked the plant there kept whatever density it had. (R["hit"]: the maps side by side, the finished one first.)"""
    if K.get("apart", "any") != "map":
        return TG.set_apart(R)
    b = R["hit"][:, 0]; return b if R.get("stood") is None else b | R["stood"]


def lines(L, G, bare, B, R, K):
    """The lines that are asked, each with the blocks it runs through and what they stop of it as they stand -> dict"""
    k = np.flatnonzero((R["ask"] == 0) & ~set_apart(R, K)); el, az = np.radians(R["el"][k]), np.radians(R["az"][k]); D = np.ascontiguousarray(np.stack([np.cos(el) * np.sin(az), np.cos(el) * np.cos(az), np.sin(el)], 1)); fr = R["fr"][k]; C = np.ascontiguousarray(L["C"]); Q = kernels()["segs"]; g = grid_of(G); ptr = np.zeros(len(k) + 1, np.int64)
    Q(C, fr, D, B["of"], bare, *g, K["start"], ptr, np.zeros(1, np.int32), np.zeros(1, np.float32), False); ptr = np.cumsum(ptr); idx, val = np.zeros(ptr[-1], np.int32), np.zeros(ptr[-1], np.float32); Q(C, fr, D, B["of"], bare, *g, K["start"], ptr, idx, val, True)
    X = np.floor(C[fr, :2] / K["tile"]).astype(np.int64); X -= X.min(0) if len(X) else 0; tile = np.unique(X[:, 0] * 100000 + X[:, 1], return_inverse=True)[1].ravel()      # (whichever walk: two walks past one spot see a crown from one side)
    at = {a: spots(R["el"][k], R["az"][k], L["place"][fr], K["up"], K[a]) for a in ("spot", "broad")}
    return dict(k=k, C=C, D=D, fr=fr, ptr=ptr, idx=idx, val=val, fix=R["tau"][k, 0, 2].astype(np.float64), y=R["lit"][k].astype(np.float64), v=R["v"][k].astype(np.float64), tile=tile, order=np.argsort(tile, kind="stable"), unit=math.radians(K["spot"]) ** 2, **at)


def weigh(S, use):
    """The lines' weights: the share of the sphere each covers; a place that saw a spot in several photos counts it once"""
    v = S["v"] * use; return v * np.minimum(1, S["unit"] / np.maximum(np.bincount(S["spot"], v), 1e-12))[S["spot"]]


def misfit(S, v, tau, small, large):
    """How far the model's light is from the pictures', over the spots and over the wide pieces, in spots -> (that, what it asks of each line's stopping)"""
    T = np.exp(-tau - S["fix"]); d = T - S["y"]; J = 0.; g = np.zeros(len(T))
    for a, k in (("spot", small), ("broad", large)):
        if k > 0:
            W = np.bincount(S[a], v); r = np.bincount(S[a], v * d) / np.maximum(W, 1e-12); J += k * float(np.sum(W * r * r)); g += k * r[S[a]]
    return J / S["unit"], -2 * T * v * g / S["unit"]


def common(S, B, v, K):
    """ONE NUMBER A LOT for the lidar's plant, one for the walks' own: the light right over wide pieces of the sky, which crowns a little out of their place do not move"""
    from scipy.optimize import minimize
    Q = kernels()["stops"]; fixed, *two = [Q(S["ptr"], S["idx"], S["val"], k.astype(float)) for k in (B["low"], B["what"] == 0, (B["what"] == 1) & ~B["low"])]; n = v.sum() / S["unit"]; on = [j for j in (0, 1) if np.sum(v * two[j]) > .003 * v.sum()]; g = np.ones(3)
    if not on or not K["common"]:
        return g

    def f(x):
        q = np.ones(2); q[on] = np.exp(x); J, a = misfit(S, v, fixed + q[0] * two[0] + q[1] * two[1], 0., 1.); s = K["sure"] * .01 * n; return J + s * float(np.sum(x * x)), np.array([np.sum(a * two[j]) * q[j] for j in on]) + 2 * s * x
    g[on] = np.exp(minimize(f, np.zeros(len(on)), jac=True, method="L-BFGS-B", bounds=[(math.log(.05), math.log(K["most"]))] * len(on)).x); return g


def sought(S, B, v, z, first, K):
    """What is made least, and which way it falls: f(x) -> (number, slope). x: each block's factor beside the number a lot (of what is put there: how many units of it)"""
    Q = kernels(); new = B["what"] == 2; h = np.where(new, ADD["hold"], K["hold"]); a, b = B["edges"].T

    def f(x):
        J, t = misfit(S, v, Q["stops"](S["ptr"], S["idx"], S["val"], z * x), 1., K["steady"]); d = x - first; s = x[a] - x[b]
        return J + float(np.sum(h * d * d) + K["smooth"] * np.sum(s * s)), Q["back"](S["ptr"], S["idx"], S["val"], t, B["n"]) * z + 2 * h * d + 2 * K["smooth"] * (np.bincount(a, s, B["n"]) - np.bincount(b, s, B["n"]))
    return f


def solve(S, B, use, K, keep=None):
    """use: the lines heard; keep: blocks not to be solved for -> dict(g: the numbers a lot, x: each block's factor beside that, z: that number, block by block, f: both, tiles, lines: how it was seen, asked: whether it was solved for)"""
    from scipy.optimize import minimize
    v = weigh(S, use); g = common(S, B, v, K); o = S["order"]; n, k = kernels()["seen"](S["ptr"], S["idx"], S["val"], o[v[o] > 0], S["tile"], B["n"]); new = B["what"] == 2; free = n >= K["places"]; free &= True if keep is None else ~keep; z = np.where(B["low"], 1., g[B["what"]]); first = np.where(new, 0., 1.)
    hi = np.where(free, np.maximum(first, np.minimum(np.where(new, np.inf, K["most"] / np.maximum(1, z)), K["cap"] / np.maximum(B["top"] * z, 1e-9))), first); lo = np.where(free, 0., first); O = dict(g=g, z=z, x=first, f=z * first, tiles=n, lines=k, asked=free, rounds=0)
    if free.any() and K["rounds"] >= 1:
        r = minimize(sought(S, B, v, z, first, K), first, jac=True, method="L-BFGS-B", bounds=np.stack([lo, hi], 1), options=dict(maxiter=int(K["rounds"]), maxfun=3 * int(K["rounds"]), ftol=1e-7)); O.update(x=r.x, f=z * r.x, rounds=int(r.nit))
    return O


def missing(S, B, X, use, bare, kind, G, K):
    """--add: the empty cells that lie on lines much darker than the solved model from several places, and that next to nobody saw the clear sky through -> (cells,) bool"""
    v = weigh(S, use); at = S["spot"]; W = np.maximum(np.bincount(at, v), 1e-12); m, p = (np.bincount(at, v * x) / W for x in (np.exp(-kernels()["stops"](S["ptr"], S["idx"], S["val"], X["f"]) - S["fix"]), S["y"])); what = np.where((m - p > ADD["by"]) & (p < ADD["of"] * m), 0, np.where(p > ADD["clear"], 1, 2))[at]
    n = len(bare); out, last = np.zeros((n, 3), np.int32), np.full((n, 3), -1, np.int32); o = S["order"]; kernels()["looks"](S["C"], S["fr"], S["D"], *grid_of(G), K["start"], o[v[o] > 0], S["tile"], what, last, out); g = np.where(np.isfinite(G["ground"]), G["ground"], np.nanmedian(G["ground"])).ravel(); up = (G["z0"] + G["dz"] * np.arange(G["nz"]))[None] - g[:, None]
    return (kind == TG.NOTHING) & (bare <= 0) & (up.ravel() >= ADD["up"]) & (out[:, 0] >= ADD["tiles"]) & (out[:, 1] <= ADD["see"] * out[:, 2])


def scan(L, G, m, R, use, K, fold=None, ready=None):
    """The whole of it on some of the lines (use: by picture) -> dict(bare, kind, B, X, g, added). ready: blocks and lines made before (they are the same for every fit of one map)"""
    B = ready["B"] if ready else blocks(m["bare"], m["kind"], G, K); S = ready["S"] if ready else lines(L, G, m["bare"], B, R, K)
    if ready is not None and not ready:
        ready.update(B=B, S=S)
    hear = np.asarray(use)[S["fr"]].astype(float); out = None
    if K["box"] and fold is not None:                             # (its lines by tune_gap's own rule, its cells by where they lie)
        out = np.repeat((fold == TG.CO.LOCK_BOX).ravel(), G["nz"]); hear = hear * ~TG.lockbox_(R, L["C"], G, fold, 1)[S["k"]]
    held = lambda B: None if out is None else np.bincount(B["inv"], out[B["cells"]], B["n"]) > 0  # noqa: E731
    X = solve(S, B, hear, K, held(B)); bare, kind, added = m["bare"], m["kind"], np.zeros(0, np.int64)
    if K["add"]:
        c = missing(S, B, X, hear, bare, kind, G, K); c &= True if out is None else ~out
        if c.any():
            bare, kind = np.where(c, np.float32(ADD["mu"]), bare), np.where(c, NEW, kind).astype(np.uint8); B = blocks(bare, kind, G, K); S = lines(L, G, bare, B, R, K); X = solve(S, B, hear, K, held(B)); added = np.flatnonzero(c)
    a = bare.astype(np.float64); a[B["cells"]] *= X["f"][B["inv"]]; a = np.minimum(a, np.maximum(bare, K["cap"])); a[added] = np.where(a[added] > .1 * ADD["mu"], a[added], 0); added = added[a[added] > 0]; kind = m["kind"].copy(); kind[added] = WALKS; return dict(bare=a.astype(np.float32), kind=kind, B=B, S=S, X=X, g=X["g"], shape=(G["h"], G["w"], G["nz"], G["dz"]), added=added, hear=hear, heard=int((hear > 0).sum()))


def alone(m, F, K):
    """The map with the one number a lot and nothing more: what a block that was not solved for gets"""
    B = F["B"]; a = m["bare"].astype(np.float64); a[B["cells"]] *= F["X"]["z"][B["inv"]]; return np.minimum(a, np.maximum(m["bare"], K["cap"])).astype(np.float32)


# ---------------------------------------------------------------- how it did

def asked(L, G, bares, kinds, K, tall=None, stood=None, pics=None):
    """tune_gap's trace of some of the pictures through several maps at once, the pictures' numbers as in L"""
    pics = np.arange(len(L["C"])) if pics is None else pics; R = TG.trace(TG.some_of(L, pics), G, np.ascontiguousarray(np.stack(bares, 1)), np.ascontiguousarray(np.stack(kinds, 1)), K, tall=tall); R["stood"] = TG.stood_in(TG.some_of(L, pics), G, stood, K, R["tall"]) if stood is not None else None; R["fr"] = pics[R["fr"]].astype(np.int32); return R


def sunlit(G, bares, kinds, E, sun=LAWN, ways=np.arange(120., 241., 10.)):
    """THE LIGHT ON THE GROUND: from points (n, 3), the light that comes from the sun so high, over the ways of the compass -> (heights, ways, points, maps). What is built stops all"""
    el, az, f = (x.ravel() for x in np.meshgrid(np.radians(sun), np.radians(ways), np.arange(len(E)), indexing="ij")); D = np.stack([np.cos(el) * np.sin(az), np.cos(el) * np.cos(az), np.sin(el)], 1); n, m = len(D), len(bares); tau, hit, ok, where = np.zeros((n, m, 3), np.float32), np.zeros((n, m), np.uint8), np.zeros(n, np.uint8), np.zeros((n, 6))
    TG.kernels()["walk"](np.ascontiguousarray(E), f.astype(np.int32), np.ascontiguousarray(D), np.ascontiguousarray(np.stack(bares, 1)), np.ascontiguousarray(np.stack(kinds, 1)), *grid_of(G), 0., np.ascontiguousarray(np.nan_to_num(G["ground"])), 1e9, tau, hit, ok, where); return TG.light_of(tau, hit).reshape(len(sun), len(ways), len(E), m)


def together(R, L, G, zone, fold, K, say):
    """DO THE PHOTOS AND THE MAP HAVE ANYTHING TO DO WITH EACH OTHER? tune_gap's own question, before anything is solved: photos of another lot, or laid askew, are followed gladly (a second reader's made-up lots: another lot's photos, each walk left
    out in turn, 20.7 points off a patch and 9.9 after, "NEARER", the lawn worse by half) and nothing after this would say so. The square of how they go together, patch by patch: 40 to 97% where the photos are of this lot, 0 to 3 where they are of another; 15 is asked. (A lot of trees in rings, turned about its middle, would pass.) -> True, or False with a word; stops there unless `anyway`"""
    P = TG.patches(R, L, G, zone, fold, K, float(K["size"])); r = [float(TG.follow(P["light"][:, i], P["pic"])[1]) for i in (0, -1)] if len(P["pic"]) >= 20 else None; ok = r is not None and max(r) >= .15
    if not ok:
        say((f"WHERE THE MAP HAS SHADE AND WHERE THE PHOTOS SHOW IT HAVE NEXT TO NOTHING TO DO WITH EACH OTHER (they go together {pc(r[0], 0)}%, the lidar alone {pc(r[1], 0)}%): photos of another lot, or not laid where they were taken" if r else f"TOO FEW PATCHES OF SKY in the photos to solve by ({len(P['pic'])}): another lot's grid, or next to no photo that looks up") + ("; gone on with (--anyway 1): nothing below is to be believed." if K["anyway"] else "; stopped (--anyway 1 goes on)."))
    return ok


def told(P, i, K):
    o = TG.one(P, i, K); return f"{o['n']:,} patches: too few" if "bias" not in o else f"light less the pictures' {TG.three(o['bias'])}, error a patch {pc(o['mean_err'])} ({pc(o['err'][0])} in the middle, {pc(o['err'][1])} four in five), follows {pc(o['follows'], 0)}%"


def changed(m, F, say):
    """What was done to the cells, in words -> dict"""
    B, X = F["B"], F["X"]; b, a, what, x = m["bare"][B["cells"]], F["bare"][B["cells"]], B["what"][B["inv"]], X["f"][B["inv"]]; ok = X["asked"][B["inv"]]; O = {}
    for j, nm in enumerate(("the lidar's", "the walks' own")):
        k = what == j
        if k.any():
            q = k & ok; share = lambda c: float(c[q].mean()) if q.any() else 0.  # noqa: E731
            O[nm] = dict(cells=int(k.sum()), solved=int(q.sum()), common=float(X["g"][j]), before=float(b[k].sum()), after=float(a[k].sum()), gone=share(x < .1), half=share(x < .5), more=share(x > 1.5), thrice=share(x > 3)); o = O[nm]
            say(f"  {nm} plant, {o['cells']:,} cells, {pc(o['solved'] / o['cells'], 0)}% of them seen from places enough: one number a lot {o['common']:.2f}; of the seen {pc(o['gone'], 0)}% left with under a tenth, {pc(o['half'], 0)}% with under half, {pc(o['more'], 0)}% over half as dense again, {pc(o['thrice'], 0)}% over three times; in all it stops {o['after'] / max(o['before'], 1e-9):.2f} times what it did.")
    return O


def ready_(photos, grid, evidence, light, K, say):
    import tune_evidence as TE
    K = {**TG.KNOBS, **KNOBS, **(K or {})}; import numba; numba.set_num_threads(max(1, min(int(K["jobs"]), numba.config.NUMBA_NUM_THREADS))); G = TE.read_grid(grid)
    if "frame" not in np.load(photos).files:
        raise SystemExit("these are the twin's own frames, not the walks' photos: they are the judge and are not fitted on")
    L = TG.placed(TG.read_looks(photos, None, K, say), K); zone, fold = TG.tiles_of(G, L, evidence, say); m = TG.read_light(light, G)
    if m["info"].get("solved"):                                   # (a second solve on top of a first would bend what the photos have bent already: it begins from the cells as the lidar and the walks have them, always)
        raise SystemExit("this map has been solved already (its record holds `solved`): solve from the one without (tune-score.mjs light ... --set SOLVED_READ=0)")
    still_(m, G, light, K); v = os.path.join(evidence or "-", "ev-verdict.u8"); stood = np.fromfile(v, np.uint8) == 2 if os.path.exists(v) else None; return K, G, L, zone, fold, m, stood


def still_(m, G, light, K):
    """--still 1: the walks' own plant under `low` m called built in part while it is solved, so that every line is stopped by it and no block holds it (m["still"]: its cells, called what they are again when they are written). By the ground the fused model stands
    on (light-fused-ground.f32, tune-score.mjs), for fuse.js asSolved counts from there which plant is low; the lidar's own where the light dir does not say.
    WHY: --common's number leaves that plant alone, but the solve itself did not, and the map's record cannot hold it. On a made-up lot with slopes and hedges the map then came out 1.5 points off what was solved on 5 lines in 100, 17 at the worst (the second reader's, 2026-12-24)"""
    f = os.path.join(light, "light-fused-ground.f32"); g = np.fromfile(f, "<f4") if os.path.exists(f) else np.asarray(G["ground"]).ravel(); up = G["z0"] + G["dz"] * (np.arange(G["nz"]) + .5)[None] - g.astype(float)[:, None]
    m["still"] = np.flatnonzero((m["kind"] == WALKS) & (up.ravel() < K["low"])) if K["still"] else np.zeros(0, np.int64); m["kind"] = m["kind"].copy(); m["kind"][m["still"]] = TG.PART


def fit(photos, grid, evidence, light, out, K=None, leave=(), say=print):
    """-> dict of what was done; the light dir `out` written"""
    if os.path.abspath(out) == os.path.abspath(light) or not os.path.exists(os.path.join(light, "light-fused-leaf.f32")):
        raise SystemExit("the light dir out is the one that came in" if os.path.abspath(out) == os.path.abspath(light) else "no copy in leaf in the light dir")
    t0 = time.time(); K, G, L, zone, fold, m, stood = ready_(photos, grid, evidence, light, K, say); box = evidence not in (None, "-"); R = asked(L, G, [m["bare"], m["bare_lidar"]], [m["kind"], m["kind_lidar"]], K, stood=stood if K["twin"] else None); left = np.isin(L["set"], list(leave))
    if not set(leave) <= set(L["set"].tolist()) or left.all():
        raise SystemExit(f"--leave names walks by their numbers in the file, 0 to {int(L['set'].max())}, and not all of them")
    say(f"[{time.time() - t0:4.0f} s] THE CROWNS SOLVED FOR: {int((~left).sum()):,} photos of {len(np.unique(L['set'][~left]))} walks" + (f" ({int(left.sum()):,} of {len(np.unique(L['set'][left]))} more left out, to be judged on)" if left.any() else "") + f" (photos a walk: {', '.join(f'{int(x):,}' for x in np.bincount(L['set']))}); {R['lines']:,} lines of sight, {pc(R['low'] / max(1, R['lines']), 0)}% of them begin outside the grid or leave it low, {int(((R['ask'] == 0) & ~set_apart(R, K)).sum()):,} asked" + (" (--apart map: what only the lidar has built stands in no line's way)." if K.get("apart") == "map" else "."))
    if not together(R, L, G, zone, fold, K, say) and not K["anyway"]:
        raise SystemExit(1)
    F = scan(L, G, m, R, ~left, K, fold if box else None)
    if not F["X"]["asked"].any():
        raise SystemExit("no block is seen from places enough: nothing is solved, nothing written")
    say(f"[{time.time() - t0:4.0f} s] {F['B']['n']:,} blocks of {K['block']:g} m, {int(F['X']['asked'].sum()):,} of them solved for, on {F['heard']:,} lines, {F['X']['rounds']} rounds" + (f"; {len(F['added']):,} cells of plant put where the model had none" if K["add"] else "") + ".")
    O = dict(v=1, knobs=dict(K), photos=int((~left).sum()), walks=len(np.unique(L["set"][~left])), heard=F["heard"], asked=int(F["X"]["asked"].sum()), left=[int(x) for x in np.unique(L["set"][left])], cells=changed(m, F, say), added=len(F["added"]))
    one_ = alone(m, F, K); R = asked(L, G, [m["bare"], one_, F["bare"], m["bare_lidar"]], [m["kind"], m["kind"], F["kind"], m["kind_lidar"]], K, tall=R["tall"], stood=stood)
    for nm, who in (("the photos fitted on", ~left), ("the walks left out", left)):
        if who.any():
            P = TG.patches({a: (x[who[R["fr"]]] if isinstance(x, np.ndarray) and len(x) == len(R["fr"]) else x) for a, x in R.items()}, L, G, zone, fold, K, float(K["size"])); O[nm] = {}
            for i, q in enumerate(("as it was", "the one number a lot alone", "solved", TG.LIDAR)):
                if len(P["pic"]) >= 20:
                    o = TG.one(P, i, K); O[nm][q] = {a: o[a] for a in ("n", "mean_err", "follows", "light", "pic")}; say(f"  {nm}{', fold 3 not told' if box else ''}, {q}: {told(P, i, K)}.")
                elif i == 0:
                    say(f"  {nm}: {len(P['pic'])} patches, too few to tell anything by.")
    O["lawn"] = on_lawn(grid, G, m, F, say)
    leaf = np.fromfile(os.path.join(light, "light-fused-leaf.f32"), "<f4"); c = emptied(F); O["gone_in_leaf"] = len(c) if K["leaf"] else 0; over = int(((F["bare"] > leaf + 1e-6) & (m["bare"] > 0)).sum()); O["over_leaf"] = over; seen_ = F["B"]["cells"][F["X"]["asked"][F["B"]["inv"]]]; june = lambda c_: float(leaf[c_].sum() / max(leaf[seen_].sum(), 1e-9)); JUNE = june(c); O["june"] = JUNE; any_ = emptied(F, 0)
    say(f"  {len(c):,} cells have next to nothing left and were crossed by {GONE['lines']} lines and more from {GONE['tiles']} tiles and more, three in ten of them to clear sky, with nothing standing beside them ({pc(len(c) / max(len(seen_), 1), 1)}% of the cells seen from places enough, and {pc(JUNE, 1)}% of what those stop in leaf; within {GONE['twig']:g} m of plant that still stands, and so left for its leaves: {len(any_) - len(c):,} more, with which it were {pc(june(any_), 1)}%): " + ("emptied in leaf too." if K["leaf"] else "left as they were in leaf (--leaf 1 empties them there too).") + (f" MIND: {over:,} cells are now denser bare than in leaf." if over else ""))
    os.makedirs(out, exist_ok=True); [shutil.copy2(os.path.join(light, f), out) for f in os.listdir(light) if f.startswith("light")]; F["bare"].astype("<f4").tofile(os.path.join(out, "light-fused-bare.f32"))
    if K["leaf"] or len(F["added"]):
        leaf = leaf.copy(); leaf[c if K["leaf"] else c[:0]] = 0; leaf[F["added"]] = np.maximum(leaf[F["added"]], F["bare"][F["added"]]); leaf.astype("<f4").tofile(os.path.join(out, "light-fused-leaf.f32")); kind = F["kind"].copy(); kind[m["still"]] = WALKS; kind.tofile(os.path.join(out, "light-fused-kind.u8"))
    j = json.load(open(os.path.join(light, "light.json"))); j["thin"] = O; TG.write(os.path.join(out, "light.json"), j); O["s"] = time.time() - t0; say(f"[{O['s']:4.0f} s] written."); O["F"] = F; return O


def near(on, side, up):
    """The cells within `side` cells across and `up` layers of one that is on (a box; the grid's edge ends it)"""
    for ax, n in ((0, side), (1, side), (2, up)):
        o = on.copy()
        for d in range(1, n + 1):
            a, b = [slice(None)] * 3, [slice(None)] * 3; a[ax], b[ax] = slice(d, None), slice(None, -d); o[tuple(a)] |= on[tuple(b)]; o[tuple(b)] |= on[tuple(a)]
        on = o
    return on


def emptied(F, twig=None):
    """--leaf's cells: those of blocks with next to nothing left that many lines from several places crossed, three in ten of them to clear sky, and that no plant still standing is near: a crown's last twigs let nearly all of the light through bare, and in June they carry its leaves (the first lot, 2026-12-24)"""
    X, B, S = F["X"], F["B"], F["S"]; v = np.repeat(S["v"] * F["hear"], np.diff(S["ptr"])); sky = np.repeat(S["y"] > GONE["sky"], np.diff(S["ptr"])); clear = np.bincount(S["idx"], v * sky, B["n"]) / np.maximum(np.bincount(S["idx"], v, B["n"]), 1e-12); rest = np.bincount(B["inv"], F["bare"][B["cells"]], B["n"]) / np.maximum(1, np.bincount(B["inv"], minlength=B["n"]))
    gone = ((X["f"] < GONE["left"]) & (rest < GONE["rest"]) & (clear >= GONE["clear"]) & X["asked"] & (X["tiles"] >= GONE["tiles"]) & (X["lines"] >= GONE["lines"]) & (B["what"] < 2))[B["inv"]]; c = B["cells"][gone]; twig = GONE["twig"] if twig is None else twig
    if not twig or not len(c):
        return c
    h, w, nz, dz = F["shape"]; stands = F["bare"] > GONE["stands"]; stands[c] = False; return c[~near(stands.reshape(h, w, nz), max(1, round(twig / .5)), max(1, round(twig / dz))).ravel()[c]]


def on_lawn(grid, G, m, F, say):
    """What it does to the light on the lawn, trees bare, by the grid's own word on where the lawn is: as it was, solved, the lidar alone"""
    f = os.path.join(grid, "grid-lawn.u8")
    if not os.path.exists(f):
        say("  (the grid does not say where the lawn is: the light on it is not told)"); return None
    k = np.flatnonzero((np.fromfile(f, np.uint8) > 0) & np.isfinite(G["ground"]).ravel())
    if len(k) < 20:
        return None
    k = k[:: max(1, len(k) // 3000)]; r, q = k // G["w"], k % G["w"]; T = sunlit(G, [m["bare"], F["bare"], m["bare_lidar"]], [m["kind"], F["kind"], m["kind_lidar"]], np.stack([G["east"][q], G["north"][r], G["ground"][r, q] + .1], 1)); a = T.mean((1, 2)); d = np.abs(T[..., 1] - T[..., 0]).mean(1); say(f"  THE LIGHT ON THE LAWN, the trees bare, from the sun {' / '.join(f'{x:.0f}' for x in LAWN)} degrees up in the south, {len(k):,} spots: as it was {' / '.join(pc(x, 0) for x in a[:, 0])}%, solved {' / '.join(pc(x, 0) for x in a[:, 1])}%, the lidar alone {' / '.join(pc(x, 0) for x in a[:, 2])}%; moved by 5 points and more on {' / '.join(pc((x >= .05).mean(), 0) for x in d)}% of them.")
    return dict(sun=LAWN, was=a[:, 0].tolist(), solved=a[:, 1].tolist(), lidar=a[:, 2].tolist(), moved=(d >= .05).mean(1).tolist())


def cross(photos, grid, evidence, light, out=None, K=None, say=print):
    """Each walk left out in turn -> dict of everything printed, written to out"""
    t0 = time.time(); K, G, L, zone, fold, m, stood = ready_(photos, grid, evidence, light, K, say); return crossed(L, G, zone, fold, m, stood, K, evidence not in (None, "-"), out, say, t0)


def crossed(L, G, zone, fold, m, stood, K, box=False, out=None, say=print, t0=None):
    t0 = t0 or time.time(); sets = np.unique(L["set"]); n = int(K["folds"]) or len(sets); part = np.searchsorted(sets, L["set"]) % n; n = min(n, len(sets))
    if len(sets) < 2 or n < 2:
        raise SystemExit("one walk alone cannot be left out of itself")
    R = asked(L, G, [m["bare"], m["bare_lidar"]], [m["kind"], m["kind_lidar"]], K, stood=stood if K["twin"] else None)
    if not together(R, L, G, zone, fold, K, say) and not K["anyway"]:
        O = dict(v=1, knobs=dict(K), ok=False, astray=True); TG.write(out, O); return O
    ready, got, how = {}, [], []; names = ["as it was", "the one number a lot alone", "solved", TG.LIDAR]
    for j in range(n):
        F = scan(L, G, m, R, part != j, K, fold if box else None, ready); one_ = alone(m, F, K); how.append([float(x) for x in F["g"][:2]]); got.append(asked(L, G, [m["bare"], one_, F["bare"], m["bare_lidar"]], [m["kind"], m["kind"], F["kind"], m["kind_lidar"]], K, tall=R["tall"], stood=stood, pics=np.flatnonzero(part == j)))
    Z = {a: np.concatenate([g[a] for g in got]) for a in ("fr", "v", "tau", "hit", "where", "el", "az", "ask", "lit", "px")}; Z["stood"] = np.concatenate([g["stood"] for g in got]) if stood is not None else None; P, W = (TG.patches(Z, L, G, zone, fold, K, float(s)) for s in (K["size"], K["wide"])); O = dict(v=1, knobs=dict(K), walks=len(sets), parts=n, common=how, patches=len(P["pic"]))
    say(f"[{time.time() - t0:4.0f} s] EACH {'WALK' if n == len(sets) else f'OF {n} PARTS OF THE WALKS'} LEFT OUT IN TURN and asked of what the others solved: {len(L['C']):,} photos of {len(sets)} walks, {len(P['pic']):,} patches of {K['size']:g} degrees{', fold 3 left out' if box else ''}{' (and out of the fit)' if box and K['box'] else ''}. One number a lot, the lidar's plant {min(x[0] for x in how):.2f} to {max(x[0] for x in how):.2f}, the walks' own {min(x[1] for x in how):.2f} to {max(x[1] for x in how):.2f}.")
    if len(P["pic"]) < 20:
        say("  TOO FEW PATCHES."); O["ok"] = False; TG.write(out, O); return O
    O["whole"], O["beside"], O["walks_each"] = {}, {}, {}
    for i, nm in enumerate(names):
        O["whole"][nm] = TG.one(P, i, K); say(f"  {nm}: {told(P, i, K)}.")
    row = []
    for j in range(n):
        k = np.isin(P["set"], sets[np.arange(len(sets)) % n == j]); a = [float(np.abs(P["light"][k, i] - P["pic"][k]).mean()) if k.any() else float("nan") for i in (0, 2)]; O["walks_each"][str(j)] = dict(patches=int(k.sum()), was=a[0], solved=a[1]); row.append(f"{int(k.sum()):,}: {pc(a[0])} -> {pc(a[1])}")
    say("  each left out, its patches and its error before and after: " + "; ".join(row) + ".")
    cuts = (("under 33% sky", 0, .33), ("33-67%", .33, .67), ("67-95%", .67, .95), ("over 95%", .95, 2)); O["by_sky"] = {}; row = []
    for nm, a, b in cuts:
        k = (P["pic"] >= a) & (P["pic"] < b); x = [float(P["light"][k, i].mean()) if k.any() else float("nan") for i in (0, 2, 3)]; O["by_sky"][nm] = dict(n=int(k.sum()), pic=float(P["pic"][k].mean()) if k.any() else None, light=x); row.append(f"{nm} {int(k.sum()):,}, {pc(P['pic'][k].mean(), 0)} | {' / '.join(pc(q, 0) for q in x)}" if k.any() else f"{nm} 0")
    say("  by what the picture shows, its sky | as it was / solved / the lidar alone: " + "; ".join(row) + ". (A table split by the picture leans a little: noise in it alone would show the same way.)")
    for i, base in ((2, 0), (2, 1), (1, 0), (2, 3)):
        o = TG.beside(P, i, K, base=base, wide=W); u = f"{names[i]} beside {names[base]}"; O["beside"][u] = o; r = [TG.three(o[x], d=0).replace("+", "") for x in ("right", "thin", "dense")] if o["n"] else None; say(f"  {u.upper()}: {o['says']}" + (f". Of the light it moves {r[0]}% goes the pictures' way; were their crowns a quarter thinner than read {r[1]}, denser {r[2]}; its error a patch less the other's {TG.three(o['diff'], d=2)}; how far off its light is as a whole, less the other's, {TG.three(o['whole'], d=2)}." if o["n"] else "."))
    O["ok"] = True; say(f"  MIND: these are other photos of the same crowns, by the same phone. That they are followed better says that the solve is no fit to one walk's errors; the judge is tune_gap.py on frames that are no walk's, or another lot. ({time.time() - t0:.0f} s)"); TG.write(out, O); return O


# ---------------------------------------------------------------- a made-up wood

def _snapper(draw):
    """Many pictures of the wood at once, each only as the share of light block by block (what tune_gap reads out of a real one): the rods' own cover, drawn by tune_gap's own hand"""
    from numba import njit, prange

    @njit(parallel=True, cache=False)
    def many(A, B, rad, C, R, f, w, h, side):
        n, ny, nx = len(C), h // side, w // side; out = np.zeros((n, ny, nx), np.float32)
        for i in prange(n):
            p, q = np.empty_like(A), np.empty_like(B)
            for a in range(len(A)):
                for k in range(3):
                    p[a, k] = (A[a, 0] - C[i, 0]) * R[i, 0, k] + (A[a, 1] - C[i, 1]) * R[i, 1, k] + (A[a, 2] - C[i, 2]) * R[i, 2, k]; q[a, k] = (B[a, 0] - C[i, 0]) * R[i, 0, k] + (B[a, 1] - C[i, 1]) * R[i, 1, k] + (B[a, 2] - C[i, 2]) * R[i, 2, k]
            clear = np.ones((h, w)); draw(p, q, rad, f, w / 2., h / 2., clear)
            for y in range(ny):
                for x in range(nx):
                    s = 0.
                    for j in range(side):
                        for k in range(side):
                            s += clear[y * side + j, x * side + k]
                    out[i, y, x] = s / side / side
        return out
    return many


def _snaps(many, rods, M, n, walks, seed, turn=.5, step=1., lean=0., all_off=0.):
    """n photos by so many walks about the lot, each laid as wrong as real ones are: a whole walk 3 to 8 in off (and turned by `lean` degrees), each photo by `turn` degrees and `step` inches more; all_off: every walk so many inches off the same way.
    A reading is 3 points off a block, and a tenth of each photo is not to be told -> what read_looks gives, placed"""
    from scipy import ndimage
    g = np.random.default_rng(seed); C, R, S = [], [], np.arange(n) % walks; tilt = lambda d: TG.SM._lean(g, d / math.sqrt(3)); IN = .0254  # noqa: E731
    for i in range(n):
        s, a = S[i], i // walks / (n / walks) * 2.6 * math.pi + S[i] * 1.7; e = 5 + 1.25 * (s % 4); c = np.array([4 * math.cos(1.1 * s) + e * math.cos(a), 1.55, 4 * math.sin(1.1 * s) + e * math.sin(a)]) + g.normal(size=3) * [.5, .1, .5]; yaw, up = a * 2.3 + s + g.normal() * .5, math.radians(g.uniform(22, 62)); d = np.array([math.cos(yaw) * math.cos(up), math.sin(up), math.sin(yaw) * math.cos(up)]); r = np.cross(d, [0, 1, 0]); r /= np.linalg.norm(r); C.append(c); R.append(np.stack([r, np.cross(d, r), d], 1))
    C, R = np.array(C), np.array(R); lit = np.clip((x := many(rods[:, :3].copy(), rods[:, 3:6].copy(), rods[:, 6].copy(), C, R, 229., 240, 320, 4)) + g.normal(size=x.shape) * .03, 0, 1); ny, nx = lit.shape[1:]; ask = np.zeros(lit.shape, np.uint8)
    for i in range(n):
        b = ndimage.gaussian_filter(g.normal(size=(ny, nx)), 4); ask[i][b > np.quantile(b, .9)] = 2
    off = [(q * math.cos(a), q * math.sin(a), g.normal() * 2 * IN) for a, q in ((g.uniform(0, 2 * math.pi), g.uniform(3, 8) * IN) for _ in range(walks))]; T = [tilt(lean) if lean else np.eye(3) for _ in range(walks)]
    C = C @ M[:3, :3].T + M[:3, 3] + np.array(off)[S] + g.normal(size=C.shape) * step * IN / math.sqrt(3) + np.array([.8, .6, 0]) * all_off * IN; R = np.einsum("ij,njk->nik", M[:3, :3] / np.cbrt(np.linalg.det(M[:3, :3])), R); R = np.array([T[s] @ tilt(turn) @ r for s, r in zip(S, R)]); one_ = np.ones(n)
    return TG.placed(dict(C=C, R=R, f=one_ * 229 / 4, cx=one_ * nx / 2, cy=one_ * ny / 2, h=np.full(n, ny), w=np.full(n, nx), off=np.arange(n) * ny * nx, px=np.zeros(n * ny * nx, np.uint8), lit=np.round(lit.ravel() * 250).astype(np.uint8), ask=ask.ravel(), set=S, names=[f"walk {i + 1}" for i in range(walks)], twin=False, burnt=0, M=np.eye(4), lost=None), {**TG.KNOBS, **KNOBS})


def _spoilt(rods, M, G, seed=0):
    """The wood's cells as they really go wrong -> {what is wrong: (the lidar's plant, the walks' own)}"""
    from scipy import ndimage
    g = np.random.default_rng(100 + seed); cells = lambda r, k=True: tuple(TG.cells_of(r[k & (r[:, 7] < 100) & q], M, G) for q in (r[:, 7] % 3 != 1, r[:, 7] % 3 == 1)); true = cells(rods); full = sum(true).sum(2); rr, qq = np.arange(G["h"])[:, None], np.arange(G["w"])[None]  # noqa: E731

    def moved(lo, hi):
        r = rods.copy()
        for t in range(16):
            a, q, k = g.uniform(0, 2 * math.pi), g.uniform(lo, hi) / TG.BIG, r[:, 7] == t; r[np.ix_(k, [0, 3])] += q * math.cos(a); r[np.ix_(k, [2, 5])] += q * math.sin(a)
        return cells(r)

    def ghosts(n):                                                # crowns 16 ft wide and 20 ft deep where there is none
        o = np.zeros(true[0].shape)
        while n:
            r, q = g.integers(20, 76), g.integers(20, 80); near = np.hypot(qq - q, rr - r) < 5
            if (full[near] > 0).mean() < .35:
                o[near, 5:11] = g.uniform(.1, .35); n -= 1
        return o
    smear = lambda a, m: np.maximum(0, ndimage.uniform_filter(a, (2 * int(m) + 1, 2 * int(m) + 1, 1), mode="constant")); t = [t for t in g.permutation(16) if t % 3 != 1 and np.hypot(*rods[(rods[:, 6] > .1) & (rods[:, 7] == t)][0][[0, 2]]) < 15][0]; a, b = moved(.15, .6)  # noqa: E731
    return true, {"right as it is": true, "all crowns 1 to 3 ft off": moved(.3, .9), "twice as dense": (2 * true[0], 2 * true[1]), "smeared over 3 x 3 m": (smear(true[0], 3), smear(true[1], 3)), "three phantom crowns": (true[0] + ghosts(3), true[1]), "a crown missing": cells(rods, rods[:, 7] != t),
                  "all of it at once": (1.3 * (.5 * smear(a, 2) + .5 * smear(a, 3)) + ghosts(2), 1.3 * b)}


def selftest(say=print):
    import tempfile

    import tune_evidence as TE
    t0 = time.time(); clock = lambda: f"[{time.time() - t0:3.0f} s]"; K = {**TG.KNOBS, **KNOBS}; g = np.random.default_rng(2); rods = TG.wood(); draw = TG._tools()[0]; many = _snapper(draw); quiet = lambda s: None  # noqa: E731
    U = np.array([[math.cos(TG.TURN), -math.sin(TG.TURN), 0], [math.sin(TG.TURN), math.cos(TG.TURN), 0], [0, 0, 1]]) @ np.array([[1., 0, 0], [0, 0, -1], [0, 1, 0]]) * TG.BIG; M = np.eye(4); M[:3, :3], M[:3, 3] = U, [121., 301., TG.GROUND]
    G = dict(w=100, h=96, nz=18, z0=TG.GROUND - 1, dz=1.); G["east"], G["north"] = 121. + (np.arange(100) - 49.5) * .5, 301. - (np.arange(96) - 47.5) * .5; G["ground"] = np.full((96, 100), TG.GROUND); E, N = np.meshgrid(G["east"], G["north"]); X = np.stack([E, N, G["ground"], np.ones_like(E)], -1).reshape(-1, 4) @ np.linalg.inv(M).T; zone, fold = (x.reshape(E.shape).astype(np.int64) for x in TE.fold_of(X[:, 0], X[:, 2])[:2]); none = np.zeros(E.shape, np.uint8)
    true, spoilt = _spoilt(rods, M, G); model = lambda c: TG._light(*c)  # noqa: E731
    # the lawn between the trees, and the light on it: each spot's from the sun so high, over 45 degrees of the compass (three hours of a day)
    from scipy import ndimage
    r, q = np.mgrid[0:96, 0:100]; k = (ndimage.maximum_filter(sum(true)[..., :3].sum(2), 3) == 0) & (r % 2 == 0) & (q % 2 == 0) & (np.hypot(q - 50, r - 48) < 30); LAWNS = np.stack([E[k], N[k], np.full(int(k.sum()), TG.GROUND + .1)], 1)

    def ground(*maps):
        T = sunlit(G, [np.asarray(m, np.float32).ravel() for m in maps], [np.ones(G["h"] * G["w"] * G["nz"], np.uint8)] * len(maps), LAWNS, ways=np.arange(40) * 9.); return np.moveaxis(T.reshape(3, 8, 5, len(LAWNS), len(maps)).mean(2), -1, 0)
    sun = ground(sum(true), sum(true))[0]; off = lambda T: ([100 * float(x.mean()) for x in T - sun], [100 * float(np.abs(x).mean()) for x in T - sun])  # noqa: E731

    # ---- THE LINES BY BLOCKS against tune_gap's own walk, on cells drawn at random; and the slope against small steps
    c = g.random((G["h"], G["w"], G["nz"])); mu = np.where(c < .2, g.random(c.shape), 0).astype(np.float32).ravel(); kd = np.where(mu > 0, g.choice([OURS, WALKS, TG.PART], len(mu)), 0).astype(np.uint8); some = _snaps(many, rods, M, 12, 3, 5); R = asked(some, G, [mu, mu], [kd, kd], K)
    for size in (.5, 1., 2.):
        Q = {**K, "block": size}; B = blocks(mu, kd, G, Q); S = lines(some, G, mu, B, R, Q); f = g.uniform(0, 3, B["n"]); m2 = mu.copy(); m2[B["cells"]] *= f[B["inv"]].astype(np.float32); T2 = asked(some, G, [m2, mu], [kd, kd], K, tall=R["tall"]); far = np.abs(kernels()["stops"](S["ptr"], S["idx"], S["val"], f) - T2["tau"][S["k"], 0, :2].sum(1)).max(); own_ = misfit({**S, "y": np.exp(-T2["tau"][S["k"], 0].sum(1).astype(np.float64))}, weigh(S, np.ones(len(S["y"]))), kernels()["stops"](S["ptr"], S["idx"], S["val"], f), 1., 1.)[0]; assert own_ < 1e-3, ("against its own light, what is built in part with it, it is not right", own_); assert far < 2e-3 and (B["of"] >= 0).sum() == np.isin(kd, (1, 2)).sum(), far
        q = round(size * 2); at = np.stack([B["cells"] // 1800 // q, B["cells"] // 18 % 100 // q, B["cells"] % 18 // max(1, round(size))], 1); has = np.zeros((99, 103, 21, 2), int); has[(*at.T, B["what"][B["inv"]])] = 1; both = has.sum(3); due = int(has.all(3).sum() + (both[1:] * both[:-1]).sum() + (both[:, 1:] * both[:, :-1]).sum() + (both[:, :, 1:] * both[:, :, :-1]).sum()); i, j = B["edges"].T; pos = np.zeros((B["n"], 3)); pos[B["inv"]] = at; assert len(i) == due == len({(min(x), max(x)) for x in B["edges"].tolist()}) and np.abs(pos[i] - pos[j]).sum(1).max() == 1, ("neighbours left out, or that are none", len(i), due)
    v = weigh(S, np.ones(len(S["y"]))); first = np.ones(B["n"]); h = sought(S, B, v, first * .7, first, K); x = g.uniform(.2, 2, B["n"]); J, dn = h(x); w = g.normal(size=B["n"]); e = 1e-5; num = (h(x + e * w)[0] - h(x - e * w)[0]) / 2 / e; assert abs(num - dn @ w) < 1e-4 * abs(num), (num, dn @ w); bad = (sought({**S, "y": 1 - S["y"]}, B, v, first * .7, first, K)(x)[1]) @ w; assert abs(num - bad) > .01 * abs(num), "the check of the slope catches nothing"
    say(f"{clock()} a line's blocks stop what tune_gap's walk says its cells do (blocks of half a metre, 1 and 2 m), and what is made least falls the way it says ({num:.3f} by small steps, {dn @ w:.3f} by itself)")

    assert np.bincount(S["spot"], v).max() < S["unit"] * (1 + 1e-9) < np.bincount(S["spot"], S["v"]).max(), "a place that saw a spot in many photos counts it many times"

    # ---- THE SUN IS IN THE SOUTH: a wall 20 ft off shades a spot from there and not from the north; and the number a lot is no business of the walks' own hedges, nor takes a cell past `most`
    mid = np.array([[121., 301., TG.GROUND + .1]]); wall = np.zeros((2, G["h"], G["w"], G["nz"]), np.uint8); wall[0, 60, 20:80, :14] = wall[1, 36, 20:80, :14] = TG.BUILT; T = sunlit(G, [(x > 0).ravel() * np.float32(4.6) for x in wall], [x.ravel() for x in wall], mid); assert T[:2, :, 0, 0].max() == 0 and T[..., 1].min() == 1, "the sun does not stand in the south"
    m = model((.15 * true[0], 3 * true[1])); hedge = np.zeros((G["h"], G["w"], G["nz"]), bool); hedge[20:30, 40:60, 1:3] = True; hedge = hedge.ravel() & (m["kind"] != OURS); m["bare"][hedge], m["kind"][hedge] = 2.3, WALKS; L = _snaps(many, rods, M, 60, 3, 80); F = scan(L, G, m, asked(L, G, [m["bare"], m["bare_lidar"]], [m["kind"], m["kind_lidar"]], K), np.ones(60, bool), K); q = m["bare"] > 0; r = F["bare"][q] / m["bare"][q]; high = (m["kind"] == WALKS) & (np.arange(len(q)) % G["nz"] >= 3)
    assert np.array_equal(F["bare"][hedge], m["bare"][hedge]) and F["g"][1] < .6 and np.median(F["bare"][high] / m["bare"][high]) < .6 and r.max() < K["most"] + 1e-3 and (r > .98 * K["most"]).any() and np.array_equal(alone(m, F, K)[hedge], m["bare"][hedge]), ("a hedge no picture looks through is thinned with the crowns, or a cell made denser than `most` times", F["g"], r.max())
    say(f"{clock()} the sun stands in the south; crowns that wanted {1 / .15:.1f} times are given {K['most']:g} and no more; the walks' own made {F['g'][1]:.2f} as dense, and the hedge among them left as it was")

    # ---- A HOUSE ONLY THE LIDAR HAS (2026-12-25, docs/LIDAR-GATES.md row 16), long gone: every photo is taken from this side of it, and the crowns behind it stand three times as dense in the map as in truth. As it was no line through it is heard and they stay so; with --apart map they are solved for like the rest. One the finished map has too stops
    # the lines either way; and without the word, or with `any`, all is as it was, what is written of the solve included
    far = np.arange(G["w"])[None, :, None] >= 64; m = model([np.where(far, 3 * x, x) for x in true]); gone = np.zeros((G["h"], G["w"], G["nz"]), bool); gone[:, 62:64, :16] = True; gone = gone.ravel(); [m.update({a: np.where(gone, b, m[a]).astype(m[a].dtype)}) for a, b in (("bare_lidar", 4.6), ("kind_lidar", TG.BUILT))]; L = _snaps(many, rods, M, 100, 5, 61); use = L["C"][:, 0] < 125; o = {}
    for a, still_there in ((None, 0), ("any", 0), ("map", 0), (None, 1), ("map", 1)):
        b, k = (np.where(gone, x, y).astype(y.dtype) if still_there else y for x, y in ((4.6, m["bare"]), (TG.BUILT, m["kind"]))); R = asked(L, G, [b, m["bare_lidar"]], [k, m["kind_lidar"]], K); o[a, still_there] = scan(L, G, dict(m, bare=b, kind=k), R, use, K if a is None else {**K, "apart": a})
    F = o["map", 0]; seen = np.zeros(len(gone), bool); seen[F["B"]["cells"][F["X"]["asked"][F["B"]["inv"]]]] = True; seen &= (np.broadcast_to(far, (G["h"], G["w"], G["nz"])).ravel()) & (m["bare"] > 0); r = [float(x[seen].sum() / sum(true).ravel()[seen].sum()) for x in (m["bare"], o[None, 0]["bare"], F["bare"])]; say(f"{clock()} behind a house only the lidar has, crowns {r[0]:.1f} times as dense as they are come out {r[1]:.2f} times, with --apart map {r[2]:.2f}; {o[None, 0]['heard']:,} lines heard, and {F['heard']:,}")
    assert np.array_equal(o[None, 0]["bare"], o["any", 0]["bare"]) and np.array_equal(o[None, 1]["bare"], o["map", 1]["bare"]) and o[None, 1]["heard"] == o["map", 1]["heard"] and "apart" not in K, "without the word the solve is not what it was, or a house that stands lets lines through"
    assert r[1] > 2.6 and r[2] < 2.1 and F["heard"] > 1.2 * o[None, 0]["heard"], ("a house only the lidar has still hides the trees behind it", r)

    # ---- THE TABLE
    pics = {n: _snaps(many, rods, M, n, w, 20 + n) for n, w in ((60, 3), (200, 5), (600, 8))}; other = _snaps(many, rods, M, 60, 2, 977); O = {}
    pics["bad"] = _snaps(many, rods, M, 200, 5, 41, turn=1., step=6.); pics["worse"] = _snaps(many, rods, M, 200, 5, 43, turn=2., step=12., lean=1.); pics["all off"] = _snaps(many, rods, M, 200, 5, 45, all_off=24.)
    say(f"{clock()} a made-up wood (tune_gap's: 16 bare trees, twigs a third of an inch thick) photographed on made-up walks. Each fit is asked of 60 photos of two other walks, which stand 3 to 8 in off as well, and of THE LIGHT ON THE LAWN between the trees, {len(LAWNS):,} spots, against the true cells': the sun 27 / 45 / 65 degrees up, by three hours of the day. In truth {' / '.join(pc(x.mean(), 0) for x in sun)}% of it comes through")

    def row(name, cells, who=200, **kw):
        L, m, Q = pics[who], model(cells), {**K, **kw}; R = asked(L, G, [m["bare"], m["bare_lidar"]], [m["kind"], m["kind_lidar"]], Q); F = scan(L, G, m, R, np.ones(len(L["C"]), bool), Q); one_ = alone(m, F, Q); P = TG.patches(asked(other, G, [m["bare"], one_, F["bare"], m["bare_lidar"]], [m["kind"], m["kind"], F["kind"], m["kind_lidar"]], K), other, G, zone, none, K, 7.5)
        T = ground(m["bare"], one_, F["bare"]); o = dict(err=[100 * float(np.abs(P["light"][:, i] - P["pic"]).mean()) for i in range(3)], light=[100 * float((P["light"][:, i] - P["pic"]).mean()) for i in range(3)], lawn=[off(t) for t in T], g=F["g"], F=F, P=P, m=m); a = lambda i, j: " / ".join(f"{x:+.1f}" if not j else f"{x:.1f}" for x in o["lawn"][i][j]); o["sun"] = [float(np.mean(t[1])) for t in o["lawn"]]; o["dark"] = [float(np.mean(t[0])) for t in o["lawn"]]  # noqa: E731
        say(f"  | {name} | {o['err'][0]:.1f} -> {o['err'][2]:.1f} ({o['err'][1]:.1f}) | {o['light'][0]:+.1f} -> {o['light'][2]:+.1f} | {a(0, 0)} -> {a(2, 0)} | {a(0, 1)} -> {a(2, 1)} ({a(1, 1)}) |"); O[name] = o; return o
    say("  | what is wrong with the map (200 photos of 5 walks fitted on, where not said) | photos not fitted on: error a patch, points (the one number a lot alone) | their light as a whole | light on the lawn less the truth's | a spot's light off by (the one number a lot alone) |\n  |---|---|---|---|---|")
    for nm, c in spoilt.items():
        row(nm, c)
    A, R_, Z = spoilt["all of it at once"], spoilt["right as it is"], spoilt["a crown missing"]
    for nm, who in (("cameras 1 degree and 6 in off", "bad"), ("cameras 2 degrees and 12 in off, walks turned a degree", "worse")):
        row("right, " + nm, R_, who); row("all at once, " + nm, A, who)
    for n in (60, 600):
        row(f"right, {n} photos", R_, n); row(f"all at once, {n} photos", A, n)
    row("a crown missing, --add 1", Z, add=1); row("right, --add 1", R_, add=1); row("all at once, --add 1, blocks of 2 m", A, add=1, block=2.); row("right, every walk 24 in off the same way", R_, "all off")
    row("FAULT: all at once, 60 photos, no wide asking", A, 60, steady=0.); row("FAULT: right, 60 photos, nothing held (hold, smooth 0; blocks of half a metre; 150 rounds)", R_, 60, hold=0., smooth=0., block=.5, rounds=150)
    e, w, b = (lambda n: O[n]["err"][0] - O[n]["err"][2]), (lambda n: O[n]["sun"][0] - O[n]["sun"][2]), (lambda n: abs(O[n]["dark"][2])); say(f"{clock()} the table is made")
    assert all(e(n) > -.45 and O[n]["sun"][2] < 1.6 and b(n) < 1.2 for n in O if n.startswith("right") and "24 in" not in n), "a map already right is not left alone"
    assert e("twice as dense") > 9 and O["twice as dense"]["sun"][2] < 1.3 and np.allclose(O["twice as dense"]["g"][:2], .5, atol=.06) and all(e(n) > .3 * O[n]["err"][0] and w(n) > .15 * O[n]["sun"][0] and b(n) < 1.3 for n in ("all crowns 1 to 3 ft off", "smeared over 3 x 3 m", "three phantom crowns")), {n: (e(n), w(n), b(n)) for n in O}
    assert all(e(n) > .5 * O[n]["err"][0] and w(n) > .5 * O[n]["sun"][0] and b(n) < 1 for n in O if n.startswith("all")and "at once" in n) and O["all at once, 60 photos"]["err"][2] > O["all of it at once"]["err"][2] > O["all at once, 600 photos"]["err"][2], "more photos do not tell more"
    assert e("a crown missing") > -.2 and w("a crown missing") > -1.2 and e("a crown missing, --add 1") > .7 and w("a crown missing, --add 1") > -.3 and b("a crown missing, --add 1") < b("a crown missing") - .5 and e("right, --add 1") > -.3, "plant put where there is none, or none where there is"
    F = O["a crown missing, --add 1"]["F"]; c = F["added"]; q = (ndimage.maximum_filter(sum(true), (5, 5, 3)) > 0).ravel()[c]; share, lost = float(F["bare"][c][q].sum() / F["bare"][c].sum()), float(sum(true).sum() - O["a crown missing"]["m"]["bare"].sum()); say(f"    --add 1 where a crown is missing: {len(c):,} cells, {pc(share, 0)}% of what they stop within a metre of what truly stands; they stop {pc(F['bare'][c].sum() / lost, 0)}% of what the missing crown does"); assert share > .87 and len(c) < 1600, "plant put where the sky was seen clear"; F, m = (O["a crown missing"][x] for x in ("F", "m")); lo = [int((np.flatnonzero(missing(F["S"], F["B"], F["X"], np.ones(len(F["S"]["y"])), m["bare"], m["kind"], dict(G, ground=G["ground"] + x), K)) % G["nz"]).min()) for x in (0, 4)]; assert lo[0] < 7 <= lo[1], ("plant put lower than 6.6 ft over the ground", lo)
    n = "FAULT: all at once, 60 photos, no wide asking", "FAULT: right, 60 photos, nothing held (hold, smooth 0; blocks of half a metre; 150 rounds)"; assert O[n[0]]["err"][2] > O["all at once, 60 photos"]["err"][2] + .7 and O[n[0]]["sun"][2] > O["all at once, 60 photos"]["sun"][2] + .4 and O[n[1]]["err"][2] > O["right, 60 photos"]["err"][2] + .4 and O[n[1]]["sun"][2] > 2 * O["right, 60 photos"]["sun"][2], "the table would not see these faults"

    # ---- WHAT GOES IN LEAF TOO: phantoms, hardly any of what stands
    F, ghost = O["three phantom crowns"]["F"], (O["three phantom crowns"]["m"]["bare"] > sum(true).ravel() + .02); c = emptied(F); t = sum(true).ravel(); say(f"{clock()} --leaf 1 would empty {len(c):,} cells of the wood with phantom crowns in leaf too, {pc(ghost[c].mean(), 0)}% of them phantom; what truly stands in the rest is {pc(t[c].sum() / t.sum(), 2)}% of all that does; of the phantoms' cells {pc(np.isin(np.flatnonzero(ghost), c).mean(), 0)}% go"); assert len(c) > 200 and ghost[c].mean() > .9 and t[c].sum() < .005 * t.sum() and (F["bare"][c] <= GONE["left"] * O["three phantom crowns"]["m"]["bare"][c] + 1e-6).all(), "emptied in leaf what stands"
    b2 = F["bare"].copy(); h, w, nz, dz = F["shape"]; q, d_ = int(c[len(c) // 2]), round(GONE["twig"] / .5); put_ = q + nz * (d_ if q // nz % w < w - d_ else -d_); b2[put_] = .5; kept = np.setdiff1d(c, emptied({**F, "bare": b2})); r_, c_, l_ = (lambda x: (x // nz // w, x // nz % w, x % nz))(kept); r0, c0, l0 = put_ // nz // w, put_ // nz % w, put_ % nz; side = round(GONE["twig"] / .5); assert q in kept and (np.abs(r_ - r0) <= side).all() and (np.abs(c_ - c0) <= side).all() and (np.abs(l_ - l0) <= max(1, round(GONE["twig"] / dz))).all() and len(emptied(F, 0)) >= len(c), "a twig that stands does not keep the leaves about it, or keeps them farther than it should"
    say(f"    one twig put {GONE['twig']:g} m from a cell so emptied keeps {len(kept):,} cells about it in leaf; without asking what stands beside them {len(emptied(F, 0)):,} cells would go")
    # ...AND WHERE SOLID CUBES STAND FOR BARE TWIGS (a third of the lidar's shade, 6.48) nothing that stands is taken for gone: by how little is left of it alone it would be
    r = np.random.default_rng(6); o = row("right, but one cell in ten called solid, --add 1, blocks of 2 m", [np.where((x > .02) & (r.random(x.shape) < .1), 4.6, x) for x in true], add=1, block=2., common=0); was_ = dict(GONE); c = emptied(o["F"]); GONE.update(rest=9., clear=0., twig=0); c0 = emptied(o["F"]); GONE.update(was_); lost = [float(t[x].sum() / t.sum()) for x in (c0, c)]
    say(f"    by a tenth left and the lines alone {len(c0):,} of its cells would go in leaf, {pc(lost[0], 1)}% of all that stands; asked for clear sky through them {len(c):,}, {pc(lost[1], 2)}%"); assert lost[0] > .02 and lost[1] < .003, ("plant that stands is taken for gone where solid cubes stand beside it", len(c0), len(c), lost)

    # ---- WHAT IS LEFT OUT IS NOT HEARD: a walk left out, and the lock box, may say what they like
    L, m = pics[200], model(A); ear = lambda L, use, Q, f=None: (lambda R: scan(L, G, m, R, use, Q, f))(asked(L, G, [m["bare"], m["bare_lidar"]], [m["kind"], m["kind_lidar"]], Q)); Q = {**K, "rounds": 8}; use = L["set"] != 4; own = np.repeat(np.arange(len(L["C"])), 80 * 60); mad = dict(L, lit=np.where(L["set"][own] == 4, 250 - L["lit"], L["lit"]).astype(np.uint8)); x, y, z = ear(L, use, Q), ear(mad, use, Q), ear(mad, use | True, Q); assert np.array_equal(x["bare"], y["bare"]) and not np.allclose(x["bare"], z["bare"], atol=1e-3), "a walk left out is heard"
    boxed = {**Q, "box": 1}; R = asked(L, G, [m["bare"], m["bare_lidar"]], [m["kind"], m["kind_lidar"]], K); x = scan(L, G, m, R, use | True, boxed, fold); R2 = dict(R, lit=np.where(TG.lockbox_(R, L["C"], G, fold, 1), 1 - R["lit"], R["lit"])); y = scan(L, G, m, R2, use | True, boxed, fold); z = scan(L, G, m, R2, use | True, Q, fold); inn = np.repeat((fold == 3).ravel(), 18) & (m["bare"] > 0); same = alone(m, x, K); assert np.array_equal(x["bare"], y["bare"]) and np.allclose(x["bare"][inn], same[inn], rtol=1e-5) and not np.allclose(z["bare"], y["bare"], atol=1e-3) and not np.allclose(x["bare"][~inn], same[~inn], atol=1e-3), "the lock box is heard, or solved for"
    say(f"{clock()} a walk left out, and with --box 1 the lines of the lock box, may be turned upside down and move no cell; the lock box's {int(inn.sum()):,} cells get the one number a lot alone")

    # ---- EACH WALK LEFT OUT IN TURN: a right map is not told to be bettered; the spoilt one is; and what it cannot see
    for nm, who, c in (("the right map", 200, true), ("all of it at once", 200, A), ("the right map, every walk 24 in off the same way", "all off", true)):
        lines_ = []; o = crossed(pics[who], G, zone, none, model(c), None, {**K, "draws": 60, "rounds": 12}, say=lines_.append); u = o["beside"]["solved beside as it was"]; a = [100 * o["whole"][q]["mean_err"] for q in ("as it was", "solved")]; say(f"{clock()} cross, {nm}: {a[0]:.1f} -> {a[1]:.1f} a patch, {u['says'].split(':')[-1].strip().lower()} ({pc(u['right']['at'], 0)}% of the light it moves the pictures' way)" + (": IT CANNOT SEE THAT ALL OF THEM ARE WRONG ALIKE (the table's row says what it does to the lawn)" if who == "all off" else ""))
        if nm == "all of it at once":
            [say("    " + x) for x in lines_]; assert u["says"].startswith("NEARER") and a[1] < .6 * a[0] and all(v["solved"] < v["was"] for v in o["walks_each"].values()) and all(len(x) < 890 for x in lines_), u
        elif who == 200:
            assert "NEARER" not in u["says"] and a[1] < a[0] + .3, (a, u["says"])

    L = pics[60]; own = np.repeat(np.arange(60), 80 * 60); mad = dict(L, lit=np.where(L["set"][own] == 2, 250 - L["lit"], L["lit"]).astype(np.uint8)); x, y = (np.array(crossed(q, G, zone, none, model(A), None, {**K, "draws": 5, "rounds": 1, "anyway": 1}, say=quiet)["common"]) for q in (L, mad)); assert np.array_equal(x[2], y[2]) and (np.abs(x - y)[:2] > .01).any(1).all(), ("in `cross` a walk is heard where it is to be left out, or is not where it is not", x, y)

    # ---- FROM FILES TO FILES, by tune_gap's own roads: three walks as a phone sends them, their photos read by sky_open and tune_gap; the judge the video's frames of the same wood, which no fit has heard
    d = tempfile.mkdtemp(prefix="tune-thin-")
    try:
        Y = TG.made(quiet, t0, frames=24); m = model(A); words = TG._on_disk(d, Y, [("was", m)], zone, fold); was, now = f"{d}/was", f"{d}/now"; (m["bare"] * 3).astype("<f4").tofile(f"{was}/light-fused-leaf.f32"); (m["bare_lidar"] * 3).astype("<f4").tofile(f"{was}/light-lidar-leaf.f32"); np.where(m["kind"] == WALKS, m["bare"], 0).astype("<f4").tofile(f"{was}/light-fused-fill.f32"); np.ones(G["h"] * G["w"], np.uint8).tofile(f"{d}/grid/grid-lawn.u8"); raws = []
        for i, (n, x, z) in enumerate(((22, 0, 0), (20, 7, 4), (18, -5, -7))):      # (tune_gap's walk goes round the middle: the wood is pushed aside under it, and the map with it)
            by = np.array([x, 0., z]); M2 = M.copy(); M2[:3, 3] += M[:3, :3] @ by; os.makedirs(f"{d}/w{i}"); raws.append(TG._walk_on_disk(f"{d}/w{i}", dict(Y, rods=Y["rods"] - np.r_[by, by, 0, 0], P=Y["P"] - by, M=M2), np.random.default_rng(90 + i), shots=n)[0])
        TG.photos(f"{d}/ph.npz", words[1], [(x, x) for x in raws], say=quiet); say(f"{clock()} three walks of the wood as a phone sends them, and its video frames, are read by the tools themselves"); lines_ = []; o = fit(f"{d}/ph.npz", words[1], words[2], was, now, dict(leaf=1), say=lines_.append); [say("    " + x) for x in lines_]
        rd = lambda q, f, t="<f4": np.fromfile(f"{q}/light-{f}", t); a, b = rd(was, "fused-bare.f32"), rd(now, "fused-bare.f32"); plant = np.isin(m["kind"], (1, 2)); c = emptied(o["F"]); lf, ln = rd(was, "fused-leaf.f32"), rd(now, "fused-leaf.f32"); q = np.ones(len(a), bool); q[c] = False; other_ = [f for f in os.listdir(was) if open(f"{was}/{f}", "rb").read() != open(f"{now}/{f}", "rb").read()]
        for what, ok in (("nothing changed", not np.array_equal(a, b)), ("something changed that is no plant", np.array_equal(a[~plant], b[~plant])), ("under nothing, or past the cap", b.min() >= 0 and b.max() <= max(KNOBS["cap"] + 1e-4, a.max())), ("the copy in leaf", len(c) > 0 and np.array_equal(lf[q], ln[q]) and not ln[c].any()), ("the other files", set(other_) == {"light.json", "light-fused-bare.f32", "light-fused-leaf.f32"}), ("what was done", "thin" in json.load(open(f"{now}/light.json"))), ("the light on the lawn", all(x < y for x, y in zip(o["lawn"]["was"], o["lawn"]["solved"]))), ("a line too long for a phone's log", all(len(x) < 890 for x in lines_))):
            assert ok, what
        J = TG.judge(*words[:3], None, [("was", was), ("solved", now)], twin_map=f"{d}/map.json", K=dict(draws=100), lockbox=True, say=quiet); u = J["beside"]["solved"]; w = J["whole"]; say(f"{clock()} THE JUDGE (tune_gap on {len(Y['looks'])} video frames of two days) on what {sum(len(np.load(f'{d}/ph.npz')[q]) for q in ('C',))} photos made: {u['says']}; error a patch {pc(w['was']['lit']['mean_err'])} -> {pc(w['solved']['lit']['mean_err'])}, light {100 * float(w['was']['lit']['bias']['at']):+.1f} -> {100 * float(w['solved']['lit']['bias']['at']):+.1f}, {TG.three(u['right'], d=0)}% of what it moves the pictures' way"); assert u["right"]["at"] > .75 and u["right"]["lo"] > .5 and w["solved"]["lit"]["mean_err"] < .55 * w["was"]["lit"]["mean_err"] and abs(float(w["solved"]["lit"]["bias"]["at"])) < .03
        ver = np.zeros((G["h"], G["w"], G["nz"]), np.uint8); ver[40:46, 60:68, :7] = 2; ver.tofile(f"{words[2]}/ev-verdict.u8")      # (from here on the twin knows a house no map has)
        o = main(["fit", f"{d}/ph.npz", words[1], words[2], was, f"{d}/more", "--leave", "2", "--add", "1"], say=quiet); more = o["F"]["added"]; kd, bb, ll = rd(f"{d}/more", "fused-kind.u8", np.uint8), rd(f"{d}/more", "fused-bare.f32"), rd(f"{d}/more", "fused-leaf.f32"); q = np.ones(len(kd), bool); q[more] = False; assert o["left"] == [2] and o["the walks left out"]["solved"]["mean_err"] < o["the walks left out"]["as it was"]["mean_err"] and len(more) > 20 and (kd[more] == WALKS).all() and (m["kind"][more] == 0).all() and (bb[more] > 0).all() and (ll[more] >= bb[more]).all() and np.array_equal(kd[q], m["kind"][q]) and np.array_equal(ll[q], lf[q]), "a walk left out, or plant put there"
        main(["cross", f"{d}/ph.npz", words[1], words[2], was, f"{d}/x.json", "--draws", "30", "--rounds", "8"], say=quiet); x = json.load(open(f"{d}/x.json")); assert x["ok"] and x["walks"] == 3 and x["whole"]["solved"]["mean_err"] < x["whole"]["as it was"]["mean_err"], x["whole"]
        # --still 1: the walks' own plant under 6.6 ft stays to the last bit and is still called theirs, though without the word the solve moves it; low by the ground the fused model stands on (here 2 ft higher in the east half), not by the lidar's
        shutil.copytree(was, f"{d}/hedged"); g2 = np.where(np.arange(G["w"])[None] >= 50, G["ground"] + .6, G["ground"]).astype("<f4"); g2.tofile(f"{d}/hedged/light-fused-ground.f32"); up2 = (G["z0"] + G["dz"] * (np.arange(G["nz"]) + .5) - g2[..., None].astype(float)).ravel()
        hedge = np.zeros((G["h"], G["w"], G["nz"]), bool); hedge[30:66:4, 20:80, 1:4] = True; hedge = hedge.ravel() & (m["kind"] == 0); ah, kh, lh = a.copy(), m["kind"].copy(), lf.copy(); ah[hedge], kh[hedge], lh[hedge] = 2.3, WALKS, 2.3; low = (kh == WALKS) & (up2 < KNOBS["low"]); high = (kh == WALKS) & ~low; [x.tofile(f"{d}/hedged/light-fused-{n}") for x, n in ((ah.astype("<f4"), "bare.f32"), (kh, "kind.u8"), (lh.astype("<f4"), "leaf.f32"))]
        own = [fit(f"{d}/ph.npz", words[1], "-", f"{d}/hedged", f"{d}/still{x}", dict(leaf=1, add=1, block=2., common=0, still=x), say=quiet)["F"]["added"] for x in (0, 1)]; (b0, k0), (b1, k1) = ((rd(f"{d}/still{x}", "fused-bare.f32"), rd(f"{d}/still{x}", "fused-kind.u8", np.uint8)) for x in (0, 1)); q = np.ones(len(k1), bool); q[own[1]] = False
        assert low.sum() > 400 and np.mean(b0[low] != ah[low]) > .05 and np.array_equal(b1[low], ah[low]) and np.array_equal(k1[q], kh[q]) and (k1[~q] == WALKS).all() and np.array_equal(rd(f"{d}/still1", "fused-leaf.f32")[low], lh[low]) and np.mean(b1[high] != ah[high]) > .1, ("--still: the walks' own low plant is moved, or called something else, or the rest of theirs is not solved for", int(low.sum()), float(np.mean(b0[low] != ah[low])), float(np.mean(b1[high] != ah[high])))
        # PHOTOS OF ANOTHER LOT, here the same walks moved 16 ft and turned (moved, for this wood stands in rings and looks alike when only turned about its middle), and photos none of which stands on the grid: neither is to be solved by; and the twin's
        # word on what is built is not heard by the fit
        z = dict(np.load(f"{d}/ph.npz")); o = np.array([121., 301., 0]); q = np.array([[-.342, -.940, 0], [.940, -.342, 0], [0, 0, 1]]); np.savez(f"{d}/other.npz", **{**z, "C": (z["C"] - o) @ q.T + o + [4, -3, 0], "R": np.einsum("ij,njk->nik", q, z["R"])}); np.savez(f"{d}/far.npz", **{**z, "C": z["C"] + 1000.}); fit(f"{d}/ph.npz", words[1], words[2], was, f"{d}/house", dict(leaf=1), say=quiet); assert np.array_equal(rd(f"{d}/house", "fused-bare.f32"), b), "the twin's word on what is built moves the fit"
        for f in ("other", "far"):
            lines_ = []; o = cross(f"{d}/{f}.npz", words[1], "-", was, f"{d}/x.json", dict(draws=5), say=lines_.append); assert not o["ok"] and o["astray"] and "stopped" in lines_[-1] and not json.load(open(f"{d}/x.json"))["ok"], (f, lines_)
        shutil.copytree(was, f"{d}/again"); j = json.load(open(f"{was}/light.json")); json.dump({**j, "solved": {"blocks": 9}}, open(f"{d}/again/light.json", "w"))      # (a map solved already is not solved again)
        for bad_ in (lambda: fit(f"{d}/ph.npz", words[1], "-", f"{d}/again", f"{d}/no", say=quiet), lambda: fit(f"{d}/other.npz", words[1], "-", was, f"{d}/no", say=quiet), lambda: fit(f"{d}/far.npz", words[1], "-", was, f"{d}/no", say=quiet), lambda: fit(words[0], words[1], "-", was, f"{d}/no", say=quiet), lambda: fit(f"{d}/ph.npz", words[1], "-", was, was, say=quiet), lambda: fit(f"{d}/ph.npz", words[1], "-", was, f"{d}/no", leave=(7,), say=quiet)):
            try:
                bad_()
            except SystemExit:
                continue
            raise AssertionError("not refused: photos of another lot or off the grid, the judge's own frames, the light dir written over itself, or a walk there is none of")
        assert not os.path.exists(f"{d}/no"), "something was written of what was refused"; say(f"{clock()} photos of another lot (the walks moved and turned) and photos off the grid are not solved by; the twin's own frames neither; what the twin has built moves no cell")
        say(f"tune_thin: ok ({time.time() - t0:.0f} s)")
    finally:
        shutil.rmtree(d, ignore_errors=True)


# ---------------------------------------------------------------- called by hand or by a workflow

USAGE = "tune_thin: fit <photos.npz> <grid dir> <evidence dir, or -> <light dir in> <light dir out> [--leave <i,j>] [--apart map|any] [--<knob> <v>] | cross <photos.npz> <grid dir> <evidence dir, or -> <light dir in> <out.json> [--apart map|any] [--<knob> <v>] | --selftest"


def main(a, say=print):
    if a[:1] == ["--selftest"]:
        return selftest()
    rest, K, leave, i, all_ = [], {}, (), 1, {**TG.KNOBS, **KNOBS}
    while i < len(a):
        if a[i] == "--leave" and i + 1 < len(a):
            leave = tuple(int(x) for x in a[i + 1].split(",") if x.strip()); i += 2
        elif a[i] == "--apart" and a[i + 1:i + 2] and a[i + 1] in ("map", "any"):      # (a word, and no knob of the list: what is written of a solve without it stays to the byte)
            K["apart"] = a[i + 1]; i += 2
        elif a[i].startswith("--") and a[i][2:] in all_ and i + 1 < len(a):
            K[a[i][2:]] = type(all_[a[i][2:]])(float(a[i + 1])); i += 2
        elif a[i].startswith("--"):
            say(f"not a word this knows: {a[i]}\n{USAGE}"); sys.exit(1)
        else:
            rest.append(a[i]); i += 1
    if a[:1] in (["fit"], ["cross"]) and len(rest) == 5:
        return fit(*rest, K=K, leave=leave, say=say) if a[0] == "fit" else cross(*rest, K=K, say=say)
    say(USAGE); sys.exit(1)


if __name__ == "__main__":
    main(sys.argv[1:])
