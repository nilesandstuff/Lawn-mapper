#!/usr/bin/env python3
"""HOW MUCH ROOF EDGE STANDS AGAINST THE SKY IN THE WALKS' PHOTOS: A COUNT (core session, 2026-12-25; docs/TWIN-TUNING.md 6.72, step c). The bench only: no map and no live step reads it.

The owner, 2026-12-25: "Basically, ar is good where lidar is weakest, roof edges, and lidar is good where ar is weakest (not near edges)". The depth reaches 16 ft and is a foot out there; a sight line is not. sky_open.py already says which pixels of a photo are sky.
So before anything is built on roof edges: over how many feet of the walls the walks hold themselves does a photo show sky right above the edge, from places enough to say where that edge is?

  python -I scan/tools/eaves.py run <out.json> <made map's folder> --walk <raw walk dir> <photos dir> [--walk ..] [--roofs <grid dir> <dir of light-roofs.f32>] [--twin <clean.npz> <twin-map.json>] [--evidence <grid dir> <evidence dir>] [--lockbox] [--stands <walk>] [--<knob> <v>]
  python -I scan/tools/eaves.py --selftest [quick]
      <made map's folder>: structures.json (the solid squares and how high the walks themselves saw them) and lidar-built.json (its ground alone, to set the walks' heights by, as sky_open.py does). out.json is PRIVATE: it says where each wall and line is.
      The log holds counts, feet and inches: no place, no direction, no way anything lies off.

THE WALLS ASKED. ARCore's wall planes (planes.json, each where the laying has the moment nearest it) and the rims of the made map's solid squares that the walks saw themselves (structures.json seenTops; nothing of the lidar's). 6.5 ft tall or more over the WALKS' own ground, 3 ft long or more. What lies on one line within a foot is one wall.
  EACH FOOT OF EDGE IS COUNTED ONCE. The walks may hold one wall as two lines more than a foot apart, and both find the same eave, which hangs up to 3.6 ft out: feet whose edge lies within 2.5 ft of one another in how far out and how high, half a foot along, and faces the same way, are one foot. The null and the lines are counted the same way.
WHOSE EDGE IT IS. ARCore calls a hedge or a fence a wall too, and its top stands against the sky more cleanly than a roof does (made-up lots with no house: 90 ft found, all of it on hedges). So each foot of wall says what the walks' OWN LABELS call it (the yard labeller's grids beside the photos, the phone's own where there is none: more than half of what is named at 4 heights of it, near looks before far):
  a building | a plant or a tree | a fence | no name but the map's solid the walks saw | no name. Nothing is dropped: all are printed, and ONLY A BUILDING'S EDGE IS CALLED ROOF EDGE and goes into the rule. Whether the lidar has a roof there, or the twin a gutter, is printed beside as a word and counts nothing out.

WHAT IS ASKED OF A PHOTO, FIXED BEFORE ANY LINE IS KNOWN: for each foot of wall and each photo of a LAID stretch within 60 ft of its open side, the column of picture that goes straight up over that foot, when the picture holds it from 1.5 ft under the wall's known top to 1.5 ft over it. The skyline there is the LOWEST sky in it (half a degree of it, unbroken), and it is one of:
  the photo's sky not read | no sky over it | sky well below the edge (nothing stands there, or something pale was taken for sky) | sky at the edge | something above (a tree, a higher roof behind, the wall's own upper part that the walks never saw).
  Photos of stretches the laying left where they stood are NOT TOLD: they are counted and not asked.

1. THE COUNT. A skyline seen from one place is one line through (how far out, how high); an edge that hangs over the wall is where lines of different steepness cross. A foot HAS AN EDGE when looks of two walks, or of two times of one walk 10 s apart, cross at one place, 6 in in to 3.6 ft out; when they pin how far out to a foot (sd); and when no more than one in three looks goes
  through it (sky seen lower than the edge allows). Told apart: within 1.5 ft of the wall's known top; 1.5 to 13 ft over it (the walks held only the lower part of the wall: or it is a tree's); and feet with sky at the edge from looks all of one steepness, which cannot say how far out it is.
  EAVE LOOKS are those whose skyline is the edge; RIDGE LOOKS those whose skyline stands behind and above it as a roof's would (a slope of up to 12 in 12 over up to 25 ft). By how far the photo was: under 15, 15 to 30, 30 to 60 ft.
  THE NULL: the same walls moved 3, 4.5 and 6 ft in and out, and up. What is found there is what this finds where no edge is (of the buildings' walls apart; it cannot tell a hedge from a house, the labels do).
2. ONE LEVEL LINE A WALL, by vote: every column over the wall, each stretch of a walk with one vote at most, over how far out and how high; a column that sees sky lower than a line allows votes against it. Level and along the wall is a guess and no rule: a gable's edge, a stepped roof and a wall that is not straight are missed here, not bent.
JUDGES: (i) A WALK LEFT OUT: the line is made of the others, and the walk's own columns say how far off it is. Which columns: all from where the wall's known top is seen at 1 in 2 or steeper (nearer, the eave is the skyline of any roof up to 6 in 12). Those with no sky, or whose sky lies more than 3 ft from the line and from the rival both, are shares of their own, and sky under the line speaks against it (the rule, 2).
      Walls that are a building are judged; the others are told beside.
  (ii) THE TWIN'S GUTTERS (tune_clean.py; the second lot), in place and height. (iii) THE RIVAL: the lidar's roof by its planes (roofs.mjs, not the shade map's cubes), on the very same columns, and at the very same gutters. A lidar roof throws nothing away and moves nothing: where it has none, that is said. (iv) lines the twin saw empty air at.

MADE-UP HOUSES (--selftest): five of one storey and two, gables and hips, eaves of 0.7 to 2.3 ft, bare trees, some right behind the roofs; five walks; planes that stop short of the wall's top and stand 3.5 in (sd) off it; labels wrong about every wall in one photo of ten; a wall that is not there, and a hedge. The cameras of a whole walk out together, planes and all, and each photo by itself by a third of a degree.
  Also: a lot with no house and five hedges of 7 to 8.5 ft; every wall held twice, 14 and 20 in apart; every line raised 4 ft.
WHAT IT REACHES THERE, SO WHAT MAY BE ASKED OF IT (--table 6, six yards; feet are a yard's mean, each foot of edge once; inches at 50 / 80%):
    | the walks | ft of building wall asked, of true edge over it, that could be told | found on buildings, of all found | found on a true edge, feet of true edge by the truth | on the buildings' walls moved 4.5-6 ft: in or out / up | the count by the rule, yards | high, in | out, in | gutters with a line, of 14 | their height, in | their place, in | a walk left out, in | the true roof in half-metre squares on the same columns, in |
    | ordinary walks, cameras right | 380, 353, 114 | 52 of 52 | 52, 52 | 10 / 3 | 2 passes, 4 thin | 3.7 / 8.5 | 4.2 / 11.2 | 2.3 | 3.8 / 5.9 | 3.9 / 5.8 | 1.6 / 2.0 | 3.5 / 6.3 |
    | ordinary walks, a walk 4 in out | 380, 354, 135 | 45 of 45 | 45, 45 | 7 / 1 | 1 closed, 3 passes, 2 thin | 5.0 / 9.3 | 4.5 / 11.7 | 2.2 | 4.4 / 5.7 | 3.8 / 4.9 | 5.6 / 5.6 | 4.3 / 8.9 |
    | ordinary walks, a walk 8 in out | 377, 352, 162 | 40 of 40 | 40, 40 | 6 / 1 | 3 passes, 3 thin | 6.7 / 12.2 | 7.2 / 15.2 | 2.2 | 5.8 / 7.2 | 9.0 / 10.6 | 7.3 / 8.1 | 4.5 / 5.8 |
    | ordinary walks, each photo 3 ft out by itself | 383, 354, 233 | 3 of 3 | 3, 3 | 3 / 0 | 6 closed | 26.6 / 70.3 | 16.4 / 17.2 | 0.0 | - | - | 7.2 / 7.2 | 39.0 / 39.0 |
    | half of it along the walls, tipped up, cameras right | 394, 363, 152 | 94 of 94 | 94, 94 | 6 / 6 | 5 passes, 1 thin | 4.2 / 9.8 | 3.9 / 11.3 | 3.2 | 2.6 / 4.6 | 2.1 / 4.7 | 1.7 / 3.5 | 3.9 / 8.0 |
    | half of it along the walls, tipped up, a walk 4 in out | 393, 362, 176 | 87 of 88 | 88, 88 | 7 / 6 | 5 passes, 1 thin | 5.3 / 11.1 | 5.9 / 13.9 | 3.3 | 4.8 / 7.6 | 6.8 / 13.3 | 5.7 / 6.0 | 5.7 / 9.1 |
    | half of it along the walls, tipped up, a walk 8 in out | 388, 358, 194 | 61 of 61 | 61, 61 | 6 / 3 | 5 passes, 1 thin | 6.0 / 12.0 | 7.7 / 17.5 | 2.3 | 3.6 / 3.7 | 6.8 / 9.6 | 3.9 / 8.4 | 7.7 / 11.2 |
    | half of it along the walls, tipped up, each photo 3 ft out by itself | 392, 362, 242 | 3 of 3 | 3, 3 | 2 / 1 | 6 closed | 15.4 / 22.0 | 14.2 / 17.6 | 0.0 | - | - | - | - |
    | ordinary walks, a walk 4 in out, planes 1 in off | 380, 354, 136 | 46 of 46 | 46, 46 | 7 / 1 | 3 passes, 3 thin | 4.8 / 8.7 | 3.9 / 11.1 | 2.3 | 4.5 / 7.3 | 3.8 / 11.1 | 4.8 / 4.9 | 4.5 / 5.6 |
    | ordinary walks, a walk 4 in out, planes 7 in off | 380, 354, 145 | 57 of 57 | 57, 57 | 9 / 2 | 4 passes, 2 thin | 5.2 / 9.0 | 4.5 / 12.8 | 2.5 | 4.3 / 4.8 | 3.8 / 6.9 | 5.1 / 5.8 | 5.3 / 8.5 |
    | half of it along the walls, tipped up, a walk 4 in out, planes 1 in off | 392, 362, 175 | 86 of 87 | 87, 87 | 7 / 4 | 6 passes | 5.2 / 10.2 | 5.8 / 12.8 | 3.2 | 4.2 / 6.6 | 6.8 / 11.6 | 3.5 / 5.6 | 5.7 / 9.5 |
    | half of it along the walls, tipped up, a walk 4 in out, planes 7 in off | 392, 363, 178 | 90 of 91 | 91, 91 | 7 / 6 | 6 passes | 4.9 / 10.5 | 5.7 / 13.6 | 3.0 | 2.4 / 5.5 | 3.3 / 7.8 | 5.7 / 6.0 | 5.4 / 10.3 |
    | NO HOUSE, hedges; half of it along them, cameras right | 1, 0, 0 | 0 of 90 | 0, 0 | 0 / 0 | 6 closed | - | - | 0.0 | - | - | - | - |
  So: of some 350 ft of edge an ordinary set of walks could tell some 115 to 160 and tells 40 to 57; the rest is never the skyline from two places of different steepness (over a one-storey eave the roof behind is, from 10 to 15 ft on). Walks along the walls with the phone tipped up tell twice as much.
  A 370 ft yard walked the ordinary way lies between "thin" and "passes" by the rule below, so "thin" there says how it was walked. A moved wall finds a sixth of what a true one does, part of it the wall's own eave from 4.5 ft further in. A walk 8 in out costs a third of the count and widens the error by half; photos wrong each by itself find nothing.
  How far planes stand off their wall (1 to 7 in) changes little. The left-out and gutter figures rest on 2 or 3 lines a yard and are rough: they show what may be asked, not what will be got.

THE PASS RULE, written on 2026-12-25 before any real run, mended the same day after an attack on it and still before any. Each lot by itself; the log says each answer:
  1. THE COUNT is of edge ON BUILDINGS by the walks' own labels, each foot once, less the mean of the same walls moved 4.5 and 6 ft in and out. PASSES: 40 ft or more, and that mean no more than a third of what was found, and what was found at least 1 ft in 10 of the building wall asked. CLOSED: under 15 ft, or the mean over half of it. Between: THIN, which is no pass:
     it says these walks cannot tell and that one along the walls with the phone tipped up could; no rule is loosened for it. BOTH LOTS CLOSED: closed, no roof edge is made of the sky. No wall named by the labels: NOT TOLD.
  2. THE LINE, a walk left out, on walls that are a building. NOT TOLD, which is no pass, with under 200 columns judged, 3 walls or 3 walks; with less than half of its columns judged (it speaks of a chosen few); or with under 100 columns that have a roof of the lidar's to be nearer than. FAILS with sky 3 ft and more BELOW the line in more than 1 of 5 columns (the sign of a line too high).
     PASSES at 6 in (50%) and 12 in (80%) off, on the lot whose walks tie within 2 in; 10 and 15 in on the one whose ties are 6 and 29 in; AND 25% nearer at 80% than the lidar's roof by its planes on the same columns.
  3. THE TWIN'S GUTTERS (3 of them and 40 ft, else NOT TOLD): 6 and 10 in for the height, 8 and 12 in for the place, at 50 and 80%; and lines in the twin's empty air 1 ft in 10 or fewer.
  4. HOW HIGH, HOW FAR OUT AND THE RIDGE are told apart: height may pass where place does not (then only height is worth building on). RIDGE LOOKS are a count: nothing here says where a ridge is.
  Passing changes no map. It says a step that sets a roof's edge by the sky is worth designing; failing 2 or 3 with 1 passed says the edge is seen and the walks' places are not good enough to use it.
"""
import base64
import json
import math
import os
import re
import sys
import time
import zlib

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sky_open as SO  # noqa: E402

IN, FT = 39.3701, 3.28084
KNOBS = dict(
    tall=1.98, long=.9,                         # m: a wall is this tall over the ground (6.5 ft) and this long
    solid=20,                                   # squares (sq ft) a piece of the map's solid wants before its rim is asked
    one=.3, bend=10.,                           # what stands within so many m of a wall's line and turns no more than so many degrees from it is that wall seen again (bends further, or farther off: a wall of its own)
    reach=1.1, inner=.15,                       # m: an edge hangs so far out of its wall at the most (3.6 ft, as tune_clean.py eave_seeds), and may lie so far behind it (the wall's own place is inches out)
    around=.46, over=4.,                      # m: an edge within this of the wall's known top is AT it (1.5 ft); up to so much over it, the wall's upper part was not held (13 ft)
    far=18.3, askew=60.,                        # m level to the farthest look (60 ft); degrees off square-on past which a column over one foot of the wall is over another foot of the eave
    run=.5,                                     # degrees of unbroken sky that make a skyline
    apart=10.,                                  # s between two looks of one walk that count as two
    off=.07, aim=.3,                            # a look agrees with a place when its line passes within this many m, and degrees at its distance, of it
    steady=.7,                                  # of the looks at least as steep, the share that must see the edge too
    pin=.3, against=.34,                        # m (sd) to which looks must say how far out; of the looks that agree, how many may see sky lower than the edge allows
    steep=.5,                                   # rise over run from the camera to the wall's known top at which the eave is taken for the skyline (6 in 12)
    miss=.92,                                   # m from line and rival both: the look says something else (3 ft)
    least=3,                                    # ft of wall that must hold a line
    alike=.76, step=.17,                        # m: an edge another wall has told already lies within so much of it in how far out and how high (2.5 ft), and so near it along (half a foot): each foot of edge is counted once
    lens=SO.KNOBS["lens"], jobs=4)
