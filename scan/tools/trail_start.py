#!/usr/bin/env python3
"""THE WALKS LAID TOGETHER WITH NO ROOF CORNER MARKED (core session, 2026-12-25; docs/TWIN-TUNING.md 6.72; the bench alone, word new=bytrail).

Every walk is placed today by the corners its owner marked, or by a reference made of walks that were. Here nothing of that may be read. Each walk
starts from the phone's own Street View trail (live.json geoTrail: degrees, and which way the session's axes point, about once a second; 4 to 16 ft
and 4 degrees out a walk, docs/TWIN-TUNING.md), its photos are compared over that far a reach (photo_ties.py --wide 1), and what the ties say of each
walk AS A WHOLE is put to a vote here. Only then does the usual laying (lay-walks.sh) take it up, with ties found afresh from there. It cannot start
from the trails themselves: it holds every moment to within 15 in of its start and throws out ties that say 8 ft.

  trail_start.py blind <walk folder>...                 all that a corner had a hand in is taken out of the folder: only a list of kinds of file stays,
                                                        and of live.json only the trail
  trail_start.py check [--placed] <walk folder>...      exit 1 when any of it is there, or a placing that is not by the trail (--placed: nor one the photos have not borne out)
  trail_start.py start <plan out> <frame.json> <walk folder>...        each walk (each stretch of it between two losses of its place) by its own trail;
                                                        the first good walk is the frame, written to frame.json: IN DEGREES, never kept or printed
  trail_start.py place <plan out> <starts plan> <ties.npz[,second.npz]> <walk folder>...      by the photos' vote; what cannot be placed has no onref.json
  trail_start.py keptback <found.npz> <back.npz> <plan out> <starts plan> <ties.npz[,second.npz]> <control's back.npz, or -> <walk folder>...      the same without the ties of the tiles
                                                        kept back to judge by. With a control: the SPOTS it was kept back are kept back here, whichever way each was placed
  trail_start.py judge [--by-stretch] <folder> <name it is judged by> <name,name> <walk>...     <folder>/plan-<name>/<walk>/onref.json, <folder>/raw-<walk>
  trail_start.py kept <out.npz> <control's back.npz> <folder> <the control's name,this one's> <an earlier share's out.npz, or -> <walk>...      the two by the ties neither saw
  trail_start.py --selftest

A plan is <plan>/<walk>/onref.json; start and place put it in the walk's folder too. NOBODY IS PLACED BY SHAPE (closed, 6.69), nor by the lidar.
A walk is REFUSED, and said to be, when: too few of its ties say one thing; as many as half say another; or the photos put it over 30 ft, or 20
degrees, from its own trail (two witnesses that far apart: neither is taken).
THE SECOND LOOK (second_look.py; 2026-12-26, a new rule, the bench word secondlook, off): what this refuses is looked for among the photos of those that stand. Its file of ties beside
the first's (ties.npz,second.npz) is all there is of it here.
The log: counts, feet, inches, degrees of turn between two placings. Nothing of where, nor which way.
"""
import glob
import json
import math
import os
import re
import shutil
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tune_lag as TL  # noqa: E402  (first: it holds numpy to one thread a process)
import numpy as np  # noqa: E402
import tie_plans as PL  # noqa: E402
import ties_back as TB  # noqa: E402
import tune_place as TP  # noqa: E402
import walk_graph as WG  # noqa: E402
from tune_prep import on_map  # noqa: E402

IN, FT = 39.3701, 3.28084
TRAIL, PHOTOS, LAID = "the phone's own trail", WG.VOTE, "the walks together"
# WHAT A WALK KEEPS WHEN THE CORNERS ARE HIDDEN: a list of what may stay, so that a file nobody thought of goes. (view.json and start.json hold the cut of the walk's
# start, which is when every corner had been marked; onref-*.json, fit.json, summary.json a placing; the map's name in meta.json is no use to anyone here)
STAYS = r"(track|cloud|labels|weak|weaklabels|near|feet|pts)-\d+\.\w+|keys-\d+\.json|key-[\w-]+\.\w+|grids-mended\.json|refused\.txt|meta\.json|live\.json"
OF_TRAIL = ("lat", "lng", "hacc", "yawAcc", "eus", "theta", "phone", "y", "odo")     # (not `at`: metres from a map's middle, and two saves of one lot have two)
HACC, YAW, READINGS = 10., 20., 10              # a reading worth having (reference-build.mjs), and how many of them a walk must have, and a stretch to have its own
STEP = 15.                                      # m walked between the windows written
FAR = {TRAIL: 5., PHOTOS: 1.75}                 # m: how far out such a walk may be, said in its file (worstM): 16 ft by the trail; laid whole by the vote, 69 in, the 95th on the first lot (below). With
                                                # nothing said, surfaces.py took it to be exact, and in place for its walls and its ground (the corners' own bar there is 0.3 m)
TOL, TURN = 1.2, 7.                             # m, degrees: a tie agrees with a placing of the whole stretch. (Two walks each laid WHOLE by their ties stood 10 / 23 / 32 in apart on
                                                # the second lot and 23 / 46 / 69 on the first, 6.72's runs: a path bends, and nothing here bends it back; that is the laying's work)
BUNCHES, SPELLS, THING = 4, 3, 4.5              # so many bunches (10 s of one walk with 10 s of another) from so many spells of its own, over more than one thing 15 ft wide
AGAINST = 2.                                    # m: and it speaks against one from so far off (or twice the turn)
OTHER = .5                                      # another place, 6 ft or 12 degrees off, may have less than this share of the winner's bunches
MIND, APART = .5, .76                           # m: 20 in and 2.5 ft, see minds
NEAR_KEPT = 1.                                  # m: a tie so near one of the control's kept-back ones, in one walk's own session, is kept back here too. (On made-up walks: a quarter
                                                # of the ties, as its tiles take, and as far from the nearest tie the laying does see, 5 to 6 ft in the middle; 2.75 m, half a tile, took over half)
WRONG, ENOUGH = .914, 60                        # m: a walk's middle this far off is a walk laid wrong; so many kept-back ties, or nothing is told by them
NO_SPOT = 2.44                                  # m, 8 ft: the same where the control itself left a stretch as the corners had it (2026-12-26, with secondlook, a new rule). Such a place is no yardstick for inches, but it is one for yards: the worst two such
                                                # stretches of the first lot stood 64 in apart (6.70), and what the vote placed there 51 in at most in the middle (bt1k2)
TRAIL_M, TRAIL_DEG = 9.14, 20.                  # the farthest a walk may lie from its own trail, all the walks' trails laid on the whole by one move
spin, wrap = WG.spin, WG.wrap


def say(s):
    print(s[:880], flush=True)


def name(d):
    return os.path.basename(os.path.normpath(d)).split("-")[-1]


def load(f):
    try:
        return json.load(open(f))
    except (OSError, ValueError):
        return None


# ---------------------------------------------------------------- the corners hidden

def blind(d):
    if not glob.glob(os.path.join(d, "track-*.bin")) and not os.path.exists(os.path.join(d, "live.json")):
        raise SystemExit(f"{name(d)}: not a walk's folder")
    for f in os.listdir(d):
        if not re.fullmatch(STAYS, f):
            p = os.path.join(d, f); shutil.rmtree(p) if os.path.isdir(p) and not os.path.islink(p) else os.remove(p)
    L, M = load(os.path.join(d, "live.json")) or {}, load(os.path.join(d, "meta.json")) or {}
    json.dump(dict(geoTrail=[{k: g[k] for k in OF_TRAIL if k in g} for g in L.get("geoTrail") or []]), open(os.path.join(d, "live.json"), "w"))
    json.dump({k: M[k] for k in ("engine", "walk") if k in M}, open(os.path.join(d, "meta.json"), "w"))


def check(dirs, placed=False):
    """-> what still holds a corner or a placing made of them (a list of lines, no walk's places). placed: nor may a walk still stand at its raw trail, 4 to 16 ft out"""
    bad = []
    for d in dirs:
        for f in sorted(os.listdir(d)):
            if f in ("onref.json", "onref-map.json", "onref-laid.json"):
                o = load(os.path.join(d, f)) or {}
                if o.get("by") not in (TRAIL, PHOTOS, LAID) or o.get("fallback") or o.get("n") or o.get("closing"):
                    bad.append(f"{name(d)}: {f} is a placing by corners or by a reference made of them")
                elif placed and o.get("by") == TRAIL:
                    bad.append(f"{name(d)}: {f} is the raw trail's, not borne out by any photo")
            elif not re.fullmatch(STAYS, f):
                bad.append(f"{name(d)}: {re.sub('[^a-z.-]', '', f)[:30]} may hold what a corner had a hand in")
        L = load(os.path.join(d, "live.json"))
        if L is None or set(L) - {"geoTrail"} or any(set(g) - set(OF_TRAIL) for g in L["geoTrail"]):
            bad.append(f"{name(d)}: live.json holds more than the trail")
        if set(load(os.path.join(d, "meta.json")) or {}) - {"engine", "walk"}:
            bad.append(f"{name(d)}: meta.json holds more than the kind of walk")
        # and the reader itself: with no onref.json it lays a walk by its corners' marks and says nothing of it (tune_prep.on_map)
        if not os.path.exists(os.path.join(d, "onref.json")) and on_map(d) is not None:
            bad.append(f"{name(d)}: a walk with no placing is still given one")
    return bad


# ---------------------------------------------------------------- a walk's path, in the stretches the phone never lost itself in

def path(d):
    """-> dict: t, odo, cs (n,2) session plan, R, bounds (s), part (n,), the metres each stretch begins and ends at, its seconds"""
    tr, broken, _, _ = TP.read_path(d)
    if len(tr.t) < 50:
        raise ValueError("no track")
    i = np.flatnonzero(broken); b = (tr.t[i - 1] + tr.t[i]) / 2; part = np.searchsorted(b, tr.t); odo = PL.odo_at(d, tr.t); n = len(b) + 1; m = [part == k for k in range(n)]
    return dict(id=name(d), dir=d, t=tr.t, C=tr.C, cs=WG.plan(tr.C)[:, :2], odo=odo, R=tr.R, bounds=b, part=part, n=n, span=[(odo[x][0], odo[x][-1]) if x.any() else None for x in m], secs=np.array([np.ptp(tr.t[x]) if x.any() else 0. for x in m]))


def read(d):
    """-> its path, or None: one walk that cannot be read is left out and the others go on"""
    try:
        return path(d)
    except (ValueError, IndexError, TypeError, OSError, KeyError):
        return None


def windows(W, M, by):
    """M: a stretch's (theta, tx, ty, s), or None -> onref.json. Two windows at each end of a stretch's metres, so that the nearest is always its own"""
    out = []
    for k, m in enumerate(M):
        if W["span"][k] is None:
            continue
        a, b = W["span"][k]; c = np.unique(np.round(np.r_[a, np.arange(a + STEP / 2, b, STEP), b], 3)); w = dict(M=dict(zip(("theta", "tx", "ty", "s"), (round(float(v), 5) for v in m)))) if m is not None else dict(M=dict(theta=0., tx=0., ty=0., s=1.), none=True)
        if out and c[0] <= out[-1]["c"] + .02:              # (a loss of place that added nothing to the metres)
            c[0] = out[-1]["c"] + .1; c = np.maximum.accumulate(c)
        out += [dict(c=round(float(x), 3), **w) for x in np.unique(c)]
    return dict(v=1, by=by, reachM=30, windows=out, fallback=None, n=0, worstM=FAR.get(by), closing=None)


