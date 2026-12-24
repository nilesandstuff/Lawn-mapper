"""
WHERE THE TWIN'S OWN VIDEO SEES STRAIGHT THROUGH TO THE SKY (core session, 2026-12-23; docs/TWIN-TUNING.md 6.29).

sky_open.py finds, in an AR walk's photos, the air nothing stands in: a spot that stands in a clean hole of sky. It is judged
by the twin, and the twin can say "empty" or "something stands" of about 1 cell in 100 over 15 ft up. The same look, taken
by the twin's OWN frames (1280 across, cameras the video solver placed, two other days, another path), says "empty" of far more
air, and nothing of the AR's is in it: no photo, no label, no place.

    modal run scan/tools/tune_sky_modal.py --run <name> --out skyframes-<name>.npz [--step 3] [--limit N]
    python -I scan/tools/tune_sky_modal.py cells <skyframes.npz> <grid dir> <twin-map.json> <evidence dir> <out dir> [--blown 1] [--anyway]
    python -I scan/tools/tune_sky_modal.py merge <evidence dir> <out dir> [--sky <dir of sky-twin.u8>] [--captures 1|2] [--most 12]
    python -I scan/tools/tune_sky_modal.py --selftest

PART 1, `modal run` (4 cores, 8 GB, no GPU; reads the video volume and writes one file on it, tune/skyframes-<run>.npz).
Of every solver-placed frame of both captures, of each --step in a row the one the camera turned least in (a twig smeared
over ten pixels is a twig unseen), less the spells the solver wandered in (tune_locate_modal.py's), the frames of the
second capture that tune_locate_modal.py, solving them from the locked walk's alone, found to stand elsewhere, and those of the
locked walk whose camera stands or is turned otherwise in its solve than in its kept store (over 1 in or half a degree):
  1. WHERE A SKY MIGHT BE, WITH NO LABEL (seeds_of): patches of the picture whose rays rise well over the horizon by the
     frame's own camera (the twin's y is up), smooth, bright for that picture, not redder or greener than a sky is, and that
     lie on ONE smooth sheet of colour. Up to three such sheets are tried, the largest and highest first, and each stands or falls by 3.
  2. THE SKY ITSELF is sky_open.sky_of's (imported: one home): the pixels all three of whose colours lie on the sheet. Then,
     here only: what stands out from its own surroundings by more than the grain is no sky (`faint`: a twig too thin or too
     pale for the sheet, a snowy limb, a contrail); nothing under the horizon; and what is burnt out to white. A twig before
     a burnt sky leaves no mark in the picture, so white in a picture that is not all white (a low sun) is taken for no sky,
     and a frame whose sky is mostly white is kept with a mark and not heard unless asked (--blown 1).
  3. THE CHECK THAT MATTERS (asked_of_points): each connected piece of it is asked of the capture's own SURE solved points,
     wherever they stand in the view, hidden behind something or not: the sky is behind everything, so none may stand in a
     clean hole of it. A piece that holds over 1.5% of what it would hold if it were like the rest of the picture, or 30 of
     them and over 0.4%, or a knot of them in one place, is no sky: a wall, a window, an eave, a pale roof. A piece too few points
     would have stood in to tell is not believed either, unless it is high overhead. Where a sheet keeps some pieces and three
     others of it are refused, or more of it than is kept, the frame is left out. In a picture with few points over the horizon
     (under 100) only what is high overhead is believed, for a wall that runs into the sky may hold none of them by chance. Were
     no points used here, a bare white wall would pass (the selftest shows it).
  4. What is kept is the HOLE map (sky_open.hole): pixels to the nearest that is not sky.
  5. And, for tune_gap.py, HOW MUCH SKY each block of the picture shows (8 px of the kept picture, about a degree): a hole map throws away every gap narrower than 3 pixels, between
     bare twigs most of the light. Arrays gap_*, by themselves; the rest of the file is as it was without them. How it is read, and what is never asked, is told over `shares`.
THE LENS' BEND: the sky is found and the holes measured on the picture as it was taken, so no twig is blurred by a
straightening; then the ANSWER is laid on a straight picture of half the size (each of its pixels asks the pixel it came
from, and the hole is made less by the most the bend can stretch it). So whoever reads the file needs no bend. A frame is
then 640 x 360 bytes, 0.6 GB for the 2,500 or so of --step 3, and some 10 to 30 KB packed; the file is read off the volume in
pieces, so no limit on an answer's size is met. Over 0.9 GB (--step 1) the maps are halved once more, and it says so.

PART 2, `cells` (any runner): the fused grid's cells in the twin's frame, asked with sky_open._kernel, each capture by itself.
sky-twin.u8: how many captures (0, 1, 2) see EVERY quarter-metre piece of the cell in a clean hole of 0.15 m or more in radius
from two places; sky-twin-wide.u8 the same for 0.30 m; both at (r * w + c) * nz + l, as the evidence is. sky-twin.json: the rule
and the numbers printed. It stops when the evidence was made with another twin-map.json than the one given, or has the sky's word
in it already. WHAT ITS PROOFS ARE WORTH is printed beside them:
  (a) against the evidence's own verdicts: the same cameras and the same frames, but its depth pictures and matched lines, not
      its colours. A camera put wrong by the solve fools both; and step 3 above let a piece of sky stand by the same matched points
      that some of those verdicts are made of, so of "something stands, called open" this says less than is true.
  (b) one capture against the other: the OTHER capture's sure points (a thing stands there to 2 in; no frame of the capture asked
      had any part in them). Another day, another path. This is the number to believe. It says nothing of twigs no point is on;
      and the second capture was placed into the locked walk's solve, so a bend of that solve would be in both.
PART 3, `merge`: a copy of the evidence in which cells it had no word for (not those at the ground or a wall, nor set aside) that the
sky says are empty are EMPTY. Every verdict it had is kept.

WHAT NONE OF IT SAYS: that something stands anywhere; nor anything of a spot with a tree, a house or a cloud behind it.
AND IT IS NOT WHOLLY A SECOND OPINION ON sky_open.py: nothing of the AR's is in it, but the way of looking is the same. What no picture
shows against a sky (a twig too fine, a limb as pale as the cloud behind) both miss, so an AR cut judged by this alone looks
somewhat better than it is. The evidence's own verdicts, which this never overrules, are the check on that.
The files are PRIVATE. The log holds counts, shares, inches and seconds only.
"""
import json
import math
import os
import re
import shutil
import sys
import time

# BEFORE numpy: the sums library it comes with (OpenBLAS 0.3.29, in numpy 2.2.6) gives WRONG products when large ones are asked for from several Python threads at once: 31 of 100 on 2026-12-23, a sky's sheet
# up to 87 levels out over part of the picture, and nothing said. With one thread of its own it does not (look() tries it all the same before it trusts it)
os.environ["OPENBLAS_NUM_THREADS"] = "1"
import numpy as np  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import sky_open as SO  # noqa: E402

try:
    import modal
except ImportError:                       # `cells`, `merge` and the selftest run where there is no Modal
    modal = None

IN, FT = 39.3701, 3.28084
ROOT = "/v"
# these four as in tune_locate_modal.py, which has the reasons (docs/SCAN-PLAN.md 212); copied, for that file wants a GPU's image
LOCKED, SECOND = "1797627607573-mended2", "1797887116146-reg"
WANDER = (345.0, 890.0)                   # s of the second capture where its solve wandered
WEAK = (60.0, 180.0)                      # s of the locked walk where two paths part and which is wrong is not known
VET, VET_STEP = "tune/refs2-2-1536/vet.json", 2      # what its test of the second capture's cameras said, of every other frame: 0 is off

LOOK = dict(SO.KNOBS,                     # sky_of's own numbers are sky_open.py's, but for:
    seeds=60,                             # patches of the picture (8 px a side) a sheet of sky must be seen in: 0.4% of it
    # ---- where a sky might be
    seedlow=10.0,                         # degrees over the horizon a patch must be to begin a sky from
    smooth=3.0,                           # levels: a patch rougher than this (one standard deviation) is no sky; or 1.6 times the picture's smoother quarter, 5 at most
    red=10.0, green=8.0,                  # levels a sky may be redder than blue, greener than both
    bright=.5, blue=.3,                   # of the brightest a twentieth of what is over the horizon is: a sky is as bright as this, a blue one this
    jump=4.0,                             # levels between two patches side by side that part two pieces
    tries=3,
    # ---- what is taken out of it
    line=4.0, linemin=1.8,                # a mark is seen when it stands out by this many times the grain, or this many levels ...
    linepx=8,                             # ... over so many joined pixels
    white=250, burnt=.5,                  # all three colours over this: burnt out; and the share of a sky that makes the frame a burnt one
    turning=25.0,                         # degrees a second: a frame taken while turning faster is left out
    # ---- the check by the solved points
    sure=.05,                             # m, one standard error along its worst way: a sure point (tune_witness.sure_points)
    box=.10,                              # m: one point a box of this size
    first=1.0, last=60.0,                 # m from the camera
    stand=.10,                            # m: how wide a clean hole must stand round a point for it to speak against the sky ...
    camoff=.03, camaim=.06,               # ... beyond what the camera may be out by here (m, degrees)
    share=.015, few=3,                    # a piece is refused over this share of what it would hold, and so many points at least (or two, where they are a fifth of it) ...
    many=30, manyshare=.004,              # ... or by so many points, over this much smaller share (a true sky among fifteen thousand points has a few wrong ones in it)
    knot=4, knotshare=.10, tile=40,       # or by so many in one tile of the picture (px), a tenth of what that would hold
    told=5.0, high=35.0,                  # a piece that would hold fewer than this is not believed, unless its middle is so many degrees up
    wall=.05,                             # a wall as large as this share of the picture over 5 degrees must have been able to hold `told` points, or nothing lower than `high` is believed
    pieces=3,                             # so many refused pieces: the frame is left out
    check=1)
BLOCK, USE = 8, 3                         # px of a patch; and a hole narrower than this (px of the kept picture) is never of use and is not kept

SHARE = dict(                             # HOW MUCH SKY, BLOCK BY BLOCK (shares, below). Kept apart from LOOK, whose words are in the file as they were
    side=8,                               # px of the kept picture a block has a side: about a degree, 7 in at 33 ft and so a third of a cell of the fused grid
    curve=1,                              # 1: a colour is made light by the usual curve (sRGB's) before it is measured: half a pixel of twig is half the light, not half the number. 0: as it stands
    reach=9.0,                            # degrees from where the sky's colour is known: past it the sheet is a guess, and only what is dark whatever the sheet is asked
    grow=3, some=.04,                     # so many times over the colour is known from bits of it between the twigs, within reach of where it was: in this much of 8 x 8 pixels
    sure=.97,                             # of a block's pixels under `dark`: something stands there, however far the sheet
    near=2.5,                             # degrees from a piece refused or not told, and nearer to it than to a believed one: not asked, dark or light
    most=.125,                            # of a block's pixels that cannot be told what they are: over it the block is not asked
    bright=1.15, blue=.3, pale=1.2,       # times the sheet's light: brighter than a sky; how much bluer than a mix, a blue hole in a white one; and, in red, over which what stands before a blue sky is lit itself
    light=.45, rough=3.0,                 # over this much of the sky's light and smoother than this (levels): a cloud, a white wall, snow. A crown is never both
    full=247,                             # the sheet's own colour over this: burnt out, its light not known
    core=3.0, dark=.35, dull=.05)         # pixels (of a lens 1000 of them long) to anything light, and how light at most, for a pixel to say what the dark is; and the dark where none says
CELLS = dict(SO.KNOBS, off=.05, aim=.10, sd=1.0,      # what a camera may be out by (m, degrees), and how many times what twin-map.json says of its own sureness
             off2=.08,                    # the second capture's: solved from the locked walk's frames alone they stood 2 in off in the middle, 4 on 80%, that test's own error in it (TWIN-TUNING 6.2, 6.3)
             wide=.15, wider=.30, places=2, place=.5, blown=0, chunk=3_000_000)
PLANT, BUILT, EMPTY = 1, 2, 3             # tune_evidence.py's
LOCK = 3                                  # the lock box's fold: nothing of it is printed


# ---------------------------------------------------------------- the lens