RULE = dict(net=40, thin=15, null=1 / 3, share=.1, columns=200, walls=3, walks=3, rival=100)      # the pass rule's numbers (above)
# what a wall is by the walks' own labels: the yard labeller's names (the owner's kinds; "wall" is masonry), and the phone's own (ARCore: 2 building, 3 tree, 7 structure: fences and posts)
GROUP = {**dict.fromkeys(("building", "house", "shed", "wall", "window", "other solid"), 1), **dict.fromkeys(("plant", "shrub", "tree", "evergreen", "tree or evergreen"), 2), "fence": 3}
PHONE = {2: 1, 3: 2, 7: 3}
# what may stand over a building's edge in the picture (the owner, 2026-12-27: not always sky): the same labels, told finer. Told beside the count and in no rule
OVER = {**dict.fromkeys(("building", "house", "shed", "wall", "window", "other solid"), 1), **dict.fromkeys(("plant", "shrub", "tree", "evergreen", "tree or evergreen"), 2), "fence": 3, "sky": 4, **dict.fromkeys(("grass", "mulch", "bare ground", "gravel", "concrete", "blacktop", "pavers", "paving", "snow", "deck"), 5)}
OVER_PHONE = {1: 4, 2: 1, 3: 2, 4: 5, 5: 5, 6: 5, 7: 3}
OVER_SAID = {4: "sky", 2: "a plant or a tree", 5: "the ground", 3: "a fence", 0: "no name", 1: "building to the picture's end"}
STANDS = set()                                  # walks not laid that are asked all the same (--stands <walk>): the reference put them, and photo ties no placing of theirs ever saw say how near they stand (docs/TWIN-TUNING.md 6.80 B)
WORDS = {1: "a building", 2: "a plant or a tree", 3: "a fence", 4: "no name, the map's solid by the walks", 0: "no name"}
NOT, UNREAD, NOSKY, BELOW, AT, ABOVE = range(6)
WHY = {UNREAD: "the photo's sky not read", NOSKY: "no sky over it", BELOW: "sky well below the edge", AT: "sky at the edge", ABOVE: "something above it"}
BANDS = ((0, 15), (15, 30), (30, 60))
cuts = lambda v, q=(50, 80), d=1: " / ".join(f"{x:.{d}f}" for x in np.percentile(np.asarray(v, float), q)) if len(v) else "-"  # noqa: E731
pc = lambda a, b: f"{100 * a / b:.0f}%" if b else "-"  # noqa: E731


# ---------------------------------------------------------------- what the walks hold: walls, photos

def laid_at(raw, t):
    """Whether the laying moved the walk at these times (walk_graph.py windows: a part it left keeps the old placing, and its windows say no sd). -> bool (n,)"""
    try:
        o = json.load(open(os.path.join(raw, "onref.json")))
    except (OSError, ValueError):
        return np.zeros(len(t), bool)
    if STANDS and o.get("by") == "the reference" and re.search(r"(\d+)/?$", raw) and re.search(r"(\d+)/?$", raw).group(1) in STANDS:
        return stands_at(raw, o.get("windows") or [], np.asarray(t, float))
    w = [x for x in o.get("windows") or [] if x.get("t") is not None]
    if o.get("by") != "the walks together" or o.get("out") or o.get("refused") or not w:
        return np.zeros(len(t), bool)
    at, ok = np.array([x["t"] for x in w], float), np.array([x.get("sd") is not None for x in w]); return ok[np.abs(np.asarray(t, float)[:, None] - at).argmin(1)]