def put_down(plan, d, o):
    """One walk's placing, in the plan and in its folder; None: in neither"""
    for f in (os.path.join(plan, name(d), "onref.json"), os.path.join(d, "onref.json")):
        if o is None:
            if os.path.exists(f):
                os.remove(f)
            continue
        os.makedirs(os.path.dirname(f), exist_ok=True); json.dump(o, open(f, "w"))


# ---------------------------------------------------------------- 1. each walk by its own trail

def turned(g, W):
    """Which way the session's axes point, by one reading: as the page worked it out, else from the two senses of the same camera (lib/geo.js geoReading)"""
    if isinstance(g.get("theta"), (int, float)):
        return float(g["theta"])
    e = g.get("eus")
    if not e or len(e) != 4 or g.get("y") is None:
        return math.nan
    p = np.array([g["phone"][0], g["y"], -g["phone"][1]]); far = np.linalg.norm(W["C"] - p, axis=1) + (1e3 * (np.abs(W["odo"] - g["odo"]) > 3) if g.get("odo") is not None else 0); i = int(far.argmin())
    if far[i] > .3:
        return math.nan
    R = TL.of_quat(np.array([e], float))[0] @ W["R"][i].T; return math.atan2(-R[2, 0], R[0, 0])


def middle_turn(q, w):
    """The middle of some turns, those surer of themselves counting for more"""
    m = math.atan2((w * np.sin(q)).sum(), (w * np.cos(q)).sum()); e = wrap(q - m); o = np.argsort(e); c = np.cumsum(w[o]); return m + float(e[o][np.searchsorted(c, c[-1] / 2)])


def by_trail(W, G, frame):
    """readings G -> one stretch's or walk's (theta, tx, ty, 1), how far they lie from it"""
    A = np.array([[math.radians(g["lng"] - frame["lng"]) * 6378137 * math.cos(math.radians(frame["lat"])), math.radians(g["lat"] - frame["lat"]) * 6378137] for g in G]); P = np.array([g["phone"] for g in G], float)
    q = np.array([turned(g, W) for g in G]); w = np.array([1 / max(1., g["yawAcc"]) ** 2 for g in G]); k = np.isfinite(q)
    if k.sum() < READINGS:
        return None
    th = middle_turn(q[k], w[k]); e = A - spin(P, th); d = np.median(e, 0); return (th, *d, 1.), np.linalg.norm(e - d, axis=1), np.degrees(np.abs(wrap(q[k] - th)))


def start(plan, frame_file, dirs, say=say):
    os.makedirs(plan, exist_ok=True); frame = load(frame_file); got = 0
    num = lambda v: isinstance(v, (int, float)) and math.isfinite(v)  # noqa: E731
    whole = lambda g: isinstance(g, dict) and all(num(g.get(k)) for k in ("lat", "lng", "hacc", "yawAcc")) and (g.get("odo") is None or num(g["odo"])) and len(g.get("phone") or []) == 2 and all(map(num, g["phone"])) and (g.get("y") is None or num(g["y"])) and (not g.get("eus") or all(map(num, g["eus"])))  # noqa: E731
    for d in dirs:
        W = read(d)
        if W is None:
            put_down(plan, d, None); say(f"  walk {name(d)}: NO START: its track cannot be read. Left out, the others go on."); continue
        L = load(os.path.join(d, "live.json")) or {}; all_ = L.get("geoTrail") or []; G = [g for g in all_ if whole(g) and g["hacc"] <= HACC and g["yawAcc"] <= YAW]
        if len(G) >= READINGS and frame is None:            # (the first good walk is the frame, where its own middle reading lies)
            frame = dict(lat=float(np.median([g["lat"] for g in G])), lng=float(np.median([g["lng"] for g in G]))); json.dump(frame, open(frame_file, "w"))
        A = by_trail(W, G, frame) if len(G) >= READINGS else None
        if A is None:
            put_down(plan, d, None); say(f"  walk {W['id']}: NO START: {len(all_)} readings of the Street View trail, {len(G)} of them sure to {HACC * FT:.0f} ft and {YAW:.0f} degrees."); continue
        M, own = [], 0
        for k in range(W["n"]):                             # a stretch past a loss of its place has its own readings asked, when there are enough and it went somewhere
            s = W["span"][k]; g = [x for x in G if s and x.get("odo") is not None and s[0] - .5 <= x["odo"] <= s[1] + .5]; B = by_trail(W, g, frame) if W["n"] > 1 and len(g) >= 2 * READINGS and s[1] - s[0] > 8 else None; own += B is not None; M.append((B or A)[0])
        put_down(plan, d, windows(W, M, TRAIL)); got += 1
        say(f"  walk {W['id']}: starts by {len(G)} of {len(all_)} readings of its trail, said sure to {np.median([g['hacc'] for g in G]) * FT:.0f} ft and {np.median([g['yawAcc'] for g in G]):.1f} degrees; they lie {WG.pct(A[1], k=FT)} ft and {WG.pct(A[2], k=1)} degrees about the one placing (50 / 80 / 95%)" + (f"; {own} of its {W['n']} stretches by their own." if W["n"] > 1 else "."))
    say(f"STARTED FROM THE PHONE'S OWN TRAIL, no corner read: {got} of {len(dirs)} walks."); return got


# ---------------------------------------------------------------- 2. each walk by its photos' vote

def ties_of(files, P):
    """The photo ties between two stretches of these walks -> dict of arrays; pa, pb: the stretch (a number for all walks' together)"""
    at = {W["id"]: i for i, W in enumerate(P)}; first = np.cumsum([0] + [W["n"] for W in P]); out = {k: [] for k in ("pa", "pb", "ta", "tb", "Pa", "Pb", "turn", "sd", "fresh", "up")}
    for f in files:
        Z = np.load(f) if isinstance(f, str) else f; ids = [at.get(str(x), -1) for x in Z["walks"]]
        w = {e: np.array(ids + [-1])[Z["w" + e].astype(int)] for e in "ab"}; k = (w["a"] >= 0) & (w["b"] >= 0)
        for e in "ab":
            out["p" + e].append(np.array([first[i] + np.searchsorted(P[i]["bounds"], t) for i, t in zip(w[e][k], Z["t" + e][k])], int)); out["t" + e].append(Z["t" + e][k]); out["P" + e].append(Z["P" + e][k][:, :2])
        out["turn"].append(Z["turn"][k]); out["sd"].append(Z["sd"][k]); out["up"].append(Z["Pa"][k][:, 2] - Z["Pb"][k][:, 2]); out["fresh"].append(np.array(Z["fresh"][k] if "fresh" in Z else np.zeros(int(k.sum())), int))      # (fresh: of the second look, by photos picked where a placing said, second_look.py; up: how much higher the spot lies in the one's session than in the other's, asked there alone)
    T = {k: np.concatenate(v) for k, v in out.items()}; k = T["pa"] != T["pb"]; T = {n: v[k] for n, v in T.items()}
    T["bunch"] = np.unique(np.stack([T["pa"], T["pb"], np.floor(T["ta"] / 10), np.floor(T["tb"] / 10)], 1), axis=0, return_inverse=True)[1].ravel() if len(T["pa"]) else np.zeros(0, int); return T


def rows(T, p, at):
    """The ties of stretch p with those in at: those that have it as their a, as their b"""
    return tuple(np.flatnonzero((T[x] == p) & np.isin(T[y], list(at))) for x, y in (("pa", "pb"), ("pb", "pa")))


def sides(T, p, at):
    """The ties of stretch p with those placed (at: {stretch: (theta, tx, ty, s)}) -> its own points, where the others have them, its turn by each, bunch, its own spell"""
    a, b = rows(T, p, at); i = np.r_[a, b]
    if not len(i):
        return None
    M = np.array([at[int(k)] for k in np.r_[T["pb"][a], T["pa"][b]]]); O = np.r_[T["Pb"][a], T["Pa"][b]]; X = spin(O, M[:, 0]) * M[:, 3:4] + M[:, 1:3]
    return np.r_[T["Pa"][a], T["Pb"][b]], X, wrap(M[:, 0] + np.r_[T["turn"][a], -T["turn"][b]]), T["bunch"][i], np.floor(np.r_[T["ta"][a], T["tb"][b]] / 10)


def agrees(P, X, q, th, d, more=0., turn=1.):
    return (np.linalg.norm(spin(P, th) + d - X, axis=1) < TOL + more) & (np.abs(np.degrees(wrap(q - th))) < TURN * turn)


def word(w):
    """Is this word on trial, and not turned back?"""
    return w in re.split(r"[\s,]+", os.environ.get("TUNE_NEW", "")) and w not in re.split(r"[\s,]+", os.environ.get("TUNE_OLD", ""))


def minds(e, bunch):
    """TWO PLACES INSIDE THE ONE THE VOTE GAVE (2026-12-26). A tie agrees within 4 ft, so what a thing moved 3 to 4.6 ft says and what stood still says are counted as one mind, and the place lies on either or between.
    e: how far each tie has its spot from where the place has it (n,2). Each bunch one say, in a circle MIND: the fullest, and the fullest of what lies APART from it. A path that bends strews them, and seldom so -> bunches of the one, of the other, m apart"""
    u = np.unique(bunch); r = np.array([np.median(e[bunch == x], 0) for x in u]).reshape(-1, 2)
    if len(r) < 2:
        return len(r), 0, 0.
    D = np.linalg.norm(r[:, None] - r[None], axis=2) < MIND; c = np.median(r[D[D.sum(1).argmax()]], 0); one = np.linalg.norm(r - c, axis=1) < MIND; two = D & ~one & (np.linalg.norm(r - c, axis=1) >= APART)[:, None]; k = int(two.sum(1).argmax()); n = int(two[k].sum())
    return int(one.sum()), n, float(np.linalg.norm(np.median(r[two[k]], 0) - c)) if n else 0.


