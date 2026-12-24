#!/usr/bin/env python3
"""
WHOSE THE WRONGLY STOPPED LIGHT IS, AND WHETHER THE PLANT STANDS WHERE THE PICTURES HAVE IT (core session, 2026-12-24; docs/TWIN-TUNING.md).

Beside the pictures the shade map's bare trees read too dark, and part of that is PHANTOM SHADE (tune_gap.py): patches where the picture is over 95% sky and the map stops over a third of the light. The lidar was flown 8 to 9 years before the walks. Is it trees
that are gone, crowns out of their place, crowns smeared, crowns too dense, or evergreens? And the live map already takes away plant that the walks' photos see the sky through (sky_open.py, then fuse.js 4b): why did the phantom shade hardly fall? This asks both. It changes no map.

  python -I scan/tools/tune_phantom.py who   <skyframes.npz | gapphotos.npz> <grid dir> <evidence dir, or -> <out.json> --map <name> <light dir> [--twin-map <json>] [--photos <gapphotos.npz>] [--plants <maps dir or plants json>] [--lockbox] [--anyway] [--<knob> <v>]
  python -I scan/tools/tune_phantom.py slide <skyframes.npz | gapphotos.npz> <grid dir> <evidence dir, or -> <out.json> --map <name> <light dir> [--twin-map <json>] [--lockbox] [--anyway] [--<knob> <v>]
  python -I scan/tools/tune_phantom.py --selftest
      The files are tune_gap.py's own (its head says what each is). --photos: the walks' photos as a second witness beside the twin's frames. --plants: the map's record (a maps-<run> folder or a plants json), for what the live rule had said.
      Fold 3 is left out, as tune_gap leaves it, unless --lockbox. The lines, the patches, the bounds and what is set apart (whatever meets something built) are tune_gap's, by its own code; the solve is tune_thin.py's.

WHO. WHAT IS CHARGED, in points of light over all the patches, each patch counting alike:
  phantom light: along a line round which the picture is over 95% sky (the three blocks by three about it, 3 degrees), what the map stops beyond what the picture there lacks. (tune_gap's phantom shade counts patches; this is the light itself, small edges and all.)
  darkness: patch by patch, by how much the map is the darker, shared among the patch's lines by what the map stops of each. Where the map is the LIGHTER is said beside; the two together are tune_gap's "less the pictures'".
  Each line's is shared among the cells on it by what each stops. So all of it is on some cell, and shares add up to all.
HOW A CELL IS JUDGED. By tune_thin's solve, on these very pictures: how much of each half metre's density do all the lines that cross it leave it? So a line that is dark because another tree stands behind says nothing against the sky, nor for the cell. The answer is told and never made into a map.
  The solve begins with no cell denser than .3 a metre (bare crowns measure .04 to .23): a third of the lidar's shade is in cubes called solid (docs 6.48), and begun from those the solve empties the true twigs beside such a cube to make up for it: with one cube in thirty made solid half the phantom light of a made-up wood
  where nothing is gone was then called gone. That alone left up to a third of it so (one cube in twelve solid, one draw of the cubes in ten); a few such cubes in a crown's thin outskirts are told apart by a rule of their own now (`lone`), and none is, in 21 draws.
  NOTHING LEFT of a cell: under a quarter of its density and under .06 a metre; or it was seen from 3 tiles (10 ft) and more and in six of ten of them clear sky showed through it. TOO DENSE: under eight tenths left. Seen from one tile alone: not told.
HOW A THING IS MADE: cells with nothing left that touch, and what is half left right beside them. A clump wider than 26 ft is cut hill by hill (each column goes uphill on the light charged to it), so crowns that touch are not one thing. What is only too dense is told hill by hill too.
HOW A THING IS NAMED:
  GONE, OR NEVER THERE    half of it (its solid cubes counted as bare ones) lies 5 ft and more from anything the pictures leave standing, and it is seen clear from 3 tiles or more, from more than see it dark, and from half or more of those that would see the sky were it not there; and the pictures, asked once
    more of it as a whole (one factor on all of it, the rest as solved), leave it under four tenths of its density. (That last number is what is told of each thing. On the second reader's lots it was 0 to 10% for trees that were felled, and 5 to 20 where a tenth or a fifth of what the map says truly stood: such a thing may still be called gone.)
  THE EDGE OF WHAT STANDS nearer than that: a crown out of its place or smeared; or a few cubes called solid among the twigs of a crown's thin outskirts, however deep they lie (a clump over half of whose wrong light is in such cubes, and which is under 11 ft across or has twigs in it that stay). On which side what stands is, is said.
  THERE, BUT TOO DENSE    what is left is a crown; or the solve left nothing, but the pictures show it dark by itself from as many places as clear.
  BY SOMETHING BUILT: a roof's rim that the lidar's rule leaves as plant is GONE by all of this, and rightly, but it is no tree: how much of what is gone stands within 7 ft of something built is told under THE SUM. Take it off before asking after felled trees.
  WHY 5 FT: on three made-up woods the middle of a felled crown lay 5.7 to 8.8 ft deep, that of every edge, smeared or slid by 3 or 5 ft, 4.9 at the most. So A SMALL THING THAT IS GONE FROM BESIDE ONE THAT STANDS (under about 10 ft across), and one limb, are called an edge. AND A WOOD SLID BY 6.6 FT is called gone in part (a fifth of its phantom light, 0 to 52%): READ `slide` FIRST.
  THE LIVE RULE'S WORD on each cell is its own bits read as fuse.js reads them, and where it did not call the air open, why not, by the rule's own conditions as far as the files tell: lower than it asks (6.6 ft), higher than the record asks, a column the lidar's rule calls no tree, a roof's; else what the walks' photos (--photos) saw there: no photo looks
  through it; clear from none; clear from one place, where two are wanted; or clear from two places and more, and still not the hole the rule wants: 6 in clean all round every quarter metre of a cube 2 ft square and 3.3 ft high, PLUS what a camera may be off by (4 in, what the solve says that moment of the walk is off, a third of a degree), in both metre layers a cell touches.
    HIGHER THAN THE RECORD ASKS: lidar-built.mjs keeps a crown's top in one byte of decimetres, 25.4 m at most, and until 2026-12-24 sky_open.py asked nothing more than a metre over it: of a tree taller than about 88 ft what is over that was never asked (docs 6.53; mended there). A record with anything open up there was made since, and is asked to the top of its layer, 138 ft.
    (The second reader held these bits against fuse.js's own skyFromPlants on two made-up maps written by tune-score.mjs, 480,000 cells: the same in every one, roofs and all.)

SLIDE. All the plant slid level by half metres up to 6.6 ft each way, and up and down by metres as far as 6.6, which is the cameras slid the other way (exact: no cell is drawn anew). THE MEASURE: the squared miss of the light over spots of 3 degrees from one place, with ONE FACTOR on all the density fitted anew at each step. Why not the plain miss: a slide onto thinner
  plant would win by being lighter. Why not how well the two go together: that forgives a wood half as dense as easily as one laid askew, and bends with the density. No cell is taken as denser than .3 here: with one cube in twelve called solid a slide of 1.6 ft could not be told from none in two woods of two; so held it was, in both.
  THE HEIGHT IS LEFT FREE where the level slide is asked. The lidar is 8 to 9 years old, and trees grew. To one who looks up slantwise a crown that stands higher looks just as one that came nearer; from all round that cancels, from one side it does not. As it was built (height held) this told a level slide where there was none: 1.7 ft in a
    lot of the second reader's whose trees were 12% taller than at the flight, 2.5 and 4.0 where all the pictures were taken from one side of it, both captures agreeing to 2 and 9 degrees. With the height free: 1.2, 1.0 and 1.0, none told; and true slides are told no less often. SO `UP AND DOWN IN IT TOO` IS OFTEN TOLD WHERE TREES GREW (11 of his 18 lots with 5 and 12% of growth, none of 8 without), and means nothing by itself.
  FROM ONE SIDE: how one-sided the looks at the plant are is told (0 from all round, 100 all from one side), and what growth can still feign from there is added to the bounds (one_sided; exact, by arithmetic). Over 50 a told slide says so in its own line.
  HOW SURE: camera tiles and plant tiles drawn again and again, both at once, widened for few of these (tune_gap's bound); and 4 in for the cameras' own place, or the twin's own word where that is more. "Told from none": none lies outside 95% of that.
  CROWN BY CROWN: each hill of the lidar's plant slid by itself, with a factor of its own (nothing at all among them), all the rest left, its height held; asked where it stops 5% of 150 spots from 8 tiles that do not all lie on one side of it (under 92%); .6 m of growth is allowed for in its bounds as above; told at 1 in 100. Then whether neighbours within 40 ft go the same way, against ways drawn by lot.
  ONLY SIZES ARE EVER PRINTED, and how nearly two captures or walks agree. Which way is in the json, which is private.

THE SELF-TEST'S WOODS (tune_gap's: 16 bare trees; the map as a lidar gives it, a metre of cells together, each off by a third, one in ten without a return; 110 pictures from 2 captures, laid 3 to 8 in and half a degree off), the mean of three woods; of the phantom light / of the darkness, %:
    | the map, beside the pictures of | tune_gap's phantom shade, % of patches | phantom light, points | darkness, points | gone | edges, lone cubes | too dense | as asked | not told |
    |---|---|---|---|---|---|---|---|---|
    | the very same wood | 0.0 | 0.6 | 2.0 | 0 / 0 | 3 / 1 | 11 / 23 | 77 / 71 | 10 / 5 |
    | two trees of 16 felled since, an evergreen gone where few pictures ask | 2.8 | 2.9 | 5.4 | 76 / 51 | 1 / 1 | 5 / 18 | 16 / 28 | 2 / 2 |
    | all of it slid 3.3 ft | 0.3 | 1.4 | 4.8 | 0 / 0 | 44 / 28 | 16 / 33 | 36 / 36 | 5 / 4 |
    | slid 4.9 ft | 0.9 | 2.0 | 6.2 | 0 / 0 | 55 / 42 | 14 / 27 | 29 / 29 | 3 / 2 |
    | slid 6.6 ft | 2.2 | 3.1 | 8.7 | 20 / 16 | 42 / 34 | 8 / 20 | 23 / 25 | 6 / 5 |
    | every tree 3.3 ft its own way | 0.7 | 1.8 | 6.2 | 0 / 0 | 55 / 36 | 18 / 35 | 25 / 27 | 2 / 2 |
    | felled, and what stands slid 3.3 ft | 2.6 | 3.4 | 7.7 | 56 / 33 | 19 / 18 | 8 / 25 | 16 / 23 | 2 / 2 |
    | smeared over 11 ft | 0.1 | 2.2 | 6.3 | 0 / 0 | 36 / 20 | 24 / 33 | 37 / 44 | 3 / 2 |
    | twice as dense | 0.2 | 1.4 | 13.4 | 0 / 0 | 29 / 9 | 42 / 73 | 15 / 13 | 14 / 5 |
    | one cube in thirty called solid | 1.7 | 2.5 | 13.3 | 0 / 0 | 48 / 20 | 31 / 52 | 15 / 24 | 5 / 4 |
    | one cube in twelve | 4.4 | 5.5 | 26.8 | 0 / 0 | 67 / 31 | 25 / 54 | 4 / 12 | 3 / 3 |
    | felled, and one cube in twelve solid | 10.0 | 10.1 | 29.8 | 48 / 23 | 36 / 26 | 13 / 40 | 2 / 10 | 2 / 2 |
  Of the light that was called gone in the felled ones 93 to 100% was charged to cells where next to nothing truly stands. In the self-test's own wood with everything wrong at once also an evergreen that is gone (92% of it), a ball of the walks' own plant in open air (all of it); and neither the evergreen that stands nor a wall of solid cells in a standing tree.
  Slides: where there is none (the same wood, smeared, twice as dense, solid cubes, trees felled) none was told, 21 times of 21; of 3.3 ft 2.9 to 3.5 were found, of 4.9 ft 4.6 to 5.1, of 6.6 ft 6.2 to 6.7; of 1.6 ft, solid cubes and all, 1.7 to 2.2, told three times of three. Crowns slid each its own way: two of three found in the self-test, each to within 18 in, no other told, and nothing of the whole; with all sixteen slid so the whole was told in one wood of three (what is in view leaned one way).

READ AGAIN BY A SECOND READER ON LOTS OF HIS OWN (2026-12-24; nothing of the woods above, nor of their pictures: 210 ft square, on a slope, 18 trees grown by forking, their truth in cubes of 5 in; a house, whose rim the lidar leaves as plant; a laser of 3 pulses a square metre over the lot AS IT WAS, laid by k of N in metre cubes, 3 by 3 pooled where few came; pictures by rays
  through the lot AS IT IS: 5% taller and with other twigs, two trees and an evergreen gone, one come, one leaned a metre; some 220 pictures of two captures, 3 to 8 in and half a degree off). Three lots of each kind; of the phantom light, %:
    | the lot | phantom shade, % of patches | called gone | truly charged to: the felled / the house's rim / other empty air | of the felled's, called gone | stands, and is called gone |
    |---|---|---|---|---|---|
    | as said | 5.2 | 66 | 65 / 7 / 1 | 93 | 3 |
    | the light read too bright beside sky (thin twigs lost) / too dark | 5.5 / 4.9 | 63 / 70 | 59 / 7 / 1; 71 / 8 / 1 | 93 / 93 | 5 / 2 |
    | each capture 8 in off and turned by 1.2 degrees | 5.3 | 66 | 64 / 7 / 1 | 93 | 3 |
    | the lidar slid by 2.8 ft too | 5.5 | 67 | 60 / 9 / 4 | 95 | 4 |
    | 2.2 pulses / trees 60 to 90 ft / twigs half as many | 5.0 / 4.5 / 4.2 | 65 / 68 / 64 | 60 / 9 / 1; 70 / 7 / 1; 61 / 8 / 1 | 93 / 90 / 92 | 2 / 1 / 3 |
    | five walks' photos in place of the captures | 6.5 | 74 | 71 / 7 / 1 | 96 | 1 |
    | one cube in twelve called solid | 13.3 | 55 | 55 / 5 / 3 | 92 | 4 |
    | NOTHING GONE: the same trees / 12% taller / one cube in twelve solid | 0.4 / 0.5 / 5.0 | 9 / 5 / 4 (the house's rim, but for 1 to 2) | 0 / 14, 16, 8 / 3 to 8 | | 1 / 1 / 2 |
    | all pictures from one side, as said / nothing gone and 12% taller | 0.8 / 0.4 | 12 / 11 | 12 / 0 / 2; 0 / 0 / 5 | 73 | 2 / 11 (one lot, 33: solid cubes in a thin crown) |
  The truth lay in the bounds told in 27 lots of the 27 with something gone and looked at from all round. SO A LAPSE OF YEARS, THE LASER'S METRE CUBES AND THE CAMERAS' PLACING MAKE NEXT TO NO PHANTOM SHADE BY THEMSELVES (under 1% of the patches); solid cubes make 3 to 6, two trees of 18 gone 4 to 10.
  Slides on them: of 30 lots with none, eight of them seen from one side, one was told (1.2 ft, seen from one side); of eight slid by 2.8 ft all, as 2.4 to 3.5. Where there was none the best slide came out at .1 to 1.3 ft, its bounds reaching 1.2 to 3.4: A SLIDE UNDER 2 FT IS NOT SURE TO BE TOLD ON A LOT WHOSE TREES HAVE CHANGED. Crowns told where none had moved: 2 of 110 seen from all round.
  Its size: 4.7 million lines of 900 pictures, a grid of 600 x 560 x 40: `who` 102 s and 6.9 GB, `slide` (the lidar alone, the map, and crown by crown) 186 s, on 4 cores that others used too.

WHAT EACH CAUSE LOOKS LIKE
  - trees felled since the flight: `who` GONE, clear from most tiles, 10 ft and more across, dark from none; `slide` tells nothing of the whole; the crowns best "with nothing of it there at all".
  - all of it out of place: EDGE things, most of them seen DARK from a place or two as well (what stands beside them is where the map has air); `slide` tells one size, the captures and the walks agree in direction, neighbours and far crowns go the same way.
  - trees that leaned, grew or were read wrong one by one: EDGE too; `slide` tells single crowns, neighbours no more alike than chance.
  - a smear (a metre's cubes, nine columns pooled): EDGE things seen clear and dark from nowhere, and much "as asked" and "too dense"; no slide told.
    (Of the six largest edges of each made-up wood 26 of 35 were seen dark from somewhere too where the wood was slid, 8 of 18 where each tree was, 1 of 18 where it was smeared. ON WHICH SIDE what stands is told nothing: on one side for 15 to 97% of their light in all three.)
  - cubes called solid: the line of its own under THE SUM; EDGE and TOO DENSE, the pictures leaving 1 to 20% of what they stop; no slide.
  - all of it too dense: TOO DENSE and little else; `slide`'s factor under 1 where it is.
  - evergreens gone, or a broadleaf taken for one: the lines by what it is, GONE or TOO DENSE.
WHAT IT CANNOT SAY
  - what stands so that no picture asks: under 25 degrees, past the pictures' reach ("not told"), in leaf;
  - WHETHER WHAT IS GONE WAS FELLED OR NEVER THERE, nor when;
  - an edge's cause by itself: smear, slide and lean leave the same rims, and a small tree gone from beside another does too. `slide` tells the slide; what is left is the smear and the single trees;
  - what is missing from the map: where it is the lighter only one number is told (tune_thin.py --add asks where);
  - a slide of the whole as a fault of the lidar or of the cameras: the walks were laid on the lidar, the captures on the walks. If the captures and every walk agree, all of them stand off the lidar's trees alike, and either may be the one that is out. Nor a slide upward from trees that grew;
  - anything finer than the bounds: a dozen tiles of plant carry a lot, and one felled tree can be half of all of it.
The files are PRIVATE (the json has places and ways in it). The log holds counts, shares, feet, degrees and seconds only.
"""
import base64
import gzip
import json
import math
import os
import sys
import time
import zlib

