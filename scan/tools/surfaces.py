"""
THE GROUND AS THE WALK SAW IT: PAVING AND GRASS ON THE MAP (core session, 2026-11-24). The owner: "Until the next walk,
what's next? Lawn shape refinement and driveway marking?" -- the goal's "automatically refine the lawn trace".

The lidar's ground alone could not say which strip was the drive (SCAN-PLAN 24: two readings, two different strips).
The walk's own GROUND points carry the phone's labels (ARCore: road, sidewalk, terrain), and the pictures' vote
(view-kind.bin: paved, grass, bare ground). Put on the map by the walk's corners (fit.json), one foot square at a time:
  - a square is PAVED or GRASS when 3 points or more say so and twice as many as say the other;
  - against the TRACED LAWN (lawn.json, the map record's own shapes in the map's metres, lawn-prep.mjs): grass the walk
    saw outside the trace (lawn missing from it) and paving inside it (the trace runs over paving);
  - the paving's pieces, largest first, and for each its longest straight run of one width: the owner's drive is known
    by tape measure (SCAN-PLAN 23), so its width is the check.

Counts, areas and widths only: no places (the repository and its logs are public).

  python scan/tools/surfaces.py <twin dir>
"""
import base64
import json
import os
import sys
import zlib

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import trunks as TR  # noqa: E402
from tune_new import FILL_M, FILL_TOP, LENS, WALL_IN, number  # noqa: E402  (numbers on trial: the rules as they stand unless TUNE_NEW says)

FT = 3.28084
CELL = 0.3048          # m: a foot
GROUND_M = 0.2         # m: a ground point is within this of the ground under it
MIN_PTS = 3            # points to call a square
BARE_MIN_SQFT = 4      # a bare patch this big or more is not grass (the owner, 2026-11-24)
PHONE_PAVED, PHONE_GRASS = (5, 6), (7,)    # labels-NNNN.bin byte 0 is ARCore's label + 1: road 5, sidewalk 6, terrain 7


def ftin(m):
    inch = int(round(m * 39.3701))
    return f"{inch // 12} ft {inch % 12} in"


def inside(rings, x, y):
    """Points (x, y) inside any ring (even-odd), vectorised."""
    out = np.zeros(len(x), bool)
    for r in rings:
        r = np.asarray(r, float)
        if len(r) < 3:
            continue
        xi, yi = r[:, 0], r[:, 1]
        xj, yj = np.roll(xi, 1), np.roll(yi, 1)
        for a, b, c, dd in zip(xi, yi, xj, yj):
            cond = ((b > y) != (dd > y)) & (x < (c - a) * (y - b) / np.where(dd - b == 0, 1e-12, dd - b) + a)
            out ^= cond
    return out


def pieces(mask):
    """8-neighbour pieces of a bool grid, after a one-square closing (a gap of a foot is not a break)."""
    from scipy import ndimage
    m = ndimage.binary_closing(mask, structure=np.ones((3, 3)), iterations=1) | mask
    lab, n = ndimage.label(m, structure=np.ones((3, 3)))
    return lab, n


def straight_width(cells, pts=None):
    """A piece's longest straight run of one width: turned to the piece's own long axis (from its squares), a foot at
    a time along it, the width across each foot from the paved POINTS in it (four times their median distance from
    their middle, as for anything spread evenly across; 20 points at the least, pooled over nine feet; the squares' own edges lose about a foot, since a square half on
    paving is not called); the longest run within 15 in of its own middle (the points' own scatter is about a foot).
    -> (median width m, run length m, cross-sections) or None."""
    if len(cells) < 30:
        return None
    mu = cells.mean(0)
    c = cells - mu
    w, v = np.linalg.eigh(np.cov(c.T))
    ax = v[:, np.argmax(w)]
    nrm = np.array([-ax[1], ax[0]])
    along = c @ ax
    b0, b1 = int(np.floor(along.min() / CELL)), int(np.floor(along.max() / CELL))
    if pts is not None and len(pts) >= 50:
        pa, pc = (pts - mu) @ ax, (pts - mu) @ nrm
        pb = np.floor(pa / CELL).astype(int)
    else:
        pa, pc, pb = along, c @ nrm, np.floor(along / CELL).astype(int)
    widths = []
    for b in range(b0, b1 + 1):
        q = pc[(pb >= b - 4) & (pb <= b + 4)]             # the nine feet round this one, pooled
        # paving fills its width evenly, so points across it are spread evenly: the width is four times their median
        # distance from their middle (unbiased however few they are; a stray point outside hardly moves it)
        widths.append(np.nan if len(q) < 20 else 4 * np.median(np.abs(q - np.median(q))))
    widths = np.array(widths)
    best = (0, 0, 0)
    for i in range(len(widths)):
        if not np.isfinite(widths[i]):
            continue
        for j in range(i + 1, len(widths) + 1):
            seg = widths[i:j]
            if not np.isfinite(seg).all():
                break
            med = np.median(seg)
            if np.abs(seg - med).max() > 1.25 / FT:
                break
            if j - i > best[1] - best[0]:
                best = (i, j, med)
    if best[1] - best[0] < 5:
        return None
    return best[2], (best[1] - best[0]) * CELL, best[1] - best[0]


def share_width(cells, pav_pts, gra_pts, reach=4.0, binw=0.1):
    """The same run of width, from the SHARE of paved points across (2026-11-25). The width above is four times the
    points' median distance from their middle, right only when they lie evenly across; a picture's cast cells are
    thick by the walker and thin far off, which pulls it narrow, and it sees only the points on the piece's own
    squares. Here every paved and grass point within `reach` of the piece's long axis is binned across it, 4 in at a
    time, nine feet pooled along; the width at a foot is the unbroken run of bins through the paving's middle where
    paving has half the points or more (3 at the least; one empty bin is not a break).
    -> (median width m, run length m, cross-sections) or None."""
    if len(cells) < 30 or len(pav_pts) < 50:
        return None
    mu = cells.mean(0)
    c = cells - mu
    w, v = np.linalg.eigh(np.cov(c.T))
    ax = v[:, np.argmax(w)]
    nrm = np.array([-ax[1], ax[0]])
    along = c @ ax
    off0 = np.median(c @ nrm)
    b0, b1 = int(np.floor(along.min() / CELL)), int(np.floor(along.max() / CELL))
    nb = int(round(2 * reach / binw))
    def split(pts):
        a_, x_ = (pts - mu) @ ax, (pts - mu) @ nrm - off0
        ok = np.abs(x_) < reach
        return np.floor(a_[ok] / CELL).astype(int), np.clip(((x_[ok] + reach) / binw).astype(int), 0, nb - 1)
    pb, px = split(pav_pts)
    gb, gx = split(gra_pts) if len(gra_pts) else (np.zeros(0, int), np.zeros(0, int))
    widths = []
    for b in range(b0, b1 + 1):
        hp = np.bincount(px[(pb >= b - 4) & (pb <= b + 4)], minlength=nb)
        hg = np.bincount(gx[(gb >= b - 4) & (gb <= b + 4)], minlength=nb)
        paved = (hp >= 3) & (hp >= hg)
        empty = (hp + hg) == 0
        if not paved.any():
            widths.append(np.nan)
            continue
        # start at the paved bin nearest the piece's own middle, grow both ways over paved bins and single empty ones
        idx = np.flatnonzero(paved)
        m = idx[np.argmin(np.abs(idx - nb // 2))]
        lo = hi = m
        while lo > 0 and (paved[lo - 1] or (empty[lo - 1] and lo > 1 and paved[lo - 2])):
            lo -= 1
        while hi < nb - 1 and (paved[hi + 1] or (empty[hi + 1] and hi < nb - 2 and paved[hi + 2])):
            hi += 1
        widths.append(np.nan if lo == 0 or hi == nb - 1 else (hi - lo + 1) * binw)   # ran off the reach: not a width
    widths = np.array(widths)
    best = (0, 0, 0)
    for i in range(len(widths)):
        if not np.isfinite(widths[i]):
            continue
        for j in range(i + 1, len(widths) + 1):
            seg = widths[i:j]
            if not np.isfinite(seg).all():
                break
            med = np.median(seg)
            if np.abs(seg - med).max() > 1.25 / FT:
                break
            if j - i > best[1] - best[0]:
                best = (i, j, med)
    if best[1] - best[0] < 5:
        return None
    return best[2], (best[1] - best[0]) * CELL, best[1] - best[0]


# THE GROUND'S OWN COLOUR (2026-11-26; the owner: "work on the bare ground"). The phone's "terrain" is grass, bare soil,
# woodchips, moss and fallen leaves alike. The picture's colour at the point tells green from brown: GREEN is turf;
# BROWN is porous ground or fallen leaves, which colour cannot tell apart, so brown under or near a tree is LEAVES and is
# not called at all (the owner: "we shouldn't really guess what's under the leaves... We can see what's in between
# leaves, but only when we can see what's between them": a green square among the leaves is still turf).
COLOUR_UNKNOWN, COLOUR_GREEN, COLOUR_BROWN, COLOUR_OTHER = 0, 1, 2, 3
LEAF_REACH_FT = 6      # brown within this of a plant the walks saw (3 ft up or more) is taken for fallen leaves
PLANT_GROUND_DM = 3    # a plant whose lowest part is this near the ground STANDS on the square: no ground is called there


def colour_class(rgb):
    """(n, 3) uint8 -> class per row: green, brown, other (grey, dark, sky-bright), by hue and saturation."""
    c = rgb.astype(np.float64) / 255.0
    mx, mn = c.max(1), c.min(1)
    v, s = mx, np.where(mx > 0, (mx - mn) / np.maximum(mx, 1e-9), 0)
    r, g, b = c[:, 0], c[:, 1], c[:, 2]
    d = np.maximum(mx - mn, 1e-9)
    h = np.where(mx == r, ((g - b) / d) % 6, np.where(mx == g, (b - r) / d + 2, (r - g) / d + 4)) * 60
    out = np.full(len(c), COLOUR_OTHER, np.uint8)
    ok = (v >= 0.10) & (v <= 0.97) & (s >= 0.12)
    out[ok & (h >= 55) & (h <= 170)] = COLOUR_GREEN
    out[ok & ((h < 52) | (h >= 340))] = COLOUR_BROWN
    return out


REACH, SMOOTH, COLOUR, ADE = 8.0, False, False, False   # set from the command line in main()
CAST_MAX_M = 8.0       # m: a picture's depth cell is cast onto the ground only this near (the depth is off 3-6% of the distance)
CAST_CONF = 0.3        # the least depth confidence for a cast cell
STRUCT_TOP_M = 4.0     # m: built cells this high over the ground at most are put down onto their squares
# WHAT IS SOLID (2026-11-27, after the owner's eyes on the first map: "a wood line; some trees, tree trunks maybe; most of
# the large deck in the back (none of which is called open structure); a fairly wide area bulging out from real walls;
# random small patches in the middle of the lawn and driveway")
BUILT_MAX_M = 5.0      # m: a picture's built cell counts only this near (at 8 m the depth is off up to half a metre)
NOT_BUILT = (1, 3, 6, 9, 10)   # the phone's own labels that veto the large labeller's "built": sky, tree, terrain, car, person
STAND_M = 0.4          # m: a wall stands up: its cells over a square span this much height (10th to 90th percentile)
STAND_TOP_M = 0.6      # m: and reach this high
FLAT_M = 0.4           # m: a deck's boards are flat: their cells span less than this
DECK_M = (0.3, 1.8)    # m: the boards' height over the ground
DECK_MIN_SQFT = 16     # a deck is bigger than a table or a car's hood
FLOOR_FILL_FT = 3      # an ARCore floor fills a deck's gaps only this near boards seen (labelled, or lying flat)
# A DECK BY ITS LABEL (--deck-label, 2026-11-28): where the yard labeller labelled the pictures (taught on the owner's
# names, deck 90% of their cells; docs/SCAN-PLAN.md 106), a square whose built cells are this share or more a floor's
# (boards, steps, railings) is a deck at any height and however its railings spread its cells: the owner's deck has two
# levels, "about 5 feet off the ground and another that's about 10 feet", and the upper one was over DECK_M
DECK_LABEL_SHARE = 0.6
# A POOL (the owner, 2026-11-28: "Pool is a bit different though, that needs its own class"): the yard labeller's kind 11.
# A square is pool where its pool cells are MIN_PTS or more, at least as many as every other labelled cell on it, from
# two sources or more; pieces under POOL_MIN_SQFT are dropped (a puddle, a bucket, a blue tarp seen once).
POOL_K = 11
TREE_KIND = 6  # the second labeller's tree (ground_labels.py KIND_NAMES): in the together file it is thinned with the ground, not with the rest
POOL_LOW_M = -1.5
POOL_MIN_SQFT = 12
HALO_SHARE = 0.2       # a solid square holds at least this share of the most cells on a square within 2 ft (else a wall's smear)
# A WALL THINNED ACROSS ITS OWN RUN, on trial (2026-12-23, docs/TWIN-TUNING.md 6.16): HALO_SHARE measures a square against the most
# crowded one near it in ANY direction, so a well-seen piece of a wall puts out a less-seen piece beside it, while a scatter of a
# foot either side of the wall stays (0.42 sq ft of false solid a foot of wall against the twin). With TUNE_NEW=thinwall=0.7 a square on
# something drawn out is measured only against those ACROSS the way it runs. 0: not done.
THIN_ACROSS = next((float(w.split("=")[1]) for w in os.environ.get("TUNE_NEW", "").replace(",", " ").split() if w.startswith("thinwall=")), 0.0)
THIN_RUN = 0.35        # how drawn out the squares round a square are (0 round, 1 a line) before they have a run to be thinned across


# THE LIDAR'S SHAPES, CHECKED BY THE WALKS (2026-11-27; the owner: "the lidar shapes are really good, but they have some
# fuzziness at edges, lidar doesn't actually know how far in the walls sit, and it can get confused when trees touch the
# building"): surfaces.py --lidar
LIDAR_BAND_FT = 6      # the walks' walls within this of a lidar shape's edge, in or out, are that shape's walls
WALL_OUT_MAX_FT = 1    # but a wall moves the edge OUT by no more than this (the lidar's outline is good; the bulges were walls seen out of place)
WALL_IN_MAX_FT = 4     # and IN by no more than this (eaves)
ADD_AGREE_FT = 1.5     # ...unless two walks or more put it further out and agree within this: an addition since the flight
BUILT_FIT_M = number("builtfit", 0.3)      # a walk whose corners agree no better than this (m) gives no built things (TUNE_NEW builtfit=; study word loose-built: they are witnesses, LOOSE_OF)
BY_OTHERS = ("the reference", "the walks together")      # fit.json by: placed by the map's reference, or by the other walks (walk_graph.py): in place whatever its own corners say
YARD_MAX_M = 8.0       # the yard labels' cells counted this near the camera
YARD_CELLS = []        # (x, z session, label) of the walk being read, filled by cast_pictures, moved onto the map by load_walk
YARD_MAP = []          # (east, north, label) of every walk on the map
# THE 3D VIEW OF EVERY WALK TOGETHER (--cloud FILE; 2026-11-29, the owner: "a page where I can see the 3d points every
# (accepted and aligned) walk together. And make it so I can toggle the points on and off for individual walks", and
# faster than the one walk's view): every depth cell the pictures cast, placed on the map as the map's own squares are,
# one a CLOUD_VOX_M cube a walk (a cell the map used wins its cube), in one file the page reads whole
CLOUD_ON = False
CLOUD_VOX_M = 0.0762   # 3 in
# NO CAP (the owner, 2026-11-29: "I don't need there to be a cap at all, I just wanted to make an effort to reduce the
# size"): None keeps every walk at CLOUD_VOX_M; a number thins the tiers to it (section 122's way)
CLOUD_CAP = None
CLOUD_CELLS = []       # the walk being read: (x, height over its ground, z session; kind; used; rgb; depth's quality; its ground's height, session; its camera x, y, z session; its picture; filled; the raw depth's confidence 0-255), thinned as it goes
ASK_GOOD = []          # (the word surface) beside each of ASK_PICS its raw cells the map itself would take: named by the phone, sure, not the labeller's sky
ASK_GROUND = []        # (ground-even, even-why) beside each of ASK_PICS, in the same order: its cells the labeller calls turf, porous or paved
ASK_PICS = []          # the words asked, asked-apply (asked.py): each picture's camera and raw depth, in the walk's own frame: (picture, seconds, camera to session, lens, across, down, range)
CLOUD_MAP = []         # each walk on the map: {name, e, n, h, kind, used, rgb, q, gy}
# THE WEAKER DEPTH UNTIL BETTER IS SEEN (the owner, 2026-11-29: "I just want to leave things open for still being able
# to use points that are still weak when there's not better points available. So basically, use less accurate depth
# points unless/until more accurate points are available"; docs/SCAN-PLAN.md 127-128): a cell's depth is the better for
# being seen from under BETTER_NEAR_M and for being the phone's raw depth, not the smoothed depth's fill (q 0-2). Among
# the cells the map used (its ground, its built things, each apart), a cell is left out of the together file where
# BETTER_MIN cells of better depth share a BETTER_BLOCK_M block within BETTER_REACH blocks of it (across, up)
BETTER_NEAR_M = 6.0
BETTER_BLOCK_M = 0.3048
BETTER_MIN = 4
BETTER_REACH = (2, 1)
# NOT IN THE FILE (the owner, 2026-11-29 about 10:30 pm, on the first file made by it: "Indecipherable... There's solid
# straight lines of dots showing well into the center of my house, a good 15 feet away from any wall it could've seen"):
# it took away the weaker cells that agreed with the better ones and left the weaker ones that stood alone, the very
# ones most likely wrong. Measured still (the wall study's line); left out of the file until it also asks whether a
# cell stands where better ones say there is only air (docs/SCAN-PLAN.md 130)
BETTER_ON = False
# THE DEPTH THAT LOOKED THROUGH A WALL (docs/SCAN-PLAN.md 132-133; the owner, 2026-11-29: "solid straight lines of dots
# showing well into the center of my house, a good 15 feet away from any wall it could've seen"): 76% of the built
# points over 6 ft inside the lidar's buildings were far, filled depth. A cell of weaker depth (not both near and raw)
# whose line from its own camera passes, more than OCC_GAP_M before it, through a OCC_VOX_M block where OCC_MIN built
# cells of the best depth of the same walk stand, could not have been seen: it is left out. Only built cells stop a
# line (a line skims the ground), and the gap keeps a wall's own far cells seen along it (under about 14 degrees off it
# only are they lost). One walk at a time, in its own frame: the walks are placed apart by a foot or more (section 127)
OCC_ON = True
OCC_VOX_M = 0.3048
OCC_MIN = 3
OCC_GAP_M = 1.2
# THE PICTURES AND POINTS THAT CANNOT BE (the owner, 2026-11-30: sheets of house points "like 75 feet away from any
# house... There's even some that sit well underground. From 5-6 feet underground, down to like 30 feet underground"):
# a picture whose camera stood not CAM_LOW_M-CAM_HIGH_M over the walk's ground under it was taken while the phone's
# place was lost, and none of its cells go in the together file; a cell more than UNDER_M under the ground is not
# seen (a pool's from POOL_LOW_M)
CAM_LOW_M, CAM_HIGH_M = 0.3, 2.5
UNDER_M = 1.0
CAM_OFF = [0, 0]       # the walk being read: pictures cast, pictures left out of the together file for their camera
CAM_SAID = []          # each walk: (pictures, left out for the camera, cells left out under the ground)
# SEEN BY (the owner, 2026-11-30: "the consensus gets clearer the more dots accumulate in the same spot"): each point of
# the together file carries how many pictures, of every walk, put a point in its SEEN_BLOCK_M block
SEEN_BLOCK_M = 0.3048
# THE DAY'S STUDIES (2026-11-30, cloud_study.py; workflow S6 passes SURF_STUDY): reg measures each picture set onto its
# walk's agreed wall, reg-apply also moves them; sky measures what the walk's sky rays pass through, sky-apply leaves
# those cells out; reliab, which cells another walk confirms. THE DEFAULT (S4 and the live app; docs/SCAN-PLAN.md 139):
# what the nine walks proved worth doing, each by a measure it was not fitted on. reg is not in it (it measured as
# nothing); S6 sets SURF_STUDY itself, so "" there means none.
TREE_NEAR_M = 4.0      # m (13 ft): a tree cell's depth farther than this, unless both near and raw, is left out (142)
TREE_SAID = []         # each walk: (tree cells, left out as too far)
SHAPE_SAID = []        # each walk: (the lidar's built squares, those its own depth calls plants, their sq ft, those it has cells round)
RIM_SAID = []          # each walk: (tree cells, left out as a nearer built thing's depth on a tree label)
DECK_THRU = [0]        # squares the labeller's deck was not taken on: the ground seen under floor cells hanging over 3 ft of height
SKYL_SAID = []         # each walk: (cells on a pixel the yard labeller calls sky, left out; every cell with a depth)
STUDY_DEFAULT = "hreg-apply sky-label sky-apply rim-apply far-apply tree-near tree-agree=4 built-on-map-apply trust-apply trust-tree=0.25 trust-built dedupe solid-seen tree-by-look small-by-look tops-by-look seen-tops asked-share"   # docs/SCAN-PLAN.md 143, 144, 147, 154
# THE LAST FIVE SINCE 2026-12-25 (docs/TWIN-TUNING.md 6.68, docs/LIDAR-GATES.md): what a walk saw well is not lost to the lidar, and a building the walks saw through whole goes. Each is
# turned back by its word in TUNE_OLD without the hyphens (solidseen, treebylook, smallbylook, topsbylook, seentops)
# NO TREE IS PLACED ALONG A PICTURE'S LINE (2026-12-02, docs/SCAN-PLAN.md 151): wtrees-apply is out of the default. The
# owner's look at the anchored ones: "there's quite a lot of misses. Every yellow point in the red circles is not a
# tree", and over the house where "a tree was visible in the distant background". NAIP said the same (149: 35-39% on
# canopy). A tree-or-not line does not say how far along it the tree is. The tree points left are the phone's own depth
# within 13 ft. The study words (wtrees, wtrees-apply, wt-anchor, wt-sky, wt-from) still run it for a measure.
# AND PAST 13 FT WHERE 4 PICTURES AGREE, 6 FT UP OR MORE (tree-agree=4, in the default since the owner's look of
# 2026-12-02: "The blue tree points look decent. There's some stray points out of place, but far fewer than the yellow
# dots were"; 153, 154).
STUDY = set(os.environ.get("SURF_STUDY", STUDY_DEFAULT).replace(",", " ").split())
ASK_WORDS = {"asked", "asked-share", "asked-apply", "asked-far"}      # (asked.py; asked-far: off, prints only: docs/TWIN-TUNING.md 6.103)
if "default" in STUDY:      # the word default: the default's words, and whatever is written beside it (S6 with no words means none,
    STUDY = (STUDY - {"default"}) | set(STUDY_DEFAULT.split())   # which once published an unfiltered file, 2026-12-02 1:50 pm)
# ANY OF THEM TURNED BACK (2026-12-25, docs/LIDAR-GATES.md): TUNE_OLD holds the word without its hyphens and its number ("solidseen" for solid-seen, "treeagree"
# for tree-agree=4), since the map update's own `old` takes letters only. A word that is no study word is somebody else's and does nothing here.
_off = set(os.environ.get("TUNE_OLD", "").replace(",", " ").split())
STUDY = {w_ for w_ in STUDY if w_.split("=")[0].replace("-", "") not in _off}
PINES = __import__("pine_trail").Watch() if "pines" in STUDY else __import__("wall_looks").Watch() if "wall-looks" in STUDY else None      # (bench only, docs/TWIN-TUNING.md 6.123: where the name "evergreen" is lost between the photos and the map; and 6.124: where the walks' near looks at walls are lost on the way to the 3D file; they look on and change nothing)
# WHAT THE LIDAR MAY NOT DECIDE ALONE, NOR A WALK THAT DID NOT LOOK (2026-12-25, docs/LIDAR-GATES.md; the owner: "I never want anything thrown out because the
# lidar says there's nothing there, or vice versa"). Each a study word, none in the default:
#   solid-seen    a WHOLE lidar building the walks looked at and saw through is no wall, and goes where its roof was seen through as well (row 2)
#   solid-seen-squares  the same asked of a building that stands, a square at a time: an eave seen under is no wall. A word of its own since the first run on the real
#                 lots (2026-12-25): it takes a standing house's edge squares (11 and 9 sq ft; of the cells it changed 21 right, 14 wrong), which solid-seen may not
#   tree-by-look  a lidar building goes for a tree only on such a look, not because plant stands over half of it (6)
#   small-by-look the walks' own pieces under WALK_ONLY_SQFT stand when seen well by themselves; a wall on a deck of the lidar's; a wall by ARCore's plane alone (7)
#   roof-by-look  a roof seen from under stands on what was seen of it, not on how near a building it is; one not taken gives back the walls and boards under it (5)
#   deck-by-look  boards the walks saw are boards whatever is over them; a low shape is a deck only near the boards seen (10)
#   deck-roofed   the boards under a roof told to the fused model (5); only with fuse.js DECK_KEEPS_ROOF 1, or the roof goes
#   built-on-map-plants  in place of built-on-map-apply: a built point among plants is called low plant, any other keeps its name (8)
#   loose-built   a walk out of place still speaks for what another walk saw there (12)
#   seen-tops     how high the walks' own cells or an ARCore plane stand on each built square, a layer of its own in structures.json; for fuse.js BUILT_OVER_LIDAR 2 (4b)
#   inside-by-walls  a place nobody saw into, closed in or nearly by the walks' OWN walls, is a building's inside at any width (inside_walls.py; docs/TWIN-TUNING.md 6.72), marked built, not seen
#   ceil-agree    outside the lidar's roof two walks' ceilings count together only where their own levels at that square lie within a foot (square_looks.py; docs/TWIN-TUNING.md 6.101)
#   ceil-asked    a ceiling of ARCore's is let go of where more spells of looking went through it than stopped at it, whoever drew it (the same; it needs asked-share's grids)
#   roof-open     which squares handed on as solid are a ROOF OVER OPEN AIR (an eave, a porch's roof seen from below, nothing seen to stand or lie under it) and how high its underside is, a layer of its own in structures.json; for fuse.js
#                 ROOF_OVER_AIR (docs/TWIN-TUNING.md 6.102). It changes no square, no top and no other file
#   deck-under    which squares handed on as solid for a CEILING seen from under have a DECK'S BOARDS under it, how high those lie and how high the ceiling is, two layers of their own in structures.json; for fuse.js DECK_UNDER_ROOF
#                 (docs/TWIN-TUNING.md 6.104; ways back in TUNE_OLD deckunder and deckundercells). It changes no square, no top and no other file. deck-under-cells: only boards the walks' own cells show, by their shape or their name, not those of an ARCore floor plane alone
#   deck-why      who made each open deck square, and what the walks' own cells and ground say of it: a print, no file of the map changes (deck_own.py; docs/TWIN-TUNING.md 6.106)
#   deck-own      a square that is a deck by an ARCore floor plane ALONE stays one only where the walks' own cells bear that plane within 3 ft and it lies 1 ft or more over its own walk's ground (the same; way back in TUNE_OLD: deckown)
#   step-tilt     an open deck the ground was seen through stays no more for "the walks' ground stands a deck's height over the yard" where that is a slope: held against the yard as it slopes, not its middle (step_tilt.py; docs/TWIN-TUNING.md 6.107; way back in TUNE_OLD: steptilt)
#   ground-why    a print: four ways of telling the ground under a walk's own points, held against its near looks and the other walks', and their grids in square-tops.npz; the map is the same (own_ground.py; docs/TWIN-TUNING.md 6.108; way back in TUNE_OLD: groundwhy)
#   ground-under=sheet  every height of a walk is told over ONE SMOOTH SHEET of that walk's own near ground, in place of one number a 1 m square (the same; way back in TUNE_OLD: groundunder). =own: that number from points with a floor of their own only; =half: today's with its grid shifted, the null.
#                 The walks' BELIEVED ground (ground-passes.json, public/lib/walk-ground.js) is not made of these heights and does not change
#                 =at13 (two figures 0 to 7): A DRAW of today's map, its metre grid moved by 1/8 and 3/8 of a metre and nothing else (docs/TWIN-TUNING.md 6.109 A); =at00 is today
#   own-heights   the 3D file's dots and ARCore's outlines at the heights their own walk measured, its slow difference from the other walks taken off (own_heights.py; docs/TWIN-TUNING.md 6.109 B; way back in TUNE_OLD: ownheights). =one: one number a walk
#                 alone; =against: that difference put on, the null. It changes heights in mapcloud.bin and nothing else in any file
#   small-why     a print: every piece under 16 sq ft the walks alone hold, how well it was seen and why it stands or falls; the map is the same (small_seen.py; docs/TWIN-TUNING.md 6.110; way back in TUNE_OLD: smallwhy)
#   small-seen    such a piece stands also when two walks or more have three built cells each on it and at most a fifth of what the walks call the things standing there is a plant (the same; way back in TUNE_OLD: smallseen). It adds and takes nothing away
#   deck-level    an open deck that an ARCore floor plane holds is written the plane's own level less the ground under it, not one height for the whole of it, where its walk saw that ground on all four sides (deck_level.py; docs/TWIN-TUNING.md 6.111; way back in
#                 TUNE_OLD: decklevel). =one: one middle height; =against: the null; =why: a print. It changes tops and seenTops in structures.json and nothing else
#   tops-by-look  a wall as high as the walks saw it where they saw past its top edge; fence-anywhere: the fences' trial kept off the walks' own solids alone (21)
#   ground-even   a ground dot of the 3D file that lies UNDER another look's ground is doubted from every side, as one lying over it always was (asked.py hides(), ground_even.py; docs/TWIN-TUNING.md 6.129; way back in TUNE_OLD: groundeven). It sets the share
#                 of ground dots and with it which one of a 3 in cube is kept; no wall's, plant's or unused dot is asked otherwise, and no other file changes. Needs asked-share. hdr.even in mapcloud.bin says it was on
#   even-why      a print beside it or without it: each walk left out says whether the dots so doubted are really low (the same); the map is the same
#   own-line      how strongly the 3D view draws a dot of ground or built: as today, but small and faint too where a better place stands on its own line of sight (own_line.py; docs/TWIN-TUNING.md 6.115; way back in TUNE_OLD: ownline). One byte a dot more at the end of
#                 mapcloud.bin, hdr.line; no dot is dropped, moved or renamed and no other file changes. Needs asked-share
#   dot-from      WHICH PHOTO EACH DOT IS FROM (fill_learnt.py dots_from; docs/TWIN-TUNING.md 6.119 (7), (14)): whether the judges' bars asked that photo, whether the depth was filled, and where a raw cell stood from its camera, in a file of its own, dot-from.npz, for
#                 tune-measure.sh dots fill=yes. Bench only, wants tune-make.sh's folders (raw-<walk>, mend2-<walk>); it changes no file
#   surface       ONE SURFACE OF THE WALKS (one_surface.py; docs/TWIN-TUNING.md 6.105): where three spells or more saw the same ground or wall, their raw depth fused into one patch a 3 in cube, in a file of its own, surface.npz, for tune_dots.py. Bench only; it
#                 changes no file and needs asked-share
LOOK_WORDS = {"solid-seen", "solid-seen-squares", "tree-by-look", "roof-by-look", "tops-by-look", "inside-by-walls"}      # the ones that need the sight lines (sight_lines)
WITNESS_M = 1.0        # (loose-built) a walk that may be farther out of place than this (m) is no witness either: near what it saw there is always something
WHOLE_LOOK = 0.25      # (solid-seen, 2026-12-25) a whole lidar building is seen through only where this share of it was looked at: a glance under a standing house's eaves is no word on the house
LOOSE_OF = []          # (loose-built) by walk on the map: how far out of place it may be, m; 0 a walk in place
EVEN_WORDS = {"ground-even", "even-why"} & STUDY      # ground dots asked alike from over and under (asked.py, ground_even.py; docs/TWIN-TUNING.md 6.129): off
CEIL_WORDS = {"ceil-agree", "ceil-asked"}      # what a ceiling is asked of the walks themselves (square_looks.py; docs/TWIN-TUNING.md 6.101): off
DECK_WORDS = {"deck-under", "deck-under-cells"}      # the boards under a ceiling told as well (docs/TWIN-TUNING.md 6.104): off
DECK_OWN_WORDS = {"deck-why", "deck-own"}      # an open deck that only an ARCore floor plane made, asked of the walks' own cells (deck_own.py; docs/TWIN-TUNING.md 6.106): off
UNDER_WORDS = {w_ for w_ in STUDY if w_ == "ground-why" or w_.startswith("ground-under=")}      # the ground under a walk's own points told another way (own_ground.py; docs/TWIN-TUNING.md 6.108): off
UNDER_AT = []          # (ground-under) by walk on the map: (its ground, asked at a place of its own frame, and where that frame lies on the map); None a walk read as today
HEIGHT_WORDS = {w_ for w_ in STUDY if w_.split("=")[0] == "own-heights"}      # the 3D file's dots at the heights their own walk measured (own_heights.py; docs/TWIN-TUNING.md 6.109): off
if HEIGHT_WORDS:
    __import__("own_heights").arm_of(HEIGHT_WORDS)      # (a word it does not know stops here)
SMALL_WORDS = {"small-why", "small-seen"} & STUDY      # the walks' own solids under 16 sq ft, by two walks' looks (small_seen.py; docs/TWIN-TUNING.md 6.110): off
LEVEL_ARM = __import__("deck_level").arm_of(STUDY) if any(w_.startswith("deck-level") for w_ in STUDY) else None      # an open deck's floor at its own level (deck_level.py; docs/TWIN-TUNING.md 6.111): off (a word it does not know stops here)
PLANE_OWN = []         # (own-heights) by walk on the map: its outlines' corners as high as ARCore had them, m in its own frame
PLANE_Y = []           # (those words) the walk being read: each of its planes' own level, m in its own frame
PLANE_LEAN = []        # (deck-why, deck-own) and how far its outline is from lying level, % (told, in no rule)
DECK_LET = [None]      # (deck-own) the squares it lets go of: no deck, and nothing solid put there in its place
LET_GO = [None]        # (those words) the squares they let go of: a point named built keeps its name there
OWN_STAND = [None]     # (built-on-map-plants) the squares where something of the walks' own stands or lies, however small
TREE_AGREE = next((int(w_.split("=")[1]) for w_ in STUDY if w_.startswith("tree-agree=")), 0)   # a tree's depth past TREE_NEAR_M kept where this many pictures put a tree in its 2 ft block (0: none kept; docs/SCAN-PLAN.md 153)
TREE_GREEN_MIN = 0.04  # (2G - R - B) / (R + G + B) of a cell's colour in its picture: over this it is green (a pine in December)
GREEN_SAID = []        # by walk: far tree cells, of them green and so kept (tree-green)
AGREE_SAID = []        # by walk: far tree cells, of them kept by the pictures agreeing
# m (6 ft): an agreed far tree cell lower than this is left out. FAR DEPTH IS FOR WHAT IS OVERHEAD (2026-12-02, docs/
# SCAN-PLAN.md 154; the owner, of the agreed points: "some points too close to the ground, where there aren't actually
# branches"): a far depth that falls short lands nearer and LOWER than the tree, and what is low the walker passes
# within 13 ft of sooner or later, where the near depth has it. 12% of the agreed cells were under 6 ft.
TREE_AGREE_UP = next((float(w_.split("=")[1]) for w_ in STUDY if w_.startswith("tree-agree-up=")), 1.83)
WT_FROM = next((float(w_.split("=")[1]) for w_ in STUDY if w_.startswith("wt-from=")), 0.0)   # m: a tree line places nothing nearer its camera than this (cloud_study.walk_trees)
WT_SKY = next((int(w_.split("=")[1]) for w_ in STUDY if w_.startswith("wt-sky=")), 0)   # blocks: a walk-only tree block must lie this near air the sky was seen through (0: not asked)
WT_ANCHOR = next((int(w_.split("=")[1]) for w_ in STUDY if w_.startswith("wt-anchor=")), 0)   # steps a walk-only tree may grow from where the phone's own depth touched a tree (0: not asked)
DECK_SEEN = next((int(w_.split("=")[1]) for w_ in STUDY if w_.startswith("deck-seen=")), 3)   # sight lines to the ground through a deck's height for "no boards here"
SKY_IDX = None         # the yard labeller's sky among its kinds (yard-kinds.json beside a walk), when known
SKY_RAYS = []          # the walk being read: (picture, camera (3,), directions (k, 3)), session
SKY_MIN = 3            # sky rays through a block that say it is empty
GROUND_MODE = "looks" if "ground-looks" in STUDY else "own" if "ground-own" in STUDY else "near" if "ground-near" in STUDY else "fit" if "ground-fit" in STUDY else "level" if "ground-level" in STUDY else "cell"    # which height a square of the walks' ground takes (terrain_of); the study word ground-own or ground-near to try another
FIT_R_M, FIT_CONF = 3.0, 0.5    # a picture's ground fit: its ground-labelled raw-depth cells this near the camera's foot, this sure
_word = lambda w_, d_: next((float(x_.split("=")[1]) for x_ in STUDY if x_.startswith(w_ + "=")), d_)   # noqa: E731
# TRIALS OF THE PATCH (2026-12-04, docs/SCAN-PLAN.md 172; study words fit-r=, fit-conf=, fit-ramp=): how far from the foot
# a picture's ground is taken, how sure, and a ramp taken off its heights (rise over run from the camera's foot: 167
# found the far ground reading high, +1.7 to +5.5% along the line of sight in every walk)
FIT_R_M, FIT_CONF, FIT_RAMP = _word("fit-r", FIT_R_M), _word("fit-conf", FIT_CONF), _word("fit-ramp", 0.0)
LOOK_STRETCHES = {}    # terrain_of's last run in mode looks: by walk, {square: how many separate stretches of the walk stood behind its height}
FIT_MODES = {"fit": 2, "level": 3, "steady": 4, "steady-level": 5}     # terrain_of's ways that read the fitted planes, and where each keeps its heights
PT_CHECK = []          # by picture with a fitted ground and 8 or more of ARCore's tracked points over its patch: (points, their plane's height less the depth's at the patch's middle, its slope along and across, the depth plane's along and across, the points off the depth plane in the middle, the patch's reach)
NEAR_CELLS = [None]    # the walk being read: its near looks as ground cells (cloud_study.near_cells), in the walk's own frame; None when it has none
FIT_STRETCH_PICS = 10  # pictures (about seconds) to a stretch of a walk whose ground is its pictures' fitted planes
LOOSE_PICS = set()     # the numbers of the walk's pictures taken in a part of it nothing tied to the other walks (twin-onref.mjs nearestOf)
FIT_CELLS = []         # by picture of the walk being read: (x, z, the fitted plane's y there, the camera over the plane m, the cells' spread m)
ROOF_SKY = []          # (study roof-sky) by walk: (name, sky lines through each block over the map, pictures); cloud_study.sky_blocks
WT_RAYS = next((max(1, int(k_.split("=")[1])) for k_ in STUDY if k_.startswith("wt-rays=") and k_.split("=")[1].isdigit()), 1)   # the walk-only trees' sky, ground and depth lines, times this
SIG_ON = bool({"signals", "rim", "rim-apply", "thru", "trust-thru"} & STUDY)   # each cell's own signals carried with it (cloud_study.cell_signals; docs/SCAN-PLAN.md 144)
SIG_N = 15             # cloud_study.SIG_N
RIM_CELLS = next((int(k_.split("=")[1]) for k_ in STUDY if k_.startswith("rim-cells=") and k_.split("=")[1].isdigit()), 5)   # how deep in its label a tree cell with built's depth beside it is left out
SKY_LABEL = [0, 0]     # (study sky-label) cells the yard labeller calls sky, left out of a walk; every cell with a depth
STUDY_SAID = []        # printable lines, in the together file's log
# THE PHOTOS' LINES PAST THEIR DEPTH (study far; cloud_study.march): a building's or a tree's cells the depth did not
# reach, and the sky, followed out onto the lidar's tops
FAR_RAYS = []          # the walk being read: (picture, camera (3,), directions (k, 3), code 1 building 2 tree, rgb (k, 3))
YK_BUILT, YK_TREE, YK_GROUND = set(), set(), set()
YK_PLANT = set()       # the labeller's plant and shrub: kept at every height, for the low plants counted as their ground
# THE YARD LABELLER'S OWN KINDS ON THE MAP (study word kinds; cloud_study.kind_detail): its names, the cells of the walk
# being read (x, z session, height over the ground, kind), and every walk's on the map
YK_NAMES = []
YKC_CELLS = []
YKC_MAP = []
HOT_SEEN = [0, 0, 0, 0]  # the yard labeller's hot tub: pictures with a .yk, its pixels named so, of them with a depth cell, of them built cells off the ground
YK_FENCE = set()       # the yard labeller's fence among its kinds (taught from v4 on, 2026-12-05): its cells 1-8 ft up are kept for the fences' trial
YK_HOT = set()         # the yard labeller's hot tub among its kinds: a low solid thing by name (its built cells carry HOT_LABEL in the phone's label's place)
HOT_LABEL = 1000
WALK_GROUND = []       # the walk being read: (x0, z0, cell, ground height grid [z, x]), session
NAIP_GRID = None       # (--naip, a study's witness only) NAIP's bands on the map's squares {i0, j0, cell, r, g, b, n}, rows south to north
LIDAR_GRID = None      # {i0, j0, cell, tops, vtops} metres over the ground, rows south to north
OCC_SAID = []          # each walk: (its name, cells tested, left out by quality [0, 1], by used [other, ground, built])
# THE WALLS, POINT BY POINT (2026-11-29, docs/SCAN-PLAN.md 123-124; the owner: "my garage door is atleast a foot thick
# according to the dots, even though walks have only seen one side"): is a wall thick in each walk's own points (its
# depth's noise), or thin in each but placed apart (the walks' placing)? Every wall cell a picture cast, 0.5-2.5 m up,
# with its range, whether the smoothed depth filled it (a hole in the raw depth), and where its camera stood
WALL_CELLS = []        # the walk being read: (x, z session, range, filled, camera x, camera z) per picture
WALL_MAP = []          # each walk on the map, in CLOUD_MAP's order: (e, n, range, filled, camera e, camera n)


def cloud_thin(parts, vox):
    """[(xyz float32 (n, 3), kind, used, rgb (n, 3), q, ...the rest)] -> one of each, one point a vox cube, a used cell
    first, then the better depth. Every field after q is carried as it is (CLOUD_CELLS says which)."""
    if not parts:
        return None
    F = [np.concatenate([q[i] for q in parts]) for i in range(len(parts[0]))]
    xyz, us, qq = F[0], F[2], F[4]
    o = np.lexsort((-qq.astype(np.int8), -(us > 0).astype(np.int8)))
    v = np.floor(xyz[o] / vox).astype(np.int64) + (1 << 20)
    key = (v[:, 0] << 42) | (v[:, 1] << 21) | v[:, 2]
    _, first = np.unique(key, return_index=True)
    k_ = o[first]
    return tuple(a[k_] for a in F)


def occluded(P, C, q, us, vox=OCC_VOX_M, k=OCC_MIN, gap=OCC_GAP_M):
    """THE DEPTH THAT LOOKED THROUGH A WALL (see OCC_ON). P cells (n, 3) and C their cameras (n, 3), one frame; q their
    depth's quality 0-2; us 0 other, 1 ground, 2 built. -> bool (n,): left out"""
    out = np.zeros(len(P), bool)
    good = (q >= 2) & (us == 2)
    if good.sum() < k:
        return out
    lo = P[good].min(0) - vox
    gi = np.floor((P[good] - lo) / vox).astype(np.int64)
    shape = gi.max(0) + 2
    while int(np.prod(shape)) > 80_000_000:            # a walk too wide for the blocks: coarser blocks
        vox *= 2; lo = P[good].min(0) - vox; gi = np.floor((P[good] - lo) / vox).astype(np.int64); shape = gi.max(0) + 2
    occ = (np.bincount(np.ravel_multi_index(gi.T, shape), minlength=int(np.prod(shape))) >= k)
    test = np.flatnonzero(q < 2)
    step = vox / 2
    for a in range(0, len(test), 500_000):
        t_ = test[a:a + 500_000]
        d = P[t_].astype(np.float64) - C[t_]; L = np.linalg.norm(d, axis=1); u = d / np.maximum(L, 1e-6)[:, None]
        hit = np.zeros(len(t_), bool)
        for s_ in np.arange(0.3, max(0.3, float(L.max()) - gap), step):
            on = (s_ < L - gap) & ~hit
            if not on.any():
                break
            x = np.floor((C[t_[on]] + u[on] * s_ - lo) / vox).astype(np.int64)
            ins = np.all((x >= 0) & (x < shape), 1)
            h_ = np.zeros(len(x), bool)
            h_[ins] = occ[np.ravel_multi_index(x[ins].T, shape)]
            w_ = np.flatnonzero(on); hit[w_[h_]] = True
        out[t_] = hit
    return out


def wall_study(walks=None, tile_m=0.6096, min_cells=40, quiet=False):
    """THE WALLS, POINT BY POINT (docs/SCAN-PLAN.md 124). On each 2 ft square of the plan where the walls' cells lie in
    a line (a flat stretch of wall seen from one side), seen by two walks or more: how thick each walk's own cells are
    across the wall (10th to 90th percentile), how thick all of them together, and how far apart the walks' middles
    are; the cells more than a foot off their own walk's middle (floating), in front of it or behind it from the
    camera's side, and how many of them the smoothed depth filled; each walk's own thickness by range; and the shift
    of each walk that best explains its middles against the others'. Counts and distances only. -> dict"""
    walks = WALL_MAP if walks is None else walks
    parts = [(q, w_) for q, w_ in enumerate(walks) if len(w_[0])]
    if len(parts) < 2:
        return None
    E = np.concatenate([w_[0] for _, w_ in parts]); N = np.concatenate([w_[1] for _, w_ in parts])
    R = np.concatenate([w_[2] for _, w_ in parts]); F = np.concatenate([w_[3] for _, w_ in parts])
    CE = np.concatenate([w_[4] for _, w_ in parts]); CN = np.concatenate([w_[5] for _, w_ in parts])
    Q = np.concatenate([np.full(len(w_[0]), q) for q, w_ in parts])
    PI = np.concatenate([w_[6] if len(w_) > 6 else np.zeros(len(w_[0]), np.int64) for _, w_ in parts])
    HT = np.concatenate([w_[7] if len(w_) > 7 else np.full(len(w_[0]), 1.0) for _, w_ in parts])
    from scipy.spatial import cKDTree
    ti, tj = np.floor(E / tile_m).astype(np.int64), np.floor(N / tile_m).astype(np.int64)
    key = (ti << 32) ^ (tj & 0xffffffff)
    o = np.argsort(key, kind="stable"); ks = key[o]
    brk = np.flatnonzero(np.r_[True, ks[1:] != ks[:-1], True])
    # the densest squares first; each finds its wall's line from its own cells, then takes every cell not yet taken
    # within half a square along that line and ACROSS_M across it (a cell a few feet off lands in the next square)
    ACROSS_M = 1.2
    tree = cKDTree(np.c_[E, N]); taken = np.zeros(len(E), bool)
    order = sorted(((b_ - a_, a_, b_) for a_, b_ in zip(brk[:-1], brk[1:]) if b_ - a_ >= 2 * min_cells), reverse=True)
    W_all, W_own, S_mid, rows = [], [], [], {}
    W_band, S_band = [[], []], []      # each walk's own thickness under and over 1.5 m up; its upper cells' middle against its lower's (+ toward the cameras: an eave)
    W_pic, S_pic, kept = [], [], []   # each picture's own thickness; its middles apart within a walk; each square's cells
    rng_bins = [(0, 3), (3, 6), (6, 99)]
    W_rng = [[] for _ in rng_bins]
    fl_front = fl_back = near_n = fl_fill = near_fill = n_cells = 0
    tiles = two_sided = round_ = 0
    for _, a_, b_ in order:
        ix = o[a_:b_]; ix = ix[~taken[ix]]
        if len(ix) < 2 * min_cells:
            continue
        xy = np.c_[E[ix], N[ix]]; c0 = np.median(xy, 0)
        ev, evec = np.linalg.eigh(np.cov((xy - c0).T))
        if ev[0] > 0.36 * ev[1]:          # not a line: a corner, a pillar, a scatter
            round_ += 1
            continue
        nrm = evec[:, 0]; tan_ = evec[:, 1]
        ix = np.asarray(tree.query_ball_point(c0, np.hypot(tile_m / 2, ACROSS_M)), int)
        ix = ix[~taken[ix]]
        rel = np.c_[E[ix], N[ix]] - c0
        ix = ix[(np.abs(rel @ tan_) <= tile_m / 2) & (np.abs(rel @ nrm) <= ACROSS_M)]
        qs, qn = np.unique(Q[ix], return_counts=True)
        good_q = qs[qn >= min_cells]
        if len(good_q) < 2:
            continue
        taken[ix] = True
        xy = np.c_[E[ix], N[ix]]
        cam = (np.c_[CE[ix], CN[ix]] - c0) @ nrm
        if (cam > 0).mean() < 0.9 and (cam < 0).mean() < 0.9:
            two_sided += 1                # seen from both sides (a fence, a thin wall): its two faces are not one surface
            continue
        sg = 1.0 if (cam > 0).mean() >= 0.9 else -1.0
        d = ((xy - c0) @ nrm) * sg        # + toward the cameras
        tiles += 1
        W_all.append(np.percentile(d, 90) - np.percentile(d, 10))
        mids = []
        for q in good_q:
            mq = Q[ix] == q; dq = d[mq]; m_ = float(np.median(dq)); mids.append(m_)
            W_own.append(np.percentile(dq, 90) - np.percentile(dq, 10))
            hq_ = HT[ix][mq]; lo_ = hq_ < 1.5; bm_ = []
            for bi_, sel_ in enumerate((lo_, ~lo_)):
                if sel_.sum() >= min_cells // 2:
                    W_band[bi_].append(np.percentile(dq[sel_], 90) - np.percentile(dq[sel_], 10)); bm_.append(float(np.median(dq[sel_])))
            if len(bm_) == 2:
                S_band.append(bm_[1] - bm_[0])
            pq_, pn_ = np.unique(PI[ix][mq], return_counts=True)
            pm_ = []
            for pp_ in pq_[pn_ >= min_cells // 2]:
                dp_ = dq[PI[ix][mq] == pp_]
                W_pic.append(np.percentile(dp_, 90) - np.percentile(dp_, 10)); pm_.append(float(np.median(dp_)))
            if len(pm_) >= 2:
                S_pic.append(max(pm_) - min(pm_))
            rows.setdefault(int(q), []).append((nrm * sg, m_))
            off = dq - m_
            fl = np.abs(off) > 0.3048; nr = np.abs(off) < 0.1016
            fl_front += int((off > 0.3048).sum()); fl_back += int((off < -0.3048).sum())
            fl_fill += int(F[ix][mq][fl].sum()); near_n += int(nr.sum()); near_fill += int(F[ix][mq][nr].sum())
            n_cells += int(mq.sum())
            for bi, (r0, r1) in enumerate(rng_bins):
                mr = (R[ix][mq] >= r0) & (R[ix][mq] < r1)
                if mr.sum() >= min_cells:
                    W_rng[bi].append(np.percentile(dq[mr], 90) - np.percentile(dq[mr], 10))
        S_mid.append(max(mids) - min(mids))
        kept.append((ix, d, nrm * sg))
        mm = float(np.median(mids))
        for q in good_q:                  # each walk's middle against the others' (their median)
            r_ = rows[int(q)][-1]; rows[int(q)][-1] = (r_[0], r_[1] - mm)
    if not tiles:
        return None
    IN = 39.37
    shifts = {}
    for q, rr in rows.items():
        if len(rr) < 6:
            continue
        Nq = np.array([r_[0] for r_ in rr]); dq = np.array([r_[1] for r_ in rr])
        # walls all facing one way say nothing of a shift along them: then only the shift across them, said so
        lam = np.linalg.eigvalsh(Nq.T @ Nq / len(Nq))
        if lam[0] >= 0.1:
            sh, *_ = np.linalg.lstsq(Nq, dq, rcond=None)
            shifts[q] = (sh[0] * IN, sh[1] * IN, float(np.sqrt(np.mean((dq - Nq @ sh) ** 2))) * IN, len(rr), True)
        else:
            n_ = Nq.mean(0); n_ /= max(1e-9, np.linalg.norm(n_)); a__ = float(np.median(dq))
            shifts[q] = (a__ * n_[0] * IN, a__ * n_[1] * IN, float(np.sqrt(np.mean((dq - a__) ** 2))) * IN, len(rr), False)
    med = lambda a__: float(np.median(a__)) * IN if len(a__) else float("nan")  # noqa: E731
    # WHAT EACH FIX WOULD DO to the walks together, square by square: each walk moved by its shift; only the cells seen
    # from under 10 ft; only the raw depth's (not filled); all three
    shm = {q: np.array([e_, n_]) / IN for q, (e_, n_, _, _, _) in shifts.items()}
    W_fix = {"moved": [], "near": [], "raw": [], "all3": [], "better": []}
    p1090 = lambda a__: np.percentile(a__, 90) - np.percentile(a__, 10)  # noqa: E731
    for ix, d, ns in kept:
        dm_ = d - np.array([float(shm[int(q)] @ ns) if int(q) in shm else 0.0 for q in Q[ix]])
        nr_ = R[ix] < 3.0; rw_ = ~F[ix]
        W_fix["moved"].append(p1090(dm_))
        if nr_.sum() >= min_cells: W_fix["near"].append(p1090(d[nr_]))
        if rw_.sum() >= min_cells: W_fix["raw"].append(p1090(d[rw_]))
        if (nr_ & rw_).sum() >= min_cells: W_fix["all3"].append(p1090(dm_[nr_ & rw_]))
        # the together file's own rule (better_depth): the best depth there is on the square, the weaker where none
        qb_ = (R[ix] < BETTER_NEAR_M).astype(int) + (~F[ix]).astype(int)
        for L in (2, 1, 0):
            if (qb_ >= L).sum() >= min_cells:
                W_fix["better"].append(p1090(d[qb_ >= L])); break
    fl_n = fl_front + fl_back
    out = {"tiles": tiles, "corners": round_, "twoSided": two_sided, "all": med(W_all), "own": med(W_own), "apart": med(S_mid),
           "byRange": [med(x_) for x_ in W_rng], "floating": fl_n, "cells": n_cells, "front": fl_front, "back": fl_back,
           "fillFloating": fl_fill / max(1, fl_n), "fillNear": near_fill / max(1, near_n), "shifts": shifts,
           "low": med(W_band[0]), "high": med(W_band[1]), "highOut": med(S_band), "picture": med(W_pic), "picApart": med(S_pic), "fix": {k_: med(v_) for k_, v_ in W_fix.items()},
           "fixN": {k_: len(v_) for k_, v_ in W_fix.items()}}
    if not quiet:
        print(f"  THE WALLS, POINT BY POINT (each picture's wall cells 0.5-2.5 m up, on 2 ft squares where they lie in a line seen from one side by two walks or more: {tiles:,} squares; "
              f"{round_:,} more not a line, {two_sided:,} seen from both sides): across the wall, 10th to 90th percentile, ALL THE WALKS TOGETHER {out['all']:.1f} in, "
              f"EACH WALK ALONE {out['own']:.1f} in (by the camera's distance: under 10 ft {out['byRange'][0]:.1f}, 10-20 ft {out['byRange'][1]:.1f}, over 20 ft {out['byRange'][2]:.1f}), "
              f"EACH WALK ALONE UNDER 5 FT UP {out['low']:.1f} in, OVER 5 FT {out['high']:.1f} in (its upper cells' middle {out['highOut']:+.1f} in toward the cameras from its lower's), "
              f"EACH PICTURE ALONE {out['picture']:.1f} in, ONE WALK'S PICTURES' MIDDLES APART {out['picApart']:.1f} in, "
              f"THE WALKS' MIDDLES APART {out['apart']:.1f} in (the nearest and farthest walk, the middle square); "
              f"THE WALKS TOGETHER IF each walk were moved by its shift below {out['fix']['moved']:.1f} in, only the cells seen from under 10 ft {out['fix']['near']:.1f} in ({out['fixN']['near']} squares), "
              f"only the raw depth's {out['fix']['raw']:.1f} in ({out['fixN']['raw']}), all three {out['fix']['all3']:.1f} in ({out['fixN']['all3']}), "
              f"BY THE TOGETHER FILE'S RULE (the weaker depth only where no better was seen) {out['fix']['better']:.1f} in; "
              f"floating more than a foot off their own walk's middle {fl_n:,} of {n_cells:,} cells ({100 * fl_n / max(1, n_cells):.1f}%; in front, on the camera's side, {fl_front:,}, behind {fl_back:,}); "
              f"filled by the smoothed depth: {100 * out['fillFloating']:.0f}% of the floating, {100 * out['fillNear']:.0f}% of those within 4 in of the middle. "
              + "Each walk's shift that best explains its middles against the others': "
              + "; ".join(f"walk {q + 1} {e_:+.1f} in east, {n_:+.1f} in north" + ("" if both_ else " (across its walls only: they all face one way)") + f" (left over {r_:.1f} in, {k_} squares)" for q, (e_, n_, r_, k_, both_) in sorted(shifts.items())) + ".")
    return out


def better_depth(walks, block=BETTER_BLOCK_M, k=BETTER_MIN, reach=BETTER_REACH):
    """THE WEAKER DEPTH UNTIL BETTER IS SEEN (see BETTER_NEAR_M): walks as CLOUD_MAP -> {keep: rows of each walk,
    dropped, all: [ground, built], kept: [ground, built][q 0, 1, 2]}, or None. The cells the map did not use (the trees
    among them, left alone until the owner's label corrections) are all kept."""
    from scipy import ndimage as _nd
    live = [q for q, w in enumerate(walks) if len(w["e"])]
    if not live:
        return None
    E = np.concatenate([walks[q]["e"] for q in live]); N = np.concatenate([walks[q]["n"] for q in live]); Hh = np.concatenate([walks[q]["h"] for q in live])
    Q = np.concatenate([walks[q]["q"] for q in live]).astype(np.int8); U = np.concatenate([walks[q]["used"] for q in live])
    drop = np.zeros(len(E), bool)
    out = {"dropped": [0, 0], "all": [0, 0], "kept": [[0, 0, 0], [0, 0, 0]]}
    for g_, sel in enumerate((U == 1, U >= 2)):
        ix = np.flatnonzero(sel)
        if not len(ix):
            continue
        b = np.floor(np.c_[E[ix], N[ix], Hh[ix]] / block).astype(np.int64); b -= b.min(0)
        shp = tuple(int(v) + 1 for v in b.max(0))
        if np.prod(shp, dtype=np.float64) > 8e7:
            continue                       # a map too wide for one grid: nothing left out
        flat = np.ravel_multi_index(b.T, shp); q_ = Q[ix]; dr = np.zeros(len(ix), bool)
        for L in (2, 1):
            has = (np.bincount(flat[q_ >= L], minlength=int(np.prod(shp))) >= k).reshape(shp)
            has = _nd.maximum_filter(has, size=(2 * reach[0] + 1, 2 * reach[0] + 1, 2 * reach[1] + 1))
            dr |= (q_ < L) & has.ravel()[flat]
        drop[ix] = dr
        out["dropped"][g_] = int(dr.sum()); out["all"][g_] = len(ix)
        out["kept"][g_] = [int(((q_ == L) & ~dr).sum()) for L in range(3)]
    keep, at = [np.zeros(0, np.int64)] * len(walks), 0
    for q in live:
        n_ = len(walks[q]["e"]); keep[q] = np.flatnonzero(~drop[at:at + n_]); at += n_
    out["keep"] = keep
    return out


def tree_depth_said(walks, LG):
    """IS A TREE'S DEPTH PAST 13 FT ANY GOOD, AND IS A PINE'S BETTER? (2026-12-09; the owner: "the new lot has lots of
    pines that are as visible as they'll ever be. I'm not sure if we're being too restrictive with depth points or
    what... But something is definitely missing.") Run with the words tree-all tree-depth, so every tree cell is here.
    Pictures agreeing in a block could not judge it (docs/SCAN-PLAN.md 190: points with their depth wrong on purpose
    agreed as often). So A LOOSE CHECK BY THE LIDAR'S CROWNS, the one witness that knows how far: a tree cell is IN A
    CROWN when the lidar has a crown top within 3 ft of its square that is not more than 5 ft under the cell. The
    lidar is years old, has holes inside crowns and smooths a metre; so the number is read AGAINST THE SAME CELLS WITH
    THEIR DEPTH WRONG ON PURPOSE (each slid along its own line from the camera to 0.7 and to 1.4 of its distance): a
    good depth lands in a crown much more often than its wrong copies do. Not a rule: nothing is kept or cut by it."""
    from scipy.ndimage import maximum_filter
    vt = np.nan_to_num(np.asarray(LG["vtops"], np.float64))
    cell = float(LG["cell"]); r = max(1, int(round(0.9 / cell)))
    vmax = maximum_filter(vt, size=2 * r + 1, mode="constant")

    def crown(e, n, h):
        i = np.floor(e / cell).astype(np.int64) - int(LG["i0"]); j = np.floor(n / cell).astype(np.int64) - int(LG["j0"])
        ok = (i >= 0) & (j >= 0) & (i < vt.shape[1]) & (j < vt.shape[0])
        v = np.zeros(len(e)); v[ok] = vmax[j[ok], i[ok]]
        return ok, (v >= 2.0) & (h <= v + 1.5) & (h >= 0.3)

    rows = []
    for w in walks:
        if not len(w["e"]) or "ce" not in w:
            continue
        m = (w["kind"] == 6) & (w["used"] == 0)
        if not m.any():
            continue
        e, n, h, ce, cn, ch, rg = (np.asarray(w[k_], np.float64)[m] for k_ in ("e", "n", "h", "ce", "cn", "ch", "rng"))
        rgb = w["rgb"][m].astype(np.float64)
        green = (2 * rgb[:, 1] - rgb[:, 0] - rgb[:, 2]) / (rgb.sum(1) + 1.0) >= 0.04
        ok, inc = crown(e, n, h)
        res = [ok, inc]
        for f_ in (0.7, 1.4):
            okf, incf = crown(ce + f_ * (e - ce), cn + f_ * (n - cn), ch + f_ * (h - ch))
            res += [okf, incf]
        rows.append(np.c_[rg, h, green, w["q"][m], np.stack(res, 1)])
    if not rows:
        return ["STUDY A TREE'S DEPTH BY HOW FAR: no tree cells."]
    R = np.concatenate(rows)
    out = [f"STUDY A TREE'S DEPTH BY HOW FAR, AGAINST THE LIDAR'S CROWNS (a loose check; {len(R):,} tree cells of {len(rows)} walks; green in the picture {100 * R[:, 2].mean():.0f}%). "
           "IN A CROWN = the lidar has a crown within 3 ft of the square, its top not more than 5 ft under the cell. Each line: cells, IN A CROWN as the phone placed it / slid to 0.7 of its distance / slid to 1.4:"]
    bands = ((0, 4.0, "within 13 ft"), (4.0, 6.1, "13-20 ft"), (6.1, 9.1, "20-30 ft"), (9.1, 15.2, "30-50 ft"), (15.2, 1e9, "50 ft or more"))
    kinds = (("GREEN (a pine)", R[:, 2] == 1), ("not green", R[:, 2] == 0), ("green, the depth both near and raw", (R[:, 2] == 1) & (R[:, 3] >= 2)), ("green, 12 ft up or more", (R[:, 2] == 1) & (R[:, 1] >= 3.66)),
             ("not green, 12 ft up or more", (R[:, 2] == 0) & (R[:, 1] >= 3.66)))
    sh = lambda okc, inc, m_: f"{100 * R[m_ & (R[:, okc] == 1), inc].mean():.0f}%" if (m_ & (R[:, okc] == 1)).sum() >= 100 else "-"
    for lo, hi, bn in bands:
        mb = (R[:, 0] > lo) & (R[:, 0] <= hi)
        out.append(f"STUDY   {bn}: " + "; ".join(f"{nm_} {int((mb & mk_).sum()):,}: {sh(4, 5, mb & mk_)} / {sh(6, 7, mb & mk_)} / {sh(8, 9, mb & mk_)}" for nm_, mk_ in kinds) + ".")
    return out


def loose_apart(walks):
    """A WALK'S PARTS THAT NOTHING TIED TO THE OTHER WALKS (docs/TWIN-TUNING.md 6.30), as walks of their own after the rest: their ground may stand feet from the
    walk's own other ground, over a jump of the phone's tracking, and one height for both draws a step in the 3D view. -> (walks, whose part each added one is).
    TUNE_OLD=groundparts: none."""
    out, own = list(walks), {}
    if "groundparts" in os.environ.get("TUNE_OLD", "").replace(",", " ").split():
        return out, own
    for q, w in enumerate(walks):
        lk, ft, a, b = w.get("looks"), w.get("fit"), dict(w), dict(w)
        some = False
        if lk is not None and len(lk) > 4 and 0 < lk[4].sum() < len(lk[4]):
            a["looks"], b["looks"], some = tuple(x[~lk[4]] for x in lk), tuple(x[lk[4]] for x in lk), True
        if ft is not None and len(ft) > 6 and len(w.get("loose_pics", ())):
            m = np.isin(np.asarray(ft[6]), w["loose_pics"])
            if 0 < m.sum() < len(m):
                cut = lambda k: tuple(np.asarray(x)[k] if np.ndim(x) and len(x) == len(m) else x for x in ft); a["fit"], b["fit"], some = cut(~m), cut(m), True  # noqa: E731
        pic = w.get("pic")
        if pic is not None and len(pic) and len(pic) == len(w["e"]) and len(w.get("loose_pics", ())):      # (the cells themselves, for the ways that read those)
            m = np.isin(np.asarray(pic), w["loose_pics"])
            if 0 < m.sum() < len(m):
                some = True
                for x in ("e", "n", "h", "gy", "used", "rng", "q", "pic", "kind"):
                    if w.get(x) is not None and len(w[x]) == len(m):
                        a[x], b[x] = np.asarray(w[x])[~m], np.asarray(w[x])[m]
        if some:
            out[q] = a; own[len(out)] = q; out.append(b)
    return out, own


def terrain_of(walks, i0, j0, W, H, min_shared=30, mode=None, near=4.0, min_cells=3, out=None):
    """THE GROUND'S RISE AND FALL (the owner, 2026-11-29: "the ground is all on one flat plane, the 5-6 feet of elevation
    change between my front and back yard is not visible at all"): every cell's height is over its own walk's ground,
    so the together file stood the whole yard on one level. Each walk's ground (its ground cells' own ground height, in
    its session) on the map's squares; the walks set on one another by the median of their differences where they
    share 30 squares or more, the biggest first (a walk sharing none with the others set by its median); the squares no
    walk stood on take the nearest that one did. -> (H x W metres from the middle, {walk: offset m}, said) or None.
    Proved by the walks agreeing with each other (the spread of their differences), not by the lidar.
    WHICH HEIGHT A SQUARE TAKES (mode; GROUND_MODE when none is given; docs/SCAN-PLAN.md 159): "cell" the ground under
    its cells as the walk's own 1 m ground has it (a slope comes out in steps a metre wide: the "levels about 5 in
    apart" measured here, docs/SCAN-REVIEW.md section 1; the core session's own words, not the owner's); "own" the middle of its ground cells' OWN heights (min_cells or more); "near" the same
    from the cells seen within `near` m, where the depth is at its best. -> also the squares stood on, and each
    walk's spread against the others (80% of their differences within, m)."""
    from scipy import ndimage as _nd
    mode = mode or GROUND_MODE
    walks, whose = loose_apart(walks) if out is None else (walks, {})
    per = {}
    if mode == "looks":
        LOOK_STRETCHES.clear()
    for q, w in enumerate(walks):
        # THE NEAR LOOKS (bridge 13; docs/SCAN-PLAN.md 180-181): a walk that has them takes its ground from them, a square's
        # height the middle over the STRETCHES of the walk that saw it (each stretch the mean of its looks there: looks
        # 0.4 s apart share their error and count once); a walk from before them falls back to its pictures' fitted ground
        if mode == "looks" and w.get("looks") is not None and len(w["looks"][0]) >= min_shared:
            lk_ = w["looks"]
            r_ = np.floor(lk_[1] / CELL).astype(np.int64) - j0; c_ = np.floor(lk_[0] / CELL).astype(np.int64) - i0
            ok = (r_ >= 0) & (r_ < H) & (c_ >= 0) & (c_ < W)
            k_ = (r_[ok] * W + c_[ok]).astype(np.int64); st_ = lk_[3][ok].astype(np.int64); gy = lk_[2][ok]
            S_ = int(st_.max()) + 1 if len(st_) else 1
            ks_, inv_, cn_ = np.unique(k_ * S_ + st_, return_inverse=True, return_counts=True)
            hs_ = np.bincount(inv_.ravel(), weights=gy, minlength=len(ks_)) / cn_         # one height a stretch a square
            sqk_ = ks_ // S_
            u, st, cnt = np.unique(sqk_, return_index=True, return_counts=True)
            med = np.array([np.median(a_) for a_ in np.split(hs_, st[1:])]) if len(u) else np.zeros(0)
            if len(u) >= min_shared:
                per[q] = (u, med); LOOK_STRETCHES[q] = dict(zip(u.tolist(), cnt.tolist()))
                if out is not None:               # every stretch's own height on every square: the passes, for the trust a square at a time
                    out.setdefault("stretch", {})[q] = (sqk_.astype(np.int64), hs_.astype(np.float64))
                    if len(lk_) > 4 and lk_[4].any():        # (passes of a part nothing tied to the other walks)
                        out.setdefault("loose", {})[q] = np.bincount(inv_.ravel(), weights=lk_[4][ok].astype(np.float64), minlength=len(ks_)) / cn_ > .5
            continue
        fmode_ = "fit" if mode == "looks" else mode
        if fmode_ in FIT_MODES:              # each picture's own fitted plane (as fitted; the pictures tied to each other; the phone's height steadied; both), a square's height the middle of the pictures' planes there
            ft_ = w.get("fit")
            if ft_ is None or len(ft_[0]) < min_shared or len(ft_) <= FIT_MODES[fmode_]:
                continue
            r_ = np.floor(ft_[1] / CELL).astype(np.int64) - j0; c_ = np.floor(ft_[0] / CELL).astype(np.int64) - i0
            ok = (r_ >= 0) & (r_ < H) & (c_ >= 0) & (c_ < W)
            k_ = r_[ok] * W + c_[ok]; gy = ft_[FIT_MODES[fmode_]][ok]
            o = np.argsort(k_, kind="stable"); k_, gy = k_[o], gy[o]
            u, st, cnt = np.unique(k_, return_index=True, return_counts=True)
            med = np.array([np.median(a_) for a_ in np.split(gy, st[1:])]) if len(u) else np.zeros(0)
            u, med = u[cnt >= min_cells], med[cnt >= min_cells]
            if len(u) >= min_shared:
                per[q] = (u, med)
                # THE STRETCHES OF A WALK FROM BEFORE THE NEAR LOOKS (2026-12-09; the owner: "I swear I walked past the
                # same spots numerous times on walks that were kept"): such a walk counted as ONE pass on a square
                # however often it came by. Its pictures are numbered about one a second, so ten pictures are a
                # stretch as ten seconds are for the near looks; a stretch's height on a square is the mean of its
                # pictures' planes there (min_cells or more), and each stretch is a pass.
                if out is not None and mode == "looks" and len(ft_) > 6:
                    st2_ = (np.asarray(ft_[6])[ok][o] // FIT_STRETCH_PICS).astype(np.int64)
                    S2_ = int(st2_.max()) + 1 if len(st2_) else 1
                    ks2_, inv2_, cn2_ = np.unique(k_ * S2_ + st2_, return_inverse=True, return_counts=True)
                    hs2_ = np.bincount(inv2_.ravel(), weights=gy, minlength=len(ks2_)) / cn2_
                    kp2_ = (cn2_ >= min_cells) & np.isin(ks2_ // S2_, u)
                    if kp2_.any():
                        out.setdefault("stretch", {})[q] = ((ks2_ // S2_)[kp2_].astype(np.int64), hs2_[kp2_].astype(np.float64))
                        out.setdefault("fit_stretch", set()).add(q)
                        if len(w.get("loose_pics", ())):
                            out.setdefault("loose", {})[q] = (np.bincount(inv2_.ravel(), weights=np.isin(np.asarray(ft_[6])[ok][o], w["loose_pics"]).astype(np.float64), minlength=len(ks2_)) / cn2_ > .5)[kp2_]
            continue
        sel = w["used"] == 1 if len(w["e"]) else np.zeros(0, bool)
        if mode == "near" and len(w["e"]):
            sel = sel & (np.nan_to_num(np.asarray(w["rng"], np.float64), nan=1e9) <= near)
        if sel.sum() < min_shared:
            continue
        r_ = np.floor(w["n"][sel] / CELL).astype(np.int64) - j0; c_ = np.floor(w["e"][sel] / CELL).astype(np.int64) - i0
        ok = (r_ >= 0) & (r_ < H) & (c_ >= 0) & (c_ < W)
        k_ = r_[ok] * W + c_[ok]; gy = w["gy"][sel][ok] + (0.0 if mode == "cell" else np.asarray(w["h"], np.float64)[sel][ok])
        o = np.argsort(k_, kind="stable"); k_, gy = k_[o], gy[o]
        u, st, cnt = np.unique(k_, return_index=True, return_counts=True)
        med = np.array([np.median(a_) for a_ in np.split(gy, st[1:])]) if len(u) else np.zeros(0)
        if mode != "cell":
            u, med = u[cnt >= min_cells], med[cnt >= min_cells]
        if len(u) < min_shared:
            continue
        per[q] = (u, med)
    if out is not None:
        out["per"] = per
    if not per:
        return None
    order = sorted(per, key=lambda q: -len(per[q][0]))
    off, spread, placed = {order[0]: 0.0}, {}, {}
    for k, v in zip(*per[order[0]]):
        placed.setdefault(int(k), []).append(v)
    left = order[1:]
    while left:
        best = None
        for q in left:
            u, v = per[q]
            sh = [(v_, float(np.median(placed[int(k)]))) for k, v_ in zip(u, v) if int(k) in placed]
            if len(sh) >= min_shared and (best is None or len(sh) > best[1]):
                best = (q, len(sh), sh)
        if best is None:                   # sharing too little with any walk set so far: by its median
            q = left[0]; u, v = per[q]; p_ = whose.get(q)
            off[q] = off[p_] if p_ in off else float(np.median(v) - np.median(np.concatenate([np.asarray(a_) for a_ in placed.values()]))); spread[q] = None
        else:
            q, _, sh = best
            d_ = np.array([a - b for a, b in sh]); off[q] = float(np.median(d_))
            spread[q] = float(np.percentile(np.abs(d_ - off[q]), 80))
        u, v = per[q]; only = q in whose and spread[q] is not None and spread[q] > 0.5      # (an untied part that wanders over 20 in against the others speaks only where nobody else stood)
        for k, v_ in zip(u, v):
            if only and int(k) in placed:
                continue
            placed.setdefault(int(k), []).append(v_ - off[q])
        left.remove(q)
    G = np.full(H * W, np.nan)
    for k, a_ in placed.items():
        G[k] = np.median(a_)
    G = G.reshape(H, W)
    have = ~np.isnan(G)
    mid = float(np.median(G[have]))
    _, (ri, ci) = _nd.distance_transform_edt(~have, return_indices=True)
    G = G[ri, ci] - mid
    lo, hi = np.percentile(G[have], [5, 95])
    said = (f"THE GROUND'S RISE AND FALL: {int(have.sum()):,} squares stood on, {(hi - lo) * 3.281:.1f} ft from the 5th to the 95th percentile; the walks' grounds set on one another, "
            + ", ".join(f"walk {whose.get(q, q) + 1}{chr(39) + 's parts nothing tied' if q in whose else ''} {off[q] * 39.37:+.1f} in" + ("" if q == order[0] else " (by its median: too few squares shared)" if spread[q] is None else f" (80% within {spread[q] * 39.37:.1f} in)") for q in sorted(off)))
    return G, off, said, have, spread


def ground_study(walks, i0, j0, W, H, L):
    """THE WALKS' GROUND, THREE WAYS (study word ground; docs/SCAN-PLAN.md 159; the owner, 2026-12-02: "Lidar is coarse
    and has a tendency to smooth out sharp elevation changes or make them too sudden... that's why I want walks to be
    able map ground slope"). For each way a square's height is taken (terrain_of's mode): the squares stood on; how
    the walks agree with EACH OTHER (each walk's spread against the rest, the middle and the worst walk); and, set on
    the lidar's ground by the middle of the differences, how far from it they lie (the middle, 80% and 95% of the
    squares), every walk pooled and each walk alone (the middle of the walks' 80%), and the same once both are
    averaged over 5 ft (what is left then is shape, not noise). The lidar is a witness here, not the truth: where a
    wall or a bank is, it is the one that is wrong. -> printable lines"""
    from scipy import ndimage as _nd
    lg = None
    if L is not None and "ground" in L:
        lg = np.full((H, W), np.nan)
        rr = np.arange(H) + j0 - int(L["j0"]); cc = np.arange(W) + i0 - int(L["i0"])
        okr = (rr >= 0) & (rr < L["ground"].shape[0]); okc = (cc >= 0) & (cc < L["ground"].shape[1])
        lg[np.ix_(okr, okc)] = L["ground"][np.ix_(rr[okr], cc[okc])]
    inch = 39.37

    def against(G, have):
        if lg is None:
            return None
        m = have & np.isfinite(lg)
        if m.sum() < 100:
            return None
        d = G[m] - lg[m]; off = float(np.median(d)); r = np.abs(d - off)
        # averaged over 5 ft, where both have a value
        wgt = _nd.uniform_filter(m.astype(np.float64), size=5)
        sm = lambda a: _nd.uniform_filter(np.where(m, a, 0.0), size=5) / np.maximum(wgt, 1e-9)  # noqa: E731
        ds = (sm(G) - sm(lg))[m & (wgt > 0.6)]
        rs = np.abs(ds - np.median(ds)) if len(ds) else np.zeros(1)
        return off, np.percentile(r, [50, 80, 95]), np.percentile(rs, [50, 80, 95]), int(m.sum())
    out = []
    for mode, nm in (("cell", "THE 1 M GROUND UNDER THE CELLS (as it was)"), ("own", "THE GROUND CELLS' OWN HEIGHTS"), ("near", "THEIR OWN HEIGHTS, SEEN WITHIN 13 FT"),
                     ("looks", "THE NEAR LOOKS (bridge 13) WHERE A WALK HAS THEM, ITS PICTURES' FITTED GROUND WHERE NOT"),
                     ("fit", "A SMALL PLANE FITTED TO EACH PICTURE'S GROUND WITHIN 10 FT OF THE FEET"), ("level", "THE FITTED PLANES WITH THE PICTURES TIED TO EACH OTHER"), ("steady", "THE FITTED PLANES WITH THE PHONE'S HEIGHT STEADIED"), ("steady-level", "STEADIED, THEN TIED")):
        t = terrain_of(walks, i0, j0, W, H, mode=mode)
        if t is None:
            out.append(f"{nm}: no ground"); continue
        G, off, _said, have, spread = t
        sp = [v for v in spread.values() if v is not None]
        s_ = f"{nm}: {int(have.sum()):,} squares stood on"
        if sp:
            s_ += f"; the walks against each other (80% of a walk's squares within), the middle walk {np.median(sp) * inch:.1f} in, the worst {max(sp) * inch:.1f} in"
        a = against(G, have)
        if a:
            s_ += (f"; set on the lidar's ground, away from it in the middle {a[1][0] * inch:.1f} in, 80% within {a[1][1] * inch:.1f} in, 95% within {a[1][2] * inch:.1f} in ({a[3]:,} squares)"
                   f"; both averaged over 5 ft: {a[2][0] * inch:.1f}, {a[2][1] * inch:.1f}, {a[2][2] * inch:.1f} in")
            alone = []
            for w in walks:
                t1 = terrain_of([w], i0, j0, W, H, mode=mode)
                a1 = against(t1[0], t1[3]) if t1 is not None else None
                if a1:
                    alone.append(a1[1][1])
            if alone:
                s_ += f"; each walk alone, 80% within: the middle walk {np.median(alone) * inch:.1f} in, the worst {max(alone) * inch:.1f} in ({len(alone)} walks)"
        out.append(s_)
    lines = ["STUDY THE WALKS' GROUND, THREE WAYS" + ("" if lg is not None else " (no lidar ground to set it on)") + ": " + "; ".join(out) + "."]
    # THE DRIFT TAKEN OUT (2026-12-02): the walks lie a foot from each other and from the lidar even averaged over 5 ft,
    # which is not noise but each walk's own height wandering as it goes. So, for each walk alone: the part of its
    # difference from the lidar that is BROADER than a window is taken out (the difference averaged over the window,
    # added back), leaving the walk's own shape at every size smaller than that. Judged by the walks agreeing with EACH
    # OTHER afterwards on the squares two or more stood on (their distance from the middle of the walks there), not by
    # the lidar: a window that only copied the lidar would make them agree perfectly, so the window's size is the
    # question, and what the walks then say that the lidar does not (the pooled ground against the lidar) the answer.
    if lg is not None and len(walks) >= 1:
        for mode, nm in (("looks", "THE NEAR LOOKS WHERE A WALK HAS THEM, ITS PICTURES' FITTED GROUND WHERE NOT"), ("fit", "THE PICTURES' FITTED GROUND"), ("near", "OWN HEIGHTS WITHIN 13 FT"), ("own", "OWN HEIGHTS")):
            per = []
            for w in walks:
                t1 = terrain_of([w], i0, j0, W, H, mode=mode)
                if t1 is not None and (t1[3] & np.isfinite(lg)).sum() >= 100:
                    per.append((t1[0], t1[3] & np.isfinite(lg)))
            if not per:
                continue

            def agree(stack):
                cnt = np.isfinite(stack).sum(0); m2 = cnt >= 2
                if m2.sum() < 100:
                    return None
                dev = np.abs(stack[:, m2] - np.nanmedian(stack[:, m2], axis=0)); dev = dev[np.isfinite(dev)]
                return np.percentile(dev, [50, 80, 95]), int(m2.sum())
            parts = []
            one = np.stack([np.where(m, G + np.median((lg - G)[m]), np.nan) for G, m in per])
            a0 = agree(one)
            if a0:
                parts.append(f"each walk set on the lidar by ONE number: the walks from their middle {a0[0][0] * inch:.1f} in, 80% within {a0[0][1] * inch:.1f}, 95% within {a0[0][2] * inch:.1f} ({a0[1]:,} squares two or more stood on)")
            for win in (11, 21, 41):
                fixed = []
                for G, m in per:
                    wgt = _nd.uniform_filter(m.astype(np.float64), size=win)
                    c = _nd.uniform_filter(np.where(m, lg - G, 0.0), size=win) / np.maximum(wgt, 1e-9)
                    fixed.append(np.where(m & (wgt * win * win >= 25), G + c, np.nan))
                st = np.stack(fixed); a1 = agree(st)
                pooled = np.nanmedian(st, axis=0) if len(fixed) > 1 else st[0]
                pm = np.isfinite(pooled)
                r = np.abs(pooled[pm] - lg[pm])
                seg = f"the drift broader than {win - 1} ft taken out"
                if a1:
                    seg += f": the walks from their middle {a1[0][0] * inch:.1f} in, 80% within {a1[0][1] * inch:.1f}, 95% within {a1[0][2] * inch:.1f}"
                if len(r):
                    seg += f"; the pooled ground from the lidar's {np.percentile(r, 50) * inch:.1f} in, 80% within {np.percentile(r, 80) * inch:.1f}, 95% within {np.percentile(r, 95) * inch:.1f}, over 6 in on {int((r > 0.152).sum()):,} squares of {int(pm.sum()):,}"
                parts.append(seg)
            lines.append(f"STUDY THE WALKS' GROUND WITH THE DRIFT TAKEN OUT, {nm} ({len(per)} walks): " + "; ".join(parts) + ".")
            # DO THE WALKS AGREE ON WHERE THE LIDAR IS WRONG? What the walks say that the lidar does not is no bigger
            # than what they say against each other, so its size proves nothing. The test: the walks in two halves
            # (every other one), each half's pooled ground less the lidar's, averaged over 3 ft; if a bank or a dip
            # the lidar smoothed away is really there, both halves find it in the same place with the same sign.
            if len(per) >= 2:
                for win in (11, 21):
                    halves = []
                    for part in (per[0::2], per[1::2]):
                        fx = []
                        for G, m in part:
                            wgt = _nd.uniform_filter(m.astype(np.float64), size=win)
                            c = _nd.uniform_filter(np.where(m, lg - G, 0.0), size=win) / np.maximum(wgt, 1e-9)
                            fx.append(np.where(m & (wgt * win * win >= 25), G + c, np.nan))
                        st = np.stack(fx)
                        res = (np.nanmedian(st, axis=0) if len(fx) > 1 else st[0]) - lg
                        mm = np.isfinite(res); w3 = _nd.uniform_filter(mm.astype(np.float64), size=3)
                        halves.append(np.where(mm & (w3 > 0.6), _nd.uniform_filter(np.where(mm, res, 0.0), size=3) / np.maximum(w3, 1e-9), np.nan))
                    both = np.isfinite(halves[0]) & np.isfinite(halves[1])
                    if both.sum() >= 200:
                        a_, b_ = halves[0][both], halves[1][both]
                        r_ = float(np.corrcoef(a_, b_)[0, 1])
                        big = (np.abs(a_) > 0.076) & (np.abs(b_) > 0.076)
                        same = big & (np.sign(a_) == np.sign(b_))
                        one_big = (np.abs(a_) > 0.076) | (np.abs(b_) > 0.076)
                        lines.append(f"STUDY DO THE WALKS AGREE ON WHERE THE LIDAR IS WRONG, {nm}, the drift broader than {win - 1} ft out, the walks in two halves ({len(per[0::2])} and {len(per[1::2])}), each half's ground less the lidar's over 3 ft, on {int(both.sum()):,} squares both halves stood on: "
                                     f"the two halves' differences from the lidar go together {r_:+.2f} (1 the same, 0 nothing in common); either half over 3 in from the lidar on {int(one_big.sum()):,} squares, BOTH over 3 in on {int(big.sum()):,}, both and the same way on {int(same.sum()):,}.")
    # THE SAME QUESTION WITH NO LIDAR IN IT (the owner, 2026-12-02 late: "you can use lidar as a loose check... For now.
    # But I absolutely do not want rigid rules based on lidar... 3dep can be off by +-10cm at best, and averages out
    # features within its 1m square... when it comes to AR at its best vs. lidar at its best, ar wins handily"). Each
    # walk's ground less ITS OWN average over a window: what is left is the walk's own fine shape, a bank, a step, a
    # dip, with the walk's drift and the lot's broad slope gone and nothing borrowed from the lidar. The walks in two
    # halves again: do the two halves draw the same fine shape on the squares both stood on?
    for mode, nm in (("steady-level", "THE FITTED PLANES, THE PHONE'S HEIGHT STEADIED, THEN THE PICTURES TIED"), ("steady", "THE FITTED PLANES WITH THE PHONE'S HEIGHT STEADIED"), ("level", "THE FITTED PLANES WITH THE PICTURES TIED TO EACH OTHER"), ("fit", "A SMALL PLANE FITTED TO EACH PICTURE'S GROUND WITHIN 10 FT OF THE FEET"), ("near", "OWN HEIGHTS WITHIN 13 FT"), ("own", "OWN HEIGHTS")):
        per = []
        for w in walks:
            t1 = terrain_of([w], i0, j0, W, H, mode=mode)
            if t1 is not None and t1[3].sum() >= 100:
                per.append((t1[0], t1[3]))
        if len(per) < 2:
            continue
        for win in (11, 21):
            halves = []
            for part in (per[0::2], per[1::2]):
                hp = []
                for G, m in part:
                    wgt = _nd.uniform_filter(m.astype(np.float64), size=win)
                    own = _nd.uniform_filter(np.where(m, G, 0.0), size=win) / np.maximum(wgt, 1e-9)
                    hp.append(np.where(m & (wgt * win * win >= 25), G - own, np.nan))
                st = np.stack(hp)
                res = np.nanmedian(st, axis=0) if len(hp) > 1 else st[0]
                mm = np.isfinite(res); w3 = _nd.uniform_filter(mm.astype(np.float64), size=3)
                halves.append(np.where(mm & (w3 > 0.6), _nd.uniform_filter(np.where(mm, res, 0.0), size=3) / np.maximum(w3, 1e-9), np.nan))
            both = np.isfinite(halves[0]) & np.isfinite(halves[1])
            if both.sum() < 200:
                continue
            a_, b_ = halves[0][both], halves[1][both]
            r_ = float(np.corrcoef(a_, b_)[0, 1])
            big = (np.abs(a_) > 0.05) & (np.abs(b_) > 0.05); same = big & (np.sign(a_) == np.sign(b_))
            lines.append(f"STUDY THE WALKS' OWN FINE SHAPE OF THE GROUND, NO LIDAR, {nm}: each walk's ground less its own average over {win - 1} ft, the walks in two halves ({len(per[0::2])} and {len(per[1::2])}), over 3 ft, on {int(both.sum()):,} squares both halves stood on: "
                         f"the two halves' shapes go together {r_:+.2f} (1 the same, 0 nothing in common); a half's shape in the middle {np.median(np.abs(a_)) * inch:.1f} in, 80% within {np.percentile(np.abs(a_), 80) * inch:.1f} in; "
                         f"the two halves apart in the middle {np.median(np.abs(a_ - b_)) * inch:.1f} in, 80% within {np.percentile(np.abs(a_ - b_), 80) * inch:.1f} in; BOTH over 2 in on {int(big.sum()):,} squares, the same way on {int(same.sum()):,}.")
    return lines


def write_cloud(path, g8, LK, i0, j0, W, H, Ps):
    """The file the together page reads (scan/public/together-view.js): gzip of 'MCL1', the header's length (u32),
    the header (JSON), then, sorted by walk, Int16 east, north, height in cm from the header's middle, Uint8 r, g, b and
    the second labeller's kind, Uint8 what the map used it for (0 nothing, 1 ground, 2 built, 3 built but the walk's
    built things left out), then the map's squares and the lidar's kinds, one byte a square each, then (v2) the height over the ground and (v3) how many pictures saw the point's 1 ft block, a byte a point each. Each part starts on
    a 4-byte boundary."""
    import gzip, time
    walks = CLOUD_MAP                      # every walk on the map, in its order (an ARCore surface names its walk by it)
    if "tree-depth" in STUDY and LIDAR_GRID is not None:
        try:
            STUDY_SAID.extend(tree_depth_said(walks, LIDAR_GRID))
        except Exception as e_:
            STUDY_SAID.append(f"STUDY A TREE'S DEPTH BY HOW FAR: not measured ({type(e_).__name__}: {str(e_)[:80]}).")
    tot = sum(len(w["e"]) for w in walks)
    f_ = CLOUD_VOX_M
    # a coarser cube does not shrink a cloud by its square when the cells are noise in the air as well as surfaces
    # (2026-11-29: one coarsening left 3.8 million points of the cap's 2, and coarsening every point to under the cap
    # took a 9.6 in cube, too coarse to see a wall's line), so the cells the map did not use are thinned first, again
    # and again, then the ground the map used, and the built cells it used (the walls) only if they alone are over the cap
    def thin(w, sel, vox):
        k_ = np.flatnonzero(sel)
        if not len(k_):
            return np.zeros(0, np.int64)
        # one point a cube, as cloud_thin keeps, but as rows of k_
        keep = np.zeros(len(k_), bool)
        v = np.floor(np.c_[w["e"][k_], w["h"][k_], w["n"][k_]].astype(np.float32) / vox).astype(np.int64) + (1 << 20)
        key = (v[:, 0] << 42) | (v[:, 1] << 21) | v[:, 2]
        o = np.lexsort((-w["q"][k_].astype(np.int8), -(w["used"][k_] > 0).astype(np.int8)))
        _, first = np.unique(key[o], return_index=True)
        keep[o[first]] = True
        return k_[keep]
    def take(w, rows):
        for f in ("e", "h", "n", "kind", "used", "rgb", "q", "gy", "pic", "fill", "conf", "rng", "sig", "ce", "cn", "ch"):
            if f in w:                     # (the camera's place, ce cn ch, is not on a walk with no points)
                w[f] = w[f][rows]
    # A BUILT LABEL WHERE THE MAP CALLS NOTHING BUILT (study built-on-map; docs/SCAN-PLAN.md 147; the owner, of red points
    # in the 3D view: "there's no building. There are low plants three 8-10 foot shrubs", the points "built" by what the
    # map used them for): a cell the labeller calls built that stands more than 2 squares off every square the map
    # calls solid, deck, roof or pool is left out of the file (the photos' lines put on the lidar are not asked)
    # OR ONLY AMONG PLANTS (built-on-map-plants, 2026-12-25, docs/LIDAR-GATES.md row 8): the map's solids are partly the lidar's, so a true wall beside a bad
    # outline lost its points. There a point is called low plant only where plants stand round it, and never by a piece of the walks' own, however small;
    # one with no built square keeps its name and is marked as not used by the map ("alone").
    if {"built-on-map", "built-on-map-apply", "built-on-map-plants"} & STUDY:
        from scipy import ndimage as _ndb
        soft_ = "built-on-map-plants" in STUDY
        bm_ = np.isin(g8, (4, 5, 6, 7))
        if soft_ and OWN_STAND[0] is not None:
            bm_ = bm_ | OWN_STAND[0]
        if LET_GO[0] is not None:
            bm_ = bm_ | LET_GO[0]
        if DECK_LET[0] is not None:
            bm_ = bm_ | DECK_LET[0]
        bm_ = _ndb.binary_dilation(bm_, structure=np.ones((3, 3)), iterations=2) if bm_.any() else bm_
        parts_ = []
        for w in walks:
            if not len(w["e"]):
                continue
            c_ = np.floor(w["e"] / CELL).astype(np.int64) - i0; r_ = np.floor(w["n"] / CELL).astype(np.int64) - j0
            in_ = (c_ >= 0) & (r_ >= 0) & (c_ < W) & (r_ < H)
            on_ = np.zeros(len(c_), bool); on_[in_] = bm_[r_[in_], c_[in_]]
            bl_ = np.isin(w["kind"], (8, 9, 10)) & (w["used"] != 4)
            off_ = bl_ & ~on_
            # what stands there then: a plant where the walk's own plant cells (tree, low plants) stand within 2 squares
            # (10 or more in the 5 by 5), else "other"; and the map did not use it
            pg_ = np.bincount(r_[in_ & np.isin(w["kind"], (2, 6))] * W + c_[in_ & np.isin(w["kind"], (2, 6))], minlength=H * W).reshape(H, W).astype(np.float64)
            pg_ = _ndb.uniform_filter(pg_, 5, mode="constant") * 25
            pl_ = np.zeros(len(c_), bool); pl_[in_] = pg_[r_[in_], c_[in_]] >= 9.5
            parts_.append(f"{int(off_.sum()):,} of {int(bl_.sum()):,} ({int((off_ & pl_).sum()):,} among plants)")
            if soft_:
                w["kind"] = np.where(off_ & pl_, 2, w["kind"]).astype(np.uint8)
                w["used"] = np.where(off_, 0, w["used"]).astype(np.uint8)
            elif "built-on-map-apply" in STUDY:
                w["kind"] = np.where(off_, np.where(pl_, 2, 7), w["kind"]).astype(np.uint8)
                w["used"] = np.where(off_, 0, w["used"]).astype(np.uint8)
        STUDY_SAID.append("STUDY A BUILT LABEL WHERE THE MAP CALLS NOTHING BUILT (over 2 ft off every solid, deck, roof and pool square), by walk: " + ", ".join(parts_)
                          + ("; CALLED LOW PLANTS among plants; the rest keep their name, alone (not used by the map)." if soft_ else "; CALLED LOW PLANTS among plants and OTHER elsewhere, and not used by the map." if "built-on-map-apply" in STUDY else "."))
        if DECK_THRU[0]:
            STUDY_SAID.append(f"STUDY THE LABELLER'S DECK OVER GROUND PLAINLY SEEN, its floor cells hanging over 3 ft of height: {int(DECK_THRU[0] * (CELL * FT) ** 2):,} sq ft not taken as deck (counted each time the rule was asked).")
    bd = better_depth(walks) if BETTER_ON else None
    if bd is not None:
        for w, rows in zip(walks, bd["keep"]):
            take(w, rows)
        tot = sum(len(w["e"]) for w in walks)
    # three tiers, thinned from the least: 0 not used, 1 the ground, 2 built (walls, decks, roofs from under); a tier is
    # coarsened only when the ones above it fit under the cap without it
    tier = lambda w: np.where(w["used"] >= 2, 2, np.where((w["used"] == 1) | (w["kind"] == TREE_KIND), 1, 0))
    vx = [CLOUD_VOX_M] * 3
    for _ in range(10):
        if CLOUD_CAP is None or tot <= CLOUD_CAP * 1.05:
            break
        c_ = [sum(int((tier(w) == q).sum()) for w in walks) for q in range(3)]
        t = 0 if c_[1] + c_[2] < CLOUD_CAP else 1 if c_[2] < CLOUD_CAP else 2
        above = sum(c_[t + 1:])
        # the tier by its own count, into what the tiers above leave, less a fifth kept for the tiers below it (by the
        # sum of every tier, 2026-11-29 run 46266488986 took the walls to 6.9 in where about 4.5 in fitted)
        vx[t] *= max(1.25, float(np.sqrt(c_[t] / max(1, (CLOUD_CAP - above) * (0.8 if t else 1.0)))))
        for q in range(t):
            vx[q] = max(vx[q], vx[t])
        for w in walks:
            if len(w["e"]):
                tq = tier(w)
                take(w, np.sort(np.concatenate([np.flatnonzero(tq == q) if q > t else thin(w, tq == q, vx[q]) for q in range(3)])))
        tot = sum(len(w["e"]) for w in walks)
    f_, fg, fu = vx[2], vx[1], vx[0]
    if not tot:
        return
    E_ = np.concatenate([w["e"] for w in walks]); N_ = np.concatenate([w["n"] for w in walks]); H_ = np.concatenate([w["h"] for w in walks])
    ce, cn = float(np.median(E_)), float(np.median(N_))
    # each point at its height over the ground PLUS the ground's own height there (terrain_of); the height over the
    # ground kept apart, a byte a point in tenths of a metre, for the page's "hide above"
    tr = terrain_of(walks, i0, j0, W, H)
    lift = lambda e_, n_: (0.0 if tr is None else tr[0][np.clip(np.floor(n_ / CELL).astype(np.int64) - j0, 0, H - 1), np.clip(np.floor(e_ / CELL).astype(np.int64) - i0, 0, W - 1)])  # noqa: E731
    over = np.clip(np.round(H_ * 10), 0, 255).astype(np.uint8)
    # (ground-under, 6.108 (3): and by how far that walk's own ground at the point stands from its middle in that square, so that no square foot is a stair's tread)
    lean_ = __import__("own_ground").lift(walks, i0, j0, W, H, CELL) if any(UNDER_AT) and tr is not None else None
    H_ = H_ + lift(E_, N_)
    if tr is not None and UNDER_WORDS:      # (6.108, M7)
        STUDY_SAID.append(__import__("own_ground").rise(tr[4]))
    if lean_ is not None:
        H_ = H_ + np.concatenate([lean_(q, w["e"], w["n"], w["gy"]) for q, w in enumerate(walks)])
    # SEEN BY: the pictures, of every walk, with a point in each point's block (see SEEN_BLOCK_M)
    PC_ = np.concatenate([w["pic"].astype(np.int64) + (q << 20) for q, w in enumerate(walks)])
    bv_ = np.floor(np.c_[E_, N_, H_] / SEEN_BLOCK_M).astype(np.int64) + (1 << 14)
    bk_ = (bv_[:, 0] << 30) | (bv_[:, 1] << 15) | np.clip(bv_[:, 2], 0, (1 << 15) - 1)
    _, binv_ = np.unique(bk_, return_inverse=True); binv_ = binv_.ravel()
    pair_ = np.unique(binv_.astype(np.int64) * (1 << 25) + PC_)
    seen = np.clip(np.bincount(pair_ >> 25, minlength=int(binv_.max()) + 1)[binv_], 0, 255).astype(np.uint8)
    del PC_, bv_, bk_, pair_
    if {"reliab", "trust", "trust-apply", "signals"} & STUDY:   # WHICH CELLS ANOTHER WALK CONFIRMS (cloud_study.reliability, trust)
        import cloud_study as CS
        for w in walks:
            w["z"] = w["h"] + (lift(w["e"], w["n"]) if len(w["e"]) else 0.0) + (0.0 if lean_ is None else lean_(next(q_ for q_, v_ in enumerate(walks) if v_ is w), w["e"], w["n"], w["gy"]))
            w["seen"] = np.zeros(len(w["e"]), np.int64)
            if len(w["e"]):
                b_ = np.floor(np.c_[w["e"], w["n"], w["z"]] / SEEN_BLOCK_M).astype(np.int64) + (1 << 14)
                k_ = (b_[:, 0] << 30) | (b_[:, 1] << 15) | np.clip(b_[:, 2], 0, (1 << 15) - 1)
                _, iv_ = np.unique(k_, return_inverse=True); iv_ = iv_.ravel()
                pr_ = np.unique(iv_.astype(np.int64) * (1 << 25) + w["pic"].astype(np.int64))
                w["seen"] = np.bincount(pr_ >> 25, minlength=int(iv_.max()) + 1)[iv_]
        if "reliab" in STUDY:
            STUDY_SAID.extend(CS.reliability(walks))
        if "signals" in STUDY:
            STUDY_SAID.extend(CS.signals(walks))
        if {"trust", "trust-apply"} & STUDY:
            opt_ = {k_.split("=")[0]: k_.split("=")[1] for k_ in STUDY if "=" in k_}
            tb_ = None
            try:       # the rates fitted on the owner's nine walks (docs/SCAN-PLAN.md 139), for a map of one walk
                tb_ = [np.nan if v_ < 0 else v_ / 100.0 for v_ in json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "trust-table-thru.json" if "trust-thru" in STUDY else "trust-table.json")))["rates"]]
            except Exception:
                tb_ = None
            keeps_, said_, rt_ = CS.trust(walks, thr=float(opt_.get("trust-thr", 0.5)), built="trust-built" in STUDY,
                                          thr_tree=float(opt_["trust-tree"]) if "trust-tree" in opt_ else None, table=tb_, thru="trust-thru" in STUDY)
            STUDY_SAID.extend(said_)
            if rt_ is not None and "trust-table" in STUDY:      # the fitted rates, whole percent (-1 none), to keep
                STUDY_SAID.append("STUDY TRUST TABLE " + json.dumps([-1 if not np.isfinite(v_) else int(round(100 * v_)) for v_ in rt_], separators=(",", ":")))
            if "trust-apply" in STUDY and said_:
                if TREE_AGREE:         # the far tree cells the pictures agree on have their own witness: not cut by this
                    # one (its "confirmed" is another walk's best depth there, which seldom reaches a far crown: of
                    # 260,928 agreed cells it left 790 sq ft of 3,700; docs/SCAN-PLAN.md 153)
                    keeps_ = [k_ | ((w["kind"] == 6) & (w["used"] == 0) & (w["rng"] > TREE_NEAR_M) & (w["q"] < 2)) for w, k_ in zip(walks, keeps_)]
                kp_ = np.concatenate(keeps_)
                E_, N_, H_, over, seen = E_[kp_], N_[kp_], H_[kp_], over[kp_], seen[kp_]
                for w, k_ in zip(walks, keeps_):
                    take(w, np.flatnonzero(k_))
                    w["z"] = w["z"][k_]; w["seen"] = w["seen"][k_]
                if PINES:
                    PINES.still("no other walk bears it out (trust)", walks)
    # THE AGREED FAR TREE CELLS, HOW LOW, AND THE AIR THE WALK SAW THROUGH (2026-12-02, docs/SCAN-PLAN.md 154; the owner,
    # of the blue points: "some points too close to the ground, where there aren't actually branches"). A far tree's
    # depth that falls short lands nearer and lower than the tree. Where sight lines that ended on the ground came down
    # through a point's height over its square (cloud_study.ground_through, as for the deck's boards: 3 lines, 2
    # pictures), the walk itself saw that air empty, and the point goes. tree-agree-up=X (m) leaves out the lower ones.
    if TREE_AGREE and any("ce" in w for w in walks):
        try:
            import cloud_study as CS
            gl_, gp_ = CS.ground_through(walks, i0, j0, W, H, CELL)
            nl_ = gl_.shape[0]
            bands_ = ((-9, 0.3, "under 1 ft"), (0.3, 0.91, "1-3 ft"), (0.91, 1.83, "3-6 ft"), (1.83, 3.66, "6-12 ft"), (3.66, 7.62, "12-25 ft"), (7.62, 1e9, "25 ft up or more"))
            tot_ = np.zeros(len(bands_), np.int64); thr_ = np.zeros(len(bands_), np.int64); near_ = np.zeros(len(bands_), np.int64); keeps_ = []
            for w in walks:
                if not len(w["e"]):
                    keeps_.append(np.zeros(0, bool)); continue
                tr_ = (w["kind"] == 6) & (w["used"] == 0)
                far_ = tr_ & (w["rng"] > TREE_NEAR_M) & (w["q"] < 2)
                c_ = np.floor(w["e"] / CELL).astype(np.int64) - i0; r_ = np.floor(w["n"] / CELL).astype(np.int64) - j0
                lv_ = np.clip(np.round((w["h"] - 0.3) / 0.15), 0, nl_ - 1).astype(np.int64)
                in_ = far_ & (c_ >= 0) & (r_ >= 0) & (c_ < W) & (r_ < H) & (w["h"] >= 0.225) & (w["h"] < 0.3 + 0.15 * (nl_ - 0.5))
                sn_ = np.zeros(len(far_), bool)
                sn_[in_] = (gl_[lv_[in_], r_[in_], c_[in_]] >= DECK_SEEN) & (gp_[lv_[in_], r_[in_], c_[in_]] >= 2)
                for b_, (lo_, hi_, _n) in enumerate(bands_):
                    hb_ = (w["h"] >= lo_) & (w["h"] < hi_)
                    tot_[b_] += int((far_ & hb_).sum()); thr_[b_] += int((sn_ & hb_).sum()); near_[b_] += int((tr_ & ~far_ & hb_).sum())
                keeps_.append(~(sn_ | (far_ & (w["h"] < TREE_AGREE_UP))))
            STUDY_SAID.append("STUDY THE AGREED FAR TREE CELLS BY HEIGHT (cells; of them in air the walk saw through to the ground; beside them the near tree cells): "
                              + ", ".join(f"{n_} {int(tot_[b_]):,} ({int(thr_[b_]):,}; near {int(near_[b_]):,})" for b_, (_l, _h, n_) in enumerate(bands_))
                              + f"; left out {int(sum((~k_).sum() for k_ in keeps_)):,}: those in seen-through air and every one under {TREE_AGREE_UP * 3.281:.0f} ft (or under the ground).")
            if "tree-agree-asis" not in STUDY:
                kp_ = np.concatenate(keeps_)
                E_, N_, H_, over, seen = E_[kp_], N_[kp_], H_[kp_], over[kp_], seen[kp_]
                for w, k_ in zip(walks, keeps_):
                    if len(k_):
                        take(w, np.flatnonzero(k_))
                        if "z" in w:
                            w["z"] = w["z"][k_]; w["seen"] = w["seen"][k_]
        except Exception as e_:
            STUDY_SAID.append(f"STUDY THE AGREED FAR TREE CELLS BY HEIGHT: not measured ({type(e_).__name__}: {str(e_)[:80]}).")
    if PINES:
        PINES.still("a far tree under 6 ft up, or in air the walk saw through", walks)
    # EVERY POINT ASKED OF EVERY OTHER LOOK AT ITS PLACE (asked.py; docs/TWIN-TUNING.md 6.71). asked: only how well that tells, by a walk left out. asked-share: that, kept with each point. asked-apply: each
    # point laid where the looks that agree have it, the best borne out kept of a cube, and its share written beside it for the page. Nothing is dropped.
    SHARE_ = None
    if ASK_WORDS & STUDY and any(w.get("ask") for w in walks):
        try:
            import asked as ASK
            P_ = np.stack([E_, N_, np.concatenate([w["h"] + w["gy"] for w in walks])], 1); none_ = np.zeros(0)
            C_ = np.stack([np.concatenate([w.get("ce", none_) for w in walks]), np.concatenate([w.get("cn", none_) for w in walks]), np.concatenate([w["ch"] + w["gy"] if "ch" in w else none_ for w in walks])], 1)
            Q_ = np.concatenate([np.full(len(w["e"]), q) for q, w in enumerate(walks)]); U_ = np.concatenate([w["used"] for w in walks]); K_ = np.concatenate([w["kind"] for w in walks])
            S_ = np.concatenate([np.array([w["spell"].get(int(p_), -1) for p_ in np.unique(w["pic"])], np.int64)[np.unique(w["pic"], return_inverse=True)[1].ravel()] if "spell" in w and len(w["e"]) else np.full(len(w["e"]), -1, np.int64) for w in walks])
            real_ = np.flatnonzero(U_ != 4); looks_ = [w.get("ask") or [] for w in walks]; gk_ = np.where(K_ == 6, 2, np.where(K_ == 2, 3, np.where(U_ == 1, 0, np.where(U_ >= 2, 1, 4))))      # (4: put on the lidar along a photo's line, no depth of its own)
            gr_ = np.isin(U_[real_], (1,)) & ~np.isin(K_[real_], ASK.NO_GROUND) if EVEN_WORDS else None; alike_ = gr_ if "ground-even" in STUDY else None
            if "asked" in STUDY:
                ASK.judge(P_[real_], C_[real_], Q_[real_], S_[real_], looks_, gk_[real_], ["ground", "built", "trees", "low plants", "the rest"], STUDY_SAID.append, **({} if alike_ is None else dict(ground=alike_)))
            if "even-why" in STUDY:
                try:
                    import ground_even as EVEN
                    EVEN.left_out(P_[real_], C_[real_], Q_[real_], S_[real_], looks_, gr_, STUDY_SAID.append)
                except Exception as e_:      # (a print that fails takes nothing of the map with it)
                    STUDY_SAID.append(f"THE NEWLY DOUBTED GROUND DOTS (built things for the fused model): not done ({type(e_).__name__}: {str(e_)[:160]}).")
            if "asked-far" in STUDY:      # each walk left out in turn: is something there, or is it clear for 2 ft round? (6.103: a print; the heights asked about are the walk's own metres, the cameras' are its size's)
                t_far = time.time(); say_far = lambda v_: STUDY_SAID.append("ASKED-FAR " + v_.strip())  # noqa: E731      (tune-make.sh lets through the lines that say so)
                try:
                    ASK.judge_far(P_[real_], C_[real_], Q_[real_], S_[real_], looks_, gk_[real_], ["ground", "built", "trees", "low plants", "the rest"], say_far)
                except Exception as e_:      # (a print that fails takes nothing of the map with it)
                    say_far(f"not done ({type(e_).__name__}: {str(e_)[:160]}).")
                say_far("EACH WALK'S SIZE on the map: " + ", ".join(f"{q + 1}: {w.get('asc', 1.0):.3f}{' OVER 1% OFF' if abs(w.get('asc', 1.0) - 1) > .01 else ''}" for q, w in enumerate(walks)) + f". {time.time() - t_far:.0f} s.")
            if {"asked-share", "asked-apply"} & STUDY:      # (asked-share: how well each is borne out, and nothing moved)
                t_ask = time.time(); R_ = ASK.ask(P_[real_], C_[real_], Q_[real_], S_[real_], looks_, **({} if alike_ is None else dict(ground=alike_))); sh_a = ASK.share(R_)
                if alike_ is not None:
                    was_ = sh_a < .5; none_was = np.isnan(sh_a) & gr_; sh_a = np.where(gr_, ASK.evenly(R_), sh_a); new_f = (sh_a < .5) & ~was_
                    STUDY_SAID.append(f"THE GROUND DOTS ASKED ALIKE FROM OVER AND UNDER (ground-even; 6.129; built things for the fused model), the 3D file alone: of {int(gr_.sum()):,} ground dots {int(new_f.sum()):,} more are doubted ({100 * new_f.sum() / max(1, gr_.sum()):.1f} in 100; {int((new_f & none_was).sum()):,} of them had nobody else's word), {int((was_ & gr_).sum()):,} were; none less; the asking took {time.time() - t_ask:.0f} s.")
                mv_ = np.where((np.nan_to_num(sh_a) >= .5)[:, None], ASK.settled(R_), 0.) if "asked-apply" in STUDY else np.zeros((len(real_), 3))
                SHARE_ = np.full(len(E_), np.nan); SHARE_[real_] = sh_a; E_[real_] += mv_[:, 0]; N_[real_] += mv_[:, 1]; H_[real_] += mv_[:, 2]; fr_ = np.linalg.norm(mv_, axis=1)[np.linalg.norm(mv_, axis=1) > 0]
                STUDY_SAID.append(f"THE POINTS ASKED OF THE OTHER LOOKS: {len(real_):,} asked by {sum(len(l_) for l_ in looks_):,} pictures; " + "; ".join(f"{nm_} " + ", ".join(f"{100 * np.mean((sh_a[gk_[real_] == z_] >= lo_) & (sh_a[gk_[real_] == z_] < hi_)):.0f}%" for lo_, hi_ in ASK.BINS)
                                  + f", {100 * np.mean(np.isnan(sh_a[gk_[real_] == z_])):.0f}% nobody else looked at" for z_, nm_ in enumerate(("ground", "built", "trees", "low plants", "the rest")) if (gk_[real_] == z_).any()) + " (the share that agree: under 10%, 10-25, 25-50, 50-75, over 75)"
                                  + (f"; {len(fr_):,} moved, 50 / 80 / 95% " + " / ".join(f"{v_ * 39.37:.1f}" for v_ in np.percentile(fr_, (50, 80, 95))) + " in." if len(fr_) else "."))
                st_ = 0
                for w in walks:
                    nw_ = len(w["e"]); w["e"] = E_[st_:st_ + nw_].copy(); w["n"] = N_[st_:st_ + nw_].copy(); st_ += nw_
        except Exception as e_:
            SHARE_ = None; STUDY_SAID.append(f"THE POINTS ASKED OF THE OTHER LOOKS: not done ({type(e_).__name__}: {str(e_)[:160]}).")
    if "dedupe" in STUDY:              # ONE POINT A CUBE ACROSS THE WALKS (study dedupe): where walks agree, one point says it
        U_ = np.concatenate([w["used"] for w in walks]); Q_ = np.concatenate([w["q"] for w in walks])
        v_ = np.floor(np.c_[E_, N_, H_] / CLOUD_VOX_M).astype(np.int64) + (1 << 20)
        ky_ = (v_[:, 0] << 42) | (v_[:, 1] << 21) | v_[:, 2]
        o_ = np.lexsort((-seen.astype(np.int16), -Q_.astype(np.int8)) + (() if SHARE_ is None else (-np.nan_to_num(SHARE_, nan=.5),)) + (-(U_ > 0).astype(np.int8),))
        _, fi_ = np.unique(ky_[o_], return_index=True)
        keep_ = np.zeros(len(E_), bool); keep_[o_[fi_]] = True
        n0_ = len(E_)
        E_, N_, H_, over, seen = E_[keep_], N_[keep_], H_[keep_], over[keep_], seen[keep_]
        SHARE_ = None if SHARE_ is None else SHARE_[keep_]
        st_ = 0
        for w in walks:
            nw_ = len(w["e"]); take(w, np.flatnonzero(keep_[st_:st_ + nw_])); st_ += nw_
        STUDY_SAID.append(f"STUDY ONE POINT A {CLOUD_VOX_M * 39.37:.0f} IN CUBE ACROSS THE WALKS: {n0_:,} points to {int(keep_.sum()):,} ({100 * keep_.mean():.0f}%).")
        del U_, Q_, v_, ky_, o_, keep_
        if PINES:
            PINES.still("another walk's dot has its 3 in cube", walks)
    if "surface" in STUDY:             # ONE SURFACE OF THE WALKS (one_surface.py): one file more beside this one, and lines of the log; nothing here is changed, and if it fails nothing is lost
        try:
            import one_surface as ONES
            ONES.of_walks(path, walks, E_, N_, H_, SHARE_, STUDY_SAID.append)
        except Exception as e_:
            STUDY_SAID.append(f"ONE SURFACE, not made ({type(e_).__name__}: {str(e_)[:160]}).")
    sh_ = lambda sel: "; ".join(f"{nm_} {100 * ((seen >= a_) & (seen <= b_) & sel).sum() / max(1, sel.sum()):.0f}%" for nm_, a_, b_ in (("1", 1, 1), ("2", 2, 2), ("3-4", 3, 4), ("5-9", 5, 9), ("10 or more", 10, 255)))  # noqa: E731
    # BUILT CELLS DEEP INSIDE A LIDAR BUILDING (the owner's "solid straight lines of dots ... well into the center of my
    # house"): how many, and of what depth (seen near, the raw depth), to tell a window's view from the depth's fill
    deep = None
    if LK is not None and (LK > 0).any():
        from scipy import ndimage as _nd
        inner = _nd.distance_transform_edt(LK > 0) * CELL
        U_ = np.concatenate([w["used"] for w in walks]); Q_ = np.concatenate([w["q"] for w in walks])
        rr_ = np.floor(N_ / CELL).astype(np.int64) - j0; cc_ = np.floor(E_ / CELL).astype(np.int64) - i0
        okk = (rr_ >= 0) & (rr_ < H) & (cc_ >= 0) & (cc_ < W) & (U_ >= 2)
        dd = np.zeros(len(E_)); dd[okk] = inner[rr_[okk], cc_[okk]]
        bm = U_ >= 2
        deep = (int(bm.sum()), [int(((dd > a) & (dd <= b) & bm).sum()) for a, b in ((1.8288, 3.6576), (3.6576, 1e9))], [int(((dd > 1.8288) & bm & (Q_ == L)).sum()) for L in range(3)])
    cm = lambda a_: np.clip(np.round(a_ * 100), -32767, 32767).astype("<i2")
    own_ = None                            # (own-heights, 6.109: here and nowhere before, so that no step that keeps or drops a dot reads it)
    if HEIGHT_WORDS:
        try:
            if tr is None or "asked-apply" in STUDY:
                raise ValueError("no ground was told of the walks" if tr is None else "asked-apply moved the dots already")
            import own_heights as OWNH
            new_, laid_, said_ = OWNH.lay(walks, H_, i0, j0, W, H, CELL, OWNH.arm_of(STUDY)); own_ = [[OWNH.planes(laid_, q, pe, pn, PLANE_OWN[q][of_]) for of_, (_, pe, pn, _) in enumerate(ps_)] for q, ps_ in enumerate(Ps)]; H_ = new_; STUDY_SAID.append(said_)
        except Exception as e_:
            STUDY_SAID.append(f"     THE DOTS AT THEIR OWN HEIGHTS (built things for the fused model): NOT DONE, the 3D file is as without the word ({type(e_).__name__}: {str(e_)[:160]}).")
    pos = np.stack([cm(E_ - ce), cm(N_ - cn), cm(H_)], 1).ravel()
    # AN EVERGREEN, IN THE FILE ONLY (2026-12-02; the owner's classes: "evergreen. This does need a different class from
    # trees and shrubs"; the map's twelve kinds lump it with tree, and every rule here reads 6): a tree point is 12
    # where the yard labeller's own cells in its 2 ft block (1.6 ft high; 3 or more named tree or evergreen, within 26
    # ft of their cameras) are half or more evergreen, or, with no such block, in its 2 ft column: an evergreen is one
    # from top to bottom.
    kindf = [w["kind"].astype(np.uint8).copy() for w in walks]; ever_said = ""
    if YKC_MAP and "evergreen" in YK_NAMES:
        try:
            ev_ = YK_NAMES.index("evergreen")
            ke_ = np.concatenate([a_[0] for a_ in YKC_MAP]); kn_ = np.concatenate([a_[1] for a_ in YKC_MAP]); kh_ = np.concatenate([a_[2] for a_ in YKC_MAP]); ki_ = np.concatenate([a_[3] for a_ in YKC_MAP])
            mt_ = np.isin(ki_, list(YK_TREE)) & (kh_ > 0.6)
            bk_ = lambda e_, n_, h_: ((np.floor(e_ / 0.6096).astype(np.int64) + (1 << 19)) << 40) | ((np.floor(n_ / 0.6096).astype(np.int64) + (1 << 19)) << 20) | np.clip(np.floor(h_ / 0.5), 0, 1023).astype(np.int64)  # noqa: E731
            ck_ = lambda e_, n_: ((np.floor(e_ / 0.6096).astype(np.int64) + (1 << 19)) << 40) | ((np.floor(n_ / 0.6096).astype(np.int64) + (1 << 19)) << 20)  # noqa: E731

            def tally(keys_, isev_):
                u_, iv_ = np.unique(keys_, return_inverse=True)
                return u_, np.bincount(iv_, minlength=len(u_)), np.bincount(iv_, weights=isev_.astype(np.float64), minlength=len(u_))
            ub_, nb_, eb_ = tally(bk_(ke_[mt_], kn_[mt_], kh_[mt_]), ki_[mt_] == ev_)
            uc_, nc_, ec_ = tally(ck_(ke_[mt_], kn_[mt_]), ki_[mt_] == ev_)

            def look(u_, n_, e_, keys_):
                if not len(u_):
                    return np.zeros(len(keys_), bool), np.zeros(len(keys_), bool)
                j_ = np.clip(np.searchsorted(u_, keys_), 0, len(u_) - 1); hit_ = (u_[j_] == keys_) & (n_[j_] >= 3)
                return hit_, hit_ & (2 * e_[j_] >= n_[j_])
            nt_ = ne_ = 0
            for w, kf_ in zip(walks, kindf):
                tr_ = np.flatnonzero(w["kind"] == 6)
                if not len(tr_):
                    continue
                hb_, evb_ = look(ub_, nb_, eb_, bk_(w["e"][tr_], w["n"][tr_], w["h"][tr_]))
                hc_, evc_ = look(uc_, nc_, ec_, ck_(w["e"][tr_], w["n"][tr_]))
                is_ = np.where(hb_, evb_, evc_)
                kf_[tr_[is_]] = 12; nt_ += len(tr_); ne_ += int(is_.sum())
            ever_said = f" EVERGREEN by the yard labeller's own name (the file's kind 12): {ne_:,} of {nt_:,} tree points."
        except Exception as e_:
            ever_said = f" EVERGREEN: not marked ({type(e_).__name__})."
    if PINES:
        PINES.keep(path, walks, kindf)
    col = np.concatenate([np.c_[w["rgb"], kf_].astype(np.uint8) for w, kf_ in zip(walks, kindf)]).ravel()
    used = np.concatenate([w["used"] for w in walks]).astype(np.uint8)
    if TREE_AGREE:         # in the file only, for the view's colour: 5, a tree past 13 ft that the pictures agree on
        far_ = np.concatenate([(w["kind"] == 6) & (w["used"] == 0) & (w["rng"] > TREE_NEAR_M) & (w["q"] < 2) for w in walks])
        used = np.where(far_, 5, used).astype(np.uint8)
    LINE_ = None                           # (own-line, 6.115: how each dot stands on its own line of sight, by the numbers as the file holds them, so that the judge of the file gets the same)
    if "own-line" in STUDY:
        try:
            import own_line as OWNL
            LINE_ = OWNL.of_walks(walks, pos, used, SHARE_, STUDY_SAID.append)
        except Exception as e_:
            STUDY_SAID.append(f"ITS OWN LINE: not done, the 3D file is as without the word ({type(e_).__name__}: {str(e_)[:160]}).")
    if "dot-from" in STUDY:                # (6.119 (7): which photo each dot is from, in a file of its own beside this one)
        try:
            __import__("fill_learnt").dots_from(path, walks, used, STUDY_SAID.append)
        except Exception as e_:
            STUDY_SAID.append(f"WHICH PHOTO EACH DOT IS FROM: not kept ({type(e_).__name__}: {str(e_)[:160]}).")
    pl = []
    for q, ps_ in enumerate(Ps):
        for of_, (k_, pe, pn, ph) in enumerate(ps_):
            ow_ = own_[q][of_] if own_ is not None else None
            if ow_ is not None:                # (own-heights: an outline as its walk's dots)
                pl.append([q, int(k_), [int(v) for v in np.stack([cm(pe - ce), cm(pn - cn), cm(ow_)], 1).ravel()]])
                continue
            if lean_ is not None and UNDER_AT[q] is not None:      # (its outline stood over that walk's own ground there)
                ph = ph + lean_(q, pe, pn, UNDER_AT[q][0](*__import__("own_ground").off_map(UNDER_AT[q][1], pe, pn)))
            pl.append([q, int(k_), [int(v) for v in np.stack([cm(pe - ce), cm(pn - cn), cm(ph + lift(np.asarray(pe), np.asarray(pn)))], 1).ravel()]])
    import ground_labels as GL
    hdr = {"v": 3, "over": True, "seen": True, "terrain": tr is not None, "at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "middle": [ce, cn], "vox": f_, "voxGround": fg, "voxUnused": fu, "n": int(len(used)),
           "walks": [{"id": w["name"], "n": int(len(w["e"])), "built": bool(w["built"])} for w in walks],
           "kinds": GL.KIND_NAMES + ["evergreen"], "grid": {"i0": int(i0), "j0": int(j0), "w": int(W), "h": int(H), "cellM": CELL},
           "planes": pl}
    if SHARE_ is not None:
        hdr["asked"] = True          # (v4: a byte a point more, the share of the other looks that agree, 0 to 200; 255 nobody else looked)
    if SHARE_ is not None and "ground-even" in STUDY:
        hdr["even"] = "ground-even"  # (so that whoever judges the dots knows how the ground's were asked, 6.129)
    if LINE_ is not None:
        hdr["line"] = True           # (a byte a dot after `asked`: 0 faint, 1 half way, 2 full, 3 as `asked` has it)
    if own_ is not None:
        hdr["heights"] = sorted(HEIGHT_WORDS)[0]
    if (u_ := sorted(w_[13:] for w_ in UNDER_WORDS if w_.startswith("ground-under="))) and u_[0] != "at00":
        hdr["under"] = u_[0]           # (so that the judge of the dots knows a draw when it is given one, 6.109; at00 is today and says nothing)
    hb = json.dumps(hdr).encode()
    pad = lambda b_: b_ + b"\0" * (-len(b_) % 4)
    body = pad(b"MCL1" + np.uint32(len(hb)).tobytes() + hb) + pad(pos.tobytes()) + pad(col.tobytes()) + pad(used.tobytes()) + pad(g8.astype(np.uint8).tobytes()) + pad(LK.astype(np.uint8).tobytes()) + pad(over.tobytes()) + pad(seen.tobytes()) + (b"" if SHARE_ is None else pad(np.where(np.isnan(SHARE_), 255, np.round(np.nan_to_num(SHARE_) * 200)).astype(np.uint8).tobytes())) + (b"" if LINE_ is None else pad(LINE_.tobytes()))
    with gzip.open(path, "wb", compresslevel=6) as f:
        f.write(body)
    print("     STUDY THE 3D VIEW'S POINTS BY USE (0 not used, 1 ground, 2 built, 3 built left out, 4 placed on the lidar, 5 far trees agreed): " + ", ".join(f"{u_}: {int((used == u_).sum()):,}" for u_ in range(6)) + ".")
    print(f"     THE 3D VIEW OF EVERY WALK TOGETHER: {len(used):,} points from {len(walks)} walks (" + ", ".join(f"{w['n']:,}" for w in hdr["walks"]) + f"), one a {f_ * 39.37:.1f} in cube a walk for the built cells the map used, {fg * 39.37:.1f} in for its ground and {fu * 39.37:.1f} in for the rest; {int((used > 0).sum()):,} of them used by the map; {len(pl)} ARCore surfaces; kept as {os.path.basename(path)} ({os.path.getsize(path) / 1e6:.1f} MB)."
          + ("" if tr is None else " " + tr[2] + ".")
          + ("" if deep is None else f" BUILT POINTS DEEP INSIDE THE LIDAR'S BUILDINGS: of {deep[0]:,} built, {deep[1][0]:,} 6-12 ft in from the outline, {deep[1][1]:,} farther; of those over 6 ft in, by depth: neither near nor raw {deep[2][0]:,}, one {deep[2][1]:,}, both {deep[2][2]:,}.")
          + f" SEEN BY (the pictures of every walk with a point in its 1 ft block), every point: {sh_(np.ones(len(seen), bool))}; the built: {sh_(used >= 2)}; the ground: {sh_(used == 1)}."
          + ("" if not CAM_SAID else f" LEFT OUT AS IMPOSSIBLE: {sum(c_[1] for c_ in CAM_SAID):,} of {sum(c_[0] for c_ in CAM_SAID):,} pictures (the camera not {CAM_LOW_M * 3.281:.0f}-{CAM_HIGH_M * 3.281:.0f} ft over the ground; by walk " + ", ".join(f"{c_[1]}" for c_ in CAM_SAID) + f"), {sum(c_[2] for c_ in CAM_SAID):,} cells over {UNDER_M * 3.281:.0f} ft under the ground.")
          + ("" if not SHAPE_SAID else f" THE LIDAR'S BUILT SQUARES A WALK'S OWN DEPTH CALLS PLANTS, taken out before its photos' lines are put on the lidar: by walk "
             + ", ".join(f"{c_[2]:,} sq ft of the {c_[3]:,} it has cells round (and {c_[4]:,} sq ft under 11 ft tall with no built cells of its own round them)" for c_ in SHAPE_SAID) + ".")
          + ("" if not RIM_SAID else f" A NEARER BUILT THING'S DEPTH ON A TREE LABEL (the label's rim), left out: {sum(c_[1] for c_ in RIM_SAID):,} of {sum(c_[0] for c_ in RIM_SAID):,} tree cells; A PLANT'S DEPTH ON A BUILT LABEL, the same way: {sum(c_[3] for c_ in RIM_SAID):,} of {sum(c_[2] for c_ in RIM_SAID):,} built cells.")
          + ("" if not SKYL_SAID else f" A DEPTH ON A PIXEL THE LABELLER CALLS SKY, left out: {sum(c_[0] for c_ in SKYL_SAID):,} of {sum(c_[1] for c_ in SKYL_SAID):,} cells.")
          + ever_said
          + ("" if not TREE_SAID else f" A TREE'S DEPTH PAST {TREE_NEAR_M * 3.281:.0f} FT, left out: {sum(c_[1] for c_ in TREE_SAID):,} of {sum(c_[0] for c_ in TREE_SAID):,} tree cells.")
          + ("" if not GREEN_SAID else f" OF THE TREE CELLS PAST {TREE_NEAR_M * 3.281:.0f} FT, KEPT FOR BEING GREEN IN THE PICTURE (a pine; tree-green, a trial): {sum(c_[1] for c_ in GREEN_SAID):,} of {sum(c_[0] for c_ in GREEN_SAID):,}.")
          + ("" if not AGREE_SAID else f" OF THE TREE CELLS PAST {TREE_NEAR_M * 3.281:.0f} FT, KEPT WHERE {TREE_AGREE} PICTURES OR MORE PUT A TREE IN THE SAME 2 FT BLOCK: {sum(c_[1] for c_ in AGREE_SAID):,} of {sum(c_[0] for c_ in AGREE_SAID):,}.")
          + ("" if not OCC_SAID else f" THE DEPTH THAT LOOKED THROUGH A WALL, left out (its line from its camera crossed a wall of the walk's best depth over {OCC_GAP_M * 3.281:.0f} ft before it): "
             + f"{sum(sum(o_[2]) for o_ in OCC_SAID):,} of {sum(o_[1] for o_ in OCC_SAID):,} cells of the weaker depth (neither near nor raw {sum(o_[2][0] for o_ in OCC_SAID):,}, one {sum(o_[2][1] for o_ in OCC_SAID):,}); "
             + f"built {sum(o_[3][2] for o_ in OCC_SAID):,}, ground {sum(o_[3][1] for o_ in OCC_SAID):,}, the rest {sum(o_[3][0] for o_ in OCC_SAID):,}; by walk " + ", ".join(f"{sum(o_[2]):,}" for o_ in OCC_SAID) + ".")
          + ("" if bd is None else " The weaker depth left out where better was seen (from under 20 ft, the raw depth): " + "; ".join(
              f"{nm_} {bd['dropped'][g_]:,} of {bd['all'][g_]:,} (kept by depth, neither {bd['kept'][g_][0]:,}, one {bd['kept'][g_][1]:,}, both {bd['kept'][g_][2]:,})" for g_, nm_ in ((1, "built"), (0, "ground"))) + "."))
    if NAIP_GRID is not None and LIDAR_GRID is not None and "naip" in STUDY:     # THE CANOPY FROM ABOVE (a study's witness only)
        import cloud_study as CS
        try:
            STUDY_SAID.extend(CS.naip_canopy(walks, NAIP_GRID, LIDAR_GRID))
        except Exception as e_:
            STUDY_SAID.append(f"STUDY THE CANOPY FROM ABOVE: not measured ({type(e_).__name__}).")
    if "ground" in STUDY:
        try:
            STUDY_SAID.extend(ground_study(walks, i0, j0, W, H, LIDAR_GRID))
        except Exception as e_:
            STUDY_SAID.append(f"STUDY THE WALKS' GROUND, THREE WAYS: not measured ({type(e_).__name__}: {str(e_)[:80]}).")
    if ROOF_SKY and LIDAR_GRID is not None:
        import cloud_study as CS
        try:
            STUDY_SAID.extend(CS.roof_sky_said(ROOF_SKY, LIDAR_GRID))
        except Exception as e_:
            STUDY_SAID.append(f"STUDY THE ROOFS' TOPS FROM THE WALK'S OWN SKY: not measured ({type(e_).__name__}: {str(e_)[:80]}).")
    for l_ in STUDY_SAID:
        print("     " + l_)
WALL_NEAR_FT = 4       # an edge square takes the walls within this of it
# NOISE OFF A WALL IS NOT A WALL (2026-11-29, the owner, on every walk together: "you can clearly see the real building
# edge with a dense line of points... and then there's relatively few floating points a few feet further than that...
# as more walks add more noise points, it adds a false consensus of points off of the wall. So every walk is causing a
# bit of a creeping outwards"): a count passes a fixed threshold more often the more walks there are, a share of the
# densest wall near it does not. A wall square beside a lidar shape holds this share of the most wall cells on a
# square within WALL_NEAR_FT, and an edge's offset is the median of its walls weighted by their cells.
WALL_SHARE = 0.1


def crest_across(N, reach=3, sig=1.5):
    """N (cells a square) read as walls: -> how drawn out it is round each square (0 round, 1 a line), and the most of N ACROSS the way
    it runs there, the square's own neighbours along the run among them (one square's luck makes no crest)."""
    from scipy import ndimage as _nd
    N = np.asarray(N, float); r, c = np.indices(N.shape, float)
    g = lambda a: _nd.gaussian_filter(a, sig, mode="constant", truncate=2.0)  # noqa: E731
    w = g(N) + 1e-9; mr, mc = g(N * r) / w, g(N * c) / w
    rr, cc, rc = g(N * r * r) / w - mr * mr, g(N * c * c) / w - mc * mc, g(N * r * c) / w - mr * mc
    th = 0.5 * np.arctan2(2 * rc, cc - rr); run = np.sqrt((cc - rr) ** 2 + 4 * rc * rc) / np.maximum(cc + rr, 1e-9)
    ur, uc = np.sin(th), np.cos(th); at = lambda k, m: _nd.map_coordinates(N, [r + k * ur + m * uc, c + k * uc - m * ur], order=1)  # noqa: E731
    top = sum(at(k, 0) for k in (-1, 0, 1)) / 3
    for m in range(1, reach + 1):
        top = np.maximum(top, np.maximum(at(0, m), at(0, -m)))
    return run, top


def smear_of(stands, n, share, across=0.0):
    """The squares of `stands` that are only a wall's smear: under `share` of the most cells on a square within 2 ft; and, with
    `across`, on something drawn out, under that share of the most ACROSS its run instead (THIN_ACROSS)."""
    from scipy import ndimage as _nd
    N = np.where(stands, n, 0); halo = stands & (n < share * _nd.maximum_filter(N, size=5))
    if across > 0 and stands.any():
        run, top = crest_across(N); halo = stands & np.where(run >= THIN_RUN, n < across * top, halo)
    return halo


def fill_top(base, top, fill, r, near=None):
    """How high the squares filled in as a building's inside stand (m), from the solid squares round them. As it was: the tallest within r squares, which
    beside a gable, or under a crown the lidar took for roof, stood a wall 25 ft up where the twin saw it end at 15 (docs/TWIN-TUNING.md 6.28).
    near: the middle of so many solid squares nearest each."""
    near = FILL_TOP if near is None else near
    from scipy import ndimage
    from scipy.spatial import cKDTree
    if not near:
        return np.where(fill, ndimage.maximum_filter(np.where(base, top, 0), size=2 * r + 1), top)
    y, x = np.nonzero(base & (top > 0)); fy, fx = np.nonzero(fill); out = np.array(top, float)
    if len(y) and len(fy):
        k = min(near, len(y)); _, q = cKDTree(np.c_[y, x].astype(float)).query(np.c_[fy, fx].astype(float), k=k)
        out[fy, fx] = np.median(top[y, x][np.asarray(q).reshape(len(fy), k)], axis=1)
    return out


def no_lidar():
    """THE FILE OF A LOT WITH NO LIDAR (`--lidar -`, 2026-12-25): one square and nothing on it. Every rule that makes the walks' own walls into solids stands inside the lidar's part, and with no file
    at all none of them ran: a drawn garage of 13 ft was 44 solid of 196 squares without a file, 144 with an empty one, 144 with its lidar. It says nothing, so it takes nothing."""
    z = base64.b64encode(zlib.compress(b"\0", 9)).decode()
    return {"v": 1, "cellM": CELL, "i0": 0, "j0": 0, "w": 1, "h": 1, "enc": "zlib+base64", "kinds": z, "tops": z, "vtops": z}


def erased_squares(edits, i0, j0, W, H):
    """The ground squares the owner rubbed out, at the size they were rubbed out at"""
    m = np.zeros((H, W), bool); f = max(1, int(round(float((edits or {}).get("cellM") or CELL) / CELL)))
    for e in (edits or {}).get("erased") or []:
        if len(e) >= 3 and e[0] == "g":
            c, r = int(e[1]) * f - i0, int(e[2]) * f - j0; m[max(0, r):max(0, r + f), max(0, c):max(0, c + f)] = True
    return m


def named_built(phone, yard):
    """Of cells at the ground's height, those the labellers call a building: the yard labeller's wall or roof; where it says nothing, the phone's "building". Its floor (a deck, a patio taken for one) may be ground."""
    return np.isin(yard, (8, 10)) | ((yard == 0) & (phone == 3))


def dense_only(mask, n, share, r):
    """mask, less the squares holding under share of the most n on a mask square within r squares."""
    if not mask.any():
        return mask
    from scipy import ndimage as _nd
    peak = _nd.maximum_filter(np.where(mask, n, 0), size=2 * r + 1)
    return mask & (n >= share * peak)


def sight_lines(walks, i0, j0, W, H, top, own_top, step=0.1, reach=6.0, sky_reach=10.0, m=0.3, low_to=1.8, things=0.0):
    """WHAT THE WALKS SAW THROUGH (2026-12-25, docs/LIDAR-GATES.md): of the squares where something is SAID to stand as high as `top` (m over the ground; 0
    not asked), what the walks' own sight lines say of it. A line runs from the camera to the cell its picture's depth put down (quality 1 or better, within
    `reach` m), or along a pixel of sky; it ends for good where it comes to a thing the walks themselves saw standing that high (own_top, m; 0 none): what a
    window shows behind a wall is no look into the house. A walk that may be so far out of place ("out", m) is heard only on squares farther than that inside
    what is asked: what it saw beside a standing shed would else open the shed. Heights are over the walk's own ground on the square, and over the yard's where that ground is boards.
      low   the line passed under 6 ft (or under the top, if that is lower) and over 1 ft, and ended on the ground or in the sky: no wall there
      roof  the line went through the top itself, from `m` under it to `m` over it or the other way, all on asked squares: no roof there
      over  the line passed 6 in to 4 ft over what the walks saw standing there, under the top it is said to have: it is no higher
    low_to: m, for `low` in place of the 6 ft; things: m, a line that ends on a thing no farther off than this is heard for `low` too (it stops 2 ft short of it).
    -> {name: (lines, pictures)}, "any": squares a line passed 1-6 ft up; each count over the square alone, the roof's over it and the eight round it."""
    from scipy import ndimage as _nd
    n = H * W; tp = np.where(top > 0, top, 0.0).ravel(); ot = own_top.ravel()
    lines = {k: np.zeros(n, np.int64) for k in ("low", "roof", "over", "any")}; pics = {k: [] for k in ("low", "roof", "over")}
    near8 = np.array([-W - 1, -W, -W + 1, -1, 0, 1, W - 1, W, W + 1])
    st = np.zeros(n)
    try:                                       # a deck's boards taken for the ground: the walk's ground stands over the yard's by so much (cloud_study.ground_step)
        import cloud_study as CS
        st = np.where(tp <= DECK_TOP_M, np.maximum(0.0, np.nan_to_num(CS.ground_step(walks, i0, j0, W, H, CELL, top > 0))).ravel(), 0.0)     # (only what is low enough to be one)
    except Exception:
        pass

    def mark(k, idx, pc):
        lines[k] += np.bincount(idx, minlength=n); pics[k].append(np.unique(idx * 100_000_000 + pc))

    for q, w in enumerate(walks):
        if not len(w["e"]) or "ce" not in w:
            continue
        # the walk's own ground under each square, from the ground its cells were measured over, the nearest where it has none
        c = np.floor(w["e"] / CELL).astype(np.int64) - i0; r = np.floor(w["n"] / CELL).astype(np.int64) - j0
        k = (c >= 0) & (r >= 0) & (c < W) & (r < H); at = r[k] * W + c[k]
        num = np.bincount(at, minlength=n).reshape(H, W)
        if not num.any():
            continue
        G = np.bincount(at, weights=w["gy"][k], minlength=n).reshape(H, W) / np.maximum(num, 1)
        ix = _nd.distance_transform_edt(num == 0, return_indices=True)[1]; G = G[ix[0], ix[1]].ravel()
        ok = (w["q"] >= 1) & (w["used"] != 4) & (w["rng"] > 0.5) & (w["rng"] <= reach)
        lp = w.get("loose_pics", ())                   # (nor the pictures of a part of the walk nothing tied to the others: nobody knows how far out those stand)
        if len(lp):
            ok = ok & ~np.isin(w["pic"], lp)
        tq = tp
        if w.get("out"):
            tq = np.where(_nd.binary_erosion((tp > 0).reshape(H, W), structure=np.ones((3, 3)), iterations=int(np.ceil(w["out"] / CELL))).ravel(), tp, 0.0)
            if not tq.any():
                continue
        gy = w["gy"][ok]
        C = np.c_[w["ce"][ok], w["cn"][ok], w["ch"][ok] + gy]; D = np.c_[w["e"][ok], w["n"][ok], w["h"][ok] + gy] - C
        R = np.linalg.norm(D, axis=1); D = D / np.maximum(R, 1e-9)[:, None]
        gr = np.isin(w["kind"][ok], (1, 3, 4, 5)) & (np.abs(w["h"][ok]) <= 0.15)
        sets = [(C, D, R - np.where(gr, 0.0, 0.6), gr | (R <= things), w["pic"][ok].astype(np.int64))]      # (a line that ends on a thing stops 2 ft short of it)
        if "sky" in w:
            c_, d_, p_ = w["sky"]
            if len(lp):
                kl = ~np.isin(p_, lp); c_, d_, p_ = c_[kl], d_[kl], p_[kl]
            sets.append((c_, d_, np.full(len(c_), sky_reach), np.ones(len(c_), bool), p_))
        for C, D, R, sure, pc in sets:
            pc = pc % 1_000_000 + q * 1_000_000
            for a in range(0, len(C), 200_000):
                c1, d1, r1, s1, p1 = C[a:a + 200_000], D[a:a + 200_000], R[a:a + 200_000], sure[a:a + 200_000], pc[a:a + 200_000]
                L = len(c1); live = np.ones(L, bool); last = {k: np.full(L, -1, np.int64) for k in ("low", "any", "over")}
                side = np.zeros(L, np.int8); flip = np.full(L, -1, np.int64); was = np.zeros(L); had = np.zeros(L, bool)
                for t in np.arange(0.5, float(r1.max(initial=0)) + step, step):
                    live &= t <= r1
                    j = np.flatnonzero(live)
                    if not len(j):
                        break
                    x = c1[j] + t * d1[j]
                    cc = np.floor(x[:, 0] / CELL).astype(np.int64) - i0; rr = np.floor(x[:, 1] / CELL).astype(np.int64) - j0
                    inb = (cc >= 0) & (rr >= 0) & (cc < W) & (rr < H); had[j[~inb]] = False; side[j[~inb]] = 0
                    j, x, sq = j[inb], x[inb], (rr * W + cc)[inb]
                    h = x[:, 2] - G[sq]
                    hit = (ot[sq] > 0) & (h < ot[sq]); live[j[hit]] = False          # the walks' own thing stands in its way
                    j, sq, h = j[~hit], sq[~hit], h[~hit] + st[sq[~hit]]
                    T = tq[sq]; asked = T > 0
                    low = asked & (h >= 0.3) & (h <= np.minimum(low_to, T - 0.15))
                    for k_, g in (("any", low), ("low", low & s1[j]), ("over", asked & (ot[sq] > 0) & (h > ot[sq] + 0.15) & (h < np.minimum(ot[sq] + 1.2, T - m)))):
                        g = g & (last[k_][j] != sq); i = j[g]; last[k_][i] = sq[g]     # a square once a line
                        if k_ == "any":
                            lines["any"] += np.bincount(sq[g], minlength=n)
                        else:
                            mark(k_, sq[g], p1[i])
                    # through the top: where it changed sides is remembered, and counted once the line is `m` past it
                    d = np.where(asked, h - T, 0.0)
                    out = ~asked; side[j[out]] = 0; flip[j[out]] = -1; had[j[out]] = False
                    jj, sj, dj = j[asked], sq[asked], d[asked]
                    ch = had[jj] & (np.sign(dj) != np.sign(was[jj])); flip[jj[ch]] = sj[ch]; was[jj] = dj; had[jj] = True
                    now = np.where(dj < -m, -1, np.where(dj > m, 1, 0)).astype(np.int8)
                    done = (now != 0) & (side[jj] != 0) & (now != side[jj]) & (flip[jj] >= 0)
                    if done.any():
                        f = flip[jj[done]]; p_ = p1[jj[done]]; nb = (f[:, None] + near8).ravel(); pp = np.repeat(p_, 9); fc = np.repeat(f % W, 9)
                        g = (nb >= 0) & (nb < n) & (np.abs(nb % W - fc) <= 1); mark("roof", nb[g], pp[g])
                    side[jj] = np.where(now != 0, now, side[jj])
    out = {"any": lines["any"].reshape(H, W) > 0}
    for k in ("low", "roof", "over"):
        u = np.unique(np.concatenate(pics[k])) // 100_000_000 if pics[k] else np.zeros(0, np.int64)
        out[k] = (lines[k].reshape(H, W), np.bincount(u.astype(np.int64), minlength=n).reshape(H, W))
    return out


def seen_well(mask, key, src, h, cams, min_h=0.9, need=1.0):
    """WHICH PIECES THE WALKS SAW WELL BY THEMSELVES (2026-12-25, docs/LIDAR-GATES.md row 7), for the small ones: several weak signs or one strong one, no bar
    on any of them alone (the owner, 2026-12-21, of a very good look). A piece whose cells span `min_h` m (3 ft) or more of height is taken where these come to
    `need`: every walk past the first 1; how far round it the pictures were taken from, 1 for 45 degrees and in proportion under it; how many
    pictures, up to a half for four or more. One picture alone is never enough. mask: the squares; key, src, h: the built cells' square, source (walk *
    100000 + picture; 99999 the walk's kept points) and height; cams: {source: (east, north)} on the map."""
    from scipy import ndimage as _nd
    lab, k = _nd.label(mask, structure=np.ones((3, 3)))
    out = np.zeros_like(mask)
    if not k:
        return out
    of = lab.ravel()[key]; on = np.flatnonzero(of > 0); on = on[np.argsort(of[on], kind="stable")]
    yx = _nd.center_of_mass(mask, lab, np.arange(1, k + 1)); ends = np.searchsorted(of[on], np.arange(1, k + 2))
    for p in range(k):
        i = on[ends[p]:ends[p + 1]]
        if len(i) < MIN_PTS or np.percentile(h[i], 95) - np.percentile(h[i], 5) < min_h:
            continue
        ss, cnt = np.unique(src[i], return_counts=True); ss = ss[cnt >= MIN_PTS] if (cnt >= MIN_PTS).any() else ss
        pic = [s_ for s_ in ss if s_ % 100000 != 99999]
        a = np.sort([np.arctan2(cams[s_][1] - yx[p][0], cams[s_][0] - yx[p][1]) for s_ in pic if s_ in cams])
        apart = 2 * np.pi - np.diff(np.r_[a, a[0] + 2 * np.pi]).max() if len(a) >= 2 else 0.0
        if len(ss) >= 2 and len(np.unique(ss // 100000)) - 1 + min(1.0, np.degrees(apart) / 45) + min(0.5, len(pic) / 8) >= need:
            out[lab == p + 1] = True
    return out


def wmedian(v, w):
    """The median of v weighted by w."""
    o = np.argsort(v); c = np.cumsum(w[o])
    return float(v[o][min(len(v) - 1, int(np.searchsorted(c, c[-1] / 2)))])
WALL_SPREAD_FT = 8     # an edge square with no walls near takes the offset of the edge within this that has one
WALL_INSET_FT = 2      # asked of a roof's edge where the walks saw no wall (structures.js WALL_INSET_M). It DRAWS the wall 1 ft in, not 2, where it lies square to the grid: distances fall on half feet and the test is "or equal". Not mended: docs/TWIN-TUNING.md 6.90 (1)
CONFIRM_SHARE = 0.25   # walls found along this share of the edge the walks looked at: the shape is confirmed
SEEN_SHARE = 0.5       # the walks looked at this share of a shape's edge: they could judge it
DECK_SHARE = 0.3       # a low shape with its boards lying flat over this share of what was looked at is a deck
DECK_TOP_M = 2.5       # a lidar shape no taller than this may be a deck
WALK_ONLY_SQFT = number("walkonly", 16)    # (TUNE_NEW walkonly=) a solid piece the lidar does not have stands on the walks alone only this big
WALLS_FILL_FT = 8      # never-seen squares between the walks' own walls and the lidar's pieces, within this, are the building's inside


def _slid(V, x, y, z):
    V = V.copy(); V[:3, 3] += (x, y, z); return V


def cast_pictures(d, cut, gtree, gmed, scale=1.0, reach=None, smooth=False, colour=False, under=None):
    """THE PICTURES' OWN GROUND (2026-11-25; the owner: "look into how we can make better use of it, because I gave
    pretty clear views of the ground"). The walk's kept points are thinned to one a small cube, so a clear view of a
    drive leaves a few points a square foot. Every picture also keeps, on one 72 x 128 grid, the camera's raw depth
    (key-NNNN.rdepth) and, since 2026-11-24, the phone's own label (key-NNNN.sem): each cell is a labelled point in
    space. Those within CAST_MAX_M, sure enough, and within GROUND_M of the walk's ground are the ground as that
    picture saw it: thousands a picture instead of dozens. -> (x, z session, label + 1) arrays, pictures used."""
    import re
    keys = []
    for n in sorted(x for x in os.listdir(d) if re.fullmatch(r"keys-\d+\.json", x)):
        keys += json.load(open(os.path.join(d, n)))
    # THE PICTURES' POSES THE RIGHT WAY ROUND (2026-11-25): the app keeps ARCore's VIEW matrix (session to camera), the
    # web page kept camera to session; segment_study.pose_keys tells which by the track. This tool read every app walk's
    # pictures inside out until today, so what it said of pictures before then is void.
    import segment_study as SS
    bad0_ = SS.BAD_KEYS[0]
    SS.pose_keys(keys, SS.read_track(d))
    if SS.BAD_KEYS[0] > bad0_:
        print(f"  {os.path.basename(os.path.normpath(d))}: {SS.BAD_KEYS[0] - bad0_} picture(s) kept with no pose, LEFT OUT (of {len(keys) + SS.BAD_KEYS[0] - bad0_}).")
    X, Z, Lb, Cc, R, Ad, used = [], [], [], [], [], [], 0
    Pn, SX, SZ, SH, SK, SP, SR, SL = [], [], [], [], [], [], [], []   # each ground cell's picture; the built cells (x, z, height, kind, picture, range, the phone's own label)
    reach = CAST_MAX_M if reach is None else reach
    # THE YARD'S THINGS BY NAME (yard_labels.py, 2026-11-27): each picture's CLIPSeg labels on its depth grid, if the walk has them
    ylab = {}
    try:
        yz = np.load(os.path.join(d, "yard-labels.npz"), allow_pickle=False)
        ylab = dict(zip(json.loads(str(yz["pics"])), yz["idx"]))
    except Exception:
        ylab = {}
    YX, YZ, YI = [], [], []
    KX, KZ, KH, KI = [], [], [], []
    CLOUD_CELLS.clear(); WALL_CELLS.clear(); SKY_RAYS.clear(); FAR_RAYS.clear(); FIT_CELLS.clear(); LOOSE_PICS.clear(); ASK_PICS.clear(); ASK_GOOD.clear(); ASK_GROUND.clear()
    # THE POINTS ARCORE ITSELF TRACKS (bridge 12), seen twice or more, for holding each picture's fitted ground against
    PT_CHECK.clear(); mpts_ = None
    try:
        rows_ = []
        for fn_ in sorted(x for x in os.listdir(d) if x.startswith("pts-") and x.endswith(".json")):
            rows_ += (json.load(open(os.path.join(d, fn_))).get("points") or [])
        if rows_:
            mpts_ = np.asarray([r_[1:6] for r_ in rows_ if len(r_) >= 6 and r_[5] >= 2], np.float64) * np.array([scale, scale, scale, 1, 1])
            if len(mpts_) < 50:
                mpts_ = None
    except Exception:
        mpts_ = None
    CAM_OFF[0] = CAM_OFF[1] = 0; SKY_LABEL[0] = SKY_LABEL[1] = 0
    q_ = None
    if colour:
        try:
            from PIL import Image
        except Exception:
            colour = False
    MOVES = {}           # each picture's camera turn (degrees a second) and speed (m a second), from the picture before it
    if SIG_ON:
        tt_ = np.array([float(k_.get("t", 0)) for k_ in keys])
        dts_ = np.diff(tt_); dts_ = dts_[dts_ > 0]
        un_ = 1000.0 if len(dts_) and np.median(dts_) > 50 else 1.0      # the pictures' times in milliseconds or seconds
        for i_ in range(1, len(keys)):
            dt_ = (tt_[i_] - tt_[i_ - 1]) / un_
            if not (0.02 < dt_ <= 3.0) or keys[i_].get("c2w") is None or keys[i_ - 1].get("c2w") is None:
                continue
            A_, B_ = np.asarray(keys[i_]["c2w"], np.float64), np.asarray(keys[i_ - 1]["c2w"], np.float64)
            cs_ = np.clip((np.trace(A_[:3, :3] @ B_[:3, :3].T) - 1) / 2, -1, 1)
            MOVES[i_] = (float(np.degrees(np.arccos(cs_)) / dt_), float(np.linalg.norm(A_[:3, 3] - B_[:3, 3]) / dt_))
    LOOSE_PICS.update(i_ for i_, k in enumerate(keys) if k.get("loose"))
    for pic_no, k in enumerate(keys):
        if k.get("t", 0) < cut:
            continue
        fs, fr = os.path.join(d, k["name"].replace(".jpg", ".sem")), os.path.join(d, k["name"].replace(".jpg", ".rdepth"))
        if not (os.path.exists(fs) and os.path.exists(fr)):
            continue
        b = np.fromfile(fs, dtype=np.uint8); r = np.fromfile(fr, dtype="<u2")
        nx, ny = int(r[0]), int(r[1])
        if len(r) < 2 + 2 * nx * ny or len(b) < 4 + nx * ny or (int(b[0]) | (int(b[1]) << 8)) != nx:
            continue
        dist = r[2:2 + nx * ny].astype(np.float64) / 1000.0 * scale   # the phone's metres to the map's when the twin was moved (twin-onref.mjs)
        conf = r[2 + nx * ny:2 + 2 * nx * ny].astype(np.float64) / 255.0
        lab = b[4:4 + nx * ny].astype(np.int64)
        sure = b[4 + nx * ny:4 + 2 * nx * ny] >= 128 if len(b) >= 4 + 2 * nx * ny else np.ones(nx * ny, bool)
        m = (dist > 0.4) & (dist <= reach) & (conf >= CAST_CONF) & (lab < 12) & sure
        # (--smooth) where the raw depth has nothing, ARCore's smoothed depth (key-NNNN.sdepth, no holes), to the same reach
        fsd = os.path.join(d, k["name"].replace(".jpg", ".sdepth"))
        hole = np.zeros(nx * ny, bool)
        dist0_, sdist_, akg_, lum_ = dist, None, None, None
        if smooth and os.path.exists(fsd):
            sd = np.fromfile(fsd, dtype="<u2")
            if len(sd) >= 2 + nx * ny and int(sd[0]) == nx and int(sd[1]) == ny:
                sdist = sd[2:2 + nx * ny].astype(np.float64) / 1000.0 * scale
                sdist_ = sdist
                hole = ~((dist > 0.4) & (conf >= CAST_CONF)) & (sdist > 0.4) & (sdist <= min(reach, FILL_M)) & (lab < 12) & sure
                dist = np.where(hole, sdist, dist); m = m | hole
        # A DEPTH ON A PIXEL THE YARD LABELLER CALLS SKY (study sky-label; docs/SCAN-PLAN.md 144): of 1,317,573 such cells
        # on the nine walks another walk's best depth found nothing at 97% and the walk's own sky lines crossed 93%
        if "sky-label" in STUDY and SKY_IDX is not None:
            fy1_ = os.path.join(d, k["name"].replace(".jpg", ".yk"))
            if os.path.exists(fy1_):
                y1_ = np.fromfile(fy1_, dtype=np.uint8)
                if len(y1_) >= 4 + nx * ny and (int(y1_[0]) | (int(y1_[1]) << 8)) == nx:
                    sk1_ = m & (y1_[4:4 + nx * ny] == SKY_IDX)
                    SKY_LABEL[0] += int(sk1_.sum()); SKY_LABEL[1] += int(m.sum())
                    m = m & ~sk1_
        if PINES:
            PINES.photo(d, pic_no, k, nx, ny, dist0_, conf, sdist_, m, reach, min(reach, FILL_M))
        if not m.any():
            continue
        V = k["c2w"]
        Pi = np.linalg.inv(np.asarray(k["proj"], np.float64).reshape(4, 4).T * np.array([[LENS], [LENS], [1.0], [1.0]]))
        jj, ii = np.divmod(np.flatnonzero(m), nx)
        u, v = 2 * (ii + 0.5) / nx - 1, 1 - 2 * (jj + 0.5) / ny
        a4 = np.stack([u, v, -np.ones_like(u), np.ones_like(u)], 1) @ Pi.T
        b4 = np.stack([u, v, np.ones_like(u), np.ones_like(u)], 1) @ Pi.T
        dc = b4[:, :3] / b4[:, 3:4] - a4[:, :3] / a4[:, 3:4]
        dw = dc @ V[:3, :3].T
        dw /= np.linalg.norm(dw, axis=1, keepdims=True)
        P = V[:3, 3][None, :] + dw * dist[m][:, None]
        if under is None:
            _, near = gtree.query(np.floor(P[:, [0, 2]])); gat_ = gmed[near]
        else:
            gat_ = under(P[:, 0], P[:, 2])      # (ground-under: own_ground.py)
        hgt = P[:, 1] - gat_
        g = np.abs(hgt) <= GROUND_M
        # A SMALL TILTED PLANE THROUGH THIS PICTURE'S OWN SURE GROUND CELLS NEAR THE FEET (2026-12-03, docs/SCAN-PLAN.md
        # 163; cloud_study.local_ground_fit): the cells the phone itself calls road, sidewalk or terrain, by the RAW
        # depth (never the smoothed fill), sure, within FIT_R_M of the camera's foot and 16 in to 8.5 ft under it. The
        # walk's 1 m ground is not asked: this is the picture's own ground, in the walk's own frame, with the camera's
        # height over it MEASURED (the owner: the phone is not carried at one height).
        try:
            hd_ = np.hypot(P[:, 0] - V[0, 3], P[:, 2] - V[2, 3]); dr_ = V[1, 3] - P[:, 1]
            fs_ = np.isin(lab[m], (4, 5, 6)) & ~hole[m] & (conf[m] >= FIT_CONF) & (hd_ <= FIT_R_M) & (dr_ > 0.4) & (dr_ < 2.6)
            if fs_.sum() >= 60:
                import cloud_study as _CSF
                lf_ = _CSF.local_ground_fit(P[fs_])
                if lf_ is not None:
                    a_f, b_f, c_f, mid_f, kp_f, sp_f = lf_
                    pk_ = P[fs_][kp_f]
                    yf_ = a_f * (pk_[:, 0] - mid_f[0]) + b_f * (pk_[:, 2] - mid_f[1]) + c_f
                    if FIT_RAMP:
                        yf_ = yf_ - FIT_RAMP * hd_[fs_][kp_f]
                    camh_f = (V[1, 3] - (a_f * (V[0, 3] - mid_f[0]) + b_f * (V[2, 3] - mid_f[1]) + c_f)) / np.sqrt(1 + a_f * a_f + b_f * b_f)
                    # THE SAME PATCH BY THE POINTS ARCORE TRACKS (docs/SCAN-PLAN.md 169): those seen twice or more that lie
                    # over this picture's patch and within 16 in of its plane; with 8 or more, a plane through them alone.
                    if mpts_ is not None:
                        rad_ = float(np.hypot(pk_[:, 0] - mid_f[0], pk_[:, 2] - mid_f[1]).max())
                        py_ = a_f * (mpts_[:, 0] - mid_f[0]) + b_f * (mpts_[:, 2] - mid_f[1]) + c_f
                        mk_ = (np.hypot(mpts_[:, 0] - mid_f[0], mpts_[:, 2] - mid_f[1]) <= rad_) & (np.abs(mpts_[:, 1] - py_) <= 0.4)
                        if mk_.sum() >= 8:
                            A_ = np.c_[mpts_[mk_, 0] - mid_f[0], mpts_[mk_, 2] - mid_f[1], np.ones(int(mk_.sum()))]
                            cp_, *_r = np.linalg.lstsq(A_, mpts_[mk_, 1], rcond=None)
                            vx0_, vz0_ = mid_f[0] - V[0, 3], mid_f[1] - V[2, 3]; vn0_ = float(np.hypot(vx0_, vz0_)) or 1.0
                            PT_CHECK.append((int(mk_.sum()), float(cp_[2] - c_f), float((cp_[0] * vx0_ + cp_[1] * vz0_) / vn0_), float((-cp_[0] * vz0_ + cp_[1] * vx0_) / vn0_),
                                             float((a_f * vx0_ + b_f * vz0_) / vn0_), float((-a_f * vz0_ + b_f * vx0_) / vn0_), float(np.median(np.abs(mpts_[mk_, 1] - py_[mk_]))), rad_))
                    # the plane's slope ALONG the line from the camera's foot to the patch and ACROSS it (rise over run), and how far off the patch lies
                    vx_, vz_ = mid_f[0] - V[0, 3], mid_f[1] - V[2, 3]; vn_ = float(np.hypot(vx_, vz_)) or 1.0
                    FIT_CELLS.append((pk_[:, 0].astype(np.float32), pk_[:, 2].astype(np.float32), yf_.astype(np.float32), float(camh_f), sp_f, pic_no,
                                      float((a_f * vx_ + b_f * vz_) / vn_), float((-a_f * vz_ + b_f * vx_) / vn_), vn_, float(k.get("t", 0)), hd_[fs_][kp_f].astype(np.float32)))
        except Exception:
            pass
        fa = os.path.join(d, k["name"].replace(".jpg", ".ade"))
        ak_all = np.zeros(len(P), np.uint8)
        if ADE and os.path.exists(fa):
            ab = np.fromfile(fa, dtype=np.uint8)
            if len(ab) >= 4 + nx * ny and (int(ab[0]) | (int(ab[1]) << 8)) == nx:
                ak_all = ab[4:4 + nx * ny][np.flatnonzero(m)]
                akg_ = ab[4:4 + nx * ny]
        # THE BUILT THINGS AT ANY HEIGHT (2026-11-27): the large labeller's walls, pillars, floors off the ground and
        # roofs seen from under, wherever they stand up to STRUCT_TOP_M, put down onto their squares with their height
        # and A POOL (11, the yard labeller; 2026-11-28) wherever its cells lie, at the ground or under it: a pool's water is
        # below its edge, and the depth on water is poor (what it reflects), so from POOL_LOW_M under the ground
        sb = ((~g & np.isin(ak_all, (8, 9, 10)) & (hgt > -0.5)) | ((ak_all == POOL_K) & (hgt > POOL_LOW_M))) & (hgt <= STRUCT_TOP_M)
        if CLOUD_ON:
            wl_ = sb & (ak_all == 8) & (hgt > 0.5) & (hgt < 2.5)
            if wl_.any():
                fill_ = hole[m][wl_]
                WALL_CELLS.append(np.c_[P[wl_, 0], P[wl_, 2], dist[m][wl_], fill_, np.full(int(wl_.sum()), V[0, 3]), np.full(int(wl_.sum()), V[2, 3]), np.full(int(wl_.sum()), pic_no), hgt[wl_]].astype(np.float32))
            rgb_ = np.zeros((len(P), 3), np.uint8)
            fj_ = os.path.join(d, k["name"])
            if os.path.exists(fj_):
                try:
                    from PIL import Image as _Im
                    im_ = np.asarray(_Im.open(fj_).convert("RGB")); Hh_, Ww_ = im_.shape[:2]
                    rgb_ = im_[np.clip(((jj + 0.5) / ny * Hh_).astype(int), 0, Hh_ - 1), np.clip(((ii + 0.5) / nx * Ww_).astype(int), 0, Ww_ - 1)]
                    if SIG_ON and Hh_ >= ny and Ww_ >= nx:      # the picture's brightness spread in each depth cell
                        bh_, bw_ = Hh_ // ny, Ww_ // nx
                        lum_ = im_[:ny * bh_, :nx * bw_].mean(2).reshape(ny, bh_, nx, bw_).std(axis=(1, 3))
                except Exception:
                    pass
            q_ = ((dist[m] < BETTER_NEAR_M).astype(np.uint8) + (~hole[m]).astype(np.uint8))
            _, cnr_ = gtree.query(np.floor(V[[0, 2], 3])[None, :])
            camh_ = float(V[1, 3] - (gmed[np.atleast_1d(cnr_)[0]] if under is None else under(V[0, 3], V[2, 3])))
            CAM_OFF[0] += 1
            if not (CAM_LOW_M <= camh_ <= CAM_HIGH_M):
                CAM_OFF[1] += 1
                q_ = None
            if PINES:
                PINES.placed(m, P, hgt, dist[m], rgb_, q_ is None)
        if CLOUD_ON and q_ is not None and ASK_WORDS & STUDY and not (k.get("loose") or "rdepth" in (k.get("left") or [])):      # (asked.py: a depth put back at the wrong moment, or a part of the walk nothing tied, is no witness)
            rr_ = np.where((dist0_ > 0.4) & (dist0_ <= reach) & (conf >= CAST_CONF), dist0_, 0.0).astype(np.float32)
            ASK_PICS.append((pic_no, float(k.get("t", 0)), V.copy(), np.linalg.inv(Pi), nx, ny, rr_))
            if EVEN_WORDS:
                import asked as ASK
                ASK_GROUND.append(None if akg_ is None else np.isin(akg_, ASK.GROUNDS).reshape(ny, nx))
            if "surface" in STUDY:             # (one_surface.py: beside each picture, in the same order)
                ASK_GOOD.append((m & ~hole).reshape(ny, nx))
            if CEIL_WORDS & STUDY:             # (square_looks.py: what the picture calls clear sky, and a tree)
                import square_looks as SQLK
                fy_ = os.path.join(d, k["name"].replace(".jpg", ".yk")); yb_ = np.fromfile(fy_, dtype=np.uint8) if os.path.exists(fy_) else np.zeros(0, np.uint8)
                ASK_PICS[-1] += (SQLK.names(yb_[4:4 + nx * ny].reshape(ny, nx), SKY_IDX, YK_TREE) if len(yb_) >= 4 + nx * ny and (int(yb_[0]) | (int(yb_[1]) << 8)) == nx else None,)
        if CLOUD_ON and q_ is not None and SKY_IDX is not None and ({"sky", "sky-apply", "far", "far-apply"} & STUDY):
            fy_ = os.path.join(d, k["name"].replace(".jpg", ".yk"))
            if os.path.exists(fy_):
                yb_ = np.fromfile(fy_, dtype=np.uint8)
                if len(yb_) >= 4 + nx * ny and (int(yb_[0]) | (int(yb_[1]) << 8)) == nx:
                    sk_ = (yb_[4:4 + nx * ny].reshape(ny, nx) == SKY_IDX)
                    er_ = sk_.copy()                 # the sky's own edge left out: the labels blur there
                    er_[1:, :] &= sk_[:-1, :]; er_[:-1, :] &= sk_[1:, :]; er_[:, 1:] &= sk_[:, :-1]; er_[:, :-1] &= sk_[:, 1:]
                    sj_, si_ = np.nonzero(er_)
                    if len(sj_):
                        pk_ = np.random.default_rng(pic_no).choice(len(sj_), min(len(sj_), 300 * WT_RAYS), replace=False)
                        su_, sv_ = 2 * (si_[pk_] + 0.5) / nx - 1, 1 - 2 * (sj_[pk_] + 0.5) / ny
                        sa_ = np.stack([su_, sv_, -np.ones_like(su_), np.ones_like(su_)], 1) @ Pi.T
                        sb_ = np.stack([su_, sv_, np.ones_like(su_), np.ones_like(su_)], 1) @ Pi.T
                        sw_ = (sb_[:, :3] / sb_[:, 3:4] - sa_[:, :3] / sa_[:, 3:4]) @ V[:3, :3].T
                        SKY_RAYS.append((pic_no, V[:3, 3].astype(np.float64), sw_ / np.linalg.norm(sw_, axis=1, keepdims=True)))
                    if {"far", "far-apply"} & STUDY:
                        ykv_ = yb_[4:4 + nx * ny]
                        for code_, set_ in ((1, YK_BUILT), (2, YK_TREE)) + (((4, YK_GROUND),) if {"wtrees", "wtrees-apply"} & STUDY else ()):
                            fm_ = np.isin(ykv_, list(set_)) & (~m if code_ != 4 else True)
                            fi_ = np.flatnonzero(fm_)
                            if not len(fi_):
                                continue
                            fi_ = np.random.default_rng(pic_no * 3 + code_).choice(fi_, min(len(fi_), 400 if (code_ == 2 and {"crown", "crown-apply", "wtrees", "wtrees-apply"} & STUDY) else 150 * (WT_RAYS if code_ == 4 else 1)), replace=False)
                            fj2_, fi2_ = np.divmod(fi_, nx)
                            fu_, fv_ = 2 * (fi2_ + 0.5) / nx - 1, 1 - 2 * (fj2_ + 0.5) / ny
                            fa_ = np.stack([fu_, fv_, -np.ones_like(fu_), np.ones_like(fu_)], 1) @ Pi.T
                            fb_ = np.stack([fu_, fv_, np.ones_like(fu_), np.ones_like(fu_)], 1) @ Pi.T
                            fw_ = (fb_[:, :3] / fb_[:, 3:4] - fa_[:, :3] / fa_[:, 3:4]) @ V[:3, :3].T
                            frgb_ = np.zeros((len(fi_), 3), np.uint8)
                            if colour:
                                try:
                                    from PIL import Image as _Im2
                                    im2_ = np.asarray(_Im2.open(os.path.join(d, k["name"])).convert("RGB")); H2_, W2_ = im2_.shape[:2]
                                    frgb_ = im2_[np.clip(((fj2_ + 0.5) / ny * H2_).astype(int), 0, H2_ - 1), np.clip(((fi2_ + 0.5) / nx * W2_).astype(int), 0, W2_ - 1)]
                                except Exception:
                                    pass
                            FAR_RAYS.append((pic_no, V[:3, 3].astype(np.float64), fw_ / np.linalg.norm(fw_, axis=1, keepdims=True), code_, frgb_))
        sig_ = np.zeros((len(P), SIG_N), np.uint8)
        if CLOUD_ON and q_ is not None and SIG_ON:
            import cloud_study as CS
            gg_ = np.zeros(nx * ny, np.int64)
            if akg_ is not None:
                # (low plants with the trees since 2026-12-01: a shrub is the labeller's low plants, and stands before a wall as a tree does)
                gg_[np.isin(akg_, (1, 3, 4, 5))] = 1; gg_[np.isin(akg_, (8, 9, 10))] = 2; gg_[np.isin(akg_, (2, TREE_KIND))] = 3; gg_[akg_ == POOL_K] = 5
            if SKY_IDX is not None:
                fy0_ = os.path.join(d, k["name"].replace(".jpg", ".yk"))
                if os.path.exists(fy0_):
                    y0_ = np.fromfile(fy0_, dtype=np.uint8)
                    if len(y0_) >= 4 + nx * ny and (int(y0_[0]) | (int(y0_[1]) << 8)) == nx:
                        gg_[y0_[4:4 + nx * ny] == SKY_IDX] = 4
            ja_, ia_ = np.divmod(np.arange(nx * ny), nx)
            ua_, va_ = 2 * (ia_ + 0.5) / nx - 1, 1 - 2 * (ja_ + 0.5) / ny
            ra_ = np.stack([ua_, va_, -np.ones_like(ua_), np.ones_like(ua_)], 1) @ Pi.T
            rb_ = np.stack([ua_, va_, np.ones_like(ua_), np.ones_like(ua_)], 1) @ Pi.T
            da_ = (rb_[:, :3] / rb_[:, 3:4] - ra_[:, :3] / ra_[:, 3:4]) @ V[:3, :3].T
            da_ /= np.linalg.norm(da_, axis=1, keepdims=True)
            Pg_ = V[:3, 3][None, :] + da_ * dist[:, None]
            rawg_ = np.where((dist0_ > 0.4) & (conf >= CAST_CONF), dist0_, 0.0)
            mv_ = MOVES.get(pic_no, (None, None))
            sig_ = CS.cell_signals(dist.reshape(ny, nx), m.reshape(ny, nx), gg_.reshape(ny, nx), P=Pg_.reshape(ny, nx, 3), cam=V[:3, 3],
                                   raw=rawg_.reshape(ny, nx), sm=None if sdist_ is None else sdist_.reshape(ny, nx), lum=lum_,
                                   turn=mv_[0], speed=mv_[1]).reshape(-1, SIG_N)[np.flatnonzero(m)]
        if CLOUD_ON and q_ is not None:
            CLOUD_CELLS.append((np.c_[P[:, 0], hgt, P[:, 2]].astype(np.float32), ak_all.astype(np.uint8), np.where(sb, 2, np.where(g, 1, 0)).astype(np.uint8), rgb_, q_,
                                gat_.astype(np.float32), np.repeat(V[:3, 3][None, :], len(P), 0).astype(np.float32), np.full(len(P), pic_no, np.uint32),
                                hole[m].astype(np.uint8), np.round(conf[m] * 255).astype(np.uint8), sig_))
            if hasattr(PINES, "looks_at"):        # (wall-looks: before one a cube is kept)
                PINES.looks_at(CLOUD_CELLS[-1], lab[m])
            if len(CLOUD_CELLS) >= 40:
                t_ = cloud_thin(CLOUD_CELLS, CLOUD_VOX_M); CLOUD_CELLS.clear(); CLOUD_CELLS.append(t_)
        if k["name"] in ylab:
            yi = ylab[k["name"]].ravel()[np.flatnonzero(m)]
            ys = (yi > 0) & (dist[m] <= YARD_MAX_M) & (hgt > -0.5) & (hgt <= STRUCT_TOP_M)
            if ys.any():
                YX.append(P[ys, 0]); YZ.append(P[ys, 2]); YI.append(yi[ys])
        if YK_NAMES:            # (every cell for the study word kinds; the ground's own for the finer kinds, always)
            fk_ = os.path.join(d, k["name"].replace(".jpg", ".yk"))
            if os.path.exists(fk_):
                kb_ = np.fromfile(fk_, dtype=np.uint8)
                if len(kb_) >= 4 + nx * ny and (int(kb_[0]) | (int(kb_[1]) << 8)) == nx:
                    kv_ = kb_[4:4 + nx * ny][np.flatnonzero(m)]
                    # (the ground's own cells for the finer kinds; the cells named tree or evergreen over 2 ft, for the evergreens)
                    ks_ = (dist[m] <= YARD_MAX_M) & ((hgt > -0.5) if "kinds" in STUDY else ((np.abs(hgt) <= 0.15) | ((hgt > 0.6) & np.isin(kv_, list(YK_TREE))) | ((hgt > 0.15) & np.isin(kv_, list(YK_PLANT))) | ((hgt > 0.3) & (hgt <= 2.6) & np.isin(kv_, list(YK_FENCE)))))
                    if ks_.any():
                        KX.append(P[ks_, 0].astype(np.float32)); KZ.append(P[ks_, 2].astype(np.float32)); KH.append(hgt[ks_].astype(np.float32)); KI.append(kv_[ks_])
        if sb.any():
            SX.append(P[sb, 0]); SZ.append(P[sb, 2]); SH.append(hgt[sb]); SK.append(ak_all[sb]); SP.append(np.full(int(sb.sum()), pic_no, np.int32))
            # A HOT TUB BY NAME (2026-12-01; the owner, of the map: "the hot tub is marked as deck. It should be solid or
            # build"): a hot tub is a low box with a flat lid, so by its shape it is "what lies flat off the ground", a
            # deck, and it stands inside the lidar's deck shape. The yard labeller knows it by name (.yk); its built
            # cells carry HOT_LABEL where the phone's own label would be, and their squares are made solid (main).
            sl_ = lab[m][sb].astype(np.int16)
            if YK_HOT:
                fh_ = os.path.join(d, k["name"].replace(".jpg", ".yk"))
                if os.path.exists(fh_):
                    hb_ = np.fromfile(fh_, dtype=np.uint8)
                    if len(hb_) >= 4 + nx * ny and (int(hb_[0]) | (int(hb_[1]) << 8)) == nx:
                        hp_ = np.isin(hb_[4:4 + nx * ny], list(YK_HOT))
                        HOT_SEEN[0] += 1; HOT_SEEN[1] += int(hp_.sum()); HOT_SEEN[2] += int(hp_[np.flatnonzero(m)].sum()); HOT_SEEN[3] += int(hp_[np.flatnonzero(m)][sb].sum())
                        sl_ = np.where(np.isin(hb_[4:4 + nx * ny][np.flatnonzero(m)][sb], list(YK_HOT)), HOT_LABEL, sl_).astype(np.int16)
            SR.append(dist[m][sb]); SL.append(sl_)
        if g.any():
            X.append(P[g, 0]); Z.append(P[g, 2]); Lb.append(lab[m][g] + 1); R.append(dist[m][g]); used += 1
            ak = ak_all[g]
            Ad.append(ak); Pn.append(np.full(int(g.sum()), pic_no, np.int32))
            cc = np.zeros(int(g.sum()), np.uint8)
            fj = os.path.join(d, k["name"])
            if colour and os.path.exists(fj):
                try:
                    im = np.asarray(Image.open(fj).convert("RGB"))
                    Hh, Ww = im.shape[:2]
                    px = np.clip(((ii[g] + 0.5) / nx * Ww).astype(int), 0, Ww - 1); py = np.clip(((jj[g] + 0.5) / ny * Hh).astype(int), 0, Hh - 1)
                    cc = colour_class(im[py, px])
                except Exception:
                    pass
            Cc.append(cc)
    if YX:
        YARD_CELLS.append((np.concatenate(YX), np.concatenate(YZ), np.concatenate(YI)))
    if KX:
        YKC_CELLS.append((np.concatenate(KX), np.concatenate(KZ), np.concatenate(KH), np.concatenate(KI)))
    if not X:
        return None
    built = tuple(np.concatenate(v) for v in (SX, SZ, SH, SK, SP, SR, SL)) if SX else None
    return np.concatenate(X), np.concatenate(Z), np.concatenate(Lb).astype(np.uint8), used, np.concatenate(Cc), np.concatenate(R), np.concatenate(Ad), np.concatenate(Pn), built


def yard_study(shapes_info, H, W, i0, j0, SQ):
    """THE YARD LABELS ON THE LIDAR'S SHAPES (a study, 2026-11-27): for each lidar shape, largest first, the share of
    the labelled cells on it and within 2 ft of it that each named thing holds; and away from every shape, the squares
    each structure-like thing holds. Names and counts only."""
    if not YARD_MAP:
        print("  THE YARD LABELS ON THE LIDAR'S SHAPES: none (the walks have no yard-labels.npz yet).")
        return
    import yard_labels as YL
    from scipy import ndimage
    names = [t[0] for t in YL.THINGS]; kinds = [t[2] for t in YL.THINGS]
    ye = np.concatenate([a[0] for a in YARD_MAP]); yn = np.concatenate([a[1] for a in YARD_MAP]); yi = np.concatenate([a[2] for a in YARD_MAP]).astype(int)
    ci_, cj_ = np.floor(ye / CELL).astype(int) - i0, np.floor(yn / CELL).astype(int) - j0
    ok_ = (ci_ >= 0) & (cj_ >= 0) & (ci_ < W) & (cj_ < H)
    nT = len(names) + 1
    cnt = np.zeros((H * W, nT), np.int32)
    np.add.at(cnt, (cj_[ok_] * W + ci_[ok_], yi[ok_]), 1)
    cnt = cnt.reshape(H, W, nT)
    on_any = np.zeros((H, W), bool)
    lines = []
    two = max(1, int(round(2 / (CELL * FT))))
    for q, (lk, fp, y0, x0, v) in enumerate(sorted(shapes_info, key=lambda t: -int(t[1].sum()))):
        m = np.zeros((H, W), bool); m[y0:y0 + fp.shape[0], x0:x0 + fp.shape[1]] = fp
        m2 = ndimage.binary_dilation(m, structure=np.ones((3, 3)), iterations=two)
        on_any |= m2
        c = cnt[m2].sum(0)[1:]
        if not c.sum():
            lines.append(f"shape {q + 1} ({'building' if lk == 1 else 'low structure'}, {int(m.sum() * SQ):,} sq ft, {v}): no labelled cells within 26 ft of a camera")
            continue
        tot = int(c.sum())
        top = np.argsort(-c)[:5]
        lines.append(f"shape {q + 1} ({'building' if lk == 1 else 'low structure'}, {int(m.sum() * SQ):,} sq ft, {v}): {tot:,} labelled cells, "
                     + ", ".join(f"{names[t]} {100 * c[t] / tot:.0f}%" for t in top if c[t]))
    print("  THE YARD LABELS ON THE LIDAR'S SHAPES (the shapes largest first; each, the named things' shares of the labelled cells on it and within 2 ft): " + "; ".join(lines) + ".")
    away = ~on_any
    tot_sq = cnt.sum(2)
    parts = []
    for t in range(len(names)):
        if kinds[t] not in ("solid", "open", "fence", "pool"):
            continue
        dom = away & (cnt[:, :, t + 1] >= MIN_PTS) & (2 * cnt[:, :, t + 1] >= tot_sq)
        if dom.any():
            parts.append(f"{names[t]} {int(dom.sum() * SQ):,} sq ft")
    print("     AWAY FROM EVERY LIDAR SHAPE, the squares each thing holds (half or more of the labelled cells there): " + (", ".join(parts) if parts else "none") + ".")


def load_walk(d):
    """One walk's ground on the map: (east, north, phone label + 1, voted kind or None, a line saying what it gave),
    or None when its corners gave no fit."""
    import re
    name = os.path.basename(os.path.normpath(d))
    try:
        fit = json.load(open(os.path.join(d, "fit.json")))
    except Exception:
        fit = None
    try:                                   # (docs/TWIN-TUNING.md 6.92 (4) 5: a walk its own video placed is a bench print, whatever else lies beside it)
        put_by = [*(fit or {}).values(), *json.load(open(os.path.join(d, "onref.json"))).values()]
    except Exception:
        put_by = [*(fit or {}).values()]
    if "video-placed" in put_by:
        raise SystemExit(f"{name}: placed by its own video, a bench print: REFUSED, no map is made with it")
    if not (fit and fit.get("ok") and fit.get("T")):
        print(f"  {name}: NOT put on the map ({(fit or {}).get('why') or 'no fit kept beside the walk'}).")
        return None
    T = fit["T"]
    recs, kind, flags = TR.read_walk(d)
    parts = []
    for n in sorted(x for x in os.listdir(d) if re.fullmatch(r"cloud-\d+\.bin", x)):
        m_ = os.path.getsize(os.path.join(d, n)) // 24
        lp = os.path.join(d, n.replace("cloud-", "labels-"))
        lb = np.fromfile(lp, dtype=np.uint8) if os.path.exists(lp) else np.zeros(0, np.uint8)
        parts.append(lb.reshape(-1, 4)[:, 0] if len(lb) == 4 * m_ else np.zeros(m_, np.uint8))
    lab = np.concatenate(parts) if parts else np.zeros(len(recs), np.uint8)
    if len(lab) != len(recs):
        lab = np.zeros(len(recs), np.uint8)
    cut = 0.0
    for f in ("view.json", "start.json"):
        try:
            cut = max(cut, float(json.load(open(os.path.join(d, f))).get("startCutS") or 0))
        except Exception:
            pass
    t_, x_, y_, z_, g_ = (recs[:, i].astype(np.float64) for i in (0, 2, 3, 4, 5))
    fin = np.isfinite(x_) & np.isfinite(y_) & np.isfinite(z_) & np.isfinite(g_) & (t_ >= cut) & ((flags & 3) == 0)
    under_ = __import__("own_ground").walk(d, name, recs, lab, fin, STUDY, STUDY_SAID) if UNDER_WORDS else None      # (ground-why, ground-under=: docs/TWIN-TUNING.md 6.108)
    if under_ is not None:
        g_ = under_[2]
    ok = fin & (np.abs(y_ - g_) <= GROUND_M)
    X, Z, L = x_[ok], z_[ok], lab[ok]
    K = kind[ok] if kind is not None else None
    C = np.zeros(len(X), np.uint8)
    A = np.zeros(len(X), np.uint8)       # the second labeller's kind (ground_labels.py; pictures' cells only)
    rf = os.path.join(d, "view-rgb.bin")
    if COLOUR and os.path.exists(rf):
        rgb = np.fromfile(rf, dtype=np.uint8)
        if len(rgb) >= 4 * len(recs):
            q = rgb[:4 * len(recs)].reshape(-1, 4)[ok]
            C = np.where(q[:, 3] > 0, colour_class(q[:, :3]), COLOUR_UNKNOWN).astype(np.uint8)
    note = f"{name}: {int(ok.sum()):,} kept ground points"
    Src = np.full(len(X), -1, np.int32)          # the picture a ground point came from; -1 the walk's kept points
    Rg = np.full(len(X), np.nan)                 # how far the camera was from it (kept points: not known here)
    # the walk's kept points on built things, off the ground: the phone's "building" label or the pictures' vote's "built"
    hk = y_ - g_
    # (2026-11-27, the owner: a wood line and trees called solid) where both speak, both must say built: the phone's
    # "building" is not taken where the vote says tree or plant, nor the vote's "built" where the phone says sky, tree,
    # terrain, a car or a person
    if kind is not None:
        vb, vsoft = kind == TR.KINDS.index("built"), np.isin(kind, [TR.KINDS.index("tree"), TR.KINDS.index("plant"), TR.KINDS.index("grass")])
    else:
        vb, vsoft = np.zeros(len(lab), bool), np.zeros(len(lab), bool)
    sk = fin & (hk > 0.3) & (hk <= STRUCT_TOP_M) & (((lab == 3) & ~vsoft) | (vb & ~np.isin(lab.astype(np.int16) - 1, NOT_BUILT)))
    BX, BZ, BH, BK, BP = [x_[sk]], [z_[sk]], [hk[sk]], [np.full(int(sk.sum()), 8, np.uint8)], [np.full(int(sk.sum()), -1, np.int32)]
    BR, BL = [np.full(int(sk.sum()), np.nan)], [lab[sk].astype(np.int16) - 1]
    # the pictures' own ground, where the walk kept their label grids
    if fin.sum() > 100:
        from scipy.spatial import cKDTree
        gij = np.floor(np.stack([x_[fin], z_[fin]], 1)).astype(np.int64)
        o = np.lexsort((gij[:, 1], gij[:, 0])); gs, gy = gij[o], g_[fin][o]
        brk = np.flatnonzero(np.r_[True, (np.diff(gs, axis=0) != 0).any(1)])
        gmed = np.array([np.median(gy[p:q]) for p, q in zip(brk, np.r_[brk[1:], len(gy)])])
        WALK_GROUND.clear()
        if CLOUD_ON and ({"far", "far-apply"} & STUDY):
            from scipy import ndimage as _nd
            sq_ = gs[brk]; x0_, z0_ = sq_.min(0); ext_ = sq_.max(0) - sq_.min(0) + 1
            Gm_ = np.full((int(ext_[1]), int(ext_[0])), np.nan); Gm_[sq_[:, 1] - z0_, sq_[:, 0] - x0_] = gmed
            _, ix_ = _nd.distance_transform_edt(np.isnan(Gm_), return_indices=True)
            WALK_GROUND.append((float(x0_), float(z0_), 1.0, Gm_[ix_[0], ix_[1]]) if under_ is None else under_[1])
        cast = cast_pictures(d, cut, cKDTree(gs[brk].astype(np.float64)), gmed, float(fit.get("castScale") or 1.0), REACH, SMOOTH, COLOUR, None if under_ is None else under_[0])
        if cast is not None:
            cx, cz, cl, used, ccol, crange, cade, cpic, cbuilt = cast
            if cbuilt is not None:
                BX.append(cbuilt[0]); BZ.append(cbuilt[1]); BH.append(cbuilt[2]); BK.append(cbuilt[3]); BP.append(cbuilt[4])
                BR.append(cbuilt[5]); BL.append(cbuilt[6])
            if "--nocast" not in sys.argv:
                X, Z, L, C, A = np.r_[X, cx], np.r_[Z, cz], np.r_[L, cl], np.r_[C, ccol], np.r_[A, cade]
                Src, Rg = np.r_[Src, cpic], np.r_[Rg, crange]
                if K is not None:
                    K = np.r_[K, np.zeros(len(cx), K.dtype)]
            note += f" and {len(cx):,} ground cells from {used} pictures' own depth and labels (within {REACH * FT:.0f} ft{', and the smoothed depth where the raw has none' if SMOOTH else ''})" + (" (counted, NOT used)" if "--nocast" in sys.argv else "")
        else:
            note += "; its pictures kept no label grids (a walk from before 2026-11-24)"
    s_, th = float(T.get("s") or 1.0), float(T["theta"])
    cth, sth = np.cos(th) * s_, np.sin(th) * s_
    E = cth * X - sth * (-Z) + T["tx"]
    N = sth * X + cth * (-Z) + T["ty"]
    UNDER_AT.append(None if under_ is None or not __import__("own_ground").leans(STUDY) else (under_[0], (cth, sth, T["tx"], T["ty"])))
    # THE SURFACES ARCORE FOUND (planes.json, bridge 10, 2026-11-27): each plane's outline with its height over the
    # walk's ground under it (the 1 m cells' median, as for the pictures' cells)
    planes = []; PLANE_Y.clear(); PLANE_LEAN.clear(); PLANE_OWN.append([])
    try:
        pj = json.load(open(os.path.join(d, "planes.json")))
    except Exception:
        pj = None
    if pj and fin.sum() > 100:
        for pl in pj.get("planes") or []:
            xyz = np.asarray(pl[3], np.float64).reshape(-1, 3) if len(pl) > 3 and len(pl[3]) >= 9 else None
            if xyz is None or not np.isfinite(xyz).all():
                continue
            _, nn = cKDTree(gs[brk].astype(np.float64)).query(np.floor(xyz[:, [0, 2]]))
            planes.append((int(pl[1]), xyz[:, 0], xyz[:, 2], xyz[:, 1] - (gmed[nn] if under_ is None else under_[0](xyz[:, 0], xyz[:, 2])))); PLANE_Y.append(float(np.median(xyz[:, 1]))); PLANE_OWN[-1].append(xyz[:, 1])
            PLANE_LEAN.append(100 * float(np.ptp(xyz[:, 1])) / max(0.1, float(np.ptp(xyz[:, [0, 2]], 0).max())))
    # THE GROUND UNDER THE FEET, AS ARCORE HELD IT AT EACH MOMENT (bridge 11, 2026-12-03; feet-NNNN.json beside the walk;
    # cloud_study.feet_said): the phone's measured height over the plane under it, and the depth against that plane on
    # the same line. A walk from before bridge 11 has none and says nothing.
    try:
        fr_ = []
        for fn_ in sorted(x for x in os.listdir(d) if re.fullmatch(r"feet-\d{4}\.json", x)):
            fr_ += (json.load(open(os.path.join(d, fn_))).get("feet") or [])
        if fr_:
            import cloud_study as CS
            fs_ = CS.feet_said(fr_)
            if fs_:
                STUDY_SAID.append(f"STUDY {fs_[:-1]} (walk {name[-13:]}).")
    except Exception:
        pass
    # THE GROUND NEAR THE FEET BY EVERY DEPTH PICTURE (bridge 13, 2026-12-04; near-NNNN.json beside the walk;
    # scan/lib/near.js; cloud_study.near_said): do looks 0.4 s apart err separately, and how good is a square with many?
    try:
        nl_ = []; NEAR_CELLS[0] = None; nmoved_ = False
        for fn_ in sorted(x for x in os.listdir(d) if re.fullmatch(r"near-\d{4}\.json", x)):
            nj_ = json.load(open(os.path.join(d, fn_)))
            nl_ += (nj_.get("looks") or []); nmoved_ = nmoved_ or bool(nj_.get("moved"))
        if nl_:
            import cloud_study as CS
            NEAR_CELLS[0] = CS.near_cells(nl_, moved=nmoved_)
            ns_ = CS.near_said(nl_, moved=nmoved_)
            if ns_:
                STUDY_SAID.append(f"STUDY {ns_[:-1]} (walk {name[-13:]}).")
    except Exception as e_:
        STUDY_SAID.append(f"STUDY the ground near the feet (bridge 13) could not be read: {type(e_).__name__}")
    # THE POINTS ARCORE ITSELF TRACKS (bridge 12, 2026-12-03; pts-NNNN.json beside the walk; scan/lib/mappoints.js): each
    # id's latest place. How many, how often seen, and those lying by the depth's ground against it. A walk from before
    # bridge 12 has none and says nothing. They are kept on the walk's entry for the ground to be made from (not yet).
    try:
        mp_ = []
        for fn_ in sorted(x for x in os.listdir(d) if re.fullmatch(r"pts-\d{4}\.json", x)):
            mp_ += (json.load(open(os.path.join(d, fn_))).get("points") or [])
        if mp_ and fin.sum() > 100:
            mp_ = np.asarray([r_[:6] for r_ in mp_ if len(r_) >= 6], np.float64)
            _, mnn_ = cKDTree(gs[brk].astype(np.float64)).query(np.floor(mp_[:, [1, 3]]))
            mh_ = mp_[:, 2] - (gmed[mnn_] if under_ is None else under_[0](mp_[:, 1], mp_[:, 3]))
            lowm_ = np.abs(mh_) <= 0.3
            STUDY_SAID.append(f"STUDY THE POINTS ARCORE ITSELF TRACKS, walk {name[-13:]}: {len(mp_):,} points kept ({int((mp_[:, 5] >= 2).sum()):,} seen twice or more, {int((mp_[:, 5] >= 5).sum()):,} five times or more); "
                              f"{int(lowm_.sum()):,} within 12 in of the depth's 1 m ground"
                              + (f", lying from it {np.median(mh_[lowm_]) * 39.37:+.1f} in in the middle, 10th-90th {np.percentile(mh_[lowm_], 10) * 39.37:+.1f} to {np.percentile(mh_[lowm_], 90) * 39.37:+.1f}" if lowm_.sum() >= 20 else "") + ".")
    except Exception:
        pass
    # ARCORE'S OWN GROUND PLANES AGAINST THE DEPTH'S GROUND (2026-12-03; the owner's reading: "arcore's camera position vs
    # ground plane is reliable in small areas, but not area to area... So that could be a periodic check on the ground
    # points to be sure the depth points hit the real ground. (Because our 'ground' is still a pretty thick layer of
    # depth points with varying heights)"). The planes facing up that lie within 20 in of the walk's depth ground: how
    # much ground they cover, how far each sits from the depth's ground under it, and how much that depth ground
    # wobbles under ONE flat plane (a plane is level by ARCore's own making, so the wobble is the depth's).
    try:
        gp_ = [(px_, pz_, ph_) for k_, px_, pz_, ph_ in planes if k_ == 0 and len(ph_) >= 3 and abs(float(np.median(ph_))) <= 0.5]
        if gp_:
            ar_ = np.array([0.5 * abs(float(np.dot(px_, np.roll(pz_, 1)) - np.dot(pz_, np.roll(px_, 1)))) for px_, pz_, ph_ in gp_])
            md_ = np.array([float(np.median(ph_)) for px_, pz_, ph_ in gp_])
            wb_ = np.array([float(np.percentile(ph_, 90) - np.percentile(ph_, 10)) for px_, pz_, ph_ in gp_])
            big_ = ar_ >= 1.5                                   # 16 sq ft or more: a plane big enough to say something
            STUDY_SAID.append(f"STUDY ARCORE'S GROUND PLANES AGAINST THE DEPTH'S GROUND, walk {name[-13:]}: {len(gp_)} planes facing up within 20 in of the depth's ground, {ar_.sum() * 10.764:,.0f} sq ft in all "
                              f"({int(big_.sum())} of 16 sq ft or more, {ar_[big_].sum() * 10.764:,.0f} sq ft; the largest {ar_.max() * 10.764:,.0f}); a plane's height over the depth's 1 m ground under it, plane by plane: "
                              f"in the middle {np.median(md_) * 39.37:+.1f} in, 10th-90th {np.percentile(md_, 10) * 39.37:+.1f} to {np.percentile(md_, 90) * 39.37:+.1f}; "
                              + (f"under one plane of 16 sq ft or more the depth's ground wobbles (10th-90th of its own heights round the plane's edge) {np.median(wb_[big_]) * 39.37:.1f} in in the middle, "
                                 f"{np.percentile(wb_[big_], 80) * 39.37:.1f} in on the worst fifth." if big_.any() else "no plane of 16 sq ft."))
    except Exception:
        pass
    bx, bz = np.concatenate(BX), np.concatenate(BZ)
    built = (cth * bx - sth * (-bz) + T["tx"], sth * bx + cth * (-bz) + T["ty"], np.concatenate(BH), np.concatenate(BK), np.concatenate(BP),
             np.concatenate(BR), np.concatenate(BL))
    note += f"; {len(bx):,} cells on built things off the ground"
    if pj is not None:
        note += f"; ARCore's surfaces: {sum(1 for p_ in planes if p_[0] == 2)} walls, {sum(1 for p_ in planes if p_[0] == 0)} facing up, {sum(1 for p_ in planes if p_[0] == 1)} facing down"
    planes = [(k_, cth * px - sth * (-pz) + T["tx"], sth * px + cth * (-pz) + T["ty"], ph) for k_, px, pz, ph in planes]
    # A WALK THAT IS NOT IN PLACE PUTS ITS WALLS IN THE WRONG PLACE (the owner, 2026-11-27: "the actual position of the
    # colors is pretty chaotic. For the most part they bulge out from the true building"; the S4 runs of that night had
    # the newest walk's corners agreeing only within 37 in, and two walks sitting 6 ft north of it): its built things
    # are left out when its corners agree no better than BUILT_FIT_M
    worst = float(fit.get("worstM") or 0)
    # (a walk placed through the reference is in place whatever its own corners say, as for its built things below:
    # until 2026-12-02 these two left it out, so a map's first walk on two corners had no things by name, no finer
    # ground and no evergreens: the new property's walk, S4 46990610052)
    in_place_ = worst <= BUILT_FIT_M or fit.get("by") in BY_OTHERS
    if in_place_:
        for yx_, yz_, yi_ in YARD_CELLS:
            YARD_MAP.append((cth * yx_ - sth * (-yz_) + T["tx"], sth * yx_ + cth * (-yz_) + T["ty"], yi_))
    if in_place_:
        for kx_, kz_, kh_, ki_ in YKC_CELLS:
            YKC_MAP.append((cth * kx_ - sth * (-kz_) + T["tx"], sth * kx_ + cth * (-kz_) + T["ty"], kh_, ki_))
    if PINES:
        PINES.on_map(d, in_place_, lambda kx_, kz_: (cth * kx_ - sth * (-kz_) + T["tx"], sth * kx_ + cth * (-kz_) + T["ty"]))
    YKC_CELLS.clear()
    YARD_CELLS.clear()
    if CLOUD_ON:
        import cloud_study as CS
        mw_ = re.search(r"\d{10,}", name)
        wname_ = mw_.group(0) if mw_ else name
        # each picture's own fitted ground (FIT_CELLS), on the map: (east, north, the plane's height in the walk's frame)
        # the walk's near looks on the map (bridge 13): (east, north, the squares' own heights, the stretch of the walk)
        looks_w_ = None
        if NEAR_CELLS[0] is not None:
            nc_ = NEAR_CELLS[0]
            looks_w_ = (cth * nc_["x"] - sth * (-nc_["z"]) + T["tx"], sth * nc_["x"] + cth * (-nc_["z"]) + T["ty"], nc_["y"], nc_["stretch"], nc_["loose"])
        fit_w_ = None
        if FIT_CELLS:
            fx_ = np.concatenate([a_[0] for a_ in FIT_CELLS]).astype(np.float64); fz_ = np.concatenate([a_[1] for a_ in FIT_CELLS]).astype(np.float64)
            fit_w_ = (cth * fx_ - sth * (-fz_) + T["tx"], sth * fx_ + cth * (-fz_) + T["ty"], np.concatenate([a_[2] for a_ in FIT_CELLS]).astype(np.float64))
            # THE PICTURES TIED TO EACH OTHER (cloud_study.level_pictures, docs/SCAN-PLAN.md 165): one height correction a
            # picture so that pictures looking at the same squares agree; kept beside the planes as they were
            try:
                fp_ = np.concatenate([np.full(len(a_[0]), a_[5], np.int64) for a_ in FIT_CELLS])
                # THE PHONE'S HEIGHT OVER ITS GROUND, STEADIED (2026-12-03, docs/SCAN-PLAN.md 166): two pictures seconds
                # apart put the same ground 6-8 in apart, each flat to half an inch in itself: a picture's depth is off
                # as a WHOLE (its scale), which lifts or drops its whole ground by that share of the camera's height. The
                # phone's real height over the ground changes over seconds, not from one picture to the next (the owner:
                # lower down a slope, higher up one, much higher looking at a roof), so each picture's measured height is
                # held to the middle of the pictures taken within about 3 s of it (three or more), and its ground moved
                # by the difference. No carrying height is assumed: only that it does not jump between pictures.
                pn_ = np.array([a_[5] for a_ in FIT_CELLS], np.int64); ch_ = np.array([a_[3] for a_ in FIT_CELLS])
                near_ = np.abs(pn_[:, None] - pn_[None, :]) <= 4
                sm_ = np.array([np.median(ch_[near_[k_]]) for k_ in range(len(pn_))])
                sh_ = np.where(near_.sum(1) >= 3, ch_ - sm_, 0.0)
                ys_ = fit_w_[2] + np.concatenate([np.full(len(a_[0]), sh_[k_]) for k_, a_ in enumerate(FIT_CELLS)])
                _y0, lv0_ = CS.level_pictures(fit_w_[0], fit_w_[1], ys_, fp_, CELL, min_shared=10)
                if lv0_:
                    STUDY_SAID.append(f"STUDY THE PHONE'S HEIGHT STEADIED, walk {wname_}: {int((near_.sum(1) >= 3).sum()):,} of {len(pn_):,} pictures have two more within about 3 s; their grounds moved {np.median(np.abs(sh_[near_.sum(1) >= 3])) * 39.37:.1f} in in the middle, "
                                      f"{np.percentile(np.abs(sh_[near_.sum(1) >= 3]), 90) * 39.37:.1f} in on the largest tenth; two pictures within about 5 s then differ over the squares both cover {lv0_['near'][0] * 39.37:.1f} in (rms, {lv0_['near'][1]} pairs), every pair {lv0_['before'] * 39.37:.1f} in.")
                yl_, lv_ = CS.level_pictures(fit_w_[0], fit_w_[1], fit_w_[2], fp_, CELL, min_shared=10)
                fit_w_ = fit_w_ + (yl_, ys_, _y0)
                fit_w_ = fit_w_ + (fp_,)          # [6] the picture each cell came from (about one a second): the stretches of a walk from before the near looks
                # HOW GOOD IS A SQUARE SEEN BY MANY PICTURES? (cloud_study.halves_by_count): the walk's own pictures in two
                # halves, as fitted and with the pictures tied to each other
                # (tied within each half BY ITSELF as well: tied all together, the two halves have been made to agree with
                # each other by the tying, and their closeness would be partly the tying's own doing)
                _u, pi_h = np.unique(fp_, return_inverse=True); par_ = pi_h.ravel() % 2
                yi_ = fit_w_[2].copy()
                for hp_ in (0, 1):
                    mh_ = par_ == hp_
                    if mh_.sum() > 100:
                        yi_[mh_] = CS.level_pictures(fit_w_[0][mh_], fit_w_[1][mh_], fit_w_[2][mh_], fp_[mh_], CELL, min_shared=10)[0]
                # A LOOK FROM NEAR COUNTS FOR MORE (2026-12-04, 172): each cell weighed by one over the square of how far it
                # lies from its camera's foot (never nearer than 3 ft counted), a square's height the weighted middle
                hd_w = np.concatenate([a_[10] for a_ in FIT_CELLS]).astype(np.float64); wt_h = 1.0 / np.maximum(hd_w, 0.9) ** 2
                for nm_h, yy_h, ww_h in (("as fitted", fit_w_[2], None), ("AS FITTED, A LOOK FROM NEAR COUNTING FOR MORE (one over its distance squared)", fit_w_[2], wt_h),
                                         ("the pictures tied to each other", yl_, None), ("EACH HALF'S PICTURES TIED AMONG THEMSELVES ONLY", yi_, None)):
                    hb_ = CS.halves_by_count(fit_w_[0], fit_w_[1], yy_h, fp_, CELL, w=ww_h)
                    if hb_:
                        STUDY_SAID.append(f"STUDY A SQUARE SEEN BY MANY PICTURES, walk {wname_}, {nm_h}: the walk's pictures in two halves (every other one), a square's height in each the middle of its pictures there; the two halves apart, by how many pictures each half had of the square: "
                                          + "; ".join(f"{k_} or more ({n_:,} squares) {a_ * 39.37:.1f} in in the middle, 80% within {b_ * 39.37:.1f}" for k_, n_, a_, b_ in hb_) + ".")
                # WHICH WAY THE PLANES TILT (docs/SCAN-PLAN.md 167): a lawn's real slope has no reason to follow where the
                # camera happens to look, so the planes' slopes along the line of sight and across it should spread
                # alike. A depth that is off by more the farther it reaches tilts every plane along the line of sight.
                if len(PT_CHECK) >= 10:
                    pc_ = np.array(PT_CHECK); pr_ = lambda v_: f"{100 * np.percentile(v_, 10):+.1f} to {100 * np.percentile(v_, 90):+.1f}%"  # noqa: E731
                    STUDY_SAID.append(f"STUDY EACH PICTURE'S FITTED GROUND AGAINST THE POINTS ARCORE TRACKS, walk {wname_}: {len(pc_):,} pictures with 8 or more such points (seen twice or more) over their patch, {np.median(pc_[:, 0]):.0f} in the middle (the patch reaches {np.median(pc_[:, 7]) * 3.281:.1f} ft from its middle); "
                                      f"the points lie off the depth's plane {np.median(pc_[:, 6]) * 39.37:.1f} in in the middle picture; a plane through the points alone, less the depth's, at the patch's middle: {np.median(pc_[:, 1]) * 39.37:+.1f} in in the middle, 10th-90th {np.percentile(pc_[:, 1], 10) * 39.37:+.1f} to {np.percentile(pc_[:, 1], 90) * 39.37:+.1f}; "
                                      f"SLOPES ON THE SAME PICTURES, 10th-90th: the depth's plane along the line of sight {pr_(pc_[:, 4])}, across {pr_(pc_[:, 5])}; the points' plane along {pr_(pc_[:, 2])}, across {pr_(pc_[:, 3])}; "
                                      f"the two planes' slopes apart (points less depth), along: in the middle {100 * np.median(pc_[:, 2] - pc_[:, 4]):+.1f}%, 10th-90th {pr_(pc_[:, 2] - pc_[:, 4])}; across {pr_(pc_[:, 3] - pc_[:, 5])}.")
                # THE PHONE'S MEASURED HEIGHT, MINUTE BY MINUTE (2026-12-03; the owner carried it at 3 ft 11 in by the tape on
                # the second lot's second walk, raised it to about 4.5 ft in the last three minutes and to 5-5.5 ft at roof
                # corners): each minute's middle of the pictures' own heights over their fitted ground, and how many pictures.
                tm_ = np.array([a_[9] for a_ in FIT_CELLS]); mn_ = np.floor((tm_ - tm_.min()) / 60.0).astype(int)
                STUDY_SAID.append(f"STUDY THE PHONE OVER ITS OWN FITTED GROUND, MINUTE BY MINUTE, walk {wname_} (ft, pictures): "
                                  + ", ".join(f"{k_ + 1}: {np.median(ch_[mn_ == k_]) * 3.281:.1f} ({int((mn_ == k_).sum())})" for k_ in range(int(mn_.max()) + 1) if (mn_ == k_).sum() >= 3)
                                  + f"; over 4.3 ft in {int((ch_ > 1.31).sum())} pictures, over 4.9 ft in {int((ch_ > 1.49).sum())}.")
                al_ = np.array([a_[6] for a_ in FIT_CELLS]); ac_ = np.array([a_[7] for a_ in FIT_CELLS]); vd_ = np.array([a_[8] for a_ in FIT_CELLS])
                STUDY_SAID.append(f"STUDY WHICH WAY THE FITTED PLANES TILT, walk {wname_}: {len(al_):,} pictures, their patch {np.median(vd_) * 3.281:.1f} ft from the camera's foot in the middle; the plane's rise over run ALONG the line from the foot to the patch: "
                                  f"in the middle {100 * np.median(al_):+.1f}%, 10th-90th {100 * np.percentile(al_, 10):+.1f} to {100 * np.percentile(al_, 90):+.1f}%; ACROSS it: in the middle {100 * np.median(ac_):+.1f}%, 10th-90th {100 * np.percentile(ac_, 10):+.1f} to {100 * np.percentile(ac_, 90):+.1f}%.")
                if lv_:
                    STUDY_SAID.append(f"STUDY THE PICTURES TIED TO EACH OTHER, walk {wname_}: {lv_['pictures']:,} pictures in {lv_['pairs']:,} pairs sharing 10 squares or more; two pictures' planes over the squares both cover differ "
                                      f"{lv_['before'] * 39.37:.1f} in (rms) as fitted, {lv_['after'] * 39.37:.1f} in once each picture has its one correction; the corrections {lv_['moved'] * 39.37:.1f} in in the middle, {lv_['moved90'] * 39.37:.1f} in on the largest tenth. BY HOW FAR APART THE TWO PICTURES WERE TAKEN, as fitted: "
                                      + "; ".join(f"{nm_} {lv_[k_][0] * 39.37:.1f} in ({lv_[k_][1]} pairs)" if lv_[k_][1] else f"{nm_} no pairs" for k_, nm_ in (("near", "within about 5 s"), ("mid", "5-30 s"), ("far", "half a minute or more"))) + ".")
            except Exception as e_:
                STUDY_SAID.append(f"STUDY THE PICTURES TIED TO EACH OTHER, walk {wname_}: not done ({type(e_).__name__}: {str(e_)[:80]}).")
            ch_ = np.array([a_[3] for a_ in FIT_CELLS]); sp_ = np.array([a_[4] for a_ in FIT_CELLS])
            sqn_ = np.array([len(np.unique(np.floor(a_[0].astype(np.float64) / CELL).astype(np.int64) * 100003 + np.floor(a_[1].astype(np.float64) / CELL).astype(np.int64))) for a_ in FIT_CELLS])
            STUDY_SAID.append(f"STUDY A SMALL PLANE FITTED TO EACH PICTURE'S OWN GROUND NEAR THE FEET, walk {wname_}: [patch within {FIT_R_M * 3.281:.1f} ft of the foot, sure {FIT_CONF:.2f}, ramp off {100 * FIT_RAMP:.1f}%] {len(FIT_CELLS):,} pictures with one ({len(fx_):,} cells; a picture's patch {np.median(sqn_):.0f} squares in the middle, {np.percentile(sqn_, 90):.0f} on the largest tenth; ground cells the phone calls road, sidewalk or terrain, raw depth, within {FIT_R_M * 3.281:.0f} ft); "
                              f"the cells about their plane {np.median(sp_) * 39.37:.1f} in in the middle picture, {np.percentile(sp_, 90) * 39.37:.1f} in on the worst tenth; THE PHONE OVER ITS OWN GROUND, measured: in the middle {np.median(ch_) * 3.281:.1f} ft, "
                              f"5th-95th {np.percentile(ch_, 5) * 3.281:.1f} to {np.percentile(ch_, 95) * 3.281:.1f} ft, between 4 and 6 ft in {100 * ((ch_ >= 1.219) & (ch_ <= 1.829)).mean():.0f}% of the pictures.")
        # THE NEAR LOOKS BESIDE THE PICTURES' FITTED GROUND, THE SAME WALK ON THE SAME SQUARES (2026-12-06, docs/SCAN-PLAN.md
        # 181): two ways of reading one walk's ground. How many squares each gives, how many separate stretches stand
        # behind a look's square, and how far the two lie apart once set on one another by the middle of their difference.
        try:
            if looks_w_ is not None:
                def _sq(e_, n_, y_):
                    k_ = np.floor(n_ / CELL).astype(np.int64) * 200003 + np.floor(e_ / CELL).astype(np.int64)
                    o_ = np.argsort(k_, kind="stable"); k_, y_ = k_[o_], np.asarray(y_, np.float64)[o_]
                    u_, st_ = np.unique(k_, return_index=True)
                    return u_, np.array([np.median(a_) for a_ in np.split(y_, st_[1:])])
                ul_, hl_ = _sq(looks_w_[0], looks_w_[1], looks_w_[2])
                kk_ = (np.floor(looks_w_[1] / CELL).astype(np.int64) * 200003 + np.floor(looks_w_[0] / CELL).astype(np.int64))
                pairs_ = np.unique(np.c_[kk_, looks_w_[3]], axis=0)
                _u, ns_ = np.unique(pairs_[:, 0], return_counts=True)
                said_ = (f"STUDY THE NEAR LOOKS ON THE MAP, walk {wname_}: {len(ul_):,} square feet with a height; the separate 10 s stretches of the walk behind a square: one {int((ns_ == 1).sum()):,}, "
                         f"two {int((ns_ == 2).sum()):,}, three or more {int((ns_ >= 3).sum()):,}")
                if fit_w_ is not None:
                    uf_, hf_ = _sq(fit_w_[0], fit_w_[1], fit_w_[2])
                    cm_, il_, if_ = np.intersect1d(ul_, uf_, return_indices=True)
                    said_ += f"; the pictures' fitted ground gives {len(uf_):,}"
                    if len(cm_) >= 50:
                        d_ = hl_[il_] - hf_[if_]; o_ = float(np.median(d_)); r_ = np.abs(d_ - o_)
                        said_ += (f"; on the {len(cm_):,} both have, the looks lie {o_ * 39.37:+.1f} in from the fitted ground in the middle, and about that {np.median(r_) * 39.37:.1f} in in the middle, "
                                  f"80% within {np.percentile(r_, 80) * 39.37:.1f}")
                STUDY_SAID.append(said_ + ".")
        except Exception as e_:
            STUDY_SAID.append(f"STUDY the near looks on the map could not be said ({type(e_).__name__})")
        FIT_CELLS.clear()
        wc_ = np.concatenate(WALL_CELLS) if WALL_CELLS else np.zeros((0, 8), np.float32); WALL_CELLS.clear()
        if worst > BUILT_FIT_M and fit.get("by") not in BY_OTHERS:
            wc_ = wc_[:0]                  # a walk whose built things are left out is left out here too
        t_ = cloud_thin(CLOUD_CELLS, CLOUD_VOX_M); CLOUD_CELLS.clear()
        if PINES:
            PINES.thinned(t_, CLOUD_VOX_M)
        if "ground-why" in UNDER_WORDS and t_ is not None:
            __import__("own_ground").keep(name, (cth, sth, T["tx"], T["ty"]), np.c_[t_[0][:, 0], t_[0][:, 1].astype(np.float64) + t_[5], t_[0][:, 2]], NEAR_CELLS[0], fit_w_)
        left_ = worst > BUILT_FIT_M and fit.get("by") not in BY_OTHERS
        # THE PICTURES SET ONTO THEIR WALK'S AGREED WALL (study reg; cloud_study.register_pictures)
        if t_ is not None and ({"reg", "reg-apply"} & STUDY):
            sx_, sz_, rs_ = CS.register_pictures(t_[0][:, 0].astype(np.float64), t_[0][:, 2].astype(np.float64), t_[0][:, 1], t_[1], t_[7])
            if rs_ is not None:
                STUDY_SAID.append(f"STUDY THE PICTURES SET ONTO THEIR WALL, walk {wname_}: {rs_['pictures']} pictures on {rs_['tiles']} held-out 4 ft tiles; "
                                  f"a wall's thickness (10th-90th) {rs_['before'] * 39.37:.1f} in before, {rs_['after'] * 39.37:.1f} in after; the pictures' middles apart "
                                  f"{rs_['apartBefore'] * 39.37:.1f} in before, {rs_['apartAfter'] * 39.37:.1f} in after; each picture moved {rs_['moved50'] * 39.37:.1f} in (half), {rs_['moved90'] * 39.37:.1f} in (90%)"
                                  + ("; APPLIED" if "reg-apply" in STUDY else "") + ".")
                if "reg-apply" in STUDY:
                    pk_ = t_[7].astype(np.int64)
                    xyz_ = t_[0].copy(); xyz_[:, 0] -= sx_[pk_].astype(np.float32); xyz_[:, 2] -= sz_[pk_].astype(np.float32)
                    cm_ = t_[6].copy(); cm_[:, 0] -= sx_[pk_].astype(np.float32); cm_[:, 2] -= sz_[pk_].astype(np.float32)
                    t_ = (xyz_,) + t_[1:6] + (cm_,) + t_[7:]
                    if len(wc_):
                        wp_ = np.clip(wc_[:, 6].astype(np.int64), 0, len(sx_) - 1)
                        wc_ = wc_.copy(); wc_[:, 0] -= sx_[wp_]; wc_[:, 1] -= sz_[wp_]; wc_[:, 4] -= sx_[wp_]; wc_[:, 5] -= sz_[wp_]
                    ASK_PICS[:] = [(a_[0], a_[1], _slid(a_[2], -sx_[min(a_[0], len(sx_) - 1)], 0.0, -sz_[min(a_[0], len(sz_) - 1)])) + a_[3:] for a_ in ASK_PICS]
                    SKY_RAYS[:] = [(p_, c_ - np.array([sx_[min(p_, len(sx_) - 1)], 0.0, sz_[min(p_, len(sz_) - 1)]]), d_) for p_, c_, d_ in SKY_RAYS]
                    FAR_RAYS[:] = [(p_, c_ - np.array([sx_[min(p_, len(sx_) - 1)], 0.0, sz_[min(p_, len(sz_) - 1)]]), d_, k_, r_) for p_, c_, d_, k_, r_ in FAR_RAYS]
        # THE PICTURES SET ONTO THEIR WALK'S AGREED GROUND (study hreg; cloud_study.register_heights)
        if t_ is not None and ({"hreg", "hreg-apply"} & STUDY):
            ho_, hs2_ = CS.register_heights(t_[0][:, 0].astype(np.float64), t_[0][:, 2].astype(np.float64), t_[0][:, 1], t_[1], t_[7])
            if hs2_ is not None:
                STUDY_SAID.append(f"STUDY THE PICTURES SET ONTO THEIR GROUND, walk {wname_}: {hs2_['pictures']} pictures on {hs2_['squares']} held-out 2 ft squares; "
                                  f"the ground's thickness (10th-90th) {hs2_['before'] * 39.37:.1f} in before, {hs2_['after'] * 39.37:.1f} in after; the pictures' middles apart "
                                  f"{hs2_['apartBefore'] * 39.37:.1f} in before, {hs2_['apartAfter'] * 39.37:.1f} in after; each picture moved {hs2_['moved50'] * 39.37:.1f} in (half), {hs2_['moved90'] * 39.37:.1f} in (90%)"
                                  + ("; APPLIED" if "hreg-apply" in STUDY else "") + ".")
                if "hreg-apply" in STUDY:
                    pk_ = t_[7].astype(np.int64)
                    xyz_ = t_[0].copy(); xyz_[:, 1] -= ho_[pk_].astype(np.float32)
                    cm_ = t_[6].copy(); cm_[:, 1] -= ho_[pk_].astype(np.float32)
                    t_ = (xyz_,) + t_[1:6] + (cm_,) + t_[7:]
                    if len(wc_):
                        wc_ = wc_.copy(); wc_[:, 7] -= ho_[np.clip(wc_[:, 6].astype(np.int64), 0, len(ho_) - 1)]
                    up_ = lambda p_: np.array([0.0, ho_[min(p_, len(ho_) - 1)], 0.0])  # noqa: E731
                    ASK_PICS[:] = [(a_[0], a_[1], _slid(a_[2], 0.0, -ho_[min(a_[0], len(ho_) - 1)], 0.0)) + a_[3:] for a_ in ASK_PICS]
                    SKY_RAYS[:] = [(p_, c_ - up_(p_), d_) for p_, c_, d_ in SKY_RAYS]
                    FAR_RAYS[:] = [(p_, c_ - up_(p_), d_, k_, r_) for p_, c_, d_, k_, r_ in FAR_RAYS]
        pe_ = lambda x__, z__: (cth * x__ - sth * (-z__) + T["tx"], sth * x__ + cth * (-z__) + T["ty"])  # noqa: E731
        we_, wn_ = pe_(wc_[:, 0].astype(np.float64), wc_[:, 1].astype(np.float64)); ce_, cn_ = pe_(wc_[:, 4].astype(np.float64), wc_[:, 5].astype(np.float64))
        WALL_MAP.append((we_, wn_, wc_[:, 2].astype(np.float64), wc_[:, 3] > 0.5, ce_, cn_, wc_[:, 6].astype(np.int64), wc_[:, 7].astype(np.float64)))
        # WHAT THE WALK'S SKY RAYS PASS THROUGH (study sky; cloud_study.sky_counts)
        if t_ is not None and SKY_RAYS and ({"sky", "sky-apply"} & STUDY):
            P_ = np.c_[t_[0][:, 0], t_[0][:, 1] + t_[5], t_[0][:, 2]].astype(np.float64)
            vx_ = 0.3048
            lo_ = np.percentile(P_, 0.5, axis=0) - [2.0, 2.0, 2.0]; hi_ = np.percentile(P_, 99.5, axis=0) + [2.0, 12.0, 2.0]
            sh_ = np.ceil((hi_ - lo_) / vx_).astype(np.int64) + 1
            while np.prod(sh_) > 60_000_000:
                vx_ *= 1.5; sh_ = np.ceil((hi_ - lo_) / vx_).astype(np.int64) + 1
            sg_ = CS.sky_counts([(c_, d_) for _, c_, d_ in SKY_RAYS], lo_, sh_, vx_)
            bi_ = np.floor((P_ - lo_) / vx_).astype(np.int64)
            in_ = np.all((bi_ >= 0) & (bi_ < sh_), 1)
            ns_ = np.zeros(len(P_), np.int32); ns_[in_] = sg_[tuple(bi_[in_].T)]
            hit_ = ns_ >= SKY_MIN
            if SIG_ON:
                t_[10][:, 13] = np.clip(ns_, 0, 255)             # skyx: the walk's sky lines through each cell's block
            grp_ = np.where(t_[2] == 1, 0, np.where(t_[2] >= 2, 1, np.where(t_[1] == 6, 2, 3)))
            hh_ = t_[0][:, 1]
            STUDY_SAID.append(f"STUDY THE SKY SEEN THROUGH, walk {wname_}: {sum(len(d_) for _, _, d_ in SKY_RAYS):,} sky rays from {len(SKY_RAYS)} pictures; cells in a block {SKY_MIN} or more crossed: "
                              + ", ".join(f"{gn_} {int((hit_ & (grp_ == gi_)).sum()):,} of {int((grp_ == gi_).sum()):,} (best depth {int((hit_ & (grp_ == gi_) & (t_[4] >= 2)).sum()):,}; over 13 ft {int((hit_ & (grp_ == gi_) & (hh_ > 4)).sum()):,})"
                                          for gi_, gn_ in enumerate(["ground", "built", "tree", "the rest"]))
                              + ("; LEFT OUT (not the best depth)" if "sky-apply" in STUDY else "") + ".")
            if "sky-apply" in STUDY:
                t_ = tuple(a_[~(hit_ & (t_[4] < 2))] for a_ in t_)
                if PINES:
                    PINES.left("the sky is seen through it", t_)
        if t_ is not None and OCC_ON:
            P_ = np.c_[t_[0][:, 0], t_[0][:, 1] + t_[5], t_[0][:, 2]].astype(np.float64)
            oc_ = occluded(P_, t_[6].astype(np.float64), t_[4], t_[2])
            OCC_SAID.append((wname_, int((t_[4] < 2).sum()), [int((oc_ & (t_[4] == j)).sum()) for j in (0, 1)],
                             [int((oc_ & (t_[2] == j)).sum()) for j in (0, 1, 2)]))
            t_ = tuple(a_[~oc_] for a_ in t_)
            if PINES:
                PINES.left("seen through a wall", t_)
        if t_ is not None:
            un_ = (t_[0][:, 1] < -UNDER_M) & ~((t_[1] == POOL_K) & (t_[0][:, 1] > POOL_LOW_M))
            CAM_SAID.append((CAM_OFF[0], CAM_OFF[1], int(un_.sum())))
            t_ = tuple(a_[~un_] for a_ in t_)
            if PINES:
                PINES.left("under the ground", t_)
        if t_ is not None and "tree-near" in STUDY and "tree-all" not in STUDY:     # A TREE'S DEPTH ONLY NEAR (docs/SCAN-PLAN.md 142): past TREE_NEAR_M a
            rg_ = np.linalg.norm(np.c_[t_[0][:, 0], t_[0][:, 1] + t_[5], t_[0][:, 2]] - t_[6], axis=1)   # tree's depth is
            fr_ = (t_[1] == 6) & (t_[2] == 0) & (rg_ > TREE_NEAR_M) & (t_[4] < 2)                         # mostly wrong
            # A PINE'S DEPTH IS NOT A BARE CROWN'S (study word tree-green, 2026-12-09, docs/SCAN-PLAN.md 190; the owner:
            # "the new lot has lots of pines that are as visible as they'll ever be... something is definitely
            # missing"): the 13 ft rule was measured on bare trees. A tree cell GREEN in its picture keeps its depth at
            # any distance. A TRIAL for the owner's eye: no witness here could tell its depth right from wrong (190).
            if "tree-green" in STUDY and fr_.any():
                c3_ = t_[3][:, :3].astype(np.float64)
                gr_ = (2 * c3_[:, 1] - c3_[:, 0] - c3_[:, 2]) / (c3_.sum(1) + 1.0) >= TREE_GREEN_MIN
                GREEN_SAID.append((int(fr_.sum()), int((fr_ & gr_).sum())))
                fr_ &= ~gr_
            # ... UNLESS SEVERAL PICTURES AGREE (study tree-agree=N; docs/SCAN-PLAN.md 153): seen from above, the far tree
            # cells that 4-9 pictures put in one 2 ft block (1.6 ft high) are canopy as often as the near ones and more
            # (64% on NAIP's canopy, 92% within 7 ft; one picture alone 46%, 75%). The walk's own depth, no lidar.
            if TREE_AGREE and fr_.any():
                ix_ = np.flatnonzero(fr_)
                b3_ = np.floor(np.c_[t_[0][ix_, 0] / 0.6096, t_[0][ix_, 2] / 0.6096, t_[0][ix_, 1] / 0.5]).astype(np.int64) + (1 << 19)
                _, inv_ = np.unique((b3_[:, 0] << 40) | (b3_[:, 1] << 20) | b3_[:, 2], return_inverse=True)
                pk_ = np.unique(inv_.astype(np.int64) * 10_000_000 + (t_[7][ix_].astype(np.int64) % 10_000_000))
                np_ = np.bincount(pk_ // 10_000_000, minlength=int(inv_.max()) + 1)[inv_]
                AGREE_SAID.append((len(ix_), int((np_ >= TREE_AGREE).sum())))
                fr_[ix_[np_ >= TREE_AGREE]] = False
            TREE_SAID.append((int((t_[1] == 6).sum()), int(fr_.sum())))
            t_ = tuple(a_[~fr_] for a_ in t_)
            if PINES:
                PINES.left("a tree past 13 ft that four photos do not agree on", t_)
        if "sky-label" in STUDY and SKY_LABEL[1]:
            SKYL_SAID.append((SKY_LABEL[0], SKY_LABEL[1]))
        # SEEN THROUGH BY THE WALK'S OWN RAW DEPTH (cloud_study.seen_through; docs/SCAN-PLAN.md 145): kept with each cell
        if t_ is not None and ({"signals", "thru", "trust-thru"} & STUDY) and len(t_) > 10 and len(t_[0]):
            Pt_ = np.c_[t_[0][:, 0], t_[0][:, 1] + t_[5], t_[0][:, 2]].astype(np.float64)
            t_[10][:, 14] = CS.seen_through(Pt_, t_[6].astype(np.float64), t_[7].astype(np.int64), (t_[8] == 0) & (t_[4] >= 1))
        # A NEARER BUILT THING'S DEPTH ON A TREE LABEL (study rim, rim-apply; docs/SCAN-PLAN.md 144; the owner: "tree was
        # visible behind the covered deck... the trees about 30 feet further away got closer depth points attached"): a
        # tree cell in the rim of its label (RIM_CELLS from another label) whose depth is within 15% of a built cell's
        # beside it. Whatever its depth's quality: the deck's roof is near, so the phone's best depth says it too.
        if t_ is not None and ({"rim", "rim-apply"} & STUDY) and len(t_) > 10:
            sg_ = t_[10]
            rm_ = (t_[1] == 6) & (t_[2] == 0) & (sg_[:, 3] <= 30) & (sg_[:, 4] == 2) & (sg_[:, 2] <= RIM_CELLS)
            # AND THE OTHER WAY ROUND (2026-12-01, the owner: built points where "there's no building. There are low
            # plants three 8-10 foot shrubs"): a built cell in its label's rim whose depth is a plant's beside it -- a
            # shrub's or a tree's depth spread onto the wall seen round it. 144 measured it and left it: a built thing
            # there 65% against 82% at 13-26 ft, a tree 39% against 14%.
            rb_ = np.isin(t_[1], (8, 9, 10)) & (sg_[:, 3] <= 30) & (sg_[:, 4] == 3) & (sg_[:, 2] <= RIM_CELLS)
            RIM_SAID.append((int(((t_[1] == 6) & (t_[2] == 0)).sum()), int(rm_.sum()), int(np.isin(t_[1], (8, 9, 10)).sum()), int(rb_.sum())))
            if "rim-apply" in STUDY:        # (the built way round only with rim-built: 140,852 of 1,384,837 built cells, too many on a guess)
                t_ = tuple(a_[~(rm_ | (rb_ & ("rim-built" in STUDY)))] for a_ in t_)
                if PINES:
                    PINES.left("the rim of its name, at a building's distance", t_)
        if t_ is not None and ({"far", "far-apply"} & STUDY) and LIDAR_GRID is not None and WALK_GROUND and (FAR_RAYS or SKY_RAYS):
            tomap_ = lambda x__, z__: (cth * x__ + sth * z__ + T["tx"], sth * x__ - cth * z__ + T["ty"])  # noqa: E731
            rays_ = [(c_, d_, np.full(len(d_), k_, np.uint8), r_) for _, c_, d_, k_, r_ in FAR_RAYS] + [(c_, d_, np.zeros(len(d_), np.uint8), np.zeros((len(d_), 3), np.uint8)) for _, c_, d_ in SKY_RAYS]
            C_ = np.concatenate([np.repeat(c_[None, :], len(d_), 0) for c_, d_, _, _ in rays_]); D_ = np.concatenate([d_ for _, d_, _, _ in rays_])
            K_ = np.concatenate([k_ for _, _, k_, _ in rays_]); RGB_ = np.concatenate([r_ for _, _, _, r_ in rays_])
            PIC_ = np.concatenate([np.full(len(d_), p_, np.uint32) for p_, _, d_, _, _ in FAR_RAYS] + [np.full(len(d_), p_, np.uint32) for p_, _, d_ in SKY_RAYS])
            # the lidar's shapes this walk's own depth calls plants take no line (cloud_study.shapes_by_walk; SCAN-PLAN 146)
            LG_ = LIDAR_GRID
            if "lidar-asis" not in STUDY:
                em_, nm2_ = tomap_(t_[0][:, 0].astype(np.float64), t_[0][:, 2].astype(np.float64))
                LG_, ss_ = CS.shapes_by_walk(LIDAR_GRID, em_, nm2_, t_[1], t_[4], t_[0][:, 1])
                SHAPE_SAID.append((ss_["squares"], ss_["plants"], ss_["sqft"], ss_["seen"], ss_["low"]))
            mr_ = CS.march(C_, D_, K_, WALK_GROUND[0], tomap_, LG_)
            if "roof-sky" in STUDY:     # A ROOF'S TOP FROM THE WALK'S OWN SKY, against the lidar's (a study's measure; SCAN-PLAN 157)
                ks_ = K_ == 0
                rl_, rp_ = CS.sky_blocks(C_[ks_], D_[ks_], PIC_[ks_].astype(np.int64), WALK_GROUND[0], tomap_, LIDAR_GRID)
                ROOF_SKY.append((wname_, np.minimum(rl_, 65535).astype(np.uint16), np.minimum(rp_, 65535).astype(np.uint16)))
            if "shapes" in STUDY:       # what the walk has on each lidar shape, and the building lines put there (a study's table)
                bk_ = (mr_["what"] == 1) & (K_[mr_["hit"]] == 1)
                pe_, pn_ = tomap_(mr_["pos"][bk_, 0].astype(np.float64), mr_["pos"][bk_, 2].astype(np.float64))
                e0_, n0_ = tomap_(t_[0][:, 0].astype(np.float64), t_[0][:, 2].astype(np.float64))
                STUDY_SAID.append(f"STUDY THE LIDAR'S SHAPES BY THE WALK'S OWN CELLS, walk {wname_}: " + "; ".join(CS.shapes_table(LIDAR_GRID, e0_, n0_, t_[1], t_[4], t_[0][:, 1], t_[2], pe_, pn_)) + ".")
            hk_ = K_[mr_["hit"]]; hw_ = mr_["what"]; hu_ = mr_["under"]
            def band_(sel_):
                return ", ".join(f"{nm_} {int((sel_ & (hu_ >= a_) & (hu_ < b_)).sum()):,}" for nm_, a_, b_ in (("under 1 ft", 0, 0.3), ("1-3 ft", 0.3, 1.0), ("3-10 ft", 1.0, 3.0), ("10 ft or more", 3.0, 1e9)))
            ov_ = mr_["over"]
            STUDY_SAID.append(f"STUDY THE PHOTOS' LINES PAST THEIR DEPTH, walk {wname_}: building cells {int((K_ == 1).sum()):,} (reached a lidar building's top {int(((hk_ == 1) & (hw_ == 1)).sum()):,}, a crown first {int(((hk_ == 1) & (hw_ == 2)).sum()):,}); "
                              f"tree cells {int((K_ == 2).sum()):,} (reached a crown {int(((hk_ == 2) & (hw_ == 2)).sum()):,}, a building first {int(((hk_ == 2) & (hw_ == 1)).sum()):,}); "
                              f"SKY lines {int((K_ == 0).sum()):,}: over a lidar building's squares {int(((K_ == 0) & ((ov_ & 1) > 0)).sum()):,}, under its top {int(((hk_ == 0) & (hw_ == 1)).sum()):,} (by how far under: {band_((hk_ == 0) & (hw_ == 1))}); "
                              f"over a crown's squares {int(((K_ == 0) & ((ov_ & 2) > 0)).sum()):,}, under its top {int(((hk_ == 0) & (hw_ == 2)).sum()):,} (by how far under: {band_((hk_ == 0) & (hw_ == 2))})"
                              + ("; the building and tree cells placed on the lidar PUT IN" if "far-apply" in STUDY else "") + ".")
            cr_ = None
            if {"crown", "crown-apply"} & STUDY:       # THE CROWNS CARVED BY THE WALK'S OWN SKY (cloud_study.carve_crowns)
                Pf_ = np.c_[t_[0][:, 0], t_[0][:, 1] + t_[5], t_[0][:, 2]].astype(np.float64); Cf_ = t_[6].astype(np.float64)
                fs_ = np.random.default_rng(len(Pf_)).choice(len(Pf_), min(len(Pf_), 150_000), replace=False) if len(Pf_) else np.zeros(0, np.int64)
                Df_ = Pf_[fs_] - Cf_[fs_]; Rf_ = np.linalg.norm(Df_, axis=1); kf_ = Rf_ > 1.5
                free_ = (Cf_[fs_][kf_], Df_[kf_] / Rf_[kf_, None], Rf_[kf_], t_[7][fs_][kf_].astype(np.int64))
                ru_ = next((k_.split("=")[1] for k_ in STUDY if k_.startswith("crown-room=")), "shaped-depth")      # docs/SCAN-PLAN.md 142
                cr_ = CS.carve_crowns(C_, D_, K_, PIC_.astype(np.int64), WALK_GROUND[0], tomap_, LG_, free=free_, room_use=ru_ if ru_ in CS.ROOMS else "lidar")
                cs_ = cr_["said"]; lm_ = cs_["lidarMeets"]
                pc_ = lambda a__: f"{100 * a__[0] / max(1, a__[1]):.0f}%"  # noqa: E731
                STUDY_SAID.append(f"STUDY THE CROWNS CARVED BY THE WALK'S SKY, walk {wname_}: {cs_['treeLines']:,} tree lines, {cs_['depthLines']:,} depth lines; "
                                  f"on the pictures not carved from, the lidar's crowns ({cs_['lidarBlocks']:,} blocks of 2 ft by 1.6 ft) meet {pc_(lm_['sky'])} of the sky lines through them, {pc_(lm_['depth'])} of the depth lines, {pc_(lm_['tree'])} of the tree lines; carved, "
                                  + "; ".join(f"in the room {nm_} ({rr_['room']:,} blocks): {rr_['blocks']:,} blocks, meet {pc_(rr_['sky'])} of the sky, {pc_(rr_['depth'])} of the depth, {pc_(rr_['tree'])} of the trees; "
                                              f"its tree points {cs_['placed'][nm_]['n']:,}: " + ", ".join(f"{k_} {v_}%" for k_, v_ in cs_["placed"][nm_].items() if k_ != "n")
                                              + "".join(f" (placed{nf_[len(nm_):]}: " + ", ".join(f"{k_} {v_}%" for k_, v_ in cs_["placed"][nf_].items() if k_ != "n") + ")" for nf_ in cs_["placed"] if nf_.startswith(nm_ + " "))
                                              for nm_, rr_ in cs_["rooms"].items())
                                  + (f"; of the points placed in the room {cs_['use']} from one half, the other half saw empty {pc_(cs_['held']['contra'])}, saw nothing {pc_(cs_['held']['unseen'])}" if "held" in cs_ else "")
                                  + (f"; of the points placed in the room {cs_['use']} from one half, the other half saw empty {pc_(cs_['held']['contra'])}, saw nothing {pc_(cs_['held']['unseen'])}" if "held" in cs_ else "")
                                  + f"; carved from every picture in the room {cs_['use']}: {cs_['carved']:,} blocks, {cs_['stopped']:,} tree lines stopped on it; past the lidar's crowns "
                                  + ", ".join(f"{k_} {v_:,}" for k_, v_ in cs_["beyond"].items())
                                  + ("; PUT IN in place of the lidar's crowns" if "crown-apply" in STUDY else "") + ".")
            wt_ = None
            if {"wtrees", "wtrees-apply"} & STUDY:      # THE TREES FROM THE WALK ALONE, NO LIDAR (cloud_study.walk_trees)
                Pf_ = np.c_[t_[0][:, 0], t_[0][:, 1] + t_[5], t_[0][:, 2]].astype(np.float64); Cf_ = t_[6].astype(np.float64)
                fs_ = np.random.default_rng(len(Pf_) + 1).choice(len(Pf_), min(len(Pf_), 150_000 * WT_RAYS), replace=False) if len(Pf_) else np.zeros(0, np.int64)
                Df_ = Pf_[fs_] - Cf_[fs_]; Rf_ = np.linalg.norm(Df_, axis=1); kf_ = Rf_ > 1.5
                nt_ = (t_[1] == 6) & (t_[2] == 0) & (np.linalg.norm(Pf_ - Cf_, axis=1) <= TREE_NEAR_M) & (t_[4] >= 1)
                wt_ = CS.walk_trees(C_, D_, K_, PIC_.astype(np.int64), WALK_GROUND[0], tomap_, LG_, tree_from=WT_FROM, sky_near=WT_SKY, anchor=WT_ANCHOR,
                                    free=(Cf_[fs_][kf_], Df_[kf_] / Rf_[kf_, None], Rf_[kf_], t_[7][fs_][kf_].astype(np.int64)),
                                    near=(Pf_[nt_], t_[7][nt_].astype(np.int64)))
                ws_ = wt_["said"]
                pc_ = lambda a__: f"{100 * a__[0] / max(1, a__[1]):.0f}%"  # noqa: E731
                STUDY_SAID.append(f"STUDY THE TREES FROM THE WALK ALONE, walk {wname_}: {ws_['lines']['tree']:,} tree lines, {ws_['lines']['sky']:,} sky, {ws_['lines']['ground']:,} ground, {ws_['lines']['depth']:,} depth, {ws_['near']:,} near tree cells; held out: "
                                  + "; ".join(f"{nm_}: {rr_['blocks']:,} blocks, meet {pc_(rr_['sky'])} of the sky, {pc_(rr_['ground'])} of the ground lines, {pc_(rr_['depth'])} of the depth, {pc_(rr_['tree'])} of the tree lines, "
                                              f"hold {pc_(rr_['near'])} of the near tree cells; of the points placed from one half, the other half saw empty {pc_(rr_['contra'])}, saw nothing {pc_(rr_['unseen'])}; its tree points {ws_['placed'][nm_]['n']:,}, under 6 ft up {ws_['placed'][nm_]['low']}%, 6-20 ft {ws_['placed'][nm_]['mid']}%, over 20 ft {ws_['placed'][nm_]['high']}%"
                                              for nm_, rr_ in ws_["rules"].items())
                                  + f"; put in by {ws_['use']}: {len(wt_['hit']):,} tree points" + ("; PUT IN" if "wtrees-apply" in STUDY else "") + ".")
            if "far-apply" in STUDY:
                # A TREE LINE IS NO LONGER PUT ON THE LIDAR'S CROWN (2026-12-02; the owner: "I'm not liking the reliance on
                # the lidar. Lidar is honestly just poor at seeing trees"; taking wtrees-apply out of the default had
                # brought these back). The study word far-trees puts them in for a measure; a roof's far points stay.
                # NOR IS A BUILDING LINE PUT ON THE LIDAR'S ROOF (2026-12-08, docs/SCAN-PLAN.md 185; the owner: "it still looks
                # like building points are being snapped to lidar"): a point made at the lidar's top is the lidar's shape
                # in the walk's colours, and on a building the lidar has badly it draws the bad outline. The study word
                # far-roofs puts them in for a measure.
                ok_ = (hk_ == 1) & (hw_ == 1) & ("far-roofs" in STUDY)
                if "far-trees" in STUDY and not ((cr_ is not None and "crown-apply" in STUDY) or (wt_ is not None and "wtrees-apply" in STUDY)):
                    ok_ = ok_ | ((hk_ == 2) & (hw_ == 2))
                hi_ = mr_["hit"][ok_]; ps_ = mr_["pos"][ok_]; n_ = len(hi_)
                if n_:
                    add_ = (ps_.astype(np.float32), np.where(K_[hi_] == 1, 8, 6).astype(np.uint8), np.full(n_, 4, np.uint8), RGB_[hi_].astype(np.uint8), np.zeros(n_, np.uint8),
                            mr_["gy"][ok_].astype(np.float32), C_[hi_].astype(np.float32), PIC_[hi_], np.ones(n_, np.uint8), np.zeros(n_, np.uint8), np.zeros((n_, SIG_N), np.uint8))
                    t_ = tuple(np.concatenate([a_, b_]) for a_, b_ in zip(t_, add_))
                if wt_ is not None and "wtrees-apply" in STUDY:
                    cr_ = wt_                                   # the walk's own trees in place of the carved lidar crowns
                if cr_ is not None and ("crown-apply" in STUDY or "wtrees-apply" in STUDY) and len(cr_["hit"]):
                    hi_ = cr_["hit"]; n_ = len(hi_)
                    add_ = (cr_["pos"].astype(np.float32), np.full(n_, 6, np.uint8), np.full(n_, 4, np.uint8), RGB_[hi_].astype(np.uint8), np.zeros(n_, np.uint8),
                            cr_["gy"].astype(np.float32), C_[hi_].astype(np.float32), PIC_[hi_], np.ones(n_, np.uint8), np.zeros(n_, np.uint8), np.zeros((n_, SIG_N), np.uint8))
                    t_ = tuple(np.concatenate([a_, b_]) for a_, b_ in zip(t_, add_))
        if t_ is not None:
            xs_, hs_, zs_ = (t_[0][:, i].astype(np.float64) for i in range(3))
            us_ = np.where(left_ & (t_[2] == 2), 3, t_[2]).astype(np.uint8)
            rng_ = np.linalg.norm(np.c_[t_[0][:, 0], t_[0][:, 1] + t_[5], t_[0][:, 2]] - t_[6], axis=1).astype(np.float32)
            CLOUD_MAP.append({"name": wname_, "e": cth * xs_ - sth * (-zs_) + T["tx"], "n": sth * xs_ + cth * (-zs_) + T["ty"],
                              "h": hs_, "kind": t_[1], "used": us_, "rgb": t_[3], "q": t_[4], "gy": t_[5].astype(np.float64), "pic": t_[7],
                              "fill": t_[8], "conf": t_[9], "rng": rng_, "sig": t_[10], "built": not left_, "fit": fit_w_, "looks": looks_w_, "loose_pics": np.array(sorted(LOOSE_PICS), np.int64),
                              # the camera on the map and over the cell's own ground (cloud_study.ground_through)
                              "ce": cth * t_[6][:, 0].astype(np.float64) - sth * (-t_[6][:, 2].astype(np.float64)) + T["tx"],
                              "cn": sth * t_[6][:, 0].astype(np.float64) + cth * (-t_[6][:, 2].astype(np.float64)) + T["ty"],
                              "ch": t_[6][:, 1].astype(np.float64) - t_[5].astype(np.float64)})
            if PINES:
                PINES.to_file(t_, CLOUD_MAP[-1])
            if ASK_WORDS & STUDY:
                import asked as ASK
                sc_a = float(np.hypot(cth, sth)); B_ = np.array([[cth, 0, sth, T["tx"]], [sth, 0, -cth, T["ty"]], [0, sc_a, 0, 0], [0, 0, 0, 1]], np.float64)
                tt_ = np.diff(sorted({a_[1] for a_ in ASK_PICS})); un_ = 1000.0 if len(tt_) and np.median(tt_) > 50 else 1.0      # (milliseconds or seconds)
                ak_ = []
                for a_ in ASK_PICS:
                    V_ = B_ @ a_[2]; V_[:3, :3] /= sc_a; ak_.append(ASK.look(a_[1] / un_, V_, a_[3], a_[4], a_[5], a_[6] * sc_a))
                CLOUD_MAP[-1]["ask"] = ak_; CLOUD_MAP[-1]["spell"] = {a_[0]: int(a_[1] / un_ // ASK.SPELL_S) for a_ in ASK_PICS}
                for k_, g_ in zip(ak_, ASK_GROUND):      # (ground-even, even-why: none without them)
                    k_["ground"] = g_
                if "surface" in STUDY:
                    CLOUD_MAP[-1]["surf"] = (list(ASK_GOOD), sc_a)
                if CEIL_WORDS & STUDY:
                    CLOUD_MAP[-1]["names"] = [a_[7] for a_ in ASK_PICS]
            if (CEIL_WORDS | {"roof-open", "asked-far"} | DECK_WORDS | DECK_OWN_WORDS) & STUDY or LEVEL_ARM:
                CLOUD_MAP[-1]["asc"] = float(np.hypot(cth, sth))      # (the walk's own size: its heights are m of its own until this)
            if LOOK_WORDS & STUDY and left_:
                CLOUD_MAP[-1]["out"] = worst         # (m: how far out of place it may be; sight_lines hears it only so far inside what is asked)
            if LOOK_WORDS & STUDY and SKY_RAYS:      # its sky lines too, on the map (sight_lines)
                sc_ = np.concatenate([np.repeat(c_[None, :], len(d_), 0) for _, c_, d_ in SKY_RAYS]); sd_ = np.concatenate([d_ for _, _, d_ in SKY_RAYS])
                CLOUD_MAP[-1]["sky"] = (np.c_[cth * sc_[:, 0] + sth * sc_[:, 2] + T["tx"], sth * sc_[:, 0] - cth * sc_[:, 2] + T["ty"], sc_[:, 1]],
                                        np.c_[(cth * sd_[:, 0] + sth * sd_[:, 2]) / np.hypot(cth, sth), (sth * sd_[:, 0] - cth * sd_[:, 2]) / np.hypot(cth, sth), sd_[:, 1]],
                                        np.concatenate([np.full(len(d_), p_, np.int64) for p_, _, d_ in SKY_RAYS]))
        else:
            z_ = np.zeros(0)
            CLOUD_MAP.append({"name": wname_, "e": z_, "n": z_, "h": z_, "kind": np.zeros(0, np.uint8), "used": np.zeros(0, np.uint8),
                              "rgb": np.zeros((0, 3), np.uint8), "q": np.zeros(0, np.uint8), "gy": z_, "pic": np.zeros(0, np.uint32),
                              "fill": np.zeros(0, np.uint8), "conf": np.zeros(0, np.uint8), "rng": np.zeros(0, np.float32), "sig": np.zeros((0, SIG_N), np.uint8), "built": not left_})
    LOOSE_OF.append(0.0)
    if worst > BUILT_FIT_M and fit.get("by") not in BY_OTHERS:
        planes = []
        if "loose-built" in STUDY:
            LOOSE_OF[-1] = worst           # (main puts each of its built cells on what another walk saw within this, or leaves it out)
            note += f"; ITS BUILT THINGS ONLY WITNESSES (its corners agree only within {worst * 39.37:.0f} in)"
        else:
            built = tuple(a_[:0] for a_ in built)
            note += f"; ITS BUILT THINGS LEFT OUT (its corners agree only within {worst * 39.37:.0f} in)"
    return E, N, L, K, C, A, Src, Rg, built, planes, note + f"; its {fit.get('n')} corners agree within {(fit.get('worstM') or 0) * 39.37:.0f} in."


def main():
    global CELL, REACH, SMOOTH, COLOUR, ADE, CLOUD_ON, SKY_IDX, LIDAR_GRID, NAIP_GRID
    a = [x for x in sys.argv[1:] if x not in ("--nocast", "--smooth", "--colour", "--ade", "--deck-label")]
    DECK_BY_LABEL = "--deck-label" in sys.argv
    SMOOTH, COLOUR, ADE = "--smooth" in sys.argv, "--colour" in sys.argv, "--ade" in sys.argv
    if "--reach" in a:     # metres: how far a picture's depth is cast onto the ground (CAST_MAX_M by default)
        i = a.index("--reach"); REACH = float(a[i + 1]); a = a[:i] + a[i + 2:]
    REACH = next((float(k_.split("=")[1]) for k_ in STUDY if k_.startswith("reach-m=")), REACH)     # a study's own reach, metres
    edits = None
    if "--edits" in a:     # the owner's erasures (edits/<map>.json): a ground square erased is not called
        i = a.index("--edits"); ef = a[i + 1]; a = a[:i] + a[i + 2:]
        try:
            edits = json.load(open(ef))
        except Exception:
            edits = None
    lidar_b = None
    if "--lidar" in a:     # the lidar's built things on the map's squares (lidar-built.mjs): each checked by the walks
        i = a.index("--lidar"); lf = a[i + 1]; a = a[:i] + a[i + 2:]
        try:
            lidar_b = json.load(open(lf)) if lf != "-" else no_lidar()      # (-: a lot with no lidar, as plants.py and sky_open.py have it)
        except Exception:
            lidar_b = None
        if lidar_b is not None and "tops" in lidar_b:      # the tops for the photos' lines past their depth (study far)
            import base64 as _b64
            import zlib as _zl
            dec_ = lambda k_: np.frombuffer(_zl.decompress(_b64.b64decode(lidar_b[k_])), np.uint8).reshape(lidar_b["h"], lidar_b["w"]).astype(np.float64) / 10.0  # noqa: E731
            LIDAR_GRID = {"i0": int(lidar_b["i0"]), "j0": int(lidar_b["j0"]), "cell": float(lidar_b["cellM"]), "tops": dec_("tops"),
                          "vtops": dec_("vtops") if "vtops" in lidar_b else np.zeros((lidar_b["h"], lidar_b["w"]))}
            if "ground" in lidar_b:                      # the lidar's own ground on the squares, absolute metres, nan none
                gq_ = np.frombuffer(_zl.decompress(_b64.b64decode(lidar_b["ground"])), "<i2").reshape(lidar_b["h"], lidar_b["w"]).astype(np.float64)
                LIDAR_GRID["ground"] = np.where(gq_ <= -32768, np.nan, gq_ / 100.0 + float(lidar_b.get("groundBaseM") or 0.0))
    if "--naip" in a:      # NAIP on the map's squares (naip-squares.mjs): the canopy from above, for a study (cloud_study.naip_canopy)
        i = a.index("--naip"); nf_ = a[i + 1]; a = a[:i] + a[i + 2:]
        try:
            import base64 as _b64n
            import zlib as _zln
            nb_ = json.load(open(nf_))
            NAIP_GRID = {"i0": int(nb_["i0"]), "j0": int(nb_["j0"]), "cell": float(nb_["cellM"])}
            for k_ in ("r", "g", "b", "n"):
                NAIP_GRID[k_] = np.frombuffer(_zln.decompress(_b64n.b64decode(nb_[k_])), np.uint8).reshape(nb_["h"], nb_["w"])
            # each frame by itself at its own pixels (naip_frames.py): r, g, b, n and t, the near infrared's spread there
            NAIP_GRID["each"] = [{"date": f_.get("date"), **{k_: np.frombuffer(_zln.decompress(_b64n.b64decode(f_[k_])), np.uint8).reshape(nb_["h"], nb_["w"]) for k_ in ("r", "g", "b", "n", "t")}}
                                 for f_ in (nb_.get("each") or [])]
        except Exception:
            NAIP_GRID = None
    plants = None
    if "--plants" in a:    # the map's plants as one (plants-pool.mjs): a plant standing on a square takes it from the ground; brown near a plant is leaves
        i = a.index("--plants"); pf = a[i + 1]; a = a[:i] + a[i + 2:]
        try:
            plants = json.load(open(pf))
        except Exception:
            plants = None
    keep = None
    if "--cloud" in a:     # the 3D view of every walk together (write_cloud): the file to write
        i = a.index("--cloud"); cloud_out = a[i + 1]; a = a[:i] + a[i + 2:]; CLOUD_ON = True
    else:
        cloud_out = None
    for d_ in sys.argv[1:]:                # the yard labeller's kinds, for its sky (S4 keeps yard-kinds.json beside the first walk)
        f_ = os.path.join(d_, "yard-kinds.json")
        if os.path.isdir(d_) and os.path.exists(f_):
            try:
                yk_ = json.load(open(f_))["kinds"]
                SKY_IDX = yk_.index("sky")
                YK_NAMES[:] = list(yk_)
                YK_BUILT.update(i_ for i_, k_ in enumerate(yk_) if k_ in ("house", "shed", "building", "wall", "window", "other solid", "hot tub"))
                YK_HOT.update(i_ for i_, k_ in enumerate(yk_) if k_ == "hot tub")
                YK_FENCE.update(i_ for i_, k_ in enumerate(yk_) if k_ == "fence")
                YK_TREE.update(i_ for i_, k_ in enumerate(yk_) if k_ in ("tree", "evergreen", "tree or evergreen"))
                YK_PLANT.update(i_ for i_, k_ in enumerate(yk_) if k_ in ("plant", "shrub"))
                YK_GROUND.update(i_ for i_, k_ in enumerate(yk_) if k_ in ("grass", "mulch", "bare ground", "gravel", "concrete", "blacktop", "pavers", "paving", "rock"))
            except Exception:
                SKY_IDX = None
            break
    if "--keep" in a:      # where to write the phone's squares for the map (surfaces-keep.mjs puts them beside the map)
        i = a.index("--keep"); keep = a[i + 1]; a = a[:i] + a[i + 2:]
    if "--feet" in a:      # the squares' size (run 570: at 1 ft the walk's paving broke into 30 pieces, three points a square being few)
        i = a.index("--feet"); CELL = float(a[i + 1]) / FT; a = a[:i] + a[i + 2:]
    if not a or not all(os.path.isdir(x) for x in a):
        print("usage: surfaces.py <twin dir> [more twin dirs of the same lot ...]")
        return 1
    # SEVERAL WALKS TOGETHER (the owner, 2026-11-25: "that's how this will be intended to function, the walks are
    # cumulative"): each walk's ground put on the map by its OWN corners' fit, then pooled square by square.
    Es, Ns, Ls, Ks, Cs, As, said, have_vote = [], [], [], [], [], [], [], True
    Ss, Rs, Bs, Ps, Py, Pn = [], [], [], [], [], []
    for d in a:
        got = load_walk(d)
        if got is None:
            continue
        e_, n_, l_, k_, c_, a_, src_, rg_, b_, pl_, note = got
        Ps.append(pl_); Py.append(list(PLANE_Y)); Pn.append(list(PLANE_LEAN))
        Es.append(e_); Ns.append(n_); Ls.append(l_); Cs.append(c_); As.append(a_); said.append(note)
        # one id for each source of a ground point: a walk's picture, or that walk's kept points as one
        Ss.append(len(Ss) * 100000 + np.where(src_ >= 0, src_, 99999)); Rs.append(rg_); Bs.append(b_)
        if k_ is None:
            have_vote = False
        Ks.append(k_ if k_ is not None else np.zeros(len(e_), np.uint8))
    if not Es:
        print("\nTHE GROUND AS THE WALKS SAW IT: no walk here could be put on the map.")
        return 0
    E, N, L, Cl, Ad = np.concatenate(Es), np.concatenate(Ns), np.concatenate(Ls), np.concatenate(Cs), np.concatenate(As)
    K = np.concatenate(Ks)
    kind = K if (have_vote or any(k.any() for k in Ks)) else None
    d = a[0]
    fit = {"n": "own"}
    ok = np.ones(len(E), bool)
    lab = L
    i0, j0 = int(np.floor(E.min() / CELL)), int(np.floor(N.min() / CELL))
    ci, cj = np.floor(E / CELL).astype(int) - i0, np.floor(N / CELL).astype(int) - j0
    W, H = ci.max() + 1, cj.max() + 1
    if "box-shapes" in STUDY and lidar_b is not None:      # THE MAP'S EDGES HOLD THE LIDAR'S SHAPES THEY TOUCH (map_box.py; docs/TWIN-TUNING.md 6.112): off
        w_, h_ = int(W), int(H); i1, j1, W, H, nb_ = __import__("map_box").grown(i0, j0, w_, h_, int(lidar_b["i0"]), int(lidar_b["j0"]), np.frombuffer(zlib.decompress(base64.b64decode(lidar_b["kinds"])), np.uint8).reshape(lidar_b["h"], lidar_b["w"]))
        ci, cj, i0, j0 = ci + i0 - i1, cj + j0 - j1, i1, j1; STUDY_SAID.append(f"STUDY THE MAP'S EDGES (box-shapes; 6.112; built things for the fused model): grown from {w_} by {h_} ft to {W} by {H} so that they cut through none of the lidar's shapes they touch ({nb_} of them did).")
    key = cj * W + ci

    def grid(m):
        return np.bincount(key[m], minlength=W * H).reshape(H, W)
    ways = {"THE PHONE'S OWN LABELS": (np.isin(L, PHONE_PAVED), np.isin(L, PHONE_GRASS))}
    if kind is not None:
        ways["THE PICTURES' VOTE"] = (K == TR.KINDS.index("paved"), np.isin(K, [TR.KINDS.index("grass")]))
    lawn = []
    for d_ in a:
        try:
            lawn = json.load(open(os.path.join(d_, "lawn.json"))).get("rings") or []
        except Exception:
            lawn = []
        if lawn:
            break
    print(f"\nTHE GROUND AS THE WALK{'S' if len(a) > 1 else ''} SAW IT, ON THE MAP (surfaces.py; {len(Es)} walk{'s' if len(Es) != 1 else ''}, each by its own corners; {len(E):,} ground points; squares of {CELL * FT:.0f} ft; a square called when {MIN_PTS} points or more say so and twice as many as say the other):")
    for note in said:
        print("  " + note)
    cxy = np.stack(np.meshgrid((np.arange(W) + i0 + 0.5) * CELL, (np.arange(H) + j0 + 0.5) * CELL), -1)
    lawn_in = inside(lawn, cxy[..., 0].ravel(), cxy[..., 1].ravel()).reshape(H, W) if lawn else None
    if lawn_in is not None:
        print(f"  The traced lawn: {len(lawn)} ring(s), {int(lawn_in.sum() * (CELL * FT) ** 2):,} sq ft of it on the squares the walk covers.")
    else:
        print("  The traced lawn: not read (no lawn.json): nothing compared with it.")
    # DO THE WALKS AGREE WITH EACH OTHER? (CLAUDE.md: "prove a step by the walk agreeing with itself".) Each walk's own
    # squares by the phone's labels; where two walks both call a square, how often they call it the same; and how far
    # one walk's paving edge lies from the other's (an edge moved is the walks' fits disagreeing, or the labels).
    if len(Es) > 1:
        from scipy import ndimage as _nd
        ends = np.cumsum([len(e) for e in Es]); own = []
        for q, e1 in enumerate(ends):
            sel = np.zeros(len(E), bool); sel[(ends[q - 1] if q else 0):e1] = True
            P_, G_ = grid(sel & np.isin(L, PHONE_PAVED)), grid(sel & np.isin(L, PHONE_GRASS))
            own.append(((P_ >= MIN_PTS) & (P_ >= 2 * G_), (G_ >= MIN_PTS) & (G_ >= 2 * P_)))
        for q in range(len(own)):
            for r in range(q + 1, len(own)):
                (p1, g1), (p2, g2) = own[q], own[r]
                both = (p1 | g1) & (p2 | g2); same = (p1 & p2) | (g1 & g2)
                line = f"  WALK {q + 1} AGAINST WALK {r + 1}: both call {int(both.sum() * (CELL * FT) ** 2):,} sq ft; the same on {100 * same.sum() / max(1, both.sum()):.1f}% of it"
                if p1.any() and p2.any():
                    d12 = _nd.distance_transform_edt(~p2)[p1] * CELL * FT; d21 = _nd.distance_transform_edt(~p1)[p2] * CELL * FT
                    seen2, seen1 = (p2 | g2)[p1], (p1 | g1)[p2]     # only where the other walk looked at all
                    if seen2.any() and seen1.any():
                        dd = np.r_[d12[seen2], d21[seen1]]
                        line += f"; one's paving squares the other also looked at lie from the other's paving: {100 * (dd == 0).mean():.0f}% on it, {100 * (dd <= 1).mean():.0f}% within 1 ft, {100 * (dd <= 2).mean():.0f}% within 2 ft, the worst {dd.max():.0f} ft"
                print(line + ".")
    out = {}
    SQ = (CELL * FT) ** 2           # square feet in a square
    # POROUS GROUND IS NOT GRASS (the owner, 2026-11-24, later the same day: "woodchips and moss count as bare soil, so
    # let's call it 'porous ground'. I'm undecided if stones should fall into that category"; and before: "sometimes turf runs up against edges of bare dirt, so we atleast
    # need to not count bare areas larger than like 4 sqft as grass"). The phone's "terrain" is grass and bare ground
    # alike; the pictures' vote tells them apart. A square is BARE when half or more of its ground points the vote
    # called bare ground; bare pieces of BARE_MIN_SQFT or more are taken out of the grass, smaller ones left in.
    BARE = (K == TR.KINDS.index("bare ground")) if kind is not None else np.zeros(len(L), bool)
    Bg, Tg = grid(BARE), grid((K > 0) if kind is not None else np.ones(len(L), bool))   # of the points the vote spoke for
    bare_sq = (Bg >= MIN_PTS) & (Bg * 2 >= Tg)
    from scipy import ndimage
    import ground_fill as GF
    blab, bn = ndimage.label(bare_sq, structure=np.ones((3, 3)))
    bsize = np.bincount(blab.ravel())
    big_bare = bare_sq & (bsize[blab] * (CELL * FT) ** 2 >= BARE_MIN_SQFT)
    # BY THE GROUND'S OWN COLOUR (--colour): of the phone's terrain, green against brown, square by square
    terr = np.isin(L, PHONE_GRASS)
    Gc, Bc = grid(terr & (Cl == COLOUR_GREEN)), grid(terr & (Cl == COLOUR_BROWN))
    coloured = (Gc + Bc) >= MIN_PTS
    green_sq = coloured & (Gc >= 2 * Bc)
    brown_sq = coloured & (Bc >= 2 * Gc)
    # the plants the walks saw, on the same squares (plants-pool.mjs boxes: [i, j, lo dm, hi dm], foot squares of the map)
    plant_any = np.zeros((H, W), bool); plant_ground = np.zeros((H, W), bool)
    if plants and plants.get("boxes"):
        pc = float(plants.get("cellM") or CELL)
        for bi, bj, blo, bhi in plants["boxes"]:
            c_, r_ = int(np.floor((bi + 0.5) * pc / CELL)) - i0, int(np.floor((bj + 0.5) * pc / CELL)) - j0
            if 0 <= c_ < W and 0 <= r_ < H:
                plant_any[r_, c_] = True
                if blo <= PLANT_GROUND_DM:
                    plant_ground[r_, c_] = True
    reach_sq = int(round(LEAF_REACH_FT / (CELL * FT)))
    near_plant = ndimage.binary_dilation(plant_any, structure=np.ones((3, 3)), iterations=max(1, reach_sq)) if plant_any.any() else plant_any
    leaves = brown_sq & near_plant
    porous_colour = brown_sq & ~near_plant
    plab, pn = ndimage.label(porous_colour, structure=np.ones((3, 3)))
    psize = np.bincount(plab.ravel())
    big_porous = porous_colour & (psize[plab] * (CELL * FT) ** 2 >= BARE_MIN_SQFT)
    if COLOUR:
        print(f"  THE GROUND'S OWN COLOUR: of {int(terr.sum()):,} terrain points {int((terr & (Cl == COLOUR_GREEN)).sum()):,} green, {int((terr & (Cl == COLOUR_BROWN)).sum()):,} brown, {int((terr & (Cl == COLOUR_UNKNOWN)).sum()):,} with no colour; "
              f"squares green {int(green_sq.sum() * (CELL * FT) ** 2):,} sq ft, brown {int(brown_sq.sum() * (CELL * FT) ** 2):,} (of it within {LEAF_REACH_FT} ft of a plant, so taken for LEAVES and not called: {int(leaves.sum() * (CELL * FT) ** 2):,}; "
              f"POROUS GROUND away from plants in patches of {BARE_MIN_SQFT} sq ft or more: {int(big_porous.sum() * (CELL * FT) ** 2):,}).")
    if COLOUR and len(Es) > 1:
        # the same question of the colour: where both walks call a square green or brown, how often alike
        ends = np.cumsum([len(e) for e in Es]); cper = []
        for q, e1 in enumerate(ends):
            sel = np.zeros(len(E), bool); sel[(ends[q - 1] if q else 0):e1] = True
            g_, b_ = grid(sel & terr & (Cl == COLOUR_GREEN)), grid(sel & terr & (Cl == COLOUR_BROWN))
            cper.append(((g_ + b_ >= MIN_PTS) & (g_ >= 2 * b_), (g_ + b_ >= MIN_PTS) & (b_ >= 2 * g_)))
        for q in range(len(cper)):
            for r in range(q + 1, len(cper)):
                (g1, b1), (g2, b2) = cper[q], cper[r]
                both = (g1 | b1) & (g2 | b2); same = (g1 & g2) | (b1 & b2)
                print(f"  THE COLOUR, WALK {q + 1} AGAINST WALK {r + 1}: both call {int(both.sum() * (CELL * FT) ** 2):,} sq ft green or brown; the same on {100 * same.sum() / max(1, both.sum()):.1f}% of it; brown where the other says green {int(((b1 & g2) | (g1 & b2)).sum() * (CELL * FT) ** 2):,} sq ft.")
    if ADE:
        # THE SECOND LABELLER (ground_labels.py), of the cells the phone called terrain: turf, low plants, porous, one a square
        TURF, BED, POR = 1, 2, 3
        # (2026-11-26, the owner: at least 5,000 sq ft of porous ground could have been seen, and 747 was kept) the second
        # labeller speaks for every cell at the ground's height the phone did NOT call paving or a building: ARCore may
        # call mulch, soil or a bed "tree", "unlabeled" or "structure", and those cells were never counted
        gnd = np.isin(L, (1, 4, 7, 8, 9)) & (Ad > 0)
        byl = {n_: int((gnd & (L == v_) & (Ad == POR)).sum()) for n_, v_ in (("terrain", 7), ("tree", 4), ("unlabeled", 1), ("structure", 8), ("object", 9))}
        print("  THE SECOND LABELLER'S POROUS CELLS BY THE PHONE'S OWN LABEL: " + ", ".join(f"{k} {v:,}" for k, v in byl.items()) + ".")

        def ade_grids(sel):
            t_, b_, p_ = grid(sel & gnd & (Ad == TURF)), grid(sel & gnd & (Ad == BED)), grid(sel & gnd & (Ad == POR))
            tot = t_ + b_ + p_
            return {"turf": (t_ >= MIN_PTS) & (t_ >= 2 * (b_ + p_)), "low plants": (b_ >= MIN_PTS) & (b_ >= 2 * (t_ + p_)), "porous": (p_ >= MIN_PTS) & (p_ >= 2 * (t_ + b_))}, tot
        allg, tot = ade_grids(np.ones(len(E), bool))
        sq = (CELL * FT) ** 2
        print(f"  THE SECOND LABELLER: of the terrain, {int((terr & (Ad > 0)).sum()):,} cells labelled ({int((terr & (Ad == TURF)).sum()):,} turf, {int((terr & (Ad == BED)).sum()):,} low plants, {int((terr & (Ad == POR)).sum()):,} porous, {int((terr & (Ad > 3)).sum()):,} other); "
              + ", ".join(f"{k} {int(v.sum() * sq):,} sq ft" for k, v in allg.items())
              + (f"; where colour says green, the labeller says turf on {100 * (allg['turf'] & green_sq).sum() / max(1, (green_sq & (tot >= MIN_PTS)).sum()):.0f}% and low plants on {100 * (allg['low plants'] & green_sq).sum() / max(1, (green_sq & (tot >= MIN_PTS)).sum()):.0f}%" if COLOUR else "") + ".")
        if len(Es) > 1:
            ends = np.cumsum([len(e) for e in Es])
            per = []
            for q, e1 in enumerate(ends):
                sel = np.zeros(len(E), bool); sel[(ends[q - 1] if q else 0):e1] = True
                per.append(ade_grids(sel)[0])
            for q in range(len(per)):
                for r in range(q + 1, len(per)):
                    any1 = per[q]["turf"] | per[q]["low plants"] | per[q]["porous"]; any2 = per[r]["turf"] | per[r]["low plants"] | per[r]["porous"]
                    both = any1 & any2
                    same = sum((per[q][k] & per[r][k]) for k in per[q])
                    print(f"  THE SECOND LABELLER, WALK {q + 1} AGAINST WALK {r + 1}: both call {int(both.sum() * sq):,} sq ft; the same on {100 * same.sum() / max(1, both.sum()):.1f}% of it.")
    # JUDGED BY THE OWNER'S ERASURES (2026-11-26): the ground squares the owner erased as wrong, each with the kind it had
    # been drawn as. For each labeller: of the squares erased as TURF, how many it too calls turf (the same mistake) and
    # how many it calls something else; the same for paving and porous ground.
    if edits and isinstance(edits.get("erased"), list) and (COLOUR or ADE):
        f = max(1, int(round(float(edits.get("cellM") or CELL) / CELL)))
        cuts = {}
        for e in edits["erased"]:
            if len(e) >= 4 and e[0] == "g":
                for da in range(f):
                    for db in range(f):
                        c_, r_ = int(e[1]) * f + da - i0, int(e[2]) * f + db - j0
                        if 0 <= c_ < W and 0 <= r_ < H:
                            cuts.setdefault(str(e[3]), []).append((r_, c_))
        for kind_, cells in cuts.items():
            rr, cc = np.array([x[0] for x in cells]), np.array([x[1] for x in cells])
            parts = [f"{len(cells):,} erased as {kind_}"]
            if COLOUR:
                parts.append(f"the colour calls {int(green_sq[rr, cc].sum()):,} green, {int(brown_sq[rr, cc].sum()):,} brown")
            if ADE:
                ag, _ = ade_grids(np.ones(len(E), bool))
                parts.append("the second labeller calls " + ", ".join(f"{int(v[rr, cc].sum()):,} {k}" for k, v in ag.items()))
            print("  JUDGED BY THE OWNER'S ERASURES: " + "; ".join(parts) + ".")
    # BUILT THINGS ON THE MAP (2026-11-27; the owner: "add structures to the colors... There's 2 types of structures
    # really. Solid structures, and structures like decks, that water can pass through"). From every walk: the large
    # labeller's walls, pillars and doors, the phone's "building" and the pictures' vote's "built" off the ground (SOLID);
    # its floors off the ground, steps and railings (OPEN: a deck's boards let rain through); and its roofs seen from
    # under (a porch's ceiling): what stands under a roof is SOLID, for rain does not reach it, whatever it is made of.
    SRC, RNG = np.concatenate(Ss), np.concatenate(Rs)
    WI = np.repeat(np.arange(len(Es)), [len(e) for e in Es])      # each ground point's walk
    BE = np.concatenate([b[0] for b in Bs]); BN = np.concatenate([b[1] for b in Bs]); BH = np.concatenate([b[2] for b in Bs])
    BK = np.concatenate([b[3] for b in Bs]); BW = np.concatenate([np.full(len(b[0]), q, np.int32) for q, b in enumerate(Bs)])
    BR = np.concatenate([b[5] for b in Bs]); BL = np.concatenate([b[6] for b in Bs])
    BS = BW.astype(np.int64) * 100000 + np.where(np.concatenate([b[4] for b in Bs]) >= 0, np.concatenate([b[4] for b in Bs]), 99999)
    # A WALK OUT OF PLACE IS A WITNESS, NOT A BUILDER (loose-built, 2026-12-25, docs/LIDAR-GATES.md row 12): until now all it saw built was thrown out. Its cells
    # speak for the nearest square where a walk in place has a built cell, no farther off than it may itself be out of place, and are put on that square, so
    # they make nothing stand where they alone say so, and draw no wall beside the one another walk placed. MIN_PTS cells a square and no more, of the picture
    # with the most there: a second witness, not a weight (heaped on the squares nearest them, a wall's every cell outweighed what the walk in place saw beside
    # them: half a wall went for a smear). A walk that may be over WITNESS_M out of place says nothing. The rest are left out, as before.
    loose_ = np.zeros(len(BE), bool)
    if any(LOOSE_OF) and len(BE):
        from scipy.spatial import cKDTree as _KD
        doubt_ = np.asarray(LOOSE_OF, float)[BW]; loose_ = doubt_ > 0
        good_ = np.isin(BK, (8, 9, 10)) & ~(np.isfinite(BR) & (BR > BUILT_MAX_M)) & ~((BK != 10) & np.isin(BL, NOT_BUILT)); firm_ = good_ & ~loose_
        sq_ = np.unique(np.floor(np.c_[BE, BN][firm_] / CELL).astype(np.int64), axis=0); li_ = np.flatnonzero(loose_ & good_ & (doubt_ <= WITNESS_M)); near_ = np.zeros(len(BE), bool)
        if len(sq_) and len(li_):
            mid_ = (sq_ + 0.5) * CELL; dd_, jj_ = _KD(mid_).query(np.c_[BE, BN][li_]); go_ = dd_ <= doubt_[li_] + 0.5 * CELL
            li_, jj_ = li_[go_], jj_[go_]; two_k = jj_.astype(np.int64) * len(LOOSE_OF) + BW[li_]
            _, gi_, gn_ = np.unique(np.c_[two_k, BS[li_]], axis=0, return_inverse=True, return_counts=True); gn_ = gn_[gi_.ravel()]
            o_ = np.lexsort((BH[li_], BS[li_], -gn_, two_k)); li_, jj_, two_k, gn_ = li_[o_], jj_[o_], two_k[o_], gn_[o_]      # by square and walk, the picture with the most first, by height
            at_ = np.arange(len(li_)) - np.maximum.accumulate(np.where(np.r_[True, np.diff(two_k) != 0], np.arange(len(li_)), 0))
            pk_ = np.minimum(MIN_PTS, gn_)[:, None]; w3_ = np.floor((np.arange(MIN_PTS) + 0.5) / pk_ * gn_[:, None]); go_ = ((at_[:, None] == w3_) & (np.arange(MIN_PTS) < pk_)).any(1)
            li_, jj_ = li_[go_], jj_[go_]
            BE[li_], BN[li_] = mid_[jj_, 0], mid_[jj_, 1]; near_[li_] = True
        print(f"  WALKS OUT OF PLACE AS WITNESSES (loose-built): {sum(1 for v_ in LOOSE_OF if v_)} ({sum(1 for v_ in LOOSE_OF if v_ > WITNESS_M)} of them over {WITNESS_M * FT:.0f} ft out, and not heard); {len(np.unique(np.c_[BE, BN][near_], axis=0)):,} squares where a walk in place has something built get their word, {int(near_.sum()):,} of their {int(loose_.sum()):,} built cells; the rest left out.")
        kp_ = ~loose_ | near_
        BE, BN, BH, BK, BW, BR, BL, BS, loose_ = (a_[kp_] for a_ in (BE, BN, BH, BK, BW, BR, BL, BS, loose_))
    # THE TWO VETOES ON A CELL (2026-11-27): the phone's own label says it is not built (sky, tree, terrain, a car, a
    # person); or a picture saw it from further than BUILT_MAX_M
    veto_lab = (BK != 10) & np.isin(BL, NOT_BUILT)
    veto_far = np.isfinite(BR) & (BR > BUILT_MAX_M)
    bok = ~veto_lab & ~veto_far
    bstat = {}
    bci, bcj = np.floor(BE / CELL).astype(int) - i0, np.floor(BN / CELL).astype(int) - j0
    bin_ = (bci >= 0) & (bcj >= 0) & (bci < W) & (bcj < H)
    bkey = np.where(bin_, bcj * W + bci, 0)

    def bgrid(m):
        return np.bincount(bkey[m & bin_], minlength=W * H).reshape(H, W)
    ground_all = ground_any = np.bincount(key, minlength=W * H).reshape(H, W)
    if "ground-by-name" in STUDY:
        # A WALL'S OWN FOOT IS NO GROUND (2026-12-25, docs/TWIN-TUNING.md 6.73): every cell at the ground's height was counted as "the ground was seen here", a cell the labellers call a building among them. A wall seen from
        # 20 to 35 ft leaks along its line of sight, and its foot then speaks for open ground against the wall itself and as far as 15 ft into the house. Such a cell is still a look at the place (looked, below), and no more.
        nb_g = named_built(L, Ad); ground_all = np.bincount(key[~nb_g], minlength=W * H).reshape(H, W)
        STUDY_SAID.append(f"STUDY THE GROUND BY ITS NAME (ground-by-name): {int(nb_g.sum()):,} of {len(key):,} cells at the ground's height are named a building's, no word for ground; the ground seen on {int((ground_any >= MIN_PTS).sum() * (CELL * FT) ** 2):,} sq ft before, "
                          f"{int((ground_all >= MIN_PTS).sum() * (CELL * FT) ** 2):,} now.")

    # ARCORE'S SURFACES, ON THE SQUARES (bridge 10): a wall's line, a floor's or a ceiling's outline, for each walk
    cxs, cys = (np.arange(W) + i0 + 0.5) * CELL, (np.arange(H) + j0 + 0.5) * CELL
    pstat = {"walls": 0, "walls kept": 0, "floors": 0, "floors kept": 0, "ceilings": 0}

    def plane_masks(q):
        wl, fl_, ce = [], [], []
        for of_, (kind_, pe, pn, ph) in enumerate(Ps[q]):
            if kind_ == 2:
                # a wall: the line along its outline's long axis on the ground, if it stands half a metre or more
                if ph.max() < 0.5 or ph.max() - ph.min() < 0.5:
                    continue
                xy = np.stack([pe, pn], 1); mu = xy.mean(0)
                w_, v_ = np.linalg.eigh(np.cov((xy - mu).T)) if len(xy) > 2 else (None, None)
                if v_ is None:
                    continue
                ax = v_[:, np.argmax(w_)]; t_ = (xy - mu) @ ax
                if t_.max() - t_.min() < 0.6:
                    continue
                ts = np.arange(t_.min(), t_.max(), CELL / 3)
                c_ = np.floor((mu[0] + ts * ax[0]) / CELL).astype(int) - i0; r_ = np.floor((mu[1] + ts * ax[1]) / CELL).astype(int) - j0
                ok_ = (c_ >= 0) & (r_ >= 0) & (c_ < W) & (r_ < H)
                m_ = np.zeros((H, W), bool); m_[r_[ok_], c_[ok_]] = True
                wl.append((m_, float(ph.max())))
                if "seen-tops" in STUDY:       # its outline's own upper edge over each square, not its highest corner all along it
                    a_, b_, ha_, hb_ = t_, np.roll(t_, -1), ph, np.roll(ph, -1); with_ = np.where(np.abs(b_ - a_) < 1e-9, 1e-9, b_ - a_)
                    on_ = (ts[:, None] >= np.minimum(a_, b_) - 1e-9) & (ts[:, None] <= np.maximum(a_, b_) + 1e-9)
                    up_ = np.where(on_, ha_ + np.clip((ts[:, None] - a_) / with_, 0, 1) * (hb_ - ha_), 0.0).max(1); WALL_UP[id(m_)] = (r_[ok_], c_[ok_], up_[ok_])
            elif kind_ in (0, 1):
                hm = float(np.median(ph))
                if (kind_ == 0 and not (0.15 < hm < 1.8)) or (kind_ == 1 and hm < 1.8):
                    continue
                c0, c1 = max(0, int(np.floor(pe.min() / CELL)) - i0), min(W, int(np.floor(pe.max() / CELL)) - i0 + 1)
                r0, r1 = max(0, int(np.floor(pn.min() / CELL)) - j0), min(H, int(np.floor(pn.max() / CELL)) - j0 + 1)
                if c1 <= c0 or r1 <= r0:
                    continue
                gx, gy = np.meshgrid(cxs[c0:c1], cys[r0:r1])
                ins = inside([np.stack([pe, pn], 1)], gx.ravel(), gy.ravel()).reshape(gy.shape)
                if ins.sum() * SQ < (16 if kind_ == 0 else 8):
                    continue     # a table, a car's hood: a deck or a porch's floor is bigger
                m_ = np.zeros((H, W), bool); m_[r0:r1, c0:c1] = ins
                (fl_ if kind_ == 0 else ce).append((m_, hm))
                if kind_ == 0:
                    FLOOR_OF[q].append((Py[q][of_], Pn[q][of_]))      # (deck-why, deck-own: the plane's own level, and how level)
                if kind_ == 1:
                    CEIL_OF[q].append((m_, Py[q][of_]))      # (ceil-agree, ceil-asked: the plane's own level)
        return wl, fl_, ce
    WALL_UP = {}                               # (seen-tops) by wall plane: its squares and how high its outline goes over each
    CEIL_OF, FLOOR_OF = [[] for _ in Ps], [[] for _ in Ps]
    PM = [plane_masks(q) for q in range(len(Ps))]
    plane_top, plane_floor = np.zeros((H, W)), np.zeros((H, W))   # m over the ground: a wall plane's top, a floor plane's height
    plane_up = np.zeros((H, W))                # (seen-tops) as plane_top, by the outline's edge over the square

    def sq_stats(m):
        """Per square, of the cells m: how many, their heights' 10th, 50th and 90th percentiles, how many sources."""
        n = np.zeros(H * W); p10 = np.zeros(H * W); p50 = np.zeros(H * W); p90 = np.zeros(H * W); ns = np.zeros(H * W)
        m = m & bin_
        if m.any():
            kk, hh, ss = bkey[m], BH[m], BS[m]
            o_ = np.lexsort((hh, kk)); kk, hh, ss = kk[o_], hh[o_], ss[o_]
            br_ = np.flatnonzero(np.r_[True, np.diff(kk) != 0]); en_ = np.r_[br_[1:], len(kk)]
            cnt = en_ - br_
            q_ = lambda f: hh[br_ + np.minimum(cnt - 1, np.floor(f * (cnt - 1) + 0.5).astype(int))]
            n[kk[br_]], p10[kk[br_]], p50[kk[br_]], p90[kk[br_]] = cnt, q_(0.1), q_(0.5), q_(0.9)
            u_ = np.unique(kk * 10000000 + ss)
            ns += np.bincount((u_ // 10000000).astype(np.int64), minlength=H * W)
        return n.reshape(H, W), p10.reshape(H, W), p50.reshape(H, W), p90.reshape(H, W), ns.reshape(H, W)

    def deck_by_label(c, n):
        """--deck-label: squares whose built cells are mostly a floor's, off the ground (none without the flag)."""
        if not DECK_BY_LABEL:
            return np.zeros(n.shape, bool)
        nf, f10, p50f, f90, nsf = sq_stats(c & (BK == 9))
        ok_ = (nf >= MIN_PTS) & (nf >= DECK_LABEL_SHARE * n) & (p50f >= DECK_M[0]) & (nsf >= 2)
        # NOT BOARDS: A DECK SEEN THROUGH A BARE SHRUB (2026-12-01; the owner: "grass, brick patio, leaf-off shrubs, and
        # dormant/died-back plants... this area has all of those things on the perimeter"): the labeller names the deck
        # or the stairs behind the branches and the depth stops on the branches, so the "floor" cells hang at every
        # height over ground that is plainly seen. Where the ground cells are as many as the built cells or more AND the
        # floor cells' heights spread over 3 ft, the label alone makes no deck (138 sq ft of the nine walks' 1,411).
        if "deck-label-asis" not in STUDY:
            thru_ = (ground_all >= np.maximum(MIN_PTS, n)) & (f90 - f10 >= 0.92)
            DECK_THRU[0] += int((ok_ & thru_).sum())
            ok_ = ok_ & ~thru_
        return ok_

    def built_of(sel, walks, say=None):
        # WHAT STANDS UP IS SOLID, WHAT LIES FLAT OFF THE GROUND IS A DECK (2026-11-27, after the owner's eyes on the first
        # map): by the shape of the cells over a square, not the label's word between "wall" and "floor" (most of the
        # large deck in the back was called solid): a wall's cells span its height, a deck's boards lie at one height.
        # And a square is built only on two sources or more (a picture, or a walk's kept points), as for the far specks.
        c = sel & bok & np.isin(BK, (8, 9)) & (BH > 0.15) & (BH <= STRUCT_TOP_M)
        n, p10, p50, p90, ns = sq_stats(c)
        enough = (n >= MIN_PTS) & (2 * n >= ground_all)
        ld = deck_by_label(c, n) & enough
        stands0 = enough & (p90 - p10 >= STAND_M) & (p90 >= STAND_TOP_M) & ~ld
        stands = stands0 & (ns >= 2)
        # a wall's smear: a square beside a wall with a fifth or less of the cells of the densest square within 2 ft
        halo = smear_of(stands, n, HALO_SHARE, THIN_ACROSS)
        solid = stands & ~halo
        # a small piece standing alone that does not reach a man's chest is not a wall (a pillar does)
        lab_s, ns_ = ndimage.label(solid, structure=np.ones((3, 3)))
        lone_low = np.zeros_like(solid)
        if ns_:
            sz_ = np.bincount(lab_s.ravel()); top_ = ndimage.maximum(p90, lab_s, index=np.arange(ns_ + 1))
            small_low = (sz_ * SQ <= GF.SPECK_SQFT) & (np.asarray(top_) < 1.2); small_low[0] = False
            lone_low = small_low[lab_s]
            solid = solid & ~lone_low
        flat0 = (enough & (p90 - p10 < FLAT_M) & (p50 >= DECK_M[0]) & (p50 <= DECK_M[1]) & ~stands0) | ld
        flat = flat0 & (ns >= 2)
        # flat pieces within 2 ft of each other are one deck (S4 of 10:44 pm Thu: 138 sq ft of 187 lying flat fell in
        # pieces under 16 sq ft: the boards are seen in patches between railings, chairs and the parts not looked at)
        lab_f, nf_ = ndimage.label(ndimage.binary_dilation(flat, structure=np.ones((3, 3))) if flat.any() else flat, structure=np.ones((3, 3)))
        deck = flat
        if nf_:
            szf = np.bincount(lab_f[flat], minlength=nf_ + 1); bigf = szf * SQ >= DECK_MIN_SQFT; bigf[0] = False
            deck = flat & bigf[lab_f]
        if say is not None:
            say.update({"one source": int(((stands0 | flat0) & (ns < 2)).sum()), "smear": int(halo.sum()), "low lone": int(lone_low.sum()),
                        "small flat": int((flat & ~deck).sum()), "flat": int(flat.sum())})
        fl = bgrid(c & (BK == 9))
        rf = bgrid(sel & bok & (BK == 10) & (BH > 1.8))
        # a wall ARCore found, along a built thing the labels saw for 30% of its length or more, is a wall all along:
        # the gaps between what the labels saw filled (a fence's plane, with no building seen along it, is not)
        near1 = ndimage.binary_dilation(solid, structure=np.ones((3, 3)), iterations=1) if solid.any() else solid
        add_w = np.zeros_like(solid)
        for q in walks:
            for m_, top_ in PM[q][0]:
                pstat["walls"] += 1
                if (m_ & near1).sum() >= 0.3 * m_.sum():
                    add_w |= m_; pstat["walls kept"] += 1
                    plane_top[m_] = np.maximum(plane_top[m_], top_)
                    if id(m_) in WALL_UP:
                        r_, c_, up_ = WALL_UP[id(m_)]; np.maximum.at(plane_up, (r_, c_), up_)
        solid = solid | add_w
        # a floor ARCore found off the ground, where the labels saw a floor or the cells lie flat on a fifth of it or more, is a floor all over
        # ... but only within FLOOR_FILL_FT of where it was seen so (2026-11-28: the owner's big walk, the first with the
        # planes fix, brought 69 floors; a deck's outline ran some 15 ft past the deck, "stretched WAY outside of where
        # they really are"): ARCore grows a plane past what it saw, and a plane placed by a drifting walk lies off
        ev_f = (fl > 0) | flat0
        near_ev = ndimage.binary_dilation(ev_f, structure=np.ones((3, 3)), iterations=max(1, int(round(FLOOR_FILL_FT / (CELL * FT))))) if ev_f.any() else ev_f
        add_f = np.zeros_like(solid); laid_ = []
        for q in walks:
            for of_, (m_, top_) in enumerate(PM[q][1]):
                pstat["floors"] += 1
                if ((ev_f & m_).sum() >= 0.2 * m_.sum()):
                    add_f |= m_ & near_ev; pstat["floors kept"] += 1
                    plane_floor[m_ & near_ev] = top_; laid_.append((q, of_, m_ & near_ev))
        if say is not None:
            say.update({"_floors": laid_, "_flat": flat, "_flat0": flat0, "_flat0s": flat0 & ~ld, "_ld": ld, "_ev": ev_f, "_lone_low": lone_low})      # (deck-why, deck-own; small-why, small-seen)
            say["_lay"] = deck      # (deck-under: the boards by the walks' own cells alone, before any plane)
            say.update({"deck by floor planes": int((add_f & ~deck & ~solid).sum()), "deck by label": int((deck & ld).sum()), "deck by shape": int((deck & ~ld).sum())})
        deck = (deck | add_f) & ~solid
        if DECK_LET[0] is not None:      # (deck-own: a walk asked by itself, below, has no deck there either but where its own cells lie flat)
            deck = deck & (~DECK_LET[0] | flat)
        near_solid = ndimage.binary_dilation(solid, structure=np.ones((3, 3)), iterations=max(1, int(round(12 / (CELL * FT))))) if solid.any() else solid
        if "roof-by-look" in STUDY:
            near_solid = np.ones_like(solid)            # (a gazebo stands by itself: what a roof seen from under must show is asked below, roofs_seen)
        ceil = np.zeros_like(solid)
        for q in walks:
            for m_, _h in PM[q][2]:
                pstat["ceilings"] += 1; ceil |= m_
        roofed = ((rf >= MIN_PTS) | ceil) & near_solid
        if say is not None:
            say["_roofed"] = roofed      # (deck-under: the ceilings as they lie, before any is refused)
            say["_up"] = stands0 | add_w      # (deck-under, told only: something stands there, a smear, one source or a low lone thing among it)
            say.update({"_walls": solid, "_boards": deck, "_stands": stands | flat | add_w, "_named": rf >= MIN_PTS})
            say.update({"roofed by ceilings": int((ceil & near_solid & ~(rf >= MIN_PTS)).sum()), "roofed by labels": int(((rf >= MIN_PTS) & near_solid).sum())})
        return solid | roofed | (deck & roofed), deck & ~roofed, roofed
    solid_sq, deck_sq, roofed_sq = built_of(np.ones(len(BE), bool), range(len(Ps)), bstat)
    # A CEILING ASKED OF THE WALKS THEMSELVES (ceil-agree, ceil-asked, both off; square_looks.py; docs/TWIN-TUNING.md 6.101). ARCore's outline of a ceiling is believed whole: under the lidar's roof on one walk's word, elsewhere where two walks' lie over
    # each other, whatever their heights and however many others saw through the place. ceil-agree: two count together only where their own levels lie within a foot. ceil-asked: one goes where more ten-second spells went through it than stopped at it. The
    # walls a ceiling hid come back, the lidar's roof stays, and the map is as if no ceiling had been drawn there, no more
    looks_said, ceil_j = {}, None; LET_GO[0] = None
    if CEIL_WORDS & STUDY and (len(CLOUD_MAP) != len(Ps) or not any(len(w_["e"]) for w_ in CLOUD_MAP)):
        print(f"  WHAT THE WALKS SAW THROUGH ({', '.join(sorted(CEIL_WORDS & STUDY))}): not asked, no cells are kept (no --cloud): the map as it was.")
    elif CEIL_WORDS & STUDY:
        import square_looks as SQLK
        import time
        t_l = time.time(); lr_ = None
        if lidar_b is not None:      # (the squares under the lidar's roof or a foot off it, as roof_fp has them below: there one walk's ceiling is enough today, and ceil-agree asks nothing)
            lk_ = np.frombuffer(zlib.decompress(base64.b64decode(lidar_b["kinds"])), np.uint8).reshape(lidar_b["h"], lidar_b["w"]); y_, x_ = np.nonzero(lk_); y_, x_ = y_ + int(lidar_b["j0"]) - j0, x_ + int(lidar_b["i0"]) - i0
            in_l = (y_ >= 0) & (x_ >= 0) & (y_ < H) & (x_ < W); lr_ = np.zeros((H, W), bool); lr_[y_[in_l], x_[in_l]] = True; lr_ = ndimage.binary_dilation(lr_, structure=np.ones((3, 3)))
        if not any(w_.get("ask") for w_ in CLOUD_MAP):
            print("  WHAT THE WALKS SAW THROUGH: no picture's depth is kept (the word asked-share), so nobody looked: ceil-asked lets go of nothing.")
        gone_, ceil_j, looks_said = SQLK.ceilings(CLOUD_MAP, CEIL_OF, roofed_sq & ~bstat["_named"], bstat["_walls"], lr_, i0, j0, W, H, CELL, CEIL_WORDS & STUDY); print(f"     {time.time() - t_l:.1f} s for what the walks SAW THROUGH ({', '.join(sorted(CEIL_WORDS & STUDY))}).")
        ceil_was = roofed_sq; roofed_sq = roofed_sq & ~gone_; solid_sq = bstat["_walls"] | roofed_sq; deck_sq = bstat["_boards"] & ~roofed_sq; LET_GO[0] = gone_
        if lidar_b is None:
            looks_said.update(SQLK.judged(ceil_j, looks_said["ceil_asked"] & ~bstat["_walls"]))
    own_solid_sq = solid_sq & ~roofed_sq      # the walks' own walls, no lidar in them (kept for WALLS FIRST, below)
    if ceil_j is not None and LET_GO[0].any():      # (a ceiling let go of in part hid the whole wall under it: what is left of it would cut that wall into bits too small to keep, and open the house. So under a ceiling any of which goes the wall comes back whole; the squares left to the ceiling keep it)
        lab_g, _ = ndimage.label(looks_said["ceil_asked"], structure=np.ones((3, 3))); own_solid_sq = own_solid_sq | (bstat["_walls"] & np.isin(lab_g, np.unique(lab_g[LET_GO[0]])) & (lab_g > 0))
    own_up, own_floor = plane_up.copy(), plane_floor.copy()      # (seen-tops; built_of is asked again below a walk at a time, and adds planes this map did not take)
    # AN OPEN DECK BY A PLANE ALONE, ASKED OF THE WALKS' OWN CELLS (deck-why, deck-own; both off; deck_own.py; docs/TWIN-TUNING.md 6.106). One floor-named cell at any height is evidence enough for an outline of ARCore's, and the outline's height is never held against it. deck-own lets go of the
    # squares no cells bear. Nothing may turn solid for that: a square let go of is no deck and is still not filled, not a yard's to measure by, and beside a fence and a hot tub what it was (let_sq)
    small_j = None      # (small-why, small-seen: docs/TWIN-TUNING.md 6.110)
    if SMALL_WORDS and (lidar_b is None or "small-by-look" not in STUDY or "solid-as-lidar" in STUDY):
        print(f"  THE WALKS' OWN SMALL SOLIDS BY THEIR LOOKS (built things for the fused model; 6.110): NOT DONE, {'no lidar file is read, and without one no piece of the walks is asked for a size' if lidar_b is None else 'it wants small-by-look and not solid-as-lidar'}: the map is as without the word.")
    deck_j, let_sq = None, np.zeros((H, W), bool)
    if DECK_OWN_WORDS & STUDY:
        deck_j = __import__("deck_own").ask({**globals(), **locals()}, "deck-own" in STUDY)
        if deck_j is not None and "deck-own" in STUDY:
            DECK_LET[0] = deck_j["let"]; let_sq = DECK_LET[0] & (bstat["_boards"] if "roof-by-look" in STUDY else deck_sq); bstat["_boards"] = bstat["_boards"] & ~DECK_LET[0]; deck_sq = deck_sq & ~DECK_LET[0]
    OWN_STAND[0] = bstat["_stands"]
    # A ROOF SEEN FROM UNDER STANDS ON WHAT WAS SEEN OF IT (roof-by-look, 2026-12-25, docs/LIDAR-GATES.md row 5). It had to lie within 12 ft of a big solid, and
    # outside the lidar's roofs two walks had to agree; one refused took the walls and boards under it along. Now: under the lidar's roof, or where the
    # ceilings of two walks lie, as before; else within FLOOR_FILL_FT of squares two pictures or more named a roof from under; else a ceiling of ARCore's with
    # posts or boards of the walks' own under it. None where the walks saw through it. And the walls and boards under a roof, taken or not, are kept.
    # (one walk's strips of ceiling 12 ft out from the house, docs/SCAN-PLAN.md 113, had neither: no named cell, nothing under them.)
    def roofs_seen(roofs, lidar_roof):
        nr_, _r1, hr_, _r9, sr_ = sq_stats(bok & (BK == 10) & (BH > 1.8))
        ch_ = np.where(nr_ >= 1, hr_, 0.0); by_ = np.zeros((H, W), np.int32)
        for q in range(len(PM)):
            cq = np.zeros((H, W), bool)
            for m_, h_ in PM[q][2]:
                cq |= m_; ch_ = np.where(m_ & (ch_ == 0), h_, ch_)
            by_ += cq
        out_ = roofs & ~lidar_roof
        named_ = (nr_ >= MIN_PTS) & (sr_ >= 2)
        named_ = ndimage.binary_dilation(named_, structure=np.ones((3, 3)), iterations=max(1, int(round(FLOOR_FILL_FT / (CELL * FT))))) if named_.any() else named_
        lab_, k_ = ndimage.label(out_, structure=np.ones((3, 3)))
        under_ = np.zeros(k_ + 1, bool); under_[np.unique(lab_[bstat["_walls"] | bstat["_boards"] | (DECK_LET[0] if DECK_LET[0] is not None else False)])] = True; under_[0] = False
        thru_ = np.zeros((H, W), bool)
        if CLOUD_MAP and out_.any():
            lr_ = sight_lines(CLOUD_MAP, i0, j0, W, H, np.where(out_, ch_, 0.0), np.where(bstat["_walls"], p90_all, 0.0))["roof"]
            thru_ = out_ & (lr_[0] >= DECK_SEEN) & (lr_[1] >= 2)
        keep_ = roofs & (lidar_roof | (by_ >= 2) | named_ | under_[lab_]) & ~thru_
        print(f"  A ROOF BY WHAT WAS SEEN OF IT (roof-by-look): under the lidar's roofs {int((roofs & lidar_roof).sum() * SQ):,} sq ft; outside them, taken {int((keep_ & out_).sum() * SQ):,} (two walks' ceilings {int((keep_ & out_ & (by_ >= 2)).sum() * SQ):,}, "
              f"named by two pictures or more {int((keep_ & out_ & named_).sum() * SQ):,}, posts or boards under it {int((keep_ & out_ & under_[lab_]).sum() * SQ):,}), not taken {int((out_ & ~keep_).sum() * SQ):,} (seen through {int(thru_.sum() * SQ):,}); walls and boards under them kept.")
        return keep_
    # HOW HIGH (for the fused model; the features session, 2026-11-27: "Without it a wall or shed has no top, and a deck
    # has no height for its boards"): a solid square's top is the highest built cell over it (or its wall plane's
    # top), a deck's boards the median height of the floor cells on it (or its floor plane's)
    _n, _p10, p50_all, p90_all, _ns = sq_stats(bok & np.isin(BK, (8, 9)) & (BH > 0.15) & (BH <= STRUCT_TOP_M))
    top_solid = np.maximum(p90_all, plane_top)
    top_deck = np.where(plane_floor > 0, plane_floor, p50_all)
    looked = (ground_any > 0) | (bgrid(np.ones(len(BE), bool)) > 0)
    if "roof-by-look" in STUDY:
        own_solid_sq, deck_sq = bstat["_walls"], bstat["_boards"]
        if lidar_b is None:
            roofed_sq = roofs_seen(roofed_sq, np.zeros((H, W), bool))
            solid_sq = own_solid_sq
    # THE LIDAR'S SHAPES, CHECKED (--lidar; 2026-11-27, the owner: "more of a broad 'lidar says there's a building here.
    # Yup there is, but the shape is a bit off' or 'it's a deck, not a building'"). Each lidar building and low
    # structure is a shape; the walks' cells say, shape by shape: confirmed, and where its walls stand (moved in or out
    # from the lidar's edge, a stretch at a time); a deck; a tree, not a structure; or not looked at (kept, walls 2 ft
    # in). The lidar is the second witness, so a wall on ONE source counts beside a lidar edge. Solid and open then come
    # from the shapes, and from the walks alone only in pieces of WALK_ONLY_SQFT or more away from any shape.
    not_built = np.zeros((H, W), bool)     # lidar built squares the walks say are not built (a tree read as one; where a tree touches)
    roof_out_n = roof_new_n = None
    roof_sq = np.zeros((H, W), bool)       # a roof over open air, seen from above: the eaves, a porch's roof (7 on the map)
    small_kept = np.zeros((H, W), bool)    # (small-by-look) the small pieces kept so
    deck_roofed = np.zeros((H, W), bool)   # (deck-by-look) boards under a roof the lidar has: a deck, roofed
    roof_seen = np.zeros((H, W), bool)     # of it, where a ceiling was seen from under (a porch's roof): still 4 for the fused model, docs/MAPS.md
    if lidar_b is None and "roof-by-look" in STUDY:
        roof_sq = roof_seen = roofed_sq & ~solid_sq      # (a map with no lidar: a gazebo is a roof over open air there too, not a solid block)
    if lidar_b is not None:
        from scipy.spatial import cKDTree
        lk_ = np.frombuffer(zlib.decompress(base64.b64decode(lidar_b["kinds"])), np.uint8).reshape(lidar_b["h"], lidar_b["w"])
        lt_ = np.frombuffer(zlib.decompress(base64.b64decode(lidar_b["tops"])), np.uint8).reshape(lidar_b["h"], lidar_b["w"])
        LK, LT = np.zeros((H, W), np.uint8), np.zeros((H, W))
        oi, oj = i0 - int(lidar_b["i0"]), j0 - int(lidar_b["j0"])
        ys_, xs_ = np.mgrid[0:H, 0:W]
        sy, sx = ys_ + oj, xs_ + oi
        inl = (sy >= 0) & (sx >= 0) & (sy < lidar_b["h"]) & (sx < lidar_b["w"])
        LK[inl] = lk_[sy[inl], sx[inl]]; LT[inl] = lt_[sy[inl], sx[inl]] / 10.0
        if "roof-by-look" in STUDY:
            roofed_sq = roofs_seen(roofed_sq, ndimage.binary_dilation(LK > 0, structure=np.ones((3, 3)), iterations=1) if (LK > 0).any() else LK > 0)
            solid_sq = own_solid_sq
        cw_ = bok & np.isin(BK, (8, 9)) & (BH > 0.15) & (BH <= STRUCT_TOP_M)
        nw, p10w, p50w, p90w, nsw = sq_stats(cw_)
        enough_w = (nw >= MIN_PTS) & (2 * nw >= ground_all)
        ld_w = deck_by_label(cw_, nw) & enough_w
        wall_w = enough_w & (p90w - p10w >= STAND_M) & (p90w >= STAND_TOP_M) & ~ld_w
        r_w = max(1, int(round(WALL_NEAR_FT / (CELL * FT))))
        wall_w0 = wall_w
        wall_w = dense_only(wall_w, nw, WALL_SHARE, r_w)
        sparse_n = int((wall_w0 & ~wall_w).sum())
        flat_w = (enough_w & (p90w - p10w < FLAT_M) & (p50w >= DECK_M[0]) & (p50w <= DECK_M[1]) & ~wall_w) | ld_w
        near_look = ndimage.binary_dilation(looked, structure=np.ones((3, 3)), iterations=3)
        ft_sq = CELL * FT
        l_solid, l_deck = np.zeros((H, W), bool), np.zeros((H, W), bool)
        l_top = np.zeros((H, W))
        # WHAT THE WALKS SAW THROUGH, of the lidar's built squares (sight_lines; the study words of docs/LIDAR-GATES.md). Beside it what the walks have there
        # themselves: their built squares, and where something stopped a look 1 to 6 ft up. No sight lines (no --cloud): nobody looked, and the lidar stays
        none_ = np.zeros((H, W), bool)
        see_low, see_roof, see_any, see_over, own_b, see_stop, gone_said = none_, none_, none_, none_, none_, none_, []
        opened = np.zeros((H, W), bool)        # lidar solid taken off for a look: the filling below may not put it back
        if LOOK_WORDS & STUDY and CLOUD_MAP:
            own_b = wall_w | flat_w | (plane_top > 0)
            sl_ = sight_lines(CLOUD_MAP, i0, j0, W, H, np.where(LK > 0, LT, 0.0), np.where(wall_w | (plane_top > 0), np.maximum(np.where(wall_w, p90w, 0), plane_top), 0.0))
            by_ = ndimage.binary_dilation(own_b, structure=np.ones((3, 3))) if own_b.any() else own_b
            ro_ = ndimage.binary_dilation(own_b | roofed_sq, structure=np.ones((3, 3))) if (own_b | roofed_sq).any() else own_b      # (a ceiling seen from under is a roof, and no wall)
            see_low, see_roof, see_over = ((sl_[k_][0] >= DECK_SEEN) & (sl_[k_][1] >= 2) for k_ in ("low", "roof", "over"))
            see_low, see_roof = see_low & ~by_, see_roof & ~ro_
            stop_ = np.zeros(H * W, np.int64)
            for w_ in CLOUD_MAP:
                if w_.get("out"):
                    continue                   # (what stopped a walk out of place stands somewhere else)
                m_ = np.isin(w_["kind"], (2, 6, 7, 8, 9, 10)) & (w_["h"] > 0.3) & (w_["h"] <= 1.8) & (w_["q"] >= 1) & (w_["used"] != 4)
                c_, r_ = np.floor(w_["e"][m_] / CELL).astype(np.int64) - i0, np.floor(w_["n"][m_] / CELL).astype(np.int64) - j0
                k_ = (c_ >= 0) & (r_ >= 0) & (c_ < W) & (r_ < H); stop_ += np.bincount(r_[k_] * W + c_[k_], minlength=H * W)
            see_stop = stop_.reshape(H, W) >= MIN_PTS; see_any = sl_["any"] | see_stop
        # plant seen INSIDE what the lidar calls a building, under its top: standing there, and higher than 6 ft (a tree is there and no roof). A crown wholly
        # over the top says nothing of what is under it
        plant_in, plant_up = np.zeros((H, W), bool), np.zeros((H, W), bool)
        if {"tree-by-look", "solid-seen", "solid-seen-squares"} & STUDY:
            pc = float((plants or {}).get("cellM") or CELL)
            for bi, bj, blo, bhi in (plants or {}).get("boxes") or []:
                c_, r_ = int(np.floor((bi + 0.5) * pc / CELL)) - i0, int(np.floor((bj + 0.5) * pc / CELL)) - j0
                if 0 <= c_ < W and 0 <= r_ < H and LK[r_, c_] and blo / 10 < LT[r_, c_] - 0.3:
                    plant_in[r_, c_] |= bhi / 10 > 0.6; plant_up[r_, c_] |= bhi / 10 > min(1.8, LT[r_, c_] - 0.3)
        l_roof = np.zeros((H, W), bool)        # THE ROOF FROM ABOVE: each building's lidar outline (its eaves), moved out with its walls, less what a tree or a deck took
        claimed = np.zeros((H, W), bool)       # a shape's footprint and the band round it: no walls of the walks' own there
        claimed_fp = np.zeros((H, W), bool)    # the footprints alone: no deck of the walks' own there (a deck beside a house is in its band)
        deck_part = 0
        tops_low = 0
        named_w = np.zeros((H, W), bool)       # (deck-by-look) squares whose built cells are named boards, steps or railings for the most part
        if "deck-by-look" in STUDY:
            nf_w = sq_stats(cw_ & (BK == 9))[0]; named_w = (nf_w >= MIN_PTS) & (nf_w >= DECK_LABEL_SHARE * nw)
        deck_ground = [0, 0]                   # squares of the lidar's deck shapes where the walks saw the ground and no boards; their footprints
        new_add = 0
        adds_info = []                         # (facing, edge squares, ft out, walks, beside boards lying flat)
        align_rows = {}                        # walk -> [(outward directions, how far its walls sit out from the others')]
        wall_q = []                            # each walk's own walls
        plane_q = []                           # each walk's ARCore wall planes (app 1.28): one smooth surface, not scattered cells
        for q in range(len(Bs)):
            nq_, p10q, _p50q, p90q, _nsq = sq_stats(cw_ & (BW == q))
            pq_ = np.zeros((H, W), bool)
            for m_, _top in (PM[q][0] if q < len(PM) else []):
                pq_ |= m_
            plane_q.append(pq_)
            if q < len(LOOSE_OF) and LOOSE_OF[q]:
                nq_ = np.zeros_like(nq_)       # (a walk out of place moves no edge and is no second walk to agree with: its cells were put on another's)
            wall_q.append(dense_only((nq_ >= MIN_PTS) & (p90q - p10q >= STAND_M) & (p90q >= STAND_TOP_M), nq_, WALL_SHARE, r_w) | pq_)
        plane_all = np.zeros((H, W), bool)
        for pq_ in plane_q:
            plane_all |= pq_
        n_plane_edges = 0
        shapes_info = []                       # (lidar kind, footprint, its corner, the verdict) for the yard labels' study
        verdict = {"confirmed": [], "deck": 0, "tree": 0, "unseen": 0, "nothing": 0}
        offs_all, trimmed_tree, moved_in, moved_out = [], 0, 0, 0
        band_sq = int(np.ceil(LIDAR_BAND_FT / ft_sq))
        for lk_kind in (1, 4):
            lab_l, nl_ = ndimage.label(LK == lk_kind, structure=np.ones((3, 3)))
            for o, sl in enumerate(ndimage.find_objects(lab_l), start=1):
                if sl is None:
                    continue
                y0, y1 = max(0, sl[0].start - band_sq - 1), min(H, sl[0].stop + band_sq + 1)
                x0, x1 = max(0, sl[1].start - band_sq - 1), min(W, sl[1].stop + band_sq + 1)
                fp = lab_l[y0:y1, x0:x1] == o
                if fp.sum() * SQ < 4:
                    continue
                d_in, d_out = ndimage.distance_transform_edt(fp), ndimage.distance_transform_edt(~fp)
                sd = np.where(fp, d_in - 0.5, -(d_out - 0.5)) * ft_sq          # ft, + inside the lidar's edge
                band = np.abs(sd) <= LIDAR_BAND_FT
                walls = (wall_w[y0:y1, x0:x1] | plane_all[y0:y1, x0:x1]) & band
                is_plane = plane_all[y0:y1, x0:x1]
                edge = fp & (d_in <= 1)
                ey, ex = np.nonzero(edge)
                seen_e = near_look[y0:y1, x0:x1][edge]
                seen_share = seen_e.mean() if len(seen_e) else 0.0
                top_o = float(np.median(LT[y0:y1, x0:x1][fp])) if fp.any() else 0.0
                flat_l = flat_w[y0:y1, x0:x1] & (fp | band)
                looked_fp = (near_look[y0:y1, x0:x1] & fp).sum()
                # a deck: a low shape whose boards lie flat over a good share of what the walks looked at of it
                if top_o <= DECK_TOP_M and looked_fp and (flat_l & fp).sum() >= DECK_SHARE * looked_fp and (flat_l & fp).sum() > (walls & fp).sum():
                    # NOT THE WHOLE OF THE LIDAR'S FOOTPRINT (2026-12-01; the owner, of deck blocks where there is "grass,
                    # brick patio, leaf-off shrubs, and dormant/died-back plants... this area has all of those things on
                    # the perimeter": the deck's stairs, the covered deck, the hot tub, the house): the lidar's low shape
                    # runs over what lies between the things it joins, and a shape judged a deck was made deck all over.
                    # Where the walks saw the GROUND (ground cells, and more of them than built cells off the ground) and
                    # no boards within 2 squares, the footprint is not deck; where they saw neither, it stays the lidar's.
                    dk_ = fp | flat_l
                    rest_ = np.zeros_like(fp)
                    if "deck-by-look" in STUDY:          # ... NOR WHERE NO BOARDS WERE SEEN NEAR (row 10): there it stays what the lidar has
                        r3_ = ndimage.binary_dilation(flat_l, structure=np.ones((3, 3)), iterations=max(1, int(round(FLOOR_FILL_FT / ft_sq))))
                        rest_ = fp & ~r3_
                        dk_ = (fp & r3_) | flat_l
                    if "deck-as-lidar" not in STUDY:
                        ga_ = ground_all[y0:y1, x0:x1]
                        brd_ = flat_w[y0:y1, x0:x1]
                        brd_ = ndimage.binary_dilation(brd_, structure=np.ones((3, 3)), iterations=2) if brd_.any() else brd_
                        og_ = fp & (ga_ >= MIN_PTS) & (ga_ > nw[y0:y1, x0:x1]) & ~brd_
                        dk_ = dk_ & ~og_
                        rest_ = rest_ & ~og_
                        deck_ground[0] += int(og_.sum()); deck_ground[1] += int(fp.sum())
                    sub = l_deck[y0:y1, x0:x1]; sub |= dk_
                    l_top[y0:y1, x0:x1] = np.where(dk_, np.where(p50w[y0:y1, x0:x1] > 0, p50w[y0:y1, x0:x1], LT[y0:y1, x0:x1]), l_top[y0:y1, x0:x1])
                    if rest_.any():
                        sub = l_solid[y0:y1, x0:x1]; sub |= rest_
                        sr_ = l_roof[y0:y1, x0:x1]; sr_ |= rest_
                        l_top[y0:y1, x0:x1] = np.where(rest_, LT[y0:y1, x0:x1], l_top[y0:y1, x0:x1])
                    claimed[y0:y1, x0:x1] |= fp | band
                    claimed_fp[y0:y1, x0:x1] |= fp | flat_l
                    verdict["deck"] += 1
                    shapes_info.append((lk_kind, fp, y0, x0, "a deck"))
                    continue
                # walls along the edge: each edge square takes the median offset of the walls within WALL_NEAR_FT ON ITS
                # OWN FACE (the owner's picture, SCAN-PLAN 91: at a step in a wall the walls of both faces were mixed and
                # the step rounded off, filled on one side and cut on the other): a wall belongs to the face of its
                # nearest edge square, and counts for an edge square whose outward direction is within 45 degrees of it
                gyy, gxx = np.gradient(sd)
                nrm = -np.stack([gxx, gyy], -1); nrm /= np.maximum(1e-9, np.linalg.norm(nrm, axis=-1, keepdims=True))   # outward, (east, north)
                ne_ = nrm[ey, ex]
                wy, wx = np.nonzero(walls)
                off = np.full(len(ey), np.nan); nwalks = np.zeros(len(ey), int); spread_q = np.full(len(ey), np.inf)
                offq = np.full((len(Bs), len(ey)), np.nan)
                if len(wy):
                    _, w_edge = cKDTree(np.c_[ey, ex].astype(float)).query(np.c_[wy, wx].astype(float))
                    w_face = ne_[w_edge]
                    w_bits = np.zeros(len(wy), np.int64)
                    for q in range(len(Bs)):
                        w_bits |= (wall_q[q][y0:y1, x0:x1][wy, wx] | plane_q[q][y0:y1, x0:x1][wy, wx]).astype(np.int64) << q
                    tw = cKDTree(np.c_[wy, wx].astype(float))
                    for q_, (yy, xx) in enumerate(zip(ey, ex)):
                        nb = np.asarray(tw.query_ball_point([yy, xx], WALL_NEAR_FT / ft_sq), int)
                        if len(nb):
                            nb = nb[(w_face[nb] @ ne_[q_]) > 0.7]
                        # an ARCore plane on this face says where the wall is better than the cells do: it alone, if there
                        by_plane = False
                        if len(nb) and is_plane[wy[nb], wx[nb]].sum() >= 2:
                            nb = nb[is_plane[wy[nb], wx[nb]]]
                            n_plane_edges += 1; by_plane = True
                        if len(nb) >= 2:
                            off[q_] = float(np.median(sd[wy[nb], wx[nb]])) if by_plane else wmedian(sd[wy[nb], wx[nb]], np.maximum(1.0, nw[y0:y1, x0:x1][wy[nb], wx[nb]]))
                            bits = int(np.bitwise_or.reduce(w_bits[nb]))
                            nwalks[q_] = bin(bits).count("1")
                            for q in range(len(Bs)):
                                mq = nb[(w_bits[nb] >> q) & 1 == 1]
                                if len(mq) >= 2:
                                    offq[q, q_] = float(np.median(sd[wy[mq], wx[mq]]))
                            fq = offq[:, q_][np.isfinite(offq[:, q_])]
                            if len(fq) >= 2:
                                spread_q[q_] = float(fq.max() - fq.min())
                has = np.isfinite(off)
                wall_share = has[seen_e].mean() if seen_e.any() else 0.0
                plants_here = plant_any[y0:y1, x0:x1] & fp
                treeish = plants_here.sum() >= 0.5 * fp.sum()
                if "tree-by-look" not in STUDY and seen_share >= SEEN_SHARE and wall_share < 0.05 and looked_fp and treeish:
                    verdict["tree"] += 1          # seen round, no wall anywhere, and a plant over most of it: a tree
                    shapes_info.append((lk_kind, fp, y0, x0, "a tree"))
                    claimed[y0:y1, x0:x1] |= fp
                    claimed_fp[y0:y1, x0:x1] |= fp
                    nb_ = not_built[y0:y1, x0:x1]; nb_ |= fp
                    continue
                default = WALL_INSET_FT if lk_kind == 1 else 0.0
                # ONE OFFSET A FACE (S4 run 46051580289: the walks sit within 0.4 ft of each other, but each walk's walls
                # scatter about 1 ft on a face, and a stretch of 4 ft followed the scatter: the owner's "chaotic", the
                # bulges and the false hole). A face is a run of edge squares facing the same way (eight ways); it takes
                # the median of every wall offset found along it, unless two walks agree on more than a foot out there
                # (an addition: kept to its own stretch)
                if has.any():
                    ang = (np.round(np.arctan2(ne_[:, 1], ne_[:, 0]) / (np.pi / 4)).astype(int)) % 8
                    face_id = np.full(len(ey), -1)
                    nf = 0
                    for a_ in range(8):
                        sel = ang == a_
                        if not sel.any():
                            continue
                        mk = np.zeros(fp.shape, bool); mk[ey[sel], ex[sel]] = True
                        lab_e, n_e = ndimage.label(mk, structure=np.ones((3, 3)))
                        face_id[sel] = lab_e[ey[sel], ex[sel]] - 1 + nf
                        nf += n_e
                    keep_own = (off < -WALL_OUT_MAX_FT) & (nwalks >= 2) & (spread_q <= ADD_AGREE_FT)
                    for f_ in range(nf):
                        mf = face_id == f_
                        vf = mf & has & ~keep_own
                        if vf.sum() >= 2:
                            off[mf & ~keep_own] = float(np.median(off[vf]))
                            has = has | (mf & ~keep_own)
                if has.any():
                    te = cKDTree(np.c_[ey[has], ex[has]].astype(float))
                    for q_ in np.flatnonzero(~has):
                        nb = te.query_ball_point([ey[q_], ex[q_]], WALL_SPREAD_FT / ft_sq)
                        off[q_] = float(np.median(off[has][nb])) if nb else default
                else:
                    off[:] = default
                # OUT BY MORE THAN A FOOT only where two walks or more put the wall there and agree within ADD_AGREE_FT
                # (the owner: "we should be able to see if there's a genuine new addition to a building since the lidar
                # was flown")
                added = (off < -WALL_OUT_MAX_FT) & (nwalks >= 2) & (spread_q <= ADD_AGREE_FT)
                new_add += int(added.sum())
                if added.any():
                    # where each addition is, without saying where: which way its face looks, how long, how far out, by how many walks
                    ang_a = (np.round(np.arctan2(ne_[added, 1], ne_[added, 0]) / (np.pi / 4)).astype(int)) % 8
                    for a_ in np.unique(ang_a):
                        ka = np.flatnonzero(added)[ang_a == a_]
                        adds_info.append((["east", "northeast", "north", "northwest", "west", "southwest", "south", "southeast"][a_], len(ka),
                                          float(np.median(-off[ka])), int(nwalks[ka].max()), int(flat_w[y0:y1, x0:x1][ey[ka], ex[ka]].sum() + l_deck[y0:y1, x0:x1][ey[ka], ex[ka]].sum())))
                off = np.where(added, np.clip(off, -LIDAR_BAND_FT, WALL_IN_MAX_FT), np.clip(off, -WALL_OUT_MAX_FT, WALL_IN_MAX_FT))
                if wall_share >= CONFIRM_SHARE:
                    verdict["confirmed"].append(float(np.median(off[has])))
                    # EACH WALK'S WALLS AGAINST THE OTHERS' on the same face (the owner: "get the auto alignment and checks
                    # better so we fix the problem at the source"): a walk put d ft off moves its walls by d along each
                    # face's outward direction; the shift that best explains how far its walls sit from the others'
                    for q in range(len(Bs)):
                        with np.errstate(all="ignore"), __import__("warnings").catch_warnings():
                            __import__("warnings").simplefilter("ignore")
                            oth = np.nanmedian(np.where(np.arange(len(Bs))[:, None] == q, np.nan, offq), axis=0) if len(Bs) > 1 else np.full(len(ey), np.nan)
                        okq = np.isfinite(offq[q]) & np.isfinite(oth)
                        if okq.any():
                            align_rows.setdefault(q, []).append((ne_[okq], -(offq[q][okq] - oth[okq])))
                    shapes_info.append((lk_kind, fp, y0, x0, "confirmed"))
                    offs_all += list(off[has])
                elif seen_share >= SEEN_SHARE:
                    verdict["nothing"] += 1
                    shapes_info.append((lk_kind, fp, y0, x0, "looked round, no wall"))
                else:
                    verdict["unseen"] += 1
                    shapes_info.append((lk_kind, fp, y0, x0, "not looked at enough"))
                # the shape again: each square inside the line its nearest edge square's walls make
                cand = sd >= -LIDAR_BAND_FT
                cy_, cx_ = np.nonzero(cand)
                _, ne = cKDTree(np.c_[ey, ex].astype(float)).query(np.c_[cy_, cx_].astype(float))
                newfp = np.zeros_like(fp)
                newfp[cy_, cx_] = sd[cy_, cx_] >= off[ne] - 0.5 * ft_sq + WALL_IN
                # where a tree touches: an edge stretch with no wall seen, under a plant standing on the ground, is cut
                treecut = newfp & plant_ground[y0:y1, x0:x1] & ~ndimage.binary_dilation(walls, structure=np.ones((3, 3)), iterations=int(np.ceil(WALL_NEAR_FT / ft_sq)))
                tc_roof = treecut
                if "tree-by-look" in STUDY:             # ... only where the walks saw through there; and its roof only where they saw through that, or plant up in it (row 6)
                    treecut = treecut & see_low[y0:y1, x0:x1]
                    tc_roof = treecut & (see_roof | plant_up)[y0:y1, x0:x1]
                    sub = opened[y0:y1, x0:x1]; sub |= treecut
                newfp &= ~treecut
                nb_ = not_built[y0:y1, x0:x1]; nb_ |= tc_roof & fp
                trimmed_tree += int(treecut.sum())
                # A DECK INSIDE A SHAPE (S4 of 12:28 am Fri: the back deck was taken in by the house's shape and the band
                # round it, and no deck at all was left): boards lying flat over 16 sq ft or more of it, with the lidar's
                # top no more than 1.5 m over them (a railing; a porch's floor has its roof far over it) and no roof seen
                # from under, are a deck, not the building
                dp = newfp & flat_w[y0:y1, x0:x1] & (LT[y0:y1, x0:x1] - p50w[y0:y1, x0:x1] <= 1.5) & ~roofed_sq[y0:y1, x0:x1]
                if "deck-by-look" in STUDY:             # (row 10) with a roof over them too, where the cells are NAMED boards: a screened porch's floor, not a low piece of wall
                    dp = dp | (newfp & flat_w[y0:y1, x0:x1] & named_w[y0:y1, x0:x1])
                if dp.any():
                    lab_d, nd_ = ndimage.label(ndimage.binary_dilation(dp, structure=np.ones((3, 3))), structure=np.ones((3, 3)))
                    szd = np.bincount(lab_d[dp], minlength=nd_ + 1); bigd = szd * SQ >= DECK_MIN_SQFT; bigd[0] = False
                    dp = dp & bigd[lab_d]
                if dp.any():
                    newfp &= ~dp
                    sub = l_deck[y0:y1, x0:x1]; sub |= dp
                    l_top[y0:y1, x0:x1] = np.where(dp, p50w[y0:y1, x0:x1], l_top[y0:y1, x0:x1])
                    deck_part += int(dp.sum())
                moved_in += int((fp & ~newfp).sum()); moved_out += int((newfp & ~fp).sum())
                sub = l_solid[y0:y1, x0:x1]; sub |= newfp
                dp_open = dp & (LT[y0:y1, x0:x1] - p50w[y0:y1, x0:x1] <= 1.5) if "deck-by-look" in STUDY else dp      # (over the others the roof stays: a deck, roofed)
                sr_ = l_roof[y0:y1, x0:x1]; sr_ |= ((fp & ~tc_roof) | newfp) & ~dp_open
                sub = deck_roofed[y0:y1, x0:x1]; sub |= dp & ~dp_open
                l_top[y0:y1, x0:x1] = np.where(newfp, np.maximum(LT[y0:y1, x0:x1], np.where(walls, p90w[y0:y1, x0:x1], 0)), l_top[y0:y1, x0:x1])
                if "tops-by-look" in STUDY:             # (row 21) not the taller of the two where the walks saw past the wall's top edge under the lidar's: it ends where they saw it end
                    lo_ = newfp & walls & see_over[y0:y1, x0:x1] & (p90w[y0:y1, x0:x1] > 0)
                    l_top[y0:y1, x0:x1] = np.where(lo_, p90w[y0:y1, x0:x1], l_top[y0:y1, x0:x1]); tops_low += int(lo_.sum())
                claimed[y0:y1, x0:x1] |= newfp | band
                claimed_fp[y0:y1, x0:x1] |= newfp
        # WHAT THE LIDAR HAS AND THE WALKS SAW THROUGH (solid-seen, solid-seen-squares, tree-by-look; 2026-12-25, docs/LIDAR-GATES.md rows 2 and 6). A shed taken down since the flight
        # was built solid over the lawn the walks stood on, and a house under trees was no house because plant stands over it. Now by the look alone:
        #   - seen through, 1 to 6 ft up, on half or more of what was looked at in a shape, with next to nothing built of the walks' own on it: it is no
        #     building, and what was looked at of it is no wall. Where its ROOF was seen through too, or plant up in it, over half of that, it is gone
        #     (6). Where nobody looked so high it is a roof over open air (7): a carport is that, and its roof was not seen gone;
        #   - or a tree (tree-by-look): plant stands inside it, or it was seen through, on over half of what was looked at more than 3 squares in from its
        #     edge (half way in, of a small one), and a quarter or more of that inside was looked at: shrubs under a house's eaves hide its walls and stand 2-3 ft
        #     inside what the lidar has. Nothing built seen, and plant over half of it as before;
        #   - a wall the walks themselves saw stand there stays, however short a piece of it; and with what stays of a shape stay whatever beside it stopped a look and
        #     the next square: a house and its carport are one shape to the lidar, and the house's end wall, seen under the carport's roof, went with the air (made up);
        #   - of neither is a glance enough: a house that stands, looked at under one corner's eaves alone (16 of its 858 sq ft, made up), was seen through on all that
        #     was looked at and lost it. WHOLE_LOOK of the shape must have been looked at;
        #   - else, and only by the word solid-seen-squares, square by square: seen through is no wall (an eave, a porch), and no roof either where the roof was
        #     seen through there. A shape that stands loses squares at its edge to it, so it is no part of solid-seen (2026-12-25, the bench on both lots);
        #   - a square nobody looked at keeps what the lidar has.
        by_shape, by_square = {"solid-seen", "tree-by-look"} & STUDY, "solid-seen-squares" in STUDY
        if (by_shape or by_square) and CLOUD_MAP:
            n_gone = [0, 0, 0, 0, 0]           # shapes gone, of them trees; shapes with their roof left; squares gone; squares no longer wall under a roof
            n_sq = [0, 0, 0]                   # (solid-seen-squares) shapes that lost squares so; squares gone; squares no longer wall under a roof
            for lk_kind, fp, y0, x0, word in shapes_info:
                b_ = (slice(y0, y0 + fp.shape[0]), slice(x0, x0 + fp.shape[1]))
                had_ = fp & (l_solid[b_] | l_roof[b_])
                if word == "a deck" or not had_.any():
                    continue
                look_, low_ = see_any[b_] & fp, see_low[b_] & fp
                tree_ = (plant_any[b_] & fp).sum() >= 0.5 * fp.sum()
                bare_ = look_.any() and (own_b[b_] & fp).sum() <= 0.1 * look_.sum()
                whole = bare_ and low_.sum() >= 0.5 * look_.sum() and look_.sum() >= WHOLE_LOOK * fp.sum()
                if "tree-by-look" in STUDY and bare_ and tree_ and not whole:
                    dp_ = ndimage.distance_transform_edt(np.pad(fp, 1))[1:-1, 1:-1]; in_ = dp_ > min(3.0, dp_.max() / 2); tr_ = in_ & (low_ | plant_in[b_]); li_ = in_ & (look_ | plant_in[b_])
                    if li_.sum() >= max(4, 0.25 * in_.sum()) and tr_.sum() >= 0.5 * li_.sum():
                        whole = True; look_ = look_ | (plant_in[b_] & fp)
                whole = whole and ("solid-seen" in STUDY or ("tree-by-look" in STUDY and tree_))
                if whole:
                    part = ndimage.binary_closing(np.pad(look_, 3), structure=np.ones((3, 3)), iterations=2)[3:-3, 3:-3] & had_
                    three_ = np.ones((3, 3)); wall_ = part & (bstat["_walls"] | see_stop)[b_]; stay_ = had_ & ~part      # (what stays of the shape, the face of it that stopped a look, and a square more)
                    if stay_.any():
                        stay_ = ndimage.binary_dilation(ndimage.binary_propagation(stay_, structure=three_, mask=stay_ | wall_), structure=three_); part &= ~stay_
                    stands_ = part & bstat["_walls"][b_]; part &= ~stands_           # (a wall the walks saw there is no part of what they saw through)
                    up_ = ndimage.binary_dilation(see_roof[b_], structure=np.ones((3, 3))) | plant_up[b_]
                    roof_gone = part if (up_ & part).sum() >= 0.5 * part.sum() and (roofed_sq[b_] & part).sum() <= 0.1 * part.sum() else np.zeros_like(part)      # (a roof that stays keeps its edge: the lidar's stands a foot past it here and there)
                    if roof_gone is part:      # (the roof over it is gone: it is as high as it was seen)
                        l_top[b_] = np.where(stands_, top_solid[b_], l_top[b_])
                    n_gone[0] += int(roof_gone is part); n_gone[1] += int(roof_gone is part and tree_); n_gone[2] += int(roof_gone is not part)
                    n_gone[3] += int(roof_gone.sum()); n_gone[4] += int((part & ~roof_gone).sum())
                elif by_square:
                    part = low_ & had_; roof_gone = part & see_roof[b_]
                    n_sq[0] += int(part.any()); n_sq[1] += int(roof_gone.sum()); n_sq[2] += int((part & ~roof_gone).sum())
                else:
                    continue
                l_solid[b_] &= ~part; l_roof[b_] &= ~roof_gone; opened[b_] |= part; not_built[b_] |= roof_gone
            looked_ = f"of the lidar's {int((LK > 0).sum() * SQ):,} sq ft on the walks' squares {int((see_any & (LK > 0)).sum() * SQ):,} looked at 1-6 ft up, {int((see_low & (LK > 0)).sum() * SQ):,} seen through."
            if by_shape:
                print(f"  THE LIDAR'S BUILDINGS THE WALKS SAW THROUGH, WHOLE ({', '.join(sorted(by_shape))}): {n_gone[0]} shapes gone, {n_gone[1]} of them under plant; {n_gone[2]} seen through under a roof nobody saw gone (left as a roof); "
                      f"{int(n_gone[3] * SQ):,} sq ft not built here, {int(n_gone[4] * SQ):,} no wall under a roof that stays; " + looked_)
            if by_square:
                print(f"  THE LIDAR'S BUILDINGS THE WALKS SAW THROUGH, A SQUARE AT A TIME (solid-seen-squares): {n_sq[0]} shapes lost squares so; {int(n_sq[1] * SQ):,} sq ft not built here, {int(n_sq[2] * SQ):,} no wall under a roof that stays; " + looked_)
        # what the walks alone saw, away from every lidar shape: decks as before; solid only in pieces of WALK_ONLY_SQFT or more
        # (small-by-look, row 7: or smaller, when seen well by themselves: seen_well)
        small_ok = lambda m_: np.zeros((H, W), bool)  # noqa: E731
        if "small-by-look" in STUDY:
            cams_ = {}
            for q, w_ in enumerate(CLOUD_MAP):
                if len(w_["e"]):
                    pc_, k_ = np.unique(w_["pic"].astype(np.int64), return_index=True)
                    cams_.update({int(q * 100000 + p_): (w_["ce"][i_] / CELL - i0 - 0.5, w_["cn"][i_] / CELL - j0 - 0.5) for p_, i_ in zip(pc_, k_)})
            mc_ = cw_ & bin_
            small_ok = lambda m_: seen_well(m_, bkey[mc_], BS[mc_], BH[mc_], cams_)  # noqa: E731
            if SMALL_WORDS:      # (small-why, small-seen; docs/TWIN-TUNING.md 6.110: the same yes, or two walks' as well)
                small_j = __import__("small_seen").Small(CLOUD_MAP, len(Ps), bkey[mc_], BS[mc_], BH[mc_], cams_, seen_well, (i0, j0, W, H, CELL), SQ, "small-seen" in SMALL_WORDS); small_ok = small_j.ok
        w_solid = solid_sq & ~roofed_sq & ~claimed
        lab_w, nw_ = ndimage.label(w_solid, structure=np.ones((3, 3)))
        if nw_:
            szw = np.bincount(lab_w.ravel()); bigw = szw * SQ >= WALK_ONLY_SQFT; bigw[0] = False
            small_kept = small_ok(w_solid & ~bigw[lab_w])
            w_solid = bigw[lab_w] | small_kept
        w_deck = deck_sq & ~claimed_fp; let_sq = let_sq & ~claimed_fp      # (let_sq: deck-own, none without it)
        near_w = l_solid | w_solid if small_j is None else l_solid | w_solid & ~small_j.added()      # (small-seen: a low wall it adds is no reason to believe a ceiling within 12 ft of it)
        roofed_l = roofed_sq if "roof-by-look" in STUDY else roofed_sq & ndimage.binary_dilation(near_w, structure=np.ones((3, 3)), iterations=max(1, int(round(12 / ft_sq)))) if near_w.any() else np.zeros_like(roofed_sq)
        # UNDER A ROOF: WHERE THE LIDAR SAW ONE, OR WHERE TWO WALKS AGREE (2026-11-28: with the planes fix the owner's big
        # walk found 13 ceilings, and 1,564 sq ft became "under a roof", strips of solid up to 12 ft out from the house
        # where there is none; the owner: the roof over their covered deck is "only like 15'x15' at most"; and then:
        # "remember that we want to be able to correct/refine lidar shapes and add buildings that may have been built
        # since lidar was flown"). Under the roof the lidar saw from above (a foot of slack), one walk's ceiling is
        # enough; outside it, a roof the lidar does not have is taken where the ceilings of two walks or more lie, as an
        # edge moved out needs two walks agreeing: one drifting walk's misplaced plane is not a new roof.
        roof_fp = ndimage.binary_dilation(LK > 0, structure=np.ones((3, 3)), iterations=1) if (LK > 0).any() else (LK > 0)
        ceil_n = np.zeros((H, W), np.int32)
        for q in range(len(PM)):
            cq = np.zeros((H, W), bool)
            for m_, _h in PM[q][2]:
                cq |= m_
            ceil_n += cq
        outside = roofed_l & ~roof_fp & ~l_solid
        roof_out_n = int((outside & (ceil_n < 2)).sum()); roof_new_n = int((outside & (ceil_n >= 2)).sum())
        roofed_l = roofed_l & (roof_fp | (ceil_n >= 2)) if "roof-by-look" not in STUDY else roofed_l
        if ceil_j is not None:                 # (the judge of ceil-agree and ceil-asked is asked of what today's rule takes and nothing else has solid)
            any_ = l_solid | w_solid; near_ = ndimage.binary_dilation(any_, structure=np.ones((3, 3)), iterations=max(1, int(round(12 / ft_sq)))) if any_.any() else any_
            looks_said.update(SQLK.judged(ceil_j, ceil_was & near_ & (roof_fp | (ceil_n >= 2)) & ~any_ & ~own_solid_sq))
        top_solid = np.where(l_solid, l_top, top_solid)
        top_deck = np.where(l_deck, l_top, top_deck)
        # WALLS AND EAVES BOTH (2026-11-29, the owner: "we do want to map where the eaves are, and the walls"): SOLID is
        # where a building stands on the ground (its walls); the roof past the walls, the lidar's outline as the walks
        # moved it and the ceilings seen from under (a porch's roof), is its own kind over open air
        solid_sq = (l_solid | w_solid) & ~l_deck
        # THE WALKS' WALLS FIRST (2026-12-08, docs/SCAN-PLAN.md 185). The owner, of the second lot's outbuilding, which
        # the lidar has as scattered boxes under tree cover and metal roofs: "it still looks like building points are
        # being snapped to lidar... the building points are clustered along the bad lidar outlines... This is why I
        # don't want to be strictly tied to lidar." They were: above, solid comes from the lidar's shapes, a wall of
        # the walks' own may move an edge OUT by a foot at most (more only on two walks agreeing), and inside a shape's
        # 6 ft band the walks' own walls are not used at all ("claimed"); then a built point over 2 ft off every solid
        # square is called a plant (built-on-map-apply), so the true wall's points were thrown out for standing off a
        # bad outline. Now:
        #   - a wall the walks saw is solid WHEREVER it stands, a lidar shape near or not: the dense ones (a share of
        #     the densest wall near, on two sources), in pieces of WALK_ONLY_SQFT or more;
        #   - what lies between those walls and the lidar's pieces, never seen (no ground seen there), within
        #     WALLS_FILL_FT, is the inside of the building: filled (a building's inside is not seen from a yard);
        #   - where the walks did not look, the lidar's shape stays: it fills what the walk could not see, as agreed
        #     for the fused model. It is no longer what a wall is measured against.
        # The study word solid-as-lidar leaves the squares as they were, for the measure.
        if "solid-as-lidar" not in STUDY:
            own_w = own_solid_sq & dense_only(own_solid_sq, nw, WALL_SHARE, r_w) & ~l_deck
            lab_o, no_ = ndimage.label(own_w, structure=np.ones((3, 3)))
            if no_:
                szo = np.bincount(lab_o.ravel()); bigo = szo * SQ >= WALK_ONLY_SQFT; bigo[0] = False
                own_w = bigo[lab_o]
            # WHAT SMALL-BY-LOOK ADDS IS ADDED TO THIS AND TAKES NOTHING FROM IT (2026-12-25, the bench on the second lot: the small walls it puts are there, 68 of
            # 73 cells, but 29 of the 31 cells it emptied, 15 to 30 ft up, were wrong). A patch of wall seen 9 ft up in a tall house's never-seen inside stood in
            # that inside's stead, and was among the nine nearest that say how high the rest of it is: 25 ft of house sank to 9. So the building's inside is
            # filled, and as high, as if the small pieces were not there; one that stands in it keeps the taller of the two; between small pieces something is
            # filled only where nothing else stands within WALLS_FILL_FT
            base_ = (solid_sq & ~(small_kept & ~l_solid)) | own_w
            small_ = np.zeros((H, W), bool)
            if "small-by-look" in STUDY:
                # (row 7) a wall by ARCore's plane alone has no cells to be dense, but the plane was taken because the labels lay along it; and on a deck of the
                # LIDAR'S a wall stands all the same, but where the walks themselves saw boards there
                own_s = own_solid_sq & (dense_only(own_solid_sq, nw, WALL_SHARE, r_w) | (plane_top > 0)) & ~(l_deck & (flat_w | (sq_stats(cw_ & (BK == 9))[0] >= 0.5 * np.maximum(nw, 1))))
                lab_o, no_ = ndimage.label(own_s, structure=np.ones((3, 3)))
                if no_:
                    szo = np.bincount(lab_o.ravel()); bigo = szo * SQ >= WALK_ONLY_SQFT; bigo[0] = False
                    ok_o = small_ok(own_s & ~bigo[lab_o])
                    print(f"  THE WALKS' OWN SMALL SOLIDS (small-by-look): {int((own_s & ~bigo[lab_o]).sum() * SQ):,} sq ft in pieces under {WALK_ONLY_SQFT:.0f}, {int(ok_o.sum() * SQ):,} of it seen well by itself and kept; "
                          f"on a deck of the lidar's {int((own_s & l_deck).sum() * SQ):,}; by a wall plane alone {int((own_s & (nw < 1)).sum() * SQ):,}.")
                    own_w = own_w | bigo[lab_o] | ok_o; small_kept = small_kept | ok_o
                small_ = (solid_sq | own_w) & ~base_
            seen_ground = (ground_all >= MIN_PTS) & (ground_all > nw)
            r_fill = max(1, int(round(WALLS_FILL_FT / ft_sq)))
            yy_f, xx_f = np.ogrid[-r_fill:r_fill + 1, -r_fill:r_fill + 1]
            disc_ = (yy_f * yy_f + xx_f * xx_f) <= r_fill * r_fill
            pad_ = np.pad(base_, r_fill)
            closed_ = ndimage.binary_closing(pad_, structure=disc_)[r_fill:-r_fill, r_fill:-r_fill]
            fill_ = closed_ & ~base_ & ~seen_ground & ~l_deck & ~w_deck & ~plant_ground & ~opened & ~let_sq
            # A HOLE IN A BUILDING NOBODY SAW INTO IS BUILDING, the walks' walls beside it or not (2026-12-08: the first
            # run kept a fill only where it touched a wall the walks saw, 199 sq ft, and the lidar's scattered boxes
            # stayed scattered boxes: the owner saw no change). Still never where the ground was seen, a plant stands
            # or a deck lies.
            add_own = own_w & ~solid_sq
            own_top, top_solid = top_solid, fill_top(base_, top_solid, fill_, r_fill)
            was_ = small_                      # (small-seen, 6.110: what it adds is itself and no more: nothing is filled beside it, and what was filled there anyhow keeps its height)
            if small_j is not None:
                was_ = small_ & ~small_j.added(); small_ = small_ & ~(small_j.added() & fill_)
            if small_.any():                   # (small-by-look; the comment at base_)
                top_solid = np.where(small_, np.maximum(top_solid, own_top), top_solid)
                lone_ = ndimage.binary_closing(np.pad(was_, r_fill), structure=disc_)[r_fill:-r_fill, r_fill:-r_fill] & ~was_ & ~fill_ & ~seen_ground & ~l_deck & ~w_deck & ~plant_ground & ~opened & ~let_sq & ~roofed_sq      # (nor under a roof seen from under: a gazebo on its posts is open)
                lone_ = lone_ & ~ndimage.binary_dilation(base_, structure=disc_) if base_.any() else lone_
                top_solid = fill_top(was_, top_solid, lone_, r_fill)
                print(f"     Of the squares small-by-look adds ({int(small_.sum() * SQ):,} sq ft) {int((small_ & fill_).sum() * SQ):,} stand in the never-seen inside of a building, which keeps its height; {int(lone_.sum() * SQ):,} sq ft filled between small pieces with nothing else within {WALLS_FILL_FT} ft.")
                fill_ = fill_ | lone_
            solid_sq = (solid_sq | own_w | fill_) & ~l_deck if "small-by-look" not in STUDY else ((solid_sq | fill_) & ~l_deck) | own_w
            STUDY_SAID.append(f"STUDY THE WALKS' WALLS FIRST: solid from the lidar's shapes and the walks' lone pieces {int(base_.sum() * SQ - add_own.sum() * SQ):,} sq ft; the walks' own walls added where the lidar's shapes kept them out {int(add_own.sum() * SQ):,} sq ft "
                              f"({int((add_own & claimed).sum() * SQ):,} of it within {LIDAR_BAND_FT} ft of a lidar shape); never-seen squares between those walls and the lidar's pieces filled as the building's inside {int(fill_.sum() * SQ):,} sq ft (within {WALLS_FILL_FT} ft); SOLID now {int(solid_sq.sum() * SQ):,} sq ft.")
        if small_j is not None:
            small_j.end({**globals(), **locals()})
        # THE INSIDE OF A HOUSE BY ITS WALLS, WHATEVER ITS WIDTH (inside-by-walls; inside_walls.py has the rule and what it cannot tell). Nothing here is the lidar's: the outline is the walks' own walls,
        # and what they looked into stays open
        inside_sq, inside8 = np.zeros((H, W), bool), fill_ & solid_sq if "solid-as-lidar" not in STUDY else np.zeros((H, W), bool)
        if "inside-by-walls" in STUDY and CLOUD_MAP:
            import time
            import inside_walls as IW
            mine_ = own_w if "solid-as-lidar" not in STUDY else own_solid_sq & dense_only(own_solid_sq, nw, WALL_SHARE, r_w) & ~l_deck
            up_ = np.maximum(np.where(wall_w, p90w, 0), plane_top); all_up = np.maximum(up_, np.where(solid_sq, top_solid, 0))
            fence_ = np.zeros(H * W)                   # built cells a labeller names fence, 1 to 8 ft up
            for e_, n_, h_, i_ in YKC_MAP:
                c_, r_ = np.floor(e_ / CELL).astype(np.int64) - i0, np.floor(n_ / CELL).astype(np.int64) - j0
                k_ = np.isin(i_, list(YK_FENCE)) & (h_ > 0.3) & (h_ < 2.5) & (c_ >= 0) & (r_ >= 0) & (c_ < W) & (r_ < H); fence_ += np.bincount(r_[k_] * W + c_[k_], minlength=H * W)
            fence_ = fence_.reshape(H, W); fence_ = (fence_ >= MIN_PTS) & (fence_ >= 0.5 * nw)
            face_, sol_ = IW.faces(mine_, solid_sq & ~inside8, all_up, fence_, CELL); high_ = IW.tall(mine_ | (solid_sq & ~inside8), all_up, fence_)      # (what the closing filled is no wall)
            low_, seen_, t_in = np.zeros((H, W), bool), np.zeros((H, W), bool), time.time()
            if high_.any():
                # one pass of the walks' sight lines asks two things: what lies between the walls, under their height, was it looked into; and the walks' own lower things, did anybody look over them (a gate, a fence)
                far_, at_ = ndimage.distance_transform_edt(~high_, return_indices=True); ask_ = np.where((far_ <= 60 / ft_sq) & ~face_ & ~sol_, all_up[at_[0], at_[1]], 0.0)
                ask_ = np.where(mine_ & (up_ > 0) & (up_ < IW.FACE_M), IW.FACE_M + IW.END_M, ask_); seen_, over_ = IW.looked(CLOUD_MAP, i0, j0, W, H, ask_, up_, sight_lines, CELL)
                low_ = IW.low_things(mine_, up_, fence_, over_); face_, sol_ = IW.faces(mine_, solid_sq & ~inside8, all_up, fence_, CELL, low_)
            cams_, walked = [], np.zeros((H, W), bool)
            for w_ in CLOUD_MAP:
                if w_.get("out") or "ce" not in w_ or not len(w_["e"]):
                    continue                           # (a walk out of place saw it from somewhere else)
                cr_, cc_ = w_["cn"] / CELL - j0 - 0.5, w_["ce"] / CELL - i0 - 0.5; a_, b_ = np.round(cr_).astype(np.int64), np.round(cc_).astype(np.int64)
                k_ = (a_ >= 0) & (b_ >= 0) & (a_ < H) & (b_ < W); walked[a_[k_], b_[k_]] = True
                a_, b_ = np.floor(w_["n"] / CELL).astype(np.int64) - j0, np.floor(w_["e"] / CELL).astype(np.int64) - i0
                k_ = (w_["kind"] == 8) & (w_["q"] >= 1) & (w_["used"] != 4) & (w_["h"] > 0.5) & (a_ >= 0) & (b_ >= 0) & (a_ < H) & (b_ < W); k_ = np.flatnonzero(k_)
                k_ = k_[face_[a_[k_], b_[k_]]]; cams_.append((a_[k_], b_[k_], cr_[k_], cc_[k_]))
            if face_.any():
                seen_ |= walked | (ground_all >= MIN_PTS) | plant_ground | l_deck | w_deck | flat_w | roofed_sq | opened | let_sq
                if os.environ.get("INSIDE_DUMP"):          # (the bench: what this step was given, a layer at a time, for inside_why.py to say why a house stays open; nothing is changed by it)
                    part_ = {k_: IW.looked(CLOUD_MAP, i0, j0, W, H, ask_, up_, lambda *x_, g_=g_, **y_: sight_lines(*x_, **dict(y_, **g_)), CELL)[0] if high_.any() else np.zeros((H, W), bool)
                             for k_, g_ in (("to_ground", dict(sky_reach=0.0, things=0.0)), ("to_sky", dict(reach=0.0, things=0.0)), ("to_things", dict(reach=IW.THING_M, sky_reach=0.0)))}
                    np.savez_compressed(os.environ["INSIDE_DUMP"], i0=i0, j0=j0, own=mine_, up=up_.astype(np.float32), face=face_, solid=sol_, high=high_, low=low_, looks=nw.astype(np.int32), walked=walked, ground=ground_all >= MIN_PTS, plant=plant_ground,
                                        deck=l_deck | w_deck | flat_w, roofed=roofed_sq, opened=opened, **part_,
                                        gsq=key.astype(np.int64), gsrc=np.concatenate(Ss).astype(np.int64), grng=np.concatenate(Rs).astype(np.float32), glab=L, gade=Ad,
                                        names=np.array([w_["name"] for w_ in CLOUD_MAP]), out=np.array([float(w_.get("out") or 0) for w_ in CLOUD_MAP]),
                                        **{f"p{i_}": np.c_[w_["e"], w_["n"], w_["ce"], w_["cn"], w_["h"], w_["rng"], w_["kind"], w_["q"], w_["used"], w_["pic"] % 1_000_000][::4].astype(np.float32) for i_, w_ in enumerate(CLOUD_MAP) if "ce" in w_ and len(w_["e"])})
                off_ = erased_squares(edits, i0, j0, W, H)
                inside_sq, rings_, no_ = IW.fill(face_, sol_, seen_ & ~face_ & ~sol_, solid_sq | off_, CELL, tuple(np.concatenate(x_) for x_ in zip(*cams_)) if cams_ else None, low=low_)
                # AS HIGH AS THE WALLS ROUND IT WERE SEEN, the middle of the nine nearest: a built cell over STRUCT_TOP_M (13 ft) is never put down, so under a second storey the lid stands too low, and never
                # too high, unless a wall plane of ARCore's says how high the wall goes
                hs_ = []
                for m_, ring_, _g in rings_:
                    top_solid = np.where(m_, fill_top(ring_ & high_ if (ring_ & high_).any() else ring_, all_up, m_, r_w), top_solid); hs_.append(np.median(top_solid[m_]) * FT)
                solid_sq = solid_sq | inside_sq; big_ = np.sort(np.bincount(ndimage.label(inside_sq)[0].ravel())[1:])[::-1]
                STUDY_SAID.append(f"STUDY THE INSIDE OF A HOUSE BY ITS WALLS (inside-by-walls): {int(face_.sum() * SQ):,} sq ft of the walks' own walls stand as high as a house's, {int(low_.sum() * SQ):,} were seen to end lower (a gate, a fence: no outline crosses them); {int(inside_sq.sum() * SQ):,} sq ft nobody saw into, shut in by them, filled in {len(big_)} pieces"
                                  + (f" ({', '.join(f'{b_ * SQ:,.0f}' for b_ in big_[:6])}{' and more' if len(big_) > 6 else ''}), of their outlines at most {100 * max(g_['gap'] for _m, _r, g_ in rings_):.0f}% on no wall, {min(hs_):.0f} to {max(hs_):.0f} ft high as the walls were seen (over {STRUCT_TOP_M * FT:.0f} ft nothing built is put down)" if rings_ else "")
                                  + (f"; asked and left open, by why (a square may be asked more than once): " + ", ".join(f"{k_} {int(v_ * SQ):,}" for k_, v_ in sorted(no_.items(), key=lambda x_: -x_[1])) if no_ else "") + f". {time.time() - t_in:.0f} s.")
        roof_sq = (l_roof | roofed_l) & ~solid_sq
        roof_seen = roofed_l & roof_sq
        deck_sq = (l_deck | w_deck) & ~solid_sq
        if deck_ground[1]:
            STUDY_SAID.append(f"STUDY THE LIDAR'S DECK SHAPES: of their {int(deck_ground[1] * SQ):,} sq ft, {int(deck_ground[0] * SQ):,} where the walks saw the ground (more ground cells than built) and no boards within 2 ft, not called deck; "
                              f"open structure then {int(deck_sq.sum() * SQ):,} sq ft ({int(l_deck.sum() * SQ):,} from the lidar's shapes, {int((w_deck & deck_sq & ~l_deck).sum() * SQ):,} from the walks alone).")
        cf = verdict["confirmed"]
        if LOOK_WORDS & STUDY and not CLOUD_MAP:
            print("  WHAT THE WALKS SAW THROUGH: not asked (no --cloud, so no sight lines): nobody looked, and what the lidar has stays.")
        if "tops-by-look" in STUDY:
            print(f"  A WALL AS HIGH AS IT WAS SEEN (tops-by-look): {int(tops_low * SQ):,} sq ft of wall seen to end under the lidar's top, given the height it was seen to have.")
        yard_study(shapes_info, H, W, i0, j0, SQ)
        if align_rows:
            parts_ = []
            for q in sorted(align_rows):
                Nq = np.concatenate([a_[0] for a_ in align_rows[q]]); dq = np.concatenate([a_[1] for a_ in align_rows[q]])
                if len(dq) < 6 or np.linalg.matrix_rank(Nq) < 2:
                    parts_.append(f"walk {q + 1}: too few faces ({len(dq)} edge squares)")
                    continue
                sh, *_ = np.linalg.lstsq(Nq, dq, rcond=None)
                res_ = dq - Nq @ sh
                parts_.append(f"walk {q + 1}: {sh[0] * ft_sq:+.1f} ft east, {sh[1] * ft_sq:+.1f} ft north (from {len(dq):,} edge squares of walls; left over after the shift {np.sqrt(np.mean(res_ ** 2)) * ft_sq:.1f} ft)")
            print("  THE WALKS' WALLS AGAINST EACH OTHER (each walk's walls on a confirmed shape's faces against the other walks' walls on the same faces; the shift that best explains the gaps): " + "; ".join(parts_) + ".")
        print(f"  THE LIDAR'S SHAPES, CHECKED BY THE WALKS: {len(cf) + verdict['deck'] + verdict['tree'] + verdict['nothing'] + verdict['unseen']} shapes (buildings and low structures); "
              f"confirmed with their walls placed {len(cf)}" + (f" (the walls, by stretches, in the middle {np.median(offs_all):+.1f} ft from the lidar's edge, inward +, from {np.percentile(offs_all, 10):+.1f} to {np.percentile(offs_all, 90):+.1f})" if offs_all else "")
              + f"; a deck, not a building {verdict['deck']} (and decks inside a shape {int(deck_part * SQ):,} sq ft); a tree, not a structure {verdict['tree']}; looked round but no wall found {verdict['nothing']} (kept, walls asked {WALL_INSET_FT} ft in, drawn 1 ft in where they lie square to the grid); not looked at enough to judge {verdict['unseen']} (kept so).")
        print(f"     THE SHAPES MADE AGAIN: {int(moved_in * SQ):,} sq ft of the lidar's shapes outside their walls taken off, {int(moved_out * SQ):,} sq ft added where the walls stand outside the lidar's edge; "
              f"{int(trimmed_tree * SQ):,} sq ft cut where a tree touches and no wall was seen; edge squares moved out more than {WALL_OUT_MAX_FT} ft by two walks or more agreeing (an addition since the flight?) {new_add:,}; edge squares placed by ARCore's wall planes {n_plane_edges:,}; wall squares left out as noise beside a wall {1 / WALL_SHARE:.0f} times denser within {WALL_NEAR_FT} ft {sparse_n * SQ:,.0f} sq ft"
              + ("".join(f" [{f_}-facing, {n_} ft long, {o_:.1f} ft out, by {w_} walks, {b_} of its squares on boards lying flat]" for f_, n_, o_, w_, b_ in adds_info))
              + f". SOLID {int(solid_sq.sum() * SQ):,} sq ft ({int((l_solid & solid_sq).sum() * SQ):,} from the lidar's shapes, {int(w_solid.sum() * SQ):,} from the walks alone), "
              f"OPEN {int(deck_sq.sum() * SQ):,} sq ft ({int(l_deck.sum() * SQ):,} from the lidar's shapes, {int((w_deck & deck_sq & ~l_deck).sum() * SQ):,} from the walks alone).")
    if any(Ps):
        print(f"  ARCORE'S SURFACES: {pstat['walls']} walls, {pstat['walls kept']} of them along built things the labels saw (the rest, a fence or a hedge, left out); {pstat['floors']} floors off the ground of 16 sq ft or more, {pstat['floors kept']} where the labels saw a floor; {pstat['ceilings']} ceilings over 6 ft.")
    # NO BOARDS WHERE THE GROUND WAS SEEN THROUGH THEIR HEIGHT (2026-12-01, docs/SCAN-PLAN.md 148; the owner, of deck
    # squares that are "grass, brick patio, leaf-off shrubs, and dormant/died-back plants" with the deck's stairs, the
    # covered deck, the hot tub and the house only "on the perimeter"). A deck's boards hide the ground under them from
    # a camera above them: a sight line that ended on the ground and came down through the boards' height over a square
    # says there are none there (cloud_study.ground_through; DECK_SEEN lines from 2 pictures or more). Boards lying
    # flat by their SHAPE in the square are believed over it (a line through a railing's foot, a walk set a foot off).
    # It needs the 3D cells' cameras, so it speaks only when the together file is being made (--cloud).
    tilt_j = None
    let_sq = let_sq & ~solid_sq & ~deck_sq      # (deck-own: what would be open in the map without it)
    if CLOUD_MAP and (deck_sq | let_sq).any() and "deck-thru-asis" not in STUDY and any("ce" in w_ for w_ in CLOUD_MAP):
        import cloud_study as CS
        gl_, gp_ = CS.ground_through(CLOUD_MAP, i0, j0, W, H, CELL)
        lv_ = np.clip(np.round((top_deck - 0.3) / 0.15), 0, gl_.shape[0] - 1).astype(int)
        yy_, xx_ = np.mgrid[0:H, 0:W]
        thr_ = (gl_[lv_, yy_, xx_] >= DECK_SEEN) & (gp_[lv_, yy_, xx_] >= 2)
        nb_, p10b, p50b, p90b, _nsb = sq_stats(bok & np.isin(BK, (8, 9)) & (BH > 0.15) & (BH <= STRUCT_TOP_M))
        boards_ = (nb_ >= MIN_PTS) & (2 * nb_ >= ground_all) & (p90b - p10b < FLAT_M) & (p50b >= DECK_M[0]) & (p50b <= DECK_M[1])
        # ITS ONE WAY OF BEING WRONG: a walk that takes a deck's boards for its ground (the boards then ARE ground cells
        # at ground height, and lines to them cross the lidar's deck height over the deck). There the walk's ground
        # stands a deck's height over the yard beside it; a patio's does not (cloud_study.ground_step). A square whose
        # ground stands half the deck's top or more (and 8 in or more) over the yard within 10 ft is kept as boards.
        st_ = CS.ground_step(CLOUD_MAP, i0, j0, W, H, CELL, deck_sq | solid_sq | let_sq)
        raised_ = np.isfinite(st_) & (st_ >= np.maximum(0.2, 0.5 * top_deck))
        if "step-tilt" in STUDY:      # (off; docs/TWIN-TUNING.md 6.107: beside a house on a slope plain ground stands feet over the MIDDLE of the yard. Where the yard as it slopes says there is no step, and no cells of the walks' own made the boards, the square is spared no more)
            tilt_j = __import__("step_tilt").ask({**globals(), **locals()}); raised_ = raised_ & ~tilt_j["free"]
        boards_ = boards_ | raised_
        cut_ = deck_sq & thr_ & ~boards_
        kn_ = deck_sq & thr_ & np.isfinite(st_)
        # the same test on the solid squares, counted and not applied (a wall hides the ground behind it as boards do)
        ls_ = np.clip(np.round((np.minimum(top_solid, 1.8) - 0.3) / 0.15), 0, gl_.shape[0] - 1).astype(int)
        sol_ = solid_sq & (gl_[ls_, yy_, xx_] >= DECK_SEEN) & (gp_[ls_, yy_, xx_] >= 2)
        STUDY_SAID.append(f"STUDY NO BOARDS WHERE THE GROUND WAS SEEN THROUGH THEIR HEIGHT: of the {int(deck_sq.sum() * SQ):,} sq ft of open structure, the ground seen down through the boards' height "
                          f"({DECK_SEEN} lines or more, from 2 pictures or more) on {int((deck_sq & thr_).sum() * SQ):,}; boards lying flat by their shape there, kept, {int((deck_sq & thr_ & boards_ & ~raised_).sum() * SQ):,}; "
                          f"of the squares the ground was seen through, the walks' ground there against the yard's within 10 ft known on {int(kn_.sum() * SQ):,}: standing half the deck's top or more over it (boards taken for ground, kept) {int((deck_sq & thr_ & raised_).sum() * SQ):,}, "
                          f"in the middle {(np.median(st_[kn_]) * 39.37 if kn_.any() else 0):+.0f} in (10th-90th {(np.percentile(st_[kn_], 10) * 39.37 if kn_.any() else 0):+.0f} to {(np.percentile(st_[kn_], 90) * 39.37 if kn_.any() else 0):+.0f}), the decks' tops there in the middle {(np.median(top_deck[kn_]) * 39.37 if kn_.any() else 0):.0f} in; "
                          f"taken off {int(cut_.sum() * SQ):,} (one line or more, not enough to take off, on {int((deck_sq & ~thr_ & (gl_[lv_, yy_, xx_] >= 1)).sum() * SQ):,} more); open structure then {int((deck_sq & ~cut_).sum() * SQ):,} sq ft. "
                          f"THE SOLID SQUARES, the same test counted and not applied: {int(sol_.sum() * SQ):,} of {int(solid_sq.sum() * SQ):,} sq ft.")
        deck_sq = deck_sq & ~cut_; let_sq = let_sq & ~(thr_ & ~boards_); bstat["_cut"] = cut_
        if tilt_j is not None:
            let_sq = let_sq | tilt_j["free"]      # (nothing solid in its place: beside the hot tub and the trial fences it is what it was)
    elif "step-tilt" in STUDY:
        print("  A SLOPE TAKEN FOR A STEP (step-tilt; built things for the fused model): not asked, no open deck, or no cells are kept (no --cloud), or the ground is not asked through them (deck-thru-asis): the map as it was.")
    bstat["_let"] = let_sq
    # A HOT TUB IS SOLID (2026-12-01, the owner: "the hot tub is marked as deck. It should be solid or build"): squares
    # where the cells the yard labeller names a hot tub (HOT_LABEL) are 3 or more, half or more of the built cells off
    # the ground there, from two sources; closed over, in pieces of 9 sq ft or more. Solid, and no deck's.
    # TWO LABELLERS KNOW THE NAME, AND ONE OF THEM USES IT (S6 46810600933): the yard labeller (v3) has "hot tub" among its
    # kinds and named 0 pixels so in 2,045 pictures; the by-name labeller (yard_labels.py, CLIPSeg) named 99,030 cells.
    # (a) the yard labeller's cells (HOT_LABEL), should it learn the word: 3 or more, half the built cells, two sources.
    # (b) the by-name labeller's: squares where "hot tub" is 5 cells or more and half of all it names there start a
    # piece (9 sq ft or more); it grows through the squares where it is 3 or more and a fifth, up to 8 squares out (its
    # sides and lid are named a deck or a house as often as a hot tub). A piece of 9 to 150 sq ft is a hot tub.
    hot_c = bok & (BL == HOT_LABEL) & (BH > 0.15) & (BH <= STRUCT_TOP_M)
    hot_sq = np.zeros((H, W), bool); hot_said = []
    if hot_c.any():
        nh_, _h10, _h50, _h90, nsh_ = sq_stats(hot_c)
        nall_ = bgrid(bok & np.isin(BK, (8, 9)) & (BH > 0.15) & (BH <= STRUCT_TOP_M))
        hot_sq = (nh_ >= MIN_PTS) & (2 * nh_ >= nall_) & (nsh_ >= 2)
    hot_said.append(f"the yard labeller: {HOT_SEEN[1]:,} pixels named so in {HOT_SEEN[0]:,} pictures, {int(hot_c.sum()):,} built cells, {int(hot_sq.sum() * SQ):,} sq ft")
    if YARD_MAP:
        import yard_labels as YL
        hi_ = [t_[0] for t_ in YL.THINGS].index("hot tub") + 1
        ye_ = np.concatenate([a_[0] for a_ in YARD_MAP]); yn_ = np.concatenate([a_[1] for a_ in YARD_MAP]); yi_ = np.concatenate([a_[2] for a_ in YARD_MAP]).astype(int)
        yc_, yr_ = np.floor(ye_ / CELL).astype(int) - i0, np.floor(yn_ / CELL).astype(int) - j0
        yo_ = (yc_ >= 0) & (yr_ >= 0) & (yc_ < W) & (yr_ < H)
        ya_ = np.bincount(yr_[yo_] * W + yc_[yo_], minlength=H * W).reshape(H, W)
        yh_ = np.bincount((yr_ * W + yc_)[yo_ & (yi_ == hi_)], minlength=H * W).reshape(H, W)
        strong_ = (yh_ >= 5) & (2 * yh_ >= ya_)
        strong_ = ndimage.binary_closing(strong_, structure=np.ones((3, 3))) | strong_
        cl_, cn_ = ndimage.label(strong_, structure=np.ones((3, 3)))
        if cn_:
            cs_ = np.bincount(cl_.ravel()); bg_ = cs_ * SQ >= 9; bg_[0] = False
            strong_ = bg_[cl_]
        byname = np.zeros((H, W), bool)
        if strong_.any():
            weak_ = strong_ | ((yh_ >= 3) & (5 * yh_ >= ya_))
            byname = ndimage.binary_dilation(strong_, structure=np.ones((3, 3)), iterations=8, mask=weak_)
            byname = ndimage.binary_fill_holes(ndimage.binary_closing(byname, structure=np.ones((3, 3))) | byname)
            gl_h, gn_h = ndimage.label(byname, structure=np.ones((3, 3)))
            gs_h = np.bincount(gl_h.ravel()); okp_ = (gs_h * SQ >= 9) & (gs_h * SQ <= 150); okp_[0] = False
            # A HOT TUB IS A BUILT THING BY ITS SHAPE TOO (2026-12-02, docs/SCAN-PLAN.md 156: the newest walk alone built
            # a second piece of 23 sq ft that nine walks do not; the real one stood on 88-93% deck by shape): a piece is
            # kept where half or more of its squares already hold something built by shape (a deck, solid, a roof).
            # Study word hot-anywhere keeps every piece, as before.
            bs_ = np.r_[0.0, ndimage.mean((deck_sq | solid_sq | roof_sq | let_sq).astype(np.float64), gl_h, index=np.arange(1, gn_h + 1))] if gn_h else np.zeros(1)
            nob_ = okp_ & (bs_ < 0.5)
            hot_said.append(f"the by-name labeller: {int((yi_ == hi_).sum()):,} cells named so; pieces it starts {int(strong_.sum() * SQ):,} sq ft, grown to (sq ft each; of it built by shape already) "
                            + (", ".join(f"{int(v_ * SQ)} ({100 * b_:.0f}%)" for v_, b_ in zip(gs_h[1:], bs_[1:])) or "none")
                            + (f", {int(((gs_h * SQ > 150))[1:].sum())} over 150 sq ft left out" if (gs_h * SQ > 150)[1:].any() else "")
                            + (f", {int(nob_.sum())} under half built by shape " + ("kept all the same (hot-anywhere)" if "hot-anywhere" in STUDY else "left out") if nob_.any() else ""))
            if "hot-anywhere" not in STUDY:
                okp_ = okp_ & ~nob_
            byname = okp_[gl_h]
        else:
            hot_said.append(f"the by-name labeller: {int((yi_ == hi_).sum()):,} cells named so, no piece of 9 sq ft")
        hot_sq = hot_sq | byname
    if hot_sq.any() and "hot-asis" not in STUDY:
        said_ = (f"A HOT TUB BY NAME, BUILT SOLID: {int(hot_sq.sum() * SQ):,} sq ft (of it called a deck before {int((hot_sq & deck_sq).sum() * SQ):,}, solid already {int((hot_sq & solid_sq).sum() * SQ):,}, "
                 f"a roof over open air {int((hot_sq & roof_sq & ~deck_sq & ~solid_sq).sum() * SQ):,}, nothing built {int((hot_sq & ~roof_sq & ~deck_sq & ~solid_sq).sum() * SQ):,}); " + "; ".join(hot_said) + ".")
        print("  " + said_); STUDY_SAID.append("STUDY " + said_)
        solid_sq = solid_sq | hot_sq
        deck_sq = deck_sq & ~hot_sq
    elif YK_HOT or YARD_MAP:
        STUDY_SAID.append("STUDY A HOT TUB BY NAME: none made solid; " + "; ".join(hot_said) + ".")
    # THE FENCES, A TRIAL (2026-12-02; docs/SCAN-PLAN.md 158; the goal's "automatically place fences", the owner's class
    # "fences", and the first walk of a property that has them). The yard labeller was never shown a fence and finds
    # none (26 sq ft on that walk), so this goes by SHAPE: a thin line of built cells 1-8 ft up, 2.5 ft tall or more,
    # with nothing built taller beside it (a house's wall goes on up), off every solid, deck and roof square. The
    # by-name labeller's fence then says which of those lines it would call a fence. Kept beside the map's squares as
    # its own layer for the owner's eyes; no rule and no other map reads it.
    fence_doc = {}
    try:
        import cloud_study as CS
        two_ = max(1, int(round(2 / (CELL * FT))))
        fb_ = bok & (BK == 8)
        nlo_, _f10, _f50, f90_, _fns = sq_stats(fb_ & (BH > 0.3) & (BH <= 2.5))
        tall_ = ndimage.binary_dilation(bgrid(fb_ & (BH > 2.6)) >= MIN_PTS, structure=np.ones((3, 3)))
        built_sq_ = solid_sq | deck_sq | roof_sq | let_sq
        if "fence-anywhere" in STUDY:           # (row 21) off what the walks themselves saw built, whatever the lidar has beside it
            built_sq_ = built_sq_ & (own_solid_sq | bstat["_boards"] | let_sq | roofed_sq) & ~small_kept     # (a small piece kept by small-by-look may be the fence itself)
        off_ = ~ndimage.binary_dilation(built_sq_, structure=np.ones((3, 3)), iterations=two_) if built_sq_.any() else np.ones((H, W), bool)
        yf_ = np.zeros((H, W), np.int64); ya_ = np.zeros((H, W), np.int64)
        if YARD_MAP:
            import yard_labels as YL
            fi_ = [t_[0] for t_ in YL.THINGS].index("fence") + 1
            ye_ = np.concatenate([a_[0] for a_ in YARD_MAP]); yn_ = np.concatenate([a_[1] for a_ in YARD_MAP]); yi_ = np.concatenate([a_[2] for a_ in YARD_MAP]).astype(int)
            yc_, yr_ = np.floor(ye_ / CELL).astype(int) - i0, np.floor(yn_ / CELL).astype(int) - j0
            yo_ = (yc_ >= 0) & (yr_ >= 0) & (yc_ < W) & (yr_ < H)
            ya_ = np.bincount(yr_[yo_] * W + yc_[yo_], minlength=H * W).reshape(H, W)
            yf_ = np.bincount((yr_ * W + yc_)[yo_ & (yi_ == fi_)], minlength=H * W).reshape(H, W)
        named_by_name_ = yf_ >= MIN_PTS
        # THE YARD LABELLER'S OWN FENCE (2026-12-07, docs/SCAN-PLAN.md 182). Until v4 it had never been shown a fence, so a
        # fence came out "built" and the trial took its shape from the built cells. Taught one (v6: 58-66% of the owner's
        # held-out fence cells), it calls a fence a fence, and its map kind for that is "other", not built: the built
        # cells no longer hold the fences. So its fence cells 1-8 ft up join the built ones for the SHAPE, and are a
        # second NAME beside the by-name labeller's.
        kf_ = np.zeros((H, W), np.int64); ktop_ = np.zeros((H, W))
        if YKC_MAP and YK_FENCE:
            ke2_ = np.concatenate([a_[0] for a_ in YKC_MAP]); kn2_ = np.concatenate([a_[1] for a_ in YKC_MAP]); kh2_ = np.concatenate([a_[2] for a_ in YKC_MAP]); ki2_ = np.concatenate([a_[3] for a_ in YKC_MAP])
            fm_ = np.isin(ki2_, list(YK_FENCE)) & (kh2_ > 0.3) & (kh2_ <= 2.5)
            kc_, kr_ = np.floor(ke2_[fm_] / CELL).astype(int) - i0, np.floor(kn2_[fm_] / CELL).astype(int) - j0
            ko_ = (kc_ >= 0) & (kr_ >= 0) & (kc_ < W) & (kr_ < H)
            kf_ = np.bincount(kr_[ko_] * W + kc_[ko_], minlength=H * W).reshape(H, W)
            kt_ = np.zeros(H * W); np.maximum.at(kt_, kr_[ko_] * W + kc_[ko_], kh2_[fm_][ko_]); ktop_ = kt_.reshape(H, W)
        named_lab_ = kf_ >= MIN_PTS
        named_ = named_by_name_ | named_lab_
        nlo_ = nlo_ + kf_; f90_ = np.maximum(np.nan_to_num(f90_), ktop_)
        fg_, shape_ = CS.fence_trial(nlo_, f90_, tall_, off_, named_, CELL, MIN_PTS)
        _fl, shape_lab_ = CS.fence_trial(nlo_, f90_, tall_, off_, named_lab_, CELL, MIN_PTS)
        lab_lines_ = CS.thin_pieces(_fl == 1, CELL, min_len_ft=0.0)
        ftop_ = np.where(np.isin(fg_, (1, 2)), np.clip(np.round(np.nan_to_num(f90_) * 10), 0, 254), 0).astype(np.uint8)
        lens_ = [CS.thin_pieces(fg_ == v_, CELL, min_len_ft=0.0) for v_ in (1, 2, 3)]
        said_ = (f"THE FENCES, A TRIAL (thin lines of built cells 1-8 ft up, 2.5 ft tall or more, nothing taller beside them, off every built square; 6 ft long or more): "
                 f"BY SHAPE AND NAMED A FENCE by either labeller along a third or more: {lens_[0][1]} lines, about {lens_[0][3]:,.0f} ft (by the yard labeller's own fence alone: {lab_lines_[1]} lines, about {lab_lines_[3]:,.0f} ft; its fence cells 1-8 ft up fill {int(named_lab_.sum()):,} squares, the by-name labeller's {int(named_by_name_.sum()):,})"
                 + (f" (tops in the middle {np.median(ftop_[fg_ == 1]) / 10 * FT:.1f} ft)" if (fg_ == 1).any() else "")
                 + f"; BY SHAPE ALONE: {lens_[1][1]} lines, about {lens_[1][3]:,.0f} ft"
                 + (f" (tops in the middle {np.median(ftop_[fg_ == 2]) / 10 * FT:.1f} ft)" if (fg_ == 2).any() else "")
                 + f"; BY NAME ALONE, in lines: {lens_[2][1]}, about {lens_[2][3]:,.0f} ft. Not judged by anyone yet; no rule reads it.")
        print("  " + said_); STUDY_SAID.append("STUDY " + said_)
        if fg_.any():
            enc_f_ = lambda a_: base64.b64encode(zlib.compress(a_.tobytes(), 9)).decode()  # noqa: E731
            fence_doc = {"fence": enc_f_(fg_), "fenceTops": enc_f_(ftop_), "fenceKinds": ["none", "by shape and by name", "by shape alone", "by name alone"], "fenceBy": "v2: the yard labeller's own fence beside the by-name labeller's",
                         "fenceWhat": "A TRIAL, not judged: one byte a square, as kinds: an index into fenceKinds. By shape: a thin line of built cells 1-8 ft up with nothing taller beside it, off every built square; "
                                      "by name: the by-name labeller calls it a fence. fenceTops: decimetres over the ground for the lines by shape, 0 not known."}
        # THE FENCE'S WITNESSES (study word fence): each thing that might mark a fence, as squares and as lines, and each by the others
        if "fence" in STUDY:
            wit_ = [("the trial's lines by shape", shape_)]
            if YARD_MAP:
                wit_.append(("the by-name labeller's fence (3 cells, half or more of the named cells)", (yf_ >= MIN_PTS) & (2 * yf_ >= ya_)))
                wit_.append(("the by-name fence, any 3 cells", named_by_name_))
            arw_ = np.zeros((H, W), bool); near_b_ = ndimage.binary_dilation(solid_sq, structure=np.ones((3, 3))) if solid_sq.any() else solid_sq
            for pm_ in PM:
                for m_, top_ in pm_[0]:
                    if (m_ & near_b_).sum() < 0.3 * m_.sum():
                        arw_ |= m_
            wit_.append(("ARCore's walls along nothing built", arw_))
            wit_.append(("the yard labeller's built or fence cells 1-8 ft up (3 or more)", nlo_ >= MIN_PTS))
            wit_.append(("the yard labeller's own fence cells 1-8 ft up (3 or more)", named_lab_))
            STUDY_SAID.extend(CS.fence_said(wit_, built_sq_, CELL))
    except Exception as e_:
        print(f"  THE FENCES, A TRIAL: not made ({type(e_).__name__}: {str(e_)[:120]}).")
    # REFLECTIONS: A TREE'S NAME ON A BUILT FACE (2026-12-07, docs/SCAN-PLAN.md 174, 184; the owner, 2026-12-05: "The
    # labeler can be fooled by reflections in glass. So if there's a tree reflected in glass, water, and even shiny cars,
    # it might end up causing points labeled tree to fall on the object that is reflecting"). A count only, no rule: of
    # the cells the yard labeller names tree or evergreen (2 ft up or more), how many stand in a square the map calls
    # SOLID, under that square's own built top (a crown over a roof is above it and is not counted), and how many of
    # those are in squares with no tree cell over the built top at all (no real crown there to have leaned in).
    try:
        if YKC_MAP and YK_TREE:
            te_ = np.concatenate([a_[0] for a_ in YKC_MAP]); tn_ = np.concatenate([a_[1] for a_ in YKC_MAP]); th_ = np.concatenate([a_[2] for a_ in YKC_MAP]); ti_ = np.concatenate([a_[3] for a_ in YKC_MAP])
            tm_ = np.isin(ti_, list(YK_TREE)) & (th_ > 0.6)
            tc_, tr_ = np.floor(te_[tm_] / CELL).astype(int) - i0, np.floor(tn_[tm_] / CELL).astype(int) - j0
            to_ = (tc_ >= 0) & (tr_ >= 0) & (tc_ < W) & (tr_ < H)
            tk_ = tr_[to_] * W + tc_[to_]; thh_ = th_[tm_][to_]
            _bn, _b10, _b50, b90_, _bs = sq_stats(bok & (BK == 8))
            top_ = np.nan_to_num(b90_).ravel()[tk_]; in_solid_ = solid_sq.ravel()[tk_]
            on_ = in_solid_ & (top_ > 0.6) & (thh_ <= top_ + 0.3)
            over_ = np.zeros(H * W, bool); over_[tk_[in_solid_ & (thh_ > top_ + 0.3)]] = True
            lone_ = on_ & ~over_[tk_]
            # how deep in from the solid's edge those squares lie (a face's own squares are at its edge)
            edge_ = solid_sq & ~ndimage.binary_erosion(solid_sq, structure=np.ones((3, 3)))
            said_ = (f"A TREE'S NAME ON A BUILT FACE (reflections; a count, no rule): of {int(to_.sum()):,} cells the yard labeller names tree or evergreen 2 ft up or more, {int(in_solid_.sum()):,} stand in a solid square, "
                     f"{int(on_.sum()):,} of them at or under that square's built top ({100 * on_.sum() / max(1, to_.sum()):.1f}% of all tree cells), {int(lone_.sum()):,} in squares with no tree cell over the top; "
                     f"of those {int(on_.sum()):,}, {int((on_ & edge_.ravel()[tk_]).sum()):,} are in the solid's edge squares (its faces); they fill {len(np.unique(tk_[on_])):,} squares of the {int(solid_sq.sum()):,} solid.")
            print("  " + said_); STUDY_SAID.append("STUDY " + said_)
    except Exception as e_:
        print(f"  A TREE'S NAME ON A BUILT FACE: not counted ({type(e_).__name__}: {str(e_)[:100]}).")
    # THE POOL'S SQUARES (2026-11-28): its own kind on the map, over the ground and over what the built rule made of it
    pool_c = (BK == POOL_K) & ~veto_far
    pool_sq = np.zeros((H, W), bool)
    if pool_c.any():
        np_, _a, _b, _c, nsp = sq_stats(pool_c)
        other_ = bgrid(bok & np.isin(BK, (8, 9, 10))) + grid((Ad > 0) & (Ad != POOL_K))
        pool_sq = (np_ >= MIN_PTS) & (np_ >= other_) & (nsp >= 2)
        pool_sq = ndimage.binary_closing(pool_sq, structure=np.ones((3, 3)), iterations=1) | pool_sq
        plab, pn_ = ndimage.label(pool_sq, structure=np.ones((3, 3)))
        if pn_:
            psz = np.bincount(plab.ravel()); psz[0] = 0
            pool_sq = psz[plab] * SQ >= POOL_MIN_SQFT
        pool_sq &= ~roofed_sq
    print(f"  THE POOL: {int(pool_c.sum()):,} cells the yard labeller calls pool; {int(pool_sq.sum() * SQ):,} sq ft of pool on the map "
          f"(of it called solid by the built rule {int((pool_sq & solid_sq).sum() * SQ):,}, open {int((pool_sq & deck_sq).sum() * SQ):,}); "
          f"{int(ndimage.label(pool_sq, structure=np.ones((3, 3)))[1]) if pool_sq.any() else 0} piece(s).")
    print(f"  BUILT THINGS: {len(BE):,} cells off the ground ({int((BK == 8).sum()):,} walls, pillars, doors; {int((BK == 9).sum()):,} floors, steps, railings; {int((BK == 10).sum()):,} roofs seen from under); "
          f"SOLID {int(solid_sq.sum() * SQ):,} sq ft, A ROOF OVER OPEN AIR (eaves, a porch's roof) {int(roof_sq.sum() * SQ):,} sq ft (of it by ceilings seen from below {int((roof_sq & roofed_sq).sum() * SQ):,}), OPEN (a deck's boards) {int(deck_sq.sum() * SQ):,} sq ft.")
    print(f"  BUILT, BY WHAT SAID SO: under a roof by ARCore's ceilings {int(bstat.get('roofed by ceilings', 0) * SQ):,} sq ft, by the labels' roofs seen from under {int(bstat.get('roofed by labels', 0) * SQ):,}"
          + (f"; outside every roof the lidar saw: taken as a roof since the flight, two walks' ceilings agreeing, {int(roof_new_n * SQ):,} sq ft; one walk's alone, not taken, {int(roof_out_n * SQ):,}" if roof_out_n is not None else "")
          + f"; a deck's boards by their shape {int(bstat.get('deck by shape', 0) * SQ):,}, by the labels {int(bstat.get('deck by label', 0) * SQ):,}, by ARCore's floors (within {FLOOR_FILL_FT} ft of boards seen) {int(bstat.get('deck by floor planes', 0) * SQ):,}.")
    print(f"  BUILT, WHAT WAS LEFT OUT: cells the phone's own label says are sky, a tree, terrain, a car or a person {int(veto_lab.sum()):,}; "
          f"cells a picture saw from further than {BUILT_MAX_M * FT:.0f} ft {int((veto_far & ~veto_lab).sum()):,}; squares on one source only {int(bstat.get('one source', 0) * SQ):,} sq ft; "
          f"a wall's smear (a fifth or less of the cells of the densest square within 2 ft) {int(bstat.get('smear', 0) * SQ):,} sq ft; small pieces standing alone lower than 4 ft {int(bstat.get('low lone', 0) * SQ):,} sq ft; "
          f"flat pieces smaller than {DECK_MIN_SQFT} sq ft (those within 2 ft of each other taken as one) {int(bstat.get('small flat', 0) * SQ):,} sq ft. Lying flat {DECK_M[0] * FT:.0f}-{DECK_M[1] * FT:.0f} ft up (a deck's boards, by shape): {int(bstat.get('flat', 0) * SQ):,} sq ft.")
    if len(Bs) > 1:
        per_b = [built_of(BW == q, [q])[:2] for q in range(len(Bs))]
        for q in range(len(per_b)):
            for r in range(q + 1, len(per_b)):
                (s1, d1), (s2, d2) = per_b[q], per_b[r]
                both = (s1 | d1) & (s2 | d2); same = (s1 & s2) | (d1 & d2)
                near = ndimage.binary_dilation(s2 | d2, structure=np.ones((3, 3)), iterations=1)
                print(f"  BUILT, WALK {q + 1} AGAINST WALK {r + 1}: both call {int(both.sum() * SQ):,} sq ft built; the same kind on {100 * same.sum() / max(1, both.sum()):.0f}% of it; of walk {q + 1}'s built squares, {100 * ((s1 | d1) & near).sum() / max(1, (s1 | d1).sum()):.0f}% within a foot of walk {r + 1}'s.")
    # HOW MANY SOURCES SPEAK FOR A SQUARE (the root of the specks, 2026-11-27): a source is one picture, or one walk's
    # kept points; a square called by one source alone rests on one look
    pairs = np.unique(key.astype(np.int64) * 10000000 + SRC.astype(np.int64))
    nsrc = np.bincount((pairs // 10000000).astype(np.int64), minlength=W * H).reshape(H, W)
    if plants:
        print(f"  THE PLANTS ON THE SAME SQUARES: {int(plant_any.sum() * (CELL * FT) ** 2):,} sq ft under a plant; {int(plant_ground.sum() * (CELL * FT) ** 2):,} where it stands within {PLANT_GROUND_DM * 4} in of the ground, so no ground is called there.")
    for name, (pav, gra) in ways.items():
        P, G = grid(pav), grid(gra)
        paved = (P >= MIN_PTS) & (P >= 2 * G)
        grass0 = (G >= MIN_PTS) & (G >= 2 * P)
        if COLOUR and name == "THE PHONE'S OWN LABELS":
            # terrain that is brown is not grass: porous ground away from plants, leaves near them; a square with no colour keeps the label's word
            grass0 = grass0 & ~(brown_sq & ~((Gc + Bc) < MIN_PTS))
        none_ = np.zeros_like(grass0, dtype=bool)   # (not False: ~False is -1, and a mask of ints indexes rows)
        grass = grass0 & ~big_bare & ~(big_porous if COLOUR else none_) & ~(leaves if COLOUR else none_)
        if ADE and name == "THE PHONE'S OWN LABELS":
            # A SECOND WITNESS CAN SAY NO (S3 run 10: of the 1,581 squares the owner erased as turf, the colour had called
            # 483 green and none brown; the second labeller called 367 turf, 44 low plants and 534 porous). Turf is not
            # called where the second labeller says, square by square, low plants or porous ground; where it says nothing,
            # the colour's word stands.
            ag_, _ = ade_grids(np.ones(len(E), bool))
            veto = ag_["low plants"] | ag_["porous"]
            print(f"     THE SECOND LABELLER SAYS NO to {int((grass & veto).sum() * SQ):,} sq ft of the {int(grass.sum() * SQ):,} called turf.")
            grass = grass & ~veto
            # POROUS GROUND BY THE SECOND LABELLER (the owner, 2026-11-26: "there's atleast 5,000 sqft of porous ground that
            # could've been visible from those walks. Could be as high as 10,000 sqft. So the color approach way
            # underestimates that"): the colour kept 41 sq ft, and took most brown for leaves because nearly everything
            # is near a plant now. A square the second labeller calls porous (earth, sand, dirt, mulch) is porous ground
            # unless the colour says green (growth, turf or a bed), in patches of BARE_MIN_SQFT or more; brown near a
            # plant is taken for leaves only where the second labeller does NOT say porous.
            por_ade = ag_["porous"] & ~green_sq & ~paved
            alab, an_ = ndimage.label(por_ade, structure=np.ones((3, 3)))
            asz = np.bincount(alab.ravel())
            ade_porous = por_ade & (asz[alab] * SQ >= BARE_MIN_SQFT)
            leaves = leaves & ~ag_["porous"]
            print(f"     POROUS GROUND BY THE SECOND LABELLER: {int(ade_porous.sum() * SQ):,} sq ft in patches of {BARE_MIN_SQFT} sq ft or more (the colour's own: {int(big_porous.sum() * SQ):,}); brown near plants still left as leaves: {int(leaves.sum() * SQ):,} sq ft.")
            if edits and isinstance(edits.get("erased"), list):
                f2 = max(1, int(round(float(edits.get("cellM") or CELL) / CELL))); hit = tot2 = 0
                for e in edits["erased"]:
                    if len(e) >= 4 and e[0] == "g" and str(e[3]) == "turf":
                        for da in range(f2):
                            for db in range(f2):
                                c_, r_ = int(e[1]) * f2 + da - i0, int(e[2]) * f2 + db - j0
                                if 0 <= c_ < W and 0 <= r_ < H:
                                    tot2 += 1; hit += int(ade_porous[r_, c_])
                print(f"     Of the {tot2:,} squares the owner erased as turf, now called porous: {hit:,}.")
        else:
            ade_porous = np.zeros((H, W), bool)
            if edits and isinstance(edits.get("erased"), list):
                f = max(1, int(round(float(edits.get("cellM") or CELL) / CELL))); still = tot_ = 0
                for e in edits["erased"]:
                    if len(e) >= 4 and e[0] == "g" and str(e[3]) == "turf":
                        for da in range(f):
                            for db in range(f):
                                c_, r_ = int(e[1]) * f + da - i0, int(e[2]) * f + db - j0
                                if 0 <= c_ < W and 0 <= r_ < H:
                                    tot_ += 1; still += int(grass[r_, c_])
                print(f"     JUDGED BY THE OWNER'S ERASURES, THE TURF AS KEPT: of {tot_:,} squares erased as turf, {still:,} would still be called turf.")
        if kind is not None:
            print(f"  {name}: of {int(grass0.sum() * (CELL * FT) ** 2):,} sq ft called grass, {int((grass0 & big_bare).sum() * (CELL * FT) ** 2):,} lie in POROUS GROUND (bare soil, woodchips, moss: the pictures' vote's bare ground) in patches of {BARE_MIN_SQFT} sq ft or more and are NOT counted as grass "
                  f"({int(bare_sq.sum() * (CELL * FT) ** 2):,} sq ft called porous in all, {int(big_bare.sum() * (CELL * FT) ** 2):,} of it in such patches).")
        print(f"  {name}: {int(pav.sum()):,} points paved, {int(gra.sum()):,} grass; squares PAVED {int(paved.sum() * SQ):,} sq ft, GRASS {int(grass.sum() * SQ):,} sq ft.")
        if lawn_in is not None:
            print(f"     Against the traced lawn: grass inside it {int((grass & lawn_in).sum() * SQ):,} sq ft, grass OUTSIDE it {int((grass & ~lawn_in).sum() * SQ):,} (lawn the trace may be missing); "
                  f"paving INSIDE it {int((paved & lawn_in).sum() * SQ):,} sq ft (the trace over paving), paving outside {int((paved & ~lawn_in).sum() * SQ):,}.")
        lab_, n = pieces(paved)
        if n:
            sizes = np.bincount(lab_.ravel())[1:]
            order = np.argsort(sizes)[::-1][:4]
            rows = []
            for k in order:
                cells = np.argwhere(lab_ == k + 1)[:, ::-1].astype(float) * CELL
                from scipy import ndimage
                near = ndimage.binary_dilation(lab_ == k + 1, structure=np.ones((3, 3)), iterations=1)   # its edge squares too
                inpiece = near[cj, ci] & pav
                pts = np.stack([(E[inpiece] / CELL - i0), (N[inpiece] / CELL - j0)], 1) * CELL
                sw = straight_width(cells + CELL / 2, pts)
                allp = lambda sel: np.stack([(E[sel] / CELL - i0), (N[sel] / CELL - j0)], 1) * CELL
                sh = share_width(cells + CELL / 2, allp(pav), allp(gra))
                ext = cells.max(0) - cells.min(0) + CELL
                rows.append(f"{int(sizes[k] * SQ):,} sq ft, {ext.max() * FT:.0f} ft long" + (f", its longest straight run of one width {sw[1] * FT:.0f} ft long, {ftin(sw[0])} wide ({sw[2]} cross-sections)" if sw else ", no straight run of one width") + (f"; BY THE SHARE OF PAVED POINTS ACROSS: {ftin(sh[0])} wide over {sh[1] * FT:.0f} ft" if sh else "; by the share across: no straight run"))
            print(f"     The paving's pieces, largest first ({n} in all): " + "; ".join(rows) + ".")
        out[name] = {"paved": int(paved.sum()), "grass": int(grass.sum())}
        if keep and name == "THE PHONE'S OWN LABELS":
            # FOR THE START PAGE'S MAP (the owner's eyes on the lawn trace): one byte a square, rows south to north,
            # 0 not called, 1 grass, 2 paved, 3 bare (a patch of BARE_MIN_SQFT or more); the square at column c, row r has its south-west corner (i0 + c) * cellM
            # east and (j0 + r) * cellM north of the map's point
            # ONE KIND A SQUARE (the owner, 2026-11-26: "only 1 type of ground (paving, turf, porous ground) can occupy the
            # same space vertically. And at ground level, plant has to be mutually exclusive too (but a plant can be ABOVE
            # other types of ground)"): paving over porous over turf, and a plant standing on the square over all three
            if "decks" in STUDY and deck_sq.any():       # WHAT STANDS ON THE DECK SQUARES (a study; docs/SCAN-PLAN.md 147)
                try:
                    import yard_labels as YL_
                    cb_ = bok & np.isin(BK, (8, 9)) & (BH > 0.15) & (BH <= STRUCT_TOP_M)
                    nb_, _p10, _p50, _p90, _ns = sq_stats(cb_)
                    nf_, f10_, f50_, f90_, _nsf = sq_stats(cb_ & (BK == 9))
                    seen_g_ = grass | paved
                    pl_ids_ = [i_ + 1 for i_, t_ in enumerate(YL_.THINGS) if t_[2] == "plant"]
                    yp_ = np.zeros((H, W)); ya_ = np.zeros((H, W))
                    if YARD_MAP:
                        ye_ = np.concatenate([a_[0] for a_ in YARD_MAP]); yn_ = np.concatenate([a_[1] for a_ in YARD_MAP]); yi_ = np.concatenate([a_[2] for a_ in YARD_MAP]).astype(int)
                        yc_, yr_ = np.floor(ye_ / CELL).astype(int) - i0, np.floor(yn_ / CELL).astype(int) - j0
                        yk_ = (yc_ >= 0) & (yr_ >= 0) & (yc_ < W) & (yr_ < H)
                        ya_ = np.bincount(yr_[yk_] * W + yc_[yk_], minlength=H * W).reshape(H, W).astype(np.float64)
                        ypm_ = yk_ & np.isin(yi_, pl_ids_)
                        yp_ = np.bincount(yr_[ypm_] * W + yc_[ypm_], minlength=H * W).reshape(H, W).astype(np.float64)
                    sp_ = f90_ - f10_
                    a_ = lambda m_: f"{int(m_.sum() * SQ):,}"  # noqa: E731
                    D_ = deck_sq
                    plsh_ = yp_ / np.maximum(ya_, 1)
                    STUDY_SAID.append(
                        f"STUDY THE DECK SQUARES, {a_(D_)} sq ft: the ground seen there and called turf or paving on {a_(D_ & seen_g_)}; ground cells as many as built or more on {a_(D_ & (ground_all >= nb_) & (nb_ > 0))}, "
                        f"half as many to as many {a_(D_ & (ground_all >= 0.5 * nb_) & (ground_all < nb_))}, no built cells at all (filled by a floor plane or a shape) {a_(D_ & (nb_ == 0))}; "
                        f"the floor cells' heights spread (10th-90th) under 1.5 ft on {a_(D_ & (nf_ >= MIN_PTS) & (sp_ < 0.46))}, 1.5-3 ft {a_(D_ & (nf_ >= MIN_PTS) & (sp_ >= 0.46) & (sp_ < 0.92))}, over 3 ft {a_(D_ & (nf_ >= MIN_PTS) & (sp_ >= 0.92))}, too few floor cells {a_(D_ & (nf_ < MIN_PTS))}; "
                        f"the yard labeller's cells there named a plant (tree, shrub) under a tenth on {a_(D_ & (ya_ > 0) & (plsh_ < 0.1))}, a tenth to a third {a_(D_ & (plsh_ >= 0.1) & (plsh_ < 0.333))}, a third or more {a_(D_ & (plsh_ >= 0.333))}; "
                        f"BOTH the ground seen and a tenth or more plant {a_(D_ & seen_g_ & (plsh_ >= 0.1))}; the ground seen AND the heights spread over 3 ft {a_(D_ & seen_g_ & (nf_ >= MIN_PTS) & (sp_ >= 0.92))}; "
                        f"a plant on the map's plants there {a_(D_ & plant_ground) if 'plant_ground' in dir() else 'n/a'}. "
                        f"THE SOLID SQUARES beside, {a_(solid_sq)} sq ft: the ground seen on {a_(solid_sq & seen_g_)}; a tenth or more plant {a_(solid_sq & (plsh_ >= 0.1))}.")
                except Exception as e_:
                    STUDY_SAID.append(f"STUDY THE DECK SQUARES: not measured ({type(e_).__name__}: {str(e_)[:80]}).")
            g8 = np.zeros((H, W), np.uint8)
            g8[grass] = 1
            g8[(big_bare | (big_porous if COLOUR else False) | ade_porous) & ~paved] = 3
            g8[paved] = 2
            g8[plant_ground] = 0
            # the built things over all of it: a deck's boards (5), and walls, pillars and what stands under a roof (4)
            g8[deck_sq] = 5
            g8[roof_sq] = 7     # a roof over open air (the eaves, a porch's roof): seen from above it is roof, whatever is under it
            g8[solid_sq] = 4
            g8[pool_sq] = 6     # a pool, over all of it (it holds water: neither ground, nor a roof, nor a deck)
            # THE OWNER'S ERASURES of the ground, at the size they were erased at (edits' cellM)
            erased_sq = np.zeros((H, W), bool)
            if edits and isinstance(edits.get("erased"), list):
                f = max(1, int(round(float(edits.get("cellM") or CELL) / CELL)))
                gone = 0
                # only where the square is still the kind the owner erased: a square erased as turf that is now called
                # porous ground is not taken away (the owner erased the turf, not the ground)
                KV = {"turf": 1, "paving": 2, "porous": 3, "solid": 4, "open": 5, "pool": 6, "roof": 7}
                for e in edits["erased"]:
                    if len(e) >= 3 and e[0] == "g":
                        want = KV.get(str(e[3])) if len(e) >= 4 else None
                        for da in range(f):
                            for db in range(f):
                                c_, r_ = int(e[1]) * f + da - i0, int(e[2]) * f + db - j0
                                if 0 <= c_ < W and 0 <= r_ < H:
                                    erased_sq[r_, c_] = True        # never filled by a guess, whatever it holds now
                                if 0 <= c_ < W and 0 <= r_ < H and g8[r_, c_] and (want is None or g8[r_, c_] == want):
                                    g8[r_, c_] = 0; gone += 1
                print(f"     The owner's erasures: {gone:,} ground squares left out.")
            import ground_fill as GF
            # THE SPECKS (the owner: "there won't ever be a 0-6 sqft patch of grass surrounded by pavement"), and first
            # what they rest on: a speck far from its kind, against every square, by how many sources speak for it
            far = {}
            for kk, nm_ in ((1, "turf"), (2, "paving")):
                lab_k, nk = ndimage.label(g8 == kk, structure=np.ones((3, 3)))
                if not nk:
                    continue
                szk = np.bincount(lab_k.ravel()); szk[0] = 0
                bigk = np.isin(lab_k, np.flatnonzero(szk * SQ >= 50))
                nearbig = ndimage.distance_transform_edt(~bigk) * CELL * FT <= 10 if bigk.any() else np.zeros_like(bigk)
                speck = (lab_k > 0) & (szk[lab_k] * SQ <= GF.SPECK_SQFT) & ~nearbig
                far[nm_] = speck
            called = np.isin(g8, (1, 2, 3))
            one = called & (nsrc <= 1)
            if far:
                sp = np.zeros((H, W), bool)
                for v in far.values():
                    sp |= v
                rg_all = RNG[np.isfinite(RNG)]
                spk = sp[cj, ci] & np.isfinite(RNG)
                print(f"     THE SPECKS FAR FROM THEIR KIND (a piece of {GF.SPECK_SQFT} sq ft or less with none of its kind of 50 sq ft within 10 ft): "
                      + ", ".join(f"{k} {int(v.sum() * SQ):,} sq ft" for k, v in far.items())
                      + f"; of their squares {100 * (sp & (nsrc <= 1)).sum() / max(1, sp.sum()):.0f}% rest on ONE source (a picture or a walk's kept points), of all ground called {100 * one.sum() / max(1, called.sum()):.0f}%"
                      + (f"; the pictures' cells in them seen from {np.median(RNG[spk]) * FT:.0f} ft in the middle (all: {np.median(rg_all) * FT:.0f} ft)" if spk.any() and len(rg_all) else "")
                      + "; by walk, of their points: " + ", ".join(f"walk {q + 1} {100 * (sp[cj, ci] & (WI == q)).sum() / max(1, sp[cj, ci].sum()):.0f}%" for q in range(len(Es))) + ".")
                # THE ROOT OF MOST (S4 run of 2026-11-27, 8:11 pm Thu Eastern: of the far specks' squares 43% rested on one
                # source against 17% of all, and their cells were seen from 23 ft in the middle against 7 ft): a far
                # speck that rests on one source is one picture's long look, and is not called
                lone = sp & (nsrc <= 1) & np.isin(g8, (1, 2))
                g8[lone] = 0
                print(f"     FAR SPECKS ON ONE SOURCE, not called: {int(lone.sum() * SQ):,} sq ft.")
            g8, ch, pcs = GF.despeckle(g8, SQ)
            print(f"     SPECKS OF TURF INSIDE PAVING (a patch of {GF.SPECK_SQFT} sq ft or less, {100 * GF.SURROUND:.0f}% of what is called round it paving): {pcs:,} patches, {int(ch * SQ):,} sq ft, made paving.")
            # THE GAPS FILLED (the lawn mapper's rules under a tree, public/lib/stage3.js: bridge and reach), never into an
            # erased square, a plant standing on the ground or a built thing; first held out to see how right it is
            blocked = erased_sq | plant_ground | np.isin(g8, (4, 5, 6, 7))
            ho = GF.holdout(g8, SQ, CELL * FT, blocked)
            for kk, nm_ in ((1, "turf"), (2, "paving")):
                hd, same, other, left = ho[kk]
                print(f"     THE FILL HELD OUT ({nm_}): of {hd:,} squares called {nm_} and hidden in 3 ft blocks, put back {nm_} {100 * same / max(1, hd):.0f}%, as the other kind {100 * other / max(1, hd):.0f}%, left empty {100 * left / max(1, hd):.0f}%.")
            g8, got = GF.fill(g8, SQ, CELL * FT, blocked)
            print(f"     THE GAPS FILLED (bridge: a gap {100 * GF.BRIDGE_SHARE:.0f}% one kind round it; reach: turf {GF.REACH_FT[1]:.0f} ft, paving {GF.REACH_FT[2]:.0f} ft from where it was seen; gaps of {GF.MAX_GAP_SQFT} sq ft or less): turf {int(got[1] * SQ):,} sq ft, paving {int(got[2] * SQ):,} sq ft, kept as GUESSED.")
            # LOW PLANTS AS THE GROUND THEY STAND ON (the owner's classes, 2026-12-02: "low plants under 2 feet can be lumped
            # in with whatever ground cover they're on"; docs/SCAN-PLAN.md 156): a square the map calls nothing where the
            # yard labeller's plants stand under 2 ft takes its own ground cells' kind, else the nearest ground's within
            # 4 ft, as guessed turf or paving, or porous. Never an erased square or a built one. Study word low-asis
            # counts and leaves the map as it was.
            if YKC_MAP:
                try:
                    import cloud_study as CS
                    g8l_, lp_ = CS.low_plant_ground(np.concatenate([a_[0] for a_ in YKC_MAP]), np.concatenate([a_[1] for a_ in YKC_MAP]), np.concatenate([a_[2] for a_ in YKC_MAP]),
                                                    np.concatenate([a_[3] for a_ in YKC_MAP]), YK_NAMES, i0, j0, W, H, CELL, g8, blocked=erased_sq | np.isin(g8, (4, 5, 6, 7)))
                    nm8_ = {0: "nothing", 1: "turf", 2: "paving", 3: "porous", 4: "solid", 5: "deck", 6: "pool", 7: "a roof over open air", 9: "guessed turf", 10: "guessed paving"}
                    print(f"     LOW PLANTS AS THEIR GROUND (the yard labeller's plants 6 in to 2 ft up, none taller over them): {lp_['low'] * SQ:,.0f} sq ft of squares; already on "
                          + (", ".join(f"{nm8_.get(k_, k_)} {v_ * SQ:,.0f}" for k_, v_ in sorted(lp_["on"].items())) or "none")
                          + f"; of those on nothing and not erased by the owner, by the square's own ground cells {lp_['own'] * SQ:,.0f}, by the nearest ground within 4 ft {lp_['near'] * SQ:,.0f}, left as nothing {lp_['left'] * SQ:,.0f}"
                          + f"; made guessed turf {lp_['to'][9] * SQ:,.0f}, guessed paving {lp_['to'][10] * SQ:,.0f}, porous {lp_['to'][3] * SQ:,.0f}"
                          + (" (COUNTED ONLY, the map as it was)." if "low-asis" in STUDY else "."))
                    if "low-asis" not in STUDY:
                        g8 = g8l_
                except Exception as e_:
                    print(f"     LOW PLANTS AS THEIR GROUND: not made ({type(e_).__name__}: {str(e_)[:80]}).")
            # THE GROUND'S FINER KINDS (2026-12-02, docs/SCAN-PLAN.md 155; cloud_study.cover_detail): beside the map's
            # squares, never in their place
            det_, det_doc = None, {}
            if YKC_MAP:
                try:
                    import cloud_study as CS
                    det_, ds_ = CS.cover_detail(np.concatenate([a_[0] for a_ in YKC_MAP]), np.concatenate([a_[1] for a_ in YKC_MAP]), np.concatenate([a_[2] for a_ in YKC_MAP]),
                                                np.concatenate([a_[3] for a_ in YKC_MAP]), YK_NAMES, i0, j0, W, H, CELL, g8)
                    det_doc = {"detail": base64.b64encode(zlib.compress(det_.tobytes(), 9)).decode(), "detailKinds": CS.DETAIL,
                               "detailWhat": "one byte a square, as kinds: the ground's finer kind by the yard labeller's own names, an index into detailKinds (0 not known: read kinds). "
                                             "It only refines kinds: a paved square is pavers, concrete or blacktop; a porous one gravel, mulch or bare ground; a square with no vote takes the nearest voted one's in its own piece within 10 ft."}
                    # and what stands over 2 ft, by name (156): trees and shrubs one kind, evergreens their own
                    sd_, ss_ = CS.standing_kinds(np.concatenate([a_[0] for a_ in YKC_MAP]), np.concatenate([a_[1] for a_ in YKC_MAP]), np.concatenate([a_[2] for a_ in YKC_MAP]),
                                                 np.concatenate([a_[3] for a_ in YKC_MAP]), YK_NAMES, i0, j0, W, H, CELL)
                    det_doc.update({"standing": base64.b64encode(zlib.compress(sd_.tobytes(), 9)).decode(), "standingKinds": CS.STANDING,
                                    "standingWhat": "one byte a square, as kinds: what KIND of plant stands over 2 ft there by the yard labeller's own names, an index into standingKinds "
                                                    "(0 not known or no plant seen; trees and shrubs are one kind; evergreen where half or more of the square's plant cells say so). "
                                                    "It does not say where plants are: read the plants file for that."})
                    print("     WHAT STANDS OVER 2 FT, BY NAME (sq ft of squares): " + ", ".join(f"{k_} {v_:,.0f}" for k_, v_ in ss_.items()) + ".")
                    if PINES:
                        PINES.squares(sd_, i0, j0, CELL)
                    print("     THE GROUND'S FINER KINDS (sq ft; in brackets taken from the nearest voted square of the same piece): "
                          + ", ".join(f"{k_} {v_[0]:,.0f} ({v_[1]:,.0f})" for k_, v_ in ds_.items() if k_ != "not known")
                          + f"; paved or porous and not known {ds_['not known'][0]:,.0f}.")
                except Exception as e_:
                    print(f"     THE GROUND'S FINER KINDS: not made ({type(e_).__name__}: {str(e_)[:80]}).")
            if "kinds" in STUDY:
                try:
                    import cloud_study as CS
                    if YKC_MAP:
                        kd_ = CS.kind_detail(np.concatenate([a_[0] for a_ in YKC_MAP]), np.concatenate([a_[1] for a_ in YKC_MAP]), np.concatenate([a_[2] for a_ in YKC_MAP]),
                                             np.concatenate([a_[3] for a_ in YKC_MAP]), YK_NAMES, i0, j0, W, H, CELL, g8)
                        for l_ in kd_["lines"]:
                            STUDY_SAID.append("STUDY KINDS: " + l_)
                    else:
                        STUDY_SAID.append("STUDY KINDS: no picture carries the yard labeller's own kinds.")
                except Exception as e_:
                    STUDY_SAID.append(f"STUDY KINDS: not measured ({type(e_).__name__}: {str(e_)[:80]}).")
            # THE BUILT THINGS FOR THE FUSED MODEL (agreed with the features session, 2026-11-27; docs/MAPS.md plants.structures):
            # kinds 0 no claim, 4 solid, 5 open (a deck), 255 never looked; tops in decimetres over the ground (0 unknown)
            sk_ = np.where(looked, 0, 255).astype(np.uint8)
            # a roof over open air (7): under a ceiling the walk saw from below it is 4 as before (docs/MAPS.md: "anything
            # under a roof the walk saw from below: rain does not reach it"); the eaves from the lidar's outline are no
            # claim ("4 over a lidar roof changes nothing (the eaves are roof)"), and a deck under them stays a deck
            sk_[(g8 == 4) | ((g8 == 7) & roof_seen)] = 4; sk_[(g8 == 5) | ((g8 == 7) & deck_sq & ~roof_seen)] = 5
            if deck_roofed.any() and "deck-roofed" not in STUDY:      # (row 10) boards under a true roof: no claim, for a 5 has fuse.js take the roof over it away too. The word deck-roofed sends the 5; only with fuse.js DECK_KEEPS_ROOF 1
                sk_[deck_roofed & (g8 == 7) & (sk_ == 5)] = 0
            # 6: the lidar's built thing is not here (agreed with the features session, 2026-11-27: fuse.js 6 takes it away)
            sk_[not_built & ~np.isin(g8, (4, 5, 7))] = 6
            tp_ = np.zeros((H, W), np.uint8)
            tp_[sk_ == 4] = np.clip(np.round(top_solid[sk_ == 4] * 10), 0, 254).astype(np.uint8)
            lvl_j = __import__("deck_level").lay({**globals(), **locals()}, LEVEL_ARM) if LEVEL_ARM else None      # (deck-level, OFF; docs/TWIN-TUNING.md 6.111: written here and in seenTops below, read by nothing else)
            lvl_of = lambda a_: a_ if lvl_j is None else __import__("deck_level").written(lvl_j, a_)  # noqa: E731
            tp_[sk_ == 5] = np.clip(np.round(lvl_of(top_deck)[sk_ == 5] * 10), 0, 254).astype(np.uint8)
            enc_ = lambda a_: base64.b64encode(zlib.compress(a_.tobytes(), 9)).decode()
            # HOW HIGH THE WALKS THEMSELVES SAW IT STAND (seen-tops; 2026-12-25, docs/LIDAR-GATES.md row 4b): a top above is the taller of the lidar's and the walks',
            # or the neighbours' where it was filled in, and a wall put over a lidar's roof by it stands into open sky. Here the walks alone, as each kind's top is
            # taken from them: a solid's 90th percentile of their built cells (MIN_PTS or more) or its wall plane's outline over that very square, the taller (the
            # map's top takes the plane's highest corner all along it: a gable's peak out to its eaves); a deck's boards by their floor plane or their middle; 0 where
            # they saw none. Nothing of the lidar's, nothing filled in. Cells that make no wall by the walks' own tests (a branch named built over a
            # shed, one picture's strays) are a weak look and lift nothing over the top the map gives the square: on them the lower of the two
            seen_doc = {}
            if "seen-tops" in STUDY:
                n_o, _o10, o50, o90, _os = sq_stats(bok & np.isin(BK, (8, 9)) & (BH > 0.15) & (BH <= STRUCT_TOP_M))
                own_ = np.where(sk_ == 4, np.maximum(np.where(n_o >= MIN_PTS, np.where(bstat["_walls"], o90, np.minimum(o90, top_solid)), 0), own_up), np.where(sk_ == 5, np.where(own_floor > 0, lvl_of(own_floor), np.where(n_o >= MIN_PTS, o50, 0)), 0))
                se_ = np.clip(np.round(own_ * 10), 0, 254).astype(np.uint8); seen_doc = {"seenTops": enc_(se_)}
                print(f"     HOW HIGH THE WALKS THEMSELVES SAW IT (seen-tops): known on {int(((sk_ == 4) & (se_ > 0)).sum() * SQ):,} of {int((sk_ == 4).sum() * SQ):,} sq ft solid, a foot or more under the top it is given on {int(((sk_ == 4) & (se_ > 0) & (tp_ >= se_ + 3.0)).sum() * SQ):,}; "
                      f"on {int(((sk_ == 5) & (se_ > 0)).sum() * SQ):,} of {int((sk_ == 5).sum() * SQ):,} sq ft open; {len(seen_doc['seenTops']) / 1e3:.1f} KB more in structures.json.")
            # A ROOF OVER OPEN AIR HANDED ON AS ONE (roof-open, OFF; docs/TWIN-TUNING.md 6.102): the squares that are a 4 for a ceiling seen from below alone, where two pictures or more saw nothing stand or lie under it, with the height of its underside over the
            # ground: the ceiling's own level less that walk's ground at the square (square_looks.py rows_of), the LOWEST of them where several lie over each other, so that no more air is told than there is. kinds, tops and seenTops stay as they are
            def ceil_up(ask_):      # how high the lowest ceiling over each of these squares is, m over the ground (inf: no height known). Each walk's by the middle height of its outline over the ground, the square's own ground in place of that where the walk's cells are kept
                u_ = np.full((H, W), np.inf)
                for q in range(len(PM)):
                    for m_, h_ in PM[q][2]:
                        u_[m_] = np.minimum(u_[m_], h_)
                if len(CLOUD_MAP) == len(Ps) and ask_.any():
                    ru_ = __import__("square_looks").rows_of(CLOUD_MAP, CEIL_OF, ask_, i0, j0, W, H, CELL); fin_ = np.isfinite(ru_["up"]); lo_ = np.full(H * W, np.inf); np.minimum.at(lo_, ru_["at"][fin_], ru_["up"][fin_] / FT); lo_ = lo_.reshape(H, W); u_ = np.where(np.isfinite(lo_), lo_, u_)
                return u_
            roof_under = None
            if "roof-open" in STUDY:
                ro_ = (sk_ == 4) & (g8 == 7) & roof_seen; no_w = ro_ & bstat["_walls"]; no_b = ro_ & bstat["_boards"] & ~no_w; no_s = ro_ & bstat["_stands"] & ~no_w & ~no_b
                up_m = ceil_up(ro_)
                # (told, in no rule: "stands" is asked of a square's whole column, and a roof's own edge, blurred by the depth over 16 in of height, stands by it. So of the squares left as blocks for it, those where the cells over a foot under the roof make nothing that stands)
                nu_, u10_, _u50, u90_, us_ = sq_stats(bok & np.isin(BK, (8, 9)) & (BH > 0.15) & (BH <= up_m.ravel()[bkey] - 0.3048)); low_ = (nu_ >= MIN_PTS) & (2 * nu_ >= ground_all) & (u90_ - u10_ >= STAND_M) & (u90_ >= STAND_TOP_M) & (us_ >= 2); own_edge = (no_w | no_s) & np.isfinite(up_m) & ~low_; ro_ = ro_ & ~no_w & ~no_b & ~no_s
                ok_ = ro_ & np.isfinite(up_m) & (up_m >= 1.5); roof_under = np.where(ok_, np.clip(np.round(np.where(ok_, up_m, 0) * 10), 15, 254), np.where(ro_, 255, 0)).astype(np.uint8); n_ = lambda m_: f"{int(m_.sum() * SQ):,}"
                print(f"     A ROOF OVER OPEN AIR, HANDED ON AS ONE (roof-open; built things for the fused model): {n_(ok_)} sq ft with its underside" + (" (at 20, 50 and 80% of them " + ", ".join(f"{v_:.1f}" for v_ in np.percentile(roof_under[ok_] / 10 * FT, (20, 50, 80))) + " ft up)" if ok_.any() else "")
                      + f", {n_(ro_ & ~ok_)} whose underside is not known or under 5 ft, a block as ever; a block as ever for walls seen under it {n_(no_w)}, boards {n_(no_b)}, other things standing {n_(no_s)} (of the walls and the other things {n_(own_edge)} with nothing standing over a foot under the roof: the roof's own edge). Of those with an underside {n_(ok_ & (tp_ == 0))} have no top and stand nowhere, "
                      + f"{n_(ok_ & (tp_ > 0) & (tp_ < roof_under))} a top under their underside; {len(enc_(roof_under)) / 1e3:.1f} KB more in structures.json.")
            # A DECK UNDER A CEILING (deck-under, deck-under-cells; OFF; docs/TWIN-TUNING.md 6.104): the map takes a square with a ceiling over it for solid whatever lies under it, so the boards the walks saw there were lost. Here those squares, handed on as the map would have them with no
            # ceiling, and the ceiling beside them. The boards' height is the walks' own (their floor plane, else the middle of their cells), as today's open decks have it; one the ground was seen through at that height, two pictures or more, is no deck's, by the very test the open decks are put to (asked
            # apart: deck_sq is not touched). A wall under the ceiling keeps its block. kinds, tops, seenTops and roofUnder stay as they are
            deck_under = deck_roof = deck_by = deck_walks = None
            if DECK_WORDS & STUDY:
                n_ = lambda m_: f"{int(m_.sum() * SQ):,}"; ceil_ = (sk_ == 4) & (g8 == 7) & roof_seen; du_ = ceil_ & bstat["_boards"] & ~bstat["_walls"]; all_ = int(du_.sum()); up_b = np.where(own_floor > 0, own_floor, p50_all); cells_ = bstat["_lay"]; cut_u = np.zeros((H, W), bool); up_c = ceil_up(ceil_ & bstat["_boards"])
                # (the ceiling's own face, or the eave's, named a floor: "boards" over 6 ft up and within 5 ft under the ceiling are no deck's. There the cells under that height are asked by the label's own rule: they make boards at THEIR middle, or the square stays the block it is)
                lim_ = np.maximum(DECK_M[1], up_c - 5 / FT); lid_ = du_ & (own_floor <= 0) & (up_b > lim_); lid_n = [int(lid_.sum()), 0]
                if lid_.any():
                    c_ = bok & np.isin(BK, (8, 9)) & (BH > 0.15) & (BH <= np.minimum(STRUCT_TOP_M, lim_).ravel()[bkey]); nf_u, _q1, p50u, _q9, nsu = sq_stats(c_ & (BK == 9)); low_b = lid_ & (nf_u >= MIN_PTS) & (nf_u >= DECK_LABEL_SHARE * sq_stats(c_)[0]) & (p50u >= DECK_M[0]) & (nsu >= 2)
                    up_b = np.where(low_b, p50u, up_b); du_ = du_ & (~lid_ | low_b); lid_n[1] = int(low_b.sum())
                if CLOUD_MAP and du_.any() and "deck-thru-asis" not in STUDY and any("ce" in w_ for w_ in CLOUD_MAP):
                    import cloud_study as CS
                    gl_, gp_ = CS.ground_through(CLOUD_MAP, i0, j0, W, H, CELL); lv_ = np.clip(np.round((up_b - 0.3) / 0.15), 0, gl_.shape[0] - 1).astype(int); yy_, xx_ = np.mgrid[0:H, 0:W]; thr_ = (gl_[lv_, yy_, xx_] >= DECK_SEEN) & (gp_[lv_, yy_, xx_] >= 2)
                    nb_, p10b, p50b, p90b, _s = sq_stats(bok & np.isin(BK, (8, 9)) & (BH > 0.15) & (BH <= STRUCT_TOP_M)); st_ = CS.ground_step(CLOUD_MAP, i0, j0, W, H, CELL, deck_sq | solid_sq | du_)
                    cut_u = du_ & thr_ & ~((nb_ >= MIN_PTS) & (2 * nb_ >= ground_all) & (p90b - p10b < FLAT_M) & (p50b >= DECK_M[0]) & (p50b <= DECK_M[1])) & ~(np.isfinite(st_) & (st_ >= np.maximum(0.2, 0.5 * up_b)))
                du_ = du_ & ~cut_u & (up_b > 0); alone_ = du_ & ~cells_; du_ = du_ if "deck-under" in STUDY else du_ & cells_
                far_ = np.isfinite(up_c) & (up_c - up_b >= 5 / FT); deck_under = np.where(du_, np.clip(np.round(up_b * 10), 1, 254), 0).astype(np.uint8); deck_roof = np.where(du_ & far_, np.clip(np.round(np.where(far_, up_c, 0) * 10), 1, 254), 0).astype(np.uint8)
                deck_by = np.where(du_, np.where(cells_, 1, 2), 0).astype(np.uint8); deck_walks = np.zeros((H, W), np.uint8)      # which said it (1 cells, 2 a floor plane alone); how many walks have there a floor plane, or MIN_PTS cells named built, within a foot of the boards
                for q in range(len(PM)):
                    s_ = np.zeros((H, W), bool)
                    for m_, h_ in PM[q][1]:
                        s_ |= m_ & (np.abs(h_ - up_b) <= 1 / FT)
                    deck_walks += (s_ | (bgrid(bok & (BW == q) & np.isin(BK, (8, 9)) & (BH > 0.15) & (np.abs(BH - up_b.ravel()[bkey]) <= 1 / FT)) >= MIN_PTS)) & du_
                w2_ = bstat["_walls"] | (g8 == 4); near_w = ndimage.binary_dilation(w2_, structure=np.ones((3, 3)), iterations=max(1, int(round(2 / (CELL * FT))))) if w2_.any() else w2_; by_l = roof_fp if lidar_b is not None else np.zeros((H, W), bool); at_ = lambda m_, u_: ", ".join(f"{v_:.1f}" for v_ in np.percentile(u_[m_] * FT, (20, 50, 80))) if m_.any() else "-"
                both_ = du_ & cells_ & (own_floor > 0); gap_ = np.abs(own_floor - p50_all)[both_] * FT; ref_ = bstat["_boards"] & bstat["_roofed"] & ~ceil_ & ~np.isin(sk_, (4, 5)); in_fp = claimed_fp if lidar_b is not None else np.zeros((H, W), bool); two_ = ndimage.label(du_, structure=np.ones((3, 3)))[1]
                print(f"     A DECK UNDER A CEILING, 1 (deck-under; built things for the fused model): {all_ * SQ:,.0f} sq ft of the ceilings handed on as solid have boards under them; {n_(cut_u)} let go, the ground seen through the boards' height; {(lid_n[0] - lid_n[1]) * SQ:,.0f} let go, the ceiling's own face named a floor and no boards under it ({lid_n[1] * SQ:,.0f} more had them, and theirs is the height); {n_(du_)} handed on in {two_} pieces: {n_(du_ & cells_)} by the walks' own cells, "
                      + (f"{n_(du_ & ~cells_)} by an ARCore floor plane alone" if "deck-under" in STUDY else f"those by an ARCore floor plane alone, {n_(alone_)}, left out (deck-under-cells)") + "; seen by " + ", ".join(f"{nm_} {n_(du_ & k_)}" for nm_, k_ in (("no walk within a foot of their height", deck_walks == 0), ("one walk", deck_walks == 1), ("two", deck_walks == 2), ("three or more", deck_walks > 2))) + ".")
                print(f"     A DECK UNDER A CEILING, 2 (built things for the fused model): under the lidar's roof or a foot off it {n_(du_ & by_l)} (there the fused model keeps the lidar's column, and they are not carried in), elsewhere {n_(du_ & ~by_l)}; {n_(du_ & near_w)} within 2 ft of a wall; {n_(du_ & bstat['_up'])} with a low thing standing on them, told by the boards alone as on today's open decks. The boards lie {at_(du_, up_b)} ft up at 20, 50 and 80%"
                      + (f" (by cells {at_(du_ & cells_, up_b)}, by a plane alone {at_(du_ & ~cells_, up_b)})" if (du_ & cells_).any() and (du_ & ~cells_).any() else "") + (f"; where a plane and cells both say it, {n_(both_)} sq ft, they part by {np.median(gap_):.1f} ft in the middle, by over a foot on {int((gap_ > 1).sum() * SQ):,}" if both_.any() else "")
                      + f". The ceiling's underside known on {n_(deck_roof > 0)} ({at_(deck_roof > 0, deck_roof / 10)} ft up), on {n_(du_ & (deck_roof == 0))} not, or under 5 ft over the boards: there no roof is told. With no top, so standing nowhere today: {n_(du_ & (tp_ == 0))}. {(len(enc_(deck_under)) + len(enc_(deck_roof))) / 1e3:.1f} KB more in structures.json.")
                print(f"     A DECK UNDER A CEILING, 3 (built things for the fused model; a count, in no layer): boards lost under ceilings the map then refused, {n_(ref_ & ~in_fp)} sq ft outside the lidar's shapes and {n_(ref_ & in_fp)} on them (by the walks' own cells {n_(ref_ & ~in_fp & cells_)} and {n_(ref_ & in_fp & cells_)}).")
            sdoc = {"cellM": CELL, "i0": i0, "j0": j0, "w": int(W), "h": int(H), "enc": "zlib+base64", "notSeen": 255,
                    "kinds": enc_(sk_), "tops": enc_(tp_), "unitDm": 1,
                    "what": "kinds: one byte a square, rows south to north: 0 no claim, 4 solid structure, 5 open structure (a deck's boards), 6 the lidar's built thing is not here, 255 never looked; tops: decimetres over the ground (a solid's top, a deck's walking surface; 0 not known)"}
            if seen_doc:
                sdoc.update(seen_doc); sdoc["what"] += "; seenTops: the same, only as high as the walks' own cells or an ARCore plane stand on that square (0 where they saw none there; no height of the lidar's, none filled in)"
            if roof_under is not None:
                sdoc["roofUnder"] = enc_(roof_under)
                sdoc["what"] += "; roofUnder: 0 not a roof over open air (read kinds as ever), 15 to 254 a solid square that is a roof seen from below with open air under it, its underside in decimetres over the ground, 255 such a roof whose underside is not known (a solid block, as ever)"
            if deck_under is not None:
                sdoc["deckUnder"], sdoc["deckRoof"] = enc_(deck_under), enc_(deck_roof)
                sdoc["what"] += "; deckUnder: 0 none, else a solid square that is one only for a ceiling the walks saw from below, with a deck's boards under it: their walking surface in decimetres over the ground; deckRoof: on those squares the ceiling's underside in decimetres over the ground (0 not known, or under 5 ft over the boards). Whether the ceiling is real is not known"
            if "inside-by-walls" in STUDY and lidar_b is not None:      # BUILT, NOT SEEN: which solid squares nobody saw, so that no reader takes them for a look
                bn_ = np.where(sk_ == 4, np.where(inside_sq, 1, np.where(inside8, 2, 0)), 0).astype(np.uint8); sdoc["builtNotSeen"] = enc_(bn_)
                sdoc["what"] += f"; builtNotSeen: 1 a solid square nobody saw, filled because the walks' own walls shut it in (its top is theirs), 2 one filled because it lies within {WALLS_FILL_FT} ft of walls all round, 0 any other"
            json.dump(sdoc, open(os.path.join(os.path.dirname(keep) or ".", "structures.json"), "w"))
            gwhy_ = __import__("own_ground").end(i0, j0, W, H, CELL) if "ground-why" in UNDER_WORDS else None      # (docs/TWIN-TUNING.md 6.108)
            if "tops" in STUDY:      # the bench alone (tune_tops.py; docs/TWIN-TUNING.md 6.60), off by default: how each solid square was made and where its top came from, in a file beside; the map's own files are not touched
                __import__("tune_tops").dump({**globals(), **locals()}, os.path.join(os.path.dirname(keep) or ".", "square-tops.npz"))
            print(f"     The built things for the fused model: {int((sk_ == 6).sum() * SQ):,} sq ft where the lidar's built thing is not; {int((sk_ == 4).sum() * SQ):,} sq ft solid (tops in the middle {np.median(tp_[sk_ == 4]) / 10 * FT if (sk_ == 4).any() else 0:.0f} ft), {int((sk_ == 5).sum() * SQ):,} sq ft open (boards in the middle {np.median(tp_[sk_ == 5]) / 10 * FT if (sk_ == 5).any() else 0:.1f} ft up); kept as structures.json ({os.path.getsize(os.path.join(os.path.dirname(keep) or '.', 'structures.json')) / 1e3:.0f} KB).")
            # THE GROUND'S OWN HEIGHT, A SQUARE AT A TIME (2026-12-02; the owner: "are 2d map squares fixed to their true
            # elevation? So when the water map and shade map get them, they'll be able to adjust their elevations
            # accordingly?"). They were not: every height in these files is OVER THE GROUND, and the walks' own ground
            # (terrain_of: each walk's ground set on the others') went only into the 3D file. Kept here beside the
            # squares: centimetres over the lowest square stood on, two bytes a square, only where a walk stood (the 3D
            # file's fill from the nearest is not in it). It is the walks' own shape of the ground, not an elevation
            # above sea level: a reader sets it on its own ground by the middle of the differences.
            ground_doc = {}
            if CLOUD_ON:
                try:
                    tg_ = terrain_of(CLOUD_MAP, i0, j0, W, H)
                    if tg_ is not None and tg_[3].any():
                        gh_ = tg_[0]; hv_ = tg_[3]; lo_ = float(gh_[hv_].min())
                        gc_ = np.where(hv_, np.clip(np.round((gh_ - lo_) * 100), 0, 65534), 65535).astype("<u2")
                        ground_doc = {"ground": base64.b64encode(zlib.compress(gc_.tobytes(), 9)).decode(), "groundNotSeen": 65535,
                                      "groundWhat": "TWO bytes a square (little-endian), rows south to north: the ground's own height in centimetres over the lowest square a walk stood on; 65535 where no walk stood. "
                                                    "The walks' own shape of the ground (each walk's ground set on the others'), not an elevation above sea level: set it on your own ground by the middle of the differences. "
                                                    "Every other height in these files is over the ground under it."}
                        # THE PASSES, FOR THE TRUST A SQUARE AT A TIME (2026-12-08, docs/SCAN-PLAN.md 186; the owner: "Can you
                        # explain why the ground height isn't being used for the other maps? That is, after-all, the whole
                        # point of this"). Each walk's ground on the squares in its OWN frame (its near looks' stretches
                        # where it has them, its pictures' fitted ground where not), for scan/tools/ground-fix.mjs: the
                        # rule (hold each walk's wander, pool, believe a square two passes agree on) is
                        # public/lib/walk-ground.js poolPasses and nowhere else. Kept beside the map in the run only.
                        try:
                            po_ = {}
                            terrain_of(CLOUD_MAP, i0, j0, W, H, mode="looks", out=po_)
                            b64_ = lambda a_, t_: base64.b64encode(zlib.compress(np.ascontiguousarray(a_, t_).tobytes(), 6)).decode()
                            wl_ = []
                            for q_, (u_, m_) in sorted((po_.get("per") or {}).items()):
                                d_ = {"k": b64_(u_, "<i4"), "z": b64_(m_, "<f4")}
                                if q_ in (po_.get("stretch") or {}):
                                    sk_2, sz_2 = po_["stretch"][q_]; d_["sk"] = b64_(sk_2, "<i4"); d_["sz"] = b64_(sz_2, "<f4")
                                    if (po_.get("loose") or {}).get(q_) is not None and po_["loose"][q_].any():
                                        d_["loose"] = b64_(po_["loose"][q_], "|u1")      # a byte a pass: 1 of a part nothing tied to the other walks
                                d_["walk"] = str(CLOUD_MAP[q_]["name"])      # whose it is: ground-fix.mjs --laid
                                wl_.append(d_)
                            json.dump({"v": 1, "cellM": CELL, "i0": int(i0), "j0": int(j0), "w": int(W), "h": int(H), "walks": wl_},
                                      open(os.path.join(os.path.dirname(keep) or ".", "ground-passes.json"), "w"))
                            print(f"     THE GROUND'S PASSES kept for the trust a square at a time: {len(wl_)} walks, {sum(1 for d_ in wl_ if 'sk' in d_) - len(po_.get('fit_stretch') or ())} by their near looks' stretches, {len(po_.get('fit_stretch') or ())} by stretches of their pictures' fitted ground (ten pictures a stretch).")
                        except Exception as e_:
                            print(f"     THE GROUND'S PASSES: not kept ({type(e_).__name__}: {str(e_)[:80]}).")
                        print(f"     THE GROUND'S OWN HEIGHT, kept a square at a time: {int(hv_.sum()):,} squares stood on, {(float(gh_[hv_].max()) - lo_) * FT:.1f} ft from the lowest to the highest.")
                except Exception as e_:
                    print(f"     THE GROUND'S OWN HEIGHT: not kept ({type(e_).__name__}: {str(e_)[:80]}).")
            json.dump({"v": 1, "cellM": CELL, "i0": i0, "j0": j0, "w": int(W), "h": int(H), "from": "the walk's ground points by the phone's own labels",
                       "what": "one byte a square, rows south to north: 0 not called, 1 grass, 2 paved, 3 porous ground: bare soil, woodchips, moss (a patch of 4 sq ft or more), 4 solid structure (walls, pillars: where a building stands on the ground), 5 open structure (a deck's boards: rain passes through), 6 a pool, 7 a roof over open air (the eaves, a porch's roof); 9 grass and 10 paved GUESSED (a gap filled, not seen)", "enc": "zlib+base64",
                       "kinds": base64.b64encode(zlib.compress(g8.tobytes(), 9)).decode(), **det_doc, **fence_doc, **ground_doc}, open(keep, "w"))
            print(f"     Kept for the start page's map: {os.path.basename(keep)} ({os.path.getsize(keep) / 1e3:.0f} KB).")
            if cloud_out:
                try:
                    wall_study()
                except Exception as e_:
                    print(f"  THE WALLS, POINT BY POINT: not measured ({type(e_).__name__}).")
                write_cloud(cloud_out, g8, LK if lidar_b is not None else np.zeros((H, W), np.uint8), i0, j0, W, H, Ps)
    return 0


if __name__ == "__main__":
    sys.exit(main())