def vote(s):
    """Where a stretch's ties put it as a whole: every one of them is a whole placing, and the one most BUNCHES speak for is taken, made better on all that do,
    and asked again. -> dict(M, n bunches for it, why refused or "")
    THE WORD trueother (TUNE_NEW, OFF; 2026-12-28, docs/TWIN-TUNING.md 6.81): another place is one that is STILL another when it has been made better as this one was. A right tie far from the stretch's middle, its own turn 2 degrees out, swings that middle past the 6 ft by itself, and
    counted as a rival with nearly every bunch of the place's own: the more right ties, the surer the refusal. The word is asked only of what would be refused so, and only frees: what was taken without it is taken with it, to the last figure. Its three questions are in others(); what it frees has `freed` said of it (photo_place.py put: the stiff way does not take that)"""
    P, X, q, bunch, spell = s; u, j = np.unique(bunch, return_inverse=True); j = j.ravel(); n = len(u); every = np.arange(len(P)) if len(P) < 800 else np.linspace(0, len(P) - 1, 800).astype(int); D = X[every] - np.stack([spin(P[i], q[i]) for i in every]); got = np.zeros(len(every), int)
    for k, i in enumerate(every):
        # (a tie's own turn is a degree or three out: what lies far from it is allowed what that comes to)
        got[k] = np.count_nonzero(np.bincount(j[agrees(P, X, q, q[i], D[k], .05 * np.linalg.norm(P - P[i], axis=1))], minlength=n))

    def better(k):
        """One of the ties' placings made better on all that agree with it, and asked again -> turn, shift, who agrees (strictly now)"""
        i = every[k]; th, d = float(q[i]), D[k]; m = agrees(P, X, q, th, d, .05 * np.linalg.norm(P - P[i], axis=1))
        for _ in range(6):
            if m.sum() < 2:
                break
            w = 1 / np.bincount(j[m], minlength=n)[j[m]]; th, d, _ = WG.rigid(P[m], X[m], w, soft=.15)
            if np.ptp(P[m], axis=0).max() < 1.:              # (all at one spot: the points do not say how it is turned, the ties themselves do)
                th = middle_turn(q[m], w); d = np.median(X[m] - spin(P[m], th), 0)
            m = agrees(P, X, q, th, d)
        return th, d, m
    th, d, m = better(int(got.argmax()))
    k = len(np.unique(j[m])); mid = P.mean(0); far = (np.linalg.norm(np.stack([spin(mid, q[i]) for i in every]) + D - spin(mid, th) - d, axis=1) > 1.83) | (np.abs(np.degrees(wrap(q[every] - th))) > 12); two = int(got[far].max()) if far.any() else 0; here, freed = k, {}

    def others():
        """THE WORD trueother: what stood 6 ft or 12 degrees off by its own tie's turn, is it another place? THREE QUESTIONS, and it is another by any of them. The last alone let wrong ones through (made-up ties, 2026-12-28): where the two halves of a path say two places, or a like thing on a part of the lot does,
        the place found and the one beside it are both made better into one blend of the two, 3 to 6 ft from the truth, and nothing is left to speak against it -> bunches for another place, and for this one"""
        # (measured WHERE THE TIE ITSELF IS, where its own turn swings nothing: what is 6 ft or 12 degrees off there is no right tie)
        e = X - spin(P, th) - d; off = (np.linalg.norm(e[every], axis=1) > 1.83) | (np.abs(np.degrees(wrap(q[every] - th))) > 12); a = int(got[off].max()) if off.any() else 0
        if a >= OTHER * k:
            return a, k
        # (two nearer than that, the place on one or between: what second_look.py asks of every place it takes, and the first look asked of none)
        near = agrees(P, X, q, th, d, AGAINST - TOL, 2.); one, a, _ = minds(e[near], bunch[near])
        if a >= OTHER * one:
            return a, one
        # (and made better by the winner's own steps, from the most bunches down: many a one ends in the place itself, and the next is asked; one with half as much to say settles it. Not to be stopped by the count each began with: made better, a placing has been seen to gain over a hundred bunches)
        best = 0
        for i in sorted(np.flatnonzero(far & (got >= OTHER * k)), key=lambda i: -got[i]):
            t, e, a = better(i); c = len(np.unique(j[a]))
            if c > best and (np.linalg.norm(spin(mid, t) + e - spin(mid, th) - d) > 1.83 or abs(math.degrees(wrap(t - th))) > 12):
                best = c
                if best >= OTHER * k:
                    break
        return best, k
    if two >= OTHER * k and k >= BUNCHES and len(np.unique(spell[m])) >= SPELLS and word("trueother"):
        two, here = others(); freed = {} if two >= OTHER * here else dict(freed=True)
    Y = X[m] - np.median(X[m], 0) if m.any() else np.zeros((0, 2)); wide = float(np.subtract(*np.percentile(Y @ np.linalg.svd(Y, full_matrices=False)[2][0], (95, 5)))) if len(Y) > 1 else 0.
    why = f"only {k} bunches of ties say one thing" if k < BUNCHES or len(np.unique(spell[m])) < SPELLS else f"{two} bunches put it somewhere else and {here} here" if two >= OTHER * here else f"tied by one thing no wider than {THING * FT:.0f} ft" if wide < THING else ""
    return dict(M=(th, *d, 1.), n=k, two=two, asked=n, why=why, **freed)


def settle(T, at, walk):
    """All the placed stretches at once, and each walk's size (held to within half a hundredth of the phone's own): the ties between them asked together, a bunch one say"""
    from scipy.optimize import least_squares
    ps = sorted(at); ix = {p: k for k, p in enumerate(ps)}; ws = sorted({walk[p] for p in ps}); iw = np.array([ws.index(walk[p]) for p in ps]); k = np.isin(T["pa"], ps) & np.isin(T["pb"], ps); a, b = (np.array([ix[int(p)] for p in T[e][k]], int) for e in ("pa", "pb"))
    A, B, q, w = T["Pa"][k], T["Pb"][k], T["turn"][k], 1 / np.sqrt(np.unique(T["bunch"][k], return_inverse=True, return_counts=True)[2][np.unique(T["bunch"][k], return_inverse=True)[1].ravel()]); n = len(ps); x0 = np.r_[np.array([at[p][:3] for p in ps]).ravel(), np.log([next(at[p][3] for p in ps if walk[p] == v) for v in ws])]

    def off(x):
        M = x[:3 * n].reshape(n, 3); L = np.exp(x[3 * n:])[iw]; e = spin(A, M[a, 0]) * L[a, None] + M[a, 1:] - spin(B, M[b, 0]) * L[b, None] - M[b, 1:]; return np.r_[(e / .15 * w[:, None]).ravel(), wrap(M[a, 0] - M[b, 0] - q) / math.radians(2.) * w, (x[:3] - x0[:3]) * 100, x[3 * n:] / .005]
    r = least_squares(off, x0, loss="cauchy", max_nfev=60).x; M = r[:3 * n].reshape(n, 3); L = np.exp(r[3 * n:]); return {p: (*M[ix[p]], float(L[iw[ix[p]]])) for p in ps}


def grow(T, walk, secs, can):
    """From the stretch with most ties, one stretch after another laid on those already down. -> {stretch: M}, {stretch: bunches for it}, {stretch: what the vote said}"""
    left, best, told = set(can), ({}, {}), {}
    while left:
        n = {p: len(np.unique(T["bunch"][((T["pa"] == p) | (T["pb"] == p)) & np.isin(np.where(T["pa"] == p, T["pb"], T["pa"]), list(can))])) for p in left}; seed = max(sorted(left), key=lambda p: n[p])
        if n[seed] < BUNCHES:
            break
        at, how, mine, new = {seed: (0., 0., 0., 1.)}, {}, {}, {seed}
        while True:
            for p in sorted(set(can) - set(at)):            # (asked again only when a stretch it is tied to has come down since)
                s = sides(T, p, at) if ((T["pa"] == p) & np.isin(T["pb"], list(new)) | (T["pb"] == p) & np.isin(T["pa"], list(new))).any() else None
                if s is not None:
                    mine[p] = vote(s)
            ok = [p for p in mine if p not in at and not mine[p]["why"]]
            if not ok:
                break
            p = max(ok, key=lambda p: (mine[p]["n"], -p)); at[p], how[p], new = mine[p]["M"], mine[p]["n"], {p}
            if len(at) % 4 == 0:                            # (so that no error is handed on down a chain)
                at, new = settle(T, at, walk), set(at)
        while len(at) > 1:                                  # all at once, and each asked again of all the others: one that more speak against than for goes
            at = settle(T, at, walk); bad = {}
            for p in at:
                s = sides(T, p, {q: m for q, m in at.items() if q != p}); m, a = (agrees(s[0] * at[p][3], *s[1:3], at[p][0], at[p][1:3], *x) for x in ((), (AGAINST - TOL, 2.))) if s else (np.zeros(0, bool),) * 2; f, g = (len(np.unique(s[3][x])) for x in (m, ~a)) if s else (0, 0); how[p] = f
                if f < BUNCHES or f < g:
                    bad[p] = f - g
            if not bad:
                break
            p = min(bad, key=lambda p: (bad[p], p)); del at[p]; mine[p] = dict(why="with all of them down, more of its ties speak against its place than for it")
        size = lambda x: (len({walk[p] for p in x}), sum(secs[p] for p in x))  # noqa: E731
        if len({walk[p] for p in at}) > 1 and size(at) > size(best[0]):
            best = (at, how); told = mine
        left -= set(at) | {seed}; told = told or mine
    return (*best, told)


def numbered(P):
    """The stretches of all the walks in one row -> where each walk's begin, {stretch: its walk's row}, {stretch: its seconds}"""
    first = np.cumsum([0] + [W["n"] for W in P]); walk = {int(first[i]) + k: i for i, W in enumerate(P) for k in range(W["n"])}; return first, walk, {p: float(P[i]["secs"][p - first[i]]) for p, i in walk.items()}


def by_trails(P, starts):
    """Where each walk's own trail has every moment of it, or None: no start"""
    return [WG.today(dict(raw=os.path.join(starts, W["id"])), W["odo"]) if os.path.exists(os.path.join(starts, W["id"], "onref.json")) else None for W in P]


