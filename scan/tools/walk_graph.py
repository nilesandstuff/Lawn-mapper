"""
ALL THE WALKS OF A MAP LAID ON ONE ANOTHER AT ONCE (core session, 2026-12-23; docs/TWIN-TUNING.md 6.10).

Today each 15 m stretch of a walk is matched by itself to the map's reference shape (twin-onref.mjs). Against the twin the
walks so placed stood 14.6 in off in the middle: the reference is itself bent by about 8 in and every walk takes the bend,
and the stretches jitter. Here nothing is matched to a reference. Every walk is a chain of places, one every 4 s, tied by
the phone's own steps as stiffly as they were measured to be (never across a jump of the tracking); and wherever two walks,
or one walk at two times, saw the same wall, trunk, fence or ground, the two sights pull their chains together. All of it is
solved at once. NO TWIN AND NO LIDAR IN IT: the lidar is printed beside it as a loose check when it is given.
Proved on made-up walks only when written (it says so itself: --selftest); the real lot is to be judged by tune_tie.py.

    python -I scan/tools/walk_graph.py <out dir> --walk <raw walk dir> [lag-<walk>.npz | - [<grids dir>]] [--walk ...]
                                       [--ties <photo_ties.py's npz>] [--lidar <lidar-built.mjs's json>] [--anyway] [--<knob> <value> ...]
    python -I scan/tools/walk_graph.py --selftest

  raw walk dir   the walk as the phone sent it (its own session frame, never after twin-onref), with onref.json beside it:
                 where the map has each stretch TODAY. That is THE START, what the whole is held to as a whole, and what every part has to beat.
                 On a map this tool has laid together before it may be that night's graph-<walk>.json: nothing then moves without a reason.
  lag-<walk>.npz tune_lag.py's: each batch of points with its own camera. Without it the phone's place at the points' own
                 moment is used; it only says which way a surface faces and how far off it was, so little hangs on it.
  grids dir      where the walk's key-*.rdepth and .sem are AS THE PAGE KEPT THEM (the study pack's folder; not tune_lag.py's mended
                 ones): with the lag file, each kept picture's own depth, 72 x 128 cells, is read beside the live points. On the five
                 real walks the live points alone gave too few upright patches (2026-12-23, run g1): a picture holds a hundred
                 times a batch's cells.

  --ties         THE WALKS TIED BY THEIR OWN PHOTOS (photo_ties.py): two photos of one place from two walks, and what lies between the walks'
                 frames there. On the real lot 1.2 in right in the middle and 4.3 on one in twenty, where the map has the same places
                 15 in apart (2026-12-23). With them the walks are first brought together by the photos alone, the phone's own path held stiff,
                 and the shapes are asked only then; a part three such ties hold to another walk is not put out for what its shapes say (step 8 still asks).

HOW, one step after another:
  1. PATCHES. The live points seen within 20 ft in 3 s, in cubes of 20 in: a flat piece of 5 points or more has a middle and
     a facing. Upright ones (walls, trunks, fences) and flat ones (ground) are kept; low plants, which are neither, fall out.
  2. THE START. Each part of a walk (between jumps) laid down WHOLE, by one turn and shift on to today's stretches; heights
     evened by the ground the parts share; then A LOOK AT THE WHOLE PART against all the other walks, 8 ft and 8 degrees
     about, and it is moved only when another place fits clearly better. Over a jump the session's frame moved and the phone did
     not: the parts on either side of it are held, loosely (6 in, 3 degrees), to put the phone in one place there, looking one way.
  3. PAIRS, found afresh every round: a patch and the nearest patch of each other walk facing the same way (or of its own
     walk more than 40 s away). What is asked of a pair is only their distance ALONG THE FACING the two share: that is zero for
     two sights of one wall wherever on it they fell, and for two sights of one round trunk from any two sides. So a lone
     straight wall holds one way only, trunks hold both, and flat lawn holds the height.
  4. A PAIR'S SAY falls with the depth's own error at its distance, with how many pairs the same two spells of 8 s already have
     (their errors are one error), with how many spells saw that place and how well the photos hold it (crowd), and to nothing when it is far off what all the others say (a wrong match is outvoted).
  5. ONE SIZE A WALK, held near its size today (0.7%); the middle size of all of them does not move.
  6. WHAT FIXES IT ON THE MAP: when all is solved, one turn, one shift and one height for ALL the walks, the ones that keep
     them, on the whole, where they are on the map today.
  7. IS EACH PART IN ITS PLACE? What it saw must stand on what the other walks saw (LANDED), and nowhere else as well (LEAD).
     A part that fails is taken out, the rest solved again, and it is tried once more on them; failing again, it KEEPS TODAY'S
     PLACING and the log says so. A part too short to tell is told by the one beside it, over the jump. (Counting ties does not find such a part: a walk 40 in off found wrong matches that agreed.)

  8. IS EACH PART BETTER PLACED THAN TODAY? Asked of solves that had not seen what they are asked (below), part by part (proof, unproved): its photo ties to
     the other walks held out, by bunches of one spell of 10 s with one other walk, must stand nearer than on today's map, by a third, on six bunches in ten;
     come from enough spells and places (a part tied at one end swings at the other); the two halves of the lot must agree where it is; its ground must not
     agree worse; and one that would move over 30 in needs the upright things to bear it out. ONE THAT CANNOT SHOW IT KEEPS TODAY'S PLACING to the last
     figure, the rest are solved again without it, and the log says why. No two walks are to stand farther apart than today either (farther). A part already
     as right as this makes it goes along for the others to lie on; when every part is, nothing is moved. ONE LAID ON AN EARLIER NIGHT is asked no differently, and so
     took the walks that hung on it down with it; the word join (joining) has it stand, and the rest laid on it. (2026-12-23, made-up lots, 30 sorts of trouble,
     578 parts moved by this rule: none stood over 1 in worse than today in its middle, nor 3 in worse on one in five of its moments.)

HOW IT KNOWS WHETHER IT WORKED, with no twin: a fifth of the lot at a time held out BY PLACE and the misfit there before and
after; the lot parted in two halves and solved by each alone; the heights of ground that two passes or more saw; and, to be read only, each walk left out and
laid back by its own ties (on a map of more than `leave` walks not asked: it is a trial a walk). The last lines say in plain words whether to believe it.
WHAT IT CANNOT TELL: ties that are wrong all alike by under 30 in, a walk's every one; walks well tied to one another and to the rest at one place only,
which may swing about it together; a bend that every walk shares; the size of them all.

IT WRITES, in <out dir>: graph-<walk>.json, in onref.json's own shape, so whatever reads that can read this in its place:
  {v: 1, by: "the walks together", held: true, reachM: 30, windows: [{c, M: {theta, tx, ty, s}, up, t, sd}], fallback}
  c: metres walked; M: the session's [x, -z] to the map; up: metres to add to the height AFTER the size (new: today's readers
  leave it out and lose only the heights); t: seconds; sd: how sure across the ground, m an axis. A window every 2 m, in order, and one
  at each side of a jump. A part left out has today's own windows, its height kept level with the walk's other parts. NOT BELIEVED AS A WHOLE: graph-<walk>.json is today's
  placing, untouched but for "refused": true, and what was solved goes to refused-<walk>.json (--anyway writes it all the same).
  EVERY WALK ASKED OF HAS ITS graph-<walk>.json, one that could not be read too; "refused": true or "out": true in it means it is today's.
  graph.json: its own numbers (private like every file of a walk: the log holds none of its places); a part's at: its first and last second; its proof's laid: its ties to what an update has laid.
The log: counts, inches, feet, degrees, shares and seconds only.
"""
import json
import math
import os
import re
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tune_lag as TL  # noqa: E402  (first: it holds numpy to one thread a process)
import tune_place as TP  # noqa: E402
from tune_prep import on_map  # noqa: E402
import numpy as np  # noqa: E402
import scipy.sparse as sp  # noqa: E402
import scipy.sparse.linalg as sl  # noqa: E402
from scipy.linalg import cho_factor, cho_solve  # noqa: E402
from scipy.ndimage import gaussian_filter  # noqa: E402
from scipy.spatial import cKDTree  # noqa: E402

IN, FT = 39.3701, 3.28084
DROP = (2, 10, 11)              # label + 1: sky, vehicle, person (reference-build.mjs)
# every knob, with what it is; --<name> <value> on the command line
KNOBS = dict(
    sure=0.3,                   # a picture's cell is read from this confidence of its raw depth (surfaces.py CAST_CONF)
    uprights=60,                # upright patches kept in each spell (chosen by lot, the near ones likelier)
    far=6.0,                    # m: points farther from the phone than this are not read
    spell=3.0,                  # s: a patch is what was seen within so long
    cube=0.5,                   # m: and in a cube of this size
    tall=0.5,                   # m: its height
    lattices=2,                 # so many sets of cubes, each set over
    least=5,                    # points in a patch
    graze=0.3,                  # an upright patch facing farther off the line of sight than this (a cosine) is dropped: a trunk's edge smeared on to what is behind
    grounds=15,                 # ground patches kept in each spell: the ground is everywhere, a few say all it can
    most=60.0,                  # thousand patches in the whole solve, all walks together; more are thinned by lot, every walk alike (ten walks of 40 minutes hold 600)
    node=4.0,                   # s between the places solved for
    wander=0.4,                 # in a root second an axis: the phone's own path (0.42 to 0.91 measured by itself; with `bend` beside it 0.4 held out best, TWIN-TUNING 6.19)
    turn=0.1,                   # degrees a root second (0.10 to 0.18 measured)
    rise=0.25,                  # in a root second: its height
    bend=3.0,                   # in an axis: how far a moment may stand from its part laid down WHOLE (0: not asked). The phone's path wanders a step at a
                                # time but comes back (it knows places again): five real paths of 13 to 20 minutes lie 4.5 to 10.6 in off one
                                # whole placing, where steps that never came back would be out by feet
    turned=1.0,                 # degrees: the same for the way it is turned
    slow=60.0,                  # s: moments nearer in time than this are bent alike: as many own words as a part has such spells
    same=3.0,                   # photo ties of the same two 8 s spells that count in full; the rest share that much say
    size=0.3,                   # per cent: how far a walk's size may lie from today's (the five paths of the second lot: 0.3 apart)
    apart=40.0,                 # s: a walk is not matched to itself closer in time than this (that would be the phone agreeing with itself)
    votes=1.0,                  # pairs of the same two 8 s spells that count in full; the rest share that much say
    crowd=30.0,                 # and so many such pairs of spells one spell has a say in full with (0: no end to them); half as many where a bunch of photo ties holds it, and so on down
    give=6.0,                   # a step of the phone's path this many times its own wander off loses its say (0: never)
    depth=0.8,                  # per cent of the distance: how far a patch may stand off by the depth's own error
    seen=0.8,                   # in: and at any distance
    over=6.0,                   # in: over a jump the phone itself went nowhere, to within this (and 3 degrees); 0: nothing across one
    pull=36.0,                  # in: how loosely a part as a whole is held to where it started
    today=0.0,                  # in an axis (0: not asked): how loosely every MOMENT is held to where today's map has it. Where no tie is near, the phone's own path is
                                # all that says where a walk went, and it wanders; today's place, 10 to 20 in out, then is the better witness, and
                                # where ties are near it is nothing beside them (an inch or two each). One error to a stretch of `stretch` m, not to a moment
    stretch=15.0,               # m walked that today's map placed as one (refkeep.js STEP_M)
    reach=8.0,                  # ft either way: the look at a whole part before anything is matched
    every=2.0,                  # m of walking between the windows written
    leave=6,                    # each walk is left out and laid back only on a map of so many walks or fewer (nothing is decided by it)
    folds=5,                    # the lot is held out by place in so many goes
    jobs=4,                     # processes
    tell=0,                     # 1: every round says what it did
)
ROUNDS = ((1.0, .5, 30.), (.8, .4, 30.), (.6, .3, 10.), (.5, .2, 4.), (.4, .12, 2.), (.3, .07, 1.), (.25, .04, 1.), (.25, .04, 1.), (.25, .04, 1.))     # gate m, softness m, how much stiffer the path
QUICK = ((.8, .4, 30.), (.5, .2, 4.), (.35, .1, 1.), (.25, .04, 1.), (.25, .04, 1.), (.25, .04, 1.))          # the same end, for the trials
TIED = ((0., 1.5, 30.), (0., .8, 30.), (0., .4, 10.), (0., .2, 4.), (0., .1, 2.), (0., .05, 1.), (0., .05, 1.), (0., .05, 1.))        # by the photos alone
AGAIN = ((.4, .1, 1.), (.25, .04, 1.), (.25, .04, 1.))                                                        # from a place already good
SETTLED_IN = 0.5                # the last round is done again while it still moves the walks this much
TILE_M = 5.5                    # 18 ft tiles for what is held out
# when a part is in its place (step 7) and when the whole is believed: set on made-up lots, where right parts landed 0.56 to 0.83 with a lead
# of 0.4 to 0.7 and wrong ones 0.24 to 0.40 with under 0.2
LANDED_IN, LANDED_SHARE, LEAD_LEAST, TIES_LEAST = 5.0, 0.75, 0.25, 40
# when a part is moved from where today's map has it (unproved): held-out ties to other walks from so many bunches, spells of 10 s and 18 ft tiles; nearer than
# today by this much, on this share of the bunches; the two halves of the lot agreeing on it by this share of how far the ties stand apart today
BUNCHES, SPELLS, PLACES, NEARER, BETTER, HALVES = 8, 6, 4, .7, .6, .6
FEW = (5, 4, 3)                 # or so many bunches, spells and tiles where every bunch is nearer, and by half
PAIR = (6, 1.25, 1.)            # and no two walks are to stand farther apart than today: so many bunches between them, by this share and so many inches
RIGHT_IN = 6.                   # a part no nearer than today goes along with the others when its held-out ties stand this near: it is right where it is
SMALL_IN = 4.                   # (halves this near are near enough, whatever today's map has)
FAR_END = .35                   # a fifth of a part is not to be less sure than this share of it an axis (what is tied at one end only swings at the other)
FAR_IN, BORNE_OUT = 30., .8      # a part moved farther than this from today's (the real ones moved 3 to 21) is not moved on the photos' word alone: the upright things must come nearer too, by this
ALL_HALVES_IN, SHARE = 8., .3                       # and the whole: how near its halves agree, how much of the walking is moved
WALLS, WALLS_NEARER, WALLS_HALVES_IN = 200, .6, 6.          # the same by upright things alone, where there are no photos to ask
# TWO WITNESSES THAT SAY THE SAME (2026-12-25; docs/TWIN-TUNING.md 6.70; live; TUNE_OLD=bothsay turns it back): on the first lot a part whose held-out photo ties stood 6 in apart for 18, on 88% of 17 bunches, and
# whose upright things stood nearer too, was left for having its ties in 3 places and not 4, and the walls were then asked as if there were no photos. Where BOTH say nearer, so much is
# enough of each: bunches, spells, places; the walls' share of today's; and the two bars that go by today's error, let out to this (a map that is less wrong had made them stricter)
BOTH_SAY, BOTH, BOTH_WALLS, BOTH_HALVES, BOTH_FAR = True, (4, 3, 2), .8, .9, .5


def both_say():
    old, new = (set(os.environ.get(k, "").replace(",", " ").split()) for k in ("TUNE_OLD", "TUNE_NEW"))
    return "bothsay" not in old and (BOTH_SAY or "bothsay" in new)


# WHAT AN EARLIER NIGHT LAID STANDS, AND THE REST IS LAID ON IT (2026-12-25; docs/TWIN-TUNING.md 6.70; TUNE_NEW=join, off; TUNE_OLD=join turns it back once it is live). A map half laid stayed half laid for ever:
# the laid parts, 2 to 4 in right, can be bettered by no solve that has not seen their ties; the bars that go by today's error are the stricter the better they were laid; so they went out first, and took with them the
# ties the rest hung on. With the word a laid part that tonight's own ties still bear out (vouched) and that no solve betters stands still in every solve, is not judged, and is written word for word. JOIN_IN: how near the
# ties to the others that stand have to be (the middle bunch, across the ground; between two walks alone, twice that), from BOTH[0] bunches up: what was once let in on so many is not to be too few the next night. JOIN_UP: the
# same in HEIGHT, a bar of its own, for the ties are good to 0.7 in there and nothing after it asks: by the 6 in a laid walk 5.5 in too high stood, the four that were right were levelled on it, 3 to 3.5 in up, and the next
# night all of it stood together (a made-up lot; 2 in is set on made-up lots too). (reference-laid.mjs reads the switch out of this very line: one place to turn it)
JOIN, JOIN_IN, JOIN_UP = False, RIGHT_IN, 2.


# A MAP WHOSE WALKS ALL START WHERE THE PHOTOS' OWN VOTE PUT THEM (trail_start.py; 2026-12-26; docs/TWIN-TUNING.md 6.72 b; TUNE_NEW=secondlook, off; a NEW RULE, written after both real lots had been looked at, its numbers chosen on made-up
# yards). `Nearer than today by a third` cannot be asked of it: today's placing was itself made of the held-out ties the proof asks it to better, so the laying stood down from every such start, though on made-up yards it came nearer the truth
# on 327 of 328 parts. So: (1) today is laid WHOLE AGAIN without the held-out ties before they are asked of it (Yard.whole); (2) the LOT is asked whether solved it stands no farther by them (lot_nearer); (3) each PART is asked in plain inches
# whether it may be CALLED laid (unsure): so many bunches, spells and places; its held-out ties 12 in apart in the middle at most and 20 at 80 in 100, the halves 8, its worst fifth sure to 5 an axis. All parts are taken or none, for one is worth
# no more than what it is tied to; one not sure goes where the solve has it with no sureness in its file (sd null), and a walk with no sure part is not counted among the laid.
VOTE = "its photos, from the phone's own trail"             # (what trail_start.py writes in such a walk's file)
VOTED, VOTED_IN = (4, 3, 2), (12., 20., 8., 5.)


def second_word():
    return "secondlook" in set(os.environ.get("TUNE_NEW", "").replace(",", " ").split())


# A WALK WITH NO PLACE, PUT BY ITS PHOTOS AND BENT BY THEM (photo_place.py; 2026-12-27; docs/TWIN-TUNING.md 6.75; the word bends with photoplace, off). The same trouble once more: such a start is made of the very ties the proof asks it to better, 1 to 4 in from the truth on made-up
# yards, so `nearer than today by a third` was never shown, nothing was believed, and the walk found best had no place that night, where one laid stiff and 16 in out was laid. So with the word such a part is not asked to be BETTER than it stands but whether it is BORNE OUT there: by the bars of `unsure`, in plain inches,
# asked of ties no solve had seen, and by the solve moving it no farther than the photos alone may (FAR_IN). Then it is laid, over the others' one zero, with heights. One feet wrong is not: its held-out ties stand feet apart, or the solve would carry it feet
CAME = "its photos, on the walks that stand"                # (what photo_place.py writes in such a walk's file)


def came(s, p):
    """Is this part's start its photos', bent, and the word on?"""
    old, new = (set(os.environ.get(k, "").replace(",", " ").split()) for k in ("TUNE_OLD", "TUNE_NEW")); return "bends" in new and "bends" not in old and onref(s.W[s.parts[p]["w"]]).get("by") == CAME


def borne_out(d):
    # (by the plain bars, never against today's: today IS the good start, and one 1.3 in off was refused for having begun well: its held-out ties 3.4 in apart after the solve, 2.3 before; 2 of 13 such starts were laid by neither knob set, 2026-12-27)
    return bool(d) and not unsure(dict(d, today=VOTED_IN[0], today80=VOTED_IN[1])) and d.get("moved", 0) <= FAR_IN


def by_vote(W):
    """With the word, and every walk of the map there by the vote. One laid or cornered walk among them: as without the word (but was_laid then goes by the part, not by the walk)"""
    return second_word() and bool(W) and all(onref(x).get("by") == VOTE for x in W)


def joining():
    old, new = (set(os.environ.get(k, "").replace(",", " ").split()) for k in ("TUNE_OLD", "TUNE_NEW"))
    return "join" not in old and (JOIN or "join" in new)


def say(s):
    print(s[:889], flush=True)


def pct(v, q=(50, 80, 95), k=IN, d=1):
    """50 / 80 / 95% of |v|, in inches"""
    v = np.abs(np.asarray(v, float)); v = v[np.isfinite(v)]
    return " / ".join(f"{x * k:.{d}f}" for x in np.percentile(v, q)) if len(v) else "none"


def spin(p, a):
    """Plan places turned by a (rad)"""
    c, s = np.cos(a), np.sin(a); return np.stack([c * p[..., 0] - s * p[..., 1], s * p[..., 0] + c * p[..., 1]], -1)


def wrap(a):
    return (a + np.pi) % (2 * np.pi) - np.pi


def rigid(a, b, w=None, rounds=12, soft=.05):
    """The turn and shift that lays a (n,2) on b, a place far off outvoted. -> q, d, miss (n,)"""
    w = np.ones(len(a)) if w is None else np.asarray(w, float); u = np.ones(len(a))
    for i in range(rounds):
        W = w * u; W = W / W.sum(); ma, mb = W @ a, W @ b; A, B = a - ma, b - mb
        q = math.atan2((W * (A[:, 0] * B[:, 1] - A[:, 1] * B[:, 0])).sum(), (W * (A * B).sum(1)).sum()); d = mb - spin(ma, q); e = np.linalg.norm(spin(a, q) + d - b, axis=1)
        k = max(soft, 1.5 * float(np.median(e))); u = 1 / np.maximum(1, e / k) if i < 5 else 1 / (1 + (e / k) ** 2)
    return q, d, e


# ---------------------------------------------------------------- what a walk kept

def plan(p):
    """Session x, y up, z -> [x, -z, y]: plan first, height last (onref.json's own [x, -z])"""
    p = np.asarray(p, float); return np.stack([p[..., 0], -p[..., 2], p[..., 1]], -1)


def points(raw, lag, tr):
    """The live points within reach of the phone. -> t, P (n,3) plan, cam (n,3) plan, z (m from the phone), whether by the lag file"""
    if lag:
        L = TL.load(lag); of = L["b_of"]; ok = L["b_ok"][of]; t = L["b_t"][of].astype(float); tau = np.nan_to_num(L["b_tau"][of].astype(float)); P = L["b_xyz"].astype(float)
        lab, fl = L["b_label"], L["b_flags"]
        cam = tr.at(t)[1]; cam[ok] = L["b_gl"][of[ok], :3, 3]; t = np.where(ok, t + np.clip(tau, -1, 0), t); keep = np.ones(len(t), bool)
    else:
        got = TL.read_points(raw)
        if got is None:
            return None
        t, P, lab, fl = (got[k] for k in ("t", "xyz", "label", "flags")); cam = tr.at(t)[1]
    keep = np.isfinite(P).all(1) & ((fl & 7) == 0) & ~np.isin(lab, DROP); t, P, cam = t[keep], plan(P[keep]), plan(cam[keep])
    return t, P, cam, np.linalg.norm(P - cam, axis=1)


def pictures(lag, grids, K):
    """Every kept picture's raw depth whose camera tune_lag.py found, at its own moment. -> t, P, cam (plan), z, pictures; or None"""
    L = TL.load(lag); out = []; n = 0
    for i in np.flatnonzero((L["kind"] == "rdepth") & L["ok"] & (L["batch"] >= 0) & np.isin(L["how"], (1, 3)) & ~L["filled"]):
        stem = os.path.join(grids, str(L["name"][i]).rsplit(".", 1)[0]); G = TL.read_grid(stem + ".rdepth")
        if G is None:
            continue
        P, z, conf, k = TL.grid_points((L, i), G); m = (conf >= K["sure"]) & (z < K["far"]) & (z > .3); b = L["batch"][i]; at = float(L["b_t"][b]) + float(np.clip(np.nan_to_num(L["b_tau"][b]), -1, 0))
        if os.path.exists(stem + ".sem"):
            u = np.fromfile(stem + ".sem", "u1")
            if len(u) >= 4 + TL.NX * TL.NY:
                m &= ~np.isin(u[4:4 + TL.NX * TL.NY][k] + 1, DROP)          # (the file holds the label, DROP is label + 1)
        if m.sum() >= 50:
            n += 1; out.append((np.full(m.sum(), at), plan(P[m]), np.tile(plan(L["gl"][i][:3, 3]), (int(m.sum()), 1))))
    if not out:
        return None
    t, P, cam = (np.concatenate([o[k] for o in out]) for k in range(3)); return t, P, cam, np.linalg.norm(P - cam, axis=1), n


def patches(t, P, cam, z, bounds, K):
    """pieces() on the cubes as they lie and, for upright things, on cubes set half over: a trunk is cut by one lattice and not by the next."""
    A = [pieces(t, P, cam, z, bounds, K, k / max(1, K["lattices"])) for k in range(int(K["lattices"]))]
    for B in A[1:]:
        for k in B:
            if k != "up":
                B[k] = B[k][B["up"]]
        B["up"] = B["up"][B["up"]]
    return {k: np.concatenate([B[k] for B in A]) for k in A[0]}