# (before numpy: one thread for its sums, as tune_thin.py)
os.environ["OPENBLAS_NUM_THREADS"] = "1"
os.environ.setdefault("NUMBA_NUM_THREADS", str(min(4, os.cpu_count() or 1)))
import numpy as np  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import tune_gap as TG  # noqa: E402
import tune_thin as TT  # noqa: E402

FT, pc, OURS, WALKS = TG.FT, TG.pc, TG.OURS, TG.WALKS
KNOBS = dict(
    # ---- who
    around=1,                   # blocks each way that are the picture round a line (1: three by three, 3 degrees): it is clear when they show over `clear` sky (tune_gap's .95) between them
    rounds=60,                  # of the solve (tune_thin's own is 25; 6 already name everything right in the self-test)
    begin=.3, most=16., cap=4.6,  # the solve begins with no cell denser than this a metre (bare crowns measure .04 to .23), and may make it so many times as dense, to what stops all
    left=.25, bare=.06,         # NOTHING IS LEFT of a cell when the solve leaves under this share of its density and what that stops is under so much a metre (a bare crown stops .1 to .3)
    open=.6,                    # nor when it was seen from 3 tiles and more and this share of them saw clear sky through it, whatever the solve (which holds a cell to its neighbours) left it
    dense=.8,                   # it is there but TOO DENSE when under this share is left
    rests=.4,                   # nor is a thing WHOLE, gone, when the pictures, asked of it as a whole (`held`), leave it more than this share of its density: a thin crown, read as clear sky from everywhere, still stands
    lone=20.,                   # m3 (a ball 11 ft across). A clump over half of whose wrong light is in cubes called solid is a few such cubes in a crown's thin outskirts, and not a thing that is gone, when it is smaller than this; or when three tenths and more of it is no such cube, and of the density of that the solve leaves more than `rests` (made-up woods: .45 to .74 there, .10 to .41 in crowns that were felled)
    deep=1.55, core=.5,         # a thing is WHOLE when this share of its light lies so many metres and more from anything the pictures leave standing
    across=8.0,                 # m: a clump wider than this is cut where its light is least (hill by hill)
    rows=20,                    # things told by a line of their own
    stake=.05,                  # a line says something of a thing when the thing stops so much of its light
    dim=.8,                     # a line is DARK by the thing itself when the picture round it shows under this much of the light that all the rest of the map lets along it (over .6 of it, or it says nothing); a place could have seen it CLEAR where the rest lets over `clear`
    # ---- slide
    reach=2.0, rise=2.0, lift=1.0,  # m tried level, by half a metre, and up or down, by `lift`
    lines=400000,               # lines heard at most (drawn by lot from the rest)
    off=.10,                    # m that the cameras' own place may be off by whatever the draws say (tune_tie's own word on the twin instead, where it is larger)
    grew=.6, swell=.5, near=.27,    # what trees that grew since the flight may feign, looked at from one side (`one_sided`): m that a crown's middle may stand higher than the map has it, m that its edge may stand out all round, and how wide a crown is beside how far off
    spots=150, tiles=8, oneway=.92, # a crown is asked where its slide when it stops 5% or more of so many spots of 3 degrees, from so many tiles of 3 m, and is looked at from more sides than one (one_sided's share under this)
    jobs=4)
WHOLE, EDGE, DENSE, RIGHT, UNSEEN = range(5)
CLASS = ("whole things gone, or never there", "next to nothing left of it within 5 ft of what stands (edges, lone cubes)", "there, but too dense", "as dense as the pictures ask", "seen from too few places to say")
SHORT = ("gone", "edges", "too dense", "as asked", "not told"); SOLID = 4.5
WORD = {WHOLE: "GONE, OR NEVER THERE", EDGE: "THE EDGE OF WHAT STANDS", DENSE: "THERE, BUT TOO DENSE"}
KIND = ("the lidar's broadleaf", "evergreen by the map's rule", "solid (99% stopped a metre)", "the lidar's, by its rule no tree", "the walks' own")
POWERS = np.array([.35, .5, .7, 1., 1.4, 2., 2.8])             # the one factor on all the plant, fitted anew at every step of a slide
OWN = np.array([0., .5, .7, 1., 1.4, 2.])                      # and on one crown (0: it is not there at all)
CHANCE = .01                                                   # a crown is told to want a slide when so few as this would where none does
RECORD_TOP = 25.4                                              # m: lidar-built.mjs keeps a crown's top as decimetres in one byte, 254 at most; until 2026-12-24 sky_open.py asked nothing higher than a metre over it (its crown_tops since)
_K = {}


def kernels():
    if _K:
        return _K
    from numba import njit, prange

    @njit(parallel=True, cache=False)
    def taus(C, fr, D, mu, x0, n1, de, dn, z0, dz, h, w, nz, start, out):
        """What the plant stops along each line (the steps of tune_gap's `walk`), for a camera that may have been slid past the grid's edge"""
        for a in prange(len(D)):
            c = fr[a]; vx, vy, vz = D[a, 0] / de, -D[a, 1] / dn, D[a, 2] / dz; px, py, pz = (C[c, 0] - x0) / de + vx * start, (n1 - C[c, 1]) / dn + vy * start, (C[c, 2] - z0) / dz + vz * start; i, j, k = int(math.floor(px)), int(math.floor(py)), int(math.floor(pz)); sx, sy = 1 if vx > 0 else -1, 1 if vy > 0 else -1; t = s = 0.
            nx = (i + 1 - px) / vx if vx > 0 else (i - px) / vx if vx < 0 else np.inf; ny = (j + 1 - py) / vy if vy > 0 else (j - py) / vy if vy < 0 else np.inf; nk = (k + 1 - pz) / vz
            while k < nz and not ((i < 0 and sx < 0) or (i >= w and sx > 0) or (j < 0 and sy < 0) or (j >= h and sy > 0)):
                e = min(nx, ny, nk)
                if k >= 0 and 0 <= i < w and 0 <= j < h:
                    s += mu[(j * w + i) * nz + k] * (e - t)
                t = e
                if nx <= ny and nx <= nk:
                    i += sx; nx += 1 / abs(vx)
                elif ny <= nk:
                    j += sy; ny += 1 / abs(vy)
                else:
                    k += 1; nk += 1 / vz
            out[a] = s

    @njit(parallel=True, cache=False)
    def lights(tau, fix, u, at, n, q):
        """The spots' light were the plant q times as dense -> (len(q), n)"""
        o = np.zeros((len(q), n))
        for b in prange(len(q)):
            for a in range(len(tau)):
                o[b, at[a]] += u[a] * math.exp(-q[b] * tau[a] - fix[a])
        return o

    @njit(cache=False)
    def own(p0, i0, v0, p1, i1, v1, tot, fix, u, at, q, slot, out):
        """What one crown at a time, slid (1) from where it stands (0) and made q times as dense, changes the spots' light by, all the others left. slot (crowns, spots): the row of `out`, or -1"""
        n = slot.shape[0]; t0, t1, has = np.zeros(n), np.zeros(n), np.zeros(256, np.int64)
        for a in range(len(tot)):
            m = 0
            for ptr, idx, val, t in ((p0, i0, v0, t0), (p1, i1, v1, t1)):
                for i in range(ptr[a], ptr[a + 1]):
                    b = idx[i]
                    if t0[b] == 0 and t1[b] == 0 and m < 256:
                        has[m] = b; m += 1
                    t[b] += val[i]
            whole = math.exp(-tot[a] - fix[a])
            for j in range(m):
                b = has[j]; p = slot[b, at[a]]
                if p >= 0:
                    rest = tot[a] - t0[b] + fix[a]
                    for c in range(len(q)):
                        out[p, c] += u[a] * (math.exp(-rest - q[c] * t1[b]) - whole)
            for ptr, idx, t in ((p0, i0, t0), (p1, i1, t1)):
                for i in range(ptr[a], ptr[a + 1]):
                    t[idx[i]] = 0
    _K.update(taus=taus, lights=lights, own=own); return _K


# ---------------------------------------------------------------- read, and told along the lines

def ready(frames, grid, evidence, light, twin_map, K, say, anyway=False):
    import numba

    import tune_evidence as TE
    K = {**TG.KNOBS, **TT.KNOBS, "common": 0, **KNOBS, **(K or {})}; numba.set_num_threads(max(1, min(int(K["jobs"]), numba.config.NUMBA_NUM_THREADS))); G = TE.read_grid(grid); L = TG.placed(TG.read_looks(frames, twin_map, K, say, anyway), K); zone, fold = TG.tiles_of(G, L, evidence, say, anyway); m = TG.read_light(light, G)
    v = os.path.join(evidence or "-", "ev-verdict.u8"); stood = np.fromfile(v, np.uint8) == 2 if os.path.exists(v) else None; assert stood is None or len(stood) == G["h"] * G["w"] * G["nz"], "the evidence is not the size of the grid"
    if L["twin"] and twin_map:
        K["off"] = max(K["off"], float((json.load(open(twin_map)).get("sd") or {}).get("shift_m") or 0))
    return K, G, L, zone, fold, m, stood


def rounded(L, K):
    """The sky each block's surroundings show (`around` blocks each way, those that could be asked; 255 where under two thirds of them could) as tune_gap keeps a block's own: put in the place of sky_of's pixels, which decide nothing"""
    from scipy import ndimage
    n = 2 * int(K["around"]) + 1; out = np.full(len(L["lit"]), 255, np.uint8)
    for o, h, w in zip(L["off"], L["h"].astype(int), L["w"].astype(int)):
        a = (L["ask"][o:o + h * w] == 0).reshape(h, w).astype(float); s = ndimage.uniform_filter(a, n, mode="constant"); y = ndimage.uniform_filter(a * L["lit"][o:o + h * w].reshape(h, w), n, mode="constant"); k = s >= 2 / 3 - 1e-9; out[o:o + h * w] = np.where(k, np.round(y / np.maximum(s, 1e-9)), 255).ravel()
    return dict(L, px=out)


def ways(R, k):
    el, az = np.radians(R["el"][k]), np.radians(R["az"][k]); return np.ascontiguousarray(np.stack([np.cos(el) * np.sin(az), np.cos(el) * np.cos(az), np.sin(el)], 1))


def along(C, fr, D, of, val, G, K):
    """The things (of: cell -> number, -1 none) each line runs through and val x metres in each -> ptr, idx, val (a thing met twice is there twice)"""
    Q = TT.kernels()["segs"]; g = TT.grid_of(G); C = np.ascontiguousarray(C); of, val = of.astype(np.int32), val.astype(np.float32); p = np.zeros(len(D) + 1, np.int64); Q(C, fr, D, of, val, *g, K["start"], p, np.zeros(1, np.int32), np.zeros(1, np.float32), False); p = np.cumsum(p)
    i, v = np.zeros(max(1, p[-1]), np.int32), np.zeros(max(1, p[-1]), np.float32); Q(C, fr, D, of, val, *g, K["start"], p, i, v, True); return p, i[:p[-1]], v[:p[-1]]


def hills(a, sd, least):
    """Each square of a (h, w) goes uphill on it, smoothed by sd squares, to a top of its own -> its hill's number (-1: under `least`). So crowns that touch are told apart"""
    from scipy import ndimage
    h, w = a.shape; s = ndimage.gaussian_filter(a.astype(float), sd, mode="constant") + 1e-9 * np.arange(h * w).reshape(h, w) / (h * w); p = np.pad(s, 2, constant_values=-1.); most, to = np.full((h, w), -2.), np.zeros((h, w), np.int64); r, q = np.mgrid[0:h, 0:w]
    for y in range(-2, 3):
        for x in range(-2, 3):
            v = p[2 + y:2 + y + h, 2 + x:2 + x + w]; k = v > most; most = np.where(k, v, most); to = np.where(k, (r + y) * w + q + x, to)
    to = to.ravel()
    while (to[to] != to).any():
        to = to[to]
    o, k = np.full(h * w, -1), a.ravel() > least; o[k] = np.unique(to[k], return_inverse=True)[1].ravel(); return o.reshape(h, w)


# ---------------------------------------------------------------- who