def on_trails(P, S, first, walk, at):
    """THE WALKS' TRAILS LAID ON THE WHOLE BY ONE MOVE (every walk one say) -> its turn, its shift, {walk: (how far the photos put it from its own trail, m, degrees)}"""
    A, B, w, far = [], [], [], {}
    for p, M in at.items():
        W = P[walk[p]]; k = np.flatnonzero(W["part"] == p - first[walk[p]]); k = k[np.linspace(0, len(k) - 1, max(2, len(k) // 25)).astype(int)]; A.append(spin(W["cs"][k], M[0]) * M[3] + np.array(M[1:3])); B.append(WG.by(S[walk[p]][k], np.c_[W["cs"][k], 0 * k])[:, :2]); w.append(np.full(len(k), walk[p]))
    A, B, w = np.concatenate(A), np.concatenate(B), np.concatenate(w); q, all_, e = WG.rigid(A, B, 1 / np.bincount(w)[w], soft=2.)
    for i in np.unique(w):
        tw = [abs(math.degrees(wrap(at[p][0] + q - S[i][np.flatnonzero(P[i]["part"] == p - first[i])[0], 0]))) for p in at if walk[p] == i]; far[i] = (float(np.median(e[w == i])), float(np.median(tw)))
    return q, all_, far


def first_look(P, T, S, first, walk, secs):
    """The vote over all the walks that have a trail; one the photos put far from its own goes, neither taken. -> at, how, mine (grow), {walk: why it is out}, turn, shift, far (on_trails)"""
    out = {i: "no start of its own" for i, s in enumerate(S) if s is None}
    while True:
        at, how, mine = grow(T, walk, secs, [p for p, i in walk.items() if i not in out])
        if not at:
            return at, how, mine, out, 0., np.zeros(2), {}
        q, all_, far = on_trails(P, S, first, walk, at); bad = [i for i, (m, t) in far.items() if m > TRAIL_M or t > TRAIL_DEG]
        if not bad:
            return at, how, mine, out, q, all_, far
        i = max(bad, key=lambda i: far[i][0] / TRAIL_M + far[i][1] / TRAIL_DEG); out[i] = f"the photos put it {far[i][0] * FT:.0f} ft and {far[i][1]:.0f} degrees from where its own trail has it"


def place(plan, starts, files, dirs, say=say):
    """files: of ties. One whose ties say which of them are `fresh` is the second look's (second_look.py, 2026-12-26, the bench word secondlook): it is asked of what the first leaves out, and of nothing else"""
    os.makedirs(plan, exist_ok=True); all_walks = len(dirs); R = [(d, read(d)) for d in dirs]; lost = [d for d, W in R if W is None]; dirs, P = [d for d, W in R if W], [W for _, W in R if W]
    for d in lost:
        put_down(plan, d, None); say(f"  walk {name(d)}: REFUSED, not laid: its track cannot be read.")
    if len(P) < 2:
        [put_down(plan, d, None) for d in dirs]; say(f"PLACED WITH NO CORNER: 0 of {all_walks} walks. NOTHING IS LAID."); return 0
    files = [dict(np.load(f)) if isinstance(f, str) else f for f in files]; again = [f for f in files if "fresh" in f]; first, walk, secs = numbered(P); S = by_trails(P, starts); T = ties_of([f for f in files if "fresh" not in f], P)
    say(f"EACH WALK LAID AS A WHOLE BY ITS PHOTOS' VOTE: {len(T['pa']):,} ties of {len(np.unique(T['bunch'])):,} bunches between {len(walk)} stretches of {len(P)} walks (a bunch: 10 s of one with 10 s of another).")
    at, how, mine, out, q, all_, far = first_look(P, T, S, first, walk, secs); second = {}
    if again and at:
        import second_look as SL
        T = ties_of(files, P); at, how, second = SL.taken(P, S, T, at, how, SL.found_again(again, P)); far = far | {i: v for i, v in SL.trails(P, S, second, q, all_).items() if i not in far}
        SL.told(P, S, second, say); out = {i: w for i, w in out.items() if i not in {walk[p] for p in second}}; mine = {**mine, **second}
    for i, (W, d) in enumerate(zip(P, dirs)):
        ps = [int(first[i]) + k for k in range(W["n"])]; on = [p for p in ps if p in at]
        if not on:
            why = out.get(i) or max(((mine[p].get("n", 0), mine[p]["why"]) for p in ps if p in mine and mine[p]["why"]), default=(0, "no tie to any walk that is down"))[1]; put_down(plan, d, None); say(f"  walk {W['id']}: REFUSED, not laid: {why}."); continue
        # (the whole set on the trails' own frame, by the one move above: the starts and this may be held side by side)
        M = [(wrap(at[p][0] + q), *(spin(np.array(at[p][1:3]), q) + all_), at[p][3]) if p in at else None for p in ps]; put_down(plan, d, windows(W, M, PHOTOS)); T_ = np.isin(T["pa"], on) | np.isin(T["pb"], on); o = {walk[int(p)] for p in np.r_[T["pa"][T_], T["pb"][T_]] if int(p) in at} - {i}
        say(f"  walk {W['id']}: placed, {sum(secs[p] for p in on) / max(1e-9, W['secs'].sum()) * 100:.0f}% of its walking ({len(on)} of {len(ps)} stretches), by {sum(how[p] for p in on)} bunches of ties with {len(o)} other walks; " + (f"{far[i][0] * FT:.0f} ft and {far[i][1]:.1f} degrees from where its trail had it." if i in far else "it has no trail."))
        for p in [p for p in ps if p not in at and p in mine and mine[p]["why"]] if word("trueother") else []:      # (which of its stretches were not kept, and why: without the word the walk's share alone says that one is gone)
            say(f"    NOT KEPT of walk {W['id']}: part {p - first[i] + 1}, {secs[p] / 60:.1f} min: {mine[p]['why']}.")
    n = len({walk[p] for p in at}); say(f"PLACED WITH NO CORNER: {n} of {all_walks} walks, {100 * sum(secs[p] for p in at) / max(1e-9, sum(secs.values())):.0f}% of the walking." + ("" if n else " NOTHING IS LAID.")); return n


def spots(Z, by):
    """Where each tie's two ends lie in their OWN walks: {side: (walk and stretch it belongs to, its place in that session)}. Nothing of a map is asked"""
    out = {}
    for e in "ab":
        key = np.full(len(Z["wa"]), "", object)
        for i, w in enumerate(str(v) for v in Z["walks"]):
            m = Z["w" + e] == i
            if m.any() and by.get(w):
                key[m] = [f"{w}/{k}" for k in np.searchsorted(by[w]["bounds"], Z["t" + e][m])]
        out[e] = key, Z["P" + e][:, :2]
    return out


def near_kept(Z, K, by):
    """The ties of Z with an end within NEAR_KEPT of an end of one of K's, in the same stretch of the same walk"""
    from scipy.spatial import cKDTree
    z, k = spots(Z, by), spots(K, by); out = np.zeros(len(Z["wa"]), bool); key, P = np.r_[k["a"][0], k["b"][0]], np.r_[k["a"][1], k["b"][1]]
    for w in set(key) - {""}:
        T = cKDTree(P[key == w])
        for q, X in z.values():
            m = np.flatnonzero(q == w)
            if len(m):
                out[m] |= T.query(X[m])[0] < NEAR_KEPT
    return out


def some(Z, k):
    """The ties k of a file of them"""
    return {x: v[k] if x != "walks" and getattr(v, "ndim", 0) and len(v) == len(k) else v for x, v in Z.items()}


def kept_back(found, back, plan, starts, files, control, dirs, say=say):
    """THE TIES THE JUDGE IS KEPT BACK (ties_back.py) WERE FOUND AGAIN FROM PLACES THESE HELPED TO MAKE: the walks are placed once more without any tie, of either
    finding, in the tiles that were kept back, so that nothing the laying starts from has seen them.
    WITH A CONTROL (the laying started from the corners that was kept back a share of its own): a tile lies elsewhere in this frame, so the same share would be other
    spots, and the control would have seen most of them. So what it was kept back is kept back here: ties in the same spots of the walks' own sessions. Neither saw them."""
    by = {name(d): d for d in dirs}
    if control:
        W, K = {w: read(d) for w, d in by.items()}, dict(np.load(control)); A, B = dict(np.load(found)), dict(np.load(back)); n = {"a": len(A["wa"]), "b": len(B["wa"])}
        Z = {k: np.concatenate([v, B[k]]) if k != "walks" and getattr(v, "ndim", 0) and len(v) == n["a"] else v for k, v in A.items()}; two = Z["wa"] != Z["wb"]; k = near_kept(Z, K, W) & two
        np.savez_compressed(back, **some(Z, k)); np.savez_compressed(found, **some(Z, ~k)); shut = lambda Z: near_kept(Z, K, W)  # noqa: E731
        say(f"KEPT BACK, THE SPOTS THE CONTROL WAS KEPT BACK (its {len(K['wa'])} ties), and not the share above: {k.sum()} of {two.sum()} ties between walks.")
    else:
        B, X = np.load(back), {}

        def where(Z, e):
            x = np.full((len(Z["wa"]), 2), np.nan)
            for i, w in enumerate(str(v) for v in Z["walks"]):
                m = Z["w" + e] == i
                if m.any() and w in by and os.path.exists(os.path.join(by[w], "onref.json")):
                    x[m] = PL.put(by[w], PL.odo_at(by[w], Z["t" + e][m]), Z["P" + e][m])
            return TB.tiles(x)
        a, b = where(B, "a"), where(B, "b"); tiles = np.unique(np.where(a >= 0, a, b)); tiles = tiles[tiles >= 0]; shut = lambda Z: np.isin(where(Z, "a"), tiles) | np.isin(where(Z, "b"), tiles)  # noqa: E731
    n = m = 0; X = []
    for f in files:
        Z = dict(np.load(f)); k = ~shut(Z) | (Z["wa"] == Z["wb"]); n += int((~k).sum()); m += len(k); X.append(some(Z, k))
    say(f"KEPT BACK HERE TOO: {n} of the {m} ties the walks were placed by lie there; placed again without them."); return place(plan, starts, X, dirs, say)


# ---------------------------------------------------------------- 3. how good it is

def moments(d):
    """Every 10 ft walked, about -> metres walked, session plan (n,3)"""
    W = path(d); o = np.arange(W["odo"][0] + 1, W["odo"][-1], 3.05); i = np.unique(np.clip(np.searchsorted(W["odo"], o), 0, len(W["odo"]) - 1)); return W["odo"][i], np.c_[W["cs"][i], 0 * i], W["secs"].sum()


def judge(top, was, names, ids, say=say, stretches=False):
    """How far each plan has the walks from where `was` (the laid result, made from the corners) has them, once ONE turn, ONE shift and ONE SIZE for the whole lot are taken out:
    neither frame is the truth of where the lot lies, and `was` has its size from the corners, which nothing here can know (the size it takes is said, and has a bar of its own).
    Where `was` itself left a stretch where the corners had it, it is no yardstick (6.70: 28.7 / 48.2 / 64.3 in between two such): only what it MOVED sets the move taken
    out, and only by that is a walk said to be wrong.
    stretches (2026-12-26, with secondlook): so is every stretch between two losses of its place asked, for a stretch put wrong hides in the middle of a walk. One the control did not move is asked too, by the coarser bar NO_SPOT;
    one the control has no place for is NAMED, with how far it lies from its own trail: nothing here can say it is right, and no pass is told for it. And what is placed is counted over what the control places."""
    at = {}
    for x in ids:
        try:
            at[x] = moments(os.path.join(top, f"raw-{x}"))
        except (ValueError, IndexError, TypeError, OSError, KeyError):
            say(f"  walk {x}: its track cannot be read: not judged.")
    n_, ids = len(ids), list(at); pt = lambda n, x: PL.put(os.path.join(top, f"plan-{n}", x), *at[x][:2]); B = {x: pt(was, x) for x in ids}; L = {x: PL.left_at(os.path.join(top, f"plan-{was}", x), at[x][0]) if len(at[x][0]) else np.zeros(0, bool) for x in ids}; none = [x for x in ids if not np.isfinite(B[x]).any()]; G = {}  # noqa: E731
    laying = any((np.isfinite(B[x]).all(1) & ~L[x]).sum() >= 5 for x in ids)
    if not laying:                                          # (not a laying: the corners' own plan, `plans new=bytrail`. All of it is what there is to go by)
        L = {x: np.zeros(len(v), bool) for x, v in L.items()}
    say(f"AGAINST WHERE THE CORNERS{' AND THE LAYING' if laying else ''} HAD THEM ({was}), every 10 ft walked, one turn, one shift and one size for the whole lot taken out{', set by what ' + was + ' itself moved' if laying else ''}, 50 / 80 / 95%:" + (f" ({len(none)} of the {n_} walks have no place there and are judged by ties alone: {', '.join(none)}.)" if none else ""))
    for n in names:
        A = {x: pt(n, x) for x in ids}; on = [x for x in ids if np.isfinite(A[x]).any()]; k = {x: np.isfinite(A[x]).all(1) & np.isfinite(B[x]).all(1) for x in ids}; use = [x for x in ids if k[x].sum() >= 5]; share = sum(np.isfinite(A[x]).all(1).mean() * at[x][2] for x in ids) / max(1e-9, sum(v[2] for v in at.values()))
        sure = [x for x in use if (k[x] & ~L[x]).sum() >= 5]
        if len(sure) < 2:
            say(f"  {n}: {len(on)} of {n_} walks placed, {100 * share:.0f}% of the walking: too few of them {'were moved by ' + was + ' itself' if laying else 'have a place in ' + was}: NOT TOLD."); G[n] = dict(walks=len(on), share=share, wrong=[], untold=on); continue
        a, b, w, left = (np.concatenate([v(x) for x in use]) for v in (lambda x: A[x][k[x]], lambda x: B[x][k[x]], lambda x: np.full(int(k[x].sum()), use.index(x)), lambda x: L[x][k[x]] | (x not in sure))); f = ~left; W = 1 / np.maximum(1, np.bincount(w[f]))[w[f]]
        q, d, _ = WG.rigid(a[f], b[f], W, soft=.3); e = np.linalg.norm(spin(a, q) + d - b, axis=1); size = 1.
        for _ in range(8):                                 # (the size by the same votes: a walk far off has little say in it)
            Q, D, E = WG.rigid(a[f] * size, b[f], W, soft=.3); u = W / (1 + (E / max(.3, 1.5 * float(np.median(E)))) ** 2); u = u / u.sum(); r = spin(a[f], Q); r = r - u @ r; size = float((u * (r * (b[f] - u @ b[f])).sum(1)).sum() / (u * (r ** 2).sum(1)).sum())
        E = np.linalg.norm(spin(a * size, Q) + D - b, axis=1); wrong = [x for i, x in enumerate(use) if x in sure and np.median(E[(w == i) & f]) > WRONG]; untold = [x for x in on if x not in sure]; G[n] = dict(walks=len(on), share=share, off=E * IN, w=w, use=use, moved=f, wrong=wrong, untold=untold, size=size)
        say(f"  {n}: {len(on)} of {n_} walks placed, {100 * share:.0f}% of the walking. THE LOT{', where ' + was + ' moved them itself' if laying else ''}: {WG.pct(E[f])} in (with its size left in, {WG.pct(e[f])}); THE SIZE taken out {100 * (size - 1):+.2f}%" + (f"; where {was} left them as the corners had them, no yardstick: {WG.pct(E[left])}" if left.any() else "") + f". WALKS OVER 3 ft OFF IN THE MIDDLE: {len(wrong)}{' (' + ', '.join(wrong) + ')' if wrong else ''}." + (f" NOT TOLD of {len(untold)} ({', '.join(untold)})." if untold else ""))
        say(f"    each walk, {n}{', where ' + was + ' moved it (what share of its places that is)' if laying else ''}: " + "; ".join(f"{x} {WG.pct(E[(w == i) & f])}" + (f" ({100 * f[w == i].mean():.0f}%)" if laying else "") if x in sure else f"{x} NOT TOLD ({100 * f[w == i].mean():.0f}%; in all {WG.pct(E[w == i])})" for i, x in enumerate(use)) + ".")
        if stretches:
            judge_stretches(top, was, n, at, A, B, {x: (E[w == i], f[w == i], k[x]) for i, x in enumerate(use)}, G[n], say)
    return G


def judge_stretches(top, was, n, at, A, B, E, G, say):
    """Every stretch between two losses of its place by itself (judge). A, B: {walk: its places by the plan n, by the control}; E: {walk: (how far apart, moved by the control or not, which of its places these are)}"""
    bad, coarse, alone, un = [], [], [], []; full = lambda x, v, m, no: (lambda o: (o.__setitem__(m, v), o)[1])(np.full(len(m), no, type(no)))  # noqa: E731
    have = [x for x in at if np.isfinite(B[x]).any()]; both = {x: np.isfinite(A[x]).all(1) & np.isfinite(B[x]).all(1) for x in have}; G["of"] = (sum(bool(m.any()) for m in both.values()), len(have), sum(both[x].mean() * at[x][2] for x in have) / max(1e-9, sum(np.isfinite(B[x]).all(1).mean() * at[x][2] for x in have)))
    say(f"    {n}, OF WHAT {was} HAS A PLACE FOR: {G['of'][0]} of {G['of'][1]} walks, {100 * G['of'][2]:.0f}% of their walking that {was} places.")
    for x in at:
        on = np.isfinite(A[x]).all(1)
        if not on.any():
            continue
        W = path(os.path.join(top, f"raw-{x}")); part = np.searchsorted(W["bounds"], np.interp(at[x][0], W["odo"], W["t"])); e, g, m_ = E.get(x, (np.zeros(0), np.zeros(0, bool), np.zeros(len(on), bool))); e, g = full(x, e, m_, np.nan), full(x, g, m_, False)
        t = PL.put(os.path.join(top, "plan-trail", x), *at[x][:2]) if n != "trail" and os.path.exists(os.path.join(top, "plan-trail", x, "onref.json")) else np.full((len(on), 2), np.nan)
        for j in np.unique(part[on]):
            m = (part == j) & on; s = f"{x} part {j + 1}"; told = m & g; seen = m & np.isfinite(e)
            if told.sum() >= 5:
                bad += [f"{s} {WG.pct(e[told])}"] if np.median(e[told]) > WRONG else []; continue
            un.append(s) if m.sum() >= 5 else None
            if seen.any():
                d = float(np.median(e[seen])); coarse.append(f"{s} {d * FT:.1f} ft"); bad += [f"{s} {d * FT:.1f} ft from where the corners had it"] if d > NO_SPOT and seen.sum() >= 5 else []
            else:
                d = np.linalg.norm(A[x] - t, axis=1)[m]; alone.append(s + (f" ({np.nanmedian(d) * FT:.0f} ft from its own trail)" if np.isfinite(d).any() else " (it has no trail)" if n != "trail" else ""))
    G.update(wrong_parts=bad, untold_parts=un); say(f"    {n}, STRETCH BY STRETCH, OVER 3 ft OFF IN THE MIDDLE, or over {NO_SPOT * FT:.0f} where {was} left it as the corners had it: {len(bad)}{' (' + '; '.join(bad) + ')' if bad else ''}."
                                                              + (f" No yardstick for inches, the middle from there: {', '.join(coarse)}." if coarse else "") + (f" {was} HAS NO PLACE FOR: {', '.join(alone)}." if alone else ""))
    if n != "trail" and (bad or G["wrong"]):
        say(f"    {n}: FAILS AT ONCE: a walk or a stretch of one stands over 3 ft wrong.")
    elif n != "trail" and un:
        say(f"    {n}: NOTHING STANDS WRONG THAT CAN BE JUDGED, AND NO PASS IS TOLD FOR: {', '.join(un)}.")


def kept(out, back, top, names, earlier, ids, say=say):
    """THE TWO LAYINGS BY THE PHOTO TIES NEITHER KNEW OF: how far apart each puts the two ends, in inches; where both ends were moved by both, beside it; and with an earlier
    share's put with it, for one share of a lot is a few spots. Only ties both place are counted; how many the second alone does not place is said (it does not win by leaving out)."""
    Z = np.load(back); two = Z["wa"] != Z["wb"]; D, moved = {}, np.ones(len(two), bool)
    for n in names:
        at = {}
        for e in "ab":
            x = np.full((len(two), 2), np.nan)
            for i, w in enumerate(str(v) for v in Z["walks"]):
                m = Z["w" + e] == i; p = os.path.join(top, f"plan-{n}", w)
                if m.any() and w in ids and os.path.exists(os.path.join(p, "onref.json")):
                    o = PL.odo_at(os.path.join(top, f"raw-{w}"), Z["t" + e][m]); x[m] = PL.put(p, o, Z["P" + e][m]); moved[m] &= ~PL.left_at(p, o)
            at[e] = x
        D[n] = np.linalg.norm(at["a"] - at["b"], axis=1) * IN
    a, b = (D[n] for n in names); k = two & np.isfinite(a) & np.isfinite(b); got = dict(a=a[k], b=b[k], moved=moved[k], all=np.array([int((two & np.isfinite(a)).sum())])); np.savez_compressed(out, **got); G = {}

    def line(what, g):
        n = len(g["a"]); m = g["moved"]; all_ = int(g["all"].sum()); told = n >= ENOUGH and n >= 2 / 3 * all_; G[what] = dict(n=n, of=all_, told=told, a=g["a"], b=g["b"])
        say(f"THE TIES NEITHER KNEW OF, {what}: {n} placed by both, of {all_} that {names[0]} places. {names[0]} {WG.pct(g['a'], k=1)} in; {names[1]} {WG.pct(g['b'], k=1)} in (50 / 80 / 95%)" + (f"; {names[1]} is {np.percentile(g['b'], 50) - np.percentile(g['a'], 50):+.1f} in at 50% and {np.percentile(g['b'], 80) - np.percentile(g['a'], 80):+.1f} at 80%" if n else "") + f". Both ends moved by both ({int(m.sum())}): {WG.pct(g['a'][m], k=1)}; {WG.pct(g['b'][m], k=1)}." + ("" if told else f" NOT TOLD: under {ENOUGH} ties, or under two thirds of what {names[0]} places."))
    line("this share", got)
    if earlier:
        x = np.load(earlier); line("with the earlier share's", {q: np.r_[x[q], got[q]] for q in got})
    return G


# ---------------------------------------------------------------- the self-test

def _yard(D, drift=1., seeds=(5, 4, 44, 48, 49, 53, 54, 58)):
    """Six made-up walks of one yard in folder D, their corners marked (and never to be read), their trails 4 to 16 ft and 4 degrees out, one of them 40 ft; plan-was: where each truly
    was; found(): what photo_ties.py would find of them from where they START. drift: how much more than usual the phone's own path wanders and turns; seeds: the trails', the lot's, the six walks' own"""
    import types
    r = np.random.default_rng(seeds[0]); lot = WG._lot(np.random.default_rng(seeds[1])); FR = dict(lat=.1, lng=.1); six = [str(i) for i in range(1, 7)]; slow = WG._slow
    OUT = {x: (f / FT, r.uniform(0, 6.28), r.choice((-1, 1)) * r.uniform(2.5, 4.5)) for x, f in zip(six, (4, 8, 12, 16, 10, 40))}         # how far each trail is out, which way, degrees
    raw = [f"{D}/raw-{x}" for x in six]
    try:                                                    # (of all that wanders in _walk, only the path's own place (200 s) and turn (50 s))
        WG._slow = lambda g, n, dt, sd, tau: slow(g, n, dt, sd * (drift if tau in (200., 50.) else 1.), tau)
        truth = [WG._walk(d, lot, seeds[2 + i], lambda p: 0 * p, mins=5., jumps=(150.,) if i == 1 else (), size=(1.004, .997, 1., 1.002, 1., 1.)[i]) for i, d in enumerate(raw)]
    finally:
        WG._slow = slow
    T = [path(d) for d in raw]
    for i, (d, x) in enumerate(zip(raw, six)):          # what the phone kept: the trail, and the corners (put 10 ft wrong, each its own way: whatever reads one is caught by it)
        t, X, th = truth[i]; s, a, q = OUT[x]; k = np.arange(20, len(t), 10); wander = np.stack([WG._slow(r, len(k), 1., .6, 60.) for _ in "ab"], 1) + r.normal(0, .3, (len(k), 2)); at = X[k, :2] + s * np.array([math.cos(a), math.sin(a)]) + wander
        odo, cs, y = (np.stack([np.interp(t[k], T[i]["t"], v[:, c]) for c in range(v.shape[1])], 1) for v in (T[i]["odo"][:, None], T[i]["cs"], T[i]["C"][:, 1:2])); g = []
        for j in range(len(k)):
            h = float(np.broadcast_to(th, len(t))[k[j]]) + math.radians(q) + r.normal(0, .015); R = TL.of_quat(np.array([[0, math.sin(h / 2), 0, math.cos(h / 2)]]))[0] @ T[i]["R"][int(np.abs(T[i]["t"] - t[k[j]]).argmin())]; w = math.sqrt(max(1e-9, 1 + np.trace(R))) / 2
            g.append(dict(tms=1e3 * float(t[k[j]]), lat=FR["lat"] + math.degrees(at[j, 1] / 6378137), lng=FR["lng"] + math.degrees(at[j, 0] / 6378137 / math.cos(math.radians(FR["lat"]))), hacc=4.5, yawAcc=4., theta=h if i != 3 else None, eus=[(R[2, 1] - R[1, 2]) / 4 / w, (R[0, 2] - R[2, 0]) / 4 / w, (R[1, 0] - R[0, 1]) / 4 / w, w], phone=cs[j].tolist(), y=float(y[j, 0]), odo=float(odo[j, 0]), at=[1., 2.]))
        C = [(0, 0), (12, 0), (12, 8)]; k = [500, 900, 1400]
        json.dump(dict(geoTrail=g, walk=dict(T=dict(theta=1.)), marks=[dict(kind="ref", id=str(c), ar=np.r_[np.array([*WG.spin(np.array(C[c]) - truth[i][1][0, :2], -np.broadcast_to(th, len(t))[0])]) + T[i]["cs"][0], 0].tolist(), map=[C[c][0] + 3 * math.cos(c), C[c][1] + 3 * math.sin(c)], odo=float(c)) for c in range(3)]), open(f"{d}/live.json", "w")); json.dump(dict(startCutS=60), open(f"{d}/view.json", "w"))
    # the truth as a plan of its own: where each walk really was, by stretches of 15 m, as the laying writes it
    for i, x in enumerate(six):
        t, X, _ = truth[i]; W = T[i]; Y = np.stack([np.interp(W["t"], t, X[:, c]) for c in (0, 1)], 1); o = []
        for k in range(W["n"]):
            a, b = W["span"][k]
            for c in np.unique(np.r_[a, np.arange(a + 2, b, 4.), b]):
                m = (W["part"] == k) & (np.abs(W["odo"] - c) < 6); q, d_, _ = WG.rigid(W["cs"][m], Y[m], rounds=1); o.append(dict(c=float(c), M=dict(theta=q, tx=d_[0], ty=d_[1], s=1.), sd=.03, up=0.))
        os.makedirs(f"{D}/plan-was/{x}"); json.dump(dict(v=1, by=LAID, reachM=30, windows=sorted(o, key=lambda w: w["c"]), fallback=None), open(f"{D}/plan-was/{x}/onref.json", "w"))
    look = [np.c_[-W["R"][:, 0, 2], W["R"][:, 2, 2]] for W in T]; look = [v / np.linalg.norm(v, axis=1, keepdims=True) for v in look]      # which way the phone looks, in its session

    def found(plan, near, facing, far, hit, wild=.12, only=None, seed=1, lie=None):
        """The ties photo_ties.py would have from these starts. lie: (walk, metres, seconds from, to): what that walk saw then looks just like a place so far off"""
        g = np.random.default_rng(seed); Z = {k: [] for k in ("wa", "wb", "ta", "tb", "Pa", "Pb", "turn", "sd", "wide")}; M = []
        for i, x in enumerate(six):
            W = T[i]; k = np.arange(5, len(W["t"]), 10); f = f"{D}/plan-{plan}/{x}"; m = WG.today(dict(raw=f), W["odo"][k]) if os.path.exists(f"{f}/onref.json") else np.full((len(k), 4), np.nan); X = np.stack([np.interp(W["t"][k], truth[i][0], truth[i][1][:, c]) for c in (0, 1)], 1); th = np.interp(W["t"][k], truth[i][0], np.broadcast_to(truth[i][2], len(truth[i][0])))
            M.append(dict(t=W["t"][k], cs=W["cs"][k], X=X, th=th, eye=spin(look[i][k], th), E=WG.by(m, np.c_[W["cs"][k], 0 * k])[:, :2], look=spin(look[i][k], m[:, 0]), m=m))
        for i in range(6):
            for j in range(i + 1, 6):
                a, b = M[i], M[j]; c = np.linalg.norm((a["E"] + 3 * a["look"])[:, None] - (b["E"] + 3 * b["look"])[None], axis=2); u = (c < near) & (np.einsum("ik,jk->ij", a["look"], b["look"]) > math.cos(math.radians(facing))); s = (np.linalg.norm(a["X"][:, None] - b["X"][None], axis=2) < 1.8) & (a["eye"] @ b["eye"].T > .87)
                fake = np.zeros(s.shape, bool); off = np.zeros(2)
                if lie and j == lie[0]:                # (all it saw between two times, matched to what looks the same some way off)
                    off = lie[1] * np.array([1., 0.]); fake = (np.linalg.norm(a["X"][:, None] - b["X"][None] - off, axis=2) < 1.8) & (a["eye"] @ b["eye"].T > .87) & (b["t"] > lie[2]) & (b["t"] < lie[3])[None]
                ok = np.argwhere(((s & (only is None or only != "wrong")) | fake) & u & (g.uniform(size=s.shape) < hit)); ran = np.argwhere(u); ran = ran[g.integers(0, max(1, len(ran)), int(len(ok) * wild) + (12 if only == "wrong" else 0) if len(ran) else 0)]
                for bad, rows in ((0, ok), (1, ran)):
                    for p, q in rows:
                        X = a["X"][p] + 3 * a["eye"][p] + g.uniform(-1, 1, 2); e = g.normal(0, 1.3 / IN, 2) - (off if fake[p, q] else 0); th = a["th"][p] - b["th"][q] + g.normal(0, .012); Pa = a["cs"][p] + spin(X - a["X"][p], -a["th"][p])
                        Pb = b["cs"][q] + spin(X + e - b["X"][q], -b["th"][q]) if not bad else b["cs"][q] + spin(3 * b["eye"][q], -b["th"][q]) + g.uniform(-1, 1, 2)
                        if np.linalg.norm(WG.by(a["m"][p:p + 1], np.r_[Pa, 0][None])[0, :2] - WG.by(b["m"][q:q + 1], np.r_[Pb, 0][None])[0, :2]) > far:
                            continue
                        for k, v in zip(Z, (i, j, a["t"][p], b["t"][q], np.r_[Pa, 1.], np.r_[Pb, 1.], th if not bad else a["m"][p, 0] - b["m"][q, 0] + g.normal(0, .1), [1.3 / IN, .5 / IN, .012], 1.5)):
                            Z[k].append(v)
        return {k: np.array(v, int if k in ("wa", "wb") else float).reshape(len(v), *((3,) if k in ("Pa", "Pb", "sd") else ())) for k, v in Z.items()} | dict(walks=np.array(six), wild=0.)
    return types.SimpleNamespace(raw=raw, six=six, truth=truth, T=T, found=found, r=r)


def pct_(v):
    return WG.pct(v, k=1)


def _long(seed, wide=45., turn=2., n=40, share=0., off=0., by=0., part=1., half=(0., 0.), wild=.1):
    """Made-up ties of one stretch over a lot `wide` m across: n bunches of three that lie together, each RIGHT to 4 in, its own turn `turn` degrees out; beside them share of as many more, of a like thing on `part` of the lot, `off` m along (some way) and turned `by` degrees; and wild ones.
    half: the phone's path turned so many degrees and jumped so many m half way, and did not notice. -> what vote() asks for, bunches 0 to n the right ones, the second half of them the second half of the path"""
    g = np.random.default_rng(seed); m, w = int(round(share * n)), int(round(wild * n)); b = np.repeat(np.arange(n + m + w), 3); two, no = (b >= n) & (b < n + m), b >= n + m; c = g.uniform(-wide / 2, wide / 2, (n + m + w, 2)); c[n:n + m] = c[n:n + m] * part + g.uniform(-.5, .5, 2) * wide * (1 - part)
    P = c[b] + g.normal(0, 1.2, (len(b), 2)); X, q, a, h = P + g.normal(0, .1, P.shape), np.radians(g.normal(0, turn, len(b))), g.uniform(0, 2 * np.pi), (b >= n // 2) & (b < n); u = np.array([math.cos(a), math.sin(a)])
    X[two] = spin(X[two], math.radians(by)) + off * u; q[two] += math.radians(by); P[h] = spin(P[h], -math.radians(half[0])) - half[1] * u; q[h] += math.radians(half[0]); X[no], q[no] = g.uniform(-wide / 2, wide / 2, (no.sum(), 2)), g.uniform(-np.pi, np.pi, no.sum()); return P, X, q, b, b


def _off(s, v, n):
    """How far from the truth a vote has the right ties of _long, ft: the middle one of the half of them that is worse off"""
    P, X, b = s[0], s[1], s[3]; e = np.linalg.norm(spin(P, v["M"][0]) + v["M"][1:3] - X, axis=1) * FT; return max(float(np.median(e[k])) for k in (b < n // 2, (b >= n // 2) & (b < n)))


def _other_selftest():
    """THE WORD trueother (docs/TWIN-TUNING.md 6.81): what it frees is right, and what was refused with cause is refused as before"""
    was = {k: os.environ.pop(k, None) for k in ("TUNE_NEW", "TUNE_OLD")}; elsewhere = lambda v: "somewhere else" in v["why"]; n = 24      # noqa: E731

    def both(*a, seeds=n, **k):
        """-> of so many askings: refused for another place without the word, and with it; taken 3 ft wrong and more without it, and with it"""
        S = [_long(s, *a, **k) for s in range(seeds)]; os.environ.update(TUNE_NEW="photoplace, trueother", TUNE_OLD="trueother"); back = [vote(s) for s in S]; os.environ.update(TUNE_NEW="", TUNE_OLD=""); old = [vote(s) for s in S]; os.environ["TUNE_NEW"] = "bends,trueother"; new = [vote(s) for s in S]; os.environ["TUNE_NEW"] = ""
        assert repr(back) == repr(old) and all(x["M"] == y["M"] and x["n"] == y["n"] and (elsewhere(x) or repr(x) == repr(y)) for x, y in zip(old, new)), "turned back, or where it was not refused so, it is another"
        return np.array([sum(map(elsewhere, old)), sum(map(elsewhere, new)), *(sum(not v["why"] and _off(s, v, a[2]) > 3 for s, v in zip(S, V)) for V in (old, new)), seeds])
    try:
        said = []
        for wide, turn, k in ((45., 2., 40), (45., 2., 200), (45., 3., 200), (30., 3., 200)):
            a, b, c, d, m = both(wide, turn, k, seeds=n // 2); assert a > m / 3 and b <= 1 and c == d == 0, (wide, turn, k, a, b, c, d); said.append(f"{wide * FT:.0f} ft, {turn:.0f} degrees, {k} bunches: {a} -> {b}")
        # WHAT WAS REFUSED WITH CAUSE. Two places far apart: not one is freed. Then those that made good alone let through (two who tried to break it, 2026-12-28): a double turned a little, a like thing on a part of the lot, a path whose halves say two places. Taken wrong with the word: what was without it, or the odd one
        L = [both(w, 2., 40, h, off, by, seeds=n // 2) for w in (15., 45.) for h in (.5, 1.) for off, by in ((4.6, 0.), (18.3, 0.), (0., 15.), (0., 90.))]; far = np.sum(L, 0); assert far[0] == far[1] >= .98 * far[4] and far[3] == far[2], far
        few = {"a double turned 8 degrees": [both(w, 3., 45, 1., f, 8.) for w, f in ((45., 0.), (30., 1.5))], "a double 6 and 7 ft off": [both(45., 3., 45, 1., f) for f in (1.83, 2.13)], "a like thing on 15 and 30% of the lot, 6 and 8 ft off": [both(w, 2., 40, .8, f, 0., p) for w in (30., 45.) for p in (.15, .3) for f in (1.83, 2.44)],
               "a path turned 6 or 8 degrees half way": [both(w, 3., 90, 0., 0., 0., 1., (d, 0.)) for w, d in ((45., 6.), (30., 8.))], "a path that jumps 5 ft and turns 4 degrees": [both(30., 3., 90, 0., 0., 0., 1., (4., 5 / FT))]}
        few = {k: np.sum(v, 0) for k, v in few.items()}; assert all(v[3] <= v[2] + max(1, .05 * v[4]) for v in few.values()), few
        return f"  0. right ties over a long lot, refused for another place, of {n // 2} (without the word trueother -> with it): {'; '.join(said)}. Another place 15 and 60 ft off or turned 15 and 90 degrees, half as strong and as strong: {far[0]} of {far[4]} refused, {far[1]} with it. TAKEN 3 ft WRONG AND MORE: " + "; ".join(f"{k}: {v[2]} -> {v[3]} of {v[4]}" for k, v in few.items())
    finally:
        [os.environ.pop(k, None) if v is None else os.environ.update({k: v}) for k, v in was.items()]


def selftest():
    """The whole of it on made-up walks (_yard): the vote, the corners hidden, the starts, the ties kept back, the judges, and the usual laying from there; and each of them where it must say no"""
    import tempfile
    import time
    t0 = time.time(); quiet = lambda s: None  # noqa: E731
    print(_other_selftest() + f"; {time.time() - t0:.0f} s", flush=True)
    with tempfile.TemporaryDirectory() as D:
        Y_ = _yard(D); raw, six, truth, T, found, r = Y_.raw, Y_.six, Y_.truth, Y_.T, Y_.found, Y_.r; five = six[:5]

        # 0. THE VOTE BY ITSELF: 40 ties of 12 bunches right; too few; as many somewhere else; all about one bin
        def votes(n, m=0, wide=4., at=(0., 0.)):           # noqa: E306
            P = r.uniform(-wide, wide, (n + m, 2)); q = np.full(n + m, .5) + r.normal(0, .01, n + m); X = spin(P, .5) + [3., 4.] + r.normal(0, .04, (n + m, 2)); X[n:] += at; b = np.arange(n + m) % 12 + 12 * (np.arange(n + m) >= n); return vote((P, X, q, b, b // 2))
        v = votes(40); assert not v["why"] and np.linalg.norm(np.array(v["M"][1:3]) - [3, 4]) < .1 and abs(v["M"][0] - .5) < .02, v
        assert "somewhere else" in votes(40, 40, at=(6., 0.))["why"] and not votes(40, 4, at=(6., 0.))["why"] and "one thing" in votes(40, wide=.8)["why"] and "say one thing" in votes(3)["why"]
        # 1. THE CORNERS HIDDEN, and that it would be known if they were not
        shutil.copytree(raw[0], f"{D}/other/raw-1"); L = load(f"{D}/other/raw-1/live.json"); [m.update(map=[m["map"][0] + 30, -m["map"][1]]) for m in L["marks"]]; json.dump(L, open(f"{D}/other/raw-1/live.json", "w")); o = load(f"{D}/other/raw-1/onref.json"); [w["M"].update(tx=9.) for w in o["windows"]]; json.dump(o, open(f"{D}/other/raw-1/onref.json", "w"))
        assert len(check(raw)) >= 18; os.remove(f"{raw[2]}/onref.json"); assert on_map(raw[2]) is not None and any("still given one" in b for b in check(raw))       # (tune_prep.on_map: by the marks, saying nothing)
        [blind(d) for d in raw]; assert check(raw) == [] and all(on_map(d) is None for d in raw), check(raw)
        said = []; assert start(f"{D}/plan-trail", f"{D}/frame.json", raw, say=said.append) == 6 and check(raw) == []; files = lambda n, xs=six: {x: load(f"{D}/plan-{n}/{x}/onref.json") for x in xs}; S0 = files("trail")  # noqa: E731
        # NOT A CORNER IS READ: the same walk with every mark, and its old placing, somewhere else starts at the same place to the last figure
        blind(f"{D}/other/raw-1"); start(f"{D}/plan-other", f"{D}/frame.json", [f"{D}/other/raw-1"], say=quiet); assert files("other", ["1"])["1"] == S0["1"]
        for f, o in (("live.json", dict(geoTrail=[], marks=[])), ("onref.json", dict(S0["1"], by="the reference")), ("onref.json", dict(S0["1"], fallback=dict(theta=0, tx=0, ty=0))), ("view.json", dict(startCutS=3)), ("fit.json", {})):
            was = load(f"{raw[0]}/{f}"); json.dump(o, open(f"{raw[0]}/{f}", "w")); assert len(check(raw)) == 1, (f, check(raw)); json.dump(was, open(f"{raw[0]}/{f}", "w")) if was is not None else os.remove(f"{raw[0]}/{f}")
        G = judge(D, "was", ["trail"], six, say=said.append); e = [np.median(G["trail"]["off"][G["trail"]["w"] == i]) / 12 for i in range(6)]; assert max(e[:5]) < 22 and np.median(e[:5]) > 4 and e[5] > 25 and "6" in G["trail"]["wrong"], e
        # 2. PLACED BY THE PHOTOS' VOTE: the usual reach finds nothing to go by from there, the wide one does; the walk 40 ft out is not laid, and says why
        N, Z = found("trail", 4.5, 55, 2.5, .10), found("trail", 10, 40, 10, .10); n = place(f"{D}/plan-placed", f"{D}/plan-trail", [Z], raw, say=said.append); G = judge(D, "was", ["trail", "placed"], six, say=said.append); g = G["placed"]
        assert n == 5 and not os.path.exists(f"{raw[5]}/onref.json") and any("walk 6: REFUSED" in s for s in said) and g["walks"] == 5 and not g["wrong"] and np.percentile(g["off"], 80) < 16 and check(raw) == [], (n, g["off"], said[-12:])
        print(f"  1, 2. six walks whose trails lie {np.median(G['trail']['off']) / 12:.1f} ft out in the middle (the sixth 40), every corner hidden: {len(N['wa'])} ties within the usual reach, {len(Z['wa'])} within the wide one; 5 placed, {WG.pct(g['off'] / IN)} in off (50 / 80 / 95%), the sixth refused; {time.time() - t0:.0f} s", flush=True)
        # the photos all of one mind on the sixth, 40 ft from its trail: refused for that, the five as they were
        A = found("was", 10, 40, 10, .10, seed=2); n = place(f"{D}/plan-far", f"{D}/plan-trail", [A], raw, say=said.append); assert n == 5 and any("walk 6: REFUSED, not laid: the photos put it" in s for s in said[-3:]) and not judge(D, "was", ["far"], six, say=quiet)["far"]["wrong"], said[-9:]
        # HARD: half of what the fifth saw looks just like a place 20 ft off. It is not laid where that says; the others stand
        A = {k: v if np.ndim(v) == 0 or k == "walks" else v[~np.isin(Z["wa"], [4, 5]) & ~np.isin(Z["wb"], [4, 5])] for k, v in Z.items()}; L = found("was", 99, 99, 99, .10, seed=3, lie=(4, 6.1, 150, 300)); k = (L["wb"] == 4) & (L["ta"] >= 0) & ((L["tb"] > 150) | (np.random.default_rng(0).uniform(size=len(L["wb"])) < .5)); L = {q: v if np.ndim(v) == 0 or q == "walks" else v[k] for q, v in L.items()}
        n = place(f"{D}/plan-hard", f"{D}/plan-trail", [A, L], raw, say=said.append); w5 = [s for s in said[-3:] if "walk 5" in s][0]; H = judge(D, "was", ["hard"], six, say=quiet)["hard"]; assert n >= 4 and "5" not in H["wrong"] and "6" not in H["wrong"], (n, w5, H["wrong"])
        # NULL: only wrong ties: nobody is placed, whatever their number
        for q in range(4):
            A = found("trail", 10, 40, 10, .3, only="wrong", wild=3., seed=10 + q); assert len(A["wa"]) > 100 and place(f"{D}/plan-null", f"{D}/plan-trail", [A], raw, say=said.append) == 0 and "NOTHING IS LAID" in said[-1], (len(A["wa"]), said[-8:])
        # and the judge can say no: one walk of the five put 5 ft wrong
        n = place(f"{D}/plan-placed", f"{D}/plan-trail", [Z], raw, say=quiet); shutil.copytree(f"{D}/plan-placed", f"{D}/plan-bad"); o = load(f"{D}/plan-bad/3/onref.json"); [w["M"].update(tx=w["M"]["tx"] + 1.5) for w in o["windows"]]; json.dump(o, open(f"{D}/plan-bad/3/onref.json", "w")); assert judge(D, "was", ["bad"], six, say=quiet)["bad"]["wrong"] == ["3"]
        print(f"  3. the photos of one mind 40 ft from the trail: refused; half of a walk's ties to a place that looks the same: {'refused' if 'REFUSED' in w5 else 'placed right'}; wrong ties alone, four times: nobody placed; a walk 5 ft wrong is caught; {time.time() - t0:.0f} s", flush=True)
        # 4. WHAT IS KEPT BACK TO JUDGE BY IS KEPT BACK FROM THE START TOO
        Y = found("placed", 4.5, 55, 2.5, .35, wild=.03, seed=5); np.savez(f"{D}/ties.npz", **Y); np.savez(f"{D}/wide.npz", **Z); q = sys.stdout; sys.stdout = open(os.devnull, "w")
        try:
            TB.main(f"{D}/ties.npz", f"{D}/back.npz", 1, raw)
        finally:
            sys.stdout.close(); sys.stdout = q
        n = kept_back(f"{D}/ties.npz", f"{D}/back.npz", f"{D}/plan-placed", f"{D}/plan-trail", [f"{D}/wide.npz"], None, raw, say=said.append); c = [int(x.split()[4]) for x in said if x.startswith("KEPT BACK HERE")][0]; assert n == 5 and c > 20, (n, c)
        # WITH A CONTROL, whose share was dealt in tiles of another frame (its walks turned and moved with the lot): what IT was kept back is kept back here, in both findings, and none other
        for x in six:
            o = load(f"{D}/plan-was/{x}/onref.json"); os.makedirs(f"{D}/ctl/raw-{x}")
            for w in o["windows"]:
                m = w["M"]; at = spin(np.array([m["tx"], m["ty"]]), 1.1) + [7.3, -4.1]; m.update(theta=m["theta"] + 1.1, tx=at[0], ty=at[1])
            json.dump(o, open(f"{D}/ctl/raw-{x}/onref.json", "w")); [shutil.copy(p, f"{D}/ctl/raw-{x}/") for p in glob.glob(f"{D}/raw-{x}/track-*")]
        np.savez(f"{D}/c.npz", **found("was", 4.5, 55, 2.5, .35, wild=.0, seed=9)); [np.savez(f"{D}/t{i}.npz", **Y) for i in "ab"]; q = sys.stdout; sys.stdout = open(os.devnull, "w")
        try:
            TB.main(f"{D}/c.npz", f"{D}/cback.npz", 1, [f"{D}/ctl/raw-{x}" for x in six]); TB.main(f"{D}/ta.npz", f"{D}/tb.npz", 1, raw)
        finally:
            sys.stdout.close(); sys.stdout = q
        K_ = dict(np.load(f"{D}/cback.npz")); W_ = {x: T[i] for i, x in enumerate(six)}; before = near_kept(np.load(f"{D}/ta.npz"), K_, W_).sum()      # (its own share alone would have let the laying see these)
        n = kept_back(f"{D}/ta.npz", f"{D}/tb.npz", f"{D}/plan-ctl", f"{D}/plan-trail", [f"{D}/wide.npz"], f"{D}/cback.npz", raw, say=said.append); A, B_ = (dict(np.load(f"{D}/t{i}.npz")) for i in "ab")
        assert n == 5 and before > 10 and not near_kept(A, K_, W_).any() and near_kept(B_, K_, W_).all() and len(A["wa"]) + len(B_["wa"]) == len(Y["wa"]) and .15 < len(B_["wa"]) / len(Y["wa"]) < .4 and len(K_["wa"]) > 60, (n, before, len(A["wa"]), len(B_["wa"]), len(K_["wa"]))
        n = place(f"{D}/plan-placed", f"{D}/plan-trail", [Z], raw, say=quiet); assert n == 5
        # 5. AND LAID by the usual laying from there, whose solve is held to today's within 15 in: on the made-up walks' own shapes and the ties found afresh
        K = dict(WG.KNOBS, folds=3, today=15.); WG.run(f"{D}/g", [(d, None) for d in raw[:5]], K, say=said.append, ties=f"{D}/ties.npz")
        for x in five:
            os.makedirs(f"{D}/plan-laid/{x}"); shutil.copy(f"{D}/g/graph-{x}.json", f"{D}/plan-laid/{x}/onref.json"); shutil.copy(f"{D}/g/graph-{x}.json", f"{D}/raw-{x}/onref.json")
        G = judge(D, "was", ["placed", "laid"], six, say=said.append); b, a = (G[k]["off"] for k in ("placed", "laid")); F = load(f"{D}/g/graph.json"); assert F["believe"] and np.median(a) < 3.5 and np.percentile(a, 80) < 6 and np.percentile(a, 80) < np.percentile(b, 80) and not G["laid"]["wrong"] and check(raw) == [], (F["why"], np.median(b), np.median(a), np.percentile(a, 80), check(raw))
        # THE TWO BY THE TIES NEITHER KNEW OF: the laid one near the control, one with a walk put 5 ft wrong far from it, and under 60 ties nothing is told; two shares put together
        k = lambda n, out, was="-", b=f"{D}/cback.npz": kept(f"{D}/{out}", b, D, ["was", n], None if was == "-" else f"{D}/{was}", six, say=said.append)  # noqa: E731
        shutil.copytree(f"{D}/plan-laid", f"{D}/plan-laidbad"); o = load(f"{D}/plan-laidbad/3/onref.json"); [w["M"].update(tx=w["M"]["tx"] + 1.5) for w in o["windows"]]; json.dump(o, open(f"{D}/plan-laidbad/3/onref.json", "w"))
        g, h = k("laid", "k1.npz")["this share"], k("laidbad", "k2.npz")["this share"]; two = k("laid", "k3.npz", "k1.npz")["with the earlier share's"]; assert g["told"] and np.percentile(g["b"], 80) < np.percentile(g["a"], 80) + 6 < np.percentile(h["b"], 80) and two["n"] == 2 * g["n"], (g["n"], g["of"], pct_(g["b"]), pct_(h["b"]))
        np.savez(f"{D}/few.npz", **some(K_, np.arange(len(K_["wa"])) < 40)); assert not k("laid", "k4.npz", b=f"{D}/few.npz")["this share"]["told"] and "NOT TOLD" in said[-1]
        # A WALK THE CONTROL LEFT WHERE THE CORNERS HAD IT is no yardstick: 5 ft from there is not laid wrong, and it is said; half of it left: by the other half alone
        for n, some_ in (("lw", 1.), ("lh", .5)):
            shutil.copytree(f"{D}/plan-was", f"{D}/plan-{n}"); o = load(f"{D}/plan-{n}/3/onref.json")
            for w in o["windows"][:int(some_ * len(o["windows"]))]:
                w.pop("sd"); w["M"]["tx"] += 1.5
            json.dump(o, open(f"{D}/plan-{n}/3/onref.json", "w")); L = judge(D, n, ["laid"], six, say=said.append)["laid"]; assert not L["wrong"] and ("3" in L["untold"]) == (n == "lw"), (n, L["wrong"], L["untold"])
        assert judge(D, "was", ["laidbad"], six, say=quiet)["laidbad"]["wrong"] == ["3"]
        # A SIZE OF ITS OWN is taken out and said, not counted against the places
        shutil.copytree(f"{D}/plan-laid", f"{D}/plan-big")
        for x in five:
            o = load(f"{D}/plan-big/{x}/onref.json"); [w["M"].update({q: w["M"][q] * 1.03 for q in ("tx", "ty", "s")}) for w in o["windows"]]; json.dump(o, open(f"{D}/plan-big/{x}/onref.json", "w"))
        L = judge(D, "was", ["laid", "big"], six, say=quiet); assert abs(L["big"]["size"] / L["laid"]["size"] - 1 / 1.03) < .002 and abs(np.median(L["big"]["off"]) - np.median(L["laid"]["off"])) < .3
        # 6. WALKS THAT CANNOT BE READ (an empty track, one row, never anything but lost, no track at all), and a trail with holes in it: left out, said, and the others go on
        brk = [f"{D}/brk/raw-{x}" for x in (1, 2, 3, 21, 22, 23, 24)]; [shutil.copytree(raw[int(d[-1]) - 1 if len(d.split("-")[-1]) == 1 else 0], d) for d in brk]; rows = np.fromfile(sorted(glob.glob(f"{brk[3]}/track-*"))[0], "<f4").reshape(-1, 10); lost = rows.copy(); lost[:, 9] = 2
        for d, x in zip(brk[3:], (rows[:0], rows[:1], lost, None)):
            [os.remove(p) for p in glob.glob(f"{d}/track-*")]; x is None or x.tofile(f"{d}/track-0000.bin")
        L = load(f"{brk[0]}/live.json"); [g.update(q) for g, q in zip(L["geoTrail"], (dict(odo=None), dict(phone=[None, 1.]), dict(lat=None), dict(theta=None, eus=[1, None, 0, 0]), dict(theta=None, y=None)))]; json.dump(L, open(f"{brk[0]}/live.json", "w")); [blind(d) for d in brk]
        n = start(f"{D}/plan-brkt", f"{D}/frame.json", brk, say=said.append); assert n == 3 and sum("cannot be read" in x for x in said[-9:]) == 4 and any("not borne out" in b for b in check(brk, True)) and not check(brk), said[-9:]
        n = place(f"{D}/plan-brkp", f"{D}/plan-brkt", [Z], brk, say=said.append); assert n >= 2 and not check(brk, True) and sum("REFUSED, not laid: its track" in x for x in said) == 4, said[-9:]
        n = place(f"{D}/plan-brk1", f"{D}/plan-brkt", [Z], brk[2:], say=said.append); assert n == 0 and "NOTHING IS LAID" in said[-1] and not any(os.path.exists(f"{d}/onref.json") for d in brk[2:])
        log = " ".join(said); assert max(map(len, said)) < 1500 and not re.search(r"theta|\blat\b|lng|'tx'|\bnorth\b|\beast\b", log), max(map(len, said))
        print(f"  4, 5. kept back: {c} of the {len(Z['wa'])} ties the walks are placed by; the spots a control was kept back: {len(B_['wa'])} of {len(Y['wa'])} found afresh; laid: {WG.pct(b / IN)} in -> {WG.pct(a / IN)} in from where they truly were; a walk 5 ft wrong is caught by the ties and by the places, one the control never moved is not told, four walks that cannot be read are left out; {time.time() - t0:.0f} s", flush=True)
    # 7. PATHS THAT BEND AS THE FIRST LOT'S DO (its walks, each laid whole, stand 23 / 46 / 69 in apart at the photo ties; the second lot's 10 / 23 / 32): how near the truth the vote and
    # the laying get with every step of them working. THE FIRST LOT'S BARS COME FROM HERE (12 in at 50%, 24 at 80%, one size taken out): no walk laid wrong, the laid inside them, the vote alone not
    with tempfile.TemporaryDirectory() as D:
        Y_ = _yard(D, 2.5); [blind(d) for d in Y_.raw]; start(f"{D}/plan-trail", f"{D}/frame.json", Y_.raw, say=quiet); n = place(f"{D}/plan-placed", f"{D}/plan-trail", [Y_.found("trail", 10, 40, 10, .10)], Y_.raw, say=said.append)
        np.savez(f"{D}/ties.npz", **Y_.found("placed", 4.5, 55, 2.5, .35, wild=.03, seed=5)); on = [x for x in six if os.path.exists(f"{D}/plan-placed/{x}/onref.json")]; talk = []; WG.run(f"{D}/g", [(f"{D}/raw-{x}", None) for x in on], dict(WG.KNOBS, today=15., votes=1, bend=0, wander=.65, turn=.14), say=talk.append, ties=f"{D}/ties.npz")
        for x in on:
            os.makedirs(f"{D}/plan-laid/{x}"); shutil.copy(f"{D}/g/graph-{x}.json", f"{D}/plan-laid/{x}/onref.json")
        G = judge(D, "was", ["placed", "laid"], six, say=said.append); p, a = (G[k]["off"] for k in ("placed", "laid")); far = [x.split("solved without")[0].split("in apart there on")[0].split("stand")[-1].strip() for x in talk if "in apart there on" in x][-1:]
        assert n == 5 and "6" not in on and not G["placed"]["wrong"] and not G["laid"]["wrong"] and load(f"{D}/g/graph.json")["believe"] and np.percentile(a, 50) < 12 and np.percentile(a, 80) < 24 and (np.percentile(p, 50) > 12 or np.percentile(p, 80) > 24), (n, on, pct_(p), pct_(a), G["laid"]["wrong"])
        print(f"  7. paths that bend as the first lot's do ({(far or ['?'])[0]} in apart, each laid whole): the vote {pct_(p)} in off, laid {pct_(a)} in, the size {100 * (G['laid']['size'] - 1):+.2f}%, no walk wrong; {time.time() - t0:.0f} s", flush=True)
    print("trail_start: ok")


def main():
    a = sys.argv[1:]; c = a[0] if a else ""
    if c == "--selftest":
        return selftest()
    if c == "blind" and len(a) > 1:
        [blind(d) for d in a[1:]]; return 0
    if c == "check" and len(a) > 1:
        placed = a[1] == "--placed"; d = a[2:] if placed else a[1:]; bad = check(d, placed); [say(f"  A CORNER CAN STILL BE READ: {b}" if "raw trail" not in b else f"  NOT BORNE OUT: {b}") for b in bad]; say(f"NO CORNER, no mark, and no placing made of them is left in {len(d)} walks' folders{'; every placing is by the photos' if placed else ''}." if not bad else f"NOT BLIND, or not placed: {len(bad)} such."); return 1 if bad else 0
    if c == "start" and len(a) > 3:
        return 0 if start(a[1], a[2], a[3:]) else 3
    if c == "place" and len(a) > 4:
        place(a[1], a[2], a[3].split(","), a[4:]); return 0
    if c == "keptback" and len(a) > 7:
        kept_back(a[1], a[2], a[3], a[4], a[5].split(","), None if a[6] == "-" else a[6], a[7:]); return 0
    if c == "kept" and len(a) > 6:
        kept(a[1], a[2], a[3], a[4].split(","), None if a[5] == "-" else a[5], a[6:]); return 0
    if c == "judge" and len(a) > 4:
        by = a[1] == "--by-stretch"; a = a[by:]; judge(a[1], a[2], a[3].split(","), a[4:], stretches=by); return 0
    print(__doc__); return 1


if __name__ == "__main__":
    sys.exit(main())