def pieces(t, P, cam, z, bounds, K, over=0.):
    """Flat pieces, seen within a spell of one part: P middle, N facing the phone, t, z, up (upright; else ground), part, use (a
    ground patch past the few a spell is kept for the checks alone)."""
    part = np.searchsorted(bounds, t); T = np.floor(t / K["spell"]).astype(np.int64) * 64 + part; V = np.floor(P / [K["cube"], K["cube"], K["tall"]] + over).astype(np.int64)
    V -= V.min(0)
    n = V.max(0) + 1; key = ((T * n[0] + V[:, 0]) * n[1] + V[:, 1]) * n[2] + V[:, 2]; o = np.argsort(key, kind="stable"); key = key[o]; P, cam, z, t = P[o], cam[o], z[o], t[o]
    st = np.r_[0, np.flatnonzero(np.diff(key)) + 1]; n = np.diff(np.r_[st, len(key)]); g = n >= K["least"]; k = np.repeat(g, n)
    P, cam, z, t, part = P[k], cam[k], z[k], t[k], part[o][k]; n = n[g]; st = np.r_[0, np.cumsum(n)[:-1]]
    add = lambda a: np.add.reduceat(a, st, axis=0)  # noqa: E731
    w = np.ones(len(P)); L = N = m = s = None
    for _ in range(3):                                     # a wild cell, or a leaf before a wall, is outvoted
        s = np.maximum(add(w), 1e-9); m = add(P * w[:, None]) / s[:, None]; D = P - np.repeat(m, n, 0)
        C = np.stack([add(w * D[:, a] * D[:, b]) / s for a, b in ((0, 0), (0, 1), (0, 2), (1, 1), (1, 2), (2, 2))], 1)
        L, U = np.linalg.eigh(C[:, [0, 1, 2, 1, 3, 4, 2, 4, 5]].reshape(-1, 3, 3)); N = U[:, :, 0]; d = np.abs((D * np.repeat(N, n, 0)).sum(1))
        q = np.repeat(np.sqrt(np.maximum(L[:, 0], 1e-6)), n); w = 1 / (1 + (d / np.minimum(.04, 1.5 * q)) ** 2) ** 2
    v = add(cam - P) / n[:, None]; N = np.where((N * v).sum(1)[:, None] < 0, -N, N); L = np.sqrt(np.maximum(L, 0)); up, gr = np.abs(N[:, 2]) < .35, N[:, 2] > .8
    ok = (L[:, 0] < .03) & (L[:, 1] > .03) & (s > .5 * n) & (gr | (up & ((N * v).sum(1) > K["graze"] * np.linalg.norm(v, axis=1))))
    S = dict(P=m[ok], N=N[ok], t=(add(t) / n)[ok], z=(add(z) / n)[ok], up=up[ok], part=part[st][ok])
    r = np.random.default_rng(0).uniform(size=ok.sum()) * (1 + S["z"] / 3); sp_ = np.floor(S["t"] / K["spell"]).astype(np.int64); S["use"] = np.ones(len(r), bool)
    for q, most in ((np.flatnonzero(~S["up"]), K["grounds"]), (np.flatnonzero(S["up"]), K["uprights"] / max(1, K["lattices"]))):
        q = q[np.lexsort((r[q], sp_[q]))]
        if len(q):
            a = np.r_[0, np.flatnonzero(np.diff(sp_[q])) + 1]; S["use"][q[np.arange(len(q)) - np.repeat(a, np.diff(np.r_[a, len(q)])) >= most]] = False
    k = S["use"] | ~S["up"]                                 # (ground past the few is kept for the checks; upright past the many is not kept at all)
    return {n: v[k] for n, v in S.items()}


def fewer(W, K):
    """The patches thinned to so many in all, every walk alike: the time and the memory grow with them, what they say hardly does (votes)."""
    n = sum(int(x["S"]["use"].sum()) for x in W); share = 1000 * K["most"] / max(1, n)
    if share >= 1:
        return W
    out = []
    for i, x in enumerate(W):
        S = x["S"]; lot = np.random.default_rng(i).uniform(size=len(S["t"])) < share; k = ~S["up"] | lot; S = {n: v[k] for n, v in S.items()}; S["use"] = S["use"] & lot[k]; out.append(dict(x, S=S))
    return out


def startcut(raw):
    """Seconds of the walk's start that the tools leave out (the phone still finding itself)"""
    out = 0.
    for f in ("start.json", "view.json"):
        try:
            out = max(out, float(json.load(open(os.path.join(raw, f))).get("startCutS") or 0))
        except Exception:
            pass
    return out