def charged(L, G, R, P, k, m, K, i=0):
    """THE LIGHT THE MAP STOPS WRONGLY, CHARGED TO ITS CELLS, in points of light over all the patches (each counts alike, as in tune_gap's means).
      phantom: along a line round which the picture is clear, the light of that line the map stops beyond what the picture round it lacks;
      dark: in a patch the map shows darker than the picture, by how much, shared among its lines by what the map stops of each;
    and a line's to the cells on it by what each stops. m: (mu, kind) -> dict(cells, of, ptr, idx, val, line: the plant's own share of each line's, by line (phantom, dark), phantom, dark, stop: by cell). i: which map of the trace it is"""
    mu, kind = m; cells = np.flatnonzero(np.isin(kind, (OURS, WALKS)) & (mu > 0)); of = np.full(len(mu), -1, np.int32); of[cells] = np.arange(len(cells)); ptr, idx, val = along(L["C"], R["fr"][k], ways(R, k), of, mu, G, K); row = np.repeat(np.arange(len(k)), np.diff(ptr)); tau = np.bincount(row, val, len(k)); part = R["tau"][k, i, 2]
    T = np.exp(-tau - part); at = P["line"][k]; u = R["v"][k] / P["weight"][at] / len(P["pic"]); near = R["px"][k]; clear = (near <= 1) & (near >= K["clear"]); ph = u * clear * np.maximum(0, near - T); light = np.bincount(at, u * T, len(P["pic"])) * len(P["pic"]); stop = np.bincount(at, u * (1 - T), len(P["pic"])); dk = np.maximum(0, P["pic"] - light)[at] / len(P["pic"]) * u * (1 - T) / np.maximum(stop[at], 1e-12); each = 1 / np.maximum(tau + part, 1e-9)
    by = lambda x: np.bincount(idx, val * (x * each)[row], len(cells)); return dict(cells=cells, of=of, ptr=ptr, idx=idx, val=val, row=row, tau=tau, T=T, line=(ph * tau * each, dk * tau * each), phantom=by(ph), dark=by(dk), stop=by(u * (1 - T)), clear=clear, near=near, lighter=float(np.maximum(0, light - P["pic"]).mean()), light=light, each=each, all=(float(ph.sum()), float(dk.sum())))  # noqa: E731


def solved(L, G, R, use, m, K):
    """How much of each cell's density the pictures leave it (tune_thin.py's solve, no number a lot, on these very pictures; the answer is told and never made into a map) -> f: that share; g: the same beside the density the solve began from.
    IT BEGINS WITH NO CELL DENSER THAN `begin`. A third of the lidar's shade is in cubes called solid (docs/TWIN-TUNING.md 6.48), most of them in crowns that stand bare: begun from those, the solve takes the true twigs about such a cube down to nothing to make up for it, and half the phantom light of a wood where nothing is gone was called gone (one cube in thirty made solid)"""
    low = np.minimum(m[0], np.float32(K["begin"])); B = TT.blocks(low, m[1], G, K); S = TT.lines(L, G, low, B, R, K); X = TT.solve(S, B, use[S["k"]].astype(float), K); g = X["f"][B["inv"]]; return g * low[B["cells"]] / m[0][B["cells"]], g, B["cells"]