class Lens:
    """One frame's lens (COLMAP's SIMPLE_RADIAL: a ray (x, y, 1) lands at f x (1 + k r2) + cx, a pixel's middle at its half), the ray
    of each of its pixels, and the straight picture 1/red its size that the answers are laid on."""

    def __init__(self, w, h, f, cx, cy, k, red=2):
        import cv2
        self.w, self.h, self.f, self.k, self.red = w, h, f, k, red
        u, v = np.meshgrid(np.arange(w) + .5, np.arange(h) + .5); xd, yd = (u - cx) / f, (v - cy) / f; x, y = xd.copy(), yd.copy()
        for _ in range(8):                                        # as tune_locate_modal.bend_out
            g = 1 + k * (x * x + y * y); x, y = xd / g, yd / g
        n = 1 / np.sqrt(x * x + y * y + 1); self.ray = np.stack([x * n, y * n, n], -1).astype(np.float32)
        self.small = cv2.resize(self.ray, (w // BLOCK, h // BLOCK), interpolation=cv2.INTER_AREA)
        self.rw, self.rh, self.rf, self.rcx, self.rcy = w // red, h // red, f / red, cx / red, cy / red
        u, v = np.meshgrid(np.arange(self.rw) + .5, np.arange(self.rh) + .5); x, y = (u - self.rcx) / self.rf, (v - self.rcy) / self.rf; r2 = x * x + y * y; g = 1 + k * r2
        i, j = np.floor(f * x * g + cx).astype(np.int64), np.floor(f * y * g + cy).astype(np.int64); self.inside = (i >= 0) & (j >= 0) & (i < w) & (j < h)
        self.at = np.where(self.inside, j * w + i, 0); self.rr = np.sqrt(r2).astype(np.float32); n = 1 / np.sqrt(r2 + 1); self.rray = np.stack([x * n, y * n, n], -1).astype(np.float32)

    def straight(self, hole):
        """The hole map of the picture as taken -> of the straight, reduced one. A length in the taken picture is a straight one stretched by up to
        1 + 3 k r2 (along the radius; with k under 0 by no more than 1): the most of that over the hole is what it is divided by, and the rest is let fall."""
        a = hole.ravel()[self.at].astype(np.float32); s = 1 + 3 * max(self.k, 0.) * (self.rr + a / self.f) ** 2
        a = np.floor(a / self.red / s); a[~self.inside] = 0; return a.astype(np.uint8)


# ---------------------------------------------------------------- the sky in one frame, with no label

def grey(I):
    """The mean of a picture's three colours, float32 (numpy's own over the last axis takes ten times as long)"""
    import cv2
    return cv2.transform(I, np.full((1, 3), 1 / 3, np.float32))


def seeds_of(img, lens, R, K):
    """WHERE A SKY MIGHT BE, by the picture and its camera alone -> up to K.tries grids of patches (ny, nx) bool, each lying on one sheet of colour"""
    import cv2
    ny, nx = lens.small.shape[:2]; I = img.astype(np.float32); L = grey(I); c = cv2.resize(I, (nx, ny), interpolation=cv2.INTER_AREA); l = c.mean(2)
    sd = np.sqrt(np.maximum(cv2.resize(L * L, (nx, ny), interpolation=cv2.INTER_AREA) - cv2.resize(L, (nx, ny), interpolation=cv2.INTER_AREA) ** 2, 0)); el = lens.small @ R[1].astype(np.float32); up = el > math.sin(math.radians(K["seedlow"]))
    if up.sum() < K["seeds"]:
        return []
    b, g, r = c[..., 0], c[..., 1], c[..., 2]; top = np.percentile(l[up], 95); bright = up & (l > .5 * top); q = np.percentile(sd[bright], 25) if bright.any() else 0.
    ok = up & (sd < min(5., max(K["smooth"], 1.6 * q))) & (r <= b + K["red"]) & (g <= np.maximum(b, r) + K["green"]) & (l >= np.where(b - r > 20, K["blue"], K["bright"]) * top) & (l > 50)
    ok = cv2.erode(ok.astype(np.uint8), np.ones((3, 3), np.uint8)) > 0
    # two patches side by side of different colour are not one piece (a wall before the sky)
    jump = np.zeros((ny, nx), np.float32); dx, dy = np.abs(np.diff(c, axis=1)).max(2), np.abs(np.diff(c, axis=0)).max(2); jump[:, :-1] = dx; jump[:-1] = np.maximum(jump[:-1], dy)
    y, x = np.mgrid[0:ny, 0:nx]; S = SO.sheet((x + .5) / nx * 2 - 1, (y + .5) / ny * 2 - 1); left, out = ok.copy(), []
    for _ in range(int(K["tries"])):
        n, lab, st, _ = cv2.connectedComponentsWithStats((left & (jump < K["jump"])).astype(np.uint8), connectivity=4)
        if n < 2:
            break
        weigh = np.bincount(lab.ravel(), (.2 + np.maximum(el, 0)).ravel(), n) * (st[:, cv2.CC_STAT_AREA] >= K["seeds"] / 2); weigh[0] = 0; j = int(weigh.argmax())
        if weigh[j] <= 0:
            break
        now = lab == j
        for turn in range(4):                                     # what else lies on its sheet: a level one first, for a small piece says nothing of how a sky curves
            m = 3 if turn == 0 else 6; B, *_ = np.linalg.lstsq(S[now][:, :m].astype(float), c[now].astype(float), rcond=None); d = np.abs(c - S[..., :m] @ B); s = np.maximum(1.4826 * np.median(d[now], 0), 1.); now = left & (d < np.clip(3 * s, 5, 9)).all(2)
            if now.sum() < 20:
                break
        if now.sum() >= K["seeds"]:
            out.append(now)
        left &= ~(now | (lab == j))
    return out


def faint(img, sky, K):
    """What stands out from its own surroundings in the sky, paler or darker, by more than the grain and over more than a speck: -> bool, not sky"""
    import cv2
    L = grey(img.astype(np.float32)); m = sky.astype(np.float32); D = cv2.blur(L * m, (15, 15)) / np.maximum(cv2.blur(m, (15, 15)), .05); d = np.where(sky, cv2.blur(L * m, (3, 3)) / np.maximum(cv2.blur(m, (3, 3)), .1) - D, 0); q = d[sky][::7]
    if len(q) < 200:
        return np.zeros_like(sky)
    hot = np.abs(d) > max(K["line"] * 1.4826 * float(np.median(np.abs(q - np.median(q)))), K["linemin"]); n, lab, st, _ = cv2.connectedComponentsWithStats(hot.astype(np.uint8), connectivity=8); big = st[:, cv2.CC_STAT_AREA] >= K["linepx"]; big[0] = False; return big[lab]


def sky_from(img, seed, lens, R, K):
    """One sheet's sky -> (bool picture, whether it is a burnt one) or None"""
    import cv2
    m = SO.sky_of(img, seed, K)
    if m is None:
        return None
    m &= (lens.ray @ R[1].astype(np.float32)) > math.sin(math.radians(K["level"]))
    if m.mean() < .003:
        return None
    white = cv2.blur((cv2.min(cv2.min(img[..., 0], img[..., 1]), img[..., 2]) >= K["white"]).astype(np.float32), (5, 5)) > .5; burnt = bool(white[m].mean() > K["burnt"])
    if not burnt and white.any():
        m &= cv2.dilate(white.astype(np.uint8), np.ones((31, 31), np.uint8)) == 0
    return m & ~faint(img, m, K), burnt


def in_view(P, C, R, lens, K):
    """The points in the straight, reduced picture -> their numbers, pixel (u, v), depth, how far, how high over level (sine)"""
    d = P - C; z = d @ R[:, 2]; r = np.sqrt((d * d).sum(1)); k = np.flatnonzero((z > .5) & (r > K["first"]) & (r < K["last"])); q = d[k] @ R[:, :2] / z[k][:, None]
    u, v = np.floor(q[:, 0] * lens.rf + lens.rcx).astype(np.int64), np.floor(q[:, 1] * lens.rf + lens.rcy).astype(np.int64); m = (u >= 0) & (v >= 0) & (u < lens.rw) & (v < lens.rh); k = k[m]
    return k, u[m], v[m], z[k], r[k], d[k, 1] / r[k]


def asked_of_points(H, lens, C, R, P, often, K):
    """EACH PIECE OF A FRAME'S SKY ASKED OF THE CAPTURE'S SURE POINTS (H: the straight, reduced hole map; P: the points, twin metres; often: how many of them a
    frame of this capture has over the horizon, in the middle). A point speaks against a piece when a clean hole `stand` wide would stand round it there. WHAT A PIECE
    WOULD HOLD if it were like the rest of the picture: each point in view over the horizon, put anywhere over the horizon by chance, times the share
    of that which lies so deep in this piece. -> (H with only the pieces believed, dict of counts; None when the frame is to be left out)"""
    import cv2
    n, lab, st, _ = cv2.connectedComponentsWithStats((H >= USE).astype(np.uint8), connectivity=8); area = st[:, cv2.CC_STAT_AREA].astype(np.int64); el = lens.rray @ R[1].astype(np.float32); over = el > math.sin(math.radians(5)); A = max(1, int(over.sum()))
    _, u, v, z, r, up = in_view(P, C, R, lens, K); need = 1 + (K["stand"] + K["camoff"] + math.radians(K["camaim"]) * r) * lens.rf / z; inn = H[v, u] >= need; pc = np.where(inn, lab[v, u], 0)
    deep = np.bincount((lab.ravel() * 256 + H.ravel()), minlength=n * 256).reshape(n, 256)[:, ::-1].cumsum(1)[:, ::-1]                    # px of each piece whose hole is so wide or wider
    k = up > math.sin(math.radians(5)); q = np.bincount(np.minimum(np.ceil(need[k]), 255).astype(np.int64), minlength=256); would = deep @ q / A; held = np.bincount(pc, minlength=n); held[0] = 0; mid = np.bincount(lab.ravel(), el.ravel(), n) / np.maximum(area, 1)
    keep = area >= 60; keep[0] = False
    if K["check"]:
        no = ((held >= K["few"]) & (held > K["share"] * would)) | ((held >= K["many"]) & (held > K["manyshare"] * would)) | ((held >= 2) & (held > .2 * would))
        # a knot of them in one tile: a wall that runs into a true sky
        t = K["tile"]; g = (v // t) * 1000 + u // t
        for a, m in zip(*np.unique(g[pc > 0], return_counts=True)) if (pc > 0).any() else ():
            if m >= K["knot"]:
                y, x = a // 1000 * t, a % 1000 * t; j = np.bincount(pc[(g == a) & (pc > 0)]).argmax(); here = int((lab[y:y + t, x:x + t] == j).sum()); no[j] |= m > K["knotshare"] * would[j] * here / max(1, area[j])
        few = (would < K["told"]) & ~((mid > math.sin(math.radians(K["high"]))) & (often * area / A >= K["told"]))
        no &= keep; blind = keep & few & ~no; keep &= ~no & ~blind; said = dict(refused=int(no.sum()), untold=int(blind.sum()), kept=int(keep.sum()), held=int(held[keep].sum()), would=float(would[keep].sum()), shares=[(float(held[j] / would[j]), bool(no[j])) for j in np.flatnonzero((area >= 60) & (would >= 60)) if j])
        if keep.any() and (no.sum() >= K["pieces"] or area[no].sum() > area[keep].sum()):
            return None, said
    else:
        said = dict(refused=0, untold=0, kept=int(keep.sum()), held=int(held[keep].sum()), would=float(would[keep].sum()), shares=[])
    H = np.where(keep[lab], H, 0).astype(np.uint8)
    # A PICTURE OF FEW POINTS. A wall of the sky's own colour runs into it as one piece, and where few points are in view the wall's part of it may hold none by chance while the piece as a whole seems well asked
    # (27 points over the horizon, all on a tree: a wall a twelfth of the picture was believed). There only what is high overhead is, its holes no wider than to where that ends
    if K["check"] and k.sum() * K["wall"] < K["told"] and H.any():
        H = np.minimum(H, SO.hole((H > 0) & (el > math.sin(math.radians(K["high"]))))); H[H < USE] = 0; said["bare"] = 1
    return H, said


# HOW MUCH OF THE SKY EACH BIT OF THE PICTURE SHOWS. A hole map throws away every gap narrower than 3 pixels, which between bare twigs is most of the light. The share of sky along a line of sight is what a
# crown lets pass (the "gap fraction" of forest ecology), so for each block of the straight picture two readings are kept and a word on whether it may be asked at all. WHAT WAS DECIDED, AND WHY:
#   (px)  the share of its pixels sky_of calls sky. It reads LOW in a crown: a gap must be joined to the open sky, and a pixel a twig darkens by 7 levels is gone whole.
#   (lit) each pixel's light between the picture's own dark (trunks and limbs near the sky) and the sheet of sky at that place, averaged. A pixel a twig half fills is half light, so twigs thinner than a pixel count for what
#         they stop, and BLOOM, BLUR AND SHARPENING only move light from one pixel to the next: the block's mean is right whatever they do. For that the light must be light, so the picture's curve is taken off first; and
#         blue is used, in which bark is darkest beside a sky (in red a limb in the sun is brighter than a blue sky; where one is, its own colour is found in the thick of it and reckoned with). It reads HIGH where what stands is pale:
#         snow on limbs, white bark, a haze. No single dark is right for a picture of dark trunks and white ones.
#   ASKED ONLY WHERE "NOT SKY" MEANS "SOMETHING STANDS THERE". Were only the doubtful LIGHT left out, the dark kept beside it would make every crown denser than it is; so where a place cannot be trusted it goes whole, dark and
#         light alike. 1: outside the picture as taken. 4: nearer to a piece of sky that was refused or not told than to a believed one, and within 2.5 degrees of it. 2: farther than 9 degrees from where the sky's colour is
#         known. It is known in a believed piece, and from there it is FOLLOWED IN BETWEEN THE TWIGS, 9 degrees at a time, by bits of that very colour: without this only the edges of a dense crown were ever asked (made-up wood: 64%
#         of the blocks, 13 points of light too open as a choice; with it 97% and none). Past it only what is dark from edge to edge is asked: no error of the sheet would make that a sky. And, by what it shows, 3: only what can
#         be neither sky nor a crown before a sky: brighter than the sheet, bluer than a mix of the two, white before a blue sky, or light and smooth yet not the sheet's colour (the edge of a cloud, a white wall, snow on a
#         roof, a burnt place). tune_gap.py says what the answer would be were all of 2, 3 and 4 sky, and were none of it.
# WHAT CANNOT BE MENDED HERE: a frame is in the file only when a sky was found in it, so a view with none, under something dense, is never asked (the cameras of those are kept: gap_no_*).

def light(v, curve=1):
    """A colour's number (0 to 255) -> light, 0 to 1"""
    v = np.asarray(v, np.float32) / 255; return v if not curve else np.where(v <= .04045, v / 12.92, ((np.maximum(v, 0) + .055) / 1.055) ** 2.4).astype(np.float32)


def blocks_of(lens, side):
    """Which block of the straight picture each pixel of the picture as taken lies in, and which pixel of it (-1: outside) -> dict(at, back, shape (ny, nx), whole: the blocks wholly in the picture as taken, f, cx, cy in blocks)"""
    if getattr(lens, "blocks", None) is None:
        u, v = lens.ray[..., 0] / lens.ray[..., 2] * lens.rf + lens.rcx, lens.ray[..., 1] / lens.ray[..., 2] * lens.rf + lens.rcy; ny, nx = lens.rh // side, lens.rw // side; i, j = np.floor(u).astype(np.int64), np.floor(v).astype(np.int64)
        ok = (i >= 0) & (j >= 0) & (i < lens.rw) & (j < lens.rh); inb = ok & (i < nx * side) & (j < ny * side); lens.blocks = dict(at=np.where(inb, j // side * nx + i // side, -1), back=np.where(ok, j * lens.rw + i, -1), shape=(ny, nx),
            whole=lens.inside[:ny * side, :nx * side].reshape(ny, side, nx, side).all((1, 3)), f=lens.rf / side, cx=lens.rcx / side, cy=lens.rcy / side)
    return lens.blocks


def shares(img, skies, doubt, B, f, K):
    """img as taken (BGR, u8); skies: of each believed sheet (its sky by sky_of, the middle of its believed pieces), bool pictures; doubt: the pieces refused or not told; B: blocks_of's; f: the lens' length in its pixels
    -> dict(px, lit (0 to 250: the share of sky by each reading), ask (0: asked, else why not), dark: the picture's dark, as a share of its sky)"""
    import cv2
    h, w = img.shape[:2]; I = img.astype(np.float32); gw, gh = max(2, w // 8), max(2, h // 8); small = lambda a: cv2.resize(np.asarray(a, np.float32), (gw, gh), interpolation=cv2.INTER_AREA); big = lambda a, how=cv2.INTER_LINEAR: cv2.resize(a, (w, h), interpolation=how)  # noqa: E731
    dist = lambda m: cv2.distanceTransform((~m).astype(np.uint8), cv2.DIST_L2, 3) if m.any() else np.full(m.shape, 1e9, np.float32)  # noqa: E731
    near, bad = np.min([dist(c) for _, c in skies], 0), dist(doubt); reach, by = (f * math.tan(math.radians(K[a])) for a in ("reach", "near")); beside = (bad < near) & (bad <= by); free = small(beside) < .01; gy, gx = np.mgrid[0:gh, 0:gw]; X = SO.sheet((gx + .5) / gw * 2 - 1, (gy + .5) / gh * 2 - 1).astype(float); sheets = []
    for m, c in skies:
        # ITS SHEET ONCE MORE, by the pieces believed: never past what the sky itself shows by more than a little; and what it misses by there, smoothed, as far as there is sky to say. THEN GROWN: where within `reach` of what is
        # known of it bits of the very colour show between the twigs, the sheet is known there too, and reaches on from there. Not beside a piece refused or not told
        n = small(c); C = small(I * c[..., None]) / np.maximum(n, 1e-3)[..., None]
        for turn in range(int(K["grow"]) + 1):
            q = n > .02; q = q if q.any() else n >= n.max(); t = 6 if (n > .5).sum() >= 150 else 3 if q.sum() >= 30 else 1; v = np.sqrt(np.minimum(1, 2 * n[q]))[:, None]; E, *_ = np.linalg.lstsq(X[q][:, :t] * v, C[q] * v, rcond=None); s = np.clip(X[..., :t] @ E, C[q].min(0) - 3, C[q].max(0) + 3).astype(np.float32)
            W = cv2.GaussianBlur(n, (0, 0), 4); s += cv2.GaussianBlur(((C - s) * (n * q)[..., None]).astype(np.float32), (0, 0), 4) / (W + .05)[..., None]
            if turn < K["grow"]:
                d = I - big(s); on = (np.abs(d) < LOOK["oddmin"]).all(2) & (np.abs(d.mean(2)) < LOOK["darkmin"] / 2); v = small(on); new = (v > K["some"]) & (v > n) & free & (dist(q) * 8 <= reach); C[new] = (small(I * on[..., None]) / np.maximum(v, 1e-3)[..., None])[new]; n = np.where(new, v, n)
        sheets.append((dist(q) * 8, s, m))
    D = np.stack([d for d, _, _ in sheets]); who = D.argmin(0); S = np.take_along_axis(np.stack([s for _, s, _ in sheets]), who[None, ..., None], 0)[0]; known = big((D.min(0) <= reach).astype(np.uint8), cv2.INTER_NEAREST) > 0; sky = np.any([m for _, _, m in sheets], 0) & ~beside; a = 0 if np.percentile(S[D.min(0) <= reach][:, 0], 95) <= K["full"] else 1                 # (blue; green where the sky's blue is burnt out)
    L, T, S = light(np.arange(256), K["curve"])[img], big(light(S, K["curve"])), big(S); bb, r = (L[..., j] / np.maximum(T[..., j], .01) for j in (0, 2)); Ib, Ir = I[..., 0], I[..., 2]; wide = lambda m: cv2.blur((m & ~sky).astype(np.float32), (5, 5)) > .5  # noqa: E731
    blue = a == 0 and np.median((T[..., 0] - T[..., 2])[known][::29]) > .1; lit_ = (r > K["pale"]) & (bb < 1.05) if blue else np.zeros((h, w), bool); thick = cv2.distanceTransform(((L[..., a] < .4 * T[..., a]) | lit_).astype(np.uint8), cv2.DIST_L2, 3) >= max(2.5, K["core"] * f / 1000); core = thick & known & ~beside; own = L[core & lit_]
    core &= L[..., a] < K["dark"] * T[..., a]; d = np.median(L[core], 0) if core.sum() >= 200 else K["dull"] * np.median(T[::9, ::9].reshape(-1, 3), 0); b = (L[..., a] - d[a]) / np.maximum(T[..., a] - d[a], .02)
    if len(own) >= 200:                                           # BEFORE A BLUE SKY, WHAT IS LIT ITSELF (snow, a limb in the sun: brighter than the sky in red and in blue not, as a cloud is) would by its blue alone pass for part of a sky. Its own colour is known from the thick of it, so blue less so much of red says how much sky is in a pixel
        c = np.median(own, 0); c = min(1., c[0] / max(c[2], .01)); b = np.where(lit_, np.minimum(b, (L[..., 0] - c * L[..., 2]) / np.maximum(T[..., 0] - c * T[..., 2], .05)), b)
    # what can be neither sky nor something before a sky: over 5 x 5 pixels, for sharpening draws a line brighter than the sky beside every twig
    odd = wide(b > K["bright"]) | wide((bb > .8) & (np.abs(Ib - Ir) < 15) & (S[..., 0] - S[..., 2] > 30)) | wide((bb > K["light"]) & (r < bb - K["blue"]) & (Ib - Ir > 20)) | (S[..., a] > K["full"])
    g = I.mean(2); sd = np.sqrt(np.maximum(small(g * g) - small(g) ** 2, 0)); flat = (sd < K["rough"]) & (small(np.clip(b, 0, 2)) > K["light"]) & (small(sky) < .2) & (small((np.abs(I - S) < LOOK["oddmin"]).all(2)) < .5); odd |= big(flat.astype(np.uint8), cv2.INTER_NEAREST) > 0
    at = B["at"].ravel(); k = at >= 0; at = at[k]; n = B["shape"][0] * B["shape"][1]; of = lambda v: np.bincount(at, v.ravel()[k], n) / np.maximum(np.bincount(at, minlength=n), 1)  # noqa: E731
    lit, px, od, far, z4, dark = of(np.clip(b, -.25, 1.25)), of(sky), of(odd), of(~known), of(beside), of(b < K["dark"]); ask = np.zeros(n, np.uint8); ask[od > K["most"]] = 3; ask[z4 > K["most"]] = 4; ask[(far > .5) & (dark < K["sure"])] = 2; ask[~B["whole"].ravel()] = 1
    return dict(px=np.round(250 * np.clip(px, 0, 1)).astype(np.uint8), lit=np.round(250 * np.clip(lit, 0, 1)).astype(np.uint8), ask=ask, dark=float(d[a] / max(1e-3, np.median(T[known][::29, a]))))


def look_at(path, lens, C, R, P, often, K, share=None):
    """One frame -> (hole map, burnt, share of the picture that is sky) or the word why not; and what the points said (with the sky block by block: shares)"""
    import cv2
    # (imread would say a missing file's name in a public log)
    img = path if not isinstance(path, str) else cv2.imdecode(np.fromfile(path, np.uint8), cv2.IMREAD_COLOR | cv2.IMREAD_IGNORE_ORIENTATION) if os.path.exists(path) and os.path.getsize(path) else None
    if img is None or img.shape[:2] != (lens.h, lens.w):
        return "no picture of its lens' size", {}
    S = seeds_of(img, lens, R, K); why, said, got = "nothing like a sky in it", dict(refused=0, untold=0, held=0, would=0., shares=[]), []; every = []
    for s in S:                                                   # (a trunk or a cloud may part one sky into two sheets: each that its points believe is kept)
        m = sky_from(img, s, lens, R, K)
        if m is None:
            continue
        H0 = lens.straight(SO.hole(m[0])); H, x = asked_of_points(H0, lens, C, R, P, often, K); every.append((H0, H, m[0]))
        for a in ("refused", "untold", "shares"):
            said[a] += x[a]
        said["bare"] = max(said.get("bare", 0), x.get("bare", 0))
        if H is None:
            return "several pieces its own points refuse", said
        if H.any():
            got.append((H, m[1], x))
        else:
            why = "its own points refuse it" if x["refused"] else "too few points to tell" if x["untold"] or x.get("bare") else why
    # a white sheet beside one that is not white is glare, a burnt cloud or a wall in the sun: only by itself is it a sky, and then a burnt one
    burnt = all(q[1] for q in got); got = [q for q in got if burnt or not q[1]]
    if not got or np.mean(np.any([q[0] > 0 for q in got], 0)) < .003:
        return why, said
    H = np.max([q[0] for q in got], 0); said["held"], said["would"] = (sum(q[2][a] for q in got) for a in ("held", "would")); said["blocks"] = blocks(img, lens, every, got, H, dict(SHARE, **(share or {}))); return (H, burnt, float((H > 0).mean())), said


def blocks(img, lens, every, got, H, K):
    """shares() of a frame look_at has read. every: of each sheet tried (its holes, those believed, its sky); got: the sheets kept; H: the holes kept"""
    import cv2
    B = blocks_of(lens, SHARE["side"]); back = B["back"]; up = lambda a: np.where(back >= 0, a.ravel()[back], False); kept = [id(q[0]) for q in got]; doubt = np.zeros(H.shape, bool)  # noqa: E731
    for H0, _, _ in every:                                        # a piece large enough to have been asked of the points and not believed, whichever way
        _, lab, st, _ = cv2.connectedComponentsWithStats((H0 >= USE).astype(np.uint8), connectivity=8); large = st[:, cv2.CC_STAT_AREA] >= 60; large[0] = False; doubt |= large[lab] & (H == 0)
    return shares(img, [(m, up(h > 0)) for _, h, m in every if id(h) in kept], up(doubt), B, lens.f, K)


# ---------------------------------------------------------------- the two captures, read off the volume

def captures(root, say=print):
    """The two captures one after the other (one solve in memory at a time), in the twin's frame, as tune_locate_modal._references lays them: the frame and
    metres are the locked walk's kept depth store's; the second is laid on it by the old frames its solve holds too. Read by tune_witness.Model, whose
    points are wanted as well. -> dict(set, paths, t, R, C (the camera to the twin), lens [(w, h, f, cx, cy, k)], M, row, sim (the solve to the twin))"""
    import tune_witness as TW
    quiet = lambda *a, **k: None  # noqa: E731
    num = lambda n: int(re.search(r"(\d+)\.jpg$", n).group(1))  # noqa: E731

    def lens_of(M, row):
        L = [M.lens[int(M.cam[i])] for i in row]
        if any(l["kind"] not in (0, 1, 2, 3, 4) or abs(l["k2"]) > 1e-3 or abs(l["fx"] / l["fy"] - 1) > 2e-3 for l in {id(l): l for l in L}.values()):
            raise RuntimeError("the solve's lens is of a kind this file does not straighten (one length, one bend)")
        return [(l["w"], l["h"], l["fx"], l["cx"], l["cy"], l["k1"]) for l in L]

    def turned(A, B):
        """Degrees between the turns A and B (n,3,3), one by one"""
        return np.degrees(np.arccos(np.clip((np.einsum("nij,nij->n", A, B) - 1) / 2, -1, 1)))
    b = f"{root}/{LOCKED}"; M = TW.Model(open(f"{b}/best.txt").read().strip(), quiet); names = sorted(M.names); row = np.array([M.row[n] for n in names]); W = np.load(f"{b}/out/store/c2w.npy").astype(np.float64)
    if len(W) != len(names):
        raise RuntimeError(f"the locked walk's store holds {len(W)} frames, its solve {len(names)}: not one to one")
    sim = TW.similarity(M.c[row], W[:, :3, 3]); far = lambda: np.linalg.norm(sim[0] * (M.c[row] @ sim[1].T) + sim[2] - W[:, :3, 3], axis=1); off = far(); q = off <= max(.05, 3 * np.median(off)); sim = TW.similarity(M.c[row[q]], W[q, :3, 3]); off = far(); deg = turned(np.einsum("ij,nkj->nik", sim[1], M.R[row]), W[:, :3, :3])
    if np.median(off) > .005 or np.median(deg) > .5:              # (a camera read inside out stands in the right place: only its turn tells)
        raise RuntimeError(f"the store's frames are not the solve's in order (they lie {np.median(off):.3f} m and {np.median(deg):.1f} deg apart in the middle)")
    lost = (off > 1 / IN) | (deg > .5)                            # as tune_witness.Store: which of its two places is right is not known, and its points were placed by the one, its sky would be by the other
    fps = float(open(f"{b}/fps.txt").read()) if os.path.exists(f"{b}/fps.txt") else 4.0; say(f"the locked walk: {len(names):,} frames the solver placed; they land on its kept depth pictures' cameras within {np.median(off) * IN:.2f} in and {np.median(deg):.3f} deg; {int(lost.sum()):,} over an inch or half a degree from there are not used")
    stood = {n: W[i] for i, n in enumerate(names)}
    yield dict(set=0, paths=[f"{b}/frames/{n}" for n in names], t=np.array([num(n) / fps for n in names]), R=W[:, :3, :3], C=W[:, :3, 3], lens=lens_of(M, row), M=M, row=row, sim=sim, lost=lost)
    del M
    b = f"{root}/{SECOND}"; M = TW.Model(open(f"{b}/best.txt").read().strip(), quiet); both = [n for n in M.names if not n.startswith("new/") and n in stood]; A, B = np.array([M.c[M.row[n]] for n in both]).reshape(-1, 3), np.array([stood[n][:3, 3] for n in both]).reshape(-1, 3)
    if len(both) < 10:
        raise RuntimeError(f"only {len(both)} of the locked walk's frames are in the second capture's solve: it cannot be laid on the twin")
    off_t = np.zeros(0)
    if os.path.exists(f"{root}/{VET}"):                           # its list goes by every other frame of each capture, in order of name
        v = np.array(json.load(open(f"{root}/{VET}"))["vet"]); m = len(stood); a = -(-m // VET_STEP); new = sorted(n for n in M.names if n.startswith("new/"))[::VET_STEP]
        if len(v) == a + len(new):
            off_t = np.array([num(n) / 4.0 for n, x in zip(new, v[a:]) if x == 0]); say(f"the second capture's cameras as tested against the locked walk's frames alone: {int((v[a:] == 1).sum()):,} kept, {len(off_t):,} off, the rest not told; none within a second of one that is off is used")
        else:
            say("(the kept test of the second capture's cameras is of another set of frames: not used)")
    s, R, T = TW.similarity(A, B); st = np.linalg.norm(s * (A @ R.T) + T - B, axis=1) < .10; sim = s, R, T = TW.similarity(A[st], B[st]); off = np.linalg.norm(s * (A @ R.T) + T - B, axis=1); deg = np.median(turned(np.einsum("ij,nkj->nik", R, M.R[[M.row[n] for n in both]]), np.array([stood[n][:3, :3] for n in both])))
    if np.median(off) > .10 or deg > .5:
        raise RuntimeError(f"the locked walk's frames in the second capture's solve do not stand as they did ({np.median(off):.2f} m, {deg:.1f} deg in the middle): it cannot be laid on the twin")
    new = sorted(n for n in M.names if n.startswith("new/")); row = np.array([M.row[n] for n in new]); say(f"the second capture: {len(new):,} frames the solver placed; the {len(both):,} old ones it holds land within {np.median(off) * IN:.2f} in and {deg:.3f} deg of where they stood")
    yield dict(set=1, paths=[f"{b}/frames/{n}" for n in new], t=np.array([num(n) / 4.0 for n in new]), R=np.einsum("ij,nkj->nik", R, M.R[row]), C=s * (M.c[row] @ R.T) + T, lens=lens_of(M, row), M=M, row=row, sim=sim, off=off_t)


def turning(R, t):
    """Degrees a second each frame was turned at, by the frames before and after it (time in order)"""
    n = len(t); a, b = np.maximum(np.arange(n) - 1, 0), np.minimum(np.arange(n) + 1, n - 1); c = (np.einsum("nij,nij->n", R[a], R[b]) - 1) / 2; return np.degrees(np.arccos(np.clip(c, -1, 1))) / np.maximum(t[b] - t[a], 1e-3)


def threads_ok(pool, jobs):
    """Do numpy's products come out right from several threads at once? (See the note over its import: another file may have loaded numpy first)"""
    g = np.random.default_rng(0); a, b = g.normal(size=(720 * 1280, 6)), g.normal(size=(6, 3)); right = np.einsum("ij,jk->ik", a, b); return all(pool.map(lambda _: np.abs(a @ b - right).max() < 1e-6, range(8 * jobs)))


def look(root, step=3, limit=0, red=2, jobs=4, K=None, say=print, most=900e6, share=None):
    """PART 1's work -> the arrays of the file, and dict(counts) for the log"""
    from concurrent.futures import ThreadPoolExecutor

    import cv2
    import tune_witness as TW
    cv2.setNumThreads(1); K = dict(LOOK, **(K or {})); t0 = time.time(); out, pts, told = [], [], []; pool = ThreadPoolExecutor(jobs); lost = []
    if jobs > 1 and not threads_ok(pool, jobs):
        say("  (numpy's products come out wrong from several threads here: one frame at a time)"); pool = ThreadPoolExecutor(1)
    for cap in captures(root, lambda s: say(f"[{time.time() - t0:4.0f} s] {s}")):
        o = np.argsort(cap["t"], kind="stable"); t = cap["t"][o]; spell = WANDER if cap["set"] else WEAK; ok = (t < spell[0]) | (t > spell[1])
        if "lost" in cap:
            ok &= ~cap["lost"][o]
        for x in cap.get("off", ()):
            ok &= np.abs(t - x) > 1.
        rate = turning(cap["R"][o], t); name = "the second capture" if cap["set"] else "the locked walk"
        # one of each `step` in a row, the one the camera turned least in
        took = [g[np.argmin(np.where(ok[g], rate[g], np.inf))] for g in np.array_split(np.arange(len(o)), max(1, math.ceil(len(o) / step))) if ok[g].any()]; fast = [i for i in took if rate[i] > K["turning"]]; took = [i for i in took if rate[i] <= K["turning"]]
        if limit:
            took = took[:: max(1, math.ceil(len(took) / limit))]
        # ITS SURE POINTS, placed by the frames outside the spell alone (so neither capture speaks through the other)
        P = TW.sure_points(cap["M"], cap["row"][o[ok]], cap["sim"], most=K["sure"]); all_ = len(P); P = P[np.unique(np.floor(P / K["box"]).astype(np.int64), axis=0, return_index=True)[1]] if len(P) else np.zeros((0, 3)); cap["M"] = None
        if len(P) < 200:
            say(f"  {name}: only {len(P):,} sure points: nothing could be checked, so nothing of it is kept"); continue
        lenses = {}; L = [lenses.setdefault(cap["lens"][o[i]], None) or cap["lens"][o[i]] for i in took]
        for l in lenses:
            lenses[l] = Lens(*l, red)
        some = took[:: max(1, len(took) // 80)]; often = float(np.median([(in_view(P, cap["C"][o[i]], cap["R"][o[i]], lenses[cap["lens"][o[i]]], K)[5] > math.sin(math.radians(5))).sum() for i in some])) if some else 0.
        say(f"[{time.time() - t0:4.0f} s] {name}: {len(o):,} frames, {int((~ok).sum()):,} left out where the solver wandered, or may have, or a camera stands in two places; of each {step} the stillest: {len(took) + len(fast):,}, {len(fast)} turned too fast{f'; every so many of them, {len(took)} (a trial)' if limit else ''}. {all_:,} sure points of its own, {len(P):,} a 4 in box apart; {often:,.0f} of them in a picture over the horizon, in the middle.")
        got = list(pool.map(lambda a: look_at(cap["paths"][o[a[0]]], lenses[a[1]], cap["C"][o[a[0]]], cap["R"][o[a[0]]], P, often, K, share), zip(took, L))); why = {}
        for i, l, (g, s) in zip(took, L, got):
            told.append(s)
            if isinstance(g, str):
                why[g] = why.get(g, 0) + 1; Z = lenses[l]; b = blocks_of(Z, SHARE["side"]); lost.append(dict(C=cap["C"][o[i]], R=cap["R"][o[i]], f=b["f"], cx=b["cx"], cy=b["cy"], h=b["shape"][0], w=b["shape"][1], set=cap["set"], t=t[i], why=WHY_NOT.get(g, 9)))
            else:
                Z = lenses[l]; out.append(dict(C=cap["C"][o[i]], R=cap["R"][o[i]], f=Z.rf, cx=Z.rcx, cy=Z.rcy, w=Z.rw, h=Z.rh, set=cap["set"], t=t[i], blown=g[1], sky=g[2], hole=g[0], blk=(s.pop("blocks"), blocks_of(Z, SHARE["side"]))))
        mine = [x for x in out if x["set"] == cap["set"]]; tot = lambda a: sum(s.get(a, 0) for _, s in got)  # noqa: E731
        say(f"[{time.time() - t0:4.0f} s]   ITS SKY READ IN {len(mine):,}, {SO.cuts([100 * x['sky'] for x in mine], d=0)}% of the picture (20 / 50 / 80%), {sum(x['blown'] for x in mine)} of them burnt out to white (marked); not in {len(got) - len(mine):,}: {', '.join(f'{a} {b}' for a, b in sorted(why.items(), key=lambda q: -q[1])) or '-'}.")
        say(f"    pieces of sky its own points refuse {tot('refused'):,}, too few points to tell {tot('untold'):,}; {tot('bare'):,} pictures had so few points over the horizon that only what is high overhead was believed; in what is kept {tot('held'):,} points stand, where {tot('would'):,.0f} would if it were like the rest of the pictures ({100 * tot('held') / max(1, tot('would')):.2f}%).")
        w = np.array([x for _, s in got for x in s.get("shares", [])]).reshape(-1, 2)
        if len(w):                                                # is the line between them drawn where few pieces are?
            h = np.histogram(w[:, 0], [0, .002, .004, .008, .015, .03, .06, .15, np.inf])[0]; say(f"    of the {len(w):,} pieces that would hold 60 or more, what they do hold: under 0.2% {h[0]:,}, to 0.4% {h[1]:,}, 0.8% {h[2]:,}, 1.5% {h[3]:,}, 3% {h[4]:,}, 6% {h[5]:,}, 15% {h[6]:,}, more {h[7]:,} (over 1.5% is refused, or 30 points and 0.4%, or a knot of them: {int(w[:, 1].sum()):,}).")
        b = [(x["blk"][0], over_(x["blk"][1], x["R"], 25)) for x in mine if not x["blown"]]
        if b:
            a, l, p = (np.concatenate([q[k][v] for q, v in b]) for k in ("ask", "lit", "px")); m = a == 0; n = max(1, len(a)); say(f"    THE SKY BLOCK BY BLOCK (about a degree each; tune_gap.py), 25 degrees up and more, burnt pictures left out: {len(a):,} blocks, asked {100 * m.mean():.0f}%; not asked: past the picture's edge {100 * (a == 1).sum() / n:.0f}%, over {SHARE['reach']:.0f} degrees from any believed sky {100 * (a == 2).sum() / n:.0f}%, beside a piece refused or not told {100 * (a == 4).sum() / n:.0f}%, "
                f"neither sky nor a thing before it {100 * (a == 3).sum() / n:.0f}%. Of the asked the sky is {100 * l[m].mean() / 250:.0f}% by its light, {100 * p[m].mean() / 250:.0f}% by sky_of's pixels; the pictures' own dark {SO.cuts([100 * q['dark'] for q, _ in b], d=0)}% of their sky (20 / 50 / 80%).")
        pts.append((P, np.full(len(P), cap["set"], np.uint8)))
    pool.shutdown()
    if not out:
        say("NO FRAME HAS A SKY THAT CAN BE READ: nothing made."); return None
    size = np.array([x["hole"].size for x in out], np.int64)
    if size.sum() > most and red < 4:                             # too much for the memory of a plain runner: every other pixel's answer, a hole half as many pixels wide
        say(f"  {size.sum() / 1e6:,.0f} MB of holes is more than {most / 1e6:,.0f}: halved again (a hole's width then falls to a coarser step).")
        for x in out:
            a = x["hole"]; h, w = a.shape[0] // 2 * 2, a.shape[1] // 2 * 2; a = a[:h, :w].reshape(h // 2, 2, w // 2, 2).min((1, 3)) // 2; x.update(hole=np.where(a >= 2, a, 0).astype(np.uint8), f=x["f"] / 2, cx=x["cx"] / 2, cy=x["cy"] / 2, w=w // 2, h=h // 2)
        size = np.array([x["hole"].size for x in out], np.int64)
    col = lambda a, t: np.array([x[a] for x in out], t)  # noqa: E731
    A = dict(v=1, C=col("C", np.float64), R=col("R", np.float64), f=col("f", np.float64), cx=col("cx", np.float64), cy=col("cy", np.float64), w=col("w", np.int64), h=col("h", np.int64), set=col("set", np.uint8), t=col("t", np.float32), blown=col("blown", np.uint8), sky=col("sky", np.float32),
             off=np.r_[0, np.cumsum(size)].astype(np.int64), holes=np.concatenate([x.pop("hole").ravel() for x in out]), pts=np.concatenate([p[0] for p in pts]).astype(np.float32), pts_set=np.concatenate([p[1] for p in pts]), knobs=json.dumps(K), step=step)
    # HOW MUCH SKY, BLOCK BY BLOCK (shares): frame i's blocks at gap_off[i], gap_h x gap_w of them; gap_f, gap_cx, gap_cy: its lens in blocks (the middle of block j, i at j + .5, i + .5), whatever the hole maps were halved to; and gap_no_*: the frames looked at in which no sky was believed
    B = [x["blk"] for x in out]; n = np.array([b["px"].size for b, _ in B], np.int64); A.update({f"gap_{a}": np.concatenate([b[a] for b, _ in B]) for a in ("px", "lit", "ask")}, gap_off=np.r_[0, np.cumsum(n)].astype(np.int64), gap_h=np.array([g["shape"][0] for _, g in B], np.int64), gap_w=np.array([g["shape"][1] for _, g in B], np.int64),
        gap_dark=np.array([b["dark"] for b, _ in B], np.float32), gap_knobs=json.dumps(dict(SHARE, **(share or {}))), **{f"gap_{a}": np.array([g[a] for _, g in B], np.float64) for a in ("f", "cx", "cy")})
    A.update({f"gap_no_{a}": np.array([x[a] for x in lost], t).reshape((len(lost), *s)) for a, t, s in (("C", np.float64, (3,)), ("R", np.float64, (3, 3)), ("f", np.float64, ()), ("cx", np.float64, ()), ("cy", np.float64, ()), ("h", np.int64, ()), ("w", np.int64, ()), ("set", np.uint8, ()), ("t", np.float32, ()), ("why", np.uint8, ()))})
    return A


WHY_NOT = {"no picture of its lens' size": 1, "nothing like a sky in it": 2, "its own points refuse it": 3, "too few points to tell": 4, "several pieces its own points refuse": 5}


def over_(B, R, deg):
    """The blocks whose middle looks so many degrees up or more, by the frame's own camera (the twin's y is up)"""
    ny, nx = B["shape"]; x, y = np.meshgrid((np.arange(nx) + .5 - B["cx"]) / B["f"], (np.arange(ny) + .5 - B["cy"]) / B["f"]); return ((x * R[1, 0] + y * R[1, 1] + R[1, 2]) / np.sqrt(x * x + y * y + 1) > math.sin(math.radians(deg))).ravel()


if modal is not None:
    app = modal.App("lawn-scan-tune-sky")
    vol = modal.Volume.from_name("lawn-scan-video", create_if_missing=False)
    image = (
        modal.Image.debian_slim(python_version="3.12")
        .pip_install("numpy<2.3", "scipy", "numba", "opencv-python-headless==4.10.0.84")
        .env({"OPENBLAS_NUM_THREADS": "1"})
        .add_local_file(os.path.join(HERE, "sky_open.py"), "/root/sky_open.py")
        .add_local_file(os.path.join(HERE, "tune_witness.py"), "/root/tune_witness.py")
    )

    # (a frame took a third of a second of one core on made-up pictures: some minutes at --step 3, three times that at --step 1. The file is written at the very end, so the limit is far off)
    @app.function(image=image, volumes={ROOT: vol}, timeout=90 * 60, cpu=4.0, memory=8192)
    def frames(run: str, step: int = 3, limit: int = 0) -> dict:
        t0 = time.time(); vol.reload(); A = look(ROOT, step, limit, jobs=6, say=lambda s: print(f"    {s}", flush=True))
        if A is None:
            return dict(ok=False)
        os.makedirs(f"{ROOT}/tune", exist_ok=True); p = f"{ROOT}/tune/skyframes-{run}.npz"; np.savez_compressed("/tmp/sky.npz", **A); shutil.copyfile("/tmp/sky.npz", p); vol.commit()      # (the only thing written there)
        return dict(ok=True, frames=len(A["t"]), mb=round(os.path.getsize(p) / 1e6, 1), raw_mb=round(A["holes"].nbytes / 1e6), seconds=round(time.time() - t0))

    @app.local_entrypoint()
    def main(run: str, out: str, step: int = 3, limit: int = 0):
        if not re.fullmatch(r"[a-z0-9]{1,20}", run) or step < 1:
            raise SystemExit("run: small letters and figures; step: 1 or more")
        r = frames.remote(run, step, limit)
        if not r["ok"]:
            raise SystemExit("nothing made")
        os.makedirs(os.path.dirname(out) or ".", exist_ok=True)
        with open(out, "wb") as f:
            for b in vol.read_file(f"tune/skyframes-{run}.npz"):
                f.write(b)
        print(f"  THE TWIN'S FRAMES WITH THEIR SKY: {r['frames']:,}, {r['mb']} MB kept ({r['raw_mb']} MB of holes), {r['seconds']} s on the machine", flush=True)


# ---------------------------------------------------------------- the cells of the fused grid

BANDS, BAND = SO.BANDS, SO.BAND
pc = lambda a, n, d=1: f"{100 * a / n:.{d}f}%" if n else "-"  # noqa: E731


def places_of(C, reach):
    """Which PLACE each camera stood in: the nearest begun within `reach` (m), or a new one. A place come back to an hour later is the same place (sky_open.py counts it again: its
    walks are asked in order of time)."""
    at, pl = np.zeros((0, 3)), np.zeros(len(C), np.int64)
    for i, c in enumerate(C):
        d = np.linalg.norm(at - c, axis=1) if len(at) else np.zeros(0); j = int(d.argmin()) if len(d) else -1
        if j < 0 or d[j] > reach:
            at = np.vstack([at, c]); j = len(at) - 1
        pl[i] = j
    return pl


class Asked:
    """One capture's frames, ready for sky_open._kernel in the twin's frame."""

    def __init__(self, Z, holes, which, K, sd, ask):
        i = np.flatnonzero(which); pl = places_of(Z["C"][i], K["place"]); o = np.argsort(pl, kind="stable"); i = i[o]; self.n, self.places, self.K, self.ask, self.holes = len(i), len(np.unique(pl)), K, ask, holes
        self.C, self.R = np.ascontiguousarray(Z["C"][i]), np.ascontiguousarray(Z["R"][i]); self.F = np.stack([Z["f"][i], Z["f"][i], Z["cx"][i], Z["cy"][i]], 1); self.WH = np.stack([Z["w"][i], Z["h"][i]], 1).astype(np.float64); self.size = np.stack([Z["h"][i], Z["w"][i]], 1).astype(np.int64)
        self.off, self.pl = Z["off"][:-1][i].astype(np.int64), pl[o]
        # WHAT A FRAME MAY BE OUT BY: its own camera; and the twin's place on the map (twin-map.json's own word), whose turn and tilt grow with how far off a spot is: from
        # the lot's middle to the camera (in the metres here) and from the camera to the spot (in the angle)
        turn = K["sd"] * math.radians(math.hypot(sd.get("turn_deg") or 0, sd.get("tilt_deg") or 0)); self.aim = math.radians(K["aim"]) + turn
        self.slack = K["off"] + K["sd"] * math.hypot(sd.get("shift_m") or 0, sd.get("height_m") or 0) + turn * np.linalg.norm(self.C - np.median(Z["C"], 0), axis=1)

    def __call__(self, X):
        """Places (n,3) in the twin's metres -> (the widest clean hole (m) from the best camera places (n, NTOP); in how many places' pictures each was)"""
        best, seen = np.zeros((len(X), SO.NTOP), np.float32), np.zeros(len(X), np.int32)
        if self.n:
            a, b, c = (np.ascontiguousarray(X[:, j]) for j in range(3)); self.ask(a, b, c, self.C, self.R, self.F, self.WH, self.off, self.size, self.holes, self.pl, self.K["near"], self.K["far"], self.aim, self.slack, best, seen)
        return best, seen


def kernel():
    """sky_open's, if it still asks what this file gives it"""
    ask = SO._kernel(); want = ("E", "N", "H", "C", "R", "F", "WH", "off", "size", "holes", "place", "near", "far", "aim", "slack", "best", "seen"); f = getattr(ask, "py_func", ask); has = f.__code__.co_varnames[: f.__code__.co_argcount]
    if has != want:
        raise SystemExit("sky_open._kernel no longer takes what this file gives it: " + ", ".join(has))
    return ask


def cells(path, grid, twin_map, ev, out, K=None, say=print, anyway=False, ask=None):
    """PART 2 (docstring at the top) -> dict of what was printed"""
    import tune_evidence as TE
    K = dict(CELLS, **(K or {})); t0 = time.time(); G = TE.read_grid(grid); on = json.load(open(twin_map)); M = np.array(on["M"], float).reshape(4, 4); size = np.cbrt(np.linalg.det(M[:3, :3])); sd = on.get("sd") or {}
    if on.get("ok") is False and not anyway:
        say("THE PLACING OF THE TWIN ON THE MAP SAYS OF ITSELF THAT IT IS NOT TO BE TRUSTED; stopped (--anyway goes on)."); raise SystemExit(1)
    p = os.path.join(ev, "evidence.json")
    if os.path.exists(p) and json.load(open(p)).get("sky"):
        raise SystemExit("this evidence has the sky's word in it already: it cannot say whether the sky is right")
    assert .5 < size < 2 and M[2, 1] > .9 * size, "twin-map.json mirrors the yard, or its up is not up"
    n = G["h"] * G["w"] * G["nz"]; rd = lambda f, t: np.fromfile(os.path.join(ev, f), t)  # noqa: E731
    V, flip, fill, fold = rd("ev-verdict.u8", np.uint8), rd("ev-flip.u8", np.uint8), rd("ev-fill.u8", np.uint8), rd("ev-fold.u8", np.uint8); assert len(V) == n and len(flip) == n and len(fold) == G["h"] * G["w"], "the evidence is not the size of the grid"
    # WAS THE EVIDENCE MADE BY THIS PLACING OF THE TWIN? Its folds are 8 m tiles of the twin's own frame, so another placing, a few inches off, shows at their edges
    e_, n_ = np.meshgrid(G["east"], G["north"]); x = np.stack([e_, n_, np.where(np.isfinite(G["ground"]), G["ground"], np.nanmedian(G["ground"])), np.ones_like(e_)], -1).reshape(-1, 4) @ np.linalg.inv(M).T; same = float(np.mean(TE.fold_of(x[:, 0], x[:, 2])[1] == fold))
    if same < .9995:
        say(f"THE EVIDENCE WAS MADE WITH ANOTHER PLACING OF THE TWIN than this twin-map.json ({100 * (1 - same):.1f}% of the squares fall in another fold){'' if anyway else '; stopped (--anyway goes on)'}.")
        if not anyway:
            raise SystemExit(1)
    f = np.load(path); Z = {a: f[a] for a in f.files if a != "holes"}; holes = f["holes"]; hear = np.ones(len(Z["t"]), bool) if K["blown"] else Z["blown"] == 0; ask = ask or kernel(); caps = [Asked(Z, holes, (Z["set"] == s) & hear, dict(K, off=(K["off"], K["off2"])[s]), sd, ask) for s in (0, 1)]; NAME = ("the locked walk", "the second capture")
    say(f"[{time.time() - t0:4.0f} s] {len(Z['t']):,} frames with a sky; heard: {caps[0].n:,} of the locked walk from {caps[0].places:,} places, {caps[1].n:,} of the second capture from {caps[1].places:,}" + (f"; {int((~hear).sum()):,} whose sky is burnt out to white are not heard (--blown 1 hears them)" if not K["blown"] else "; the burnt ones too")
        + f". What a frame may be out by: {' and '.join(f'{np.median(c.slack) * IN:.1f}' if c.n else '-' for c in caps)} in, {math.degrees(caps[0].aim):.2f} deg{'' if sd else ' (twin-map.json says nothing of its own sureness)'}.")
    # only squares some camera could speak of
    inv = np.linalg.inv(M); c = np.unique(np.floor(np.c_[Z["C"], np.ones(len(Z["C"]))] @ M.T[:, :2] / 2), axis=0) * 2 + 1; from_ = np.full((G["h"], G["w"]), np.inf)
    for x, y in c:
        from_ = np.minimum(from_, np.hypot(G["east"][None] - x, G["north"][:, None] - y))
    k, E, N, H, m = SO.spots(dict(G, ground=np.where(from_ < K["far"] + 2, G["ground"], np.nan)), K); col = k // G["nz"]; hgt = (G["z0"] + (k % G["nz"] + .5) * G["dz"] - G["ground"].ravel()[col]) * FT; band = np.digitize(hgt, BANDS) - 1; use = fold[col] != LOCK; nb = len(BANDS) - 1
    least, seen, open_ = np.zeros((2, len(k)), np.float32), np.zeros((2, len(k)), np.uint16), np.zeros((2, 2, nb, 2), np.int64); W = (K["wide"], K["wider"]); T = int(K["places"]) - 1; per = max(1, int(K["chunk"]) // m)
    two = [0, m - 1]; rest = [j for j in range(m) if j not in two]                       # a cell's two far corners first, and only where both stand in clean sky the rest of it: half the work
    for a in range(0, len(k), per):
        j = slice(a * m, (a + per) * m); X = (np.stack([E[j], N[j], H[j], np.ones(len(E[j]))], 1) @ inv[:3].T).reshape(-1, m, 3); q = slice(a, a + per); w = use[q]
        for s in (0, 1):
            b, see = caps[s](X[:, two].reshape(-1, 3)); b, see = b[:, T].reshape(-1, 2), see.reshape(-1, 2); lo = b.min(1); go = np.flatnonzero(lo >= min(W))
            if len(go):
                lo[go] = np.minimum(lo[go], caps[s](X[go][:, rest].reshape(-1, 3))[0][:, T].reshape(len(go), -1).min(1))
            least[s, q], seen[s, q] = lo, np.minimum(see.min(1), 65535)
            for i, r in enumerate(W):                             # quarter-metre pieces by themselves: the open air's own share, to set the proof beside
                open_[s, i] += np.stack([np.bincount(band[q][w], (b[w] >= r).sum(1), nb), np.bincount(band[q][w], (see[w] > T).sum(1), nb)], 1).astype(np.int64)
    say(f"[{time.time() - t0:4.0f} s] {len(k):,} cells {K['low'] * FT:.0f} ft and more over the ground asked, {m} pieces each.")
    os.makedirs(out, exist_ok=True); O = {}; told = dict(rule=dict(K), frames=[c.n for c in caps], places=[c.places for c in caps], cells={}, stands={}, other={})
    for r, name in zip(W, ("sky-twin.u8", "sky-twin-wide.u8")):
        o = least >= r; a = np.zeros(n, np.uint8); a[k] = o.sum(0); a.tofile(os.path.join(out, name)); O[r] = o
        say(f"EMPTY BY THE SKY: every piece of the cell in a clean hole {r * IN:.0f} in or more in radius, from {T + 1} places of one capture ({name}; the lock box's cells are in the file and in no number here):"); rows = []
        for b in range(nb):
            q = use & (band == b); v = V[k][q]; x = o[:, q]; c = [int(q.sum()), int(x[0].sum()), int(x[1].sum()), int(x.all(0).sum()), int(x.any(0).sum()), int((x.any(0) & (v == 0)).sum()), int((v > 0).sum())]; rows.append(c)
            if c[0]:
                say(f"   {BAND(b)}: of {c[0]:,} cells, the locked walk {c[1]:,}, the second capture {c[2]:,}, both {c[3]:,}, either {c[4]:,} ({pc(c[4], c[0])}); {c[5]:,} of them the evidence had no word for (it has one of {pc(c[6], c[0])} of the cells).")
        told["cells"][f"{r:g}"] = rows
    # (a) THE EVIDENCE'S OWN VERDICTS
    v, sure, thin = V[k], (flip[k] == 0) & use, fill[k] <= 2; S, C_ = sure & ((v == PLANT) | (v == BUILT)), sure & (v == EMPTY)
    say("(a) AGAINST THE EVIDENCE'S OWN VERDICTS, where they hold with the twin slid. The same cameras and frames, but its depth pictures and matched lines, not its colours: two readers of one film. A camera put wrong fools both, and a piece of sky was believed only where a capture's own matched points, which the verdicts are made of too, do not stand: so the first number flatters. SOMETHING STANDS, called open (by both captures; of the called, those where it fills an eighth of the cell or less) | EMPTY, found:")
    for r in W:
        o = O[r]; row = []; told["stands"][f"{r:g}"] = {}
        for b in [None, *range(nb)]:
            q = np.ones(len(k), bool) if b is None else band == b; s, e = S & q, C_ & q; a = o.any(0); x = [int(s.sum()), int((a & s).sum()), int((o.all(0) & s).sum()), int((a & s & thin).sum()), int(e.sum()), int((a & e).sum())]; told["stands"][f"{r:g}"]["all" if b is None else BAND(b)] = x
            if b is None or x[0] + x[4] >= 60:
                row.append(f"{'all' if b is None else BAND(b)} {pc(x[1], x[0], 2)} ({x[2]:,}; {x[3]:,}) of {x[0]:,} | {pc(x[5], x[4], 0)} of {x[4]:,}")
        say(f"   {r * IN:.0f} in: " + "; ".join(row))
        # where the two disagree, who is wrong? The two captures' skies are two witnesses: were the verdict right, the second would call such a cell open no more than it does any where something stands
        for x, y in ((0, 1), (1, 0)):
            q = S & (o[x]) & (seen[y] >= 2); w = S & ~o[x] & (seen[y] >= 2); e = C_ & (seen[y] >= 2)
            if q.sum() >= 20 and w.sum() >= 20:
                say(f"     of the {int(q.sum()):,} the evidence says something stands in and {NAME[x]}'s sky calls open, {NAME[y]}'s sky by itself calls {pc(o[y][q].sum(), q.sum(), 0)} open; of the {int(w.sum()):,} others where something stands {pc(o[y][w].sum(), w.sum(), 2)}, of what is empty {pc(o[y][e].sum(), e.sum(), 0)}. (Near the last: the verdict was wrong there; near the middle one: the sky was.)")
    # (b) THE OTHER CAPTURE'S SURE POINTS
    say(f"(b) ONE CAPTURE AGAINST THE OTHER'S SURE MATCHED POINTS. A thing stands where such a point is, to 2 in; it was placed by the OTHER capture's frames alone, another day, and no frame asked here was checked by it. Of points 8 ft and more up, in pictures from {T + 1} places, called open | of any quarter metre in them at those heights (were the two alike, the sky's word would be worth nothing). It says nothing of twigs no point is on, nor of what was cut or blown down between the days.")
    P = np.c_[Z["pts"].astype(np.float64), np.ones(len(Z["pts"]))]; Q = P @ M.T; c, r_ = np.floor((Q[:, 0] - G["east"][0]) / .5 + .5).astype(int), np.floor((G["north"][0] - Q[:, 1]) / .5 + .5).astype(int); ok = (c >= 0) & (r_ >= 0) & (c < G["w"]) & (r_ < G["h"]); f_ = np.where(ok, r_ * G["w"] + c, 0); up = np.where(ok, Q[:, 2] - G["ground"].ravel()[f_], np.nan) * FT; ok &= (up >= BANDS[1]) & (fold[f_] != LOCK)
    for x in (0, 1):
        i = np.flatnonzero(ok & (Z["pts_set"] == 1 - x))
        if not caps[x].n or len(i) < 50:
            say(f"   {NAME[x]}'s sky: {'no frame of it is heard' if not caps[x].n else 'too few of the other capture`s points to say'}.".replace("`", "'")); continue
        b, see = caps[x](P[i, :3]); b = b[:, T]; bb = np.digitize(up[i], BANDS) - 1; row = []
        for j, r in enumerate(W):
            row = []
            for h in range(1, nb):
                q = bb == h; told["other"][f"{x}:{r:g}:{BAND(h)}"] = z = [int((q & (see > T)).sum()), int((b[q] >= r).sum()), int(open_[x, j, h, 1]), int(open_[x, j, h, 0])]
                if z[0] >= 50:
                    row.append(f"{BAND(h)} {pc(z[1], z[0], 2)} of {z[0]:,} | {pc(z[3], z[2])}")
            say(f"   {NAME[x]}'s sky, {r * IN:.0f} in: " + "; ".join(row))
    json.dump(told, open(os.path.join(out, "sky-twin.json"), "w")); say(f"[{time.time() - t0:4.0f} s] written: sky-twin.u8, sky-twin-wide.u8, sky-twin.json.")
    return told


# ---------------------------------------------------------------- the evidence with the sky's word in it

# HOW MUCH LIGHT AN EMPTY CELL BY THE SKY COULD STILL STOP (ev-most; tune-score.mjs `denies`: EMPTY denies only a thing that stops more than ev-most of the light a metre). A clean
# hole means that every pixel in it is within 7 levels of the sky's sheet (sky_open's darkmin), of the 100 to 150 a limb stands darker than a sky. Twigs a tenth of a pixel wide and more
# are seen one by one, so a crown of those is refused however little it stops. The worst that could hide is a veil too fine for that, evenly over every pixel: 7 of 110 levels, 6% of the
# light along the line, and all of it in this half metre: 12% a metre (under a dull sky, 85 levels over a limb, 16%). So 12, not 0 and not 3: a thing that stops over 20% a metre bare, the
# scorecard's next step up, is denied; a thinner one is neither shown nor denied. What it does not cover: a limb as pale as its sky.
SKY_MOST = 12


def merge(ev, out, sky=None, need=1, most=SKY_MOST, say=print):
    """PART 3 -> how many cells were given a word"""
    f = next((os.path.join(d, "sky-twin.u8") for d in ([sky] if sky else [out, ev]) if os.path.exists(os.path.join(d, "sky-twin.u8"))), None)
    if f is None:
        raise SystemExit("no sky-twin.u8 (`cells` writes it)")
    j = json.load(open(os.path.join(ev, "evidence.json"))); w, h, nz = j["w"], j["h"], j["nz"]; n = w * h * nz; rd = lambda a: np.fromfile(os.path.join(ev, a), np.uint8)  # noqa: E731
    S, V, why, flip, fold = np.fromfile(f, np.uint8), rd("ev-verdict.u8"), rd("ev-why.u8"), rd("ev-flip.u8"), rd("ev-fold.u8"); assert len(S) == n == len(V) == len(why), "the sky's cells are not the evidence's"
    if j.get("sky"):
        raise SystemExit("this evidence has the sky's word in it already")
    new = (V == 0) & (why != 5) & (why != 6) & (S >= need)
    # NOT SURE WITH THE TWIN SLID (what ev-flip says): slid half a metre, the cell beside is this one. Where something stands in one of the four beside, the answer would turn
    T = ((V == PLANT) | (V == BUILT)).reshape(h, w, nz); by = np.zeros_like(T); by[1:] |= T[:-1]; by[:-1] |= T[1:]; by[:, 1:] |= T[:, :-1]; by[:, :-1] |= T[:, 1:]; by = by.ravel() & new
    if os.path.abspath(ev) != os.path.abspath(out):
        os.makedirs(out, exist_ok=True)
        for a in os.listdir(ev):
            if os.path.isfile(os.path.join(ev, a)) and not (a.startswith("sky-twin") and os.path.exists(os.path.join(out, a))):
                shutil.copy2(os.path.join(ev, a), os.path.join(out, a))
    else:
        raise SystemExit("the out dir is the evidence's own: a copy is what is written")
    use = np.repeat(fold != LOCK, nz); was = np.bincount(why[new & use], minlength=7); V2, y2, f2 = V.copy(), why.copy(), flip.copy(); V2[new], y2[new] = EMPTY, 0; f2[new] = by[new]
    for a, x in (("ev-verdict.u8", V2), ("ev-why.u8", y2), ("ev-flip.u8", f2)):
        x.tofile(os.path.join(out, a))
    # with no ev-most every EMPTY denies everything (the first way of making the evidence): none is begun here, for it would change what the others mean
    p = os.path.join(ev, "ev-most.u8")
    if os.path.exists(p):
        q = np.fromfile(p, np.uint8); q[new] = most; q.tofile(os.path.join(out, "ev-most.u8"))
    j["sky"] = dict(rule=f"cells not known (but for those at the ground, a wall or set aside) that {need} capture{'s' if need > 1 else ''} saw wholly in clean sky are EMPTY (tune_sky_modal.py)", captures=need, most=most if os.path.exists(p) else None, cells=int(new.sum()), beside=int(by.sum()), was_why=[int(x) for x in np.bincount(why[new], minlength=7)])
    json.dump(j, open(os.path.join(out, "evidence.json"), "w"))
    WHY, deny = j.get("why") or [""] * 7, next((e for e in (3, 10, 20) if most <= e), None); say(f"THE SKY'S WORD PUT INTO THE EVIDENCE: {int((new & use).sum()):,} cells more are EMPTY (it had {int(((V == EMPTY) & use).sum()):,}), {int((by & use).sum()):,} of them beside something that stands, so not sure. They were: " + "; ".join(f"{WHY[i] or f'why {i}'} {int(was[i]):,}" for i in range(7) if was[i]) + f". {f'They deny what stops over {deny}% of the light a metre.' if os.path.exists(p) and deny else ''} (The lock box is changed too and is in no number.)")
    return int(new.sum())


# ---------------------------------------------------------------- made-up captures

def _yard(seed=5):
    """Bare trees (a trunk, limbs, twigs a third of an inch thick) as rods [x0 y0 z0 x1 y1 z1 thick] by tree, and a white house with eaves; metres, y up"""
    g = np.random.default_rng(seed); trees = []
    for _ in range(14):
        x, z = g.uniform(-21, 21, 2)
        if math.hypot(x, z) < 7 or (abs(x + 12) < 8 and abs(z - 13) < 7):
            continue
        H = g.uniform(8, 15); s = [(x, 0, z, x, H * .8, z, .15)]
        for _ in range(24):
            y = g.uniform(.3, .8) * H; a, q = g.uniform(0, 6.28), g.uniform(1.5, 4); e = (x + q * math.cos(a), min(H, y + q * g.uniform(.3, .9)), z + q * math.sin(a)); s.append((x, y, z, *e, .025))
            for _ in range(9):
                t = g.uniform(.3, 1); p = np.array([x, y, z]) * (1 - t) + np.array(e) * t; d = g.normal(size=3); d[1] = abs(d[1]); d *= g.uniform(.4, 1.1) / np.linalg.norm(d); s.append((*p, *(p + d), .004))
        trees.append(np.array(s))
    return trees, dict(x=(-17., -7.), z=(9., 17.), top=5.6, ridge=8.2, eave=.5)


def _faces(H):
    """The house's faces, far ones first when drawn from outside: (corners (n,3), which way it looks, colour's name)"""
    (x0, x1), (z0, z1), t, r, e = H["x"], H["z"], H["top"], H["ridge"], H["eave"]; zm = (z0 + z1) / 2; a, b, c, d = x0 - e, x1 + e, z0 - e, z1 + e; F = []
    F += [(np.array([(a, t, c), (b, t, c), (b, r, zm), (a, r, zm)]), (0, zm - c, -(r - t)), "roof"), (np.array([(a, t, d), (b, t, d), (b, r, zm), (a, r, zm)]), (0, d - zm, r - t), "roof")]
    F += [(np.array([(a, t, c), (b, t, c), (b, t, d), (a, t, d)]), (0, -1, 0), "eave")]
    F += [(np.array([(x0, 0, z0), (x1, 0, z0), (x1, t, z0), (x0, t, z0)]), (0, 0, -1), "wall"), (np.array([(x0, 0, z1), (x1, 0, z1), (x1, t, z1), (x0, t, z1)]), (0, 0, 1), "wall")]
    for x, s in ((x0, -1), (x1, 1)):
        F += [(np.array([(x, 0, z0), (x, 0, z1), (x, t, z1), (x, r, zm), (x, t, z0)]), (s, 0, 0), "wall")]
    xm = (x0 + x1) / 2
    F += [(np.array([(xm + q, 1.2, z0 - .01), (xm + q + 1.1, 1.2, z0 - .01), (xm + q + 1.1, 2.7, z0 - .01), (xm + q, 2.7, z0 - .01)]), (0, 0, -1), "window") for q in (-3.5, 1.)]
    F += [(np.array([(a, t - .02, c - .01), (b, t - .02, c - .01), (b, t + .16, c - .01), (a, t + .16, c - .01)]), (0, 0, -1), "gutter")]
    return F


def _picture(C, R, lens, trees, house, sky, g, ss=3):
    """One frame of the made-up yard: the picture as taken (bent), and which of its pixels nothing stands before. sky: 'clear', 'broken', 'grey' (as pale as the house's walls), 'white'"""
    import cv2
    w, h, f, cx, cy, k = lens; Z = LENSES.setdefault(lens, Lens(*lens)); el, az = Z.ray @ R[1], np.arctan2(Z.ray @ R[2], Z.ray @ R[0]); e = np.arcsin(np.clip(el, -1, 1)); s = np.sin(np.clip(e, 0, 2))[..., None]
    base = {"clear": np.array([196, 158, 128.]) - np.array([44, 60, 74.]) * s, "broken": np.array([196, 158, 128.]) - np.array([44, 60, 74.]) * s, "grey": np.array([203, 200, 197.]) + np.array([8, 8, 8.]) * s, "white": np.full(3, 300.) + 0 * s}[sky]
    if sky == "broken":
        q = np.clip(np.sin(3 * az + 1) * np.cos(5 * e) * 1.6 - .5, 0, 1)[..., None]; base = base * (1 - q) + np.array([226, 224, 222.]) * q
    if sky == "clear":                                            # a low sun, and a contrail
        a = np.arccos(np.clip(Z.ray @ (R.T @ np.array([.9, .33, .28]) / 1.0), -1, 1)); base = base + (330 * np.exp(-a / .09))[..., None]; q = np.exp(-((e - .7 - .15 * np.sin(az)) / .012) ** 2)[..., None] * (np.cos(az) > 0)[..., None]; base = base + (235 - base) * .5 * q
    im = np.where((el > 0)[..., None], base, np.array([70, 96, 88.])).astype(np.float32); clear = (el > 0).astype(np.float32); COL = dict(wall=(204, 201, 198), eave=(176, 174, 172), roof=(120, 116, 114), window=(150, 128, 108), gutter=(222, 221, 220))
    # (the wall in the shade of a clear day is bluish and duller, as pale as the sky low down)
    COL["wall"] = (190, 170, 152) if sky in ("clear", "broken") else COL["wall"]; COL["eave"] = (160, 142, 126) if sky in ("clear", "broken") else COL["eave"]

    def px(P):
        d = (np.asarray(P, float) - C) @ R; z = np.maximum(d[:, 2], 1e-6); x, y = d[:, 0] / z, d[:, 1] / z; q = 1 + k * np.minimum(x * x + y * y, 1.5); return np.stack([f * x * q + cx, f * y * q + cy], 1) * ss, d[:, 2]

    def lay(mask, colour):
        nonlocal im, clear
        a = cv2.resize(mask, (w, h), interpolation=cv2.INTER_AREA).astype(np.float32) / 255; im = im * (1 - a[..., None]) + np.array(colour, np.float32) * a[..., None]; clear = clear * (1 - a)
    mid = np.array([(house["x"][0] + house["x"][1]) / 2, 0, (house["z"][0] + house["z"][1]) / 2]); things = [(np.hypot(*(t[0, [0, 2]] - C[[0, 2]])), t) for t in trees] + [(np.hypot(*(mid - C)[[0, 2]]) - 4, None)]
    for _, t in sorted(things, key=lambda q: -q[0]):
        if t is None:
            for P, nrm, name in _faces(house):
                if np.dot(nrm, C - P[0]) <= 0:
                    continue
                Q = np.concatenate([a + (b - a) * np.linspace(0, 1, 12, endpoint=False)[:, None] for a, b in zip(P, np.roll(P, -1, 0))]); d = (Q - C) @ R[:, 2]; D = np.roll(d, -1); E = np.roll(Q, -1, 0); L = []                 # cut at a foot before the camera
                for p, q, a, b in zip(Q, E, d, D):
                    if a >= .3:
                        L.append(p)
                    if (a >= .3) != (b >= .3):
                        L.append(p + (q - p) * (.3 - a) / (b - a))
                if len(L) > 2:
                    m = np.zeros((h * ss, w * ss), np.uint8); cv2.fillPoly(m, [np.round(np.clip(px(np.array(L))[0], -30000, 30000)).astype(np.int32)], 255); lay(m, COL[name])
            continue
        a, za = px(t[:, :3]); b, zb = px(t[:, 3:6]); ok = (za > .4) & (zb > .4) & (np.abs(np.c_[a, b]) < 20000).all(1); ok &= (np.maximum(a, b).min(1) > 0) & (np.minimum(a, b)[:, 0] < w * ss) & (np.minimum(a, b)[:, 1] < h * ss)
        if not ok.any():
            continue
        m = np.zeros((h * ss, w * ss), np.uint8); T = ss * f * 2 * t[:, 6] / (.5 * (za + zb)); a, b = a.astype(int).tolist(), b.astype(int).tolist()
        for i in np.flatnonzero(ok)[np.argsort(T[ok], kind="stable")]:
            cv2.line(m, a[i], b[i], int(255 * min(1., T[i])), max(1, int(round(T[i]))))
        lay(m, (176, 174, 172) if sky == "grey" and t[0, 0] in SNOWY else (45, 45, 48))
    im = np.clip(im, 0, 255) + g.normal(size=im.shape).astype(np.float32) * 1.5; return cv2.imencode(".jpg", np.clip(im, 0, 255).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 88])[1], clear


LENSES, SNOWY = {}, set()                 # (the trees with snow on their limbs, on a grey day: 25 levels under the sky, where bare bark is 150)


def _cameras(n, g, house, near=.25):
    """Places and turns of one capture: round the yard looking up and about, and a quarter of them close to the house, its wall big in the picture. The phone is upright, so its picture lies on its side"""
    C, R = [], []
    for i in range(n):
        a = i / n * 2 * math.pi * 1.3 + g.uniform(0, .1); c = np.array([5 * math.cos(a) + g.normal() * .4, 1.55, 5 * math.sin(a) + g.normal() * .4]); yaw, pit = a * 2.1 + g.normal() * .4, math.radians(g.uniform(5, 50))
        if i % round(1 / near) == 0:
            c = np.array([g.uniform(-17, -6), 1.55, g.uniform(3.5, 6)]); yaw, pit = math.pi / 2 + g.normal() * .3, math.radians(g.uniform(5, 28))
        d = np.array([math.cos(yaw) * math.cos(pit), math.sin(pit), math.sin(yaw) * math.cos(pit)]); right = np.cross(d, [0, 1, 0]); right /= np.linalg.norm(right); down = np.cross(d, right); C.append(c); R.append(np.stack([down, -right, d], 1))
    return np.array(C), np.array(R)


def _lean(g, sd):
    e = np.radians(g.normal(size=3) * sd); U, _, V = np.linalg.svd(np.array([[1, -e[2], e[1]], [e[2], 1, -e[0]], [-e[1], e[0], 1]])); return U @ V


def _features(trees, house, g):
    """Where a solve would have points: on the limbs and trunks, few on the twigs, very few on the plain walls (their windows and edges have more), on the ground; and a few in the air, wrong"""
    P = []
    for t in trees:
        L = np.linalg.norm(t[:, 3:6] - t[:, :3], axis=1); n = g.poisson(L * np.where(t[:, 6] > .1, 25, np.where(t[:, 6] > .01, 5, .8))); i = np.repeat(np.arange(len(t)), n); P.append(t[i, :3] + (t[i, 3:6] - t[i, :3]) * g.random((len(i), 1)))
    for Q, _, name in _faces(house):
        u, v = Q[1] - Q[0], Q[-1] - Q[0]; n = int(np.linalg.norm(np.cross(u, v)) * dict(wall=.8, eave=.5, roof=.3, window=12, gutter=6)[name]); s = g.random((n, 2)); P.append(Q[0] + u * s[:, :1] + v * s[:, 1:])
    x = g.uniform(-22, 22, (2500, 2)); P.append(np.c_[x[:, 0], 0 * x[:, 0], x[:, 1]]); P = np.concatenate(P); k = max(3, len(P) // 700); return np.concatenate([P, np.c_[g.uniform(-20, 20, k), g.uniform(3, 14, k), g.uniform(-20, 20, k)]])


def _model(d, frames, P, lens, g):
    """A made-up solve in COLMAP's own files, in a frame of its own. frames: [(name, C, R as the solver has them, C, R as they were, whether it finds points)]"""
    import struct
    s, A, T = 4.2, _lean(g, 60.), np.array([3., -1, 7]); w, h, f, cx, cy, k = lens; os.makedirs(d); im, n = [], np.zeros(len(P), int)
    for name, C, R, Ct, Rt, finds in frames:
        q = (P - Ct) @ Rt; z = np.maximum(q[:, 2], 1e-6); x, y = q[:, 0] / z, q[:, 1] / z; b = 1 + k * (x * x + y * y); u, v = f * x * b + cx, f * y * b + cy; j = np.flatnonzero((q[:, 2] > .8) & (x * x + y * y < 1.2) & (u > 2) & (v > 2) & (u < w - 2) & (v < h - 2) & (g.random(len(P)) < .5)) if finds else np.zeros(0, int); n[j] += 1
        two = np.zeros(len(j), [("x", "<f8"), ("y", "<f8"), ("id", "<i8")]); two["x"], two["y"], two["id"] = u[j] + g.normal(0, .25, len(j)), v[j] + g.normal(0, .25, len(j)), j + 5
        W = (A.T @ R).T; c = A.T @ (C - T) / s; o = W; q0 = math.sqrt(max(0, 1 + o[0, 0] + o[1, 1] + o[2, 2])) / 2; q = [q0, (o[2, 1] - o[1, 2]) / (4 * q0), (o[0, 2] - o[2, 0]) / (4 * q0), (o[1, 0] - o[0, 1]) / (4 * q0)] if q0 > .05 else _quat(o); im.append(struct.pack("<I4d3dI", len(im) + 1, *q, *(-W @ c), 1) + name.encode() + b"\0" + struct.pack("<Q", len(two)) + two.tobytes())
    open(f"{d}/images.bin", "wb").write(struct.pack("<Q", len(im)) + b"".join(im)); X = (P - T) @ A / s; k3 = np.flatnonzero(n >= 3); open(f"{d}/points3D.bin", "wb").write(struct.pack("<Q", len(k3)) + b"".join(struct.pack("<Q3d3BdQ", j + 5, *X[j], 9, 9, 9, .6, int(n[j])) + bytes(8 * int(n[j])) for j in k3)); open(f"{d}/cameras.bin", "wb").write(struct.pack("<Q", 1) + struct.pack("<iiQQ4d", 1, 2, w, h, f, cx, cy, k))


def _quat(R):
    import tune_witness as TW
    return TW._quat(R)


def _far_from(P, trees, house):
    """How far each place is from the nearest limb, twig or face of the house (inside it: 0), 9 m at the most"""
    d = np.full(len(P), 9.); S = np.concatenate(trees)
    for a, b in zip(S[:, :3], S[:, 3:6] - S[:, :3]):
        t = np.clip((P - a) @ b / max(b @ b, 1e-9), 0, 1); d = np.minimum(d, np.linalg.norm(P - a - t[:, None] * b, axis=1))
    e = house["eave"]; roof = house["top"] + (house["ridge"] - house["top"]) * np.clip(1 - np.abs(P[:, 2] - sum(house["z"]) / 2) / ((house["z"][1] - house["z"][0]) / 2 + e), 0, 1); q = np.stack([house["x"][0] - e - P[:, 0], P[:, 0] - house["x"][1] - e, house["z"][0] - e - P[:, 2], P[:, 2] - house["z"][1] - e, P[:, 1] - roof], 1); return np.minimum(d, np.linalg.norm(np.maximum(q, 0), axis=1))


def selftest(say=print):
    import tempfile
    from concurrent.futures import ThreadPoolExecutor

    import cv2
    cv2.setNumThreads(1); t0 = time.time(); trees, house = _yard(); SNOWY.update(t[0, 0] for t in trees[:3]); g = np.random.default_rng(8); lens = (960, 540, 665.5, 481., 268., .035); d = tempfile.mkdtemp(prefix="tune-sky-"); T = {}
    try:
        # ---- two captures on two days: frames, cameras (as they were, and as the solver has them: 0.6 in and 0.04 deg out), solves
        P = [_features(trees, house, np.random.default_rng(20 + s)) for s in (0, 1)]; old = []
        for s, n, kinds in ((0, 84, ("clear", "clear", "clear", "white")), (1, 76, ("grey", "broken", "grey", "broken", "broken"))):
            Ct, Rt = _cameras(n, g, house); C, R = Ct + g.normal(size=Ct.shape) * .009, np.array([_lean(g, .025) @ r for r in Rt]); b = f"{d}/{(LOCKED, SECOND)[s]}"; t = np.arange(n) * 9. + (0 if not s else 0); t = np.where(t > (WEAK, WANDER)[s][0], t + (WEAK, WANDER)[s][1] - (WEAK, WANDER)[s][0], t)
            nm = [("new/" if s else "") + f"f{int(4 * x) + 1:06d}.jpg" for x in t]; os.makedirs(f"{b}/frames/new" if s else f"{b}/frames"); sky = [kinds[i % len(kinds)] for i in range(n)]; gs = [np.random.default_rng([s, i]) for i in range(n)]
            with ThreadPoolExecutor(os.cpu_count() or 4) as pool:
                got = list(pool.map(lambda i: _picture(Ct[i], Rt[i], lens, trees, house, sky[i], gs[i]), range(n)))
            for i in range(n):
                got[i][0].tofile(f"{b}/frames/{nm[i]}")
            # a spell of wandering: the same pictures, their cameras 2 m off
            x = [((WEAK, WANDER)[s][0] + 20 + 9 * i) for i in range(5)]; bad = [("new/" if s else "") + f"f{int(4 * q) + 1:06d}.jpg" for q in x]
            for i, q in enumerate(bad):
                got[i][0].tofile(f"{b}/frames/{q}")
            fr = [(nm[i], C[i], R[i], Ct[i], Rt[i], True) for i in range(n)] + [(q, C[i] + [2., 0, 1], R[i], Ct[i], Rt[i], False) for i, q in enumerate(bad)]
            if not s:
                old = [(*f[:5], False) for f in fr]; os.makedirs(f"{b}/out/store"); o = sorted(range(len(fr)), key=lambda i: fr[i][0]); W = np.tile(np.eye(4), (len(fr), 1, 1)); W[:, :3, :3], W[:, :3, 3] = np.array([fr[i][2] for i in o]), np.array([fr[i][1] for i in o]); W[2, 0, 3] += .4; W[4, :3, :3] = np.array([[.995, 0, .0998], [0, 1, 0], [-.0998, 0, .995]]) @ W[4, :3, :3]; two = [int(fr[o[i]][0][-10:-4]) / 4 for i in (2, 4)]; np.save(f"{b}/out/store/c2w.npy", W.astype(np.float32)); open(f"{b}/fps.txt", "w").write("4.0")
            if s:                                                 # one frame of it was found to stand elsewhere, by the locator's test
                v = np.full(-(-len(old) // 2) + -(-len(fr) // 2), 1); v[-(-len(old) // 2) + 3] = 0; os.makedirs(f"{d}/tune/refs2-2-1536"); json.dump(dict(vet=v.tolist()), open(f"{d}/{VET}", "w")); gone = int(sorted(f[0] for f in fr)[6][-10:-4]) / 4
            _model(f"{b}/sparse", old + fr if s else fr, P[s], lens, g); open(f"{b}/best.txt", "w").write(f"{b}/sparse\n"); T[s] = dict(C=C, R=R, Ct=Ct, Rt=Rt, clear=[q[1] for q in got], sky=sky, names=nm)
        say(f"[{time.time() - t0:3.0f} s] two made-up captures: {len(trees)} bare trees with twigs a third of an inch thick, a white house with eaves; 160 frames, a lens bent {lens[5]:+.3f}; clear with a low sun and a contrail, burnt white, grey as the house's walls (snow on the limbs of {len(SNOWY)} trees), broken cloud")
        # ---- PART 1 on them
        A = look(d, step=1, say=lambda s: say("  " + s), share=dict(curve=0)); assert A is not None; np.savez_compressed(f"{d}/sf.npz", **A); say(f"  the file: {os.path.getsize(f'{d}/sf.npz') / len(A['t']) / 1e3:.0f} KB a frame of {A['w'][0]} x {A['h'][0]}")
        assert not ((A["t"] > WEAK[0]) & (A["t"] < WEAK[1]) & (A["set"] == 0)).any() and not ((A["t"] > WANDER[0]) & (A["t"] < WANDER[1]) & (A["set"] == 1)).any() and not ((np.abs(A["t"] - gone) < .1) & (A["set"] == 1)).any()
        # several frames at a time give what one at a time gives, to the last pixel (numpy's own library does not see to that: the note over its import)
        one, six = (look(d, step=2, limit=12, jobs=j, say=lambda s: None) for j in (1, 6)); assert all(np.array_equal(one[a], six[a]) for a in one), "threads change the answer"
        assert not (np.isin(A["t"], np.float32(two)) & (A["set"] == 0)).any(), "a camera that stands in two places was used"
        # which pixels were called sky before which something stands: by frame, with the check and without it
        Z = Lens(*lens); K0 = dict(LOOK, check=0); hp = [(s, i) for s in T for i in range(len(T[s]["C"]))]; P0 = {s: TWP(P[s]) for s in T}

        def wall(a):
            """How much of the picture is the house's white wall, and how much of that was taken for a clean sky 0.15 m round at the wall, as made and with no check by points"""
            s, i = a; q = T[s]; f = _hit(Z, q["C"][i], q["R"][i], house); big = np.isfinite(f)
            if big.mean() < .1:
                return [0., 0., 0.]
            j = np.flatnonzero((A["set"] == s) & (np.abs(A["t"] - int(q["names"][i][-10:-4]) / 4) < .01)); h = look_at(f"{d}/{(LOCKED, SECOND)[s]}/frames/{q['names'][i]}", Z, q["C"][i], q["R"][i], P0[s], 100., K0)[0]
            H = (A["holes"][A["off"][j[0]]:A["off"][j[0] + 1]].reshape(big.shape) if len(j) else 0 * big, 0 * big if isinstance(h, str) else h[0]); return [float(big.mean())] + [float((big & ((x - 1.) * np.nan_to_num(f) / Z.rf >= .15)).mean()) for x in H]
        with ThreadPoolExecutor(os.cpu_count() or 4) as pool:
            w = np.array(list(pool.map(wall, hp)))
        big = w[:, 0] > .3; say(f"[{time.time() - t0:3.0f} s] THE WHITE WALL: over 30% of the picture in {int(big.sum())} frames (up to {100 * w[:, 0].max():.0f}%); taken for a clean sky, of the wall in the {int((w[:, 0] > 0).sum())} frames it is over 10% of: {100 * w[:, 2].sum() / w[:, 0].sum():.1f}% (in {int((w[:, 2] > .01).sum())} frames) without the check by points, {100 * w[:, 1].sum() / w[:, 0].sum():.2f}% (in {int((w[:, 1] > .01).sum())}) with it")
        assert big.sum() >= 15 and w[:, 1].sum() / w[:, 0].sum() < .01 and (w[:, 1] > .01).sum() == 0
        # ---- HOW MUCH SKY, BLOCK BY BLOCK, against the share of each pixel nothing stood before when it was drawn (these pictures are mixed as numbers, not as light: read with curve 0); the walls apart, and what stands before a wall
        G = blocks_of(Z, SHARE["side"]); n = G["shape"][0] * G["shape"][1]; k = G["at"].ravel() >= 0; at = G["at"].ravel()[k]; of = lambda v: np.bincount(at, np.asarray(v, float).ravel()[k], n) / np.maximum(np.bincount(at, minlength=n), 1); name = lambda s, i: int(T[s]["names"][i][-10:-4]) / 4; Q = []  # noqa: E731
        for i in np.flatnonzero(A["blown"] == 0):
            s = int(A["set"][i]); j = next(q for q in range(len(T[s]["C"])) if abs(name(s, q) - A["t"][i]) < .01); a, b = A["gap_off"][i:i + 2]; f = _hit(Z, T[s]["C"][j], T[s]["R"][j], house); w = np.isfinite(f)[:G["shape"][0] * 8, :G["shape"][1] * 8].reshape(G["shape"][0], 8, -1, 8).mean((1, 3)).ravel(); up = over_(G, A["R"][i], 25)
            Q.append(np.stack([of(T[s]["clear"][j]), A["gap_lit"][a:b] / 250, A["gap_px"][a:b] / 250, A["gap_ask"][a:b], w, _by_house(G, A["C"][i], A["R"][i], house)], 1)[up])
        Q = np.concatenate(Q); t, lit, px, ask_, wall_, hs = Q.T; k = (ask_ == 0) & (hs == 0); some = k & (t > .1) & (t < .9); w = wall_ > .9; told = w & (ask_ == 0) & (lit > .5)
        say(f"[{time.time() - t0:3.0f} s] THE SKY BLOCK BY BLOCK, {len(Q):,} blocks over 25 degrees up, the house's own apart: asked {100 * np.mean(ask_[hs == 0] == 0):.0f}%, open {100 * t[k].mean():.1f}% in truth, {100 * lit[k].mean():.1f}% by its light, {100 * px[k].mean():.1f}% by sky_of's pixels; where part of it is open ({some.sum():,}) {100 * t[some].mean():.1f}, {100 * lit[some].mean():.1f}, {100 * px[some].mean():.1f}%. Of {w.sum():,} blocks of the white walls {100 * (w & (lit > .5)).sum() / w.sum():.0f}% have the light of a sky, {100 * told.sum() / w.sum():.1f}% are asked and called sky")
        assert np.mean(ask_[hs == 0] == 0) > .6 and abs(lit[k].mean() - t[k].mean()) < .01 and abs(lit[some].mean() - t[some].mean()) < .03 and px[some].mean() < t[some].mean() - .2 and some.sum() > 2000 and w.sum() > 5000 and told.sum() < .01 * w.sum() and (w & (lit > .5)).sum() > .5 * w.sum()
        # ---- spots ON the trees, spots a yard and more from anything, and what a perfect eye would find, by capture
        ask = kernel(); S = np.concatenate(trees); on = np.concatenate([S[:, :3] + (S[:, 3:6] - S[:, :3]) * g.uniform(size=(len(S), 1)) for _ in range(4)]); snow = np.tile(np.repeat([t[0, 0] in SNOWY for t in trees], [len(t) for t in trees]), 4); snow, on = snow[on[:, 1] > 2.5], on[on[:, 1] > 2.5]; far = np.stack([g.uniform(-22, 22, 60000), g.uniform(3, 16, 60000), g.uniform(-22, 22, 60000)], 1); far = far[_far_from(far, trees, house) > 1.]
        hs = np.concatenate([Q[0] + (Q[1] - Q[0]) * a + (Q[-1] - Q[0]) * b + np.array(n) / np.linalg.norm(n) * .02 for Q, n, name in _faces(house) for a, b in g.random((400, 2)) if name != "window"]).reshape(-1, 3); hs = hs[hs[:, 1] > 2]
        for s in (0, 1):
            q = T[s]; keep = [i for i, k in enumerate(q["sky"]) if k != "white"]; eye = dict(A); H = [Z.straight(SO.hole(q["clear"][i] > .985)) for i in keep]; n = len(keep); eye.update(C=q["Ct"][keep], R=q["Rt"][keep], off=np.arange(n + 1, dtype=np.int64) * H[0].size, **{a: np.full(n, A[a][0]) for a in ("f", "cx", "cy", "w", "h")}); K = CELLS
            me, best = Asked(A, A["holes"], (A["set"] == s) & (A["blown"] == 0), K, {}, ask), Asked(eye, np.concatenate([h.ravel() for h in H]), np.ones(n, bool), dict(K, off=0., aim=0.), {}, ask); b1, s1 = me(on); b2, s2 = me(far); b3, _ = best(far); b4, s4 = me(hs); b5, _ = best(on); say(f"  {('the first day (clear)', 'the second (grey, broken cloud)')[s]}: {me.n} frames heard of {n}. Called open from two places, by the hole asked for: "
                + "; ".join(f"{r * IN:.0f} in: limbs and twigs {100 * np.mean(b1[s1 > 1, 1] >= r):.2f}% (a perfect eye {100 * np.mean(b5[s1 > 1, 1] >= r):.2f}%), the house {100 * np.mean(b4[s4 > 1, 1] >= r):.2f}%, open air {100 * np.mean(b2[s2 > 1, 1] >= r):.0f}% (a perfect eye {100 * np.mean(b3[s2 > 1, 1] >= r):.0f}%)" for r in (.15, .3)) + (f". The limbs and twigs of the snowy trees alone: {100 * np.mean(b1[snow & (s1 > 1), 1] >= .15):.2f}%" if s else ". Were the pictures burnt white heard too, limbs and twigs at 6 in: " + (lambda b, n: f"{100 * np.mean(b[n > 1, 1] >= .15):.2f}%")(*Asked(A, A["holes"], A["set"] == s, K, {}, ask)(on))))
            assert np.mean(b1[s1 > 1, 1] >= .15) < .01 and np.mean(b4[s4 > 1, 1] >= .15) < .01, "limbs or the house called open"
            assert np.mean(b2[s2 > 1, 1] >= .15) > .5, "less than half of the open air found"
        # ---- PART 2 and 3 on a made-up grid and evidence of it, the twin turned and moved on the map
        _grid_test(d, A, trees, house, g, say, max(3, len(P[0]) // 650), ask); _by_hand(ask, say)
        # a store read inside out (its places are right, its turns the wrong way round), and a lens that is not one length and one bend, are refused and not used
        import struct
        b = f"{d}/{LOCKED}"; W = np.load(f"{b}/out/store/c2w.npy"); cam = open(f"{b}/sparse/cameras.bin", "rb").read(); w, h, f, cx, cy, k = lens
        for turn, lens_ in ((True, cam), (False, struct.pack("<QiiQQ5d", 1, 1, 3, w, h, f, cx, cy, k, .02))):
            np.save(f"{b}/out/store/c2w.npy", np.concatenate([np.concatenate([W[:, :3, :3].transpose(0, 2, 1), W[:, :3, 3:]], 2), W[:, 3:]], 1) if turn else W); open(f"{b}/sparse/cameras.bin", "wb").write(lens_); said = ""
            try:
                next(captures(d, lambda s: None))
            except RuntimeError as e:
                said = str(e)
            assert ("deg apart" if turn else "of a kind") in said, "a capture that cannot be read rightly was read"
        say(f"tune_sky: ok ({time.time() - t0:.0f} s)")
    finally:
        shutil.rmtree(d, ignore_errors=True)


def TWP(P):
    return P[np.unique(np.floor(P / LOOK["box"]).astype(np.int64), axis=0, return_index=True)[1]]


def _hit(Z, C, R, house):
    """How far (along the axis) each pixel of the straight picture meets one of the house's upright walls, nan where it does not (what stands before it is let be)"""
    D = Z.rray / Z.rray[..., 2:] @ R.T; z = np.full(D.shape[:2], np.inf); (x0, x1), (z0, z1), t = house["x"], house["z"], house["top"]
    for a, v, s in ((0, x0, -1), (0, x1, 1), (2, z0, -1), (2, z1, 1)):
        if (C[a] - v) * s <= 0:
            continue
        with np.errstate(divide="ignore", invalid="ignore"):
            q = (v - C[a]) / D[..., a]; P = C + D * q[..., None]
        b = 2 - a; lo, hi = (x0, x1) if b == 0 else (z0, z1); z = np.where((q > .3) & (P[..., b] > lo) & (P[..., b] < hi) & (P[..., 1] > 0) & (P[..., 1] < t) & (q < z), q, z)
    return np.where(np.isfinite(z), z, np.nan)


def _by_house(G, C, R, house):
    """Which blocks' lines pass the box the house stands in, eaves and all"""
    ny, nx = G["shape"]; x, y = np.meshgrid((np.arange(nx) + .5 - G["cx"]) / G["f"], (np.arange(ny) + .5 - G["cy"]) / G["f"]); D = np.stack([x, y, np.ones_like(x)], -1).reshape(-1, 3) @ R.T; e = house["eave"] + .3; lo, hi = np.array([house["x"][0] - e, -1, house["z"][0] - e]), np.array([house["x"][1] + e, house["ridge"] + .3, house["z"][1] + e])
    with np.errstate(divide="ignore", invalid="ignore"):
        a, b = (lo - C) / D, (hi - C) / D; return np.minimum(a, b).max(1).clip(0) < np.maximum(a, b).min(1)


def _folds(east, north, ground, M):
    import tune_evidence as TE
    e, n = np.meshgrid(np.float32(east).astype(float), np.float32(north).astype(float)); x = (np.stack([e, n, np.full_like(e, ground), np.ones_like(e)], -1) @ np.linalg.inv(M).T).reshape(-1, 4); return TE.fold_of(x[:, 0], x[:, 2])[1]


def _grid_test(d, A, trees, house, g, say, wild, ask):
    gd, ev, o1, o2 = (f"{d}/{x}" for x in ("grid", "ev", "sky", "ev-sky")); os.makedirs(gd); os.makedirs(ev); W, H, nz = 84, 76, 17; east, north, ground, z0 = np.arange(W) * .5 + 100.25, -np.arange(H) * .5 + 319.75, 50., 49.
    a, b, big = math.radians(33), math.radians(1.2), 1.04; U = np.array([[math.cos(a), -math.sin(a), 0], [math.sin(a), math.cos(a), 0], [0, 0, 1]]) @ np.array([[1., 0, 0], [0, 0, -1], [0, 1, 0]]) @ np.array([[1, 0, 0], [0, math.cos(b), -math.sin(b)], [0, math.sin(b), math.cos(b)]]) * big; M = np.eye(4); M[:3, :3], M[:3, 3] = U, [121., 301., ground]
    json.dump(dict(w=W, h=H, nz=nz, z0=z0, dz=1.), open(f"{gd}/grid.json", "w")); [x.astype("<f4").tofile(f"{gd}/grid-{n}.f32") for n, x in (("east", east), ("north", north), ("ground", np.full((H, W), ground)))]; json.dump(dict(M=M.ravel().tolist(), ok=True, sd=dict(shift_m=.02, turn_deg=.05, height_m=.01, tilt_deg=.03)), open(f"{d}/map.json", "w"))
    # what stands in each cell: by the limbs' own pieces, and how far its middle is from anything
    r, c, l = np.meshgrid(np.arange(H), np.arange(W), np.arange(nz), indexing="ij"); X = np.stack([east[c], north[r], z0 + l + .5], -1).reshape(-1, 3); far = _far_from((X - M[:3, 3]) @ U / big ** 2, trees, house); n = len(X); cell = lambda P: ((lambda e, u: (np.floor((320 - e[:, 1]) / .5).astype(int), np.floor((e[:, 0] - 100) / .5).astype(int), np.floor(e[:, 2] - z0).astype(int)))(P @ U.T + M[:3, 3], 0))  # noqa: E731
    S = np.concatenate(trees); S = S[S[:, 6] > .01]; P = np.concatenate([S[:, :3] + (S[:, 3:6] - S[:, :3]) * q for q in np.linspace(0, 1, 60)]); q = cell(P); k = (q[0] >= 0) & (q[1] >= 0) & (q[2] >= 0) & (q[0] < H) & (q[1] < W) & (q[2] < nz); stands = np.zeros(n, bool); stands[(q[0][k] * W + q[1][k]) * nz + q[2][k]] = True
    dice = g.random(n); V = np.where(stands & (dice < .4), PLANT, np.where((far == 0) & (dice < .5), BUILT, np.where((far > 1.3) & (dice < .2), EMPTY, 0))).astype(np.uint8); fold = _folds(east, north, ground, M); why = np.where(V > 0, 0, g.integers(1, 7, n)).astype(np.uint8)
    lies = np.flatnonzero((far > 1.3) & (V == 0) & (l.ravel() > 5)); lies = lies[g.permutation(len(lies))[:150]]; V[lies] = PLANT; why[lies] = 0      # wrong verdicts: the sky must call them open and the log must say who was wrong
    for name, x in (("verdict", V), ("flip", np.zeros(n, np.uint8)), ("fill", np.full(n, 5, np.uint8)), ("fold", fold), ("why", why), ("most", np.where(V == EMPTY, 9, 100).astype(np.uint8))):
        x.tofile(f"{ev}/ev-{name}.u8")
    json.dump(dict(v=1, w=W, h=H, nz=nz, z0=z0, dz=1.), open(f"{ev}/evidence.json", "w")); say(f"  a made-up grid and its evidence, {len(lies)} of its 'something stands' planted wrong, in the open air:"); j = cells(f"{d}/sf.npz", gd, f"{d}/map.json", ev, o1, say=lambda s: say("  " + s), ask=ask); O = np.fromfile(f"{o1}/sky-twin.u8", np.uint8); x = j["stands"]["0.15"]["all"]
    assert len(O) == n and x[1] - (O[lies] > 0).sum() <= .01 * x[0] and x[5] > .4 * x[4] and not O[(far == 0)].any(), x
    for s in (0, 1):                                              # (the made-up solves hold a few points that are wrong, in the open air: those are called open, and rightly)
        z = np.array([v for a, v in j["other"].items() if a.startswith(f"{s}:0.15:")]).sum(0); assert z[1] <= .01 * z[0] + wild, z
    m = merge(ev, o2, sky=o1, say=lambda s: say("  " + s)); V2, y2, mo, f2 = (np.fromfile(f"{o2}/ev-{x}.u8", np.uint8) for x in ("verdict", "why", "most", "flip")); new = V2 != V
    assert m == new.sum() > 1000 and (V2[new] == EMPTY).all() and (V[new] == 0).all() and not np.isin(why[new], (5, 6)).any() and (O[new] > 0).all() and (mo[new] == SKY_MOST).all() and (mo[~new] == np.where(V[~new] == EMPTY, 9, 100)).all() and (y2[new] == 0).all() and (f2[~new] == 0).all() and json.load(open(f"{o2}/evidence.json"))["sky"]["cells"] == m
    # evidence made with the twin placed otherwise is refused, and evidence with the sky already in it; and one capture without a sky is no fault
    X = M.copy(); X[0, 3] += .3; json.dump(dict(M=X.ravel().tolist(), ok=True), open(f"{d}/map2.json", "w"))
    for m2, e2 in (("map2", ev), ("map", o2)):
        try:
            cells(f"{d}/sf.npz", gd, f"{d}/{m2}.json", e2, f"{d}/no", say=lambda s: None, ask=ask)
        except SystemExit:
            continue
        raise AssertionError("evidence that cannot judge the sky was taken")
    k = A["set"] == 0; q = {a: v for a, v in A.items()}; q.update({a: A[a][k] for a in ("C", "R", "f", "cx", "cy", "w", "h", "set", "t", "blown", "sky")}, off=np.r_[A["off"][:-1][k], len(A["holes"])]); np.savez(f"{d}/one.npz", **q); j = cells(f"{d}/one.npz", gd, f"{d}/map.json", ev, f"{d}/one", say=lambda s: None, ask=ask); one = np.fromfile(f"{d}/one/sky-twin.u8", np.uint8); assert j["frames"][1] == 0 and one.max() == 1 and (one > O).sum() < .005 * (one > 0).sum(), (j["frames"], int(one.max()), int((one > O).sum()), int((one > 0).sum()))      # (a few more: the lot's middle, which the twin's own turn is reckoned from, is the cameras')
    lie = new & (stands | (far == 0)); say(f"  of the {m:,} cells the sky gave a word to, {int(lie.sum())} hold a limb or the house in truth ({100 * lie.sum() / m:.2f}%)"); assert lie.sum() <= .01 * m


def _by_hand(ask, say):
    """THE GEOMETRY BY ANOTHER ROAD: rods in the sky, cameras held any way up (upright, on either side, on their heads), lenses bent out and in. Each picture is made ray by ray: the ray of a place in the picture as
    TAKEN by Newton's rule, and whether it passes a rod by how near the two lines come: nothing of Lens, _picture or _model. Then how wide the hole round a place is said to be, against how wide it is."""
    g = np.random.default_rng(12); w, h, f, over, under = 640, 360, 440., [], []; u, v = np.meshgrid(np.arange(w) + .5, np.arange(h) + .5)
    for i in range(24):
        k = (.055, -.04, .048)[i % 3]; cx, cy = 322.5, 177.; Q, _ = np.linalg.qr(g.normal(size=(3, 3))); Q *= np.sign(np.linalg.det(Q)); C = g.uniform(-20, 20, 3); x, y = (u - cx) / f, (v - cy) / f; rd = np.hypot(x, y); r = rd.copy()
        for _ in range(20):
            r -= (r * (1 + k * r * r) - rd) / (1 + 3 * k * r * r)
        d = np.stack([x * r / rd, y * r / rd, np.ones_like(x)], -1) @ Q.T; sky = np.ones((h, w), bool); mid = C + Q @ np.array([g.uniform(-6, 6), g.uniform(-3, 3), 11.]); e = g.normal(size=3); e /= np.linalg.norm(e); A, B, thick = mid - 5 * e, mid + 5 * e, .06; n = np.cross(d, e); near = np.abs((n * (A - C)).sum(-1)) / np.linalg.norm(n, axis=-1)
        dd, de = (d * d).sum(-1), d @ e; m = A - C; t = ((d @ m) - de * (e @ m)) / np.maximum(dd - de * de, 1e-9); s = t * de - e @ m; sky &= ~((near < thick) & (t > 0) & (s > 0) & (s < 10)); lens = Lens(w, h, f, cx, cy, k); H = lens.straight(SO.hole(sky))
        Z = dict(C=C[None], R=Q[None], f=np.array([lens.rf]), cx=np.array([lens.rcx]), cy=np.array([lens.rcy]), w=np.array([lens.rw]), h=np.array([lens.rh]), off=np.array([0, H.size])); a, b, z = g.uniform(8, w - 8, 3000), g.uniform(8, h - 8, 3000), g.uniform(3, 25, 3000); q = (a - cx) / f, (b - cy) / f; X = C + np.stack([q[0] * z, q[1] * z, z], 1) @ Q.T
        said = Asked(Z, H.ravel(), np.ones(1, bool), dict(CELLS, off=0., aim=0.), {}, ask)(X)[0][:, 0]; P = (A + (B - A) * np.linspace(0, 1, 1500)[:, None] - C) @ Q; P = P[P[:, 2] > .2]; true = np.array([np.min(np.hypot(*(P[:, :2] / P[:, 2:] - [q[0][j], q[1][j]]).T) * z[j] - thick * z[j] / P[:, 2]) for j in range(len(z))]) if len(P) else np.full(len(z), 9.)
        px = z / lens.rf; c = 1 + k * (q[0] ** 2 + q[1] ** 2); a2, b2 = f * q[0] * c + cx, f * q[1] * c + cy; edge = np.minimum(np.minimum(a2, w - a2), np.minimum(b2, h - b2)) * z / f; over.append((said - np.maximum(true, 0)) / px); ok = (true < .7 * edge) & (true > 6 * px) & (true < 80 * px); under.append((said - true)[ok] / true[ok])
    over, under = np.concatenate(over), np.concatenate(under); say(f"  the holes of {len(over):,} places against rods drawn by another road, lenses bent out and in: too wide by {over.max():.1f} pixels at the very most; {100 * np.median(under):.0f}% in the middle, one in twenty over {-100 * np.percentile(under, 5):.0f}% too narrow"); assert over.max() < 1.5 and np.median(under) > -.25 and len(under) > 1000, (over.max(), np.median(under))
    # A PICTURE OF FEW POINTS: a sky down to the horizon with all its points on a tree at one side. 27 of them do not vouch for what is low in it, 300 do; and of 8, two in the sky are enough to refuse it
    lens = Lens(w, h, f, 320., 180., 0.); a = math.radians(25); R = np.array([[1, 0, 0], [0, -math.cos(a), math.sin(a)], [0, math.sin(a), math.cos(a)]]); R[:, 0] *= np.sign(np.linalg.det(R)); sky = np.ones((h, w), bool); sky[:, :120] = False; sky &= (lens.ray @ R[1].astype(np.float32)) > .04; H = lens.straight(SO.hole(sky)); el = np.degrees(np.arcsin(lens.rray @ R[1].astype(np.float32)))

    def tree(n, inside=0):
        x = np.r_[g.uniform(20, 100, n - inside), g.uniform(300, 500, inside)]; y = g.uniform(30, 150, n); return np.stack([(x - 320) / f, (y - 180) / f, np.ones(n)], 1) * 10. @ R.T
    low = lambda P: (lambda H2: (int(((H2 > 0) & (el < LOOK["high"])).sum()), int(((H2 > 0) & (el > LOOK["high"] + 1)).sum())))(asked_of_points(H, lens, np.zeros(3), R, P, 300., LOOK)[0])  # noqa: E731
    a, b, c = low(tree(27)), low(tree(300)), low(tree(8, 2)); assert a[0] == 0 < a[1] and b[0] > 5000 and c == (0, 0), (a, b, c)


# ---------------------------------------------------------------- called by hand or by a workflow

def run(a):
    if a[:1] == ["--selftest"]:
        return selftest()
    rest, kv, i = [], {}, 1
    while i < len(a):
        if a[i] == "--anyway":
            kv["anyway"] = True; i += 1
        elif a[i].startswith("--") and i + 1 < len(a):
            kv[a[i][2:]] = a[i + 1]; i += 2
        else:
            rest.append(a[i]); i += 1
    if a[:1] == ["cells"] and len(rest) == 5:
        any_ = kv.pop("anyway", False); bad = [x for x in kv if x not in CELLS]
        if not bad:
            return cells(*rest, K={x: type(CELLS[x])(float(y)) for x, y in kv.items()}, anyway=any_)
    if a[:1] == ["merge"] and len(rest) == 2 and not set(kv) - {"sky", "captures", "most"}:
        return merge(*rest, sky=kv.get("sky"), need=int(kv.get("captures", 1)), most=int(kv.get("most", SKY_MOST)))
    print("tune_sky_modal: cells <skyframes.npz> <grid dir> <twin-map.json> <evidence dir> <out dir> [--blown 1] [--anyway] | merge <evidence dir> <out dir> [--sky <dir>] [--captures 1|2] [--most 12] | --selftest | (modal run ... --run --out)"); sys.exit(1)


if __name__ == "__main__":
    run(sys.argv[1:])