def read_walk(raw, lag, K, grids=None):
    """-> what the graph needs of one walk, or why not (str)"""
    name = os.path.basename(os.path.normpath(raw)).replace("raw-", "")
    if "video-placed" in onref(raw).values():            # (a bench print, docs/TWIN-TUNING.md 6.92 (4) 5: no laying starts from it)
        return f"walk {name}: placed by its own video, a bench print: REFUSED, never laid"
    tr, broken, soft, said = TP.read_path(raw)
    if len(tr.t) < 50:
        return f"walk {name}: only {len(tr.t)} places of the phone: left out"
    a = np.concatenate([np.fromfile(p, "<f4")[:os.path.getsize(p) // 40 * 10].reshape(-1, 10) for p in TL._parts(raw, "track", "bin")]).astype(float)
    a = a[np.isfinite(a[:, :2]).all(1)]; a = a[np.argsort(a[:, 0], kind="stable")]
    odo = np.interp(tr.t, a[:, 0], a[:, 1]); i = np.flatnonzero(broken); bounds = (tr.t[i - 1] + tr.t[i]) / 2; cut = startcut(raw)
    if tr.t[0] + 5 < cut < tr.t[-1] - 60 and not (np.abs(bounds - cut) < 5).any():
        bounds = np.sort(np.r_[bounds, cut])              # what came before the start's cut is a part of its own
    if on_map(raw) is None and not onref(raw).get("fallback"):
        return f"walk {name}: has no place on the map today: left out"
    got = points(raw, lag, tr)
    if got is None or len(got[0]) < 1000:
        return f"walk {name}: too few live points: left out"
    t, P, cam, z = got; n = len(t); pic = pictures(lag, grids, K) if lag and grids else None
    if pic:
        t, P, cam, z = (np.concatenate([a, b]) for a, b in zip((t, P, cam, z), pic))
    k = (z < K["far"]) & (z > .3)
    for b in bounds:
        k &= ~((t > b - .2) & (t < b + 1.))               # (a point is stamped up to a second after its sight: near a jump it may be of the other part)
    if k.sum() < 1000:
        return f"walk {name}: too few live points within {K['far'] * FT:.0f} ft: left out"
    S = patches(t[k], P[k], cam[k], z[k], bounds, K); right = np.stack([tr.R[:, 0, 0], -tr.R[:, 2, 0]], 1); cs = plan(tr.C)
    return dict(id=name, raw=raw, t=tr.t, cs=cs, odo=odo, head=np.unwrap(np.arctan2(right[:, 1], right[:, 0])), bounds=bounds, soft=np.cumsum(soft ** 2), S=S, n=n, said=said, lag=bool(lag), pics=(pic[4], len(pic[0])) if pic else (0, 0))


def today(W, odo):
    """Where the map has a walk at these metres walked. -> M (n, 4): theta, tx, ty, s; nan where nothing places it. A moment past the reach of every
    stretch has the walk's own corners' fit when there is one (fallback), as the update itself does (twin-onref.mjs nearestOf; tune_prep.on_map has none there)"""
    u, i = np.unique(np.round(odo, 2), return_inverse=True); out = np.full((len(u), 4), np.nan); place, back = on_map(W["raw"]), onref(W).get("fallback")
    for k, o in enumerate(u):
        M = place(float(o)) if place else None
        if M is not None:
            out[k] = [math.atan2(-M[2, 0], M[0, 0]), M[0, 3], -M[2, 3], math.hypot(M[0, 0], M[2, 0])]
        elif back:
            out[k] = [back["theta"], back["tx"], back["ty"], back.get("s") or 1.]
    return out[i.ravel()]


def heights(W, odo):
    """What the map adds to a walk's heights at these metres walked, when its placing is an earlier night's of this very tool; else None (one height a walk, the update's to set)"""
    o = onref(W); w = [x for x in o.get("windows") or [] if x.get("up") is not None]
    if o.get("by") != "the walks together" or not w:
        return None
    c = np.array([x["c"] for x in w]); return np.array([x["up"] for x in w], float)[np.abs(np.asarray(odo, float)[:, None] - c).argmin(1)]


def onref(W):
    """The walk's own onref.json, or what one looks like that places nothing"""
    f = os.path.join(W["raw"] if isinstance(W, dict) else W, "onref.json")
    try:
        return json.load(open(f))
    except (OSError, ValueError):
        return dict(v=1, by="its own corners", reachM=30, windows=[], fallback=None)


def by(M, p):
    """Plan places p (n,3) through placings M (n,4)"""
    return np.c_[spin(p[:, :2], M[:, 0]) * M[:, 3:4] + M[:, 1:3], p[:, 2] * M[:, 3]]


# ---------------------------------------------------------------- the whole

class Sums:
    """The normal equations J'WJ x = b, solved by conjugate gradients: a direct solve of ten walks takes seven seconds a round, this one. Helped
    along by what is easy to invert: each chain by itself (a node and its neighbours), and all of it bent coarsely, half a minute at a time."""

    def __init__(s, yard, J, W, can):
        n = 4 * yard.n; P = sum((j[:, :n].T @ sp.diags(w) @ j[:, :n] for j, w in zip(J, W)), sp.csr_matrix((n, n))); s.fix = 1e-3 + (1 - can)
        P = P.tocoo(); i, j = P.row // 4, P.col // 4; g = (np.abs(i - j) <= 1) & (yard.p[i] == yard.p[j]); P = sp.csr_matrix((P.data[g], (P.row[g], P.col[g])), (n, n))      # (a photo tie joins two chains: 13,000 of them left in took 5 s a step)
        s.chain = sl.splu((P + sp.diags(s.fix[:n])).tocsc(), permc_spec="NATURAL", diag_pivot_thresh=0., options=dict(SymmetricMode=True)); s.n = n
        s.J = sp.vstack([J[0] + J[1], J[2]]).tocsr() if len(J) == 3 else J[0]; s.Jt = s.J.T.tocsr(); s.w = np.r_[W[0], W[2]] if len(W) == 3 else W[0]; R, C, V = [], [], []
        c = 0
        for x in yard.parts:
            o, m = x["o"], x["m"]
            if not m or not can[4 * o:4 * (o + m)].any():
                continue
            h = max(1, int(round(m / 8))); u = np.arange(m) / (m - 1) * h; mid = yard.C[o:o + m].mean(0)
            for q in range(h + 1):
                f = np.maximum(0, 1 - np.abs(u - q)); i = np.flatnonzero(f > 0); g = f[i]; D = yard.C[o + i] - mid
                R += [4 * (o + i), 4 * (o + i) + 1, 4 * (o + i) + 2, 4 * (o + i) + 3, 4 * (o + i), 4 * (o + i) + 1]; C += [np.full(len(i), c + k) for k in (0, 1, 2, 3, 3, 3)]
                V += [g, g, g, g, -g * D[:, 1], g * D[:, 0]]; c += 4
        k = s.J.shape[1] - n; R.append(n + np.arange(k)); C.append(c + np.arange(k)); V.append(np.ones(k)); R = np.concatenate(R)
        s.Z = sp.csr_matrix((np.concatenate(V) * can[R], (R, np.concatenate(C))), (n + k, c + k)); s.Zt = s.Z.T.tocsr()
        B = s.J @ s.Z; B = (B.T @ sp.diags(s.w) @ B).toarray(); B[np.diag_indices(len(B))] += np.where(B.diagonal() > 0, 1e-6 * B.diagonal(), 1.); s.coarse = cho_factor(B)

    def near(s, r):
        return np.r_[s.chain.solve(r[:s.n]), np.zeros((len(r) - s.n, r.shape[1]))] + s.Z @ cho_solve(s.coarse, s.Zt @ r)

    def solve(s, b, tol=1e-4):
        """b (n, k) -> x (n, k)"""
        x, r = np.zeros_like(b), b.copy(); z = s.near(r); p = z.copy(); q = (r * z).sum(0); q0 = np.maximum(q, 1e-30)
        for _ in range(400):
            h = s.Jt @ (s.w[:, None] * (s.J @ p)) + s.fix[:, None] * p; a = q / np.maximum((p * h).sum(0), 1e-30); x += a * p; r -= a * h; z = s.near(r); n = (r * z).sum(0)
            if (n < tol ** 2 * q0).all():
                break
            p = z + n / np.maximum(q, 1e-30) * p; q = n
        return x


class Yard:
    """Every walk's chain of places. C (n,3), y (n,): where each node stands on the map and how the session is turned there; ls (walks,):
    the logarithm of each walk's size. A moment between two nodes is carried by both."""

    def __init__(s, W, K):
        s.W, s.K, s.parts, t, cs, w, p = W, K, [], [], [], [], []; o = 0
        for i, x in enumerate(W):
            e = np.r_[x["t"][0] - 1, x["bounds"], x["t"][-1] + 1]
            for k, (a, b) in enumerate(zip(e[:-1], e[1:])):
                r = np.flatnonzero((x["t"] > a) & (x["t"] <= b)); a, b = (x["t"][r[0]], x["t"][r[-1]]) if len(r) else (0, 0)
                m = max(2, int(round((b - a) / K["node"])) + 1) if b - a >= 5 else 0
                s.parts.append(dict(w=i, k=k, r=r, o=o, m=m, a=a, b=b)); T = np.linspace(a, b, m); t.append(T); w.append(np.full(m, i)); p.append(np.full(m, len(s.parts) - 1))
                o += m
                cs.append(np.stack([np.interp(T, x["t"][r], x["cs"][r, c]) for c in range(3)], 1) if m else np.zeros((0, 3)))
        s.t, s.cs, s.w, s.p, s.n = np.concatenate(t), np.concatenate(cs), np.concatenate(w), np.concatenate(p), o; s.C, s.y = np.zeros((o, 3)), np.zeros(o)
        s.on = np.array([q["m"] > 0 for q in s.parts]); s.i = np.flatnonzero(np.diff(s.p) == 0)       # the steps: node i to i + 1
        s.loose = np.array([np.interp(s.t[i + 1], W[s.w[i]]["t"], W[s.w[i]]["soft"]) - np.interp(s.t[i], W[s.w[i]]["t"], W[s.w[i]]["soft"]) for i in s.i])
        # over a jump the session's frame moves, the phone does not: (last node, first node after, seconds, how it was moving, how its heading turned)
        back = lambda x: x["r"][-min(6, len(x["r"]))]  # noqa: E731
        s.over = [(x["o"] + x["m"] - 1, y["o"], y["a"] - x["b"], (W[x["w"]]["cs"][x["r"][-1]] - W[x["w"]]["cs"][back(x)]) / max(.2, x["b"] - W[x["w"]]["t"][back(x)]), float(wrap(W[x["w"]]["head"][x["r"][-1]] - W[x["w"]]["head"][y["r"][0]])), p)
                  for p, (x, y) in enumerate(zip(s.parts[:-1], s.parts[1:])) if x["w"] == y["w"] and x["m"] and y["m"]]
        # the patches, each hung between its two nodes
        first = np.cumsum([0] + [len(x["bounds"]) + 1 for x in W]); L = []
        for i, x in enumerate(W):
            S = dict(x["S"]); S["w"] = np.full(len(S["t"]), i); S["p"] = first[i] + S.pop("part"); keep = s.on[S["p"]]; L.append({k: v[keep] for k, v in S.items()})
        S = s.S = {k: np.concatenate([x[k] for x in L]) for k in L[0]}; q = s.parts; at = np.array([[x["o"], x["m"], x["a"], x["b"]] for x in q], float)[S["p"]]
        f = np.clip((S["t"] - at[:, 2]) / np.maximum(at[:, 3] - at[:, 2], 1e-6) * (at[:, 1] - 1), 0, at[:, 1] - 1 - 1e-9); j = np.floor(f).astype(int)
        S["j"], S["f"] = (at[:, 0] + j).astype(int), f - j
        S["l"] = S["P"] - (s.cs[S["j"]] * (1 - S["f"])[:, None] + s.cs[S["j"] + 1] * S["f"][:, None])
        S["odo"] = np.concatenate([np.interp(S["t"][S["w"] == i], x["t"], x["odo"]) for i, x in enumerate(W)])
        s.odo = np.concatenate([np.interp(s.t[s.w == i], x["t"], x["odo"]) for i, x in enumerate(W)])
        s.M0 = np.concatenate([today(x, s.odo[s.w == i]) for i, x in enumerate(W)]); s.now = by(s.M0, s.cs)
        s.lifted = [heights(x, s.odo[s.w == i]) for i, x in enumerate(W)]
        s.ls0 = np.array([math.log(np.nanmedian(s.M0[s.w == i, 3])) if np.isfinite(s.M0[s.w == i, 3]).any() else 0. for i in range(len(W))]); s.ls = s.ls0.copy()

    # the parts (a mask) that stand where an earlier night laid them, or None: nothing does, and all is as it was before the word join; and the parts an earlier night laid, standing or not
    fast = was = would = would_up = None
    unsure = {}                                            # started by the vote: the parts written where the solve has them and not called laid, and why
    tall = ()                                              # the parts an earlier night laid that were let go for their height (vouched)

    def laid(s):
        """THE PARTS AN EARLIER NIGHT OF THIS TOOL SOLVED FOR -> (parts,). Asked by the part and not by the walk: one that night left out has its place in the same file, and nothing was sure of it (its windows' sd is null, as_today)"""
        out = np.zeros(len(s.parts), bool)
        for p, x in enumerate(s.parts):
            o = onref(s.W[x["w"]]); w = o.get("windows") or []; k = slice(x["o"], x["o"] + x["m"])
            if x["m"] and w and o.get("by") == "the walks together":
                i = np.abs(s.odo[k][:, None] - np.array([v["c"] for v in w])).argmin(1); out[p] = np.mean([w[j].get("sd") is not None for j in i]) > .5 and np.isfinite(s.now[k]).all()
        return out

    def vouched(s, laid):
        """WHICH OF THEM STAND: those over the one zero most of the walks are over (lay-pick.mjs oneZero), and by TONIGHT'S ties to the others that stand, where the map has them, near enough. The file's word alone is not
        taken: a part laid wrong would hold itself there for ever, and what comes after be laid on it. The worst goes first and the rest are asked again without it.
        -> (parts,), {part: (bunches, the middle one in, why it does not, the middle one's height in)}; s.tall: those let go for their height"""
        T, z, said, s.tall = s.T, {}, {}, set(); zero = [onref(x).get("zero") or 0 for x in s.W]
        for p in np.flatnonzero(laid):
            z.setdefault(zero[s.parts[p]["w"]], set()).add(s.parts[p]["w"])
        ok = laid & np.array([bool(z) and zero[x["w"]] == max(z, key=lambda k: len(z[k])) for x in s.parts]); said = {p: (0, None, "over another height than the rest", None) for p in np.flatnonzero(laid & ~ok)}
        while ok.any():
            g = ok[T["pa"]] & ok[T["pb"]] & (T["wa"] != T["wb"]) & np.isfinite(T["today"]); bad = {}
            for p in np.flatnonzero(ok):
                m = np.flatnonzero(g & ((T["pa"] == p) | (T["pb"] == p))); _, one, u = np.unique(T["bunch"][m], return_index=True, return_inverse=True); n = len(one); u = u.ravel()
                a, h = (np.array([np.median(T[k][m][u == j]) for j in range(n)]) * IN for k in ("today", "todayz")); q = np.where(T["pa"][m] == p, T["wb"][m], T["wa"][m])[one]; mid, up = (float(np.nanmedian(v)) if np.isfinite(v).any() else None for v in (a, h)); said[p] = (n, mid, "", up)
                if not n:
                    bad[p] = (0, 0, 0, "no tie to the others laid")
                    continue
                two = [q == w for w in np.unique(q) if (q == w).sum() >= PAIR[0]]; flat, high = (max([mid_ or 0., *(float(np.median(v[k])) / 2 for k in two if np.isfinite(v[k]).all())]) / bar for v, mid_, bar in ((a, mid, JOIN_IN), (h, up, JOIN_UP))); off = max(flat, high)      # (two lots of walks, each right in itself, that stand apart. Each by its own bar)
                if off > 1:                                # (few ties that agree let it stand: let go for having few, a laid walk was drawn up to 10 in along by the ones being laid, its worst fifth 3.0 -> 3.9 in, on a made-up lot, 2026-12-25)
                    bad[p] = (int(n >= BOTH[0]), off, -n, "too few ties to the others laid, and those not near" if n < BOTH[0] else "the others laid speak against its HEIGHT" if high > flat else "the others laid speak against it", high > 1)
            if not bad:
                break
            p = max(bad, key=lambda p: bad[p][:3]); ok[p] = False; said[p] = said[p][:2] + (bad[p][3], said[p][3])
            if bad[p][-1] is True:
                s.tall.add(int(p))
        return ok, said

    def hold(s, fast, was, tall=()):
        """The parts that stand, and the size of their walks: one walk has one size, and it is the one its standing part was laid with"""
        s.fast, s.was, s.tall = fast, was, tall
        for i in {s.parts[p]["w"] for p in np.flatnonzero(fast)}:
            s.ls0[i] = s.ls[i] = math.log(np.median(s.M0[fast[s.p] & (s.w == i), 3]))

    def stand(s):
        """Each moment of what stands put where the map has it, bend, height and all"""
        for p in np.flatnonzero(s.fast):
            x = s.parts[p]; k = slice(x["o"], x["o"] + x["m"]); s.C[k] = s.now[k]; s.C[k, 2] += s.lifted[x["w"]][x["o"] - np.flatnonzero(s.w == x["w"])[0]:][:x["m"]]; s.y[k] = np.unwrap(s.M0[k, 0])      # (read between two moments: no step of a whole turn)

    def freed(s):
        """The moments that are in and are solved for: not those that stand"""
        return s.on[s.p] if s.fast is None else s.on[s.p] & ~s.fast[s.p]

    T = None                                               # the photo ties, once hung
    zero = 0                                               # which zero the heights are over (anchor)

    def hang(s, Z):
        """The photo ties (photo_ties.py's file) hung on the chains, each end between its two nodes. -> how many could be"""
        ids = [x["id"] for x in s.W]; name = [str(x) for x in Z["walks"]]; n = len(Z["wa"]); ok = np.ones(n, bool); T = {k: np.asarray(Z[k], float) for k in ("turn", "sd")}
        first = np.cumsum([0] + [len(x["bounds"]) + 1 for x in s.W]); at = np.array([[x["o"], x["m"], x["a"], x["b"]] for x in s.parts], float)
        for e in "ab":
            w = np.array([ids.index(name[i]) if name[i] in ids else -1 for i in Z["w" + e]], int); t = np.asarray(Z["t" + e], float); ok &= w >= 0; p = np.zeros(n, int)
            for i, x in enumerate(s.W):
                p[w == i] = first[i] + np.searchsorted(x["bounds"], t[w == i])
            q = at[p]; ok &= (q[:, 1] >= 2) & (t > q[:, 2] - .5) & (t < q[:, 3] + .5); f = np.clip((t - q[:, 2]) / np.maximum(q[:, 3] - q[:, 2], 1e-6) * (q[:, 1] - 1), 0, np.maximum(q[:, 1] - 1 - 1e-9, 0)); j = np.floor(f).astype(int)
            j = np.where(ok, q[:, 0].astype(int) + j, 0); f = f - np.floor(f); T |= {"w" + e: w, "p" + e: p, "j" + e: j, "f" + e: f, "l" + e: np.asarray(Z["P" + e], float) - (s.cs[j] * (1 - f)[:, None] + s.cs[j + 1] * f[:, None])}
            T["s" + e] = t // 10
        ok &= np.isfinite(T["sd"]).all(1) & np.isfinite(T["turn"]) & np.isfinite(T["la"] + T["lb"]).all(1)
        s.T = {k: v[ok] for k, v in T.items()} | dict(use=np.ones(int(ok.sum()), bool), rob=np.ones(int(ok.sum())))
        E, up = [], []                                     # how far apart today's map has the two (reckoned here: a file of ties kept from another night holds that night's)
        for e in "ab":
            X, h = np.full((len(s.T["use"]), 3), np.nan), np.full(len(s.T["use"]), np.nan)
            for i, x in enumerate(s.W):
                m = s.T["w" + e] == i; od = np.interp(np.asarray(Z["t" + e], float)[ok][m], x["t"], x["odo"]); X[m] = by(today(x, od), np.asarray(Z["P" + e], float)[ok][m]); h[m] = X[m, 2] + (np.nan if s.lifted[i] is None else heights(x, od))
            E.append(X); up.append(h)
        s.T["today"] = np.linalg.norm((E[0] - E[1])[:, :2], axis=1); s.T["todayz"] = np.abs(up[0] - up[1])      # (heights: only of two walks that an earlier night gave theirs)
        # ties between the same two spells of 10 s are one sight told many times: what is held out is held out by such bunches
        s.T["bunch"] = np.unique(np.stack([s.T[k] for k in ("wa", "wb", "sa", "sb")], 1), axis=0, return_inverse=True)[1].ravel(); return int(ok.sum())

    def end(s, e):
        """One end of every tie, where the walks now stand: the point (n,3), its arm, how its walk is turned there"""
        T = s.T; j, f = T["j" + e], T["f" + e][:, None]; y = s.y[j] * (1 - f[:, 0]) + s.y[j + 1] * f[:, 0]; l = T["l" + e]; r = np.c_[spin(l[:, :2], y), l[:, 2]] * np.exp(s.ls)[T["w" + e]][:, None]
        return s.C[j] * (1 - f) + s.C[j + 1] * f + r, r, y

    def whole(s, use):
        """Each part put down WHOLE once more by the ties `use` alone (as trail_start.py's vote lays them, bent nowhere). -> the parts it could be done for; now, C, y, C0, y0 stand there"""
        from scipy.optimize import least_squares
        T = s.T; g = np.flatnonzero(use & (T["pa"] != T["pb"]) & s.on[T["pa"]] & s.on[T["pb"]]); ps = np.unique(np.r_[T["pa"][g], T["pb"][g]]); n = len(ps); ok = np.zeros(len(s.parts), bool)
        M0 = {}
        for p in np.flatnonzero(s.on):
            x = s.parts[p]; k = slice(x["o"], x["o"] + x["m"]); q, d, _ = rigid(s.cs[k, :2] * math.exp(s.ls[x["w"]]), s.C[k, :2], rounds=1); M0[p] = (q, d)
        M = dict(M0)
        if n >= 2:
            P = [(s.cs[T["j" + e][g]] * (1 - T["f" + e][g])[:, None] + s.cs[T["j" + e][g] + 1] * T["f" + e][g][:, None] + T["l" + e][g])[:, :2] * np.exp(s.ls)[T["w" + e][g]][:, None] for e in "ab"]
            a, b = (np.searchsorted(ps, T["p" + e][g]) for e in "ab"); _, u, c = np.unique(T["bunch"][g], return_inverse=True, return_counts=True); w = 1 / np.sqrt(c[u.ravel()]); x0 = np.array([[M0[p][0], *M0[p][1]] for p in ps]).ravel()
            def off(x):
                m = x.reshape(n, 3); e = spin(P[0], m[a, 0]) + m[a, 1:] - spin(P[1], m[b, 0]) - m[b, 1:]; return np.r_[(e / .15 * w[:, None]).ravel(), wrap(m[a, 0] - m[b, 0] - T["turn"][g]) / math.radians(2.) * w, (x - x0) * .05]
            r = least_squares(off, x0, loss="cauchy", max_nfev=60).x.reshape(n, 3)
            for i, p in enumerate(ps):
                M[p] = (r[i, 0], r[i, 1:]); k = np.flatnonzero((a == i) | (b == i)); sp_ = np.where(a[k] == i, T["sa"][g[k]], T["sb"][g[k]]); ok[p] = len(np.unique(T["bunch"][g[k]])) >= 3 and len(np.unique(sp_)) >= 2
        for p in np.flatnonzero(s.on):                     # (a part none of them holds goes with the nearest of its walk that one does)
            if p not in ps:
                near = [q for q in ps if s.parts[q]["w"] == s.parts[p]["w"]]
                if near:
                    q = min(near, key=lambda q: abs(q - p)); t = M[q][0] - M0[q][0]; M[p] = (M0[p][0] + t, spin(M0[p][1], t) + M[q][1] - spin(M0[q][1], t))
        s.now = s.now.copy()
        for p, (q, d) in M.items():
            x = s.parts[p]; k = slice(x["o"], x["o"] + x["m"]); h = np.median(s.C[k, 2] - s.cs[k, 2]); s.C[k, :2] = spin(s.cs[k, :2] * math.exp(s.ls[x["w"]]), q) + d; s.y[k] = q; s.now[k, :2] = s.C[k, :2]
        s.C0, s.y0 = s.C.copy(), s.y.copy(); return ok

    def apart(s):
        """How far apart each tie's two ends stand now -> (n,4): plan, height, turn"""
        (Xa, _, ya), (Xb, _, yb) = s.end("a"), s.end("b"); return np.c_[Xa - Xb, wrap(ya - yb - s.T["turn"])]

    def tied(s, p):
        """Does a part stand where the photos put it? -> the believed ties it has to other WALKS (on a map of one walk: to another time of it), the spells
        of 10 s of its own they come from"""
        if s.T is None:
            return 0, 0
        T = s.T; g = (T["rob"] > .3) & T["use"] & s.on[T["pa"]] & s.on[T["pb"]] & ((T["wa"] != T["wb"]) | (len(s.W) == 1)); a, b = g & (T["pa"] == p), g & (T["pb"] == p)
        return int(a.sum() + b.sum()), len(np.unique(np.r_[T["sa"][a], T["sb"][b]]))

    def keep(s):
        return s.C.copy(), s.y.copy(), s.ls.copy(), s.on.copy()

    def back(s, x):
        s.C, s.y, s.ls, s.on = (a.copy() for a in x)

    def lay(s, p, q, d):
        """Part p put down whole by one turn and shift"""
        k = slice(s.parts[p]["o"], s.parts[p]["o"] + s.parts[p]["m"]); X = s.cs[k] * math.exp(s.ls[s.parts[p]["w"]]); s.C[k] = np.c_[spin(X[:, :2], q), X[:, 2]] + d
        s.y[k] = q

    def start(s):
        """Each part whole on to today's stretches; one with none carried over the jump from its neighbour (the phone did not move)."""
        done = {}
        for p, x in enumerate(s.parts):
            if not s.on[p]:
                continue
            k = np.arange(x["o"], x["o"] + x["m"]); g = np.isfinite(s.now[k, 0])
            if g.sum() >= max(3, .2 * x["m"]):
                q, d, _ = rigid(s.cs[k[g], :2] * math.exp(s.ls[x["w"]]), s.now[k[g], :2], soft=.3); done[p] = (q, np.r_[d, 0.])
        s.carried = []
        for sweep in (1, -1):
            for p in range(len(s.parts))[::sweep]:
                r = p - sweep
                if s.on[p] and p not in done and 0 <= r < len(s.parts) and r in done and s.parts[r]["w"] == s.parts[p]["w"]:
                    x, W = s.parts[p], s.W[s.parts[p]["w"]]; a, b = (s.parts[r]["r"][-1], x["r"][0]) if sweep > 0 else (s.parts[r]["r"][0], x["r"][-1])
                    S = math.exp(s.ls[x["w"]])
                    q = done[r][0] + W["head"][a] - W["head"][b]; done[p] = (q, np.r_[spin(W["cs"][a, :2] * S, done[r][0]) + done[r][1][:2] - spin(W["cs"][b, :2] * S, q), 0.])
                    s.carried.append(p)
        for p in np.flatnonzero(s.on):
            if p in done:
                s.lay(p, *done[p])
            else:
                s.on[p] = False                            # nothing of its walk has a place on the map
        if s.fast is not None:
            s.stand()
        s.level(); s.C0, s.y0 = s.C.copy(), s.y.copy()

    def put(s, i):
        """Patches i where the walks now stand. -> X (n,3), the arm from the phone's place r (n,3), facing N (n,3)"""
        S = s.S; j, f = S["j"][i], S["f"][i][:, None]; y = s.y[j] * (1 - f[:, 0]) + s.y[j + 1] * f[:, 0]; l, N = S["l"][i], S["N"][i]
        r = np.c_[spin(l[:, :2], y), l[:, 2]] * np.exp(s.ls)[S["w"][i]][:, None]; return s.C[j] * (1 - f) + s.C[j + 1] * f + r, r, np.c_[spin(N[:, :2], y), N[:, 2]]

    def level(s):
        """Each part's height set by the ground it shares with the parts already set (a walk's zero is where the phone was begun): the
        middle of the squares' differences. One that shares none keeps its own walk's, over the jump."""
        i = np.flatnonzero(~s.S["up"] & s.on[s.S["p"]]); X = s.put(i)[0]; key = np.floor(X[:, 0]).astype(np.int64) * 100003 + np.floor(X[:, 1]).astype(np.int64); H = {}
        for p in np.flatnonzero(s.on):
            m = s.S["p"][i] == p; u, v = np.unique(key[m], return_inverse=True); z = X[m, 2]; o = np.lexsort((z, v)); n = np.bincount(v, minlength=len(u))
            H[p] = dict(zip(u, z[o][np.r_[0, np.cumsum(n)[:-1]] + n // 2])) if len(u) else {}
        left = set(H); a = max(left, key=lambda p: len(H[p])) if left else None; done = {a: 0.} if left else {}; left.discard(a); s.unlevel = []
        if s.fast is not None:                             # (what stands has its height, and the others are set on it)
            done = {p: 0. for p in H if s.fast[p]}; left = set(H) - set(done)
        while left:
            seen = set().union(*[H[q] for q in done]); b = max(left, key=lambda p: (len(seen & set(H[p])), -p))
            d = [H[q][u] + done[q] - H[b][u] for q in done for u in set(H[b]) & set(H[q])]
            if len(d) >= 10:
                done[b] = float(np.median(d))
            else:
                near = [q for q in done if s.parts[q]["w"] == s.parts[b]["w"]]; s.unlevel.append(b); done[b] = 0.
                if near:
                    q = min(near, key=lambda q: abs(q - b)); x, y = s.parts[min(b, q)], s.parts[max(b, q)]; W = s.W[x["w"]]
                    step = W["cs"][y["r"][0], 2] - W["cs"][x["r"][-1], 2]; done[b] = done[q] + (-step if b > q else step)
            left.discard(b)
        for p, v in done.items():
            s.C[s.p == p, 2] += v

    # ------------------------------------------------ pairs and the solve

    def match(s, gate, ask=None, of=None, lat=.45, own=True, use=True):
        """Pairs of patches that may be the same thing: facing alike (45 degrees), within `gate` along the facing and `lat` across it, the
        nearest one of each other walk (or of the same walk long before or after). ask, of: masks of the patches that look and are looked
        for (None: all of the parts that are in). -> a, b"""
        S, K = s.S, s.K; on = s.on[S["p"]] & (S["use"] if use else True); ask = on & ask if ask is not None else on; of = on & of if of is not None else on; A, B = [], []
        for up in (True, False):
            i, h = np.flatnonzero(ask & (S["up"] == up)), np.flatnonzero(of & (S["up"] == up))
            if len(i) < 5 or len(h) < 5:
                continue
            Xi, _, Ni = s.put(i); Xh, _, Nh = s.put(h); Q, H, wi, wh, got = np.c_[Xi, Ni * .35], np.c_[Xh, Nh * .35], S["w"][i], S["w"][h], []
            for w in np.unique(wh):                        # (each walk by itself: among all of them at once, a crowd of one walk's own patches hid the others')
                hw = np.flatnonzero(wh == w); T = cKDTree(H[hw])
                for me in (False, True) if own else (False,):
                    r = np.flatnonzero((wi == w) == me); k = min(24 if me else 6, len(hw))
                    for r in np.array_split(r, len(r) // 20000 + 1) if len(r) else ():
                        d, jj = T.query(Q[r], k=k, distance_upper_bound=math.hypot(gate, lat)); a, b = np.repeat(r, k), jj.ravel(); m = np.isfinite(d.ravel()); a, b = a[m], hw[b[m]]; g, e = i[a], h[b]
                        m = (Ni[a] * Nh[b]).sum(1) > .7
                        if me:
                            m &= np.abs(S["t"][g] - S["t"][e]) > K["apart"]
                        a, b, g, e = a[m], b[m], g[m], e[m]; n = Ni[a] + Nh[b]; n /= np.linalg.norm(n, axis=1)[:, None]; D = Xi[a] - Xh[b]; pd = np.abs((n * D).sum(1)); la = np.sqrt(np.maximum((D * D).sum(1) - pd ** 2, 0))
                        m = (pd < gate) & (la < lat); g, e, c = g[m], e[m], (la + pd)[m]; o = np.lexsort((c, g)); g, e = g[o], e[o]; m = np.r_[True, np.diff(g) != 0][:len(g)]; g, e = g[m], e[m]
                        got.append(np.minimum(g, e) * len(S["t"]) + np.maximum(g, e))
            q = np.unique(np.concatenate(got)) if got else np.zeros(0, np.int64); A.append(q // len(S["t"])); B.append(q % len(S["t"]))
        return (np.concatenate(A), np.concatenate(B)) if A else (np.zeros(0, int), np.zeros(0, int))

    def misses(s, a, b):
        """How far apart the pairs stand along the facing they share, and that facing. -> e, n, the two arms"""
        X, r, N = s.put(np.r_[a, b]); m = len(a); n = N[:m] + N[m:]; n /= np.maximum(np.linalg.norm(n, axis=1), 1e-9)[:, None]
        return (n * (X[:m] - X[m:])).sum(1), n, r[:m], r[m:]

    def says(s, a, b, e, soft):
        """Each pair's weight, and the share of it the others leave it."""
        S, K = s.S, s.K; sd2 = 2 * (K["seen"] / IN) ** 2 + (K["depth"] / 100) ** 2 * (S["z"][a] ** 2 + S["z"][b] ** 2); rob = 1 / (1 + e * e / (soft ** 2 + 4 * sd2)) ** 2
        k = (np.minimum(S["j"][a], S["j"][b]) // 2).astype(np.int64) * 1000003 + np.maximum(S["j"][a], S["j"][b]) // 2
        _, inv, cnt = np.unique(k * 2 + S["up"][a], return_inverse=True, return_counts=True); vote = np.minimum(1, K["votes"] / cnt)[inv.ravel()]
        # A SPELL HAS SO MANY VOTES IN ALL, however many other spells saw the same place, and fewer where photos tie it: shapes' votes grow as the square of the
        # passes, the photos' do not, and where ten walks crowd one corner the chance matches of branches outvoted ties that were right (two walks carried 14 in off)
        if K["crowd"] and len(a):
            u = S["up"][a].astype(int); i, j = S["j"][a] // 2, S["j"][b] // 2; n = np.bincount(2 * i + u, vote, s.n + 4) + np.bincount(2 * j + u, vote, s.n + 4); most = np.full(s.n + 4, K["crowd"] * K["votes"])
            if s.T is not None and s.T["use"].any():
                T = s.T; g = (T["use"] & s.on[T["pa"]] & s.on[T["pb"]] & (T["rob"] > .3)) / K["same"]; most = most / (1 + np.bincount(T["ja"] // 2, g, s.n + 4) + np.bincount(T["jb"] // 2, g, s.n + 4))
            vote = vote * np.minimum(1, np.minimum(most[i] / np.maximum(n[2 * i + u], 1e-9), most[j] / np.maximum(n[2 * j + u], 1e-9)))
        return rob * vote / sd2, rob

    def across(s):
        """What each jump says: the phone was in one place, looking one way. -> the nodes before and after, by how much they part (n, 4), the weights"""
        i, j, T, turned = (np.array([o[k] for o in s.over], float) for k in (0, 1, 2, 4)); i, j = i.astype(int), j.astype(int); v = np.array([o[3] for o in s.over])
        d = np.c_[spin(v[:, :2] * np.minimum(T, 1)[:, None], s.y[i]), 0 * T]
        return i, j, np.c_[s.C[j] - s.C[i] - d, wrap(s.y[j] - s.y[i] - turned)], 1 / np.stack([s.K["over"] / IN + .5 * T] * 3 + [np.radians(3 + 5 * T)], 1) ** 2

    def step(s, a, b, soft, stiff=1., free=None, keep=False):
        """One step of the solve: the pairs' say and the path's. free (n,): the nodes that may move (None: all of the parts that are in)."""
        K, S, M, nW = s.K, s.S, 4 * s.n, len(s.W); free = s.on[s.p] if free is None else free
        free = free if s.fast is None else free & ~s.fast[s.p]; walks = np.array([free[s.w == i].any() and not (s.fast is not None and s.fast[s.p[s.w == i]].any()) for i in range(nW)])      # (another size would move what stands)
        held = [x for x in s.parts if K["bend"] and x["m"] >= 6 and free[x["o"]:x["o"] + x["m"]].any()]; wide = M + nW + 4 * len(held)       # (the last unknowns: where each part laid whole lies)
        can = np.r_[np.repeat(free, 4), walks, np.ones(4 * len(held))].astype(float); J, ww, res = [], [], []

        def rows(m, r, c, v):
            c = np.concatenate(c); return sp.csr_matrix((np.concatenate(v) * can[c], (np.concatenate(r), c)), (m, wide))
        if len(a):                                         # the pairs, each of the two sides by itself
            e, n, ra, rb = s.misses(a, b); w, s.rob = s.says(a, b, e, soft); m = np.arange(len(a)); res.append(e); ww.append(w)
            for sg, i, r in ((1., a, ra), (-1., b, rb)):
                j, f, jy = S["j"][i], S["f"][i], n[:, 1] * r[:, 0] - n[:, 0] * r[:, 1]; c, v = [M + S["w"][i]], [sg * (n * r).sum(1)]
                for q, g in ((j, sg * (1 - f)), (j + 1, sg * f)):
                    c += [4 * q + x for x in range(4)]; v += [g * n[:, 0], g * n[:, 1], g * n[:, 2], g * jy]
                J.append(rows(len(a), [m] * 9, c, v))
        # the phone's own steps
        i = s.i; j = i + 1; d = s.cs[j] - s.cs[i]; u = np.c_[spin(d[:, :2], (s.y[i] + s.y[j]) / 2), d[:, 2]] * np.exp(s.ls)[s.w[i]][:, None]
        r = np.c_[s.C[j] - s.C[i] - u, s.y[j] - s.y[i]]; dt = np.maximum(s.t[j] - s.t[i], .1)[:, None]
        v = dt * np.array([K["wander"] / IN, K["wander"] / IN, K["rise"] / IN, math.radians(K["turn"])]) ** 2 / stiff ** 2 + s.loose[:, None] * [1, 1, 1, .04]; w = 1 / v
        if K["give"] and stiff <= 1:
            w = w / (1 + (r * r * w).sum(1) / K["give"] ** 2)[:, None] ** 2
        m = np.arange(len(i)); one = np.ones(len(i)); R, C, V = [], [], []; base = 0
        for x in range(4):
            c, v = [4 * j + x, 4 * i + x], [one, -one]
            if x < 2:
                c += [4 * i + 3, 4 * j + 3]; v += [.5 * u[:, 1] if x == 0 else -.5 * u[:, 0]] * 2
            if x < 3:
                c.append(M + s.w[i]); v.append(-u[:, x])
            R += [base + m] * len(c); C += c; V += v; res.append(r[:, x]); ww.append(w[:, x]); base += len(i)
        if K["over"] and s.over:
            i, j, r, w = s.across(); one = np.ones(len(i)); w = w / (1 + (r * r * w).sum(1) / 16)[:, None] ** 2 if stiff <= 1 else w
            for x in range(4):
                R += [base + np.arange(len(i))] * 2; C += [4 * j + x, 4 * i + x]; V += [one, -one]; res.append(r[:, x]); ww.append(w[:, x]); base += len(i)
        # each moment near where its part laid down whole would have it. THE WHOLE IS AN UNKNOWN OF ITS OWN, solved for with the rest: read off where the
        # part stood before the step (as at first), it held every part back where it was, and the rounds were over before it had come
        v = np.array([K["bend"] / IN, K["bend"] / IN, .6 * K["bend"] / IN, math.radians(K["turned"])]) ** 2 if K["bend"] else None
        for h, x in enumerate(held):
            k = np.arange(x["o"], x["o"] + x["m"]); m = np.arange(len(k)); X = s.cs[k] * math.exp(s.ls[x["w"]]); X = X - X.mean(0); q, d, _ = rigid(X[:, :2], s.C[k, :2], rounds=1); u = np.c_[spin(X[:, :2], q), X[:, 2]]
            D = np.c_[s.C[k] - u - np.r_[d, (s.C[k, 2] - X[:, 2]).mean()], wrap(s.y[k] - q)]; w = np.full(len(k), min(1., (x["b"] - x["a"]) / max(1, x["m"] - 1) / K["slow"])); one = np.ones(len(k)); z = M + nW + 4 * h
            for x_ in range(4):
                c, g = [4 * k + x_, np.full(len(k), z + (x_ + 1) % 4)], [one, -one]                  # (its turn first, then its shift and its height)
                if x_ < 2:
                    c.append(np.full(len(k), z)); g.append(u[:, 1] if x_ == 0 else -u[:, 0])
                if x_ < 3:
                    c.append(np.full(len(k), M + x["w"])); g.append(-u[:, x_])
                R += [base + m] * len(c); C += c; V += g; res.append(D[:, x_]); ww.append(w / v[x_]); base += len(k)
        # what the photos say lies between two walks, the whole tie believed or not at once
        if s.T is not None and len(s.T["use"]):
            T = s.T; (Xa, ra, ya), (Xb, rb, yb) = s.end("a"), s.end("b"); D = np.c_[Xa - Xb, wrap(ya - yb - T["turn"])]; g = T["use"] & s.on[T["pa"]] & s.on[T["pb"]]; m = np.arange(len(g))
            v = np.c_[T["sd"][:, 0], T["sd"][:, 0], T["sd"][:, 1], T["sd"][:, 2]] ** 2 + soft ** 2 * np.array([1, 1, .25, .03]); T["rob"] = 1 / (1 + (D * D / v).sum(1) / 9) ** 2
            k = np.minimum(T["ja"], T["jb"]) // 2 * 1000003 + np.maximum(T["ja"], T["jb"]) // 2; _, inv, cnt = np.unique(np.where(g, k, -1), return_inverse=True, return_counts=True); w = g * T["rob"] * np.minimum(1, K["same"] / cnt[inv.ravel()])
            for x in range(4):
                for sg, e, q in ((1., "a", ra), (-1., "b", rb)):
                    j, f = T["j" + e], T["f" + e]
                    for z, h in ((j, 1 - f), (j + 1, f)):
                        R.append(base + m); C.append(4 * z + x); V.append(sg * h)
                        if x < 2:
                            R.append(base + m); C.append(4 * z + 3); V.append(sg * h * (-q[:, 1] if x == 0 else q[:, 0]))
                    if x < 3:
                        R.append(base + m); C.append(M + T["w" + e]); V.append(sg * q[:, x])
                res.append(D[:, x]); ww.append(w / v[:, x]); base += len(g)
        # each part as a whole loosely where it started, and the sizes: near today's, their middle where it is
        cnt = np.bincount(s.p, minlength=len(s.parts))[s.p]; g = 1 / (np.array([K["pull"] / IN, K["pull"] / IN, 12 / IN, math.radians(3)]) ** 2)
        at = np.c_[s.C - s.C0, wrap(s.y - s.y0)]
        for x in range(4):
            R.append(base + np.arange(s.n)); C.append(4 * np.arange(s.n) + x); V.append(np.ones(s.n)); res.append(at[:, x]); ww.append(g[x] / cnt); base += s.n
        if K["today"]:                                     # and every moment, across the ground, loosely where today's map has it (one far off from the rest is outvoted)
            k = np.flatnonzero(np.isfinite(s.now[:, :2]).all(1) & s.on[s.p]); e = (s.C - s.now)[k, :2]; o = s.odo[k] + 1e7 * s.p[k]      # (the parts one after another, the odometer within each)
            u = np.argsort(o, kind="stable"); h = K["stretch"] / 2; cnt = np.zeros(len(k)); cnt[u] = np.searchsorted(o[u], o[u] + h, "right") - np.searchsorted(o[u], o[u] - h, "left")
            v = (K["today"] / IN) ** 2; w = 1 / (1 + (e * e).sum(1) / v / 9) ** 2 / np.maximum(cnt, 1) / v
            for x in range(2):
                R.append(base + np.arange(len(k))); C.append(4 * k + x); V.append(np.ones(len(k))); res.append(e[:, x]); ww.append(w); base += len(k)
        z = np.flatnonzero(walks); R.append(base + np.arange(len(z))); C.append(M + z); V.append(np.ones(len(z))); res.append((s.ls - s.ls0)[z])
        ww.append(np.full(len(z), 1 / (K["size"] / 100) ** 2)); base += len(z)
        if free[s.on[s.p]].all():
            R.append(np.full(len(z), base)); C.append(M + z); V.append(np.ones(len(z))); res.append([(s.ls - s.ls0)[z].sum()]); ww.append([1e8]); base += 1
        J.append(rows(base, R, C, V)); m = len(a); wp = np.concatenate(ww[1 if m else 0:]); A = Sums(s, J, [ww[0], ww[0], wp] if m else [wp], can); res = np.concatenate(res)
        ww = np.concatenate(ww); s.res = res
        x = A.solve(-(A.J.T @ (ww * res))[:, None])[:, 0]; D = x[:M].reshape(-1, 4); s.C += D[:, :3]; s.y += D[:, 3]; s.ls += x[M:M + nW]
        if keep:
            s.last = (A, ww)

    def by_photos(s, use=None, free=None):
        """The walks brought together by the photos alone. use: which ties (None: all)"""
        if s.T is None:
            return
        s.T["use"] = np.ones(len(s.T["use"]), bool) if use is None else use.copy()
        if s.T["use"].any():
            no = np.zeros(len(s.S["t"]), bool); s.run(TIED, free=free, ask=no, of=no)
            if free is None:
                s.level()

    def run(s, rounds=ROUNDS, free=None, ask=None, of=None, log=None, keep=False):
        """The rounds one after another, and the last of them again until the walks hardly move among themselves (one begun far off takes longer).
        NOT until they do not move at all: with much that is wrong among the ties, thirty rounds more carried the answer an inch away."""
        k, todo, gone = 0, list(rounds), 0
        while todo:
            gate, soft, stiff = todo.pop(0); t0 = time.time(); a, b = s.match(gate, ask, of)
            if s.fast is not None:                         # (two sights that both stand have nothing to say to the solve, and are not to use up a spell's votes)
                q = ~(s.fast[s.S["p"][a]] & s.fast[s.S["p"][b]]); a, b = a[q], b[q]
            t1 = time.time(); old = s.C.copy(); s.step(a, b, soft, stiff, free, keep); k += 1
            m = s.freed() if free is None else free
            e = rigid(old[m, :2], s.C[m, :2], rounds=1)[2] if free is None and s.fast is None and m.sum() > 2 else np.linalg.norm(old[m, :2] - s.C[m, :2], axis=1)
            e = float(np.sqrt((e ** 2).mean())) if len(e) else 0.
            if log:
                log(f"  round {k}: {len(a):,} pairs, {(s.rob > .3).mean() if len(a) else 0:.2f} of them believed; the walks moved {e * IN:.2f} in among themselves (rms); {t1 - t0:.1f} s to pair, {time.time() - t1:.1f} to solve.")
            if not todo and e * IN > SETTLED_IN and gone < 15:
                todo.append((gate, soft, stiff)); gone += 1
        s.a, s.b = a, b

    # ------------------------------------------------ is a part in its place

    def look(s, p, reach, deg, onto=None, step=.3):
        """THE WHOLE PART LAID ON WHAT THE OTHER WALKS SAW, every place within reach and every turn within deg (radians). -> dict(best, here: the
        share of its upright patches that land at the best place and where it stands; lead: how much worse the next best place is; q, d: the
        way there), or None when there is too little to look at. onto: the parts it is laid on."""
        S = s.S; w = s.parts[p]["w"]; many = len({x["w"] for k, x in enumerate(s.parts) if s.on[k]}) > 1; pw = np.array([x["w"] for x in s.parts])
        on = s.on if onto is None else onto; ok = on & ((pw != w) if many else (np.arange(len(pw)) != p))
        i, h = np.flatnonzero(S["up"] & (S["p"] == p)), np.flatnonzero(S["up"] & ok[S["p"]])
        if len(i) < TIES_LEAST or len(h) < TIES_LEAST:
            return None
        X, _, N = s.put(i); Y, _, G = s.put(h); c = np.median(X[:, :2], 0); A = X[:, :2] - c; fa, fb = np.arctan2(N[:, 1], N[:, 0]), np.arctan2(G[:, 1], G[:, 0])
        _, u = np.unique(np.c_[np.floor(A / .3), np.floor(fa / .5)], axis=0, return_index=True); A, fa = A[u], fa[u]
        if len(A) > 700:
            k = np.random.default_rng(p).permutation(len(A))[:700]; A, fa = A[k], fa[k]
        cell, nb = .15, 12; lo = Y[:, :2].min(0) - c - 1; B = np.floor((Y[:, :2] - c - lo) / cell).astype(int); n = B.max(0) + 8; Z = np.zeros((nb, n[0], n[1]), np.float32)
        np.add.at(Z, (np.floor((fb + np.pi) / (2 * np.pi) * nb).astype(int) % nb, B[:, 0], B[:, 1]), 1)
        Z = Z + np.roll(Z, 1, 0) + np.roll(Z, -1, 0); Z = np.minimum(1, gaussian_filter(np.minimum(Z, 2), (0, 1., 1.), truncate=3.) * 8)      # one patch near enough is a whole landing
        m = int(round(reach / step)); sh = np.arange(-m, m + 1) * step; dq = np.radians(1.); dq = np.arange(-int(deg / dq), int(deg / dq) + 1) * dq
        R = np.zeros((len(dq), len(sh), len(sh)), np.float32)
        for k, q in enumerate(dq):
            Q = spin(A, q) - lo; f = np.floor((fa + q + np.pi) / (2 * np.pi) * nb).astype(int) % nb; I, J = (np.floor((Q[:, a, None] + sh) / cell).astype(int) for a in (0, 1))
            oi, oj = (I >= 0) & (I < n[0]), (J >= 0) & (J < n[1]); I, J = np.where(oi, I, 0), np.where(oj, J, 0)
            R[k] = (Z[f[:, None, None], I[:, :, None], J[:, None, :]] * (oi[:, :, None] & oj[:, None, :])).sum(0) / len(A)
        k = np.unravel_index(np.argmax(R), R.shape); far = R.copy(); far[max(0, k[0] - 2):k[0] + 3, max(0, k[1] - 2):k[1] + 3, max(0, k[2] - 2):k[2] + 3] = 0
        q = float(dq[k[0]]); d = np.array([sh[k[1]], sh[k[2]]])
        return dict(best=float(R[k]), here=float(R[len(dq) // 2, m, m]), lead=float(1 - far.max() / max(R[k], 1e-6)), q=q, d=d, c=c, n=len(A))

    def shift(s, p, L):
        """Part p moved as a look said"""
        k = s.p == p; s.C[k, :2] = spin(s.C[k, :2] - L["c"], L["q"]) + L["c"] + L["d"]; s.y[k] += L["q"]

    def landed(s):
        """Of a part's upright patches that stand where another walk saw something upright (within 3 ft, facing the same way), the share that stands ON
        it, within 5 in along the facing; and of its ties how many there are and how many hold within 2 in. -> {part: (share, asked, ties, good)}"""
        S = s.S; on = s.on[S["p"]] & S["up"]; i = np.flatnonzero(on); many = len(np.unique(S["w"][i])) > 1; out = {p: (0., 0, 0, 0.) for p in np.flatnonzero(s.on)}
        if len(i) < 10:
            return out
        X, _, N = s.put(i); ask, hit = np.zeros(len(s.parts)), np.zeros(len(s.parts)); T = cKDTree(np.c_[X, N * .35])
        d, j = T.query(np.c_[X, N * .35], k=min(len(i), 24 + 8 * len(s.W)), distance_upper_bound=1.); a = np.repeat(np.arange(len(i)), d.shape[1]); m = np.isfinite(d.ravel())
        a, b = a[m], j.ravel()[m]
        w, t = S["w"][i], S["t"][i]; m = ((w[a] != w[b]) if many else (np.abs(t[a] - t[b]) > s.K["apart"])) & ((N[a] * N[b]).sum(1) > .5); a, b = a[m], b[m]; n = N[a] + N[b]
        n /= np.linalg.norm(n, axis=1)[:, None]; D = X[a] - X[b]; e = np.abs((n * D).sum(1)); la = np.sqrt(np.maximum((D * D).sum(1) - e * e, 0))
        k = a.astype(np.int64) * len(s.W) + w[b]; u, v = np.unique(k, return_inverse=True); ok = np.zeros(len(u), bool)
        np.logical_or.at(ok, v.ravel(), (e < LANDED_IN / IN) & (la < .45)); q = S["p"][i][u // len(s.W)]
        ask, hit = np.bincount(q, minlength=len(s.parts)), np.bincount(q, ok, len(s.parts))
        c, g = s.match(.6, S["up"], own=not many); e = np.abs(s.misses(c, g)[0]) if len(c) else np.zeros(0); pc, pg = S["p"][c], S["p"][g]
        n = np.bincount(pc, minlength=len(ask)) + np.bincount(pg, minlength=len(ask)); f = np.bincount(pc, e < 2 / IN, len(ask)) + np.bincount(pg, e < 2 / IN, len(ask))
        return {p: (float(hit[p] / max(1, ask[p])), int(ask[p]), int(n[p]), float(f[p] / max(1, n[p]))) for p in out}

    def verdict(s, log=None):
        """Which parts are in their place. -> {part: dict(ok, why, landed, asked, ties, good, lead)}"""
        A = s.landed(); out = {}; alone = len({s.parts[p]["w"] for p in A}) == 1
        mid, midg = (np.median([v[k] for v in A.values() if v[2] >= TIES_LEAST] or [0.]) for k in (0, 3))
        for p, (share, asked, n, good) in A.items():
            L = s.look(p, 2.4, math.radians(8)); lead = L["lead"] if L else 0.; off = float(np.hypot(*L["d"])) if L else 0.; why = ""
            if alone:                                      # the map's only walk is laid on itself: there is nothing else to look at
                why = "" if n >= TIES_LEAST else "thin"
            elif n < TIES_LEAST or (L is None and (share < .88 * mid or good < .8 * midg)):
                why = "thin"
            elif L is None:
                why = ""                                   # few patches of its own, but it lands as well as any part does
            elif off > .5 and L["best"] > 1.15 * L["here"]:
                why = f"it lands better {off * FT:.0f} ft away"
            elif lead < LEAD_LEAST and (lead < .1 or share < max(.5, .88 * mid) or good < .8 * midg):
                why = "it lands as well elsewhere"
            elif share < LANDED_SHARE * mid and (lead < .3 or share < .55 * mid):
                why = "it lands far worse than the other walks' parts do"
            nt, sp = s.tied(p)
            if why and nt >= 3 and sp >= 2:                # the photos hold it: what its shapes say is no judge of that
                why = ""
            if s.fast is not None and s.fast[p]:           # what stands was asked by its ties (vouched), and tells for the part beside it
                why = ""
            out[p] = dict(photos=nt, ok=not why, why=why, landed=share, asked=asked, ties=n, good=good, lead=lead, best=L["best"] if L else 0., look=L)
        # a part too short to tell is told by the one beside it, over the jump: the phone was in one place, and they agree where
        if s.K["over"] and s.over:
            _, _, r, w = s.across(); near = [o[5] for o, x in zip(s.over, (r * r * w).sum(1)) if x < 9]
            for _ in near:
                for p in near:
                    for a, b in ((p, p + 1), (p + 1, p)):
                        if out.get(a, {}).get("ok") and b in out and out[b]["why"] in ("thin", "it lands as well elsewhere") and (out[b]["ties"] >= 12 or s.parts[b]["b"] - s.parts[b]["a"] <= 60):
                            out[b].update(ok=True, why="", joined=True)
        return out

    def anchor(s):
        """THE WHOLE ON THE MAP: one turn, one shift and one height for all, the ones that keep the walks on the whole where they are today (their heights
        too, those an earlier night of this tool has set)."""
        if s.fast is not None:                             # (what stands is on the map, over its own zero, and the rest was laid on it)
            s.zero = onref(s.W[s.parts[int(np.flatnonzero(s.fast)[0])]["w"]]).get("zero") or 0; return 0., np.zeros(2)
        g = s.on[s.p] & np.isfinite(s.now[:, 0]); w = np.zeros(s.n)
        for i in range(len(s.W)):
            m = g & (s.w == i); w[m] = 1 / max(1, m.sum())
        q, d, _ = rigid(s.C[g, :2], s.now[g, :2], w[g], soft=.2); on = s.on[s.p]; s.C[on, :2] = spin(s.C[on, :2], q) + d; s.y[on] += q
        old = [np.median((s.C[s.w == i, 2] - s.cs[s.w == i, 2] * s.M0[s.w == i, 3] - s.lifted[i])[on[s.w == i]]) for i in range(len(s.W)) if s.lifted[i] is not None and (on & (s.w == i)).any()]
        up = old if old and np.isfinite(old).all() else [np.median((s.C[:, 2] - s.cs[:, 2] * np.exp(s.ls)[s.w])[on & (s.w == i)]) for i in range(len(s.W)) if (on & (s.w == i)).any()]
        s.C[on, 2] -= np.mean(up) if up else 0.
        # which zero these heights are over, said in every file: a walk left out keeps an earlier night's placing, and may keep an earlier zero with it
        z = {onref(s.W[i]).get("zero") for i in range(len(s.W)) if s.lifted[i] is not None and (on & (s.w == i)).any()}; s.zero = z.pop() if len(z) == 1 and None not in z else int(time.time() * 1000)
        return q, d

    # ------------------------------------------------ what it is judged by

    def as_mapped(s, X0):
        """Every patch where TODAY'S MAP has it, each by its own stretch (heights evened as at the start X0): what put() gives from here on."""
        S, X, N = s.S, np.full((len(s.S["t"]), 3), np.nan), s.S["N"].copy()
        for i, W in enumerate(s.W):
            k = np.flatnonzero(S["w"] == i); M = today(W, S["odo"][k]); X[k] = by(M, S["P"][k]); N[k, :2] = spin(S["N"][k, :2], np.nan_to_num(M[:, 0]))
        o = [x["o"] for x in s.parts]; X[:, 2] += np.array([X0[0][a, 2] - s.cs[a, 2] * math.exp(s.ls0[x["w"]]) if x["m"] else np.nan for a, x in zip(o, s.parts)])[S["p"]]
        old = [i for i in range(len(s.W)) if s.lifted[i] is not None and (s.w == i).any()]     # (an earlier night's own heights, all of them over the zero these are over)
        if old:
            z = np.median(np.concatenate([X0[0][s.w == i, 2] - s.cs[s.w == i, 2] * s.M0[s.w == i, 3] - s.lifted[i] for i in old]))
            for i in old:
                k = np.flatnonzero(S["w"] == i); X[k, 2] = S["P"][k, 2] * today(s.W[i], S["odo"][k])[:, 3] + heights(s.W[i], S["odo"][k]) + z
        bad = ~np.isfinite(X).all(1); X[bad] = 1e6 + 1e3 * np.arange(bad.sum())[:, None]; return X, N

    def tiles(s, size=TILE_M):
        X = s.put(np.arange(len(s.S["t"])))[0]; k = np.floor(X[:, :2] / size).astype(np.int64); return k[:, 0], k[:, 1]

    def passes(s, X, N):
        """THE GROUND, PASS AGAINST PASS: on squares of 20 in, each pass's height (one walk within a minute) less the middle of the other
        passes'. -> misses (m), squares that two passes or more saw"""
        S = s.S; i = np.flatnonzero(~S["up"] & s.on[S["p"]] & (np.abs(X[:, 0]) < 1e5)); X, N, t, w = X[i], N[i], S["t"][i], S["w"][i]; c = np.floor(X[:, :2] / .5)
        if not len(i): return np.zeros(0), 0               # (no part with ground in it is on: nothing to ask)
        z = X[:, 2] - ((N[:, :2] * ((c + .5) * .5 - X[:, :2])).sum(1)) / N[:, 2]
        k = (c[:, 0].astype(np.int64) * 1000003 + c[:, 1].astype(np.int64)); o = np.lexsort((t, w, k)); k, t, w, z = k[o], t[o], w[o], z[o]
        new = np.r_[True, (np.diff(k) != 0) | (np.diff(w) != 0) | (np.diff(t) > 60)]; g = np.cumsum(new) - 1; o = np.lexsort((z, g)); n = np.bincount(g)
        st = np.r_[0, np.cumsum(n)[:-1]]
        h, kk = z[o][st + n // 2], k[new]; out = []; e = np.r_[0, np.flatnonzero(np.diff(kk)) + 1, len(kk)]; m = 0
        for a, b in zip(e[:-1], e[1:]):
            if b - a >= 2:
                v = h[a:b]; m += 1; out += [v[r] - np.median(np.delete(v, r)) for r in range(b - a)] if b - a > 2 else [v[1] - v[0]]
        return np.array(out), m

    def sure(s, turns=40, seed=3):
        """HOW SURE EACH NODE IS across the ground, by the sums' own word: the last solve drawn again with errors of the size it was given, one
        common turn and shift taken out of each. -> (n,) m an axis"""
        A, ww = s.last; r = np.random.default_rng(seed); x = A.solve(A.Jt @ (np.sqrt(ww)[:, None] * r.normal(size=(len(ww), turns))), 1e-3); on = np.flatnonzero(s.freed())
        if s.fast is not None:                             # (nothing common to take out: what stands says where all of it is)
            out = np.full(s.n, np.nan); out[on] = np.sqrt((x[4 * on] ** 2 + x[4 * on + 1] ** 2).mean(1) / 2); return out
        P = s.C[on, :2] - s.C[on, :2].mean(0); q2 = (P * P).sum()
        dx, dy = x[4 * on], x[4 * on + 1]; dx, dy = dx - dx.mean(0), dy - dy.mean(0); a = (P[:, 0] @ dy - P[:, 1] @ dx) / q2; dx, dy = dx + P[:, 1:2] * a, dy - P[:, :1] * a
        out = np.full(s.n, np.nan); out[on] = np.sqrt((dx ** 2 + dy ** 2).mean(1) / 2); return out


# ---------------------------------------------------------------- the trials, each in a process of its own

NOW = {}                        # what the processes start from (fork): yard, start, end


def trial(job):
    kind, n = job; s, start, end, tx, tz = (NOW[k] for k in ("yard", "start", "end", "tx", "tz")); S = s.S; s.C0, s.y0 = start[0].copy(), start[1].copy(); s.now = NOW["now"]; vote = NOW["vote"]      # (held loosely to where every tie had put it, a part gave back what was hidden)
    if kind == "held":                                     # a fifth of the lot, by place, seen by nobody; then what does it say?
        h = (tx + 2 * tz) % s.K["folds"] == n; s.back(start); s.on = end[3].copy(); th = (NOW["ux"] + 2 * NOW["uz"]) % s.K["folds"] == n if s.T else None; ok = s.whole(~th) if vote else None; fair = s.keep() if vote else start; s.by_photos(~th if s.T else None); s.run(QUICK, ask=~h, of=~h); out = {}
        if s.T:
            g = np.flatnonzero(th & s.on[s.T["pa"]] & s.on[s.T["pb"]]); out["photos"] = [np.linalg.norm(s.apart()[g, :2], axis=1), None, s.T["today"][g], np.abs(s.apart()[g, 2]), g]
        for name, x in (("after", None), ("whole", start), ("maps", NOW["maps"])):
            if name == "whole":
                s.back(fair); s.on = end[3].copy()
                if s.T:
                    out["photos"][1] = np.linalg.norm(s.apart()[g, :2], axis=1)
                    if vote:                               # (what each is set against: the parts laid whole without these ties; nan where too few are left to lay one by)
                        out["photos"][2] = np.where(ok[s.T["pa"][g]] & ok[s.T["pb"][g]], out["photos"][1], np.nan); out["photos"][0] = np.where(np.isfinite(out["photos"][2]), out["photos"][0], np.nan)
            put = s.put
            if name == "maps" and not vote:
                X, N = x; s.put = lambda i: (X[i], None, N[i])
            a, b = s.match(.6, h, h); e = np.zeros(0)
            if len(a):
                Xa, _, Na = s.put(a); Xb, _, Nb = s.put(b); m = Na + Nb; m /= np.maximum(np.linalg.norm(m, axis=1), 1e-9)[:, None]; e = np.abs((m * (Xa - Xb)).sum(1))
            s.put = put; two = (S["w"][a] != S["w"][b]) | (len(s.W) == 1); out[name] = (e, S["up"][a], np.where(two, S["p"][a], -1), np.where(two, S["p"][b], -1))
        return job, out
    if kind == "half":                                     # the lot in two halves, checkered, each solved alone
        h = (tx + tz) % 2 == n; s.back(start); s.on = end[3].copy(); s.whole((NOW["ux"] + NOW["uz"]) % 2 == n) if vote else None; s.by_photos((NOW["ux"] + NOW["uz"]) % 2 == n if s.T else None); s.run(QUICK, ask=h, of=h); return job, (s.C.copy(), s.y.copy())
    s.back(end); mine = s.w == n; pw = np.array([x["w"] for x in s.parts]); was = s.on.copy(); s.on = was & (pw != n); rest = s.on[s.p]
    s.run(AGAIN)                                           # a walk left out: the others by themselves
    q, d, e = rigid(s.C[rest, :2], end[0][rest, :2], rounds=1); up = np.median(s.C[rest, 2] - end[0][rest, 2]); s.C[mine], s.y[mine] = start[0][mine], start[1][mine]; s.ls[n] = start[2][n]; s.on = was; me = S["w"] == n
    s.by_photos(free=mine & s.on[s.p]); s.run(QUICK, free=mine & s.on[s.p], ask=me); m = mine & s.on[s.p]
    return job, (e, np.linalg.norm(spin(s.C[m, :2], q) + d - end[0][m, :2], axis=1), s.C[m, 2] - end[0][m, 2] - up)


def read_one(a):
    """One walk's folder that is broken leaves that walk out, not the map"""
    try:
        return read_walk(*a)
    except Exception as e:
        return f"walk {os.path.basename(os.path.normpath(a[0])).replace('raw-', '')}: could not be read ({type(e).__name__}): left out"


def shared_out(f, jobs, n):
    """f of every job, n at a time, each in a process that starts from what this one holds -> the answers in the jobs' order"""
    if n <= 1 or len(jobs) < 2:
        return [f(j) for j in jobs]
    import multiprocessing as mp
    with mp.get_context("fork").Pool(min(n, len(jobs))) as pool:
        return pool.map(f, jobs, chunksize=1)


def cuts(v, q=(50, 80, 95), d=2):
    """The same as pct, as numbers for graph.json"""
    v = np.abs(np.asarray(v, float)); v = v[np.isfinite(v)]; return [round(float(x) * IN, d) for x in np.percentile(v, q)] if len(v) else None


def named(s, p):
    """A part as the log names it"""
    x = s.parts[p]; many = sum(y["w"] == x["w"] and y["m"] > 0 for y in s.parts) > 1; return s.W[x["w"]]["id"] + (f" part {x['k'] + 1}" if many else "")


def look_first(s, say):
    """THE LOOK AT EACH WHOLE PART, the longest first, before any pair is made: wide, then close."""
    order = sorted(np.flatnonzero(s.on), key=lambda p: -s.parts[p]["m"]); moved = []
    for reach, deg, step in ((s.K["reach"] / FT, 8, .3), (.9, 3, .15)):
        for p in order:
            L = s.look(p, reach, math.radians(deg), step=step)
            if L and L["best"] > 1.15 * L["here"] and L["lead"] > .08:
                s.shift(p, L)
                if step == .3:
                    moved.append(f"{named(s, p)} {np.hypot(*L['d']) * IN:.0f} in and {math.degrees(abs(L['q'])):.0f} deg")
    if moved:
        s.level(); say("THE LOOK AT EACH WHOLE PART moved " + "; ".join(moved) + ".")
    s.C0, s.y0 = s.C.copy(), s.y.copy()


def once_more(s, p, V, first, fit):
    """A part that was not in its place, looked for again on the others: from where it had come to, and widely from its start. -> found somewhere?"""
    k = s.p == p; s.on[p] = True; on = s.on.copy(); on[p] = False; tries = []; L = V[p]["look"]
    if L and L["best"] > 1.15 * L["here"]:                 # it was near, and is laid down whole again where it lands better
        s.shift(p, L); q, d, _ = rigid(s.cs[k, :2] * math.exp(s.ls[s.parts[p]["w"]]), s.C[k, :2]); s.lay(p, q, np.r_[d, 0])
        tries.append((s.look(p, 1., math.radians(3), onto=on, step=.15), s.C[k].copy(), s.y[k].copy()))
    s.C[k], s.y[k] = first[0][k], first[1][k]; tries.append((s.look(p, 20 / FT, math.radians(30), onto=on), s.C[k].copy(), s.y[k].copy()))
    tries = [x for x in tries if x[0] and x[0]["lead"] > .12 and x[0]["best"] > fit]
    if not tries:
        s.on[p] = False; return False
    L, C, y = max(tries, key=lambda x: x[0]["best"]); s.C[k], s.y[k] = C, y; s.shift(p, L); s.level_to(p); return True      # (whether it is in its place there is the verdict's to say)


def put_right(s, first, say):
    """The parts that are not in their place taken out, tried once more on the rest, and left out if that fails. -> the verdict, the start each part had"""
    V = s.verdict(); bad = [p for p in V if not V[p]["ok"]]; start = first
    if not bad or len(bad) == len(V):
        s.on[bad] = False; return V, start
    s.on[bad] = False; s.run(AGAIN); kept = s.keep(); C0, y0 = s.C0.copy(), s.y0.copy(); fit = .35 * np.median([v["best"] for v in V.values() if v["ok"]])
    again = [p for p in sorted(bad, key=lambda p: -s.parts[p]["m"]) if once_more(s, p, V, first, fit)]
    if again:
        k = np.isin(s.p, again); start = (np.where(k[:, None], s.C, first[0]), np.where(k, s.y, first[1]), first[2], first[3])

        def begin(at, parts):
            k = np.isin(s.p, parts); s.back(at); s.on[parts] = True; s.C0, s.y0 = C0.copy(), y0.copy()
            for x, y in ((s.C, start[0]), (s.C0, start[0]), (s.y, start[1]), (s.y0, start[1])):
                x[k] = y[k]
            s.run(QUICK); return s.verdict()
        U = begin(kept, again); fine = [p for p in again if U.get(p, {}).get("ok")]
        if len(fine) < len(again):
            V = {**V, **U}; U = begin(kept, fine)
        say("TAKEN OUT AND TRIED AGAIN on the others: " + "; ".join(f"{named(s, p)}: {'found its place' if p in fine else 'NOT found'}" for p in again) + ".")
    else:
        U = s.verdict()
    s.on[[p for p in U if not U[p]["ok"]]] = False; return {**V, **U}, start


def held_by(s, sd):
    """What is thin: the moments no believed upright tie nor photo tie to another walk (with one walk: to another time) is hung on. -> the words, {walk: [share, longest spell s]}"""
    S = s.S; other = S["w"][s.a] != S["w"][s.b]; g = (s.rob > .3) & S["up"][s.a] & (other if other.any() else True); h = np.zeros(s.n); said, thin = [], {}
    for i in (s.a[g], s.b[g]):
        np.add.at(h, S["j"][i], .5); np.add.at(h, S["j"][i] + 1, .5)
    if s.T is not None:
        T = s.T; g = (T["rob"] > .3) & s.on[T["pa"]] & s.on[T["pb"]] & ((T["wa"] != T["wb"]) | (len(s.W) == 1))
        for j in (T["ja"][g], T["jb"][g]):
            np.add.at(h, j, 1); np.add.at(h, j + 1, 1)
    for i, x in enumerate(s.W):
        k = np.flatnonzero((s.w == i) & s.freed())
        if not len(k):
            said.append(f"{x['id']} {'stands' if s.fast is not None and (s.fast & s.on)[s.p[s.w == i]].any() else 'not in it'}"); continue
        z = h[k] < 1; run = best = 0
        for a, same in zip(z, np.r_[True, np.diff(s.p[k]) == 0]):
            run = (run if same else 0) + 1 if a else 0; best = max(best, run)
        thin[x["id"]] = [round(float(z.mean()), 3), round(best * s.K["node"])]
        said.append(f"{x['id']} {100 * z.mean():.0f}%, {best * s.K['node']:.0f} s, " + (f"{np.nanmax(sd[k]) * IN:.0f} in" if np.isfinite(sd[k]).any() else "nothing sure"))
    return "; ".join(said), thin


def tried(s, start, end, maps, sd, F, say):
    """THE TRIALS (each in a process of its own) and what they say. -> how sure each node is, widened by the halves; the held-out misfits"""
    K, names, on = s.K, [x["id"] for x in s.W], s.on[s.p]; live = sorted({s.parts[p]["w"] for p in np.flatnonzero(s.on)}); tx, tz = s.tiles(); NOW.clear()
    if s.T:
        _, one, of = np.unique(s.T["bunch"], return_index=True, return_inverse=True); u = np.floor(s.end("a")[0][one][of.ravel(), :2] / TILE_M).astype(int); NOW.update(ux=u[:, 0], uz=u[:, 1])      # (a bunch goes where its first tie lies)
    NOW.update(now=s.now, vote=bool(s.T) and by_vote(s.W), yard=s, start=start, end=end, tx=tx, tz=tz, maps=maps)
    jobs = [("out", i) for i in live if 1 < len(live) <= K["leave"] and s.fast is None] + [("held", f) for f in range(K["folds"])] + [("half", 0), ("half", 1)]
    R = dict(shared_out(trial, jobs, int(K["jobs"]))); s.back(end); s.now = NOW["now"]
    E = {n: {up: np.concatenate([R["held", f][n][0][R["held", f][n][1] == up] for f in range(K["folds"])]) for up in (True, False)} for n in ("maps", "whole", "after")}
    if s.T:
        Q = [np.concatenate([R["held", f]["photos"][k] for f in range(K["folds"])]) for k in range(5)]; F["held_out_photos"] = dict(after=cuts(Q[0]), whole=cuts(Q[1]), maps=cuts(Q[2]), n=int(np.isfinite(Q[2]).sum()) if NOW["vote"] else len(Q[0]))
        say(f"HELD OUT BY PLACE, THE PHOTOS' TIES ({len(Q[0]):,}, each asked of a solve that saw no tie and no shape within its 18 ft tile): the two walks stand {pct(Q[2])} in apart there on today's maps (50 / 80 / 95%), "
            f"{pct(Q[1])} with each part laid whole, {pct(Q[0])} solved without them; {pct(Q[3])} in height.")
        if NOW["vote"]:                                    # (the two sorts apart: mixed, they hid why nothing was moved, for the vote never saw a walk's ties to itself)
            g = Q[4].astype(int); two = s.T["wa"][g] != s.T["wb"][g]; say("THE PHOTOS' TIES, today's maps being each part laid whole WITHOUT them: " + "; ".join(f"{nm} ({int((m & np.isfinite(Q[2])).sum()):,}) {pct(Q[2][m])} -> {pct(Q[0][m])} solved" for nm, m in (("between walks", two), ("of a walk to itself", ~two))) + ".")
    for up, key, nm in ((True, "held_out_upright", "UPRIGHT THINGS"), (False, "held_out_ground", "GROUND")):
        F[key] = {n: cuts(E[n][up]) for n in E}; near = " / ".join(f"{100 * (E[n][up] < 2 / IN).mean() if len(E[n][up]) else 0:.0f}" for n in E)
        say(f"HELD OUT BY PLACE ({K['folds']} times a share of the lot, in 18 ft tiles, seen by nobody in the solve), {nm}, one sight off another along its facing, 50 / 80 / 95% in: "
            f"as the maps are {pct(E['maps'][up])}; each part laid whole {pct(E['whole'][up])}; solved without them {pct(E['after'][up])} ({len(E['after'][up]):,} pairs). Within 2 in, the same three: {near}%.")
    (Ca, _), (Cb, _) = R["half", 0], R["half", 1]
    if s.fast is None:
        _, _, e = rigid(Ca[on, :2], Cb[on, :2]); ez = Ca[on, 2] - Cb[on, 2]; ez -= np.median(ez)
    else:                                                  # (both halves hang on the same things that stand: what lies between them, a common shift too, is theirs to answer for)
        on = s.freed(); e, ez = np.linalg.norm(Ca[on, :2] - Cb[on, :2], axis=1), Ca[on, 2] - Cb[on, 2]
    # (halves err twice as widely apart as the whole errs, if their errors are their own)
    k = max(1., float(np.median(e)) / (2 * 1.177 * float(np.nanmedian(sd)))); sd = sd * k; F["said_times"] = round(k, 2)
    say(f"THE LOT IN TWO HALVES, each solved alone: a moment stands {pct(e, (50, 95))} in apart by the two (50 / 95%), {pct(ez, (50, 95))} in height. By that the sums are {k:.1f} times too sure, "
        f"and are widened by it: a moment's place is sure to {np.nanmedian(sd) * IN:.1f} in an axis in the middle, {np.nanpercentile(sd, 95) * IN:.1f} on one in twenty.")
    if ("out", live[0]) in R:
        F["left_out"] = {names[i]: cuts(R["out", i][1], (50, 95)) for i in live}
        say("EACH WALK LEFT OUT, the others solved without it, then laid back on them from its start: how far it lies from its place among all (50 / 95% in; its height; how far the others moved without it): "
            + "; ".join(f"{names[i]} {pct(R['out', i][1], (50, 95))}, {pct(R['out', i][2], (50,))}, {pct(R['out', i][0], (50, 95))}" for i in live) + ".")
    half = np.full(s.n, np.nan); half[on] = e; F["trials"] = (R, Q if s.T else None, half); return sd, E, proof(s, F["trials"], sd)


def proof(s, trials, sd):
    """WHAT THE TRIALS SAY OF EACH PART BY ITSELF, all of it from solves that had not seen what they are asked. -> {part: dict}: bunches (of held-out ties to
    other walks, a bunch a spell of 10 s of its own with one other walk), spells, places (18 ft tiles), after, today, whole (the middle bunch, in), after80,
    today80, better (the share of the bunches nearer than today), seen (the middle bunch in the whole solve, that saw it),
    to {other walk (its row): [bunches, after, today, seen]}, laid (bunches, spells, places, today and the walks, of the ties to parts an update has laid, one this solve has taken out too; None: there are none); walls, ground: [pairs, after, today]; halves, halves80; sure, sure80; moved, moved80"""
    (R, Q, half), T, out, on, many = trials, s.T, {}, s.on[s.p], len(s.W) > 1; r1 = lambda v: round(float(v) * IN, 2) if np.isfinite(v) else None  # noqa: E731
    F = range(int(s.K["folds"])); off = np.full(s.n, np.nan); g = on & np.isfinite(s.now[:, 0]); inn = np.r_[s.on, False]      # (the last: a pair of a walk with itself, part -1)
    if s.fast is not None:
        off[g] = np.linalg.norm(s.C[g, :2] - s.now[g, :2], axis=1)
    elif g.sum() > 2:
        off[g] = rigid(s.C[g, :2], s.now[g, :2], soft=.2)[2]
    if T is not None:
        g = Q[4].astype(int); X = np.floor(s.end("a")[0][:, :2] / TILE_M).astype(np.int64); X = X[:, 0] * 100003 + X[:, 1]; put = s.laid()
    for p in np.unique(s.p[s.freed()]):
        k = s.p == p; d = dict(halves=r1(np.median(half[k])), halves80=r1(np.percentile(half[k], 80)), sure=r1(np.median(sd[k])), sure80=r1(np.percentile(sd[k], 80)), bunches=0, spells=0, places=0, laid=None)
        if np.isfinite(off[k]).any():
            d |= dict(moved=r1(np.nanmedian(off[k])), moved80=r1(np.nanpercentile(off[k], 80)))
        if T is not None:
            a, b = T["pa"][g] == p, T["pb"][g] == p
            # (ITS TIES TO WHAT AN UPDATE HAS LAID, as today's map has the two ends: whether a walk not laid stands well by them is eave_carry.py's to ask, docs/TWIN-TUNING.md 6.87 (18). In no judgement here; and whether this solve then goes on with the other part is nothing to it, so those already taken out count)
            m = np.flatnonzero((a | b) & put[np.where(a, T["pb"][g], T["pa"][g])] & (T["wa"][g] != T["wb"][g]) & np.isfinite(Q[2])); mine, other = np.where(a[m], T["sa"][g[m]], T["sb"][g[m]]), np.where(a[m], T["wb"][g[m]], T["wa"][g[m]])
            if len(m):
                u = np.unique(np.c_[mine, other], axis=0, return_inverse=True)[1].ravel(); d["laid"] = dict(bunches=int(u.max()) + 1, spells=len(np.unique(mine)), places=len(np.unique(X[g[m]])), today=r1(np.median([np.median(Q[2][m][u == j]) for j in range(u.max() + 1)])), to=[s.W[w]["id"] for w in np.unique(other)])
            m = np.flatnonzero((a | b) & s.on[T["pa"][g]] & s.on[T["pb"][g]] & ((T["wa"][g] != T["wb"][g]) | (not many)) & np.isfinite(Q[2]))
            if len(m):
                mine, other = np.where(a[m], T["sa"][g[m]], T["sb"][g[m]]), np.where(a[m], T["wb"][g[m]], T["wa"][g[m]]); _, u = np.unique(np.c_[mine, other], axis=0, return_inverse=True); u = u.ravel()
                A, Y, W, N = (np.array([np.median(q[m][u == j]) for j in range(u.max() + 1)]) for q in (Q[0], Q[2], Q[1], np.linalg.norm(s.apart()[g, :2], axis=1)))
                q = other[np.unique(u, return_index=True)[1]]
                d["to"] = {int(w): [int((q == w).sum()), *(r1(np.median(v[q == w])) for v in (A, Y, N))] for w in np.unique(q)}
                d |= dict(seen=r1(np.median(N)), bunches=len(A), spells=len(np.unique(mine)), places=len(np.unique(X[g[m]])), after=r1(np.median(A)), today=r1(np.median(Y)), whole=r1(np.median(W)), after80=r1(np.percentile(A, 80)), today80=r1(np.percentile(Y, 80)), better=round(float((A < Y).mean()), 3))
        for name, up in (("walls", True), ("ground", False)):
            v = [np.concatenate([e[(u == up) & (((a == p) & inn[b]) | ((b == p) & inn[a]))] for e, u, a, b in (R["held", f][n] for f in F)]) for n in ("after", "maps")]
            d[name] = [min(len(v[0]), len(v[1])), r1(np.median(v[0])) if len(v[0]) else None, r1(np.median(v[1])) if len(v[1]) else None]
        out[int(p)] = d
    return out


def lot_nearer(h):
    """THE LOT AS A WHOLE, held-out ties: solved, against each part laid whole by the same ties -> is it to be taken? NO FARTHER is what is asked (a twentieth and a third of an inch let go, a tenth and an inch at 95), not nearer: the message says so"""
    return bool(h and h["n"] >= 60 and h["after"] and h["maps"]) and all(a <= k * m + c for a, m, k, c in zip(h["after"], h["maps"], (1.05, 1.05, 1.1), (.3, .3, 1.)))


def unsure(d):
    """WHY A PART STARTED BY THE VOTE IS NOT CALLED LAID, though it goes where the solve has it"""
    if not d or d["bunches"] < VOTED[0] or d["spells"] < VOTED[1] or d["places"] < VOTED[2]:
        return "too few photo ties"
    if d["after"] > min(VOTED_IN[0], 1.1 * d["today"] + .5) or d["after80"] > min(VOTED_IN[1], 1.1 * d["today80"] + .5):
        return "its held-out ties stand too far apart"
    if d["halves"] > VOTED_IN[2]:
        return "the two halves of the lot do not agree where it is"
    if d["sure80"] > VOTED_IN[3]:
        return "too much of it is far from any tie"
    return "" if d["ground"][0] < 100 or d["ground"][1] <= 1.1 * d["ground"][2] + .1 else "its ground agrees worse with the other walks'"


def unproved(d, before=False):
    """WHY A PART KEEPS TODAY'S PLACING, by what the trials say of it by itself (proof); "" when it is to be moved. The photos' ties are asked where there
    are enough; else the upright things; where neither can tell, nothing is moved. -> why, and whether it is NEARER than today or only NO FARTHER: a part
    already right (a map laid together on an earlier night) goes along with the others, who need it to lie on, but moves nothing by itself.
    before: today's placing of it is such an earlier night's. That one saw the ties, so it is set against the solve that saw them too."""
    if not d:
        return "nothing was asked of it", False
    good = d["ground"][0] < 100 or d["ground"][1] <= 1.1 * d["ground"][2] + .1
    few = d["bunches"] >= FEW[0] and d["spells"] >= FEW[1] and d["places"] >= FEW[2] and d["better"] == 1 and d["after"] <= .5 * d["today"]     # (a walk of three minutes has no more; but then every one of them)
    agree = both_say() and d["bunches"] >= BOTH[0] and d["spells"] >= BOTH[1] and d["places"] >= BOTH[2] and d["after"] <= NEARER * d["today"] and d["better"] >= BETTER and d["after80"] <= d["today80"] and d["walls"][0] >= WALLS and d["walls"][1] <= BOTH_WALLS * d["walls"][2]
    if agree:
        better, most = True, d["today"]
    elif few or (d["bunches"] >= BUNCHES and d["spells"] >= SPELLS and d["places"] >= PLACES):
        better = d["after"] <= NEARER * d["today"] and d["better"] >= BETTER and d["after80"] <= d["today80"]
        if not better and not (d["after"] <= min(d["today"], RIGHT_IN) and d["after80"] <= 1.1 * d["today80"]) and not (before and d["seen"] <= 1.1 * d["today"] + .3):
            return "held-out photo ties stand no nearer than on today's map" if d["after"] > .95 * d["today"] else "held-out photo ties stand hardly nearer than on today's map", False
        most = d["today"]
    elif d["walls"][0] >= WALLS and (not d["bunches"] or d["after"] < d["today"]):
        better = d["walls"][1] <= WALLS_NEARER * d["walls"][2]
        if not better and not (before and d["walls"][1] <= 1.1 * d["walls"][2]):
            return ("too few photo ties to tell, and " if d["bunches"] else "") + "held-out upright things stand hardly nearer than on today's map", False
        most = WALLS_HALVES_IN / HALVES
    else:
        return "too little ties it to the other walks to tell", False
    if d.get("moved", 0) > FAR_IN and not (d["walls"][0] >= 100 and d["walls"][1] < BORNE_OUT * d["walls"][2]):
        return f"it would move {d['moved'] / 12:.1f} ft, and nothing upright bears that out", False
    most = max(most, SMALL_IN / HALVES)
    if d["halves"] > (BOTH_HALVES if agree else HALVES) * most:
        return "the two halves of the lot do not agree where it is", False
    if d["sure80"] > (BOTH_FAR if agree else FAR_END) * most:
        return "too much of it is far from any tie", False
    return ("", better) if good else ("its ground agrees worse with the other walks'", False)


def was_laid(s, p):
    """Is a part's placing today an earlier night's? By the walk's file, as ever; with the word join by the part's own (a laid walk may hold a part that never was); so too with secondlook, which writes such parts"""
    if second_word() and getattr(s, "was", None) is None:
        s.was_ = s.laid() if getattr(s, "was_", None) is None else s.was_; return bool(s.was_[p])
    return s.lifted[s.parts[p]["w"]] is not None if getattr(s, "was", None) is None else bool(s.was[p])


def farther(s, P):
    """THE PAIRS OF WALKS THAT WOULD STAND FARTHER APART THAN TODAY, by the ties between just those two, each part having passed by all of its ties together
    (two walks well tied to one another, carried off as one from the rest). -> the part to leave out: the one with the most such, the less tied of two"""
    bad, n = {}, {}
    for p in np.flatnonzero(s.on):
        if p not in P:                                     # (it stands, and nothing is asked of it)
            continue
        before = was_laid(s, p) or came(s, p)
        for w, (k, a, t, seen) in P[p].get("to", {}).items():
            n[p] = n.get(p, 0) + k * (a <= t)
            if k >= PAIR[0] and a > PAIR[1] * t + PAIR[2] and not (before and s.lifted[w] is not None and seen <= 1.1 * t + PAIR[2]):
                bad.setdefault(p, []).append(w)
    if not bad:
        return None, ""
    p = max(bad, key=lambda p: (len(bad[p]), -n.get(p, 0))); return p, f"held-out photo ties to {len(bad[p])} other walk{'s' if len(bad[p]) > 1 else ''} stand farther than on today's map"


def taller(up):
    """Do the held-out ties stand farther apart in HEIGHT than on today's map, the middle one by more than two walks are allowed to across the ground (PAIR)? up: (theirs, today's, how many had a height today) in"""
    return up is not None and up[2] >= 60 and up[0] > PAIR[1] * up[1] + PAIR[2]


def doubts(s, F, before, after):
    """Why the whole is not to be believed, though each part of it that is moved has passed by itself (unproved): a list, empty when it is"""
    why = [f"the two halves of the lot do not agree within {ALL_HALVES_IN:.0f} in"] if F.get("halves_in") and F["halves_in"][0] > ALL_HALVES_IN else []
    why += [f"only {100 * F['share_in']:.0f}% of the walking could be shown to be better placed than today"] if F["share_in"] < SHARE else []
    if len(before) > 50 and len(after) > 50 and np.percentile(np.abs(after), 80) > 1.1 * np.percentile(np.abs(before), 80):
        why.append("the walks' ground agrees worse than before")
    if s.fast is not None and taller(s.would_up):
        why.append("held-out photo ties stand farther apart in height than on today's map")
    return why


def together(W, K, say=say, checks=True, ties=None):
    """Every walk laid on the others. W: read_walk()s. -> Yard (as solved, on the map), dict of what was found.
    THE WORD join (2026-12-25): first all of it is solved with every part free, as without the word. A part an earlier night laid that this shows to be NEARER than today is laid again, on the very proof asked of any part;
    so is one the other laid parts' ties speak against. The other laid parts stand, and what was never laid is laid on them. (One to be laid again that then fails, with the others standing, stands after all.)"""
    if not (joining() and checks and ties is not None and len(ties["wa"])):
        return solved_once(W, K, say, checks, ties)
    q = Yard(fewer(W, K), K); laid = q.laid(); ok, said = q.vouched(laid) if q.hang(ties) >= 10 else (laid & False, {})
    if not ok.any():                                       # (nothing to stand on)
        say(f"WHAT AN EARLIER NIGHT LAID: {int(laid.sum())} parts, none of them borne out by tonight's ties to the others: all of it is laid as ever."); return solved_once(W, K, say, checks, ties)
    log = []; s, F = solved_once(W, K, log.append, checks, ties); first = s, F; free = [p for p in s.nearer if ok[p]]; ok[free] = False
    if not ok.any() or ok[q.on].all():                     # (every one bettered: as ever. Or none, and nothing else to lay: it found nothing to move, and says so)
        say("WHAT AN EARLIER NIGHT LAID: " + ("all there is, it stands together, and no part of it is bettered." if ok.any() else "every part of it is shown to stand nearer solved afresh: all of it is laid as ever.")); [say(m) for m in log]; return s, F
    while True:
        for i in range(0, len(said), 3):                   # (three a line: lay-walks.sh shows 700 letters of one)
            say(("WHAT AN EARLIER NIGHT LAID: " if not i else "  what an EARLIER NIGHT LAID, on: ") + "; ".join(f"{named(q, p)} " + ("STANDS" if ok[p] else "is laid again (" + (why or "solved afresh it stands nearer, by ties held out") + ")") + (f", {n} bunches of ties to the others laid, the middle one {mid:.1f} in" + (f" and {up:.1f} in height" if up is not None else "") if n else "")
                                                                                                                                   for p, (n, mid, why, up) in list(sorted(said.items()))[i:i + 3]) + ".")
        s, F = solved_once(W, K, say, checks, ties, ok, laid, q.tall); back = [p for p in free if not ok[p] and not s.on[p]]
        # (NEVER LESS THAN WITHOUT THE WORD: on one made-up lot the free solve laid both new walks and moved two laid ones right, and with those two standing one of the new ones failed for its few ties)
        if not back and first[1]["believe"] and (not F["believe"] or first[0].would is not None and s.would is not None and first[0].would[1] < s.would[1] - 1 and not taller(first[0].would_up)):
            say("With what an earlier night laid standing " + ("nothing is believed, and solved afresh it is" if not F["believe"] else f"the map's walks would stand {s.would[1]:.1f} in apart at 80 in 100 by ties held out, and {first[0].would[1]:.1f} solved afresh") + ": as without the word join."); [say(m) for m in log]; return first
        if not back:
            return s, F
        ok[back] = True; say(f"{', '.join(named(q, p) for p in back)}: not nearer once the others stand, so it stands too. Laid once more:")


def solved_once(W, K, say, checks, ties, fast=None, laid=None, tall=()):
    """The whole of it solved, tried and judged once. fast, laid, tall: with the word join, the parts that stand, and all that an earlier night laid (masks); those of them let go for their height"""
    W = fewer(W, K); s = Yard(W, K)
    if fast is not None:
        s.hold(fast, laid, tall)
    s.start(); S = s.S; names = [x["id"] for x in W]; F = dict(parts=[], believe=False)
    s.first = s.keep(); s.nearer = []
    say(f"THE CHAINS: {s.n:,} places {K['node']:.0f} s apart, {int(s.on.sum())} parts of {len(W)} walks; {int(S['up'].sum()):,} upright patches and {int((~S['up'] & S['use']).sum()):,} of ground tie them."
        + (f" Carried over a jump, with no stretch of their own on the map: {', '.join(named(s, p) for p in s.carried)}." if s.carried else ""))
    if not s.on.any() or len(S["t"]) < 200:
        say("NOTHING TO LAY TOGETHER: no part has a place and enough patches."); F["why"] = "nothing to lay together"; return s, F
    first = s.keep(); n = s.hang(ties) if ties is not None and len(ties["wa"]) else 0
    if n >= 10:                                            # (the start of every trial is the one from before the photos were asked)
        s.by_photos(); g = s.T["rob"] > .3; F["photo_ties"] = [n, int(g.sum())]; held = [p for p in np.flatnonzero(s.on) if s.tied(p)[0] >= 3]
        say(f"THE PHOTOS' TIES: {n:,}; by them alone, the phone's own path held as measured, {g.sum():,} are believed and stand {pct(np.linalg.norm(s.apart()[g, :2], axis=1))} in off (50 / 80 / 95%); they hold {len(held)} of {int(s.on.sum())} parts.")
        s.C0, s.y0 = s.C.copy(), s.y.copy()
    else:
        s.T = None; look_first(s, say); first = s.keep()
    s.run(ROUNDS, log=say if K["tell"] else None); V, start = put_right(s, first, say)
    for p, v in V.items():
        x = s.parts[p]
        F["parts"].append(dict(walk=names[x["w"]], part=x["k"] + 1, seconds=round(x["b"] - x["a"]), at=[round(float(x["a"]), 2), round(float(x["b"]), 2)], kept=bool(s.on[p]), **{k: round(v[k], 3) if isinstance(v[k], float) else v[k] for k in ("landed", "asked", "ties", "good", "lead", "why", "photos")}, joined=bool(v.get("joined"))))
    for q in range(0, len(F["parts"]), 3):
        say(("IS EACH PART IN ITS PLACE? " if not q else "  ") + "; ".join(
            f"{x['walk']} part {x['part']} ({x['seconds'] / 60:.1f} min): {x['landed']:.2f} of what it saw lands on another's, lead {x['lead']:.2f}, {x['ties']:,} upright ties, {100 * x['good']:.0f}% within 2 in" + (f", {x['photos']} by photos" if x['photos'] else "")
            + (" (told by the part beside it)" if x["joined"] else "") + ("" if x["kept"] else f": OUT ({x['why']}), keeps today's") for x in F["parts"][q:q + 3]) + ".")
    if not s.freed().any():
        say("NO PART COULD BE TOLD TO BE IN ITS PLACE: nothing is laid together."); F["why"] = "no part landed"; return s, F
    s.run(AGAIN, keep=True); sd = s.sure(); s.sd = sd; end = s.keep(); maps = s.as_mapped(first); secs = np.array([x["b"] - x["a"] for x in s.parts])
    F["share_in"] = round(float(secs[s.on].sum() / max(1, secs.sum())), 3)
    up, other, no = S["up"][s.a], S["w"][s.a] != S["w"][s.b], s.rob < .3; n = [int((x & y).sum()) for y in (other, ~other) for x in (up, ~up)]
    out = [float(no[x].mean()) if x.any() else 0. for x in (up, ~up)]
    F["ties"] = dict(upright_between=n[0], ground_between=n[1], upright_own=n[2], ground_own=n[3], outvoted_upright=round(out[0], 3), outvoted_ground=round(out[1], 3))
    say(f"TIES: {n[0]:,} upright and {n[1]:,} of ground between walks, {n[2]:,} and {n[3]:,} of a walk to itself at another time; outvoted {100 * out[0]:.0f}% of the upright, {100 * out[1]:.0f}% of the ground's.")
    thin = held_by(s, sd)
    if checks:
        sd, _, P = tried(s, start, end, maps, sd, F, say); no = {}; vote = bool(s.T) and by_vote(W)
        if vote:                                           # (all of them or none: what one has is worth no more than what it is tied to)
            s.sd = sd; s.unsure = {int(p): unsure(P[p]) for p in np.unique(s.p[s.freed()])}; s.unsure = {p: w for p, w in s.unsure.items() if w}; F["sure_in"] = round(float(sum(secs[p] for p in np.flatnonzero(s.on) if p not in s.unsure) / max(1, secs.sum())), 3)
            if not lot_nearer(F["held_out_photos"]) or F["sure_in"] < SHARE:
                no = {int(p): s.unsure.get(int(p), "") or "the lot as a whole stands farther solved, or too little of it is sure" for p in np.flatnonzero(s.on)}; s.on[:] = False
        # WHICH PARTS ARE MOVED. A part is told by its ties to parts that are moved themselves, so each one out is asked for again without it
        while not vote:
            say_ = {p: unproved(P[p], was_laid(s, p)) for p in np.unique(s.p[s.freed()])}; say_ |= {p: ("", True) for p, (w, _) in say_.items() if came(s, p) and (not w or borne_out(P[p]))}; new = {p: w for p, (w, _) in say_.items() if w}
            if s.fast is not None and len(new) > 1:        # (where something stands to lay the rest on, one at a time, the one its ties speak most against: a walk tied to a look-alike row 4 ft off took a right one out with it, 2026-12-25)
                p = max(new, key=lambda p: P[p]["after"] / max(P[p]["today"], .1) if P[p]["bunches"] else -1.); new = {p: new[p]} if P[p]["bunches"] else new
            if not new:                                    # each passes by itself: do they two by two?
                p, w = farther(s, P); new = {p: w} if p is not None else {}
            if not new:
                if not any(g for _, g in say_.values()):   # every part that is left is as right as it was: a good map is left alone
                    no |= {p: "already as right as this would make it" for p in say_}; s.on[:] = False
                s.nearer = [int(p) for p, (_, g) in say_.items() if g]; break
            no |= new; s.on[list(new)] = False; P |= proof(s, F["trials"], sd)
        for p, x in zip(V, F["parts"]):
            x.update(kept=bool(s.on[p]), proof=P.get(p)); x["why"] = x["why"] or no.get(p, "")
            if s.fast is not None and s.fast[p]:
                x.update(stands=True, why="it stands where an earlier night laid it")
            elif s.fast is not None and s.on[p]:
                T = s.T; x["on_them"] = bool((((T["pa"] == p) & s.fast[T["pb"]]) | ((T["pb"] == p) & s.fast[T["pa"]])).any())
        L = [x for x in F["parts"] if x["proof"]]; name = lambda x: f"{x['walk']} part {x['part']}"  # noqa: E731
        many = 3 if s.fast is None else 2; tell = lambda x, d: "" if s.fast is None else f", a fifth of it sure to no better than {d['sure80']:.1f} an axis" + ("" if not x["kept"] else ": LAID ON THEM" if x["on_them"] else ": LAID BESIDE THEM, by others laid tonight")  # noqa: E731
        for q in range(0, len(L), many):
            say(("IS EACH PART BETTER PLACED THAN TODAY? By what no solve had seen: " if not q else "  ") + "; ".join(
                f"{name(x)}: " + (f"{d['bunches']} bunches of photo ties from {d['places']} places stand {d['after']:.1f} in off (today {d['today']:.1f}), nearer on {100 * d['better']:.0f}%" if d["bunches"] else "no photo tie to another walk")
                + (f", {d['walls'][0]:,} upright pairs {d['walls'][1]:.1f} ({d['walls'][2]:.1f})" if d["walls"][0] else "") + f"; the halves {d['halves']:.1f} in apart" + tell(x, d) + ("" if x["kept"] else f": KEEPS TODAY'S ({x['why']})") for x in L[q:q + many] for d in (x["proof"],)) + ".")
        _, Q, half = F.pop("trials")
        if not s.on.any():
            say("NO PART IS SHOWN TO BE BETTER PLACED THAN TODAY: nothing is moved."); F["why"] = "no part is shown to be better placed than today"; F["share_in"] = 0.; del F["ties"]; return s, F
        if vote:
            sd[np.isin(s.p, list(s.unsure))] = np.nan; say(f"STARTED BY THE PHOTOS' VOTE: {100 * F['sure_in']:.0f}% of the walking is CALLED LAID." + (" Put where the solve has them and NOT CALLED LAID: " + "; ".join(f"{named(s, p)} ({w})" for p, w in sorted(s.unsure.items())) + "." if s.unsure else ""))
        if no:                                             # the others by themselves
            was = s.C.copy(); s.run(AGAIN, keep=True); sd = s.sure() * F["said_times"]; m = s.freed(); F["without_them_in"] = cuts(rigid(was[m, :2], s.C[m, :2], rounds=1)[2] if s.fast is None else np.linalg.norm((was - s.C)[m, :2], axis=1), (50, 95))
        F["share_in"] = round(float(secs[s.on].sum() / max(1, secs.sum())), 3); thin = held_by(s, sd); F["halves_in"] = cuts(half[s.freed()], (50, 95))
        if s.T and len(Q[4]):                              # (join chooses between two roads by it: the walks' middle and worst fifth on the map each would leave)
            g = Q[4].astype(int); s.would = np.percentile(np.where(s.on[s.T["pa"][g]] & s.on[s.T["pb"][g]], Q[0], Q[2]), [50, 80]) * IN
            z = s.T["todayz"][g]; k = np.isfinite(z); s.would_up = (float(np.median(np.where(s.on[s.T["pa"][g]] & s.on[s.T["pb"][g]], Q[3], z)[k])) * IN, float(np.median(z[k])) * IN, int(k.sum())) if k.any() else None
        if s.fast is not None:                             # (share_in: what stands counts, being as well placed as what is moved; one new walk of ten would else never be a third of the walking.) And what the MAP would have: a tie of a part left where it was stands as today
            g = Q[4].astype(int); F["stands_in"] = round(float(secs[s.on & s.fast].sum() / max(1, secs.sum())), 3); F["held_out_photos"]["would"] = cuts(np.where(s.on[s.T["pa"][g]] & s.on[s.T["pb"][g]], Q[0], Q[2])); F["held_out_photos"]["height"] = s.would_up and [round(v, 2) for v in s.would_up]
    F["sizes"] = {n: round(math.exp(a - b), 5) for n, a, b in zip(names, s.ls, s.ls0)}
    s.anchor(); F["zero"] = s.zero; s.sd = sd; X, _, N = s.put(np.arange(len(S["t"]))); before, na = s.passes(*maps); after, nb = s.passes(X, N)
    F["ground_passes"] = dict(before=cuts(before), after=cuts(after), squares=[na, nb])
    say(f"THE GROUND, one pass against the others on squares of 20 in, 50 / 80 / 95% in: as the maps are (each part's height evened) {pct(before)} on {na:,} squares; laid together {pct(after)} on {nb:,}.")
    k = s.on[s.p] & np.isfinite(s.now[:, 0]); off = np.linalg.norm(s.C[:, :2] - s.now[:, :2], axis=1); tw = np.degrees(np.abs(wrap(s.y - s.M0[:, 0])))
    got = {x: k & (s.w == i) for i, x in enumerate(names) if (k & (s.w == i)).any()}
    F["moved_in"] = {x: cuts(off[m], (50, 95), 1) for x, m in got.items()}
    say("HOW FAR EACH WALK MOVED from where today's map has it (50 / 95% in; its turn on 80%; its size against today's): "
        + "; ".join(f"{x} {pct(off[m], (50, 95))}, {np.percentile(tw[m], 80):.1f} deg, {100 * (F['sizes'][x] - 1):+.2f}%" for x, m in got.items()) + ".")
    F["thin"] = thin[1]
    say("WHAT IS THIN: the share of each walk's moments that no believed tie to another walk holds (something upright, or a photo), only the phone's own steps; the longest such spell; how sure its worst moment is, an axis: " + thin[0] + ".")
    F["why"] = doubts(s, F, before, after); F["believe"] = not F["why"]; return s, F


def level_to(s, p):
    """One part's height by the ground it shares with the parts that are in"""
    S = s.S; g = np.flatnonzero(~S["up"] & s.on[S["p"]]); X = s.put(g)[0]; me = S["p"][g] == p
    if me.sum() > 5 and (~me).sum() > 5:
        d, j = cKDTree(X[~me][:, :2]).query(X[me][:, :2], distance_upper_bound=.7); k = np.isfinite(d)
        if k.sum() >= 10:
            s.C[s.p == p, 2] += np.median(X[~me][j[k], 2] - X[me][k, 2])


Yard.level_to = level_to


# ---------------------------------------------------------------- what is written

def windows(s, i):
    """Walk i's placing in onref.json's shape: a window every 2 m walked, two at each jump; a part that is out has today's."""
    W, K, old, rows = s.W[i], s.K, onref(s.W[i]), []
    r5 = lambda v: round(float(v), 5)      # noqa: E731
    on = [p for p, x in enumerate(s.parts) if x["w"] == i and s.on[p]]
    if not on or (s.fast is not None and s.fast[on].all()):
        return dict(old, out=True)                         # none of it is in, or all of it that is stands: today's file as it is
    for p, x in enumerate(s.parts):
        if x["w"] != i or not len(x["r"]):
            continue
        r = x["r"]; od, t = W["odo"][r], W["t"][r]
        if not s.on[p]:
            rows.append((od, as_today(s, p, on, old))); continue
        if s.fast is not None and s.fast[p]:
            rows.append((od, as_it_stands(od, old))); continue
        k = np.floor((od - od[0]) / K["every"]).astype(int); f = np.clip((t - x["a"]) / max(x["b"] - x["a"], 1e-6) * (x["m"] - 1), 0, x["m"] - 1 - 1e-9)
        j = np.floor(f).astype(int); f = f - j; j = j + x["o"]; g = f[:, None]
        y = s.y[j] * (1 - f) + s.y[j + 1] * f; S = math.exp(s.ls[i]); c0 = s.cs[j] * (1 - g) + s.cs[j + 1] * g; C = s.C[j] * (1 - g) + s.C[j + 1] * g
        d = np.c_[C[:, :2] - spin(c0[:, :2] * S, y), C[:, 2] - c0[:, 2] * S]; sd = np.fmax(s.sd[j], s.sd[j + 1]); out = []
        # (one at each end, so the nearest is always of its own part)
        u = np.unique(k); u = [u[0], *u] if len(u) == 1 and od[-1] > od[0] else u; at = [od[k == q].mean() for q in u]; at[-1], at[0] = od[-1], od[0]
        for q, c in zip(u, at):
            m = k == q; e = float(sd[m].max())
            out.append(dict(c=float(c), M=dict(theta=r5(y[m].mean()), tx=r5(d[m, 0].mean()), ty=r5(d[m, 1].mean()), s=r5(S)), up=r5(d[m, 2].mean()), t=round(float(t[m].mean()), 2), sd=round(e, 4) if math.isfinite(e) else None))
        rows.append((od, out))
    # the parts one after another. A jump that added nothing to the count of metres: that count goes to the side that stood longer on it
    rows = [x for x in rows if x[1]]
    for (oa, A), (ob, B) in zip(rows[:-1], rows[1:]):
        if A[-1]["c"] >= B[0]["c"] - .02:
            c = A[-1]["c"]
            if (np.abs(oa - c) < .02).sum() > (np.abs(ob - c) < .02).sum():
                B[0]["c"] = c + .1
            else:
                A[-1]["c"] = c - .1; B[0]["c"] = max(B[0]["c"], c)
    out = [w for _, A in rows for w in A]; last = -1e9
    for w in out:
        w["c"] = last = round(max(w["c"], last + .01), 3)
    return dict(v=1, by=VOTE if s.unsure and all(p in s.unsure for p in on) else "the walks together", zero=s.zero, held=True, reachM=30, windows=out, fallback=old.get("fallback"))


def as_it_stands(od, old):
    """A part that stands, in a walk of which another part is laid tonight: its own windows of the earlier night, word for word. (as_today asks again every half metre and at every change: near enough for a part no one
    vouches for, but a few samples at an edge took the window beside theirs, 1.5 in, and what stands is not to creep night after night.) Where the window that serves an end lies past it, the change is put where it is today"""
    w = old["windows"]; c = np.array([v["c"] for v in w]); a, b = float(od[0]), float(od[-1]); k = np.unique(np.abs(od[:, None] - c).argmin(1)); inside = [i for i in k if a - .2 <= c[i] <= b + .2]; out = [dict(w[i]) for i in inside]
    for i, end, j, way in ((k[0], a, k[min(1, len(k) - 1)], 1), (k[-1], b, k[max(0, len(k) - 2)], -1)):
        if i in inside:
            continue
        half = (c[i] + c[j]) / 2; out.append(dict(w[i], c=end))
        if i != j:
            out += [dict(w[i], c=half - .01 * way), dict(w[j], c=half + .01 * way)]
    return sorted(out, key=lambda v: v["c"])


def as_today(s, p, on, old):
    """A part that is out, in a walk of which another part is in: today's own placing of it, stretch by stretch, so that the nearest window is the one it is
    today. Its HEIGHT is the exception: today a walk has one, the update's to set; so it goes up or down with the walk's nearest part that is in. What
    today nothing places is given the nearest placing there is of it: left empty, the windows of the part beside it, over the jump, would take it."""
    x, W = s.parts[p], s.W[s.parts[p]["w"]]; od, t = W["odo"][x["r"]], W["t"][x["r"]]; a, b = float(od[0]), float(od[-1]); near = min(on, key=lambda q: abs(q - p)); n = s.parts[near]["o"]; n = slice(n, n + s.parts[near]["m"])
    C0, y0, ls0 = s.first[:3]; lift = float(np.median((s.C - C0)[n, 2])); z0 = float(C0[x["o"], 2] - s.cs[x["o"], 2] * math.exp(ls0[x["w"]])) if x["m"] else None
    if z0 is None:                                         # (a few seconds between two jumps: the phone's height goes on)
        q = s.parts[near]; e, g = (q["r"][-1], x["r"][0]) if near < p else (q["r"][0], x["r"][-1]); z0 = float(C0[q["o"], 2] - s.cs[q["o"], 2] * math.exp(ls0[x["w"]])) + (W["cs"][e, 2] - W["cs"][g, 2]) * math.exp(ls0[x["w"]])
    c = np.array([w["c"] for w in old.get("windows") or []], float); c = np.r_[(c[1:] + c[:-1]) / 2, c - 30, c + 30]; o = np.r_[np.arange(a, b, .5), b, c - .01, c + .01]      # (asked on either side of wherever the nearest one changes)
    o = np.unique(np.round(o[(o >= a) & (o <= b)], 2)) if b > a + .02 else np.array([a]); M = today(W, o); ok = np.isfinite(M).all(1); up = heights(W, o); out = []
    # (A WALK THAT CAME BY ITS PHOTOS, photo_place.py, 2026-12-26, docs/TWIN-TUNING.md 6.75: what no laying has taken of it, tonight or before, has NO place, and the file says so. A start made up for a part the photos did not place, 9 to 16 in out,
    # went into the phone's reference)
    came = None if not old.get("photos") else ok if old.get("by") == "the walks together" else np.zeros(len(o), bool); nowhere = lambda c: dict(c=float(c), M=dict(theta=0., tx=0., ty=0., s=round(math.exp(ls0[x["w"]]), 5)), none=True)
    if came is not None and not came.any():
        return [nowhere(c) for c in dict.fromkeys((o[0], o[-1]))]
    if not ok.any():
        if not x["m"]:
            return []
        k = x["o"]; M[:] = [y0[k], *(C0[k, :2] - spin(s.cs[k, :2] * math.exp(ls0[x["w"]]), y0[k])), math.exp(ls0[x["w"]])]
    elif not ok.all():
        M = M[np.flatnonzero(ok)[np.abs(o[:, None] - o[ok]).argmin(1)]]
    # THE SAME FOR A WALK AN EARLIER NIGHT GAVE ITS HEIGHTS (2026-12-25, with the word join): kept as they were they are over that night's zero, and the file says tonight's: on a made-up lot one part came to -0.2 in and the
    # other stayed 22.1 up, on the list of the laid. Over the same zero only where the part beside it is let go for its height and this one hangs on it: never laid itself (its height came from that one), or let go for the same
    if up is not None and joining() and ((old.get("zero") or 0) != (s.zero or 0) or near in s.tall and (s.was is None or not s.was[p] or p in s.tall)):
        up = np.round(up + float(np.median(s.C[n, 2] - s.cs[n, 2] * math.exp(s.ls[x["w"]]) - heights(W, s.odo[n]))), 5)
    ow = [w for w in old.get("windows") or []] if old.get("by") == "the walks together" else []; oc = np.array([w["c"] for w in ow], float)      # (laid on an earlier night: as sure as it was then)
    st = np.r_[0, np.flatnonzero(np.abs(np.diff(np.c_[M, up if up is not None else 0 * o, 0 * o if came is None else came], axis=0)).max(1) > 1e-9) + 1, len(o)]
    for i, j in zip(st[:-1], st[1:]):
        for k in dict.fromkeys((i, j - 1)):
            if came is not None and not came[i]:
                out.append(nowhere(o[k])); continue
            out.append(dict(c=float(o[k]), M=dict(zip(("theta", "tx", "ty", "s"), (round(float(v), 5) for v in M[i]))), up=round(z0 + lift, 5) if up is None else float(up[k]), t=round(float(np.interp(o[k], od, t)), 2), sd=ow[int(np.abs(oc - o[k]).argmin())].get("sd") if ow else None))
    return out


def lidar_check(s, path, maps):
    """A LOOSE CHECK BESIDE IT (the owner: the lidar is never a rule): the walks' ground on the lidar's, one height for each walk before and one
    for all of them after. The lidar's own word is good to 4 in at best and is a middle over 3 ft."""
    import plants
    at = plants.lidar_ground(path)
    if at is None:
        say("THE LIDAR BESIDE IT: that file has no ground."); return None
    S = s.S; i = np.flatnonzero(~S["up"] & s.on[S["p"]]); a, b = maps[0][i], s.put(i)[0]; w = S["w"][i]
    da, db = a[:, 2] - at(a[:, 0], a[:, 1]), b[:, 2] - at(b[:, 0], b[:, 1]); out = []
    for d, each in ((da, True), (db, False), (db, True)):
        d = np.where(np.abs(d) < 1e4, d, np.nan).copy()
        for u in np.unique(w) if each else [None]:
            m = w == u if each else np.ones(len(w), bool); d[m] -= np.nanmedian(d[m]) if np.isfinite(d[m]).any() else 0
        out.append(d)
    say(f"THE LIDAR'S GROUND BESIDE IT, A LOOSE CHECK AND NO JUDGE (its own 4 in, and a middle over 3 ft): the walks' ground stands off it by (50 / 80 / 95% in) {pct(out[0])} as the maps are with a height for each walk, {pct(out[1])} laid together with ONE height for all, {pct(out[2])} with one for each.")
    return [pct(x) for x in out]


def main():
    a = sys.argv[1:]
    if "--selftest" in a:
        return selftest()
    K, walks, lidar, ties, anyway, i, rest = dict(KNOBS), [], None, None, False, 0, []
    while i < len(a):
        if a[i] == "--walk" and i + 1 < len(a):
            lag = a[i + 2] if i + 2 < len(a) and (a[i + 2] == "-" or a[i + 2].endswith(".npz")) else None; grids = a[i + 3] if lag and i + 3 < len(a) and not a[i + 3].startswith("--") and os.path.isdir(a[i + 3]) else None
            walks.append((a[i + 1], lag, grids)); i += 2 + bool(lag) + bool(grids); continue
        if a[i] == "--lidar" and i + 1 < len(a):
            lidar = a[i + 1]; i += 2; continue
        if a[i] == "--ties" and i + 1 < len(a):
            ties = a[i + 1]; i += 2; continue
        if a[i] == "--anyway":
            anyway = True; i += 1; continue
        k = a[i][2:].replace("-", "_") if a[i].startswith("--") else None
        if k in K and i + 1 < len(a):
            K[k] = type(KNOBS[k])(float(a[i + 1])); i += 2; continue
        rest.append(a[i]); i += 1
    if len(rest) != 1 or not walks or rest[0].startswith("--"):
        print(__doc__); print("knobs: " + ", ".join(f"--{k} {v}" for k, v in KNOBS.items())); return 1
    return run(rest[0], walks, K, lidar, anyway, ties=ties)


def run(out, walks, K, lidar=None, anyway=False, say=say, ties=None):
    t0 = time.time(); os.makedirs(out, exist_ok=True); W = []; said = []
    say("ALL THE WALKS LAID ON ONE ANOTHER. Set to: " + ", ".join(f"{k} {v}" for k, v in K.items()) + ".")
    ask = []
    for raw, lag, *grids in walks:
        if lag not in (None, "-") and not os.path.exists(lag):
            say(f"  no lag file for {os.path.basename(raw)}: the phone's place at each point's moment is used.")
        ask.append((raw, lag if lag not in (None, "-") and os.path.exists(lag) else None, K, *grids))
    for x in shared_out(read_one, ask, int(K["jobs"])):
        if isinstance(x, str):
            say("  " + x + "."); said.append(x); continue
        W.append(x); S = x["S"]; q = x["said"]; j = len(x["bounds"])
        say(f"  walk {x['id']}: {(x['t'][-1] - x['t'][0]) / 60:.1f} min, {j + 1} part{'' if not j else 's'} ({q['jumps']} jumps, {q['lost']} times lost), {x['n']:,} live points, by {'their own cameras' if x['lag'] else 'the phone at their moment'}; {'' if not x['pics'][0] else f'''and {x['pics'][1]:,} cells of {x['pics'][0]} pictures; '''}{int(S['up'].sum()):,} upright patches ({int((S['up'] & (S['z'] < 4)).sum()):,} from within 13 ft), {int((~S['up']).sum()):,} of ground.")
    F = dict(v=1, believe=False, left_out_walks=said)
    for raw, *_ in walks:                                  # every walk asked of has its file, one that could not be read too: today's
        n = os.path.basename(os.path.normpath(raw)).replace("raw-", "")
        if not any(x["id"] == n for x in W):
            json.dump({**onref(raw), "refused": True}, open(os.path.join(out, f"graph-{n}.json"), "w"))
    if W:
        s, G = together(W, K, say, ties=dict(np.load(ties)) if ties and os.path.exists(ties) else None); F.update(G)
        ok = F["believe"] or anyway; solved = "ties" in F
        for i, x in enumerate(W):
            old = onref(x); new = windows(s, i) if solved else None
            if new:
                new["believed"] = bool(F["believe"]); json.dump(new, open(os.path.join(out, f"{'graph' if ok else 'refused'}-{x['id']}.json"), "w"))
            if not (new and ok):
                json.dump({**old, "refused": True}, open(os.path.join(out, f"graph-{x['id']}.json"), "w"))
        if solved and lidar and os.path.exists(lidar):
            F["lidar"] = lidar_check(s, lidar, s.as_mapped((s.C0, s.y0)))
    else:
        F["why"] = "no walk could be read"
    F["seconds"] = round(time.time() - t0, 1); json.dump(F, open(os.path.join(out, "graph.json"), "w"), indent=1)
    said = F.get("why"); said = "; ".join(said) if isinstance(said, list) else said or ""
    if F["believe"]:
        h, u = F.get("held_out_photos"), F["held_out_upright"]; h = h if h and h["n"] >= 60 else None; u = h or u; out_ = [f"{x['walk']} part {x['part']}" for x in F["parts"] if not x["kept"]]
        say(f"BELIEVE IT: {'photo ties' if h else 'things'} the solve never saw stand {u['after'][0]:.1f} in from one another where they stood {u['maps'][0]:.1f} on today's maps, the two halves of the lot agree within {F['halves_in'][0]:.1f} in, and " + (f"the lot as a whole stands no farther than the photos' vote laid it without them ({' / '.join(f'{v:.1f}' for v in u['after'])} in, the vote {' / '.join(f'{v:.1f}' for v in u['maps'])}): {100 * F['sure_in']:.0f}% of the walking is called laid, the rest of {100 * F['share_in']:.0f}% is put down with it and not called so" if "sure_in" in F else
                                                                      f"{100 * F['share_in']:.0f}% of the walking is shown to be better placed than today and is moved" if "stands_in" not in F
                                                                      else f"{100 * F['stands_in']:.0f}% of the walking stands where an earlier night laid it and {100 * (F['share_in'] - F['stands_in']):.0f}% more is laid on it: " + ", ".join(f"{x['walk']} part {x['part']}" for x in F["parts"] if x["kept"] and not x.get("stands")))
            + (f" (left as today: {', '.join(out_)})" if out_ else "") + ". What it cannot say: a bend that every walk shares, and the size of them all.")
    else:
        say(f"DO NOT BELIEVE IT: {said}. " + ("Written all the same (--anyway)." if anyway and "ties" in F else "The walks keep today's placing (graph-<walk>.json is today's); what was solved is in refused-<walk>.json." if "ties" in F else "The walks keep today's placing."))
    say(f"{F['seconds']:.0f} s."); return 0


# ---------------------------------------------------------------- the self-test: a made-up lot and walks of it

def _ground(x, y):
    return .10 * x + .05 * y + .28 * np.sin(x / 5 + 1) * np.cos(y / 6) + .4 * np.tanh((y - .3 * x - 7) / .8)


def _lot(r, trunks=24, middle=(0., 0.)):
    """A house, a shed, three fences, trunks and shrubs on a slope. -> walls (x0, y0, x1, y1, top over the ground), trunks (x, y, r), shrubs (x, y, r, h)"""
    def box(x, y, a, b, q, top):
        c = np.array([[-a, -b], [a, -b], [a, b], [-a, b]]); c = spin(c, q) + [x, y]; return [[*c[i], *c[(i + 1) % 4], top] for i in range(4)]
    far = lambda p: abs(p[0]) > 8.3 or abs(p[1]) > 6  # noqa: E731
    W = np.array(box(0, 0, 6.5, 4.2, .2, 5.) + box(14, 12, 2.4, 1.9, .8, 2.8) + [[-20, -15, -3, -18, 1.4], [-20, -15, -22, 4, 1.4], [12, -14, 20, -9, 1.1]], float)
    T, B = [], []
    while len(T) < trunks:
        p = r.uniform(-21, 21, 2); T += [[*p, r.uniform(.08, .28)]] if far(p) and all(np.hypot(p[0] - q[0], p[1] - q[1]) > 1.5 for q in T) else []
    while len(B) < 16:
        p = r.uniform(-21, 21, 2); B += [[*p, r.uniform(.3, 1.), r.uniform(.3, 1.)]] if far(p) else []
    W, T, B = W, np.array(T), np.array(B); W[:, :4] += np.tile(middle, 2); T[:, :2] += middle; B[:, :2] += middle; return W, T, B


def _seen(O, D, lot, u, far=6.6):
    """Where rays from O along D (their ahead part 1) first meet the lot, by distance along the axis; 0 where nothing is met"""
    W, T, B = lot; n = len(O); best = np.full(n, far); a = np.zeros(n); h0 = O[:, 2] - _ground(O[:, 0], O[:, 1]); hit = np.zeros(n, bool)
    for t in np.linspace(.8, far, 11):                     # the ground: down the ray until it is under, then between
        h = O[:, 2] + t * D[:, 2] - _ground(O[:, 0] + t * D[:, 0], O[:, 1] + t * D[:, 1]); new = ~hit & (h < 0); x = a + (t - a) * h0 / np.maximum(h0 - h, 1e-9)
        g = O[:, 2] + x * D[:, 2] - _ground(O[:, 0] + x * D[:, 0], O[:, 1] + x * D[:, 1])
        x = np.where(g < 0, a + (x - a) * h0 / np.maximum(h0 - g, 1e-9), x + (t - x) * g / np.maximum(g - h, 1e-9)); best = np.where(new, x, best); hit |= new
        a = np.where(hit, a, t); h0 = np.where(hit, h0, h)

    def meet(t, ok, top):                                  # a thing met at t where ok: if it is that tall there
        k = np.flatnonzero(ok & (t > .05) & (t < best)); g = _ground(O[k, 0] + t[k] * D[k, 0], O[k, 1] + t[k] * D[k, 1]) if top < 8 else 0
        k = k[O[k, 2] + t[k] * D[k, 2] < g + top] if top < 8 else k; best[k] = t[k]
    with np.errstate(all="ignore"):
        for x0, y0, x1, y1, top in W:
            ex, ey, px, py = x1 - x0, y1 - y0, x0 - O[:, 0], y0 - O[:, 1]; d = D[:, 0] * ey - D[:, 1] * ex; v = (px * D[:, 1] - py * D[:, 0]) / d
            meet((px * ey - py * ex) / d, (v > 0) & (v < 1), top)
        L = D[:, 0] ** 2 + D[:, 1] ** 2
        for k, (x, y, rad, top) in enumerate([(*q, 9.) for q in T] + [tuple(q) for q in B]):
            fx, fy = x - O[:, 0], y - O[:, 1]; b = (fx * D[:, 0] + fy * D[:, 1]) / L; q = b * b - (fx * fx + fy * fy - rad * rad) / L
            q = np.where(q > 0, np.sqrt(np.maximum(q, 0)), -1.); t = b - q + (-.3 * np.log(u) if k >= len(T) else 0); meet(t, (q > 0) & (t < b + q), top)
    return np.where(best < far, best, 0)


def _slow(r, n, dt, sd, tau):
    from scipy.signal import lfilter
    a = math.exp(-dt / tau); return lfilter([1], [1, -a], r.normal(0, sd * math.sqrt(1 - a * a), n), zi=[a * r.normal(0, sd)])[0]


def _walk(d, lot, seed, bend, mins=6., jumps=(), size=1., middle=(0., 0.), wild=.03, own=11., place=(.7, 12., -7.)):
    """One made-up walk's parts in d, as the phone sends them, with onref.json bent as the real ones are: 9 in or so that belong to the
    place and `own` in an axis a stretch. -> t, where it was on the map (n,3), how the session is turned there"""
    r = np.random.default_rng(seed); os.makedirs(d, exist_ok=True); dt = .1; n = int(mins * 60 / dt); t = np.arange(n) * dt; way = 1 if r.uniform() < .5 else -1
    q = r.uniform(0, 6.28) + way * np.cumsum(.75 * dt / 13 * (1 + .0 * t)); R = 13.5 + 5.5 * np.sin(t / r.uniform(28, 45) + r.uniform(0, 6)) + _slow(r, n, dt, 1., 20.)
    X = np.stack([R * np.cos(q), .92 * R * np.sin(q)], 1) + middle; k = np.hanning(41); k /= k.sum()
    X = np.stack([np.convolve(np.pad(X[:, a], 20, "edge"), k, "valid") for a in (0, 1)], 1); v = np.gradient(X, axis=0)
    look = np.unwrap(np.arctan2(v[:, 1], v[:, 0])) + np.convolve(np.pad(_slow(r, n, dt, .6, 3.), 20, "edge"), k, "valid")
    pit = np.radians(-11) + np.convolve(np.pad(_slow(r, n, dt, .2, 2.), 20, "edge"), k, "valid")
    C = np.c_[X, _ground(X[:, 0], X[:, 1]) + 1.45 + _slow(r, n, dt, .05, 6.)]; i = np.arange(0, n, 3)
    u = np.stack(np.meshgrid(((np.arange(13) + .5) / 13 - .5) / 1.54, (.5 - (np.arange(20) + .5) / 20) / .70), -1).reshape(-1, 2); m = len(u); b = np.repeat(i, m)
    u = np.tile(u, (len(i), 1))
    cp, sp_ = np.cos(pit[b]), np.sin(pit[b]); a = cp - u[:, 1] * sp_; D = np.c_[spin(np.c_[a, -u[:, 0]], look[b]), sp_ + u[:, 1] * cp]
    z = _seen(C[b], D, lot, r.uniform(1e-6, 1, len(b)))
    g = z > .4; b, D, z, u = b[g], D[g], z[g], u[g]; dep = z * (1 + _slow(r, n, dt, .005, 1.)[b] + r.normal(0, .008, len(z))) + r.normal(0, .006, len(z))
    w = r.uniform(size=len(z)) < wild; dep[w] *= np.exp(r.normal(0, .35, w.sum()))
    # the phone's own frame: its place and turn wander and come back; it jumps; it has a turn, a zero and a size of its own
    e = np.stack([_slow(r, n, dt, s_ / IN * math.sqrt(100.), 200.) for s_ in (.65, .65, .25)], 1)
    y = np.radians(_slow(r, n, dt, .14 * 5, 50.)) + sum(np.radians(3.) * (t >= j) for j in jumps); st = np.diff(C, axis=0); e[1:, 0] -= np.cumsum(y[1:] * st[:, 1])
    e[1:, 1] += np.cumsum(y[1:] * st[:, 0])
    for j in jumps:
        a = r.uniform(0, 6.28); e[t >= j, :2] += .8 * np.array([math.cos(a), math.sin(a)])
    f = r.uniform(-3, 3); off = np.r_[r.uniform(-15, 15, 2), r.uniform(-1, 1)]; cs = np.c_[spin((C + e)[:, :2], f), (C + e)[:, 2]] / size + off; Ys = y + f
    P = cs[b] + np.c_[spin(D[:, :2], Ys[b]), D[:, 2]] * (dep / size)[:, None]
    # one point a 2 in cube, again only from another place, three times at the most
    k = np.c_[np.floor(P / .05), np.floor(cs[b] / 1.5)].astype(np.int64); k -= k.min(0); q = k.max(0) + 1; vox = (k[:, 0] * q[1] + k[:, 1]) * q[2] + k[:, 2]
    c = (k[:, 3] * q[4] + k[:, 4]) * q[5] + k[:, 5]; _, first = np.unique(vox * (q[3] * q[4] * q[5]) + c, return_index=True); first.sort()
    o = np.argsort(vox[first], kind="stable"); v_ = vox[first][o]; s_ = np.r_[0, np.flatnonzero(np.diff(v_)) + 1]
    rank = np.arange(len(v_)) - np.repeat(s_, np.diff(np.r_[s_, len(v_)])); k = np.sort(first[o[rank < 3]]); P, b = P[k], b[k]
    odo = np.zeros(n); last = cs[0]; h = 0.
    for k in range(1, n):
        q = math.hypot(cs[k, 0] - last[0], cs[k, 1] - last[1])
        if q >= .5:
            h += q; last = cs[k]
        odo[k] = h
    ses = lambda p: np.stack([p[:, 0], p[:, 2], -p[:, 1]], 1); T = np.arange(0, n, 2); yaw = (look + Ys - np.pi / 2) / 2
    quat = np.stack([0 * yaw, np.sin(yaw), 0 * yaw, np.cos(yaw)], 1)      # noqa: E731
    np.c_[t, odo, ses(cs), quat, 0 * t][T].astype("<f4").tofile(f"{d}/track-0000.bin")
    np.c_[t[b] + .25, odo[b], ses(P), np.full(len(P), np.nan)].astype("<f4").tofile(f"{d}/cloud-0000.bin")
    np.tile(np.array([3, 200, 200, 0], "u1"), (len(P), 1)).tofile(f"{d}/labels-0000.bin"); json.dump(dict(walk=os.path.basename(d)[4:]), open(f"{d}/meta.json", "w"))
    true = np.c_[spin(X, place[0]) + place[1:], C[:, 2]]; W = []
    for c in np.arange(0, odo[-1] + 1, 15.):
        k = np.abs(odo - c) < 30; q, s_, _ = rigid(cs[k, :2], true[k, :2] + bend(true[k, :2]), rounds=1); near_ = cs[np.abs(odo - c) < 8, :2].mean(0)
        a = q + math.radians(r.normal(0, 1.)); s_ = spin(near_, q) + s_ - spin(near_, a) + r.normal(0, own / IN, 2)
        W.append(dict(c=float(c), M=dict(theta=a, tx=s_[0], ty=s_[1], s=1.)))
    json.dump(dict(v=1, by="the reference", reachM=30, windows=W, fallback=None), open(f"{d}/onref.json", "w")); return t, true, place[0] - Ys


def _read(j, odo, cs):
    """Places as onref.json's readers have them: the nearest window by the metres walked"""
    c = np.array([w["c"] for w in j["windows"]]); T = np.array([[w["M"][k] for k in ("theta", "tx", "ty", "s")] + [w.get("up") or 0.] for w in j["windows"]])
    i = np.abs(odo[:, None] - c).argmin(1); X = by(T[i, :4], cs); X[:, 2] += T[i, 4]; return X


def _off(files, truth, tracks):
    """How far the walks stand from where they were, one turn and shift for all, inches: every walk's misses"""
    A, B, w = [], [], []
    for i, (j, (t, X, _), (T, odo, cs)) in enumerate(zip(files, truth, tracks)):
        A.append(_read(j, odo, cs)[::5]); B.append(np.stack([np.interp(T, t, X[:, a]) for a in range(3)], 1)[::5]); w.append(np.full(len(A[-1]), i))
    A, B, w = np.concatenate(A), np.concatenate(B), np.concatenate(w); q, d, e = rigid(A[:, :2], B[:, :2], 1 / np.bincount(w)[w], soft=.2); z = A[:, 2] - B[:, 2]
    return [e[w == i] * IN for i in range(len(files))], (z - np.median(z)) * IN


def _track(d):
    a = np.fromfile(f"{d}/track-0000.bin", "<f4").reshape(-1, 10).astype(float); return a[:, 0], a[:, 1], plan(a[:, 2:5])


def _faults(D, W, Z, many, K, truth, tr, old):
    """WHAT WENT WRONG UNTIL 2026-12-23 AND SAID NOTHING, once each. W, Z: four walks with few shapes and 150 photo ties of them; many: 450"""
    quiet = lambda m: None  # noqa: E731
    # a. SIGNS AND SIZES of every row the solve is given, by finite differences: the step's residuals before and after a small move against its slopes
    got = {}
    class Catch(Sums):  # noqa: E306
        def __init__(self, yard, J, w, can):
            got.update(J=sp.vstack([J[0] + J[1], J[2]]).tocsr()); super().__init__(yard, J, w, can)

        def solve(self, b, tol=1e-4):
            return np.zeros_like(b)
    q = Yard(W, K); q.start(); q.hang(Z); q.step(*q.match(.6), .1); at = q.keep(); a, b = q.match(.3); keep_, globals()["Sums"] = Sums, Catch; r = np.random.default_rng(1)
    try:
        res = lambda: (q.step(a, b, .1, 2.), q.res.copy())[1]  # noqa: E731
        res(); J = got["J"]; M = 4 * q.n; nW = len(W); wide = J.shape[1] - M - nW
        for f in range(5):                                 # (across, along, up, turned, size)
            x = np.zeros(J.shape[1]); x[M:M + nW] = r.normal(size=nW) * (f == 4)
            if f < 4:
                x[f:M:4] = r.normal(size=q.n)
            R = []
            for h in (1e-5, -1e-5):
                q.back(at); X = x[:M].reshape(-1, 4); q.C += h * X[:, :3]; q.y += h * X[:, 3]; q.ls += h * x[M:M + nW]; R.append(res())
            d = (R[0] - R[1]) / 2e-5 - J @ x; d = d[len(a):] if f == 3 else d; L = J[:, M + nW:].tocsr()[-len(d):]      # (a pair's facing turns too, which is let go of; the parts' wholes are read afresh each time: a move of theirs is no fault)
            d = d - L @ sl.lsqr(L, d, atol=1e-12, btol=1e-12)[0]; assert wide == 4 * sum(x["m"] >= 6 for x in q.parts) and np.abs(d).max() < 3e-2 * (1 + np.abs(J @ x).max()), (f, np.abs(d).max())
    finally:
        globals()["Sums"] = keep_
    # b. A PART PUT DOWN WRONG AS A WHOLE GETS THERE by six ties: the bend was asked of where it stood before each step, and held it back (33.5 of 34 in were left)
    one = np.flatnonzero((Z["wa"] == 2) != (Z["wb"] == 2)); t_ = np.where(Z["wa"] == 2, Z["ta"], Z["tb"]); six = one[np.argsort(t_[one])][np.linspace(4, len(one) - 5, 6).astype(int)]; q = Yard(W, K); q.start(); q.hang(Z); q.by_photos(); C = q.C.copy(); m = q.w == 2; c = C[m, :2].mean(0)
    k = np.r_[np.setdiff1d(np.arange(len(Z["wa"])), one), six]; q.hang({n: v if n == "walks" else v[k] for n, v in Z.items()}); T = q.T; (X, _, ya), (_, _, yb) = q.end("a"), q.end("b"); j, f = T["jb"], T["fb"][:, None]
    l = X - q.C[j] * (1 - f) - q.C[j + 1] * f; T["lb"] = np.c_[spin(l[:, :2], -yb), l[:, 2]] / np.exp(q.ls)[T["wb"]][:, None]; T["turn"] = wrap(ya - yb)            # (the ties made to say exactly this)
    at = q.keep(); q.C0, q.y0 = q.C.copy(), q.y.copy(); q.by_photos(); C = q.C.copy()                # (where they put it from close by, and where from 3 ft and 3 degrees off)
    q.back(at); q.C[m, :2] = spin(q.C[m, :2] - c, .05) + c + .6; q.y[m] += .05; q.C0, q.y0 = q.C.copy(), q.y.copy(); q.by_photos()
    u, d, _ = rigid(q.C[~m, :2], C[~m, :2], rounds=1); left = np.median(np.linalg.norm(spin(q.C[m, :2], u) + d - C[m, :2], axis=1)) * IN; assert left < 5, left
    # c. A WALK TIED IN ONE PLACE AT ONE TIME swings at its far end: it keeps today's to the last figure, and it is said why. The others are moved
    def without(k, Z=Z):  # noqa: E306
        return {n: v if n == "walks" else v[k] for n, v in Z.items()}
    k = np.ones(len(Z["wa"]), bool); k[one] = np.abs(t_[one] - np.median(t_[one])) < 15; k &= ~((Z["wa"] == 2) & (Z["wb"] == 2)); q, G = together(W, K, quiet, ties=without(k)); x = next(x for x in G["parts"] if x["walk"] == "3")
    assert not x["kept"] and x["why"] and sum(y["kept"] for y in G["parts"]) >= 4 and np.abs(_read(windows(q, 2), *tr[2][1:]) - _read(old[2], *tr[2][1:]))[:, :2].max() < 1e-9, x
    was = os.environ.get("TUNE_OLD"); os.environ["TUNE_OLD"] = "bothsay"          # (d as the rule was before its two witnesses: d2 is what they change)
    # d. THE RULE ITSELF. First: every tie of a walk 4 ft off alike (a row of things all the same) agrees with the others of it, held out or not; nothing upright bears it out
    d = dict(bunches=40, spells=20, places=12, after=4., today=50., after80=7., today80=60., better=1., seen=2., walls=[300, 10.6, 10.2], ground=[900, 1., 1.8], halves=5., halves80=9., sure=1., sure80=1.5, moved=44.)
    for k, w, nearer in ((dict(), "bears that out", False), (dict(walls=[300, 6., 10.2]), "", True), (dict(moved=20.), "", True), (dict(moved=20., halves=31.), "halves", False), (dict(moved=20., sure80=20.), "far from any tie", False), (dict(moved=20., ground=[900, 2.5, 1.8]), "ground", False),
                         (dict(moved=3., after=5., today=4.), "no nearer", False), (dict(moved=9., after=9., today=11., after80=15., today80=18.), "hardly nearer", False), (dict(moved=3., after=3.8, today=4., after80=5., today80=5., halves=3., sure80=1.), "", False), (dict(bunches=4, spells=2, places=1, walls=[20, 1., 9.]), "too little", False), (dict(bunches=5, spells=4, places=3, moved=20.), "", True), (dict(bunches=5, spells=4, places=3, moved=20., better=.8), "too few|hardly nearer", False),
                         (dict(bunches=7, spells=3, places=4, moved=9., walls=[600, 5.8, 8.1]), "too few", False), (dict(bunches=0, moved=9., walls=[600, 4.5, 8.1]), "", True)):
        y, z = unproved(d | k); assert (any(v in y for v in w.split("|")) if w else not y) and z == nearer, (k, y, z)
    # d2. TWO WITNESSES (TUNE_OLD=bothsay turns it off): on, a part they both bring nearer is moved on fewer ties, and one the walls do not is not
    few_ = dict(bunches=17, spells=6, places=3, after=6.1, today=17.6, after80=9., today80=30., better=.88, walls=[4178, 4.6, 6.9], moved=20., halves=9.5, sure80=6.5)
    assert "too few" in unproved(d | few_)[0]; os.environ.pop("TUNE_OLD")
    assert unproved(d | dict(bunches=7, spells=3, places=4, moved=9., walls=[600, 5.8, 8.1])) == ("", True)          # (too few in d)
    for k, w in ((dict(), ""), (dict(walls=[4178, 6.4, 6.9]), "too few"), (dict(places=1), "too few"), (dict(better=.5), "too few"), (dict(halves=17.), "halves"), (dict(sure80=9.), "far from any tie"), (dict(ground=[900, 2.5, 1.8]), "ground")):
        y = unproved(d | few_ | k); assert (w in y[0] if w else y == ("", True)), (k, y)
    os.environ.update({"TUNE_OLD": was} if was is not None else {})
    # e. THE NEXT NIGHTS. Three walks laid together, today's placing of them that night's; a fourth comes. It is moved on to them and they hardly stir, heights and all; then nothing is left to do
    Z = many; three = [0, 1, 3]; g = np.isin(Z["wa"], three) & np.isin(Z["wb"], three); T = without(g, Z); U = []
    for i in range(4):
        d = f"{D}/raw-n{i + 1}"; os.makedirs(d, exist_ok=True); json.dump(old[i], open(f"{d}/onref.json", "w")); U.append(dict(W[i], raw=d))
    q, G = together([U[i] for i in three], K, quiet, ties=T); assert G["believe"], (G["why"], G["parts"]); [json.dump(windows(q, k), open(f"{U[i]['raw']}/onref.json", "w")) for k, i in enumerate(three)]
    was = [_read(json.load(open(f"{x['raw']}/onref.json")), *tr[i][1:]) for i, x in enumerate(U)]; q, G = together(U, K, quiet, ties=Z); now = [windows(q, i) for i in range(4)]; x = [y["kept"] for y in G["parts"]]
    e = [np.median(np.abs(_read(now[i], *tr[i][1:]) - was[i]), 0) * IN for i in three]; f = [np.median(v) for v in _off(now, truth, tr)[0]]; assert G["believe"] and all(x) and np.max(e) < 2.5 and f[2] < 3, (G["why"], G["parts"], e, f)
    [json.dump(now[i], open(f"{U[i]['raw']}/onref.json", "w")) for i in range(4)]; q, G = together(U, K, quiet, ties=Z); assert not G["believe"] and not any(y["kept"] for y in G["parts"]) and "ties" not in G, G["parts"]
    # f. THE FILES at jumps where the phone stood still, a part in and a part out: every window later than the last, a part out today's own to the last figure, no step in height between the two
    d = f"{D}/raw-f"; os.makedirs(d, exist_ok=True); json.dump(old[1], open(f"{d}/onref.json", "w")); od = np.interp(W[1]["t"], [0, 80, 130, 400], [0, 60, 60, 260]); x = dict(W[1], raw=d, odo=od, bounds=np.array([90., 100., 190.]))
    S = {k: v[(W[1]["S"]["t"] < 85) | (W[1]["S"]["t"] > 104)].copy() for k, v in W[1]["S"].items()}; S["part"] = np.searchsorted(x["bounds"], S["t"]); q = Yard([dict(x, S=S), W[0]], K); q.start(); q.first = q.keep(); q.sd = np.ones(q.n); q.C[:, 2] += .8
    for out in ([0, 2], [1, 3], [3]):
        q.on[:4] = True; q.on[out] = False; f = windows(q, 0); c = np.array([w["c"] for w in f["windows"]]); X, Y = _read(f, od, x["cs"]), _read(old[1], od, x["cs"]); part = np.searchsorted(x["bounds"], x["t"]); m = np.isin(part, out) & (np.abs(od - 60) > .2)
        assert (np.diff(c) > 0).all() and (not m.any() or np.abs((X - Y)[m, :2]).max() < 1e-3) and np.abs(np.median(X[:, 2] - x["cs"][:, 2]) - np.median((q.C - q.cs)[:q.parts[4]["o"], 2])) < .5, (out, np.abs((X - Y)[m, :2]).max())
    # f2. THE SAME WALK, HAD IT COME BY ITS PHOTOS (photo_place.py): never laid before, a part that is out has no place at all; laid before in some of it, that stays and the rest of that part has none; and what is in is as ever
    near = lambda f, o: np.array([bool(f["windows"][int(np.abs(np.array([w["c"] for w in f["windows"]]) - v).argmin())].get("none")) for v in o])  # noqa: E731
    for by_, out, held in (("its photos, on the walks that stand", [0, 2], None), ("the walks together", [3], 200.), ("its photos, on the walks that stand", [3], None)):
        put = lambda **more: json.dump(dict(old[1], by=by_, windows=[dict(w, sd=.1, **(dict(none=True) if held and w["c"] > held else {})) for w in old[1]["windows"]], **more), open(f"{d}/onref.json", "w")); part = np.searchsorted(x["bounds"], x["t"]); m = np.isin(part, out); far = np.abs(od - 60) > .2; q.on[:4] = True; q.on[out] = False  # noqa: E731
        put(); plain = windows(q, 0); put(photos=dict(walks=3)); f = windows(q, 0); n = near(f, od); want = m & (od > held + 2 if held else True); sure = far & (np.abs(od - (held or -9)) > 5); k = sure & ~want
        assert (n[sure] == want[sure]).all() and np.abs((_read(f, od, x["cs"]) - _read(plain, od, x["cs"]))[k]).max() < 1e-4 and all("up" not in w and "sd" not in w for w in f["windows"] if w.get("none")), (by_, out, (n != want)[sure].sum())
    # h. TWO WALKS WELL TIED TO ONE ANOTHER AND CARRIED OFF from the rest: each passes by all of its ties together, not walk by walk; and a crowded spell's say has an end
    class Two:  # noqa: E306
        on, parts, lifted = np.ones(3, bool), [dict(w=i) for i in range(3)], [None] * 3
    P = {0: dict(to={1: [30, 3., 10., 2.], 2: [10, 20., 10., 15.]}), 1: dict(to={0: [30, 3., 10., 2.]}), 2: dict(to={0: [10, 20., 10., 15.]})}; assert farther(Two, P)[0] == 2 and farther(Two, {0: P[1] | dict(to={1: P[1]["to"][0]}), 1: P[1], 2: dict()})[0] is None
    q = Yard(W, dict(K, crowd=0.)); q.start(); a, b = q.match(.6); w = q.says(a, b, np.zeros(len(a)), .1)[0]; q.K = dict(K, crowd=2.); w2 = q.says(a, b, np.zeros(len(a)), .1)[0]; assert (w2 <= w * (1 + 1e-9)).all() and w2.sum() < .9 * w.sum()
    # g. NO MORE PATCHES THAN IT CAN CARRY, and a walk that cannot be read has its file
    assert sum(int(x["S"]["use"].sum()) for x in fewer(W, dict(K, most=1.))) < 1200 and fewer(W, K) is W
    json.dump(old[0], open(f"{d}/onref.json", "w")); run(f"{D}/g", [(d, None)], K, say=quiet); assert json.load(open(f"{D}/g/graph-f.json")) == dict(old[0], refused=True)


def _half_laid(D, seed, n, spots, laid=4, new=2, off=2.):
    """A map half laid, as the first lot was on 2026-12-25: `laid` walks where an earlier night put them (right to a slow `off` in an axis, their files as windows() writes them), `new` that no night laid, on the bent
    map; few shapes, and n photo ties in a few round places of 10 ft. -> K, the walks as read, the ties, the truth, the tracks"""
    r = np.random.default_rng(seed); lot = _lot(r); ph = r.uniform(0, 6.28, 4); N = laid + new; size = 1 + np.array([3, -2, 0, 2, -1, 1])[:N] / 1000; raw = [f"{D}/raw-{i + 1}" for i in range(N)]
    bend = lambda p: 24 / IN * np.stack([np.sin(p[:, 0] / 6 + ph[0]) * np.cos(p[:, 1] / 7 + ph[1]), np.sin(p[:, 1] / 6.5 + ph[2]) * np.cos(p[:, 0] / 8 + ph[3])], 1)  # noqa: E731
    K = dict(KNOBS, bend=0., wander=.65, turn=.14, today=15.); truth = [_walk(d, lot, 10 * seed + i, bend, jumps=(260.,) if i in (1, 4) else (), size=size[i]) for i, d in enumerate(raw)]; tr = [_track(d) for d in raw]; W = [read_walk(d, None, K) for d in raw]; g = np.random.default_rng(seed + 99)
    for x in W:
        k = ~x["S"]["up"] | (g.uniform(size=len(x["S"]["t"])) < .12); x["S"] = {a: v[k] for a, v in x["S"].items()}
    at = lambda i, q: (np.array([np.interp(q, truth[i][0], truth[i][1][:, k]) for k in range(3)]), np.array([np.interp(q, tr[i][0], tr[i][2][:, k]) for k in range(3)]), float(np.interp(q, truth[i][0], np.broadcast_to(truth[i][2], len(truth[i][0])))))  # noqa: E731
    A = np.concatenate([x[1][::50, :2] for x in truth]); A = A[g.choice(len(A), spots, replace=False)]; Q = {k: [] for k in ("wa", "wb", "ta", "tb", "Pa", "Pb", "turn", "sd", "today")}
    while len(Q["wa"]) < n:
        i, j = g.choice(N, 2, replace=False); p = g.uniform(5, 350); a = at(i, p)[0]; d = np.linalg.norm(truth[j][1][:, :2] - a[:2], axis=1); u = int(d.argmin())
        if np.linalg.norm(A - a[:2], axis=1).min() > 3 or d[u] > 1.5:
            continue
        for h in range(3):                                 # (three of one spell)
            q = float(truth[j][0][u]); (X, ca, ya), (B, cb, yb) = at(i, p + 1.1 * h), at(j, q); Y = X + np.r_[g.uniform(-2, 2, 2), -1.]; e = np.r_[g.normal(0, 1.2 / IN, 2), g.normal(0, .4 / IN)] + (g.uniform() < .04) * np.r_[g.normal(0, .5, 2), 0]
            for k, v in zip(Q, (i, j, p + 1.1 * h, q, ca + np.r_[spin((Y - X)[:2], -ya), Y[2] - X[2]], cb + np.r_[spin((Y + e - B)[:2], -yb), (Y + e - B)[2]], wrap(ya - yb) + g.normal(0, .01), [1.3 / IN, .7 / IN, .011], .4)):
                Q[k].append(v)
    g = np.random.default_rng(77)
    for i in range(laid):
        T, odo, cs = tr[i]; t, X, th = truth[i]; m = len(T); Y = np.stack([np.interp(T, t, X[:, k]) for k in range(3)], 1) + np.stack([_slow(g, m, .2, q / IN, 60.) for q in (off, off, off / 3)], 1); y = np.interp(T, t, np.broadcast_to(th, len(t))); w = []
        for c in np.arange(0, odo[-1] + 1, 2.):
            k = np.abs(odo - c) <= 1.
            if k.any():
                a = float(np.median(y[k])); d = np.median(Y[k, :2] - spin(cs[k, :2] * size[i], a), 0); w.append(dict(c=float(c), M=dict(theta=float(wrap(a)), tx=float(d[0]), ty=float(d[1]), s=float(size[i])), up=float(np.median(Y[k, 2] - cs[k, 2] * size[i])), t=float(T[k][0]), sd=.05))
        for b in np.interp(W[i]["bounds"][:1], T, odo):    # (its second part was left where the map had it, as that night's file says it)
            w = [v for v in w if v["c"] < b - .2] + [dict(v, up=w[0]["up"], t=0., sd=None) for v in onref(raw[i])["windows"] if v["c"] > b + .2]
        json.dump(dict(v=1, by="the walks together", zero=1234, held=True, reachM=30, windows=w, fallback=None), open(f"{raw[i]}/onref.json", "w"))
    return K, W, {k: np.array(v) for k, v in Q.items()} | dict(walks=np.array([x["id"] for x in W])), truth, tr


def _join_selftest(D):
    """THE WORD join (2026-12-25), on a map half laid as the first lot's was: four walks laid 2 to 3 in right, two never laid 13 to 15 in out, and what is laid cannot be bettered"""
    word = os.environ.get("TUNE_NEW"); quiet = lambda s_: None  # noqa: E731
    K, W, Z, truth, tr = _half_laid(D, 32, 240, 6); K = dict(K, folds=3); began = [onref(x) for x in W]; mid = lambda o: np.array([np.median(e) for e in _off(o, truth, tr)[0]])  # noqa: E731
    put = lambda o: [json.dump(x, open(f"{w['raw']}/onref.json", "w")) for w, x in zip(W, o)]  # noqa: E731

    def night(join, now, ties, log=quiet):
        """One map update: what the walks' files are after it"""
        put(now); os.environ["TUNE_NEW"] = "join" if join else ""; s, F = together(W, K, log, ties=ties)
        if not F["believe"]:
            return now, F, s
        return [a if b.get("out") else b for a, b in zip(now, (windows(s, i) for i in range(len(W))))], F, s

    def high(o):
        """How much too high each walk stands on the map's own zero, its middle, and of the two-part laid walk (the second) each part: inches"""
        Z_ = [(_read(j, odo, cs)[:, 2] - np.interp(T, t, X[:, 2])) * IN for j, (t, X, _), (T, odo, cs) in zip(o, truth, tr)]; b = W[1]["bounds"][0]; T = tr[1][0]; return np.array([np.median(z) for z in Z_]), np.median(Z_[1][T < b]), np.median(Z_[1][T > b])

    def slid(walk, by):
        """The ties, every spot of that walk's seen `by` (east, north, m) further on: a look-alike row of posts beside the right one"""
        Y = {k: v.copy() for k, v in Z.items()}
        for e in "ab":
            m = np.flatnonzero((Z["w" + e] == walk) & (Z["wa"] != Z["wb"])); Y["P" + e][m, :2] += spin(np.tile(by, (len(m), 1)), -np.interp(Z["t" + e][m], truth[walk][0], np.broadcast_to(truth[walk][2], len(truth[walk][0]))))
        return Y
    try:
        # a. THE FAULT: off, nothing moves
        was = mid(began); assert was[:4].max() < 3.5 and was[4:].min() > 12, was
        got, F, _ = night(False, began, Z); assert not F["believe"] and all(x is y for x, y in zip(got, began)) and "stands_in" not in F, (F["believe"], F["why"])
        # (what the proof says of each part's ties to what is LAID, docs/TWIN-TUNING.md 6.87 (18), counted here again by other means: the walk laid in one part only vouches by that part alone, and one no night laid by none)
        cut_ = W[1]["bounds"][0]; first = began[1]["windows"][0]["sd"] is not None; lay = lambda w, t: w < 4 and (w != 1 or (t < cut_) == first); n = 0  # noqa: E731
        for x in F["parts"]:
            i, a, b = int(x["walk"]) - 1, x["at"][0] - .5, x["at"][1] + .5; q = {(Z["t" + e][k] // 10, int(Z["w" + o][k]) + 1) for e, o in ("ab", "ba") for k in np.flatnonzero((Z["w" + e] == i) & (Z["w" + o] != i) & (Z["t" + e] > a) & (Z["t" + e] < b)) if lay(int(Z["w" + o][k]), Z["t" + o][k])}
            if x["proof"]:
                g = x["proof"]["laid"] or dict(bunches=0, spells=0, to=[], today=99.); n += i > 3; assert (g["bunches"], g["spells"], g["to"]) == (len(q), len({v[0] for v in q}), sorted({str(v[1]) for v in q})) and (g["today"] > 8 if i > 3 else 0 < g["today"] < 8), (x["walk"], x["part"], g, q)
        assert n >= 2
        # b. ON: the two come in, what was laid is left to a hair, its file untouched; of the walk laid in one part only, that part's windows are word for word. One zero, and the heights right over it
        said = []; laid, F, s = night(True, began, Z, said.append); now = mid(laid); up = np.percentile(np.abs(_off(laid, truth, tr)[1]), [50, 95])
        assert F["believe"] and now[4:].max() < 4 and np.abs(now[:4] - was[:4]).max() < .5, (F["why"], was, now)
        assert sum(x is y for x, y in zip(laid, began)) >= 3 and all(b in laid[i]["windows"] for i in range(4) for b in began[i]["windows"] if b["sd"] is not None), [x is y for x, y in zip(laid, began)]
        assert {x["zero"] for x in laid} == {1234} and up[0] < 1 and up[1] < 4 and F["share_in"] > SHARE and 0 < F["stands_in"] < F["share_in"], (up, F["share_in"], F.get("stands_in"))
        assert all(x.get("stands") or x["proof"] for x in F["parts"] if x["kept"]) and any("LAID ON THEM" in m for m in said) and max(len(m) for m in said) < 890 and not any(k in " ".join(said) for k in ("theta", "tx", "lng"))
        # (lay-walks.sh shows 700 letters of a line, and a walk's name has 13 figures where these have one)
        q = [len(re.sub(r"\b[1-6](?= (?:part \d|STANDS|is laid|:))", "1" * 13, m)) for m in said if "EARLIER NIGHT LAID" in m or "LAID ON THEM" in m]; assert q and max(q) <= 700, q
        # c. FIVE UPDATES MORE WITH NOTHING NEW (each night's ties a little other): not one file changes
        g = np.random.default_rng(5); n = len(Z["wa"])
        for _ in range(5):
            k = g.uniform(size=n) < .85; Y = {a: v if a == "walks" else v[k].copy() for a, v in Z.items()}; Y["Pb"][:, :2] += g.normal(0, .4 / IN, (int(k.sum()), 2)); q, F, _ = night(True, laid, Y)
            assert all(x is y for x, y in zip(q, laid)), (F["why"], mid(q) - mid(laid))
        # d. A WALK TIED TO A LOOK-ALIKE ROW 4 FT OFF is not laid; the other one is all the same, and nothing that stands moves
        q, F, _ = night(True, began, slid(4, np.array([.8, -.6]) * 48 / IN)); e = mid(q); assert q[4] is began[4] and e[5] < 4 and np.abs(e[:4] - was[:4]).max() < .5, (e, F["why"])
        # e. LAID WRONG ON AN EARLIER NIGHT, 8 in: what stands speaks against it, and it is laid again right
        bad = json.loads(json.dumps(began)); [v["M"].update(tx=v["M"]["tx"] + 6.4 / IN, ty=v["M"]["ty"] - 4.8 / IN) for v in bad[2]["windows"]]
        q, F, _ = night(True, bad, Z); e, b = mid(q), mid(bad); assert b[2] > 4.5 and e[2] < 3 and e[4:].max() < 4 and np.abs(e[[0, 1, 3]] - b[[0, 1, 3]]).max() < 1, (b, e)
        # f. LAID TOO HIGH ON AN EARLIER NIGHT, 5.5 in, and right across the ground: it does not stand, and none is levelled on it (by the 6 in bar it stood, and drew the four others up 3 to 3.5 in, on this lot with ties in more places: the same walks)
        os.makedirs(f"{D}/more"); Z2 = _half_laid(f"{D}/more", 32, 700, 16)[2]; bad = json.loads(json.dumps(began)); [v.update(up=v["up"] + 5.5 / IN) for v in bad[2]["windows"]]; said = []
        q, F, s = night(True, bad, Z2, said.append); e, b = high(q)[0], high(bad)[0]; assert F["believe"] and b[2] > 4.5 and np.abs(np.delete(e, 2)).max() < 1 and mid(q)[4:].max() < 4 and any("against its HEIGHT" in m for m in said), (b, e, F["why"])
        # g. A LAID WALK OF TWO PARTS OVER ANOTHER ZERO, 25 in up, one part of it laid and the other left: the left one goes down with it, for the file says one zero
        bad = json.loads(json.dumps(began)); bad[1]["zero"] = 999; [v.update(up=v["up"] + 25 / IN) for v in bad[1]["windows"]]
        q, F, _ = night(True, bad, Z); (_, a0, a1), (_, b0, b1) = high(bad), high(q); assert q[1] is not bad[1] and q[1]["zero"] == 1234 and abs(b0) < 1 and abs((b1 - b0) - (a1 - a0)) < 1 and a1 > 20, (a0, a1, b0, b1, F["why"])
        # (and an answer whose held-out ties stand worse in height than today is not taken)
        F = dict(share_in=1.); s.would_up = (3., 1., 99); assert any("height" in x for x in doubts(s, F, [], [])); s.would_up = (2., 1., 99); assert not doubts(s, F, [], []); s.would_up = None; assert not doubts(s, F, [], [])
    finally:
        put(began); os.environ.pop("TUNE_NEW", None) if word is None else os.environ.update(TUNE_NEW=word)
    return was, now


def _came_selftest(D):
    """A WALK THAT CAME BY ITS PHOTOS AND WAS BENT BY THEM (the word bends, 2026-12-27; came), beside four that stand, on _join_selftest's lot: the start is so near that no solve betters it. -> how far out it started and ends, inches"""
    word_ = os.environ.get("TUNE_NEW"); K, W, Z, truth, tr = _half_laid(D, 32, 240, 6); K = dict(K, folds=3); size, way = 1 - 1 / 1000, np.array([.8, -.6]); T, odo, cs = tr[4]; t, X, th = truth[4]; quiet = lambda s_: None  # noqa: E731

    def night(words, off, push, ties):
        g = np.random.default_rng(3); Y = np.stack([np.interp(T, t, X[:, k]) for k in (0, 1)], 1) + np.stack([_slow(g, len(T), .2, off / IN, 60.) for _ in "xy"], 1) + way * push / IN; y = np.interp(T, t, np.broadcast_to(th, len(t))); w = []
        for c in np.arange(0, odo[-1] + 1, 4.):
            k = np.abs(odo - c) <= 2.
            if k.any():
                a = float(np.median(y[k])); d = np.median(Y[k] - spin(cs[k, :2] * size, a), 0); w.append(dict(c=float(c), M=dict(theta=float(wrap(a)), tx=float(d[0]), ty=float(d[1]), s=size), t=float(T[k][0]), sd=.2))
        json.dump(dict(v=1, by=CAME, corners="not used", worstM=.4, photos=dict(bunches=40, bends=True), windows=w, fallback=None), open(f"{W[4]['raw']}/onref.json", "w")); os.environ["TUNE_NEW"] = words; s, F = together(W, K, quiet, ties=ties); f = windows(s, 4)
        laid = F["believe"] and not f.get("out"); e = [float(np.median(np.linalg.norm(_read(o, odo, cs)[:, :2] - np.stack([np.interp(T, t, X[:, k]) for k in (0, 1)], 1), axis=1))) * IN for o in (onref(W[4]), f)]; return laid, e[0], e[1], f

    try:
        a = night("join", 1.5, 0., Z); assert not a[0], a[:3]                          # (the fault: no nearer than it began, so the walk found best has no place)
        b = night("join bends", 1.5, 0., Z); assert b[0] and b[2] < 3 and b[3]["zero"] == 1234 and all("up" in w for w in b[3]["windows"]), b[:3]
        assert not night("join bends", 1.5, 60., Z)[0]                                 # (5 ft wrong by its photos, and its ties of tonight say so)
        Y = {k: v.copy() for k, v in Z.items()}                                        # (2.5 ft wrong, and every photo tie agrees with it, a look-alike row: the shapes say another)
        for e in "ab":
            m = np.flatnonzero((Z["w" + e] == 4) & (Z["wa"] != Z["wb"])); Y["P" + e][m, :2] -= spin(np.tile(way * 30 / IN, (len(m), 1)), -np.interp(Z["t" + e][m], t, np.broadcast_to(th, len(t))))
        assert not night("join bends", 1.5, 30., Y)[0]
    finally:
        os.environ.pop("TUNE_NEW", None) if word_ is None else os.environ.update(TUNE_NEW=word_)
    return b[1], b[2]


def selftest():
    import tempfile
    t0 = time.time(); K = dict(KNOBS, folds=3); r = np.random.default_rng(4); lot = _lot(r); ph = r.uniform(0, 6.28, 4); quiet = lambda s: None  # noqa: E731
    bend = lambda p: 24 / IN * np.stack([np.sin(p[:, 0] / 6 + ph[0]) * np.cos(p[:, 1] / 7 + ph[1]), np.sin(p[:, 1] / 6.5 + ph[2]) * np.cos(p[:, 0] / 8 + ph[3])], 1)  # noqa: E731
    with tempfile.TemporaryDirectory() as D:
        raw = [f"{D}/raw-{i}" for i in (1, 2, 3, 4)]
        truth = [_walk(d, lot, 20 + i, bend, jumps=(190.,) if i == 1 else (), size=(1.004, .997, 1., 1.002)[i]) for i, d in enumerate(raw)]; tr = [_track(d) for d in raw]
        load_ = lambda d, f: json.load(open(f"{d}/{f}"))      # noqa: E731
        # 1. THE WHOLE WAY by the command's own road: the start stands about as far off as the real one does, the answer within 3 in
        said = []; run(f"{D}/a", [(d, None) for d in raw], K, say=said.append); F = load_(f"{D}/a", "graph.json"); old = [load_(d, "onref.json") for d in raw]
        assert all(x["at"][1] - x["at"][0] > 5 and abs(x["at"][1] - x["at"][0] - x["seconds"]) < .52 for x in F["parts"]) and all(x["at"][1] <= y["at"][0] for x, y in zip(F["parts"][:-1], F["parts"][1:]) if x["walk"] == y["walk"]), [x["at"] for x in F["parts"]]
        new = [load_(f"{D}/a", f"graph-{i}.json") for i in (1, 2, 3, 4)]
        a, b = _off(old, truth, tr), _off(new, truth, tr); was, now = np.median(np.concatenate(a[0])), np.median(np.concatenate(b[0]))
        assert 10 < was < 18 and now < 4 and max(np.median(e) for e in b[0]) < 5 and np.percentile(np.concatenate(b[0]), 95) < 9 and np.median(np.abs(b[1])) < 1, (was, now, [np.median(e) for e in b[0]])
        assert F["believe"] and said[-2].startswith("BELIEVE IT") and all(x["kept"] for x in F["parts"]) and F["held_out_upright"]["after"][0] < .5 * F["held_out_upright"]["maps"][0], (F["why"], said[-2])
        assert max(len(s_) for s_ in said) < 890 and not any(k in " ".join(said) for k in ("theta", "tx", "lng"))
        print(f"  1. the start {was:.1f} in off in the middle, laid together {now:.1f}, on one in twenty {np.percentile(np.concatenate(b[0]), 95):.1f}; height {np.median(np.abs(b[1])):.1f}; {time.time() - t0:.0f} s", flush=True)
        # what it wrote is read alike by the readers there are
        at = on_map(raw[0]); os.replace(f"{raw[0]}/onref.json", f"{D}/keep.json"); json.dump(new[0], open(f"{raw[0]}/onref.json", "w")); at = on_map(raw[0])
        X = _read(new[0], tr[0][1], tr[0][2]); c = tr[0][2]
        assert all(np.hypot(*((at(float(tr[0][1][i])) @ np.r_[c[i, 0], c[i, 2], -c[i, 1], 1])[[0, 2]] * [1, -1] - X[i, :2])) < 1e-6 for i in range(0, len(c), 97))
        os.replace(f"{D}/keep.json", f"{raw[0]}/onref.json")
        # A JUMP IS NOT SMEARED: two windows at it, and the walk right on either side of it
        T, odo, cs = tr[1]; X = _read(new[1], odo, cs); Y = np.stack([np.interp(T, truth[1][0], truth[1][1][:, k]) for k in range(3)], 1); q, d, e = rigid(X[:, :2], Y[:, :2])
        near_ = np.abs(T - 190) < 4
        assert next(x for x in F["parts"] if x["walk"] == "2" and x["part"] == 2) and e[near_].max() * IN < 10 and np.linalg.norm(np.diff(X, axis=0)[:, :2], axis=1).max() < .5 and np.linalg.norm(np.diff(cs, axis=0)[:, :2], axis=1).max() > .6, (e[near_].max() * IN,)
        W = [read_walk(d, None, K) for d in raw]; solve = lambda W_, log=quiet, **k: together(W_, dict(K, **k), log, checks=False)  # noqa: E731
        def files(s, W_):
            return [windows(s, i) for i in range(len(W_))]
        s, G = solve(W); base = files(s, W); e0 = np.median(np.concatenate(_off(base, truth, tr)[0]))
        # 2. A WALK PUT DOWN 5 FT AND 5 DEGREES WRONG finds its place, or is left out and said to be
        j = load_(raw[2], "onref.json"); m = tr[2][2][:, :2].mean(0)
        for far_, deg in ((5., 5.), (16., 25.)):
            for w in j["windows"]:
                q = w["M"]["theta"] + math.radians(deg)
                w["M"].update(tx=w["M"]["tx"] + spin(m, w["M"]["theta"])[0] - spin(m, q)[0] + .8 * far_ / FT, ty=w["M"]["ty"] + spin(m, w["M"]["theta"])[1] - spin(m, q)[1] - .6 * far_ / FT, theta=q)
            json.dump(j, open(f"{D}/wrong.json", "w")); d = f"{D}/raw-w"; os.makedirs(d, exist_ok=True)
            [open(f"{d}/{f}", "wb").write(open(f"{raw[2]}/{f}", "rb").read()) for f in ("track-0000.bin", "cloud-0000.bin", "labels-0000.bin")]
            json.dump(j, open(f"{d}/onref.json", "w")); V = W[:2] + [read_walk(d, None, K)] + W[3:]
            log = []; s, G = solve(V, log.append); x = next(x for x in G["parts"] if x["walk"] == "w")
            e = _off([f for i, f in enumerate(files(s, V)) if x["kept"] or i != 2], [f for i, f in enumerate(truth) if x["kept"] or i != 2], [f for i, f in enumerate(tr) if x["kept"] or i != 2])[0]
            assert np.median(np.concatenate(e)) < 4.2 and (x["kept"] or any("OUT" in q for q in log)) and (far_ > 6 or x["kept"]), (far_, x, [np.median(q) for q in e])
            print(f"  2. a walk put down {far_:.0f} ft and {deg:.0f} deg wrong: {'found its place' if x['kept'] else 'left out, and said'}; the rest {np.median(np.concatenate(e)):.1f} in", flush=True)
            j = load_(raw[2], "onref.json")
        # a map with one walk so far: it is laid on itself wherever it came by again
        s, G = solve(W[:1]); e = _off([windows(s, 0)], truth[:1], tr[:1])[0][0]; e1 = _off(old[:1], truth[:1], tr[:1])[0][0]
        assert np.median(e) < .75 * np.median(e1), (np.median(e1), np.median(e))
        # 3. THE SAME WALK TWICE, rightly placed: nothing pulls it
        d = f"{D}/raw-5"; _walk(d, lot, 31, lambda p: 0 * p, own=0.); x5 = read_walk(d, None, K); s, G = solve([x5, dict(x5, id="5b")])
        f5 = [windows(s, 0), windows(s, 1)]; T5 = _track(d); A, B = _read(f5[0], *T5[1:]), _read(f5[1], *T5[1:])
        assert np.abs(A - B).max() * IN < .5 and all(x["kept"] for x in G["parts"]), np.abs(A - B).max() * IN
        # 4. A WALK THAT MEETS NO OTHER keeps today's placing to the last figure, and it is said; the others are none the worse
        d = f"{D}/raw-9"; far_ = (150., 40.); _walk(d, _lot(np.random.default_rng(9), middle=far_), 41, bend, middle=far_); V = W[:2] + [read_walk(d, None, K)]; log = []
        s, G = solve(V, log.append); x = next(x for x in G["parts"] if x["walk"] == "9"); o9 = load_(d, "onref.json"); T9 = _track(d)
        assert not x["kept"] and x["why"] == "thin" and any("9 part 1" in q and "OUT (thin)" in q for q in log) and np.abs(_read(o9, *T9[1:]) - _read(windows(s, 2), *T9[1:]))[:, :2].max() < 1e-9, (x, log)
        e = _off(files(s, V)[:2], truth[:2], tr[:2])[0]; assert np.median(np.concatenate(e)) < 4.5, [np.median(q) for q in e]
        # 5. WRONG TIES: a tenth of all the upright things moved 4 to 16 in, each bunch its own way
        V = []; r = np.random.default_rng(8)
        for x in W:
            S = {k: v.copy() for k, v in x["S"].items()}; k = np.floor(S["P"][:, 0] / 3) * 1000 + np.floor(S["P"][:, 1] / 3) + 1e6 * np.floor(S["t"] / 20)
            u, i = np.unique(k, return_inverse=True); a = r.uniform(0, 6.28, len(u)); g = (r.uniform(size=len(u)) < .1) * r.uniform(4, 16, len(u)) / IN
            S["P"][S["up"], :2] += (np.stack([np.cos(a), np.sin(a)], 1) * g[:, None])[i.ravel()][S["up"]]; V.append(dict(x, S=S))
        s, G = solve(V); e = np.median(np.concatenate(_off(files(s, V), truth, tr)[0])); assert e < e0 + .6, (e0, e)
        print(f"  5. a tenth of the ties wrong: {e0:.1f} -> {e:.1f} in; {time.time() - t0:.0f} s", flush=True)
        # 6. NOT BELIEVED: what the map's update would read is today's placing, and what was solved lies beside it under another name
        said = []; run(f"{D}/n", [(raw[0], None), (f"{D}/raw-9", "-")], K, say=said.append)
        assert said[-2].startswith("DO NOT BELIEVE IT") and load_(f"{D}/n", "graph-1.json") == dict(old[0], refused=True) and not os.path.exists(f"{D}/n/refused-1.json"), said[-2]
        keep_, globals()["doubts"] = doubts, lambda *a: ["made to say so"]
        try:
            said = []; run(f"{D}/r", [(d, None) for d in raw], dict(K, folds=2), say=said.append)
        finally:
            globals()["doubts"] = keep_
        assert "made to say so" in said[-2] and load_(f"{D}/r", "graph-1.json") == dict(old[0], refused=True) and load_(f"{D}/r", "refused-1.json")["believed"] is False and len(load_(f"{D}/r", "refused-1.json")["windows"]) > 40
        assert all(math.isfinite(v) for f in ("graph-1.json", "graph-2.json") for w in load_(f"{D}/a", f)["windows"] for v in (*w["M"].values(), w["c"], w["up"], w["sd"]))
        # 7. THE PHOTOS' TIES: with most of the shapes gone the walks hold together by them, a wrong one in ten outvoted; and they say what was held out
        rng = np.random.default_rng(7); Q = {k: [] for k in ("wa", "wb", "ta", "tb", "Pa", "Pb", "turn", "sd", "today")}
        def at_(i, q):                                     # noqa: E306  (a walk's moment: its place on the map, its place in its session, its turn)
            t, X, th = truth[i]; T, _, cs = tr[i]; return (np.array([np.interp(q, t, X[:, k]) for k in range(3)]), np.array([np.interp(q, T, cs[:, k]) for k in range(3)]), float(np.interp(q, t, np.broadcast_to(th, len(t)))))
        def ties_(n):                                      # noqa: E306
            while len(Q["wa"]) < n:
                i, j = rng.choice(4, 2, replace=False); p_ = rng.uniform(5, 350); g = np.linalg.norm(truth[j][1][:, :2] - at_(i, p_)[0][:2], axis=1); u = int(g.argmin())
                if g[u] > 1.5:
                    continue
                q_ = float(truth[j][0][u]); (A, ca, ya), (B, cb, yb) = at_(i, p_), at_(j, q_); X = A + np.r_[rng.uniform(-2, 2, 2), -1.]; bad = rng.uniform() < .1; e = np.r_[rng.normal(0, 1 / IN, 2), rng.normal(0, .4 / IN)] + bad * np.r_[rng.normal(0, .6, 2), 0]
                Q["wa"].append(i); Q["wb"].append(j); Q["ta"].append(p_); Q["tb"].append(q_); Q["turn"].append(wrap(ya - yb) + rng.normal(0, .004)); Q["sd"].append([1 / IN, .4 / IN, .005]); Q["today"].append(.4)
                Q["Pa"].append(ca + np.r_[spin((X - A)[:2], -ya), X[2] - A[2]]); Q["Pb"].append(cb + np.r_[spin((X + e - B)[:2], -yb), (X + e - B)[2]])
            return {k: np.array(v) for k, v in Q.items()} | dict(walks=np.array(["1", "2", "3", "4"]))
        Z = ties_(150); V = []
        for x in W:
            S = {k: v.copy() for k, v in x["S"].items()}; k = ~S["up"] | (rng.uniform(size=len(S["t"])) < .06); V.append(dict(x, S={n: v[k] for n, v in S.items()}))
        s0, _ = solve(V); s, G = together(V, K, quiet, ties=Z); e1, e2 = (np.median(np.concatenate(_off(files(q, V), truth, tr)[0])) for q in (s0, s)); H = G["held_out_photos"]
        assert e2 < 3 and e2 < .7 * e1 and H["after"][0] < .5 * H["maps"][0] and all(x["kept"] for x in G["parts"]) and G["believe"], (e1, e2, H, G["why"], G["parts"])
        print(f"  7. most shapes gone, by 150 photo ties: {e1:.1f} -> {e2:.1f} in; ties held out {H['maps'][0]:.1f} -> {H['after'][0]:.1f} in; {time.time() - t0:.0f} s", flush=True)
        _faults(D, V, Z, ties_(450), K, truth, tr, old); print(f"  8. the faults of 2026-12-23, each by itself; {time.time() - t0:.0f} s", flush=True)
        # 9. TIES NEAR THE BEGINNING ONLY: past them the path is held loosely to today's map, and is no worse than that; where the ties are it is as good as without
        Z = ties_(900); g = (Z["ta"] < 130) & (Z["tb"] < 130); Y = {k: v[g] if k != "walks" else v for k, v in Z.items()}; bare = [dict(x, S={n: v[~x["S"]["up"]] for n, v in x["S"].items()}) for x in V]; loose = dict(K, bend=0., wander=.65, turn=.14); E9 = {}
        for q in (0., 15.):
            y = Yard(bare, dict(loose, today=q)); y.start(); assert y.hang(Y) > 50; y.by_photos(); e = np.full(y.n, np.nan)
            for i in range(4):
                t, X, _ = truth[i]; m = y.w == i; e[m] = np.linalg.norm(y.C[m, :2] - np.stack([np.interp(y.t[m], t, X[:, c]) for c in (0, 1)], 1), axis=1) * IN
            E9[q] = [float(np.percentile(e[m], 80)) for m in (y.t < 120, y.t > 220)]
        now9 = float(np.nanpercentile(np.concatenate([np.linalg.norm(y.now[y.w == i, :2] - np.stack([np.interp(y.t[y.w == i], truth[i][0], truth[i][1][:, c]) for c in (0, 1)], 1), axis=1)[y.t[y.w == i] > 220] * IN for i in range(4)]), 80))
        print(f"  9. ties near the beginning only, 80% off there and past them: {E9[0.][0]:.1f} and {E9[0.][1]:.1f} in, held loosely to today {E9[15.][0]:.1f} and {E9[15.][1]:.1f} (today's own {now9:.1f}); {time.time() - t0:.0f} s", flush=True)
        assert E9[15.][1] < E9[0.][1] and E9[15.][1] < 1.15 * now9 and E9[15.][0] < E9[0.][0] + 1.5, (E9, now9)
    with tempfile.TemporaryDirectory() as D:
        a, b = _join_selftest(D); print(f"  10. the word join: a map half laid, two walks {a[4]:.1f} and {a[5]:.1f} in off come to {b[4]:.1f} and {b[5]:.1f}, what was laid stands at {b[:4].max():.1f} and better; {time.time() - t0:.0f} s", flush=True)
    with tempfile.TemporaryDirectory() as D:
        a, b = _came_selftest(D); print(f"  11. the word bends: a walk put by its photos {a:.1f} in off is laid, {b:.1f} in off, and not without the word; one 5 ft wrong, or one 2.5 ft wrong that all its ties agree with, is not; {time.time() - t0:.0f} s", flush=True)
    print("walk_graph: ok")


if __name__ == "__main__":
    sys.exit(main() or 0)