def classed(G, m, cells, f, g, tiles, clear, weigh, K):
    """-> of each cell: its class; how deep in clear air it lies (m from what stands); which way what stands is (n, 2); of each thing: its cells' number (thing, -1 none), and each thing's class"""
    from scipy import ndimage
    h, w, nz = G["h"], G["w"], G["nz"]; mu = m[0][cells]; seen = tiles >= K["places"]; none = seen & ((g < K["left"]) & (f * mu < K["bare"]) | (g < K["dense"]) & (clear >= 3) & (clear >= K["open"] * tiles)); box = lambda k, x=1.: (lambda a: (a.__setitem__(cells[k], x if np.isscalar(x) else x[k]), a)[1].reshape(h, w, nz))(np.zeros(h * w * nz, np.float32))  # noqa: E731
    # WHAT STANDS: cells the pictures leave 4 parts in 10 or more, with as much standing as gone about them (a speck the solve could not empty inside a felled crown is no tree)
    up = f * mu > .02; st = seen & ~none & (g >= .4) & up; size = (5, 5, max(1, round(2.5 / G["dz"]))); a, b = (ndimage.uniform_filter(box(q, mu), size, mode="constant") for q in (st, none)); stand = (box(st) > 0) & (a >= b); near, at = ndimage.distance_transform_edt(~stand, sampling=(.5, .5, G["dz"]), return_indices=True) if stand.any() else (np.full((h, w, nz), 99.), np.zeros((3, h, w, nz), int))
    r, q, l = cells // nz // w, cells // nz % w, cells % nz; depth = near[r, q, l]; to = np.stack([at[1][r, q, l] - q, r - at[0][r, q, l]], 1).astype(float); to /= np.maximum(np.linalg.norm(to, axis=1, keepdims=True), 1e-9)
    cls = np.where(~seen, UNSEEN, np.where(none, EDGE, np.where(f < K["dense"], DENSE, RIGHT))); thing = np.full(len(cells), -1); n = 0; of = []
    # A GONE THING: cells with nothing left that touch, and what is half left right beside them (the solve holds a cell to its neighbours, so a felled crown has a rim)
    core = box(none) > 0; body = core | (ndimage.binary_dilation(core, np.ones((3, 3, 3))) & (box(seen & (g < .6)) > 0) & ~stand); lab, k = ndimage.label(body, np.ones((3, 3, 3))); mine = lab[r, q, l]
    span = np.zeros(k + 1)
    for i, s in enumerate(ndimage.find_objects(lab)):
        span[i + 1] = .5 * max(s[0].stop - s[0].start, s[1].stop - s[1].start)
    hill = lambda k, sd: hills(np.bincount(cells[k] // nz, weigh[k] + 1e-9, h * w).reshape(h, w), sd, 0)[r, q]  # noqa: E731
    cut = (mine > 0) & (span[mine] > K["across"]); code = np.where(mine > 0, mine * 100000 + np.where(cut, hill(mine > 0, 1.5) + 1, 0), 0); u, inv = np.unique(code, return_inverse=True); inv = inv.ravel(); even = weigh * np.minimum(1, K["begin"] / mu); x = np.bincount(inv, even); deep = np.bincount(inv, even * (depth >= K["deep"]))
    for i in range(len(u)):
        if u[i] > 0:
            of.append(WHOLE if deep[i] >= K["core"] * max(x[i], 1e-12) else EDGE)
    k = u > 0; new = np.where(k, np.cumsum(k) - 1, -1); thing = new[inv]; n = int(k.sum()); cls = np.where(thing >= 0, np.array(of + [0])[thing], cls)
    # A THING TOO DENSE: hill by hill of the light it is charged with
    d = (cls == DENSE) & (thing < 0)
    if d.any():
        z = hill(d, 2.5)[d]; thing[d] = n + z; of += [DENSE] * (int(z.max()) + 1)
    return cls, depth, to, thing, np.array(of, int), stand


def columns(grid):
    """The lidar model's own kinds and tops (grid-model.bin, lidar-model.js's format), column by column on the grid's half metres -> kind, top (h, w), or None where it is not there"""
    p = os.path.join(grid or "-", "grid-model.bin")
    if not os.path.exists(p):
        return None
    b = open(p, "rb").read(); b = gzip.decompress(b) if b[:2] == b"\x1f\x8b" else b; n = int.from_bytes(b[4:8], "little"); assert b[:4] == b"LMDL", "grid-model.bin is no lidar model"; j = json.loads(b[8:8 + n]); at = 8 + (n + 3) // 4 * 4; T = dict(Float32Array="<f4", Uint8Array="u1"); g = j["grid"]
    a = {t["name"]: np.frombuffer(b, T[t["type"]], t["length"], at + t["offset"]).reshape(g["h"], g["w"]) for t in j["arrays"] if t["name"] in ("kind", "top")}; return tuple(np.repeat(np.repeat(a[x], 2, 0), 2, 1) for x in ("kind", "top")) if len(a) == 2 else None


ASKED = ("open in both its metre layers: taken away", "open in one of its two metre layers alone", "lower than 6.6 ft: not asked", "higher than the record asks: NEVER ASKED", "over a roof or low structure: never shaved", "where the lidar's rule names no tree: not asked",
         "no photo looks through it", "in photos, clear from none", "clear from one place alone, and the rule wants two", "clear from two places and more, but not the clean hole the rule wants", "asked, and not called open")


def live(grid, plants, G, cells, cols, photo=None):
    """WHAT THE LIVE RULE (sky_open.py `layer`, then fuse.js 4b) SAYS OF EACH CELL -> the number of its word in ASKED. photo: (from how many places of the walks' photos a line crosses it, and from how many a clear one)"""
    p = plants if not os.path.isdir(plants) else os.path.join(plants, "plants-map.json"); j = json.load(open(p)); s = j.get("skyOpen")
    if not s:
        return None
    nz, w = G["nz"], G["w"]; f, l = cells // nz, cells % nz; r, q = f // w, f % w; o, a = j.get("origin"), json.load(open(os.path.join(grid, "grid.json"))).get("origin"); by = (s["layers"] + 7) // 8; bits = np.unpackbits(np.frombuffer(zlib.decompress(base64.b64decode(s["open"])), np.uint8)[:s["h"] * s["w"] * by].reshape(-1, by), axis=1, bitorder="little")
    e, n = G["east"][q], G["north"][r]
    if o and a and len(o) == 2:                                   # (the plants' own point, where it is not the grid's: fuse.js fromLocal's sphere)
        e, n = e + math.radians(a[0] - o[0]) * 6378137 * math.cos(math.radians(o[1])), n + math.radians(a[1] - o[1]) * 6378137
    c, d = np.floor(e / s["cellM"]).astype(int) - s["i0"], np.floor(n / s["cellM"]).astype(int) - s["j0"]; g = np.where(np.isfinite(G["ground"]), G["ground"], np.nanmedian(G["ground"])).ravel()[f]; lo = G["z0"] + (l + .1) * G["dz"] - g; hi = lo + .8 * G["dz"]; a_, b_ = np.floor((lo - s["fromM"]) / s["layerM"] + 1e-6).astype(int), np.ceil((hi - s["fromM"]) / s["layerM"] - 1e-6).astype(int) - 1; ins = (c >= 0) & (d >= 0) & (c < s["w"]) & (d < s["h"])
    sq = np.where(ins, d * s["w"] + c, 0); at = lambda x: ins & (x >= 0) & (x < s["layers"]) & (bits[sq, np.clip(x, 0, s["layers"] - 1)] > 0); one, two = at(a_), at(b_); out = np.full(len(cells), 10); out = np.where(one & two, 0, np.where(one | two, 1, out)); no = out == 10; low = no & (a_ < 0); tops = s["fromM"] + s["layerM"] * np.arange(s["layers"]); over = s["fromM"] + b_ * s["layerM"]; high = no & ~low & (over >= (tops[-1] + s["layerM"] if bits[:, :s["layers"]][:, tops >= RECORD_TOP + 1].any() else RECORD_TOP + 1)); out[low] = 2; out[high] = 3; no = out == 10  # noqa: E731
    if cols is not None:
        from scipy import ndimage
        k = cols[0][r, q]; tree = ndimage.maximum_filter(np.isin(cols[0], (2, 3)), 5)[r, q]; hard = np.isin(k, (1, 4)); out[(no | (out == 0)) & hard] = 4; out[no & ~hard & ~tree] = 5; no = out == 10
    if photo is not None:
        x, y = photo; out[no] = np.where(x == 0, 6, np.where(y == 0, 7, np.where(y == 1, 8, 9)))[no]
    return out


def looked(L, G, R, k, of, mu, total, n, K, group):
    """FROM HOW MANY PLACES each thing (of: cell -> thing) is seen clear, seen dark by itself (beyond what all the rest of the map stops there), could have been seen clear, and was seen at all -> (n, 4), and which sets see it clear (n, sets)"""
    ptr, idx, val = along(L["C"], R["fr"][k], ways(R, k), of, mu, G, K); row = np.repeat(np.arange(len(k)), np.diff(ptr)); u, inv = np.unique(row.astype(np.int64) * n + idx, return_inverse=True); t = np.bincount(inv.ravel(), val, len(u)) if len(u) else np.zeros(0); a, b = u // n, u % n; stake = 1 - np.exp(-t); near = R["px"][k][a]; ok = (stake >= K["stake"]) & (near <= 1); a, b, stake, near, t = a[ok], b[ok], stake[ok], near[ok], t[ok]
    rest = np.exp(-(total[a] - t)); g_, g = np.unique(group[a], return_inverse=True); s = L["set"][R["fr"][k][a]]; m = len(g_); code = b * m + g.ravel(); W = np.bincount(code, stake, n * m).reshape(n, m); c = np.bincount(code, stake * (near >= K["clear"]), n * m).reshape(n, m); d = np.bincount(code, stake * ((near < K["dim"] * rest) & (rest >= .6)), n * m).reshape(n, m); see = W > 0; cl = see & (c >= .25 * W); dk = see & (d >= .25 * W) & (d > c); free = see & ((np.bincount(code, stake * (rest >= K["clear"]), n * m).reshape(n, m) >= .25 * W) | cl); sets = np.zeros((n, int(L["set"].max()) + 1), bool)
    s_ = np.zeros(m, int); s_[g.ravel()] = s; i, j = np.nonzero(cl); sets[i, s_[j]] = True; return np.stack([cl.sum(1), dk.sum(1), free.sum(1), see.sum(1)], 1), sets


def held(L, G, R, k, of, mu, f, part, n, K):
    """HOW MUCH OF EACH THING THE PICTURES LEAVE IT AS A WHOLE, asked once more by itself: one factor on all of it, everything else as the solve has it. The solve holds each cell to what it was and to its neighbours, and where few lines cross leaves half of a felled crown standing; and a thin crown that stands reads as clear sky from everywhere. This
    tells the two apart. of: cell -> thing; f: cell -> what the solve left of it; part: what built things stop of each line -> (n,), 0 to 1.2"""
    Q = np.arange(0, 1.21, .05); solved_ = mu * f; every = np.where(solved_ > 0, 0, -1); w = ways(R, k); whole = np.zeros(len(k)); p, i, v = along(L["C"], R["fr"][k], w, every, solved_, G, K); np.add.at(whole, np.repeat(np.arange(len(k)), np.diff(p)), v); o = []
    for m in (mu, solved_):
        p, i, v = along(L["C"], R["fr"][k], w, np.where(m > 0, of, -1), m, G, K); o.append((np.repeat(np.arange(len(k)), np.diff(p)).astype(np.int64) * n + i, v))
    u, inv = np.unique(np.concatenate([x[0] for x in o]), return_inverse=True); inv = inv.ravel(); c = len(o[0][0]); t, s = np.bincount(inv[:c], o[0][1], len(u)), np.bincount(inv[c:], o[1][1], len(u)); a, b = u // n, u % n; rest = np.exp(-(whole[a] - s + part[a])); y = np.where(R["px"][k] <= 1, R["px"][k], R["lit"][k])[a]; v = R["v"][k][a]
    e = np.stack([np.bincount(b, v * (rest * np.exp(-q * t) - y) ** 2, n) for q in Q], 1); return Q[np.argmin(e, 1)]


def shares(cls, n, C, P, k, K):
    """What share of the phantom light, and of the darkness, each of n sorts of cell carries, with bounds -> two of dict(at, lo, hi)"""
    out = []; at = P["line"][k][C["row"]]; line = C["row"]; N = len(P["pic"]); code = at * n + cls[C["idx"]]
    for x in C["line"]:
        M = np.bincount(code, C["val"] * (x / np.maximum(C["tau"], 1e-9))[line], N * n).reshape(N, n); out.append(TG.bound(lambda w: (w @ M) / max(1e-12, float((w @ M).sum())), P, K)); out[-1].update(lo=np.clip(out[-1]["lo"], 0, 1), hi=np.clip(out[-1]["hi"], 0, 1))
    return out


def rest_of(L, R, P, k, C, f, K, i=0):
    """The phantom light and the darkness left were each cell so many times as dense"""
    T = np.exp(-np.bincount(C["row"], C["val"] * f[C["idx"]], len(k)) - R["tau"][k, i, 2]); at = P["line"][k]; u = R["v"][k] / P["weight"][at] / len(P["pic"]); return float((u * C["clear"] * np.maximum(0, C["near"] - T)).sum()), float(np.maximum(0, P["pic"] - np.bincount(at, u * T, len(P["pic"])) * len(P["pic"])).mean())


def kinds_of(G, m, one_, cells, cols):
    """What each cell's plant is, by the map's own words -> its number in KIND"""
    f = cells // G["nz"]; leaf = one_["leafs"][f]; o = np.where(leaf == 1, 0, 1); o = np.where(cols[0].ravel()[f] == 2, o, np.where(cols[0].ravel()[f] == 3, 2, 3)) if cols is not None else o; o = np.where(m[0][cells] >= SOLID, 2, o); return np.where(m[1][cells] == WALKS, 4, o)


def names_of(L, on):
    s = np.flatnonzero(on); n = len(np.unique(L["set"])); return ("both captures" if len(s) == 2 else L["names"][s[0]] + " alone" if len(s) else "neither capture") if L["twin"] else f"{len(s)} of {n} walks"


def bounds(b, i=0):
    return f"{pc(b['at'][i], 0)}% ({pc(b['lo'][i], 0)} to {pc(b['hi'][i], 0)})"


def find(L, G, zone, fold, one_, K, name="the map", stood=None, photo=None, grid=None, plants=None, lockbox=False, say=print, t0=None):
    """-> dict of everything told, and what the self-test looks into. photo: the walks' own photos, as read_looks gives them"""
    from scipy import ndimage
    t0 = t0 or time.time(); L = rounded(L, K); _, mu, kind = TG.lay_out([(name, one_)], G); R = TG.trace(L, G, mu, kind, K); R["stood"] = TG.stood_in(L, G, stood, K, R["tall"]) if stood is not None else None; O = dict(v=1, map=name, knobs=dict(K))
    if not TT.together(R, L, G, zone, fold, K, say) and not K["anyway"]:
        return dict(O, ok=False)
    P = TG.patches(R, L, G, zone, fold, K, float(K["size"]), lockbox); k = np.flatnonzero(P["line"] >= 0); N = len(P["pic"]); maps = [(mu[:, i], kind[:, i]) for i in (0, 1)]; m = maps[0]; C, A = (charged(L, G, R, P, k, maps[i], K, i) for i in (0, 1)); ph = [float(TG.shades(P, i, K)[0].mean()) for i in (0, 1)]; bias = [float((P["light"][:, i] - P["pic"]).mean()) for i in (0, 1)]; cols = columns(grid) if grid else None; nz = G["nz"]
    say(f"[{time.time() - t0:4.0f} s] WHOSE THE WRONGLY STOPPED LIGHT IS, {name}: {len(L['C']):,} pictures from {len(np.unique(P['stretch'])):,} tiles of {K['tile'] * FT:.0f} ft, {N:,} patches of {K['size']:g} degrees{'' if lockbox else ', fold 3 left out' if fold.any() else ''}, {len(k):,} lines. tune_gap's PHANTOM SHADE is {pc(ph[0])}% of the patches ({pc(ph[1])} for the lidar alone).")
    say(f"  PHANTOM LIGHT, what the map stops along lines round which the picture is over {pc(K['clear'], 0)}% sky ({pc(np.bincount(P['line'][k], R['v'][k] * C['clear'], N).sum() / P['weight'].sum(), 0)}% of all): {100 * C['all'][0]:.2f} points of light over all the patches (the lidar alone {100 * A['all'][0]:.2f}). DARKNESS, all that it is darker than the pictures, patch by patch: {100 * C['all'][1]:.2f} points ({100 * A['all'][1]:.2f}); where it is lighter it is so by {100 * C['lighter']:.2f}, so as a whole {100 * bias[0]:+.1f} ({100 * bias[1]:+.1f}).")
    if min(C["all"]) <= 0:
        say("  Nothing is stopped wrongly."); return dict(O, ok=False)
    f, g, u = solved(L, G, R, P["line"] >= 0, m, K); cells = C["cells"]; assert np.array_equal(u, cells), "the cells solved for are not the cells charged"; a, b = C["phantom"] / C["all"][0], C["dark"] / C["all"][1]; tile = np.unique(np.floor(L["C"][R["fr"][k], :2] / K["tile"]).astype(np.int64), axis=0, return_inverse=True)[1].ravel(); order = np.argsort(tile, kind="stable"); eye = [TT.kernels()["seen"](C["ptr"], C["idx"], C["val"], x, tile, len(cells))[0] for x in (order, order[C["clear"][order]])]; cls, depth, to, thing, of, stand = classed(G, m, cells, f, g, eye[0], eye[1], a + b, K); total = C["tau"] + R["tau"][k, 0, 2]; n = len(of)
    # A THING THE SOLVE LEAVES NOTHING OF, YET NEVER SEEN CLEAR: seen dark by itself, it stands (what is left of a wall of solid cells was put in a few of them); neither, and nobody can tell
    if n:
        cube = np.full(len(m[0]), -1, np.int32); cube[cells] = thing; seen, sets = looked(L, G, R, k, cube, m[0], total, n, K, tile); gone = np.isin(of, (WHOLE, EDGE)); c_, d_, o_ = seen[:, 0], seen[:, 1], seen[:, 2]; sum_ = lambda x: np.bincount(thing[thing >= 0], x[thing >= 0], n); all_f = np.ones(len(m[0]), np.float32); all_f[cells] = f; rests = held(L, G, R, k, cube, m[0], all_f, R["tau"][k, 0, 2], n, K); soft = m[0][cells] < SOLID; size, twigs, wood = (sum_(x) for x in (np.full(len(cells), .25 * G["dz"]), soft * .25 * G["dz"], soft * m[0][cells])); cubes = (sum_((a + b) * ~soft) > .5 * sum_(a + b)) & ((size < K["lone"]) | (twigs >= .3 * size) & (sum_(soft * m[0][cells] * np.minimum(1, f)) > K["rests"] * wood)); of[(of == WHOLE) & cubes] = EDGE; of[(of == WHOLE) & (rests > K["rests"])] = DENSE; no = gone & np.where(of == WHOLE, (c_ < 3) | (d_ >= c_) | (c_ < .5 * o_), c_ < 1); of[no] = np.where(d_[no] >= np.maximum(1, c_[no]), DENSE, UNSEEN); cls = np.where(thing >= 0, of[thing], cls)
    built = np.isin(kind[:, 0], (TG.BUILT, TG.PART)) | (stood if stood is not None else False); by_wall = ndimage.binary_dilation(built.reshape(-1, nz).any(1).reshape(G["h"], G["w"]), np.ones((9, 9))); wall = by_wall.ravel()[cells // nz]
    left = rest_of(L, R, P, k, C, f, K); sort = kinds_of(G, m, one_, cells, cols)
    s = shares(cls, 5, C, P, k, K); O["sum"] = [{CLASS[i]: [float(x[q][i]) for q in ("at", "lo", "hi")] for i in range(5)} for x in s]; hard = m[0][cells] >= SOLID; O["solid"] = [[float(x[hard & (cls == i)].sum()) for i in range(5)] for x in (a, b)]; O["walled"] = [float(x[wall & (cls == WHOLE)].sum()) for x in (a, b)]
    say("  THE SUM. Of the phantom light / of all the darkness: " + "; ".join(f"{CLASS[i]} {bounds(s[0], i)} / {bounds(s[1], i)}" for i in range(5)) + ".")
    say("    And how much of all of it is, of each of these, in CUBES CALLED SOLID (99% stopped a metre): " + "; ".join(f"{n_} {pc(O['solid'][0][i], 0)}% / {pc(O['solid'][1][i], 0)}%" for i, n_ in enumerate(SHORT)) + f"; in all {pc(sum(O['solid'][0]), 0)}% / {pc(sum(O['solid'][1]), 0)}%. OF WHAT IS GONE, {pc(O['walled'][0], 0)}% / {pc(O['walled'][1], 0)}% of all stands within 7 ft of something built: a roof's rim taken for plant, more likely than a tree.")
    w = C["stop"] / max(1e-12, C["stop"].sum()); y = shares(sort, 5, C, P, k, K); z = shares(sort * 5 + cls, 25, C, P, k, K); O["kinds"] = {}
    say("  WHAT IT IS, by the map's own words (its share of the phantom light / of the darkness / of all the light the plant stops; and of its own wrong light, phantom / dark, how much is which):")
    for i in range(5):
        if w[sort == i].sum() > .002 or max(y[0]["at"][i], y[1]["at"][i]) > .002:
            q = [x["at"][5 * i:5 * i + 5] / max(1e-12, x["at"][i * 5:i * 5 + 5].sum()) for x in z]; O["kinds"][KIND[i]] = dict(phantom=float(y[0]["at"][i]), dark=float(y[1]["at"][i]), stops=float(w[sort == i].sum()), sorts=[x.tolist() for x in q]); say(f"    {KIND[i]}: {bounds(y[0], i)} / {bounds(y[1], i)} / {pc(w[sort == i].sum(), 0)}%; " + ", ".join(f"{n_} {pc(q[0][j], 0)}% / {pc(q[1][j], 0)}%" for j, n_ in enumerate(SHORT)) + ".")
    g = np.where(np.isfinite(G["ground"]), G["ground"], np.nanmedian(G["ground"])).ravel(); up = (G["z0"] + (cells % nz + .5) * G["dz"] - g[cells // nz]) * FT; e = (0, 26, 50, (RECORD_TOP + 1) * FT, 1e9); O["heights"] = [[float(x[(up >= e[i]) & (up < e[i + 1])].sum()) for x in (a, b, w)] for i in range(4)]; say("  BY HEIGHT over the ground, the same three shares: " + "; ".join(f"{n_} {' / '.join(pc(v, 0) + '%' for v in O['heights'][i])}" for i, n_ in enumerate(("under 26 ft", "26 to 50", f"50 to {e[3]:.0f}", f"over {e[3]:.0f} (of which no map's record made before 2026-12-24 was asked)"))) + ".")
    O["left"] = [left[0] / C["all"][0], left[1] / C["all"][1]]; say(f"    WERE EVERY CELL AS DENSE AS THESE PICTURES WANT IT (solved for), {pc(O['left'][0], 0)}% of the phantom light and {pc(O['left'][1], 0)}% of the darkness would still be there: no density of these cells mends that (the cameras, the reading, twigs between the cells).")
    # ---- what became of the lidar's
    ratio = m[0][A["cells"]] / maps[1][0][A["cells"]]; ratio[~np.isin(m[1][A["cells"]], (OURS, WALKS))] = 0; x = A["phantom"] / max(1e-12, A["all"][0]); had = maps[1][0][cells] > 0; own = m[1][cells] == WALKS; O["lidar"] = dict(emptied=float(x[ratio <= 0].sum()), thinned=float(x[(ratio > 0) & (ratio < .9)].sum()), kept=float(x[ratio >= .9].sum())); o = O["lidar"]; O["whose"] = dict(kept=float(a[had & ~own].sum()), moved=float(a[~had & ~own].sum()), walks=float(a[own].sum()))
    say(f"  WHAT THE WALKS HAVE DONE ABOUT THE LIDAR'S: of the lidar alone's phantom light the cells {name} has emptied stopped {pc(o['emptied'], 0)}%, those it has thinned {pc(o['thinned'], 0)}%, those it left as they were {pc(o['kept'], 0)}%. Of {name}'s own {pc(O['whose']['kept'], 0)}% is the lidar's plant where the lidar has it, {pc(O['whose']['moved'], 0)}% the lidar's put where the lidar alone has none (trees slid, cubes filled), {pc(O['whose']['walks'], 0)}% the walks' own plant.")
    # ---- the live rule, and the photos it is made of
    sees = None
    if photo is not None:
        photo = rounded(photo, K); Q = TG.trace(photo, G, mu, kind, K, tall=R["tall"]); Q["stood"] = TG.stood_in(photo, G, stood, K, R["tall"]) if stood is not None else None; kq = np.flatnonzero((Q["ask"] == 0) & ~TG.set_apart(Q)); pl = photo["place"][Q["fr"][kq]]; order = np.argsort(pl, kind="stable"); clear = (Q["px"][kq] <= 1) & (Q["px"][kq] >= K["clear"]); sees = []
        for q in (C, A):
            ptr, idx, val = along(photo["C"], Q["fr"][kq], ways(Q, kq), q["of"], maps[0 if q is C else 1][0], G, K); sees.append([TT.kernels()["seen"](ptr, idx, val, x, pl, len(q["cells"]))[0] for x in (order, order[clear[order]])])
    word = None
    if plants and grid:
        word = [live(grid, plants, G, q["cells"], cols, None if sees is None else sees[i]) for i, q in enumerate((C, A))]
        if word[0] is None:
            say("  The plants say nothing of open sky: the live rule has not been asked of this map."); word = None
        else:
            O["rule"] = [{ASKED[j]: float(x[u == j].sum()) for j in range(len(ASKED))} for x, u in ((a, word[0]), (x, word[1]))]; say("  WHAT THE LIVE RULE (sky_open.py, fuse.js) SAYS OF THE CELLS THAT STOP THE PHANTOM LIGHT, the lidar alone's / what is left in " + name + ": " + "; ".join(f"{ASKED[j]} {pc(O['rule'][1][ASKED[j]], 0)}% / {pc(O['rule'][0][ASKED[j]], 0)}%" for j in range(len(ASKED)) if max(O["rule"][0][ASKED[j]], O["rule"][1][ASKED[j]]) > .0005) + ".")
    # ---- the things
    pa, da = (np.bincount(thing[thing >= 0], x[thing >= 0], n) for x in (a, b)); worth = np.where(of != UNSEEN, pa + da, 0); top = np.argsort(-worth, kind="stable")[:min(int(K["rows"]), int((worth > 1e-9).sum()))]; rank = np.full(n, -1); rank[top] = np.arange(len(top)); mine = np.where(thing >= 0, rank[thing], -1); cube = np.full(len(m[0]), -1, np.int32); cube[cells] = mine; seen, sets = (x[top] for x in (seen, sets)) if n else (np.zeros((0, 3), int), None)
    pics = looked(photo, G, Q, kq, cube, m[0], Q["tau"][kq, 0].sum(1).astype(float), len(top), K, photo["place"][Q["fr"][kq]]) if photo is not None else None
    g = g.reshape(G["h"], G["w"]); O["things"] = []; r, q, l = cells // nz // G["w"], cells // nz % G["w"], cells % nz
    for i, t in enumerate(top):
        c = thing == t; x = (a + b)[c]; x = x / x.sum(); up = (G["z0"] + G["dz"] * l[c] - g[r[c], q[c]]) * FT; e, nn = G["east"][q[c]], G["north"][r[c]]; wide = 2 * FT * math.sqrt(len(np.unique(cells[c] // nz)) * .25 / math.pi); d = dict(says=int(of[t]), phantom=float(pa[t]), dark=float(da[t]), wide=wide, low=float(up.min()), top=float(up.max() + G["dz"] * FT), at=[float(x @ e), float(x @ nn)], kinds=[float(x[sort[c] == j].sum()) for j in range(5)], deep=float(x[depth[c] >= K["deep"]].sum()), held=float(rests[t]), left=float((C["stop"][c] * f[c]).sum() / max(1e-12, C["stop"][c].sum())), side=float(np.linalg.norm((x[:, None] * to[c]).sum(0))),
                                                                                     built=bool(by_wall[r[c], q[c]].mean() > .25), seen=seen[i].tolist(), sets=[int(s_) for s_ in np.flatnonzero(sets[i])], cells=int(c.sum()), off=float(np.median(depth[c])), **({} if pics is None else dict(photos=pics[0][i].tolist())), **({} if word is None else dict(rule=[float(x[word[0][c] == j].sum()) for j in range(len(ASKED))]))); O["things"].append(d)
    got = float(pa[top].sum()), float(da[top].sum()); say(f"  THE THINGS that carry most of it, {len(top)} of {n:,}, {pc(got[0], 0)}% of the phantom light and {pc(got[1], 0)}% of the darkness between them (clumps of cells with nothing left; what is only too dense, hill by hill). Clear: from how many tiles of {K['tile'] * FT:.0f} ft the sky shows through it, of those where nothing else of the map stands in the way; dark: where the picture is darker by a fifth than the rest of the map makes it:")
    for i, d in enumerate(O["things"]):
        w_ = sorted(((v, KIND[j]) for j, v in enumerate(d["kinds"]) if v >= .15), reverse=True); s_ = f"{pc(d['deep'], 0)}% of it over {K['deep'] * FT:.0f} ft deep in clear air" if d["says"] == WHOLE else f"{'on one side of' if d['side'] > .6 else 'between or all round'} what stands, {d['off'] * FT:.0f} ft off it in the middle" if d["says"] == EDGE else "the pictures show it there" if d["seen"][1] else "some of it is left"
        s_ += f"; as a whole the pictures leave it {pc(d['held'], 0)}% of its density. Clear from {d['seen'][0]} of the {d['seen'][2]} tiles that could see it so ({names_of(L, sets[i])}), dark from {d['seen'][1]}" + ("" if pics is None else f"; the walks' photos clear from {d['photos'][0]} of {d['photos'][2]} places, dark from {d['photos'][1]}")
        if word is not None:
            z_ = sorted(((v, ASKED[j].split(":")[0]) for j, v in enumerate(d["rule"]) if v >= .1), reverse=True)[:3]; s_ += ". The live rule: " + ", ".join(f"{pc(v, 0)}% {n_}" for v, n_ in z_)
        say(f"    {i + 1}. {WORD[d['says']]}: {pc(d['phantom'])}% of the phantom light, {pc(d['dark'])}% of the darkness; {d['wide']:.0f} ft across, {d['low']:.0f} to {d['top']:.0f} ft up; {' and '.join(x_ for _, x_ in w_)}{', by something built' if d['built'] else ''}; {s_}.")
    O.update(ok=True, points=dict(phantom=C["all"][0], dark=C["all"][1], phantom_lidar=A["all"][0], dark_lidar=A["all"][1], shade=ph), s=time.time() - t0, F=dict(cells=cells, cls=cls, thing=thing, of=of, top=top, f=f, a=a, b=b, C=C, P=P, depth=depth, word=word)); say(f"[{O['s']:4.0f} s] done."); return O


# ---------------------------------------------------------------- slide

def steps_(K):
    a, b = np.arange(-round(K["reach"] * 2), round(K["reach"] * 2) + 1) * .5, np.arange(-round(K["rise"] / K["lift"]), round(K["rise"] / K["lift"]) + 1) * float(K["lift"]); return a, b, np.array([(x, y, z) for x in a for y in a for z in b])


def one_sided(q, K, grew):
    """WHAT A CROWN THAT GREW LOOKS LIKE FROM ONE SIDE: ONE THAT CAME NEARER. Looked at slantwise from below, higher and nearer are the same thing, and wider is too, a little. Seen from all round the ways cancel; seen from one side a crown `grew` m higher asks for a level slide of nine tenths of that, toward whoever looks, and from every
    place alike, so no drawing of tiles tells of it. A line says of a slide only what of it lies across the line; so what a height that is out feigns is had by arithmetic. q: the sums, over the spots, of what the plant stops there times (1, x, y, xx, xy, yy, zx, zy, level part) of the way each looks -> (how one-sided the looks are: 0 all round,
    1 all one way; what of a level slide such growth can feign, as a spread (2, 2))"""
    if q[0] <= 0:
        return 1., np.eye(2) * 9.
    q = q / q[0]; b = np.linalg.solve(np.eye(2) * 1.02 - np.array([[q[3], q[4]], [q[4], q[5]]]), grew * q[6:8] + K["swell"] * K["near"] * q[1:3]); return float(np.linalg.norm(q[1:3]) / max(1e-9, q[8])), np.outer(b, b)


def looks_of(D, w):
    """(n, 9): what one_sided adds up, spot by spot, each so heavy as w. D: the ways they look"""
    x, y, z = D.T; return np.stack([w, w * x, w * y, w * x * x, w * x * y, w * y * y, w * z * x, w * z * y, w * np.hypot(x, y)], 1)


def heard(L, R, P, K):
    """The lines a slide is asked of (those of the patches, `lines` of them at most), and the spots of 3 degrees from one place they are averaged over: as fine as the place of a branch can be asked, and coarse enough for a twig's own place not to matter"""
    k = np.flatnonzero(P["line"] >= 0); k = np.sort(np.random.default_rng(0).permutation(k)[:int(K["lines"])]); fr = R["fr"][k]; at = TT.spots(R["el"][k], R["az"][k], L["place"][fr], K["up"], K["spot"]); n = int(at.max()) + 1; v = R["v"][k].astype(np.float64); D = ways(R, k); way = np.stack([np.bincount(at, v * D[:, i], n) for i in range(3)], 1); W = np.bincount(at, v, n); u = v / W[at]; one = np.zeros(n, np.int64); one[at] = np.arange(len(at)); of = P["line"][k][one]
    return dict(k=k, fr=fr, D=D, way=way / np.maximum(1e-9, np.linalg.norm(way, axis=1))[:, None], at=at, n=n, u=u, y=np.bincount(at, u * R["lit"][k], n), w=np.minimum(1, W / math.radians(K["spot"]) ** 2), stretch=P["stretch"][of], zone=P["zone"][of])


def table(L, G, H, bare, kind, part, K):
    """The squared misses of the spots, summed by camera tile and by the tile their plant stands in, were ALL THE PLANT SLID by each step and made each of POWERS times as dense -> dict(S (sums, steps, powers), w, stretch, zone, shade)"""
    Q = kernels(); mu = np.where(np.isin(kind, (OURS, WALKS)), bare, 0).astype(np.float32); pair, inv = np.unique(np.stack([H["stretch"], H["zone"]], 1), axis=0, return_inverse=True); inv = inv.ravel(); m = len(pair); steps = steps_(K)[2]; S = np.zeros((m, len(steps), len(POWERS))); out = np.zeros(len(H["k"])); g = TT.grid_of(G)
    for i, s in enumerate(steps):                                # (the plant slid one way is the cameras slid the other)
        Q["taus"](np.ascontiguousarray(L["C"] - s), H["fr"], H["D"], mu, *g, K["start"], out); T = Q["lights"](out, part.astype(np.float64), H["u"], H["at"], H["n"], POWERS)
        for j in range(len(POWERS)):
            S[:, i, j] = np.bincount(inv, H["w"] * (T[j] - H["y"]) ** 2, m)
        if not s.any():
            look = looks_of(H["way"], H["w"] * (1 - T[list(POWERS).index(1.)]))
    return dict(S=S, look=np.stack([np.bincount(inv, x, m) for x in look.T], 1), w=np.bincount(inv, H["w"], m), stretch=pair[:, 0], zone=pair[:, 1], shade=np.bincount(inv, H["w"] * (1 - H["y"]), m))


def least(e, step=(.5, .5, .5)):
    """Where a table over a lattice about 0 is least, between its steps (so many metres each way) by a parabola each way -> metres"""
    i = np.unravel_index(int(np.argmin(e)), e.shape); o = []
    for a, n in enumerate(e.shape):
        if n < 3:
            o.append(0.); continue
        c = min(max(i[a], 1), n - 2); v = [e[i[:a] + (c + d,) + i[a + 1:]] for d in (-1, 0, 1)]; b = v[0] - 2 * v[1] + v[2]; o.append((c + (min(1., max(-1., .5 * (v[0] - v[2]) / b)) if b > 1e-12 else i[a] - c) - (n - 1) / 2) * step[a])
    return np.array(o)


def told(T, K, k=None, level=True, draws=None):
    """THE BEST SLIDE AND WHETHER IT IS TOLD FROM NONE -> dict(v, size, lo, hi, told, V, miss: the miss a spot (points, root of the mean square) where it is, slid so, slid as far the other way; power there and here; edge: at the edge of what was tried)
    level: THE LEVEL SLIDE, WITH THE HEIGHT LEFT FREE. A tree that grew stands higher than the map has it, and to one who looks up slantwise higher is nearer: held to its height, a made-up wood 12% taller than at its flight wanted a level slide of 1.7 ft that was told, and 4 ft where all the pictures were taken from one side of the lot (the second
    reader's, 2026-12-24); with the height free, neither. What is left of that (one_sided) is in V, and more of it where the best height is at the end of what was tried.
    HOW SURE: tune_common's draws of camera tiles and of the plant's tiles, both at once, widened for few of these as tune_gap's bounds are; and the cameras' own place, `off`. Told: nothing at all lies outside 95% of what the draws leave."""
    from scipy import stats
    k = np.arange(len(T["w"])) if k is None else np.flatnonzero(k); a, b, _ = steps_(K); sh = (len(a), len(a), len(b)); S = T["S"][k].reshape(len(k), -1); np_ = len(POWERS); by = (.5, .5, float(K["lift"])); low = lambda x: (lambda e: e.min(2) if level else e)(x.reshape(*sh, np_).min(-1)); s_, s = np.unique(T["stretch"][k], return_inverse=True); z_, z = np.unique(T["zone"][k], return_inverse=True)  # noqa: E731
    if len(s_) < 4 or len(z_) < 3:
        return None
    r = np.random.default_rng(1); got = []
    for _ in range(int(draws or K["draws"])):
        w = (r.multinomial(len(s_), np.full(len(s_), 1 / len(s_)))[s.ravel()] * r.multinomial(len(z_), np.full(len(z_), 1 / len(z_)))[z.ravel()]).astype(float)
        if w.sum() > 0:
            got.append(least(low(w @ S), by))
    e = low(S.sum(0)); v = least(e, by); f = TG.wider(T["zone"][k], T["shade"][k] + .02 * T["w"][k]); V = np.cov(np.array(got).T) * f * f + np.eye(len(v)) * K["off"] ** 2; i = np.unravel_index(int(np.argmin(e)), e.shape); high = int(S.sum(0).reshape(*sh, np_).min(-1)[i].argmin()) if level else i[2]; side, B = one_sided(T["look"][k].sum(0), K, K["grew"] if high in (0, len(b) - 1) else 0.); V[:2, :2] += B; size = float(np.linalg.norm(v)); u = v / max(size, 1e-9); sd = math.sqrt(float(u @ V @ u)); W = T["w"][k].sum(); full = S.sum(0).reshape(*sh, np_); at = lambda x: tuple(int(round(min(max(q / d, -(n // 2)), n // 2))) + n // 2 for q, n, d in zip(x, sh, by)); miss = lambda x: 100 * math.sqrt(full[at(x)].min() / W)  # noqa: E731
    return dict(v=v, side=side, size=size, lo=max(0., size - 1.96 * sd), hi=size + 1.96 * sd, told=bool(stats.chi2.sf(float(v @ np.linalg.solve(V, v)), len(v)) < .05), V=V, miss=(miss(0 * v), miss(v), miss(-v)), power=tuple(float(POWERS[full[at(x)].argmin() % np_]) for x in (0 * v, v)), edge=bool((np.abs(v[:2]) >= K["reach"] - .05).any()))


def ft(x, d=1):
    return f"{x * FT:.{d}f}"


def slid(o):
    return f"{ft(o['size'])} ft ({ft(o['lo'])} to {ft(o['hi'])}){', the edge of what was tried' if o['edge'] else ''}, {'TOLD FROM NONE' if o['told'] else 'not told from none'}"


def crowns(L, G, H, bare, kind, part, K):
    """CROWN BY CROWN: each hill of the plant slid level by itself, and made each of OWN times as dense, all the rest left as it stands -> list of dict(n: spots, tiles, v, V, told, gone: best with none of it at all, at: its middle), of dict(side) alone where it is looked at from one side, or None where too few lines ask"""
    from scipy import stats
    a = steps_(K)[0]; steps = np.array([(x, y, 0.) for x in a for y in a]); mu = np.where(np.isin(kind, (OURS, WALKS)), bare, 0).astype(np.float32); nz = G["nz"]; col = mu.reshape(G["h"], G["w"], nz).sum(2) * G["dz"]; lab = hills(col, 2.5, .02); nb = int(lab.max()) + 1; of = np.where(mu > 0, np.repeat(lab.ravel(), nz), -1); at, n, u, part = H["at"], H["n"], H["u"], part.astype(np.float64)
    ray = lambda s: along(L["C"] - s, H["fr"], H["D"], of, mu, G, K); z = ray(np.zeros(3)); line = lambda p: np.repeat(np.arange(len(at)), np.diff(p)); tot = np.bincount(line(z[0]), z[2], len(at)); slot = np.full((nb, n), -1, np.int32); r = K["reach"]  # noqa: E731
    for s in [(0, 0, 0)] + [(x * r, y * r, 0) for x in (-1, 0, 1) for y in (-1, 0, 1)]:
        p, i, _ = ray(np.array(s, float)); slot[i, at[line(p)]] = 0
    c, sp = np.nonzero(slot == 0); slot[c, sp] = np.arange(len(c)); miss = np.bincount(at, u * np.exp(-tot - part), n) - H["y"]; s_, t = np.unique(H["stretch"], return_inverse=True); t = t.ravel(); m = len(s_); S = np.zeros((nb, m, len(steps), len(OWN))); code = c * m + t[sp]; Q = kernels()["own"]
    for i, s in enumerate(steps):
        o = np.zeros((len(c), len(OWN))); Q(*z, *ray(s), tot, part, u, at, OWN, slot, o)
        for j in range(len(OWN)):
            S[:, :, i, j] = np.bincount(code, H["w"][sp] * (miss[sp] + o[:, j]) ** 2, nb * m).reshape(nb, m)
        if not s.any():
            stake = o[:, 0]                                       # (what there is to see of a crown: the light its going would let through)
    has = np.bincount(code, H["w"][sp] * stake, nb * m).reshape(nb, m); look = np.stack([np.bincount(c, x, nb) for x in looks_of(H["way"][sp], H["w"][sp] * stake).T], 1); big = stake > .05; spots = np.bincount(c[big], minlength=nb); tiles = np.array([len(np.unique(t[sp][big & (c == b)])) for b in range(nb)]); where = np.bincount(lab[lab >= 0], col[lab >= 0], nb); E, N = np.meshgrid(G["east"], G["north"]); mid = np.stack([np.bincount(lab[lab >= 0], (col * x)[lab >= 0], nb) / np.maximum(where, 1e-9) for x in (E, N)], 1); g = np.random.default_rng(2); out = []; sq = (len(a), len(a))
    for b in range(nb):
        k = has[b] > 0
        if spots[b] < K["spots"] or tiles[b] < K["tiles"]:
            out.append(None); continue
        side, B = one_sided(look[b], K, K["grew"])
        if side >= K["oneway"]:
            out.append(dict(side=side)); continue
        q = S[b][k]; e = q.sum(0); v = least(e.min(1).reshape(sq)); j = int(k.sum()); got = np.array([least(np.tensordot(g.multinomial(j, np.full(j, 1 / j)).astype(float), q, 1).min(1).reshape(sq)) for _ in range(80)]); h = has[b][k]; j = max(2., h.sum() ** 2 / np.sum(h * h)); V = np.cov(got.T) * (float(stats.t.ppf(.975, j - 1)) / 1.96) ** 2 * j / (j - 1) + np.eye(2) * K["off"] ** 2; V += B; edge = bool((np.abs(v) >= K["reach"] - .05).any()); gone = bool(OWN[int(np.argmin(e.min(0)))] == 0)
        out.append(dict(n=int(spots[b]), tiles=int(tiles[b]), side=side, v=v, V=V, told=bool(stats.chi2.sf(float(v @ np.linalg.solve(V, v)), 2) < CHANCE and not edge and not gone), gone=gone, edge=edge, at=mid[b], id=b))
    return out, lab, S


def alike(X, near):
    """Do crowns that stand within `near` m of each other go the same way? -> the middle cosine between their slides, what chance gives in 95 of 100, the same for those farther apart; and how many pairs"""
    v = np.array([x["v"] / max(1e-9, np.linalg.norm(x["v"])) for x in X]); p = np.array([x["at"] for x in X]); i, j = np.triu_indices(len(X), 1); d = np.linalg.norm(p[i] - p[j], axis=1); g = np.random.default_rng(3); o = []
    for k in (d <= near, d > near):
        if k.sum() < 3:
            o.append(None); continue
        f = lambda v: float(np.mean((v[i[k]] * v[j[k]]).sum(1))); a = g.uniform(0, 2 * math.pi, (400, len(X))); o.append(dict(at=f(v), chance=float(np.percentile([f(np.stack([np.cos(q), np.sin(q)], 1)) for q in a], 95)), pairs=int(k.sum())))  # noqa: E731, B023
    return o


def slides(L, G, zone, fold, one_, K, name="the map", stood=None, lockbox=False, say=print, t0=None, each=True):
    t0 = t0 or time.time(); _, mu, kind = TG.lay_out([(name, one_)], G); R = TG.trace(L, G, mu, kind, K); R["stood"] = TG.stood_in(L, G, stood, K, R["tall"]) if stood is not None else None; O = dict(v=1, map=name, knobs=dict(K))
    if not TT.together(R, L, G, zone, fold, K, say) and not K["anyway"]:
        return dict(O, ok=False)
    P = TG.patches(R, L, G, zone, fold, K, float(K["size"]), lockbox); H = heard(L, R, P, K); sets = np.unique(L["set"]); a, b, st = steps_(K); maps = [(TG.LIDAR, 1)] + ([(name, 0)] if (mu[:, 0] != mu[:, 1]).any() else []); mu = np.minimum(mu, np.float32(K["begin"]))
    say(f"[{time.time() - t0:4.0f} s] DOES THE PLANT FIT THE PICTURES BEST WHERE IT IS? All of it slid by half steps of {ft(.5)} ft, {ft(K['reach'])} ft every way, and up and down by {ft(K['lift'])} as far as {ft(K['rise'])}, {len(st)} places; at each the ONE FACTOR on all its density that fits best is found anew, so that no slide wins by being lighter or darker, and no cell is taken as denser than {K['begin']:g} a metre (this asks WHERE plant stands; cubes called solid would drown it); the miss is that of {H['n']:,} spots of {K['spot']:g} degrees, {len(H['k']):,} lines, {len(L['C']):,} pictures.")
    O["whole"] = {}
    for nm, i in maps:
        T = table(L, G, H, mu[:, i], kind[:, i], R["tau"][H["k"], i, 2], K); o = told(T, K); up = told(T, K, level=False); O["whole"][nm] = dict(level=o, up=up)
        if o is None:
            say(f"  {nm}: seen from too few places to say."); continue
        say(f"  {nm.upper()}, slid level, the height left free: best by {slid(o)}. The miss a spot {o['miss'][0]:.1f} points where it is, {o['miss'][1]:.1f} slid so, {o['miss'][2]:.1f} slid as far the other way (all its plant {o['power'][0]:g} and {o['power'][1]:g} times as dense fits best). How one-sided the looks at it are: {pc(o['side'], 0)}% (0 from all round, 100 all from one side). Up and down in it too: {slid(up)}; trees that grew since the flight ask for that by themselves.")
        by = [told(T, K, T["stretch"] // 1000000 == s, draws=100) for s in sets]; O["whole"][nm]["by"] = by; ok = [(s, o) for s, o in zip(sets, by) if o is not None]
        if len(sets) > 1 and ok:
            say(f"    each {'capture' if L['twin'] else 'walk'} by itself, level: " + "; ".join(f"{L['names'][s] + ' ' if L['twin'] else ''}{ft(o['size'])} ({ft(o['lo'])} to {ft(o['hi'])}){' told' if o['told'] else ''}" for s, o in ok) + "." + (f" {len(sets) - len(ok)} more seen from too few places." if len(ok) < len(sets) else ""))
            t = [o for _, o in ok if o["told"]]
            if len(t) > 1:
                w = np.array([o["v"] for o in t]); q = np.degrees(np.arctan2(w[:, 1], w[:, 0])); m = np.degrees(np.angle(np.exp(1j * np.radians(q)).sum())); far = np.abs((q - m + 180) % 360 - 180); O["whole"][nm]["within"] = float(2 * far.max() if len(t) == 2 else far.max()); d = max(float(np.linalg.norm(x["v"] - y["v"])) for x in t for y in t); say(f"    of the {len(t)} that are told from none " + (f"the two go the same way to within {O['whole'][nm]['within']:.0f} degrees" if len(t) == 2 else f"all go within {far.max():.0f} degrees of their middle way, half within {np.median(far):.0f}") + f"; no two of their slides are more than {ft(d)} ft apart.")
            elif len(ok) > 1:
                say("    fewer than two of them are told from none: whether they go the same way cannot be asked.")
    if not each:
        return dict(O, ok=True)
    # ---- crown by crown, of the lidar alone: where the walks' own plant stands is the walks' cameras' doing
    X, lab, _ = crowns(L, G, H, mu[:, 1], kind[:, 1], R["tau"][H["k"], 1, 2], K); A = [x for x in X if x is not None and "v" in x]; aside = sum(x is not None and "v" not in x for x in X); O["crowns"] = X; O["lab"] = lab
    if len(A) < 3:
        say(f"  CROWN BY CROWN: only {len(A)} of the lidar's {len(X)} are crossed by lines enough from more sides than one."); O["ok"] = True; return O
    t = [x for x in A if x["told"]]; q = np.array([np.linalg.norm(x["v"]) for x in A if not x["edge"] and not x["gone"]]); cuts = lambda v: " / ".join(ft(x) for x in np.percentile(v, (20, 50, 80))); o = O["whole"][TG.LIDAR]["level"]; from scipy import stats  # noqa: E731
    say(f"  CROWN BY CROWN, the lidar alone's {len(X)} (hill by hill), each slid level by itself and with a factor of its own, the rest left: {len(A)} are crossed by {int(K['spots'])} spots and more from {int(K['tiles'])} tiles and more, and not all from one side ({aside} more are, and are not asked: from one side a crown that grew looks like one that came nearer). " + (f"Their own best slides {cuts(q)} ft (20 / 50 / 80%); " if len(q) else "") + f"TOLD FROM NONE {len(t)} of {len(A)} (chance alone some {CHANCE * len(A):.1f}){', by ' + cuts([np.linalg.norm(x['v']) for x in t]) + ' ft' if t else ''}. Best with nothing of it there at all: {sum(x['gone'] for x in A)}; best at the edge of what was tried: {sum(x['edge'] and not x['gone'] for x in A)}.")
    O["crowns_told"] = len(t); O["crowns_asked"] = len(A)
    if o is not None and o["told"]:
        rest = [x for x in A if not x["gone"] and not x["edge"] and stats.chi2.sf(float((x["v"] - o["v"]) @ np.linalg.solve(x["V"] + o["V"], x["v"] - o["v"])), 2) < CHANCE]; O["own"] = len(rest); say(f"    Once all of it is slid by its common {ft(o['size'])} ft, {len(rest)} of them still want a slide of their own.")
    z = alike(t, 12.) if len(t) >= 5 else [None, None]; O["alike"] = z
    if z[0]:
        say(f"    DO NEIGHBOURS GO THE SAME WAY (1 all alike, 0 as chance has it)? Of those told, {z[0]['pairs']} pairs within {ft(12., 0)} ft of each other {z[0]['at']:+.2f} (chance gives {z[0]['chance']:.2f} and more in 5 of 100)" + (f", {z[1]['pairs']} farther apart {z[1]['at']:+.2f} ({z[1]['chance']:.2f})" if z[1] else "") + ".")
    all_ = o is not None and o["told"]; n = O["own"] if all_ else len(t); many = bool(n and stats.binom.sf(n - 1, len(A), CHANCE) < .02); same = bool(z[0] and z[0]["at"] > max(.5, z[0]["chance"])); O["says"] = "placing" if all_ and not many else "both" if all_ else "place by place" if many and same else "each its own" if many else "none"  # noqa: E731
    way = ft(o["size"]) if o else ""; say("  SO: " + {"placing": f"THE PLACING. All of the lidar's plant wants to go one way, by {way} ft, and no more of its crowns than chance has want a way of their own after that", "both": f"ALL OF IT BY {way} ft, AND MANY CROWNS THEIR OWN WAY AFTER THAT: the placing, and the trees or a placing that bends", "place by place": "PLACE BY PLACE. No slide of the whole is told, but neighbouring crowns go the same way: a placing that bends",
                    "each its own": "EACH CROWN ITS OWN WAY, no fault of the placing: trees that lean, grew or were read wrong one by one", "none": "NO SLIDE IS TOLD, of the whole or of more crowns than chance has: what is wrong is not that the plant stands beside its place"}[O["says"]] + (f". BUT ALL OF IT IS LOOKED AT MOSTLY FROM ONE SIDE ({pc(o['side'], 0)}%): trees that grew, or came out too wide, can feign a slide toward or from who looks" if all_ and o["side"] > .5 else "") + f". ({time.time() - t0:.0f} s)")
    O["ok"] = True; return O


# ---------------------------------------------------------------- from files

def who(frames, grid, evidence, out, name, light, twin_map=None, photos=None, plants=None, K=None, lockbox=False, anyway=False, say=print):
    t0 = time.time(); tell = lambda x: say(x if len(x) < 890 else x[:886] + "...")  # noqa: E731
    K, G, L, zone, fold, m, stood = ready(frames, grid, evidence, light, twin_map, dict(K or {}, anyway=int(anyway)), tell, anyway); O = find(L, G, zone, fold, m, K, name, stood, TG.placed(TG.read_looks(photos, None, K, tell), K) if photos else None if L["twin"] else L, grid, plants, lockbox, tell, t0); TG.write(out, {a: v for a, v in O.items() if a != "F"}); return O


def slide(frames, grid, evidence, out, name, light, twin_map=None, K=None, lockbox=False, anyway=False, say=print):
    t0 = time.time(); tell = lambda x: say(x if len(x) < 890 else x[:886] + "...")  # noqa: E731
    K, G, L, zone, fold, m, stood = ready(frames, grid, evidence, light, twin_map, dict(K or {}, anyway=int(anyway)), tell, anyway); O = slides(L, G, zone, fold, m, K, name, stood, lockbox, tell, t0); TG.write(out, {a: v for a, v in O.items() if a != "lab"}); return O


# ---------------------------------------------------------------- made-up woods with known faults

def _lot(seed, say=None):
    """tune_gap's wood on tune_thin's lot"""
    import tune_evidence as TE
    U = np.array([[math.cos(TG.TURN), -math.sin(TG.TURN), 0], [math.sin(TG.TURN), math.cos(TG.TURN), 0], [0, 0, 1]]) @ np.array([[1., 0, 0], [0, 0, -1], [0, 1, 0]]) * TG.BIG; M = np.eye(4); M[:3, :3], M[:3, 3] = U, [121., 301., TG.GROUND]; G = dict(w=100, h=96, nz=18, z0=TG.GROUND - 1, dz=1.); G["east"], G["north"] = 121. + (np.arange(100) - 49.5) * .5, 301. - (np.arange(96) - 47.5) * .5; G["ground"] = np.full((96, 100), TG.GROUND)
    E, N = np.meshgrid(G["east"], G["north"]); X = np.stack([E, N, G["ground"], np.ones_like(E)], -1).reshape(-1, 4) @ np.linalg.inv(M).T; zone = TE.fold_of(X[:, 0], X[:, 2])[0]; return dict(M=M, G=G, zone=zone.reshape(E.shape).astype(np.int64), fold=np.zeros(E.shape, np.uint8), rods=TG.wood(seed), g=np.random.default_rng(seed), many=TT._snapper(TG._tools()[0]))


def _flown(a, g, off=.35):
    """Cells as a lidar gives them: a metre of them together, each cube's reading off by the few pulses in it, one in ten with none"""
    h, w, nz = a.shape; b = a.reshape(h // 2, 2, w // 2, 2, nz).mean((1, 3)); b = b * np.exp(g.normal(size=b.shape) * off - off * off / 2); b[g.random(b.shape) < .1] = 0; return np.repeat(np.repeat(b, 2, 0), 2, 1)


def _spruce(x, z, g, no):
    """A dense evergreen, 40 ft high and 13 across its foot"""
    y = 1 + 11.5 * g.random(1400) ** 1.2; a, r = g.uniform(0, 2 * math.pi, 1400), 2 * (13 - y) / 12 * np.sqrt(g.random(1400)); p = np.stack([x + r * np.cos(a), y, z + r * np.sin(a)], 1); d = g.normal(size=(1400, 3)) * .45; return np.c_[p, p + d, np.full(1400, .05), np.full(1400, no)]


def _moved(rods, how):
    """how: {tree or None (all of them): (e, n) in metres of the map}"""
    r = rods.copy(); c, s = math.cos(TG.TURN), math.sin(TG.TURN)
    for t, d in how.items():
        k = r[:, 7] < 100 if t is None else r[:, 7] == t; r[np.ix_(k, [0, 3])] += (d[0] * c + d[1] * s) / TG.BIG; r[np.ix_(k, [2, 5])] += (d[0] * s - d[1] * c) / TG.BIG
    return r


def _cells(Y, rods):
    return TG.cells_of(rods[rods[:, 7] < 100], Y["M"], Y["G"])


def _file(L, path, M=None):
    """Looks as the tools keep them (tune_gap.pack's names): the video's in its own frame (M: how that lies on the map), a walk's on the map"""
    C, R = L["C"], L["R"]
    if M is not None:
        U = np.linalg.inv(M[:3, :3]); C, R = (C - M[:3, 3]) @ U.T, np.einsum("ij,njk->nik", U * np.cbrt(np.linalg.det(M[:3, :3])), R)
    n = len(C); np.savez(path, C=C, R=R, set=L["set"].astype(np.uint8), t=np.arange(n, dtype=np.float32), blown=np.zeros(n, np.uint8), gap_off=np.r_[L["off"], len(L["lit"])], gap_h=L["h"], gap_w=L["w"], gap_dark=np.zeros(n, np.float32), **{f"gap_{a}": L[a] for a in ("f", "cx", "cy", "px", "lit", "ask")}, **({} if M is not None else dict(frame="map")))


def _model_file(path, kind, top):
    """lidar-model.js's format, by hand: the kinds and tops of the lidar's columns"""
    h, w = kind.shape; a = [np.zeros(h * w, "<f4"), kind.astype(np.uint8).ravel(), top.astype("<f4").ravel()]; at, t = 0, []
    for n, x, y in zip(("ground", "kind", "top"), a, ("Float32Array", "Uint8Array", "Float32Array")):
        t.append(dict(name=n, type=y, length=h * w, offset=at)); at += (x.nbytes + 3) // 4 * 4
    b = json.dumps(dict(v=1, grid=dict(w=w, h=h), arrays=t)).encode(); b += b" " * (-len(b) % 4 + 3); n = len(b); body = b"".join(x.tobytes() + bytes(-x.nbytes % 4) for x in a); open(path, "wb").write(gzip.compress(b"LMDL" + n.to_bytes(4, "little") + b + bytes(-n % 4) + body))


def _sky(bits, i0, j0, cm=.6096, start=2., high=1.):
    """A plants record's open sky (sky_open.py `layer`): bits (rows south to north, columns, layers)"""
    h, w, n = bits.shape; return dict(v=1, cellM=cm, i0=i0, j0=j0, w=w, h=h, fromM=start, layerM=high, layers=n, open=base64.b64encode(zlib.compress(np.packbits(bits.reshape(-1, n), axis=1, bitorder="little").tobytes())).decode())


def selftest(say=print):
    import shutil
    import tempfile

    import numba
    from scipy import ndimage
    t0 = time.time(); clock = lambda: f"[{time.time() - t0:3.0f} s]"; K = {**TG.KNOBS, **TT.KNOBS, "common": 0, **KNOBS, "draws": 80, "lines": 60000, "reach": 1.5, "rise": 1., "rows": 500}; numba.set_num_threads(min(4, numba.config.NUMBA_NUM_THREADS)); quiet = lambda x: None  # noqa: E731
    Y = _lot(3); G, M, g, rods, many, zone, none = (Y[a] for a in ("G", "M", "g", "rods", "many", "zone", "fold")); h, w, nz = G["h"], G["w"], G["nz"]; full = _cells(Y, rods); flown = _flown(full, g); lines = []; model = lambda a, b=0.: TG._light(np.asarray(a), np.zeros_like(a) + b)  # noqa: E731

    def shoot(rods, n, sets, seed, twin=True):
        L = TT._snaps(many, rods, M, n, sets, seed); L.update(twin=twin); L["names"] = ["the locked walk", "the second capture"] if twin else L["names"]; return L
    sun = shoot(rods, 110, 2, 23); E, N = np.meshgrid(G["east"], G["north"]); keep = lambda x: (lines.append(x), say("    " + x))[0]  # noqa: E731

    # ---- THE PICTURE ROUND A LINE, against a slow mean of the blocks about it that could be asked
    near = rounded(sun, K)["px"]; hy, wx = int(sun["h"][0]), int(sun["w"][0]); due = []
    for i in g.integers(0, len(near), 400):
        y, x = divmod(int(i) % (hy * wx), wx); b = [(int(i) // (hy * wx) * hy + v) * wx + u for v in range(max(0, y - 1), min(hy, y + 2)) for u in range(max(0, x - 1), min(wx, x + 2))]; b = [v for v in b if sun["ask"][v] == 0]; due.append(abs(int(near[i]) - (np.mean(sun["lit"][b]) if len(b) >= 6 else 255)) < .51)
    assert all(due) and .05 < (near == 255).mean() < .4, ("the picture round a line is read wrong", sum(due))

    # ---- A SLIDE IS A SLIDE: the plant slid by a whole cell or layer, against the cells themselves moved; one crown by itself the same way, made .7 times as dense
    a = flown.copy(); a[:4] = a[-4:] = a[:, :4] = a[:, -4:] = a[:, :, :2] = a[:, :, -2:] = 0; m = model(a); K2 = {**K, "rise": 1., "lift": .5, "lines": 9000}; _, mu, kind = TG.lay_out([("a", m)], G); R = TG.trace(sun, G, mu, kind, K2); P = TG.patches(R, sun, G, zone, none, K2, 7.5); H = heard(sun, R, P, K2); part = R["tau"][H["k"], 0, 2]; st = steps_(K2)[2]; is_ = lambda *x: int(np.flatnonzero((st == np.array(x)).all(1))[0]); T = table(sun, G, H, mu[:, 0], kind[:, 0], part, K2)["S"]  # noqa: E731
    for x, (dr, dc, dl) in (((.5, 0, 0), (0, 1, 0)), ((0, 1., 0), (-2, 0, 0)), ((-1., -.5, 1.), (1, -2, 1))):
        b = np.roll(a, (dr, dc, dl), (0, 1, 2)).astype(np.float32); q = {**K2, "reach": .5, "rise": 0.}; own = table(sun, G, H, b.ravel(), np.where(b > 0, OURS, 0).ravel().astype(np.uint8), part, q)["S"]; far = np.abs(own[:, 4] - T[:, is_(*x)]).max(); assert far < 1e-3 * T[:, is_(0, 0, 0)].max() and np.abs(own[:, 4] - T[:, is_(0, 0, 0)]).max() > .05 * T[:, is_(0, 0, 0)].max(), ("the plant slid is not the cells moved", x, far)
    X, lab, S = crowns(sun, G, H, mu[:, 0], kind[:, 0], part, {**K2, "spots": 20, "tiles": 3}); b = int(np.argmax([(x or {}).get("n", 0) for x in X])); on = (lab == b)[..., None] * a; out = np.zeros(len(H["k"])); i = int(np.flatnonzero((steps_(K2)[0][:, None] == .5).ravel())[0]) * 7 + int(np.flatnonzero(steps_(K2)[0] == -1.)[0]); miss = []
    for c in (a, a - on + .7 * np.roll(on, (2, 1), (0, 1))):
        kernels()["taus"](sun["C"], H["fr"], H["D"], c.astype(np.float32).ravel(), *TT.grid_of(G), K["start"], out); miss.append(float(np.sum(H["w"] * (np.bincount(H["at"], H["u"] * np.exp(-out - part), H["n"]) - H["y"]) ** 2)))
    due, got = miss[1] - miss[0], float((S[b, :, i, 2] - S[b, :, len(S[0, 0]) // 2, 3]).sum()); assert abs(due - got) < 2e-3 * miss[0] < .1 * abs(due), ("a crown slid by itself", due, got); say(f"{clock()} the plant slid by the cameras is the cells moved, whole and one crown by itself")

    # ---- WHAT A CROWN THAT STANDS HIGHER FEIGNS, against the slide that is found by trying them all: from one side, and from all round
    for wide in (.4, math.pi):
        el, az = np.radians(g.uniform(25, 65, 900)), 1. + g.uniform(-wide, wide, 900); D = np.stack([np.cos(el) * np.sin(az), np.cos(el) * np.cos(az), np.sin(el)], 1); side, B = one_sided(looks_of(D, np.ones(900)).sum(0), {"swell": 0., "near": .27}, .6); x = np.stack([*np.meshgrid(*[np.arange(-1, 1.001, .02)] * 2, indexing="ij"), np.full((101, 101), -.6)], -1).reshape(-1, 3); far = (x ** 2).sum(1) * 900 - np.einsum("ij,ij->i", x @ (D.T @ D), x); due = np.linalg.norm(x[int(np.argmin(far)), :2]); got = math.sqrt(np.trace(B))
        assert abs(due - got) < .04 and (side > .9 and got > .4 if wide < 1 else side < .1 and got < .1), ("what growth feigns from one side", wide, side, due, got)

    # ---- HOW OFTEN A SLIDE IS TOLD WHERE THERE IS NONE: every camera tile and every plant's tile wanting a slide of its own, the whole none
    n = 0; a_, b_, st = steps_(K)
    for i in range(80):
        s, z = np.repeat(np.arange(30), 10), np.tile(np.arange(10), 30); c = (g.normal(size=(30, 3)) * .3)[s] + (g.normal(size=(10, 3)) * .3)[z] + g.normal(size=(300, 3)) * .4; e = ((st[None] - c[:, None]) ** 2).sum(2); o = told(dict(S=np.repeat(e[..., None], len(POWERS), 2), w=np.ones(300), stretch=s, zone=z, shade=np.ones(300), look=np.tile([1., 0, 0, .25, 0, .25, 0, 0, .7], (300, 1))), {**K, "off": .02}, draws=60); n += o["told"]
    say(f"{clock()} where nothing is slid but every tile errs its own way, a slide is told {n} times in 80"); assert n <= 9, n

    # ---- THE LIVE RULE'S WORD, cell by cell, against a slow telling of it; the lidar's own columns out of its file
    d = tempfile.mkdtemp(prefix="tune-phantom-")
    try:
        ground = TG.GROUND - 14 + 3 * np.sin(E / 7) + np.where(N > 301, 13, 0); G2 = dict(G, ground=ground); i0, j0 = int(np.floor(G["east"][0] / .6096)) + 3, int(np.floor(G["north"][-1] / .6096)) + 2; bits = g.random((70, 72, 40)) < .6; kd, tp = g.choice([0, 1, 2, 3, 4, 5], (h // 2, w // 2), p=(.1, .05, .7, .05, .05, .05)), g.random((h // 2, w // 2)); kd[30:42, 10:30] = 5; _model_file(f"{d}/grid-model.bin", kd, tp); json.dump(dict(origin=[-80., 40.]), open(f"{d}/grid.json", "w")); json.dump(dict(origin=[-80., 40.], skyOpen=_sky(bits, i0, j0)), open(f"{d}/plants-map.json", "w")); cols = columns(d); assert np.array_equal(cols[0][::2, ::2], kd) and np.array_equal(cols[0][1::2, 1::2], kd) and np.allclose(cols[1][::2, 1::2], tp), "the lidar's columns are read wrong"
        cells = np.sort(g.choice(h * w * nz, 3000, replace=False)); photo = (g.integers(0, 4, 3000), np.zeros(3000, int)); photo[1][:] = np.minimum(photo[0], g.integers(0, 4, 3000)); new = live(d, d, G2, cells, cols, photo); bits[..., 25:] = False; json.dump(dict(origin=[-80., 40.], skyOpen=_sky(bits, i0, j0)), open(f"{d}/plants-map.json", "w")); got = live(d, d, G2, cells, cols, photo); tree = np.isin(kd, (2, 3)); wrong = 0
        assert not (new == 3).any() and (got == 3).sum() > 50 and ((new == got) | np.isin(got, (1, 3)) | (new < 2) | (new == 4)).all(), "a record that was asked about tall trees is told as one that was not, or the other way"
        for i, c in enumerate(cells):
            r, q, l = c // nz // w, c // nz % w, c % nz; lo = G["z0"] + l + .1 - ground[r, q]; hi = lo + .8; x, y = int(np.floor(G["east"][q] / .6096)) - i0, int(np.floor(G["north"][r] / .6096)) - j0; on = [0 <= x < 72 and 0 <= y < 70 and bool(bits[y, x, t]) for t in range(40) if 2 + t < hi - 1e-6 and 3 + t > lo + 1e-6]; low = lo < 2; near = any(tree[(r + v) // 2, (q + u) // 2] for v in range(-2, 3) for u in range(-2, 3) if 0 <= r + v < h and 0 <= q + u < w); k_ = kd[r // 2, q // 2]; due = (4 if k_ in (1, 4) else 0) if not low and all(on) else 1 if any(on) else 2 if low else 3 if math.ceil(hi - 1e-6) - 1 >= 26.4 else 4 if k_ in (1, 4) else 5 if not near else (6 if not photo[0][i] else 7 if not photo[1][i] else 8 if photo[1][i] == 1 else 9); wrong += due != got[i]
        assert wrong == 0 and all((got == j).sum() > 5 for j in range(10)), (wrong, np.bincount(got)); say(f"{clock()} the live rule's word on 3,000 cells is that of a slow telling of it: " + ", ".join(f"{(got == j).sum():,}" for j in range(10)))

        # ---- WHO. (1) The same wood, freshly flown; slid 3 ft; smeared; twice as dense: nothing of it is to be called gone
        at = lambda i, r: (r * math.cos(2 * math.pi * (i + .3) / 16), r * math.sin(2 * math.pi * (i + .3) / 16)); smear = np.maximum(0, ndimage.uniform_filter(full, (7, 7, 1), mode="constant")); far, near_ = (_flown(_cells(Y, _moved(rods, {None: x})), g) for x in ((.8, .6), (.3, -.4))); called = np.repeat(np.repeat(g.random((h // 2, w // 2, nz)) < .08, 2, 0), 2, 1); solids = lambda a: np.where(called & (a > 0), 4.6, a); O = {}  # noqa: E731
        for nm, c in (("freshly flown", flown), ("all of it 3 ft out of place", far), ("smeared over 11 ft", smear), ("twice as dense", 2 * flown), ("one cube in twelve called solid", solids(flown))):
            O[nm] = o = find(sun, G, zone, none, model(c), K, nm, say=quiet); u = [100 * o["sum"][j][CLASS[i]][0] for i in range(5) for j in (0, 1)]; say(f"{clock()} WHO, {nm}: phantom shade {pc(o['points']['shade'][0])}% of the patches, phantom light {100 * o['points']['phantom']:.1f} and darkness {100 * o['points']['dark']:.1f} points; gone {u[0]:.0f} / {u[1]:.0f}%, edges {u[2]:.0f} / {u[3]:.0f}, too dense {u[4]:.0f} / {u[5]:.0f}, as asked {u[6]:.0f} / {u[7]:.0f}, not told {u[8]:.0f} / {u[9]:.0f}")
            assert abs(sum(u) - 200) < 1e-6 and abs(o["F"]["a"].sum() - 1) < 1e-3 and abs(o["F"]["b"].sum() - 1) < 1e-3, "the light is not all charged"
        gone = lambda o, j=0, i=WHOLE: o["sum"][j][CLASS[i]][0]; a, b, c, e, f = O.values(); assert all(gone(x) < .02 for x in (a, b, c, e)) and gone(f) < .15 and gone(f, 1) < .06, "something of a wood that stands is called gone"      # noqa: E731
        half = [d["held"] for d in e["things"] if d["says"] == DENSE][:5]; assert all(.35 <= x <= .6 for x in half), ("what the pictures leave of a wood twice too dense is not a half", half)
        assert a["points"]["phantom"] < .012 and gone(a, 0, RIGHT) > .5 and gone(b, 0, EDGE) > 2 * gone(a, 0, EDGE) and gone(c, 0, EDGE) > .25 and gone(e, 1, DENSE) > .6 and gone(e, 1, RIGHT) < .3 and sum(f["solid"][1]) > .7 and gone(f, 0, EDGE) + gone(f, 0, DENSE) > .65, "the faults of a wood that stands are not told apart"

        # (2) FROM FILES TO FILES, with everything wrong at once: two trees felled since the flight, an evergreen that is gone and one that stands, a standing tree with a wall of solid cells in it (canopy.js's fill), a ball of the walks' own plant in open air;
        #     the lower part of one felled tree (under 30 ft) has been taken by the live rule already; the walks' photos and the rule's own bits beside it
        only = lambda r: TG.cells_of(r, M, G); each = {t: only(rods[rods[:, 7] == t]) for t in range(16)}; stands, lid = _spruce(*at(4, 14), g, 50), flown.copy(); solid = only(stands) > .4; lid[solid] = 4.6; c = M[:3, :3] @ rods[(rods[:, 6] > .1) & (rods[:, 7] == 3)][0][:3] + M[:3, 3]; r, q = int(round((G["north"][0] - c[1]) * 2)), int(round((c[0] - G["east"][0]) * 2)); fill = np.zeros(lid.shape, bool); fill[r - 2:r + 2, q - 2:q + 2, 6:12] = True; lid[fill] = 4.6
        thin = ndimage.uniform_filter((lid > 0).max(2).astype(float), 13, mode="constant", cval=1.); thin[np.hypot(E - 121, N - 301) > 11] = 9; r, q = np.unravel_index(int(np.argmin(thin)), thin.shape); near = np.hypot(E - G["east"][q], N - G["north"][r]); ball = (near[..., None] < 1.8) & (np.arange(nz) >= 8) & (np.arange(nz) < 12) & (lid == 0); thin[near < 6] = 9; r, q = np.unravel_index(int(np.argmin(thin)), thin.shape); c = np.linalg.inv(M[:3, :3]) @ (np.array([G["east"][q], G["north"][r], TG.GROUND]) - M[:3, 3]); none_ = only(_spruce(c[0], c[2], g, 51)) > .4; lid[none_] = 4.6; FELLED = (1, 6); true = np.concatenate([rods[~np.isin(rods[:, 7], FELLED)], stands]); most = np.argmax(np.stack([each[t] for t in range(16)]), 0); tree = lambda t: (most == t) & (lid > 0) & ~solid & ~none_ & ~fill  # noqa: E731
        bits = np.zeros((90, 90, 40), bool); i0, j0 = int(np.floor(G["east"][0] / .6096)) - 2, int(np.floor(G["north"][-1] / .6096)) - 2; r, q = np.nonzero(tree(1).any(2)); bits[np.floor(G["north"][r] / .6096).astype(int) - j0, np.floor(G["east"][q] / .6096).astype(int) - i0, :7] = True; frames, walks = shoot(true, 110, 2, 31), shoot(true, 80, 3, 77, twin=False); os.makedirs(f"{d}/grid"); os.makedirs(f"{d}/ev"); os.makedirs(f"{d}/maps"); os.makedirs(f"{d}/light")
        json.dump(dict(w=w, h=h, nz=nz, z0=G["z0"], dz=G["dz"], origin=[-80., 40.]), open(f"{d}/grid/grid.json", "w")); [G[x].astype("<f4").tofile(f"{d}/grid/grid-{x}.f32") for x in ("east", "north", "ground")]; kd = np.where((lid > 0).any(2)[::2, ::2], 2, 0); kd[none_.any(2)[::2, ::2]] = 3; _model_file(f"{d}/grid/grid-model.bin", kd, np.full(kd.shape, 14.)); json.dump(dict(origin=[-80., 40.], skyOpen=_sky(bits, i0, j0)), open(f"{d}/maps/plants-map.json", "w"))
        foot = np.zeros(lid.shape, np.uint8); r, q = (int(np.median(x)) for x in np.nonzero(none_.any(2))); foot[r - 1:r + 2, q - 1:q + 2, 1] = 2; foot.tofile(f"{d}/ev/ev-verdict.u8"); zone.astype("<u2").tofile(f"{d}/ev/ev-zone.u16"); import tune_evidence as TE; X = np.stack([E, N, G["ground"], np.ones_like(E)], -1).reshape(-1, 4) @ np.linalg.inv(M).T; TE.fold_of(X[:, 0], X[:, 2])[1].astype(np.uint8).tofile(f"{d}/ev/ev-fold.u8"); json.dump(dict(M=M.ravel().tolist(), ok=True, sd=dict(shift_m=.03, height_m=.02, turn_deg=.1)), open(f"{d}/map.json", "w")); _file(frames, f"{d}/frames.npz", M); _file(walks, f"{d}/photos.npz")
        m = TG._light(lid, np.where(ball, .3, 0)); m["leafs"][(solid | none_).any(2).ravel()] = 2; cells = np.flatnonzero(lid > 0); gone_ = cells[live(f"{d}/grid", f"{d}/maps", G, cells, columns(f"{d}/grid")) == 0]; m["bare"][gone_] = 0; m["kind"][gone_] = 0; json.dump(dict(w=w, h=h, nz=nz, z0=G["z0"], dz=G["dz"]), open(f"{d}/light/light.json", "w")); [m[k_].tofile(f"{d}/light/light-{f}") for k_, f in (("bare", "fused-bare.f32"), ("bare_lidar", "lidar-bare.f32"), ("kind", "fused-kind.u8"), ("kind_lidar", "lidar-kind.u8"), ("leafs", "leafs.u8"))]
        words = [f"{d}/frames.npz", f"{d}/grid", f"{d}/ev", f"{d}/who.json", "--map", "all", f"{d}/light", "--twin-map", f"{d}/map.json"]; knobs = ["--draws", "80", "--lines", "60000", "--reach", "1.5", "--rise", "0", "--rows", "10", "--lockbox"]; say(f"{clock()} WHO, everything wrong at once, from the files:"); o = main(["who", *words, "--photos", f"{d}/photos.npz", "--plants", f"{d}/maps", *knobs], keep); F = o["F"]; cells = F["cells"]
        real = {"the first tree felled": tree(1), "the second": tree(6), "the evergreen that is gone": none_, "the walks' ball in open air": ball, "the evergreen that stands": solid, "the wall in a standing tree": fill}; what = {n_: x.ravel()[cells] for n_, x in real.items()}; false = np.any([what[n_] for n_ in list(what)[:4]], 0); row = []
        for n_, x in what.items():
            row.append((float(F["a"][x].sum()), float(F["b"][x].sum()), float((F["a"] + F["b"])[x & (F["cls"] == WHOLE)].sum() / max(1e-12, (F["a"] + F["b"])[x].sum()))))
        say(f"{clock()} what it carries of the phantom light and of the darkness, and how much of that is called gone: " + "; ".join(f"{n_} {pc(x[0], 0)}% / {pc(x[1], 0)}%, {pc(x[2], 0)}%" for n_, x in zip(what, row)) + f"; of all that is called gone {pc(float((F['a'] + F['b'])[false & (F['cls'] == WHOLE)].sum() / (F['a'] + F['b'])[F['cls'] == WHOLE].sum()), 0)}% truly is")
        assert all(row[i][2] > .85 for i in (1, 2, 3)) and row[0][2] > .5 and sum(x[2] * (x[0] + x[1]) for x in row[4:]) < .01 and float((F["a"] + F["b"])[false & (F["cls"] == WHOLE)].sum()) > .9 * float((F["a"] + F["b"])[F["cls"] == WHOLE].sum()), ("what is gone is not called so, or what stands is", row)
        T = o["things"]; big = lambda n_: max(range(len(T)), key=lambda i: float((F["a"] + F["b"])[(F["thing"] == F["top"][i]) & what[n_]].sum())); named = {n_: T[big(n_)] for n_ in what}; assert [named[n_]["says"] for n_ in what][1:] == [WHOLE] * 3 + [DENSE] * 2 and named["the walks' ball in open air"]["kinds"][4] > .9 and named["the evergreen that is gone"]["kinds"][2] > .7 and all(named[n_]["photos"][0] >= 5 > 2 * named[n_]["photos"][1] for n_ in list(what)[1:4]) and named["the wall in a standing tree"]["photos"][0] <= 1 and named["the evergreen that is gone"]["built"] and not named["the second"]["built"] and .5 * row[2][0] < o["walled"][0] <= row[2][0] + .02, (named, o["walled"])
        u = o["rule"]; taken = float(o["lidar"]["emptied"]); assert taken > .005 and abs(u[1][ASKED[0]] - taken) < 1e-6 and u[0][ASKED[0]] == 0 and u[0][ASKED[5]] > .05 and abs(sum(u[0].values()) - 1) < 1e-3 and abs(o["whose"]["walks"] - o["kinds"][KIND[4]]["phantom"]) < 1e-3, (o["rule"], o["lidar"])

        # ---- SLIDE. The same faults: it is to find the slide there is, and none where there is none
        few = {2: (.54, .84), 7: (-.99, .14), 12: (.28, -.96)}; k = {}
        for nm, c, d_ in (("freshly flown", flown, 0), ("twice as dense", 2 * flown, 0), ("smeared over 11 ft", smear, 0), ("all of it slid 1.6 ft, one cube in twelve called solid", solids(near_), (.3, -.4)), ("all of it slid 3.3 ft", far, (.8, .6)), ("three crowns slid 3.3 ft, each its own way", _flown(_cells(Y, _moved(rods, few)), g), None)):
            told_ = []; k[nm] = o = slides(sun, G, zone, none, model(c), {**K, "rise": 1.}, nm, say=told_.append, each=d_ != 0); z = o["whole"][TG.LIDAR]["level"]; lines += told_; say(f"{clock()} SLIDE, {nm}: {slid(z)}" + (f"; the two captures within {o['whole'][TG.LIDAR]['within']:.0f} degrees" if "within" in o["whole"][TG.LIDAR] else "") + (f"; crowns told {o['crowns_told']} of {o['crowns_asked']}: {o['says']}" if "says" in o else "") + f"; miss {z['miss'][0]:.1f} -> {z['miss'][1]:.1f}")
            if d_ is not None:
                assert z["told"] == (d_ != 0) and (d_ == 0 or np.linalg.norm(z["v"] + np.array(d_)) < .25 and z["lo"] <= math.hypot(*d_) <= z["hi"] and o["says"] == "placing" and z["miss"][1] < z["miss"][0] < z["miss"][2]) and (d_ != 0 or z["size"] < .35 and not o["whole"][TG.LIDAR]["up"]["told"]), (nm, z)
        # A WOOD THAT GREW BY A SIXTH SINCE THE FLIGHT, looked at from one side: held to its height it "wants" 1.8 ft toward whoever looks, and that was told; with the height free it does not
        tall = rods.copy()
        for t in range(16):
            i = rods[:, 7] == t; at_ = rods[i & (rods[:, 6] > .1)][0][[0, 2]]; tall[np.ix_(i, [0, 3])] = at_[0] + (rods[np.ix_(i, [0, 3])] - at_[0]) * 1.18; tall[np.ix_(i, [2, 5])] = at_[1] + (rods[np.ix_(i, [2, 5])] - at_[1]) * 1.18; tall[np.ix_(i, [1, 4])] *= 1.18
        L = shoot(tall, 260, 2, 42); z = L["R"][:, :, 2]; L = TG.placed({**TG.some_of(L, np.flatnonzero(z[:, 1] > .5 * np.hypot(z[:, 0], z[:, 1]))), "names": L["names"], "twin": True}, K); o, x, y = (slides(L, G, zone, none, model(flown), {**K, **x}, "grown", say=quiet, each="grew" not in x) for x in (dict(rise=2.), dict(rise=0.), dict(rise=0., grew=0., swell=0.))); up = o["whole"][TG.LIDAR]["up"]; z, x, y = (v["whole"][TG.LIDAR]["level"] for v in (o, x, y))
        say(f"{clock()} SLIDE, trees that grew by a sixth, looked at from one side ({pc(z['side'], 0)}%): {slid(z)}; held to their height, as it was asked at first, {slid(y)}"); assert z["side"] > .6 and not z["told"] and not x["told"] and y["told"] and z["size"] < .6 * y["size"] and up["v"][2] > .5 and o["crowns_told"] == 0, (z, x, y, up, o["crowns_told"])
        assert k["twice as dense"]["whole"][TG.LIDAR]["level"]["power"][0] < 1, "the one factor is not found"
        o = k["three crowns slid 3.3 ft, each its own way"]; X = [x for x in o["crowns"] if x is not None and "v" in x]; own = _moved(rods, few); part = np.stack([only(own[own[:, 7] == t]).sum(2) for t in range(16)]); hit = [(x, int(part[:, o["lab"] == x["id"]].sum(1).argmax())) for x in X]; right = [t for x, t in hit if x["told"] and t in few and np.linalg.norm(x["v"] + np.array(few[t])) < .45]; wrong = [t for x, t in hit if x["told"] and t not in few]; say(f"    of the crowns slid {len(right)} of 3 are found, each to within 18 in; of the {len(hit) - len([1 for _, t in hit if t in few])} left where they stood {len(wrong)} told to be slid"); assert len(right) >= 2 and len(wrong) <= 1 and o["says"] == "each its own", (right, wrong, o["says"])
        o = main(["slide", *words, *knobs], keep); assert not o["whole"][TG.LIDAR]["level"]["told"] and o["says"] in ("none", "each its own") and json.load(open(f"{d}/who.json"))["ok"], o["says"]
        # A LOT WITH NO TWIN: the walks' photos are all there is, and the live rule is asked beside them all the same
        lone = [f"{d}/photos.npz", f"{d}/grid", "-", f"{d}/lone.json", "--map", "all", f"{d}/light", "--plants", f"{d}/maps", *knobs]; hush = lines.append; o = main(["who", *lone], hush); z = main(["slide", *lone], hush); F = o["F"]; hit = float((F["a"] + F["b"])[np.isin(F["cells"], np.flatnonzero(none_ | ball | tree(6))) & (F["cls"] == WHOLE)].sum() / (F["a"] + F["b"])[F["cls"] == WHOLE].sum()); say(f"{clock()} by three walks' photos alone, no twin: gone {pc(o['sum'][0][CLASS[WHOLE]][0], 0)}% of the phantom light, {pc(hit, 0)}% of it truly; the slide {slid(z['whole'][TG.LIDAR]['level'])}"); assert o["sum"][0][CLASS[WHOLE]][0] > .7 and hit > .9 and "photos" in o["things"][0] and not z["whole"][TG.LIDAR]["level"]["told"] and any(" of 3 walks" in x for x in lines), o["sum"]
        assert all(len(x) < 890 for x in lines) and not any(x_ in y_.lower().split() for x_ in ("north", "south", "east", "west") for y_ in lines), "a line too long for the log, or one that names a direction"
        say(f"tune_phantom: ok ({time.time() - t0:.0f} s)")
    finally:
        shutil.rmtree(d, ignore_errors=True)


# ---------------------------------------------------------------- called by hand or by a workflow

USAGE = "tune_phantom: who | slide <skyframes.npz | gapphotos.npz> <grid dir> <evidence dir, or -> <out.json> --map <name> <light dir> [--twin-map <json>] [--photos <gapphotos.npz>] [--plants <maps dir or plants json>] [--lockbox] [--anyway] [--<knob> <v>] | --selftest"


def main(a, say=print):
    if a[:1] == ["--selftest"]:
        selftest(say); return dict(ok=True)
    rest, maps, K, kv, i, all_ = [], [], {}, {}, 1, {**TG.KNOBS, **TT.KNOBS, **KNOBS}
    while i < len(a):
        if a[i] == "--map" and i + 2 < len(a):
            maps.append((a[i + 1], a[i + 2])); i += 3
        elif a[i] in ("--lockbox", "--anyway"):
            kv[a[i][2:]] = True; i += 1
        elif a[i] in ("--twin-map", "--photos", "--plants") and i + 1 < len(a):
            kv[a[i][2:].replace("-", "_")] = a[i + 1]; i += 2
        elif a[i].startswith("--") and a[i][2:] in all_ and i + 1 < len(a):
            K[a[i][2:]] = type(all_[a[i][2:]])(float(a[i + 1])); i += 2
        elif a[i].startswith("--"):
            print(f"not a word this knows: {a[i]}\n{USAGE}"); sys.exit(1)
        else:
            rest.append(a[i]); i += 1
    if a[:1] in (["who"], ["slide"]) and len(rest) == 4 and len(maps) == 1:
        if a[0] == "slide":
            [kv.pop(x, None) for x in ("photos", "plants")]
        return (who if a[0] == "who" else slide)(*rest, *maps[0], K=K, say=say, **kv)
    print(USAGE); sys.exit(1)


if __name__ == "__main__":
    sys.exit(0 if main(sys.argv[1:]).get("ok") else 1)