def stands_at(raw, windows, t):
    """The same of a walk the REFERENCE put (its windows say how far walked, not when): whether the stretch nearest matched the reference itself. One carried on from a neighbour says sd null, one out of reach none"""
    import tune_lag as TL
    w = [x for x in windows if x.get("c") is not None]; tr = [np.fromfile(p, "<f4")[:os.path.getsize(p) // 40 * 10].reshape(-1, 10) for p in TL._parts(raw, "track", "bin")]; tr = np.concatenate(tr).astype(float) if tr else np.zeros((0, 10)); tr = tr[np.isfinite(tr[:, :2]).all(1)]
    if not w or not len(tr):
        return np.zeros(len(t), bool)
    c, ok = np.array([x["c"] for x in w], float), np.array([not x.get("none") and x.get("sd", 0) is not None for x in w]); o = np.argsort(tr[:, 0]); return ok[np.abs(np.interp(t, tr[o, 0], tr[o, 1])[:, None] - c).argmin(1)]


def planes_of(raw, up, who, K):
    """ARCore's wall planes of a walk on the map, in the lidar's metres, a sample a foot: [dict(p (n,2), top (n,), src 1, walk)], how many it has, and how many of a stretch that was not laid"""
    import tune_lag as TL
    import walk_graph as WG
    try:
        P = json.load(open(os.path.join(raw, "planes.json")))
    except (OSError, ValueError):
        return [], 0, 0
    if P.get("moved"):
        raise ValueError("planes moved on to the map already: the walk as the phone sent it is wanted")
    tr = [np.fromfile(p, "<f4")[:os.path.getsize(p) // 40 * 10].reshape(-1, 10) for p in TL._parts(raw, "track", "bin")]; tr = np.concatenate(tr).astype(float) if tr else np.zeros((0, 10)); tr = tr[np.isfinite(tr[:, :5]).all(1)]; out, n, left = [], 0, 0
    for pl in P.get("planes") or []:
        q = np.asarray(pl[3], float) if len(pl) > 3 and pl[1] == 2 and len(pl[3]) >= 9 else None
        if q is None or not np.isfinite(q).all() or not len(tr):
            continue
        q = q[:len(q) // 3 * 3].reshape(-1, 3); n += 1; k = int(np.argmin(np.hypot(tr[:, 2] - q[:, 0].mean(), tr[:, 4] - q[:, 2].mean())))      # (a plane has no moment of its own: the track's nearest, as twin-onref.mjs)
        if not laid_at(raw, tr[k:k + 1, 0])[0]:
            left += 1; continue
        W = dict(raw=raw); M = WG.today(W, tr[k:k + 1, 1])[0]; z = WG.heights(W, tr[k:k + 1, 1]); z = 0. if z is None else float(z[0])
        if not np.isfinite(M).all():
            left += 1; continue
        c, s = math.cos(M[0]) * M[3], math.sin(M[0]) * M[3]; e, no, h = c * q[:, 0] + s * q[:, 2] + M[1], s * q[:, 0] - c * q[:, 2] + M[2], q[:, 1] * M[3] + z + up; a = plank(np.stack([e, no], 1), h)
        if a is not None:                       # (open: the side the walk went by on)
            out.append(dict(a, src=1, walk=who, open=np.array([c * tr[k, 2] + s * tr[k, 4] + M[1], s * tr[k, 2] - c * tr[k, 4] + M[2]]) - a["p"].mean(0)))
    return out, n, left


def plank(p, h):
    """An upright outline -> its line, a sample a foot, and how high it reaches over each"""
    m = p.mean(0); t = np.linalg.svd(p - m)[2][0]; u = (p - m) @ t; n = int((u.max() - u.min()) * FT)
    if n < 1:
        return None
    at = u.min() + (np.arange(n) + .5) * (u.max() - u.min()) / n; top = np.full(n, -np.inf)
    for i in range(len(u)):
        j = (i + 1) % len(u); a, b = sorted(((u[i], h[i]), (u[j], h[j]))); k = (at >= a[0]) & (at <= b[0])
        if b[0] > a[0]:
            top[k] = np.maximum(top[k], np.interp(at[k], [a[0], b[0]], [a[1], b[1]]))
    k = np.isfinite(top); return dict(p=m + at[k, None] * t, top=top[k], t=t) if k.any() else None


def rims_of(made, ground, K):
    """The rims of the made map's solid squares, as straight lines: [dict(p, top, t, src 2, walk -1)], sq ft of solid, and of it seen by the walks themselves. Only squares the walks saw stand (seenTops), as high as they saw them"""
    from scipy import ndimage
    S = json.load(open(os.path.join(made, "structures.json"))); cm = S.get("cellM") or SO.SQ_M; dec = lambda k: np.frombuffer(zlib.decompress(base64.b64decode(S[k])), np.uint8).reshape(S["h"], S["w"]); solid = dec("kinds") == 4  # noqa: E731
    if "seenTops" not in S:
        return [], int(solid.sum()), None, None
    seen = dec("seenTops") * .1; lab, n = ndimage.label(solid, np.ones((3, 3))); big = np.bincount(lab.ravel()) >= K["solid"]; big[0] = False; body = np.pad(big[lab], 1); rim = (body & ~ndimage.binary_erosion(body))[1:-1, 1:-1] & (seen > 0); out = []
    for i in np.flatnonzero(big):
        r, c = np.nonzero(rim & (lab == i)); p = np.stack([(S["i0"] + c + .5) * cm, (S["j0"] + r + .5) * cm], 1); h = seen[r, c]; g = ground(p)
        for x in straight(p, h + g, cm, K):     # (open: the side with fewer solid squares beside it)
            v, n = np.array([-x["t"][1], x["t"][0]]), []
            for q in (1.5 * cm, -1.5 * cm):
                y = np.floor((x["p"] + q * v) / cm).astype(int) - [S["i0"], S["j0"]]; ok = ((y >= 0) & (y < [S["w"], S["h"]])).all(1); n.append(solid[y[ok, 1], y[ok, 0]].sum())
            out.append(dict(x, src=2, walk=-1, open=v * float(n[1] - n[0])))
    by = ndimage.binary_dilation(solid & (seen > 0), np.ones((3, 3)), 2)

    def stood(q):                               # (whether a solid square the walks saw stands within 2 ft)
        y = np.floor(np.asarray(q) / cm).astype(int) - [S["i0"], S["j0"]]; ok = ((y >= 0) & (y < [S["w"], S["h"]])).all(1); v = np.zeros(len(y), bool); v[ok] = by[y[ok, 1], y[ok, 0]]; return v
    return out, int(solid.sum()), int((solid & (seen > 0)).sum()), stood


def straight(p, h, cm, K):
    """Rim squares -> the straight runs in them, the longest first (a square belongs to one)"""
    out, free = [], np.arange(len(p))
    while len(free) * cm >= K["long"] and len(out) < 60:
        q = p[free]; best, most = None, 0
        for i in range(0, len(q), max(1, len(q) // 60)):
            d = np.hypot(*(q - q[i]).T); J = np.flatnonzero((d > 3 * cm) & (d < 14 * cm))
            for j in J[:: max(1, len(J) // 12)]:
                t = (q[j] - q[i]) / d[j]; r = q - q[i]; k = np.flatnonzero(np.abs(r[:, 0] * t[1] - r[:, 1] * t[0]) < .75 * cm); u = r[k] @ t; o = np.argsort(u); g = np.flatnonzero(np.diff(u[o]) > 2.6 * cm); a = np.r_[0, g + 1]; b = np.r_[g + 1, len(o)]; m = int(np.argmax(b - a))
                if b[m] - a[m] > most:
                    most, best = b[m] - a[m], k[o[a[m]:b[m]]]
        if best is None or most * cm < K["long"]:
            break
        x = q[best]; m = x.mean(0); t = np.linalg.svd(x - m)[2][0]; u = (x - m) @ t; o = np.argsort(u); out.append(dict(p=m + u[o, None] * t, top=h[free[best]][o], t=t)); free = np.delete(free, best)
    return out


def walls_of(S, ground, K):
    """Pieces of wall -> the walls, each line once, a sample a foot: dict of arrays by foot (Q, T: along it, N: out of its open side, by most of its pieces' word, top, low: the ground, src bits, wall, word: what it is, not known yet), the longest wall first"""
    S = [s for s in S if len(s["p"]) >= 2 or s["src"] == 2]; S.sort(key=lambda s: -np.ptp((s["p"] - s["p"][0]) @ s["t"])); free = list(range(len(S))); Q, T, N, top, src, wall, low = [], [], [], [], [], [], []; w = 0
    while free:
        b = S[free.pop(0)]; m, t = b["p"].mean(0), b["t"]; n = np.array([-t[1], t[0]]); mine = [b]; new = True
        while new:                              # (what lies on its line and touches what is there already, till nothing more does)
            new = False; u = np.concatenate([(x["p"] - m) @ t for x in mine]); lo, hi = u.min() - 1., u.max() + 1.
            for i in list(free):
                s = S[i]; v = (s["p"] - m) @ t
                if abs(s["t"] @ t) > math.cos(math.radians(K["bend"])) and np.abs((s["p"] - m) @ n).max() <= K["one"] and v.max() > lo and v.min() < hi:
                    mine.append(s); free.remove(i); new = True
        u = np.concatenate([(x["p"] - m) @ t for x in mine]); o = np.concatenate([(x["p"] - m) @ n for x in mine]); h = np.concatenate([x["top"] for x in mine]); b_ = np.concatenate([np.full(len(x["p"]), x["src"]) for x in mine]); k = np.floor((u - u.min()) * FT + 1e-6).astype(int); at = m + np.median(o) * n; L = len(Q); n = n if sum(len(x["p"]) * np.sign(x["open"] @ n) for x in mine) >= 0 else -n
        for f in np.unique(k):
            a = k == f; q = at + (u.min() + (f + .5) / FT) * t; g = ground(q[None])[0]
            if not (h[a].max() - g < K["tall"]):                        # (no ground known: kept)
                Q.append(q); T.append(t); N.append(n); top.append(h[a].max()); src.append(int(np.bitwise_or.reduce(b_[a]))); wall.append(w); low.append(g if np.isfinite(g) else h[a].max() - K["tall"])
        if (len(Q) - L) / FT < K["long"]:
            del Q[L:], T[L:], N[L:], top[L:], src[L:], wall[L:], low[L:]
        else:
            w += 1
    return dict(Q=np.array(Q).reshape(-1, 2), T=np.array(T).reshape(-1, 2), N=np.array(N).reshape(-1, 2), top=np.array(top, float), src=np.array(src, int), wall=np.array(wall, int), low=np.array(low, float), word=np.zeros(len(Q), int))


def grounds(E, N, H):
    """The walks' own ground -> (n, 2) -> metres: the middle of the 2 ft squares within 5 ft (the nearest within 16 ft where there is none; nan farther)"""
    from scipy.spatial import cKDTree
    ij, z = SO.squares_of(E, N, H); q = (ij + .5) * SO.SQ_M; tree = cKDTree(q)

    def at(p):
        p = np.asarray(p, float).reshape(-1, 2); d, i = tree.query(p); out = np.where(d < 5, z[i], np.nan)
        for k, near in enumerate(tree.query_ball_point(p, 1.5)):
            if near:
                out[k] = np.median(z[near])
        return out
    return at


def names_in(stem, kinds, group=GROUP, phone=PHONE):
    """The label grid of one photo -> (ny, nx) u8: 1 building, 2 plant or tree, 3 fence, 0 the rest (or as OVER has them); None: it has none. The yard labeller's before the phone's"""
    for ext, to in ((".yk", {i: group[k] for i, k in enumerate(kinds) if k in group} if kinds else None), (".sem", phone)):
        if to is not None and os.path.exists(stem + ext):
            b = np.fromfile(stem + ext, np.uint8)
            if len(b) >= 4:
                nx, ny = int(b[0]) | int(b[1]) << 8, int(b[2]) | int(b[3]) << 8
                if nx >= 8 and ny >= 8 and len(b) >= 4 + nx * ny:
                    lut = np.zeros(256, np.uint8); lut[list(to)] = list(to.values()); return lut[b[4:4 + nx * ny].reshape(ny, nx)]
    return None


def looks_of(walks, ground, K, say, t0):
    """The laid walks' photos through sky_open.gather, unchanged -> the looks (dict of arrays; sky: where in px its hole map lies, -1 none), and by walk how much its heights were raised (a walk that is not in it was left out)"""
    seen, real, near, up = [], SO.cameras, SO.near_points, {}; S = dict(SO.KNOBS, jobs=K["jobs"], lens=K["lens"])

    def cameras(*a):                            # (gather says neither which photo a sky is of nor whose: the cameras it was given say both; as tune_gap.py photos)
        W = real(*a); seen.append((a[0], a[1], W)); return W

    def points(raw, off, k):                    # (asked once for each walk it keeps, with how much its heights were raised)
        up[raw] = off; return near(raw, off, k)
    SO.cameras, SO.near_points = cameras, points
    try:
        P = SO.gather(walks, ground, S, lambda x: say(re.sub(r"walk \S+:", lambda _: f"walk {len(seen)}:", x)), t0)
    finally:
        SO.cameras, SO.near_points = real, near
    has = {np.asarray(p[0]).tobytes() + np.asarray(p[1]).tobytes(): p[5] for p in P}; rows, px, off, said = [], [], 0, [0, 0]; labs, fine, loff = [], [], 0
    for w, (raw, photos, W) in enumerate(seen):
        if raw not in up:
            continue
        kinds = None
        for d in (photos, raw):
            f = os.path.join(d, "yard-kinds.json")
            if kinds is None and os.path.exists(f):
                kinds = json.load(open(f)); kinds = kinds.get("kinds") if isinstance(kinds, dict) else kinds
        ok = laid_at(raw, W["t"]); said[0] += len(ok); said[1] += int((~ok).sum())
        for i in np.flatnonzero(ok):
            h = has.get(W["C"][i].tobytes() + W["R"][i].tobytes()); b = names_in(W["files"][i].rsplit(".", 1)[0], kinds); rows.append((W["C"][i], W["R"][i], W["F"][i], W["WH"][i], w, W["t"][i], off if h is not None else -1, h.shape if h is not None else (0, 0), loff if b is not None else -1, b.shape if b is not None else (0, 0)))
            if b is not None:
                labs.append(b.ravel()); fine.append(names_in(W["files"][i].rsplit(".", 1)[0], kinds, OVER, OVER_PHONE).ravel()); loff += b.size
            if h is not None:
                px.append(h.ravel()); off += h.size
    return dict(pack(rows, px, labs), over=np.concatenate(fine) if fine else np.zeros(1, np.uint8)), up, said


def pack(rows, px, labs):
    a = lambda i, t=float: np.array([r[i] for r in rows], t)  # noqa: E731
    if not rows:
        return dict(C=np.zeros((0, 3)))
    o = np.lexsort((a(5), a(4))); rows = [rows[i] for i in o]; return dict(C=a(0), R=a(1), F=a(2), WH=a(3), walk=a(4, np.int64), t=a(5), sky=a(6, np.int64), size=a(7, np.int64).reshape(-1, 2), px=np.concatenate(px) if px else np.zeros(1, np.uint8), lab=a(8, np.int64), lsize=a(9, np.int64).reshape(-1, 2), lpx=np.concatenate(labs) if labs else np.zeros(1, np.uint8))


# ---------------------------------------------------------------- asked

_K = {}


def kernels():
    if _K:
        return _K
    from numba import njit, prange

    @njit(cache=False)
    def seen_at(C, R, F, WH, vx, vy, vz):
        z = R[0, 2] * vx + R[1, 2] * vy + R[2, 2] * vz
        if z < 1e-3:
            return False, 0., 0.
        u = F[0] * (R[0, 0] * vx + R[1, 0] * vy + R[2, 0] * vz) / z + F[2]; v = F[1] * (R[0, 1] * vx + R[1, 1] * vy + R[2, 1] * vz) / z + F[3]; return 0 <= u < WH[0] and 0 <= v < WH[1], u, v

    @njit(parallel=True, cache=False)
    def ask(Q, N, top, C, R, F, WH, sky, size, px, reach, inner, around, far, askew, run, st, G):
        """The skyline in the column of each photo over each foot. st: which case; G: its steepness, metres up for a metre toward the wall (square to it); where no sky came, how steeply the picture ends"""
        low, lowest = math.radians(2.05), math.radians(2.6)                    # (sky_open.py takes away what lies under 2 degrees: a sky that begins there has nothing before it)
        for i in prange(len(Q)):
            for k in range(len(C)):
                x, y = C[k, 0] - Q[i, 0], C[k, 1] - Q[i, 1]; D = x * N[i, 0] + y * N[i, 1]
                if D <= reach + .2 or D > far:
                    continue
                q = math.hypot(x, y) / D
                if q > askew:
                    continue
                vx, vy = -x / D, -y / D; a, b = top[i] - around - C[k, 2], top[i] + around - C[k, 2]; lo, hi = min(a / (D + inner), a / (D - reach)), max(b / (D + inner), b / (D - reach)); e0, e1 = max(math.atan(lo / q), low), math.atan(hi / q) + run + .002
                if math.atan(hi / q) <= lowest or not (seen_at(C[k], R[k], F[k], WH[k], vx, vy, math.tan(e0) * q)[0] and seen_at(C[k], R[k], F[k], WH[k], vx, vy, math.tan(e1) * q)[0]):
                    continue
                if sky[k] < 0:
                    st[i, k] = 1; continue
                h, w = size[k, 0], size[k, 1]; step = .5 * WH[k, 0] / w / F[k, 0]; e, since, st[i, k] = low, -1., 2
                while e < 1.45:
                    ok, u, v = seen_at(C[k], R[k], F[k], WH[k], vx, vy, math.tan(e) * q)
                    if not ok:
                        if e >= e0:
                            break
                        e += step; continue
                    if since < 0:
                        G[i, k] = math.tan(e) * q                             # (no sky yet: how far up it was followed)
                    if px[sky[k] + min(int(v * h / WH[k, 1]), h - 1) * w + min(int(u * w / WH[k, 0]), w - 1)] > 0:
                        if since < 0:
                            since = e
                        if e - since >= run:
                            g = math.tan(since - .5 * step) * q; G[i, k] = g; h0, h1 = C[k, 2] + g * (D - reach), C[k, 2] + g * (D + inner)
                            st[i, k] = 3 if since <= lowest or max(h0, h1) < top[i] - around else 5 if min(h0, h1) > top[i] + around else 4; break
                    else:
                        since = -1.
                    e += step

    @njit(parallel=True, cache=False)
    def names(Q, N, top, low, C, R, F, WH, lab, size, px, far, askew, A):
        """What the label grids say at each foot of wall, at 4 heights of it: A (feet, 4) by group, a near look before a far one (less stands between)"""
        for i in prange(len(Q)):
            for k in range(len(C)):
                x, y = C[k, 0] - Q[i, 0], C[k, 1] - Q[i, 1]; D = x * N[i, 0] + y * N[i, 1]
                if lab[k] < 0 or D < .5 or D > far or math.hypot(x, y) > askew * D:
                    continue
                for a in (.4, .55, .7, .85):
                    ok, u, v = seen_at(C[k], R[k], F[k], WH[k], -x, -y, low[i] + a * (top[i] - low[i]) - C[k, 2])
                    if ok:
                        h, w = size[k, 0], size[k, 1]; A[i, px[lab[k] + min(int(v * h / WH[k, 1]), h - 1) * w + min(int(u * w / WH[k, 0]), w - 1)]] += 1 / max(D, 2.) ** 2

    @njit(parallel=True, cache=False)
    def over(Q, N, top, low, C, R, F, WH, lab, size, px, st, first):
        """What the labels have first over the building, going up each asked look's column from the middle of the wall: first (feet, photos), a name of OVER; 9: that place of the wall is not named a building in that picture, or it has no labels"""
        for i in prange(len(Q)):
            for k in range(len(C)):
                if st[i, k] == 0:
                    continue
                first[i, k] = 9
                x, y = C[k, 0] - Q[i, 0], C[k, 1] - Q[i, 1]; D = math.hypot(x, y)
                if lab[k] < 0 or D < .5:
                    continue
                h, w = size[k, 0], size[k, 1]; step = .5 * WH[k, 1] / h / F[k, 1]; e = math.atan2(low[i] + .55 * (top[i] - low[i]) - C[k, 2], D); was, held, began = -1, 0, False
                while e < 1.45:
                    ok, u, v = seen_at(C[k], R[k], F[k], WH[k], -x, -y, D * math.tan(e))
                    if not ok:
                        break
                    q = px[lab[k] + min(int(v * h / WH[k, 1]), h - 1) * w + min(int(u * w / WH[k, 0]), w - 1)]
                    if not began:
                        if q != 1:
                            break
                        began = True
                    held = held + 1 if q == was else 1; was = q
                    if q != 1 and held >= 4:                               # (two cells of the grid the same: one alone is a blur of the edge)
                        first[i, k] = q; break
                    e += step
                else:
                    pass
                if began and first[i, k] == 9:
                    first[i, k] = 1

    @njit(cache=False)
    def times(on, walk, t, apart):
        """How many looks apart: another walk, or this one so many seconds on"""
        n, w, last = 0, -1, 0.
        for k in range(len(on)):
            if on[k] and (walk[k] != w or t[k] >= last + apart):
                n += 1; w, last = walk[k], t[k]
        return n

    @njit(cache=False)
    def share(z, D, g, no, on, d, h):
        """Of the looks as steep at a place as the least steep that agree on it, how many agree. (A picture that ends under the place says nothing of it)"""
        low = np.inf
        for c in range(len(z)):
            if on[c]:
                low = min(low, (h - z[c]) / (D[c] - d))
        n = m = 0
        for c in range(len(z)):
            if (h - z[c]) / (D[c] - d) >= low - 1e-9 and not (no[c] and g[c] < (h - z[c]) / (D[c] - d) + .02):
                n += 1; m += on[c]
        return m / max(n, 1)

    @njit(parallel=True, cache=False)
    def cross(Q, N, top, C, st, G, walk, t, reach, inner, around, over, off, aim, apart, steady, out, sup):
        """Foot by foot: the place most looks (apart) cross at, less those that see sky lower than an edge there allows. out: how far out, how high, sd of how far out, looks apart for, against. AN EDGE THAT IS THE SKYLINE FROM ONE PLACE IS THE SKYLINE FROM EVERY STEEPER ONE (whatever slope the roof behind has, a steeper look passes over it): so of the looks as steep as those that agree, `steady` must agree too"""
        for i in prange(len(Q)):
            ks = np.flatnonzero((st[i] >= 2)); n = len(ks)
            if n < 2:
                continue
            D = np.empty(n); q = np.empty(n)
            for a in range(n):
                k = ks[a]; x, y = C[k, 0] - Q[i, 0], C[k, 1] - Q[i, 1]; D[a] = x * N[i, 0] + y * N[i, 1]; q[a] = math.hypot(x, y) / D[a]
            z, g, w, s, on, bad, no = C[ks, 2], G[i][ks], walk[ks], t[ks], np.zeros(n, np.bool_), np.zeros(n, np.bool_), st[i][ks] == 2; best, bd, bh = 0., 0., 0.
            leap = 1 + n // 200                                               # (of hundreds of looks every so manyth proposes a place; all of them vote)
            for a in range(0, n, leap):
                for b in range(a + leap, n, leap):
                    if no[a] or no[b] or (w[a] == w[b] and abs(s[a] - s[b]) < apart) or abs(g[a] - g[b]) < .1:
                        continue
                    d = (z[a] + g[a] * D[a] - z[b] - g[b] * D[b]) / (g[a] - g[b])
                    if d < -inner - .2 or d > reach + .2:
                        continue
                    h = z[a] + g[a] * (D[a] - d)
                    if h < top[i] - around - .2 or h > top[i] + over + .3:
                        continue
                    for c in range(n):
                        r = z[c] + g[c] * (D[c] - d) - h; tol = off + aim * (D[c] - d) * (q[c] + g[c] * g[c] / q[c]); on[c] = abs(r) <= tol and not no[c]; bad[c] = r < -2 * tol and not no[c]
                    v = times(on, w, s, apart) - times(bad, w, s, apart) + 1e-3 * on.sum()
                    if v > best and share(z, D, g, no, on, d, h) < steady:
                        continue
                    if v > best:
                        best, bd, bh = v, d, h
            if best < 1:
                continue
            for _ in range(3):                                                # (the place all of those say, by least squares, and who agrees with that)
                for c in range(n):
                    r = z[c] + g[c] * (D[c] - bd) - bh; tol = off + aim * (D[c] - bd) * (q[c] + g[c] * g[c] / q[c]); on[c] = abs(r) <= tol and not no[c]; bad[c] = r < -2 * tol and not no[c]
                if on.sum() < 2:
                    break
                mg, mc = g[on].mean(), (z[on] + g[on] * D[on]).mean(); gg = ((g[on] - mg) ** 2).sum()
                if gg < 1e-6:
                    break
                bd = ((g[on] - mg) * (z[on] + g[on] * D[on] - mc)).sum() / gg; bh = mc - mg * bd
            if share(z, D, g, no, on, bd, bh) < steady:
                continue
            # how surely it says how far out: by the looks APART, each with what one look may be out by
            m, last, wl, sg, sn, tl = 0, 0., -1, 0., 0, 0.; ga = np.zeros(n); cn = 0
            for c in range(n):
                if not on[c]:
                    continue
                if w[c] != wl or s[c] >= last + apart:
                    if sn:
                        ga[m - 1] = sg / sn
                    m += 1; wl, last, sg, sn = w[c], s[c], 0., 0
                sg += g[c]; sn += 1; tl += off + aim * (D[c] - bd) * (q[c] + g[c] * g[c] / q[c]); cn += 1
            if sn:
                ga[m - 1] = sg / sn
            var = ((ga[:m] - ga[:m].mean()) ** 2).sum() if m > 1 else 0.
            out[i, 0], out[i, 1], out[i, 2], out[i, 3], out[i, 4] = bd, bh, .5 * tl / max(cn, 1) / math.sqrt(var) if var > 0 else np.inf, m, times(bad, w, s, apart)
            for c in range(n):
                sup[i, ks[c]] = on[c]

    @njit(cache=False)
    def firm(z, g, D, no, tol, wgt, d, h):
        """`share` for a whole wall: of the columns as steep as the least steep tenth of those that agree on a line, how much agrees"""
        A, B = np.zeros(64), np.zeros(64)
        for c in range(len(z)):
            G = (h - z[c]) / (D[c] - d); r = z[c] + g[c] * (D[c] - d) - h
            if no[c] and g[c] < G + .02:
                continue
            b = min(63, max(0, int(G * 20))); B[b] += wgt[c]
            if not no[c] and abs(r) <= tol[c]:
                A[b] += wgt[c]
        s, all_, b = 0., A.sum(), 0
        while b < 63 and s + A[b] < .1 * all_:
            s += A[b]; b += 1
        return A[b:].sum() / max(B[b:].sum(), 1e-9)

    @njit(cache=False)
    def vote(z, g, D, no, tol, wgt, ds, h0, dh, nh, steady):
        """The level line most columns say, over how far out and how high -> the best (d, h) and its votes"""
        best, bd, bh = 0., np.nan, np.nan
        for d in ds:
            A = np.zeros(nh + 1)
            for c in range(len(z)):
                if no[c]:
                    continue
                h = z[c] + g[c] * (D[c] - d); T = tol[c]; a, b = int(math.ceil((h - T - h0) / dh)), int(math.floor((h + T - h0) / dh)); e = int(math.ceil((h + 2 * T - h0) / dh))
                if b >= 0 and a <= nh - 1 and b >= a:
                    A[max(a, 0)] += wgt[c]; A[min(b + 1, nh)] -= wgt[c]
                if e < nh:
                    A[max(e, 0)] -= wgt[c]                                   # (sky lower than the line: against every line over it)
            s = 0.
            for j in range(nh):
                s += A[j]
                if s > best and firm(z, g, D, no, tol, wgt, d, h0 + j * dh) >= steady:
                    best, bd, bh = s, d, h0 + j * dh
        return best, bd, bh

    @njit(parallel=True, cache=False)
    def roofline(P, V, z, D, H, x0, n1, de, dn, out):
        """How steeply the lidar's roof stands against the sky along the same column, from 5 ft before the wall to 30 ft behind it; nan: it has none there"""
        h, w = H.shape
        for a in prange(len(P)):
            s, best = max(.5, D[a] - 1.6), np.nan
            while s < D[a] + 9:
                i, j = int(round((P[a, 0] + V[a, 0] * s - x0) / de)), int(round((n1 - P[a, 1] - V[a, 1] * s) / dn))
                if 0 <= i < w and 0 <= j < h and H[j, i] == H[j, i]:
                    g = (H[j, i] - z[a]) / s
                    if not g <= best:
                        best = g
                s += .1
            out[a] = best
    _K.update(ask=ask, cross=cross, vote=vote, roofline=roofline, names=names, over=over, times=times, share=share, firm=firm); return _K


def moved(F, out=0., up=0.):
    return dict(F, Q=F["Q"] + out * F["N"], top=F["top"] + up)


def asked(F, L, K):
    """Every foot of every photo -> st, G (feet, looks)"""
    n, m = len(F["Q"]), len(L["C"]); st, G = np.zeros((n, m), np.uint8), np.full((n, m), np.nan)
    if n and m:
        kernels()["ask"](F["Q"], F["N"], F["top"], L["C"], L["R"], L["F"], L["WH"], L["sky"], L["size"], L["px"], K["reach"], K["inner"], K["around"], K["far"], 1 / math.cos(math.radians(K["askew"])), math.radians(K["run"]), st, G)
    return st, G


def crossed(F, L, st, G, K):
    """-> by foot: the place (out, high, sd, for, against), which looks agree, and the case: 1 an edge at the wall's known top, 2 one 1.5 to 13 ft over it, 3 sky at the edge from two looks apart that do not pin it, 0 none"""
    n = len(F["Q"]); P, sup = np.full((n, 5), np.nan), np.zeros(st.shape, bool)
    if n and st.shape[1]:
        kernels()["cross"](F["Q"], F["N"], F["top"], L["C"], st, G, L["walk"], L["t"], K["reach"], K["inner"], K["around"], K["over"], K["off"], math.radians(K["aim"]), K["apart"], K["steady"], P, sup)
    d, h, sd, a, b = P.T; h = h - F["top"]; ok = (a >= 2) & (b <= K["against"] * a) & (sd <= K["pin"]) & (d >= -K["inner"]) & (d <= K["reach"]); case = np.where(ok & (np.abs(h) <= K["around"]), 1, np.where(ok & (h > K["around"]) & (h <= K["over"]), 2, 0))
    e = case > 0; same = e[1:] & e[:-1] & (F["wall"][1:] == F["wall"][:-1]) & (np.linalg.norm(F["Q"][1:] - F["Q"][:-1], axis=1) < .5) & (np.abs(np.diff(P[:, 1])) < .22) & (np.abs(np.diff(d)) < .35) if n > 1 else np.zeros(0, bool); g = np.r_[0, np.cumsum(~same)]; case[np.bincount(g)[g] < K["least"]] = 0      # (one foot by itself is a branch: an edge goes on, level or sloping)
    two = np.array([kernels()["times"](st[i] == AT, L["walk"], L["t"], K["apart"]) >= 2 for i in range(n)], bool) if n and st.shape[1] else np.zeros(n, bool); case[(case == 0) & two] = 3; return P, sup, case


def words_of(F, L, stood=None, K=KNOBS):
    """What each foot of wall is by the walks' own labels (WORDS): more than half of what is named there, over 5 ft of the wall. Nothing is dropped by it: it only says whose edge is counted"""
    n = len(F["Q"]); A = np.zeros((n, 4)); w = F["wall"]
    if n and len(L["C"]):
        kernels()["names"](F["Q"], F["N"], F["top"], F["low"], L["C"], L["R"], L["F"], L["WH"], L["lab"], L["lsize"], L["lpx"], K["far"], 1 / math.cos(math.radians(K["askew"])), A)
    B = A.copy()
    for d in (1, 2):
        if n > d:
            k = (w[d:] == w[:-d])[:, None]; B[d:] += k * A[:-d]; B[:-d] += k * A[d:]
    g = B[:, 1:]; s = g.sum(1); word = np.where((s > .25 * B.sum(1)) & (g.max(1, initial=0) > .5 * s), g.argmax(1) + 1, 0) if n else np.zeros(0, int)
    if stood is not None and n:
        word[(word == 0) & stood(F["Q"])] = 4
    return word


def once(F, on, d=None, h=None, K=KNOBS):
    """Of the feet that are `on`, those whose edge (d out, h high; or the wall itself) no other wall has told already. The walks may hold one wall as two lines, and an edge hangs up to 3.6 ft out: both find the same eave. Walls that are a building first, then the longest"""
    n = len(F["Q"]); E = F["Q"] + (0 if d is None else np.nan_to_num(d)[:, None] * F["N"]); H = np.zeros(n) if h is None else np.nan_to_num(h); out = np.zeros(n, bool); W = [np.flatnonzero(on & (F["wall"] == w)) for w in np.unique(F["wall"][on])]; W.sort(key=lambda k: (-(F["word"][k] == 1).sum(), -len(k)))
    for k in W:
        o = np.flatnonzero(out)
        if len(o):
            r = E[o][None] - E[k][:, None]; a, b = np.abs((r * F["T"][k][:, None]).sum(-1)), np.abs((r * F["N"][k][:, None]).sum(-1)); k = k[~((a <= K["step"]) & (b <= K["alike"]) & (np.abs(H[o][None] - H[k][:, None]) <= K["alike"]) & (F["N"][k] @ F["N"][o].T > .5)).any(1)]
        out[k] = True
    return out


def by_word(F, on):
    return {v: int((on & (F["word"] == q)).sum()) for q, v in WORDS.items()}


said = lambda d: ", ".join(f"{k} {v:,}" for k, v in d.items() if v) or "none"  # noqa: E731


def stands_over(F, L, st, say):
    """WHAT STANDS OVER A BUILDING'S EDGE IN THE PICTURES, by the walks' own labels, of every look asked at a foot named a building -> {walk or "all": {name: looks}}. Told beside the count, in no rule (docs/TWIN-TUNING.md 6.80 B)"""
    first = np.zeros(st.shape, np.uint8)
    if not st.size or "over" not in L:
        return {}
    kernels()["over"](F["Q"], F["N"], F["top"], F["low"], L["C"], L["R"], L["F"], L["WH"], L["lab"], L["lsize"], L["over"], st, first); b = (F["word"] == 1)[:, None]; out = {}
    for w in [None, *np.unique(L["walk"])]:
        k = b & (st > 0) & ((L["walk"] == w)[None] if w is not None else True); f = first[k]; n = int((f != 9).sum())
        if n:
            out["all" if w is None else str(int(w) + 1)] = {v: int((f == q).sum()) for q, v in OVER_SAID.items()}
            say(f"   WHAT STANDS OVER THE EDGE, by the labels, {'all walks' if w is None else f'the walk named {int(w) + 1}.'}: of {len(f):,} looks at a building's wall {n:,} begin on it by name: " + ", ".join(f"{v} {pc(int((f == q).sum()), n)}" for q, v in OVER_SAID.items()) + ".")
    return out


# ---------------------------------------------------------------- 1. the count

def far_of(F, L):
    return ((L["C"][None, :, :2] - F["Q"][:, None]) * F["N"][:, None]).sum(-1)


def count(F, L, K, say=print):
    """Part 1, and its null -> what was counted, and (st, G, the places, the case) for part 2"""
    st, G = asked(F, L, K); P, sup, case = crossed(F, L, st, G, K); n = len(st); D = far_of(F, L); times = kernels()["times"]; every = (case == 1) | (case == 2); found = once(F, every, P[:, 0], P[:, 1], K); apart = once(F, np.ones(n, bool), K=K)
    O = dict(feet=n, walls=int(F["wall"].max() + 1) if n else 0, named=bool((F["word"] % 4 > 0).any()), at=int((found & (case == 1)).sum()), over=int((found & (case == 2)).sum()), twice=int((every & ~found).sum()), one_steepness=int((case == 3).sum()), asked_by=by_word(F, apart), found_by=by_word(F, found))
    say(f"1. WALL ASKED: {n:,} ft in {O['walls']} walls of 6.5 ft or taller ({int((F['src'] & 1 > 0).sum()):,} ft held by ARCore's planes, {int((F['src'] & 2 > 0).sum()):,} by the map's solid rims the walks saw; {int((F['src'] == 3).sum()):,} by both); {len(L['C']):,} laid photos, {int((L['sky'] >= 0).sum()):,} with a sky read, {int((L['lab'] >= 0).sum()):,} with labels. With a wall the walks hold as two lines counted once: {apart.sum():,} ft; BY THE WALKS' OWN LABELS: {said(O['asked_by'])}.")
    if not n:
        return O, (st, G, P, sup, case)
    O["looked"] = int((st > 0).any(1).sum())
    say(f"   AN EDGE AGAINST THE SKY, where looks of two walks, or of one 10 s apart, cross, each foot of edge once: {found.sum():,} ft ({O['twice']:,} more told again by another line of the same wall): {O['at']:,} within 1.5 ft of the wall's known top, {O['over']:,} from 1.5 to 13 ft over it (the walks held only the lower part of that wall; or a tree's). WHOSE EDGE, by the walks' own labels: {said(O['found_by'])}. Only a building's is roof edge. Besides: sky at the edge from two looks apart, all as steep, so not how far out: {O['one_steepness']:,} ft.")
    plain = lambda on: np.array([times(x, L["walk"], L["t"], K["apart"]) >= 2 for x in on], bool)  # noqa: E731
    at = st == AT; O["plain"] = int(plain(at).sum()); O["plain_far"] = [int(plain(at & (D * FT >= a) & (D * FT < b)).sum()) for a, b in BANDS]
    # by how far, eave looks and ridge looks apart
    e, back = [], np.zeros_like(sup)
    if found.any():
        z = L["C"][None, :, 2] - P[:, 1][:, None]; near = D - P[:, 0][:, None]; line = z + G * near; back = found[:, None] & (st >= BELOW) & ~sup & (line > 0) & (G < 1) & (line / np.maximum(1 - G, 1e-6) <= 7.6)      # (as far behind the edge as a slope of 12 in 12 needs to meet the look; 25 ft)
    for name, on in (("EAVE LOOKS (the skyline is the edge)", sup & found[:, None]), ("RIDGE LOOKS (it stands behind and over it, as a roof's would)", back)):
        row = []
        for a, b in BANDS:
            k = on & (D * FT >= a) & (D * FT < b); one = int(k.any(1).sum()); two = sum(times(x, L["walk"], L["t"], K["apart"]) >= 2 for x in k); row.append((one, int(two)))
        O["eave" if name[0] == "E" else "ridge"] = row; e.append(f"{name}: " + ", ".join(f"{'under 15' if a == 0 else f'{a}-{b}'} ft {x[0]:,} ({x[1]:,})" for (a, b), x in zip(BANDS, row)))
    say("   Of that, feet by how far the photo was (in brackets from two looks apart at that distance). " + "; ".join(e) + ".")
    k = ~every; s = st[k]; c = {v: int((s == q).sum()) for q, v in WHY.items()}; tot = sum(c.values()); most = np.array([np.bincount(x, minlength=6)[1:].argmax() + 1 if x.any() else 0 for x in s]) if len(s) else np.zeros(0, int); single = np.array([times(x > UNREAD, L["walk"], L["t"], K["apart"]) == 1 for x in s], bool) if len(s) else np.zeros(0, bool)
    O["misses"] = c; O["miss_feet"] = {"no photo holds it": int((most == 0).sum()), "looked at once only": int((single & (most > 0)).sum()), **{v: int(((most == q) & ~single).sum()) for q, v in WHY.items()}}
    say(f"   THE OTHER {k.sum():,} FT, by what most of their looks say: " + ", ".join(f"{a} {b:,}" for a, b in O["miss_feet"].items()) + f" (there the looks are of many steepnesses, or cross nowhere over the wall). All {tot:,} looks at them: " + ", ".join(f"{a} {pc(b, tot)}" for a, b in c.items()) + ".")
    # the null
    N, B, loose = [], [], []
    for m in (.915, 1.37, 1.83):
        for q in (dict(out=m), dict(out=-m), dict(up=m)):
            M = moved(F, **q); a, b = asked(M, L, K); x, _, c = crossed(M, L, a, b, K); c = once(M, (c == 1) if "up" in q else (c == 1) | (c == 2), x[:, 0], x[:, 1], K); loose += [int(plain(a == AT).sum())] if m > 1 else []; N.append(int(c.sum())); B.append(int((c & (F["word"] == 1)).sum()))
    N, B = np.array(N).reshape(3, 3), np.array(B).reshape(3, 3); O.update(null=N.tolist(), null_building=B.tolist(), null_out=float(N[1:, :2].mean()), null_up=float(N[1:, 2].mean()), null_of_building=float(B[1:, :2].mean())); row = lambda X: "; ".join(f"{w} {' / '.join(map(str, X[:, i]))}" for i, w in enumerate(("outward", "inward", "up")))  # noqa: E731      (3 ft in may still hold the wall's own eave: the edge hangs up to 3.6 ft out)
    say(f"   THE NULL, the same walls moved 3 / 4.5 / 6 ft, ft found (up: at the moved top): {row(N)}. Of the walls that are a building: {row(B)}. At 4.5 and 6 ft, in and out: {pc(O['null_out'], found.sum())} of what the true walls gave, {pc(O['null_of_building'], O['found_by'][WORDS[1]])} for the buildings.")
    O["plain_null"] = float(np.mean(loose)); say(f"   LOOSER, sky within 1.5 ft of the known top from two looks apart, whether or not they cross: {O['plain']:,} ft ({', '.join(f'{x:,} from {a}-{b} ft' for x, (a, b) in zip(O['plain_far'], BANDS))}), but {O['plain_null']:.0f} ft on the walls moved 4.5 and 6 ft: it says little by itself."); return O, (st, G, P, sup, case)


def beside_lidar(F, L, st, G, K, roof, say=print):
    """The skyline over every wall against the lidar's roof by its planes, by how far the photo was (the split docs/SCAN-PLAN.md 157 is missing). The two are set side by side: neither is the truth, and nothing is made of it"""
    D = far_of(F, L); i, k = np.nonzero(st >= BELOW); d, C = D[i, k], L["C"][k]; r = np.full(len(i), np.nan); kernels()["roofline"](C[:, :2], (F["Q"][i] - C[:, :2]) / d[:, None], C[:, 2], d, *roof, r); e = (G[i, k] - r) * d * FT; ok = np.isfinite(e); out = []
    for a, b in BANDS:
        x = e[ok & (d * FT >= a) & (d * FT < b)]; n = max(len(x), 1); out.append([len(x), float((np.abs(x) <= 1).sum() / n), float((x < -1).sum() / n), float((x > 1).sum() / n)])
    say("   THE SKYLINE OVER THESE WALLS BESIDE THE LIDAR'S ROOF, at the wall's own distance: " + "; ".join(f"{a}-{b} ft: {x[0]:,} looks, {100 * x[1]:.0f}% within 1 ft of it, {100 * x[2]:.0f}% more than 1 ft under, {100 * x[3]:.0f}% over (a tree, or a roof the lidar lacks)" for (a, b), x in zip(BANDS, out)) + "."); return out


# ---------------------------------------------------------------- 2. one level line a wall

def columns(F, L, st, G, w):
    """A wall's columns that were followed up (no: to the picture's end, and no sky) -> dict of arrays"""
    f, k = np.nonzero((st >= NOSKY) & (F["wall"] == w)[:, None]); r = L["C"][k, :2] - F["Q"][f]; D = (r * F["N"][f]).sum(1); return dict(foot=f, look=k, D=D, q=np.hypot(*r.T) / D, z=L["C"][k, 2], g=G[f, k], no=st[f, k] == NOSKY, walk=L["walk"][k], t=L["t"][k])


def line_of(A, top, K, without=-1):
    """The level line most columns of a wall say (of all walks but one) -> dict or None"""
    A = {n: v[A["walk"] != without] for n, v in A.items()}; aim = math.radians(K["aim"])
    if (~A["no"]).sum() < 6:
        return None
    o = np.lexsort((A["t"], A["walk"])); A = {n: v[o] for n, v in A.items()}; n = len(o); part, p, start = np.zeros(n, int), -1, None      # a stretch: ten seconds of one walk
    for i in range(n):
        if start is None or A["walk"][i] != start[0] or A["t"][i] >= start[1] + K["apart"]:
            p += 1; start = (A["walk"][i], A["t"][i])
        part[i] = p
    feet = len(np.unique(A["foot"])); wgt = 1 / np.maximum(np.bincount(part), feet)[part]; tol = K["off"] + aim * (A["D"] - .3) * (A["q"] + A["g"] ** 2 / A["q"]); ds = np.arange(-K["inner"] - .1, K["reach"] + .11, .05); h0 = top - K["around"] - .1
    v, d, h = kernels()["vote"](A["z"], A["g"], A["D"], A["no"], tol, wgt, ds, h0, .04, int((K["over"] + K["around"] + .3) / .04), K["steady"])
    if not np.isfinite(d):
        return None
    for _ in range(6):
        r = A["z"] + A["g"] * (A["D"] - d) - h; on = (np.abs(r) <= tol) & ~A["no"]
        if on.sum() < 4:
            return None
        s = wgt * on / tol ** 2; mg, c = (s * A["g"]).sum() / s.sum(), A["z"] + A["g"] * A["D"]; mc = (s * c).sum() / s.sum(); gg = (s * (A["g"] - mg) ** 2).sum()
        if gg < 1e-9:
            return None
        d = float((s * (A["g"] - mg) * (c - mc)).sum() / gg); h = float(mc - mg * d)
    r = A["z"] + A["g"] * (A["D"] - d) - h; on, bad = (np.abs(r) <= tol) & ~A["no"], (r < -2 * tol) & ~A["no"]; share = np.bincount(part, on) / np.bincount(part); good = [p for p in np.unique(part[on]) if share[p] >= .25 and (on & (part == p)).sum() >= 3]; gs = np.array([A["g"][on & (part == p)].mean() for p in good]); tm, m, last = [], 0, None
    for p in good:                                                            # (stretches that lie next to each other in time are one look)
        q = on & (part == p); w, t = A["walk"][q][0], np.median(A["t"][q])
        if last is None or w != last[0] or t >= last[1] + K["apart"]:
            m += 1; last = (w, t)
    sd = float(.5 * np.average(tol[on]) / math.sqrt(((gs - gs.mean()) ** 2).sum())) if len(gs) > 1 and np.ptp(gs) > 1e-6 else math.inf; f = np.unique(A["foot"][on]); against = float((wgt * bad).sum() / max((wgt * on).sum(), 1e-9))
    ok = m >= 2 and sd <= K["pin"] and against <= K["against"] and -K["inner"] <= d <= K["reach"] and -K["around"] <= h - top <= K["over"] and len(f) >= K["least"] and kernels()["firm"](A["z"], A["g"], A["D"], A["no"], tol, wgt, d, h) >= K["steady"]; return dict(d=d, h=h, sd=sd, looks=m, feet=f, against=against) if ok else None


def lines(F, L, st, G, K):
    """-> [dict(wall, d, h, sd, looks, feet)]"""
    out = []
    for w in range(int(F["wall"].max() + 1) if len(F["wall"]) else 0):
        x = line_of(columns(F, L, st, G, w), float(np.median(F["top"][F["wall"] == w])), K)
        if x:
            out.append(dict(x, wall=w))
    return out


def left_out(F, L, st, G, K, roof=None, say=print, walls_=None, what=""):
    """JUDGE (i) and (iii): each walk's own columns against the line of the others, and against the lidar's roof on the same columns. walls_: these walls alone"""
    E, R, own, miss, walls, walks = [], [], [], np.zeros(6, int), set(), set(); none = 0
    for w in range(int(F["wall"].max() + 1) if len(F["wall"]) else 0) if walls_ is None else walls_:
        A = columns(F, L, st, G, w); top = float(np.median(F["top"][F["wall"] == w])); fw = np.flatnonzero(F["wall"] == w)
        for q in np.unique(A["walk"]):
            x = line_of(A, top, K, without=q)
            if x is None:
                continue
            lk = np.flatnonzero(L["walk"] == q); D = ((L["C"][lk][None, :, :2] - F["Q"][fw][:, None]) * F["N"][fw][:, None]).sum(-1); s = st[np.ix_(fw, lk)]; near = (s > 0) & ((F["top"][fw][:, None] - L["C"][lk, 2][None]) / np.maximum(D - .3, .1) >= K["steep"]) & np.isin(fw, x["feet"])[:, None]      # THE COLUMNS, BY THE WALL ALONE (and only over the feet the others' line was seen over)
            if not near.any():
                continue
            miss[1] += int((near & (s == UNREAD)).sum()); miss[2] += int((near & (s == NOSKY)).sum()); i, j = np.nonzero(near & (s >= BELOW)); d = D[i, j]; g = G[fw[i], lk[j]]; e = L["C"][lk[j], 2] + g * (d - x["d"]) - x["h"]; r = np.full(len(e), np.nan)
            if roof is not None and len(e):
                C = L["C"][lk[j]]; V = (F["Q"][fw[i]] - C[:, :2]) / d[:, None]; kernels()["roofline"](C[:, :2], V, C[:, 2], d, *roof, r); none += int((~np.isfinite(r)).sum()); r = (g - r) * (d - x["d"])
            in_ = (np.abs(e) <= K["miss"]) | (np.abs(r) <= K["miss"]); miss[3] += int((~in_ & (e < 0)).sum()); miss[5] += int((~in_ & (e >= 0)).sum()); miss[4] += int(in_.sum())
            if in_.any():
                E += list(e[in_]); R += list(r[in_]); own += list(e[in_] - np.median(e[in_])); walls.add(w); walks.add(int(q))
    E, R, own = np.abs(np.array(E)) * IN, np.abs(np.array(R)) * IN, np.abs(np.array(own)) * IN; b = np.isfinite(R) if len(R) else np.zeros(0, bool); n = int(miss.sum())
    O = dict(columns=n, judged=len(E), walls=len(walls), walks=len(walks), line=[float(v) for v in np.percentile(E, (50, 80))] if len(E) else None, both=int(b.sum()), line_both=[float(v) for v in np.percentile(E[b], (50, 80))] if b.any() else None, rival=[float(v) for v in np.percentile(R[b], (50, 80))] if b.any() else None, misses=[int(v) for v in miss])
    say(f"   (i) A WALK LEFT OUT{what}: {n:,} of its own columns over {len(walls)} walls, {len(walks)} walks: {pc(miss[4], n)} judged; {pc(miss[1], n)} sky not read, {pc(miss[2], n)} no sky, {pc(miss[3], n)} sky 3 ft and more below, {pc(miss[5], n)} something 3 ft and more above. Off the others' line {cuts(E)} in (50 / 80%); with each walk's own middle on each wall taken out {cuts(own)} (the rest is its cameras' and the line's).")
    if roof is not None:
        say(f"   (iii) THE LIDAR'S ROOF BY ITS PLANES on the same columns: {b.sum():,} have one ({none:,} none along them, a word about the lidar and not about the line): off by {cuts(R[b]) if b.any() else '-'} in, the walks' line {cuts(E[b]) if b.any() else '-'}." + (f" At 80 in 100 the line is {100 * (1 - O['line_both'][1] / max(O['rival'][1], 1e-9)):.0f}% nearer (under nought: farther)." if b.any() else ""))
    return O


def ends_of(F, x):
    """A found line's two ends on the map and which way it faces"""
    f = x["feet"]; q = F["Q"][f] + x["d"] * F["N"][f]; u = q @ F["T"][f[0]]; return q[u.argmin()], q[u.argmax()], F["N"][f[0]]


def by_twin(F, X, twin, K, roof=None, say=print, what="THE TWIN'S GUTTERS"):
    """JUDGE (ii): the lines beside the gutters of the clean twin: [dict(a (3,), b (3,), n (2,))] on the map"""
    I, H, W, used, held, RP, RH = [], [], [], set(), 0, [], []
    for i, g in enumerate(twin):
        a, b = g["a"][:2], g["b"][:2]; m = np.linalg.norm(b - a); t = (b - a) / m; h = .5 * (g["a"][2] + g["b"][2]); near = []; r = F["Q"] - a; u = r @ t; held += int(round(m * FT)) if ((np.abs(r @ g["n"]) < 1.5) & (u > 0) & (u < m) & (F["N"] @ g["n"] > .94)).any() else 0
        for j, x in enumerate(X):
            p, q, n = ends_of(F, x); lo, hi = sorted(((p - a) @ t, (q - a) @ t)); lap = min(hi, m) - max(lo, 0)
            if n @ g["n"] > .94 and lap > .6 and abs((.5 * (p + q) - a) @ g["n"]) < 1.:
                near.append((-lap, j, (.5 * (p + q) - a) @ g["n"], x["h"] - h, lap))
        if near:
            _, j, o, dh, lap = min(near); I.append(abs(o)); H.append(abs(dh)); W.append(max(1, int(lap * FT))); used.add(i)
        if near and roof is not None:                                                # (the rival at the same gutter: the outermost of its squares and how high it stands there)
            T, x0, n1, de, dn = roof
            for s in np.arange(.15, m, .3):
                p = a + s * t + np.arange(-1.5, 1.5, .1)[:, None] * g["n"]; c, q = np.round((p[:, 0] - x0) / de).astype(int), np.round((n1 - p[:, 1]) / dn).astype(int); ok = (c >= 0) & (q >= 0) & (c < T.shape[1]) & (q < T.shape[0]); v = np.where(ok, T[np.clip(q, 0, T.shape[0] - 1), np.clip(c, 0, T.shape[1] - 1)], np.nan); k = np.flatnonzero(np.isfinite(v))
                if len(k):
                    RP.append(abs(-1.5 + .1 * k[-1])); RH.append(abs(v[k[-1]] - h))
    I, H = np.repeat(I, W) * IN, np.repeat(H, W) * IN; O = dict(gutters=len(used), of=len(twin), feet=int(sum(W)), held=held, place=[float(v) for v in np.percentile(I, (50, 80))] if len(I) else None, height=[float(v) for v in np.percentile(H, (50, 80))] if len(H) else None, rival_place=[float(v) for v in np.percentile(np.array(RP) * IN, (50, 80))] if RP else None, rival_height=[float(v) for v in np.percentile(np.array(RH) * IN, (50, 80))] if RH else None)
    say(f"   (ii) {what}: {len(twin)}, some {held} ft of them over walls asked here; lines found at {len(used)} of them, over {O['feet']} ft: how far out off by {cuts(I)} in, how high {cuts(H)} in (50 / 80%)." + (f" The lidar's roof by its planes at those same gutters: {cuts(np.array(RP) * IN)} and {cuts(np.array(RH) * IN)} in." if RP else "") + ("" if len(used) >= 3 and O["feet"] >= 40 else " Under 3 gutters or 40 ft: NOT TOLD.")); return O


def false_ones(F, X, ev, say=print, one=None):
    """JUDGE (iv): of the found lines' feet, how many lie where the twin's evidence has empty air (its half-metre cell just inside and under the edge, and the one under that)"""
    G, V = ev; bad = told = 0; de, dn = (G["east"][-1] - G["east"][0]) / (G["w"] - 1), (G["north"][0] - G["north"][-1]) / (G["h"] - 1)
    for x in X:
        f = x["feet"] if one is None else x["feet"][one[x["feet"]]]; p = F["Q"][f] + (x["d"] - .2) * F["N"][f]; c, r = np.round((p[:, 0] - G["east"][0]) / de).astype(int), np.round((G["north"][0] - p[:, 1]) / dn).astype(int); l = int(np.floor((x["h"] - .15 - G["z0"]) / G["dz"])); ok = (c >= 0) & (r >= 0) & (c < G["w"]) & (r < G["h"]) & (1 <= l < G["nz"]); c, r = c[ok], r[ok]; v = np.stack([V[r, c, l], V[r, c, l - 1]]); known = (v > 0).any(0); told += int(known.sum()); bad += int((known & ((v == 3) | (v == 0)).all(0)).sum())
    say(f"   (iv) WHERE THE TWIN SAW EMPTY AIR: of {told} ft of line it can speak of, {bad} ({pc(bad, told)})."); return dict(told=told, empty=bad)


def beside(F, on, roof=None, twin=None):
    """Of these feet of wall, how many have a roof of the lidar's within 4 ft in or out, and how many a gutter of the twin's: a word, and nothing is made of it"""
    out = {}
    if roof is not None:
        T, x0, n1, de, dn = roof; v = np.zeros(len(on), bool)
        for s in np.arange(-1.2, 1.21, .2):
            p = F["Q"] + s * F["N"]; c, q = np.round((p[:, 0] - x0) / de).astype(int), np.round((n1 - p[:, 1]) / dn).astype(int); ok = (c >= 0) & (q >= 0) & (c < T.shape[1]) & (q < T.shape[0]); v[ok] |= np.isfinite(T[q[ok], c[ok]])
        out["a roof of the lidar's"] = v
    if twin is not None:
        v = np.zeros(len(on), bool)
        for g in twin:
            a, t = g["a"][:2], (g["b"] - g["a"])[:2]; m = np.linalg.norm(t); r = F["Q"] - a; u = r @ (t / m); v |= (np.abs(r @ g["n"]) < 1.5) & (u > 0) & (u < m) & (F["N"] @ g["n"] > .94)
        out["a gutter of the twin's"] = v
    return {k: {w: int((v & on & (F["word"] == q)).sum()) for q, w in WORDS.items()} for k, v in out.items()}


def verdict(O, say=print, R=RULE):
    """The pass rule as the file's head has it, said for this lot -> dict"""
    b, a = O["found_by"][WORDS[1]], O["asked_by"][WORDS[1]]; z = O["null_of_building"]; net = b - z; V = {}; S = O.get("second") or {}; L, T, E = S.get("left") or {}, S.get("twin") or {}, S.get("false") or {}
    V["count"] = "NOT TOLD (no wall is named)" if not O["named"] else "PASSES" if net >= R["net"] and z <= R["null"] * b and b >= R["share"] * a else "CLOSED" if net < R["thin"] or z > .5 * b else "THIN (it wants a walk along the walls, the phone tipped up)"
    n = L.get("columns", 0); m = L.get("misses") or [0] * 6; e, both, rival = L.get("line"), L.get("line_both"), L.get("rival"); few = not n or L["judged"] < R["columns"] or L["walls"] < R["walls"] or L["walks"] < R["walks"]; own = lambda p, q: e[0] <= p and e[1] <= q  # noqa: E731
    V["line"] = "FAILS (sky 3 ft and more below the line in more than 1 of 5 columns)" if n >= R["columns"] and m[BELOW] > .2 * n else "NOT TOLD (too few columns, walls or walks)" if few else "NOT TOLD (less than half of the columns judged: it speaks of a chosen few)" if m[AT] < .5 * n else "NOT TOLD (no roof of the lidar's to be nearer than)" if not L["both"] or L["both"] < R["rival"] else "FAILS (not 25% nearer than the lidar's roof)" if both[1] > .75 * rival[1] else "PASSES at 6 / 12 in" if own(6, 12) else "at 10 / 15 in only (enough on the first lot, not on the second)" if own(10, 15) else "FAILS (too far off)"
    ok = lambda k, p, q: T[k][0] <= p and T[k][1] <= q  # noqa: E731
    V["gutters"] = "NOT TOLD" if T.get("gutters", 0) < 3 or T.get("feet", 0) < 40 else f"height {'PASSES' if ok('height', 6, 10) else 'FAILS'}, place {'PASSES' if ok('place', 8, 12) else 'FAILS'}, empty air {'not told' if not E.get('told') else 'PASSES' if E['empty'] <= .1 * E['told'] else 'FAILS'}"
    say(f"BY THE RULE IN THE FILE'S HEAD. 1, the count: {b:,} ft of edge on buildings less {z:.0f} on moved walls, of {a:,} ft of building wall: {V['count']}. 2, the line, a walk left out: {V['line']}. 3, the twin's gutters: {V['gutters']}."); return V


def second(F, L, st, G, K, roof=None, twin=None, ev=None, say=print):
    def ones(F, X):                             # (the lines' feet, each foot of edge once)
        d = np.full(len(F["Q"]), np.nan); h = d.copy()
        for x in X:
            d[x["feet"]], h[x["feet"]] = x["d"], x["h"]
        return once(F, np.isfinite(d), d, h, K)
    X = lines(F, L, st, G, K); one = ones(F, X); O = dict(lines=[dict(x, feet=[int(v) for v in x["feet"]]) for x in X], feet=int(one.sum()), by=by_word(F, one)); low = sum(int(one[x["feet"]].sum()) for x in X if x["h"] - np.median(F["top"][F["wall"] == x["wall"]]) <= K["around"])
    say(f"2. ONE LEVEL LINE A WALL: {len(X)} walls have one, {O['feet']:,} ft of them each once ({low:,} at the wall's known top; {said(O['by'])}); standing out {cuts([x['d'] * FT for x in X], (20, 50, 80))} ft (20 / 50 / 80% of the lines), told to {cuts([x['sd'] * IN for x in X])} in.")
    null = []
    for M in (moved(F, out=1.37), moved(F, out=-1.37)):
        null.append(int(ones(M, lines(M, L, *asked(M, L, K), K)).sum()))
    O["null"] = float(np.mean(null)); say(f"   THE NULL, the same walls moved 4.5 ft in or out: {O['null']:.0f} ft.")
    # (a wall whose line another has told already is asked once; what is no building judges no roof edge, and is told beside)
    again = {x["wall"] for x in X if one[x["feet"]].mean() < .5}; W = [w for w in range(int(F["wall"].max() + 1)) if w not in again]; roofs = [w for w in W if np.mean(F["word"][F["wall"] == w] == 1) > .5]; rest = [w for w in W if w not in roofs]
    O["left"] = left_out(F, L, st, G, K, roof, say, roofs, " (walls that are a building)")
    if rest and any(x["wall"] in rest for x in X):
        O["left_rest"] = left_out(F, L, st, G, K, None, say, rest, " (the other walls, which judge no roof edge)")
    if twin is not None:
        O["twin"] = by_twin(F, X, twin, K, roof, say)
    if ev is not None:
        O["false"] = false_ones(F, X, ev, say, one)
    return O


# ---------------------------------------------------------------- a real lot

def gutters(clean, on, lockbox=False):
    """The clean twin's gutters that may judge place AND height, on the map"""
    import tune_clean as TC
    j = json.load(open(on)); M = np.array(j["M"], float).reshape(4, 4); s = float(np.cbrt(np.linalg.det(M[:3, :3])))
    if j.get("ok") is False:
        raise SystemExit("the placing of the twin on the map says of itself that it is not to be trusted")
    assert .5 < s < 2 and M[2, 1] > .9 * s, "twin-map.json mirrors the yard, or its up is not up"
    T = TC.Clean(clean, box="lock box" if lockbox else ""); k = np.flatnonzero(T.may("eave", "eave_place") & T.may("eave", "eave_height")); E = T.T["e"]; at = lambda p: p @ M[:3, :3].T + M[:3, 3]; a, b = at(E["a"][k].astype(float)), at(E["b"][k].astype(float)); n = (E["normal"][k].astype(float) @ M[:3, :3].T)[:, :2]; n /= np.linalg.norm(n, axis=1, keepdims=True); return [dict(a=x, b=y, n=z) for x, y, z in zip(a, b, n) if np.linalg.norm((y - x)[:2]) > .3]


def roof_at(grid, d):
    import tune_evidence as TE
    G = TE.read_grid(grid); H = np.fromfile(os.path.join(d, "light-roofs.f32"), "<f4").astype(float).reshape(G["h"], G["w"]); return H, G["east"][0], G["north"][0], (G["east"][-1] - G["east"][0]) / (G["w"] - 1), (G["north"][0] - G["north"][-1]) / (G["h"] - 1)


def run(out, made, walks, K, roofs=None, twin=None, evidence=None, lockbox=False, say=print):
    if STANDS:
        say("ASKED THOUGH NOT LAID, where the reference has them (their stretches that matched it themselves): " + ", ".join(sorted(STANDS)) + ".")
    t0 = time.time(); J = json.load(open(os.path.join(made, "lidar-built.json"))); w, h, cm = J["w"], J["h"], J["cellM"]; g = np.frombuffer(zlib.decompress(base64.b64decode(J["ground"])), "<i2").reshape(h, w).astype(float); g[g == -32768] = np.nan; g = g / 100 + J["groundBaseM"]

    def lidar(e, n):                            # (only to put each walk's heights on one zero, as sky_open.py layer does; no wall is measured from it)
        c, r = np.floor(e / cm).astype(int) - J["i0"], np.floor(n / cm).astype(int) - J["j0"]; ok = (c >= 0) & (r >= 0) & (c < w) & (r < h); v = np.full(len(e), np.nan); v[ok] = g[r[ok], c[ok]]; return v
    L, up, (photos, left) = looks_of(walks, lidar, K, say, t0)
    if not len(L["C"]):
        say("NO PHOTO OF A LAID STRETCH: nothing to ask."); return None
    own = [(raw, SO.own_ground(raw)) for raw, _ in walks if up.get(raw) is not None]; own = [np.stack([a[0], a[1], a[2] + up[raw]]) for raw, a in own if a is not None]
    if not own:
        say("NO GROUND OF THE WALKS' OWN: nothing to stand the walls on."); return None
    ground = grounds(*np.concatenate(own, 1)); S, n, off = [], 0, 0
    for i, (raw, _) in enumerate(walks):
        if up.get(raw) is not None:
            try:
                a, b, c = planes_of(raw, up[raw], i, K); S += a; n += b; off += c
            except ValueError as e:
                say(f"   one walk not asked for its planes: {e}")
    R, solid, seen, stood = rims_of(made, lambda p: (lambda v: np.where(np.isfinite(v), v, lidar(*np.asarray(p, float).T)))(ground(p)), K); say(f"[{time.time() - t0:4.0f} s] {photos:,} photos on the map, {left:,} of them of stretches the laying left (NOT TOLD, not asked). {n} wall planes of ARCore's, {off} of them of such stretches. The made map's solid: {solid:,} sq ft, " + ("made without seen-tops, so whose squares are the walks' own is not known: its rims are not asked." if seen is None else f"{seen:,} seen by the walks themselves; {len(R)} straight rims."))
    F = walls_of(S + R, ground, K); F["word"] = words_of(F, L, stood, K); roof = roof_at(*roofs) if roofs else None
    if roof:                                    # (one zero for both, or the rival's heights say nothing)
        import tune_evidence as TE
        q = TE.read_grid(roofs[0]); a, b = np.meshgrid(q["east"][::4], q["north"][::4]); o = lidar(a.ravel(), b.ravel()) - q["ground"][::4, ::4].ravel(); assert np.isfinite(o).sum() < 50 or abs(np.nanmedian(o)) < .3, "the grid's heights and the made map's are not from one zero"
    ev = None; tw = gutters(*twin, lockbox) if twin else None
    if evidence:
        import tune_evidence as TE
        G = TE.read_grid(evidence[0]); ev = (G, np.fromfile(os.path.join(evidence[1], "ev-verdict.u8"), np.uint8).reshape(G["h"], G["w"], G["nz"]))
    O, (st, G_, P, sup, case) = count(F, L, K, say); O["photos"], O["left"] = photos, left; O["over_it"] = stands_over(F, L, st, say) if O["feet"] else {}
    if O["feet"] and (roof or tw):
        O["words_beside"] = beside(F, once(F, (case == 1) | (case == 2), P[:, 0], P[:, 1], K), roof, tw); say("   OF THE EDGE FOUND, ft with, by the wall, " + "; ".join(f"{k}: {said(v)}" for k, v in O["words_beside"].items()) + " (a word about the lidar and the twin; nothing is counted out by it).")
    O["beside"] = beside_lidar(F, L, st, G_, K, roof, say) if roof and O["feet"] else None; O["second"] = second(F, L, st, G_, K, roof, tw, ev, say) if O["feet"] else None
    if O["feet"]:
        O["rule"] = verdict(O, say)
    json.dump(dict(v=1, knobs=K, **O, by_foot=dict(q=F["Q"].round(3).tolist(), n=F["N"].round(4).tolist(), top=F["top"].round(3).tolist(), wall=F["wall"].tolist(), src=F["src"].tolist(), word=F["word"].tolist(), case=case.tolist(), place=np.nan_to_num(P, nan=-999, posinf=999).round(3).tolist())), open(out, "w")); say(f"[{time.time() - t0:4.0f} s] done."); return O


# ---------------------------------------------------------------- made-up houses

def bodies(e, n, turn, w, l, eave, out, pitch, hip=False):
    """A house as two solids of corners, its walls and its roof -> [walls (8, 3), roof (10, 3)], the four faces of wall [(a, b, normal)], its level eaves and its gables' sloping edges [(a (3,), b (3,), normal)]"""
    c, s = math.cos(turn), math.sin(turn); at = lambda x, y, z: np.array([e + c * x - s * y, n + s * x + c * y, z]); q = [(-1, -1), (1, -1), (1, 1), (-1, 1)]; W, L_ = w / 2, l / 2  # noqa: E731
    box = np.array([at(a * W, b * L_, z) for z in (-1, eave) for a, b in q]); X, Y = W + out, L_ + out; r = Y - X if hip else Y; ridge = eave + pitch * X; roof = np.array([at(a * X, b * Y, z) for z in (eave - .15, eave) for a, b in q] + [at(0, -r, ridge), at(0, r, ridge)]); face, line, rake = [], [], []
    for i in range(4):
        (a, b), (g, h) = q[i], q[(i + 1) % 4]; m = np.array([(a + g) / 2, (b + h) / 2]); nn = np.array([c * m[0] - s * m[1], s * m[0] + c * m[1]]); face.append((at(a * W, b * L_, 0)[:2], at(g * W, h * L_, 0)[:2], nn))
        if hip or i % 2:
            line.append((at(a * X, b * Y, eave), at(g * X, h * Y, eave), nn))
        else:
            rake += [(at(a * X, b * Y, eave), at(0, b * Y, ridge), nn), (at(g * X, h * Y, eave), at(0, h * Y, ridge), nn)]
    return [box, roof], face, line, rake


def yard(seed, houses=True):
    """Five houses, bare trees round them (some right behind a roof), a hedge -> dict. houses False: no house at all, five hedges of 7 to 8.5 ft in their places"""
    g = np.random.default_rng(seed); H, F, E, A, seg = [], [], [], [], []
    for k, (e, n) in enumerate(((-17, -9), (13, -12), (-14, 14), (15, 11), (0, 0))):
        w, l = (g.uniform(6.5, 9), g.uniform(9, 14)) if k < 4 else (3.6, 5.); eave = (2.6, 2.9, 5.4, 2.7, 2.35)[k] + g.uniform(-.1, .2); b, f, x, y_ = bodies(e, n, g.uniform(0, 3.14), w, l, eave, g.uniform(.2, .7), g.uniform(.25, .7), hip=k in (1, 3))
        if not houses:
            eave = g.uniform(2.15, 2.6); b, f, x, y_ = bodies(e, n, g.uniform(0, 3.14), .8, g.uniform(8, 12), eave, 0., 0.)[:2] + ([], [])
        H += b; F += [(*y, eave, k) for y in f]; E += x; A += y_
    for _ in range(16):
        x, y = g.uniform(-27, 27, 2); z = g.uniform(8, 15); seg.append((x, y, 0, x, y, z * .8, .15))
        for _ in range(22):
            a, q, h = g.uniform(0, 6.28), g.uniform(1.2, 3.6), g.uniform(.3, .8) * z; p = np.array([x, y, h]); d = np.array([q * math.cos(a), q * math.sin(a), q * g.uniform(.3, .9)]); seg.append((*p, *(p + d), .03)); seg += [(*(p + d * u), *(p + d * u + g.normal(size=3) * [.5, .5, .25] + [0, 0, .3]), .008) for u in g.uniform(.3, 1, 5)]
    hedge = (np.array([-4., 24.]), np.array([5., 25.])); t = hedge[1] - hedge[0]; t /= np.linalg.norm(t); n = np.array([-t[1], t[0]]) * .5; H.append(np.array([[*(p + s_ * n), z] for z in (0, 2.3) for p in hedge for s_ in (-1, 1)])); return dict(solid=H, kind=[1 if houses else 2] * 10 + [2], faces=F, eaves=E, rakes=A, seg=np.array(seg), hedge=(*hedge, -n / .5), g=g)


def outline(P, C, R, f, w, h):
    """A solid's outline in a photo -> its corners (px), or None behind the camera"""
    import cv2
    q = (P - C) @ R; a, b = q[q[:, 2] > .1], q[q[:, 2] <= .1]
    if not len(a):
        return None
    if len(b):                                  # (cut where it passes the camera)
        u = ((.1 - b[:, 2])[:, None] / (a[:, 2][None] - b[:, 2][:, None]))[..., None]; a = np.concatenate([a, (b[:, None] + u * (a[None] - b[:, None])).reshape(-1, 3)])
    return cv2.convexHull(np.round(np.clip(a[:, :2] / a[:, 2:] * f + [w / 2 - .5, h / 2 - .5], -3e4, 3e4) * 16).astype(np.int32))


def named(Y, C, R, f=78., w=72, h=96):
    """The labeller's grid of the same photo: 1 a house, 2 a hedge or a trunk, 0 the rest, near before far"""
    import cv2
    m = np.zeros((h, w), np.uint8); T = [(np.linalg.norm(x[:2] - C[:2]), x) for x in Y["seg"] if x[6] >= .1]
    for d, P, k in sorted([(np.linalg.norm(P[:, :2].mean(0) - C[:2]), i, k) for i, (P, k) in enumerate(zip(Y["solid"], Y["kind"]))] + [(d, x, 0) for d, x in T], key=lambda x: -x[0]):
        if k:
            q = outline(Y["solid"][P], C, R, f, w, h)
            if q is not None:
                cv2.fillConvexPoly(m, q, int(k), shift=4)
        else:
            a, b = (P[:3] - C) @ R, (P[3:6] - C) @ R
            if a[2] > .3 and b[2] > .3:
                p, q = (tuple(int(v) for v in np.clip(x[:2] / x[2] * f + [w / 2, h / 2], -9e3, 9e3)) for x in (a, b)); cv2.line(m, p, q, 2, max(1, int(round(f * 2 * P[6] / d))))
    return m


def shot(Y, C, R, f=520., w=480, h=640):
    """What stands before the sky in one photo -> (h, w) bool, True where the sky is"""
    import cv2
    X, V = np.meshgrid((np.arange(w) + .5 - w / 2) / f, (np.arange(h) + .5 - h / 2) / f); up = (R[2, 0] * X + R[2, 1] * V + R[2, 2]) / np.sqrt(X * X + V * V + 1); m = (up > math.sin(math.radians(2.))).astype(np.uint8)
    for P in Y["solid"]:
        q = outline(P, C, R, f, w, h)
        if q is not None:
            cv2.fillConvexPoly(m, q, 0, shift=4)
    a, b = (Y["seg"][:, :3] - C) @ R, (Y["seg"][:, 3:6] - C) @ R; k = (a[:, 2] > .3) & (b[:, 2] > .3); T = f * 2 * Y["seg"][k, 6] / (.5 * (a[k, 2] + b[k, 2])); a, b = (np.round(np.clip(x[k, :2] / x[k, 2:] * f + [w / 2, h / 2], -9e3, 9e3)).astype(int) for x in (a, b))
    for p, q, t in zip(a, b, T):
        if t > .35:
            cv2.line(m, tuple(int(v) for v in p), tuple(int(v) for v in q), 0, max(1, int(round(t))))
    return m > 0


def strolls(Y, walks=5, shots=150, close=.1):
    """Where each walk's photos are truly taken: round the houses, near and far, the phone turned to the nearest house half of the time; `close`: the share of the photos taken along a wall, 4 to 14 ft from it, the phone tipped up -> by walk [(C, R)]"""
    g, out = Y["g"], []; mid = np.array([np.mean([f[0] for f in Y["faces"][4 * k:4 * k + 4]], 0) for k in range(5)]); inside = lambda p, r: any(cv_in(b[:4, :2], p, r) for b in Y["solid"][:10:2])  # noqa: E731
    for w in range(walks):
        T, along = [], None; a, k = g.uniform(0, 6.28), int(g.integers(5)); r = 8.
        while len(T) < shots:
            a += g.uniform(.1, .22); r = np.clip(r + g.normal() * 1.2, 5, 16)
            if g.random() < .06:
                k = int(g.integers(5))
            p = mid[k] + r * np.array([math.cos(a), math.sin(a)])
            if along is None and g.random() < close / 12:                     # (a dozen photos along one wall)
                along = [Y["faces"][int(g.integers(len(Y["faces"])))], g.uniform(1.3, 4.3), 0]
            if along is not None and g.random() < .95:
                (u, v, n, *_), away, i = along; along = [along[0], np.clip(away + g.normal() * .25, 1.2, 4.6), i + 1] if i < 12 else None; q = u + (v - u) * (i + g.uniform(0, 1)) / 13 + n * away
                if not inside(q, .5):
                    yaw, pit = math.atan2(-n[1], -n[0]) + g.normal() * .4, math.radians(g.uniform(10, 45)); T.append(posed(q, yaw, pit, g)); continue
            if inside(p, .7) or np.abs(p).max() > 30:
                r += 1; continue
            q = mid[k] - p if g.random() < .6 else np.array([-math.sin(a), math.cos(a)]); T.append(posed(p, math.atan2(q[1], q[0]) + g.normal() * .35, math.radians(g.uniform(-5, 32)), g))
        out.append(T)
    return out


def posed(p, yaw, pit, g):
    d = np.array([math.cos(yaw) * math.cos(pit), math.sin(yaw) * math.cos(pit), math.sin(pit)]); x = np.cross(d, [0, 0, 1.]); x /= np.linalg.norm(x); roll = g.normal() * .06; y = np.cross(d, x); return np.array([*p, g.uniform(1.3, 1.75)]), np.stack([x * math.cos(roll) + y * math.sin(roll), y * math.cos(roll) - x * math.sin(roll), d], 1)


def cv_in(q, p, r):
    """Whether a place is within r of a box's floor (q: its corners in order)"""
    s = [(q[(i + 1) % 4] - q[i]) for i in range(4)]; d = [(a[0] * (p - q[i])[1] - a[1] * (p - q[i])[0]) / np.linalg.norm(a) for i, a in enumerate(s)]; return min(d) > -r or max(d) < r


def told(Y, T, shared, each=.02, aim=.3, slip=0., ghosts=True, place=.09, twice=0.):
    """The same as the maps have it: a whole walk out by `shared` m together, planes and all, and its photos each by a little (slip: by much, the case that must fail); each plane off its wall by itself (`place`, m sd); one photo in ten calls the houses hedges and the hedges houses; twice: every piece held once more, so many m behind -> the looks, and the pieces of wall ARCore and the map hold"""
    g = np.random.default_rng(int(Y["g"].integers(1 << 30))); rows, px, S, off, labs = [], [], [], 0, []
    for w, t in enumerate(T):
        d = g.normal(size=3) * [1, 1, .8]; d *= shared / np.linalg.norm(d); tilt = g.normal() * .1
        for i, (C, R) in enumerate(t):
            h = Y.setdefault("sky", {}).get((w, i))
            if h is None:
                h = Y["sky"][w, i] = (SO.hole(shot(Y, C, R)), named(Y, C, R))
            h, b = h; labs.append((np.array([0, 2, 1, 3], np.uint8)[b] if g.random() < .1 else b).ravel())
            a = np.deg2rad([tilt, 0, 0] + g.normal(size=3) * aim / 1.7); U, _, V = np.linalg.svd(np.array([[1, -a[2], a[1]], [a[2], 1, -a[0]], [-a[1], a[0], 1]]) @ R); rows.append((C + d + g.normal(size=3) * (each + slip), U @ V, np.array([520., 520, 240, 320]), np.array([480., 640]), w, 1.7 * i, off, h.shape, sum(b.size for _ in labs[1:]), b.shape)); px.append(h.ravel()); off += h.size
        for i, (a, b, n, eave, _) in enumerate(Y["faces"]):
            near = [c for c, _ in t if .5 < (c[:2] - a) @ n < 9 and 0 < (c[:2] - a) @ (b - a) < (b - a) @ (b - a)]
            if len(near) > 5 and g.random() < .75:
                u = np.sort(g.uniform(0, 1, 2)); u = np.array([u[0] * .4, 1 - (1 - u[1]) * .4]); q = a + u[:, None] * (b - a); top = min(eave - .05, g.uniform(2.1, 3.2)); t_ = (b - a) / np.linalg.norm(b - a); k = np.arange(0, np.linalg.norm(q[1] - q[0]), 1 / FT)[:, None]; p = q[0] + k * t_ + d[:2] + g.normal() * place * n; S.append(dict(p=p, top=np.full(len(p), top + d[2] - g.uniform(0, .15)), t=t_, src=1, walk=w, open=near[0][:2] - p.mean(0)))
                if twice:
                    S.append(dict(S[-1], p=p - twice * n))
    if ghosts:                                  # a wall that is not there, and a hedge that ARCore calls one
        for a, b, h in ((np.array([22., -2]), np.array([22., 6]), 2.4), (*Y["hedge"][:2], 2.25)):
            t_ = (b - a) / np.linalg.norm(b - a); p = a + np.arange(0, np.linalg.norm(b - a), 1 / FT)[:, None] * t_; S.append(dict(p=p, top=np.full(len(p), h), t=t_, src=1, walk=0, open=-a))
    return pack(rows, px, labs), S


def truth_roof(Y, cell=.5):
    """The houses' true roofs as roofs.mjs lays them: a height a half-metre square -> (H, x0, n1, de, dn)"""
    x = np.arange(-32, 32, cell) + cell / 2; E, N = np.meshgrid(x, x[::-1]); H = np.full(E.shape, np.nan); from scipy.spatial import ConvexHull  # noqa: E702
    for P in Y["solid"][1:10:2] if Y["eaves"] else []:
        q = ConvexHull(P).equations; top = np.full(E.shape, np.inf); inn = np.ones(E.shape, bool)
        for a, b, c, d in q:
            if c > 1e-6:
                top = np.minimum(top, -(a * E + b * N + d) / c)
        k = [tuple(v) for v in P[:4, :2]]
        for i in range(4):
            a, b = np.array(k[i]), np.array(k[(i + 1) % 4]); inn &= (b - a)[0] * (N - a[1]) - (b - a)[1] * (E - a[0]) >= 0
        H = np.where(inn, np.fmax(H, top), H)
    return H, x[0], x[-1], cell, cell


def one_yard(seed, shared, K, slip=0., say=lambda s: None, roof_up=0., twin_up=0., close=.1, houses=True, place=.09, twice=0., then=None, _had={}):
    if (seed, close, houses) not in _had:       # (the photos are the same however wrong their cameras are)
        _had.clear(); Y = yard(seed, houses); _had[seed, close, houses] = (Y, strolls(Y, close=close))      # (one yard at a time: its photos are 230 MB)
    Y, T = _had[seed, close, houses]; Y["g"] = np.random.default_rng(seed + 1000); L, S = told(Y, T, shared, slip=slip, place=place, twice=twice); flat = lambda p: np.zeros(len(np.asarray(p).reshape(-1, 2))); F = walls_of(S, flat, K); F["word"] = words_of(F, L, K=K); H, *at = truth_roof(Y); O, (st, G, P, sup, case) = count(F, L, K, say); tw = [dict(a=a + [0, 0, twin_up], b=b + [0, 0, twin_up], n=n) for a, b, n in Y["eaves"]]; O["second"] = second(F, L, st, G, K, (H + roof_up, *at), tw, None, say); O["rule"] = verdict(O, say)  # noqa: E731
    if then:
        O["then"] = then(O, F, L, st, G)
    # by foot: is an edge truly there? (a level eave over that foot; a gable's end has a sloping one)
    f = (case == 1) | (case == 2); f1 = once(F, f, P[:, 0], P[:, 1], K); true = np.zeros(len(f), bool); hang = np.full(len(f), np.nan); high = hang.copy(); which = np.full(len(f), -1)
    for j, (a, b, n) in enumerate(Y["eaves"] + Y["rakes"]):
        t = (b - a)[:2]; m = np.linalg.norm(t); t /= m; r = F["Q"] - a[:2]; k = (r @ t > 0) & (r @ t < m) & (np.abs(r @ n) < 1.2 + twice) & (F["N"] @ n > .9); true |= k; hang[k], high[k] = -(r[k] @ n), a[2] + (r[k] @ t) / m * (b[2] - a[2]); which[k] = 1000 * j + (r[k] @ t * FT).astype(int)
    D = far_of(F, L); can = np.zeros(len(f), bool); feet = lambda on: len(np.unique(which[on & true]))  # noqa: E731      (feet of true edge, each once: by the truth, not by `once`)
    for i in np.flatnonzero(true):              # (could be found: skylines that truly lie on that edge, of two looks apart, of steepnesses .3 apart)
        on = (st[i] >= BELOW) & (np.abs(L["C"][:, 2] + G[i] * (D[i] - hang[i]) - high[i]) < .12 + shared + slip); can[i] = kernels()["times"](on, L["walk"], L["t"], K["apart"]) >= 2 and np.ptp(G[i][on]) > .3
    w = F["word"]; O["truth"] = dict(can=feet(can), eave=feet(true), found=feet(f), told=int((f1 & true).sum()), raw=int((f & true).sum()), other=int((f1 & ~true).sum()), ghost=int((f & (np.abs(F["Q"][:, 0] - 22) < .5) & (F["src"] == 1) & ~true).sum()), right=int((true & (w == 1)).sum()), wrong=int((true & (w == 2)).sum()), out=np.abs(P[f & true, 0] - hang[f & true]) * IN, high=np.abs(P[f & true, 1] - high[f & true]) * IN); return O


def table(K, seeds=(1, 2, 3, 4), say=print):
    """The floors: what this can reach where the truth is known"""
    A, cams, two = {}, (("cameras right", dict(shared=0.)), ("a walk 4 in out", dict(shared=.1016)), ("a walk 8 in out", dict(shared=.2032)), ("each photo 3 ft out by itself", dict(shared=.1, slip=.55))), (("ordinary walks", .1), ("half of it along the walls, tipped up", .5))
    rows = [(f"{a}, {b}", dict(close=c, **d)) for a, c in two for b, d in cams] + [(f"{a}, a walk 4 in out, planes {b} in off", dict(close=c, shared=.1016, place=d)) for a, c in two for b, d in ((1, .03), (7, .18))] + [("NO HOUSE, hedges; half of it along them, cameras right", dict(close=.5, shared=0., houses=False))]
    for s in seeds:
        for name, kw in sorted(rows, key=lambda x: (x[1]["close"], "houses" in x[1])):
            A.setdefault(name, []).append(one_yard(s, K=K, **kw))
    for name, _ in rows:
        R = A[name]; t = [r["truth"] for r in R]; p = lambda k: cuts(np.concatenate([x[k] for x in t]))  # noqa: E731
        g = lambda f: f"{np.mean([f(r) for r in R]):.0f}"; two = [r["second"] for r in R]; m = lambda f: " / ".join(f"{np.median([v[i] for v in map(f, two) if v]):.1f}" for i in (0, 1)) if any(map(f, two)) else "-"; W = WORDS[1]; v = [r["rule"]["count"].split(" (")[0].split()[0].lower() for r in R]  # noqa: E731
        say(f"    | {name} | {g(lambda r: r['asked_by'][W])}, {g(lambda r: r['truth']['eave'])}, {g(lambda r: r['truth']['can'])} | {g(lambda r: r['found_by'][W])} of {g(lambda r: r['at'] + r['over'])} | {g(lambda r: r['truth']['told'])}, {g(lambda r: r['truth']['found'])} | {g(lambda r: r['null_of_building'])} / {g(lambda r: np.mean(np.array(r['null_building'])[1:, 2]))} | {', '.join(f'{v.count(x)} {x}' for x in sorted(set(v)))} | {p('high')} | {p('out')} | {np.mean([x['twin']['gutters'] for x in two]):.1f} | {m(lambda x: x['twin']['height'])} | {m(lambda x: x['twin']['place'])} | {m(lambda x: x['left']['line'])} | {m(lambda x: x['left']['rival'])} |")
    return A


def on_disk(d, K, say):
    """The whole of `run` on files: three walks as the phone sends them, their planes, a made map and its lidar's ground, a roof grid and a clean twin in a frame of its own"""
    import cv2
    import tune_clean as TC
    Y = yard(2); T = strolls(Y, walks=3, shots=110, close=.8); g = Y["g"]; walks = []; AX = np.array([[1., 0, 0], [0, 0, -1], [0, 1, 0]])
    for w, t in enumerate(T):
        pics, labs = [], []
        for C, R in t:
            m = shot(Y, C, R); im = np.where(m[..., None], np.array([205, 170, 140.]), np.array([60, 80, 75.])) + g.normal(size=(*m.shape, 3)) * 2; pics.append(np.clip(im, 0, 255).astype(np.uint8)); b = named(Y, C, R); labs.append(np.where(cv2.resize(m.astype(np.float32), (72, 96), interpolation=cv2.INTER_AREA) > .5, 1, np.array([0, 2, 3], np.uint8)[b]).astype(np.uint8))
        raw = SO._on_disk(d, str(w + 1), t, pics, labs, (480, 640, 520.), zero=.7 * w, laid=True, slope=0.); walks.append((raw, raw)); P = []
        if w == 0:                              # (the yard labeller's grids beside the phone's, whose kinds are another list)
            json.dump(dict(kinds=["other", "shrub", "sky", "building"]), open(os.path.join(raw, "yard-kinds.json"), "w"))
            for i, b in enumerate(labs):
                np.r_[np.array([72, 0, 96, 0], np.uint8), np.array([0, 2, 3, 1], np.uint8)[b].ravel()].tofile(f"{raw}/key-{i:04d}.yk")
        for i, (a, b, n, eave, _) in enumerate(Y["faces"]):
            near = min(t, key=lambda c: np.linalg.norm(c[0][:2] - (a + b) / 2)); o = near[0][:2] - (a + b) / 2
            if o @ n > 0 and np.linalg.norm(o) < 12:          # (its middle where that camera was nearest: laid by that moment)
                P.append([i, 2, 1, [round(float(v), 3) for x in ((*a, -.2 - .7 * w), (*b, -.2 - .7 * w), (*b, eave - .15 - .7 * w), (*a, eave - .15 - .7 * w)) for v in AX.T @ np.array(x)]])
        json.dump(dict(planes=P + [[99, 0, 1, [0.] * 12]]), open(os.path.join(raw, "planes.json"), "w"))
    o = json.load(open(os.path.join(walks[1][0], "onref.json"))); late = o["windows"][len(o["windows"]) * 3 // 4]["c"]
    for x in o["windows"]:                      # (the last quarter of a walk: a part the laying left)
        x["sd"] = None if x["c"] >= late else x["sd"]
    json.dump(o, open(os.path.join(walks[1][0], "onref.json"), "w")); made = os.path.join(d, "map"); os.makedirs(made); lid = SO._lidar_file(os.path.join(made, "lidar-built.json"), (-34, -34, 34, 34), lambda e, n: 0 * e, lambda e, n: (0 * e, 0 * e), lambda e, n: 0 * e); H, x0, n1, de, dn = truth_roof(Y)
    J = json.load(open(lid)); J["groundBaseM"] = 0.; json.dump(J, open(lid, "w")); c = J["cellM"]; jj, ii = np.mgrid[0:J["h"], 0:J["w"]]; e, n = (J["i0"] + ii + .5) * c, (J["j0"] + jj + .5) * c; K4, seen = np.zeros(e.shape, np.uint8), np.zeros(e.shape, np.uint8); z = lambda a: base64.b64encode(zlib.compress(a.astype(np.uint8).tobytes())).decode()  # noqa: E731
    for k in range(5):
        q = Y["solid"][2 * k][:4, :2]; inn = np.ones(e.shape, bool)
        for i in range(4):
            a, b = q[i], q[(i + 1) % 4]; inn &= (b - a)[0] * (n - a[1]) - (b - a)[1] * (e - a[0]) >= 0
        K4[inn] = 4; seen[inn] = 0 if k == 1 else 22      # (one house the walks never saw stand: its rim is not theirs)
    st = dict(cellM=c, i0=J["i0"], j0=J["j0"], w=J["w"], h=J["h"], kinds=z(np.where(K4 > 0, K4, 255)), tops=z(K4), seenTops=z(seen)); json.dump(st, open(os.path.join(made, "structures.json"), "w"))
    grid = os.path.join(d, "grid"); os.makedirs(grid); h, w = H.shape; json.dump(dict(w=w, h=h, nz=40, z0=-1., dz=.5), open(os.path.join(grid, "grid.json"), "w")); (x0 + de * np.arange(w)).astype("<f4").tofile(os.path.join(grid, "grid-east.f32")); (n1 - dn * np.arange(h)).astype("<f4").tofile(os.path.join(grid, "grid-north.f32")); np.zeros((h, w), "<f4").tofile(os.path.join(grid, "grid-ground.f32")); H.astype("<f4").tofile(os.path.join(grid, "light-roofs.f32"))
    np.where(np.arange(40) * .5 - 1 > 8, 3, 1).astype(np.uint8)[None, None].repeat(h, 0).repeat(w, 1).tofile(os.path.join(grid, "ev-verdict.u8"))
    M = np.array([[.8, 0, -.6, 3.], [-.6, 0, -.8, -2.], [0, 1., 0, .4], [0, 0, 0, 1]]); I = np.linalg.inv(M); at = lambda p: p @ I[:3, :3].T + I[:3, 3]; E = Y["eaves"]; f = TC.LOCK  # noqa: E731
    TC.write_clean(os.path.join(d, "clean.npz"), dict(e=dict(a=at(np.array([x[0] for x in E])), b=at(np.array([x[1] for x in E])), normal=np.array([[*x[2], 0] for x in E]) @ I[:3, :3].T, judges=np.full(len(E), TC.BIT["eave_place"] | TC.BIT["eave_height"], np.uint32), fold=np.r_[f, np.full(len(E) - 1, f - 1)])), dict(v=1)); json.dump(dict(M=M.ravel().tolist(), ok=True), open(os.path.join(d, "twin-map.json"), "w"))
    argv = [sys.executable, "-I", os.path.abspath(__file__), "run", os.path.join(d, "out.json"), made, *[x for w_ in walks for x in ("--walk", *w_)], "--roofs", grid, grid, "--twin", os.path.join(d, "clean.npz"), os.path.join(d, "twin-map.json"), "--evidence", grid, grid, "--jobs", "2"]; import subprocess  # noqa: E702
    q = subprocess.run(argv, capture_output=True, text=True); assert q.returncode == 0, (q.stdout[-1500:], q.stderr[-2500:]); [say("    " + x) for x in q.stdout.splitlines()]; O = json.load(open(os.path.join(d, "out.json"))); assert len(gutters(os.path.join(d, "clean.npz"), os.path.join(d, "twin-map.json"))) == len(E) - 1 and np.allclose(gutters(os.path.join(d, "clean.npz"), os.path.join(d, "twin-map.json"), True)[0]["a"], E[0][0])
    v = O["over_it"]["all"]; assert sum(v.values()) > 200 and v["sky"] + v["a plant or a tree"] + v["no name"] > .5 * sum(v.values()) and v["the ground"] == 0, v
    # A WALK THE REFERENCE PUT: the same places, without a word of when or how sure; not asked, and asked by name, but for what it says was carried on
    f = os.path.join(walks[2][0], "onref.json"); was = open(f).read(); o = json.loads(was); t = np.linspace(o["windows"][0]["t"], o["windows"][-1]["t"], 50); cs = [x["c"] for x in o["windows"]]; cut = cs[len(cs) // 2]
    json.dump(dict(o, by="the reference", windows=[{**{k: x[k] for k in ("c", "M")}, **({"sd": None} if x["c"] > cut else {})} for x in o["windows"]]), open(f, "w")); assert not laid_at(walks[2][0], t).any(); m = re.search(r"(\d+)$", walks[2][0]).group(1); STANDS.add(m); s = laid_at(walks[2][0], t); STANDS.discard(m); assert s[:20].all() and not s[-20:].any(), s; open(f, "w").write(was)
    out, bare = q.stdout, dict(st); bare.pop("seenTops"); json.dump(bare, open(os.path.join(made, "structures.json"), "w")); q = subprocess.run(argv[:argv.index("--roofs")], capture_output=True, text=True); assert q.returncode == 0 and "not asked" in q.stdout and "0 by the map's solid rims" in q.stdout, (q.stdout[-900:], q.stderr[-900:]); return O, out, Y


def selftest(say=print, quick=False):
    import shutil
    import tempfile
    K, t0 = dict(KNOBS), time.time(); seeds = (1, 2) if quick else (1, 2, 3); tot = lambda R, k: sum(r["truth"][k] for r in R); b = WORDS[1]; get = lambda R, k: sum(r[k] for r in R)  # noqa: E731
    mid = lambda R, k, q: float(np.percentile(np.concatenate([r["truth"][k] for r in R]), q))  # noqa: E731
    global line_of
    real, low, A = line_of, dict(RULE, columns=20, walls=1, walks=1), dict(right=[], four=[], eight=[], slip=[], up=[])

    def raised(*a, **k):                        # (a wrong line: every one 4 ft too high)
        v = real(*a, **k); return v and dict(v, h=v["h"] + 1.22)

    def lines_told(O, F, L, st, G):             # (the rule's word on the lines as they are and raised, with no rival to give them away)
        global line_of
        out = []
        try:
            for g in (real, raised):
                line_of = g; out.append(verdict(dict(O, second=dict(left=left_out(F, L, st, G, K, None, lambda s: None))), lambda s: None, low)["line"])
        finally:
            line_of = real
        return out
    for s_ in seeds:
        for n, kw in dict(right=dict(shared=0., then=lines_told), four=dict(shared=.1016, then=lines_told), eight=dict(shared=.2032), slip=dict(shared=.1, slip=.55), up=dict(shared=0., twin_up=.5, roof_up=.6)).items():
            A[n].append(one_yard(s_, K=K, close=.5, **kw))
    up = A.pop("up")
    for n, R in A.items():
        say(f"  {n}: of {tot(R, 'eave')} ft of true edge over the walls, {tot(R, 'can')} could be told, {tot(R, 'found')} were, {tot(R, 'other')} elsewhere ({tot(R, 'ghost')} at the wall that is not there); moved walls 4.5-6 ft {get(R, 'null_out'):.0f}; {', '.join(r['rule']['count'] for r in R)}" + (f"; high {mid(R, 'high', 50):.1f} / {mid(R, 'high', 80):.1f}, out {mid(R, 'out', 50):.1f} / {mid(R, 'out', 80):.1f} in" if tot(R, "found") else ""))
    r, f, e, x = (A[k] for k in ("right", "four", "eight", "slip")); assert tot(r, "found") > .35 * tot(r, "can") and tot(f, "found") > .2 * tot(f, "can"), "edges that stand against the sky are not found"
    for R in (r, f, e):
        assert tot(R, "other") <= .1 * tot(R, "found") and tot(R, "ghost") == 0, "an edge where none is"
        assert get(R, "null_out") < .34 * tot(R, "found"), "moved walls find as much"
        assert tot(R, "right") > .85 * (tot(R, "right") + tot(R, "wrong")), "walls of houses are not called so"
    assert mid(r, "high", 50) < 6 and mid(r, "out", 50) < 8 and mid(r, "high", 50) < mid(e, "high", 50), "a found edge is not where it is, or wrong cameras do not show"
    assert tot(x, "found") < .25 * tot(r, "found") and not any("PASSES" in q["rule"]["count"] for q in x), "THE CASE THAT MUST FAIL: photos each 3 ft out by themselves still give edges"
    assert all(get(R, "plain") > get(R, "at") for R in (r, f))
    L = [q["second"] for q in r]; assert sum(q["feet"] for q in L) > 40 and sum(q["null"] for q in L) < .34 * sum(q["feet"] for q in L), "no lines, or as many on moved walls"; h = lambda R, *k: [q["second"][k[0]][k[1]][0] for q in R if q["second"][k[0]][k[1]]]  # noqa: E731
    # NO HOUSE ON THE LOT: hedges of 7 to 8.5 ft that ARCore calls walls stand against the sky as cleanly as any roof. All of that is found, and none of it is roof edge
    no = [one_yard(s, K=K, close=.5, shared=0., houses=False) for s in ((21, 22) if quick else (21, 22, 23))]; every = get(no, "at") + get(no, "over"); ours = sum(q["found_by"][b] for q in no); say(f"  no house, five hedges: {every} ft of edge found, {ours} of it on what the labels call a building; {', '.join(q['rule']['count'] for q in no)}")
    assert every > 60 and ours <= .05 * every and all(q["rule"]["count"] == "CLOSED" for q in no), "hedges are counted as roof edge"
    # EVERY WALL HELD TWICE, 14 and 20 in apart: both lines find the same eave, and each foot of it is one foot
    held = {.36: [], .51: []}
    for s_ in (11, 12):
        for m in held:
            held[m].append(one_yard(s_, K=K, close=.5, shared=.1016, twice=m))
    for m in held:
        two = held[m]; say(f"  every wall held twice, {m * IN:.0f} in apart: {tot(two, 'raw')} ft found by both lines, {tot(two, 'told')} each once, over {tot(two, 'found')} ft of true edge")
        assert tot(two, "raw") > 1.2 * tot(two, "found") and abs(tot(two, "told") - tot(two, "found")) <= .05 * tot(two, "found") + 2, "one foot of edge is counted twice"
    # A WRONG LINE: every line 4 ft too high, no rival given. The sky under it is the very sign of it, and the rule must say so
    tells = [[q["then"][i] for q in r + f] for i in (0, 1)]
    bad = "FAILS (sky"; say(f"  lines as found, no rival, told as too high in {sum(v.startswith(bad) for v in tells[0])} of {len(tells[0])} yards; raised 4 ft in {sum(v.startswith(bad) for v in tells[1])}")
    assert not any(v.startswith(("PASSES", "at 10")) for v in tells[0] + tells[1]) and sum(v.startswith(bad) for v in tells[1]) >= len(r) and sum(v.startswith(bad) for v in tells[0]) <= 1, tells
    assert np.median(h(r, "twin", "height")) < 8 < 13 < np.median(h(up, "twin", "height")), "the twin's gutters judge nothing"
    if h(r, "left", "rival"):
        assert np.median(h(up, "left", "rival")) > np.median(h(r, "left", "rival")) + 6 and np.median(h(up, "left", "line")) < 9, "a lidar roof 2 ft too high is not told, or it moves the walks' line"
    d = tempfile.mkdtemp(prefix="eaves-")
    try:
        say("  the whole of it on files:"); O, out, Y = on_disk(d, K, say)
    finally:
        shutil.rmtree(d, ignore_errors=True)
    assert O["left"] > 10 and O["photos"] > 200 and O["at"] + O["over"] >= 5 and O["null_out"] < .5 * (O["at"] + O["over"]) and {1, 2, 3} <= set(O["by_foot"]["src"]) and O["asked_by"][b] > .8 * sum(O["asked_by"].values()), O
    assert all(len(v) < 890 for v in out.splitlines()) and not re.search(r"raw-|key-|\d\.\d{4}", out), "a line of the log too long, or with what it may not hold"
    say(f"eaves self-test: true edges found, each foot once; moved walls, a wall that is not there and a lot of hedges with no house give no roof edge; cameras 3 ft out break it, and a line 4 ft too high is told ({time.time() - t0:.0f} s)")


if __name__ == "__main__":
    a = sys.argv[1:]; K = dict(KNOBS)
    if a[:1] == ["--selftest"]:
        selftest(quick=a[1:] == ["quick"]); sys.exit(0)
    if a[:1] == ["--table"]:
        table(K, tuple(range(1, 1 + int(a[1])))); sys.exit(0)
    if a[:1] == ["--knobs"]:                    # (whether these are words it knows: asked by tune-measure.sh before anything is fetched)
        for k, v in zip(a[1::2], a[2::2]):
            if k[2:] not in KNOBS or not re.fullmatch(r"\d*\.?\d+", v):
                raise SystemExit(f"not a word this knows: {k[2:]}={v}")
        sys.exit(0)
    walks, rest, kw, i = [], [], {}, 1
    while i < len(a):
        if a[i] == "--walk":
            walks.append((a[i + 1], a[i + 2])); i += 3
        elif a[i] in ("--roofs", "--twin", "--evidence"):
            kw[a[i][2:]] = (a[i + 1], a[i + 2]); i += 3
        elif a[i] == "--stands":
            assert re.fullmatch(r"\d{13}", a[i + 1]), "--stands <walk>"; STANDS.add(a[i + 1]); i += 2
        elif a[i] == "--lockbox":
            kw["lockbox"] = True; i += 1
        elif a[i].startswith("--") and a[i][2:] in KNOBS and i + 1 < len(a):
            K[a[i][2:]] = type(KNOBS[a[i][2:]])(float(a[i + 1])); i += 2
        elif a[i].startswith("--"):
            raise SystemExit(f"no such knob: {a[i][2:]}")
        else:
            rest.append(a[i]); i += 1
    if a[:1] == ["run"] and len(rest) == 2 and walks:
        sys.exit(0 if run(rest[0], rest[1], walks, K, **kw) else 1)
    print("eaves: run <out.json> <made map's folder> --walk <raw> <photos> .. [--roofs <grid> <dir>] [--twin <clean.npz> <twin-map.json>] [--evidence <grid> <dir>] | --selftest [quick]"); sys.exit(1)
